"""Routes produits : catalogue, fiches détaillées, catégories (TPR §12.1)."""

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from app.config import DEFAULT_CURRENCY, WHATSAPP_NUMBER
from app.database import get_db
from app.services import (
    build_rank_map,
    get_active_categories,
    get_product_by_slug,
    get_products_by_category,
    get_ranked_products,
    get_related_products,
    get_visible_products,
)
from app.templating import render
from app.utils import build_product_absolute_url, build_whatsapp_link, whatsapp_message_for_product

router = APIRouter()


@router.get("/catalogue")
def catalog(
    request: Request,
    q: str | None = Query(default=None, max_length=100, description="Recherche"),
    db: Session = Depends(get_db),
):
    """Catalogue complet avec recherche facultative (DPR §10.2)."""
    products = get_visible_products(db, search=q)
    rank_map = build_rank_map(get_ranked_products(db))
    return render(
        request,
        "catalog.html",
        {
            "categories": get_active_categories(db),
            "products": products,
            "rank_map": rank_map,
            "search_query": (q or "").strip(),
            "total_count": len(products),
        },
    )


@router.get("/articles/{slug}")
def product_detail(request: Request, slug: str, db: Session = Depends(get_db)):
    """Fiche détaillée d'une création (DPR §10.3)."""
    product = get_product_by_slug(db, slug)
    if product is None:
        raise HTTPException(status_code=404, detail="Article introuvable")

    related = get_related_products(db, product)
    rank_map = build_rank_map(get_ranked_products(db))
    # v4.1 : le message WhatsApp embarque toujours le lien absolu vers la
    # fiche — l'atelier sait immédiatement quelle pièce le client regarde.
    product_url = build_product_absolute_url(request, product.slug)
    whatsapp_message = whatsapp_message_for_product(product.name, product_url)
    whatsapp_link = build_whatsapp_link(WHATSAPP_NUMBER, whatsapp_message)
    return render(
        request,
        "product_detail.html",
        {
            "categories": get_active_categories(db),
            "product": product,
            "related_products": related,
            "rank_map": rank_map,
            "whatsapp_link": whatsapp_link,
            "whatsapp_message": whatsapp_message,
        },
    )


@router.get("/categorie/{slug}")
def category_page(
    request: Request,
    slug: str,
    q: str | None = Query(default=None, max_length=100, description="Recherche"),
    db: Session = Depends(get_db),
):
    """Articles d'une catégorie (TPR §12.1)."""
    category, products = get_products_by_category(db, slug, search=q)
    if category is None:
        raise HTTPException(status_code=404, detail="Catégorie introuvable")
    return render(
        request,
        "catalog.html",
        {
            "categories": get_active_categories(db),
            "products": products,
            "rank_map": build_rank_map(get_ranked_products(db)),
            "current_category": category,
            "search_query": (q or "").strip(),
            "total_count": len(products),
        },
    )
