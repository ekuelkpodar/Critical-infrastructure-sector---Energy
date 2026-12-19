"""EIA-860M Preliminary Monthly Electric Generator Inventory, aggregated to state x technology.

The inventory is published generator by generator (with plant names and coordinates). The Atlas policy is
that state is the finest geography it stores, so this adapter reads the workbook in memory, sums capacity
by state and technology group, applies the platform's minimum cell size (cells backed by fewer than
`min_cell_size` distinct plants are suppressed) and discards every plant-level field before anything is
written. No plant identifier, name, county, balancing authority or coordinate leaves this module.
"""
from __future__ import annotations

import calendar
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any

from sector_core.disclosure import cell_is_disclosable
from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file
from .regions import ABBREV_TO_FIPS

PAGE = "https://www.eia.gov/electricity/data/eia860m/"
URLS = ("https://www.eia.gov/electricity/data/eia860m/xls/{month}_generator{year}.xlsx",
        "https://www.eia.gov/electricity/data/eia860m/archive/xls/{month}_generator{year}.xlsx")

# EIA "Technology" values -> Atlas technology group (key, label)
TECH_GROUPS: dict[str, tuple[str, str]] = {
    "Conventional Steam Coal": ("coal", "Coal"), "Coal Integrated Gasification Combined Cycle": ("coal", "Coal"),
    "Natural Gas Fired Combined Cycle": ("natural-gas", "Natural gas"), "Natural Gas Fired Combustion Turbine": ("natural-gas", "Natural gas"),
    "Natural Gas Steam Turbine": ("natural-gas", "Natural gas"), "Natural Gas Internal Combustion Engine": ("natural-gas", "Natural gas"),
    "Natural Gas with Compressed Air Storage": ("natural-gas", "Natural gas"), "Other Natural Gas": ("natural-gas", "Natural gas"),
    "Petroleum Liquids": ("petroleum", "Petroleum"), "Petroleum Coke": ("petroleum", "Petroleum"),
    "Nuclear": ("nuclear", "Nuclear"),
    "Conventional Hydroelectric": ("hydro", "Conventional hydroelectric"),
    "Hydroelectric Pumped Storage": ("pumped-storage", "Pumped-storage hydroelectric"),
    "Onshore Wind Turbine": ("wind", "Wind"), "Offshore Wind Turbine": ("wind", "Wind"),
    "Solar Photovoltaic": ("solar", "Solar"), "Solar Thermal with Energy Storage": ("solar", "Solar"), "Solar Thermal without Energy Storage": ("solar", "Solar"),
    "Batteries": ("battery-storage", "Battery storage"), "Flywheels": ("other-storage", "Other storage"),
    "Geothermal": ("geothermal", "Geothermal"),
    "Wood/Wood Waste Biomass": ("biomass", "Biomass and waste"), "Landfill Gas": ("biomass", "Biomass and waste"),
    "Municipal Solid Waste": ("biomass", "Biomass and waste"), "Other Waste Biomass": ("biomass", "Biomass and waste"),
    "Other Gases": ("other", "Other"), "All Other": ("other", "Other"),
}
GROUP_LABELS = {k: v for k, v in TECH_GROUPS.values()} | {"all": "All technologies"}


def _num(v: Any) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def aggregate(rows: list[dict[str, Any]], *, as_of: str, sheet: str) -> list[ObservationRecord]:
    """Aggregate generator rows to state x technology cells with disclosure control (pure; unit-tested).

    `rows` need only these keys: state, plant_id, technology, summer_mw, energy_mwh, year (planned online year).
    """
    min_cell = get_settings().min_cell_size
    cap: dict[tuple[str, str], float] = defaultdict(float)
    mwh: dict[tuple[str, str], float] = defaultdict(float)
    plants: dict[tuple[str, str], set] = defaultdict(set)
    for r in rows:
        fips = ABBREV_TO_FIPS.get(str(r.get("state") or "").strip())
        group = TECH_GROUPS.get(str(r.get("technology") or "").strip(), ("other", "Other"))[0]
        mw = _num(r.get("summer_mw"))
        if fips is None or mw is None:
            continue
        for region in (fips, "US"):
            for g in (group, "all"):
                cap[(region, g)] += mw
                plants[(region, g)].add((r.get("state"), r.get("plant_id")))
                if g == "battery-storage":
                    mwh[(region, g)] += _num(r.get("energy_mwh")) or 0.0
    planned = sheet == "Planned"
    metric = "planned-generating-capacity" if planned else "operating-generating-capacity"
    cov = f"EIA-860M generator inventory as of {as_of}, {'planned' if planned else 'operating'} generators, net summer capacity"
    out: list[ObservationRecord] = []
    regions = sorted({k[0] for k in cap} | set(ABBREV_TO_FIPS.values()) | {"US"})
    for region in regions:
        for g in GROUP_LABELS:
            n = len(plants.get((region, g), ()))
            common = dict(entity_type="series", entity_key=f"tech:{g}", entity_label=GROUP_LABELS[g], region_code=region,
                          period=as_of, period_type="month", coverage=cov)
            if n == 0:
                if region != "US" and g == "all":
                    out.append(ObservationRecord(metric=metric, unit="MW", value=None, suppression_status="not_available", note="No generators reported.", **common))
                continue
            ok = cell_is_disclosable(n)
            out.append(ObservationRecord(
                metric=metric, unit="MW", value=round(cap[(region, g)], 1) if ok else None,
                suppression_status="none" if ok else "suppressed_by_platform",
                note=None if ok else f"Fewer than {min_cell} plants in this cell; withheld by the platform's disclosure rule.", **common))
            out.append(ObservationRecord(
                metric="planned-generating-plants" if planned else "operating-generating-plants", unit="plants",
                value=float(n) if ok else None, suppression_status="none" if ok else "suppressed_by_platform", **common))
            if g == "battery-storage" and not planned:
                out.append(ObservationRecord(
                    metric="battery-energy-capacity", unit="MWh", value=round(mwh[(region, g)], 1) if ok else None,
                    suppression_status="none" if ok else "suppressed_by_platform", **common))
    return out


def workbook_as_of(path: Path) -> str | None:
    """Read 'as of <Month> <Year>' from the Operating sheet title (the file name is the release month)."""
    import openpyxl

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        title = str(next(wb["Operating"].iter_rows(values_only=True))[0] or "")
    finally:
        wb.close()
    words = title.replace(",", " ").split()
    for i, w in enumerate(words[:-1]):
        if w.capitalize() in calendar.month_name[1:] and words[i + 1].isdigit():
            return f"{words[i + 1]}-{list(calendar.month_name).index(w.capitalize()):02d}"
    return None


def read_workbook(path: Path, sheet: str) -> list[dict[str, Any]]:
    import openpyxl

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet]
    header: list[str] | None = None
    rows: list[dict[str, Any]] = []
    for raw in ws.iter_rows(values_only=True):
        if header is None:
            if raw and "Plant State" in raw:
                header = [str(c or "").strip() for c in raw]
            continue
        rec = dict(zip(header, raw))
        if not rec.get("Plant State"):
            continue
        # Keep only the fields needed for aggregation; everything else is dropped here.
        rows.append({"state": rec.get("Plant State"), "plant_id": rec.get("Plant ID"), "technology": rec.get("Technology"),
                     "summer_mw": rec.get("Net Summer Capacity (MW)"), "energy_mwh": rec.get("Nameplate Energy Capacity (MWh)"),
                     "year": rec.get("Planned Operation Year")})
    wb.close()
    return rows


def fetch(month: int | None = None, year: int | None = None) -> Snapshot:
    today = date.today()
    raw = get_settings().raw_dir / "eia-860m"
    snap = Snapshot(dataset="eia-860m-capacity", adapter="eia_860m", version_label=today.isoformat(), retrieved_at=today)
    candidates = [(month, year)] if month and year else [((today.month - k - 1) % 12 + 1, today.year - (1 if today.month - k <= 0 else 0)) for k in range(0, 5)]
    with http_client(600) as client:
        path = None
        for mo, yr in candidates:
            name = calendar.month_name[mo].lower()
            for tpl in URLS:
                url = tpl.format(month=name, year=yr)
                try:
                    path = download(client, url, raw / f"{name}_generator{yr}.xlsx")
                    if path.read_bytes()[:2] != b"PK":  # EIA serves an HTML page for files that do not exist
                        path.unlink()
                        raise ValueError("not a workbook")
                    as_of = f"{yr}-{mo:02d}"
                    snap.source_urls.append(url)
                    break
                except Exception:  # noqa: BLE001 - try the archive location / previous month
                    path = None
            if path:
                break
    if path is None:
        raise RuntimeError(f"No EIA-860M workbook found; see {PAGE}")
    snap.raw_checksums[path.name] = sha256_file(path)
    as_of = workbook_as_of(path) or as_of
    for sheet in ("Operating", "Planned"):
        snap.records.extend(aggregate(read_workbook(path, sheet), as_of=as_of, sheet=sheet))
    snap.notes.append(f"Aggregated in memory from the EIA-860M workbook for {as_of}; plant-level fields are discarded before storage.")
    snap.notes.append(f"Cells backed by fewer than {get_settings().min_cell_size} distinct plants are suppressed by the platform.")
    snap.notes.append("EIA-860M is preliminary and is superseded by the annual EIA-860.")
    return snap
