"""Two figures a house of zone groups still takes from the one-zone or two-floor house under it.

    python3 p10_siblings.py <tree> [learned strength]        Group: r13-one-engine-end.

1. The top of a written valve's curve once the emitters are learned (valve_store._written_flow_cap): a two-storey house with
   radiators on both floors, and the same house in groups of radiators, emitters learned at that strength (0.6), and where the rooms settle.
2. The heat a house holds in the day's refusal of a shortened plan (work._day_refusal): radiators only, a 300 l store."""
import logging
import sys
from dataclasses import replace
from types import SimpleNamespace

from lib import use

name = use(sys.argv[1])
STRENGTH = float(sys.argv[2]) if len(sys.argv) > 2 else 0.6
logging.disable(logging.CRITICAL)
import numpy as np  # noqa: E402
from heatpump_optimizer import emitter_learning as el, emitters as em, optimizer as om, valve_store as vs, work, zone_answers as za  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402

A = za.ZoneAnswer
TWO = {"two_zone_mode": "on", "upper_floor_heat_loss": 0.10, "lower_floor_heat_loss": 0.12}
RADIATORS = {"zone_emitters": {"house": [{"kind": "radiators"}]}, "lower_floor_emitter": "radiators"}
WRITE = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_write_target_kind": "flow"}
BASE = {"indoor_temp_entity": "sensor.room", "room_temperature_entities": ["sensor.a", "sensor.b", "sensor.c"], "heat_pump_max_electrical_power": 5.0,
        "heat_pump_cop_nominal": 4.0, "dhw_enabled": False, "buffer_tank_volume": 300.0, "house_heat_loss_coefficient": 0.2}
BOTH = {"zone_emitters": {"upper": [{"kind": "radiators"}], "lower": [{"kind": "radiators"}]}, "upper_floor_emitter": "radiators", "lower_floor_emitter": "radiators"}
PAIR = [A("Up", ("sensor.a",), "direct", 60.0), A("Down", ("sensor.b",), "direct", 60.0)]
THREE = [A("a", ("sensor.a",), "direct", 40.0), A("b", ("sensor.b",), "direct", 40.0), A("c", ("sensor.c",), "direct", 40.0)]
FLOORS = [A("a", ("sensor.a",), "slab", 60.0), A("b", ("sensor.b",), "slab", 60.0)]


def params(cfg, groups=None, strength=None):
    if groups:
        cfg = {**cfg, "zone_groups": za.build_groups(groups, cfg, ThermalParameters.from_config(cfg))}
    p = ThermalParameters.from_config(cfg)
    if strength is not None:
        p = replace(p, emitter_evidence=1.0, emitter_output=tuple((s.zone_id, strength) for s in el.zone_specs(p)))
    return cfg, p


def settle(p, flow, outdoor):
    """Each zone's air once it rests with every circuit at ``flow``."""
    model = ThermalModel(p)
    k = len(p.zones)
    extra = {"zone_temperatures": (21.0,) * k, "zone_slab_temperatures": (24.0,) * k} if p.nzone_active else {}
    state = ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, **extra)
    ua = vs.zone_circuits(p).ua[:, 0]
    loss = vs.zone_loss(model, [0.0], [0.0])[0]
    air, _ = vs._nzone_steady(model, state, loss, outdoor, 0.0, ua, np.full(len(ua), flow))
    return [round(float(t), 2) for t in air]


def curve(p, outdoor):
    return vs.nzone_flow_set(p, vs.zone_loss(ThermalModel(p), [0.0], [0.0]), [outdoor], [21.0])[0]


print(f"=== {name}: 1. the written valve's curve at a room of 21, emitters learned at {STRENGTH} of their first figure")
for label, house, groups in (("two floors, radiators on both", {**TWO, **BOTH}, None), ("the same house in two groups of radiators", {**TWO, **BOTH}, PAIR),
                             ("the same house in three groups of radiators", {**TWO, **BOTH}, THREE), ("the same house in two groups of floor heating", TWO, FLOORS)):
    cfg, p = params({**BASE, **WRITE, **house}, groups, STRENGTH)
    rows = []
    for outdoor in (-20.0, -15.0, -10.0, -5.0, 0.0):
        flow = curve(p, outdoor)
        kept, vs._written_flow_cap = vs._written_flow_cap, lambda q: 55.0
        free = curve(p, outdoor)
        vs._written_flow_cap = kept
        named = curve(replace(p, emitter_evidence=0.0, emitter_output=()), outdoor)
        rows.append(f"{outdoor:.0f}: {flow:.1f} (under 55: {free:.1f}; before learning {named:.1f}), rooms {min(settle(p, flow, outdoor)):.1f} ({min(settle(p, free, outdoor)):.1f})")
    print(f"{label} | written {p.valve_flow_written} | cap {vs._written_flow_cap(p):.0f} | " + "; ".join(rows))

print(f"=== {name}: 2. the day's refusal, target 21, lowest 19, no sun")
for label, house, groups in (("one zone, radiators", RADIATORS, None), ("three groups of radiators", {}, THREE),
                             ("three groups of radiators beside two floors", TWO, THREE), ("two groups of floor heating", {}, FLOORS)):
    cfg, p = params({**BASE, "mixing_valve_mode": "manual", **house}, groups)
    config = replace(om.OptimizationConfig.from_mapping(cfg), target_temp=21.0, min_temp=19.0)
    steps = round(24.0 / config.dt_hours)

    def refusal(outdoor):
        inputs = SimpleNamespace(forecast=SimpleNamespace(outdoor_temps=np.full(steps, outdoor), solar_radiation=None, prices=np.ones(steps)),
                                 state=SimpleNamespace(dhw_temperature=50.0), limits=SimpleNamespace(power_caps_extra=None))
        return work._day_refusal(p, config, inputs) or "enters"

    own = sum(z.slab_mass_kwh_per_k for z in p.zones)
    asked = {t: refusal(float(t)) for t in range(-10, 21)}
    kept, em.slabs = em.slabs, lambda q: [SimpleNamespace(mass=own)]
    right = {t: refusal(float(t)) for t in range(-10, 21)}
    em.slabs = kept
    moved = [f"{t} {asked[t]} (own slabs: {right[t]})" for t in asked if asked[t] != right[t]]
    print(f"{label} | store {p.buffer_is_store} | slab counted {sum(s.mass for s in em.slabs(p)):.2f}, the zones' own {own:.2f} kWh/K | "
          f"first day left out: {next((t for t in asked if asked[t] == 'little_to_heat'), None)} C, with the own slabs {next((t for t in right if right[t] == 'little_to_heat'), None)} C | " + "; ".join(moved))
