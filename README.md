# 💪 BodyScope

**Tumhara BMI, tumhari aadatein kis taraf le ja rahi hain, aur kya badlo.**

### 👉 [Open the live app: bodyscope.streamlit.app](https://bodyscope.streamlit.app/)

[![Live app](https://img.shields.io/badge/Live%20app-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://bodyscope.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9.1-F7931E?logo=scikitlearn&logoColor=white)
![Gemini](https://img.shields.io/badge/AI%20advice-Gemini-4285F4?logo=googlegemini&logoColor=white)

[![BodyScope screenshot](assets/screenshot.png)](https://bodyscope.streamlit.app/)

## What it tells you

1. **Where you are today.** Your BMI and its group (Underweight, Healthy, Overweight, Obese, Severely Obese), straight from the formula.
2. **Where your habits point.** A model that looks only at your lifestyle (food, water, exercise, screen time, travel, family history), not your height or weight, and says how often people with habits like yours were overweight or heavier. If your weight is fine but your habits point the other way, the app tells you.
3. **What to change first.** The app tries one change at a time (more exercise, less fried food, more vegetables …) and ranks them by how much they lower that number for you.
4. **Advice in your language.** Gemini turns the above into short, practical tips in Hinglish, Hindi, English or Gujarati.

Nothing you type is saved anywhere.

## The model

- **Data:** [UCI "Estimation of obesity levels based on eating habits and physical condition"](https://archive.ics.uci.edu/dataset/544) (Mexico, Peru, Colombia). The raw file has 10,310 rows, but most are repeats; after removing them, **2,638 people** are left. Without this step the same person sits in both train and test and the score looks almost perfect.
- **Question it answers:** with these habits, is this person overweight or heavier? (yes / no)
- **Model:** gradient boosting with common-sense rules built in. More exercise, more vegetables, more water or tracking calories can only lower the chance; more junk food, snacking, alcohol, screen time or a family history can only raise it. Without these rules the model learned odd patterns from the data, like "drinking more water raises weight".
- **Score on 20% held-out data:** accuracy **84.5%**, ROC-AUC **0.91** (`model/scores.json`).

## Project structure

```
app_deployement.py   the Streamlit app
helpers.py           BMI, data cleaning, model input, what-if (shared by app and training)
train.py             cleans the data, trains, saves model/habits_model.pkl
model/               trained model + scores
data/obesity.csv     raw dataset
assets/              screenshot
```

## Run it yourself

```bash
pip install -r requirements.txt
streamlit run app_deployement.py
python train.py        # to retrain the model
```

## Limits

- The data comes from three Latin American countries, not India, so treat the habits number as a rough signal, not a verdict.
- BMI does not see muscle vs fat, so a fit, muscular person can show as Overweight.
- This is a learning project, not medical advice. See [Disclaimer.md](Disclaimer.md).

---

Made by **Aviral Meharishi** · [LinkedIn](https://www.linkedin.com/in/aviralmeharishi/) · aviralmeharishi@gmail.com
