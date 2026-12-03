#!/usr/bin/env python3
"""
Member 2 - Detection model (XGBoost main + Logistic Regression baseline).

Usage (from the project root):
    python member2_model/train.py --data diabetes_dataset.csv --out outputs/model \
        --repeats 30 --n-jobs 4

Design decisions (agree with the team; all are easy to change):
  * Uses the fixed `split` column only. Never re-splits the test set.
  * Features = every column except ID, Diabetes_binary, split, in file order.
    Raw, unscaled values (XGBoost needs no scaling; SHAP stays in original units).
  * No class re-weighting: keeps probabilities calibrated (the LLM report quotes them).
    Imbalance is handled by the decision threshold instead.
  * Threshold (team decision): the highest cut-off reaching recall >= 0.80 on 5-fold
    out-of-fold (OOF) predictions of the TRAIN set (~0.135, close to the 13.9% base
    rate). Screening rationale: a miss costs more than a cheap confirmatory HbA1c.
    Max-F1 is kept as a sensitivity analysis (--threshold-rule f1).
    The test set is never used for any choice.
  * Number of trees = mean best iteration of early stopping in those 5 folds; the final
    model is then refit on the full train set with that fixed number.
  * Baseline LR = StandardScaler + LogisticRegression in ONE pipeline, so baseline.pkl
    also takes raw features (same handover contract as XGBoost).
  * Timing: every step is repeated --repeats times after 1 warm-up run; wall time,
    CPU time and peak RSS increase are recorded; summary = mean +/- 95% t-CI.

Outputs (in --out):
  Contract:  model.json, features.txt, predictions.csv, threshold.txt, timings.csv, baseline.pkl
  Extras:    baseline_predictions.csv, baseline_threshold.txt, metrics.csv, delong_test.json,
             timings_summary.csv, shap_reference.csv, integration_check.json, env.json
"""
import argparse
import json
import os
import pickle
import platform
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd
import psutil
import scipy
import sklearn
import xgboost as xgb
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, confusion_matrix,
                             precision_recall_curve, roc_auc_score)
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from delong import run_from_files  # noqa: E402

SEED = 42
ID, LABEL, SPLIT = "ID", "Diabetes_binary", "split"
N_EXPECTED_FEATURES = 21

XGB_PARAMS = dict(
    n_estimators=2000,          # upper bound; early stopping picks the real number in CV
    learning_rate=0.05,
    max_depth=6,
    min_child_weight=1,
    subsample=0.8,
    colsample_bytree=0.8,
    reg_lambda=1.0,
    tree_method="hist",
    objective="binary:logistic",
    eval_metric="logloss",
    random_state=SEED,
)
LR_PARAMS = dict(C=1.0, max_iter=5000, random_state=SEED)


# --------------------------------------------------------------------------- data
def load_data(path):
    return pd.read_csv(path)


def validate_and_split(df):
    assert SPLIT in df.columns, "No 'split' column: use diabetes_dataset.csv, not the raw CDC file."
    assert df[ID].is_unique, "Duplicate IDs."
    assert df.isna().sum().sum() == 0, "Missing values found."
    assert set(df[SPLIT].unique()) == {"train", "test"}, df[SPLIT].unique()
    features = [c for c in df.columns if c not in (ID, LABEL, SPLIT)]
    assert len(features) == N_EXPECTED_FEATURES, features

    tr, te = df[df[SPLIT] == "train"], df[df[SPLIT] == "test"]
    assert not set(tr[ID]) & set(te[ID]), "Train/test ID overlap."
    report = {
        "n_rows": len(df), "n_train": len(tr), "n_test": len(te),
        "test_fraction": round(len(te) / len(df), 4),
        "pos_rate_all": round(df[LABEL].mean(), 4),
        "pos_rate_train": round(tr[LABEL].mean(), 4),
        "pos_rate_test": round(te[LABEL].mean(), 4),
    }
    return features, tr, te, report


# --------------------------------------------------------------------------- models
def make_xgb(n_estimators, n_jobs, early_stopping=None):
    p = dict(XGB_PARAMS, n_estimators=n_estimators, n_jobs=n_jobs)
    if early_stopping:
        p["early_stopping_rounds"] = early_stopping
    return xgb.XGBClassifier(**p)


def make_lr():
    return make_pipeline(StandardScaler(), LogisticRegression(**LR_PARAMS))


def model_selection(X, y, n_jobs):
    """5-fold CV on TRAIN only: OOF probabilities (for thresholds) and tree count."""
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    oof_xgb, oof_lr, best_iters = np.zeros(len(y)), np.zeros(len(y)), []
    for k, (tr, va) in enumerate(skf.split(X, y)):
        m = make_xgb(XGB_PARAMS["n_estimators"], n_jobs, early_stopping=50)
        m.fit(X.iloc[tr], y[tr], eval_set=[(X.iloc[va], y[va])], verbose=False)
        n = m.best_iteration + 1
        best_iters.append(n)
        oof_xgb[va] = m.predict_proba(X.iloc[va], iteration_range=(0, n))[:, 1]

        lr = make_lr().fit(X.iloc[tr], y[tr])
        oof_lr[va] = lr.predict_proba(X.iloc[va])[:, 1]
        print(f"  fold {k+1}/5: best trees={n}  "
              f"AUC xgb={roc_auc_score(y[va], oof_xgb[va]):.4f} lr={roc_auc_score(y[va], oof_lr[va]):.4f}")
    return oof_xgb, oof_lr, best_iters


def threshold_for_recall(y, p, target):
    """Highest threshold whose recall on (y, p) is >= target."""
    pos = np.sort(p[y == 1])
    return float(pos[int(np.floor((1 - target) * len(pos)))])


def f1_optimal_threshold(y, p):
    prec, rec, thr = precision_recall_curve(y, p)
    f1 = 2 * prec[:-1] * rec[:-1] / np.clip(prec[:-1] + rec[:-1], 1e-12, None)
    return float(thr[int(np.argmax(f1))])


# --------------------------------------------------------------------------- metrics
def point_metrics(y, p, thr):
    yp = (p >= thr).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, yp, labels=[0, 1]).ravel()
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    return {
        "roc_auc": roc_auc_score(y, p),
        "pr_auc": average_precision_score(y, p),
        "recall": rec,
        "precision": prec,
        "f1": 2 * prec * rec / (prec + rec) if prec + rec else 0.0,
        "specificity": tn / (tn + fp) if tn + fp else 0.0,
        "accuracy": (tp + tn) / len(y),
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
    }


def metrics_with_ci(model_name, y, p, thr, n_boot):
    point = point_metrics(y, p, thr)
    rng = np.random.default_rng(SEED)
    keys = ["roc_auc", "pr_auc", "recall", "precision", "f1", "specificity", "accuracy"]
    boots = {k: [] for k in keys}
    for _ in range(n_boot):
        idx = rng.integers(0, len(y), len(y))
        m = point_metrics(y[idx], p[idx], thr)
        for k in keys:
            boots[k].append(m[k])
    rows = []
    for k in keys:
        lo, hi = np.percentile(boots[k], [2.5, 97.5]) if n_boot else (np.nan, np.nan)
        rows.append({"model": model_name, "metric": k, "value": point[k],
                     "ci95_low": lo, "ci95_high": hi, "threshold": thr})
    for k in ["tp", "fp", "tn", "fn"]:
        rows.append({"model": model_name, "metric": k, "value": point[k],
                     "ci95_low": np.nan, "ci95_high": np.nan, "threshold": thr})
    return rows


# --------------------------------------------------------------------------- timing
class PeakRSS:
    """Samples process RSS in a background thread (captures native XGBoost memory,
    which tracemalloc cannot see). Reports peak increase over the starting RSS."""

    def __init__(self, interval=0.002):
        self.proc, self.interval = psutil.Process(), interval

    def __enter__(self):
        self.base = self.peak = self.proc.memory_info().rss
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._run, daemon=True)
        self._t.start()
        return self

    def _run(self):
        while not self._stop.is_set():
            self.peak = max(self.peak, self.proc.memory_info().rss)
            time.sleep(self.interval)

    def __exit__(self, *exc):
        self._stop.set()
        self._t.join()
        self.peak = max(self.peak, self.proc.memory_info().rss)

    @property
    def delta_mb(self):
        return (self.peak - self.base) / 2**20


def timed(step, fn, repeats, track_mem=True, warmup=1):
    """Run fn warmup+repeats times; return (rows, last_result)."""
    for _ in range(warmup):
        result = fn()
    rows = []
    for r in range(repeats):
        mem = PeakRSS() if track_mem else None
        if mem:
            mem.__enter__()
        c0, t0 = time.process_time(), time.perf_counter()
        result = fn()
        t1, c1 = time.perf_counter(), time.process_time()
        if mem:
            mem.__exit__(None, None, None)
        rows.append({"step": step, "repeat": r + 1, "wall_s": t1 - t0, "cpu_s": c1 - c0,
                     "peak_rss_delta_mb": mem.delta_mb if mem else np.nan})
    return rows, result


def summarize(timings):
    out = []
    for step, g in timings.groupby("step", sort=False):
        row = {"step": step, "n": len(g)}
        for col in ["wall_s", "cpu_s", "peak_rss_delta_mb"]:
            x = g[col].dropna().to_numpy()
            m = x.mean() if len(x) else np.nan
            h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan
            row.update({f"{col}_mean": m, f"{col}_sd": x.std(ddof=1) if len(x) > 1 else np.nan,
                        f"{col}_ci95_low": m - h, f"{col}_ci95_high": m + h})
        out.append(row)
    return pd.DataFrame(out)


# --------------------------------------------------------------------------- handover checks
def integration_check(model, X_test, features, out_dir, n_ref=5):
    """(1) model.json reloads to identical predictions; (2) native TreeSHAP contributions
    + bias == raw margin (log-odds). Saves reference SHAP rows for Member 1 to match."""
    reloaded = xgb.XGBClassifier()
    reloaded.load_model(out_dir / "model.json")
    reload_diff = float(np.abs(model.predict_proba(X_test)[:, 1]
                               - reloaded.predict_proba(X_test)[:, 1]).max())

    booster = reloaded.get_booster()
    d = xgb.DMatrix(X_test.iloc[:1000], feature_names=features)
    contribs = booster.predict(d, pred_contribs=True)       # (n, n_features + 1); last col = bias
    margin = booster.predict(d, output_margin=True)
    additivity_err = float(np.abs(contribs.sum(axis=1) - margin).max())

    ref = pd.DataFrame(contribs[:n_ref, :-1], columns=features)
    ref.insert(0, ID, X_test.index[:n_ref])
    ref["base_value"] = contribs[:n_ref, -1]
    ref["margin_logodds"] = margin[:n_ref]
    ref["probability"] = 1 / (1 + np.exp(-margin[:n_ref]))
    ref.to_csv(out_dir / "shap_reference.csv", index=False)

    return {
        "reload_max_abs_prob_diff": reload_diff,
        "shap_additivity_max_abs_err_logodds": additivity_err,
        "shap_space": "log-odds (raw margin); probability = sigmoid(sum(SHAP) + base_value)",
        "shap_method": "XGBoost native TreeSHAP (= shap.TreeExplainer default "
                       "feature_perturbation='tree_path_dependent', no background data)",
        "passed": reload_diff == 0.0 and additivity_err < 1e-3,
    }


def env_info(n_jobs):
    return {
        "python": sys.version.split()[0], "platform": platform.platform(),
        "processor": platform.processor() or platform.machine(),
        "cpu_count_logical": os.cpu_count(), "cpu_count_physical": psutil.cpu_count(logical=False),
        "ram_gb": round(psutil.virtual_memory().total / 2**30, 1), "n_jobs": n_jobs,
        "xgboost": xgb.__version__, "sklearn": sklearn.__version__, "numpy": np.__version__,
        "pandas": pd.__version__, "scipy": scipy.__version__, "psutil": psutil.__version__,
        "seed": SEED, "xgb_params": XGB_PARAMS, "lr_params": LR_PARAMS,
    }


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="diabetes_dataset.csv")
    ap.add_argument("--out", default="outputs/model")
    ap.add_argument("--repeats", type=int, default=30)
    ap.add_argument("--n-jobs", type=int, default=4, help="fixed thread count (report it in the paper)")
    ap.add_argument("--n-boot", type=int, default=1000, help="bootstrap resamples for metric CIs")
    ap.add_argument("--skip-timing", action="store_true", help="fit once, no repeated timing")
    ap.add_argument("--threshold-rule", choices=["recall", "f1"], default="recall",
                    help="recall: lowest-risk cut-off reaching --target-recall on train CV "
                         "(team decision, primary); f1: max-F1 (sensitivity analysis)")
    ap.add_argument("--target-recall", type=float, default=0.80)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    np.random.seed(SEED)
    reps = 1 if args.skip_timing else args.repeats
    timings = []

    # 1. Data --------------------------------------------------------------
    rows, df = timed("data_load", lambda: load_data(args.data), reps)
    timings += rows
    features, tr, te, report = validate_and_split(df)
    print("Data:", json.dumps(report))
    X_tr, y_tr = tr[features], tr[LABEL].to_numpy()
    X_te, y_te = te[features].set_index(te[ID]), te[LABEL].to_numpy()
    X_te.index.name = ID

    # 2. Model selection on TRAIN only (one-off, timed once) ---------------
    print("Model selection (5-fold CV on train)...")
    t0 = time.perf_counter()
    oof_xgb, oof_lr, best_iters = model_selection(X_tr, y_tr, args.n_jobs)
    timings.append({"step": "model_selection_cv_once", "repeat": 1,
                    "wall_s": time.perf_counter() - t0, "cpu_s": np.nan, "peak_rss_delta_mb": np.nan})
    n_trees = int(round(np.mean(best_iters)))
    if args.threshold_rule == "recall":
        rule = f"recall >= {args.target_recall:.2f} on 5-fold OOF train predictions"
        pick = lambda p: threshold_for_recall(y_tr, p, args.target_recall)  # noqa: E731
    else:
        rule = "max F1 on 5-fold OOF train predictions"
        pick = lambda p: f1_optimal_threshold(y_tr, p)  # noqa: E731
    thr_xgb, thr_lr = pick(oof_xgb), pick(oof_lr)
    print(f"  trees={n_trees} (folds {best_iters})  threshold [{rule}] "
          f"xgb={thr_xgb:.4f} lr={thr_lr:.4f}")

    # 3. Final fits (timed, repeated) --------------------------------------
    print(f"Timing final fits and inference ({reps} repeats + 1 warm-up)...")
    rows, model = timed("xgb_train", lambda: make_xgb(n_trees, args.n_jobs).fit(X_tr, y_tr), reps)
    timings += rows
    rows, lr = timed("lr_train", lambda: make_lr().fit(X_tr, y_tr), reps)
    timings += rows

    # determinism: refit once more and compare
    p_ref = model.predict_proba(X_te)[:, 1]
    p_again = make_xgb(n_trees, args.n_jobs).fit(X_tr, y_tr).predict_proba(X_te)[:, 1]
    determinism_diff = float(np.abs(p_ref - p_again).max())

    # 4. Inference (timed, repeated) ---------------------------------------
    one = X_te.iloc[[0]]
    rows, p_xgb = timed("xgb_predict_test_batch", lambda: model.predict_proba(X_te)[:, 1], reps)
    timings += rows
    rows, _ = timed("xgb_predict_one_patient", lambda: model.predict_proba(one)[:, 1], reps, track_mem=False)
    timings += rows
    rows, p_lr = timed("lr_predict_test_batch", lambda: lr.predict_proba(X_te)[:, 1], reps)
    timings += rows
    rows, _ = timed("lr_predict_one_patient", lambda: lr.predict_proba(one)[:, 1], reps, track_mem=False)
    timings += rows

    # 5. Save contract files -----------------------------------------------
    model.save_model(out / "model.json")
    (out / "features.txt").write_text("\n".join(features) + "\n")
    (out / "threshold.txt").write_text(f"{thr_xgb:.10f}\n")
    with open(out / "baseline.pkl", "wb") as f:
        pickle.dump(lr, f)
    (out / "baseline_threshold.txt").write_text(f"{thr_lr:.10f}\n")

    def preds(p, thr):
        return pd.DataFrame({ID: X_te.index, "y_true": y_te, "y_prob": p, "y_pred": (p >= thr).astype(int)})
    preds(p_xgb, thr_xgb).to_csv(out / "predictions.csv", index=False)
    preds(p_lr, thr_lr).to_csv(out / "baseline_predictions.csv", index=False)

    tdf = pd.DataFrame(timings)
    tdf.insert(0, "member", "M2")
    tdf.to_csv(out / "timings.csv", index=False)
    summarize(tdf).to_csv(out / "timings_summary.csv", index=False)

    # 6. Metrics (test set, bootstrap CIs) ---------------------------------
    print(f"Test metrics ({args.n_boot} bootstrap resamples)...")
    mrows = metrics_with_ci("xgboost", y_te, p_xgb, thr_xgb, args.n_boot) \
        + metrics_with_ci("logistic_regression", y_te, p_lr, thr_lr, args.n_boot)
    mdf = pd.DataFrame(mrows)
    mdf.to_csv(out / "metrics.csv", index=False)
    delong = run_from_files(out / "predictions.csv", out / "baseline_predictions.csv")
    (out / "delong_test.json").write_text(json.dumps(delong, indent=2))

    # 7. Handover checks + environment -------------------------------------
    check = integration_check(model, X_te, features, out)
    check.update({"refit_determinism_max_abs_prob_diff": determinism_diff,
                  "n_trees": n_trees, "cv_best_iterations": best_iters,
                  "threshold_rule": rule, "threshold_xgb": thr_xgb, "threshold_lr": thr_lr,
                  "data_report": report})
    (out / "integration_check.json").write_text(json.dumps(check, indent=2, default=float))
    (out / "env.json").write_text(json.dumps(env_info(args.n_jobs), indent=2))

    # 8. Console summary ----------------------------------------------------
    show = mdf[mdf.metric.isin(["roc_auc", "pr_auc", "recall", "precision", "f1", "specificity"])]
    print(show.pivot(index="metric", columns="model", values="value").round(4).to_string())
    print(f"DeLong: AUC diff={delong['auc_diff']:.4f} "
          f"[{delong['auc_diff_ci95'][0]:.4f}, {delong['auc_diff_ci95'][1]:.4f}], "
          f"z={delong['z']:.2f}, p={delong['p_value_two_sided']:.2e}")
    print("Integration check:", "PASSED" if check["passed"] else "FAILED",
          f"(reload diff={check['reload_max_abs_prob_diff']:.2e}, "
          f"SHAP additivity err={check['shap_additivity_max_abs_err_logodds']:.2e}, "
          f"refit determinism diff={determinism_diff:.2e})")
    print(f"Outputs written to {out.resolve()}")


if __name__ == "__main__":
    main()
