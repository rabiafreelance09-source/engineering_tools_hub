"""
pages/dashboard.py
===================
Tableau de bord de l'utilisateur : nombre de projets, derniers projets,
historique d'activité, informations d'abonnement.
"""

import streamlit as st
from modules import auth, database as db
from modules.ui_components import page_title, stat_card, empty_state


def render() -> None:
    page_title("📋", "Tableau de bord", "Vue d'ensemble de votre activité")

    if not auth.is_authenticated():
        st.info("Connectez-vous pour accéder à votre tableau de bord.")
        if st.button("Se connecter", type="primary"):
            st.session_state["page"] = "auth"
            st.rerun()
        return

    user = auth.current_user()
    projects = db.get_projects_by_user(user["id"])
    history = db.get_history_by_user(user["id"], limit=10)
    subscription = db.get_active_subscription(user["id"])

    c1, c2, c3 = st.columns(3)
    with c1:
        stat_card("Projets sauvegardés", str(len(projects)), "📁")
    with c2:
        stat_card("Plan actuel", user["plan"], "💳")
    with c3:
        stat_card(
            "Membre depuis",
            subscription["start_date"][:10] if subscription else "—",
            "📅",
        )

    st.divider()

    st.subheader("📁 Derniers projets")
    if not projects:
        empty_state("📭", "Aucun projet pour le moment", "Ouvrez un outil pour créer votre premier projet.")
    else:
        for p in projects[:5]:
            with st.container(border=True):
                cc1, cc2 = st.columns([3, 1])
                cc1.markdown(f"**{p['project_name']}**  \n`{p['tool_id']}`")
                cc2.markdown(f"Mis à jour : {p['updated_at'][:10]}")

    st.divider()

    st.subheader("🕓 Historique récent")
    if not history:
        empty_state("🗒️", "Aucune activité enregistrée", "Votre historique d'actions apparaîtra ici.")
    else:
        for h in history:
            st.markdown(
                f"- `{h['timestamp'][:19].replace('T', ' ')}` — {h['action']}"
                + (f" ({h['tool_id']})" if h["tool_id"] else "")
            )
