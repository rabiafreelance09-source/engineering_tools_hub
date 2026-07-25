"""
pages/pv_calculator.py
=======================
Calculateur de dimensionnement photovoltaïque.

IMPORTANT : conformément au périmètre demandé, seule la STRUCTURE de
l'interface est implémentée ici (saisie des données, navigation par onglets,
génération d'exports). Le MOTEUR DE CALCUL (formules de dimensionnement des
batteries, panneaux, onduleur, régulateur...) sera développé dans une
prochaine itération, dans un module dédié `modules/pv_engine.py` qui
n'existe pas encore volontairement.

Toutes les données saisies sont centralisées dans
`st.session_state["pv_data"]`, ce qui permet :
- de les faire persister pendant la session,
- de les réutiliser telles quelles pour les exports PDF / Excel,
- de brancher facilement le futur moteur de calcul sur ce même dictionnaire.
"""

import streamlit as st

from modules import auth, database as db
from modules.ui_components import page_title
from modules.pdf_generator import generate_pv_report
from modules.excel_generator import generate_pv_excel

TOOL_ID = "pv_calculator"


def _init_state() -> None:
    """Initialise la structure de données du calculateur dans la session."""
    if "pv_data" not in st.session_state:
        st.session_state["pv_data"] = {
            "Informations générales": {},
            "Charges": {},
            "Batteries": {},
            "Panneaux": {},
            "Onduleur": {},
            "Régulateur": {},
        }
    if "pv_project_name" not in st.session_state:
        st.session_state["pv_project_name"] = "Nouveau projet PV"


def render() -> None:
    _init_state()

    page_title(
        "☀️",
        "Dimensionnement photovoltaïque",
        "Renseignez les informations de votre installation, section par section",
    )

    st.session_state["pv_project_name"] = st.text_input(
        "Nom du projet", value=st.session_state["pv_project_name"]
    )

    (
        tab_general,
        tab_charges,
        tab_batteries,
        tab_panels,
        tab_inverter,
        tab_regulator,
        tab_results,
        tab_export,
    ) = st.tabs(
        [
            "🧾 Informations générales",
            "🔌 Charges",
            "🔋 Batteries",
            "🟦 Panneaux",
            "🔁 Onduleur",
            "🎛️ Régulateur",
            "📊 Résultats",
            "📤 Rapport & Export",
        ]
    )

    with tab_general:
        _render_general_tab()
    with tab_charges:
        _render_charges_tab()
    with tab_batteries:
        _render_batteries_tab()
    with tab_panels:
        _render_panels_tab()
    with tab_inverter:
        _render_inverter_tab()
    with tab_regulator:
        _render_regulator_tab()
    with tab_results:
        _render_results_tab()
    with tab_export:
        _render_export_tab()


# ---------------------------------------------------------------------------
# Onglet : Informations générales
# ---------------------------------------------------------------------------
def _render_general_tab() -> None:
    st.caption("Contexte du projet et paramètres du site d'installation.")
    data = st.session_state["pv_data"]["Informations générales"]

    col1, col2 = st.columns(2)
    with col1:
        data["Client / Site"] = st.text_input("Client / Site", value=data.get("Client / Site", ""))
        data["Localisation"] = st.text_input("Localisation", value=data.get("Localisation", ""))
        data["Type d'installation"] = st.selectbox(
            "Type d'installation",
            ["Autonome (site isolé)", "Connectée au réseau (on-grid)", "Hybride"],
            index=0,
        )
    with col2:
        data["Ensoleillement moyen (kWh/m²/jour)"] = st.number_input(
            "Ensoleillement moyen (kWh/m²/jour)", min_value=0.0, step=0.1, value=data.get("Ensoleillement moyen (kWh/m²/jour)", 5.0)
        )
        data["Tension du système (V)"] = st.selectbox(
            "Tension du système (V)", [12, 24, 48], index=1
        )
        data["Autonomie souhaitée (jours)"] = st.number_input(
            "Autonomie souhaitée (jours)", min_value=0, step=1, value=int(data.get("Autonomie souhaitée (jours)", 2))
        )


# ---------------------------------------------------------------------------
# Onglet : Charges
# ---------------------------------------------------------------------------
def _render_charges_tab() -> None:
    st.caption("Listez les équipements à alimenter. Le calcul de la consommation totale sera automatisé prochainement.")

    if "pv_charges_list" not in st.session_state:
        st.session_state["pv_charges_list"] = []

    with st.form("add_charge_form", clear_on_submit=True):
        c1, c2, c3, c4 = st.columns(4)
        name = c1.text_input("Équipement")
        power = c2.number_input("Puissance (W)", min_value=0.0, step=1.0)
        quantity = c3.number_input("Quantité", min_value=1, step=1, value=1)
        hours = c4.number_input("Heures d'usage / jour", min_value=0.0, step=0.5)
        add = st.form_submit_button("➕ Ajouter la charge")

    if add and name:
        st.session_state["pv_charges_list"].append(
            {"Équipement": name, "Puissance (W)": power, "Quantité": quantity, "Heures/jour": hours}
        )

    charges = st.session_state["pv_charges_list"]
    if charges:
        st.dataframe(charges, use_container_width=True, hide_index=True)
        if st.button("🗑️ Vider la liste des charges"):
            st.session_state["pv_charges_list"] = []
            st.rerun()
    else:
        st.info("Aucune charge ajoutée pour le moment.")

    st.session_state["pv_data"]["Charges"] = {
        f"Charge {i + 1}": f"{c['Équipement']} — {c['Puissance (W)']} W x {c['Quantité']} ({c['Heures/jour']} h/j)"
        for i, c in enumerate(charges)
    }


# ---------------------------------------------------------------------------
# Onglet : Batteries
# ---------------------------------------------------------------------------
def _render_batteries_tab() -> None:
    st.caption("Paramètres du parc de batteries. Le calcul de capacité sera ajouté avec le moteur de dimensionnement.")
    data = st.session_state["pv_data"]["Batteries"]

    col1, col2 = st.columns(2)
    with col1:
        data["Technologie"] = st.selectbox(
            "Technologie", ["Plomb-acide (AGM/Gel)", "Lithium (LiFePO4)", "Autre"]
        )
        data["Tension unitaire (V)"] = st.number_input(
            "Tension unitaire (V)", min_value=0.0, step=1.0, value=data.get("Tension unitaire (V)", 12.0)
        )
    with col2:
        data["Capacité unitaire (Ah)"] = st.number_input(
            "Capacité unitaire (Ah)", min_value=0.0, step=1.0, value=data.get("Capacité unitaire (Ah)", 100.0)
        )
        data["Profondeur de décharge max (%)"] = st.slider(
            "Profondeur de décharge max (%)", min_value=10, max_value=100, value=int(data.get("Profondeur de décharge max (%)", 50))
        )

    st.info("📌 Le nombre de batteries nécessaires sera calculé automatiquement dans une prochaine version.")


# ---------------------------------------------------------------------------
# Onglet : Panneaux
# ---------------------------------------------------------------------------
def _render_panels_tab() -> None:
    st.caption("Caractéristiques des panneaux solaires envisagés.")
    data = st.session_state["pv_data"]["Panneaux"]

    col1, col2 = st.columns(2)
    with col1:
        data["Puissance unitaire (Wc)"] = st.number_input(
            "Puissance unitaire (Wc)", min_value=0.0, step=5.0, value=data.get("Puissance unitaire (Wc)", 400.0)
        )
        data["Technologie"] = st.selectbox("Technologie", ["Monocristallin", "Polycristallin", "Bifacial"])
    with col2:
        data["Tension Vmp (V)"] = st.number_input(
            "Tension Vmp (V)", min_value=0.0, step=0.5, value=data.get("Tension Vmp (V)", 32.0)
        )
        data["Pertes système estimées (%)"] = st.slider(
            "Pertes système estimées (%)", min_value=0, max_value=40, value=int(data.get("Pertes système estimées (%)", 15))
        )

    st.info("📌 Le nombre de panneaux et la configuration série/parallèle seront calculés automatiquement.")


# ---------------------------------------------------------------------------
# Onglet : Onduleur
# ---------------------------------------------------------------------------
def _render_inverter_tab() -> None:
    st.caption("Paramètres de l'onduleur.")
    data = st.session_state["pv_data"]["Onduleur"]

    col1, col2 = st.columns(2)
    with col1:
        data["Type"] = st.selectbox("Type", ["Onduleur/chargeur hybride", "Onduleur string (on-grid)", "Micro-onduleur"])
        data["Tension d'entrée DC (V)"] = st.selectbox("Tension d'entrée DC (V)", [12, 24, 48])
    with col2:
        data["Puissance nominale (VA)"] = st.number_input(
            "Puissance nominale (VA)", min_value=0.0, step=100.0, value=data.get("Puissance nominale (VA)", 3000.0)
        )
        data["Facteur de crête accepté"] = st.number_input(
            "Facteur de crête accepté", min_value=1.0, step=0.1, value=data.get("Facteur de crête accepté", 1.5)
        )

    st.info("📌 Le dimensionnement recommandé de l'onduleur sera calculé automatiquement.")


# ---------------------------------------------------------------------------
# Onglet : Régulateur
# ---------------------------------------------------------------------------
def _render_regulator_tab() -> None:
    st.caption("Paramètres du régulateur de charge.")
    data = st.session_state["pv_data"]["Régulateur"]

    col1, col2 = st.columns(2)
    with col1:
        data["Type"] = st.selectbox("Type", ["MPPT", "PWM"])
    with col2:
        data["Courant max accepté (A)"] = st.number_input(
            "Courant max accepté (A)", min_value=0.0, step=1.0, value=data.get("Courant max accepté (A)", 60.0)
        )

    st.info("📌 Le courant de régulation requis sera calculé automatiquement à partir des panneaux et batteries.")


# ---------------------------------------------------------------------------
# Onglet : Résultats
# ---------------------------------------------------------------------------
def _render_results_tab() -> None:
    st.caption("Synthèse du dimensionnement.")
    st.warning(
        "⚙️ Le moteur de calcul n'est pas encore implémenté. Cette section "
        "affichera automatiquement : la consommation journalière totale, "
        "le nombre de batteries, le nombre de panneaux, la puissance "
        "d'onduleur recommandée et le courant de régulateur requis, dès que "
        "les formules de dimensionnement seront ajoutées."
    )
    with st.expander("Aperçu des données actuellement saisies"):
        st.json(st.session_state["pv_data"])


# ---------------------------------------------------------------------------
# Onglet : Rapport PDF & Export Excel
# ---------------------------------------------------------------------------
def _render_export_tab() -> None:
    st.caption("Générez un rapport PDF ou exportez vos données au format Excel.")

    project_name = st.session_state["pv_project_name"]
    sections = st.session_state["pv_data"]

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📄 Générer le rapport PDF", use_container_width=True):
            buffer = generate_pv_report(project_name, sections)
            st.session_state["pv_pdf_buffer"] = buffer.getvalue()
            st.success("Rapport PDF généré.")

        if st.session_state.get("pv_pdf_buffer"):
            st.download_button(
                "⬇️ Télécharger le PDF",
                data=st.session_state["pv_pdf_buffer"],
                file_name=f"{project_name.replace(' ', '_')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

    with col2:
        if st.button("📊 Générer l'export Excel", use_container_width=True):
            buffer = generate_pv_excel(project_name, sections)
            st.session_state["pv_excel_buffer"] = buffer.getvalue()
            st.success("Export Excel généré.")

        if st.session_state.get("pv_excel_buffer"):
            st.download_button(
                "⬇️ Télécharger l'Excel",
                data=st.session_state["pv_excel_buffer"],
                file_name=f"{project_name.replace(' ', '_')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

    with col3:
        if st.button("💾 Sauvegarder le projet", use_container_width=True):
            if not auth.is_authenticated():
                st.error("Connectez-vous pour sauvegarder un projet.")
            else:
                user = auth.current_user()
                db.create_project(user["id"], TOOL_ID, project_name, sections)
                db.log_action(user["id"], "Sauvegarde de projet", tool_id=TOOL_ID)
                st.success("Projet sauvegardé dans votre tableau de bord.")
