# CLAUDE.md

Guidance for Claude Code (and any contributor) working in this repository. The README has the
step-by-step pipeline table and the decisions already made; read it first.

## What this is
Course project (INF-2204, UiT) and paper: *Explainable Diabetes Risk Screening from Survey Data:
Measuring Faithfulness, Guideline Alignment, Verified LLM Reports and System Cost*.
Pipeline: BRFSS 2015 survey answers -> XGBoost risk model -> TreeSHAP explanation -> knowledge-graph
check against ADA guidelines -> LLM report -> deterministic claim check -> clinician validation.
Every stage is timed. The course grades: literature review, system analysis, design of experiments,
completeness of execution, data presentation, insights.

## Commands
```bash
./run_all.sh                                # everything, offline (template reports, no API key)
PROVIDER=openai ./run_all.sh                # with the real LLM (needs .env)
python3 tests/test_claim_check.py           # 6 injected error types must all be caught
python3 tests/test_alignment.py
python3 tests/test_validation_pipeline.py   # Fleiss/Krippendorff against published examples + dry run
python3 paper/build_assets.py               # paper tables, figures, generated/numbers.tex
python3 pipeline/build_demo_page.py [--mode new]   # demo/index.html (study) or demo/new_cases.html
```
Run Python scripts from the repository root; shared helpers are in `common/` (`io.py` loads the
model hand-over, `labels.py` turns survey codes into plain language, `timing.py` measures).

## Rules that must not be broken
- **Secrets.** Never read, print, log or commit `.env` (it holds `OPENAI_API_KEY`, `OPENAI_MODEL`).
  To check configuration, test only whether a variable is set.
- **Clinician-study blinding.** Never commit or show clinicians anything that links a case code
  (C01-C18) to a patient ID or a true label: `outputs/validation/answer_key.csv`, `cases.csv`,
  `outputs/llm/reports.jsonl`, `claim_check.csv` (and the ablation copies) are git-ignored for this
  reason. Pages or forms for clinicians must not contain `y_true`, `Diabetes_binary` or outcomes.
  The 5 demo cases N01-N05 (`outputs/new_cases/`) are outside the study and may show labels.
- **Data split.** `diabetes_dataset.csv` carries a fixed `split` column (stratified 80/20, seed 42).
  Never re-split; all model selection uses the training part only.
- **Fixed decisions** (README, "Decisions already made"): threshold = recall >= 0.80 on training
  out-of-fold predictions (0.135); SHAP in log-odds, path-dependent, top-k = 5; four guideline
  verdicts; one LLM retry. Change them only if the team agrees, then rerun everything.
- **Course material** (`Phd-Course/`) and the team roadmap PDF are private: never commit them.
- The repository is public: every push is published immediately.

## Measurement protocol
One warm-up run, then >= 30 repetitions; report mean with 95% CI and n; log the environment
(`env.json` next to every output). Final timings must come from the team's agreed fixed machine,
not a laptop. The memory sampler adds about 3% to single-patient operations, so per-patient
end-to-end runs are timed without it. Paired comparisons: DeLong (AUC), Wilcoxon (per patient),
Welch (A/B timing), Mann-Whitney (groups); alpha = 0.05, two-sided.

## Paper (`paper/`)
- IEEEtran, compiled on Overleaf (no local LaTeX); LaTeX build files are git-ignored.
- Never hand-edit `paper/generated/` or `paper/figures/`: regenerate with `build_assets.py`.
  Numbers typed into the prose carry a `% SRC <file>` comment; re-check them after a rerun.
- `\TODO{...}` prints in red and marks what only the team can supply (authors, clinician results,
  fixed-machine rerun). Do not invent content to remove a TODO.
- References: the literature review is kept to the 7 closest papers; other citations credit methods
  we use. Every entry is verified against its DOI (Crossref/DataCite) or arXiv record. Never add a
  reference that cannot be found in a primary record.

## Style
Code: plain Python scripts with argparse, outputs under `outputs/<stage>/`, one docstring at the top
saying what the script reads and writes. Writing: short, exact, numbers with their n and CI; state
limitations plainly.
