"""The 16 U.S. critical infrastructure sectors and the per-sector configuration object.

Adding a sector to the platform means: add a SectorConfig, add seed files under data/seeds/<sector>/,
and (optionally) sector-specific adapters. Models, API routers and UI shells are shared.
"""
from __future__ import annotations

from dataclasses import dataclass

# (slug, name, Sector Risk Management Agency) as listed by CISA.
SECTORS: list[tuple[str, str, str]] = [
    ("chemical", "Chemical", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("commercial-facilities", "Commercial Facilities", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("communications", "Communications", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("critical-manufacturing", "Critical Manufacturing", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("dams", "Dams", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("defense-industrial-base", "Defense Industrial Base", "Department of Defense"),
    ("emergency-services", "Emergency Services", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("energy", "Energy", "Department of Energy"),
    ("financial-services", "Financial Services", "Department of the Treasury"),
    ("food-and-agriculture", "Food and Agriculture", "Department of Agriculture and Department of Health and Human Services"),
    ("government-services-and-facilities", "Government Services and Facilities", "General Services Administration and Federal Protective Service (DHS)"),
    ("healthcare-and-public-health", "Healthcare and Public Health", "Department of Health and Human Services"),
    ("information-technology", "Information Technology", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("nuclear", "Nuclear Reactors, Materials, and Waste", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("transportation-systems", "Transportation Systems", "Department of Homeland Security and Department of Transportation"),
    ("water-and-wastewater", "Water and Wastewater Systems", "Environmental Protection Agency"),
]


@dataclass(frozen=True)
class SectorConfig:
    slug: str
    name: str
    number: int
    classification_roots: tuple[str, ...]   # roots in the statistical classification (NAICS)
    description: str
    source_slug: str = "cisa-sectors"        # authoritative public description of the sector
    footprint_note: str = ""                 # why the classification roots stand in for the sector


CHEMICAL = SectorConfig(
    slug="chemical",
    name="Chemical",
    number=1,
    classification_roots=("325",),
    description=(
        "The Chemical Sector manufactures, stores, uses and transports chemicals that other industries and "
        "everyday life depend on. NAICS 325 (Chemical Manufacturing) is its main statistical footprint, but the "
        "critical infrastructure sector is broader: it also includes distribution, storage, transport and end users "
        "that are classified elsewhere in official statistics."
    ),
    source_slug="cisa-chemical-sector",
    footprint_note="NAICS 325 is the main statistical footprint of the Chemical Sector; the sector also includes activities classified elsewhere.",
)

ENERGY = SectorConfig(
    slug="energy",
    name="Energy",
    number=8,
    classification_roots=("2211", "2212", "211", "2121", "324", "486"),
    description=(
        "The Energy Sector produces, refines, stores, transmits and delivers the electricity, oil and natural gas that every "
        "other critical infrastructure sector depends on. CISA and the Department of Energy describe it in three interrelated "
        "segments: electricity, petroleum and natural gas. Its statistical footprint spans several NAICS families - electric "
        "power (2211), natural gas distribution (2212), oil and gas extraction (211), coal mining (2121), petroleum refining "
        "(324) and pipelines (486) - but the sector is broader than any one classification: it includes generation of every "
        "type, transmission and distribution networks, storage, fuel supply chains and the control systems that coordinate them."
    ),
    source_slug="cisa-energy-sector",
    footprint_note=("Electric power, natural gas distribution, oil and gas extraction, coal mining, petroleum refining and pipeline "
                    "NAICS families are the statistical footprint of the Energy Sector; the sector also includes activities classified elsewhere."),
)

# Sector numbers follow the alphabetical CISA list (SECTORS above), so Energy is Sector 08 of 16 on every platform surface.
SECTOR_CONFIGS: dict[str, SectorConfig] = {CHEMICAL.slug: CHEMICAL, ENERGY.slug: ENERGY}
