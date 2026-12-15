
# DETAILED PROJECT REPORT (DPR)
# PROJET AsYouWant

**Titre :** Conception et développement d'une plateforme numérique pour un atelier de couture  
**Nom du projet :** AsYouWant  
**Version :** 1.0  
**Date :** Décembre 2026  
**Zone de lancement :** Cameroun  
**Langue principale :** Français  
**Statut :** Document de cadrage du projet

---

# TABLE DES MATIÈRES

1. Résumé exécutif
2. Présentation du projet
3. Contexte et justification
4. Problématique
5. Vision et mission
6. Objectifs
7. Étude des utilisateurs
8. Analyse des besoins
9. Périmètre fonctionnel
10. Description détaillée des fonctionnalités
11. Parcours utilisateurs
12. Identité visuelle et expérience utilisateur
13. Organisation du projet
14. Méthodologie de développement
15. Ressources nécessaires
16. Modèle économique
17. Analyse des risques
18. Sécurité et confidentialité
19. Critères de réussite
20. Livrables
21. Perspectives d'évolution
22. Hypothèses et contraintes
23. Conclusion

---

# 1. RÉSUMÉ EXÉCUTIF

AsYouWant est un projet de conception et de développement d'une plateforme web destinée à moderniser la présentation commerciale d'un atelier de couture et à faciliter les interactions entre cet atelier et ses clients.

Le projet consiste à développer un site web professionnel permettant de présenter les vêtements confectionnés par l'atelier, de mettre en valeur ses réalisations, de communiquer les informations essentielles et de faciliter les demandes de renseignements ou de commandes.

La plateforme sera accessible depuis un navigateur web, aussi bien sur ordinateur que sur smartphone et tablette.

L'objectif initial n'est pas de construire une plateforme de commerce électronique complexe, mais de mettre à disposition de l'atelier un espace numérique professionnel, simple à utiliser et facilement partageable.

Le visiteur pourra consulter les créations, examiner les photographies, découvrir les caractéristiques des articles et contacter directement l'atelier par WhatsApp.

Le projet sera développé à partir d'une architecture basée sur les technologies suivantes :

- Python pour la programmation backend.
- FastAPI pour le développement du serveur web.
- HTML pour la structure des pages.
- Tailwind CSS pour la conception graphique.
- Jinja2 pour le rendu dynamique des pages.
- PostgreSQL pour le stockage des données.
- SQLAlchemy pour la communication avec la base de données.
- Alembic pour la gestion des migrations.
- Uvicorn pour l'exécution de l'application.

À long terme, AsYouWant pourra évoluer vers une solution de gestion destinée aux ateliers de couture, avec des fonctionnalités de gestion des commandes, des clients, des stocks, des paiements et des activités quotidiennes.

Le projet constitue ainsi une première étape vers la création éventuelle d'une solution logicielle commercialisable auprès d'autres professionnels de la couture.

# 2. PRÉSENTATION DU PROJET

## 2.1. Identification

AsYouWant est une plateforme numérique conçue autour de l'activité d'un atelier de couture.

Elle doit permettre à l'atelier de présenter ses produits et ses services sur Internet, sans obliger les visiteurs à se déplacer physiquement pour découvrir les réalisations disponibles.

Le projet commence par la numérisation de la présentation commerciale de l'atelier.

## 2.2. Nature du projet

Le projet appartient principalement aux domaines suivants :

- Développement web.
- Transformation numérique des petites entreprises.
- Commerce numérique.
- Gestion de catalogue de produits.
- Communication et visibilité commerciale.

## 2.3. Description générale

La plateforme sera organisée autour d'une vitrine présentant les créations de l'atelier.

Chaque vêtement pourra être accompagné de plusieurs informations :

- Nom du modèle.
- Photographie.
- Description.
- Catégorie.
- Prix, si celui-ci est communiqué.
- Disponibilité.
- Possibilité de réalisation sur commande.

Le visiteur pourra ensuite contacter l'atelier pour obtenir davantage d'informations.

La plateforme ne devra pas nécessairement traiter elle-même les paiements ou confirmer automatiquement les commandes dans sa première version.

# 3. CONTEXTE ET JUSTIFICATION

## 3.1. Contexte général

La transformation numérique modifie progressivement les habitudes de consommation.

Les clients utilisent de plus en plus les téléphones et les plateformes numériques pour découvrir des produits, comparer des offres et contacter des vendeurs.

Les petites entreprises peuvent également tirer profit de cette évolution.

Dans le domaine de la couture, les réseaux sociaux permettent déjà de présenter des réalisations. Cependant, les publications sont souvent dispersées et ne constituent pas toujours un catalogue organisé.

Un client peut découvrir un modèle dans une ancienne publication sans retrouver facilement son prix, sa description ou sa disponibilité.

## 3.2. Situation de départ

L'atelier concerné possède :

- Une activité physique de couture.
- Des vêtements déjà confectionnés.
- Des créations pouvant être présentées à de futurs clients.
- Une activité commerciale reposant notamment sur les échanges directs avec les clients.

Il existe donc une possibilité de valoriser davantage les réalisations de l'atelier grâce à un espace numérique centralisé.

## 3.3. Justification du projet

La création d'AsYouWant est justifiée par plusieurs besoins :

1. Améliorer la visibilité de l'atelier.
2. Centraliser les photographies et les informations sur les vêtements.
3. Faciliter la découverte des créations.
4. Simplifier la prise de contact.
5. Donner une image plus professionnelle à l'activité.
6. Préparer une éventuelle digitalisation plus poussée de l'atelier.

# 4. PROBLÉMATIQUE

L'absence d'une vitrine numérique structurée peut limiter la visibilité des créations et rendre leur présentation moins organisée.

Les informations concernant les modèles peuvent être dispersées entre les conversations, les publications sur les réseaux sociaux et les échanges directs.

La problématique principale est donc :

**Comment concevoir une plateforme numérique accessible et simple d'utilisation permettant à un atelier de couture de présenter efficacement ses créations, d'améliorer sa visibilité et de faciliter la réception des demandes de clients ?**

Les questions secondaires sont :

- Comment organiser les créations dans un catalogue ?
- Comment permettre aux visiteurs de retrouver facilement un modèle ?
- Comment intégrer un moyen de contact rapide ?
- Comment rendre le site utilisable sur les téléphones ?
- Comment faciliter les futures mises à jour du catalogue ?
- Comment construire une architecture pouvant accueillir de nouvelles fonctionnalités ?

# 5. VISION ET MISSION

## 5.1. Vision

Faire d'AsYouWant une solution numérique de référence pour la présentation et, à terme, la gestion des activités des ateliers de couture.

## 5.2. Mission

Fournir aux ateliers de couture un outil numérique accessible permettant de présenter leurs réalisations, d'améliorer leur communication commerciale et de simplifier leurs interactions avec les clients.

## 5.3. Valeurs du projet

- Simplicité.
- Élégance.
- Accessibilité.
- Professionnalisme.
- Fiabilité.
- Évolutivité.
- Adaptation aux réalités locales.

# 6. OBJECTIFS

## 6.1. Objectif général

Concevoir et développer une plateforme web responsive permettant à l'atelier AsYouWant de présenter ses créations et de recevoir des demandes de renseignements ou de commandes par WhatsApp.

## 6.2. Objectifs spécifiques

- Créer une identité numérique pour l'atelier.
- Développer une page d'accueil professionnelle.
- Mettre en place un catalogue de vêtements.
- Permettre la consultation détaillée de chaque création.
- Intégrer les photographies réelles des vêtements.
- Ajouter des catégories de produits.
- Afficher les prix lorsque ceux-ci sont disponibles.
- Faciliter la prise de contact par WhatsApp.
- Adapter l'interface aux différents appareils.
- Mettre en place une base de données relationnelle.
- Préparer une architecture évolutive.
- Prévoir ultérieurement un espace d'administration.

## 6.3. Résultats attendus

À la fin de la première phase :

- L'atelier disposera d'une adresse web partageable.
- Les créations pourront être consultées en ligne.
- Les visiteurs pourront contacter directement l'atelier.
- Le catalogue sera organisé et facilement consultable.
- L'application disposera d'une base technique évolutive.

# 7. ÉTUDE DES UTILISATEURS

## 7.1. Visiteurs

Les visiteurs sont les personnes qui consultent le site.

Ils doivent pouvoir :

- Accéder à la page d'accueil.
- Consulter les différentes créations.
- Parcourir les catégories.
- Consulter les détails d'un vêtement.
- Connaître les informations disponibles.
- Contacter l'atelier.

Aucune création de compte ne sera nécessaire pour consulter le catalogue dans la première version.

## 7.2. Clients potentiels

Les clients potentiels sont les visiteurs qui manifestent un intérêt pour un modèle ou une réalisation personnalisée.

Ils pourront contacter l'atelier pour discuter :

- Du prix.
- De la disponibilité.
- Des tailles.
- Des mesures.
- Des modifications possibles.
- Des délais de confection.
- Des modalités de retrait ou de livraison.

## 7.3. Gestionnaire de l'atelier

Le gestionnaire est responsable des informations commerciales.

Il doit pouvoir fournir :

- Les photographies.
- Les descriptions.
- Les prix.
- Les catégories.
- Les disponibilités.
- Les informations de contact.

Un espace d'administration sécurisé pourra lui permettre de gérer ces informations sans intervention du développeur.

## 7.4. Administrateur technique

L'administrateur technique est responsable :

- Du fonctionnement de l'application.
- De la base de données.
- Des sauvegardes.
- Des mises à jour.
- De la sécurité.
- De l'hébergement.

# 8. ANALYSE DES BESOINS

## 8.1. Besoins fonctionnels

Le système devra permettre :

- La consultation de la page d'accueil.
- La consultation du catalogue.
- La consultation des catégories.
- L'affichage des détails d'un article.
- L'affichage des photographies.
- L'accès aux informations de l'atelier.
- L'ouverture d'une conversation WhatsApp.
- La navigation sur mobile et ordinateur.

## 8.2. Besoins non fonctionnels

### Performance

Les pages doivent se charger rapidement, notamment sur les connexions mobiles.

### Disponibilité

Le site doit être accessible à tout moment, sous réserve de la disponibilité de l'hébergement et du réseau.

### Sécurité

Les données sensibles et les accès administratifs doivent être protégés.

### Ergonomie

L'interface doit être compréhensible sans formation particulière.

### Compatibilité

Le site doit fonctionner sur les navigateurs modernes.

### Évolutivité

L'architecture doit permettre l'ajout progressif de nouvelles fonctionnalités.

### Maintenabilité

Le code doit être organisé afin de faciliter les corrections et les améliorations.

# 9. PÉRIMÈTRE FONCTIONNEL

## 9.1. Première version

La première version comprend :

1. Page d'accueil.
2. Présentation de l'atelier.
3. Catalogue de vêtements.
4. Catégories.
5. Fiches détaillées.
6. Galerie photographique.
7. Contact WhatsApp.
8. Interface responsive.
9. Stockage des informations dans PostgreSQL.

## 9.2. Fonctionnalités non prévues initialement

Les fonctionnalités suivantes ne sont pas prioritaires :

- Paiement en ligne.
- Panier d'achat.
- Gestion automatisée des livraisons.
- Application Android native.
- Comptabilité.
- Gestion de la paie.
- Gestion avancée des matières premières.
- Marketplace multi-ateliers.

Elles pourront être intégrées après validation de leur utilité.

# 10. DESCRIPTION DÉTAILLÉE DES FONCTIONNALITÉS

## 10.1. Page d'accueil

La page d'accueil sera le premier point de contact entre le visiteur et AsYouWant.

Elle devra contenir :

- Le logo ou nom de la marque.
- Une barre de navigation.
- Une section visuelle principale.
- Une présentation courte de l'atelier.
- Une sélection de créations.
- Un bouton permettant d'accéder au catalogue.
- Un bouton de contact.
- Un pied de page.

L'objectif est de donner immédiatement une impression professionnelle.

## 10.2. Catalogue

Le catalogue affichera les créations sous forme de cartes.

Chaque carte pourra contenir :

- Une photographie.
- Le nom du modèle.
- Une courte description.
- Le prix éventuel.
- Un bouton de consultation.

Les articles pourront être organisés en catégories.

Les catégories définitives seront déterminées avec l'atelier.

## 10.3. Fiche détaillée

Chaque création pourra posséder une page spécifique.

Cette page présentera :

- Le nom.
- Les photographies.
- La description complète.
- La catégorie.
- Le prix éventuel.
- Le statut de disponibilité.
- Le bouton WhatsApp.

## 10.4. Présentation de l'atelier

Cette page présentera :

- L'histoire de l'atelier, si elle est communiquée.
- Les activités.
- Les types de vêtements réalisés.
- Le savoir-faire.
- Les photographies autorisées.

## 10.5. Contact WhatsApp

Un bouton permettra d'ouvrir WhatsApp avec un message prérempli.

Exemple :

« Bonjour, je suis intéressé(e) par le modèle présenté sur votre site. Pourriez-vous me communiquer davantage d'informations sur son prix et sa disponibilité ? »

Pour une fiche particulière, le nom du modèle sera ajouté automatiquement.

Le message ne sera pas envoyé automatiquement : le visiteur devra confirmer son envoi dans WhatsApp.

# 11. PARCOURS UTILISATEURS

## 11.1. Parcours d'un visiteur

1. Le visiteur reçoit le lien du site.
2. Il ouvre la page d'accueil.
3. Il découvre les créations.
4. Il accède au catalogue.
5. Il sélectionne un modèle.
6. Il consulte les détails.
7. Il clique sur WhatsApp.
8. Il échange avec l'atelier.

## 11.2. Parcours d'une commande personnalisée

1. Le visiteur découvre l'atelier.
2. Il ouvre la page de contact.
3. Il contacte l'atelier.
4. Il explique son besoin.
5. L'atelier discute des mesures, du tissu et du prix.
6. Les conditions de réalisation sont convenues.
7. La commande est confirmée directement entre les deux parties.

# 12. IDENTITÉ VISUELLE ET EXPÉRIENCE UTILISATEUR

## 12.1. Direction artistique

L'identité visuelle proposée repose sur un style élégant, moderne et professionnel.

Palette envisagée :

- Noir profond.
- Anthracite.
- Beige.
- Ivoire.
- Doré discret.

Les photographies des vêtements doivent occuper une place importante.

## 12.2. Ergonomie

Le site sera conçu selon une approche mobile-first.

Cela signifie que l'expérience sur smartphone sera prise en compte dès la conception.

Les éléments devront être :

- Lisibles.
- Bien espacés.
- Faciles à toucher.
- Faciles à comprendre.
- Cohérents d'une page à l'autre.

## 12.3. Photographies

Les photographies réelles de l'atelier et de ses vêtements seront privilégiées.

Elles devront être correctement cadrées, optimisées et accompagnées de descriptions alternatives.

L'utilisation de photographies de personnes devra respecter les autorisations nécessaires.

# 13. ORGANISATION DU PROJET

## 13.1. Acteurs

| Acteur | Responsabilité |
|---|---|
| Responsable de l'atelier | Validation des informations et des produits |
| Développeur | Conception et réalisation technique |
| Administrateur | Maintenance et sécurité |
| Clients | Consultation et demandes de renseignements |

## 13.2. Répartition des responsabilités

Le responsable de l'atelier valide les contenus commerciaux.

Le développeur traduit les besoins en fonctionnalités techniques.

L'administrateur veille au bon fonctionnement de la solution.

# 14. MÉTHODOLOGIE DE DÉVELOPPEMENT

Le projet sera développé progressivement.

### Phase 1 : Cadrage

- Validation des besoins.
- Collecte des informations.
- Définition des catégories.
- Collecte des photographies.

### Phase 2 : Préparation technique

- Configuration de Python.
- Installation des dépendances.
- Configuration de PostgreSQL.
- Mise en place de FastAPI.
- Configuration de SQLAlchemy.

### Phase 3 : Conception de l'interface

- Définition de la palette.
- Conception de la navigation.
- Création des templates.
- Construction de la page d'accueil.

### Phase 4 : Développement fonctionnel

- Catalogue.
- Catégories.
- Fiches détaillées.
- Contact WhatsApp.
- Connexion à la base de données.

### Phase 5 : Tests

- Tests fonctionnels.
- Tests de navigation.
- Tests mobiles.
- Tests de sécurité.
- Tests de connexion à PostgreSQL.

### Phase 6 : Déploiement

- Choix de l'hébergement.
- Configuration de production.
- Mise en ligne.
- Activation HTTPS.
- Vérification finale.

### Phase 7 : Amélioration

- Collecte des retours.
- Corrections.
- Ajout progressif de fonctionnalités.

# 15. RESSOURCES NÉCESSAIRES

## 15.1. Ressources humaines

- Développeur.
- Responsable de l'atelier.
- Éventuellement photographe.
- Éventuellement responsable de communication.

## 15.2. Ressources matérielles

- Ordinateur.
- Smartphone ou appareil photo.
- Connexion Internet.
- Hébergement web.
- Éventuellement nom de domaine.

## 15.3. Ressources logicielles

- Kali Linux.
- Python.
- FastAPI.
- PostgreSQL.
- SQLAlchemy.
- Alembic.
- Jinja2.
- Tailwind CSS.
- Visual Studio Code.

## 15.4. Budget

Le budget définitif sera déterminé après le choix de l'hébergement, du nom de domaine et des éventuels services complémentaires.

Les technologies de développement retenues sont majoritairement libres ou gratuites. Les coûts d'exploitation devront néanmoins être évalués.

# 16. MODÈLE ÉCONOMIQUE

## 16.1. Première phase

La première version est destinée à soutenir l'activité de l'atelier.

Elle doit faciliter la présentation des produits et les échanges commerciaux.

## 16.2. Évolution commerciale

À terme, AsYouWant pourra devenir une solution proposée à plusieurs ateliers.

Les modèles de revenus envisageables sont :

- Paiement pour la création d'une vitrine.
- Abonnement mensuel.
- Abonnement annuel.
- Options supplémentaires payantes.
- Maintenance.
- Personnalisation graphique.
- Assistance technique.

Ces modèles devront être validés par une étude de marché et des échanges avec des ateliers potentiellement intéressés.

# 17. ANALYSE DES RISQUES

| Risque | Impact | Solution |
|---|---|---|
| Photographies de mauvaise qualité | Présentation peu attractive | Préparer les photos |
| Informations incorrectes | Perte de confiance | Validation par l'atelier |
| Mauvais numéro WhatsApp | Contacts perdus | Tests du lien |
| Perte de données | Perte du catalogue | Sauvegardes |
| Fuite de secrets | Compromission | Protection des variables |
| Hébergement inadapté | Indisponibilité | Choix d'un hébergeur compatible |
| Complexité excessive | Retard | Développement progressif |
| Faible visibilité | Peu de visiteurs | Communication numérique |

# 18. SÉCURITÉ ET CONFIDENTIALITÉ

La plateforme devra appliquer les principes suivants :

- Protection des identifiants.
- Utilisation de variables d'environnement.
- Protection des accès administratifs.
- Validation des formulaires.
- HTTPS en production.
- Sauvegardes régulières.
- Protection des fichiers téléversés.
- Collecte minimale des données personnelles.
- Respect des autorisations relatives aux photographies.

Le fichier `.env` ne devra jamais être publié dans un dépôt public.

# 19. CRITÈRES DE RÉUSSITE

Le projet sera considéré comme fonctionnel si :

- Le site est accessible publiquement.
- La page d'accueil fonctionne.
- Le catalogue affiche les produits.
- Les fiches détaillées fonctionnent.
- Les images sont correctement affichées.
- Le lien WhatsApp fonctionne.
- Le site est adapté aux smartphones.
- Les informations sont exactes.
- La base de données fonctionne.
- Les informations sensibles sont protégées.

# 20. LIVRABLES

Les livrables attendus sont :

1. Code source.
2. Fichier requirements.txt.
3. Configuration de l'application.
4. Base de données PostgreSQL.
5. Modèles SQLAlchemy.
6. Migrations Alembic.
7. Templates HTML.
8. Fichiers CSS.
9. Fichiers JavaScript éventuels.
10. Documentation technique.
11. Guide d'utilisation.
12. Procédure de sauvegarde.
13. Version déployée.

# 21. PERSPECTIVES D'ÉVOLUTION

Les évolutions suivantes pourront être étudiées :

## 21.1. Administration

Un espace sécurisé permettra de :

- Ajouter des vêtements.
- Modifier les informations.
- Supprimer ou désactiver des articles.
- Gérer les catégories.
- Ajouter des photographies.

## 21.2. Gestion commerciale

- Gestion des clients.
- Gestion des commandes.
- Historique des commandes.
- Gestion des devis.
- Suivi des paiements.
- Gestion des livraisons.

## 21.3. Gestion de l'atelier

- Gestion des matières premières.
- Gestion des tissus.
- Gestion des accessoires.
- Suivi de la production.
- Gestion des tâches.
- Suivi des délais.

## 21.4. Application mobile

Une application mobile pourra être développée lorsque les besoins le justifieront.

## 21.5. Solution multi-ateliers

À plus long terme, l'architecture pourra évoluer afin de permettre à plusieurs ateliers de disposer de leur propre espace.

Chaque atelier pourrait avoir :

- Son identité.
- Son catalogue.
- Ses produits.
- Ses commandes.
- Ses utilisateurs.
- Ses paramètres.

Cette évolution nécessitera une architecture multi-tenant et des règles strictes d'isolation des données.

# 22. HYPOTHÈSES ET CONTRAINTES

Les éléments suivants doivent encore être confirmés :

- Catégories définitives.
- Prix des articles.
- Modalités de disponibilité.
- Délais de confection.
- Adresse physique.
- Horaires.
- Livraison ou retrait.
- Politique de retouche.
- Nombre de photographies par produit.
- Inclusion immédiate d'un espace d'administration.
- Budget d'hébergement.

Le développement devra tenir compte des moyens techniques disponibles et de la qualité de la connexion Internet des utilisateurs.

# 23. CONCLUSION

AsYouWant représente une première étape dans la transformation numérique d'un atelier de couture.

La priorité est de proposer une vitrine professionnelle, simple et efficace, permettant aux visiteurs de découvrir les créations et de contacter facilement l'atelier.

Le projet sera construit progressivement afin d'éviter une complexité inutile.

La première version devra avant tout être fiable, agréable à consulter et réellement utile à l'activité.

Les retours de son utilisation permettront ensuite de déterminer les fonctionnalités à développer.

**Fin du document DPR.**
