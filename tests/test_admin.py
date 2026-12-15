"""Tests de l'espace d'administration (/admin) — v4.

Couvre : module d'authentification (sessions HMAC, CSRF), redirection des
visiteurs, connexion/déconnexion, tableau de bord et CRUD complet des
produits, catégories et témoignages, upload d'images.
"""

import io

import pytest

from app import admin_auth, config
from app.database import get_db
from app.main import app
from app.models import Category, Product
from app.models import Testimonial as TemoignageModel


@pytest.fixture()
def admin_client(client):
    """Client déjà connecté à l'espace d'administration."""
    response = client.post("/admin/login", data={"password": config.ADMIN_PASSWORD})
    assert response.status_code == 200  # redirection suivie vers /admin
    return client


@pytest.fixture()
def csrf_token(admin_client):
    """Jeton CSRF extrait du formulaire du tableau de bord."""
    import re

    response = admin_client.get("/admin/produits/nouveau")
    match = re.search(r'name="csrf_token" value="([^"]+)"', response.text)
    assert match, "le jeton CSRF doit figurer dans les formulaires admin"
    return match.group(1)


class TestAdminAuthModule:
    def test_password_check(self):
        assert admin_auth.is_password_valid(config.ADMIN_PASSWORD)
        assert not admin_auth.is_password_valid("tout-autre")
        assert not admin_auth.is_password_valid("")

    def test_session_roundtrip(self):
        cookie, csrf = admin_auth.create_session(config.SECRET_KEY, ttl_seconds=3600)
        assert admin_auth.verify_session(cookie, config.SECRET_KEY)
        assert admin_auth.get_csrf_from_cookie(cookie) == csrf

    def test_session_rejects_bad_secret(self):
        cookie, _ = admin_auth.create_session(config.SECRET_KEY, ttl_seconds=3600)
        assert not admin_auth.verify_session(cookie, "autre-secret")

    def test_session_rejects_expired(self, monkeypatch):
        import time as time_module

        class FakeTime:
            """Horloge avancée de 4 heures : toutes les sessions 1 h sont expirées."""

            @staticmethod
            def time():
                return time_module.time() + 4 * 3600

        cookie, _ = admin_auth.create_session(config.SECRET_KEY, ttl_seconds=3600)
        monkeypatch.setattr(admin_auth, "time", FakeTime)
        assert not admin_auth.verify_session(cookie, config.SECRET_KEY)

    def test_session_rejects_garbage(self):
        assert not admin_auth.verify_session(None, config.SECRET_KEY)
        assert not admin_auth.verify_session("", config.SECRET_KEY)
        assert not admin_auth.verify_session("abc", config.SECRET_KEY)
        assert not admin_auth.verify_session("v1|x|y|tampered", config.SECRET_KEY)

    def test_csrf_validation(self):
        cookie, csrf = admin_auth.create_session(config.SECRET_KEY, ttl_seconds=3600)
        assert admin_auth.is_csrf_valid(cookie, csrf)
        assert not admin_auth.is_csrf_valid(cookie, "autre-jeton")
        assert not admin_auth.is_csrf_valid(cookie, None)
        assert not admin_auth.is_csrf_valid(None, csrf)


class TestAdminAccessControl:
    def test_dashboard_redirects_without_session(self, client):
        response = client.get("/admin", follow_redirects=False)
        assert response.status_code == 303
        assert response.headers["location"] == "/admin/login"

    def test_products_redirects_without_session(self, client):
        response = client.get("/admin/produits", follow_redirects=False)
        assert response.status_code == 303

    def test_post_without_session_redirects(self, client):
        response = client.post("/admin/produits/nouveau", data={"name": "X"}, follow_redirects=False)
        assert response.status_code == 303

    def test_login_page_renders(self, client):
        response = client.get("/admin/login")
        assert response.status_code == 200
        assert "Espace administrateur" in response.text

    def test_wrong_password_is_401(self, client):
        response = client.post("/admin/login", data={"password": "faux"}, follow_redirects=False)
        assert response.status_code == 401

    def test_correct_password_sets_cookie(self, client):
        response = client.post("/admin/login", data={"password": config.ADMIN_PASSWORD}, follow_redirects=False)
        assert response.status_code == 303
        cookie = response.headers.get("set-cookie", "")
        assert "awy_admin_session" in cookie
        assert "HttpOnly" in cookie or "httponly" in cookie.lower()

    def test_logout_clears_session(self, admin_client):
        response = admin_client.get("/admin/logout", follow_redirects=False)
        assert response.status_code == 303
        response = admin_client.get("/admin", follow_redirects=False)
        assert response.status_code == 303  # la session ne fonctionne plus

    def test_login_page_no_longer_reachable_when_connected(self, admin_client):
        response = admin_client.get("/admin/login", follow_redirects=False)
        assert response.status_code == 303
        assert response.headers["location"] == "/admin"


class TestAdminDashboard:
    def test_dashboard_renders(self, admin_client, sample_products):
        response = admin_client.get("/admin")
        assert response.status_code == 200
        assert "Tableau de bord" in response.text
        assert "Modèles visibles" in response.text

    def test_dashboard_shows_counts(self, admin_client, sample_products):
        response = admin_client.get("/admin")
        assert "Robe Kumba" in response.text

    def test_dashboard_shows_pending_testimonials(self, admin_client, db_session, sample_products):
        db_session.add(
            TemoignageModel(author_name="En Attente", quote="À publier", rating=5, is_published=False)
        )
        db_session.commit()
        response = admin_client.get("/admin")
        assert "Témoignages en attente" in response.text
        assert "En Attente" in response.text


class TestAdminProducts:
    def test_products_list_renders(self, admin_client, sample_products):
        response = admin_client.get("/admin/produits")
        assert response.status_code == 200
        assert "Robe Kumba" in response.text

    def test_products_search_filter(self, admin_client, sample_products):
        response = admin_client.get("/admin/produits", params={"q": "toghu"})
        assert "Foulard Toghu" in response.text
        assert "Robe Kumba" not in response.text

    def test_products_status_filter(self, admin_client, sample_products):
        response = admin_client.get("/admin/produits", params={"statut": "archive"})
        assert "Robe Archivée" in response.text
        assert "Robe Kumba" not in response.text

    def test_new_product_form(self, admin_client):
        response = admin_client.get("/admin/produits/nouveau")
        assert response.status_code == 200
        assert 'name="name"' in response.text
        assert 'name="rank_score"' in response.text

    def test_create_product(self, admin_client, csrf_token, sample_categories, db_session):
        response = admin_client.post(
            "/admin/produits/nouveau",
            data={
                "csrf_token": csrf_token,
                "name": "Robe Testée",
                "category_id": str(sample_categories["robes"].id),
                "description": "Pièce de test.",
                "price": "29 500,50",
                "currency": "XAF",
                "status": "available",
                "is_featured": "1",
                "is_active": "1",
                "rank_score": "55",
            },
            follow_redirects=False,
        )
        assert response.status_code == 303
        product = db_session.query(Product).filter_by(name="Robe Testée").one()
        assert product.slug == "robe-testee"
        assert product.price == 29500.50
        assert product.rank_score == 55
        assert product.is_featured is True
        assert product.is_active is True

    def test_create_product_empty_name_is_400(self, admin_client, csrf_token):
        response = admin_client.post(
            "/admin/produits/nouveau",
            data={"csrf_token": csrf_token, "name": ""},
            follow_redirects=False,
        )
        assert response.status_code == 400

    def test_create_product_invalid_price_is_400(self, admin_client, csrf_token):
        response = admin_client.post(
            "/admin/produits/nouveau",
            data={"csrf_token": csrf_token, "name": "Robe", "price": "trop"},
            follow_redirects=False,
        )
        assert response.status_code == 400

    def test_create_product_csrf_rejected(self, admin_client):
        response = admin_client.post(
            "/admin/produits/nouveau",
            data={"csrf_token": "jeton-false", "name": "Robe CSRF"},
            follow_redirects=False,
        )
        assert response.status_code == 303
        assert "err=" in response.headers["location"]

    def test_edit_product(self, admin_client, csrf_token, sample_products, db_session):
        product = sample_products["robe-kumba"]
        response = admin_client.get(f"/admin/produits/{product.id}/modifier")
        assert response.status_code == 200
        assert "Robe Kumba" in response.text

        response = admin_client.post(
            f"/admin/produits/{product.id}/modifier",
            data={
                "csrf_token": csrf_token,
                "name": "Robe Kumba Gold",
                "description": "Nouvelle description.",
                "price": "37000",
                "currency": "XAF",
                "status": "made_to_order",
                "rank_score": "99",
                "is_active": "1",
            },
            follow_redirects=False,
        )
        assert response.status_code == 303
        db_session.refresh(product)
        assert product.name == "Robe Kumba Gold"
        assert product.price == Decimal("37000")
        assert product.rank_score == 99
        assert product.is_featured is False  # checkbox absente = décochée

    def test_toggle_active(self, admin_client, csrf_token, sample_products, db_session):
        product = sample_products["foulard-toghu"]
        response = admin_client.post(
            f"/admin/produits/{product.id}/bascule",
            data={"csrf_token": csrf_token, "champ": "actif"},
            follow_redirects=False,
        )
        assert response.status_code == 303
        db_session.refresh(product)
        assert product.is_active is False

    def test_toggle_featured(self, admin_client, csrf_token, sample_products, db_session):
        product = sample_products["foulard-toghu"]
        admin_client.post(
            f"/admin/produits/{product.id}/bascule",
            data={"csrf_token": csrf_token, "champ": "mis-en-avant"},
        )
        db_session.refresh(product)
        assert product.is_featured is True

    def test_delete_product(self, admin_client, csrf_token, sample_products, db_session):
        product = sample_products["robe-kumba"]
        response = admin_client.post(
            f"/admin/produits/{product.id}/supprimer",
            data={"csrf_token": csrf_token},
            follow_redirects=False,
        )
        assert response.status_code == 303
        assert db_session.get(Product, product.id) is None

    def test_hidden_product_disappears_from_catalog(self, admin_client, csrf_token, sample_products, db_session):
        product = sample_products["foulard-toghu"]
        admin_client.post(
            f"/admin/produits/{product.id}/bascule",
            data={"csrf_token": csrf_token, "champ": "actif"},
        )
        response = admin_client.get("/catalogue")
        assert "Foulard Toghu" not in response.text


class TestAdminImages:
    def test_upload_image(self, admin_client, csrf_token, sample_products, db_session):
        product = sample_products["foulard-toghu"]
        before = len(product.images)
        fake_jpeg = io.BytesIO(b"\xff\xd8\xff\xe0fakejpgdata")
        response = admin_client.post(
            f"/admin/produits/{product.id}/images",
            data={"csrf_token": csrf_token},
            files={"images": ("photo.jpg", fake_jpeg, "image/jpeg")},
            follow_redirects=False,
        )
        assert response.status_code == 303
        assert "ok=" in response.headers["location"]
        db_session.refresh(product)
        assert len(product.images) == before + 1

    def test_upload_rejects_non_image(self, admin_client, csrf_token, sample_products, db_session):
        product = sample_products["foulard-toghu"]
        before = len(product.images)
        response = admin_client.post(
            f"/admin/produits/{product.id}/images",
            data={"csrf_token": csrf_token},
            files={"images": ("script.exe", io.BytesIO(b"MZxx"), "application/octet-stream")},
            follow_redirects=False,
        )
        assert response.status_code == 303
        assert "err=" in response.headers["location"]
        db_session.refresh(product)
        assert len(product.images) == before

    def test_set_primary_and_delete(self, admin_client, csrf_token, sample_products, db_session):
        product = sample_products["robe-kumba"]
        images = sorted(product.images, key=lambda i: i.position)
        second = images[1]  # non principale
        # Définir la seconde comme principale
        response = admin_client.post(
            f"/admin/images/{second.id}/principale",
            data={"csrf_token": csrf_token},
            follow_redirects=False,
        )
        assert response.status_code == 303
        db_session.refresh(product)
        assert {img.is_primary for img in product.images if img.id == second.id} == {True}
        # Supprimer la principale : une autre devient principale
        response = admin_client.post(
            f"/admin/images/{second.id}/supprimer",
            data={"csrf_token": csrf_token},
            follow_redirects=False,
        )
        assert response.status_code == 303
        db_session.refresh(product)
        remaining = [img for img in product.images if img.id != second.id]
        assert any(img.is_primary for img in remaining)


class TestAdminCategories:
    def test_categories_list(self, admin_client, sample_categories):
        response = admin_client.get("/admin/categories")
        assert response.status_code == 200
        assert "Robes" in response.text

    def test_create_category(self, admin_client, csrf_token, db_session):
        response = admin_client.post(
            "/admin/categories/nouvelle",
            data={"csrf_token": csrf_token, "name": "Jupes", "description": "Jupes en wax."},
            follow_redirects=False,
        )
        assert response.status_code == 303
        category = db_session.query(Category).filter_by(name="Jupes").one()
        assert category.slug == "jupes"

    def test_create_category_empty_is_400(self, admin_client, csrf_token):
        response = admin_client.post(
            "/admin/categories/nouvelle",
            data={"csrf_token": csrf_token, "name": ""},
            follow_redirects=False,
        )
        assert response.status_code == 400

    def test_edit_category(self, admin_client, csrf_token, sample_categories, db_session):
        category = sample_categories["robes"]
        response = admin_client.post(
            f"/admin/categories/{category.id}/modifier",
            data={"csrf_token": csrf_token, "name": "Robes & Caftans", "description": "Nouvelle description."},
            follow_redirects=False,
        )
        assert response.status_code == 303
        db_session.refresh(category)
        assert category.name == "Robes & Caftans"

    def test_delete_category_keeps_products(self, admin_client, csrf_token, sample_categories, sample_products, db_session):
        category = sample_categories["robes"]
        response = admin_client.post(
            f"/admin/categories/{category.id}/supprimer",
            data={"csrf_token": csrf_token},
            follow_redirects=False,
        )
        assert response.status_code == 303
        assert db_session.get(Category, category.id) is None
        db_session.refresh(sample_products["robe-kumba"])
        assert sample_products["robe-kumba"].category_id is None
        # Le produit reste visible publiquement
        assert admin_client.get("/catalogue").status_code == 200


class TestAdminTestimonials:
    def test_list_renders(self, admin_client, db_session, sample_products):
        db_session.add(TemoignageModel(author_name="Avis Test", quote="Très beau travail.", rating=5, is_published=True, position=1))
        db_session.commit()
        response = admin_client.get("/admin/temoignages")
        assert response.status_code == 200
        assert "Avis Test" in response.text

    def test_create_testimonial(self, admin_client, csrf_token, db_session):
        response = admin_client.post(
            "/admin/temoignages/nouveau",
            data={
                "csrf_token": csrf_token,
                "author_name": "Nouvelle Cliente",
                "author_role": "Cliente — Douala",
                "quote": "Service impeccable.",
                "rating": "5",
                "is_published": "1",
                "position": "7",
            },
            follow_redirects=False,
        )
        assert response.status_code == 303
        testimonial = db_session.query(TemoignageModel).filter_by(author_name="Nouvelle Cliente").one()
        assert testimonial.rating == 5
        assert testimonial.is_published is True

    def test_create_testimonial_missing_quote_is_400(self, admin_client, csrf_token):
        response = admin_client.post(
            "/admin/temoignages/nouveau",
            data={"csrf_token": csrf_token, "author_name": "X", "quote": ""},
            follow_redirects=False,
        )
        assert response.status_code == 400

    def test_publish_toggle(self, admin_client, csrf_token, db_session):
        testimonial = TemoignageModel(author_name="À Publier", quote="En attente.", rating=4, is_published=False)
        db_session.add(testimonial)
        db_session.commit()
        response = admin_client.post(
            f"/admin/temoignages/{testimonial.id}/publication",
            data={"csrf_token": csrf_token},
            follow_redirects=False,
        )
        assert response.status_code == 303
        db_session.refresh(testimonial)
        assert testimonial.is_published is True
        # Publié : visible publiquement
        assert "En attente." in admin_client.get("/").text
        # Dépublier
        admin_client.post(f"/admin/temoignages/{testimonial.id}/publication", data={"csrf_token": csrf_token})
        db_session.refresh(testimonial)
        assert testimonial.is_published is False

    def test_edit_testimonial(self, admin_client, csrf_token, db_session):
        testimonial = TemoignageModel(author_name="Ancien Nom", quote="Texte.", rating=3, is_published=True)
        db_session.add(testimonial)
        db_session.commit()
        response = admin_client.post(
            f"/admin/temoignages/{testimonial.id}/modifier",
            data={
                "csrf_token": csrf_token,
                "author_name": "Nouveau Nom",
                "author_role": "Cliente",
                "quote": "Nouveau texte.",
                "rating": "5",
                "is_published": "1",
                "position": "2",
            },
            follow_redirects=False,
        )
        assert response.status_code == 303
        db_session.refresh(testimonial)
        assert testimonial.author_name == "Nouveau Nom"
        assert testimonial.rating == 5

    def test_delete_testimonial(self, admin_client, csrf_token, db_session):
        testimonial = TemoignageModel(author_name="À Supprimer", quote="Texte.", rating=5)
        db_session.add(testimonial)
        db_session.commit()
        response = admin_client.post(
            f"/admin/temoignages/{testimonial.id}/supprimer",
            data={"csrf_token": csrf_token},
            follow_redirects=False,
        )
        assert response.status_code == 303
        assert db_session.get(TemoignageModel, testimonial.id) is None


from decimal import Decimal  # noqa: E402  (utilisé par TestAdminProducts)
