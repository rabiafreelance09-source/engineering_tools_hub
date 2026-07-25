"""
modules/auth.py
================
Logique d'authentification et de gestion de session utilisateur.

Le mot de passe n'est jamais stocké en clair : on stocke un sel aléatoire
(salt) et le hash SHA-256 de (mot_de_passe + sel). Pour un déploiement en
production, on recommandera de migrer vers bcrypt / argon2 (voir note en
bas de fichier), mais cette implémentation est saine pour un MVP.
"""

import hashlib
import os
import re
import streamlit as st

from modules import database as db
from config import plan_level


# ---------------------------------------------------------------------------
# Hachage du mot de passe
# ---------------------------------------------------------------------------
def _hash_password(password: str, salt: str) -> str:
    """Retourne le hash SHA-256 de (mot de passe + sel)."""
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def _generate_salt() -> str:
    """Génère un sel aléatoire cryptographiquement sûr."""
    return os.urandom(16).hex()


# ---------------------------------------------------------------------------
# Validation des champs
# ---------------------------------------------------------------------------
def is_valid_email(email: str) -> bool:
    """Vérifie qu'une adresse email a un format valide."""
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email) is not None


def is_valid_password(password: str) -> tuple:
    """Vérifie la robustesse minimale d'un mot de passe. Retourne (ok, message)."""
    if len(password) < 8:
        return False, "Le mot de passe doit contenir au moins 8 caractères."
    if not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
        return False, "Le mot de passe doit contenir au moins une lettre et un chiffre."
    return True, ""


# ---------------------------------------------------------------------------
# Inscription / Connexion
# ---------------------------------------------------------------------------
def register_user(username: str, email: str, password: str, confirm_password: str) -> tuple:
    """
    Tente de créer un nouveau compte utilisateur.
    Retourne (succès: bool, message: str).
    """
    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return False, "Merci de remplir tous les champs."
    if not is_valid_email(email):
        return False, "Adresse email invalide."
    if password != confirm_password:
        return False, "Les mots de passe ne correspondent pas."
    ok, msg = is_valid_password(password)
    if not ok:
        return False, msg
    if db.get_user_by_username(username):
        return False, "Ce nom d'utilisateur est déjà pris."
    if db.get_user_by_email(email):
        return False, "Cet email est déjà associé à un compte."

    salt = _generate_salt()
    password_hash = _hash_password(password, salt)
    db.create_user(username, email, password_hash, salt)
    return True, "Compte créé avec succès. Vous pouvez maintenant vous connecter."


def login_user(username_or_email: str, password: str) -> tuple:
    """
    Tente d'authentifier un utilisateur par nom d'utilisateur ou email.
    Retourne (succès: bool, message: str).
    En cas de succès, la session Streamlit est initialisée.
    """
    identifier = username_or_email.strip()
    user = db.get_user_by_username(identifier) or db.get_user_by_email(identifier.lower())

    if not user:
        return False, "Utilisateur introuvable."

    expected_hash = _hash_password(password, user["salt"])
    if expected_hash != user["password_hash"]:
        return False, "Mot de passe incorrect."

    _set_session(user)
    db.log_action(user["id"], "Connexion")
    return True, f"Bienvenue, {user['username']} !"


def logout_user() -> None:
    """Déconnecte l'utilisateur courant en vidant la session."""
    if is_authenticated():
        db.log_action(st.session_state["user"]["id"], "Déconnexion")
    st.session_state["user"] = None


def _set_session(user: dict) -> None:
    """Stocke les informations utilisateur dans la session Streamlit."""
    st.session_state["user"] = {
        "id": user["id"],
        "username": user["username"],
        "email": user["email"],
        "plan": user["plan"],
        "dark_mode": bool(user["dark_mode"]),
        "language": user["language"],
    }


def refresh_session_user() -> None:
    """Recharge les données utilisateur depuis la base (après modification du profil/plan)."""
    if not is_authenticated():
        return
    user = db.get_user_by_id(st.session_state["user"]["id"])
    if user:
        _set_session(user)


# ---------------------------------------------------------------------------
# Helpers de session / autorisations
# ---------------------------------------------------------------------------
def is_authenticated() -> bool:
    """Indique si un utilisateur est actuellement connecté."""
    return st.session_state.get("user") is not None


def current_user() -> dict:
    """Retourne le dictionnaire de l'utilisateur courant (ou None si non connecté)."""
    return st.session_state.get("user")


def has_access(required_plan: str) -> bool:
    """
    Vérifie si l'utilisateur connecté a un plan suffisant pour accéder à un outil.
    Un visiteur non connecté n'a accès qu'aux outils de plan 'Gratuit'.
    """
    user_plan = current_user()["plan"] if is_authenticated() else "Gratuit"
    return plan_level(user_plan) >= plan_level(required_plan)


# ---------------------------------------------------------------------------
# Note pour une évolution future (production)
# ---------------------------------------------------------------------------
# Pour un déploiement en production réel, remplacer le hachage SHA-256 + sel
# manuel par une bibliothèque dédiée telle que `bcrypt` ou `argon2-cffi`,
# qui gèrent nativement le salage et le coût de calcul adaptatif contre le
# brute-force. L'interface publique de ce module (register_user, login_user)
# resterait inchangée, seul `_hash_password` serait à adapter.
