# Integrations and known limitations

This document records deployment-relevant constraints found in the supplied project source. Recheck the implementation as the project evolves.

## Manus OAuth

The current login/callback flow is integrated with Manus OAuth. A self-hosted deployment must provide the real project and OAuth configuration, including the project ID, JWT secret, OAuth API URL, and OAuth portal URL. The provider-side callback URL/domain configuration must also be updated for the deployed hostname.

The repository does not include credentials. Do not invent placeholder values or expect sign-in to work until the real provider configuration is supplied.

## Manus API and storage

The storage/platform integration reads Manus API configuration. Features using that integration will fail or remain unavailable if the correct API URL and API key are not configured. Only set credentials issued for the relevant project.

## External product capabilities

Some features described in project TODO/documentation are not fully implemented as production integrations. In particular, the Tailscale workflow requires user authorization/tailnet configuration, and the Google Assistant-related behavior is currently simulated rather than a live Google Assistant integration.

Do not describe these capabilities as fully operational merely because the web application builds or the health endpoint returns OK.

## Verification still required

Before calling a deployment production-ready, test:
- a real sign-in/sign-out and OAuth callback using the production domain
- database reads and writes for application workflows
- file upload/download paths that use external storage
- authorization and owner/admin permissions
- backup and restore procedure
- HTTPS renewal and server restart recovery
