#!/usr/bin/env python3
"""
Operating-point table. Thresholds are chosen on 5-fold out-of-fold predictions of the
TRAIN split (same CV as train.py), then applied unchanged to the test predictions that
train.py saved. Rows: the F1-optimal threshold (the one in threshold.txt) and recall
targets 0.60 / 0.70 / 0.80 / 0.90.

Usage:  python3 member2_model/operating_points.py --out outputs/model
Writes: <out>/operating_points.csv
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from train import (LABEL, f1_optimal_threshold, load_data, model_selection,  # noqa: E402
                   threshold_for_recall, validate_and_split)

RECALL_TARGETS = [0.60, 0.70, 0.80, 0.90]


def evaluate(y, p, thr):
    yp = p >= thr
    tp, fp = np.sum(yp & (y == 1)), np.sum(yp & (y == 0))
    fn, tn = np.sum(~yp & (y == 1)), np.sum(~yp & (y == 0))
    prec, rec = tp / (tp + fp), tp / (tp + fn)
    return {"recall": rec, "precision": prec, "specificity": tn / (tn + fp),
            "npv": tn / (tn + fn), "f1": 2 * prec * rec / (prec + rec),
            "flagged_pct": 100 * yp.mean(), "flagged_per_true_case": (tp + fp) / tp,
            "tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="diabetes_dataset.csv")
    ap.add_argument("--out", default="outputs/model")
    ap.add_argument("--n-jobs", type=int, default=4)
    args = ap.parse_args()
    out = Path(args.out)

    features, tr, _, _ = validate_and_split(load_data(args.data))
    y_tr = tr[LABEL].to_numpy()
    print("Recomputing train OOF predictions (same CV as train.py)...")
    oof_xgb, oof_lr, _ = model_selection(tr[features], y_tr, args.n_jobs)

    rows = []
    for model, oof, fname in [("xgboost", oof_xgb, "predictions.csv"),
                              ("logistic_regression", oof_lr, "baseline_predictions.csv")]:
        te = pd.read_csv(out / fname)
        y_te, p_te = te.y_true.to_numpy(), te.y_prob.to_numpy()
        points = [("max F1 (train CV)", f1_optimal_threshold(y_tr, oof))] + \
                 [(f"recall >= {r:.2f} (train CV)", threshold_for_recall(y_tr, oof, r))
                  for r in RECALL_TARGETS]
        for rule, thr in points:
            rows.append({"model": model, "rule": rule, "threshold": thr,
                         "train_cv_recall": evaluate(y_tr, oof, thr)["recall"],
                         **{f"test_{k}": v for k, v in evaluate(y_te, p_te, thr).items()}})

    df = pd.DataFrame(rows)
    df.to_csv(out / "operating_points.csv", index=False)
    show = ["model", "rule", "threshold", "test_recall", "test_precision", "test_specificity",
            "test_npv", "test_f1", "test_flagged_pct", "test_flagged_per_true_case"]
    print(df[show].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
