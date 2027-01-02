"""Every kind of house at one tree, every float of its walk, batch, steady house, valve figures, learners, set-up and plan.

    python3 p3_houses.py <tree> <out.jsonl> [--plan] [--only REGEX] [--parts a,b]      then   python3 p3_compare.py a.jsonl b.jsonl

Groups are built by the zone editor (`zone_answers.build_groups`), on a one-zone and on a two-storey house, and written out
by hand with stated masses and neighbours. Each with and without a valve, a small and a large tank, a slab fed direct, a wood
tank, hot water, learned emitter strengths, a learned house loss and learned ratios. Group: r13-one-engine-end."""
import inspect
import json
import logging
import re
import sys
import zlib
from dataclasses import fields, is_dataclass, replace
from datetime import datetime, timezone

from lib import use

tree, out = sys.argv[1:3]
label = use(tree)
logging.disable(logging.CRITICAL)
import numpy as np  # noqa: E402
from heatpump_optimizer import (const as c, emitter_learning as el, emitters as em, optimizer as om, sysid, topology,  # noqa: E402
                                valve_store as vs, zone_answers as za, zone_learning as zl, fabric_learning as fl)
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries  # noqa: E402
from profiles import solve_inputs  # noqa: E402

PARTS = sys.argv[sys.argv.index("--parts") + 1].split(",") if "--parts" in sys.argv else None
PLAN, ONLY = "--plan" in sys.argv, (sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else "")
N = 24
ROOMS = ["sensor.a", "sensor.b", "sensor.c"]
A = za.ZoneAnswer
EDITOR = {
    "1 zone floor": [A("All", ("sensor.a",), "slab", 110.0)],
    "1 zone radiators": [A("All", ("sensor.a",), "direct", 110.0)],
    "floor+radiators": [A("Down", ("sensor.a",), "slab", 60.0), A("Up", ("sensor.b",), "direct", 50.0, 1.4)],
    "floor+radiators+none": [A("Down", ("sensor.a",), "slab", 60.0), A("Up", ("sensor.b",), "direct", 50.0, 1.4, 20.0, 18.0), A("Cellar", ("sensor.c",), "none", 30.0, 0.6, 12.0)],
    "none+radiators": [A("Cellar", ("sensor.c",), "none", 30.0, 0.6, 12.0), A("Up", ("sensor.b",), "direct", 50.0)],
    "radiators x3, own nights": [A("a", ("sensor.a",), "direct", 30.0, 1.0, 21.0, 17.0), A("b", ("sensor.b",), "direct", 50.0, 1.4, 22.0, 19.5), A("c", ("sensor.c",), "direct", 40.0)],
    "floors x2": [A("a", ("sensor.a",), "slab", 60.0), A("b", ("sensor.b",), "slab", 50.0)],
}


def stated(k, kinds, adj="one"):
    groups = []
    for i in range(k):
        slab = kinds[i] == "slab"
        peers = [[f"g{(i + 1) % k}", 0.1 + 0.05 * i]] if k > 1 and (adj == "both" or i == 0) else []
        if k == 2 and adj == "both":
            peers = [[f"g{1 - i}", 0.1 + 0.1 * i]]
        groups.append({
            "group_id": f"g{i}", "label": f"g{i}", "rooms": [ROOMS[i]], "thermal_mass_kwh_per_k": 2.0 + i, "ua_share": 1.0 + 0.5 * i,
            "emitter_share": 0.0 if kinds[i] == "none" else 1.0 + 0.3 * i, "emitter_kind": "slab" if slab else "direct", "slab_mass_kwh_per_k": 4.0 if slab else 0.0,
            "slab_transfer_kw_per_k": 0.4 if slab else 0.0, "solar_share": 1.0 + i, "area_share": 1.0 + 0.2 * i, "exposure_factor": 1.0 - 0.3 * i, "adjacency": peers,
            "sensor_entity": ROOMS[i]})
    return groups


STATED = {
    "stated slab+direct": stated(2, ("slab", "direct")), "stated slab+direct, both sides": stated(2, ("slab", "direct"), "both"),
    "stated x3 one unheated": stated(3, ("direct", "slab", "none"), "both"), "stated x1": stated(1, ("direct",)),
}
TWO = {"two_zone_mode": "on", "upper_floor_heat_loss": 0.10, "lower_floor_heat_loss": 0.12, "lower_floor_temp_entity": "sensor.low"}


def kinds(**z):
    return {"zone_emitters": {zone: [{"kind": k} for k in ks] for zone, ks in z.items()},
            "upper_floor_emitter": next(iter(z.values()))[0], "lower_floor_emitter": list(z.values())[-1][0]}


PLAIN = {
    "one zone, as set up": {}, "one zone floor": kinds(house=["floor"]), "one zone radiators": kinds(house=["radiators"]),
    "one zone both": kinds(house=["floor", "radiators"]),
    "two floors, as set up": TWO, "two floors rad/floor": {**TWO, **kinds(upper=["radiators"], lower=["floor"])},
    "two floors both/both": {**TWO, **kinds(upper=["floor", "radiators"], lower=["floor", "radiators"])},
    "two floors floor/rad": {**TWO, **kinds(upper=["floor"], lower=["radiators"])},
    "two floors rad/rad": {**TWO, **kinds(upper=["radiators"], lower=["radiators"])},
}
VALVES = {
    "no valve": {"buffer_tank_volume": 35.0}, "manual 35": {"mixing_valve_mode": "manual", "buffer_tank_volume": 35.0},
    "manual 300": {"mixing_valve_mode": "manual", "buffer_tank_volume": 300.0},
    "write 300": {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_write_target_kind": "room", "buffer_tank_volume": 300.0},
    "direct slab 300": {"mixing_valve_mode": "manual", "buffer_tank_volume": 300.0, "topology_layout": c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB},
    "wood 300": {"mixing_valve_mode": "manual", "buffer_tank_volume": 300.0, "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0},
}
LEARNT = {"new": {}, "learnt": {"scale": 1.3, "strength": 0.6}}


def houses():
    base = {"indoor_temp_entity": "sensor.room", "room_temperature_entities": ROOMS, "heat_pump_max_electrical_power": 3.0, "heat_pump_cop_nominal": 4.0}
    for vname, valve in VALVES.items():
        for dhw in (False, True):
            rows = [(name, {**base, **valve, **cfg, "dhw_enabled": dhw}, None) for name, cfg in PLAIN.items()]
            for hname, house in (("1z", {}), ("2f", TWO)):
                rows += [(f"{hname} editor {name}", {**base, **valve, **house, "dhw_enabled": dhw}, answers) for name, answers in EDITOR.items()]
                rows += [(f"{hname} {name}", {**base, **valve, **house, "dhw_enabled": dhw, "zone_groups": groups}, None) for name, groups in STATED.items()]
            for name, cfg, answers in rows:
                at = f"{name} | {vname} | {'dhw' if dhw else 'dry'}"
                if answers is not None:
                    try:
                        cfg = {**cfg, "zone_groups": za.build_groups(answers, cfg, ThermalParameters.from_config(cfg))}
                    except ValueError as err:
                        yield at, None, str(err)
                        continue
                for lname, learnt in LEARNT.items():
                    yield f"{at} | {lname}", cfg, learnt


def flat(value):
    if is_dataclass(value) and not isinstance(value, type):
        return {f.name: flat(getattr(value, f.name)) for f in fields(value) if not any(w in f.name for w in ("solve_ms", "elapsed", "duration", "seconds", "wall"))}
    if hasattr(value, "_asdict"):
        return {k: flat(v) for k, v in value._asdict().items()}
    if isinstance(value, dict):
        return {str(k): flat(v) for k, v in value.items()}
    if isinstance(value, (set, frozenset)):
        return [flat(v) for v in sorted(value, key=repr)]
    if isinstance(value, (list, tuple)):
        return [flat(v) for v in value]
    if isinstance(value, np.ndarray):
        return [flat(v) for v in value.tolist()]
    if isinstance(value, (float, np.floating)):
        return float(value).hex()
    return value if isinstance(value, (int, str, bool, type(None))) else repr(value)[:80]


def params_of(cfg, learnt):
    p = ThermalParameters.from_config(cfg)
    k = len(p.zones)
    if learnt:
        ids = [s.zone_id for s in el.zone_specs(p)]
        ratios = {"zone_loss_ratios": tuple((1.0, 0.7, 1.4)[:k])} if p.nzone_active else {"lower_floor_loss_ratio": 0.7} if k > 1 else {}
        p = replace(p, house_heat_loss_scale=learnt["scale"], emitter_evidence=1.0,
                    emitter_output=tuple((z, learnt["strength"] + 0.2 * i) for i, z in enumerate(ids)), **ratios)
    return p


def parts(name, cfg, learnt):
    rng = np.random.default_rng(zlib.crc32(name.split(" | ")[0].encode()))
    p = params_of(cfg, learnt)
    model, k = ThermalModel(p), len(p.zones)
    start = ThermalState(room_temperature=20.4, slab_temperature=23.0, upper_floor_temperature=20.6, lower_floor_temperature=20.2, buffer_tank_temperature=38.0,
                         outdoor_temperature=-6.0, wood_tank_temperature=45.0 if p.two_tank_modelled else None,
                         **({"zone_temperatures": (20.4, 20.9, 14.0)[:k], "zone_slab_temperatures": (23.0, 24.0, 14.0)[:k]} if p.nzone_active else {}))
    o, w, r, s = rng.uniform(-12, 6, N), rng.uniform(0, 8, N) * (rng.random(N) < 0.7), rng.uniform(0, 2, N) * (rng.random(N) < 0.3), rng.uniform(0, 400, N) * (np.arange(N) % 24 > 12)
    free, power = rng.uniform(0, 2, N) * (rng.random(N) < 0.3), rng.uniform(0, 3, (3, N)) * (rng.random((3, N)) < 0.7)
    room_heat = rng.uniform(0, 0.5, (N, k))

    def walk(source=None):
        state, got = start, []
        for i in range(N):
            state = model.simulate_step(state, float(power[0, i]), float(o[i]), float(w[i]), float(r[i]), float(s[i]), 0.5, float(free[i]), hour_of_day=i * 0.5,
                                        source=source, room_heat_kw=tuple(room_heat[i].tolist()) if i % 3 == 0 else None, measured_heat_kw=4.0 if i == 7 else None)
            got.append(state)
        return got

    weather = WeatherSeries(outdoor_temps=o, wind_speeds=w, precipitation=r, solar_radiation=s, external_heat_kw=free, room_heat_kw=room_heat)
    valved, sky = p.mixing_valve_mode != "none", (-6.0, 3.0, 0.0, 120.0)
    got = {"params": lambda: [p.zone_loss_bases, p.zone_heat_losses, p.house_heat_loss_base, em.zone_conductances(p), em.emitter_ends(p) if not p.nzone_active else None],
           "step": walk, "batch": lambda: model.simulate_trajectory_batch(start, power, weather, dt_hours=0.5),
           "held": lambda: [sysid._held_equilibrium(model, t, x) for t, x in ((20.0, -10.0), (21.3, 2.0))],
           "specs": lambda: el.zone_specs(p)}
    if valved:
        got["top"] = lambda: [vs._settled_groups(model, start, sky, vs._valve_draw_circuits(model, start, *sky[:3]), level) for level in (18.0, 27.0, 40.0, 60.0)]
        got["valve"] = lambda: [vs.valve_top_equilibrium(model, start, x, 3.0, 0.0, 120.0) for x in (-15.0, 5.0)]
    if valved and not p.two_tank_modelled and not p.slab_fed_direct:
        got["capped"] = lambda: walk(vs.SourceStep(1.0, None, 5.0))

    def learn():
        lr = el.EmitterLearner()
        for i in range(160):
            rooms = tuple((18.0 if (i // 48) % 2 else 21.0) - 0.5 * j for j in range(k))
            lr.observe(p, el.make_sample(p, i * 0.5, tank_c=42.0, outlet_c=38.0, rooms_c=rooms, outdoor_c=-2.0, pump_heat_kw=3.0 + 0.5 * (i % 3), pump_on=True,
                                         has_heat_meter=True, has_outlet=True, separable=(False,) * k))
        return [lr.in_use(p), lr.as_dict()]

    def splits():
        entry = EntryConfig.from_mapping(cfg)
        zones = zl.split_zones(p, entry)
        dark = replace(start, solar_radiation=0.0)
        open_ = zl.measurable(zones, p, dark) if "params" in inspect.signature(zl.measurable).parameters else zl.measurable(zones, dark)
        seen = model.simulate_step(dark, 0.0, -6.0, 0.0, 0.0, 0.0, 1.0)
        observed = replace(seen, lower_floor_temperature=seen.lower_floor_temperature - 0.2, **({"zone_temperatures": tuple(t - 0.2 for t in seen.zone_temperatures)} if p.nzone_active else {}))
        quarter = zl.quarter_zones(open_, p, dark)
        folded = list(zl.fold_splits(open_, {}, p.house_heat_loss_scale, *((p,) if "params" in inspect.signature(zl.fold_splits).parameters else ()), dark, observed, seen, 1.0))
        return [[z.zone_id for z in zones], [z.base_u for z in zones], [z.zone_id for z in quarter], folded, zl.saved_splits(p, {}), fl.heat_loss_anchors(p, entry, False, 0.9)]

    got.update(learn=learn, splits=splits, setup=lambda: topology.describe_setup(cfg), plant=lambda: {k: v for k, v in flat(sysid.HousePlant.of_params(p)).items() if k != "pump"})
    if PLAN:
        steps = 24
        hours = np.arange(steps)
        price = 1.0 + 1.2 * np.exp(-((hours % 24 - 8.0) / 1.5) ** 2) + 1.6 * np.exp(-((hours % 24 - 18.5) / 2.0) ** 2)
        opt = om.HeatPumpOptimizer(model, replace(om.OptimizationConfig.from_mapping(cfg), horizon_hours=24, time_step_minutes=60))
        got["plan"] = lambda: opt.optimize(inputs=solve_inputs(
            initial_state=start, prices=price, outdoor_temps=-4.0 + 4.0 * np.cos((hours - 15.0) * np.pi / 12.0), wind_speeds=w[:steps], precipitation=np.zeros(steps),
            solar_radiation=np.maximum(0.0, 200.0 * np.cos((hours - 12.5) * np.pi / 8.0)) * (abs(hours - 12.5) < 4.0), start_time=datetime(2026, 1, 13, 0, 0, tzinfo=timezone.utc)))
    row = {}
    for part, run in got.items():
        if PARTS and part not in PARTS:
            continue
        try:
            row[part] = flat(run())
        except Exception as err:  # noqa: BLE001
            row[part] = f"RAISED {type(err).__name__}: {err}"[:200]
    return row


if __name__ == "__main__":
    with open(out, "w") as sink:
        for name, cfg, learnt in houses():
            if not re.search(ONLY, name):
                continue
            sink.write(json.dumps([name, f"REFUSED {learnt}" if cfg is None else parts(name, cfg, learnt)]) + "\n")
            sink.flush()
    print(label, "done")
