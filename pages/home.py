"""
pages/home.py
=============
Page d'accueil de la plateforme.
"""

import streamlit as st
from modules import database as db
from modules.ui_components import stat_card
from config import (
    APP_NAME,
    APP_TAGLINE,
    APP_DESCRIPTION,
    LATEST_UPDATES,
    count_available_tools,
    count_total_tools,
)


def render() -> None:
    # --- Hero ---------------------------------------------------------------
    st.markdown(
        f"""
        <div class="eth-hero">
            <div class="eth-hero-logo">🛠️</div>
            <div class="eth-hero-title">{APP_NAME}</div>
            <div class="eth-hero-tagline">{APP_TAGLINE}</div>
            <div class="eth-hero-description">{APP_DESCRIPTION}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        st.write("")
    with col2:
        c1, c2 = st.columns(2)
        with c1:
            if st.button("🚀 Commencer", type="primary", use_container_width=True):
                st.session_state["page"] = "auth"
                st.rerun()
        with c2:
            if st.button("🔍 Découvrir les outils", use_container_width=True):
                st.session_state["page"] = "energie"
                st.rerun()
    with col3:
        st.write("")

    st.markdown("<br>", unsafe_allow_html=True)

    # --- Statistiques ---------------------------------------------------------
    s1, s2, s3 = st.columns(3)
    with s1:
        stat_card("Outils disponibles", str(count_available_tools()), "🧰")
    with s2:
        stat_card("Outils au catalogue", str(count_total_tools()), "📚")
    with s3:
        stat_card("Utilisateurs inscrits", str(db.count_users()), "👥")

    st.markdown("<br>", unsafe_allow_html=True)

    # --- Dernières nouveautés ---------------------------------------------------------
    st.subheader("📰 Dernières nouveautés")
    for update in LATEST_UPDATES:
        st.markdown(
            f"""
            <div style="padding:0.6rem 0; border-bottom:1px solid #E2E8F0;">
                <span style="color:#64748B; font-size:0.85rem;">{update['date']}</span><br>
                <span style="font-weight:600;">{update['text']}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
