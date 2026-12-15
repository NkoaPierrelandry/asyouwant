# AsYouWant

**Plateforme de présentation pour atelier de couture — Cameroun**

AsYouWant est une application web qui permet à un atelier de couture de présenter
ses créations en ligne et de recevoir des demandes de commande via WhatsApp.
Conformément au DPR et au TPR du projet (voir `docs/specifications/`), c'est une
vitrine professionnelle : catalogue dynamique, fiches détaillées, catégories,
pages atelier et contact, liens WhatsApp préremplis.

**Version 4** ajoute : le **podium des meilleurs modèles** (palmarès classé),
des **vidéos cinématiques** placées aux endroits stratégiques, les
**témoignages clients** avec modération, un **espace d'administration complet**
et un système d'**animations immersives** soigné.

## Stack technique (TPR §3)

| Composant | Technologie |
|---|---|
| Langage backend | Python 3.10+ |
| Framework web | FastAPI |
| Serveur ASGI | Uvicorn |
| Moteur de templates | Jinja2 |
| Interface CSS | Design system v6 « La Couture » sur mesure (palette DPR §12.1), animations au scroll + transitions de page sans dépendance |
| Base de données | PostgreSQL |
| ORM | SQLAlchemy 2 |
| Migrations | Alembic |
| Pilote PostgreSQL | psycopg 3 |
| Typographies | Cormorant Garamond + Manrope (Google Fonts) |
| Configuration | python-dotenv |

## Expérience visuelle v6 « La Couture »

Interface dark-luxe éditoriale (inspirée des sites primés Awwwards 2025-2026) :

- **Preloader couture** : la marque se révèle lettre à lettre, un fil d'or se
  noue, un compteur défile, puis un rideau double se lève (éclair après la
  première visite ; jamais affiché sans JavaScript).
- **Héro vidéo** : boucle cinématique maison (Ken Burns, fondus, grain, vignette)
  générée à partir des photographies de l'atelier, balayage lumineux lent,
  poster de secours et repli `<img>` si la vidéo est indisponible.
- **Podium des meilleurs modèles** : Top 3 médaillé (Or / Argent / Bronze),
  marches N°1-N°2-N°3 avec scores, couronne flottante, entrée en cascade ;
  page `/podium` avec classement complet 04, 05, 06… et panneau vidéo
  portrait « lookbook » accroché au défilement.
- **Scènes vidéo révélées par masque** : la section « L'atelier en mouvement »
  s'ouvre comme un rideau au scroll ; lecture uniquement quand visible,
  pause hors écran et onglet masqué (économie de batterie).
- **Témoignages** : carrousel à défilement accroché (scroll-snap) avec
  autoplay discret, flèches, points de navigation synchronisés, pause au
  survol ; avatars typographiques, étoiles dorées, note moyenne calculée.
- **Compteurs animés** : chiffres de l'atelier qui défilent à l'entrée dans
  l'écran (catalogue, classés, note moyenne, 100 % fait main).
- **Transitions de page « La Couture » (v6)** : sur chaque navigation interne,
  un rideau à deux épaisseurs de tissu referme la page, un fil d'or pointé à
  l'aiguille court sur son bord d'attaque et la marque se révèle lettre à
  lettre. Le sens suit la navigation (se lève du bas quand on descend dans le
  site, tombe du haut quand on remonte), la page suivante est préchauffée
  pendant la fermeture et s'ouvre sans flash. Même chorégraphie sur Chrome,
  Firefox et Safari ; navigation directe sans JavaScript ni sur `/admin`.
- **Grille éditoriale** : la première nouveauté occupe une grande carte
  magazine, les suivantes sont décalées en tissage ; rails latéraux numérotés
  en marge des sections (ancrés à leur section) ; coutures dorées animées
  entre les blocs ; squelette tissu beige sous chaque photo tant qu'elle
  charge (fondu d'apparition, plus jamais de carte vide sombre).
- **Typographie cinétique** : titres révélés ligne par ligne et mot à mot ;
  fil d'or de progression ; curseur créatif infaillible (invisible natif
  jusqu'au premier mouvement, jamais perdu ni en double) ; boutons magnétiques ;
  inclinaison 3D du podium ; parallaxe douce ; ruban sensible à la vélocité ;
  aperçu flottant des catégories ; balayage doré sur les boutons.
- **Accessibilité** : tout reste utilisable sans JavaScript, navigation
  clavier conservée, `prefers-reduced-motion` désactive les animations.

## Espace d'administration (/admin)

Accessible sur `/admin` (mot de passe `ADMIN_PASSWORD` du `.env` ; valeur de
démonstration si non défini : `AsYouWant-Admin-2026` — **à remplacer en
production**) :

- **Tableau de bord** : modèles visibles, mis en avant, classés, catégories,
  témoignages publiés, note moyenne, file de modération.
- **Modèles** : création, modification, suppression ; bascules « visible » et
  « mis en avant » ; **score de classement** (0-100) qui alimente le podium ;
  upload d'images (JPG/PNG/WebP, 5 Mo max, noms aléatoires), image principale.
- **Catégories** : CRUD complet (le slug d'URL est déduit du nom).
- **Témoignages** : CRUD complet avec **modération** (publier / dépublier),
  note de 1 à 5, ordre d'affichage.
- **Sécurité** : cookie de session HttpOnly signé HMAC-SHA256 (`SECRET_KEY`),
  expiration 8 h, jeton CSRF vérifié sur chaque formulaire, comparaison du
  mot de passe à temps constant, messages par redirections PRG.

## Démarrage rapide

```bash
# 1. Environnement virtuel
python3 -m venv venv
source venv/bin/activate

# 2. Dépendances
pip install -r requirements.txt

# 3. Configuration : créer .env à partir de l'exemple
cp .env.example .env
#    -> renseigner DATABASE_URL (mot de passe PostgreSQL réel)
#    -> renseigner WHATSAPP_NUMBER (format international sans « + »)
#    -> renseigner ADMIN_PASSWORD et SECRET_KEY pour l'espace /admin
#
#    Remarque : sans DATABASE_URL valide, l'application bascule
#    automatiquement sur SQLite locale (asyouwant.db) pour la démonstration.

# 4. Base de données : créer la base et l'utilisateur PostgreSQL
sudo -u postgres psql -c "CREATE DATABASE asyouwant_db;"
sudo -u postgres psql -c "CREATE USER asyouwant_user WITH PASSWORD 'VOTRE_SECRET';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE asyouwant_db TO asyouwant_user;"

# 5. Migrations
alembic upgrade head

# 6. Données de démonstration (facultatif)
python seed.py            # insère 4 catégories, 8 produits, 7 témoignages
python seed.py --reset    # vide puis réinsère

# 7. Lancer l'application
uvicorn app.main:app --reload
```

Le site est disponible sur <http://localhost:8000>.

Vérification technique : <http://localhost:8000/health> doit renvoyer
`{"status": "ok", "database": "connected", ...}`.

Avec `make` (facultatif) : `make install`, `make migrate`, `make seed`,
`make run`, `make test`.

## Structure du projet (TPR §6)

```text
AsYouWant/
├── app/
│   ├── __init__.py
│   ├── main.py            # application FastAPI, erreurs, sécurité
│   ├── database.py        # moteur SQLAlchemy, sessions, get_db
│   ├── config.py          # configuration lue depuis .env
│   ├── admin_auth.py      # sessions admin signées HMAC + CSRF
│   ├── services.py        # requêtes métier réutilisables
│   ├── templating.py      # rendu Jinja2 + contexte commun
│   ├── utils.py           # slugs, prix, statuts, liens WhatsApp
│   ├── models/            # Category, Product, ProductImage, Testimonial
│   ├── routes/            # pages.py, products.py, admin.py
│   ├── templates/         # base + pages publiques + admin/ + partiels
│   └── static/            # css/ (site + admin), js/, images/, videos/
├── migrations/            # Alembic (env.py + versions/)
├── tests/                 # pytest : unitaires, fonctionnels, intégration
├── docs/                  # documentation et spécifications
├── alembic.ini
├── pytest.ini
├── requirements.txt
├── seed.py                # données de démonstration
├── Makefile
├── .env.example
└── README.md
```

## Pages publiques (TPR §12.1)

| Route | Description |
|---|---|
| `GET /` | Accueil : héro vidéo, compteurs, podium, nouveautés, vidéo atelier, témoignages |
| `GET /podium` | Palmarès : Top 3 médaillé, classement complet, lookbook vidéo |
| `GET /catalogue` | Catalogue complet avec recherche (`?q=…`) |
| `GET /articles/{slug}` | Fiche détaillée d'une création |
| `GET /categorie/{slug}` | Articles d'une catégorie |
| `GET /atelier` | Présentation de l'atelier + vidéo coulisses |
| `GET /contact` | Contact, horaires, formulaire vers WhatsApp, témoignages |
| `GET /health` | Vérification technique (JSON) |

### Espace d'administration

| Route | Description |
|---|---|
| `GET/POST /admin/login` | Connexion (cookie signé, CSRF) |
| `GET /admin/logout` | Déconnexion |
| `GET /admin` | Tableau de bord et modération |
| `GET/POST /admin/produits[/nouveau|/{id}/modifier]` | CRUD modèles |
| `POST /admin/produits/{id}/bascule|supprimer` | Toggles et suppression |
| `POST /admin/produits/{id}/images` | Upload d'images |
| `POST /admin/images/{id}/principale|supprimer` | Gestion images |
| `GET/POST /admin/categories[...]` | CRUD catégories |
| `GET/POST /admin/temoignages[...]` | CRUD témoignages + modération |
| `POST /admin/temoignages/{id}/publication` | Publier / dépublier |

## Tests (TPR §19)

```bash
pytest -v          # 189 tests : unitaires + fonctionnels
```

- **Unitaires** (`tests/test_utils.py`, `tests/test_admin.py::TestAdminAuthModule`) :
  slugs, prix, statuts, liens WhatsApp, sessions admin, CSRF.
- **Intégration ORM** (`tests/test_models.py`) : contraintes, relations, visibilité.
- **Fonctionnels pages publiques** (`tests/test_pages.py`) : toutes les pages,
  recherche, 404, fichiers statiques, en-têtes de sécurité.
- **Podium & classement** (`tests/test_podium.py`) : services de classement,
  page /podium, badges de rang, cas sans modèle classé.
- **Témoignages** (`tests/test_testimonials.py`) : publication, statistiques,
  affichage accueil/contact, masquage des avis en attente.
- **Administration** (`tests/test_admin.py`) : accès, connexion, CSRF, CRUD
  produits/catégories/témoignages, upload d'images, bascules.
- **PostgreSQL** (`tests/test_integration_postgres.py`) : exécutés uniquement si
  PostgreSQL est joignable et les tables créées ; sinon sautés proprement.

## WhatsApp (TPR §15)

Les boutons ouvrent `https://wa.me/NUMERO?text=MESSAGE_ENCODE` avec un message
prérempli. Sur les fiches, le nom du modèle **et le lien direct vers la fiche**
sont inclus automatiquement : l'atelier sait immédiatement quelle pièce le
client regarde. Le visiteur vérifie puis envoie lui-même le message — rien
n'est envoyé automatiquement.

Configurez le numéro de l'atelier dans `.env` :

```dotenv
WHATSAPP_NUMBER=237690123456   # format international, sans « + » ni espaces
```

## Déploiement (TPR §21)

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Voir `docs/DOCUMENTATION_TECHNIQUE.md` (détails d'architecture) et
`docs/PROCEDURE_SAUVEGARDE.md` (sauvegarde/restauration pg_dump).
Un hébergement Python/ASGI + PostgreSQL est requis (pas d'hébergement statique).

## Sécurité (TPR §17)

- Secrets uniquement dans `.env` (jamais versionné : voir `.gitignore`).
- En-têtes de sécurité HTTP ajoutés par l'application.
- Administration : cookie HttpOnly signé HMAC, expiration 8 h, CSRF sur tous
  les formulaires POST, uploads validés (type, taille, nom aléatoire).
- Gestion d'erreurs : messages simples côté visiteur, détails dans les journaux.
- HTTPS obligatoire en production (à configurer au niveau du serveur/hébergeur).

## Documentation

- `docs/DOCUMENTATION_TECHNIQUE.md` — architecture, modèles, conventions.
- `docs/GUIDE_UTILISATION.md` — guide d'utilisation pour l'atelier.
- `docs/PROCEDURE_SAUVEGARDE.md` — sauvegarde et restauration.
- `docs/specifications/` — DPR et TPR originaux du projet.
