# DOCUMENTATION TECHNIQUE — AsYouWant v1.0

Complément au TPR : ce document décrit l'architecture réellement implémentée,
les conventions de code et les points d'extension prévus.

## 1. Vue d'ensemble

Application monolithique FastAPI + Jinja2 (rendu serveur) + PostgreSQL.

```text
NAVIGATEUR → REQUÊTE HTTP → FASTAPI (routes)
                                │
                    ┌───────────┴───────────┐
                    │ services.py (métier)  │
                    └───────────┬───────────┘
                                │
                        SQLAlchemy ORM
                                │
                            PostgreSQL
                                │
                Jinja2 (templates + contexte commun)
                                │
                          HTML final
```

## 2. Modules applicatifs

| Fichier | Responsabilité |
|---|---|
| `app/main.py` | Création de l'app, fichiers statiques, routeurs, gestionnaires d'erreurs, middleware d'en-têtes de sécurité |
| `app/database.py` | Lecture de `DATABASE_URL`, moteur, `SessionLocal`, `Base`, dépendance `get_db` (TPR §8.2) |
| `app/config.py` | Valeurs d'environnement : `SITE_NAME`, `WHATSAPP_NUMBER`, contacts, devise |
| `app/utils.py` | Fonctions pures : `slugify`, `clean_whatsapp_number`, `build_whatsapp_link`, `format_price`, statuts |
| `app/services.py` | Requêtes SQLAlchemy réutilisables : produits visibles, mis en avant, par catégorie, recherche, apparentés |
| `app/templating.py` | Instance Jinja2, filtres (`format_price`, `status_label`), global `whatsapp_link_for`, contexte commun |

### 2.1. Modèles (TPR §9-10)

- `Category` → table `categories` : `id`, `name` (unique), `slug` (unique, indexé), `description`.
- `Product` → table `products` : `id`, `category_id` (FK nullable, `SET NULL`), `name`, `slug` (unique, indexé), `description`, `price NUMERIC(10,2)` nullable, `currency`, `status`, `is_featured`, `is_active`, `created_at`, `updated_at`.
  - Contraintes : prix positif ou nul (`ck_products_price_positive`), statuts limités à `available` / `made_to_order` / `archived` (`ck_products_status_allowed`).
- `ProductImage` → table `product_images` : `id`, `product_id` (FK `CASCADE`), `image_path`, `alt_text`, `position`, `is_primary`.

Règles de visibilité publique (implémentées dans `app/services.py`) :
un produit n'apparaît que si `is_active = true` **et** `status != 'archived'`.

### 2.2. Routes (TPR §12.1)

| Méthode | URL | Routeur |
|---|---|---|
| GET | `/` | `routes/pages.py::home` |
| GET | `/catalogue` | `routes/products.py::catalog` (paramètre `q` facultatif) |
| GET | `/articles/{slug}` | `routes/products.py::product_detail` |
| GET | `/categorie/{slug}` | `routes/products.py::category_page` (paramètre `q` facultatif) |
| GET | `/atelier` | `routes/pages.py::about` |
| GET | `/contact` | `routes/pages.py::contact` |
| GET | `/health` | `routes/pages.py::health` (JSON, teste `SELECT 1`) |

Erreurs : 404 (page introuvable, produit/catégorie inexistant) rend `404.html` ;
erreurs internes et indisponibilité PostgreSQL rendent `500.html` avec un
message simple — les détails techniques ne sont journalisés que côté serveur.

## 3. Front-end — design system « Maison de couture »

Direction artistique (DPR §12.1) : noir profond, anthracite, beige, ivoire et
doré discret ; esthétique éditoriale haute couture — grandes serif, filets fins,
capitales espacées, photographies omniprésentes, blancs généreux.

- **Aucune dépendance CSS externe** : `app/static/css/styles.css` (~1 800 lignes)
  contient tout le système — jetons (`--noir`, `--ivoire`, `--beige`, `--gold`…),
  typographies (Cormorant Garamond pour l'affichage, Manrope pour l'interface,
  via Google Fonts), composants (boutons, cartes produit, index des collections,
  fiches, formulaires, pied de page), grain papier discret et animations.
- Typographie : titres serif `clamp()` fluides, surtitres en capitales espacées
  dorées, liens soulignés animés (`::after` + `scaleX`).
- Cartes produit : image 3:4 avec zoom lent au survol, filet doré intérieur,
  numéro d'atelier, pastille de statut et volet « Commander · WhatsApp » qui
  glisse au survol sur les écrans à souris et reste visible sur écrans tactiles
  (`@media (hover: hover)`).
- Apparitions au défilement : attribut `data-reveal` activé par JavaScript
  (classe `js` sur `<html>`) — sans JavaScript, tout le contenu reste visible.
- Accessibilité : `prefers-reduced-motion`, focus visibles dorés, lien
  d'évitement, contrastes vérifiés, texte alternatif sur toutes les images.
- Anti-cache : les assets sont versionnés (`styles.css?v=2.0`) ;
  incrémenter la version à chaque modification.
- `app/static/js/main.js` : état de l'en-tête au défilement, menu mobile,
  apparitions, galerie de vignettes, formulaire de contact → lien WhatsApp
  prérempli (aucune donnée collectée), année courante du pied de page.

### 3.1. Images

Stockées dans `app/static/images/` (`products/`, `atelier/`), référencées en
base par leur chemin relatif (`image_path`, ex. `images/products/robe-kumba-1.jpg`).
Les images de démonstration ont été générées ; l'atelier les remplacera par ses
photographies réelles (DPR §12.3 : cadrage, compression, texte alternatif).

## 4. Migrations Alembic (TPR §20)

- `alembic.ini` + `migrations/env.py` : `DATABASE_URL` lu depuis `.env`.
- Migration initiale `a1b2c3d4e5f6_initial_tables.py` : crée les trois tables,
  index, contraintes d'unicité et `CHECK` ; `downgrade()` les supprime.
- Commandes : `alembic upgrade head`, `alembic downgrade base`,
  `alembic revision --autogenerate -m "…"` (relire avant application).

Le `server_default` des horodatages utilise `CURRENT_TIMESTAMP` (standard SQL,
valable sur PostgreSQL).

## 5. Tests (TPR §19)

`pytest -v` — 108 tests + 4 tests d'intégration PostgreSQL.

| Fichier | Contenu |
|---|---|
| `tests/conftest.py` | SQLite mémoire (`StaticPool`), override de `get_db`, fixtures de données |
| `tests/test_utils.py` | Slugs (accents français), numéros WhatsApp, liens `wa.me`, prix, statuts |
| `tests/test_models.py` | Contraintes d'unicité/`CHECK`, relations, cascade, `primary_image`, visibilité |
| `tests/test_pages.py` | Toutes les routes, recherche, filtres, 404, statiques, en-têtes sécurité, contenu HTML |
| `tests/test_integration_postgres.py` | Connexion réelle, lecture des tables — sautés si PostgreSQL indisponible |

## 6. Points d'extension prévus (TPR §12.2, DPR §21)

Le schéma et la structure accueillent sans rupture :

- **Espace d'administration** : routes `/admin/...` protégées (authentification,
  sessions, CSRF), formulaires de gestion produits/catégories/images
  (téléversement contrôlé : formats, taille, noms sûrs — TPR §16.3).
- **Gestion commerciale** : tables `customers`, `orders`, `order_items`,
  `inquiries`, `payments` (TPR §10.2).
- **Multi-ateliers** : évolution multi-tenant avec isolation par atelier.

## 7. Conventions

- Code commenté en français, références aux sections du DPR/TPR.
- Fonctions utilitaires pures et testées unitairement.
- Aucun secret dans le code : tout provient de l'environnement.
- Convention de branches : fonctionnalités sur des branches dédiées, tests
  verts avant toute fusion.
