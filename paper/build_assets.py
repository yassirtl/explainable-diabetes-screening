#!/usr/bin/env python3
"""
Build every table and figure of the paper from outputs/ (no numbers typed by hand in tables).
Re-run after ./run_all.sh on the fixed timing machine, then recompile main.tex.

  python3 paper/build_assets.py
Writes paper/generated/*.tex and paper/figures/*.pdf|png
"""
import json
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
O = ROOT / "outputs"
GEN = Path(__file__).resolve().parent / "generated"
FIG = Path(__file__).resolve().parent / "figures"
GEN.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)

# Reference palette (dataviz skill): categorical slots 1-4, text inks. Validated: all checks pass on
# white; contrast WARN for slots 2-4 -> every series also has its own line style + legend, and
# every figure has a table in the paper.
C = ["#257de0", "#f47230", "#00b894", "#f2a600"]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 8, "font.family": "serif", "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5,
                     "legend.frameon": False, "lines.linewidth": 2})


def j(p):
    return json.loads((O / p).read_text())


def ms(x):
    return f"{1000 * x:.2f}"


def ci_txt(m, lo, hi, d=3):
    return f"{m:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


def write(name, s):
    (GEN / name).write_text(s)
    print("wrote", name)


# ------------------------------------------------------------ T1 detection metrics
m = pd.read_csv(O / "model" / "metrics.csv")
rows = [("roc_auc", "ROC-AUC"), ("pr_auc", "PR-AUC"), ("recall", "Recall (sensitivity)"),
        ("specificity", "Specificity"), ("precision", "Precision (PPV)"), ("f1", "F1"),
        ("accuracy", "Accuracy")]
t = [r"\begin{tabular}{lcc}", r"\toprule",
     r"Metric & XGBoost & Logistic regression \\", r"\midrule"]
for k, lab in rows:
    a = m[(m.model == "xgboost") & (m.metric == k)].iloc[0]
    b = m[(m.model == "logistic_regression") & (m.metric == k)].iloc[0]
    t.append(f"{lab} & {ci_txt(a.value, a.ci95_low, a.ci95_high)} & "
             f"{ci_txt(b.value, b.ci95_low, b.ci95_high)} \\\\")
thr_a = m[m.model == "xgboost"].threshold.iloc[0]
thr_b = m[m.model == "logistic_regression"].threshold.iloc[0]
t += [r"\midrule", f"Threshold (recall $\\geq$ 0.80 on train CV) & {thr_a:.3f} & {thr_b:.3f} \\\\",
      r"\bottomrule", r"\end{tabular}"]
write("tab_detection.tex", "\n".join(t))

# ------------------------------------------------------------ T2 operating points (XGBoost)
op = pd.read_csv(O / "model" / "operating_points.csv")
op = op[op.model == "xgboost"]
t = [r"\begin{tabular}{lcccccc}", r"\toprule",
     r"Rule (train CV) & Thr. & Recall & Prec. & Spec. & F1 & Flagged \\", r"\midrule"]
for r in op.itertuples():
    rule = r.rule.replace(" (train CV)", "").replace(">=", r"$\geq$")
    t.append(f"{rule} & {r.threshold:.3f} & {r.test_recall:.3f} & {r.test_precision:.3f} & "
             f"{r.test_specificity:.3f} & {r.test_f1:.3f} & {r.test_flagged_pct:.1f}\\% \\\\")
t += [r"\bottomrule", r"\end{tabular}"]
write("tab_operating_points.tex", "\n".join(t))

# ------------------------------------------------------------ T3 component costs (30 repeats)
tm = pd.read_csv(O / "model" / "timings_summary.csv")
tx = pd.read_csv(O / "xai" / "timings_summary.csv")
tk = pd.read_csv(O / "xai" / "kg_timings_summary.csv")
comp = [("Train XGBoost (178 trees)", tm, "xgb_train"), ("Train logistic regression", tm, "lr_train"),
        ("XGBoost predict, 1 patient", tm, "xgb_predict_one_patient"),
        ("XGBoost predict, test set", tm, "xgb_predict_test_batch"),
        ("LR predict, 1 patient", tm, "lr_predict_one_patient"),
        ("LR predict, test set", tm, "lr_predict_test_batch"),
        ("SHAP explainer build", tx, "shap_build_explainer"),
        ("SHAP, 1 patient", tx, "shap_explain_one_patient"),
        ("SHAP, test set", tx, "shap_explain_test_batch"),
        ("KG build", tk, "kg_build"), ("KG check, 1 patient (5 factors)", tk, "kg_check_one_patient"),
        ("KG check, test set", tk, "kg_check_test_batch"),
        ("KG alignment score, test set", tk, "kg_alignment_test_batch")]
n_test = 50736
t = [r"\begin{tabular}{lrrrr}", r"\toprule",
     r"Operation & $n$ & Wall time (ms), mean [95\% CI] & CPU/wall & Peak $\Delta$RSS (MB) \\",
     r"\midrule"]
for lab, df, step in comp:
    r = df[df.step == step]
    if r.empty:
        continue
    r = r.iloc[0]
    rss = r.get("peak_rss_delta_mb_mean")
    rss = "--" if pd.isna(rss) else f"{rss:.1f}"
    t.append(f"{lab} & {int(r.n)} & {ms(r.wall_s_mean)} [{ms(r.wall_s_ci95_low)}, "
             f"{ms(r.wall_s_ci95_high)}] & {r.cpu_s_mean / r.wall_s_mean:.1f} & {rss} \\\\")
t += [r"\bottomrule", r"\end{tabular}"]
write("tab_components.tex", "\n".join(t))

# ------------------------------------------------------------ T4 end-to-end per stage
LAB = {"load_row": "Load record", "predict": "Predict (XGBoost)", "shap": "SHAP (TreeSHAP)",
       "top_k": "Select top-5", "kg_check": "KG check", "kg_alignment": "KG alignment score",
       "llm_report_and_claim_check": "LLM report + claim check", "end_to_end": "End to end"}
so = pd.read_csv(O / "pipeline" / "openai" / "stage_summary.csv").set_index("step")
st = pd.read_csv(O / "pipeline" / "template" / "stage_summary.csv").set_index("step")
t = [r"\begin{tabular}{lrrr}", r"\toprule",
     r"Stage & LLM run, ms [95\% CI] & CPU/wall & Template run, ms [95\% CI] \\", r"\midrule"]
for s, lab in LAB.items():
    a = so.loc[s] if s in so.index else None
    b = st.loc[s] if s in st.index else None
    fa = (f"{ms(a.wall_s_mean)} [{ms(a.wall_s_ci95_low)}, {ms(a.wall_s_ci95_high)}]"
          if a is not None else "not run$^\\dagger$")
    ra = f"{a.cpu_s_mean / a.wall_s_mean:.2f}" if a is not None else "--"
    fb = (f"{ms(b.wall_s_mean)} [{ms(b.wall_s_ci95_low)}, {ms(b.wall_s_ci95_high)}]"
          if b is not None else "--")
    if s == "end_to_end":
        t.append(r"\midrule")
    t.append(f"{lab} & {fa} & {ra} & {fb} \\\\")
na, nb = int(so.loc["end_to_end"].n), int(st.loc["end_to_end"].n)
t += [r"\midrule", f"Measurements $n$ & {na} & & {nb} \\\\", r"\bottomrule", r"\end{tabular}"]
write("tab_end_to_end.tex", "\n".join(t))

# ------------------------------------------------------------ T5 LLM output-format ablation
v2, v1 = j("llm/llm_metrics.json"), j("llm_ablation_jsonmode_prompt_v1/llm_metrics.json")
t = [r"\begin{tabular}{lcc}", r"\toprule",
     r"Metric (18 reports) & v1: JSON mode & v2: strict schema \\", r"\midrule",
     f"First-attempt pass rate & {v1['first_attempt_pass_rate']:.2f} & {v2['first_attempt_pass_rate']:.2f} \\\\",
     f"Final pass rate (1 retry) & {v1['final_pass_rate']:.2f} & {v2['final_pass_rate']:.2f} \\\\",
     f"Mean attempts & {v1['mean_attempts']:.2f} & {v2['mean_attempts']:.2f} \\\\",
     f"Latency per report (s) & {v1['latency_s_mean']:.1f} & {v2['latency_s_mean']:.1f} \\\\",
     f"Prompt tokens & {v1['prompt_tokens_mean']:.0f} & {v2['prompt_tokens_mean']:.0f} \\\\",
     f"Completion tokens & {v1['completion_tokens_mean']:.0f} & {v2['completion_tokens_mean']:.0f} \\\\",
     r"\bottomrule", r"\end{tabular}"]
write("tab_llm_ablation.tex", "\n".join(t))

# ------------------------------------------------------------ T6 SHAP quality
q = j("xai/shap_quality.json")
s1, s2 = q["S1_retrain"], q["S2_perturb"]
t = [r"\begin{tabular}{lccc}", r"\toprule",
     r"Perturbation & Top-5 Jaccard & Same top-1 & Spearman (21 f.) \\", r"\midrule",
     f"Retrain, other seed (5$\\times$) & {s1['seed']['top5_jaccard']:.3f} & {s1['seed']['top1_agreement']:.3f} & {s1['seed']['spearman_all_features']:.3f} \\\\",
     f"Retrain, bootstrap data (5$\\times$) & {s1['bootstrap']['top5_jaccard']:.3f} & {s1['bootstrap']['top1_agreement']:.3f} & {s1['bootstrap']['spearman_all_features']:.3f} \\\\",
     f"One-step input change ({s2['n_neighbours']:,}) & {s2['top5_jaccard']['mean']:.3f} & {s2['top1_same']:.3f} & {s2['spearman_all_features']:.3f} \\\\",
     r"\bottomrule", r"\end{tabular}"]
write("tab_stability.tex", "\n".join(t))

d = q["deletion"]
t = [r"\begin{tabular}{lcccc}", r"\toprule",
     r"Removal order & Del.\ AUC $\downarrow$ & $|\Delta|$ top-5 & Flip@1 & Flip@5 \\", r"\midrule"]
for k, lab in (("shap_signed", "SHAP, signed (local)"), ("shap_abs", "SHAP, $|\\cdot|$ (shown)"),
               ("global", "Global importance"), ("random", "Random (5 orders)")):
    t.append(f"{lab} & {d['D1_auc_mean'][k]:.3f} & {d['D2_abs_logodds_drop_top5_mean'][k]:.2f} & "
             f"{d['D3_decision_flip_after_k']['k=1'][k]:.3f} & {d['D3_decision_flip_after_k']['k=5'][k]:.3f} \\\\")
t += [r"\bottomrule", r"\end{tabular}"]
write("tab_deletion.tex", "\n".join(t))

# ------------------------------------------------------------ T7 overhead
ov = j("pipeline/overhead.json")
t = [r"\begin{tabular}{lrrr}", r"\toprule",
     r"Operation & Without (ms) & With sampler (ms) & $\Delta$ [95\% CI] \\", r"\midrule"]
for k, lab in (("xgb_predict_one", "Predict, 1 patient"), ("shap_one", "SHAP, 1 patient"),
               ("xgb_predict_test_batch", "Predict, test set")):
    e = ov["E2_memory_sampler"][k]
    t.append(f"{lab} & {ms(e['without_sampler_mean_s'])} & {ms(e['with_sampler_mean_s'])} & "
             f"{e['diff_pct']:+.1f}\\% [{ms(e['diff_ci95_s'][0])}, {ms(e['diff_ci95_s'][1])}] ms \\\\")
t += [r"\bottomrule", r"\end{tabular}"]
write("tab_overhead.tex", "\n".join(t))

# ------------------------------------------------------------ numbers used in the text
kg = j("xai/kg_metrics.json")
al = kg["alignment"]
dl = j("model/delong_test.json")
macros = {
    "AUCdiff": f"{dl['auc_diff']:.4f}", "AUCdiffLo": f"{dl['auc_diff_ci95'][0]:.4f}",
    "AUCdiffHi": f"{dl['auc_diff_ci95'][1]:.4f}", "DeLongZ": f"{dl['z']:.2f}",
    "AlignMean": f"{al['mean']:.2f}", "AlignCorrect": f"{al['mean_when_correct']:.2f}",
    "AlignWrong": f"{al['mean_when_wrong']:.2f}", "AlignAUC": f"{al['auc_low_alignment_detects_error']:.2f}",
    "SupportedShare": f"{100 * kg['factor_status_share']['supported']:.1f}",
    "NotInGuideShare": f"{100 * kg['factor_status_share']['not_in_guidelines']:.1f}",
    "LitShare": f"{100 * kg['factor_status_share']['literature_only']:.1f}",
    "ContraShare": f"{100 * kg['factor_status_share']['contradicted']:.2f}",
    "TopOneNotInGuide": f"{100 * kg['top1_status_share']['not_in_guidelines']:.1f}",
    "EtoE": f"{so.loc['end_to_end'].wall_s_mean:.2f}",
    "EtoELo": f"{so.loc['end_to_end'].wall_s_ci95_low:.2f}",
    "EtoEHi": f"{so.loc['end_to_end'].wall_s_ci95_high:.2f}",
    "LLMShare": f"{100 * so.loc['llm_report_and_claim_check'].wall_s_mean / so.loc['end_to_end'].wall_s_mean:.1f}",
    "NonLLMms": f"{1000 * (so.loc['end_to_end'].wall_s_mean - so.loc['llm_report_and_claim_check'].wall_s_mean):.0f}",
    "TemplateEtoEms": f"{1000 * st.loc['end_to_end'].wall_s_mean:.1f}",
    "FidelityR": f"{d['D2_top5_fidelity_pearson_r']:.3f}",
    "TimerFloorus": f"{1e6 * ov['E1_timer_floor']['median_s']:.2f}",
}
write("numbers.tex", "\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in macros.items()))

# ------------------------------------------------------------ F1 stage latency (log scale)
stages = [s for s in LAB if s != "end_to_end" and s in so.index] + ["end_to_end"]
fig, ax = plt.subplots(figsize=(3.4, 2.1))
y = range(len(stages))[::-1]
vals = [1000 * so.loc[s].wall_s_mean for s in stages]
err = [[1000 * (so.loc[s].wall_s_mean - so.loc[s].wall_s_ci95_low) for s in stages],
       [1000 * (so.loc[s].wall_s_ci95_high - so.loc[s].wall_s_mean) for s in stages]]
ax.barh(list(y), vals, xerr=err, color=C[0], height=0.55, error_kw={"ecolor": INK, "lw": 0.8},
        edgecolor="white", linewidth=2)
ax.set_xscale("log")
ax.set_yticks(list(y), [LAB[s] for s in stages])
for yi, v in zip(y, vals):
    ax.text(v * 1.25, yi, f"{v:,.1f} ms" if v < 1000 else f"{v / 1000:.1f} s", va="center",
            color=INK, fontsize=7)
ax.set_xlim(0.5, 2e5)
ax.set_xticks([1, 100, 1e4], ["1 ms", "100 ms", "10 s"])
ax.set_xlabel("Wall time per patient (log scale)")
ax.grid(axis="y", visible=False)
fig.tight_layout()
fig.savefig(FIG / "stage_latency.pdf")
print("wrote stage_latency.pdf")

# ------------------------------------------------------------ F2 deletion curves
cv = pd.read_csv(O / "xai" / "deletion_curves.csv")
fig, ax = plt.subplots(figsize=(3.4, 2.3))
for (k, lab), col, ls in zip((("shap_signed", "SHAP, signed"), ("shap_abs", "SHAP, |value|"),
                              ("global", "Global ranking"), ("random", "Random")), C,
                             ("-", "--", "-.", ":")):
    ax.plot(cv.k_removed, cv[k], ls, color=col, label=lab)
ax.axhline(0, color=INK2, lw=0.6)
ax.set_xlabel("Features removed")
ax.set_ylabel("Remaining share of deviation\nfrom background (log-odds)")
ax.legend(fontsize=7, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout()
fig.savefig(FIG / "deletion_curves.pdf")
print("wrote deletion_curves.pdf")

shutil.copy(O / "xai" / "shap_summary.png", FIG / "shap_summary.png")
print("copied shap_summary.png")
