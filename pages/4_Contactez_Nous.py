import streamlit as st
import pandas as pd


st.set_page_config(page_title="Contactez nous", layout="wide", initial_sidebar_state="expanded", page_icon="🩺")

df = pd.read_csv("data/doctors.csv")

pediatricians = df[df['specialization'] == 'Pediatrics']
dematologists = df[df['specialization'] == 'Dermatology']
oncologists = df[df['specialization'] == 'Oncology']

col1, col2 = st.columns(2)
with col1:
    col1 = st.image("images/CHATMED.png", width=150)
with col2:
    st.markdown('<h3 style="font-family:Times New Roman; color:#0d79e4; font-size:50px; margin-left:-200px; margin-top:30px;">Nos Médécins</h3>', unsafe_allow_html=True)

st.subheader("Médécin Dermatologue", divider="blue")
#coll1, coll2, coll3 = st.columns(3)
#with coll1:
cols = st.columns(3)
# container1 = st.container(border=True)
# container1.image("images/logo.png")
# container1.markdown("<h3>Dr FANCHEU</h3>",unsafe_allow_html=True)
# container1.link_button("En savoir plus", url="http://localhost:8501/Informations_du_patient", type="primary")
#st.title("Nos Médecins Dermatologues")

for i, (_, row) in enumerate(dematologists.iterrows()):
    col1 = cols[i % 3]  # Répartit dans les 3 colonnes
    with col1:
        #st.image(row["photo"], width=100)
        co1 = st.container(border=True)
        #co1.image("images/.png")
        co1.image(row['photo'], width=100)  
        co1.subheader("Dr " + row["first_name"] + " " + row["last_name"])
        co1.write(f"📧 Email : {row['email']}")
        co1.write(f"📞 Téléphone : {row['phone_number']}")
        # url = f"/Chat_docteur?id={row['doctor_id']}"
        #  # lien vers page de chat
        # co1.link_button("En savoir plus", url=url, type="primary")
        # url = f"/Chat_docteur?id={row['doctor_id']}"
        # st.link_button("En savoir plus →", url)
        
        #st.markdown(f"[En savoir plus →]({url})", unsafe_allow_html=True)


# st.title("Nos Médecins Dermatologues")
# with coll2:
#    container2 = st.container(border=True)
#    container2.image("images/logo.png")
#    container2.markdown("<h3>Dr DAWISSA</h3>",unsafe_allow_html=True)
#    container2.link_button("En savoir plus", url="http://localhost:8501/Informations_du_patient", type="primary")

# with coll3:
#     container3 = st.container(border=True)
#     container3.image("images/logo.png")
#     container3.markdown("<h3>Dr ADAMOU </h3>",unsafe_allow_html=True)
#     container3.link_button("En savoir plus", url="http://localhost:8501/Informations_du_patient", type="primary")
  
st.subheader("Médécin Oncologue", divider="blue")
#st.html('<div class="box" style="font-family:Times New Roman; color:#0d79e4; font-size:50px; margin-left:-200px; margin-top:30px;"><a href="http://localhost:8501/Zone_de_Chat"><img src="images/logo.png" alt="Médécin 1"></div>')
cols2 = st.columns(3)
for a, (_, row) in enumerate(oncologists.iterrows()):
    col2 = cols2[a % 3]  # Répartit dans les 3 colonnes
    with col2:
        #st.image(row["photo"], width=100)
        co2 = st.container(border=True)
        #co2.image("images/logo.png")
        co2.image(row['photo'], width=100)
        co2.subheader("Dr " + row["first_name"] + " " + row["last_name"])
        co2.write(f"📧 Email : {row['email']}")
        co2.write(f"📞 Téléphone : {row['phone_number']}")
        # lien vers page de chat
        # url2 = f"/Chat_docteur?id={row['doctor_id']}"
        # co2.link_button("En savoir plus", url=url2, type="primary")

st.subheader("Médécin Pédiatre", divider="blue")
# coles1, coles2, coles3 = st.columns(3)
# with coles1:
#     container7 = st.container(border=True)
#     container7.image("images/logo.png")
#     container7.markdown("<h3>Dr CONSTANTIN</h3>",unsafe_allow_html=True)
#     container7.link_button("En savoir plus", url="http://localhost:8501/Informations_du_patient", type="primary")
# with coles2:
#     container8 = st.container(border=True)
#     container8.image("images/logo.png")
#     container8.markdown("<h3>Dr NZALI</h3>",unsafe_allow_html=True)
#     container8.link_button("En savoir plus", url="http://localhost:8501/Informations_du_patient", type="primary")
# with coles3:
#     container9 = st.container(border=True)
#     container9.image("images/logo.png")
#     container9.markdown("<h3>Dr TCHOUPE</h3>",unsafe_allow_html=True)
#     container9.link_button("En savoir plus", url="http://localhost:8501/Informations_du_patient", type="primary")

cols3 = st.columns(3)
for b, (_, row) in enumerate(pediatricians.iterrows()):
    col3 = cols3[b % 3]  # Répartit dans les 3 colonnes
    with col3:
        #st.image(row["photo"], width=100)
        co3 = st.container(border=True)
        #co3.image("images/logo.png")
        co3.image(row['photo'], width=100)
        co3.subheader("Dr " + row["first_name"] + " " + row["last_name"])
        co3.write(f"📧 Email : {row['email']}")
        co3.write(f"📞 Téléphone : {row['phone_number']}")
        # lien vers page de chat
        # url3 = f"/Chat_docteur?id={row['doctor_id']}"
        # co3.link_button("En savoir plus", url=url3, type="primary")
