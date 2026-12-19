"""EIA State Energy Data System (SEDS): annual state estimates of production, consumption, prices and expenditures.

Downloaded from the keyless complete-file CSV (Data_Status, MSN, StateCode, Year, Data). The "US" rows are
EIA's own national totals; they are stored as published and never recomputed from the states.
"""
from __future__ import annotations

import csv
import io
from datetime import date

from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file
from .regions import STATE_FIPS

URL = "https://www.eia.gov/state/seds/CDF/Complete_SEDS.csv"
FIRST_YEAR = 2005

# MSN -> (metric, label, unit stored, scale applied to the published value)
SERIES: dict[str, tuple[str, str, str, float]] = {
    "TETCB": ("state-energy-consumption", "Total energy consumption", "billion Btu", 1),
    "TERCB": ("state-energy-consumption", "Residential sector energy consumption", "billion Btu", 1),
    "TECCB": ("state-energy-consumption", "Commercial sector energy consumption", "billion Btu", 1),
    "TEICB": ("state-energy-consumption", "Industrial sector energy consumption", "billion Btu", 1),
    "TEACB": ("state-energy-consumption", "Transportation sector energy consumption", "billion Btu", 1),
    "NGTCB": ("state-energy-consumption", "Natural gas total consumption", "billion Btu", 1),
    "PATCB": ("state-energy-consumption", "All petroleum products total consumption", "billion Btu", 1),
    "CLTCB": ("state-energy-consumption", "Coal total consumption", "billion Btu", 1),
    "RETCB": ("state-energy-consumption", "Renewable energy total consumption", "billion Btu", 1),
    "ESTCB": ("state-energy-consumption", "Electricity sales to ultimate customers", "billion Btu", 1),
    "NUEGB": ("state-energy-consumption", "Nuclear energy consumed for electricity generation", "billion Btu", 1),
    "TEPRB": ("state-energy-production", "Total primary energy production", "billion Btu", 1),
    "REPRB": ("state-energy-production", "Renewable energy production", "billion Btu", 1),
    "CLPRB": ("state-energy-production", "Coal production", "billion Btu", 1),
    "PAPRB": ("state-energy-production", "Crude oil production (including lease condensate)", "billion Btu", 1),
    "NGMPB": ("state-energy-production", "Natural gas marketed production", "billion Btu", 1),
    "TETPB": ("state-energy-consumption-per-capita", "Total energy consumption per capita", "million Btu", 1),
    "TETGR": ("state-energy-intensity-gdp", "Total energy consumption per dollar of real GDP", "thousand Btu per chained 2017 USD", 1),
    "TETCV": ("state-energy-expenditures", "Total energy expenditures", "million USD", 1),
    "ESTCD": ("state-average-energy-price", "Electricity average price, all sectors", "USD per million Btu", 1),
    "TETXD": ("state-average-energy-price", "Total end-use energy average price", "USD per million Btu", 1),
}
ABBREV_TO_FIPS = {ab: fips for fips, (ab, _n, _r) in STATE_FIPS.items()}


def parse_seds(text: str, first_year: int = FIRST_YEAR) -> list[ObservationRecord]:
    """Parse the SEDS complete file (pure function; unit-tested)."""
    out: list[ObservationRecord] = []
    rows = list(csv.DictReader(io.StringIO(text)))
    # The most common Data_Status is the release label (e.g. "2024F"); only deviations are flagged per row.
    release = max(set(r.get("Data_Status", "") for r in rows[:5000]), key=[r.get("Data_Status", "") for r in rows[:5000]].count) if rows else ""
    for row in rows:
        msn = (row.get("MSN") or "").strip()
        if msn not in SERIES:
            continue
        try:
            year = int(row["Year"])
        except (KeyError, ValueError):
            continue
        if year < first_year:
            continue
        st = (row.get("StateCode") or "").strip()
        region = "US" if st == "US" else ABBREV_TO_FIPS.get(st)
        if region is None:
            continue  # "X3"/"X5" offshore and federal-offshore codes are not geographic regions the platform publishes
        metric, label, unit, scale = SERIES[msn]
        raw = (row.get("Data") or "").strip()
        try:
            value: float | None = float(raw) * scale
        except ValueError:
            value = None
        status = (row.get("Data_Status") or "").strip()
        out.append(ObservationRecord(
            metric=metric, entity_type="series", entity_key=f"seds:{msn}", entity_label=label, region_code=region,
            period=str(year), unit=unit, value=value, suppression_status="none" if value is not None else "not_available",
            quality_flag=None if status == release else (f"SEDS release {status}" if status else None)))
    return out


def _release_label(path) -> str | None:
    with path.open(encoding="utf-8-sig") as fh:
        fh.readline()
        first = fh.readline().split(",")
    return first[0].strip('"') if first else None


def fetch() -> Snapshot:
    raw = get_settings().raw_dir / "eia-seds"
    snap = Snapshot(dataset="eia-seds-states", adapter="eia_seds", version_label=date.today().isoformat(), retrieved_at=date.today(), source_urls=[URL])
    with http_client(600) as client:
        path = download(client, URL, raw / "Complete_SEDS.csv")
    snap.raw_checksums[path.name] = sha256_file(path)
    snap.records = parse_seds(path.read_text(encoding="utf-8-sig"))
    snap.notes.append(f"{len(SERIES)} SEDS series for the 50 states, the District of Columbia and the United States, {FIRST_YEAR} to the latest year published.")
    snap.notes.append("Release label of the file: " + (_release_label(path) or "unknown") + "; rows with a different status carry a quality flag.")
    snap.notes.append("Offshore and federal offshore production codes are excluded because they are not states.")
    return snap
