#!/usr/bin/env python3
"""
Step 6a - Select the clinician validation cases (Member 3).

Design (pre-registered; change the constants, not the code, if the team decides otherwise):
  * 18 test-set cases at the frozen threshold (threshold.txt):
      15 correct  = 8 true positives + 7 true negatives
       3 wrong    = 1 confident miss (FN, low risk score)
                    1 near-threshold miss (FN, score just below threshold)
                    1 false alarm (FP, score just above threshold... up to 2x threshold)
  * Within each stratum, cases are drawn at random (seed 42) from probability bands,
    so the selection is reproducible and not cherry-picked.
  * Cases are shuffled and given neutral codes C01..C18. The answer key (true label,
    stratum) is written to a SEPARATE file that must not be shown to clinicians.

Usage:  python3 member3_validation/select_cases.py
Writes: outputs/validation/cases.csv            (what clinicians may see: ID-free)
        outputs/validation/answer_key.csv       (PRIVATE: code -> ID, truth, stratum)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.io import ROOT, load_handover  # noqa: E402

SEED = 42
OUT = ROOT / "outputs" / "validation"

# (stratum, n, y_true, y_pred, probability band as multiples of threshold or absolute)
STRATA = [
    ("TP", 8, 1, 1, ("abs", None, None)),
    ("TN", 7, 0, 0, ("abs", None, None)),
    ("FN_confident", 1, 1, 0, ("abs", 0.0, 0.05)),
    ("FN_near_threshold", 1, 1, 0, ("thr", 0.75, 1.0)),
    ("FP", 1, 0, 1, ("thr", 1.0, 2.0)),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    h = load_handover()
    p, thr = h["predictions"], h["threshold"]
    rng = np.random.default_rng(SEED)
    picked = []
    for name, n, yt, yp, (kind, lo, hi) in STRATA:
        pool = p[(p.y_true == yt) & (p.y_pred == yp)]
        if lo is not None:
            a, b = (lo * thr, hi * thr) if kind == "thr" else (lo, hi)
            pool = pool[(pool.y_prob >= a) & (pool.y_prob < b)]
        if name in ("TP", "TN"):
            # spread over the probability range: one draw per quantile band
            q = pd.qcut(pool.y_prob, n, labels=False, duplicates="drop")
            ids = [rng.choice(pool.index[q == b]) for b in sorted(q.unique())]
        else:
            ids = list(rng.choice(pool.index, size=n, replace=False))
        assert len(ids) == n, (name, len(ids))
        for i in ids:
            picked.append({"ID": int(i), "stratum": name, "y_true": int(p.loc[i, "y_true"]),
                           "y_prob": float(p.loc[i, "y_prob"]), "y_pred": int(p.loc[i, "y_pred"])})

    cases = pd.DataFrame(picked).sample(frac=1, random_state=SEED).reset_index(drop=True)
    cases.insert(0, "case_code", [f"C{i+1:02d}" for i in range(len(cases))])
    cases["model_correct"] = (cases.y_true == cases.y_pred).astype(int)
    cases.to_csv(OUT / "answer_key.csv", index=False)
    cases[["case_code", "ID", "y_prob", "y_pred"]].to_csv(OUT / "cases.csv", index=False)
    print(f"threshold = {thr:.4f}")
    print(cases.to_string(index=False))
    print(f"\n{len(cases)} cases, {int((cases.model_correct == 0).sum())} where the model is wrong.")
    print("answer_key.csv is PRIVATE (contains true labels) - do not send to clinicians.")


if __name__ == "__main__":
    main()
