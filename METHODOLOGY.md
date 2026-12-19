# Methodology

## Principles

1. **Observed, dated, sourced.** Every statistic is an observation published by a named source for a stated period. The Atlas stores it with that period and never relabels it as "current".
2. **No invention.** The platform does not estimate, interpolate, forecast or back-fill missing values. An indicator without verified data is shown as *not available*, with the reason.
3. **Missing is not zero.** A withheld or absent value is stored as NULL with a suppression status and is rendered as a dash, excluded from totals and rankings, and drawn in a separate "no data" colour on maps.
4. **Like with like.** Figures from different programs are never combined into one series, even when they share a name.

## Indicators and their caveats

- **National energy statistics (EIA Monthly Energy Review).** Production, consumption by source and end-use sector, trade, electricity generation and sales, prices and emissions, stored per EIA series code (MSN) exactly as published. Annual values are calendar-year totals (EIA's "13th month" rows); monthly values are kept for recent years only. Recent months are preliminary and EIA revises them; each refresh is a new dataset version. Non-combustible renewables and nuclear are expressed in Btu using EIA's conversion conventions (MER Appendix E), which affects their apparent share of primary energy.
- **Energy flow diagram.** Each link is one published MER series for the selected year (consumption of a source by a sector, electricity sales to a sector, or electrical system losses). Where EIA publishes parallel series between the same two nodes (for example losses allocated to each end-use sector), the link shows their sum and says so. A year is offered only when every core series is published; minor series that are missing (for example residential coal, which EIA no longer publishes) are listed below the diagram and drawn as no link, never estimated. The diagram is not EIA's or LLNL's published flow chart and uses its own layout.
- **State energy statistics (EIA SEDS).** Annual state estimates of production, consumption, prices, expenditures and intensity. SEDS is itself an estimation system assembled by EIA from many surveys; the Atlas stores EIA's published values and EIA's own U.S. totals, never recomputing a national figure from states. SEDS lags the MER by about two years, so a SEDS figure and a MER figure for "the same" quantity can differ in period and in method; they are never merged.
- **Generating capacity (EIA-860M).** Net summer capacity and plant counts of operating and planned generators, summed by state and technology group from EIA's monthly generator inventory. The inventory is preliminary; planned projects are frequently delayed or cancelled, so planned capacity is a pipeline, not a forecast. Cells backed by fewer than three plants are suppressed by the Atlas.
- **Nuclear fleet status (NRC).** From the NRC's daily power reactor status reports: the number of units reported, the mean reported power level (percent of licensed thermal power) and the number at 0 percent, nationally, per day. It is an operating-status indicator, not generation, and a unit at 0 percent may be in a planned refuelling outage.
- **Establishments, employment, payroll (County Business Patterns).** Establishments with paid employees; mid-March employment; annual payroll, for 25 energy NAICS codes, 2017–2023. CBP excludes most government-owned establishments, so public power utilities and federal power agencies are under-represented in NAICS 2211. CBP applies noise infusion and withholds some cells; source flags are preserved. NAICS definitions changed between 2017 and 2022, so some detailed codes are not comparable across years.
- **Producer price indexes and monthly employment (BLS).** Index levels are relative to each series' base period and are not comparable across series. Recent months are preliminary and revised. CBP and BLS employment are different programs with different scope and timing; they are shown separately and never combined.
- **Change indicators** are computed only between two observations of the same metric from the same program, and are stored with an interval period.
- **Not loaded** (shown as not available): reliability indices (SAIDI/SAIFI), OE-417 disturbance events, hourly grid operations (EIA-930), interconnection queues, and trade values in dollars.

## Disclosure control

State is the finest geography. Facility-, generator- and reactor-level public files are aggregated in memory and only state or national totals are stored. Platform-computed cells built from fewer than three reporting units (plants for EIA-860M) are suppressed; cells withheld by the source stay withheld. No complementary-suppression analysis is performed beyond this rule, which is a known limitation recorded in the plan.

## Content

Explanatory content (subsectors, resources, technologies, threats, controls, reliability topics, regulations, incidents, courses) is original summary text written for the Atlas, each record citing registry sources. Incident case studies (for example the 2003 Northeast blackout, Winter Storm Uri, Colonial Pipeline and the 2015/2016 Ukraine grid attacks) report findings from official investigations and separate documented facts from unknowns; they describe consequences and defensive lessons, not attack procedures. Regulatory entries record a legal status and the date it was last verified (2026-12-19); several (TSA pipeline security directives, CIRCIA reporting rules, energy tax credits after 2025) are in flux and must be re-verified before relying on them.

## Knowledge graph

Nodes are published records and categories; edges are derived from the cross-references in the seed content. Each edge stores its source, an evidence statement, a confidence level, a verification status and a review date. Supply-chain and cross-sector edges link **categories** of fuels, equipment and industry, labelled *documented*, *widely accepted* or *illustrative*; widths in diagrams are uniform because no flow quantities are loaded.

## Simulations

All seven models are synthetic teaching models on fictional systems with abstract or illustrative units (fuel interruption and recovery, terminal inventory dynamics, delivery-network redundancy, restoration backlog, resource adequacy through a cold snap, frequency response after a generator trip, battery storage and the evening peak). They are not calibrated to any real grid, utility or pipeline. Results depend on the stated assumptions, are reproducible from the seed, and are labelled synthetic in the UI and in exports. Monte Carlo outputs show the median with a 5th–95th percentile band. Sensitivity analysis varies defensive levers one at a time; the models do not search for damaging scenarios and cannot be pointed at real facilities.

## Maturity self-assessment

Twelve domains themed on the DOE Cybersecurity Capability Maturity Model (C2M2), 49 practices in total, rated 0–5 (0 = not assessed). Practice text is original to the Atlas; it does not reproduce C2M2 text or scoring. A domain score is the mean of its **rated** practices; unrated practices are excluded rather than counted as zero. The overall score is the mean of rated domains. The roadmap lists practices at level 1 ("Now"), level 2 ("Next") and level 3 without confirmed evidence ("Later"). The baseline shown on the radar chart (level 3) is illustrative. This is an educational instrument designed for this platform; it is not an official C2M2 evaluation, a NERC CIP audit, an NRC, TSA or PHMSA inspection, a certification, or evidence of regulatory compliance.

## Assistant

Requests are screened for unsafe or out-of-scope intent, then answered from the top-ranked passages of published Atlas content. Without an API key the answer is the passages themselves; with one, a model writes a short answer restricted to those passages and must cite them. Citations are registry sources attached to the retrieved records, so they cannot be invented. Retrieved text is treated as data, not instructions.

## Research index

Publications are retrieved from OpenAlex by fixed topic queries and ranked by citation count. This is a bibliographic convenience, not a systematic review: some highly cited results are only loosely related to the energy sector, and inclusion is not endorsement.
