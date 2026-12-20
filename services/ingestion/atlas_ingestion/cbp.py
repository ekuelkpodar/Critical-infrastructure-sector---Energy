"""Census County Business Patterns: energy industries (electric power, natural gas distribution, oil and gas
extraction, coal mining, refining, pipelines and petroleum terminals) by state, from the official bulk "complete" files.

The Census Data API now requires a key, so this adapter uses the keyless bulk downloads instead.
"""
from __future__ import annotations

import csv
import io
import zipfile
from datetime import date

from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file
from .regions import STATE_FIPS

BASE = "https://www2.census.gov/programs-surveys/cbp/datasets/{year}/cbp{yy}{geo}.zip"
# Industries extracted: the NAICS categories that make up the statistical footprint of the Energy Sector.
# NAICS 221 (Utilities) also contains water and sewage systems (2213), so 2211 and 2212 are the energy totals.
INDUSTRIES = {
    "2211": "Electric power generation, transmission and distribution",
    "22111": "Electric power generation",
    "221111": "Hydroelectric power generation",
    "221112": "Fossil fuel electric power generation",
    "221113": "Nuclear electric power generation",
    "221114": "Solar electric power generation",
    "221115": "Wind electric power generation",
    "221116": "Geothermal electric power generation",
    "221117": "Biomass electric power generation",
    "221118": "Other electric power generation",
    "22112": "Electric power transmission, control, and distribution",
    "221121": "Electric bulk power transmission and control",
    "221122": "Electric power distribution",
    "2212": "Natural gas distribution",
    "211": "Oil and gas extraction",
    "2121": "Coal mining",
    "213111": "Drilling oil and gas wells",
    "213112": "Support activities for oil and gas operations",
    "324": "Petroleum and coal products manufacturing",
    "32411": "Petroleum refineries",
    "486": "Pipeline transportation",
    "4861": "Pipeline transportation of crude oil",
    "4862": "Pipeline transportation of natural gas",
    "4869": "Other pipeline transportation",
    "42471": "Petroleum bulk stations and terminals",
}
NAICS_VINTAGE = {2017: "NAICS 2017", 2022: "NAICS 2017", 2023: "NAICS 2022"}
NOISE = {"G": "noise infusion under 2%", "H": "noise infusion 2% to under 5%", "J": "noise infusion 5% or more",
         "D": "withheld by source", "S": "withheld by source (quality)", "N": "not available"}


def _clean(code: str) -> str:
    return code.replace("/", "").replace("-", "").strip()


def parse_cbp(text: str, year: int, national: bool) -> list[ObservationRecord]:
    """Parse one CBP complete file into observation records (pure function; unit-tested)."""
    reader = csv.DictReader(io.StringIO(text))
    reader.fieldnames = [f.lower() for f in (reader.fieldnames or [])]
    cov = f"County Business Patterns {year}, {NAICS_VINTAGE.get(year, 'NAICS')} basis, all legal forms of organization"
    out: list[ObservationRecord] = []
    present: set[tuple[str, str]] = set()
    for row in reader:
        code = _clean(row["naics"])
        if code not in INDUSTRIES or row.get("lfo", "-") != "-":
            continue
        region = "US" if national else row["fipstate"].zfill(2)
        if region != "US" and region not in STATE_FIPS:
            continue
        present.add((region, code))
        common = dict(entity_type="industry", entity_key=f"naics:{code}", entity_label=INDUSTRIES[code],
                      region_code=region, period=str(year), coverage=cov)

        def flag(col: str) -> str | None:
            f = (row.get(col) or "").strip()
            return f"{f}: {NOISE.get(f, 'source flag')}" if f else None

        def num(col: str) -> float | None:
            v = (row.get(col) or "").strip()
            return float(v) if v not in ("", "N", "D") else None

        out.append(ObservationRecord(metric="establishments", value=num("est"), unit="establishments", **common))
        for metric, col, fcol, unit, scale in (("employment", "emp", "emp_nf", "employees", 1), ("annual-payroll", "ap", "ap_nf", "USD", 1000)):
            f = (row.get(fcol) or "").strip()
            v = num(col)
            withheld = f in ("D", "S") or v is None or (v == 0 and f in ("D", "S", "N"))
            out.append(ObservationRecord(
                metric=metric, unit=unit, quality_flag=flag(fcol),
                value=None if withheld else v * scale,
                suppression_status="suppressed_by_source" if withheld else "none", **common))
    if not national:
        # CBP omits cells with fewer than three establishments. Record them as suppressed - never as zero.
        for fips in STATE_FIPS:
            for code, label in INDUSTRIES.items():
                if (fips, code) not in present:
                    for metric, unit in (("establishments", "establishments"), ("employment", "employees"), ("annual-payroll", "USD")):
                        out.append(ObservationRecord(
                            metric=metric, unit=unit, entity_type="industry", entity_key=f"naics:{code}", entity_label=label,
                            region_code=fips, period=str(year), value=None, suppression_status="suppressed_by_source",
                            note="No row published for this state and industry: either no establishments or fewer than three (withheld by Census). The file does not distinguish the two.",
                            coverage=cov))
    return out


def fetch(years: tuple[int, ...] = (2017, 2022, 2023)) -> Snapshot:
    raw = get_settings().raw_dir / "cbp"
    snap = Snapshot(dataset="census-cbp-energy", adapter="cbp", version_label=date.today().isoformat(), retrieved_at=date.today())
    with http_client() as client:
        for year in years:
            for geo, national in (("us", True), ("st", False)):
                url = BASE.format(year=year, yy=str(year)[2:], geo=geo)
                path = download(client, url, raw / f"cbp{year}{geo}.zip")
                snap.source_urls.append(url)
                snap.raw_checksums[path.name] = sha256_file(path)
                with zipfile.ZipFile(path) as zf:
                    text = zf.read(zf.namelist()[0]).decode("latin-1")
                snap.records.extend(parse_cbp(text, year, national))
    snap.notes.append(f"Extracted {len(INDUSTRIES)} energy NAICS categories (2211, 2212, 211, 2121, 324, 486, 42471 and their detail). Payroll converted from $1,000 to dollars.")
    return snap
