"""Hand-computed check of the knowledge-graph alignment score. Run: python3 tests/test_alignment.py"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from member1_xai.knowledge_graph import KnowledgeGraph  # noqa: E402

chk = pd.DataFrame({
    "ID": [1, 1, 1, 2, 2],
    "shap_logodds": [0.6, -0.3, 0.1, 0.5, 0.5],
    "kg_status": ["supported", "not_in_guidelines", "literature_only", "contradicted", "supported"]})
a = KnowledgeGraph.alignment(chk)
# patient 1: |SHAP| total 1.0 -> supported 0.6, evidence 0.7, contradicted 0
assert abs(a.loc[1, "alignment"] - 0.6) < 1e-12 and abs(a.loc[1, "evidence_alignment"] - 0.7) < 1e-12
assert a.loc[1, "contradicted_share"] == 0 and a.loc[1, "n_supported"] == 1
# patient 2: total 1.0 -> supported 0.5, contradicted 0.5
assert abs(a.loc[2, "alignment"] - 0.5) < 1e-12 and abs(a.loc[2, "contradicted_share"] - 0.5) < 1e-12
print("PASS alignment score")
