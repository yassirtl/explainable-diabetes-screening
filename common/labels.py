"""Plain-language labels for BRFSS 2015 codes (data_dictionary.csv + BRFSS codebook
for _AGEG5YR, EDUCA and INCOME2). Used by the LLM prompt and the clinician form."""

YES_NO = {0: "no", 1: "yes"}

NAMES = {
    "HighBP": "High blood pressure", "HighChol": "High cholesterol",
    "CholCheck": "Cholesterol check in past 5 years", "BMI": "Body mass index",
    "Smoker": "Smoked at least 100 cigarettes in lifetime", "Stroke": "Ever had a stroke",
    "HeartDiseaseorAttack": "Coronary heart disease or heart attack",
    "PhysActivity": "Physical activity in past 30 days (outside work)",
    "Fruits": "Eats fruit at least once a day", "Veggies": "Eats vegetables at least once a day",
    "HvyAlcoholConsump": "Heavy alcohol use", "AnyHealthcare": "Has health-care coverage",
    "NoDocbcCost": "Could not see a doctor because of cost (past 12 months)",
    "GenHlth": "Self-rated general health", "MentHlth": "Days of poor mental health (past 30)",
    "PhysHlth": "Days of poor physical health (past 30)",
    "DiffWalk": "Serious difficulty walking or climbing stairs", "Sex": "Sex",
    "Age": "Age group", "Education": "Education", "Income": "Household income",
}

CODES = {
    "GenHlth": {1: "excellent", 2: "very good", 3: "good", 4: "fair", 5: "poor"},
    "Sex": {0: "female", 1: "male"},
    "Age": {1: "18-24", 2: "25-29", 3: "30-34", 4: "35-39", 5: "40-44", 6: "45-49",
            7: "50-54", 8: "55-59", 9: "60-64", 10: "65-69", 11: "70-74", 12: "75-79",
            13: "80 or older"},
    "Education": {1: "never attended school or kindergarten only", 2: "grades 1-8",
                  3: "grades 9-11", 4: "high school graduate / GED",
                  5: "some college (1-3 years)", 6: "college graduate (4+ years)"},
    "Income": {1: "less than $10,000", 2: "$10,000-$14,999", 3: "$15,000-$19,999",
               4: "$20,000-$24,999", 5: "$25,000-$34,999", 6: "$35,000-$49,999",
               7: "$50,000-$74,999", 8: "$75,000 or more"},
}


def value_label(feature, value):
    v = int(round(float(value)))
    if feature == "BMI":
        cat = ("underweight" if v < 18.5 else "normal weight" if v < 25 else
               "overweight" if v < 30 else "obese")
        return f"{v} ({cat})"
    if feature in ("MentHlth", "PhysHlth"):
        return f"{v} days"
    if feature in CODES:
        return CODES[feature].get(v, str(v))
    return YES_NO.get(v, str(v))


def describe(feature, value):
    return f"{NAMES.get(feature, feature)}: {value_label(feature, value)}"
