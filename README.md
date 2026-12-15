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

## Entering SalesGenie

The sign-in page opens in morning light. Move the pointer toward the form to see sunset and a starry sky. Move back to the left to restore morning. On touchscreens, swipe across the sky. The mountain video loops while visible. Use **Pause animation** beside the text size control to pause playback. The system reduced-motion setting disables the camera drift, card tilt and automatic card cycling.

The floating cards use sample figures and make no sales-data requests. Click or tap the top card to advance, swipe on the deck, use the arrow keys while focused, or select a dot. A valid session opens the workspace directly.

Both **Sign in with email** and **Try voice entry** reveal the **Welcome back** form in place. The mountain keeps playing. **Back** brings the options back. With voice entry, allow the microphone and say “Open my workspace” or “Sign in” to focus the email field. “Open the manager workspace” also selects the Manager label. The three workspace shortcuts provide the same choice by click. Every account still requires credentials and receives its permissions from the server.

Voice entry uses the browser's [SpeechRecognition](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition) on localhost or HTTPS, with English (India) and English (US) options. It needs no additional API key. Your browser may process speech online. SalesGenie keeps no pre-login audio or transcript. Say “Cancel”, press Escape or choose **Stop listening** to stop. **Sign in with email** works even if recognition is unavailable or permission is denied.

## Using the interactive workspace

- **Command Center** keeps the animated mountain and the floating scroll-controlled orb. The morning, afternoon and evening lighting follows the device clock. Reduced motion pauses decorative movement. Switch the daily briefing between Products, Follow-ups, Sales and Team to see the corresponding records.
- **Search workspace** opens with Ctrl+K or Cmd+K, or from More on mobile. Search pages, companies, contacts, products, representatives or categories. Selecting a product, representative or category opens a fresh report filtered to that selection.
- **Charts** have a focus button for presentations. Press Escape to return. Compare profit against sales, explore the category ring, and switch the forecast chart's history range without changing the forecast horizon.
- **Leads and Sales records** offer Pipeline and Table views. Moving a card or changing its stage saves to the workspace. Lead stages and deal outcomes are tracked independently. In **Sales records → Deals → Simulator**, explore a saved deal or a custom INR amount without writing changes. The preset probabilities are examples. A saved probability, when available, is the starting point for an open deal.

These enhancements run with locally bundled dependencies. The interface uses Lucide, Radix UI, cmdk, DM Sans and custom React/CSS. See [frontend notices](frontend/public/assets/third-party-notices.txt) and the [demonstration guide](docs/DEMO.md). To test just the new workflows after building, run `python -m backend.tests.browser_journey --upgrades-only` with Playwright and Chromium installed.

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

## Accessibility and charts

Use **Aa** on the sign-in screen or the workspace header, or open **Settings → Accessibility**. Set text from 90% to 150% in 10% steps or reset to 100%. The preference is stored in this browser and also applies to Phone view.

The microphone opens **Voice access**. Choose English (India) or English (US), then **Start listening**. Try “Open leads”, “Show charts”, “Larger text”, “Search for Atlas” or “Open settings”. Press Escape or say “Stop listening”. Listening also ends after 45 seconds without a recognized command, when a dialog opens or when the tab is hidden. Voice commands cannot import contacts, send messages or delete data.

Voice access uses the browser's [Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition) on HTTPS or localhost. No API key is needed. Support varies and your browser may send audio to its recognition service. Use **Type a command** for unsupported browsers or sensitive searches. Meeting transcription and the spoken welcome are separate features.

In **Command Center → Sales breakdown**, switch the sales mix between category, product and representative. Select a legend entry to open the matching sales records. For more than six groups, the chart combines smaller groups under **Other**. The scatter plot identifies products with different shapes and colors. Use the invoice picker and heatmap cells to read exact values.

## HubSpot contact sync

1. Sign in to a private SalesGenie workspace. Use only a HubSpot test account with the shared development demo. Choose one HubSpot portal per SalesGenie user because contact IDs are portal-specific.
2. Create a [HubSpot private app](https://developers.hubspot.com/docs/apps/legacy-apps/private-apps/overview) with `crm.objects.contacts.read` access. Use **CRM integrations → Connect HubSpot**, enter the token in the password field and choose **Verify connection**. No contact is imported by verification.
3. Choose **Preview contacts**, review the selected rows and confirm the number to sync. Repeat for subsequent pages. **Sync contacts** opens the preview again. Matching HubSpot IDs or email addresses update existing leads. If an ID matches a different email, check the portal and existing lead before retrying. This is a manual, one-way import. Nothing is written to HubSpot.
4. Choose **Disconnect** to end your personal connection. Verified personal tokens stay in server memory for up to 30 minutes per login. Signing out, changing the password or restarting the server also clears the connection. Use one backend worker for this mode. HTTPS is required outside local development. The demo login may connect only on loopback in development.

The existing administrator connector can use `HUBSPOT_ACCESS_TOKEN` on the server. Use **Test workspace access** and **Preview workspace contacts** to check and import. CSV import remains available without a live connection.

## Authentication and optional integrations

Use a random `JWT_SECRET` of at least 32 characters. Development generates a process-local key when omitted. Active browser sessions can refresh after a restart. The access token stays in memory. The rotating refresh cookie is HttpOnly and SameSite Strict. Production enables Secure cookies. Browser-side refresh uses a shared lock across supported same-origin tabs. Requests to cookie-based auth endpoints require `X-SalesGenie-Request: 1`.

`LLM_PROVIDER=none` uses local fallbacks. Gemini prospect analysis needs `GEMINI_API_KEY`. Conversation and outreach providers support Gemini or OpenAI via `LLM_PROVIDER` and the selected provider key. Use `GEMINI_MODEL` or `OPENAI_MODEL` for your provider account's enabled model. Transcription requires `GROQ_API_KEY`. Use a bearer session and `X-Webhook-Key` matching `CRM_WEBHOOK_KEY` for generic inbound webhooks. SMTP uses STARTTLS and the SMTP settings in the environment sample. External sends occur only on confirmation.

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
node --test frontend/tests/voiceCommands.test.js frontend/tests/entryCommands.test.js
```

To repeat browser verification, install Playwright in the virtual environment and set `CHROME_PATH` to an installed Chrome executable (or run `python -m playwright install chromium` with the virtual environment's Python). Then run `python -m backend.tests.browser_journey` using the same environment. To check PostgreSQL on a host with native PostgreSQL tools, set `PG_BINDIR` to its bin directory and run `python -m backend.tests.run_postgres`. Both checks create disposable databases.

- [Milestone completion matrix](docs/MILESTONES.md)
- [Schema, data dictionary and model definitions](docs/DATA.md)
- [Verification results and remaining limitations](docs/VERIFICATION.md)
- [Final demo walkthrough](docs/DEMO.md)

The previous milestone handoff documents and bundled USD Superstore analysis are retained as historical project material. Current run commands, contracts and ledger definitions are described here and in the live OpenAPI document.
