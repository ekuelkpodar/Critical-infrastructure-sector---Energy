"""Synthetic, educational resilience models for the energy sector.

Every model here runs on fictional, abstract quantities. Nothing references a real facility, company,
utility, power system, location or network, and no model searches for "best" things to disrupt: disruptions are
exogenous random events, and the only levers offered to the user are defensive (inventory, diversification,
redundancy, spare capacity, recovery planning, staffing).
"""
from __future__ import annotations

import math
from typing import Any

import networkx as nx
import numpy as np
import simpy
from pydantic import BaseModel, Field


def _band(a: np.ndarray) -> dict[str, list[float]]:
    """Percentile band across runs (axis 0) for each time step."""
    p5, p50, p95 = np.percentile(a, [5, 50, 95], axis=0)
    return {"p5": np.round(p5, 2).tolist(), "p50": np.round(p50, 2).tolist(), "p95": np.round(p95, 2).tolist(),
            "mean": np.round(a.mean(axis=0), 2).tolist()}


def _stat(a: np.ndarray, digits: int = 3) -> dict[str, float]:
    return {"mean": round(float(a.mean()), digits), "p5": round(float(np.percentile(a, 5)), digits),
            "p95": round(float(np.percentile(a, 95)), digits)}


# --------------------------------------------------------------------------- 1. Monte Carlo supply interruption
class SupplyDisruptionParams(BaseModel):
    horizon_days: int = Field(120, ge=30, le=365, title="Horizon (days)")
    runs: int = Field(400, ge=50, le=2000, title="Monte Carlo runs")
    demand_variability: float = Field(0.10, ge=0, le=0.5, title="Demand variability (coefficient of variation)")
    capacity_margin: float = Field(0.10, ge=0, le=1, title="Normal capacity above average demand (share)")
    reserve_days: float = Field(5, ge=0, le=60, title="Reserve inventory (days of demand)")
    disruption_depth: float = Field(0.6, ge=0, le=1, title="Share of primary production lost")
    disruption_duration_mean: float = Field(20, ge=1, le=120, title="Average disruption length (days)")
    diversified_share: float = Field(0.0, ge=0, le=0.8, title="Share of supply from an unaffected second source")
    spare_capacity: float = Field(0.0, ge=0, le=1, title="Surge capacity available at the second source (share of demand)")
    recovery_planning: float = Field(0.0, ge=0, le=1, title="Recovery planning maturity (0 none - 1 rehearsed)")


def supply_disruption(p: SupplyDisruptionParams, seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    n, T, mean_demand = p.runs, p.horizon_days, 100.0
    capacity = mean_demand * (1 + p.capacity_margin)
    primary_cap = capacity * (1 - p.diversified_share)
    second_cap = capacity * p.diversified_share
    surge = mean_demand * p.spare_capacity
    target = p.reserve_days * mean_demand

    start = rng.integers(10, max(11, T // 3), size=n)
    # Lognormal durations; rehearsed recovery plans shorten the interruption by up to 40%.
    sigma = 0.5
    mu = math.log(p.disruption_duration_mean) - sigma**2 / 2
    duration = np.maximum(1, rng.lognormal(mu, sigma, size=n) * (1 - 0.4 * p.recovery_planning))
    ramp = np.maximum(1.0, duration * 0.25)  # linear ramp back to full output
    depth = np.clip(rng.normal(p.disruption_depth, 0.08, size=n), 0, 1) if p.disruption_depth > 0 else np.zeros(n)

    inventory = np.full(n, target)
    inv_hist = np.empty((n, T))
    unmet_hist = np.empty((n, T))
    supply_hist = np.empty((n, T))
    demand_total = np.zeros(n)
    for t in range(T):
        demand = np.maximum(0, rng.normal(mean_demand, mean_demand * p.demand_variability, size=n))
        since = t - start
        active = (since >= 0) & (since < duration)
        ramping = (since >= duration) & (since < duration + ramp)
        loss = np.where(active, depth, np.where(ramping, depth * (1 - (since - duration) / ramp), 0.0))
        primary = primary_cap * (1 - loss)
        # Surge capacity takes three days to mobilise and is only used while output is impaired.
        surge_now = np.where((since >= 3) & (active | ramping), surge, 0.0)
        available = primary + second_cap + surge_now
        wanted = demand + np.maximum(0, target - inventory)  # meet demand and rebuild the reserve
        produced = np.minimum(available, wanted)
        on_hand = inventory + produced
        shipped = np.minimum(on_hand, demand)
        inventory = on_hand - shipped
        inv_hist[:, t], unmet_hist[:, t], supply_hist[:, t] = inventory, demand - shipped, produced
        demand_total += demand

    unmet_total = unmet_hist.sum(axis=1)
    service = 1 - unmet_total / demand_total
    short_days = (unmet_hist > 1e-6).sum(axis=1)
    return {
        "time": list(range(T)),
        "series": {"inventory": _band(inv_hist), "unmet_demand": _band(unmet_hist), "supply": _band(supply_hist)},
        "summary": {
            "service_level": _stat(service, 4),
            "days_with_shortage": _stat(short_days.astype(float), 1),
            "probability_of_any_shortage": round(float((short_days > 0).mean()), 3),
            "total_unmet_demand": _stat(unmet_total, 0),
            "disruption_duration_days": _stat(duration, 1),
        },
        "headline": {"label": "Average service level", "value": round(float(service.mean()) * 100, 1), "unit": "%"},
        "units": "abstract units per day (average demand = 100)",
    }


# --------------------------------------------------------------------------- 2. System dynamics
class InventoryDynamicsParams(BaseModel):
    horizon_days: int = Field(120, ge=30, le=365, title="Horizon (days)")
    demand_step_pct: float = Field(20, ge=-50, le=100, title="Step change in demand (%)")
    step_day: int = Field(10, ge=1, le=100, title="Day of the demand change")
    delivery_delay: float = Field(6, ge=1, le=30, title="Delivery delay (days)")
    adjustment_time: float = Field(4, ge=1, le=30, title="Time to correct an inventory gap (days)")
    supply_line_weight: float = Field(0.2, ge=0, le=1, title="Attention paid to orders already placed (0-1)")
    desired_cover_days: float = Field(4, ge=1, le=30, title="Desired inventory cover (days of demand)")
    forecast_smoothing: float = Field(5, ge=1, le=30, title="Demand forecast smoothing time (days)")


def inventory_dynamics(p: InventoryDynamicsParams, seed: int) -> dict[str, Any]:
    dt, base = 0.25, 100.0
    steps = int(p.horizon_days / dt)
    inventory = p.desired_cover_days * base
    supply_line = p.delivery_delay * base
    forecast = base
    t_out, inv_out, order_out, demand_out, unmet_out = [], [], [], [], []
    unmet_total = 0.0
    for i in range(steps):
        t = i * dt
        demand = base * (1 + p.demand_step_pct / 100) if t >= p.step_day else base
        desired_inventory = p.desired_cover_days * forecast
        desired_supply_line = p.delivery_delay * forecast
        orders = max(0.0, forecast + (desired_inventory - inventory) / p.adjustment_time
                     + p.supply_line_weight * (desired_supply_line - supply_line) / p.adjustment_time)
        arrivals = supply_line / p.delivery_delay
        shipments = min(demand, inventory / dt + arrivals)
        unmet = demand - shipments
        unmet_total += unmet * dt
        if i % int(1 / dt) == 0:
            t_out.append(int(t)); inv_out.append(round(inventory, 2)); order_out.append(round(orders, 2))
            demand_out.append(round(demand, 2)); unmet_out.append(round(unmet, 2))
        inventory += (arrivals - shipments) * dt
        supply_line += (orders - arrivals) * dt
        forecast += (demand - forecast) / p.forecast_smoothing * dt
    after = [o for tt, o in zip(t_out, order_out) if tt >= p.step_day]
    new_demand = base * (1 + p.demand_step_pct / 100)
    amplification = (max(after) - base) / (new_demand - base) if p.demand_step_pct > 0 and after else None
    return {
        "time": t_out,
        "series": {"inventory": {"mean": inv_out}, "orders": {"mean": order_out}, "demand": {"mean": demand_out}, "unmet_demand": {"mean": unmet_out}},
        "summary": {
            "peak_orders": round(max(order_out), 1), "minimum_inventory": round(min(inv_out), 1), "maximum_inventory": round(max(inv_out), 1),
            "inventory_swing": round(max(inv_out) - min(inv_out), 1), "total_unmet_demand": round(unmet_total, 1),
            "order_amplification": round(amplification, 2) if amplification is not None else None,
        },
        "headline": {"label": "Order amplification (peak order change / demand change)", "value": round(amplification, 2) if amplification is not None else None, "unit": "x"},
        "units": "abstract units (base demand = 100 per day)",
        "deterministic": True,
    }


# --------------------------------------------------------------------------- 3. Network redundancy
class NetworkRedundancyParams(BaseModel):
    suppliers: int = Field(4, ge=2, le=8, title="Fictional suppliers")
    plants: int = Field(6, ge=2, le=10, title="Fictional plants")
    hubs: int = Field(5, ge=2, le=10, title="Fictional distribution hubs")
    customers: int = Field(14, ge=4, le=30, title="Fictional customers")
    redundancy: float = Field(0.3, ge=0, le=1, title="Added redundancy (probability of an extra link per node)")
    trials: int = Field(200, ge=50, le=1000, title="Random trials per failure level")


def _layered_network(rng: np.random.Generator, p: NetworkRedundancyParams, extra: float) -> nx.DiGraph:
    g = nx.DiGraph()
    layers = [("S", "Supplier", p.suppliers), ("P", "Plant", p.plants), ("H", "Hub", p.hubs), ("C", "Customer", p.customers)]
    names: list[list[str]] = []
    for li, (prefix, label, count) in enumerate(layers):
        row = [f"{prefix}{i + 1}" for i in range(count)]
        names.append(row)
        for i, nid in enumerate(row):
            g.add_node(nid, layer=li, label=f"{label} {i + 1}")
    for li in range(1, 4):
        for nid in names[li]:
            upstream = names[li - 1]
            first = upstream[int(rng.integers(len(upstream)))]
            g.add_edge(first, nid, base=True)
            for other in upstream:
                if other != first and rng.random() < extra / max(1, len(upstream) - 1) * 2:
                    g.add_edge(other, nid, base=False)
    for li in range(3):  # every upstream node feeds at least one downstream node
        for nid in names[li]:
            if g.out_degree(nid) == 0:
                g.add_edge(nid, names[li + 1][int(rng.integers(len(names[li + 1])))], base=True)
    return g


def _served_curve(rng: np.random.Generator, g: nx.DiGraph, fractions: np.ndarray, trials: int) -> np.ndarray:
    edges = list(g.edges())
    suppliers = [n for n, d in g.nodes(data=True) if d["layer"] == 0]
    customers = [n for n, d in g.nodes(data=True) if d["layer"] == 3]
    out = np.empty((trials, len(fractions)))
    for fi, f in enumerate(fractions):
        k = int(round(f * len(edges)))
        for tr in range(trials):
            keep = np.ones(len(edges), dtype=bool)
            if k:
                keep[rng.choice(len(edges), size=k, replace=False)] = False  # random, independent interruptions
            h = nx.DiGraph()
            h.add_nodes_from(g.nodes())
            h.add_edges_from(e for e, kp in zip(edges, keep) if kp)
            reach: set[str] = set()
            for s in suppliers:
                reach |= nx.descendants(h, s)
            out[tr, fi] = sum(c in reach for c in customers) / len(customers)
    return out


def network_redundancy(p: NetworkRedundancyParams, seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    base = _layered_network(np.random.default_rng(seed), p, 0.0)
    redundant = _layered_network(np.random.default_rng(seed), p, p.redundancy)  # same seed: same backbone
    fractions = np.round(np.linspace(0, 0.6, 13), 2)
    cb = _served_curve(rng, base, fractions, p.trials)
    cr = _served_curve(rng, redundant, fractions, p.trials)
    at30 = int(np.argmin(np.abs(fractions - 0.3)))
    return {
        "time": fractions.tolist(),
        "time_label": "Share of links interrupted at random",
        "series": {"baseline": _band(cb), "with_redundancy": _band(cr)},
        "network": {
            "nodes": [{"id": n, "label": d["label"], "layer": d["layer"]} for n, d in redundant.nodes(data=True)],
            "edges": [{"source": a, "target": b, "added": not d["base"]} for a, b, d in redundant.edges(data=True)],
        },
        "summary": {
            "links_baseline": base.number_of_edges(), "links_with_redundancy": redundant.number_of_edges(),
            "customers_served_at_30pct_baseline": _stat(cb[:, at30]), "customers_served_at_30pct_with_redundancy": _stat(cr[:, at30]),
            "improvement_at_30pct_points": round(float((cr[:, at30].mean() - cb[:, at30].mean()) * 100), 1),
        },
        "headline": {"label": "Customers still served when 30% of links are interrupted (with redundancy)", "value": round(float(cr[:, at30].mean()) * 100, 1), "unit": "%"},
        "units": "share of fictional customers with at least one remaining supply path",
    }


# --------------------------------------------------------------------------- 4. Discrete-event backlog recovery
class RecoveryQueueParams(BaseModel):
    horizon_days: int = Field(30, ge=10, le=90, title="Horizon (days)")
    orders_per_day: float = Field(20, ge=1, le=100, title="Order arrivals per day")
    crews: int = Field(3, ge=1, le=12, title="Crews (parallel processing capacity)")
    process_hours: float = Field(3.0, ge=0.25, le=24, title="Average processing time per order (hours)")
    outage_start_day: int = Field(5, ge=1, le=60, title="Outage starts on day")
    outage_days: float = Field(3, ge=0, le=30, title="Outage length (days)")
    workforce_availability: float = Field(1.0, ge=0.3, le=1, title="Workforce availability after the outage (share)")
    surge_crews: int = Field(0, ge=0, le=6, title="Extra crews added during recovery")
    replications: int = Field(30, ge=10, le=200, title="Replications")


def _queue_once(p: RecoveryQueueParams, rng: np.random.Generator) -> tuple[np.ndarray, list[float]]:
    env = simpy.Environment()
    horizon = p.horizon_days * 24.0
    out_start, out_end = p.outage_start_day * 24.0, (p.outage_start_day + p.outage_days) * 24.0
    crews_after = max(1, int(round(p.crews * p.workforce_availability)) + p.surge_crews)
    capacity = max(p.crews, crews_after)
    res = simpy.PriorityResource(env, capacity=capacity)
    backlog = np.zeros(p.horizon_days * 4)  # sampled every six hours
    waits: list[float] = []
    state = {"queue": 0}

    def blocker(start: float, end: float):
        """Occupies one crew slot between start and end (models unavailable capacity)."""
        yield env.timeout(start)
        with res.request(priority=-1) as req:
            yield req
            yield env.timeout(max(0.0, end - env.now))

    for _ in range(capacity):  # outage: every slot is blocked
        if p.outage_days > 0:
            env.process(blocker(out_start, out_end))
    for _ in range(capacity - p.crews):  # before the outage only the normal crews work
        env.process(blocker(0.0, out_start))
    for _ in range(capacity - crews_after):  # after the outage reduced staffing may apply
        env.process(blocker(out_end, horizon))

    def order():
        arrived = env.now
        state["queue"] += 1
        with res.request(priority=0) as req:
            yield req
            waits.append(env.now - arrived)
            yield env.timeout(rng.exponential(p.process_hours))
        state["queue"] -= 1

    def arrivals():
        while True:
            yield env.timeout(rng.exponential(24.0 / p.orders_per_day))
            env.process(order())

    def sampler():
        for i in range(len(backlog)):
            backlog[i] = state["queue"]
            yield env.timeout(6.0)

    env.process(arrivals())
    env.process(sampler())
    env.run(until=horizon)
    return backlog, waits


def recovery_queue(p: RecoveryQueueParams, seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    runs, all_waits, clear_days = [], [], []
    end_idx = int((p.outage_start_day + p.outage_days) * 4)
    for _ in range(p.replications):
        backlog, waits = _queue_once(p, rng)
        runs.append(backlog)
        all_waits.extend(waits)
        normal = max(1.0, float(np.percentile(backlog[: max(1, p.outage_start_day * 4)], 90)))
        after = np.nonzero(backlog[end_idx:] <= normal)[0]
        clear_days.append(after[0] / 4 if len(after) else float("nan"))
    arr = np.array(runs)
    waits_a = np.array(all_waits) if all_waits else np.zeros(1)
    clear = np.array(clear_days)
    cleared = clear[~np.isnan(clear)]
    utilisation = p.orders_per_day * p.process_hours / (24.0 * p.crews)
    return {
        "time": [round(i / 4, 2) for i in range(arr.shape[1])],
        "time_label": "Day",
        "series": {"backlog": _band(arr)},
        "summary": {
            "average_wait_hours": round(float(waits_a.mean()), 2), "p95_wait_hours": round(float(np.percentile(waits_a, 95)), 2),
            "peak_backlog": _stat(arr.max(axis=1), 1),
            "days_to_clear_backlog_after_outage": _stat(cleared, 2) if len(cleared) else None,
            "share_of_replications_cleared_within_horizon": round(len(cleared) / len(clear), 3),
            "normal_utilisation": round(utilisation, 2),
        },
        "headline": {"label": "Average days to clear the backlog after the outage",
                     "value": round(float(cleared.mean()), 1) if len(cleared) else None, "unit": "days"},
        "units": "orders waiting or in process",
    }


# --------------------------------------------------------------------------- registry and helpers
# --------------------------------------------------------------------------- 5. Resource adequacy (Monte Carlo)
class ResourceAdequacyParams(BaseModel):
    hours: int = Field(168, ge=48, le=336, title="Horizon (hours)")
    runs: int = Field(300, ge=50, le=2000, title="Monte Carlo runs")
    peak_demand: float = Field(1000, ge=500, le=2000, title="Peak demand (MW, fictional system)")
    units: int = Field(40, ge=10, le=80, title="Number of dispatchable units")
    reserve_margin: float = Field(0.15, ge=0, le=0.5, title="Planning reserve margin (share above peak)")
    forced_outage_rate: float = Field(0.06, ge=0.01, le=0.25, title="Forced outage rate per unit (normal weather)")
    cold_snap_multiplier: float = Field(3.0, ge=1, le=8, title="Outage-rate multiplier during the cold snap")
    weatherization: float = Field(0.0, ge=0, le=1, title="Weatherization of units (0 none - 1 full)")
    variable_share: float = Field(0.2, ge=0, le=0.6, title="Wind and solar capacity (share of peak)")
    storage_mw: float = Field(0, ge=0, le=300, title="Battery storage power (MW)")
    storage_hours: float = Field(4, ge=1, le=8, title="Battery storage duration (hours)")
    demand_response: float = Field(0.0, ge=0, le=0.1, title="Demand response available (share of peak)")


def resource_adequacy(p: ResourceAdequacyParams, seed: int) -> dict[str, Any]:
    """Hourly supply-demand balance of a fictional power system through a cold snap.

    Dispatchable units fail independently each hour with a cold-weather-dependent forced outage rate (weatherization
    reduces the cold-weather increase); variable output follows a fictional profile with random variation; batteries
    discharge when supply is short and recharge from surplus; demand response is the last resort before shedding load.
    """
    rng = np.random.default_rng(seed)
    n, T = p.runs, p.hours
    hour = np.arange(T)
    daily = 0.82 + 0.18 * np.sin((hour % 24 - 7) / 24 * 2 * np.pi)          # fictional daily shape, peak in the evening
    cold = (hour >= T * 0.35) & (hour < T * 0.65)                             # the cold snap occupies the middle of the horizon
    demand_shape = daily * np.where(cold, 1.0, 0.9)
    unit_cap = p.peak_demand * (1 + p.reserve_margin) / p.units   # firm capacity meets the reserve margin; wind and solar are additional
    rate = np.where(cold, p.forced_outage_rate * (1 + (p.cold_snap_multiplier - 1) * (1 - p.weatherization)), p.forced_outage_rate)
    solar = np.clip(np.sin((hour % 24 - 6) / 12 * np.pi), 0, None)
    var_profile = 0.5 * solar + 0.5 * (0.35 + 0.15 * np.cos(hour / 30))      # half solar-like, half wind-like (fictional)
    energy_cap = p.storage_mw * p.storage_hours
    soc = np.full(n, energy_cap)
    short_hist, soc_hist, margin_hist = np.empty((n, T)), np.empty((n, T)), np.empty((n, T))
    up = np.ones((n, p.units), dtype=bool)
    for t in range(T):
        # Two-state units: failures at the hourly rate, repairs with a mean time to repair of 24 hours.
        fail = rng.random((n, p.units)) < rate[t] / 24
        repair = rng.random((n, p.units)) < 1 / 24
        up = np.where(up, ~fail, repair)
        demand = p.peak_demand * demand_shape[t] * (1 + rng.normal(0, 0.02, size=n))
        variable = p.peak_demand * p.variable_share * var_profile[t] * np.clip(rng.normal(1, 0.25, size=n), 0, 2) * np.where(cold[t], 0.7, 1.0)
        supply = up.sum(axis=1) * unit_cap + variable
        gap = demand - supply
        discharge = np.where(gap > 0, np.minimum(np.minimum(gap, p.storage_mw), soc), 0.0)
        charge = np.where(gap < 0, np.minimum(np.minimum(-gap, p.storage_mw), energy_cap - soc) , 0.0)
        soc = soc - discharge + 0.85 * charge
        residual = gap - discharge
        dr = np.minimum(np.maximum(residual, 0), p.peak_demand * p.demand_response)
        shed = np.maximum(residual - dr, 0)
        short_hist[:, t], soc_hist[:, t], margin_hist[:, t] = shed, soc, (supply + discharge - demand) / demand * 100
    lol_hours = (short_hist > 1e-6).sum(axis=1).astype(float)
    eue = short_hist.sum(axis=1)
    return {
        "time": hour.tolist(), "time_label": "Hour",
        "series": {"load_shed_mw": _band(short_hist), "operating_margin_percent": _band(margin_hist), "storage_state_of_charge_mwh": _band(soc_hist)},
        "summary": {
            "loss_of_load_hours": _stat(lol_hours, 2), "expected_unserved_energy_mwh": _stat(eue, 1),
            "probability_of_any_load_shed": round(float((lol_hours > 0).mean()), 3),
            "installed_dispatchable_mw": round(unit_cap * p.units, 1),
        },
        "headline": {"label": "Expected loss-of-load hours in the horizon", "value": round(float(lol_hours.mean()), 2), "unit": "h"},
        "units": "MW and MWh of a fictional power system",
        "zero_based": False,
    }


# --------------------------------------------------------------------------- 6. Frequency response (system dynamics)
class FrequencyResponseParams(BaseModel):
    seconds: int = Field(60, ge=20, le=120, title="Horizon (seconds)")
    system_load_gw: float = Field(30, ge=5, le=100, title="System load (GW, fictional system)")
    loss_gw: float = Field(1.2, ge=0.1, le=5, title="Sudden loss of generation (GW)")
    inertia_h: float = Field(4.0, ge=1, le=8, title="System inertia constant H (seconds)")
    load_damping: float = Field(1.5, ge=0, le=3, title="Load damping (% load change per % frequency change)")
    governor_response: float = Field(0.5, ge=0, le=1, title="Share of online generation providing governor response")
    governor_time: float = Field(6, ge=1, le=20, title="Governor response time constant (s)")
    fast_frequency_gw: float = Field(0.0, ge=0, le=3, title="Fast frequency response from inverters/batteries (GW)")


def frequency_response(p: FrequencyResponseParams, seed: int) -> dict[str, Any]:
    """Aggregate swing equation of a fictional interconnection after a generator trip (deterministic).

    df/dt = f0 / (2 H S) * (dP_response - dP_loss - D * df). Governor response follows a first-order lag scaled by
    the share of generation providing it (5% droop); fast frequency response ramps in within 0.5 s once frequency
    falls below 59.9 Hz.
    """
    f0, dt = 60.0, 0.02
    S = p.system_load_gw
    droop_gain = p.governor_response * S / (0.05 * f0)   # GW per Hz from a 5% droop on participating generation
    steps = int(p.seconds / dt)
    df, gov, ffr = 0.0, 0.0, 0.0
    t_out, f_out, gov_out, ffr_out = [], [], [], []
    nadir, rocof_max = f0, 0.0
    triggered = False
    for i in range(steps):
        t = i * dt
        loss = p.loss_gw if t >= 1.0 else 0.0
        gov += (droop_gain * -df - gov) / p.governor_time * dt
        if f0 + df < 59.9:
            triggered = True
        if triggered:
            ffr = min(p.fast_frequency_gw, ffr + p.fast_frequency_gw * dt / 0.5)
        damping = p.load_damping / 100 * S * (df / f0) * 100
        rocof = f0 / (2 * p.inertia_h * S) * (gov + ffr - loss - damping)
        df += rocof * dt
        nadir = min(nadir, f0 + df)
        rocof_max = max(rocof_max, abs(rocof)) if t >= 1.0 else rocof_max
        if i % int(0.2 / dt) == 0:
            t_out.append(round(t, 1)); f_out.append(round(f0 + df, 4)); gov_out.append(round(gov, 3)); ffr_out.append(round(ffr, 3))
    settling = round(f0 + df, 4)
    return {
        "time": t_out, "time_label": "Seconds",
        "series": {"frequency_hz": {"mean": f_out}, "governor_response_gw": {"mean": gov_out}, "fast_frequency_response_gw": {"mean": ffr_out}},
        "summary": {"frequency_nadir_hz": round(nadir, 4), "initial_rate_of_change_hz_per_s": round(rocof_max, 4), "settling_frequency_hz": settling,
                    "under_frequency_load_shedding_threshold_reached": bool(nadir < 59.3)},
        "headline": {"label": "Frequency nadir", "value": round(nadir, 3), "unit": "Hz"},
        "units": "Hz and GW of a fictional interconnection",
        "deterministic": True, "zero_based": False,
    }


# --------------------------------------------------------------------------- 7. Storage peak shaving (deterministic dispatch)
class StoragePeakShavingParams(BaseModel):
    days: int = Field(3, ge=1, le=7, title="Days simulated")
    peak_load_mw: float = Field(500, ge=100, le=2000, title="Peak load (MW, fictional utility)")
    solar_mw: float = Field(250, ge=0, le=1500, title="Solar capacity (MW)")
    storage_mw: float = Field(100, ge=0, le=600, title="Battery power (MW)")
    storage_hours: float = Field(4, ge=1, le=8, title="Battery duration (hours)")
    round_trip_efficiency: float = Field(0.85, ge=0.6, le=0.95, title="Round-trip efficiency")
    cloudiness: float = Field(0.2, ge=0, le=0.9, title="Average cloudiness (0 clear - 0.9 overcast)")


def storage_peak_shaving(p: StoragePeakShavingParams, seed: int) -> dict[str, Any]:
    """A battery charges from midday solar and discharges against the evening net-load peak of a fictional utility."""
    rng = np.random.default_rng(seed)
    T = p.days * 24
    hour = np.arange(T)
    load = p.peak_load_mw * (0.62 + 0.25 * np.exp(-((hour % 24 - 18.5) ** 2) / 8) + 0.10 * np.exp(-((hour % 24 - 8) ** 2) / 6))
    clouds = np.clip(rng.normal(p.cloudiness, 0.15, size=p.days), 0, 0.95).repeat(24)
    solar = p.solar_mw * np.clip(np.sin((hour % 24 - 6) / 12 * np.pi), 0, None) * (1 - clouds)
    net = load - solar
    energy_cap = p.storage_mw * p.storage_hours
    soc = 0.5 * energy_cap
    after, soc_out, batt = [], [], []
    for d in range(p.days):
        day = net[d * 24:(d + 1) * 24]
        # Daily threshold: the level that the available energy can shave the peak down to (simple bisection).
        lo, hi = float(day.min()), float(day.max())
        for _ in range(30):
            mid = (lo + hi) / 2
            need = np.clip(day - mid, 0, p.storage_mw).sum()
            lo, hi = (mid, hi) if need > energy_cap * 0.95 else (lo, mid)
        threshold = hi
        valley = float(np.percentile(day, 35))
        for h in range(24):
            v = day[h]
            if v > threshold:
                out = min(v - threshold, p.storage_mw, soc)
                soc -= out
                batt.append(round(out, 2)); after.append(round(v - out, 2))
            elif v < valley:
                inp = min(p.storage_mw, (energy_cap - soc) / math.sqrt(p.round_trip_efficiency), valley - v + p.storage_mw * 0.5)
                soc += inp * math.sqrt(p.round_trip_efficiency) * math.sqrt(p.round_trip_efficiency)
                batt.append(round(-inp, 2)); after.append(round(v + inp, 2))
            else:
                batt.append(0.0); after.append(round(v, 2))
            soc_out.append(round(soc, 2))
    peak_before, peak_after = float(net.max()), float(max(after))
    reduction = (peak_before - peak_after) / peak_before * 100 if peak_before > 0 else 0.0
    return {
        "time": hour.tolist(), "time_label": "Hour",
        "series": {"net_load_before_storage_mw": {"mean": np.round(net, 2).tolist()}, "net_load_after_storage_mw": {"mean": after},
                   "battery_output_mw": {"mean": batt}, "battery_state_of_charge_mwh": {"mean": soc_out}},
        "summary": {"peak_net_load_before_mw": round(peak_before, 1), "peak_net_load_after_mw": round(peak_after, 1),
                    "peak_reduction_percent": round(reduction, 1), "battery_energy_capacity_mwh": round(energy_cap, 1)},
        "headline": {"label": "Reduction in peak net load", "value": round(reduction, 1), "unit": "%"},
        "units": "MW and MWh of a fictional utility",
        "deterministic": True, "zero_based": False,
    }


MODELS: dict[str, tuple[type[BaseModel], Any]] = {
    "supply-disruption": (SupplyDisruptionParams, supply_disruption),
    "inventory-dynamics": (InventoryDynamicsParams, inventory_dynamics),
    "network-redundancy": (NetworkRedundancyParams, network_redundancy),
    "recovery-queue": (RecoveryQueueParams, recovery_queue),
    "resource-adequacy": (ResourceAdequacyParams, resource_adequacy),
    "frequency-response": (FrequencyResponseParams, frequency_response),
    "storage-peak-shaving": (StoragePeakShavingParams, storage_peak_shaving),
}
# Parameters that are defensive levers (highlighted in the UI and varied by the sensitivity analysis).
LEVERS = {
    "supply-disruption": ["reserve_days", "diversified_share", "spare_capacity", "recovery_planning", "capacity_margin"],
    "inventory-dynamics": ["supply_line_weight", "adjustment_time", "desired_cover_days", "delivery_delay"],
    "network-redundancy": ["redundancy"],
    "recovery-queue": ["surge_crews", "workforce_availability", "crews"],
    "resource-adequacy": ["reserve_margin", "weatherization", "storage_mw", "storage_hours", "demand_response"],
    "frequency-response": ["inertia_h", "governor_response", "fast_frequency_gw"],
    "storage-peak-shaving": ["storage_mw", "storage_hours", "round_trip_efficiency"],
}


def parameter_schema(slug: str) -> list[dict[str, Any]]:
    cls, _ = MODELS[slug]
    out = []
    for name, f in cls.model_fields.items():
        meta = {type(x).__name__: x for x in f.metadata}
        lo = getattr(meta.get("Ge"), "ge", None)
        hi = getattr(meta.get("Le"), "le", None)
        is_int = f.annotation is int
        out.append({"name": name, "title": f.title or name, "type": "integer" if is_int else "number", "default": f.default,
                    "min": lo, "max": hi, "step": 1 if is_int else (0.01 if (hi is not None and hi <= 1) else 0.5),
                    "lever": name in LEVERS.get(slug, [])})
    return out


def run_model(slug: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    if slug not in MODELS:
        raise KeyError(slug)
    cls, fn = MODELS[slug]
    p = cls(**params)
    result = fn(p, int(seed))
    result.update({"model": slug, "seed": int(seed), "params": p.model_dump(), "synthetic": True,
                   "notice": "Synthetic, illustrative simulation on a fictional system. Not a prediction about any real facility, company or supply chain."})
    return result


def _headline_number(result: dict[str, Any]) -> float | None:
    return result["headline"]["value"]


def sensitivity(slug: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    """One-at-a-time sensitivity of the headline result to each defensive lever (low / base / high)."""
    cls, _ = MODELS[slug]
    base_params = cls(**params)
    light = {"runs": 120, "trials": 60, "replications": 12}
    def run(overrides: dict[str, Any]) -> float | None:
        merged = base_params.model_dump() | {k: v for k, v in light.items() if k in cls.model_fields} | overrides
        return _headline_number(run_model(slug, merged, seed))
    base_value = run({})
    rows = []
    for field in parameter_schema(slug):
        if not field["lever"]:
            continue
        name, lo, hi = field["name"], field["min"], field["max"]
        cur = getattr(base_params, name)
        span = (hi - lo) * 0.25
        low_v, high_v = max(lo, cur - span), min(hi, cur + span)
        if field["type"] == "integer":
            low_v, high_v = int(round(low_v)), int(round(high_v))
        rows.append({"parameter": name, "title": field["title"], "low_setting": round(low_v, 3), "high_setting": round(high_v, 3),
                     "low_result": run({name: low_v}), "high_result": run({name: high_v})})
    rows.sort(key=lambda r: -abs((r["high_result"] or 0) - (r["low_result"] or 0)))
    return {"model": slug, "seed": seed, "base_result": base_value, "rows": rows, "synthetic": True,
            "method": "One-at-a-time: each defensive lever is moved a quarter of its allowed range down and up while everything else stays at your settings."}
