import streamlit as st
from PIL import Image
from streamlit_extras.stylable_container import stylable_container
#from pages import Informations_du_patient


st.set_page_config(page_title="Bienvenue", layout="centered", initial_sidebar_state="collapsed", page_icon="🩺")

# with st.sidebar:
#     with stylable_container(
#         key="custom_sidebar", 
#         css_styles="""{
#     background-color: #f0f2f6;
#     border-radius: 10px;
#     padding:20px;
#     color:#31333F;
#     font-size:16px;
#     }
# """, 
#     ):
#        st.markdown("Menu personnalisé")
#        st.page_link("pages/1_informations_du_patient", label="Infos")
#        st.page_link("pages/2_Zone_de_Chat", label="Zone")


image = Image.open("images/CHATMED.png")
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.image(image)  # Logo

st.title("Assistant Médical Intelligent Multilingue")
st.write("Une solution numérique innovante capable de comprendre, analyser et répondre aux besoins médicaux dans plusieurs langues. Grâce à l'intelligence artificielle et au traitement du langage naturel, cet assistant facilite l'accès à l'information médicale, quel que soit le contexte linguistique ou géographique.")
coll1, coll2, coll3= st.columns([1, 2, 1])
with coll2:
    st.link_button("Commencer la conversation", url="http://localhost:8501/Informations_du_patient", type="primary", icon="💬")

st.balloons()