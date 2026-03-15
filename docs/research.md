# Research

## Scope

This project needs to evolve from a generic automation scaffold into an InstaPermit-style permit automation system that can combine:

- REST API access when a portal exposes structured endpoints
- HTML scraping for public listings and detail pages
- Playwright browser automation for login-gated or JavaScript-heavy workflows

## Research findings

### 1. Use a portal adapter model

The current scaffold has the right transport layers, but the workflow is still generic. Real permit automation will need one adapter per vendor family or jurisdiction. Each adapter should declare:

- authentication mode
- API capabilities
- scraping selectors and extraction rules
- browser fallback requirements
- rate limits
- normalization rules

Recommended future shape:

- `workflows/adapters/base.py`
- `workflows/adapters/accela.py`
- `workflows/adapters/energov.py`
- `workflows/adapters/custom_city.py`

### 2. Keep transport separate from workflow logic

The code in `clients/`, `scraping/`, and `automation/` should remain low-level infrastructure. Portal-specific business logic should live in adapters and workflows, not in the HTTP or browser helpers.

That separation matters because:

- API-first sites do not need browser automation
- browser-heavy sites often still need API or HTML fallbacks
- one broken portal should not affect unrelated portal implementations

### 3. Strengthen typed configuration

The example YAML is enough to bootstrap, but not enough to run production permit portals. Site definitions will need more structure for:

- authentication strategy
- custom headers
- pagination rules
- retry/backoff behavior
- browser selectors and conditional steps
- normalization mappings
- anti-bot constraints

YAML should contain site behavior. Secrets should not.

### 4. Add persistence early

Right now the scaffold returns in-memory JSON. That is not enough for debugging, reprocessing, or auditability. The system should store:

- raw HTML and JSON artifacts
- screenshots and downloaded documents
- normalized permit records
- run metadata, retries, and failures

SQLite is enough for the first implementation. Postgres can wait until scheduling, multi-user access, or larger-scale ingest become necessary.

### 5. Treat Playwright as a fallback layer

Browser automation is necessary, but it should not be the default. APIs and direct scraping are cheaper, faster, and less fragile. Playwright should be used when:

- login is required
- content is rendered client-side
- submissions or multi-step flows require browser state

## Architecture gaps in the current scaffold

### Browser automation

`PlaywrightSession.run_steps()` is still too narrow for real permit portals. It should eventually support:

- `select_option`
- `wait_for_load_state`
- iframe targeting
- uploads and downloads
- screenshot capture
- text assertions
- guarded retries and conditional branches

### API integration

`RestClient` needs to evolve into a session-aware client with:

- cookie support
- CSRF token capture
- per-site auth hooks
- portal-specific headers
- rate limit handling

### Scraping

The current scraping layer works for simple public listings, but real portals often require:

- pagination support
- nested detail-page crawling
- schema mapping from inconsistent labels
- record-level normalization hooks

### Workflow orchestration

The workflow currently executes sequentially and returns plain dictionaries. For real use, execution should be isolated by site and return structured result objects so that one failing portal does not stop an entire run.

## Config and secret management

- Keep credentials in `.env` or a secret store, not in YAML.
- Segment credentials per portal slug rather than using one global username/password pair.
- Add a validation command so invalid configs fail before a crawl starts.

## Testing direction

The safest early test investments are:

- unit tests for config validation
- parser tests using captured HTML fixtures
- mocked API tests using stored JSON payloads
- Playwright smoke tests against fixtures or stable demo targets

Avoid relying on live city portals for routine test runs. They are too unstable and too likely to rate-limit automated access.

## Primary risks

### Portal diversity

Different vendors and jurisdictions will vary across authentication, markup, API shape, and anti-automation behavior.

### Browser fragility

Selector drift, modals, iframes, session expiry, and throttling will break generic browser flows quickly.

### Data normalization drift

Statuses, permit types, and date fields will vary across sources. Normalization rules must be explicit and testable.

### Operational scaling

Once concurrency is added, the system will need portal-level throttling, retries, and isolation to keep one unstable portal from degrading all runs.

## Immediate recommendations

1. Add a `PortalAdapter` contract and one concrete sample adapter.
2. Add persistence for raw artifacts and normalized records.
3. Expand browser step support beyond the current demo actions.
4. Add fixture-based tests for scraping and API handling.
5. Add per-site credential lookup and config validation before onboarding real portals.
