# Engineering Tools Hub

Plateforme SaaS modulaire regroupant progressivement des calculateurs
professionnels pour l'ingénierie : énergie, construction, eau, industrie,
data analytics, finance et agriculture.

## Statut actuel

Un seul outil est pleinement disponible pour le moment :

- **Dimensionnement photovoltaïque** (catégorie Énergie) — structure
  d'interface complète (informations générales, charges, batteries,
  panneaux, onduleur, régulateur, résultats, export PDF/Excel). Le
  **moteur de calcul** sera ajouté dans une prochaine itération, dans
  `modules/pv_engine.py`.

Toutes les autres catégories et tous les autres outils affichent
« Bientôt disponible » et s'activeront automatiquement dès qu'ils seront
déclarés dans `config.py` (aucune autre modification de code requise).

## Installation

```bash
pip install -r requirements.txt
streamlit run app.py
```

La base de données SQLite (`database/app.db`) est créée automatiquement
au premier lancement.

## Architecture

```
engineering_tools_hub/
├── app.py                  # Point d'entrée : routing, sidebar, session
├── config.py                # Source de vérité : catégories, outils, plans
├── modules/
│   ├── database.py          # Accès SQLite (users, projects, subscriptions, history)
│   ├── auth.py               # Inscription / connexion / session
│   ├── ui_components.py      # Composants d'interface réutilisables
│   ├── pdf_generator.py      # Génération de rapports PDF (ReportLab)
│   └── excel_generator.py    # Génération d'exports Excel (OpenPyXL)
├── pages/
│   ├── home.py, energie.py, construction.py, eau.py, industrie.py,
│   │   data_analytics.py, finance.py, agriculture.py   # Catégories
│   ├── account.py, pricing.py, about.py, dashboard.py,
│   │   settings.py, auth_page.py                        # Pages système
│   └── pv_calculator.py                                  # Outil PV
├── assets/style.css         # Feuille de style globale
├── database/                # Fichier SQLite généré automatiquement
├── reports/                 # Dossier de sortie pour les PDF (usage futur serveur)
└── exports/                 # Dossier de sortie pour les Excel (usage futur serveur)
```

## Ajouter un nouvel outil

1. Ajouter une entrée dans `config.TOOLS["<categorie>"]` avec
   `status: "disponible"` et `page: "<clé>"`.
2. Créer `pages/<clé>.py` avec une fonction `render()`.
3. Enregistrer la page dans `PAGE_REGISTRY` de `app.py`.

La carte s'affichera automatiquement dans la bonne catégorie, avec
verrouillage automatique selon le plan d'abonnement requis.

## Comptes et plans

Trois plans sont définis dans `config.PLANS` : **Gratuit**, **Standard**,
**Premium**. Chaque outil déclare un plan minimum requis ; les outils dont
le plan dépasse celui de l'utilisateur connecté sont affichés verrouillés
(🔒) sur leur carte.
