import streamlit as st

from helpers import bmi, bmi_group, feet_to_m, heavy_chance, load_model, what_if

st.set_page_config(page_title="BodyScope", page_icon="💪")

COLORS = {"Underweight": st.warning, "Healthy": st.success, "Overweight": st.warning,
          "Obese": st.error, "Severely Obese": st.error}


def secret(name, default=None):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


# tried in order; "gemini-flash-latest" always points to Google's current Flash model
MODELS = [m for m in [secret("GEMINI_MODEL"), "gemini-flash-latest", "gemini-2.5-flash"] if m]


@st.cache_resource
def get_model():
    return load_model()


@st.cache_resource
def gemini_client(key):
    from google import genai
    from google.genai import types
    try:
        opts = types.HttpOptions(timeout=25_000, retry_options=types.HttpRetryOptions(attempts=1))
    except Exception:
        opts = types.HttpOptions(timeout=25_000)
    return genai.Client(api_key=key, http_options=opts)


def ask_gemini(prompt):
    key = secret("GOOGLE_API_KEY")
    if not key:
        return "⚠️ AI advice abhi band hai (API key set nahi hai). Upar ka result sahi hai."
    client = gemini_client(key.strip())
    problem = None
    for name in MODELS:
        try:
            text = client.models.generate_content(model=name, contents=prompt).text
            if text:
                return text
        except Exception as e:
            problem = f"{type(e).__name__}: {str(e)[:150]}"
            if "timeout" in problem.lower() or "timed out" in problem.lower():
                break
    return f"⚠️ AI advice abhi nahi mil paayi ({problem}). Upar ka result sahi hai."


st.title("💪 BodyScope")
st.caption("Tumhara BMI, tumhari aadatein kis taraf le ja rahi hain, aur kya badlo · An Aviral Meharishi creation")

with st.form("me"):
    st.subheader("Tumhare baare mein")
    a, b = st.columns(2)
    gender = a.selectbox("Gender", ["Male", "Female", "Other"])
    age = b.number_input("Age", 14, 80, 23)
    ft = a.number_input("Height (feet)", 4, 7, 5)
    inch = b.number_input("Height (inches)", 0, 11, 7)
    weight = a.number_input("Weight (kg)", 30.0, 200.0, 70.0, 0.5)
    family = b.radio("Ghar mein kisi ka weight zyada hai?", ["yes", "no"], index=1, horizontal=True,
                     format_func=lambda v: "Haan" if v == "yes" else "Nahi")

    st.subheader("Khaana-peena")
    a, b = st.columns(2)
    fried = a.radio("Fried / junk / high-calorie khaana aksar?", ["yes", "no"], index=1, horizontal=True,
                    format_func=lambda v: "Haan" if v == "yes" else "Nahi")
    veg = b.select_slider("Khaane mein sabzi", [1, 2, 3], 2,
                          format_func=lambda v: {1: "Kabhi nahi", 2: "Kabhi-kabhi", 3: "Har baar"}[v])
    meals = a.select_slider("Din mein kitne main meals", [1, 2, 3, 4], 3)
    snack = b.select_slider("Meals ke beech snacking", ["no", "Sometimes", "Frequently", "Always"], "Sometimes",
                            format_func=lambda v: {"no": "Nahi", "Sometimes": "Kabhi-kabhi",
                                                   "Frequently": "Aksar", "Always": "Hamesha"}[v])
    water = a.select_slider("Paani roz", [1, 2, 3], 2,
                            format_func=lambda v: {1: "1 litre se kam", 2: "1-2 litre", 3: "2 litre se zyada"}[v])
    alcohol = b.select_slider("Alcohol", ["no", "Sometimes", "Frequently", "Always"], "no",
                              format_func=lambda v: {"no": "Nahi", "Sometimes": "Kabhi-kabhi",
                                                     "Frequently": "Aksar", "Always": "Roz"}[v])
    counting = a.radio("Calories track karte ho?", ["yes", "no"], index=1, horizontal=True,
                       format_func=lambda v: "Haan" if v == "yes" else "Nahi")
    smoke = b.radio("Smoking?", ["yes", "no"], index=1, horizontal=True,
                    format_func=lambda v: "Haan" if v == "yes" else "Nahi")

    st.subheader("Din bhar")
    a, b = st.columns(2)
    workout = a.select_slider("Exercise / workout", [0, 1, 2, 3], 1,
                              format_func=lambda v: {0: "Bilkul nahi", 1: "Hafte mein 1-2 din",
                                                     2: "Hafte mein 2-4 din", 3: "Hafte mein 4-5 din"}[v])
    screen = b.select_slider("Phone / laptop (kaam ke alawa)", [0, 1, 2], 1,
                             format_func=lambda v: {0: "0-2 ghante", 1: "3-5 ghante", 2: "5+ ghante"}[v])
    travel = a.selectbox("Zyada tar aana-jaana", ["Public_Transportation", "Walking", "Automobile", "Bike"],
                         format_func=lambda v: {"Public_Transportation": "Bus / metro / train", "Walking": "Paidal",
                                                "Automobile": "Car / auto", "Bike": "Bike / cycle"}[v])
    lang = b.selectbox("AI advice kis language mein?", ["Hinglish", "Hindi", "English", "Gujarati"])

    go = st.form_submit_button("💬 Mera result dikhao")

if go:
    model = get_model()
    person = {
        "Age": age, "Gender": gender, "family_history_with_overweight": family, "FAVC": fried,
        "FCVC": veg, "NCP": meals, "CAEC": snack, "SMOKE": smoke, "CH2O": water, "SCC": counting,
        "FAF": workout, "TUE": screen, "CALC": alcohol, "MTRANS": travel,
    }

    # 1. where you are today
    my_bmi = bmi(weight, feet_to_m(ft, inch))
    group = bmi_group(my_bmi)
    st.subheader("1. Aaj kahan ho")
    COLORS[group](f"**BMI {my_bmi}** · {group}")

    # 2. where your habits point
    now, changes, best = what_if(model, person)
    st.subheader("2. Tumhari aadatein kis taraf le ja rahi hain")
    st.progress(min(now, 1.0))
    st.write(f"Tumhare jaisi aadaton wale logon mein se lagbhag **{now*100:.0f}%** Overweight ya usse zyada the.")
    if group in ("Underweight", "Healthy") and now >= 0.5:
        st.warning("Weight abhi theek hai, par aadatein weight badhne ki taraf ishara kar rahi hain.")
    elif group not in ("Underweight", "Healthy") and now < 0.5:
        st.info("Aadatein achhi direction mein hain. Inhe banaye rakho, weight dheere-dheere saath dega.")

    # 3. what to change
    useful = [(t, d) for t, d in changes if d < -0.005]
    st.subheader("3. Kya badloge to sabse zyada farak padega")
    if useful:
        for text, d in useful[:5]:
            st.write(f"- **{text}**: {d*100:.0f} points")
        st.write(f"Sab badlav ek saath karo to: **{now*100:.0f}% → {best*100:.0f}%**")
    else:
        st.write("Tumhari aadatein pehle se kaafi achhi hain. 👏")

    # 4. AI advice
    st.subheader("4. 🗣️ Dr. Gemi ki salah")
    tips = "\n".join(f"- {t}" for t, _ in useful[:5]) or "- (none, habits already good)"
    prompt = f"""You are a friendly fitness coach (not a doctor).
Person: {gender}, {age} years, BMI {my_bmi} ({group}).
Habits model: {now*100:.0f}% of people with similar habits are overweight or heavier.
Changes that help this person most, best first:
{tips}

Write only in {lang}. Start with one warm line about where they stand.
Then give 6 short, practical tips built around the changes above, fitting an Indian daily routine.
End with one line of encouragement. No medical claims, no diet pills, no extreme diets. Max 180 words."""
    with st.spinner("Dr. Gemi soch rahe hain..."):
        st.markdown(ask_gemini(prompt))

    st.caption("Ye ek AI tool hai, doctor ki salah ki jagah nahi. Koi health problem ho to doctor se milo. "
               "Tumhara data kahin save nahi hota.")

with st.expander("Ye kaise kaam karta hai"):
    st.write(
        "**BMI** seedha formula se: weight ÷ height². "
        "**Habits model** sirf aadaton ko dekhta hai (height/weight nahi) aur batata hai ki aisi aadaton "
        "wale log kitni baar Overweight ya usse zyada hote hain. Model ko common-sense rules follow karne "
        "ko bola gaya hai, jaise zyada exercise se chance kabhi nahi badhta. "
        "Data: UCI Obesity dataset (Mexico, Peru, Colombia), repeat rows hata ke 2,638 log. "
        "Test pe accuracy 84.5%, ROC-AUC 0.91.")
