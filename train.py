# Trains the habits model and saves it to model/habits_model.pkl
# The model answers one question: with these habits, how likely is a person
# to be Overweight or heavier?
# Run:  python train.py
#
# Data: UCI "Estimation of obesity levels based on eating habits and physical
# condition" (Mexico, Peru, Colombia), with extra synthetic rows.
# The raw file has thousands of repeated rows, so they are removed first;
# otherwise the same person lands in both train and test and the score looks fake.

import json
import pickle

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder

from helpers import (CHOICES, COLUMNS, HOW_OFTEN, LABEL_TO_GROUP, MODEL_FILE,
                     NUMBERS, OFTEN_ORDER, YES_NO, clean)
from sklearn.metrics import roc_auc_score

df = clean(pd.read_csv("data/obesity.csv"))
# 1 = Overweight or heavier, 0 = Underweight / Healthy
df["heavy"] = df["NObeyesdad"].map(LABEL_TO_GROUP).isin(["Overweight", "Obese", "Severely Obese"]).astype(int)
print("rows after removing repeats:", len(df))

x = df[COLUMNS]
y = df["heavy"]

# Common sense rules the model must follow (+1: more of it can only raise the
# chance, -1: more of it can only lower it). Without these the model picked up
# odd patterns from the data, like "drinking more water raises weight".
rules = {
    "Age": 1, "family_history_with_overweight": 1, "FAVC": 1, "CAEC": 1, "CALC": 1, "TUE": 1,
    "FAF": -1, "FCVC": -1, "CH2O": -1, "SCC": -1,
}

prep = ColumnTransformer([
    ("numbers", "passthrough", NUMBERS),
    ("yes_no", OrdinalEncoder(categories=[["no", "yes"]] * len(YES_NO)), YES_NO),
    ("how_often", OrdinalEncoder(categories=[OFTEN_ORDER] * len(HOW_OFTEN)), HOW_OFTEN),
    ("choices", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CHOICES),
], verbose_feature_names_out=False).set_output(transform="pandas")
model = Pipeline([
    ("prep", prep),
    ("model", HistGradientBoostingClassifier(
        max_iter=300, learning_rate=0.05, monotonic_cst=rules, random_state=7)),
])

# check on 20% the model has never seen
x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=7, stratify=y)
model.fit(x_train, y_train)
chance = model.predict_proba(x_test)[:, 1]
acc = accuracy_score(y_test, chance > 0.5)
auc = roc_auc_score(y_test, chance)
print("test accuracy:", round(acc, 3), " ROC-AUC:", round(auc, 3))

# final model learns from all rows
model.fit(x, y)
with open(MODEL_FILE, "wb") as f:
    pickle.dump(model, f)

with open("model/scores.json", "w") as f:
    json.dump({"rows_used": len(df), "test_accuracy": round(acc, 3), "test_roc_auc": round(auc, 3)}, f, indent=2)
