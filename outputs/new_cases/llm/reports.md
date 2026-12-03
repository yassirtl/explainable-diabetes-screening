# Clinician reports

## N01

**Estimated risk:** 69.7% (above the 13.5% screening threshold)

The model estimates a 69.7% risk of diabetes or prediabetes, above the 13.5% screening threshold. The patient is flagged for confirmatory testing with HbA1c or fasting plasma glucose.

**Main factors used by the model:**
- [ADA risk factor] Body mass index of 44 increases the model's estimated risk; obesity is a guideline screening criterion.
- [FLAG: not a guideline risk factor] Poor self-rated general health increases the model's estimated risk; it is not a guideline risk factor.
- [ADA risk factor] High blood pressure increases the model's estimated risk; hypertension is a guideline screening criterion.
- [ADA risk factor] High cholesterol increases the model's estimated risk; it is an approximate proxy for the guideline criterion of dyslipidemia.
- [ADA risk factor] Age group 75–79 increases the model's estimated risk; age is a guideline risk factor.

*The model estimate is not a diagnosis; poor self-rated health may reflect existing, undiagnosed illness rather than a cause.*

## N02

**Estimated risk:** 48.0% (above the 13.5% screening threshold)

The model estimated a 48.0% risk of diabetes or prediabetes, above the 13.5% screening threshold. Confirmatory testing with HbA1c or fasting plasma glucose is recommended.

**Main factors used by the model:**
- [FLAG: not a guideline risk factor] Fair self-rated general health increases the model's estimated risk; it is not a guideline risk factor.
- [ADA risk factor] Body mass index of 35, in the obesity range, increases the model's estimated risk; obesity is an ADA screening criterion.
- [ADA risk factor] High blood pressure increases the model's estimated risk; hypertension is an ADA screening criterion.
- [ADA risk factor] Age group 70–74 increases the model's estimated risk; age is an ADA screening factor.
- [ADA risk factor] No self-reported high cholesterol decreases the model's estimated risk; this measure is an approximate proxy for dyslipidemia, an ADA screening criterion.

*This estimate comes from a model trained on self-reported US survey data and is not a diagnosis.*

## N03

**Estimated risk:** 15.9% (above the 13.5% screening threshold)

The predicted risk is 15.9%, above the 13.5% screening threshold. The patient is flagged for confirmatory testing with HbA1c or fasting plasma glucose.

**Main factors used by the model:**
- [FLAG: not a guideline risk factor] Fair self-rated general health increases the model's estimated risk; not_in_guidelines: it is not a guideline risk factor.
- [ADA risk factor] No high blood pressure decreases the model's estimated risk; supported: hypertension is a screening criterion.
- [ADA risk factor] Age group 45–49 decreases the model's estimated risk; supported: age is a screening risk factor.
- [ADA risk factor] Body mass index of 34, in the obese range, increases the model's estimated risk; supported: obesity is a screening criterion.
- [ADA risk factor] No high cholesterol decreases the model's estimated risk; supported: self-reported high cholesterol is an approximate proxy for the dyslipidemia screening criterion.

*The model's estimate is not a diagnosis.*

## N04

**Estimated risk:** 10.0% (below the 13.5% screening threshold)

The model estimated a 10.0% risk of diabetes or prediabetes, below the 13.5% screening threshold. The patient was not flagged.

**Main factors used by the model:**
- [ADA risk factor] No high blood pressure decreases the model's estimated risk; hypertension is a screening criterion.
- [FLAG: not a guideline risk factor] Good self-rated general health increases the model's estimated risk; self-rated health is not a guideline risk factor.
- [ADA risk factor] A body mass index of 25 decreases the model's estimated risk, although overweight is a screening entry criterion.
- [ADA risk factor] No high cholesterol decreases the model's estimated risk; self-reported high cholesterol is an approximate proxy for the guideline criterion of dyslipidemia.
- [ADA risk factor] The age group 60–64 increases the model's estimated risk; age is a screening risk factor.

*The model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.*

## N05

**Estimated risk:** 42.8% (above the 13.5% screening threshold)

The model estimates a 42.8% risk of diabetes or prediabetes, above the 13.5% screening threshold. Confirmatory testing with HbA1c or fasting plasma glucose is recommended.

**Main factors used by the model:**
- [FLAG: not a guideline risk factor] Self-rated general health of fair increases the model's estimated risk; it is not a guideline risk factor.
- [ADA risk factor] Body mass index of 35 (obese) increases the model's estimated risk; overweight or obesity supports risk-based screening.
- [ADA risk factor] High blood pressure increases the model's estimated risk and is a screening criterion.
- [ADA risk factor] High cholesterol increases the model's estimated risk and is an approximate proxy for a screening criterion.
- [FLAG: direction conflicts with evidence] Days of poor mental health (past 30), at 15 days, decreases the model's estimated risk; this direction is contradicted by evidence on depression, for which it is an indirect proxy.

*The model was trained on self-reported US survey data and estimates risk, not a diagnosis.*
