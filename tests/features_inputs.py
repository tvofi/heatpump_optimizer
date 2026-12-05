"""The inputs seam's feature checks, beside the frozen feature suite.

    PYTHONPATH=tests/hastub python3 tests/features_inputs.py

A seam script of the R11-OWNER-FEATURES-SPLIT freeze
(dev/audit/harnesses/features_freeze.py): each span here is one whose home,
by that harness's module table, is the `inputs` seam.
"""
from __future__ import annotations

import sys
from dataclasses import replace
from datetime import datetime, timedelta

import numpy as np
from harness import Results, UTC
from plants import _ct_params, _t2_coord
from profiles import solve_inputs

from heatpump_optimizer import heat_energy
from heatpump_optimizer import optimizer as _cr_om
from heatpump_optimizer.accuracy import AccuracySample
from heatpump_optimizer.dhw_planner import DhwPlanner
from heatpump_optimizer.heat_energy import Segment
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalState

R = Results("Feature modules: the inputs seam")


R.section("R11-SEAM-combi-split: hot water counted by use on a combi store, the fraction and the forecast")
# The owner is heat_energy (combi_dhw_fraction, recount_dhw); the forecast
# reads it in DhwPlanner._baseline_dhw_economics, the solve carries it on
# OptimizationResult and the current action. The install is the issue's MFS
# 600 S (tests/plants.py's _ct_params) on the flux exchange's two-tier day.
R.check(
    "combi recount: the fraction is the tap's kWh over the tap's plus the space heat "
    "drawn from the store (draw 1, space drawn 3, a charging step 2: 0.25; a half kWh "
    "tap alone: 1.0)",
    heat_energy.combi_dhw_fraction([1.0, 0.0, 0.0], [0.0, -3.0, 2.0], 1.0) == 0.25
    and heat_energy.combi_dhw_fraction([2.0, 2.0], [-6.0, -6.0], 0.5) == 0.25
    and heat_energy.combi_dhw_fraction([0.5], [0.0], 1.0) == 1.0,
    "heat_energy.combi_dhw_fraction",
)
R.check(
    "and no series, or no outflow at all, is no fraction (never 0 or 1)",
    heat_energy.combi_dhw_fraction([1.0], None, 1.0) is None
    and heat_energy.combi_dhw_fraction(None, [-1.0], 1.0) is None
    and heat_energy.combi_dhw_fraction([0.0, 0.0], [0.0, 3.0], 1.0) is None,
    "a separate tank and a zero-round solve carry no series",
)

_CR_P = _ct_params()
_CR_CFG = dict(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=19.0, max_temp=23.0)
#: A space plan where (space + dhw) - dhw is not space in floats, priced so
#: the 3e-17 residue survives the sum: the no-fraction branch is told apart
#: from a recount by 1.0 bitwise.
_CR_SPACE, _CR_DHW, _CR_PRICE = np.array([0.1, 2.0]), np.array([0.2, 0.5]), np.array([1.0, 0.0])


def _cr_economics(fraction):
    """The forecast's split on a fixed two-step plan, priced linearly."""
    o = HeatPumpOptimizer(ThermalModel(_CR_P), OptimizationConfig(**_CR_CFG))
    planner = DhwPlanner(o.model, o.config, o._pv_surplus, o._price_known)
    return planner._baseline_dhw_economics(
        np.zeros(2), 2, 55.0, lambda kw: float(np.sum(kw * _CR_PRICE)), np.ones(2),
        _CR_SPACE, _CR_DHW, None, combi_fraction=fraction)


_cr_off, _cr_on = _cr_economics(None), _cr_economics(0.25)
R.check(
    "combi recount (forecast): with a fraction the hot-water cost is the fraction of the "
    "duty's, and the baseline and predicted costs, which savings reads, do not move",
    abs(_cr_off[3] - 0.2) < 1e-12 and abs(_cr_on[3] - 0.25 * 0.2) < 1e-12
    and _cr_on[1] == _cr_off[1] and _cr_on[2] == _cr_off[2] and list(_cr_on[0]) == list(_cr_off[0]),
    f"{_cr_off} {_cr_on}",
)
R.check(
    "combi recount null control (forecast): with no fraction the hot-water cost is bitwise "
    "the marginal-cost rule's, predicted minus the space plan priced alone",
    _cr_off[3] == _cr_off[2] - float(np.sum(_CR_SPACE * _CR_PRICE))
    and float(np.sum((_CR_SPACE + _CR_DHW - _CR_DHW) * _CR_PRICE)) != float(np.sum(_CR_SPACE * _CR_PRICE)),
    f"{_cr_off}",
)

_CR_PRICES = np.full(96, 1.5)
_CR_PRICES[:20] = 0.8
_CR_PRICES[64:80] = 4.0


def _cr_solve(rounds=None, combi=True, opt=None):
    """The flux exchange's day, solved with ``rounds`` exchange rounds (None: the shipped cap)."""
    opt = opt or HeatPumpOptimizer(ThermalModel(_ct_params(combi=combi)), OptimizationConfig(**_CR_CFG))
    saved = _cr_om._COMBI_EXCHANGE_ROUNDS
    if rounds is not None:
        _cr_om._COMBI_EXCHANGE_ROUNDS = rounds
    try:
        return opt, opt.optimize(inputs=solve_inputs(
            initial_state=ThermalState(room_temperature=21.0, slab_temperature=23.0,
                                       buffer_tank_temperature=50.0, dhw_temperature=50.0,
                                       outdoor_temperature=0.0),
            prices=_CR_PRICES, outdoor_temps=np.full(96, 0.0), wind_speeds=np.zeros(96),
            precipitation=np.zeros(96), solar_radiation=np.zeros(96),
            start_time=datetime(2026, 1, 15)))
    finally:
        _cr_om._COMBI_EXCHANGE_ROUNDS = saved


_cr_opt, _cr_x = _cr_solve()
_, _cr_0 = _cr_solve(rounds=0)
R.check(
    "combi recount (forecast, solve): the exchange's solve carries a fraction in (0, 1) and "
    "its hot-water cost is under the share of the predicted cost twice that fraction allows; "
    "the zero-round solve carries none",
    isinstance(_cr_x.combi_dhw_fraction, float) and 0.0 < _cr_x.combi_dhw_fraction < 1.0
    and _cr_0.combi_dhw_fraction is None
    and _cr_x.dhw_heating_cost < _cr_x.predicted_cost * _cr_x.combi_dhw_fraction * 2.0,
    f"{_cr_x.combi_dhw_fraction} {_cr_x.dhw_heating_cost} {_cr_x.predicted_cost}",
)
_cr_act = _cr_opt.get_current_action(_cr_x, _cr_x.timestamps[0])
_cr_act_0 = _cr_opt.get_current_action(_cr_0, _cr_0.timestamps[0])
R.check(
    "combi recount: the current action carries the solve's fraction to the settlement; "
    "with none (zero rounds, a separate tank) the key is absent",
    _cr_act.get("combi_dhw_fraction") == _cr_x.combi_dhw_fraction
    and "combi_dhw_fraction" not in _cr_act_0 and "dhw_power" in _cr_act_0,
    f"{_cr_act.get('combi_dhw_fraction')} {sorted(_cr_act_0)[:4]}",
)
_cr_bare = _cr_opt.get_current_action(
    replace(_cr_x, predictive_info={"dhw_target_temperature": 55.0}), _cr_x.timestamps[0])
R.check(
    "the current action's predictive factors: absent from the solve's insight they read "
    "1.0, 1.0 and 0.0, and the exchange day's action carries all three",
    (_cr_bare.get("solar_reduction_factor"), _cr_bare.get("wind_anticipation_factor"),
     _cr_bare.get("pre_heat_urgency")) == (1.0, 1.0, 0.0)
    and {"solar_reduction_factor", "wind_anticipation_factor", "pre_heat_urgency"} <= set(_cr_act),
    f"{[_cr_bare.get(k) for k in ('solar_reduction_factor', 'wind_anticipation_factor', 'pre_heat_urgency')]}",
)
_, _cr_after = _cr_solve(rounds=0, opt=_cr_opt)
R.check(
    "combi recount: an optimizer's next solve with no exchange round carries no fraction from "
    "its last one (the fraction is reset at each solve's first hot-water build)",
    _cr_after.combi_dhw_fraction is None,
    f"{_cr_after.combi_dhw_fraction}",
)
def _cr_traced(fail_at=None):
    """The exchange's day with every hot-water build's settled space flux captured;
    ``fail_at``: the build count at which ``_dhw_build`` raises, after ``build``
    has recorded that round's fraction."""
    seen = {"nets": [], "draws": None, "dt": None}
    build, exchange = _cr_om._dhw_build, _cr_om._combi_flux_exchange

    def traced_build(by, h, p_max, **kw):
        if kw.get("tank_exo_kw") is not None:
            seen["nets"].append(np.array(kw["tank_exo_kw"], dtype=float))
            seen["dt"] = h.dt
            if fail_at is not None and len(seen["nets"]) >= fail_at:
                raise RuntimeError("injected build failure")
        return build(by, h, p_max, **kw)

    def traced_exchange(opt, h, planner, space_power, dhw_power, draw_rates, p_max):
        seen["draws"] = np.array(draw_rates, dtype=float)
        return exchange(opt, h, planner, space_power, dhw_power, draw_rates, p_max)

    _cr_om._dhw_build, _cr_om._combi_flux_exchange = traced_build, traced_exchange
    try:
        return _cr_solve()[1], seen
    finally:
        _cr_om._dhw_build, _cr_om._combi_flux_exchange = build, exchange


_cr_tr, _cr_seen = _cr_traced()
_cr_settled = heat_energy.combi_dhw_fraction(_cr_seen["draws"], _cr_seen["nets"][-1], _cr_seen["dt"])
_cr_first = heat_energy.combi_dhw_fraction(_cr_seen["draws"], _cr_seen["nets"][0], _cr_seen["dt"])
_cr_flipped = heat_energy.combi_dhw_fraction(_cr_seen["draws"], -_cr_seen["nets"][-1], _cr_seen["dt"])
R.check(
    "combi recount (solve): the published fraction is heat_energy's rule over the space flux "
    "the last hot-water build was handed, the settled one, bitwise -- and that day's first "
    "round and its sign-flipped flux each give another fraction, so the pin tells them apart",
    len(_cr_seen["nets"]) >= 2
    and _cr_tr.combi_dhw_fraction == _cr_settled
    and _cr_first != _cr_settled and _cr_flipped != _cr_settled,
    f"builds={len(_cr_seen['nets'])} published={_cr_tr.combi_dhw_fraction} "
    f"settled={_cr_settled} first={_cr_first} flipped={_cr_flipped}",
)
_cr_fail, _cr_fail_seen = _cr_traced(fail_at=2)
R.check(
    "combi recount: a co-optimization pass that raises after a build publishes no fraction, "
    "since the plan it returns is the pre-exchange one",
    len(_cr_fail_seen["nets"]) >= 2 and _cr_fail.combi_dhw_fraction is None,
    f"builds={len(_cr_fail_seen['nets'])} fraction={_cr_fail.combi_dhw_fraction}",
)
_, _cr_sep_0 = _cr_solve(rounds=0, combi=False)
_, _cr_sep_x = _cr_solve(combi=False)
R.check(
    "combi recount null control: a separate tank carries no fraction and its published "
    "figures are bitwise one with exchange rounds and without",
    _cr_sep_0.combi_dhw_fraction is None and _cr_sep_x.combi_dhw_fraction is None
    and _cr_sep_0.dhw_heating_cost == _cr_sep_x.dhw_heating_cost
    and _cr_sep_0.predicted_savings == _cr_sep_x.predicted_savings
    and _cr_sep_0.predicted_cost == _cr_sep_x.predicted_cost,
    f"{_cr_sep_0.dhw_heating_cost} {_cr_sep_x.dhw_heating_cost}",
)


R.section("R11-SEAM-combi-split: the settlement counts hot water by use, the reasons by duty")
# The settlement's hot-water line is the duty share recounted by use
# (heat_energy.recount_dhw), on the planned, the observed-dwell and the
# unplanned-charge share alike. The T6 reason lines keep the duty share,
# which is why the plan ran the channel. The pending snapshot carries the
# action's fraction there.
_CR_T = datetime(2026, 3, 28, 12, 0, tzinfo=UTC)
_CR_PENDING = {"price": 2.5, "spot_price": 2.0, "grid_fee": 0.5, "when": _CR_T,
               "space_reason": "cheap_price", "dhw_reason": "dhw_preheat"}


def _cr_book(fraction, *, space=1.5, dhw=0.5, dwell=False, rise=False):
    """One 2 kWh interval booked on a fresh coordinator: totals, the month's lines, the duty share."""
    c = _t2_coord()
    m = heat_energy.meter_of(c)
    if dwell:
        m.cycle = (_CR_T - timedelta(hours=1), _CR_T)
        m.dwell.segments = [Segment(_CR_T - timedelta(hours=2), "space"),
                            Segment(_CR_T - timedelta(minutes=30), "dhw")]
    if rise:
        m.tank_c = (45.0, 50.0)
    pending = dict(_CR_PENDING, space_power=space, dhw_power=dhw)
    if fraction is not None:
        pending["combi_dhw_fraction"] = fraction
    c._accumulate_energy(AccuracySample(when=_CR_T, actual_power_kw=2.0), 1.0, pending)
    return dict(c._energy_totals), c._ledger.month_summary("2026-03"), m.booked_dhw_share((space, dhw))


_CR_CASES = {"planned": ({}, 0.25), "dwell": ({"dwell": True}, 0.5),
             "unplanned": ({"space": 2.0, "dhw": 0.0, "rise": True}, 1.0)}
_cr_b_on = {k: _cr_book(0.25, **kw) for k, (kw, _) in _CR_CASES.items()}
_cr_b_off = {k: _cr_book(None, **kw) for k, (kw, _) in _CR_CASES.items()}
R.check(
    "combi recount (settled): hot water books the duty share times the fraction -- planned "
    "0.25, observed dwell 0.5, unplanned charge 1.0 -- and the duty share itself is unchanged",
    all(abs(_cr_b_on[k][0]["dhw_energy_kwh"] - 2.0 * share * 0.25) < 1e-12
        and abs(_cr_b_on[k][0]["space_energy_kwh"] - 2.0 * (1.0 - share * 0.25)) < 1e-12
        and abs(_cr_b_on[k][1]["dhw"]["kwh"] - 2.0 * share * 0.25) < 1e-12
        and _cr_b_on[k][2] == share
        for k, (_, share) in _CR_CASES.items()),
    repr({k: (v[0]["dhw_energy_kwh"], v[2]) for k, v in _cr_b_on.items()}),
)
R.check(
    "and the totals and the spot line do not move, and the reason lines keep the duty share",
    all(_cr_b_on[k][0]["total_energy_kwh"] == _cr_b_off[k][0]["total_energy_kwh"]
        and _cr_b_on[k][0]["total_cost"] == _cr_b_off[k][0]["total_cost"]
        and _cr_b_on[k][1]["spot"] == _cr_b_off[k][1]["spot"]
        and {n: v for n, v in _cr_b_on[k][1].items() if n.startswith("reason:")}
        == {n: v for n, v in _cr_b_off[k][1].items() if n.startswith("reason:")}
        for k in _CR_CASES),
    repr({k: sorted(v[1]) for k, v in _cr_b_on.items()}),
)
R.check(
    "combi recount null control (settled): with no fraction every total and ledger line is "
    "bitwise the duty split's (a separate tank, a zero-round solve)",
    all(_cr_b_off[k][0]["dhw_energy_kwh"] == 2.0 * share
        and _cr_b_off[k][0]["space_energy_kwh"] == 2.0 - 2.0 * share
        and _cr_b_off[k][1]["dhw"]["kwh"] == 2.0 * share
        and _cr_b_off[k][1]["space"]["kwh"] == 2.0 - 2.0 * share
        for k, (_, share) in _CR_CASES.items()),
    repr({k: (v[0]["dhw_energy_kwh"], v[1]["space"]) for k, v in _cr_b_off.items()}),
)


def _cr_pending(action):
    """The pending snapshot a cycle takes from ``action``."""
    c = _t2_coord()
    c._current_action = action
    c._record_accuracy()
    return c._pending_prediction


_cr_p_on = _cr_pending({"power": 1.0, "dhw_power": 0.5, "combi_dhw_fraction": 0.25})
_cr_p_off = _cr_pending({"power": 1.0, "dhw_power": 0.5})
R.check(
    "combi recount: the pending snapshot carries the action's fraction, and none off a combi store",
    _cr_p_on.get("combi_dhw_fraction") == 0.25 and _cr_p_off.get("combi_dhw_fraction", 0.0) is None,
    f"{_cr_p_on.get('combi_dhw_fraction', 'absent')} {_cr_p_off.get('combi_dhw_fraction', 'absent')}",
)


# --- R11-D12-no-indoor-house: with no indoor reading, what the house is ------
# P2-G1 (D12 survey pass 2): with no indoor reading ``state.room_temperature``
# kept ThermalState's 21.0 default, and the solve's start, the room lift's
# house, the space-pump rail and away's recovery read it as the house.
# ``coordinator.house_level`` is now the one seed. It takes the indoor reading.
# Without one it takes the room list's mean under its quorum (``rooms.house_c``,
# single zone only). Without that it takes the previous plan's trajectory of
# the indoor sensor, as a tank is seeded, and with none of them the value held.
R.section("R11-D12-no-indoor-house: the house with no indoor reading")
import asyncio as _nh_aio  # noqa: E402
from harness import FakeEntry as _NhEntry, FakeHass as _NhHass, FakeState as _NhState  # noqa: E402
from homeassistant.util import dt as _nh_dt  # noqa: E402
from heatpump_optimizer import coordinator as _nh_cm  # noqa: E402
from heatpump_optimizer import rooms as _nh_rooms  # noqa: E402
from heatpump_optimizer import away as _nh_away  # noqa: E402
from heatpump_optimizer.inputs import InputReading as _NhReading  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult as _NhResult  # noqa: E402
from heatpump_optimizer.const import CONF_ROOM_TEMPERATURE_ENTITIES as _NH_KEY  # noqa: E402

#: The rig's instant and solve: floor 19.0, day target 21.0 at noon.
_NH_NOW = datetime(2026, 2, 1, 12, 0, 0, tzinfo=UTC)


def _nh_room(entity, temp, target, problem=None):
    """One room thermostat's reading, in heat mode."""
    return _nh_rooms.RoomReading(entity_id=entity, temperature_c=temp, target_c=target,
                                 hvac_mode="heat", problem=problem)


def _nh_await(c, method):
    """Run one coordinator coroutine at _NH_NOW; keep what escaped it on ``c._nh_err``."""
    _nh_dt.freeze(_NH_NOW)
    c._nh_err = None
    try:
        _nh_aio.run(getattr(c, method)())
    except Exception as err:  # noqa: BLE001
        c._nh_err = err
    finally:
        _nh_dt.freeze(None)
    return c

_NH_OK = _NhReading(key="indoor", entity_id="sensor.indoor", value=19.0)
_NH_ABSENT = _NhReading(key="indoor", entity_id=None, problem="not_configured")
_NH_STALE = _NhReading(key="indoor", entity_id="sensor.indoor", value=19.0, problem="stale")
_NH_COLD = (_nh_room("climate.a", 17.0, 22.0), _nh_room("climate.b", 17.5, 22.0))
_NH_WARM = (_nh_room("climate.a", 22.5, 22.0), _nh_room("climate.b", 23.0, 22.0))
_NH_NOQUORUM = (_nh_room("climate.a", 17.0, 22.0), _nh_room("climate.b", None, 22.0, problem="stale"),
                _nh_room("climate.c", None, 22.0, problem="unavailable"))


def _nh_plan(room, upper=(), start=_NH_NOW):
    """A previous plan carrying room (and floor) trajectories from ``start``."""
    n = len(room)
    return _NhResult(
        power_schedule=[0.0] * n, room_temp_trajectory=list(room), slab_temp_trajectory=list(room),
        timestamps=[start + timedelta(minutes=15 * i) for i in range(n)], prices=[0.0] * n,
        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
        optimal_setpoints=list(room), status="optimal",
        upper_temp_trajectory=list(upper), lower_temp_trajectory=list(upper),
    )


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


def _nh_cycle(indoor=None, rooms=None, *, stale=False, two_zone=False, plan=None, outdoor=5.0, **config):
    """One ``_update_current_state`` at _NH_NOW; ``indoor`` None leaves the slot unmapped."""
    states = {"sensor.outdoor": _NhState(f"{outdoor}", unit="°C", last_updated=_NH_NOW)}
    cfg = {"outdoor_temp_entity": "sensor.outdoor", **config}
    if indoor is not None:
        cfg["indoor_temp_entity"] = "sensor.indoor"
        states["sensor.indoor"] = _NhState(
            f"{indoor}", unit="°C", last_updated=_NH_NOW - timedelta(days=30 if stale else 0))
    if rooms is not None:
        cfg[_NH_KEY] = list(rooms)
        for entity, temp in rooms.items():
            states[entity] = _NhState("heat", last_updated=_NH_NOW, attributes={
                "current_temperature": temp, "temperature": 22.0, "hvac_action": "heating"})
    c = _nh_cm.HeatPumpOptimizerCoordinator(
        _NhHass(states), _NhEntry(data={"tibber_token": "x", "weather_entity": "weather.home", **cfg}))
    c._snapshots_loaded = True
    if two_zone:
        getattr(c, "_ctx", c)._thermal_params.two_zone_enabled = True
    c._optimization_result = plan
    _nh_await(c, "_update_current_state")
    s = getattr(c, "_ctx", c)._current_state
    c._nh = (s.room_temperature, s.upper_floor_temperature, c._reading_ok(_nh_cm.CONF_INDOOR_TEMP_ENTITY))
    return c


_NH_ROOMS_COLD = {"climate.a": 17.0, "climate.b": 17.5}
_NH_ROOMS_WARM = {"climate.a": 22.5, "climate.b": 23.0}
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
    c._prices = [{"total": 0.6 + 0.5 * (h % 12) / 12.0, "level": "NORMAL",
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

# The curve learner's comfort evidence stays the indoor thermometer's: with no
# indoor sensor the rooms' house records no day (#2508's gate); with one it does.
_nh_curve = {}
for _nh_k, _nh_ind in (("absent", None), ("indoor 21", 21.0)):
    _nh_c = _nh_cycle(_nh_ind, _NH_ROOMS_COLD, curve_learning_enabled=True)
    _nh_curve[_nh_k] = _nh_c._curve_day_worst
R.check(
    "R11-D12-no-indoor-house: the curve learner takes no comfort evidence from the rooms' "
    "house with no indoor sensor; with one mapped it records the day's margin",
    _nh_curve["absent"] is None and _nh_curve["indoor 21"] is not None,
    str(_nh_curve),
)


# The pump arbiter's cold rails (Carry 0): below COLD_RAIL_C an unknown room
# counts as cold. With neither an indoor reading nor a room quorum the house is
# house_level's stand-in -- here the plan's own 21.0, equal to its set-point, so
# a rail reading it as a room sees no deficit. ``ArbiterInputs.house_measured``
# is that unknown. Matrix: indoor present/absent x room quorum yes/no, at
# -15 degC outside with a plan at 21.0. On two zones no room quorum measures
# the house, since the rooms are no floor's. Each cell drives block_cold_lease,
# boost's space floor and the hot-water lease past its cap from one real cycle.
from heatpump_optimizer import pump_arbiter as _nh_pa  # noqa: E402
from heatpump_optimizer import boost as _nh_boost  # noqa: E402
_NH_ROOMS_NOQUORUM = {"climate.a": 17.0, "climate.b": None, "climate.c": None}


def _nh_rails(indoor, rooms, two_zone=False, outdoor=-15.0, plan_c=21.0):
    c = _nh_cycle(indoor, rooms, two_zone=two_zone, outdoor=outdoor,
                  plan=_nh_plan([plan_c] * 8, start=_NH_NOW - timedelta(minutes=15)))
    inp = c.arbiter_inputs()
    held = _nh_pa.ArbiterState()
    held.dhw_since = _NH_NOW - timedelta(hours=2)
    return (inp.house_measured, _nh_pa.block_cold_lease(inp, _NH_NOW),
            _nh_boost.block_release_reason(c, "space", _NH_NOW, inp), _nh_pa._leased(inp, held, "dhw", _NH_NOW))


_nh_rail_cells = {
    "indoor 22, quorum": _nh_rails(22.0, _NH_ROOMS_COLD),
    "indoor 22, no quorum": _nh_rails(22.0, _NH_ROOMS_NOQUORUM),
    "indoor 20, quorum": _nh_rails(20.0, _NH_ROOMS_WARM),
    "absent, quorum warm": _nh_rails(None, _NH_ROOMS_WARM),
    "absent, quorum cold": _nh_rails(None, _NH_ROOMS_COLD),
    "absent, no quorum": _nh_rails(None, _NH_ROOMS_NOQUORUM),
    "absent, no rooms": _nh_rails(None, None),
    "two-zone, absent, quorum warm": _nh_rails(None, _NH_ROOMS_WARM, two_zone=True),
    "two-zone, indoor 22": _nh_rails(22.0, _NH_ROOMS_WARM, two_zone=True),
}
R.check(
    "R11-D12-no-indoor-house: the cold rails read a stand-in house as unknown -- below -10 degC "
    "the lease hands space heat back, the space block releases cold and the hot-water lease ends; "
    "an indoor reading (either quorum) and a room quorum stay the room they measure",
    _nh_rail_cells == {
        "indoor 22, quorum": (True, False, None, "dhw"),
        "indoor 22, no quorum": (True, False, None, "dhw"),
        "indoor 20, quorum": (True, True, _nh_boost.RELEASE_COLD, None),
        "absent, quorum warm": (True, False, None, "dhw"),
        "absent, quorum cold": (True, True, _nh_boost.RELEASE_COLD, None),
        "absent, no quorum": (False, True, _nh_boost.RELEASE_COLD, None),
        "absent, no rooms": (False, True, _nh_boost.RELEASE_COLD, None),
        "two-zone, absent, quorum warm": (False, True, _nh_boost.RELEASE_COLD, None),
        "two-zone, indoor 22": (True, False, None, "dhw"),
    },
    str(_nh_rail_cells),
)


# arbiter_inputs reads the disinfection memo by attribute (the payment for the
# house_measured line): True only on a True memo, never on None.
_nh_dis = _nh_cycle(None, None)
_nh_memo = {}
for _nh_m in (None, False, True):
    _nh_dis._legionella.disinfect.memo = _nh_m
    _nh_memo[_nh_m] = _nh_dis.arbiter_inputs().disinfecting
R.check(
    "R11-D12-no-indoor-house: the arbiter's disinfecting flag is the legionella guard's memo, True only on True",
    _nh_memo == {None: False, False: False, True: True},
    str(_nh_memo),
)

# Boost's room floor (the space block releases at 15.0 + 0.3 degC) at 5 degC
# outside: a plan at 15.0 is the stand-in with no quorum, not a room at the floor.
_NH_ROOMS_FLOOR = {"climate.a": 15.0, "climate.b": 15.2}
_nh_floor = {k: _nh_rails(i, r, outdoor=5.0, plan_c=15.0)[2] for k, i, r in (
    ("indoor 15", 15.0, _NH_ROOMS_NOQUORUM), ("absent, quorum at the floor", None, _NH_ROOMS_FLOOR),
    ("absent, no quorum", None, _NH_ROOMS_NOQUORUM))}
R.check(
    "R11-D12-no-indoor-house: boost's room floor releases the space block on a measured house at "
    "the floor (indoor or room quorum), never on the plan's stand-in",
    _nh_floor == {"indoor 15": _nh_boost.RELEASE_ROOM, "absent, quorum at the floor": _nh_boost.RELEASE_ROOM,
                  "absent, no quorum": None},
    str(_nh_floor),
)

sys.exit(R.close("FEATURE CHECKS (inputs)"))
