"""
pages/about.py
===============
Page "À propos" : présentation de la plateforme.
"""

import streamlit as st
from modules.ui_components import page_title
from config import APP_NAME, APP_DESCRIPTION, APP_VERSION


def render() -> None:
    page_title("ℹ️", "À propos", f"{APP_NAME} — Version {APP_VERSION}")

    st.markdown(APP_DESCRIPTION)

    st.divider()
    st.subheader("Notre vision")
    st.markdown(
        """
        Engineering Tools Hub a pour ambition de devenir la boîte à outils de
        référence des ingénieurs et techniciens francophones : un catalogue
        grandissant de calculateurs fiables, couvrant l'énergie, la
        construction, l'eau, l'industrie, la data, la finance et
        l'agriculture — le tout accessible depuis un seul espace de travail.
        """
    )

    st.subheader("Technologies utilisées")
    st.markdown(
        """
        - **Python** — langage principal
        - **Streamlit** — interface web interactive
        - **SQLite** — base de données embarquée
        - **Pandas / Plotly** — traitement et visualisation des données
        - **ReportLab** — génération de rapports PDF
        - **OpenPyXL** — export de données Excel
        """
    )

    st.subheader("Contact")
    st.markdown("📧 contact@engineeringtoolshub.example")
