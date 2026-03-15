# 5-Phase Implementation Plan

## Phase 1: Establish the Core Runtime Contract

**Objective**

Turn the current scaffold into a stable foundation with clear interfaces for configuration, adapters, workflow execution, and validation.

**Key deliverables**

- `PortalAdapter` base interface defining:
  - auth strategy
  - API capabilities
  - scraping capabilities
  - browser fallback requirements
  - normalization contract
- Strongly typed site config models for:
  - endpoints
  - headers
  - selectors
  - pagination rules
  - retry/backoff policy
  - auth mode
  - normalization mappings
- Config loader and validator CLI command
- Per-site credential lookup keyed by portal slug
- Structured result models for:
  - raw fetch results
  - normalized permit records
  - run status and errors

**Dependencies**

- Existing scaffold in `config.py`, `models.py`, and `workflows/permit_discovery.py`

**Exit criteria**

- A site config can be loaded and validated before execution
- At least one sample portal is represented through typed config plus adapter metadata
- Workflow code no longer depends on loose dictionaries for core execution state

## Phase 2: Build Transport and Persistence Layers

**Objective**

Separate reusable transport concerns from business workflows and persist important artifacts from the start.

**Key deliverables**

- Upgraded REST client with:
  - session and cookie handling
  - token and header injection
  - CSRF support hooks
  - retry and rate-limit awareness
- Expanded scraping layer with:
  - pagination helpers
  - detail-page crawling support
  - mapper hooks for inconsistent HTML fields
- Persistence layer for:
  - raw HTML and JSON artifacts
  - screenshots and downloads
  - normalized permit records
  - run metadata and error logs
- Initial SQLite-backed schema and repository layer
- Artifact directory conventions for saved source material

**Dependencies**

- Phase 1 typed models and result contracts

**Exit criteria**

- A workflow run stores raw source artifacts and normalized records
- API and scraping transports are usable independently of browser automation
- Failures are recorded with enough metadata to reproduce and debug a run

## Phase 3: Expand Browser Automation into a Reliable Fallback Layer

**Objective**

Make Playwright robust enough for real permit portals while keeping it secondary to APIs and direct scraping.

**Key deliverables**

- Extended browser step engine supporting:
  - fill
  - click
  - select option
  - wait for network idle
  - iframe targeting
  - file upload and download
  - text assertions
  - conditional branches or guarded retries
- Browser session utilities for:
  - authenticated sessions
  - cookie and session reuse
  - screenshot capture on failure
  - download handling
- Site-level browser step definitions in config
- One concrete browser-heavy adapter implemented end-to-end

**Dependencies**

- Phase 1 adapter contract
- Phase 2 persistence for screenshots and downloaded artifacts

**Exit criteria**

- One JavaScript-heavy or login-protected portal can be run successfully through Playwright
- Browser failures produce actionable screenshots and traces
- Browser automation only runs when an adapter declares it necessary

## Phase 4: Implement Portal Adapters and Normalization

**Objective**

Translate the framework into real portal-specific behavior with explicit normalization rules.

**Key deliverables**

- Adapter implementations for initial portal patterns, such as:
  - generic public listings portal
  - API-first portal
  - browser-first portal
- Normalization pipeline mapping source-specific fields into a standard permit schema:
  - permit ID
  - type
  - status
  - address
  - jurisdiction
  - filing, issue, and update dates
  - source URL
- Site-specific mappers for label and status translation
- Isolation so one failing adapter does not abort the entire batch
- Batch runner for multi-site execution

**Dependencies**

- Phase 1 adapter interface
- Phase 2 persistence
- Phase 3 browser fallback support

**Exit criteria**

- At least two to three distinct portal patterns are supported by concrete adapters
- Records from different portals land in one normalized schema
- A multi-site run can complete with partial success and clear per-site error reporting

## Phase 5: Harden with Testing, Fixtures, and Controlled Scale-Out

**Objective**

Make the system safe to extend across more portals without repeated regressions.

**Key deliverables**

- Unit tests for:
  - config validation
  - normalization rules
  - parser logic
  - adapter behavior
- Mocked API tests using canned responses
- Fixture-based HTML parsing tests using saved portal pages
- Playwright smoke tests against fixtures or stable test targets
- Rate limiting, concurrency controls, and retry/backoff policies
- Operational runbook covering:
  - onboarding a new portal
  - fixture capture
  - debugging broken selectors
  - updating normalization mappings

**Dependencies**

- Phases 1 through 4 complete enough to stabilize interfaces

**Exit criteria**

- New adapters can be added with fixture-backed tests
- Regressions in parsing or normalization are caught automatically
- Concurrency is bounded and portal-level failures do not destabilize the full crawl
- The repo is ready for systematic onboarding of additional jurisdictions

## Recommended implementation order

1. Lock in typed models and adapter contracts.
2. Add persistence before building many adapters.
3. Expand Playwright after the API and scraping transports are solid.
4. Implement a small number of real adapters to prove the architecture.
5. Harden with fixtures and tests before scaling portal count.
