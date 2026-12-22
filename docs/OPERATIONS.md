# Configuration and deployment

[Project home](../README.md) · [Workspace guide](WORKSPACE.md) · [Verification results](VERIFICATION.md)

Run commands from the repository root. Keep local settings in `.env` using [the example](../.env.example) as a template.

## Persistence and accounts

SQLite defaults to `backend/salesgenie.db`. Select an existing database by setting `DATABASE_URL` in the root `.env`. The canonical sample is `.env.example`. Run from the repository root so relative paths resolve consistently. The app migrates at startup. The explicit migration command is useful before releasing a new version.

For PostgreSQL set `DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@HOST:5432/DATABASE` and run the same migration command. New records are assigned to the signed-in owner. Legacy rows retain their IDs under a disabled account named `legacy@invalid.local`. Grant an operator access to that workspace by creating a manager with the membership CLI. Registration always provisions a salesperson.

```powershell
.\.venv\Scripts\python -m backend.provision manager@example.com --name "Sales Manager" --role manager --workspace-of legacy@invalid.local
.\.venv\Scripts\python -m backend.provision rep@example.com --name "Sales Rep" --workspace-of manager@example.com
```

Omit `--workspace-of` for a new workspace. Admins also have access to the server-configured live HubSpot connector. Provisioning prompts for a password. Settings supports changing a password and revokes all previous sessions.

Before upgrading, stop writers and back up SQLite with its backup API or PostgreSQL with `pg_dump -Fc`. Store the backup outside the repository, copy trusted model storage, and test the upgrade against a copy. Restore SQLite to the configured database path while the server is stopped. Restore a PostgreSQL dump into an empty replacement database with `pg_restore`, then switch the connection URL. Resolve any conflicting legacy CRM identities if the uniqueness migration reports a conflict.

## Authentication and optional integrations

Use a random `JWT_SECRET` of at least 32 characters. Development generates a process-local key when omitted. Active browser sessions can refresh after a restart. The access token stays in memory. The rotating refresh cookie is HttpOnly and SameSite Strict. Production enables Secure cookies. Browser-side refresh uses a shared lock across supported same-origin tabs. Requests to cookie-based auth endpoints require `X-SalesGenie-Request: 1`.

`LLM_PROVIDER=none` uses local fallbacks. Gemini prospect analysis needs `GEMINI_API_KEY`. Conversation and outreach providers support Gemini or OpenAI via `LLM_PROVIDER` and the selected provider key. Use `GEMINI_MODEL` or `OPENAI_MODEL` for your provider account's enabled model. Transcription requires `GROQ_API_KEY`. Use a bearer session and `X-Webhook-Key` matching `CRM_WEBHOOK_KEY` for generic inbound webhooks. SMTP uses STARTTLS and the SMTP settings in the environment sample. External sends occur only on confirmation.

## HubSpot contact sync

### Test with sample contacts

Sign in with the [seeded demo account](../README.md#run-locally-on-windows) and open **CRM integrations → HubSpot → Try sample contacts**. Select contacts and confirm the count. The receipt shows how many leads were created or updated. Open **Leads → Table → Sync** to refresh one linked contact. A repeat import of the same sample updates its lead.

The [three fictional contacts](../backend/data/hubspot-sample.json) use the HubSpot contact response format. Only development demo accounts can access them. Sample imports use the usual database and appear as **HubSpot sample** in sync history, with separate mappings from live contacts. They make no external requests.

### Connect an account

1. Sign in to a private SalesGenie workspace. Use only a HubSpot test account with the shared development demo. Choose one HubSpot portal per SalesGenie user because contact IDs are portal-specific.
2. In HubSpot, open **Settings → Integrations → Service Keys**. [Create a Service Key](https://developers.hubspot.com/blog/hubspot-service-keys-the-right-api-credential-for-data-integrations) with only `crm.objects.contacts.read`. An existing private app token with this scope also works. In SalesGenie, select **CRM integrations → Connect HubSpot**, paste the key into the masked field and select **Verify connection**. Verification imports nothing. Keep the key out of frontend variables, screenshots, chat and Git.
3. Choose **Preview contacts**, review the selected rows and confirm the number to sync. Repeat for subsequent pages. **Sync contacts** opens the preview again. Matching HubSpot IDs or email addresses update existing leads. If an ID matches a different email, check the portal and existing lead before retrying. This is a manual, one-way import. Nothing is written to HubSpot.
4. Choose **Disconnect** to end your personal connection. Verified personal tokens stay in server memory for up to 30 minutes per login. Signing out, changing the password or restarting the server also clears the connection. Use one backend worker for this mode. HTTPS is required outside local development. The demo login may connect only on loopback in development.

For a shared server connection, put `HUBSPOT_ACCESS_TOKEN` in the root `.env`, restart FastAPI and sign in as an administrator. Choose **Test workspace access**, then **Sync contacts → Preview workspace contacts**. A CSV export can also be imported without a live connection.

### How sync reaches the backend

React calls FastAPI through the same-origin `/api` path or the Vite development proxy. Each route supports `GET` for preview and `POST` for confirmation.

| Source | Path | Access |
| --- | --- | --- |
| Sample | `/api/integrations/crm/hubspot/sample/contacts` | Development demo |
| Personal | `/api/integrations/crm/hubspot/session/contacts` | Verified SalesGenie login session |
| Workspace | `/api/integrations/crm/hubspot/contacts` | Admin with a server key |

The client sends `contact_ids` and `page_version` to the same path and query it previewed. FastAPI retrieves the current page, checks it still matches and saves only selected contacts in one transaction. If records changed, use **Refresh preview** and confirm again. If the connection expired, reconnect. CSV files continue to use the separate CRM import endpoint.

## Production deployment

The Compose stack serves HTTPS via Caddy, runs one FastAPI worker, stores relational data in PostgreSQL 16, and persists trusted model bundles. Ports 80 and 443 serve the proxy. The database stays on the internal network.

1. Point a hostname at the deployment host and allow inbound 80/443. Install Docker with Compose.
2. Copy `.env.example` to `.env`. Set `SALES_DOMAIN`, a URL-safe random `POSTGRES_PASSWORD` and a separate random `JWT_SECRET`. Generate each with `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Configure only providers you intend to use.
3. Run `docker compose up -d --build` and `docker compose logs app proxy`. Verify HTTPS and `/health` on the configured hostname. Register a private account or run `docker compose exec app python -m backend.provision ...` to create a manager.
4. Back up the PostgreSQL and model volumes. The forecast model level, version, input fingerprint and predictions are also stored in the database.
