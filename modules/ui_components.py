"""
modules/ui_components.py
=========================
Composants d'interface réutilisables à travers toute l'application.

Centraliser ces composants garantit une cohérence visuelle et évite la
duplication de code HTML/CSS dans chaque page.
"""

import streamlit as st
from config import STYLE_CSS_PATH, PLANS


def inject_css() -> None:
    """Injecte la feuille de style globale de l'application."""
    if STYLE_CSS_PATH.exists():
        with open(STYLE_CSS_PATH, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def page_title(icon: str, title: str, subtitle: str = "") -> None:
    """Affiche un en-tête de page standardisé."""
    st.markdown(
        f"""
        <div class="eth-page-header">
            <div class="eth-page-title">{icon} {title}</div>
            {f'<div class="eth-page-subtitle">{subtitle}</div>' if subtitle else ""}
        </div>
        """,
        unsafe_allow_html=True,
    )


def stat_card(label: str, value: str, icon: str = "") -> None:
    """Affiche une carte statistique compacte (utilisée sur l'accueil / le dashboard)."""
    st.markdown(
        f"""
        <div class="eth-stat-card">
            <div class="eth-stat-icon">{icon}</div>
            <div class="eth-stat-value">{value}</div>
            <div class="eth-stat-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_badge(status: str) -> str:
    """Retourne le HTML d'un badge de statut ('disponible' ou 'bientot')."""
    if status == "disponible":
        return '<span class="eth-badge eth-badge-available">Disponible</span>'
    return '<span class="eth-badge eth-badge-soon">Bientôt disponible</span>'


def plan_badge(plan: str) -> str:
    """Retourne le HTML d'un badge indiquant le plan requis pour un outil."""
    color = PLANS.get(plan, {}).get("color", "#64748B")
    return f'<span class="eth-badge" style="background:{color}22;color:{color};">{plan}</span>'


def tool_card(tool: dict, locked: bool = False) -> bool:
    """
    Affiche la carte d'un outil (nom, description, statut, plan requis) et
    retourne True si l'utilisateur a cliqué sur le bouton d'action de la carte.
    """
    available = tool["status"] == "disponible"

    with st.container(border=True):
        st.markdown(
            f"""
            <div class="eth-tool-card-header">
                <div class="eth-tool-icon">{tool['icon']}</div>
                <div>
                    <div class="eth-tool-name">{tool['name']}</div>
                    <div class="eth-tool-badges">
                        {status_badge(tool['status'])}
                        {plan_badge(tool['plan'])}
                    </div>
                </div>
            </div>
            <div class="eth-tool-description">{tool['description']}</div>
            """,
            unsafe_allow_html=True,
        )

        if not available:
            st.button("Bientôt disponible", key=f"btn_{tool['id']}", disabled=True, use_container_width=True)
            return False

        if locked:
            st.button(f"🔒 Nécessite le plan {tool['plan']}", key=f"btn_{tool['id']}", disabled=True, use_container_width=True)
            return False

        return st.button("Ouvrir →", key=f"btn_{tool['id']}", type="primary", use_container_width=True)


def coming_soon_category(category_label: str) -> None:
    """Affiche un message standard pour une catégorie sans outil disponible pour l'instant."""
    st.markdown(
        f"""
        <div class="eth-empty-state">
            <div class="eth-empty-icon">🚧</div>
            <div class="eth-empty-title">Catégorie « {category_label} » bientôt disponible</div>
            <div class="eth-empty-text">
                Nous travaillons activement sur de nouveaux calculateurs pour cette
                catégorie. Revenez bientôt !
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def empty_state(icon: str, title: str, text: str) -> None:
    """Affiche un état vide générique (ex : aucun projet, aucun historique)."""
    st.markdown(
        f"""
        <div class="eth-empty-state">
            <div class="eth-empty-icon">{icon}</div>
            <div class="eth-empty-title">{title}</div>
            <div class="eth-empty-text">{text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
