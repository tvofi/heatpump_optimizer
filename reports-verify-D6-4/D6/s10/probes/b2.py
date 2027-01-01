"""D6-s10 b2: building, comfort, entities, heat curve, hot water, tuning and exception texts."""
import asyncio
import copy
import json
import math
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np

from probelib import check

sys.path.insert(0, "custom_components")
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    accuracy, boost, circulation, config_flow as cf, const as c, coordinator as co, dhw_schedule as ds,
    external_heat as eh, flow_lift, frost_hold as fh, heat_curve as hc, hybrid_source as hy, mixing_valve as mv,
    price_model as pm, price_tiles as pt, pump_arbiter as pa, pump_schedule as ps, quiet_windows, room_source as rs,
    services as svc, setpoint_check, snapshots, sysid, thermal_learning as tl, thermal_model as tm, valve_store as vs,
    wear, wood_fuel as wf,
)
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
B = "O/building/§/"
C = "O/comfort/§/"
E = "O/entities/§/indoor/dd/"
X = "exceptions/%s/message"
run = asyncio.run


def TP(**cfg):
    return tm.ThermalParameters.from_config(cfg)


def raised(fn):
    try:
        fn()
    except Exception as e:  # noqa: BLE001
        return e
    return None


def key_of(fn):
    return getattr(raised(fn), "translation_key", None)


# ---------------- thermal model / buffer / combi -----------------------------
VALVE = {c.CONF_MIXING_VALVE_MODE: mv.MODE_MANUAL}


def never_above(maxc):
    p = TP(**VALVE, **{c.CONF_BUFFER_TANK_VOLUME: 100, c.CONF_BUFFER_MAX_TEMP: maxc})
    t = maxc - 0.5
    for _ in range(40):
        t, _r = vs.buffer_charged(p, t, 30.0, 0.25)
    s = tm.ThermalState()
    s.buffer_tank_temperature = maxc - 0.5
    m = tm.ThermalModel(p)
    for _ in range(40):
        s = m.simulate_step(s, 10.0, 5.0)
    return t <= maxc + 1e-6 and s.buffer_tank_temperature <= maxc + 1e-6


check(B + "buffer/dd/buffer_max_temperature", "no charge step lifts the tank above the configured maximum",
      lambda: never_above(50.0) and never_above(65.0))
U = B + "buffer/dd/buffer_tank_volume"
check(U, "store only with throttling valve AND >=100 L",
      lambda: TP(**VALVE, **{c.CONF_BUFFER_TANK_VOLUME: 100}).buffer_is_store
      and not TP(**VALVE, **{c.CONF_BUFFER_TANK_VOLUME: 95}).buffer_is_store
      and not TP(**{c.CONF_BUFFER_TANK_VOLUME: 500}).buffer_is_store)
COMBI = {**VALVE, c.CONF_COMBI_STORE: c.COMBI_STORE_LAYERED, c.CONF_DHW_ENABLED: True,
         c.CONF_BUFFER_TANK_VOLUME: 60, c.CONF_DHW_TANK_VOLUME: 60}
check(U, "combi store: buffer and hot water volumes together make the tank (60+60 is a store)",
      lambda: TP(**COMBI).one_store and TP(**COMBI).buffer_is_store)
U = B + "combi/dd/combi_store"
check(U, "needs a throttling valve", lambda: not TP(**{**COMBI, c.CONF_MIXING_VALVE_MODE: mv.MODE_NONE}).one_store)
check(U, "needs >=100 L in the two parts together",
      lambda: TP(**{**COMBI, c.CONF_BUFFER_TANK_VOLUME: 50, c.CONF_DHW_TANK_VOLUME: 50}).one_store
      and not TP(**{**COMBI, c.CONF_BUFFER_TANK_VOLUME: 45, c.CONF_DHW_TANK_VOLUME: 50}).one_store)
check(U, "needs hot water on", lambda: not TP(**{**COMBI, c.CONF_DHW_ENABLED: False}).one_store)
check(U, "no wood coil heating the hot water",
      lambda: not TP(**{**COMBI, c.CONF_WOOD_FURNACE_ENABLED: True, c.CONF_DHW_WOOD_COIL_ENABLED: True,
                        c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w", c.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0,
                        c.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0}).one_store)
check(U, "layered: lower part not warmed; not-clearly-different share warms it",
      lambda: TP(**{**COMBI, c.CONF_COMBI_CHARGE_BELOW: 0.0}).dhw_charge_below == 0.0
      and TP(**{**COMBI, c.CONF_COMBI_STORE: c.COMBI_STORE_VALUES[1], c.CONF_COMBI_CHARGE_BELOW: 0.3}).dhw_charge_below > 0.0)

# ---------------- circulation -------------------------------------------------
U = B + "circulation/dd/space_circulation_pump_entity"
IDLE = dict(plan_heat_now=False, plan_heat_next=False, curve_driven=False, rails=[(21.0, 18.0)], outdoor_temp=5.0)
check(U, "paused in idle warm slots", lambda: ps.space_pump_should_run(**IDLE)[0] is False)
check(U, "runs when freezing outside", lambda: ps.space_pump_should_run(**{**IDLE, "outdoor_temp": -0.5})[0] is True)
check(U, "runs when a room is near its comfort floor",
      lambda: ps.space_pump_should_run(**{**IDLE, "rails": [(18.1, 18.0)]})[0] is True)


def tank(**extra):
    cfg = {**VALVE, c.CONF_BUFFER_TANK_VOLUME: 100, **extra}
    return ps.tank_between(TP(**cfg), cfg)


check(U, "warm-room stand needs valve and >=100 L",
      lambda: tank() and not tank(**{c.CONF_BUFFER_TANK_VOLUME: 95}) and not tank(**{c.CONF_MIXING_VALVE_MODE: mv.MODE_NONE}))
check(U, "not when the tank also makes hot water",
      lambda: not tank(**{c.CONF_COMBI_STORE: c.COMBI_STORE_LAYERED, c.CONF_DHW_ENABLED: True}))
WOOD2 = {c.CONF_WOOD_FURNACE_ENABLED: True, c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w"}
check(U, "wood tank outside two-tank layout: idle slots only", lambda: not tank(**WOOD2))
HOUSE = dict(allowed=True, top_c=23.0, target_c=21.0, outdoor_c=5.0, fired_c=-math.inf, ceiling_c=70.0)


def stop(temp, was=ps.TankStop()):
    return ps.tank_stop(ps.TankHouse(rails=[(temp, 18.0)], **HOUSE), was, NOW).holds


check(U, "stand begins at top of band and holds until a room is back at the day's target",
      lambda: stop(23.0) and not stop(22.5) and stop(21.2, ps.TankStop(True, NOW - timedelta(hours=2)))
      and not stop(20.9, ps.TankStop(True, NOW - timedelta(hours=2))))

# ---------------- fans --------------------------------------------------------
U = B + "circulation/dd/upper_fan_entity"


def still(flag, ok=True):
    from heatpump_optimizer import emitters as em
    p = TP(**{c.CONF_ZONE_EMITTERS: {"upper": [{"kind": c.EMITTER_FAN_CONVECTORS}]}, c.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0,
              c.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0})
    return em.still_fans(NS(read_bool=lambda k: NS(ok=ok, flag=flag)), p)


check(U, "off reading marks the fans still (not used for learning); unreadable means running",
      lambda: "upper" in still(False) and not still(True) and not still(False, ok=False))

# ---------------- hybrid source -----------------------------------------------
U = B + "hybrid/dd/"
HYB = {c.CONF_HYBRID_SOURCE_ENABLED: True, **VALVE, c.CONF_HYBRID_SOURCE_COST: 0.5}
F = hy.HybridFlags()
check(U + "hybrid_source_enabled", "needs a throttling valve", lambda: hy.refusal({**HYB, c.CONF_MIXING_VALVE_MODE: mv.MODE_NONE}) is not None and hy.refusal(HYB) is None)
check(U + "hybrid_source_enabled", "one tank only, no wood furnace",
      lambda: hy.refusal({**HYB, c.CONF_WOOD_FURNACE_ENABLED: True}) is not None
      and hy.refusal({**HYB, **WOOD2, c.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0, c.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0}) is not None)


def fc(cfg, cost_reading=None, avail=None):
    reader = NS(read=lambda k, **kw: cost_reading, read_bool=lambda k, **kw: avail)
    return hy.forecast(cfg, F, reader, 4, cooling=False)[0]


CE = {**HYB, c.CONF_HYBRID_SOURCE_COST_ENTITY: "sensor.cost"}
check(U + "hybrid_source_cost", "number used while no entity or entity not fresh",
      lambda: hy.cost_per_kwh(HYB) == 0.5 and hy.cost_per_kwh(CE, NS(ok=False, value=2.0)) == 0.5)
check(U + "hybrid_source_cost_entity", "fresh entity wins over the number",
      lambda: hy.cost_per_kwh(CE, NS(ok=True, value=2.0)) == 2.0)
AV = {**HYB, c.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "switch.b"}


def avail(state):
    hass = FakeHass({} if state is None else {"switch.b": FakeState(state)})
    reader = co._live_reader(NS(hass=hass, _ctx=NS(_config=EntryConfig.from_mapping(AV)))) if False else None
    from heatpump_optimizer.inputs import InputReader
    reader = InputReader(hass, EntryConfig.from_mapping(AV))
    return bool(hy.forecast(AV, F, reader, 4, cooling=False)[0])


U2 = U + "hybrid_source_availability_entity"
check(U2, "on means available", lambda: avail("on") and not avail("off"))
check(U2, "unavailable or unknown means not available", lambda: not avail("unavailable") and not avail("unknown"))
check(U2, "not set means always available", lambda: bool(fc(HYB)))
check(U + "hybrid_source_capacity_kw", "0 covers any demand; a number caps it",
      lambda: math.isinf(hy.source_step(HYB, F, None, cooling=False).capacity_kw)
      and hy.source_step({**HYB, c.CONF_HYBRID_SOURCE_CAPACITY_KW: 6}, F, None, cooling=False).capacity_kw == 6)
check(U + "hybrid_source_hold_temp", "0 means no hold (tops up to curve); a number is held",
      lambda: hy.source_step(HYB, F, None, cooling=False).hold_temp_c is None
      and hy.source_step({**HYB, c.CONF_HYBRID_SOURCE_HOLD_TEMP: 40}, F, None, cooling=False).hold_temp_c == 40)
check(U + "hybrid_source_owns_dhw", "on + available: hot water owned by the source; not while unavailable",
      lambda: hy.freeze_fields({**HYB, c.CONF_HYBRID_SOURCE_OWNS_DHW: True}, F, cooling=False, interval=(0, 0))["hybrid_owns_dhw"]
      and not hy.freeze_fields({**HYB, c.CONF_HYBRID_SOURCE_OWNS_DHW: True}, hy.HybridFlags(enabled=False), cooling=False)["hybrid_owns_dhw"])

# ---------------- buffer room -------------------------------------------------
U = B + "plant_room/dd/buffer_room_temp_entity"


def room(buf, one):
    p = TP(**(COMBI if one else VALVE), **{c.CONF_TANK_ROOM_TEMP: 20.0})
    p.buffer_room_current = buf
    return p.buffer_room_temp, p.tank_room_temp


check(U, "live probe replaces the room number for the buffer only; number used when unread",
      lambda: room(3.0, False) == (3.0, 20.0) and room(None, False) == (20.0, 20.0))


def standing(buf_room):
    p = TP(**VALVE, **{c.CONF_BUFFER_TANK_VOLUME: 500, c.CONF_TANK_ROOM_TEMP: 20.0})
    p.buffer_room_current = buf_room
    s = tm.ThermalState()
    s.buffer_tank_temperature = 60.0
    return tm.ThermalModel(p).simulate_step(s, 0.0, 15.0, dt_hours=1.0).buffer_tank_temperature


check(U, "a colder probe raises the buffer's standing loss", lambda: standing(-20.0) < standing(None) - 1e-6)


def dhw_store(buf_room, one):
    p = TP(**(COMBI if one else {c.CONF_DHW_ENABLED: True}), **{c.CONF_TANK_ROOM_TEMP: 20.0})
    p.buffer_room_current = buf_room
    return p.dhw_store


check(U, "hot water tank keeps the number; combi tank takes the probe",
      lambda: dhw_store(3.0, False) == dhw_store(None, False) and dhw_store(3.0, True) != dhw_store(None, True))

# ---------------- room source -------------------------------------------------
U = B + "room_source/dd/room_source_a_"


def RS(kind, **kw):
    cfg = {c.CONF_ROOM_SOURCE_A_KIND: kind, **kw}
    return rs.specs(cfg)[0]


KINDS = ("masonry", "stove", "fireplace", "air-to-air", "electric-panel")
check(U + "kind", "the five named kinds are offered and resolve", lambda: all(k in c.ROOM_SOURCE_KINDS and rs.specs({c.CONF_ROOM_SOURCE_A_KIND: k}) for k in KINDS))
check(U + "kind", "choosing a kind with no sensor or switch is refused",
      lambda: rs.refusal({c.CONF_ROOM_SOURCE_A_KIND: "stove"}).get(c.CONF_ROOM_SOURCE_A_KIND) == "room_source_needs_input"
      and not rs.refusal({c.CONF_ROOM_SOURCE_A_KIND: "stove", c.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "switch.f"}))
for sfx, field in (("surface_coeff", "surface_coeff"), ("firing_kwh", "firing_kwh"), ("burn_hours", "burn_hours"),
                   ("decay_hours", "decay_hours")):
    check(U + sfx, "preset differs by kind and a typed value overrides it",
          lambda sfx=sfx, field=field: rs.preset_defaults("masonry")[sfx] == getattr(RS("masonry"), field)
          and getattr(RS("masonry", **{"room_source_a_" + sfx: 7.5}), field) == 7.5
          and getattr(RS("stove"), field) == rs.preset_defaults("stove")[sfx])
check(U + "factor", "preset 1.0 for electric resistance, 3.0 air-to-air",
      lambda: rs.preset_defaults("electric-panel")["factor"] == 1.0 and rs.preset_defaults("air-to-air")["factor"] == 3.0, kind="value")


def instant(kind, pwr, flag, **kw):
    spec = RS(kind, **kw)
    return rs._step_instant(spec, pwr, flag, None, None, "x", NOW, 1.0).release_kw


check(U + "factor", "heat = measured electrical power x factor", lambda: instant("air-to-air", NS(value=1.5), None) == 4.5)
check(U + "rated_kw", "rated output used when only an on/off flag",
      lambda: instant("air-to-air", None, NS(flag=True), **{c.CONF_ROOM_SOURCE_A_RATED_KW: 2.7}) == 2.7
      and instant("air-to-air", None, NS(flag=False)) == 0.0)


def bounded_peak():
    spec = RS("stove", **{c.CONF_ROOM_SOURCE_A_RATED_KW: 0.5})
    tau = spec.decay_hours
    st = rs.SlotState(release_kw=30.0 / tau, stored_kwh=30.0, last_at=NOW, mean_kw=30.0 / tau)
    out = rs.slot_forecast(spec, st, 8, 0.25)
    return out is not None and float(np.max(out)) <= 0.5 + 1e-9


check(U + "rated_kw", "a set rated output bounds a stored source's forecast peak", bounded_peak)


def surf_release(coeff):
    spec = RS("masonry", **{c.CONF_ROOM_SOURCE_A_SURFACE_COEFF: coeff})
    st = rs._step_stored(spec, rs.SlotState(), NS(value=31.0), None, None, None, "x", 21.0, NOW, 1.0)
    return st.release_kw


check(U + "surface_coeff", "output is coeff kW per degree above room", lambda: abs(surf_release(0.2) - 2.0) < 1e-9)
check(U + "firing_kwh", "one completed batch delivers that energy",
      lambda: abs(sum(rs._integrate_flag_stored(RS("stove", **{c.CONF_ROOM_SOURCE_A_FIRING_KWH: 9.0}), 0.0, NOW,
                                                NOW, NOW + timedelta(hours=100), 100.0)[1:2]) - 9.0) < 0.01)


def decayed(hours, tau):
    spec = RS("stove", **{c.CONF_ROOM_SOURCE_A_DECAY_HOURS: tau})
    return rs._integrate_flag_stored(spec, 10.0, None, NOW, NOW, hours)[0]


check(U + "decay_hours", "stored heat decays exponentially with that time constant", lambda: abs(decayed(3.0, 3.0) - 10 / math.e) < 1e-9)
check(U + "burn_hours", "charging stops after the burn duration",
      lambda: (lambda s: rs._integrate_flag_stored(s, 0.0, NOW, NOW, NOW, 2.0)[0] > rs._integrate_flag_stored(s, 0.0, NOW, NOW, NOW, 6.0)[0])(
          RS("stove", **{c.CONF_ROOM_SOURCE_A_BURN_HOURS: 2.0})))

# ---------------- valve -------------------------------------------------------
U = B + "valve/dd/flow_curve_cop_enabled"
check(U, "off by default", lambda: c.DEFAULT_FLOW_CURVE_COP_ENABLED is False and not TP().flow_curve_cop, kind="value")


def cop(on, **kw):
    p = TP(**{c.CONF_FLOW_CURVE_COP_ENABLED: on, **kw})
    return tm.ThermalModel(p).compute_cop(-15.0)


def cop_bias(bias):
    p = TP(**{c.CONF_FLOW_CURVE_COP_ENABLED: True})
    p.flow_curve_bias = bias
    return tm.ThermalModel(p).compute_cop(-15.0), tm.ThermalModel(p).curve_flow_temp(-15.0)


check(U, "on: a hotter supply costs more (lower COP)", lambda: cop_bias(20.0)[0] < cop(False))
check(U, "not available behind a mixing valve", lambda: not TP(**{c.CONF_FLOW_CURVE_COP_ENABLED: True, **VALVE}).flow_curve_cop
      or TP(**{c.CONF_FLOW_CURVE_COP_ENABLED: True, **VALVE}).cop_flow_carnot)


def bias_after(supply, curve=25.0):
    b = flow_lift.FlowCurveBias()
    for _ in range(300):
        b.observe(supply, curve)
    return b.bias_k


check(U, "learned offset lowers at most 15 K", lambda: bias_after(-20.0) == -15.0)
check(U, "learned offset raises at most to a 75 C supply",
      lambda: bias_after(75.0) + 25.0 <= 75.0 + 1e-9 and bias_after(75.0) > 15.0 and cop_bias(200.0)[1] <= 75.0)


def lift(supply, slot="sensor.s", dhw=False):
    p = TP(**{c.CONF_FLOW_CURVE_COP_ENABLED: True})
    ports = NS(config=lambda: EntryConfig.from_mapping({c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: slot} if slot else {}),
               params=lambda: p, state=lambda: tm.ThermalState(), model=lambda: tm.ThermalModel(p))
    return tl.ThermalLearning._watch_lift(NS(_ports=ports, flow_bias=NS(last_supply_c=supply)), dhw)


check(U, "health watch judges at a common water temperature", lambda: lift(50.0)[0] != lift(35.0)[0])
check(U, "no fresh supply reading: watch skips space heating", lambda: lift(None) is None)

U = B + "valve/dd/mixing_valve_target"
def coordinator(cfg, states=None):
    hass = FakeHass()
    for k, v in (states or {}).items():
        hass.states.set(k, v if isinstance(v, FakeState) else FakeState(v))
    entry = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", **cfg})
    coord = co.HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    return hass, entry, coord


def read_target(state):
    _h, _e, k = coordinator({**VALVE, c.CONF_MIXING_VALVE_TARGET: 22.0, c.CONF_MIXING_VALVE_TARGET_ENTITY: "sensor.v"},
                            {"sensor.v": state} if state else {})
    run(k._update_current_state())
    return k._ctx._thermal_params.mixing_valve_target if hasattr(k, "_ctx") else k._thermal_params.mixing_valve_target


check(B + "valve/dd/mixing_valve_target_entity", "entity reading replaces the fixed value; fixed kept when unread",
      lambda: read_target("24.5") == 24.5 and read_target("unavailable") == 22.0)


def writes():
    hass, _e, k = coordinator({c.CONF_MIXING_VALVE_MODE: mv.MODE_SMART_WRITE, c.CONF_MIXING_VALVE_WRITE_ENTITY: "number.v"},
                              {"number.v": FakeState("18", attributes={"min": 5, "max": 30, "step": 0.5})})
    n = []

    async def call(domain, service, data, **kw):
        n.append(data)
        hass.states.set("number.v", FakeState(str(data.get("value")), attributes={"min": 5, "max": 30, "step": 0.5}))

    hass.services.async_call = call
    k._mode = "auto"
    out = []
    for tgt in (21.0, 21.0, 22.0):
        k._pipeline.hub.action = {"valve_target": tgt}
        k._in_step = lambda: True
        run(k._command_valve_target())
        out.append(len(n))
    return out


check(B + "valve/dd/mixing_valve_write_entity", "writes to the entity, and again only when the answer changes", lambda: writes() == [1, 1, 2])


def write_entity_not_commanded():
    hass, _e, k = coordinator({c.CONF_MIXING_VALVE_MODE: mv.MODE_MANUAL, c.CONF_MIXING_VALVE_WRITE_ENTITY: "number.v"}, {"number.v": "18"})
    n = []

    async def call(*a, **kw):
        n.append(1)

    hass.services.async_call = call
    k._pipeline.hub.action = {"valve_target": 21.0}
    run(k._command_valve_target())
    return not n


check(B + "valve/dd/mixing_valve_write_entity", "only the commanded mode writes", write_entity_not_commanded)
U = B + "valve/dd/mixing_valve_write_target_kind"
check(U, "indoor is the default", lambda: c.DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND == mv.WRITE_TARGET_INDOOR, kind="value")
check(U, "flow is derived from the model's flow curve (a water temperature above the room target)",
      lambda: tm.ThermalModel(TP(**VALVE)).flow_target_for_indoor(21.0, -10.0) > 22.0)
check(U, "flow is not written on a single-zone house", lambda: mv.flow_needs_two_zone("flow", False) and not mv.flow_needs_two_zone("indoor", False))

def outlet_evidence(mode, outlet):
    from heatpump_optimizer import emitter_learning as el
    served = NS(dhw=0.0, space=1.0)
    reader = NS(read=lambda k: NS(problem=None if outlet else "not_configured", ok_value=35.0 if outlet else None))
    has = el._read_outlet(reader)[1]
    return el._cycle_stop_and_refused(TP(**{c.CONF_MIXING_VALVE_MODE: mode}), has, served, False, False, False)[0]


check(B + "valve/dd/valve_outlet_temp_entity", "emitter heat is learned only with a valve and an outlet temperature",
      lambda: outlet_evidence(mv.MODE_MANUAL, True) is None and outlet_evidence(mv.MODE_MANUAL, False) == "no_outlet"
      and outlet_evidence(mv.MODE_NONE, True) == "no_valve")


def valve_written(target):
    hass, _e, k = coordinator({c.CONF_MIXING_VALVE_MODE: mv.MODE_SMART_WRITE, c.CONF_MIXING_VALVE_WRITE_ENTITY: "number.v",
                               c.CONF_MIXING_VALVE_TARGET: target},
                              {"number.v": FakeState("10", attributes={"min": 5, "max": 30, "step": 0.5})})
    got = []

    async def call(domain, service, data, **kw):
        got.append(data["value"])

    hass.services.async_call = call
    k._mode = "auto"
    k._in_step = lambda: True
    k._pipeline.hub.action = {}
    run(k._command_valve_target())
    return got[0], k._thermal_params.comfort_ceiling


check(B + "valve/dd/mixing_valve_target", "0 uses the top of the comfort band; a number is used as the room target",
      lambda: (lambda z, n: z[0] == z[1] and n[0] == 19.5)(valve_written(0), valve_written(19.5)))

U = "O/building/D"
check(U, "default valve setting is no mixing valve", lambda: TP().mixing_valve_mode == mv.MODE_NONE and EntryConfig.from_mapping({}) is not None, kind="value")
check(U, "valve settings work single-zone and two-zone; only a flow write needs two-zone",
      lambda: valve_written(20.0)[0] == 20.0 and mv.flow_needs_two_zone("flow", False) and not mv.flow_needs_two_zone("flow", True)
      and not mv.flow_needs_two_zone("indoor", False))

# ---------------- wood --------------------------------------------------------
U = B + "wood/dd/"
WON = {c.CONF_WOOD_FURNACE_ENABLED: True}


def coil(**kw):
    return TP(**{**VALVE, c.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0, c.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0,
                 c.CONF_DHW_ENABLED: True, c.CONF_DHW_WOOD_COIL_ENABLED: True, **WON, **kw}).dhw_coil_active


check(U + "dhw_wood_coil_enabled", "effective only when the wood tank is modelled as its own store",
      lambda: coil(**{c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w"}) and not coil())


def fade(decay, after):
    d = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True, decay_minutes=decay))
    d._activate(NOW, "inferred", [])
    d._deactivate(NOW, source="inferred")
    d._decay(NOW + timedelta(minutes=after))
    return d.suppressing, d.state.confidence


check(U + "external_heat_decay_minutes", "heat keeps counting until the decay ends; longer holds longer",
      lambda: fade(60, 30)[0] and not fade(60, 90)[0] and fade(180, 90)[0])


def detect(power, dhw_rate, ceiling=None, freq=None):
    d = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True))
    for i in range(6):
        d.update(eh.ExternalHeatObservation(now=NOW + timedelta(minutes=30 * i), dhw_temp=30 + dhw_rate * 0.5 * i,
                                            measured_power_kw=power, compressor_on=freq, dhw_max_rise_c_per_h=ceiling))
    return d.state.active


U3 = U + "external_heat_detection_enabled"
check(U3, "warming with the meter showing the pump off is detected", lambda: detect(0.0, 8.0) and not detect(3.0, 8.0))
check(U3, "warming with frequency sensor off is detected", lambda: detect(None, 8.0, freq=False))
check(U3, "warming faster than the pump could is detected while it runs", lambda: detect(3.0, 20.0, ceiling=8.0))
check(U3, "no meter and no frequency: slow warming not attributed", lambda: not detect(None, 8.0, ceiling=30.0))


def dhw_held(active):
    d = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True))
    d.update(eh.ExternalHeatObservation(now=NOW, override=active))
    return d.suppressing


check(U3, "while detected the block is on (off without it)", lambda: dhw_held(True) and not dhw_held(False))

U4 = U + "external_heat_entity"


def override(state, unit=None, age_min=0, domain="sensor"):
    ent = f"{domain}.flue"
    stamp = dt_util.utcnow() - timedelta(minutes=age_min)
    hass = FakeHass({ent: FakeState(state, last_updated=stamp, unit=unit)})
    from heatpump_optimizer.inputs import InputReader
    r = InputReader(hass, EntryConfig.from_mapping({c.CONF_EXTERNAL_HEAT_ENTITY: ent}))
    return co.HeatPumpOptimizerCoordinator._external_heat_override(NS(_external_probe_stale_warned=False), r)


check(U4, "the entity can say lit and not lit", lambda: override("on", domain="switch") is True and override("off", domain="switch") is False)
check(U4, "switch stays trusted however old", lambda: override("on", age_min=5000, domain="input_boolean") is True)
check(U4, "flue probe trusted up to an hour after last report",
      lambda: override("200", "°C", 55) is True and override("200", "°C", 65) is None)


def beats_detector():
    d = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True))
    for i in range(6):
        d.update(eh.ExternalHeatObservation(now=NOW + timedelta(minutes=30 * i), dhw_temp=30 + 5 * i, measured_power_kw=0.0, override=False))
    return not d.state.active


check(U4, "a 'no' overrules the automatic detection", beats_detector)


def blend(wood_hp_known):
    d = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True, wood_tank_volume_l=500))
    return d.update(eh.ExternalHeatObservation(now=NOW, override=True, outlet_temp=45.0, wood_top=70.0,
                                               hp_tank_temp=35.0 if wood_hp_known else None, space_demand_kw=4.0))


U5 = U + "valve_outlet_temp_entity"
check(U5, "outlet with tank probes gives a fractional share, not all-or-nothing", lambda: 0 < blend(True).displacement < 1 and blend(True).free_heat_kw < 4.0)
check(U5, "no pump-side tank reading: no credit", lambda: blend(False).displacement == 0.0)
U6 = U + "wood_furnace_enabled"


def visible(key, cfg):
    return key in _wood_schema(cfg)


def _wood_schema(cfg):
    hass = FakeHass()
    entry = FakeEntry(data={"tibber_token": "x", **cfg})
    hass.config_entries.entries.append(entry)
    fl = cf.HeatPumpOptimizerOptionsFlow(entry)
    fl.hass = hass
    res = run(fl.async_step_building())
    out = set()

    def walk(s):
        for k, v in getattr(s, "schema", {}).items():
            out.add(str(getattr(k, "schema", k)))
            inner = getattr(v, "schema", None)
            if inner is not None:
                walk(inner)

    walk(res["data_schema"])
    return out


check(U6, "off hides probes, detection and price",
      lambda: all(not visible(k, {c.CONF_WOOD_FURNACE_ENABLED: False}) and visible(k, WON) for k in
                  (c.CONF_WOOD_TANK_TOP_ENTITY, c.CONF_EXTERNAL_HEAT_ENABLED, c.CONF_WOOD_PRICE_SEK_M3)))
check(U6, "a lone 500 L tank volume does not turn it on", lambda: not wf.wood_furnace_on({c.CONF_WOOD_TANK_VOLUME: 500}))


def lead(minutes):
    return wf.lighting_window(NOW + timedelta(hours=5), NOW, minutes)


check(U + "wood_lighting_lead_minutes", "lighting window opens that long before the cheaper window",
      lambda: lead(60)[0] == NOW + timedelta(hours=4) and lead(120)[0] == NOW + timedelta(hours=3))
FUEL = {**WON, c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w", c.CONF_EXTERNAL_HEAT_ENABLED: True, c.CONF_WOOD_TYPE: "birch",
        c.CONF_WOOD_PACKING: "packed", c.CONF_WOOD_FURNACE_EFFICIENCY: 75}
check(U + "wood_price_sek_m3", "no price: comparison unavailable (no default)",
      lambda: not wf.wood_fuel_ready(FUEL) and wf.wood_fuel_ready({**FUEL, c.CONF_WOOD_PRICE_SEK_M3: 500}))
check(U + "wood_price_sek_m3", "loose wood's price is per billed (loose) m3: same price buys less heat",
      lambda: wf.wood_sek_per_kwh(500, "birch", "loose", 75) > wf.wood_sek_per_kwh(500, "birch", "packed", 75))

# ---------------- comfort -----------------------------------------------------


def computed(key, cur):
    fld = next(f for f in cf._OPTION_FIELDS if f.key == key)
    return fld.default.of(cur, None)


for key, src, val in (("comfort_temp_day_weekend", c.CONF_COMFORT_TEMP_DAY, 22.5),
                      ("comfort_temp_night_weekend", c.CONF_COMFORT_TEMP_NIGHT, 18.5)):
    check(C + "weekend/dd/" + key, "defaults to the weekday value", lambda key=key, src=src, val=val: computed(key, {src: val}) == val)


def optcfg(**kw):
    from heatpump_optimizer.optimizer import OptimizationConfig
    return OptimizationConfig(**kw)


def sched(when, holiday=False, **kw):
    cfg = optcfg(comfort_temp_day=22.0, comfort_temp_night=18.0, day_start_hour=6, day_end_hour=22, **kw)
    return cfg


def target(hour, weekend, **kw):
    from heatpump_optimizer.optimizer import OptimizationConfig
    cfg = sched(None, **kw)
    when = datetime(2026, 1, 17 if weekend else 14, hour, 0, tzinfo=timezone.utc)
    for name in ("comfort_target_at", "target_at", "scheduled_target", "comfort_temp_at", "get_comfort_temp"):
        if hasattr(cfg, name):
            return getattr(cfg, name)(hour, when)
    raise RuntimeError("no target reader")


WK = dict(comfort_temp_day_weekend=23.0, comfort_temp_night_weekend=17.0, day_start_hour_weekend=9, day_end_hour_weekend=23)
check(C + "weekend/dd/day_start_hour_weekend", "weekend day temperature starts at this hour on weekends only",
      lambda: target(8, True, **WK) == 17.0 and target(9, True, **WK) == 23.0 and target(8, False, **WK) == 22.0)
check(C + "weekend/dd/day_end_hour_weekend", "weekend night temperature takes over at this hour",
      lambda: target(22, True, **WK) == 23.0 and target(23, True, **WK) == 17.0 and target(22, False, **WK) == 18.0)

# mold
U = C + "mold/dd/"


def mold(cfg_on, humidity=True):
    states = {"sensor.rh": "85"} if humidity else {}
    _h, _e, k = coordinator({c.CONF_MOLD_GUARD_ENABLED: cfg_on, c.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.rh" if humidity else None}, states)
    k._current_state.room_temperature = 21.0
    return k.mold_floor_series(np.array([-15.0]), target_cap=None)


check(U + "indoor_humidity_entity", "without a humidity sensor the guard stays off although switched on", lambda: mold(True, False) is None and mold(True) is not None)
check(U + "mold_guard_enabled", "floor only while switched on", lambda: mold(False) is None and mold(True) is not None)
check(U + "mold_guard_enabled", "floor never above the comfort target", lambda: float(mold(True)[0]) <= EntryConfig.from_mapping({}).target_temperature + 1e-9)
check(U + "mold_guard_enabled", "floor keeps the cold spot at 80 % surface humidity",
      lambda: c.MOLD_SURFACE_RH_LIMIT == 0.8, kind="value")


def breach(short, margin):
    from heatpump_optimizer import binary_sensor as bs
    s = bs.MoldFloorBreachBinarySensor.__new__(bs.MoldFloorBreachBinarySensor)
    s.coordinator = NS(effective_config=NS(mold_floor_breach_margin=margin))
    s._floor = lambda: (19.0, short)
    return s.is_on


check(U + "mold_floor_breach_margin", "sensor turns on only once the shortfall reaches the margin",
      lambda: breach(0.6, 0.5) and not breach(0.4, 0.5) and not breach(0.6, 1.0))

# holiday


def holiday_target(hour, **kw):
    cfg = sched(None, holiday_comfort_day=20.0, holiday_comfort_night=16.0, holiday_day_start_hour=8, holiday_day_end_hour=20,
                holiday_dates=frozenset({date(2026, 1, 14)}), **kw)
    return cfg.get_comfort_temp(hour, datetime(2026, 1, 14, hour, tzinfo=timezone.utc))


check(C + "holiday/dd/holiday_comfort_temp_day", "day comfort on holiday-calendar days", lambda: holiday_target(12) == 20.0)
check(C + "holiday/dd/holiday_day_start_hour", "holiday day temperature starts at this hour", lambda: holiday_target(7) == 16.0 and holiday_target(8) == 20.0)
check(C + "holiday/dd/holiday_day_end_hour", "holiday night temperature takes over at this hour", lambda: holiday_target(19) == 20.0 and holiday_target(20) == 16.0)

# ---------------- entities / heat pump writes --------------------------------
SP = "number.sp"


def AI(cfg, states=None, **kw):
    hass = FakeHass()
    for k, v in (states or {}).items():
        hass.states.set(k, v)
    base = dict(hass=hass, config=cfg, mode="auto", plan=None, plan_stale=False, entry_released=False,
                state=tm.ThermalState(), thermal=tm.ThermalModel(TP()), params=TP(), action={}, measured_power_kw=None, disinfecting=False)
    base.update(kw)
    return pa.ArbiterInputs(**base)


def num(v, lo=5, hi=70, step=0.5):
    return FakeState(str(v), attributes={"min": lo, "max": hi, "step": step}, unit="°C")


def flow_cfg(unit="flow", **kw):
    return {c.CONF_SPACE_SETPOINT_ENTITY: SP, c.CONF_SPACE_SETPOINT_UNIT: unit, c.CONF_PUMP_DUTY_MODE: pa.DUTY_CONTROL, **kw}


def fi(unit="flow", inlet=None, **kw):
    cfg = flow_cfg(unit, **kw)
    states = {SP: num(30)}
    if inlet is not None:
        cfg[c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY] = "sensor.ret"
        states["sensor.ret"] = FakeState(str(inlet), unit="°C", last_updated=dt_util.utcnow())
    return AI(cfg, states)


U = E + "flow_min_lift_k"
check(U, "floor set-point = measured inlet + lift", lambda: pa._floor_on_c(fi(inlet=30.0, **{c.CONF_FLOW_MIN_LIFT_K: 3.0}), 30.0) == 33.0
      and pa._floor_on_c(fi(inlet=30.0), 30.0) == 35.0)
check(U, "default lift 5 K", lambda: c.DEFAULT_FLOW_MIN_LIFT_K == 5.0, kind="value")


def skipped_rung():
    inp = fi("return", **{c.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.out"})
    inp.hass.states.set("sensor.out", FakeState("33", unit="°C", last_updated=dt_util.utcnow()))
    inp2 = fi("flow", **{c.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.out"})
    inp2.hass.states.set("sensor.out", FakeState("33", unit="°C", last_updated=dt_util.utcnow()))
    return pa._flow_inlet_c(inp) is None and pa._flow_inlet_c(inp2) == 33.0


check(U, "a return entity skips the valve outlet rung", skipped_rung)
U = E + "flow_heat_c"
check(U, "default 55 C", lambda: c.DEFAULT_FLOW_HEAT_C == 55.0 and pa._heat_ceiling_c({}) == 55.0, kind="value")
check(U, "below 30 C is not offered; gate 25 flow / 20 return",
      lambda: c.FLOW_LIMIT_C_MIN == 30 and pa._gate_floor_c(flow_cfg()) == 25.0 and pa._gate_floor_c(flow_cfg("return")) == 20.0, kind="value")
check(U, "boost writes entity max (<=70); non-default ceiling caps it",
      lambda: pa._boost_ceiling_c(AI(flow_cfg(), {SP: num(30, hi=65)})) == 65.0
      and pa._boost_ceiling_c(AI(flow_cfg(**{c.CONF_FLOW_HEAT_C: 40}), {SP: num(30, hi=65)})) == 40.0
      and pa._boost_ceiling_c(AI(flow_cfg(), {SP: num(30, hi=80)})) is None)

U = E + "space_setpoint_unit"


def gate_as(unit):
    return pa._as_target(flow_cfg(unit), 25.0), pa._as_target(flow_cfg(unit), 35.0)


check(U, "return terms sit 5 K below flow", lambda: gate_as("return") == (20.0, 30.0) and gate_as("flow") == (25.0, 35.0))
check(U, "default unit is indoor (what an older version assumes)", lambda: c.DEFAULT_SPACE_SETPOINT_UNIT == "indoor", kind="value")
check(U, "indoor target is not written to an entity that cannot hold it",
      lambda: pa._space_target(AI({c.CONF_SPACE_SETPOINT_ENTITY: SP}, {SP: num(30, lo=25)}),
                               NS(), NOW, "space", boosted=False) is None if pa._planned_room else False)

U = E + "space_setpoint_high_limit_c"


def limit(opt=None, sensor=None, hi=70):
    cfg = flow_cfg()
    states = {SP: num(30, hi=hi)}
    if opt is not None:
        cfg[c.CONF_SPACE_SETPOINT_HIGH_LIMIT_C] = opt
    if sensor is not None:
        cfg[c.CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY] = "sensor.hi"
        states["sensor.hi"] = FakeState(str(sensor), unit="°C", last_updated=dt_util.utcnow())
    return pa._space_limit_c(AI(cfg, states))


check(U, "typed limit caps writes; empty means none", lambda: limit(45) == 45 and limit() is None)
check(U, "lower of option and sensor applies", lambda: limit(45, 40) == 40 and limit(40, 45) == 40)
check(U, "boost stays under it too",
      lambda: pa._map_inputs(AI(flow_cfg(**{c.CONF_SPACE_SETPOINT_HIGH_LIMIT_C: 40}), {SP: num(30, hi=65)}), NOW, True).heat_c <= 40)
U = E + "space_setpoint_high_limit_entity"
check(U, "sensor reading caps writes; empty changes nothing", lambda: limit(None, 42) == 42 and limit() is None)
check(U, "lower of sensor and typed maximum applies", lambda: limit(38, 42) == 38)
check(U, "boost stays under it",
      lambda: (lambda inp: pa._map_inputs(inp, NOW, True).heat_c <= 40)(
          AI(flow_cfg(**{c.CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY: "sensor.hi"}),
             {SP: num(30, hi=65), "sensor.hi": FakeState("40", unit="°C", last_updated=dt_util.utcnow())})))
U = E + "space_setpoint_low_limit_entity"


def lowlim(v):
    cfg = flow_cfg(**{c.CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY: "sensor.lo"})
    return AI(cfg, {SP: num(30), "sensor.lo": FakeState(str(v), unit="°C", last_updated=dt_util.utcnow())})


check(U, "frost hold raises the held set-point to the lower limit", lambda: pa._hold_floor_c(lowlim(28)) == 28 and pa._hold_floor_c(lowlim(2)) == 5)


def stopped(low):
    inp = lowlim(low)
    rec = pa.FeedbackRun(NOW, 45.0, NOW)
    return pa._feedback_stopped(pa.ArbiterState(), rec, inp, NOW, 45.0, False, None)


check(U, "stopped start-hold lift raised to the limit, never above open-loop value",
      lambda: stopped(40) == 40 and stopped(50) == 45)

U = E + "space_setpoint_power_feedback"
check(U, "on by default", lambda: c.DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK is True, kind="value")
check(U, "constants 1 K/kW, offset +-1.5 K, at most 0.3 K under, 10 % floor, 5 min start hold",
      lambda: pa.FEEDBACK_K_PER_KW == 1.0 and pa.FEEDBACK_OFFSET_K == 1.5 and pa.FEEDBACK_DOWN_K == 0.3
      and pa.FEEDBACK_DEADBAND_SHARE == 0.1 and pa.FEEDBACK_START_HOLD == timedelta(minutes=5), kind="value")


def fb_on(unit="flow", meter=True, on=True, mode="auto", duty="space"):
    cfg = flow_cfg(unit, **{c.CONF_SPACE_SETPOINT_POWER_FEEDBACK: on})
    if meter:
        cfg[c.CONF_POWER_ENTITY] = "sensor.p"
    saved = pa._step_kw, pa._band_kw
    pa._step_kw, pa._band_kw = (lambda *a: 2.0), (lambda i: (1.0, 5.0))
    try:
        return pa._feedback_on(AI(cfg, mode=mode), duty, NOW, NS(active=lambda *a: False))
    finally:
        pa._step_kw, pa._band_kw = saved


check(U, "acts only with option on and a power sensor", lambda: fb_on() and not fb_on(meter=False) and not fb_on(on=False))
check(U, "unread supply turns the loop off", lambda: pa._controlled_c(AI(flow_cfg(), {SP: num(30)})) is None)

# frost hold
U = E + "frost_hold"
check(U, "on by default", lambda: c.DEFAULT_FROST_HOLD is True, kind="value")


def fhold(out, switch="off", cfg_extra=None, held=None):
    cfg = {c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp", **(cfg_extra or {})}
    inp = AI(cfg, {"switch.hp": FakeState(switch)}, outdoor_c=out)
    return fh.gate(held or pa.ArbiterState(), lambda: inp, False), inp


check(U, "idle step below threshold: switched back on if off, left on if on", lambda: fhold(-5.0)[0] is True and fhold(-5.0, "on")[0] is None)
check(U, "stale or missing reading holds", lambda: fhold(None)[0] is True)


def release():
    held = pa.ArbiterState()
    a = fhold(-5.0, held=held)[0]
    b = fhold(2.5, held=held)[0]
    d = fhold(3.0, held=held)[0]
    return a is True and b is True and d is False


check(U, "released once reading is 1 K above threshold", release)
check(U, "opted out: pump switched off", lambda: fhold(-20.0, cfg_extra={c.CONF_FROST_HOLD: False})[0] is False)
check(U, "no power switch: never acts", lambda: fh.gate(pa.ArbiterState(), lambda: AI({}, outdoor_c=-20.0), False) is False)
check(U, "no outdoor sensor: forecast is the reading", lambda: fh.outdoor_reading(None, lambda: -3.0, {}) == -3.0)
check(U, "set-point held at pump's own minimum", lambda: pa._hold_floor_c(AI(flow_cfg(), {SP: num(30, lo=27)})) == 27)

U = E + "space_setpoint_entity"
check(U, "number, input_number and climate are accepted",
      lambda: all(d in next(f for f in cf._OPTION_FIELDS if f.key == c.CONF_SPACE_SETPOINT_ENTITY).widget.config["filter"][0]["domain"]
                  for d in ("number", "input_number", "climate")), kind="value")
check(U, "arbiter controls only with duty Control and optimizer not off",
      lambda: pa._controls(AI(flow_cfg())) and not pa._controls(AI(flow_cfg(), mode="off"))
      and not pa._controls(AI({**flow_cfg(), c.CONF_PUMP_DUTY_MODE: c.PUMP_DUTY_MODES[1]})))

U = "O/entities/D"


def writable():
    e = pa._entities({c.CONF_SPACE_SETPOINT_ENTITY: SP, c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"})
    return e["space_setpoint"] == SP


check(U, "the space set-point entity is writable by the optimizer", writable)


check(U, "price source required: no token (or no price entity in entity mode) fails the fetch",
      lambda: run(pm.pull_prices(None, {}))[0] == "fail"
      and run(pm.pull_prices(None, {c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_ENTITY}))[0] == "fail")

check("O/entities/D", "the weather source is a required setup field",
      lambda: next(f for f in cf._SETUP_FIELDS if f.key == c.CONF_WEATHER_ENTITY).required, kind="value")


def flow_at(level):
    saved = pa._step_kw, pa._band_kw
    pa._step_kw, pa._band_kw = (lambda *a: level), (lambda i: (1.0, 5.0))
    try:
        return pa._flow_target(fi(inlet=30.0, **{c.CONF_FLOW_HEAT_C: 45}), "space", NOW)
    finally:
        pa._step_kw, pa._band_kw = saved


check(E + "flow_heat_c", "full planned power writes the ceiling, nothing above it", lambda: flow_at(5.0) == 45 and flow_at(99.0) == 45)
check(E + "space_setpoint_power_feedback", "off: set-point runs from inlet+lift at lowest power to the ceiling at full",
      lambda: flow_at(1.0) == 35.0 and flow_at(5.0) == 45)


def loop(level, draw):
    saved = pa._step_kw, pa._band_kw
    pa._step_kw, pa._band_kw = (lambda *a: level), (lambda i: (1.0, 5.0))
    try:
        cfg = flow_cfg(**{c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.s", c.CONF_FLOW_HEAT_C: 55})
        inp = AI(cfg, {SP: num(35, step=0.1), "sensor.s": FakeState("35", unit="°C", last_updated=dt_util.utcnow())},
                 measured_power_kw=draw)
        return pa._feedback(pa.ArbiterState(), inp, NOW, 40.0, True)
    finally:
        pa._step_kw, pa._band_kw = saved


check(E + "space_setpoint_power_feedback", "running: supply plus 1 K per kW under plan; never more than 0.3 K below",
      lambda: abs(loop(3.0, 2.0) - 36.0) < 0.11 and abs(loop(2.0, 4.0) - 34.7) < 0.11)
check("O/hot_water/§/temperatures/dd/dhw_setpoint_entity", "below the configured minimum also offers the card",
      lambda: repair_min(40)[1] and repair_min(40)[3]["target"] == 45 and not repair_min(46)[1])
check(B + "hybrid/dd/hybrid_source_enabled", "source settings appear only once the mode is saved on",
      lambda: c.CONF_HYBRID_SOURCE_COST not in _wood_schema({}) and c.CONF_HYBRID_SOURCE_COST in _wood_schema({c.CONF_HYBRID_SOURCE_ENABLED: True}))


def tile_days(age):
    return pt.published({"t": {"days": [{"day": (NOW.date() - timedelta(days=age)).isoformat(), "sum": 1.0, "count": 1}]}}, NOW.date())


check("O/tuning/§/risk/dd/price_tiles_enabled", "each tile averages over 30 days", lambda: bool(tile_days(29)) and not tile_days(30))

# ---------------- heat curve --------------------------------------------------
H = "O/heat_curve/dd/"


def pub(set_t, cmd_t, retain=True):
    calls = []

    async def call(domain, service, data, **kw):
        calls.append((domain, service, data))

    hass = FakeHass()
    hass.services.async_call = call
    run(hc.publish_ecl110_topics(hass, set_t, cmd_t, 1, retain, -2, {"a": 1}))
    return calls


check(H + "ecl110_displace_set_topic", "offset published to this MQTT topic",
      lambda: pub("a/set", "")[0][2]["topic"] == "a/set" and pub("a/set", "")[0][2]["payload"] == "-2")
check(H + "ecl110_displace_set_topic", "nothing published while both topics are empty", lambda: pub("", "") == [])
check(H + "ecl110_mqtt_retain", "retain flag follows the option",
      lambda: pub("a/set", "", True)[0][2]["retain"] is True and pub("a/set", "", False)[0][2]["retain"] is False)
U = H + "heat_curve_displace_entity"


def restorer(kind):
    return hc._restorer(EntryConfig.from_mapping({c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.n", c.CONF_HEAT_CURVE_TARGET_KIND: kind}))


check(U, "offset kind restores to 0", lambda: restorer(c.HEAT_CURVE_KIND_OFFSET).neutral == 0)
check(U, "persistent kind restores the value captured before the first write",
      lambda: restorer(c.HEAT_CURVE_KIND_PERSISTENT).baseline_of is not None)
U = H + "heat_curve_target_kind"
check(U, "default kind is offset", lambda: EntryConfig.from_mapping({}).heat_curve_target_kind == c.HEAT_CURVE_KIND_OFFSET, kind="value")
check(U, "offset range must include 0",
      lambda: hc.range_excludes_zero(NS(lo=20.0, hi=60.0)) and not hc.range_excludes_zero(NS(lo=-5.0, hi=5.0)))
check(U, "persistent writes limited per day",
      lambda: EntryConfig.from_mapping({}).heat_curve_persistent_writes_per_day > 0, kind="value")


def persistent_budget():
    state = {}
    cfg = EntryConfig.from_mapping({})
    names = [n for n in ("writes_today", "_record_write") if hasattr(hc, n)]
    for _ in range(3):
        hc._record_write(state, 1.0, NOW, 0.0)
    return len(names) == 2 and hc.writes_today(state, NOW) == 3 and hc.writes_today(state, NOW + timedelta(days=1)) == 0


check(U, "writes are counted per local day", persistent_budget)

# ---------------- hot water ---------------------------------------------------
HW = "O/hot_water/§/"
GEN = "06:00-07:00"


def day_windows(day_index, override=None, holiday=False, hol="10:00-11:00"):
    names = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
    cfg = {c.CONF_DHW_WINDOWS: GEN, c.CONF_HOLIDAY_DHW_WINDOWS: hol, c.CONF_DHW_ENABLED: True, c.CONF_DHW_WINDOWS_BY_DAY: True}
    if override:
        cfg[f"dhw_windows_{names[day_index]}"] = override
    p = TP(**cfg)
    when = datetime(2026, 1, 12, 12, tzinfo=timezone.utc) + timedelta(days=day_index)
    return ds.windows_in_force(p, None, when, frozenset({when.date()}) if holiday else frozenset())


for i, n in enumerate(("mon", "tue", "wed", "thu", "fri", "sat", "sun")):
    check(HW + f"by_day/dd/dhw_windows_{n}", "set: applies that day; empty: holiday windows on a holiday, else ordinary",
          lambda i=i: day_windows(i, "13:00-14:00", True) == [(13.0, 14.0)] and day_windows(i, None, True) == [(10.0, 11.0)]
          and day_windows(i) == [(6.0, 7.0)] and day_windows(i, "13:00-14:00") == [(13.0, 14.0)])
U = HW + "schedule/dd/holiday_dhw_windows"
check(U, "used on holiday days; empty keeps ordinary",
      lambda: day_windows(5, holiday=True) == [(10.0, 11.0)] and day_windows(5, holiday=True, hol="") == [(6.0, 7.0)])
U = HW + "schedule/dd/dhw_windows_by_day"


def off_day(on):
    cfg = {c.CONF_DHW_WINDOWS: GEN, c.CONF_HOLIDAY_DHW_WINDOWS: "10:00-11:00", c.CONF_DHW_WINDOWS_BY_DAY: on, "dhw_windows_mon": "13:00-14:00"}
    p = TP(**cfg)
    return ds.windows_in_force(p, None, datetime(2026, 1, 12, 12, tzinfo=timezone.utc), frozenset({date(2026, 1, 12)}))


check(U, "on: weekday over holiday; off: holiday windows", lambda: off_day(True) == [(13.0, 14.0)] and off_day(False) == [(10.0, 11.0)])
U = HW + "schedule/dd/dhw_windows"
check(U, "comma list parses", lambda: ds.parse_windows("06:00-08:30, 17:00-22:00") == [(6.0, 8.5), (17.0, 22.0)])
check(U, "weekdays/weekend selector", lambda: (lambda w: w[0] == [(6.0, 8.5)] and w[5] == [(8.0, 9.5)])(ds.parse_weekly_windows("weekdays 06:00-08:30, weekend 08:00-09:30")))
check(U, "day-name selectors", lambda: (lambda w: w[0] == [(5.5, 7.0)] and w[3] == [(6.0, 8.0)] and w[6] == [(8.0, 9.5)])(
    ds.parse_weekly_windows("Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30")))
check(U, "no selector applies every day", lambda: (lambda w: w is None or all(d == [(6.0, 7.0)] for d in w))(ds.parse_weekly_windows("06:00-07:00")))
def learned(spec):
    from heatpump_optimizer import dhw_planner
    cls = next(v for v in vars(dhw_planner).values() if isinstance(v, type) and "_effective_dhw_windows" in vars(v))
    p = TP(**{c.CONF_DHW_WINDOWS: spec, c.CONF_DHW_ENABLED: True})
    return cls._effective_dhw_windows(NS(model=NS(params=p)))[1]


check(U, "emptied: windows are learned from use; typed ones are not", lambda: learned("") and not learned("06:00-08:00"))

U = HW + "temperatures/dd/dhw_setpoint_entity"


def repair(pump, legionella=True):
    hass = FakeHass({"number.d": FakeState(str(pump), attributes={"min": 30, "max": 70, "step": 1}, unit="°C")})
    got = []
    saved = setpoint_check.set_issue
    setpoint_check.set_issue = lambda h, issue, active, **kw: got.append((issue, active, kw.get("fixable"), kw.get("data")))
    try:
        cfg = {c.CONF_DHW_SETPOINT_ENTITY: "number.d", c.CONF_DHW_MIN_TEMP: 45, c.CONF_DHW_ENABLED: True,
               c.CONF_DHW_LEGIONELLA_ENABLED: legionella, c.CONF_DHW_LEGIONELLA_TEMP: 60}
        setpoint_check._dhw(hass, cfg, TP(**cfg))
    finally:
        setpoint_check.set_issue = saved
    return next(g for g in got if g[0] == setpoint_check.ISSUE_DHW)


def repair_min(pump):
    return repair(pump, False)


check(U, "below disinfection temperature: fixable card offers that figure",
      lambda: repair(50)[1] and repair(50)[2] and repair(50)[3]["target"] == 60 and not repair(60)[1])

# ---------------- tuning ------------------------------------------------------
T = "O/tuning/§/"


def margins(on, sigma=5.0, trust=0.0):
    me = NS(_config=EntryConfig.from_mapping({c.CONF_CONFIDENCE_MARGINS_ENABLED: on}), _opt_config=NS(time_step_minutes=15))
    self_ = NS(_ctx=me, _accuracy=NS(trust=lambda: trust, sigma=lambda h: sigma))
    return co.HeatPumpOptimizerCoordinator._confidence_margins(self_, 4)


check(T + "risk/dd/confidence_margins_enabled", "floor rises by expected error, capped 0.8 C, only when on",
      lambda: margins(False) is None and float(margins(True)[0]) == 0.8 and float(margins(True, 0.3)[0]) == 0.3)
check(T + "risk/dd/confidence_margins_enabled", "shrinks to nothing as accuracy improves",
      lambda: float(margins(True, 0.5, 0.5)[0]) == 0.25 and margins(True, 5.0, 1.0) is None)


def premium(lam, sigma=0.5):
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    me = NS(config=optcfg(price_risk_lambda=lam), _stash_buffer_seed=lambda s: None)
    out = HeatPumpOptimizer._stash_price_horizon(me, None, 2, np.array([True, False]), np.array([sigma, sigma]),
                                                 np.array([1.0, 1.0]), np.zeros(2))
    return [float(x) for x in out]


check(T + "risk/dd/price_risk_lambda", "premium only beyond the published horizon, proportional to past error; 0 leaves guesses",
      lambda: premium(1.0) == [1.0, 1.5] and premium(1.0, 1.0) == [1.0, 2.0] and premium(0.0) == [1.0, 1.0])
U = T + "risk/dd/price_tiles_enabled"
check(U, "off by default", lambda: c.DEFAULT_PRICE_TILES_ENABLED is False, kind="value")


def tile_specs():
    cfg = optcfg(comfort_temp_day=21.0, comfort_temp_night=19.0)
    return dict(pt.specs(cfg, 8.0))


check(U, "one degree lower, one higher, power capped at 75 %",
      lambda: tile_specs()["power_cap_75"] == {"power_cap_kw": 6.0}
      and tile_specs()["target_minus_1"]["comfort_temp_day"] == 20.0 and tile_specs()["target_plus_1"]["comfort_temp_day"] == 22.0)
check(U, "one tile per turn, in rotation",
      lambda: (lambda t, s: [(pt.take(t, s, NOW + timedelta(days=i)) or (None,))[0] for i in range(6)]
               == [s[0][0], s[1][0], None, s[0][0], s[1][0], s[2][0]])(pt.Rotation(), list(tile_specs().items())))
check(T + "wear/dd/compressor_cycling_cost", "default 0", lambda: c.DEFAULT_CYCLING_COST == 0, kind="value")


def starts_sensor_disabled():
    from heatpump_optimizer import sensor as s
    cls = next(v for n, v in vars(s).items() if "CompressorStart" in n and isinstance(v, type))
    return cls._attr_entity_registry_enabled_default is False


check(T + "wear/dd/compressor_cycling_cost", "Compressor Starts sensor disabled until enabled", starts_sensor_disabled, kind="value")


def cyc(on, cost):
    cfg = {c.CONF_WEAR_AUTOTUNE_ENABLED: on, c.CONF_CYCLING_COST: cost, c.CONF_COMPRESSOR_REPLACEMENT_COST: 20000,
           c.CONF_COMPRESSOR_RATED_STARTS: 10000}
    ec = EntryConfig.from_mapping(cfg)
    me = NS(effective_config=ec, _ctx=NS(_config=ec), _wear_price=lambda: wear.wear_price_per_start(20000, 10000))
    return co.HeatPumpOptimizerCoordinator._effective_cycling_cost(me)


check(T + "wear/dd/wear_autotune_enabled", "price per start (cost / starts) is a floor under the cycling cost when on",
      lambda: cyc(True, 0) == 2.0 and cyc(True, 5) == 5 and cyc(False, 0) == 0)

# ---------------- exceptions --------------------------------------------------
def handler(h, data, entries=1):
    hass = FakeHass()
    saved = svc._loaded_entries
    svc._loaded_entries = lambda hh, t: [NS(entry_id=f"e{i}") for i in range(entries)]
    try:
        return key_of(lambda: run(h(hass, NS(data=data))))
    finally:
        svc._loaded_entries = saved


check(X % "assistant_one_source", "refused when both or neither given",
      lambda: handler(svc.handle_suggest_settings, {"answer": "x", "ai_task_entity": "ai_task.a"}) == "assistant_one_source"
      and handler(svc.handle_suggest_settings, {}) == "assistant_one_source")
check(X % "assistant_entry_id_required", "raised only with several entries",
      lambda: (handler(svc.handle_export_tuning_brief, {}, 2) == "assistant_entry_id_required",
               handler(svc.handle_export_tuning_brief, {}, 1) != "assistant_entry_id_required") == (True, True))


def bad_format():
    from heatpump_optimizer import assistant
    p = assistant.parse_tuning_answer("not json", NS(items={}), {}, lambda *a: None)
    return bool(p.error) and p.error != "too-many-items"


check(X % "assistant_bad_format", "a non-JSON reply is a parse error", bad_format)


def worker(exc):
    saved = co._await_process

    async def boom(*a):
        raise exc

    co._await_process = boom
    try:
        return raised(lambda: run(co._await_optimize(FakeHass(), NS(), NS())))
    finally:
        co._await_process = saved


def timeout_msg():
    e = worker(co.ProcessWorkerTimeout("t"))
    return e.translation_key == "process_worker_timeout" and e.translation_placeholders["minutes"] == f"{co.PROCESS_REPLY_TIMEOUT_S / 60:.0f}"


check(X % "process_worker_timeout", "no answer within the deadline raises this with the minutes", timeout_msg)


def restarted():
    saved = co._ensure_worker, co.worker_pipe.send_job, co.worker_pipe.reap_killed, co._PROCESS_WORKER
    killed = []
    fake = NS(stdin=1, stdout=1)
    co._ensure_worker = lambda: fake
    co._PROCESS_WORKER = fake

    def send(*a):
        raise co.ProcessWorkerTimeout("x")

    co.worker_pipe.send_job, co.worker_pipe.reap_killed = send, lambda w, t: killed.append(w)
    try:
        raised(lambda: co._run_in_process(len, ("a",)))
        return killed == [fake] and co._PROCESS_WORKER is None
    finally:
        co._ensure_worker, co.worker_pipe.send_job, co.worker_pipe.reap_killed, co._PROCESS_WORKER = saved


check(X % "process_worker_timeout", "the hung worker is killed and dropped so a fresh one starts", restarted)
check(X % "quiet_windows_overlap_hot_water", "off window over hot water window is refused with this key",
      lambda: key_of(lambda: svc._refuse_quiet({c.CONF_QUIET_OFF_WINDOWS: "06:00-07:00"}, {c.CONF_DHW_WINDOWS: "06:30-08:00", c.CONF_DHW_ENABLED: True}))
      == "quiet_windows_overlap_hot_water")
check(X % "quiet_windows_overlap_silent", "off window over silent window is refused with this key",
      lambda: key_of(lambda: svc._refuse_quiet({c.CONF_QUIET_OFF_WINDOWS: "06:00-07:00", c.CONF_QUIET_SILENT_WINDOWS: "06:30-08:00"}, {}))
      == "quiet_windows_overlap_silent")


def acc(bias):
    return {"temperature_bias": bias}


def snap_ok(healthy, bias):
    r = snapshots.SnapshotRing()
    r.take(NOW, {}, acc(bias), healthy)
    return r.best_restore() is not None


check(X % "restore_learned_snapshot_no_snapshot", "a snapshot needs healthy inputs and in-band accuracy",
      lambda: snap_ok(True, 0.1) and not snap_ok(False, 0.1) and not snap_ok(True, 2.0) and not snap_ok(True, None))
U = X % "restore_learned_snapshot_no_refit"
check(U, "no refit without an active drift alarm",
      lambda: co.restart_advice(snapshots.SnapshotRing(), 1.0, TP(), NS(samples=[], evidence_since=None), 0.5)["refit"] is None)
check(U, "three settled days required", lambda: accuracy.REFIT_SETTLED_DAYS == 3, kind="value")


def undo_refused():
    saved = co._async_rewrite_entry

    async def refuse(*a):
        return False

    co._async_rewrite_entry = refuse
    snap = {"before_reset": {"stores": {}}}
    try:
        coord = NS(entry=NS(entry_id="e", data={}, options={}))
        saved_undo = co.undone_settings
        co.undone_settings = lambda *a: {}
        try:
            e = raised(lambda: run(co._async_undo_factory_reset(coord, snap)))
        finally:
            co.undone_settings = saved_undo
        return e.translation_key == "restore_learned_snapshot_undo_refused" and "before_reset" in snap
    finally:
        co._async_rewrite_entry = saved


check(X % "restore_learned_snapshot_undo_refused", "refused unload raises and keeps the undo point unspent", undo_refused)
check(X % "run_optimization_sign_in_refused", "only a shared sign-in refusal names the token",
      lambda: svc.not_run_error({"e": "sign_in_refused"}).translation_key == "run_optimization_sign_in_refused"
      and svc.not_run_error({"e": "other"}).translation_key == "run_optimization_refresh_failed")


def auth_reason():
    e = raised(lambda: run(_pull_refused()))
    return e


async def _pull_refused():
    async def post(*a):
        return 401, None

    saved = pm._tibber_post
    pm._tibber_post = post
    try:
        v, f = await pm.pull_prices(None, {c.CONF_TIBBER_TOKEN: "t"})
        co._raise_price_failed(f, v == "reauth")
    finally:
        pm._tibber_post = saved


check(X % "run_optimization_refresh_failed", "unknown or differing reasons fall to this key",
      lambda: svc.not_run_error({"a": "no_prices", "b": "solve_failed"}).translation_key == "run_optimization_refresh_failed")


def simulate(with_plan, known):
    _h, _e, k = coordinator({})
    if with_plan:
        k._pipeline.hub.result = NS()
    k._forecast_arrays = lambda now: co_horizon(known)
    return run(k.async_simulate({}, limited=False)).get("error")


def co_horizon(known):
    a = np.ones(known + 3)
    return co.ForecastArrays(a, a, a, a, a, np.array([True] * known + [False] * 3), a * 0)


check(X % "simulate_plan_no_plan", "no plan yet gives no_plan", lambda: simulate(False, 10) == "no_plan")
check(X % "simulate_plan_no_prices", "fewer than four published steps gives no_prices",
      lambda: simulate(True, 3) == "no_prices" and co_horizon(4).has_min_prices())

# system identification
U = X % "system_identification_not_armed_"


def refuse(cause_key, *, last_run=None, samples=0, probe=None, probe_run=None, sweep=None):
    kind, why = sysid.armable(sysid.SysIdConfig(), NOW, last_run, samples, probe, probe_run, sweep)
    return kind is None and getattr(why, "key", None) == cause_key


def probe_store(learned=20.0):
    return NS(learned_max_kw=lambda t: learned, probe_since=lambda: None)


RECENT = NOW - timedelta(days=5)
S = "system_identification_not_armed_"


def sx(key, fact, fn):
    check(X % (S + key), fact, fn)


sx("sweep_no_flow", "sweep on an install that cannot probe", lambda: refuse("sweep_no_flow", sweep=()))
sx("sweep_narrow", "fewer than two levels", lambda: refuse("sweep_narrow", probe=probe_store(), sweep=[(0, 2.0)]))
sx("converged_no_flow", "learner converged and no probe possible", lambda: refuse("converged_no_flow", samples=10**6))
sx("fit_recent_no_flow", "fit ran within minimum and no probe possible", lambda: refuse("fit_recent_no_flow", last_run=RECENT))
sx("converged_probe_recent", "converged and probe ran recently",
   lambda: refuse("converged_probe_recent", samples=10**6, probe=probe_store(), probe_run=RECENT))
sx("fit_recent_probe_recent", "fit and probe both recent", lambda: refuse("fit_recent_probe_recent", last_run=RECENT, probe=probe_store(), probe_run=RECENT))


def arm(plant, active=False):
    ident = sysid.SystemIdentification()
    cfg = EntryConfig.from_mapping({c.CONF_SYSTEM_ID_ENABLED: True}) if hasattr(c, "CONF_SYSTEM_ID_ENABLED") else EntryConfig.from_mapping({"system_identification_enabled": True})
    draw = NS(learned_max_kw=lambda t: None, probe_since=lambda: None)
    if active:
        ident.phase = sysid.PHASE_ARMED
    got = sysid.arm_refusal(ident, NOW, cfg, plant, 0, draw)
    return None if got is None else got.key


def slabless():
    p = TP()
    ok, why = sysid.slab_mode_identifiability(p)
    p.slab_thermal_mass = 0.0
    return arm(p)


sx("running", "already armed or running", lambda: arm(TP(), True) == "running")
sx("slab_unconfigured", "no slab constants refuses the fit", lambda: slabless() == "slab_unconfigured")
sx("cannot_arm", "an unlisted refusal reason falls to cannot_arm",
   lambda: sysid.arm_refusal(NS(arm=lambda *a, **kw: False, active=False, result=NS(reason="zzz")), NOW,
                             EntryConfig.from_mapping({"system_identification_enabled": True}), TP(), 0,
                             NS(probe_since=lambda: None)).key == "cannot_arm")

# tibber
U = X % "tibber_auth_failed"


def price_key(status=200, payload=None, cfg=None, state=None):
    async def post(*a):
        return status, payload

    saved = pm._tibber_post
    pm._tibber_post = post
    try:
        v, f = run(pm.pull_prices(None, cfg if cfg is not None else {c.CONF_TIBBER_TOKEN: "t"}, state))
    finally:
        pm._tibber_post = saved
    e = raised(lambda: co._raise_price_failed(f, v == "reauth"))
    return e.translation_key, (e.translation_placeholders or {})


check(U, "401 and 403 are a refused token, with the status",
      lambda: all(price_key(s) == ("tibber_auth_failed", {"status": str(s)}) for s in (401, 403)))
check(X % "tibber_fetch_failed_http_status", "other non-200 names the status", lambda: price_key(503) == ("tibber_fetch_failed_http_status", {"status": "503"}))
check(X % "tibber_fetch_failed_no_token", "no token configured", lambda: price_key(cfg={})[0] == "tibber_fetch_failed_no_token")


def sub(today):
    return {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": today, "tomorrow": []}}}]}}}


check(X % "tibber_fetch_failed_no_prices", "no usable prices", lambda: price_key(payload=sub([]))[0] == "tibber_fetch_failed_no_prices")
check(X % "tibber_fetch_failed_no_homes", "account without a home", lambda: price_key(payload={"data": {"viewer": {"homes": []}}})[0] == "tibber_fetch_failed_no_homes")


def net():
    f = pm.fetch_error(TimeoutError(), "x")
    return raised(lambda: co._raise_price_failed(f, False)).translation_key == "tibber_fetch_failed_network"


check(X % "tibber_fetch_failed_network", "a timeout or client error is a network failure", net)
EC = {c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_ENTITY, c.CONF_PRICE_ENTITY: "sensor.p"}
check(X % "tibber_fetch_failed_entity_empty", "missing or unavailable price entity",
      lambda: price_key(cfg=EC, state=None)[0] == "tibber_fetch_failed_entity_empty"
      and price_key(cfg=EC, state=FakeState("unavailable"))[0] == "tibber_fetch_failed_entity_empty")
check(X % "tibber_fetch_failed_entity_no_series", "entity without today/tomorrow series",
      lambda: price_key(cfg=EC, state=FakeState("1.2"))[0] == "tibber_fetch_failed_entity_no_series")
