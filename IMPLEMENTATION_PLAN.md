# Implementation plan and status

Source of truth for what is **done and tested**, **done but not fully tested**, **pending** and **blocked** in the Energy Intelligence Atlas (Sector 08 of 16). Last updated 2026-12-19.

Legend: ✅ implemented and covered by automated tests · 🟡 implemented, checked by hand or only partly tested · ⬜ not implemented · ⛔ blocked on something external.

## Scope and specification

The Energy Atlas re-bases the Applied Insight Chemical Intelligence Atlas (Sector 01) onto the U.S. Energy Sector, keeping its architecture, design system, rules and platform shape. The build request referred to a specification file, `Energy-Atlas-Claude-Code.md`; that file was **not found** in this repository, the Chemical Atlas repository or the connected workspaces, so scope was taken from the request itself: electricity, petroleum, natural gas, renewable energy, nuclear electricity generation, energy storage, national statistics, geographic visualization, energy economics, interactive energy flow diagrams, knowledge graphs, defensive cybersecurity, regulatory intelligence, a simulation laboratory and a learning academy, with compatibility for a future unified 16-sector platform. Items the missing specification may have required beyond that are unknown.

## Verification performed (2026-12-19)

| Check | Result |
|---|---|
| `uv run pytest tests/api` on SQLite | 83 passed |
| Same suite on PostgreSQL 16 (`ATLAS_TEST_DATABASE_URL`) | 83 passed |
| `pnpm test:web` (Vitest) | 12 passed |
| `pnpm test:e2e` (Playwright, Chromium against a production build) | 92 passed: every route renders without errors; 9 user flows (overview provenance, search, energy flow year change, atlas selection, simulation, academy quiz, guest assessment, assistant, account lifecycle); axe WCAG 2.2 AA scan in light and dark themes; mobile layout checks and the navigation drawer |
| `pnpm typecheck`, `uv run ruff check .` | clean |
| `next build` (production) | succeeds |
| `atlas seed` on a fresh database | 0 warnings (no dangling references); 53,424 observations, 0 rejected rows |
| Source URL check (HTTP, 2026-12-19) | 158 registry sources and 53 organisation websites requested. 94 sources and 34 websites answered 200 (including 4 corrected during the check); 3 dead URLs were replaced. 62 sources and 19 websites (cisa.gov, ferc.gov, congress.gov, osha.gov, fema.gov, bls.gov, census.gov, iso.org and others) refused automated requests from the check environment with bot-protection pages (Akamai "Access Denied", Cloudflare challenge) and are **unverified, not known broken**. The OE-417 page did not respond; its URL was confirmed by search. All seven ingestion endpoints were fetched successfully |
| Manual review | Overview, energy flow, electricity subsector, atlas and other pages viewed as screenshots in both themes |

Not verified: Docker images and `docker compose up` (no Docker daemon in the build environment); GitHub Actions CI on this branch (no pull request was opened); Firefox and Safari; screen readers; the generative assistant path (no API key configured); load testing; subject-matter or legal review of the content.

## Phase 1 — Foundation

| Item | Status |
|---|---|
| Monorepo (uv + pnpm workspaces), settings, CLI | ✅ |
| Schema: 49 tables + 4 views, Alembic migration, SQLite and PostgreSQL | ✅ |
| Publication workflow, classifications, roles | ✅ |
| Disclosure layer (geography limit, entity allow-list, minimum cell size, field deny-list including plant and unit identifiers) | ✅ |
| Sector registry (16 sectors), Energy `SectorConfig` (Sector 08, default), data-driven sector profile (`sector.yaml`) | ✅ |
| Source registry (158 sources, 7 datasets, 43 metrics) and seed loader | ✅ |
| Design system, app shell, 8 groups / 38 modules, breadcrumbs, command palette, light/dark, guided tour | ✅ (tour: 🟡 manual only) |
| CI workflow (lint, API tests on SQLite and PostgreSQL, typecheck, unit tests, build, end-to-end) | 🟡 carried over from the Chemical Atlas, where it passed; **not run** for this branch |
| Docker Compose, Dockerfiles | 🟡 written, **not run** |

## Phase 2 — National statistics, geography and economics

| Item | Status |
|---|---|
| EIA Monthly Energy Review adapter (24 tables, keyless CSV): annual 1949–2025, recent monthly to 2026-10 | ✅ |
| EIA SEDS adapter (keyless complete file): states, DC and U.S., 2005–2024 | ✅ |
| EIA-860M adapter: operating/planned capacity and plants by state × technology, battery energy, plants aggregated in memory, cells under 3 plants suppressed | ✅ |
| NRC reactor status adapter: national daily units reported, mean power, units at 0 % | ✅ |
| Census CBP (25 energy NAICS codes, 2017–2023) and BLS (PPI and CES energy series) | ✅ |
| National overview: 22 KPIs in 5 groups with definition, value, unit, period, scope, source, verification date, methodology, limitations; 5 indicators shown as not available | ✅ |
| Eight subsector pages with data panels (electricity, petroleum, natural gas, renewables, nuclear, storage, coal; hydrogen says no data is loaded) | ✅ (rendered by e2e; chart content 🟡 manual) |
| Statistics explorer with frequency selector (annual and monthly never mixed), trade, economy and environment pages, CSV export with provenance | ✅ |
| Geographic atlas: 14 state layers (production, consumption, per-capita, prices, expenditures, intensity, capacity, plants, battery energy, establishments, employment, payroll) plus a change layer; ranking, region panel, accessible table | ✅ |
| Energy trade in dollars (Census trade) | ⬜ Btu trade from the MER is shown; dollar values are listed as not available |
| Reliability indices (EIA-861 SAIDI/SAIFI), OE-417 disturbance events, EIA-930 hourly grid data, interconnection queues (LBNL) | ⬜ listed as not available; sources registered |
| EIA Open Data API v2, EIA STEO forecasts | ⬜ not used: v2 needs a key, and forecasts are not observations |

## Phase 3 — Energy flows and relationships

| Item | Status |
|---|---|
| Energy flow explorer: Sankey from MER tables 2.2–2.6, year in the URL, detail threshold, sector totals table, method note, missing series listed; years offered only when all core series exist | ✅ |
| Knowledge graph (560 nodes, 3,850 edges) with per-edge source, evidence, confidence, review date; filters, search, neighbourhoods, 5 guided paths, list view, JSON export | ✅ |
| Supply chain: 31 categories, 54 links with evidence status, 9 resilience strategies, Sankey | ✅ |
| Cross-sector explorer for all 16 sectors (inbound and outbound dependencies) | ✅ |
| Quantified supply-chain flows | ⬜ link widths are uniform and labelled as such (the energy flow Sankey is the quantified view) |

## Phase 4 — Security, reliability and regulation

| Item | Status |
|---|---|
| Operational technology (35 entries incl. SCADA, EMS, DER, BESS, protection relays; 9 emerging), 16 threat categories, 58 defensive controls across the six NIST CSF 2.0 functions | ✅ |
| Physical security, emergency preparedness and resilience guidance | ✅ |
| Reliability and safety (15 topics; defense-in-depth, barrier and bow-tie diagrams) | ✅ |
| Incident library (16 case studies, 49 lessons with evidence status) | ✅ |
| Regulatory library (31 documents, 64 version entries, legal status + verification date 2026-12-19; NERC CIP, FERC orders, TSA pipeline directives, NRC rules, CIRCIA, PHMSA, IRA/OBBBA credits) | ✅ (status text 🟡 needs re-verification as rules change) |
| Private maturity self-assessment (12 C2M2-themed domains, 49 practices, radar, roadmap, print, guest and saved modes) | ✅ |
| Assistant screening for energy attack, targeting and blackout-causing requests | ✅ |
| PDF generation on the server | ⬜ reports use the browser's print-to-PDF |

Content in this phase is original educational summary text citing public sources, drafted for this build. It has **not** been reviewed by subject-matter experts or counsel; that review is a prerequisite for relying on it.

## Phase 5 — Simulation, research and learning

| Item | Status |
|---|---|
| Simulation lab, seven synthetic models: fuel interruption (Monte Carlo), terminal inventory (system dynamics), delivery-network redundancy (network), restoration backlog (discrete-event), resource adequacy through a cold snap (Monte Carlo), frequency response after a generator trip (system dynamics), battery storage and the evening peak (deterministic dispatch); seeds, bands, sensitivity over defensive levers, CSV/JSON export | ✅ |
| Agent-based modelling, power-flow or production-cost models, forecasting | ⬜ listed as planned in the UI |
| Research index (123 OpenAlex records) | ✅; 🟡 relevance — topical, citation-ranked queries |
| Learning academy: 20 courses, 79 lessons, 100 quiz questions, server-checked quizzes, browser-stored progress | ✅ |
| Assistant: retrieval mode with citations and request screening | ✅ |
| Assistant: generated answers via the Anthropic API | 🟡 implemented, **never exercised** (no key) |
| Semantic (embedding) search | ⬜ TF-IDF only |

## Phase 6 — Sharing, administration and hardening

| Item | Status |
|---|---|
| Accounts, sessions, CSRF, roles, rate limiting, audit log, account deletion | ✅ |
| Review queue and publication (CLI and `/admin`), user role management | ✅ |
| Share links with URL state, citations, print briefs, chart SVG/PNG/CSV, public collections restricted to public routes | ✅ (chart image export 🟡 manual) |
| Project page (`docs/index.html`): static overview and screenshots | 🟡 static page; no hosted live demo |
| Password reset, e-mail verification, MFA; shared rate-limit store; background job runner | ⬜ |

## Compatibility with the future platform

| Target | What is in place | Status |
|---|---|---|
| Unified 16-sector platform | Sector registry and per-sector config; shared schema (chemical tables kept, empty); sector profile file; `SITE` branding constant; nav and module counts data-driven | 🟡 single-sector deployment; no multi-sector database has been assembled |
| Network Dynamics Engine | Graph nodes with stable prefixed keys; cross-sector edges with direction, evidence and confidence; graph JSON export | 🟡 export format exists; no integration contract agreed |
| MarketAnalytics360 | Uniform observation contract (metric, entity, region, period, unit, dataset version, source) via `/observations` and CSV export | 🟡 API exists; no integration built |
| Regulatory Intelligence Knowledge Graph | Regulatory documents with versions, status and verification date as graph nodes linked to controls and subsectors | 🟡 data exists; no integration built |
| Autonomous Cyber Defense platform | Threat categories and controls keyed and linked (CSF functions) | 🟡 defensive reference data only; no operational integration, by design |

## Known limitations

- MER annual values for the current year are partial until EIA publishes the full year; the overview uses the latest complete year.
- SEDS lags two years behind the MER; state and national figures for "the same" quantity can differ in period and method.
- EIA-860M is a single month (2026-10); no capacity history is loaded.
- CBP under-represents publicly owned utilities; it is labelled but not corrected.
- Small-cell suppression is a single rule with no complementary suppression.
- Unused schema tables: `chemicals`, `chemical_families`, `chemical_identifiers`, `hazard_categories`, `organization_categories`, `products`, `reports`, `bookmarks`.
- The search index is rebuilt in memory after a seed or a review decision, in that process only.
- Snapshots are dated 2026-12-19; nothing refreshes them automatically.
- Four organisation or source URLs were flagged by content authors for extra checking (NRC safety culture, ACP, SERC, the renamed National Laboratory of the Rockies); they could not all be verified automatically.

## Next steps, in priority order

1. Open a pull request so CI runs on GitHub; fix whatever it reveals. Run `docker compose up --build` on a machine with Docker.
2. Subject-matter and legal review of reliability, security and regulatory content; re-verify TSA, CIRCIA and tax-credit statuses.
3. Check the 81 bot-protected URLs from a normal browser.
4. Ingest EIA-861 reliability indices and OE-417 events (both public, keyless files), and EIA-860M history.
5. Exercise and evaluate the generative assistant path with an API key, including adversarial prompts.
6. Manual accessibility audit and device testing.
7. Password reset and e-mail verification; shared rate-limit store; nonce-based CSP.
