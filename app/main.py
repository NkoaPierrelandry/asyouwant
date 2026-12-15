"""Point d'entrée de l'application FastAPI (TPR §6.1).

Responsable de :
- la création de l'application ;
- la configuration des fichiers statiques ;
- l'inclusion des routeurs ;
- les gestionnaires d'erreurs (TPR §18) ;
- l'ajout d'en-têtes de sécurité (TPR §17).
"""

import os
import secrets
import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.routes import pages_router, products_router
from app.routes.admin import AdminAuthRequired, router as admin_router
from app.templating import render

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("asyouwant")

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(
    title="AsYouWant",
    description="Plateforme de présentation pour atelier de couture.",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

app.include_router(pages_router)
app.include_router(products_router)
app.include_router(admin_router)


@app.exception_handler(AdminAuthRequired)
async def admin_auth_required_handler(request: Request, exc: AdminAuthRequired):
    """Pages admin sans session valide : redirection vers /admin/login."""
    from fastapi.responses import RedirectResponse

    return RedirectResponse("/admin/login", status_code=303)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    """En-têtes de sécurité de base (TPR §17.5).

    CSP avec nonce par requête : script-src autorise uniquement les scripts
    portant le nonce (inline) ou de même origine (externes). Le nonce est
    stocké sur request.state.csp_nonce pour être lu par les templates.
    """
    nonce = secrets.token_urlsafe(16)
    request.state.csp_nonce = nonce
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=(), interest-cohort=()"
    )
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        f"script-src 'self' 'nonce-{nonce}'; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "img-src 'self' data:; "
        "media-src 'self'; "
        "object-src 'none'; "
        "base-uri 'self'; "
        "frame-ancestors 'self'; "
        "form-action 'self'"
    )
    if os.getenv("ENV") == "production":
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000; includeSubDomains"
        )
    return response


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Pages d'erreur conviviales pour 404 et autres erreurs HTTP (TPR §18).

    StarletteHTTPException couvre à la fois les 404 du routeur (page
    introuvable) et les HTTPException levées par les routes.
    """
    if exc.status_code == 404:
        return render(request, "404.html", {"detail": exc.detail}, status_code=404)
    return render(
        request,
        "500.html",
        {"status_code": exc.status_code, "detail": exc.detail},
        status_code=exc.status_code,
    )


@app.exception_handler(OperationalError)
async def database_error_handler(request: Request, exc: OperationalError):
    """Connexion PostgreSQL indisponible : message simple + journal complet."""
    logger.error("Erreur de connexion à la base de données : %s", exc)
    return render(
        request,
        "500.html",
        {
            "status_code": 503,
            "detail": "Le service est momentanément indisponible. "
            "Merci de réessayer dans quelques instants.",
        },
        status_code=503,
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    """Erreur interne de base de données : ne rien divulguer au visiteur."""
    logger.exception("Erreur SQLAlchemy : %s", exc)
    return render(
        request,
        "500.html",
        {
            "status_code": 500,
            "detail": "Une erreur interne est survenue. "
            "Merci de réessayer plus tard.",
        },
        status_code=500,
    )


@app.exception_handler(Exception)
async def generic_error_handler(request: Request, exc: Exception):
    """Dernier filet : erreurs internes inattendues (TPR §18)."""
    logger.exception("Erreur interne : %s", exc)
    return render(
        request,
        "500.html",
        {
            "status_code": 500,
            "detail": "Une erreur interne est survenue. "
            "Merci de réessayer plus tard.",
        },
        status_code=500,
    )
