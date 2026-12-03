#!/usr/bin/env python3
"""
Step 3b - Quality of the SHAP explanations (Member 1): stability tests + deletion test.

STABILITY (would the explanation change if nothing important changed?)
  S0 determinism   explain the same patients twice -> max |difference| (expected 0).
  S1 retraining    refit XGBoost with the same hyper-parameters and tree count but
                   (a) 5 other random seeds (row/column subsampling changes) and
                   (b) 5 bootstrap resamples of the training set (data changes);
                   compare each refit's explanations with the main model's on the same test
                   patients: per-patient top-5 Jaccard, top-1 agreement, Spearman rank
                   correlation of all 21 SHAP values, and Spearman of the global importance
                   ranking.
  S2 input noise   for each sampled patient, every one-step neighbour on an ordinal feature
                   (BMI +-1, Age group +-1, GenHlth +-1, MentHlth/PhysHlth +-1 day,
                   Education +-1, Income +-1; binary answers are not "small" changes and
                   are not perturbed). Same metrics, plus the change in predicted probability.

DELETION TEST (faithfulness: do the features SHAP ranks highest really drive the prediction?)
  For each sampled patient, features are "removed" by replacing them with values from B
  background patients (random training rows) and averaging the model's log-odds over them
  (interventional removal). m_0 = original log-odds, m_ref = log-odds with all 21 removed,
  d = sign(m_0 - m_ref) (is this patient above or below average risk?). Removal orders:
    shap_signed  descending d * SHAP_i: the features pushing THIS patient away from average
                 risk first (standard "most relevant first" deletion for the predicted side);
    shap_abs     descending |SHAP_i|: the order of the top factors shown to clinicians;
    global       population ranking by mean |SHAP|, same for every patient;
    random       5 random orders (averaged).
  D1 deletion curve: remaining share r_k = (m_k - m_ref) / (m_0 - m_ref), k = 0..21.
     Deletion AUC = mean r_k (lower = more faithful; can go below 0 when, after the supporting
     evidence is gone, the opposing features remain). shap_signed vs random, Wilcoxon
     signed-rank (paired). Patients with |m_0 - m_ref| < 0.25 log-odds are excluded (nothing
     to delete).
  D2 top-5 fidelity (what clinicians see): change in log-odds from removing the 5 shap_abs
     features, m_0 - m_5, vs the sum of their SHAP values (Pearson r, median abs error); and
     |m_0 - m_5| for shap_abs vs global vs random top-5 (larger = found more influential
     features).
  D3 decision flips: share of patients whose screening decision (flagged / not flagged at the
     operating threshold) changes after removing 1, 3 or 5 features, per order.

Usage: python3 member1_xai/shap_quality.py [--n 2000] [--background 50] [--refits 5]
Outputs (outputs/xai/): shap_quality.json, stability_retrain.csv, stability_perturb.csv,
  deletion_curves.csv, deletion_per_patient.csv, deletion_curve.png
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from scipy import stats
from sklearn.metrics import average_precision_score, roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "member2_model"))
from common.io import DATA, ROOT, load_handover  # noqa: E402
from common.timing import env_info, write_json  # noqa: E402
from train import LABEL, SEED, load_data, make_xgb, validate_and_split  # noqa: E402

OUT = ROOT / "outputs" / "xai"
K = 5
ORDINAL = {"BMI": (12, 98), "Age": (1, 13), "GenHlth": (1, 5), "MentHlth": (0, 30),
           "PhysHlth": (0, 30), "Education": (1, 6), "Income": (1, 8)}


def contribs(booster, X):
    """Exact TreeSHAP (tree_path_dependent) via XGBoost; returns (SHAP n x p, margin n)."""
    c = booster.predict(xgb.DMatrix(X, feature_names=list(X.columns)), pred_contribs=True)
    return c[:, :-1], c.sum(1)


def margin(booster, X):
    return booster.predict(xgb.DMatrix(X, feature_names=FEATS), output_margin=True)


def topk_sets(S, k=K):
    return np.argsort(-np.abs(S), axis=1)[:, :k]


def compare(S_ref, S_new):
    """Per-patient agreement between two SHAP matrices (same patients, same feature order)."""
    a, b = topk_sets(S_ref), topk_sets(S_new)
    jac = np.array([len(set(x) & set(y)) / len(set(x) | set(y)) for x, y in zip(a, b)])
    top1 = a[:, 0] == b[:, 0]
    ra = stats.rankdata(-np.abs(S_ref), axis=1)
    rb = stats.rankdata(-np.abs(S_new), axis=1)
    ra, rb = ra - ra.mean(1, keepdims=True), rb - rb.mean(1, keepdims=True)
    rho = (ra * rb).sum(1) / np.sqrt((ra ** 2).sum(1) * (rb ** 2).sum(1))
    sign = (np.sign(np.take_along_axis(S_ref, a, 1)) ==
            np.sign(np.take_along_axis(S_new, a, 1))).mean(1)
    return jac, top1, rho, sign


def ci(x):
    x = np.asarray(x, float)
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return [float(x.mean() - h), float(x.mean() + h)]


# ---------------------------------------------------------------- stability
def stability_retrain(booster, Xtr, ytr, Xs, n_trees, refits, n_jobs, Xte, yte, thr):
    """Also scores every refit on the full test set at the fixed threshold, so the detection
    result is reported over 11 models rather than one seed."""
    S0, _ = contribs(booster, Xs)
    g0 = np.abs(S0).mean(0)
    rows = []
    rng = np.random.default_rng(SEED)
    for kind in ("seed", "bootstrap"):
        for r in range(refits):
            m = make_xgb(n_trees, n_jobs)
            if kind == "seed":
                m.set_params(random_state=SEED + 1 + r)
                m.fit(Xtr, ytr, verbose=False)
            else:
                idx = rng.integers(0, len(Xtr), len(Xtr))
                m.fit(Xtr.iloc[idx], ytr[idx], verbose=False)
            S1, mg = contribs(m.get_booster(), Xs)
            jac, top1, rho, sign = compare(S0, S1)
            pte = m.predict_proba(Xte)[:, 1]
            flag = pte >= thr
            rows.append({"kind": kind, "refit": r, "test_roc_auc": roc_auc_score(yte, pte),
                         "test_pr_auc": average_precision_score(yte, pte),
                         "test_recall": flag[yte == 1].mean(), "test_precision": yte[flag].mean(),
                         "top5_jaccard": jac.mean(),
                         "top5_identical_set": (jac == 1).mean(), "top1_agreement": top1.mean(),
                         "spearman_all_features": np.nanmean(rho),
                         "top5_sign_agreement": sign.mean(),
                         "global_rank_spearman": stats.spearmanr(g0, np.abs(S1).mean(0))[0],
                         "global_top5_identical": set(np.argsort(-g0)[:K]) ==
                         set(np.argsort(-np.abs(S1).mean(0))[:K])})
            print(f"  refit {kind} {r}: top-5 Jaccard {jac.mean():.3f}, top-1 {top1.mean():.3f}",
                  flush=True)
    return pd.DataFrame(rows)


def stability_perturb(booster, Xs, thr):
    S0, m0 = contribs(booster, Xs)
    p0 = 1 / (1 + np.exp(-m0))
    rows = []
    for f, (lo, hi) in ORDINAL.items():
        j = FEATS.index(f)
        for step in (-1, 1):
            Xn = Xs.copy()
            Xn[f] = Xn[f] + step
            ok = ((Xn[f] >= lo) & (Xn[f] <= hi)).to_numpy()
            S1, m1 = contribs(booster, Xn[ok])
            jac, top1, rho, sign = compare(S0[ok], S1)
            p1 = 1 / (1 + np.exp(-m1))
            rows.append(pd.DataFrame({"feature": f, "step": step, "ID": Xs.index[ok],
                                      "top5_jaccard": jac, "top1_same": top1,
                                      "spearman_all_features": rho, "top5_sign_agreement": sign,
                                      "abs_prob_change": np.abs(p1 - p0[ok]),
                                      "decision_flip": (p1 >= thr) != (p0[ok] >= thr),
                                      "perturbed_feature_in_top5": (topk_sets(S0[ok]) == j).any(1)}))
    return pd.concat(rows, ignore_index=True)


# ---------------------------------------------------------------- deletion
def deletion(booster, Xs, S, bg, thr, n_random, rng):
    n, p = Xs.shape
    B = len(bg)
    X0 = Xs.to_numpy(np.float32)
    Xrep = np.repeat(X0, B, axis=0)
    bgt = np.tile(bg.to_numpy(np.float32), (n, 1))
    m0 = margin(booster, pd.DataFrame(X0, columns=FEATS))
    m_ref = margin(booster, pd.DataFrame(bgt, columns=FEATS)).reshape(n, B).mean(1)
    d = np.sign(m0 - m_ref)
    orders = {"shap_signed": np.argsort(-(d[:, None] * S), axis=1),
              "shap_abs": np.argsort(-np.abs(S), axis=1),
              "global": np.tile(np.argsort(-np.abs(S).mean(0)), (n, 1))}
    for r in range(n_random):
        orders[f"random_{r}"] = np.array([rng.permutation(p) for _ in range(n)])
    curves, flips = {}, {}
    for name, O in orders.items():
        rank = np.empty_like(O)
        np.put_along_axis(rank, O, np.arange(p)[None, :].repeat(n, 0), axis=1)
        mk, pk = [m0], [(1 / (1 + np.exp(-m0)))]
        for k in range(1, p + 1):
            mask = np.repeat(rank < k, B, axis=0)
            Z = np.where(mask, bgt, Xrep)
            mz = margin(booster, pd.DataFrame(Z, columns=FEATS)).reshape(n, B)
            mk.append(mz.mean(1))
            pk.append((1 / (1 + np.exp(-mz))).mean(1))
        curves[name] = np.array(mk).T                      # n x (p+1) log-odds
        flips[name] = (np.array(pk).T >= thr) != (pk[0] >= thr)[:, None]
    return m0, m_ref, curves, flips, orders


def main():
    global FEATS
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2000, help="test patients sampled (seed 42)")
    ap.add_argument("--background", type=int, default=50)
    ap.add_argument("--refits", type=int, default=5)
    ap.add_argument("--random-orders", type=int, default=5)
    ap.add_argument("--n-jobs", type=int, default=-1)
    args = ap.parse_args()
    t_start = time.perf_counter()

    h = load_handover()
    booster, FEATS, thr = h["model"].get_booster(), list(h["features"]), h["threshold"]
    df = load_data(DATA)
    validate_and_split(df)
    tr = df[df.split == "train"]
    Xtr, ytr = tr[FEATS].reset_index(drop=True), tr[LABEL].to_numpy()
    te = df[df.split == "test"]
    Xte, yte = te[FEATS], te[LABEL].to_numpy()
    rng = np.random.default_rng(SEED)
    Xs = h["X_test"].iloc[np.sort(rng.choice(len(h["X_test"]), args.n, replace=False))][FEATS]
    bg = Xtr.iloc[rng.choice(len(Xtr), args.background, replace=False)]
    n_trees = booster.num_boosted_rounds()
    res = {"n_patients": args.n, "background_rows": args.background, "top_k": K,
           "n_trees": n_trees, "threshold": thr}

    # S0 determinism
    a, _ = contribs(booster, Xs)
    b, _ = contribs(booster, Xs)
    res["S0_determinism_max_abs_diff"] = float(np.abs(a - b).max())

    print("S1 retraining stability ...", flush=True)
    rt = stability_retrain(booster, Xtr, ytr, Xs, n_trees, args.refits, args.n_jobs, Xte, yte, thr)
    rt.to_csv(OUT / "stability_retrain.csv", index=False)
    res["S1_retrain"] = {k: {c: float(g[c].mean()) for c in rt.columns if c not in ("kind", "refit")}
                         for k, g in rt.groupby("kind")}
    p_main = h["model"].predict_proba(Xte)[:, 1]
    auc_all = np.r_[roc_auc_score(yte, p_main), rt.test_roc_auc.to_numpy()]
    rec_all = np.r_[(p_main >= thr)[yte == 1].mean(), rt.test_recall.to_numpy()]
    res["S1_detection_across_refits"] = {
        "n_models": len(auc_all), "roc_auc_mean": float(auc_all.mean()), "roc_auc_sd": float(auc_all.std(ddof=1)),
        "roc_auc_min": float(auc_all.min()), "roc_auc_max": float(auc_all.max()),
        "recall_mean": float(rec_all.mean()), "recall_sd": float(rec_all.std(ddof=1)),
        "recall_min": float(rec_all.min()), "recall_max": float(rec_all.max())}
    print("detection across refits:", res["S1_detection_across_refits"], flush=True)

    print("S2 input-perturbation stability ...", flush=True)
    pt = stability_perturb(booster, Xs, thr)
    pt.to_csv(OUT / "stability_perturb.csv", index=False)
    res["S2_perturb"] = {
        "n_neighbours": len(pt),
        "top5_jaccard": {"mean": float(pt.top5_jaccard.mean()), "ci95": ci(pt.top5_jaccard)},
        "top5_identical_set": float((pt.top5_jaccard == 1).mean()),
        "top1_same": float(pt.top1_same.mean()),
        "spearman_all_features": float(pt.spearman_all_features.mean()),
        "top5_sign_agreement": float(pt.top5_sign_agreement.mean()),
        "mean_abs_prob_change": float(pt.abs_prob_change.mean()),
        "decision_flip_rate": float(pt.decision_flip.mean()),
        "by_feature": pt.groupby("feature")[["top5_jaccard", "top1_same", "abs_prob_change"]]
                        .mean().round(4).to_dict(orient="index")}

    print("Deletion test ...", flush=True)
    S, _ = contribs(booster, Xs)
    m0, m_ref, curves, flips, orders = deletion(booster, Xs, S, bg, thr, args.random_orders, rng)
    dev = m0 - m_ref
    keep = np.abs(dev) >= 0.25
    rand_keys = [k for k in curves if k.startswith("random")]
    names = ["shap_signed", "shap_abs", "global"]
    rem = {k: (c - m_ref[:, None]) / dev[:, None] for k, c in curves.items()}
    rem["random"] = np.mean([rem[k] for k in rand_keys], axis=0)
    auc = {k: rem[k][keep].mean(1) for k in names + ["random"]}
    flips["random"] = np.mean([flips[k] for k in rand_keys], axis=0)
    drop5 = {k: np.abs(curves[k][:, 0] - curves[k][:, K]) for k in names}
    drop5["random"] = np.mean([np.abs(curves[k][:, 0] - curves[k][:, K]) for k in rand_keys], 0)
    delta5 = curves["shap_abs"][:, 0] - curves["shap_abs"][:, K]
    shap5 = np.take_along_axis(S, orders["shap_abs"][:, :K], 1).sum(1)
    pd.DataFrame({"ID": Xs.index, "deviation_logodds": dev, "used_in_auc": keep,
                  **{f"auc_{k}": np.where(keep, rem[k].mean(1), np.nan) for k in auc},
                  "top5_shap_sum": shap5, "top5_removed_delta": delta5,
                  **{f"abs_drop5_{k}": v for k, v in drop5.items()}}) \
        .to_csv(OUT / "deletion_per_patient.csv", index=False)
    curve_df = pd.DataFrame({"k_removed": np.arange(len(FEATS) + 1),
                             **{k: rem[k][keep].mean(0) for k in names + ["random"]}})
    curve_df.to_csv(OUT / "deletion_curves.csv", index=False)
    res["deletion"] = {
        "n_patients": len(Xs), "n_used_in_auc": int(keep.sum()),
        "D1_auc_mean": {k: float(v.mean()) for k, v in auc.items()},
        "D1_auc_ci95": {k: ci(v) for k, v in auc.items()},
        "D1_shap_signed_better_than_random_share": float((auc["shap_signed"] < auc["random"]).mean()),
        "D1_wilcoxon_shap_signed_vs_random_p": float(stats.wilcoxon(auc["shap_signed"], auc["random"]).pvalue),
        "D2_top5_fidelity_pearson_r": float(stats.pearsonr(shap5, delta5)[0]),
        "D2_top5_fidelity_median_abs_err_logodds": float(np.median(np.abs(shap5 - delta5))),
        "D2_abs_logodds_drop_top5_mean": {k: float(v.mean()) for k, v in drop5.items()},
        "D2_abs_logodds_drop_top5_ci95": {k: ci(v) for k, v in drop5.items()},
        "D2_wilcoxon_shap_abs_vs_global_p": float(stats.wilcoxon(drop5["shap_abs"], drop5["global"]).pvalue),
        "D2_wilcoxon_shap_abs_vs_random_p": float(stats.wilcoxon(drop5["shap_abs"], drop5["random"]).pvalue),
        "D3_decision_flip_after_k": {
            f"k={k}": {o: float(flips[o][:, k].mean()) for o in names + ["random"]} for k in (1, 3, 5)},
    }

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(5, 3.5))
    for k, style in (("shap_signed", "-"), ("shap_abs", "-."), ("global", "--"), ("random", ":")):
        ax.plot(curve_df.k_removed, curve_df[k], style,
                label=f"{k} (AUC {res['deletion']['D1_auc_mean'][k]:.2f})")
    ax.axhline(0, color="grey", lw=0.5)
    ax.set_xlabel("features removed")
    ax.set_ylabel("remaining share of deviation\nfrom background risk (log-odds)")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "deletion_curve.png", dpi=200)

    res["runtime_s"] = time.perf_counter() - t_start
    write_json(OUT / "shap_quality.json", res)
    write_json(OUT / "shap_quality_env.json", env_info(n=args.n, background=args.background))
    import json
    print(json.dumps(res, indent=2, default=float))


if __name__ == "__main__":
    main()
