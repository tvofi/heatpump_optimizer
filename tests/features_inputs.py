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

from harness import FakeHass, FakeState
from heatpump_optimizer import config_flow as _br_cf
from heatpump_optimizer import const as _br_const
from heatpump_optimizer import entry_config as _br_ec
from heatpump_optimizer import heat_energy
from heatpump_optimizer.coordinator import _live_sensor_fields as _br_live
from heatpump_optimizer.thermal_model import ThermalParameters as _BrTP
from homeassistant.util import dt as _br_dt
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


sys.exit(R.close("FEATURE CHECKS (inputs)"))
