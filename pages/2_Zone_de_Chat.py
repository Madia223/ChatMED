# fichier : 2_Zone_de_Chat.py

import streamlit as st
import ollama

st.set_page_config(page_title="Assistant Santé - Chat", page_icon="🩺")

st.title("💬 Assistant Santé IA (Multilingue)")

st.markdown("""
Bienvenue dans votre assistant médical virtuel.  
Décrivez ce que vous ressentez, en **français** ou en **anglais**, et l'IA vous répondra dans la même langue.  
""")

# Stockage de l'historique
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Champ d'entrée utilisateur
user_input = st.chat_input("Décris ton état de santé ici...")

# Si l'utilisateur envoie un message
if user_input:
    # Ajouter la requête à l'historique
    st.session_state.chat_history.append({"role": "user", "content": user_input})

    # Préparer les messages pour Ollama (historique complet)
    messages = [
        {"role": "system", "content": (
            "Tu es un assistant médical bienveillant et multilingue. "
            "Réponds toujours dans la même langue que celle utilisée par l'utilisateur. "
            "Donne des conseils simples de santé, sans poser de diagnostic médical."
        )}
    ] + st.session_state.chat_history

    # Appel à Ollama (modèle mistral)
    with st.spinner("Réflexion en cours..."):
        try:
            response = ollama.chat(
                model="mistral",
                messages=messages
            )
            bot_reply = response['message']['content']
            st.session_state.chat_history.append({"role": "assistant", "content": bot_reply})
        except Exception as e:
            st.error(f"Erreur de l'assistant IA : {e}")

# Affichage de l'historique dans l'ordre
for msg in st.session_state.chat_history:
    if msg["role"] == "user":
        with st.chat_message("👤"):
            st.markdown(msg["content"])
    else:
        with st.chat_message("🤖"):
            st.markdown(msg["content"])
