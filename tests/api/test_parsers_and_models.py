"""Ingestion parsers (pure functions), simulations and assessment scoring."""
from atlas_analytics.assessment import score
from atlas_ingestion.bls import SERIES, parse_bls
from atlas_ingestion.cbp import parse_cbp
from atlas_simulation.models import MODELS, parameter_schema, run_model, sensitivity

CBP = """fipstate,naics,lfo,emp_nf,emp,qp1_nf,qp1,ap_nf,ap,est
48,2211//,-,G,74000,G,1,G,9000000,1277
48,221122,-,D,0,D,0,D,0,40
48,2211//,C,G,100,G,1,G,1,5
48,311///,-,G,5,G,1,G,1,9
"""


def test_cbp_parser_keeps_energy_totals_and_marks_withheld_cells_missing():
    rows = parse_cbp(CBP, 2023, national=False)
    assert rows and all(not r.entity_key.startswith("naics:311") for r in rows)      # food manufacturing (311) is ignored
    tx = [r for r in rows if r.region_code == "48"]
    est = [r for r in tx if r.metric == "establishments" and r.entity_key == "naics:2211"]
    assert len(est) == 1 and est[0].value == 1277          # the legal-form sub-row (lfo=C) is not double counted
    emp = [r for r in tx if r.metric == "employment" and r.entity_key == "naics:221122"]
    assert emp and emp[0].value is None and emp[0].suppression_status == "suppressed_by_source"   # withheld is missing, never zero
    # states the source file omits are recorded as withheld-by-source, not silently dropped and not zero
    absent = [r for r in rows if r.region_code == "01" and r.entity_key == "naics:2211"]
    assert absent and all(r.value is None and r.suppression_status == "suppressed_by_source" for r in absent)


MER = """MSN,YYYYMM,Value,Column_Order,Description,Unit
TEPRBUS,202313,102.8,1,Total Primary Energy Production,Quadrillion Btu
TEPRBUS,201001,8.4,1,Total Primary Energy Production,Quadrillion Btu
TEPRBUS,202213,Not Available,1,Total Primary Energy Production,Quadrillion Btu
TEPRBUS,202313,999,1,Total Primary Energy Production,Quadrillion Btu
ELETPUS,203001,400000,1,"Electricity Net Generation, Total",Million Kilowatthours
ZZZZZZZ,202313,1,1,Unknown series,Units
"""


def test_mer_parser_keeps_periods_separate_and_missing_as_missing():
    from atlas_ingestion.eia_mer import parse_mer
    rows = parse_mer(MER, "T01.01")
    tep = [r for r in rows if r.entity_key == "msn:TEPRBUS"]
    annual = {r.period: r for r in tep}
    assert set(annual) == {"2023", "2022"}                       # monthly values older than the monthly window are skipped
    assert annual["2023"].value == 102.8 and annual["2023"].period_type == "year"   # first occurrence wins; no overwrite
    assert annual["2022"].value is None and annual["2022"].suppression_status == "not_available" and annual["2022"].quality_flag
    gen = [r for r in rows if r.entity_key == "msn:ELETPUS"]
    assert gen and gen[0].period == "2030-01" and gen[0].period_type == "month"     # monthly metric keeps its month
    assert not [r for r in rows if "ZZZZZZZ" in r.entity_key]


def test_seds_parser_maps_states_and_skips_offshore_and_old_years():
    from atlas_ingestion.eia_seds import parse_seds
    text = 'Data_Status,MSN,StateCode,Year,Data\n"2024F","TETCB","TX","2023",13000000\n"2024F","TETCB","X3","2023",5\n"2024F","TETCB","US","2023",94000000\n"2024F","TETCB","TX","1990",1\n"2023F","TETCB","CA","2023",\n'
    rows = parse_seds(text)
    by = {(r.region_code, r.period): r for r in rows}
    assert by[("48", "2023")].value == 13000000 and by[("US", "2023")].entity_key == "seds:TETCB"
    assert not any(r.period == "1990" for r in rows)                          # before FIRST_YEAR
    assert len(rows) == 3                                                      # offshore code X3 is not a published region
    ca = by[("06", "2023")]
    assert ca.value is None and ca.suppression_status == "not_available"


def test_860m_aggregation_suppresses_small_cells_and_stores_no_plants():
    from atlas_ingestion.eia_860m import aggregate
    rows = [{"state": "TX", "plant_id": i, "technology": "Solar Photovoltaic", "summer_mw": 10, "energy_mwh": None} for i in range(5)]
    rows += [{"state": "TX", "plant_id": 99, "technology": "Batteries", "summer_mw": 50, "energy_mwh": 200}]
    out = aggregate(rows, as_of="2026-10", sheet="Operating")
    cell = {(r.region_code, r.metric, r.entity_key): r for r in out}
    assert cell[("48", "operating-generating-capacity", "tech:solar")].value == 50
    batt = cell[("48", "operating-generating-capacity", "tech:battery-storage")]
    assert batt.value is None and batt.suppression_status == "suppressed_by_platform"   # one plant: withheld
    assert all(not hasattr(r, "plant_id") and "plant" not in (r.entity_key or "") for r in out)
    assert all(r.entity_key.startswith("tech:") for r in out)


def test_nrc_parser_publishes_only_national_daily_aggregates():
    from atlas_ingestion.nrc import parse_nrc
    lines = ["ReportDt|Unit|Power"] + [f"12/1/2026 12:00:00 AM|Unit {i}|{p}" for i, p in enumerate([100, 100, 0, 90])] + ["12/2/2026 12:00:00 AM|Unit 1|100"]
    out = parse_nrc("\n".join(lines))
    assert {r.period for r in out} == {"2026-12-01"}                     # a day with fewer units than the minimum cell is dropped
    by = {r.metric: r for r in out}
    assert by["reactor-units-reported"].value == 4 and by["reactor-units-at-zero"].value == 1 and by["reactor-mean-power-level"].value == 72.5
    assert all(r.region_code == "US" and not r.entity_key.startswith("unit") for r in out)


def test_bls_parser_ignores_unknown_series_and_missing_values():
    sid = next(iter(SERIES))
    payload = {"status": "REQUEST_SUCCEEDED", "message": [], "Results": {"series": [
        {"seriesID": sid, "data": [{"year": "2026", "period": "M10", "value": "377.385", "footnotes": [{}]}, {"year": "2026", "period": "M09", "value": "-", "footnotes": [{}]},
                                   {"year": "2026", "period": "M13", "value": "370.0", "footnotes": [{}]}]},
        {"seriesID": "UNKNOWN", "data": [{"year": "2026", "period": "M10", "value": "1", "footnotes": [{}]}]}]}}
    records, _ = parse_bls(payload)
    assert {r.period for r in records if r.value is not None} == {"2026-10"}
    assert all(r.value is None or r.value > 0 for r in records)


def test_every_simulation_is_reproducible_and_labelled_synthetic():
    for slug in MODELS:
        a, b, c = run_model(slug, {}, 7), run_model(slug, {}, 7), run_model(slug, {}, 8)
        assert a["series"] == b["series"] and a["summary"] == b["summary"], slug
        assert a["synthetic"] is True and "synthetic" in a["notice"].lower()
        assert a["seed"] == 7 and a["headline"]["label"]
        if slug not in ("inventory-dynamics", "frequency-response", "storage-peak-shaving"):   # deterministic models
            assert a["series"] != c["series"], slug


def test_simulation_parameters_are_bounded_and_levers_are_defensive():
    import pytest
    for slug in MODELS:
        schema = parameter_schema(slug)
        assert schema and all(p["min"] <= p["default"] <= p["max"] for p in schema)
        with pytest.raises(Exception):
            run_model(slug, {schema[0]["name"]: schema[0]["max"] * 1000 + 1e9}, 1)
        s = sensitivity(slug, {}, 3)
        levers = {p["name"] for p in schema if p["lever"]}
        assert {r["parameter"] for r in s["rows"]} <= levers and s["rows"]


def test_energy_models_respond_to_defensive_levers_in_the_right_direction():
    base = run_model("resource-adequacy", {}, 5)["headline"]["value"]
    weatherized = run_model("resource-adequacy", {"weatherization": 1.0}, 5)["headline"]["value"]
    assert weatherized <= base                                            # cold-weather preparation never increases loss of load
    low = run_model("frequency-response", {}, 1)["headline"]["value"]
    assert 55 < low < 60                                                  # frequency nadir in Hz on a 60 Hz system
    assert run_model("storage-peak-shaving", {}, 1)["headline"]["value"] >= 0


def test_more_reserve_inventory_does_not_reduce_service_level():
    low = run_model("supply-disruption", {"reserve_days": 0}, 11)["headline"]["value"]
    high = run_model("supply-disruption", {"reserve_days": 20}, 11)["headline"]["value"]
    assert high >= low


TEMPLATE = {"scale": [{"level": i, "name": n} for i, n in enumerate(["Not assessed", "Initial", "Developing", "Defined", "Managed", "Continuously improving"])],
            "disclaimer": "educational", "domains": [
                {"key": "a", "name": "A", "practices": [{"key": "a1", "text": "A1", "evidence": "doc"}, {"key": "a2", "text": "A2"}]},
                {"key": "b", "name": "B", "practices": [{"key": "b1", "text": "B1"}]}]}


def test_assessment_scoring_treats_unrated_as_missing_not_zero():
    r = score(TEMPLATE, {"a1": {"level": 4, "evidence_checked": True}, "ghost": {"level": 5}})
    a, b = r["domains"]
    assert a["average"] == 4 and a["assessed"] == 1          # a2 is unrated and excluded, not averaged in as 0
    assert b["average"] is None and b["level_name"] == "Not assessed"
    assert r["overall"] == 4 and r["completion"]["assessed"] == 1 and r["completion"]["practices"] == 3
    empty = score(TEMPLATE, {})
    assert empty["overall"] is None and all(not v for v in empty["roadmap"].values())


def test_assessment_roadmap_prioritises_lowest_practices():
    r = score(TEMPLATE, {"a1": {"level": 1}, "a2": {"level": 2}, "b1": {"level": 3}})
    assert [x["practice"] for x in r["roadmap"]["Now"]] == ["A1"]
    assert [x["practice"] for x in r["roadmap"]["Next"]] == ["A2"]
    assert [x["practice"] for x in r["roadmap"]["Later"]] == ["B1"]
