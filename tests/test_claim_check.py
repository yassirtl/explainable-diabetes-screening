#!/usr/bin/env python3
"""Mutation tests for the claim checker: a correct report must pass, and each kind of
injected error must be caught. Run: python3 tests/test_claim_check.py"""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from member1_xai.llm_report import TemplateProvider, claim_check  # noqa: E402

CASE = {
    "case_id": "T1", "probability_pct": 27.2, "threshold_pct": 13.5, "flagged": True,
    "factors": [
        {"feature": "HighBP", "description": "High blood pressure", "patient_value": "yes",
         "direction": "increases", "shap_logodds": 0.6, "guideline": "supported",
         "guideline_fact": "f", "source": "s"},
        {"feature": "GenHlth", "description": "Self-rated general health", "patient_value": "fair",
         "direction": "increases", "shap_logodds": 0.5, "guideline": "not_in_guidelines",
         "guideline_fact": "f", "source": "s"},
        {"feature": "Age", "description": "Age group", "patient_value": "25-29",
         "direction": "decreases", "shap_logodds": -0.4, "guideline": "supported",
         "guideline_fact": "f", "source": "s"},
    ],
}


def mutate(fn):
    out, _ = TemplateProvider().generate(CASE)
    out = copy.deepcopy(out)
    fn(out)
    return claim_check(CASE, out)


MUTATIONS = {
    "flipped direction": lambda o: o["claims"][0].update(direction="decreases"),
    "wrong guideline label": lambda o: o["claims"][1].update(guideline="supported"),
    "invented factor": lambda o: o["claims"].append(
        {"feature": "Smoker", "direction": "increases", "guideline": "supported", "text": "x"}),
    "missing factor": lambda o: o["claims"].pop(2),
    "invented percentage": lambda o: o.update(summary=o["summary"] + " Risk doubles to 60%."),
    "stated diagnosis": lambda o: o.update(caveat="The patient has diabetes."),
}


def main():
    ok = mutate(lambda o: None)
    assert ok["passed"], ok["errors"]
    print("correct report            -> passed")
    for name, fn in MUTATIONS.items():
        r = mutate(fn)
        assert not r["passed"], f"NOT caught: {name}"
        print(f"{name:25s} -> caught: {r['errors'][0]}")
    print(f"\nAll {len(MUTATIONS)} injected error types caught.")


if __name__ == "__main__":
    main()
