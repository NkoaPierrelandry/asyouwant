"""Tests unitaires et fonctionnels des témoignages (v4).

Couvre : modèle, services (publication, statistiques), affichage public
(accueil, contact) et masquage des témoignages non publiés.
"""

import pytest

from app.services import (
    count_published_testimonials,
    get_published_testimonials,
    get_testimonial_stats,
)


@pytest.fixture()
def testimonials(db_session):
    """Deux témoignages publiés et un en attente."""
    from app.models import Testimonial

    published_1 = Testimonial(
        author_name="Marlyse Ngo Bassong",
        author_role="Cliente — Douala",
        quote="La coupe est parfaite et le wax magnifique.",
        rating=5,
        is_published=True,
        position=1,
    )
    published_2 = Testimonial(
        author_name="Serge Kamdem",
        author_role="Client — Bafoussam",
        quote="Suivi impeccable sur WhatsApp.",
        rating=4,
        is_published=True,
        position=2,
    )
    pending = Testimonial(
        author_name="Cliente en attente",
        author_role="Témoignage soumis",
        quote="À modérer avant publication.",
        rating=5,
        is_published=False,
        position=0,
    )
    db_session.add_all([published_1, published_2, pending])
    db_session.commit()
    return {"published_1": published_1, "published_2": published_2, "pending": pending}


class TestTestimonialServices:
    def test_published_only(self, db_session, testimonials):
        names = [t.author_name for t in get_published_testimonials(db_session)]
        assert "Marlyse Ngo Bassong" in names
        assert "Cliente en attente" not in names

    def test_published_ordered_by_position(self, db_session, testimonials):
        names = [t.author_name for t in get_published_testimonials(db_session)]
        assert names == ["Marlyse Ngo Bassong", "Serge Kamdem"]

    def test_published_limit(self, db_session, testimonials):
        assert len(get_published_testimonials(db_session, limit=1)) == 1

    def test_stats(self, db_session, testimonials):
        stats = get_testimonial_stats(db_session)
        assert stats["count"] == 2
        assert stats["average"] == 4.5

    def test_count_published(self, db_session, testimonials):
        assert count_published_testimonials(db_session) == 2

    def test_initials_property(self, db_session, testimonials):
        assert testimonials["published_1"].initials == "MB"
        assert testimonials["published_2"].initials == "SK"

    def test_rating_constraint(self, db_session):
        from sqlalchemy.exc import IntegrityError

        from app.models import Testimonial

        bad = Testimonial(author_name="X", quote="Y", rating=9, is_published=True)
        db_session.add(bad)
        with pytest.raises(IntegrityError):
            db_session.commit()


class TestTestimonialsOnPages:
    def test_home_shows_testimonials_section(self, client, testimonials):
        response = client.get("/")
        assert "testimonials-track" in response.text
        assert "Marlyse Ngo Bassong" in response.text
        assert "Serge Kamdem" in response.text

    def test_home_hides_pending_testimonials(self, client, testimonials):
        response = client.get("/")
        assert "À modérer avant publication" not in response.text

    def test_home_shows_average_rating(self, client, testimonials):
        response = client.get("/")
        assert "4,5" in response.text or "4.5" in response.text

    def test_contact_shows_three_testimonials(self, client, testimonials):
        response = client.get("/contact")
        assert "testimonial-grid" in response.text
        assert "Marlyse Ngo Bassong" in response.text

    def test_contact_without_testimonials(self, client):
        response = client.get("/contact")
        assert response.status_code == 200
        assert "testimonial-grid" not in response.text

    def test_home_without_testimonials(self, client):
        response = client.get("/")
        assert response.status_code == 200
        assert "testimonials-track" not in response.text
