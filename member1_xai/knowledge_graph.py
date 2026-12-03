#!/usr/bin/env python3
"""
Step 4 - Knowledge-graph check of SHAP explanations (Member 1).

Graph (networkx, built from kg_data.json):
  Feature --MEASURES--> RiskConcept --{INCREASES_RISK_OF | ASSOCIATED_WITH}--> Outcome
  RiskConcept --SUPPORTED_BY--> Source (ADA Standards 2026 sections, meta-analyses)

Verdict for one SHAP factor (feature, patient value, SHAP sign):
  not_in_guidelines  feature has no verified guideline / meta-analysis support      -> FLAG
  contradicted       supported concept, but in a clear high-risk (low-risk) value range
                     the SHAP value pushes risk down (up)                           -> FLAG
  supported          ADA names the concept and the direction is consistent (or not testable)
  literature_only    meta-analysis / ADA risk test only, direction consistent (or not testable)

Alignment score per patient (roadmap step 4: "compare with SHAP: alignment score per patient"),
over the patient's top-k factors, weighted by |SHAP| so a factor counts as much as it moved
the estimate:
  alignment          = sum|SHAP| of `supported` factors / sum|SHAP| of top-k factors   (0..1)
                       share of the explanation backed by the ADA guideline with a consistent
                       direction. Main score.
  evidence_alignment = same, counting `supported` + `literature_only`                    (0..1)
  contradicted_share = sum|SHAP| of `contradicted` factors / sum|SHAP| of top-k            (0..1)
  n_supported        = number of supported factors among the top-k (unweighted variant)
It measures agreement with the guideline, not correctness: a patient's prediction can be right
for reasons the guideline does not list. We test whether it separates correct from wrong
predictions (ROC-AUC, Mann-Whitney) instead of assuming it does.

Usage:  python3 member1_xai/knowledge_graph.py --top-k 5
Reads:  outputs/xai/top_factors.csv      Writes: outputs/xai/kg_check.csv,
        kg_alignment.csv, kg_metrics.json, kg_feature_summary.csv, knowledge_graph.graphml, timings
"""
import argparse
import json
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.io import ROOT  # noqa: E402
from common.timing import summarize, timed, write_json  # noqa: E402

DATA = Path(__file__).resolve().parent / "kg_data.json"
OUT = ROOT / "outputs" / "xai"
FLAGGED = {"not_in_guidelines", "contradicted"}


class KnowledgeGraph:
    def __init__(self, spec):
        self.spec = spec
        self.g = nx.DiGraph()
        out = spec["outcome"]
        self.g.add_node(out, kind="Outcome")
        for sid, text in spec["sources"].items():
            self.g.add_node(sid, kind="Source", citation=text)
        for feat, f in spec["features"].items():
            c = f["concept"]
            self.g.add_node(feat, kind="Feature")
            self.g.add_node(c, kind="RiskConcept")
            self.g.add_edge(feat, c, relation="MEASURES")
            if f["status"] != "not_in_guidelines":
                rel = "INCREASES_RISK_OF" if f["status"] == "supported" else "ASSOCIATED_WITH"
                self.g.add_edge(c, out, relation=rel, status=f["status"])
            for s in f["sources"]:
                self.g.add_edge(c, s, relation="SUPPORTED_BY")
        self._cache = {}

    @classmethod
    def load(cls, path=DATA):
        return cls(json.loads(Path(path).read_text()))

    @staticmethod
    def _in(rng, v):
        return rng is not None and rng[0] <= v <= rng[1]

    def check(self, feature, value, shap):
        f = self.spec["features"].get(feature)
        if f is None:
            return {"kg_status": "not_in_guidelines", "kg_concept": "", "kg_fact": "Unknown feature.",
                    "kg_source": "", "kg_expected": "untested"}
        # graph query: is there a path Feature -> Concept -> Outcome?
        has_path = nx.has_path(self.g, feature, self.spec["outcome"])
        status = f["status"] if has_path else "not_in_guidelines"
        v = float(value)
        expected = ("increases" if self._in(f["high_risk"], v) else
                    "decreases" if self._in(f["low_risk"], v) else "untested")
        fact = f["fact"]
        if status != "not_in_guidelines" and expected != "untested":
            actual = "increases" if shap > 0 else "decreases"
            if actual != expected:
                status = "contradicted"
                fact = (f"{fact} For this patient's value the evidence expects the factor to "
                        f"{'increase' if expected == 'increases' else 'decrease'} risk, but the "
                        f"model uses it in the opposite direction.")
        return {"kg_status": status, "kg_concept": f["concept"], "kg_fact": fact,
                "kg_source": "; ".join(f["sources"]) if f["sources"] else "none",
                "kg_expected": expected}

    def check_frame(self, factors: pd.DataFrame):
        res = [self.check(r.feature, r.feature_value, r.shap_logodds) for r in factors.itertuples()]
        return pd.concat([factors.reset_index(drop=True), pd.DataFrame(res)], axis=1)

    @staticmethod
    def alignment(chk: pd.DataFrame):
        """Per-patient alignment scores from check_frame output (see module docstring)."""
        ids, inv = np.unique(chk.ID.to_numpy(), return_inverse=True)
        st = chk.kg_status.to_numpy()
        w = np.abs(chk.shap_logodds.to_numpy(float))
        sup, lit, con = st == "supported", st == "literature_only", st == "contradicted"
        tot = np.bincount(inv, w)
        return pd.DataFrame({"alignment": np.bincount(inv, w * sup) / tot,
                             "evidence_alignment": np.bincount(inv, w * (sup | lit)) / tot,
                             "contradicted_share": np.bincount(inv, w * con) / tot,
                             "n_supported": np.bincount(inv, sup).astype(int)},
                            index=pd.Index(ids, name="ID"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=30)
    ap.add_argument("--top-k", type=int, default=5)
    args = ap.parse_args()
    timings = []
    rows, kg = timed("kg_build", KnowledgeGraph.load, args.repeats, member="M1")
    timings += rows

    tf = pd.read_csv(OUT / "top_factors.csv")
    tf = tf[tf["rank"] <= args.top_k]
    one = tf[tf.ID == tf.ID.iloc[0]]
    rows, _ = timed("kg_check_one_patient", lambda: kg.check_frame(one), args.repeats,
                    track_mem=False, member="M1")
    timings += rows
    rows, chk = timed("kg_check_test_batch", lambda: kg.check_frame(tf), max(1, min(args.repeats, 3)),
                      member="M1")
    timings += rows
    chk.to_csv(OUT / "kg_check.csv", index=False)
    rows, al = timed("kg_alignment_test_batch", lambda: KnowledgeGraph.alignment(chk),
                     max(1, min(args.repeats, 3)), member="M1")
    timings += rows
    nx.write_graphml(kg.g, OUT / "knowledge_graph.graphml")

    chk["flagged"] = chk.kg_status.isin(FLAGGED)
    per_patient = chk.groupby("ID").flagged.agg(["any", "sum"])
    preds = pd.read_csv(ROOT / "outputs" / "model" / "predictions.csv").set_index("ID")
    per_patient = per_patient.join(preds)
    per_patient["correct"] = per_patient.y_true == per_patient.y_pred
    top1 = chk[chk["rank"] == 1]
    al = al.join(preds)
    al["outcome"] = np.select([(al.y_true == 1) & (al.y_pred == 1), (al.y_true == 0) & (al.y_pred == 1),
                               (al.y_true == 1) & (al.y_pred == 0)], ["TP", "FP", "FN"], "TN")
    al["correct"] = (al.y_true == al.y_pred).astype(int)
    al.to_csv(OUT / "kg_alignment.csv")
    a = al.alignment.to_numpy()
    h95 = stats.t.ppf(0.975, len(a) - 1) * a.std(ddof=1) / np.sqrt(len(a))
    alignment_metrics = {
        "definition": "sum|SHAP| of ADA-supported top-k factors / sum|SHAP| of top-k factors",
        "mean": float(a.mean()), "ci95": [float(a.mean() - h95), float(a.mean() + h95)],
        "median": float(np.median(a)),
        "quartiles": [float(q) for q in np.quantile(a, [0.25, 0.5, 0.75])],
        "share_fully_aligned": float((a >= 0.999).mean()),
        "share_below_0.5": float((a < 0.5).mean()),
        "evidence_alignment_mean": float(al.evidence_alignment.mean()),
        "contradicted_share_mean": float(al.contradicted_share.mean()),
        "mean_n_supported": float(al.n_supported.mean()),
        "by_outcome": al.groupby("outcome")[["alignment", "evidence_alignment"]].mean()
                        .round(4).to_dict(orient="index"),
        "mean_when_correct": float(al[al.correct == 1].alignment.mean()),
        "mean_when_wrong": float(al[al.correct == 0].alignment.mean()),
        "mannwhitney_correct_vs_wrong_p": float(stats.mannwhitneyu(
            al[al.correct == 1].alignment, al[al.correct == 0].alignment).pvalue),
        "auc_low_alignment_detects_error": float(roc_auc_score(1 - al.correct, -al.alignment)),
        "note": "AUC 0.5 = alignment carries no information about whether the model is wrong."}
    metrics = {
        "n_patients": int(chk.ID.nunique()), "top_k": args.top_k,
        "factor_status_share": chk.kg_status.value_counts(normalize=True).round(4).to_dict(),
        "top1_status_share": top1.kg_status.value_counts(normalize=True).round(4).to_dict(),
        "patients_with_any_flag": float(per_patient["any"].mean()),
        "mean_flags_per_patient": float(per_patient["sum"].mean()),
        "flag_rate_when_model_correct": float(per_patient[per_patient.correct]["any"].mean()),
        "flag_rate_when_model_wrong": float(per_patient[~per_patient.correct]["any"].mean()),
        "mean_flags_when_model_correct": float(per_patient[per_patient.correct]["sum"].mean()),
        "mean_flags_when_model_wrong": float(per_patient[~per_patient.correct]["sum"].mean()),
        "graph_nodes": kg.g.number_of_nodes(), "graph_edges": kg.g.number_of_edges(),
        "alignment": alignment_metrics,
    }
    write_json(OUT / "kg_metrics.json", metrics)
    fs = (chk.groupby(["feature", "kg_status"]).size().unstack(fill_value=0)
          .assign(total=lambda d: d.sum(axis=1)).sort_values("total", ascending=False))
    fs.to_csv(OUT / "kg_feature_summary.csv")

    tdf = pd.DataFrame(timings)
    tdf.to_csv(OUT / "kg_timings.csv", index=False)
    summarize(tdf).to_csv(OUT / "kg_timings_summary.csv", index=False)
    print(json.dumps(metrics, indent=2))
    print("\nTop-k factor verdicts by feature:")
    print(fs.to_string())
    print(summarize(tdf)[["step", "n", "wall_s_mean", "wall_s_ci95_low", "wall_s_ci95_high"]]
          .to_string(index=False))


if __name__ == "__main__":
    main()
