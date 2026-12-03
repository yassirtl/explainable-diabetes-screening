#!/usr/bin/env python3
"""
Pick 5 NEW test-set patients (not among the 18 clinician-study cases) who really have
diabetes/prediabetes, spread over the model's behaviour, for a team demo of the LLM reports.

  N01 very high risk, caught          y_prob >= 0.60
  N02 moderate risk, caught           0.30 <= y_prob < 0.60
  N03 just above threshold, caught    thr <= y_prob < 1.5 * thr
  N04 missed by the model (FN)        0.5 * thr <= y_prob < thr
  N05 caught, with at least one top-5 factor that CONTRADICTS the guideline direction

Random draw within each band, seed 43 (the study cases used 42). These cases are not part of the
clinician study, so their true diagnosis may be shown on the demo page.
Writes outputs/new_cases/cases.csv  (case_code, ID, y_prob, y_pred, y_true)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from common.io import load_handover  # noqa: E402

SEED = 43
OUT = ROOT / "outputs" / "new_cases"


def main():
    h = load_handover()
    p, thr = h["predictions"], float(h["threshold"])
    study = set(pd.read_csv(ROOT / "outputs/validation/cases.csv").ID)
    kg = pd.read_csv(ROOT / "outputs/xai/kg_check.csv")
    contra = set(kg[kg.kg_status == "contradicted"].ID)
    pool = p[(p.y_true == 1) & ~p.index.isin(study)]
    rng = np.random.default_rng(SEED)
    bands = [("N01", pool.y_prob >= 0.60),
             ("N02", (pool.y_prob >= 0.30) & (pool.y_prob < 0.60)),
             ("N03", (pool.y_prob >= thr) & (pool.y_prob < 1.5 * thr)),
             ("N04", (pool.y_prob >= 0.5 * thr) & (pool.y_prob < thr)),
             ("N05", (pool.y_prob >= thr) & pool.index.isin(contra))]
    rows, used = [], set()
    for code, mask in bands:
        cand = sorted(set(pool[mask].index) - used)
        pid = int(rng.choice(cand))
        used.add(pid)
        r = p.loc[pid]
        rows.append({"case_code": code, "ID": pid, "y_prob": float(r.y_prob), "y_pred": int(r.y_pred),
                     "y_true": int(r.y_true)})
        print(f"{code}: ID {pid}  risk {r.y_prob:.1%}  flagged={int(r.y_pred)}  (pool {len(cand)})")
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / "cases.csv", index=False)


if __name__ == "__main__":
    main()
