"""Does any cache hand one house another house's circuits? Every field of ThermalParameters is moved with the old house cached.

    python3 p6_cache.py <tree>        Group: r13-one-engine-end.

For each house and each field: the figures of the moved house with the caches warm from the old one, against the same
figures with every cache empty. Prints each difference, the number of fields that moved a figure, and DONE."""
import itertools
import logging
import sys
from dataclasses import fields, replace

from lib import use

use(sys.argv[1])
logging.disable(logging.CRITICAL)
import numpy as np  # noqa: E402
from heatpump_optimizer import emitters, mixing_valve, optimizer as om, thermal_model as tm, valve_store, zone_answers as za, zone_groups, zone_physics, zone_solver  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters, ThermalState  # noqa: E402

ROOMS = ["sensor.a", "sensor.b", "sensor.c"]
MODULES = (emitters, mixing_valve, om, tm, valve_store, zone_groups, zone_physics, zone_solver)


def empty():
    for mod in MODULES:
        for name, one in vars(mod).items():
            if hasattr(one, "cache_clear"):
                one.cache_clear()
            elif name.endswith("_CACHE") and isinstance(one, dict):
                one.clear()


def flat(x):
    if isinstance(x, np.ndarray):
        return [v.hex() if isinstance(v, float) else v for v in x.ravel().tolist()]
    if isinstance(x, (tuple, list)):
        return [flat(v) for v in x]
    return x.hex() if isinstance(x, float) else repr(x)


STATE = dict(room_temperature=20.4, slab_temperature=23.0, upper_floor_temperature=20.6, lower_floor_temperature=20.2, buffer_tank_temperature=41.0, outdoor_temperature=-4.0)


def figures(p):
    state = ThermalState(**STATE, **({"zone_temperatures": tuple(20.0 + 0.3 * i for i in range(len(p.zones))), "zone_slab_temperatures": tuple(23.0 + i for i in range(len(p.zones)))} if p.nzone_active else {}))
    out = {}
    for name, ask in {
        "circuits": lambda: valve_store.zone_circuits(p)[:],
        "draws": lambda: valve_store.zone_draws_kw(p, state, 41.0, 33.0),
        "house": lambda: emitters.house_emitters(p).circuits,
        "floors": lambda: emitters.floor_slabs(p),
        "ua": lambda: emitters.zone_conductances(p),
        "table": lambda: zone_solver.zone_table(p)[:],
        "places": lambda: valve_store._circuit_places(p, zone_groups.zone_arrays(p.zones)),
        "anchor": lambda: p.zone_heat_losses,
    }.items():
        try:
            out[name] = flat(ask())
        except Exception as err:  # noqa: BLE001
            out[name] = f"{type(err).__name__}: {err}"[:120]
    return out


def moved(name, value):
    if isinstance(value, bool):
        return [not value]
    if isinstance(value, (int, float)):
        return [type(value)(value * 1.4 + (1 if isinstance(value, int) else 0.03)), type(value)(value * 0.6)]
    if isinstance(value, str):
        return [v for v in ("none", "manual", "smart_read", "smart_write", "radiators", "floor", "fan_convectors") if v != value]
    if value is None:
        return [1.5, "floor", "radiators", True]
    if isinstance(value, tuple) and value and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in value):
        return [tuple(v * 1.3 + 0.01 for v in value), ()]
    if isinstance(value, tuple) and value:
        return [value[:-1], tuple(reversed(value))]
    return []


def house(kind, valve, learnt):
    cfg = {"indoor_temp_entity": "sensor.room", "room_temperature_entities": ROOMS, "heat_pump_max_electrical_power": 3.0, "heat_pump_cop_nominal": 4.0, "mixing_valve_mode": valve, "buffer_tank_volume": 300.0}
    if "2f" in kind:
        cfg.update({"two_zone_mode": "on", "upper_floor_heat_loss": 0.10, "lower_floor_heat_loss": 0.12})
    if "groups" in kind:
        cfg["zone_groups"] = za.build_groups([za.ZoneAnswer("a", ("sensor.a",), "slab", 50.0), za.ZoneAnswer("b", ("sensor.b",), "direct", 50.0, 1.4), za.ZoneAnswer("c", ("sensor.c",), "direct", 30.0, 1.0, 19.0)], cfg, ThermalParameters.from_config(cfg))
    p = ThermalParameters.from_config(cfg)
    if learnt:
        p = replace(p, emitter_output=tuple(0.9 + 0.2 * i for i in range(len(emitters.zone_entries(p)))), emitter_evidence=1.0)
    return p


bad = seen = alive = 0
for kind, valve, learnt in itertools.product(("1z", "2f", "1z groups", "2f groups"), ("none", "manual", "smart_write"), (False, True)):
    p = house(kind, valve, learnt)
    empty()
    before = figures(p)
    for one in fields(ThermalParameters):
        if not one.init:
            continue
        for value in moved(one.name, getattr(p, one.name)):
            try:
                q = replace(p, **{one.name: value})
            except Exception:  # noqa: BLE001
                continue
            empty()
            figures(p)
            warm = figures(q)
            empty()
            cold = figures(q)
            seen += 1
            alive += cold != before
            if warm != cold:
                bad += 1
                print(f"STALE {kind} | {valve} | learnt {learnt}: {one.name} -> {str(value)[:60]}: {[k for k in cold if cold[k] != warm[k]]}", flush=True)
print("DONE", seen, "moves,", alive, "moved a figure,", bad, "stale")
