"""
pages/account.py
=================
Page "Mon compte" : affiche le profil de l'utilisateur connecté et son plan.
"""

import streamlit as st
from modules import auth, database as db
from modules.ui_components import page_title, plan_badge
from config import PLANS


def render() -> None:
    page_title("👤", "Mon compte", "Informations de votre profil")

    if not auth.is_authenticated():
        st.info("Connectez-vous pour accéder à votre compte.")
        if st.button("Se connecter", type="primary"):
            st.session_state["page"] = "auth"
            st.rerun()
        return

    user = auth.current_user()

    col1, col2 = st.columns([1, 2])
    with col1:
        st.markdown(
            f"""
            <div style="width:110px;height:110px;border-radius:50%;
                        background:linear-gradient(135deg,#2563EB,#0EA5E9);
                        display:flex;align-items:center;justify-content:center;
                        color:white;font-size:2.2rem;font-weight:800;">
                {user['username'][0].upper()}
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(f"### {user['username']}")
        st.markdown(f"📧 {user['email']}")
        st.markdown(plan_badge(user["plan"]), unsafe_allow_html=True)

    st.divider()

    st.subheader("Détails de l'abonnement")
    subscription = db.get_active_subscription(user["id"])
    plan_info = PLANS.get(user["plan"], {})
    c1, c2, c3 = st.columns(3)
    c1.metric("Plan actuel", user["plan"])
    c2.metric("Tarif", plan_info.get("price_label", "—"))
    c3.metric(
        "Actif depuis",
        subscription["start_date"][:10] if subscription else "—",
    )

    st.markdown("**Fonctionnalités incluses :**")
    for feature in plan_info.get("features", []):
        st.markdown(f"- {feature}")

    st.divider()
    if st.button("🚪 Se déconnecter"):
        auth.logout_user()
        st.session_state["page"] = "home"
        st.rerun()
