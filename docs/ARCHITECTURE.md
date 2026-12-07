# Architecture

## Runtime layout

- **Frontend:** React application built with Vite.
- **Backend:** Express HTTP server with tRPC endpoints.
- **Persistence:** MySQL database accessed through Drizzle ORM.
- **Authentication:** Current source uses Manus OAuth integration and session/JWT configuration.
- **External services:** Some storage and platform operations depend on Manus API configuration.
- **Production packaging:** Root Dockerfile uses Node.js 22 and pnpm 10.18.0 to install dependencies and build the app.

## Request path in the VPS deployment

1. Browser connects to Nginx over HTTPS.
2. Nginx proxies HTTP traffic to the app on host loopback port 3000.
3. Express serves the built frontend and API routes.
4. The app connects to MySQL over the private Docker network.
5. MySQL data persists in the named `mysql_data` volume.

## Health endpoint

The server exposes `GET /api/health`, returning a simple JSON status. This is a process/HTTP health check, not an end-to-end test of authentication, database writes, or third-party APIs.

## Important boundaries

- MySQL is not published to the host network in the supplied Compose file.
- The app's host port is bound to `127.0.0.1` and should be reached through Nginx.
- Secrets belong in the VPS `.env` file, not in source control.
- OAuth callback URLs and allowed origins must match the deployed domain in the relevant provider configuration.
