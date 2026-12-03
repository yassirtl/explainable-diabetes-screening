#!/usr/bin/env python3
"""
Build the clinician-facing test-run page: demo/index.html (one self-contained file).

For each of the 18 study cases it collects, from existing pipeline outputs only:
  survey answers (21, plain language)  -> model risk and flag
  -> all 21 SHAP values (exact TreeSHAP, log-odds) -> knowledge-graph verdicts + alignment
  -> the LLM report and its claim-check result (outputs/llm/reports.jsonl)
plus the measured per-stage latency of the end-to-end run (outputs/pipeline/openai).

Privacy: the true diagnosis is NEVER copied into the page. The dataset's label column,
kg_alignment.csv's y_true/outcome/correct columns and outputs/validation/answer_key.csv are not
read into the page, so the page can be shown to clinicians.

Usage: python3 pipeline/build_demo_page.py              study cases  -> demo/index.html
       python3 pipeline/build_demo_page.py --mode new   5 new cases  -> demo/new_cases.html
In "new" mode (pipeline/select_new_cases.py + llm_report.py --cases outputs/new_cases/cases.csv
--out outputs/new_cases/llm) the true diagnosis IS shown: those patients are not in the clinician
study.
"""
import argparse
import html as htmlmod
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from common.io import DATA, load_handover  # noqa: E402
from common.labels import NAMES, value_label  # noqa: E402

OUT = ROOT / "demo"
TEMPLATE = OUT / "template.html"

MODES = {
    "study": {"reports": "outputs/llm/reports.jsonl", "truth": None, "out": "index.html",
              "h1": "Diabetes screening: one patient from survey answers to verified report",
              "intro": "Pick a patient to see exactly what our pipeline produced for them: the risk estimate, "
                       "which answers drove it, whether those reasons match ADA guidelines, and the report a "
                       "doctor would read, with its automatic fact check.",
              "privacy": "Patients are real test-set respondents of the public CDC BRFSS 2015 survey. Their true "
                         "diagnoses are withheld here because the same cases are used in our clinician study."},
    "new": {"reports": "outputs/new_cases/llm/reports.jsonl", "truth": "outputs/new_cases/cases.csv",
            "out": "new_cases.html",
            "h1": "New test run: five patients who have diabetes or prediabetes",
            "intro": "Five test-set patients not used anywhere before, all reporting diabetes or prediabetes: "
                     "very high, moderate and borderline risk, one the model missed, and one whose explanation "
                     "contains a reason that contradicts the evidence. Reports were written by the LLM and "
                     "checked automatically.",
            "privacy": "Patients are real test-set respondents of the public CDC BRFSS 2015 survey, chosen at "
                       "random within each risk band (seed 43). They are not in the clinician study, so their "
                       "survey diagnosis is shown. Stage times are from the main 18-case timing run."},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=list(MODES), default="study")
    cfg = MODES[ap.parse_args().mode]
    h = load_handover()
    feats = list(h["features"])
    booster = h["model"].get_booster()
    thr = float(h["threshold"])

    reports = [json.loads(l) for l in (ROOT / cfg["reports"]).read_text().splitlines() if l.strip()]
    ids = [int(r["ID"]) for r in reports]

    df = pd.read_csv(DATA, usecols=["ID", *feats]).set_index("ID")   # label column not loaded
    X = df.loc[ids, feats]
    contrib = booster.predict(xgb.DMatrix(X), pred_contribs=True)      # 21 SHAP + bias, log-odds
    prob = h["model"].predict_proba(X)[:, 1]

    align = pd.read_csv(ROOT / "outputs/xai/kg_alignment.csv",
                        usecols=["ID", "alignment", "evidence_alignment", "contradicted_share", "n_supported"]
                        ).set_index("ID")

    truth = (pd.read_csv(ROOT / cfg["truth"]).set_index("ID")["y_true"] if cfg["truth"] else None)
    cases = []
    for i, r in enumerate(reports):
        pid = int(r["ID"])
        inp, out, chk, meta = r["input"], r["output"], r["check"], r["meta"]
        shap = {f: round(float(contrib[i, j]), 4) for j, f in enumerate(feats)}
        assert abs(float(prob[i]) * 100 - inp["probability_pct"]) < 0.06, "model output changed since LLM run"
        a = align.loc[pid]
        cases.append({
            "code": r["case_code"],
            "truth": None if truth is None else int(truth.loc[pid]),
            "prob": round(float(prob[i]), 4),
            "flagged": bool(inp["flagged"]),
            "base": round(float(contrib[i, -1]), 4),
            "answers": [{"f": f, "name": NAMES[f], "value": value_label(f, X.iloc[i][f]), "shap": shap[f]}
                        for f in feats],
            "top": [{"f": fa["feature"], "name": fa["description"], "value": fa["patient_value"],
                     "dir": fa["direction"], "shap": fa["shap_logodds"], "verdict": fa["guideline"],
                     "fact": fa["guideline_fact"], "source": fa["source"]} for fa in inp["factors"]],
            "alignment": round(float(a.alignment), 3),
            "evidence_alignment": round(float(a.evidence_alignment), 3),
            "contradicted_share": round(float(a.contradicted_share), 3),
            "report": {"summary": out["summary"], "claims": [c["text"] for c in out["claims"]],
                       "caveat": out["caveat"]},
            "check": {"n_claims": chk["n_claims"], "n_valid": chk["n_valid_claims"],
                      "coverage": chk["coverage"], "numbers_ok": chk["numbers_ok"],
                      "passed": chk["passed"], "errors": chk["errors"],
                      "attempts": meta["attempts"], "latency_s": round(meta["latency_s_total"], 2),
                      "tokens_in": meta["prompt_tokens_total"], "tokens_out": meta["completion_tokens_total"],
                      "model": meta["model"]},
        })

    st = pd.read_csv(ROOT / "outputs/pipeline/openai/stage_summary.csv").set_index("step")
    stages = {s: {"mean_ms": round(st.loc[s, "wall_s_mean"] * 1000, 2),
                  "lo_ms": round(st.loc[s, "wall_s_ci95_low"] * 1000, 2),
                  "hi_ms": round(st.loc[s, "wall_s_ci95_high"] * 1000, 2), "n": int(st.loc[s, "n"])}
              for s in st.index}
    env = json.loads((ROOT / "outputs/pipeline/openai/env.json").read_text())
    met = pd.read_csv(ROOT / "outputs/model/metrics.csv")
    m = met[met.model == "xgboost"].set_index("metric")["value"]
    data = {"threshold": round(thr, 4), "cases": cases, "stages": stages,
            "model": {"roc_auc": round(float(m["roc_auc"]), 3), "recall": round(float(m["recall"]), 3),
                      "npv": round(float(m["tn"] / (m["tn"] + m["fn"])), 3),
                      "n_test": int(m["tp"] + m["fp"] + m["tn"] + m["fn"])},
            "run": {"date": date.fromtimestamp((ROOT / cfg["reports"]).stat().st_mtime).isoformat(),
                    "cpu": f'{env["cpu_count_physical"]}-core, {env["ram_gb"]:.0f} GB',
                    "llm": cases[0]["check"]["model"]}}

    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.read_text()
    for key in ("h1", "intro", "privacy"):
        html = html.replace(f"__{key.upper()}__", htmlmod.escape(cfg[key]))
    html = html.replace("__DATA__", blob)
    out = OUT / cfg["out"]
    out.write_text(html)
    print(f"wrote {out}: {len(cases)} cases, {len(html) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
