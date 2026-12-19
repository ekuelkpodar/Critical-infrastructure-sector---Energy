"""NRC Power Reactor Status Reports (last 365 days), aggregated to national daily fleet indicators.

The NRC file lists each operating power reactor's reported power level (percent of licensed thermal power)
for each day. The Atlas stores only national daily aggregates: the number of units reported, the mean
reported power level, and the number of units reported at 0 percent. Unit names are discarded in memory.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime

from sector_core.disclosure import cell_is_disclosable
from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file

URL = "https://www.nrc.gov/documents-reports/document-collections/events-reports-associated-with/power-reactor-status-reports/PowerReactorStatusForLast365Days.txt"


def parse_nrc(text: str) -> list[ObservationRecord]:
    """Pipe-delimited `ReportDt|Unit|Power` -> national daily aggregates (pure; unit-tested)."""
    levels: dict[str, list[float]] = defaultdict(list)
    for line in text.splitlines()[1:]:
        parts = line.split("|")
        if len(parts) != 3:
            continue
        try:
            day = datetime.strptime(parts[0].strip().split(" ")[0], "%m/%d/%Y").date().isoformat()
            levels[day].append(float(parts[2]))
        except ValueError:
            continue
    out: list[ObservationRecord] = []
    cov = "NRC Power Reactor Status Report; reported power as percent of licensed thermal power, national aggregate of all units listed"
    for day in sorted(levels):
        vals = levels[day]
        if not cell_is_disclosable(len(vals)):
            continue
        common = dict(entity_type="series", region_code="US", period=day, period_type="day", coverage=cov)
        out.append(ObservationRecord(metric="reactor-units-reported", entity_key="nrc:units-reported", entity_label="Power reactor units in the daily report", unit="units", value=float(len(vals)), **common))
        out.append(ObservationRecord(metric="reactor-mean-power-level", entity_key="nrc:mean-power", entity_label="Mean reported power level, all units", unit="percent", value=round(sum(vals) / len(vals), 2), **common))
        out.append(ObservationRecord(metric="reactor-units-at-zero", entity_key="nrc:units-at-zero", entity_label="Units reported at 0 percent power (outage or shutdown)", unit="units", value=float(sum(1 for v in vals if v == 0)), **common))
    return out


def fetch() -> Snapshot:
    today = date.today()
    snap = Snapshot(dataset="nrc-reactor-status", adapter="nrc", version_label=today.isoformat(), retrieved_at=today, source_urls=[URL])
    with http_client() as client:
        path = download(client, URL, get_settings().raw_dir / "nrc" / f"reactor-status-{today.isoformat()}.txt")
    snap.raw_checksums[path.name] = sha256_file(path)
    snap.records = parse_nrc(path.read_text(encoding="utf-8", errors="replace"))
    snap.notes.append("Unit-level rows are aggregated to national daily values in memory; unit names are not stored.")
    snap.notes.append("A unit at 0 percent may be in a planned refuelling outage, a forced outage or shut down for other reasons; the report does not say which.")
    return snap
