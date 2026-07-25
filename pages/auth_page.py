"""
pages/auth_page.py
===================
Page de connexion et d'inscription.
"""

import streamlit as st
from modules import auth
from modules.ui_components import page_title


def render() -> None:
    page_title("🔐", "Connexion à votre compte", "Accédez à vos projets et à vos outils")

    tab_login, tab_register = st.tabs(["Connexion", "Inscription"])

    # --- Connexion ---------------------------------------------------------
    with tab_login:
        with st.form("login_form"):
            identifier = st.text_input("Nom d'utilisateur ou email")
            password = st.text_input("Mot de passe", type="password")
            submitted = st.form_submit_button("Se connecter", type="primary", use_container_width=True)

        if submitted:
            success, message = auth.login_user(identifier, password)
            if success:
                st.success(message)
                st.session_state["page"] = "dashboard"
                st.rerun()
            else:
                st.error(message)

    # --- Inscription ---------------------------------------------------------
    with tab_register:
        with st.form("register_form"):
            username = st.text_input("Nom d'utilisateur")
            email = st.text_input("Email")
            password = st.text_input("Mot de passe", type="password", help="8 caractères minimum, avec au moins une lettre et un chiffre.")
            confirm_password = st.text_input("Confirmer le mot de passe", type="password")
            submitted = st.form_submit_button("Créer mon compte", type="primary", use_container_width=True)

        if submitted:
            success, message = auth.register_user(username, email, password, confirm_password)
            if success:
                st.success(message)
            else:
                st.error(message)
