import streamlit as st
import pandas as pd

st.set_page_config(page_title="Profil du Docteur", layout="wide")

df = pd.read_csv("data/doctors.csv")
df["doctor_id"] = df["doctor_id"].astype(str).str.strip()  # 🔧 nettoyage important

query_params = st.query_params
doctor_id = query_params.get("id", [None])[0]

if doctor_id is None:
    st.error("Aucun identifiant de docteur fourni.")
    st.stop()

# 🧪 debug temporaire
# st.write("ID reçu:", doctor_id)
# st.write("IDs dans le CSV:", df["doctor_id"].tolist())

doctor = df[df["doctor_id"] == doctor_id]

if doctor.empty:
    st.error("Docteur introuvable.")
    st.stop()

doctor = doctor.iloc[0]

st.markdown(f"## Dr {doctor['first_name']} {doctor['last_name']}")
st.image("images/logo.png", width=200)
st.write(f"📧 {doctor['email']}")
st.write(f"📞 {doctor['phone_number']}")
st.write(f"🩺 {doctor['specialization']}")
