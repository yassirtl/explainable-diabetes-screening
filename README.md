# Explainable diabetes detection: pipeline code

Code, data and measurements for the paper *Explainable Diabetes Risk Screening from Survey Data:
Measuring Faithfulness, Guideline Alignment, Verified LLM Reports and System Cost* (INF-2204, UiT).
A browsable test run is in `demo/index.html` (open it in a browser).

**Not in this repository, on purpose:** files that link the clinician-study cases (C01–C18) to patient
IDs, so the study stays blinded, and three intermediate CSVs over 10 MB. `./run_all.sh` regenerates
all of them. Data: CDC Diabetes Health Indicators, UCI Machine Learning Repository,
doi:10.24432/C53919 (CC BY 4.0).

Everything for the paper is in this folder. The data is BRFSS 2015 (`diabetes_dataset.csv`, with the fixed `split` column). **Never re-split it.**

## Run

```bash
pip3 install -r requirements-lock.txt      # exact versions used in the paper; macOS also: brew install libomp
./run_all.sh                                           # offline: template reports, no API key
PROVIDER=openai ./run_all.sh      # real LLM; put OPENAI_API_KEY and OPENAI_MODEL in .env (never share it)
```
`REPEATS=30` (the default) is the number of timing repeats. **Final timing numbers must come from the team's agreed machine.** Everything in `outputs/` right now comes from one laptop.

## Steps, code and outputs

| Step | Owner | Code | Main outputs (`outputs/…`) |
|---|---|---|---|
| 2 Detection model | M2 | `member2_model/train.py` | `model/` contract files `model.json`, `features.txt`, `predictions.csv`, `threshold.txt`, `timings.csv`, `baseline.pkl`; plus `metrics.csv`, `delong_test.json` |
| 2b Tuning / operating points | M2 | `tune.py`, `operating_points.py` | `model/tuning_summary.json`, `model/operating_points.csv` |
| 3 SHAP | M1 | `member1_xai/shap_explain.py` | `xai/shap_values.csv`, `top_factors.csv`, `xai_metrics.csv`, `global_importance.csv`, `shap_summary.png`, `timings.csv` |
| 3b SHAP quality | M1 | `member1_xai/shap_quality.py` | `xai/shap_quality.json` (stability: refits + input noise; deletion test), `stability_*.csv`, `deletion_curves.csv`, `deletion_curve.png` |
| 4 Knowledge-graph check | M1 | `member1_xai/knowledge_graph.py`, `kg_data.json` | `xai/kg_check.csv`, `kg_alignment.csv` (alignment score per patient), `kg_metrics.json`, `kg_feature_summary.csv`, `knowledge_graph.graphml` |
| 5 LLM report + claim check | M1 | `member1_xai/llm_report.py`, `tests/test_claim_check.py` | `llm/reports.md`, `reports.jsonl`, `claim_check.csv`, `llm_metrics.json` |
| 6 Clinician validation | M3 | `member3_validation/select_cases.py`, `build_form.py`, `score_answers.py` | `validation/cases.csv`, `clinician_form.md`, `answers_template.csv`, `answer_key.csv` (**private**) |
| Systems: end-to-end | all | `pipeline/run_pipeline.py` | `pipeline/<provider>/stage_summary.csv`, `llm_calls.csv` |

## Decisions already made (change only as a team)

- **Threshold:** recall ≥ 0.80 on the training CV, which gives **0.135** (close to the 13.9% base rate). Max-F1 (0.231) is kept as a sensitivity analysis in `outputs/model_f1_threshold/`.
- **Model:** default XGBoost. A 30-trial tuning search gained only +0.0005 CV AUC.
- **SHAP:** `TreeExplainer`, `tree_path_dependent`, values in **log-odds**. base + sum(SHAP) = margin. Top-k = 5.
- **Knowledge graph:** every fact in `kg_data.json` is cited to the ADA Standards of Care 2026 or a verified meta-analysis. Each factor gets one of 4 verdicts: `supported`, `literature_only`, `not_in_guidelines` (flag), or `contradicted` (flag: the SHAP direction is opposite to the evidence in a clear high-risk or low-risk value range).
- **LLM report claim check** (no LLM involved in the check): every claim must be one of the top-k factors, with the SHAP direction and the graph verdict copied correctly. The only numbers allowed are the risk and the threshold. Every top-k factor must be covered, and no diagnosis may be stated. There is 1 retry with the error list. All 6 injected error types are caught (`tests/test_claim_check.py`).
- **Clinician cases:** 18 cases (8 true positives, 7 true negatives, 1 confident miss, 1 miss near the threshold, 1 false alarm), drawn at random within each stratum (seed 42), shuffled, and coded C01–C18.

## Still to do

1. **Member 3 - send the form:**
   1. Fill in every `TODO` in `member3_validation/study_info.json` (names, contact, ethics status...). Ask the course lead whether an anonymous expert survey on public data needs ethics review; write the answer in `ethics`.
   2. `python3 member3_validation/build_form.py` - it prints NOT READY until no TODO is left.
   3. script.google.com -> New project -> paste `outputs/validation/google_form.gs` -> Run `createForm` -> share link is in the log. Do one test submission yourself, then delete it in Responses.
   4. After answers arrive: Responses -> Link to Sheets -> download CSV -> `python3 member3_validation/import_responses.py <csv>` -> `python3 member3_validation/score_answers.py`.
   5. Never share `answer_key.csv` or `.env`.
2. **Team:** agree the fixed timing machine and thread count, then run `./run_all.sh` there.

## Paper (`paper/`)
- `main.tex` (IEEEtran, compile on Overleaf: upload the whole `paper/` folder), `references.bib`.
- Every table and the numbers in `generated/numbers.tex` come from `outputs/` via `python3 paper/build_assets.py` (also the last step of `run_all.sh`). Numbers typed in the prose carry a `% SRC` comment naming their source file.
- Red `[TODO: ...]` marks what is still missing: author names, clinician results (RQ6), who reviewed the knowledge graph, the fixed-machine rerun. All references are verified against their DOI or arXiv record.
