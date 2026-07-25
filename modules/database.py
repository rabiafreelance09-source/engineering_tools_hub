"""
modules/database.py
====================
Couche d'accès aux données (SQLite).

Toutes les interactions avec la base passent par ce module : aucune autre
partie du code n'ouvre de connexion SQLite directement. Cela permet de
changer de moteur de base de données plus tard (PostgreSQL par ex.) en ne
modifiant que ce fichier.

Tables créées automatiquement au premier lancement :
- users          : comptes utilisateurs
- projects       : projets/études sauvegardés par les utilisateurs
- subscriptions  : historique des abonnements
- history        : journal d'activité (actions effectuées par les utilisateurs)
"""

import sqlite3
import json
from contextlib import contextmanager
from datetime import datetime

from config import DATABASE_PATH, DEFAULT_PLAN


@contextmanager
def get_connection():
    """Fournit une connexion SQLite avec fermeture automatique (context manager)."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Crée les tables si elles n'existent pas encore. Appelé au démarrage de l'app."""
    with get_connection() as conn:
        cur = conn.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                plan TEXT NOT NULL DEFAULT 'Gratuit',
                dark_mode INTEGER NOT NULL DEFAULT 0,
                language TEXT NOT NULL DEFAULT 'Français',
                created_at TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                tool_id TEXT NOT NULL,
                project_name TEXT NOT NULL,
                data_json TEXT NOT NULL DEFAULT '{}',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS subscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                plan TEXT NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT,
                status TEXT NOT NULL DEFAULT 'active',
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                tool_id TEXT,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
            """
        )


# ---------------------------------------------------------------------------
# Utilisateurs
# ---------------------------------------------------------------------------
def create_user(username: str, email: str, password_hash: str, salt: str) -> int:
    """Insère un nouvel utilisateur et lui attribue le plan par défaut. Retourne son id."""
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO users (username, email, password_hash, salt, plan, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (username, email, password_hash, salt, DEFAULT_PLAN, now),
        )
        user_id = cur.lastrowid
        conn.execute(
            "INSERT INTO subscriptions (user_id, plan, start_date, status) VALUES (?, ?, ?, ?)",
            (user_id, DEFAULT_PLAN, now, "active"),
        )
        return user_id


def get_user_by_username(username: str):
    """Retourne la ligne utilisateur correspondant au nom d'utilisateur, ou None."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        return dict(row) if row else None


def get_user_by_email(email: str):
    """Retourne la ligne utilisateur correspondant à l'email, ou None."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        return dict(row) if row else None


def get_user_by_id(user_id: int):
    """Retourne la ligne utilisateur correspondant à l'id, ou None."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(row) if row else None


def update_user_plan(user_id: int, plan: str) -> None:
    """Met à jour le plan d'un utilisateur et journalise le changement."""
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        conn.execute("UPDATE users SET plan = ? WHERE id = ?", (plan, user_id))
        conn.execute(
            "INSERT INTO subscriptions (user_id, plan, start_date, status) VALUES (?, ?, ?, ?)",
            (user_id, plan, now, "active"),
        )


def update_user_settings(user_id: int, dark_mode: bool = None, language: str = None) -> None:
    """Met à jour les préférences (mode sombre / langue) d'un utilisateur."""
    with get_connection() as conn:
        if dark_mode is not None:
            conn.execute(
                "UPDATE users SET dark_mode = ? WHERE id = ?", (int(dark_mode), user_id)
            )
        if language is not None:
            conn.execute(
                "UPDATE users SET language = ? WHERE id = ?", (language, user_id)
            )


def update_user_password(user_id: int, password_hash: str, salt: str) -> None:
    """Met à jour le mot de passe (hash + sel) d'un utilisateur."""
    with get_connection() as conn:
        conn.execute(
            "UPDATE users SET password_hash = ?, salt = ? WHERE id = ?",
            (password_hash, salt, user_id),
        )


def count_users() -> int:
    """Retourne le nombre total d'utilisateurs inscrits."""
    with get_connection() as conn:
        row = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()
        return row["c"] if row else 0


# ---------------------------------------------------------------------------
# Projets
# ---------------------------------------------------------------------------
def create_project(user_id: int, tool_id: str, project_name: str, data: dict) -> int:
    """Sauvegarde un nouveau projet et retourne son id."""
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO projects (user_id, tool_id, project_name, data_json, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, tool_id, project_name, json.dumps(data), now, now),
        )
        return cur.lastrowid


def get_projects_by_user(user_id: int, limit: int = None) -> list:
    """Retourne les projets d'un utilisateur, triés du plus récent au plus ancien."""
    query = "SELECT * FROM projects WHERE user_id = ? ORDER BY updated_at DESC"
    if limit:
        query += f" LIMIT {int(limit)}"
    with get_connection() as conn:
        rows = conn.execute(query, (user_id,)).fetchall()
        return [dict(r) for r in rows]


def count_projects_by_user(user_id: int) -> int:
    """Retourne le nombre total de projets d'un utilisateur."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM projects WHERE user_id = ?", (user_id,)
        ).fetchone()
        return row["c"] if row else 0


# ---------------------------------------------------------------------------
# Historique
# ---------------------------------------------------------------------------
def log_action(user_id: int, action: str, tool_id: str = None) -> None:
    """Ajoute une entrée dans le journal d'activité de l'utilisateur."""
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO history (user_id, action, tool_id, timestamp) VALUES (?, ?, ?, ?)",
            (user_id, action, tool_id, now),
        )


def get_history_by_user(user_id: int, limit: int = 20) -> list:
    """Retourne les dernières actions d'un utilisateur."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM history WHERE user_id = ? ORDER BY timestamp DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# Abonnements
# ---------------------------------------------------------------------------
def get_active_subscription(user_id: int):
    """Retourne l'abonnement actif le plus récent d'un utilisateur, ou None."""
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT * FROM subscriptions
            WHERE user_id = ? AND status = 'active'
            ORDER BY start_date DESC LIMIT 1
            """,
            (user_id,),
        ).fetchone()
        return dict(row) if row else None
