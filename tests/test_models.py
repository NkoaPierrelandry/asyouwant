"""Tests d'intégration ORM : modèles, contraintes et relations (TPR §19.2)."""

from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.models import Category, Product, ProductImage
from app.services import (
    get_active_categories,
    get_featured_products,
    get_product_by_slug,
    get_related_products,
    get_visible_products,
    count_visible_products,
)


class TestCategoryModel:
    def test_create_category(self, db_session):
        category = Category(name="Robes", slug="robes")
        db_session.add(category)
        db_session.commit()

        saved = db_session.query(Category).first()
        assert saved.id is not None
        assert saved.name == "Robes"
        assert saved.slug == "robes"

    def test_name_unique(self, db_session):
        db_session.add(Category(name="Robes", slug="robes"))
        db_session.commit()
        db_session.add(Category(name="Robes", slug="robes-2"))
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_slug_unique(self, db_session):
        db_session.add(Category(name="Robes", slug="robes"))
        db_session.commit()
        db_session.add(Category(name="Robes d'été", slug="robes"))
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_name_required(self, db_session):
        db_session.add(Category(name=None, slug="robes"))
        with pytest.raises(IntegrityError):
            db_session.commit()


class TestProductModel:
    def test_defaults(self, db_session, sample_categories):
        product = Product(name="Robe Test", slug="robe-test")
        db_session.add(product)
        db_session.commit()

        saved = db_session.query(Product).one()
        assert saved.status == "available"
        assert saved.is_active is True
        assert saved.is_featured is False
        assert saved.currency == "XAF"
        assert saved.price is None
        assert saved.created_at is not None
        assert saved.updated_at is not None

    def test_slug_unique(self, db_session):
        db_session.add(Product(name="Première", slug="robe-test"))
        db_session.commit()
        db_session.add(Product(name="Seconde", slug="robe-test"))
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_name_required(self, db_session):
        db_session.add(Product(name=None, slug="robe-test"))
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_negative_price_rejected(self, db_session):
        db_session.add(
            Product(name="Robe Test", slug="robe-test", price=Decimal("-100"))
        )
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_zero_price_allowed(self, db_session):
        db_session.add(
            Product(name="Robe Test", slug="robe-test", price=Decimal("0"))
        )
        db_session.commit()
        saved = db_session.query(Product).one()
        assert saved.price == Decimal("0")

    def test_invalid_status_rejected(self, db_session):
        db_session.add(
            Product(name="Robe Test", slug="robe-test", status="sold_out")
        )
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_category_relation(self, db_session, sample_categories):
        product = Product(
            name="Robe Test",
            slug="robe-test",
            category_id=sample_categories["robes"].id,
        )
        db_session.add(product)
        db_session.commit()

        assert product.category.name == "Robes"
        assert product in sample_categories["robes"].products

    def test_product_without_category(self, db_session):
        product = Product(name="Robe Test", slug="robe-test")
        db_session.add(product)
        db_session.commit()
        assert product.category_id is None
        assert product.category is None

    def test_images_cascade_delete(self, db_session, sample_products):
        product = sample_products["robe-kumba"]
        assert len(product.images) == 2

        db_session.delete(product)
        db_session.commit()

        remaining = db_session.query(ProductImage).all()
        assert len(remaining) == 1  # seule l'image du foulard subsiste
        assert remaining[0].product_id == sample_products["foulard-toghu"].id

    def test_images_ordered_by_position(self, db_session, sample_products):
        product = sample_products["robe-kumba"]
        paths = [image.image_path for image in product.images]
        assert paths == [
            "images/products/robe-kumba-1.jpg",
            "images/products/robe-kumba-2.jpg",
        ]

    def test_primary_image(self, db_session, sample_products):
        product = sample_products["robe-kumba"]
        assert product.primary_image.is_primary is True
        assert product.primary_image.image_path == "images/products/robe-kumba-1.jpg"

    def test_primary_image_fallback_first(self, db_session, sample_products):
        product = sample_products["foulard-toghu"]
        product.images[0].is_primary = False
        db_session.commit()
        assert product.primary_image is product.images[0]

    def test_primary_image_none_without_images(self, db_session):
        product = Product(name="Robe Test", slug="robe-test")
        db_session.add(product)
        db_session.commit()
        assert product.primary_image is None


class TestVisibilityRules:
    """Règles d'affichage public (TPR §9.6 : produit inactif non visible)."""

    def test_inactive_product_not_visible(self, db_session, sample_products):
        visible = get_visible_products(db_session)
        slugs = [product.slug for product in visible]
        assert "robe-desactivee" not in slugs
        assert "robe-archived" not in slugs
        assert {"robe-kumba", "robe-edea", "foulard-toghu"}.issubset(set(slugs))

    def test_visible_products_sorted_recent_first(self, db_session, sample_products):
        from datetime import datetime, timedelta, timezone

        older = db_session.query(Product).filter_by(slug="robe-kumba").one()
        older.created_at = (
            datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=5)
        )
        db_session.commit()

        visible = get_visible_products(db_session)
        assert visible[0].slug == "foulard-toghu"

    def test_search_by_name(self, db_session, sample_products):
        results = get_visible_products(db_session, search="kumba")
        assert len(results) == 1
        assert results[0].slug == "robe-kumba"

    def test_search_by_category_name(self, db_session, sample_products):
        results = get_visible_products(db_session, search="accessoires")
        assert [product.slug for product in results] == ["foulard-toghu"]

    def test_search_no_result(self, db_session, sample_products):
        assert get_visible_products(db_session, search="inexistant") == []

    def test_featured_products(self, db_session, sample_products):
        featured = get_featured_products(db_session)
        assert [product.slug for product in featured] == ["robe-kumba"]

    def test_get_product_by_slug(self, db_session, sample_products):
        product = get_product_by_slug(db_session, "robe-edea")
        assert product is not None
        assert product.name == "Robe Édéa"

    def test_get_product_by_slug_hidden_returns_none(self, db_session, sample_products):
        assert get_product_by_slug(db_session, "robe-archived") is None
        assert get_product_by_slug(db_session, "robe-desactivee") is None

    def test_get_product_by_slug_unknown_returns_none(self, db_session):
        assert get_product_by_slug(db_session, "inexistant") is None

    def test_related_products_same_category(self, db_session, sample_products):
        kumba = sample_products["robe-kumba"]
        related = get_related_products(db_session, kumba)
        slugs = [product.slug for product in related]
        assert "robe-edea" in slugs
        assert "robe-kumba" not in slugs

    def test_related_products_without_category(self, db_session):
        product = Product(name="Robe Test", slug="robe-test")
        db_session.add(product)
        db_session.commit()
        assert get_related_products(db_session, product) == []

    def test_count_visible_products(self, db_session, sample_products):
        assert count_visible_products(db_session) == 3

    def test_active_categories(self, db_session, sample_categories):
        categories = get_active_categories(db_session)
        assert [category.slug for category in categories] == [
            "accessoires",
            "robes",
        ]
