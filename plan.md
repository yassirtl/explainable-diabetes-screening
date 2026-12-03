# Project plan: what we did, from start to end

Paper: *Explainable Diabetes Risk Screening from Survey Data: Measuring Faithfulness, Guideline
Alignment, Verified LLM Reports and System Cost* (INF-2204, UiT).
Team: Member 1 (explanations, knowledge graph, LLM), Member 2 (detection model), Member 3
(clinician validation). Every step below is scripted; `./run_all.sh` reruns steps 2–9 in order.

Status legend: **Done**, **Open** (still to do).

---

## Phase 0: Framing

| # | Step | Result | Status |
|---|---|---|---|
| 0.1 | Read the team roadmap (`Project roadmap.pdf`) and the course lectures (`Phd-Course/`: introduction, literature review, system analysis, experimental design) | Course requirements and grading criteria listed: literature review, system analysis, design of experiments, completeness, data presentation, insights | Done |
| 0.2 | Choose the system and the question | Explainable diabetes screening: survey answers → risk → explanation → guideline check → LLM report → clinician check, with every step measured | Done |
| 0.3 | Write research questions | RQ1 detection, RQ2 explanation quality, RQ3 guideline alignment, RQ4 verified LLM reports, RQ5 system cost, RQ6 clinician validation | Done |
| 0.4 | Fix the measurement rules | Fixed machine, warm-up discarded, ≥ 30 repeats, mean ± 95% CI, log hardware and versions | Done (rerun on the fixed machine still **Open**) |

## Phase 1: Data

| # | Step | Result | Status |
|---|---|---|---|
| 1.1 | Get the data | CDC Diabetes Health Indicators (BRFSS 2015, UCI, doi:10.24432/C53919): 253,680 respondents, 21 self-reported answers, label = diabetes or prediabetes (13.9%) | Done |
| 1.2 | Fix one train/test split | Stratified 80/20, seed 42, stored as a `split` column in `diabetes_dataset.csv` (202,944 / 50,736). Never re-split | Done |
| 1.3 | Plain-language labels | `common/labels.py` turns codes into readable values (e.g. age 10 → "65-69") | Done |

## Phase 2: Detection model (Member 2) – RQ1

| # | Step | Result | Status |
|---|---|---|---|
| 2.1 | Baseline | Logistic regression (standardised, C = 1) | Done |
| 2.2 | Main model | XGBoost, 178 trees (mean of 5-fold early-stopping optima) | Done |
| 2.3 | Tuning check | 30-trial random search gained only +0.0005 CV AUC → kept defaults | Done |
| 2.4 | Threshold | Lowest score keeping out-of-fold training recall ≥ 0.80 → 0.135 (no resampling, so probabilities stay calibrated) | Done |
| 2.5 | Evaluate on the test set | ROC-AUC 0.835 [0.830, 0.839], recall 0.807, precision 0.308, specificity 0.706, NPV 0.958, accuracy 0.720 | Done |
| 2.6 | Compare models | Paired DeLong test: XGBoost − LR = 0.008 AUC, p = 3.4e-24 | Done |
| 2.7 | Operating points | Precision/recall at recall 0.6/0.7/0.8/0.9 and max-F1 (`operating_points.csv`) | Done |
| 2.8 | Multi-seed check (course red flag: single seed) | 11 trained models: AUC 0.834 ± 0.0007, recall 0.796–0.811 | Done |

Code: `member2_model/`. Outputs: `outputs/model/`.

## Phase 3: Explanations (Member 1) – RQ2

| # | Step | Result | Status |
|---|---|---|---|
| 3.1 | SHAP | Exact TreeSHAP, log-odds, top-5 factors per patient; base + sum = model output | Done |
| 3.2 | Stability | Retrain with 5 seeds and 5 bootstraps; ±1 step on 7 ordinal answers. Top-5 Jaccard 0.92–0.96, signs always kept | Done |
| 3.3 | Faithfulness (deletion test) | 4 removal orders on 1,796 patients. Removing the shown top-5 moves risk 2.7× more than 5 random answers; fidelity r = 0.994 | Done |

Code: `member1_xai/shap_explain.py`, `shap_quality.py`. Outputs: `outputs/xai/`.

## Phase 4: Knowledge graph and guideline check (Member 1) – RQ3

| # | Step | Result | Status |
|---|---|---|---|
| 4.1 | Build the graph | 51 nodes, 52 links: answer → measures → risk concept → raises risk of → diabetes, each fact cited (ADA Standards of Care 2026, meta-analyses, Bang 2009) | Done |
| 4.2 | Check each SHAP reason | 4 verdicts: supported, literature only, not in guidelines, contradicted | Done |
| 4.3 | Alignment score | Share of the top-5 weight on supported factors. Mean 0.69, but higher for wrong predictions (error-detection AUC 0.38): alignment = plausibility, not correctness | Done |
| 4.4 | External review of the graph | Who checks the cited facts | **Open** |

Code: `member1_xai/knowledge_graph.py`, `kg_data.json`.

## Phase 5: LLM reports and claim check (Member 1) – RQ4

| # | Step | Result | Status |
|---|---|---|---|
| 5.1 | Report generator | LLM receives only risk, threshold, top-5 factors, directions and graph verdicts; writes summary + one claim per factor + caveat | Done |
| 5.2 | Deterministic claim checker (no AI) | Each claim must name a top-5 factor with the right direction and verdict; only the risk and threshold may appear as numbers; all factors covered; no diagnosis. One retry with the error list | Done |
| 5.3 | Test the checker | 6 injected error types, all caught (`tests/test_claim_check.py`) | Done |
| 5.4 | Output-format comparison | Free JSON (v1): 0% first-attempt pass; strict schema (v2): 100%, 2.2× faster, fewer tokens | Done |
| 5.5 | New-case test | 5 new patients with diabetes (N01–N05, not in the study): 5/5 passed; found 3 weaknesses (leaked internal labels, no age-35 ADA note for a missed patient, confusing wording) | Done (fixes **Open**) |

Code: `member1_xai/llm_report.py`. Outputs: `outputs/llm/`, `outputs/new_cases/`.

## Phase 6: Clinician validation (Member 3) – RQ6

| # | Step | Result | Status |
|---|---|---|---|
| 6.1 | Select cases | 18 cases (8 TP, 7 TN, 1 FP, 2 FN), random within groups (seed 42), shuffled, coded C01–C18; answer key kept private | Done |
| 6.2 | Build the form | Consent page, 3 background questions, per case: agree?, incorrect statement?, usefulness 1–5, comments; System Causability Scale. Rendered as Markdown, Google Apps Script and CSV template | Done |
| 6.3 | Scoring | Import Google Forms CSV; agreement, error detection, Fleiss' κ, Krippendorff's α, SCS; tested against published examples | Done |
| 6.4 | Fill `study_info.json` (names, contact, ethics) and send the form | | **Open** |
| 6.5 | Collect answers, run `score_answers.py`, write results into the paper | | **Open** |

Code: `member3_validation/`. Outputs: `outputs/validation/`.

## Phase 7: System cost and measurement – RQ5

| # | Step | Result | Status |
|---|---|---|---|
| 7.1 | System analysis | Scope, actors, inputs/outputs, data-flow diagram, deployment table, workloads W1 (one patient) and W2 (batch), assumptions, capacity model | Done |
| 7.2 | Per-stage cost | Wall time, CPU time, peak memory for every stage, 30 repeats after warm-up | Done |
| 7.3 | End-to-end run | 11.1 s per patient with the LLM (99.8% of it is the LLM); 19 ms without | Done |
| 7.4 | Instrumentation overhead | Timer floor 0.18 µs; memory sampler +3% on single-patient steps, none on batch; first call 1.3× slower → warm-up justified | Done |
| 7.5 | Control of system state | Each run logs code commit, start time, load average, CPU clock, power source, thread settings; versions pinned in `requirements-lock.txt` | Done |
| 7.6 | Thread-count experiment (1/4/8 threads) to explain the high CPU/wall ratio | | **Open** (optional) |
| 7.7 | Rerun everything on the agreed fixed machine | `./run_all.sh` | **Open** |

Code: `pipeline/`, `common/timing.py`. Outputs: `outputs/pipeline/`.

## Phase 8: Paper

| # | Step | Result | Status |
|---|---|---|---|
| 8.1 | Draft in IEEEtran | Abstract, Introduction, Related Work, System Analysis, Experimental Design, Results, Discussion and threats, Conclusion, Reproducibility | Done |
| 8.2 | Tables and figures from data | `paper/build_assets.py` writes all tables, figures and numbers from `outputs/` | Done |
| 8.3 | Verify every reference | All 27 entries checked against Crossref/DataCite/arXiv. Two that do not exist (Göttisheim 2025, Van 2026) replaced by Bayer et al. 2026. NEURON checked against its full text | Done |
| 8.4 | Keep the literature review short | 7 closest papers; other citations credit methods we use | Done |
| 8.5 | Check against the course lectures | Lecture 1 (grading criteria), 2 (paper structure, red flags), 3 (system analysis), 4 (variables, workloads, instrumentation, repeatability) all covered | Done |
| 8.6 | Answer the 14 TODOs | Author names and e-mails, clinician results (7), knowledge-graph reviewer, fixed-machine rerun (3) | **Open** |
| 8.7 | Compile on Overleaf and check 8–12 pages | | **Open** |

## Phase 9: Sharing

| # | Step | Result | Status |
|---|---|---|---|
| 9.1 | Test-run web pages | Study cases (no true diagnoses) and 5 new cases (with diagnoses), built by `pipeline/build_demo_page.py` | Done |
| 9.2 | Public repository | github.com/yassirtl/explainable-diabetes-screening, with README, CLAUDE.md (project rules), pinned versions | Done |
| 9.3 | Decide what else to publish: answer key (after the clinician study?), course slides (needs the lecturer's permission?) | | **Open** – team decision |
| 9.4 | Oral presentation | | **Open** |

---

## What is left, in order

1. Member 3: fill `study_info.json`, send the form, collect answers, score them (6.4–6.5).
2. Team: agree the fixed machine and rerun `./run_all.sh` there (7.7), then update the paper.
3. Optional: thread-count experiment (7.6); fix the 3 LLM report weaknesses (5.5).
4. Fill the 14 TODOs, compile on Overleaf, check page count (8.6–8.7).
5. Decide on publishing the answer key and slides (9.3); prepare the oral presentation (9.4).
