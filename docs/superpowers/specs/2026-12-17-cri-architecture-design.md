# Company Research Intelligence — Architecture Specification

Date: 2026-12-17
Status: Approved baseline from the user's master development specification

## 1. Scope

CRI is a modular web application for authorized multi-source company research, source-attributed reputation data, AI-assisted analysis, Excel export, and Google Sheets synchronization. The first release prioritizes reliable core workflows over numerous untested connectors.

The MVP includes a real company-information connector, persistent companies/jobs/sources/ratings/reviews, individual review scores whenever a provider supplies them, filtering and sorting, configurable AI, real XLSX downloads, Google Sheets creation/update architecture, bulk background research, and a dashboard backed only by API data.

## 2. Selected Approach

A modular monolith is preferred over microservices or a connector-only CLI.

- **Modular monolith:** one deployable backend and frontend, strict internal interfaces, SQLite development database, low operating cost, and straightforward testing.
- **Microservices:** rejected for the MVP because distributed jobs, credentials, transactions, and deployment would add infrastructure without improving the core workflows.
- **CLI-only research tool:** rejected because research, review exploration, comparison, integration setup, and spreadsheet mapping require a usable web interface.

The internal boundaries preserve a future path to PostgreSQL and Redis-backed workers without making them prerequisites.

## 3. Components

### Backend
- FastAPI versioned REST API under `/api/v1` with consistent errors and OpenAPI documentation.
- SQLAlchemy 2 ORM and Alembic migrations; SQLite by default and PostgreSQL-compatible column types/constraints.
- Connector registry with status, credential requirements, capabilities, last test, and source attribution.
- Research service for discovery, entity matching, normalization, persistence, and refresh.
- Reputation service separating platform ratings, individual scores/scales, distributions, and AI sentiment.
- Provider-independent AI interface with structured output validation and evidence references.
- REA adapter disabled unless a verified callable local/remote interface is configured.
- Persistent database jobs, retry/cancellation state, scheduler, and synchronization history.
- Independent XLSX exporter and Google OAuth/Sheets services.

### Frontend
- React, TypeScript, Vite, Tailwind CSS, shadcn/ui-compatible primitives, and Recharts.
- Dashboard, research, companies, comparison, reviews, history, integrations, Sheets, and settings pages.
- Explicit loading, empty, error, awaiting-configuration, and unsupported states.
- No demonstration companies, ratings, reviews, or integration success values.

## 4. Data and Evidence

Every extracted fact retains its original value, normalized value where useful, provider, source URL, extraction method, and retrieval timestamp. Companies use internal UUIDs and domain/provider identifiers for deduplication, not names alone. Reviews use `(platform, external_review_id)` uniqueness. Ratings retain their original scale and remain platform-specific. Historical rows are created only from actual repeated retrievals.

AI outputs are stored separately with provider, model, timestamp, input evidence IDs, and validation status. AI sentiment is never a customer rating. Evidence status reflects source agreement, not arbitrary model probabilities.

## 5. Google Sheets and Excel

Google OAuth is backend-only with state validation, encrypted token storage, refresh/revoke support, and least-privilege scopes. Sheets synchronization supports creation, existing-sheet selection, header mapping, preview, append, upsert, stable identifiers, partial failures, and history. Updates are restricted to application-managed columns and never silently remove rows or overwrite unrelated formulas/manual columns. OAuth-dependent functionality remains `awaiting_credentials` until a live test succeeds.

XLSX export uses openpyxl and works without Google authorization. Separate worksheets cover companies, profiles, ratings, reviews, AI analysis, sources, and sync metadata where applicable. Headers, filters, frozen rows, widths, dates, conditional formatting, and source URLs are validated by reloading generated workbooks in tests.

## 6. Security and Responsible Collection

Official APIs are preferred. Website retrieval validates schemes/hosts, blocks local/private network targets and unsafe redirects, applies timeouts/size limits, respects robots.txt where applicable, identifies the client, and never bypasses access controls. Extracted text is sanitized, size-bounded, and treated only as data. Secrets stay in backend environment configuration and encrypted credential storage; API responses contain connection metadata, never tokens.

The MVP is intended for authenticated local/single-operator use. Multi-user public deployment requires an additional authentication/authorization layer and is not implied.

## 7. Background Work

A persistent database job table stores queued/running/succeeded/failed/cancelled states, progress, attempts, errors, and timestamps. A local worker claims jobs transactionally and supports safe cancellation and retries. The scheduler triggers due research/synchronization tasks. PostgreSQL/Redis workers can replace execution later without changing API/job semantics.

## 8. Testing and Acceptance

Development follows red-green-refactor for behavior. Unit tests use isolated temporary databases and mocked provider boundaries. Integration claims require live authorized requests and are recorded separately from mock-based tests. XLSX is tested without Google. OAuth and Sheets logic are tested with fakes but remain awaiting credentials until demonstrated against Google. Frontend tests cover API states and critical interactions; production builds and CI are mandatory.

Completion requires documented setup, passing automated checks, at least one demonstrated authorized company source, honest connector statuses, no committed secrets, and verified GitHub branch/commit state. Unavailable credentials never block independent application functionality.

## 9. Initial Source Strategy

The initial real connector will be selected after official-document research and a live availability check. Candidate sources are Wikidata/official public company websites for company facts and Google Places/Trustpilot official APIs for credential-gated reputation data. No review connector will be called operational based only on public webpage visibility.
