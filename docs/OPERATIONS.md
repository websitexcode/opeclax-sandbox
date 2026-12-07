# Operations

Run these commands from `/opt/sanddesk`.

## Inspect and follow logs

```bash
docker compose ps
docker compose logs -f --tail=200 app
docker compose logs -f --tail=200 db
```

## Restart and deploy updates

```bash
git pull
docker compose up -d --build
docker compose ps
curl -fsS http://127.0.0.1:3000/api/health
```

Review release notes and back up the database before schema changes.

## Database backup

```bash
docker compose exec -T db sh -c 'exec mysqldump -u root -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE"' > "sanddesk-$(date +%F).sql"
```

Copy backups off the VPS and restrict their permissions. Test restoration periodically.

## Restore (destructive to current database contents)

Stop the app first, then restore a known-good SQL dump into the intended database. Verify the target database and backup file before running a restore. Do not overwrite production data without an approved recovery plan.

## Stop and start

```bash
docker compose down
docker compose up -d
```

The named database volume is retained by `docker compose down`.

**Warning:** `docker compose down -v` removes the named MySQL volume and deletes persisted database data. Do not use it unless intentionally destroying the database.

## Security maintenance

- Keep Ubuntu, Docker, and Nginx patched.
- Keep SSH restricted; prefer key-based authentication.
- Allow inbound 80/443 and restrict SSH to trusted source IPs where practical.
- Keep `.env` readable only by the deployment operator (`chmod 600 .env`).
- Rotate exposed secrets and revoke old credentials.
- Store encrypted database backups away from the VPS.
