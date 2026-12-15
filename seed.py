"""Jeu de données de démonstration pour AsYouWant.

Usage :
    python seed.py            # insère les données si la base est vide
    python seed.py --reset    # vide les tables puis réinsère les données

Les photographies référencées se trouvent dans app/static/images/products/.
Les données de démonstration sont des exemples : l'atelier remplacera par
ses propres créations via l'espace d'administration (à venir).
"""

import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import select  # noqa: E402

from app.database import SessionLocal  # noqa: E402
from app.models import Category, Product, ProductImage, Testimonial  # noqa: E402
from app.utils import slugify, STATUS_AVAILABLE, STATUS_MADE_TO_ORDER  # noqa: E402

CATEGORIES = [
    {
        "name": "Robes",
        "slug": "robes",
        "description": (
            "Robes longues, midi ou bustier : des coupes élégantes confectionnées "
            "à la main en wax, ankara et tissus nobles."
        ),
    },
    {
        "name": "Ensembles",
        "slug": "ensembles",
        "description": (
            "Deux-pièces coordonnés pour le bureau, les cérémonies et le quotidien : "
            "haut et bas assortis, finitions soignées."
        ),
    },
    {
        "name": "Chemises & Hauts",
        "slug": "chemises-hauts",
        "description": (
            "Chemises, tops et blouses en imprimés africains : des pièces faciles "
            "à porter qui réveillent toutes les tenues."
        ),
    },
    {
        "name": "Accessoires",
        "slug": "accessoires",
        "description": (
            "Foulards toghu, headwraps et pièces assorties pour compléter votre look "
            "avec une touche d'élégance camerounaise."
        ),
    },
]

PRODUCTS = [
    {
        "name": "Robe Kumba",
        "category": "robes",
        "price": Decimal("35000"),
        "currency": "XAF",
        "status": STATUS_AVAILABLE,
        "is_featured": True,
        "rank_score": 98,
        "description": (
            "Robe longue en wax ochre et orange, manches bouffantes et ceinture assortie. "
            "Une pièce affirmée qui accompagne les cérémonies comme les soirées. "
            "Confectionnée à la main, doublée, avec fermeture invisible dans le dos."
        ),
        "images": [
            ("images/products/robe-kumba-1.jpg", "Robe Kumba en wax ochre et orange, vue de face", True),
            ("images/products/robe-kumba-2.jpg", "Détail du motif wax et de la ceinture de la robe Kumba", False),
        ],
    },
    {
        "name": "Robe Njangi",
        "category": "robes",
        "price": Decimal("38000"),
        "currency": "XAF",
        "status": STATUS_AVAILABLE,
        "is_featured": True,
        "rank_score": 91,
        "description": (
            "Robe longue en tissu indigo à rayures, col rond et fente latérale. "
            "Une élégance sobre rehaussée de bijoux dorés, parfaite pour les rendez-vous "
            "importants comme pour le bureau."
        ),
        "images": [
            ("images/products/robe-njangi.jpg", "Robe Njangi indigo à rayures portée par un modèle", True),
        ],
    },
    {
        "name": "Robe Édéa",
        "category": "robes",
        "price": None,
        "currency": "XAF",
        "status": STATUS_MADE_TO_ORDER,
        "is_featured": True,
        "rank_score": 94,
        "description": (
            "Robe de cérémonie en dégradé terracotta et or, coup fluide et traine légère. "
            "Confectionnée entièrement sur commande selon vos mesures — prix établi avec "
            "l'atelier selon le tissu choisi."
        ),
        "images": [
            ("images/products/robe-edea.jpg", "Robe Édéa de cérémonie en dégradé terracotta et or", True),
        ],
    },
    {
        "name": "Ensemble Douala",
        "category": "ensembles",
        "price": Decimal("42000"),
        "currency": "XAF",
        "status": STATUS_AVAILABLE,
        "is_featured": True,
        "rank_score": 88,
        "description": (
            "Ensemble deux pièces : veste courte et pantalon large en wax jaune et teal. "
            "Un look moderne et coloré qui s'accorde aussi bien avec des talons qu'avec "
            "des sandales plates."
        ),
        "images": [
            ("images/products/ensemble-douala.jpg", "Ensemble Douala en wax jaune et teal, veste et pantalon large", True),
        ],
    },
    {
        "name": "Ensemble Bamenda",
        "category": "ensembles",
        "price": Decimal("45000"),
        "currency": "XAF",
        "status": STATUS_MADE_TO_ORDER,
        "is_featured": False,
        "rank_score": 82,
        "description": (
            "Ensemble deux pièces chic en imprimé géométrique noir et blanc : blazer "
            "structuré et jupe crayon. Confectionné sur commande, ajusté à vos mesures."
        ),
        "images": [
            ("images/products/ensemble-bamenda.jpg", "Ensemble Bamenda en imprimé géométrique noir et blanc", True),
        ],
    },
    {
        "name": "Chemise Wouri",
        "category": "chemises-hauts",
        "price": Decimal("28000"),
        "currency": "XAF",
        "status": STATUS_AVAILABLE,
        "is_featured": False,
        "rank_score": 78,
        "description": (
            "Robe-chemise en imprimé ankara brun et crème, boutonnage complet et ceinture "
            "amovible. Se porte ouverte sur un haut simple ou fermée comme une robe."
        ),
        "images": [
            ("images/products/chemise-wouri.jpg", "Robe-chemise Wouri en imprimé ankara brun et crème", True),
        ],
    },
    {
        "name": "Top Sawa",
        "category": "chemises-hauts",
        "price": Decimal("18000"),
        "currency": "XAF",
        "status": STATUS_AVAILABLE,
        "is_featured": False,
        "rank_score": 74,
        "description": (
            "Top à épaules dénudées en wax multicolore, volants sur les manches. "
            "S'associe à un pantalon sobre ou à une jupe pour un look festif."
        ),
        "images": [
            ("images/products/top-sawa.jpg", "Top Sawa à épaules dénudées en wax multicolore", True),
        ],
    },
    {
        "name": "Foulard Toghu",
        "category": "accessoires",
        "price": Decimal("12000"),
        "currency": "XAF",
        "status": STATUS_AVAILABLE,
        "is_featured": False,
        "rank_score": 70,
        "description": (
            "Foulard en tissu toghu rouge et noir brodé de motifs dorés, héritage des "
            "chefferies de l'Ouest. Porté en headwrap, en foulard de cou ou en pareo."
        ),
        "images": [
            ("images/products/foulard-toghu.jpg", "Foulard Toghu rouge et noir plié, broderies dorées", True),
        ],
    },
]


# Témoignages de démonstration : l'atelier les remplacera par ses
# avis réels depuis l'espace d'administration (/admin).
TESTIMONIALS = [
    {
        "author_name": "Marlyse Ngo Bassong",
        "author_role": "Cliente — Douala, Bonamoussadi",
        "rating": 5,
        "is_published": True,
        "position": 1,
        "quote": (
            "J'ai commandé la Robe Kumba pour un mariage et tout le monde m'a demandé "
            "l'adresse de l'atelier. La coupe tombe parfaitement, le wax est magnifique "
            "et les finitions sont dignes d'une grande maison."
        ),
    },
    {
        "author_name": "Clarisse Etoundi",
        "author_role": "Cliente — Yaoundé, Bastos",
        "rating": 5,
        "is_published": True,
        "position": 2,
        "quote": (
            "L'écoute est remarquable : j'ai décrit mon idée sur WhatsApp avec deux photos, "
            "et l'atelier m'a proposé un tissu encore plus beau que ce que j'imaginais. "
            "Ma Robe Édéa était prête dans les délais annoncés."
        ),
    },
    {
        "author_name": "Serge Kamdem",
        "author_role": "Client — Bafoussam",
        "rating": 5,
        "is_published": True,
        "position": 3,
        "quote": (
            "J'ai offert l'Ensemble Douala à ma femme pour notre anniversaire. Emballage "
            "soigné, taille juste au millimètre et un suivi à chaque étape sur WhatsApp. "
            "Du grand art."
        ),
    },
    {
        "author_name": "Nadège Mballa",
        "author_role": "Cliente — Kribi",
        "rating": 4,
        "is_published": True,
        "position": 4,
        "quote": (
            "La Robe Njangi est devenue ma tenue préférée du bureau : élégante, confortable, "
            "et le tissu ne se déforme pas après plusieurs lavages. Je reviendrai pour "
            "un ensemble sur mesure."
        ),
    },
    {
        "author_name": "Stéphanie Tchoumi",
        "author_role": "Cliente — Bangangté",
        "rating": 5,
        "is_published": True,
        "position": 5,
        "quote": (
            "Le foulard toghu que j'ai reçu est encore plus riche en vrai : les broderies "
            "dorées sont superbes. On sent le respect du tissu et de la tradition."
        ),
    },
    {
        "author_name": "Aurélie Mfangnia",
        "author_role": "Cliente — Paris (diaspora)",
        "rating": 5,
        "is_published": True,
        "position": 6,
        "quote": (
            "Même depuis la France, tout s'est passé simplement : mesures par WhatsApp, "
            "photos de l'avancement, livraison par la famille sur place. Ma robe de "
            "cérémonie valait chaque centime."
        ),
    },
    {
        "author_name": "Cliente en attente",
        "author_role": "Témoignage soumis via la page contact",
        "rating": 5,
        "is_published": False,
        "position": 0,
        "quote": (
            "Exemple de témoignage en attente de modération : publiez-le depuis l'espace "
            "d'administration pour l'afficher sur le site."
        ),
    },
]


def seed(reset: bool = False) -> None:
    """Insère les catégories et produits de démonstration."""
    db = SessionLocal()
    try:
        if reset:
            deleted_images = db.query(ProductImage).delete()
            deleted_products = db.query(Product).delete()
            deleted_categories = db.query(Category).delete()
            deleted_testimonials = db.query(Testimonial).delete()
            db.commit()
            print(
                f"Tables vidées : {deleted_categories} catégories, "
                f"{deleted_products} produits, {deleted_images} images, "
                f"{deleted_testimonials} témoignages."
            )

        existing = db.scalar(select(Product).limit(1))
        if existing:
            print("La base contient déjà des produits : rien à insérer.")
            print("Astuce : relancez avec --reset pour remplacer les données.")
            return

        categories_by_slug: dict[str, Category] = {}
        for category_data in CATEGORIES:
            category = Category(**category_data)
            db.add(category)
            categories_by_slug[category.slug] = category
        db.flush()

        for product_data in PRODUCTS:
            images = product_data.pop("images")
            category_slug = product_data.pop("category")
            product = Product(
                slug=slugify(product_data["name"]),
                category_id=categories_by_slug[category_slug].id,
                **product_data,
            )
            db.add(product)
            db.flush()
            for position, (path, alt, is_primary) in enumerate(images):
                db.add(
                    ProductImage(
                        product_id=product.id,
                        image_path=path,
                        alt_text=alt,
                        position=position,
                        is_primary=is_primary,
                    )
                )

        for testimonial_data in TESTIMONIALS:
            db.add(Testimonial(**testimonial_data))

        db.commit()
        print(
            f"Seed terminé : {len(CATEGORIES)} catégories, {len(PRODUCTS)} produits, "
            f"{len(TESTIMONIALS)} témoignages."
        )
    finally:
        db.close()


if __name__ == "__main__":
    seed(reset="--reset" in sys.argv)
