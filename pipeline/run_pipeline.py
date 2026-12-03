#!/usr/bin/env python3
"""
End-to-end pipeline + systems measurements (all members).

For each validation case, one "run" executes the whole chain for ONE patient:
  load_row -> predict (XGBoost) -> shap (TreeExplainer) -> top_k -> kg_check -> kg_alignment
  -> llm_report (+ claim check, with retry) -> end_to_end
Each stage is timed with perf_counter (wall) and process_time (CPU); LLM token counts and
attempts are recorded. Every case is run --repeats times after one warm-up run.

Usage:
  python3 pipeline/run_pipeline.py --provider template --repeats 30          # offline
  python3 pipeline/run_pipeline.py --provider openai --model <name> --repeats 30
Writes (outputs/pipeline/<provider>/):
  stage_timings.csv   one row per case x repeat x stage
  stage_summary.csv   mean / SD / 95% CI per stage (unit = one patient run)
  llm_calls.csv       tokens, latency, attempts per run
  env.json
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import shap

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.io import ROOT, load_handover  # noqa: E402
from common.timing import env_info, summarize, write_json  # noqa: E402
from member1_xai.knowledge_graph import KnowledgeGraph  # noqa: E402
from member1_xai.llm_report import build_case_input, generate_checked, make_provider  # noqa: E402


def run_one(case_code, pid, h, explainer, kg, provider, top_k, max_retries):
    feats, rec = h["features"], []
    t_start, c_start = time.perf_counter(), time.process_time()

    def stage(name, fn):
        t0, c0 = time.perf_counter(), time.process_time()
        res = fn()
        rec.append({"stage": name, "wall_s": time.perf_counter() - t0,
                    "cpu_s": time.process_time() - c0})
        return res

    row = stage("load_row", lambda: h["X_test"].loc[[pid]])
    prob = stage("predict", lambda: float(h["model"].predict_proba(row)[0, 1]))
    sv = stage("shap", lambda: explainer.shap_values(row)[0])

    def topk():
        idx = np.argsort(-np.abs(sv))[:top_k]
        return pd.DataFrame({"ID": pid, "rank": np.arange(1, len(idx) + 1),
                             "feature": [feats[j] for j in idx],
                             "feature_value": row.iloc[0, idx].to_numpy(),
                             "shap_logodds": sv[idx]})
    tf = stage("top_k", topk)
    chk = stage("kg_check", lambda: kg.check_frame(tf))
    align = stage("kg_alignment", lambda: kg.alignment(chk).iloc[0])
    case = build_case_input(case_code, prob, h["threshold"], chk)
    out, cc, meta = stage("llm_report_and_claim_check",
                          lambda: generate_checked(case, provider, max_retries))
    rec.append({"stage": "end_to_end", "wall_s": time.perf_counter() - t_start,
                "cpu_s": time.process_time() - c_start})
    llm = {"prob": prob, "alignment": float(align.alignment), "passed": cc["passed"], "attempts": meta["attempts"],
           "first_attempt_passed": meta["first_attempt_passed"],
           "llm_latency_s": meta["latency_s_total"],
           "prompt_tokens": meta["prompt_tokens_total"],
           "completion_tokens": meta["completion_tokens_total"], "model": meta["model"]}
    return rec, llm


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", choices=["openai", "template"], default="template")
    ap.add_argument("--model", default=None)
    ap.add_argument("--temperature", type=float, default=None)
    ap.add_argument("--repeats", type=int, default=30)
    ap.add_argument("--top-k", type=int, default=5)
    ap.add_argument("--max-retries", type=int, default=1)
    ap.add_argument("--cases", default=str(ROOT / "outputs" / "validation" / "cases.csv"))
    args = ap.parse_args()
    out = ROOT / "outputs" / "pipeline" / args.provider
    out.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    h = load_handover()
    explainer = shap.TreeExplainer(h["model"])
    kg = KnowledgeGraph.load()
    provider = make_provider(args.provider, args.model, args.temperature)
    setup_s = time.perf_counter() - t0
    cases = pd.read_csv(args.cases)

    rows, llm_rows = [], []
    for _, c in cases.iterrows():
        run_one(c.case_code, c.ID, h, explainer, kg, provider, args.top_k, args.max_retries)  # warm-up
        for r in range(args.repeats):
            rec, llm = run_one(c.case_code, c.ID, h, explainer, kg, provider,
                               args.top_k, args.max_retries)
            rows += [{"case_code": c.case_code, "repeat": r + 1, **x} for x in rec]
            llm_rows.append({"case_code": c.case_code, "repeat": r + 1, **llm})
        e2e = [x["wall_s"] for x in rows if x["case_code"] == c.case_code and x["stage"] == "end_to_end"]
        print(f"{c.case_code}: end-to-end {np.mean(e2e):.3f}s (mean of {len(e2e)})", flush=True)

    tdf = pd.DataFrame(rows).rename(columns={"stage": "step"})
    tdf.to_csv(out / "stage_timings.csv", index=False)
    summ = summarize(tdf, cols=("wall_s", "cpu_s"))
    summ.to_csv(out / "stage_summary.csv", index=False)
    ldf = pd.DataFrame(llm_rows)
    ldf.to_csv(out / "llm_calls.csv", index=False)
    write_json(out / "env.json", env_info(provider=args.provider, model=ldf.model.iloc[0],
                                          repeats=args.repeats, n_cases=len(cases),
                                          setup_s=setup_s))

    print(f"\nSetup (load model, explainer, graph, client): {setup_s:.2f}s")
    print(summ[["step", "n", "wall_s_mean", "wall_s_ci95_low", "wall_s_ci95_high"]]
          .to_string(index=False))
    print(f"\nLLM: pass rate {ldf.passed.mean():.3f} (first attempt "
          f"{ldf.first_attempt_passed.mean():.3f}), mean attempts {ldf.attempts.mean():.2f}, "
          f"tokens {ldf.prompt_tokens.mean():.0f} in / {ldf.completion_tokens.mean():.0f} out")


if __name__ == "__main__":
    main()
