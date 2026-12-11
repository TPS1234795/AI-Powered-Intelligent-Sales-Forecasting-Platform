# SalesGenie AI

SalesGenie combines a prospect workspace, outreach drafts, conversation intelligence and an INR sales ledger. The Command Center reports recorded revenue, gross profit, rep performance, pipeline and due follow-ups. Sales forecasting compares weekly models against later observations and saves the chosen forecast. React/Vite and FastAPI share one origin in the production build.

## Run locally on Windows

Use Python 3.12 and Node 22. Run these PowerShell commands from the downloaded group folder.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
.\.venv\Scripts\python -m backend.migrations
.\.venv\Scripts\python -m backend.seed
.\.venv\Scripts\python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open [SalesGenie](http://127.0.0.1:8000) or [interactive API documentation](http://127.0.0.1:8000/docs). The optional seed creates the isolated demo account **demo@salesgenie.example** with password **SalesGenie-Demo-2026**. It includes 182 clearly labeled INR transactions across 26 weeks, four leads, four deals, a target, a task and a saved forecast. Running the seed again preserves edits. For an empty workspace, skip the seed and choose **Create an account**. Production rejects demo seeding.

On macOS/Linux use `.venv/bin/python` and `npm`. For frontend development, keep the API on port 8000 and run `npm --prefix frontend run dev` in another terminal. Open [Vite](http://127.0.0.1:5173). Deep links such as `/leads/1` and `/forecast` work through Vite, the built-in FastAPI static server and the deployment proxy.

## Persistence and accounts

SQLite defaults to `backend/salesgenie.db`. The original team database at the root is a separate legacy snapshot. Select an existing database by setting `DATABASE_URL` in the root `.env`. The canonical sample is `.env.example`. Run from the repository root so relative paths resolve consistently. The app migrates at startup. The explicit migration command is useful before releasing a new version.

For PostgreSQL set `DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@HOST:5432/DATABASE` and run the same migration command. New records are assigned to the signed-in owner. Legacy rows retain their IDs under a disabled account named `legacy@invalid.local`. Grant an operator access to that workspace by creating a manager with the membership CLI. Registration always provisions a salesperson.

```powershell
.\.venv\Scripts\python -m backend.provision manager@example.com --name "Sales Manager" --role manager --workspace-of legacy@invalid.local
.\.venv\Scripts\python -m backend.provision rep@example.com --name "Sales Rep" --workspace-of manager@example.com
```

Omit `--workspace-of` for a new workspace. Admins also have access to the server-configured live HubSpot connector. Provisioning prompts for a password. Settings supports changing a password and revokes all previous sessions.

Before upgrading, stop writers and back up SQLite with its backup API or PostgreSQL with `pg_dump -Fc`. Store the backup outside the repository, copy trusted model storage, and test the upgrade against a copy. Restore SQLite to the configured database path while the server is stopped. Restore a PostgreSQL dump into an empty replacement database with `pg_restore`, then switch the connection URL. Resolve any conflicting legacy CRM identities if the uniqueness migration reports a conflict.

## Import and report

In **Sales records**, select a CSV, map its columns, preview it and commit the validated rows. The example invoice template and deterministic 26-week fixture are under `frontend/public/templates`. Import the fixture into an empty account. The seeded account already contains these reference IDs. Product catalog edits preserve transaction-time costs. Closing an opportunity updates the pipeline. Only invoice lines contribute recognized revenue.

The **Report filters** panel applies the same selection to aggregate sales, supported breakdowns and transaction CSV downloads. Select a representative or a product in a ranking to inspect its invoice lines. **Team performance** includes revenue targets. **Sales forecasting** supports revenue, gross profit, units and won deals at 1, 4 and 8 weeks. Open the chart's period slider to inspect exact values.

## Authentication and optional integrations

Use a random `JWT_SECRET` of at least 32 characters. Development generates a process-local key when omitted. Active browser sessions can refresh after a restart. The access token stays in memory. The rotating refresh cookie is HttpOnly and SameSite Strict. Production enables Secure cookies. Browser-side refresh uses a shared lock across supported same-origin tabs. Requests to cookie-based auth endpoints require `X-SalesGenie-Request: 1`.

`LLM_PROVIDER=none` uses local fallbacks. Gemini prospect analysis needs `GEMINI_API_KEY`. Conversation and outreach providers support Gemini or OpenAI via `LLM_PROVIDER` and the selected provider key. Use `GEMINI_MODEL` or `OPENAI_MODEL` for your provider account's enabled model. Transcription requires `GROQ_API_KEY`. HubSpot requires `HUBSPOT_ACCESS_TOKEN` with contact read access. CRM exports can be imported without a live provider. Use a bearer session and `X-Webhook-Key` matching `CRM_WEBHOOK_KEY` for generic inbound webhooks. SMTP uses STARTTLS and the SMTP settings in the environment sample. External sends occur only on confirmation.

## Production deployment

The Compose stack serves HTTPS via Caddy, runs one FastAPI worker, stores relational data in PostgreSQL 16, and persists trusted model bundles. Ports 80 and 443 serve the proxy. The database stays on the internal network.

1. Point a hostname at the deployment host and allow inbound 80/443. Install Docker with Compose.
2. Copy `.env.example` to `.env`. Set `SALES_DOMAIN`, a URL-safe random `POSTGRES_PASSWORD` and a separate random `JWT_SECRET`. Generate each with `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Configure only providers you intend to use.
3. Run `docker compose up -d --build` and `docker compose logs app proxy`. Verify HTTPS and `/health` on the configured hostname. Register a private account or run `docker compose exec app python -m backend.provision ...` to create a manager.
4. Back up the PostgreSQL and model volumes. The forecast model level, version, input fingerprint and predictions are also stored in the database.

## Verification and handoff

```powershell
.\.venv\Scripts\python -m pytest -q backend/tests
.\.venv\Scripts\python -m backend.scripts.train_model synthetic
.\.venv\Scripts\python -m backend.scripts.evaluate_scoring synthetic
.\.venv\Scripts\python -m backend.scripts.benchmark
npm.cmd --prefix frontend run build
```

To repeat browser verification, install Playwright in the virtual environment and set `CHROME_PATH` to an installed Chrome executable (or run `python -m playwright install chromium` with the virtual environment's Python). Then run `python -m backend.tests.browser_journey` using the same environment. To check PostgreSQL on a host with native PostgreSQL tools, set `PG_BINDIR` to its bin directory and run `python -m backend.tests.run_postgres`. Both checks create disposable databases.

- [Milestone completion matrix](docs/MILESTONES.md)
- [Schema, data dictionary and model definitions](docs/DATA.md)
- [Verification results and remaining limitations](docs/VERIFICATION.md)
- [Final demo walkthrough](docs/DEMO.md)

The previous milestone handoff documents and bundled USD Superstore analysis are retained as historical project material. Current run commands, contracts and ledger definitions are described here and in the live OpenAPI document.
