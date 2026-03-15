# Insta Permit Crawler

Python scaffold for permit-style automation workflows with three integration layers:

- Browser automation with Playwright
- REST API access with `httpx`
- HTML scraping and parsing with Beautiful Soup

The project is structured so you can mix these approaches inside one workflow. A common pattern is:

1. Use an API when one exists.
2. Scrape public pages when data is server-rendered.
3. Fall back to browser automation for login-protected or JavaScript-heavy steps.

Workflow runs persist metadata and artifacts under `data/`, with SQLite at `data/insta_permit.db` and run artifacts under `data/runs/<run_id>/`.

## Project layout

```text
src/insta_permit_crawler/
  automation/     Playwright browser sessions and helpers
  clients/        REST API client
  scraping/       HTML fetch and parse helpers
  workflows/      End-to-end permit workflow orchestration
  cli.py          Local command entrypoint
config/
  sites.example.yaml
tests/
```

## Quick start

### 1. Create a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .[dev]
python -m playwright install chromium
```

### 2. Configure environment

```powershell
Copy-Item .env.example .env
```

Update `.env` with your base URLs, credentials, and headers as needed.
For per-site secrets, prefer `PERMIT_CREDENTIALS_JSON` keyed by site slug.

### 3. Try the CLI

```powershell
permit-bot api-get /health
permit-bot scrape-url https://example.com
permit-bot browser-run https://example.com --headed
permit-bot validate-config config/sites.example.yaml
permit-bot run-workflow config/sites.example.yaml
```

## What is scaffolded

- Typed settings via environment variables
- Adapter-based workflow boundary for portal-specific implementations
- Reusable async REST client
- Reusable async Playwright browser manager
- Simple scraping helpers
- Structured workflow result models
- SQLite-backed run metadata and normalized permit persistence
- Filesystem artifact storage for raw API and scrape payloads
- A sample permit discovery workflow built around typed site configuration

## Suggested next steps

1. Replace the sample targets in `config/sites.example.yaml` with your actual permit portals.
2. Add one workflow file per target vendor or jurisdiction.
3. Store secrets in `.env` and keep per-site selectors in YAML or JSON.
4. Add tests around parsing and API contract handling before scaling browser flows.

## Planning docs

- `docs/research.md` captures the architecture research for an InstaPermit-style automation system.
- `docs/implementation-plan.md` breaks the buildout into five phases.
- `docs/runbook.md` is the operator guide for onboarding sites, fixtures, and debugging runs.
