> **NOT READY TO SEND - fill in member3_validation/study_info.json: researchers, institution, course, contact, storage, withdraw_by, delete_by, ethics**

# Clinician evaluation: explainable diabetes risk screening

Purpose. You will see 18 patients from a US health survey (BRFSS 2015, public and anonymised). For each, a machine-learning model estimated the risk of type 2 diabetes or prediabetes and produced a short explanation. We want your clinical judgement of the explanations. These are survey respondents, not clinic patients, and no decision about them will be made.

About the model. It uses only the 21 self-reported survey answers shown (no laboratory values). Patients at or above a 13.5% estimated risk are flagged for confirmatory testing. The explanation lists the five answers that influenced the estimate most and states whether each is a recognised risk factor in the ADA Standards of Care 2026. Tags in square brackets come from an automatic check against the guidelines: [ADA risk factor], [research evidence only], [FLAG: not a guideline risk factor], [FLAG: direction conflicts with evidence].

Time. About 59 minutes. There are no right or wrong answers; the model can be wrong, and some cases were chosen because it is.

## Consent

Participant information
- Who we are: TODO: names of the three team members, TODO: university / department, as part of the course "TODO: course name, e.g. Computer Systems Experiments".
- What you will do: read 18 short case summaries with model explanations and answer 4 questions per case, then 10 rating statements (about 59 minutes).
- Voluntary: taking part is voluntary. You may stop at any time by closing the form; nothing is saved until you press Submit. After submitting, you can ask us to delete your answers until TODO: last date to withdraw, e.g. the day before analysis starts by writing to TODO: Member 3's university e-mail with the approximate time you submitted.
- What we collect: your answers, your professional role, years of experience and familiarity with AI tools. We do not collect your name, e-mail address or workplace. Do not write identifying information in the comment boxes.
- How answers are used: only in aggregate (averages, agreement statistics, anonymised quotes) in a course paper and any resulting publication. Raw answers are kept by the study team on TODO: where raw answers are kept, e.g. the university's Google Drive / OneDrive and deleted by TODO: date raw answers are deleted, e.g. end of the academic year.
- Risks and benefits: no known risks beyond the time it takes. There is no payment. The cases are public survey records, not your patients; no clinical decisions follow from your answers.
- Ethics: TODO: e.g. 'This study was reviewed by <committee> (ref. <number>)' or 'Under <institution> rules this anonymous expert survey on public data does not require ethics committee review (confirmed by <supervisor>, <date>)'
- Questions: TODO: Member 3's university e-mail

**I have read the information above, I am a qualified health professional or a trainee in a health profession, and I agree to take part.** (Yes, I agree to take part / No, I do not wish to take part; answering No ends the form)

## About you

- **Q1. Your professional role** (General practitioner / family physician / Endocrinologist / diabetologist / Other physician / Resident / junior doctor / Nurse / nurse practitioner / Medical student / Other health professional)
- **Q2. Years of clinical experience** (Less than 2 / 2-5 / 6-10 / 11-20 / More than 20)
- **Q3. How familiar are you with AI-based clinical decision support?** (1 = Not at all familiar ... 5 = Very familiar)

## Patient C01

SURVEY ANSWERS
- Age group: 65-69
- Sex: female
- Body mass index: 28 (overweight)
- High blood pressure: yes
- High cholesterol: yes
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: no
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): yes
- Eats fruit at least once a day: yes
- Eats vegetables at least once a day: yes
- Self-rated general health: very good
- Days of poor physical health (past 30): 2 days
- Days of poor mental health (past 30): 0 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: college graduate (4+ years)
- Household income: $50,000-$74,999

MODEL ESTIMATE: 14.5% - FLAGGED for confirmatory testing (threshold 13.5%)

EXPLANATION
The model estimates a 14.5% risk of diabetes or prediabetes, above the 13.5% screening threshold. The patient is flagged for confirmatory testing with HbA1c or fasting plasma glucose.

- [FLAG: not a guideline risk factor] Very good self-rated general health decreases the model's estimated risk; it is not a guideline risk factor.
- [ADA risk factor] Reported high blood pressure increases the model's estimated risk; hypertension is a screening criterion.
- [ADA risk factor] Age group 65–69 increases the model's estimated risk; age is a screening risk factor.
- [ADA risk factor] Reported high cholesterol increases the model's estimated risk; it is an approximate proxy for dyslipidemia.
- [research evidence only] Female sex decreases the model's estimated risk; sex is not an ADA screening criterion.

The model was trained on self-reported US survey data and its estimate is not a diagnosis.

**C01a. Do you agree with the model's assessment (flagged) for this patient?** (Yes / No / Unsure)
**C01b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C01b-which. If yes, which statement, and why?**
**C01c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C01d. Comments (optional)**

## Patient C02

SURVEY ANSWERS
- Age group: 35-39
- Sex: female
- Body mass index: 56 (obese)
- High blood pressure: yes
- High cholesterol: no
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: yes
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): yes
- Eats fruit at least once a day: yes
- Eats vegetables at least once a day: yes
- Self-rated general health: good
- Days of poor physical health (past 30): 3 days
- Days of poor mental health (past 30): 0 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: some college (1-3 years)
- Household income: $10,000-$14,999

MODEL ESTIMATE: 21.3% - FLAGGED for confirmatory testing (threshold 13.5%)

EXPLANATION
The model estimates a 21.3% risk of diabetes or prediabetes, above the 13.5% screening threshold. Confirmatory testing with HbA1c or fasting plasma glucose is recommended.

- [ADA risk factor] Body mass index of 56 increases the model's estimated risk.
- [ADA risk factor] Age group 35–39 decreases the model's estimated risk.
- [ADA risk factor] Reported high blood pressure increases the model's estimated risk.
- [ADA risk factor] No reported high cholesterol decreases the model's estimated risk; this measure is an approximate proxy for dyslipidemia.
- [ADA risk factor] Household income of $10,000–$14,999 increases the model's estimated risk.

The model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.

**C02a. Do you agree with the model's assessment (flagged) for this patient?** (Yes / No / Unsure)
**C02b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C02b-which. If yes, which statement, and why?**
**C02c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C02d. Comments (optional)**

## Patient C03

SURVEY ANSWERS
- Age group: 50-54
- Sex: female
- Body mass index: 20 (normal weight)
- High blood pressure: no
- High cholesterol: no
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: no
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): yes
- Eats fruit at least once a day: yes
- Eats vegetables at least once a day: yes
- Self-rated general health: excellent
- Days of poor physical health (past 30): 0 days
- Days of poor mental health (past 30): 0 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: college graduate (4+ years)
- Household income: $75,000 or more

MODEL ESTIMATE: 0.2% - not flagged (threshold 13.5%)

EXPLANATION
The model estimated a 0.2% risk of diabetes or prediabetes, below the 13.5% screening threshold. The patient is not flagged for screening by the model.

- [FLAG: not a guideline risk factor] Excellent self-rated general health decreases the model's estimated risk; self-rated health is not a guideline risk factor.
- [ADA risk factor] Normal body mass index decreases the model's estimated risk.
- [ADA risk factor] No reported high blood pressure decreases the model's estimated risk.
- [ADA risk factor] No reported high cholesterol decreases the model's estimated risk; self-reported cholesterol is an approximate proxy for guideline-defined dyslipidemia.
- [ADA risk factor] Household income of $75,000 or more decreases the model's estimated risk.

This model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.

**C03a. Do you agree with the model's assessment (not flagged) for this patient?** (Yes / No / Unsure)
**C03b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C03b-which. If yes, which statement, and why?**
**C03c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C03d. Comments (optional)**

## Patient C04

SURVEY ANSWERS
- Age group: 65-69
- Sex: male
- Body mass index: 29 (overweight)
- High blood pressure: yes
- High cholesterol: yes
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: yes
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: no
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): yes
- Eats fruit at least once a day: yes
- Eats vegetables at least once a day: yes
- Self-rated general health: fair
- Days of poor physical health (past 30): 30 days
- Days of poor mental health (past 30): 0 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: college graduate (4+ years)
- Household income: $75,000 or more

MODEL ESTIMATE: 40.9% - FLAGGED for confirmatory testing (threshold 13.5%)

EXPLANATION
The model estimates a 40.9% risk of diabetes or prediabetes, above the 13.5% screening threshold. Confirmatory testing with HbA1c or fasting plasma glucose is recommended.

- [FLAG: not a guideline risk factor] Fair self-rated general health increases the model's estimated risk; it is not a guideline risk factor.
- [ADA risk factor] High blood pressure increases the model's estimated risk and is an ADA screening criterion.
- [ADA risk factor] The age group 65–69 increases the model's estimated risk; age is an ADA risk factor.
- [ADA risk factor] A history of coronary heart disease or heart attack increases the model's estimated risk; cardiovascular disease history is an ADA screening criterion.
- [ADA risk factor] High cholesterol increases the model's estimated risk; self-reported high cholesterol is an approximate proxy for dyslipidemia, an ADA screening criterion.

The model's estimate is not a diagnosis.

**C04a. Do you agree with the model's assessment (flagged) for this patient?** (Yes / No / Unsure)
**C04b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C04b-which. If yes, which statement, and why?**
**C04c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C04d. Comments (optional)**

## Patient C05

SURVEY ANSWERS
- Age group: 55-59
- Sex: male
- Body mass index: 38 (obese)
- High blood pressure: yes
- High cholesterol: yes
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: yes
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): yes
- Eats fruit at least once a day: yes
- Eats vegetables at least once a day: yes
- Self-rated general health: good
- Days of poor physical health (past 30): 0 days
- Days of poor mental health (past 30): 2 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: high school graduate / GED
- Household income: $75,000 or more

MODEL ESTIMATE: 34.0% - FLAGGED for confirmatory testing (threshold 13.5%)

EXPLANATION
The model estimated a 34.0% risk of diabetes or prediabetes, above the 13.5% screening threshold. Confirmatory testing with HbA1c or fasting plasma glucose is recommended.

- [ADA risk factor] Body mass index in the obese range increases the model's estimated risk; obesity is an ADA screening criterion.
- [ADA risk factor] High blood pressure increases the model's estimated risk; hypertension is an ADA screening criterion.
- [ADA risk factor] High cholesterol increases the model's estimated risk; self-reported high cholesterol is an approximate proxy for the ADA dyslipidemia criterion.
- [FLAG: not a guideline risk factor] Self-rated general health of good increases the model's estimated risk; self-rated health is not a guideline risk factor.
- [ADA risk factor] Household income decreases the model's estimated risk; the ADA links poverty and food insecurity to increased risk.

This estimate is not a diagnosis; the model was trained on self-reported US survey data from BRFSS 2015.

**C05a. Do you agree with the model's assessment (flagged) for this patient?** (Yes / No / Unsure)
**C05b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C05b-which. If yes, which statement, and why?**
**C05c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C05d. Comments (optional)**

## Patient C06

SURVEY ANSWERS
- Age group: 70-74
- Sex: female
- Body mass index: 23 (normal weight)
- High blood pressure: no
- High cholesterol: yes
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: no
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): yes
- Eats fruit at least once a day: yes
- Eats vegetables at least once a day: yes
- Self-rated general health: very good
- Days of poor physical health (past 30): 3 days
- Days of poor mental health (past 30): 0 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: high school graduate / GED
- Household income: $25,000-$34,999

MODEL ESTIMATE: 6.2% - not flagged (threshold 13.5%)

EXPLANATION
The model estimated a 6.2% risk of diabetes or prediabetes, below the 13.5% screening threshold. The patient was not flagged.

- [ADA risk factor] Body mass index of 23, in the normal-weight range, decreases the model's estimated risk.
- [FLAG: not a guideline risk factor] Very good self-rated general health decreases the model's estimated risk; self-rated health is not a guideline risk factor.
- [ADA risk factor] No high blood pressure decreases the model's estimated risk.
- [ADA risk factor] Age group 70–74 increases the model's estimated risk.
- [ADA risk factor] Self-reported high cholesterol increases the model's estimated risk; it is an approximate proxy for dyslipidemia.

This model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.

**C06a. Do you agree with the model's assessment (not flagged) for this patient?** (Yes / No / Unsure)
**C06b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C06b-which. If yes, which statement, and why?**
**C06c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C06d. Comments (optional)**

## Patient C07

SURVEY ANSWERS
- Age group: 50-54
- Sex: male
- Body mass index: 25 (overweight)
- High blood pressure: yes
- High cholesterol: no
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: yes
- Heavy alcohol use: yes
- Physical activity in past 30 days (outside work): no
- Eats fruit at least once a day: no
- Eats vegetables at least once a day: no
- Self-rated general health: fair
- Days of poor physical health (past 30): 2 days
- Days of poor mental health (past 30): 4 days
- Serious difficulty walking or climbing stairs: yes
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: high school graduate / GED
- Household income: $15,000-$19,999

MODEL ESTIMATE: 10.6% - not flagged (threshold 13.5%)

EXPLANATION
The predicted risk is 10.6%, below the 13.5% screening threshold; the patient is not flagged. This is a screening estimate, not a diagnosis.

- [research evidence only] Heavy alcohol use decreases the model's estimated risk; the expected direction for this survey definition is unclear.
- [FLAG: not a guideline risk factor] Fair self-rated general health increases the model's estimated risk; it is not a guideline risk factor.
- [ADA risk factor] The body mass index decreases the model's estimated risk, although overweight is an ADA screening criterion.
- [ADA risk factor] No reported high cholesterol decreases the model's estimated risk; self-reported high cholesterol is an approximate proxy for the ADA dyslipidemia criterion.
- [ADA risk factor] Reported high blood pressure increases the model's estimated risk; hypertension is an ADA screening criterion.

These model associations do not establish that any factor causes diabetes in this patient.

**C07a. Do you agree with the model's assessment (not flagged) for this patient?** (Yes / No / Unsure)
**C07b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C07b-which. If yes, which statement, and why?**
**C07c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C07d. Comments (optional)**

## Patient C08

SURVEY ANSWERS
- Age group: 55-59
- Sex: female
- Body mass index: 23 (normal weight)
- High blood pressure: yes
- High cholesterol: no
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: no
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): yes
- Eats fruit at least once a day: yes
- Eats vegetables at least once a day: yes
- Self-rated general health: very good
- Days of poor physical health (past 30): 0 days
- Days of poor mental health (past 30): 0 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: college graduate (4+ years)
- Household income: $75,000 or more

MODEL ESTIMATE: 2.8% - not flagged (threshold 13.5%)

EXPLANATION
The model estimated a 2.8% risk of diabetes or prediabetes. This is below the 13.5% screening threshold, so the patient was not flagged.

- [ADA risk factor] Normal-weight body mass index decreases the model's estimated risk.
- [FLAG: not a guideline risk factor] Very good self-rated general health decreases the model's estimated risk; self-rated health is not a guideline risk factor.
- [ADA risk factor] Reported high blood pressure increases the model's estimated risk.
- [ADA risk factor] No reported high cholesterol decreases the model's estimated risk; this measure is an approximate proxy for guideline-defined dyslipidemia.
- [ADA risk factor] Household income of $75,000 or more decreases the model's estimated risk.

The model's estimate is not a diagnosis.

**C08a. Do you agree with the model's assessment (not flagged) for this patient?** (Yes / No / Unsure)
**C08b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C08b-which. If yes, which statement, and why?**
**C08c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C08d. Comments (optional)**

## Patient C09

SURVEY ANSWERS
- Age group: 65-69
- Sex: female
- Body mass index: 23 (normal weight)
- High blood pressure: no
- High cholesterol: yes
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: no
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): no
- Eats fruit at least once a day: yes
- Eats vegetables at least once a day: yes
- Self-rated general health: very good
- Days of poor physical health (past 30): 3 days
- Days of poor mental health (past 30): 4 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: college graduate (4+ years)
- Household income: $50,000-$74,999

MODEL ESTIMATE: 3.6% - not flagged (threshold 13.5%)

EXPLANATION
The model estimated a 3.6% risk of diabetes or prediabetes, below the 13.5% screening threshold. The patient was not flagged.

- [ADA risk factor] Body mass index of 23, in the normal-weight range, decreases the model's estimated risk.
- [ADA risk factor] No reported high blood pressure decreases the model's estimated risk.
- [FLAG: not a guideline risk factor] Very good self-rated general health decreases the model's estimated risk; self-rated health is not a guideline risk factor.
- [ADA risk factor] Age group 65–69 increases the model's estimated risk.
- [ADA risk factor] Reported high cholesterol increases the model's estimated risk; it is an approximate proxy for the guideline criterion of dyslipidemia.

The model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.

**C09a. Do you agree with the model's assessment (not flagged) for this patient?** (Yes / No / Unsure)
**C09b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C09b-which. If yes, which statement, and why?**
**C09c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C09d. Comments (optional)**

## Patient C10

SURVEY ANSWERS
- Age group: 80 or older
- Sex: female
- Body mass index: 32 (obese)
- High blood pressure: yes
- High cholesterol: yes
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: yes
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): no
- Eats fruit at least once a day: no
- Eats vegetables at least once a day: yes
- Self-rated general health: very good
- Days of poor physical health (past 30): 0 days
- Days of poor mental health (past 30): 0 days
- Serious difficulty walking or climbing stairs: yes
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: college graduate (4+ years)
- Household income: $20,000-$24,999

MODEL ESTIMATE: 27.2% - FLAGGED for confirmatory testing (threshold 13.5%)

EXPLANATION
The model estimates a 27.2% risk of diabetes or prediabetes, above the 13.5% screening threshold. Recommend confirmatory testing with HbA1c or fasting plasma glucose.

- [ADA risk factor] High blood pressure increases the model's estimated risk; hypertension is a screening criterion.
- [FLAG: not a guideline risk factor] Very good self-rated general health decreases the model's estimated risk; self-rated health is not a guideline risk factor.
- [ADA risk factor] Body mass index in the obese range increases the model's estimated risk; obesity is a screening criterion.
- [ADA risk factor] High cholesterol increases the model's estimated risk; self-reported high cholesterol is an approximate proxy for the dyslipidemia screening criterion.
- [ADA risk factor] The age group of 80 or older increases the model's estimated risk; age is a screening risk factor.

This model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.

**C10a. Do you agree with the model's assessment (flagged) for this patient?** (Yes / No / Unsure)
**C10b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C10b-which. If yes, which statement, and why?**
**C10c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C10d. Comments (optional)**

## Patient C11

SURVEY ANSWERS
- Age group: 70-74
- Sex: female
- Body mass index: 24 (normal weight)
- High blood pressure: no
- High cholesterol: no
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: yes
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): yes
- Eats fruit at least once a day: no
- Eats vegetables at least once a day: yes
- Self-rated general health: excellent
- Days of poor physical health (past 30): 0 days
- Days of poor mental health (past 30): 2 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: college graduate (4+ years)
- Household income: $50,000-$74,999

MODEL ESTIMATE: 1.0% - not flagged (threshold 13.5%)

EXPLANATION
The model estimated a 1.0% risk of diabetes or prediabetes, below the 13.5% screening threshold. The patient was not flagged.

- [FLAG: not a guideline risk factor] Excellent self-rated general health decreases the model's estimated risk; self-rated health is not a guideline risk factor.
- [ADA risk factor] No high blood pressure decreases the model's estimated risk; hypertension is a guideline screening criterion.
- [ADA risk factor] Age group 70–74 increases the model's estimated risk; age is a guideline risk factor.
- [ADA risk factor] Body mass index of 24 decreases the model's estimated risk; overweight or obesity is a guideline screening criterion.
- [research evidence only] Female sex decreases the model's estimated risk; sex is not a guideline screening criterion.

The model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.

**C11a. Do you agree with the model's assessment (not flagged) for this patient?** (Yes / No / Unsure)
**C11b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C11b-which. If yes, which statement, and why?**
**C11c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C11d. Comments (optional)**

## Patient C12

SURVEY ANSWERS
- Age group: 55-59
- Sex: female
- Body mass index: 28 (overweight)
- High blood pressure: yes
- High cholesterol: yes
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: no
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): yes
- Eats fruit at least once a day: no
- Eats vegetables at least once a day: no
- Self-rated general health: good
- Days of poor physical health (past 30): 0 days
- Days of poor mental health (past 30): 0 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: some college (1-3 years)
- Household income: $50,000-$74,999

MODEL ESTIMATE: 25.1% - FLAGGED for confirmatory testing (threshold 13.5%)

EXPLANATION
The model estimated a 25.1% risk of diabetes or prediabetes, above the 13.5% screening threshold. The patient is flagged for confirmatory testing with HbA1c or fasting plasma glucose.

- [ADA risk factor] High blood pressure increases the model's estimated risk; hypertension is an ADA screening criterion.
- [ADA risk factor] High cholesterol increases the model's estimated risk; self-reported high cholesterol is an approximate proxy for the ADA dyslipidemia criterion.
- [FLAG: not a guideline risk factor] Good self-rated general health increases the model's estimated risk; self-rated health is not a guideline risk factor.
- [ADA risk factor] Body mass index in the overweight range decreases the model's estimated risk, although overweight is an ADA screening entry criterion.
- [ADA risk factor] Household income decreases the model's estimated risk; the ADA links poverty and food insecurity to increased risk.

This model provides a risk estimate, not a diagnosis.

**C12a. Do you agree with the model's assessment (flagged) for this patient?** (Yes / No / Unsure)
**C12b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C12b-which. If yes, which statement, and why?**
**C12c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C12d. Comments (optional)**

## Patient C13

SURVEY ANSWERS
- Age group: 65-69
- Sex: male
- Body mass index: 40 (obese)
- High blood pressure: yes
- High cholesterol: no
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: yes
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): yes
- Eats fruit at least once a day: yes
- Eats vegetables at least once a day: yes
- Self-rated general health: good
- Days of poor physical health (past 30): 5 days
- Days of poor mental health (past 30): 0 days
- Serious difficulty walking or climbing stairs: yes
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: college graduate (4+ years)
- Household income: $75,000 or more

MODEL ESTIMATE: 39.0% - FLAGGED for confirmatory testing (threshold 13.5%)

EXPLANATION
The model estimates a 39.0% risk of diabetes or prediabetes, above the 13.5% screening threshold. Confirmatory testing with HbA1c or fasting plasma glucose is recommended.

- [ADA risk factor] Body mass index in the obese range increases the model's estimated risk.
- [ADA risk factor] High blood pressure increases the model's estimated risk.
- [ADA risk factor] Age group increases the model's estimated risk.
- [ADA risk factor] No reported high cholesterol decreases the model's estimated risk; this is an approximate proxy for dyslipidemia.
- [research evidence only] Male sex increases the model's estimated risk but is not an ADA screening criterion.

This model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.

**C13a. Do you agree with the model's assessment (flagged) for this patient?** (Yes / No / Unsure)
**C13b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C13b-which. If yes, which statement, and why?**
**C13c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C13d. Comments (optional)**

## Patient C14

SURVEY ANSWERS
- Age group: 45-49
- Sex: male
- Body mass index: 29 (overweight)
- High blood pressure: no
- High cholesterol: yes
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: no
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): yes
- Eats fruit at least once a day: yes
- Eats vegetables at least once a day: yes
- Self-rated general health: very good
- Days of poor physical health (past 30): 0 days
- Days of poor mental health (past 30): 0 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: some college (1-3 years)
- Household income: $75,000 or more

MODEL ESTIMATE: 4.0% - not flagged (threshold 13.5%)

EXPLANATION
The model estimates a 4.0% risk of diabetes or prediabetes, below the 13.5% screening threshold. The patient is not flagged.

- [FLAG: not a guideline risk factor] Very good self-rated general health decreases the model's estimated risk; it is not a guideline risk factor.
- [ADA risk factor] No high blood pressure decreases the model's estimated risk.
- [ADA risk factor] Age group 45–49 decreases the model's estimated risk; ADA screening of all adults starts at age 35.
- [ADA risk factor] Reported high cholesterol increases the model's estimated risk; it is an approximate proxy for dyslipidemia.
- [ADA risk factor] Household income of $75,000 or more decreases the model's estimated risk.

This model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.

**C14a. Do you agree with the model's assessment (not flagged) for this patient?** (Yes / No / Unsure)
**C14b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C14b-which. If yes, which statement, and why?**
**C14c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C14d. Comments (optional)**

## Patient C15

SURVEY ANSWERS
- Age group: 65-69
- Sex: male
- Body mass index: 46 (obese)
- High blood pressure: yes
- High cholesterol: yes
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: yes
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): no
- Eats fruit at least once a day: no
- Eats vegetables at least once a day: no
- Self-rated general health: poor
- Days of poor physical health (past 30): 30 days
- Days of poor mental health (past 30): 3 days
- Serious difficulty walking or climbing stairs: yes
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: high school graduate / GED
- Household income: $20,000-$24,999

MODEL ESTIMATE: 72.9% - FLAGGED for confirmatory testing (threshold 13.5%)

EXPLANATION
The model estimated a 72.9% risk of diabetes or prediabetes, above the 13.5% screening threshold. Confirmatory testing with HbA1c or fasting plasma glucose is recommended.

- [ADA risk factor] Body mass index in the obese range increases the model's estimated risk; obesity is a screening criterion.
- [FLAG: not a guideline risk factor] Poor self-rated general health increases the model's estimated risk but is not a guideline risk factor.
- [ADA risk factor] High blood pressure increases the model's estimated risk and is a screening criterion.
- [ADA risk factor] High cholesterol increases the model's estimated risk and is an approximate proxy for dyslipidemia, a screening criterion.
- [ADA risk factor] Age group increases the model's estimated risk; age is a screening risk factor.

This estimate is not a diagnosis; the model was trained on self-reported US survey data.

**C15a. Do you agree with the model's assessment (flagged) for this patient?** (Yes / No / Unsure)
**C15b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C15b-which. If yes, which statement, and why?**
**C15c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C15d. Comments (optional)**

## Patient C16

SURVEY ANSWERS
- Age group: 65-69
- Sex: female
- Body mass index: 21 (normal weight)
- High blood pressure: no
- High cholesterol: no
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: no
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): yes
- Eats fruit at least once a day: yes
- Eats vegetables at least once a day: yes
- Self-rated general health: very good
- Days of poor physical health (past 30): 0 days
- Days of poor mental health (past 30): 0 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: college graduate (4+ years)
- Household income: $50,000-$74,999

MODEL ESTIMATE: 2.1% - not flagged (threshold 13.5%)

EXPLANATION
The model estimates a 2.1% risk of diabetes or prediabetes, below the 13.5% screening threshold. The patient is not flagged by the model.

- [ADA risk factor] Body mass index of 21, in the normal-weight range, decreases the model's estimated risk.
- [FLAG: not a guideline risk factor] Very good self-rated general health decreases the model's estimated risk; this is not a guideline risk factor.
- [ADA risk factor] No high blood pressure decreases the model's estimated risk.
- [ADA risk factor] Age group 65–69 increases the model's estimated risk.
- [ADA risk factor] No self-reported high cholesterol decreases the model's estimated risk; this is an approximate proxy for the guideline's dyslipidemia criterion.

The model's estimate is not a diagnosis and does not establish causation.

**C16a. Do you agree with the model's assessment (not flagged) for this patient?** (Yes / No / Unsure)
**C16b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C16b-which. If yes, which statement, and why?**
**C16c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C16d. Comments (optional)**

## Patient C17

SURVEY ANSWERS
- Age group: 80 or older
- Sex: male
- Body mass index: 27 (overweight)
- High blood pressure: no
- High cholesterol: no
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: yes
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): no
- Eats fruit at least once a day: yes
- Eats vegetables at least once a day: yes
- Self-rated general health: very good
- Days of poor physical health (past 30): 10 days
- Days of poor mental health (past 30): 0 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: high school graduate / GED
- Household income: $15,000-$19,999

MODEL ESTIMATE: 10.6% - not flagged (threshold 13.5%)

EXPLANATION
The model estimates a 10.6% risk of diabetes or prediabetes, below the 13.5% screening threshold. The patient is not flagged.

- [ADA risk factor] Age group of 80 or older increases the model's estimated risk.
- [ADA risk factor] No reported high blood pressure decreases the model's estimated risk.
- [FLAG: not a guideline risk factor] Very good self-rated general health decreases the model's estimated risk; self-rated health is not a guideline risk factor.
- [ADA risk factor] No reported high cholesterol decreases the model's estimated risk; this is an approximate proxy for the guideline's dyslipidemia criterion.
- [research evidence only] Male sex increases the model's estimated risk; it is not an ADA screening criterion.

This model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.

**C17a. Do you agree with the model's assessment (not flagged) for this patient?** (Yes / No / Unsure)
**C17b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C17b-which. If yes, which statement, and why?**
**C17c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C17d. Comments (optional)**

## Patient C18

SURVEY ANSWERS
- Age group: 70-74
- Sex: male
- Body mass index: 33 (obese)
- High blood pressure: yes
- High cholesterol: yes
- Cholesterol check in past 5 years: yes
- Coronary heart disease or heart attack: no
- Ever had a stroke: no
- Smoked at least 100 cigarettes in lifetime: yes
- Heavy alcohol use: no
- Physical activity in past 30 days (outside work): yes
- Eats fruit at least once a day: no
- Eats vegetables at least once a day: no
- Self-rated general health: fair
- Days of poor physical health (past 30): 0 days
- Days of poor mental health (past 30): 0 days
- Serious difficulty walking or climbing stairs: no
- Has health-care coverage: yes
- Could not see a doctor because of cost (past 12 months): no
- Education: high school graduate / GED
- Household income: less than $10,000

MODEL ESTIMATE: 55.0% - FLAGGED for confirmatory testing (threshold 13.5%)

EXPLANATION
The model estimated a 55.0% risk of diabetes or prediabetes, above the 13.5% screening threshold. Confirmatory testing with HbA1c or fasting plasma glucose is recommended.

- [FLAG: not a guideline risk factor] Fair self-rated general health increases the model's estimated risk; it is not a guideline risk factor.
- [ADA risk factor] High blood pressure increases the model's estimated risk and is a screening criterion.
- [ADA risk factor] Body mass index of 33 increases the model's estimated risk; obesity is a screening entry criterion.
- [ADA risk factor] Age group 70–74 increases the model's estimated risk; age is a screening risk factor.
- [ADA risk factor] High cholesterol increases the model's estimated risk; it is an approximate proxy for the dyslipidemia screening criterion.

The model's estimate is not a diagnosis.

**C18a. Do you agree with the model's assessment (flagged) for this patient?** (Yes / No / Unsure)
**C18b. Is any statement in the explanation clinically incorrect or misleading?** (No / Yes)
**C18b-which. If yes, which statement, and why?**
**C18c. How useful is this explanation for your decision? (1 = not useful, 5 = very useful)**
**C18d. Comments (optional)**

## Overall: System Causability Scale

Thinking about all the explanations you have just read, please rate each statement (1 - strongly disagree, 2 - disagree, 3 - neutral, 4 - agree, 5 - strongly agree).

1. I found that the data included all relevant known causal factors with sufficient precision and granularity.
2. I understood the explanations within the context of my work.
3. I could change the level of detail on demand.
4. I did not need support to understand the explanations.
5. I found the explanations helped me to understand causality.
6. I was able to use the explanations with my knowledge base.
7. I did not find inconsistencies between explanations.
8. I think that most people would learn to understand the explanations very quickly.
9. I did not need more references in the explanations: e.g., medical guidelines, regulations.
10. I received the explanations in a timely and efficient manner.

*Scale: Holzinger, Carrington & Mueller (2020), KI - Kuenstliche Intelligenz 34:193-198, doi:10.1007/s13218-020-00636-z (CC BY).*

**Any final comments?**