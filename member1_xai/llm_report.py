#!/usr/bin/env python3
"""
Step 5 - LLM clinician report + automatic claim check (Member 1).

For one patient the LLM receives ONLY: predicted probability, the decision threshold,
the top-k SHAP factors (feature, plain-language value, direction, size) and, for each
factor, the knowledge-graph verdict and guideline fact. It must answer in JSON:

  {"summary": str,
   "claims": [{"feature": str, "direction": "increases"|"decreases",
               "guideline": "supported"|"contradicted"|"literature_only"|"not_in_guidelines",
               "text": str}, ...],
   "caveat": str}

The claim check then verifies, without any LLM:
  1. every claim names a feature that is in the patient's top-k SHAP factors;
  2. its direction equals the sign of that feature's SHAP value;
  3. its guideline label equals the knowledge-graph verdict;
  4. every percentage written anywhere in the report is the model's probability or the
     threshold (rounded, +/-1 point) - no invented numbers;
  5. every top-k factor is covered by a claim (coverage).
A report passes if 1-4 hold for all claims and coverage is complete. On failure the
generator retries once with the list of errors (the retry count is reported: it is a
systems cost).

Providers:  openai   (needs OPENAI_API_KEY and --model / OPENAI_MODEL)
            template (deterministic, no LLM: offline testing + non-LLM baseline)

Usage:  python3 member1_xai/llm_report.py --provider openai --model <model-name>
Writes: outputs/llm/reports.jsonl, reports.md, claim_check.csv, llm_metrics.json
"""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.env import load_env  # noqa: E402
from common.io import ROOT  # noqa: E402
from common.labels import NAMES, value_label  # noqa: E402

load_env()  # OPENAI_API_KEY / OPENAI_MODEL from the project's .env (shell values win)
from common.timing import write_json  # noqa: E402

OUT = ROOT / "outputs" / "llm"
GUIDELINE_LABELS = ["supported", "contradicted", "literature_only", "not_in_guidelines"]

SYSTEM_PROMPT = """You write short decision-support notes for physicians about a machine-learning \
screening model for type 2 diabetes or prediabetes. The model was trained on self-reported US \
survey data (BRFSS 2015) and outputs a risk estimate, NOT a diagnosis.

Rules:
- Use ONLY the information given in the user message. Do not add risk factors, numbers, \
lab values, or recommendations that are not supported by it.
- Write exactly one claim per listed factor, in the order given. For each claim copy the \
feature name exactly, state the direction exactly as given (increases/decreases the model's \
estimated risk), and copy the guideline label exactly as given.
- Describe what the MODEL used; do not state that a factor causes diabetes in this patient.
- The only percentages you may write are the predicted risk and the threshold, as given.
- If a factor is labelled not_in_guidelines or contradicted, say so plainly in its claim.
- If the patient is flagged, recommend confirmatory testing (HbA1c or fasting plasma glucose); \
never say the patient has diabetes.
- In the "feature" field put only the feature code (e.g. HighBP); in "direction" only the single \
word increases or decreases; in "guideline" only the label. In the "text" field use the plain-language \
description (e.g. "High blood pressure"), never the code.
- Plain clinical English, no more than about 150 words in total.
Return a JSON object with keys "summary" (2-3 sentences), "claims" (list of objects with keys \
feature, direction, guideline, text) and "caveat" (one sentence)."""


def build_case_input(case_id, prob, threshold, factors: pd.DataFrame):
    """factors: rows of kg_check.csv for this patient, ordered by SHAP rank."""
    items = []
    for _, f in factors.sort_values("rank").iterrows():
        items.append({
            "feature": f.feature,
            "description": NAMES.get(f.feature, f.feature),
            "patient_value": value_label(f.feature, f.feature_value),
            "direction": "increases" if f.shap_logodds > 0 else "decreases",
            "shap_logodds": round(float(f.shap_logodds), 3),
            "guideline": f.kg_status,
            "guideline_fact": f.kg_fact,
            "source": f.kg_source,
        })
    return {"case_id": case_id, "probability_pct": round(100 * prob, 1),
            "threshold_pct": round(100 * threshold, 1), "flagged": bool(prob >= threshold),
            "factors": items}


def user_message(case):
    lines = [
        f"Predicted risk of diabetes or prediabetes: {case['probability_pct']}%",
        f"Screening threshold: {case['threshold_pct']}% -> "
        f"{'FLAGGED for confirmatory testing' if case['flagged'] else 'not flagged'}",
        "Top factors behind this prediction (SHAP, largest first):",
    ]
    for i, f in enumerate(case["factors"], 1):
        lines.append(
            f"{i}. feature={f['feature']} ({f['description']}); patient value: {f['patient_value']}; "
            f"direction: {f['direction']} the model's estimated risk (SHAP {f['shap_logodds']:+.3f} log-odds); "
            f"guideline={f['guideline']}: {f['guideline_fact']} [{f['source']}]")
    return "\n".join(lines)


# --------------------------------------------------------------------------- providers
class TemplateProvider:
    name = "template"

    def generate(self, case, feedback=None):
        t0 = time.perf_counter()
        claims = []
        for f in case["factors"]:
            g = {"supported": "consistent with guideline risk factors",
                 "contradicted": "the direction is opposite to guideline expectations",
                 "literature_only": "supported by published studies but not a guideline screening criterion",
                 "not_in_guidelines": "not a recognised guideline risk factor"}[f["guideline"]]
            claims.append({"feature": f["feature"], "direction": f["direction"],
                           "guideline": f["guideline"],
                           "text": f"{f['description']} ({f['patient_value']}) {f['direction']} "
                                   f"the model's estimated risk; {g}."})
        status = ("above the screening threshold; confirmatory HbA1c or fasting plasma glucose "
                  "testing is suggested" if case["flagged"] else "below the screening threshold")
        out = {"summary": f"The model estimates a {case['probability_pct']}% risk of diabetes or "
                          f"prediabetes, {status} (threshold {case['threshold_pct']}%).",
               "claims": claims,
               "caveat": "This is a statistical estimate from self-reported survey data, not a diagnosis."}
        return out, {"latency_s": time.perf_counter() - t0, "prompt_tokens": 0,
                     "completion_tokens": 0, "model": "template"}


class OpenAIProvider:
    name = "openai"

    def __init__(self, model, temperature=None, seed=42, reasoning_effort=None, use_schema=True):
        from openai import OpenAI
        if not os.environ.get("OPENAI_API_KEY"):
            sys.exit("OPENAI_API_KEY is not set. Put it in the project's .env file "
                     "(OPENAI_API_KEY=...), never in code.")
        self.client, self.model, self.temperature, self.seed = OpenAI(), model, temperature, seed
        self.reasoning_effort, self.use_schema = reasoning_effort, use_schema

    @staticmethod
    def schema(case):
        """Strict JSON schema: the format is enforced, the content is left to the model."""
        claim = {"type": "object", "additionalProperties": False,
                 "required": ["feature", "direction", "guideline", "text"],
                 "properties": {
                     "feature": {"type": "string", "enum": [f["feature"] for f in case["factors"]]},
                     "direction": {"type": "string", "enum": ["increases", "decreases"]},
                     "guideline": {"type": "string", "enum": GUIDELINE_LABELS},
                     "text": {"type": "string"}}}
        return {"type": "json_schema", "json_schema": {"name": "clinician_report", "strict": True,
                "schema": {"type": "object", "additionalProperties": False,
                           "required": ["summary", "claims", "caveat"],
                           "properties": {"summary": {"type": "string"},
                                          "claims": {"type": "array", "items": claim},
                                          "caveat": {"type": "string"}}}}}

    def generate(self, case, feedback=None):
        messages = [{"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message(case)}]
        if feedback:
            messages.append({"role": "user", "content":
                             "Your previous answer failed these automatic checks; fix them and "
                             "return the full JSON again:\n- " + "\n- ".join(feedback)})
        kw = {"model": self.model, "messages": messages, "seed": self.seed,
              "response_format": self.schema(case) if self.use_schema else {"type": "json_object"}}
        if self.temperature is not None:
            kw["temperature"] = self.temperature
        if self.reasoning_effort:
            kw["reasoning_effort"] = self.reasoning_effort
        t0 = time.perf_counter()
        try:
            r = self.client.chat.completions.create(**kw)
        except Exception as e:  # model without structured outputs: fall back to plain JSON mode
            if self.use_schema and "response_format" in str(e):
                self.use_schema = False
                return self.generate(case, feedback)
            raise
        latency = time.perf_counter() - t0
        text = r.choices[0].message.content
        try:
            out = json.loads(text)
        except json.JSONDecodeError:
            out = {"summary": text, "claims": [], "caveat": ""}
        u = r.usage
        return out, {"latency_s": latency, "prompt_tokens": u.prompt_tokens if u else None,
                     "completion_tokens": u.completion_tokens if u else None, "model": r.model}


# --------------------------------------------------------------------------- claim check
PCT = re.compile(r"(\d+(?:\.\d+)?)\s*(?:%|percent)")


def claim_check(case, out):
    errors = []
    factors = {f["feature"]: f for f in case["factors"]}
    claims = out.get("claims") or []
    covered, valid = set(), 0
    for c in claims:
        # tolerate harmless formatting ("HighBP (High blood pressure)", "increases the risk")
        feat = re.split(r"[\s(]", str(c.get("feature", "")).strip())[0]
        direction = (str(c.get("direction", "")).strip().lower().split() or [""])[0]
        ok = True
        if feat not in factors:
            errors.append(f"claim about '{feat}', which is not one of the listed top factors")
            continue
        f = factors[feat]
        if direction != f["direction"]:
            errors.append(f"{feat}: direction '{c.get('direction')}' but SHAP says '{f['direction']}'")
            ok = False
        if c.get("guideline") != f["guideline"]:
            errors.append(f"{feat}: guideline label '{c.get('guideline')}' but knowledge graph says "
                          f"'{f['guideline']}'")
            ok = False
        covered.add(feat)
        valid += ok
    missing = [k for k in factors if k not in covered]
    if missing:
        errors.append("no claim for top factor(s): " + ", ".join(missing))

    full_text = " ".join([str(out.get("summary", "")), str(out.get("caveat", ""))] +
                         [str(c.get("text", "")) for c in claims])
    allowed = [case["probability_pct"], case["threshold_pct"]]
    bad_numbers = [float(x) for x in PCT.findall(full_text)
                   if min(abs(float(x) - a) for a in allowed) > 1.0]
    if bad_numbers:
        errors.append(f"percentages not supported by the model output: {bad_numbers}")
    if re.search(r"\b(has|have|diagnosed with)\s+(type 2 )?diabetes\b", full_text, re.I):
        errors.append("report states a diagnosis ('has diabetes'); only risk may be stated")

    return {"n_claims": len(claims), "n_valid_claims": valid,
            "claim_precision": valid / len(claims) if claims else 0.0,
            "coverage": len(covered) / len(factors) if factors else 1.0,
            "numbers_ok": not bad_numbers, "passed": not errors, "errors": errors}


def generate_checked(case, provider, max_retries=1):
    attempts, feedback = [], None
    for attempt in range(max_retries + 1):
        out, meta = provider.generate(case, feedback)
        chk = claim_check(case, out)
        attempts.append({"attempt": attempt, **meta, "passed": chk["passed"],
                         "errors": chk["errors"]})
        if chk["passed"]:
            break
        feedback = chk["errors"]
    first = attempts[0]
    return out, chk, {
        "attempts": len(attempts), "first_attempt_passed": first["passed"],
        "latency_s_total": sum(a["latency_s"] for a in attempts),
        "prompt_tokens_total": sum(a["prompt_tokens"] or 0 for a in attempts),
        "completion_tokens_total": sum(a["completion_tokens"] or 0 for a in attempts),
        "model": first["model"], "attempt_log": attempts}


BADGES = {"supported": "[ADA risk factor]", "literature_only": "[research evidence only]",
          "not_in_guidelines": "[FLAG: not a guideline risk factor]",
          "contradicted": "[FLAG: direction conflicts with evidence]"}


def claim_line(c):
    """Guideline status shown to clinicians comes from the checked label, not LLM wording."""
    return f"{BADGES.get(c.get('guideline'), '')} {c.get('text', '')}".strip()


def render_markdown(case, out):
    lines = [f"**Estimated risk:** {case['probability_pct']}% "
             f"({'above' if case['flagged'] else 'below'} the {case['threshold_pct']}% screening threshold)",
             "", out.get("summary", ""), "", "**Main factors used by the model:**"]
    lines += [f"- {claim_line(c)}" for c in out.get("claims", [])]
    lines += ["", f"*{out.get('caveat', '')}*"]
    return "\n".join(lines)


def make_provider(name, model=None, temperature=None, reasoning_effort=None, use_schema=True):
    if name == "template":
        return TemplateProvider()
    model = model or os.environ.get("OPENAI_MODEL")
    if not model:
        sys.exit("Give --model or set OPENAI_MODEL in .env (the OpenAI model name to use).")
    return OpenAIProvider(model, temperature, reasoning_effort=reasoning_effort,
                          use_schema=use_schema)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", choices=["openai", "template"], default="template")
    ap.add_argument("--model", default=None)
    ap.add_argument("--temperature", type=float, default=None)
    ap.add_argument("--max-retries", type=int, default=1)
    ap.add_argument("--reasoning-effort", default=None, help="e.g. low, for reasoning models")
    ap.add_argument("--no-schema", action="store_true",
                    help="plain JSON mode instead of strict JSON schema (ablation)")
    ap.add_argument("--cases", default=str(ROOT / "outputs" / "validation" / "cases.csv"))
    ap.add_argument("--kg-check", default=str(ROOT / "outputs" / "xai" / "kg_check.csv"))
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    from common.io import load_handover
    h = load_handover()
    cases = pd.read_csv(args.cases)
    kg = pd.read_csv(args.kg_check)
    provider = make_provider(args.provider, args.model, args.temperature,
                             args.reasoning_effort, not args.no_schema)

    records, checks, md = [], [], ["# Clinician reports", ""]
    for _, c in cases.iterrows():
        factors = kg[kg.ID == c.ID]
        case = build_case_input(c.case_code, float(h["predictions"].loc[c.ID, "y_prob"]),
                                h["threshold"], factors)
        out, chk, meta = generate_checked(case, provider, args.max_retries)
        records.append({"case_code": c.case_code, "ID": int(c.ID), "input": case,
                        "output": out, "check": chk, "meta": meta})
        checks.append({"case_code": c.case_code, "ID": int(c.ID), **{k: v for k, v in chk.items()
                       if k != "errors"}, "errors": " | ".join(chk["errors"]),
                       **{k: v for k, v in meta.items() if k != "attempt_log"}})
        md += [f"## {c.case_code}", "", render_markdown(case, out), ""]
        print(f"{c.case_code}: passed={chk['passed']} attempts={meta['attempts']} "
              f"latency={meta['latency_s_total']:.2f}s tokens="
              f"{meta['prompt_tokens_total']}+{meta['completion_tokens_total']}")

    with open(out_dir / "reports.jsonl", "w") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    (out_dir / "reports.md").write_text("\n".join(md))
    cdf = pd.DataFrame(checks)
    cdf.to_csv(out_dir / "claim_check.csv", index=False)
    metrics = {
        "provider": args.provider, "model": cdf.model.iloc[0], "n_reports": len(cdf),
        "first_attempt_pass_rate": cdf.first_attempt_passed.mean(),
        "final_pass_rate": cdf.passed.mean(), "mean_attempts": cdf.attempts.mean(),
        "claim_precision_mean": cdf.claim_precision.mean(), "coverage_mean": cdf.coverage.mean(),
        "latency_s_mean": cdf.latency_s_total.mean(),
        "prompt_tokens_mean": cdf.prompt_tokens_total.mean(),
        "completion_tokens_mean": cdf.completion_tokens_total.mean(),
    }
    write_json(out_dir / "llm_metrics.json", metrics)
    print(json.dumps(metrics, indent=2, default=float))


if __name__ == "__main__":
    main()
