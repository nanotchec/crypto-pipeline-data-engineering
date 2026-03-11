"""Dashboard Streamlit de demonstration locale."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from visualisation.requetes import lire_actifs, lire_resume_marche, lire_top_performances, lire_volatilite

st.set_page_config(page_title="Plateforme analytique crypto", page_icon="📈", layout="wide")

st.markdown(
    """
    <style>
    .bloc-kpi {
        padding: 1rem;
        border-radius: 16px;
        background: linear-gradient(135deg, #0f172a 0%, #1d4ed8 100%);
        color: white;
        box-shadow: 0 8px 30px rgba(15, 23, 42, 0.2);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Plateforme analytique crypto")
st.caption("Démonstrateur local d'un pipeline Data Engineering avec Airflow, PostgreSQL, dbt, FastAPI et Streamlit.")

resume = lire_resume_marche()
top = pd.DataFrame(lire_top_performances())
volatilite = pd.DataFrame(lire_volatilite())
actifs = pd.DataFrame(lire_actifs())

colonne_1, colonne_2, colonne_3, colonne_4 = st.columns(4)
colonne_1.metric("Actifs suivis", resume["nombre_actifs"])
colonne_2.metric("Performance moyenne", f"{(resume['performance_moyenne_pct'] or 0):.2f} %")
colonne_3.metric("Leader du jour", resume["actif_le_plus_performant"] or "n/a")
colonne_4.metric("Volatilité moyenne", f"{(resume['volatilite_moyenne_pct'] or 0):.2f} %")

gauche, droite = st.columns([2, 1])

with gauche:
    st.subheader("Top actifs par performance journalière")
    if not top.empty:
        st.dataframe(top, use_container_width=True, hide_index=True)
        graphique = top[["nom", "rendement_journalier_pct"]].set_index("nom")
        st.bar_chart(graphique)
    else:
        st.info("Les agrégats de performance ne sont pas encore disponibles.")

with droite:
    st.subheader("Volatilité récente")
    if not volatilite.empty:
        st.dataframe(volatilite, use_container_width=True, hide_index=True)
    else:
        st.info("Les indicateurs de volatilité ne sont pas encore disponibles.")

st.subheader("Référentiel des actifs suivis")
if not actifs.empty:
    st.dataframe(actifs, use_container_width=True, hide_index=True)
else:
    st.info("Aucun actif disponible pour le moment.")
