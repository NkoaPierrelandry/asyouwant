"""Routes de pages : accueil, podium, présentation de l'atelier, contact, santé.

Le traitement des données reste léger ici : les requêtes SQLAlchemy sont
simples et les règles métier vivent dans app.utils et app.services.
"""

from fastapi import APIRouter, Depends, Request
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import config
from app.database import get_db
from app.services import (
    build_rank_map,
    count_visible_products,
    get_active_categories,
    get_featured_products,
    get_product_by_slug,
    get_published_testimonials,
    get_ranked_products,
    get_testimonial_stats,
    get_visible_products,
)
from app.templating import render

router = APIRouter()


@router.get("/")
def home(request: Request, db: Session = Depends(get_db)):
    """Page d'accueil : podium, nouveautés, vidéo, témoignages (DPR §10.1 + v4)."""
    categories = get_active_categories(db)
    ranked_products = get_ranked_products(db, limit=8)
    rank_map = build_rank_map(ranked_products)
    featured = get_featured_products(db, limit=4)
    new_arrivals = get_visible_products(db, limit=8)
    testimonials = get_published_testimonials(db, limit=6)
    testimonial_stats = get_testimonial_stats(db)
    return render(
        request,
        "index.html",
        {
            "categories": categories,
            "featured_products": featured,
            "new_products": new_arrivals,
            "ranked_products": ranked_products,
            "rank_map": rank_map,
            "testimonials": testimonials,
            "testimonial_stats": testimonial_stats,
            "catalog_count": count_visible_products(db),
        },
    )


@router.get("/podium")
def podium(request: Request, db: Session = Depends(get_db)):
    """Palmarès des meilleurs modèles : podium Top 3 + classement complet (v4)."""
    ranked_products = get_ranked_products(db)
    rank_map = build_rank_map(ranked_products)
    # Pièces hors classement : la section « Les autres créations » ne
    # s'affiche que si elle a réellement du contenu (v6 : plus de section vide).
    ranked_ids = set(rank_map.keys())
    other_products = [
        product for product in get_visible_products(db)
        if product.id not in ranked_ids
    ]
    return render(
        request,
        "podium.html",
        {
            "categories": get_active_categories(db),
            "ranked_products": ranked_products,
            "rank_map": rank_map,
            "catalog_products": get_visible_products(db),
            "other_products": other_products,
        },
    )


@router.get("/atelier")
def about(request: Request, db: Session = Depends(get_db)):
    """Présentation de l'atelier : histoire, savoir-faire, vidéo (DPR §10.4)."""
    return render(request, "about.html", {"categories": get_active_categories(db)})


@router.get("/contact")
def contact(request: Request, db: Session = Depends(get_db)):
    """Page de contact avec liens WhatsApp préremplis (DPR §10.5)."""
    testimonials = get_published_testimonials(db, limit=3)
    return render(
        request,
        "contact.html",
        {
            "categories": get_active_categories(db),
            "testimonials": testimonials,
        },
    )


@router.get("/health")
def health(db: Session = Depends(get_db)):
    """Vérification technique de l'application et de la base (TPR §12.1)."""
    try:
        db.execute(text("SELECT 1"))
        database_status = "connected"
    except Exception:  # noqa: BLE001 — la santé ne doit jamais lever d'exception
        database_status = "error"
    return {
        "status": "ok",
        "database": database_status,
        "app_version": "1.0.0",
    }
