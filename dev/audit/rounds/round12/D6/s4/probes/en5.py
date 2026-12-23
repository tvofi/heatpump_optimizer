"""Measures, per false row of D6 en5, whether the card shows the text while the executed fact contradicts it.

Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s4/probes/en5.py
Expected: 27 PROBE lines; arm=false misleads=1 on 12, arm=control misleads=0 on 15.
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce, Linux x86_64, 4 cores.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import datetime as dt
import json
import subprocess
import sys
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, "custom_components")
from homeassistant.config_entries import ConfigEntryState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

import heatpump_optimizer as integration  # noqa: E402
from heatpump_optimizer import price_tiles, services, topology, whatif  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _sim_dhw_low  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from heatpump_optimizer.optimizer import (  # noqa: E402
    ForecastSeries, HeatPumpOptimizer, OptimizationConfig, SolveInputs)
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
from heatpump_optimizer.wood_fuel import simulate_wood_slots  # noqa: E402

START = dt.datetime(2026, 1, 5, 0, 0)
N, DT = 96, 0.25
PEAKY = np.array([0.3 if i < 24 else (3.0 if 28 <= i < 40 or 68 <= i < 84 else 1.4) for i in range(N)])
FLAT = np.full(N, 1.5)


def inputs(prices, outdoor=0.0, wood=None, held=False):
    return SolveInputs(state=ThermalState(), start_time=START, held_start=held,
                       forecast=ForecastSeries(prices=prices, outdoor_temps=np.full(N, outdoor),
                                               external_heat_kw=wood))


def optimizer(params, config):
    return HeatPumpOptimizer(ThermalModel(params), config)


def money(prices, delta_c, wood_sek_of=None, wood=None, held_pair=False):
    """One what-if of a comfort change (and a wood burn) through production: the two figure paths."""
    params = ThermalParameters.from_config({"wood_furnace_enabled": True})
    config = OptimizationConfig()
    sconf, sparams = whatif.scratch_copies(
        config, params, {"comfort_temp_day": config.comfort_temp_day + delta_c,
                         "comfort_temp_night": config.comfort_temp_night + delta_c})
    live_o, sim_o = optimizer(params, config), optimizer(sparams, sconf)
    live_i = inputs(prices)
    wood_kw, wood_sek = None, 0.0
    if wood is not None:
        liters, price = wood
        slot = {"start": START.isoformat(), "end": (START + dt.timedelta(hours=4)).isoformat(), "liters": liters}
        err, wood_kw, wood_sek = simulate_wood_slots(
            {"wood_slots": [slot]}, {"wood_type": "birch", "wood_packing": "packed",
                                     "wood_price_sek_m3": price, "wood_furnace_efficiency": 75.0},
            N, DT, START)
        assert err is None, err
        wood_kw = np.asarray(wood_kw, dtype=float)
    sim_i = inputs(prices, wood=wood_kw)
    sim = sim_o.optimize(inputs=sim_i)
    days = whatif.schedule_days(live_o.reference_day(live_i), sim_o.reference_day(sim_i))
    realised = price_tiles.realised_price(sim, DT)
    mean = float(np.mean(prices))
    if wood_sek_of is not None:  # size the burn's cost from the two prices the figure is made at
        wood_sek = wood_sek_of(-(days[1] - days[0]), mean, realised)
    figure = {} if days is None else price_tiles.schedule_figure(*days, mean, wood_sek, 24.0, realised)
    pair = None
    if held_pair:  # for a burn asked alone: comfort unchanged, so this is the card's own figure
        a = optimizer(params, config).optimize(inputs=inputs(prices, held=True))
        b = optimizer(sparams, sconf).optimize(inputs=inputs(prices, wood=wood_kw, held=True))
        pair = price_tiles.monthly_deltas(a, b, wood_sek, 24.0, (a, b))["monthly_steady_cost_delta"]
    return figure, realised, mean, wood_sek, pair


jobs, post = [], {}


def job(key, arm, kind, judge, **payload):
    jid = f"{key}|{arm}"
    jobs.append({"id": jid, "kind": kind, **payload})
    post[jid] = judge


def add_money():
    both = lambda f: (f["monthly_steady_cost_delta"], f["monthly_steady_cost_delta_shifted"])
    # cheaper: the burn costs between the saving's two prices, so the ends differ in sign
    mid = lambda d, m, s: d * (m + s) / 2
    for arm, of in (("false", mid), ("control", None)):
        f, r, m, w, _ = money(PEAKY, -1.0, of)
        a, b = both(f)
        job("whatif.cheaper_per_month", arm, "summary", lambda t, a=a, b=b, w=w: (
            int("less per month" in t and max(a, b) > 0),
            f"ends={a},{b} wood_sek={w:.2f} card='{t.split(' than')[0]}'"), result=f)
    for arm in ("false", "control"):
        if arm == "false":
            f, r, m, w, _ = money(PEAKY, -1.0, lambda d, m, s: d * m)
            a, b = both(f)
        else:
            res = optimizer(ThermalParameters.from_config({}), OptimizationConfig()).optimize(
                inputs=inputs(PEAKY, held=True))
            f = price_tiles.monthly_deltas(res, res, 0.0, 24.0, (res, res))
            a = b = f["monthly_steady_cost_delta"]
        job("whatif.same_cost", arm, "summary", lambda t, a=a, b=b: (
            int("About the same cost" in t and max(abs(a), abs(b)) >= 0.5),
            f"ends={a},{b} card='{t.split(' as the')[0]}'"), result=f)
    # dearer: the schedule figure counts the burn's price and not its heat. The burn's own money is
    # production's figure for the same burn asked alone (the held-start pair, heat included).
    for arm, change, burn in (("false", 0.1, (10.0, 100.0)), ("control", 1.0, None)):
        f, r, m, w, _ = money(PEAKY, change, wood=burn)
        a, b = both(f)
        alone = money(PEAKY, 0.0, wood=burn, held_pair=True)[4] if burn else 0.0
        schedule = money(PEAKY, change)[0]["monthly_steady_cost_delta"]
        job("whatif.dearer_per_month", arm, "summary", lambda t, a=a, b=b, w=w, x=alone, c=schedule: (
            int("more per month" in t and c + x < 0),
            f"card='{t.split(' than')[0]}' ends={a},{b} schedule_part={c} same_burn_asked_alone={x} wood_sek={w:.2f}"),
            result=f)
    for arm, prices in (("false", PEAKY), ("control", FLAT)):
        f, r, m, w, _ = money(prices, -1.0)
        a, b = both(f)
        job("whatif.basis_schedule", arm, "summary", lambda t, a=a, b=b, r=r, m=m: (
            int("day's average weather and price" in t and abs(r - m) > 0.005 and round(abs(a)) != round(abs(b))),
            f"mean_price={m:.3f} plan_price={r:.3f} ends={a},{b} card='{t.split(' than')[0]}'"), result=f)


def add_dhw_and_plan():
    for arm, on in (("false", False), ("control", True)):
        res = optimizer(ThermalParameters.from_config({"dhw_enabled": on}),
                        OptimizationConfig()).optimize(inputs=inputs(PEAKY))
        low = _sim_dhw_low(res)
        job("whatif.min_dhw_temp", arm, "summary", lambda t, low=low, on=on: (
            int("Lowest tank temperature" in t and low is None),
            f"dhw_enabled={on} backend_min_dhw={low} card='{t}'"),
            result={"min_dhw_temperature": low, "baseline_min_dhw_temperature": low})
    for arm, outdoor in (("false", 25.0), ("control", -10.0)):
        res = optimizer(ThermalParameters.from_config({"dhw_enabled": False}),
                        OptimizationConfig()).optimize(inputs=inputs(PEAKY, outdoor=outdoor))
        fc = [{"t": (START + dt.timedelta(hours=i * DT)).isoformat() + "Z", "space_power": float(p),
               "price": float(PEAKY[i])} for i, p in enumerate(res.power_schedule)]
        kwh = sum(res.power_schedule) * DT
        job("stats.no_plan_to_compare", arm, "delta", lambda t, n=len(fc), k=kwh: (
            int("No plan data" in t and n > 0), f"plan_points={n} planned_kwh={k:.2f} card='{t}'"), forecast=fc)


def wood_step(config, field):
    m = ThermalModel(ThermalParameters.from_config(config))
    t = [getattr(m.simulate_step(ThermalState(), 0.0, 0.0, external_heat_kw=e, dt_hours=1.0), field) for e in (0.0, 8.0)]
    return m.params, round(t[1] - t[0], 2)


def add_wood():
    base = {"wood_furnace_enabled": True, "buffer_tank_volume": 500, "dhw_enabled": True}
    for arm, mode in (("false", "none"), ("control", "manual")):
        cfg = {**base, "mixing_valve_mode": mode}
        _, gain = wood_step(cfg, "buffer_tank_temperature")
        job("setup.wood_caption", arm, "svg", lambda t, g=gain, mode=mode: (
            int("into the heat-pump tank" in " ".join(t.split()) and g <= 0.0),
            f"valve={mode} buffer_rise_from_8kW_wood={g}K caption_shown={'into the heat-pump tank' in t}"),
            topo=topology.describe_setup(cfg))
    for arm, cfg, field in (
            ("false", {**base, "mixing_valve_mode": "manual", "dhw_combi_tank_enabled": True}, "buffer_tank_temperature"),
            ("control", {**base, "mixing_valve_mode": "none"}, "dhw_temperature")):
        p, gain = wood_step(cfg, field)
        job("setup.dhw_coil_none_why", arm, "svg", lambda t, g=gain, c=p.combi_tank_active, f=field: (
            int("wood heat only" in t and g > 0.0),
            f"combi={c} hot_water_store({f})_rise_from_8kW_wood={g}K caption_shown={'wood heat only' in t}"),
            topo=topology.describe_setup(cfg))


def add_setup():
    for key, field in (("setup.assign_hint", "hint"), ("setup.click_to_assign_title", "title")):
        for arm, admin in (("false", False), ("control", True)):
            word = "Click any sensor to assign" if field == "hint" else "click to assign"
            job(key, arm, "hint", lambda o, f=field, w=word, a=admin: (
                int(w in o[f] and not o["picker"]), f"admin={a} shown='{o[f][:45]}' picker_opened={o['picker']}"),
                admin=admin)
    for arm, deep in (("false", True), ("control", False)):
        job("setup.fold_hide", arm, "fold", lambda o, d=deep: (
            int(o["before"]["label"].startswith("Hide") and o["after"]["rows"] >= o["before"]["rows"]),
            f"via={'deep link' if d else 'fold click'} label='{o['before']['label']}' rows {o['before']['rows']}->{o['after']['rows']}"),
            deeplink=deep)


class Hass:
    """The few hass members assign_entity and the update listener touch."""

    def __init__(self, entry):
        self.entry, self.reloads = entry, 0
        self.states = SimpleNamespace(get=lambda e: object())
        self.config_entries = self
        self.data = {}

    def async_entries(self, domain=None):
        return [self.entry]

    def async_entry_for_domain_unique_id(self, domain, unique_id):
        return None

    def async_update_entry(self, entry, **kw):
        entry.options = kw.get("options", entry.options)

    async def async_reload(self, entry_id):
        self.reloads += 1


def reloads(stored, payload):
    entry = SimpleNamespace(entry_id="e", domain="heatpump_optimizer", state=ConfigEntryState.LOADED,
                            data={}, options=dict(stored), unique_id=None,
                            runtime_data=SimpleNamespace(effective_config=EntryConfig.from_mapping(stored)))
    hass = Hass(entry)

    async def go():
        await services.handle_assign_entity(hass, SimpleNamespace(data=payload))
        await integration.async_update_options(hass, entry)

    asyncio.run(go())
    return hass.reloads


def add_reload():
    target, valve = "indoor_temp_entity", "mixing_valve_target_entity"
    cases = (
        ("setup.assigned_reloading", "control", target, "sensor.a", None, {"choose": "sensor.b"}),
        ("setup.cleared_reloading", "control", target, "sensor.a", None, {"choose": ""}),
        ("setup.setpoint_reloading", "control", valve, None, 20.0, {"typed": 21}),
    )
    for key, arm, slot, entity, setpoint, extra in cases:
        stored = {slot: entity}
        if setpoint is not None:
            stored["mixing_valve_target"] = setpoint

        def judge(o, s=stored):
            n = reloads(s, o["payload"])
            return int("Reloading" in o["note"] and n == 0), f"note='{o['note']}' payload={json.dumps(o['payload'])} reloads={n}"

        job(key, arm, "assign", judge, slot=slot, entity=entity, setpoint=setpoint,
            **{"typed": setpoint, **extra})


def add_rate_limited():
    for arm, answer in (("false", {}), ("control", {"min_room_temperature": 19.4})):
        owner = type("Owner", (), {})()
        held = whatif.state_for(owner)
        held.last_at, held.answer = dt_util.now(), answer
        got = asyncio.run(HeatPumpOptimizerCoordinator.async_simulate(owner, {}))
        job("whatif.rate_limited", arm, "summary", lambda t, a=answer: (
            int("previous estimate" in t and not a), f"held_answer={a} card='{t}'"), result=got)


add_money()
add_dhw_and_plan()
add_wood()
add_setup()
add_reload()
add_rate_limited()
node = subprocess.run(["node", "dev/audit/rounds/round12/D6/s4/probes/en5.mjs"], input=json.dumps(jobs),
                      capture_output=True, text=True, check=False)
if node.returncode:
    sys.exit(node.stderr[-2000:])
results = json.loads(node.stdout.strip().splitlines()[-1])
for j in jobs:
    key, arm = j["id"].split("|")
    misleads, facts = post[j["id"]](results[j["id"]])
    print(f"PROBE {key} arm={arm} misleads={misleads} {facts}")
