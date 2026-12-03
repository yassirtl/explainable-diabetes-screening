#!/usr/bin/env python3
"""
Step 6c - Score the clinician answers (Member 3).

Input: outputs/validation/answers.csv (answers_template.csv filled in, one row per clinician)
       outputs/validation/answer_key.csv (private: which cases the model got wrong)
Output: outputs/validation/results.json, per_case.csv

  SCS per clinician = sum(SCS_1..SCS_10) / 50   (Holzinger et al. 2020); mean +/- 95% t-CI
  Agreement with the model on correct cases vs on wrong cases (error detection:
  share of 'No' answers on wrong cases), usefulness, and how often statements were
  reported incorrect - per case and by correct / wrong.
  Agreement between clinicians (roadmap step 6): Fleiss' kappa on the agree (Yes/No/Unsure)
  and incorrect-statement (Yes/No) answers, Krippendorff's alpha (interval) on usefulness,
  plus raw pairwise percent agreement.
  Exploratory: Spearman of each case's knowledge-graph alignment score vs mean usefulness. Fleiss (1971) Psychol Bull 76:378; Krippendorff (2011).

Usage: python3 member3_validation/score_answers.py [--answers path]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.io import ROOT  # noqa: E402

OUT = ROOT / "outputs" / "validation"


def mean_ci(x):
    x = np.asarray(pd.to_numeric(pd.Series(x), errors="coerce").dropna(), float)
    if len(x) == 0:
        return {"mean": None, "ci95": None, "n": 0}
    m = x.mean()
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan
    return {"mean": m, "ci95": [m - h, m + h], "n": len(x)}


def fleiss_kappa(ratings):
    """ratings: cases x raters array of category labels (NaN = missing; cases need >= 2 raters)."""
    rows = [pd.Series(r).dropna() for r in ratings]
    rows = [r for r in rows if len(r) >= 2]
    if not rows:
        return None
    cats = sorted(set().union(*[set(r) for r in rows]))
    P_i, p_j, total = [], np.zeros(len(cats)), 0
    for r in rows:
        n = np.array([(r == c).sum() for c in cats], float)
        k = n.sum()
        P_i.append((np.sum(n * n) - k) / (k * (k - 1)))
        p_j += n
        total += k
    p_j /= total
    Pe = np.sum(p_j ** 2)
    return None if Pe == 1 else float((np.mean(P_i) - Pe) / (1 - Pe))


def krippendorff_alpha(ratings, metric="interval"):
    """ratings: cases x raters numeric array, NaN = missing. Krippendorff (2011) coincidence form."""
    units = [np.asarray(pd.Series(r).dropna(), float) for r in ratings]
    units = [u for u in units if len(u) >= 2]
    if not units:
        return None
    d = (lambda a, b: (a - b) ** 2) if metric == "interval" else (lambda a, b: float(a != b))
    n = sum(len(u) for u in units)
    Do = sum(sum(d(u[i], u[j]) for i in range(len(u)) for j in range(len(u)) if i != j) / (len(u) - 1)
             for u in units) / n
    allv = np.concatenate(units)
    De = sum(d(a, b) for a in allv for b in allv) / (n * (n - 1))
    return None if De == 0 else float(1 - Do / De)


def pairwise_agreement(ratings):
    agree = pairs = 0
    for r in ratings:
        v = list(pd.Series(r).dropna())
        for i in range(len(v)):
            for j in range(i + 1, len(v)):
                agree += v[i] == v[j]
                pairs += 1
    return float(agree / pairs) if pairs else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--answers", default=str(OUT / "answers.csv"))
    ap.add_argument("--out-dir", default=str(OUT))
    args = ap.parse_args()
    dest = Path(args.out_dir)
    a = pd.read_csv(args.answers)
    key = pd.read_csv(OUT / "answer_key.csv").set_index("case_code")

    scs = a[[f"SCS_{i}" for i in range(1, 11)]].apply(pd.to_numeric, errors="coerce").sum(axis=1) / 50
    rows = []
    for code, k in key.iterrows():
        agree = a[f"{code}_agree"].astype(str).str.strip().str.lower()
        inc = a[f"{code}_incorrect"].astype(str).str.strip().str.lower()
        rows.append({"case_code": code, "stratum": k.stratum, "model_correct": int(k.model_correct),
                     "agree_yes": (agree == "yes").mean(), "agree_no": (agree == "no").mean(),
                     "agree_unsure": (agree == "unsure").mean(),
                     "incorrect_statement_reported": inc.str.startswith("yes").mean(),
                     "usefulness_mean": pd.to_numeric(a[f"{code}_useful"], errors="coerce").mean()})
    pc = pd.DataFrame(rows)
    al_path = ROOT / "outputs" / "xai" / "kg_alignment.csv"
    if al_path.exists():
        ids = pd.read_csv(OUT / "cases.csv").set_index("case_code").ID
        al = pd.read_csv(al_path).set_index("ID").alignment
        pc["kg_alignment"] = pc.case_code.map(ids).map(al).to_numpy()
    pc.to_csv(dest / "per_case.csv", index=False)
    by = pc.groupby("model_correct")[["agree_yes", "agree_no", "incorrect_statement_reported",
                                      "usefulness_mean"]].mean()
    res = {"n_clinicians": len(a), "SCS": mean_ci(scs),
           "SCS_items_mean": a[[f"SCS_{i}" for i in range(1, 11)]].apply(
               pd.to_numeric, errors="coerce").mean().round(3).to_dict(),
           "by_model_correct": by.round(3).to_dict(orient="index"),
           "error_detection_rate": float(pc[pc.model_correct == 0].agree_no.mean()),
           "agreement_on_correct_cases": float(pc[pc.model_correct == 1].agree_yes.mean())}
    codes = list(key.index)
    norm = lambda col: a[col].astype(str).str.strip().str.lower().replace({"nan": np.nan})
    agree_m = [norm(f"{c}_agree").values for c in codes]
    inc_m = [norm(f"{c}_incorrect").str.split().str[0].values for c in codes]
    use_m = [pd.to_numeric(a[f"{c}_useful"], errors="coerce").values for c in codes]
    res["inter_rater"] = {
        "agree_fleiss_kappa": fleiss_kappa(agree_m),
        "agree_pairwise_pct": pairwise_agreement(agree_m),
        "incorrect_fleiss_kappa": fleiss_kappa(inc_m),
        "incorrect_pairwise_pct": pairwise_agreement(inc_m),
        "usefulness_krippendorff_alpha_interval": krippendorff_alpha(use_m, "interval"),
        "note": "kappa < 0.2 slight, 0.21-0.40 fair, 0.41-0.60 moderate, 0.61-0.80 substantial "
                "(Landis & Koch 1977); unstable with few raters - report with n."}
    if "kg_alignment" in pc and pc.usefulness_mean.notna().sum() >= 3:
        rho = stats.spearmanr(pc.kg_alignment, pc.usefulness_mean, nan_policy="omit")
        rho2 = stats.spearmanr(pc.kg_alignment, pc.incorrect_statement_reported, nan_policy="omit")
        res["kg_alignment_vs_clinicians"] = {
            "spearman_alignment_vs_usefulness": float(rho[0]), "p": float(rho[1]),
            "spearman_alignment_vs_incorrect_reported": float(rho2[0]), "p_incorrect": float(rho2[1]),
            "n_cases": int(pc.kg_alignment.notna().sum()),
            "note": "Case-level; 18 cases -> low power, report as exploratory."}
    (dest / "results.json").write_text(json.dumps(res, indent=2, default=float))
    print(json.dumps(res, indent=2, default=float))
    print(pc.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
