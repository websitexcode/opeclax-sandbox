# Deploy Sanddesk OS to an Ubuntu VPS

This guide deploys the full-stack app with Docker Compose, MySQL 8.4, Nginx, and HTTPS. It does not create a VPS or domain for you; you need a server and DNS access.

## 1. Requirements

- Ubuntu 22.04 or 24.04 VPS
- Recommended starting size: 2 vCPU, 4 GB RAM, 30 GB SSD
- A domain/subdomain with an A record pointing to the VPS IPv4 address
- SSH access with sudo privileges
- Inbound TCP ports 80 and 443 allowed by both the VPS firewall and cloud-provider firewall
- Valid Manus OAuth credentials for the existing login flow; platform API credentials for features that use Manus services

## 2. Install Docker Engine and Compose

Follow Docker's current official Ubuntu instructions: https://docs.docker.com/engine/install/ubuntu/

Install the Compose plugin and verify:

```bash
docker version
docker compose version
```

Optionally install Nginx and Certbot on the host:

```bash
sudo apt update
sudo apt install -y nginx certbot python3-certbot-nginx
```

## 3. Put the project on the VPS

Clone the repository (or upload the source archive supplied by your maintainer):

```bash
sudo mkdir -p /opt/sanddesk
sudo chown "$USER":"$USER" /opt/sanddesk
git clone https://github.com/zskbot/opeclax-sandbox.git /opt/sanddesk
cd /opt/sanddesk
```

If you already have the project directory, update it with `git pull` rather than cloning over it.

## 4. Configure environment

```bash
cp .env.example .env
nano .env
chmod 600 .env
```

Generate strong random values with:

```bash
openssl rand -hex 32
```

Set unique values for `MYSQL_PASSWORD`, `MYSQL_ROOT_PASSWORD`, and `MANUS_JWT_SECRET`. Configure the Manus values from the service/provider account that owns this application. Do not guess these values and do not commit `.env`.

The app's current OAuth integration expects the Manus project/OAuth settings. Some integrations also require Manus API/storage credentials. See [Known integrations and limitations](docs/KNOWN-LIMITATIONS.md).

## 5. Build and start

```bash
docker compose up -d --build
docker compose ps
docker compose logs -f --tail=100 app
```

The app service waits for the MySQL health check, runs `pnpm db:migrate`, then starts the production server. The app is bound to host loopback at `127.0.0.1:3000`; do not expose this port publicly.

Test locally on the VPS:

```bash
curl -fsS http://127.0.0.1:3000/api/health
```

Expected response: `{"status":"ok"}`.

## 6. Configure Nginx and DNS

Edit `deploy/nginx-sanddesk.conf` and replace `app.example.com` with your real domain. Then:

```bash
sudo cp deploy/nginx-sanddesk.conf /etc/nginx/sites-available/sanddesk
sudo ln -s /etc/nginx/sites-available/sanddesk /etc/nginx/sites-enabled/sanddesk
sudo nginx -t
sudo systemctl reload nginx
```

Create/update the DNS A record for that hostname to the VPS IPv4 address. Wait until DNS resolves correctly.

## 7. Enable HTTPS

```bash
sudo certbot --nginx -d app.example.com
sudo certbot renew --dry-run
```

Use your actual hostname in place of `app.example.com`. Follow Certbot's prompts to redirect HTTP to HTTPS.

## 8. Verify

- Open `https://app.example.com`
- Check `docker compose ps`
- Check `docker compose logs --tail=200 app`
- Verify `https://app.example.com/api/health`
- Test the real OAuth callback and any external services separately

A healthy endpoint only verifies that the HTTP server responds. It does not validate OAuth or external integration credentials.

## Troubleshooting

- **Database connection error:** inspect `docker compose logs db app`; verify the MySQL values in `.env`.
- **OAuth not configured:** verify Manus project ID, JWT secret, OAuth API URL, and portal URL.
- **Storage/API errors:** verify the Manus API URL and API key required by that integration.
- **Nginx 502:** check app health on `127.0.0.1:3000` and `sudo nginx -t`.
- **Certificate issuance fails:** verify DNS A record and inbound TCP 80/443.

See [Operations](docs/OPERATIONS.md) for backups, upgrades, and routine maintenance.
