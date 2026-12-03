#!/usr/bin/env python3
"""
Step 3 - SHAP explanations (Member 1).

Uses shap.TreeExplainer on Member 2's model.json with the default
feature_perturbation="tree_path_dependent" (exact TreeSHAP, no background data).
SHAP values are in LOG-ODDS: base_value + sum(SHAP) = model margin;
probability = sigmoid(margin).

Usage:  python3 member1_xai/shap_explain.py --repeats 30 --top-k 5
Outputs (outputs/xai/):
  shap_values.csv     ID, one column per feature (SHAP, log-odds), base_value, margin, probability
  top_factors.csv     ID, rank, feature, feature_value, shap_logodds, direction
  global_importance.csv  mean |SHAP| per feature (+ share of total)
  xai_metrics.csv     integration checks + explanation statistics
  timings.csv / timings_summary.csv
  shap_summary.png    beeswarm plot for the paper
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import shap

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.io import MODEL_DIR, ROOT, load_handover  # noqa: E402
from common.timing import env_info, summarize, timed, write_json  # noqa: E402

OUT = ROOT / "outputs" / "xai"


def top_factors(shap_df, X, k):
    feats = list(X.columns)
    vals = shap_df[feats].to_numpy()
    order = np.argsort(-np.abs(vals), axis=1)[:, :k]
    rows = []
    ids = shap_df.index.to_numpy()
    Xv = X.to_numpy()
    for i in range(len(ids)):
        for r, j in enumerate(order[i]):
            s = vals[i, j]
            rows.append((ids[i], r + 1, feats[j], Xv[i, j], s,
                         "increases risk" if s > 0 else "decreases risk"))
    return pd.DataFrame(rows, columns=["ID", "rank", "feature", "feature_value",
                                       "shap_logodds", "direction"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=30)
    ap.add_argument("--top-k", type=int, default=5)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--no-plot", action="store_true")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    h = load_handover()
    model, X, preds, feats = h["model"], h["X_test"], h["predictions"], h["features"]
    one = X.iloc[[0]]
    timings = []

    # --- timing ------------------------------------------------------------
    rows, explainer = timed("shap_build_explainer", lambda: shap.TreeExplainer(model),
                            args.repeats, member="M1")
    timings += rows
    rows, _ = timed("shap_explain_one_patient", lambda: explainer.shap_values(one),
                    args.repeats, track_mem=False, member="M1")
    timings += rows
    rows, sv = timed("shap_explain_test_batch", lambda: explainer.shap_values(X),
                     args.repeats, member="M1")
    timings += rows

    base = float(np.ravel(explainer.expected_value)[0])
    shap_df = pd.DataFrame(sv, index=X.index, columns=feats)

    # --- integration checks ------------------------------------------------
    margin = model.get_booster().predict(
        __import__("xgboost").DMatrix(X, feature_names=feats), output_margin=True)
    recon = base + shap_df.sum(axis=1).to_numpy()
    additivity_err = float(np.abs(recon - margin).max())
    prob_err = float(np.abs(1 / (1 + np.exp(-recon)) - preds["y_prob"].to_numpy()).max())
    ref = pd.read_csv(MODEL_DIR / "shap_reference.csv").set_index("ID")
    ref_err = float(np.abs(shap_df.loc[ref.index, feats].to_numpy() - ref[feats].to_numpy()).max())
    base_err = float(abs(base - ref["base_value"].iloc[0]))

    shap_df["base_value"] = base
    shap_df["margin"] = recon
    shap_df["probability"] = 1 / (1 + np.exp(-recon))
    shap_df.to_csv(out / "shap_values.csv")

    # --- top factors + metrics ------------------------------------------------
    rows, tf = timed("top_factors_test_batch", lambda: top_factors(shap_df, X, args.top_k),
                     max(1, min(args.repeats, 5)), member="M1")
    timings += rows
    tf.to_csv(out / "top_factors.csv", index=False)

    absv = np.abs(shap_df[feats].to_numpy())
    gi = pd.DataFrame({"feature": feats, "mean_abs_shap": absv.mean(0)})
    gi["share"] = gi.mean_abs_shap / gi.mean_abs_shap.sum()
    gi = gi.sort_values("mean_abs_shap", ascending=False)
    gi.to_csv(out / "global_importance.csv", index=False)

    topk_share = np.sort(absv, axis=1)[:, ::-1][:, :args.top_k].sum(1) / absv.sum(1)
    n_for_80 = (np.cumsum(np.sort(absv, axis=1)[:, ::-1], axis=1) / absv.sum(1, keepdims=True)
                < 0.8).sum(1) + 1
    metrics = {
        "additivity_max_abs_err_logodds": additivity_err,
        "probability_vs_predictions_csv_max_abs_err": prob_err,
        "reference_shap_max_abs_diff": ref_err,
        "base_value_logodds": base, "base_value_vs_reference_abs_diff": base_err,
        "base_value_probability": 1 / (1 + np.exp(-base)),
        "n_patients": len(X), "top_k": args.top_k,
        "mean_share_of_abs_shap_in_top_k": float(topk_share.mean()),
        "median_features_for_80pct_of_abs_shap": float(np.median(n_for_80)),
        "integration_check_passed": additivity_err < 1e-3 and ref_err < 1e-4 and prob_err < 1e-4,
    }
    pd.DataFrame(list(metrics.items()), columns=["metric", "value"]).to_csv(
        out / "xai_metrics.csv", index=False)

    tdf = pd.DataFrame(timings)
    tdf.to_csv(out / "timings.csv", index=False)
    summarize(tdf).to_csv(out / "timings_summary.csv", index=False)
    write_json(out / "env.json", env_info(repeats=args.repeats))

    if not args.no_plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        rng = np.random.default_rng(42)
        idx = rng.choice(len(X), size=min(5000, len(X)), replace=False)
        shap.summary_plot(shap_df[feats].to_numpy()[idx], X.iloc[idx], show=False, max_display=21)
        plt.xlabel("SHAP value (log-odds of diabetes/prediabetes)")
        plt.tight_layout()
        plt.savefig(out / "shap_summary.png", dpi=200)
        plt.close()

    print(pd.Series(metrics).to_string())
    print("\nGlobal importance (mean |SHAP|):")
    print(gi.head(10).round(4).to_string(index=False))
    s = summarize(tdf)
    print("\nTimings (mean wall s):")
    print(s[["step", "n", "wall_s_mean", "wall_s_ci95_low", "wall_s_ci95_high"]].to_string(index=False))


if __name__ == "__main__":
    main()
