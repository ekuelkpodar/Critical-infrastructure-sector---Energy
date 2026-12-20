"""Energy-specific read-only endpoints (public, published data only).

The energy-flow diagram is assembled from EIA Monthly Energy Review tables 2.2-2.6 (consumption by end-use
sector and source). Every link value is one published MER series for one year; the endpoint only arranges
them into nodes and links. Nothing is estimated: a series that is missing for the selected year produces
no link, and the response lists it under `missing`.
"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from atlas_analytics import observations as obs
from sector_core import models as m

from ..deps import Db

router = APIRouter(prefix="/energy", tags=["energy"])

SOURCES = {
    "coal": "Coal", "natural-gas": "Natural gas", "petroleum": "Petroleum", "nuclear": "Nuclear", "hydro": "Hydroelectric",
    "wind": "Wind", "solar": "Solar", "geothermal": "Geothermal", "biomass": "Biomass",
}
SECTORS = {"electric-power": "Electric power sector", "residential": "Residential", "commercial": "Commercial",
           "industrial": "Industrial", "transportation": "Transportation", "losses": "Electrical system energy losses"}

# (MSN, from node, to node)
FLOW_SERIES: list[tuple[str, str, str]] = [
    # primary energy into the electric power sector (MER table 2.6)
    ("CLEIBUS", "coal", "electric-power"), ("NNEIBUS", "natural-gas", "electric-power"), ("PAEIBUS", "petroleum", "electric-power"),
    ("NUEGBUS", "nuclear", "electric-power"), ("HVEGBUS", "hydro", "electric-power"), ("WYEGBUS", "wind", "electric-power"),
    ("SOEGBUS", "solar", "electric-power"), ("GEEGBUS", "geothermal", "electric-power"), ("BMEIBUS", "biomass", "electric-power"),
    # primary energy used directly by end-use sectors (MER tables 2.2-2.5)
    ("CLRCBUS", "coal", "residential"), ("NNRCBUS", "natural-gas", "residential"), ("PARCBUS", "petroleum", "residential"),
    ("GERCBUS", "geothermal", "residential"), ("SORCBUS", "solar", "residential"), ("BMRCBUS", "biomass", "residential"),
    ("CLCCBUS", "coal", "commercial"), ("NNCCBUS", "natural-gas", "commercial"), ("PMCCBUS", "petroleum", "commercial"),
    ("HVCCBUS", "hydro", "commercial"), ("GECCBUS", "geothermal", "commercial"), ("SOCCBUS", "solar", "commercial"),
    ("WYCCBUS", "wind", "commercial"), ("BMCCBUS", "biomass", "commercial"),
    ("CLICBUS", "coal", "industrial"), ("NNICBUS", "natural-gas", "industrial"), ("PMICBUS", "petroleum", "industrial"),
    ("HVICBUS", "hydro", "industrial"), ("GEICBUS", "geothermal", "industrial"), ("SOICBUS", "solar", "industrial"),
    ("WYICBUS", "wind", "industrial"), ("BMICBUS", "biomass", "industrial"),
    ("CLACBUS", "coal", "transportation"), ("NGACBUS", "natural-gas", "transportation"), ("PMACBUS", "petroleum", "transportation"),
    ("REACBUS", "biomass", "transportation"),
    # electricity delivered to end-use sectors, and losses allocated to them
    ("ESRCBUS", "electric-power", "residential"), ("ESCCBUS", "electric-power", "commercial"),
    ("ESICBUS", "electric-power", "industrial"), ("ESACBUS", "electric-power", "transportation"),
    ("LORCBUS", "electric-power", "losses"), ("LOCCBUS", "electric-power", "losses"), ("LOICBUS", "electric-power", "losses"),
    ("LOACBUS", "electric-power", "losses"),
]


CORE_SERIES = ("ESRCBUS", "ESCCBUS", "ESICBUS", "NNRCBUS", "NNCCBUS", "NNICBUS", "PMICBUS", "PMACBUS", "CLEIBUS", "NNEIBUS", "NUEGBUS")


@router.get("/flow")
def energy_flow(db: Db, year: str | None = Query(None, pattern=r"^\d{4}$"), min_value: float = Query(1.0, ge=0)) -> dict:
    """U.S. energy flow (trillion Btu) from primary sources through the electric power sector to end-use sectors."""
    rows = obs.fetch(db, metric="sector-energy-consumption", region="US", period_type="year", dataset="eia-mer-national")
    if not rows:
        raise HTTPException(404, "Energy consumption by sector is not loaded")
    by: dict[str, dict[str, m.StatisticalObservation]] = {}
    for o in rows:
        by.setdefault(o.period, {})[o.entity_key.removeprefix("msn:")] = o
    # A year is offered only when the core series are all published: electricity sales to each sector, natural gas and
    # petroleum use by each sector, and coal/gas/nuclear input to power. Minor series (e.g. residential coal, which EIA
    # stopped publishing) may be missing; they are listed under `missing`, never filled in.
    complete = sorted(p for p, series in by.items() if all(msn in series and series[msn].value is not None for msn in CORE_SERIES))
    if not complete:
        raise HTTPException(404, "No year has the series needed for the energy flow")
    year = year or complete[-1]
    if year not in by:
        raise HTTPException(404, f"No energy-flow data for {year}")
    series = by[year]
    links, missing = [], []
    for msn, a, b in FLOW_SERIES:
        o = series.get(msn)
        if o is None or o.value is None:
            missing.append(msn)
            continue
        if o.value < min_value:
            continue
        links.append({"source": a, "target": b, "value": round(o.value, 1), "msn": msn, "label": o.entity_label})
    # The diagram can carry only one link per (source, target) pair. Parallel series (losses allocated to each end-use
    # sector) are shown as their arithmetic sum, and the label lists every series that was added.
    merged: dict[tuple[str, str], dict] = {}
    for link in links:
        k = (link["source"], link["target"])
        if k in merged:
            mm = merged[k]
            mm["value"] = round(mm["value"] + link["value"], 1)
            mm["msn"] = f"{mm['msn']}+{link['msn']}"
            mm["label"] = f"Sum of {mm['msn'].count('+') + 1} MER series ({mm['msn'].replace('+', ', ')})"
        else:
            merged[k] = dict(link)
    links = list(merged.values())
    used = {x for link in links for x in (link["source"], link["target"])}
    nodes = [{"key": k, "label": v, "layer": 0} for k, v in SOURCES.items() if k in used] + \
            [{"key": "electric-power", "label": SECTORS["electric-power"], "layer": 1}] + \
            [{"key": k, "label": SECTORS[k], "layer": 2} for k in ("residential", "commercial", "industrial", "transportation", "losses") if k in used]
    totals = {k: series[msn].value for k, msn in (("residential", "TERCBUS"), ("commercial", "TECCBUS"), ("industrial", "TEICBUS"),
                                                   ("transportation", "TEACBUS"), ("electric-power", "TXEIBUS")) if msn in series}
    sample = next(iter(series.values()))
    return {"year": year, "unit": "trillion Btu", "years": complete, "nodes": nodes, "links": links, "totals": totals, "missing": missing,
            "provenance": obs.provenance(sample) | {"metric": None},
            "method": ("Each link is one EIA Monthly Energy Review series (tables 2.2-2.6) for the selected year. Electricity flows to end-use "
                       "sectors are retail sales; electrical system losses are EIA's allocation of conversion, transmission and distribution "
                       "losses. Net electricity imports and small items are not shown, so the electric power node does not balance exactly. "
                       "Non-combustible renewables and nuclear are expressed in Btu using EIA's conventions (MER Appendix E)."),
            "note": "Link widths are proportional to published values. Links below the minimum value are hidden for legibility."}


@router.get("/series-catalog")
def series_catalog(db: Db) -> dict:
    """Which EIA series are loaded, grouped by metric (for explorers)."""
    out: dict[str, dict] = {}
    for d in obs.distinct_dimensions(db):
        if d["level"] != "nation" or not d["entity_key"].startswith(("msn:", "tech:", "nrc:")):
            continue
        e = out.setdefault(d["metric"], {})
        s = e.setdefault(d["entity_key"], {"key": d["entity_key"], "label": d["entity_label"], "first": d["period"], "last": d["period"], "n": 0})
        s["first"], s["last"], s["n"] = min(s["first"], d["period"]), max(s["last"], d["period"]), s["n"] + d["n"]
    names = {x.slug: (x.name, x.unit) for x in db.scalars(select(m.Metric))}
    return {"metrics": [{"metric": k, "name": names.get(k, (k, ""))[0], "unit": names.get(k, ("", ""))[1], "series": sorted(v.values(), key=lambda s: s["key"])}
                        for k, v in sorted(out.items())]}
