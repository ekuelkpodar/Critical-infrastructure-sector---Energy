"""BLS Public Data API v1 (keyless): producer price indexes and employment for energy industries."""
from __future__ import annotations

from datetime import date

from .core import ObservationRecord, Snapshot, http_client, request_with_retry

API = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
# series id -> (metric, entity_key, label, unit, scale)
SERIES = {
    "PCU221110221110": ("producer-price-index", "naics:22111", "Electric power generation", "index", 1),
    "PCU221122221122": ("producer-price-index", "naics:221122", "Electric power distribution", "index", 1),
    "PCU221210221210": ("producer-price-index", "naics:2212", "Natural gas distribution", "index", 1),
    "PCU211---211---": ("producer-price-index", "naics:211", "Oil and gas extraction", "index", 1),
    "PCU211120211120": ("producer-price-index", "naics:211120", "Crude petroleum extraction", "index", 1),
    "PCU211130211130": ("producer-price-index", "naics:211130", "Natural gas extraction", "index", 1),
    "PCU2121--2121--": ("producer-price-index", "naics:2121", "Coal mining", "index", 1),
    "PCU324110324110": ("producer-price-index", "naics:32411", "Petroleum refineries", "index", 1),
    "PCU486210486210": ("producer-price-index", "naics:4862", "Pipeline transportation of natural gas", "index", 1),
    "CES4422110001": ("employment", "naics:2211", "Power generation and supply", "employees", 1000),
    "CES4422120001": ("employment", "naics:2212", "Natural gas distribution", "employees", 1000),
    "CES1021100001": ("employment", "naics:211", "Oil and gas extraction", "employees", 1000),
    "CES1021210001": ("employment", "naics:2121", "Coal mining", "employees", 1000),
    "CES3232400001": ("employment", "naics:324", "Petroleum and coal products", "employees", 1000),
    "CES4348600001": ("employment", "naics:486", "Pipeline transportation", "employees", 1000),
}


def parse_bls(payload: dict) -> tuple[list[ObservationRecord], list[str]]:
    records: list[ObservationRecord] = []
    notes: list[str] = [str(x) for x in payload.get("message", [])]
    for series in payload.get("Results", {}).get("series", []):
        sid = series["seriesID"]
        if sid not in SERIES:
            continue
        metric, key, label, unit, scale = SERIES[sid]
        if not series.get("data"):
            notes.append(f"{sid}: no data returned")
        for d in series.get("data", []):
            if not d["period"].startswith("M") or d["period"] == "M13":
                continue
            raw = d["value"].strip()
            codes = [f.get("code") for f in d.get("footnotes", []) if f and f.get("code")]
            texts = [f.get("text", "") for f in d.get("footnotes", []) if f and f.get("text")]
            missing = raw in ("", "-")
            is_ces = sid.startswith("CES")
            records.append(ObservationRecord(
                metric=metric, entity_type="industry", entity_key=key, entity_label=label, region_code="US",
                period=f"{d['year']}-{d['period'][1:]}", period_type="month", unit=unit,
                value=None if missing else float(raw) * scale,
                suppression_status="not_available" if missing else "none",
                quality_flag=("; ".join(texts)[:60] or None) if codes else None,
                coverage=f"BLS series {sid}" + (", seasonally adjusted, all employees" if is_ces else ", not seasonally adjusted"),
                verification_status="verified"))
    return records, notes


def fetch(start_year: int | None = None, end_year: int | None = None) -> Snapshot:
    end_year = end_year or date.today().year
    start_year = start_year or end_year - 9  # API v1 returns at most ten years per request
    snap = Snapshot(dataset="bls-energy-series", adapter="bls", version_label=date.today().isoformat(), retrieved_at=date.today(),
                    source_urls=[API + sid for sid in SERIES])
    with http_client(60) as client:
        r = request_with_retry(client, "POST", API, json={"seriesid": list(SERIES), "startyear": str(start_year), "endyear": str(end_year)})
        payload = r.json()
    if payload.get("status") != "REQUEST_SUCCEEDED":
        raise RuntimeError(f"BLS API did not succeed: {payload.get('status')} {payload.get('message')}")
    snap.records, snap.notes = parse_bls(payload)
    snap.notes.append("Employment (CES) converted from thousands to persons. Index series are stored as published.")
    return snap
