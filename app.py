"""
app.py
======
Point d'entrée de la plateforme Engineering Tools Hub.

Rôles de ce fichier :
1. Configurer la page Streamlit (titre, layout, favicon).
2. Initialiser la base de données SQLite (si besoin).
3. Initialiser l'état de session (utilisateur, page active).
4. Injecter le CSS global.
5. Construire le menu latéral (navigation par catégories).
6. Router vers la page demandée (pattern "single-page router" : chaque
   page vit dans pages/<nom>.py et expose une fonction render()).

Ce routeur "maison" (plutôt que le multipage natif de Streamlit) est un
choix architectural volontaire : il permet de garder un contrôle total sur
la sidebar (icônes personnalisées, verrouillage des outils Premium, état
de connexion) tout en gardant chaque page dans un fichier séparé et
autonome — donc facilement extensible.
"""

import streamlit as st

from config import (
    APP_NAME,
    CATEGORIES,
    TOP_MENU,
    ACCOUNT_MENU,
)
from modules import database as db
from modules import auth
from modules.ui_components import inject_css

# Pages
from pages import (
    home,
    energie,
    construction,
    eau,
    industrie,
    data_analytics,
    finance,
    agriculture,
    account,
    pricing,
    about,
    dashboard,
    settings,
    auth_page,
    pv_calculator,
)

# ---------------------------------------------------------------------------
# Registre des pages : associe une clé de routage à sa fonction render().
# Ajouter une nouvelle page = ajouter une ligne ici (+ le fichier pages/xxx.py).
# ---------------------------------------------------------------------------
PAGE_REGISTRY = {
    "home": home.render,
    "energie": energie.render,
    "construction": construction.render,
    "eau": eau.render,
    "industrie": industrie.render,
    "data_analytics": data_analytics.render,
    "finance": finance.render,
    "agriculture": agriculture.render,
    "account": account.render,
    "pricing": pricing.render,
    "about": about.render,
    "dashboard": dashboard.render,
    "settings": settings.render,
    "auth": auth_page.render,
    # Outils individuels
    "pv_calculator": pv_calculator.render,
}


def configure_page() -> None:
    """Configuration générale de la page Streamlit."""
    st.set_page_config(
        page_title=APP_NAME,
        page_icon="🛠️",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def init_session_state() -> None:
    """Initialise les variables de session par défaut."""
    if "page" not in st.session_state:
        st.session_state["page"] = "home"
    if "user" not in st.session_state:
        st.session_state["user"] = None


def render_sidebar() -> None:
    """Construit le menu latéral complet de l'application."""
    with st.sidebar:
        st.markdown(
            f"""
            <div style="text-align:center;padding:0.5rem 0 1rem 0;">
                <div style="font-size:2rem;">🛠️</div>
                <div style="font-weight:800;font-size:1.15rem;">{APP_NAME}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # --- Bloc utilisateur ---------------------------------------------------------
        if auth.is_authenticated():
            user = auth.current_user()
            st.success(f"Connecté : **{user['username']}** ({user['plan']})")
        else:
            st.info("Non connecté")
            col_a, col_b = st.columns(2)
            if col_a.button("Connexion", use_container_width=True):
                st.session_state["page"] = "auth"
                st.rerun()
            if col_b.button("Inscription", use_container_width=True):
                st.session_state["page"] = "auth"
                st.rerun()

        st.divider()

        # --- Accueil ---------------------------------------------------------
        _nav_button(TOP_MENU["icon"], TOP_MENU["label"], TOP_MENU["key"])

        st.caption("OUTILS PAR CATÉGORIE")
        for cat in CATEGORIES:
            _nav_button(cat["icon"], cat["label"], cat["key"])

        st.divider()
        st.caption("COMPTE")
        for item in ACCOUNT_MENU:
            _nav_button(item["icon"], item["label"], item["key"])

        if auth.is_authenticated():
            st.divider()
            if st.button("🚪 Déconnexion", use_container_width=True):
                auth.logout_user()
                st.session_state["page"] = "home"
                st.rerun()


def _nav_button(icon: str, label: str, page_key: str) -> None:
    """Affiche un bouton de navigation dans la sidebar, actif si sélectionné."""
    is_active = st.session_state["page"] == page_key
    if st.button(
        f"{icon}  {label}",
        key=f"nav_{page_key}",
        use_container_width=True,
        type="primary" if is_active else "secondary",
    ):
        st.session_state["page"] = page_key
        st.rerun()


def render_current_page() -> None:
    """Affiche la page correspondant à st.session_state['page']."""
    page_key = st.session_state.get("page", "home")
    render_fn = PAGE_REGISTRY.get(page_key, home.render)
    render_fn()


def main() -> None:
    configure_page()
    db.init_db()
    init_session_state()
    inject_css()
    render_sidebar()
    render_current_page()


if __name__ == "__main__":
    main()
