"""The inputs seam's feature checks, beside the frozen feature suite.

    PYTHONPATH=tests/hastub python3 tests/features_inputs.py

A seam script of the R11-OWNER-FEATURES-SPLIT freeze
(dev/audit/harnesses/features_freeze.py): each span here is one whose home,
by that harness's module table, is the `inputs` seam.

The flow-heat span is R11-OWNER-FLOW-METER-HEAT part 1 (owner report, tvofi
2026-12-04). It pins that a flow meter with both of the heat pump's water
probes is a measured heat beside any electrical signal
(``flow_meter.read_heat_output_kw``, ``probe_install``'s ``flow_heat``). It
also pins that heat's run guard (``flow_meter.metered_run``, the reader's
``no_flow`` class) and the options flow's probe rule.
"""
from __future__ import annotations

import dataclasses
import itertools
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import numpy as np
from harness import SEPARATE_TANK, LEARNERS_CODE, FakeEntry, FakeHass, FakeState, Results, UTC, learners_of, minutes_ago
from plants import _t2_coord
from profiles import solve_inputs

from heatpump_optimizer import config_flow as _br_cf
from heatpump_optimizer import const as _br_const
from heatpump_optimizer import entry_config as _br_ec


from homeassistant.util import dt as _wp_dt

from heatpump_optimizer import const as _in_const
from heatpump_optimizer import external_heat as _wp_eh
from heatpump_optimizer import flow_meter as _in
from heatpump_optimizer import heat_energy
from heatpump_optimizer.coordinator import _live_sensor_fields as _br_live
from heatpump_optimizer.thermal_model import ThermalParameters as _BrTP
from homeassistant.util import dt as _br_dt


from heatpump_optimizer import pump_mode
from heatpump_optimizer.external_heat import ExternalHeatConfig, ExternalHeatDetector, ExternalHeatObservation
from heatpump_optimizer.pump_signals import PumpElectricHeat, PumpSignals
from heatpump_optimizer.dhw_planner import DhwPlanner
from heatpump_optimizer.inputs import InputReader as _InReader

R = Results("Feature modules: the inputs seam")


def _og_put(base, value, declared, step):
    """What the field's grid makes of ``value``, or the name of what stopped it."""
    try:
        return _br_cf._on_grid(base, value, declared, step, round)
    except Exception as err:  # noqa: BLE001 - a stop is an answer here, and never the right one
        return type(err).__name__


_og_cases = [((0.0, 1.3, 2.0, 0.5), 1.5), ((0.0, 1.3, 1.3, 0.5), 1.3), ((None, 1.3, 2.0, 0.5), 1.3), ((0.0, 1.3, 2.0, None), 1.3),
             ((0.0, 1.3, 2.0, 0.0), 1.3), ((0.0, 1.3, 2.0, -0.5), 1.3), ((0.0, 1.3, 2.0, "any"), 1.3)]
_og_wrong = [(case, got, want) for case, want in _og_cases if (got := _og_put(*case)) != want]
R.check("a figure off its field's grid is moved to it; one that is the declared value, or has no grid, stays", not _og_wrong, repr(_og_wrong))


R.section("the buffer-room sensor at the edge: options field, entry slot, live read (R11-D12-tank-ambient-entity)")

# The sensor's model effects are tests/features_model.py's section of the same
# group; here, the options flow offers it, the entry parses it, and the live
# resolver hands its reading beside the inlet's.
_br_lf = _br_live(FakeHass({"sensor.r": FakeState("4.0", unit="°C")}), _br_ec.EntryConfig.from_mapping(
    {_br_const.CONF_BUFFER_ROOM_TEMP_ENTITY: "sensor.r"}), _BrTP(), _br_dt.now())
R.check("the live-sensor resolver returns the probe beside the inlet's configured mean (10 °C, no inlet probe)",
        _br_lf == {"dhw_inlet_current": 10.0, "buffer_room_current": 4.0}, f"{_br_lf}")
_br_slot = (_br_ec.EntryConfig.from_mapping({_br_const.CONF_BUFFER_ROOM_TEMP_ENTITY: "sensor.r"}).buffer_room_temp_entity,
            _br_ec.EntryConfig.from_mapping({}).buffer_room_temp_entity)
R.check("the entry parses the sensor as an entity slot: its id, and unset when absent",
        _br_slot == ("sensor.r", None), f"{_br_slot}")
_br_rfield = [(f.step, f.group, f.default) for f in _br_cf._OPTION_FIELDS
              if f.key == _br_const.CONF_BUFFER_ROOM_TEMP_ENTITY]
R.check("the options flow offers the sensor once, beside the tank-room number on the heat-storage page",
        _br_rfield == [("building", "plant_room", _br_cf._STORED)], f"{_br_rfield}")


# --- R11-D12-no-indoor-house: with no indoor reading, what the house is ------
# P2-G1 (D12 survey pass 2): with no indoor reading ``state.room_temperature``
# kept ThermalState's 21.0 default, and the solve's start, the room lift's
# house, the space-pump rail and away's recovery read it as the house.
# ``coordinator.house_level`` is now the one seed. It takes the indoor reading.
# Without one it takes the room list's mean under its quorum (``rooms.house_c``,
# single zone only). Without that it takes the previous plan's trajectory of
# the indoor sensor, as a tank is seeded, and with none of them the value held.
R.section("R11-D12-no-indoor-house: the house with no indoor reading")
from heatpump_optimizer import coordinator as _nh_cm  # noqa: E402
from heatpump_optimizer import rooms as _nh_rooms  # noqa: E402
from heatpump_optimizer import away as _nh_away  # noqa: E402
from heatpump_optimizer.inputs import InputReading as _NhReading  # noqa: E402
from plants import _NH_NOW, _NH_ROOMS_COLD, _NH_ROOMS_WARM, _nh_await, _nh_cycle, _nh_plan  # noqa: E402


def _nh_room(entity, temp, target, problem=None):
    """One room thermostat's reading, in heat mode."""
    return _nh_rooms.RoomReading(entity_id=entity, temperature_c=temp, target_c=target,
                                 hvac_mode="heat", problem=problem)


_NH_OK = _NhReading(key="indoor", entity_id="sensor.indoor", value=19.0)
_NH_ABSENT = _NhReading(key="indoor", entity_id=None, problem="not_configured")
_NH_STALE = _NhReading(key="indoor", entity_id="sensor.indoor", value=19.0, problem="stale")
_NH_COLD = (_nh_room("climate.a", 17.0, 22.0), _nh_room("climate.b", 17.5, 22.0))
_NH_WARM = (_nh_room("climate.a", 22.5, 22.0), _nh_room("climate.b", 23.0, 22.0))
_NH_NOQUORUM = (_nh_room("climate.a", 17.0, 22.0), _nh_room("climate.b", None, 22.0, problem="stale"),
                _nh_room("climate.c", None, 22.0, problem="unavailable"))


_NH_PLAN = _nh_plan([20.0, 20.4, 20.8])
_NH_PLAN_2Z = _nh_plan([20.0, 20.4, 20.8], upper=[19.5, 19.7, 19.9])
_NH_AT = _NH_NOW + timedelta(minutes=20)
_nh_rows = {
    "indoor ok, rooms cold": _nh_cm.house_level(_NH_OK, _NH_COLD, _NH_PLAN, False, _NH_AT, 21.5),
    "absent, rooms cold": _nh_cm.house_level(_NH_ABSENT, _NH_COLD, _NH_PLAN, False, _NH_AT, 21.5),
    "absent, rooms warm": _nh_cm.house_level(_NH_ABSENT, _NH_WARM, _NH_PLAN, False, _NH_AT, 21.5),
    "absent, one room": _nh_cm.house_level(_NH_ABSENT, _NH_COLD[:1], None, False, _NH_AT, 21.5),
    "stale, rooms cold": _nh_cm.house_level(_NH_STALE, _NH_COLD, None, False, _NH_AT, 21.5),
    "absent, no quorum, plan": _nh_cm.house_level(_NH_ABSENT, _NH_NOQUORUM, _NH_PLAN, False, _NH_AT, 21.5),
    "absent, no quorum, no plan": _nh_cm.house_level(_NH_ABSENT, _NH_NOQUORUM, None, False, _NH_AT, 21.5),
    "absent, no rooms, plan": _nh_cm.house_level(_NH_ABSENT, (), _NH_PLAN, False, _NH_AT, 21.5),
    "stale, no rooms, no plan": _nh_cm.house_level(_NH_STALE, (), None, False, _NH_AT, 21.5),
    "two-zone, rooms cold, plan": _nh_cm.house_level(_NH_ABSENT, _NH_COLD, _NH_PLAN_2Z, True, _NH_AT, 21.5),
    "two-zone, plan without floors": _nh_cm.house_level(_NH_ABSENT, _NH_COLD, _NH_PLAN, True, _NH_AT, 21.5),
    "two-zone, rooms cold, no plan": _nh_cm.house_level(_NH_ABSENT, _NH_COLD, None, True, _NH_AT, 21.5),
    "two-zone, indoor ok": _nh_cm.house_level(_NH_OK, _NH_COLD, _NH_PLAN_2Z, True, _NH_AT, 21.5),
}
R.check(
    "R11-D12-no-indoor-house: the house is the indoor reading; without one the rooms' mean "
    "under quorum on one zone; without that the previous plan's sensor trajectory at the "
    "covering step (the upper floor's on a two-zone model); else the value held, never a default",
    _nh_rows == {
        "indoor ok, rooms cold": 19.0, "absent, rooms cold": 17.25, "absent, rooms warm": 22.75,
        "absent, one room": 17.0, "stale, rooms cold": 17.25, "absent, no quorum, plan": 20.4,
        "absent, no quorum, no plan": 21.5, "absent, no rooms, plan": 20.4,
        "stale, no rooms, no plan": 21.5, "two-zone, rooms cold, plan": 19.7,
        "two-zone, plan without floors": 21.5, "two-zone, rooms cold, no plan": 21.5,
        "two-zone, indoor ok": 19.0,
    },
    str(_nh_rows),
)


_nh_cyc = {
    "indoor 21, rooms cold": _nh_cycle(21.0, _NH_ROOMS_COLD),
    "absent, rooms cold": _nh_cycle(None, _NH_ROOMS_COLD),
    "absent, rooms warm": _nh_cycle(None, _NH_ROOMS_WARM),
    "stale indoor, rooms cold": _nh_cycle(21.0, _NH_ROOMS_COLD, stale=True),
    "absent, no rooms, plan": _nh_cycle(None, None, plan=_nh_plan([20.0, 20.6])),
    "absent, no rooms, no plan": _nh_cycle(None, None),
    "two-zone, rooms cold, no plan": _nh_cycle(None, _NH_ROOMS_COLD, two_zone=True),
}
R.check(
    "R11-D12-no-indoor-house: one real input read writes the house to the room and the upper "
    "floor; the climate entity's flag stays the indoor thermometer's (False with no fresh "
    "reading); indoor 21 is the null control, 21.0 with no source the unchanged default",
    {k: c._nh_err is None and c._nh for k, c in _nh_cyc.items()} == {
        "indoor 21, rooms cold": (21.0, 21.0, True),
        "absent, rooms cold": (17.25, 17.25, False),
        "absent, rooms warm": (22.75, 22.75, False),
        "stale indoor, rooms cold": (17.25, 17.25, False),
        "absent, no rooms, plan": (20.0, 20.0, False),
        "absent, no rooms, no plan": (21.0, 21.0, False),
        "two-zone, rooms cold, no plan": (21.0, 21.0, False),
    },
    str({k: (c._nh_err, c._nh) for k, c in _nh_cyc.items()}),
)

# Readers. The solve's start state and the room lift's house (lift on and off):
# rooms 17/17.5 against 22.5/23 with no indoor sensor must move both.


def _nh_solve(c):
    midnight = _NH_NOW.replace(hour=0)
    c._price_feed.rows = [{"total": 0.6 + 0.5 * (h % 12) / 12.0, "level": "NORMAL",
                  "starts_at": (midnight + timedelta(hours=h)).isoformat()} for h in range(48)]
    _nh_await(c, "async_run_optimization")
    r = c._optimization_result
    held = _nh_rooms.lift_of(c)
    return (None if r is None else round(r.room_temp_trajectory[0], 2),
            None if held is None else (round(held.anchor_c, 2), held.gate))


_nh_solves = {
    name: _nh_solve(_nh_cycle(indoor, rooms, room_lift_enabled=lift))
    for name, indoor, rooms, lift in (
        ("absent, cold, lift on", None, _NH_ROOMS_COLD, True),
        ("absent, warm, lift on", None, _NH_ROOMS_WARM, True),
        ("absent, cold, lift off", None, _NH_ROOMS_COLD, False),
        ("indoor 21, cold, lift on", 21.0, _NH_ROOMS_COLD, True),
    )
}
R.check(
    "R11-D12-no-indoor-house: the solve starts from the rooms' mean with no indoor sensor, "
    "and the lift anchors on it (house less the 19.0 floor); lift off gates 'disabled'; the "
    "indoor reading wins with rooms cold",
    _nh_solves == {
        "absent, cold, lift on": (17.25, (-1.75, None)),
        "absent, warm, lift on": (22.75, (3.75, None)),
        "absent, cold, lift off": (17.25, (0.0, "disabled")),
        "indoor 21, cold, lift on": (21.0, (2.0, None)),
    },
    str(_nh_solves),
)

# Away's recovery estimate reads the published state: a cold house needs hours,
# a warm one none.
_nh_rec = {
    k: _nh_away.estimate_recovery_hours(
        _nh_cyc[k]._thermal_model, getattr(_nh_cyc[k], "_ctx", _nh_cyc[k])._current_state, 21.0, 5.0)
    for k in ("absent, rooms cold", "absent, rooms warm")
}
R.check(
    "R11-D12-no-indoor-house: away's recovery estimate reads the rooms' house: hours from "
    "17.25 degC, none from 22.75 degC",
    _nh_rec["absent, rooms cold"] > 0.0 and _nh_rec["absent, rooms warm"] == 0.0,
    str(_nh_rec),
)

# The space-pump rail: no heat planned, 5 degC outside; a house near the 19.0
# floor keeps the pump on, a warm one lets it trim; no pump mapped, no write.


def _nh_rail(rooms, pump=True):
    # An idle plan covering now (rooms present, so it seeds nothing).
    c = _nh_cycle(None, rooms, plan=_nh_plan([20.0] * 8, start=_NH_NOW - timedelta(minutes=15)),
                  **({"space_circulation_pump_entity": "switch.space"} if pump else {}))
    calls = []

    async def _spy(hass, entry, config, which, on, reason):
        calls.append((which, on, reason))

    real = _nh_cm.circulation.command
    _nh_cm.circulation.command = _spy
    try:
        _nh_await(c, "_async_drive_pumps")
    finally:
        _nh_cm.circulation.command = real
    return [(on, reason.split(" within")[0].split(";")[0]) for which, on, reason in calls if which == _nh_cm.circulation.SPACE]


_nh_rail_rows = {
    "cold": _nh_rail(_NH_ROOMS_COLD), "warm": _nh_rail(_NH_ROOMS_WARM),
    "no pump": _nh_rail(_NH_ROOMS_COLD, pump=False),
}
R.check(
    "R11-D12-no-indoor-house: the space-pump rail reads the rooms' house: on near the floor, "
    "trimmed when warm, nothing written with no pump mapped",
    _nh_rail_rows == {
        "cold": [(True, "a zone is")],
        "warm": [(False, "provably idle and warm")],
        "no pump": [],
    },
    str(_nh_rail_rows),
)

# The curve learner's comfort evidence: a whole room list stands in for the
# indoor sensor (R11-D12-no-indoor-learners), one unusable room does not.
_nh_curve = {}
for _nh_k, _nh_ind, _nh_rl in (("absent", None, _NH_ROOMS_COLD), ("indoor 21", 21.0, _NH_ROOMS_COLD),
                               ("absent, a room unread", None, {**_NH_ROOMS_COLD, "climate.c": None})):
    _nh_c = _nh_cycle(_nh_ind, _nh_rl, curve_learning_enabled=True, ecl110_displace_set_topic="ecl/set")
    _nh_curve[_nh_k] = learners_of(_nh_c).curve_learner.open_worst
R.check(
    "R11-D12-no-indoor-house: the curve learner records the day's margin from the whole room "
    "list with no indoor sensor (17.25 less the 19.0 floor), from the indoor reading with one, "
    "and nothing while a room of the list is unread",
    _nh_curve == {"absent": -1.75, "indoor 21": 2.0, "absent, a room unread": None},
    str(_nh_curve),
)


R.section("R11-D12-wood-plant Part A: the mix law's no-mix guard and the rises the pump's own heat explains")
# Design 3047aee6 (approved at 7a6cec5d) W1a and W6b-d. The owner is external_heat (the guard in
# ExternalHeatDetector._update_displacement, the flags through refused_rises); the coordinator only
# reads them in _update_external_heat_detection. F free heat, E wood energy; the matrix rows are the design's.
_WP_T0 = datetime(2026, 12, 6, 6, 0, tzinfo=UTC)


def _wp_mix(outlet, hp=45.0, top=75.0, bottom=None, demand=4.0):
    """One active (entity override) update: (displacement, F, E, no-mix lines)."""
    det = ExternalHeatDetector(ExternalHeatConfig(enabled=True, wood_tank_volume_l=1000.0))
    st = det.update(ExternalHeatObservation(now=_WP_T0, override=True, outlet_temp=outlet, wood_top=top,
                                            wood_bottom=bottom, hp_tank_temp=hp, space_demand_kw=demand))
    nomix = [e for e in st.evidence if e.startswith(_wp_eh._NO_MIX)]
    return (round(st.displacement, 6), round(st.free_heat_kw, 6),
            None if st.wood_energy_kwh is None else round(st.wood_energy_kwh, 6), nomix)


# Row 9: an outlet above the wood top by more than WOOD_TANK_MIN_MARGIN (2 K) measures no mix of
# the two sides; main clamped (80 - 45) / (75 - 45) to 1.0. The margin's edge 77.0 still clamps,
# 77.1 does not, so both the comparison and the margin are read.
_wp_r9 = {o: _wp_mix(o) for o in (80.0, 77.1, 77.0, 60.0)}
R.check(
    "row 9: an outlet above wood top + margin is no mix: displacement and free heat 0, an evidence line says so",
    _wp_r9[80.0][:2] == (0.0, 0.0) and _wp_r9[77.1][:2] == (0.0, 0.0)
    and len(_wp_r9[80.0][3]) == 1 and len(_wp_r9[77.1][3]) == 1,
    repr(_wp_r9),
)
R.check(
    "row 9 null: at the margin's edge and inside the mix the law is today's, with no evidence line",
    _wp_r9[77.0][:2] == (1.0, 4.0) and _wp_r9[60.0][:2] == (0.5, 2.0)
    and _wp_r9[77.0][3] == [] and _wp_r9[60.0][3] == [],
    repr(_wp_r9),
)
# Rows 1, 4, 6, 7 at the detector: the law reads no layout, so a folded layout's observation is
# the 4-way one's; no outlet or no wood probes is F 0; E is unchanged by the guard.
_wp_both = _wp_mix(60.0, bottom=65.0)
R.check(
    "rows 1/4/6/7: both probes and a mix read today's law; no outlet is F 0; no wood probes F 0 and E None; "
    "the guard leaves E alone",
    _wp_both[:2] == (0.5, 2.0) and _wp_both[2] == round((70.0 - 47.0) * 1000.0 * _wp_eh.WATER_SPECIFIC_HEAT, 6)
    and _wp_mix(None)[:2] == (0.0, 0.0) and _wp_mix(60.0, top=None)[:3] == (0.0, 0.0, None)
    and _wp_mix(80.0)[2] == _wp_mix(60.0)[2] is not None,
    f"{_wp_both} {_wp_mix(None)} {_wp_mix(60.0, top=None)}",
)
# The guard's input domain: every outlet x hp x wood-top cell, the expected share a literal per row
# (L the no-mix line). Outlet None/below hp/mid/at top/top + margin/just past/far past; hp None, 45, or within
# the margin of the top (74); wood top None or 75. A fire is held by the override throughout.
_WP_OUT, _WP_HP = (None, 40.0, 60.0, 75.0, 77.0, 77.1, 90.0), (None, 45.0, 74.0)
_WP_GRID = {(75.0, None): "0 0 0 0 0 0 0", (75.0, 45.0): "0 0 .5 1 1 L L", (75.0, 74.0): "0 0 0 0 0 L L",
            (None, None): "0 0 0 0 0 0 0", (None, 45.0): "0 0 0 0 0 0 0", (None, 74.0): "0 0 0 0 0 0 0"}
_wp_grid_bad = [((top, hp, o), got, want) for (top, hp), row in _WP_GRID.items()
                for o, want in zip(_WP_OUT, row.split(), strict=True)
                if (got := (lambda r: "L" if r[3] else f"{r[0]:g}".lstrip("0") or "0")(_wp_mix(o, hp=hp, top=top))) != want]
R.check(
    "row 9 domain: all 42 outlet x hp x wood-top cells read their literal share; the no-mix line only past top + margin",
    sum(len(r.split()) for r in _WP_GRID.values()) == 42 and not _wp_grid_bad,
    repr(_wp_grid_bad),
)
# The line clears once the outlet is back inside the mix, so it describes this interval only.
_wp_det = ExternalHeatDetector(ExternalHeatConfig(enabled=True))
for _o in (80.0, 80.0, 60.0):
    _wp_det.update(ExternalHeatObservation(now=_WP_T0, override=True, outlet_temp=_o, wood_top=75.0, hp_tank_temp=45.0))
R.check(
    "row 9: the no-mix line is this interval's, not a residue (gone once the outlet reads a mix again)",
    _wp_det.state.evidence == ["user entity reports active"] and _wp_det.state.displacement == 0.5,
    repr(_wp_det.state.evidence),
)


def _wp_rise(rate, tank="dhw_temp", **flags):
    """Three bare observations 20 minutes apart, one tank rising ``rate`` degC/h: active per step."""
    det = ExternalHeatDetector(ExternalHeatConfig(enabled=True))
    return [det.update(ExternalHeatObservation(now=_WP_T0 + timedelta(minutes=20 * i), measured_power_kw=0.0, **{tank: 45.0 + rate * i / 3.0},
                                               **flags)).active for i in range(3)]


R.check(
    "an observation built without the refusal flags refuses nothing (both default False), and a rise exactly at "
    "min_rise_c_per_h (1.5) is still evidence while 1.2 is not",
    _wp_rise(3.0) == _wp_rise(3.0, "buffer_temp") == [False, False, True] and _wp_rise(1.5) == [False, False, True]
    and _wp_rise(1.2) == [False, False, False] and _wp_rise(3.0, dhw_rise_refused=True) == [False, False, False],
    f"{_wp_rise(3.0)} {_wp_rise(1.5)} {_wp_rise(1.2)}",
)


# The same through an inferred fire that stops rising: the state stays active, then fades, while no new
# evidence list replaces the last one, so without the per-update drop the no-mix line would pile up.
_wp_inf = ExternalHeatDetector(ExternalHeatConfig(enabled=True))
_wp_inf_lines = []
for _i, _t in enumerate((45.0, 46.0, 47.0, 47.0, 47.0, 47.0)):
    _st = _wp_inf.update(ExternalHeatObservation(now=_WP_T0 + timedelta(minutes=20 * _i), dhw_temp=_t, measured_power_kw=0.0,
                                                 outlet_temp=80.0, wood_top=75.0, hp_tank_temp=45.0))
    _wp_inf_lines.append((_st.active, _st.fading, sum(e.startswith(_wp_eh._NO_MIX) for e in _st.evidence)))
R.check(
    "row 9: an inferred fire held active and then fading carries one no-mix line per update, never a pile",
    _wp_inf_lines == [(False, False, 0), (False, False, 0), (True, False, 1), (True, False, 1),
                      (False, True, 1), (False, True, 1)],
    repr(_wp_inf_lines),
)


# Wood provenance: with the tanks joined the pump's flow charges the wood tank, so part of its energy is not the fire's.
from heatpump_optimizer.thermal_model import ThermalParameters as _WpTP  # noqa: E402

_WP_JOINED = _WpTP(mixing_valve_mode="manual", two_zone_enabled=True, wood_tank_configured=True,
                   topology_layout_override="two_tank_4way", wood_tank_volume=1000.0,
                   tank_coupling="joined", pump_inlet="joining_pipe")


def _wp_prov(plant, heat=6.0):
    """A fire that ends (entity) and fades while the wood tank cools 1 K per 6 min, the pump charging an
    80 C buffer at ``heat`` kW: (active, displacement, booked kW, fire share, as_dict) per update."""
    det = ExternalHeatDetector(ExternalHeatConfig(enabled=True, wood_tank_volume_l=1000.0, decay_minutes=90.0))
    out = []
    for i in range(6):
        top = 75.0 - i
        out.append(det.update(ExternalHeatObservation(
            now=_WP_T0 + timedelta(minutes=6 * i), override=(i == 0), outlet_temp=60.0, wood_top=top, wood_bottom=top,
            hp_tank_temp=45.0, space_demand_kw=4.0, buffer_temp=80.0, plant=plant, pump_heat_kw=heat)))
    return [(st.fading or st.active, st.displacement, st.free_heat_kw, st.fire_share, st.as_dict()) for st in out]


_wp_p, _wp_p0 = _wp_prov(_WP_JOINED), _wp_prov(None)
_wp_want = sum(d * 4.0 * f for _, d, _, f, _ in _wp_p)
R.check(
    "wood provenance (d): fading, joined, pump heat into the wood tank while it is debited: the booking is below the "
    "f = 1 one and sums to the fire-origin share of the draws",
    all(a for a, *_ in _wp_p) and all(p[2] <= q[2] + 1e-12 for p, q in zip(_wp_p, _wp_p0, strict=True))
    and _wp_p[-1][3] < 1.0 and _wp_p[-1][2] < _wp_p0[-1][2]
    and abs(sum(x[2] for x in _wp_p) - _wp_want) < 1e-6 and sum(x[2] for x in _wp_p) < sum(x[2] for x in _wp_p0),
    repr([(x[2], x[3]) for x in _wp_p]),
)
R.check(
    "wood provenance (d) perturbation: with no plant (separate tanks alike) the booking is today's f = 1, no provenance keys",
    all(x[3] == 1.0 and x[2] == x[1] * 4.0 and "fire_share" not in x[4] and "pump_origin_kwh" not in x[4]
        for x in _wp_p0) and "fire_share" in _wp_p[-1][4],
    repr(_wp_p0[-1]),
)
_wp_sep = _wp_prov(_WpTP(mixing_valve_mode="manual", two_zone_enabled=True, wood_tank_configured=True,
                          topology_layout_override="two_tank_4way", wood_tank_volume=1000.0,
                          tank_coupling="separate", pump_inlet="joining_pipe"))
R.check(
    "wood provenance null control: separate tanks book exactly as with no plant (f = 1, identical dicts)",
    [x[2:] for x in _wp_sep] == [x[2:] for x in _wp_p0], repr(_wp_sep[-1]),
)
_wp_fresh = ExternalHeatDetector(ExternalHeatConfig(enabled=True)).update(ExternalHeatObservation(
    now=_WP_T0, override=True, outlet_temp=60.0, wood_top=75.0, hp_tank_temp=45.0, space_demand_kw=4.0))
R.check(
    "wood provenance (j): a freshly constructed detector (a restart) books at fire_share 1.0, no fire_share key",
    _wp_fresh.fire_share == 1.0 and _wp_fresh.free_heat_kw == 2.0 and "fire_share" not in _wp_fresh.as_dict(),
    repr(_wp_fresh.as_dict()),
)


def _wp_hours(minutes, gap_min):
    """Pump-origin kWh after two updates ``gap_min`` apart, the detector's sample limit as the coordinator derives it at ``minutes``."""
    det = ExternalHeatDetector(ExternalHeatConfig(enabled=True, wood_tank_volume_l=1000.0, max_sample_hours=max(1.0, 1.5 * minutes / 60.0)))
    for at in (_WP_T0, _WP_T0 + timedelta(minutes=gap_min)):
        st = det.update(ExternalHeatObservation(now=at, outlet_temp=60.0, wood_top=50.0, wood_bottom=50.0, hp_tank_temp=45.0,
                                                buffer_temp=80.0, plant=_WP_JOINED, pump_heat_kw=6.0))
    return st.pump_origin_kwh


_wp_long = {k: _wp_hours(*k) for k in ((30, 30.1), (60, 60.1), (90, 90.1), (120, 120.1), (30, 61.0), (120, 240.0))}
R.check(
    "D6-s1-88: joined tanks credit the pump's heat over a cycle five seconds past its interval at every interval, so it is no "
    "longer booked as fire at 60 min and up; null control, 61 min at a 30 min interval and a four-hour gap credit none",
    all(v > 0.5 for v in list(_wp_long.values())[:4]) and list(_wp_long.values())[4:] == [0.0, 0.0], repr(_wp_long),
)

# The provenance arithmetic's own bounds, as values (mutation survivors of PR #4333 the detector runs above never reach).
from heatpump_optimizer.external_heat import (  # noqa: E402
    account_provenance as _wp_acc,
    fire_share_of as _wp_fs,
    pump_origin_after as _wp_poa,
)

_wp_after = {
    "debit": _wp_poa(4.0, 10.0, 5.0, 0.0, 0.25), "cap": _wp_poa(4.0, None, 5.0, 8.0, 0.5),
    "floor": _wp_poa(1.0, None, 5.0, -8.0, 0.5), "held": _wp_poa(1.0, float("inf"), float("inf"), 0.0, 0.25),
}
try:
    _wp_after["zero basis"] = _wp_poa(1.0, 0.0, -1.0, 0.0, 0.25)
except ZeroDivisionError as _wp_err:
    _wp_after["zero basis"] = type(_wp_err).__name__
R.check(
    "wood provenance: pump_origin_after debits pro rata with the tank's own fall (4 of 10 kWh, the tank at 5: 2), holds "
    "the result to [0, e], debits nothing for an energy that did not fall, and a zero previous energy is no debit basis",
    _wp_after == {"debit": 2.0, "cap": 5.0, "floor": 0.0, "held": 1.0, "zero basis": -1.0}, repr(_wp_after),
)
R.check(
    "wood provenance: fire_share_of is held to [0, 1] (a pump-origin figure above e or below 0); null: 1 of 4 kWh is 0.75",
    (_wp_fs(6.0, 5.0), _wp_fs(-1.0, 5.0), _wp_fs(1.0, 4.0)) == (0.0, 1.0, 0.75),
    repr((_wp_fs(6.0, 5.0), _wp_fs(-1.0, 5.0), _wp_fs(1.0, 4.0))),
)
try:
    _wp_empty = (_wp_fs(0.0, 0.0), _wp_fs(0.0, -1.0), _wp_fs(0.0, 1e-9))
except ZeroDivisionError as _wp_err:
    _wp_empty = type(_wp_err).__name__
R.check(
    "wood provenance: fire_share_of reads an empty or negative tank as all fire (1.0), never a division by its zero "
    "energy; null: a positive energy with no pump origin is 1.0 by the formula",
    _wp_empty == (1.0, 1.0, 1.0), repr(_wp_empty),
)


def _wp_acc_at(prev_dt_h, prev_e):
    """account_provenance's pump-origin kWh from 1 kWh at e = 20, the previous anchor ``prev_dt_h`` hours back."""
    obs = ExternalHeatObservation(now=_WP_T0, outlet_temp=60.0, wood_top=70.0, wood_bottom=70.0, hp_tank_temp=45.0,
                                  buffer_temp=80.0, plant=_WP_JOINED, pump_heat_kw=6.0)
    return _wp_acc(20.0, 1.0, (_WP_T0 - timedelta(hours=prev_dt_h), prev_e), obs)[0]


_wp_win = {"same instant": _wp_acc_at(0.0, 40.0), "half hour": _wp_acc_at(0.5, 20.0),
           "the horizon": _wp_acc_at(1.0, 20.0), "past it": _wp_acc_at(2.0, 20.0)}
R.check(
    "wood provenance: account_provenance credits the coupling over an interval within one hour, the hour itself "
    "inside; an anchor at the same instant or past the hour neither credits nor debits (the 1 kWh is kept)",
    _wp_win["same instant"] == 1.0 and _wp_win["past it"] == 1.0
    and 1.0 < _wp_win["half hour"] <= 20.0 and 1.0 < _wp_win["the horizon"] <= 20.0,
    repr(_wp_win),
)


def _wp_gap(missing=None, plant=_WP_JOINED, gap=1):
    """(pump-origin kWh, fire share) before, at the end of and after ``gap`` 15-minute cycles without one reading."""
    d, out = ExternalHeatDetector(ExternalHeatConfig(enabled=True, wood_tank_volume_l=500.0)), []
    for k in range(9 + gap):
        obs = dict(now=_WP_T0 + timedelta(minutes=15 * k), wood_top=60.0, wood_bottom=45.0, buffer_temp=70.0,
                   hp_tank_temp=35.0, outlet_temp=60.0, plant=plant, pump_heat_kw=8.0)
        if missing and 8 <= k < 8 + gap:
            obs[missing] = None
        d.update(ExternalHeatObservation(**obs))
        out.append((round(d.state.pump_origin_kwh, 6), round(d.state.fire_share, 6)))
    return out[7], out[7 + gap], out[8 + gap]


_WP_READINGS = ("pump_heat_kw", "buffer_temp", "hp_tank_temp", "wood_top")
_wp_gaps = {m: _wp_gap(m) for m in _WP_READINGS}
_wp_full = _wp_gap()
R.check(
    "wood provenance: a joined plant keeps its split through one cycle without any one of the four readings, and credits "
    "again after it (D14-s3-93); null: with every reading the same cycle credits the coupling",
    _wp_full[0][0] > 0.0 and _wp_full[1][0] > _wp_full[0][0]
    and all(v[0] == v[1] == _wp_full[0] and v[2][0] > v[1][0] for v in _wp_gaps.values()),
    f"{_wp_full} {_wp_gaps}",
)
_wp_long = _wp_gap("wood_top", gap=8)
R.check(
    "wood provenance: a tank unread for two hours keeps its split too, and the reading that ends the gap is past the "
    "hour's horizon, so it neither credits nor debits",
    _wp_long[0] == _wp_long[1] == _wp_long[2] == _wp_full[0], repr(_wp_long),
)
_wp_apart = replace(_WP_JOINED, tank_coupling="separate")
_wp_none = {m: _wp_gap(m, _wp_apart) for m in (None, *_WP_READINGS)}
R.check(
    "wood provenance: null: separate tanks hold no pump-origin energy and a fire share of 1, with or without a gap",
    set(_wp_none.values()) == {((0.0, 1.0),) * 3}, repr(_wp_none),
)


def _wp_unread(plant, **missing):
    """account_provenance from 10 of 40 kWh, half an hour later at 20 kWh."""
    obs = replace(ExternalHeatObservation(now=_WP_T0, outlet_temp=60.0, wood_top=70.0, wood_bottom=70.0,
                                          hp_tank_temp=45.0, buffer_temp=80.0, plant=plant, pump_heat_kw=6.0), **missing)
    return _wp_acc(20.0, 10.0, (_WP_T0 - timedelta(minutes=30), 40.0), obs)[:2]


_wp_debit = _wp_unread(_WP_JOINED, pump_heat_kw=None), _wp_unread(_WP_JOINED, buffer_temp=None), _wp_unread(_wp_apart)
R.check(
    "wood provenance: with the pump's heat or the buffer unread the pump-origin energy still falls with the tank "
    "(10 of 40 kWh, the tank at 20: 5); null: separate tanks book none of it",
    _wp_debit == ((5.0, 0.75), (5.0, 0.75), (0.0, 1.0)), repr(_wp_debit),
)


def _wp_held(plant):
    """The split of a detector holding 3 kWh and a half fire share when the tank's energy is unread."""
    obs = ExternalHeatObservation(now=_WP_T0, outlet_temp=60.0, buffer_temp=80.0, plant=plant, pump_heat_kw=6.0)
    return _wp_eh._split_wood_energy(None, (3.0, 0.5), (_WP_T0, 40.0), obs)


_wp_holds = _wp_held(_WP_JOINED), _wp_held(_wp_apart), _wp_held(replace(_WP_JOINED, mixing_valve_mode="none"))
R.check(
    "wood provenance: an unread tank keeps the split and its anchor while the tanks are joined; null: once they are "
    "separate, or joined on a plant without the two-tank model, the held split and the anchor are dropped",
    _wp_holds == ((3.0, 0.5, (_WP_T0, 40.0)), (0.0, 1.0, None), (0.0, 1.0, None)), repr(_wp_holds),
)


def _wp_fade(*minutes):
    """The confidence at each clock reading, minutes after the last active cycle, on one detector."""
    d, out = ExternalHeatDetector(ExternalHeatConfig(enabled=True, decay_minutes=90.0)), []
    d.state.last_active = _WP_T0
    for m in minutes:
        d._decay(_WP_T0 + timedelta(minutes=m))
        out.append((round(d.state.confidence, 4), d.state.fading))
    return out


_wp_back, _wp_ahead = _wp_fade(-60, -15, 30), _wp_fade(0, 0.5, 30, 90)
R.check(
    "external heat: a clock set back 60 minutes restarts the fade at full confidence, never above it, and it ends one "
    "window later (D1-s2-10); null: 0, half, 30 and 90 of 90 minutes on a steady clock count down from the first",
    _wp_back == [(1.0, True), (0.5, True), (0.0, False)] and _wp_ahead == [(1.0, True), (0.9944, True), (0.6667, True), (0.0, False)],
    f"{_wp_back} {_wp_ahead}",
)


def _wp_inlet(*readings):
    """The inlet reference per reading, on one parameter object, so its memo is asked too."""
    p, out = _BrTP(dhw_inlet_temp=10.0), []
    for value in readings:
        p.dhw_inlet_current = value
        out.append(p.dhw_inlet_reference)
    return out


_wp_inlets = _wp_inlet(True, 1.0, True, False), _wp_inlet("20", np.float32(20), np.int64(20), None, float("nan"))
R.check(
    "the hot-water inlet reads a boolean as no reading, also right after a real 1.0 degC (D7-s3-05); null: text, a "
    "numpy float32 or int64, None and NaN give the configured mean, and a float, an int and a float64 are read",
    _wp_inlets == ([10.0, 1.0, 10.0, 10.0], [10.0] * 5) and _wp_inlet(8.5, 7, np.float64(6.5)) == [8.5, 7.0, 6.5],
    repr(_wp_inlets),
)
_wp_typed = [_br_const.typed_number(v) for v in (True, False, "1", np.int64(1), None, 0, 2, 2.5)]
R.check(
    "typed_number itself refuses a boolean, text, a numpy int64 and None; null: 0, 2 and 2.5 pass as they are",
    _wp_typed == [None] * 5 + [0, 2, 2.5], repr(_wp_typed),
)


def _wp_cycle(*, dhw_rise=0.0, buffer_rise=0.0, heat=None, cooling=False, disinfect=None, steps=3):
    """A wood house's detector through the coordinator's own wiring: (active per step, last observation).

    The meter reads 0 and nothing is commanded, so the compressor reads off; each step is 20 minutes and a tank
    rises by ``*_rise`` degC per hour. ``heat`` is the cycle's PumpElectricHeat, ``cooling`` an
    observed cooling mode, ``disinfect`` the disinfection switch's state.
    """
    cfg = dict(wood_furnace_enabled=True, external_heat_detection_enabled=True, dhw_temp_entity="sensor.tank",
               buffer_tank_temp_entity="sensor.buffer", wood_tank_top_entity="sensor.wood_top")
    if disinfect is not None:
        cfg["dhw_disinfection_switch_entity"] = "switch.disinfect"
    coord = _t2_coord(**cfg)
    coord._pump_signals = PumpSignals(
        mode=pump_mode.MODES[pump_mode.MODE_COOL] if cooling else pump_mode.FULL_CAPABILITY,
        mode_observed=bool(cooling), electric_heat=heat or PumpElectricHeat())
    coord._measured_power = 0.0
    seen, real = [], coord._external_heat.update
    coord._external_heat.update = lambda obs: seen.append(obs) or real(obs)
    active = []
    try:
        for i in range(steps):
            now = _WP_T0 + timedelta(minutes=20 * i)
            _wp_dt.freeze(now)
            for ent, val in (("sensor.tank", 45.0 + dhw_rise * i / 3.0), ("sensor.buffer", 35.0 + buffer_rise * i / 3.0),
                             ("sensor.wood_top", 70.0)):
                coord.hass.states.set(ent, FakeState(f"{val}", last_updated=now, unit="°C"))
            if disinfect is not None:
                coord.hass.states.set("switch.disinfect", FakeState(disinfect, last_updated=now))
            coord._update_external_heat_detection(_nh_cm._live_reader(coord))
            active.append(coord._external_heat.state.active)
    finally:
        _wp_dt.freeze(None)
    return active, seen[-1]


_WP_ON = [False, False, True]  # the first sample has no rate; two confirmations activate
_WP_OFF = [False, False, False]
_wp_cells = {
    "base dhw": _wp_cycle(dhw_rise=3.0),
    "base buffer": _wp_cycle(buffer_rise=3.0),
    "booster dhw": _wp_cycle(dhw_rise=3.0, heat=PumpElectricHeat(dhw_booster=True)),
    "booster buffer": _wp_cycle(buffer_rise=3.0, heat=PumpElectricHeat(dhw_booster=True)),
    "booster off dhw": _wp_cycle(dhw_rise=3.0, heat=PumpElectricHeat(dhw_booster=False, backup_heater=False)),
    "disinfect on dhw": _wp_cycle(dhw_rise=3.0, disinfect="on"),
    "disinfect off dhw": _wp_cycle(dhw_rise=3.0, disinfect="off"),
    "disinfect unavailable dhw": _wp_cycle(dhw_rise=3.0, disinfect="unavailable"),
    "backup buffer": _wp_cycle(buffer_rise=3.0, heat=PumpElectricHeat(backup_heater=True)),
    "backup dhw": _wp_cycle(dhw_rise=3.0, heat=PumpElectricHeat(backup_heater=True)),
    "cooling buffer": _wp_cycle(buffer_rise=3.0, cooling=True),
    "cooling dhw": _wp_cycle(dhw_rise=3.0, cooling=True),
}
_wp_act = {k: v[0] for k, v in _wp_cells.items()}
R.check(
    "row 14: the hot-water booster or a disinfection program on, the meter at 0: the hot-water rise is no evidence "
    "and the buffer rise still is",
    _wp_act["booster dhw"] == _wp_act["disinfect on dhw"] == _WP_OFF and _wp_act["booster buffer"] == _WP_ON,
    repr(_wp_act),
)
R.check(
    "row 18: the backup heater on, the meter at 0, commanded off, buffer +3 degC/h: not evidence; the hot-water rise still is",
    _wp_act["backup buffer"] == _WP_OFF and _wp_act["backup dhw"] == _WP_ON,
    repr(_wp_act),
)
R.check(
    "row 19 (buffer half): an observed cooling mode refuses the buffer rise; the hot-water rise still activates, "
    "and the freeze reason is left to pump_signals",
    _wp_act["cooling buffer"] == _WP_OFF and _wp_act["cooling dhw"] == _WP_ON,
    repr(_wp_act),
)
R.check(
    "rows 14/18/19 null: no electric-heat flags, flags read False, a switch off or unreadable, no mode entity: "
    "both rises activate as at the base, and the observation carries no refusal",
    all(_wp_act[k] == _WP_ON for k in ("base dhw", "base buffer", "booster off dhw", "disinfect off dhw",
                                        "disinfect unavailable dhw"))
    and not any(_wp_cells[k][1].dhw_rise_refused or _wp_cells[k][1].buffer_rise_refused
                for k in ("base dhw", "base buffer", "booster off dhw", "disinfect off dhw")),
    repr(_wp_act),
)
# refused_rises' whole input domain, 108 cells: booster x disinfection (None/False/True each) for the
# hot-water flag, and backup heater x mode observed x cooling capability for the buffer flag. Each flag's
# truth table is a literal in its inputs' order, and each flag reads only its own inputs.
_WP_TRI = (None, False, True)
_WP_DHW_TABLE = "FFT FFT TTT"  # booster rows, disinfection columns
_WP_BUF_TABLE = "FF FT FF FT TT TT"  # backup x mode observed rows, cooling columns
_wp_rr_bad = []
for _bi, _bo in enumerate(_WP_TRI):
    for _di, _ds in enumerate(_WP_TRI):
        for _ki, _bk in enumerate(_WP_TRI):
            for _oi, _ob in enumerate((False, True)):
                for _ci, _cl in enumerate((False, True)):
                    _sig = PumpSignals(mode=pump_mode.MODES[pump_mode.MODE_COOL] if _cl else pump_mode.MODES[pump_mode.MODE_HEAT],
                                       mode_observed=_ob, electric_heat=PumpElectricHeat(backup_heater=_bk, dhw_booster=_bo))
                    _got = _wp_eh.refused_rises(_sig, _ds)
                    _want = {"dhw_rise_refused": _WP_DHW_TABLE.split()[_bi][_di] == "T",
                             "buffer_rise_refused": _WP_BUF_TABLE.split()[_ki * 2 + _oi][_ci] == "T"}
                    if _got != _want:
                        _wp_rr_bad.append(((_bo, _ds, _bk, _ob, _cl), _got))
R.check(
    "refused_rises over its whole domain (108 cells): the hot-water flag is booster or disinfection on, the buffer "
    "flag backup heater on or cooling observed, each a literal table, each blind to the other's inputs",
    len(_WP_TRI) ** 3 * 4 == 108 and not _wp_rr_bad,
    repr(_wp_rr_bad[:6]),
)
_wp_none = {"dhw_rise_refused": False, "buffer_rise_refused": False}
_WP_COOL = pump_mode.MODES[pump_mode.MODE_COOL]
R.check(
    "refused_rises: each input acts only on evidence (None and False refuse nothing; a cooling capability "
    "not observed refuses nothing), and each refuses only its own tank's rise",
    _wp_eh.refused_rises(PumpSignals(), None) == _wp_none
    and _wp_eh.refused_rises(PumpSignals(electric_heat=PumpElectricHeat(False, False)), False) == _wp_none
    and _wp_eh.refused_rises(PumpSignals(mode=_WP_COOL, mode_observed=False), None) == _wp_none
    and _wp_eh.refused_rises(PumpSignals(), True) == {"dhw_rise_refused": True, "buffer_rise_refused": False}
    and _wp_eh.refused_rises(PumpSignals(mode=_WP_COOL, mode_observed=True), None)
    == {"dhw_rise_refused": False, "buffer_rise_refused": True},
    "heatpump_optimizer.external_heat.refused_rises",
)


#: The instant every planted reading is aged from.
_IN_NOW = datetime(2026, 2, 1, 12, 0, tzinfo=timezone.utc)

R.section("flow heat is measured heat, placed in the heat-pump loop and guarded by the run (R11-OWNER-FLOW-METER-HEAT)")


def _in_reader(cfg, flow, unit="kg/s", sup="45.0", ret="40.0", extra=None):
    """A reader over a flow meter and the heat pump's two probes, all read a minute ago."""
    fresh = minutes_ago(1, _IN_NOW)
    states = {
        "sensor.flow": FakeState(flow, last_updated=fresh, unit=unit),
        "sensor.sup": FakeState(sup, last_updated=fresh, unit="°C"),
        "sensor.ret": FakeState(ret, last_updated=fresh, unit="°C"),
        **(extra or {}),
    }
    config = {
        _in_const.CONF_FLOW_METER_ENTITY: "sensor.flow",
        _in_const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup",
        _in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.ret",
        **cfg,
    }
    return _InReader(FakeHass(states), config, now=lambda: _IN_NOW), config


# R11-OWNER-FLOW-METER-HEAT (a): flow heat is a measured heat, ranked above the
# electrical signals rather than beneath them. 0.2 kg/s over 40 -> 35 degC is
# the production ``thermal_output_kw``'s figure on every arm; the base read
# ``None`` on the power and frequency arms.
_in_ah = _in.thermal_output_kw(0.2, 40.0, 35.0)


def _in_a(extra, run=None):
    r, cfg = _in_reader(extra, "0.2", unit="kg/s", sup="40.0", ret="35.0")
    return _in.read_heat_output_kw(r, cfg, run=run), _in_probe(cfg)


from heatpump_optimizer.thermal_model import probe_install as _in_probe  # noqa: E402

_in_a_arms = {
    "power": _in_a({_in_const.CONF_POWER_ENTITY: "sensor.p"}),
    "frequency": _in_a({_in_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}),
    "neither": _in_a({}),
}
R.check(
    "a flow meter with both probes reads its heat beside a power or frequency signal, "
    "and the install measures heat (flow_heat), on every arm",
    _in_ah is not None
    and all(kw == _in_ah and cap.measured_heat and cap.flow_heat for kw, cap in _in_a_arms.values()),
    f"{_in_ah} {_in_a_arms}",
)
_in_a_thermal = _in_a({_in_const.CONF_THERMAL_POWER_ENTITY: "sensor.th"})
_in_a_counter = _in_a({_in_const.CONF_HEAT_ENERGY_ENTITY: "sensor.hkwh"})
_in_a_noret = _in_reader({}, "0.2", unit="kg/s")
_in_a_noret[1].pop(_in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)
_in_a_both = _in_reader(
    {_in_const.CONF_HEAT_ENERGY_ENTITY: "sensor.hkwh", _in_const.CONF_THERMAL_POWER_ENTITY: "sensor.th"},
    "0.2", unit="kg/s", extra={"sensor.th": FakeState("4.0", last_updated=minutes_ago(1, _IN_NOW), unit="kW")})
_in_a_th = _in_reader({_in_const.CONF_THERMAL_POWER_ENTITY: "sensor.th"}, "0.2", unit="kg/s",
                      extra={"sensor.th": FakeState("4.0", last_updated=minutes_ago(1, _IN_NOW), unit="kW")})
R.check(
    "the thermal entity and the counter each outrank the flow meter and answer alone "
    "(an unread thermal entity is None, never the flow's figure); one probe is no flow heat",
    _in_a_thermal[0] is None and not _in_a_thermal[1].flow_heat and _in_a_thermal[1].measured_heat
    and _in_a_counter[0] is None and not _in_a_counter[1].flow_heat
    and _in.read_heat_output_kw(*_in_a_noret) is None
    and _in_const.CONF_FLOW_METER_ENTITY not in _in_a_noret[0].health.readings
    and _in.read_heat_output_kw(*_in_a_both) is None and _in.read_heat_output_kw(*_in_a_th) == 4.0
    and not _in_probe(_in_a_noret[1]).flow_heat and not _in_probe(_in_a_noret[1]).measured_heat,
    f"{_in_a_thermal} {_in_a_counter}",
)

# n2: an install whose measured heat is the flow meter's now gets the measured
# heat's three readings; the same config without the return probe keeps today's.
from heatpump_optimizer.thermal_model import UNMETERED_POWER_FREEZE as _IN_UPF  # noqa: E402

_in_n2 = _in_reader({}, "0.2")[1]
_in_n2_null = {k: v for k, v in _in_n2.items() if k != _in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY}
R.check(
    "n2: flow heat lifts the unmetered-power freeze for a measured interval and refuses a "
    "cop_sample with no reading; one probe short, the freeze stands and the sample is False",
    _in.replay_freeze(_IN_UPF, _in_n2, 3.0) is None
    and _in.replay_freeze(_IN_UPF, _in_n2, None) == _IN_UPF
    and _in_probe(_in_n2).cop_sample(None, False) is None
    and _in.replay_freeze(_IN_UPF, _in_n2_null, 3.0) == _IN_UPF
    and _in_probe(_in_n2_null).cop_sample(None, False) is False,
)

# (c) the run guard. ``metered_run``'s rule, every cell, and the reading table:
# stopped is 0.0 at any flow, a hot-water run past a space-side meter None with
# no problem, a metered run under 0.02 kg/s None with the ``no_flow`` problem.
_IN_SP, _IN_DHW = "space", "dhw"
_in_runs = {
    (r_, d_, s_): _in.metered_run(r_, d_, s_)
    for r_ in (None, False, True) for d_ in (None, _IN_SP, _IN_DHW) for s_ in (False, True)
}
_in_runs_want = {
    k: (None if k[0] is None else _in.RUN_STOPPED if not k[0]
        else _in.RUN_METERED if k[2] or k[1] == _IN_SP
        else None if k[1] is None else _in.RUN_UNSEEN)
    for k in _in_runs
}
R.check(
    "metered_run: unknown compressor None; stopped; running on a seen duty metered; "
    "running on hot water past a space-side meter unseen; an unknown duty there None",
    _in_runs == _in_runs_want
    and _in.metered_run(True, _IN_DHW, False) == _in.RUN_UNSEEN
    and _in.metered_run(True, _IN_DHW, True) == _in.RUN_METERED
    and _in.metered_run(False, _IN_SP, True) == _in.RUN_STOPPED,
    f"{_in_runs}",
)


def _in_c(flow, run, sees=False):
    extra = {_in_const.CONF_POWER_ENTITY: "sensor.p"}
    if sees:
        extra[_in_const.CONF_HEAT_METER_SEES_DHW] = True
    r, cfg = _in_reader(extra, flow, unit="kg/s")
    kw = _in.read_heat_output_kw(r, cfg, run=run)
    return kw, r.health.readings[_in_const.CONF_FLOW_METER_ENTITY].problem


_in_hi = _in.thermal_output_kw(0.3, 45.0, 40.0)
_in_cells = {
    ("metered", "0.0"): _in_c("0.0", _in.RUN_METERED),
    ("metered", "0.019"): _in_c("0.019", _in.RUN_METERED),
    ("metered", "0.02"): _in_c("0.02", _in.RUN_METERED),
    ("metered", "0.3"): _in_c("0.3", _in.RUN_METERED),
    ("stopped", "0.0"): _in_c("0.0", _in.RUN_STOPPED),
    ("stopped", "0.3"): _in_c("0.3", _in.RUN_STOPPED),
    ("unseen", "0.0"): _in_c("0.0", _in.RUN_UNSEEN),
    ("unseen", "0.3"): _in_c("0.3", _in.RUN_UNSEEN),
    ("none", "0.0"): _in_c("0.0", None),
    ("none", "0.3"): _in_c("0.3", None),
}
R.check(
    "the guard table: metered under 0.02 kg/s is None and no_flow, at or over it the drop "
    "rule; stopped is 0.0 at any flow (n3: idle at 0.3 reads 0.0); unseen is None with no "
    "problem; an unknown run is today's rule (0 flow a measured 0.0)",
    _in_cells[("metered", "0.0")] == (None, "no_flow")
    and _in_cells[("metered", "0.019")] == (None, "no_flow")
    and _in_cells[("metered", "0.02")] == (_in.thermal_output_kw(0.02, 45.0, 40.0), None)
    and _in_cells[("metered", "0.3")] == (_in_hi, None)
    and _in_cells[("stopped", "0.0")] == (0.0, None)
    and _in_cells[("stopped", "0.3")] == (0.0, None)
    and _in_cells[("unseen", "0.0")] == (None, None)
    and _in_cells[("unseen", "0.3")] == (None, None)
    and _in_cells[("none", "0.0")] == (0.0, None)
    and _in_cells[("none", "0.3")] == (_in_hi, None),
    f"{_in_cells}",
)
from types import SimpleNamespace as _InNs  # noqa: E402
from heatpump_optimizer.thermal_model import InstallCapability as _InCap  # noqa: E402


class _InBias:
    def observe_temps(self, supply, heat_output_kw=None, house_heat_kw=None, returned=None):
        self.seen = (supply, heat_output_kw)

    def observe_cop(self, cop, elec_kwh, turned=False):
        self.cop = (cop, elec_kwh, turned)


def _in_obs(flow, running, mode_key, live=True, sees=False, duty=None):
    extra = {_in_const.CONF_POWER_ENTITY: "sensor.p"}
    if sees:
        extra[_in_const.CONF_HEAT_METER_SEES_DHW] = True
    r, cfg = _in_reader(extra, flow, unit="kg/s")
    bias = _InBias()
    sig = _InNs(mode=_InNs(key=mode_key), mode_live=live, duty=duty)
    _in.observe_water(bias, r, cfg, running, sig)
    return bias.seen, r.health.readings[_in_const.CONF_FLOW_METER_ENTITY].problem


from heatpump_optimizer.pump_mode import MODE_DHW as _IN_DHWM, MODE_HEAT as _IN_HEAT  # noqa: E402
R.check(
    "observe_water resolves the run from the compressor's class, this cycle's mode read and the "
    "meter's side: running on heat at 0 flow is no_flow, stopped is 0.0, a hot-water run on a "
    "space-side meter None and no problem, a mode not read live today's rule; the supply is folded",
    _in_obs("0.0", True, _IN_HEAT) == ((45.0, None), "no_flow")
    and _in_obs("0.3", False, _IN_HEAT) == ((45.0, 0.0), None)
    and _in_obs("0.3", True, _IN_DHWM) == ((45.0, None), None)
    and _in_obs("0.0", True, _IN_DHWM, sees=True) == ((45.0, None), "no_flow")
    and _in_obs("0.0", True, _IN_HEAT, live=False) == ((45.0, 0.0), None)
    and _in_obs("0.3", None, _IN_HEAT) == ((45.0, _in_hi), None),
    f"{_in_obs('0.3', True, _IN_DHWM)}",
)
class _InRet(_InBias):
    def observe_temps(self, supply, heat_output_kw=None, house_heat_kw=None, returned=None):
        self.seen = (supply, returned)


def _in_ret(ret):
    """The (supply, return) observe_water hands the flow-bias holder: the charging fold's return bound."""
    r, cfg = _in_reader({}, "0.3", ret=ret)
    bias = _InRet()
    _in.observe_water(bias, r, cfg, True)
    return bias.seen


R.check(
    "R11-OWNER-TWO-TANK-COUPLING-COP: observe_water hands the return probe to the flow-bias holder beside the "
    "supply, the bound a space-charging sample is judged against; null: an unreadable return hands None",
    _in_ret("46.0") == (45.0, 46.0) and _in_ret("unavailable") == (45.0, None),
    f"{_in_ret('46.0')} {_in_ret('unavailable')}",
)
_in_role = {d: _in_obs("0.3", True, _IN_HEAT, duty=d) for d in ("dhw", "space", "idle", "defrost", None)}
R.check(
    "carry 886c2ffb (#4243): the flow meter's run reads the actual-duty role before the mode select: a "
    "hot-water reading under a live Heating select is the unseen run on a space-side meter, idle or defrost "
    "while running an unknown duty (as a compressor of unknown class); null: a heating reading, and none, "
    "read the select's metered run as at the base",
    _in_role["dhw"] == _in_obs("0.3", True, _IN_DHWM) and _in_role["dhw"][0][1] is None
    and _in_role["idle"] == _in_role["defrost"] == _in_obs("0.3", None, _IN_HEAT)
    and _in_role["space"] == _in_role[None] == ((45.0, _in_hi), None),
    str(_in_role),
)
R.check(
    "an InstallCapability built without flow_heat reads none (the default every direct caller gets)",
    _InCap(writes=frozenset(), measured_power=False, frequency=False).flow_heat is False,
)
R.check(
    "a frequency write alone duty-cycles a switch-plus-setpoint surface; without it that surface cannot",
    _InCap(writes=frozenset({"switch", "setpoint", "frequency"}), measured_power=False, frequency=False).can_duty_cycle()
    and not _InCap(writes=frozenset({"switch", "setpoint"}), measured_power=False, frequency=False).can_duty_cycle(),
)
# R12-SEAM-plant-shape (#4588): switch-only with no frequency cannot duty-cycle either;
# adding a setpoint must not remove duty-cycling (monotone in write surfaces).
from heatpump_optimizer.thermal_model import duty_cycle_realizable as _in_dcr, levels_clamped as _in_lc  # noqa: E402
_in_sw_cfg = {_in_const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"}
R.check(
    "switch-only without frequency cannot duty-cycle; setpoint-only and no-write can (#4588)",
    not _InCap(writes=frozenset({"switch"}), measured_power=False, frequency=False).can_duty_cycle()
    and not _InCap(writes=frozenset({"switch", "setpoint"}), measured_power=False, frequency=False).can_duty_cycle()
    and _InCap(writes=frozenset({"setpoint"}), measured_power=False, frequency=False).can_duty_cycle()
    and _InCap(writes=frozenset(), measured_power=False, frequency=False).can_duty_cycle()
    and _InCap(writes=frozenset({"switch"}), measured_power=False, frequency=True).can_duty_cycle()
    and not _InCap(writes=frozenset({"setpoint"}), measured_power=False, frequency=True, on_off=True).can_duty_cycle()
    and _in_lc(_in_sw_cfg)
    and not _in_dcr(_in_sw_cfg)
    and _in_dcr({**_in_sw_cfg, _in_const.CONF_COMPRESSOR_MODULATION: "modulating"})
    and not _in_dcr({**_in_sw_cfg, _in_const.CONF_COMPRESSOR_MODULATION: "on_off"}),
)
# The quiet-window floor: a silent cap under what a clamped pump runs at is dropped, as that
# would plan the window off; a modulating pump takes it, and a fraction of 1.0 caps nothing.
from heatpump_optimizer import quiet_windows as _in_qw  # noqa: E402
import datetime as _in_dt  # noqa: E402


def _in_quiet_cap(fraction, modulation):
    cfg = {**_in_sw_cfg, _in_const.CONF_QUIET_SILENT_WINDOWS: "00:00-23:59",
           _in_const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.silent",
           _in_const.CONF_SILENT_MODE_FRACTION: fraction, _in_const.CONF_COMPRESSOR_MODULATION: modulation,
           _in_const.CONF_HEAT_PUMP_MIN_POWER: 3.5, _in_const.CONF_HEAT_PUMP_MAX_POWER: 5.0}
    caps = _in_qw.compose_with_silent(
        None, cfg, None, _in_dt.datetime(2026, 1, 12, tzinfo=_in_dt.timezone.utc), 4, 0.25, 5.0).caps
    return None if caps is None else [float(c) for c in caps]


_in_quiet = {(f, m): _in_quiet_cap(f, m) for f in (0.3, 0.7, 1.0) for m in ("on_off", "modulating")}
R.check(
    "a quiet cap under an on/off pump's minimum power is dropped, one at it is kept, a modulating pump takes both",
    _in_quiet == {(0.3, "on_off"): None, (0.3, "modulating"): [3.0] * 4,
                  (0.7, "on_off"): [3.5] * 4, (0.7, "modulating"): [3.5] * 4,
                  (1.0, "on_off"): None, (1.0, "modulating"): None},
    str(_in_quiet),
)
# The clamp above is the plan's. It must not carry the unmetered freeze, which stops
# every learner, onto the plainest install there is: one power switch, no meter.
from heatpump_optimizer.thermal_model import learner_unmetered as _in_unmet  # noqa: E402
_in_sp_cfg = {_in_const.CONF_SPACE_SETPOINT_ENTITY: "number.flow"}
_in_onoff = {_in_const.CONF_COMPRESSOR_MODULATION: "on_off"}
_in_meter = {_in_const.CONF_POWER_ENTITY: "sensor.hp_power"}
_in_unmet_rows = {
    "switch": (_in_sw_cfg, False), "switch+meter": ({**_in_sw_cfg, **_in_meter}, False),
    "setpoint": (_in_sp_cfg, False), "nothing": ({}, False),
    "switch+setpoint": ({**_in_sw_cfg, **_in_sp_cfg}, True),
    "switch+setpoint+meter": ({**_in_sw_cfg, **_in_sp_cfg, **_in_meter}, False),
    "switch, on/off": ({**_in_sw_cfg, **_in_onoff}, True),
    "setpoint, on/off": ({**_in_sp_cfg, **_in_onoff}, True),
}
R.check(
    "a clamped switch-only install without a power meter keeps its learners; switch plus "
    "set-point and a declared on/off compressor still freeze (#4588)",
    all((_in_unmet(cfg) is not None) is frozen for cfg, frozen in _in_unmet_rows.values()),
    str({name: _in_unmet(cfg) for name, (cfg, _) in _in_unmet_rows.items()}),
)
_in_dhw_space = _in_c("0.0", _in.metered_run(True, _IN_DHW, False))
_in_dhw_seen = _in_c("0.0", _in.metered_run(True, _IN_DHW, True), sees=True)
R.check(
    "a hot-water run on a space-side meter at zero flow reads None and no problem; "
    "with the meter declared to see hot water the same flow is the no_flow problem",
    _in_dhw_space == (None, None) and _in_dhw_seen == (None, "no_flow"),
    f"{_in_dhw_space} {_in_dhw_seen}",
)
_in_dr, _in_dcfg = _in_reader({_in_const.CONF_POWER_ENTITY: "sensor.p"}, "0.3", unit="kg/s", sup="38.0")
R.check(
    "a metered run whose supply is no warmer than the return (defrost) stays None, no problem",
    _in.read_heat_output_kw(_in_dr, _in_dcfg, run=_in.RUN_METERED) is None
    and _in_dr.health.readings[_in_const.CONF_FLOW_METER_ENTITY].problem is None,
)

from heatpump_optimizer.flow_meter import needs_probes as _in_probes_rule  # noqa: E402

_IN_K = (_in_const.CONF_FLOW_METER_ENTITY, _in_const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
         _in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)
_in_full = dict(zip(_IN_K, ("sensor.flow", "sensor.sup", "sensor.ret")))
_IN_REFUSED = {"base": "flow_meter_needs_probes"}
R.check(
    "the options flow refuses a save that sets or clears one of the three keys into a flow sensor "
    "without both water probes; a cleared flow sensor saves; a save leaving all three as stored "
    "is not refused for a stored one (null control: all three save)",
    _in_probes_rule({_IN_K[0]: "sensor.flow"}, dict(_in_full)) == {}
    and _in_probes_rule({_IN_K[2]: None}, dict(_in_full)) == _IN_REFUSED
    and _in_probes_rule({_IN_K[0]: "sensor.flow"}, {_IN_K[1]: "sensor.sup"}) == _IN_REFUSED
    and _in_probes_rule({_IN_K[0]: None}, {_IN_K[0]: "sensor.flow"}) == {}
    and _in_probes_rule({_IN_K[0]: "sensor.flow"}, {_IN_K[0]: "sensor.flow"}) == {}
    and _in_probes_rule({"solar_radiation_entity": None}, {_IN_K[0]: "sensor.flow"}) == {},
)
# The measured_heat readers (``git grep -n "measured_heat\b" -- custom_components``)
# in accuracy.py and the coordinator's COP fold move with flow heat. They move
# as on a thermal-entity install: the heat-ask scale probe stops
# (``MeasuredCop._admits``). A release resets it (``ScaleProbe.reset``),
# dropping a due restore. The twin is the same install one probe short. 672 flat 1.5 kW asks drawn at 2.2 kW leave the
# window's evidence unobtainable (R11-OUTSIDE-SELF-SETTING-PUMP's run).
import random as _in_random  # noqa: E402

from harness import FakeEntry as _InEntry  # noqa: E402
from heatpump_optimizer import accuracy as _in_acc, draw_range as _in_drm  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _InCoord  # noqa: E402

_IN_COP_CFG = {
    "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
    "outdoor_temp_entity": "sensor.outdoor", _in_const.CONF_POWER_ENTITY: "sensor.pump_power",
    "heat_pump_max_power": 4.0, "heat_pump_min_power": 1.0,
}
_IN_COP_ST = {"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("8.0", unit="°C"),
              "sensor.pump_power": FakeState("2700", unit="W")}
_in_rng = _in_random.Random(7)
_in_flat = [(a, 2.2 * _in_rng.uniform(0.97, 1.03)) for a in (1.5 * _in_rng.uniform(0.98, 1.02) for _ in range(672))]


def _in_cop(cfg, pairs=_in_flat, until=None, heat=None):
    """A live coordinator on ``cfg`` fed ``pairs`` in the cycle's order (the draw fold,
    then the COP learner), its flow heat ``heat``; stops on the verdict ``until``."""
    c = cfg if isinstance(cfg, _InCoord) else _InCoord(FakeHass(dict(_IN_COP_ST)), _InEntry(data=dict(_IN_COP_CFG, **cfg)))
    for asked, drawn in pairs:
        c._current_action, c._measured_power = {"power": asked, "dhw_power": 0.0}, drawn
        c._current_state.outdoor_temperature, learners_of(c).flow_bias.heat_output_kw = 8.0, heat
        _in_drm.fold(c._accuracy.draw, drawn, c._commanded_split(), c._thermal_params,
                     frozen=False, distorted=False, defrost=False)
        learners_of(c)._learn_cop(c._accuracy.draw)
        if learners_of(c).measured_cop.scale_response == until:
            break
    return c


def _in_cop_end(c):
    m = learners_of(c).measured_cop
    return round(learners_of(c).cop_scale, 4), m.scale_response, m.refusal, m.probe.base, m.probe.restore_due


_in_n2_th = dict(_in_n2_null, **{_in_const.CONF_THERMAL_POWER_ENTITY: "sensor.th"})
_in_cop_runs = {k: _in_cop_end(_in_cop(cfg)) for k, cfg in
                (("flow", _in_n2), ("thermal", _in_n2_th), ("one probe", _in_n2_null))}
_in_unob = _in_cop(_in_n2_null)._accuracy.draw
# The frequency row reads no power, so its fold refuses before any reader (unreachable there).
_in_hz = _InCoord(FakeHass(dict(_IN_COP_ST)), _InEntry(data={
    k: v for k, v in dict(_IN_COP_CFG, **_in_n2, **{_in_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}).items()
    if k != _in_const.CONF_POWER_ENTITY}))
_in_hz._measured_power = None
_in_hz_fold = (learners_of(_in_hz)._fold_cop(_in_unob), learners_of(_in_hz).measured_cop.probe.dither.rows, learners_of(_in_hz).measured_cop.probe.base)
R.check(
    "the COP fold, _judge_ratio and _admits: 672 flat cycles reading no heat on a flow-heat install "
    "with a power meter probe nothing, like the thermal-entity twin (pending, no_heat_reading, the "
    "configured scale); one probe short, the probe runs and latches draw_off_ask; a frequency "
    "signal without a power meter refuses no_measured_power first",
    _in_drm.ask_evidence(_in_unob) == _in_drm.ASK_UNOBTAINABLE
    and not _in_acc.MeasuredCop._admits(_in_drm.ASK_UNOBTAINABLE, _in_unob, _in_probe(_in_n2).measured_heat)
    and _in_acc.MeasuredCop._admits(_in_drm.ASK_UNOBTAINABLE, _in_unob, _in_probe(_in_n2_null).measured_heat)
    and _in_cop_runs["flow"] == _in_cop_runs["thermal"] == (1.0, _in_acc.ASK_PENDING, "no_heat_reading", None, False)
    and _in_cop_runs["one probe"][1:3] == (_in_acc.ASK_IGNORED, _in_acc.COP_REFUSED_OFF_ASK)
    and _in_hz_fold == (_in_acc.COP_REFUSED_NO_POWER, 0, None),
    f"{_in_cop_runs} {_in_hz_fold}",
)


def _in_cop_upgrade(cfg, heat=None):
    """The previous release's store (the one-probe twin latched draw_off_ask, its scale at a
    dither level, the restore due) loaded on ``cfg`` with its window; one cycle."""
    src = _in_cop(_in_n2_null, until=_in_acc.ASK_IGNORED)
    c = _in_cop(cfg, pairs=[])
    learners_of(c).measured_cop, c._accuracy.draw = _in_acc.MeasuredCop.from_dict(learners_of(src).measured_cop.as_dict()), src._accuracy.draw
    learners_of(c)._apply_cop_scale(learners_of(src).cop_scale)
    loaded = _in_cop_end(c)
    return loaded, _in_cop_end(_in_cop(c, pairs=[(1.5, 2.2)], heat=heat))


_in_up = {k: _in_cop_upgrade(cfg) for k, cfg in (("flow", _in_n2), ("thermal", _in_n2_th), ("one probe", _in_n2_null))}
_in_up_heat = _in_cop_upgrade(_in_n2, heat=6.0)
R.check(
    "release and ScaleProbe.reset: a stored draw_off_ask latch owing its restore, loaded on a flow-heat "
    "install, resets the probe and drops the restore, the dither level kept, as the thermal-entity "
    "twin does; one probe short, the restore is paid; a cycle reading flow heat walks the scale",
    _in_up["flow"][0][1:] == (_in_acc.ASK_IGNORED, None, None, True)
    and _in_up["flow"][0][0] in (0.9325, 1.0724)
    and _in_up["flow"][1] == _in_up["thermal"][1] == (_in_up["flow"][0][0], _in_acc.ASK_PENDING, "tracking_gate", None, False)
    and _in_up["one probe"][1][0] == 1.0 and not _in_up["one probe"][1][4]
    and _in_up_heat[1][2] is None and _in_up_heat[1][0] != _in_up_heat[0][0],
    f"{_in_up} {_in_up_heat}",
)

_in_rec = {k: (learners_of(c).measured_cop.cop, learners_of(c).measured_cop.refusal) for k, c in (
    (k, _in_cop(cfg, pairs=[(1.5, 1.5)] * 3, heat=4.5)) for k, cfg in
    (("flow", _in_n2), ("thermal", _in_n2_th), ("one probe", _in_n2_null)))}
R.check(
    "cop_measured: cycles reading 4.5 kW of heat on 1.5 kW folded on a flow-heat install record the "
    "measured COP 3.0, as the thermal-entity twin; one probe short, nothing is recorded (the scale alone)",
    _in_rec == {"flow": (3.0, None), "thermal": (3.0, None), "one probe": (None, None)},
    f"{_in_rec}",
)

from pathlib import Path as _in_Path  # noqa: E402

_in_src = _in_Path(__file__).resolve().parent.parent.joinpath(
    "custom_components/heatpump_optimizer/coordinator.py").read_text()
R.check(
    "observe_water runs after this cycle's mode read and heat-energy observation, so its run "
    "state reads this cycle's duty",
    _in_src.count("self._learned.observe_water(reader") == 1
    and _in_src.index("_observe_heat_energy(self, reader, _mode_now)")
    < _in_src.index("self._learned.observe_water(reader")
    and _in_src.index("self._pump_signals = pump_arbiter.own(") < _in_src.index("self._learned.observe_water(reader"),
)


import asyncio  # noqa: E402
from types import SimpleNamespace  # noqa: E402

from harness import FakeEntry  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402
from heatpump_optimizer.dhw_learning import DhwProfileLearner as _TrLearner  # noqa: E402

from homeassistant.util import dt as _rc_dt  # noqa: E402
from heatpump_optimizer import const as _rc_const  # noqa: E402
from heatpump_optimizer import coordinator as _rc_cm  # noqa: E402
from heatpump_optimizer import heat_energy as _rc_he  # noqa: E402
from heatpump_optimizer import learning_freeze as _rc_lf  # noqa: E402
from heatpump_optimizer import pump_mode as _rc_pm  # noqa: E402
from heatpump_optimizer.inputs import InputReader as _RcReader  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

_RC_NOW = datetime(2026, 2, 1, 12, 0, tzinfo=timezone.utc)


def _rc_owner(params):
    """The learner's ``params``/``publish`` pair over one snapshot box, as ``_publish_params`` owns it."""
    box = [params]
    return {"params": lambda: box[0], "publish": lambda **fields: box.__setitem__(0, replace(box[0], **fields))}


R.section("a COP sensor answers alone for COP evidence, and the COP learner can be turned off (R11-OUTSIDE-COP-SOURCE part 2, #4002)")

# R11-OUTSIDE-COP-SOURCE part 2 (outside request #4002 by Markus8510): a COP
# sensor the user chooses (``flow_meter.read_cop``) is the COP evidence alone
# where configured, read once per cycle; on a heat-counter install its readings
# fold once per span as their electric-weighted mean. The switch
# ``cop_learning_enabled`` (Markus8510's comment on #4002) stops the learner.
# Null control throughout: an install without the keys folds as before (the
# heat-metered and inference arms below, and the unchanged checks above).
import asyncio  # noqa: E402

from heatpump_optimizer import coordinator as _cs_cm  # noqa: E402
from heatpump_optimizer.flow_lift import FlowCurveBias as _CsBias  # noqa: E402
from heatpump_optimizer.thermal_model import InstallCapability as _CsCap, probe_install as _cs_probe  # noqa: E402

_CS_COP = _in_const.CONF_COP_ENTITY
_CS_POWER = {_in_const.CONF_POWER_ENTITY: "sensor.hp_power"}
_CS_SENSOR = {**_CS_POWER, _CS_COP: "sensor.cop"}
_CS_BOUNDS = (LEARNERS_CODE.HOUSE_LOSS_MIN_SAMPLE_HOURS, _cs_cm.HOUSE_LOSS_MAX_SAMPLE_HOURS)


class _CsReader:
    """A reader holding one COP reading and no other slot; records each key asked."""

    def __init__(self, cop):
        self.cop, self.asked = cop, []

    def read(self, key):
        self.asked.append(key)
        value = self.cop if key == _CS_COP else None
        return _InNs(ok=value is not None, value=value)


_cs_cfg = {_CS_COP: "sensor.cop"}
_cs_reads = {v: _in.read_cop(_CsReader(v), _cs_cfg) for v in (0.49, 0.5, 3.4, 10.0, 10.01)}
_cs_unset = _CsReader(3.4)
R.check(
    "read_cop takes a reading inside 0.5..10 inclusive and none just outside; an unset slot is not read",
    _cs_reads == {0.49: None, 0.5: 0.5, 3.4: 3.4, 10.0: 10.0, 10.01: None}
    and _in.read_cop(_cs_unset, {}) is None and _cs_unset.asked == []
    and _in.read_cop(_CsReader(None), _cs_cfg) is None,
    f"{_cs_reads} asked {_cs_unset.asked}",
)
_cs_real = _InReader(FakeHass({"sensor.cop": FakeState("3.4", last_updated=minutes_ago(1, _IN_NOW))}),
                     _cs_cfg, now=lambda: _IN_NOW)
_cs_dead = _InReader(FakeHass({"sensor.cop": FakeState("3.4", last_updated=minutes_ago(600, _IN_NOW),
                                                       last_reported=minutes_ago(45, _IN_NOW))}),
                     _cs_cfg, now=lambda: _IN_NOW)
_cs_idle = _InReader(FakeHass({"sensor.cop": FakeState("0", last_updated=minutes_ago(1, _IN_NOW))}),
                     _cs_cfg, now=lambda: _IN_NOW)
R.check(
    "through the input reader a unitless COP state reads as itself; one re-reported and then silent "
    "past 30 min, and an idle 0, are no reading",
    _in.read_cop(_cs_real, _cs_cfg) == 3.4 and _in.read_cop(_cs_dead, _cs_cfg) is None
    and _in.read_cop(_cs_idle, _cs_cfg) is None,
    f"{_in.read_cop(_cs_real, _cs_cfg)!r} {_in.read_cop(_cs_dead, _cs_cfg)!r}",
)


def _cs_p(**cfg):
    return _cs_probe({**_CS_SENSOR, **cfg})


R.check(
    "probe_install: a COP sensor's ratio is measured unless marked an estimate, whatever the power "
    "meter's class; its hot-water flag is its own and falls back to the heat reading's",
    _cs_p().cop_measured(False) and not _cs_p().cop_measured(True)
    and not _cs_p(heat_pump_cop_source="estimate").cop_measured(False)
    and not _cs_probe({**_CS_POWER, _CS_COP: "sensor.pump_estimated_cop"}).cop_measured(False)
    and _cs_probe({"heat_pump_power_entity": "sensor.pump_estimated_power_draw", _CS_COP: "sensor.cop"}).cop_measured(False)
    and _cs_p(heat_meter_sees_dhw=True).cop_measured(True)
    and not _cs_p(heat_meter_sees_dhw=True, heat_pump_cop_sees_dhw=False).cop_measured(True)
    and _cs_p(heat_pump_cop_sees_dhw=True).cop_measured(True) and not _cs_p(heat_pump_cop_sees_dhw=True).heat_sees_dhw
    and not _cs_probe(_CS_POWER).cop_sensor and not _cs_probe({_CS_COP: ""}).cop_sensor,
)
_cs_bare = _CsCap(frozenset(), True, False)
_cs_health = _t2_coord(**_CS_SENSOR)
_cs_health._current_state.outdoor_temperature = 8.0
learners_of(_cs_health)._observe_cop_health(3.0, sensor=True)
R.check(
    "a capability built without the probe claims no COP sensor, no estimate and no hot-water cover; a "
    "sensor's health sample on the default curve keys the sensor's space baseline",
    (_cs_bare.cop_sensor, _cs_bare.cop_estimated, _cs_bare.cop_sees_dhw) == (False, False, False)
    and list(learners_of(_cs_health).cop_baseline) == [(2, "sensor")],
    f"{_cs_bare} {dict(learners_of(_cs_health).cop_baseline)}",
)
R.check(
    "the options flow refuses a COP sensor with neither a power meter nor a heat counter, judged only "
    "on a save that touches one of the three keys",
    _in.cop_entity_needs_power({_CS_COP: "sensor.cop"}, {}) == {"base": "cop_entity_needs_power"}
    and _in.cop_entity_needs_power({_CS_COP: "sensor.cop"}, _CS_POWER) == {}
    and _in.cop_entity_needs_power({_CS_COP: "sensor.cop"}, {"heat_pump_heat_energy_entity": "sensor.he"}) == {}
    and _in.cop_entity_needs_power({"heat_pump_cop_sees_dhw": True}, {_CS_COP: "sensor.cop"}) == {}
    and _in.cop_entity_needs_power({_in_const.CONF_POWER_ENTITY: None}, _CS_SENSOR) == {"base": "cop_entity_needs_power"},
)


def _cs_fold(ratio, heat=None, dhw=False, **cfg):
    """One interval through the fold's tail, the sensor reading ``ratio`` x the modelled COP (``None``: no reading).

    ``heat`` is a measured heat in units of the modelled COP x the 2 kW drawn.
    ``(refusal, scale before, scale after, samples, baseline, measured COP)``.
    """
    c = _t2_coord(**cfg)
    c._current_state.outdoor_temperature = 8.0
    model = c._thermal_model.compute_cop_dhw(8.0, 48.0) if dhw else c._thermal_model.compute_cop(8.0)
    before = learners_of(c).cop_scale
    refusal = learners_of(c)._fold_cop_evidence(2.0, 2.0, None if heat is None else heat * model * 2.0, (model, dhw, 48.0 if dhw else None),
                                   observed_cop=None if ratio is None else ratio * model)
    return refusal, before, learners_of(c).cop_scale, learners_of(c).cop_samples, dict(learners_of(c).cop_baseline), learners_of(c).measured_cop.cop


_cs_up, _cs_null = _cs_fold(1.2, **_CS_SENSOR), _cs_fold(1.0, **_CS_SENSOR)
_CS_THERMAL = {**_CS_POWER, _in_const.CONF_THERMAL_POWER_ENTITY: "sensor.heat"}
_cs_rank = _cs_fold(1.2, heat=0.8, **_CS_THERMAL, **{_CS_COP: "sensor.cop"})
_cs_heat = _cs_fold(None, heat=0.8, **_CS_THERMAL)
R.check(
    "a sensor reading 1.2 x the modelled COP targets 1.2 x the scale, and one reading the model leaves it "
    "(null control); over a heat meter reading 0.8 x the sensor answers, while the meter alone lowers it",
    abs(_in.cop_evidence(2.5, 2.0, 2.0, None, 1.0, 1.2 * 2.5)[1] - 1.2) < 1e-12
    and _in.cop_evidence(2.5, 2.0, 2.0, 4.0, 1.0, 3.0) == (3.0, 1.0 * 3.0 / 2.5)
    and _cs_up[0] is None and _cs_up[2] > _cs_up[1] and _cs_up[3] == 1
    and _cs_null[0] is None and abs(_cs_null[2] - _cs_null[1]) < 1e-12 and _cs_null[3] == 1
    and _cs_rank[0] is None and _cs_rank[2] == _cs_up[2]
    and _cs_heat[0] is None and _cs_heat[2] < _cs_heat[1],
    f"up {_cs_up[:4]} null {_cs_null[:4]} rank {_cs_rank[:4]} heat {_cs_heat[:4]}",
)
_CS_FLOW = {**_CS_POWER, _in_const.CONF_FLOW_METER_ENTITY: "sensor.flow",
            _in_const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup", _in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.ret"}
_CS_MAP = {"heat_pump_cop_map": "-7 2 7\n35 2.0 3.0 4.0\n55 1.5 2.2 3.0\n"}
_cs_flow_rank = _cs_fold(1.2, heat=0.8, **_CS_FLOW, **{_CS_COP: "sensor.cop"})
_cs_map_up, _cs_map_null = _cs_fold(1.2, **_CS_SENSOR, **_CS_MAP), _cs_fold(1.0, **_CS_SENSOR, **_CS_MAP)
R.check(
    "over flow-meter heat the sensor answers as over a thermal meter; under a performance map it trains "
    "the map's scale alike, and a reading equal to the map's COP leaves it (null)",
    _cs_flow_rank[0] is None and _cs_flow_rank[2] == _cs_up[2]
    and _cs_map_up[0] is None and _cs_map_up[2] == _cs_up[2]
    and _cs_map_null[0] is None and abs(_cs_map_null[2] - _cs_map_null[1]) < 1e-12,
    f"flow {_cs_flow_rank[:4]} map {_cs_map_up[:4]} null {_cs_map_null[:4]}",
)
# A sensor's COP carries the lift of the supply the machine ran at, as a heat
# reading's does, so the space reference is the law at that supply; without a
# reading (null) it is the plan's own price.
_cs_ref = _t2_coord(**_CS_SENSOR)
_cs_ref._current_state.outdoor_temperature = 8.0
learners_of(_cs_ref).flow_bias.last_supply_c = 45.0
_cs_ref_null = learners_of(_cs_ref)._cop_reference()[0]
learners_of(_cs_ref).flow_bias.cop_reading = 3.0
_cs_ref_read = learners_of(_cs_ref)._cop_reference()[0]
R.check(
    "a COP sensor's reading is judged at the supply it ran at, as a heat reading is; with no reading the "
    "reference is the plan's price (null)",
    _cs_ref_read == _cs_ref._thermal_model.compute_cop_dhw(8.0, 45.0) != _cs_ref_null
    and _cs_ref_null == _cs_ref._thermal_model.compute_cop(8.0)
    and _in.space_reference_cop(_cs_ref._thermal_model, 8.0, True, 45.0) == _cs_ref_read
    and _in.space_reference_cop(_cs_ref._thermal_model, 8.0, False, 45.0) == _cs_ref_null,
    f"read {_cs_ref_read!r} null {_cs_ref_null!r}",
)
_cs_dead_fold = _cs_fold(None, heat=1.1, **_CS_THERMAL, **{_CS_COP: "sensor.cop"})
_cs_infer = _cs_fold(None, **_CS_POWER)
R.check(
    "a configured sensor with no reading refuses no_cop_reading with a heat reading present, never "
    "falling back to the heat or the inference; with no sensor the inference still folds (null)",
    _cs_dead_fold[0] == "no_cop_reading" == _in_acc.COP_REFUSED_NO_COP
    and _cs_dead_fold[2] == _cs_dead_fold[1] and _cs_dead_fold[3] == 0
    and _cs_infer[0] is None and _cs_infer[3] == 1,
    f"dead {_cs_dead_fold[:4]} inference {_cs_infer[:4]}",
)
_cs_est = _cs_fold(1.2, **_CS_SENSOR, heat_pump_cop_source="estimate")
R.check(
    "an estimate-class sensor trains the scale but records no measured COP and no health-watch sample; "
    "a meter-class one records both, under the sensor's own baseline, apart from a heat meter's",
    _cs_est[0] is None and _cs_est[2] == _cs_up[2] and _cs_est[3] == 1 and _cs_est[4] == {} and _cs_est[5] is None
    and list(_cs_up[4]) == [(2, "sensor")] and _cs_up[5] is not None
    and list(_cs_fold(None, heat=1.2, **_CS_THERMAL)[4]) == [(2, False)],
    f"estimate {_cs_est} meter {_cs_up[4]} {_cs_up[5]}",
)
_cs_bands = {(b["outdoor_c"], b["hot_water"]) for b in _cs_cm.machine_evidence(
    {(2, "sensor:dhw"): [3.0, 6], (1, "sensor"): [3.0, 6], (0, True): [3.0, 6], (-1, False): [3.0, 6]}, 0)["bands"]}
R.check(
    "the grade's evidence reads a COP sensor's hot-water baseline as hot water and its space one as space, "
    "as it reads a heat meter's",
    _cs_bands == {(6, True), (3, False), (0, True), (-3, False)}, f"{sorted(_cs_bands)}",
)
_cs_dhw = {f: _cs_fold(1.0, dhw=True, **_CS_SENSOR, **cfg)[4] for f, cfg in (
    ("own on", {"heat_pump_cop_sees_dhw": True}), ("falls back", {"heat_meter_sees_dhw": True}),
    ("own off", {"heat_meter_sees_dhw": True, "heat_pump_cop_sees_dhw": False}), ("unset", {}))}
R.check(
    "a hot-water interval records the sensor's hot-water baseline only where its own flag, or the heat "
    "reading's it falls back to, says it sees that circuit",
    {k: list(v) for k, v in _cs_dhw.items()} == {
        "own on": [(2, "sensor:dhw")], "falls back": [(2, "sensor:dhw")], "own off": [], "unset": []},
    f"{_cs_dhw}",
)
_cs_obs = {k: _t2_coord(**cfg)._learning_view()["cop_observability"] for k, cfg in (
    ("sensor", _CS_SENSOR), ("sensor estimate", {**_CS_SENSOR, "heat_pump_cop_source": "estimate"}),
    ("sensor, no electric figure", {_CS_COP: "sensor.cop"}), ("power alone", _CS_POWER), ("thermal power", _CS_THERMAL))}
R.check(
    "the published observability names a COP sensor, metered or an estimate; without an electric figure "
    "it still needs a meter; an install without one reads as before (null control)",
    _cs_obs == {"sensor": "sensor", "sensor estimate": "sensor_estimate", "sensor, no electric figure": "no_electric_meter",
                "power alone": "not_measurable", "thermal power": "heat_metered"},
    f"{_cs_obs}",
)
_cs_off = _t2_coord(**_CS_SENSOR, cop_learning_enabled=False)
_cs_nopower = _t2_coord()
_cs_on, _cs_onoff = _t2_coord(**_CS_SENSOR), _t2_coord(**_CS_SENSOR, cop_learning_enabled=False)
_cs_map_off = _t2_coord(**_CS_SENSOR, **_CS_MAP, cop_learning_enabled=False)


def _cs_learn(c):
    learners_of(c)._learn_cop(None)
    return learners_of(c).measured_cop.refusal


learners_of(_cs_on)._load_scalars({"cop_scale": 1.3, "cop_samples": 40})
learners_of(_cs_onoff)._load_scalars({"cop_scale": 1.3, "cop_samples": 40})
R.check(
    "the COP learner turned off refuses every interval, before the power check, and loads no learned "
    "scale: the plan prices the configured one; on, the stored scale loads (null)",
    _cs_learn(_cs_off) == "cop_learning_off" == _in_acc.COP_REFUSED_LEARNING_OFF
    and _cs_learn(_cs_nopower) == "no_measured_power"
    and (learners_of(_cs_on).cop_scale, learners_of(_cs_on).cop_samples) == (1.3, 40)
    and (learners_of(_cs_onoff).cop_scale, learners_of(_cs_onoff).cop_samples) == (_cs_onoff._config.cop_scale, 0)
    and _cs_onoff._thermal_params.cop_scale == _cs_onoff._config.cop_scale
    and _cs_learn(_cs_map_off) == "cop_learning_off" and _cs_map_off._thermal_params.cop_map is not None
    and _cs_map_off._thermal_params.cop_scale == _cs_map_off._config.cop_scale,
    f"loads on {(learners_of(_cs_on).cop_scale, learners_of(_cs_on).cop_samples)} off {(learners_of(_cs_onoff).cop_scale, learners_of(_cs_onoff).cop_samples)}",
)

# The fold before the tail: on a COP-sensor install no interval is judged on
# draw tracking and the ask probe never runs, read or not (InstallCapability.reads_cop,
# FlowCurveBias.observed). The null is the same one-probe-short install without the
# sensor, whose 672 flat cycles probe and latch draw_off_ask (the check above).
_CS_N2 = dict(_in_n2_null, **{_CS_COP: "sensor.cop"})
_cs_dead_run = _in_cop_end(_in_cop(_CS_N2))
_cs_live_c = _in_cop(_CS_N2, pairs=[])
learners_of(_cs_live_c).flow_bias.cop_reading = 3.0
_cs_live_run = _in_cop_end(_in_cop(_cs_live_c, pairs=_in_flat[:40]))
R.check(
    "a COP-sensor install never judges draw tracking or probes the ask: 672 flat cycles off the ask with "
    "a dead sensor refuse no_cop_reading at the configured scale, the probe idle; with a reading each "
    "cycle folds it; without the sensor the same cycles probe and latch draw_off_ask (null)",
    _cs_dead_run == (1.0, _in_acc.ASK_PENDING, "no_cop_reading", None, False)
    and learners_of(_cs_live_c).cop_samples == 40 and _cs_live_run[2] is None and _cs_live_run[0] != 1.0
    and _in_cop_runs["one probe"][1:3] == (_in_acc.ASK_IGNORED, _in_acc.COP_REFUSED_OFF_ASK),
    f"dead {_cs_dead_run} live {_cs_live_run} samples {learners_of(_cs_live_c).cop_samples}",
)
# n6: a held interval released later folds at its own scale and never takes the
# cycle's sensor reading: the tail reads none itself.
_cs_held = _t2_coord(**_CS_SENSOR)
learners_of(_cs_held).flow_bias.cop_reading = 3.0
_cs_held_model = _cs_held._thermal_model.compute_cop(8.0)
R.check(
    "a released held interval on a COP-sensor install never folds the cycle's reading: it refuses no_cop_reading",
    learners_of(_cs_held)._fold_cop_evidence(2.0, 2.0, None, (_cs_held_model, False, None), 1.0) == "no_cop_reading"
    and learners_of(_cs_held).cop_samples == 0,
)


def _cs_unusable(state):
    """One interval whose COP sensor state ``state`` (``None``: no reading) is read through the InputReader
    into the fold. Returns ``(refusal, frozen tally, freeze reason, steps run)``, the steps the held-interval
    release and the probe's owed scale, spied: a frozen cycle runs neither."""
    reader = _InReader(FakeHass({"sensor.cop": state} if state else {}), _CS_SENSOR, now=lambda: _IN_NOW)
    c = _t2_coord(**_CS_SENSOR)
    c._current_state.outdoor_temperature = 8.0
    c._current_action, c._measured_power = {"power": 2.0}, 2.0
    _in.observe_water(learners_of(c).flow_bias, reader, c.effective_config, None, None, heat_energy.meter_of(c), 2.0)
    c._input_health, steps, mc = reader.health, [], learners_of(c).measured_cop
    release, owed = mc.release, mc.owed_scale
    mc.release = lambda *a, **k: steps.append("release") or release(*a, **k)
    mc.owed_scale = lambda *a, **k: steps.append("probe") or owed(*a, **k)
    refusal = learners_of(c)._fold_cop(None)
    return refusal, mc.frozen_refusals, c._learning_frozen(_CS_COP), steps


# An unavailable, stale or missing COP sensor is an unusable input: the shared learning freeze
# refuses the cycle (CONF_COP_ENTITY among the fold's keys) before any held interval is
# released or the probe steps. A reading that reads but is out of 0.5..10 (an idle 0)
# is no freeze: it refuses no_cop_reading in the tail.
_cs_unus = {k: _cs_unusable(s) for k, s in (
    ("unavailable", FakeState("unavailable", last_updated=minutes_ago(1, _IN_NOW))), ("missing", None),
    ("stale", FakeState("3.4", last_updated=minutes_ago(600, _IN_NOW), last_reported=minutes_ago(45, _IN_NOW))),
    ("idle 0", FakeState("0", last_updated=minutes_ago(1, _IN_NOW))),
    ("live", FakeState("3.4", last_updated=minutes_ago(1, _IN_NOW))))}
R.check(
    "an unavailable, stale or missing COP sensor read through the input reader freezes the COP fold on its own key "
    "(learners_frozen, the reason naming heat_pump_cop_entity, the frozen tally counted) and runs no held "
    "release nor probe step; an idle 0 refuses no_cop_reading unfrozen, and a live reading folds (null)",
    all(_cs_unus[k][0] == _in_acc.COP_REFUSED_FROZEN and _cs_unus[k][1] == 1 and _cs_unus[k][3] == []
        and (_cs_unus[k][2] or "").endswith(":" + _CS_COP) for k in ("unavailable", "stale", "missing"))
    and _cs_unus["stale"][2] == "stale:" + _CS_COP
    and _cs_unus["idle 0"][:3] == ("no_cop_reading", 0, None) and _cs_unus["idle 0"][3] == ["release", "probe"]
    and _cs_unus["live"][:3] == (None, 0, None) and _cs_unus["live"][3] == ["release", "probe"],
    f"{_cs_unus}",
)

# The span's figure: readings 3, 4, 5 at 1, 1, 2 kWh read 4.25, where an
# unweighted mean reads 4.0 and the last reading 5.0 (the design's null 5).
_cs_b = _CsBias()
_cs_open = []
for _cs_cop, _cs_kwh in ((3.0, 1.0), (4.0, 1.0), (5.0, 2.0), (9.0, None), (9.0, 0.0)):
    _cs_b.observe_cop(_cs_cop, _cs_kwh)
    _cs_open.append(_cs_b.span_cop)
_cs_b.observe_cop(None, 3.0, turned=True)
_cs_span = _cs_b.span_cop
_cs_b.observe_cop(6.0, 1.0, turned=True)
R.check(
    "the span's sensor COP is the electric-weighted mean, read only at its turn; a reading without "
    "electricity weighs nothing; the next span starts empty, and the persisted flow bias carries none of it",
    _cs_span == 4.25 and _cs_open == [None] * 5 and _cs_b.span_cop == 6.0 and _CsBias().span_cop is None
    and _cs_b.as_dict() == {"bias_k": 0.0, "samples": 0},
    f"{_cs_span!r} open {_cs_open} next {_cs_b.span_cop!r}",
)
_cs_m = heat_energy.HeatEnergyMeter()
for _cs_h, _cs_e in ((0.0, 100.0), (0.5, 100.8), (1.0, 100.5)):
    _cs_m.observe_counters(_IN_NOW + timedelta(hours=_cs_h), 10.0 + _cs_h, _cs_e, configured=True,
                           cadence_h=0.5, bounds_h=_CS_BOUNDS, max_heat_kw=30.0)
    if _cs_h == 0.5:
        _cs_cyc = (_cs_m.cycle_elec_kwh(3.0), _cs_m.cycle_elec_kwh(None))
_cs_still = heat_energy.HeatEnergyMeter()
for _cs_h in (0.0, 0.5):
    _cs_still.observe_counters(_IN_NOW + timedelta(hours=_cs_h), 10.0, 100.0, configured=True,
                               cadence_h=0.5, bounds_h=_CS_BOUNDS, max_heat_kw=30.0)
R.check(
    "a cycle's electricity is the power reading over the cycle, else the electric counter's step (0 kWh "
    "for a counter that held); a counter running backwards, or no figure at all, is none",
    _cs_cyc[0] == 1.5 and abs(_cs_cyc[1] - 0.8) < 1e-9 and _cs_m.cycle_elec_kwh(None) is None
    and _cs_still.cycle_elec_kwh(None) == 0.0
    and heat_energy.HeatEnergyMeter().cycle_elec_kwh(2.0) is None,
    f"{_cs_cyc} backwards {_cs_m.cycle_elec_kwh(None)!r} held {_cs_still.cycle_elec_kwh(None)!r}",
)


def _cs_counter(cycles, power=True, energy=True, first=None, **cfg):
    """Counter spans with a COP sensor through ``observe_water`` and the span close, as a cycle runs them.

    ``cycles``: ``(COP reading, kW drawn)`` per cycle, from the opening read; a
    span closes every second cycle after it. ``first``: ``"frozen"`` makes the
    first span an unplanned charge, ``"refused"`` resets its heat counter.
    Returns the coordinator and each cycle's ``(refusal, measured COP)``.
    """
    c = _t2_coord(**(_CS_POWER if power else {}), **({"heat_pump_energy_entity": "sensor.e"} if energy else {}),
                  heat_pump_heat_energy_entity="sensor.he", heat_pump_cop_entity="sensor.cop", **cfg)
    c._current_state.outdoor_temperature = 8.0
    c._current_action = {"power": 2.0}
    m, heat, elec, out = heat_energy.meter_of(c), 100.0, 50.0, []
    for i, (cop, kw) in enumerate(cycles):
        at = _IN_NOW + timedelta(hours=0.5 * i)
        heat += 3.0 * kw * 0.5  # the counter's own heat: the sensor answers for the COP
        elec += kw * 0.5
        if first == "refused" and i == 2:
            heat -= 50.0
        m.observe_counters(at, heat, elec if energy else None, configured=True, cadence_h=0.5,
                           bounds_h=_CS_BOUNDS, max_heat_kw=60.0)
        m.tank_c = (m.tank_c[1], 40.0 + (10.0 if first == "frozen" and i == 2 else 0.0))
        c._measured_power = kw if power else None
        _in.observe_water(learners_of(c).flow_bias, _CsReader(cop), c.effective_config, None, None, m, c._measured_power)
        learners_of(c)._last_house_sample, learners_of(c)._last_house_sample_time = replace(c._current_state), at
        learners_of(c)._learn_cop()
        asyncio.run(learners_of(c)._async_learn_span({"cop": learners_of(c).measured_cop.refusal == _in_acc.COP_REFUSED_SPAN_OPEN}))
        out.append((learners_of(c).measured_cop.refusal, learners_of(c).measured_cop.cop))
    return c, out


# The opening read's reading is before the span; then 3.0 at 2 kW and 5.0 at
# 6 kW: (3 x 1 + 5 x 3) / 4 = 4.5 (unweighted 4.0, last 5.0).
_CS_ONE = [(7.0, 2.0), (3.0, 2.0), (5.0, 6.0)]
_cs_w = {k: _cs_counter(_CS_ONE, **kw)[1][-1] for k, kw in (("power", {}), ("counter only", {"power": False}))}
_cs_dead_span = _cs_counter([(None, 2.0)] * 3)[1][-1]
R.check(
    "a counter span folds the sensor's electric-weighted mean once, at its close, weighed by the power "
    "reading or, without one, the electric counter's step; a span with no reading refuses no_cop_reading",
    _cs_w == {"power": (None, 4.5), "counter only": (None, 4.5)}
    and _cs_dead_span[0] == "no_cop_reading",
    f"{_cs_w} dead {_cs_dead_span}",
)
# A first span frozen (an unplanned charge) or refused (its counter reset) still
# takes its readings, 9.0 each, so the next span reads its own 3.0 alone.
_CS_TWO = [(7.0, 2.0), (9.0, 2.0), (9.0, 2.0), (3.0, 2.0), (3.0, 2.0)]
_cs_next = {k: _cs_counter(_CS_TWO, first=k)[1] for k in ("frozen", "refused", None)}
_cs_span_off = _cs_counter(_CS_TWO, cop_learning_enabled=False)
R.check(
    "with the COP learner off no counter span folds: every cycle and every span close reads cop_learning_off",
    _cs_span_off[1] == [("cop_learning_off", None)] * 5 and learners_of(_cs_span_off[0]).cop_samples == 0,
    f"{_cs_span_off[1]}",
)
R.check(
    "a span frozen or refused at its close still drops its readings, so the next span folds its own alone",
    _cs_next["frozen"][2][0] == "learners_frozen" and _cs_next["frozen"][4] == (None, 3.0)
    and _cs_next["refused"][2][0] == "counter_reset" and _cs_next["refused"][4] == (None, 3.0)
    and _cs_next[None][2] == (None, 9.0) and _cs_next[None][4] == (None, 3.0),
    f"{_cs_next}",
)

# The same spans through the coordinator's own cycle read (``_update_current_state``,
# its one ``observe_water`` call), the entities on the fake bus: the meter and the
# power reading reach the flow bias only through that call's arguments (review
# 9c643e3b7685, M2). D12 rows: a power meter without an electric counter weighs by
# the power reading, a counter without a power meter by its step; null control, no
# COP sensor publishes no span figure.
_CS_T0 = datetime(2026, 1, 10, 12, 0, tzinfo=UTC)


def _cs_cycle_read(cycles, power=True, energy=True, sensor=True):
    """Each cycle's ``(span COP, span turned)`` from ``_update_current_state`` at 30-minute steps."""
    c = _t2_coord(**(_CS_POWER if power else {}), **({"heat_pump_energy_entity": "sensor.e"} if energy else {}),
                  heat_pump_heat_energy_entity="sensor.he", **({_CS_COP: "sensor.cop"} if sensor else {}))
    heat, elec, out = 100.0, 50.0, []
    try:
        for i, (cop, kw) in enumerate(cycles):
            at = _CS_T0 + timedelta(minutes=30 * i)
            _wp_dt.freeze(at)
            heat, elec = heat + 3.0 * kw * 0.5, elec + kw * 0.5
            for ent, val, unit in (("sensor.hp_power", kw, "kW"), ("sensor.he", heat, "kWh"),
                                   ("sensor.e", elec, "kWh"), ("sensor.cop", cop, None)):
                c.hass.states.set(ent, FakeState(f"{val}", last_updated=at, unit=unit))
            asyncio.run(c._update_current_state())
            out.append((learners_of(c).flow_bias.span_cop, heat_energy.meter_of(c).span_turned))
    finally:
        _wp_dt.freeze(None)
    return out


_cs_read = {k: _cs_cycle_read(_CS_ONE, **kw) for k, kw in (
    ("power", {"energy": False}), ("counter only", {"power": False}), ("both", {}),
    ("neither", {"power": False, "energy": False}), ("no sensor", {"sensor": False}))}
R.check(
    "the coordinator's cycle read weighs the sensor's readings into the counter span through observe_water: "
    "its close publishes 4.5 by the power reading, by the electric counter, or by both; with neither "
    "no cycle has electricity and the span publishes none; null control, no COP sensor publishes none (review "
    "9c643e3b7685, M2)",
    _cs_read["power"] == _cs_read["counter only"] == _cs_read["both"] == [(None, True), (None, False), (4.5, True)]
    and _cs_read["neither"] == _cs_read["no sensor"] == [(None, True), (None, False), (None, True)],
    f"{_cs_read}",
)

# The scale's EWMA step (``flow_meter.cop_scale_step``, the COP fold's tail): the clip is a share of the
# scale, so at scale 2 one sample moves it 0.1 either way; the in-band step is the plain EWMA (null).
from heatpump_optimizer.flow_meter import cop_scale_step as _cs_step  # noqa: E402

_cs_steps = (_cs_step(2.0, 4.0, 0.1, 0.05), _cs_step(2.0, 0.0, 0.1, 0.05), _cs_step(2.0, 2.5, 0.1, 0.05))
R.check(
    "the COP scale's step is clipped to max_step times the scale, not max_step itself: at scale 2 a "
    "far target moves it to 2.1 or 1.9; null control, a target in band takes the plain EWMA step to 2.05",
    all(abs(got - want) < 1e-12 for got, want in zip(_cs_steps, (2.1, 1.9, 2.05))),
    f"{_cs_steps}",
)


R.section("#3769 R11-RECUT-dhw-charge-heat: a charge the plan never flagged, read by its metered heat")

# D2-s3-08's unflagged arm. The readings and the plan's flag are the same for a
# self-setting pump's own charge with its start dip and for a real draw that
# triggers the charge (m5_tankfall's unplanned_inputs_equal_draw_then_charge);
# the hot-water heat the counter delivered is not. The trace is m5_tankfall's on
# a separate tank: 10-minute samples, a 4 K fall reaching sample 2, the reading
# flat to sample 3, then four 3 K climbs to sample 7. ``dip``: the tank lost
# nothing, so the charge's heat lifts it 8 K; ``draw``: it lost 4 K, lifted 12 K.

_UF_DT_H = 10 / 60


def _uf_run(temps, steps, flagged=(), occupied_k=None, external=False, start=None, minutes=10,
            plant_k=None, gap_k=None):
    """The production learner over ``temps`` at ``minutes`` samples, sample k handed ``steps(k, lrn)``:
    sample ``occupied_k`` away, ``plant_k`` plant-frozen, and samples from ``gap_k`` on 7 h late."""
    state = {"heating": False, "k": 0}
    lrn = _TrLearner(
        FakeHass(), "uf", **_rc_owner(ThermalParameters(dhw_enabled=True)),
        frozen=lambda key, sample=_rc_lf.Sample.ROOM_AIR, evidence=_rc_lf.NO_EVIDENCE, since=None: (
            "away" if state["k"] == occupied_k and sample != _rc_lf.Sample.PLANT
            else "plant" if state["k"] == plant_k and sample == _rc_lf.Sample.PLANT
            else _rc_lf.reason(_rc_lf.Facts(), (key,), sample, evidence)),
        heating_active=lambda: state["heating"], external_heat_active=lambda: external,
    )
    t0 = start or datetime(2026, 1, 14, 6, 0, tzinfo=timezone.utc)
    try:
        for k, temp in enumerate(temps):
            _rc_dt.freeze(t0 + timedelta(minutes=minutes * k, hours=7 if gap_k is not None and k >= gap_k else 0))
            state["heating"], state["k"] = k in flagged, k
            asyncio.run(lrn.async_learn_dynamics(temp, steps(k, lrn) if k else None))
    finally:
        _rc_dt.freeze(None)
    return lrn


def _uf_booked(lrn):
    return round(lrn.draw_stats.as_dict()["open_kwh"] + sum(sum(v) for v in lrn.draw_stats.reservoirs.values()), 4)


def _uf_trace(true_lift_k, evidence="rise", quantum=0.01, heat=True, flagged=(), occupied_k=None,
              heat_from=3, external=False, unread_k=None, plant_k=None, gap_k=None):
    """The learner over the trace: (booked kWh, usage profile moved).

    The charge's heat is ``true_lift_k`` x the tank's kWh/K, spread evenly over
    the five intervals ending at samples 3..7. It is evidenced as hot water on a
    rising interval alone (``rise``: no mode entity, the plan rule) or on each
    one (``mode``: the dwell saw the duty). ``heat=False`` is no counter;
    ``unread_k`` is the sample whose counter read failed."""
    cap = ThermalParameters(dhw_enabled=True).dhw_store.capacity_kwh_per_c

    def steps(k, lrn):
        kwh = cap * true_lift_k / 5 if heat_from <= k <= 7 else 0.0
        rose = _UF_TEMPS[k] - _UF_TEMPS[k - 1] > 1.0
        step = _rc_he.HeatStep(kwh if evidence == "mode" or rose else 0.0, kwh, _UF_DT_H, quantum)
        if gap_k is not None and k == gap_k:
            step = step._replace(hours=7 + _UF_DT_H)
        return step if heat and k != unread_k else None

    lrn = _uf_run(_UF_TEMPS, steps, flagged, occupied_k, external, plant_k=plant_k, gap_k=gap_k)
    return _uf_booked(lrn), lrn.hourly_profile != _UF_FRESH


_UF_FRESH = _uf_run([], None).hourly_profile


def _uf_temps(changes_k, temp=50.0, minutes=10):
    """Readings from ``temp``, each interval cooling by the learner's own standby, then ``changes_k``'s step:
    the tank the heat below is the balance of."""
    out, sb = [temp], _uf_run([], None).standby.at
    for change in changes_k:
        out.append(out[-1] - sb(out[-1]) * minutes / 60 + change)
    return out


#: m5_tankfall's trace: a 4 K fall reaching sample 2, flat to 3, four 3 K climbs to 7.
_UF_TEMPS = _uf_temps([0.0, -4.0, 0.0, 3.0, 3.0, 3.0, 3.0, 0.0, 0.0])
_UF_CAP = ThermalParameters(dhw_enabled=True).dhw_store.capacity_kwh_per_c
#: The draw figures sit within one interval's standby fall (the learner's, ~0.07 K) of the
#: fall: the beyond-standby part is what books.
_UF_SB_K = 0.1
_uf = {
    "dip_rise": _uf_trace(8.0), "dip_mode": _uf_trace(8.0, "mode"),
    "draw_rise": _uf_trace(12.0), "draw_mode": _uf_trace(12.0, "mode"),
    "dip_none": _uf_trace(8.0, heat=False), "draw_none": _uf_trace(12.0, heat=False),
}
R.check(
    "a charge the plan never flagged books no draw for its start dip when the counter's hot-water "
    "heat over it is the tank's net rise, with or without a mode entity, and teaches no usage hour; "
    "null control, the same readings with the heat of a real 4 K draw's refill book the draw in "
    "full and teach the hour; with no counter both book the 4 K, as before (D2-s3-08, #3769)",
    _uf["dip_rise"] == (0.0, False) and _uf["dip_mode"] == (0.0, False)
    and _uf["dip_none"] == _uf["draw_none"] and _uf["draw_rise"] == _uf["draw_mode"]
    and all(abs(_uf[k][0] - 4.0 * _UF_CAP) < _UF_SB_K * _UF_CAP and _uf[k][1] for k in ("draw_rise", "draw_none")),
    f"{_uf} dip_equiv={4.0 * _UF_CAP:.4f}",
)

# The balance is the measurement, both ways: a draw of half the fall books half
# (less the held fall's own standby, which the charge's heat refilled too).
_uf_half = _uf_trace(10.0)
R.check(
    "a charge whose heat is the net rise plus half the fall books half the fall's draw: the "
    "balance, not a rule over the readings, decides it",
    abs(_uf_half[0] - 2.0 * _UF_CAP) < _UF_SB_K * _UF_CAP,
    f"{_uf_half} half={2.0 * _UF_CAP:.4f}",
)

# The ends of the input range. Each releases what is held as it books without the
# counter: a counter step coarser than the booking, a charge whose heat starts
# past DHW_CHARGE_SETTLE_HOURS after the fall, and a flagged charge. A frozen
# interval inside the episode drops it, as ChargeSettle's deferred hours are.
_uf_edges = {
    "coarse": _uf_trace(8.0, quantum=5.0), "late": _uf_trace(8.0, heat_from=5), "unread": _uf_trace(8.0, unread_k=3),
    "frozen": _uf_trace(8.0, occupied_k=4), "flagged": _uf_trace(8.0, flagged=range(2, 8)),
    "wood": _uf_trace(8.0, external=True),
}
R.check(
    "the episode books as without the counter when the counter step is coarser than the booking "
    "(5 kWh), no hot-water heat flows within DHW_CHARGE_SETTLE_HOURS of the fall, the counter "
    "goes unread at the next sample, or an away interval falls inside it; a flagged charge books "
    "none (the planned control); a wood burn books none (the fold's own skip)",
    _uf_edges["coarse"][0] == _uf_edges["late"][0] == _uf_edges["unread"][0] == _uf_edges["frozen"][0]
    == _uf["dip_none"][0] and _uf_edges["flagged"][0] == 0.0 and _uf_edges["wood"][0] == 0.0,
    f"{_uf_edges}",
)

# Every interval the episode cannot read ends it as it books without the counter
# (R11-RECUT-dhw-charge-heat): a plant-frozen sample, an away one, and a sample gap
# past DHW_COOLING_MAX_SAMPLE_HOURS. Each drops a reading's rise from the chain
# while its counter heat never reaches the balance, so a share taken across it
# under-books a real draw; an away freeze released the held falls and discarded
# them. The null control is the unmetered learner over the same freeze, which
# books each fall as it reads it.
_uf_cut = {
    **{f"plant@{k}": (_uf_trace(12.0, plant_k=k), _uf_trace(12.0, heat=False, plant_k=k)) for k in (3, 4, 5)},
    "away@4": (_uf_trace(12.0, occupied_k=4), _uf_trace(12.0, heat=False, occupied_k=4)),
    "gap@4": (_uf_trace(12.0, gap_k=4), _uf_trace(12.0, heat=False, gap_k=4)),
}
R.check(
    "a real 4 K draw whose unflagged charge holds a plant-frozen sample (at 3, 4 or 5), an away "
    "sample (at 4) or a 7 h sample gap books what the unmetered learner books over the same "
    "readings, the 4 K in full, and teaches the hour; no partial share is taken across the cut",
    all(m == u and abs(m[0] - 4.0 * _UF_CAP) < _UF_SB_K * _UF_CAP and m[1] for m, u in _uf_cut.values()),
    f"{_uf_cut} draw_equiv={4.0 * _UF_CAP:.4f}",
)

# The skipped interval itself stays unlearned: a freeze or a gap on the fall's own
# interval (sample 2) books no draw and teaches no hour, metered or not, as before.
_uf_skip = {f"{kind}@2": (_uf_trace(12.0, **{arg: 2}), _uf_trace(12.0, heat=False, **{arg: 2}))
            for kind, arg in (("plant", "plant_k"), ("away", "occupied_k"), ("gap", "gap_k"))}
R.check(
    "a plant-frozen, away or 7 h-late sample ending the draw's own fall books nothing and teaches "
    "no hour, metered or not: ending an episode never learns the interval that ended it",
    all(m == u == (0.0, False) for m, u in _uf_skip.values()),
    f"{_uf_skip}",
)



def _uf_shape(changes_k, dhw_k, mode=True, start=None, flagged=(), minutes=10):
    """``_uf_temps(changes_k)`` with the hot-water heat ``dhw_k`` (sample -> K of tank), as a counter
    with (``mode``) or without a mode entity books it: (booked kWh, the learner); and no counter."""
    temps = _uf_temps(changes_k, minutes=minutes)

    def steps(k, lrn):
        kwh = _UF_CAP * dhw_k[k] if k in dhw_k else 0.0
        rose = temps[k] - temps[k - 1] > 1.0
        return _rc_he.HeatStep(kwh if mode or rose else 0.0, kwh, minutes / 60, 0.01)

    metered = _uf_run(temps, steps, flagged, start=start, minutes=minutes)
    bare = _uf_run(temps, lambda k, lrn: None, flagged, start=start, minutes=minutes)
    return (_uf_booked(metered), metered), (_uf_booked(bare), bare)


# The shapes at the rule's seams. A dip spread over two samples: both falls are
# the episode's. A charge inside one interval whose reading recovers once it
# stops: the interval after the charge closes the episode. A charge whose heat
# exceeds the fall: never more than the falls one by one. A charge past
# DHW_COOLING_MAX_SAMPLE_HOURS: released as booked.
_UF_CHANGES = [0.0, -4.0, 0.0, 3.0, 3.0, 3.0, 3.0, 0.0, 0.0]
_uf_sh = {
    "spread": _uf_shape([0.0, -3.0, -1.0, 3.0, 3.0, 3.0, 3.0, 0.0, 0.0], {k: 1.6 for k in range(3, 8)}, mode=False),
    "one_interval": _uf_shape([0.0, -4.0, 4.0, 0.0, 0.0], {2: 0.0001}),
    "surplus": _uf_shape(_UF_CHANGES, {k: 4.0 for k in range(3, 8)}),
    "long": _uf_shape([0.0, -4.0] + [0.1] * 40, {k: 0.1 for k in range(3, 43)}),
    "draw_after": _uf_shape(_UF_CHANGES[:7] + [-3.0, 0.0, 0.0], {k: 1.6 for k in range(3, 8)}),
}
R.check(
    "a dip spread over two samples books nothing; a one-interval charge whose reading recovers "
    "after it books nothing; a 3 K draw on the interval closing the episode books once, 3 K; a charge with more heat than the net rise and the fall books the "
    "falls one by one and no more; a charge past DHW_COOLING_MAX_SAMPLE_HOURS books as without "
    "the counter; the unmetered learner books each fall in full (null control)",
    _uf_sh["spread"][0][0] == 0.0 and _uf_sh["one_interval"][0][0] == 0.0
    and _uf_sh["surplus"][0][0] == _uf_sh["surplus"][1][0] > 0.0 and _uf_sh["long"][0][0] == _uf_sh["long"][1][0] > 0.0
    and all(_uf_sh[k][1][0] > 0.9 * 4.0 * _UF_CAP for k in ("spread", "one_interval"))
    and abs(_uf_sh["draw_after"][0][0] - 3.0 * _UF_CAP) < _UF_SB_K * _UF_CAP,
    f"{ {k: (v[0][0], v[1][0]) for k, v in _uf_sh.items()} }",
)

# A plain draw with no charge is learned alike by the metered and the unmetered
# learner, the null control for every row above. Two arms: a Saturday (the
# weekend profile), and a window where an earlier charge folded energy
# provisionally (a draw while it settled). The released fall takes nothing back.
_UF_SAT = datetime(2026, 1, 17, 6, 0, tzinfo=timezone.utc)
_uf_plain = {
    "saturday": _uf_shape([0.0, -3.0, 0.0, 0.0, 0.0], {}, start=_UF_SAT),
    "after_settle": _uf_shape([0.0, 0.0, 0.0, -2.0, 0.0, 0.0, -3.0] + [0.0] * 6, {}, flagged={2}, minutes=5),
}


def _uf_alike(pair):
    (bm, m), (bb, b) = pair
    return (bm, m.profile_weekday, m.profile_weekend, m.daytype_samples) == (
        bb, b.profile_weekday, b.profile_weekend, b.daytype_samples)


R.check(
    "a plain draw is learned alike with and without the counter: its booking, both day-type "
    "profiles and their day counts, on a Saturday and after a charge's provisional fold",
    all(_uf_alike(v) for v in _uf_plain.values()) and _uf_plain["saturday"][0][1].daytype_samples == [0, 1],
    f"{ {k: (v[0][0], v[1][0], v[0][1].daytype_samples) for k, v in _uf_plain.items()} }",
)


def _uf_meter(sees_dhw=True, observed=False, rise=3.0, unread=(), step_kwh=2.0, cycles=2):
    """``cycles`` half-hour cycles of a counter stepping 2 kWh, unread at the cycles ``unread``: the meter's
    ``dhw_heat_step`` on a space plan."""
    m = _rc_he.HeatEnergyMeter()
    t0 = datetime(2026, 1, 12, 2, 0, tzinfo=timezone.utc)
    sig = SimpleNamespace(mode=SimpleNamespace(key=_rc_pm.MODE_DHW if observed else None), mode_live=observed, duty=None, duty_since=None,
                 mode_changed_at=t0 - timedelta(hours=1) if observed else None)
    prm = SimpleNamespace(max_electrical_power=6.0, cop_nominal_floored=3.0)
    for i in range(cycles):
        heat = SimpleNamespace(ok=i not in unread, value=10.0 + step_kwh * i, entity_id="sensor.heat")
        args = (t0 + timedelta(minutes=30 * i), sig, heat, None, 30.0, (0.5, 2.0), prm, 50.0 + rise * i)
        m.observe_cycle(*args) if sees_dhw is None else m.observe_cycle(*args, sees_dhw)
    return m.dhw_heat_step((2.0, 0.0))


_uf_m = {"rise": _uf_meter(), "flat": _uf_meter(rise=0.0), "observed_flat": _uf_meter(observed=True, rise=0.0),
         "unseen": _uf_meter(sees_dhw=False), "unread": _uf_meter(unread=(0,)),
         "default": _uf_meter(sees_dhw=None), "idle": _uf_meter(step_kwh=0.0),
         "fresh": _rc_he.HeatEnergyMeter().dhw_heat_step((2.0, 0.0))}
R.check(
    "the meter's hot-water step: an unobserved space-plan cycle the tank rose past the band over is "
    "all hot water (2 kWh), a flat one is no hot water but may have been all of it (max 2 kWh), an "
    "observed hot-water cycle is hot water flat or not; a counter not declared to see the hot water, "
    "or one unread at the previous cycle, gives none, as does a caller that does not say (the "
    "default) and a meter that never read; a counter that did not move is a step of none",
    _uf_m["rise"][:3] == (2.0, 2.0, 0.5) and _uf_m["flat"][:2] == (0.0, 2.0)
    and _uf_m["observed_flat"][:2] == (2.0, 2.0) and _uf_m["unseen"] is None and _uf_m["unread"] is None
    and _uf_m["default"] is None and _uf_m["fresh"] is None and _uf_m["idle"][:3] == (0.0, 0.0, 0.5),
    f"{_uf_m}",
)

# A step spans exactly one cycle: the counter's last read must be at the cycle's
# own start. Read at cycles 0 and 2 but not 1, the counter rose 4 kWh over two
# cycles, which no one cycle's split can attribute; read at all three, the last
# cycle's 2 kWh is its step (the control).
_uf_gap = {"gap": _uf_meter(cycles=3, unread=(1,)), "read": _uf_meter(cycles=3)}
R.check(
    "a counter unread at the previous cycle gives no step even when it reads now and has risen "
    "since its last read two cycles back; read at every cycle, the last cycle's 2 kWh is its step",
    _uf_gap["gap"] is None and _uf_gap["read"] is not None and _uf_gap["read"][:3] == (2.0, 2.0, 0.5),
    f"{_uf_gap}",
)


# UnflaggedCharge's wait for a charge's heat, at its edges. A fall is held. An
# unheated interval ending exactly DHW_CHARGE_SETTLE_HOURS after it still joins:
# the wait is inclusive. The next unheated one closes the episode and releases
# every held fall as booked without the counter. Quarter-hour intervals keep the
# sums exact in binary.
from heatpump_optimizer.dhw_learning import DHW_CHARGE_SETTLE_HOURS, Held, UnflaggedCharge  # noqa: E402


def _uf_settle():
    dt_h = DHW_CHARGE_SETTLE_HOURS
    t0 = datetime(2026, 1, 14, 6, 0, tzinfo=timezone.utc)
    obs = [Held(t0 + timedelta(hours=dt_h * (k + 1)), 50.0 - 4.0 * min(k, 1), drop, dt_h, 0.05)
           for k, drop in enumerate((4.0, 0.0, 0.0))]
    ep, none = UnflaggedCharge(), _rc_he.HeatStep(0.0, 0.0, dt_h, 0.01)
    return obs, [ep.step(o, none, _UF_CAP) for o in obs]


_uf_set_obs, _uf_set = _uf_settle()
R.check(
    "an unflagged fall is held, an unheated interval ending exactly DHW_CHARGE_SETTLE_HOURS after it "
    "joins the wait, and the next unheated one releases all three as booked without the counter",
    _uf_set == [([], True), ([], True), (_uf_set_obs, True)],
    f"{_uf_set}",
)


# The wiring: the coordinator's own cycle read hands the meter whether its counter
# sees the hot water (CONF_HEAT_METER_SEES_DHW) and no heater is on, and the
# learner's call reads the step on the commanded split.
def _uf_wired(sees_dhw, immersion=False):
    c = _t2_coord(**{_rc_const.CONF_HEAT_ENERGY_ENTITY: "sensor.heat", _rc_const.CONF_HEAT_METER_SEES_DHW: sees_dhw})
    c._current_action = {"power": 3.0, "dhw_power": 0.0}
    c._immersion.active = immersion
    hass = FakeHass({})
    reader = _RcReader(hass, {_rc_const.CONF_DHW_TEMP_ENTITY: "sensor.tank", _rc_const.CONF_HEAT_ENERGY_ENTITY: "sensor.heat"}, now=lambda: _RC_NOW)
    for i, temp in enumerate((50.0, 53.0)):
        at = _RC_NOW + timedelta(minutes=30 * i)
        hass.states._states["sensor.tank"] = FakeState(str(temp), last_updated=minutes_ago(1, _RC_NOW), unit="°C")
        hass.states._states["sensor.heat"] = FakeState(str(10.0 + 2.0 * i), last_updated=minutes_ago(1, _RC_NOW),
                                                       unit="kWh")
        _rc_cm._observe_heat_energy(c, reader, at)
    return _rc_he.meter_of(c).dhw_heat_step(c._commanded_split())


_uf_w = (_uf_wired(True), _uf_wired(False), _uf_wired(True, immersion=True))
R.check(
    "the coordinator's cycle read gives the learner the counter's hot-water step where the counter "
    "is declared to see the hot water; not declared, or with the immersion element on, none",
    _uf_w[0] is not None and _uf_w[0].dhw_kwh == 2.0 and _uf_w[1] is None and _uf_w[2] is None,
    f"{_uf_w}",
)



# The full cycle (``_update_current_state``) hands the learner that step: two
# half-hour cycles of a counter stepping 2 kWh under a flat tank.
def _rc_cycle(sees_dhw):
    """The ``heat`` the DHW learner received on each of two cycles."""
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
           "outdoor_temp_entity": "sensor.outdoor", "optimization_interval": 30.0,
           "dhw_temp_entity": "sensor.tank", _rc_const.CONF_HEAT_ENERGY_ENTITY: "sensor.heat",
           _rc_const.CONF_HEAT_METER_SEES_DHW: sees_dhw}
    coord, got = Coord(FakeHass(), FakeEntry(data=cfg)), []
    coord._snapshots_loaded = True

    async def _spy(temp, heat=None):
        got.append(heat)

    coord._dhw_learner.async_learn_dynamics = _spy
    try:
        for i, kwh in enumerate((10.0, 12.0)):
            at = _RC_NOW + timedelta(minutes=30 * i)
            _rc_dt.freeze(at)
            for entity, value, unit in (("sensor.indoor", "21.0", "°C"), ("sensor.outdoor", "5.0", "°C"),
                                        ("sensor.tank", "48.0", "°C"), ("sensor.heat", str(kwh), "kWh")):
                coord.hass.states.set(entity, FakeState(value, last_updated=at, unit=unit))
            asyncio.run(coord._update_current_state())
    finally:
        _rc_dt.freeze(None)
    return got


_rc_cyc = {s: _rc_cycle(s) for s in (True, False)}
R.check(
    "the coordinator's cycle hands the DHW learner the counter's hot-water step once it read at two "
    "cycles and is declared to see the hot water (2 kWh over a flat tank: none evidenced, all of it "
    "possible); a counter not declared to see it hands none, and the first cycle none",
    _rc_cyc[True][0] is None and _rc_cyc[True][1][:3] == (0.0, 2.0, 0.5) and _rc_cyc[False] == [None, None],
    f"{_rc_cyc}",
)


R.section("R11-OUTSIDE-HYBRID-SOURCE-P2 part E (#4001, Markus8510): the external-heat slot read by its unit")
# A boiler power sensor in the slot is a reading, not a flue code. The D12
# rows: a temperature (degC, degF, padded unit), power (W, kW), energy (kWh),
# unitless (0/1 and any other number), absent or unavailable.
from heatpump_optimizer import inputs as _pe_inputs  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _PeCoord  # noqa: E402

_PE_NOW = datetime(2026, 1, 10, 12, 0, tzinfo=UTC)


class _PeHost:
    _external_heat_override = _PeCoord._external_heat_override

    def __init__(self) -> None:
        self._external_probe_stale_warned = False


def _pe_at(value, unit):
    states = {} if value is None else {
        "sensor.boiler": FakeState(value, last_updated=_PE_NOW, unit=unit)}
    return _PeHost()._external_heat_override(
        _InReader(FakeHass(states), {"external_heat_entity": "sensor.boiler"}, now=lambda: _PE_NOW))


def _pe_read(value, unit):
    return _InReader(
        FakeHass({"sensor.boiler": FakeState(value, last_updated=_PE_NOW, unit=unit)}),
        {"external_heat_entity": "sensor.boiler"}, now=lambda: _PE_NOW,
    ).read("external_heat_entity")


_pe_w = _pe_read("12000", "W")
_pe_kw = _pe_read("12", "kW")
R.check(
    "part E: a W or kW power reading in the external-heat slot is accepted, "
    "unit carried, not range-gated as a flue temperature (#4001)",
    _pe_w.ok and _pe_w.value == 12000.0 and _pe_w.unit == "W"
    and _pe_kw.ok and _pe_kw.unit == "kW",
    f"W {_pe_w} kW {_pe_kw}",
)
R.check(
    "part E: a temperature reading is still gated at FLUE_RANGE_C, in degC "
    "and in degF converted (#4001)",
    _pe_read("1500", "°C").problem == "implausible"
    and _pe_read("-200", "°F").problem == "implausible"
    and _pe_read("900", "°C").ok,
)
R.check(
    "part E null control: a unitless reading is gated at FLUE_RANGE_C as "
    "before (#4001)",
    _pe_read("1500", None).problem == "implausible"
    and _pe_read("-127", None).problem == "implausible"
    and _pe_read("900", None).ok and _pe_read("-70", None).ok
    and _pe_at("1500", None) is None
    and _pe_inputs.plausible_c("power_entity", 1e6, "W")
    and _pe_inputs.InputReading(key="k", entity_id=None).unit is None,
)
R.check(
    "part E: FLUE_RANGE_C's upper end is inside the window, a hair above it "
    "is not (#4202)",
    _pe_read(str(_in_const.FLUE_RANGE_C[1]), None).ok
    and _pe_read(str(_in_const.FLUE_RANGE_C[1] + 0.5), None).problem
    == "implausible",
)
R.check(
    "part E: a power sensor reads on above 100 W: 12 kW and 12000 W on, "
    "31 W and 0.031 kW of standby off (#4001)",
    _pe_at("12", "kW") is True and _pe_at("12000", "W") is True
    and _pe_at("31", "W") is False and _pe_at("0.031", "kW") is False
    and _pe_at("0.2", "kW") is True and _pe_at("100", "W") is False
    and _pe_at("100", " W ") is False and _pe_at("101", " W ") is True,
)
R.check(
    "part E: a unitless 0/1 reads off/on; any other unitless number is a "
    "flue probe exactly as before (12 off, 45 and 900 on) (#4001)",
    _pe_at("0", None) is False and _pe_at("1", None) is True
    and _pe_at("12", None) is False and _pe_at("45", None) is True
    and _pe_at("900", None) is True and _pe_at("30", None) is False
    and _pe_at("30.5", None) is True,
)
R.check(
    "part E: a degC flue probe reads as before, a degF one converted once, "
    "and an energy unit reads nothing (#4001)",
    _pe_at("45", "°C") is True and _pe_at("20", "°C") is False
    and _pe_at("113", "°F") is True and _pe_at("68", "°F") is False
    and _pe_at("30", "°C") is False and _pe_at("31", " °C ") is True
    and _pe_at("5", "kWh") is None,
)
R.check(
    "part E null control: an absent or unavailable slot reads nothing, as before (#4001)",
    _pe_at(None, None) is None and _pe_at("unavailable", None) is None,
)


R.section("a stale reading keeps its value and withholds its ok_value, at every coordinator site (R11-D3-PINS-ok-value)")

import re as _ov_re  # noqa: E402
from pathlib import Path as _OvPath  # noqa: E402

_OV_NOW = datetime(2026, 1, 10, 12, 0, tzinfo=UTC)
#: Every key ``coordinator.py`` reads ``ok_value`` from, by the read it takes:
#: dhw, buffer and solar through the ``dhw``/``buffer``/``solar`` readings,
#: the rest inline.
_OV_KEYS = {
    _in_const.CONF_DHW_TEMP_ENTITY: ("read", "45.0", "°C"),
    _in_const.CONF_BUFFER_TANK_TEMP_ENTITY: ("read", "40.0", "°C"),
    _in_const.CONF_VALVE_OUTLET_TEMP_ENTITY: ("read", "38.0", "°C"),
    _in_const.CONF_WOOD_TANK_TOP_ENTITY: ("read", "75.0", "°C"),
    _in_const.CONF_WOOD_TANK_BOTTOM_ENTITY: ("read", "50.0", "°C"),
    _in_const.CONF_POWER_ENTITY: ("read_power_kw", "2.0", "kW"),
    _in_const.CONF_HOUSE_POWER_ENTITY: ("read_power_kw", "1.5", "kW"),
    _in_const.CONF_ENERGY_ENTITY: ("read", "1234.5", "kWh"),
    _in_const.CONF_INDOOR_HUMIDITY_ENTITY: ("read", "45.0", "%"),
    _in_const.CONF_SOLAR_RADIATION_ENTITY: ("read", "650.0", "W/m²"),
    _in_const.CONF_DHW_INLET_ENTITY: ("read", "11.0", "°C"),
}
_OV_SRC = (_OvPath(__file__).resolve().parents[1]
           / "custom_components/heatpump_optimizer/coordinator.py").read_text()
_OV_LINES = [ln for ln in _OV_SRC.splitlines() if "ok_value" in ln]
_OV_INLINE = _ov_re.compile(r"\.(read|read_power_kw)\((CONF_\w+)(?:, entity_id=entity_id)?\)\.ok_value")
_OV_SITES = {(m.group(1), getattr(_in_const, m.group(2))) for ln in _OV_LINES for m in _OV_INLINE.finditer(ln)}


def _ov_read(key, age_minutes):
    """A read of ``key`` from a polling source (re-reported ten minutes after its last change), ``age_minutes`` old.

    Polling, because a power or energy source seen only on change is unbounded
    (``INPUT_ON_CHANGE_MAX_AGE_MINUTES``) and could never be stale.
    """
    how, value, unit = _OV_KEYS[key]
    hass = FakeHass({"sensor.x": FakeState(
        value, last_updated=minutes_ago(age_minutes + 10.0, _OV_NOW),
        last_reported=minutes_ago(age_minutes, _OV_NOW), unit=unit)})
    return getattr(_InReader(hass, {key: "sensor.x"}, now=lambda: _OV_NOW), how)(key)


_OV_FRESH = {k: _ov_read(k, 1.0) for k in _OV_KEYS}
#: Aged an hour past the limit the read itself applies (``age_limit_for``).
_OV_STALE = {k: _ov_read(k, (r.max_age_minutes or 0.0) + 60.0) for k, r in _OV_FRESH.items()}
R.check(
    "census precondition: every coordinator ok_value line is a dhw/buffer/solar reading or an inline read of a "
    "census key by the census's read, and every census key's read applies an age limit",
    all(_OV_INLINE.search(ln) or _ov_re.search(r"\b(dhw|buffer|solar|floor_return)\.ok_value", ln) for ln in _OV_LINES)
    and all(k in _OV_KEYS and _OV_KEYS[k][0] == how for how, k in _OV_SITES)
    and all(isinstance(r.max_age_minutes, float) for r in _OV_FRESH.values()),
    f"lines {_OV_LINES} sites {_OV_SITES}",
)
R.check(
    "a reading past its age limit is stale, keeps its value, and its ok_value is None, on every key the "
    "coordinator reads ok_value from (R11-D3-PINS-ok-value)",
    all(r.stale and r.value is not None and r.ok_value is None for r in _OV_STALE.values()),
    {k: (r.problem, r.value, r.ok_value) for k, r in _OV_STALE.items()},
)
R.check(
    "null control: a fresh reading on the same keys is ok and its ok_value equals its value",
    all(r.ok and r.ok_value is not None and r.ok_value == r.value for r in _OV_FRESH.values()),
    {k: (r.problem, r.value, r.ok_value) for k, r in _OV_FRESH.items()},
)


R.section("R11-OUTSIDE-DHW-EVIDENCE-P3 (#4243, outside report): the duty role beyond the step ledger")
# Carry fdea0996: an install planning no hot water (dhw_enabled False) whose pump
# charges hot water itself. While the actual-duty role reads that charge, its
# heating step writes the row a held disinfection writes: Heating + DHW where
# offered, and the configured hot-water set-point. It never writes Heating or
# the hot-water gate. Every other row writes what it wrote at the merge base.
from types import SimpleNamespace  # noqa: E402
from homeassistant.util import dt as _ep_dt  # noqa: E402
from harness import FakeEntry as _EpEntry  # noqa: E402
from heatpump_optimizer import heat_energy as _ep_he  # noqa: E402
from heatpump_optimizer import pump_arbiter as _ep_pa  # noqa: E402
from heatpump_optimizer import pump_signals as _ep_ps  # noqa: E402
import asyncio as _ep_aio  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from plants import _PA_T0, _PA_TUYA, _PaCoord  # noqa: E402

_EP_OPTS = ("Heating", "DHW", "Heating + DHW")
_ML_H, _ML_D, _ML_HD = pump_mode.MODE_HEAT, pump_mode.MODE_DHW, pump_mode.MODE_HEAT_DHW


class _EpCoord:
    """The arbiter's coordinator surface ``desired`` reads: a hass, an entry, the pass's inputs."""

    def __init__(self, hass, config, params, disinfecting=False):
        self.hass, self.entry = hass, _EpEntry(entry_id=f"ep{id(self)}")
        self.inp = _ep_pa.ArbiterInputs(
            hass=hass, config=config, mode="auto", plan=None, plan_stale=False, entry_released=False,
            state=SimpleNamespace(outdoor_temperature=2.0, room_temperature=20.0, dhw_temperature=45.0),
            thermal=SimpleNamespace(params=params), params=params, action={"heat_pump_on": True},
            measured_power_kw=None, disinfecting=disinfecting, defrosting=None)


def _ep_row(duty_state, dhw_enabled, options=_EP_OPTS, config_key=True, served="space", frost=False,
            disinfecting=False, mode_entity=True, sel_state="Heating + DHW", flow=False):
    """``desired``'s (mode, hot-water set-point, space set-point) for a ``served`` pass, the role reading
    ``duty_state``; ``mode_entity`` False configures no mode select, ``flow`` a flow-unit space set-point."""
    now = _ep_dt.utcnow()
    params = SimpleNamespace(dhw_setpoint=48.0, dhw_tank_setpoint=48.0, dhw_max_temp=60.0, dhw_cycle_temp=None, min_electrical_power=1.0,
                             max_electrical_power=5.0, **SEPARATE_TANK)
    if dhw_enabled is not None:  # None: a params object that does not say
        params.dhw_enabled = dhw_enabled
    states = {"number.dhw": FakeState("50", attributes={"min": 20, "max": 60, "step": 1}),
              "sensor.op": FakeState(duty_state, last_updated=now - timedelta(minutes=2), last_reported=now)}
    config = {"pump_duty_mode": "control", "dhw_setpoint_entity": "number.dhw",
              **({"heat_pump_duty_entity": "sensor.op"} if config_key else {})}
    if mode_entity:
        states["select.pump_mode"] = FakeState(sel_state, attributes={"options": list(options)})
        config["heat_pump_mode_entity"] = "select.pump_mode"
    if flow:
        states["number.flow"] = FakeState("35", attributes={"min": 20, "max": 55, "step": 1})
        config.update(space_setpoint_entity="number.flow", space_setpoint_unit="flow")
    coord = _EpCoord(FakeHass(states), config, params, disinfecting)
    cmd = _ep_pa.desired(coord, coord.inp, served, now, frost=frost)
    return cmd.mode, cmd.dhw_setpoint, cmd.space_setpoint

_EP_HD_ONLY, _EP_NO_HD = ("Heating + DHW",), ("Heating", "DHW")
_ep_sel = {"all three": _EP_OPTS, "Heating + DHW only": _EP_HD_ONLY, "no Heating + DHW": _EP_NO_HD}
_ep_own = {k: _ep_row("hot_water", False, o) for k, o in _ep_sel.items()}
_ep_dis = {k: _ep_row("heating", False, o, disinfecting=True) for k, o in _ep_sel.items()}
_ep_base = {k: _ep_row("heating", False, o) for k, o in _ep_sel.items()}
_ep_null = {
    "hot water planned": _ep_row("hot_water", True), "role reads idle": _ep_row("no_request", False),
    "role reads defrost": _ep_row("defrost", False), "role unmapped": _ep_row("hot_water", False, config_key=False),
    "params silent": _ep_row("hot_water", None),
}
_ep_frost = (_ep_row("hot_water", False, frost=True), _ep_row("heating", False, frost=True, disinfecting=True))
_ep_dhw = (_ep_row("hot_water", False, served="dhw"), _ep_row("heating", False, served="dhw"))
R.check(
    "carry fdea0996 (#4243): with dhw_enabled False and the role reading hot water, the heating pass writes what "
    "a held disinfection writes on each of 3 selects (Heating + DHW and the configured set-point; no mode where "
    "Heating + DHW is not offered), never Heating or the lowered gate the base writes; a frost hold likewise; "
    "null controls (hot water planned, the role reading idle or defrost, unmapped, params that do not say) "
    "write the role-reading-heating row, and a hot-water pass is unchanged",
    _ep_own == _ep_dis and _ep_own["all three"][0] == _ML_HD and _ep_own["no Heating + DHW"][0] is None
    and _ep_base["all three"][0] == _ML_H and _ep_base["Heating + DHW only"][0] == _ML_HD
    and _ep_base["Heating + DHW only"][1] != _ep_own["Heating + DHW only"][1]
    and all(v == _ep_base["all three"] for v in _ep_null.values())
    and _ep_frost[0] == _ep_frost[1] and _ep_dhw[0] == _ep_dhw[1] and _ep_dhw[0][0] == _ML_D,
    f"own={_ep_own} dis={_ep_dis} base={_ep_base} null={_ep_null} frost={_ep_frost} dhw={_ep_dhw}",
)

# Carry fdea0996: the D12 rows beyond the mode select's options (review of 6d93d2af).
# Each own charge (role hot water, dhw_enabled False) sits beside a held disinfection,
# the role reading heating, and its null row (dhw_enabled True, the merge base's write).
_EP_COOL = ("Heating", "Cooling", "DHW", "Heating + DHW")
_ep_d12 = {
    axis: {"own": _ep_row("hot_water", False, **kw), "disinfection": _ep_row("heating", False, disinfecting=True, **kw),
           "role heating": _ep_row("heating", False, **kw), "null": _ep_row("hot_water", True, **kw)}
    for axis, kw in {"no mode select": {"mode_entity": False}, "flow-unit space set-point": {"flow": True},
                     "cooling select": {"options": _EP_COOL, "sel_state": "Cooling"}}.items()
}
R.check(
    "carry fdea0996 D12 rows: with no mode select the own charge writes the disinfection's (None, 48, None), "
    "not the lowered gate; on a flow-unit space set-point it writes (Heating + DHW, 48, 55) where heating "
    "writes Heating; on a cooling select it writes nothing; each null row (hot water planned) is the base's",
    _ep_d12["no mode select"]["own"] == _ep_d12["no mode select"]["disinfection"] == (None, 48.0, None)
    and _ep_d12["no mode select"]["null"] == _ep_d12["no mode select"]["role heating"] == (None, 30.0, None)
    and _ep_d12["flow-unit space set-point"]["own"] == _ep_d12["flow-unit space set-point"]["disinfection"]
    == (_ML_HD, 48.0, 55.0)
    and _ep_d12["flow-unit space set-point"]["null"] == _ep_d12["flow-unit space set-point"]["role heating"]
    == (_ML_H, 48.0, 55.0)
    and all(v == (None, None, None) for v in _ep_d12["cooling select"].values()),
    str(_ep_d12),
)


def _ep_lead(duty_state, dhw_enabled):
    """The mode ``_lead_mode`` writes on a switch-on into a heating step, the role reading ``duty_state``."""
    real = _ep_dt.utcnow()  # the role's age is read on the wall clock, not the frozen one
    coord = _PaCoord(_PA_TUYA, duties="ssss")
    coord.hass.states.set("switch.hp", FakeState("off", last_updated=_PA_T0 - timedelta(hours=1)))
    coord.hass.states.set("sensor.op", FakeState(duty_state, last_updated=real - timedelta(minutes=2),
                                                 last_reported=real))
    coord._config = EntryConfig.from_mapping({
        "pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode",
        "dhw_setpoint_entity": "number.dhw_set", "space_setpoint_entity": "number.water_set",
        "space_setpoint_unit": "flow", "heat_pump_switch_entity": "switch.hp",
        "heat_pump_duty_entity": "sensor.op", "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0})
    coord._thermal_params.dhw_enabled = dhw_enabled
    _ep_dt.freeze(_PA_T0)
    try:
        _ep_aio.run(_ep_pa._lead_mode(coord, True))
    finally:
        _ep_dt.freeze(None)
    return [data.get("option") for _d, _s, data in coord.hass.services.calls]


_ep_ld = {k: _ep_lead(*k) for k in (("hot_water", False), ("heating", False), ("hot_water", True))}
R.check(
    "carry fdea0996 D12 row: the switch-on lead write (_lead_mode -> _mode_for) into a heating step under the "
    "own charge writes Heating + DHW on Tuya; null: the role reading heating, and hot water planned, write Heating",
    _ep_ld == {("hot_water", False): ["Heating + DHW"], ("heating", False): ["Heating"],
               ("hot_water", True): ["Heating"]},
    str(_ep_ld),
)

# Carry 886c2ffb: the metered heat's duty dwell reads the actual-duty role first,
# as duty_ledger.dhw_evidence does; unread, the mode select as before.
_EP_T0 = datetime(2026, 1, 12, 2, 0, tzinfo=UTC)


def _ep_t(minutes):
    return _EP_T0 + timedelta(minutes=minutes)


def _ep_shares(reads):
    """The dwell's (space h, hot-water h) over minutes 0..60 after ``reads``:
    (minute, mode key, live, changed minute, role duty, role since minute)."""
    m = _ep_he.HeatEnergyMeter()
    for minute, key, live, changed, served, since in reads:
        m.observe_mode(_ep_t(minute), key, live, None if changed is None else _ep_t(changed),
                       served, None if since is None else _ep_t(since))
    return m.dwell.shares(_ep_t(0), _ep_t(60))


_EPH, _EPD = pump_mode.MODE_HEAT, pump_mode.MODE_DHW
_ep_dw = {
    # The select shows the optimizer's Heating write the whole hour; the role reads the pump's charge.
    "owned Heating, role dhw": _ep_shares([(m, _EPH, True, -60, "dhw", -5) for m in (0, 30, 60)]),
    "owned Heating, role dhw then space": _ep_shares(
        [(0, _EPH, True, -60, "dhw", -5), (30, _EPH, True, -60, "dhw", -5), (60, _EPH, True, -60, "space", 45)]),
    "role idle then space": _ep_shares(
        [(0, _EPH, True, -60, "idle", -5), (30, _EPH, True, -60, "space", 30), (60, _EPH, True, -60, "space", 30)]),
    "role defrost then dhw": _ep_shares(
        [(0, _EPD, True, -60, "defrost", -5), (30, _EPD, True, -60, "dhw", 15), (60, _EPD, True, -60, "dhw", 15)]),
    "role idle all hour": _ep_shares([(m, _EPH, True, -60, "idle", -5) for m in (0, 30, 60)]),
    # Null: a select that reads back and no role, the base's split exactly.
    "null: read-back select, no role": _ep_shares(
        [(0, _EPD, True, -5, None, None), (30, _EPH, True, 30, None, None), (60, _EPH, True, 30, None, None)]),
    "null: select not live, no role": _ep_shares([(m, _EPH, False, None, None, None) for m in (0, 30, 60)]),
}
_ep_od = {(k, live, s): _ep_he.observed_duty(k, live, s)
          for k in (_EPH, _EPD, None) for live in (True, False) for s in ("space", "dhw", "idle", "defrost", None)}
R.check(
    "carry 886c2ffb (#4243): the heat split's dwell takes the role's duty over an owned Heating select (the "
    "hour all hot water; 45 min of it then heating), idle and defrost weigh neither share and an all-idle hour "
    "is unobserved; null: a read-back select and no role splits 30/30 min as at the base, a select not read "
    "live is unobserved; observed_duty with no role reading is the base's rule on all 6 (key x live) cells",
    _ep_dw == {"owned Heating, role dhw": (0.0, 1.0), "owned Heating, role dhw then space": (0.25, 0.75),
               "role idle then space": (0.5, 0.0), "role defrost then dhw": (0.0, 0.75), "role idle all hour": None,
               "null: read-back select, no role": (0.5, 0.5), "null: select not live, no role": None}
    and all(v == ({_EPH: "space", _EPD: "dhw"}.get(k) if live else None)
            for (k, live, s), v in _ep_od.items() if s is None)
    and all(v == {"space": "space", "dhw": "dhw"}.get(s, _ep_he.NO_HEAT) for (k, live, s), v in _ep_od.items()
            if s is not None),
    f"{_ep_dw}",
)


def _ep_cycle(duty):
    """observe_cycle's dwell over a half hour, the select live on Heating, the role reading ``duty``."""
    m = _ep_he.HeatEnergyMeter()
    prm = SimpleNamespace(max_electrical_power=6.0, cop_nominal_floored=3.0)
    for i in range(2):
        sig = SimpleNamespace(mode=SimpleNamespace(key=_EPH), mode_live=True, mode_changed_at=_ep_t(-60),
                              duty=duty, duty_since=None if duty is None else _ep_t(-5))
        m.observe_cycle(_ep_t(30 * i), sig, SimpleNamespace(ok=True, value=10.0 + i, entity_id="sensor.heat"),
                        None, 30.0, (0.5, 2.0), prm)
    return m.dwell.shares(_ep_t(0), _ep_t(30))


R.check(
    "carry 886c2ffb: HeatEnergyMeter.observe_cycle hands the signals' role duty to the dwell (a live Heating "
    "select under a dhw reading is the half hour on hot water); null: no role reading, the select's heating",
    _ep_cycle("dhw") == (0.0, 0.5) and _ep_cycle(None) == (0.5, 0.0),
    f"{_ep_cycle('dhw')} {_ep_cycle(None)}",
)

class _EpReader:
    """A reader whose duty role reads ``duty``, counting the reads."""

    def __init__(self, text):
        self.reads, self.text = 0, text
        self.hass = FakeHass({"sensor.op": FakeState(text)} if text else {})

    def read_state(self, key, valid):
        self.reads += 1
        return SimpleNamespace(ok=self.text is not None and valid(self.text), text=self.text, entity_id="sensor.op")


_ep_rd = {(t, e): _EpReader(t) for t in ("hot_water", "heating", "no_request", "defrost", None) for e in (False, True)}
_ep_pred = {k: _ep_ps.own_charge(r, k[1]) for k, r in _ep_rd.items()}
R.check(
    "carry fdea0996: pump_signals.own_charge is the role reading dhw on an install planning no hot water, and "
    "nothing else of the 10 (role reading x dhw_enabled) cells; an install planning hot water never reads the role",
    [k for k, v in _ep_pred.items() if v] == [("hot_water", False)]
    and all(r.reads == 0 for k, r in _ep_rd.items() if k[1]),
    str(_ep_pred),
)

# The modulation floor's set-point (pump_arbiter._floor_on_c, which inlines the former _or_hold):
# the floor where modulation_floor_flow_c names one, the rated hold as the entity's target on no inlet read.
_ep_fp = SimpleNamespace(min_electrical_power=1.0, max_electrical_power=5.0, **SEPARATE_TANK)
_ep_fcfg = {"pump_duty_mode": "control", "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow"}
_ep_finp = _ep_pa.ArbiterInputs(
    hass=FakeHass({"number.flow": FakeState("35", attributes={"min": 20, "max": 55, "step": 1})}), config=_ep_fcfg,
    mode="auto", plan=None, plan_stale=False, entry_released=False,
    state=SimpleNamespace(outdoor_temperature=2.0, room_temperature=20.0, dhw_temperature=45.0),
    thermal=SimpleNamespace(params=_ep_fp), params=_ep_fp, action={}, measured_power_kw=None, disinfecting=False,
    defrosting=None)
_ep_floor = {c: _ep_pa._floor_on_c(_ep_finp, c) for c in (None, 25.0, 40.0)}
_ep_hold = _ep_pa._as_target(_ep_fcfg, _ep_pa.FLOW_HOLD_C)
R.check(
    "the modulation floor's set-point is modulation_floor_flow_c's where it names one (inlets 25 and 40 C, "
    "neither the hold) and the rated hold on no inlet read",
    _ep_floor[None] == _ep_hold
    and all(_ep_floor[c] == _ep_pa.modulation_floor_flow_c(c, _ep_pa._gate_c(_ep_finp), _ep_pa._floor_lift_k(_ep_finp))
            != _ep_hold for c in (25.0, 40.0)),
    f"{_ep_floor} hold={_ep_hold}",
)

# R11-OUTSIDE-WOOD-MASONRY-HEATER (#4244, joonas141): D12 estimator, bounds,
# outage warning, restart decay, furnace coexistence, and all 17 freeze callers.
R.section("R11-OUTSIDE-WOOD-MASONRY-HEATER: room-source inputs, D12 matrix, store & freeze")
import logging as _rs_log  # noqa: E402
from heatpump_optimizer import learning_freeze as _rs_lf  # noqa: E402
from heatpump_optimizer import room_source as _rs_mod  # noqa: E402

_rs_t0 = datetime(2026, 2, 1, 12, 0, tzinfo=UTC)
_rs_cfg_stored = {
    _in_const.CONF_ROOM_SOURCE_A_KIND: "masonry",
    _in_const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.masonry_surf",
    _in_const.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.masonry_fire",
    _in_const.CONF_ROOM_SOURCE_A_SURFACE_COEFF: 0.08,
    _in_const.CONF_ROOM_SOURCE_A_FIRING_KWH: 30.0,
    _in_const.CONF_ROOM_SOURCE_A_BURN_HOURS: 2.0,
    _in_const.CONF_ROOM_SOURCE_A_DECAY_HOURS: 10.0,
    _in_const.CONF_ROOM_SOURCE_A_RATED_KW: 3.0,
}

# Surface-only stored estimate: E = c * (surf - room) * tau = 0.08 * 10 * 10 = 8 kWh -> 0.8 kW release
_rs_c_surf = _t2_coord(**{k: v for k, v in _rs_cfg_stored.items() if "flag" not in k})
_rs_rdr_s = _InReader(FakeHass({"sensor.masonry_surf": FakeState("31.0", last_updated=_rs_t0)}), _rs_c_surf._ctx._config, now=lambda: _rs_t0)
_rs_st_s = _rs_mod.observe_cycle(_rs_mod.states_for(_rs_c_surf), _rs_rdr_s, _rs_t0, 21.0, _rs_c_surf._ctx._config, dt_h=0.25)
R.check(
    "stored surface-only estimator computes coeff * (T_surf - T_room) * tau and release = E / tau",
    abs(_rs_st_s["a"].stored_kwh - 8.0) < 1e-6 and abs(_rs_st_s["a"].release_kw - 0.8) < 1e-6
    and _rs_st_s["a"].accuracy == "estimated" and not _rs_st_s["a"].unknown,
    str(_rs_st_s["a"]),
)

# Flag-only stored estimate integrates dE/dt = firing/burn - E/tau across steps and decays after flag clears
_rs_c_flg = _t2_coord(**{k: v for k, v in _rs_cfg_stored.items() if "surface_entity" not in k})
_rs_r1 = _InReader(FakeHass({"binary_sensor.masonry_fire": FakeState("on", last_updated=_rs_t0)}), _rs_c_flg._ctx._config, now=lambda: _rs_t0)
_rs_s1 = _rs_mod.observe_cycle(_rs_mod.states_for(_rs_c_flg), _rs_r1, _rs_t0, 21.0, _rs_c_flg._ctx._config, dt_h=1.0)["a"]
_rs_r2 = _InReader(FakeHass({"binary_sensor.masonry_fire": FakeState("off", last_updated=_rs_t0 + timedelta(hours=1))}), _rs_c_flg._ctx._config, now=lambda: _rs_t0 + timedelta(hours=1))
_rs_s2 = _rs_mod.observe_cycle(_rs_mod.states_for(_rs_c_flg), _rs_r2, _rs_t0 + timedelta(hours=1), 21.0, _rs_c_flg._ctx._config, dt_h=1.0)["a"]
_rs_want_e1 = 15.0 * 10.0 * (1.0 - float(np.exp(-0.1)))
R.check(
    "stored flag-only integrates firing energy on burn and decays after flag turns off",
    abs(_rs_s1.stored_kwh - _rs_want_e1) < 1e-4 and abs(_rs_s2.stored_kwh - _rs_s1.stored_kwh * float(np.exp(-0.1))) < 1e-4
    and _rs_s2.release_kw < _rs_s1.release_kw,
    f"s1={_rs_s1.stored_kwh:.3f} s2={_rs_s2.stored_kwh:.3f}",
)

# The observation step is capped at 4 h (#4301 review m4): a restart 10 h on decays the store as a 4 h step, not 10 h.
def _rs_gap(dt_h):
    c = _t2_coord(**{k: v for k, v in _rs_cfg_stored.items() if "surface_entity" not in k})
    _rs_mod.states_for(c)["a"] = _rs_mod.SlotState(stored_kwh=20.0, release_kw=2.0, last_at=_rs_t0 - timedelta(hours=10))
    r = _InReader(FakeHass({"binary_sensor.masonry_fire": FakeState("off", last_updated=_rs_t0)}), c._ctx._config, now=lambda: _rs_t0)
    return _rs_mod.observe_cycle(_rs_mod.states_for(c), r, _rs_t0, 21.0, c._ctx._config, dt_h=dt_h)["a"].stored_kwh


_rs_gap_e = {k: _rs_gap(v) for k, v in (("implicit", None), ("4h", 4.0), ("10h", 10.0))}
R.check(
    "a 10 h observation gap steps the store as 4 h: the implicit step equals dt_h=4 and not dt_h=10",
    _rs_gap_e["implicit"] == _rs_gap_e["4h"] and abs(_rs_gap_e["4h"] - _rs_gap_e["10h"]) > 1.0,
    str(_rs_gap_e),
)

# Combined surface + flag adds core_lead_kwh when burning faster than surface warms
_rs_c_both = _t2_coord(**_rs_cfg_stored)
_rs_rb0 = _InReader(FakeHass({"sensor.masonry_surf": FakeState("21.0", last_updated=_rs_t0), "binary_sensor.masonry_fire": FakeState("on", last_updated=_rs_t0)}), _rs_c_both._ctx._config, now=lambda: _rs_t0)
_rs_mod.observe_cycle(_rs_mod.states_for(_rs_c_both), _rs_rb0, _rs_t0, 21.0, _rs_c_both._ctx._config, dt_h=0.25)
_rs_t1 = _rs_t0 + timedelta(hours=1)
_rs_rb1 = _InReader(FakeHass({"sensor.masonry_surf": FakeState("22.0", last_updated=_rs_t1), "binary_sensor.masonry_fire": FakeState("on", last_updated=_rs_t1)}), _rs_c_both._ctx._config, now=lambda: _rs_t1)
_rs_sb1 = _rs_mod.observe_cycle(_rs_mod.states_for(_rs_c_both), _rs_rb1, _rs_t1, 21.0, _rs_c_both._ctx._config, dt_h=1.0)["a"]
R.check(
    "stored surface + flag compensates lagging surface with core_lead_kwh during burn",
    _rs_sb1.core_lead_kwh > 10.0 and _rs_sb1.stored_kwh > _rs_sb1.core_lead_kwh,
    str(_rs_sb1),
)

# Instant kinds x {power, flag, both}: factor * power (measured) vs rated_kw (estimated); both -> power wins
_rs_inst_cases = {}
for _mode_lbl, _inst_extra in (
    ("power", {_in_const.CONF_ROOM_SOURCE_A_POWER_ENTITY: "sensor.panel_w", _in_const.CONF_ROOM_SOURCE_A_FACTOR: 3.0}),
    ("flag", {_in_const.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.panel_on", _in_const.CONF_ROOM_SOURCE_A_RATED_KW: 1.5}),
    ("both", {_in_const.CONF_ROOM_SOURCE_A_POWER_ENTITY: "sensor.panel_w", _in_const.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.panel_on", _in_const.CONF_ROOM_SOURCE_A_FACTOR: 3.0, _in_const.CONF_ROOM_SOURCE_A_RATED_KW: 1.5}),
):
    _ci = _t2_coord(room_source_a_kind="air-to-air", **_inst_extra)
    _ri = _InReader(FakeHass({"sensor.panel_w": FakeState("500", attributes={"unit_of_measurement": "W"}, last_updated=_rs_t0), "binary_sensor.panel_on": FakeState("on", last_updated=_rs_t0)}), _ci._ctx._config, now=lambda: _rs_t0)
    _rs_inst_cases[_mode_lbl] = _rs_mod.observe_cycle(_rs_mod.states_for(_ci), _ri, _rs_t0, 21.0, _ci._ctx._config, dt_h=0.25)["a"]
R.check(
    "instant kinds compute factor * power (measured) or rated_kw (estimated), power taking precedence when both set",
    abs(_rs_inst_cases["power"].release_kw - 1.5) < 1e-6 and _rs_inst_cases["power"].accuracy == "measured"
    and abs(_rs_inst_cases["flag"].release_kw - 1.5) < 1e-6 and _rs_inst_cases["flag"].accuracy == "estimated"
    and abs(_rs_inst_cases["both"].release_kw - 1.5) < 1e-6 and _rs_inst_cases["both"].accuracy == "measured",
    str(_rs_inst_cases),
)

# Bounds B1 (0.8 * E cap, min(3*tau, 24h) horizon, 1h instant cap), B2 (step cap), B3 (stale/12h + once-per-outage), B4 (cooling=0)
_rs_tmp_b1 = _t2_coord(**_rs_cfg_stored)
_rs_mod._STATES[_rs_tmp_b1] = {"a": _rs_mod.SlotState(stored_kwh=40.0, release_kw=4.0)}
_rs_fc_stored = _rs_mod.forecast(_rs_mod.states_for(_rs_tmp_b1), _rs_tmp_b1._ctx._config, None, 192, 0.25, cooling=False)
_rs_fc_inst = _rs_mod.forecast(_rs_mod.states_for(_ci), _ci._ctx._config, None, 48, 0.25, cooling=False)
_rs_fc_cool = _rs_mod.forecast(_rs_mod.states_for(_ci), _ci._ctx._config, None, 48, 0.25, cooling=True)
_rs_fc_cool_s = _rs_mod.forecast(_rs_mod.states_for(_rs_c_surf), _rs_c_surf._ctx._config, None, 48, 0.25, cooling=True)
R.check(
    "B1/B2/B4 forecast bounds: stored <= 0.8*E and zero beyond 24h, instant stops at 1h, cooling gives None",
    _rs_fc_stored is not None and abs(float(np.sum(_rs_fc_stored) * 0.25) - 32.0) < 1e-6
    and float(np.sum(_rs_fc_stored[96:])) == 0.0 and float(np.max(_rs_fc_stored)) <= 4.0 + 1e-9
    and _rs_fc_inst is not None and abs(float(np.sum(_rs_fc_inst[:4])) * 0.25 - 1.5) < 1e-6 and float(np.sum(_rs_fc_inst[4:])) == 0.0
    and _rs_fc_cool is None and _rs_fc_cool_s is None,
    f"stored_e={None if _rs_fc_stored is None else float(np.sum(_rs_fc_stored)*0.25):.3f} inst={None if _rs_fc_inst is None else float(np.sum(_rs_fc_inst[4:]))}",
)

# B3 staleness (> 60m numeric probe) & >12h stuck flag & once-per-outage warning
_rs_recs = []
class _RsCap(_rs_log.Handler):
    def emit(self, r):
        if "Room source slot" in r.getMessage():
            _rs_recs.append((r.levelno, r.getMessage()))
_rs_hnd = _RsCap()
_rs_lg = _rs_log.getLogger("heatpump_optimizer.room_source")
_rs_lg.addHandler(_rs_hnd)
try:
    _rs_cu = _t2_coord(**_rs_cfg_stored)
    _rs_u_ok = _InReader(FakeHass({"sensor.masonry_surf": FakeState("30.0", last_updated=_rs_t0), "binary_sensor.masonry_fire": FakeState("off", last_updated=_rs_t0)}), _rs_cu._ctx._config, now=lambda: _rs_t0)
    _rs_mod.observe_cycle(_rs_mod.states_for(_rs_cu), _rs_u_ok, _rs_t0, 21.0, _rs_cu._ctx._config, dt_h=0.25)
    _rs_stale_now = _rs_t0 + timedelta(minutes=65)
    _rs_u_st1 = _InReader(FakeHass({"sensor.masonry_surf": FakeState("30.0", last_updated=_rs_t0 - timedelta(minutes=1), last_reported=_rs_t0), "binary_sensor.masonry_fire": FakeState("off", last_updated=_rs_t0)}), _rs_cu._ctx._config, now=lambda: _rs_stale_now)
    _rs_st_bad1 = _rs_mod.observe_cycle(_rs_mod.states_for(_rs_cu), _rs_u_st1, _rs_stale_now, 21.0, _rs_cu._ctx._config, dt_h=0.25)["a"]
    _rs_st_bad2 = _rs_mod.observe_cycle(_rs_mod.states_for(_rs_cu), _rs_u_st1, _rs_stale_now + timedelta(minutes=5), 21.0, _rs_cu._ctx._config, dt_h=0.25)["a"]
    _rs_warns_stale = sum(1 for lvl, _ in _rs_recs if lvl == _rs_log.WARNING)
finally:
    _rs_lg.removeHandler(_rs_hnd)

_rs_cflg12 = _t2_coord(**{k: v for k, v in _rs_cfg_stored.items() if "surface_entity" not in k})
_rs_r_on0 = _InReader(FakeHass({"binary_sensor.masonry_fire": FakeState("on", last_updated=_rs_t0)}), _rs_cflg12._ctx._config, now=lambda: _rs_t0)
_rs_mod.observe_cycle(_rs_mod.states_for(_rs_cflg12), _rs_r_on0, _rs_t0, 21.0, _rs_cflg12._ctx._config, dt_h=0.25)
_rs_r_on13 = _InReader(FakeHass({"binary_sensor.masonry_fire": FakeState("on", last_updated=_rs_t0 + timedelta(hours=13))}), _rs_cflg12._ctx._config, now=lambda: _rs_t0 + timedelta(hours=13))
_rs_st_13 = _rs_mod.observe_cycle(_rs_mod.states_for(_rs_cflg12), _rs_r_on13, _rs_t0 + timedelta(hours=13), 21.0, _rs_cflg12._ctx._config, dt_h=0.25)["a"]
R.check(
    "B3 unknown on stale > 60m (warned once per outage) and flag stuck on > 12h; zero forecast while unknown",
    _rs_st_bad1.unknown and _rs_st_bad1.unknown_reason == "probe_unusable" and _rs_st_bad2.unknown and _rs_warns_stale == 1
    and _rs_mod.forecast(_rs_mod.states_for(_rs_cu), _rs_cu._ctx._config, None, 24, 0.25, cooling=False) is None
    and _rs_st_13.unknown and _rs_st_13.unknown_reason == "flag_stuck_on"
    and _rs_mod.forecast(_rs_mod.states_for(_rs_cflg12), _rs_cflg12._ctx._config, None, 24, 0.25, cooling=False) is None,
    f"warns={_rs_warns_stale} bad1={_rs_st_bad1.unknown_reason} f13={_rs_st_13.unknown_reason}",
)

# Restart persistence with decay exp(-age / tau), and unconfigured writes nothing
_rs_csav = _t2_coord(**_rs_cfg_stored)
_rs_mod._STATES[_rs_csav] = {"a": _rs_mod.SlotState(release_kw=2.0, stored_kwh=20.0, core_lead_kwh=4.0, firing_since=_rs_t0 - timedelta(hours=1), ignition_surface_c=22.0, last_at=_rs_t0)}
_rs_dump = _rs_mod.dump(_rs_mod.states_for(_rs_csav), _rs_csav._ctx._config, _rs_t0)
_rs_cread = _t2_coord(**_rs_cfg_stored)
_rs_mod.restore(_rs_mod.states_for(_rs_cread), _rs_cread._ctx._config, _rs_dump, _rs_t0 + timedelta(hours=10))
_rs_restored = _rs_mod._STATES[_rs_cread]["a"]
R.check(
    "restart dump/restore decays stored energy and core_lead by exp(-age / tau); unconfigured dumps empty",
    abs(_rs_restored.stored_kwh - 20.0 * float(np.exp(-1.0))) < 1e-3
    and abs(_rs_restored.core_lead_kwh - 4.0 * float(np.exp(-1.0))) < 1e-3
    and _rs_mod.dump(_rs_mod.states_for(_rs_csav), {}, _rs_t0) == {},
    f"restored={_rs_restored}",
)

# All 17 _learning_frozen caller verdicts: X, A, U, and measured vs estimated occupancy + unknown + furnace precedence
_rs_cfz = _t2_coord(indoor_temp_entity="sensor.in", outdoor_temp_entity="sensor.out", power_entity="sensor.pwr", thermal_power_entity="sensor.th", lower_floor_temp_entity="sensor.lo", dhw_temp_entity="sensor.dhw", buffer_tank_temp_entity="sensor.buf", **_rs_cfg_stored)
_rs_mod._STATES[_rs_cfz] = {"a": _rs_mod.SlotState(release_kw=1.5, mean_kw=1.5, accuracy="estimated", last_at=_rs_t0)}
_rs_S = _rs_lf.Sample
_rs_ask_rel = {
    "flow_lift(X)": _rs_cfz._learning_frozen(_in_const.CONF_OUTDOOR_TEMP_ENTITY, sample=_rs_S.SPACE_HEAT, evidence=_rs_lf.Evidence(room_heat=_rs_lf.ROOM_HEAT_EXCLUDED)),
    "ceiling(none)": _rs_cfz._learning_frozen(_in_const.CONF_POWER_ENTITY, sample=_rs_S.CEILING),
    "freq(X)": _rs_cfz._learning_frozen(_in_const.CONF_POWER_ENTITY, evidence=_rs_lf.EXCLUDED_ROOM_EVIDENCE),
    "cop(X)": _rs_cfz._learning_frozen(_in_const.CONF_POWER_ENTITY, sample=_rs_S.SPACE_HEAT, evidence=_rs_lf.EXCLUDED_ROOM_EVIDENCE),
    "buffer(X)": _rs_cfz._learning_frozen(_in_const.CONF_BUFFER_TANK_TEMP_ENTITY, evidence=_rs_lf.EXCLUDED_ROOM_EVIDENCE),
    "house(A)": _rs_cfz._learning_frozen(_in_const.CONF_INDOOR_TEMP_ENTITY, sample=_rs_S.SPACE_HEAT, evidence=_rs_lf.ACCOUNTED_ROOM_EVIDENCE),
    "lower(A)": _rs_cfz._learning_frozen(_in_const.CONF_INDOOR_TEMP_ENTITY, sample=_rs_S.SPACE_HEAT, evidence=_rs_lf.ACCOUNTED_ROOM_EVIDENCE),
    "curve(U)": _rs_cfz._learning_frozen(_in_const.CONF_INDOOR_TEMP_ENTITY, sample=_rs_S.COMFORT),
    "gains_est(U)": _rs_cfz._learning_frozen(_in_const.CONF_INDOOR_TEMP_ENTITY, sample=_rs_S.OCCUPANCY, evidence=_rs_mod.occupancy_evidence(_rs_mod.states_for(_rs_cfz))),
    "unhealthy(X)": _rs_cfz._learning_frozen(_in_const.CONF_INDOOR_TEMP_ENTITY, evidence=_rs_lf.EXCLUDED_ROOM_EVIDENCE),
    "defrost(none)": _rs_cfz._learning_frozen(sample=_rs_S.DELIVERED_RATIO),
    "acc_pwr(X)": _rs_cfz._learning_frozen(_in_const.CONF_POWER_ENTITY, evidence=_rs_lf.EXCLUDED_ROOM_EVIDENCE),
    "acc_draw(X)": _rs_cfz._learning_frozen(_in_const.CONF_POWER_ENTITY, sample=_rs_S.SPACE_HEAT, evidence=_rs_lf.EXCLUDED_ROOM_EVIDENCE),
    "acc_lead(A)": _rs_cfz._learning_frozen(_in_const.CONF_INDOOR_TEMP_ENTITY, evidence=_rs_lf.ACCOUNTED_ROOM_EVIDENCE),
    "dhw(none)": _rs_cfz._learning_frozen(_in_const.CONF_DHW_TEMP_ENTITY, sample=_rs_S.PLANT),
    "quiet(X)": _rs_cfz._learning_frozen(_in_const.CONF_INDOOR_TEMP_ENTITY, sample=_rs_S.OCCUPANCY, evidence=_rs_lf.EXCLUDED_ROOM_EVIDENCE),
    "sysid(U)": _rs_cfz._learning_frozen(_in_const.CONF_INDOOR_TEMP_ENTITY, _in_const.CONF_OUTDOOR_TEMP_ENTITY, sample=_rs_S.SPACE_HEAT),
}
# Switch occupancy to measured power -> gains(A) passes!
_rs_mod._STATES[_rs_cfz] = {"a": _rs_mod.SlotState(release_kw=1.5, mean_kw=1.5, accuracy="measured", last_at=_rs_t0)}
_rs_gains_meas = _rs_cfz._learning_frozen(_in_const.CONF_INDOOR_TEMP_ENTITY, sample=_rs_S.OCCUPANCY, evidence=_rs_mod.occupancy_evidence(_rs_mod.states_for(_rs_cfz)))
# Switch to unknown -> A & U callers freeze room_source_unmodelled while X passes; furnace external_heat outranks all
_rs_mod._STATES[_rs_cfz] = {"a": _rs_mod.SlotState(unknown=True, unknown_reason="probe_unusable", last_at=_rs_t0)}
_rs_unk_a = _rs_cfz._learning_frozen(_in_const.CONF_INDOOR_TEMP_ENTITY, sample=_rs_S.SPACE_HEAT, evidence=_rs_lf.ACCOUNTED_ROOM_EVIDENCE)
_rs_unk_u = _rs_cfz._learning_frozen(_in_const.CONF_INDOOR_TEMP_ENTITY, sample=_rs_S.COMFORT)
_rs_unk_x = _rs_cfz._learning_frozen(_in_const.CONF_INDOOR_TEMP_ENTITY, evidence=_rs_lf.EXCLUDED_ROOM_EVIDENCE)
_rs_cfz._external_heat_active = True
_rs_furn_beats = _rs_cfz._learning_frozen(_in_const.CONF_INDOOR_TEMP_ENTITY, sample=_rs_S.SPACE_HEAT, evidence=_rs_lf.ACCOUNTED_ROOM_EVIDENCE)
R.check(
    "all 17 _learning_frozen callers obey A/X/U verdicts, measured occupancy folds, unknown freezes A/U, furnace outranks",
    _rs_ask_rel["curve(U)"] == _rs_lf.REASON_ROOM_SOURCE
    and _rs_ask_rel["gains_est(U)"] == _rs_lf.REASON_ROOM_SOURCE
    and _rs_ask_rel["sysid(U)"] == _rs_lf.REASON_ROOM_SOURCE
    and all(_rs_ask_rel[k] is None for k in _rs_ask_rel if k not in {"curve(U)", "gains_est(U)", "sysid(U)"})
    and _rs_gains_meas is None
    and _rs_unk_a == _rs_lf.REASON_ROOM_SOURCE_UNMODELLED and _rs_unk_u == _rs_lf.REASON_ROOM_SOURCE_UNMODELLED
    and _rs_unk_x is None and _rs_furn_beats == _rs_lf.REASON_EXTERNAL_HEAT,
    f"rel={_rs_ask_rel} meas={_rs_gains_meas} unk=({_rs_unk_a},{_rs_unk_u},{_rs_unk_x}) furn={_rs_furn_beats}",
)

# The same 17-caller table over each other slot shape (#4301 review): a surface-only and a flag-only stored
# slot and an instant kind. A releasing slot freezes exactly the three U callers; a zero-release slot reads
# the table of the unconfigured install, which is the null control.
_rs_fz_sensors = dict(indoor_temp_entity="sensor.in", outdoor_temp_entity="sensor.out", power_entity="sensor.pwr", thermal_power_entity="sensor.th", lower_floor_temp_entity="sensor.lo", dhw_temp_entity="sensor.dhw", buffer_tank_temp_entity="sensor.buf")


def _rs_freeze_table(slot_cfg, state):
    c = _t2_coord(**_rs_fz_sensors, **slot_cfg)
    if state is not None:
        _rs_mod._STATES[c] = {"a": state}
    ev_x, ev_a = _rs_lf.EXCLUDED_ROOM_EVIDENCE, _rs_lf.ACCOUNTED_ROOM_EVIDENCE
    k_in, k_out, k_pwr = _in_const.CONF_INDOOR_TEMP_ENTITY, _in_const.CONF_OUTDOOR_TEMP_ENTITY, _in_const.CONF_POWER_ENTITY
    f = c._learning_frozen
    return {
        "flow_lift(X)": f(k_out, sample=_rs_S.SPACE_HEAT, evidence=_rs_lf.Evidence(room_heat=_rs_lf.ROOM_HEAT_EXCLUDED)),
        "ceiling(none)": f(k_pwr, sample=_rs_S.CEILING),
        "freq(X)": f(k_pwr, evidence=ev_x),
        "cop(X)": f(k_pwr, sample=_rs_S.SPACE_HEAT, evidence=ev_x),
        "buffer(X)": f(_in_const.CONF_BUFFER_TANK_TEMP_ENTITY, evidence=ev_x),
        "house(A)": f(k_in, sample=_rs_S.SPACE_HEAT, evidence=ev_a),
        "lower(A)": f(k_in, sample=_rs_S.SPACE_HEAT, evidence=ev_a),
        "curve(U)": f(k_in, sample=_rs_S.COMFORT),
        "gains_est(U)": f(k_in, sample=_rs_S.OCCUPANCY, evidence=_rs_mod.occupancy_evidence(_rs_mod.states_for(c))),
        "unhealthy(X)": f(k_in, evidence=ev_x),
        "defrost(none)": f(sample=_rs_S.DELIVERED_RATIO),
        "acc_pwr(X)": f(k_pwr, evidence=ev_x),
        "acc_draw(X)": f(k_pwr, sample=_rs_S.SPACE_HEAT, evidence=ev_x),
        "acc_lead(A)": f(k_in, evidence=ev_a),
        "dhw(none)": f(_in_const.CONF_DHW_TEMP_ENTITY, sample=_rs_S.PLANT),
        "quiet(X)": f(k_in, sample=_rs_S.OCCUPANCY, evidence=ev_x),
        "sysid(U)": f(k_in, k_out, sample=_rs_S.SPACE_HEAT),
    }


_rs_fz_shapes = {
    "surface-only": {k: v for k, v in _rs_cfg_stored.items() if "flag" not in k},
    "flag-only": {k: v for k, v in _rs_cfg_stored.items() if "surface_entity" not in k},
    "instant": {_in_const.CONF_ROOM_SOURCE_A_KIND: "air-to-air", _in_const.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.panel_on", _in_const.CONF_ROOM_SOURCE_A_RATED_KW: 1.5},
}
_rs_fz_unconf = _rs_freeze_table({}, None)
_rs_fz_u = {"curve(U)", "gains_est(U)", "sysid(U)"}
_rs_fz_rel = {n: _rs_freeze_table(cfg, _rs_mod.SlotState(release_kw=1.5, mean_kw=1.5, accuracy="estimated", last_at=_rs_t0)) for n, cfg in _rs_fz_shapes.items()}
_rs_fz_zero = {n: _rs_freeze_table(cfg, _rs_mod.SlotState(release_kw=0.0, mean_kw=0.0, accuracy="estimated", last_at=_rs_t0)) for n, cfg in _rs_fz_shapes.items()}
R.check(
    "17-caller freeze table per slot shape (surface-only, flag-only, instant): releasing freezes only the U callers, "
    "zero release equals the unconfigured install",
    len(_rs_fz_unconf) == 17 and all(v is None for v in _rs_fz_unconf.values())
    and all(t[k] == (_rs_lf.REASON_ROOM_SOURCE if k in _rs_fz_u else _rs_fz_unconf[k]) for t in _rs_fz_rel.values() for k in t)
    and all(t == _rs_fz_unconf for t in _rs_fz_zero.values()),
    f"unconf={_rs_fz_unconf} rel={_rs_fz_rel} zero={_rs_fz_zero}",
)

# #4301 call sites: each learner and each replay or solve step reaches the room source through its own line.
from heatpump_optimizer import coordinator as _rs_co  # noqa: E402
from heatpump_optimizer.plan_step import plan_step_start as _rs_pss  # noqa: E402

_rs_rel = {"a": _rs_mod.SlotState(release_kw=1.5, mean_kw=1.5, accuracy="estimated", last_at=_rs_t0)}


def _rs_live(**extra):
    c = _t2_coord(**_rs_cfg_stored, **extra)
    _rs_mod._STATES[c] = dict(_rs_rel)
    c._current_state.outdoor_temperature = -5.0
    c._current_action = {"power": 3.0, "dhw_power": 0.0}
    c._measured_power = 2.6
    learners_of(c).flow_bias.observe_temps(55.0)
    return c


_rs_f = _rs_live()
learners_of(_rs_f).fold_flow_lift(_rs_f._commanded_split())
_rs_b = _rs_live()
learners_of(_rs_b)._last_buffer_temp_sample, learners_of(_rs_b)._last_buffer_sample_time, learners_of(_rs_b)._buffer_heating_since_sample = 50.0, _rs_t0, False
_wp_dt.freeze(_rs_t0 + timedelta(hours=1))
try:
    asyncio.run(learners_of(_rs_b).async_learn_buffer(48.0))
finally:
    _wp_dt.freeze(None)
R.check(
    "a releasing room source is excluded, not frozen, for the flow-lift fold and the buffer-cooling learner",
    learners_of(_rs_f).flow_bias.samples == 1 and _rs_b._learner_freezes.last is None,
    f"flow samples {learners_of(_rs_f).flow_bias.samples}, buffer freeze {_rs_b._learner_freezes.last!r}",
)

_rs_a = _rs_live(indoor_temp_entity="sensor.in", power_entity="sensor.pwr")
_rs_a._current_state.room_temperature = 21.0
_rs_a.hass.states.set("sensor.in", FakeState("21.0"))
_rs_a.hass.states.set("sensor.pwr", FakeState("1500"))
_rs_settled = []
_rs_a._settle_defrost = lambda *a, **k: _rs_settled.append("defrost")
_rs_a._accuracy.score_lead_predictions = lambda *a, **k: _rs_settled.append("lead")
_rs_a._pending_prediction = {"when": _rs_t0 - timedelta(minutes=30), "predicted_temp": 20.5, "power": 2.0,
                             "solar": 0.0, "outdoor": -2.0, "split": _rs_a._commanded_split()}
_wp_dt.freeze(_rs_t0)
try:
    _rs_a._record_accuracy()
finally:
    _wp_dt.freeze(None)
R.check(
    "while a room source releases, the lead-time settlement (accounted) and the defrost settlement (excluded) still run",
    _rs_settled == ["lead", "defrost"],
    f"settled {_rs_settled}",
)

_rs_h, _rs_hk = _rs_live(), []
_rs_real = _rs_co._hybrid_replay, _rs_co.hybrid_source.source_step
_rs_co._hybrid_replay = lambda *a: _rs_hk.append(a) or (0.0, 0.0)
_rs_co.hybrid_source.source_step = lambda *a, **k: "STEP"
try:
    asyncio.run(_rs_co._observe_hybrid_interval(_rs_h, SimpleNamespace(state=_rs_h._current_state, power=2.0, dt_h=0.5, start=_rs_t0)))
finally:
    _rs_co._hybrid_replay, _rs_co.hybrid_source.source_step = _rs_real
_rs_ikw = _rs_mod.interval_kw(_rs_mod.states_for(_rs_h), _rs_h._ctx._config, _rs_h._ctx._thermal_params)
R.check(
    "the hybrid replay step carries the room source's interval heat as its last argument",
    len(_rs_hk) == 1 and _rs_ikw is not None and _rs_hk[0][-1] == _rs_ikw and _rs_hk[0][-2] == "STEP",
    f"args tail {[a[-2:] for a in _rs_hk]}, interval_kw {_rs_ikw}",
)

# The settlement replay (#4295) runs the span since the previous house sample, the window
# ``room_source.observe_cycle`` averages ``mean_kw`` over, so it carries the same room heat:
# a fabric interval under another settled source, and the span the fabric gates left open.
_rs_sk = {}
_rs_real = (_rs_co._hybrid_replay, _rs_co.hybrid_source.source_step, _rs_co.hybrid_source.settlement_step,
            _rs_co._settlement_span)
_rs_span = SimpleNamespace(state=_rs_h._current_state, power=2.0, dt_h=0.5, start=_rs_t0)
_rs_co.hybrid_source.source_step = lambda *a, **k: "STEP"
_rs_co.hybrid_source.settlement_step = lambda *a, **k: "SETTLE"
_rs_co._settlement_span = lambda *a, **k: _rs_span
try:
    for _rs_case, _rs_iv in (("interval", _rs_span), ("span", None)):
        _rs_sk[_rs_case] = []
        _rs_co._hybrid_replay = lambda *a, _l=_rs_sk[_rs_case]: _l.append(a) or (0.0, 0.0)
        asyncio.run(_rs_co._observe_hybrid_interval(_rs_h, _rs_iv, _rs_h._current_state, _rs_t0))
finally:
    (_rs_co._hybrid_replay, _rs_co.hybrid_source.source_step, _rs_co.hybrid_source.settlement_step,
     _rs_co._settlement_span) = _rs_real
_rs_tails = {k: [a[-2:] for a in v] for k, v in _rs_sk.items()}
R.check(
    "the settlement replay carries the room source's interval heat, on a fabric interval and on the open span",
    _rs_tails == {"interval": [("STEP", _rs_ikw), ("SETTLE", _rs_ikw)], "span": [("SETTLE", _rs_ikw)]},
    f"args tails {_rs_tails}, interval_kw {_rs_ikw}",
)

_rs_arr = np.array([[0.5, 0.25]] * 4)
_rs_z = np.zeros(4)
_rs_ser = _rs_co.ForecastArrays(np.ones(4), _rs_z, _rs_z, _rs_z, _rs_z, np.ones(4, dtype=bool), _rs_z).series(None, None, None, _rs_arr)
_rs_sr = _rs_live()
_rs_mod._STATES[_rs_sr] = {"a": _rs_mod.SlotState(stored_kwh=40.0, release_kw=4.0)}
_rs_sr_f = _rs_sr._solve_record(_rs_pss(_rs_t0), _rs_co.ForecastArrays(np.ones(8), np.zeros(8), np.zeros(8), np.zeros(8), np.zeros(8), np.ones(8, dtype=bool), np.zeros(8))).inputs.forecast
R.check(
    "ForecastArrays.series hands the room heat to the series, and the solve record builds it from room_source.forecast",
    _rs_ser.room_heat_kw is _rs_arr and _rs_sr_f.room_heat_kw is not None and float(np.max(_rs_sr_f.room_heat_kw)) > 0.0,
    f"series {_rs_ser.room_heat_kw!r}, solve {_rs_sr_f.room_heat_kw!r}",
)

_rs_k, _rs_tl, _rs_ev, _rs_tick = _rs_live(), [], [], [0]
_rs_k._external_heat.update, _rs_upd = (lambda obs: _rs_ev.append(obs.now) or _rs_upd(obs)), _rs_k._external_heat.update


def _rs_ticking():
    _rs_tick[0] += 1
    return _rs_t0 + timedelta(seconds=_rs_tick[0])


_rs_real_tl, _rs_real_now = _rs_co.tank_levels, _wp_dt.now
_rs_co.tank_levels = lambda *a, **kw: _rs_tl.append(a[-1]) or _rs_real_tl(*a, **kw)
_wp_dt.now = _rs_ticking
try:
    _rs_k._update_external_heat_detection(_rs_co._live_reader(_rs_k))
finally:
    _rs_co.tank_levels, _wp_dt.now = _rs_real_tl, _rs_real_now
R.check(
    "the external-heat cycle reads the clock once: the tank levels and the observation share one instant",
    len(_rs_tl) == 1 and len(_rs_ev) == 1 and _rs_tl[0] == _rs_ev[0],
    f"tank_levels now {_rs_tl}, observation now {_rs_ev}",
)

# Edge values of the room-source estimator (#4301): bounds, clamps and guards.
_rs_sp = _rs_mod.specs(_rs_cfg_stored)[0]
_rs_ia = _rs_mod._integrate_flag_stored
_rs_fs, _rs_now = _rs_t0, _rs_t0 + timedelta(hours=1)


def _rs_safe(fn, *args):
    try:
        return fn(*args)
    except ZeroDivisionError:
        return "ZeroDivisionError"


def _rs_bal(dt, prev=0.0, t0_h=0.0, fired=True):  # kWh charged: delivered + stored - prev
    e, d, _r = _rs_ia(_rs_sp, prev, _rs_fs if fired else None, _rs_fs + timedelta(hours=t0_h), _rs_now, dt)
    return d + e - prev


_rs_fc40 = _rs_mod.slot_forecast(
    _rs_mod.specs({**_rs_cfg_stored, _in_const.CONF_ROOM_SOURCE_A_DECAY_HOURS: 40.0})[0],
    _rs_mod.SlotState(stored_kwh=40.0), 192, 0.25)
_rs_sp0 = replace(_rs_sp, decay_hours=0.0)
_rs_st0 = _rs_mod.SlotState()
_rs_stuck = lambda h: _rs_mod._unknown_reason(None, None, None, _rs_fs, _rs_fs + h)  # noqa: E731
_rs_s_dec0 = _rs_safe(_rs_mod._step_stored, _rs_sp0, _rs_st0, _InNs(value=30.0), None, None, None, "estimated", 21.0, _rs_now, 0.25)
_rs_s_dt0 = _rs_safe(_rs_mod._step_stored, _rs_sp, _rs_mod.SlotState(stored_kwh=5.0), None, None, None, None, "estimated", 21.0, _rs_now, 0.0)
R.check(
    "room-source weights clamp the upper ratio to [0, 1], a pure upper zone takes all, a slot is active only for a known slot name",
    [_rs_mod._zone_weights(zone, _InNs(two_zone_enabled=True, upper_floor_area_ratio=ratio))
     for zone, ratio in (("both", -0.5), ("both", 1.5), ("upper", 0.3), ("lower", 0.3))]
    == [(0.0, 1.0), (1.0, 0.0), (1.0, 0.0), (0.0, 1.0)]
    and _rs_mod.slot_active(_rs_cfg_stored, "a") and not _rs_mod.slot_active({_in_const.CONF_ROOM_SOURCE_B_KIND: "masonry"}, "z"),
    "",
)
R.check(
    "room-source option parsing: a value at the floor is the default for positive fields and kept for non-negative ones; a non-string foreign entity is ignored",
    _rs_mod._positive_or(0.0, 5.0) == 5.0 and _rs_mod._positive_or(1e-3, 5.0, 1e-3) == 5.0 and _rs_mod._positive_or(2.0, 5.0) == 2.0
    and _rs_mod._nonneg_or(0.0, 5.0) == 0.0 and _rs_mod._nonneg_or(-1.0, 5.0) == 5.0
    and _rs_mod.refusal({**_rs_cfg_stored, _in_const.CONF_EXTERNAL_HEAT_ENTITY: ["x"]}) == {},
    "",
)
R.check(
    "stored flag-only integration: kWh charged is firing_kwh/burn_hours over the burn time left (nothing off-burn, from a prior stamp "
    "after ignition or a stored prior), a negative prior store or an earlier prior stamp changes nothing, a clock running back "
    "delivers nothing, a zero step keeps the store exactly, and a zero decay is clamped",
    abs(_rs_bal(0.5) - 7.5) < 1e-9 and abs(_rs_bal(3.0) - 30.0) < 1e-9 and abs(_rs_bal(3.0, 5.0) - 30.0) < 1e-9
    and abs(_rs_bal(3.0, t0_h=1.0) - 15.0) < 1e-9 and abs(_rs_bal(1.0, 5.0, fired=False)) < 1e-9
    and _rs_ia(_rs_sp, -5.0, _rs_fs, _rs_fs, _rs_now, 1.0) == _rs_ia(_rs_sp, 0.0, _rs_fs, _rs_fs, _rs_now, 1.0)
    and _rs_ia(_rs_sp, 5.0, _rs_fs, _rs_fs - timedelta(hours=1), _rs_now, 3.0) == _rs_ia(_rs_sp, 5.0, _rs_fs, _rs_fs, _rs_now, 3.0)
    and _rs_ia(_rs_sp, 5.0, None, None, _rs_now, -1.0)[1] == 0.0
    and _rs_ia(_rs_sp, 0.1, _rs_fs, None, _rs_now, 0.0)[:2] == (0.1, 0.0)
    and not isinstance(_rs_safe(_rs_ia, _rs_sp0, 5.0, None, None, _rs_now, 1.0), str),
    f"bal={_rs_bal(0.5)},{_rs_bal(3.0)},{_rs_bal(3.0, t0_h=1.0)}",
)
R.check(
    "room-source stored forecast stops at 24h even when 3*tau is longer; a flag stuck exactly 12h is not yet stuck; "
    "a zero-decay spec and a zero step stay finite in the stored step",
    _rs_fc40 is not None and float(_rs_fc40[95]) > 0.0 and float(np.sum(_rs_fc40[96:])) == 0.0
    and _rs_stuck(timedelta(hours=12)) is None and _rs_stuck(timedelta(hours=12, seconds=1)) == "flag_stuck_on"
    and not isinstance(_rs_s_dec0, str) and 0.0 < _rs_s_dec0.release_kw < float("inf")
    and not isinstance(_rs_s_dt0, str) and _rs_s_dt0.mean_kw == _rs_s_dt0.release_kw,
    f"{_rs_s_dec0} {_rs_s_dt0}",
)

# boost.persist_room_source (#4301): an unconfigured entry leaves no state, and the hourly throttle admits exactly 1h.
from heatpump_optimizer import boost as _rs_boost  # noqa: E402

_rs_saves: list = []


class _RsStore:
    async def async_save(self, data):
        _rs_saves.append(data)


_rs_boost_store = _rs_boost.room_source_store
_rs_boost.room_source_store = lambda coord: _RsStore()
_rs_cb = _t2_coord(**_rs_cfg_stored)
_rs_cu0 = _t2_coord()
_rs_mod._STATES[_rs_cb] = {"a": _rs_mod.SlotState(stored_kwh=5.0, last_at=_rs_t0)}
_rs_counts = []
try:
    asyncio.run(_rs_boost.persist_room_source(_rs_cu0, {}, throttle=False))
    for _rs_sec in (0, 3599, 3600):
        _rs_wp_t = _rs_t0 + timedelta(seconds=_rs_sec)
        _wp_dt.freeze(_rs_wp_t)
        asyncio.run(_rs_boost.persist_room_source(_rs_cb, _rs_cb._ctx._config))
        _rs_counts.append(len(_rs_saves))
finally:
    _wp_dt.freeze(None)
    _rs_boost.room_source_store = _rs_boost_store
    _rs_boost._ROOM_SAVED_AT.pop(_rs_cb, None)
R.check(
    "persist_room_source: an unconfigured entry gets no state dict; saves at 0s, not again at 3599s, again at exactly 3600s",
    _rs_cu0 not in _rs_mod._STATES and _rs_counts == [1, 1, 2],
    f"counts={_rs_counts}",
)

# Further #4301 edges: decay of the core lead, the observe_cycle step, recovery log, horizon fill and forecast bounds.
def _rs_try(fn, *args):
    try:
        return fn(*args)
    except Exception as exc:  # noqa: BLE001
        return type(exc).__name__


_rs_ok = lambda **kw: _InNs(ok=True, **kw)  # noqa: E731
_rs_cl = _rs_mod._step_stored(_rs_sp, _rs_mod.SlotState(core_lead_kwh=5.0, last_at=_rs_fs), _rs_ok(value=21.0), _rs_ok(flag=False),
                              None, None, "estimated", 21.0, _rs_now, 1.0)
_rs_ce = _t2_coord(**{k: v for k, v in _rs_cfg_stored.items() if "flag" not in k})
_rs_ce_cfg = _rs_ce._ctx._config
_rs_ce_dts, _rs_ce_lv = [], []
_rs_ce_recs = []


class _RsCap2(_rs_log.Handler):
    def emit(self, r):
        if "Room source slot" in r.getMessage():
            _rs_ce_recs.append(r.levelno)


_rs_ce_h, _rs_ce_lvl = _RsCap2(), _rs_lg.level
_rs_lg.addHandler(_rs_ce_h)
_rs_lg.setLevel(_rs_log.INFO)
try:
    for _rs_ce_min, _rs_ce_upd in ((0, 0), (60, 60), (125, 60), (130, 60), (135, 135), (140, 140)):
        _rs_ce_t = _rs_t0 + timedelta(minutes=_rs_ce_min)
        _rs_ce_rd = _InReader(FakeHass({"sensor.masonry_surf": FakeState("31.0", last_updated=_rs_t0 + timedelta(minutes=_rs_ce_upd - 1), last_reported=_rs_t0 + timedelta(minutes=_rs_ce_upd))}),
                              _rs_ce_cfg, now=lambda t=_rs_ce_t: t)
        _rs_ce_a = _rs_mod.observe_cycle(_rs_mod.states_for(_rs_ce), _rs_ce_rd, _rs_ce_t, 21.0, _rs_ce_cfg)["a"]
        _rs_ce_dts.append(None if _rs_ce_a.unknown else _rs_ce_a.delivered_kwh / _rs_ce_a.mean_kw)
finally:
    _rs_lg.removeHandler(_rs_ce_h)
    _rs_lg.setLevel(_rs_ce_lvl)
_rs_fh_calls: list = []
_rs_fh_a = _rs_mod._fill_horizon(5, 1.0, 3.0, lambda a, b: 1.0)
_rs_fh_b = _rs_mod._fill_horizon(5, 1.0, 2.5, lambda a, b: _rs_fh_calls.append((a, b)) or 1.0)
R.check(
    "room-source stored step decays a non-firing core lead; observe_cycle's first step is the configured interval and a later one the "
    "elapsed hours; the recovery line logs once, at the unknown-to-known cycle; an unconfigured entry reads no params",
    0.0 < _rs_cl.core_lead_kwh < 5.0 and _rs_cl.stored_kwh == _rs_cl.core_lead_kwh
    and abs(_rs_ce_dts[0] - _rs_ce_cfg.optimization_interval / 60.0) < 1e-9 and abs(_rs_ce_dts[1] - 1.0) < 1e-9
    and _rs_ce_dts[2:4] == [None, None] and _rs_ce_recs == [_rs_log.WARNING, _rs_log.INFO]
    and _rs_try(_rs_mod._active_weighted, _rs_cfg_stored, {}, _InNs(upper_floor_area_ratio="x")) == [],
    f"dts={_rs_ce_dts} recs={_rs_ce_recs}",
)
R.check(
    "room-source horizon fill stops at the cap (no step starts at it), clips the last step to it, and an all-zero fill is None; "
    "a zero release is None even at a zero step",
    [float(v) for v in _rs_fh_a] == [1.0, 1.0, 1.0, 0.0, 0.0] and _rs_fh_calls == [(0, 1.0), (1.0, 2.0), (2.0, 2.5)]
    and _rs_mod._fill_horizon(3, 1.0, 3.0, lambda a, b: 0.0) is None
    and _rs_try(_rs_mod._instant_forecast, _rs_mod.SlotState(release_kw=0.0), 0.0, 4, 0.0) is None,
    f"{_rs_fh_calls}",
)

# Further #4301 edges (2): forecast caps and guards, releasing threshold, bounded floats, restore guards, view.
_rs_SS = _rs_mod.SlotState
_rs_isp = _rs_mod.specs({_in_const.CONF_ROOM_SOURCE_A_KIND: "air-to-air", _in_const.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.panel_on"})[0]
_rs_arr = lambda a: None if a is None or isinstance(a, str) else [round(float(v), 6) for v in a]  # noqa: E731
_rs_exps: list = []
_rs_math0 = _rs_mod.math


class _RsMath:
    def __getattr__(self, name):
        return getattr(_rs_math0, name)

    def exp(self, x):
        _rs_exps.append(x)
        return _rs_math0.exp(x)


_rs_mod.math = _RsMath()
try:
    _rs_budget = _rs_mod._stored_forecast(replace(_rs_sp, decay_hours=0.5), _rs_SS(stored_kwh=10.0), 100.0, 8, 0.25)
finally:
    _rs_mod.math = _rs_math0
_rs_nocap = _rs_mod.slot_forecast(replace(_rs_sp, rated_kw=0.0), _rs_SS(stored_kwh=8.0), 4, 0.25)
_rs_lift = _rs_mod.slot_forecast(_rs_sp, _rs_SS(stored_kwh=40.0, release_kw=0.5), 4, 0.25)
R.check(
    "room-source forecast: the instant series is the release capped at the step cap (a zero cap is no cap) and ramps over a partial "
    "last step; a per-step stored cap binds, a zero cap is no cap, rated power lifts a smaller release's cap, a spent 0.8*E budget stops "
    "the fill, a zero decay is clamped and a zero stored energy with an invalid size is None",
    _rs_arr(_rs_mod._instant_forecast(_rs_SS(release_kw=4.0), 1.0, 4, 0.25)) == [1.0] * 4
    and _rs_arr(_rs_mod._instant_forecast(_rs_SS(release_kw=2.0), 0.0, 4, 0.25)) == [2.0] * 4
    and _rs_arr(_rs_mod._instant_forecast(_rs_SS(release_kw=2.0), 5.0, 5, 0.4)) == [2.0, 2.0, 1.0, 0.0, 0.0]
    and _rs_try(_rs_mod._stored_forecast, _rs_sp, _rs_SS(stored_kwh=0.0), 1.0, -1, 0.25) is None
    and _rs_arr(_rs_try(_rs_mod._stored_forecast, _rs_sp0, _rs_SS(stored_kwh=5.0), 10.0, 4, 0.25)) is not None
    and len(_rs_exps) == 2 * int(np.count_nonzero(_rs_budget))
    and _rs_arr(_rs_mod._stored_forecast(_rs_sp, _rs_SS(stored_kwh=40.0), 1.0, 8, 0.25)) == [1.0] * 8
    and _rs_nocap is not None and float(_rs_nocap[0]) > 0.0
    and abs(float(_rs_lift[0]) - _rs_sp.rated_kw) < 1e-9,
    f"exps={len(_rs_exps)} budget={_rs_arr(_rs_budget)} lift={_rs_arr(_rs_lift)}",
)
R.check(
    "room-source slot_forecast: an unknown slot or a zero step is None for both kinds; releasing needs mean power above 0.05 kW; "
    "freeze fields are empty when unconfigured",
    _rs_mod.slot_forecast(_rs_sp, _rs_SS(unknown=True, stored_kwh=5.0), 4, 0.25) is None
    and _rs_mod.slot_forecast(_rs_isp, _rs_SS(unknown=True, release_kw=2.0), 4, 0.25) is None
    and _rs_try(_rs_mod.slot_forecast, _rs_sp, _rs_SS(stored_kwh=5.0), 4, 0.0) is None
    and _rs_try(_rs_mod.slot_forecast, _rs_isp, _rs_SS(release_kw=2.0), 4, 0.0) is None
    and _rs_mod._is_releasing(_rs_SS(mean_kw=0.05)) is False and _rs_mod._is_releasing(_rs_SS(mean_kw=0.0501)) is True
    and _rs_mod.freeze_fields({}, {}) == {},
    "",
)
_rs_rst: dict = {}
_rs_rst_err = [_rs_try(_rs_mod.restore, _rs_rst, _rs_cfg_stored, raw, _rs_t0) for raw in (None, [], {"a": {"stored_kwh": 5.0}})]
_rs_fut = {"a": {"at": (_rs_t0 + timedelta(hours=10)).isoformat(), "stored_kwh": 20.0}}
_rs_rst_fut = {}
_rs_mod.restore(_rs_rst_fut, _rs_cfg_stored, _rs_fut, _rs_t0)
R.check(
    "room-source bounded floats keep both ends and drop None or out-of-range; restore ignores a non-mapping record set, a missing "
    "stamp, keeps a future stamp undecayed; view is None unconfigured and lists a configured slot",
    _rs_mod._bounded_float(None, 0.0, 1.0) is None and _rs_mod._bounded_float(5.0, 0.0, 1.0) is None
    and _rs_mod._bounded_float(0.0, 0.0, 1.0) == 0.0 and _rs_mod._bounded_float(1.0, 0.0, 1.0) == 1.0
    and _rs_rst_err == [None, None, None] and _rs_rst == {}
    and abs(_rs_rst_fut["a"].stored_kwh - 20.0) < 1e-9
    and _rs_mod.view({}, {}) is None and _rs_mod.view({"a": _rs_SS()}, _rs_cfg_stored)["a"]["kind"] == "masonry",
    f"err={_rs_rst_err} fut={_rs_rst_fut}",
)

# ---------------------------------------------------------------------------
# R11-OUTSIDE-SOLAR-FORECAST-SENSOR: user PV production forecast sensors
# ---------------------------------------------------------------------------
R.section("R11-OUTSIDE-SOLAR-FORECAST-SENSOR: PV forecast sensors, shapes, units and failures")
import logging as _pvf_log  # noqa: E402
import math as _pvf_math  # noqa: E402
from harness import FakeEntry as _PvfFakeEntry  # noqa: E402
from heatpump_optimizer import log_latch as _pvf_latch  # noqa: E402
from heatpump_optimizer import pv_forecast as _pvf  # noqa: E402
from heatpump_optimizer import replay_doc as _pvf_rd  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _PvfCoord  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _PvfEntryConfig  # noqa: E402
from heatpump_optimizer.inputs import entry_reader as _pvf_entry_reader  # noqa: E402

_PVF_T0 = datetime(2026, 6, 15, 0, 0, tzinfo=UTC)
_PVF_KEY = _in_const.CONF_PV_FORECAST_ENTITIES


def _pvf_step(h_min: int, end_min: int | None = None, val: object = 0.0, *, solcast: bool = False) -> dict:
    s = (_PVF_T0 + timedelta(minutes=h_min)).isoformat()
    if solcast:
        row: dict = {"period_start": s, "pv_estimate": val}
        if end_min is not None:
            row["period_end"] = (_PVF_T0 + timedelta(minutes=end_min)).isoformat()
        return row
    row = {"start": s, "value": val}
    if end_min is not None:
        row["end"] = (_PVF_T0 + timedelta(minutes=end_min)).isoformat()
    return row


class _PvfOwner:
    """Weak-referenceable owner stub for log_latch."""


def _pvf_run_read(states: dict, entities: tuple[str, ...], *, now=_PVF_T0, n_steps: int = 8,
                  midnight: datetime | None = _PVF_T0, step_offset: int = 0, watch: bool = True):
    hass = FakeHass(states)
    cfg_dict = {_in_const.CONF_STALENESS_ENABLED: watch, _PVF_KEY: list(entities)}
    cfg = _PvfEntryConfig.from_mapping(cfg_dict)
    owner = _PvfOwner()
    calls = 0

    def _mk_reader():
        nonlocal calls
        calls += 1
        return _pvf_entry_reader(hass, cfg, now=lambda: now)

    series, covered, reason = _pvf.read_forecast(owner, _mk_reader, entities, midnight, n_steps, step_offset)
    return series, covered, reason, calls, owner


# 1. Registry and EntryConfig tuple coercion.
R.check(
    "pv_forecast_entities registers at 1440 min age limit and parses into a clean tuple on EntryConfig",
    _PVF_KEY == "pv_forecast_entities"
    and _in_const.INPUT_MAX_AGE_MINUTES.get(_PVF_KEY) == 1440.0
    and _in_const.INPUT_ON_CHANGE_MAX_AGE_MINUTES.get(_PVF_KEY) == 1440.0
    and _PvfEntryConfig.from_mapping({}).pv_forecast_entities == ()
    and _PvfEntryConfig.from_mapping({_PVF_KEY: None}).pv_forecast_entities == ()
    and _PvfEntryConfig.from_mapping({_PVF_KEY: []}).pv_forecast_entities == ()
    and _PvfEntryConfig.from_mapping({_PVF_KEY: "sensor.one"}).pv_forecast_entities == ()
    and _PvfEntryConfig.from_mapping({_PVF_KEY: ["sensor.a", "", None, "sensor.b"]}).pv_forecast_entities
    == ("sensor.a", "sensor.b"),
    f"age={_in_const.INPUT_MAX_AGE_MINUTES.get(_PVF_KEY)!r}",
)

# 2. Absent grid (midnight is None) and empty entity tuple never call reader_factory.
_pvf_nogrid = _pvf_run_read({"sensor.a": FakeState("0", attributes={"detailedForecast": []})},
                            ("sensor.a",), midnight=None)
_pvf_empty = _pvf_run_read({}, (), midnight=_PVF_T0)
R.check(
    "absent grid (midnight is None) or empty entities never calls the reader factory",
    _pvf_nogrid[:4] == (None, None, None, 0) and _pvf_empty[:4] == (None, None, None, 0),
    f"nogrid={_pvf_nogrid[:4]} empty={_pvf_empty[:4]}",
)

# 3. PV disabled with key set: zero surplus, empty summary, no state read and no log_held emitted.
class _PvfLogCapture(_pvf_log.Handler):
    def __init__(self):
        super().__init__(level=_pvf_log.WARNING)
        self.msgs: list[str] = []

    def emit(self, record):
        self.msgs.append(record.getMessage())


def _pvf_coord(states: dict, **cfg_over) -> _PvfCoord:
    hass = FakeHass(states)
    cfg = {
        _in_const.CONF_WEATHER_ENTITY: "weather.home",
        _in_const.CONF_PV_ENABLED: True,
        _in_const.CONF_PV_PEAK_KW: 6.0,
        _in_const.CONF_PV_EFFICIENCY: 0.8,
        **cfg_over,
    }
    entry = _PvfFakeEntry(data=cfg)
    _wp_dt.freeze(_PVF_T0)
    try:
        return _PvfCoord(hass, entry)
    finally:
        _wp_dt.freeze(None)


_pvf_cap = _PvfLogCapture()
_pvf_latch._LOGGER.addHandler(_pvf_cap)
try:
    _pvf_off_coord = _pvf_coord(
        {"sensor.pvf": FakeState("bad", last_updated=_PVF_T0)},
        **{_in_const.CONF_PV_ENABLED: False, _PVF_KEY: ["sensor.pvf"]},
    )
    _pvf_off_reads: list[str] = []
    _pvf_orig_get = _pvf_off_coord.hass.states.get

    def _pvf_spy_get(eid):
        if eid == "sensor.pvf":
            _pvf_off_reads.append(eid)
        return _pvf_orig_get(eid)

    _pvf_off_coord.hass.states.get = _pvf_spy_get
    _pvf_off_surplus, _pvf_off_sum = _pvf_off_coord._pv_forecast(
        np.full(8, 800.0), 8, midnight=_PVF_T0, step_offset=0
    )
finally:
    _pvf_latch._LOGGER.removeHandler(_pvf_cap)

R.check(
    "PV off with pv_forecast_entities set gives zero surplus, empty summary, no state read, and no log",
    np.allclose(_pvf_off_surplus, 0.0) and _pvf_off_sum == {} and not _pvf_off_reads and _pvf_cap.msgs == [],
    f"reads={_pvf_off_reads} msgs={_pvf_cap.msgs}",
)

# 4. Canonical series across all 7 units (g6: W, kW, MW, mW, Wh, kWh, MWh), 30-min periods -> 15-min steps.
_PVF_UNIT_EXPECT = {
    ("W", 2000.0): 2.0,
    ("kW", 2.0): 2.0,
    ("MW", 0.002): 2.0,
    ("mW", 2_000_000.0): 2.0,
    ("Wh", 1000.0): 2.0,     # 1000 Wh over 0.5 h = 2.0 kW
    ("kWh", 1.0): 2.0,       # 1.0 kWh over 0.5 h = 2.0 kW
    ("MWh", 0.001): 2.0,     # 0.001 MWh over 0.5 h = 2.0 kW
}
_pvf_unit_bad = []
for (_pvf_u, _pvf_val), _pvf_kw in _PVF_UNIT_EXPECT.items():
    _pvf_rows = [_pvf_step(0, val=_pvf_val), _pvf_step(30, val=_pvf_val * 2), _pvf_step(60, val=_pvf_val)]
    _pvf_st = FakeState("0", unit=_pvf_u, attributes={"forecast": _pvf_rows}, last_updated=_PVF_T0)
    _pvf_s, _pvf_c, _pvf_r, _, _ = _pvf_run_read({"sensor.u": _pvf_st}, ("sensor.u",), n_steps=6)
    _pvf_exp = np.array([_pvf_kw, _pvf_kw, _pvf_kw * 2, _pvf_kw * 2, _pvf_kw, _pvf_kw])
    if not (bool(np.all(_pvf_c)) and np.allclose(_pvf_s, _pvf_exp, atol=1e-6) and _pvf_r is None):
        _pvf_unit_bad.append((_pvf_u, _pvf_s, _pvf_c, _pvf_r))
R.check(
    "canonical series converts W, kW, MW, mW, Wh, kWh and MWh accurately onto 15-min steps (g6)",
    not _pvf_unit_bad,
    repr(_pvf_unit_bad),
)

# 5. Accepted spellings: forecast_unit attribute, unit attribute, lone period without end vs with end,
# detailedForecast, detailedHourly, watts (including g5 straddling last sample), and spelling precedence.
_pvf_solcast_30 = [_pvf_step(0, val=1.2, solcast=True), _pvf_step(30, val=2.4, solcast=True),
                   _pvf_step(60, val=0.6, solcast=True)]
_pvf_sc30_s, _pvf_sc30_c, _pvf_sc30_r, _, _ = _pvf_run_read(
    {"sensor.sc": FakeState("2026-06-15", attributes={"detailedForecast": _pvf_solcast_30}, last_updated=_PVF_T0)},
    ("sensor.sc",), n_steps=6,
)
_pvf_solcast_60 = [_pvf_step(0, val=1.6, solcast=True), _pvf_step(60, val=3.2, solcast=True)]
_pvf_sc60_s, _pvf_sc60_c, _pvf_sc60_r, _, _ = _pvf_run_read(
    {"sensor.sch": FakeState("0", attributes={"detailedHourly": _pvf_solcast_60}, last_updated=_PVF_T0)},
    ("sensor.sch",), n_steps=8,
)
# Open-Meteo watts: samples at 00:00 (0 W), 00:30 (600 W), 00:38 (1200 W) -> step 0 [00:00,00:15] avg 150W=0.15kW,
# step 1 [00:15,00:30] avg 450W=0.45kW, step 2 [00:30,00:45] straddles last sample at 00:38 so UNCOVERED (g5)!
_pvf_watts = {
    _PVF_T0.isoformat(): 0.0,
    (_PVF_T0 + timedelta(minutes=30)).isoformat(): 600.0,
    (_PVF_T0 + timedelta(minutes=38)).isoformat(): 1200.0,
}
_pvf_w_s, _pvf_w_c, _pvf_w_r, _, _ = _pvf_run_read(
    {"sensor.om": FakeState("0", attributes={"watts": _pvf_watts}, last_updated=_PVF_T0)},
    ("sensor.om",), n_steps=4,
)
# Overlap-weighted period: 00:00-00:05 at 3.0 kW and 00:05-00:15 at 0.0 kW => weighted mean 1.0 kW; gap 00:15-00:20 => step 1 uncovered.
_pvf_ov_rows = [_pvf_step(0, 5, 3.0), _pvf_step(5, 15, 0.0), _pvf_step(20, 30, 4.0)]
_pvf_ov_s, _pvf_ov_c, _pvf_ov_r, _, _ = _pvf_run_read(
    {"sensor.ov": FakeState("0", attributes={"forecast": _pvf_ov_rows, "forecast_unit": "kW"}, last_updated=_PVF_T0)},
    ("sensor.ov",), n_steps=2,
)
R.check(
    "detailedForecast, detailedHourly, watts (g5 sample straddle uncovered), and overlap-weighted periods map by time",
    list(_pvf_sc30_c) == [True] * 6
    and np.allclose(_pvf_sc30_s, [1.2, 1.2, 2.4, 2.4, 0.6, 0.6])
    and list(_pvf_sc60_c) == [True] * 8
    and np.allclose(_pvf_sc60_s, [1.6] * 4 + [3.2] * 4)
    and list(_pvf_w_c) == [True, True, False, False]
    and np.allclose(_pvf_w_s[:2], [0.15, 0.45], atol=1e-6)
    and _pvf_w_r == "partial_coverage"
    and list(_pvf_ov_c) == [True, False]
    and _pvf_math.isclose(_pvf_ov_s[0], 1.0, abs_tol=1e-6),
    f"sc30={_pvf_sc30_s} w={_pvf_w_s}/{_pvf_w_c} ov={_pvf_ov_s}/{_pvf_ov_c}",
)

# 6. Multi-entity merge: earlier entity wins on covered overlap; later fills remaining steps.
_pvf_e1 = FakeState("0", attributes={"detailedForecast": [_pvf_step(0, val=1.1, solcast=True), _pvf_step(30, val=1.1, solcast=True)]}, last_updated=_PVF_T0)
_pvf_e2 = FakeState("0", attributes={"detailedForecast": [_pvf_step(30, val=5.5, solcast=True), _pvf_step(60, val=2.2, solcast=True)]}, last_updated=_PVF_T0)
_pvf_m_s, _pvf_m_c, _pvf_m_r, _, _ = _pvf_run_read({"sensor.e1": _pvf_e1, "sensor.e2": _pvf_e2}, ("sensor.e1", "sensor.e2"), n_steps=6)
R.check(
    "earlier entity wins on covered step overlap while later entity fills remaining steps",
    list(_pvf_m_c) == [True] * 6 and np.allclose(_pvf_m_s, [1.1, 1.1, 1.1, 1.1, 2.2, 2.2]) and _pvf_m_r is None,
    f"merged={_pvf_m_s} cov={_pvf_m_c} reason={_pvf_m_r}",
)

# 7. Every failure falls back cleanly with reason, including 1440-min boundary (r2b) and log_held lifecycle.
_pvf_ok_at_1440 = _pvf_run_read(
    {"sensor.f": FakeState("0", attributes={"detailedForecast": _pvf_solcast_30}, last_updated=_PVF_T0 - timedelta(minutes=1440))},
    ("sensor.f",), now=_PVF_T0, n_steps=6,
)
_pvf_stale_1441 = _pvf_run_read(
    {"sensor.f": FakeState("0", attributes={"detailedForecast": _pvf_solcast_30}, last_updated=_PVF_T0 - timedelta(minutes=1441))},
    ("sensor.f",), now=_PVF_T0, n_steps=6,
)
_pvf_missing = _pvf_run_read({}, ("sensor.missing",), n_steps=4)
_pvf_unavail = _pvf_run_read({"sensor.u": FakeState("unavailable")}, ("sensor.u",), n_steps=4)
_pvf_state_only = _pvf_run_read({"sensor.s": FakeState("3.5", unit="kW", last_updated=_PVF_T0)}, ("sensor.s",), n_steps=4)
_pvf_no_unit = _pvf_run_read({"sensor.nu": FakeState("0", attributes={"forecast": [_pvf_step(0, 30, 1.0)]}, last_updated=_PVF_T0)}, ("sensor.nu",), n_steps=2)
_pvf_bad_unit = _pvf_run_read({"sensor.bu": FakeState("0", unit="°C", attributes={"forecast": [_pvf_step(0, 30, 1.0)]}, last_updated=_PVF_T0)}, ("sensor.bu",), n_steps=2)
_pvf_lone_period = _pvf_run_read({"sensor.lp": FakeState("0", unit="kW", attributes={"forecast": [_pvf_step(0, val=1.0)]}, last_updated=_PVF_T0)}, ("sensor.lp",), n_steps=2)
_pvf_past = _pvf_run_read({"sensor.p": FakeState("0", unit="kW", attributes={"forecast": [_pvf_step(-60, -30, 1.0), _pvf_step(-30, 0, 2.0)]}, last_updated=_PVF_T0)}, ("sensor.p",), n_steps=2)
# Bad rows dropped (non-finite, non-numeric, negative, bool) while valid rows survive (bugclass P1).
_pvf_dirty_rows = [
    _pvf_step(0, 15, float("nan")),
    _pvf_step(0, 15, "bad"),
    _pvf_step(0, 15, True),
    _pvf_step(0, 15, -1.5),
    _pvf_step(15, 30, 2.5),
]
_pvf_dirty = _pvf_run_read({"sensor.d": FakeState("0", unit="kW", attributes={"forecast": _pvf_dirty_rows}, last_updated=_PVF_T0)}, ("sensor.d",), n_steps=2)
R.check(
    "every failure mode falls back cleanly: 1440-min boundary (r2b), missing, unavailable, state-only, no/unknown unit, lone period, past-only, and dirty row drop",
    _pvf_ok_at_1440[2] is None and list(_pvf_ok_at_1440[1]) == [True] * 6
    and _pvf_stale_1441[2] == "stale" and not any(_pvf_stale_1441[1])
    and _pvf_missing[2] == "missing_entity" and _pvf_unavail[2] == "unavailable"
    and _pvf_state_only[2] == "no_forecast_attribute"
    and _pvf_no_unit[2] == "no_unit" and _pvf_bad_unit[2] == "unknown_unit"
    and _pvf_lone_period[2] == "invalid_series"
    and _pvf_past[2] == "past_only"
    and list(_pvf_dirty[1]) == [False, True] and _pvf_math.isclose(_pvf_dirty[0][1], 2.5)
    and _pvf_dirty[2] == "partial_coverage",
    f"1440={_pvf_ok_at_1440[2]} 1441={_pvf_stale_1441[2]} miss={_pvf_missing[2]} unav={_pvf_unavail[2]} so={_pvf_state_only[2]} nu={_pvf_no_unit[2]} bu={_pvf_bad_unit[2]} lp={_pvf_lone_period[2]} past={_pvf_past[2]} dirty={_pvf_dirty[1:3]}",
)

# 8. Held logging: one log line per outage, silent on repeat, clears on recovery so next outage logs again.
_pvf_cap2 = _PvfLogCapture()
_pvf_latch._LOGGER.addHandler(_pvf_cap2)
try:
    _pvf_owner = _PvfOwner()
    _pvf_bad_hass = FakeHass({})
    _pvf_ok_hass = FakeHass({"sensor.h": FakeState("0", attributes={"detailedForecast": _pvf_solcast_30}, last_updated=_PVF_T0)})
    _pvf_cfg = _PvfEntryConfig.from_mapping({_PVF_KEY: ["sensor.h"]})
    _pvf.read_forecast(_pvf_owner, lambda: _pvf_entry_reader(_pvf_bad_hass, _pvf_cfg, now=lambda: _PVF_T0), ("sensor.h",), _PVF_T0, 6, 0)
    _pvf.read_forecast(_pvf_owner, lambda: _pvf_entry_reader(_pvf_bad_hass, _pvf_cfg, now=lambda: _PVF_T0), ("sensor.h",), _PVF_T0, 6, 0)
    _pvf_n1 = len(_pvf_cap2.msgs)
    _pvf.read_forecast(_pvf_owner, lambda: _pvf_entry_reader(_pvf_ok_hass, _pvf_cfg, now=lambda: _PVF_T0), ("sensor.h",), _PVF_T0, 6, 0)
    _pvf_n2 = len(_pvf_cap2.msgs)
    _pvf.read_forecast(_pvf_owner, lambda: _pvf_entry_reader(_pvf_bad_hass, _pvf_cfg, now=lambda: _PVF_T0), ("sensor.h",), _PVF_T0, 6, 0)
    _pvf_n3 = len(_pvf_cap2.msgs)
finally:
    _pvf_latch._LOGGER.removeHandler(_pvf_cap2)
R.check(
    "held logging emits once on outage, stays silent while persisting, and re-arms after recovery",
    (_pvf_n1, _pvf_n2, _pvf_n3) == (1, 1, 2),
    f"counts={(_pvf_n1, _pvf_n2, _pvf_n3)}",
)

# 9. peak_kw == 0 with key set: covered steps stay uncapped, uncovered steps are 0.0.
_pvf_z_rows = [_pvf_step(0, 30, 4.2)]
_pvf_z_coord = _pvf_coord(
    {"sensor.z": FakeState("0", unit="kW", attributes={"forecast": _pvf_z_rows}, last_updated=_PVF_T0)},
    **{_in_const.CONF_PV_PEAK_KW: 0.0, _PVF_KEY: ["sensor.z"]},
)
_wp_dt.freeze(_PVF_T0)
try:
    _pvf_z_surplus, _pvf_z_sum = _pvf_z_coord._pv_forecast(np.full(4, 900.0), 4, midnight=_PVF_T0, step_offset=0)
finally:
    _wp_dt.freeze(None)
R.check(
    "with pv_peak_kw == 0 and forecast entities set, covered steps stay uncapped and uncovered steps are zero",
    np.allclose(_pvf_z_surplus, [3.8, 3.8, 0.0, 0.0], atol=1e-6)
    and _pvf_z_sum.get("forecast_source") == "mixed"
    and _pvf_z_sum.get("forecast_sensor_steps") == 2
    and _pvf_z_sum.get("forecast_reason") == "partial_coverage",
    f"surplus={_pvf_z_surplus} sum={_pvf_z_sum}",
)

# 10. Direct edge-case coverage for map_to_grid and read_entity_state without InputHealth pollution.
from heatpump_optimizer.inputs import read_entity_state as _pvf_read_es  # noqa: E402
_pvf_starts_4 = [_PVF_T0 + timedelta(minutes=15 * i) for i in range(4)]
_pvf_e0, _pvf_c0, _pvf_r0 = _pvf.map_to_grid(None, None, None, ())
_pvf_e1, _pvf_c1, _pvf_r1 = _pvf.map_to_grid([(_PVF_T0, _PVF_T0 + timedelta(minutes=15), 2.0)], None, "period", _pvf_starts_4)
_pvf_e2, _pvf_c2, _pvf_r2 = _pvf.map_to_grid([], "kW", "period", _pvf_starts_4)
_pvf_e3, _pvf_c3, _pvf_r3 = _pvf.map_to_grid([(_PVF_T0, None, 2.0)], "kW", "period", _pvf_starts_4)
_pvf_e4, _pvf_c4, _pvf_r4 = _pvf.map_to_grid([(_PVF_T0 + timedelta(minutes=15), _PVF_T0, 2.0)], "kW", "period", _pvf_starts_4)
_pvf_gap_rows = [
    (_PVF_T0, _PVF_T0 + timedelta(minutes=5), 2.0),
    (_PVF_T0 + timedelta(minutes=1), _PVF_T0 + timedelta(minutes=4), 3.0),
    (_PVF_T0 + timedelta(minutes=10), _PVF_T0 + timedelta(minutes=15), 4.0),
]
_pvf_g_v, _pvf_g_c, _pvf_g_r = _pvf.map_to_grid(_pvf_gap_rows, "kW", "period", _pvf_starts_4[:1])
_pvf_s_past_v, _pvf_s_past_c, _pvf_s_past_r = _pvf.map_to_grid(
    [(_PVF_T0 - timedelta(minutes=30), None, 1000.0)], "W", "sample", _pvf_starts_4[:1]
)
_pvf_s_one_v, _pvf_s_one_c, _pvf_s_one_r = _pvf.map_to_grid(
    [(_PVF_T0 + timedelta(minutes=5), None, 1000.0)], "W", "sample", _pvf_starts_4[:1]
)
_pvf_es_hass = FakeHass({
    "sensor.ok": FakeState("1", last_updated=_PVF_T0),
    "sensor.old": FakeState("1", last_updated=_PVF_T0 - timedelta(minutes=1500)),
})
_pvf_es_cfg = _PvfEntryConfig.from_mapping({_in_const.CONF_STALENESS_ENABLED: True, _PVF_KEY: ["sensor.ok", "sensor.old"]})
_pvf_es_rdr = _pvf_entry_reader(_pvf_es_hass, _pvf_es_cfg, now=lambda: _PVF_T0)
_pvf_es_ok = _pvf_read_es(_pvf_es_rdr, _PVF_KEY, "sensor.ok")
_pvf_es_old = _pvf_read_es(_pvf_es_rdr, _PVF_KEY, "sensor.old")
_pvf_es_miss = _pvf_read_es(_pvf_es_rdr, _PVF_KEY, "sensor.missing")
_pvf_es_empty = _pvf_read_es(_pvf_es_rdr, _PVF_KEY, "")
R.check(
    "map_to_grid edge shapes and read_entity_state degrade cleanly without polluting InputHealth",
    _pvf_e0.size == 0 and _pvf_r0 is None
    and _pvf_r1 == "no_unit"
    and _pvf_r2 == "invalid_series" and _pvf_r3 == "invalid_series" and _pvf_r4 == "invalid_series"
    and not bool(_pvf_g_c[0]) and _pvf_g_r == "partial_coverage"
    and _pvf_s_past_r == "past_only" and _pvf_s_one_r == "partial_coverage"
    and _pvf_es_ok[0] is not None and _pvf_es_ok[1] is None
    and _pvf_es_old[1] == "stale"
    and _pvf_es_miss == (None, "missing_entity")
    and _pvf_es_empty == (None, "not_configured")
    and _pvf_es_rdr.health.readings == {},
    f"r={(_pvf_r0, _pvf_r1, _pvf_r2, _pvf_r3, _pvf_r4, _pvf_g_r, _pvf_s_past_r, _pvf_s_one_r)} "
    f"es={(_pvf_es_ok[1], _pvf_es_old[1], _pvf_es_miss, _pvf_es_empty, _pvf_es_rdr.health.readings)}",
)

# 11. Exact mutant-killing boundaries for pv.merge_forecast, _pv_measured_production, and pv_forecast boundaries.
from heatpump_optimizer import coordinator as _pvf_coord_mod, pv as _pvf_pv  # noqa: E402
_pvf_old_er = _pvf_coord_mod.entry_reader
_pvf_coord_nometer = _pvf_coord({})
_pvf_coord_mod.entry_reader = lambda *a, **k: (_ for _ in ()).throw(AssertionError("entry_reader called without entity"))
try:
    _pvf_nometer_res = _pvf_coord_nometer._pv_measured_production(_pvf_coord_nometer._pv_config())
finally:
    _pvf_coord_mod.entry_reader = _pvf_old_er

_pvf_pv_cfg_5 = _pvf_pv.PVConfig(enabled=True, peak_kw=5.0, system_efficiency=0.8, export_price=0.2, forecast_entities=("sensor.fc",))
_pvf_pv_cfg_0 = _pvf_pv.PVConfig(enabled=True, peak_kw=0.0, system_efficiency=0.8, export_price=0.2, forecast_entities=("sensor.fc",))
_pvf_s_cap, _pvf_sum_cap = _pvf_pv.merge_forecast(
    [1.0, 2.0], _pvf_pv_cfg_5, [0.5, 0.5], 0.25,
    measured_kw=8.0, user_kw=[7.0, 6.0], covered=[True, True],
)
_pvf_s_uncap, _pvf_sum_uncap = _pvf_pv.merge_forecast(
    [2.0, 2.0], _pvf_pv_cfg_0, [0.5, 0.5], 0.25,
    measured_kw=8.0, user_kw=[1.0, 1.0], covered=[False, False],
)
_, _pvf_sum_0 = _pvf_pv.merge_forecast([], _pvf_pv_cfg_0, [], 0.25)
_, _pvf_sum_1 = _pvf_pv.merge_forecast([1.0], _pvf_pv_cfg_0, [0.0], 0.25, user_kw=[2.0], covered=[True])
_, _pvf_sum_mix1 = _pvf_pv.merge_forecast([1.0, 1.0], _pvf_pv_cfg_0, [0.0, 0.0], 0.25, user_kw=[2.0, 2.0], covered=[True, False])

_pvf_dup_v, _pvf_dup_c, _pvf_dup_r = _pvf.map_to_grid(
    [(_PVF_T0, None, 2.0), (_PVF_T0, None, 4.0), (_PVF_T0 + timedelta(minutes=15), None, 6.0)],
    "kW", "period", _pvf_starts_4[:2],
)
_pvf_uneven_v, _pvf_uneven_c, _pvf_uneven_r = _pvf.map_to_grid(
    [(_PVF_T0, None, 2.0), (_PVF_T0 + timedelta(minutes=30), None, 4.0), (_PVF_T0 + timedelta(minutes=45), None, 6.0), (_PVF_T0 + timedelta(minutes=60), None, 8.0)],
    "kW", "period", _pvf_starts_4[:2],
)
import asyncio as _pvf_asyncio  # noqa: E402
_pvf_se_hass_ok = FakeHass({"sensor.pv_ok": FakeState("0", attributes={"unit": "kW", "forecast": [_pvf_step(0, 60, 2.0)]})})
_pvf_se_8_errs = _pvf_asyncio.run(_pvf.save_errors(_pvf_se_hass_ok, ("sensor.pv_ok",) + tuple(f"sensor.pv_m{i}" for i in range(7))))
_pvf_se_9_errs = _pvf_asyncio.run(_pvf.save_errors(_pvf_se_hass_ok, tuple(f"sensor.pv_m{i}" for i in range(9))))
_pvf_zero_v, _pvf_zero_c, _pvf_zero_r = _pvf.map_to_grid([(_PVF_T0, _PVF_T0, 2.0)], "kWh", "period", _pvf_starts_4[:1])
_pvf_eps_mean = _pvf._covered_step_mean([(0.0, 0.5, 2.0), (0.5 + 1e-6, 1.0 - 1e-6, 2.0)], 0.0, 1.0, 1.0)
_pvf_gap_mean = _pvf._covered_step_mean([(0.0, 300.0, 2.0), (301.0, 900.0, 2.0)], 0.0, 900.0, 900.0)
_pvf_ov_mean = _pvf._covered_step_mean([(0.0, 600.0, 2.0), (300.0, 900.0, 4.0)], 0.0, 900.0, 900.0)
_, _, _pvf_s_eq_r = _pvf.map_to_grid(
    [(_PVF_T0 - timedelta(minutes=15), None, 1000.0), (_PVF_T0, None, 1000.0)],
    "W", "sample", _pvf_starts_4[:1],
)
_pvf_s_exact_v, _pvf_s_exact_c, _pvf_s_exact_r = _pvf.map_to_grid(
    [(_PVF_T0, None, 1000.0), (_PVF_T0 + timedelta(minutes=15), None, 3000.0)],
    "W", "sample", _pvf_starts_4[:1],
)
_, _, _pvf_s_empty_r = _pvf.map_to_grid([], "W", "sample", _pvf_starts_4[:1])
_pvf_r_n0 = _pvf_run_read({"sensor.x": FakeState("0")}, ("sensor.x",), n_steps=0)
_pvf_r_n1 = _pvf_run_read(
    {"sensor.x": FakeState("0", unit="kW", attributes={"forecast": [_pvf_step(0, 15, 2.5)]}, last_updated=_PVF_T0)},
    ("sensor.x",), n_steps=1,
)
R.check(
    "pv.merge_forecast clamping, coordinator fast path, and pv_forecast boundary cases kill boundary mutants",
    _pvf_nometer_res is None
    and np.allclose(_pvf_s_cap, [4.5, 4.5], atol=1e-6) and _pvf_sum_cap["forecast_source"] == "sensor"
    and np.allclose(_pvf_s_uncap, [7.5, 1.5], atol=1e-6) and _pvf_sum_uncap["forecast_source"] == "model"
    and _pvf_sum_0["forecast_source"] == "model"
    and _pvf_sum_1["forecast_source"] == "sensor"
    and _pvf_sum_mix1["forecast_source"] == "mixed"
    and list(_pvf_dup_c) == [True, True] and np.allclose(_pvf_dup_v, [3.0, 6.0]) and _pvf_dup_r is None
    and list(_pvf_uneven_c) == [True, True] and np.allclose(_pvf_uneven_v, [2.0, 2.0]) and _pvf_uneven_r is None
    and _pvf_se_8_errs == {}
    and _pvf_se_9_errs == {_pvf.CONF_PV_FORECAST_ENTITIES: "too_many_pv_forecast_entities"}
    and _pvf_zero_r == "invalid_series"
    and _pvf_eps_mean is not None and abs(_pvf_eps_mean - 2.0) < 1e-6
    and _pvf_gap_mean is None
    and _pvf_ov_mean is not None and abs(_pvf_ov_mean - 3.0) < 1e-6
    and _pvf_s_eq_r == "past_only"
    and list(_pvf_s_exact_c) == [True] and np.allclose(_pvf_s_exact_v, [2.0]) and _pvf_s_exact_r is None
    and _pvf_s_empty_r == "invalid_series"
    and _pvf_r_n0[:4] == (None, None, None, 0)
    and _pvf_r_n1[2] is None and np.allclose(_pvf_r_n1[0], [2.5]),
    f"cap={_pvf_s_cap} src={(_pvf_sum_0['forecast_source'], _pvf_sum_1['forecast_source'], _pvf_sum_mix1['forecast_source'])} "
    f"dup={(_pvf_dup_c, _pvf_dup_v, _pvf_dup_r)} eps={_pvf_eps_mean} ov={_pvf_ov_mean} exact={(_pvf_s_exact_c, _pvf_s_exact_v)}",
)

# ---------------------------------------------------------------------------
# R11-OUTSIDE-WOOD-MASONRY-HEATER-P2 (#4244, joonas141; design ce705debc4 D3b): the learned
# surface coefficient and decay time. With the option empty, the coefficient is regressed from the
# house learner's accepted residual and tau from the surface's flag-off cooling slope.
R.section("room source part 2: learned surface coefficient and decay time")
import asyncio  # noqa: E402
from dataclasses import replace  # noqa: E402
from datetime import UTC, datetime, timedelta  # noqa: E402
from unittest import mock  # noqa: E402

import numpy as np  # noqa: E402
from plants import _t2_coord  # noqa: E402
from harness import FakeHass as _lc_Hass, FakeState as _lc_State  # noqa: E402
from homeassistant.util import dt as _lc_dt  # noqa: E402
from heatpump_optimizer import coordinator as _lc_cm, room_source as _lc_rs  # noqa: E402
from heatpump_optimizer.inputs import InputReader as _lc_Reader  # noqa: E402
from heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel as _lc_TM, ThermalParameters as _lc_TP, ThermalState as _lc_TS,
)
from plants import room_fired_mass_trace as _lc_trace  # noqa: E402

_LC_T0 = datetime(2026, 1, 1, tzinfo=UTC)
_LC_TRUE_K = 0.08


def _lc_truth(trace):
    """The true house: a fired mass warming room air directly, house scale 1.0."""
    m = _lc_TM(_lc_TP(room_thermal_mass=6.0, heat_loss_coefficient=0.20, slab_thermal_mass=8.0, slab_heat_transfer=1.5,
                      internal_gains=0.3, min_electrical_power=0.6, max_electrical_power=4.0))
    out = [_lc_TS(room_temperature=21.0, slab_temperature=23.5, outdoor_temperature=-5.0)]
    for row in trace:
        out.append(m.simulate_step(out[-1], 0.7, -5.0, dt_hours=0.25,
                                   room_heat_kw=(0.5 * row["mean_kw"], 0.5 * row["mean_kw"])))
    return out


_LC_BASE = {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.masonry_surface",
            "room_source_a_firing_kwh": 40.0, "room_source_a_burn_hours": 1.5}
_LC_FLAG = {"room_source_a_flag_entity": "binary_sensor.masonry_fire"}


def _lc_run(days, extra, *, seed=None, scale0=None, fired=True):
    """``days`` of 15-minute dark intervals through observe_cycle and the coordinator's house learner."""
    trace = _lc_trace(days=days, firing_kwh=40.0 if fired else 0.0, tau_h=10.0, fire_hour=7.0, burn_h=1.5,
                      surface_coeff=_LC_TRUE_K)
    states = _lc_truth(trace)
    c = _t2_coord(indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor", house_thermal_mass=6.0,
                  house_heat_loss_coefficient=0.20, slab_thermal_mass=8.0, slab_heat_transfer=1.5,
                  internal_gains=0.3, optimization_interval=15, **_LC_BASE, **extra)
    if scale0 is not None:
        learners_of(c)._apply_house_scale(scale0)
    slots = _lc_rs.states_for(c)
    if seed is not None:
        slots["a"] = _lc_rs.SlotState(**seed)
    c._current_state = replace(states[0], outdoor_temperature=-5.0)
    for i, row in enumerate(trace):
        now = _LC_T0 + timedelta(minutes=15 * (i + 1))
        _lc_dt.freeze(now)
        try:
            hass = _lc_Hass({
                "sensor.indoor": _lc_State(f"{states[i + 1].room_temperature:.6f}", last_updated=now),
                "sensor.outdoor": _lc_State("-5.0", last_updated=now),
                "sensor.masonry_surface": _lc_State(
                    f"{states[i].room_temperature + row['release_kw'] / _LC_TRUE_K:.4f}", last_updated=now),
                "binary_sensor.masonry_fire": _lc_State("on" if row["flag"] else "off", last_updated=now),
            })
            reader = _lc_Reader(hass, c._ctx._config, now=lambda _n=now: _n)
            _lc_rs.observe_cycle(slots, reader, now, states[i].room_temperature, c._ctx._config, dt_h=0.25)
            interval = LEARNERS_CODE.FabricInterval(states[i], now - timedelta(minutes=15), now, 0.25, 0.7)
            c._current_state = replace(states[i + 1], outdoor_temperature=-5.0)
            asyncio.run(learners_of(c)._async_learn_house(interval))
        finally:
            _lc_dt.freeze(None)
    return learners_of(c).house_heat_loss_scale, slots.get("a", _lc_rs.SlotState()), c


# Convergence (D3b's acceptance): from the coefficient at x0.5 and x2, crossed with a misset house
# scale, both land on the truth. A surface-only slot: with a flag the core lead fixes the release
# after a firing whatever the coefficient, so the residual carries no coefficient signal there.
_lc_conv = {(k0, s0): _lc_run(7, {}, seed={"coeff_kw_per_k": k0}, scale0=s0)[:2]
            for k0, s0 in ((0.04, None), (0.16, None), (0.04, 1.25), (0.16, 0.8))}
R.check("learned coefficient and house scale both converge from a misset start (x0.5, x2; scale 0.8, 1.25)",
        all(abs(st.coeff_kw_per_k - _LC_TRUE_K) <= 0.002 and abs(sc - 1.0) <= 0.01 for sc, st in _lc_conv.values()),
        f"{ {k: (round(sc, 4), round(st.coeff_kw_per_k, 4)) for k, (sc, st) in _lc_conv.items()} }")
# Null control of the regression: the same misset coefficient entered (not learned) stays put and the
# scale absorbs the release error instead, which is the defect the learned coefficient removes.
_lc_entered_scale, _lc_entered_st, _ = _lc_run(7, {"room_source_a_surface_coeff": 0.04})
R.check("an entered misset coefficient is never folded; the scale then carries its error",
        _lc_entered_st.coeff_kw_per_k is None and _lc_entered_st.coeff_samples == 0
        and abs(_lc_entered_scale - 1.0) > 0.02, f"scale={_lc_entered_scale:.4f}")
# Tau from the flag-off cooling slope, from x0.5 and x2 and from both clamps.
_lc_tau = {t0: _lc_run(7, dict(_LC_FLAG), seed={"tau_h": t0})[1] for t0 in (5.0, 20.0, 0.25, 48.0)}
R.check("learned decay time converges to the fixture's 10 h from x0.5, x2 and both clamps; flag slots learn no coefficient",
        all(abs(st.tau_h - 10.0) <= 0.05 and st.tau_samples > 0 and st.coeff_kw_per_k is None for st in _lc_tau.values()),
        f"{ {k: round(st.tau_h, 3) for k, st in _lc_tau.items()} }")
# Zero evidence: an unfired week folds nothing (no excess), and the spec is the preset's.
_lc_null_scale, _lc_null_st, _lc_null_c = _lc_run(7, {}, fired=False)
_lc_null_spec = _lc_rs.specs(_lc_null_c._ctx._config)[0]
R.check("zero evidence: an unfired install folds no coefficient and plans on the preset",
        _lc_null_st.coeff_kw_per_k is None and _lc_null_st.coeff_samples == 0
        and _lc_rs.learned_spec(_lc_null_spec, _lc_null_st) == _lc_null_spec and abs(_lc_null_scale - 1.0) < 1e-3,
        f"st={_lc_null_st}")

# Store: the learned fields round-trip; an out-of-range value is dropped with its count; a slot that
# never learned writes the part-1 record byte for byte.
_lc_cfg = {**_LC_BASE, **_LC_FLAG}
_lc_learned = _lc_rs.SlotState(stored_kwh=12.0, coeff_kw_per_k=0.11, coeff_samples=7, tau_h=8.5, tau_samples=3,
                               last_at=_LC_T0)
_lc_dump = _lc_rs.dump({"a": _lc_learned}, _lc_cfg, _LC_T0)
_lc_back: dict = {}
_lc_rs.restore(_lc_back, _lc_cfg, _lc_dump, _LC_T0)
_lc_bad: dict = {}
_lc_rs.restore(_lc_bad, _lc_cfg, {"a": {**_lc_dump["a"], "surface_coeff": 9.0, "decay_hours": 0.0}}, _LC_T0)
_lc_plain = _lc_rs.dump({"a": replace(_lc_learned, coeff_kw_per_k=None, tau_h=None)}, _lc_cfg, _LC_T0)
R.check("store: learned coefficient and tau round-trip, out-of-range values drop, an unlearned slot writes the part-1 keys",
        (_lc_back["a"].coeff_kw_per_k, _lc_back["a"].coeff_samples, _lc_back["a"].tau_h, _lc_back["a"].tau_samples)
        == (0.11, 7, 8.5, 3)
        and (_lc_bad["a"].coeff_kw_per_k, _lc_bad["a"].coeff_samples, _lc_bad["a"].tau_h, _lc_bad["a"].tau_samples)
        == (None, 0, None, 0)
        and set(_lc_plain["a"]) == {"stored_kwh", "core_lead_kwh", "firing_since", "ignition_surface_c", "at"},
        f"dump={_lc_dump} plain={_lc_plain}")
# Restart decays the stored heat on the learned tau, not the preset's.
_lc_aged: dict = {}
_lc_rs.restore(_lc_aged, _lc_cfg, _lc_dump, _LC_T0 + timedelta(hours=8.5))
R.check("restart decays stored heat by exp(-age / learned tau)",
        abs(_lc_aged["a"].stored_kwh - 12.0 * np.exp(-1.0)) < 1e-6, f"{_lc_aged['a'].stored_kwh}")

# The plan's forecast decays on the learned tau: its horizon ends at 3 tau (2 h learned -> 6 h), not the preset's 24 h.
_lc_fc = {t: _lc_rs.forecast({"a": replace(_lc_learned, tau_h=t, release_kw=12.0 / 10.0)}, _lc_cfg, _lc_TP(), 96, 0.25,
                             cooling=False) for t in (2.0, None)}
R.check("forecast: a learned 2 h tau ends the stored release at 6 h; with no learned tau the preset's 10 h runs on",
        int(np.count_nonzero(_lc_fc[2.0][:, 0])) == 24 and int(np.count_nonzero(_lc_fc[None][:, 0])) > 24,
        f"{[int(np.count_nonzero(v[:, 0])) for v in _lc_fc.values()]}")
# An unreadable slot keeps what it learned across a save: its record writes no charge and the learned fields.
_lc_unk = _lc_rs.dump({"a": replace(_lc_learned, unknown=True, core_lead_kwh=3.0)}, _lc_cfg, _LC_T0)
R.check("store: an unknown slot that has learned writes zero charge and keeps its learned fields; one that has not writes nothing",
        _lc_unk["a"]["stored_kwh"] == 0.0 and _lc_unk["a"]["core_lead_kwh"] == 0.0
        and _lc_unk["a"]["surface_coeff"] == 0.11 and _lc_unk["a"]["decay_hours"] == 8.5
        and _lc_rs.dump({"a": replace(_lc_learned, unknown=True, coeff_kw_per_k=None, tau_h=None)}, _lc_cfg, _LC_T0) == {},
        f"{_lc_unk}")

# One owner for the heat: two releasing slots, or a source in the lower zone of a two-zone house
# (whose heat the upper residual does not read), fold nothing.
_lc_two = {**_LC_BASE, "room_source_b_kind": "stove", "room_source_b_surface_entity": "sensor.stove"}
_lc_rel = _lc_rs.SlotState(mean_kw=2.0, mean_excess_k=25.0, release_kw=2.0, last_at=_LC_T0)
_lc_p1 = _lc_TP()
_lc_p2 = _lc_TP(two_zone_enabled=True, upper_floor_area_ratio=0.5)
_lc_one = {"a": _lc_rel}
R.check("coefficient folds only with one releasing slot whose zone the residual reads",
        _lc_rs.fold_coefficient(_lc_one, _LC_BASE, _lc_p1, 0.05, 6.0, 0.25) == "a"
        and _lc_rs.fold_coefficient({"a": _lc_rel, "b": _lc_rel}, _lc_two, _lc_p1, 0.05, 6.0, 0.25) is None
        and _lc_rs.fold_coefficient({"a": _lc_rel}, {**_LC_BASE, "room_source_a_zone": "lower"}, _lc_p2, 0.05, 6.0, 0.25)
        is None
        and _lc_rs.fold_coefficient({"a": replace(_lc_rel, mean_excess_k=4.0)}, _LC_BASE, _lc_p1, 0.05, 6.0, 0.25)
        is None, f"{_lc_one}")

# The folds' clamps (D3b): a regression slope outside COEFF_RANGE_KW_PER_K (a noisy residual can give a
# negative one) moves the coefficient to the range's bound, never past it. Window: 100 samples, excess
# mean 10 K, variance 25 K^2 (over the spread gate), slope -2 or +60 kW/K, start 0.08.
def _lc_clamp_fold(slope):
    st = _lc_rs.SlotState(release_kw=2.0, mean_kw=2.0, last_at=_LC_T0, excess_k=10.0, mean_excess_k=10.0,
                          coeff_kw_per_k=0.08, coeff_samples=100,
                          coeff_moments=(100.0, 10.0, 5.0, 125.0, 50.0 + slope * 25.0))
    slots = {"a": st}
    folded = _lc_rs.fold_coefficient(slots, _LC_BASE, _lc_p1, -0.2 if slope < 0 else 0.2, 3.0, 0.25)
    return folded, slots["a"].coeff_kw_per_k


_lc_clamped = {slope: _lc_clamp_fold(slope) for slope in (-2.0, 60.0)}
R.check("a negative-slope window folds the coefficient to 0.005 kW/K, a steep one to 2.0, never past either bound",
        _lc_clamped == {-2.0: ("a", 0.005), 60.0: ("a", 2.0)}, f"{_lc_clamped}")
# The decay-time target is clamped to TAU_RANGE_H before the step. A surface cooling 0.25 % in 15 min
# (target ~100 h) steps from 10 h toward 48 h (11.9) and holds 48 h. One cooling 20 K -> 5 K
# (target 0.18 h) steps from 10 h toward 0.25 h (9.5125) and holds 0.25 h.
_lc_tau_spec = _lc_rs.specs({**_LC_BASE, **_LC_FLAG})[0]


def _lc_tau_step(tau0, x0, x1):
    prev = _lc_rs.SlotState(last_at=_LC_T0, excess_k=x0, tau_h=tau0)
    nxt = replace(prev, excess_k=x1, last_at=_LC_T0 + timedelta(minutes=15))
    return round(_lc_rs._fold_tau(_lc_tau_spec, prev, nxt, 0.25).tau_h, 9)


_lc_tau_clamped = {(t0, x1): _lc_tau_step(t0, 20.0, x1) for t0 in (10.0, 48.0, 0.25) for x1 in (19.95, 5.0)}
R.check("decay-time target clamped to 48 h on slow cooling and to 0.25 h on fast cooling; tau never leaves the range",
        _lc_tau_clamped == {(10.0, 19.95): 11.9, (10.0, 5.0): 9.5125, (48.0, 19.95): 48.0, (48.0, 5.0): 45.6125,
                            (0.25, 19.95): 2.6375, (0.25, 5.0): 0.25},
        f"{_lc_tau_clamped}")

# R12-RS-PIN-1 (#4700, D7-k3-1): behavioural pins on room_source guards in learned_spec,
# _fold_tau, fold_coefficient, dump, and _restore_learned.
_r12_spec_c = _lc_rs.specs(_LC_BASE)[0]
_r12_spec_fixed = replace(_r12_spec_c, coeff_learned=False)
_r12_st_c = _lc_rs.SlotState(coeff_kw_per_k=0.5, last_at=_LC_T0, excess_k=20.0, tau_h=10.0)
_r12_nxt_c = replace(_r12_st_c, excess_k=10.0, last_at=_LC_T0 + timedelta(minutes=15))
_r12_st_rel = _lc_rs.SlotState(release_kw=2.0, mean_kw=2.0, last_at=_LC_T0, excess_k=10.0, mean_excess_k=10.0,
                               coeff_kw_per_k=0.08, coeff_samples=47, coeff_moments=(47.0, 10.0, 5.0, 125.0, 55.0))
_r12_sl_47 = {"a": _r12_st_rel}
_r12_f47 = _lc_rs.fold_coefficient(_r12_sl_47, _LC_BASE, _lc_p1, 0.2, 3.0, 0.25)
_r12_sl_spread = {"a": replace(_r12_st_rel, coeff_moments=(47.0, 10.0, 5.0, 108.0, 55.0))}
_r12_fspread = _lc_rs.fold_coefficient(_r12_sl_spread, _LC_BASE, _lc_p1, 0.2, 3.0, 0.25)
_r12_sl_zone = {"a": _r12_st_rel}
_r12_p_low_w = _lc_TP(two_zone_enabled=True, upper_floor_area_ratio=0.1)
_r12_fzone = _lc_rs.fold_coefficient(_r12_sl_zone, _LC_BASE, _r12_p_low_w, 0.2, 3.0, 0.25)
_r12_sl_nonl = {"a": _r12_st_rel}
_r12_fnonl = _lc_rs.fold_coefficient(_r12_sl_nonl, {**_LC_BASE, "room_source_a_surface_coeff": 0.08}, _lc_p1, 0.2, 3.0, 0.25)
_r12_rst_badc = _lc_rs._restore_learned({"surface_coeff": 99.0, "coeff_samples": 5, "decay_hours": 8.0, "tau_samples": 2})
_r12_rst_badt = _lc_rs._restore_learned({"surface_coeff": 0.1, "coeff_samples": 5, "decay_hours": 999.0, "tau_samples": 2})
_r12_cfg_inst = {"room_source_a_kind": "radiator", "room_source_a_power_entity": "sensor.rad"}
R.check(
    "R12-RS-PIN-1 (#4700): room_source learned_spec, _fold_tau, fold_coefficient, dump, and _restore_learned guard pins",
    _lc_rs.learned_spec(_r12_spec_c, None) == _r12_spec_c
    and _lc_rs.learned_spec(_r12_spec_fixed, _r12_st_c).surface_coeff == _r12_spec_fixed.surface_coeff
    and _lc_rs._fold_tau(_r12_spec_c, _r12_st_c, _r12_nxt_c, 0.25) is _r12_nxt_c
    and _lc_rs._fold_tau(_lc_tau_spec, replace(_r12_st_c, firing_since=_LC_T0), _r12_nxt_c, 0.25) is _r12_nxt_c
    and _lc_rs._fold_tau(_lc_tau_spec, _r12_st_c, replace(_r12_nxt_c, excess_k=2.0), 0.25).tau_h == 10.0
    and _lc_rs.fold_coefficient({"a": _r12_st_rel}, _LC_BASE, _lc_p1, 0.1, 3.0, 0.0) is None
    and _lc_rs.fold_coefficient({"a": _r12_st_rel}, _LC_BASE, _lc_p1, 0.1, 0.0, 0.25) is None
    and _lc_rs.fold_coefficient({"a": _r12_st_rel}, _LC_BASE, _lc_p1, float("nan"), 3.0, 0.25) is None
    and _lc_rs.fold_coefficient({"a": replace(_r12_st_rel, release_kw=0.0, mean_kw=0.0)}, _LC_BASE, _lc_p1, 0.1, 3.0, 0.25) is None
    and _r12_f47 == "a" and _r12_sl_47["a"].coeff_kw_per_k != 0.08
    and _r12_fspread == "a" and _r12_sl_spread["a"].coeff_kw_per_k == 0.08
    and _r12_fzone is None and _r12_fnonl is None
    and _lc_rs.dump({"a": _r12_st_c}, _r12_cfg_inst, _LC_T0) == {}
    and _lc_rs.dump({}, _LC_BASE, _LC_T0) == {}
    and _r12_rst_badc == {"tau_h": 8.0, "tau_samples": 2}
    and _r12_rst_badt == {"coeff_kw_per_k": 0.1, "coeff_samples": 5},
    f"f47={_r12_sl_47['a'].coeff_kw_per_k} fsp={_r12_sl_spread['a'].coeff_kw_per_k} badc={_r12_rst_badc} badt={_r12_rst_badt}",
)


def _r12_survivors_room():
    """#4700: the learned room-source folds at their gates, one named check per rule.

    The next sample of a ``_steady`` window is that window's own mean, so the fold keeps the slope.
    A slope of 0.28 kW/K then moves a coefficient of 0.08 by 5 % of the difference, to 0.09.
    """
    def got(fn, *args):
        try:
            return fn(*args)
        except Exception as err:  # noqa: BLE001 - a gate that lets the division through is named
            return type(err).__name__

    def _steady(n, variance, slope=0.28):
        return (float(n), 10.0, 0.8, 100.0 + variance, 8.0 + slope * variance)

    def fold(moments=None, *, excess=10.0, residual=0.0, capacity=3.0, dt=0.25, params=_lc_p1):
        slots = {"a": _lc_rs.SlotState(release_kw=2.0, mean_kw=2.0, last_at=_LC_T0, excess_k=excess, mean_excess_k=excess,
                                       coeff_kw_per_k=0.08, coeff_moments=moments)}
        slot = got(_lc_rs.fold_coefficient, slots, _LC_BASE, params, residual, capacity, dt)
        return slot, round(slots["a"].coeff_kw_per_k, 9), slots["a"].coeff_moments

    step = fold(_steady(100, 25.0))
    R.check("#4700 coefficient: one fold moves it 5 % of the way to the window's slope, and names the slot",
            step[:2] == ("a", 0.09), f"{step}")
    window = fold(_steady(1000, 96.0))[2]
    R.check("#4700 coefficient: a long window weighs a new sample 1/96",
            window[0] == 1001.0 and abs(window[3] - 195.0) < 1e-9, f"{window}")
    counts = {n: fold(_steady(n - 1, 25.0))[1] for n in (10, 47, 48)}
    R.check("#4700 coefficient: it moves from the 48th sample on, and holds on the 10th and 47th",
            counts == {10: 0.08, 47: 0.08, 48: 0.09}, f"{counts}")
    spreads = {v: fold(_steady(100, v))[1] for v in (4.0, 25.0)}
    R.check("#4700 coefficient: a window whose excess spreads under 3 K holds it",
            spreads == {4.0: 0.08, 25.0: 0.09}, f"{spreads}")
    # The variance that is 9.0 to the last bit after the fold: 9 * 64/63 before it, one sample in 64.
    edge = fold(_steady(63, 9.0 * 64.0 / 63.0))
    R.check("#4700 coefficient: a spread of exactly 3 K is enough",
            edge[2][3] - edge[2][1] ** 2 == 9.0 and edge[1] == 0.09, f"{edge}")
    excess = {x: fold(excess=x)[0] for x in (4.99, 5.0, 7.0)}
    R.check("#4700 coefficient: a surface 5 K over the room folds, one 4.99 K over does not",
            excess == {4.99: None, 5.0: "a", 7.0: "a"}, f"{excess}")
    shares = {w: fold(params=_lc_TP(two_zone_enabled=True, upper_floor_area_ratio=w))[0] for w in (0.24, 0.25, 0.4)}
    R.check("#4700 coefficient: a quarter of the heat in the zone the residual reads folds, 24 % does not",
            shares == {0.24: None, 0.25: "a", 0.4: "a"}, f"{shares}")
    refused = {"no interval": fold(dt=0.0), "no capacity": fold(capacity=0.0), "no residual": fold(residual=float("nan"))}
    R.check("#4700 coefficient: no interval, no capacity or no finite residual folds nothing",
            set(refused.values()) == {(None, 0.08, None)}, f"{refused}")

    def cool(x0, x1, dt=0.25):
        prev = _lc_rs.SlotState(last_at=_LC_T0, excess_k=x0, tau_h=10.0)
        nxt = replace(prev, excess_k=x1, last_at=_LC_T0 + timedelta(hours=dt))
        out = got(_lc_rs._fold_tau, _lc_tau_spec, prev, nxt, dt)
        return out if isinstance(out, str) else out.tau_samples

    taus = {"6 to 3 K": cool(6.0, 3.0), "6 to 2.99 K": cool(6.0, 2.99), "steady 6 K": cool(6.0, 6.0),
            "no interval": cool(6.0, 3.0, 0.0)}
    R.check("#4700 decay time: cooling to exactly 3 K over the room folds; a cooler or steady surface, or no interval, does not",
            taus == {"6 to 3 K": 1, "6 to 2.99 K": 0, "steady 6 K": 0, "no interval": 0}, f"{taus}")


_r12_survivors_room()


# D12 matrix (part 1's rows re-run with the learned coefficient on and off): kind x input x wood
# furnace configured or absent x emitter. A cooling surface and a falling instant power drive 40
# cycles, then the house residual is offered 60 times. Learned on: only a stored surface-only slot
# learns the coefficient, only a stored slot with surface and flag learns tau. Learned off (both
# numbers entered): every state equals the run with both folds removed, the part-1 behaviour.
def _lc_matrix_row(kind, inputs, furnace, emitter, learned):
    stored = _lc_rs.kind_is_stored(kind)
    cfg = {"room_source_a_kind": kind, "topology_layout": emitter}
    if "probe" in inputs:
        cfg["room_source_a_surface_entity" if stored else "room_source_a_power_entity"] = "sensor.rs_probe"
    if "flag" in inputs:
        cfg["room_source_a_flag_entity"] = "binary_sensor.rs_flag"
    if furnace:
        cfg["external_heat_entity"] = "sensor.furnace"
    if not learned:
        cfg.update(room_source_a_surface_coeff=0.08, room_source_a_decay_hours=10.0)
    params = _lc_TP()
    out = []
    for folds in (True, False):
        slots: dict = {}
        with mock.patch.object(_lc_rs, "_fold_tau", _lc_rs._fold_tau if folds else (lambda _s, _p, n, _d: n)):
            for i in range(40):
                now = _LC_T0 + timedelta(minutes=15 * (i + 1))
                hass = _lc_Hass({
                    "sensor.rs_probe": _lc_State(f"{21.0 + 40.0 * np.exp(-0.025 * i):.4f}" if stored
                                                 else f"{max(0.0, 1500.0 - 30.0 * i):.1f}", last_updated=now,
                                                 unit=None if stored else "W"),
                    "binary_sensor.rs_flag": _lc_State("off", last_updated=now),
                    "sensor.furnace": _lc_State("off", last_updated=now),
                })
                _lc_rs.observe_cycle(slots, _lc_Reader(hass, cfg, now=lambda _n=now: _n), now, 21.0, cfg, dt_h=0.25)
                if folds:
                    _lc_rs.fold_coefficient(slots, cfg, params, 0.02 * np.sin(i), 6.0, 0.25)
        out.append(slots.get("a"))
    return out


_LC_INPUTS = (("probe",), ("flag",), ("probe", "flag"))
_lc_rows = {(k, i, f, e, lrn): _lc_matrix_row(k, i, f, e, lrn)
            for k in ("masonry", "stove", "fireplace", "other-stored", "air-to-air", "electric-panel", "other-instant")
            for i in _LC_INPUTS for f in (False, True) for e in ("no_valve", "slab_shunt") for lrn in (True, False)}


def _lc_row_ok(key, pair):
    kind, inputs, _f, _e, learned = key
    with_folds, without = pair
    stored = _lc_rs.kind_is_stored(kind)
    learns_k = learned and stored and inputs == ("probe",)
    learns_tau = learned and stored and inputs == ("probe", "flag")
    if with_folds is None or with_folds.unknown or without.unknown:
        return False  # the census's precondition: every row read its inputs
    if (with_folds.coeff_samples > 0) != learns_k or (with_folds.tau_samples > 0) != learns_tau:
        return False
    return learned or with_folds == without


_lc_bad_rows = [k for k, v in _lc_rows.items() if not _lc_row_ok(k, v)]
R.check(f"D12 matrix: {len(_lc_rows)} rows (kind x input x furnace x emitter x learned on/off) learn exactly where "
        "the coefficient or tau is identifiable, and entered rows equal part 1",
        len(_lc_rows) == 7 * 3 * 2 * 2 * 2 and not _lc_bad_rows, f"bad={_lc_bad_rows[:6]}")
# The furnace and emitter axes change nothing in the learner: each row equals its furnace-absent, no_valve twin.
R.check("D12 matrix: the wood furnace and the emitter layout leave every learned value unchanged",
        all(v == _lc_rows[(k[0], k[1], False, "no_valve", k[4])] for k, v in _lc_rows.items()), "")

R.section("#4502: scenario_savings._resolve_entity_price forwards feed_currency")
from heatpump_optimizer import scenario_savings as _ss_4502  # noqa: E402

_ss4502_t0 = datetime(2026, 3, 2, 6, 0, tzinfo=UTC)
_ss4502_cfg = _br_ec.EntryConfig.from_mapping({
    "scenario_source": "external",
    "scenario_currency_factor": 1.0,
})
_ss4502_vnd = _ss_4502._resolve_entity_price(
    _ss4502_cfg,
    "VND",
    FakeState("2500", attributes={
        "unit_of_measurement": "VND/kWh",
        "raw_today": [{"start": _ss4502_t0.isoformat(), "value": 2500.0}],
    }),
    vat=1.0,
    surcharge=0.0,
    now=_ss4502_t0 + timedelta(minutes=5),
    owner=None,
)
_ss4502_unitless = _ss_4502._resolve_entity_price(
    _ss4502_cfg,
    "VND",
    FakeState("2500", attributes={
        "raw_today": [{"start": _ss4502_t0.isoformat(), "value": 2500.0}],
    }),
    vat=1.0,
    surcharge=0.0,
    now=_ss4502_t0 + timedelta(minutes=5),
    owner=None,
)
_ss4502_bad = _ss_4502._resolve_entity_price(
    _ss4502_cfg,
    "VND",
    FakeState("1e300", attributes={
        "unit_of_measurement": "VND/kWh",
        "raw_today": [{"start": _ss4502_t0.isoformat(), "value": 1e300}],
    }),
    vat=1.0,
    surcharge=0.0,
    now=_ss4502_t0 + timedelta(minutes=5),
    owner=None,
)
R.check(
    "scenario_savings._resolve_entity_price keeps VND/kWh and unitless VND rows and drops 1e300 (#4502)",
    _ss4502_vnd == (2500.0, "ok")
    and _ss4502_unitless == (2500.0, "ok")
    and _ss4502_bad == (None, "entity_unavailable"),
    f"vnd={_ss4502_vnd!r} unitless={_ss4502_unitless!r} bad={_ss4502_bad!r}",
)

R.section("R12-SEAM-inputs-guards: post-conversion finiteness, zero-step grid, absent read_state text, recorded begin")
from heatpump_optimizer import inputs as _ig_in  # noqa: E402

_IG_NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
_IG_FRESH = minutes_ago(1, _IG_NOW)


def _ig_reader(config=None, states=None):
    return _InReader(FakeHass(states or {}), config or {}, now=lambda: _IG_NOW)


# #4501: finiteness after unit conversion in _value_in_model_units/read and its
# unit-converting siblings (read_power_kw, read_flow_kg_s, price_per_kwh).
_ig_en_mwh = _ig_reader(
    {_in_const.CONF_ENERGY_ENTITY: "sensor.en"},
    {"sensor.en": FakeState("1e306", last_updated=_IG_FRESH, unit="MWh")},
).read(_in_const.CONF_ENERGY_ENTITY)
_ig_en_kwh = _ig_reader(
    {_in_const.CONF_ENERGY_ENTITY: "sensor.en"},
    {"sensor.en": FakeState("1e306", last_updated=_IG_FRESH, unit="kWh")},
).read(_in_const.CONF_ENERGY_ENTITY)
_ig_pw_mw = _ig_reader(
    {_in_const.CONF_POWER_ENTITY: "sensor.pw"},
    {"sensor.pw": FakeState("1e306", last_updated=_IG_FRESH, unit="MW")},
).read_power_kw(_in_const.CONF_POWER_ENTITY)
_ig_pw_kw = _ig_reader(
    {_in_const.CONF_POWER_ENTITY: "sensor.pw"},
    {"sensor.pw": FakeState("1e306", last_updated=_IG_FRESH, unit="kW")},
).read_power_kw(_in_const.CONF_POWER_ENTITY)
_ig_pw_unk = _ig_reader(
    {_in_const.CONF_POWER_ENTITY: "sensor.pw"},
    {"sensor.pw": FakeState("5.0", last_updated=_IG_FRESH, unit="bogus")},
).read_power_kw(_in_const.CONF_POWER_ENTITY)
_ig_fl_m3s = _ig_reader(
    {_in_const.CONF_FLOW_METER_ENTITY: "sensor.fl"},
    {"sensor.fl": FakeState("1e306", last_updated=_IG_FRESH, unit="m³/s")},
).read_flow_kg_s(_in_const.CONF_FLOW_METER_ENTITY)
_ig_fl_kgs = _ig_reader(
    {_in_const.CONF_FLOW_METER_ENTITY: "sensor.fl"},
    {"sensor.fl": FakeState("1e306", last_updated=_IG_FRESH, unit="kg/s")},
).read_flow_kg_s(_in_const.CONF_FLOW_METER_ENTITY)
_ig_fl_neg = _ig_reader(
    {_in_const.CONF_FLOW_METER_ENTITY: "sensor.fl"},
    {"sensor.fl": FakeState("-1.0", last_updated=_IG_FRESH, unit="kg/s")},
).read_flow_kg_s(_in_const.CONF_FLOW_METER_ENTITY)
_ig_fl_zero = _ig_reader(
    {_in_const.CONF_FLOW_METER_ENTITY: "sensor.fl"},
    {"sensor.fl": FakeState("0.0", last_updated=_IG_FRESH, unit="kg/s")},
).read_flow_kg_s(_in_const.CONF_FLOW_METER_ENTITY)
_ig_fl_unk = _ig_reader(
    {_in_const.CONF_FLOW_METER_ENTITY: "sensor.fl"},
    {"sensor.fl": FakeState("1.0", last_updated=_IG_FRESH, unit="bogus")},
).read_flow_kg_s(_in_const.CONF_FLOW_METER_ENTITY)
R.check(
    "#4501: energy, power, flow and price conversions refuse a finite input that overflows to inf; "
    "the same number in the model unit is energy that passes and power or flow past its ceiling, "
    "and unknown or negative units keep their own problem",
    (not _ig_en_mwh.ok and _ig_en_mwh.value is None and _ig_en_mwh.problem == "not_numeric")
    and (_ig_en_kwh.ok and _ig_en_kwh.value == 1e306)
    and (not _ig_pw_mw.ok and _ig_pw_mw.value is None and _ig_pw_mw.problem == "not_numeric")
    and (_ig_pw_kw.value is None and _ig_pw_kw.problem == "implausible")
    and (_ig_pw_unk.problem == "unknown_unit")
    and (not _ig_fl_m3s.ok and _ig_fl_m3s.value is None and _ig_fl_m3s.problem == "not_numeric")
    and (_ig_fl_kgs.value is None and _ig_fl_kgs.problem == "implausible")
    and (_ig_fl_neg.problem == "implausible")
    and (_ig_fl_zero.ok and _ig_fl_zero.value == 0.0)
    and (_ig_fl_unk.problem == "unknown_unit")
    and _ig_in.price_per_kwh("1e306", "SEK/Wh") is None
    and _ig_in.price_per_kwh("1e306", "SEK/kWh") == 1e306
    and _ig_in.price_per_kwh("1e306", "badunit") == 1e306,
    f"en=({_ig_en_mwh.value!r},{_ig_en_mwh.problem!r}) pw=({_ig_pw_mw.value!r},{_ig_pw_mw.problem!r}) "
    f"fl=({_ig_fl_m3s.value!r},{_ig_fl_m3s.problem!r}) price={_ig_in.price_per_kwh('1e306', 'SEK/Wh')!r}",
)
_ig_pre_nf = []
for _ig_raw in (float("inf"), float("nan")):
    try:
        _ig_in._value_in_model_units(FakeState("0", unit="°C"), _ig_raw, _ig_in.InputReading("k", "sensor.x"))
        _ig_pre_nf.append("passed")
    except ValueError:
        _ig_pre_nf.append("ValueError")
R.check(
    "#4501: _value_in_model_units still refuses non-finite raw inputs before conversion",
    _ig_pre_nf == ["ValueError", "ValueError"],
    f"{_ig_pre_nf}",
)

from plants import _BrSwap  # noqa: E402

_ig_told = []
with _BrSwap(_ig_in._LOGGER, debug=lambda text, *args: _ig_told.append(args[-1])):
    for _ig_unit in ("furlong", "kW", None, "°C"):
        _ig_in._value_in_model_units(FakeState("1", unit=_ig_unit), 1.0, _ig_in.InputReading("k", "sensor.x"))
R.check("a unit no reader converts is named in the debug log; null: a power unit, no unit and a converted one are not",
        _ig_told == ["furlong"], f"{_ig_told}")

# #4720: a step-0 (or negative-step) set-point entity falls back to DEFAULT_SETPOINT_STEP
# instead of dividing by zero in on_entity_grid.
_ig_step_hass = FakeHass({
    "climate.zero": FakeState("heat", attributes={"target_temp_step": 0, "temperature": 21.0, "min_temp": 5, "max_temp": 30}),
    "climate.neg": FakeState("heat", attributes={"target_temp_step": -0.5, "temperature": 21.0, "min_temp": 5, "max_temp": 30}),
    "number.zero": FakeState("21.0", attributes={"step": 0, "min": 5, "max": 30}),
    "climate.half": FakeState("heat", attributes={"target_temp_step": 0.5, "temperature": 21.0, "min_temp": 5, "max_temp": 30}),
})
R.check(
    "#4720: a set-point entity declaring step 0 or negative uses DEFAULT_SETPOINT_STEP and snaps without "
    "ZeroDivisionError; null control step 0.5 snaps 21.3 to 21.5",
    _ig_in.setpoint_step(_ig_step_hass, "climate.zero") == _ig_in.DEFAULT_SETPOINT_STEP
    and _ig_in.on_entity_grid(_ig_step_hass, "climate.zero", 21.3) == 21.0
    and _ig_in.setpoint_step(_ig_step_hass, "climate.neg") == _ig_in.DEFAULT_SETPOINT_STEP
    and _ig_in.setpoint_step(_ig_step_hass, "number.zero") == _ig_in.DEFAULT_SETPOINT_STEP
    and _ig_in.on_entity_grid(_ig_step_hass, "number.zero", 21.3) == 21.0
    and _ig_in.setpoint_step(_ig_step_hass, "climate.half") == 0.5
    and _ig_in.on_entity_grid(_ig_step_hass, "climate.half", 21.3) == 21.5,
    f"zero={_ig_in.setpoint_step(_ig_step_hass, 'climate.zero')!r}",
)

# #4723 & #4691: read_state publishes text=None on refused reads and records them in
# InputHealth in _begin; non-recording readers (read_room, read_entity_state) do not.
_IG_MODE_KEY = _in_const.CONF_HEAT_PUMP_MODE_ENTITY
_ig_rs_unconf = _ig_reader()
_ig_m_unconf = _ig_rs_unconf.read_state(_IG_MODE_KEY)
_ig_rs_miss = _ig_reader({_IG_MODE_KEY: "select.mode"})
_ig_m_miss = _ig_rs_miss.read_state(_IG_MODE_KEY)
_ig_rs_unavail = _ig_reader({_IG_MODE_KEY: "select.mode"}, {"select.mode": FakeState("unavailable")})
_ig_m_unavail = _ig_rs_unavail.read_state(_IG_MODE_KEY)
_ig_rs_ok = _ig_reader({_IG_MODE_KEY: "select.mode"}, {"select.mode": FakeState("heat", last_updated=_IG_FRESH)})
_ig_m_ok = _ig_rs_ok.read_state(_IG_MODE_KEY)
_ig_bool_unconf = _ig_reader().read_bool(_in_const.CONF_HEAT_PUMP_DEFROST_ENTITY)
_ig_rd_unconf = _ig_reader()
_ig_num_unconf = _ig_rd_unconf.read(_in_const.CONF_ENERGY_ENTITY)
_ig_nonrec = _ig_reader()
_ig_in.read_room(_ig_nonrec, "sensor.missing_room")
_ig_in.read_entity_state(_ig_nonrec, "room_temp_entity", "sensor.missing_other")
R.check(
    "#4723/#4691: read_state returns text=None on unconfigured, missing and unavailable mode entities "
    "and records each refused read in InputHealth; read records refused reads too, read_room and "
    "read_entity_state do not; null control reads 'heat'",
    (_ig_m_unconf.text is None and not _ig_m_unconf.ok and _ig_m_unconf.problem == "not_configured"
     and _ig_rs_unconf.health.readings.get(_IG_MODE_KEY) is _ig_m_unconf)
    and (_ig_m_miss.text is None and not _ig_m_miss.ok and _ig_m_miss.problem == "missing_entity"
         and _ig_rs_miss.health.readings.get(_IG_MODE_KEY) is _ig_m_miss)
    and (_ig_m_unavail.text is None and not _ig_m_unavail.ok and _ig_m_unavail.problem == "unavailable"
         and _ig_rs_unavail.health.readings.get(_IG_MODE_KEY) is _ig_m_unavail)
    and (_ig_m_ok.text == "heat" and _ig_m_ok.ok and _ig_m_ok.problem is None)
    and (_ig_bool_unconf.text is None and _ig_bool_unconf.flag is None and not _ig_bool_unconf.ok)
    and (not _ig_num_unconf.ok and _ig_num_unconf.problem == "not_configured"
         and _ig_rd_unconf.health.readings.get(_in_const.CONF_ENERGY_ENTITY) is _ig_num_unconf)
    and _ig_nonrec.health.readings == {},
    f"unconf={_ig_m_unconf.text!r}/{_ig_m_unconf.problem!r} miss={_ig_m_miss.text!r} "
    f"unavail={_ig_m_unavail.text!r} ok={_ig_m_ok.text!r} nonrec={_ig_nonrec.health.readings!r}",
)

# #4503: what-if wood override parsers refuse non-finite numbers, bools,
# datetime floor overflows and overflowed cost/power products.
from heatpump_optimizer import wood_fuel as _ig_wf  # noqa: E402
_IG_W_OK = {
    _in_const.CONF_WOOD_FURNACE_ENABLED: True,
    _in_const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.tank_top",
    _in_const.CONF_EXTERNAL_HEAT_ENABLED: True,
    _in_const.CONF_WOOD_TYPE: "birch",
    _in_const.CONF_WOOD_PACKING: "packed",
    _in_const.CONF_WOOD_PRICE_SEK_M3: 1200.0,
    _in_const.CONF_WOOD_FURNACE_EFFICIENCY: 75.0,
}
_IG_WSTAMPS = [datetime(2026, 1, 15, 18, 0, tzinfo=timezone.utc) + timedelta(hours=i) for i in range(6)]
_ig_s0, _ig_s1 = _IG_WSTAMPS[1].isoformat(), _IG_WSTAMPS[3].isoformat()
_ig_nf_err = {
    f"liters={v!r}": _ig_wf._wood_slots_error(
        [{"liters": v, "start": _ig_s0, "end": _ig_s1}], _IG_WSTAMPS
    )
    for v in (0.0, "nan", "inf", "-inf", float("nan"), float("inf"), True, 10 ** 400)
}
_ig_nf_err["zero_hours"] = _ig_wf._wood_slots_error(
    [{"liters": 50.0, "start": _ig_s0, "end": _ig_s0}], _IG_WSTAMPS
)
_ig_nf_err["start_floor"] = _ig_wf._wood_slots_error(
    [{"liters": 50.0, "start": "0001-01-01T00:00:00+05:00", "end": _ig_s1}], _IG_WSTAMPS
)
_ig_nf_ok = {
    "half_liter": _ig_wf._wood_slots_error(
        [{"liters": 0.5, "start": _ig_s0, "end": _ig_s1}], _IG_WSTAMPS
    ),
    "one_hour": _ig_wf._wood_slots_error(
        [{"liters": 50.0, "start": _IG_WSTAMPS[1].isoformat(), "end": _IG_WSTAMPS[2].isoformat()}],
        _IG_WSTAMPS,
    ),
}
_ig_nf_kw = _ig_wf.wood_slots_to_kw(
    [{"liters": v, "start": _ig_s0, "end": _ig_s1}
     for v in ("nan", "inf", "-inf", True)]
    + ["not_a_dict", {"liters": 50.0, "start": "0001-01-01T00:00:00+05:00", "end": _ig_s1}],
    _IG_WSTAMPS, 1.0, "birch", "packed", 75.0,
)
_ig_nf_fuel = {
    f"price={v!r}": _ig_wf._wood_override_fuel({_in_const.CONF_WOOD_PRICE_SEK_M3: v}, dict(_IG_W_OK))
    for v in ("nan", "inf", "-inf", 10 ** 400, True, None)
}
_ig_nf_fuel.update({
    f"eff={v!r}": _ig_wf._wood_override_fuel({_in_const.CONF_WOOD_FURNACE_EFFICIENCY: v}, dict(_IG_W_OK))
    for v in ("nan", "inf", "-inf", 10 ** 400, True, None)
})
_ig_nf_fuel["cfg_no_price"] = _ig_wf._wood_override_fuel(
    {}, {k: v for k, v in _IG_W_OK.items() if k != _in_const.CONF_WOOD_PRICE_SEK_M3}
)
_ig_nf_fuel.update({
    f"stored price={v!r}": _ig_wf._wood_override_fuel({}, {**_IG_W_OK, _in_const.CONF_WOOD_PRICE_SEK_M3: v})
    for v in (float("nan"), float("inf"), "nan", 10 ** 400, True)
})
# A stored efficiency that is absent or no finite number is EntryConfig's default, as in every wood reader (#4710).
_ig_nf_eff = [
    _ig_wf._wood_override_fuel({}, {k: v for k, v in _IG_W_OK.items() if k != _in_const.CONF_WOOD_FURNACE_EFFICIENCY}),
    *(_ig_wf._wood_override_fuel({}, {**_IG_W_OK, _in_const.CONF_WOOD_FURNACE_EFFICIENCY: v})
      for v in (float("nan"), float("inf"), "nan", 10 ** 400, True)),
]
_ig_nf_sim = {
    "price_nan": _ig_wf.simulate_wood_slots(
        {_in_const.CONF_WOOD_PRICE_SEK_M3: "nan", "wood_slots": [{"liters": 50, "start": _ig_s0, "end": _ig_s1}]},
        dict(_IG_W_OK), len(_IG_WSTAMPS), 1.0, _IG_WSTAMPS[0]),
    "price_inf": _ig_wf.simulate_wood_slots(
        {_in_const.CONF_WOOD_PRICE_SEK_M3: "inf", "wood_slots": [{"liters": 50, "start": _ig_s0, "end": _ig_s1}]},
        dict(_IG_W_OK), len(_IG_WSTAMPS), 1.0, _IG_WSTAMPS[0]),
    "eff_nan": _ig_wf.simulate_wood_slots(
        {_in_const.CONF_WOOD_FURNACE_EFFICIENCY: "nan", "wood_slots": [{"liters": 50, "start": _ig_s0, "end": _ig_s1}]},
        dict(_IG_W_OK), len(_IG_WSTAMPS), 1.0, _IG_WSTAMPS[0]),
    "liters_nan": _ig_wf.simulate_wood_slots(
        {"wood_slots": [{"liters": "nan", "start": _ig_s0, "end": _ig_s1}]},
        dict(_IG_W_OK), len(_IG_WSTAMPS), 1.0, _IG_WSTAMPS[0]),
    "start_floor": _ig_wf.simulate_wood_slots(
        {"wood_slots": [{"liters": 50, "start": "0001-01-01T00:00:00+05:00", "end": _ig_s1}]},
        dict(_IG_W_OK), len(_IG_WSTAMPS), 1.0, _IG_WSTAMPS[0]),
    "sek_overflow": _ig_wf.simulate_wood_slots(
        {_in_const.CONF_WOOD_PRICE_SEK_M3: 1e308, "wood_slots": [{"liters": 50000, "start": _ig_s0, "end": _ig_s1}]},
        dict(_IG_W_OK), len(_IG_WSTAMPS), 1.0, _IG_WSTAMPS[0]),
    "kw_overflow": _ig_wf.simulate_wood_slots(
        {_in_const.CONF_WOOD_PRICE_SEK_M3: 1.0,
         "wood_slots": [{"liters": 1e307, "start": _ig_s0, "end": (_IG_WSTAMPS[1] + timedelta(seconds=1)).isoformat()}]},
        dict(_IG_W_OK), len(_IG_WSTAMPS), 1.0, _IG_WSTAMPS[0]),
    "null": _ig_wf.simulate_wood_slots(
        {_in_const.CONF_WOOD_PRICE_SEK_M3: 800.0, "wood_slots": [{"liters": 50, "start": _ig_s0, "end": _ig_s1}]},
        dict(_IG_W_OK), len(_IG_WSTAMPS), 1.0, _IG_WSTAMPS[0]),
}
_ig_nf_want_kwh = _ig_wf.liters_to_kwh(50, "birch", "packed", 75.0)
R.check(
    "#4503: wood override parsers refuse non-finite numbers, bools, huge ints, floor timestamps and overflowed products",
    all(v == "invalid_wood_slots" for v in _ig_nf_err.values())
    and all(v is None for v in _ig_nf_ok.values())
    and _ig_nf_kw == [0.0] * len(_IG_WSTAMPS)
    and all(v is None for v in _ig_nf_fuel.values())
    and _ig_nf_eff == [("birch", "packed", 1200.0, _in_const.DEFAULT_WOOD_FURNACE_EFFICIENCY)] * 6
    and all(_ig_nf_sim[k] == ("wood_fuel_not_ready", None, 0.0) for k in ("price_nan", "price_inf", "eff_nan"))
    and all(_ig_nf_sim[k] == ("invalid_wood_slots", None, 0.0)
            for k in ("liters_nan", "start_floor", "sek_overflow", "kw_overflow"))
    and _ig_nf_sim["null"][0] is None and _ig_nf_sim["null"][2] == 40.0
    and _ig_nf_sim["null"][1] is not None and abs(sum(_ig_nf_sim["null"][1]) - _ig_nf_want_kwh) < 1e-9,
    f"err={_ig_nf_err!r} ok={_ig_nf_ok!r} kw={_ig_nf_kw!r} fuel={_ig_nf_fuel!r} sim={_ig_nf_sim!r}",
)

R.section("R12-SEAM-inputs-freshness: every live input passes InputReader, and a lost one reads missing")
# --- #4491: a lost irradiance source clears the value derived from it, never holds it
# A refused input reading clears the value derived from it. A lost pyranometer
# with nothing to fall back on held its last 650 W/m2 as the published
# measurement (the Solar Irradiance sensor, MEASUREMENT) and as the learners'
# sunlit gauge (is_sunlit_interval) through the night. Cleared, it publishes
# None and leaves the state's 0.0, the unknown irradiance the tree reads as no
# sun; an install with no source configured keeps the 0.0 default.
import asyncio as _sl_asyncio  # noqa: E402
import gc as _sl_gc  # noqa: E402
import math as _sl_math  # noqa: E402
import weakref as _sl_weakref  # noqa: E402
from datetime import timedelta as _sl_td  # noqa: E402

from harness import FakeEntry as _SlEntry  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _SlCoord  # noqa: E402
from heatpump_optimizer.open_meteo import OpenMeteoSolar as _SlOpenMeteo  # noqa: E402

_SL_NOW = datetime(2026, 2, 1, 12, 0, tzinfo=UTC)


class _SlSky(_SlOpenMeteo):
    """An empty Open-Meteo client whose ``current_irradiance`` is one value."""

    def __init__(self, wm2):
        super().__init__(FakeHass(), 59.3, 18.1)
        self.wm2 = wm2

    def current_irradiance(self, now):
        return self.wm2


def _sl_read(config, states, open_meteo=None, then=None):
    """A coordinator read once over ``states``, then again after ``then`` replaces them."""
    c = _SlCoord(FakeHass(states), _SlEntry(data={"tibber_token": "x", "weather_entity": "weather.home", **config}))
    c._open_meteo = open_meteo
    _sl_asyncio.run(c._update_current_state())
    for entity, state in (then or {}).items():
        c.hass.states.set(entity, state)
    _sl_asyncio.run(c._update_current_state())
    return c, c._build_data_dict()


def _sl_lost(open_meteo=None):
    """A pyranometer read at 650 W/m2, then unavailable, over ``open_meteo``."""
    return _sl_read({"solar_radiation_entity": "sensor.ghi"}, {"sensor.ghi": FakeState("650")},
                    open_meteo, {"sensor.ghi": FakeState("unavailable")})


_sl_bare, _sl_bare_data = _sl_lost()
_sl_sky, _sl_sky_data = _sl_lost(_SlSky(80.0))
_sl_dark, _sl_dark_data = _sl_lost(_SlSky(None))
_sl_none, _sl_none_data = _sl_read({}, {})
_sl_live, _sl_live_data = _sl_read({"solar_radiation_entity": "sensor.ghi"}, {"sensor.ghi": FakeState("650")})
_sl_row = _sl_bare._weather_series(2, _SL_NOW, 0)[3]
R.check(
    "a lost pyranometer with no fallback clears the irradiance, never holds it",
    _sl_bare_data["solar_radiation"] is None and _sl_bare_data["solar_heat_gain"] is None
    and _sl_bare._current_state.solar_radiation == 0.0,
    f"published {_sl_bare_data['solar_radiation']!r}, gain {_sl_bare_data['solar_heat_gain']!r}, "
    f"state {_sl_bare._current_state.solar_radiation!r}",
)
R.check(
    "D12 rows: Open-Meteo answering fills the lost sensor, Open-Meteo silent clears it too, a live sensor "
    "is read, and an install with no source keeps the 0.0 default",
    _sl_sky_data["solar_radiation"] == 80.0 and _sl_sky._current_state.solar_radiation == 80.0
    and _sl_dark_data["solar_radiation"] is None and _sl_dark._current_state.solar_radiation == 0.0
    and _sl_live_data["solar_radiation"] == 650.0 and _sl_live._current_state.solar_radiation == 650.0
    and _sl_none_data["solar_radiation"] == 0.0 and _sl_none_data["solar_heat_gain"] == 0.0,
    f"sky 80 -> {_sl_sky_data['solar_radiation']!r}; sky silent -> {_sl_dark_data['solar_radiation']!r}; "
    f"live -> {_sl_live_data['solar_radiation']!r}; no source -> {_sl_none_data['solar_radiation']!r}",
)
R.check(
    "a forecastless solve on a lost pyranometer reads the state's float, never None",
    _sl_row == [0.0, 0.0],
    f"{_sl_row!r}",
)

# --- inputs.py:1211: future stamps are refused on math.inf on-change and UNBOUNDED reads
from heatpump_optimizer import inputs as _fr_in  # noqa: E402
from heatpump_optimizer.log_latch import _HELD_CONDITIONS as _fr_held  # noqa: E402

_FR_NOW = datetime(2026, 6, 1, 12, 0, tzinfo=UTC)
_fr_future_eq = FakeState(
    "1.5",
    last_updated=_FR_NOW + _sl_td(minutes=15),
    last_reported=_FR_NOW + _sl_td(minutes=15),
    unit="kW",
)
_fr_future_no_rep = FakeState(
    "on",
    last_updated=_FR_NOW + _sl_td(minutes=15),
)
_fr_hass = FakeHass({
    "sensor.p": _fr_future_eq,
    "binary_sensor.f": _fr_future_no_rep,
    "sensor.stub": FakeState("2.0", unit="kW"),
})
_fr_r = _InReader(_fr_hass, {
    _in_const.CONF_POWER_ENTITY: "sensor.p",
    _in_const.CONF_EXTERNAL_HEAT_ENTITY: "binary_sensor.f",
}, now=lambda: _FR_NOW)
_fr_inf_res = _fr_r.read(_in_const.CONF_POWER_ENTITY)
_fr_unb_res = _fr_r.read_bool(_in_const.CONF_EXTERNAL_HEAT_ENTITY, max_age_minutes=_fr_in.UNBOUNDED)
_fr_stub_res = _fr_r.read(_in_const.CONF_POWER_ENTITY, entity_id="sensor.stub")
_fr_off_res = _InReader(
    FakeHass({"sensor.p": _fr_future_eq}),
    {_in_const.CONF_POWER_ENTITY: "sensor.p"},
    enabled=False,
    now=lambda: _FR_NOW,
).read(_in_const.CONF_POWER_ENTITY)
_fr_ext_c = _SlCoord(_fr_hass, _SlEntry(data={
    "tibber_token": "x", _in_const.CONF_EXTERNAL_HEAT_ENTITY: "binary_sensor.f",
}))
_fr_ext_fut = _fr_ext_c._external_heat_override(_fr_r)
_fr_ext_fresh = _fr_ext_c._external_heat_override(_InReader(
    FakeHass({"binary_sensor.f": FakeState("on", last_updated=_FR_NOW)}),
    {_in_const.CONF_EXTERNAL_HEAT_ENTITY: "binary_sensor.f"},
    now=lambda: _FR_NOW,
))
R.check(
    "future stamps with last_reported == last_updated or absent last_reported are refused as stale (quiet=False) "
    "even on math.inf on-change and UNBOUNDED reads; untimestamped stubs and disabled watchdog pass",
    _fr_inf_res.problem == "stale" and not _fr_inf_res.quiet
    and _fr_unb_res.problem == "stale" and not _fr_unb_res.quiet
    and _fr_ext_fut is None and _fr_ext_fresh is True
    and _fr_stub_res.ok and _fr_stub_res.value == 2.0
    and _fr_off_res.ok and _fr_off_res.value == 1.5,
    f"inf={(_fr_inf_res.problem, _fr_inf_res.quiet)}, unb={(_fr_unb_res.problem, _fr_unb_res.quiet)}, "
    f"ext=({_fr_ext_fut!r},{_fr_ext_fresh!r}), stub={_fr_stub_res.problem}, off={_fr_off_res.problem}",
)

# StateLookupHass weak-referenceability and cycle-free eviction (design.md §2.D.0).
_fr_shim_cls = getattr(_fr_in, "StateLookupHass", None)
_fr_shim_ok = False
if _fr_shim_cls is not None:
    _fr_shim = _fr_shim_cls(lambda eid: _fr_hass.states.get(eid))
    _fr_ref = _sl_weakref.ref(_fr_shim)
    _fr_sr = _InReader(_fr_shim, {_in_const.CONF_POWER_ENTITY: "sensor.p"}, now=lambda: _FR_NOW).read(
        _in_const.CONF_POWER_ENTITY
    )
    _fr_in_tables = _fr_shim in _fr_in._POLLING_SOURCES and _fr_shim in _fr_held
    del _fr_shim
    _sl_gc.collect()
    _fr_shim_ok = _fr_sr.problem == "stale" and _fr_in_tables and _fr_ref() is None
R.check(
    "StateLookupHass supports WeakKeyDictionary tables and evicts without a reference cycle",
    _fr_shim_ok,
    f"StateLookupHass={_fr_shim_cls!r}, ok={_fr_shim_ok}",
)

# --- #4493 (Option B): room-source on-change bounds and electric-heat flags held at 30 min
R.check(
    "room-source power keys are inf on-change, surface keys are QUIET_STORE_MAX_AGE_MINUTES, "
    "and polling remains 60.0; electric-heat flags stay 30.0 (Option B)",
    _in_const.INPUT_MAX_AGE_MINUTES[_in_const.CONF_ROOM_SOURCE_A_POWER_ENTITY] == 60.0
    and _in_const.INPUT_MAX_AGE_MINUTES[_in_const.CONF_ROOM_SOURCE_B_POWER_ENTITY] == 60.0
    and _in_const.INPUT_ON_CHANGE_MAX_AGE_MINUTES[_in_const.CONF_ROOM_SOURCE_A_POWER_ENTITY] == _sl_math.inf
    and _in_const.INPUT_ON_CHANGE_MAX_AGE_MINUTES[_in_const.CONF_ROOM_SOURCE_B_POWER_ENTITY] == _sl_math.inf
    and _in_const.INPUT_ON_CHANGE_MAX_AGE_MINUTES[_in_const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY]
    == _in_const.QUIET_STORE_MAX_AGE_MINUTES
    and _in_const.INPUT_ON_CHANGE_MAX_AGE_MINUTES[_in_const.CONF_ROOM_SOURCE_B_SURFACE_ENTITY]
    == _in_const.QUIET_STORE_MAX_AGE_MINUTES
    and all(
        _in_const.INPUT_ON_CHANGE_MAX_AGE_MINUTES[k] == 30.0
        for k in (
            _in_const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY,
            _in_const.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY,
            _in_const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
        )
    ),
    f"rs={ {k: _in_const.INPUT_ON_CHANGE_MAX_AGE_MINUTES.get(k) for k in (_in_const.CONF_ROOM_SOURCE_A_POWER_ENTITY, _in_const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY)} }",
)

# --- #4563: DHW inlet probe reads through InputReader with table limit and range
from heatpump_optimizer.coordinator import _dhw_inlet_c as _di_fn  # noqa: E402
from homeassistant.util import dt as _di_dt  # noqa: E402

_di_dt.freeze(_FR_NOW)
try:
    _di_quiet = FakeHass({"sensor.inlet": FakeState("11.0", last_updated=minutes_ago(3000, _FR_NOW), unit="°C")})
    _di_dead = FakeHass({"sensor.inlet": FakeState(
        "11.0", last_updated=minutes_ago(1600, _FR_NOW), last_reported=minutes_ago(1500, _FR_NOW), unit="°C")})
    _di_fresh = FakeHass({"sensor.inlet": FakeState(
        "11.0", last_updated=minutes_ago(200, _FR_NOW), last_reported=minutes_ago(120, _FR_NOW), unit="°C")})
    _di_fut = FakeHass({"sensor.inlet": FakeState(
        "11.0", last_updated=_FR_NOW + _sl_td(minutes=5), unit="°C")})
    _di_none_cfg = FakeHass({"sensor.inlet": FakeState("11.0", last_updated=_FR_NOW, unit="°C")})
    _di_ok = (
        _in_const.INPUT_MAX_AGE_MINUTES.get(_in_const.CONF_DHW_INLET_ENTITY) == 1440.0
        and _in_const.INPUT_ON_CHANGE_MAX_AGE_MINUTES.get(_in_const.CONF_DHW_INLET_ENTITY) == _sl_math.inf
        and _in_const.INPUT_PLAUSIBLE_RANGE_C.get(_in_const.CONF_DHW_INLET_ENTITY) == (-5.0, 35.0)
        and _di_fn(_InReader(_di_none_cfg, {}, now=lambda: _FR_NOW), None) is None
        and _di_fn(_InReader(_di_quiet, {}, now=lambda: _FR_NOW), "sensor.inlet") == 11.0
        and _di_fn(_InReader(_di_dead, {}, now=lambda: _FR_NOW), "sensor.inlet") is None
        and _di_fn(_InReader(_di_fresh, {}, now=lambda: _FR_NOW), "sensor.inlet") == 11.0
        and _di_fn(_InReader(_di_fut, {}, now=lambda: _FR_NOW), "sensor.inlet") is None
    )
finally:
    _di_dt.freeze(None)
R.check(
    "_dhw_inlet_c uses InputReader: quiet >24h kept, dead polled >24h refused, future refused, None entity returns None",
    _di_ok,
    f"table={_in_const.INPUT_MAX_AGE_MINUTES.get(_in_const.CONF_DHW_INLET_ENTITY)!r}",
)

# --- #4495: export price entity goes through InputReader
_ep_dt = _di_dt
_ep_dt.freeze(_FR_NOW)
try:
    def _ep_val(state):
        c = _SlCoord(
            FakeHass({"sensor.exp": state}),
            _SlEntry(data={
                "tibber_token": "x", "weather_entity": "weather.home",
                _in_const.CONF_PV_EXPORT_PRICE_ENTITY: "sensor.exp",
                "pv_export_price": 0.10,
            }),
        )
        return c._pv_export_price()

    _ep_fresh = _ep_val(FakeState("0.83", unit="SEK/kWh", last_updated=minutes_ago(10, _FR_NOW), last_reported=minutes_ago(1, _FR_NOW)))
    _ep_stale = _ep_val(FakeState("0.83", unit="SEK/kWh", last_updated=minutes_ago(2000, _FR_NOW), last_reported=minutes_ago(1700, _FR_NOW)))
    _ep_fut = _ep_val(FakeState("0.83", unit="SEK/kWh", last_updated=_FR_NOW + _sl_td(minutes=5)))
    _ep_unav = _ep_val(FakeState("unavailable", unit="SEK/kWh"))
finally:
    _ep_dt.freeze(None)
R.check(
    "_pv_export_price reads live when fresh, falls back to static pv_export_price on stale polling, future, or unavailable",
    _in_const.INPUT_MAX_AGE_MINUTES.get(_in_const.CONF_PV_EXPORT_PRICE_ENTITY) == 26 * 60.0
    and _in_const.INPUT_ON_CHANGE_MAX_AGE_MINUTES.get(_in_const.CONF_PV_EXPORT_PRICE_ENTITY) == _sl_math.inf
    and _ep_fresh == 0.83 and _ep_stale == 0.10 and _ep_fut == 0.10 and _ep_unav == 0.10,
    f"fresh={_ep_fresh}, stale={_ep_stale}, fut={_ep_fut}, unav={_ep_unav}",
)

# --- #4487: grid_fee MODE_ENTITY unavailable/stale returns None and refuses savings/scenario booking
from heatpump_optimizer.ledger import MonthlyLedger as _gf_Ledger  # noqa: E402
from heatpump_optimizer import scenario_savings as _gf_scen  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _gf_EC  # noqa: E402

_GF_CFG = {
    "tibber_token": "x", "weather_entity": "weather.home",
    "grid_fee_mode": "entity", _in_const.CONF_GRID_FEE_ENTITY: "sensor.fee",
}
_ep_dt.freeze(_FR_NOW)
try:
    def _gf_coord(state, mode="entity"):
        cfg = {**_GF_CFG, "grid_fee_mode": mode}
        c = _SlCoord(FakeHass({"sensor.fee": state}), _SlEntry(data=cfg))
        c._price_feed.rows = [{"starts_at": _FR_NOW.isoformat(), "total": 1.0}]
        _sl_asyncio.run(c._update_current_state())
        return c

    _gf_live = _gf_coord(FakeState("0.40", unit="SEK/kWh", last_updated=minutes_ago(10, _FR_NOW), last_reported=minutes_ago(1, _FR_NOW)))
    _gf_unav = _gf_coord(FakeState("unavailable", unit="SEK/kWh"))
    _gf_stale = _gf_coord(FakeState("0.40", unit="SEK/kWh", last_updated=minutes_ago(2000, _FR_NOW), last_reported=minutes_ago(1700, _FR_NOW)))
    _gf_rules = _gf_coord(FakeState("unavailable", unit="SEK/kWh"), mode="rules")
    _gf_fee_live = _gf_live._current_grid_fee(_FR_NOW)
    _gf_fee_unav = _gf_unav._current_grid_fee(_FR_NOW)
    _gf_fee_stale = _gf_stale._current_grid_fee(_FR_NOW)
    _gf_price_live = _gf_live._get_current_price()
    _gf_price_unav = _gf_unav._get_current_price()
    _gf_view_unav = _gf_unav._grid_view()
    _gf_view_live = _gf_live._grid_view()
    _gf_acc_unav = _SlCoord(FakeHass({"sensor.fee": FakeState("unavailable", unit="SEK/kWh")}), _SlEntry(data=_GF_CFG))
    from heatpump_optimizer.accuracy import AccuracySample as _gf_Sample  # noqa: E402
    _gf_acc_unav._accumulate_energy(
        _gf_Sample(when=_FR_NOW, actual_power_kw=1.0), 2.0,
        {"when": _FR_NOW, "baseline_kw": 2.0, "price": None, "spot_price": 1.0, "grid_fee": None, "power": 1.0},
    )
    _gf_acc_live = _SlCoord(FakeHass({"sensor.fee": FakeState("0.40", unit="SEK/kWh")}), _SlEntry(data=_GF_CFG))
    _gf_acc_live._accumulate_energy(
        _gf_Sample(when=_FR_NOW, actual_power_kw=1.0), 2.0,
        {"when": _FR_NOW, "baseline_kw": 2.0, "price": 1.4, "spot_price": 1.0, "grid_fee": 0.40, "power": 1.0},
    )
    _gf_m_unav = _gf_acc_unav._ledger.months.get("2026-06", {}).get("lines", {})
    _gf_m_live = _gf_acc_live._ledger.months.get("2026-06", {}).get("lines", {})
finally:
    _ep_dt.freeze(None)

# Direct ledger.py & scenario_savings.py contract: explicit None/NaN refuses; absent key defaults to 0.0.
_gf_l_none = _gf_Ledger()
_gf_s_none = _gf_l_none.observe_spot_and_settle_savings(_FR_NOW, 1.0, {"baseline_kw": 2.0, "grid_fee": None}, 1.0, 1.0)
_gf_l_nan = _gf_Ledger()
_gf_s_nan = _gf_l_nan.observe_spot_and_settle_savings(_FR_NOW, 1.0, {"baseline_kw": 2.0, "grid_fee": float("nan")}, 1.0, 1.0)
_gf_l_abs = _gf_Ledger()
_gf_s_abs = _gf_l_abs.observe_spot_and_settle_savings(_FR_NOW, 1.0, {"baseline_kw": 2.0}, 1.0, 1.0)
_gf_sc_cfg = _gf_EC.from_mapping({"scenario_savings_enabled": True, "scenario_source": "template", "scenario_template": "spot"})
_gf_sc_none = _gf_Ledger()
_gf_scen.book_interval(_gf_sc_none, _FR_NOW, _gf_sc_cfg, {"baseline_kw": 2.0, "scenario_price": 1.0, "grid_fee": None}, 1.0, 1.0, True, utc_now=_FR_NOW)
_gf_sc_nan = _gf_Ledger()
_gf_scen.book_interval(_gf_sc_nan, _FR_NOW, _gf_sc_cfg, {"baseline_kw": 2.0, "scenario_price": 1.0, "grid_fee": float("nan")}, 1.0, 1.0, True, utc_now=_FR_NOW)
_gf_sc_abs = _gf_Ledger()
_gf_scen.book_interval(_gf_sc_abs, _FR_NOW, _gf_sc_cfg, {"baseline_kw": 2.0, "scenario_price": 1.0}, 1.0, 1.0, True, utc_now=_FR_NOW)
_gf_sc_meta_none = _gf_sc_none.months.get("2026-06", {}).get("meta", {})
_gf_sc_meta_nan = _gf_sc_nan.months.get("2026-06", {}).get("meta", {})
_gf_sc_meta_abs = _gf_sc_abs.months.get("2026-06", {}).get("meta", {})
R.check(
    "MODE_ENTITY fee unavailable/stale returns None for fee, price, and view; _input_health tracks the slot; "
    "rules mode and live 0.40 remain finite",
    _gf_fee_live == 0.40 and _gf_price_live == 1.40 and _gf_view_live["current_grid_fee"] == 0.4
    and _gf_fee_unav is None and _gf_fee_stale is None
    and _gf_price_unav is None and _gf_view_unav["current_grid_fee"] is None
    and _gf_rules._current_grid_fee(_FR_NOW) == 0.0
    and _in_const.CONF_GRID_FEE_ENTITY in _gf_unav._input_health.readings
    and "grid_fee" not in _gf_m_unav and "savings_baseline" not in _gf_m_unav
    and _gf_m_live.get("grid_fee", {}).get("sek") == 0.8,
    f"live={_gf_fee_live}, unav={_gf_fee_unav}, stale={_gf_fee_stale}, view_unav={_gf_view_unav['current_grid_fee']!r}, "
    f"m_unav={list(_gf_m_unav)}, m_live_fee={_gf_m_live.get('grid_fee')}",
)
R.check(
    "ledger and scenario_savings refuse explicit None/NaN grid_fee before booking (incl. SCENARIO_HOURS_META), "
    "while absent grid_fee defaults to 0.0",
    not _gf_s_none and not _gf_s_nan and _gf_s_abs
    and "savings_baseline" not in _gf_l_none.months.get("2026-06", {}).get("lines", {})
    and "savings_baseline" not in _gf_l_nan.months.get("2026-06", {}).get("lines", {})
    and "savings_baseline" in _gf_l_abs.months.get("2026-06", {}).get("lines", {})
    and _gf_scen.SCENARIO_BASELINE_LINE not in _gf_sc_none.months.get("2026-06", {}).get("lines", {})
    and _gf_scen.SCENARIO_HOURS_META not in _gf_sc_meta_none
    and _gf_scen.SCENARIO_BASELINE_LINE not in _gf_sc_nan.months.get("2026-06", {}).get("lines", {})
    and _gf_scen.SCENARIO_HOURS_META not in _gf_sc_meta_nan
    and _gf_scen.SCENARIO_BASELINE_LINE in _gf_sc_abs.months.get("2026-06", {}).get("lines", {})
    and _gf_scen.SCENARIO_HOURS_META in _gf_sc_meta_abs,
    f"ledger=({_gf_s_none},{_gf_s_nan},{_gf_s_abs}), sc_meta_none={list(_gf_sc_meta_none)}, sc_meta_abs={list(_gf_sc_meta_abs)}",
)

# --- #4488: freq_control.resolve_reading and coordinator._freq_entity_reading go through InputReader
from heatpump_optimizer import freq_control as _fc_mod  # noqa: E402

_fc_num_stale = FakeState("40.0", attributes={"min": 20.0, "max": 90.0},
                          last_updated=minutes_ago(120, _FR_NOW), last_reported=minutes_ago(90, _FR_NOW))
_fc_sen_stale = FakeState("55.0", last_updated=minutes_ago(120, _FR_NOW), last_reported=minutes_ago(90, _FR_NOW))
_fc_sen_fresh = FakeState("55.0", last_updated=minutes_ago(10, _FR_NOW), last_reported=minutes_ago(1, _FR_NOW))
_fc_sen_fut = FakeState("55.0", last_updated=_FR_NOW + _sl_td(minutes=10))
_fc_h_stale = FakeHass({"number.hz": _fc_num_stale, "sensor.hz": _fc_sen_stale})
_fc_h_fresh = FakeHass({"number.hz": _fc_num_stale, "sensor.hz": _fc_sen_fresh})
_fc_h_fut = FakeHass({"number.hz": _fc_num_stale, "sensor.hz": _fc_sen_fut})
_ep_dt.freeze(_FR_NOW)
try:
    _fc_c_stale = _SlCoord(_fc_h_stale, _SlEntry(data={
        "tibber_token": "x", _in_const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz",
        _in_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz",
    }))._freq_entity_reading()
    _fc_c_fresh = _SlCoord(_fc_h_fresh, _SlEntry(data={
        "tibber_token": "x", _in_const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz",
        _in_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz",
    }))._freq_entity_reading()
    _fc_c_fut = _SlCoord(_fc_h_fut, _SlEntry(data={
        "tibber_token": "x", _in_const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz",
        _in_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz",
    }))._freq_entity_reading()
    _fc_c_num_stale = _SlCoord(_fc_h_stale, _SlEntry(data={
        "tibber_token": "x", _in_const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz",
    }))._freq_entity_reading()
finally:
    _ep_dt.freeze(None)
R.check(
    "stale and future compressor freq readings yield None while preserving the number entity's range; fresh sensor reports",
    _fc_c_stale == (None, 20.0, 90.0, "number")
    and _fc_c_fresh == (55.0, 20.0, 90.0, "number")
    and _fc_c_fut == (None, 20.0, 90.0, "number")
    and _fc_c_num_stale == (None, 20.0, 90.0, "number")
    and _fc_mod.resolve_reading("number.gone", None, _fc_h_fresh.states.get, 20.0, 90.0, _InReader(_fc_h_fresh, {})) == (None, 0.0, 0.0, "number"),
    f"stale={_fc_c_stale}, fresh={_fc_c_fresh}, fut={_fc_c_fut}, num_stale={_fc_c_num_stale}",
)

# --- #4490: quiet_windows and running_signal gate meter and freq reads via InputReader
from heatpump_optimizer import quiet_windows as _qw_mod  # noqa: E402
from heatpump_optimizer import running_signal as _rs_mod  # noqa: E402
from heatpump_optimizer import wear as _w_mod  # noqa: E402

_qw_p_stale = FakeState("1.2", last_updated=minutes_ago(360, _FR_NOW), last_reported=minutes_ago(180, _FR_NOW), unit="kW")
_qw_p_fresh = FakeState("1.2", last_updated=minutes_ago(360, _FR_NOW), last_reported=minutes_ago(2, _FR_NOW), unit="kW")
_qw_cfg = {
    _in_const.CONF_POWER_ENTITY: "sensor.hp_power",
    _in_const.CONF_QUIET_SILENT_WINDOWS: "00:00-23:59",
    _in_const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.silent",
}
_qw_on = {"switch.silent": FakeState("on", last_updated=minutes_ago(2, _FR_NOW))}
_qw_h_stale = FakeHass({"sensor.hp_power": _qw_p_stale, **_qw_on})
_qw_h_fresh = FakeHass({"sensor.hp_power": _qw_p_fresh, **_qw_on})
_qw_r_stale = _InReader(_qw_h_stale, _qw_cfg, now=lambda: _FR_NOW)
_qw_r_fresh = _InReader(_qw_h_fresh, _qw_cfg, now=lambda: _FR_NOW)
_ep_dt.freeze(_FR_NOW)
try:
    _qw_kw_s = _qw_mod._power_entity_kw("sensor.hp_power", _qw_h_stale.states.get, reader=_qw_r_stale)
    _qw_kw_f = _qw_mod._power_entity_kw("sensor.hp_power", _qw_h_fresh.states.get, reader=_qw_r_fresh)
    _qw_mc_s = _qw_mod.measured_ceiling_kw(_qw_cfg, _qw_h_stale.states.get, 5.0, reader=_qw_r_stale)
    _qw_mc_f = _qw_mod.measured_ceiling_kw(_qw_cfg, _qw_h_fresh.states.get, 5.0, reader=_qw_r_fresh)
    _qw_sc_s = _qw_mod.silent_cap_kw(_qw_cfg, _qw_h_stale.states.get, 5.0, reader=_qw_r_stale)
    _qw_sc_f = _qw_mod.silent_cap_kw(_qw_cfg, _qw_h_fresh.states.get, 5.0, reader=_qw_r_fresh)
    _qw_co_s = _qw_mod.compose(None, _qw_cfg, _qw_h_stale.states.get, _FR_NOW, 4, 0.25, 5.0, reader=_qw_r_stale)
    _qw_co_f = _qw_mod.compose(None, _qw_cfg, _qw_h_fresh.states.get, _FR_NOW, 4, 0.25, 5.0, reader=_qw_r_fresh)
    _qw_cs_s = _qw_mod.compose_with_silent(None, _qw_cfg, _qw_h_stale.states.get, _FR_NOW, 4, 0.25, 5.0, reader=_qw_r_stale)
    _qw_cs_f = _qw_mod.compose_with_silent(None, _qw_cfg, _qw_h_fresh.states.get, _FR_NOW, 4, 0.25, 5.0, reader=_qw_r_fresh)
    _rs_s_fn = _rs_mod.source(_qw_h_stale, _gf_EC.from_mapping(_qw_cfg), lambda: 0.5, lambda kw: False)[1]
    _rs_f_fn = _rs_mod.source(_qw_h_fresh, _gf_EC.from_mapping(_qw_cfg), lambda: 0.5, lambda kw: False)[1]
    _rs_s_cls = _w_mod.compressor_running(*_rs_s_fn())
    _rs_f_cls = _w_mod.compressor_running(*_rs_f_fn())
finally:
    _ep_dt.freeze(None)
R.check(
    "quiet_windows (all 5 helpers) and running_signal refuse a 180 min stale polled meter and keep a 2 min fresh meter",
    _qw_kw_s is None and _qw_mc_s is None and _qw_sc_s is None and _qw_co_s.caps is None and _qw_cs_s.caps is None
    and _rs_s_cls is None
    and _qw_kw_f == 1.2 and _qw_mc_f == 1.2 and _qw_sc_f == 3.0
    and _qw_co_f.caps is not None and float(_qw_co_f.caps[0]) == 3.0
    and _qw_cs_f.caps is not None and float(_qw_cs_f.caps[0]) == 3.0
    and _rs_f_cls is True,
    f"stale=({_qw_kw_s},{_qw_mc_s},{_qw_sc_s},{_rs_s_cls}), fresh=({_qw_kw_f},{_qw_mc_f},{_qw_sc_f},{_rs_f_cls})",
)

# --- #4490: the scheduled solve and the what-if solve cap a silent step on a live meter only
from types import SimpleNamespace as _qs_NS  # noqa: E402

_qs_hz = _qs_NS(prices=np.ones(4), outdoor_temps=np.zeros(4), humidity=np.full(4, 80.0), series=lambda *a, **k: None)
_qs_got = {}
_ep_dt.freeze(_FR_NOW)
try:
    for _qs_age, _qs_state in (("stale", _qw_p_stale), ("fresh", _qw_p_fresh)):
        _qs_c = _SlCoord(FakeHass({"sensor.hp_power": _qs_state, **_qw_on}), _SlEntry(data={
            "tibber_token": "x", "max_electrical_power": 5.0, **_qw_cfg}))
        _qs_rec = _qs_c._solve_record(_FR_NOW, _qs_hz)
        _qs_cfg, _qs_params, _qs_st = _qs_c._solve_hubs(4, banded=False)
        _qs_what = _qs_c._whatif_solve({}, _qs_cfg, _qs_params, _qs_st, _qs_hz, _FR_NOW, False, _nh_cm._capture_whatif(_qs_c, _qs_hz))[1]
        _qs_got[_qs_age] = [None if x.limits.power_caps_extra is None else float(x.limits.power_caps_extra[0])
                            for x in (_qs_rec.inputs, _qs_what)]
finally:
    _ep_dt.freeze(None)
R.check(
    "a 180 min stale meter caps neither solve and a 2 min one caps both at the silent floor",
    _qs_got == {"stale": [None, None], "fresh": [3.0, 3.0]}, f"{_qs_got}",
)

# --- #4494: _update_current_state records external-heat slots in _input_health and _input_returns
_rw_cfg = {
    "tibber_token": "x", "weather_entity": "weather.home",
    _in_const.CONF_SOLAR_RADIATION_ENTITY: "sensor.ghi",
    _in_const.CONF_ROOM_SOURCE_A_KIND: "air-to-air",
    _in_const.CONF_ROOM_SOURCE_A_POWER_ENTITY: "sensor.rs_p",
    _in_const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve",
    _in_const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
    _in_const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.disinfect",
    _in_const.CONF_EXTERNAL_HEAT_ENTITY: "binary_sensor.ext",
}
_rw_states = {
    "sensor.ghi": FakeState("unavailable", unit="W/m²"),
    "sensor.rs_p": FakeState("unavailable", unit="kW"),
    "sensor.valve": FakeState("unavailable", unit="°C"),
    "sensor.wood_top": FakeState("unavailable", unit="°C"),
    "switch.disinfect": FakeState("off"),
    "binary_sensor.ext": FakeState("off"),
}
_ep_dt.freeze(_FR_NOW)
try:
    _rw_coord = _SlCoord(FakeHass(_rw_states), _SlEntry(data=_rw_cfg))
    _sl_asyncio.run(_rw_coord._update_current_state())
    _rw_health_keys = set(_rw_coord._input_health.readings)
    _rw_watched = set(_rw_coord._input_returns._entities)
finally:
    _ep_dt.freeze(None)
_rw_expected = {
    _in_const.CONF_SOLAR_RADIATION_ENTITY,
    _in_const.CONF_ROOM_SOURCE_A_POWER_ENTITY,
    _in_const.CONF_VALVE_OUTLET_TEMP_ENTITY,
    _in_const.CONF_WOOD_TANK_TOP_ENTITY,
    _in_const.CONF_DHW_DISINFECTION_SWITCH_ENTITY,
    _in_const.CONF_EXTERNAL_HEAT_ENTITY,
}
R.check(
    "_update_current_state passes reader to _update_external_heat_detection before storing _input_health and arming _input_returns",
    _rw_expected <= _rw_health_keys
    and {"sensor.ghi", "sensor.rs_p", "sensor.valve", "sensor.wood_top"} <= _rw_watched,
    f"missing_health={sorted(_rw_expected - _rw_health_keys)}, watched={sorted(_rw_watched)}",
)

# --- D12 matrix: every group input lost, live and unconfigured, on each supported setup
# The reads sit at the input boundary, above the plant: each setup owes the same
# missing-value contract. Null control: a setup naming none of the keys keeps its numbers.
from heatpump_optimizer import coordinator as _sm_mod  # noqa: E402

_SM_DHW = {_in_const.CONF_DHW_ENABLED: True}
_SM_SETUPS = {
    "no DHW, one zone": {},
    "separate tanks, one zone": {**_SM_DHW, _in_const.CONF_BUFFER_TANK_VOLUME: 300.0},
    "separate tanks, two zones": {**_SM_DHW, _in_const.CONF_BUFFER_TANK_VOLUME: 300.0, _in_const.CONF_TWO_ZONE_MODE: "on"},
    "combi tank": {**_SM_DHW, _in_const.CONF_COMBI_STORE: _in_const.COMBI_STORE_LAYERED},
    "hybrid": {**_SM_DHW, _in_const.CONF_HYBRID_SOURCE_ENABLED: True, _in_const.CONF_HYBRID_SOURCE_COST: 0.9},
    "several rooms": {_in_const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.r1", "sensor.r2"]},
}
_SM_KEYS = {
    _in_const.CONF_SOLAR_RADIATION_ENTITY: ("sensor.sm_ghi", "300", "W/m²"),
    _in_const.CONF_GRID_FEE_ENTITY: ("sensor.sm_fee", "0.40", "SEK/kWh"),
    _in_const.CONF_PV_EXPORT_PRICE_ENTITY: ("sensor.sm_exp", "0.83", "SEK/kWh"),
    _in_const.CONF_DHW_INLET_ENTITY: ("sensor.sm_inlet", "4.0", "°C"),
    _in_const.CONF_COMPRESSOR_FREQ_SENSOR: ("sensor.sm_hz", "55", "Hz"),
}


def _sm_cell(setup, mode):
    """The published, consumed and booked values of one setup with the group's inputs in ``mode``."""
    keys = {} if mode == "unset" else {k: e for k, (e, _v, _u) in _SM_KEYS.items()}
    fee = {} if mode == "unset" else {"grid_fee_mode": "entity"}
    states = {
        "sensor.r1": FakeState("20.0", last_updated=_FR_NOW, unit="°C"),
        "sensor.r2": FakeState("21.0", last_updated=_FR_NOW, unit="°C"),
        **{e: FakeState("unavailable", unit=u) if mode == "lost" else FakeState(v, last_updated=_FR_NOW, unit=u)
           for e, v, u in _SM_KEYS.values()},
    }
    c = _SlCoord(FakeHass(states), _SlEntry(data={
        "tibber_token": "x", "weather_entity": "weather.home", "pv_export_price": 0.10, **fee, **keys, **setup}))
    c._price_feed.rows = [{"starts_at": _FR_NOW.isoformat(), "total": 1.0}]
    _sl_asyncio.run(c._update_current_state())
    data = c._build_data_dict()
    booked = data["current_grid_fee"]
    c._accumulate_energy(_gf_Sample(when=_FR_NOW, actual_power_kw=1.0), 2.0, {
        "when": _FR_NOW, "baseline_kw": 2.0, "price": c._get_current_price(), "spot_price": 1.0,
        "grid_fee": booked, "power": 1.0})
    lines = c._ledger.months.get("2026-06", {}).get("lines", {})
    seasonal = c._thermal_params.seasonal_inlet_temp(_FR_NOW.timetuple().tm_yday)
    inlet = _sm_mod._live_sensor_fields(c.hass, c._ctx._config, c._thermal_params, _FR_NOW)["dhw_inlet_current"]
    return (data["solar_radiation"], booked, c._get_current_price(), c._pv_export_price(),
            "seasonal" if inlet == seasonal else inlet, c._freq_entity_reading()[0], "savings_actual" in lines, "grid_fee" in lines)


_ep_dt.freeze(_FR_NOW)
try:
    _sm_got = {(name, mode): _sm_cell(setup, mode) for name, setup in _SM_SETUPS.items() for mode in ("lost", "live", "unset")}
finally:
    _ep_dt.freeze(None)
_SM_WANT = {
    "lost": (None, None, None, 0.10, "seasonal", None, False, False),
    "live": (300.0, 0.4, 1.4, 0.83, 4.0, 55.0, True, True),
    "unset": (0.0, 0.0, 1.0, 0.10, "seasonal", None, True, False),
}
for _sm_name in _SM_SETUPS:
    _sm_bad = {m: _sm_got[_sm_name, m] for m, want in _SM_WANT.items() if _sm_got[_sm_name, m] != want}
    R.check(f"{_sm_name}: lost inputs read missing, live ones read, unset ones keep their numbers", not _sm_bad, f"{_sm_bad}")


R.section("R12-SEAM-learners-sysid: room history report caching and zero rooms (#4360, #4558)")
import asyncio as _r12rh_aio  # noqa: E402
import json as _r12rh_json  # noqa: E402
from datetime import datetime as _r12rh_dt, timedelta as _r12rh_td, timezone as _r12rh_tz  # noqa: E402
from unittest import mock as _r12rh_mock  # noqa: E402
from homeassistant.helpers import storage as _r12rh_storage  # noqa: E402
from heatpump_optimizer import room_history as _r12rh  # noqa: E402
from heatpump_optimizer import room_record as _r12rr  # noqa: E402
from heatpump_optimizer.rooms import RoomReading as _R12RhReading  # noqa: E402

_R12RH_T0 = _r12rh_dt(2026, 1, 5, tzinfo=_r12rh_tz.utc)
_R12RH_M0 = int(_R12RH_T0.timestamp()) // 60


class _R12RhOwner:
    def __init__(self, entry_id):
        self.hass = FakeHass({})
        self.entry = type("E", (), {"entry_id": entry_id, "async_on_unload": lambda self, func: None})()


async def _r12rh_off_loop(history):
    return _r12rr.identifiability_report(history)


def _r12rh_house():
    return _r12rh.House(-2.0, 30.0, 2.0, True)


def _r12rh_seed_doc():
    history, period = _r12rh.History(), None
    for m in range(0, 181, 10):
        period, _ = _r12rh.note(
            history, period, _R12RH_M0 + m,
            [_R12RhReading("climate.a", 20.0, 21.0, m % 20 == 0, "heat"),
             _R12RhReading("climate.b", 19.0, 20.0, True, "heat")],
            _r12rh_house(),
        )
    return _r12rh.stored(history)


_r12rh_doc = _r12rh_seed_doc()
_r12rh_bad = {
    **_r12rh_doc,
    "rooms": {
        **_r12rh_doc["rooms"],
        "climate.a": {**_r12rh_doc["rooms"]["climate.a"], "t": "9999," + _r12rh_doc["rooms"]["climate.a"]["t"].split(",", 1)[1]},
    },
}


def _r12rh_zero_room_report(owner, raw=None):
    """report_of after one cycle on a loaded record that holds no room ring yet."""
    if raw is not None:
        _r12rh_storage._DISK[f"heatpump_optimizer_{owner.entry.entry_id}_room_history"] = _r12rh_json.dumps(raw)

    async def _run():
        await _r12rr.async_note_cycle(owner, _R12RH_T0 + _r12rh_td(minutes=30 * 2000), [_R12RhReading("sensor.a", 20.0)], _r12rh_house())
        await _r12rr.async_refresh_report(owner, _r12rh_off_loop)

    _r12rh_aio.run(_run())
    try:
        rep = _r12rr.report_of(owner)
    except Exception as err:  # noqa: BLE001 - the defect raised here (#4360)
        return f"raised {type(err).__name__}: {err}"
    return rep and (rep["rooms"], _r12rh.separable_count({"rooms": {}}))


# #4360: a fresh record (no row closed yet) and a stored ring whose every room loaded() drops
# both hold zero rooms; the report reads no room, never a reshape error. Null control: the
# same stored ring healthy loads its rooms.
_r12rh_zero_fresh = _r12rh_zero_room_report(_R12RhOwner("r12rh_zero_fresh"))
_r12rh_zero_dropped = _r12rh_zero_room_report(_R12RhOwner("r12rh_zero_dropped"), _r12rh_bad | {"rooms": {"climate.a": _r12rh_bad["rooms"]["climate.a"]}})
_r12rh_zero_null = _r12rh_zero_room_report(_R12RhOwner("r12rh_zero_null"), _r12rh_doc)
R.check(
    "#4360: report_of on a loaded record holding zero rooms (a fresh install's first cycle; a stored "
    "ring whose every room is dropped on load) reports no room, never raises; null control, the healthy "
    "stored ring reports its rooms",
    _r12rh_zero_fresh == ({}, 0) and _r12rh_zero_dropped == ({}, 0)
    and isinstance(_r12rh_zero_null, tuple) and set(_r12rh_zero_null[0]) == {"climate.a", "climate.b"},
    f"fresh {_r12rh_zero_fresh}; dropped {_r12rh_zero_dropped}; healthy {_r12rh_zero_null}",
)
try:
    _r12rh_zero_r = _r12rh.correlations({}).shape
except Exception as _r12rh_err:  # noqa: BLE001 - the defect raised here (#4360)
    _r12rh_zero_r = f"raised {type(_r12rh_err).__name__}"
R.check("#4360: the pairwise correlation matrix of zero rooms is 0 x 0", _r12rh_zero_r == (0, 0), f"{_r12rh_zero_r}")
# #4558: report_of reads the cached report only and never calls identifiability_report on the loop.
_r12rh_noc_owner = _R12RhOwner("r12rh_noc")
_r12rh_aio.run(_r12rr.async_note_cycle(_r12rh_noc_owner, _R12RH_T0, [_R12RhReading("sensor.a", 20.0)], _r12rh_house()))
with _r12rh_mock.patch.object(_r12rr, "identifiability_report", side_effect=AssertionError("must not run on loop")):
    _r12rh_noc_before = _r12rr.report_of(_r12rh_noc_owner)
_r12rh_aio.run(_r12rr.async_refresh_report(_r12rh_noc_owner, _r12rh_off_loop))
with _r12rh_mock.patch.object(_r12rr, "identifiability_report", side_effect=AssertionError("must not run on loop")):
    _r12rh_noc_after = _r12rr.report_of(_r12rh_noc_owner)
R.check(
    "#4558: report_of never calls identifiability_report synchronously (None until async_refresh_report runs, cached dict after)",
    _r12rh_noc_before is None and isinstance(_r12rh_noc_after, dict),
    f"before={_r12rh_noc_before!r} after={type(_r12rh_noc_after).__name__}",
)

R.section("#4647 D2-k1-1: unplanned DHW charge scales by store capacity with a sensor-noise floor")
_u4647_a = heat_energy.Attribution(2.0, 0.0, False)
_u4647_cases = {
    "no_cap_sub1": heat_energy.unplanned_charge(_u4647_a, 0.7),
    "no_cap_over1": heat_energy.unplanned_charge(_u4647_a, 1.1),
    "200l_sub1": heat_energy.unplanned_charge(_u4647_a, 0.9, 0.232),
    "200l_over1": heat_energy.unplanned_charge(_u4647_a, 1.05, 0.232),
    "500l_035": heat_energy.unplanned_charge(_u4647_a, 0.35, 0.580),
    "500l_060": heat_energy.unplanned_charge(_u4647_a, 0.60, 0.580),
    "1500l_025_noise": heat_energy.unplanned_charge(_u4647_a, 0.25, 1.740),
    "1500l_031_charge": heat_energy.unplanned_charge(_u4647_a, 0.31, 1.740),
    "1500l_061_charge": heat_energy.unplanned_charge(_u4647_a, 0.61, 1.740),
    "1500l_observed": heat_energy.unplanned_charge(heat_energy.Attribution(2.0, 0.0, True), 0.61, 1.740),
    "1500l_planned_dhw": heat_energy.unplanned_charge(heat_energy.Attribution(2.0, 0.5, False), 0.61, 1.740),
    "150l_090": heat_energy.unplanned_charge(_u4647_a, 0.90, 0.174),
    "zero_cap_060": heat_energy.unplanned_charge(_u4647_a, 0.60, 0.0),
}
R.check(
    "unplanned_charge keeps 1.0 K on the 200 L reference tank, smaller stores and unset capacity, "
    "scales down by energy on 500 L (0.40 K) and 1500 L (clamped at 0.30 K noise floor), and ignores "
    "observed or DHW-planned intervals",
    _u4647_cases == {
        "no_cap_sub1": False, "no_cap_over1": True,
        "200l_sub1": False, "200l_over1": True,
        "500l_035": False, "500l_060": True,
        "1500l_025_noise": False, "1500l_031_charge": True, "1500l_061_charge": True,
        "1500l_observed": False, "1500l_planned_dhw": False,
        "150l_090": False, "zero_cap_060": False,
    },
    f"{_u4647_cases}",
)
# Coordinator slab split reads the live store capacity even without observe_cycle having run.
_u4647_c = _t2_coord(
    dhw_enabled=True, dhw_tank_volume=1500.0, dhw_temp_entity="sensor.dhw",
    mixing_valve_mode="manual", buffer_tank_volume=1500.0, buffer_max_temperature=70.0,
    combi_store="layered", dhw_combi_tank_type="external_station",
    topology_layout="valve_upper_direct_slab",
)
_u4647_c._current_action = {"power": 1.0, "dhw_power": 0.0}
_u4647_m = heat_energy.meter_of(_u4647_c)
_u4647_m.tank_c = (50.0, 50.61)
from heatpump_optimizer import coordinator as _us_cm  # noqa: E402
learners_of(_u4647_c).flow_bias.observe_temps(45.0, heat_output_kw=6.0)
_u4647_cap = _u4647_c._thermal_model.params.dhw_store.capacity_kwh_per_c
R.check(
    "slab_space_split and _interval_measured_heat_kw refuse a 0.61 K rise on a 1500 L combi store (1.06 kWh) "
    "and serve a 0.25 K wobble",
    _u4647_m.slab_space_split((1.0, 0.0), True, False, _u4647_cap).served is False
    and _u4647_m.slab_space_split((1.0, 0.0), True, False, 0.232).served is True
    and learners_of(_u4647_c).measured_heat_kw() is None,
    f"cap={_u4647_cap:.3f}",
)

# The threshold itself is not a charge (strictly above it), unscaled and scaled.
_u4647_edge = {}
for _u4647_k, _u4647_v in (("default", None), ("scaled", 0.580)):
    _u4647_t = heat_energy.unplanned_charge_rise_k(_u4647_v)
    _u4647_edge[_u4647_k] = (
        _u4647_t,
        heat_energy.unplanned_charge(_u4647_a, _u4647_t, _u4647_v),
        heat_energy.unplanned_charge(_u4647_a, float(np.nextafter(_u4647_t, np.inf)), _u4647_v),
    )
R.check(
    "unplanned_charge: a rise exactly at unplanned_charge_rise_k is no charge; the next float up is one",
    _u4647_edge["scaled"][0] < _u4647_edge["default"][0]
    and all(v[1:] == (False, True) for v in _u4647_edge.values()),
    f"{_u4647_edge}",
)


def _u4647_alone(plan_split, rise_k=None):
    """``served_space_alone`` on a fresh meter (no dwell: the plan split attributes), tank seen if ``rise_k``."""
    m = heat_energy.HeatEnergyMeter()
    if rise_k is not None:
        m.tank_c = (0.0, rise_k)
    return m.served_space_alone(plan_split)


_u4647_served = {
    "space only": _u4647_alone((1.0, 0.0)),
    "space and dhw": _u4647_alone((1.0, 0.5)),
    "no space, no dhw": _u4647_alone((0.0, 0.0)),
    "space, unplanned rise": _u4647_alone((1.0, 0.0), 2.0 * heat_energy.unplanned_charge_rise_k()),
}
R.check(
    "served_space_alone: space with dhw 0.0 alone is True; dhw beside space, no space at all, "
    "or a seen unplanned tank rise is False",
    _u4647_served == {
        "space only": True, "space and dhw": False, "no space, no dhw": False, "space, unplanned rise": False,
    },
    f"{_u4647_served}",
)

R.section("#4434 D17-k1-B2: booster switch-ons between coordinator cycles book hot-water rescues")
from heatpump_optimizer import pump_signals as _b_ps  # noqa: E402

_B_ENTITY = "binary_sensor.tank_booster"


def _b_fire(hass, entity, old, new):
    for eids, fn in list(getattr(hass, "state_listeners", [])):
        if entity in eids:
            fn(SimpleNamespace(data={
                "entity_id": entity,
                "old_state": None if old is None else FakeState(old),
                "new_state": None if new is None else FakeState(new),
            }))


def _b_run():
    c = _t2_coord(dhw_tank_volume=200.0, dhw_temp_entity="sensor.tank",
                  heat_pump_dhw_booster_entity=_B_ENTITY, immersion_feedback_enabled=True)
    # Three short off->on->off runs between cycles, plus ignored transitions (startup/unavailable/attribute).
    _b_fire(c.hass, _B_ENTITY, None, "on")
    _b_fire(c.hass, _B_ENTITY, "unavailable", "on")
    _b_fire(c.hass, _B_ENTITY, "unknown", "on")
    _b_fire(c.hass, _B_ENTITY, "on", "on")
    for _ in range(3):
        _b_fire(c.hass, _B_ENTITY, "off", "on")
        _b_fire(c.hass, _B_ENTITY, "on", "off")
    between = len(c._immersion.events)
    # Spanning run: off->on fired by listener, then cycle sees dhw_booster_started=True; still books 1.
    _b_fire(c.hass, _B_ENTITY, "off", "on")
    c._measured_power = 0.0
    c._current_action = {"power": 0.0}
    c._pump_signals = _b_ps.PumpSignals(electric_heat=_b_ps.PumpElectricHeat(dhw_booster=True, dhw_booster_started=True))
    c._detect_immersion()
    after_span = len(c._immersion.events) - between
    # Missed-event fallback: on->off clears the listener latch, then cycle rising edge still books 1.
    _b_fire(c.hass, _B_ENTITY, "on", "off")
    c._detect_immersion()
    after_fallback = len(c._immersion.events) - between - after_span
    # Missed off event: the listener books a run and its off never arrives; a cycle that reads the
    # booster off clears the latch, so the next run, seen by the cycle alone, books 1.
    _b_fire(c.hass, _B_ENTITY, "off", "on")
    _b_on = c._pump_signals
    c._pump_signals = _b_ps.PumpSignals(electric_heat=_b_ps.PumpElectricHeat(dhw_booster=False))
    c._detect_immersion()
    before_unseen = len(c._immersion.events)
    c._pump_signals = _b_on
    c._detect_immersion()
    after_missed_off = len(c._immersion.events) - before_unseen
    # Release unsubscribes so a later transition books nothing.
    c._release_registrations()
    before_release = len(c._immersion.events)
    _b_fire(c.hass, _B_ENTITY, "off", "on")
    after_release = len(c._immersion.events) - before_release
    # Null control: no booster configured registers no booster listener.
    c0 = _t2_coord(dhw_tank_volume=200.0)
    unwatched = [e for e, _ in getattr(c0.hass, "state_listeners", []) if _B_ENTITY in e]
    return between, after_span, after_fallback, after_missed_off, after_release, unwatched


_b_got = _b_run()
R.check(
    "three booster switch-ons between cycles book 3 rescues (ignoring None/unavailable/unknown/on->on), "
    "a spanning run books 1 (no double count), a missed event falls back to the cycle edge, a missed off event "
    "is cleared by a cycle reading the booster off, release stops listening, and no slot registers none",
    _b_got == (3, 1, 1, 1, 0, []),
    f"{_b_got}",
)
R.check(
    "booster_rising_edge helper accepts only a legible False -> True transition",
    _b_ps.booster_rising_edge("off", "on") is True
    and _b_ps.booster_rising_edge(None, "on") is False
    and _b_ps.booster_rising_edge("unavailable", "on") is False
    and _b_ps.booster_rising_edge("on", "on") is False
    and _b_ps.booster_rising_edge("on", "off") is False,
)


class _B_Entry:
    """A weak-referenceable stand-in for a config entry."""


def _b_detach():
    entry, calls = _B_Entry(), []
    try:
        _b_ps.detach_booster(entry)  # never watched
        _b_ps.watch_booster(entry, None, _B_ENTITY, lambda *a: lambda: calls.append(1), None, None)
        _b_ps.detach_booster(entry)
        _b_ps.detach_booster(entry)
    except Exception as err:  # noqa: BLE001 - reported by the check
        return f"raised {type(err).__name__}: {err}"
    return len(calls)


_b_detached = _b_detach()
R.check(
    "detach_booster: a never-watched entry is a no-op; detaching a watched one twice unsubscribes once",
    _b_detached == 1,
    f"{_b_detached}",
)

R.section("#4587: a counter span whose counter stepped inside an unseen mode excursion")
from heatpump_optimizer.accuracy import COP_REFUSED_BLENDED as _US_BLENDED, COP_REFUSED_SPAN_OPEN as _US_OPEN  # noqa: E402

_US_T0 = datetime(2026, 2, 1, 12, 0, tzinfo=timezone.utc)
_US_CLEAN = {"house": True, "lower": True, "cop": True}


def _us_spans(moved, charge_kwh=4.0, gap_kwh=1.5, live=True, served=False):
    m, heat, elec, out = heat_energy.HeatEnergyMeter(), 100.0, 50.0, []
    for i in range(7):
        at = _US_T0 + timedelta(minutes=30 * i)
        heat += 0.0 if i == 0 else (gap_kwh + charge_kwh if i == 3 else 1.5)
        elec += 0.0 if i == 0 else (0.5 + charge_kwh / 3.0 if i == 3 else 0.5)
        duty, minute = pump_mode.MODE_HEAT, -180 if not moved or i < 3 else 83
        if moved == "seen" and i >= 3:
            duty, minute = (pump_mode.MODE_DHW, 68) if i == 3 else (pump_mode.MODE_HEAT, 95)
        changed = _US_T0 + timedelta(minutes=minute)
        if served:
            m.observe_mode(at, None, False, None, "space", changed)
        else:
            m.observe_mode(at, duty, live or i != 3, changed)
        m.observe_counters(at, heat, elec, configured=True, cadence_h=0.5, bounds_h=(0.5, 1.2), max_heat_kw=30.0)
        close = heat_energy.close_span(m, _US_CLEAN, (3.0, 0.0), "s", at, 3.0, "u", lambda *a: "iv", "b")
        out += [close] if close is not heat_energy.NO_SPAN else []
    return [(c.space_kw, c.house, c.lower, c.cop, c.refusal) for c in out]


_US_WHOLE = (3.0, True, True, True, None)
_us = {k: _us_spans(*k) for k in (
    (True,), (True, 0.0, 0.0), (False, 0.0), (True, 0.0), (False, 0.0, 1.5, False), ("seen",),
    (True, 4.0, 1.5, True, True), (False, 4.0, 1.5, True, True))}
R.check(
    "a span whose counter stepped inside an unseen excursion reads no space figure and refuses its COP "
    "as a duty mix, where the whole-unit rule read a 4 kWh charge as 7 kW of space heat; the spans either "
    "side read 3 kW, and the actual-duty role's reading refuses alike",
    _us[(True,)] == [_US_WHOLE, (None, False, False, True, "b"), _US_WHOLE]
    and _us[(True, 0.0)][1][:2] == (None, False)
    and _us[(True, 4.0, 1.5, True, True)] == _us[(True,)],
    f"{_us}",
)
R.check(
    "null controls: last_changed unmoved, the counter flat through the excursion, and a read not live "
    "with no excursion each keep the whole-unit rule; a charge the mode read saw is subtracted by the "
    "dwell shares of its own steps",
    _us[(False, 0.0)] == [_US_WHOLE] * 3
    and _us[(True, 0.0, 0.0)][1] == (1.5, True, True, True, None)
    and _us[(False, 0.0, 1.5, False)] == [_US_WHOLE] * 3
    and abs(_us[("seen",)][1][0] - (7.0 - 5.5 * 22 / 30 - 1.5 * 5 / 30)) < 1e-9
    and _us[("seen",)][1][1:] == (True, True, True, None)
    and _us[(False, 4.0, 1.5, True, True)][1][4] is None,
    f"{_us}",
)


def _us_cop(minutes):
    c = _t2_coord(heat_pump_power_entity="sensor.hp_power", heat_pump_energy_entity="sensor.e",
                  heat_pump_heat_energy_entity="sensor.he")
    c._current_state.outdoor_temperature = 8.0
    c._current_action = {"power": 2.0}
    c._measured_power = 2.0
    m, out = heat_energy.meter_of(c), []
    for i, minute in enumerate(minutes):
        at = _US_T0 + timedelta(hours=0.5 * i)
        m.observe_mode(at, pump_mode.MODE_HEAT, True, _US_T0 + timedelta(minutes=minute))
        m.observe_counters(at, 100.0 + 3.7 * i, 50.0 + 1.0 * i, configured=True, cadence_h=0.5,
                           bounds_h=(LEARNERS_CODE.HOUSE_LOSS_MIN_SAMPLE_HOURS, _us_cm.HOUSE_LOSS_MAX_SAMPLE_HOURS),
                           max_heat_kw=30.0)
        learners_of(c)._last_house_sample, learners_of(c)._last_house_sample_time = replace(c._current_state), at
        learners_of(c)._learn_cop()
        asyncio.run(learners_of(c)._async_learn_span({"cop": learners_of(c).measured_cop.refusal == _US_OPEN}))
        out.append(learners_of(c).measured_cop.refusal)
    return learners_of(c).cop_samples, out


_us_cop_runs = {k: _us_cop(k) for k in ((-180, 40, 40), (-180, -180, -180))}
R.check(
    "the coordinator refuses that span's COP as blended_duty and folds no sample (null control: the mode "
    "read unmoved folds one)",
    _us_cop_runs[(-180, 40, 40)] == (0, [_US_OPEN, _US_OPEN, _US_BLENDED])
    and _us_cop_runs[(-180, -180, -180)] == (1, [_US_OPEN, _US_OPEN, None]),
    f"{_us_cop_runs}",
)

R.section("#4496: an unreadable room history is read again, never saved over")
# A first read that raises leaves the room record unloaded, so the next cycle
# reads again and keeps the stored ring. The fault is raised above the store's
# own guard (which refuses the save independently), so this pins the loader alone.
import asyncio as _rf_aio  # noqa: E402
import json as _rf_json  # noqa: E402

from homeassistant.exceptions import HomeAssistantError as _RfHaError  # noqa: E402
from homeassistant.helpers import storage as _rf_storage  # noqa: E402
from heatpump_optimizer import room_history as _rf_rh  # noqa: E402
from heatpump_optimizer import room_record as _rf_rr  # noqa: E402
from heatpump_optimizer.rooms import RoomReading as _RfReading  # noqa: E402
from heatpump_optimizer.store import QuarantiningStore as _RfQStore  # noqa: E402

_RF_T0 = datetime(2026, 1, 5, tzinfo=timezone.utc)
_RF_M0 = int(_RF_T0.timestamp()) // 60
_rf_house = _rf_rh.House(-2.0, 30.0, 2.0, True)
_rf_two, _rf_period = _rf_rh.History(), None
for _rf_k in range(5):
    _rf_period, _ = _rf_rh.note(_rf_two, _rf_period, _RF_M0 + 30 * _rf_k, [_RfReading("climate.a", 20.0)], _rf_house)
_rf_storage._DISK["heatpump_optimizer_rf_fail_room_history"] = _rf_json.dumps(_rf_rh.stored(_rf_two))


class _RfOwner:
    hass = FakeHass({})
    entry = type("E", (), {"entry_id": "rf_fail", "async_on_unload": lambda self, func: None})()


_rf_owner = _RfOwner()
_rf_real_load, _rf_armed = _RfQStore.async_load, [True]


async def _rf_flaky(self):
    if _rf_armed and self._store_key.endswith("rf_fail_room_history"):
        _rf_armed.clear()
        raise _RfHaError("Error while loading: [Errno 5] Input/output error")
    return await _rf_real_load(self)


_RfQStore.async_load = _rf_flaky
try:
    _rf_aio.run(_rf_rr.async_note_cycle(_rf_owner, _RF_T0 + timedelta(days=1), [_RfReading("climate.a", 20.0)], _rf_house))
    _rf_after1 = _rf_rr.record_of(_rf_owner).loaded
    _rf_aio.run(_rf_rr.async_note_cycle(
        _rf_owner, _RF_T0 + timedelta(days=1, minutes=30), [_RfReading("climate.a", 20.0)], _rf_house))
finally:
    _RfQStore.async_load = _rf_real_load
R.check(
    "a first read that raised leaves the room record unloaded; the next cycle reads again and keeps the stored rows (#4496)",
    _rf_after1 is False and _rf_rr.record_of(_rf_owner).loaded
    and len(_rf_two.times) == 4
    and _rf_rr.record_of(_rf_owner).history.times[:len(_rf_two.times)] == _rf_two.times,
    f"loaded after the failed read={_rf_after1} rows={len(_rf_rr.record_of(_rf_owner).history.times)} "
    f"stored={len(_rf_two.times)}",
)
_rf_storage._DISK.pop("heatpump_optimizer_rf_fail_room_history", None)

R.section("#4482: room history rows a clock ahead stamped do not stop the record")
# Five half hours, the last two after the reading clock: the reached rows stay,
# the others go from every column, and the next closed half hour is recorded.
_ra_now = _RF_T0 + timedelta(hours=1, minutes=5)
_ra_left: dict = {}
for _ra_k, _ra_clock in (("ahead", _ra_now), ("control", _RF_T0 + timedelta(days=1))):
    _rf_storage._DISK["heatpump_optimizer_rf_fail_room_history"] = _rf_json.dumps(_rf_rh.stored(_rf_two))
    _ra_owner = _RfOwner()
    _rf_aio.run(_rf_rr.async_note_cycle(_ra_owner, _ra_clock, [_RfReading("climate.a", 20.0)], _rf_house))
    _ra_first = list(_rf_rr.record_of(_ra_owner).history.times)
    for _ra_later in (60, 90):
        _rf_aio.run(_rf_rr.async_note_cycle(
            _ra_owner, _ra_clock + timedelta(minutes=_ra_later), [_RfReading("climate.a", 20.0)], _rf_house))
    _ra_hist = _rf_rr.record_of(_ra_owner).history
    _ra_left[_ra_k] = (_ra_first, _ra_hist.times[len(_ra_first):], {
        len(col) for cols in (*_ra_hist.rooms.values(), _ra_hist.house) for col in cols.values()} == {len(_ra_hist.times)})
R.check(
    "#4482: rows ahead of the clock are dropped from every column, the reached ones stay, and recording goes on",
    _ra_left["ahead"][0] == _rf_two.times[:3] and _ra_left["ahead"][2]
    and _ra_left["ahead"][1][-1:] == [_RF_M0 + 120],
    repr(_ra_left["ahead"]),
)
_ra_ring = _rf_rh.loaded(_rf_rh.stored(_rf_two))
_ra_counts = (_rf_rh.drop_ahead(_ra_ring, _rf_two.times[2]), _rf_rh.drop_ahead(_ra_ring, _rf_two.times[2]))
R.check("#4482: a row at the clock is kept, the count of dropped rows is told, and a second pass drops none",
        _ra_counts == (len(_rf_two.times) - 3, 0) and _ra_ring.times == _rf_two.times[:3], repr(_ra_counts))
R.check(
    "#4482 (control): a ring the clock has reached loads whole",
    _ra_left["control"][0] == _rf_two.times and _ra_left["control"][2], repr(_ra_left["control"][0]),
)
_rf_storage._DISK.pop("heatpump_optimizer_rf_fail_room_history", None)

R.section("R12-SEAM-entry-config: one parse of a stored option, and a settings reset over every supported setup")
from heatpump_optimizer import away as _ec_away  # noqa: E402
from heatpump_optimizer.inputs import parse_bool as _away_parse_bool  # noqa: E402
_away_probes = ["on", "off", "ON", "Off", " on", "true", "false", "1", "0", "", "unknown", "unavailable", None]
_away_diff = [
    (p, _ec_away.interpret_presence(p, "input_boolean.away"), None if p is None else _away_parse_bool(p))
    for p in _away_probes
    if _ec_away.interpret_presence(p, "input_boolean.away") != (None if p is None else _away_parse_bool(p))
]
R.check(
    "input_boolean away polarity agrees with inputs.parse_bool (#4704)",
    not _away_diff,
    str(_away_diff),
)
from heatpump_optimizer import wood_fuel as _ec_wf  # noqa: E402
_EC_WOOD = {_in_const.CONF_WOOD_FURNACE_ENABLED: True, _in_const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.tank_top",
            _in_const.CONF_EXTERNAL_HEAT_ENABLED: True, _in_const.CONF_WOOD_TYPE: "birch",
            _in_const.CONF_WOOD_PACKING: next(iter(_ec_wf.WOOD_KWH_M3["birch"]))}
_ec_wd_bad = []
_EC_EFFS = (None, "", "abc", "12.5", float("nan"), float("inf"), True, 0, -3.0, 9.9, 10.0, 95.0, 95.1)
for _wsek, _wp in [(800.0, p) for p in _EC_EFFS] + [(p, 80.0) for p in (None, "abc", 0.0, -1.0, "750", float("nan"), float("inf"))]:
    _wc = {**_EC_WOOD, _in_const.CONF_WOOD_PRICE_SEK_M3: _wsek, _in_const.CONF_WOOD_FURNACE_EFFICIENCY: _wp}
    _wec = EntryConfig.from_mapping(_wc)
    _want = bool(_wec.wood_price_sek_m3 is not None and _wec.wood_price_sek_m3 > 0.0
                 and 10.0 <= _wec.wood_furnace_efficiency <= 95.0)
    _got = (
        _ec_wf.wood_fuel_ready(_wc),
        _ec_wf.build_wood_fuel_view(_wc, prices=[1.0], cops=[3.0], runs=[True], timestamps=[], forecast_kw=[])["sek_per_kwh"] is not None,
        _ec_wf._wood_override_fuel({}, _wc) is not None,
    )
    if _got != (_want, _want, _want):
        _ec_wd_bad.append((_wsek, _wp, _want, _got))
R.check(
    "all three wood price and efficiency readers agree with EntryConfig (#4710)",
    not _ec_wd_bad,
    str(_ec_wd_bad),
)

_ec_view = {name: _ec_wf.build_wood_fuel_view(cfg, prices=[1.0], cops=[3.0], runs=[True], timestamps=[], forecast_kw=[])["efficiency"]
            for name, cfg in {"no wood": {}, "a wood type, efficiency unset": {_in_const.CONF_WOOD_TYPE: "birch"},
                              "a wood type, 60": {_in_const.CONF_WOOD_TYPE: "birch", _in_const.CONF_WOOD_FURNACE_EFFICIENCY: 60.0}}.items()}
R.check(
    "the wood view publishes the efficiency it prices, and none on an install with no wood type (#4710)",
    _ec_view == {"no wood": None, "a wood type, efficiency unset": 75.0, "a wood type, 60": 60.0},
    str(_ec_view),
)
_ec_choices = {k: v for k, v in vars(EntryConfig.from_mapping({})).items() if k in (
    "pump_duty_mode", "scenario_source", "room_source_a_kind", "room_source_b_zone")}
_ec_choice_bad = [(k, probe) for k, default in _ec_choices.items() for probe in (["x", 1], {"d": 1}, "garbage", 7, None)
                  if getattr(EntryConfig.from_mapping({k: probe}), k) != default]
R.check(
    "a stored choice that is a list, a dict or an unknown text parses to its default, and a known one to itself (#4484)",
    len(_ec_choices) == 4 and not _ec_choice_bad
    and EntryConfig.from_mapping({"room_source_a_kind": "stove"}).room_source_a_kind == "stove",
    f"{_ec_choices} {_ec_choice_bad}",
)


def _reset_topology_moved() -> dict:
    """The supported setups whose plant topology a settings reset moves (#4443)."""
    from heatpump_optimizer import const as c, entry_config as ec, mixing_valve as mv, process_plant as pp, room_source as rs
    from heatpump_optimizer.thermal_model import ThermalParameters as TP
    room = {c.CONF_ROOM_SOURCE_A_KIND: "stove", c.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.stove",
            c.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.stove"}
    one = {c.CONF_TWO_ZONE_MODE: c.TWO_ZONE_MODE_OFF, c.CONF_DHW_ENABLED: True}
    two = {**one, c.CONF_TWO_ZONE_MODE: c.TWO_ZONE_MODE_ON}
    combi = {c.CONF_COMBI_STORE: c.COMBI_STORE_LAYERED, c.CONF_DHW_COMBI_TANK_TYPE: "internal_coil",
             c.CONF_BUFFER_TANK_VOLUME: 300.0, c.CONF_MIXING_VALVE_MODE: sorted(mv.THROTTLING_MODES)[0]}
    setups = {
        "no DHW": {**one, c.CONF_DHW_ENABLED: False},
        "one zone": one,
        "one zone, room source": {**one, **room},
        "several zones, room source": {**two, **room, c.CONF_ROOM_SOURCE_A_ZONE: "upper"},
        "combi tank": {**one, **combi},
        "combi tank, several zones": {**two, **combi},
        "separate tanks": {**one, c.CONF_BUFFER_TANK_VOLUME: 300.0},
        "joined tanks": {**one, c.CONF_BUFFER_TANK_VOLUME: 300.0, c.CONF_WOOD_FURNACE_ENABLED: True,
                         c.CONF_TANK_COUPLING: c.TANK_COUPLING_JOINED, c.CONF_PUMP_INLET: c.PUMP_INLET_JOINING_PIPE},
        "jacketed hot-water tank": {**two, c.CONF_BUFFER_TANK_VOLUME: 300.0, pp.CONF_DHW_EXCHANGER: "jacket"},
        "hybrid": {**one, c.CONF_HYBRID_SOURCE_ENABLED: True},
    }
    def shape(cfg):
        p = TP.from_config(cfg)
        return (p.two_zone_enabled, p.dhw_enabled, cfg.get(c.CONF_COMBI_STORE), p.one_store,
                p.buffer_tank_volume, rs.read_entity_keys(cfg), cfg.get(c.CONF_ROOM_SOURCE_A_ZONE),
                cfg.get(c.CONF_DHW_COMBI_TANK_TYPE), cfg.get(c.CONF_TANK_COUPLING), cfg.get(c.CONF_PUMP_INLET),
                [part.get("exchanger") for part in pp.describe_plant(cfg, p, (("heat_pump", "dhw_tank"),), {})["parts"] if part["id"] == "dhw_tank"])
    out = {}
    for name, cfg in setups.items():
        p = TP.from_config(cfg)
        d, o = ec.factory_settings({}, cfg, two_zone=p.two_zone_enabled, dhw=p.dhw_enabled, wood=False)
        before, after = shape(cfg), shape({**d, **o})
        if before != after:
            out[name] = (before, after)
    return out


_reset_moved = _reset_topology_moved()
R.check("a settings reset keeps every supported setup's zones, tanks, plumbing answers, combi store and room sources (#4443, D17-s3-01)",
        not _reset_moved, str(_reset_moved))


# --- #4724: three away readings --------------------------------------------


R.section("R12-SEAM-entry-config-F: the room record at a Home Assistant stop, and a reset's kept entity lists")
from harness import FakeEntry as _st_entry  # noqa: E402
from homeassistant.const import EVENT_HOMEASSISTANT_STOP as _ST_STOP  # noqa: E402


class _StOwner:
    def __init__(self, entry_id):
        self.hass, self.entry = FakeHass({}), _st_entry(entry_id=entry_id)


async def _st_stop(rooms: int, failed_read: bool = False) -> tuple[int, int]:
    """(rows on disk, stop listeners) after three closed half hours and Home Assistant's stop."""
    owner, key = _StOwner(f"st_{rooms}"), f"heatpump_optimizer_st_{rooms}_room_history"
    _rf_storage._DISK.pop(key, None)
    readings = [_RfReading(f"climate.{i}", 20.0) for i in range(rooms)]
    for k in range(4):
        await _rf_rr.async_note_cycle(owner, _RF_T0 + timedelta(minutes=30 * k), readings, _rf_house)
    if failed_read:
        _rf_rr.record_of(owner).loaded = False
    listeners = owner.hass.bus.listeners_for(_ST_STOP)
    for listener in listeners:
        await listener(None)
    stored = _rf_storage._DISK.pop(key, None)
    return (0 if stored is None else len(_rf_rh.loaded(_rf_json.loads(stored)).times)), len(listeners)


_st_got = {name: _rf_aio.run(_st_stop(*args)) for name, args in {
    "no room list": (0,), "one room": (1,), "several rooms": (3,), "record unread": (2, True)}.items()}
R.check(
    "Home Assistant's stop saves the closed rows the last save missed; no room list hooks nothing, an unread record saves nothing",
    _st_got == {"no room list": (0, 0), "one room": (3, 1), "several rooms": (3, 1), "record unread": (0, 1)},
    str(_st_got),
)
_st_reload = _StOwner("st_reload")
_rf_aio.run(_rf_rr.async_note_cycle(_st_reload, _RF_T0, [_RfReading("climate.0", 20.0)], _rf_house))
for _st_release in _st_reload.entry._on_unload:
    _st_release()
R.check("an unload drops the room record's stop listener, so reloads stack none",
        not _st_reload.hass.bus.listeners_for(_ST_STOP))

from heatpump_optimizer import entry_config as _st_ec  # noqa: E402
_st_lists = {f.name: [f"sensor.{f.name}_1", f"sensor.{f.name}_2"] for f in dataclasses.fields(EntryConfig)
             if f.metadata and f.metadata["parse"] is _st_ec._entities}
_st_lost = {}
for _st_two, _st_dhw, _st_wood in itertools.product((False, True), repeat=3):
    _st_d, _st_o = _st_ec.factory_settings({}, {**_st_lists, "target_temperature": 23.0},
                                           two_zone=_st_two, dhw=_st_dhw, wood=_st_wood)
    if {k: _st_o.get(k) for k in _st_lists} != _st_lists or "target_temperature" in _st_o:
        _st_lost[(_st_two, _st_dhw, _st_wood)] = sorted(set(_st_lists) - set(_st_o))
R.check("a settings reset keeps every entity list, the pump's fault text included, and still drops a setting",
        "heat_pump_fault_text_entities" in _st_lists and not _st_lost, str(_st_lost))


from heatpump_optimizer import flow_lift as _sw_fl  # noqa: E402
_sw_bad = ["12", "0.5", {"0": 1}, 7, None, ["1"], [True], [0.5, None], [0.5, float("nan")], [-0.1], [0.5, 1e9], (0.5,), [[0.5]]]
_sw_got = {}
for _sw_cls in (lambda: _sw_fl.ChargeOffset(20.0), _sw_fl.CouplingShare):
    for _sw_value in [*_sw_bad, [0, 0.25, 1], [0.5] * 200, [2.0] + [0.5] * 200]:
        _sw_new = _sw_cls()
        _sw_new.samples = [0.75]
        _sw_new.restore(_sw_value)
        _sw_got.setdefault(type(_sw_new).__name__, []).append(_sw_new.samples)
R.check("a stored sample window that is not a list of numbers in range reads empty, a good one whole up to its length (D7-s3-04)",
        all(got[:len(_sw_bad)] == [[]] * len(_sw_bad) and got[len(_sw_bad):-1] == [[0.0, 0.25, 1.0], [0.5] * _sw_fl.CHARGE_OFFSET_WINDOW]
            for got in _sw_got.values())
        and _sw_got["ChargeOffset"][-1] == [0.5] * _sw_fl.CHARGE_OFFSET_WINDOW and _sw_got["CouplingShare"][-1] == [],
        str({k: [len(x) for x in v] for k, v in _sw_got.items()}))


import asyncio as _zg_asyncio  # noqa: E402
import json as _zg_json  # noqa: E402
import logging as _zg_logging  # noqa: E402
from dataclasses import fields as _zg_fields  # noqa: E402

import heatpump_optimizer as _zg_integration  # noqa: E402
from harness import FakeEntry as _ZgEntry  # noqa: E402
from harness import ha_setup_entry as _zg_setup_entry, ha_unload_entry as _zg_unload_entry  # noqa: E402
from heatpump_optimizer import rooms as _zg_rooms  # noqa: E402
from heatpump_optimizer import store_schema as _zg_store  # noqa: E402
from heatpump_optimizer import zone_groups as _zg  # noqa: E402

R.section("R12-NZONE-SCHEMA: the stored zone groups, their refusals and the house that stores none")
# zone_groups owns the shape; entry_config reads it, store declares the learned
# splits keyed by its ids, and envelope_thermal_mass sums its legacy form.


def _zg_house():
    """Three groups with every field stored, one of a single room, one a slab."""
    return [
        {"group_id": "bath", "label": "Bath", "rooms": ["climate.bath"], "thermal_mass_kwh_per_k": 1.5,
         "ua_share": 0.2, "emitter_share": 0.3, "emitter_kind": "slab", "slab_mass_kwh_per_k": 2.5,
         "slab_transfer_kw_per_k": 0.4, "bypasses_valve": True, "solar_share": 0.0, "area_share": 0.1,
         "exposure_factor": 0.0, "sensor_entity": "sensor.bath", "comfort_day_c": 22.0, "comfort_night_c": 21.0,
         "comfort_min_c": 20.0, "comfort_max_c": 24.0, "adjacency": [["attic", 0.1], ["1-hall_2", 0.3]]},
        {"group_id": "attic", "label": "", "rooms": ["sensor.a1", "sensor.a2"], "adjacency": [["bath", 0.3]]},
        {"group_id": "1-hall_2", "label": "Hall"},
    ]


def _zg_with(at=0, drop=(), **over):
    house = _zg_house()
    house[at] = {k: v for k, v in {**house[at], **over}.items() if k not in drop}
    return house


def _zg_error(payload, **plant):
    """What the reader refuses ``payload`` with, or "" where it admits it; any other error by its type."""
    try:
        _zg.validate_zone_groups_payload(payload, **plant)
    except Exception as err:
        return str(err) if isinstance(err, ValueError) else repr(err)
    return ""


def _zg_entity_ids(n):
    return [f"sensor.r{i}" for i in range(n)]


#: Each payload one step outside a rule, with the words its refusal must carry.
_ZG_REFUSED = {
    "not a list": ({"group_id": "a"}, "not a list"),
    "text": ("bath", "not a list"),
    "no group": ([], "not a list"),
    "33 groups": ([{"group_id": f"g{i}", "label": ""} for i in range(33)], "not a list"),
    "a group that is no mapping": (["bath"], "zone group 1 is not a mapping"),
    "no id": (_zg_with(drop=("group_id",)), "group_id is not"),
    "an id with a capital": (_zg_with(group_id="Bath"), "group_id"),
    "an id of 33 characters": (_zg_with(group_id="b" * 33), "group_id"),
    "an id that ends in a newline": (_zg_with(group_id="bath\n"), "group_id"),
    "an id that starts with a dash": (_zg_with(group_id="-bath"), "group_id"),
    "a number for an id": (_zg_with(group_id=7), "group_id"),
    "no label": (_zg_with(drop=("label",)), "label"),
    "a label that is no text": (_zg_with(label=3), "label"),
    "two groups with one id": (_zg_with(2, group_id="attic"), "share a group_id"),
    "a room in two groups": (_zg_with(1, rooms=["climate.bath"]), "a room is in two groups"),
    "a room twice in one": (_zg_with(1, rooms=["sensor.a1", "sensor.a1"]), "a room is in two groups"),
    "33 rooms over the groups": (_zg_with(1, rooms=_zg_entity_ids(32)), "more than 32 rooms"),
    "rooms that are one text": (_zg_with(rooms="climate.bath"), "rooms is not a list"),
    "a room that is no entity": (_zg_with(rooms=["bath"]), "rooms holds something"),
    "a room that is a number": (_zg_with(rooms=[4]), "rooms holds something"),
    "no mass": (_zg_with(thermal_mass_kwh_per_k=0.0), "thermal_mass_kwh_per_k is not above 0"),
    "no area": (_zg_with(area_share=0), "area_share is not above 0"),
    **{f"{key} below 0": (_zg_with(**{key: -0.1}), f"{key} is below 0") for key in (
        "ua_share", "emitter_share", "solar_share", "exposure_factor", "slab_mass_kwh_per_k", "slab_transfer_kw_per_k")},
    **{f"a share that is {name}": (_zg_with(ua_share=bad), "ua_share is not a finite number") for name, bad in (
        ("nan", float("nan")), ("infinite", float("inf")), ("true", True), ("text", "0.2"), ("null", None),
        ("past any float", 10 ** 400))},
    "a comfort temperature that is text": (_zg_with(comfort_day_c="22"), "comfort_day_c is not a finite number"),
    **{f"a weight, {key}, that nobody carries": (
        [{**g, key: 0.0} for g in _zg_house()], f"the groups' {key}") for key in ("ua_share", "emitter_share", "solar_share")},
    "weights past the largest float": ([{**g, "area_share": 1e308} for g in _zg_house()], "the groups' area_share"),
    "an unknown emitter": (_zg_with(emitter_kind="ceiling"), "emitter_kind is none of"),
    "a slab without mass": (_zg_with(slab_mass_kwh_per_k=0.0), "slab_mass_kwh_per_k is above 0 for a slab"),
    "a slab without transfer": (_zg_with(drop=("slab_transfer_kw_per_k",)), "slab_transfer_kw_per_k is above 0 for a slab"),
    "a direct emitter with a slab's mass": (_zg_with(1, slab_mass_kwh_per_k=1.0), "slab_mass_kwh_per_k is above 0 for a slab"),
    "a direct emitter with a slab's transfer": (_zg_with(1, slab_transfer_kw_per_k=1.0), "slab_transfer_kw_per_k is above 0"),
    "a bypass that is 1": (_zg_with(bypasses_valve=1), "bypasses_valve is not a flag"),
    "a sensor that is no entity": (_zg_with(sensor_entity=""), "sensor_entity holds something"),
    "a night below the minimum": (_zg_with(comfort_night_c=19.9), "comfort temperatures"),
    "a day above the maximum": (_zg_with(comfort_day_c=24.1), "comfort temperatures"),
    "a minimum above the maximum": (
        _zg_with(comfort_min_c=25.0, drop=("comfort_day_c", "comfort_night_c")), "comfort temperatures"),
    "an unknown peer": (_zg_with(adjacency=[["cellar", 0.1]]), "unknown group cellar"),
    "a group beside itself": (_zg_with(adjacency=[["bath", 0.1]]), "names the group itself"),
    "a peer twice": (_zg_with(adjacency=[["attic", 0.1], ["attic", 0.1]]), "names attic twice"),
    "a negative conductance": (_zg_with(adjacency=[["attic", -0.1]]), "not a conductance"),
    "a conductance that is nan": (_zg_with(adjacency=[["attic", float("nan")]]), "not a finite number"),
    "adjacency that is a mapping": (_zg_with(adjacency={"attic": 0.1}), "adjacency is not a list"),
    "a peer without a figure": (_zg_with(adjacency=[["attic"]]), "adjacency holds something"),
    "a peer that is text alone": (_zg_with(adjacency=["ab"]), "adjacency holds something"),
    "a peer that is no id": (_zg_with(adjacency=[["The attic", 0.1]]), "adjacency holds something"),
    "a key this version does not know": (_zg_with(1, floor=2), "zone group attic: unknown floor"),
    "an unknown key that holds a mapping": (_zg_with(1, floor={"n": 2}), "zone group attic: unknown floor"),
}
_zg_wrong = {name: got for name, (payload, words) in _ZG_REFUSED.items() if words not in (got := _zg_error(payload))}
R.check("the reader refuses each payload one step outside a rule, naming the rule", not _zg_wrong, str(_zg_wrong))
_zg_admitted = {name: got for name, payload in {
    "the house itself": _zg_house(),
    "32 groups": [{"group_id": f"g{i}", "label": ""} for i in range(32)],
    "an id of 32 characters": [{"group_id": "b" * 32, "label": ""}],
    "32 rooms over the groups": _zg_with(1, rooms=_zg_entity_ids(31)),
    "a night above the day": _zg_with(comfort_night_c=23.5),
    "a night at the minimum and a day at the maximum": _zg_with(comfort_night_c=20.0, comfort_day_c=24.0),
    "a null optional field": _zg_with(sensor_entity=None, comfort_min_c=None),
    "a conductance of 0": _zg_with(adjacency=[["attic", 0.0]]),
}.items() if (got := _zg_error(payload))}
R.check("null control: the same payloads on the rules' own edges are admitted", not _zg_admitted, str(_zg_admitted))
R.check("the most groups is the most room thermometers", _zg.ZONE_GROUPS_MAX == _zg_rooms.ROOMS_MAX,
        f"{_zg.ZONE_GROUPS_MAX} against {_zg_rooms.ROOMS_MAX}")

_zg_bypass = (_zg_error(_zg_house(), wood_tank=True), _zg_error(_zg_with(bypasses_valve=False), wood_tank=True),
              _zg_error(_zg_house(), wood_tank=False))
R.check("a save refuses a circuit around the valve beside a wood tank; null control: either alone is admitted",
        "wood tank" in _zg_bypass[0] and _zg_bypass[1:] == ("", ""), str(_zg_bypass))
_zg_known = ["climate.bath", "sensor.a1", "sensor.a2"]
_zg_rooms_got = (_zg_error(_zg_house(), room_entities=_zg_known), _zg_error(_zg_house(), room_entities=_zg_known[:2]),
                 _zg_error(_zg_house(), room_entities=[]))
R.check("a save refuses a room that is no configured thermometer, naming it",
        _zg_rooms_got[0] == "" and _zg_rooms_got[1].endswith("thermometer: sensor.a2")
        and "climate.bath" in _zg_rooms_got[2], str(_zg_rooms_got))

# -- lossless ----------------------------------------------------------------
_zg_groups = _zg.deserialize_zone_groups(_zg_house())
_zg_back = _zg.serialize_zone_groups(_zg_groups)
_zg_full = _zg_house()[0]
R.check("a group stored with every field is written back as it was stored, its order included",
        set(_zg_full) | {"actuation_slot", "from_house"} == {f.name for f in _zg_fields(_zg.ZoneGroupSpec)}
        and _zg_back[0] == {**_zg_full, "from_house": False}
        and [g["group_id"] for g in _zg_back] == ["bath", "attic", "1-hall_2"],
        str(_zg_back[0]))
_zg_bare = _zg_groups[2]
R.check("a group stored with its id and label alone is a direct-heated zone of one share and 2 kWh/K, bound to nothing",
        [getattr(_zg_bare, f.name) for f in _zg_fields(_zg_bare)][2:]
        == [(), 2.0, 1.0, 1.0, "direct", 0.0, 0.0, False, 1.0, 1.0, 1.0, None, None, None, None, None, (), None, False], str(_zg_bare))
R.check("the groups survive their own JSON, a group of one room among them",
        _zg.deserialize_zone_groups(_zg_json.loads(_zg_json.dumps(_zg_back))) == _zg_groups
        and _zg_groups[0].rooms == ("climate.bath",), str(_zg_groups))

_zg_entry = {_in_const.CONF_ZONE_GROUPS: _zg_house(), "comfort_weight": 3.0}
_zg_config = _br_ec.EntryConfig.from_mapping(_zg_entry)
R.check("EntryConfig reads the stored groups and keeps the stored list beside them",
        _zg_config.zone_groups == _zg_groups and _zg_config[_in_const.CONF_ZONE_GROUPS] == _zg_house(),
        str(_zg_config.zone_groups))
_zg_reset = _br_ec.factory_settings({}, _zg_entry, two_zone=False, dhw=False, wood=False)
_zg_undone = _br_ec.undone_settings(*_zg_reset, _br_ec.undo_point("settings", {}, _zg_entry))
R.check("a settings reset and its undo keep the groups in the options as stored, the hidden slot included",
        _zg_reset[1].get("zone_groups") == _zg_house() and "comfort_weight" not in _zg_reset[1]
        and _zg_undone is not None and _zg_undone[1].get("zone_groups") == _zg_house(), str(_zg_reset))


def _zg_logged(stored):
    """(the parsed groups, the parse's log lines, setup's) of an entry storing ``stored``."""
    lines = []
    handler = _zg_logging.Handler()
    handler.emit = lambda record: lines.append(record.getMessage())
    _br_ec._LOGGER.addHandler(handler)
    try:
        entry = {_in_const.CONF_ZONE_GROUPS: stored}
        groups, parsing = _br_ec.EntryConfig.from_mapping(entry).zone_groups, list(lines)
        _br_ec.warn_refused_zone_groups(entry)
        return groups, parsing, lines
    finally:
        _br_ec._LOGGER.removeHandler(handler)


_zg_bad = _zg_logged(_zg_with(emitter_kind="ceiling"))
R.check("a stored list the reader refuses reads as no groups; the parse is silent and setup logs the reason once",
        _zg_bad[:2] == ((), []) and len(_zg_bad[2]) == 1 and "zone group 1: emitter_kind" in _zg_bad[2][0]
        and len(_zg_logged({})[2]) == 1, str(_zg_bad))
R.check("null control: an entry with no groups, or with good ones, logs nothing",
        _zg_logged(None) == _zg_logged([]) == ((), [], []) and _zg_logged(_zg_house()) == (_zg_groups, [], []))



async def _zg_setup(stored):
    """The refusals logged by the real setup of an entry storing ``stored``, its first refresh included."""
    lines = []
    handler = _zg_logging.Handler()
    handler.emit = lambda record: lines.append(record.getMessage())
    hour = _wp_dt.now().replace(minute=0, second=0, microsecond=0)
    hass = FakeHass({"sensor.prices": FakeState("0.5", attributes={"raw_today": [
        {"start": (hour + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]})})
    entry = _ZgEntry(data={"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home"},
                     options={_in_const.CONF_ZONE_GROUPS: stored})
    _br_ec._LOGGER.addHandler(handler)
    try:
        await _zg_setup_entry(_zg_integration, hass, entry)
        await _zg_unload_entry(_zg_integration, hass, entry)
    finally:
        _br_ec._LOGGER.removeHandler(handler)
    return [line for line in lines if "zone group" in line]


_zg_setups = [_zg_asyncio.run(_zg_setup(stored)) for stored in (_zg_with(emitter_kind="ceiling"), _zg_house())]
R.check("the entry's own setup names refused groups once, and good ones not at all",
        len(_zg_setups[0]) == 1 and _zg_setups[1] == [], str(_zg_setups))


def _zg_battery_check():
    from dataclasses import replace as _zg_replace
    from heatpump_optimizer import battery as _zg_bat, coordinator as _zg_cm, optimizer as _zg_opt
    hass = FakeHass({"sensor.prices": FakeState("0.5")})
    entry = _ZgEntry(data={"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home"},
                     options={_in_const.CONF_ZONE_GROUPS: _zg_house()})
    coord = _zg_cm.HeatPumpOptimizerCoordinator(hass, entry)
    zp, zs = coord._ctx._thermal_params, coord._ctx._current_state
    caps = _zg_opt.slab_settlement_caps(zp, 21.0, 0.0)
    def _slab_of(st):
        view = _zg_bat.build(zp, st, comfort_min=19.0, comfort_max=23.0, dhw_min=45.0, dhw_max=60.0, cop=3.0, slab_max=caps)
        return {c.name: c for c in view.components if "slab" in c.name}
    per = _slab_of(_zg_replace(zs, slab_temperature=21.0, zone_slab_temperatures=(26.5, 20.0, 20.0)))
    fb_none = _slab_of(_zg_replace(zs, slab_temperature=23.5, zone_slab_temperatures=None))
    fb_len = _slab_of(_zg_replace(zs, slab_temperature=24.0, zone_slab_temperatures=(29.0,)))
    capped_view = _zg_bat.build(
        zp, zs, comfort_min=19.0, comfort_max=23.0, dhw_min=45.0, dhw_max=60.0,
        cop=3.0, slab_max={"slab:bath": float(zp.buffer_max_temp) + 10.0},
    )
    capped = {c.name: c for c in capped_view.components}["slab:bath"]
    comp = per.get("slab:bath")
    want_max = min(float(caps["slab:bath"]), float(zp.buffer_max_temp))
    return (
        list(per) == ["slab:bath"]
        and comp is not None
        and comp.capacity_kwh_per_c == 2.5
        and comp.temperature == 26.5
        and comp.max_temperature == want_max
        and 19.0 < comp.max_temperature <= zp.buffer_max_temp
        and capped.max_temperature == float(zp.buffer_max_temp)
        and fb_none["slab:bath"].temperature == 23.5
        and fb_len["slab:bath"].temperature == 24.0
    ), (list(per), comp, capped, fb_none.get("slab:bath"), fb_len.get("slab:bath"), want_max)


_zg_bat_ok, _zg_bat_det = _zg_battery_check()
R.check("zone-group battery view uses zone_table slab key, mass, cap and zone_slab_temperatures fallback",
        _zg_bat_ok, str(_zg_bat_det))

# -- the conductance matrix --------------------------------------------------
_zg_g = _zg.build_inter_zone_matrix(_zg_groups)
R.check("the matrix is symmetric in the stored order: a pair both declare is their mean, one that one declares "
        "is its figure, the rest is 0",
        _zg_g.dtype == np.float64
        and np.array_equal(_zg_g, [[0.0, 0.5 * 0.1 + 0.5 * 0.3, 0.3], [0.5 * 0.1 + 0.5 * 0.3, 0.0, 0.0], [0.3, 0.0, 0.0]]),
        str(_zg_g))


def _zg_matrix_refuses(conductance):
    try:
        _zg.build_inter_zone_matrix((_zg.ZoneGroupSpec("a", "", adjacency=(("b", conductance),)), _zg.ZoneGroupSpec("b", "")))
    except ValueError:
        return True
    return False


R.check("the matrix refuses a spec's conductance that is not one, without the reader before it",
        [_zg_matrix_refuses(w) for w in (float("nan"), float("inf"), -1e-9, 0.0, 0.2)] == [True, True, True, False, False])

# -- the house that stores no groups -----------------------------------------
_ZG_ONE = dict(room_thermal_mass=11.0, heat_loss_coefficient=0.13, slab_thermal_mass=17.0, slab_heat_transfer=1.9)
_ZG_TWO = dict(two_zone_enabled=True, upper_floor_thermal_mass=5.0, lower_floor_thermal_mass=7.0,
               upper_floor_heat_loss=0.23, lower_floor_heat_loss=0.29, slab_thermal_mass=17.0, slab_heat_transfer=1.9,
               inter_zone_transfer=0.31, radiator_power_fraction=0.37, solar_upper_fraction=0.41, upper_floor_area_ratio=0.43)
_zg_direct = dict(mixing_valve_mode="manual", topology_layout_override=_in_const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB)
_zg_one, _zg_two = (_zg.legacy_zone_groups(_BrTP(**kw)) for kw in (_ZG_ONE, _ZG_TWO))
R.check("one zone is the group house, its slab heated, every figure the parameter itself",
        _zg_one == (_zg.ZoneGroupSpec("house", "house", thermal_mass_kwh_per_k=11.0, ua_share=0.13, emitter_kind="slab",
                                      slab_mass_kwh_per_k=17.0, slab_transfer_kw_per_k=1.9),), str(_zg_one))
R.check("two floors are the groups upper and lower, every figure the parameter itself or what it leaves of 1",
        _zg_two == (
            _zg.ZoneGroupSpec("upper", "upper", thermal_mass_kwh_per_k=5.0, ua_share=0.23, emitter_share=0.37,
                              solar_share=0.41, area_share=0.43, adjacency=(("lower", 0.31),)),
            _zg.ZoneGroupSpec("lower", "lower", thermal_mass_kwh_per_k=7.0, ua_share=0.29, emitter_share=1.0 - 0.37,
                              emitter_kind="slab", slab_mass_kwh_per_k=17.0, slab_transfer_kw_per_k=1.9,
                              solar_share=1.0 - 0.41, area_share=1.0 - 0.43, exposure_factor=0.5)), str(_zg_two))
_zg_valve = {name: [g.bypasses_valve for g in _zg.legacy_zone_groups(_BrTP(**kw))] for name, kw in {
    "slab around the valve": {**_ZG_TWO, **_zg_direct}, "both behind it": _ZG_TWO,
    "a wood tank beside it": {**_ZG_TWO, **_zg_direct, "wood_tank_configured": True}}.items()}
R.check("the lower floor bypasses the valve where the slab is fed direct, never beside a wood tank",
        _zg_valve == {"slab around the valve": [False, True], "both behind it": [False, False],
                      "a wood tank beside it": [False, False]}, str(_zg_valve))
_zg_moved = [key for base, held in ((_ZG_ONE, _zg_one), (_ZG_TWO, _zg_two)) for key in base
             if key != "two_zone_enabled" and _zg.legacy_zone_groups(_BrTP(**{**base, key: base[key] * 1.5})) == held]
R.check("the legacy form is lossless: each parameter it states moves it", not _zg_moved, str(_zg_moved))
_zg_written = [_zg.deserialize_zone_groups(_zg.serialize_zone_groups(groups)) == groups for groups in (_zg_one, _zg_two)]
R.check("both legacy forms are storable as they stand", _zg_written == [True, True], str(_zg_written))
_zg_mass = [_BrTP(**kw).envelope_thermal_mass for kw in (_ZG_ONE, _ZG_TWO)]
R.check("the envelope's mass is the groups' masses and their slab", _zg_mass == [28.0, 29.0], str(_zg_mass))

# -- the learned splits' declaration -----------------------------------------
_zg_table = _zg_store.DOMAINS["thermal_learning"]
_zg_keys = {k: [_zg_store.in_domain(_zg_table[f"zone_loss_{k}/~"], v, key=True)
                for v in ("bath", "1-hall_2", "Bath", "", "a b", "b" * 33, 3)]
            for k in ("ratios", "samples", "anchors", "entities")}
R.check("each learned map is keyed by a group id and by nothing else",
        all(got == [True, True, False, False, False, False, False] for got in _zg_keys.values()), str(_zg_keys))
_zg_ends = (_in_const.LOWER_FLOOR_LOSS_RATIO_MIN, _in_const.LOWER_FLOOR_LOSS_RATIO_MAX)
_zg_values = {k: [_zg_store.in_domain(_zg_table[f"zone_loss_{k}/*"], v) for v in probes] for k, probes in {
    "ratios": (*_zg_ends, _zg_ends[0] - 1e-6, _zg_ends[1] + 1e-6, None), "samples": (0, 3, -1, 1.5),
    "anchors": (0.1, None, 0.0), "entities": ("sensor.bath", None, 3)}.items()}
R.check("a learned ratio is held to the lower floor's own range, and its count, anchor and sensor to theirs",
        _zg_values == {"ratios": [True, True, False, False, False], "samples": [True, True, False, False],
                       "anchors": [True, True, False], "entities": [True, True, False]}, str(_zg_values))


R.section("R12-SEAM-cycle-lifecycle: an overlapping room-history read")
import asyncio as _lc_aio  # noqa: E402
from datetime import datetime as _lc_datetime, timedelta as _lc_timedelta, timezone as _lc_timezone  # noqa: E402
from heatpump_optimizer import room_record as _lc_rr  # noqa: E402


def _lc_run(coro):
    return _lc_aio.run(_lc_aio.wait_for(coro, 60))


async def _lc_rooms():
    """The closed first half-hour after a second cycle's read of the same store resolves late."""
    from heatpump_optimizer.rooms import RoomReading
    coord = type("C", (), {})()
    coord.hass, coord.entry = FakeHass(), FakeEntry(entry_id="lc_rooms")
    rec, gates = _lc_rr._record_for(coord), [_lc_aio.Event(), _lc_aio.Event()]
    waiting = iter(gates)

    async def _load():
        await next(waiting).wait()
        return None
    rec.store.async_load = _load
    t0, house = _lc_datetime(2026, 1, 15, 10, 0, tzinfo=_lc_timezone.utc), _lc_rr.House(0.0, 30.0, 2.0, True)

    def _cycle(minutes, temp):
        return _lc_rr.async_note_cycle(coord, t0 + _lc_timedelta(minutes=minutes), [RoomReading(
            entity_id="sensor.r1", temperature_c=temp, target_c=21.0, calling=True)], house)
    first = _lc_aio.ensure_future(_cycle(0, 20.5))
    second = _lc_aio.ensure_future(_cycle(1, 20.5))
    await _lc_aio.sleep(0)
    gates[0].set()
    await first
    await _cycle(30, 20.7)
    rows = len(rec.history.times)
    gates[1].set()
    await second
    return rows, len(rec.history.times)


R.check("an overlapping room-history read that lands second replaces no closed row",
        _lc_run(_lc_rooms()) == (1, 1), str(_lc_run(_lc_rooms())))


R.section("R12-SEAM-inputs-freshness-F: secondary inputs in the health record, and evidence that is measured")
# Every check drives the production symbol. ``_ff_at`` stamps a state ``age`` minutes before the frozen clock.
from heatpump_optimizer import away as _ff_aw, coordinator as _ff_co  # noqa: E402
from heatpump_optimizer import early_cutoff as _ff_ec  # noqa: E402
from heatpump_optimizer import open_meteo as _ff_om  # noqa: E402
from heatpump_optimizer.drift import not_ahead as _ff_not_ahead  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig as _FfOptCfg  # noqa: E402


def _ff_at(value, age=1.0, polled=False, unit=None):
    """``value`` last reported ``age`` minutes ago; ``polled``: re-reported since it last changed."""
    return FakeState(value, unit=unit, last_reported=minutes_ago(age, _FR_NOW),
                     last_updated=minutes_ago(age + 5 if polled else age, _FR_NOW))


def _ff_coord(config, states):
    c = _SlCoord(FakeHass(states), _SlEntry(data={"tibber_token": "x", "weather_entity": "weather.home", **config}))
    _sl_asyncio.run(c._update_current_state())
    return c


def _fx_plan(ends_h, sensor, rows=48, shape=lambda at: (4.0, 6.0, 0.5, 100.0, 80.0), wide=1):
    """The five columns of a 24 h plan made at 14:00 on a held forecast whose last row ended ``ends_h`` ago (negative:
    still to come). ``shape`` maps a row's start to its columns, ``wide`` is a row's hours; the thermometer reads -12 C, or there is none."""
    c = _ff_coord({_in_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out"} if sensor else {}, {"sensor.out": _ff_at("-12", 1, False, "°C")})
    now = _FR_NOW + timedelta(hours=2)
    end, keys = now - timedelta(hours=ends_h), ("temperature", "wind_speed", "precipitation", "solar_irradiance", "humidity")
    c._weather.rows = [{"datetime": at.isoformat(), **dict(zip(keys, shape(at)))}
                           for at in (end - timedelta(hours=wide * h) for h in range(rows, 0, -1))]
    midnight = now.replace(hour=0)
    return [list(col) for col in c._weather_series(96, midnight, 56)]


_fx_hour = lambda h: (4.0 + h / 10, 2.0 + h / 4, h / 24, 300.0 if 8 <= h < 16 else 0.0, 60.0 + h)  # noqa: E731
_fx_day, _fx_ramp = (lambda at: _fx_hour(at.hour)), (lambda at: ((at - _FR_NOW).total_seconds() / 3600 - 2, 6.0, 0.5, 100.0, 80.0))  # the ramp reads a row's start, hours from 14:00
_fx_want = [[_fx_hour((14 + i // 4) % 24)[col] for i in range(96)] for col in range(5)]
_fx_flat = [[v] * 96 for v in (4.0, 6.0, 0.5, 100.0, 80.0)]
_ep_dt.freeze(_FR_NOW)
try:
    # 10 h ago is after midnight, 4 h ago after this morning: both ended before the plan's first step
    _fx_ended = {h: _fx_plan(h, False, shape=_fx_day) for h in (0, 4, 10, 60)}
    _fx_warm = _fx_plan(4, True, shape=_fx_day)
    _fx_const = {(h, s): _fx_plan(h, s) for h in (4, 60) for s in (False, True)}
    _fx_short, _fx_fits = (_fx_plan(4, False, n, _fx_day) for n in (23, 24))
    _fx_one, _fx_wide = _fx_plan(4, False, 1, _fx_ramp)[0], _fx_plan(4, False, 8, _fx_ramp, 6)[0]
    _fx_within = {h: _fx_plan(-h, False, shape=_fx_ramp)[0] for h in (6, 47)}
    _fx_live, _fx_last = _fx_plan(-24, True), _fx_plan(-1, True)
finally:
    _ep_dt.freeze(None)
R.check("past a held forecast's end every column repeats its last day, hour by hour: temperature, wind, rain, sun, humidity (#4742)",
        all(got == _fx_want for got in _fx_ended.values()), str({h: [col[::24] for col in got] for h, got in _fx_ended.items()}))
R.check("a thermometer then sets the level for the whole plan, over the same daily swing, and leaves the other columns alone",
        all(abs(v - (-12.0 + _fx_want[0][i] - _fx_want[0][0])) < 1e-9 for i, v in enumerate(_fx_warm[0])) and _fx_warm[1:] == _fx_want[1:], str(_fx_warm[0][::12]))
R.check("a house without a thermometer has no less heat planned than on the last row: steady weather reads the same, wind and all",
        all(_fx_const[h, False] == _fx_flat for h in (4, 60)), str([col[::48] for col in _fx_const[4, False]]))
R.check("steady weather with a thermometer: its reading throughout, the wind kept",
        all(_fx_const[h, True] == [[-12.0] * 96] + _fx_flat[1:] for h in (4, 60)), str([col[::48] for col in _fx_const[4, True]]))
R.check("a forecast shorter than a day has no last day: its last row holds; one of exactly a day repeats",
        _fx_short == [[v] * 96 for v in _fx_hour(9)] and _fx_fits == _fx_want, str([col[::24] for col in _fx_short]))
R.check("the last day of 6-hour rows ends with the last row's six hours; a lone row holds",
        _fx_wide == [float((i // 4 - (24 if i < 80 else 48) + 4) // 6 * 6 - 4) for i in range(96)] and _fx_one == [-5.0] * 96, str((_fx_wide[::4], _fx_one[::48])))
R.check("a forecast that ends inside the plan is read hour by hour, then its last day repeats as an ended one's does (R13-SEAM-FEEDS)",
        all(got == [float(i // 4 - 24 * (i // 4 >= h)) for i in range(96)] for h, got in _fx_within.items()), str({h: got[::4] for h, got in _fx_within.items()}))
R.check("null: a forecast that still covers the plan's start is planned on, the thermometer fading into it",
        all(got[0][0] == -12.0 and got[0][-1] > 3.0 and got[1:] == _fx_flat[1:] for got in (_fx_live, _fx_last)), str((_fx_live[0][::24], _fx_last[0][::24])))


# --- D1-s2-11 and D6-s4-01/unavailable-input-pill
_FF_SECOND = {
    _in_const.CONF_DHW_INLET_ENTITY: "°C", _in_const.CONF_BUFFER_ROOM_TEMP_ENTITY: "°C",
    _in_const.CONF_INDOOR_HUMIDITY_ENTITY: "%", _in_const.CONF_COMPRESSOR_FREQ_SENSOR: "Hz",
    _in_const.CONF_PV_PRODUCTION_ENTITY: "kW", _in_const.CONF_PV_EXPORT_PRICE_ENTITY: "SEK/kWh",
    _in_const.CONF_HYBRID_SOURCE_COST_ENTITY: "SEK/kWh",
}
_FF_ON = {"pv_enabled": True, "pv_peak_kw": 5.0, "hybrid_source_enabled": True}
_FF_CFG = {key: f"sensor.{key}" for key in _FF_SECOND}
_FF_MORE = {**_FF_CFG, _in_const.CONF_PV_FORECAST_ENTITIES: ["sensor.fc_a", "sensor.fc_b", "sensor.fc_c"],
            _in_const.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "binary_sensor.boiler"}


_FF_IDS: list = []  # per call: the entities the problem rows name, and those ``problem_inputs`` lists


def _ff_problems(make, config=_FF_MORE, **on):
    """The entities the published Input Problem list names with every secondary input set by ``make``."""
    states = {f"sensor.{key}": make(unit) for key, unit in _FF_SECOND.items()}
    states.update({"sensor.fc_a": _ff_at("1"), "sensor.fc_b": make("kWh"), "sensor.fc_c": make("kWh"), "binary_sensor.boiler": make(None)})
    data = _ff_coord({**config, **on}, states)._build_data_dict()
    named = {p["entity_id"]: p["problem"] for p in data["input_problems"]}
    _FF_IDS.append((sorted(named), data["problem_inputs"]))
    return named, data["stale_inputs"], data["input_health"]


_ep_dt.freeze(_FR_NOW)
try:
    _ff_unav, _, _ = _ff_problems(lambda unit: FakeState("unavailable"), **_FF_ON)
    _ff_old, _ff_old_keys, _ = _ff_problems(lambda unit: _ff_at("1", 2880, True, unit), **_FF_ON)
    _ff_live = _ff_problems(lambda unit: _ff_at("1", 1, False, unit), **_FF_ON)
    _ff_held, _ff_held_keys, _ = _ff_problems(lambda unit: _ff_at("1", 600, False, unit), **_FF_ON)
    _ff_off, _, _ = _ff_problems(lambda unit: FakeState("unavailable"))
    _ff_none = _ff_problems(lambda unit: FakeState("unavailable"), config={}, **_FF_ON)
    _ff_echo = _ff_coord({_in_const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz",
                          _in_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"},
                         {"number.hz": _ff_at("40"), "sensor.hz": FakeState("unavailable")})._build_data_dict()
finally:
    _ep_dt.freeze(None)
R.check(
    "each unavailable secondary input is a published problem, the first dead forecast entity and the boiler's flag "
    "with it (D6-s4-01/unavailable-input-pill)",
    _ff_unav == dict.fromkeys([*_FF_CFG.values(), "sensor.fc_b", "binary_sensor.boiler"], "unavailable"), repr(_ff_unav),
)
R.check(
    "each of the seven secondary sensors two days silent on a polling source is a stale input (D1-s2-11)",
    set(_FF_CFG.values()) <= {e for e, p in _ff_old.items() if p == "stale"} and len(_ff_old_keys) == 8, repr(_ff_old),
)
R.check(
    "null: live secondary inputs, or none configured, publish no problem and read ok",
    _ff_live == ({}, [], "ok") and _ff_none == ({}, [], "ok"), f"{_ff_live} {_ff_none}",
)
R.check(
    "a sensor that reports on change and rests on one value for ten hours, a solar meter at night, is no problem",
    (_ff_held, _ff_held_keys) == ({}, []) and all(rows == ids for rows, ids in _FF_IDS), f"{_ff_held} {_ff_held_keys} {_FF_IDS}",
)
R.check(
    "a switched-off feature's dead sensors are no problem: only the four read whatever is on",
    set(_ff_off) == {_FF_CFG[k] for k in (
        _in_const.CONF_DHW_INLET_ENTITY, _in_const.CONF_BUFFER_ROOM_TEMP_ENTITY,
        _in_const.CONF_INDOOR_HUMIDITY_ENTITY, _in_const.CONF_COMPRESSOR_FREQ_SENSOR)}, repr(_ff_off),
)
_ff_pair = {_in_const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz", _in_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}
_ff_pair_r = _InReader(FakeHass({"number.hz": _ff_at("40"), "sensor.hz": FakeState("unavailable")}), _ff_pair, now=lambda: _FR_NOW)
_fr_in.record_secondary(_ff_pair_r, _gf_EC.from_mapping(_ff_pair), live_fee=False, hybrid=False)
R.check(
    "the frequency slot is judged on the feedback sensor, as resolve_reading reads it, never on the number's echo",
    _ff_echo["problem_inputs"] == _ff_pair_r.health.problem_entity_ids == ["sensor.hz"],
    f"{_ff_echo['problem_inputs']} {_ff_pair_r.health.problem_entity_ids}",
)

# --- D1-s2-04: a lost floor return clears
_ep_dt.freeze(_FR_NOW)
try:
    _ff_ret = _ff_coord({"floor_return_temp_entity": "sensor.ret"}, {"sensor.ret": _ff_at("27.5", unit="°C")})
    _ff_ret_live = _ff_ret._floor_return_temp
    _ff_ret.hass.states.set("sensor.ret", _ff_at("27.5", 2880, True, "°C"))
    _sl_asyncio.run(_ff_ret._update_current_state())
finally:
    _ep_dt.freeze(None)
R.check(
    "a floor return two days old clears the held value the payload and the room history take; a live one is read",
    _ff_ret_live == 27.5 and _ff_ret._floor_return_temp is None, f"{_ff_ret_live!r} -> {_ff_ret._floor_return_temp!r}",
)

# --- D1-s2-78: the cut-off's defrost exemption
_FF_DEFROST = {
    "on, two days old": ("binary_sensor.d", _ff_at("on", 2880), None),
    "on, stamped ahead": ("binary_sensor.d", _ff_at("on", -60), None),
    "a status word": ("sensor.d", _ff_at("heating"), None),
    "unavailable": ("binary_sensor.d", FakeState("unavailable"), None),
    "on": ("binary_sensor.d", _ff_at("on"), "defrost"),
    "off": ("binary_sensor.d", _ff_at("off"), None),
}
_ff_tank, _ff_ec.tank_reason = _ff_ec.tank_reason, lambda inp: None
_ep_dt.freeze(_FR_NOW)
try:
    _ff_def = {name: _ff_ec._plant_exempt(_qs_NS(config={"heat_pump_defrost_entity": e}, hass=FakeHass({e: st})))
               for name, (e, st, _) in _FF_DEFROST.items()}
    _ff_def["none configured"] = _ff_ec._plant_exempt(_qs_NS(config={}, hass=FakeHass({})))
finally:
    _ep_dt.freeze(None)
    _ff_ec.tank_reason = _ff_tank
R.check(
    "only a live defrost flag exempts the pump from the early cut-off (D1-s2-78)",
    _ff_def == {**{n: want for n, (_, _, want) in _FF_DEFROST.items()}, "none configured": None}, repr(_ff_def),
)

# --- the plan's age across a clock set back, and the away floor's numbers
def _ff_stale_after(back_min):
    """Minutes until a plan solved ``back_min`` ahead of the clock reads stale, one cycle's read run first."""
    c = _SlCoord(FakeHass({}), _SlEntry(data={"tibber_token": "x", "weather_entity": "weather.home"}))
    c._last_optimization = _FR_NOW + _sl_td(minutes=back_min)
    _sl_asyncio.run(c._update_current_state())
    for minute in range(0, 3000, 10):
        _ep_dt.freeze(_FR_NOW + _sl_td(minutes=minute))
        if c._plan_is_stale():
            break
    _ep_dt.freeze(_FR_NOW)
    return minute


_ep_dt.freeze(_FR_NOW)
try:
    _ff_back = {b: _ff_stale_after(b) for b in (0, 1, 60, 1440)}
    _ff_past = _ff_not_ahead(_FR_NOW - _sl_td(minutes=30), _FR_NOW)
    _ff_same = _FR_NOW + _sl_td(0)
finally:
    _ep_dt.freeze(None)
R.check(
    "a clock set back by 1 min, 1 h or a day makes the plan stale no later than a steady clock does",
    _ff_back == dict.fromkeys((0, 1, 60, 1440), 100), repr(_ff_back),
)
R.check(
    "null: a stamp in the past, at the clock, or absent is kept",
    _ff_past == _FR_NOW - _sl_td(minutes=30) and _ff_not_ahead(_ff_same, _FR_NOW) is _ff_same
    and _ff_not_ahead(None, _FR_NOW) is None, repr(_ff_past),
)


def _ff_handed(solved_min):
    """The hand-overs one cycle's read makes, and the plan's stamp after it in minutes from now; ``solved_min`` likewise."""
    c = _SlCoord(FakeHass({}), _SlEntry(data={"tibber_token": "x", "weather_entity": "weather.home"}))
    if solved_min is not None:
        c._last_optimization = _FR_NOW + _sl_td(minutes=solved_min)
    hub, calls = c._pipeline.hub, []
    real = hub.hand_over
    hub.hand_over = lambda at: (calls.append(at), real(at))
    _sl_asyncio.run(c._update_current_state())
    stamp = c._last_optimization
    return len(calls), None if stamp is None else (stamp - _FR_NOW) / _sl_td(minutes=1)


_ep_dt.freeze(_FR_NOW)
try:
    _ff_hands = {m: _ff_handed(m) for m in (-30, 60, None)}
finally:
    _ep_dt.freeze(None)
R.check(
    "an ordinary cycle read leaves the plan's age alone, a clock set back hands the plan over once, no plan yet none",
    _ff_hands == {-30: (0, -30.0), 60: (1, 0.0), None: (0, None)}, repr(_ff_hands),
)

def _ff_fold(configured, target, recovering=False):
    """The floor published and the configured one beside it, both read from an entry that stores these figures."""
    away = _ff_aw.config_from_mapping({"away_temperature": target}).away_temperature
    state = _ff_aw.AwayState(active=True, target_temperature=away, setback_temperature=away, recovery_active=recovering)
    got = _ff_co._fold_away(state, _FfOptCfg.from_mapping({"min_temperature": configured}))
    return got.get("min_temperature"), got.get("configured_min_temperature")


_FF_NO, _FF_DEF = (None, None), (_ff_aw.DEFAULT_AWAY_TEMPERATURE, 20.0)
_ff_folds = {
    "bool target": _ff_fold(20.0, True), "nan target": _ff_fold(20.0, float("nan")), "no target": _ff_fold(20.0, None),
    "bool floor": _ff_fold(True, 10.0), "nan floor": _ff_fold(float("nan"), 10.0), "same": _ff_fold(16.0, 16.0),
    "target above": _ff_fold(16.0, 18.0), "recovering": _ff_fold(20.0, 16.0, recovering=True),
}
R.check(
    "a stored away target or lowest temperature that is no number, a boolean included, reads as its default where the "
    "entry is parsed, so the plan and the published floor never hold 1 degree (D7-s3-05); a setback publishes both floors",
    _ff_folds == {**dict.fromkeys(("bool target", "nan target", "no target"), _FF_DEF),
                  **dict.fromkeys(("bool floor", "nan floor"), (10.0, _in_const.DEFAULT_MIN_TEMP)),
                  **dict.fromkeys(("same", "target above", "recovering"), _FF_NO)}
    and _ff_fold(20.0, 15.0) == _ff_fold(20, 15) == (15.0, 20.0), repr(_ff_folds),
)

# --- D5-s4-07: a night window that ends at midnight
_FF_TWO = "10:00-11:00, 20:00-24:00"
_ff_day = {h: _qw_mod.next_gchv_window(datetime(2026, 6, 3, h, 30, tzinfo=UTC), _FF_TWO) for h in range(24)}
_ff_2130 = datetime(2026, 6, 3, 21, 30, tzinfo=UTC)
R.check(
    "the evening window ending at 24:00 is the pump's from 11:00 to midnight, the morning one's otherwise",
    _ff_day == {h: (20.0, 24.0) if h >= 11 else (10.0, 11.0) for h in range(24)}
    and _qw_mod.next_gchv_window(_ff_2130, "10:00-11:00, 20:00-00:00") == (20.0, 24.0), repr(_ff_day),
)
_ff_win = {s: _qw_mod.next_gchv_window(_ff_2130, s) for s in (
    "20:00-24:00", "10:00-11:00, 20:00-23:00", "22:00-06:00")}
R.check(
    "null: a single window, one ending before midnight and one across it keep their answers",
    _ff_win == {"20:00-24:00": (20.0, 24.0),
                "10:00-11:00, 20:00-23:00": (20.0, 23.0), "22:00-06:00": (22.0, 6.0)},
    repr(_ff_win),
)
_ff_mon = datetime(2026, 6, 1, 12, 0, tzinfo=UTC)
_ff_whole = [_qw_mod.next_gchv_window(_ff_mon, s) for s in ("Mo 00:00-24:00, Tu-Su 22:00-06:00", "00:00-24:00")]
_ff_fits = [_qw_mod.gchv_fits_pump(s) for s in ("00:00-24:00", "20:00-24:00", "22:00-06:00")]
R.check(
    "a whole day is no window the registers hold: the next one that is stands, and a row of it alone is not enforced",
    _ff_whole == [(22.0, 6.0), None] and _ff_fits == [False, True, True], f"{_ff_whole} {_ff_fits}",
)

# --- D6-s11-07: a draw measures the silent ceiling only while the pump is silent and running
_FF_SILENT = {_in_const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.silent", _in_const.CONF_POWER_ENTITY: "sensor.kw",
              _in_const.CONF_SILENT_MODE_FRACTION: 0.9}
_FF_HZ = {k: v for k, v in _FF_SILENT.items() if k != _in_const.CONF_POWER_ENTITY} | {
    _in_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz", _in_const.CONF_COMPRESSOR_FREQ_MAX_HZ: 100.0}


def _ff_cap(kw, flag="on", age=1.0, config=_FF_SILENT, polled=False):
    """The silent cap of a 4 kW pump, its draw ``kw`` (or Hz) and its silent flag ``flag`` stamped ``age`` min ago."""
    hass = FakeHass({"sensor.kw": _ff_at(str(kw), unit="kW"), "sensor.hz": _ff_at(str(kw), unit="Hz"),
                     **({} if flag is None else {"switch.silent": _ff_at(flag, age, polled)})})
    return round(_qw_mod.silent_cap_kw(config, hass.states.get, 4.0, reader=_InReader(hass, config, now=lambda: _FR_NOW)), 6)


_ff_caps = {
    "not silent": [_ff_cap(kw, "off") for kw in (0.02, 1.0, 2.6, 4.0)],
    "flag unread": [_ff_cap(2.6, None), _ff_cap(2.6, "unavailable"), _ff_cap(2.6, "on", 31, polled=True), _ff_cap(2.6, "on", -60)],
    "flag pushed on once": [_ff_cap(2.6, "on", 31), _ff_cap(2.6, "on", 420), _ff_cap(2.6, "off", 420)],
    "silent, standby": [_ff_cap(0.0), _ff_cap(0.02)],
    "silent, running": [_ff_cap(2.6), _ff_cap(1.0), _ff_cap(4.0)],
    "at 0.6 kW, half the minimum, and under it": [_ff_cap(kw, config={**_FF_SILENT, "heat_pump_min_power": 1.2}) for kw in (0.6, 0.59)],
    "by frequency": [_ff_cap(70, config=_FF_HZ), _ff_cap(70, "off", config=_FF_HZ), _ff_cap(0, config=_FF_HZ)],
}
R.check(
    "a pump outside silent mode, one whose silent flag is unread and one on standby leave the configured 0.9 x 4 kW; "
    "a silent running pump's draw is the ceiling, floored at 0.6",
    _ff_caps == {"not silent": [3.6] * 4, "flag unread": [3.6] * 4, "flag pushed on once": [2.6, 2.6, 3.6], "silent, standby": [3.6] * 2,
                 "silent, running": [2.6, 2.4, 4.0], "at 0.6 kW, half the minimum, and under it": [2.4, 3.6], "by frequency": [2.8, 3.6, 3.6]}, repr(_ff_caps),
)
_ff_snap = _qw_mod.state_snapshot(_FF_SILENT, FakeHass({"switch.silent": FakeState("on")}).states.get)
R.check("the what-if's snapshot carries the silent flag the ceiling reads", "switch.silent" in _ff_snap, repr(sorted(_ff_snap)))

# --- actuation-feedback r2: with no measurement the pump is not known to be off


def _ff_heat(kw=None, hz=None, commanded=0.0, rate=3.0, ceiling=None, first=()):
    """Active per 20-minute step of a tank rising ``rate`` degC/h, after the steps ``first`` rise with the meter at 0."""
    det, temp, out = ExternalHeatDetector(ExternalHeatConfig(enabled=True)), 45.0, []
    for i, (r, meter, on) in enumerate([*((r, 0.0, None) for r in first), *[(rate, kw, hz)] * 4]):
        temp += r / 3.0
        out.append(det.update(ExternalHeatObservation(
            now=_FR_NOW + _sl_td(minutes=20 * i), dhw_temp=temp, commanded_power_kw=commanded, measured_power_kw=meter,
            compressor_on=on, dhw_max_rise_c_per_h=ceiling)).active)
    return out


R.check(
    "meter unread and nothing commanded, a warming tank teaches no external heat; a meter at 0 still counts it",
    _ff_heat() == [False] * 4 and _ff_heat(kw=0.0) == [False, False, True, True], f"{_ff_heat()} {_ff_heat(kw=0.0)}",
)
R.check(
    "the frequency sensor answers where no meter does, the meter wins over it, and a commanded draw reads as running",
    _ff_heat(hz=False) == [False, False, True, True] and _ff_heat(hz=True) == [False] * 4
    and _ff_heat(kw=0.0, hz=True) == [False, False, True, True] and _ff_heat(kw=3.0, hz=False) == [False] * 4
    and _ff_heat(commanded=3.0) == [False] * 4, "",
)
_ff_idle = [ExternalHeatObservation(now=_FR_NOW, measured_power_kw=m, compressor_on=on, commanded_power_kw=c).pump_idle(0.2)
            for m, on, c in ((0.2, None, 3.0), (0.21, False, 0.0), (None, True, 0.0), (None, False, 3.0),
                             (None, None, 0.21), (None, None, 0.2), (None, None, 0.0))]
R.check(
    "pump_idle: a meter at the idle draw is off and above it on, then the frequency class, then a commanded draw is on; "
    "nothing measured and nothing commanded is unknown",
    _ff_idle == [True, False, False, True, False, None, None], repr(_ff_idle),
)
R.check(
    "a rise past what the pump can deliver is evidence with the pump unknown, and a slower one is not",
    _ff_heat(rate=20.0, ceiling=8.0) == [False, False, True, True] and _ff_heat(rate=9.0, ceiling=8.0) == [False] * 4, "",
)
_ff_hold, _ff_drop = _ff_heat(first=(3.0,) * 3), _ff_heat(first=(3.0,) * 3, rate=0.0)
R.check(
    "an unknown pump is no evidence against a fire either: a rise holds it, and a tank that stops warming, or one a running pump warms, releases it",
    _ff_hold == [False, False, True, True, True, True, True]
    and _ff_drop == _ff_heat(kw=3.0, first=(3.0,) * 3) == [False, False, True, True, False, False, False],
    f"{_ff_hold} {_ff_drop}",
)
_ep_dt.freeze(_FR_NOW)
try:
    _ff_seen = {}
    for _ff_hz in ("0", "60", "unavailable", None):
        _ff_c = _SlCoord(FakeHass({} if _ff_hz is None else {"sensor.hz": _ff_at(_ff_hz)}), _SlEntry(data={
            "tibber_token": "x", **({} if _ff_hz is None else {_in_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"})}))
        _ff_obs = []
        _ff_c._external_heat.update = lambda obs, real=_ff_c._external_heat.update, out=_ff_obs: out.append(obs) or real(obs)
        _ff_c._update_external_heat_detection(_nh_cm._live_reader(_ff_c))
        _ff_seen[_ff_hz] = _ff_obs[0].compressor_on
finally:
    _ep_dt.freeze(None)
R.check(
    "the coordinator hands the detector the frequency sensor's class: 0 Hz off, 60 Hz on, else unknown",
    _ff_seen == {"0": False, "60": True, "unavailable": None, None: None}, repr(_ff_seen),
)

# --- the horizon's step times are walked for Open-Meteo only
def _ff_forecast(client):
    """The horizon with ``client`` as Open-Meteo, and the step-time walks the overlay asked for."""
    c = _SlCoord(FakeHass({}), _SlEntry(data={"tibber_token": "x", "weather_entity": "weather.home"}))
    c._price_feed.rows = [{"starts_at": (_FR_NOW + _sl_td(hours=h)).isoformat(), "total": 1.0} for h in range(24)]
    c._open_meteo = client
    walks, real = [], _ff_om.utc_step_starts
    _ff_om.utc_step_starts = lambda *a: walks.append(a[1]) or real(*a)
    try:
        return c._forecast_arrays(_FR_NOW), walks
    finally:
        _ff_om.utc_step_starts = real


class _FfSky(_SlSky):
    available = True

    def humidity_for(self, start, step):
        return 71.0

    def snowfall_for(self, start, step):
        return 0.5


_ep_dt.freeze(_FR_NOW)
try:
    _ff_bare, _ff_bare_walks = _ff_forecast(None)
    _ff_sky, _ff_sky_walks = _ff_forecast(_FfSky(100.0))
    _ff_silent, _ff_silent_walks = _ff_forecast(_SlSky(None))
finally:
    _ep_dt.freeze(None)
R.check(
    "without Open-Meteo, or before its first answer, no step time is worked out for the overlay; with it humidity and snowfall are overlaid",
    _ff_bare_walks == _ff_silent_walks == [] and len(_ff_bare.prices) > 0 and not _ff_bare.snowfall.any()
    and _ff_sky_walks == [len(_ff_sky.prices)] and set(_ff_sky.humidity) == {71.0} and set(_ff_sky.snowfall) == {0.5},
    f"{_ff_bare_walks} {_ff_sky_walks} {set(_ff_sky.humidity)}",
)

# --- #4490: the peak guard's meter event reads its state under the reader's rules


def _ff_event(state, **config):
    """The kW the peak tracker folds from one meter event carrying ``state``, or ``None`` when it is refused."""
    c = _SlCoord(FakeHass({}), _SlEntry(data={
        "tibber_token": "x", "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 50.0, **config}))
    folded = []
    c._peak_tracker.observe = lambda now, kw, tariff, dt_hours=None: folded.append(kw)
    c._spawn = lambda coro: coro.close()
    c._on_power_event(_qs_NS(data={"new_state": state}))
    return folded[0] if folded else None


_FF_HOUSE, _FF_PUMP = {"house_power_entity": "sensor.house"}, {_in_const.CONF_POWER_ENTITY: "sensor.hp"}
_ep_dt.freeze(_FR_NOW)
try:
    _ff_events = {
        "live": _ff_event(_ff_at("3000", unit="W"), **_FF_HOUSE), "pump only": _ff_event(_ff_at("3", unit="kW"), **_FF_PUMP),
        "exporting": _ff_event(_ff_at("-2", unit="kW"), **_FF_HOUSE), "stopped": _ff_event(_ff_at("3", 180, True, "kW"), **_FF_HOUSE),
        "ahead": _ff_event(_ff_at("3", -60, unit="kW"), **_FF_HOUSE), "watchdog off": _ff_event(
            _ff_at("3", 180, True, "kW"), staleness_watchdog_enabled=False, **_FF_HOUSE),
    }
finally:
    _ep_dt.freeze(None)
R.check(
    "a meter event stamped ahead or three hours old on a polling meter is no reading; a live one folds, signed (#4490)",
    _ff_events == {"live": 3.0, "pump only": 3.0, "exporting": -2.0, "stopped": None, "ahead": None, "watchdog off": 3.0},
    repr(_ff_events),
)

# --- D12 matrix: the group's inputs lost, live and unconfigured on each supported setup
_FF_SETUPS = {
    "no hot water, one zone": {"dhw_enabled": False}, "separate tanks, one zone": {"dhw_enabled": True, "buffer_tank_volume": 300.0},
    "separate tanks, two zones": {"dhw_enabled": True, "buffer_tank_volume": 300.0, "two_zone_mode": "on"},
    "combi tank": {"dhw_enabled": True, "buffer_tank_volume": 300.0, "combi_store": "layered",
                   "dhw_combi_tank_type": "internal_coil", "mixing_valve_mode": "smart_read"},
    "hybrid": {"dhw_enabled": True, "hybrid_source_enabled": True}, "several rooms": {"room_temperature_entities": ["sensor.a", "sensor.b"]},
}
_FF_BASE_KEYS = {_in_const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.ret", _in_const.CONF_DHW_INLET_ENTITY: "sensor.inlet",
                 _in_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}
_ff_rows = {}
_ep_dt.freeze(_FR_NOW)
try:
    for _ff_name, _ff_setup in _FF_SETUPS.items():
        _ff_room = {"sensor.a": _ff_at("21", unit="°C"), "sensor.b": _ff_at("20", unit="°C")}
        _ff_row = []
        for _ff_keys, _ff_states in (
            (_FF_BASE_KEYS, {e: FakeState("unavailable") for e in _FF_BASE_KEYS.values()}),
            (_FF_BASE_KEYS, {"sensor.ret": _ff_at("27", unit="°C"), "sensor.inlet": _ff_at("8", unit="°C"), "sensor.hz": _ff_at("50")}),
            ({}, {}),
        ):
            _ff_d = _ff_coord({**_ff_setup, **_ff_keys}, {**_ff_room, **_ff_states})._build_data_dict()
            _ff_row.append((_ff_d["problem_inputs"], _ff_d["floor_return_temperature"]))
        _ff_rows[_ff_name] = _ff_row
finally:
    _ep_dt.freeze(None)
R.check(
    "on each supported setup lost inputs are named and hold no value, live ones are read, and with none configured nothing is said",
    all(row == [(sorted(_FF_BASE_KEYS.values()), None), ([], 27.0), ([], None)] for row in _ff_rows.values()), repr(_ff_rows),
)


R.section("R12-SEAM-actuation-lifecycle: an unreadable record is told once, and a fee notice goes with its fee")
import asyncio as _al_asyncio  # noqa: E402
import json as _al_json  # noqa: E402
import logging as _al_logging  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from unittest import mock as _al_mock  # noqa: E402

from harness import FakeEntry  # noqa: E402
from homeassistant.helpers import storage as _al_disk  # noqa: E402
from plants import _LC_DATA  # noqa: E402

from heatpump_optimizer import coordinator as _al_cm  # noqa: E402
from heatpump_optimizer import duty_switch as _al_ds  # noqa: E402
from heatpump_optimizer import room_record as _al_rr  # noqa: E402
from heatpump_optimizer.store import QuarantiningStore as _AlStore  # noqa: E402

_AlCoord = _al_cm.HeatPumpOptimizerCoordinator
_AL_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)


def _al_logged(run):
    """(``run()``, the package's log records of it as (level, text))."""
    seen, tap, log = [], _al_logging.Handler(), _al_logging.getLogger("heatpump_optimizer")
    tap.emit = lambda record: seen.append((record.levelno, record.getMessage()))
    log.addHandler(tap)
    try:
        return run(), seen
    finally:
        log.removeHandler(tap)


def _al_fees(coord):
    coord._price_feed.rows, coord._price_feed.known_for = [1], lambda starts: [1.0] * len(starts)
    prices = coord._price_series(8, _AL_T0, 0)[0]
    return prices.tolist(), sorted(i[1] for i in getattr(coord.hass, "issues", []) if i[1].startswith("grid_fee"))


def _al_fee_case(before, after):
    """The planning prices and the fee notices under ``before``, then under ``after`` on the reloaded entry."""
    first = _AlCoord(FakeHass({"sensor.fee": FakeState("0.1")}), FakeEntry(data={**_LC_DATA, **before}))
    was = _al_fees(first)
    then = _AlCoord(first.hass, FakeEntry(data={**_LC_DATA, **after}))
    return was, _al_fees(then)


_AL_BAD = {"grid_fee_mode": "rules", "grid_fee_rules": "= 25", "grid_fee_fixed": -1.0}
for _al_name, _al_after, _al_left, _al_price in (
    ("the mode set to none", {**_AL_BAD, "grid_fee_mode": "none"}, [], 1.0),
    ("no rule and no fixed fee", {"grid_fee_mode": "rules", "grid_fee_rules": "", "grid_fee_fixed": 0.0}, [], 1.0),
    ("control: a plausible fee", {"grid_fee_mode": "rules", "grid_fee_rules": "= 0.25"}, [], 1.25),
    ("control: the same fee", _AL_BAD, ["grid_fee_magnitude", "grid_fee_sign"], 25.0),
):
    _al_was, _al_now = _al_fee_case(_AL_BAD, _al_after)
    R.check(f"the grid fee's notices follow the stored fee: {_al_name} (#3796)",
            _al_was[1] == ["grid_fee_magnitude", "grid_fee_sign"] and _al_now == ([_al_price] * 8, _al_left),
            f"{_al_was} -> {_al_now}")
_al_reads = []
with _al_mock.patch.object(_al_cm, "_grid_fee_entity_value", lambda *_a: _al_reads.append(1) or 0.1):
    _al_none = _al_fee_case({"grid_fee_mode": "none"}, {"grid_fee_mode": "none"})
    _al_none_reads = len(_al_reads)
    _al_ent = _al_fee_case({"grid_fee_mode": "none"}, {"grid_fee_mode": "entity", "grid_fee_entity": "sensor.fee"})
R.check("an inactive fee layer reads no fee entity; control: the entity mode reads it once a series",
        _al_none_reads == 0 and len(_al_reads) == 1 and _al_ent[1][0] == [1.1] * 8, f"{_al_none_reads} {_al_reads}")


def _al_store_runs(kind, passes=5):
    """(loads, WARNINGs naming the store, loaded, document intact) of ``passes`` passes on one stored document."""
    key, out = f"al_{kind}", {}
    for name, make in (("duty", "duty_switch"), ("room", "room_history")):
        hass, store_key = FakeHass({}), f"{key}_{make}"
        store = _AlStore(hass, 1, store_key)
        body = _al_json.dumps({})
        _al_disk._DISK[store_key], _al_disk._VERSIONS[store_key] = body, 2 if kind == "newer" else 1
        loads, real = [], store.async_load

        async def load(real=real, loads=loads):
            loads.append(1)
            return await real()
        store.async_load = load
        if name == "duty":
            rec = _al_ds.record_for(_AlCoord(hass, FakeEntry(entry_id=key, data=_LC_DATA)))
            rec.store, rec.dirty = store, True  # a save is owed
            note = lambda rec=rec: _al_ds.note_pass(rec, _AL_T0, _al_ds.SwitchContext())  # noqa: E731
        else:
            rec = SimpleNamespace(store=store, loaded=False, history=None)

            async def note(rec=rec):  # as ``async_note_cycle`` calls it
                if not rec.loaded:
                    await _al_rr._load(rec, _AL_T0)

        async def run(note=note):
            for _ in range(passes):
                try:
                    await note()
                except Exception:  # noqa: BLE001 - counted by the loaded flag
                    pass
        broken = _al_mock.patch.object(_al_disk.Store, "async_load", side_effect=OSError("disk"))
        with broken if kind == "raises" else _al_mock.patch.dict({}):
            _none, recs = _al_logged(lambda: _al_asyncio.run(run()))
        out[name] = (len(loads), len([t for lvl, t in recs if lvl >= _al_logging.WARNING and store_key in t]),
                     bool(rec.loaded), _al_disk._DISK[store_key] == body)
    return out


_al_newer, _al_raises, _al_well = (_al_store_runs(k) for k in ("newer", "raises", "well"))
R.check("a duty-switch record a newer release wrote, or one that cannot be read, is read and told once, and the "
        "learner starts from nothing without touching the file; null: a healthy one is read once and told of never "
        "(#4485)",
        _al_newer["duty"] == (1, 1, True, True) and _al_raises["duty"] == (1, 1, True, True)
        and _al_well["duty"][:3] == (1, 0, True), f"{_al_newer} {_al_raises} {_al_well}")
R.check("the room history, which reads again each cycle, tells its unreadable version once too",
        _al_newer["room"] == (5, 1, False, True) and _al_well["room"][:3] == (1, 0, True), f"{_al_newer} {_al_well}")


_al_snap = {}
for _al_kind in ("newer", "well"):
    _al_rec = _al_ds.record_for(_AlCoord(FakeHass({}), FakeEntry(entry_id=f"al_snap_{_al_kind}", data=_LC_DATA)))
    _al_disk._DISK[_al_rec.store._key], _al_disk._VERSIONS[_al_rec.store._key] = "{}", 2 if _al_kind == "newer" else 1
    _al_asyncio.run(_al_ds.async_load(_al_rec))
    _al_snap[_al_kind] = _al_rec.loaded, _al_ds.learned_payload(_al_rec) is None
R.check("the weekly snapshot takes no learner that stands in for an unread record; null: it takes one that was read",
        _al_snap == {"newer": (True, True), "well": (True, False)}, str(_al_snap))


def _al_told(versions):
    """The WARNINGs of one store read once at each stored version, on one Home Assistant run."""
    store = _AlStore(FakeHass({}), 1, "al_told_duty_switch")

    async def run():
        for version in versions:
            _al_disk._DISK["al_told_duty_switch"], _al_disk._VERSIONS["al_told_duty_switch"] = "{}", version
            try:
                await store.async_load()
            except Exception:  # noqa: BLE001 - the version it does not read
                pass
    return len([t for lvl, t in _al_logged(lambda: _al_asyncio.run(run()))[1] if lvl >= _al_logging.WARNING])


R.check("a version told once is told again after a read that landed; null: not while it stands",
        (_al_told((2, 2, 1, 2)), _al_told((2, 2, 2)), _al_told((1, 1))) == (2, 1, 0),
        f"{_al_told((2, 2, 1, 2))} {_al_told((2, 2, 2))} {_al_told((1, 1))}")

R.section("R12-SEAM-actuation-feedback part 1b: the cycle's mean draw (cycle_draw)")

# One power-meter reading at the cycle's end stood for the whole half hour in
# the slab estimate, the fabric learners' interval power and the settled cost.
# The real refresh runs here on a minute-by-minute pump: ``draw(minute)`` is
# its kW, ``None`` a meter that reads nothing, and only a change is an event,
# as Home Assistant sends them. ``base`` is the reading alone, as before.
from homeassistant.util import dt as _cd_dt  # noqa: E402
from plants import _R9F13_NOW as _CD_T0, _r9f13_make as _cd_make  # noqa: E402
from heatpump_optimizer import const as _cd_const  # noqa: E402
from heatpump_optimizer import cycle_draw as _cd  # noqa: E402
from heatpump_optimizer import coordinator as _cd_coordinator  # noqa: E402

_CD_IDS = iter(range(10_000))


def _cd_minutes(draw, cycles):
    """What the pump drew in each cycle, kWh over its metered hours, kW: the trace's own mean."""
    out = []
    for k in range(cycles):
        metered = [kw for m in range(30 * k, 30 * k + 30) if (kw := draw(m)) is not None]
        out.append(sum(metered) / len(metered) if metered else None)
    return out


async def _cd_drive(draw, cycles, config, states, asked, solve, unit, events):
    hass, _entry, c = _cd_make(f"cycle_draw_{next(_CD_IDS)}", {
        _cd_const.CONF_POWER_ENTITY: "sensor.p", **config})
    slabs, intervals, told = [], [], []
    closing = learners_of(c)._close_interval
    learners_of(c)._close_interval = lambda: intervals.append(closing()) or intervals[-1]
    if not solve:
        async def _no_solve():
            return None
        c.async_run_optimization = _no_solve
    held = object()
    for minute in range(30 * cycles + 1):
        now = _CD_T0 + timedelta(minutes=minute)
        _cd_dt.freeze(now)
        kw = draw(minute)
        if kw != held:
            held = kw
            text = "unavailable" if kw is None else str(kw * 1000.0 if unit == "W" else kw)
            hass.states.set("sensor.p", FakeState(text, unit=unit, last_updated=now))
            for ids, heard in list(getattr(hass, "state_listeners", ())) if events else ():
                if "sensor.p" in ids:
                    heard(SimpleNamespace(data={"entity_id": "sensor.p", "new_state": hass.states.get("sensor.p")}))
        hass.states.get("sensor.p").last_reported = now
        if minute % 30:
            continue
        for entity, value in {"sensor.indoor": ("21.0", None), "sensor.outdoor": ("-3.0", None), **states}.items():
            text = value[0](minute / 60.0) if callable(value[0]) else value[0]
            hass.states.set(entity, FakeState(text, unit=value[1], last_updated=now, attributes=dict(*value[2:])))
        if asked is not None:
            c._current_action = {"power": asked, "dhw_power": 0.0, "mode": "space_heating"}
        await c._async_update_data()
        slabs.append(c._ctx._current_state.slab_temperature)
        told.append(_cd.mean_kw(c, c._measured_power))
    samples = list(c._accuracy.samples)
    result = c._optimization_result
    return SimpleNamespace(
        coord=c, hass=hass, slabs=slabs, told=told[1:], powers=[None if i is None else i.power for i in intervals[1:]],
        drawn=[s.actual_power_kw for s in samples], costs=[s.actual_cost for s in samples],
        kwh=c._energy_totals["total_energy_kwh"],
        plan=None if result is None else (list(result.power_schedule), list(result.room_temp_trajectory)))


def _cd_run(draw, cycles=2, *, config=None, states=None, asked=None, solve=False, unit="kW", events=True):
    """One coordinator through ``cycles`` refreshes; ``solve`` runs the real plan, else ``asked`` kW stands."""
    try:
        return asyncio.run(_cd_drive(draw, cycles, config or {}, states or {}, asked, solve, unit, events))
    finally:
        _cd_dt.freeze(None)


def _cd_near(got, want, tol=1e-9):
    return len(got) == len(want) and all(g is not None and w is not None and abs(g - w) <= tol for g, w in zip(got, want))


#: The pump runs the first 20 minutes of each half hour and rests at the read; and the reverse.
def _cd_rests(minute):
    return 2.0 if minute % 30 < 20 and minute % 30 else 0.05


def _cd_rises(minute):
    return 2.0 if minute % 30 >= 20 or not minute % 30 else 0.05


for _cd_name, _cd_draw in (("rests at every read", _cd_rests), ("runs at every read", _cd_rises)):
    _cd_true = _cd_minutes(_cd_draw, 2)
    _cd_got = _cd_run(_cd_draw, asked=round(_cd_true[0], 2))
    _cd_even = _cd_run(lambda _m, kw=_cd_true[0]: kw, asked=round(_cd_true[0], 2))
    R.check(f"the settled interval of a pump that {_cd_name} holds the cycle's mean draw, not the one reading",
            _cd_near(_cd_got.drawn, _cd_true), f"{_cd_got.drawn} against {_cd_true}, read {_cd_draw(30)}")
    R.check(f"its kWh and its cost are that mean's over the cycle ({_cd_name})",
            abs(_cd_got.kwh - 0.5 * sum(_cd_true)) < 1e-9 and _cd_near(_cd_got.costs, _cd_even.costs),
            f"{_cd_got.kwh} kWh, {_cd_got.costs} against {_cd_even.costs}")
    R.check(f"the fabric learners replay that mean as the interval's power ({_cd_name})",
            _cd_near(_cd_got.powers, _cd_true), f"{_cd_got.powers} against {_cd_true}")
    R.check(f"the slab estimate advances as under a steady meter of the same energy ({_cd_name})",
            # Not bit for bit: the COP learner judges the reading itself, so the steady pump may teach it a sample.
            _cd_near(_cd_got.slabs, _cd_even.slabs, 1e-3), f"{_cd_got.slabs} against {_cd_even.slabs}")

# The reviewer's count (design-verdict, part 2): of 96 one-hour runs, each read
# at six places in its half hour, 4 to 5 had under half their draw told to the
# solver. Four one-hour runs of a pump that ramps, runs and cycles, sixteen
# offsets: told is what the readers get, summed over the cycles the run touches.
_CD_RUNS = (  # (kW, minutes) legs of one run, the last a rest
    ((1.8, 60),), ((2.6, 22), (0.1, 38)), ((3.0, 12), (0.1, 18), (3.0, 12), (0.1, 18)), ((2.2, 40), (0.1, 20)))


def _cd_one_run(legs, offset):
    ends, at = [], offset
    for kw, minutes in legs:
        at += minutes
        ends.append((at, kw))
    return lambda m: 0.0 if m < offset else next((kw for end, kw in ends if m < end), 0.0)


def _cd_told(legs, offset, reading_only):
    """(kWh told, kWh drawn) of one run across the three cycles after ``offset`` minutes into the first."""
    draw = _cd_one_run(legs, offset)
    cycle = _cd.CycleDraw()
    told, held = 0.0, object()
    for minute in range(121):
        at, kw = _CD_T0 + timedelta(minutes=minute), draw(minute)
        if kw != held and not reading_only:
            cycle.note(at, kw)
        held = kw
        if minute % 30 == 0:
            cycle.close(at, kw)
            told += 0.0 if minute == 0 else 0.5 * (kw if reading_only else cycle.closed)
    return told, sum(draw(m) for m in range(120)) / 60.0


def _cd_wrong(reading_only):
    rows = [_cd_told(legs, offset, reading_only) for legs in _CD_RUNS for offset in range(0, 48, 2)]
    return len(rows), sum(told < 0.5 * drew for told, drew in rows), max(abs(told - drew) for told, drew in rows)


_cd_before, _cd_after = _cd_wrong(True), _cd_wrong(False)
R.check("of 96 one-hour runs none has under half its draw told, and each is told whole",
        _cd_after[0] == 96 and _cd_after[1] == 0 and _cd_after[2] < 1e-9, f"{_cd_after}")
R.check("null control: the closing reading alone tells under half of some of the same 96 runs",
        _cd_before[0] == 96 and _cd_before[1] > 0, f"{_cd_before}")

# Gaps, an unread meter, a cycle's first reading and a clock put back.


def _cd_gap(minute):
    return None if 5 <= minute % 30 < 25 else 1.0 if minute % 30 < 5 else 3.0


_cd_gapped = _cd_run(_cd_gap, asked=2.0)
R.check("a meter silent for 20 of 30 minutes: the mean is of the metered ten, the gap neither zero nor the last value",
        _cd_near(_cd_gapped.drawn, [2.0, 2.0]), f"{_cd_gapped.drawn}")
_cd_dead = _cd_run(lambda m: None if m >= 30 else 2.0, asked=2.0)
R.check("an unread meter behaves as before: a cycle whose closing read fails has no measured draw and no cost",
        _cd_dead.drawn == [None, None] and _cd_dead.costs == [None, None] and _cd_dead.powers == [None, None],
        f"{_cd_dead.drawn} {_cd_dead.costs} {_cd_dead.powers}")
_cd_back = _cd_run(lambda m: None if m < 60 else 1.4, asked=1.4)
R.check("the first reading after a cycle with none stands for its cycle, as before",
        _cd_back.drawn == [None, 1.4], f"{_cd_back.drawn}")
_cd_clock = _cd.CycleDraw()
_cd_clock.note(_CD_T0, 1.0)
_cd_clock.note(_CD_T0 - timedelta(minutes=10), 5.0)
_cd_clock.close(_CD_T0 - timedelta(minutes=5), 5.0)
_cd_clock.note(_CD_T0 - timedelta(minutes=4), 1.0)
_cd_clock.note(_CD_T0 - timedelta(minutes=9), 3.0)
_cd_clock.close(_CD_T0 - timedelta(minutes=8), 3.0)
R.check("a reading stamped before the last credits no time to it",
        _cd_near([_cd_clock.closed], [4.0]), f"{_cd_clock.closed}")
_cd_brief = _cd.CycleDraw()
for _cd_at, _cd_kw in ((0.0, 1.0), (0.5, 3.0), (1.0, 9.0)):
    _cd_brief.note(_CD_T0 + timedelta(seconds=_cd_at), _cd_kw)
_cd_brief.close(_CD_T0 + timedelta(seconds=1), 9.0)
_cd_first = _cd.CycleDraw()
_cd_first.note(_CD_T0, 0.05)
_cd_first.close(_CD_T0 + timedelta(minutes=30), 0.05)
R.check("one reading held all cycle is its own mean bit for bit, on a cycle just made too",
        _cd_first.closed == 0.05, f"{_cd_first.closed}")
R.check("readings half a second apart are weighted by their half seconds", _cd_brief.closed == 2.0,
        f"{_cd_brief.closed}")
_cd_Unread = type("_cd_Unread", (), {})  # a coordinator before its first cycle
R.check("before a cycle has closed the reading is its own mean, and none stays none; after one its mean is told",
        _cd.mean_kw(_cd_Unread(), 7.5) == 7.5 and _cd.mean_kw(_cd_Unread(), None) is None
        and _cd.mean_kw(_cd_gapped.coord, 7.5) == _cd_gapped.drawn[-1],
        f"{_cd.mean_kw(_cd_gapped.coord, 7.5)}")
_cd_idle = _cd_run(_cd_rests, asked=0.0)
R.check("a cycle the plan asked nothing of has a predicted cost of nothing",
        [x.predicted_cost for x in _cd_idle.coord._accuracy.samples] == [0.0, 0.0],
        f"{[x.predicted_cost for x in _cd_idle.coord._accuracy.samples]}")
_cd_quiet = _cd_run(lambda m: 1.0 + m // 30, asked=1.3, events=False)
R.check("a change the owner did not hear leaves the closing reading for its cycle, as before",
        _cd_quiet.drawn == [2.0, 3.0], f"{_cd_quiet.drawn}")

# The null controls on the real solve: what a constant meter says is what it said before.
_cd_reading = _cd_coordinator.cycle_draw


def _cd_solved(draw, solve=True, **kw):
    """One run with the mean, and one with the closing reading alone, as before this owner."""
    with_mean = _cd_run(draw, 2, solve=solve, **kw)
    _cd_coordinator.cycle_draw = SimpleNamespace(
        attach=lambda *_a: None, detach=lambda _c: None, draw_of=_cd.draw_of, mean_kw=lambda _c, reading: reading)
    try:
        return with_mean, _cd_run(draw, 2, solve=solve, **kw)
    finally:
        _cd_coordinator.cycle_draw = _cd_reading


_cd_flat = _cd_solved(lambda _m: 1.37)
R.check("null control: a meter constant over the cycle gives the same plan, slab and cost bit for bit",
        _cd_flat[0].plan is not None and _cd_flat[0].plan == _cd_flat[1].plan
        and _cd_flat[0].slabs == _cd_flat[1].slabs and _cd_flat[0].costs == _cd_flat[1].costs,
        f"{_cd_flat[0].slabs} {_cd_flat[1].slabs}")
_cd_moved = _cd_solved(_cd_rests)
R.check("positive control: a pump that rests at the read is planned otherwise than on the reading alone",
        _cd_moved[0].plan != _cd_moved[1].plan and _cd_moved[0].slabs[-1] > _cd_moved[1].slabs[-1] + 0.3,
        f"{_cd_moved[0].slabs} {_cd_moved[1].slabs}")
_cd_heat = _cd_solved(_cd_rests, config={_cd_const.CONF_THERMAL_POWER_ENTITY: "sensor.q"},
                      states={"sensor.q": ("4.0", "kW")})
R.check("null control: a house whose heat is measured keeps its plan and slab bit for bit under a varying meter",
        _cd_heat[0].plan == _cd_heat[1].plan and _cd_heat[0].slabs == _cd_heat[1].slabs,
        f"{_cd_heat[0].slabs} {_cd_heat[1].slabs}")
_cd_floor = _cd_solved(_cd_rests, config={_cd_const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.ret"},
                       states={"sensor.ret": ("27.0", None)})
R.check("null control: a house with a floor-return sensor keeps its slab bit for bit under a varying meter",
        _cd_floor[0].slabs == _cd_floor[1].slabs, f"{_cd_floor[0].slabs} {_cd_floor[1].slabs}")

# D12's combination matrix over the axes the mean reaches: each house form with
# a pump resting at the read. The settled draw is the mean in every one.
_CD_HOUSES = {
    "one zone, no tank": ({}, {}),
    "two zones": ({_cd_const.CONF_TWO_ZONE_MODE: "on"}, {}),
    "hot water with a probe": ({_cd_const.CONF_DHW_ENABLED: True, _cd_const.CONF_DHW_TEMP_ENTITY: "sensor.dhw"},
                              {"sensor.dhw": ("48.0", "°C")}),
    "two zones and hot water": ({_cd_const.CONF_TWO_ZONE_MODE: "on", _cd_const.CONF_DHW_ENABLED: True,
                                 _cd_const.CONF_DHW_TEMP_ENTITY: "sensor.dhw"}, {"sensor.dhw": ("48.0", "°C")}),
    "a heat-energy counter": ({_cd_const.CONF_HEAT_ENERGY_ENTITY: "sensor.heat"},
                              {"sensor.heat": (lambda h: f"{1000.0 + 4.0 * h:.3f}", "kWh")}),
    "a floor-return sensor": ({_cd_const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.ret"}, {"sensor.ret": ("27.0", None)}),
    "a house meter beside the pump's": ({_cd_const.CONF_HOUSE_POWER_ENTITY: "sensor.house"}, {"sensor.house": ("3.0", "kW")}),
    "radiators": ({_cd_const.CONF_UPPER_EMITTER: "radiators", _cd_const.CONF_SLAB_THERMAL_MASS: 0.5}, {}),
    "a buffer tank": ({_cd_const.CONF_BUFFER_TANK_VOLUME: 300.0}, {}),
    "hot water without a probe": ({_cd_const.CONF_DHW_ENABLED: True}, {}),
}
for _cd_name, (_cd_config, _cd_states) in _CD_HOUSES.items():
    _cd_got = _cd_run(_cd_rests, config=_cd_config, states=_cd_states, asked=1.3)
    R.check(f"matrix, {_cd_name}: the settled draw is the cycle's mean",
            _cd_near(_cd_got.drawn, _cd_minutes(_cd_rests, 2)), f"{_cd_got.drawn}")
# The slab each of these houses carries, within 1 % of the way from the closing
# reading's to a steady meter's of the same energy: the COP learner still judges the reading.
_CD_GROUPS = ({_cd_const.CONF_ZONE_GROUPS: [
    {"group_id": "top", "label": "Top", "emitter_kind": "direct", "emitter_share": 0.4, "ua_share": 0.5,
     "thermal_mass_kwh_per_k": 3.0, "sensor_entity": "sensor.top", "adjacency": [["ground", 0.3]]},
    {"group_id": "ground", "label": "Ground", "emitter_kind": "slab", "emitter_share": 0.6, "ua_share": 0.5,
     "thermal_mass_kwh_per_k": 8.0, "slab_mass_kwh_per_k": 5.0, "slab_transfer_kw_per_k": 0.8,
     "sensor_entity": "sensor.ground"}]}, {"sensor.top": ("21.0", None), "sensor.ground": ("21.0", None)})


def _cd_carried(run):
    """The zone groups' own slabs as the last cycle left them, else the house's one."""
    zones = learners_of(run.coord)._last_house_sample.zone_slab_temperatures
    return [run.slabs[-1]] if zones is None else list(zones)


for _cd_name, (_cd_config, _cd_states), _cd_asked in (
        ("zone groups", _CD_GROUPS, 1.3), ("zone groups, an interval the learners refuse", _CD_GROUPS, 0.1),
        *((name, _CD_HOUSES[name], 1.3) for name in ("radiators", "a buffer tank", "hot water without a probe"))):
    _cd_kw = {"config": _cd_config, "states": _cd_states, "asked": _cd_asked}
    _cd_got, _cd_was = (_cd_carried(run) for run in _cd_solved(_cd_rests, solve=False, **_cd_kw))
    _cd_even = _cd_carried(_cd_run(lambda _m: _cd_minutes(_cd_rests, 1)[0], **_cd_kw))
    R.check(f"matrix, {_cd_name}: the carried slab follows the cycle's mean",
            len(_cd_got) == (2 if "zone" in _cd_name else 1) and _cd_got[-1] > _cd_was[-1] + 0.3
            and _cd_near(_cd_got, _cd_even, 0.01 * (_cd_got[-1] - _cd_was[-1])), f"{_cd_got}, steady {_cd_even}, on the reading {_cd_was}")

# An element on the pump's meter: seen only between two reads, at every read
# (the latch), or named by a backup heater's flag. Its energy is in the mean;
# once it is known the slab takes no metered draw, as before.
_CD_FLAG = {"config": {_cd_const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY: "binary_sensor.backup"},
            "states": {"binary_sensor.backup": ("on", None)}}
for _cd_name, _cd_draw, _cd_kw, _cd_latched in (
        ("between two reads", lambda m: _cd_rests(m) + (6.0 if 5 <= m % 30 < 10 else 0.0), {}, False),
        ("at every read", lambda m: 8.0 if m % 30 < 10 else 2.0, {}, True),
        ("beside its flag", lambda m: _cd_rests(m) + (6.0 if 5 <= m % 30 < 10 else 0.0), _CD_FLAG, False)):
    _cd_got, _cd_was = _cd_solved(_cd_draw, solve=False, asked=2.0, **_cd_kw)
    R.check(f"matrix, an element on the pump's meter {_cd_name}: the settled draw is the cycle's mean",
            _cd_near(_cd_got.drawn, _cd_minutes(_cd_draw, 2)) and _cd_got.coord._immersion.active is _cd_latched,
            f"{_cd_got.drawn} {_cd_got.coord._immersion.active}")
    if _cd_latched or _cd_kw:
        R.check(f"matrix, an element {_cd_name} is no heat of the pump's: the slab is the closing reading's bit for bit",
                _cd_got.slabs == _cd_was.slabs, f"{_cd_got.slabs} {_cd_was.slabs}")

# Cooling stays as it was: the pump heats no room, so the slab takes no draw,
# the learners are frozen and nothing is settled, whatever the meter reads.
_CD_COOL = {"config": {_cd_const.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode"},
            "states": {"select.mode": ("Cooling", None, {"options": ["Heating", "Cooling", "DHW"]})}}
_cd_got, _cd_was = _cd_solved(_cd_rests, **_CD_COOL)
R.check("matrix, cooling: plan, slab, learners and settlement are the closing reading's bit for bit",
        _cd_got.coord._pump_signals.mode.cooling and _cd_got.plan is not None and _cd_got.plan == _cd_was.plan
        and _cd_got.slabs == _cd_was.slabs and _cd_got.powers == _cd_was.powers == [None, None]
        and _cd_got.drawn == _cd_was.drawn == [], f"{_cd_got.slabs} {_cd_was.slabs} {_cd_got.powers} {_cd_got.drawn}")
_cd_watts = _cd_run(_cd_rests, asked=1.3, unit="W")
R.check("matrix, a meter in W: the mean is in kW", _cd_near(_cd_watts.drawn, _cd_minutes(_cd_rests, 2)), f"{_cd_watts.drawn}")
_cd_none = _cd_run(_cd_rests, asked=1.3, config={_cd_const.CONF_POWER_ENTITY: None})
R.check("matrix, no meter: no draw, no mean and no listener on one",
        _cd_none.drawn == [None, None] and _cd.draw_of(_cd_none.coord).unsub is None, f"{_cd_none.drawn}")
_cd_listening = [a for ids, a in _cd_watts.hass.state_listeners if "sensor.p" in ids]
_cd.attach(_cd_watts.coord, _cd_watts.hass, _cd_watts.coord._ctx._config)
_cd_twice = [a for ids, a in _cd_watts.hass.state_listeners if "sensor.p" in ids]
_cd_watts.coord._release_registrations()
_cd_watts.coord._release_registrations()
_cd_left = [a for ids, a in _cd_watts.hass.state_listeners if "sensor.p" in ids]
R.check("the meter is heard once however often it is attached, and a released entry hears nothing",
        len(_cd_listening) == len(_cd_twice) > 0 and _cd.draw_of(_cd_watts.coord).unsub is None
        and not any("cycle_draw" in a.__module__ for a in _cd_left),
        f"{len(_cd_listening)} {len(_cd_twice)} {[a.__module__ for a in _cd_left]}")

R.section("a clock set back mid span: the heat meter, the cycle's reads and the dwell")
from types import SimpleNamespace as _SbNs  # noqa: E402
from zoneinfo import ZoneInfo as _SbZone  # noqa: E402

_SB_KW, _SB_ELEC_KW, _SB_T0 = 4.0, 1.25, datetime(2026, 2, 1, 12, 0, tzinfo=timezone.utc)


def _sb_run(back_at=None, start=_SB_T0, zone=timezone.utc, back_h=1.0, cycles=16, unread=(), duty=None):
    """Constant heat and power read every 30 min; from cycle ``back_at`` the clock reads ``back_h`` early."""
    m, out = heat_energy.HeatEnergyMeter(), []
    for k in range(cycles):
        off = back_h if back_at is not None and k >= back_at else 0.0
        at = (start + timedelta(hours=0.5 * k - off)).astimezone(zone)
        heat = _SbNs(ok=k not in unread, value=100.0 + _SB_KW * 0.5 * k, entity_id="sensor.heat")
        m.observe_cycle(at, replace(PumpSignals(), duty=duty), heat, 50.0 + _SB_ELEC_KW * 0.5 * k, 30.0, _CS_BOUNDS,
                        _SbNs(max_electrical_power=10.0, cop_nominal_floored=3.0), sees_dhw=True)
        e = m.closed
        step = m.dhw_heat_step((0.0, 1.0))
        row = _SbNs(span=None if e is None else (round(e.hours, 3), e.heat_kwh, e.elec_kwh), refusal=m.refusal,
                    dhw=None if e is None else e.dhw_kwh, with_power=m.cycle_elec_kwh(3.0), no_power=m.cycle_elec_kwh(None),
                    step=None if step is None else (step.dhw_kwh, step.hours), turned=m.span_turned)
        ev = m.settle({"cop": True}, (2.0, 0.0), ("state", at))
        row.plan = None if ev is None else ev.plan_kwh
        out.append(row)
    return out


def _sb_kw(rows):
    return [round(r.span[1] / r.span[0], 2) for r in rows if r.span]


_sb_plain = _sb_run()
_sb_close = next(i for i, r in enumerate(_sb_plain) if r.span)
_sb_wrong = {b: (kw, [r.span for r in rows if r.span]) for b in range(2, 14)
             if (kw := _sb_kw(rows := _sb_run(b))) and set(kw) != {_SB_KW}}
R.check("a clock set back an hour, at any cycle, leaves every closed span at the pump's 4 kW",
        not _sb_wrong, repr(dict(list(_sb_wrong.items())[:2])))
_sb_back = _sb_run(_sb_close + 2)
_sb_at = _sb_back[_sb_close + 2]
R.check("the span open at the set-back is refused once, with no span closed, and the next one closes",
        _sb_at.span is None and _sb_at.refusal == heat_energy.SPAN_REFUSED_LONG and _sb_at.turned
        and [r.refusal for r in _sb_back if r.refusal] == [heat_energy.SPAN_REFUSED_LONG]
        and len(_sb_kw(_sb_back[_sb_close + 3:])) >= 2, f"{_sb_at.span} {_sb_at.refusal} {_sb_kw(_sb_back)}")
R.check("the reversed cycle books the electric counter's step, not negative power times hours",
        _sb_at.with_power == _sb_at.no_power == _SB_ELEC_KW * 0.5, f"{_sb_at.with_power} {_sb_at.no_power}")
R.check("the reversed cycle has no hot-water heat step, and the next cycle has one again",
        _sb_at.step is None and _sb_back[_sb_close + 3].step == (_SB_KW * 0.5, 0.5),
        f"{_sb_at.step} next {_sb_back[_sb_close + 3].step}")
_sb_asked = _sb_back[_sb_close + 2].plan
R.check("the reversed cycle adds no commanded energy to the refused span",
        _sb_asked is not None and _sb_asked[0] == 2.0 * 0.5, repr(_sb_asked))
R.check("every span closed after it carries the electric counter's figure from the same instants",
        [r.span[2] for r in _sb_back[_sb_close + 3:] if r.span]
        == [_SB_ELEC_KW * r.span[0] for r in _sb_back[_sb_close + 3:] if r.span],
        str([r.span for r in _sb_back if r.span]))
_sb_tap = _sb_run(_sb_close + 2, duty="dhw")[_sb_close + 3:]
R.check("and the hot water of its own steps alone, none carried over from the refused span",
        [r.dhw for r in _sb_tap if r.span] == [r.span[1] for r in _sb_tap if r.span]
        and any(r.span for r in _sb_tap), str([(r.dhw, r.span) for r in _sb_tap if r.span]))
_sb_bare = heat_energy.HeatEnergyMeter()
for _sb_h in (1.0, 0.0):
    _sb_bare.observe_counters(_SB_T0 + timedelta(hours=_sb_h), None, None, configured=False, cadence_h=0.5,
                              bounds_h=_CS_BOUNDS, max_heat_kw=30.0)
R.check("a set-back with no span open refuses nothing", _sb_bare.refusal is None, str(_sb_bare.refusal))
_sb_gap = _sb_run(_sb_close + 2, unread=(_sb_close + 2,))
R.check("unread at the set-back, the span is still refused and the next one opens on the new clock",
        _sb_gap[_sb_close + 2].refusal == heat_energy.SPAN_REFUSED_LONG and set(_sb_kw(_sb_gap)) == {_SB_KW},
        f"{_sb_gap[_sb_close + 2].refusal} {[r.span for r in _sb_gap if r.span]}")
_sb_late = _sb_run(_sb_close + 4, unread=range(_sb_close + 2, _sb_close + 5))
R.check("unread since before the set-back, the counters still drop the span: every closed span is at 4 kW",
        _sb_late[_sb_close + 4].refusal == heat_energy.SPAN_REFUSED_LONG and set(_sb_kw(_sb_late)) == {_SB_KW}
        and all(r.span[2] in (None, _SB_ELEC_KW * r.span[0]) for r in _sb_late if r.span),
        f"{_sb_late[_sb_close + 4].refusal} {[r.span for r in _sb_late if r.span]}")
_sb_hidden = _sb_run(_sb_close + 2, back_h=0.4)
R.check("stated limit: a set-back under the cadence leaves the instants in order and is not seen",
        not any(r.refusal for r in _sb_hidden), str([r.refusal for r in _sb_hidden]))
_sb_st = _SbZone("Europe/Stockholm")
_sb_dst = _sb_run(start=datetime(2026, 10, 25, 0, 0, tzinfo=timezone.utc), zone=_sb_st)
R.check("null: the autumn DST wall clock going back is no set-back, and without one nothing changes",
        _sb_dst == _sb_plain and not any(r.refusal for r in _sb_plain) and set(_sb_kw(_sb_plain)) == {_SB_KW},
        f"{_sb_kw(_sb_dst)} {_sb_kw(_sb_plain)}")
_sb_same = heat_energy.HeatEnergyMeter()
for _sb_e in (50.0, 50.5):
    _sb_same.observe_counters(_SB_T0, 100.0, _sb_e, configured=True, cadence_h=0.5,
                              bounds_h=_CS_BOUNDS, max_heat_kw=30.0)
R.check("two reads at one instant are no set-back: the span stays open and the power reading books 0 kWh",
        _sb_same.refusal is None and not _sb_same.span_turned and _sb_same.cycle_elec_kwh(3.0) == 0.0,
        f"{_sb_same.refusal} {_sb_same.cycle_elec_kwh(3.0)}")


def _sb_dwell(*reads):
    d = heat_energy.ModeDwell()
    for mins, duty in reads:
        d.observe(_SB_T0 + timedelta(minutes=mins), duty, None)
    return d


_sb_d = _sb_dwell((0, heat_energy.SPACE), (30, heat_energy.SPACE), (60, heat_energy.DHW),
                  (90, heat_energy.DHW), (30, heat_energy.SPACE), (60, heat_energy.SPACE))
_sb_got = _sb_d.shares(_SB_T0 + timedelta(minutes=30), _SB_T0 + timedelta(minutes=60))
R.check("duty read before a set-back does not weigh the windows after it",
        _sb_got == (0.5, 0.0) and all(s.start <= _SB_T0 + timedelta(minutes=60) for s in _sb_d.segments),
        f"{_sb_got} {_sb_d.segments}")
_sb_d = _sb_dwell((0, heat_energy.SPACE), (30, heat_energy.SPACE), (30, heat_energy.SPACE))
_sb_got = _sb_d.shares(_SB_T0, _SB_T0 + timedelta(minutes=30))
R.check("null: two duty reads at one instant keep the history", _sb_got == (0.5, 0.0), f"{_sb_got}")


R.section("a clock set back: the last good pump mode's age is unknowable")
from heatpump_optimizer import pump_signals as _sb_ps  # noqa: E402


def _sb_mode(age):
    cfg = {_in_const.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode"}
    got = _sb_ps.read(_InReader(FakeHass({}), cfg, now=lambda: _SB_T0), last_good=pump_mode.MODES["heat"],
                      last_good_age_minutes=age)
    return got.mode_source


_sb_limit = _in_const.MODE_LAST_GOOD_MAX_AGE_MINUTES
_sb_got = [_sb_mode(a) for a in (-1.0, 0.0, _sb_limit, _sb_limit + 1, None)]
R.check("a negative age is expired; 0 and the limit are the last good mode, past it expired, None as before",
        _sb_got == ["expired", "last_good", "last_good", "expired", "last_good"], str(_sb_got))


R.section("a clock set back past a disinfection stamp: the guard re-anchors it once")
import asyncio as _sb_asyncio  # noqa: E402
import logging  # noqa: E402
import json as _sb_json  # noqa: E402
from homeassistant.helpers import storage as _sb_storage  # noqa: E402


def _sb_guard(last, attempt=None, days=8):
    """The guard after ``days`` of hourly cycles, with these stamps as offsets from the clock."""
    _wp_dt.freeze(_SB_T0 - timedelta(days=30))  # the load's own first save, told apart from a re-anchor's
    c = _t2_coord(**{_in_const.CONF_DHW_TANK_VOLUME: 180.0, _in_const.CONF_DHW_TEMP_ENTITY: "sensor.tank"})
    c._thermal_params.dhw_legionella_enabled = True
    c._thermal_params.dhw_legionella_interval_days = 7.0
    g = c._legionella
    saves, save, at_hour = [], g.async_save, 0

    async def counted():
        saves.append(at_hour)
        await save()

    reader = _InReader(FakeHass({}), {}, now=_wp_dt.now)
    seen = []

    async def run():
        nonlocal at_hour
        await g.async_load()
        g.async_save = counted
        g.last_cycle = _SB_T0 + last
        g.attempt = None if attempt is None else _SB_T0 + attempt
        for hour in range(days * 24 + 1):
            at_hour = hour
            _wp_dt.freeze(_SB_T0 + timedelta(hours=hour))
            seen.append(await g.async_observe(None, reader))

    try:
        _sb_asyncio.run(run())
        stored = _sb_json.loads(_sb_storage._DISK.get(g.store._key, "{}"))
        return _SbNs(seen=seen, due=g.due_in_hours(), last=g.last_cycle, attempt=g.attempt,
                     stored=stored.get("last_cycle"), saves=saves)
    finally:
        _wp_dt.freeze(None)
        _sb_storage._DISK.clear()


_sb_g = _sb_guard(timedelta(days=400))
R.check("a completion stamped 400 days ahead counts from the first cycle and falls due after one interval",
        _sb_g.seen[0] == 0.0 and _sb_g.seen[-1] == 192.0 and _sb_g.due == -24.0,
        f"hours_since {_sb_g.seen[0]} .. {_sb_g.seen[-1]}, due in {_sb_g.due}")
R.check("and the re-anchored stamp is saved, once (before the overdue-period save past the interval)",
        _sb_g.saves == [0, 169] and _sb_g.stored is not None and datetime.fromisoformat(_sb_g.stored) == _SB_T0,
        f"saves={_sb_g.saves} stored={_sb_g.stored}")
_sb_g = _sb_guard(timedelta(days=-1))
R.check("null: a stamp in the past counts as it did, and is not rewritten before the overdue-period save",
        _sb_g.seen[0] == 24.0 and _sb_g.seen[-1] == 216.0 and _sb_g.last == _SB_T0 - timedelta(days=1) and _sb_g.saves == [145],
        f"{_sb_g.seen[0]} .. {_sb_g.seen[-1]} {_sb_g.last} saves={_sb_g.saves}")
_sb_g = _sb_guard(timedelta(days=390), timedelta(days=400), days=1)
R.check("completion and attempt both ahead both become now: the countdown restarts, due one interval later at the latest",
        _sb_g.seen[0] == 0.0 and _sb_g.seen[-1] == 24.0 and _sb_g.attempt == _SB_T0 == _sb_g.last,
        f"{_sb_g.seen[0]} .. {_sb_g.seen[-1]} {_sb_g.last} {_sb_g.attempt}")
_sb_g = _sb_guard(timedelta(days=-10), timedelta(days=400), days=1)
R.check("an attempt alone ahead is re-anchored; the completion behind the clock stays",
        _sb_g.attempt == _SB_T0 and _sb_g.last == _SB_T0 - timedelta(days=10) and _sb_g.seen[-1] == 168.0,
        f"{_sb_g.attempt} {_sb_g.last} {_sb_g.seen[-1]}")

def _sb_short(probe, below=None, said=None):
    """What a commanded boost that closed short records; ``below`` the target sets its peak, else 50.0."""
    _wp_dt.freeze(_SB_T0)
    extra = {_in_const.CONF_DHW_TEMP_ENTITY: "sensor.tank"} if probe else {}
    c = _t2_coord(**{_in_const.CONF_DHW_TANK_VOLUME: 180.0}, **extra)
    c._thermal_params.dhw_legionella_enabled = True
    g = c._legionella
    target = float(c._thermal_params.dhw_legionella_temp)
    peak = 50.0 if below is None else None if below == "unread" else target - below
    g.boost_active, g.boost_started, g.boost_peak = True, _SB_T0 - timedelta(hours=1), peak
    told, log = [], logging.getLogger(type(g).__module__)
    handler = logging.Handler()
    handler.emit = told.append
    log.addHandler(handler)
    try:
        _sb_asyncio.run(g.async_track_cycle(None))
        if said is not None:
            said.extend(r.getMessage() for r in told if r.levelno >= logging.WARNING)
        return g.attempt, g.attempt_peak, sum(r.levelno >= logging.WARNING for r in told)
    finally:
        log.removeHandler(handler)
        _wp_dt.freeze(None)
        _sb_storage._DISK.clear()


_sb_got = [_sb_short(True), _sb_short(False)]
R.check("a boost closed short is an attempt at now, told once, with its peak only where a probe read it",
        _sb_got == [(_SB_T0, 50.0, 1), (_SB_T0, None, 1)], str(_sb_got))
_sb_why = []
for _sb_below in ("unread", 1.0, 1.5):
    _sb_short(True, _sb_below, _sb_why)
R.check("a probe's close says why: unread, at temperature within 1 K of the target, else short of it",
        [next((w for w in ("no usable tank reading", "could not be confirmed", "was not confirmed") if w in m), m)
         for m in _sb_why] == ["no usable tank reading", "could not be confirmed", "was not confirmed"], str(_sb_why))



R.section("one sensor as the pump return and the floor loop return: owned by setup_check, silent in setpoint_check")
from heatpump_optimizer import setpoint_check as _rs  # noqa: E402
from heatpump_optimizer import const as _rsc  # noqa: E402
from heatpump_optimizer import mixing_valve as _rsmv  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters as _RsParams  # noqa: E402


def _rs_run(pump="sensor.ret", floor="sensor.ret", **plant):
    hass = FakeHass()
    config = {_rsc.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: pump, _rsc.CONF_FLOOR_RETURN_TEMP_ENTITY: floor}
    coord = type("_RsCoord", (), {
        "hass": hass, "effective_config": {k: v for k, v in config.items() if v},
        "thermal_params": _RsParams(**plant), "entry": FakeEntry(data={}),
    })()
    _rs.evaluate(coord)
    return any(i[:2] == (_rsc.DOMAIN, "return_sensor_shared") for i in getattr(hass, "issues", []))


# setup_check.same_sensor is the sole owner of shared pump/loop return (tests/setup_check.py);
# setpoint_check.evaluate must never raise the retired return_sensor_shared notice.
_RS_STORE, _RS_VALVE, _RS_DHW = {"buffer_tank_volume": 200.0}, {"mixing_valve_mode": sorted(_rsmv.THROTTLING_MODES)[0]}, {"dhw_enabled": True}
for _rs_name, _rs_got in (
    ("a direct floor plant", _rs_run()),
    ("a buffer store", _rs_run(**_RS_STORE)),
    ("a mixing valve", _rs_run(**_RS_VALVE)),
    ("a buffer store with hot water", _rs_run(**_RS_STORE, **_RS_DHW)),
    ("two sensors", _rs_run(floor="sensor.floor", **_RS_STORE, **_RS_VALVE, **_RS_DHW)),
):
    R.check(f"retired return_sensor_shared silent in setpoint_check: {_rs_name}", _rs_got is False, f"{_rs_got}")


R.section("R12-MOVE-M8-LEARNER-STATE: the learners fold on plain ports, with no coordinator")

import asyncio as _m8_aio  # noqa: E402
import importlib as _m8_importlib  # noqa: E402
from dataclasses import replace as _m8_replace  # noqa: E402
from datetime import UTC as _M8_UTC, datetime as _m8_datetime, timedelta as _m8_delta  # noqa: E402

from harness import FakeEntry as _M8Entry, FakeHass as _M8Hass, learners_of as _m8_learners  # noqa: E402
from heatpump_optimizer import coordinator as _m8_cm  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel as _M8Model, ThermalParameters as _M8Params, ThermalState as _M8State  # noqa: E402
from homeassistant.util import dt as _m8_dt  # noqa: E402

_M8_T0 = _m8_datetime(2026, 1, 12, 1, 0, tzinfo=_M8_UTC)


def _m8_config():
    return {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}


def _m8_dark(learned, see):
    """Half an hour in the dark that ends 0.2 K colder than the model says: the learned scale, its samples and whether a span stays clean."""
    opening = _M8State(room_temperature=21.0, upper_floor_temperature=21.0, slab_temperature=24.0, outdoor_temperature=-5.0)
    see(opening)
    _m8_aio.run(_m8_at(0, learned._closed_interval))
    end = _M8Model(_M8Params()).simulate_step(opening, 1.5, -5.0, dt_hours=0.5)
    see(_m8_replace(opening, room_temperature=end.room_temperature - 0.2, upper_floor_temperature=end.room_temperature - 0.2))
    interval = _m8_aio.run(_m8_at(30, learned._closed_interval))
    clean = _m8_aio.run(_m8_at(30, lambda: learned._async_learn_house(interval)))
    return learned.house_heat_loss_scale, learned.house_heat_loss_samples, clean, interval.dt_h


async def _m8_at(minutes, call):
    _m8_dt.freeze(_M8_T0 + _m8_delta(minutes=minutes))
    try:
        return await call()
    finally:
        _m8_dt.freeze(None)


def _m8_alone():
    """The learners built on callables that hold plain values."""
    from heatpump_optimizer import heat_energy
    from heatpump_optimizer.draw_range import DrawRange
    from heatpump_optimizer.entry_config import EntryConfig
    from heatpump_optimizer.learner_progress import FreezeRecord
    from heatpump_optimizer.pump_signals import PumpSignals
    code = _m8_importlib.import_module("heatpump_optimizer.thermal_learning")
    held = {"params": _M8Params.from_config(_m8_config()), "state": _M8State()}
    freezes, signals, draw, config = FreezeRecord(), PumpSignals(), DrawRange(), EntryConfig.from_mapping(_m8_config())

    async def nothing(*_args):
        return None

    async def replay(_label, step):
        return code.replay_step(*step())

    given = dict(
        params=lambda: held["params"], config=lambda: config, state=lambda: held["state"], model=lambda: _M8Model(held["params"]),
        publish=lambda **fields: held.update(params=_m8_replace(held["params"], **fields)), freezes=lambda: freezes, signals=lambda: signals,
        space_power=lambda: 1.5, commanded_split=lambda: (1.5, 0.0), commanded_power=lambda: 1.5, draw=lambda: draw, weather=lambda: (0.0, 0.0),
        immersion_active=lambda: False, rooms_whole_since=lambda _two: None, room_sources=dict, memory=dict,
        replay=replay, interval_closed=nothing, interval_learned=nothing)
    ports = code.LearningPorts(**{name: given.get(name, lambda *_args, **_kw: None) for name in code.LearningPorts.__dataclass_fields__})
    learned = code.ThermalLearning(_M8Hass(), "alone", heat_energy.HeatEnergyMeter(), ports)
    return _m8_dark(learned, lambda state: held.update(state=state))


def _m8_hub():
    """The same two readings on a real coordinator."""
    coord = _m8_cm.HeatPumpOptimizerCoordinator(_M8Hass(), _M8Entry(data=_m8_config(), entry_id="m8_hub"))
    coord._interval_space_power, coord._learning_frozen = lambda: 1.5, lambda *_keys, **_asked: None
    coord._current_weather = lambda: (0.0, 0.0)
    return _m8_dark(_m8_learners(coord), lambda state: coord._ctx.publish(coord, state))


def _m8_said(fold):
    try:
        return fold()
    except Exception as err:  # noqa: BLE001 - the check shows it
        return repr(err)


_m8_got, _m8_today = _m8_said(_m8_alone), _m8_said(_m8_hub)
R.check("one dark interval on plain ports, no coordinator, folds the scale a coordinator's learners fold, to the last bit",
        _m8_got == _m8_today and _m8_got[1:] == (1, True, 0.5) and _m8_got[0] > 1.0, f"{_m8_got} {_m8_today}")

R.section("N-missing-unit-scale barrier: table-driven normaliser checks")
import math as _mus_math  # noqa: E402
from heatpump_optimizer import coordinator as _mus_cm, weather_feed as _mus_wf  # noqa: E402
from heatpump_optimizer.inputs import (  # noqa: E402
    normalize_energy_kwh as _mus_energy_kwh,
    normalize_flow_kg_s as _mus_flow_kg_s,
    normalize_power_kw as _mus_power_kw,
    normalize_price_per_kwh as _mus_price_per_kwh,
    normalize_temperature_c as _mus_temp_c,
    read_temperature_delta_k as _mus_temp_delta_k,
    temperature_from_c as _mus_temp_from_c,
)


def _mus_close(got, want):
    return isinstance(got, float) and _mus_math.isfinite(got) and _mus_math.isclose(
        got, want, rel_tol=1e-12, abs_tol=0.0
    )


_mus_val, _mus_temp = 2.0, 20.0
_mus_price_energy = _in_const.PRICE_ENERGY_TO_KWH
_mus_price_minor = _in_const.PRICE_MINOR_UNITS
_mus_price_major = _in_const.PRICE_MAJOR_SYMBOLS
_mus_power_tbl = _in_const.POWER_UNIT_TO_KW
_mus_flow_tbl = _in_const.FLOW_UNIT_TO_KG_S
_mus_temp_tbl = _in_const.TEMPERATURE_UNIT_TO_C
_mus_energy_tbl = _in_const.ENERGY_UNIT_TO_KWH
_mus_wind_tbl = _mus_wf._WIND_UNIT_TO_MS
_mus_rain_tbl = _mus_wf._PRECIPITATION_UNIT_TO_MM

R.check(
    "N-missing-unit-scale precondition: every declared unit table is non-empty, "
    "carries a non-identity scale (and offset for temperature), and price keys are lowercase and disjoint",
    bool(_mus_price_energy) and any(f != 1.0 for f in _mus_price_energy.values())
    and all(k == k.lower() for k in _mus_price_energy)
    and bool(_mus_price_minor) and all(m == m.lower() for m in _mus_price_minor)
    and bool(_mus_price_major) and _mus_price_minor.isdisjoint({s.lower() for s in _mus_price_major})
    and bool(_mus_power_tbl) and any(f != 1.0 for f in _mus_power_tbl.values())
    and bool(_mus_flow_tbl) and any(f != 1.0 for f in _mus_flow_tbl.values())
    and bool(_mus_temp_tbl)
    and any(f != 1.0 for _o, f in _mus_temp_tbl.values())
    and any(o != 0.0 for o, _f in _mus_temp_tbl.values())
    and bool(_mus_energy_tbl) and any(f != 1.0 for f in _mus_energy_tbl.values())
    and bool(_mus_wind_tbl) and any(f != 1.0 for f in _mus_wind_tbl.values())
    and bool(_mus_rain_tbl) and any(f != 1.0 for f in _mus_rain_tbl.values()),
    f"sizes={(len(_mus_price_energy), len(_mus_price_minor), len(_mus_price_major), len(_mus_power_tbl), len(_mus_flow_tbl), len(_mus_temp_tbl), len(_mus_energy_tbl), len(_mus_wind_tbl), len(_mus_rain_tbl))}",
)

_mus_minor_bad = [
    (f"{m}/{e}", got, _mus_val * per_kwh / 100.0)
    for m in sorted(_mus_price_minor)
    for e, per_kwh in sorted(_mus_price_energy.items())
    for got in (_mus_price_per_kwh(_mus_val, f"{m}/{e}"),)
    if not _mus_close(got, _mus_val * per_kwh / 100.0)
]
R.check(
    "N-missing-unit-scale: normalize_price_per_kwh divides every PRICE_MINOR_UNITS x PRICE_ENERGY_TO_KWH pair by 100",
    not _mus_minor_bad,
    f"{len(_mus_minor_bad)} mismatch(es): {_mus_minor_bad[:5]}",
)

_mus_minor_upper_bad = [
    (f"{m.upper()}/{e.upper()}", got, _mus_val * per_kwh / 100.0)
    for m in sorted(_mus_price_minor)
    for e, per_kwh in sorted(_mus_price_energy.items())
    for got in (_mus_price_per_kwh(_mus_val, f"{m.upper()}/{e.upper()}"),)
    if not _mus_close(got, _mus_val * per_kwh / 100.0)
]
R.check(
    "N-missing-unit-scale: uppercase minor price units (incl. 3-letter codes) still divide by 100 before ISO matching",
    not _mus_minor_upper_bad,
    f"{len(_mus_minor_upper_bad)} mismatch(es): {_mus_minor_upper_bad[:5]}",
)

_mus_major_units = sorted(_mus_price_major) + ["SEK", "EUR", "NOK"]
_mus_major_bad = [
    (f"{m}/{e}", got, _mus_val * per_kwh)
    for m in _mus_major_units
    for e, per_kwh in sorted(_mus_price_energy.items())
    for got in (_mus_price_per_kwh(_mus_val, f"{m}/{e}"),)
    if not _mus_close(got, _mus_val * per_kwh)
]
R.check(
    "N-missing-unit-scale: normalize_price_per_kwh scales every PRICE_MAJOR_SYMBOLS and ISO code (SEK/EUR/NOK) x PRICE_ENERGY_TO_KWH without /100",
    not _mus_major_bad
    and all(_mus_close(_mus_price_per_kwh(_mus_val, u), _mus_val) for u in (None, "", "   ")),
    f"{len(_mus_major_bad)} mismatch(es): {_mus_major_bad[:5]}",
)

_mus_price_unk_bad = [
    (u, _mus_price_per_kwh(_mus_val, u))
    for u in ("kWh", "SEK", "SEK/GJ", "bananas/kWh", "12/kWh", "se/kWh", "euro/kWh")
    if _mus_price_per_kwh(_mus_val, u) is not None
]
R.check(
    "N-missing-unit-scale: normalize_price_per_kwh returns None for unparseable units",
    not _mus_price_unk_bad,
    f"unknown={_mus_price_unk_bad}",
)

for _mus_label, _mus_fn, _mus_tbl, _mus_unknown in (
    ("POWER_UNIT_TO_KW", _mus_power_kw, _mus_power_tbl, (None, "", "kVA")),
    ("FLOW_UNIT_TO_KG_S", _mus_flow_kg_s, _mus_flow_tbl, (None, "", "gal/min")),
    ("ENERGY_UNIT_TO_KWH", _mus_energy_kwh, _mus_energy_tbl, (None, "", "kJ")),
):
    _mus_bad = [
        (u, got, _mus_val * f)
        for u, f in _mus_tbl.items()
        for got in (_mus_fn(_mus_val, u),)
        if not _mus_close(got, _mus_val * f)
    ]
    _mus_unk_bad = [(u, _mus_fn(_mus_val, u)) for u in _mus_unknown if _mus_fn(_mus_val, u) is not None]
    R.check(
        f"N-missing-unit-scale: {_mus_label} applies every declared factor and returns None for unknown units",
        not _mus_bad and not _mus_unk_bad,
        f"{len(_mus_bad)} mismatch(es): {_mus_bad[:5]} unknown={_mus_unk_bad}",
    )

_mus_temp_bad = [
    (u, got, (_mus_temp + off) * f)
    for u, (off, f) in _mus_temp_tbl.items()
    for got in (_mus_temp_c(_mus_temp, u),)
    if not _mus_close(got, (_mus_temp + off) * f)
]
_mus_temp_unk_bad = [
    (u, _mus_temp_c(_mus_temp, u)) for u in (None, "", "degR") if _mus_temp_c(_mus_temp, u) is not None
]
R.check(
    "N-missing-unit-scale: normalize_temperature_c applies every (offset, factor) in TEMPERATURE_UNIT_TO_C and returns None for unknown units",
    not _mus_temp_bad and not _mus_temp_unk_bad,
    f"{len(_mus_temp_bad)} mismatch(es): {_mus_temp_bad[:5]} unknown={_mus_temp_unk_bad}",
)

_mus_inv_bad = [
    (u, got, _mus_temp / f - off)
    for u, (off, f) in _mus_temp_tbl.items()
    for got in (_mus_temp_from_c(_mus_temp, u),)
    if not _mus_close(got, _mus_temp / f - off)
]
R.check(
    "N-missing-unit-scale: temperature_from_c inverts every (offset, factor) in TEMPERATURE_UNIT_TO_C",
    not _mus_inv_bad and _mus_close(_mus_temp_from_c(_mus_temp, "degR"), _mus_temp),
    f"{len(_mus_inv_bad)} mismatch(es): {_mus_inv_bad[:5]}",
)

_mus_delta_hass = FakeHass({
    **{
        f"sensor.mus_d_{i}": FakeState(str(_mus_val), attributes={"unit_of_measurement": u})
        for i, u in enumerate(_mus_temp_tbl)
    },
    "sensor.mus_d_unk": FakeState(str(_mus_val), attributes={"unit_of_measurement": "degR"}),
    "sensor.mus_d_none": FakeState(str(_mus_val), attributes={}),
})
_mus_delta_bad = [
    (u, got, _mus_val * f)
    for i, (u, (_off, f)) in enumerate(_mus_temp_tbl.items())
    for got in (_mus_temp_delta_k(_mus_delta_hass, f"sensor.mus_d_{i}"),)
    if not _mus_close(got, _mus_val * f)
]
R.check(
    "N-missing-unit-scale: read_temperature_delta_k applies every factor (no offset) in TEMPERATURE_UNIT_TO_C and returns None for unknown units",
    not _mus_delta_bad
    and _mus_temp_delta_k(_mus_delta_hass, "sensor.mus_d_unk") is None
    and _mus_close(_mus_temp_delta_k(_mus_delta_hass, "sensor.mus_d_none"), _mus_val),
    f"{len(_mus_delta_bad)} mismatch(es): {_mus_delta_bad[:5]}",
)

_mus_fc_bad = []
for _mus_u, (_mus_off, _mus_f) in _mus_temp_tbl.items():
    _mus_row = _mus_wf._forecast_in_model_units(
        FakeState("cloudy", attributes={"temperature_unit": _mus_u}),
        [{"temperature": _mus_temp}],
    )[0]
    if not _mus_close(_mus_row["temperature"], (_mus_temp + _mus_off) * _mus_f):
        _mus_fc_bad.append(("temperature", _mus_u, _mus_row["temperature"], (_mus_temp + _mus_off) * _mus_f))
for _mus_attr, _mus_field, _mus_tbl in (
    ("wind_speed_unit", "wind_speed", _mus_wind_tbl),
    ("precipitation_unit", "precipitation", _mus_rain_tbl),
):
    for _mus_u, _mus_f in _mus_tbl.items():
        _mus_row = _mus_wf._forecast_in_model_units(
            FakeState("cloudy", attributes={_mus_attr: _mus_u}),
            [{_mus_field: _mus_val}],
        )[0]
        if not _mus_close(_mus_row[_mus_field], _mus_val * _mus_f):
            _mus_fc_bad.append((_mus_field, _mus_u, _mus_row[_mus_field], _mus_val * _mus_f))
R.check(
    "N-missing-unit-scale: _forecast_in_model_units applies every row of TEMPERATURE_UNIT_TO_C, _WIND_UNIT_TO_MS and _PRECIPITATION_UNIT_TO_MM",
    not _mus_fc_bad,
    f"{len(_mus_fc_bad)} mismatch(es): {_mus_fc_bad[:5]}",
)

R.section("external_heat: boundary guards, activation transitions, forecast and serialization")
from heatpump_optimizer import external_heat as _eh2_mod  # noqa: E402

_eh2_t0 = datetime(2026, 12, 20, 8, 0, tzinfo=UTC)
_eh2_cfg = ExternalHeatConfig(enabled=True, wood_tank_volume_l=1000.0)

# _activate preserves initial `since` and _deactivate refreshes `last_active`.
_eh2_act = ExternalHeatDetector(_eh2_cfg)
_eh2_act.update(ExternalHeatObservation(now=_eh2_t0, override=True))
_eh2_since_first = _eh2_act.state.since
_eh2_act.update(ExternalHeatObservation(now=_eh2_t0 + timedelta(minutes=15), override=True))
_eh2_t_off = _eh2_t0 + timedelta(minutes=30)
_eh2_act.update(ExternalHeatObservation(now=_eh2_t_off, override=False))
R.check(
    "external heat: repeat activation keeps initial since, and deactivation stamps last_active at release",
    _eh2_since_first == _eh2_t0 and _eh2_act.state.since is None and _eh2_act.state.last_active == _eh2_t_off,
    f"since={_eh2_since_first}/{_eh2_act.state.since} last_active={_eh2_act.state.last_active}",
)

# _rate accepts a pair separated by exactly max_sample_hours.
_eh2_rate_det = ExternalHeatDetector(_eh2_cfg)
_eh2_rate_det.update(ExternalHeatObservation(now=_eh2_t0, dhw_temp=45.0, measured_power_kw=0.0))
_eh2_rate_st = _eh2_rate_det.update(ExternalHeatObservation(
    now=_eh2_t0 + timedelta(hours=_eh2_cfg.max_sample_hours), dhw_temp=48.0, measured_power_kw=0.0
))
R.check(
    "external heat: samples exactly max_sample_hours apart yield a rise rate",
    _eh2_rate_st.dhw_rise_c_per_h == 3.0 / _eh2_cfg.max_sample_hours,
    f"{_eh2_rate_st.dhw_rise_c_per_h}",
)

# _update_activation reports source='inferred' once confirmed, not 'pending'.
_eh2_inf = ExternalHeatDetector(_eh2_cfg)
for _eh2_i in range(3):
    _eh2_inf.update(ExternalHeatObservation(
        now=_eh2_t0 + timedelta(minutes=20 * _eh2_i), dhw_temp=45.0 + _eh2_i * 1.0, measured_power_kw=0.0
    ))
R.check(
    "external heat: confirmed inferred detection publishes source='inferred'",
    _eh2_inf.state.active and _eh2_inf.state.source == "inferred",
    f"active={_eh2_inf.state.active} source={_eh2_inf.state.source!r}",
)

# _collect_evidence handles missing/zero ceilings and exact capacity_margin boundary when pump is running.
_eh2_ev_det = ExternalHeatDetector(_eh2_cfg)
_eh2_ev_none, _eh2_undec_none = _eh2_ev_det._collect_evidence(
    ExternalHeatObservation(now=_eh2_t0, measured_power_kw=2.0, dhw_max_rise_c_per_h=None), 4.0, None
)
_eh2_ev_zero, _ = _eh2_ev_det._collect_evidence(
    ExternalHeatObservation(now=_eh2_t0, measured_power_kw=2.0, dhw_max_rise_c_per_h=0.0), 4.0, None
)
_eh2_ev_edge, _ = _eh2_ev_det._collect_evidence(
    ExternalHeatObservation(now=_eh2_t0, measured_power_kw=2.0, dhw_max_rise_c_per_h=5.0),
    5.0 * _eh2_cfg.capacity_margin, None,
)
R.check(
    "external heat: running pump ignores None/zero ceiling and a rise exactly at ceiling * capacity_margin",
    _eh2_ev_none == [] and _eh2_undec_none is False and _eh2_ev_zero == [] and _eh2_ev_edge == [],
    f"{_eh2_ev_none} {_eh2_ev_zero} {_eh2_ev_edge}",
)

# _update_displacement edge guards: zero wood energy, exact min margin, and zero denominator.
_eh2_d_zero = ExternalHeatDetector(_eh2_cfg).update(ExternalHeatObservation(
    now=_eh2_t0, override=True, outlet_temp=46.0, hp_tank_temp=45.0, wood_top=48.0, wood_bottom=46.0,
    space_demand_kw=4.0,
))
_eh2_d_edge = ExternalHeatDetector(_eh2_cfg).update(ExternalHeatObservation(
    now=_eh2_t0, override=True, outlet_temp=47.0, hp_tank_temp=45.0, wood_top=47.0, wood_bottom=55.0,
    space_demand_kw=4.0,
))
_eh2_d_flat = ExternalHeatDetector(_eh2_cfg).update(ExternalHeatObservation(
    now=_eh2_t0, override=True, outlet_temp=46.0, hp_tank_temp=45.0, wood_top=46.0, wood_bottom=50.0,
    space_demand_kw=4.0,
))
R.check(
    "external heat: displacement is 0 when wood energy is 0 or denom < WOOD_TANK_MIN_MARGIN, and 1 at the margin",
    _eh2_d_zero.wood_energy_kwh == 0.0 and _eh2_d_zero.displacement == 0.0 and _eh2_d_zero.free_heat_kw == 0.0
    and _eh2_d_edge.displacement == 1.0 and _eh2_d_edge.free_heat_kw == 4.0
    and _eh2_d_flat.wood_energy_kwh > 0.0 and _eh2_d_flat.displacement == 0.0 and _eh2_d_flat.free_heat_kw == 0.0,
    f"zero={_eh2_d_zero.displacement} edge={_eh2_d_edge.displacement} flat={_eh2_d_flat.displacement}",
)

# forecast_free_heat guards, budget cap, and tank_modelled flag.
_eh2_fc = ExternalHeatDetector(_eh2_cfg)
_eh2_fc.state.free_heat_kw = 2.0
_eh2_fc.state.wood_energy_kwh = None
_eh2_fc_unbounded = _eh2_fc.forecast_free_heat(4, 1.0, tank_modelled=False)
_eh2_fc_dt0 = _eh2_fc.forecast_free_heat(4, 0.0)
_eh2_fc.state.wood_energy_kwh = 0.5
_eh2_fc_capped = _eh2_fc.forecast_free_heat(4, 1.0, tank_modelled=False)
_eh2_fc_modelled = _eh2_fc.forecast_free_heat(4, 1.0, tank_modelled=True)
R.check(
    "external heat: forecast handles dt=0, unbudgeted None energy, budget cap, and tank_modelled bypass",
    _eh2_fc_dt0 == [0.0, 0.0, 0.0, 0.0]
    and _eh2_fc_unbounded == [2.0, 1.0, 0.0, 0.0]
    and _eh2_fc_capped == [0.5, 0.0, 0.0, 0.0]
    and _eh2_fc_modelled == [2.0, 1.0, 0.0, 0.0],
    f"dt0={_eh2_fc_dt0} unb={_eh2_fc_unbounded} cap={_eh2_fc_capped} mod={_eh2_fc_modelled}",
)

# _displacement_dict publishes displacement/free_heat_kw and wood_energy_kwh when present.
_eh2_pub = _eh2_mod.ExternalHeatState(displacement=0.5, free_heat_kw=2.0, wood_energy_kwh=4.2).as_dict()
R.check(
    "external heat: as_dict publishes displacement, free_heat_kw, and wood_energy_kwh",
    _eh2_pub.get("displacement") == 0.5 and _eh2_pub.get("free_heat_kw") == 2.0
    and _eh2_pub.get("wood_energy_kwh") == 4.2,
    repr(_eh2_pub),
)

R.section("R12-SURV-b3-inputs: exact age boundaries and unknown-unit debug log in inputs.py")
_ib3_now = datetime(2026, 6, 1, 12, 0, tzinfo=UTC)
_ib3_limit = 10.0
_ib3_eq_state = FakeState("21.0", last_updated=_ib3_now - timedelta(minutes=_ib3_limit))
_ib3_over_state = FakeState("21.0", last_updated=_ib3_now - timedelta(minutes=_ib3_limit + 0.1))
_ib3_r_eq = _InReader(
    FakeHass({"sensor.ib3_eq": _ib3_eq_state, "sensor.ib3_over": _ib3_over_state}),
    {"k_eq": "sensor.ib3_eq", "k_over": "sensor.ib3_over"},
    now=lambda: _ib3_now,
)
_ib3_rd_eq = _ib3_r_eq.read("k_eq", max_age_minutes=_ib3_limit)
_ib3_rd_over = _ib3_r_eq.read("k_over", max_age_minutes=_ib3_limit)
R.check(
    "InputReader._age_gate accepts age equal to limit and marks strictly older stale",
    _ib3_rd_eq.ok and _ib3_rd_eq.problem is None
    and (not _ib3_rd_over.ok and _ib3_rd_over.problem == "stale"),
    f"eq=({_ib3_rd_eq.ok},{_ib3_rd_eq.problem}) over=({_ib3_rd_over.ok},{_ib3_rd_over.problem})",
)

_ib3_zero_state = FakeState("21.0", last_updated=_ib3_now)
_ib3_future_state = FakeState("21.0", last_updated=_ib3_now + timedelta(seconds=1))
R.check(
    "age_of returns timedelta(0) at age 0 and None for a future stamp",
    _ig_in.age_of(_ib3_zero_state, _ib3_now) == timedelta(0)
    and _ig_in.age_of(_ib3_future_state, _ib3_now) is None,
    f"zero={_ig_in.age_of(_ib3_zero_state, _ib3_now)!r} future={_ig_in.age_of(_ib3_future_state, _ib3_now)!r}",
)


class _Ib3LogCap(_zg_logging.Handler):
    def __init__(self):
        super().__init__()
        self.messages = []

    def emit(self, record):
        self.messages.append(record.getMessage())


_ib3_cap = _Ib3LogCap()
_ib3_prev_lvl = _ig_in._LOGGER.level
_ib3_prev_prop = _ig_in._LOGGER.propagate
_ig_in._LOGGER.addHandler(_ib3_cap)
_ig_in._LOGGER.setLevel(_zg_logging.DEBUG)
_ig_in._LOGGER.propagate = False
try:
    _ib3_cap.messages.clear()
    _ig_in._value_in_model_units(FakeState("5.0", unit="W"), 5.0, _ig_in.InputReading("k", "sensor.p"))
    _ib3_w_msgs = list(_ib3_cap.messages)
    _ib3_cap.messages.clear()
    _ig_in._value_in_model_units(FakeState("5.0", unit="bogus"), 5.0, _ig_in.InputReading("k", "sensor.p"))
    _ib3_bogus_msgs = list(_ib3_cap.messages)
finally:
    _ig_in._LOGGER.removeHandler(_ib3_cap)
    _ig_in._LOGGER.setLevel(_ib3_prev_lvl)
    _ig_in._LOGGER.propagate = _ib3_prev_prop
R.check(
    "_value_in_model_units logs debug for an unknown unit and stays silent for a power unit",
    not _ib3_w_msgs and len(_ib3_bogus_msgs) == 1 and "bogus" in _ib3_bogus_msgs[0],
    f"w={_ib3_w_msgs!r} bogus={_ib3_bogus_msgs!r}",
)


from heatpump_optimizer.heat_energy import HeatEnergyMeter as _brc_HEM  # noqa: E402
_brc_hm = _brc_HEM()
_brc_sh_planned = _brc_hm.booked_dhw_share((1.0, 1.0))
_brc_hm_unp = _brc_HEM()
_brc_hm_unp.tank_c = (45.0, 50.0)
_brc_sh_unp = _brc_hm_unp.booked_dhw_share((2.0, 0.0))
_brc_hm_dw = _brc_HEM()
_brc_t0, _brc_t1 = datetime(2026, 3, 1, 12, 0, tzinfo=UTC), datetime(2026, 3, 1, 12, 15, tzinfo=UTC)
_brc_hm_dw.dwell.observe(_brc_t0, "dhw", _brc_t0)
_brc_hm_dw.dwell.observe(_brc_t1, "dhw", _brc_t0)
_brc_hm_dw.cycle = (_brc_t0, _brc_t1)
_brc_sh_dwell = _brc_hm_dw.booked_dhw_share((1.0, 0.0))
R.check(
    "HeatEnergyMeter.booked_dhw_share returns planned fraction, 1.0 on unplanned tank rise, and dwell share",
    _brc_sh_planned == 0.5 and _brc_sh_unp == 1.0 and _brc_sh_dwell == 1.0,
    f"planned={_brc_sh_planned} dwell={_brc_sh_dwell} unp={_brc_sh_unp}",
)

# A power or flow reading past what a house carries is a fault code or a wrong
# unit, not a measurement: one "implausible" rule, as for temperatures. The
# null controls are the largest ordinary reading of each quantity and the house
# meter, which has no ceiling.
R.section("a power or flow reading past its ceiling reads missing")


def _pw_read(key, raw, unit, how="read_power_kw"):
    reader = _InReader(FakeHass({"sensor.x": FakeState(raw, unit=unit)}), {key: "sensor.x"})
    got = getattr(reader, how)(key)
    return got.value, got.problem, reader.health.readings[key].problem


# (slot, refused raw and unit, admitted raw and unit, kW admitted)
_PW_ARMS = (
    (_in_const.CONF_THERMAL_POWER_ENTITY, (("4294967295", "W"), ("6000", "kW")), ("70000", "W"), 70.0),
    (_in_const.CONF_POWER_ENTITY, (("65535", "W"), ("2000", "kW")), ("38000", "W"), 38.0),
    (_in_const.CONF_ROOM_SOURCE_A_POWER_ENTITY, (("65535", "W"), ("1000", "kW")), ("50000", "W"), 50.0),
    (_in_const.CONF_ROOM_SOURCE_B_POWER_ENTITY, (("65535", "W"), ("1000", "kW")), ("50000", "W"), 50.0),
)
for _pw_key, _pw_bad, _pw_good, _pw_kw in _PW_ARMS:
    _pw_got = [_pw_read(_pw_key, raw, unit) for raw, unit in _pw_bad]
    _pw_ok = _pw_read(_pw_key, *_pw_good)
    R.check(
        f"{_pw_key}: a reading past the ceiling is implausible, with no value",
        all(g == (None, "implausible", "implausible") for g in _pw_got),
        f"{_pw_got}",
    )
    R.check(f"{_pw_key}: the largest ordinary reading stands (null control)",
            _pw_ok == (_pw_kw, None, None), f"{_pw_ok}")
    _pw_state = [
        _InReader(FakeHass({"sensor.x": FakeState(raw, unit=unit)}), {_pw_key: "sensor.x"}).read_state_power_kw(
            _pw_key, entity_id="sensor.x", sign="signed")
        for raw, unit in (_pw_bad[0], _pw_good)
    ]
    R.check(f"{_pw_key}: the live-state power read holds the same ceiling",
            _pw_state == [None, _pw_kw], f"{_pw_state}")
R.check(
    "the house meter keeps its reading, export and overload alike: missing, it would free the fuse guard",
    [_pw_read(_in_const.CONF_HOUSE_POWER_ENTITY, raw, "W")[0] for raw in ("-12000", "4294967295")]
    == [-12.0, 4294967.295],
)
for _pw_key in (_in_const.CONF_FLOW_METER_ENTITY, _in_const.CONF_HOUSE_FLOW_METER_ENTITY):
    _pw_got = [_pw_read(_pw_key, "65535", unit, "read_flow_kg_s") for unit in ("L/min", "L/h")]
    _pw_ok = _pw_read(_pw_key, "3600", "L/h", "read_flow_kg_s")
    R.check(f"{_pw_key}: a flow past the ceiling is implausible, with no value",
            all(g == (None, "implausible", "implausible") for g in _pw_got), f"{_pw_got}")
    R.check(f"{_pw_key}: an ordinary flow stands (null control)",
            _pw_ok[1:] == (None, None) and 0.9 < _pw_ok[0] < 1.1, f"{_pw_ok}")
    _pw_edge = [_pw_read(_pw_key, raw, "kg/s", "read_flow_kg_s") for raw in ("0", "15")]
    R.check(f"{_pw_key}: a flow of zero and one at the ceiling both stand",
            _pw_edge == [(0.0, None, None), (15.0, None, None)],
            f"{_pw_edge}")
R.check(
    "a power reading exactly at its ceiling stands",
    [_pw_read(_in_const.CONF_THERMAL_POWER_ENTITY, "100", "kW")[:2],
     _pw_read(_in_const.CONF_POWER_ENTITY, "60", "kW")[:2]] == [(100.0, None), (60.0, None)],
)

R.section("One owner per feed: prices, weather and the event detectors (R13-SEAM-FEEDS)")
import ast as _sp_ast  # noqa: E402
import asyncio as _asyncio  # noqa: E402
import inspect as _sp_inspect  # noqa: E402
import logging as _sf_logging  # noqa: E402
import random as _sf_random  # noqa: E402
from datetime import timezone as _ff_tz  # noqa: E402
from pathlib import Path as _sp_Path  # noqa: E402
from unittest import mock as _ek_mock  # noqa: E402

import numpy as _br_np  # noqa: E402
from homeassistant.exceptions import HomeAssistantError as _FF_HAError  # noqa: E402
from homeassistant.util import dt as _fh_dt  # noqa: E402

from heatpump_optimizer import const as _ff_const, coordinator as _br_co  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _FF_Coord  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    circulation as _sf_circ, config_flow as _sf_flow, event_watch as _sf_ew,
    inputs as _sf_inputs, open_meteo as _sf_om, plan_step as _sf_step, price_feed as _sf_pf, price_model as _sf_pm,
    tibber as _sf_tib, weather_feed as _sf_wf)

_SF_T0 = datetime(2026, 1, 15, 6, 0, tzinfo=_ff_tz.utc)
_SF_WX = "weather.home"


class _SfWarnings(_sf_logging.Handler):
    """Every WARNING or worse the package logs while it is attached."""

    def __init__(self):
        super().__init__(_sf_logging.WARNING)
        self.texts = []

    def emit(self, record):
        self.texts.append(record.getMessage())

    def __enter__(self):
        _sf_logging.getLogger("heatpump_optimizer").addHandler(self)
        return self.texts

    def __exit__(self, *_exc):
        _sf_logging.getLogger("heatpump_optimizer").removeHandler(self)


def _sf_rows(temps, start=_SF_T0, **more):
    return [{"datetime": (start + timedelta(hours=h)).isoformat(), "temperature": t, "wind_speed": 3.0,
             "precipitation": 0.0, **more} for h, t in enumerate(temps)]


def _sf_weather(replies, live, hours=None, config=None):
    """A coordinator after one weather fetch per reply (``"raise"`` raises), at ``hours`` after _SF_T0; the entity
    shows ``live`` (one value per fetch). Returns it with the clock left at the last fetch."""
    hass = FakeHass()
    coord = _FF_Coord(hass, FakeEntry(data={_ff_const.CONF_WEATHER_ENTITY: _SF_WX, **(config or {})}))

    async def call(*_a, **_k):
        if reply == "raise":
            raise _FF_HAError("provider down")
        return None if reply is None else {_SF_WX: {"forecast": reply}}

    hass.services.async_call = call
    for i, reply in enumerate(replies):
        _fh_dt.freeze(_SF_T0 + timedelta(hours=hours[i] if hours else i))
        shown = live[i] if isinstance(live, list) else live
        hass.states.set(_SF_WX, FakeState("cloudy", attributes={} if shown is None else {"temperature": shown, "temperature_unit": "°C"}))
        _asyncio.run(coord._fetch_weather_forecast())
    return coord


def _sf_outdoor(coord, steps=96):
    now = _fh_dt.now()
    offset = int((now - now.replace(hour=0, minute=0)).total_seconds() // 900)
    return coord._weather_series(steps, now.replace(hour=0, minute=0, second=0, microsecond=0), offset)[0]


def _sf_notice(coord, notice):
    return [row for row in getattr(coord.hass, "issues", None) or [] if row[1].startswith(notice)]


try:
    # D1-s2-01: whatever way the first fetch fails, the plan stands on what the weather entity shows now.
    _sf_first = {name: _sf_weather([reply], -15.0) for name, reply in (("raise", "raise"), ("empty", []), ("none", None))}
    _sf_got = {name: (set(_sf_outdoor(c)), c._weather.outdoor_now(_fh_dt.now()), c._weather.stale_hours()) for name, c in _sf_first.items()}
    R.check("a first forecast that raises, is empty or is missing plans on the weather entity's own temperature, marked stale (D1-s2-01)",
            _sf_got == dict.fromkeys(("raise", "empty", "none"), ({-15.0}, -15.0, 0.0)), f"{_sf_got}")
    _sf_moved = _sf_weather(["raise", [], None], [-15.0, -9.0, None])
    with _SfWarnings() as _sf_said:
        _sf_weather([None], -15.0)
    R.check("a reply without the entity says so", [t.split(".")[0] + t.split(".")[1][:5] for t in _sf_said if "No forecast" in t] == ["No forecast data returned for weatherhome"], f"{_sf_said}")
    R.check("the stand-in follows the entity at every failed fetch, and stays where the entity shows nothing",
            set(_sf_outdoor(_sf_moved)) == {-9.0} and _sf_moved._weather.fabricated, f"{set(_sf_outdoor(_sf_moved))}")
    _sf_dark = _sf_weather(["raise"], None)
    _sf_dark._ctx._current_state.outdoor_temperature = -7.0
    R.check("with no forecast and nothing shown, the house's own last outdoor temperature stands in",
            set(_sf_outdoor(_sf_dark)) == {-7.0} and _sf_dark._weather.outdoor_now(_fh_dt.now()) is None)

    # Before the first fetch of a start, and where nothing answers at all, no reader of the state stands on 5 degrees.
    def _sf_start(live, samples=(), thermometer=None, cycles=1, hours=0.0):
        """What the state's outdoor temperature is after ``cycles`` reads of a new instance that has fetched nothing."""
        _fh_dt.freeze(_SF_T0 + timedelta(hours=hours))
        hass = FakeHass({_SF_WX: FakeState("cloudy", attributes={} if live is None else {"temperature": live, "temperature_unit": "°C"}),
                         **({} if thermometer is None else {"sensor.out": FakeState(str(thermometer), unit="°C")})})
        coord = _FF_Coord(hass, FakeEntry(data={_ff_const.CONF_WEATHER_ENTITY: _SF_WX, "outdoor_temp_entity": "sensor.out"}))
        for age_h, outdoor in samples:
            coord._accuracy.record(_br_co.AccuracySample(when=_fh_dt.now() - timedelta(hours=age_h), outdoor_temp=outdoor))
        for _ in range(cycles):
            _asyncio.run(coord._update_current_state())
        return coord._ctx._current_state.outdoor_temperature

    _sf_starts = {
        "the weather entity answers": _sf_start(-15.0, [(1, 3.0)]), "silent, a stored interval": _sf_start(None, [(30, -2.0), (5, -15.0), (4, None)], cycles=3),
        "silent, a week old": _sf_start(None, [(168, -15.0)]), "silent, older": _sf_start(None, [(168.1, -15.0)]),
        "silent, ahead of the clock": _sf_start(None, [(-1, -15.0)]), "a thermometer": _sf_start(-15.0, [(1, 3.0)], thermometer=-8.0)}
    R.check("a start stands on what the weather entity shows before it has asked for a forecast, and where that is silent on the newest "
            "settled interval of the last week; only a house that never knew one has the model's default (D1-s2-01)",
            _sf_starts == {"the weather entity answers": -15.0, "silent, a stored interval": -15.0, "silent, a week old": -15.0, "silent, older": 5.0,
                           "silent, ahead of the clock": 5.0, "a thermometer": -8.0}, f"{_sf_starts}")
    with _SfWarnings() as _sf_said:
        _sf_texts = [_sf_notice(_sf_weather([reply, [], []], live, [0, 1, 8]), "weather_feed_stale")[0][2]["translation_key"] for reply, live in (
            (_sf_rows([-4.0] * 48), -5.0), ([], -5.0), ([], None))]
    R.check("the log and the notice say a last forecast is planned on only where one is held",
            _sf_texts == ["weather_feed_stale", "weather_feed_stale_no_forecast", "weather_feed_stale_no_forecast"]
            and [t.split("continue on ")[1] for t in _sf_said if "continue on" in t] == [f"{x}, marked stale." for x in (
                "the last forecast", "the weather entity's current temperature", "the model's default outdoor temperature")], f"{_sf_texts} {_sf_said}")

    # One answer for the state and the plan, at every rank (the live review's F4 to F9).
    _sf_rank = _sf_weather([_sf_rows([-4.0] * 48)], 11.0)
    _sf_rank._weather.look(_sf_rank.hass.states.get(_SF_WX))
    _sf_rank_got = (_sf_rank._weather.outdoor_now(_fh_dt.now()), _sf_outdoor(_sf_rank)[0])
    _sf_rank._weather.look(None)
    R.check("a forecast that covers now outranks what the entity shows, and an entity that went silent shows nothing",
            _sf_rank_got == (-4.0, -4.0) and _sf_rank._weather.live is None, f"{_sf_rank_got}")
    _sf_out_of = _sf_weather([_sf_rows([-9.0 if h % 24 < 12 else -1.0 for h in range(48)]), []], [-9.0, None], [0, 50])
    _sf_out_pair = [(_fh_dt.freeze(_SF_T0 + timedelta(hours=h)), _sf_out_of._weather.outdoor_now(_fh_dt.now()), _sf_outdoor(_sf_out_of)[0])[1:] for h in (50, 62)]
    _sf_brief = _sf_wf.WeatherFeed(_sf_rows([1.0, 2.0]))
    R.check("past a forecast's end with a silent entity the state and the plan read the same hour of its last day, a short one's last row",
            _sf_out_pair == [(-9.0, -9.0), (-1.0, -1.0)] and _sf_brief.outdoor_now(_SF_T0 + timedelta(hours=5)) == 2.0, f"{_sf_out_pair}")
    _fh_dt.freeze(_SF_T0 + timedelta(hours=40))
    _sf_tail = _sf_outdoor(_sf_out_of)
    R.check("the hours past the end of a forecast that still covers now read its last day too, not its last row",
            _sf_tail[:32] == [-1.0] * 32 and _sf_tail[32:80] == [-9.0] * 48 and _sf_tail[80:] == [-1.0] * 16, f"{_sf_tail[::4]}")
    _sf_stamps = [_SF_T0 + timedelta(hours=h) for h in (*range(24), 23)]
    R.check("and a last stamp that is there twice takes none of that day away",
            _sf_step.read_instants(_sf_stamps, [_SF_T0 + timedelta(hours=h) for h in (23.5, 24, 49)]) == [_SF_T0 + timedelta(hours=h) for h in (23.5, 0, 1)]
            and _sf_step.read_instants(_sf_stamps[:1] * 2, [_SF_T0]) == [_SF_T0] and _sf_step.read_instants([], [_SF_T0]) == [_SF_T0])
    _sf_gusty = _sf_wf.WeatherFeed(_sf_rows([1.0]))
    _sf_gusty.look(FakeState("x", attributes={"temperature": 1.0, "wind_speed": 36.0, "wind_speed_unit": "km/h"}))
    R.check("past the forecast's end the wind of now is what the entity shows", _sf_gusty.wind_and_rain(_SF_T0 + timedelta(hours=9)) == (10.0, 0.0)
            and _sf_gusty.wind_and_rain(_SF_T0) == (3.0, 0.0))
    R.check("a unit that is no text reads as the metric default",
            _sf_wf._forecast_in_model_units(FakeState("x", attributes={"wind_speed_unit": ["km/h"], "precipitation_unit": {}}), _sf_si_rows := [{"temperature": 1.0}]) is _sf_si_rows)

    # What nobody knew is no sample, so a silent spell neither renews a stored level nor stores the default as one.
    def _sf_silent(samples):
        _fh_dt.freeze(_SF_T0)
        coord = _FF_Coord(FakeHass(), FakeEntry(data={_ff_const.CONF_WEATHER_ENTITY: _SF_WX}))
        waited = _ek_mock.AsyncMock(side_effect=lambda: [coord._accuracy.record(x) for x in samples])
        with _ek_mock.patch.object(coord._accuracy_store, "async_wait_for_read", waited):
            for _ in range(2):
                _asyncio.run(coord._update_current_state())
        return coord, waited.await_count

    _sf_kept, _sf_waits = _sf_silent([_br_co.AccuracySample(when=_SF_T0 - timedelta(days=6), outdoor_temp=-12.0)])
    _sf_never, _ = _sf_silent([])
    with _SfWarnings() as _sf_said:
        for _sf_c in (_sf_kept, _sf_never):
            _asyncio.run(_sf_c._fetch_weather_forecast())
    R.check("the stored level is read once its store has been, once; it and the default are marked as known by nobody now, and named for what they are",
            [(c._ctx._current_state.outdoor_temperature, c._weather.level_c, c._weather.level_known) for c in (_sf_kept, _sf_never)] == [
                (-12.0, -12.0, False), (5.0, None, False)] and _sf_waits == 1
            and [t.split("continue on ")[1] for t in _sf_said if "continue on" in t] == [
                "the last known outdoor temperature, marked stale.", "the model's default outdoor temperature, marked stale."]
            and _sf_rank._weather.level_known, f"{_sf_waits} {_sf_said}")

    for _sf_c in (_sf_kept, _sf_rank):
        _sf_c._result = SimpleNamespace(predicted_indoor_temps=[20.0, 20.1], predicted_temp_steps=[20.0, 20.1], space_heat_power_steps=[1.0], dhw_power_steps=[0.0], optimal_setpoints=[1.0], step_starts=[_SF_T0, _SF_T0 + timedelta(minutes=30)], predicted_load_power=[0.4])
        _asyncio.run(_sf_c._update_current_state())
        _sf_c._record_accuracy()
    R.check("the learner's next sample has the level of a house that knows it, and none where nobody does",
            [c._pending_prediction and c._pending_prediction["outdoor"] for c in (_sf_kept, _sf_rank)] == [None, _sf_rank._ctx._current_state.outdoor_temperature], f"{[c._pending_prediction for c in (_sf_kept, _sf_rank)]}")

    # A forecast that has ended: its last day's shape, lifted to the live level; a thermometer still wins.
    _sf_day = [-10.0 + 4.0 * (h % 24 >= 12) for h in range(24)]
    _sf_ended = {shown: _sf_weather([_sf_rows(_sf_day), []], [-10.0, shown], [0, 30]) for shown in (1.0, None)}
    _sf_lift = [round(a - b, 9) for a, b in zip(_sf_outdoor(_sf_ended[1.0]), _sf_outdoor(_sf_ended[None]))]
    R.check("an ended forecast repeats its last day at the level the entity shows now; null: shown nothing, at the level it had (D1-s2-01)",
            set(_sf_lift) == {1.0 - _sf_outdoor(_sf_ended[None])[0]} and _sf_outdoor(_sf_ended[1.0])[0] == 1.0
            and len(set(_sf_outdoor(_sf_ended[1.0]))) == 2 and _sf_ended[1.0]._weather.outdoor_now(_fh_dt.now()) == 1.0, f"{set(_sf_lift)}")
    _sf_probe = _sf_weather([_sf_rows(_sf_day), []], [-10.0, 1.0], [0, 30])
    _sf_probe._input_health = SimpleNamespace(live=lambda _slot: -3.0)
    R.check("an outdoor thermometer outranks the weather entity", _sf_outdoor(_sf_probe)[0] == -3.0, f"{_sf_outdoor(_sf_probe)[0]}")

    # A repeated day is planned on; what protects the house, the screen and the stored sample read only what is current.
    def _sf_readers(hour, shown):
        coord = _sf_weather([_sf_rows([6.0] * 48), []], [6.0, shown], [0, hour])
        _asyncio.run(coord._update_current_state())
        now = _fh_dt.now()
        return {"frost hold": coord.arbiter_inputs().outdoor_c, "tank stop": _br_co._space_facts(coord, now).forecast_c,
                "sensor": coord._grid_view()["outdoor_forecast_temperature"],
                "sample": coord._weather.if_known(coord._ctx._current_state.outdoor_temperature),
                "plan": coord._ctx._current_state.outdoor_temperature}

    _sf_read_at = {case: _sf_readers(*case) for case in ((47, None), (49, 2.0), (49, None), (144, None))}
    for _sf_reader in ("frost hold", "tank stop", "sensor", "sample"):
        _sf_got_c = [got[_sf_reader] for got in _sf_read_at.values()]
        R.check(f"{_sf_reader}: the row that covers now, else what the entity shows, else nothing; no repeated day",
                _sf_got_c == [6.0, 2.0, None, None], f"{_sf_got_c}")
    R.check("and the plan still stands on the repeated day",
            [_sf_read_at[case]["plan"] for case in ((49, None), (144, None))] == [6.0, 6.0], f"{_sf_read_at}")

    # D1-s3-01: a reply without temperatures is no forecast; a gap in one is read off its neighbours.
    _sf_good = [-12.0 + 0.25 * h for h in range(48)]
    _sf_kept = {}
    for _sf_name, _sf_bad in (("none", [None] * 48), ("text", ["cold"] * 48), ("nan", [float("nan")] * 48), ("first row only", [-3.0] + [None] * 47)):
        _sf_c = _sf_weather([_sf_rows(_sf_good), _sf_rows(_sf_bad)], -12.0, [0, 0.25])
        _sf_kept[_sf_name] = ([r["temperature"] for r in _sf_c._weather.rows] == _sf_good, _sf_c._weather.stale_hours() == 0.0)
    R.check("a reply without usable temperatures leaves the held forecast, marked stale (D1-s3-01)",
            set(_sf_kept.values()) == {(True, True)}, f"{_sf_kept}")
    _sf_half = {n: _sf_wf.forecast_reply_problem(_sf_rows([-1.0] * n + [None] * (25 - n)), _SF_T0, _SF_WX) for n in (11, 12)}
    R.check("half of the plan's 24 rows with a temperature are enough, fewer are not",
            _sf_half == {11: f"Forecast for {_SF_WX} carries too few temperatures", 12: None}, f"{_sf_half}")
    R.check("only the rows the plan is made on count: temperatures that start after a day are no forecast of it",
            _sf_wf.forecast_reply_problem(_sf_rows([None] * 24 + [-1.0] * 72), _SF_T0, _SF_WX) is not None
            and _sf_wf.forecast_reply_problem(_sf_rows([-1.0] * 24 + [None] * 72), _SF_T0, _SF_WX) is None)
    _sf_gap = [r["temperature"] for r in _sf_weather([_sf_rows([None, -4.0, None, None, 2.0, 3.0, 4.0, None])], 9.0)._weather.rows]
    R.check("a missing temperature is read between its neighbours, and past either end off the nearest",
            _sf_gap == [-4.0, -4.0, -2.0, 0.0, 2.0, 3.0, 4.0, 4.0], f"{_sf_gap}")
    _sf_undated = _sf_wf._with_temperatures([{"temperature": 1.0}, {"temperature": None}, {"temperature": 3.0}], _SF_T0)
    R.check("undated rows are filled by position", [r["temperature"] for r in _sf_undated] == [1.0, 2.0, 3.0], f"{_sf_undated}")
    _sf_whole = _sf_rows(_sf_good)
    R.check("null control: a whole reply is held as it came", _sf_weather([_sf_whole], 0.0)._weather.rows == _sf_rows(_sf_good)
            and _sf_wf._with_temperatures(_sf_whole, _SF_T0) is _sf_whole)
    R.check("no reader invents a temperature: a held row without one is left out of the series",
            _sf_wf.WeatherFeed([{"temperature": None, "wind_speed": 9.0}, {"temperature": 2.0, "wind_speed": 1.0}]).trajectories(
                [_SF_T0], _SF_T0, 4, None, None)[0] == [2.0] * 4)

    # A dead feed raises a notice: once it has failed six hours, until it answers.
    _sf_due = {h: len(_sf_notice(_sf_weather([_sf_rows(_sf_good), [], []], -5.0, [0, 1, 1 + h]), "weather_feed_stale")) for h in (5.9, 6.0)}
    _sf_back = _sf_weather([[], [], _sf_rows(_sf_good)], -5.0, [0, 7, 8])
    R.check("a weather feed that has failed for six hours raises its repair, which its next forecast clears",
            _sf_due == {5.9: 0, 6.0: 1} and not _sf_notice(_sf_back, "weather_feed_stale"), f"{_sf_due}")
    _sf_none = _FF_Coord(FakeHass(), FakeEntry(data={}))
    for _sf_h in (0, 9):
        _fh_dt.freeze(_SF_T0 + timedelta(hours=_sf_h))
        _asyncio.run(_sf_none._fetch_weather_forecast())
    R.check("a house without a weather entity gets no such repair", not _sf_notice(_sf_none, "weather_feed_stale") and _sf_none._weather.stale_hours() == 9.0)
    R.check("the recorded forecast says whether it was fabricated",
            _sf_first["empty"]._weather.fabricated and not _sf_back._weather.fabricated)
finally:
    _fh_dt.freeze(None)

# The detectors on their own: each answers from what it is told, and keeps what a restart needs.
_sf_heavy, _sf_days = _ff_const.SNOW_HEAVY_CM, _ff_const.SNOW_ROOF_DAYS


def _sf_snowed(*reads, roof=None):
    """(damped, centimetres) after each (hours since _SF_T0, cm/h) read."""
    roof = roof or _sf_ew.RoofSnow()
    return [(roof.observe(_SF_T0 + timedelta(hours=h), rate), round(roof.accum_cm, 6)) for h, rate in reads]


_sf_decay = _br_np.exp(-1 / 24.0)
_sf_full = _sf_ew.RoofSnow(accum_cm=_sf_heavy, heavy_at=None)
R.check("roof snow: the first read books nothing, an hour books its fall, a day decays it by 1/e, and a gap books six hours at most, none back in time",
        [cm for _, cm in _sf_snowed((0, 1.0), (1, 1.0), (25, 0.0))] == [0.0, 1.0, round(float(_br_np.exp(-1)), 6)]
        and _sf_snowed((0, 1.0), (48, 1.0))[1][1] == 6.0 and _sf_snowed((5, 1.0), (4, 1.0), roof=_sf_ew.RoofSnow(accum_cm=2.0))[1][1] == 2.0)
R.check("roof snow: the roof is taken as covered from exactly the heavy depth on, until exactly the holding time has passed",
        _sf_full.observe(_SF_T0, 0.0) is True and _sf_ew.RoofSnow(accum_cm=_sf_heavy - 0.01).observe(_SF_T0, 0.0) is False
        and [_sf_ew.RoofSnow(heavy_at=_SF_T0).observe(_SF_T0 + timedelta(days=_sf_days, seconds=s), 0.0) for s in (-1, 0)] == [True, False])
_sf_stored = _sf_ew.RoofSnow(1.23456, _SF_T0, _SF_T0 - timedelta(hours=3)).stored()
_sf_again = _sf_ew.RoofSnow()
_sf_again.restore(_sf_stored)
_sf_bad_snow = _sf_ew.RoofSnow(5.0, _SF_T0, _SF_T0)
_sf_bad_snow.restore({"snow_accum_cm": -3.0, "snow_accum_last": "never", "last_heavy_snow": None})
R.check("roof snow survives a restart; a negative depth is none, an unreadable clock is none, and one never stored keeps what there is",
        (_sf_again.accum_cm, _sf_again.read_at, _sf_again.heavy_at) == (1.235, _SF_T0, _SF_T0 - timedelta(hours=3))
        and (_sf_bad_snow.accum_cm, _sf_bad_snow.read_at, _sf_bad_snow.heavy_at) == (0.0, None, _SF_T0)
        and _sf_ew.RoofSnow().stored() == {"snow_accum_cm": 0.0, "snow_accum_last": None, "last_heavy_snow": None}, f"{_sf_stored}")


def _sf_heater(overs):
    watch = _sf_ew.ImmersionWatch()
    return [(watch.observe(_SF_T0 + timedelta(minutes=i), over, 9.0, 3.0), watch.active) for i, over in enumerate(overs)], watch


_sf_latch, _sf_watch = _sf_heater([1, 0, 1, 1, 1, 0, 1, 0, 0, 0])
R.check("the heater is latched by two samples over in a row and released by two under, each spoken of once",
        _sf_latch == [(False, False)] * 3 + [(True, True)] + [(False, True)] * 4 + [(False, False)] * 2
        and _sf_watch.events == [(_SF_T0 + timedelta(minutes=3)).isoformat()] and len(_sf_watch.log.evidence) == 2, f"{_sf_latch}")
for _sf_i in range(25):
    _sf_watch.record(_SF_T0 + timedelta(hours=_sf_i))
_sf_events = list(_sf_watch.events)
_sf_watch.restore([_SF_T0.isoformat(), "junk", (_SF_T0 - timedelta(seconds=1)).isoformat()])
R.check("the last 20 rescues are kept, and counted from a given instant on, unreadable ones left out",
        len(_sf_events) == 20 and _sf_events[-1] == (_SF_T0 + timedelta(hours=24)).isoformat() and _sf_watch.since(_SF_T0) == 1)
_sf_cut = _sf_ew.PowerCut()
_sf_cut_before = (_sf_cut.recovering(_SF_T0), _sf_cut.queues_dhw(_SF_T0))
_sf_cut.begin(_SF_T0)
_sf_ends = [[ask(_SF_T0 + span + timedelta(seconds=s)) for s in (-1, 0)] for ask, span in (
    (_sf_cut.recovering, timedelta(hours=_ff_const.OUTAGE_RECOVERY_HOURS)), (_sf_cut.queues_dhw, timedelta(minutes=_ff_const.OUTAGE_DHW_DELAY_MINUTES)))]
R.check("a power cut opens its two windows, each to its own end", _sf_cut_before == (False, False) and _sf_ends == [[True, False]] * 2, f"{_sf_ends}")
_sf_gap_min = _ff_const.OUTAGE_GAP_MINUTES
_sf_gaps = [_sf_ew.outage_reading(None if m is None else (_SF_T0 - timedelta(minutes=m)).isoformat(), _SF_T0, ahead)
            for m, ahead in ((_sf_gap_min, False), (_sf_gap_min + 1, False), (1, True), (-1, False), (None, True), (0, False))]
R.check("what reads as a power cut: a gap past the limit, or a heartbeat ahead of the clock; no heartbeat does not",
        _sf_gaps == [None, f"Update gap of {_sf_gap_min + 1:.0f} minutes", "A heartbeat ahead of the clock", "A heartbeat ahead of the clock", None, None], f"{_sf_gaps}")
_sf_out = _sf_ew.FeedOutage()
_sf_ran = [_sf_out.stale_hours(_SF_T0), _sf_out.failed(_SF_T0), _sf_out.failed(_SF_T0 + timedelta(hours=1)), _sf_out.stale_hours(_SF_T0 + timedelta(hours=1)),
           _sf_out.stale_hours(_SF_T0 - timedelta(hours=1)), _sf_out.failed(_SF_T0 - timedelta(hours=1)), _sf_out.stale_hours(_SF_T0), _sf_out.ask_reauth(),
           _sf_out.ask_reauth(), _sf_out.recovered(), _sf_out.recovered(), _sf_out.stale_hours(_SF_T0), _sf_out.ask_reauth()]
R.check("a feed's outage counts its failures from the first, is dated anew where the clock was set back, and asks for a token once",
        _sf_ran == [None, 1, 2, 1.0, None, 3, 1.0, True, False, 3, 0, None, True], f"{_sf_ran}")

# The coordinator hands its cycle to them.
_sf_hub = _FF_Coord(FakeHass(), FakeEntry(data={"outage_recovery_enabled": True, "immersion_feedback_enabled": True, "snow_roof_factor_enabled": True,
                                                "dhw_enabled": True}))
_sf_plain = _FF_Coord(FakeHass(), FakeEntry(data={"outage_recovery_enabled": False, "immersion_feedback_enabled": False, "snow_roof_factor_enabled": False}))
_fh_dt.freeze(_SF_T0)
try:
    _sf_tick = (_SF_T0 - timedelta(days=1)).isoformat()
    for _sf_c in (_sf_hub, _sf_plain):
        _sf_c._ctx._current_state.dhw_temperature = 58.0
        _sf_c._detect_outage(_sf_tick)
        for _sf_back_h in (1, 2, 3):
            _sf_c._immersion.record(_SF_T0 - timedelta(hours=_sf_back_h))
    _sf_told = [(c._power_cut.recovering(_SF_T0), c._outage_dhw_hold(_SF_T0), c._immersion_dhw_margin(_SF_T0),
                 c._update_snow_memory(_SF_T0, _br_np.array([0.0])), c._roof_snow.read_at) for c in (_sf_hub, _sf_plain)]
    _sf_hub._detect_outage(_SF_T0.isoformat())
    _sf_hub._immersion.restore(_sf_hub._immersion.events[:2])
    _sf_two = _sf_hub._immersion_dhw_margin(_SF_T0)
    _sf_hub._roof_snow.accum_cm = 99.0
    _sf_white = _sf_hub._update_snow_memory(_SF_T0, _br_np.array([]))
    _sf_hub._weather.rows, _sf_hub._price_feed.rows = _sf_rows([1.0]), [{"total": 0.7, "starts_at": _SF_T0.isoformat()}]
    _sf_views = (_sf_hub._current_weather(), _sf_hub._current_spot_price(), _sf_hub.weather_stale_hours(), _sf_plain._current_spot_price())
    _sf_hub._weather._failed("down", None)
    _sf_views += (_sf_hub.weather_stale_hours(),)
finally:
    _fh_dt.freeze(None)
_sf_meter = _FF_Coord(FakeHass(), FakeEntry(data={"heat_pump_power_entity": "sensor.pump"}))
_sf_meter._commanded_split = lambda: (2.0, 0.0)
_sf_space = []
for _sf_kw, _sf_on in ((2.0, False), (2.0, True), (None, False)):
    _sf_meter._measured_power, _sf_meter._immersion.active = _sf_kw, _sf_on
    _sf_space.append(_sf_meter._interval_space_power())
R.check("an interval whose meter is unread, or shows the heater, has no space figure; null: a plain reading has", _sf_space == [2.0, None, None], f"{_sf_space}")
_sf_peaks = []
for _sf_cut_now, _sf_known in ((False, None), (True, None), (True, 3.0)):
    _sf_meter._power_cut = _sf_ew.PowerCut()
    if _sf_cut_now:
        _sf_meter._power_cut.begin(_fh_dt.now())
    with _ek_mock.patch.object(type(_sf_meter._peak_tracker), "threshold_kw", lambda *_a, kw=_sf_known: float("inf") if kw is None else kw):
        _sf_peaks.append(next(c.peak_threshold_kw for c in _sf_meter._solve_hubs(4, banded=False) if hasattr(c, "peak_threshold_kw")))
R.check("after a power cut a month without a peak yet is priced from zero; a known peak, and a month without a cut, are left",
        _sf_peaks == [float("inf"), 0.0, 3.0], f"{_sf_peaks}")
R.check("the recovery, the rescues and the roof act only behind their options, and the cycle's views read the feeds",
        _sf_told == [(True, True, 2.0, False, _SF_T0), (False, False, 0.0, False, None)] and _sf_two == 0.0 and _sf_white is True
        and _sf_views == ((3.0, 0.0), 0.7, None, None, 0.0), f"{_sf_told} {_sf_two} {_sf_white} {_sf_views}")

# What a provider's rows become: the model's units, inside their physical windows.
_SF_US = FakeState("x", attributes={"temperature_unit": "°F", "wind_speed_unit": "mph", "precipitation_unit": "in"})
_SF_SI = FakeState("x", attributes={"temperature_unit": "°C", "wind_speed_unit": "m/s", "precipitation_unit": "mm"})
_sf_us = _sf_wf._forecast_in_model_units(_SF_US, [{"temperature": 32.0, "wind_speed": 2.236936, "precipitation": 0.1}, {"temperature": "cold"}])
_sf_si_rows = [{"temperature": 1.0}]
_sf_mixed = [_sf_wf._forecast_in_model_units(FakeState("x", attributes=a), [{"temperature": 32.0, "wind_speed": 3.6, "precipitation": 1.0}])[0] for a in (
    {"wind_speed_unit": "km/h"}, {"precipitation_unit": "cm"}, {"temperature_unit": "°F"}, {"wind_speed_unit": "furlongs", "precipitation_unit": "cm"})]
R.check("rows are converted field by field where the entity's unit is not the model's, and handed back untouched where all are",
        [round(_sf_us[0][k], 9) for k in ("temperature", "wind_speed", "precipitation")] == [0.0, 1.0, 2.54]
        and _sf_us[1] == {"temperature": "cold", "wind_speed": 0.0, "precipitation": 0.0}
        and _sf_wf._forecast_in_model_units(_SF_SI, _sf_si_rows) is _sf_si_rows
        and [[round(r[k], 9) for k in ("temperature", "wind_speed", "precipitation")] for r in _sf_mixed] == [
            [32.0, 1.0, 1.0], [32.0, 3.6, 10.0], [0.0, 3.6, 1.0], [32.0, 3.6, 10.0]], f"{_sf_us} {_sf_mixed}")
_sf_windowed = _sf_wf._plausible_forecast_rows([{"wind_speed": v, "humidity": h} for v, h in ((100.0, 0.0), (100.1, -0.1), (float("inf"), "x"), (True, None))] + ["x"])
R.check("a value on its window's edge stays, one past it is dropped, and what is no number is left to its reader; a row that is none goes",
        _sf_wf._plausible_forecast_rows(None) == [] and _sf_windowed == [{"wind_speed": 100.0, "humidity": 0.0}, {"wind_speed": None, "humidity": None}, {"wind_speed": None, "humidity": "x"},
                         {"wind_speed": True, "humidity": None}] and _sf_wf._plausible_forecast_rows({"a": 1}) == [], f"{_sf_windowed}")
_sf_two_rows = _sf_rows([1.0, 2.0])
R.check("the row that covers an instant: the first before its time, each for its hour, none after the last",
        [_sf_wf.covering_forecast_row(_sf_two_rows, _SF_T0 + timedelta(hours=h)) for h in (-3, 0, 0.9, 1, 1.9, 2)] == [
            _sf_two_rows[0]] * 3 + [_sf_two_rows[1]] * 2 + [None] and _sf_wf.covering_forecast_row([], _SF_T0) is None)
R.check("a reply that is empty or has ended says so", [_sf_wf.forecast_reply_problem(r, _SF_T0, _SF_WX) for r in ([], _sf_rows([1.0], _SF_T0 - timedelta(hours=2)))] == [
    f"Empty forecast returned for {_SF_WX}", f"Forecast for {_SF_WX} ends before now"])
_sf_air = _sf_wf.WeatherFeed(_sf_rows([1.0, 2.0], humidity=70.0))
_sf_air.rows[0].update(humidity=40.0, wind_speed=-1.0, precipitation=-1.0)
_sf_air.rows[1].update(precipitation=0.5)
R.check("wind and rain are never below zero, and the humidity is the nearest row's, a percentage or nothing",
        _sf_air.wind_and_rain(_SF_T0) == (0.0, 0.0) and _sf_air.wind_and_rain(_SF_T0 + timedelta(hours=1)) == (3.0, 0.5) and _sf_air.wind_and_rain(
            _SF_T0 + timedelta(hours=9)) == (0.0, 0.0) and [_sf_air.humidity(_SF_T0 + timedelta(hours=h)) for h in (0.4, 0.6)] == [40.0, 70.0]
        and [_sf_wf.WeatherFeed([{"humidity": h}] if h is not None else []).humidity(_SF_T0) for h in (0, 100, 101, -1, "wet", None)] == [0.0, 100.0] + [None] * 4)
_sf_sunny = _sf_wf.WeatherFeed(_sf_rows([1.0, 2.0], humidity=70.0, solar_irradiance=-5.0))
_sf_sunny.rows[0].update(precipitation=0.4)
_sf_sunny.rows[1].update(solar_irradiance=None, native_solar_irradiance=300.0, wind_speed=-4.0, precipitation=-2.0, humidity=None)
_sf_track = _sf_sunny.trajectories([_SF_T0 - timedelta(hours=1), _SF_T0, _SF_T0 + timedelta(hours=1)], _SF_T0, 3, None, None)
R.check("the trajectories hold the first row before its time, floor wind, rain and sun at zero, and leave a missing humidity open",
        [list(c) for c in _sf_track[:4]] == [[1.0, 1.0, 2.0], [3.0, 3.0, 0.0], [0.4, 0.4, 0.0], [0.0, 0.0, 300.0]]
        and _sf_track[4][:2] == [70.0, 70.0] and _sf_track[4][2] != _sf_track[4][2], f"{_sf_track}")

# D1-s3-02: a fault that holds is said once.
_sf_entry = FakeEntry(data={"vvc_pump_entity": "switch.vvc"})


def _sf_pump(fails):
    hass = FakeHass({"switch.vvc": FakeState("off")})

    async def call(*_a, **_k):
        if fails:
            raise RuntimeError("offline")
    hass.services.async_call = call
    _sf_circ.commanded(_sf_entry).clear()
    _asyncio.run(_sf_circ.command(hass, _sf_entry, _sf_entry.data, _sf_circ.DHW, True, "test"))


_sf_sent = []
with _ek_mock.patch.object(_sf_circ.off_restore, "async_arm", _ek_mock.AsyncMock(return_value=True)):
    for _sf_word_of, _sf_had in (("off", None), ("off", True), ("unavailable", None), (None, None)):
        _sf_hass = FakeHass({"switch.vvc": FakeState(_sf_word_of)} if _sf_word_of else {})
        _sf_circ.commanded(_sf_entry).clear()
        _sf_circ.commanded(_sf_entry).update({} if _sf_had is None else {"switch.vvc": _sf_had})
        _asyncio.run(_sf_circ.command(_sf_hass, _sf_entry, _sf_entry.data, _sf_circ.DHW, True, "test"))
        _sf_sent.append(len(_sf_hass.services.calls))
R.check("a pump is sent a command it has not had, and none where it has it or cannot be reached", _sf_sent == [1, 0, 0, 0], f"{_sf_sent}")
with _ek_mock.patch.object(_sf_circ.off_restore, "async_arm", _ek_mock.AsyncMock(return_value=True)), _SfWarnings() as _sf_said:
    for _sf_fails in (True, True, True, False, True):
        _sf_pump(_sf_fails)
    _sf_circ.commanded(_sf_entry)["switch.vvc"] = False
    _asyncio.run(_sf_circ.command(FakeHass({"switch.vvc": FakeState("off")}), _sf_entry, _sf_entry.data, _sf_circ.DHW, False, "withdrawn"))
    _sf_pump(True)
R.check("a circulation pump that cannot be switched is named once an outage, and again after it worked or was not wanted in between (D1-s3-02)",
        [t for t in _sf_said if "Could not command pump" in t] == ["Could not command pump switch.vvc: offline"] * 3, f"{_sf_said}")
with _SfWarnings() as _sf_said:
    _sf_fee_c = _FF_Coord(FakeHass(), FakeEntry(data={"grid_fee_mode": "rules", "grid_fee_rules": "garbage"}))
    for _ in range(3):
        _asyncio.run(_sf_fee_c._update_current_state())
import pickle as _sf_pickle  # noqa: E402
import subprocess as _sf_sub  # noqa: E402
_sf_worker = _sf_sub.run(
    [sys.executable, str(_sp_Path(_br_co.__file__).with_name("process_worker.py"))], capture_output=True, timeout=60,
    input=b"".join(_sf_pickle.dumps((getattr(_sf_logging.getLogger("solve"), word), (word,))) for word in ("warning", "error")))
R.check("the one-shot solve worker leaves a warning to the process that read the settings, and says an error itself (D1-s3-02)",
        _sf_worker.stderr == b"error\n" and _sf_worker.stdout.count(b"ok") == 2, f"{_sf_worker}")
R.check("grid-fee rules that cannot be read are named once, not once a cycle (D1-s3-02)",
        len([t for t in _sf_said if "Invalid grid fee rules" in t]) == 1, f"{_sf_said}")

# D2-s3-78, D2-s3-72, D2-s3-71: one unit, one sign, one slot.
R.check("a price in ¢/kWh is a hundredth of the major unit, like one in c/kWh (D2-s3-78)",
        [_sf_inputs.price_per_kwh(15.0, u) for u in ("¢/kWh", "c/kWh", "$/kWh")] == [0.15, 0.15, 15.0])
_sf_shape = _sf_pm.PriceShapeModel()
_sf_shape.days, _sf_shape.residual_var = [30, 30], [[0.04] * 24, [0.04] * 24]
R.check("the price guess spreads as widely below zero as above (D2-s3-72)",
        _sf_shape.sigma(_SF_T0, -0.5) == _sf_shape.sigma(_SF_T0, 0.5) > 0.0, f"{_sf_shape.sigma(_SF_T0, -0.5)}")
_sf_twice = [0.0, 3600.0, 7200.0, 7200.0]
R.check("a last stamp that is there twice still covers its own width, and no more; null: once (D2-s3-71)",
        [[_sf_step.covering_index(s, at, 900.0) for at in (7200.0, 10799.0, 10800.0)] for s in (_sf_twice, _sf_twice[:3])] == [[3, 3, None], [2, 2, None]]
        and _sf_step.covering_index([0.0, 7200.0], 14399.0, 900.0) == 1
        and _sf_step.covering_index([5.0, 5.0], 904.0, 900.0) == 1 and _sf_step.covering_index([5.0, 5.0], 905.0, 900.0) is None)
_sf_late = [datetime(2026, 1, 15, h, tzinfo=_ff_tz.utc) for h in (21, 22, 22)]
R.check("and so for datetimes", _sf_step.covering_index(_sf_late, _sf_late[2] + timedelta(minutes=59), timedelta(hours=1)) == 2
        and _sf_step.covering_index(_sf_late, _sf_late[2] + timedelta(minutes=60), timedelta(hours=1)) is None)

# D1-s3-78: the controller's state topic is asked for until the broker takes it.
_sf_mqtt = _FF_Coord(FakeHass(), FakeEntry(data={"ecl110_state_topic": "ecl/state"}))
_sf_left = []
_sf_subscribe = _ek_mock.AsyncMock(side_effect=[RuntimeError("no broker"), RuntimeError("no broker"), lambda: _sf_left.append(1)])
with _ek_mock.patch.object(_br_co.mqtt, "async_subscribe", _sf_subscribe), _SfWarnings() as _sf_said:
    _sf_mqtt._ecl110_state_topic, _sf_mqtt._unsub_ecl110_state = "ecl/state", None
    for _ in range(5):
        _asyncio.run(_sf_mqtt._async_setup_ecl110_state_subscription())
R.check("a refused ECL110 state subscription is named once and asked again until it lands, then no more (D1-s3-78)",
        _sf_subscribe.await_count == 3 and _sf_mqtt._unsub_ecl110_state is not None
        and len([t for t in _sf_said if "ECL110 state topic" in t]) == 1, f"{_sf_subscribe.await_count} {_sf_said}")


async def _sf_overlap(*_a, **_k):
    _sf_mqtt._unsub_ecl110_state = "the other one"
    return lambda: _sf_left.append("late")

with _ek_mock.patch.object(_br_co.mqtt, "async_subscribe", _sf_overlap):
    _sf_mqtt._unsub_ecl110_state = None
    _asyncio.run(_sf_mqtt._async_setup_ecl110_state_subscription())
R.check("of two subscriptions asked for at once the later one is given back", _sf_left == ["late"] and _sf_mqtt._unsub_ecl110_state == "the other one")
R.check("every cycle asks", "self._async_setup_ecl110_state_subscription()" in _sp_inspect.getsource(_FF_Coord._async_read_inputs))

# D1-s3-79: each Open-Meteo source has its own outage.
_sf_sun = _sf_om._parse_block({"time": ["2026-01-15T07:00", "2026-01-15T08:00"], "v": [1.0, 2.0]}, "v")


def _sf_solar(*cycles):
    """What is logged over cycles of (forecast, satellite) answers; a string raises, None is a failed request."""
    client = _sf_om.OpenMeteoSolar(FakeHass(), 59.0, 18.0)

    async def give(answer):
        if isinstance(answer, str):
            raise KeyError(answer)
        return answer
    with _SfWarnings() as said, _ek_mock.patch.object(_sf_om, "async_get_clientsession", lambda _h: None):
        for forecast, satellite in cycles:
            client._fetch_forecast = lambda _s, a=forecast: give(a)
            client._fetch_observed = lambda _s, a=satellite: give(a)
            _asyncio.run(client.async_refresh(_SF_T0, force=True))
    return [t.split(" from ")[0] for t in said]


_sf_arms = {
    "satellite raises": _sf_solar(*[(_sf_sun, "bad")] * 3), "forecast fails": _sf_solar(*[(None, _sf_sun)] * 3),
    "comes back and goes": _sf_solar((_sf_sun, None), (_sf_sun, _sf_sun), (_sf_sun, None)),
    "no satellite over the house": _sf_solar(*[(_sf_sun, _sf_om._EMPTY)] * 3), "both": _sf_solar((None, None), (None, None)), "healthy": _sf_solar((_sf_sun, _sf_sun))}
R.check("an Open-Meteo source that fails is named once an outage while the other answers; one that answers without data is not (D1-s3-79)",
        _sf_arms == {"satellite raises": ["Could not fetch the satellite irradiance"], "forecast fails": ["Could not fetch the solar forecast"],
                     "comes back and goes": ["Could not fetch the satellite irradiance"] * 2, "no satellite over the house": [],
                     "both": ["Could not fetch solar irradiance"], "healthy": []}, f"{_sf_arms}")


# D9-s1-75: the search reads the samples a span touches, and answers as the scan of them all did.
def _sf_scan(series, start, end):
    weight = total = 0.0
    for t, v in zip(series.times, series.values):
        seconds = (min(end, t) - max(start, t - series.resolution)).total_seconds()
        if seconds > 0:
            total, weight = total + v * seconds, weight + seconds
    return None if weight <= 0 or weight < 0.5 * (end - start).total_seconds() else total / weight


def _sf_latest(series, when, age):
    best = None
    for t, v in zip(series.times, series.values):
        if t <= when and (best is None or t > best[0]):
            best = (t, v)
    return None if best is None or when - best[0] > age else best[1]


_sf_rng, _sf_differ, _sf_asked = _sf_random.Random(75), [], 0
for _ in range(60):
    _sf_at = sorted(_SF_T0 + timedelta(minutes=5 * _sf_rng.randrange(300)) for _ in range(_sf_rng.randrange(2, 60)))
    _sf_series = _sf_om.IrradianceSeries(tuple(_sf_at), tuple(_sf_rng.uniform(0, 900) for _ in _sf_at), timedelta(minutes=_sf_rng.choice((10, 15, 60))))
    for _ in range(40):
        _sf_a = _SF_T0 + timedelta(minutes=5 * _sf_rng.randrange(-20, 320))
        _sf_b = _sf_a + timedelta(minutes=_sf_rng.choice((5, 15, 60, 240)))
        _sf_asked += 1
        if _sf_series.mean_over(_sf_a, _sf_b) != _sf_scan(_sf_series, _sf_a, _sf_b) or _sf_series.latest_before(
                _sf_a, timedelta(minutes=45)) != _sf_latest(_sf_series, _sf_a, timedelta(minutes=45)):
            _sf_differ.append((_sf_a, _sf_b))
R.check("the sun over a step is bit for bit what scanning every sample gave, duplicates and gaps included (D9-s1-75)",
        not _sf_differ and _sf_asked == 2400, f"{len(_sf_differ)} of {_sf_asked}")


class _SfCounted(tuple):
    """A tuple that counts the items read from it."""

    reads = 0

    def __getitem__(self, i):
        got = super().__getitem__(i)
        _SfCounted.reads += len(got) if isinstance(i, slice) else 1
        return got

    def __iter__(self):
        _SfCounted.reads += len(self)
        return super().__iter__()


_sf_long = [_SF_T0 + timedelta(minutes=15 * i) for i in range(2880)]
_sf_om.IrradianceSeries(_SfCounted(_sf_long), tuple([1.0] * 2880), timedelta(minutes=15)).mean_over(_sf_long[1400], _sf_long[1404])
R.check("one step reads a few samples of a long series, not all 2880 (D9-s1-75)", 0 < _SfCounted.reads < 40, f"{_SfCounted.reads}")


# D10-s1-02, D1-s3-71, D1-s3-72: one Tibber client reads every reply, for setup and the cycle alike.
class _SfSession:
    """Answers each post with the next (status, body); remembers the queries."""

    def __init__(self, *replies):
        self.replies, self.asked = list(replies), []

    def post(self, _url, data=None, **_k):
        self.asked.append(data)
        status, body = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]

        class _Reply:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *_exc):
                return False

            async def json(self):
                if isinstance(body, Exception):
                    raise body
                return body
        _Reply.status = status
        return _Reply()


def _sf_word(status, body, account=None):
    """What the cycle and the token form each make of one reply."""
    cycle, _ = _asyncio.run(_sf_pf.pull_prices(_SfSession((status, body)), {"tibber_token": "tok"}))
    with _ek_mock.patch.object(_sf_flow, "async_get_clientsession", lambda _h: _SfSession((status, body))):
        return cycle, _asyncio.run(_sf_flow.validate_tibber_token(None, "tok", account))


_SF_REFUSED = {"errors": [{"message": "No valid access token in request", "extensions": {"code": "UNAUTHENTICATED"}}], "data": None}
_sf_refused = {status: _sf_word(status, _SF_REFUSED) for status in (200, 400, 401, 403)}
R.check("a refused token is refused in all its four shapes, by the cycle and by the form (D10-s1-02)",
        _sf_refused == dict.fromkeys((200, 400, 401, 403), ("reauth", "invalid_auth")), f"{_sf_refused}")
_sf_other = {"429": _sf_word(429, None), "503": _sf_word(503, _SF_REFUSED), "400 without a body": _sf_word(400, ValueError("no JSON")),
             "another error": _sf_word(200, {"errors": [{"message": "boom", "extensions": {"code": "INTERNAL_SERVER_ERROR"}}]}),
             "no error at all": _sf_word(200, {"errors": [], "data": None}), "odd errors": _sf_word(400, {"errors": ["x", {"extensions": "UNAUTHENTICATED"}, None]})}
R.check("an error without a code is the token's to the form, which asks for nothing else, and no refusal to the cycle",
        _sf_word(200, {"errors": [{"message": "bad token"}]}) == ("fail", "invalid_auth"))
R.check("null control: any other failure asks for no new token and calls none wrong",
        set(_sf_other.values()) == {("fail", "cannot_connect")}, f"{_sf_other}")

_sf_ok_row = {"total": 1.0, "startsAt": "2026-01-15T06:00:00+00:00", "level": "CHEAP"}


def _sf_homes(homes):
    return {"data": {"viewer": {"userId": "u-1", "homes": homes}}}


_sf_shapes = [x for odd in ("x", 7, [1], {"a": 1}, True, None) for x in (
    odd, {"data": odd}, {"data": {"viewer": odd}}, _sf_homes(odd), _sf_homes([odd]), _sf_homes([{"currentSubscription": odd}]),
    _sf_homes([{"currentSubscription": {"priceInfo": odd}}]), _sf_homes([{"currentSubscription": {"priceInfo": {"today": odd}}}]),
    _sf_homes([{"currentSubscription": {"priceInfo": {"today": [odd]}}}]))]
_sf_read, _sf_raised = [], []
for _sf_x in _sf_shapes:
    try:
        _sf_read.append(_sf_tib.prices_from_tibber_payload(_sf_x))
    except Exception as err:  # noqa: BLE001 - raising is the defect
        _sf_raised.append((_sf_x, repr(err)))
R.check("no shape of a Tibber reply raises: each is a named failure, or an account without a contract (D1-s3-71)",
        not _sf_raised and all(isinstance(r, _sf_pm.PriceFailure) or r == [] for r in _sf_read) and len(_sf_read) == 54, f"{_sf_raised[:3]}")
R.check("and what is wrong with it is named", [_sf_tib.prices_from_tibber_payload(x).kind for x in (None, {"errors": ["x"]}, {}, {"errors": [{"extensions": {"code": "UNAUTHENTICATED"}}]})] == [
    _sf_pm.NO_PRICES, _sf_pm.RAW, _sf_pm.NO_HOMES, _sf_pm.AUTH])
R.check("null control: a good reply still gives its rows", _sf_tib.prices_from_tibber_payload(
    _sf_homes([{"currentSubscription": {"priceInfo": {"today": [_sf_ok_row], "tomorrow": "x"}}}])) == [
        {"total": 1.0, "starts_at": "2026-01-15T06:00:00+00:00", "level": "CHEAP"}])
_sf_bodies = {repr(b): _sf_word(200, b)[1] for b in ([], "ok", "no errors", 5, None, {}, {"data": None}, {"errors": []}, {"data": {"viewer": None}}, {"data": {"viewer": {"name": "H"}}})}
R.check("only a reply that names a viewer says a token is right (D1-s3-72)",
        [k for k, v in _sf_bodies.items() if v == "ok"] == ["{'data': {'viewer': {'name': 'H'}}}"]
        and set(_sf_bodies.values()) == {"ok", "cannot_connect"}, f"{_sf_bodies}")
_sf_bad_then_good = _SfSession((200, _sf_homes([{"currentSubscription": {"priceInfo": {"today": []}}}])),
                               (200, _sf_homes([{"currentSubscription": {"priceInfo": {"today": [_sf_ok_row]}}}])))
_sf_noted = []
_sf_second = _asyncio.run(_sf_pf.pull_prices(_sf_bad_then_good, {"tibber_token": "tok"}, note_account=_sf_noted.append, owner=FakeEntry(data={}, entry_id="e1")))
R.check("quarters without a price fall back to the hours, and the reply's account is told",
        _sf_second[0] == "ok" and ["QUARTER_HOURLY" in q for q in _sf_bad_then_good.asked] == [True, False]
        and _sf_noted == [_sf_tib.account_of(_sf_homes([]), "e1")] and "u-1" not in _sf_noted[0], f"{_sf_second} {_sf_noted}")

_sf_once = _SfSession((200, _sf_homes([{"currentSubscription": {"priceInfo": {"today": [_sf_ok_row]}}}])))
R.check("quarters that read are asked for once, and the hours are not", len(_asyncio.run(_sf_tib.fetch_prices(_sf_once, "tok"))) == 1 and len(_sf_once.asked) == 1)
_sf_latch_owner = _sf_wf.WeatherFeed()
with _SfWarnings() as _sf_said:
    for _sf_total in (1e9, 1e9, 1.0, 1e9):
        _asyncio.run(_sf_tib.fetch_prices(_SfSession((200, _sf_homes([{"currentSubscription": {"priceInfo": {"today": [
            {**_sf_ok_row, "total": _sf_total}]}}}]))), "tok", owner=_sf_latch_owner))
R.check("prices past the bound are named once for each query, and again after a good fetch in between",
        len([t for t in _sf_said if t.startswith("Dropped 1 price row")]) == 4, f"{_sf_said}")
_sf_unread = _SfSession((503, AssertionError("the body of a fault is not asked for")))
_sf_read_body = []
_sf_post_reply = _sf_unread.post("x")
type(_sf_post_reply).json = lambda self: _sf_read_body.append(1)
with _ek_mock.patch.object(_sf_unread, "post", lambda *_a, **_k: _sf_post_reply):
    _sf_fault = _asyncio.run(_sf_tib._ask(_sf_unread, "tok", "q", 1))
R.check("the body of a fault that says nothing of the token is not read", _sf_fault == (503, None) and not _sf_read_body)

# The price feed: what it holds, what it takes, and the rows every source hands it.
_sf_feed = _sf_pf.PriceFeed([{"total": 0.4, "starts_at": _SF_T0.isoformat()}, {"total": 0.6, "starts_at": (_SF_T0 + timedelta(hours=1)).isoformat()}])
_sf_held = list(_sf_feed.rows)
_sf_taken = [_sf_feed.take([{"total": 9.0, "starts_at": (_SF_T0 - timedelta(hours=h)).isoformat()}], _SF_T0) for h in (5, 0)]
R.check("the price feed answers for covered instants only, and takes no series that says nothing of now",
        _sf_pf.PriceFeed(_sf_held).known_for([_SF_T0, _SF_T0 + timedelta(hours=1), _SF_T0 + timedelta(hours=2)]) == [0.4, 0.6]
        and [_sf_pf.PriceFeed(_sf_held).spot_at(_SF_T0 + timedelta(hours=h)) for h in (-1, 0, 1, 2)] == [None, 0.4, 0.6, None]
        and _sf_taken == [False, True] and _sf_feed.rows[0]["total"] == 9.0)
_sf_sources = {
    "no entity": _asyncio.run(_sf_pf.pull_prices(None, {"price_source": "entity", "tibber_token": "tok"})),
    "no token": _asyncio.run(_sf_pf.pull_prices(None, {})),
    "entity": _asyncio.run(_sf_pf.pull_prices(None, {"price_source": "entity", "price_entity": "sensor.p", "price_vat": 1.25}, FakeState(
        "1", attributes={"unit_of_measurement": "öre/kWh", "raw_today": [{"start": _SF_T0.isoformat(), "value": 80.0}, "x", {"value": 1.0}],
                         "tomorrow": "x"})))}
R.check("a price entity is read in its own unit with VAT; without an entity or a token the fetch says which is missing",
        _sf_sources == {"no entity": ("fail", "Price entity is empty"), "no token": ("fail", "No Tibber token configured"),
                        "entity": ("ok", [{"total": 1.0, "starts_at": _SF_T0.isoformat(), "level": "NORMAL"}])}
        and _sf_sources["no entity"][1].kind == _sf_pm.ENTITY_EMPTY, f"{_sf_sources}")
with _SfWarnings() as _sf_said:
    _sf_bounded = [[r["total"] for r in _sf_pm.keep_plausible_rows([{"total": t} for t in ts], 10.0, owner=_sf_feed)] for ts in (
        (10.0, -10.0), (10.5, 30.0, 20.0, 1.0), (1.0,))]
R.check("a price past the bound is dropped and the largest named; one on the bound stays",
        _sf_bounded == [[10.0, -10.0], [1.0], [1.0]] and _sf_said == ["Dropped 3 price row(s) exceeding 10 per kWh (largest magnitude 30)"], f"{_sf_bounded} {_sf_said}")
_sf_sub = {"priceInfo": {"today": [_sf_ok_row]}}
_sf_home_picks = {name: _sf_tib.prices_from_tibber_payload(_sf_homes([{"currentSubscription": h} for h in homes])) for name, homes in {
    "first": (_sf_sub, {"priceInfo": {}}), "only the second": (None, _sf_sub), "two others": (None, _sf_sub, _sf_sub), "none": (None, None)}.items()}
R.check("the first home with a contract, or the only one that has one; several others are named, never guessed (#5188)",
        len(_sf_home_picks["first"]) == len(_sf_home_picks["only the second"]) == 1 and _sf_home_picks["none"] == []
        and (_sf_home_picks["two others"].kind, _sf_home_picks["two others"].homes) == (_sf_pm.SEVERAL_HOMES, "2, 3"), f"{_sf_home_picks}")
_sf_said_why = [(f.kind, f.status, str(f)) for f in (_sf_tib.reply_failure(*a) for a in ((401, None), (502, None), (200, None), (200, {"errors": ["x"]})))]
R.check("each way a reply fails has its class and its words", _sf_said_why == [
    (_sf_pm.AUTH, "401", "Tibber refused the token (HTTP 401); reauthentication started"), (_sf_pm.HTTP_STATUS, "502", "Tibber API error: 502"),
    (_sf_pm.NO_PRICES, "", "Tibber API returned no data"), (_sf_pm.RAW, "", "Tibber API errors: ['x']")]
    and [_sf_tib.account_of(_sf_homes([]) if u is None else {"data": {"viewer": {"userId": u}}}, "e1") is None for u in (None, "", 7)] == [False, True, True], f"{_sf_said_why}")
_SF_NO_ROWS = _sf_homes([{"currentSubscription": {"priceInfo": {"today": []}}}])
_sf_twofold = [_asyncio.run(_sf_tib.fetch_prices(_SfSession(*replies), "tok")) for replies in (
    ((200, _SF_NO_ROWS), (503, None)), ((200, _SF_NO_ROWS), (200, _SF_NO_ROWS)), ((200, _SF_NO_ROWS), (401, None)), ((500, None), (200, _sf_homes([]))))]
_sf_refused_once = _SfSession((200, _SF_REFUSED))
_asyncio.run(_sf_tib.fetch_prices(_sf_refused_once, "tok"))
R.check("a refused token is not asked with twice", len(_sf_refused_once.asked) == 1)
R.check("where the hours fail too, the first reason stays with the later status; a refusal is its own",
        [(f.kind, f.status, str(f).split(";")[0]) for f in _sf_twofold] == [
            (_sf_pm.HTTP_STATUS, "503", "Tibber returned no usable price rows"), (_sf_pm.NO_PRICES, "", "Tibber returned no usable price rows"),
            (_sf_pm.AUTH, "401", "Tibber refused the token (HTTP 401)"), (_sf_pm.HTTP_STATUS, "500", "Tibber API error: 500")], f"{_sf_twofold}")

# D10-s1-74: reauthentication keeps the account, and a flow never falls back to another house.
_SF_MINE, _SF_OTHERS = ({"data": {"viewer": {"name": "H", "userId": u}}} for u in ("u-1", "u-2"))
_sf_account = _sf_tib.account_of(_SF_MINE, "e1")


def _sf_reauth(stored, reply):
    entry = FakeEntry(data={"tibber_token": "old", **({"tibber_account": stored} if stored else {})}, entry_id="e1")
    hass = FakeHass()
    hass.config_entries.entries.append(entry)
    flow = _sf_flow.HeatPumpOptimizerConfigFlow()
    flow.hass, flow.context = hass, {"source": "reauth", "entry_id": "e1"}

    async def drive():
        await flow.async_step_reauth({})
        return await flow.async_step_reauth_confirm({"tibber_token": "new"})
    with _ek_mock.patch.object(_sf_flow, "async_get_clientsession", lambda _h: _SfSession((200, reply))):
        done = _asyncio.run(drive())
    return done.get("reason") or done["errors"]["tibber_token"], entry.data["tibber_token"]


_sf_reauthed = {"same": _sf_reauth(_sf_account, _SF_MINE), "other": _sf_reauth(_sf_account, _SF_OTHERS),
                "never noted": _sf_reauth(None, _SF_OTHERS), "reply names none": _sf_reauth(_sf_account, {"data": {"viewer": {"name": "H"}}})}
R.check("reauthentication takes a new token of the same account and refuses another account's, storing nothing (D10-s1-74)",
        _sf_reauthed == {"same": ("reauth_successful", "new"), "other": ("tibber_wrong_account", "old"),
                         "never noted": ("reauth_successful", "new"), "reply names none": ("reauth_successful", "new")}, f"{_sf_reauthed}")


_sf_marks = []
for _sf_id in ("e1", "e2"):
    _asyncio.run(_sf_pf.pull_prices(
        _SfSession((200, _sf_homes([{"currentSubscription": {"priceInfo": {"today": [_sf_ok_row]}}}]))), {"tibber_token": "tok"},
        note_account=_sf_marks.append, owner=FakeEntry(data={}, entry_id=_sf_id)))
R.check("one account gives two entries two different marks", len(set(_sf_marks)) == 2, f"{_sf_marks}")
_sf_held_marks = [_sf_reauth(m, _sf_homes([]))[0] for m in _sf_marks]
R.check("an entry built again from its stored mark knows its account, and not by another entry's mark",
        _sf_held_marks == ["reauth_successful", "tibber_wrong_account"], f"{_sf_held_marks}")
from heatpump_optimizer.diagnostics import redacted as _sf_redacted  # noqa: E402

_sf_word_mark = "plainly not hex"
_sf_hidden = _sf_redacted({"entry": {"tibber_account": _sf_word_mark}, "note": f"read {_sf_word_mark} here"},
                          [{"tibber_account": _sf_word_mark}])
R.check("the download and the settings text hide the mark by its key's name, whatever it looks like",
        _sf_word_mark not in repr(_sf_hidden), f"{_sf_hidden}")


def _sf_from_context(context, ids):
    hass = FakeHass()
    hass.config_entries.entries.extend(FakeEntry(data={}, entry_id=i) for i in ids)
    flow = _sf_flow.HeatPumpOptimizerConfigFlow()
    flow.hass, flow.context = hass, context
    return getattr(flow._entry_from_context(), "entry_id", None), _asyncio.run(flow.async_step_reauth({})).get("reason"), _asyncio.run(
        flow.async_step_reconfigure()).get("reason")


_sf_picked = [_sf_from_context(c, ids) for c, ids in (({"entry_id": "b"}, "ab"), ({}, "a"), ({}, "ab"), ({"entry_id": "x"}, "a"), ({}, ""))]
R.check("a flow without an entry id means the only entry, and with several, or an unknown id, none: it ends (D10-s1-74)",
        _sf_picked == [("b", None, None), ("a", None, None)] + [(None, "entry_not_found", "entry_not_found")] * 3, f"{_sf_picked}")
_sf_note_c = _FF_Coord(FakeHass(), FakeEntry(data={"tibber_token": "tok"}, entry_id="n1"))
_sf_reloaded = []


async def _sf_reload(entry_id):
    _sf_reloaded.append(entry_id)
_sf_note_c.hass.config_entries.async_reload = _sf_reload
_sf_writes = []
for _sf_seen in (None, _sf_account, _sf_account):
    _sf_note_c._price_feed.account = _sf_seen
    _br_co._note_tibber_account(_sf_note_c)
    _sf_writes.append((len(_sf_note_c.hass.config_entries.updated), _sf_note_c.entry.data.get("tibber_account")))
_sf_note_c.entry.runtime_data = _sf_note_c
import heatpump_optimizer as _sf_pkg  # noqa: E402

_asyncio.run(_sf_pkg.async_update_options(_sf_note_c.hass, _sf_note_c.entry))
_sf_quiet = list(_sf_reloaded)
_sf_note_c.entry.options = {"target_temperature": 19.5}
_asyncio.run(_sf_pkg.async_update_options(_sf_note_c.hass, _sf_note_c.entry))
R.check("the cycle notes the account once, which reloads nothing; null: a changed setting does",
        _sf_writes == [(0, None), (1, _sf_account), (1, _sf_account)] and _sf_quiet == [] and _sf_reloaded == ["n1"], f"{_sf_writes} {_sf_quiet} {_sf_reloaded}")

# The coordinator's own part of a fetch: what the feed refuses fails the update, a refused token asks once, a fold is saved.
_sf_asks = _FF_Coord(FakeHass(), FakeEntry(data={"tibber_token": "tok", "price_prior_enabled": True, "heat_pump_max_power": 3.0}))
_sf_asks.config_entry = SimpleNamespace(async_start_reauth=_ek_mock.Mock())


def _sf_price_fetch(answer):
    with _ek_mock.patch.object(_br_co, "pull_prices", _ek_mock.AsyncMock(return_value=answer)), _ek_mock.patch.object(
            _br_co, "async_get_clientsession", lambda _h: None):
        try:
            return _asyncio.run(_sf_asks._fetch_tibber_prices())
        except Exception as err:  # noqa: BLE001 - the class is the reading
            return type(err).__name__


_sf_token = _sf_pm.PriceFailure("refused", _sf_pm.AUTH, 401)
_fh_dt.freeze(_SF_T0)
try:
    _sf_fetched = [_sf_price_fetch(a) for a in (("ok", [{"total": 1.0, "starts_at": (_SF_T0 - timedelta(days=2)).isoformat()}]), ("reauth", _sf_token),
                                               ("reauth", _sf_token), ("ok", _sf_held), ("reauth", _sf_token))]
    _sf_asked_for = _sf_asks.config_entry.async_start_reauth.call_count
    _sf_folds = []
    for _sf_new in (True, False):
        with _ek_mock.patch.object(type(_sf_asks._price_learner), "fold", lambda _s, _rows, new=_sf_new: new), _ek_mock.patch.object(
                _sf_asks, "_async_save_price_model", _ek_mock.AsyncMock()) as _sf_saved:
            _asyncio.run(_sf_asks._async_learn_price_shape())
        _sf_folds.append(_sf_saved.await_count)
    _sf_asks._measured_power = 9.0
    _sf_asks._commanded_power = lambda: 2.0
    for _ in range(2):
        _sf_asks._detect_immersion()
finally:
    _fh_dt.freeze(None)
R.check("prices that say nothing of now fail the update; a refused token asks for a new one once an outage; a new day's shape is saved; the meter latches the heater",
        _sf_fetched == ["UpdateFailed", "ConfigEntryAuthFailed", "ConfigEntryAuthFailed", 3, "ConfigEntryAuthFailed"] and _sf_asked_for == 2
        and _sf_folds == [1, 0] and _sf_asks._immersion.active, f"{_sf_fetched} {_sf_asked_for} {_sf_folds} {_sf_asks._immersion.active}")

# D14-s1-02 and the group's own fitness: a rule has one spelling, a detector one writer.
_sf_trees = {p.name: _sp_ast.parse(p.read_text(encoding="utf-8")) for p in _sp_Path(_sf_ew.__file__).parent.glob("*.py")}


def _sf_homes_of(name):
    return [f for f, tree in _sf_trees.items() for n in tree.body if isinstance(n, _sp_ast.Assign) and any(getattr(t, "id", "") == name for t in n.targets)]


_sf_owned = {n: _sf_homes_of(n) for n in ("TIBBER_API_URL", "SCENARIO_LINE_PREFIX", "CHANNEL_DHW", "CHANNEL_SPACE")}
R.check("the Tibber address, the ledger's scenario prefix and the two channels are each written in one module (D14-s1-02)",
        _sf_owned == {"TIBBER_API_URL": ["tibber.py"], "SCENARIO_LINE_PREFIX": ["ledger.py"], "CHANNEL_DHW": ["manual_plan.py"], "CHANNEL_SPACE": ["manual_plan.py"]}, f"{_sf_owned}")
_SF_HELD = {"_price_feed": "price_feed.py", "_weather": "weather_feed.py", "_immersion": "event_watch.py", "_roof_snow": "event_watch.py",
            "_power_cut": "event_watch.py", "outage": "event_watch.py"}


def _sf_outside_writes(trees):
    """(module, line, owner) of each write to a field of a feed or detector, a list method included, outside its module."""
    found = []
    for name, tree in trees.items():
        for n in _sp_ast.walk(tree):
            targets = n.targets if isinstance(n, _sp_ast.Assign) else [n.target] if isinstance(n, (_sp_ast.AugAssign, _sp_ast.AnnAssign)) else []
            if isinstance(n, _sp_ast.Call) and isinstance(n.func, _sp_ast.Attribute) and n.func.attr in ("append", "extend", "clear", "pop", "insert"):
                targets = [n.func.value]
            for t in targets:
                while isinstance(t, (_sp_ast.Attribute, _sp_ast.Subscript)):
                    t = t.value
                    owner = getattr(t, "attr", None)
                    if _SF_HELD.get(owner, name) not in (name, None) and not (owner == "outage" and name in ("price_feed.py", "weather_feed.py")):
                        found.append((name, n.lineno, owner))
                        break
    return found


_sf_planted = {"coordinator.py": _sp_ast.parse("self._weather.rows = []\ncoord._immersion.events.append(1)\nself._price_feed.outage.cycles += 1\nself._weather = WeatherFeed()\nx.rows = 1")}
R.check("no module writes a field of a feed or a detector but its own; the same rule finds each of three planted writes",
        _sf_outside_writes(_sf_trees) == [] and sorted(line for _n, line, _o in _sf_outside_writes(_sf_planted)) == [1, 2, 3],
        f"{_sf_outside_writes(_sf_trees)} {_sf_outside_writes(_sf_planted)}")

sys.exit(R.close("FEATURE CHECKS (inputs)"))
