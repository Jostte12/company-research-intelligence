# CRI Task Plan

## Goal
Deliver a verifiable Company Research Intelligence MVP with a real authorized research source, persistent company/reputation data, AI-ready analysis, Excel export, Google Sheets synchronization architecture, background automation, a functional dashboard, tests, documentation, and GitHub delivery.

## Architecture Decision
Use a modular monolith: FastAPI + SQLAlchemy 2 + Alembic + SQLite/PostgreSQL-compatible models; React + TypeScript + Vite frontend; database-backed persistent jobs; provider-neutral connector and AI interfaces; independent spreadsheet services. External content is untrusted data. No credential-dependent integration is marked operational without a successful live test.

## Phases
| Phase | Scope | Status |
|---|---|---|
| 1 | Environment, REA discovery, provider research, private repository | in_progress |
| 2 | Planning, architecture specification, project scaffolding, CI | pending |
| 3 | Backend persistence, migrations, schemas, connector registry, API foundation | pending |
| 4 | Real company research, source discovery, normalization, matching, history | pending |
| 5 | Ratings, individual reviews, filtering, distributions, sentiment separation | pending |
| 6 | XLSX export and Google OAuth/Sheets append-upsert synchronization | pending |
| 7 | AI providers, structured evidence-based analysis, REA adapter | pending |
| 8 | Bulk research, persistent workers, scheduling, automatic synchronization | pending |
| 9 | Functional React dashboard and all primary workflows | pending |
| 10 | Full verification, live-source checks, security review, documentation | pending |
| 11 | Atomic commits, push, final evidence-based report | pending |

## Errors Encountered
| Error | Attempt | Resolution |
|---|---:|---|
| `rg` unavailable to glob tool | 1 | Use specialized read tools and constrained PowerShell discovery only where necessary |
| `py` launcher unavailable | 1 | Use explicit Python 3.12.9 executable/uv instead |
| Root directory is not a Git repository | 1 | Created the requested separate private repository without modifying other projects |
| Remote repository initially absent | 1 | Created `Jostte12/company-research-intelligence` as private |

## Completion Checks
- [ ] Backend and frontend install from documented clean setup
- [ ] Automated tests and production frontend build pass
- [ ] A real authorized company source is demonstrated and attributed
- [ ] Credential-gated features are honestly labelled awaiting configuration
- [ ] No secrets or generated private datasets are committed
- [ ] Remote main branch and latest commit are verified
