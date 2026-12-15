"""Configuration applicative lue depuis les variables d'environnement.

Les valeurs sensibles ne sont jamais écrites dans le code : elles proviennent
du fichier `.env` (voir `.env.example`) ou de l'environnement de l'hébergeur.
"""

import os

from dotenv import load_dotenv

load_dotenv()


def _get(key: str, default: str) -> str:
    value = os.getenv(key)
    return value.strip() if value and value.strip() else default


# Nom affiché du site / de la marque.
SITE_NAME = _get("SITE_NAME", "AsYouWant")

# Numéro WhatsApp au format international, sans « + » ni espaces.
# Exemple pour le Cameroun : 2376XX XXX XXX -> 2376XXXXXXXX
WHATSAPP_NUMBER = _get("WHATSAPP_NUMBER", "237600000000")

# Informations de contact affichées sur le site.
CONTACT_PHONE_DISPLAY = _get("CONTACT_PHONE_DISPLAY", "+237 6 00 00 00 00")
CONTACT_EMAIL = _get("CONTACT_EMAIL", "contact@asyouwant.cm")
ATELIER_ADDRESS = _get("ATELIER_ADDRESS", "Douala, Cameroun")
OPENING_HOURS = _get("OPENING_HOURS", "Lundi – Samedi : 08h30 – 18h30")

# Devise par défaut des prix affichés.
DEFAULT_CURRENCY = _get("DEFAULT_CURRENCY", "XAF")

# Base de données (lecture directe pour la vérification de santé).
DATABASE_URL = os.getenv("DATABASE_URL", "")

# ------------------------------------------------------------------
# Espace d'administration (/admin) — v4
# ------------------------------------------------------------------
# Mot de passe d'accès à l'admin. À remplacer ABSOLUMENT en production
# via .env (voir .env.example). Valeur de démonstration documentée
# (valeur obligatoire en .env, aucun fallback)
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")
if not ADMIN_PASSWORD:
    raise RuntimeError(
        "ADMIN_PASSWORD doit être défini dans .env (voir .env.example)"
    )

# Clé secrète HMAC qui signe les cookies de session admin. En production,
# définir SECRET_KEY dans .env avec une valeur aléatoire longue, par ex.
# générée par : python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY or len(SECRET_KEY) < 32:
    raise RuntimeError(
        "SECRET_KEY doit être défini dans .env (min 32 caractères). "
        "Générer : python -c 'import secrets; print(secrets.token_urlsafe(48))'"
    )

# Durée de vie de la session admin (secondes) : 8 heures.
ADMIN_SESSION_TTL = int(_get("ADMIN_SESSION_TTL", "28800"))
