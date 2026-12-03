#!/usr/bin/env python3
"""
Randomized hyperparameter search for XGBoost, TRAIN split only (same 5-fold CV and
early stopping as train.py). Purpose: show whether the default configuration is
under-tuned. The test set is touched only once, at the end, for the single best
configuration, and is reported as a sensitivity check (the handed-over model is NOT
replaced).

Usage:  python3 member2_model/tune.py --trials 30 --n-jobs 6 --out outputs/model
Writes: <out>/tuning_trials.csv, <out>/tuning_summary.json
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.model_selection import StratifiedKFold

sys.path.insert(0, str(Path(__file__).resolve().parent))
from train import (SEED, LABEL, XGB_PARAMS, load_data, validate_and_split)  # noqa: E402


def sample_params(rng):
    return {
        "max_depth": int(rng.integers(3, 9)),
        "learning_rate": float(np.exp(rng.uniform(np.log(0.02), np.log(0.1)))),
        "min_child_weight": float(np.exp(rng.uniform(np.log(1), np.log(50)))),
        "subsample": float(rng.uniform(0.6, 1.0)),
        "colsample_bytree": float(rng.uniform(0.5, 1.0)),
        "reg_lambda": float(np.exp(rng.uniform(np.log(0.1), np.log(20)))),
        "gamma": float(rng.uniform(0, 2)),
    }


def cv_score(X, y, params, n_jobs):
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    oof, iters = np.zeros(len(y)), []
    for tr, va in skf.split(X, y):
        m = xgb.XGBClassifier(**{**XGB_PARAMS, **params, "n_estimators": 3000,
                                 "n_jobs": n_jobs, "early_stopping_rounds": 50})
        m.fit(X.iloc[tr], y[tr], eval_set=[(X.iloc[va], y[va])], verbose=False)
        n = m.best_iteration + 1
        iters.append(n)
        oof[va] = m.predict_proba(X.iloc[va], iteration_range=(0, n))[:, 1]
    return roc_auc_score(y, oof), average_precision_score(y, oof), int(round(np.mean(iters)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="diabetes_dataset.csv")
    ap.add_argument("--out", default="outputs/model")
    ap.add_argument("--trials", type=int, default=30)
    ap.add_argument("--n-jobs", type=int, default=6)
    args = ap.parse_args()
    out = Path(args.out)

    features, tr, te, _ = validate_and_split(load_data(args.data))
    X, y = tr[features], tr[LABEL].to_numpy()

    default = {k: XGB_PARAMS[k] for k in
               ["max_depth", "learning_rate", "min_child_weight", "subsample",
                "colsample_bytree", "reg_lambda"]} | {"gamma": 0.0}
    rng = np.random.default_rng(SEED)
    configs = [("default", default)] + [(f"trial_{i+1}", sample_params(rng)) for i in range(args.trials)]

    rows = []
    for name, p in configs:
        t0 = time.perf_counter()
        auc, ap_, n = cv_score(X, y, p, args.n_jobs)
        rows.append({"config": name, "cv_roc_auc": auc, "cv_pr_auc": ap_, "n_trees": n,
                     "seconds": time.perf_counter() - t0, **p})
        print(f"{name:10s} CV AUC={auc:.4f} PR-AUC={ap_:.4f} trees={n:4d} "
              f"({rows[-1]['seconds']:.0f}s)", flush=True)
        pd.DataFrame(rows).to_csv(out / "tuning_trials.csv", index=False)

    df = pd.DataFrame(rows)
    best = df.iloc[df.cv_roc_auc.idxmax()]
    best_p = {k: best[k] for k in default}
    best_p["max_depth"] = int(best_p["max_depth"])

    # one-time test-set sensitivity check for the best config
    m = xgb.XGBClassifier(**{**XGB_PARAMS, **best_p, "n_estimators": int(best.n_trees),
                             "n_jobs": args.n_jobs}).fit(X, y)
    p_te = m.predict_proba(te[features])[:, 1]
    d = df[df.config == "default"].iloc[0]
    summary = {
        "n_trials": args.trials, "selection": "max pooled 5-fold OOF ROC-AUC on train",
        "default_cv_roc_auc": d.cv_roc_auc, "default_cv_pr_auc": d.cv_pr_auc,
        "best_config": best.config, "best_cv_roc_auc": best.cv_roc_auc,
        "best_cv_pr_auc": best.cv_pr_auc, "gain_cv_roc_auc": best.cv_roc_auc - d.cv_roc_auc,
        "gain_cv_pr_auc": best.cv_pr_auc - d.cv_pr_auc,
        "best_params": best_p, "best_n_trees": int(best.n_trees),
        "best_test_roc_auc_sensitivity": roc_auc_score(te[LABEL], p_te),
        "best_test_pr_auc_sensitivity": average_precision_score(te[LABEL], p_te),
        "cv_roc_auc_range_all_trials": [df.cv_roc_auc.min(), df.cv_roc_auc.max()],
    }
    summary = {k: (float(v) if isinstance(v, (np.floating, np.integer)) else v) for k, v in summary.items()}
    summary["best_params"] = {k: float(v) if k != "max_depth" else int(v) for k, v in best_p.items()}
    (out / "tuning_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
