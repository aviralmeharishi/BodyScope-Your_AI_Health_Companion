<div align="center">

# 💪 BodyScope

**Know where you stand. See where your habits are taking you. Change what matters most.**

### 🚀 Live app: [bodyscope.streamlit.app](https://bodyscope.streamlit.app/)

<a href="https://bodyscope.streamlit.app/"><img src="https://img.shields.io/badge/▶%20Try%20the%20live%20app-bodyscope.streamlit.app-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Try the live app"></a>

<sub>Free hosting puts the app to sleep when nobody uses it. If you see a "Zzzz" page, click the button and it is back in about a minute.</sub>

<br><br>

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9.1-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-AI%20advice-4285F4?style=flat-square&logo=googlegemini&logoColor=white)

<br>

<a href="https://bodyscope.streamlit.app/"><img src="assets/screenshot.png" alt="BodyScope app" width="100%"></a>

</div>

> [!TIP]
> ### 🚀 Live app → **[bodyscope.streamlit.app](https://bodyscope.streamlit.app/)**
> Open it in your browser, no install needed.

---

## ✨ What it does

| | Step | What you get |
|:-:|---|---|
| 📏 | **Where you are** | Your BMI and its group, from the formula: Underweight, Healthy, Overweight, Obese or Severely Obese. |
| 🧭 | **Where your habits point** | A model that reads only your lifestyle (food, water, exercise, screen time, travel, family history) and tells you how often people with habits like yours were overweight or heavier. |
| 🎯 | **What to change first** | Every habit is changed one at a time and ranked by how much it lowers that number, for you specifically. |
| 🗣️ | **Advice in your language** | Gemini turns your result into short, practical tips in Hinglish, Hindi, English or Gujarati. |

> 🔒 **Private by design.** Nothing you enter is stored. Your answers are used once and gone when you close the page.

---

## 🧠 The model

<table>
<tr>
<td width="50%" valign="top">

**The question it answers**
With these habits, is this person overweight or heavier?

**What it sees**
Lifestyle only. Height and weight are left out on purpose, because BMI already covers them.

**Common-sense rules built in**
More exercise, vegetables or water can only lower the chance. More junk food, snacking, alcohol or screen time can only raise it.

</td>
<td width="50%" valign="top">

**Score on held-out data**

| Metric | Value |
|---|---:|
| Accuracy | **84.5%** |
| ROC-AUC | **0.91** |
| People in data | **2,638** |

</td>
</tr>
</table>

<details>
<summary><b>Two things I found while building it</b></summary>
<br>

**1. The dataset repeats itself.** The [UCI obesity dataset](https://archive.ics.uci.edu/dataset/544) has 10,310 rows, but only 2,638 unique people. Before removing the repeats, the score looked almost perfect, because the same person sat in both the training and the test set.

**2. Raw models learn strange things.** Without the common-sense rules, the model said that drinking more water *raises* weight. The rules keep its advice sensible without hurting accuracy much.

</details>

---

## 🗂️ Inside the repo

```
app_deployement.py   Streamlit app
helpers.py           BMI, data cleaning, model input, what-if
train.py             cleans the data, trains, saves the model
model/               trained model + scores
data/obesity.csv     raw dataset
assets/              screenshot
```

## 🚀 Run it locally

```bash
pip install -r requirements.txt
streamlit run app_deployement.py
```

Retrain the model anytime with `python train.py`.

---

## ⚠️ Good to know

- The data comes from Mexico, Peru and Colombia, not India. Read the habits number as a signal, not a verdict.
- BMI can't tell muscle from fat, so a muscular person may show as Overweight.
- BodyScope is a learning project, not medical advice. See [Disclaimer](Disclaimer.md).

<div align="center">

<br>

Made with ❤️ by **Aviral Meharishi**

[LinkedIn](https://www.linkedin.com/in/aviralmeharishi/) · [GitHub](https://github.com/aviralmeharishi) · aviralmeharishi@gmail.com

</div>
