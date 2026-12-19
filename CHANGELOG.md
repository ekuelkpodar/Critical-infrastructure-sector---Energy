# Changelog

## 0.2.0 — 2026-12-19 (unreleased) — Energy Intelligence Atlas, Sector 08 of 16

The application was re-based from the Chemical Intelligence Atlas (Sector 01) onto the U.S. Energy Sector. Architecture, design system, rules and platform shape are unchanged; data, content and sector-specific modules are new. Versions below 0.2.0 describe the Chemical Atlas this codebase came from.

### Added
- Keyless ingestion adapters for the EIA Monthly Energy Review, EIA State Energy Data System, EIA-860M (aggregated to state × technology, small cells suppressed) and NRC reactor status (aggregated to national daily indicators); Census CBP and BLS adapters re-targeted at 25 energy NAICS codes and energy price/employment series. Seven dated snapshots, 53,424 observations, 43 metrics.
- `SectorConfig` for Energy (number 8, default sector), a data-driven sector profile (`data/seeds/sector.yaml`) for KPIs, guided paths and examples, and a profile-driven national overview (22 KPIs, 5 indicators listed as not available).
- Energy flow explorer (`/energy/flow`, Sankey from MER tables 2.2–2.6, year selectable, missing series listed).
- Eight subsector pages with their own data panels: electricity, petroleum, natural gas, renewable energy, nuclear power, energy storage, coal, hydrogen and emerging fuels.
- Energy content: 13 resources, 11 ecosystem categories, 38 NAICS industries, 19 facility types, 35 technologies, 16 threat categories, 58 controls, 15 reliability and safety topics, 31 regulatory documents (status verified 2026-12-19), 16 incident case studies, 54 institutions, 20 courses, a 12-domain C2M2-themed self-assessment, supply chain (31 categories, 54 links), cross-sector dependencies for all 16 sectors; knowledge graph of 560 nodes and 3,850 edges.
- Three energy simulation models: resource adequacy through a cold snap, frequency response after a generator trip, battery storage and the evening peak (seven models in total).
- Statistics explorer frequency selector (annual and monthly never mixed); `period_type` and `period_from` observation filters; energy search synonyms; assistant screening for grid, substation, pipeline and reactor attack requests.
- `ATLAS_E2E_CHROMIUM` option for Playwright and the screenshot script.

### Changed
- Navigation: 8 groups, 38 modules. Raw materials became Energy resources (`/resources`); process safety became Reliability and safety (`/reliability`).
- Branding: Energy Intelligence Atlas · Applied Insight · Sector 08 of 16, driven from one `SITE` constant.

### Removed
- Chemical encyclopedia, fertilizer module, and the FAOSTAT, EPA TRI, PubChem and Census trade adapters. Chemical tables remain in the schema (empty) for platform compatibility.

### Fixed during verification
- The energy flow defaulted to 2007 because a discontinued coal series was treated as required; years now depend on core series only.
- Parallel loss links between the same two Sankey nodes are merged into one labelled sum.
- Eight energy layers were missing from the atlas layer selector, which only listed the chemical-era domains.
- Three cited source URLs returned 404 and were replaced; the NRC status file moved and the adapter follows its new location.

## 0.1.0 — 2026-12-15 (unreleased)

First working version.

### Added
- FastAPI backend with a 49-table schema, Alembic migration, SQLite and PostgreSQL support, and the `atlas` CLI (migrate, seed, ingest, review, set-role, serve).
- Publication workflow, data classifications, role-based access and a server-side disclosure layer.
- Ingestion adapters for Census County Business Patterns, BLS, FAOSTAT, EPA TRI, PubChem, OpenAlex and Census international trade (the last not yet run), with validation, versioned snapshots and a review queue.
- Seed content: 55 industries, 54 chemicals, 49 security controls, 29 technologies, 13 threat categories, 15 process-safety topics, 38 guidance topics, 12 incident case studies, 20 regulatory documents, 69 organisations, 24 courses; knowledge graph of 546 nodes and 2,625 edges.
- Next.js application with 36 modules: dashboard, taxonomy, encyclopedia with 3D structures, state atlas, knowledge graph, supply chain, cross-sector explorer, statistics explorers, security and safety libraries, simulation laboratory, research index, academy, reports and sharing, assistant, private self-assessment, data registry, administration.
- Accounts with sessions, CSRF protection, rate limiting, audit log and account deletion.
- Test suites: 68 API tests, 12 unit tests, 84 end-to-end, accessibility and mobile tests.
- Documentation set, CI workflow (passing on GitHub Actions) and a Docker Compose stack (not yet run).
- README screenshots (`scripts/capture-screenshots.mjs`) and a static project page for GitHub Pages (`docs/index.html`).

### Fixed during verification
- Region code columns were too narrow for census-region codes on PostgreSQL.
- Charts could take their first paint with light-theme colours in dark mode.
- The assistant's request screen missed some instruction-override phrasings.
- Small touch targets in related-link lists; horizontal overflow on the overview page at phone width.
- Uvicorn's access log recorded query strings; it is now disabled in favour of the path-only structured log.
- Deleting an account now also deletes that user's published collections.
- A fresh clone could not build the web app because `apps/web/public/` did not exist (found by the first CI run).
- Radar chart axis labels were clipped in narrow cards; long names now wrap.
