"""EIA Monthly Energy Review (MER): national energy statistics from the keyless CSV table downloads.

The EIA Open Data API (v2) requires a key, but every MER table is also published as a CSV at
https://www.eia.gov/totalenergy/data/browser/csv.php?tbl=<table>. Each row is one series (MSN) for one
month (YYYYMM) or one calendar year (YYYY13). This adapter keeps annual totals for every year and monthly
values for the most recent years, stored exactly as published, keyed by the EIA series code (MSN).
"""
from __future__ import annotations

import csv
import io
from datetime import date

from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file

URL = "https://www.eia.gov/totalenergy/data/browser/csv.php?tbl={table}"

# metric slug -> (unit stored, tables, MSNs). Unit must equal the metric unit in sources.yaml.
# Series that can legitimately be negative (net imports, stock change, balancing items) are not extracted:
# the platform's validation rejects negative values for non-percent metrics.
METRICS: dict[str, tuple[str, list[str]]] = {
    "primary-energy-production": ("quadrillion Btu", ["CLPRBUS", "NGPRBUS", "PAPRBUS", "NLPRBUS", "FFPRBUS", "NUETBUS", "HVTCBUS", "GETCBUS", "SOTCBUS", "WYTCBUS", "BMPRBUS", "REPRBUS", "TEPRBUS"]),
    "primary-energy-consumption": ("quadrillion Btu", ["CLTCBUS", "NNTCBUS", "PMTCBUS", "FFTCBUS", "RETCBUS", "TETCBUS", "BMTCBUS"]),
    "energy-imports": ("quadrillion Btu", ["CLIMBUS", "NGIMBUS", "COIMBUS", "RQIMBUS", "PMIMBUS", "ELIMBUS", "TEIMBUS"]),
    "energy-exports": ("quadrillion Btu", ["CLEXBUS", "NGEXBUS", "COEXBUS", "RQEXBUS", "PMEXBUS", "ELEXBUS", "TEEXBUS"]),
    "sector-energy-consumption": ("trillion Btu", [
        # residential
        "CLRCBUS", "NNRCBUS", "PARCBUS", "GERCBUS", "SORCBUS", "BMRCBUS", "TXRCBUS", "ESRCBUS", "LORCBUS", "TERCBUS",
        # commercial
        "CLCCBUS", "NNCCBUS", "PMCCBUS", "HVCCBUS", "GECCBUS", "SOCCBUS", "WYCCBUS", "BMCCBUS", "TXCCBUS", "ESCCBUS", "LOCCBUS", "TECCBUS",
        # industrial
        "CLICBUS", "NNICBUS", "PMICBUS", "HVICBUS", "GEICBUS", "SOICBUS", "WYICBUS", "BMICBUS", "TXICBUS", "ESICBUS", "LOICBUS", "TEICBUS",
        # transportation
        "CLACBUS", "NGACBUS", "PMACBUS", "REACBUS", "TXACBUS", "ESACBUS", "LOACBUS", "TEACBUS",
        # electric power
        "CLEIBUS", "NNEIBUS", "PAEIBUS", "NUEGBUS", "HVEGBUS", "GEEGBUS", "SOEGBUS", "WYEGBUS", "BMEIBUS", "TXEIBUS",
    ]),
    "electricity-net-generation": ("million kWh", ["CLETPUS", "PAETPUS", "NGETPUS", "OJETPUS", "NUETPUS", "HVETPUS", "WDETPUS", "WSETPUS", "GEETPUS", "SOETPUS", "WYETPUS", "ELETPUS"]),
    "electricity-retail-sales": ("million kWh", ["ESRCPUS", "ESCCPUS", "ESICPUS", "ESACPUS", "ESTCPUS", "ELDUPUS", "ELTCPUS"]),
    "electricity-supply-balance": ("billion kWh", ["ELEGPUS", "ELC5PUS", "ELI5PUS", "ELIMPUS", "ELEXPUS", "ELUNPUS"]),
    "nuclear-operable-units": ("units", ["NUOUPUS"]),
    "nuclear-net-summer-capacity": ("million kW", ["NUGBPUS"]),
    "nuclear-share-of-generation": ("percent", ["NUETSUS"]),
    "nuclear-capacity-factor": ("percent", ["NUCASUS"]),
    "crude-oil-price": ("USD per barrel", ["CODPUUS", "COFMUUS", "COIMUUS", "RACPUUS"]),
    "retail-fuel-price": ("USD per gallon", ["MGUCUUS", "RUUCUUS", "DFONUUS"]),
    "electricity-retail-price": ("cents per kWh", ["ESRCUUS", "ESCMUUS", "ESICUUS", "ESTCUUS"]),
    "natural-gas-price": ("USD per thousand cubic feet", ["NGWPUUS", "NGCGUUS", "NGRCUUS", "NGCCUUS", "NGINUUS", "NGEIUUS"]),
    "renewable-energy": ("trillion Btu", ["WDPRBUS", "BFPRBUS", "HVTCBUS", "GETCBUS", "SOTCBUS", "WYTCBUS", "WDTCBUS", "WSTCBUS", "BFTCBUS", "BMTCBUS", "RETCBUS"]),
    "energy-co2-emissions": ("million metric tons CO2", ["CKTCEUS", "NNTCEUS", "PMTCEUS", "MMTCEUS", "DMTCEUS", "JFTCEUS", "TETCEUS"]),
    "petroleum-supply": ("thousand barrels per day", ["PAPRP48", "PAPRPAK", "PAPRPUS", "NLPRPUS", "RYPRPUS", "PAIMPUS", "PAEXPUS", "PATCPUS"]),
    "natural-gas-supply": ("billion cubic feet", ["NGGWPUS", "NGMPPUS", "NGPRPUS", "NGIMPUS", "NGEXPUS", "NGTCPUS"]),
    "coal-supply": ("thousand short tons", ["CLPRPUS", "CLIMPUS", "CLEXPUS", "CLTCPUS"]),
    "energy-consumption-per-capita": ("million Btu", ["TETPRUS"]),
    "energy-intensity-gdp": ("thousand Btu per chained 2017 USD", ["TETGRUS"]),
    "energy-expenditures": ("million USD", ["TETCVUS"]),
    "energy-expenditures-share-gdp": ("percent", ["TEGDSUS"]),
}

# Which MER table each MSN is read from (a series can appear in several tables; the first listed wins).
TABLES = ["T01.01", "T01.02", "T01.03", "T01.04A", "T01.04B", "T01.07", "T02.02", "T02.03", "T02.04", "T02.05", "T02.06",
          "T03.01", "T04.01", "T06.01", "T07.01", "T07.02A", "T07.06", "T08.01", "T09.01", "T09.04", "T09.08", "T09.10",
          "T10.01", "T11.01"]

# Tables whose monthly values are kept (the rest are annual only, to keep the snapshot small).
MONTHLY_METRICS = {"electricity-net-generation", "crude-oil-price", "retail-fuel-price", "electricity-retail-price", "natural-gas-price",
                   "nuclear-capacity-factor", "primary-energy-production"}
MONTHLY_FROM_YEAR = date.today().year - 6
NOT_NUMERIC = {"Not Available": "not available from source", "Not Meaningful": "not meaningful", "(s)": "less than half the unit shown",
               "Withheld": "withheld by source", "NA": "not available from source"}

MSN_TO_METRIC = {msn: metric for metric, (_, msns) in METRICS.items() for msn in msns}


def parse_mer(text: str, table: str, seen: set[tuple[str, str]] | None = None) -> list[ObservationRecord]:
    """Parse one MER CSV table into observation records (pure function; unit-tested)."""
    seen = seen if seen is not None else set()
    out: list[ObservationRecord] = []
    for row in csv.DictReader(io.StringIO(text)):
        msn = (row.get("MSN") or "").strip()
        metric = MSN_TO_METRIC.get(msn)
        ym = (row.get("YYYYMM") or "").strip()
        if metric is None or len(ym) != 6 or not ym.isdigit():
            continue
        year, mm = ym[:4], ym[4:]
        annual = mm == "13"
        if not annual and (metric not in MONTHLY_METRICS or int(year) < MONTHLY_FROM_YEAR):
            continue
        period = year if annual else f"{year}-{mm}"
        if (msn, period) in seen:
            continue
        seen.add((msn, period))
        raw = (row.get("Value") or "").strip()
        value: float | None
        flag: str | None = None
        try:
            value = float(raw)
        except ValueError:
            value, flag = None, NOT_NUMERIC.get(raw, f"source value '{raw[:30]}'")
        if raw == "(s)":
            value, flag = None, NOT_NUMERIC["(s)"]
        unit = METRICS[metric][0]
        out.append(ObservationRecord(
            metric=metric, entity_type="series", entity_key=f"msn:{msn}", entity_label=(row.get("Description") or msn).strip(),
            region_code="US", period=period, period_type="year" if annual else "month", unit=unit, value=value,
            suppression_status="none" if value is not None else "not_available", quality_flag=flag,
            coverage=f"MER table {table}"))
    return out


def fetch(tables: list[str] | None = None) -> Snapshot:
    raw = get_settings().raw_dir / "eia-mer"
    snap = Snapshot(dataset="eia-mer-national", adapter="eia_mer", version_label=date.today().isoformat(), retrieved_at=date.today())
    seen: set[tuple[str, str]] = set()
    with http_client() as client:
        for t in tables or TABLES:
            url = URL.format(table=t)
            path = download(client, url, raw / f"{t}.csv")
            snap.source_urls.append(url)
            snap.raw_checksums[path.name] = sha256_file(path)
            snap.records.extend(parse_mer(path.read_text(encoding="utf-8-sig"), t, seen))
    snap.notes.append(f"Annual (YYYY13) values for all years and monthly values from {MONTHLY_FROM_YEAR} for prices, generation, nuclear capacity factor and production.")
    snap.notes.append("Values are stored as published; recent months and the latest year are preliminary in the MER and are revised in later releases.")
    snap.notes.append("Series that can be negative (net imports, stock change, balancing items) are not extracted.")
    return snap
