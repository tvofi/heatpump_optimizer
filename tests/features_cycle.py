"""Feature checks of the cycle seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_cycle.py

The frozen feature script takes no new span and no new line
(dev/audit/harnesses/features_freeze.py). A span naming no production module
outside ``const``, ``coordinator`` and the package ``__init__`` has the cycle
seam as its home, and runs here, in its own process.

The first span is D1-s1-02 (R11-REINTAKE-test-barriers): the harness's entry
lifecycle (``harness.ha_setup_entry``, ``harness.ha_unload_entry``) runs the
``async_on_unload`` callbacks in Home Assistant's order.
"""
from __future__ import annotations

import asyncio as _asyncio
import sys
from datetime import timedelta
from types import SimpleNamespace

from homeassistant.config_entries import ConfigEntryState as _OU_State
from homeassistant.util import dt as _fh_dt
from homeassistant.exceptions import (
    ConfigEntryAuthFailed as _OU_AuthFailed,
    ConfigEntryNotReady as _OU_NotReady,
)

from harness import FakeEntry, FakeHass, Results
from harness import ha_setup_entry as _ha_setup_entry, ha_unload_entry as _ha_unload_entry
from plants import (  # the shared fixture plants, not local copies
    _LC_DATA,
    _R9F13_NOW,
    _R11AR_FOUR,
    _R11AR_IDS,
    _R11AR_T0,
    _r11ar_config,
    _r11ar_coord,
    _r11ar_drive,
    _r11ar_hass,
    _r11ar_n,
    _r11ar_settle,
    _r9f13_make,
)

from heatpump_optimizer.const import DOMAIN as _DOMAIN

R = Results("Feature modules: the cycle seam")

R.section("Batch C: what one interval settles, teaches and heats, each rule read by itself")

# First in this script on purpose: with one of these rules broken the sections
# below stop on a None or a shape before a check speaks. ``_br_say`` turns
# such a stop into the answer the check reads.
import numpy as _br_np
from dataclasses import replace as _br_replace

from heatpump_optimizer import accuracy as _br_accuracy
from heatpump_optimizer import coordinator as _br_co
from heatpump_optimizer import dhw_charges as _br_charges
from heatpump_optimizer import duty_legs as _br_legs
from heatpump_optimizer import fabric_learning as _br_fabric
from heatpump_optimizer import process_plant as _br_plant
from heatpump_optimizer import slab_seed as _br_seed
from heatpump_optimizer import sysid as _br_sysid
from heatpump_optimizer import thermal_model as _br_tm
from heatpump_optimizer import valve_store as _br_vs
from heatpump_optimizer import zone_groups as _br_zg
from heatpump_optimizer import zone_learning as _br_zl
from heatpump_optimizer import zone_physics as _br_zp


def _br_say(ask, *args, **kwargs):
    """What ``ask`` answers, or the name of what stopped it."""
    try:
        return ask(*args, **kwargs)
    except Exception as err:  # noqa: BLE001 - a stop is an answer here, and never the right one
        return f"stopped: {type(err).__name__}: {err}"


def _br_min(minutes):
    return _R9F13_NOW + timedelta(minutes=minutes)


# Money: which interval is settled, and what it cost.
R.check("a prediction is paired with 3 minutes to 2 hours of what followed it, both ends included",
        [_br_accuracy.pairs_interval(h) for h in (0.049, 0.05, 1.0, 2.0, 2.01)] == [False, True, True, True, False])
_fh_dt.freeze(_R9F13_NOW)
try:
    _br_open = _br_tm.ThermalState()
    _br_was = {"when": _br_min(-30), "space_power": 1.5}
    _br_spans = {name: _br_say(_br_co._settlement_span, *args) for name, args in {
        "nothing predicted": (None, _br_open, _br_min(-30)), "no time on it": ({"space_power": 1.5}, _br_open, _br_min(-30)),
        "no opening state": (_br_was, None, _br_min(-30)), "no opening time": (_br_was, _br_open, None),
        "three hours old": ({**_br_was, "when": _br_min(-180)}, _br_open, _br_min(-30)),
        "opened this instant": (_br_was, _br_open, _br_min(0)), "opened later": (_br_was, _br_open, _br_min(5)),
    }.items()}
    _br_span = _br_say(_br_co._settlement_span, _br_was, _br_open, _br_min(-30))
finally:
    _fh_dt.freeze(None)
R.check("no interval is settled without a prediction, its time, an opening state and time, or over a gap or no time at all",
        _br_spans == dict.fromkeys(_br_spans), repr(_br_spans))
R.check("the half hour a prediction governed is settled whole, at the power the plan asked for",
        getattr(_br_span, "dt_h", None) == 0.5 and getattr(_br_span, "power", None) == 1.5, repr(_br_span))


def _br_settled(kw):
    """The sample one coordinator settles half an hour after its prediction, the meter at ``kw``."""
    coord = _r9f13_make(f"br_settled_{kw}")[2]
    try:
        for minutes in (0, 30):
            _fh_dt.freeze(_br_min(minutes))
            coord._measured_power = kw
            coord._record_accuracy()
        return coord._accuracy.samples[-1]
    finally:
        _fh_dt.freeze(None)


_br_paid = [_br_say(_br_settled, kw) for kw in (None, 2.0)]
_br_costs = [getattr(sample, "actual_cost", sample) for sample in _br_paid]
R.check("an interval no meter read has no actual cost; a metered one costs its energy at the interval's price",
        _br_costs[0] is None and isinstance(_br_costs[1], float) and _br_costs[1] > 0.0, repr(_br_costs))

# The learners: which interval may teach, and how far.
_br_two = _br_tm.ThermalParameters(two_zone_enabled=True, lower_floor_heat_loss=0.07, lower_floor_thermal_mass=4.0)
_br_probe, _br_none = SimpleNamespace(lower_floor_temp_entity="sensor.l"), SimpleNamespace(lower_floor_temp_entity=None)
_br_lower = _br_zl.split_zones(_br_two, _br_probe)
R.check("the lower floor learns a ratio of its own only where the house has two floors and that floor a thermometer",
        _br_zl.split_zones(_br_two, _br_none) == () == _br_zl.split_zones(_br_replace(_br_two, two_zone_enabled=False), _br_probe)
        and [(z.base_u, z.capacity) for z in _br_lower or ()] == [(0.07, 4.0)], repr(_br_lower))
_br_dark = {name: _br_say(lambda: len(_br_zl.measurable(_br_lower or (), _br_tm.ThermalState(
    lower_floor_temperature=20.0, outdoor_temperature=out, solar_radiation=sun)))) for name, out, sun in (
        ("6 K", 14.0, 0.0), ("5.9 K", 14.1, 0.0), ("20 K", 0.0, 0.0), ("20 K in the sun", 0.0, 400.0))}
R.check("a floor teaches its loss from 6 K over the outdoor air on, in the dark only",
        _br_dark == {"6 K": 1, "5.9 K": 0, "20 K": 1, "20 K in the sun": 0}, repr(_br_dark))
R.check("a learned floor ratio stays between 0.3 and 3", [_br_zl.clipped(r) for r in (0.0, 1.2, 9.0)] == [0.3, 1.2, 3.0])
R.check("a room up to 1 K off its forecast teaches the heat loss, one further off either way does not",
        [_br_fabric.loss_residual_rejected(k, "x") for k in (0.0, 1.0, -1.0, 1.01, -1.01)] == [False, False, False, True, True])
R.check("an interval may be a quarter longer than the configured one, and the floor holds under that",
        [_br_fabric.longest_sample_hours(m, 1.5) for m in (30.0, 72.0, 120.0)] == [1.5, 1.5, 2.5])


def _br_moments(samples, swing):
    """The joint fit's moments after ``samples`` of each hour: a 0.2 kW/K house with 1 kW inside, its dT ``swing`` K to each side."""
    held = _br_fabric.JointGainsMoments()
    for k in range(24 * samples):
        dt = 20.0 + swing * (1.0 if (k // 24) % 2 else -1.0)
        held.hours[k % 24] += (1.0, dt, dt, 1.0 - 0.2 * dt, dt * dt, dt * (1.0 - 0.2 * dt))
    return held


_br_fits = {name: _br_say(_br_moments(*args).solve) for name, args in {
    "6 days": (6, 5.0), "8 days": (8, 5.0), "8 days, dT 1 K about": (8, 1.0), "8 days, dT 1.6 K about": (8, 1.6)}.items()}
R.check("the joint fit needs 192 samples and an outdoor swing, and then reads the house's loss and its gains",
        _br_fits["6 days"] is None and _br_fits["8 days, dT 1 K about"] is None
        and all(isinstance(fit, tuple) and abs(fit[0] - 0.2) < 1e-9 and _br_np.allclose(fit[1], 1.0)
                for fit in (_br_fits["8 days"], _br_fits["8 days, dT 1.6 K about"])), repr(_br_fits)[:300])
_br_pair = _br_fabric.JointGainsMoments()
_br_taken = [_br_say(_br_pair.add, 3, _br_min(m), 20.0, 1.0, 2.0) for m in (0, 0, 60, 210, 361)]
R.check("the joint fit folds an interval only after one that opened before it and no more than a cycle and a quarter back",
        _br_taken == [False, False, True, True, False], repr(_br_taken))

# The pump: how long a leg lasts, and what an experiment asks.
R.check("a leg is short of its minimum by more than the rounding error alone",
        [_br_legs.short_of(m, 10.0) for m in (9.9, 10.0 - _br_legs.LEG_TOLERANCE_MINUTES, 10.0)] == [True, False, False])
R.check("a step response refreshes every 10, 15 or 30 minutes, at most the configured interval; nothing else changes it",
        [_br_sysid.experiment_interval(m, p) for m, p in (
            (20.0, _br_sysid.PHASE_STEP), (15.0, _br_sysid.PHASE_SETTLING), (60.0, _br_sysid.PHASE_RELAX),
            (5.0, _br_sysid.PHASE_STEP), (20.0, "idle"))] == [15.0, 15.0, 30.0, 5.0, 20.0])


def _br_sweep(elapsed, first):
    run = SimpleNamespace(kind=_br_sysid.KIND_SWEEP, _sweep=[(30.0, 1.0), (40.0, 2.0)], _first_command=first,
                          _step_power=0.0, _levels_held=set(), config=_br_sysid.SysIdConfig(), _finish=lambda now: None)
    real, _br_sysid._hour_price_refusal = _br_sysid._hour_price_refusal, lambda *_args: None
    try:
        going = _br_sysid._sweep_level(run, _R9F13_NOW, elapsed, 0.1, [0.1] * 8)
    finally:
        _br_sysid._hour_price_refusal = real
    return going, run._step_power, run._first_command


_br_swept = [_br_say(_br_sweep, *args) for args in ((3.0, None), (3.0, 2.5), (9.0, 2.5))]
R.check("a sweep's first level counts from its first command, the next follows a cycle later, and the last one stands",
        _br_swept == [(True, 1.0, 3.0), (True, 2.0, 2.5), (True, 2.0, 2.5)], repr(_br_swept))

# The heat: a house of zone groups, one figure a time.
_br_slab = _br_zg.ZoneGroupSpec("s", "s", thermal_mass_kwh_per_k=3.0, emitter_kind="slab", slab_mass_kwh_per_k=4.0,
                                slab_transfer_kw_per_k=0.4, area_share=3.0)
_br_rads = _br_zg.ZoneGroupSpec("r", "r", thermal_mass_kwh_per_k=2.0)
_br_house = _br_tm.ThermalParameters(zone_groups=(_br_slab, _br_rads), mixing_valve_mode="manual", buffer_tank_volume=750.0)
_br_worn = _br_say(_br_replace, _br_house, zone_loss_ratios=(1.4,), zone_groups=(
    _br_replace(_br_slab, thermal_mass_kwh_per_k=0.0, slab_mass_kwh_per_k=0.0), _br_replace(_br_rads, slab_mass_kwh_per_k=9.0)))
R.check("a house whose groups changed starts their learned ratios again, and no group's air or slab weighs nothing",
        getattr(_br_worn, "zone_loss_ratios", None) == (1.0, 1.0)
        and [(g.thermal_mass_kwh_per_k, g.slab_mass_kwh_per_k) for g in _br_worn.zone_groups] == [(0.1, 0.1), (2.0, 0.0)],
        repr(_br_worn)[:300])
_br_model = _br_tm.ThermalModel(_br_house)
_br_start = _br_tm.ThermalState(room_temperature=20.0, buffer_tank_temperature=45.0, outdoor_temperature=-5.0)
_br_weather = _br_tm.WeatherSeries(outdoor_temps=_br_np.full(8, -5.0))
_br_asks = _br_np.array([[2.0] * 8, [0.0] * 8])
_br_batch = _br_say(_br_model.simulate_trajectory_batch, _br_start, _br_asks, _br_weather)
_br_one = _br_say(_br_model.simulate_trajectory, _br_start, _br_asks[0], _br_weather)
R.check("a batch over a house of two groups gives each group its own air and slab, and heat warms the buffer they share",
        isinstance(_br_batch, dict) and {_br_np.shape(_br_batch.get(k)) for k in ("zone_air", "zone_slab")} == {(2, 2, 9)}
        and bool(_br_batch["buffer"][0, -1] > _br_batch["buffer"][1, -1]), repr(_br_batch)[:200])
R.check("one schedule of that house is the batch's row, to the last bit",
        isinstance(_br_one, tuple) and isinstance(_br_batch, dict)
        and all(_br_np.array_equal(_br_one[i], _br_batch[k][0]) for i, k in enumerate(("room", "slab", "upper", "lower", "buffer"))),
        repr(_br_one)[:200])
_br_rest = _br_say(_br_vs.valve_top_equilibrium, _br_model, _br_start, -5.0, 0.0, 0.0, 0.0)
R.check("the settled house behind its valve holds a temperature for each group",
        len(getattr(_br_rest, "zone_temperatures", None) or ()) == 2, repr(_br_rest)[:200])
_br_floors = _br_replace(_br_two, mixing_valve_mode="manual", buffer_tank_volume=750.0)
_br_flows = [_br_say(_br_vs.valve_two_zone_delivery, _br_floors, _br_start, 3.0, 0.0, 0.1, 35.0, 0.25, False, **more)
             for more in ({}, {"c_buf": _br_vs.buffer_capacity(_br_floors)})]
R.check("two floors behind a valve draw from the buffer's own capacity where none is handed in",
        _br_flows[0] == _br_flows[1] and isinstance(_br_flows[0], tuple) and _br_flows[0][0] > 0.0, repr(_br_flows))

_br_arrays = _br_zg.zone_arrays(_br_house.zone_groups)
_br_kw = [_br_say(_br_zp._free_heat, _br_model, _br_arrays, [0.0], None, _br_np.array([row])) for row in ([0.4, 0.2], [0.4, 0.2, 0.2])]
R.check("a stove's heat handed in per group stays in its group; handed in for other rooms it spreads by floor area",
        [_br_np.round(kw[1], 12).tolist() if isinstance(kw, tuple) else kw for kw in _br_kw] == [[[0.4, 0.2]], [[0.6, 0.2]]],
        repr(_br_kw))
_br_idle = _br_zg.zone_arrays((_br_slab, _br_replace(_br_rads, emitter_share=0.0)))
with _br_np.errstate(all="raise"):
    _br_direct = _br_say(_br_zp._unvalved_flows, _br_house, _br_idle, (0.5, 45.0, 0.0), _br_np.array([[24.0, 20.0]]),
                         _br_np.array([45.0]), None, _br_np.array([2.0]), _br_zp._Step(0.0, 0.0, 35.0, None), 0.25)
R.check("a group whose emitter takes no share gets no heat and stops no other group's",
        isinstance(_br_direct, tuple) and _br_direct[0].tolist() == [[2.0, 0.0]], repr(_br_direct))
_br_dry = _br_zg.zone_arrays((_br_rads, _br_replace(_br_rads, group_id="q")))
with _br_np.errstate(all="raise"):
    _br_temps = [_br_say(_br_zg.house_temperatures, arrays, _br_np.array([21.0, 19.0]), _br_np.array([25.0, 0.0]))
                 for arrays in (_br_arrays, _br_dry)]
R.check("the house's air is its groups' by floor area and its slab its slabs'; a house without a slab has none",
        [tuple(None if v is None else round(float(v), 9) for v in t) if isinstance(t, tuple) else t for t in _br_temps]
        == [(20.5, 21.0, 19.0, 25.0), (20.0, 21.0, 19.0, None)], repr(_br_temps))
_br_own = (_br_house.slab_thermal_mass, _br_house.slab_heat_transfer_floored)
_br_circuits = {name: _br_say(_br_seed._slab_circuit, _br_replace(_br_start, zone_temperatures=temps), _br_replace(_br_house, zone_groups=groups))
                for name, temps, groups in (("read", (22.0, 18.0), (_br_slab, _br_rads)), ("not yet stepped", None, (_br_slab, _br_rads)),
                                            ("no slab", (22.0, 18.0), (_br_rads, _br_replace(_br_rads, group_id="q"))))}
R.check("the slab a stopped house starts from is its slab groups' where they have been stepped, else the house's own",
        _br_circuits == {"read": (4.0, 0.4, 22.0), "not yet stepped": (*_br_own, 20.0), "no slab": (*_br_own, 20.0)}, repr(_br_circuits))

# The drawing: whose pipes a room's thermometer stands on.
_br_places = [[_br_plant.zone_place(z) for z in zones] for zones in ((), ("upper",), ("upper", "kitchen"))]
_br_hosts = [_br_say(_br_plant._room_host, _br_plant._Builder("x", [("buffer", z) for z in places]), zone)
             for places in _br_places for zone in ("lower", "attic")]
_br_upper, _br_second = _br_places[2]
R.check("a floor that is not drawn stands on the first zone drawn, a lower one on the second where there is one",
        _br_hosts == ["upper_zone", "upper_zone", _br_upper, _br_upper, _br_second, _br_upper], repr(_br_hosts))

# The hot water: the price of a charge, by the tank's temperature.
_br_asked = []
_br_planner = type("_BrPlanner", (), {
    "_dhw_cop_profile": lambda self, outdoor, tank, humidity: _br_asked.append(tank) or tank / 20.0})()
_br_day = SimpleNamespace(n_steps=3, outdoor_temps=_br_np.zeros(3), humidity=None)
_br_cops = [_br_say(lambda t: _br_charges._cop_column(_br_planner, _br_day, t).tolist(), t) for t in (40.0, 40.0, 60.0)]
R.check("the COP over the day at a tank temperature is asked once for each temperature and answers the same again",
        _br_cops == [[2.0] * 3, [2.0] * 3, [3.0] * 3] and len(_br_asked) == 2, f"{_br_cops} {len(_br_asked)}")

R.section("Batch C: a limit is read at the limit itself and on both sides of it")

import math as _br_math

from heatpump_optimizer import boost as _br_boost
from heatpump_optimizer import const as _br_const
from heatpump_optimizer import duty_switch as _br_duty
from heatpump_optimizer import early_cutoff as _br_cut
from heatpump_optimizer import external_heat as _br_ext
from heatpump_optimizer import flow_lift as _br_lift
from heatpump_optimizer import ledger as _br_ledger
from heatpump_optimizer import narrative as _br_story
from heatpump_optimizer import open_meteo as _br_meteo
from heatpump_optimizer import plan_slots as _br_slots
from heatpump_optimizer import pv as _br_pv
from heatpump_optimizer import slot_drivers as _br_drivers
from heatpump_optimizer import topology as _br_topo


def _br_table(name, ask, *rows):
    """One check over ``(arguments, wanted)`` rows; the rows that read otherwise are its detail."""
    wrong = [(args, got, want) for args, want in rows
             for got in (_br_say(ask, *args),) if repr(got) != repr(want)]
    R.check(name, not wrong, repr(wrong)[:300])


def _br_round(value):
    return round(float(value), 9)


# Money.
def _br_metered(kwh, covered):
    ledger = _br_ledger.MonthlyLedger()
    ledger.add(_R9F13_NOW, _br_ledger.ENERGY_LINES[0], kwh=kwh, sek=3.0)
    ledger.add(_R9F13_NOW, _br_ledger.SURPLUS_LINE, kwh=covered, sek=1.0)
    return ledger.metered_energy(_R9F13_NOW.strftime("%Y-%m"))


_br_table("a month whose bought energy is under a millionth of a kWh bought none; from there on it has its energy and its price",
          _br_metered, ((1.0, 0.0), {"kwh": 1.0, "sek": 2.0}), ((1.0, 1.0), {"kwh": 0.0, "sek": 0.0}),
          ((1e-6, 0.0), {"kwh": 1e-6, "sek": 2.0}), ((0.9e-6, 0.0), {"kwh": 0.0, "sek": 0.0}))


def _br_reasons(space, dhw, reason, covered):
    return [(code, _br_round(kwh)) for code, kwh in _br_ledger.explain_metered(
        space, dhw, space_reason=reason, dhw_reason=_br_ledger.REASON_SCHEDULED, covered=covered)]


_br_table("a solar reason explains the covered share alone, only where a cover was read, and an undrawn channel nothing",
          _br_reasons,
          ((2.0, 0.0, _br_ledger.REASON_SOLAR_SURPLUS, 0.25), [(_br_ledger.REASON_SCHEDULED, 1.5), (_br_ledger.REASON_SOLAR_SURPLUS, 0.5)]),
          ((2.0, 0.0, _br_ledger.REASON_SOLAR_SURPLUS, None), [(_br_ledger.REASON_SOLAR_SURPLUS, 2.0)]),
          ((2.0, 0.0, _br_ledger.REASON_SOLAR_SURPLUS, 0.0), [(_br_ledger.REASON_SCHEDULED, 2.0)]),
          ((2.0, 1.0, "cheap_price", 0.25), [("cheap_price", 2.0), (_br_ledger.REASON_SCHEDULED, 1.0)]))
_br_table("the plan's story splits an hour of solar surplus by its cover, and leaves every other hour and every hour without a cover whole",
          lambda reason, covered: {code: (_br_round(row["kwh"]), _br_round(row["sek"]))
                                   for code, row in _br_story.group_by_reason([2.0], [1.0], [reason], 1.0, covered, 0.4).items()},
          ((_br_story.REASON_SOLAR_SURPLUS, [0.25]), {_br_story.REASON_SOLAR_SURPLUS: (0.5, 0.2), _br_story.REASON_SCHEDULED: (1.5, 1.8)}),
          ((_br_story.REASON_SOLAR_SURPLUS, None), {_br_story.REASON_SOLAR_SURPLUS: (2.0, 2.0)}),
          (("cheap_price", [0.25]), {"cheap_price": (2.0, 2.0)}))
_br_sun = (_R9F13_NOW, _br_np.array([1.0, 2.0, 3.0]))
_br_table("the surplus at an instant is its own quarter's, and none before the series, after it, without one or without panels",
          lambda held, minutes, on: _br_pv.surplus_at(held, _br_min(minutes), SimpleNamespace(enabled=on)),
          ((_br_sun, 0, True), 1.0), ((_br_sun, 15, True), 2.0), ((_br_sun, 44, True), 3.0), ((_br_sun, 45, True), None),
          ((_br_sun, -1, True), None), ((None, 0, True), None), (((None, _br_sun[1]), 0, True), None), ((_br_sun, 0, False), None))
_br_table("the hot water's cost is restated only with a surplus, a hot-water plan and no combi store",
          lambda fraction, surplus, dhw: _br_slots.restate_dhw_cost(SimpleNamespace(
              combi_dhw_fraction=fraction, pv_surplus=surplus, dhw_power_schedule=dhw, dhw_heating_cost="kept"), 0.25).dhw_heating_cost,
          ((None, [], [1.0]), "kept"), (([0.5], [1.0], [1.0]), "kept"), ((None, [1.0], []), "kept"))


# The clock and the learners.
def _br_closed(minutes):
    """The interval a coordinator closes ``minutes`` after its last sample, hours; None: refused."""
    coord = _r9f13_make(f"br_closed_{minutes}")[2]
    coord._last_house_sample, coord._last_house_sample_time = _br_tm.ThermalState(), _br_min(-minutes)
    _fh_dt.freeze(_R9F13_NOW)
    try:
        got = coord._close_fabric_interval()
        return None if got is None else _br_round(got.dt_h)
    finally:
        _fh_dt.freeze(None)


_br_table("an interval teaches the house from nine minutes to an hour and a half long, both ends included",
          _br_closed, ((8.9,), None), ((9,), 0.15), ((30,), 0.5), ((90,), 1.5), ((90.1,), None))
_br_table("a heartbeat gap is an outage past the limit, not at it, and one ahead of the clock always",
          lambda minutes, ahead: _br_co._outage_reading(_br_min(-minutes).isoformat(), _R9F13_NOW, ahead, 60.0),
          ((60.0, False), None), ((61.0, False), "Update gap of 61 minutes"), ((0.0, False), None),
          ((-1.0, False), "A heartbeat ahead of the clock"), ((5.0, True), "A heartbeat ahead of the clock"))


def _br_origin(hours, e=4.0):
    plant = _br_tm.ThermalParameters(wood_tank_configured=True, buffer_tank_volume=750.0, wood_tank_volume=500.0)
    obs = SimpleNamespace(now=_br_min(60.0 * hours), plant=plant, pump_heat_kw=3.0, buffer_temp=45.0, wood_top=60.0, wood_bottom=50.0)
    seen, real = [], _br_ext.pump_origin_after
    real_kw, real_on = _br_ext.wood_coupling_kw, _br_ext.wood_coupled
    _br_ext.pump_origin_after = lambda _origin, before, _e, _kw, dt_h: seen.append((before, _br_round(dt_h))) or 1.0
    _br_ext.wood_coupling_kw, _br_ext.wood_coupled = lambda *_a: 0.5, lambda _p: True
    try:
        _br_ext._split_wood_energy(e, (1.0, 0.75), (_R9F13_NOW, 5.0), obs, 1.0)
        return seen[0]
    finally:
        _br_ext.pump_origin_after, _br_ext.wood_coupling_kw, _br_ext.wood_coupled = real, real_kw, real_on


_br_table("the wood tank's heat is followed over up to an hour, that hour included; no time, a clock set back or a longer gap starts again",
          _br_origin, ((1.0,), (5.0, 1.0)), ((0.5,), (5.0, 0.5)), ((0.0,), (None, 0.0)), ((-0.5,), (None, 0.0)), ((1.01,), (None, 0.0)))


def _br_unread(coupled, e):
    real = _br_ext.wood_coupled
    _br_ext.wood_coupled = lambda _p: coupled
    try:
        return _br_ext._split_wood_energy(e, (1.0, 0.75), (_R9F13_NOW, 5.0), SimpleNamespace(
            now=_R9F13_NOW, plant=_br_tm.ThermalParameters(), pump_heat_kw=0.0, buffer_temp=45.0, wood_top=None, wood_bottom=None), 1.0)
    finally:
        _br_ext.wood_coupled = real


_br_table("a coupled wood tank without a reading keeps what it held; one that is not coupled holds nothing of the pump's",
          _br_unread, ((True, None), (1.0, 0.75, (_R9F13_NOW, 5.0))), ((False, None), (0.0, 1.0, None)))


def _br_faded(minutes):
    held = SimpleNamespace(config=SimpleNamespace(decay_minutes=40.0), state=SimpleNamespace(
        wood_energy_kwh=None, last_active=_br_min(-minutes), confidence=1.0, fading=True))
    _br_ext.ExternalHeatDetector._decay(held, _R9F13_NOW)
    return _br_round(held.state.confidence), held.state.fading


_br_table("a fire's trace fades over its window; with the clock set back the fade starts again and is never over 1",
          _br_faded, ((0,), (1.0, True)), ((10,), (0.75, True)), ((40,), (0.0, False)), ((-10,), (1.0, True)))


def _br_leads(supply, store):
    held = _br_lift.ChargeOffset(max_k=99.0)
    held.observe(supply, store)
    return held.samples


_br_table("the supply teaches the charge's lead from 0 K to the highest supply, both included, and never from under the store",
          _br_leads, ((40.0, 40.0), [0.0]), ((45.0, 40.0), [5.0]), ((39.9, 40.0), []),
          ((_br_lift.FLOW_SUPPLY_MAX_C, 0.0), [_br_lift.FLOW_SUPPLY_MAX_C]), ((_br_lift.FLOW_SUPPLY_MAX_C + 0.1, 0.0), []))


def _br_rate(hours):
    held = _br_lift.CouplingShare()
    held.advance_wood(0.0, 50.0, 1.0)
    return held.advance_wood(3600.0 * hours, 51.0, 1.0)


_br_table("the wood tank's rate is read over up to the longest gap, that gap included, and never over none",
          _br_rate, ((1.0,), (1.0, 1.0)), ((0.5,), (0.5, 2.0)), ((0.0,), None), ((-1.0,), None), ((1.01,), None))
_br_cfg = _br_sysid.SysIdConfig()
_br_last = _br_cfg.min_days_between_runs
_br_table("a fit waits out its days from the last run, a run stamped now included, and not one stamped ahead",
          lambda days, samples: getattr(_br_sysid._fit_waits(
              _br_cfg, _R9F13_NOW, None if days is None else _R9F13_NOW - timedelta(days=days), samples), "key", None),
          ((0.0, 0), "fit_recent"), ((_br_last - 0.1, 0), "fit_recent"), ((_br_last, 0), None), ((-0.1, 0), None), ((None, 0), None),
          ((0.0, _br_cfg.converged_samples), "converged"))


def _br_force(minutes, phase="idle"):
    held = SimpleNamespace(_commanded_at=None if minutes is None else _br_min(-minutes), phase=phase)
    return _br_sysid.SystemIdentification.interval_in_force(held, 60.0, _R9F13_NOW)


_br_table("an experiment's faster refresh stands for one of its own intervals after a command, from the command on, and not at its end",
          _br_force, ((0.0,), 30.0), ((29.9,), 30.0), ((30.0,), 60.0), ((-0.1,), 60.0), ((None,), 60.0), ((None, _br_sysid.PHASE_STEP), 30.0))


def _br_few(cycles, kind):
    real = _br_sysid.cheap_night_cycles
    _br_sysid.cheap_night_cycles = lambda *_args: cycles
    try:
        return _br_sysid._sweep_start_refusal(_br_cfg, _R9F13_NOW, [], kind)
    finally:
        _br_sysid.cheap_night_cycles = real


_br_table("a probe or a sweep is refused with a cycle too few of cheap night left, and not with just enough", _br_few,
          *(row for kind, least in ((_br_sysid.KIND_PROBE, _br_sysid.PROBE_MIN_CYCLES), (_br_sysid.KIND_SWEEP, _br_sysid.SWEEP_MIN_LEVELS))
            for row in (((least, kind), None), ((least - 1, kind), _br_sysid.TOO_FEW_HOURS_REASONS[kind]))))


# The pump's legs.
def _br_keep(current, wanted, minutes, previous=None, late=0.0):
    rec = SimpleNamespace(observed_keep="untouched")
    rule = SimpleNamespace(dhw_min=20.0, heat_min=10.0)
    real = _br_duty._current_leg
    _br_duty._current_leg = lambda *_args: (current, _br_min(-minutes), previous, False)
    try:
        return _br_duty._kept_leg(rec, wanted, _R9F13_NOW, rule, (((wanted, 60.0),),), _R9F13_NOW, None, late)
    finally:
        _br_duty._current_leg = real


_br_table("a hot-water leg runs its minimum before the pump changes over and yields at that minute; a clock set back keeps nothing",
          _br_keep, (("dhw", "space", 0.0), "dhw"), (("dhw", "space", 19.9), "dhw"), (("dhw", "space", 20.0), "space"),
          (("dhw", "space", -1.0), "space"), (("space", "dhw", 0.0), "dhw"), (("space", "dhw", 5.0, _br_duty.pump_mode.MODE_DHW), "space"),
          (("space", "dhw", 10.0, _br_duty.pump_mode.MODE_DHW), "dhw"))
_br_legs_of = ((("space", 10.0), ("dhw", 20.0)), (("idle", 5.0), ("space", 25.0)))
_br_table("the minutes the plan keeps a duty are counted to the next leg that ends it, idle time with it, over the steps",
          lambda minutes, duty, late: _br_round(_br_duty._kept_minutes(_br_legs_of, _R9F13_NOW, _br_min(minutes), duty, late)),
          ((0, "space", 0.0), 10.0), ((4, "space", 0.0), 6.0), ((10, "space", 0.0), 0.0), ((12, "space", 0.0), 0.0),
          ((10, "dhw", 0.0), 25.0), ((15, "dhw", 0.0), 20.0), ((15, "dhw", 3.0), 23.0), ((15, "dhw", 9.0), 25.0),
          ((30, "dhw", 0.0), 5.0), ((9, "dhw", 5.0), 0.0), ((10, "space", 3.0), 0.0), ((-5, "space", 3.0), 15.0), ((35, "space", 0.0), _br_math.inf))


def _br_may(minutes):
    held = SimpleNamespace(cut_at=_R9F13_NOW - timedelta(minutes=minutes), wiring=SimpleNamespace(inputs=lambda: None, boosts=None))
    real, _br_cut._exempt = _br_cut._exempt, lambda *_args: None
    try:
        return _br_cut.allow_on(held, True, _R9F13_NOW), held.cut_at <= _R9F13_NOW
    finally:
        _br_cut._exempt = real


_br_off = _br_cut.MIN_OFF.total_seconds() / 60.0
_br_table("a cut pump may start again when its off time is up, at that minute; a cut stamped ahead of the clock counts from now",
          _br_may, ((_br_off - 0.1,), (False, True)), ((_br_off,), (True, True)), ((-5.0,), (False, True)))

# Hot water and heat.

def _br_refill(prices, demand, dt=1.0):
    headroom, premium = _br_charges.refill_premium(_br_np.array(prices), _br_np.array(demand), 5.0, dt)
    return None if premium is None else ([_br_round(k) for k in headroom], [_br_round(p) for p in premium])


_br_table("a step pays the extra price of refilling at the cheapest hour within six that has room for it",
          _br_refill, (([1.0, 1.0], [0.0, 0.0]), None), (([1.0, 3.0], [5.0, 0.0]), ([0.0, 5.0], [2.0, 0.0])),
          (([1.0, 3.0], [6.0, 1.0]), ([0.0, 4.0], [2.0, 0.0])), (([1.0, 3.0], [5.0 - 1e-6, 0.0]), ([1e-6, 5.0], [2.0, 0.0])),
          (([1.0, 3.0], [5.0, 5.0]), ([0.0, 0.0], [2.0, 0.0])),
          (([1.0] + [3.0] * 6 + [2.0], [5.0] + [0.0] * 7), ([0.0] + [5.0] * 7, [2.0] + [0.0] * 7)),
          (([1.0] + [3.0] * 5 + [2.0], [5.0] + [0.0] * 6), ([0.0] + [5.0] * 6, [1.0] + [0.0] * 6)),
          (([0.0, 1e-9], [5.0, 0.0]), None))
_br_table("a hot-water run takes four fifths of the pump, at least its minimum where that is under its top, and never none",
          lambda top, low: _br_round(_br_charges.run_levels(top, low, False, None, None)[0]),
          ((5.0, 1.0), 4.0), ((2.0, 1.9), 1.9), ((2.0, 2.0), 2.0), ((2.0, 2.1), 1.6), ((0.05, 0.0), 0.1))
_br_table("the space draw beside a charge counts where a derate reads it, never below zero, and as none past its end",
          lambda derate, demand: None if (got := _br_charges.beside_series(derate, demand, 3)) is None else got.tolist(),
          ((0.0, _br_np.ones(3)), None), ((0.5, None), None), ((0.5, _br_np.array([1.0, -1.0])), [1.0, 0.0, 0.0]),
          ((0.5, _br_np.arange(5.0)), [0.0, 1.0, 2.0]))
_br_table("a step is solar from a surplus over nothing that covers half the draw, that half included",
          lambda surplus, draw: _br_drivers.solar_steps(None if surplus is None else _br_np.array(surplus), _br_np.array(draw), 2).tolist(),
          ((None, [1.0, 1.0]), [False, False]), (([1.0, 0.9], [2.0, 2.0]), [True, False]), (([1e-6, 2e-6], [0.0, 0.0]), [False, True]))
_br_table("the learned spread between the coupled tanks holds from its least offset on, the prior under it",
          _br_vs.coupling_spread_k, ((_br_vs.CHARGE_OFFSET_MIN_K,), _br_vs.CHARGE_OFFSET_MIN_K),
          ((_br_vs.CHARGE_OFFSET_MIN_K - 0.01,), _br_vs.COUPLING_SPREAD_PRIOR_K), ((9.0,), 9.0))


def _br_tank(heat_kw, tank_c, two_tank=False, wood_c=None):
    """What two floors at 20 °C draw in a quarter from a buffer of 0.5 kWh/K at ``tank_c`` that gets ``heat_kw``."""
    state = _br_replace(_br_start, buffer_tank_temperature=tank_c, wood_tank_temperature=wood_c)
    state = _br_replace(state, slab_temperature=20.0, upper_floor_temperature=20.0)
    got = _br_vs.valve_two_zone_delivery(_br_floors, state, heat_kw, 0.0, 0.0, 60.0, 0.25, two_tank, c_buf=0.5)
    return _br_round(got[0] + got[1])


_br_ua = sum(_br_vs.two_zone_uas(_br_floors))
_br_table("two floors draw what their circuits ask, at most what the tank holds over them, and nothing from one that holds none",
          _br_tank, ((0.0, 20.0), 0.0), ((-1.0, 20.5), 0.0), ((-1.0, 21.0), _br_round(min(1.0, _br_ua))),
          ((9.0, 30.0), _br_round(10.0 * _br_ua)), ((-1.0, 20.5, True, 20.0), 0.0))

# Settings and forecasts.
_br_table("a number that is typed as one is read, a truth value and a text are not",
          _br_const.typed_number, ((3,), 3), ((2.5,), 2.5), ((True,), None), (("3",), None), ((None,), None))
_br_limit = _br_meteo.OPEN_METEO_MIN_REFRESH_MINUTES
_br_table("a forecast is fetched again after its least pause, at that minute, or after a clock set back, and not the instant it was asked",
          lambda minutes, force: _br_meteo.OpenMeteoSolar._should_refresh(SimpleNamespace(_last_attempt=_br_min(-minutes)), _R9F13_NOW, force),
          ((0, False), False), ((_br_limit - 1, False), False), ((_br_limit, False), True), ((-1, False), True), ((0, True), True))
_br_table("a sample of the sun is taken from 0 to the highest plausible, both included",
          lambda values: list(_br_meteo._parse_block({"time": [f"2026-06-01T{h:02d}:00+00:00" for h in range(len(values))], "x": values}, "x", 900.0).values),
          (([0.0, 5.0, 900.0],), [0.0, 5.0, 900.0]), (([1.0, 2.0, 900.1, -0.1],), [1.0, 2.0]))
_br_table("a boost's settling grows with its length, from the floor it is given to the cap",
          lambda hours, floor: round(_br_boost.settle_tail(None if hours is None else timedelta(hours=hours), timedelta(hours=floor)).total_seconds()),
          ((0.0, 1.0), 3600), ((None, 1.0), round(_br_boost._SETTLE_CAP.total_seconds())),
          ((_br_boost._BOOST_WINDOW.total_seconds() / 3600.0, 0.0), round(_br_boost.SPACE_SETTLE_TAIL.total_seconds())),
          ((_br_boost._BOOST_WINDOW.total_seconds() / 3600.0, 99.0), 99 * 3600))
_br_table("a drawing's zones are the house's groups, those past the valve apart; without groups its one or two floors",
          lambda two, groups: _br_topo._zone_places(two, groups),
          ((False, ()), (["upper_zone"], ["upper_zone", "lower_zone"], ["upper_zone"], ["lower_zone"])),
          ((True, (_br_slab, _br_replace(_br_rads, bypasses_valve=True))),
           ([_br_plant.zone_place("s"), _br_plant.zone_place("r")],) * 2 + ([_br_plant.zone_place("s")], [_br_plant.zone_place("r")])))

R.section("Batch C: what the coordinator does with one interval, a rule at a time")

from heatpump_optimizer import away as _br_away
from heatpump_optimizer.optimizer import OptimizationConfig as _BrConfig


def _br_coord(name, extra=None, **fields):
    coord = _r9f13_make(f"br_{name}", extra)[2]
    for field, value in fields.items():
        setattr(coord, field, value)
    return coord


def _br_at_noon(ask):
    """``ask()`` with the clock at ``_R9F13_NOW``; a coroutine is run to its end."""
    _fh_dt.freeze(_R9F13_NOW)
    try:
        got = ask()
        return _asyncio.run(got) if _asyncio.iscoroutine(got) else got
    finally:
        _fh_dt.freeze(None)


class _BrSwap:
    """``owner``'s attributes swapped for the width of a ``with``."""

    def __init__(self, owner, **fields):
        self.owner, self.fields = owner, fields

    def __enter__(self):
        self.real = {name: getattr(self.owner, name) for name in self.fields}
        for name, value in self.fields.items():
            setattr(self.owner, name, value)

    def __exit__(self, *_exc):
        for name, value in self.real.items():
            setattr(self.owner, name, value)


async def _br_answer(value):
    return value


# The slab between two readings.
def _br_slab_now(hours):
    coord = _br_coord(f"slab_{hours}", _measured_power=1.0)

    async def replay(_coord, since, _label, _heat):
        return _br_replace(_br_start, slab_temperature=30.0 + since.dt_h)

    with _BrSwap(_br_co, _replay_interval=replay, _open_loop_plan_value=lambda *_args: "the plan's"):
        return _br_at_noon(lambda: _br_co._propagated_slab(
            coord, _br_start, None if hours is None else _br_min(-60.0 * hours)))


_br_table("the slab is carried over an interval of up to an hour and a half, that one included, and read off the plan over none or a longer one",
          _br_slab_now, ((0.5,), 30.5), ((1.5,), 31.5), ((1.51,), "the plan's"), ((0.0,), "the plan's"), ((-0.1,), "the plan's"), ((None,), "the plan's"))


# The lower floor's own loss.
def _br_taught(probe=True, frozen=None, fold=True, clean=True, was=None, off=0.4, predicted=True, out=0.0):
    """What one interval leaves the lower floor's split at, what it answered, and whether it saved."""
    saves, notes = [], []
    coord = _br_coord("taught")
    coord._ctx._thermal_params.two_zone_enabled = probe
    coord._ctx = _br_replace(coord._ctx, _current_state=_br_replace(_br_start, lower_floor_temperature=20.0 + off))
    coord._splits[_br_zl.LOWER] = _br_zl.Split(1.0, 0) if was is None else was
    coord._learner_freezes = SimpleNamespace(note_freeze=lambda *args: notes.append(args))
    coord._async_save_thermal_learning = lambda: _br_answer(saves.append(1))
    began = _br_replace(_br_start, lower_floor_temperature=21.0, outdoor_temperature=out)
    span = SimpleNamespace(state=began, dt_h=0.5, power=1.0, start=_br_min(-30), end=_R9F13_NOW)
    zones = _br_zl.split_zones(_br_two, _br_probe) if probe else ()
    with _BrSwap(_br_co, _replay_gate=lambda *_args: (None, clean, frozen, fold),
                 _replay_fabric=lambda *_args: _br_answer(_br_replace(_br_start, lower_floor_temperature=20.0) if predicted else None),
                 _space_evidence=lambda *_args, **_kw: None, learner_room_unread=lambda *_args: None), \
            _BrSwap(_br_co.zone_learning, split_zones=lambda *_args: zones), \
            _BrSwap(coord, _learning_frozen=lambda *_args, **_kw: None):
        answer = _br_at_noon(lambda: _br_co._async_learn_splits(coord, span))
    held = coord._splits[_br_zl.LOWER]
    way = "warmer than expected: less loss" if held.ratio < 1.0 else "cooler than expected: more loss" if held.ratio > 1.0 else "as it was"
    return answer, held.samples, way, len(saves), notes


_br_kept = lambda answer, notes=(): (answer, 0, "as it was", 0, list(notes))
_br_table("the lower floor's loss follows its own temperature, and only an interval that may teach moves it",
          lambda case: _br_taught(**case),
          (({},), (True, 1, "warmer than expected: less loss", 0, [])),
          (({"off": -0.4},), (True, 1, "cooler than expected: more loss", 0, [])),
          (({"clean": False},), (False, 1, "warmer than expected: less loss", 0, [])),
          (({"was": _br_zl.Split(1.0, 9)},), (True, 10, "warmer than expected: less loss", 1, [])),
          (({"frozen": "ventilation"},), _br_kept(True, [("lower", "ventilation")])),
          (({"frozen": "ventilation", "clean": False},), _br_kept(False, [("lower", "ventilation")])),
          (({"fold": False},), _br_kept(True)), (({"fold": False, "clean": False},), _br_kept(False)),
          (({"out": 18.0},), _br_kept(True)), (({"off": 1.2},), _br_kept(True)),
          (({"predicted": False},), _br_kept(True)), (({"probe": False},), _br_kept(False)))


def _br_applied(ratio):
    coord = _br_coord("applied")
    _br_co._apply_split(coord, _br_zl.LOWER, _br_zl.Split(ratio, 3))
    held = coord._splits[_br_zl.LOWER]
    return held.ratio, held.samples, _br_co._ctx_of(coord)._thermal_params.lower_floor_loss_ratio


_br_was_ratio = _br_co._ctx_of(_br_coord("ratio"))._thermal_params.lower_floor_loss_ratio
_br_table("a learned ratio is held and planned with inside its bounds, and one that is no number changes nothing",
          _br_applied, ((1.4,), (1.4, 3, 1.4)), ((9.0,), (3.0, 3, 3.0)), ((float("nan"),), (1.0, 0, _br_was_ratio)))


def _br_learned(samples):
    coord = _br_coord("learned")
    coord._splits[_br_zl.LOWER] = _br_zl.Split(1.2, samples)
    view = _br_at_noon(lambda: coord._learning_view())
    return view["lower_floor_loss_ratio"], view["lower_floor_loss_samples"], view["lower_floor_loss_learned"]


_br_table("the lower floor's ratio is called learned from its first sample on", _br_learned, ((0,), (1.2, 0, False)), ((1,), (1.2, 1, True)))


# The defrosts and the outage.
def _br_defrosts(minutes, outdoor=0.0):
    seen = []
    coord = _br_coord("defrosts", _defrost=SimpleNamespace(observe_duty=lambda *args: seen.append(args), observe=lambda *args: seen.append("ratio")))
    _br_at_noon(lambda: coord._settle_defrost(
        SimpleNamespace(outdoor_temp=outdoor, humidity=80.0, actual_power_kw=None, predicted_power_kw=None),
        SimpleNamespace(observed=True, seconds=60.0 * minutes, duty=0.1, events=2)))
    return seen


_br_table("a half hour's defrosts are taken from a window of a quarter to three times its length, both ends included",
          _br_defrosts, ((7.4,), []), ((7.5,), [(0.0, 80.0, 0.1, 2)]), ((90,), [(0.0, 80.0, 0.1, 2)]), ((90.1,), []), ((30, None), []))


def _br_outage(minutes):
    coord = _br_coord("outage", {_br_const.CONF_OUTAGE_RECOVERY_ENABLED: True})
    coord._outage_recovery_until = coord._outage_dhw_until = None
    _br_at_noon(lambda: coord._detect_outage(None if minutes is None else _br_min(-minutes).isoformat()))
    return coord._outage_recovery_until is not None, coord._outage_dhw_until is not None


_br_table("a gap in the heartbeat starts the staggered recovery; a short one, and none told, does not",
          _br_outage, ((600,), (True, True)), ((10,), (False, False)), ((None,), (False, False)))


# What the next reading is compared with.
def _br_next(interval=30.0, step=15.0, mode="auto", commanded=False):
    coord = _br_coord("next", _mode=mode)
    coord._ctx = _br_replace(coord._ctx, _config=_br_replace(coord._ctx._config, optimization_interval=interval),
                             _opt_config=_br_replace(coord._ctx._opt_config, time_step_minutes=step))
    coord._optimization_result = SimpleNamespace(room_temp_trajectory=[1.0], sensor_trajectory=lambda _two: [float(k) for k in range(41)])
    coord._sysid._commanded_at = _R9F13_NOW if commanded else None
    return _br_at_noon(lambda: (coord._predicted_next_room_temp(), _br_co._interval_in_force(coord)))


_br_table("the next reading is compared with the plan at the end of the interval: at least one step on, and with none in an "
          "experiment's shorter interval or a mode that plans nothing",
          lambda case: _br_next(**case),
          (({},), (2.0, 30.0)), (({"interval": 5.0},), (1.0, 5.0)), (({"step": 0.5},), (30.0, 30.0)), (({"interval": 60.0},), (4.0, 60.0)),
          (({"interval": 60.0, "commanded": True},), (None, 30.0)), (({"mode": "off"},), (None, 30.0)))

# Away.
_br_table("away lowers the hot water's floors to the holiday's, and never raises one already under it",
          lambda active, least, idle: [_br_away.solve_bands(
              _BrConfig(), SimpleNamespace(dhw_min_temp=least, dhw_idle_min_temp=idle),
              _br_away.AwayState(active=active, dhw_min_temperature=40.0))[1][k] for k in ("dhw_min_temp", "dhw_idle_min_temp")],
          ((True, 50.0, 45.0), [40.0, 40.0]), ((True, 35.0, 45.0), [35.0, 40.0]), ((False, 50.0, 45.0), [50.0, 45.0]))

R.section("Batch C: the house's figures, its tanks and a night's answer, each case by itself")

from functools import partial as _br_partial

from heatpump_optimizer import diagnosis as _br_diag
from heatpump_optimizer import duty_legs as _br_legs
from heatpump_optimizer import fd_gradient as _br_runs
from heatpump_optimizer import optimizer as _br_opt
from heatpump_optimizer import scenario_savings as _br_saved

# The house's loss and gains.
_br_plain = _br_tm.ThermalParameters(internal_gains=0.2)
_br_base_u = _br_fabric.house_loss_terms(_br_plain)[0]
_br_most = _br_fabric._internal_gains_ceiling(_br_plain)


def _br_folded(gain, held=None, taken=True, weights=None, ua=None):
    """The loss scale and the hours 3 and 4 of the gains after one fold of a fit that says ``gain`` for the hours sampled."""
    weight = _br_np.zeros(24)
    weight[3] = 1.0
    fit = (_br_base_u if ua is None else ua, _br_np.where(weight > 0.0, gain, 0.0), weight)
    got = _br_fabric.fold_joint_heat_loss_and_gains(
        SimpleNamespace(add=lambda *_args: taken, solve=lambda: fit), 1.0, held, _br_plain, _R9F13_NOW.replace(hour=3), 0.0, 20.0, 0.5)
    return None if got is None else (_br_round(got[0]), _br_round(got[1][3]), _br_round(got[1][4]))


_br_ragged = [0.5 if hour == 3 else 0.0 for hour in range(24)]
_br_table("an hour with its own fit moves to it, one without moves with the level, and neither leaves the gains' bounds",
          lambda case: _br_folded(**case),
          (({"gain": 0.2},), (1.0, 0.2, 0.2)), (({"gain": 0.2, "taken": False},), None),
          (({"gain": 1e6},), _br_say(_br_folded, _br_most)), (({"gain": -5.0},), _br_say(_br_folded, 0.0)),
          (({"gain": 0.0, "held": _br_ragged},), (1.0, _br_round(0.5 * (1.0 - _br_fabric.HOUSE_LOSS_ALPHA)), 0.0)))
_br_table("stored gains come back hour for hour, none below zero; without a whole day's the held ones stay",
          _br_fabric.restored_gains_profile, ((None, [1.0]), [1.0]), (([0.1] * 23, [1.0]), [1.0]), (([0.1] * 23 + ["x"], [1.0]), None),
          (([0.1] * 23 + [-0.1], None), [0.1] * 23 + [0.0]))


def _br_flagged(two_zone, groups):
    """What the diagnosis reads after a step that ends 22 °C upstairs and 21 °C in the one room."""
    model = SimpleNamespace(simulate_step=lambda *_args, **_kw: SimpleNamespace(upper_floor_temperature=22.0, room_temperature=21.0),
                            params=SimpleNamespace(two_zone_enabled=two_zone, nzone_active=groups))
    return _br_diag._room_after(model, _br_start, {})


_br_table("a residual is measured upstairs in a house of two floors or of groups, else in its one room",
          _br_flagged, ((False, False), 21.0), ((True, False), 22.0), ((False, True), 22.0))
_br_table("a house of groups loses what its groups lose, one of two floors what its floors do, any other its own figure",
          lambda params, want: _br_round(params.house_heat_loss_base) == _br_round(want),
          ((_br_house, sum(_br_house.zone_heat_losses)), True), ((_br_two, _br_two.upper_floor_heat_loss + 0.07), True),
          ((_br_plain, _br_plain.heat_loss_coefficient), True))
_br_bypass = (_br_slab, _br_replace(_br_rads, bypasses_valve=True))
_br_table("the plant's layout follows its valve, its wood tank and how many zones it has, groups counted where there are any",
          lambda case: (lambda params: (params.topology_layout, params.topology_layout))(_br_tm.ThermalParameters(buffer_tank_volume=750.0, **case))[1],
          *((({**case},), want) for case, want in (
              ({"mixing_valve_mode": "manual", "zone_groups": _br_bypass}, _br_const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB),
              ({"mixing_valve_mode": "manual", "zone_groups": _br_bypass[:1], "wood_tank_configured": True}, _br_const.TOPOLOGY_SINGLE_TANK_VALVE),
              ({"mixing_valve_mode": "manual", "zone_groups": (_br_slab, _br_rads), "wood_tank_configured": True}, _br_const.TOPOLOGY_TWO_TANK_4WAY),
              ({"mixing_valve_mode": "manual", "two_zone_enabled": True}, _br_const.TOPOLOGY_SINGLE_TANK_VALVE),
              ({"mixing_valve_mode": "manual", "wood_tank_configured": True}, _br_const.TOPOLOGY_SINGLE_TANK_VALVE),
              ({"zone_groups": _br_bypass}, _br_const.TOPOLOGY_NO_VALVE))))
_br_table("a circuit bypasses the valve where a group says so, or the lower floor's slab does in a house of two floors",
          lambda case: _br_vs.zone_bypasses_valve(SimpleNamespace(**case)),
          *(((dict(nzone_active=nzone, zone_groups=groups, two_zone_enabled=two, slab_fed_direct=slab),), want)
            for nzone, groups, two, slab, want in (
                (True, _br_bypass, False, False, True), (True, _br_bypass[:1], True, True, False), (False, _br_bypass, False, False, False),
                (False, (), True, True, True), (False, (), True, False, False), (False, (), False, True, False))))
_br_table("a source lifts one flow: behind a valve no circuit bypasses, and with no wood tank modelled beside two floors or groups",
          _br_vs.source_lifts, ((_br_floors, True, False), True), ((_br_floors, False, False), False), ((_br_floors, True, True), False),
          ((_br_house, True, True), False), ((_br_house, True, False), True),
          ((_br_replace(_br_house, zone_groups=_br_bypass), True, False), False),
          ((_br_replace(_br_plain, mixing_valve_mode="manual"), True, True), True))


# The tanks and the flow.
def _br_flow(params, target=21.0):
    return _br_tm.ThermalModel(params).flow_target_for_indoor(target, -10.0)


_br_table("a house whose groups lose more asks hotter water of its valve, and one whose rooms get heat of their own cooler",
          lambda ask: ask(),
          ((lambda: _br_flow(_br_replace(_br_house, zone_loss_ratios=(1.5, 1.5))) > _br_flow(_br_house) + 0.5,), True),
          ((lambda: (lambda loss: _br_vs.nzone_flow_set(_br_house, loss, [-10.0], None, _br_np.array([[1.0, 1.0]]))[0]
                     < _br_vs.nzone_flow_set(_br_house, loss, [-10.0], None)[0] - 0.5)(_br_vs.zone_loss(_br_model, [0.0], [0.0])),), True))
_br_table("a house of groups draws a circuit for each group, one round the valve at the tank's own temperature",
          lambda groups: [_br_math.isinf(flow) for _ua, flow, _node in _br_vs._valve_draw_circuits(
              _br_tm.ThermalModel(_br_replace(_br_house, zone_groups=groups)), _br_start, -5.0, 0.0, 0.0)],
          (((_br_slab, _br_rads),), [False, False]), ((_br_bypass,), [False, True]))


def _br_stepped(params, **more):
    after = _br_tm.ThermalModel(params).simulate_step(_br_start, outdoor_temp=-5.0, **more)
    return _br_round(after.buffer_tank_temperature)


_br_table("a step's measured heat stands for the pump's in a house of groups, and a second source never cools a tank",
          lambda ask: ask(),
          ((lambda: _br_stepped(_br_house, electrical_power=0.0, measured_heat_kw=6.0) == _br_stepped(_br_house, electrical_power=3.0, measured_heat_kw=6.0),), True),
          ((lambda: _br_stepped(_br_house, electrical_power=0.0, measured_heat_kw=6.0) > _br_stepped(_br_house, electrical_power=0.0) + 0.5,), True),
          ((lambda: _br_stepped(_br_floors, electrical_power=1.0, external_heat_kw=-2.0) == _br_stepped(_br_floors, electrical_power=1.0),), True),
          ((lambda: _br_stepped(_br_house, electrical_power=1.0, external_heat_kw=-2.0) == _br_stepped(_br_house, electrical_power=1.0),), True))


def _br_metered_house(per_step, house_kw, mode="manual"):
    """How a step whose emitters pass ``per_step`` kW at factor 1 is made to pass ``house_kw``."""
    model = _br_tm.ThermalModel(_br_replace(_br_floors, mixing_valve_mode=mode))
    steps = []

    def step():
        steps.append(_br_round(model._emitter_factor))
        model._step_emitter_kwh = 0.25 * per_step * model._emitter_factor
        return "stepped"

    return _br_vs.metered_step(model, house_kw, 0.25, step), steps, tuple(model._step_house), model._emitter_factor


_br_table("a metered house's step is run again at the factor that passes the meter's heat, and once where it cannot",
          _br_metered_house, ((1.0, 3.0), ("stepped", [1.0, 3.0], (0.0, False, False, 2), 1.0)),
          ((0.0, 3.0), ("stepped", [1.0], (3.0, True, False, 1), 1.0)), ((0.0, 0.0), ("stepped", [1.0], (0.0, False, False, 1), 1.0)),
          ((1.0, 3.0, "none"), ("stepped", [1.0], (0.0, False, False, 1), 1.0)))
_br_joined = _br_tm.ThermalParameters(
    mixing_valve_mode="manual", two_zone_enabled=True, wood_tank_configured=True, buffer_tank_volume=750.0, wood_tank_volume=500.0,
    tank_coupling=_br_const.TANK_COUPLING_JOINED, pump_inlet=_br_const.PUMP_INLET_JOINING_PIPE)
_br_table("the pump's heat into the wood tank is a figure where the tanks are joined and all three are read, else none",
          lambda plant, *read: _br_vs.wood_coupling_kw(plant, *read, 0.25) is None,
          ((_br_joined, 6.0, 45.0, 40.0), False), ((_br_joined, None, 45.0, 40.0), True), ((_br_joined, 6.0, None, 40.0), True),
          ((_br_joined, 6.0, 45.0, None), True), ((_br_floors, 6.0, 45.0, 40.0), True), ((None, 6.0, 45.0, 40.0), True))
_br_tiny = _br_replace(_br_joined, wood_tank_volume=20.0)
_br_table("a step is cut finer for a small wood tank, finer still where the pump's flow goes through it, and once without a valve or in no time",
          lambda ask: ask(),
          ((lambda: _br_zp.nzone_substeps(_br_tiny, _br_arrays, 0.25, True) > _br_zp.nzone_substeps(
              _br_replace(_br_tiny, tank_coupling=None), _br_arrays, 0.25, True) > _br_zp.nzone_substeps(_br_tiny, _br_arrays, 0.25, False),), True),
          ((lambda: _br_zp.nzone_substeps(_br_replace(_br_tiny, mixing_valve_mode="none"), _br_arrays, 0.25, True),), 1),
          ((lambda: _br_zp.nzone_substeps(_br_tiny, _br_arrays, 0.0, True),), 1))
_br_table("a horizon's heat from outside the pump counts from zero up",
          lambda heat: _br_zp._horizon(_br_model, _br_arrays, _br_tm.WeatherSeries(
              outdoor_temps=_br_np.zeros(2), external_heat_kw=_br_np.array(heat)), 2, None).ext,
          (([1.5, -1.0],), [1.5, 0.0]))
_br_table("a charge's draw is what its heat over the COP takes, up to what the pump's outlet can put in the tank",
          lambda outlet, tank: _br_round(_br_tm.dhw_power_kw(_br_replace(_br_plain, pump_max_outlet_c=outlet, charge_offset_dhw_k=5.0), tank, 1.5)),
          ((None, 50.0), 1.5), ((90.0, 50.0), 1.5), ((55.0, 70.0), 0.0))


# The plan's legs, a descent and the start's gap.
def _br_lost(space, dhw, **rule):
    asked = _br_legs.DEFAULT_RULE._replace(**rule)
    return (_br_legs.unserved_heating([*space], [*dhw], None, asked).tolist(),
            _br_legs.served_heating(_br_np.array(space), _br_np.array(dhw), None, asked).tolist())


_br_table("heating too short for a leg of its own beside hot water is not served, where the arbiter commands the legs",
          lambda served: _br_lost((0.2, 2.0), (3.0, 0.0), served=served),
          ((True,), ([True, False], [0.0, 2.0])), ((False,), ([False, False], [0.2, 2.0])))


def _br_again(space, back):
    """The plan, its bounds and how often it was solved again where every solve answers ``back``."""
    asked = []

    def around(_served, _bounds):
        asked.append(1)
        return _br_np.array(back)

    got, bounds = _br_legs.serve_solved(_br_np.array(space), [(0.0, 5.0)] * 2, _br_np.array([3.0, 0.0]), None,
                                        _br_legs.DEFAULT_RULE._replace(served=True), around)
    return got.tolist(), bounds, len(asked)


_br_table("a plan with unserved heating is solved again without it, at most three times, and one without is kept as it is",
          _br_again, (([0.0, 2.0], [0.0, 9.0]), ([0.0, 2.0], [(0.0, 5.0), (0.0, 5.0)], 0)),
          (([0.2, 2.0], [0.0, 3.0]), ([0.0, 3.0], [(0.0, 0.0), (0.0, 5.0)], 1)),
          (([0.2, 2.0], [0.2, 3.0]), ([0.0, 3.0], [(0.0, 0.0), (0.0, 5.0)], 3)))


def _br_descents(*batches):
    """What each descent from one start answers, and how many of them were run."""
    ran = []

    def minimize(_fun, x0, **_settings):
        ran.append(1)
        return {"x": [float(x0[0]), len(ran)], "hess_inv": "steps"}

    got = [_br_runs.run_once(minimize, batch, None, _br_np.zeros(1), maxiter=3) for batch in batches]
    got[0]["x"].append("a caller's own")
    again = _br_runs.run_once(minimize, batches[0], None, _br_np.zeros(1), maxiter=3)
    return len(ran), len(again["x"])


def _br_batched(_controls, _price=None):
    return None


_br_table("a descent is run once for one objective, start and bound arguments, each caller with an answer of its own; without a batch each time",
          _br_descents, ((None, None), (3, 2)), ((_br_batched, _br_batched), (1, 2)),
          ((_br_partial(_br_batched, _price=1.0), _br_partial(_br_batched, _price=1.0)), (1, 2)),
          ((_br_partial(_br_batched, _price=2.0), _br_partial(_br_batched, _price=3.0)), (2, 2)))


def _br_gap(capped, uncapped, baseline, end_cost=0.0, held_over=-4.0):
    held = SimpleNamespace(model=None, target=21.0, config=SimpleNamespace(dt_hours=0.25),
                           _deferred_energy_cost=lambda *_args, caps, **_kw: uncapped if caps is None else capped)
    owner = next(cls for cls in vars(_br_opt).values() if isinstance(cls, type) and "_start_gap_cost" in vars(cls))
    with _BrSwap(_br_opt, _held_reference=lambda *_args: None):
        return _br_round(owner._start_gap_cost(held, None, None, None, None, None, {}, None, baseline,
                                               SimpleNamespace(cost=end_cost, held_over=held_over))) + 0.0


_br_table("a start warmer than held is credited up to what it displaces and what the end gives up; a colder one is charged whole",
          _br_gap, ((5.0, 6.0, 9.0), 5.0), ((-10.0, -9.0, 3.0), -3.0), ((-10.0, -9.0, 20.0), -6.0), ((-10.0, -9.0, -1.0), 0.0),
          ((-10.0, -9.0, 3.0, -2.0), -5.0), ((-10.0, -9.0, 3.0, 2.0), -3.0), ((-2.0, -1.0, 9.0, 0.0, 1.0), -2.0))


# A month filled in, and a night's answer.
def _br_backfilled(hours, before):
    ledger = _br_ledger.MonthlyLedger()
    month = _R9F13_NOW.strftime("%Y-%m")
    _br_saved._apply_backfilled_totals(ledger, _R9F13_NOW, month, [(1.0, 1.0, 1.0), (3.0, 1.0, 1.0)], hours, before,
                                       [{"kwh": 0.0, "sek": 0.0}] * 3)
    return [tuple(_br_round(ledger.line(month, line)[k]) for k in ("kwh", "sek")) for line in (
        _br_saved.SCENARIO_BASELINE_LINE, _br_saved.SCENARIO_ACTUAL_LINE, _br_saved.SCENARIO_COMFORT_LINE)]


_br_table("a month's backfilled totals are spread over its priced hours and cost their rates; hours of nothing cost nothing",
          _br_backfilled, ((2.0, (4.0, 6.0, 2.0)), [(4.0, 8.0), (6.0, 12.0), (2.0, 4.0)]), ((0.0, (0.0, 0.0, 0.0)), [(0.0, 0.0)] * 3))


def _br_adopted(half, metered=True, loss=0.2, **house):
    got = _br_sysid.adoption_decision(_br_sysid.SysIdResult(
        completed=True, heat_loss_kw_per_c=loss, ua_profile_halfwidth=half, heat_metered=metered),
        _br_replace(_br_plain, heat_loss_coefficient=0.1, **house))
    return got.admit, _br_round(got.weight), _br_round(got.scale)


_br_bar = _br_sysid.UA_ADOPTION_HALFWIDTH_BAR
_br_table("a fit moves the house's loss by how narrow its interval is, half the way at most where its heat was not metered, "
          "and not at all past the bar",
          _br_adopted, ((0.0,), (True, 1.0, 2.0)), ((0.0, False), (True, 0.5, 2.0)), ((0.75 * _br_bar, False), (True, 0.25, 2.0)),
          ((_br_bar,), (True, 0.0, 2.0)), ((1.01 * _br_bar,), (False, 0.0, 0.0)), ((None,), (False, 0.0, 0.0)), ((0.0, True, None), (False, 0.0, 0.0)))

R.section("Batch C: an experiment's steps, a write's marks and a group's floors")

from heatpump_optimizer import inputs as _br_inputs
from heatpump_optimizer import off_restore as _br_restore

_br_table("an experiment asks for the longest part of its half hour that is no longer than the set interval, and only while it runs",
          _br_sysid.experiment_interval, ((60.0, _br_sysid.PHASE_STEP), 30.0), ((20.0, _br_sysid.PHASE_STEP), 15.0),
          ((15.0, _br_sysid.PHASE_SETTLING), 15.0), ((5.0, _br_sysid.PHASE_STEP), 5.0), ((60.0, "idle"), 60.0))


def _br_levels(*hours):
    """The power a sweep of 1 and 2 kW commands at each hour elapsed, its first command at the first of them."""
    held = SimpleNamespace(_sweep=((0, 1.0), (1, 2.0)), kind=_br_sysid.KIND_SWEEP, _first_command=None, config=_br_cfg, _levels_held=set())
    with _BrSwap(_br_sysid, _hour_price_refusal=lambda *_args: None):
        return [(_br_sysid._sweep_level(held, _R9F13_NOW, hour, 1.0, None), held._step_power)[1] for hour in hours]


_br_table("a sweep holds each level for a cycle from its first command, and its last one after that",
          _br_levels, ((7.0, 7.3, 7.5, 9.0), [1.0, 1.0, 2.0, 2.0]))


def _br_probe_begins(left):
    """How long a probe steps at most with ``left`` cheap cycles ahead, h; its reason where it is called off."""
    asked, told = [], []
    held = SimpleNamespace(_baseline_temp=21.0, kind=_br_sysid.KIND_PROBE, config=_br_replace(_br_cfg, step_hours=4.0),
                           _two_zone_plant=False, abort=told.append)
    house = SimpleNamespace(delivered_heat=lambda cop, kw: cop * kw)
    with _BrSwap(_br_sysid, cheap_night_cycles=lambda *_args: left,
                 probe_step_hours=lambda *args: asked.append(args[-1].step_hours) or 1.0):
        _br_sysid._begin_bounded(held, _R9F13_NOW, 0.0, 5.0, 3.0, house, None)
    return asked + told


_br_table("a probe steps no longer than the cheap night left or its own setting, and is called off a cycle short of the least",
          _br_probe_begins, ((_br_sysid.PROBE_MIN_CYCLES,), [_br_sysid.PROBE_MIN_CYCLES * _br_sysid.CYCLE_HOURS]), ((99,), [4.0]),
          ((_br_sysid.PROBE_MIN_CYCLES - 1,), [_br_sysid.TOO_FEW_HOURS_REASONS[_br_sysid.KIND_PROBE]]))


def _br_starts(kind, ok, refusal):
    held = SimpleNamespace(kind=kind, config=_br_cfg, last_run=None, held="before", conditions_met=lambda *_args: (ok, "met" if ok else "no"))
    with _BrSwap(_br_sysid, _sweep_start_refusal=lambda *_args: refusal):
        return _br_sysid._may_start(held, _R9F13_NOW, 0.0, 1.0, None, 0), held.held


_br_table("a probe or a sweep waits where too little of the night is left; a fit does not, nor is one asked whose conditions are not met",
          _br_starts, ((_br_sysid.KIND_SWEEP, True, "late"), ((False, "late"), "late")), ((_br_sysid.KIND_SWEEP, True, None), ((True, "met"), None)),
          ((_br_sysid.KIND_FIT, True, "late"), ((True, "met"), None)), ((_br_sysid.KIND_SWEEP, False, "late"), ((False, "no"), None)))
_br_table("a finished run says how long it ran at what power, or how many of its levels it held",
          lambda kind: _br_sysid._run_reason(SimpleNamespace(
              kind=kind, phase_started=_br_min(-90), _step_power=2.5, _levels_held={0, 1}, _step_hours=1.5), _R9F13_NOW),
          ((_br_sysid.KIND_PROBE,), "ceiling probe ran 1.5 h at 2.50 kW"),
          ((_br_sysid.KIND_SWEEP,), "power-response sweep held 2 of 3 levels; per-level yield in the draw diagnostics"))


async def _br_writers():
    """Whether a key is marked: under two writers, once the inner is done, and once both are."""
    held, seen = SimpleNamespace(writing={}), []
    with _BrSwap(_br_restore, _armed_record=lambda *_args: _br_answer(held)):
        async with _br_restore.writing(None, None, "k"):
            async with _br_restore.writing(None, None, "k"):
                seen.append("k" in held.writing)
            seen.append("k" in held.writing)
    return [*seen, "k" in held.writing]


_br_table("a key stays marked as written until its last writer is done, and not after",
          lambda: _asyncio.run(_br_writers()), ((), [True, True, False]))
_br_table("a reading's age runs from its stamp, and is not known without one",
          lambda stamp: _br_inputs.state_age(SimpleNamespace(last_reported=stamp, last_updated=stamp, last_changed=stamp), _R9F13_NOW),
          ((_br_min(-10),), timedelta(minutes=10)), ((None,), None))
_br_table("a group's masses are held off zero, a radiator has no slab, and a loss ratio missing for one group is 1 for all",
          lambda ratios: (lambda p: ([(g.thermal_mass_kwh_per_k > 0.0, g.slab_mass_kwh_per_k > 0.0) for g in p.zone_groups], p.zone_loss_ratios))(
              _br_tm.ThermalParameters(zone_loss_ratios=ratios, zone_groups=(
                  _br_replace(_br_slab, thermal_mass_kwh_per_k=0.0, slab_mass_kwh_per_k=0.0), _br_replace(_br_rads, thermal_mass_kwh_per_k=0.0)))),
          (((1.4,),), ([(True, True), (True, False)], (1.0, 1.0))), (((1.4, 0.8),), ([(True, True), (True, False)], (1.4, 0.8))))

R.section("Batch C: what a solve asks of its own parts, and a step without a valve")


def _br_around(engaged, solved):
    """What the plan is solved to again beside its hot water, by an engaged solve and by a plain one."""
    with _BrSwap(_br_legs, serve_solved=lambda space, bounds, _dhw, _floor, _rule, around: (around("served", bounds), "boxed")), \
            _BrSwap(_br_opt, _engaged=lambda _opt: engaged, _duty_floor=lambda _opt: None, _leg_rule=lambda _opt: None,
                    _resolved_runs=lambda *_args: solved, _lbfgsb_run=lambda *_args: SimpleNamespace(x=[7.0])):
        got, scope = _br_opt._served_space(None, "space", ("bounds", "objective", "batch", None), None, 5)
    return got if isinstance(got, str) else got.tolist(), scope


_br_table("an engaged solve plans the served heating as runs, and keeps it served where that fails; any other descends from it",
          _br_around, ((True, (1.0, "runs")), ("runs", ("boxed", "objective", "batch", None))),
          ((True, None), ("served", ("boxed", "objective", "batch", None))), ((False, (1.0, "runs")), ([7.0], ("boxed", "objective", "batch", None))))


def _br_shared_run(batched, memo):
    """The objective a run may share its answer under, or None."""
    with _BrSwap(_br_opt, _run_once=lambda _minimize, batch, *_args, **_kw: batch, _bounds_supported_by_batch=lambda _bounds: batched,
                 _memoized_value_and_gradient=lambda *_args: None):
        return _br_opt._lbfgsb_run(None, "batch", None, [], (), 5, memo)


_br_table("a run's answer is shared only where it takes its gradient from the batch and its objective is a solve's own",
          _br_shared_run, ((True, {}), "batch"), ((True, None), None), ((False, {}), None), ((False, None), None))


def _br_replans(space_kw, dhw_kw, derate=0.3):
    """How often a hot-water plan is made again beside ``space_kw``, with room to spare in every step."""
    built = []
    held = SimpleNamespace(_space_avail=None, _dhw_requirement=None, _combi_dhw_fraction=None, model=SimpleNamespace(
        params=SimpleNamespace(cop_partload_derate=derate, dhw_store=SimpleNamespace(combi=False))))
    owner = next(cls for cls in vars(_br_opt).values() if isinstance(cls, type) and "_co_optimize" in vars(cls))
    dhw = _br_np.array([dhw_kw])
    with _BrSwap(_br_legs, space_headroom=lambda *_args: _br_np.array([99.0])), \
            _BrSwap(_br_opt, _duty_floor=lambda _opt: None, _dhw_build=lambda *_args, **_kw: (built.append(1), (SimpleNamespace(schedule=dhw), None))[1]):
        owner._co_optimize(held, SimpleNamespace(dt=0.25), space_power=_br_np.array([space_kw]), dhw_power=dhw, status="ok", best_score=0.0,
                           solve_space=None, p_max=5.0, planner=SimpleNamespace(_dhw_coil_wood_forecast=lambda *_args: None))
    return len(built)


_br_table("hot water is planned again where it shares a step with heating at a part-load derate, both over a millionth of a kW",
          _br_replans, ((1.0, 1.0), 1), ((2e-6, 2e-6), 1), ((1e-6, 1.0), 0), ((1.0, 1e-6), 0), ((1.0, 1.0, 0.0), 0))


def _br_lift_of(tank_c, zones=2):
    """The groups' heat from the store and from a second source behind a valve at 40 °C, as parts of what they ask."""
    p = _br_house
    node, tank = _br_np.full((1, zones), 20.0), _br_np.array([tank_c])
    ask = lambda source: _br_vs.nzone_valve_delivery(p, node, (tank, None), 40.0, _br_np.array([50.0]), 0.0, 0.25, source)
    whole = ask(None).stores.sum() if tank_c >= 40.0 else _br_vs.nzone_valve_delivery(
        p, node, (_br_np.array([60.0]), None), 40.0, _br_np.array([50.0]), 0.0, 0.25, None).stores.sum()
    got = ask(_br_vs.SourceStep(capacity_kw=_br_math.inf, hold_temp_c=None, design_spread_k=5.0))
    store, source = got.stores.sum() / whole, _br_np.sum(got.source) / whole
    return "all from the store" if store > 0.999 and source < 1e-9 else "shared" if source > 0.05 and abs(store + source - 1.0) < 1e-9 else (store, source)


_br_table("a second source in series lifts what a cool tank leaves short of the curve, and nothing over a hot one",
          _br_lift_of, ((60.0,), "all from the store"), ((30.0,), "shared"))
_br_table("the house's two floors are the first two groups, the only one twice",
          lambda groups, air: [float(v) for v in _br_zg.house_temperatures(_br_zg.zone_arrays(groups), _br_np.array(air), _br_np.array(air))[1:3]],
          (((_br_slab,), [21.0]), [21.0, 21.0]), (((_br_slab, _br_rads), [21.0, 19.0]), [21.0, 19.0]),
          (((_br_slab, _br_rads, _br_replace(_br_rads, group_id="q")), [21.0, 19.0, 17.0]), [21.0, 19.0]))


def _br_unvalved(limits):
    """Whether 9 kW at two groups arrives whole, and whether some is refused."""
    got = _br_zp._unvalved_flows(_br_house, _br_arrays, limits, _br_np.full((1, 2), 30.0), _br_np.array([45.0]), None, _br_np.array([9.0]),
                                 _br_zp._Step(0.0, 0.0, 40.0, None), 0.25)
    return bool(abs(got.emitter_kw.sum() - 9.0) < 1e-9), bool(_br_np.any(_br_np.asarray(got.refused) > 0.0))


_br_table("without a valve a metered step's heat arrives whole, and a planned one's up to what the circuits can pass at their hottest",
          _br_unvalved, ((None,), (True, False)), (((0.05, 35.0, 0.0),), (False, True)), (((9.0, 55.0, 0.0),), (True, False)))
_br_table("a leg is short of its minimum by more than a millionth of a minute", _br_legs.short_of,
          ((10.0 - 1.5e-6, 10.0), True), ((10.0 - 0.5e-6, 10.0), False), ((10.0, 10.0), False))

R.section("Batch D: what the zone groups learn, carry and hold back")

from collections import defaultdict

from heatpump_optimizer import tariff as _bd_tariff

_bd_floor = _br_replace(_br_slab, sensor_entity="sensor.s", rooms=("climate.a", "climate.b"))
_bd_hall = _br_replace(_br_rads, sensor_entity="sensor.r", rooms=("climate.c", "sensor.d"))
_bd_attic = _br_zg.ZoneGroupSpec("t", "t", thermal_mass_kwh_per_k=2.0, sensor_entity="sensor.t")
_bd_house = _br_replace(_br_house, zone_groups=(_bd_floor, _bd_hall))
_bd_three = _br_replace(_br_house, zone_groups=(_bd_floor, _bd_hall, _bd_attic), zone_loss_ratios=(1.0, 1.0, 1.0))
_bd_air = _br_replace(_br_start, zone_temperatures=(21.0, 19.0), zone_slab_temperatures=(26.0, 19.0))


# Which zones an interval teaches.
def _bd_open(outdoor=0.0, **more):
    zones = _br_zl.split_zones(more.pop("params", _bd_house), _br_probe)
    return [z.zone_id for z in _br_zl.measurable(zones, _br_replace(_bd_air, outdoor_temperature=outdoor, lower_floor_temperature=30.0), **more)]


_br_table("a group after the first with a thermometer learns, from six degrees over the outdoor air in its own air on, unless it is held back",
          lambda case: _bd_open(**case),
          (({},), ["r"]), (({"outdoor": 13.0},), ["r"]), (({"outdoor": 13.1},), []), (({"held": {"r": "unread:r"}},), []), (({"held": {"s": "x"}},), ["r"]),
          (({"params": _br_replace(_bd_house, zone_groups=(_bd_floor, _br_rads))},), []))


def _bd_folded(seen, model, was=None):
    """The splits one interval folds where the second group's air ends at ``seen`` and the model's at ``model``."""
    zones = _br_zl.split_zones(_bd_house, _br_probe)
    end = lambda t: _br_replace(_bd_air, zone_temperatures=(21.0, t))
    got = _br_zl.fold_splits(zones, {} if was is None else {"r": was}, 1.0, _bd_air, end(seen), end(model), 1.0)
    return [(name, split.samples, _br_round(residual), "less" if split.ratio < 1.0 else "more") for name, split, residual, _target in got]


_br_table("a group warmer than its replay learns a smaller loss and a colder one a larger; one off by a degree or not a number teaches nothing",
          _bd_folded, ((19.2, 19.0), [("r", 1, 0.2, "less")]), ((18.8, 19.0, _br_zl.Split(1.0, 4)), [("r", 5, -0.2, "more")]),
          ((21.0, 19.0), []), ((float("nan"), 19.0), []))


# The cycles' record.
def _bd_watched(start, end, calls=((0.0, 1.0), (1.0, 1.0), (0.5, None)), opened=(0, 30, 60), read=((True, True),) * 3, now=(True, False)):
    """Each group's calling between two minutes, after cycles opened at ``opened``."""
    watch = _br_zl.GroupWatch()
    for at, call, seen in zip(opened, calls, read):
        watch.calls, watch.read = call, seen
        watch.close(_br_min(at))
    watch.read = now
    got = watch.over(_br_min(start), _br_min(end))
    return [None if c is None else _br_round(c) for c in got[0]], list(got[1])


_br_table("a group's calling over an interval is each cycle's by the time it held; unknown in a part is unknown, and before the record all is",
          _bd_watched, ((0, 30), ([0.0, 1.0], [True, False])), ((0, 60), ([0.5, 1.0], [True, False])), ((15, 45), ([0.5, 1.0], [True, False])),
          ((30, 60), ([1.0, 1.0], [True, False])), ((30, 90), ([0.75, None], [True, False])), ((60, 60), ([0.5, None], [True, False])),
          ((30, 30), ([1.0, 1.0], [True, False])), ((-1, 30), ([None, None], [False, False])))
_br_table("a group's thermometer counts as read over an interval where it read at its opening and at its end",
          lambda first, last: _bd_watched(0, 30, read=(first,) * 3, now=last)[1],
          (((True, True), (True, True)), [True, True]), (((True, False), (True, True)), [True, False]), (((False, True), (True, False)), [False, False]))


def _bd_reading(entity, calling, problem=None):
    return SimpleNamespace(entity_id=entity, calling=calling, problem=problem)


_br_table("a group calls by the part of its thermostats that do; a silent or faulty one leaves it unknown, and one without an emitter always counts",
          lambda *readings: _br_zl.group_calls((_bd_floor, _bd_hall, _br_replace(_bd_attic, emitter_share=0.0)), readings),
          ((_bd_reading("climate.a", True), _bd_reading("climate.b", False), _bd_reading("climate.c", True)), (0.5, 1.0, 1.0)),
          ((_bd_reading("climate.a", True), _bd_reading("climate.c", None)), (None, None, 1.0)),
          ((_bd_reading("climate.a", True), _bd_reading("climate.b", True, "stale"), _bd_reading("climate.c", False)), (None, 0.0, 1.0)))


def _bd_observed(params, temps):
    watch, state = _br_zl.GroupWatch(), _br_replace(_bd_air)
    watch.observe(state, params, temps, [_bd_reading("climate.c", True)])
    return state.zone_temperatures, watch.read, watch.calls


_br_table("a cycle's readings go onto the state, a group nothing reads keeps its own, and a house without groups takes none",
          _bd_observed, ((_bd_house, (20.5, None)), ((20.5, 19.0), (True, False), (None, 1.0))), ((_br_floors, (20.5, None)), ((21.0, 19.0), (), ())))


class _BdOwner:
    """A coordinator, as the record is kept under."""


def _bd_kept(params):
    owner = _BdOwner()
    first = _br_zl.watch_of(owner, params)
    first.calls = (1.0,)
    return _br_zl.watch_of(owner, params).calls


_br_table("a house of groups keeps one record of its cycles, any other an empty one", _bd_kept, ((_bd_house,), (1.0,)), ((_br_floors,), ()))
_br_table("a hold is kept for the card, and a house without groups holds nothing",
          lambda params: (lambda watch: (watch.hold(params, _br_min(0), _br_min(30), None), watch.held))(_br_zl.GroupWatch()),
          ((_br_floors,), ({}, {})))


# A replay's heat, split by who called.
def _bd_weighed(calls, mode="manual"):
    params = _br_replace(_bd_house, mixing_valve_mode=mode)
    got = _br_zl.replay_params(params, calls)
    return ([_br_round(g.emitter_share) for g in got.zone_groups], _br_round(got.emitter_design_delta_t / params.emitter_design_delta_t), got is params)


_bd_own = [_br_round(g.emitter_share) for g in _bd_house.zone_groups]
_br_table("a replay weighs each group's heat by its calling, a valve's design spread by the open part; unknown or nobody calling, as configured",
          _bd_weighed, (((1.0, 0.0),), ([_bd_own[0], 0.0], _br_round(sum(_bd_own) / _bd_own[0]), False)),
          (((0.5, 0.5),), ([_br_round(0.5 * kw) for kw in _bd_own], 2.0, False)), (((0.5, 0.5), "none"), ([_br_round(0.5 * kw) for kw in _bd_own], 1.0, False)),
          (((None, 1.0),), (_bd_own, 1.0, True)), (((0.0, 0.0),), (_bd_own, 1.0, True)))


def _bd_replayed(params):
    owner, model = _BdOwner(), _br_tm.ThermalModel(params)
    watch = _br_zl.watch_of(owner, params)
    watch.calls, watch.read = (1.0, 0.0), (True, True)
    watch.close(_br_min(0))
    got = _br_zl.replay_model(owner, model, SimpleNamespace(start=_br_min(0), dt_h=0.5))
    return got is not model and [_br_round(g.emitter_share) for g in got.params.zone_groups]


_br_table("an interval is replayed on a copy of the model, a house of groups with the calling its record holds",
          _bd_replayed, ((_bd_house,), [_bd_own[0], 0.0]), ((_br_floors,), []))


# What the replays give the state.
def _bd_carried(end, read=(True, False)):
    got = _br_zl.carried(_bd_house, _bd_air, end, read)
    return got.zone_temperatures, got.zone_slab_temperatures


_br_table("the state takes every slab and the unread groups' air from the replay; without one it keeps its air and has the one slab again",
          _bd_carried, ((_br_replace(_bd_air, zone_temperatures=(22.0, 18.0), zone_slab_temperatures=(27.0, 18.0)),), ((21.0, 18.0), (27.0, 18.0))),
          ((None,), ((21.0, 19.0), None)), ((_br_start,), ((21.0, 19.0), None)))
_br_table("an interval gives the state the house's slab where one was fitted, and the groups' temperatures where it has groups",
          lambda params, base, slab: _br_zl.carry(params, base, slab),
          ((_br_floors, _bd_air, 25.0), {"slab_temperature": 25.0}), ((_br_floors, _bd_air, None), {}), ((_bd_house, None, None), {}),
          ((_bd_house, _bd_air, None), {"zone_temperatures": (21.0, 19.0), "zone_slab_temperatures": (26.0, 19.0)}))
_br_table("the groups' slabs read as the one slab there is; none without groups, without a state and before one is carried",
          _br_zl.house_slab_c, ((_bd_house, _bd_air), 26.0), ((_br_floors, _bd_air), None), ((_bd_house, None), None), ((_bd_house, _br_start), None))


# Why a group's ratio stands still.
_bd_told = {"groups": {"r": {"verdict": "separable"}, "t": {"verdict": "collinear", "collinear_with": "r"}}}


def _bd_held(calls=(1.0, 1.0, 1.0), read=(True, True, True), report=_bd_told, **group):
    params = _br_replace(_bd_three, zone_groups=(_bd_floor, _br_replace(_bd_hall, **group), _bd_attic))
    return _br_zl.held_back(params, calls, read, report)


_br_table("a group learns once its report says it separates; else it is held by the first cause: no sensor, unread, a neighbour unread, calling unknown",
          lambda case: _bd_held(**case),
          (({},), {"t": "collinear:r"}), (({"report": None},), {"r": "short_history:r", "t": "short_history:t"}),
          (({"sensor_entity": ""},), {"r": "no_sensor:r", "t": "collinear:r"}), (({"read": (True, False, True)},), {"r": "unread:r", "t": "collinear:r"}),
          (({"read": (False, True, True)},), {"t": "collinear:r"}), (({"read": (False, True, True), "adjacency": (("s", 0.1),)},), {"r": "neighbour_unread:s", "t": "collinear:r"}),
          (({"calls": (None, 1.0, 1.0)},), {"r": "calling_unknown:s", "t": "calling_unknown:s"}),
          (({"report": None, "emitter_share": 0.0},), {"t": "short_history:t"}))
_br_table("rooms are averaged where they have a value, and where none has one there is none",
          lambda *columns: [None if _br_math.isnan(v) else v for v in _br_zl._mean_of([_br_np.array(c) for c in columns]).tolist()],
          (([20.0, float("nan"), float("nan")], [22.0, 21.0, float("nan")]), [21.0, 21.0, None]))
_br_table("a group without a room's history says so, by what it has: rooms or none, a thermometer or none",
          lambda group: (lambda row: (row["verdict"], row["source"], row["pairs"], row["t"]))(_br_zl._group_row(None, group, [], {}, None)),
          ((_bd_hall,), ("no_history", "sensor_only", 0, None)), ((_br_rads,), ("no_rooms", "none", 0, None)))


# The store.
def _bd_read_back(ratios, samples):
    return tuple(_br_zl.stored_splits({"zone_loss_ratios": ratios, "zone_loss_samples": samples}, _bd_house.zone_groups)["r"])


_br_table("a group's split comes back from the store within its bounds; an unreadable one, or a count no fold could write, starts unlearned",
          _bd_read_back, (({"r": 1.4}, {"r": 7}), (1.4, 7)), (({"r": 9.0}, {"r": 7}), (3.0, 7)), (({"r": 1.4}, {}), (1.4, 0)), (({"r": 1.4}, {"r": 0}), (1.4, 0)),
          (({"r": 1.4}, {"r": 2**31}), (1.4, 2**31)), (({"r": 1.4}, {"r": 2**31 + 1}), (1.0, 0)), (({"r": 1.4}, {"r": -1}), (1.0, 0)),
          (({}, {"r": 7}), (1.0, 0)), ((None, {"r": 7}), (1.0, 0)), (({"r": 1.4}, [7]), (1.4, 0)), (({"r": "x"}, {"r": 7}), (1.0, 0)))
_bd_out = _br_const.CONF_OUTDOOR_TEMP_ENTITY


def _bd_swaps(outdoor="sensor.o", was=None, house=None):
    live = {"heat_loss_zone_entities": defaultdict(str, {_bd_out: "sensor.o"}), "zone_loss_entities": {"r": "sensor.r", "t": "sensor.t"}}
    return _br_zl.swapped({"heat_loss_zone_entities": {_bd_out: outdoor} if house is None else house,
                           "zone_loss_entities": {"r": "sensor.r", "t": "sensor.t"} if was is None else was}, live)[1]


_br_table("a group's ratio is void on another thermometer of its own or outdoors, and stands where the store does not say",
          lambda case: _bd_swaps(**case),
          (({},), []), (({"was": {"r": "sensor.old", "t": "sensor.t"}},), ["r"]), (({"outdoor": "sensor.old"},), ["r", "t"]),
          (({"was": "none"},), []), (({"house": "none"},), []))


# The groups as arrays, and the losses re-anchored.
_br_table("a zone's place is told from any other part of the plant's", _br_zg.is_zone_place, (("upper_zone",), True), (("lower_zone",), True),
          (("zone_r",), True), (("buffer",), False))
_br_table("the groups' arrays are read-only and hold a group's slab where it has one",
          lambda groups: (lambda a: (a.node(_br_np.array([1.0, 2.0]), _br_np.array([3.0, 4.0])).tolist(), a.c_air.flags.writeable, a.c_air.tolist()))(_br_zg.zone_arrays(groups)),
          ((_bd_house.zone_groups,), ([3.0, 2.0], False, [3.0, 2.0])))
_br_table("the losses are summed from the left, and none is none", lambda values: _br_zg._in_order(values), (([0.1, 0.2, 0.3],), 0.6000000000000001), (([],), 0.0))


def _bd_pair(stored, live, void=False, ratios=(1.0,)):
    got = _br_zg.zone_anchor_pair(stored, live, ratios, void=void, step=0.05)
    return None if got is None else [(_br_round(first), [_br_round(z) for z in zones]) for first, zones in got]


_br_table("losses are re-anchored zone by zone where a known zone moved against the first, as one house where only the total did, else not at all",
          _bd_pair, (((0.2, (0.1,)), (0.2, (0.1,))), None), (((0.2, (0.1,)), (0.25, (0.15,))), [(0.1, [0.1]), (0.1, [0.15])]),
          (((0.2, (0.1,)), (0.4, (0.2,))), [(0.2, [0.0]), (0.4, [0.0])]), (((0.2, (0.0,)), (0.2, (0.1,))), None),
          (((0.2, (0.0,)), (0.4, (0.1,))), [(0.2, [0.0]), (0.4, [0.0])]), (((0.2, (0.1,)), (0.2, (0.1,)), True), [(0.1, [0.1]), (0.1, [0.1])]),
          (((0.0, (0.0,)), (0.2, (0.1,))), None), (((0.1, (0.1,)), (0.3, (0.1,))), [(0.1, [0.0]), (0.3, [0.0])]),
          (((0.2, (0.1,)), (0.1, (0.0,))), [(0.2, [0.0]), (0.1, [0.0])]))


def _bd_anchored(then, now, scale=1.0, ratios=(1.0,), confidence=(1.0, (1.0,)), scales=(0.5, 2.0), bounds=(0.25, 4.0)):
    level, new, reset, voided = _br_zg.reanchor_zone_losses(then, now, scale, ratios, confidence, scale_bounds=scales, ratio_bounds=bounds)
    return _br_round(level), [_br_round(r) for r in new], reset, sorted(voided)


_bd_same = (0.1, (0.1,))
_br_table("a learned house keeps its total and each zone its own loss; a value at its bound stands, one past it is void and starts at 1",
          lambda case: _bd_anchored(**{"then": _bd_same, "now": _bd_same, **case}),
          (({},), (1.0, [1.0], False, [])), (({"now": (0.2, (0.2,))},), (0.5, [1.0], False, [])),
          (({"now": (0.4, (0.4,))},), (1.0, [0.25], True, [])), (({"now": (0.05, (0.05,))},), (2.0, [1.0], False, [])),
          (({"now": (0.1, (0.05,))},), (1.0, [2.0], False, [])), (({"now": (0.1, (0.025,))},), (1.0, [4.0], False, [])),
          (({"now": (0.1, (0.02,))},), (_br_round(0.2 / 0.12), [1.0], False, [0])), (({"now": (0.1, (0.4,))},), (1.0, [0.25], False, [])),
          (({"now": (0.1, (0.5,))},), (1.0, [1.0], True, [0])),
          (({"confidence": (0.0, (0.0,)), "now": (0.4, (0.4,)), "ratios": (1.5,)},), (1.0, [1.0], False, [])))


# The peak's soft sum, and the bracket its bisection starts in.
def _bd_peaks(rows, k):
    """A batch's soft sums, each beside the one-row sum of the same values."""
    values = _br_np.array(rows, dtype=float)
    got = _bd_tariff._smooth_topk_sum_batch(values, k, 0.05).tolist()
    return got == [_bd_tariff._smooth_topk_sum(row, k, 0.05) for row in values]


_bd_probes = [[3.0, 1.0, 2.0, 2.0 + 1e-4 * i, 0.5, 0.2] for i in range(5)]
_br_table("a batch of a gradient's rows sums its peaks to the one-row sum's own floats, for every count, tied, apart, and in rows of nothing",
          _bd_peaks, *(((rows, k), True) for rows in (_bd_probes, [[2.0] * 6, [2.0] * 6], [[3.0, 1.0, 0.0], [0.0, 0.0, 0.0], [9.0, 1.0, 1.0]]) for k in (1, 2, 3, 6)))


def _bd_bracket(rows, k):
    """Whether each row's root lies strictly inside the levels told, and which of the ends are told."""
    x = _br_np.array(rows, dtype=float)
    scale = 0.05 * x.max(axis=1)
    surplus = lambda level: _bd_tariff.row_sums(_bd_tariff._logistic_weights(x, level[:, None], scale[:, None])) - k
    below, above = _bd_tariff._checked_bracket(x[:1], k, scale, float(x[0].min()) - 1.0 - 40.0 * scale[0], float(x[0].max()) + 1.0 + 40.0 * scale[0], surplus)
    told = [(bool(_br_np.isfinite(b)), bool(_br_np.isfinite(a))) for b, a in zip(below, above)]
    held = all((not _br_np.isfinite(b) or surplus(_br_np.full(len(x), b))[i] > 0) and (not _br_np.isfinite(a) or surplus(_br_np.full(len(x), a))[i] < 0)
               for i, (b, a) in enumerate(zip(below, above)))
    return held, told


_br_table("a gradient's rows are told levels close round their roots; a row whose root lies elsewhere is told only the true side, and none at full width",
          _bd_bracket, ((_bd_probes[:2], 2), (True, [(True, True), (True, False)])), (([[3.0, 1.0, 2.0], [9.0, 8.0, 7.0]], 1), (True, [(True, True), (True, False)])),
          (([[3.0, 1.0, 2.0], [0.3, 0.1, 0.2]], 1), (True, [(True, True), (False, True)])), ((_bd_probes[:2], 6), (True, [(False, False)] * 2)))

R.section("Batch D: what the coordinator carries, learns and settles over one interval")

_bb_co = _br_co.HeatPumpOptimizerCoordinator
_bb_ns = SimpleNamespace
from plants import _bb_later

# One interval, closed and carried.
def _bb_closed(groups=False, floors=False, sensor=None, closed=True, spaced=True, opened=True):
    """What the learners get of an interval, the baseline left behind and how many replays it took."""
    replays = []
    span = _br_co.FabricInterval("opening", _br_min(-30), _br_min(0), 0.5, 1.0)

    async def replay(_coord, _interval, *_args):
        replays.append(1)
        return "replayed"

    coord = _bb_ns(_last_house_sample="opening" if opened else None, _last_house_sample_time=_br_min(-30), _thermal_model=None,
                   _current_weather=lambda: (0.0, 0.0), _ctx=_bb_ns(
                       _thermal_params=_bb_ns(nzone_active=groups, two_zone_enabled=floors), _current_state="now",
                       _config=_bb_ns(lower_floor_temp_entity=sensor)))

    def close():
        coord._last_house_sample = "now"
        return span if closed else None

    coord._close_fabric_interval = close
    with _BrSwap(_br_co, _space_interval=lambda *_args, **_kw: span if spaced else None, _replay_fabric=replay, _replay_interval=replay,
                 _interval_measured_heat_kw=lambda _coord: None, learner_room_unread=lambda _config: None,
                 opening_lower_interval=lambda interval, *_args: interval, carried_lower_zone=lambda now, _opening, end, _model: (now, end)), \
            _BrSwap(_br_co.zone_learning, watch_of=lambda *_args: _bb_ns(read=()), carried=lambda _params, now, end, _read: (now, end)):
        got = _br_at_noon(lambda: _br_co._closed_carrying_lower_zone(coord))
    return got if got is None else (got.dt_h, got.replayed), coord._last_house_sample, len(replays)


_br_table("a house of groups carries every interval's replay and hands it to the learners; a floor without a sensor is carried through a closed one",
          lambda case: _bb_closed(**case),
          (({"groups": True},), ((0.5, "replayed"), ("now", "replayed"), 1)), (({"groups": True, "closed": False},), (None, ("now", "replayed"), 1)),
          (({"groups": True, "closed": False, "spaced": False},), (None, ("now", None), 0)),
          (({"floors": True},), ((0.5, None), ("now", "replayed"), 1)), (({"floors": True, "closed": False},), (None, ("now", None), 0)),
          (({"floors": True, "sensor": "sensor.l"},), ((0.5, None), "now", 0)), (({"floors": True, "opened": False},), ((0.5, None), "now", 0)),
          (({},), ((0.5, None), "now", 0)))


def _bb_space_kw(metered, planned):
    """The power an interval counts for the rooms, 2 kW asked for half of it."""
    coord = _bb_ns(_pump_signals=_bb_ns(space_heat=None, mode_observed=None, electric_heat=_bb_ns(resistive_heat=False)), _measured_power=None,
                   _commanded_split=lambda: (2.0, 0.0), _accuracy=_bb_ns(draw=None), _immersion_active=False,
                   _ctx=_bb_ns(_thermal_params=_bb_ns(dhw_store=_bb_ns(capacity_kwh_per_c=None))))
    meter = _bb_ns(slab_space_split=lambda *_args: _bb_ns(space=2.0, dhw=0.0, served=0.5))
    with _BrSwap(_br_co, _longest_h=lambda _coord: 1.5), _BrSwap(_br_co.heat_energy, meter_of=lambda _coord: meter), \
            _BrSwap(_br_co.draw_range, space_draw_kw=lambda *_args, **_kw: metered):
        got = _br_at_noon(lambda: _br_co._space_interval(coord, "opening", _br_min(-30), planned=planned))
    return None if got is None else got.power


_br_table("an interval counts the metered draw where there is one, the plan's share only where one may stand in, else nothing",
          _bb_space_kw, ((1.5, True), 1.5), ((None, True), 1.0), ((1.5, False), 1.5), ((None, False), None))


def _bb_slab(params, lower=None):
    """The slab after half an hour that warms it to half a degree over the lower zone it opened at."""
    coord = _br_coord("bb_slab", _last_house_sample=_bd_air)
    coord._ctx = _br_replace(coord._ctx, _thermal_params=params)
    closed = None if lower is None else _bb_ns(state=_bb_ns(lower_floor_temperature=lower))

    async def replay(_coord, since, *_args):
        return _bb_ns(slab_temperature=since.state.lower_floor_temperature + since.dt_h)

    with _BrSwap(_br_co, _replay_interval=replay, _open_loop_plan_value=lambda *_args: "the plan's",
                 _space_interval=lambda _coord, opening, at: _br_co.FabricInterval(opening, at, _br_min(0), 0.5, 1.0)):
        return _br_at_noon(lambda: _br_co._propagated_slab(
            coord, _br_replace(_br_start, lower_floor_temperature=19.0), _br_min(-30), closed))


_br_table("the slab opens at the lower zone the closed interval did, at its own without one, and is the carried one in a house of groups",
          _bb_slab, ((_br_floors, 17.0), 17.5), ((_br_floors,), 19.5), ((_bd_house, 17.0), 26.0))


def _bb_fabric_replay(held):
    with _BrSwap(_br_co, _async_earn_heat_basis=_bb_later(None), _replay_interval=_bb_later("replayed")):
        return _br_at_noon(lambda: _br_co._replay_fabric(None, _bb_ns(replayed=held), None, "x"))


_br_table("a learner reads the replay the carry already made, and has one made only where there is none",
          _bb_fabric_replay, (("carried",), "carried"), ((None,), "replayed"))


# The house's own loss.
def _bb_residual(outdoor=0.0, params=_br_floors, read=(), air=21.5):
    """The residuals one interval of a house replayed to 21 °C told the window detector."""
    told = []
    began = _br_replace(_br_start, room_temperature=20.0, upper_floor_temperature=20.0, zone_temperatures=(20.0, 20.0), outdoor_temperature=outdoor)
    ended = lambda t: _br_replace(began, room_temperature=t, upper_floor_temperature=t, zone_temperatures=(t, 5.0))
    house = _bb_ns(_ctx=_bb_ns(_current_state=_br_replace(ended(air), room_temperature=99.0 if read else air), _thermal_params=params, _config=None),
                   _learning_frozen=lambda *_args, **_kw: None, _commanded_split=lambda: None,
                   _vent_cusum=_bb_ns(update=lambda _now, residual, _drivers: told.append(_br_round(residual))))
    span = _br_co.FabricInterval(began, _br_min(-30), _br_min(0), 0.5, 1.0)
    with _BrSwap(_br_co, learner_room_unread=lambda *_args: None, _space_evidence=lambda *_args, **_kw: None,
                 _replay_gate=lambda *_args: (None, True, None, False), _replay_fabric=_bb_later(ended(21.0))), \
            _BrSwap(_br_co.rooms, whole_since=lambda *_args: None), \
            _BrSwap(_br_co.zone_learning, watch_of=lambda *_args: _bb_ns(over=lambda *_span: ((), read))):
        return _br_at_noon(lambda: _bb_co._async_learn_house_heat_loss(house, span)), told


_br_table("the house's loss is read from six degrees over the outdoor air on, in the groups whose thermometers read, and not at all where none did",
          lambda case: _bb_residual(**case),
          (({},), (True, [0.5])), (({"outdoor": 14.0},), (True, [0.5])), (({"outdoor": 14.1},), (True, [])),
          (({"params": _bd_house, "read": (True, False)},), (True, [0.5])), (({"params": _bd_house, "read": (False, False)},), (True, [])))


def _bb_seeded(unsensed, params):
    """The state's fields one interval's learners give back."""
    house = _bb_ns(_last_house_sample_time=None, _last_house_sample=_bd_air, _async_learn_house_heat_loss=_bb_later(True), _cop_samples=0,
                   _learn_measured_cop=lambda _draw: None, _accuracy=_bb_ns(draw=None), _measured_cop=_bb_ns(refusal=None), effective_config=None,
                   _ctx=_bb_ns(_thermal_params=params))
    with _BrSwap(_br_co, _closed_carrying_lower_zone=_bb_later(None), _observe_hybrid_interval=_bb_later(None), _async_learn_splits=_bb_later(True),
                 _async_learn_heat_span=_bb_later(None), _propagated_slab=_bb_later(25.0)), \
            _BrSwap(_br_co.boost, persist_room_source=_bb_later(None)):
        return _br_at_noon(lambda: _bb_co._async_learn_interval(house, None, slab_unsensed=unsensed))


_br_table("an interval gives the state the slab nothing measures, and a house of groups its groups' temperatures",
          _bb_seeded, ((True, _br_floors), {"slab_temperature": 25.0}), ((False, _br_floors), {}),
          ((False, _bd_house), {"zone_temperatures": (21.0, 19.0), "zone_slab_temperatures": (26.0, 19.0)}))


# What voids a learned loss, and what moves it.
def _bb_reanchored(swapped, new):
    """Whether the stored loss changed, and what was put in force."""
    put = []
    house = _bb_ns(_heat_loss_anchors=lambda: {}, _splits={}, _void_heat_loss_learners=lambda *_args: swapped, _house_heat_loss_scale=1.0,
                   _house_heat_loss_samples=0, _apply_house_heat_loss_scale=put.append)
    with _BrSwap(_br_co.heat_energy, meter_of=lambda _coord: _bb_ns(restore_basis=lambda _basis: None)), \
            _BrSwap(_br_co, _apply_split=lambda _coord, zone, split: put.append((zone, split.ratio))), \
            _BrSwap(_br_co.zone_learning, swapped=lambda *_args: ([], []), reanchored=lambda *_args: new):
        return _br_co._reanchor_heat_loss(house, {}), put, house._house_heat_loss_samples


_br_table("a loss that needs no new anchor stays, changed only where a sensor was swapped; one that does is put in force with its groups'",
          _bb_reanchored, ((False, None), (False, [], 0)), ((True, None), (True, [], 0)),
          ((False, ((1.2, 7), {"r": _br_co.zone_learning.Split(1.4, 3)})), (True, [1.2, ("r", 1.4)], 7)))
_bb_house_loss, _bb_floor_loss = _br_const.HEAT_LOSS_LEARNERS


def _bb_voided(learners, groups):
    put = []
    house = _bb_ns(_apply_house_heat_loss_scale=put.append)
    with _BrSwap(_br_co, _apply_split=lambda _coord, zone, split: put.append((zone, split.ratio, split.samples)), reset_joint_gains_moments=lambda _coord: None):
        return _bb_co._void_heat_loss_learners(house, learners, groups, "a test"), put


_br_table("voiding a loss puts each one named back to 1 and says whether any was named",
          _bb_voided, (([], []), (False, [])), (([_bb_house_loss], []), (True, [1.0])), (([], ["r"]), (True, [("r", 1.0, 0)])),
          (([_bb_floor_loss], ["r"]), (True, [(_br_co.LOWER, 1.0, 0), ("r", 1.0, 0)])))


def _bb_reset(learners):
    asked = []
    house = _bb_ns(_thermal_learning_store=_bb_ns(async_wait_for_read=_bb_later(None)), _splits={_br_co.LOWER: None, "r": None},
                   _void_heat_loss_learners=lambda _learners, groups, _why: asked.append(groups), _async_save_thermal_learning=_bb_later(None))
    _br_at_noon(lambda: _bb_co.async_reset_heat_loss_learners(house, learners))
    return asked


_br_table("a reset of the zones' losses takes every group with it, and one of the house's alone takes none",
          _bb_reset, ((_br_const.HEAT_LOSS_LEARNERS,), [["r"]]), (([_bb_floor_loss],), [["r"]]), (([_bb_house_loss],), [[]]))
_br_table("the house loses its loss times the degrees it is over the outdoor air, and nothing where it is not",
          lambda room, outdoor: _bb_co._space_demand_kw(_bb_ns(_ctx=_bb_ns(
              _thermal_params=_bb_ns(house_heat_loss_base=0.25, house_heat_loss_scale=2.0), _current_state=_bb_ns(room_temperature=room, outdoor_temperature=outdoor)))),
          ((20.0, -10.0), 15.0), ((20.0, 20.0), 0.0), ((20.0, 25.0), 0.0))


# The supply against its curve.
def _bb_curve(mode, several):
    """The supply and the curve one interval compares."""
    pairs = []
    bias = _bb_ns(last_supply_c=36.0, observe=lambda *pair: pairs.append(pair), bias_k=0.0, samples=1)
    coord = _bb_ns(_flow_bias=bias, _accuracy=_bb_ns(draw=None), _COP_CURVE_SHARE=0.5, _learning_frozen=lambda *_args, **_kw: None, _thermal_model=None,
                   target_temperature=21.0, _ctx=_bb_ns(_thermal_params=_bb_ns(mixing_valve_mode=mode, several_zones=several),
                                                        _current_state=_bb_ns(outdoor_temperature=0.0), _config=None))
    with _BrSwap(_br_co, _cop_fold_blocked=lambda _coord: False, _store_admitted=lambda *_args: False, _space_evidence=lambda *_args, **_kw: None,
                 curve_supply_temp=lambda *_args: 35.0), _BrSwap(_br_co.draw_range, power_floor_kw=lambda *_args: 0.0), \
            _BrSwap(_br_co.heat_energy, meter_of=lambda _coord: _bb_ns(attribution=lambda _split: _bb_ns(space=1.0, dhw=0.0)), dhw_share=lambda _a: 0.0):
        _br_co._fold_flow_lift(coord, (1.0, 0.0))
    return pairs


_br_table("the supply teaches the curve except where a throttling valve stands before the only zone",
          _bb_curve, (("manual", False), []), (("manual", True), [(36.0, 35.0)]), (("none", False), [(36.0, 35.0)]), (("none", True), [(36.0, 35.0)]))


# The energy of one interval.
def _bb_energy(draw_kw):
    """The energy half an hour at ``draw_kw`` adds, and what of it is booked as metered."""
    booked = []
    coord = _br_coord("bb_energy", _schedule_ledger_save=lambda: None)
    before = coord._energy_totals["total_energy_kwh"]
    with _BrSwap(_br_co, book_metered=lambda _ledger, _part, metered, _fraction, _pending: booked.append(_br_round(metered.energy_kwh)) or {}):
        _br_at_noon(lambda: coord._accumulate_energy(_bb_ns(actual_power_kw=draw_kw), 0.5, {"when": _br_min(-30), "space_power": 1.0, "spot_price": 1.0}))
    return _br_round(coord._energy_totals["total_energy_kwh"] - before), sorted(set(booked))


_br_table("an interval's energy is counted and booked where the pump drew any, and one that drew nothing books no line",
          _bb_energy, ((2.0,), (1.0, [1.0])), ((0.0,), (0.0, [])), ((1e-6,), (5e-7, [5e-7])))

R.section("Batch D: what the coordinator prices, publishes and sends")


def _bb_coldest(zones, floors=(20.0, 19.0, 18.0)):
    """The coldest a plan gets: group s with an emitter, group q without."""
    plan = _bb_ns(zone_temps=zones, **dict(zip(("upper_temp_trajectory", "lower_temp_trajectory", "room_temp_trajectory"), ([t, 25.0] if t else [] for t in floors))))
    groups = [_bb_ns(group_id=name, emitter_share=share) for name, share in (("s", 0.5), ("q", 0.0)) if name in zones]
    return _br_co._sim_coldest(plan, _bb_ns(zone_groups=groups))


_br_table("the coldest a plan gets is read in the groups an emitter heats, or in the floors and the room",
          _bb_coldest, (({"s": [21.0, 20.5], "q": [15.0, 15.0]},), 20.5), (({},), 18.0), (({}, (None, None, None)), None))
_br_table("a fee from an entity is unknown while the entity says nothing, and nothing it says is a fee of its own",
          lambda mode, value, minutes: _br_co._current_grid_fee_value(
              _br_co.GridFeeSchedule(mode=mode, fixed=0.25), _R9F13_NOW, value, None if minutes is None else _br_min(minutes)),
          ((_br_co.MODE_ENTITY, None, None), None), ((_br_co.MODE_ENTITY, None, 30), None), ((_br_co.MODE_ENTITY, 0.0, None), 0.25),
          ((_br_co.MODE_ENTITY, 0.5, None), 0.75), ((_br_co.MODE_ENTITY, 0.5, 30), 0.75), (("rules", None, None), 0.25), (("rules", None, 30), 0.25))


def _bb_prices(fees):
    """Two steps' prices at 1 a kWh, the known ones marked, and their fees."""
    house = _bb_ns(_prices=[1], _known_prices_for=lambda steps: [1.0] * len(steps), _price_prior=lambda: None, _fee_series=lambda _steps: _br_np.array(fees))
    with _BrSwap(_br_co, log_held=lambda _owner, _key, active, *_args: active,
                 extend_price_series=lambda known, *_args: (_br_np.array(known), _br_np.ones(2), _br_np.zeros(2))):
        return [column.tolist() for column in _bb_co._price_series(house, 2, _R9F13_NOW, 0)]


_br_table("the planning prices carry the grid fee where one is active, and are the published ones without",
          _bb_prices, (([0.25, 0.5],), [[1.25, 1.5], [1.0, 1.0], [0.0, 0.0], [0.25, 0.5]]), (([],), [[1.0, 1.0], [1.0, 1.0], [0.0, 0.0], []]))


def _bb_fees(active):
    house = _bb_ns(_grid_fee_schedule=lambda: _bb_ns(active=active, fee_vector=lambda steps, value: _br_np.full(len(steps), value)), hass=None,
                   _ctx=_bb_ns(_config=None), _audit_grid_fee=lambda *_args: None)
    with _BrSwap(_br_co, _grid_fee_entity_value=lambda *_args: 0.5):
        return _bb_co._fee_series(house, [_br_min(0), _br_min(15)]).tolist()


_br_table("an active fee layer has a fee for every step, and one turned off has none", _bb_fees, ((True,), [0.5, 0.5]), ((False,), []))


def _bb_unsolved():
    """Whether a coordinator without a plan publishes the inert half of its payload."""
    coord = _br_coord("bb_unsolved", _optimization_result=None)
    data = _br_at_noon(coord._build_data_dict)
    inert = _br_co.published_plan.unsolved_payload(coord._current_action)
    return len(inert) > 0 and {key: data.get(key, "missing") for key in inert} == inert


_br_table("without a plan every key of a plan is published, each with nothing in it", _bb_unsolved, ((), True))


# What is sent.
def _bb_displace(asked):
    """The displacement sent where the command may go from -5 to 5 K."""
    sent = []

    async def publish(_hass, _entry, _config, displace, *_args, **_kw):
        sent.append(displace)

    house = _bb_ns(_ctx=_bb_ns(_config=_bb_ns(curve_learning_enabled=False)), _ecl110_displace_min=-5.0, _ecl110_displace_max=5.0, _current_action=None,
                   hass=None, entry=None, _mode="auto", _entry_released=False)
    with _BrSwap(_br_co.heat_curve, ecl110_legacy_payload=lambda *_args: {}, publish=publish):
        _br_at_noon(lambda: _bb_co.async_publish_ecl110_command(house, asked, True))
    return sent


_br_table("a curve displacement is sent within its configured limits, both included",
          _bb_displace, ((3.0,), [3]), ((5.0,), [5]), ((9.0,), [5]), ((-5.0,), [-5]), ((-9.0,), [-5]))
_br_table("a value is sent only where the restore is armed and its step still runs",
          lambda armed, running: _br_at_noon(lambda: _bb_co._arm_step(_bb_ns(_in_step=lambda: running), _br_answer(armed))),
          ((True, True), True), ((True, False), False), ((False, True), False), ((False, False), False))


def _bb_valve(kind, several):
    """The target the valve entity is told for a room at 21 °C, whose curve asks 35 °C."""
    told = []
    house = _bb_ns(
        _ctx=_bb_ns(_thermal_params=_bb_ns(mixing_valve_mode=_br_co.mixing_valve.MODE_SMART_WRITE, several_zones=several),
                    _config=_bb_ns(mixing_valve_write_entity="number.v", mixing_valve_write_target_kind=kind), _current_state=_bb_ns(outdoor_temperature=0.0)),
        _mode="auto", _current_action={"valve_target": 21.0}, _thermal_model=_bb_ns(flow_target_for_indoor=lambda *_args: 35.0), entry=None,
        hass=_bb_ns(states=_bb_ns(get=lambda _entity: None)),
        _valve_target=_bb_ns(command=lambda target, *_args: _br_answer(told.append(target) or True), problem=None, commanded_c=0.0))

    async def in_flight(_hass, _entry, _key, sending):
        return await sending

    with _BrSwap(_br_co, _space_let_go=lambda _coord: False, delivers_to=lambda _state: True, setpoint_grid=lambda *_args: None,
                 log_held=lambda _owner, _key, active, *_args: active), _BrSwap(_br_co.off_restore, in_flight=in_flight):
        _br_at_noon(lambda: _bb_co._command_valve_target(house))
    return told


_bb_flow = _br_co.mixing_valve.WRITE_TARGET_FLOW
_br_table("a valve that takes a room temperature is told one in any house, and one that takes a flow temperature only in a house of several zones",
          _bb_valve, (("indoor", False), [21.0]), (("indoor", True), [21.0]), ((_bb_flow, True), [35.0]), ((_bb_flow, False), []))
_br_table("a plan's age is the minutes since its solve, and there is none before the first",
          lambda minutes: _br_at_noon(lambda: _bb_co._plan_age_minutes(_bb_ns(_last_optimization=None if minutes is None else _br_min(-minutes)))),
          ((30,), 30.0), ((0,), 0.0), ((None,), None))
_br_table("the peak guard is held off by a zone under its floor or a cold tank, and not by one at it",
          lambda rails, tank: _br_at_noon(lambda: _bb_co._guard_floor_hold(_bb_ns(
              _floor_rails=lambda _now: rails, _ctx=_bb_ns(_current_state=_bb_ns(dhw_temperature=tank), _thermal_params=_bb_ns(
                  dhw_enabled=True, dhw_min_temp=45.0, dhw_store=_bb_ns(store_temp_for_tap=lambda tap: tap)))))),
          (([(20.0, 20.0)], 45.0), False), (([(21.0, 20.0), (19.9, 20.0)], 45.0), True), (([(21.0, 20.0)], 50.0), False), (([], 50.0), False),
          (([(21.0, 20.0)], 44.9), True))

R.section("D1-s1-02: the harness runs on_unload callbacks in Home Assistant's order")

# Home Assistant's order (``ConfigEntry._async_process_on_unload``): last
# registered first, a returned coroutine awaited -- the coordinator's own
# shutdown is one such coroutine -- and after a ConfigEntryNotReady or
# ConfigEntryAuthFailed setup as well as after an unload. A FIFO,
# fire-and-forget harness ran the shutdown once where Home Assistant runs it
# twice, and leaked a failed attempt's registrations into the next one.


def _ou_integration(order, fail=None):
    async def _awaited(tag):
        # Eagerly started: runs to its first suspension before the next
        # callback is popped, and the unload waits for its end. A timer, not
        # ``sleep(0)``: a step already queued would still run before
        # ``asyncio.run`` stops, so an unload that did not wait would pass.
        order.append(f"{tag} started")
        await _asyncio.sleep(0.01)
        order.append(f"{tag} done")

    async def setup_entry(hass, entry):
        for tag in ("first", "second", "third"):
            entry.async_on_unload(lambda tag=tag: order.append(tag))
        entry.async_on_unload(lambda: _awaited("coroutine"))
        if fail is not None:
            raise fail
        return True

    async def unload_entry(hass, entry):
        return True

    return SimpleNamespace(DOMAIN=_DOMAIN, async_setup_entry=setup_entry,
                           async_unload_entry=unload_entry)


#: upstream's order over the four registrations above
_OU_HA_ORDER = ["coroutine started", "third", "second", "first", "coroutine done"]
_ou_order: list = []
_ou_entry = FakeEntry(data=_LC_DATA)
_ou_hass = FakeHass()
_ou_integ = _ou_integration(_ou_order)
_asyncio.run(_ha_setup_entry(_ou_integ, _ou_hass, _ou_entry))
_asyncio.run(_ha_unload_entry(_ou_integ, _ou_hass, _ou_entry))
R.check(
    "the harness's unload runs on_unload callbacks last-registered first and "
    "awaits a returned coroutine, as Home Assistant does (D1-s1-02)",
    _ou_order == _OU_HA_ORDER
    and _ou_entry._on_unload == [],
    f"ran {_ou_order}, left {len(_ou_entry._on_unload)}",
)
for _ou_err, _ou_state in ((_OU_NotReady("not yet"), _OU_State.SETUP_RETRY),
                           (_OU_AuthFailed("token"), _OU_State.SETUP_ERROR)):
    _ou_order = []
    _ou_entry = FakeEntry(data=_LC_DATA)
    _ou_raised = None
    try:
        _asyncio.run(_ha_setup_entry(_ou_integration(_ou_order, _ou_err), FakeHass(), _ou_entry))
    except type(_ou_err) as _err:
        _ou_raised = _err
    R.check(
        f"a setup raising {type(_ou_err).__name__} through the harness runs the "
        "attempt's on_unload callbacks, re-raises and leaves the entry "
        f"{_ou_state.name}, as Home Assistant does (D1-s1-02)",
        _ou_raised is _ou_err
        and _ou_order == _OU_HA_ORDER
        and _ou_entry._on_unload == [] and _ou_entry.state == _ou_state,
        f"raised {_ou_raised!r}, ran {_ou_order}, left {len(_ou_entry._on_unload)}, "
        f"state {_ou_entry.state}",
    )

R.section("#4489: price reply covering no step at now fails instead of replacing held prices")
from datetime import datetime as _dt_489, timedelta as _td_489
from homeassistant.util import dt as _dtu_489
from harness import FakeState as _FakeState_489, UTC as _UTC_489
from heatpump_optimizer import const as _const_489, coordinator as _cm_489

_now_489 = _dt_489(2026, 12, 10, 12, 7, tzinfo=_UTC_489)
_day0_489 = _now_489.replace(hour=0, minute=0, second=0, microsecond=0)
_today_489 = [
    {"start": (_day0_489 + _td_489(hours=h)).isoformat(), "value": 1.0 + 0.1 * h}
    for h in range(24)
]
_stale_489 = [
    {"start": (_day0_489 - _td_489(hours=26) + _td_489(hours=h)).isoformat(), "value": 2.0}
    for h in range(24)
]
_h_489 = FakeHass()
_h_489.states.set("sensor.indoor", _FakeState_489("21.0", last_updated=_now_489))
_h_489.states.set("sensor.price", _FakeState_489("1.0", last_updated=_now_489, unit="SEK/kWh", attributes={
    "raw_today": _today_489, "unit_of_measurement": "SEK/kWh"
}))
_c_489 = _cm_489.HeatPumpOptimizerCoordinator(_h_489, FakeEntry(data={
    _const_489.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    _const_489.CONF_PRICE_SOURCE: _const_489.PRICE_SOURCE_ENTITY,
    _const_489.CONF_PRICE_ENTITY: "sensor.price",
}))
_dtu_489.freeze(_now_489)
try:
    _asyncio.run(_c_489._fetch_tibber_prices())
    _held_489 = len(_c_489._prices)
    _h_489.states.set("sensor.price", _FakeState_489("2.0", last_updated=_now_489, unit="SEK/kWh", attributes={
        "raw_today": _stale_489, "unit_of_measurement": "SEK/kWh"
    }))
    _asyncio.run(_c_489._fetch_tibber_prices())
    _after_stale_489 = (len(_c_489._prices), _c_489._tibber_outage_cycles,
                        any(i[1] == "price_feed_stale" for i in _h_489.issues))
    _dtu_489.freeze(_now_489 + _td_489(days=2))
    _raised_489 = False
    try:
        _asyncio.run(_c_489._fetch_tibber_prices())
    except _cm_489.UpdateFailed:
        _raised_489 = True
    _issue_489 = any(i[1] == "price_feed_stale" for i in _h_489.issues)
finally:
    _dtu_489.freeze(None)
R.check(
    "stale price reply is rejected, bridges when covered, and raises when uncovered (#4489)",
    _held_489 == 24
    and _after_stale_489 == (24, 1, True)
    and _raised_489
    and _issue_489,
    f"held={_held_489} after_stale={_after_stale_489} raised={_raised_489} issue={_issue_489}",
)

R.section("#4663: live peak guard, _power_headroom, and peak_threshold_kw respect today_peak")
from types import SimpleNamespace as _NS_4663
from unittest.mock import patch as _patch_4663
from zoneinfo import ZoneInfo as _ZI_4663

_tz_4663 = _ZI_4663("Europe/Stockholm")
_today_4663 = _dt_489(2026, 1, 14, 0, 0, tzinfo=_tz_4663)
_now_4663 = _today_4663.replace(hour=12, minute=10)
_tmr_4663 = _dt_489(2026, 1, 15, 12, 10, tzinfo=_tz_4663)

def _mk_coord_4663(distinct_days: bool, when: _dt_489):
    h = FakeHass()
    h.states.set("sensor.indoor", _FakeState_489("21.0", last_updated=when))
    c = _cm_489.HeatPumpOptimizerCoordinator(h, FakeEntry(data={
        _const_489.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        _const_489.CONF_PEAK_TARIFF_ENABLED: True,
        _const_489.CONF_PEAK_TARIFF_PRICE: 60.0,
        _const_489.CONF_PEAK_TARIFF_COUNT: 3,
        _const_489.CONF_PEAK_TARIFF_WINDOW: 60,
        _const_489.CONF_PEAK_TARIFF_DISTINCT_DAYS: distinct_days,
        _const_489.CONF_PEAK_GUARD_MARGIN_KW: 0.0,
        _const_489.CONF_ECL110_COMMAND_TOPIC: "test/displace",
    }))
    ct = c._capacity_tariff()
    for d, kw in ((3, 5.0), (5, 4.5), (8, 4.0)):
        t0 = _dt_489(2026, 1, d, 9, 0, tzinfo=_tz_4663)
        for m in range(0, 61, 5):
            c._peak_tracker.observe(t0 + _td_489(minutes=m), kw if m < 60 else 0.5, ct)
    for m in range(0, 6 * 60, 5):
        c._peak_tracker.observe(
            _today_4663.replace(hour=6) + _td_489(minutes=m),
            6.0 if m < 60 else 1.0,
            ct,
        )
    c._measured_house_power = 5.0
    c._ctx._current_state.room_temperature = 22.0
    c._ctx._current_state.upper_floor_temperature = 22.0
    c._spawn = lambda coro: coro.close()
    return c

def _feed_guard_4663(c, kw: str, start: _dt_489) -> bool:
    for i in range(2):
        ts = start + _td_489(seconds=15 * i)
        _dtu_489.freeze(ts)
        c._on_power_event(_NS_4663(data={"new_state": _FakeState_489(kw, unit="kW", last_updated=ts)}))
    _dtu_489.freeze(start)
    return c._peak_guard.suppressing

_dtu_489.freeze(_now_4663)
try:
    _c_d1 = _mk_coord_4663(True, _now_4663)
    _attr_d1 = _c_d1._grid_view()["peak_threshold_kw"]
    _hr_d1 = _c_d1._power_headroom()
    _sup_52_d1 = _feed_guard_4663(_c_d1, "5.2", _now_4663)

    _c_d1_hi = _mk_coord_4663(True, _now_4663)
    _sup_65_d1 = _feed_guard_4663(_c_d1_hi, "6.5", _now_4663)

    # Null control 1: distinct_days=False stays at k-th peak (4.5 kW).
    _c_d0 = _mk_coord_4663(False, _now_4663)
    _attr_d0 = _c_d0._grid_view()["peak_threshold_kw"]
    _hr_d0 = _c_d0._power_headroom()
    _sup_52_d0 = _feed_guard_4663(_c_d0, "5.2", _now_4663)

    # Null control 2: distinct_days=True on tomorrow (no peak yet) stays at 4.5 kW.
    _dtu_489.freeze(_tmr_4663)
    _c_tmr = _mk_coord_4663(True, _tmr_4663)
    _attr_tmr = _c_tmr._grid_view()["peak_threshold_kw"]
    _hr_tmr = _c_tmr._power_headroom()
finally:
    _dtu_489.freeze(None)
R.check(
    "live guard, headroom, and peak_threshold_kw use 6.0 kW today and 4.5 kW otherwise (#4663)",
    _attr_d1 == 6.0
    and _hr_d1.get("limit_kw") == 6.0
    and _hr_d1.get("headroom_kw") == 1.0
    and not _sup_52_d1
    and _sup_65_d1
    and _attr_d0 == 4.5
    and _hr_d0.get("limit_kw") == 4.5
    and _sup_52_d0
    and _attr_tmr == 4.5
    and _hr_tmr.get("limit_kw") == 4.5,
    f"d1=({_attr_d1}, {_hr_d1}, {_sup_52_d1}, {_sup_65_d1}) d0=({_attr_d0}, {_hr_d0}, {_sup_52_d0}) tmr=({_attr_tmr}, {_hr_tmr})",
)

R.section("#4502: coordinator._fetch_tibber_prices forwards instance currency")
_h_vnd_e = FakeHass()
_h_vnd_e.config.currency = "VND"
_h_vnd_e.states.set("sensor.indoor", _FakeState_489("21.0", last_updated=_now_489))
_h_vnd_e.states.set("sensor.price", _FakeState_489("2500", last_updated=_now_489, attributes={
    "raw_today": [{"start": (_day0_489 + _td_489(hours=h)).isoformat(), "value": 2500.0} for h in range(24)],
}))
_c_vnd_e = _cm_489.HeatPumpOptimizerCoordinator(_h_vnd_e, FakeEntry(data={
    _const_489.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    _const_489.CONF_PRICE_SOURCE: _const_489.PRICE_SOURCE_ENTITY,
    _const_489.CONF_PRICE_ENTITY: "sensor.price",
}))
_h_vnd_t = FakeHass()
_h_vnd_t.config.currency = "VND"
_h_vnd_t.states.set("sensor.indoor", _FakeState_489("21.0", last_updated=_now_489))
_c_vnd_t = _cm_489.HeatPumpOptimizerCoordinator(_h_vnd_t, FakeEntry(data={
    _const_489.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    _const_489.CONF_TIBBER_TOKEN: "tok",
}))
class _VndResp_4502:
    status = 200
    async def __aenter__(self):
        return self
    async def __aexit__(self, *_a):
        return False
    async def json(self):
        return {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [
            {"startsAt": (_day0_489 + _td_489(hours=h)).isoformat(), "total": 2500.0 + h}
            for h in range(24)
        ]}}}]}}}
class _VndSess_4502:
    def post(self, *_a, **_kw):
        return _VndResp_4502()
import logging as _log_4502  # noqa: E402
class _Cap_4502(_log_4502.Handler):
    def __init__(self):
        super().__init__(level=_log_4502.INFO)
        self.records = []
    def emit(self, record):
        self.records.append((record.levelno, record.getMessage()))
_cap_4502 = _Cap_4502()
_lg_4502 = _log_4502.getLogger("heatpump_optimizer.log_latch")
_prev_lvl_4502 = _lg_4502.level
_lg_4502.addHandler(_cap_4502)
_lg_4502.setLevel(_log_4502.INFO)
_dtu_489.freeze(_now_489)
try:
    _asyncio.run(_c_vnd_e._fetch_tibber_prices())
    with _patch_4663.object(_cm_489, "async_get_clientsession", return_value=_VndSess_4502()):
        _asyncio.run(_c_vnd_t._fetch_tibber_prices())
    _clean_warns_4502 = [m for lvl, m in _cap_4502.records if lvl == _log_4502.WARNING]
    _cap_4502.records.clear()
    _pm_4502 = _cm_489.pull_prices.__globals__["_keep_plausible_rows"]
    _bad_4502 = [{"total": 1e300, "starts_at": _day0_489.isoformat()}]
    _good_4502 = [{"total": 1.5, "starts_at": _day0_489.isoformat()}]
    _pm_4502(_bad_4502, 1000.0, owner=_c_vnd_t.entry)
    _pm_4502(_bad_4502, 1000.0, owner=_c_vnd_t.entry)
    _pm_4502(_good_4502, 1000.0, owner=_c_vnd_t.entry)
    _pm_4502(_bad_4502, 1000.0, owner=_c_vnd_t.entry)
    _latch_lvls_4502 = [lvl for lvl, _ in _cap_4502.records]
finally:
    _lg_4502.setLevel(_prev_lvl_4502)
    _lg_4502.removeHandler(_cap_4502)
    _dtu_489.freeze(None)
R.check(
    "VND coordinator keeps unitless entity and Tibber prices above 1000 and latches dropped-row warnings (#4502)",
    len(_c_vnd_e._prices) == 24 and _c_vnd_e._prices[0]["total"] == 2500.0
    and len(_c_vnd_t._prices) == 24 and _c_vnd_t._prices[0]["total"] == 2500.0
    and not _clean_warns_4502
    and _latch_lvls_4502 == [_log_4502.WARNING, _log_4502.INFO, _log_4502.WARNING],
    f"ent={len(_c_vnd_e._prices)} tib={len(_c_vnd_t._prices)} clean_warns={_clean_warns_4502!r} lvls={_latch_lvls_4502!r}",
)

R.section("#4398: a cycle that fails in its reads still hands back a stale plan's writes (coordinator, off_restore)")
# The update-failure hold (``_fail_update_held``) and the price latch both
# raise inside ``_async_read_inputs``, before ``_apply_action``. The stale half
# of ``off_restore.async_cycle`` must still run: otherwise a plan gone stale
# under the outage keeps its last writes until a cycle succeeds. The plant is
# tests/plants.py's R11-SEAM-actuation-release one; its drive leaves the supply off.
from homeassistant.helpers.update_coordinator import UpdateFailed as _fh_update_failed  # noqa: E402
from heatpump_optimizer import coordinator as _fh_coordinator  # noqa: E402

_fh_restore = _fh_coordinator.off_restore


async def _fh_scn(raiser, *, fresh=False, released=False):
    """(supply before, stale, raised class, calls, the four entities after) for one failing cycle."""
    hass = _r11ar_hass()
    entry = FakeEntry(data=_r11ar_config(), entry_id=f"fh4398_{next(_R11AR_IDS)}")
    c = _r11ar_coord(hass, entry)
    await _r11ar_drive(c)
    supply_before = hass.states.get("switch.hp").state
    now = _R11AR_T0 + timedelta(minutes=61)
    _fh_dt.freeze(now)
    try:
        c._last_optimization = now - (timedelta(minutes=5) if fresh else timedelta(hours=10))
        c._entry_released = released
        stale = c._plan_is_stale()

        async def _reads_fail():
            raise raiser

        c._async_read_inputs = _reads_fail
        raised = None
        try:
            await c._async_update_data()
        except Exception as err:  # noqa: BLE001 -- the class is the measurement
            raised = type(err).__name__
        calls = _r11ar_settle(hass)
    finally:
        _fh_dt.freeze(None)
    return supply_before, stale, raised, calls, {e: hass.states.get(e).state for e in _R11AR_FOUR}


def _fh_run(*args, **kw):
    try:
        return _asyncio.run(_fh_scn(*args, **kw))
    except Exception as err:  # noqa: BLE001 -- a raise fails each check by name
        return err


def _fh_handed_back(r):
    return (not isinstance(r, BaseException) and r[0] == "off" and r[1] is True and r[2] == "UpdateFailed"
            and r[4]["switch.hp"] == "on" and r[4]["number.freq"] == "70" and r[4]["number.valve"] == "22"
            and all(_r11ar_n(r[3], e) == 1 for e in ("switch.hp", "number.freq", "number.valve")))


def _fh_untouched(r, stale):
    return (not isinstance(r, BaseException) and r[1] is stale and r[2] == "UpdateFailed"
            and r[4]["switch.hp"] == "off" and all(_r11ar_n(r[3], e) == 0 for e in _R11AR_FOUR))


_fh_upd = _fh_run(RuntimeError("injected read failure"))
_fh_price = _fh_run(_fh_update_failed("Price entity is empty"))
_fh_fresh = _fh_run(RuntimeError("injected read failure"), fresh=True)
_fh_rel = _fh_run(RuntimeError("injected read failure"), released=True)
R.check(
    "#4398 (D16-k1-1): a cycle failing in its reads under the update-failure hold, the plan stale, returns the "
    "supply switch to on and the frequency and valve to their pre-write readings 70 and 22, one write each",
    _fh_handed_back(_fh_upd), f"{_fh_upd!r}",
)
R.check(
    "#4398 (D16-k3-1): a cycle failing in its reads with UpdateFailed (the price latch), the plan stale, hands "
    "back the same three writes",
    _fh_handed_back(_fh_price), f"{_fh_price!r}",
)
R.check(
    "#4398 null control: the same failing cycle on a fresh plan (solved five minutes ago) writes nothing to the "
    "four entities and the supply stays off",
    _fh_untouched(_fh_fresh, False), f"{_fh_fresh!r}",
)
R.check(
    "#4398 null control: the same failing cycle, the plan stale, on an entry already released (a reload or "
    "unload mid-cycle) writes nothing to the four entities: the instance that replaced it owns them",
    _fh_untouched(_fh_rel, True), f"{_fh_rel!r}",
)


async def _fh_count_scn(overlay_raises):
    """How many times one cycle whose reads succeed runs the hand-back, and what it raised."""
    hass = _r11ar_hass()
    c = _r11ar_coord(hass, FakeEntry(data=_r11ar_config(), entry_id=f"fh4398n_{next(_R11AR_IDS)}"))
    await _r11ar_drive(c)
    now = _R11AR_T0 + timedelta(minutes=61)
    c._last_optimization = now - timedelta(hours=10)
    seen, real = [], _fh_restore.async_cycle

    async def _count(*args, **kw):
        seen.append(1)
        return await real(*args, **kw)

    async def _reads_ok():
        return None

    def _raise():
        raise RuntimeError("injected overlay failure")

    c._async_read_inputs = _reads_ok
    if overlay_raises:
        c._overlay_boost = _raise
    _fh_dt.freeze(now)
    _fh_restore.async_cycle = _count
    raised = None
    try:
        await c._async_update_data()
    except Exception as err:  # noqa: BLE001 -- the class is the measurement
        raised = type(err).__name__
    finally:
        _fh_restore.async_cycle = real
        _fh_dt.freeze(None)
    return len(seen), raised


_fh_once = [_asyncio.run(_fh_count_scn(raises)) for raises in (False, True)]
R.check(
    "#4398: a cycle runs the hand-back exactly once, from its actuation where that ran and from the finally "
    "where the plan overlay raised before it",
    _fh_once == [(1, None), (1, "UpdateFailed")], f"{_fh_once!r}",
)


async def _fh_answer_scn(fresh):
    """What the hand-back answers after a driven cycle."""
    hass = _r11ar_hass()
    c = _r11ar_coord(hass, FakeEntry(data=_r11ar_config(), entry_id=f"fh4398a_{next(_R11AR_IDS)}"))
    await _r11ar_drive(c)
    now = _R11AR_T0 + timedelta(minutes=61)
    _fh_dt.freeze(now)
    try:
        c._last_optimization = now - (timedelta(minutes=5) if fresh else timedelta(hours=10))
        return await _fh_coordinator._async_hand_back(c)
    finally:
        _fh_dt.freeze(None)


_fh_answers = [_asyncio.run(_fh_answer_scn(fresh)) for fresh in (False, True)]
R.check(
    "#4398: the hand-back answers True on a stale plan, which is what stops _apply_action writing it; null "
    "control: False on a fresh one",
    _fh_answers == [True, False], f"{_fh_answers!r}",
)


async def _fh_order_scn():
    """Each step of a failing cycle's finally, with whether the refresh handle is still this task there."""
    hass = _r11ar_hass()
    c = _r11ar_coord(hass, FakeEntry(data=_r11ar_config(), entry_id=f"fh4398o_{next(_R11AR_IDS)}"))
    await _r11ar_drive(c)
    now = _R11AR_T0 + timedelta(minutes=61)
    c._last_optimization = now - timedelta(hours=10)
    seen, follower, gate = [], c._legionella.follower, _fh_coordinator.solve_gate
    real_back, real_follow, real_trail = _fh_restore.async_cycle, follower.async_follow_missed, gate.take_trailing

    def _note(step):
        seen.append((step, c._refresh_task is _asyncio.current_task()))

    async def _back(*args, **kw):
        _note("hand-back")
        await _asyncio.sleep(0)
        return await real_back(*args, **kw)

    async def _follow(*args, **kw):
        _note("follower")
        return await real_follow(*args, **kw)

    def _trail(*args, **kw):
        _note("take_trailing")
        return real_trail(*args, **kw)

    async def _reads_fail():
        raise RuntimeError("injected read failure")

    c._async_read_inputs = _reads_fail
    follower.async_follow_missed = _follow
    _fh_dt.freeze(now)
    _fh_restore.async_cycle, gate.take_trailing = _back, _trail
    try:
        await c._async_update_data()
    except _fh_update_failed:
        seen.append(("raised", c._refresh_task is not None))
    finally:
        _fh_restore.async_cycle, gate.take_trailing = real_back, real_trail
        _fh_dt.freeze(None)
    return seen


_fh_order = _asyncio.run(_fh_order_scn())
R.check(
    "#4398 with #4548: a failing cycle hands back, then follows the disinfection, both with its refresh handle "
    "still set, and clears it before take_trailing",
    _fh_order == [("hand-back", True), ("follower", True), ("take_trailing", False), ("raised", False)],
    f"{_fh_order!r}",
)

R.section("#4492: an unavailable weather entity at the first fetch fabricates nothing")
# D1-k2-13. Home Assistant refuses weather.get_forecasts with a
# HomeAssistantError while the weather entity is unavailable (boot, reload,
# outage). With no forecast held, the fetch fabricated 48 constant rows from
# that state, which has no temperature attribute, so every row was an invented
# 5.0 C that replaced _weather_series's no-forecast path, the measured outdoor
# temperature, for the whole horizon. Driven through the production fetch and
# series. Null control: an available entity at -8.0 C under the same refusal
# still fabricates its constant trajectory, stale from birth.
from homeassistant.exceptions import HomeAssistantError as _FF_HAError  # noqa: E402
from harness import FakeState as _FF_State  # noqa: E402
from datetime import datetime, timezone as _ff_tz  # noqa: E402
from heatpump_optimizer import const as _ff_const  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _FF_Coord  # noqa: E402

_FF_WX = "weather.home"


def _ff_first_fetch(weather_state):
    """A coordinator whose first forecast fetch is refused, thermometer at -15 C."""
    async def _refused(domain, service, data=None, **kwargs):
        raise _FF_HAError("Service call requested response data but did not match any entities")

    coord = _FF_Coord(FakeHass(), FakeEntry(data={_ff_const.CONF_WEATHER_ENTITY: _FF_WX}))
    coord.hass.services.async_call = _refused
    coord.hass.states.set(_FF_WX, weather_state)
    _asyncio.run(coord._fetch_weather_forecast())
    coord._ctx._current_state.outdoor_temperature = -15.0
    return coord, list(coord._weather_series(8, datetime.now(), 0)[0])


_ff_unav, _ff_unav_series = _ff_first_fetch(_FF_State("unavailable"))
R.check(
    "an unavailable weather entity at the first fetch fabricates nothing: the "
    "solve plans on the measured outdoor temperature, marked stale (#4492)",
    not _ff_unav._weather_forecast and not _ff_unav._solar_radiation_forecast
    and _ff_unav._weather_stale_since is not None and _ff_unav_series == [-15.0] * 8,
    f"entries {len(_ff_unav._weather_forecast)}, series {_ff_unav_series}",
)
_ff_live, _ff_live_series = _ff_first_fetch(
    _FF_State("cloudy", attributes={"temperature": -8.0, "temperature_unit": "°C"}))
R.check(
    "null control: an entity with a temperature still fabricates its constant "
    "trajectory under the same refusal, stale from birth (#4492)",
    len(_ff_live._weather_forecast) == 48 and _ff_live._solar_radiation_forecast == [0.0] * 48
    and _ff_live._weather_stale_since is not None and set(_ff_live_series) == {-8.0},
    f"entries {len(_ff_live._weather_forecast)}, series {_ff_live_series}",
)

R.section("#4446: no-forecast solar sensor supplies only step 0, never night steps")
_s0_coord = _FF_Coord(FakeHass(), FakeEntry(data={
    _ff_const.CONF_WEATHER_ENTITY: _FF_WX,
    _ff_const.CONF_SOLAR_RADIATION_ENTITY: "sensor.ghi",
}))
_s0_coord._ctx._current_state.solar_radiation = 600.0
_s0_coord._solar_radiation = 600.0
_s0_t0 = datetime(2026, 6, 1, 12, 0, tzinfo=_ff_tz.utc)
_s0_none = list(_s0_coord._weather_series(8, _s0_t0, 0)[3])
_s0_empty = list(_s0_coord._weather_series(0, _s0_t0, 0)[3])
R.check(
    "without a forecast, the pyranometer fills step 0 only and later steps carry 0.0 (#4446)",
    _s0_none == [600.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0] and _s0_empty == [],
    f"series {_s0_none!r}, empty {_s0_empty!r}",
)
# Null controls: forecast present ignores live sensor across later steps; sensor unset stays 0.0.
_s0_coord._weather_forecast = [
    {"datetime": (_s0_t0.replace(hour=12 + i)).isoformat(), "temperature": 15.0}
    for i in range(4)
]
_s0_coord._solar_radiation_forecast = [120.0, 0.0, 0.0, 0.0]
_s0_fc = list(_s0_coord._weather_series(8, _s0_t0, 0)[3])
_s0_unset = _FF_Coord(FakeHass(), FakeEntry(data={_ff_const.CONF_WEATHER_ENTITY: _FF_WX}))
_s0_unset_ser = list(_s0_unset._weather_series(4, _s0_t0, 0)[3])
R.check(
    "null controls: forecast present keeps forecast solar and unset sensor stays 0.0 (#4446)",
    _s0_fc[0] == 120.0 and _s0_fc[4:] == [0.0, 0.0, 0.0, 0.0] and _s0_unset_ser == [0.0, 0.0, 0.0, 0.0],
    f"forecast {_s0_fc!r}, unset {_s0_unset_ser!r}",
)

R.section("R12: the coordinator books what each stretch cost")
from plants import _ms_at, _ms_close, _ms_coord, _ms_hourly, _ms_line, _ms_mean, _ms_pending, _ms_settle, _ms_t  # noqa: E402
_ms_c = _ms_settle(_ms_pending(_ms_t, _ms_hourly), 0.5)
R.check(
    "spot, fee and total cost follow the price step",
    _ms_close(_ms_line(_ms_c, "spot")["sek"], _ms_mean) and _ms_close(_ms_line(_ms_c, "grid_fee")["sek"], 0.2)
    and _ms_close(_ms_c._energy_totals["total_cost"], _ms_mean + 0.2),
    repr((_ms_line(_ms_c, "spot"), _ms_c._energy_totals)),
)
_ms_c = _ms_settle(_ms_pending(_ms_at(1, 31, 23, 52), [(_ms_at(1, 31, 23, 52), 1.0, 0.2, None),
                                                       (_ms_at(2, 1, 0), 2.0, 0.2, None)]), 0.5)
_ms_jan = _ms_c._month_reports.get("2026-01", {}).get("lines", {}).get("spot", {})
R.check(
    "a month boundary books each month its own kWh and price, the closed receipt holding its part",
    _ms_close(_ms_line(_ms_c, "spot")["kwh"], 16 / 60) and _ms_close(_ms_line(_ms_c, "spot", "2026-02")["sek"], 2 * 44 / 60)
    and _ms_jan.get("kwh") == round(16 / 60, 3),
    repr((_ms_jan, _ms_c._ledger.months)),
)
for _ms_spot, _ms_paid, _ms_what in (
        (1.0, 1.0, "a price known at capture is what the interval pays, whatever is quoted at settlement"),
        (None, 4.0, "null control: the same interval without a price at capture pays that quote")):
    _ms_c = _ms_coord()
    _ms_c._prices = [{"total": 4.0, "starts_at": _ms_at(1, 10, hour).isoformat()} for hour in (10, 11)]
    _ms_settle(_ms_pending(_ms_t, [(_ms_t, _ms_spot, 0.0, None)]), 0.5, coord=_ms_c)
    R.check(_ms_what, _ms_close(_ms_line(_ms_c, "spot")["sek"], _ms_paid), repr(_ms_line(_ms_c, "spot")))
_ms_c = _ms_coord()
_ms_c._prices = [{"total": 4.0, "starts_at": _ms_at(1, 10, 11).isoformat()}]
_ms_settle(_ms_pending(_ms_t, [(_ms_t, 1.0, 0.0, None), (_ms_at(1, 10, 11), None, 0.0, None)]), 0.5, coord=_ms_c)
R.check(
    "a price unpublished at capture is read at settlement",
    _ms_close(_ms_line(_ms_c, "spot")["sek"], 1.0 / 3 + 4.0 * 2 / 3),
    repr(_ms_line(_ms_c, "spot")),
)
_ms_c = _ms_settle(_ms_pending(_ms_t, [(_ms_t, None, 0.2, None)]), 0.5)
R.check(
    "an interval still unpriced takes its kWh and no cost",
    _ms_c._energy_totals["total_energy_kwh"] == 1.0 and _ms_c._energy_totals["total_cost"] == 0.0
    and _ms_line(_ms_c, "spot")["kwh"] == 0.0,
)

_ms_flat = [(_ms_t, 0.3, 0.1, None), (_ms_at(1, 10, 11), 0.3, 0.1, None)]
_ms_a = _ms_settle(_ms_pending(_ms_t, _ms_flat, baseline_kw=1.7, pv_surplus_kw=None), 0.3137, kw=1.9)
_ms_b = _ms_settle(_ms_pending(_ms_t, spot_price=0.3, grid_fee=0.1, baseline_kw=1.7), 0.3137, kw=1.9)
R.check(
    "null control: no PV and a constant price book bit for bit what one price does",
    _ms_a._ledger.months == _ms_b._ledger.months and _ms_a._energy_totals == _ms_b._energy_totals
    and _ms_a._energy_totals["total_cost"] == 1.9 * 0.3137 * (0.3 + 0.1),
    repr(_ms_a._energy_totals),
)

R.section("R12: each quarter is covered by its own surplus, never by their average")


def _ms_surplus_rows(surpluses, first=0):
    return [(_ms_at(1, 10, 10, 15 * (first + i)), 1.0 + first + i, 0.2, None, s) for i, s in enumerate(surpluses)]


def _ms_quarters(groups):
    coord = _ms_coord()
    for rows, hours in groups:
        _ms_settle(_ms_pending(rows[0][0], rows, baseline_kw=2.0, pv_export_price=0.5), hours, coord=coord)
    return {name: (round(v["kwh"], 9), round(v["sek"], 9))
            for name, v in coord._ledger.months["2026-01"]["lines"].items()}


_ms_steps = (0.0, 1.0, 2.0, 3.0)
_ms_whole = _ms_quarters([(_ms_surplus_rows(_ms_steps), 1.0)])
_ms_four = _ms_quarters([(_ms_surplus_rows([s], i), 0.25) for i, s in enumerate(_ms_steps)])
R.check(
    "one hour over surpluses 0, 1, 2, 3 kW books what its four quarters book",
    all(_ms_whole.get(n) == v for n, v in _ms_four.items() if not n.startswith("reason:"))
    and _ms_whole.get("surplus_covered") == (1.25, 0.625),
    f"whole {_ms_whole} quarters {_ms_four}",
)

_ms_lit, _ms_part = _ms_quarters([(_ms_surplus_rows([2.0]), 0.25)]), _ms_quarters([(_ms_surplus_rows([1.0]), 0.25)])
R.check(
    "a quarter the sun covers whole buys nothing and books no grid fee; half covered it pays the fee on the other half",
    "grid_fee" not in _ms_lit and _ms_lit.get("surplus_covered") == (0.5, 0.25) and _ms_part.get("grid_fee", (0, 0))[0] == 0.25,
    f"covered {_ms_lit} half {_ms_part}",
)

R.section("R12: the operation score grades when the pump ran, never what the sun covered")


def _ms_day_score(draw_kw, solar_kw):
    """The grade of one whole day at ``draw_kw(hour)``, spot 0.5 by night and 1.5 by day, ``solar_kw`` over 10-16."""
    coord = _ms_coord()
    for half in range(49):  # the last one opens the next day and closes this one
        hour = half / 2.0 % 24
        pending = _ms_pending(_ms_at(1, 10 + half // 48, int(hour), 30 * (half % 2)),
                              spot_price=0.5 if hour < 12 else 1.5, grid_fee=0.2, pv_export_price=0.3)
        pending["price_steps"] = [(pending["when"], pending["spot_price"], 0.2, None, solar_kw if 10 <= hour < 16 else None)]
        _ms_settle(pending, 0.5, kw=draw_kw(hour), coord=coord)
    return coord._operation_score


_ms_flat = [_ms_day_score(lambda hour: 1.0, solar) for solar in (None, 3.0)]
_ms_shift = [_ms_day_score(lambda hour: 1.2 if hour < 12 else 0.8, solar) for solar in (None, 3.0)]
R.check("a constant draw scores 0, with and without solar cover", _ms_flat == [0.0, 0.0], repr(_ms_flat))
R.check("a draw moved to the cheap half scores the same with and without solar cover",
        _ms_shift[0] is not None and _ms_shift[0] > 0.0 and _ms_shift[1] == _ms_shift[0], repr(_ms_shift))


R.section("D3-s1-02: the fuse guard's wiring into the scheduled solve")

# The real ``_solve_record`` with a 22 A one-phase fuse (5.06 kW): the lowest
# per-step ceiling handed to the solver is what the fuse leaves beside the house.


def _fg_lowest_cap(guard, house_kw):
    _fh_dt.freeze(_R9F13_NOW)
    try:
        coord = _r9f13_make(f"fuse_{guard}_{house_kw}", {
            _ff_const.CONF_FUSE_GUARD_ENABLED: guard,
            _ff_const.CONF_MAIN_FUSE_A: 22,
            _ff_const.CONF_MAIN_FUSE_PHASES: 1,
        })[2]
        coord._measured_house_power, coord._measured_power = house_kw, 0.0
        now = _fh_dt.now()  # 06:00, a quarter's start: the step the solve is anchored at
        caps = coord._solve_record(now, coord._forecast_arrays(now)).inputs.limits.power_caps_extra
        return None if caps is None else round(float(min(caps)), 2)
    finally:
        _fh_dt.freeze(None)


for _fg_name, _fg_guard, _fg_house, _fg_want in (
    ("a house drawing more than the fuse leaves the pump 0 kW, never a negative ceiling", True, 8.0, 0.0),
    ("a house below the fuse leaves the pump the rest, 5.06 less 2 kW", True, 2.0, 3.06),
    ("with the guard off the same fuse and house set no ceiling", False, 8.0, None),
):
    _fg_got = _fg_lowest_cap(_fg_guard, _fg_house)
    R.check(f"D3-s1-02: {_fg_name}", _fg_got == _fg_want, f"lowest ceiling {_fg_got!r}, want {_fg_want!r}")

R.section("R12-NZONE-CYCLE-SURFACE: a short room lifts the plan's floor for its own zone group")

import numpy as np  # noqa: E402

from heatpump_optimizer import coordinator as _zl_cm  # noqa: E402

#: Four groups in a row, every other one with a slab, each with a room and a thermometer.
_ZL_FOUR = [{"group_id": f"g{z}", "label": f"Label {z}", "rooms": [f"climate.r{z}"], "sensor_entity": f"sensor.g{z}", "thermal_mass_kwh_per_k": 2.0,
             **({"emitter_kind": "slab", "slab_mass_kwh_per_k": 2.0, "slab_transfer_kw_per_k": 0.5} if z % 2 else {}),
             **({"adjacency": [[f"g{z + 1}", 0.05]]} if z < 3 else {})} for z in range(4)]


def _zl_limits(groups, short="climate.r1", **more):
    """One real cycle's reading and solve record, every room at 21 but ``short`` at 19: ``(held lift, the solve's limits)``."""
    _fh_dt.freeze(datetime(2026, 1, 15, 12, 0, tzinfo=_ff_tz.utc))
    coord = _FF_Coord(FakeHass({}), FakeEntry(data={
        "tibber_token": "x", "weather_entity": _FF_WX, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "heat_loss_coefficient": 0.2, "internal_gains": 0.3, "room_lift_enabled": True, "target_temperature": 21.0,
        "room_temperature_entities": [f"climate.r{z}" for z in range(4 if groups else 3)], **({"zone_groups": groups} if groups else {}), **more}))
    coord.hass.states._states.update({
        **{name: _FF_State(value, unit="°C") for name, value in (
            ("sensor.indoor", "21.0"), ("sensor.outdoor", "0.0"), *((f"sensor.g{z}", "21.0") for z in range(4)))},
        **{f"climate.r{z}": _FF_State("heat", attributes={"current_temperature": 19.0 if f"climate.r{z}" == short else 21.0, "temperature": 21.0})
           for z in range(4)}})
    with _asyncio.Runner() as loop:
        loop.run(coord._update_current_state())
    now, n = _fh_dt.now(), 16
    horizon = _zl_cm.ForecastArrays(np.ones(n), *[np.zeros(n)] * 4, np.ones(n, dtype=bool), np.zeros(n))
    record = coord._solve_record(now, horizon)
    _fh_dt.freeze(None)
    return _zl_cm.rooms.lift_of(coord), record.inputs.limits


_zl_four, _zl_all_warm = _zl_limits(_ZL_FOUR), _zl_limits(_ZL_FOUR, short=None)
_zl_rows = [None if limits.zone_lifts is None else np.asarray(limits.zone_lifts).max(axis=1).round(3).tolist() for _held, limits in (_zl_four, _zl_all_warm)]
R.check("a room short in the second of four groups lifts that group's floor and no other; with every room at its target nothing is lifted",
        _zl_rows[0] is not None and _zl_rows[0][1] > 0.5 and _zl_rows[0][:1] + _zl_rows[0][2:] == [0.0] * 3
        and _zl_four[0].entity_id == "climate.r1" and _zl_rows[1] is None, f"{_zl_rows} {_zl_four[0]}")
_zl_floors = _zl_limits((), two_zone_mode="on", lower_floor_temp_entity="sensor.g1")
R.check("null control: the same rooms in a house of two floors without groups stay gated, by the reason two_zone",
        _zl_floors[0].gate == "two_zone" and _zl_floors[1].zone_lifts is None and _zl_floors[1].room_lifts is None, f"{_zl_floors[0]}")
_zl_marked = _zl_limits(_ZL_FOUR, two_zone_mode="on")
R.check("a house of groups whose old two-floor setting is still on is lifted like any house of groups",
        _zl_marked[0] == _zl_four[0], f"{_zl_marked[0]}")

sys.exit(R.close("FEATURE CHECKS (CYCLE SEAM)"))
