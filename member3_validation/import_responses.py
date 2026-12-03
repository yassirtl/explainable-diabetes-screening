#!/usr/bin/env python3
"""
Step 6c-0 - Convert the Google Forms response CSV into outputs/validation/answers.csv
(the layout of answers_template.csv that score_answers.py reads).

Google Forms -> Responses -> Link to Sheets -> File -> Download -> CSV, then:
  python3 member3_validation/import_responses.py path/to/responses.csv
Rows whose consent answer is not "Yes, I agree ..." are dropped (and counted).
Columns are matched by the question codes in their titles (C01a, C01b-which, ...), so the
order of columns in the export does not matter.
"""
import argparse
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.io import ROOT  # noqa: E402
from member3_validation.build_form import CONSENT_Q, CONSENT_YES  # noqa: E402

OUT = ROOT / "outputs" / "validation"
SUFFIX = {"a": "agree", "b": "incorrect", "b-which": "incorrect_which", "c": "useful", "d": "comment"}
ABOUT = {"Q1.": "role", "Q2.": "years_experience", "Q3.": "ai_familiarity"}


def target(col):
    m = re.match(r"^(C\d\d)(b-which|[abcd])\.", col)
    if m:
        return f"{m.group(1)}_{SUFFIX[m.group(2)]}"
    m = re.match(r"^SCS \[(\d+)\.", col)
    if m:
        return f"SCS_{m.group(1)}"
    for k, v in ABOUT.items():
        if col.startswith(k):
            return v
    if col == CONSENT_Q:
        return "consent"
    if col.startswith("Any final comments"):
        return "final_comment"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("responses")
    ap.add_argument("--out", default=str(OUT / "answers.csv"))
    args = ap.parse_args()
    raw = pd.read_csv(args.responses)
    template = list(pd.read_csv(OUT / "answers_template.csv").columns)
    mapping = {c: target(c) for c in raw.columns}
    df = raw.rename(columns={c: t for c, t in mapping.items() if t}) \
            [[t for t in mapping.values() if t]]
    missing = [c for c in template if c not in df.columns and c != "clinician_id"]
    if missing:
        sys.exit(f"Response file lacks {len(missing)} expected columns, e.g. {missing[:5]}")
    for c in [c for c in df.columns if c.startswith("SCS_")]:
        df[c] = df[c].astype(str).str.extract(r"^(\d)")[0].astype(float)
    consented = df.consent.astype(str).str.strip() == CONSENT_YES
    df = df[consented].reset_index(drop=True)
    df.insert(0, "clinician_id", [f"R{i + 1:02d}" for i in range(len(df))])
    df[template].to_csv(args.out, index=False)
    print(f"{len(raw)} responses, {int((~consented).sum())} without consent dropped, "
          f"{len(df)} written to {args.out}")


if __name__ == "__main__":
    main()
