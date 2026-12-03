#!/usr/bin/env bash
# Runs the whole project in order. Usage:
#   ./run_all.sh                      # offline (template reports, no API key needed)
#   PROVIDER=openai ./run_all.sh      # real LLM: OPENAI_API_KEY and OPENAI_MODEL are read from .env
# REPEATS (default 30) controls the timing repeats; use the team's fixed machine for final numbers.
set -euo pipefail
cd "$(dirname "$0")"
PROVIDER="${PROVIDER:-template}"
REPEATS="${REPEATS:-30}"

echo "== 2. Detection model (Member 2)";      python3 member2_model/train.py --repeats "$REPEATS" --n-boot 1000 --n-jobs 4
echo "== 2b. Operating points";               python3 member2_model/operating_points.py
echo "== 3. SHAP (Member 1)";                 python3 member1_xai/shap_explain.py --repeats "$REPEATS"
echo "== 3b. SHAP stability + deletion tests"; python3 member1_xai/shap_quality.py --n-jobs 4
echo "== 4. Knowledge-graph check";           python3 member1_xai/knowledge_graph.py --repeats "$REPEATS"
echo "== 6a. Case selection (Member 3)";      python3 member3_validation/select_cases.py
echo "== 5. LLM reports + claim check";       python3 member1_xai/llm_report.py --provider "$PROVIDER"
echo "== Claim-check mutation tests";         python3 tests/test_claim_check.py
echo "== Alignment score test";              python3 tests/test_alignment.py
echo "== 6b. Clinician form";                 python3 member3_validation/build_form.py
echo "== Validation scoring tests";           python3 tests/test_validation_pipeline.py
echo "== End-to-end pipeline timing";         python3 pipeline/run_pipeline.py --provider "$PROVIDER" --repeats "$REPEATS"
echo "== Instrumentation overhead";           python3 pipeline/measure_overhead.py
echo "== Paper tables + figures";             python3 paper/build_assets.py
echo "== Test-run web page (demo/index.html)"; python3 pipeline/build_demo_page.py
echo "Done. Outputs in outputs/, paper assets in paper/generated and paper/figures."
