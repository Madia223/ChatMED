import streamlit as st
from pathlib import Path
import json

from fpdf import FPDF
import tempfile


# ---------------- CONFIGURATION DE LA PAGE ----------------
st.set_page_config(page_title="Historique", layout="wide", page_icon="🩺")

# ---------------- ENTÊTE AVEC IMAGE ----------------
col1, col2 = st.columns(2)
with col1:
    st.image("images/CHATMED.png", width=150)
with col2:
    st.markdown('<h3 style="font-family:Times New Roman; color:#0d79e4; font-size:50px; margin-left:-250px; margin-top:30px;">Historique de Navigation</h3>', unsafe_allow_html=True)

# ---------------- CHARGEMENT DEPUIS LE FICHIER JSON ----------------
data_file = Path("../data/discussion_info.json")

if data_file.exists():
    with open(data_file, "r", encoding="utf-8") as f:
        try:
            messages = json.load(f)
        except json.JSONDecodeError:
            st.error("Erreur : le fichier d'historique est corrompu.")
            messages = []
else:
    messages = []

# ---------------- AFFICHAGE DES MESSAGES ----------------
if messages:
    for msg in messages:
        role = msg.get("role", "assistant")  # Valeur par défaut = assistant
        content = msg.get("content", "")
        with st.chat_message(role):
            st.markdown(content)
else:
    st.info("Aucun message sauvegardé pour le moment.")


def generate_pdf(messages):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    pdf.set_text_color(33, 150, 243)  # bleu assistant
    pdf.set_font("Arial", style='B', size=12)
    pdf.cell(200, 10, txt="Historique de la discussion - ChatMED", ln=True, align='C')
    pdf.ln(10)

    for msg in messages:
        role = msg.get("role", "")
        raw_content = msg.get("content", "")
        
        if isinstance(raw_content, list):
            content = "\n".join(str(item) for item in raw_content)
        else:
            content = str(raw_content).strip()

        if role == "user":
            pdf.set_text_color(0, 0, 0)
            pdf.set_font("Arial", "B", 12)
            pdf.multi_cell(0, 10, f"Patient : {content}")
        elif role == "assistant":
            pdf.set_text_color(0, 0, 0)
            pdf.set_font("Arial", "", 12)
            pdf.multi_cell(0, 10, f"ChatMED : {content}")

        pdf.ln(5)


    # Création d’un fichier temporaire PDF
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf.output(tmp_file.name)
    return tmp_file.name

# Si on a des messages, proposer le téléchargement
if messages:
    pdf_path = generate_pdf(messages)
    with open(pdf_path, "rb") as f:
        st.download_button(
            label="📄 Télécharger la conversation en PDF",
            data=f,
            file_name="chatmed_conversation.pdf",
            mime="application/pdf"
        )
generate_pdf(messages)