# Energy Intelligence Atlas - content vocabulary (Sector 08)

This is the canonical slug vocabulary for cross-references between content files. `FORMAT.md` (same folder) defines
the YAML shape of each table. A `related` key that points at a slug that does not exist is dropped by the loader and
fails the test suite, so **only reference slugs listed here** (or slugs you define in the same file).

## Non-negotiable editorial rules

1. **Never invent a statistic.** No counts, capacities, percentages, dollar amounts, shares or rankings in content
   text unless it is a well-known, stable, citable fact (e.g. "the Eastern, Western and Texas interconnections").
   Prefer qualitative wording ("a large share", "most"). Statistics belong in the dataset layer.
2. **State is the finest geography.** Never name, locate or describe a specific real facility, substation, pipeline
   segment, plant or control center, except in an incident case study where the public investigation names it.
   Facility content describes generic *types* only.
3. **Defensive and educational only.** No attack procedures, exploit details, bypass methods, target lists or
   rankings of vulnerable assets. Threat content explains consequences and defenses, never how to attack.
4. **Regulatory claims carry a legal status and the date verified (2026-12-19).** Summarise; never reproduce
   copyrighted standards text. If unsure about a current status, say what is known and that it should be re-verified.
5. **Every record has at least one source** from `../sources.yaml` or the file's own `sources:` list, with a real URL
   to an official page. Never invent URLs; use the organisation's top-level page when the exact page is uncertain.
6. `last_verified: 2026-12-19` on every record. Plain, accessible English for beginners; precise for professionals.

## Prefixes and canonical slugs

`sector:` (16 CISA sectors) chemical, commercial-facilities, communications, critical-manufacturing, dams,
defense-industrial-base, emergency-services, energy, financial-services, food-and-agriculture,
government-services-and-facilities, healthcare-and-public-health, information-technology, nuclear,
transportation-systems, water-and-wastewater

`segment:` (segments.yaml - energy subsectors) electricity, petroleum, natural-gas, renewable-energy, nuclear-power,
energy-storage, coal, hydrogen-and-emerging-fuels

`material:` (materials.yaml - energy resources and fuels) crude-oil, natural-gas, natural-gas-liquids, coal, uranium,
wind-resource, solar-resource, hydropower-water, geothermal-heat, biomass-feedstocks, critical-minerals, refined-products,
hydrogen

`technology:` (technologies.yaml; category "Emerging technologies" routes to /emerging-tech)
scada, energy-management-system, distribution-management-system, derms, advanced-metering-infrastructure,
protective-relays, phasor-measurement-units, substation-automation, rtu-plc, plant-distributed-control-system,
pipeline-scada-and-leak-detection, process-historian, safety-instrumented-systems, inverter-based-resources,
grid-forming-inverter, battery-energy-storage, pumped-storage-hydro, combined-cycle-gas-turbine, light-water-reactor,
wind-turbine, solar-photovoltaics, hvdc-transmission, utility-communications-networks, ot-network-monitoring,
enterprise-it-systems, cloud-and-remote-services,
(emerging:) small-modular-reactors, long-duration-energy-storage, clean-hydrogen-electrolysis, carbon-capture-and-storage,
dynamic-line-rating, ai-for-grid-operations, digital-twins, vehicle-grid-integration, advanced-geothermal

`facility:` (facility_types.yaml - generic types only) thermal-power-plant, combined-cycle-plant, nuclear-power-plant,
hydroelectric-plant, wind-farm, solar-farm, battery-storage-facility, transmission-substation, distribution-substation,
grid-control-center, oil-and-gas-production-site, natural-gas-processing-plant, petroleum-refinery, oil-pipeline-system,
compressor-station, underground-gas-storage, lng-terminal, petroleum-terminal, coal-mine

`threat:` (threats.yaml) ransomware, phishing, credential-compromise, insider-threats, third-party-compromise,
unauthorized-remote-access, information-theft, industrial-malware, software-supply-chain, misconfiguration,
service-disruption, ai-social-engineering, cyber-physical, state-sponsored-prepositioning, physical-attacks-on-grid-assets,
gps-and-timing-disruption

`control:` (controls.yaml - the 49 chemical-atlas slugs are kept, plus energy additions)
security-policies, executive-accountability, cyber-risk-management, supplier-governance, regulatory-awareness,
security-training, incident-response-ownership, asset-inventory, asset-ownership, technology-lifecycle-management,
configuration-management, approved-software-management, multifactor-authentication, least-privilege,
privileged-access-management, account-lifecycle-management, remote-access-governance, periodic-access-reviews,
it-ot-separation, network-segmentation, controlled-communication, secure-remote-access-architecture,
industrial-network-monitoring, secure-configuration-management, risk-based-patch-management, tested-software-updates,
endpoint-protection, application-allowlisting, secure-backups, centralized-security-logging, industrial-anomaly-detection,
security-operations, defensive-monitoring, incident-escalation, behavioral-analytics, incident-response-plans,
incident-classification, communications-planning, business-continuity, offline-backups, restoration-testing,
recovery-exercises, coordination-with-safety-and-authorities, engineering-change-management, safety-system-independence,
human-oversight, approved-maintenance-procedures, safe-operational-recovery, cyber-process-safety-coordination,
(energy additions:) it-ot-segmentation, remote-access-control, bes-cyber-system-categorization, electronic-security-perimeters,
information-sharing-e-isac, protection-system-integrity, manual-operations-readiness, time-source-resilience,
substation-physical-protection

`safety:` (safety.yaml - operational safety and reliability) defense-in-depth, process-safety-management,
electrical-safety-work-practices, vegetation-management, cold-weather-preparedness, extreme-heat-and-wildfire-mitigation,
protection-and-control, system-restoration-and-black-start, pipeline-integrity-management, control-room-management,
damage-prevention, management-of-change, nuclear-safety-culture, incident-investigation, emergency-planning

`guidance:` (guidance.yaml; module = physical-security / emergency-preparedness / resilience)
physical-security: security-governance, controlled-access, perimeter-and-substation-protection, visitor-management,
personnel-security, insider-risk, contractor-management, protective-monitoring, security-awareness,
suspicious-activity-reporting, law-enforcement-coordination, cyber-physical-integration, spare-equipment-security
emergency-preparedness: emergency-response-planning, incident-command, mutual-assistance, drills-and-exercises,
public-communication-during-outages, continuity-of-operations, restoration-prioritization, fuel-supply-emergencies,
esf-12-coordination
resilience: business-impact-analysis, redundancy, spare-transformer-strategies, fuel-diversity-and-security,
workforce-resilience, natural-hazard-preparedness, climate-adaptation, crisis-communications, recovery-objectives,
interdependency-planning

`regulation:` (regulations.yaml) nerc-cip, nerc-reliability-standards, nerc-cip-014, ferc-order-2023, ferc-order-1920,
ferc-order-881, federal-power-act-215, epact-2005, fast-act-grid-security, nrc-10-cfr-73-54, nrc-10-cfr-50,
phmsa-pipeline-safety-regulations, phmsa-control-room-management, tsa-pipeline-security-directives,
tsa-pipeline-security-guidelines, api-1164, nist-csf-2, nist-sp-800-82, nist-ir-7628, isa-iec-62443, iec-61850-62351,
ieee-1547, doe-c2m2, cisa-cpg, circia, iija-energy, ira-energy-provisions, osha-1910-269, osha-psm, epa-ghgrp,
strategic-petroleum-reserve

`incident:` (incidents.yaml) northeast-blackout-2003, southwest-blackout-2011, winter-storm-uri-2021,
colonial-pipeline-ransomware-2021, ukraine-grid-attacks-2015-2016, metcalf-substation-attack-2013,
moore-county-substation-attacks-2022, san-bruno-pipeline-2010, merrimack-valley-gas-2018, aliso-canyon-leak-2015,
three-mile-island-1979, deepwater-horizon-2010, bp-texas-city-2005, philadelphia-refinery-fire-2019,
volt-typhoon-advisory-2024, pipedream-ics-tools-2022

`org:` (organizations.yaml - public bodies, system operators, labs, associations and standards bodies only;
no private companies) doe, doe-ceser, ferc, nerc, e-isac, nrc, phmsa, tsa, cisa, dhs, fema, eia, epa, osha, nist,
ntsb, csb, iaea, pjm, ercot, caiso, miso, spp, nyiso, iso-ne, npcc, rf, serc, texas-re, wecc, mro, inl, pnnl, ornl,
nlr (National Laboratory of the Rockies, formerly NREL), sandia, argonne, lbnl, llnl, epri, eei, nreca, appa, aga, api,
ingaa, nei, acp, esa (Energy Storage Association - omit if uncertain), naruc, ieee, iec, isa, iso, ansi

`course:` (courses.yaml) introduction-to-critical-infrastructure, introduction-to-the-energy-sector, how-the-grid-works,
electricity-markets-and-economics, oil-and-petroleum-systems, natural-gas-systems, renewable-energy-fundamentals,
nuclear-power-fundamentals, energy-storage-fundamentals, reading-energy-statistics, energy-flows-and-balances,
grid-reliability-and-resilience, introduction-to-grid-cybersecurity, ot-security-for-utilities, nerc-cip-and-regulation,
physical-security-of-energy-assets, emergency-response-and-restoration, cross-sector-dependencies,
energy-transition-and-emerging-technology, simulation-and-modeling-for-energy-systems

`category:` (ecosystem.yaml) power-generation, transmission-and-system-operation, electric-distribution,
oil-and-gas-production, refining-and-petroleum-products, pipelines-and-midstream, natural-gas-distribution,
fuel-terminals-and-storage, energy-services-and-equipment, energy-markets-and-trading, energy-research-and-standards

`industry:` NAICS codes in taxonomy.yaml: 2211 22111 221111 221112 221113 221114 221115 221116 221117 221118 22112
221121 221122 2212 221210 211 2111 211120 211130 2121 212114 212115 21211 213111 213112 324 3241 324110 486 4861 486110
4862 486210 4869 486910 486990 42471 424710

`simulation:` supply-disruption, inventory-dynamics, network-redundancy, recovery-queue, resource-adequacy,
frequency-response, storage-peak-shaving

## Detail keys (energy versions of FORMAT.md)

- segments: what_it_is, why_it_matters, major_product_families (label: "Main components"), value_chain[], key_uses[],
  trends[], sustainability, sections[] ("Heading :: paragraph"). Top-level `naics: [codes]`.
- materials: what_it_is, role_in_energy_sector, typical_sources[], derived_product_categories[], resilience_considerations
- ecosystem: role, examples[], relationship_to_naics (crosswalk carries the codes)
- technologies: layer (enterprise_it / ot / safety / cross), what_it_does, why_it_matters, role_in_energy_operations,
  related_systems[], safety_considerations, defensive_practices[], standards_and_resources[]
- facility_types: purpose, economic_role, product_categories[] (label: "Outputs and services"), resource_requirements[],
  workforce_roles[], manufacturing_functions[] (label: "Main functions"), environmental_considerations,
  safety_practices[], cybersecurity_requirements[], regulations[] (regulation slugs), sustainability_opportunities[]

## App routes (for course `see_also`)

/overview /energy-flow /segments/electricity /segments/petroleum /segments/natural-gas /segments/renewable-energy
/segments/nuclear-power /segments/energy-storage /segments/coal /segments/hydrogen-and-emerging-fuels /resources
/facilities /organizations /supply-chain /statistics /trade /economy /environment /atlas /graph /cross-sector
/industries /technology /cyber /cyber-defense /physical-security /reliability /incidents /regulations /emergency
/resilience /simulation /research /emerging-tech /academy /assessment /data /ecosystem

## Source slugs already in ../sources.yaml

eia-mer eia-seds eia-860m eia eia-electricity eia-energy-explained nrc-reactor-status census-cbp census-naics bls-ppi
bls-ces openalex us-atlas bea-io eia-930 doe-oe-417 nerc-reliability-assessments nerc-sor lbnl-queued-up llnl-flowcharts
iea cisa-energy-sector cisa-sectors cisa-cpg cisa-ics cisa-stopransomware doe-ceser doe-c2m2 doe-energy-sector-ssp
doe-spr doe-ne doe-storage doe-hydrogen ferc ferc-order-2023 ferc-order-1920 ferc-rto nerc nerc-standards nerc-cip
e-isac nrc nrc-cyber nrc-backgrounder-tmi phmsa tsa-pipeline ntsb ferc-nerc-uri-report blackout-2003-report
ferc-nerc-2011-southwest cisa-ukraine-2016 cisa-colonial cisa-volt-typhoon cisa-pipedream ntsb-san-bruno ntsb-merrimack
doe-aliso-canyon ferc-metcalf doe-moore-county csb-philadelphia csb-bp-texas-city boem-deepwater osha-psm
osha-electric-power epa-ghgrp epa-caa fema-preparedness fema-esf12 congress-epact2005 congress-fast-act congress-iija
congress-ira congress-obbba cisa-circia nist-csf-2 nist-sp-800-82r3 nist-sp-800-61 nist-ir-7628 mitre-attack-ics
isa-62443 iec-61850 iec-62351 ieee-1547 api-1164 iso-22301 iaea applied-insight-editorial applied-insight-synthetic

Any other source must be defined in the file's own top-level `sources:` list (slug, name, publisher, url, license,
access_method: manual) with a real official URL. Do not re-define a slug that already exists above.
