"""Tests unitaires des utilitaires métier (TPR §19.1).

Vérifie : génération des slugs, validation des prix, règles de
disponibilité et construction des liens WhatsApp.
"""

from decimal import Decimal

import pytest

from app.utils import (
    ALLOWED_STATUSES,
    build_product_absolute_url,
    build_whatsapp_link,
    clean_whatsapp_number,
    format_price,
    is_price_valid,
    is_status_allowed,
    slugify,
    status_label,
    whatsapp_message_for_product,
    WHATSAPP_DEFAULT_MESSAGE,
)


class TestSlugify:
    def test_basic(self):
        assert slugify("Robe Kumba") == "robe-kumba"

    def test_french_accents_removed(self):
        assert slugify("Robe Édéa") == "robe-edea"
        assert slugify("Chemises & Hauts") == "chemises-hauts"

    def test_mixed_case_and_punctuation(self):
        assert slugify("  Ensemble — Douala  ") == "ensemble-douala"

    def test_multiple_separators_collapsed(self):
        assert slugify("a   b///c___d") == "a-b-c-d"

    def test_empty_string(self):
        assert slugify("") == ""

    def test_non_ascii_only(self):
        assert slugify("★★★") == ""

    def test_slug_is_url_safe(self):
        slug = slugify("Foulard Toghu « royal »")
        assert "/" not in slug
        assert " " not in slug


class TestCleanWhatsappNumber:
    def test_digits_only(self):
        assert clean_whatsapp_number("237600000000") == "237600000000"

    def test_plus_and_spaces_removed(self):
        assert clean_whatsapp_number("+237 690 12 34 56") == "237690123456"

    def test_dashes_and_parentheses_removed(self):
        assert clean_whatsapp_number("(+237) 690-12-34-56") == "237690123456"

    def test_too_short_raises(self):
        with pytest.raises(ValueError):
            clean_whatsapp_number("12345")

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            clean_whatsapp_number("")

    def test_too_long_raises(self):
        with pytest.raises(ValueError):
            clean_whatsapp_number("1" * 16)


class TestBuildWhatsappLink:
    def test_link_format(self):
        link = build_whatsapp_link("+237 690 123 456", "Bonjour")
        assert link == "https://wa.me/237690123456?text=Bonjour"

    def test_message_is_url_encoded(self):
        link = build_whatsapp_link("237600000000", "Robe Édéa & prix ?")
        assert "wa.me/237600000000" in link
        # Les caractères spéciaux sont encodés pour une URL (TPR §15.1).
        assert "&" not in link.split("text=")[1]
        assert "%3F" in link  # « ? » encodé

    def test_accents_encoded(self):
        link = build_whatsapp_link("237600000000", "Édéa")
        assert "text=%C3%89d%C3%A9a" in link

    def test_invalid_number_raises(self):
        with pytest.raises(ValueError):
            build_whatsapp_link("abc", "Bonjour")


class TestWhatsappMessages:
    def test_default_message(self):
        assert "Bonjour" in WHATSAPP_DEFAULT_MESSAGE
        assert "disponibilité" in WHATSAPP_DEFAULT_MESSAGE

    def test_product_message_includes_name(self):
        message = whatsapp_message_for_product("Robe Kumba")
        assert "Robe Kumba" in message
        assert "prix" in message and "disponibilité" in message

    def test_product_message_without_url_has_no_link_suffix(self):
        message = whatsapp_message_for_product("Robe Kumba")
        assert "Voici le lien" not in message

    def test_product_message_with_url_includes_link(self):
        message = whatsapp_message_for_product(
            "Robe Kumba", "https://asyouwant.cm/articles/robe-kumba"
        )
        assert "Robe Kumba" in message
        assert "https://asyouwant.cm/articles/robe-kumba" in message
        assert "Voici le lien de la pièce" in message


class TestBuildProductAbsoluteUrl:
    def test_from_request_object(self):
        class FakeRequest:
            base_url = "http://testserver/"

        assert (
            build_product_absolute_url(FakeRequest(), "robe-kumba")
            == "http://testserver/articles/robe-kumba"
        )

    def test_from_base_url_string(self):
        assert (
            build_product_absolute_url("https://mon-atelier.cm/", "ensemble-bamenda")
            == "https://mon-atelier.cm/articles/ensemble-bamenda"
        )

    def test_none_input_returns_none(self):
        assert build_product_absolute_url(None, "robe-kumba") is None


class TestPriceRules:
    def test_none_is_valid(self):
        assert is_price_valid(None) is True

    def test_zero_is_valid(self):
        assert is_price_valid(Decimal("0")) is True

    def test_positive_is_valid(self):
        assert is_price_valid(Decimal("35000")) is True

    def test_negative_is_invalid(self):
        assert is_price_valid(Decimal("-1")) is False

    def test_format_price_none(self):
        assert format_price(None) == "Prix sur demande"

    def test_format_price_whole_fcfa(self):
        assert format_price(Decimal("35000"), "XAF") == "35 000 FCFA"

    def test_format_price_thousands_separator(self):
        assert format_price(Decimal("1250000"), "XAF") == "1 250 000 FCFA"

    def test_format_price_decimals(self):
        assert format_price(Decimal("1250.5"), "EUR") == "1 250,50 €"

    def test_format_price_negative_raises(self):
        with pytest.raises(ValueError):
            format_price(Decimal("-5"), "XAF")

    def test_format_price_unknown_currency_kept(self):
        assert format_price(Decimal("10"), "GBP") == "10 GBP"


class TestStatusRules:
    def test_allowed_statuses(self):
        assert set(ALLOWED_STATUSES) == {"available", "made_to_order", "archived"}

    def test_is_status_allowed(self):
        assert is_status_allowed("available")
        assert is_status_allowed("made_to_order")
        assert not is_status_allowed("sold")

    def test_status_label(self):
        assert status_label("available") == "Disponible"
        assert status_label("made_to_order") == "Sur commande"
        assert status_label("archived") == "Archivé"

    def test_unknown_status_label_falls_back(self):
        assert status_label("unexpected") == "unexpected"
