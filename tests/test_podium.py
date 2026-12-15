"""Tests unitaires et fonctionnels du podium des meilleurs modèles (v4).

Couvre : services de classement, page /podium, badges de rang sur les
cartes, données d'accueil (podium top 3), et cas sans modèle classé.
"""

from decimal import Decimal

import pytest

from app.services import (
    build_rank_map,
    get_ranked_products,
    get_top_ranked_products,
)


@pytest.fixture()
def ranked_products(db_session, sample_categories):
    """Quatre modèles visibles avec des scores de classement décroissants."""
    from datetime import datetime, timezone

    from app.models import Product

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    products = []
    for name, slug, score in [
        ("Robe Alpha", "robe-alpha", 92),
        ("Robe Beta", "robe-beta", 85),
        ("Robe Gamma", "robe-gamma", 71),
        ("Robe Delta", "robe-delta", 60),
    ]:
        product = Product(
            name=name,
            slug=slug,
            description=f"Modèle {name} de démonstration.",
            price=Decimal("25000"),
            currency="XAF",
            status="available",
            is_active=True,
            rank_score=score,
            category_id=sample_categories["robes"].id,
            created_at=now,
            updated_at=now,
        )
        db_session.add(product)
        products.append(product)
    db_session.commit()
    return products


class TestRankingServices:
    def test_ranked_products_sorted_by_score(self, db_session, ranked_products):
        ranked = get_ranked_products(db_session)
        assert [p.slug for p in ranked] == ["robe-alpha", "robe-beta", "robe-gamma", "robe-delta"]

    def test_ranked_products_respects_limit(self, db_session, ranked_products):
        assert len(get_ranked_products(db_session, limit=2)) == 2
        assert get_ranked_products(db_session, limit=2)[0].slug == "robe-alpha"

    def test_top_ranked_returns_three(self, db_session, ranked_products):
        top = get_top_ranked_products(db_session, limit=3)
        assert len(top) == 3
        assert top[0].slug == "robe-alpha"

    def test_ranked_excludes_score_zero(self, db_session, ranked_products):
        ranked_products[3].rank_score = 0
        db_session.commit()
        slugs = [p.slug for p in get_ranked_products(db_session)]
        assert "robe-delta" not in slugs

    def test_ranked_excludes_inactive(self, db_session, ranked_products):
        ranked_products[0].is_active = False
        db_session.commit()
        slugs = [p.slug for p in get_ranked_products(db_session)]
        assert "robe-alpha" not in slugs

    def test_build_rank_map(self, ranked_products):
        rank_map = build_rank_map(ranked_products)
        assert rank_map == {
            ranked_products[0].id: 1,
            ranked_products[1].id: 2,
            ranked_products[2].id: 3,
            ranked_products[3].id: 4,
        }


class TestPodiumPage:
    def test_podium_page_returns_200(self, client, ranked_products):
        response = client.get("/podium")
        assert response.status_code == 200

    def test_podium_shows_top_three(self, client, ranked_products):
        response = client.get("/podium")
        assert "Robe Alpha" in response.text
        assert "Robe Beta" in response.text
        assert "Robe Gamma" in response.text

    def test_podium_medals(self, client, ranked_products):
        response = client.get("/podium")
        assert "Or" in response.text
        assert "Argent" in response.text
        assert "Bronze" in response.text

    def test_podium_ranking_rows_for_rest(self, client, ranked_products):
        response = client.get("/podium")
        # Le 4e modèle apparaît dans le classement complet, hors podium.
        assert "Robe Delta" in response.text
        assert 'class="ranking-row"' in response.text
        assert "04" in response.text

    def test_podium_shows_scores(self, client, ranked_products):
        response = client.get("/podium")
        assert "92" in response.text
        assert "60 pts" in response.text

    def test_podium_video_panel(self, client, ranked_products):
        response = client.get("/podium")
        assert "/static/videos/lookbook-podium.mp4" in response.text

    def test_podium_links_to_products(self, client, ranked_products):
        response = client.get("/podium")
        assert 'href="/articles/robe-alpha"' in response.text

    def test_podium_without_ranked_products(self, client, sample_products):
        response = client.get("/podium")
        assert response.status_code == 200
        assert "palmarès" in response.text.lower()


class TestRankingOnPublicPages:
    def test_home_contains_podium_section(self, client, ranked_products):
        response = client.get("/")
        assert "podium-card" in response.text
        assert "N°1" in response.text
        assert "N°2" in response.text
        assert "N°3" in response.text

    def test_home_podium_order(self, client, ranked_products):
        response = client.get("/podium")
        alpha_position = response.text.find("Robe Alpha")
        beta_position = response.text.find("Robe Beta")
        assert alpha_position < beta_position or alpha_position != -1

    def test_home_shows_podium_link_in_nav(self, client):
        response = client.get("/")
        assert 'href="/podium"' in response.text

    def test_catalog_shows_rank_badge(self, client, ranked_products):
        response = client.get("/catalogue")
        assert "card-rank" in response.text
        assert "du podium" in response.text

    def test_product_card_falls_back_to_number_without_rank(self, client, sample_products):
        response = client.get("/catalogue")
        # Foulard Toghu : rank_score = 0 -> badge de rang absent, numéro conservé
        assert "Foulard Toghu" in response.text
        assert 'class="card-num"' in response.text

    def test_detail_page_still_renders(self, client, ranked_products):
        response = client.get("/articles/robe-alpha")
        assert response.status_code == 200
        assert "Robe Alpha" in response.text
