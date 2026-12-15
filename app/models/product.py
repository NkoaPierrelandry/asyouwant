"""Modèles Product et ProductImage — tables ``products`` et ``product_images``.

Champs conformes au TPR §9.3 et §9.4. Règles de gestion (TPR §9.6) :
- un produit doit avoir un nom et un slug unique ;
- un prix fourni doit être positif ou nul (None = prix sur demande) ;
- un produit inactif ne doit pas apparaître dans le catalogue public ;
- les statuts sont limités aux valeurs définies dans app.utils.
"""

from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.utils import STATUS_AVAILABLE, ALLOWED_STATUSES


class Product(Base):
    """Vêtement présenté dans le catalogue."""

    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint("price IS NULL OR price >= 0", name="ck_products_price_positive"),
        CheckConstraint(
            f"status IN ({', '.join(repr(s) for s in ALLOWED_STATUSES)})",
            name="ck_products_status_allowed",
        ),
        CheckConstraint("rank_score >= 0 AND rank_score <= 100", name="ck_products_rank_score"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    slug: Mapped[str] = mapped_column(String(180), nullable=False, unique=True, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2), nullable=True)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="XAF")
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default=STATUS_AVAILABLE
    )
    is_featured: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    # Score de classement pour le podium des « meilleurs modèles » (0 = non classé).
    rank_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now(), onupdate=func.now()
    )

    category: Mapped[Optional["Category"]] = relationship(  # noqa: F821
        back_populates="products",
        lazy="joined",
    )
    images: Mapped[List["ProductImage"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
        order_by="ProductImage.position",
        lazy="selectin",
    )

    @property
    def primary_image(self) -> Optional["ProductImage"]:
        """Image principale, ou la première image, ou None."""
        for image in self.images:
            if image.is_primary:
                return image
        return self.images[0] if self.images else None

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Product id={self.id} name={self.name!r}>"


class ProductImage(Base):
    """Photographie associée à un produit."""

    __tablename__ = "product_images"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    image_path: Mapped[str] = mapped_column(String(255), nullable=False)
    alt_text: Mapped[str | None] = mapped_column(String(255), nullable=True)
    position: Mapped[int] = mapped_column(nullable=False, default=0)
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    product: Mapped["Product"] = relationship(back_populates="images")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<ProductImage id={self.id} product_id={self.product_id}>"
