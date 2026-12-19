# Architecture

## Shape of the system

```
Browser ──► Next.js (apps/web, port 3000) ──/api/* rewrite──► FastAPI (apps/api, port 8000) ──► PostgreSQL or SQLite
              server components fetch the API;                 routers: public / interactive / private
              client components call /api through the rewrite  services: ingestion, analytics, knowledge-graph, simulation, research
```

The browser only ever talks to the web origin; Next.js proxies `/api/*` to the API. That keeps cookies first-party, lets the Content-Security-Policy stay at `connect-src 'self'`, and means there is one public hostname.

## Backend

| Package | Responsibility |
|---|---|
| `packages/sector-core` | Settings (`ATLAS_*` env), SQLAlchemy models (49 tables, 4 views), engine/session, **publication workflow** (`publication.py`), **disclosure rules** (`disclosure.py`), sector registry (`sectors.py`) |
| `services/ingestion` | One adapter per source (`eia_mer`, `eia_seds`, `eia_860m`, `nrc`, `cbp`, `bls`, `openalex`), all keyless. Each has a pure `parse_*` function and a `fetch()` that returns a `Snapshot`. `core.py` validates records and loads a snapshot as an immutable dataset version |
| `services/analytics` | Observation queries with provenance (`observations.py`), assessment scoring (`assessment.py`) |
| `services/knowledge-graph` | Builds graph nodes and edges from published content at seed time; every edge carries source, evidence, confidence and review date |
| `services/simulation` | Seven seeded models (Monte Carlo fuel interruption and resource adequacy, system-dynamics inventory and frequency response, network redundancy, discrete-event restoration, deterministic storage dispatch) plus one-at-a-time sensitivity over defensive levers |
| `services/research` | In-process TF-IDF search index over published content; the assistant (request screening → retrieval → extractive answer, or a generated answer when an API key is configured) |
| `apps/api` | FastAPI app, routers (`public`, `energy`, `interactive`, `private`), auth/session/CSRF/rate-limit dependencies, the `atlas` CLI, the idempotent seed loader |

### Data model in one paragraph

Reference content (industries, subsectors, resources, technologies, controls, regulations, courses, …) lives in typed tables that share a `PublishMixin` (`status`, `classification`, `last_verified`, `source_refs`). All statistics live in **one fact table**, `statistical_observations`: metric × entity × region × period → value, with unit, suppression status, quality flag, coverage note, and foreign keys to the **dataset version** and **source** it came from. Loading new data creates a new `dataset_versions` row; nothing is updated in place, and public queries serve the latest *published* version of each dataset. Four SQL views (`economic_indicators`, `production_statistics`, `trade_statistics`, `environmental_statistics`) expose a flat, public-only picture. See `DATA_DICTIONARY.md`.

### Why one fact table

It makes provenance uniform (every number answers "what, where, when, from whom, which version, with what caveats" the same way), makes "missing" a first-class state (NULL value + suppression status), and lets a new dataset appear across the dashboard, atlas, explorers and CSV export without new endpoints.

### Public / private separation

- Public routers apply `public_filter(Model)` (`status == 'published'` and a public classification) to every query and run responses through `scrub()`, which strips a deny-list of field names (coordinates, addresses, and similar) as defence in depth.
- Private data (`user_profiles`, `user_sessions`, `private_assessments`, `assessment_responses`, `saved_views`) is only reachable through `routers/private.py`, always filtered by the session's user id. The search index, knowledge graph, exports and assistant are built exclusively from published public tables and cannot reach private tables.
- Shared collections store *paths*, validated against an allow-list of public routes on write and again on read.

### Ingestion pipeline

Source discovery (registry YAML) → ingestion (rate-limited download with retries and checksums) → validation (known metric, permitted region and entity type, unit, sign, duplicates, missing-vs-suppressed) → normalisation → aggregation (EIA-860M generator rows are summed to state × technology and NRC unit rows to national daily indicators, in memory, and discarded) → disclosure review (small cells suppressed) → storage as a new version (`validated`) → review queue → publication by an administrator. Snapshots committed in `data/seeds/snapshots/` are loaded as published by `atlas seed`, so a fresh clone works offline.

## Frontend

- **Next.js App Router**, React server components for data pages, client components for explorers. All pages render on request (`dynamic = "force-dynamic"`) with a 30-second fetch cache, so the build needs no API and no statistic is baked into a build.
- `packages/ui` — primitives (cards, badges, callouts, tables, provenance card, states). `packages/visualizations` — `EChart` (theme-aware, table view, CSV/SVG/PNG export), `ChoroplethMap` (MapLibre with a bundled state geometry: no tile server, no external requests), `GraphView` (Cytoscape). `MoleculeViewer` (3Dmol) is kept for platform compatibility and is unused by the Energy sector. `packages/types` — API contracts.
- `src/lib/nav.ts` is the single source of truth for the 8 groups and 38 modules (sidebar, breadcrumbs, browse pages, command palette, tests).
- Shareable state lives in the URL (`useUrlState`); guest bookmarks, course progress and guest assessments live in `localStorage` and never leave the browser.
- Generic content modules are built from two components: `Library` (searchable, faceted list) and `ContentDetailPage` (sections, sources, related records from the knowledge graph).

## Sector profile and the 16-sector platform

Sector identity is data, not code:

- `sector_core/sectors.py` holds the registry of all 16 CISA sectors and a `SectorConfig` per implemented sector (number, name, description, NAICS roots, statistical-footprint note, source slug). `ATLAS_SECTOR` selects the primary one; it defaults to `energy` (Sector 08). The Chemical config (Sector 01) is still present.
- `data/seeds/sector.yaml` is the sector profile: which observations back the dashboard KPIs and their groups, the "not available" indicators, the guided knowledge-graph paths, the region headline and assistant examples. It holds **pointers to series, never numbers**; `sector_core/profile.py` loads it and the API resolves each pointer to a published observation.
- The schema is shared. Energy content is stored in the generic tables (segments = subsectors, materials = energy resources, technologies, facility types, controls, …). Chemical-only tables (`chemicals`, `chemical_families`, `chemical_identifiers`) remain in the schema, empty, so one database can later hold several sectors.
- Graph node keys use stable prefixes (`segment:`, `material:`, `industry:`, `sector:`, …) and cross-sector edges are stored as inbound/outbound relative to the primary sector, so graphs from several sector atlases can be merged into a single platform graph, a network-dynamics engine or a regulatory knowledge graph without re-keying.
- Every observation carries metric, entity key, region, period, dataset version and source, which is the contract a cross-sector analytics product would consume.

A further sector needs its own seed directory and profile, adapters for its sources and (where needed) module pages; the schema, workflow, disclosure layer, graph builder, search, assistant, simulation framework and UI kit are sector-neutral.

### Energy-specific pieces

- `routers/energy.py`: `/energy/flow` builds the Sankey from MER tables 2.2–2.6 (each link is one published series for one year; a year is offered only when every core series is published, and missing minor series are listed, never filled); `/energy/series-catalog` lists loaded national series for the explorers.
- `src/components/EnergyCharts.tsx` and `SubsectorData.tsx`: server-rendered series and breakdown cards per subsector, fetched by metric, entity list, frequency and start period.
- The statistics explorer separates annual and monthly observations ("frequency never mixed").

## Technology choices and deviations from the brief

Used as recommended: Next.js, React, TypeScript, Tailwind, Lucide, ECharts, Cytoscape, MapLibre, 3Dmol, FastAPI, Pydantic, SQLAlchemy, Alembic, PostgreSQL, Docker Compose, GitHub Actions, Pytest, Vitest, Playwright.

Deliberately not used (yet), and why:

| Recommended | Decision |
|---|---|
| shadcn/ui, TanStack Table, React Flow, D3 | A small in-house kit (`packages/ui`) and ECharts cover the current needs with fewer dependencies. The Sankey and flow views use ECharts; the sortable table is ~100 lines |
| Redis, Celery/queue | Ingestion is a CLI command; the rate limiter is in-process. Needed only when the API runs as several processes |
| pgvector / embeddings | Search and retrieval use an in-process TF-IDF index, which works with no API key and no extension. Adequate for ~600 content records |
| Neo4j | The graph (560 nodes, 3,850 edges) is stored relationally and served by Cytoscape |
| PostGIS, DuckDB, Polars | State-level choropleths need no spatial database; data volumes are small |
| Object storage | Snapshots are JSON files in the repository |

These are recorded as pending options in `IMPLEMENTATION_PLAN.md`, not as completed work.
