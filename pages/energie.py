"""
pages/energie.py
=================
Page de la catégorie "Énergie" : affiche la grille d'outils (dont le
calculateur photovoltaïque, disponible).
"""

import streamlit as st
from modules import auth
from modules.ui_components import page_title, tool_card, coming_soon_category
from config import get_tools


CATEGORY_KEY = "energie"
CATEGORY_LABEL = "Énergie"


def render() -> None:
    page_title("⚡", CATEGORY_LABEL, "Calculateurs dédiés à l'énergie et à l'électricité")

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
