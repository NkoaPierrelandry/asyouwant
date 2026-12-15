# PROCÉDURE DE SAUVEGARDE ET RESTAURATION — AsYouWant

Conformément au TPR §22 : une sauvegarde n'est fiable que si sa restauration a
été testée. Les deux éléments à sauvegarder sont **la base PostgreSQL** et
**le dossier des images** `app/static/images/`.

## 1. Sauvegarde de la base (pg_dump)

```bash
pg_dump -U asyouwant_user -h localhost -d asyouwant_db -F c -f asyouwant_backup.dump
```

- `-F c` : format personnalisé compressé (recommandé).
- Saisir le mot de passe de `asyouwant_user` (ou configurer `.pgpass`).

Automatisation (cron, chaque nuit à 02h30) :

```bash
crontab -e
# 30 2 * * * pg_dump -U asyouwant_user -h localhost -d asyouwant_db -F c -f /var/backups/asyouwant/asyouwant_$(date +\%Y\%m\%d).dump
```

Conservation recommandée : 7 sauvegardes quotidiennes + 4 hebdomadaires,
stockées **hors du serveur** (disque externe, cloud) si possible.

## 2. Sauvegarde des images

```bash
tar -czf asyouwant_images_$(date +%Y%m%d).tar.gz -C app/static images
```

Les chemins référencés dans la table `product_images` doivent rester
identiques après restauration — conservez l'arborescence `images/`.

## 3. Restauration de la base

```bash
pg_restore -U asyouwant_user -h localhost -d asyouwant_db --clean --if-exists asyouwant_backup.dump
```

**Attention** : `--clean` supprime les objets existants de la base cible avant
de restaurer. Vérifiez toujours la base visée et gardez une sauvegarde
préalable avant toute restauration (TPR §22.2).

Restauration des images :

```bash
tar -xzf asyouwant_images_YYYYMMDD.tar.gz -C app/static
```

## 4. Test de restauration (mensuel)

```bash
# 1. Créer une base de test
sudo -u postgres psql -c "CREATE DATABASE asyouwant_test;"

# 2. Restaurer dans cette base
pg_restore -U asyouwant_user -h localhost -d asyouwant_test --clean --if-exists asyouwant_backup.dump

# 3. Vérifier le contenu
sudo -u postgres psql -d asyouwant_test -c "SELECT COUNT(*) FROM products;"

# 4. Supprimer la base de test
sudo -u postgres psql -c "DROP DATABASE asyouwant_test;"
```

## 5. Points de vigilance

| Risque | Mesure |
|---|---|
| Perte du serveur | Copie externe des dumps et des images |
| Sauvegarde corrompue | Test de restauration mensuel |
| Secret divulgué dans un dump | Conserver les dumps hors de tout dépôt public |
| Espace disque saturé | Surveillance + rotation des sauvegardes |
| `.env` perdu | Conserver une copie sécurisée hors du serveur (sans le publier) |

## 6. Journal de sauvegarde conseillé

| Date | Type | Fichier | Taille | Restauration testée |
|---|---|---|---|---|
| AAAA-MM-JJ | Complète | asyouwant_backup.dump | — | Oui / Non |
