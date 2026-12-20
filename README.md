# Energy Intelligence Atlas

**Understanding, Visualizing and Protecting America's Energy Critical Infrastructure** · Applied Insight · Sector 08 of the 16 U.S. critical infrastructure sectors

A working web application for learning about the U.S. Energy Sector: how energy is produced, converted, moved and used; where generation, consumption and the energy workforce are concentrated (at state level); how the sector connects to the other fifteen; and how operators keep it reliable, safe, secure and resilient. It is built for students, engineers, defenders, researchers and policymakers.

It is built on the architecture, design system and rules of the Applied Insight **Chemical Intelligence Atlas** (Sector 01) and keeps the same platform shape (sector registry, one fact table, publication workflow, disclosure layer, knowledge graph), so both can later be combined in a 16-sector platform.

It is deliberately **not** a facility directory or a reconnaissance tool: there are no plant, substation, pipeline or other facility locations, no network details and no security assessments of real organisations anywhere in it. Generator- and reactor-level public files are aggregated in memory and only state or national totals are stored. See [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md).

![National Energy Overview: KPI cards with period, scope, source and verification date](docs/screenshots/overview.png)

## Screenshots

All screenshots are of the running application with the data committed in this repository. Regenerate them with `node scripts/capture-screenshots.mjs` while the app is running.

| | |
|---|---|
| **Energy flow explorer** — a Sankey of U.S. energy from primary sources through the power sector to end uses, every link one published EIA series.<br>![Energy flow explorer](docs/screenshots/energy-flow.png) | **Electricity subsector** — generation mix, sales, capacity, prices and the planned-capacity pipeline from EIA data.<br>![Electricity subsector](docs/screenshots/electricity.png) |
| **Geographic atlas** — state choropleths of production, consumption, prices, capacity and employment. No facility locations.<br>![Geographic atlas](docs/screenshots/atlas.png) | **Knowledge graph** — guided paths such as "from wellhead to wall socket"; every relationship carries its source.<br>![Knowledge graph](docs/screenshots/graph.png) |
| **Supply chain** — fuel and equipment categories only, each link labelled with its evidence status.<br>![Supply chain](docs/screenshots/supply-chain.png) | **Cyber defense library** — 58 defensive controls organised by NIST CSF 2.0 function, with energy context.<br>![Cyber defense library](docs/screenshots/cyber-defense.png) |
| **Reliability and safety** — defense in depth for the grid, barrier thinking and 15 reliability topics.<br>![Reliability and safety](docs/screenshots/reliability.png) | **Simulation laboratory** — seven seeded synthetic models, including resource adequacy, frequency response and storage peak shaving.<br>![Simulation laboratory](docs/screenshots/simulation.png) |
| **Maturity self-assessment** — private, 12 domains themed on the DOE C2M2, radar profile and roadmap.<br>![Security maturity self-assessment](docs/screenshots/assessment.png) | **Regulatory library** — 31 documents, each with a legal status and the date it was verified.<br>![Regulatory library](docs/screenshots/regulations.png) |

Light and dark themes are both supported ([overview in the light theme](docs/screenshots/overview-light.png), [home page](docs/screenshots/home.png), [academy](docs/screenshots/academy.png)).

## What is in it

8 navigation groups, 38 modules.

| Area | Modules |
|---|---|
| Explore | National energy overview (22 KPIs with full provenance, 5 indicators listed as not available), energy flow explorer, state-level geographic atlas, knowledge graph, cross-sector dependencies (all 16 sectors, inbound and outbound) |
| Energy systems | Eight subsector pages with their own data panels: electricity, petroleum, natural gas, renewable energy, nuclear power, energy storage, coal, hydrogen and emerging fuels |
| Industry | 38 NAICS energy industries with Census and BLS statistics, 11 ecosystem categories, 19 generic facility types, 54 institutions (regulators, agencies, reliability bodies, laboratories, standards bodies, associations) |
| Intelligence | Supply chain (31 categories, 54 links, 9 resilience strategies), 13 energy resources, statistics explorer (frequency never mixed), trade, economy and prices, environment |
| Security and reliability | 35 operational technologies (9 emerging), 16 threat categories, 58 defensive controls by NIST CSF 2.0 function, physical security, 15 reliability and safety topics, 16 incident case studies (49 lessons), 31 regulatory documents (64 version entries), emergency preparedness, resilience, a private self-assessment |
| Research and simulation | Seven synthetic simulation models with sensitivity analysis over defensive levers, research index (OpenAlex), emerging technologies |
| Learn | 20 courses (79 lessons, 100 quiz questions) with progress tracking, reports and shareable collections, the cited Energy Intelligence Assistant |
| Data and administration | Source registry (158 sources), datasets, pipeline, review queue, roles, audit log |

### Real data loaded today

53,424 observations across seven datasets, each a dated snapshot under `data/seeds/snapshots/` and refreshable with `uv run atlas ingest <adapter>`. **No API keys are needed.**

| Dataset | Source | Coverage |
|---|---|---|
| `eia-mer-national` | EIA Monthly Energy Review (24 tables, keyless CSV) | U.S., annual 1949–2025 and monthly for recent years to 2026-10 |
| `eia-seds-states` | EIA State Energy Data System (keyless complete file) | 50 states, DC and U.S., 2005–2024 |
| `eia-860m-capacity` | EIA-860M generator inventory, aggregated to state × technology | as of 2026-10; cells backed by fewer than 3 plants suppressed |
| `nrc-reactor-status` | NRC power reactor status reports, aggregated to the national fleet | daily, 2025-12-19 to 2026-12-18 |
| `census-cbp-energy` | Census County Business Patterns, 25 energy NAICS codes | states and U.S., 2017–2023 |
| `bls-energy-series` | BLS producer price indexes and employment (keyless v1 API) | monthly, 2017-01 to 2026-11 |
| OpenAlex | Research publications on energy-sector themes | 123 records |

What is **not** loaded (reliability indices, OE-417 disturbance events, hourly grid data, interconnection queues, trade values in dollars) is listed in [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) and shown in the app as "not available" rather than estimated.

## Quick start

Requirements: [uv](https://docs.astral.sh/uv/) (it installs Python 3.11 for you), Node 22 and pnpm.

```bash
pnpm setup        # uv sync, pnpm install, create the database, load seeds and data snapshots
pnpm dev:api      # terminal 1 - API on http://127.0.0.1:8000  (docs at /api/docs)
pnpm dev:web      # terminal 2 - web app on http://localhost:3000
```

No configuration is needed: the default database is a SQLite file at `data/atlas.db` and all data comes from snapshots committed under `data/seeds/`. To use PostgreSQL or an AI model for the assistant, copy `.env.example` to `.env`.

```bash
ATLAS_DATABASE_URL=postgresql://localhost/atlas uv run atlas migrate && uv run atlas seed
uv run atlas ingest eia-mer      # refresh one dataset; new versions wait in the review queue
docker compose up --build        # PostgreSQL + API + web (see infrastructure/README.md for its status)
```

To get an administrator account, set `ATLAS_BOOTSTRAP_ADMIN_EMAIL` before registering with that address, or run `uv run atlas set-role <email> administrator`.

## Tests

```bash
pnpm test:api     # 83 pytest tests: rules, parsers, API, auth, privacy isolation, energy flow, assistant screening
pnpm test:web     # 12 Vitest unit tests
pnpm test:e2e     # 92 Playwright tests: every route, key flows, axe accessibility (light and dark), mobile
pnpm typecheck && uv run ruff check .
```

Playwright uses the system Chrome by default; set `ATLAS_E2E_CHROMIUM=/path/to/chrome` to use another Chromium build.

## Repository layout

```
apps/api            FastAPI application, CLI (`atlas`), seed loader, energy endpoints (routers/energy.py)
apps/web            Next.js application (App Router)
packages/sector-core   settings, database models, publication workflow, disclosure rules, sector registry and profile
packages/ui, types, visualizations   shared React primitives, TypeScript contracts, chart/map/graph components
services/ingestion  source adapters (eia_mer, eia_seds, eia_860m, nrc, cbp, bls, openalex) and validation
services/analytics  observation queries, assessment scoring       services/knowledge-graph  graph builder
services/simulation simulation models                              services/research   search index and assistant
data/seeds          registry, sector profile, content (YAML) and dated data snapshots      data/synthetic  fictional examples
database/migrations Alembic migrations                   database/schemas    exported PostgreSQL schema
tests/api, tests/e2e    automated tests                  infrastructure      Dockerfiles
docs                design system, screenshots and the GitHub Pages project page (docs/index.html)
```

## Documentation

[ARCHITECTURE.md](ARCHITECTURE.md) · [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) (status of everything, including what is unfinished) · [METHODOLOGY.md](METHODOLOGY.md) · [DATA_SOURCES.md](DATA_SOURCES.md) · [DATA_DICTIONARY.md](DATA_DICTIONARY.md) · [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md) · [SECURITY.md](SECURITY.md) · [PRIVACY.md](PRIVACY.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md) · [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md) · [data/seeds/content/ENERGY_CONTENT_SPEC.md](data/seeds/content/ENERGY_CONTENT_SPEC.md)

## Important notices

Educational and research use. Not legal, engineering, safety, security or compliance advice. Statistics are dated observations from the cited sources with the limitations stated beside them; verify against the source before relying on a figure. Regulatory entries (for example TSA pipeline security directives, CIRCIA rules and energy tax credits) change often: each shows the date it was last verified. The maturity self-assessment is a platform-specific educational tool, not an official C2M2 evaluation, a NERC CIP audit or a regulatory determination.
