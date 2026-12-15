"""Tests fonctionnels des pages publiques via TestClient (TPR §19.3).

Couvre : accueil, catalogue, recherche, fiches produits, catégories,
atelier, contact, liens WhatsApp, santé et gestion des erreurs.
"""

from urllib.parse import unquote, urlparse


def _extract_text_param(whatsapp_url: str) -> str:
    return unquote(urlparse(whatsapp_url).query.split("text=")[1])


class TestHomePage:
    def test_home_returns_200(self, client, sample_products):
        response = client.get("/")
        assert response.status_code == 200

    def test_home_contains_brand(self, client):
        response = client.get("/")
        assert "AsYouWant" in response.text

    def test_home_lists_visible_products(self, client, sample_products):
        response = client.get("/")
        assert "Robe Kumba" in response.text
        assert "Foulard Toghu" in response.text

    def test_home_hides_inactive_and_archived(self, client, sample_products):
        response = client.get("/")
        assert "Robe Archivée" not in response.text
        assert "Robe Désactivée" not in response.text

    def test_home_contains_catalogue_link(self, client):
        response = client.get("/")
        assert 'href="/catalogue"' in response.text

    def test_home_contains_whatsapp_link(self, client, sample_products):
        response = client.get("/")
        assert "https://wa.me/237600000000" in response.text

    def test_home_has_product_images(self, client, sample_products):
        response = client.get("/")
        assert "/static/images/products/robe-kumba-1.jpg" in response.text

    def test_home_footer_and_categories(self, client, sample_categories):
        response = client.get("/")
        assert 'href="/categorie/robes"' in response.text
        assert 'href="/categorie/accessoires"' in response.text


class TestCatalog:
    def test_catalog_returns_200(self, client, sample_products):
        response = client.get("/catalogue")
        assert response.status_code == 200

    def test_catalog_lists_all_visible_products(self, client, sample_products):
        response = client.get("/catalogue")
        for slug in ("robe-kumba", "robe-edea", "foulard-toghu"):
            assert f"/articles/{slug}" in response.text

    def test_catalog_hides_hidden_products(self, client, sample_products):
        response = client.get("/catalogue")
        assert "Robe Archivée" not in response.text

    def test_catalog_search(self, client, sample_products):
        response = client.get("/catalogue", params={"q": "toghu"})
        assert "Foulard Toghu" in response.text
        assert "Robe Kumba" not in response.text

    def test_catalog_search_no_result(self, client, sample_products):
        response = client.get("/catalogue", params={"q": "zzzz"})
        assert response.status_code == 200
        assert "Aucun article trouvé" in response.text

    def test_catalog_search_placeholder_preserved(self, client, sample_products):
        response = client.get("/catalogue", params={"q": "toghu"})
        assert 'value="toghu"' in response.text

    def test_catalog_counts_visible_products(self, client, sample_products):
        response = client.get("/catalogue")
        assert "3 pièces disponibles" in response.text


class TestProductDetail:
    def test_detail_returns_200(self, client, sample_products):
        response = client.get("/articles/robe-kumba")
        assert response.status_code == 200

    def test_detail_shows_information(self, client, sample_products):
        response = client.get("/articles/robe-kumba")
        assert "Robe Kumba" in response.text
        assert "35 000 FCFA" in response.text
        assert "Disponible" in response.text
        assert "Robes" in response.text  # catégorie

    def test_detail_price_on_demand(self, client, sample_products):
        response = client.get("/articles/robe-edea")
        assert "Prix sur demande" in response.text
        assert "Sur commande" in response.text

    def test_detail_whatsapp_link_contains_product_name(self, client, sample_products):
        response = client.get("/articles/robe-kumba")
        assert 'href="https://wa.me/237600000000?text=' in response.text
        # Un des liens wa.me de la page doit porter le message dédié au produit.
        import re

        links = re.findall(r'href="(https://wa\.me/237600000000\?text=[^"]+)"', response.text)
        assert links, "au moins un lien WhatsApp doit être présent"
        decoded_messages = [_extract_text_param(link) for link in links]
        product_message = next(
            (message for message in decoded_messages if "Robe Kumba" in message), None
        )
        assert product_message is not None, (
            f"le message dédié au produit doit figurer parmi : {decoded_messages}"
        )
        assert "prix" in product_message and "disponibilité" in product_message

    def test_detail_whatsapp_message_includes_product_url(self, client, sample_products):
        """v4.1 : le message WhatsApp reçu par l'atelier contient toujours
        le lien absolu vers la fiche du modèle sélectionné."""
        import re

        response = client.get("/articles/robe-kumba")
        links = re.findall(r'href="(https://wa\.me/237600000000\?text=[^"]+)"', response.text)
        assert links, "au moins un lien WhatsApp doit être présent"
        decoded_messages = [_extract_text_param(link) for link in links]
        product_message = next(
            (message for message in decoded_messages if "Robe Kumba" in message), None
        )
        assert product_message is not None
        assert "http://testserver/articles/robe-kumba" in product_message

    def test_detail_gallery_thumbnails(self, client, sample_products):
        response = client.get("/articles/robe-kumba")
        assert "thumbnail" in response.text
        assert "/static/images/products/robe-kumba-2.jpg" in response.text

    def test_detail_related_products(self, client, sample_products):
        response = client.get("/articles/robe-kumba")
        assert "Vous aimerez aussi" in response.text
        assert "/articles/robe-edea" in response.text

    def test_detail_unknown_slug_is_404(self, client, sample_products):
        response = client.get("/articles/inexistant")
        assert response.status_code == 404

    def test_detail_hidden_product_is_404(self, client, sample_products):
        assert client.get("/articles/robe-archived").status_code == 404
        assert client.get("/articles/robe-desactivee").status_code == 404

    def test_detail_breadcrumb(self, client, sample_products):
        response = client.get("/articles/robe-kumba")
        assert 'href="/categorie/robes"' in response.text


class TestCategoryPage:
    def test_category_returns_200(self, client, sample_products):
        response = client.get("/categorie/robes")
        assert response.status_code == 200
        assert "Robes" in response.text

    def test_category_lists_only_its_products(self, client, sample_products):
        response = client.get("/categorie/robes")
        assert "Robe Kumba" in response.text
        assert "Foulard Toghu" not in response.text

    def test_category_search(self, client, sample_products):
        response = client.get("/categorie/robes", params={"q": "kumba"})
        assert "Robe Kumba" in response.text
        assert "Robe Édéa" not in response.text

    def test_category_with_search_no_result(self, client, sample_products):
        response = client.get("/categorie/robes", params={"q": "zzzz"})
        assert response.status_code == 200
        assert "Aucun article trouvé" in response.text

    def test_unknown_category_is_404(self, client):
        response = client.get("/categorie/inconnue")
        assert response.status_code == 404


class TestStaticPages:
    def test_about_page(self, client):
        response = client.get("/atelier")
        assert response.status_code == 200
        assert "savoir-faire" in response.text.lower()

    def test_contact_page(self, client):
        response = client.get("/contact")
        assert response.status_code == 200
        assert "+237 6 00 00 00 00" in response.text
        assert "contact@asyouwant.cm" in response.text

    def test_contact_page_whatsapp_form(self, client):
        response = client.get("/contact")
        assert 'id="whatsapp-form"' in response.text
        assert 'data-whatsapp-number="237600000000"' in response.text


class TestHealthEndpoint:
    def test_health_json(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        payload = response.json()
        assert payload["status"] == "ok"
        assert payload["database"] == "connected"
        assert payload["app_version"] == "1.0.0"


class TestErrorPages:
    def test_unknown_route_renders_404_page(self, client):
        response = client.get("/route-inexistante")
        assert response.status_code == 404
        assert "404" in response.text
        assert "déserté" in response.text

    def test_404_page_links(self, client):
        response = client.get("/route-inexistante")
        assert 'href="/catalogue"' in response.text
        assert 'href="/"' in response.text


class TestStaticFiles:
    def test_css_served(self, client):
        response = client.get("/static/css/styles.css")
        assert response.status_code == 200
        assert "--gold" in response.text

    def test_js_served(self, client):
        response = client.get("/static/js/main.js")
        assert response.status_code == 200
        assert "whatsapp-form" in response.text

    def test_image_served(self, client):
        response = client.get("/static/images/products/robe-kumba-1.jpg")
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("image/")
        assert len(response.content) > 0


class TestSecurityHeaders:
    def test_security_headers_present(self, client):
        response = client.get("/")
        assert response.headers["X-Content-Type-Options"] == "nosniff"
        assert response.headers["X-Frame-Options"] == "SAMEORIGIN"
        assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"


class TestTemplateDetails:
    def test_price_filter_used_in_cards(self, client, sample_products):
        response = client.get("/catalogue")
        assert "35 000 FCFA" in response.text

    def test_status_label_used(self, client, sample_products):
        response = client.get("/catalogue")
        assert "Sur commande" in response.text

    def test_whatsapp_float_button(self, client):
        response = client.get("/")
        assert 'aria-label="Discuter sur WhatsApp"' in response.text

    def test_page_title_set(self, client, sample_products):
        response = client.get("/articles/robe-kumba")
        assert "<title>Robe Kumba — AsYouWant</title>" in response.text

    def test_images_have_alt_text(self, client, sample_products):
        response = client.get("/catalogue")
        assert 'alt="Robe Kumba vue de face"' in response.text

    def test_current_year_in_footer(self, client):
        response = client.get("/")
        assert 'id="current-year"' in response.text
