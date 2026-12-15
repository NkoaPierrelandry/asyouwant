"""Tests d'intégration PostgreSQL (TPR §19.2).

Ces tests s'exécutent uniquement si le serveur PostgreSQL configuré dans
DATABASE_URL est joignable et si les tables existent (après
``alembic upgrade head``). Sinon, ils sont sautés proprement — les autres
tests (unitaires et fonctionnels) couvrent la logique applicative.
"""

import os

import pytest
from sqlalchemy import create_engine, inspect, text

DATABASE_URL = os.getenv("DATABASE_URL", "")

pytestmark = pytest.mark.integration

_postgres_engine = None


def _get_engine():
    """Retourne un moteur PostgreSQL, ou None s'il est indisponible."""
    global _postgres_engine
    if _postgres_engine is not None:
        return _postgres_engine
    if not DATABASE_URL or not DATABASE_URL.startswith("postgresql"):
        return None
    try:
        engine = create_engine(DATABASE_URL, pool_pre_ping=True)
        with engine.connect():
            pass
        _postgres_engine = engine
        return engine
    except Exception:  # noqa: BLE001 — test de disponibilité volontairement large
        return None


def _postgres_available() -> bool:
    return _get_engine() is not None


def _tables_exist(engine) -> bool:
    inspector = inspect(engine)
    expected = {"categories", "products", "product_images"}
    return expected.issubset(set(inspector.get_table_names()))


# ------------------------------------------------------------------
# Vérification de la connexion (TPR §8.3 : SELECT version())
# ------------------------------------------------------------------

@pytest.mark.skipif(not _postgres_available(), reason="PostgreSQL indisponible")
def test_postgres_connection():
    engine = _get_engine()
    with engine.connect() as connection:
        version = connection.execute(text("SELECT version()")).scalar()
    assert version is not None
    assert "PostgreSQL" in version


@pytest.mark.skipif(not _postgres_available(), reason="PostgreSQL indisponible")
def test_postgres_select_1():
    engine = _get_engine()
    with engine.connect() as connection:
        assert connection.execute(text("SELECT 1")).scalar() == 1


# ------------------------------------------------------------------
# Tests lecture seule : exécutés uniquement si les tables existent
# ------------------------------------------------------------------

@pytest.mark.skipif(
    not _postgres_available() or not _tables_exist(_get_engine()),
    reason="Tables absentes — exécutez d'abord : alembic upgrade head && python seed.py",
)
def test_categories_readable():
    engine = _get_engine()
    from app.models import Category

    with engine.connect() as connection:
        count = connection.execute(text("SELECT COUNT(*) FROM categories")).scalar()
        assert count >= 0
    # Lecture ORM complète (relations comprises).
    from sqlalchemy.orm import Session

    with Session(engine) as session:
        categories = session.query(Category).all()
        for category in categories:
            assert category.slug


@pytest.mark.skipif(
    not _postgres_available() or not _tables_exist(_get_engine()),
    reason="Tables absentes — exécutez d'abord : alembic upgrade head && python seed.py",
)
def test_products_with_images():
    from sqlalchemy.orm import Session

    from app.models import Product

    with Session(_get_engine()) as session:
        products = session.query(Product).limit(20).all()
        for product in products:
            # Les relations SQLAlchemy se résolvent correctement sur PostgreSQL.
            assert product.images is not None
