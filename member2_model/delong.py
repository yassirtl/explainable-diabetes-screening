#!/usr/bin/env python3
"""
Paired DeLong test for two correlated ROC-AUCs evaluated on the same test patients
(DeLong, DeLong & Clarke-Pearson 1988; fast O(n log n) algorithm of Sun & Xu 2014).

Standalone usage (no retraining; reads the saved prediction files):
    python3 member2_model/delong.py --dir outputs/model
Writes <dir>/delong_test.json.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, rankdata


def delong_paired(y_true, p_a, p_b, alpha=0.05):
    """Return AUCs, their DeLong SEs/CIs, and the paired test of AUC_a - AUC_b."""
    y = np.asarray(y_true).astype(int)
    X = np.vstack([np.asarray(p_a, float), np.asarray(p_b, float)])   # (2, n)
    pos, neg = X[:, y == 1], X[:, y == 0]
    m, n = pos.shape[1], neg.shape[1]
    if m < 2 or n < 2:
        raise ValueError("Need at least 2 positives and 2 negatives.")

    tx = np.vstack([rankdata(r) for r in pos])                       # ranks within positives
    ty = np.vstack([rankdata(r) for r in neg])                       # ranks within negatives
    tz = np.vstack([rankdata(r) for r in np.hstack([pos, neg])])     # ranks overall (midranks for ties)

    aucs = tz[:, :m].sum(axis=1) / (m * n) - (m + 1) / (2 * n)
    v01 = (tz[:, :m] - tx) / n            # structural components, positives
    v10 = 1 - (tz[:, m:] - ty) / m        # structural components, negatives
    S = np.cov(v01) / m + np.cov(v10) / n  # 2x2 covariance of the two AUCs

    zc = norm.ppf(1 - alpha / 2)
    se = np.sqrt(np.diag(S))
    diff = aucs[0] - aucs[1]
    se_diff = np.sqrt(S[0, 0] + S[1, 1] - 2 * S[0, 1])
    z = diff / se_diff
    return {
        "auc_a": aucs[0], "auc_a_se": se[0],
        "auc_a_ci95": [aucs[0] - zc * se[0], aucs[0] + zc * se[0]],
        "auc_b": aucs[1], "auc_b_se": se[1],
        "auc_b_ci95": [aucs[1] - zc * se[1], aucs[1] + zc * se[1]],
        "auc_correlation": S[0, 1] / (se[0] * se[1]),
        "auc_diff": diff, "auc_diff_se": se_diff,
        "auc_diff_ci95": [diff - zc * se_diff, diff + zc * se_diff],
        "z": z, "p_value_two_sided": 2 * norm.sf(abs(z)),
        "n_pos": int(m), "n_neg": int(n),
    }


def run_from_files(pred_a_path, pred_b_path, name_a="xgboost", name_b="logistic_regression"):
    a = pd.read_csv(pred_a_path)[["ID", "y_true", "y_prob"]]
    b = pd.read_csv(pred_b_path)[["ID", "y_true", "y_prob"]]
    df = a.merge(b, on="ID", suffixes=("_a", "_b"), validate="one_to_one")
    assert len(df) == len(a) == len(b), "Prediction files do not cover the same patients."
    assert (df.y_true_a == df.y_true_b).all(), "Labels differ between prediction files."
    res = delong_paired(df.y_true_a, df.y_prob_a, df.y_prob_b)
    res = {"model_a": name_a, "model_b": name_b,
           "test": "paired DeLong (two-sided), same test patients", **res}
    return {k: (float(v) if isinstance(v, (np.floating, float)) else
                [float(x) for x in v] if isinstance(v, list) else v) for k, v in res.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="outputs/model")
    args = ap.parse_args()
    d = Path(args.dir)
    res = run_from_files(d / "predictions.csv", d / "baseline_predictions.csv")
    (d / "delong_test.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
