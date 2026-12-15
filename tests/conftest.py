"""Configuration pytest — base SQLite en mémoire et client FastAPI.

Les tests unitaires et fonctionnels s'exécutent sans PostgreSQL : la
dépendance get_db est remplacée par une session SQLite en mémoire
(TPR §19). Les tests d'intégration PostgreSQL sont dans
tests/test_integration_postgres.py et se sautent proprement si la base
est indisponible.
"""

import os
from datetime import datetime, timezone
from decimal import Decimal

# IMPORTANT : définir DATABASE_URL AVANT tout import de l'application,
# car app.database lit la variable à l'import.
os.environ["DATABASE_URL"] = "sqlite://"
# Force ENV=test AVANT tout import de l'application : sans ça, avec
# ENV=production dans .env, le cookie admin porte Secure et TestClient
# (HTTP) refuse de l'envoyer → tous les tests admin échouent.
os.environ["ENV"] = "test"
# Secrets de test : depuis que .env a été supprimé (SOPS), pytest n'a plus
# de fichier à charger. app/config.py fail-fast exige ces 2 variables.
os.environ["ADMIN_PASSWORD"] = "test-admin-password-not-for-prod"
os.environ["SECRET_KEY"] = "test-secret-key-0123456789abcdef0123456789abcdef"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Category, Product, ProductImage  # noqa: E402

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def naive_utc_now() -> datetime:
    """Horodatage UTC naïf, aligné sur les colonnes DateTime du schéma."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


@pytest.fixture()
def db_session():
    """Session de base de données isolée (schéma recréé à chaque test)."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session):
    """Client HTTP FastAPI branché sur la base de test."""

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture(autouse=True)
def _isolated_images_dir(tmp_path, monkeypatch):
    """Isolation des médias : les uploads et suppressions d'images des
    tests écrivent dans un dossier temporaire, jamais dans le vrai
    dossier static/images (sinon les visuels de démonstration seraient
    altérés à chaque exécution de la suite)."""
    from app.routes import admin

    monkeypatch.setattr(admin, "IMAGES_DIR", tmp_path / "images" / "products")


@pytest.fixture()
def sample_categories(db_session):
    """Deux catégories de démonstration."""
    robes = Category(
        name="Robes",
        slug="robes",
        description="Robes longues et élégantes en wax.",
    )
    accessoires = Category(
        name="Accessoires",
        slug="accessoires",
        description="Foulards et pièces assorties.",
    )
    db_session.add_all([robes, accessoires])
    db_session.commit()
    return {"robes": robes, "accessoires": accessoires}


@pytest.fixture()
def sample_products(db_session, sample_categories):
    """Produits de démonstration couvrant tous les cas d'affichage."""
    now = naive_utc_now()

    robe_kumba = Product(
        name="Robe Kumba",
        slug="robe-kumba",
        description="Robe longue en wax ochre et orange, ceinture assortie.",
        price=Decimal("35000"),
        currency="XAF",
        status="available",
        is_featured=True,
        is_active=True,
        category_id=sample_categories["robes"].id,
        created_at=now,
        updated_at=now,
    )
    robe_edea = Product(
        name="Robe Édéa",
        slug="robe-edea",
        description="Robe de cérémonie sur commande en dégradé terracotta.",
        price=None,
        currency="XAF",
        status="made_to_order",
        is_featured=False,
        is_active=True,
        category_id=sample_categories["robes"].id,
        created_at=now,
        updated_at=now,
    )
    hidden_product = Product(
        name="Robe Archivée",
        slug="robe-archived",
        description="Produit non visible dans le catalogue public.",
        price=Decimal("10000"),
        currency="XAF",
        status="archived",
        is_featured=False,
        is_active=True,
        category_id=sample_categories["robes"].id,
        created_at=now,
        updated_at=now,
    )
    inactive_product = Product(
        name="Robe Désactivée",
        slug="robe-desactivee",
        description="Produit désactivé, invisible publiquement.",
        price=Decimal("10000"),
        currency="XAF",
        status="available",
        is_featured=False,
        is_active=False,
        category_id=sample_categories["robes"].id,
        created_at=now,
        updated_at=now,
    )
    foulard = Product(
        name="Foulard Toghu",
        slug="foulard-toghu",
        description="Foulard en tissu toghu rouge et noir brodé.",
        price=Decimal("12000"),
        currency="XAF",
        status="available",
        is_featured=False,
        is_active=True,
        category_id=sample_categories["accessoires"].id,
        created_at=now,
        updated_at=now,
    )
    db_session.add_all([robe_kumba, robe_edea, hidden_product, inactive_product, foulard])
    db_session.flush()

    db_session.add_all(
        [
            ProductImage(
                product_id=robe_kumba.id,
                image_path="images/products/robe-kumba-1.jpg",
                alt_text="Robe Kumba vue de face",
                position=0,
                is_primary=True,
            ),
            ProductImage(
                product_id=robe_kumba.id,
                image_path="images/products/robe-kumba-2.jpg",
                alt_text="Robe Kumba détail de la ceinture",
                position=1,
                is_primary=False,
            ),
            ProductImage(
                product_id=foulard.id,
                image_path="images/products/foulard-toghu.jpg",
                alt_text="Foulard Toghu plié",
                position=0,
                is_primary=True,
            ),
        ]
    )
    db_session.commit()
    return {
        "robe-kumba": robe_kumba,
        "robe-edea": robe_edea,
        "foulard-toghu": foulard,
        "hidden": hidden_product,
        "inactive": inactive_product,
    }

@pytest.fixture(autouse=True)
def _reset_login_rate_limit():
    """Réinitialise le compteur de rate limiting entre chaque test.

    Évite qu'un test qui fait 5 tentatives ratées sur /admin/login ne
    bloque les tests suivants : le dict ``_login_attempts`` est en mémoire
    et persiste pendant toute la session pytest (même IP 127.0.0.1).
    """
    from app import admin_auth

    admin_auth._login_attempts.clear()
    yield
    admin_auth._login_attempts.clear()
