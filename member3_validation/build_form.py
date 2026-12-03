#!/usr/bin/env python3
"""
Step 6b - Build the clinician online form (Member 3).

Reads outputs/validation/cases.csv, outputs/llm/reports.jsonl and member3_validation/study_info.json
(researcher names, contact, institution, ethics status - Member 3 fills this in). Builds ONE form
definition and renders it three ways, so the versions can never disagree:
  outputs/validation/clinician_form.md     readable copy (for review / a PDF fallback)
  outputs/validation/google_form.gs        Google Apps Script: paste into script.google.com, Run,
                                           and it creates the Google Form (consent gate included)
  outputs/validation/answers_template.csv  column layout that score_answers.py expects
import_responses.py converts the Google Forms response CSV into that layout.

Per-case questions (designed for this study):
  a  Do you agree with the model's assessment (flagged / not flagged)?  Yes / No / Unsure
  b  Is any statement in the explanation clinically incorrect or misleading?  No / Yes (+ which)
  c  How useful is this explanation for your decision?  1 (not useful) - 5 (very useful)
  d  Comments (optional)
Final section: the 10-item System Causability Scale, verbatim from Holzinger A, Carrington A,
Mueller H. KI - Kuenstliche Intelligenz 2020;34(2):193-198. doi:10.1007/s13218-020-00636-z (CC BY).
Clinicians must NOT see true labels; case order is the shuffled order of cases.csv.
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.io import ROOT, load_handover  # noqa: E402
from common.labels import describe  # noqa: E402
from member1_xai.llm_report import claim_line  # noqa: E402

OUT = ROOT / "outputs" / "validation"
INFO = Path(__file__).with_name("study_info.json")

SCS_ITEMS = [
    "I found that the data included all relevant known causal factors with sufficient precision and granularity.",
    "I understood the explanations within the context of my work.",
    "I could change the level of detail on demand.",
    "I did not need support to understand the explanations.",
    "I found the explanations helped me to understand causality.",
    "I was able to use the explanations with my knowledge base.",
    "I did not find inconsistencies between explanations.",
    "I think that most people would learn to understand the explanations very quickly.",
    "I did not need more references in the explanations: e.g., medical guidelines, regulations.",
    "I received the explanations in a timely and efficient manner.",
]
LIKERT = ["1 - strongly disagree", "2 - disagree", "3 - neutral", "4 - agree", "5 - strongly agree"]
SCS_CITE = ("Scale: Holzinger, Carrington & Mueller (2020), KI - Kuenstliche Intelligenz 34:193-198, "
            "doi:10.1007/s13218-020-00636-z (CC BY).")

PROFILE_ORDER = ["Age", "Sex", "BMI", "HighBP", "HighChol", "CholCheck", "HeartDiseaseorAttack",
                 "Stroke", "Smoker", "HvyAlcoholConsump", "PhysActivity", "Fruits", "Veggies",
                 "GenHlth", "PhysHlth", "MentHlth", "DiffWalk", "AnyHealthcare", "NoDocbcCost",
                 "Education", "Income"]

TITLE = "Clinician evaluation: explainable diabetes risk screening"

INTRO = (
    "Purpose. You will see {n} patients from a US health survey (BRFSS 2015, public and "
    "anonymised). For each, a machine-learning model estimated the risk of type 2 diabetes or "
    "prediabetes and produced a short explanation. We want your clinical judgement of the "
    "explanations. These are survey respondents, not clinic patients, and no decision about them "
    "will be made.\n\n"
    "About the model. It uses only the 21 self-reported survey answers shown (no laboratory "
    "values). Patients at or above a {thr}% estimated risk are flagged for confirmatory testing. "
    "The explanation lists the five answers that influenced the estimate most and states whether "
    "each is a recognised risk factor in the ADA Standards of Care 2026. Tags in square brackets "
    "come from an automatic check against the guidelines: [ADA risk factor], [research evidence "
    "only], [FLAG: not a guideline risk factor], [FLAG: direction conflicts with evidence].\n\n"
    "Time. About {minutes} minutes. There are no right or wrong answers; the model can be wrong, "
    "and some cases were chosen because it is."
)

CONSENT = (
    "Participant information\n"
    "- Who we are: {researchers}, {institution}, as part of the course \"{course}\".\n"
    "- What you will do: read {n} short case summaries with model explanations and answer "
    "4 questions per case, then 10 rating statements (about {minutes} minutes).\n"
    "- Voluntary: taking part is voluntary. You may stop at any time by closing the form; "
    "nothing is saved until you press Submit. After submitting, you can ask us to delete your "
    "answers until {withdraw_by} by writing to {contact} with the approximate time you "
    "submitted.\n"
    "- What we collect: your answers, your professional role, years of experience and "
    "familiarity with AI tools. We do not collect your name, e-mail address or workplace. Do not "
    "write identifying information in the comment boxes.\n"
    "- How answers are used: only in aggregate (averages, agreement statistics, anonymised "
    "quotes) in a course paper and any resulting publication. Raw answers are kept by the study "
    "team on {storage} and deleted by {delete_by}.\n"
    "- Risks and benefits: no known risks beyond the time it takes. There is no payment. The "
    "cases are public survey records, not your patients; no clinical decisions follow from your "
    "answers.\n"
    "- Ethics: {ethics}\n"
    "- Questions: {contact}"
)
CONSENT_Q = ("I have read the information above, I am a qualified health professional or a "
             "trainee in a health profession, and I agree to take part.")
CONSENT_YES, CONSENT_NO = "Yes, I agree to take part", "No, I do not wish to take part"

ABOUT = [
    ("role", "Q1. Your professional role", "choice",
     ["General practitioner / family physician", "Endocrinologist / diabetologist",
      "Other physician", "Resident / junior doctor", "Nurse / nurse practitioner",
      "Medical student", "Other health professional"]),
    ("years_experience", "Q2. Years of clinical experience", "choice",
     ["Less than 2", "2-5", "6-10", "11-20", "More than 20"]),
    ("ai_familiarity", "Q3. How familiar are you with AI-based clinical decision support?",
     "scale", ["Not at all familiar", "Very familiar"]),
]


def load_info():
    info = json.loads(INFO.read_text())
    missing = [k for k, v in info.items() if isinstance(v, str) and v.startswith("TODO")]
    return info, missing


def build():
    h = load_handover()
    cases = pd.read_csv(OUT / "cases.csv")
    reports = {}
    for line in open(ROOT / "outputs" / "llm" / "reports.jsonl"):
        r = json.loads(line)
        reports[r["case_code"]] = r
    provider = next(iter(reports.values()))["meta"]["model"]
    info, missing = load_info()
    n, minutes = len(cases), 3 * len(cases) + 5
    form = {"title": TITLE, "provider": provider, "missing_info": missing,
            "intro": INTRO.format(n=n, thr=round(100 * h["threshold"], 1), minutes=minutes),
            "consent": CONSENT.format(n=n, minutes=minutes, **info),
            "consent_q": CONSENT_Q, "consent_yes": CONSENT_YES, "consent_no": CONSENT_NO,
            "about": [{"col": c, "title": t, "kind": k, "options": o} for c, t, k, o in ABOUT],
            "cases": [], "scs_items": SCS_ITEMS, "likert": LIKERT, "scs_cite": SCS_CITE}
    for _, c in cases.iterrows():
        x = h["X_test"].loc[c.ID]
        r = reports[c.case_code]
        o, inp = r["output"], r["input"]
        flag = "flagged" if inp["flagged"] else "not flagged"
        form["cases"].append({
            "code": c.case_code, "flag": flag,
            "profile": [describe(f, x[f]) for f in PROFILE_ORDER],
            "estimate": (f"{inp['probability_pct']}% - "
                         f"{'FLAGGED for confirmatory testing' if inp['flagged'] else 'not flagged'}"
                         f" (threshold {inp['threshold_pct']}%)"),
            "summary": o.get("summary", ""),
            "claims": [claim_line(cl) for cl in o.get("claims", [])],
            "caveat": o.get("caveat", "")})
    return form


def questions(code, flag):
    return [(f"{code}a. Do you agree with the model's assessment ({flag}) for this patient?",
             ["Yes", "No", "Unsure"]),
            (f"{code}b. Is any statement in the explanation clinically incorrect or misleading?",
             ["No", "Yes"]),
            (f"{code}b-which. If yes, which statement, and why?", None),
            (f"{code}c. How useful is this explanation for your decision? "
             "(1 = not useful, 5 = very useful)", None),
            (f"{code}d. Comments (optional)", None)]


def case_text(cs):
    return "\n".join(["SURVEY ANSWERS"] + [f"- {p}" for p in cs["profile"]] +
                     ["", f"MODEL ESTIMATE: {cs['estimate']}", "", "EXPLANATION", cs["summary"], ""] +
                     [f"- {cl}" for cl in cs["claims"]] + ["", cs["caveat"]])


def render_md(form):
    md = []
    if form["provider"] == "template":
        md.append("> **DRAFT - reports from the offline template, not the LLM. Re-run after the "
                  "OpenAI reports are generated before sending.**\n")
    if form["missing_info"]:
        md.append(f"> **NOT READY TO SEND - fill in member3_validation/study_info.json: "
                  f"{', '.join(form['missing_info'])}**\n")
    md += [f"# {form['title']}", "", form["intro"], "", "## Consent", "", form["consent"], "",
           f"**{form['consent_q']}** ({form['consent_yes']} / {form['consent_no']}; "
           "answering No ends the form)", "", "## About you", ""]
    for q in form["about"]:
        opts = (" / ".join(q["options"]) if q["kind"] == "choice"
                else f"1 = {q['options'][0]} ... 5 = {q['options'][1]}")
        md.append(f"- **{q['title']}** ({opts})")
    for cs in form["cases"]:
        md += ["", f"## Patient {cs['code']}", "", case_text(cs), ""]
        for t, opts in questions(cs["code"], cs["flag"]):
            md.append(f"**{t}**" + (f" ({' / '.join(opts)})" if opts else ""))
    md += ["", "## Overall: System Causability Scale", "",
           "Thinking about all the explanations you have just read, please rate each statement "
           f"({', '.join(form['likert'])}).", ""]
    md += [f"{i}. {t}" for i, t in enumerate(form["scs_items"], 1)]
    md += ["", f"*{form['scs_cite']}*", "", "**Any final comments?**"]
    return "\n".join(md)


GS = r"""// Creates the clinician Google Form. Generated by member3_validation/build_form.py - do not edit;
// change the Python and regenerate. How to use: open https://script.google.com -> New project ->
// paste this whole file -> Run "createForm" -> authorise -> the form's edit and share links appear
// under View -> Logs. Responses -> Link to Sheets -> File -> Download -> CSV, then run
// member3_validation/import_responses.py on that CSV.
const F = __FORM__;

function createForm() {
  const form = FormApp.create(F.title);
  form.setDescription(F.intro)
      .setCollectEmail(false)
      .setProgressBar(true)
      .setShuffleQuestions(false)
      .setAllowResponseEdits(false)
      .setConfirmationMessage('Thank you. Your answers have been recorded.');

  form.addSectionHeaderItem().setTitle('Consent').setHelpText(F.consent);
  const consent = form.addMultipleChoiceItem().setTitle(F.consent_q).setRequired(true);

  const about = form.addPageBreakItem().setTitle('About you');
  consent.setChoices([
    consent.createChoice(F.consent_yes, about),
    consent.createChoice(F.consent_no, FormApp.PageNavigationType.SUBMIT)]);
  F.about.forEach(function (q) {
    if (q.kind === 'choice') {
      form.addMultipleChoiceItem().setTitle(q.title).setChoiceValues(q.options).setRequired(true);
    } else {
      form.addScaleItem().setTitle(q.title).setBounds(1, 5)
          .setLabels(q.options[0], q.options[1]).setRequired(true);
    }
  });

  F.cases.forEach(function (c) {
    form.addPageBreakItem().setTitle('Patient ' + c.code).setHelpText(c.text);
    c.questions.forEach(function (q, i) {
      if (q.options) {
        form.addMultipleChoiceItem().setTitle(q.title).setChoiceValues(q.options).setRequired(true);
      } else if (i === 3) {
        form.addScaleItem().setTitle(q.title).setBounds(1, 5)
            .setLabels('Not useful', 'Very useful').setRequired(true);
      } else {
        form.addParagraphTextItem().setTitle(q.title).setRequired(false);
      }
    });
  });

  form.addPageBreakItem().setTitle('Overall: System Causability Scale').setHelpText(
      'Thinking about all the explanations you have just read, please rate each statement.\n\n' +
      F.scs_cite);
  form.addGridItem().setTitle('SCS').setRows(F.scs_rows).setColumns(F.likert).setRequired(true);
  form.addParagraphTextItem().setTitle('Any final comments?').setRequired(false);

  Logger.log('Edit link:  ' + form.getEditUrl());
  Logger.log('Share link: ' + form.getPublishedUrl());
}
"""


def render_gs(form):
    data = {k: form[k] for k in ("title", "intro", "consent", "consent_q", "consent_yes",
                                 "consent_no", "about", "likert", "scs_cite")}
    data["scs_rows"] = [f"{i}. {t}" for i, t in enumerate(form["scs_items"], 1)]
    data["cases"] = [{"code": cs["code"], "text": case_text(cs),
                      "questions": [{"title": t, "options": o} for t, o in
                                    questions(cs["code"], cs["flag"])]} for cs in form["cases"]]
    return GS.replace("__FORM__", json.dumps(data, indent=1, ensure_ascii=False))


def columns(form):
    cols = ["clinician_id", "consent"] + [q["col"] for q in form["about"]]
    for cs in form["cases"]:
        c = cs["code"]
        cols += [f"{c}_agree", f"{c}_incorrect", f"{c}_incorrect_which", f"{c}_useful",
                 f"{c}_comment"]
    return cols + [f"SCS_{i}" for i in range(1, 11)] + ["final_comment"]


def main():
    form = build()
    (OUT / "clinician_form.md").write_text(render_md(form))
    (OUT / "google_form.gs").write_text(render_gs(form))
    cols = columns(form)
    pd.DataFrame(columns=cols).to_csv(OUT / "answers_template.csv", index=False)
    print(f"Wrote clinician_form.md, google_form.gs ({len(form['cases'])} cases, reports from: "
          f"{form['provider']}) and answers_template.csv ({len(cols)} columns).")
    if form["missing_info"]:
        print(f"NOT READY TO SEND - fill in {INFO.relative_to(ROOT)}: "
              f"{', '.join(form['missing_info'])}")


if __name__ == "__main__":
    main()
