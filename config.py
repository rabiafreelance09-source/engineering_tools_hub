"""
config.py
==========
Configuration centrale de la plateforme Engineering Tools Hub.

Ce fichier est la SOURCE UNIQUE DE VÉRITÉ pour :
- l'identité de l'application,
- la liste des catégories affichées dans le menu latéral,
- le catalogue des outils par catégorie (disponibles ou à venir),
- les plans d'abonnement et leurs niveaux d'accès.

Pour ajouter un nouvel outil : il suffit d'ajouter une entrée dans TOOLS.
Pour ajouter une nouvelle catégorie : il suffit d'ajouter une entrée dans CATEGORIES
et une clé correspondante dans TOOLS.
Aucune autre partie du code n'a besoin d'être modifiée pour ça : l'app est conçue
pour être évolutive.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Identité de l'application
# ---------------------------------------------------------------------------
APP_NAME = "Engineering Tools Hub"
APP_TAGLINE = "La suite d'outils professionnels pour les ingénieurs et techniciens"
APP_DESCRIPTION = (
    "Engineering Tools Hub regroupe progressivement des calculateurs "
    "professionnels dédiés à l'énergie, la construction, l'eau, l'industrie, "
    "la data, la finance et l'agriculture. Un seul endroit pour dimensionner, "
    "calculer et exporter vos études techniques."
)
APP_VERSION = "0.1.0 (MVP)"

# ---------------------------------------------------------------------------
# Chemins du projet
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "app.db"
ASSETS_DIR = BASE_DIR / "assets"
REPORTS_DIR = BASE_DIR / "reports"
EXPORTS_DIR = BASE_DIR / "exports"
STYLE_CSS_PATH = ASSETS_DIR / "style.css"

# S'assurer que les dossiers de sortie existent dès l'import du module.
for _dir in (DATABASE_DIR, ASSETS_DIR, REPORTS_DIR, EXPORTS_DIR):
    _dir.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Plans d'abonnement
# ---------------------------------------------------------------------------
# "level" définit la hiérarchie d'accès : un plan de niveau N donne accès
# à tous les outils demandant un niveau <= N.
PLANS = {
    "Gratuit": {
        "level": 0,
        "price_label": "0 $ / mois",
        "color": "#64748B",
        "features": [
            "Accès aux outils gratuits",
            "1 projet sauvegardé",
            "Export PDF basique",
        ],
    },
    "Standard": {
        "level": 1,
        "price_label": "15 $ / mois",
        "color": "#2563EB",
        "features": [
            "Accès aux outils Standard",
            "Projets illimités",
            "Export PDF et Excel",
            "Historique complet",
        ],
    },
    "Premium": {
        "level": 2,
        "price_label": "39 $ / mois",
        "color": "#7C3AED",
        "features": [
            "Accès à tous les outils, y compris Premium",
            "Support prioritaire",
            "Rapports personnalisés",
            "Accès anticipé aux nouveaux outils",
        ],
    },
}

DEFAULT_PLAN = "Gratuit"


def plan_level(plan_name: str) -> int:
    """Retourne le niveau numérique d'un plan (0 = Gratuit, 2 = Premium)."""
    return PLANS.get(plan_name, PLANS[DEFAULT_PLAN])["level"]


# ---------------------------------------------------------------------------
# Catégories du menu latéral (ordre d'affichage respecté)
# ---------------------------------------------------------------------------
CATEGORIES = [
    {"key": "energie", "label": "Énergie", "icon": "⚡"},
    {"key": "construction", "label": "Construction", "icon": "🏗️"},
    {"key": "eau", "label": "Eau", "icon": "🚰"},
    {"key": "industrie", "label": "Industrie", "icon": "🏭"},
    {"key": "data_analytics", "label": "Data Analytics", "icon": "📊"},
    {"key": "finance", "label": "Finance", "icon": "💰"},
    {"key": "agriculture", "label": "Agriculture", "icon": "🌾"},
]

# Pages "système" (hors catégories d'outils), affichées séparément dans le menu.
TOP_MENU = {"key": "home", "label": "Accueil", "icon": "🏠"}

ACCOUNT_MENU = [
    {"key": "dashboard", "label": "Tableau de bord", "icon": "📋"},
    {"key": "account", "label": "Mon compte", "icon": "👤"},
    {"key": "pricing", "label": "Tarifs", "icon": "💳"},
    {"key": "settings", "label": "Paramètres", "icon": "⚙️"},
    {"key": "about", "label": "À propos", "icon": "ℹ️"},
]

# ---------------------------------------------------------------------------
# Catalogue des outils par catégorie
# ---------------------------------------------------------------------------
# status : "disponible" | "bientot"
# plan   : plan minimum requis pour utiliser l'outil ("Gratuit", "Standard", "Premium")
# page   : clé de routage interne (None si l'outil n'est pas encore implémenté)
TOOLS = {
    "energie": [
        {
            "id": "pv_calculator",
            "name": "Dimensionnement photovoltaïque",
            "description": "Dimensionnez une installation solaire : charges, batteries, panneaux, onduleur, régulateur.",
            "icon": "☀️",
            "status": "disponible",
            "plan": "Gratuit",
            "page": "pv_calculator",
        },
        {
            "id": "battery_sizing",
            "name": "Dimensionnement batteries",
            "description": "Calculez la capacité de stockage nécessaire pour votre système.",
            "icon": "🔋",
            "status": "bientot",
            "plan": "Standard",
            "page": None,
        },
        {
            "id": "energy_audit",
            "name": "Audit énergétique",
            "description": "Analysez la consommation énergétique d'un bâtiment ou d'un site.",
            "icon": "📈",
            "status": "bientot",
            "plan": "Standard",
            "page": None,
        },
        {
            "id": "cable_calc",
            "name": "Calcul de câbles",
            "description": "Déterminez la section de câble adaptée selon la charge et la distance.",
            "icon": "🔌",
            "status": "bientot",
            "plan": "Gratuit",
            "page": None,
        },
        {
            "id": "protection_calc",
            "name": "Protections électriques",
            "description": "Dimensionnez disjoncteurs, fusibles et parafoudres.",
            "icon": "🛡️",
            "status": "bientot",
            "plan": "Standard",
            "page": None,
        },
        {
            "id": "genset_sizing",
            "name": "Groupes électrogènes",
            "description": "Calculez la puissance nécessaire pour un groupe électrogène.",
            "icon": "⚙️",
            "status": "bientot",
            "plan": "Premium",
            "page": None,
        },
        {
            "id": "solar_pumping",
            "name": "Pompage solaire",
            "description": "Dimensionnez un système de pompage alimenté par énergie solaire.",
            "icon": "💧",
            "status": "bientot",
            "plan": "Standard",
            "page": None,
        },
        {
            "id": "microgrid",
            "name": "Microgrids",
            "description": "Conception et dimensionnement de micro-réseaux hybrides.",
            "icon": "🌐",
            "status": "bientot",
            "plan": "Premium",
            "page": None,
        },
    ],
    "construction": [],
    "eau": [],
    "industrie": [],
    "data_analytics": [],
    "finance": [],
    "agriculture": [],
}


def get_tools(category_key: str) -> list:
    """Retourne la liste des outils d'une catégorie (liste vide si aucune)."""
    return TOOLS.get(category_key, [])


def count_available_tools() -> int:
    """Compte le nombre total d'outils marqués 'disponible' toutes catégories confondues."""
    return sum(
        1
        for tools in TOOLS.values()
        for tool in tools
        if tool["status"] == "disponible"
    )


def count_total_tools() -> int:
    """Compte le nombre total d'outils déclarés (disponibles + à venir)."""
    return sum(len(tools) for tools in TOOLS.values())


# ---------------------------------------------------------------------------
# Nouveautés affichées sur la page d'accueil
# ---------------------------------------------------------------------------
LATEST_UPDATES = [
    {"date": "2026-07", "text": "Lancement du calculateur de dimensionnement photovoltaïque."},
    {"date": "2026-07", "text": "Mise en ligne de la plateforme Engineering Tools Hub (bêta)."},
]
