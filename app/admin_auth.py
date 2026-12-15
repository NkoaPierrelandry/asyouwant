"""Authentification de l'espace d'administration (/admin) — v4.

Mécanisme volontairement simple et sans dépendance externe :
- un cookie HttpOnly signé en HMAC-SHA256 (SECRET_KEY) porte l'expiration
  et un jeton CSRF ;
- chaque formulaire POST de l'admin embarque ce jeton, comparé à celui du
  cookie (protection CSRF) ;
- le mot de passe est comparé avec ``secrets.compare_digest`` (anti timing).

Ce module est testé unitairement dans tests/test_admin.py.
"""

import hashlib
import hmac
import secrets
import time

from app import config

SESSION_COOKIE_NAME = "awy_admin_session"

# Champs séparés par « | » : version | expiration | jeton csrf | signature
SESSION_VERSION = "v1"


def _sign(payload: str, secret: str) -> str:
    """Signature HMAC-SHA256 hexadécimale du payload."""
    return hmac.new(
        secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256
    ).hexdigest()


def is_password_valid(password: str) -> bool:
    """Vérifie le mot de passe administrateur sans fuite de timing."""
    return hmac.compare_digest(
        (password or "").encode("utf-8"), config.ADMIN_PASSWORD.encode("utf-8")
    )


def create_session(secret: str, ttl_seconds: int | None = None) -> tuple[str, str]:
    """Crée une session : (valeur du cookie, jeton CSRF associé)."""
    ttl = ttl_seconds if ttl_seconds is not None else config.ADMIN_SESSION_TTL
    expires = str(int(time.time()) + max(ttl, 60))
    csrf_token = secrets.token_hex(16)
    payload = f"{SESSION_VERSION}|{expires}|{csrf_token}"
    signature = _sign(payload, secret)
    cookie_value = f"{payload}|{signature}"
    return cookie_value, csrf_token


def verify_session(cookie_value: str | None, secret: str) -> bool:
    """Valide un cookie de session : signature, format et expiration."""
    if not cookie_value:
        return False
    parts = cookie_value.split("|")
    if len(parts) != 4:
        return False
    version, expires, csrf_token, signature = parts
    if version != SESSION_VERSION or not csrf_token or not signature:
        return False
    payload = f"{version}|{expires}|{csrf_token}"
    expected = _sign(payload, secret)
    if not hmac.compare_digest(signature, expected):
        return False
    try:
        expires_at = int(expires)
    except ValueError:
        return False
    return time.time() < expires_at


def get_csrf_from_cookie(cookie_value: str | None) -> str | None:
    """Retourne le jeton CSRF porté par le cookie (pour comparer aux formulaires)."""
    if not cookie_value:
        return None
    parts = cookie_value.split("|")
    if len(parts) != 4:
        return None
    return parts[2]


def is_csrf_valid(cookie_value: str | None, submitted_token: str | None) -> bool:
    """Le jeton soumis doit correspondre exactement à celui du cookie."""
    expected = get_csrf_from_cookie(cookie_value)
    if not expected or not submitted_token:
        return False
    return hmac.compare_digest(expected, submitted_token)

# ------------------------------------------------------------------
# Rate limiting très simple pour /login (in-memory, par process)
# ------------------------------------------------------------------
_login_attempts: dict[str, list[float]] = {}  # IP -> [timestamps]
LOGIN_MAX_ATTEMPTS = 5
LOGIN_WINDOW_SECONDS = 300  # 5 min


def is_login_rate_limited(client_ip: str) -> bool:
    now = time.time()
    attempts = _login_attempts.get(client_ip, [])
    attempts = [t for t in attempts if now - t < LOGIN_WINDOW_SECONDS]
    _login_attempts[client_ip] = attempts
    return len(attempts) >= LOGIN_MAX_ATTEMPTS


def record_login_failure(client_ip: str) -> None:
    _login_attempts.setdefault(client_ip, []).append(time.time())


def clear_login_attempts(client_ip: str) -> None:
    _login_attempts.pop(client_ip, None)
