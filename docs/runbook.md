# Runbook

## Add a new portal

1. Choose the adapter pattern:
   - `api_listing` when the portal exposes stable JSON endpoints.
   - `browser_listing` when the listing must be rendered or navigated in Playwright.
   - `public_listing` only when you intentionally want the mixed fallback pattern.
2. Add the site entry to `config/sites.example.yaml` or your real site config file.
3. Set per-site secrets in `.env` using `PERMIT_CREDENTIALS_JSON`.
4. Add or update `normalization.field_map`, `normalization.status_map`, and `normalization.defaults`.

## Capture fixtures

1. Save a representative HTML listing page under `tests/fixtures/html/`.
2. Save representative API payloads under `tests/fixtures/json/`.
3. Keep fixtures small and stable. Remove unrelated markup or records when possible.
4. Add or update tests that parse and normalize those fixtures before changing adapter logic.

## Debug a broken site

1. Run `python -m insta_permit_crawler.cli validate-config <config-path>`.
2. Inspect `data/runs/<run_id>/manifest.json` after a workflow run.
3. Check raw artifacts under:
   - `data/runs/<run_id>/<site_slug>/api/`
   - `data/runs/<run_id>/<site_slug>/scrape/`
   - `data/runs/<run_id>/<site_slug>/browser/`
4. Update selectors or normalization mappings based on the captured artifacts.
5. Add a regression fixture before changing adapter code.

## Safe debugging controls

- Set `PERMIT_MAX_SITES_PER_RUN=1` to limit batch scope.
- Set `PERMIT_FAIL_FAST=true` to stop after the first failed site.

## Inspect persisted state

- SQLite metadata lives at `data/insta_permit.db`.
- Run manifests live under `data/runs/<run_id>/manifest.json`.
- Normalized records are stored in the `permit_records` table.

## When to update tests

- Update fixture parsing tests when selectors or extraction rules change.
- Update normalization tests when status mapping or field mapping changes.
- Add adapter-level mocked tests when a new adapter pattern is introduced.
