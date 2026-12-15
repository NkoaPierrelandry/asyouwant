"""Modèles ORM représentant les tables PostgreSQL (TPR §9-10)."""

from app.models.category import Category
from app.models.product import Product, ProductImage
from app.models.testimonial import Testimonial

__all__ = ["Category", "Product", "ProductImage", "Testimonial"]
