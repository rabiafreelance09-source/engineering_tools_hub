"""
pages/pricing.py
=================
Page "Tarifs" : présente les trois plans d'abonnement (Gratuit, Standard, Premium)
et permet de changer de plan (simulation, sans intégration de paiement réelle).
"""

import streamlit as st
from modules import auth, database as db
from modules.ui_components import page_title
from config import PLANS


def render() -> None:
    page_title("💳", "Tarifs", "Choisissez le plan adapté à vos besoins")

    current_plan = auth.current_user()["plan"] if auth.is_authenticated() else None

    cols = st.columns(3)
    for col, (plan_name, plan_info) in zip(cols, PLANS.items()):
        with col:
            is_current = plan_name == current_plan
            border_color = plan_info["color"] if is_current else "#E2E8F0"
            st.markdown(
                f"""
                <div class="eth-plan-card" style="border-color:{border_color};
                            {'box-shadow:0 0 0 2px ' + border_color + ';' if is_current else ''}">
                    <div class="eth-plan-name" style="color:{plan_info['color']};">{plan_name}</div>
                    <div class="eth-plan-price">{plan_info['price_label']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            for feature in plan_info["features"]:
                st.markdown(f"✔️ {feature}")

            st.write("")
            if is_current:
                st.button("Plan actuel", key=f"plan_{plan_name}", disabled=True, use_container_width=True)
            elif auth.is_authenticated():
                if st.button(f"Choisir {plan_name}", key=f"plan_{plan_name}", use_container_width=True):
                    user = auth.current_user()
                    db.update_user_plan(user["id"], plan_name)
                    db.log_action(user["id"], "Changement de plan", tool_id=plan_name)
                    auth.refresh_session_user()
                    st.success(f"Vous êtes maintenant sur le plan {plan_name}.")
                    st.rerun()
            else:
                if st.button("Se connecter pour souscrire", key=f"plan_{plan_name}", use_container_width=True):
                    st.session_state["page"] = "auth"
                    st.rerun()
