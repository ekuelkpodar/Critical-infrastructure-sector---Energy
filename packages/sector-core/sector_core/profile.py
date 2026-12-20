"""Per-sector presentation profile: dashboard KPIs, primary statistical entity, guided graph paths and gaps.

Sector identity (slug, name, number) lives in `sectors.py`; what a sector's dashboard shows lives in
`data/seeds/sector.yaml`, so a new sector changes data files, not API code. Every KPI in the profile points at a
metric/entity/dataset that must come from an ingested dataset - the profile itself never contains a number.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Any

import yaml

from .settings import get_settings

DEFAULTS: dict[str, Any] = {
    "kpi_groups": [], "kpis": [], "not_available": [], "guided_paths": [], "sector_sources": ["cisa-sectors"],
    "primary_entity": None, "establishments_dataset": None, "industries_note": "", "atlas_default_entity": None,
    "atlas_planned_layers": [], "region_headline": [], "region_composition": None, "assistant_examples": [],
}


@lru_cache
def get_profile() -> dict[str, Any]:
    path = get_settings().seeds_dir / "sector.yaml"
    data = yaml.safe_load(path.read_text()) if path.exists() else {}
    return DEFAULTS | (data or {})
