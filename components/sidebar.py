# 📄 components/sidebar.py

import streamlit as st

def afficher_sidebar(doctor_id=None):
    with st.sidebar:
        st.header("📋 Menu")

        st.link_button("🏠 Accueil", "/")
        st.link_button("💬 Zone de Chat", "/2_Zone_de_Chat")

        if doctor_id:
            st.link_button("📊 Historique", f"/?page=historique&id={doctor_id}")

        st.divider()
        st.info("Naviguez dans l'application.")
