"""Routes HTTP publiques et administration (TPR §12)."""

from app.routes.pages import router as pages_router
from app.routes.products import router as products_router

__all__ = ["pages_router", "products_router"]
