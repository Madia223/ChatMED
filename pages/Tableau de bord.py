import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

# Chargement des données
@st.cache_data
def load_data():
    df = pd.read_csv("data/blood_bank_stock_dataset.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df

df = load_data()

# Titre
st.title("🩸 Tableau de Bord - Prédiction des Stocks de Sang")
st.markdown("Analyse des niveaux de stock par groupe sanguin et prédiction du stock final pour le jour suivant.")

# Sélection du groupe sanguin
groupes = df["groupe_sanguin"].unique()
selected_group = st.selectbox("Sélectionnez un groupe sanguin :", sorted(groupes))

# Filtrage des données
df_group = df[df["groupe_sanguin"] == selected_group].sort_values("date")
df_group["day_number"] = (df_group["date"] - df_group["date"].min()).dt.days

# Affichage du tableau
st.subheader(f"📅 Données pour le groupe {selected_group}")
st.dataframe(df_group[["date", "stock_initial", "entrees", "sorties", "stock_final"]].reset_index(drop=True))

# Régression linéaire pour prédiction
X = df_group[["day_number"]]
y = df_group["stock_final"]
model = LinearRegression()
model.fit(X, y)
future_day = [[X["day_number"].max() + 1]]
predicted_stock = model.predict(future_day)[0]

# Graphique
st.subheader("📈 Évolution du stock final dans le temps")
fig, ax = plt.subplots()
ax.plot(df_group["date"], df_group["stock_final"], marker='o', label="Stock final réel")
ax.plot(df_group["date"].max() + pd.Timedelta(days=1), predicted_stock, 'ro', label="Prédiction J+1")
ax.axhline(50, color='red', linestyle='--', label="Seuil critique (50)")
ax.set_title(f"Évolution du stock - {selected_group}")
ax.set_xlabel("Date")
ax.set_ylabel("Stock final")
ax.legend()
st.pyplot(fig)

# Résultat de la prédiction
st.subheader("🔮 Prédiction du stock final à J+1")
st.metric(label="Stock final estimé (J+1)", value=f"{predicted_stock:.2f} poches")

# Alerte seuil bas
if predicted_stock < 50:
    st.warning("⚠️ Le stock prévu est sous le seuil critique de 50 poches !")
else:
    st.success("✅ Le stock prévu est suffisant.")

# Pied de page
st.markdown("---")
st.markdown("Application Streamlit - Prédiction des stocks de sang © 2025")
