"""Service métier : requêtes SQLAlchemy réutilisables.

Centralise l'accès aux données pour garder les routes lisibles et le code
testable (TPR §11.1 : « les routes ne devront pas contenir inutilement toutes
les opérations de traitement et d'accès aux données »).
"""

from decimal import Decimal

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models import Category, Product, ProductImage, Testimonial
from app.utils import STATUS_ARCHIVED


def _visible_products_query(ordered: bool = True) -> Select:
    """Base commune : produits actifs et non archivés.

    ``ordered=False`` fournit la base sans tri, pour que l'appelant
    impose son propre ordre (classement du podium, par exemple).
    """
    query = (
        select(Product)
        .where(Product.is_active.is_(True))
        .where(Product.status != STATUS_ARCHIVED)
    )
    if ordered:
        query = query.order_by(Product.created_at.desc(), Product.id.desc())
    return query


def get_ranked_products(db: Session, limit: int | None = None) -> list[Product]:
    """Produits visibles classés au podium (rank_score > 0), du meilleur au suivant.

    Le classement suit le score décroissant puis la date de création ;
    alimente la page « Podium » et les badges « N°… » du site.
    """
    query = (
        _visible_products_query(ordered=False)
        .where(Product.rank_score > 0)
        .order_by(Product.rank_score.desc(), Product.created_at.desc(), Product.id.desc())
    )
    if limit:
        query = query.limit(limit)
    return list(db.scalars(query).all())


def get_top_ranked_products(db: Session, limit: int = 3) -> list[Product]:
    """Meilleurs modèles classés : podium de l'accueil."""
    return get_ranked_products(db, limit=limit)


def build_rank_map(ranked_products: list[Product]) -> dict[int, int]:
    """Associe l'id d'un produit à sa position dans le classement (1 = premier)."""
    return {product.id: position for position, product in enumerate(ranked_products, start=1)}


def get_published_testimonials(db: Session, limit: int | None = None) -> list[Testimonial]:
    """Témoignages publiés, ordonnés par position puis date."""
    query = (
        select(Testimonial)
        .where(Testimonial.is_published.is_(True))
        .order_by(Testimonial.position.asc(), Testimonial.created_at.desc())
    )
    if limit:
        query = query.limit(limit)
    return list(db.scalars(query).all())


def get_all_testimonials(db: Session) -> list[Testimonial]:
    """Tous les témoignages (espace d'administration)."""
    return list(
        db.scalars(
            select(Testimonial).order_by(
                Testimonial.is_published.desc(), Testimonial.position.asc()
            )
        ).all()
    )


def get_testimonial_by_id(db: Session, testimonial_id: int) -> Testimonial | None:
    """Témoignage par identifiant, ou None."""
    return db.get(Testimonial, testimonial_id)


def get_testimonial_stats(db: Session) -> dict:
    """Agrégats des témoignages publiés : nombre et note moyenne."""
    rows = db.execute(
        select(
            func.count(Testimonial.id),
            func.coalesce(func.avg(Testimonial.rating), 0.0),
        ).where(Testimonial.is_published.is_(True))
    ).one()
    count = int(rows[0] or 0)
    average = round(float(rows[1] or 0.0), 1)
    return {"count": count, "average": average}


def count_published_testimonials(db: Session) -> int:
    """Nombre de témoignages publiés (indicateur d'administration)."""
    return int(
        db.scalar(
            select(func.count()).select_from(Testimonial).where(
                Testimonial.is_published.is_(True)
            )
        )
        or 0
    )


def get_active_categories(db: Session) -> list[Category]:
    """Catégories triées par nom (utilisées pour la navigation)."""
    return list(
        db.scalars(select(Category).order_by(Category.name)).all()
    )


def get_visible_products(
    db: Session,
    limit: int | None = None,
    search: str | None = None,
) -> list[Product]:
    """Produits visibles dans le catalogue, avec recherche optionnelle."""
    query = _visible_products_query()
    if search:
        pattern = f"%{search.strip()}%"
        query = query.join(Category, Product.category_id == Category.id, isouter=True).where(
            Product.name.ilike(pattern)
            | Product.description.ilike(pattern)
            | Category.name.ilike(pattern)
        )
    if limit:
        query = query.limit(limit)
    return list(db.scalars(query).all())


def get_featured_products(db: Session, limit: int = 4) -> list[Product]:
    """Produits mis en avant (is_featured), visibles uniquement."""
    query = _visible_products_query().where(Product.is_featured.is_(True)).limit(limit)
    return list(db.scalars(query).all())


def get_products_by_category(
    db: Session,
    category_slug: str,
    search: str | None = None,
) -> tuple[Category | None, list[Product]]:
    """Catégorie par slug et ses produits visibles."""
    category = db.scalars(
        select(Category).where(Category.slug == category_slug)
    ).first()
    if category is None:
        return None, []
    query = _visible_products_query().where(Product.category_id == category.id)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.where(Product.name.ilike(pattern) | Product.description.ilike(pattern))
    return category, list(db.scalars(query).all())


def get_product_by_slug(db: Session, slug: str) -> Product | None:
    """Fiche produit visible par slug ; retourne None si absente/invisible."""
    return db.scalars(
        _visible_products_query().where(Product.slug == slug)
    ).first()


def get_related_products(db: Session, product: Product, limit: int = 4) -> list[Product]:
    """Autres produits visibles de la même catégorie."""
    if product.category_id is None:
        return []
    query = (
        _visible_products_query()
        .where(Product.category_id == product.category_id)
        .where(Product.id != product.id)
        .limit(limit)
    )
    return list(db.scalars(query).all())


def count_visible_products(db: Session) -> int:
    """Nombre total de produits visibles (indicateur catalogue)."""
    query = select(func.count()).select_from(Product).where(
        Product.is_active.is_(True), Product.status != STATUS_ARCHIVED
    )
    return int(db.scalar(query) or 0)


def add_product_image(
    db: Session,
    product: Product,
    image_path: str,
    alt_text: str | None = None,
    position: int = 0,
    is_primary: bool = False,
) -> ProductImage:
    """Associe une photographie à un produit (usage seed / futur admin)."""
    image = ProductImage(
        product_id=product.id,
        image_path=image_path,
        alt_text=alt_text,
        position=position,
        is_primary=is_primary,
    )
    db.add(image)
    return image
