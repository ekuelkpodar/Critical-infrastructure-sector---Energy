# Data sources

_Generated from the source registry by `scripts/generate_data_docs.py`; edit `data/seeds/sources.yaml`, not this file._

Every statistic and every content record in the Atlas cites one or more of the sources below. A source being listed does **not** mean all of its data is loaded: the **Datasets** table shows exactly what is in the database, and the status column is the truth about coverage.

## Datasets

| Dataset | Source | Status | Version (retrieved) | Rows | Update frequency | Coverage | Limitations |
|---|---|---|---|---|---|---|---|
| **BLS price and employment series for energy industries** (`bls-energy-series`) | Producer Price Index | Loaded | 2026-12-19 | 1,527 | Monthly | United States; most recent ten years, monthly | Index values are relative to each series' base period and are not comparable in level across series. Recent months are preliminary and subject to revision. CES employment is a sample-based estimate. |
| **County Business Patterns - energy industries by state** (`census-cbp-energy`) | County Business Patterns | Loaded | 2026-12-19 | 11,700 | Annual | United States and states; reference years 2017, 2022 and 2023 | CBP covers establishments with paid employees and excludes most government activity, so publicly owned utilities are under-represented. Since 2017 CBP withholds cells with fewer than three establishments and infuses noise into employment and payroll; noise flags are preserved. Missing state/industry rows are stored as suppressed, never as zero. |
| **EIA-860M generating capacity by state and technology** (`eia-860m-capacity`) | Preliminary Monthly Electric Generator Inventory (EIA-860M) | Loaded | 2026-12-19 | 1,573 | Monthly | 50 states, DC and the United States; one reference month per version | EIA-860M is preliminary and is superseded by the annual EIA-860. Planned capacity reflects developers' reported plans and frequently changes or is cancelled. Capacity is not generation. |
| **Monthly Energy Review - national energy statistics** (`eia-mer-national`) | Monthly Energy Review | Loaded | 2026-12-19 | 15,692 | Monthly | United States; annual 1949 (or first year of each series) to the latest complete year; monthly for recent years | The latest year and recent months are preliminary and revised in later releases. Btu totals use EIA's fossil-fuel-equivalence approach for non-combustible renewables and nuclear heat rates; see MER Appendix E. Series that can be negative (net imports, stock change, balancing items) are not stored. |
| **NRC power reactor status - national daily fleet indicators** (`nrc-reactor-status`) | Power Reactor Status Reports | Loaded | 2026-12-19 | 1,092 | Daily (the Atlas loads reviewed snapshots) | United States; daily, the 365 days before retrieval | Reported power is percent of licensed thermal power at the time of the report, not electrical output. A unit at zero may be refuelling, in a forced outage or shut down; the report does not say which. |
| **OpenAlex research works on energy infrastructure** (`openalex-energy-sector-works`) | OpenAlex | Loaded | 2026-12-19 | 123 | On demand | Global literature, 2005 onward | Automated selection; citation counts favour older work and inclusion is not an endorsement. |
| **State Energy Data System - state energy profiles** (`eia-seds-states`) | State Energy Data System (SEDS) | Loaded | 2026-12-19 | 21,840 | Annual | 50 states, DC and the United States; annual from 2005 to the latest SEDS year | SEDS is an annual, model-based compilation released with a lag of roughly 18 months; consumption is allocated to the state where it occurs. State totals do not include offshore federal production. Production and consumption series use different methods and should not be compared to infer interstate flows. |

## How to refresh a dataset

```bash
uv run atlas ingest <eia-mer|eia-seds|eia-860m|nrc|cbp|bls|openalex>   # download, validate, store as a new version (status: validated)
uv run atlas review list                                           # see the review queue
uv run atlas review approve <id>                                   # publish (administrator action; also available at /admin)
```

No adapter needs an API key: the EIA adapters use EIA's keyless bulk files. Snapshots are written to `data/seeds/snapshots/<dataset>/<date>.json` so a clone can be seeded without network access. Raw downloads go to `data/raw/` (git-ignored). Plant-level source files (EIA-860M generator inventory) are aggregated in memory to state and national totals by technology; cells with fewer than three plants are suppressed and plant rows, names and coordinates are never stored.

## Source registry

| Source | Publisher | Licence or terms | Access | Used for |
|---|---|---|---|---|
| [American Clean Power Association](https://cleanpower.org/) | ACP | Facts summarised; no content reproduced | manual | — |
| [American Gas Association](https://www.aga.org/) | AGA | Facts summarised; no content reproduced | manual | — |
| [American National Standards Institute](https://www.ansi.org/) | ANSI | Facts summarised; no content reproduced | manual | — |
| [American Petroleum Institute](https://www.api.org/) | API | Facts summarised; no content reproduced | manual | — |
| [American Public Power Association](https://www.publicpower.org/) | APPA | Facts summarised; no content reproduced | manual | — |
| [API Standard 1164, Pipeline Control Systems Cybersecurity](https://www.api.org/products-and-services/standards) | American Petroleum Institute | Copyrighted standard (summarised only) | manual | — |
| Applied Insight editorial content | Applied Insight | Educational content written for this platform | manual | Explanatory text written for the Atlas. Not a statistical source. |
| Applied Insight synthetic data | Applied Insight | Fictional data | generated | Fictional networks and parameters used only by the Simulation Laboratory. |
| [Argonne National Laboratory](https://www.anl.gov/) | Argonne National Laboratory | Facts summarised; no content reproduced | manual | — |
| [Lawrence Berkeley National Laboratory](https://www.lbl.gov/) | Berkeley Lab | Facts summarised; no content reproduced | manual | — |
| [Cybersecurity and Infrastructure Security Agency](https://www.cisa.gov/) | CISA | Public domain (U.S. Government work) | manual | — |
| [U.S. Chemical Safety and Hazard Investigation Board](https://www.csb.gov/) | CSB | Public domain (U.S. Government work) | manual | — |
| [California Independent System Operator](https://www.caiso.com/) | California ISO | Facts summarised; no content reproduced | manual | — |
| [APT Cyber Tools Targeting ICS/SCADA Devices (AA22-103A)](https://www.cisa.gov/news-events/cybersecurity-advisories/aa22-103a) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Alert TA17-163A: CrashOverride Malware](https://www.cisa.gov/news-events/alerts/2017/06/12/crashoverride-malware) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Critical Infrastructure Sectors](https://www.cisa.gov/topics/critical-infrastructure-security-and-resilience/critical-infrastructure-sectors) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Cross-Sector Cybersecurity Performance Goals](https://www.cisa.gov/cross-sector-cybersecurity-performance-goals) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Cyber Incident Reporting for Critical Infrastructure Act of 2022 (CIRCIA)](https://www.cisa.gov/topics/cyber-threats-and-advisories/information-sharing/cyber-incident-reporting-critical-infrastructure-act-2022-circia) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Cyber-Attack Against Ukrainian Critical Infrastructure (ICS Alert IR-ALERT-H-16-056-01)](https://www.cisa.gov/news-events/ics-alerts/ir-alert-h-16-056-01) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Energy Sector](https://www.cisa.gov/topics/critical-infrastructure-security-and-resilience/critical-infrastructure-sectors/energy-sector) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Industrial Control Systems resources](https://www.cisa.gov/topics/industrial-control-systems) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Insider Threat Mitigation](https://www.cisa.gov/topics/physical-security/insider-threat-mitigation) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [PRC State-Sponsored Actors Compromise and Maintain Persistent Access to U.S. Critical Infrastructure (AA24-038A)](https://www.cisa.gov/news-events/cybersecurity-advisories/aa24-038a) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Physical Security](https://www.cisa.gov/topics/physical-security) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [StopRansomware Guide](https://www.cisa.gov/stopransomware) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [The Attack on Colonial Pipeline: What We've Learned and What We've Done Over the Past Two Years](https://www.cisa.gov/news-events/news/attack-colonial-pipeline-what-weve-learned-what-weve-done-over-past-two-years) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Edison Electric Institute](https://www.eei.org/) | EEI | Facts summarised; no content reproduced | manual | — |
| [U.S. Energy Information Administration](https://www.eia.gov/) | EIA | Public domain (U.S. Government work) | manual | — |
| [U.S. Environmental Protection Agency](https://www.epa.gov/) | EPA | Public domain (U.S. Government work) | manual | — |
| [Electric Power Research Institute](https://www.epri.com/) | EPRI | Facts summarised; no content reproduced | manual | — |
| [Electric Reliability Council of Texas](https://www.ercot.com/) | ERCOT | Facts summarised; no content reproduced | manual | — |
| [Edison Electric Institute](https://www.eei.org/) | Edison Electric Institute | Publicly available (summarised only) | manual | — |
| [Federal Emergency Management Agency](https://www.fema.gov/) | FEMA | Public domain (U.S. Government work) | manual | — |
| [Arizona-Southern California Outages on September 8, 2011 (FERC and NERC staff report)](https://www.ferc.gov/sites/default/files/2020-05/04-27-2012-ferc-nerc-report.pdf) | FERC and NERC | U.S. Government work (public domain) | manual | — |
| [February 2021 Cold Weather Outages in Texas and the South Central United States (FERC-NERC-Regional Entity Staff Report)](https://www.ferc.gov/media/february-2021-cold-weather-outages-texas-and-south-central-united-states-ferc-nerc-and) | FERC and NERC | U.S. Government work (public domain) | manual | — |
| [Internet Crime Complaint Center (IC3)](https://www.ic3.gov/) | Federal Bureau of Investigation | U.S. Government work (public domain) | manual | — |
| [Emergency Support Function #12 - Energy Annex](https://www.fema.gov/sites/default/files/2020-07/fema_ESF_12_Energy.pdf) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | — |
| [National Incident Management System](https://www.fema.gov/emergency-managers/nims) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | — |
| [National Preparedness](https://www.fema.gov/emergency-managers/national-preparedness) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | — |
| [National Risk Index](https://hazards.fema.gov/nri/) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | — |
| [Ready Business](https://www.ready.gov/business) | Federal Emergency Management Agency (Ready.gov) | U.S. Government work (public domain) | manual | — |
| [Electric Power Markets (RTOs and ISOs)](https://www.ferc.gov/electric-power-markets) | Federal Energy Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Federal Energy Regulatory Commission](https://www.ferc.gov/) | Federal Energy Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Grid physical security after the Moore County incident (DOE and FERC public statements)](https://www.ferc.gov/news-events/news/ferc-directs-nerc-evaluate-physical-security-standard) | Federal Energy Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Order No. 1920: Building for the Future Through Electric Regional Transmission Planning and Cost Allocation](https://www.ferc.gov/explainer-transmission-planning-and-cost-allocation-final-rule) | Federal Energy Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Order No. 2023: Improvements to Generator Interconnection Procedures and Agreements](https://www.ferc.gov/explainer-interconnection-final-rule) | Federal Energy Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Physical security of the bulk power system (FERC Order No. 802 and CIP-014)](https://www.ferc.gov/industries-data/electric/industry-activities/physical-security) | Federal Energy Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [IEC 61850 (communication networks and systems for power utility automation)](https://webstore.iec.ch/en/publication/6028) | IEC | Copyrighted standard (summarised only) | manual | — |
| [IEC 62351 (power systems management and associated information exchange - data and communications security)](https://webstore.iec.ch/en/publication/6912) | IEC | Copyrighted standard (summarised only) | manual | — |
| [International Electrotechnical Commission](https://www.iec.ch/) | IEC | Facts summarised; no content reproduced | manual | — |
| [IEEE](https://www.ieee.org/) | IEEE | Facts summarised; no content reproduced | manual | — |
| [IEEE 1547-2018, Interconnection and Interoperability of Distributed Energy Resources](https://standards.ieee.org/ieee/1547/5915/) | IEEE | Copyrighted standard (summarised only) | manual | — |
| [Interstate Natural Gas Association of America](https://www.ingaa.org/) | INGAA | Facts summarised; no content reproduced | manual | — |
| [International Society of Automation](https://www.isa.org/) | ISA | Facts summarised; no content reproduced | manual | — |
| [ISO 22301](https://www.iso.org/standard/75106.html) | ISO | Copyrighted standard (summarised only) | manual | — |
| [International Organization for Standardization](https://www.iso.org/) | ISO | Facts summarised; no content reproduced | manual | — |
| [ISO New England](https://www.iso-ne.com/) | ISO New England | Facts summarised; no content reproduced | manual | — |
| [Idaho National Laboratory](https://inl.gov/) | Idaho National Laboratory | Facts summarised; no content reproduced | manual | — |
| [International Atomic Energy Agency](https://www.iaea.org/) | International Atomic Energy Agency | See publisher terms | manual | — |
| [International Energy Agency data and statistics](https://www.iea.org/data-and-statistics) | International Energy Agency | IEA terms (most data require a licence) | manual | — |
| [ISO/IEC 27001 Information security management systems](https://www.iso.org/standard/27001) | International Organization for Standardization | Proprietary standard (summary only) | manual | — |
| [ISA/IEC 62443 series](https://www.isa.org/standards-and-publications/isa-standards/isa-iec-62443-series-of-standards) | International Society of Automation / IEC | Copyrighted standard (summarised only) | manual | — |
| [Lawrence Livermore National Laboratory](https://www.llnl.gov/) | LLNL | Facts summarised; no content reproduced | manual | — |
| [Queued Up: interconnection queue analysis](https://emp.lbl.gov/queues) | Lawrence Berkeley National Laboratory | See publisher terms | manual | — |
| [Energy flow charts](https://flowcharts.llnl.gov/) | Lawrence Livermore National Laboratory | See publisher terms | manual | Methodological reference for the Atlas energy-flow diagram, which is computed independently from EIA MER tables. |
| [Midcontinent Independent System Operator](https://www.misoenergy.org/) | MISO | Facts summarised; no content reproduced | manual | — |
| [Midwest Reliability Organization](https://www.mro.net/) | MRO | Facts summarised; no content reproduced | manual | — |
| [us-atlas (U.S. Census Bureau cartographic boundary files, pre-built TopoJSON)](https://github.com/topojson/us-atlas) | Mike Bostock / U.S. Census Bureau | ISC (data public domain) | bulk_download | — |
| [National Association of Regulatory Utility Commissioners](https://www.naruc.org/) | NARUC | Facts summarised; no content reproduced | manual | — |
| [Nuclear Energy Institute](https://www.nei.org/) | NEI | Facts summarised; no content reproduced | manual | — |
| [National Institute of Standards and Technology](https://www.nist.gov/) | NIST | Public domain (U.S. Government work) | manual | — |
| [Northeast Power Coordinating Council](https://www.npcc.org/) | NPCC | Facts summarised; no content reproduced | manual | — |
| [National Rural Electric Cooperative Association](https://www.electric.coop/) | NRECA | Facts summarised; no content reproduced | manual | — |
| [New York Independent System Operator](https://www.nyiso.com/) | NYISO | Facts summarised; no content reproduced | manual | — |
| [Deepwater Horizon: report to the President (National Commission on the BP Deepwater Horizon Oil Spill and Offshore Drilling)](https://www.govinfo.gov/app/details/GPO-OILCOMMISSION) | National Commission on the BP Deepwater Horizon Oil Spill | U.S. Government work (public domain) | manual | — |
| [NFPA 70E Standard for Electrical Safety in the Workplace](https://www.nfpa.org) | National Fire Protection Association | Proprietary standard (summary only) | manual | — |
| [AI Risk Management Framework (AI RMF 1.0)](https://www.nist.gov/itl/ai-risk-management-framework) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NIST IR 8323 Rev. 1, Foundational PNT Profile: Applying the Cybersecurity Framework for the Responsible Use of Positioning, Navigation, and Timing (PNT) Services](https://csrc.nist.gov/pubs/ir/8323/r1/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NIST SP 800-161 Rev. 1 Cybersecurity Supply Chain Risk Management Practices](https://csrc.nist.gov/pubs/sp/800/161/r1/final) | National Institute of Standards and Technology | US Government work | manual | — |
| [NIST SP 800-40 Rev. 4 Guide to Enterprise Patch Management Planning](https://csrc.nist.gov/pubs/sp/800/40/r4/final) | National Institute of Standards and Technology | US Government work | manual | — |
| [NISTIR 7628 Rev. 1, Guidelines for Smart Grid Cybersecurity](https://csrc.nist.gov/pubs/ir/7628/r1/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management](https://csrc.nist.gov/pubs/sp/800/61/r3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-82 Rev. 3, Guide to Operational Technology (OT) Security](https://csrc.nist.gov/pubs/sp/800/82/r3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [National Transportation Safety Board investigations](https://www.ntsb.gov/) | National Transportation Safety Board | U.S. Government work (public domain) | manual | — |
| [Overpressurization of Natural Gas Distribution System, Merrimack Valley, Massachusetts (PAR-19/02)](https://www.ntsb.gov/investigations/AccidentReports/Pages/PAR1902.aspx) | National Transportation Safety Board | U.S. Government work (public domain) | manual | — |
| [Pacific Gas and Electric Company Natural Gas Transmission Pipeline Rupture and Fire, San Bruno, California (PAR-11/01)](https://www.ntsb.gov/investigations/AccidentReports/Pages/PAR1101.aspx) | National Transportation Safety Board | U.S. Government work (public domain) | manual | — |
| [Critical Infrastructure Protection (CIP) Reliability Standards](https://www.nerc.com/pa/Stand/Pages/USRelStand.aspx) | North American Electric Reliability Corporation | NERC terms of use (summarised only) | manual | — |
| [Electricity Information Sharing and Analysis Center (E-ISAC)](https://www.eisac.com/) | North American Electric Reliability Corporation | See publisher terms | manual | — |
| [NERC Reliability Standards](https://www.nerc.com/pa/Stand/Pages/ReliabilityStandards.aspx) | North American Electric Reliability Corporation | NERC terms of use (summarised only) | manual | — |
| [North American Electric Reliability Corporation](https://www.nerc.com/) | North American Electric Reliability Corporation | NERC terms of use (summarised only) | manual | — |
| [Reliability Assessments (Long-Term](https://www.nerc.com/pa/RAPA/ra/Pages/default.aspx) | North American Electric Reliability Corporation | NERC terms of use (summarised only) | manual | — |
| [State of Reliability report](https://www.nerc.com/our-work/reports/state-of-reliability) | North American Electric Reliability Corporation | NERC terms of use (summarised only) | manual | — |
| [Oak Ridge National Laboratory](https://www.ornl.gov/) | ORNL | Facts summarised; no content reproduced | manual | — |
| [Occupational Safety and Health Administration](https://www.osha.gov/) | OSHA | Public domain (U.S. Government work) | manual | — |
| [29 CFR 1910.119 Process Safety Management of Highly Hazardous Chemicals](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.119) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [29 CFR 1910.269 Electric Power Generation, Transmission, and Distribution](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.269) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Electric power generation](https://www.osha.gov/electric-power) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Process Safety Management](https://www.osha.gov/process-safety-management) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Federal Register](https://www.federalregister.gov/) | Office of the Federal Register | U.S. Government work (public domain) | manual | — |
| [OpenAlex](https://openalex.org/) | OurResearch | CC0 | api | Keyless requests share a small daily budget per IP address; set ATLAS_OPENALEX_API_KEY for reliable use. |
| [Pipeline and Hazardous Materials Safety Administration](https://www.phmsa.dot.gov/) | PHMSA | Public domain (U.S. Government work) | manual | — |
| [PJM Interconnection](https://www.pjm.com/) | PJM Interconnection | Facts summarised; no content reproduced | manual | — |
| [Pacific Northwest National Laboratory](https://www.pnnl.gov/) | PNNL | Facts summarised; no content reproduced | manual | — |
| [ReliabilityFirst](https://www.rfirst.org/) | ReliabilityFirst | Facts summarised; no content reproduced | manual | — |
| [SERC Reliability Corporation](https://www.serc1.org/) | SERC | Facts summarised; no content reproduced | manual | — |
| [Southwest Power Pool](https://www.spp.org/) | SPP | Facts summarised; no content reproduced | manual | — |
| [Sandia National Laboratories](https://www.sandia.gov/) | Sandia National Laboratories | Facts summarised; no content reproduced | manual | — |
| [Transportation Security Administration](https://www.tsa.gov/) | TSA | Public domain (U.S. Government work) | manual | — |
| [Texas Reliability Entity](https://www.texasre.org/) | Texas RE | Facts summarised; no content reproduced | manual | — |
| [ATT&CK for ICS (defensive knowledge base)](https://attack.mitre.org/matrices/ics/) | The MITRE Corporation | MITRE ATT&CK terms of use | manual | — |
| [Pipeline security (Security Directives and Pipeline Security Guidelines)](https://www.tsa.gov/for-industry/surface-transportation) | Transportation Security Administration | U.S. Government work (public domain) | manual | — |
| [Input-Output Accounts](https://www.bea.gov/data/industries/input-output-accounts-data) | U.S. Bureau of Economic Analysis | U.S. Government work (public domain) | api_key_required | — |
| [Current Employment Statistics](https://www.bls.gov/ces/) | U.S. Bureau of Labor Statistics | U.S. Government work (public domain) | api | — |
| [Producer Price Index](https://www.bls.gov/ppi/) | U.S. Bureau of Labor Statistics | U.S. Government work (public domain) | api | BLS Public Data API v1 (no key; 10-year window, 25 queries per day). |
| [County Business Patterns](https://www.census.gov/programs-surveys/cbp.html) | U.S. Census Bureau | U.S. Government work (public domain) | bulk_download | State and U.S. complete files downloaded from www2.census.gov/programs-surveys/cbp/datasets/. |
| [North American Industry Classification System (2022)](https://www.census.gov/naics/) | U.S. Census Bureau | U.S. Government work (public domain) | manual | — |
| [BP America Refinery Explosion (Texas City)](https://www.csb.gov/bp-america-texas-city-refinery-explosion/) | U.S. Chemical Safety and Hazard Investigation Board | U.S. Government work (public domain) | manual | — |
| [Philadelphia Energy Solutions (PES) Refinery Fire and Explosions](https://www.csb.gov/philadelphia-energy-solutions-pes-refinery-fire-and-explosions-/) | U.S. Chemical Safety and Hazard Investigation Board | U.S. Government work (public domain) | manual | — |
| [Energy Policy Act of 2005 (Public Law 109-58)](https://www.congress.gov/bill/109th-congress/house-bill/6) | U.S. Congress | U.S. Government work (public domain) | manual | — |
| [FAST Act (Public Law 114-94), including the critical electric infrastructure provisions](https://www.congress.gov/bill/114th-congress/house-bill/22) | U.S. Congress | U.S. Government work (public domain) | manual | — |
| [Inflation Reduction Act of 2022 (Public Law 117-169)](https://www.congress.gov/bill/117th-congress/house-bill/5376) | U.S. Congress | U.S. Government work (public domain) | manual | — |
| [Infrastructure Investment and Jobs Act (Public Law 117-58)](https://www.congress.gov/bill/117th-congress/house-bill/3684) | U.S. Congress | U.S. Government work (public domain) | manual | — |
| [Public Law 119-21 (2025 reconciliation act), energy tax credit provisions](https://www.congress.gov/bill/119th-congress/house-bill/1) | U.S. Congress | U.S. Government work (public domain) | manual | — |
| [Aliso Canyon natural gas leak task force report](https://www.energy.gov/articles/report-ensuring-safe-and-reliable-underground-natural-gas-storage) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Cybersecurity Capability Maturity Model (C2M2)](https://www.energy.gov/ceser/cybersecurity-capability-maturity-model-c2m2) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Energy Storage Grand Challenge and storage program](https://www.energy.gov/energy-storage-grand-challenge/energy-storage-grand-challenge) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Geothermal Technologies Office](https://www.energy.gov/eere/geothermal/geothermal-technologies-office) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Hydrogen Program](https://www.hydrogen.energy.gov/) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Office of Cybersecurity, Energy Security, and Emergency Response (CESER)](https://www.energy.gov/ceser/office-cybersecurity-energy-security-and-emergency-response) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Office of Electricity](https://www.energy.gov/oe/office-electricity) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Office of Fossil Energy and Carbon Management](https://www.energy.gov/fecm/office-fossil-energy-and-carbon-management) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Office of Nuclear Energy](https://www.energy.gov/ne/office-nuclear-energy) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Strategic Petroleum Reserve](https://www.energy.gov/ceser/strategic-petroleum-reserve-9) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [U.S. Department of Energy](https://www.energy.gov/) | U.S. Department of Energy | Public domain (U.S. Government work) | manual | — |
| [Vehicle Technologies Office](https://www.energy.gov/eere/vehicles/vehicle-technologies-office) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Energy Sector-Specific Plan](https://www.cisa.gov/resources-tools/resources/energy-sector-specific-plan-2015) | U.S. Department of Energy / CISA | U.S. Government work (public domain) | manual | — |
| [Electric Emergency Incident and Disturbance Reports (OE-417)](https://www.oe.netl.doe.gov/OE417_annual_summary.aspx) | U.S. Department of Energy, Office of Cybersecurity, Energy Security, and Emergency Response | U.S. Government work (public domain) | manual | Registered for a planned national event-count series; not ingested. |
| [If You See Something, Say Something](https://www.dhs.gov/see-something-say-something) | U.S. Department of Homeland Security | U.S. Government work (public domain) | manual | — |
| [U.S. Department of Homeland Security](https://www.dhs.gov/) | U.S. Department of Homeland Security | Public domain (U.S. Government work) | manual | — |
| [Pipeline and Hazardous Materials Safety Administration (pipeline safety)](https://www.phmsa.dot.gov/pipeline) | U.S. Department of Transportation | U.S. Government work (public domain) | manual | — |
| [Electricity data browser and Electric Power Annual](https://www.eia.gov/electricity/) | U.S. Energy Information Administration | U.S. Government work (public domain) | manual | — |
| [Energy Explained](https://www.eia.gov/energyexplained/) | U.S. Energy Information Administration | U.S. Government work (public domain) | manual | — |
| [Hourly Electric Grid Monitor (EIA-930)](https://www.eia.gov/electricity/gridmonitor/) | U.S. Energy Information Administration | U.S. Government work (public domain) | api_key_required | Hourly demand and generation by balancing authority. Not ingested: balancing-authority detail is finer than the Atlas publishes for operational data and the API needs a key. |
| [Monthly Energy Review](https://www.eia.gov/totalenergy/data/monthly/) | U.S. Energy Information Administration | U.S. Government work (public domain) | bulk_download | Keyless CSV downloads per table from www.eia.gov/totalenergy/data/browser/csv.php?tbl=<table> (verified 2026-12-19). |
| [Preliminary Monthly Electric Generator Inventory (EIA-860M)](https://www.eia.gov/electricity/data/eia860m/) | U.S. Energy Information Administration | U.S. Government work (public domain) | bulk_download | Generator-level workbook; the Atlas aggregates it to state and technology and stores nothing finer. |
| [State Energy Data System (SEDS)](https://www.eia.gov/state/seds/) | U.S. Energy Information Administration | U.S. Government work (public domain) | bulk_download | Complete-file CSV at www.eia.gov/state/seds/CDF/Complete_SEDS.csv (verified 2026-12-19). |
| [U.S. Energy Information Administration Open Data API](https://www.eia.gov/opendata/) | U.S. Energy Information Administration | U.S. Government work (public domain) | api_key_required | API v2 returns API_KEY_MISSING without a free key (verified 2026-12-19). The Atlas uses EIA's keyless bulk files instead. |
| [Clean Air Act overview](https://www.epa.gov/clean-air-act-overview) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Greenhouse Gas Reporting Program](https://www.epa.gov/ghgreporting) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Electronic Code of Federal Regulations](https://www.ecfr.gov/) | U.S. Government Publishing Office / Office of the Federal Register | U.S. Government work (public domain) | manual | — |
| [Backgrounder on the Three Mile Island Accident](https://www.nrc.gov/reading-rm/doc-collections/fact-sheets/3mile-isle.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Cybersecurity at nuclear power plants (10 CFR 73.54)](https://www.nrc.gov/facilities-safety/cybersecurity) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Power Reactor Status Reports](https://www.nrc.gov/reading-rm/doc-collections/event-status/reactor-status/) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | bulk_download | Daily pipe-delimited file for the last 365 days; aggregated nationally before storage. |
| [U.S. Nuclear Regulatory Commission](https://www.nrc.gov/) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Final Report on the August 14, 2003 Blackout in the United States and Canada](https://www.energy.gov/oe/downloads/blackout-2003-final-report-august-14-2003-blackout-united-states-and-canada-causes-and) | U.S.-Canada Power System Outage Task Force | U.S. Government work (public domain) | manual | — |
| [NRC Safety Culture](https://www.nrc.gov/about-nrc/safety-culture.html) | US Nuclear Regulatory Commission | US Government work | manual | — |
| [Western Electricity Coordinating Council](https://www.wecc.org/) | WECC | Facts summarised; no content reproduced | manual | — |
