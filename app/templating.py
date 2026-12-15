"""Aide au rendu Jinja2 : contexte commun à toutes les pages.

Évite les répétitions (TPR §13.3) : chaque page reçoit automatiquement
les catégories actives pour la navigation et les informations de contact.
"""

from pathlib import Path

from fastapi import Request
from fastapi.templating import Jinja2Templates
from jinja2 import pass_context

from app import config
from app.utils import (
    build_product_absolute_url,
    build_whatsapp_link,
    format_price,
    status_label,
    whatsapp_message_for_product,
    WHATSAPP_DEFAULT_MESSAGE,
)

TEMPLATES_DIR = Path(__file__).parent / "templates"

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# Filtres personnalisés disponibles dans tous les templates.
templates.env.filters["format_price"] = format_price
templates.env.filters["status_label"] = status_label


@pass_context
def _whatsapp_link_for_product(context, product) -> str:
    """Construit le lien WhatsApp prérempli pour un produit (TPR §15).

    v4.1 : le message embarque le lien absolu vers la fiche produit,
    reconstruit depuis la requête en cours. Sans requête (tests, rendus
    hors contexte), le message reste utilisable sans le lien.
    """
    request = context.get("request")
    product_url = build_product_absolute_url(request, product.slug) if request else None
    message = whatsapp_message_for_product(product.name, product_url)
    return build_whatsapp_link(config.WHATSAPP_NUMBER, message)


# Fonctions globales utilisables directement dans les templates.
templates.env.globals["whatsapp_link_for"] = _whatsapp_link_for_product


def render(
    request: Request,
    template_name: str,
    context: dict | None = None,
    status_code: int = 200,
):
    """Rend un template en injectant le contexte commun."""
    common = {
        "request": request,
        "csp_nonce": getattr(request.state, "csp_nonce", ""),
        "site_name": config.SITE_NAME,
        "whatsapp_number": config.WHATSAPP_NUMBER,
        "whatsapp_generic_link": build_whatsapp_link(
            config.WHATSAPP_NUMBER, WHATSAPP_DEFAULT_MESSAGE
        ),
        "contact_phone_display": config.CONTACT_PHONE_DISPLAY,
        "contact_email": config.CONTACT_EMAIL,
        "atelier_address": config.ATELIER_ADDRESS,
        "opening_hours": config.OPENING_HOURS,
        "categories": [],
    }
    if context:
        common.update(context)
    return templates.TemplateResponse(
        request, template_name, common, status_code=status_code
    )
