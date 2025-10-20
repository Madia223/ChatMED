import streamlit as st
import json
from pathlib import Path



st.set_page_config(page_title="Infos du patient", layout="centered", initial_sidebar_state="expanded", page_icon="🩺")

col1, col2 = st.columns(2)
with col1:
    col1 = st.image("images/CHATMED.png", width=150)
with col2:
    st.markdown('<h3 style="font-family:Times New Roman; color:#0d79e4; font-size:50px; margin-left:-200px; margin-top:30px;">Informations du patient</h3>', unsafe_allow_html=True)

# Dossier/fichier de sauvegarde
data_path = Path("data")
data_file = data_path / "patient_info.json"
data_path.mkdir(exist_ok=True)

# Chargement automatique si fichier existant
if "patient_info" not in st.session_state:
    if data_file.exists():
        with open(data_file, "r", encoding="utf-8") as f:
            st.session_state.patient_info = json.load(f)
    else:
        st.session_state.patient_info = {}

# Pré-remplir les champs si déjà enregistrés
info = st.session_state.patient_info
with st.form("patient_formulaire"):
    nom = st.text_input("Nom complet", value=info.get("nom", ""), help="Le nom complet du patient")
    age = st.number_input("Âge", min_value=0, max_value=120, step=1, value=int(info.get("age", 0)), help="Âge du patient en années")
    genre = st.selectbox("Genre", ["Masculin", "Féminin"], index=["Masculin", "Féminin"].index(info.get("genre", "Masculin")))
    numero_telephone = st.text_input("Votre numéro de téléphone", help="Numéro de téléphone du patient")
    email = st.text_input("Votre Email", help="L'adresse mail du patient")
    antecedents = st.text_area("Antécédents médicaux", value=info.get("antecedents", ""), placeholder="Ex: Allergies, maladies chroniques, etc.", help="Liste des antécédents médicaux du patient")
    langue = st.selectbox("Langue préférée", ["Français", "Anglais", "Espagnol"], index=["Français", "Anglais", "Espagnol"].index(info.get("langue", "Français")), help="Langue dans laquelle le patient préfère communiquer")

    submitted = st.form_submit_button("Enregistrer")

    if submitted:
        st.session_state.patient_info = {
            "nom": nom,
            "age": age,
            "genre": genre,
            "numero_telephone": numero_telephone,
            "email": email,
            "antecedents": antecedents,
            "langue": langue
        }

        # Sauvegarde dans le fichier JSON
        with open(data_file, "w", encoding="utf-8") as f:
            json.dump(st.session_state.patient_info, f, ensure_ascii=False, indent=2)

        st.success(f"Informations enregistrées pour {nom} ✅")

# Affichage résumé
if st.session_state.patient_info:
    #st.markdown("<style> .body{background-color:blue; font-family:Times New Roman; } </style>", unsafe_allow_html=True)
    st.subheader("📋 Profil enregistré")
    with st.expander("Voir votre profil"):
        col1, col2, col3 = st.columns(3)
        with col1:
                st.image("images/logo.png")
        with col2:
            for k, v in st.session_state.patient_info.items():
                    st.markdown(f"**{k.capitalize()}** : {v}")
        with col3:
                st.write(" ")
        
        
        
