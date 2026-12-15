# AsYouWant — Rapport de sécurité

Date : 2026-12-15

## Corrections appliquées

### P0 — Critique
- [x] Fail-fast sur `SECRET_KEY` et `ADMIN_PASSWORD` (app/config.py)
      → l'app refuse de démarrer sans .env complet, aucun fallback
- [x] `.env` créé (permissions 600), secrets générés avec `secrets.token_urlsafe`
- [x] Mot de passe par défaut retiré du README

### P1 — Élevé
- [x] Cookie admin : `Secure` (prod), `path="/admin"`, `HttpOnly`, `SameSite=lax`
- [x] Headers : CSP, HSTS (prod), Permissions-Policy, X-Content-Type-Options,
      X-Frame-Options, Referrer-Policy
- [x] CSRF sur `/admin/login` documenté comme volontairement omis (design)

### P2 — Moyen
- [x] 191 tests passent, 0 régression
- [x] `pip-audit` : 0 CVE
- [x] `bandit` : 0 HIGH, 0 MEDIUM
- [x] `/health` : pas de fuite d'info sensible
- [x] Rate limiting `/admin/login` : 5/5min/IP (in-memory)
- [x] Fixture pytest autouse pour reset le compteur entre tests

## État actuel

| Composant | État |
|---|---|
| Secrets | .env (600), 48/18 bytes URL-safe |
| Cookie admin | HttpOnly, SameSite=lax, Path=/admin, Max-Age=28800 |
| CSP | script-src 'self' 'nonce-...' (nonce par requête, sans unsafe-inline), style-src 'self' 'unsafe-inline' https://fonts.googleapis.com (attributs style=), object-src 'none', frame-ancestors 'self' |
| HSTS | inactif en dev, actif en prod |
| Rate limiting login | 5/5min/IP (in-memory, par process) |
| DB | SQLite fallback (à migrer vers PostgreSQL) |
| Tests | 191 passed, 4 skipped (PostgreSQL) |

## Prochaines étapes

- [ ] Déploiement : Nginx + Certbot HTTPS + UFW
- [ ] `ENV=production` (active Secure + HSTS)
- [ ] PostgreSQL réel + sauvegardes pg_dump
- [ ] Durcir CSP (retirer 'unsafe-inline')


## Couche déploiement (A + B + C)

### A — Nginx + HTTPS + UFW + systemd
- [x] Nginx reverse-proxy (HTTP → HTTPS, headers de sécurité Nginx)
- [x] Cert auto-signé /etc/nginx/ssl/asyouwant.{crt,key} (10 ans)
- [x] UFW : deny incoming, allow 22/80/443
- [x] Service systemd `asyouwant.service` (uvicorn, --proxy-headers)
- [x] `ENV=production` → cookie Secure + HSTS actifs

### B — PostgreSQL + backups
- [x] PostgreSQL 18.4, user `asyouwant_user`, DB `asyouwant_db` (UTF8)
- [x] Migrations Alembic sur PostgreSQL (`b3d4e5f6a7c8 head`, 5 tables)
- [x] Seed : 8 produits, 4 catégories, 7 témoignages
- [x] Backup `pg_dump -Fc` quotidien à 2h (`/etc/cron.d/asyouwant-backup`)
- [x] PG écoute uniquement sur 127.0.0.1:5432 et [::1]:5432

### C — CSP nonces
- [x] Middleware génère un nonce par requête (`secrets.token_urlsafe(16)`)
- [x] CSP `script-src 'self' 'nonce-...'` (sans unsafe-inline)
- [x] Nonce injecté dans `base.html` sur le seul script inline (FOUC)
- [x] `style-src 'unsafe-inline'` conservé pour les 48 attributs style=
- [x] `conftest.py` force ENV=test (cookie sans Secure en HTTP)

## Pièges rencontrés (pour la postérité)

1. **`ENV=production` + cookie `Secure` + TestClient HTTP** → le cookie n'est pas renvoyé → tests admin cassent. Fix : `os.environ["ENV"] = "test"` dans `conftest.py` avant tout import de `app`.
2. **Alembic lit `DATABASE_URL` depuis `.env`** → si `.env` pointe sur SQLite au moment de `alembic upgrade head`, la migration s'applique à SQLite (d'où `Context impl SQLiteImpl`). Vérifier `Context impl PostgresqlImpl` avant de valider.
3. **Uvicorn prend ~6s à démarrer** → `sleep 2 && curl` donne un faux 502. Utiliser `until curl ... /health; do sleep 0.5; done`.
4. **Glob `*.dump` avec `sudo -u postgres`** → le glob est étendu par le shell de l'utilisateur (qui n'a pas la perm de lire le dossier). Utiliser `sudo -u postgres bash -c '...'` ou un nom exact.
