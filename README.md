# Sanddesk OS

Sanddesk OS is a React + Express + tRPC application with Drizzle ORM and MySQL.

This repository includes the application source and deployment documentation for a full-stack Ubuntu VPS deployment using Docker Compose, MySQL 8.4, Nginx, and Let's Encrypt.

## Quick links

- [VPS deployment guide](DEPLOY-VPS.md)
- [Architecture overview](docs/ARCHITECTURE.md)
- [Operations, backups, and upgrades](docs/OPERATIONS.md)
- [Known integrations and limitations](docs/KNOWN-LIMITATIONS.md)
- [Environment variable template](.env.example)
- [Docker Compose stack](docker-compose.yml)
- [Nginx reverse-proxy template](deploy/nginx-sanddesk.conf)

## Stack

- Frontend: React + Vite
- Backend: Express + tRPC
- Database: MySQL via Drizzle ORM
- Runtime: Node.js 22
- Package manager: pnpm 10.18.0
- Deployment: Docker Compose

## Local development

Requirements: Node.js 22 and pnpm 10.18.0.

```bash
corepack enable
corepack prepare pnpm@10.18.0 --activate
pnpm install
pnpm dev
```

Use the environment variables required by the application. Database migrations are managed with Drizzle.

## Repository content status

The current GitHub branch contains deployment documentation and infrastructure templates. The original application source archive (`code.zip`) has not yet been committed to this repository. The Docker build therefore cannot run from a fresh `git clone` until the extracted application source (including `package.json`, `pnpm-lock.yaml`, `Dockerfile`, `client/`, and `server/`) is added.

## Production deployment

See [DEPLOY-VPS.md](DEPLOY-VPS.md) for the full procedure. The deployment guide expects an Ubuntu 22.04/24.04 VPS, a DNS A record for your domain, the application source tree, and valid credentials for the Manus services used by the current authentication/storage integrations.

**Important:** A successful container start and `/api/health` response do not prove that OAuth, external storage, or every product integration is configured. Review [Known integrations and limitations](docs/KNOWN-LIMITATIONS.md).

## Health check

The Express server exposes:

```text
GET /api/health
```

Expected response:

```json
{"status":"ok"}
```

## Security

- Never commit `.env`, passwords, private keys, API keys, or OAuth secrets.
- Keep MySQL private on the Docker network.
- Expose the application through Nginx and HTTPS.
- Back up the MySQL volume/database and store backups off-server.
- Rotate credentials immediately if they are exposed.

## License

See the repository's license file, if present.
