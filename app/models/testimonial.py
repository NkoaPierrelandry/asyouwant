"""Modèle Testimonial — table ``testimonials`` (v4 : témoignages clients).

Règles de gestion :
- un témoignage doit porter un auteur et une citation ;
- la note est comprise entre 1 et 5 étoiles ;
- seul un témoignage publié apparaît sur le site public ;
- l'ordre d'affichage suit ``position`` croissant puis date décroissante.
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Testimonial(Base):
    """Témoignage client publié après modération."""

    __tablename__ = "testimonials"
    __table_args__ = (
        CheckConstraint("rating >= 1 AND rating <= 5", name="ck_testimonials_rating"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    author_name: Mapped[str] = mapped_column(String(120), nullable=False)
    author_role: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    quote: Mapped[str] = mapped_column(Text, nullable=False)
    rating: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )

    @property
    def initials(self) -> str:
        """Initiales de l'auteur pour l'avatar typographique."""
        parts = [part for part in self.author_name.strip().split() if part]
        if not parts:
            return "?"
        if len(parts) == 1:
            return parts[0][:2].upper()
        return (parts[0][0] + parts[-1][0]).upper()

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Testimonial id={self.id} author={self.author_name!r}>"
