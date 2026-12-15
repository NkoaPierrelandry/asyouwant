"""Fonctions utilitaires métier : slugs, liens WhatsApp, formats d'affichage.

Ces fonctions sont volontairement pures afin d'être testées unitairement
(TPR §19.1 : slugs, prix, règles de disponibilité, liens WhatsApp).
"""

import re
import unicodedata
from decimal import Decimal
from urllib.parse import quote

# Statuts autorisés pour un produit (TPR §9.6 : valeurs définies).
STATUS_AVAILABLE = "available"
STATUS_MADE_TO_ORDER = "made_to_order"
STATUS_ARCHIVED = "archived"

ALLOWED_STATUSES = (STATUS_AVAILABLE, STATUS_MADE_TO_ORDER, STATUS_ARCHIVED)

# Libellés français affichés pour chaque statut.
STATUS_LABELS = {
    STATUS_AVAILABLE: "Disponible",
    STATUS_MADE_TO_ORDER: "Sur commande",
    STATUS_ARCHIVED: "Archivé",
}

# Message WhatsApp par défaut (DPR §10.5).
WHATSAPP_DEFAULT_MESSAGE = (
    "Bonjour, je suis intéressé(e) par le modèle présenté sur votre site. "
    "Pourriez-vous me communiquer davantage d'informations sur son prix "
    "et sa disponibilité ?"
)

WHATSAPP_PRODUCT_MESSAGE = (
    "Bonjour, je suis intéressé(e) par le modèle « {name} » présenté sur "
    "votre site. Pouvez-vous me communiquer son prix et sa disponibilité ?"
)

# Le lien vers la fiche est ajouté en fin de message lorsque l'URL absolue
# de la page est connue (v4.1 : le message reçu par l'atelier contient
# toujours le lien vers le modèle sélectionné).
WHATSAPP_PRODUCT_LINK_SUFFIX = "\n\nVoici le lien de la pièce : {url}"

CURRENCY_LABELS = {
    "XAF": "FCFA",
    "EUR": "€",
    "USD": "$",
}


def slugify(value: str) -> str:
    """Convertit un texte en identifiant URL sûr.

    - supprime les accents (Robe Édéa -> robe-edea) ;
    - met en minuscules ;
    - remplace les caractères non alphanumériques par des tirets ;
    - évite les tirets consécutifs et les tirets en bordure.
    """
    if not value:
        return ""
    normalized = unicodedata.normalize("NFKD", value)
    without_accents = normalized.encode("ascii", "ignore").decode("ascii")
    lowered = without_accents.lower().strip()
    slug = re.sub(r"[^a-z0-9]+", "-", lowered)
    return slug.strip("-")


def clean_whatsapp_number(number: str) -> str:
    """Nettoie un numéro de téléphone pour l'API wa.me.

    Supprime « + », espaces, tirets, parenthèses et points ; conserve les
    chiffres uniquement. Lève ValueError si le résultat est vide ou ne
    contient pas entre 8 et 15 chiffres (format international E.164).
    """
    if not number:
        raise ValueError("Le numéro WhatsApp est vide.")
    digits = re.sub(r"\D", "", number)
    if not 8 <= len(digits) <= 15:
        raise ValueError(
            "Le numéro WhatsApp doit contenir entre 8 et 15 chiffres "
            "au format international."
        )
    return digits


def build_whatsapp_link(number: str, message: str) -> str:
    """Construit un lien https://wa.me avec un message prérempli (TPR §15).

    Le message est encodé pour une URL ; le visiteur reste celui qui envoie
    le message depuis WhatsApp.
    """
    digits = clean_whatsapp_number(number)
    return f"https://wa.me/{digits}?text={quote(message)}"


def whatsapp_message_for_product(product_name: str, product_url: str | None = None) -> str:
    """Retourne le message prérempli pour une fiche produit.

    Lorsque l'URL absolue de la fiche est fournie (v4.1), elle est ajoutée
    au message : l'atelier reçoit le lien direct vers le modèle choisi,
    sans avoir à le demander au client.
    """
    message = WHATSAPP_PRODUCT_MESSAGE.format(name=product_name)
    if product_url:
        message += WHATSAPP_PRODUCT_LINK_SUFFIX.format(url=product_url)
    return message


def build_product_absolute_url(request_or_url, slug: str) -> str | None:
    """Construit l'URL absolue d'une fiche produit (v4.1).

    Accepte soit un objet Request FastAPI (cas des routes), soit une URL
    de base déjà formée (« https://mon-site.cm/ »). Retourne None si la
    base est indisponible : le message reste alors fonctionnel sans lien.
    """
    base_url = None
    if request_or_url is None:
        return None
    if hasattr(request_or_url, "base_url"):
        base_url = str(request_or_url.base_url)
    elif isinstance(request_or_url, str):
        base_url = request_or_url
    if not base_url:
        return None
    return base_url.rstrip("/") + "/articles/" + slug


def is_price_valid(price: Decimal | None) -> bool:
    """Un prix fourni doit être positif ou nul ; None signifie « sur demande »."""
    if price is None:
        return True
    return price >= Decimal("0")


def format_price(price: Decimal | None, currency: str = "XAF") -> str:
    """Formate un prix pour l'affichage.

    - None -> « Prix sur demande » ;
    - montant entier -> sans décimales (35 000 FCFA) ;
    - sinon deux décimales (1 250,50 €).
    """
    if price is None:
        return "Prix sur demande"

    if price < 0:
        raise ValueError("Le prix ne peut pas être négatif.")

    symbol = CURRENCY_LABELS.get(currency.upper(), currency.upper())
    quantized = price.quantize(Decimal("0.01"))

    if quantized == quantized.to_integral_value():
        amount = f"{int(quantized.to_integral_value()):,}".replace(",", " ")
        return f"{amount} {symbol}"

    whole, cents = f"{quantized:.2f}".split(".")
    whole = f"{int(whole):,}".replace(",", " ")
    return f"{whole},{cents} {symbol}"


def status_label(status: str) -> str:
    """Retourne le libellé français d'un statut, ou le statut brut."""
    return STATUS_LABELS.get(status, status)


def is_status_allowed(status: str) -> bool:
    """Vérifie que le statut fait partie des valeurs définies."""
    return status in ALLOWED_STATUSES
