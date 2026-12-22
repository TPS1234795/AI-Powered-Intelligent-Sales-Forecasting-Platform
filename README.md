# SalesGenie AI

SalesGenie helps sales teams prioritize leads, prepare follow-ups and forecast revenue. The Command Center brings recorded sales, gross profit, pipeline value and team performance into one dashboard.

**[Quick start](#run-locally-on-windows)** · **[Demo walkthrough](docs/DEMO.md)** · **[Workspace guide](docs/WORKSPACE.md)** · **[Milestones 1–4](docs/MILESTONES.md)** · **[Verification](docs/VERIFICATION.md)**

## Explore the project

| Area | Start here |
| --- | --- |
| React + Vite | [App navigation](frontend/src/App.jsx) · [Feature screens](frontend/src/features) · [Shared charts](frontend/src/components/charts) · [API client](frontend/src/api.js) |
| FastAPI + SQLAlchemy | [Application](backend/main.py) · [API routes](backend/routers) · [Business logic](backend/services) · [Database models](backend/models.py) |
| Forecasting | [Weekly workspace forecasts](backend/services/ledger_forecast.py) · [Monthly sample forecasts](backend/services/sales_forecasting.py) · [Model evaluation](backend/services/forecast_evaluation.py) |
| Sample data | [Lead and sales datasets](backend/data) · [CSV import templates](frontend/public/templates) · [Data definitions](docs/DATA.md) |
| Tests | [Backend and browser tests](backend/tests) · [Frontend tests](frontend/tests) · [Training and evaluation scripts](backend/scripts) |
| Deployment | [Configuration and accounts](docs/OPERATIONS.md) · [Environment template](.env.example) · [Docker Compose](compose.yaml) |

## Milestone 4 demo

Sign in to the seeded workspace and open [the Command Center](frontend/src/features/sales/SalesDesk.jsx). The sample ledger contains **182 invoice lines** across 26 weeks. Select a product to inspect the underlying records, compare sales with profit, then open **Sales forecasting** to compare a weekly forecast with earlier results.

The live workspace uses INR and offers forecasts for 1, 4 or 8 weeks. The original Superstore example uses USD and monthly Holt-Winters forecasts. See the [earlier team handoffs](docs/handoffs) for that dataset and its dashboard API.

<details>
<summary>Preview the Command Center charts</summary>

![SalesGenie dashboard with product, category and representative breakdowns](docs/assets/sales-charts.png)

</details>

## Run locally on Windows

Use Python 3.12 and Node 22. From the repository root, run the following commands in PowerShell.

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

The local demo runs without external API keys. Open **CRM integrations → HubSpot → Try sample contacts** to [test contact sync](docs/OPERATIONS.md#test-with-sample-contacts). See [configuration and deployment](docs/OPERATIONS.md) for private accounts, PostgreSQL, optional providers and HTTPS. The root `main.py` and `requirements.txt` keep the original launch and installation commands working.

## Tests and model checks

```powershell
.\.venv\Scripts\python -m pytest -q backend/tests
.\.venv\Scripts\python -m backend.scripts.train_model synthetic
.\.venv\Scripts\python -m backend.scripts.evaluate_scoring synthetic
.\.venv\Scripts\python -m backend.scripts.benchmark
npm.cmd --prefix frontend run build
node --test frontend/tests/voiceCommands.test.js frontend/tests/entryCommands.test.js
```

To repeat browser verification, install Playwright in the virtual environment and set `CHROME_PATH` to an installed Chrome executable (or run `python -m playwright install chromium` with the virtual environment's Python). Then run `python -m backend.tests.browser_journey` using the same environment. To check PostgreSQL on a host with native PostgreSQL tools, set `PG_BINDIR` to its bin directory and run `python -m backend.tests.run_postgres`. Both checks create disposable databases.
