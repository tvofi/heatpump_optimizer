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

from harness import FakeState
from homeassistant.util import dt as _wp_dt

from heatpump_optimizer import external_heat as _wp_eh
from heatpump_optimizer import heat_energy
from heatpump_optimizer import pump_mode
from heatpump_optimizer.external_heat import ExternalHeatConfig, ExternalHeatDetector, ExternalHeatObservation
from heatpump_optimizer.pump_signals import PumpElectricHeat, PumpSignals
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
    return [det.update(ExternalHeatObservation(now=_WP_T0 + timedelta(minutes=20 * i), **{tank: 45.0 + rate * i / 3.0},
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
    _st = _wp_inf.update(ExternalHeatObservation(now=_WP_T0 + timedelta(minutes=20 * _i), dhw_temp=_t,
                                                 outlet_temp=80.0, wood_top=75.0, hp_tank_temp=45.0))
    _wp_inf_lines.append((_st.active, _st.fading, sum(e.startswith(_wp_eh._NO_MIX) for e in _st.evidence)))
R.check(
    "row 9: an inferred fire held active and then fading carries one no-mix line per update, never a pile",
    _wp_inf_lines == [(False, False, 0), (False, False, 0), (True, False, 1), (True, False, 1),
                      (False, True, 1), (False, True, 1)],
    repr(_wp_inf_lines),
)


def _wp_cycle(*, dhw_rise=0.0, buffer_rise=0.0, heat=None, cooling=False, disinfect=None, steps=3):
    """A wood house's detector through the coordinator's own wiring: (active per step, last observation).

    No meter and nothing commanded, so the compressor reads off; each step is 20 minutes and a tank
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
            coord._update_external_heat_detection()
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
    "row 14: the hot-water booster or a disinfection program on, no meter: the hot-water rise is no evidence "
    "and the buffer rise still is",
    _wp_act["booster dhw"] == _wp_act["disinfect on dhw"] == _WP_OFF and _wp_act["booster buffer"] == _WP_ON,
    repr(_wp_act),
)
R.check(
    "row 18: the backup heater on, no meter, commanded off, buffer +3 degC/h: not evidence; the hot-water rise still is",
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


sys.exit(R.close("FEATURE CHECKS (inputs)"))
