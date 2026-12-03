# Everything the app and train.py both need lives here,
# so the app always sends the model data in exactly the shape it was trained on.

import pickle
import pandas as pd

MODEL_FILE = "model/habits_model.pkl"

# BMI groups, lightest to heaviest
GROUPS = ["Underweight", "Healthy", "Overweight", "Obese", "Severely Obese"]

# Original dataset label -> our group
LABEL_TO_GROUP = {
    "Insufficient_Weight": "Underweight",
    "Normal_Weight": "Healthy",
    "normal_Weight": "Healthy",
    "Overweight_Level_I": "Overweight",
    "Overweight_Level_II": "Overweight",
    "Obesity_Type_I": "Obese",
    "Obesity_Type_II": "Severely Obese",
    "Obesity_Type_III": "Severely Obese",
}

# Columns the habits model uses. Height and weight are left out on purpose:
# the BMI part of the app already tells you where you are today,
# the model only looks at lifestyle and says where your habits point.
NUMBERS = ["Age", "FCVC", "NCP", "CH2O", "FAF", "TUE"]
YES_NO = ["family_history_with_overweight", "FAVC", "SMOKE", "SCC"]
HOW_OFTEN = ["CAEC", "CALC"]
CHOICES = ["Gender", "MTRANS"]
COLUMNS = NUMBERS + YES_NO + HOW_OFTEN + CHOICES

OFTEN_ORDER = ["no", "Sometimes", "Frequently", "Always"]


def clean(df):
    """Fix the messy values in the raw csv ('Nope', 'male', missing values ...)."""
    df = df.drop(columns=["Id"], errors="ignore").replace("Nope", "no")
    df["Gender"] = df["Gender"].replace({"male": "Male", "LGBTQAB+": "Other"})
    df["MTRANS"] = df["MTRANS"].replace({"Motorbike": "Bike"})
    df["CAEC"] = df["CAEC"].fillna("Sometimes")
    df["MTRANS"] = df["MTRANS"].fillna("Public_Transportation")
    for c in NUMBERS:
        df[c] = df[c].fillna(df[c].median()).round().astype(int)
    return df.drop_duplicates()


def bmi(weight_kg, height_m):
    return round(weight_kg / height_m ** 2, 1)


def bmi_group(value):
    if value < 18.5:
        return "Underweight"
    if value < 25:
        return "Healthy"
    if value < 30:
        return "Overweight"
    if value < 35:
        return "Obese"
    return "Severely Obese"


def feet_to_m(feet, inches):
    return round((feet * 12 + inches) * 0.0254, 2)


def load_model():
    with open(MODEL_FILE, "rb") as f:
        return pickle.load(f)


def heavy_chance(model, person):
    """Chance (0-1) that someone with these habits is Overweight or heavier."""
    row = pd.DataFrame([person])[COLUMNS]
    return float(model.predict_proba(row)[0, 1])


# One small change at a time, to see which habit matters most for this person
CHANGES = [
    ("Roz thoda workout (hafte mein 4-5 din)", "FAF", 3),
    ("Fried / junk food kam karo", "FAVC", "no"),
    ("Snacking kabhi-kabhi tak lao", "CAEC", "Sometimes"),
    ("Roz 2 litre se zyada paani", "CH2O", 3),
    ("Har khaane mein sabzi", "FCVC", 3),
    ("Screen time 2 ghante se kam", "TUE", 0),
    ("Calories track karna shuru karo", "SCC", "yes"),
    ("Paas jaana ho to paidal / cycle", "MTRANS", "Walking"),
    ("Alcohol band", "CALC", "no"),
]


def what_if(model, person):
    now = heavy_chance(model, person)
    out = []
    for text, col, value in CHANGES:
        if person[col] == value:
            continue
        new = dict(person)
        new[col] = value
        out.append((text, heavy_chance(model, new) - now))
    out.sort(key=lambda x: x[1])  # biggest drop first
    # and everything together
    best = dict(person)
    for _, col, value in CHANGES:
        best[col] = value
    return now, out, heavy_chance(model, best)
