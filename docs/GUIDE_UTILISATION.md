# GUIDE D'UTILISATION — Atelier AsYouWant

Ce guide s'adresse au gestionnaire de l'atelier. Il explique comment consulter
le site, vérifier les informations et configurer le contact WhatsApp.

## 1. Consulter le site

| Page | Contenu |
|---|---|
| **Accueil** (`/`) | Héro vidéo, compteurs, **podium des meilleurs modèles**, nouveautés, vidéo de l'atelier, témoignages |
| **Podium** (`/podium`) | Palmarès complet : Top 3 médaillé et classement classé |
| **Catalogue** (`/catalogue`) | Toutes les créations, avec recherche et filtres |
| **Fiche produit** (`/articles/...`) | Photo, prix, description, bouton de commande |
| **Catégorie** (`/categorie/...`) | Articles d'une seule catégorie |
| **L'Atelier** (`/atelier`) | Histoire, savoir-faire et vidéo des coulisses |
| **Contact** (`/contact`) | Coordonnées, horaires et témoignages |

Le site s'adapte automatiquement aux téléphones, tablettes et ordinateurs.

## 2. Recevoir les commandes sur WhatsApp

1. Un visiteur clique sur un bouton WhatsApp (carte produit, fiche, page contact
   ou bouton vert en bas à droite).
2. WhatsApp s'ouvre avec un message déjà rédigé, par exemple :
   *« Bonjour, je suis intéressé(e) par le modèle « Robe Kumba » présenté sur
   votre site. Pouvez-vous me communiquer son prix et sa disponibilité ? »*
3. Le visiteur envoie le message ; vous répondez directement dans WhatsApp pour
   convenir des mesures, du tissu, du prix et du délai.

**Important** : vérifiez régulièrement vos messages WhatsApp et répondez sous
24 h pour ne perdre aucune demande.

## 3. Configurer le numéro WhatsApp

Le numéro est défini dans le fichier `.env` du projet :

```dotenv
WHATSAPP_NUMBER=237690123456
```

- Format **international**, sans « + », sans espaces (237 pour le Cameroun).
- Après modification, redémarrez l'application.
- **Testez toujours** un bouton WhatsApp après avoir changé le numéro.

Les autres informations affichées (téléphone, e-mail, adresse, horaires) se
modifient dans le même fichier : `CONTACT_PHONE_DISPLAY`, `CONTACT_EMAIL`,
`ATELIER_ADDRESS`, `OPENING_HOURS`.

## 4. Les données de démonstration

La version livrée contient 4 catégories et 8 produits d'exemple (photos
générées, prix indicatifs en FCFA) pour montrer le site rempli.

Avant la mise en ligne réelle, deux options :

- **Sans données fictives** : ne lancez pas `python seed.py` — le catalogue
  s'affichera vide avec un message d'accueil propre.
- **Avec les exemples** : lancez `python seed.py`, puis remplacez
  progressivement les informations par celles de l'atelier.

## 5. Gérer le catalogue vous-même : l'espace d'administration (/admin)

Depuis la version 4, l'atelier gère son contenu sans développeur :

1. Ouvrez `http://votre-site/admin` et saisissez le mot de passe
   (`ADMIN_PASSWORD` du fichier `.env` — valeur de démonstration :
   `AsYouWant-Admin-2026`, **à remplacer absolument**).
2. **Modèles** : bouton « Nouveau modèle » ; pour modifier une pièce,
   icône crayon. Vous pouvez y régler :
   - la **visibilité** (masquer sans supprimer) ;
   - la **mise en avant** sur l'accueil ;
   - le **score de classement** (0 à 100) : c'est lui qui décide du podium —
     0 = hors classement, le score le plus élevé = N°1 ;
   - les **photos** : téléversement multiple, choix de l'image principale,
     suppression.
3. **Catégories** : création, renommage, suppression (les produits restent).
4. **Témoignages** : ajoutez les avis reçus sur WhatsApp, réglez la note (1 à
   5) et l'ordre ; seuls les témoignages **publiés** apparaissent sur le site —
   utilisez le tableau de bord pour approuver ou rejeter d'un clic.
5. **Déconnexion** : bouton dans la barre latérale ou en haut à droite.

> La session reste ouverte 8 heures. En cas d'oubli du mot de passe, modifiez
> `ADMIN_PASSWORD` dans `.env` puis redémarrez l'application.

## 6. Vérifications régulières recommandées

| Fréquence | Vérification |
|---|---|
| Chaque jour | Messages WhatsApp non lus |
| Chaque semaine | Photos et prix toujours exacts (via /admin) |
| Chaque semaine | Nouveaux témoignages à modérer |
| Chaque mois | Liens WhatsApp depuis un téléphone réel |
| Chaque trimestre | Sauvegarde restaurée avec succès (voir procédure) |

## 7. En cas de problème

- **Site inaccessible** : contactez le développeur (serveur ou hébergement).
- **« Prix sur demande »** : c'est normal pour les pièces confectionnées sur
  commande — le prix est discuté sur WhatsApp.
- **Erreur « Le service est momentanément indisponible »** : la base de
  données est momentanément injoignable ; réessayez quelques minutes plus tard.
