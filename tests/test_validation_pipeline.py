"""Checks for Member 3's scoring: agreement statistics against published worked examples, and a
dry run fake Google Forms export -> import_responses -> score_answers (writes to scratch only).
Run: python3 tests/test_validation_pipeline.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from member3_validation.score_answers import fleiss_kappa, krippendorff_alpha  # noqa: E402
from member3_validation import build_form as bf  # noqa: E402


def counts_to_ratings(counts):
    return [sum([[c] * n for c, n in enumerate(row)], []) for row in counts]


def test_fleiss_wikipedia():
    # Fleiss (1971) worked example on Wikipedia: 10 subjects, 14 raters, 5 categories, kappa=0.210
    counts = [[0, 0, 0, 0, 14], [0, 2, 6, 4, 2], [0, 0, 3, 5, 6], [0, 3, 9, 2, 0], [2, 2, 8, 1, 1],
              [7, 7, 0, 0, 0], [3, 2, 6, 3, 0], [2, 5, 3, 2, 2], [6, 5, 2, 1, 0], [0, 2, 2, 3, 7]]
    k = fleiss_kappa(counts_to_ratings(counts))
    assert abs(k - 0.210) < 0.001, k


def test_krippendorff_example():
    # Krippendorff (2011) "Computing Krippendorff's alpha", example C (4 coders, 12 units, missing
    # data): interval alpha = 0.849, nominal alpha = 0.743
    n = np.nan
    data = np.array([[1, 2, 3, 3, 2, 1, 4, 1, 2, n, n, n],
                     [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, n, 3],
                     [n, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, n],
                     [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, n]]).T
    assert abs(krippendorff_alpha(data, "interval") - 0.849) < 0.001
    assert abs(krippendorff_alpha(data, "nominal") - 0.743) < 0.001


def test_dry_run():
    form = bf.build()
    rng = np.random.default_rng(0)
    rows = []
    for r in range(4):
        row = {"Timestamp": "2026-12-05 10:00", bf.CONSENT_Q: bf.CONSENT_YES if r < 3 else bf.CONSENT_NO}
        for q in form["about"]:
            row[q["title"]] = q["options"][0] if q["kind"] == "choice" else 3
        for cs in form["cases"]:
            for t, opts in bf.questions(cs["code"], cs["flag"]):
                row[t] = rng.choice(opts) if opts else (int(rng.integers(1, 6)) if t[4] == "c" else "")
        for i, t in enumerate(form["scs_items"], 1):
            row[f"SCS [{i}. {t}]"] = form["likert"][int(rng.integers(0, 5))]
        row["Any final comments?"] = ""
        rows.append(row)
    with tempfile.TemporaryDirectory() as d:
        src, out = Path(d) / "responses.csv", Path(d) / "answers.csv"
        pd.DataFrame(rows).to_csv(src, index=False)
        r = subprocess.run([sys.executable, str(ROOT / "member3_validation/import_responses.py"),
                            str(src), "--out", str(out)], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        assert "1 without consent dropped" in r.stdout and len(pd.read_csv(out)) == 3, r.stdout
        r = subprocess.run([sys.executable, str(ROOT / "member3_validation/score_answers.py"),
                            "--answers", str(out), "--out-dir", d], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        assert '"agree_fleiss_kappa"' in r.stdout, r.stdout


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
