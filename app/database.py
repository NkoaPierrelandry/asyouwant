"""Connexion PostgreSQL via SQLAlchemy.

Responsable de :
- la lecture de DATABASE_URL depuis les variables d'environnement (.env) ;
- la création du moteur SQLAlchemy ;
- la fabrique de sessions ;
- la classe Base ;
- la dépendance get_db utilisée par FastAPI.
"""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

# Schémas SQLAlchemy acceptés ; tout autre format est ignoré (repli SQLite)
# pour éviter un crash au démarrage sur une variable mal formée.
_SUPPORTED_URL_PREFIXES = (
    "postgresql://",
    "postgresql+psycopg://",
    "postgres://",
    "sqlite://",
)

if DATABASE_URL and DATABASE_URL.startswith(_SUPPORTED_URL_PREFIXES):
    pass  # configuration valide, telle quelle
else:
    if DATABASE_URL:
        print(
            "[AsYouWant] DATABASE_URL ignorée (format non reconnu pour SQLAlchemy) : "
            "formats attendus postgresql+psycopg://… ou sqlite:///…"
        )
    # Repli de démonstration : SQLite local, pour démarrer sans PostgreSQL.
    # En production, définir DATABASE_URL (PostgreSQL) dans le fichier .env.
    DATABASE_URL = "sqlite:///./asyouwant.db"
    print(
        "[AsYouWant] Bascule automatique sur SQLite (asyouwant.db). "
        "Configurez PostgreSQL dans le .env pour la production."
    )

_engine_kwargs: dict = {"pool_pre_ping": True}
if DATABASE_URL.startswith("sqlite"):
    _engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_engine(
    DATABASE_URL,
    **_engine_kwargs,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    """Base déclarative pour tous les modèles ORM."""


def get_db():
    """Fournit une session SQLAlchemy et garantit sa fermeture."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
