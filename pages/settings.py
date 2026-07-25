"""
pages/settings.py
==================
Page "Paramètres" : préférences d'affichage (mode sombre, langue) et
gestion du profil / mot de passe.
"""

import streamlit as st
from modules import auth, database as db
from modules.ui_components import page_title


def render() -> None:
    page_title("⚙️", "Paramètres", "Personnalisez votre expérience")

    if not auth.is_authenticated():
        st.info("Connectez-vous pour accéder à vos paramètres.")
        if st.button("Se connecter", type="primary"):
            st.session_state["page"] = "auth"
            st.rerun()
        return

    user = auth.current_user()

    tab_display, tab_profile, tab_security = st.tabs(
        ["🎨 Affichage", "👤 Profil", "🔑 Mot de passe"]
    )

    # --- Affichage ---------------------------------------------------------
    with tab_display:
        dark_mode = st.toggle("Mode sombre", value=user.get("dark_mode", False))
        language = st.selectbox(
            "Langue de l'interface",
            ["Français", "English", "العربية"],
            index=["Français", "English", "العربية"].index(user.get("language", "Français")),
        )
        if st.button("Enregistrer les préférences", type="primary"):
            db.update_user_settings(user["id"], dark_mode=dark_mode, language=language)
            auth.refresh_session_user()
            st.success("Préférences enregistrées.")
            st.rerun()

        if dark_mode:
            st.caption("ℹ️ Le mode sombre complet sera pris en charge nativement dans une prochaine version de Streamlit ; la préférence est déjà sauvegardée.")

    # --- Profil ---------------------------------------------------------
    with tab_profile:
        st.text_input("Nom d'utilisateur", value=user["username"], disabled=True)
        st.text_input("Email", value=user["email"], disabled=True)
        st.caption("La modification du nom d'utilisateur et de l'email sera disponible prochainement.")

    # --- Sécurité ---------------------------------------------------------
    with tab_security:
        with st.form("password_form"):
            current_password = st.text_input("Mot de passe actuel", type="password")
            new_password = st.text_input("Nouveau mot de passe", type="password")
            confirm_password = st.text_input("Confirmer le nouveau mot de passe", type="password")
            submitted = st.form_submit_button("Mettre à jour le mot de passe", type="primary")

        if submitted:
            success, message = auth.login_user(user["username"], current_password)
            if not success:
                st.error("Mot de passe actuel incorrect.")
            elif new_password != confirm_password:
                st.error("Les nouveaux mots de passe ne correspondent pas.")
            else:
                ok, msg = auth.is_valid_password(new_password)
                if not ok:
                    st.error(msg)
                else:
                    salt = auth._generate_salt()
                    password_hash = auth._hash_password(new_password, salt)
                    db.update_user_password(user["id"], password_hash, salt)
                    st.success("Mot de passe mis à jour avec succès.")
