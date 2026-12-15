
# TECHNICAL PROJECT REPORT (TPR)
# PROJET AsYouWant

**Titre :** Architecture, conception et réalisation technique de la plateforme AsYouWant  
**Version :** 1.0  
**Date :** Décembre 2026  
**Environnement de développement :** Kali Linux  
**Langage principal :** Python  
**Base de données :** PostgreSQL  
**Statut :** Spécification technique initiale

---

# TABLE DES MATIÈRES

1. Introduction
2. État actuel du projet
3. Architecture technologique
4. Justification des technologies
5. Architecture générale
6. Organisation des fichiers
7. Configuration de l'environnement
8. Connexion à PostgreSQL
9. Conception de la base de données
10. Modélisation des données
11. Architecture backend
12. Routes HTTP
13. Gestion des templates
14. Interface utilisateur
15. Intégration WhatsApp
16. Gestion des images
17. Sécurité
18. Gestion des erreurs
19. Tests
20. Migrations
21. Déploiement
22. Sauvegarde et restauration
23. Maintenance
24. Feuille de route technique
25. Conclusion

---

# 1. INTRODUCTION

## 1.1. Objet du document

Ce document présente les choix techniques, l'architecture logicielle et les méthodes de réalisation du projet AsYouWant.

Il constitue une référence pour le développement, les tests, la maintenance et les évolutions futures de l'application.

Contrairement au DPR, qui explique le besoin métier et les objectifs, le TPR décrit la manière dont la solution sera techniquement construite.

## 1.2. Objectif technique

Développer une application web permettant :

- D'afficher un catalogue dynamique.
- De récupérer les informations depuis PostgreSQL.
- De générer des pages HTML avec Jinja2.
- De présenter une interface responsive.
- De faciliter le contact par WhatsApp.
- De permettre une évolution progressive de l'application.

## 1.3. Architecture retenue

L'application utilisera une architecture monolithique organisée en plusieurs couches.

Le backend et le rendu des pages seront gérés par FastAPI et Jinja2.

La base de données sera PostgreSQL.

Cette architecture est adaptée à la taille initiale du projet et évite d'introduire inutilement plusieurs applications indépendantes.

# 2. ÉTAT ACTUEL DU PROJET

## 2.1. Environnement

Le développement est effectué sur Kali Linux.

Répertoire principal :

```text
~/Documents/AsYouWant
```

Environnement virtuel :

```text
~/Documents/AsYouWant/venv
```

## 2.2. Technologies déjà installées

Les dépendances suivantes ont été installées :

| Technologie | Fonction |
|---|---|
| Python | Langage principal |
| FastAPI | Framework backend |
| Uvicorn | Serveur ASGI |
| Jinja2 | Templates HTML |
| python-multipart | Gestion des formulaires multipart |
| SQLAlchemy | ORM |
| psycopg | Pilote PostgreSQL |
| Alembic | Migrations |
| python-dotenv | Variables d'environnement |

Le fichier `requirements.txt` a également été généré.

## 2.3. Base de données

PostgreSQL est installé.

La base créée est :

```text
asyouwant_db
```

L'utilisateur applicatif est :

```text
asyouwant_user
```

La connexion depuis SQLAlchemy doit encore être testée.

## 2.4. Configuration actuelle

Le fichier `.env` a été créé.

Il doit contenir une URL de connexion valide.

Exemple :

```dotenv
DATABASE_URL=postgresql+psycopg://asyouwant_user:REMPLACER_PAR_UN_SECRET@localhost:5432/asyouwant_db
```

Le mot de passe utilisé pendant les premiers essais devra être remplacé par un secret robuste avant la mise en production.

# 3. ARCHITECTURE TECHNOLOGIQUE

## 3.1. Stack technique

| Composant | Technologie |
|---|---|
| Langage backend | Python |
| Framework web | FastAPI |
| Serveur ASGI | Uvicorn |
| Frontend | HTML |
| Framework CSS | Tailwind CSS |
| Moteur de templates | Jinja2 |
| Base de données | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Pilote PostgreSQL | psycopg 3 |
| Configuration | python-dotenv |

## 3.2. Python

Python sera utilisé pour toute la logique serveur.

Il permettra notamment :

- De traiter les requêtes.
- De récupérer les données.
- De communiquer avec PostgreSQL.
- De gérer les règles métier.
- De construire les réponses HTML.

## 3.3. FastAPI

FastAPI est le framework backend.

Il sera responsable :

- Des routes HTTP.
- Du traitement des requêtes.
- De la validation des entrées.
- De l'organisation des fonctionnalités.
- De l'intégration avec les dépendances de l'application.

## 3.4. Uvicorn

Uvicorn exécutera l'application FastAPI.

Pendant le développement :

```bash
uvicorn app.main:app --reload
```

## 3.5. HTML

HTML servira à structurer les pages.

Les templates comprendront notamment :

- Page d'accueil.
- Catalogue.
- Détail d'un produit.
- Présentation de l'atelier.
- Contact.

## 3.6. Tailwind CSS

Tailwind CSS sera utilisé pour concevoir l'interface.

Il permettra de construire :

- Les grilles de produits.
- Les cartes.
- Les boutons.
- Les menus.
- Les espacements.
- Les adaptations mobiles.

Pour le prototypage, un CDN peut être utilisé.

Pour la production, une compilation locale de Tailwind est préférable.

## 3.7. Jinja2

Jinja2 permettra de générer des pages HTML dynamiques.

Exemple :

```html
<h1>{{ product.name }}</h1>
<p>{{ product.description }}</p>
```

Les informations seront injectées depuis les données récupérées par FastAPI.

## 3.8. PostgreSQL

PostgreSQL assurera le stockage permanent.

Il contiendra notamment :

- Les catégories.
- Les produits.
- Les photographies et leurs références.
- Les informations nécessaires à l'application.

## 3.9. SQLAlchemy

SQLAlchemy assurera la communication entre Python et PostgreSQL.

Il permettra de manipuler les données avec des classes Python plutôt qu'avec des requêtes SQL écrites partout dans l'application.

## 3.10. Alembic

Alembic permettra de gérer les évolutions de la structure de la base de données.

Il sera utilisé pour créer et appliquer les migrations.

# 4. JUSTIFICATION DES TECHNOLOGIES

La stack a été choisie en fonction des besoins du projet.

| Besoin | Choix | Justification |
|---|---|---|
| Backend | FastAPI | Architecture claire et moderne |
| Langage | Python | Simplicité et polyvalence |
| Base | PostgreSQL | Fiabilité relationnelle |
| ORM | SQLAlchemy | Gestion structurée des données |
| Templates | Jinja2 | Rendu serveur simple |
| Interface | HTML/Tailwind | Responsive design |
| Serveur | Uvicorn | Compatibilité ASGI |
| Migrations | Alembic | Évolution maîtrisée du schéma |

Le projet ne nécessite pas initialement un frontend indépendant comme React ou Angular.

Le rendu côté serveur permettra de limiter la complexité.

# 5. ARCHITECTURE GÉNÉRALE

## 5.1. Vue d'ensemble

L'architecture fonctionnera de la manière suivante :

```text
                  UTILISATEUR
                       |
                       |
                 NAVIGATEUR WEB
                       |
                       |
                   REQUÊTE HTTP
                       |
                       v
                  FASTAPI
                       |
              -------------------
              |                 |
              v                 v
        LOGIQUE MÉTIER      ROUTES
              |
              v
          SQLALCHEMY
              |
              v
          POSTGRESQL
              |
              v
        DONNÉES RÉCUPÉRÉES
              |
              v
            JINJA2
              |
              v
           HTML FINAL
              |
              v
          NAVIGATEUR
```

## 5.2. Fonctionnement

Lorsqu'un visiteur ouvre le catalogue :

1. Le navigateur envoie une requête HTTP.
2. FastAPI reçoit la requête.
3. La route correspondante est exécutée.
4. SQLAlchemy interroge PostgreSQL.
5. PostgreSQL retourne les produits.
6. FastAPI transmet les données à Jinja2.
7. Jinja2 génère le HTML.
8. Le navigateur affiche le catalogue.

# 6. ORGANISATION DES FICHIERS

Structure cible :

```text
AsYouWant/
│
├── app/
│   │
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── product.py
│   │   └── category.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── pages.py
│   │   └── products.py
│   │
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── catalog.html
│   │   ├── product_detail.html
│   │   ├── about.html
│   │   └── contact.html
│   │
│   └── static/
│       ├── css/
│       │   └── styles.css
│       │
│       ├── js/
│       │   └── main.js
│       │
│       └── images/
│
├── migrations/
│
├── tests/
│
├── .env
├── .env.example
├── .gitignore
├── alembic.ini
├── requirements.txt
└── README.md
```

## 6.1. app/main.py

Ce fichier sera le point d'entrée de l'application.

Il devra :

- Créer l'application FastAPI.
- Configurer les fichiers statiques.
- Configurer les templates.
- Inclure les routeurs.
- Définir éventuellement les gestionnaires d'erreurs.

## 6.2. app/database.py

Ce fichier sera responsable de la connexion PostgreSQL.

Il contiendra :

- La lecture de DATABASE_URL.
- Le moteur SQLAlchemy.
- La fabrique de sessions.
- La classe Base.
- La dépendance get_db.

## 6.3. models/

Ce dossier contiendra les modèles représentant les tables de la base de données.

## 6.4. routes/

Ce dossier contiendra les routes HTTP.

## 6.5. templates/

Ce dossier contiendra les pages HTML générées avec Jinja2.

## 6.6. static/

Ce dossier contiendra les fichiers CSS, JavaScript et les images.

# 7. CONFIGURATION DE L'ENVIRONNEMENT

## 7.1. Activation de l'environnement virtuel

```bash
cd ~/Documents/AsYouWant
source venv/bin/activate
```

## 7.2. Installation des dépendances

Les dépendances sont déjà installées.

Pour les réinstaller à partir du fichier :

```bash
pip install -r requirements.txt
```

## 7.3. Protection des variables

Créer un fichier `.gitignore` contenant :

```gitignore
venv/
.env
__pycache__/
*.pyc
.pytest_cache/
.mypy_cache/
.coverage
```

Le fichier `.env` ne doit jamais être envoyé dans un dépôt public.

# 8. CONNEXION À POSTGRESQL

## 8.1. URL de connexion

Format :

```text
postgresql+psycopg://UTILISATEUR:MOT_DE_PASSE@HOTE:PORT/BASE
```

Configuration :

```dotenv
DATABASE_URL=postgresql+psycopg://asyouwant_user:SECRET@localhost:5432/asyouwant_db
```

## 8.2. Module database.py

Contenu attendu :

```python
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL est manquante dans .env")

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

## 8.3. Vérification de la connexion

La connexion devra être testée avec une requête simple :

```sql
SELECT version();
```

Le résultat doit afficher la version de PostgreSQL.

En cas d'erreur, vérifier :

- Le démarrage du serveur PostgreSQL.
- Le nom de la base.
- Le nom de l'utilisateur.
- Le mot de passe.
- Le port.
- La chaîne DATABASE_URL.
- La présence de psycopg.

# 9. CONCEPTION DE LA BASE DE DONNÉES

## 9.1. Objectif

La base de données devra organiser les informations relatives aux vêtements et aux catégories.

La première version reposera sur trois tables principales :

1. categories
2. products
3. product_images

## 9.2. Table categories

| Champ | Type | Description |
|---|---|---|
| id | Integer | Identifiant |
| name | String(100) | Nom de la catégorie |
| slug | String(120) | Identifiant URL |
| description | Text | Description |

Contraintes :

- id : clé primaire.
- name : obligatoire et unique.
- slug : obligatoire et unique.

## 9.3. Table products

| Champ | Type | Description |
|---|---|---|
| id | Integer | Identifiant |
| category_id | Integer | Catégorie |
| name | String(160) | Nom du vêtement |
| slug | String(180) | Identifiant URL |
| description | Text | Description |
| price | Numeric(10,2) | Prix éventuel |
| currency | String(3) | Devise |
| status | String(30) | Disponibilité |
| is_featured | Boolean | Mise en avant |
| is_active | Boolean | Visibilité |
| created_at | DateTime | Création |
| updated_at | DateTime | Modification |

Le prix pourra être nul si l'atelier souhaite communiquer un tarif uniquement sur demande.

## 9.4. Table product_images

| Champ | Type | Description |
|---|---|---|
| id | Integer | Identifiant |
| product_id | Integer | Produit associé |
| image_path | String(255) | Chemin de l'image |
| alt_text | String(255) | Description alternative |
| position | Integer | Ordre d'affichage |
| is_primary | Boolean | Image principale |

## 9.5. Relations

Une catégorie peut contenir plusieurs produits.

Un produit appartient éventuellement à une catégorie.

Un produit peut avoir plusieurs photographies.

Chaque photographie appartient à un produit.

## 9.6. Règles de gestion

- Un produit doit avoir un nom.
- Un produit doit posséder un slug unique.
- Un prix fourni doit être positif ou nul.
- Un produit inactif ne doit pas apparaître dans le catalogue public.
- Une image doit être associée à un produit existant.
- Les statuts doivent être limités à des valeurs définies.

# 10. MODÉLISATION DES DONNÉES

## 10.1. Modèle conceptuel simplifié

```text
       CATEGORY
       --------
       id
       name
       slug
          |
          | 1
          |
          | N
       PRODUCT
       -------
       id
       category_id
       name
       slug
       description
       price
       status
          |
          | 1
          |
          | N
     PRODUCT_IMAGE
     -------------
     id
     product_id
     image_path
     alt_text
```

## 10.2. Évolutions possibles

Des tables supplémentaires pourront être créées :

- admin_users
- customers
- orders
- order_items
- inquiries
- payments
- materials
- stock_movements
- audit_logs

Ces tables ne devront être ajoutées que lorsque les fonctionnalités correspondantes seront réellement développées.

# 11. ARCHITECTURE BACKEND

## 11.1. Organisation

Le backend sera organisé autour de routes spécialisées.

Les routes ne devront pas contenir inutilement toutes les opérations de traitement et d'accès aux données.

L'objectif est de conserver un code lisible et maintenable.

## 11.2. Dépendances

FastAPI utilisera des dépendances pour fournir les sessions de base de données aux routes.

Exemple de principe :

```python
from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db

def example_route(db: Session = Depends(get_db)):
    pass
```

## 11.3. Gestion des modèles

Les modèles SQLAlchemy représenteront les tables PostgreSQL.

Les opérations de création, lecture, modification et suppression devront être réalisées à travers ces modèles.

# 12. ROUTES HTTP

## 12.1. Routes publiques

| Méthode | URL | Description |
|---|---|---|
| GET | / | Accueil |
| GET | /catalogue | Catalogue |
| GET | /articles/{slug} | Détail d'un article |
| GET | /categorie/{slug} | Articles d'une catégorie |
| GET | /atelier | Présentation |
| GET | /contact | Contact |
| GET | /health | Vérification technique |

## 12.2. Routes administratives futures

| Méthode | URL indicative | Fonction |
|---|---|---|
| GET | /admin | Tableau de bord |
| GET | /admin/articles | Liste des articles |
| POST | /admin/articles | Création |
| GET | /admin/articles/nouveau | Formulaire |
| GET | /admin/articles/{id}/modifier | Modification |
| POST | /admin/articles/{id}/modifier | Enregistrement |
| POST | /admin/articles/{id}/supprimer | Suppression ou désactivation |

Ces routes devront être protégées par authentification et autorisation.

# 13. GESTION DES TEMPLATES

## 13.1. Template de base

Le fichier `base.html` contiendra les éléments communs :

- Balises HTML principales.
- Métadonnées.
- Navigation.
- Zone de contenu.
- Pied de page.
- Chargement des fichiers CSS et JavaScript.

## 13.2. Héritage

Les autres pages pourront hériter du template de base.

Exemple :

```html
{% extends "base.html" %}

{% block content %}
<h1>Catalogue AsYouWant</h1>
{% endblock %}
```

## 13.3. Avantages

Cette organisation permet :

- D'éviter les répétitions.
- De conserver une présentation cohérente.
- De modifier facilement la navigation.
- De simplifier la maintenance.

# 14. INTERFACE UTILISATEUR

## 14.1. Principes de conception

L'interface doit être :

- Responsive.
- Moderne.
- Élégante.
- Lisible.
- Accessible.
- Rapide.

## 14.2. Palette proposée

| Couleur | Utilisation |
|---|---|
| Noir | Structure et contraste |
| Anthracite | Sections secondaires |
| Beige | Arrière-plans |
| Ivoire | Surfaces claires |
| Doré | Accents visuels |

## 14.3. Composants

- Barre de navigation.
- Hero section.
- Cartes de produits.
- Galerie d'images.
- Boutons d'action.
- Pied de page.
- Messages d'erreur.

## 14.4. Responsive design

Le site devra s'adapter :

- Aux smartphones.
- Aux tablettes.
- Aux ordinateurs portables.
- Aux écrans larges.

Une attention particulière sera accordée à la navigation tactile.

# 15. INTÉGRATION WHATSAPP

## 15.1. Fonctionnement

Le site générera un lien permettant d'ouvrir WhatsApp avec un message prérempli.

Format :

```text
https://wa.me/NUMERO_INTERNATIONAL?text=MESSAGE_ENCODE
```

Le numéro devra être écrit au format international, sans signe plus ni espaces.

Le message devra être encodé correctement pour une URL.

## 15.2. Message indicatif

```text
Bonjour, je suis intéressé(e) par le modèle [NOM].
Pouvez-vous me communiquer son prix et sa disponibilité ?
```

## 15.3. Comportement attendu

1. Le visiteur consulte un produit.
2. Il clique sur WhatsApp.
3. WhatsApp s'ouvre.
4. Le message est prérempli.
5. Le visiteur vérifie le contenu.
6. Le visiteur envoie lui-même le message.

Le site ne doit pas prétendre envoyer automatiquement une commande.

# 16. GESTION DES IMAGES

## 16.1. Stockage

Dans la première version, les images pourront être stockées dans :

```text
app/static/images/
```

La base de données conservera leur chemin et leurs informations descriptives.

## 16.2. Optimisation

Les images devront être :

- Redimensionnées.
- Compressées.
- Correctement nommées.
- Adaptées à leur emplacement.
- Accompagnées d'un texte alternatif.

## 16.3. Sécurité

Si un espace d'administration permet de téléverser des images :

- Limiter les formats.
- Contrôler le type réel des fichiers.
- Limiter leur taille.
- Générer des noms sûrs.
- Éviter l'exécution de fichiers téléversés.
- Empêcher les chemins arbitraires.
- Protéger les formulaires par authentification.

# 17. SÉCURITÉ

## 17.1. Variables d'environnement

Les mots de passe et les secrets ne doivent jamais être écrits directement dans le code.

Le fichier `.env` doit être ignoré par Git.

## 17.2. Base de données

- Utiliser un utilisateur dédié.
- Limiter les privilèges.
- Ne pas exposer PostgreSQL inutilement sur Internet.
- Effectuer des sauvegardes.
- Tester les restaurations.

## 17.3. Validation des données

Les données reçues doivent être contrôlées avant leur utilisation.

Les champs doivent respecter les types et les longueurs attendus.

Les prix doivent être validés.

Les contenus affichés doivent être correctement échappés.

## 17.4. Administration

L'administration devra intégrer :

- Authentification.
- Gestion des sessions.
- Protection des mots de passe.
- Autorisation des opérations.
- Protection contre les accès non autorisés.
- Protection CSRF si des sessions et formulaires classiques sont utilisés.
- Limitation des tentatives de connexion.

## 17.5. Production

En production :

- HTTPS obligatoire.
- Mode debug désactivé.
- Secrets stockés dans l'environnement de l'hébergeur.
- Erreurs internes non exposées aux visiteurs.
- Dépendances mises à jour.
- Sauvegardes régulières.

# 18. GESTION DES ERREURS

L'application devra gérer :

- Les pages inexistantes.
- Les produits inexistants.
- Les erreurs de validation.
- Les erreurs de connexion à PostgreSQL.
- Les erreurs internes.

Les utilisateurs devront recevoir des messages simples.

Les détails techniques devront être conservés dans les journaux du serveur, sans divulguer de secrets.

# 19. TESTS

## 19.1. Tests unitaires

Vérifier :

- La génération des slugs.
- La validation des prix.
- Les règles de disponibilité.
- La construction des liens WhatsApp.
- Les règles d'affichage.

## 19.2. Tests d'intégration

Vérifier :

- La connexion PostgreSQL.
- La récupération des catégories.
- La récupération des produits.
- Les relations entre tables.
- Le chargement des images.

## 19.3. Tests fonctionnels

Tester :

- L'accueil.
- Le catalogue.
- Les fiches produits.
- Les catégories.
- La présentation de l'atelier.
- Le contact.
- Les liens WhatsApp.

## 19.4. Tests responsive

Tester sur :

- Petit écran mobile.
- Smartphone standard.
- Tablette.
- Ordinateur.

## 19.5. Critères de validation

L'application devra :

- Démarrer correctement.
- Se connecter à PostgreSQL.
- Afficher les pages.
- Récupérer les produits.
- Générer les liens WhatsApp.
- Servir les fichiers statiques.
- Gérer les erreurs courantes.
- Protéger les informations sensibles.

# 20. MIGRATIONS ALEMBIC

## 20.1. Rôle

Alembic permettra de suivre les modifications du schéma de la base.

Il évitera de devoir reconstruire manuellement les tables après chaque évolution.

## 20.2. Initialisation

Après configuration des métadonnées :

```bash
alembic init migrations
```

## 20.3. Génération d'une migration

```bash
alembic revision --autogenerate -m "creation des tables initiales"
```

## 20.4. Application

```bash
alembic upgrade head
```

Les migrations générées automatiquement devront être relues avant application.

Il faudra notamment vérifier les suppressions, renommages et modifications de colonnes.

# 21. DÉPLOIEMENT

## 21.1. Principe

L'application étant développée avec FastAPI, elle nécessitera un hébergement capable d'exécuter une application Python/ASGI.

Un hébergement purement statique ne suffira pas.

La base PostgreSQL devra également être disponible depuis le serveur applicatif.

## 21.2. Éléments nécessaires

- Code source.
- Dépendances Python.
- Variables d'environnement.
- Base PostgreSQL.
- Hébergement backend.
- Nom de domaine éventuel.
- Certificat HTTPS.
- Stockage des images.
- Sauvegardes.

## 21.3. Commande de démarrage

Exemple :

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

La commande définitive devra respecter les exigences de l'hébergeur.

## 21.4. Étapes de publication

1. Vérifier le code.
2. Exécuter les tests.
3. Préparer la base de production.
4. Configurer les variables d'environnement.
5. Appliquer les migrations.
6. Déployer l'application.
7. Activer HTTPS.
8. Tester les pages.
9. Tester WhatsApp.
10. Vérifier les sauvegardes.

# 22. SAUVEGARDE ET RESTAURATION

## 22.1. Sauvegarde

PostgreSQL permet de créer une sauvegarde logique avec `pg_dump`.

Exemple :

```bash
pg_dump -U asyouwant_user -h localhost -d asyouwant_db -F c -f asyouwant_backup.dump
```

## 22.2. Restauration

Exemple général :

```bash
pg_restore -U asyouwant_user -h localhost -d asyouwant_db --clean --if-exists asyouwant_backup.dump
```

Attention : cette commande peut supprimer des objets existants dans la base cible. Il faut vérifier la base visée et conserver une sauvegarde préalable.

## 22.3. Images

Les images doivent être sauvegardées séparément de la base de données.

Il faut conserver les fichiers et les chemins référencés dans PostgreSQL.

## 22.4. Vérification

Une sauvegarde n'est réellement fiable que si sa restauration a été testée.

# 23. MAINTENANCE

La maintenance comprendra :

- Mise à jour des dépendances.
- Vérification des journaux.
- Surveillance de l'espace disque.
- Vérification de la disponibilité.
- Sauvegardes régulières.
- Tests de restauration.
- Contrôle des liens.
- Vérification des informations de contact.
- Contrôle des droits d'accès.

# 24. FEUILLE DE ROUTE TECHNIQUE

## PHASE 1 — Environnement

- Vérifier Python.
- Vérifier l'environnement virtuel.
- Compléter `.env`.
- Protéger les secrets.
- Tester PostgreSQL.

## PHASE 2 — Backend

- Créer l'application FastAPI.
- Configurer les templates.
- Configurer les fichiers statiques.
- Ajouter une route de santé.
- Tester Uvicorn.

## PHASE 3 — Base de données

- Créer les modèles.
- Configurer Alembic.
- Créer les migrations.
- Tester les relations.
- Insérer les premières données.

## PHASE 4 — Interface

- Construire le template principal.
- Construire l'accueil.
- Construire le catalogue.
- Construire les fiches produits.
- Construire les pages complémentaires.
- Appliquer le responsive design.

## PHASE 5 — Fonctionnalités

- Connecter les pages à PostgreSQL.
- Ajouter les catégories.
- Ajouter les photographies.
- Intégrer WhatsApp.
- Vérifier les informations.

## PHASE 6 — Administration

Si cette fonctionnalité est retenue pour la première livraison :

- Créer l'authentification.
- Protéger les routes.
- Créer les formulaires.
- Gérer les produits.
- Gérer les images.
- Gérer les catégories.

## PHASE 7 — Tests et déploiement

- Tests fonctionnels.
- Tests de sécurité.
- Tests mobiles.
- Sauvegardes.
- Publication.
- HTTPS.
- Validation finale.

# 25. CONCLUSION

L'architecture technique d'AsYouWant repose sur une combinaison de technologies adaptées à un projet web évolutif.

FastAPI assurera le traitement des requêtes, Jinja2 générera les pages HTML, Tailwind CSS assurera la présentation et PostgreSQL conservera les données.

SQLAlchemy et Alembic faciliteront respectivement l'accès aux données et l'évolution de leur structure.

La priorité technique immédiate est de terminer la configuration de PostgreSQL, de vérifier la connexion depuis Python, puis de créer une première application FastAPI fonctionnelle.

Le développement devra rester progressif et respecter le périmètre fonctionnel défini dans le DPR.

Toute évolution importante de l'application devra être accompagnée d'une mise à jour de ce document technique.

**Fin du document TPR.**
