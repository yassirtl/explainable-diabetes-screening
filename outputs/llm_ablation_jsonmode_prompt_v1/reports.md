# Clinician reports

## C01

**Estimated risk:** 14.5% (above the 13.5% screening threshold)

The model estimates a 14.5% risk of diabetes or prediabetes, above the 13.5% screening threshold. The patient is flagged for confirmatory testing with HbA1c or fasting plasma glucose.

**Main factors used by the model:**
- GenHlth: Very good self-rated health decreases the model's estimated risk; not_in_guidelines.
- HighBP: Reported high blood pressure increases the model's estimated risk; supported.
- Age: The reported age group increases the model's estimated risk; supported.
- HighChol: Reported high cholesterol increases the model's estimated risk; supported as an approximate proxy for dyslipidemia.
- Sex: Female sex decreases the model's estimated risk; literature_only, not an ADA screening criterion.

*This model estimate is not a diagnosis.*

## C02

**Estimated risk:** 21.3% (above the 13.5% screening threshold)

The model estimates a 21.3% risk of diabetes or prediabetes, above the 13.5% screening threshold. The patient is flagged for confirmatory testing with HbA1c or fasting plasma glucose.

**Main factors used by the model:**
- BMI increases the model's estimated risk; supported: obesity is an ADA screening criterion.
- Age decreases the model's estimated risk; supported: ADA screening of all adults starts at age 35.
- HighBP increases the model's estimated risk; supported: hypertension is an ADA screening criterion.
- HighChol decreases the model's estimated risk; supported: self-reported high cholesterol is an approximate proxy for the ADA dyslipidemia criterion.
- Income increases the model's estimated risk; supported: the ADA links poverty and food insecurity to increased risk.

*This model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.*

## C03

**Estimated risk:** 0.2% (below the 13.5% screening threshold)

The model estimates a 0.2% risk of diabetes or prediabetes. This is below the 13.5% screening threshold, so the patient is not flagged.

**Main factors used by the model:**
- Excellent self-rated health decreases the model's estimated risk; this is not a guideline risk factor.
- A BMI of 20 decreases the model's estimated risk; guideline label: supported.
- No reported high blood pressure decreases the model's estimated risk; guideline label: supported.
- No reported high cholesterol decreases the model's estimated risk; guideline label: supported, though high cholesterol is an approximate proxy for dyslipidemia.
- Household income of $75,000 or more decreases the model's estimated risk; guideline label: supported.

*This model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.*

## C04

**Estimated risk:** 40.9% (above the 13.5% screening threshold)

The model estimates a 40.9% risk of diabetes or prediabetes, above the 13.5% screening threshold. The patient is flagged for confirmatory testing with HbA1c or fasting plasma glucose.

**Main factors used by the model:**
- GenHlth: Fair self-rated health increases the model's estimated risk; not_in_guidelines. It may reflect existing, undiagnosed illness.
- HighBP: Reported high blood pressure increases the model's estimated risk; supported as an ADA screening criterion.
- Age: The 65–69 age group increases the model's estimated risk; supported as an ADA risk factor.
- HeartDiseaseorAttack: Reported coronary heart disease or heart attack increases the model's estimated risk; supported as an ADA screening criterion.
- HighChol: Reported high cholesterol increases the model's estimated risk; supported as an approximate proxy for dyslipidemia.

*This model was trained on self-reported BRFSS 2015 data and provides a risk estimate, not a diagnosis.*

## C05

**Estimated risk:** 34.0% (above the 13.5% screening threshold)

The model estimates a 34.0% risk of diabetes or prediabetes, above the 13.5% screening threshold. The patient is flagged for confirmatory testing with HbA1c or fasting plasma glucose.

**Main factors used by the model:**
- BMI increases the model's estimated risk; supported: obesity is an ADA screening entry criterion.
- HighBP increases the model's estimated risk; supported: hypertension is an ADA screening criterion.
- HighChol increases the model's estimated risk; supported: self-reported high cholesterol is an approximate proxy for the ADA dyslipidemia criterion.
- GenHlth increases the model's estimated risk; not_in_guidelines: self-rated health is not a guideline risk factor.
- Income decreases the model's estimated risk; supported: the ADA links poverty and food insecurity to increased risk.

*This estimate is not a diagnosis; the model was trained on self-reported US BRFSS 2015 survey data.*

## C06

**Estimated risk:** 6.2% (below the 13.5% screening threshold)

The model estimates a 6.2% risk of diabetes or prediabetes, below the 13.5% screening threshold; the patient is not flagged. This estimate is not a diagnosis.

**Main factors used by the model:**
- BMI: The reported normal-weight value decreases the model's estimated risk; supported.
- GenHlth: Very good self-rated health decreases the model's estimated risk; not_in_guidelines.
- HighBP: No reported high blood pressure decreases the model's estimated risk; supported.
- Age: The reported age group increases the model's estimated risk; supported.
- HighChol: Reported high cholesterol increases the model's estimated risk; supported, though it is an approximate proxy for guideline-defined dyslipidemia.

*The model was trained on self-reported US survey data.*

## C07

**Estimated risk:** 10.6% (below the 13.5% screening threshold)

The model estimates a 10.6% risk of diabetes or prediabetes. This is below the 13.5% screening threshold, so the patient is not flagged.

**Main factors used by the model:**
- HvyAlcoholConsump: Heavy alcohol use decreases the model's estimated risk; literature_only. The expected direction for this survey definition is unclear.
- GenHlth: Fair self-rated health increases the model's estimated risk; not_in_guidelines. It is not a guideline risk factor and may reflect undiagnosed illness.
- BMI: The reported overweight value decreases the model's estimated risk; supported. Overweight is an ADA screening criterion.
- HighChol: No reported high cholesterol decreases the model's estimated risk; supported. It is an approximate proxy for dyslipidemia.
- HighBP: Reported high blood pressure increases the model's estimated risk; supported. Hypertension is an ADA screening criterion.

*This model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.*

## C08

**Estimated risk:** 2.8% (below the 13.5% screening threshold)

The model estimated a 2.8% risk of diabetes or prediabetes, below the 13.5% screening threshold. The patient was not flagged.

**Main factors used by the model:**
- BMI: Normal weight decreases the model's estimated risk. Guideline: supported; overweight or obesity is an ADA screening criterion.
- GenHlth: Very good self-rated health decreases the model's estimated risk. Guideline: not_in_guidelines; self-rated health is not a guideline risk factor.
- HighBP: Reported high blood pressure increases the model's estimated risk. Guideline: supported; hypertension is an ADA screening criterion.
- HighChol: No reported high cholesterol decreases the model's estimated risk. Guideline: supported; self-reported high cholesterol is an approximate proxy for dyslipidemia.
- Income: Reported household income decreases the model's estimated risk. Guideline: supported; the ADA links poverty and food insecurity to increased risk.

*This model was trained on self-reported BRFSS 2015 data and provides a risk estimate, not a diagnosis.*

## C09

**Estimated risk:** 3.6% (below the 13.5% screening threshold)

The model estimated a 3.6% risk of diabetes or prediabetes. This is below the 13.5% screening threshold, so the patient was not flagged.

**Main factors used by the model:**
- BMI of 23 decreases the model's estimated risk; guideline label: supported.
- HighBP reported as no decreases the model's estimated risk; guideline label: supported.
- GenHlth rated very good decreases the model's estimated risk; it is not_in_guidelines.
- Age of 65–69 increases the model's estimated risk; guideline label: supported.
- HighChol reported as yes increases the model's estimated risk; guideline label: supported, although self-reported high cholesterol is an approximate proxy for the guideline criterion.

*The model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.*

## C10

**Estimated risk:** 27.2% (above the 13.5% screening threshold)

The predicted risk is 27.2%, above the 13.5% screening threshold. The patient is flagged for confirmatory testing with HbA1c or fasting plasma glucose.

**Main factors used by the model:**
- HighBP increases the model's estimated risk; supported: hypertension is a screening criterion.
- GenHlth decreases the model's estimated risk; not_in_guidelines: self-rated health is not a guideline risk factor.
- BMI increases the model's estimated risk; supported: obesity is an entry criterion for risk-based screening.
- HighChol increases the model's estimated risk; supported: self-reported high cholesterol is an approximate proxy for the dyslipidemia criterion.
- Age increases the model's estimated risk; supported: age is an ADA screening risk factor.

*This is a model risk estimate, not a diagnosis.*

## C11

**Estimated risk:** 1.0% (below the 13.5% screening threshold)

The model estimates a 1.0% risk of diabetes or prediabetes, below the 13.5% screening threshold. The patient is not flagged.

**Main factors used by the model:**
- GenHlth: Excellent self-rated health decreases the model's estimated risk; not_in_guidelines means self-rated health is not a guideline risk factor.
- HighBP: No high blood pressure decreases the model's estimated risk; supported by the hypertension screening criterion.
- Age: The 70–74 age group increases the model's estimated risk; supported by the age screening criterion.
- BMI: Normal weight decreases the model's estimated risk; supported by the overweight or obesity screening criterion.
- Sex: Female sex decreases the model's estimated risk; literature_only means sex is not an ADA screening criterion.

*This estimate is not a diagnosis; the model was trained on self-reported US survey data.*

## C12

**Estimated risk:** 25.1% (above the 13.5% screening threshold)

The predicted risk of diabetes or prediabetes is 25.1%, above the 13.5% screening threshold. The patient is flagged for confirmatory testing with HbA1c or fasting plasma glucose.

**Main factors used by the model:**
- HighBP increases the model's estimated risk; hypertension is a supported screening criterion.
- HighChol increases the model's estimated risk; self-reported high cholesterol is an approximate proxy for the supported dyslipidemia criterion.
- GenHlth increases the model's estimated risk but is not_in_guidelines.
- BMI decreases the model's estimated risk; overweight is a supported entry criterion for risk-based screening.
- Income decreases the model's estimated risk; the ADA links poverty and food insecurity to increased risk.

*The model was trained on self-reported BRFSS 2015 data and its estimate is not a diagnosis.*

## C13

**Estimated risk:** 39.0% (above the 13.5% screening threshold)

The model estimates a 39.0% risk of diabetes or prediabetes, above the 13.5% screening threshold. Confirmatory testing with HbA1c or fasting plasma glucose is recommended.

**Main factors used by the model:**
- BMI of 40 increases the model's estimated risk; supported by the ADA screening criterion for overweight or obesity.
- HighBP increases the model's estimated risk; supported by the ADA hypertension screening criterion.
- Age increases the model's estimated risk; supported by ADA screening guidance.
- Reported absence of HighChol decreases the model's estimated risk; supported as an approximate proxy for the ADA dyslipidemia criterion.
- Male Sex increases the model's estimated risk; literature_only, as it is not an ADA screening criterion.

*The model was trained on self-reported BRFSS 2015 survey data and provides an estimate, not a diagnosis.*

## C14

**Estimated risk:** 4.0% (below the 13.5% screening threshold)

The model estimates a 4.0% risk of diabetes or prediabetes, below the 13.5% screening threshold; the patient is not flagged. The model was trained on self-reported US survey data.

**Main factors used by the model:**
- GenHlth: Very good self-rated health decreases the model's estimated risk. This factor is not in guidelines.
- HighBP: No reported high blood pressure decreases the model's estimated risk. The guideline label is supported.
- Age: The age group 45–49 decreases the model's estimated risk. The guideline label is supported.
- HighChol: Reported high cholesterol increases the model's estimated risk. The guideline label is supported; self-reported high cholesterol is an approximate proxy for dyslipidemia.
- Income: Household income of $75,000 or more decreases the model's estimated risk. The guideline label is supported.

*The model's estimate is not a diagnosis.*

## C15

**Estimated risk:** 72.9% (above the 13.5% screening threshold)

The model estimates a 72.9% risk of diabetes or prediabetes, above the 13.5% screening threshold. Recommend confirmatory testing with HbA1c or fasting plasma glucose.

**Main factors used by the model:**
- BMI of 46 increases the model's estimated risk; supported: obesity is an ADA screening criterion.
- GenHlth rated poor increases the model's estimated risk; not_in_guidelines: self-rated health is not a guideline risk factor.
- HighBP reported as yes increases the model's estimated risk; supported: hypertension is an ADA screening criterion.
- HighChol reported as yes increases the model's estimated risk; supported: it is an approximate proxy for guideline-defined dyslipidemia.
- Age group 65–69 increases the model's estimated risk; supported: age is an ADA screening factor.

*The model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.*

## C16

**Estimated risk:** 2.1% (below the 13.5% screening threshold)

The model estimates a 2.1% risk of diabetes or prediabetes. This is below the 13.5% screening threshold, so the patient was not flagged.

**Main factors used by the model:**
- BMI of 21 decreases the model's estimated risk; guideline: supported.
- GenHlth rated very good decreases the model's estimated risk; guideline: not_in_guidelines. Self-rated health is not a guideline risk factor.
- HighBP reported as no decreases the model's estimated risk; guideline: supported.
- Age 65–69 increases the model's estimated risk; guideline: supported.
- HighChol reported as no decreases the model's estimated risk; guideline: supported. Self-reported high cholesterol is an approximate proxy for the guideline criterion.

*The model's risk estimate is not a diagnosis.*

## C17

**Estimated risk:** 10.6% (below the 13.5% screening threshold)

The model estimated a 10.6% risk of diabetes or prediabetes. This is below the 13.5% screening threshold, so the patient was not flagged.

**Main factors used by the model:**
- Age of 80 or older increases the model's estimated risk; supported: age is an ADA risk factor.
- HighBP reported as no decreases the model's estimated risk; supported: hypertension is an ADA screening criterion.
- GenHlth rated very good decreases the model's estimated risk; not_in_guidelines: self-rated health is not a guideline risk factor.
- HighChol reported as no decreases the model's estimated risk; supported: self-reported high cholesterol is an approximate proxy for dyslipidemia.
- Sex reported as male increases the model's estimated risk; literature_only: male sex is in the ADA risk test but is not an ADA screening criterion.

*The model was trained on self-reported US survey data and produces a risk estimate, not a diagnosis.*

## C18

**Estimated risk:** 55.0% (above the 13.5% screening threshold)

The model estimates a 55.0% risk of diabetes or prediabetes, above the 13.5% screening threshold. The patient is flagged for confirmatory testing with HbA1c or fasting plasma glucose.

**Main factors used by the model:**
- GenHlth: Fair self-rated health increases the model's estimated risk; not_in_guidelines, and it may reflect undiagnosed illness.
- HighBP: Reported high blood pressure increases the model's estimated risk; supported.
- BMI: A BMI of 33 increases the model's estimated risk; supported.
- Age: The 70–74 age group increases the model's estimated risk; supported.
- HighChol: Reported high cholesterol increases the model's estimated risk; supported as an approximate proxy for dyslipidemia.

*This model was trained on self-reported US survey data and provides a risk estimate, not a diagnosis.*
