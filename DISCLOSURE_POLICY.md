# Disclosure policy

The Atlas exists for education, reliability and safety, defensive cybersecurity and resilience of the energy sector. It must never become a tool for reconnaissance or attack planning. Public availability of a source does not make every combination of its data appropriate to republish; this policy describes what the platform publishes, what it refuses to hold, and how that is enforced.

## What the Atlas publishes

- National, regional and state-level statistics from public sources, with source suppression preserved.
- Educational descriptions of subsectors, energy resources, industries, generic facility *types*, technologies, threat *categories*, defensive controls, safety practices, regulations and documented incidents.
- Relationships between **categories** (industries, sectors, fuels, equipment), each labelled with its evidence status.
- National aggregates of public generator and reactor status files (for example total operating capacity by state and technology, or the share of the reactor fleet operating on a given day) — never the unit-level rows.
- Synthetic simulations of fictional systems.

## What the Atlas does not hold or publish

- Locations, coordinates or addresses of real facilities (power plants, substations, transmission lines, pipelines, compressor stations, terminals, refineries, control centers); any map layer below state level.
- Fuel inventories, storage quantities or reserve information tied to a place or organisation; plant- or unit-level operating status.
- Site layouts, one-line diagrams, grid topology, network diagrams, device configurations, credentials, or connectivity information.
- Assessments, rankings or labels of the security or safety weaknesses of real organisations or facilities.
- Supplier–customer relationships between named companies or sites.
- Exploit or bypass techniques, attack procedures against grid, pipeline or plant control systems, lists of critical nodes or choke points, or procedures for causing outages, releases or equipment failure.
- Users' private assessment results.

## Enforcement in the system

| Control | Where |
|---|---|
| Regions restricted to nation / region / state; other codes rejected at load | `atlas_ingestion.core.validate_records`, database check constraint |
| Observation entities restricted to industries, series, technology groups and similar categories — no facility entity type | `sector_core.disclosure.ALLOWED_OBSERVATION_ENTITIES` |
| Generator-level (EIA-860M) and unit-level (NRC) source data aggregated in memory; plant and unit rows never stored | `atlas_ingestion.eia_860m`, `atlas_ingestion.nrc` |
| Minimum cell size of 3 reporting units for platform aggregates (`ATLAS_MIN_CELL_SIZE`) | `sector_core.disclosure.cell_is_disclosable` |
| Source suppression flags preserved; suppressed values are NULL | loader + API |
| Only `published` records with a public classification are served | `public_filter` on every public query |
| Deny-list of sensitive field names stripped from all public responses | `sector_core.disclosure.scrub` |
| Nothing is published automatically; an administrator approves each dataset version | review queue |
| Shared collections limited to an allow-list of public routes | `routers/private.py` |
| Assistant declines hazardous-procedure, offensive (including grid, substation and pipeline attack), targeting and prompt-injection requests; answers only from published content | `atlas_research.assistant` |
| Simulations accept only bounded abstract parameters; sensitivity limited to defensive levers | `atlas_simulation.models` |

Automated tests in `tests/api` cover each of these.

## Reviewing new data or content

Before approving anything in the review queue, a reviewer should ask: Does it stay at or above state level? Could it be combined with other Atlas data to profile a specific site? Does it preserve the source's suppression? Does it describe how to defend rather than how to attack? Is every claim sourced and dated? If any answer is unsatisfactory, reject it; rejected versions are retained but can never be published.

## Reporting a concern

If you believe something in the Atlas could enable harm, or reveals information about a specific facility or organisation, report it to the maintainers privately (see `SECURITY.md`). Content of concern is withdrawn first and assessed second.
