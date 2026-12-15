"""Routes de l'espace d'administration (/admin) — v4.

Fonctionnalités :
- connexion / déconnexion (cookie signé HMAC + mot de passe .env) ;
- tableau de bord avec indicateurs (produits, catégories, témoignages) ;
- CRUD complet des produits : création, modification, suppression,
  bascules « actif » / « mis en avant », score de classement (podium),
  upload d'images, image principale ;
- CRUD des catégories ;
- CRUD des témoignages avec modération (publier / dépublier).

Sécurité : dépendance ``admin_guard`` sur toutes les routes sensibles,
jeton CSRF comparé au cookie de session pour chaque POST, validation
des fichiers téléversés (type image, taille, nom aléatoire).
Les messages utilisateur transitent par paramètres GET (patron PRG).
"""

import os
import re
import secrets
from decimal import Decimal, InvalidOperation
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from fastapi.responses import RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import admin_auth, config
from app.database import get_db
from app.models import Category, Product, ProductImage, Testimonial
from app.services import (
    count_visible_products,
    get_all_testimonials,
    get_active_categories,
    count_published_testimonials,
    get_testimonial_stats,
)
from app.templating import render
from app.utils import (
    ALLOWED_STATUSES,
    STATUS_AVAILABLE,
    slugify,
)

router = APIRouter(prefix="/admin", tags=["admin"])


class AdminAuthRequired(Exception):
    """Levée quand une page admin est demandée sans session valide."""


def _client_session_cookie(request: Request) -> str | None:
    return request.cookies.get(admin_auth.SESSION_COOKIE_NAME)


def admin_guard(request: Request) -> None:
    """Dépendance : exige une session admin valide, sinon redirige vers /admin/login."""
    if not admin_auth.verify_session(
        _client_session_cookie(request), config.SECRET_KEY
    ):
        raise AdminAuthRequired()


def csrf_checked(request: Request, form_token: str | None) -> bool:
    """Vérifie le jeton CSRF du formulaire contre le cookie de session."""
    return admin_auth.is_csrf_valid(_client_session_cookie(request), form_token)


def _redirect(message: str | None = None, error: str | None = None, to: str = "/admin"):
    """Redirection PRG avec message flash (ok ou erreur)."""
    url = to
    if message:
        url += ("&" if "?" in url else "?") + "ok=" + message
    elif error:
        url += ("&" if "?" in url else "?") + "err=" + error
    return RedirectResponse(url, status_code=303)


def _admin_context(request: Request, **extra) -> dict:
    """Contexte commun des pages admin : csrf, flash, chemin courant."""
    context = {
        "csrf_token": admin_auth.get_csrf_from_cookie(_client_session_cookie(request)) or "",
        "flash_ok": request.query_params.get("ok"),
        "flash_err": request.query_params.get("err"),
    }
    context.update(extra)
    return context


# ------------------------------------------------------------------
# Connexion / déconnexion
# ------------------------------------------------------------------


@router.get("/login")
def login_page(request: Request):
    if admin_auth.verify_session(_client_session_cookie(request), config.SECRET_KEY):
        return RedirectResponse("/admin", status_code=303)
    return render(request, "admin/login.html", {"error": None})


@router.post("/login")
# Note : CSRF volontairement omis ici (design, pas un oubli).
# Raison : pas de session avant login (impossible de générer un jeton),
# et login-CSRF inutile sur un panel mono-admin (un seul mot de passe).
def login_submit(request: Request, password: str = Form(default="")):
    # Protection brute-force : rate limiting in-memory par IP (voir admin_auth).
    client_ip = request.client.host if request.client else "unknown"
    if admin_auth.is_login_rate_limited(client_ip):
        return render(
            request,
            "admin/login.html",
            {"error": "Trop de tentatives. Réessayez dans 5 minutes."},
            status_code=429,
        )
    if not admin_auth.is_password_valid(password):
        admin_auth.record_login_failure(client_ip)
        return render(
            request,
            "admin/login.html",
            {"error": "Mot de passe incorrect. Réessayez."},
            status_code=401,
        )
    admin_auth.clear_login_attempts(client_ip)
    cookie_value, _csrf = admin_auth.create_session(config.SECRET_KEY)
    response = RedirectResponse("/admin", status_code=303)
    response.set_cookie(
        admin_auth.SESSION_COOKIE_NAME,
        cookie_value,
        max_age=config.ADMIN_SESSION_TTL,
        httponly=True,
        secure=(os.getenv("ENV") == "production"),
        samesite="lax",
        path="/admin",
    )
    return response


@router.get("/logout")
def logout():
    response = RedirectResponse("/admin/login", status_code=303)
    response.delete_cookie(admin_auth.SESSION_COOKIE_NAME, path="/admin")
    return response


# ------------------------------------------------------------------
# Tableau de bord
# ------------------------------------------------------------------


@router.get("")
def dashboard(
    request: Request,
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    total_products = int(db.scalar(select(func.count()).select_from(Product)) or 0)
    active_products = count_visible_products(db)
    featured_count = int(
        db.scalar(
            select(func.count())
            .select_from(Product)
            .where(Product.is_featured.is_(True))
        )
        or 0
    )
    ranked_count = int(
        db.scalar(
            select(func.count())
            .select_from(Product)
            .where(Product.rank_score > 0)
        )
        or 0
    )
    categories_count = int(db.scalar(select(func.count()).select_from(Category)) or 0)
    testimonials_all = get_all_testimonials(db)
    pending_testimonials = [t for t in testimonials_all if not t.is_published]
    testimonial_stats = get_testimonial_stats(db)
    recent_products = list(db.scalars(select(Product).order_by(Product.updated_at.desc()).limit(6)).all())

    return render(
        request,
        "admin/dashboard.html",
        _admin_context(
            request,
            total_products=total_products,
            active_products=active_products,
            featured_count=featured_count,
            ranked_count=ranked_count,
            categories_count=categories_count,
            testimonials_published=testimonial_stats["count"],
            testimonials_average=testimonial_stats["average"],
            pending_testimonials=pending_testimonials,
            recent_products=recent_products,
            testimonials_total=len(testimonials_all),
        ),
    )


# ------------------------------------------------------------------
# Produits
# ------------------------------------------------------------------


def _products_list_context(db: Session, search: str | None, status_filter: str | None) -> dict:
    query = select(Product).order_by(Product.updated_at.desc())
    if search:
        pattern = f"%{search.strip()}%"
        query = query.where(Product.name.ilike(pattern))
    if status_filter == "actif":
        query = query.where(Product.is_active.is_(True))
    elif status_filter == "inactif":
        query = query.where(Product.is_active.is_(False))
    elif status_filter == "archive":
        query = query.where(Product.status == "archived")
    products = list(db.scalars(query).all())
    return {"products": products, "search_query": search or "", "status_filter": status_filter or ""}


@router.get("/produits")
def products_list(
    request: Request,
    q: str | None = None,
    statut: str | None = None,
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    return render(
        request,
        "admin/products_list.html",
        _admin_context(request, **_products_list_context(db, q, statut)),
    )


def _product_form_context(
    request: Request,
    db: Session,
    product: Product | None = None,
    error: str | None = None,
    form_values: dict | None = None,
) -> dict:
    context = _admin_context(
        request,
        product=product,
        categories=get_active_categories(db),
        statuses=ALLOWED_STATUSES,
        error=error,
        form_values=form_values or {},
        next_rank=db.scalar(select(func.max(Product.rank_score))) or 0,
    )
    return context


def _unique_slug(db: Session, base_slug: str, product_id: int | None) -> str:
    """Slug unique : suffixe -2, -3… si déjà pris par un autre produit."""
    candidate = base_slug
    suffix = 2
    while True:
        existing = db.scalar(select(Product).where(Product.slug == candidate))
        if existing is None or existing.id == product_id:
            return candidate
        candidate = f"{base_slug}-{suffix}"
        suffix += 1


def _parse_price(raw: str | None) -> Decimal | None:
    """Analyse un prix saisi (« 35 000 », « 35000 », « 35000,50 ») ou None.

    Lève ValueError si un texte est fourni mais illisible : mieux vaut
    refuser la saisie que d'enregistrer silencieusement « sur demande ».
    """
    if raw is None or not raw.strip():
        return None
    cleaned = re.sub(r"[^0-9.,-]", "", raw.replace(" ", "")).replace(",", ".")
    if not cleaned or cleaned in {"-", "."} or cleaned.count(".") > 1:
        raise ValueError("prix illisible")
    try:
        price = Decimal(cleaned)
    except InvalidOperation:
        raise ValueError("prix invalide")
    if price < 0:
        raise ValueError("prix négatif")
    return price.quantize(Decimal("0.01"))


def _parse_rank(raw: str | None) -> int:
    try:
        value = int(raw) if raw and raw.strip() else 0
    except ValueError:
        return 0
    return max(0, min(100, value))


@router.get("/produits/nouveau")
def product_new(
    request: Request,
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    return render(request, "admin/product_form.html", _product_form_context(request, db))


@router.post("/produits/nouveau")
def product_create(
    request: Request,
    name: str = Form(default=""),
    category_id: str = Form(default=""),
    description: str = Form(default=""),
    price: str = Form(default=""),
    currency: str = Form(default="XAF"),
    status: str = Form(default=STATUS_AVAILABLE),
    is_featured: str = Form(default=""),
    is_active: str = Form(default=""),
    rank_score: str = Form(default="0"),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to="/admin/produits/nouveau")
    if not name.strip():
        return render(
            request,
            "admin/product_form.html",
            _product_form_context(request, db, error="Le nom du modèle est obligatoire."),
            status_code=400,
        )
    try:
        parsed_price = _parse_price(price)
    except ValueError:
        return render(
            request,
            "admin/product_form.html",
            _product_form_context(request, db, error="Le prix saisi n'est pas valide."),
            status_code=400,
        )
    if status not in ALLOWED_STATUSES:
        status = STATUS_AVAILABLE
    product = Product(
        name=name.strip(),
        slug=_unique_slug(db, slugify(name), None),
        description=description.strip() or None,
        price=parsed_price,
        currency=(currency or "XAF").strip()[:3].upper(),
        status=status,
        is_featured=bool(is_featured),
        is_active=bool(is_active),
        rank_score=_parse_rank(rank_score),
        category_id=int(category_id) if category_id.isdigit() else None,
    )
    db.add(product)
    db.commit()
    return _redirect(message=f"Modèle « {product.name} » créé.", to="/admin/produits")


@router.get("/produits/{product_id}/modifier")
def product_edit(
    request: Request,
    product_id: int,
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    product = db.get(Product, product_id)
    if product is None:
        return _redirect(error="Modèle introuvable.", to="/admin/produits")
    return render(request, "admin/product_form.html", _product_form_context(request, db, product=product))


@router.post("/produits/{product_id}/modifier")
def product_update(
    request: Request,
    product_id: int,
    name: str = Form(default=""),
    category_id: str = Form(default=""),
    description: str = Form(default=""),
    price: str = Form(default=""),
    currency: str = Form(default="XAF"),
    status: str = Form(default=STATUS_AVAILABLE),
    is_featured: str = Form(default=""),
    is_active: str = Form(default=""),
    rank_score: str = Form(default="0"),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to="/admin/produits")
    product = db.get(Product, product_id)
    if product is None:
        return _redirect(error="Modèle introuvable.", to="/admin/produits")
    if not name.strip():
        return render(
            request,
            "admin/product_form.html",
            _product_form_context(request, db, product=product, error="Le nom du modèle est obligatoire."),
            status_code=400,
        )
    try:
        parsed_price = _parse_price(price)
    except ValueError:
        return render(
            request,
            "admin/product_form.html",
            _product_form_context(request, db, product=product, error="Le prix saisi n'est pas valide."),
            status_code=400,
        )
    if status not in ALLOWED_STATUSES:
        status = product.status
    product.name = name.strip()
    product.slug = _unique_slug(db, slugify(name), product.id)
    product.description = description.strip() or None
    product.price = parsed_price
    product.currency = (currency or "XAF").strip()[:3].upper()
    product.status = status
    product.is_featured = bool(is_featured)
    product.is_active = bool(is_active)
    product.rank_score = _parse_rank(rank_score)
    product.category_id = int(category_id) if category_id.isdigit() else None
    db.commit()
    return _redirect(message=f"Modèle « {product.name} » enregistré.", to="/admin/produits")


@router.post("/produits/{product_id}/bascule")
def product_toggle(
    request: Request,
    product_id: int,
    champ: str = Form(default=""),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to="/admin/produits")
    product = db.get(Product, product_id)
    if product is None:
        return _redirect(error="Modèle introuvable.", to="/admin/produits")
    if champ == "actif":
        product.is_active = not product.is_active
        label = "visible" if product.is_active else "masqué"
    elif champ == "mis-en-avant":
        product.is_featured = not product.is_featured
        label = "mis en avant" if product.is_featured else "retiré de la mise en avant"
    else:
        return _redirect(error="Action inconnue.", to="/admin/produits")
    db.commit()
    return _redirect(message=f"« {product.name} » {label}.")


@router.post("/produits/{product_id}/supprimer")
def product_delete(
    request: Request,
    product_id: int,
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to="/admin/produits")
    product = db.get(Product, product_id)
    if product is None:
        return _redirect(error="Modèle introuvable.", to="/admin/produits")
    name = product.name
    db.delete(product)  # les images sont supprimées en cascade
    db.commit()
    return _redirect(message=f"Modèle « {name} » supprimé.")


# ------------------------------------------------------------------
# Images produit
# ------------------------------------------------------------------

IMAGES_DIR = Path(__file__).resolve().parent.parent / "static" / "images" / "products"
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 Mo


def _save_uploaded_image(upload: UploadFile) -> str | None:
    """Valide et enregistre une image téléversée ; retourne le chemin relatif.

    Le nom d'origine n'est jamais conservé : un nom aléatoire évite tout
    conflit ou traversée de répertoire.
    """
    extension = Path(upload.filename or "").suffix.lower()
    if extension not in ALLOWED_IMAGE_EXTENSIONS:
        return None
    data = upload.file.read(MAX_IMAGE_SIZE + 1)
    if not data or len(data) > MAX_IMAGE_SIZE:
        return None
    if not data[:3].startswith(b"\xff\xd8") and not data.startswith(b"\x89PNG") and not data.startswith(b"RIFF"):
        return None
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"{secrets.token_hex(10)}{extension}"
    (IMAGES_DIR / filename).write_bytes(data)
    return f"images/products/{filename}"


@router.post("/produits/{product_id}/images")
def product_upload_images(
    request: Request,
    product_id: int,
    images: list[UploadFile] = File(default=[]),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to=f"/admin/produits/{product_id}/modifier")
    product = db.get(Product, product_id)
    if product is None:
        return _redirect(error="Modèle introuvable.", to="/admin/produits")
    saved = 0
    has_primary = any(not image.is_primary for image in product.images) or False
    # L'image principale est celle qui existe déjà, sinon la première envoyée.
    has_primary = any(image.is_primary for image in product.images)
    for upload in images or []:
        relative_path = _save_uploaded_image(upload)
        if relative_path is None:
            continue
        db.add(
            ProductImage(
                product_id=product.id,
                image_path=relative_path,
                alt_text=product.name,
                position=len(product.images) + saved,
                is_primary=not has_primary and saved == 0,
            )
        )
        saved += 1
    if saved:
        db.commit()
        return _redirect(message=f"{saved} image(s) ajoutée(s).", to=f"/admin/produits/{product_id}/modifier")
    return _redirect(error="Aucune image valide (JPG, PNG ou WebP, 5 Mo max).", to=f"/admin/produits/{product_id}/modifier")


@router.post("/images/{image_id}/supprimer")
def image_delete(
    request: Request,
    image_id: int,
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to="/admin/produits")
    image = db.get(ProductImage, image_id)
    if image is None:
        return _redirect(error="Image introuvable.", to="/admin/produits")
    product_id = image.product_id
    # Ne jamais laisser un produit sans image principale.
    if image.is_primary:
        remaining = [i for i in image.product.images if i.id != image.id]
        if remaining:
            remaining[0].is_primary = True
    file_path = IMAGES_DIR / Path(image.image_path).name
    db.delete(image)
    db.commit()
    try:
        if file_path.exists() and file_path.is_file():
            file_path.unlink()
    except OSError:
        pass  # la base reste la source de vérité, le fichier orphelin est sans effet
    return _redirect(message="Image supprimée.", to=f"/admin/produits/{product_id}/modifier")


@router.post("/images/{image_id}/principale")
def image_set_primary(
    request: Request,
    image_id: int,
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to="/admin/produits")
    image = db.get(ProductImage, image_id)
    if image is None:
        return _redirect(error="Image introuvable.", to="/admin/produits")
    product_id = image.product_id
    for other in image.product.images:
        other.is_primary = other.id == image.id
    db.commit()
    return _redirect(message="Image principale mise à jour.", to=f"/admin/produits/{product_id}/modifier")


# ------------------------------------------------------------------
# Catégories
# ------------------------------------------------------------------


@router.get("/categories")
def categories_list(
    request: Request,
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    categories = list(db.scalars(select(Category).order_by(Category.name)).all())
    counts: dict[int, int] = dict(
        db.execute(
            select(Product.category_id, func.count(Product.id))
            .group_by(Product.category_id)
        ).all()
    )
    return render(request, "admin/categories_list.html", _admin_context(request, categories=categories, product_counts=counts))


def _category_form_context(request: Request, category: Category | None = None, error: str | None = None) -> dict:
    return _admin_context(request, category=category, error=error)


@router.get("/categories/nouvelle")
def category_new(request: Request, _admin: None = Depends(admin_guard)):
    return render(request, "admin/category_form.html", _category_form_context(request))


@router.post("/categories/nouvelle")
def category_create(
    request: Request,
    name: str = Form(default=""),
    description: str = Form(default=""),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to="/admin/categories/nouvelle")
    if not name.strip():
        return render(
            request,
            "admin/category_form.html",
            _category_form_context(request, error="Le nom de la catégorie est obligatoire."),
            status_code=400,
        )
    category = Category(name=name.strip(), slug=_unique_category_slug(db, slugify(name)), description=description.strip() or None)
    db.add(category)
    db.commit()
    return _redirect(message=f"Catégorie « {category.name} » créée.", to="/admin/categories")


def _unique_category_slug(db: Session, base_slug: str) -> str:
    candidate = base_slug or "categorie"
    suffix = 2
    while db.scalar(select(Category).where(Category.slug == candidate)) is not None:
        candidate = f"{base_slug}-{suffix}"
        suffix += 1
    return candidate


@router.get("/categories/{category_id}/modifier")
def category_edit(
    request: Request,
    category_id: int,
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    category = db.get(Category, category_id)
    if category is None:
        return _redirect(error="Catégorie introuvable.", to="/admin/categories")
    return render(request, "admin/category_form.html", _category_form_context(request, category=category))


@router.post("/categories/{category_id}/modifier")
def category_update(
    request: Request,
    category_id: int,
    name: str = Form(default=""),
    description: str = Form(default=""),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to="/admin/categories")
    category = db.get(Category, category_id)
    if category is None:
        return _redirect(error="Catégorie introuvable.", to="/admin/categories")
    if not name.strip():
        return render(
            request,
            "admin/category_form.html",
            _category_form_context(request, category=category, error="Le nom de la catégorie est obligatoire."),
            status_code=400,
        )
    category.name = name.strip()
    category.slug = slugify(name)
    if db.scalar(select(Category).where(Category.slug == category.slug, Category.id != category.id)) is not None:
        category.slug = _unique_category_slug(db, category.slug)
    category.description = description.strip() or None
    db.commit()
    return _redirect(message=f"Catégorie « {category.name} » enregistrée.", to="/admin/categories")


@router.post("/categories/{category_id}/supprimer")
def category_delete(
    request: Request,
    category_id: int,
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to="/admin/categories")
    category = db.get(Category, category_id)
    if category is None:
        return _redirect(error="Catégorie introuvable.", to="/admin/categories")
    name = category.name
    db.delete(category)  # FK ondelete=SET NULL : les produits restent, sans catégorie
    db.commit()
    return _redirect(message=f"Catégorie « {name} » supprimée. Ses produits n'ont plus de catégorie.")


# ------------------------------------------------------------------
# Témoignages
# ------------------------------------------------------------------


@router.get("/temoignages")
def testimonials_list(
    request: Request,
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    return render(
        request,
        "admin/testimonials_list.html",
        _admin_context(request, testimonials=get_all_testimonials(db)),
    )


def _testimonial_form_context(request: Request, testimonial: Testimonial | None = None, error: str | None = None) -> dict:
    return _admin_context(request, testimonial=testimonial, error=error)


@router.get("/temoignages/nouveau")
def testimonial_new(request: Request, _admin: None = Depends(admin_guard)):
    return render(request, "admin/testimonial_form.html", _testimonial_form_context(request))


def _parse_rating(raw: str | None) -> int:
    try:
        value = int(raw) if raw and raw.strip() else 5
    except ValueError:
        return 5
    return max(1, min(5, value))


@router.post("/temoignages/nouveau")
def testimonial_create(
    request: Request,
    author_name: str = Form(default=""),
    author_role: str = Form(default=""),
    quote: str = Form(default=""),
    rating: str = Form(default="5"),
    is_published: str = Form(default=""),
    position: str = Form(default="0"),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to="/admin/temoignages/nouveau")
    if not author_name.strip() or not quote.strip():
        return render(
            request,
            "admin/testimonial_form.html",
            _testimonial_form_context(request, error="Le nom de l'auteur et le témoignage sont obligatoires."),
            status_code=400,
        )
    testimonial = Testimonial(
        author_name=author_name.strip(),
        author_role=author_role.strip() or None,
        quote=quote.strip(),
        rating=_parse_rating(rating),
        is_published=bool(is_published),
        position=_parse_rank(position),
    )
    db.add(testimonial)
    db.commit()
    return _redirect(message="Témoignage créé.", to="/admin/temoignages")


@router.get("/temoignages/{testimonial_id}/modifier")
def testimonial_edit(
    request: Request,
    testimonial_id: int,
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    testimonial = db.get(Testimonial, testimonial_id)
    if testimonial is None:
        return _redirect(error="Témoignage introuvable.", to="/admin/temoignages")
    return render(request, "admin/testimonial_form.html", _testimonial_form_context(request, testimonial=testimonial))


@router.post("/temoignages/{testimonial_id}/modifier")
def testimonial_update(
    request: Request,
    testimonial_id: int,
    author_name: str = Form(default=""),
    author_role: str = Form(default=""),
    quote: str = Form(default=""),
    rating: str = Form(default="5"),
    is_published: str = Form(default=""),
    position: str = Form(default="0"),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to="/admin/temoignages")
    testimonial = db.get(Testimonial, testimonial_id)
    if testimonial is None:
        return _redirect(error="Témoignage introuvable.", to="/admin/temoignages")
    if not author_name.strip() or not quote.strip():
        return render(
            request,
            "admin/testimonial_form.html",
            _testimonial_form_context(request, testimonial=testimonial, error="Le nom de l'auteur et le témoignage sont obligatoires."),
            status_code=400,
        )
    testimonial.author_name = author_name.strip()
    testimonial.author_role = author_role.strip() or None
    testimonial.quote = quote.strip()
    testimonial.rating = _parse_rating(rating)
    testimonial.is_published = bool(is_published)
    testimonial.position = _parse_rank(position)
    db.commit()
    return _redirect(message="Témoignage enregistré.", to="/admin/temoignages")


@router.post("/temoignages/{testimonial_id}/publication")
def testimonial_toggle_publish(
    request: Request,
    testimonial_id: int,
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to="/admin/temoignages")
    testimonial = db.get(Testimonial, testimonial_id)
    if testimonial is None:
        return _redirect(error="Témoignage introuvable.", to="/admin/temoignages")
    testimonial.is_published = not testimonial.is_published
    db.commit()
    label = "publié" if testimonial.is_published else "dépublié"
    return _redirect(message=f"Témoignage de {testimonial.author_name} {label}.")


@router.post("/temoignages/{testimonial_id}/supprimer")
def testimonial_delete(
    request: Request,
    testimonial_id: int,
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
    _admin: None = Depends(admin_guard),
):
    if not csrf_checked(request, csrf_token):
        return _redirect(error="Session expirée, réessayez.", to="/admin/temoignages")
    testimonial = db.get(Testimonial, testimonial_id)
    if testimonial is None:
        return _redirect(error="Témoignage introuvable.", to="/admin/temoignages")
    db.delete(testimonial)
    db.commit()
    return _redirect(message="Témoignage supprimé.")
