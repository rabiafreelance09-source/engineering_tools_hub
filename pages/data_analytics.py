"""
pages/data_analytics.py
Page de la categorie "Data Analytics". Aucun outil n'est encore implemente :
la page affiche l'etat "Bientot disponible" genere par ui_components.
Des que des outils seront ajoutes dans config.TOOLS["data_analytics"], la grille
de cartes s'affichera automatiquement, sans modifier ce fichier.
"""

import streamlit as st
from modules import auth
from modules.ui_components import page_title, coming_soon_category, tool_card
from config import get_tools

CATEGORY_KEY = "data_analytics"
CATEGORY_LABEL = "Data Analytics"


def render() -> None:
    page_title("📊", CATEGORY_LABEL, "Calculateurs professionnels — categorie en preparation")

    tools = get_tools(CATEGORY_KEY)
    if not tools:
        coming_soon_category(CATEGORY_LABEL)
        return

    cols = st.columns(3)
    for i, tool in enumerate(tools):
        locked = tool["status"] == "disponible" and not auth.has_access(tool["plan"])
        with cols[i % 3]:
            clicked = tool_card(tool, locked=locked)
            if clicked and tool.get("page"):
                st.session_state["page"] = tool["page"]
                st.rerun()
