"""The surface seam's feature checks, beside the frozen feature suite.

    PYTHONPATH=tests/hastub python3 tests/features_surface.py

A seam script of the R11-OWNER-FEATURES-SPLIT freeze
(dev/audit/harnesses/features_freeze.py): each span here is one whose home,
by that harness's module table, is the `surface` seam.
"""
from __future__ import annotations


def _spawn_on(hass):  # EntryTasks.spawn for a hass built by hand
    return lambda coro, **_k: hass.async_create_task(coro)


import json as _fl_json
import pathlib as _fl_pathlib
import sys

from harness import log_rows, notice_key, record_owner, LEARNERS_CODE, learners_of, FakeEntry, FakeHass, FakeState, Results
from harness import ha_setup_entry as _fl_setup_entry, ha_unload_entry as _fl_unload_entry

import heatpump_optimizer as _fl_integ
import solve_state  # noqa: E402,F401  (setters for the pipeline's read-only names)
from heatpump_optimizer import device_prefill as _fl_dp
from heatpump_optimizer import modbus_prefill as _fl_mp
from datetime import datetime, timedelta, timezone
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord

sys.path.insert(0, str(_fl_pathlib.Path(__file__).resolve().parent.parent / "tools/devices"))
import gen_device_fixtures as _fl_gen  # noqa: E402

R = Results("Feature modules: the surface seam")

# An offline entity price feed: a token config has no HTTP under the stub, and
# an entry's first refresh fetches.
_FL_LC_DATA = {
    "price_source": "entity",
    "price_entity": "sensor.prices",
    "weather_entity": "weather.home",
}


def _fl_seed_prices(hass, entity_id="sensor.prices", hours=48, base=0.5):
    """A Nord-Pool-style sensor with ``hours`` fresh hourly rows."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set(entity_id, FakeState(str(base), attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(base + 0.1 * (h % 4), 3)}
        for h in range(hours)]}))


# The device's records come from the generated fixture
# (tools/devices/gen_device_fixtures.py), never typed here.
_FL_FIXTURE = _fl_gen.load("tuya_heat_pump_000004k4z6.json")
_FL_SLUG = _FL_FIXTURE["device_name"].lower().replace(" ", "_").replace("-", "_")


def _fl_records(drop=()):
    """The fixture's records as EntityRecords, less the unique ids in ``drop``."""
    return [_fl_dp.EntityRecord(
        platform=row["platform"], unique_id=row["unique_id"], entity_id=row["entity_id"],
        original_name=row["original_name"], translation_key=row["translation_key"],
        device_class=row["device_class"], unit=row["unit"], state_class=row["state_class"],
    ) for row in _FL_FIXTURE["records"] if row["unique_id"] not in drop]


# ---------------------------------------------------------------------------
# R11-OWNER-FAULT-TEXT (#3857): the pump's fault record, shown in diagnostics
# ---------------------------------------------------------------------------
R.section("Batch C: what one interval settles, teaches and heats, each rule read by itself")

# First in this script on purpose: with one of these rules broken the sections
# below stop on a None or a shape before a check speaks.
from dataclasses import replace as _br_replace
from functools import partial as _br_partial
from heatpump_optimizer import accuracy as _br_accuracy
from heatpump_optimizer import boost as _br_boost
from heatpump_optimizer import const as _br_const
from heatpump_optimizer import coordinator as _br_co
from heatpump_optimizer import dhw_charges as _br_charges
from heatpump_optimizer import diagnosis as _br_diag
from heatpump_optimizer import duty_legs as _br_legs
from heatpump_optimizer import duty_switch as _br_duty
from heatpump_optimizer import early_cutoff as _br_cut
from heatpump_optimizer import external_heat as _br_ext
from heatpump_optimizer import fabric_learning as _br_fabric
from heatpump_optimizer import fd_gradient as _br_runs
from heatpump_optimizer import flow_lift as _br_lift
from heatpump_optimizer import ledger as _br_ledger
from heatpump_optimizer import narrative as _br_story
from heatpump_optimizer import open_meteo as _br_meteo
from heatpump_optimizer import optimizer as _br_opt
from heatpump_optimizer import plan_slots as _br_slots
from heatpump_optimizer import process_plant as _br_plant
from heatpump_optimizer import pv as _br_pv
from heatpump_optimizer import scenario_savings as _br_saved
from heatpump_optimizer import slab_seed as _br_seed
from heatpump_optimizer import slot_drivers as _br_drivers
from heatpump_optimizer import sysid as _br_sysid
from heatpump_optimizer import thermal_model as _br_tm
from heatpump_optimizer import topology as _br_topo
from heatpump_optimizer import valve_store as _br_vs
from heatpump_optimizer import zone_groups as _br_zg
from heatpump_optimizer import zone_learning as _br_zl
from heatpump_optimizer import zone_physics as _br_zp
from homeassistant.util import dt as _fh_dt
from heatpump_optimizer.drift import departed as _fh_departed
from types import SimpleNamespace
import math as _br_math
import numpy as _br_np
from plants import (  # the shared fixture plants, not local copies
    _BrSwap,
    _R9F13_NOW,
    _br_cfg,
    _br_min,
    _br_none,
    _br_probe,
    _br_rads,
    _br_say,
    _br_slab,
    _br_start,
    _br_tables,
    _br_two,
    _r9f13_make,
)

_br_table = _br_tables(R)

# Ahead of every solve: with this guard off a solve raises, and a crash names no failing check.
R.check("a run with no floor to name, or no judged run, leaves the plan's reasons as they were",
        _br_drivers.mark_later_floor(["scheduled"] * 4, _br_drivers.RunWhy(range(1, 3), {}, None)) == ["scheduled"] * 4
        and _br_drivers.mark_later_floor(["scheduled"] * 4, None) == ["scheduled"] * 4, "")


# Money: which interval is settled, and what it cost.
R.check("a prediction is paired with 3 minutes to 2 hours of what followed it, both ends included",
        [_br_accuracy.pairs_interval(h, _br_accuracy.PAIR_MAX_H) for h in (0.049, 0.05, 1.0, 2.0, 2.01)] == [False, True, True, True, False])
_fh_dt.freeze(_R9F13_NOW)
try:
    _br_open = _br_tm.ThermalState()
    _br_was = {"when": _br_min(-30), "space_power": 1.5}
    _br_spans = {name: _br_say(_br_co._settlement_span, *args, 1.5) for name, args in {
        "nothing predicted": (None, _br_open, _br_min(-30)), "no time on it": ({"space_power": 1.5}, _br_open, _br_min(-30)),
        "no opening state": (_br_was, None, _br_min(-30)), "no opening time": (_br_was, _br_open, None),
        "three hours old": ({**_br_was, "when": _br_min(-180)}, _br_open, _br_min(-30)),
        "opened this instant": (_br_was, _br_open, _br_min(0)), "opened later": (_br_was, _br_open, _br_min(5)),
    }.items()}
    _br_span = _br_say(_br_co._settlement_span, _br_was, _br_open, _br_min(-30), 1.5)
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
_br_house = _br_tm.ThermalParameters(zone_groups=(_br_slab, _br_rads), mixing_valve_mode="manual", buffer_tank_volume=750.0)
_br_worn = _br_say(_br_replace, _br_house, zone_loss_ratios=(1.4,), zone_groups=(
    _br_replace(_br_slab, thermal_mass_kwh_per_k=0.0, slab_mass_kwh_per_k=0.0), _br_replace(_br_rads, slab_mass_kwh_per_k=9.0)))
R.check("a house whose groups changed starts their learned ratios again, and no group's air or slab weighs nothing",
        getattr(_br_worn, "zone_loss_ratios", None) == (1.0, 1.0)
        and [(g.thermal_mass_kwh_per_k, g.slab_mass_kwh_per_k) for g in _br_worn.zone_groups] == [(0.1, 0.1), (2.0, 0.0)],
        repr(_br_worn)[:300])
_br_model = _br_tm.ThermalModel(_br_house)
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
_br_fcirc = _br_vs.zone_circuits(_br_floors)
_br_fnode = _br_zg.zone_arrays(_br_floors.zones).node(*_br_zg.zone_temperatures(_br_floors, _br_start))[:, None]
_br_flows = [_br_say(_br_vs.nzone_valve_delivery, _br_floors, _br_fcirc, _br_fnode,
                     (_br_np.array([_br_start.buffer_tank_temperature]), None), 35.0,
                     (_br_np.array([3.0]), _br_np.array([0.1]), 0.0), 0.25, None)]
R.check("two floors behind a valve draw from the buffer's own capacity",
        _br_fcirc.c_buf == _br_vs.buffer_capacity(_br_floors) and isinstance(_br_flows[0], _br_vs.ZoneDelivery)
        and float(_br_flows[0].stores[0, 0]) > 0.0, repr(_br_flows))

_br_arrays = _br_zg.zone_arrays(_br_house.zone_groups)
_br_kw = [_br_say(_br_zp._free_heat, _br_model, _br_arrays, [0.0], None, _br_np.array([row])) for row in ([0.4, 0.2], [0.4, 0.2, 0.2])]
R.check("a stove's heat handed in per group stays in its group; handed in for other rooms it spreads by floor area",
        [_br_np.round(kw[1], 12).tolist() if isinstance(kw, tuple) else kw for kw in _br_kw] == [[[0.4, 0.2]], [[0.6, 0.2]]],
        repr(_br_kw))
_br_idle = _br_zg.zone_arrays((_br_slab, _br_replace(_br_rads, emitter_share=0.0)))
with _br_np.errstate(all="raise"):
    _br_direct = _br_say(_br_zp._unvalved_flows, _br_house, _br_idle.emitter_share, _br_idle.c_node, _br_vs.StepLimits(0.5, 45.0, 0.0, -_br_math.inf), _br_np.array([[24.0], [20.0]]),
                         _br_np.array([45.0]), None, _br_np.array([2.0]), _br_zp._Step(0.0, 35.0, None), 0.25)
R.check("a group whose emitter takes no share gets no heat and stops no other group's",
        isinstance(_br_direct, tuple) and _br_direct[0].T.tolist() == [[2.0, 0.0]], repr(_br_direct))
_br_dry = _br_zg.zone_arrays((_br_rads, _br_replace(_br_rads, group_id="q")))
with _br_np.errstate(all="raise"):
    _br_temps = [_br_say(_br_zg.house_temperatures, arrays, _br_np.array([21.0, 19.0]), _br_np.array([25.0, 0.0]))
                 for arrays in (_br_arrays, _br_dry)]
R.check("the house's air is its groups' by floor area and its slab its slabs'; a house without a slab has none",
        [tuple(None if v is None else round(float(v), 9) for v in t) if isinstance(t, tuple) else t for t in _br_temps]
        == [(20.5, 21.0, 19.0, 25.0), (20.0, 21.0, 19.0, None)], repr(_br_temps))
_br_own = (_br_house.slab_thermal_mass, _br_house.slab_heat_transfer_floored)
_br_circuits = {name: _br_say(_br_seed._slab_circuit, _br_replace(_br_start, zone_temperatures=temps), _br_replace(_br_house, zone_groups=groups), _br_seed.slabs(_br_house)[0])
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

R.section("Ledgered survivors, surface seam: a register clock of midnight")

from heatpump_optimizer import modbus_prefill as _ss2_mp  # noqa: E402

_ss2_got = [_ss2_mp._clock(raw) for raw in (None, -1, 0, 6 * 256 + 30)]
R.check("a register clock of 0 is midnight; null: an absent or a negative one is no time", _ss2_got == [None, None, "00:00", "06:30"], str(_ss2_got))
_ss2_got = [_ss2_mp._interval_days(raw) for raw in (0b10000000, 0b11111110, 0b1, None)]
R.check("the day bitmap counts Monday to Sunday and not bit 0", _ss2_got == [7.0, 1.0, None, None], str(_ss2_got))


R.section("Batch C: a limit is read at the limit itself and on both sides of it")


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
_br_table("the hot water's cost is restated only with a surplus and a hot-water plan",
          lambda surplus, dhw: _br_slots.restate_dhw_cost(SimpleNamespace(
              pv_surplus=surplus, dhw_power_schedule=dhw, dhw_heating_cost="kept",
              pv_export_price=0.5, prices=[1.0], power_schedule=[0.0]), 0.25).dhw_heating_cost,
          (([], [1.0]), "kept"), (([1.0], []), "kept"), (([1.0], [1.0]), 0.125))


# The clock and the learners.
def _br_closed(minutes):
    """The interval a coordinator closes ``minutes`` after its last sample, hours; None: refused."""
    coord = _r9f13_make(f"br_closed_{minutes}")[2]
    learners_of(coord)._last_house_sample, learners_of(coord)._last_house_sample_time = _br_tm.ThermalState(), _br_min(-minutes)
    _fh_dt.freeze(_R9F13_NOW)
    try:
        got = learners_of(coord)._close_interval()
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
def _br_keep(current, wanted, minutes, previous=None):
    rec = SimpleNamespace(observed_keep="untouched")
    rule = SimpleNamespace(dhw_min=20.0, heat_min=10.0)
    real = _br_duty._current_leg
    _br_duty._current_leg = lambda *_args: (current, _br_min(-minutes), previous, False)
    try:
        return _br_duty._kept_leg(rec, wanted, _R9F13_NOW, rule, (((wanted, 60.0),),), _R9F13_NOW, None)
    finally:
        _br_duty._current_leg = real


_br_table("a hot-water leg runs its minimum before the pump changes over and yields at that minute; a clock set back keeps nothing",
          _br_keep, (("dhw", "space", 0.0), "dhw"), (("dhw", "space", 19.9), "dhw"), (("dhw", "space", 20.0), "space"),
          (("dhw", "space", -1.0), "space"), (("space", "dhw", 0.0), "dhw"), (("space", "dhw", 5.0, _br_duty.pump_mode.MODE_DHW), "space"),
          (("space", "dhw", 10.0, _br_duty.pump_mode.MODE_DHW), "dhw"))
_br_legs_of = ((("space", 10.0), ("dhw", 20.0)), (("idle", 5.0), ("space", 25.0)))
_br_table("the minutes the plan gives the run of a duty that covers now: its whole length, idle time with it, over the steps",
          lambda minutes, duty: _br_round(_br_duty._planned_minutes(_br_legs_of, _R9F13_NOW, _br_min(minutes), duty)),
          ((0, "space"), 10.0), ((4, "space"), 10.0), ((10, "space"), 0.0), ((12, "space"), 0.0),
          ((10, "dhw"), 25.0), ((15, "dhw"), 25.0), ((30, "dhw"), 25.0), ((9, "dhw"), 0.0),
          ((-5, "space"), 10.0), ((-5, "dhw"), 0.0), ((35, "space"), _br_math.inf))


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
    c = _br_vs.zone_circuits(_br_floors)._replace(c_buf=0.5)
    node = _br_np.full((2, 1), 20.0)
    tanks = (_br_np.array([tank_c]), _br_np.array([wood_c]) if two_tank and wood_c is not None else None)
    got = _br_vs.nzone_valve_delivery(_br_floors, c, node, tanks, 60.0, (_br_np.array([heat_kw]), _br_np.array([0.0]), 0.0), 0.25, None)
    return _br_round(float(got.stores.sum()))


_br_ua = float(_br_vs.zone_circuits(_br_floors).ua.sum())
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
           ([_br_plant.zone_place("s"), _br_plant.zone_place("r")],) * 2 + ([_br_plant.zone_place("r")], [_br_plant.zone_place("s")])))

R.section("Batch C: the house's figures, its tanks and a night's answer, each case by itself")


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


def _br_vast(size):
    """What eight days of half hours fold to, the readings' differences ``size`` on one day and twice that on the next."""
    moments, got, at = _br_fabric.JointGainsMoments(), None, _R9F13_NOW.replace(hour=0)
    for step in range(384):
        got = _br_fabric.fold_joint_heat_loss_and_gains(moments, 1.0, None, _br_plain, at + timedelta(minutes=30 * step), 0.0, size * (1 + step // 48 % 2), 0.5)
    return got if got is None else all(_br_np.isfinite([got[0], *got[1]]))


_br_table("a fit that is no number teaches neither the loss nor the gains", lambda case: _br_folded(**case),
          (({"gain": float("nan")},), None), (({"gain": float("inf")},), None), (({"gain": 0.2, "ua": float("nan")},), None))
_br_table("eight days of readings are a fit, and differences too vast to square are none", _br_vast, ((10.0,), True), ((1e160,), None))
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
_br_table("a circuit bypasses the valve where any zone group says so, or the lower floor's slab does in a house of two floors",
          lambda case: _br_vs.zone_bypasses_valve(_br_tm.ThermalParameters(**case)),
          *((({**case},), want) for case, want in (
              ({"zone_groups": _br_bypass}, True),
              ({"zone_groups": _br_bypass[:1], "two_zone_enabled": True, "topology_layout_override": "valve_upper_direct_slab"}, False),
              ({"two_zone_enabled": True, "mixing_valve_mode": "manual", "topology_layout_override": "valve_upper_direct_slab"}, True),
              ({"two_zone_enabled": True}, False),
              ({"two_zone_enabled": False, "topology_layout_override": "valve_upper_direct_slab"}, False))))
_br_table("a source lifts one flow: behind a valve no circuit bypasses, and with no wood tank modelled",
          _br_vs.source_lifts, ((_br_floors, True, False), True), ((_br_floors, False, False), False), ((_br_floors, True, True), False),
          ((_br_house, True, True), False), ((_br_house, True, False), True),
          ((_br_replace(_br_house, zone_groups=_br_bypass), True, False), False),
          ((_br_replace(_br_plain, mixing_valve_mode="manual"), True, True), False))


# The tanks and the flow.
def _br_flow(params, target=21.0):
    return _br_tm.ThermalModel(params).flow_target_for_indoor(target, -10.0)


_br_table("a house whose groups lose more asks hotter water of its valve, and one whose rooms get heat of their own cooler",
          lambda ask: ask(),
          ((lambda: _br_flow(_br_replace(_br_house, zone_loss_ratios=(1.5, 1.5))) > _br_flow(_br_house) + 0.5,), True),
          ((lambda: (lambda loss: _br_vs.nzone_flow_set(_br_house, loss, [-10.0], None, _br_np.array([[1.0, 1.0]]))[0]
                     < _br_vs.nzone_flow_set(_br_house, loss, [-10.0], None)[0] - 0.5)(_br_vs.zone_loss(_br_model, [0.0], [0.0])),), True))
_br_table("a house of groups draws a circuit for each group, one round the valve at the tank's own temperature",
          lambda groups: [_br_math.isinf(flow) for _ua, flow, *_ in _br_vs._valve_draw_circuits(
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


_br_table("a plan with unserved heating is solved again without it once, what is left unserved cleared, and one without is kept as it is",
          _br_again, (([0.0, 2.0], [0.0, 9.0]), ([0.0, 2.0], [(0.0, 5.0), (0.0, 5.0)], 0)),
          (([0.2, 2.0], [0.0, 3.0]), ([0.0, 3.0], [(0.0, 0.0), (0.0, 5.0)], 1)),
          (([0.2, 2.0], [0.2, 3.0]), ([0.0, 3.0], [(0.0, 0.0), (0.0, 5.0)], 1)))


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


def _br_adopted(half, loss=0.2, **house):
    got = _br_sysid.adoption_decision(_br_sysid.SysIdResult(
        completed=True, heat_loss_kw_per_c=loss, ua_profile_halfwidth=half),
        _br_replace(_br_plain, heat_loss_coefficient=0.1, **house))
    return got.admit, _br_round(got.weight), _br_round(got.scale)


_br_bar = _br_sysid.UA_ADOPTION_HALFWIDTH_BAR
_br_table("a fit moves the house's loss by how narrow its interval is, and not at all past the bar",
          _br_adopted, ((0.0,), (True, 1.0, 2.0)), ((0.75 * _br_bar,), (True, 0.25, 2.0)),
          ((_br_bar,), (True, 0.0, 2.0)), ((1.01 * _br_bar,), (False, 0.0, 0.0)), ((None,), (False, 0.0, 0.0)), ((0.0, None), (False, 0.0, 0.0)))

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
    held = SimpleNamespace(_space_avail=None, _dhw_requirement=None, model=SimpleNamespace(
        params=SimpleNamespace(cop_partload_derate=derate, one_store=False)))
    owner = next(cls for cls in vars(_br_opt).values() if isinstance(cls, type) and "_co_optimize" in vars(cls))
    dhw = _br_np.array([dhw_kw])
    with _BrSwap(_br_legs, space_headroom=lambda *_args: _br_np.array([99.0])), \
            _BrSwap(_br_opt, _duty_floor=lambda _opt: None, _dhw_build=lambda *_args, **_kw: (built.append(1), (SimpleNamespace(schedule=dhw), None))[1]):
        owner._co_optimize(held, SimpleNamespace(dt=0.25), space_power=_br_np.array([space_kw]), dhw_power=dhw, status="ok", best_score=0.0,
                           solve_space=None, p_max=5.0, planner=SimpleNamespace(_dhw_coil_wood_forecast=lambda *_args: None))
    return len(built)


_br_table("hot water is planned again where it shares a step with heating at a part-load derate, both over a millionth of a kW",
          _br_replans, ((1.0, 1.0), 1), ((2e-6, 2e-6), 1), ((1e-6, 1.0), 0), ((1.0, 1e-6), 0), ((1.0, 1.0, 0.0), 0))


def _zone_delivery(p, node, tanks, flow_set, charge_kw, ext_kw, dt, source):
    """``nzone_valve_delivery`` of the circuits' nodes ``[B, K]``, the tank losing what ``buffer_loss_kw`` says."""
    return _br_vs.nzone_valve_delivery(p, _br_vs.zone_circuits(p, emitter_factor=1.0), node.T, tanks, flow_set,
                                       (charge_kw, _br_vs.buffer_loss_kw(p, tanks[0]), ext_kw), dt, source)


def _br_lift_of(tank_c, zones=2):
    """The groups' heat from the store and from a second source behind a valve at 40 °C, as parts of what they ask."""
    p = _br_house
    node, tank = _br_np.full((1, zones), 20.0), _br_np.array([tank_c])
    ask = lambda source: _zone_delivery(p, node, (tank, None), 40.0, _br_np.array([50.0]), 0.0, 0.25, source)
    whole = ask(None).stores.sum() if tank_c >= 40.0 else _zone_delivery(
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
    got = _br_zp._unvalved_flows(_br_house, _br_arrays.emitter_share, _br_arrays.c_node, limits and _br_vs.StepLimits(*limits, need_c=-_br_math.inf), _br_np.full((2, 1), 30.0), _br_np.array([45.0]), None, _br_np.array([9.0]),
                                 _br_zp._Step(0.0, 40.0, None), 0.25)
    return bool(abs(got.emitter_kw.sum() - 9.0) < 1e-9), bool(_br_np.any(_br_np.asarray(got.refused) > 0.0))


_br_table("without a valve a metered step's heat arrives whole, and a planned one's up to what the circuits can pass at their hottest",
          _br_unvalved, ((None,), (True, False)), (((0.05, 35.0, 0.0),), (False, True)), (((9.0, 55.0, 0.0),), (True, False)))
_br_table("a leg is short of its minimum by more than a millionth of a minute", _br_legs.short_of,
          ((10.0 - 1.5e-6, 10.0), True), ((10.0 - 0.5e-6, 10.0), False), ((10.0, 10.0), False))

R.section("Batch C: an unload in the middle of the offer's lookup leaves the next setup its answer")

import asyncio as _br_aio

from heatpump_optimizer import entry_tasks as _br_tasks
from heatpump_optimizer import scenario_offer as _br_offer


class _BrLoader:
    """Home Assistant's loader for one domain: the first caller looks on disk, every later one waits for the
    first one's future, and nobody but that first caller resolves it."""

    def __init__(self, found):
        self.found, self.waits, self.looks, self.disk = found, None, 0, _br_aio.Event()

    async def get(self, _hass, domain):
        if self.waits is None:
            self.waits, self.looks = _br_aio.get_running_loop().create_future(), self.looks + 1
            await self.disk.wait()
            self.waits.set_result(None)
            self.waits = None
        else:
            await _br_aio.wait([self.waits])
        if self.found is None:
            raise LookupError(domain)
        return self.found


async def _br_reloaded(found):
    """An unload ends the offer's task in the middle of its lookup, then the next run asks. Whether the task was cancelled,
    what the second lookup says ("nothing" where it does not end), how often the disk was read, and what was logged as lost."""
    loader, hass, lost = _BrLoader(found), FakeHass(), []
    _br_aio.get_running_loop().set_exception_handler(lambda _loop, context: lost.append(context["message"]))
    hass.async_create_task = lambda coro, *_args, **_kw: _br_aio.ensure_future(coro)
    run = _br_tasks.EntryTasks(hass, FakeEntry())
    with _BrSwap(_br_offer, async_get_integration=loader.get):
        offer = run.spawn(_br_offer.async_maybe_offer_external_integration(hass), stop=True)
        for _ in range(3):
            await _br_aio.sleep(0)
        await run.end(_br_aio.sleep(0))
        again = _br_aio.ensure_future(_br_offer._external_installed(hass))
        await _br_aio.sleep(0)
        loader.disk.set()
        done, _ = await _br_aio.wait([again], timeout=2.0)
        said = again.result() if done else "nothing"
        again.cancel()
        await _br_aio.sleep(0)
    return offer.cancelled(), said, loader.looks, lost


_br_table("the unload ends the offer's task, its lookup ends by itself, and the next setup hears whether the integration is installed",
          lambda found: _br_aio.run(_br_reloaded(found)), ((None,), (True, False, 1, [])), (("found",), (True, True, 1, [])))

R.section("Batch D: what the zone groups learn, carry and hold back")

from collections import defaultdict


_bd_floor = _br_replace(_br_slab, sensor_entity="sensor.s", rooms=("climate.a", "climate.b"))
_bd_hall = _br_replace(_br_rads, sensor_entity="sensor.r", rooms=("climate.c", "sensor.d"))
_bd_attic = _br_zg.ZoneGroupSpec("t", "t", thermal_mass_kwh_per_k=2.0, sensor_entity="sensor.t")
_bd_house = _br_replace(_br_house, zone_groups=(_bd_floor, _bd_hall))
_bd_three = _br_replace(_br_house, zone_groups=(_bd_floor, _bd_hall, _bd_attic), zone_loss_ratios=(1.0, 1.0, 1.0))
_bd_air = _br_replace(_br_start, zone_temperatures=(21.0, 19.0), zone_slab_temperatures=(26.0, 19.0))


_br_table("a group after the first is read by its own air where the state has it, and any other zone by the lower floor's",
          lambda place, airs: _br_zl.SplitZone("z", 0.1, 2.0, (), place).air_c(_br_replace(_bd_air, zone_temperatures=airs, lower_floor_temperature=17.0)),
          ((1, (21.0, 19.0)), 19.0), ((0, (21.0, 19.0)), 17.0), ((1, None), 17.0))


def _bd_named(r, groups=(_bd_floor, _bd_hall)):
    """What the report says of two groups whose calling moves together by ``r``."""
    rooms = SimpleNamespace(rooms={name: {"call": [0.0, 1.0], "t": [20.0, 21.0]} for name in ("climate.a", "climate.c")})
    with _BrSwap(_br_zl, room_history=SimpleNamespace(
            identifiability_report=lambda _history: {"rows": 2}, call_fractions=_br_np.array, separability=lambda *_a: {"code": "-"},
            correlations=lambda _calls: _br_np.array([[float("nan"), r], [r, float("nan")]]))):
        said = _br_zl.group_identifiability_report(rooms, groups)
    return sorted(said)


_br_table("with groups the report adds their rows to the rooms' own, and without them it is the rooms' alone",
          _bd_named, ((0.9,), ["groups", "rows"]), ((0.9, ()), ["rows"]))


def _bd_reanchored(live, stored, held=("r",)):
    """What the law was asked with, and the splits a store's come back as."""
    asked = []
    with _BrSwap(_br_zl, reanchor_zones=lambda level, splits, then, now, void: asked.append((then, now, void)) or (level, {zone: (0.5, 2) for zone in splits})):
        new = _br_zl.reanchored((1.0, 3), {zone: _br_zl.Split(1.0, 4) for zone in held}, {zone: 1.0 for zone in held},
                                {"house_heat_loss_anchor": 0.2, **stored}, {"house_heat_loss_anchor": 0.3, "house_heat_loss_basis": _br_tm.const.HEAT_LOSS_BASES[-1], **live})
    return asked, new


_br_table("a house's losses are moved zone by zone against those stored, the groups' where it has them, else the lower floor's",
          _bd_reanchored, (({"zone_loss_anchors": {"r": 0.1}}, {"zone_loss_anchors": {"r": 0.08}}),
                           ([((0.2, (0.08,)), (0.3, (0.1,)), False)], ((1.0, 3), {"r": _br_zl.Split(0.5, 2)}))),
          (({"lower_floor_loss_anchor": 0.1}, {"lower_floor_loss_anchor": 0.07}, (_br_zl.LOWER,)),
           ([((0.2, (0.07,)), (0.3, (0.1,)), False)], ((1.0, 3), {_br_zl.LOWER: _br_zl.Split(0.5, 2)}))))
_br_table("a house without groups saves none of their figures", _br_zl.saved_splits, ((_br_two, {}), {}))


class _BdDevice:
    """A device info that cannot be unpacked, as Home Assistant's own from 2027.12 on."""

    def __init__(self, **own):
        self.own = own


def _bd_device(title):
    """The name fields of a house's device."""
    from heatpump_optimizer import coordinator, entity
    house = SimpleNamespace(entry=SimpleNamespace(entry_id="e", title=title), integration_version="1")
    with _BrSwap(coordinator, DeviceInfo=_BdDevice), _BrSwap(entity, DeviceInfo=_BdDevice):
        own = coordinator.HeatPumpOptimizerCoordinator.device_info.fget(house).own
    return own["name"], own.get("translation_key"), len(own)


_br_table("a device is named by the entry's title, or in the user's language where that is the default, without unpacking a device info",
          _bd_device, (("North House",), ("North House", None, 7)), (("Heat Pump Optimizer",), ("Heat Pump Optimizer", "heat_pump_optimizer", 8)),
          ((None,), ("Heat Pump Optimizer", "heat_pump_optimizer", 8)))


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
    return ([_br_round(g.emitter_share) for g in got.zone_groups], _br_round(1.0 / got.emitter_open_part), got is params)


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
          lambda params, base, slabs_c: _br_zl.carry(params, base, slabs_c),
          ((_br_floors, _bd_air, {"slab_temperature": 25.0}), {"slab_temperature": 25.0}), ((_br_floors, _bd_air, {}), {}), ((_bd_house, None, {}), {}),
          ((_bd_house, _bd_air, {}), {"zone_temperatures": (21.0, 19.0), "zone_slab_temperatures": (26.0, 19.0)}))
_br_table("the groups' slabs read as the one slab there is; none without groups, without a state and before one is carried",
          _br_zl.house_slab_c, ((_bd_house, _bd_air), 26.0), ((_br_floors, _bd_air), None), ((_bd_house, None), None), ((_bd_house, _br_start), None))


# Why a group's ratio stands still.
_bd_told = {"groups": {"r": {"verdict": "separable"}, "t": {"verdict": "collinear", "collinear_with": "r"}}}


def _bd_held(calls=(1.0, 1.0, 1.0), read=(True, True, True), report=_bd_told, **group):
    params = _br_replace(_bd_three, zone_groups=(_bd_floor, _br_replace(_bd_hall, **group), _bd_attic))
    return _br_zl.held_back(params, calls, read, report)


_br_table("a group learns once its report says it separates; else it is held by the first cause: no sensor, unread, calling unknown",
          lambda case: _bd_held(**case),
          (({},), {"t": "collinear:r"}), (({"report": None},), {"r": "short_history:r", "t": "short_history:t"}),
          (({"sensor_entity": ""},), {"r": "no_sensor:r", "t": "collinear:r"}), (({"read": (True, False, True)},), {"r": "unread:r", "t": "collinear:r"}),
          (({"read": (False, True, True)},), {"t": "collinear:r"}), (({"read": (False, True, True), "adjacency": (("s", 0.1),)},), {"t": "collinear:r"}),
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


def _bd_lower_round_trip():
    """Two-floor coordinator loads, publishes, and saves lower_floor_loss_ratio/samples identically."""
    from heatpump_optimizer import coordinator as _lf_co
    hass = FakeHass({"sensor.indoor": FakeState("21.0"), "sensor.outdoor": FakeState("0.0"),
                     "sensor.lower": FakeState("20.0")})
    entry = FakeEntry(entry_id="lf_rt", data={"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"},
                      options={"two_zone_enabled": True, "lower_floor_temp_entity": "sensor.lower"})
    coord = _lf_co.HeatPumpOptimizerCoordinator(hass, entry)
    stored = {"lower_floor_loss_ratio": 1.4, "lower_floor_loss_samples": 9}
    coord._learned._load_scalars(stored)
    saved = coord._learned.payload()
    pub = coord._learning_view()
    return (
        saved["lower_floor_loss_ratio"], saved["lower_floor_loss_samples"],
        pub["lower_floor_loss_ratio"], pub["lower_floor_loss_samples"],
        coord._learned.splits[_br_zl.LOWER].ratio, coord._learned.splits[_br_zl.LOWER].samples,
    )


R.check("lower-floor-id round-trip: 1.4 / 9 loads into lower split, publishes, and saves back identically",
        _bd_lower_round_trip() == (1.4, 9, 1.4, 9, 1.4, 9), repr(_bd_lower_round_trip()))


# The groups as arrays, and the losses re-anchored.
_br_table("a zone's place is told from any other part of the plant's", _br_zg.is_zone_place, (("upper_zone",), True), (("lower_zone",), True),
          (("zone_r",), True), (("buffer",), False))
_br_table("the groups' arrays are read-only and hold a group's slab where it has one",
          lambda groups: (lambda a: (a.node(_br_np.array([1.0, 2.0]), _br_np.array([3.0, 4.0])).tolist(), a.c_air.flags.writeable, a.c_air.tolist()))(_br_zg.zone_arrays(groups)),
          ((_bd_house.zone_groups,), ([3.0, 2.0], False, [3.0, 2.0])))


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
    rounds, real = iter(range(9)), _br_zg._reanchored_level
    with _BrSwap(_br_zg, _reanchored_level=lambda *args: (next(rounds), real(*args))[1]):  # each round voids one learner more, so nine never come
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
          (({"then": (0.125, (0.125,)), "now": (0.125, (0.03125,)), "confidence": (0.0, (1.0,))},), (1.0, [4.0], False, [])),
          (({"then": (0.125, (0.125,)), "now": (0.125, (0.5,)), "confidence": (0.0, (1.0,))},), (1.0, [0.25], False, [])),
          (({"now": (0.1, (0.0,)), "ratios": (5.0,), "confidence": (0.0, (1.0,))},), (1.0, [5.0], False, [])),
          (({"confidence": (0.0, (0.0,)), "now": (0.4, (0.4,)), "ratios": (1.5,)},), (1.0, [1.0], False, [])))

_bd_tiny = 1e-9 * (1.0 + 2.0 ** -50)  # a loss just over the least one told from none, and beside it a first zone at that very one
_br_table("a store is expressed again zone by zone where a zone's loss moved past the step against the first zone's, else as one zone where the house's did",
          lambda stored, live: _br_zg.zone_anchor_pair(stored, live, (1.0,), void=False, step=0.5),
          (((2.0, (1.0,)), (3.0, (2.0,))), ((1.0, (1.0,)), (1.0, (2.0,)))), (((2.0, (1.0,)), (2.5, (1.5,))), None),
          (((2.0, (1.0,)), (4.0, (2.0,))), ((2.0, (0.0,)), (4.0, (0.0,)))), (((3.0, (1.0,)), (1.0, (1.0,))), ((3.0, (0.0,)), (1.0, (0.0,)))),
          (((1.0, (1e-9,)), (1.0, (1e-6,))), None), (((_bd_tiny + 1e-9, (_bd_tiny,)), (_bd_tiny + 1e-9, (_bd_tiny / 4.0,))), None))


R.section("Batch D: what a plan's step is for, what the rooms ask, and what the tank refuses")

from heatpump_optimizer import room_source as _bd_source

_bd_bits = lambda flags: "".join("x" if flag else "." for flag in flags)

# Why a step heats.
_br_table("a step stores heat where the room ends it more than a hundredth of a degree warmer", lambda temps, n: _bd_bits(_br_drivers.stores_heat(temps, n)),
          (([20.0, 20.005, 20.1, 20.0], 4), ".x.."), (([0.0, 0.01, 0.03], 2), ".x"))


def _bd_ahead(outdoor, factors=(), targets=20.0):
    n = 8 if outdoor is None else len(outdoor)
    return _bd_bits(_br_drivers.harsher_ahead(_br_np.array(factors), None if outdoor is None else _br_np.array(outdoor, dtype=float),
                                              None if targets is None else _br_np.full(n, targets), n, 1.0))


_br_table("a step runs ahead of harsher weather for the twelve hours before it, where the need grows by over a tenth of the larger of now and the mean",
          _bd_ahead, (([0.0] * 13 + [-5.0] + [0.0] * 6,), "." + "x" * 12 + "." * 7), (([30.0] * 6,), "......"),
          (([-20.0] * 3 + [60.0] * 3 + [19.0, 18.0],), "...xxx.."), (([0.0] * 4, (1.0, 1.5)), "x..."), (([0.0] * 4, (1.0,)), "...."),
          (([0.0] * 4, (1.0, 1.0, 1.0, 1.0, 9.0)), "...."), ((None,), "........"), (([0.0] * 4, (), None), "...."))


# A room source's heat.


def _bd_slot(kw, slot="a", weights=(0.6, 0.4), unknown=False):
    return SimpleNamespace(slot=slot, zone="both", coeff_learned=True), _bd_source.SlotState(mean_kw=kw, mean_excess_k=10.0, unknown=unknown), weights


def _bd_slots(**states):
    with _BrSwap(_bd_source, specs=lambda _config: [_bd_slot(0.0, slot)[0] for slot in ("a", "b")], learned_spec=lambda spec, _st: spec):
        return [spec.slot for spec, _st, _w in _bd_source._active_weighted({}, states, None)]


_br_table("a source counts where its state is held and known", _bd_slots, ((), []))


# The tank's two ceilings, and the warmest house a plant holds.


_br_table("a pump's heat reaches the wood tank only where both tanks are modelled and joined", _br_vs.wood_coupled,
          ((_br_joined,), True), ((_br_replace(_br_joined, tank_coupling=None),), False), ((_br_floors,), False), ((None,), False))


_br_table("a circuit that would have to draw from water colder than its zone ends the settled state at the curve's top",
          lambda sun: _br_vs.valve_top_equilibrium(_br_model, _br_start, -5.0, 0.0, 0.0, sun) is None, ((0.0,), False), ((1e5,), True))
_br_table("a circuit round the valve settles at the hottest the tank is charged to, never without a bound",
          lambda: all(_br_math.isfinite(t) for t in _br_vs.valve_top_equilibrium(_br_tm.ThermalModel(
              _br_replace(_br_house, zone_groups=_br_bypass)), _br_start, -5.0, 0.0, 0.0, 0.0).zone_temperatures), ((), True))


def _bd_split(wood_c, buffer_c, curve_c=40.0, zone_c=20.0, margin=_br_vs.WOOD_TANK_MIN_MARGIN):
    """The wood tank's part of the draw, one time and in a batch's row."""
    row = _br_vs.wood_share(_br_np.array([wood_c, 60.0]), _br_np.array([buffer_c, 30.0]), curve_c, _br_np.array([zone_c, 20.0]), margin)
    return _br_round(_br_vs.wood_share(wood_c, buffer_c, curve_c, zone_c, margin)), _br_round(row[0])


_br_table("the wood tank gives all from the curve's own temperature up, a blend beside a hotter buffer, nothing at or under the zones, and all of it only where it is the hotter one under the curve",
          _bd_split, ((40.0, 40.0), (1.0, 1.0)), ((40.0, 60.0), (1.0, 1.0)), ((39.0, 41.0), (0.475, 0.475)), ((20.0, 60.0), (0.0, 0.0)), ((15.0, 60.0), (0.0, 0.0)),
          ((30.0, 40.0), (0.0, 0.0)), ((30.0, 20.0), (1.0, 1.0)), ((20.0, 30.0), (0.0, 0.0)), ((30.0, 60.0, 40.0, 40.0), (0.0, 0.0)),
          ((15.0, 60.0, 20.0, 20.0), (0.0, 0.0)), ((30.0, 20.0, 40.0, 20.0, 0.0), (1.0, 1.0)), ((30.0, 30.0, 40.0, 20.0, 0.0), (0.0, 0.0)))


def _bd_wood_part(wood_c, buffer_c):
    """What the wood tank gives of the groups' draw beside a buffer at ``buffer_c``, as a part of it."""
    got = _zone_delivery(_br_house, _br_np.full((1, 2), 20.0), (_br_np.array([buffer_c]), None if wood_c is None else _br_np.array([wood_c])), 40.0,
                                      _br_np.array([50.0]), 0.0, 0.25, None)
    part = float(_br_np.sum(got.wood_draw) / _br_np.sum(got.stores))
    return "none" if part == 0.0 else "all" if part > 0.999 else "a part" if part > 0.05 else part


_br_table("a hot wood tank gives the draw beside a buffer under the curve, and one no warmer than the zones leaves it to the buffer",
          _bd_wood_part, ((None, 45.0), "none"), ((60.0, 30.0), "all"), ((20.0, 45.0), "none"))


R.section("Batch D: what an interval's prices settle, and what the ledger books of them")

_ba_month = _R9F13_NOW.strftime("%Y-%m")
_ba_nan = float("nan")


def _ba_lines(ledger, *names):
    """The month's lines of ``names`` that were booked, as (kWh, money)."""
    lines = ledger.months.get(_ba_month, {}).get("lines", {})
    return {name: (_br_round(lines[name]["kwh"]), _br_round(lines[name]["sek"])) for name in names if name in lines}


# A stretch and its price.
def _ba_priced(surplus=None, spot=(1.0, 2.0, 1.5), **ask):
    """An hour of two halves at a spot of 1 and 2, a fee of 0.25 and scenario prices of 3 and 4, priced."""
    halves = tuple(_br_ledger.Piece(0.5, spot[i], 0.25, 3.0 + i, surplus) for i in (0, 1))
    return _br_ledger.SettledPart(_R9F13_NOW, 1.0, spot[2], 0.25, 3.5, halves).priced(**ask)


_br_table("a part is priced stretch by stretch with the fee on top, and at no number where its price is unknown",
          lambda case: _ba_priced(**case),
          (({},), ((0.5, 1.25, None), (0.5, 2.25, None))), (({"fee": False},), ((0.5, 1.0, None), (0.5, 2.0, None))),
          (({"scenario": True},), ((0.5, 3.25, None), (0.5, 4.25, None))),
          (({"surplus": 0.0},), ((0.5, 1.25, 0.0), (0.5, 2.25, 0.0))), (({"spot": (None, None, None)},), ((0.5, _ba_nan, None), (0.5, _ba_nan, None))),
          (({"surplus": 2.0, "spot": (None, 2.0, None)},), ((0.5, _ba_nan, 2.0), (0.5, 2.25, 2.0))))
_br_table("a constant draw pays each stretch by that stretch's own surplus, and has no covered share where no surplus was read",
          lambda triples: _br_ledger.drawn(triples, 1.0, 2.0),
          ((((0.5, 2.0, 1.0), (0.5, 4.0, 0.0)),), (2.75, 0.25)), ((((0.5, 2.0, None), (0.5, 4.0, None)),), (3.0, None)))
_br_table("a mean is weighed by the hours, and an unknown value leaves it unknown",
          _br_ledger._mean_of, (([1.0, 3.0], [0.25, 0.75]), 2.5), (([0.5, 0.5], [0.5, 0.25]), 0.5), (([None, 3.0], [0.5, 0.5]), None))


# The price rows of an interval.
def _ba_reads(*spots):
    """Price sources that know ``spots`` now, no fee, and a scenario price of the spot plus 1."""
    return _br_ledger.PriceReads(lambda starts: list(spots), lambda start, end: None, lambda spot, when: spot + 1.0)


def _ba_rows(spot, reads, steps=True):
    pending = {"when": 0, "spot_price": 7.0, "scenario_price": 8.0, "price_steps": [(0, spot, 0.5, None, 0.2)] if steps else []}
    return _br_ledger._rows_of(pending, reads)


_br_table("a price unknown when the plan was made is looked up once more; a known one stands, and a snapshot without price rows is its own one row",
          _ba_rows, ((None, _ba_reads(2.0)), [(0, 2.0, 0.5, 3.0, 0.2)]), ((1.0, _ba_reads(2.0)), [(0, 1.0, 0.5, None, 0.2)]),
          ((None, _ba_reads()), [(0, None, 0.5, None, 0.2)]), ((None, None), [(0, None, 0.5, None, 0.2)]), ((1.0, None, False), [(0, 7.0, 0.0, 8.0, None)]))


def _ba_parts(hours, second=3.0):
    """The parts of ``hours`` from now, at a spot of 1 for a quarter and ``second`` from there on: hours, spot and pieces."""
    pending = {"when": _R9F13_NOW, "price_steps": [(_br_min(15 * i), spot, 0.5, None, None) for i, spot in enumerate((1.0, second))]}
    return [(round(part.hours, 12), part.spot, len(part.pieces)) for part in _br_ledger.interval_parts(pending, hours)]


_br_table("a price holds from its own quarter's start until the next; an unknown price has a part of its own",
          _ba_parts, ((0.25,), [(0.25, 1.0, 1)]), ((0.5,), [(0.5, 2.0, 2)]), ((0.285, 1.0), [(0.285, 1.0, 2)]),
          ((0.5, None), [(0.25, 1.0, 1), (0.25, None, 1)]))


def _ba_paid(*parts):
    parts = [_br_ledger.SettledPart(
        _R9F13_NOW, hours, spot, fee, None, (_br_ledger.Piece(hours, spot, fee, None, None),)) for hours, spot, fee in parts]
    return _br_ledger.interval_paid_price({}, parts, 2.0)


_br_table("an interval's paid price is its parts' by the hours, fee included, and there is none where one part's spot or fee is unknown",
          _ba_paid, (((0.25, 1.0, 0.5), (0.75, 3.0, 0.5)), 3.0), (((0.25, 1.0, 0.5), (0.75, None, 0.5)), None), (((0.25, 1.0, None),), None))


_br_table("a draw costs its energy at the interval's paid price, and nothing is said where no draw was read or no price paid",
          lambda kw, fee: _br_ledger.interval_cost({}, [_br_ledger.SettledPart(_R9F13_NOW, 0.5, 1.0, fee, None, (_br_ledger.Piece(0.5, 1.0, fee, None, None),))], kw, 0.5),
          ((2.0, 0.25), 1.25), ((0.0, 0.25), 0.0), ((None, 0.25), None), ((2.0, None), None))


# What a settled interval books.
def _ba_settled(dt=0.5, before=False, **terms):
    ledger = _br_ledger.MonthlyLedger()
    if before:
        ledger.add(_R9F13_NOW, "savings_baseline", kwh=1.0, sek=1.0)
    booked = ledger.add_savings_settlement(_R9F13_NOW, baseline_kw=4.0, actual_kwh=1.0, spot=2.0, dt=dt, planned_kw=3.0,
                                           terms=_br_ledger.SettleTerms(**terms))
    return booked, _ba_lines(ledger, "savings_actual", *_br_ledger.SAVINGS_WOOD_FREE_LINES)


_ba_plan, _ba_actual = _br_ledger.SAVINGS_WOOD_FREE_LINES
_br_table("an interval no wood heated books its plan and its meter a second time, and one without a length still books its metered energy",
          lambda case: _ba_settled(**case),
          (({},), (True, {"savings_actual": (1.0, 2.0)})), (({"dt": 0.0},), (True, {"savings_actual": (1.0, 2.0)})),
          (({"wood_free": True},), (True, {"savings_actual": (1.0, 2.0), _ba_plan: (1.5, 3.0), _ba_actual: (1.0, 2.0)})))


def _ba_account(before):
    """Whether the month says its fuel is accounted for, once an interval settled."""
    ledger = _br_ledger.MonthlyLedger()
    if before:
        ledger.add(_R9F13_NOW, "savings_baseline", kwh=1.0, sek=1.0)
    settled = ledger.observe_spot_and_settle_savings(_R9F13_NOW, 2.0, {"baseline_kw": 4.0, "power": 3.0}, 1.0, 0.5)
    return settled, ledger.meta_mean(_ba_month, _br_ledger.FUEL_ACCOUNT_META)


_br_table("a month accounts for its fuel from its first settled interval on; one whose savings began without it never does",
          _ba_account, ((False,), (True, 1.0)), ((True,), (True, None)))


def _ba_old(basis):
    """Whether a stored month booked at ``basis`` is withheld as one of an older reference."""
    ledger = _br_ledger.MonthlyLedger()
    ledger.add(_R9F13_NOW, "savings_baseline", kwh=1.0, sek=1.0)
    ledger._entry(_R9F13_NOW, "meta", _br_ledger.REFERENCE_BASIS_META, {"sum": basis, "count": 1})
    return _br_ledger.build_savings_row(ledger, _ba_month, _br_min(60 * 24 * 40))["old_basis"]


# The basis is a figure in the users' stores: this row moves only with a new one.
_br_table("a stored month of the sixth reference states its saving, and one of any other is of an old basis",
          _ba_old, ((7.0,), False), ((6.0,), True), ((8.0,), True))


def _ba_memo(share):
    ledger = _br_ledger.MonthlyLedger()
    _br_ledger.book_priced(ledger, _R9F13_NOW, "savings_actual", 2.0, (1.5, share), 0.4)
    return _ba_lines(ledger, "savings_actual", "savings_actual" + _br_ledger.COVERED_SUFFIX)


_br_table("a line's covered energy is noted beside it at the export price, and nothing is noted where the sun covered none",
          _ba_memo, ((0.5,), {"savings_actual": (2.0, 3.0), "savings_actual_covered": (1.0, 0.4)}), ((0.0,), {"savings_actual": (2.0, 3.0)}),
          ((None,), {"savings_actual": (2.0, 3.0)}))

_ba_rod = _br_ledger.RESISTIVE_LINES[0]


def _ba_booked(surplus, spot=1.0, fee=0.5, rod=_ba_rod):
    """2 kWh drawn at 2 kW, half a kWh of it hot water and half a kWh the rod's: the fee, rod and surplus lines, and the costs told."""
    ledger = _br_ledger.MonthlyLedger()
    part = _br_ledger.SettledPart(_R9F13_NOW, 1.0, spot, fee, None, (_br_ledger.Piece(1.0, spot, fee, None, surplus),))
    costs = _br_ledger.book_metered(ledger, part, _br_ledger.Metered(2.0, 0.5, 0.25, (rod, 0.5 if rod else 0.0), 2.0), 1.0,
                                    {"pv_export_price": None if surplus is None else 0.4})
    return _ba_lines(ledger, "grid_fee", rod, _br_ledger.SURPLUS_LINE), {name: _br_round(cost) for name, cost in costs.items()}


_ba_all = lambda space, dhw, total: {"space_cost": space, "dhw_cost": dhw, "total_cost": total}
_br_table("metered energy books the fee on what was bought, the rod on its line and the sun's share at the export price, and an unpriced interval tells no cost",
          _ba_booked,
          ((None,), ({"grid_fee": (2.0, 1.0), _ba_rod: (0.5, 0.5)}, _ba_all(2.25, 0.75, 3.0))),
          ((0.0,), ({"grid_fee": (2.0, 1.0), _ba_rod: (0.5, 0.5)}, _ba_all(2.25, 0.75, 3.0))),
          ((1.0,), ({"grid_fee": (1.0, 0.5), _ba_rod: (0.5, 0.35), "surplus_covered": (1.0, 0.4)}, _ba_all(1.425, 0.475, 1.9))),
          ((2.0,), ({_ba_rod: (0.5, 0.2), "surplus_covered": (2.0, 0.8)}, _ba_all(0.6, 0.2, 0.8))),
          ((1.0, None), ({"grid_fee": (1.0, 0.5)}, {})), ((None, 1.0, 0.0, ""), ({}, _ba_all(1.5, 0.5, 2.0))))
_br_table("hours the sun covered whole are the sun's alone, hours it covered in part are shared, and hours it covered nothing of are none of its",
          lambda covered: _br_reasons(2.0, 0.0, _br_ledger.REASON_SOLAR_SURPLUS, covered),
          ((1.0,), [("solar_surplus", 2.0)]), ((0.75,), [("scheduled", 0.5), ("solar_surplus", 1.5)]), ((0.0,), [("scheduled", 2.0)]))


R.section("Batch D: a plan's price step by step, and the scenario's covered energy")


# Three steps at 1, 2 and 3, the heat 1, 0 and 2 kW, the hot water 1 kW in the first two.
def _ba_plan_of(surplus=(1.0, 5.0)):
    return SimpleNamespace(prices=[1.0, 2.0, 3.0], power_schedule=[1.0, 0.0, 2.0], dhw_power_schedule=[1.0, 1.0], pv_surplus=list(surplus),
                           pv_export_price=0.5, dhw_heating_cost="kept")


_br_table("a series is cut to the plan's steps, a short one is zero past its end, and none is zero all through",
          lambda values, n: _br_slots._aligned(values, n).tolist(),
          (([1.0, 2.0], 3), [1.0, 2.0, 0.0]), (([1.0, 2.0, 3.0], 2), [1.0, 2.0]), (([], 2), [0.0, 0.0]), ((None, 2), [0.0, 0.0]))
_br_table("the sun's share of a step is of both channels' draw together, never over the whole, and nothing past the surplus series",
          lambda surplus: _br_slots.solar_share(_ba_plan_of(surplus)), (((1.0, 5.0),), [0.5, 1.0, 0.0]), (((),), [0.0, 0.0, 0.0]))
_br_table("a plan carries the export price to the card only where it has a surplus",
          lambda surplus, price: _br_slots.price_basis(SimpleNamespace(pv_surplus=surplus, pv_export_price=price)),
          (([1.0], 0.12344), {"pv_export_price": 0.1234}), (([], 0.12344), {}), ((None, 0.12344), {}))
_br_table("a covered kWh costs the export price and a bought one the market's; without a surplus the prices are the market's",
          lambda surplus, space: _br_slots.paid_prices(_ba_plan_of(surplus), space),
          (((1.0, 5.0), None), [0.75, 0.5, 3.0]), (((1.0, 5.0), [0.0, 0.0, 0.0]), [0.5, 0.5, 3.0]), (((), None), [1.0, 2.0, 3.0]))
_br_table("a schedule costs its power times its price times the step's hours", _br_slots.spend, (([1.0, 2.0], [3.0, 4.0], 0.5), 5.5), (([], [], 0.5), 0.0))
_br_table("the hot water's cost is its own draw at the prices paid; without a surplus it is the planner's",
          lambda surplus: _br_slots.restate_dhw_cost(_ba_plan_of(surplus), 0.5).dhw_heating_cost, (((1.0, 5.0),), 0.625), (((),), "kept"))


# Two hours at a rate of 1 and 3, each line 4 kWh before them.
def _ba_filled(before=(4.0, 4.0, 4.0), covered=(0.0, 0.0), metered=1.0):
    ledger = _br_ledger.MonthlyLedger()
    _br_saved._apply_backfilled_totals(ledger, _R9F13_NOW, _ba_month, [(1.0, metered, 1.0), (3.0, metered, 1.0)], 2.0, before,
                                       [dict(zip(("kwh", "sek"), covered))] * 3)
    return list(_ba_lines(ledger, _br_saved.SCENARIO_BASELINE_LINE, _br_saved.SCENARIO_ACTUAL_LINE, _br_saved.SCENARIO_COMFORT_LINE).values())


_br_table("a filled-in line pays the hours' rates for what was bought and keeps the covered part's money; a line of nothing is booked but for the comfort's",
          lambda case: _ba_filled(**case),
          (({},), [(4.0, 8.0)] * 3), (({"covered": (2.0, 1.0)},), [(4.0, 5.0)] * 3), (({"covered": (6.0, 1.0)},), [(4.0, 1.0)] * 3),
          (({"covered": (0.0, 1.0)},), [(4.0, 8.0)] * 3), (({"before": (4.0, 0.0, 0.0), "covered": (2.0, 1.0)},), [(4.0, 5.0), (0.0, 0.0)]),
          (({"covered": (2.0, 1.0), "metered": 0.0},), [(4.0, 5.0), (0.0, 0.0), (4.0, 5.0)]))


def _ba_left(live_hours, live):
    """What stays of the baseline's 3 covered kWh at 1.5 in all, with ``live`` kWh at 0.5 in all booked live."""
    ledger = _br_ledger.MonthlyLedger()
    ledger.add(_R9F13_NOW, "savings_baseline" + _br_ledger.COVERED_SUFFIX, kwh=3.0, sek=1.5)
    ledger.add(_R9F13_NOW, _br_saved.SCENARIO_BASELINE_LINE + _br_ledger.COVERED_SUFFIX, kwh=live, sek=0.5)
    return _br_saved._pre_covered(ledger, _ba_month, live_hours)[0]


_br_table("the covered energy left to fill in is what live booking does not hold, never under none, and all of it where nothing was booked live",
          _ba_left, ((1.0, 1.0), {"kwh": 2.0, "sek": 1.0}), ((1.0, 4.0), {"kwh": 0.0, "sek": 1.0}), ((0.0, 1.0), {"kwh": 3.0, "sek": 1.5}))


R.section("Batch D: what an answer of the quick setup writes over a stored house")

import asyncio

from heatpump_optimizer import config_flow as _br_cf
import asyncio
from types import SimpleNamespace

from heatpump_optimizer import quick_setup as _ba_qs


def _ba_say(ask, *args):
    """What ``ask`` answers, a coroutine run to its end, or the name of what stopped it."""
    try:
        got = ask(*args)
        return asyncio.run(got) if asyncio.iscoroutine(got) else got
    except Exception as err:  # noqa: BLE001 - a stop is an answer here, and never the right one
        return f"stopped: {type(err).__name__}: {err}"


def _ba_table(name, ask, *rows):
    """One check over ``(arguments, wanted)`` rows; the rows that read otherwise are its detail."""
    wrong = [(args, got, want) for args, want in rows for got in (_ba_say(ask, *args),) if repr(got) != repr(want)]
    R.check(name, not wrong, repr(wrong)[:300])


def _ba_later(answer):
    """A coroutine function that answers what ``answer`` does."""
    async def later(*args, **kwargs):
        return answer(*args, **kwargs)
    return later


_ba_volume, _ba_wood = _br_const.CONF_BUFFER_TANK_VOLUME, _br_const.CONF_WOOD_TANK_VOLUME
_ba_top, _ba_bottom = _ba_qs.WOOD_PROBES
_ba_hot = {_br_const.CONF_DHW_ENABLED: True}
_ba_wooden = {**_ba_hot, _ba_wood: 750.0, _ba_top: "sensor.top"}


def _ba_changed(current, **answers):
    return _ba_qs.changed_answers({**_ba_qs.suggested_answers(current), _ba_top: current.get(_ba_top), **answers}, current)


_ba_table("a tank's answer is written where it differs from the stored house, as a store or the small default; the same answer writes nothing",
          lambda current, field, answer: _ba_changed(current, **{field: answer}),
          ((_ba_hot, "dhw_tank", False), {"dhw_enabled": False}), ((_ba_hot, "dhw_tank", True), {}),
          ((_ba_hot, "buffer_tank", True), {_ba_volume: 500.0}), (({**_ba_hot, _ba_volume: 750.0}, "buffer_tank", True), {}),
          (({**_ba_hot, _ba_volume: 750.0}, "buffer_tank", False), {_ba_volume: _br_const.DEFAULT_BUFFER_TANK_VOLUME}))
_ba_table("a no to the wood tank clears what is stored of it, a yes keeps it or gives it the default volume, and a probe left out is cleared alone",
          lambda current, answers: _ba_changed(current, **answers),
          ((_ba_wooden, {"wood_buffer_tank": False}), {_ba_wood: None, _ba_top: None}), ((_ba_wooden, {"wood_buffer_tank": True}), {}),
          ((_ba_hot, {"wood_buffer_tank": True}), {_ba_wood: _br_const.DEFAULT_WOOD_TANK_VOLUME}), ((_ba_hot, {"wood_buffer_tank": False}), {}),
          ((_ba_wooden, {"wood_buffer_tank": True, _ba_top: None}), {_ba_top: None}))


def _ba_reanswered(submitted, current=_ba_wooden):
    """None for a submit that writes nothing, else whether the hot water's flag is derived, and the changed answers."""
    got = _ba_qs.reanswer(submitted, current, _br_cf._QUESTIONNAIRE_DEFAULTS, lambda one, other: one == other)
    return got and ("dhw_enabled" in got[0], got[1])


_ba_table("a page sent back as shown writes nothing; a changed answer is written, the hot water's only where it is the one changed",
          _ba_reanswered, (({},), None), (({"dhw_tank": True, _ba_top: "sensor.top"},), None),
          (({"dhw_tank": False, _ba_top: "sensor.top"},), (True, {"dhw_enabled": False})), (({"buffer_tank": True, _ba_top: "sensor.top"},), (False, {_ba_volume: 500.0})),
          (({"heated_area_m2": 91.0},), (False, {})), (({"dhw_tank": True},), (False, {_ba_top: None})))


R.section("Batch D: which page a flow shows next, and what an option page saves")

_ba_token, _ba_price, _ba_source = _br_const.CONF_TIBBER_TOKEN, _br_const.CONF_PRICE_ENTITY, _br_const.CONF_PRICE_SOURCE


def _ba_flow(stored=None):
    """A setup flow, of a stored entry where ``stored`` is its data."""
    flow = _br_cf.HeatPumpOptimizerConfigFlow()
    flow.hass = FakeHass()
    flow._reconfigure_entry = None if stored is None else SimpleNamespace(data=stored, options={"b": 2})
    return flow


def _ba_keys(schema):
    return [str(getattr(key, "schema", key)) for key in schema.schema]


_ba_table("the first screens' fields are the weather, both price sources and the sensors, and none of the building's",
          lambda key: key in _ba_keys(_br_cf._first_screen_schema(FakeHass())), ((_br_const.CONF_WEATHER_ENTITY,), True), ((_ba_token,), True),
          ((_ba_price,), True), ((_br_const.CONF_INDOOR_TEMP_ENTITY,), True), ((_br_const.CONF_HEATED_AREA,), False))


async def _ba_after_user(source):
    page = await _ba_flow().async_step_user({"name": "House", _ba_source: source})
    return page["step_id"], _ba_keys(page["data_schema"])


_ba_table("the page after the first is the chosen price source's own, and asks for that source's field",
          _ba_after_user, (("tibber",), ("price_tibber", [_ba_token])), ((_br_const.PRICE_SOURCE_ENTITY,), ("price_sensor", [_ba_price])))
_ba_table("a flow over a stored entry has that entry's answers, and a fresh one none",
          lambda stored: _ba_flow(stored)._reconfigured, (({"a": 1, "b": 1},), {"a": 1, "b": 2}), ((None,), {}))


async def _ba_priced(submit, error, stored=None):
    """The fields and the refusal a price page shows, or the answers it hands on."""
    flow, real = _ba_flow(stored), _br_cf.scenario_offer.after_user_step
    flow._first_screen = {"name": "House"}
    _br_cf.scenario_offer.after_user_step = _ba_later(lambda _flow, answers: answers)
    try:
        page = await flow._price_page("price_tibber", _ba_token, _ba_price, submit, error)
    finally:
        _br_cf.scenario_offer.after_user_step = real
    return (_ba_keys(page["data_schema"]), page["errors"]) if "errors" in page else page


_ba_table("a price page goes on once its answer is accepted, comes back with a refusal, and shows the other source's field only where that one is stored",
          _ba_priced, ((None, None), ([_ba_token], {})), (({_ba_token: "t"}, None), {"name": "House", _ba_token: "t"}),
          (({_ba_token: "t"}, "cannot_connect"), ([_ba_token], {_ba_token: "cannot_connect"})),
          ((None, None, {_ba_price: "sensor.p"}), ([_ba_token, _ba_price], {})), ((None, None, {_ba_token: "t"}), ([_ba_token], {})))


async def _ba_overview(step, flow):
    """What the overview page is asked to show, and whether as the last one."""
    real = _br_cf._setup_overview_form
    _br_cf._setup_overview_form = _ba_later(lambda _flow, data, last_step=None: (data, last_step))
    try:
        return await step(flow, None)
    finally:
        _br_cf._setup_overview_form = real


_ba_options = _br_cf.HeatPumpOptimizerOptionsFlow
_ba_table("the overview shows the setup's answers as its last page, and the stored house among the options",
          _ba_overview, ((_br_cf.HeatPumpOptimizerConfigFlow.async_step_setup_overview, SimpleNamespace(_data={"a": 1})), ({"a": 1}, True)),
          ((_ba_options.async_step_setup_overview, SimpleNamespace(_current={"a": 1})), ({"a": 1}, None)))
_ba_table("an option page says its own figures from the stored house, and one without figures says none",
          lambda figures: _br_cf._registry_step("grid", figures)(SimpleNamespace(
              hass="hass", _current={"a": 1}, _shown=lambda current: {**current, "shown": True},
              _page=_ba_later(lambda step, submit, placeholders: (step, submit, placeholders))), {"x": 1}),
          ((None,), ("grid", {"x": 1}, None)), ((lambda hass, shown: (hass, shown),), ("grid", {"x": 1}, ("hass", {"a": 1, "shown": True}))))


def _ba_quick(submit):
    """Where a submit of the quick setup over a house with hot water ends."""
    return _ba_options.async_step_quick_setup(SimpleNamespace(
        _current=_ba_hot, _save=lambda options: ("closed", options), _parent_menu=_ba_later(lambda step: ("menu", step)),
        _save_or_menu=_ba_later(lambda written, answered: ("saved", written.get(_br_const.CONF_AFTER_SAVE), answered))), submit)


_ba_close = {_br_const.CONF_AFTER_SAVE: _br_const.AFTER_SAVE_CLOSE}
_ba_table("a changed quick setup is saved with the choice of what comes after; an unchanged one saves nothing and closes or goes back as chosen",
          _ba_quick, (({"dhw_tank": False, **_ba_close},), ("saved", _br_const.AFTER_SAVE_CLOSE, {"dhw_enabled": False})),
          (({"dhw_tank": False},), ("saved", None, {"dhw_enabled": False})), (({"dhw_tank": True, **_ba_close},), ("closed", {})),
          (({"dhw_tank": True},), ("menu", "quick_setup")))
_ba_table("a figure is the same setting whatever type a form gives it, and a switch is never the same as a number",
          _br_cf.same_setting, ((21.0, 21), True), (("a", "a"), True), (("21", 21), True), ((21.0, 22), False), ((True, True), True), ((True, 1), False))
_ba_grid = next(iter(_br_cf.grid_fee.SWEDEN_CATALOG))
_ba_table("a grid company's rules are written when it is chosen; one that was chosen already leaves the typed rules alone",
          lambda chosen, stored: _br_cf._apply_dso_catalog({_br_const.CONF_DSO_PRODUCT: chosen, _br_const.CONF_GRID_FEE_RULES: "typed"}, {}, stored)[
              _br_const.CONF_GRID_FEE_RULES] == "typed",
          ((_ba_grid, {}), False), ((_ba_grid, {_br_const.CONF_DSO_PRODUCT: _ba_grid}), True), (("none", {}), True))
_ba_table("a transfer fee under zero is refused on its own field, and one at zero is taken",
          lambda rules: _ba_options._grid_fee_errors(SimpleNamespace(hass=FakeHass()), {_br_const.CONF_GRID_FEE_RULES: rules}, {}),
          (("= -0.1",), {_br_const.CONF_GRID_FEE_RULES: "grid_fee_rules_negative"}), (("= 0",), {}), (("",), {}))
_ba_table("a page shows the stored house with the currency the running entry took, and none before it runs",
          lambda running: _ba_options._shown(SimpleNamespace(_entry=SimpleNamespace(runtime_data=running)), {"a": 1}),
          ((SimpleNamespace(currency="NOK"),), {"a": 1, _br_cf.ADOPTED_KEY: "NOK"}), ((None,), {"a": 1, _br_cf.ADOPTED_KEY: None}))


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


R.section("Batch D: what the readers of a plan, a record and a store make of what is missing")

import asyncio as _br_aio  # noqa: E402
from dataclasses import replace as _br_replace  # noqa: E402

import numpy as _br_np  # noqa: E402

from heatpump_optimizer import heat_curve as _bd_curve  # noqa: E402
from heatpump_optimizer import off_restore as _bd_kept  # noqa: E402
from heatpump_optimizer import plan_rows as _bd_plan  # noqa: E402
from heatpump_optimizer import room_history as _bd_history  # noqa: E402
from heatpump_optimizer import sensor as _bd_sensor  # noqa: E402
from heatpump_optimizer import sysid as _bd_sysid  # noqa: E402
from heatpump_optimizer import thermal_model as _bd_tm  # noqa: E402
from harness import FakeEntry as _BlEntry  # noqa: E402
from plants import _BrSwap, _br_answer, _br_rads, _br_slab, _br_start, _br_two  # noqa: E402

_bd_groups = _bd_tm.ThermalParameters(zone_groups=(_br_slab, _br_rads), mixing_valve_mode="manual", buffer_tank_volume=750.0)
_bd_single = _bd_tm.ThermalParameters(internal_gains=0.2)

_br_table("a plan with no horizon has no rows", _bd_plan.space_forecast, (({},), []))
_br_table("the next slot is the second where the first opens the plan, the first where it does not, and none where no other follows",
          lambda opens, count: _bd_sensor._next_slot_start({"t": [opens, "b"]}, [{"start": s} for s in ("a", "c")][:count]),
          (("a", 2), "c"), (("z", 2), "a"), (("a", 1), None), (("z", 1), "a"), (("z", 0), None))
_br_table("rooms no one has called for have no pairs", lambda: _bd_history.correlations({}).shape, ((), (0, 0)))
_br_table("a house of groups is held at rest by every group's own balance, and one of one zone by the house's",
          lambda params: _bd_sysid._held_equilibrium(_bd_tm.ThermalModel(params), 21.0, 0.0)[0].zone_temperatures is None, ((_bd_groups,), False), ((_bd_single,), True))


def _bd_written_ahead(runs):
    """Whether a curve's record stays written ahead of its send, and what it says, the step still running or not."""
    state, entry = {"target": 2.0}, _BlEntry()
    with _BrSwap(_bd_kept, async_save_state=lambda *_args: _br_answer(None)):
        return _br_aio.run(_bd_curve._saved_ahead(FakeHass(), entry, state, {"target": 1.0}, lambda: runs)), state


_br_table("a curve's record written ahead of its send stays while the step runs, and is put back where it ended meanwhile",
          _bd_written_ahead, ((True,), (True, {"target": 2.0})), ((False,), (False, {"target": 1.0})))

from heatpump_optimizer import optimizer as _bl_om  # noqa: E402
from heatpump_optimizer import published_plan as _bl_pub  # noqa: E402
from plants import _br_min  # noqa: E402


def _bl_flat(n, value=0.0):
    return _br_np.full(n, float(value))


_bl_plain = _bd_tm.ThermalParameters(mixing_valve_mode="manual", buffer_tank_volume=50.0)


def _bl_result(steps=2, **own):
    """A plan of ``steps`` half-hours, every series flat but the ones given."""
    return _bl_om.OptimizationResult(**{**dict(
        power_schedule=[1.0] * steps, room_temp_trajectory=[20.0] * (steps + 1), slab_temp_trajectory=[25.0] * (steps + 1),
        timestamps=[_br_min(30 * i) for i in range(steps)], prices=[1.0] * steps, predicted_cost=1.0, baseline_cost=1.0,
        predicted_savings=0.0, savings_percentage=0.0, optimal_setpoints=[20.0] * steps, status="optimal"), **own})


def _bl_forecast(rows):
    """The room sources' heat of a three-step solve, from a forecast of ``rows``."""
    kw = _bl_om._horizon_weather(_bl_om.ForecastSeries(prices=_bl_flat(3), outdoor_temps=_bl_flat(3), room_heat_kw=_br_np.array(rows)), 3).room_heat_kw
    return kw if kw is None else kw.tolist()


_br_table("the forecast heat of each zone's own source is taken as far as it reaches, never under nothing, and none after it",
          _bl_forecast, (([[1.0, -2.0], [0.0, 3.0]],), [[1.0, 0.0], [0.0, 3.0], [0.0, 0.0]]), (([[0.0, 0.0]],), None))


def _bl_on(own):
    """Whether the pump runs at each of three published steps."""
    return _bl_pub.plan_horizon(_bl_result(3, **own), params=_bl_plain, dt_hours=0.5, dhw_accuracy=SimpleNamespace(has_lead_history=lambda: False),
                                source_field={}, cooling=False)["heat_pump_on"]


_br_table("the pump runs at the steps the plan has a draw for and none after them, whatever its switch says there", _bl_on,
          (({},), [True] * 3), (({"power_schedule": [1.0, 0.0]},), [True, False, False]),
          (({"power_schedule": [1.0], "heat_pump_on_schedule": [False, True, True]},), [False] * 3))

from heatpump_optimizer import fabric_learning as _bl_fl  # noqa: E402
from heatpump_optimizer import learner_progress as _bl_lp, notifier as _bl_no  # noqa: E402

_br_table("a heat-loss fold waits for colder air, then for the dark", lambda air, sun: _bl_lp._loss_wait(_br_replace(_br_start, solar_radiation=sun), air),
          ((-5.0, 0.0), "colder"), ((20.0, 500.0), "darker"), ((20.0, 0.0), None))
_br_table("a zone has a row of its own once it learns", lambda splits: sorted(_bl_lp._split_rows(_br_start, _bd_groups, _br_probe, splits, {"zone_s": 0.1, "zone_r": 0.1})),
          (({"s": (3, None)},), ["zone_s"]), (({},), []))
_br_table("a plan too cold is told from the floor and the rooms, and nothing is without either", _bl_no._comfort,
          (({"min_temperature": None, "horizon": {"t": ["now"], "room": [18.0], "space_reason": [""]}},), None), (({"min_temperature": 20.0},), None), (({"min_temperature": 20.0, "horizon": {}},), {}))
_br_table("groups' losses anchor on their own sum, two floors' on the lower one at its ratio", lambda params: round(_bl_fl.house_heat_loss_anchor(params, 2.0), 6),
          ((_br_replace(_bd_groups, two_zone_enabled=True, upper_floor_heat_loss=0.3, lower_floor_heat_loss=0.1),), 0.4), ((_br_replace(_br_two, upper_floor_heat_loss=0.3),), 0.44))


def _bl_moved_losses(*now):
    """The level's count and the ratio of a zone whose losses are now ``now``; the solver of the new set finds its ratio out of bounds."""
    with _BrSwap(_bl_fl, reanchor_zone_losses=lambda *_a, **_k: (1.0, (1.0,), False, frozenset({0}))):
        got = _bl_fl.reanchor_zones((1.0, 40), {"r": (1.5, 30)}, (0.2, [0.1]), now, False)
    return got and (got[0][1], got[1])


_br_table("a zone's ratio stands while the losses it was learned against do, and one the new losses cannot express is reset with its count",
          _bl_moved_losses, ((0.2, [0.1]), None), ((0.2, [0.01]), (40, {"r": (1.0, 0)})))

from heatpump_optimizer import plan_rows as _bl_pr, room_history as _bl_rh, sensor as _bl_se  # noqa: E402
from heatpump_optimizer import store as _bl_st, sysid as _bl_sy, zone_groups as _bl_zg  # noqa: E402

_br_table("no plan has no rows in any of its attributes", lambda: [rows({}) for rows in (_bl_pr.schedule_rows, _bl_pr.dhw_schedule_rows, _bl_pr.space_forecast, _bl_pr.dhw_forecast)],
          ((), [[], [], [], []]))
_br_table("a hot-water row needs both its draw and its temperature",
          lambda: _bl_pr.dhw_schedule_rows({"t": [1, 2, 3], "dhw_power": [1.0, None, 2.0], "dhw_temp": [50.0, 50.0, None]}), ((), [{"time": 1, "dhw_power": 1.0, "dhw_temp": 50.0}]))


def _bl_twins(found):
    """What a room whose calling share stands beside another's is told, ``found`` the pair."""
    shares = _br_np.tile([0.0, 1.0], 400)
    with _BrSwap(_bl_rh, _step_pairs=lambda *_a: [(i, i + 1) for i in range(799)], _collinear=lambda *_a: found):
        return _bl_rh.separability(None, "a", [2000] * 800, {"a": shares, "b": shares}, None)


_br_table("a room that calls when another does is not told apart from it", _bl_twins, ((("b", 0.99),), {"code": "collinear", "with": "b", "r": 0.99}))


def _bl_reads(sensor, data):
    return sensor.native_value.fget(SimpleNamespace(coordinator=SimpleNamespace(data=data)))


_br_table("the schedule sensor counts the plan's steps, the hot-water one its periods where it draws at all, and tells none where none are published", _bl_reads,
          ((_bl_se.ScheduleSensor, {"horizon": {"schedule_steps": 4}}), "4 steps"), ((_bl_se.ScheduleSensor, {"horizon": {}}), "no schedule"), ((_bl_se.ScheduleSensor, None), "no schedule"),
          ((_bl_se.DHWScheduleSensor, {"horizon": {"t": ["2026-01-10T12:00:00+00:00"], "dhw_power": [None], "dhw_temp": [45.0]}}), "no schedule"), ((_bl_se.DHWScheduleSensor, {"horizon": {"t": ["2026-01-10T12:00:00+00:00"], "dhw_power": [1.0], "dhw_temp": [45.0]}}), None),
          ((_bl_se.DHWScheduleSensor, {"horizon": {"t": ["2026-01-10T12:00:00+00:00"], "dhw_power": [1.0], "dhw_temp": [45.0]}, "dhw_plan": {"slots": [1, 2]}}), "2 heating periods"))


def _bl_landed(kept):
    """Whether a store's document counts as read, and how often its owner is warned."""
    told = []

    async def done():
        return None
    with _BrSwap(_bl_st._LOGGER, warning=lambda *_a: told.append(1)):
        return _br_aio.run(_bl_st.QuarantiningStore.async_read_landed(SimpleNamespace(async_wait_for_read=done, keeps_document=lambda: kept, _store_key="k"))), len(told)


_br_table("a document that was not read refuses a factory reset with a warning, one that was says nothing", _bl_landed, ((True,), (False, 1)), ((False,), (True, 0)))


def _bl_steady(mode):
    """What the held groups of a house and their tank lose over what they are given, kW, the first one's air, and whether the tank is warmer than it."""
    params = _br_replace(_bd_groups, mixing_valve_mode=mode)
    model = _bd_tm.ThermalModel(params)
    state, heat = _bl_sy._held_groups(model, 20.0, -5.0)
    air = _br_np.array(state.zone_temperatures)
    lost = float(_br_np.sum(_bl_zg.zone_loss(model, [0.0], [0.0])[0] * (air + 5.0))) - params.internal_gains
    stood = params.buffer_tank_heat_loss_coefficient * (state.buffer_tank_temperature - params.buffer_room_temp) if mode == "manual" else 0.0
    return abs(round(lost + stood - heat, 6)), round(float(air[0]), 6), bool(state.buffer_tank_temperature > 20.0)


_br_table("a house of groups held at a temperature loses what it is given, behind a valve and without one", _bl_steady, (("manual",), (0.0, 20.0, True)), (("none",), (0.0, 20.0, True)))
_br_table("a house's plant weighs its groups where it has several, else its floors or its room",
          lambda params: round(_bl_sy.HousePlant.of_params(params).capacity, 6), ((_bd_groups,), 5.0), ((_br_two,), round(_br_two.upper_floor_thermal_mass + 4.0, 6)),
          ((_br_replace(_bd_groups, zone_groups=(_br_slab,), room_thermal_mass=7.0),), 7.0))
_br_table("a house of several groups has no fit of its own, and says so", lambda kind: _bl_sy.SystemIdentification.seed_from_plant(SimpleNamespace(), kind, _bd_groups),
          ((_bl_sy.KIND_FIT,), _bl_sy.ArmCause("zone_groups")), (("other",), None))


R.section("The pump's fault record (R11-OWNER-FAULT-TEXT)")
import asyncio as _fl_aio  # noqa: E402
import types as _fl_types  # noqa: E402
from datetime import datetime as _fl_dt, timezone as _fl_tz  # noqa: E402
from homeassistant.const import CONF_NAME as _FL_CONF_NAME, EVENT_HOMEASSISTANT_STOP as _FL_STOP  # noqa: E402
from homeassistant.helpers import storage as _fl_storage  # noqa: E402
from harness import FakeEntry as _fl_entry  # noqa: E402
from heatpump_optimizer import diagnostics as _fl_diag  # noqa: E402
from heatpump_optimizer import const as _FL_C  # noqa: E402
from heatpump_optimizer import fault_log as _fl  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _FlConfig  # noqa: E402
from heatpump_optimizer import replay_doc as _fl_rd  # noqa: E402
from heatpump_optimizer.store_schema import (
    admitted as _fl_storage_admitted,
)


def _fl_feed(readings, log=None):
    """``(seconds, [member states])`` readings into a record, through code_text and note."""
    log = log or _fl.Log(0)
    for t, states in readings:
        _fl.note(log, t, _fl.code_text(states))
    return log


# 1 and 2: rows from a single member.
_fl_one = _fl_feed([(0, ["OK"]), (10, ["E5"]), (50, ["OK"])])
_fl_null = _fl_feed([(0, ["OK"]), (40, ["OK"])])
R.check(
    "OK, E5, OK 40 s apart is one row of 40 s with E5; null control, OK then OK makes no row; "
    "ok, Ok and OK all read healthy",
    _fl_one.episodes == [[10, 50, "E5", False]] and _fl_one.open is None and _fl_null.episodes == []
    and _fl_null.open is None and all(_fl.code_text([w]) is None for w in ("ok", "Ok", "OK", " OK "))
    and _fl.note(_fl.Log(0), 5, None) is False and _fl.note(_fl.Log(0), 5, "E5") is True
    and _fl.note(_fl.Log(0, open=[1, "E5"]), 5, "E5") is False,
    f"{_fl_one.episodes} {_fl_null.episodes}",
)
_fl_two = _fl_feed([(0, ["E5"]), (10, ["E5, P3"])])
R.check(
    "E5 then E5, P3 closes the E5 row and opens the next at the same instant",
    _fl_two.episodes == [[0, 10, "E5", False]] and _fl_two.open == [10, "E5, P3"],
    f"{_fl_two.episodes} {_fl_two.open}",
)

# 3: several members, truncation.
_FL_B3 = "IPM protection (P6), 3x high discharge temp in 100 min (H6)"
_fl_gchv = _fl.code_text(["Low pressure (P3)", "OK", _FL_B3, "OK"])
_fl_many_items = [f"item {i} (E{i})" for i in range(30)]
_fl_many = _fl.code_text([", ".join(_fl_many_items)])
_fl_kept = _fl_many.rsplit(" +", 1)[0].split(", ")
_fl_long = "x" * 200 + " overheat (H9)" + "y" * 86
_fl_tail = _fl.code_text([_fl_long])
_fl_at = _fl.code_text(["a" * 79 + ", " + "b" * 79 + ", c"])
_fl_over = _fl.code_text(["a" * 79 + ", " + "b" * 80])
_fl_whole = _fl.code_text(["z" * 160])
R.check(
    "the 160-character budget is inclusive: two items joining to exactly 160 characters are both kept, "
    "one character more drops the second; a single item of exactly 160 is kept whole, without an ellipsis",
    _fl_at == "a" * 79 + ", " + "b" * 79 + " +1" and _fl_over == "a" * 79 + " +1" and _fl_whole == "z" * 160,
    f"{_fl_at[-6:]!r} {_fl_over[-6:]!r} {len(_fl_whole)}",
)
R.check(
    "two faulted GCHV members keep their items in slot order and the (P6) and (H6) names whole; "
    "30 items keep a whole-item prefix with +N counting the rest, within 168 characters; a single "
    "300-character item keeps its last 160 characters behind an ellipsis",
    _fl_gchv == "Low pressure (P3), " + _FL_B3
    and _fl_kept == _fl_many_items[:len(_fl_kept)] and _fl_many.endswith(f" +{30 - len(_fl_kept)}")
    and len(_fl_kept) < 30 and len(_fl_many) <= 168
    and _fl_tail == "…" + _fl_long[-160:] and len(_fl_tail) == 161,
    f"{_fl_gchv!r} {_fl_many!r} {len(_fl_many)} {_fl_tail[:12]!r}",
)

# 4 and 5: the flag slot's strict reading, and the text slot's decision.
R.check(
    "the flag slot: on and off on a binary sensor read as a flag fault and healthy; 2080 and 2080.0 "
    "give 0x0820; heating on a sensor fault slot is no reading (strict); null control, the same "
    "state on a binary_sensor reads through the flag path",
    _fl.flag_text("binary_sensor.f", "on") == ("flag", _fl.NO_CODE)
    and _fl.flag_text("binary_sensor.f", "off") == ("flag", None)
    and _fl.flag_text("sensor.f", "2080") == _fl.flag_text("sensor.f", "2080.0") == ("bitmap", "0x0820")
    and _fl.flag_text("sensor.f", "1.5") == ("flag", _fl.NO_CODE)
    and _fl.flag_text("sensor.f", "1") == ("bitmap", "0x0001")
    and _fl.flag_text("sensor.f", "-5") == ("bitmap", _fl.NO_CODE)
    and _fl.flag_text("sensor.f", "0") == ("bitmap", None)
    and _fl.flag_text("sensor.f", str(0xFFFFFFFF)) == ("bitmap", "0xFFFFFFFF")
    and _fl.flag_text("sensor.f", str(0x100000000)) == ("bitmap", _fl.NO_CODE)
    and _fl.flag_text("sensor.f", "heating") is None
    and _fl.flag_text("binary_sensor.f", "heating") == ("flag", _fl.NO_CODE),
    f"{_fl.flag_text('sensor.f', 'heating')} {_fl.flag_text('binary_sensor.f', 'heating')}",
)
R.check(
    "the text slot: heating and idle record nothing; defrosting and Unit in heat mode are recorded as codes",
    _fl.code_text(["heating"]) is None and _fl.code_text(["idle"]) is None
    and _fl.code_text(["defrosting"]) == "defrosting"
    and _fl.code_text(["Unit in heat mode"]) == "Unit in heat mode",
    f"{_fl.code_text(['defrosting'])}",
)
R.check(
    "an empty item between or after commas records nothing: E5, reads E5 and E5,,E6 reads E5, E6; "
    "null control, a lone comma is no item, so the member reads healthy",
    _fl.code_text(["E5,"]) == "E5" and _fl.code_text(["E5,,E6"]) == "E5, E6"
    and _fl.code_text([" , "]) is None and _fl.code_text(["E5, E6"]) == "E5, E6",
    f"{_fl.code_text(['E5,'])!r} {_fl.code_text(['E5,,E6'])!r} {_fl.code_text([' , '])!r}",
)

# 7: the ring and the tally.
_fl_ring = _fl.Log(0)
for _fl_i in range(250):
    _fl.note(_fl_ring, 100 * _fl_i, f"E{_fl_i % 40}")
    _fl.note(_fl_ring, 100 * _fl_i + 7 + _fl_i % 3, None)
R.check(
    "250 episodes keep the newest 200 and count 50 dropped; 40 texts tally 32 plus other, and the "
    "tallied seconds equal the sum over all 250 episodes",
    len(_fl_ring.episodes) == _fl.EPISODES_MAX == 200 and _fl_ring.dropped == 50
    and _fl_ring.episodes[0][0] == 5000
    and len(_fl_ring.codes) == 33 and _fl.OTHER in _fl_ring.codes
    and sum(c[0] for c in _fl_ring.codes.values()) == 250
    and sum(c[1] for c in _fl_ring.codes.values()) == sum(7 + i % 3 for i in range(250)),
    f"{len(_fl_ring.episodes)} {_fl_ring.dropped} {len(_fl_ring.codes)}",
)
_fl_back = _fl.Log(0, open=[100, "E5"])
_fl.note(_fl_back, 40, None)
_fl_fwd = _fl.Log(0, open=[100, "E5"])
_fl.note(_fl_fwd, 130, None)
R.check(
    "a reading stamped before the open row's start closes it at its start: zero seconds, never a "
    "negative row or tally; null control, a reading 30 s after the start closes a 30 s row",
    _fl_back.episodes == [[100, 100, "E5", False]] and _fl_back.codes == {"E5": [1, 0, 100]}
    and _fl_fwd.episodes == [[100, 130, "E5", False]] and _fl_fwd.codes == {"E5": [1, 30, 130]},
    f"{_fl_back.episodes} {_fl_back.codes} {_fl_fwd.episodes}",
)
_fl_short = _fl.loaded({**_fl.stored(_fl_ring), "episodes": [[1, 2, "E5"], [3, 4, "P3", False]]}, 77)
_fl_off = _fl.loaded({**_fl.stored(_fl_ring), "dropped": -1}, 77)
_fl_bare = _fl.loaded({"since_s": 5}, 77)
R.check(
    "the store round-trips the record and declares every field; a row of the wrong shape is dropped "
    "alone; a field outside its declaration starts the record afresh at the load's time",
    _fl.stored(_fl.loaded(_fl.stored(_fl_ring), 1)) == _fl.stored(_fl_ring)
    and _fl_storage_admitted("fault_log", _fl.stored(_fl_ring))
    and _fl_short.episodes == [[3, 4, "P3", False]] and _fl_short.since_s == 0
    and _fl_off.episodes == [] and _fl_off.since_s == 77 and _fl_off.codes == {}
    and (_fl_bare.since_s, _fl_bare.dropped, _fl_bare.episodes, _fl_bare.open) == (5, 0, [], None),
    f"{_fl_short.episodes} {_fl_off.since_s}",
)
_FL_ROWS = [[i, i + 1, "E5", False] for i in range(250)]
_fl_big = _fl.loaded({**_fl.stored(_fl_ring), "episodes": _FL_ROWS}, 77)
_fl_cap = _fl.loaded({**_fl.stored(_fl_ring), "episodes": _FL_ROWS[:200]}, 77)
R.check(
    "a stored document of 250 rows, which the store's declaration admits, loads as its newest 200; "
    "null control, a document of exactly 200 rows loads whole",
    _fl_storage_admitted("fault_log", {**_fl.stored(_fl_ring), "episodes": _FL_ROWS})
    and _fl_big.episodes == _FL_ROWS[-200:] and _fl_cap.episodes == _FL_ROWS[:200],
    f"{len(_fl_big.episodes)} {_fl_big.episodes[0]} {len(_fl_cap.episodes)}",
)


# 6: the listener, the save limiter, stop, unload and restart, through async_setup.
class _FlHass(FakeHass):
    """Runs the record's save tasks on the test's loop, as Home Assistant does."""

    def async_create_task(self, coro):
        return _fl_aio.get_running_loop().create_task(coro)


_FL_CLOCK = [1000.0]
_fl.time = _fl_types.SimpleNamespace(monotonic=lambda: _FL_CLOCK[0])
_FL_T0 = _fl_dt(2026, 11, 1, tzinfo=_fl_tz.utc)
_FL_TEXT = {_FL_C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.fd"]}


def _fl_state(text, seconds):
    return FakeState(text, last_updated=_fl_dt.fromtimestamp(_FL_T0.timestamp() + seconds, _fl_tz.utc))


async def _fl_fire(hass, entity_id, text, seconds):
    for ids, action in list(getattr(hass, "state_listeners", [])):
        if entity_id in ids:
            action(_fl_types.SimpleNamespace(data={"entity_id": entity_id, "new_state": _fl_state(text, seconds)}))
    for _ in range(3):
        await _fl_aio.sleep(0)


def _fl_key(entry):
    return f"heatpump_optimizer_{entry.entry_id}_fault_log"


async def _fl_flaps(entry_id, min_s):
    _fl.SAVE_MIN_S, saved_min = min_s, _fl.SAVE_MIN_S
    try:
        hass, entry = _FlHass({"sensor.fd": _fl_state("OK", 0)}), _fl_entry(entry_id=entry_id)
        await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT), _spawn_on(hass))
        for k in range(120):
            _FL_CLOCK[0] += 1.0
            await _fl_fire(hass, "sensor.fd", "E5" if k % 2 == 0 else "OK", k + 1)
        timers = list(getattr(hass, "timers", []))
        _FL_DELAYS[entry_id] = [delay for delay, _a in timers]
        for _delay, action in timers:
            action(None)
        for _ in range(3):
            await _fl_aio.sleep(0)
        doc = _fl_json.loads(_fl_storage._DISK.get(_fl_key(entry), "{}"))
        saves = _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0)
        live = _fl.stored(_fl._RECORDS[entry].log)
        _FL_CLOCK[0] += 61.0
        await _fl_fire(hass, "sensor.fd", "P3", 200)
        _FL_AFTER[entry_id] = _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0) - saves
        return saves, doc.get("data", doc), live
    finally:
        _fl.SAVE_MIN_S = saved_min


_FL_DELAYS, _FL_AFTER = {}, {}
_fl_saves, _fl_last_doc, _fl_live = _fl_aio.run(_fl_flaps("fl_flap", _fl.SAVE_MIN_S))
_fl_saves0, _, _ = _fl_aio.run(_fl_flaps("fl_flap_null", 0.0))
R.check(
    "120 flaps in 120 s write at most 3 saves, the last state saved by the deferred timer; null "
    "control, with the limiter's window at zero every one of the 120 opens and closes is a save",
    1 <= _fl_saves <= 3 and _fl_last_doc == _fl_live and len(_fl_live["episodes"]) == 60
    and _fl_saves0 == 120 and _FL_DELAYS["fl_flap"] == [_fl.SAVE_MIN_S - 1.0] == [59.0]
    and _FL_AFTER["fl_flap"] == 1,
    f"saves={_fl_saves} null={_fl_saves0} rows={len(_fl_live['episodes'])}",
)


async def _fl_restart():
    hass, entry = _FlHass({"sensor.fd": _fl_state("OK", 0)}), _fl_entry(entry_id="fl_restart")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT), _spawn_on(hass))
    await _fl_fire(hass, "sensor.fd", "E5", 30)
    unavailable_open = None
    await _fl_fire(hass, "sensor.fd", "unavailable", 40)
    unavailable_open = list(_fl._RECORDS[entry].log.open or [])
    stops = hass.bus.listeners_for(_FL_STOP)
    before = _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0)
    for stop in stops:
        await stop(None)
    _FL_STOPPED.extend([_fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0) - before, len(hass.state_listeners)])
    hass2, entry2 = _FlHass({"sensor.fd": _fl_state("E5", 30)}), _fl_entry(entry_id="fl_restart")
    await _fl.async_setup(hass2, entry2, _FlConfig.from_mapping(_FL_TEXT), _spawn_on(hass2))
    continued = _fl._RECORDS[entry2].log
    return len(stops), unavailable_open, continued.open, continued.episodes


_FL_STOPPED = []
_fl_stops, _fl_unav, _fl_cont_open, _fl_cont_rows = _fl_aio.run(_fl_restart())
_FL_S30 = int(_FL_T0.timestamp()) + 30
R.check(
    "unavailable mid-episode does not close the row; open, the stop event, then a reload whose first "
    "read is the same code: the row continues with its original start",
    _fl_stops == 1 and _fl_unav == [_FL_S30, "E5"] and _fl_cont_open == [_FL_S30, "E5"] and _fl_cont_rows == []
    and _FL_STOPPED == [1, 0],
    f"stops={_fl_stops} unavailable={_fl_unav} open={_fl_cont_open} rows={_fl_cont_rows}",
)


async def _fl_unload():
    hass, entry = _FlHass({"sensor.fd": _fl_state("OK", 0)}), _fl_entry(entry_id="fl_unload")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT), _spawn_on(hass))
    _FL_CLOCK[0] += 1000.0
    await _fl_fire(hass, "sensor.fd", "P3", 10)
    action = hass.state_listeners[0][1]
    await _fl.async_close(entry)
    await _fl.async_close(entry)
    saves = _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0)
    action(_fl_types.SimpleNamespace(data={"entity_id": "sensor.fd", "new_state": _fl_state("OK", 20)}))
    for _ in range(3):
        await _fl_aio.sleep(0)
    rec = _fl._RECORDS[entry]
    return (saves, _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0), rec.log.open, rec.log.episodes,
            hass.state_listeners, getattr(hass, "timers", []))


_fl_ul = _fl_aio.run(_fl_unload())
R.check(
    "open, then unload, then an event fired after close: no row and no save, the listener is gone "
    "and a second close saves nothing",
    _fl_ul[0] == _fl_ul[1] == 2 and _fl_ul[2] == [int(_FL_T0.timestamp()) + 10, "P3"] and _fl_ul[3] == []
    and _fl_ul[4] == [] and _fl_ul[5] == [],
    f"{_fl_ul}",
)


async def _fl_failed_setup(failed):
    """An open row closed inside the save window, the entry's end, a second setup, one event."""
    hass, entry = _FlHass({"sensor.fd": _fl_state("OK", 0)}), _fl_entry(entry_id=f"fl_failed_{failed}")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT), _spawn_on(hass))
    _FL_CLOCK[0] += 1000.0
    await _fl_fire(hass, "sensor.fd", "P3", 5)
    await _fl_fire(hass, "sensor.fd", "OK", 6)  # deferred: only the entry's end saves this row
    if not failed:  # the unload path: async_unload_entry closes, then Home Assistant runs the callbacks
        await _fl.async_close(entry)
    # A setup that raises after fault_log's runs only the entry's on_unload callbacks.
    for unload in list(entry._on_unload):
        unload()
    entry._on_unload.clear()
    left = len(hass.state_listeners), len(getattr(hass, "timers", []))
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT), _spawn_on(hass))  # no yield first
    restored = [list(r) for r in _fl._RECORDS[entry].log.episodes]
    for _ in range(3):
        await _fl_aio.sleep(0)
    _FL_CLOCK[0] += 1000.0
    before = _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0)
    await _fl_fire(hass, "sensor.fd", "E5", 10)
    return (*left, restored, len(hass.state_listeners),
            _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0) - before)


_fl_fs = _fl_aio.run(_fl_failed_setup(True))
_fl_fs_null = _fl_aio.run(_fl_failed_setup(False))
_FL_P3 = [[int(_FL_T0.timestamp()) + 5, int(_FL_T0.timestamp()) + 6, "P3", False]]
R.check(
    "a setup that fails after the record's (only the entry's on_unload callbacks run) releases the "
    "listener and the deferred save, and its last save lands before the next setup loads: that setup "
    "holds the P3 row watched to its end, one listener, and one event is one save; null control, the "
    "unload path (close, then the callbacks) reads the same, the callbacks releasing nothing twice",
    _fl_fs == _fl_fs_null == (0, 0, _FL_P3, 1, 1),
    f"failed={_fl_fs} unload={_fl_fs_null}",
)


async def _fl_late():
    hass, entry = _FlHass({"sensor.fd": _fl_state("P3", 5)}), _fl_entry(entry_id="fl_late")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT), _spawn_on(hass))
    await _fl.async_close(entry)
    hass2, entry2 = _FlHass({"sensor.fd": _fl_state("OK", 500)}), _fl_entry(entry_id="fl_late")
    await _fl.async_setup(hass2, entry2, _FlConfig.from_mapping(_FL_TEXT), _spawn_on(hass2))
    await _fl_fire(hass2, "sensor.fd", "E5", 600)
    await _fl_fire(hass2, "sensor.fd", "OK", 640)
    return _fl._RECORDS[entry2].log


_fl_late_log = _fl_aio.run(_fl_late())
R.check(
    "a stored P3 whose first read after a restart is OK closes at that read, marked late; the next row, "
    "watched from start to end, is not",
    _fl_late_log.open is None
    and _fl_late_log.episodes == [[int(_FL_T0.timestamp()) + 5, int(_FL_T0.timestamp()) + 500, "P3", True],
                                  [int(_FL_T0.timestamp()) + 600, int(_FL_T0.timestamp()) + 640, "E5", False]],
    f"{_fl_late_log.episodes}",
)


async def _fl_members():
    states = {"sensor.b1": _fl_state("OK", 0), "sensor.b3": _fl_state(_FL_B3, 0)}
    hass, entry = _FlHass(dict(states)), _fl_entry(entry_id="fl_members")
    config = {_FL_C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.b1", "sensor.b3"]}
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(config), _spawn_on(hass))
    await _fl.async_close(entry)
    hass2, entry2 = _FlHass(dict(states)), _fl_entry(entry_id="fl_members")
    await _fl.async_setup(hass2, entry2, _FlConfig.from_mapping(config), _spawn_on(hass2))
    return _fl._RECORDS[entry2].log


_fl_mem = _fl_aio.run(_fl_members())
R.check(
    "a restart whose first member reads OK and second still carries the code continues the row: the "
    "slot is read whole, never its first member alone",
    _fl_mem.episodes == [] and _fl_mem.open == [int(_FL_T0.timestamp()), _FL_B3],
    f"{_fl_mem.episodes} {_fl_mem.open}",
)


async def _fl_none():
    hass, entry = _FlHass({}), _fl_entry(entry_id="fl_none")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping({}), _spawn_on(hass))
    return _fl.diagnostics_view(entry), getattr(hass, "state_listeners", []), hass.bus.listeners


_fl_no = _fl_aio.run(_fl_none())
R.check(
    "no fault source: no record, no listener, no stop hook, no store, and the section is null",
    _fl_no == (None, [], []) and _fl_key(_fl_entry(entry_id="fl_none")) not in _fl_storage._DISK,
    f"{_fl_no}",
)


async def _fl_view():
    hass, entry = _FlHass({"binary_sensor.alarm": _fl_state("off", 0)}), _fl_entry(entry_id="fl_view")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping({_FL_C.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.alarm"}), _spawn_on(hass))
    await _fl_fire(hass, "binary_sensor.alarm", "on", 60)
    await _fl_fire(hass, "binary_sensor.alarm", "off", 90)
    rec = _fl._RECORDS[entry]
    rec.log.episodes.append([int(_FL_T0.timestamp()) + 100, int(_FL_T0.timestamp()) + 160, "Pumphouse", False])
    rec.log.codes["Pumphouse"] = [1, 60, int(_FL_T0.timestamp()) + 160]
    return _fl.diagnostics_view(entry)


_fl_v = _fl_aio.run(_fl_view())
_fl_private = frozenset(_fl_diag._private_values([{_FL_CONF_NAME: "Pumphouse"}, {}]))
_fl_red = _fl_diag._without_values({"fault_log": _fl_v}, _fl_private)["fault_log"]
R.check(
    "the flag slot's section: source flag, the 30 s row with a null code, newest last; a code text "
    "equal to the entry's name comes out redacted, row and tally key alike, while E-codes are kept",
    _fl_v["source"] == "flag" and _fl_v["entities"] == ["binary_sensor.alarm"]
    and _fl_v["episodes"][0]["seconds"] == 30 and _fl_v["episodes"][0]["code"] is None
    and _fl_v["episodes"][0]["start"] == _fl_dt.fromtimestamp(_FL_T0.timestamp() + 60, _fl_tz.utc).isoformat()
    and len("Pumphouse") >= _fl_rd.LEAK_MIN_CHARS
    and _fl_red["episodes"][1]["code"] != "Pumphouse" and "Pumphouse" not in _fl_red["codes"]
    and _fl_v["open"] is None and _fl_v["dropped"] == 0 and set(_fl_v["codes"]) == {"Pumphouse"},
    f"{_fl_v} {_fl_red}",
)

async def _fl_bitmap():
    hass, entry = _FlHass({"sensor.fault_code": _fl_state("0", 0)}), _fl_entry(entry_id="fl_bitmap")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping({_FL_C.CONF_HEAT_PUMP_FAULT_ENTITY: "sensor.fault_code"}), _spawn_on(hass))
    await _fl_fire(hass, "sensor.fault_code", "2080", 10)
    mid = list(_fl._RECORDS[entry].log.open or [])
    await _fl_fire(hass, "sensor.fault_code", "heating", 20)
    held = list(_fl._RECORDS[entry].log.open or [])
    await _fl_fire(hass, "sensor.fault_code", "0", 30)
    return mid, held, _fl.diagnostics_view(entry)


_fl_bm_mid, _fl_bm_held, _fl_bm = _fl_aio.run(_fl_bitmap())
_FL_S10 = int(_FL_T0.timestamp()) + 10
R.check(
    "a sensor fault slot reading a register: 2080 opens a 0x0820 row, heating mid-episode is no reading "
    "and leaves it open, 0 closes it after 20 s; the section names the source bitmap",
    _fl_bm_mid == _fl_bm_held == [_FL_S10, "0x0820"] and _fl_bm["source"] == "bitmap"
    and [(e["seconds"], e["code"]) for e in _fl_bm["episodes"]] == [(20, "0x0820")],
    f"{_fl_bm_mid} {_fl_bm_held} {_fl_bm}",
)

async def _fl_edges():
    hass, entry = _FlHass({"sensor.fd": _fl_state("OK", 0)}), _fl_entry(entry_id="fl_edges")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT), _spawn_on(hass))
    rec = _fl._RECORDS[entry]
    rec.saved_at = _FL_CLOCK[0] - (_fl.SAVE_MIN_S - 1.0)
    _fl._request_save(rec)
    delays = [delay for delay, _a in getattr(hass, "timers", [])]

    class _Refusing:
        async def async_save(self, data):
            raise OSError("disk full")

    rec.store = _Refusing()
    await _fl._save(rec)
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping({}), _spawn_on(hass))
    return delays, _fl.diagnostics_view(entry)


_fl_edge_delays, _fl_edge_view = _fl_aio.run(_fl_edges())
R.check(
    "one second before the save window ends a change waits one second, never saves at once; a save that "
    "raises is logged, not raised; setting the entry up again with no fault slot drops the old record",
    _fl_edge_delays == [1.0] and _fl_edge_view is None,
    f"{_fl_edge_delays} {_fl_edge_view}",
)


async def _fl_v1(version):
    """A record an install saved at store ``version``, then a setup whose first read is the same code."""
    hass, entry = _FlHass({"sensor.fd": _fl_state("E5", 900)}), _fl_entry(entry_id=f"fl_v{version}")
    _fl_storage._DISK[_fl_key(entry)] = _fl_json.dumps(
        _fl.stored(_fl.Log(7, source="text", episodes=[[1, 2, "P3", False]], open=[100, "E5"],
                           codes={"P3": [1, 1, 2]})))
    _fl_storage._VERSIONS[_fl_key(entry)] = version
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT), _spawn_on(hass))
    log = _fl._RECORDS[entry].log
    await _fl.async_close(entry)
    return log.since_s, log.episodes, log.open, _fl_storage._VERSIONS[_fl_key(entry)]


_fl_v1_read = _fl_aio.run(_fl_v1(1))
_fl_v2_read = _fl_aio.run(_fl_v1(2))
R.check(
    "a fault record saved at store version 1 loads whole and saves back at 1: its row, its open E5 "
    "continued by an E5 read, its start; null control, a document stamped version 2 is refused, so the "
    "record starts afresh with the E5 opened at the read",
    _fl_v1_read == (7, [[1, 2, "P3", False]], [100, "E5"], 1)
    and _fl_v2_read[1] == [] and _fl_v2_read[2] == [int(_FL_T0.timestamp()) + 900, "E5"]
    and _fl_v2_read[0] != 7,
    f"v1={_fl_v1_read} v2={_fl_v2_read}",
)

_fl_now_real = _fl._now_s
_fl._now_s = lambda: 5000  # noqa: E731
_fl_entry_key = _fl_entry(entry_id="fl_skew")
try:
    _fl._RECORDS[_fl_entry_key] = _fl._Record(
        None, None, "text", ["sensor.fd"], _fl.Log(4000, source="text", open=[5300, "E5"]), spawn=_spawn_on(None))
    _fl_skew = _fl.diagnostics_view(_fl_entry_key)["open"]
    _fl._RECORDS[_fl_entry_key].log.open = [4970, "E5"]
    _fl_skew_null = _fl.diagnostics_view(_fl_entry_key)["open"]
finally:
    _fl._now_s = _fl_now_real
R.check(
    "an open row stamped 300 s after the view's clock (a state's last_changed ahead of this host) shows "
    "0 open seconds, never a negative span; null control, one stamped 30 s before shows 30",
    _fl_skew["seconds"] == 0 and _fl_skew["code"] == "E5" and _fl_skew_null["seconds"] == 30,
    f"{_fl_skew} {_fl_skew_null}",
)

# 9: the prefill rows (the device route's roles are pinned in W1067-G7b-1's table above).
_fl_dev = {"sensor.rw_fault_description": FakeState("OK"), "binary_sensor.rw_fault_alarm": FakeState("off")}
_fl_dev_roles = {
    _FL_C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: _fl_mp.ResolvedRole(("sensor.rw_fault_description",)),
    _FL_C.CONF_HEAT_PUMP_FAULT_ENTITY: _fl_mp.ResolvedRole(("binary_sensor.rw_fault_alarm",)),
}
_fl_dev_snap = _fl_mp.snapshot(_fl_dev.get, _fl_dev_roles)
_fl_gchv_snap = _fl_mp.snapshot({"binary_sensor.hp_alarm": FakeState("off")}.get, _fl_mp.candidates("hp"))
_fl_set = {_FL_C.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.mine",
           _FL_C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.mine"]}
R.check(
    "pre-fill: a signed Tuya device suggests a one-member text list and its fault binary sensor; a GCHV "
    "prefix suggests binary_sensor.<p>_alarm and no text slot; null controls, slots already set are not "
    "suggested, and a device whose records lack the signature resolves neither",
    {k: v for k, v in _fl_mp.infer(_fl_dev_snap, {}).items() if "fault" in k} == {
        _FL_C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.rw_fault_description"],
        _FL_C.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.rw_fault_alarm"}
    and {k: v for k, v in _fl_mp.infer(_fl_gchv_snap, {}).items() if "fault" in k} == {
        _FL_C.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.hp_alarm"}
    and not any("fault" in k for k in _fl_mp.infer(_fl_dev_snap, _fl_set))
    and not any("fault" in k for k in _fl_dp.resolve(_fl_records(drop={
        f"{_FL_SLUG}_T4", f"{_FL_SLUG}_Tin", f"{_FL_SLUG}_night_mode", f"{_FL_SLUG}_DHWSET"}))),
    f"{_fl_mp.infer(_fl_dev_snap, {})} {_fl_mp.infer(_fl_gchv_snap, {})}",
)

# The entry's own path: setup subscribes, the download carries the section, unload saves.
async def _fl_entry_path(entry_id, options):
    hass = FakeHass({"sensor.fd": FakeState("E5")})
    _fl_seed_prices(hass)
    entry = FakeEntry(data=_FL_LC_DATA, options=options, entry_id=entry_id)
    await _fl_setup_entry(_fl_integ, hass, entry)
    diag = await _fl_diag.async_get_config_entry_diagnostics(hass, entry)
    unloaded = await _fl_unload_entry(_fl_integ, hass, entry)
    doc = _fl_json.loads(_fl_storage._DISK.get(_fl_key(entry), "null") or "null")
    return diag["coordinator"].get("fault_log", "missing"), unloaded, doc


_fl_ep_view, _fl_ep_ok, _fl_ep_doc = _fl_aio.run(
    _fl_entry_path("fl_entry", {_FL_C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.fd"]}))
_fl_ep_null = _fl_aio.run(_fl_entry_path("fl_entry_none", {}))
R.check(
    "through async_setup_entry: the download's coordinator.fault_log shows the open E5 read at setup, and "
    "async_unload_entry saves it; null control, an entry with no fault slot has a null section and no store",
    _fl_ep_ok and _fl_ep_view["source"] == "text" and _fl_ep_view["open"]["code"] == "E5"
    and (_fl_ep_doc or {}).get("data", _fl_ep_doc or {}).get("open", [None, None])[1] == "E5"
    and _fl_ep_null[0] is None and _fl_ep_null[1] and _fl_ep_null[2] is None,
    f"view={_fl_ep_view} doc={_fl_ep_doc} null={_fl_ep_null}",
)

# 10: a synthetic day (no install data): one multi-hour P3 and twelve sub-minute E5s.
_fl_day = [(0, ["OK"]), (2 * 3600, ["P3"]), (6 * 3600, ["OK"])]
for _fl_h in range(8, 20):
    _fl_day += [(_fl_h * 3600 + 600, ["E5"]), (_fl_h * 3600 + 640, ["OK"])]


def _fl_state_at(t):
    return next(s for at, s in reversed(_fl_day) if at <= t)


_fl_events = _fl_feed(_fl_day)
_fl_cycles = _fl_feed([(t, _fl_state_at(t)) for t in range(0, 86400, 1800)])
R.check(
    "a synthetic day of one 4-hour P3 and twelve 40-second E5s gives 13 rows and an E5 tally of 12; "
    "null control, sampling the same day once per 30-minute cycle, today's path, sees at most 2",
    len(_fl_events.episodes) == 13 and _fl_events.codes["E5"][0] == 12 and _fl_events.codes["P3"][1] == 4 * 3600
    and _fl_events.codes["E5"][2] == 19 * 3600 + 640
    and len(_fl_cycles.episodes) <= 2,
    f"events={len(_fl_events.episodes)} cycles={len(_fl_cycles.episodes)}",
)

R.section("R11-SEAM-cycle-reporting: how a failure is reported (D1-s3-05, D1-s3-06, D1-s3-07, D10-s1-01, D7-s2-03)")
import ast as _cr_ast  # noqa: E402
import asyncio as _cr_aio  # noqa: E402
import logging as _cr_logging  # noqa: E402
import pathlib as _cr_path  # noqa: E402
from dataclasses import replace as _cr_replace  # noqa: E402
from types import SimpleNamespace as _CrNS  # noqa: E402

from harness import FakeEntry as _CrEntry  # noqa: E402
from homeassistant.exceptions import ServiceValidationError as _CrSVE  # noqa: E402
from homeassistant.helpers.update_coordinator import UpdateFailed as _CrUF  # noqa: E402
from heatpump_optimizer import coordinator as _cr_cm  # noqa: E402
from heatpump_optimizer import diagnostics as _cr_diag  # noqa: E402
from heatpump_optimizer import early_cutoff as _cr_ec  # noqa: E402
from heatpump_optimizer import optimizer as _cr_opt  # noqa: E402
from heatpump_optimizer import services as _cr_svc  # noqa: E402
from heatpump_optimizer import store as _cr_store  # noqa: E402

_CR_PKG = _cr_path.Path(_cr_cm.__file__).parent
_CR_CFG = {"tibber_token": "x", "price_source": "tibber", "weather_entity": "weather.home",
           "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}


class _CrLog(_cr_logging.Handler):
    """Every record the package logs, as (level, message, carries a traceback)."""

    def __init__(self):
        super().__init__(_cr_logging.DEBUG)
        self.rows = []

    def emit(self, record):
        self.rows.append((record.levelname, record.getMessage(), record.exc_info is not None))

    def count(self, level, needle, *, traced=None):
        return sum(1 for lv, msg, tb in self.rows
                   if lv == level and needle in msg and (traced is None or tb == traced))

    def above_debug(self):
        return [r for r in self.rows if r[0] != "DEBUG"]


def _cr_logged(fn):
    log, logger = _CrLog(), _cr_logging.getLogger(_cr_cm.__name__.rsplit(".", 1)[0])
    old = logger.level
    logger.addHandler(log)
    logger.setLevel(_cr_logging.DEBUG)
    try:
        fn()
    finally:
        logger.removeHandler(log)
        logger.setLevel(old)
    return log


def _cr_coord():
    return Coord(FakeHass(), _CrEntry(data=dict(_CR_CFG)))


class _CrStore:
    """A store whose save fails while ``fail`` is set; ``saved`` holds what landed."""

    def __init__(self):
        self.fail, self.saved = True, []

    async def async_wait_for_read(self):
        return None

    async def async_save(self, data):
        if self.fail:
            raise OSError("disk full")
        self.saved.append(data)


# -- D1-s3-05: a persistently failing save is reported once per outage ------
_cr_st, _cr_landed = _CrStore(), []


def _cr_held_run():
    for fail in (True, True, True, False, True):
        _cr_st.fail = fail
        _cr_landed.append(_cr_aio.run(_cr_store.save_held(
            _cr_st, "probe store", lambda: _cr_st.async_save({"k": 1}))))


_cr_held = _cr_logged(_cr_held_run)
_cr_ok_st, _cr_ok_st.fail = _CrStore(), False
_cr_ok = _cr_logged(lambda: _cr_aio.run(_cr_store.save_held(
    _cr_ok_st, "probe store", lambda: _cr_ok_st.async_save({"k": 1}))))
R.check(
    "D1-s3-05: a save failing on three passes logs one ERROR with its traceback, DEBUG while it "
    "holds, Resolved on the save that lands, and ERROR again when it recurs; it never raises; "
    "null control, a save that lands logs nothing above DEBUG",
    _cr_landed == [False, False, False, True, False]
    and _cr_held.count("ERROR", "Could not persist probe store: disk full", traced=True) == 2
    and _cr_held.count("DEBUG", "Still: Could not persist probe store") == 2
    and _cr_held.count("INFO", "Resolved: persist probe store") == 1
    and len(_cr_held.above_debug()) == 3 and _cr_ok.above_debug() == [] and _cr_ok_st.saved == [{"k": 1}],
    f"landed={_cr_landed} rows={_cr_held.rows} ok={_cr_ok.rows}",
)

# A payload builder that raises is held like a failing save, not raised into the cycle.
_cr_bug_st = _CrStore()
_cr_bug_st.fail = False
_cr_bug = _cr_logged(lambda: _cr_landed.append(_cr_aio.run(_cr_store.save_held(
    _cr_bug_st, "probe payload", lambda: _cr_bug_st.async_save({"k": 1 / 0})))))
R.check(
    "D1-s3-05: a payload builder that raises is held as the store's failure (ERROR with its "
    "traceback), not raised into the caller, and nothing is saved",
    _cr_landed[-1] is False and _cr_bug_st.saved == []
    and _cr_bug.count("ERROR", "Could not persist probe payload: division by zero", traced=True) == 1,
    f"{_cr_bug.rows}",
)

# A production persist handler, driven with its store failing on every pass.
_cr_led = _cr_coord()
_cr_led._ledger_store = _CrStore()
_cr_led_log = _cr_logged(lambda: [_cr_aio.run(_cr_led._async_save_ledger()) for _ in range(3)])
_cr_led._ledger_store.fail = False
_cr_led_ok = _cr_logged(lambda: _cr_aio.run(_cr_led._async_save_ledger()))
R.check(
    "D1-s3-05: the coordinator's ledger save failing on three cycles logs one ERROR (it was DEBUG "
    "on every cycle), and the save that lands logs Resolved and stores the ledger",
    _cr_led_log.count("ERROR", "Could not persist ledger", traced=True) == 1
    and len(_cr_led_log.above_debug()) == 1
    and _cr_led_ok.count("INFO", "Resolved: persist ledger") == 1
    and len(_cr_led._ledger_store.saved) == 1 and "ledger" in _cr_led._ledger_store.saved[0],
    f"fail={_cr_led_log.rows} ok={_cr_led_ok.rows}",
)


def _cr_save_sites():
    """Each store save call in the package: (file, line, how a failure is reported).

    ``held``: inside a callable handed to ``store.save_held``. ``propagates``: under no
    broad handler, so a failure reaches the caller. ``swallowed``: under a broad handler
    with neither, the shape D1-s3-05 found at every persist handler.
    """
    out = []
    for path in sorted(_CR_PKG.glob("*.py")):
        if path.name == "store.py":  # the store's own wrappers of the base class's save
            continue
        tree = _cr_ast.parse(path.read_text())
        parents = {c: p for p in _cr_ast.walk(tree) for c in _cr_ast.iter_child_nodes(p)}
        handed = set()  # the callables handed to save_held: lambdas, and local defs by name
        for call in _cr_ast.walk(tree):
            if isinstance(call, _cr_ast.Call) and getattr(call.func, "id", None) == "save_held":
                arg = call.args[2]
                handed.add(arg if isinstance(arg, _cr_ast.Lambda) else ("def", arg.id, parents[call]))
        for call in _cr_ast.walk(tree):
            fn = call.func if isinstance(call, _cr_ast.Call) else None
            if not (isinstance(fn, _cr_ast.Attribute) and fn.attr in ("async_save", "async_save_if_changed")):
                continue
            if isinstance(fn.value, _cr_ast.Name) and fn.value.id == "self":  # a method's own wrapper
                continue
            how, node = "propagates", call
            while node in parents:
                node = parents[node]
                if node in handed or (isinstance(node, _cr_ast.AsyncFunctionDef) and any(
                        h[0] == "def" and h[1] == node.name for h in handed if isinstance(h, tuple))):
                    how = "held"
                    break
                if isinstance(node, _cr_ast.Try) and any(
                        h.type is None or _cr_ast.unparse(h.type) in ("Exception", "BaseException")
                        for h in node.handlers):
                    how = "swallowed"
                    break
            out.append((path.name, call.lineno, how))
    return out


_cr_sites = _cr_save_sites()
_cr_by = {how: [s for s in _cr_sites if s[2] == how] for how in ("held", "propagates", "swallowed")}
R.check(
    "D1-s3-05 census: every store save in the package is held through save_held or propagates to "
    "its caller, none swallowed under a broad handler; precondition, the census finds the 18 "
    "persist handlers persist_seams.py enumerated at the merge base, each now held",
    _cr_by["swallowed"] == [] and len(_cr_by["held"]) >= 18
    and {f for f, _, _ in _cr_by["held"]} >= {
        # the pump duty record's save lives in arbiter_record.py, moved out of pump_arbiter.py
        "arbiter_record.py", "away.py", "boost.py", "coordinator.py", "debugger.py", "dhw_learning.py",
        "duty_switch.py", "legionella.py", "notifier.py", "off_restore.py", "room_record.py"},
    f"{_cr_by}",
)

# -- D1-s3-06: the update cycle's generic arm logs a persisting failure once ---
_cr_up = _cr_coord()
_cr_up_outcomes = []


async def _cr_noop(*_a, **_k):
    return None


async def _cr_broken(*_a, **_k):
    raise RuntimeError("sensor bus down")


def _cr_update_run():
    for first in (False, False, True):  # two cycles, then a setup-time refresh
        _cr_up._skip_solve_once = first
        try:
            _cr_aio.run(_cr_up._async_update_data())
            _cr_up_outcomes.append("ok")
        except _CrUF as err:
            _cr_up_outcomes.append(err.translation_key)


for _cr_name in ("_fetch_tibber_prices", "_fetch_weather_forecast", "_fetch_solar_forecast",
                 "_async_learn_price_shape"):
    setattr(_cr_up, _cr_name, _cr_noop)
_cr_up._update_current_state = _cr_broken


def _cr_retry_run():
    """Two cycles and a setup-time refresh, then a setup retry: a new coordinator, same entry."""
    global _cr_up
    _cr_update_run()
    first = _cr_up
    _cr_aio.run(first.async_shutdown())
    _cr_up = Coord(first.hass, first.entry)
    for _name in ("_fetch_tibber_prices", "_fetch_weather_forecast", "_fetch_solar_forecast",
                  "_async_learn_price_shape"):
        setattr(_cr_up, _name, _cr_noop)
    _cr_up._update_current_state = _cr_broken
    _cr_up._skip_solve_once = True
    try:
        _cr_aio.run(_cr_up._async_update_data())
    except _CrUF as err:
        _cr_up_outcomes.append(err.translation_key)


_cr_up_log = _cr_logged(_cr_retry_run)
_cr_up._update_current_state = _cr_noop
_cr_up._build_data_dict = lambda: {"recovered": True}


def _cr_recover_run():
    _cr_up._skip_solve_once = True
    _cr_up_outcomes.append(_cr_aio.run(_cr_up._async_update_data()))
    _cr_up._update_current_state = _cr_broken
    _cr_update_run()


_cr_rec_log = _cr_logged(_cr_recover_run)
R.check(
    "D1-s3-06 / #4468: an unexpected failure logs its traceback at DEBUG and emits no WARNING/ERROR "
    "before raising translated UpdateFailed (Home Assistant logs the failure once and recovery once)",
    _cr_up_outcomes[:4] == ["update_failed"] * 4
    and len(_cr_up_log.above_debug()) == 0
    and _cr_up_log.count("DEBUG", "Error updating Heat Pump Optimizer: sensor bus down", traced=True) == 4
    and isinstance(_cr_up_outcomes[4], dict) and _cr_up_outcomes[4].get("recovered") is True
    and len(_cr_rec_log.above_debug()) == 0
    and _cr_rec_log.count("DEBUG", "Error updating Heat Pump Optimizer: sensor bus down", traced=True) == 3,
    f"outcomes={_cr_up_outcomes} first={_cr_up_log.rows} recover={_cr_rec_log.rows}",
)


class _CrHaLog(_cr_logging.Handler):
    """The integration's and Home Assistant's own records above DEBUG, by level."""

    def __init__(self):
        super().__init__(_cr_logging.INFO)
        self.levels = []

    def emit(self, record):
        self.levels.append(record.levelname)


def _cr_refresh_levels(coord, fail, recover):
    """The levels logged by two failed ``async_refresh`` calls, then by the one that succeeds."""
    for name in ("_fetch_weather_forecast", "_fetch_solar_forecast", "_async_learn_price_shape"):
        setattr(coord, name, _cr_noop)
    coord._build_data_dict = lambda: {"recovered": True}
    log, package = _CrHaLog(), _cr_logging.getLogger("heatpump_optimizer")
    before = package.level
    package.addHandler(log)
    package.setLevel(_cr_logging.INFO)
    try:
        fail()
        for _ in range(2):
            coord._skip_solve_once = True
            _cr_aio.run(coord.async_refresh())
        loss, log.levels = log.levels, []
        recover()
        coord._skip_solve_once = True
        _cr_aio.run(coord.async_refresh())
        return loss, log.levels, coord.last_update_success
    finally:
        package.removeHandler(log)
        package.setLevel(before)


_cr_bus = _cr_coord()
_cr_bus._fetch_tibber_prices = _cr_noop
_cr_price = Coord(FakeHass(), _CrEntry(data={**_CR_CFG, **_FL_LC_DATA}))
_cr_price._update_current_state = _cr_noop
_cr_refreshed = {
    "unexpected": _cr_refresh_levels(
        _cr_bus, lambda: setattr(_cr_bus, "_update_current_state", _cr_broken),
        lambda: setattr(_cr_bus, "_update_current_state", _cr_noop)),
    "price": _cr_refresh_levels(
        _cr_price, lambda: None, lambda: _fl_seed_prices(_cr_price.hass)),
}
# The recovered source fails again while its last prices still cover now.
def _cr_price_repairs():
    return [notice_key(issue[1]) for issue in _cr_price.hass.issues if notice_key(issue[1]) == "price_feed_stale"]


_cr_standing = []
_cr_bridged = _cr_refresh_levels(
    _cr_price, lambda: _cr_price.hass.states.set("sensor.prices", FakeState("unavailable")),
    lambda: (_cr_standing.extend(_cr_price_repairs()), _fl_seed_prices(_cr_price.hass)))
R.check(
    "#4468: an outage the published prices bridge never fails the refresh, so the integration itself "
    "logs one WARNING and one recovery INFO, and the repair it raised is gone with the outage",
    _cr_bridged == (["WARNING"], ["INFO"], True)
    and _cr_standing == ["price_feed_stale"] and _cr_price_repairs() == [],
    f"{_cr_bridged!r} standing={_cr_standing} after={_cr_price_repairs()}",
)
R.check(
    "#4468: through DataUpdateCoordinator.async_refresh(), two cycles lost to an unexpected error, or to "
    "a price source with nothing published, log one ERROR, and the recovery one INFO",
    all(got == (["ERROR"], ["INFO"], True) for got in _cr_refreshed.values()), f"{_cr_refreshed!r}",
)

# -- D1-s3-07: a broad handler that swallows leaves a record ------------------
_cr_best = _CrNS(x=[0.5])
_cr_restart_log = _cr_logged(lambda: _cr_landed.append(_cr_opt._lbfgsb_restart(
    _cr_best, lambda x, *a: (_ for _ in ()).throw(RuntimeError("objective blew up")),
    [(0.0, 1.0)], (), 5, None)))
_cr_sum_coord = _CrNS(_accuracy=_CrNS(summary=lambda: 1 / 0))
_cr_sum_log = _cr_logged(lambda: _cr_landed.append(
    _cr_cm.CoordinatorDiagnostics.of(_cr_sum_coord).learner_summaries))
_cr_view_log = _cr_logged(lambda: _cr_landed.append(
    _cr_diag._never_breaks(lambda c: 1 / 0, None)))
R.check(
    "D1-s3-07: the L-BFGS-B restart, a learner summary and a diagnostics view that raise keep "
    "their fallbacks (the start's point, 'summary unavailable', 'unavailable') and now each "
    "leave a DEBUG record carrying the traceback; nothing above DEBUG",
    _cr_landed[-3] is _cr_best and _cr_landed[-2] == {"accuracy": "summary unavailable"}
    and _cr_landed[-1] == "unavailable"
    and all(log.count("DEBUG", "", traced=True) >= 1 and log.above_debug() == []
            for log in (_cr_restart_log, _cr_sum_log, _cr_view_log)),
    f"restart={_cr_restart_log.rows} summary={_cr_sum_log.rows} view={_cr_view_log.rows}",
)

# _capture_diagnosis_inputs: a state that cannot be copied is no evidence (None), a weather
# read that raises records wind 0.0; each now leaves a DEBUG record.
_cr_dx = _cr_coord()
_cr_dx_state = _cr_dx._ctx._current_state
_cr_dx._ctx = _cr_replace(_cr_dx._ctx, _current_state=object())
_cr_dx_none_log = _cr_logged(lambda: _cr_landed.append(_cr_dx._capture_diagnosis_inputs()))
_cr_dx._ctx = _cr_replace(_cr_dx._ctx, _current_state=_cr_dx_state)
_cr_dx._current_weather = lambda: (_ for _ in ()).throw(RuntimeError("no weather"))
_cr_dx_wind_log = _cr_logged(lambda: _cr_landed.append(_cr_dx._capture_diagnosis_inputs()))
R.check(
    "D1-s3-07: diagnosis inputs whose state cannot be copied are None, and a weather read that "
    "raises records the plan's wind as 0.0; each leaves a DEBUG record with its traceback",
    _cr_landed[-2] is None and isinstance(_cr_landed[-1], dict)
    and _cr_landed[-1]["planned"]["wind_speed"] == 0.0
    and _cr_dx_none_log.count("DEBUG", "Diagnosis inputs not captured", traced=True) == 1
    and _cr_dx_wind_log.count("DEBUG", "Diagnosis wind not captured", traced=True) == 1,
    f"none={_cr_landed[-2]!r} wind={_cr_landed[-1] if isinstance(_cr_landed[-1], str) else 'dict'} "
    f"logs={_cr_dx_none_log.rows} {_cr_dx_wind_log.rows}",
)

# diagnosis.attribute: a baseline the model cannot simulate is no report (None), recorded.
from heatpump_optimizer import diagnosis as _cr_dg  # noqa: E402


def _cr_attribute():
    try:
        return _cr_dg.attribute(_CrNS(simulate_step=lambda *a, **k: 1 / 0), _cr_dx_state, {}, {}, 21.0)
    except Exception as err:  # a mutant that runs on without its baseline fails the check
        return repr(err)


_cr_dg_log = _cr_logged(lambda: _cr_landed.append(_cr_attribute()))
R.check(
    "D1-s3-07 seam rule: a diagnosis whose baseline cannot be simulated is no report (None), and "
    "leaves a DEBUG record with its traceback",
    _cr_landed[-1] is None and _cr_dg_log.count("DEBUG", "Diagnosis baseline not simulated", traced=True) == 1,
    f"{_cr_landed[-1]!r} {_cr_dg_log.rows}",
)


def _cr_silent(path, func):
    """The broad handlers of ``func`` in ``path`` that neither raise nor call anything logging."""
    tree = _cr_ast.parse((_CR_PKG / path).read_text())
    fns = [n for n in _cr_ast.walk(tree) if isinstance(n, (_cr_ast.FunctionDef, _cr_ast.AsyncFunctionDef))
           and n.name == func]
    assert len(fns) == 1, (path, func, len(fns))
    broad = [h for n in _cr_ast.walk(fns[0]) if isinstance(n, _cr_ast.Try) for h in n.handlers
             if h.type is None or _cr_ast.unparse(h.type) in ("Exception", "BaseException")]
    silent = [h.lineno for h in broad if not any(
        isinstance(c, (_cr_ast.Raise,)) or (isinstance(c, _cr_ast.Call) and "_LOGGER" in _cr_ast.unparse(c.func))
        for c in _cr_ast.walk(_cr_ast.Module(body=h.body, type_ignores=[])))]
    return len(broad), silent


_CR_SILENT_SEAMS = [  # D1-s3-07's seven, and the evidence fallbacks D1-s3-07's seam rule returns
    ("coordinator.py", "_record_accuracy"), ("coordinator.py", "_capture_diagnosis_inputs"),
    ("coordinator.py", "of"), ("diagnostics.py", "_coordinator_snapshot"),
    ("diagnostics.py", "_never_breaks"), ("optimizer.py", "_lbfgsb_restart"),
    ("coordinator.py", "_stored_fuse_advisor"), ("thermal_learning.py", "track_comfort"),
    ("optimizer.py", "_solver_status"),
    ("config_flow.py", "_omit_unstored_computed"),
    ("config_flow.py", "_prefilled_values"), ("diagnosis.py", "attribute"),
]
_cr_silent_found = {s: _cr_silent(*s) for s in _CR_SILENT_SEAMS}
R.check(
    "D1-s3-07 census: each named handler's function holds a broad handler (precondition: the seam "
    "is where the census reads it) and none of them is silent",
    all(n >= 1 and silent == [] for n, silent in _cr_silent_found.values()),
    f"{_cr_silent_found}",
)

# -- D10-s1-01: set_away refuses a return time that neither clears nor parses --
_CR_BAD_RETURNS = ["18:00", "tomorrow", "2026-13-01T10:00:00", "not a date", "25:99", " x "]
_CR_GOOD_RETURNS = [None, "", "unknown", "unavailable", "2026-07-12T18:00:00+00:00", "2026-07-12 18:00"]


class _CrAwayCoord:
    def __init__(self):
        self.calls = []

    async def async_set_away(self, **kwargs):
        self.calls.append(kwargs)


_cr_away_coord = _CrAwayCoord()
_cr_loaded = _cr_svc._loaded_coordinators
_cr_svc._loaded_coordinators = lambda hass, target_entry=None: [("e1", _cr_away_coord)]
_cr_refused = []
try:
    for _cr_raw in _CR_BAD_RETURNS + _CR_GOOD_RETURNS:
        try:
            _cr_aio.run(_cr_svc.handle_set_away(FakeHass(), _CrNS(data={"active": True, "return_time": _cr_raw})))
        except _CrSVE as _cr_err:
            _cr_refused.append((_cr_raw, _cr_err.translation_key, _cr_err.translation_placeholders))
finally:
    _cr_svc._loaded_coordinators = _cr_loaded
R.check(
    "D10-s1-01: set_away refuses each of six return times that neither clear nor parse with the "
    "translated away_invalid_return_time, before any write; null control, the clearing values and "
    "two parseable times reach the coordinator unchanged",
    [r[0] for r in _cr_refused] == _CR_BAD_RETURNS
    and all(k == "away_invalid_return_time" and p == {"return_time": str(raw)} for raw, k, p in _cr_refused)
    and [c["return_time"] for c in _cr_away_coord.calls] == _CR_GOOD_RETURNS,
    f"refused={_cr_refused} calls={_cr_away_coord.calls}",
)

# -- R11-MUTPIN-services: set_away needs a field, and forwards exactly the fields sent --
_cr_away_schema = {}
for _cr_name, _cr_data in (("empty", {}), ("active", {"active": True}), ("return_time", {"return_time": None})):
    try:
        _cr_away_schema[_cr_name] = _cr_svc.SERVICE_SCHEMA_SET_AWAY(_cr_data)
    except _cr_svc.vol.Invalid as _cr_err:
        _cr_away_schema[_cr_name] = f"Invalid: {_cr_err}"
R.check(
    "set_away's schema refuses a call carrying neither active nor return_time; null control, "
    "each field alone passes through unchanged",
    str(_cr_away_schema["empty"]).startswith("Invalid: at least one of active or return_time")
    and _cr_away_schema["active"] == {"active": True}
    and _cr_away_schema["return_time"] == {"return_time": None},
    f"{_cr_away_schema}",
)
_cr_away_fwd = _CrAwayCoord()
_cr_svc._loaded_coordinators = lambda hass, target_entry=None: [("e1", _cr_away_fwd)]
try:
    for _cr_data in ({"active": False}, {"active": True}, {"return_time": None},
                     {"active": True, "return_time": None}):
        _cr_aio.run(_cr_svc.handle_set_away(FakeHass(), _CrNS(data=_cr_data)))
finally:
    _cr_svc._loaded_coordinators = _cr_loaded
R.check(
    "set_away hands the coordinator exactly the fields the call carried: active alone (False and "
    "True), return_time alone, and both",
    _cr_away_fwd.calls == [{"active": False}, {"active": True}, {"return_time": None},
                           {"active": True, "return_time": None}],
    f"calls={_cr_away_fwd.calls}",
)

# -- R11-MUTPIN-services: apply_topology fills a missing tank volume only when it enables hot water --
_CR_VOL, _CR_DHW_ON = _cr_svc.CONF_DHW_TANK_VOLUME, _cr_svc.CONF_DHW_ENABLED
_CR_TOPO_ROWS = [
    # (row, the call's dhw field, entry data extra, entry options, want volume option, want dhw option)
    ("dhw on, no volume anywhere", {"dhw": True}, {}, {}, _cr_svc.DEFAULT_DHW_TANK_VOLUME, True),
    ("dhw on, volume in options", {"dhw": True}, {}, {_CR_VOL: 150.0}, 150.0, True),
    ("dhw on, volume in data only", {"dhw": True}, {_CR_VOL: 120.0}, {}, None, True),
    ("dhw off, no volume anywhere", {"dhw": False}, {}, {}, None, False),
    ("dhw off, volume in options", {"dhw": False}, {}, {_CR_VOL: 150.0}, 150.0, False),
    ("no dhw field (null control)", {}, {}, {}, None, None),
]
_cr_topo_got = []
_cr_loaded_entries = _cr_svc._loaded_entries
try:
    for _cr_row, _cr_field, _cr_extra, _cr_opts, _cr_want_vol, _cr_want_on in _CR_TOPO_ROWS:
        _cr_t_entry = _CrEntry(data={**_FL_LC_DATA, **_cr_extra}, options=dict(_cr_opts))
        _cr_written = []
        _cr_t_hass = _CrNS(config_entries=_CrNS(
            async_update_entry=lambda entry, options, _w=_cr_written: _w.append(dict(options))))
        _cr_svc._loaded_entries = lambda hass, target_entry=None, _e=_cr_t_entry: [_e]
        _cr_aio.run(_cr_svc.handle_apply_topology(
            _cr_t_hass, _CrNS(data={"layout": "no_valve", **_cr_field})))
        _cr_out = _cr_written[0] if len(_cr_written) == 1 else {}
        _cr_topo_got.append((_cr_row, len(_cr_written), _cr_out.get(_CR_VOL), _cr_out.get(_CR_DHW_ON)))
finally:
    _cr_svc._loaded_entries = _cr_loaded_entries
R.check(
    "apply_topology writes the default tank volume only when the call enables hot water and no "
    "volume is configured in options or data; disabling hot water writes no volume, and a call "
    "without a dhw field touches neither key",
    _cr_topo_got == [(r[0], 1, r[4], r[5]) for r in _CR_TOPO_ROWS],
    f"{_cr_topo_got}",
)

# -- D7-s2-03 / ADR-003: a change publishes a new context; the held cutoff reads it --
_cr_ctx = _cr_coord()
_cr_old = _cr_ctx._ctx
_cr_old_cfg = (_cr_old._opt_config.target_temp, _cr_old._opt_config.comfort_weight)
_cr_aio.run(_cr_ctx.async_set_target_temperature(_cr_old_cfg[0] + 1.0))
_cr_mid = _cr_ctx._ctx
_cr_ctx._comfort_weight = lambda: _cr_old_cfg[1] + 2.0
_cr_ctx._apply_comfort_weight()
R.check(
    "D7-s2-03: a target change and a comfort-weight change each publish a new context; a holder of "
    "the old context keeps the values it was handed (it saw both edits through the shared config)",
    (_cr_old._opt_config.target_temp, _cr_old._opt_config.comfort_weight) == _cr_old_cfg
    and _cr_mid is not _cr_old and _cr_mid._opt_config.target_temp == _cr_old_cfg[0] + 1.0
    and _cr_mid._opt_config.comfort_weight == _cr_old_cfg[1]
    and _cr_ctx._ctx is not _cr_mid and _cr_ctx._ctx._opt_config.comfort_weight == _cr_old_cfg[1] + 2.0
    and _cr_ctx._ctx._opt_config.target_temp == _cr_old_cfg[0] + 1.0,
    f"old={_cr_old._opt_config.target_temp, _cr_old._opt_config.comfort_weight} "
    f"mid={_cr_mid._opt_config.target_temp, _cr_mid._opt_config.comfort_weight} "
    f"live={_cr_ctx._ctx._opt_config.target_temp, _cr_ctx._ctx._opt_config.comfort_weight}",
)

# ADR-003's stale-holder acceptance: the cutoff armed with the coordinator's own inputs,
# then a published change, judges the next reading on the replaced configuration.
_cr_held_ec = _cr_ec.CutoffState()
_cr_now = datetime.now(timezone.utc)
# A plan colder than any comfort target, so the target is what sets the threshold.
_cr_ctx._optimization_result = _CrNS(timestamps=[_cr_now - timedelta(minutes=15), _cr_now + timedelta(minutes=15)],
                                     room_temp_trajectory=[5.0, 5.0, 5.0])
_cr_aio.run(_cr_ec.arm(_cr_held_ec, _cr_ctx.arbiter_inputs, None, lambda _f: None, entry=_cr_ctx.entry, spawn=_spawn_on(_cr_ctx.hass)))


def _cr_threshold():
    """The held cutoff's threshold now; a mutant that drops the config fails the check below."""
    try:
        return _cr_ec.threshold(_cr_held_ec.wiring.inputs(), _cr_now)
    except AttributeError as err:
        return repr(err)


_cr_before = _cr_threshold()
_cr_cfg_now = _cr_ctx._ctx._opt_config
_cr_ctx._ctx.publish_config(_cr_ctx, comfort_temp_day=_cr_cfg_now.comfort_temp_day + 3.0,
                            comfort_temp_night=_cr_cfg_now.comfort_temp_night + 3.0)
_cr_seen = _cr_held_ec.wiring.inputs().opt_config
_cr_after = _cr_threshold()
R.check(
    "ADR-003 stale holder: after the cutoff is armed, a published configuration change is what the "
    "held cutoff reads at the next reading (its threshold rises by the 3.0 K the comfort target "
    "rose); null control, the threshold read before the change is the old target's",
    _cr_seen is _cr_ctx._ctx._opt_config and _cr_seen is not _cr_cfg_now
    and isinstance(_cr_before, float) and isinstance(_cr_after, float)
    and abs((_cr_after - _cr_before) - 3.0) < 1e-9,
    f"before={_cr_before} after={_cr_after} seen_is_live={_cr_seen is _cr_ctx._ctx._opt_config}",
)



R.section("fabric_learning: the fabric folds as functions of interval values")
# The fixtures this span's checks read from tests/features.py, rebuilt here (a seam script shares no process with the frozen file).
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
# -- fabric_learning: the fabric folds as functions of interval values -----
# The buffer, gains and house folds and the re-anchor law's tail are handed
# values and return the new parameter; the coordinator keeps the clock, the
# freeze question, the counters and the applies. Every expectation below is a
# literal worked from the documented constants, never the module's expression.
# The buffer's: -ln(30/40) * 25 °C is one hour's 60 -> 50 °C decay against the
# 20 °C ambient, at the 25 °C reference difference.
import dataclasses as _fab_dc  # noqa: E402
from datetime import datetime as _fab_datetime  # noqa: E402
from types import SimpleNamespace as _fab_ns  # noqa: E402

from heatpump_optimizer import fabric_learning as _fab  # noqa: E402
# The thermal model's two symbols, as the module under test binds them.
_FabParams, _fab_newton = _fab.ThermalParameters, _fab.learner_newton_step

_FAB_OBSERVED = 7.192051811294522
_FAB_BOUNDS = (0.5, 30.0)


def _fab_near(got, want, tol=1e-9):
    return got is not None and all(abs(g - w) <= tol for g, w in zip(got, want, strict=True))


_fab_up = _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 1.0, _FAB_BOUNDS, longest_h=1.5)
_fab_down = _fab.fold_buffer_cooling(20.0, 60.0, 50.0, 1.0, _FAB_BOUNDS, longest_h=1.5)
R.check(
    "fabric: the buffer envelope adopts a lower observation fast and a higher one slowly",
    _fab_near(_fab_up, (_FAB_OBSERVED, 0.98 * 6.0 + 0.02 * _FAB_OBSERVED))
    and _fab_near(_fab_down, (_FAB_OBSERVED, 0.75 * 20.0 + 0.25 * _FAB_OBSERVED)),
    f"up {_fab_up} down {_fab_down}",
)
_fab_gates = {
    "dt at the minimum": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 0.15, (0.5, 60.0), longest_h=1.5),
    "dt below the minimum": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 0.1499, (0.5, 60.0), longest_h=1.5),
    "dt at the maximum": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 3.0, _FAB_BOUNDS, longest_h=3.0),
    "dt above the maximum": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 3.0001, _FAB_BOUNDS, longest_h=3.0),
    "dt not a number": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, float("nan"), _FAB_BOUNDS, longest_h=1.5),
    "tank level": _fab.fold_buffer_cooling(6.0, 50.0, 50.0, 1.0, (-1.0, 30.0), longest_h=1.5),
    "tank warmed": _fab.fold_buffer_cooling(6.0, 50.0, 50.01, 1.0, (-1.0, 30.0), longest_h=1.5),
    "end at the useful difference": _fab.fold_buffer_cooling(6.0, 30.0, 24.0, 1.0, _FAB_BOUNDS, longest_h=1.5),
    "end below the useful difference": _fab.fold_buffer_cooling(6.0, 30.0, 23.99, 1.0, _FAB_BOUNDS, longest_h=1.5),
    "observed at both bounds": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 1.0, (_FAB_OBSERVED, _FAB_OBSERVED), longest_h=1.5),
    "observed under the low bound": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 1.0, (7.2, 30.0), longest_h=1.5),
    "observed over the high bound": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 1.0, (0.5, 7.19), longest_h=1.5),
}
_FAB_GATES_WANT = {
    "dt at the minimum": (47.94701207529682, 6.838940241505936),
    "dt below the minimum": None,
    "dt at the maximum": (2.3973506037648407, 5.0993376509412105),
    "dt above the maximum": None,
    "dt not a number": None,
    "tank level": (0.0, 4.5),
    "tank warmed": None,
    "end at the useful difference": (22.907268296853875, 6.338145365937077),
    "end below the useful difference": None,
    "observed at both bounds": (_FAB_OBSERVED, 0.98 * 6.0 + 0.02 * _FAB_OBSERVED),
    "observed under the low bound": None,
    "observed over the high bound": None,
}
_fab_gate_wrong = sorted(
    label for label, want in _FAB_GATES_WANT.items()
    if (want is None) != (_fab_gates[label] is None)
    or (want is not None and not _fab_near(_fab_gates[label], want))
)
R.check(
    "fabric: each buffer gate refuses past its edge and folds on it",
    not _fab_gate_wrong and len(_fab_gates) == len(_FAB_GATES_WANT),
    f"wrong: {_fab_gate_wrong} got {[(k, _fab_gates[k]) for k in _fab_gate_wrong]}",
)

# The gains fold. Defaults: 0.3 kW of gains, a 10 kWh/°C room. A 0.01 °C
# residual over a quarter hour is 0.4 kW, and a twentieth of it is folded.
_fab_p = _FabParams()
_fab_p2 = _fab_dc.replace(_fab_p, two_zone_enabled=True)
_FAB_T3 = _fab_datetime(2026, 1, 1, 3, 30)
_fab_seeded = _fab.fold_internal_gains(None, _fab_p, _FAB_T3, 0.01, 0.25)
R.check(
    "fabric: the gains fold seeds 24 hours at the configured gain and moves the interval's hour",
    _fab_seeded is not None
    and len(_fab_seeded) == 24
    and abs(_fab_seeded[3] - 0.32) < 1e-12
    and all(g == 0.3 for h, g in enumerate(_fab_seeded) if h != 3)
    and _fab.fold_internal_gains(None, _fab_p, _fab_datetime(2026, 1, 1, 23, 59), 0.01, 0.25)[23] != 0.3,
    f"profile {_fab_seeded}",
)
_fab_held = [0.3] * 24
_fab_held[3] = 0.6
_fab_before = list(_fab_held)
_fab_rest = _fab.fold_internal_gains(_fab_held, _fab_p, _FAB_T3, 0.0, 0.25)
_fab_nan_new = _fab.fold_internal_gains(None, _fab_p, _FAB_T3, float("nan"), 0.25)
_fab_nan_held = _fab.fold_internal_gains(_fab_held, _fab_p, _FAB_T3, float("nan"), 0.25)
R.check(
    "fabric: a zero residual leaves a learned hour where it is, and a non-finite one folds nothing",
    _fab_rest == _fab_before
    and _fab_nan_new == [0.3] * 24
    and _fab_nan_held == _fab_before,
    f"rest {_fab_rest[3]} nan-new {_fab_nan_new} nan-held {_fab_nan_held}",
)
_fab_moved = _fab.fold_internal_gains(_fab_held, _fab_p, _FAB_T3, 0.01, 0.25)
R.check(
    "fabric: the gains fold returns a new list and never writes the one it was handed",
    _fab_held == _fab_before
    and _fab_moved is not _fab_held
    and abs(_fab_moved[3] - 0.62) < 1e-12,
    f"held {_fab_held[3]} moved {_fab_moved[3]}",
)
R.check(
    "fabric: the gains fold clips an hour to [0, three times the configured gain], floored at 0.05 kW",
    abs(_fab.fold_internal_gains(None, _fab_p, _FAB_T3, 1.0, 0.25)[3] - 0.9) < 1e-12
    and _fab.fold_internal_gains(None, _fab_p, _FAB_T3, -1.0, 0.25)[3] == 0.0
    and abs(
        _fab.fold_internal_gains(
            None, _fab_dc.replace(_fab_p, internal_gains=0.0), _FAB_T3, 1.0, 0.25
        )[3]
        - 0.15
    )
    < 1e-12,
    "clip",
)
# `ThermalParameters` floors a thermal mass, so the mass gate is driven with a
# stand-in carrying the fields the fold reads.
_FAB_MASSLESS = _fab_ns(
    two_zone_enabled=False, nzone_active=False, heat_loss_coefficient=0.15, room_thermal_mass=1e-6, internal_gains=0.3
)
R.check(
    "fabric: no interval start, no elapsed time or no thermal mass hands the profile back unseeded",
    _fab.fold_internal_gains(None, _fab_p, None, 0.01, 0.25) is None
    and _fab.fold_internal_gains(_fab_held, _fab_p, None, 0.01, 0.25) is _fab_held
    and _fab.fold_internal_gains(None, _fab_p, _FAB_T3, 0.01, 1e-6) is None
    and _fab.fold_internal_gains(None, _fab_p, _FAB_T3, 0.01, 2e-6) is not None
    and _fab.fold_internal_gains(None, _FAB_MASSLESS, _FAB_T3, 0.01, 0.25) is None,
    "gates",
)

# The house step: the Newton step about the fitted zone's terms. One zone
# fits 0.15 kW/°C on 10 kWh/°C, two zones the upper floor's 0.08 on 3.0; the
# 0.5 trust region and the 0.02 alpha are stated here, not read back.
_fab_house_1 = _fab.fold_house_heat_loss(1.0, _fab_p, 0.02, 15.0, 0.25)
_fab_house_2 = _fab.fold_house_heat_loss(1.0, _fab_p2, 0.02, 15.0, 0.25)
R.check(
    "fabric: the house step is learner_newton_step on the fitted zone's terms",
    _fab_near(_fab_house_1, (0.6444444444444444, 0.9928888888888888))
    and _fab_near(_fab_house_2, (0.8, 0.996))
    and _fab_house_1
    == _fab_newton(1.0, 0.15, 10.0, 0.02, 15.0, 0.25, trust_region=0.5, alpha=0.02)
    and _fab_house_2
    == _fab_newton(1.0, 0.08, 3.0, 0.02, 15.0, 0.25, trust_region=0.5, alpha=0.02)
    and _fab_near(_fab.fold_house_heat_loss(1.0, _fab_p, 0.05, 15.0, 0.25), (0.5, 0.99)),
    f"one zone {_fab_house_1} two zones {_fab_house_2}",
)

# The anchors: one zone is the coefficient; two zones the upper nameplate
# plus the lower one at the learned ratio, 0.08 + 0.07 * 1.7.
_fab_anchor_1 = _fab.heat_loss_anchors(_fab_p, {}, False, 1.7)
_fab_anchor_2 = _fab.heat_loss_anchors(_fab_p2, {}, False, 1.7)
R.check(
    "fabric: the stored anchors in one zone and in two",
    set(_fab_anchor_1)
    == {"house_heat_loss_anchor", "lower_floor_loss_anchor", "house_heat_loss_basis", "heat_loss_zone_entities"}
    and _fab_anchor_1["house_heat_loss_anchor"] == 0.15
    and _fab_anchor_1["lower_floor_loss_anchor"] is None
    and _fab_anchor_2["house_heat_loss_anchor"] == 0.199
    and _fab_anchor_2["lower_floor_loss_anchor"] == 0.07
    and _fab.heat_loss_anchors(_fab_p2, {}, False, 1.23456789)["house_heat_loss_anchor"] == 0.16642
    and _fab_anchor_1["house_heat_loss_basis"] == "commanded",
    f"one {_fab_anchor_1} two {_fab_anchor_2}",
)


def _fab_live(total, lower=None, basis="commanded"):
    return {
        "house_heat_loss_anchor": total,
        "lower_floor_loss_anchor": lower,
        "house_heat_loss_basis": basis,
        "heat_loss_zone_entities": None,
    }


def _fab_reanchor(learned, then, basis, live):
    """The lower floor's way through the one re-anchoring: ``(scale, its count, ratio, its count)``, or None below the gate."""
    from heatpump_optimizer import zone_learning as zl

    split = zl.Split(*learned[2:])
    new = zl.reanchored(learned[:2], {zl.LOWER: split}, {zl.LOWER: split.ratio}, {
        "house_heat_loss_anchor": then[0], "lower_floor_loss_anchor": then[1], "house_heat_loss_basis": basis}, live)
    return new and (*new[0], *new[1][zl.LOWER])


_fab_ra = {
    "below the gate": _fab_reanchor((1.3, 200, 1.0, 0), (0.15, 0.0), "commanded", _fab_live(0.156)),
    "no stored anchor": _fab_reanchor((1.3, 200, 1.0, 0), (0.0, 0.0), "commanded", _fab_live(0.30)),
    "unmoved, same basis": _fab_reanchor((1.3, 200, 1.0, 50), (0.15, 0.0), "commanded", _fab_live(0.15)),
    "unmoved, later basis": _fab_reanchor(
        (1.3, 200, 1.0, 50), (0.15, 0.0), "commanded", _fab_live(0.15, basis="measured_heat")
    ),
    "doubled": _fab_reanchor((1.3, 200, 1.0, 0), (0.15, 0.0), "commanded", _fab_live(0.30)),
    "doubled, no evidence": _fab_reanchor((1.3, 0, 1.0, 0), (0.15, 0.0), "commanded", _fab_live(0.30)),
    "scale inexpressible": _fab_reanchor((1.3, 2000, 1.0, 0), (0.15, 0.0), "commanded", _fab_live(0.015)),
    "two zones, lower doubled": _fab_reanchor(
        (1.2, 300, 1.5, 300), (0.08 + 0.07 * 1.5, 0.07), "commanded", _fab_live(0.08 + 0.14 * 1.5, 0.14)
    ),
    "ratio inexpressible": _fab_reanchor(
        (1.2, 3000, 2.5, 3000), (0.08 + 0.07 * 2.5, 0.07), "commanded", _fab_live(0.08 + 0.002 * 2.5, 0.002)
    ),
}
_FAB_RA_WANT = {
    "below the gate": None,
    "no stored anchor": None,
    "unmoved, same basis": None,
    "unmoved, later basis": (1.0, 0, 1.0, 0),
    "doubled": (0.6561557813120026, 200, 1.0, 0),
    "doubled, no evidence": (1.0, 0, 1.0, 0),
    "scale inexpressible": (1.0, 0, 1.0, 0),
    "two zones, lower doubled": (1.1977141903286788, 300, 0.7520111453210727, 300),
    "ratio inexpressible": (1.0, 0, 1.0, 0),
}
_fab_ra_wrong = sorted(
    label for label, want in _FAB_RA_WANT.items()
    if (want is None) != (_fab_ra[label] is None)
    or (
        want is not None
        and not (
            _fab_near(_fab_ra[label], want)
            and (_fab_ra[label][1], _fab_ra[label][3]) == (want[1], want[3])
        )
    )
)
R.check(
    "fabric: the re-anchor is None below its gate, zeroes evidence a later basis voids, and resets with the count",
    not _fab_ra_wrong and len(_fab_ra) == len(_FAB_RA_WANT),
    f"wrong: {[(k, _fab_ra[k]) for k in _fab_ra_wrong]}",
)

R.check(
    "fabric: confidence is 0 with no evidence or a negative count, and one alpha after one sample",
    _fab.house_loss_confidence(0) == 0.0
    and _fab.house_loss_confidence(-3) == 0.0
    and abs(_fab.house_loss_confidence(1) - 0.02) < 1e-12
    and abs(_fab.house_loss_confidence(200) - 0.9824120533942785) < 1e-12,
    f"{_fab.house_loss_confidence(-3)} {_fab.house_loss_confidence(1)}",
)

# The coordinator still answers under the names it reads itself; the
# re-anchor's step gate, which it no longer reads, is the module's alone.
from heatpump_optimizer import coordinator as _fab_coord  # noqa: E402

R.check(
    "fabric: the coordinator holds the module's own objects, not copies",
    _fab_coord.house_loss_converged is _fab.house_loss_converged
    and _fab_coord._house_loss_terms is _fab.house_loss_terms
    and LEARNERS_CODE._zone_capacity is _fab.zone_capacity
    and LEARNERS_CODE._learned_zone_temperature is _fab.learned_zone_temperature
    and _fab.HOUSE_LOSS_ALPHA == 0.02
    and _fab.HOUSE_LOSS_MAX_STEP == 0.05
    and not hasattr(_fab_coord, "HOUSE_LOSS_MAX_STEP")
    and _fab.LEARNER_TRUST_REGION == 0.5
    and not hasattr(Coord, "_house_heat_loss_anchor"),
    "identity",
)


R.section("R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on")
# The supply gate's frost stage (``frost_hold.gate``): below the threshold
# (+2 °C by default), or with no outdoor reading, an OFF the integration would
# write becomes a hold. Every check carries its null control: the same input
# with the option off, or on the warm side of the latch, gives today's OFF.
from heatpump_optimizer import frost_hold as _fh  # noqa: E402
from heatpump_optimizer import diagnostics as _fh_diag  # noqa: E402
from heatpump_optimizer import early_cutoff as _fh_ec  # noqa: E402
from heatpump_optimizer.inputs import InputHealth as _FhHealth, InputReading as _FhReading  # noqa: E402
# What the span read from tests/features.py's namespace, by import here: the arbiter
# plant from tests/plants.py, the rest from the modules features.py bound them to.
import asyncio as _asyncio  # noqa: E402
import asyncio as _pa_aio  # noqa: E402
import logging  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from harness import FakeEntry as _pa_entry  # noqa: E402
from homeassistant.util import dt as _sa_dt  # noqa: E402
from heatpump_optimizer import boost as _sa_boost  # noqa: E402
from heatpump_optimizer import coordinator as _sh_coord_mod  # noqa: E402
from heatpump_optimizer import pump_arbiter as _pa  # noqa: E402
from heatpump_optimizer import pump_arbiter as _sa_pa  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from plants import (  # noqa: E402
    _LC_DATA, _PA_MODBUS, _PA_T0, _PA_TUYA, _PaCoord, _SA_T0, _pa_run, _r11ar_plan, _sh_none)

_FH_ON = {"frost_hold": True}


def _fh_inp(out, *, state="on", enabled=True, below=None, power=None, mode="auto", switch="switch.hp"):
    """One pass's inputs: the outdoor reading ``out``, the switch reading ``state``."""
    hass = FakeHass({switch: FakeState(state, last_updated=_SA_T0 - timedelta(hours=1))} if switch else {})
    cfg = {"heat_pump_switch_entity": switch, "frost_hold": enabled}
    if below is not None:
        cfg["frost_hold_below_c"] = below
    return _sa_pa.ArbiterInputs(
        hass=hass, config=cfg, mode=mode, plan=None, plan_stale=False, entry_released=False,
        state=SimpleNamespace(outdoor_temperature=5.0), thermal=SimpleNamespace(params=SimpleNamespace(min_electrical_power=0.4)),
        params=None, action={}, measured_power_kw=power, disinfecting=False, outdoor_c=out)


def _fh_gate(seq, value=False, **kw):
    """``gate``'s answer to ``value`` after each reading in ``seq``, and the hold flag."""
    held, got = _sa_pa.ArbiterState(), []
    for out in seq:
        got.append((_fh.gate(held, lambda o=out: _fh_inp(o, **kw), value), held.frost_holding))
    return got


for _fh_name, _fh_got, _fh_want in (
    ("an OFF at -3 °C is held, the switch left on", _fh_gate([-3.0]), [(None, True)]),
    ("null control: the same OFF with the option off is written", _fh_gate([-3.0], enabled=False), [(False, False)]),
    ("an OFF at +3 °C (threshold + 1 K) is written", _fh_gate([3.0]), [(False, False)]),
    ("an OFF at +1.9 °C, one hair below +2, is held", _fh_gate([1.9]), [(None, True)]),
    ("inside [t, t+1): a held latch stays held at +2.9 °C", _fh_gate([-1.0, 2.9]), [(None, True), (None, True)]),
    ("inside [t, t+1): an inactive latch stays inactive at +2.0 °C", _fh_gate([4.0, 2.0]), [(False, False), (False, False)]),
    ("the latch clears exactly at threshold + 1 K", _fh_gate([-1.0, 3.0]), [(None, True), (False, False)]),
    ("no reading sets the latch from inactive", _fh_gate([4.0, None]), [(False, False), (None, True)]),
    ("null control: no reading with the option off writes the OFF", _fh_gate([None], enabled=False), [(False, False)]),
    ("the threshold is the option's: at -5 °C, 0 °C is warm enough", _fh_gate([0.0], below=-5.0), [(False, False)]),
    ("an ON passes and ends a hold", _fh_gate([-3.0, -3.0], value=True), [(True, False), (True, False)]),
    ("a held write (None) passes unchanged", _fh_gate([-3.0], value=None), [(None, False)]),
    ("a switch reading off is switched back on", _fh_gate([-3.0], state="off"), [(True, True)]),
    ("null control: the switch reading off at +5 °C is left off", _fh_gate([5.0], state="off"), [(False, False)]),
    ("no power switch configured: an OFF at -3 °C is not held", _fh_gate([-3.0, None], switch=None), [(False, False)] * 2),
):
    R.check(f"frost hold gate: {_fh_name}", _fh_got == _fh_want, f"{_fh_got} != {_fh_want}")


# The reading: the outdoor sensor's InputHealth verdict, never the back-filled
# state; with no sensor configured, the forecast's value for now.
def _fh_health(value=None, problem=None):
    health = _FhHealth()
    health.record(_FhReading(key="outdoor_temp_entity", entity_id="sensor.out", value=value, problem=problem))
    return health


_fh_fc = lambda: -4.0  # noqa: E731
_FH_SENSOR = {"outdoor_temp_entity": "sensor.out"}
for _fh_name, _fh_got, _fh_want in (
    ("a sensor reading ok is the reading", _fh.outdoor_reading(_fh_health(-1.5), _fh_fc, _FH_SENSOR), -1.5),
    ("a stale sensor is no reading, not the forecast", _fh.outdoor_reading(_fh_health(-1.5, "stale"), _fh_fc, _FH_SENSOR), None),
    ("an unavailable sensor is no reading", _fh.outdoor_reading(_fh_health(None, "unavailable"), _fh_fc, _FH_SENSOR), None),
    ("no cycle read yet is no reading", _fh.outdoor_reading(None, _fh_fc, _FH_SENSOR), None),
    ("no sensor configured: the forecast is the reading", _fh.outdoor_reading(None, _fh_fc, {}), -4.0),
    ("no sensor and no forecast is no reading", _fh.outdoor_reading(None, lambda: None, {}), None),
):
    R.check(f"frost hold reading: {_fh_name}", _fh_got == _fh_want, f"{_fh_got!r} != {_fh_want!r}")


# The early cut-off asks before it cuts (``take_off``); the learners freeze
# on a held run, or on any hold with no meter (``departed``).
class _FhHost:
    def __init__(self, inp):
        self.inp = inp

    def arbiter_inputs(self):
        return self.inp


class _FhBare:
    """A host with no arbiter_inputs (as _SysIdHost): no hold on, nothing is read."""


def _fh_take(out, enabled=True, switch="switch.hp"):
    held = _sa_pa.ArbiterState()
    return _fh.take_off(held, _fh_inp(out, enabled=enabled, switch=switch)), held.frost_holding


def _fh_freeze(power, out=-3.0, opened=0, later=None, mode="auto"):
    """The freeze reason for a sample opened ``opened`` minutes after a held OFF; ``later`` is the draw read then."""
    host = _FhHost(_fh_inp(out, power=power, mode=mode))
    try:
        _fh_dt.freeze(_SA_T0)
        _fh.gate(_sa_pa.state_for(host), host.arbiter_inputs, False)
        host.inp = _fh_inp(out, power=power if later is None else later, mode=mode)
        _fh_dt.freeze(_SA_T0 + timedelta(minutes=max(opened, 10)))
        return _fh_departed(((_fh.FREEZE_FROST, _fh.departed(_sa_pa.state_for(host), host.arbiter_inputs)),), _SA_T0 + timedelta(minutes=opened))
    finally:
        _fh_dt.freeze(None)


# The meter's run threshold for these inputs: a draw at it is a run (``>=``).
_FH_RAN_KW = _sa_pa.ran_kw(_fh_inp(-3.0))


def _fh_take_freeze(mode, later=None):
    """The freeze reason after the cut-off asked at -3 °C, no meter, in ``mode``.

    ``take_off`` sets the latch whatever the mode; ``holding`` is never true
    while the optimizer is Off, so no run is noted and no learner freezes.
    ``later``: the draw a meter reads by the time the learners ask.
    """
    host = _FhHost(_fh_inp(-3.0, mode=mode))
    _fh.take_off(_sa_pa.state_for(host), host.inp)
    host.inp = _fh_inp(-3.0, mode=mode, power=later)
    return _fh_departed(((_fh.FREEZE_FROST, _fh.departed(_sa_pa.state_for(host), host.arbiter_inputs)),), None)


for _fh_name, _fh_got, _fh_want in (
    ("the cut-off below the threshold is refused and the hold takes over", _fh_take(-3.0), (True, True)),
    ("null control: above it the cut-off cuts", _fh_take(4.0), (False, False)),
    ("null control: opted out the cut-off cuts", _fh_take(-3.0, enabled=False), (False, False)),
    ("no power switch configured: the cut-off cuts", _fh_take(-3.0, switch=None), (False, False)),
    ("a held pump the meter reads running freezes the learners", _fh_freeze(1.5), _fh.FREEZE_FROST),
    ("a held pump with no meter freezes them (fail closed)", _fh_freeze(None), _fh.FREEZE_FROST),
    ("null control: a held pump the meter reads idle does not", _fh_freeze(0.0), None),
    # ``ran_kw`` is the run's bound, inclusive: a draw exactly on it is a run.
    ("a held pump drawing exactly ran_kw freezes them", _fh_freeze(_sa_pa.ran_kw(_fh_inp(-3.0))), _fh.FREEZE_FROST),
    ("null control: a held pump drawing just under ran_kw does not",
     _fh_freeze(_sa_pa.ran_kw(_fh_inp(-3.0)) - 1e-6), None),
    # The optimizer Off holds nothing (``holding``), so a latched OFF notes no run.
    ("the optimizer Off: a latched OFF with no meter does not freeze them", _fh_freeze(None, mode="off"), None),
    ("null control: a write passed above the threshold does not", _fh_freeze(None, out=4.0), None),
    ("a run still freezes a sample that opened with it, the meter idle since", _fh_freeze(1.5, opened=0, later=0.0), _fh.FREEZE_FROST),
    ("a sample opened after the run was last seen is not frozen", _fh_freeze(1.5, opened=30, later=0.0), None),
    ("a hold still running keeps a later sample frozen", _fh_freeze(1.5, opened=30), _fh.FREEZE_FROST),
    ("no hold on, a host with no inputs builder is not frozen and is not read", dict(_fh.departures(_FhBare()))[_fh.FREEZE_FROST], None),
    ("a held pump drawing exactly the meter's run threshold (ran_kw) runs and freezes the learners",
     _fh_freeze(_FH_RAN_KW), _fh.FREEZE_FROST),
    ("null control: a held pump drawing just under ran_kw does not", _fh_freeze(_FH_RAN_KW - 1e-6), None),
    ("the optimizer Off: a latch the cut-off asked about freezes no learner, unmetered", _fh_take_freeze("off"), None),
    ("null control: the same latch with the optimizer in auto freezes them", _fh_take_freeze("auto"), _fh.FREEZE_FROST),
    ("a run the cut-off's own ask saw freezes them, the pump idle since", _fh_take_freeze("auto", later=0.0), _fh.FREEZE_FROST),
):
    R.check(f"frost hold: {_fh_name}", _fh_got == _fh_want, f"{_fh_got!r} != {_fh_want!r}")


# The cut-off's own path: a room reading past its threshold, with the hold
# asked first. ``frost_off`` is ``take_off``'s answer; the switch write is the
# task ``on_room_event`` creates.
def _fh_cut(frost):
    hass = FakeHass({"switch.hp": FakeState("on", last_updated=_SA_T0 - timedelta(hours=1))})
    tasks = []
    hass.async_create_task = lambda coro: (tasks.append(coro), coro.close())
    inp = _sa_pa.ArbiterInputs(
        hass=hass, config={"heat_pump_switch_entity": "switch.hp", "indoor_temp_entity": "sensor.room"},
        mode="auto", plan=None, plan_stale=False, entry_released=False,
        state=SimpleNamespace(outdoor_temperature=0.0), thermal=None, params=None, action={},
        measured_power_kw=None, disinfecting=False, opt_config=SimpleNamespace(zones=()))
    held = _fh_ec.CutoffState(cycle_end=_SA_T0 + timedelta(hours=1))
    wiring = _fh_ec.CutoffInputs(lambda: inp, _sh_none, _pa_entry(entry_id="fh-cut"), _spawn_on(inp.hass), lambda: frost)
    real_exempt, real_threshold = _fh_ec._exempt, _fh_ec.threshold
    _fh_ec._exempt, _fh_ec.threshold = (lambda *_a: None), (lambda *_a: 21.0)
    try:
        _sa_dt.freeze(_SA_T0)
        _fh_ec.on_room_event(held, wiring, SimpleNamespace(data={"new_state": FakeState("23.0")}))
    finally:
        _sa_dt.freeze(None)
        _fh_ec._exempt, _fh_ec.threshold = real_exempt, real_threshold
    return len(tasks), held.cut_this_cycle, held.last_held


R.check(
    "frost hold: the early cut-off writes no turn_off while the hold applies; null control: it cuts",
    _fh_cut(True) == (0, False, "frost_hold") and _fh_cut(False) == (1, True, None),
    f"{_fh_cut(True)} {_fh_cut(False)}",
)


# The real coordinator's gate, cycle and step tick (``_write_supply``), in
# duty observe: switch writes by minute from 06:00. ``out`` is the outdoor
# sensor's reading (``None`` stale), or a function of the minute; ``sensor=False``
# configures none. ``latched`` collects the minutes the latch was set.
async def _fh_run(duties, switch, events, out, *, until=20, extra=None, sensor=True, forecast=None, ledger=False,
                  latched=None):
    ticks = []
    armed = _sa_pa.async_track_time_interval
    _sa_pa.async_track_time_interval = lambda _h, fn, _i: (ticks.append(fn), (lambda: None))[1]
    hass = FakeHass({"switch.hp": FakeState(switch[0], last_updated=_SA_T0 + timedelta(minutes=switch[1]))})
    data = {**_LC_DATA, "heat_pump_switch_entity": "switch.hp", "pump_duty_mode": "observe", **_FH_ON, **(extra or {})}
    if sensor:
        data["outdoor_temp_entity"] = "sensor.out"
    coord = Coord(hass, FakeEntry(data=data))
    coord._mode = "auto"
    coord._input_health = None if callable(out) else _fh_health(out, None if out is not None else "stale")
    coord._weather_forecast = forecast or []
    coord._current_state.outdoor_temperature = 5.0  # the back-fill a stale sensor leaves
    coord._optimization_result = _r11ar_plan(duties, _SA_T0)  # a real result: the step tick's re-cut reads prices, reasons and the rest
    writes = []
    try:
        for m in range(until + 1):
            now = _SA_T0 + timedelta(minutes=m)
            _sa_dt.freeze(now)
            coord._last_optimization = now
            if callable(out):
                coord._input_health = _fh_health(out(m), None if out(m) is not None else "stale")
            if m in events:
                _sa_boost.adopt_plan(coord, {"heat_pump_on": events[m], "power": 1.5 * events[m]})
                coord._optimization_result.power_schedule[m // 15] = 1.5 * events[m]
                await coord._apply_action()
            for tick in ([] if m in events else list(ticks)):
                await tick(now)
            for d, service, data in hass.services.calls:
                if d == "switch":
                    writes.append((m, service))
                    new = "on" if service == "turn_on" else "off"
                    if hass.states.get("switch.hp").state != new:
                        hass.states.set("switch.hp", FakeState(new, last_updated=now))
            hass.services.calls.clear()
            if latched is not None and getattr(_sa_pa.state_for(coord).frost, "latched", None):
                latched.add(m)
        verdicts = [r["verdict"] for r in _sa_pa.diagnostics_view(coord)["ledger"]["steps"]]
        diag = {**dict(_fh_diag._VIEWS)["frost_hold"](coord),
                "tail_freeze": _sh_coord_mod._tail_freeze(coord),
                "cutoff_holds": _fh_ec.state_for(coord).wiring.frost_off()}
    finally:
        _sa_dt.freeze(None)
        _sa_pa.async_track_time_interval = armed
    return (writes, verdicts, diag) if ledger else writes


# A run at 06:00, an idle step from 06:15: the step tick's OFF at 06:15.
_FH_IDLE = ("s--", ("off", -60), {0: True})
for _fh_name, _fh_kw, _fh_want in (
    ("an idle step at -3 °C leaves the switch on", {"out": -3.0}, [(0, "turn_on")]),
    ("null control: the same step with the option off switches it off", {"out": -3.0, "extra": {"frost_hold": False}}, [(0, "turn_on"), (15, "turn_off")]),
    ("null control: the same step at +4 °C switches it off", {"out": 4.0}, [(0, "turn_on"), (15, "turn_off")]),
    ("a stale sensor holds, though the state reads a back-filled +5.0 °C", {"out": None}, [(0, "turn_on")]),
    ("no sensor: a forecast of -2 °C holds", {"out": None, "sensor": False, "forecast": [{"datetime": _SA_T0.isoformat(), "temperature": -2.0}]}, [(0, "turn_on")]),
    ("no sensor: null control: a forecast of +6 °C does not", {"out": None, "sensor": False, "forecast": [{"datetime": _SA_T0.isoformat(), "temperature": 6.0}]}, [(0, "turn_on"), (15, "turn_off")]),
    ("no sensor and no forecast holds", {"out": None, "sensor": False}, [(0, "turn_on")]),
):
    _fh_got = _asyncio.run(_fh_run(*_FH_IDLE, until=40, **_fh_kw))
    R.check(f"frost hold, real coordinator: {_fh_name}", _fh_got == _fh_want, f"{_fh_got}")

# Entry from the warm side: a switch off since 05:57, a pause three minutes
# old, on an idle step at -3 °C is switched on at once. MIN_PAUSE never
# delays a hold. The null control at +4 °C writes main's OFF to it.
_fh_cold_on = _asyncio.run(_fh_run("--", ("off", -3), {0: False}, -3.0, until=12))
_fh_warm_off = _asyncio.run(_fh_run("--", ("off", -3), {0: False}, 4.0, until=12))
R.check(
    "frost hold, real coordinator: a switch read off on a cold idle step is switched on at once "
    "(no MIN_PAUSE); null control: at +4 °C main's OFF is written",
    _fh_cold_on == [(0, "turn_on")] and _fh_warm_off == [(0, "turn_off")],
    f"{_fh_cold_on} {_fh_warm_off}",
)
# The observe ledger scores a held step ``frost-hold``; the diagnostics say why.
_fh_lw, _fh_lv, _fh_ld = _asyncio.run(_fh_run(*_FH_IDLE, None, until=35, ledger=True))
_fh_nw, _fh_nv, _fh_nd = _asyncio.run(_fh_run(*_FH_IDLE, 4.0, until=35, ledger=True))
R.check(
    "frost hold: the observe ledger scores the held step frost-hold and the diagnostics name "
    "no reading as the cause; null control: at +4 °C neither",
    "frost-hold" in _fh_lv and _fh_ld["holding"] and _fh_ld["cause"] == _fh.CAUSE_NO_READING
    and _fh_ld["latched"] is True and "frost-hold" not in _fh_nv and not _fh_nd["holding"]
    and _fh_nd["cause"] is None and _fh_nd["latched"] is False,
    f"{_fh_lv} {_fh_ld} | {_fh_nv} {_fh_nd}",
)
R.check(
    "frost hold, real coordinator: the learners freeze on the unmetered hold and the cycle's "
    "cut-off wiring asks the hold; null control: at +4 °C neither",
    _fh_ld["tail_freeze"] == _fh.FREEZE_FROST and _fh_ld["cutoff_holds"] is True
    and _fh_nd["tail_freeze"] != _fh.FREEZE_FROST and _fh_nd["cutoff_holds"] is False,
    f"{_fh_ld} | {_fh_nd}",
)
# The cut-off's wiring defaults to no hold: an arm with no frost answer cuts as before.
_fh_arm_held = _fh_ec.CutoffState()
_asyncio.run(_fh_ec.arm(_fh_arm_held, lambda: _fh_inp(-3.0), _sh_none, lambda _f: None, _SA_T0, entry=_pa_entry(entry_id="fh-arm"), spawn=None))
R.check(
    "frost hold: an early cut-off armed or wired with no frost answer never holds",
    _fh_arm_held.wiring.frost_off() is False
    and _fh_ec.CutoffInputs(lambda: _fh_inp(-3.0), _sh_none, _pa_entry(entry_id="fh-wire"), None).frost_off() is False,
    f"{_fh_arm_held.wiring}",
)


# The supply gate says why it wrote nothing: a held OFF logs the frost hold.
class _FhLog(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.seen = []

    def emit(self, record):
        self.seen.append(record.getMessage())


_fh_log, _fh_lvl = _FhLog(), _fh._LOGGER.level
_fh._LOGGER.addHandler(_fh_log)
_fh._LOGGER.setLevel(logging.DEBUG)
try:
    _asyncio.run(_fh_run(*_FH_IDLE, -3.0, until=16))
    _fh_cold_log = list(_fh_log.seen)
    _fh_log.seen.clear()
    _asyncio.run(_fh_run(*_FH_IDLE, 4.0, until=16))
    _fh_warm_log = list(_fh_log.seen)
finally:
    _fh._LOGGER.removeHandler(_fh_log)
    _fh._LOGGER.setLevel(_fh_lvl)
R.check(
    "frost hold: a held OFF is logged as the frost hold; null control: at +4 °C nothing is",
    any(m.endswith("frost hold") for m in _fh_cold_log) and _fh_warm_log == [],
    f"{_fh_cold_log} | {_fh_warm_log}",
)


# Synthetic replay (no install data; design test 19): 24 h of an idle-heavy
# plan ("s---", a run each hour), the cycle every 30 min, outdoors falling
# from +6 °C to -6 °C by noon and back, the sensor stale 08:00-10:00. Rule:
# the switch's turn_off writes at minutes the latch was set must be none; the
# null control (option off) writes main's switch calls, main being the same
# coordinator with the frost gate replaced by a pass-through.
_FH_DAY = "s---" * 24
_fh_out = lambda m: None if 480 <= m < 600 else 6.0 - 12.0 * (1 - abs(m - 720) / 720)  # noqa: E731
_fh_events = {m: _FH_DAY[m // 15] == "s" for m in range(0, 1440, 30)}
_fh_latched = set()
_fh_day = _asyncio.run(_fh_run(_FH_DAY, ("off", -60), _fh_events, _fh_out, until=1439, latched=_fh_latched))
_fh_day_null = _asyncio.run(_fh_run(_FH_DAY, ("off", -60), _fh_events, _fh_out, until=1439, extra={"frost_hold": False}))
_fh_gate_real, _sh_coord_mod.frost_hold.gate = _sh_coord_mod.frost_hold.gate, (lambda _h, _i, value: value)
try:
    _fh_day_main = _asyncio.run(_fh_run(_FH_DAY, ("off", -60), _fh_events, _fh_out, until=1439))
finally:
    _sh_coord_mod.frost_hold.gate = _fh_gate_real
_fh_off = lambda writes, keep=lambda _m: True: [m for m, sv in writes if sv == "turn_off" and keep(m)]  # noqa: E731
_fh_off_latched = _fh_off(_fh_day, lambda m: m in _fh_latched)
_fh_off_main_latched = _fh_off(_fh_day_main, lambda m: m in _fh_latched)
R.check(
    "frost hold replay: over 24 h no turn_off lands while the latch is set, where main writes some; "
    "the latch was set for the cold and the stale stretches and not at a warm 00:00; null control: "
    "opted out, the switch calls are main's",
    _fh_off_latched == [] and _fh_off_main_latched and {500, 720} <= _fh_latched and 0 not in _fh_latched
    and _fh_day_null == _fh_day_main,
    f"off while latched {_fh_off_latched} (main {len(_fh_off_main_latched)}); latched minutes "
    f"{len(_fh_latched)}; null == main {_fh_day_null == _fh_day_main}",
)
print(f"  figure: frost hold replay: turn_off while latched {len(_fh_off_latched)} (main "
      f"{len(_fh_off_main_latched)}), latched minutes {len(_fh_latched)} of 1440, turn_off in all "
      f"{len(_fh_off(_fh_day))} (main {len(_fh_off(_fh_day_main))}); opted out == main: {_fh_day_null == _fh_day_main}")


# Duty control: the hold row. A pass with the hold on serves space at the
# pump's own floor; the mode is the one ``_mode_for`` gives space.
_FH_PA_CFG = {"pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode",
              "dhw_setpoint_entity": "number.dhw_set", "space_setpoint_entity": "number.water_set"}


def _fh_pass(options=_PA_TUYA, *, frost=True, flow=True, duties="----", minimum=25, limit=None, block=False):
    coord = _PaCoord(options, duties=duties, flow=flow)
    coord.hass.states.get("number.water_set").attributes = {} if minimum is None else {"min": minimum, "max": 63}
    if limit is not None:
        coord.hass.states.set("sensor.low", FakeState(str(limit), unit="°C", last_updated=_PA_T0))
        coord._config = EntryConfig.from_mapping({**_FH_PA_CFG, "space_setpoint_unit": "flow" if flow else "indoor",
                                                  "space_setpoint_low_limit_entity": "sensor.low"})
    if block:
        _sa_boost.held_for(coord).set(_sa_boost.CHANNEL_SPACE, True, _PA_T0, block=True)
    _pa.state_for(coord).frost_holding = frost
    _pa_run(coord, 0)
    got = {data["entity_id"]: data.get("option", data.get("value")) for _d, _s, data in coord.hass.services.calls}
    return got


_fh_tuya = _fh_pass()
_fh_tuya_null = _fh_pass(frost=False)
R.check(
    "frost hold, control on Tuya: an idle step held writes Heating and the space floor; "
    "null control: the same idle step not held writes no mode",
    _fh_tuya.get("select.pump_mode") == "Heating" and _fh_tuya.get("number.water_set") == 25.0
    and "select.pump_mode" not in _fh_tuya_null,
    f"{_fh_tuya} | {_fh_tuya_null}",
)
_fh_gchv = _fh_pass(_PA_MODBUS)
R.check(
    "frost hold, control on GCHV (no heating-only mode): Heat + DHW, hot water at the DHW gate, space at the floor",
    _fh_gchv.get("select.pump_mode") == "Heat + DHW" and _fh_gchv.get("number.dhw_set") == 40.0
    and _fh_gchv.get("number.water_set") == 25.0,
    f"{_fh_gchv}",
)


# The pass a frost hold serves is recorded as ``idle`` (``pump_arbiter._note_pass``):
# the hold protects the unit and heats nothing the plan priced, so the map
# reads no space row from it, though the hold serves space. Null control: a
# planned space step, not held, is recorded as the space it served.
def _fh_pass_duty(frost, duties="----"):
    coord = _PaCoord(_PA_TUYA, duties=duties, flow=True)
    coord.hass.states.get("number.water_set").attributes = {"min": 25, "max": 63}
    _pa.state_for(coord).frost_holding = frost
    _pa_run(coord, 0)
    rec = _pa.state_for(coord).last_pass
    return "no record" if rec is None else rec.duty


_fh_rec_held, _fh_rec_free = _fh_pass_duty(True), _fh_pass_duty(False, "ssss")
R.check(
    "frost hold, control: the held pass is recorded idle, not the space it serves; "
    "null control: a planned space step not held is recorded space",
    _fh_rec_held == "idle" and _fh_rec_free == "space",
    f"held {_fh_rec_held!r} | not held {_fh_rec_free!r}",
)
for _fh_name, _fh_got, _fh_want in (
    ("an entity minimum of 20 °C is written as is", _fh_pass(minimum=20).get("number.water_set"), 20.0),
    ("the controller's lower limit of 28 °C raises it", _fh_pass(minimum=20, limit=28).get("number.water_set"), 28.0),
    ("no stated minimum on a flow unit is the gate", _fh_pass(minimum=None).get("number.water_set"), _pa.FLOW_GATE_C),
    ("an indoor unit is held at its own minimum", _fh_pass(flow=False, minimum=7).get("number.water_set"), 7.0),
    ("a space block does not drop the hold row", [_fh_pass(block=True).get(k) for k in ("select.pump_mode", "number.water_set")], ["Heating", 25.0]),
):
    R.check(f"frost hold floor: {_fh_name}", _fh_got == _fh_want, f"{_fh_got!r} != {_fh_want!r}")
_fh_blocked_null = _fh_pass(block=True, frost=False, duties="ssss")
R.check(
    "frost hold: null control: a space block on a heating step, no hold, writes no Heating",
    _fh_blocked_null.get("select.pump_mode") != "Heating",
    f"{_fh_blocked_null}",
)


# T11, the design's frost-entry carry: a hold entered right after hot water serves space, so
# ``flow_anchor.note`` stamps the swap (``Served.swap_at``), as at any switch into space. The held row
# is still the floor, not the settled ``_map_inputs`` row, and its pass, recorded idle, is in no swap
# log. Null control: the same idle step not held stamps no swap.
from heatpump_optimizer import flow_anchor as _fh_fa  # noqa: E402


def _fh_after_dhw(frost):
    coord = _PaCoord(_PA_TUYA, duties="----", flow=True)
    coord.hass.states.get("number.water_set").attributes = {"min": 25, "max": 63}
    held = _pa.state_for(coord)
    held.served = _fh_fa.Served("dhw", _PA_T0 - timedelta(minutes=1))
    held.frost_holding = frost
    _pa_run(coord, 0)
    got = {data["entity_id"]: data.get("value") for _d, _s, data in coord.hass.services.calls}
    return held.served.swap_at, got.get("number.water_set"), len(held.swaps.rows)


_fh_t11, _fh_t11_null = _fh_after_dhw(True), _fh_after_dhw(False)
R.check(
    "frost hold T11: a hold entered a minute after hot water stamps the swap into space and writes "
    "the floor, not the settled row; null control: the same step not held stamps no swap",
    _fh_t11 == (_PA_T0, 25.0, 0) and _fh_t11_null[0] is None,
    f"held {_fh_t11} | not held {_fh_t11_null}",
)

# A switch-on into a hold leads with the hold's mode (``_lead_mode``): Heating
# on Tuya, not the Heating + DHW an unresolved duty would give.
def _fh_lead(frost):
    coord = _PaCoord(_PA_TUYA, duties="----")
    coord.hass.states.set("switch.hp", FakeState("off", last_updated=_PA_T0 - timedelta(hours=1)))
    coord._config = EntryConfig.from_mapping({**_FH_PA_CFG, "space_setpoint_unit": "flow",
                                              "heat_pump_switch_entity": "switch.hp"})
    _pa.state_for(coord).frost_holding = frost
    _sa_dt.freeze(_PA_T0)
    try:
        _pa_aio.run(_pa._lead_mode(coord, True))
    finally:
        _sa_dt.freeze(None)
    return [data.get("option") for _d, _s, data in coord.hass.services.calls]


R.check(
    "frost hold: a switch-on into a hold writes Heating ahead of it on Tuya; null control: "
    "an idle switch-on writes no mode",
    _fh_lead(True) == ["Heating"] and _fh_lead(False) == [],
    f"{_fh_lead(True)} {_fh_lead(False)}",
)


# The options (design test 18): both rows are on the entities page, shown only
# where a power switch is configured. The threshold has its bounds and both
# have the defaults the const module states. Each has a label and a
# description in the strings file and each translation.
import json as _fh_json  # noqa: E402

from pathlib import Path as _fh_Path  # noqa: E402

from heatpump_optimizer import config_flow as _fh_cf, const as _fh_const  # noqa: E402

_fh_rows = {f.key: f for f in _fh_cf._OPTION_FIELDS if f.key in (_fh_const.CONF_FROST_HOLD, _fh_const.CONF_FROST_HOLD_BELOW_C)}
_fh_bound = _fh_rows[_fh_const.CONF_FROST_HOLD_BELOW_C].widget.config if len(_fh_rows) == 2 else {}
_fh_shown = [(r.when({"heat_pump_switch_entity": "switch.hp"}), r.when({})) for r in _fh_rows.values()]
R.check(
    "frost hold options: two rows on the entities page, shown with a power switch and not without one; "
    "the threshold -15..10 °C; defaults on and +2 °C",
    len(_fh_rows) == 2 and all(r.step == "entities" for r in _fh_rows.values())
    and _fh_shown == [(True, False), (True, False)]
    and (_fh_bound.get("min"), _fh_bound.get("max"), _fh_bound.get("unit_of_measurement")) == (-15, 10, "°C")
    and _fh_rows[_fh_const.CONF_FROST_HOLD].default is _fh_const.DEFAULT_FROST_HOLD is True
    and _fh_rows[_fh_const.CONF_FROST_HOLD_BELOW_C].default == _fh_const.DEFAULT_FROST_HOLD_BELOW_C == 2.0,
    f"{sorted(_fh_rows)} {_fh_shown} {_fh_bound}",
)
_fh_root = _fh_Path(_fh_cf.__file__).parent
_fh_missing = []
for _fh_file in ("strings.json", "translations/en.json", "translations/sv.json", "translations/de.json"):
    _fh_sec = _fh_json.loads((_fh_root / _fh_file).read_text())["options"]["step"]["entities"]["sections"][
        _fh_rows[_fh_const.CONF_FROST_HOLD].group]
    _fh_missing += [f"{_fh_file}:{part}.{key}" for part in ("data", "data_description")
                    for key in _fh_rows if not _fh_sec[part].get(key)]
R.check(
    "frost hold options: a label and a description in strings.json and the en, sv and de translations",
    _fh_missing == [] and len(_fh_rows) == 2,
    f"missing {_fh_missing}",
)


# ---------------------------------------------------------------------------
# R11-OWNER-HACS-ADMIN-SERVICES (the HACS default-catalog review): the eight
# actions that write an entry's options, its entity assignment, or its learned
# and stored state are registered through Home Assistant's
# async_register_admin_service. Driven through the real registration path on
# every install shape the config flow builds. A non-admin's call raises
# Unauthorized, enters no handler and leaves the entry unchanged; an unknown
# user raises UnknownUser. An administrator's call and an automation's (no
# user) reach the handler and answer. The read-only actions run for both users
# (the null control), and the gated set, read off the registry, is the eight.
# ---------------------------------------------------------------------------
R.section("Admin-only actions (R11-OWNER-HACS-ADMIN-SERVICES)")
import asyncio as _ad_asyncio  # noqa: E402
import copy as _ad_copy  # noqa: E402

from homeassistant.core import Context as _AdContext  # noqa: E402
from homeassistant.exceptions import HomeAssistantError as _AdHomeAssistantError  # noqa: E402
from homeassistant.exceptions import Unauthorized as _AdUnauthorized  # noqa: E402
from homeassistant.exceptions import UnknownUser as _AdUnknownUser  # noqa: E402
from homeassistant.helpers import service as _ad_ha_service  # noqa: E402

from heatpump_optimizer import const as _ad_const  # noqa: E402
from heatpump_optimizer import services as _ad_services  # noqa: E402

_AD_DOMAIN = _ad_const.DOMAIN

#: The actions the gate must cover, by what each writes (the PR body's table).
_ad_admin = {
    "set_thermal_parameters": "handle_set_thermal_params",  # entry options
    "apply_schedule": "handle_apply_schedule",  # entry options
    "apply_topology": "handle_apply_topology",  # entry options
    "assign_entity": "handle_assign_entity",  # entry options (entity assignment)
    "factory_reset": "handle_factory_reset",  # options, learned state, stores
    "debug_collect": "handle_debug_collect",  # entry option on start, bundle on stop
    "reset_heat_loss_learners": "handle_reset_heat_loss",  # learned state
    "restore_learned_snapshot": "handle_restore_snapshot",  # learned state
    "export_tuning_brief": "handle_export_tuning_brief",  # redacted tuning brief (SupportsResponse.ONLY)
    "suggest_settings": "handle_suggest_settings",  # assistant validation/staging (SupportsResponse.ONLY)
}
_ad_read_only = {
    "simulate_plan": "handle_simulate_plan",
    "diagnose_interval": "handle_diagnose_interval",
}

# Every handler is spied on before registration, so a refused call is shown
# not to have entered it -- not only to have raised.
_ad_entered: list[str] = []


def _ad_spy(name, original):
    async def spy(hass, call):
        _ad_entered.append(name)
        return await original(hass, call)

    return spy


for _ad_service, _ad_fn in {**_ad_admin, **_ad_read_only}.items():
    setattr(_ad_services, _ad_fn, _ad_spy(_ad_service, getattr(_ad_services, _ad_fn)))

# ---------------------------------------------------------------------------
# install shapes, from the config flow's keys (config_flow.py, _ad_const.py): hot
# water on or off, a combi tank, two zones, a backup heater (hybrid), an
# outside heat source (wood furnace with flue detection), each bare and with the
# optional sensors. The config flow has no key that turns space heating off, so
# no hot-water-only shape exists to build.
# ---------------------------------------------------------------------------
_ad_base = {
    "name": "Home",
    _ad_const.CONF_PRICE_SOURCE: _ad_const.PRICE_SOURCE_ENTITY,
    _ad_const.CONF_PRICE_ENTITY: "sensor.prices",
    _ad_const.CONF_WEATHER_ENTITY: "weather.home",
    _ad_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    _ad_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
}
_ad_shapes = {
    "space heating only": {_ad_const.CONF_DHW_ENABLED: False},
    "space and hot water": {
        _ad_const.CONF_DHW_ENABLED: True,
        _ad_const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
    },
    "combi tank": {
        _ad_const.CONF_DHW_ENABLED: True,
        _ad_const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        _ad_const.CONF_COMBI_STORE: _ad_const.COMBI_STORE_LAYERED,
        _ad_const.CONF_BUFFER_TANK_VOLUME: 504.0,
        _ad_const.CONF_MIXING_VALVE_MODE: "smart_write",
    },
    "two zones": {_ad_const.CONF_TWO_ZONE_MODE: _ad_const.TWO_ZONE_MODE_ON},
    "hybrid (backup heater)": {
        _ad_const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY: "switch.backup",
    },
    "outside source (wood furnace)": {
        _ad_const.CONF_WOOD_FURNACE_ENABLED: True,
        _ad_const.CONF_EXTERNAL_HEAT_ENABLED: True,
        _ad_const.CONF_EXTERNAL_HEAT_ENTITY: "sensor.flue",
    },
}
_ad_optional_sensors = {
    _ad_const.CONF_POWER_ENTITY: "sensor.power",
    _ad_const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
}
_ad_states = {
    "sensor.indoor": "21.0", "sensor.outdoor": "2.0", "sensor.dhw": "48.0",
    "sensor.power": "1200", "sensor.buffer": "35.0", "sensor.buffer2": "34.0",
    "sensor.flue": "20.0", "switch.backup": "off",
    "weather.home": "cloudy",
}


def _ad_seed(hass) -> None:
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5 + 0.1 * (h % 4)}
        for h in range(48)
    ]}))
    for entity_id, state in _ad_states.items():
        hass.states.set(entity_id, FakeState(state))


def _ad_payloads(entry_id: str) -> dict[str, dict]:
    """A schema-valid call of each admin action; factory_reset runs last."""
    return {
        "set_thermal_parameters": {"house_thermal_mass": 20.0},
        "apply_schedule": {"entry_id": entry_id},
        "apply_topology": {"entry_id": entry_id, "layout": "no_valve"},
        "assign_entity": {
            "entry_id": entry_id, "key": _ad_const.CONF_BUFFER_TANK_TEMP_ENTITY,
            "entity_id": "sensor.buffer2",
        },
        "debug_collect": {"entry_id": entry_id, "action": "status"},
        "reset_heat_loss_learners": {"entry_id": entry_id},
        "restore_learned_snapshot": {"entry_id": entry_id},
        "export_tuning_brief": {"entry_id": entry_id},
        "suggest_settings": {"entry_id": entry_id, "answer": '{"format":"hpo-suggest/1","items":[]}'},
        "factory_reset": {"entry_id": entry_id, "scope": "learners"},
    }


async def _ad_call(hass, service, data, user_id):
    """("returned", value) or ("raised", error), with the entered handlers."""
    before = len(_ad_entered)
    try:
        out = ("returned", await hass.services.async_call(
            _AD_DOMAIN, service, dict(data), blocking=True, context=_AdContext(user_id=user_id)))
    except Exception as err:  # noqa: BLE001 -- the outcome is what is checked
        out = ("raised", err)
    return out, _ad_entered[before:]


def _ad_state(entry) -> tuple:
    return _ad_copy.deepcopy((dict(entry.data), dict(entry.options), entry.unique_id))


async def _ad_drive(label: str, data: dict) -> None:
    hass = FakeHass()
    _ad_seed(hass)
    hass.auth.add_user("admin-id", is_admin=True)
    hass.auth.add_user("user-id", is_admin=False)
    entry = FakeEntry(data=data, entry_id="e1")
    ok = await _fl_setup_entry(_fl_integ, hass, entry)
    R.check(f"[{label}] the entry sets up", ok is True, f"setup returned {ok!r}")
    if ok is not True:
        return
    payloads = _ad_payloads(entry.entry_id)
    R.check(
        f"[{label}] a payload is driven for every admin action",
        set(payloads) == set(_ad_admin),
        f"{sorted(set(_ad_admin) ^ set(payloads))}",
    )

    # Refusals first, while nothing has changed the entry.
    for service, payload in payloads.items():
        before = _ad_state(entry)
        (kind, value), entered = await _ad_call(hass, service, payload, "user-id")
        R.check(
            f"[{label}] {service}: a non-admin is refused with Unauthorized, nothing written",
            kind == "raised" and type(value) is _AdUnauthorized and value.user_id == "user-id"
            and not entered and _ad_state(entry) == before,
            f"{kind} {value!r}, entered {entered}",
        )
        (kind, value), entered = await _ad_call(hass, service, payload, "ghost-id")
        R.check(
            f"[{label}] {service}: an unknown user is refused with UnknownUser",
            kind == "raised" and isinstance(value, _AdUnknownUser) and not entered
            and _ad_state(entry) == before,
            f"{kind} {value!r}, entered {entered}",
        )

    # The null control: the read-only actions run for both users.
    for service in _ad_read_only:
        for user_id in ("user-id", "admin-id"):
            (kind, value), entered = await _ad_call(hass, service, {}, user_id)
            R.check(
                f"[{label}] {service} (read-only) runs for {user_id}",
                entered == [service] and not isinstance(value, _AdUnauthorized),
                f"{kind} {value!r}, entered {entered}",
            )

    # An automation's call carries no user: it passes, as it did before.
    (kind, value), entered = await _ad_call(
        hass, "debug_collect", payloads["debug_collect"], None)
    R.check(
        f"[{label}] debug_collect with no user (an automation) runs and answers",
        entered == ["debug_collect"] and kind == "returned"
        and entry.entry_id in (value or {}).get("debug", {}),
        f"{kind} {value!r}, entered {entered}",
    )

    # An administrator reaches every handler; a refusal there is the
    # handler's own rule (no snapshot to restore), never the gate's.
    for service, payload in payloads.items():
        (kind, value), entered = await _ad_call(hass, service, payload, "admin-id")
        R.check(
            f"[{label}] {service}: an administrator reaches the handler",
            entered == [service] and not isinstance(value, _AdUnauthorized)
            and (kind == "returned" or isinstance(value, _AdHomeAssistantError)),
            f"{kind} {value!r}, entered {entered}",
        )
        if service == "reset_heat_loss_learners":
            R.check(
                f"[{label}] reset_heat_loss_learners: the admin call's response comes back",
                kind == "returned" and entry.entry_id in (value or {}).get("reset", ()),
                f"{kind} {value!r}",
            )


def _ad_registry_census() -> None:
    """The gated set, read off what registration hands the registry."""
    hass = FakeHass()
    _ad_services.async_register_services(hass)
    registered = hass.services.async_services()[_AD_DOMAIN]
    gated = {
        name for name, handler in registered.items()
        if getattr(handler, "func", None) is _ad_ha_service._async_admin_handler
    }
    R.check(
        "the admin gate wraps the eight write actions and two assistant actions",
        gated == set(_ad_admin),
        f"gated {sorted(gated)}",
    )
    R.check(
        "every other registered action is plain (registered: nineteen)",
        set(registered) - gated == set(registered) - set(_ad_admin) and len(registered) == 19,
        f"plain {sorted(set(registered) - gated)}",
    )
    responses = {
        name: hass.services.supports_response[(_AD_DOMAIN, name)] for name in sorted(_ad_admin)
    }
    R.check(
        "each admin action keeps its response mode through the helper",
        responses == {
            name: (
                "none"
                if name == "set_thermal_parameters"
                else ("only" if name in ("export_tuning_brief", "suggest_settings") else "optional")
            )
            for name in _ad_admin
        },
        str(responses),
    )


_ad_registry_census()
for _ad_label, _ad_shape in _ad_shapes.items():
    for _ad_with_sensors in (False, True):
        _ad_data = {**_ad_base, **_ad_shape, **(_ad_optional_sensors if _ad_with_sensors else {})}
        _ad_asyncio.run(_ad_drive(
            f"{_ad_label}, {'with' if _ad_with_sensors else 'without'} optional sensors", _ad_data))


R.section("firewood's estimated cost against the metered saving (R11-OWNER-WOOD-COST-SAVING)")
# Owner ruling 2026-12-02: the settlement books each heated interval's wood
# fuel as a per-source fuel line (``wood_fuel.wood_settlement``: the
# detector's free heat and the price, from one read). ``savings_months``
# subtracts it unscaled. An interval wood heated with no estimate books
# unpriced hours, and such a month states no saving. Null: a house without
# wood books no fuel line and its rows carry neither new key.
from heatpump_optimizer import const as _wc_const  # noqa: E402
from heatpump_optimizer import ledger as _wc_ledger  # noqa: E402
from heatpump_optimizer import notifier as _wc_notifier  # noqa: E402
from heatpump_optimizer import wood_fuel as _wc_wf  # noqa: E402

_WC_WOOD_CFG = {
    _wc_const.CONF_WOOD_FURNACE_ENABLED: True,
    _wc_const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
    _wc_const.CONF_EXTERNAL_HEAT_ENABLED: True,
    _wc_const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve_outlet",
    _wc_const.CONF_WOOD_TYPE: "birch",
    _wc_const.CONF_WOOD_PACKING: "packed",
    _wc_const.CONF_WOOD_PRICE_SEK_M3: 600.0,
    _wc_const.CONF_WOOD_FURNACE_EFFICIENCY: 80.0,
}
_WC_PRICE = _wc_wf.wood_sek_per_kwh(600.0, "birch", "packed", 80.0)
_WC_NO_SENSOR = {k: v for k, v in _WC_WOOD_CFG.items() if k != _wc_const.CONF_VALVE_OUTLET_TEMP_ENTITY}
_WC_NO_PRICE = {k: v for k, v in _WC_WOOD_CFG.items() if k != _wc_const.CONF_WOOD_PRICE_SEK_M3}
# Only the bottom probe: wood_fuel_ready takes either probe, so the price's own top-probe term is what refuses.
_WC_NO_TOP = {**{k: v for k, v in _WC_WOOD_CFG.items() if k != _wc_const.CONF_WOOD_TANK_TOP_ENTITY},
              _wc_const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bottom"}
_wc_settle_cases = (
    _wc_wf.wood_settlement(_WC_WOOD_CFG, True, 3.0),
    _wc_wf.wood_settlement(_WC_WOOD_CFG, False, 3.0),
    _wc_wf.wood_settlement(_WC_NO_SENSOR, True, 3.0),
    _wc_wf.wood_settlement(_WC_NO_PRICE, True, 3.0),
    _wc_wf.wood_settlement({}, True, 3.0),
)
R.check(
    "the settlement snapshot books a heated interval's free heat at the firewood price, "
    "unpriced without the price or the valve outlet probe, nothing unheated, and no wood key without wood",
    _wc_settle_cases == (
        {"wood_heated": True, "fuel": {"wood": [3.0, _WC_PRICE]}},
        {"wood_heated": False},
        {"wood_heated": True, "fuel": {"wood": [None, None]}},
        {"wood_heated": True, "fuel": {"wood": [None, None]}},
        {"wood_heated": None},
    ),
    repr(_wc_settle_cases),
)
R.check(
    "the firewood price needs the wood-tank top probe: with only the bottom probe no price is in force, "
    "though the fuel setup is ready; with the top probe the price is",
    _wc_wf.wood_fuel_sek_per_kwh(_WC_NO_TOP) is None and _wc_wf.wood_fuel_ready(_WC_NO_TOP)
    and _wc_wf.wood_fuel_sek_per_kwh(_WC_WOOD_CFG) == _WC_PRICE,
    repr((_wc_wf.wood_fuel_sek_per_kwh(_WC_NO_TOP), _wc_wf.wood_fuel_sek_per_kwh(_WC_WOOD_CFG))),
)
R.check(
    "saving_wood_cost: estimated with a price, not_counted without, None without wood",
    (_wc_wf.saving_wood_cost({"wood_fuel": {"show_whatif": True}, _wc_wf.WOOD_FUEL_PRICE_KEY: 0.4}),
     _wc_wf.saving_wood_cost({"wood_fuel": {"show_whatif": True}, _wc_wf.WOOD_FUEL_PRICE_KEY: None}),
     _wc_wf.saving_wood_cost({"wood_fuel": {"show_whatif": False}, _wc_wf.WOOD_FUEL_PRICE_KEY: 0.4}),
     _wc_wf.saving_wood_cost({})) == ("estimated", "not_counted", None, None),
)


def _wc_as_earlier_release(led):
    """``led``'s January as an earlier release booked it: no FUEL_ACCOUNT_META."""
    led.months["2026-01"]["meta"].pop(_wc_ledger.FUEL_ACCOUNT_META, None)
    return led


def _wc_month(snapshot: dict | None, *, wood: bool, intervals: int = 400, earlier: bool = False) -> list:
    """A closed January of ``intervals`` quarter-hours, each settled with the
    plan at 1.6 kW, the reference at 2.0 kW, 0.4 metered kWh and
    ``snapshot``'s wood keys; its rows read in February. ``earlier``: booked by
    an earlier release."""
    led = _wc_ledger.MonthlyLedger()
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for i in range(intervals):
        pending = {"power": 1.6, "baseline_kw": 2.0, **(snapshot or {})}
        led.observe_spot_and_settle_savings(start + timedelta(minutes=15 * i), 1.0, pending, 0.4, 0.25)
    if earlier:
        _wc_as_earlier_release(led)
    return led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), wood_configured=wood)


_wc_bare = _wc_month(None, wood=False)
_wc_unheated = _wc_month({"wood_heated": None}, wood=False)
_wc_priced = _wc_month(_wc_wf.wood_settlement(_WC_WOOD_CFG, True, 3.0), wood=True)
_wc_double = _wc_month({"wood_heated": True, "fuel": {"wood": [3.0, 2 * _WC_PRICE]}}, wood=True)
_wc_free = _wc_month({"wood_heated": True, "fuel": {"wood": [3.0, 0.0]}}, wood=True)
_wc_unpriced = _wc_month(_wc_wf.wood_settlement(_WC_NO_SENSOR, True, 3.0), wood=True)
_wc_fuel_kwh = 400 * 3.0 * 0.25
R.check(
    "a wood month's saving is reduced by its wood line, the sum of free heat x dt x price over its intervals, "
    "linear in the price",
    abs((_wc_free[0]["savings_sek"] - _wc_priced[0]["savings_sek"]) - round(_wc_fuel_kwh * _WC_PRICE, 2)) <= 0.011
    and abs((_wc_free[0]["savings_sek"] - _wc_double[0]["savings_sek"])
            - 2 * (_wc_free[0]["savings_sek"] - _wc_priced[0]["savings_sek"])) <= 0.011
    and _wc_priced[0]["fuel_sek"] == {"wood": round(_wc_fuel_kwh * _WC_PRICE, 2)}
    and _wc_priced[0]["saving_wood_cost"] == "estimated",
    repr((_wc_free[0], _wc_priced[0])),
)
R.check(
    "a month wood heated without an estimate states no saving and says firewood's cost is not counted",
    _wc_unpriced[0]["savings_sek"] is None and _wc_unpriced[0]["savings_pct"] is None
    and _wc_unpriced[0]["saving_wood_cost"] == "not_counted" and "fuel_sek" not in _wc_unpriced[0]
    and _wc_unpriced[0]["baseline_sek"] == _wc_free[0]["baseline_sek"],
    repr(_wc_unpriced[0]),
)


def _wc_receipt(rows: list, wood: dict) -> dict:
    """The monthly receipt event's data for January's ``rows`` and ``wood``'s payload keys."""
    data = {"insight": {"monthly_report": {"month": "2026-01", "total_sek": 10.0}},
            "savings_months": rows, "currency": "SEK", **wood}
    return _wc_notifier._monthly_receipt(data)["receipt"].data


# The receipt's label is its month row's (ledger _fuel_columns), never the price
# in force when it fires (review block on 7c412fc19c87). A priced month is read
# once the price is gone. A month booked before the fuel line is read once a
# price is in force. Each row is read under both payloads. The nulls are the
# payload that agrees with the row, and a house without wood.
_WC_PAYLOADS = ({"wood_fuel": {"show_whatif": True}, _wc_wf.WOOD_FUEL_PRICE_KEY: _WC_PRICE},
                {"wood_fuel": {"show_whatif": True}, _wc_wf.WOOD_FUEL_PRICE_KEY: None})
_wc_pre_line = _wc_month(None, wood=True, earlier=True)
_wc_events = tuple(
    tuple(_wc_receipt(rows, wood).get("saving_wood_cost", "ABSENT") for wood in (*_WC_PAYLOADS, {}))
    + (rows[0].get("saving_wood_cost", "ABSENT"), _wc_receipt(rows, _WC_PAYLOADS[0])["saving_sek"])
    for rows in (_wc_priced, _wc_pre_line, _wc_bare))
R.check(
    "the receipt event's saving_wood_cost is its month row's whatever price is in force when it fires: estimated "
    "beside a saving that subtracted firewood, not_counted beside a withheld one, absent without wood; "
    "an optional key of the fired data",
    _wc_events == (
        ("estimated",) * 4 + (_wc_priced[0]["savings_sek"],),
        ("not_counted",) * 4 + (None,),
        ("ABSENT",) * 4 + (_wc_bare[0]["savings_sek"],),
    )
    and _wc_priced[0]["savings_sek"] is not None
    and "saving_wood_cost" in _wc_notifier.OPTIONAL_EVENT_DATA
    and "saving_wood_cost" in _wc_notifier.EVENT_DATA[_wc_notifier.EVENT_MONTHLY_RECEIPT],
    repr(_wc_events),
)
_wc_fired = tuple(
    _wc_notifier._event_data(_wc_notifier.EVENT_MONTHLY_RECEIPT, _wc_receipt(rows, wood))
    for rows, wood in ((_wc_bare, {}), (_wc_priced, _WC_PAYLOADS[0])))
R.check(
    "the fired receipt carries every listed key, null where unset, but saving_wood_cost only where set",
    "saving_wood_cost" not in _wc_fired[0] and _wc_fired[1]["saving_wood_cost"] == "estimated"
    and "entry_id" in _wc_fired[0] and _wc_fired[0]["entry_id"] is None
    and set(_wc_fired[1]) == set(_wc_notifier.EVENT_DATA[_wc_notifier.EVENT_MONTHLY_RECEIPT]),
    repr(_wc_fired),
)
_wc_uncovered = _wc_ledger.MonthlyLedger()
_wc_uncovered.observe_spot_and_settle_savings(
    datetime(2026, 1, 3, tzinfo=timezone.utc), 1.0,
    {"power": 1.6, "baseline_kw": None, **_wc_wf.wood_settlement(_WC_WOOD_CFG, True, 3.0)}, 0.4, 0.25)
R.check(
    "an interval no plan covered books no fuel line, as it books no saving; the row's saving is in whole cents",
    not any(name.startswith(_wc_ledger.FUEL_LINE_PREFIX) for name in _wc_uncovered.month_summary("2026-01"))
    and _wc_priced[0]["savings_sek"] == round(_wc_priced[0]["savings_sek"], 2)
    and _wc_priced[0]["savings_sek"] != round(_wc_priced[0]["savings_sek"], 1),
    repr((_wc_uncovered.month_summary("2026-01"), _wc_priced[0]["savings_sek"])),
)


def _wc_coord(wood: bool):
    """A coordinator with wood fully priced and a burning fire (detector at 3 kW), or none."""
    from heatpump_optimizer.plan_step import plan_step_start
    from homeassistant.util import dt as _wc_dt

    cfg = {"tibber_token": "x", "weather_entity": "weather.home", **(_WC_WOOD_CFG if wood else {})}
    coord = Coord(FakeHass(), FakeEntry(data=cfg))
    coord._external_heat.state.active, coord._external_heat.state.free_heat_kw = True, 3.0
    coord._current_action = {"power": 1.0, "dhw_power": 0.0}
    coord._record_accuracy()
    now = plan_step_start(_wc_dt.now())
    record = coord._solve_record(now, coord._forecast_arrays(now))
    return coord._pending_prediction, record.inputs.forecast.fuel_sek_per_kwh


(_wc_snap, _wc_series), (_wc_snap0, _wc_series0) = _wc_coord(True), _wc_coord(False)
R.check(
    "the coordinator hands the solve the firewood price and books the snapshot's fuel from the detector; "
    "without wood the price is None and the snapshot has no fuel",
    _wc_series == {"wood": _WC_PRICE} and _wc_snap.get("wood_heated") is True
    and _wc_snap.get("fuel") == {"wood": [3.0, _WC_PRICE]}
    and _wc_series0 == {"wood": None} and _wc_snap0.get("wood_heated") is None and "fuel" not in _wc_snap0,
    repr((_wc_series, _wc_snap.get("fuel"), _wc_series0, _wc_snap0.get("wood_heated"))),
)
R.check(
    "a house without wood keeps its rows bit for bit: no fuel line, no fuel_sek, no saving_wood_cost",
    _wc_bare == _wc_unheated and "fuel_sek" not in _wc_bare[0] and "saving_wood_cost" not in _wc_bare[0]
    and _wc_bare[0]["savings_sek"] is not None,
    repr(_wc_bare[0]),
)
# Design verdict note w9: with the detector off free_heat_kw never leaves 0, so
# wood with a price is never estimated: every interval books unpriced hours and
# the row states no saving. A coil keeps wood_fuel_ready true with detection
# off, so only the detector term refuses. Null: the same house detecting.
_WC_NO_DETECT = {**_WC_WOOD_CFG, _wc_const.CONF_EXTERNAL_HEAT_ENABLED: False,
                 _wc_const.CONF_DHW_WOOD_COIL_ENABLED: True}
_wc_off = _wc_month(_wc_wf.wood_settlement(_WC_NO_DETECT, False, 0.0), wood=True)
_wc_on_cold = _wc_month(_wc_wf.wood_settlement(_WC_WOOD_CFG, False, 0.0), wood=True)
R.check(
    "wood with a price, a coil and the detector off is never estimated: no price in force, every interval unpriced, "
    "no saving stated; with the detector on and no fire the saving stands, estimated",
    _wc_wf.wood_fuel_sek_per_kwh(_WC_NO_DETECT) is None
    and _wc_wf.saving_wood_cost({"wood_fuel": {"show_whatif": True}, **_wc_wf.wood_fuel_price(_WC_NO_DETECT)})
    == "not_counted"
    and _wc_off[0]["saving_wood_cost"] == "not_counted" and _wc_off[0]["savings_sek"] is None
    and _wc_on_cold[0]["saving_wood_cost"] == "estimated" and _wc_on_cold[0]["savings_sek"] is not None,
    repr((_wc_off[0], _wc_on_cold[0])),
)
# A wood house's month booked before its fuel line existed (no wood keys in its
# snapshots, so no FUEL_BASIS_META, and no FUEL_ACCOUNT_META) charged no
# firewood: it states no saving rather than reading estimated. Null: the same
# month on a house without wood.
_wc_old_wood, _wc_old_plain = (_wc_month(None, wood=w, earlier=True) for w in (True, False))
R.check(
    "a wood house's month booked before the fuel line states no saving and says not_counted; without wood "
    "the same month keeps its saving and gains no wood key",
    _wc_old_wood[0]["saving_wood_cost"] == "not_counted" and _wc_old_wood[0]["savings_sek"] is None
    and _wc_old_plain[0]["savings_sek"] is not None and "saving_wood_cost" not in _wc_old_plain[0],
    repr((_wc_old_wood[0], _wc_old_plain[0])),
)
_wc_basis_led = _wc_ledger.MonthlyLedger()
_wc_basis_led.observe_spot_and_settle_savings(datetime(2026, 1, 9, tzinfo=timezone.utc), 1.0,
                                              {"baseline_kw": 2.0, "power": 1.0, "wood_heated": False}, 1.0, 1.0)
R.check(
    "the fuel basis and the fuel-account stamp are one fold on the month's first booking, as the reference basis is",
    all(_wc_basis_led.months["2026-01"]["meta"].get(name) == {"sum": 1.0, "count": 1}
        for name in (_wc_ledger.FUEL_BASIS_META, _wc_ledger.FUEL_ACCOUNT_META)),
    repr(_wc_basis_led.months["2026-01"]["meta"]),
)
# Wood configured mid-month: the month's first bookings carried no wood keys, so
# no fuel basis, but its fuel-account stamp says fuel was accounted from the
# first: the month states a saving, less the wood booked since. The same
# bookings by an earlier release (no stamp) state none. Null: wood keys from
# the first.
def _wc_mid_led(snapshot: dict, *, earlier: bool = False, late: int = 200):
    """January booked plain for its first ``late`` quarter-hours, then with
    ``snapshot``: wood configured mid-month, so no fuel basis, only the later
    bookings' marks."""
    led = _wc_ledger.MonthlyLedger()
    for i in range(400):
        led.observe_spot_and_settle_savings(datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=15 * i),
                                            1.0, {"power": 1.6, "baseline_kw": 2.0, **(snapshot if i >= late else {})},
                                            0.4, 0.25)
    return _wc_as_earlier_release(led) if earlier else led


_wc_burn = _wc_wf.wood_settlement(_WC_WOOD_CFG, True, 3.0)
_wc_mid = (_wc_mid_led(_wc_burn), _wc_mid_led(_wc_burn, late=0), _wc_mid_led(_wc_burn, earlier=True))
_wc_mid_rows = tuple(led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), wood_configured=True)[0]
                     for led in _wc_mid)
R.check(
    "a month whose wood was configured after its first booking states a saving less the wood booked since, with "
    "no fuel basis; booked by an earlier release it states none; with wood from the first it subtracts all of it",
    _wc_ledger.FUEL_BASIS_META not in _wc_mid[0].months["2026-01"]["meta"]
    and _wc_ledger.FUEL_ACCOUNT_META in _wc_mid[0].months["2026-01"]["meta"]
    and _wc_mid_rows[0]["saving_wood_cost"] == "estimated"
    and _wc_mid_rows[0]["fuel_sek"] == {"wood": round(200 * 3.0 * 0.25 * _WC_PRICE, 2)}
    and abs(_wc_mid_rows[0]["savings_sek"] - (_wc_mid_rows[0]["baseline_sek"] - _wc_mid_rows[0]["actual_sek"]
                                              - _wc_mid_rows[0]["fuel_sek"]["wood"])) <= 0.011
    and _wc_mid_rows[1]["fuel_sek"] == {"wood": round(_wc_fuel_kwh * _WC_PRICE, 2)}
    and _wc_mid_rows[1]["saving_wood_cost"] == "estimated" and _wc_mid_rows[1]["savings_sek"] is not None
    and _wc_mid_rows[2]["saving_wood_cost"] == "not_counted" and _wc_mid_rows[2]["savings_sek"] is None,
    repr(_wc_mid_rows),
)
# D12 row, wood removed after months were booked with it (review block on
# 18a499c9f19c): a month's wood is its own record's, never the config in force
# when it is read. The months: priced, unpriced, fireless and detector-off, and
# mid-month ones marked by a fuel line, a wood-free pair or unpriced hours.
# Each reads the same row with wood removed: label, fuel, saving and
# calibration alike, and so does its receipt event. The floor month's meter
# reads under its plan, so a meter basis would move its figures. Null: no wood
# record, no label.
def _wc_rows_led(led) -> tuple:
    return tuple(led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), wood_configured=w)[0]
                 for w in (True, False))


_wc_gone_floor = _wc_ledger.MonthlyLedger()
for _hour in range(24):
    _wc_gone_floor.observe_spot_and_settle_savings(datetime(2026, 1, 9, _hour, tzinfo=timezone.utc), 1.0,
                                                   {"baseline_kw": 2.0, "power": 1.0, "wood_heated": True}, 0.8, 1.0)


_wc_gone = {
    "mid_fireless": _wc_rows_led(_wc_mid_led(_wc_wf.wood_settlement(_WC_WOOD_CFG, False, 0.0))),
    "mid_unpriced": _wc_rows_led(_wc_mid_led(_wc_wf.wood_settlement(_WC_NO_SENSOR, True, 3.0))),
    "priced": (_wc_priced[0], _wc_month(_wc_wf.wood_settlement(_WC_WOOD_CFG, True, 3.0), wood=False)[0]),
    "unpriced": (_wc_unpriced[0], _wc_month(_wc_wf.wood_settlement(_WC_NO_SENSOR, True, 3.0), wood=False)[0]),
    "fireless": (_wc_on_cold[0], _wc_month(_wc_wf.wood_settlement(_WC_WOOD_CFG, False, 0.0), wood=False)[0]),
    "detector_off": (_wc_off[0], _wc_month(_wc_wf.wood_settlement(_WC_NO_DETECT, False, 0.0), wood=False)[0]),
    "mid_month": _wc_rows_led(_wc_mid[0]),
    "old_mid_fireless": _wc_rows_led(_wc_mid_led(_wc_wf.wood_settlement(_WC_WOOD_CFG, False, 0.0), earlier=True)),
    "old_mid_unpriced": _wc_rows_led(_wc_mid_led(_wc_wf.wood_settlement(_WC_NO_SENSOR, True, 3.0), earlier=True)),
    "old_mid_month": _wc_rows_led(_wc_mid[2]),
    "floor": _wc_rows_led(_wc_gone_floor),
}
R.check(
    "a month booked with wood reads the same row once wood is removed: its label, fuel, saving and calibration "
    "are its own record's; a month with no wood record carries no label without wood",
    all(kept == gone and "saving_wood_cost" in gone for kept, gone in _wc_gone.values())
    and _wc_gone["priced"][1]["saving_wood_cost"] == "estimated" and "wood" in _wc_gone["priced"][1]["fuel_sek"]
    and _wc_gone["unpriced"][1]["saving_wood_cost"] == "not_counted"
    and all(_wc_gone[name][1]["savings_sek"] is None
            for name in ("mid_unpriced", "old_mid_fireless", "old_mid_unpriced", "old_mid_month"))
    and all(_wc_gone[name][1]["savings_sek"] is not None for name in ("mid_fireless", "mid_month"))
    and _wc_gone["unpriced"][1]["savings_sek"] is None
    and _wc_gone["floor"][1]["calibration_basis"] == "wood_floor"
    and _wc_gone["floor"][1]["meter_calibration"] == 1.0
    and tuple(_wc_receipt([_wc_gone[name][1]], {}).get("saving_wood_cost") for name in ("priced", "unpriced"))
    == ("estimated", "not_counted")
    and "saving_wood_cost" not in _wc_old_plain[0],
    repr(_wc_gone),
)
# The open month is an estimate: its fuel scales by coverage_factor, as its two
# columns do, so the saving subtracts the scaled fuel. Read mid-month the factor
# is not 1, which every closed-month check above leaves unread.
_wc_open_led = _wc_ledger.MonthlyLedger()
for _i in range(400):
    _wc_open_led.observe_spot_and_settle_savings(
        datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=15 * _i), 1.0,
        {"power": 1.6, "baseline_kw": 2.0, **_wc_wf.wood_settlement(_WC_WOOD_CFG, True, 3.0)}, 0.4, 0.25)
_wc_open_now = datetime(2026, 1, 5, 4, tzinfo=timezone.utc)
_wc_open_factor = _wc_ledger.coverage_factor(_wc_open_led.months["2026-01"]["meta"], _wc_open_now)
_wc_open_row = _wc_open_led.savings_months(_wc_open_now, wood_configured=True)[0]
_wc_open_fuel = _wc_open_led.line("2026-01", _wc_ledger.FUEL_LINE_PREFIX + "wood")["sek"]
R.check(
    "the open month's fuel is scaled by its coverage factor, as its columns are, and its saving subtracts that",
    _wc_open_row["estimated"] and _wc_open_factor is not None and abs(_wc_open_factor - 1.0) > 0.5
    and _wc_open_row["fuel_sek"] == {"wood": round(_wc_open_fuel * _wc_open_factor, 2)}
    and abs(_wc_open_row["savings_sek"] - (_wc_open_row["baseline_sek"] - _wc_open_row["actual_sek"]
                                           - _wc_open_fuel * _wc_open_factor)) <= 0.011,
    repr((_wc_open_factor, _wc_open_fuel, _wc_open_row)),
)
# The wood floor (design section 5, arm M1): every interval wood-heated, so
# the calibration takes the floor branch. Over b x u x o it is never further
# from the pump's power-level error b than the uncalibrated 1.0 where o <= u.
# Nor is it further than the raw meter where the net displacement u - o >= |b - 1|.
# The design's "u >= |b - 1|" omits o, and b=0.8, u=0.2, o=0.2 refutes it.
def _wc_floor(b, u, o):
    led = _wc_ledger.MonthlyLedger()
    for hour in range(24):
        led.observe_spot_and_settle_savings(datetime(2026, 1, 9, hour, tzinfo=timezone.utc), 1.0,
                                            {"baseline_kw": 2.0, "power": 1.0, "wood_heated": True}, b - u + o, 1.0)
    return led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), wood_configured=True)[0]["meter_calibration"]


_wc_floor_rows = [(b, u, o, _wc_floor(b, u, o)) for b in (0.8, 1.0, 1.2) for u in (0.0, 0.2) for o in (0.0, 0.2)]
R.check(
    "the wood floor is never further from b than the uncalibrated 1.0 where o <= u, nor than the raw meter "
    "where u - o >= |b - 1|",
    all(abs(c - b) <= abs(1.0 - b) + 1e-12 for b, u, o, c in _wc_floor_rows if o <= u)
    and all(abs(c - b) <= abs(u - o) + 1e-12 for b, u, o, c in _wc_floor_rows if u - o >= abs(b - 1.0) - 1e-12),
    repr(_wc_floor_rows),
)
_wc_half = _wc_ledger.MonthlyLedger()
for _wc_entry in ([2.0, None], [None, 0.4]):
    _wc_half.observe_spot_and_settle_savings(datetime(2026, 1, 9, tzinfo=timezone.utc), 1.0, {
        "baseline_kw": 2.0, "power": 1.0, "wood_heated": True, "fuel": {"wood": _wc_entry}}, 1.0, 1.0)
R.check(
    "a fuel entry with only one of kW and price finite books no fuel line, only unpriced hours",
    not any(name.startswith(_wc_ledger.FUEL_LINE_PREFIX) for name in _wc_half.months["2026-01"]["lines"])
    and _wc_half.meta_mean("2026-01", "wood" + _wc_ledger.UNPRICED_META_SUFFIX) is not None,
    repr(_wc_half.months["2026-01"]),
)
R.check(
    "a house without wood publishes no firewood price key, and a wood house publishes it",
    not _wc_wf.wood_furnace_on({}) and _wc_wf.wood_fuel_price({}) == {}
    and _wc_wf.wood_fuel_price(_WC_WOOD_CFG) == {"wood_fuel_sek_per_kwh": _wc_wf.wood_fuel_sek_per_kwh(_WC_WOOD_CFG)},
    repr((_wc_wf.wood_fuel_price({}), _wc_wf.wood_fuel_price(_WC_WOOD_CFG))),
)
R.check(
    "savings_pct omits the figure at a baseline of exactly 0.01 SEK and states it just above",
    _wc_ledger.savings_pct(0.01, 1.0) is None and _wc_ledger.savings_pct(0.0101, 1.0) is not None,
    repr((_wc_ledger.savings_pct(0.01, 1.0), _wc_ledger.savings_pct(0.0101, 1.0))),
)


# ---------------------------------------------------------------------------
# R11-OUTSIDE-HYBRID-SOURCE-P4 part 4 (#4001, Markus8510): settled fuel,
# hybrid basis meta, unpriced hours, and D12 hybrid-removed row parity.
# ---------------------------------------------------------------------------
R.section("R11-OUTSIDE-HYBRID-SOURCE-P4 part 4 (#4001, Markus8510): settled hybrid fuel and ledger")
from heatpump_optimizer import const as _hs_const, coordinator as _hs_cm, hybrid_source as _hs_hy  # noqa: E402
from heatpump_optimizer.inputs import InputReader as _HsReader  # noqa: E402

_HS_P4_CFG = {
    _hs_const.CONF_HYBRID_SOURCE_ENABLED: True,
    _hs_const.CONF_MIXING_VALVE_MODE: "manual",
    _hs_const.CONF_BUFFER_TANK_VOLUME: 750.0,
    _hs_const.CONF_HYBRID_SOURCE_COST: 0.5,
}
_HS_P4_AV = {**_HS_P4_CFG, _hs_const.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "input_boolean.boiler"}
_HS_P4_WOOD_BOTH = {**_HS_P4_CFG, _hs_const.CONF_WOOD_FURNACE_ENABLED: True}


def _hs_p4_pending(cfg, states=None, flags=_hs_hy.HybridFlags(), cooling=False):
    now = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)
    hass = FakeHass(states or {})
    return _hs_hy.pending_settlement(cfg, flags, _HsReader(hass, cfg, now=now), cooling=cooling)


def _hs_p4_month(snaps, hybrid_configured=True, late=False, earlier=False):
    led = _wc_ledger.MonthlyLedger()
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for i in range(400):
        snap = {} if late and i < 200 else (snaps[i] if isinstance(snaps, list) else snaps)
        led.observe_spot_and_settle_savings(
            t0 + timedelta(minutes=15 * i), 1.0,
            {"power": 1.6, "baseline_kw": 2.0, **snap}, 0.4, 0.25)
    if earlier:
        _wc_as_earlier_release(led)
    return led, led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc),
                                   hybrid_configured=hybrid_configured)[0]


_hs_p4_p_ok = _hs_p4_pending(_HS_P4_CFG)
_hs_p4_s_ok = _hs_hy.settled_snapshot(_HS_P4_CFG, _hs_p4_p_ok, (2.0, 0.0), 0.25)
_hs_p4_s_idle = _hs_hy.settled_snapshot(_HS_P4_CFG, _hs_p4_p_ok, (0.0, 0.0), 0.25)
_hs_p4_p_nocost = _hs_p4_pending({k: v for k, v in _HS_P4_CFG.items() if k != _hs_const.CONF_HYBRID_SOURCE_COST})
_hs_p4_s_nocost_hit = _hs_hy.settled_snapshot(_HS_P4_CFG, _hs_p4_p_nocost, (2.0, 0.0), 0.25)
_hs_p4_s_nocost_idle = _hs_hy.settled_snapshot(_HS_P4_CFG, _hs_p4_p_nocost, (0.0, 0.0), 0.25)
_hs_p4_s_noreplay = _hs_hy.settled_snapshot(_HS_P4_CFG, _hs_p4_p_ok, None, 0.25)
_hs_p4_s_unavail = {
    "disabled": _hs_hy.settled_snapshot(
        _HS_P4_CFG, _hs_p4_pending(_HS_P4_CFG, flags=_hs_hy.HybridFlags(enabled=False)), None, 0.25),
    "off": _hs_hy.settled_snapshot(
        _HS_P4_AV, _hs_p4_pending(_HS_P4_AV, {"input_boolean.boiler": FakeState("off")}), None, 0.25),
    "cooling": _hs_hy.settled_snapshot(
        _HS_P4_CFG, _hs_p4_pending(_HS_P4_CFG, cooling=True), None, 0.25),
}
_hs_p4_s_unmod = {
    "manual": _hs_hy.settled_snapshot(
        _HS_P4_CFG, _hs_p4_pending(_HS_P4_CFG, flags=_hs_hy.HybridFlags(manual=True)), (2.0, 0.0), 0.25),
    "unknown": _hs_hy.settled_snapshot(
        _HS_P4_AV, _hs_p4_pending(_HS_P4_AV, {"input_boolean.boiler": FakeState("unknown")}), None, 0.25),
    "stale": _hs_hy.settled_snapshot(
        _HS_P4_AV, {"hybrid_basis": True, "hybrid_reason": _hs_hy.REASON_STALE, "hybrid_cost": 0.5},
        (2.0, 0.0), 0.25),
    "bad_dt": _hs_hy.settled_snapshot(_HS_P4_CFG, _hs_p4_p_ok, (2.0, 0.0), 0.0),
}
_hs_p4_s_old_av = _hs_hy.settled_snapshot(
    _HS_P4_AV,
    _hs_p4_pending(_HS_P4_AV, {"input_boolean.boiler": FakeState(
        "on", last_updated=datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc) - timedelta(days=2),
        last_reported=datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc) - timedelta(days=2))}),
    (2.0, 0.0), 0.25)
R.check(
    "part 4 pending & settled_snapshot: priced heat emits kW & cost, idle/unavailable omit fuel and keep "
    "hybrid_basis, unmodelled/missing cost emit unpriced entry, and wood+hybrid / unconfigured emit empty",
    _hs_p4_s_ok == {"hybrid_basis": True, "fuel": {"hybrid": [8.0, 0.5]}}
    and _hs_p4_s_old_av == {"hybrid_basis": True, "fuel": {"hybrid": [8.0, 0.5]}}
    and _hs_p4_s_idle == {"hybrid_basis": True}
    and _hs_p4_s_nocost_hit == {"hybrid_basis": True, "fuel": {"hybrid": [8.0, None]}}
    and _hs_p4_s_nocost_idle == {"hybrid_basis": True}
    and _hs_p4_s_noreplay == {"hybrid_basis": True, "fuel": {"hybrid": [None, 0.5]}}
    and all(v == {"hybrid_basis": True} for v in _hs_p4_s_unavail.values())
    and all(v == {"hybrid_basis": True, "fuel": {"hybrid": [None, 0.5]}} for v in _hs_p4_s_unmod.values())
    and _hs_p4_pending({}) == {} and _hs_hy.settled_snapshot({}, {}, (2.0, 0.0), 0.25) == {}
    and _hs_p4_pending(_HS_P4_WOOD_BOTH) == {} and _hs_hy.settled_snapshot(_HS_P4_WOOD_BOTH, {"hybrid_basis": True}, (2.0, 0.0), 0.25) == {},
    f"ok={_hs_p4_s_ok} idle={_hs_p4_s_idle} nocost={_hs_p4_s_nocost_hit}/{_hs_p4_s_nocost_idle} "
    f"noreplay={_hs_p4_s_noreplay} unavail={_hs_p4_s_unavail} unmod={_hs_p4_s_unmod}",
)

_, _hs_p4_row_plain = _hs_p4_month({}, hybrid_configured=False)
_hs_p4_led_ok, _hs_p4_row_ok = _hs_p4_month({**_hs_p4_p_ok, **_hs_p4_s_ok})
_, _hs_p4_row_off = _hs_p4_month(_hs_p4_s_unavail["off"])
_, _hs_p4_row_dis = _hs_p4_month(_hs_p4_s_unavail["disabled"])
_, _hs_p4_row_cool = _hs_p4_month(_hs_p4_s_unavail["cooling"])
_, _hs_p4_row_man = _hs_p4_month(_hs_p4_s_unmod["manual"])
_, _hs_p4_row_unk = _hs_p4_month(_hs_p4_s_unmod["unknown"])
_, _hs_p4_row_nocost = _hs_p4_month(_hs_p4_s_nocost_hit)
_, _hs_p4_row_pre = _hs_p4_month({}, hybrid_configured=True, earlier=True)
_, _hs_p4_row_added = _hs_p4_month({}, hybrid_configured=True)
_hs_p4_old_mid = [_hs_p4_month(snap, late=True, earlier=True) for snap in
                  ({**_hs_p4_p_ok, **_hs_p4_s_ok}, _hs_p4_s_unmod["manual"], _hs_p4_s_idle)]
_hs_p4_led_mid_p, _hs_p4_row_mid_p = _hs_p4_month({**_hs_p4_p_ok, **_hs_p4_s_ok}, late=True)
_hs_p4_led_mid_u, _hs_p4_row_mid_u = _hs_p4_month(_hs_p4_s_unmod["manual"], late=True)
_hs_p4_led_mid_i, _hs_p4_row_mid_i = _hs_p4_month(_hs_p4_s_idle, late=True)

R.check(
    "part 4 ledger: priced fuel reduces saving, stamps HYBRID_FUEL_BASIS_META (not wood FUEL_BASIS_META), "
    "unavailable equals mode-off saving bit-for-bit, unmodelled and earlier-release pre-hybrid/mid-month give "
    "savings_sek None, a source added mid-month subtracts the fuel booked since",
    _hs_p4_row_ok.get("fuel_sek") == {"hybrid": 400.0}
    and abs(_hs_p4_row_ok["savings_sek"] - (_hs_p4_row_plain["savings_sek"] - 400.0)) < 1e-9
    and _hs_p4_row_ok.get("saving_hybrid_cost") == "estimated"
    and "saving_wood_cost" not in _hs_p4_row_ok
    and _hs_p4_row_ok["calibration_basis"] == "meter"
    and _wc_ledger.FUEL_BASIS_META not in (_hs_p4_led_ok.months["2026-01"].get("meta") or {})
    and _wc_ledger.HYBRID_FUEL_BASIS_META in (_hs_p4_led_ok.months["2026-01"].get("meta") or {})
    and not _wc_ledger.wood_month(_hs_p4_led_ok.months["2026-01"], False)
    and _hs_p4_row_off["savings_sek"] == _hs_p4_row_plain["savings_sek"]
    and _hs_p4_row_dis["savings_sek"] == _hs_p4_row_plain["savings_sek"]
    and _hs_p4_row_cool["savings_sek"] == _hs_p4_row_plain["savings_sek"]
    and _hs_p4_row_off.get("saving_hybrid_cost") == "estimated"
    and all(r["savings_sek"] is None and r.get("saving_hybrid_cost") == "not_counted"
            for r in (_hs_p4_row_man, _hs_p4_row_unk, _hs_p4_row_nocost,
                      _hs_p4_row_pre, _hs_p4_row_mid_u, *(row for _, row in _hs_p4_old_mid)))
    and _hs_p4_row_mid_p["fuel_sek"] == {"hybrid": 200.0}
    and abs(_hs_p4_row_mid_p["savings_sek"] - (_hs_p4_row_plain["savings_sek"] - 200.0)) < 1e-9
    and _hs_p4_row_mid_i["savings_sek"] == _hs_p4_row_added["savings_sek"] == _hs_p4_row_plain["savings_sek"]
    and all(r.get("saving_hybrid_cost") == "estimated" for r in (_hs_p4_row_mid_p, _hs_p4_row_mid_i, _hs_p4_row_added))
    and "saving_hybrid_cost" not in _hs_p4_row_plain,
    f"ok={_hs_p4_row_ok} off={_hs_p4_row_off} pre={_hs_p4_row_pre}",
)

# D12 hybrid removed: every mark hybrid_month reads, each alone, preserves kept == gone & label.
_hs_p4_removed = {
    "priced": _hs_p4_led_ok,
    "idle": _hs_p4_month(_hs_p4_s_idle)[0],
    "off": _hs_p4_month(_hs_p4_s_unavail["off"])[0],
    "unmodelled": _hs_p4_month(_hs_p4_s_unmod["manual"])[0],
    "mid_priced": _hs_p4_led_mid_p,
    "mid_unmodelled": _hs_p4_led_mid_u,
    "earlier_mid_priced": _hs_p4_old_mid[0][0],
}
_hs_p4_rem_bad = {
    k: (kept, gone)
    for k, led in _hs_p4_removed.items()
    for kept, gone in ([
        led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), hybrid_configured=hc)[0]
        for hc in (True, False)],)
    if kept != gone or "saving_hybrid_cost" not in gone
}
_hs_p4_null_led = _hs_p4_month({}, hybrid_configured=False)[0]
_hs_p4_null_row = _hs_p4_null_led.savings_months(
    datetime(2026, 2, 10, tzinfo=timezone.utc), hybrid_configured=False)[0]
R.check(
    "part 4 D12 removed: every mark hybrid_month reads preserves row equality and label once config removed; "
    "plain month has no label",
    not _hs_p4_rem_bad and "saving_hybrid_cost" not in _hs_p4_null_row
    and _wc_ledger.hybrid_month({"lines": {_wc_ledger.FUEL_LINE_PREFIX + "hybrid": {}}, "meta": {}}, False)
    and _wc_ledger.hybrid_month({"lines": {}, "meta": {"hybrid" + _wc_ledger.UNPRICED_META_SUFFIX: {}}}, False)
    and _wc_ledger.hybrid_month({"lines": {}, "meta": {_wc_ledger.HYBRID_FUEL_BASIS_META: {}}}, False),
    f"bad={_hs_p4_rem_bad} null={_hs_p4_null_row}",
)

# End-to-end Coordinator 2-interval loop: reading at start of interval 1 is captured
# before interval 2 overwrites observed().reading, and replay settles into ledger + _grid_view.
from types import MethodType as _HsMethodType  # noqa: E402
from homeassistant.util import dt as _hs_dt  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult as _HsOptRes  # noqa: E402


def _hs_p4_coord_loop():
    hass = FakeHass({
        "sensor.indoor": FakeState("21.0", attributes={"unit_of_measurement": "\u00b0C"}),
        "sensor.outdoor": FakeState("-5.0", attributes={"unit_of_measurement": "\u00b0C"}),
        "input_boolean.boiler": FakeState("on"),
    })
    cfg = {
        "tibber_token": "x", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        **_HS_P4_AV,
    }
    c = _hs_cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    c._mode = "auto"
    t0 = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)
    c._prices = [{"starts_at": (t0 + timedelta(hours=h)).isoformat(), "total": 1.0, "price": 1.0} for h in range(30)]
    opt = SimpleNamespace(
        room_temp_trajectory=[21.0] * 97, upper_temp_trajectory=[], zone_temps={},
        power_schedule=[1.0] * 96, dhw_power_schedule=[0.0] * 96,
        baseline_power_schedule=[2.0] * 96, baseline_power_kw=2.0,
    )
    opt.sensor_trajectory = _HsMethodType(_HsOptRes.sensor_trajectory, opt)
    opt.zone_trajectories = _HsMethodType(_HsOptRes.zone_trajectories, opt)
    c._optimization_result = opt
    c._current_state.room_temperature = 21.0
    c._current_state.outdoor_temperature = -5.0
    c._current_action = {"power": 1.0, "mode": "heat", "baseline_kw": 2.0}
    try:
        for _i in range(97):
            _hs_dt.freeze(t0 + timedelta(minutes=15 * _i))
            # Interval 1 captures boiler ON (reading=on, cost=0.5) into _pending_prediction;
            # then observed().reading is overwritten to OFF before t1 settlement, while
            # _observe_hybrid_interval replayed (2.0, 0.0) for [t0, t1].
            if _i == 0:
                c.hass.states.set("input_boolean.boiler", FakeState("on"))
            c._record_accuracy()
            if _i == 0:
                c.hass.states.set("input_boolean.boiler", FakeState("off"))
            _hs_hy.observe(c, reading=SimpleNamespace(ok=True, flag=False, stale=False),
                           interval=(2.0, 0.0) if _i == 0 else (0.0, 0.0), settled=(2.0, 0.0) if _i == 0 else (0.0, 0.0))
        _hs_dt.freeze(t0 + timedelta(days=2))
        grid = c._grid_view()
    finally:
        _hs_dt.freeze(None)
    row = grid["savings_months"][0]
    line = c._ledger.line("2026-01", _wc_ledger.FUEL_LINE_PREFIX + "hybrid")
    return line, row


_hs_p4_e2e_line, _hs_p4_e2e_row = _hs_p4_coord_loop()
R.check(
    "part 4 coordinator loop: captured interval-start reason/cost survives interval-2 reading overwrite "
    "and settles replayed heat into ledger line + _grid_view row",
    abs(_hs_p4_e2e_line["kwh"] - 2.0) < 1e-9
    and abs(_hs_p4_e2e_line["sek"] - 1.0) < 1e-9
    and _hs_p4_e2e_row.get("fuel_sek") == {"hybrid": 31.0}
    and _hs_p4_e2e_row.get("saving_hybrid_cost") == "estimated",
    f"line={_hs_p4_e2e_line} row={_hs_p4_e2e_row}",
)


# Fix review 22e34a8a defect 1, driven through ``_update_current_state`` and ``_record_accuracy``.
# Some intervals the fabric learners do not close: hot water, a short refresh, an unread meter,
# no solve yet, the switch or cooling turning after the interval opened, a boiler turned on since
# the last solve. Each is replayed under the source its settlement opened with, so the month
# keeps a saving. A source available with no price still states none: the null control.
import asyncio as _hs_aio  # noqa: E402
from heatpump_optimizer.inputs import InputReader as _HsInReader  # noqa: E402


def _hs_r3_coord(boiler="on", cost=0.5, mode_entity=False):
    states = {
        "sensor.indoor": FakeState("20.5", attributes={"unit_of_measurement": "\u00b0C"}),
        "sensor.outdoor": FakeState("-5.0", attributes={"unit_of_measurement": "\u00b0C"}),
        "sensor.dhw": FakeState("50.0", attributes={"unit_of_measurement": "\u00b0C"}),
        "sensor.buffer": FakeState("25.0", attributes={"unit_of_measurement": "\u00b0C"}),
        "sensor.hp_power": FakeState("1000", attributes={"unit_of_measurement": "W"}),
        "input_boolean.boiler": FakeState(boiler),
    }
    cfg = {
        "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor", "dhw_temp_entity": "sensor.dhw",
        "buffer_tank_temp_entity": "sensor.buffer", "heat_pump_power_entity": "sensor.hp_power",
        **_HS_P4_AV, "hybrid_source_cost": cost,
    }
    if mode_entity:
        cfg["heat_pump_mode_entity"] = "select.hp_mode"
    c = _hs_cm.HeatPumpOptimizerCoordinator(FakeHass(states), FakeEntry(data=cfg))
    c._mode = "auto"
    t0 = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)
    c._prices = [{"starts_at": (t0 + timedelta(hours=h)).isoformat(), "total": 2.0, "price": 2.0} for h in range(48)]
    opt = SimpleNamespace(
        timestamps=[t0 + timedelta(minutes=15 * i) for i in range(97)], room_temp_trajectory=[20.5] * 97,
        slab_temp_trajectory=[21.5] * 97, upper_temp_trajectory=[], zone_temps={}, power_schedule=[1.0] * 96,
        dhw_power_schedule=[0.0] * 96, baseline_power_schedule=[2.5] * 96, baseline_power_kw=2.5)
    opt.sensor_trajectory = _HsMethodType(_HsOptRes.sensor_trajectory, opt)
    opt.zone_trajectories = _HsMethodType(_HsOptRes.zone_trajectories, opt)
    c._optimization_result = opt
    for key, value in (("room_temperature", 20.5), ("outdoor_temperature", -5.0), ("dhw_temperature", 50.0),
                       ("buffer_tank_temperature", 25.0)):
        setattr(c._current_state, key, value)
    return c, t0


def _hs_r3_cycle(c, now, *, solve=True, dhw=False, watts="1000", cooling=False):
    _hs_dt.freeze(now)
    c.hass.states.set("sensor.hp_power", FakeState(watts, attributes={"unit_of_measurement": "W"}))
    c._current_action = {"power": 1.0, "dhw_power": 2.0 if dhw else 0.0, "mode": "dhw" if dhw else "heat",
                         "baseline_kw": 2.5}
    if cooling:
        c.hass.states.set("select.hp_mode", FakeState("Cooling", attributes={"options": ["Heating", "Cooling"]},
                                                      last_updated=now, last_reported=now))

    async def _run():
        if solve:
            _hs_hy.observe(c, reading=_hs_hy._read_inputs(c._config, _HsInReader(c.hass, c._config, now=now))[0])
        await c._update_current_state()
        c._record_accuracy()
    _hs_aio.run(_run())


def _hs_r3_month(c):
    _hs_dt.freeze(datetime(2026, 2, 10, tzinfo=timezone.utc))
    row = c._grid_view()["savings_months"][0]
    return row.get("saving_hybrid_cost"), row.get("savings_sek"), (row.get("fuel_sek") or {}).get("hybrid")


def _hs_r3_arms():
    q, arms = timedelta(minutes=15), {}
    try:
        c, t0 = _hs_r3_coord()
        _hs_r3_cycle(c, t0)
        _hs_r3_cycle(c, t0 + q)
        arms["A1_clean"] = _hs_r3_month(c)
        _hs_r3_cycle(c, t0 + 2 * q, dhw=True)
        arms["A2_dhw"] = _hs_r3_month(c)
        for k in range(3, 7):
            _hs_r3_cycle(c, t0 + k * q)
        arms["A3_dhw_then_4_clean"] = _hs_r3_month(c)
        c, t0 = _hs_r3_coord()
        _hs_r3_cycle(c, t0)
        _hs_r3_cycle(c, t0 + q)
        _hs_r3_cycle(c, t0 + timedelta(minutes=20))
        arms["B2_5min"] = _hs_r3_month(c)
        c, t0 = _hs_r3_coord()
        _hs_r3_cycle(c, t0)
        _hs_r3_cycle(c, t0 + q)
        _hs_aio.run(c.async_set_hybrid_source(enabled=False, refresh=False))
        _hs_r3_cycle(c, t0 + 2 * q, solve=False)
        arms["C1_disabled_after_open"] = _hs_r3_month(c)
        c, t0 = _hs_r3_coord()
        _hs_r3_cycle(c, t0, solve=False)
        _hs_r3_cycle(c, t0 + q, solve=False)
        arms["C2_no_solve"] = _hs_r3_month(c)
        c, t0 = _hs_r3_coord(mode_entity=True)
        c.hass.states.set("select.hp_mode", FakeState("Heating", attributes={"options": ["Heating", "Cooling"]},
                                                      last_updated=t0, last_reported=t0))
        _hs_r3_cycle(c, t0)
        _hs_r3_cycle(c, t0 + q)
        _hs_r3_cycle(c, t0 + 2 * q, solve=False, cooling=True)
        arms["C3_cooling_after_open"] = _hs_r3_month(c)
        c, t0 = _hs_r3_coord(boiler="off")
        _hs_r3_cycle(c, t0)
        c.hass.states.set("input_boolean.boiler", FakeState("on"))
        _hs_r3_cycle(c, t0 + q, solve=False)
        _hs_r3_cycle(c, t0 + 2 * q, solve=False)
        arms["C4_boiler_on_since_solve"] = _hs_r3_month(c)
        c, t0 = _hs_r3_coord()
        _hs_r3_cycle(c, t0)
        _hs_r3_cycle(c, t0 + q)
        _hs_r3_cycle(c, t0 + 2 * q, watts="unavailable")
        arms["D_meter_unavailable"] = _hs_r3_month(c)
        for gap in (100, 120, 150):  # past the learners' 1.5 h window; the settlement pairs to 2 h
            c, t0 = _hs_r3_coord()
            _hs_r3_cycle(c, t0)
            _hs_r3_cycle(c, t0 + q)
            _hs_r3_cycle(c, t0 + q + timedelta(minutes=gap))
            arms[f"E_gap_{gap}min"] = _hs_r3_month(c)
        c, t0 = _hs_r3_coord(cost=None)
        for k in range(3):
            _hs_r3_cycle(c, t0 + k * q)
        arms["null_unpriced"] = _hs_r3_month(c)
    finally:
        _hs_dt.freeze(None)
    return arms


_hs_r3 = _hs_r3_arms()
_hs_r3_kept = {k: v for k, v in _hs_r3.items() if k not in ("null_unpriced", "E_gap_150min")}
R.check(
    "part 4 settlement through the real cycle: hot-water, short, unmetered, pre-solve, switched, cooled and "
    "boiler-on intervals replay under the source the interval opened with and keep the month's saving; an "
    "unpriced source still states none (fix review 22e34a8a)",
    all(v[0] == "estimated" and v[1] is not None and v[2] and v[2] > 0.0 for v in _hs_r3_kept.values())
    and _hs_r3["A2_dhw"][2] > _hs_r3["A1_clean"][2] < _hs_r3["B2_5min"][2] < _hs_r3["A2_dhw"][2]
    and _hs_r3["A3_dhw_then_4_clean"][2] > _hs_r3["A2_dhw"][2]
    and _hs_r3["null_unpriced"][0] == "not_counted" and _hs_r3["null_unpriced"][1] is None,
    f"arms={_hs_r3}",
)
R.check(
    "part 4 settlement through the real cycle: a 100 or 120 min gap the settlement pairs replays its span and "
    "books more fuel than the clean pair; a 150 min gap it does not pair books none (fix review ed94ab1a)",
    _hs_r3["E_gap_120min"][2] > _hs_r3["E_gap_100min"][2] > _hs_r3["E_gap_150min"][2] == _hs_r3["A1_clean"][2]
    and _hs_r3["E_gap_150min"][0] == "estimated",
    f"arms={_hs_r3}",
)
# The settlement replays only an interval that opened available and priced: a replay of
# any other books nothing, so skipping it is the D9 saving, pinned by value.
_hs_r3_steps = {k: _hs_hy.settlement_step(_HS_P4_CFG, {"hybrid_basis": True, "hybrid_reason": r, "hybrid_cost": c})
                for k, r, c in (("ok", None, 0.5), ("off", "off", 0.5), ("unpriced", None, None), ("stale", "stale", 0.5))}
# The span the settlement replays exists exactly where the settlement pairs (``pairs_interval`` on the
# pending's age, 0..2.5 h by 3 min), at the planned space power, not space plus hot water.
def _hs_r3_spans():
    t0, out = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc), []
    try:
        for i in range(51):
            now = t0 + timedelta(minutes=3 * i)
            _hs_dt.freeze(now)
            span = _hs_cm._settlement_span({"when": t0, "space_power": 1.0, "dhw_power": 2.0}, "opening", t0, 2.0)
            out.append((i * 0.05, span is not None, _hs_cm.pairs_interval(i * 0.05, 2.0), span and span.power))
        _hs_dt.freeze(t0 + timedelta(minutes=15))  # a paired settlement whose opening is stamped now spans nothing
        out.append((0.25, _hs_cm._settlement_span({"when": t0}, "opening",
                                                  t0 + timedelta(minutes=15), 2.0) is not None, False, None))
    finally:
        _hs_dt.freeze(None)
    return out


_hs_r3_span = _hs_r3_spans()
R.check(
    "part 4 _settlement_span: a span exactly where the settlement pairs, at the planned space power "
    "(fix review ed94ab1a)",
    all(got == paired for _, got, paired, _ in _hs_r3_span) and {p for *_, p in _hs_r3_span if p} == {1.0}
    and sum(got for _, got, _, _ in _hs_r3_span) == 40,
    f"spans={_hs_r3_span}",
)
_hs_r3_take = type("_HsTake", (), {})()
_hs_hy.observe(_hs_r3_take, settled=(1.0, 0.0))
R.check(
    "part 4 take_settled: a replay books once; a second settlement with no new replay takes none",
    (_hs_hy.take_settled(_hs_r3_take), _hs_hy.take_settled(_hs_r3_take)) == ((1.0, 0.0), None),
)
R.check(
    "part 4 settlement_step: a step only for an interval opened available and priced (fix review 22e34a8a)",
    _hs_r3_steps["ok"] is not None and _hs_r3_steps["off"] is None and _hs_r3_steps["unpriced"] is None
    and _hs_r3_steps["stale"] is None and _hs_hy.settlement_step(_HS_P4_CFG, None) is None,
    f"steps={_hs_r3_steps}",
)

# ---------------------------------------------------------------------------
# R11-MUTPIN-narrative: the narrative's two bounds, the noise floor of a
# zero-energy line and a price list shorter than the schedule
# ---------------------------------------------------------------------------
R.section("R11-MUTPIN-narrative: the narrative's noise floor and its unpriced steps")
from heatpump_optimizer import narrative as _nr_mod  # noqa: E402

# The floor is strict: a reason that drew exactly 0.05 kWh is a line, one that
# drew less is noise, and a zero-energy reason stays at zero kWh. Rows on the
# space channel alone, the hot-water channel alone, and both.
_NR_FLOOR_ROWS = [
    # (row, space channel, hot-water channel, want {reason: kwh})
    ("space only", {"powers": [0.05, 0.04, 0.0], "prices": [1.0, 1.0, 1.0],
                    "reasons": ["cheap_price", "comfort_floor", "idle"]},
     {}, {"cheap_price": 0.05, "idle": 0.0}),
    ("hot water only", {}, {"powers": [0.05, 0.04, 0.0], "prices": [1.0, 1.0, 1.0],
                            "reasons": ["dhw_preheat", "comfort_floor", "pump_mode"]},
     {"dhw_preheat": 0.05, "pump_mode": 0.0}),
    ("both, the floor reached only by the sum", {"powers": [0.03], "prices": [1.0], "reasons": ["cheap_price"]},
     {"powers": [0.02], "prices": [1.0], "reasons": ["cheap_price"]}, {"cheap_price": 0.05}),
]
_nr_floor_got = {
    _nr_row: {i["reason"]: i["kwh"] for i in _nr_mod.build(_nr_space, _nr_dhw, 1.0)}
    for _nr_row, _nr_space, _nr_dhw, _ in _NR_FLOOR_ROWS
}
R.check(
    "the narrative keeps a reason that drew exactly 0.05 kWh and drops one below it, "
    "on either channel and on their sum; a zero-energy reason stays at 0 kWh",
    all(_nr_floor_got[_nr_row] == _nr_want for _nr_row, _, _, _nr_want in _NR_FLOOR_ROWS),
    f"{_nr_floor_got}",
)

# A step past the end of the price list is priced at zero, never read out of
# range: its energy and hours still count, so the narrative's totals cover the
# whole schedule.
_NR_PRICE_ROWS = [
    # (row, prices, want (kwh, sek, hours))
    ("as many prices as steps (null control)", [2.0, 3.0], (2.0, 5.0, 2.0)),
    ("one price short", [2.0], (2.0, 2.0, 2.0)),
    ("no prices", [], (2.0, 0.0, 2.0)),
]
_nr_price_got = {}
for _nr_row, _nr_prices, _ in _NR_PRICE_ROWS:
    try:
        _nr_items = _nr_mod.build(
            {"powers": [1.0, 1.0], "prices": _nr_prices, "reasons": ["cheap_price"] * 2}, {}, 1.0)
        _nr_price_got[_nr_row] = tuple(_nr_items[0][k] for k in ("kwh", "sek", "hours"))
    except Exception as _nr_err:  # noqa: BLE001 -- the failure is the reading
        _nr_price_got[_nr_row] = f"{type(_nr_err).__name__}: {_nr_err}"
R.check(
    "a step past the end of the price list counts its energy and hours at a zero price",
    all(_nr_price_got[_nr_row] == _nr_want for _nr_row, _, _nr_want in _NR_PRICE_ROWS),
    f"{_nr_price_got}",
)


# R11-MUTPIN-sensor: the Sensor-Gap Advisor's price resolution and probe duty,
# called directly (tests/mutation_ledger/killed_by/sensor.py/). Each arm is the
# input that separates one fallback step from the next.
from heatpump_optimizer import sensor as _mp_sensor  # noqa: E402

_mp_rate = _mp_sensor._gap_energy_rate
_mp_rates = {
    "nothing published, no contract": _mp_rate({}, {}),
    "nothing published, contract 1.0": _mp_rate({}, {"contract_fixed_price": 1.0}),
    "recent 0.0, current 5.0": _mp_rate({"recent_kwh_price": 0.0, "current_price": 5.0}, {}),
    "recent None, current 0.0, contract 3.0": _mp_rate({"current_price": 0.0}, {"contract_fixed_price": 3.0}),
}
R.check(
    "mutpin: the gap advisor's kWh rate falls through a zero recent price to the current price, a zero "
    "current price to the contract, and a zero contract to the nominal fallback, which prices a kWh as "
    "a 1.0 contract does",
    _mp_rates["nothing published, no contract"] == _mp_rates["nothing published, contract 1.0"] > 0.0
    and _mp_rates["recent 0.0, current 5.0"] == 5.0
    and _mp_rates["recent None, current 0.0, contract 3.0"] == 3.0,
    repr(_mp_rates),
)
_mp_half = _mp_sensor._gap_probe_terms({}, [0.0, 2.0], [], 1.0)["outdoor_hours"]
_mp_full = _mp_sensor._gap_probe_terms({}, [2.0, 2.0], [], 1.0)["outdoor_hours"]
R.check(
    "mutpin: a zero sample in the pump's power series is an idle hour of the probe's duty cycle, so "
    "half-idle reads fewer outdoor hours than always-on",
    0.0 < _mp_half < _mp_full,
    f"{_mp_half} {_mp_full}",
)


# ---------------------------------------------------------------------------
# R11-MUTPIN-snapshots: the snapshot ring's edges
# ---------------------------------------------------------------------------
R.section("The snapshot ring's edges: ring size, the band edge, the streak filter, the restore warning (R11-MUTPIN-snapshots)")
import logging as _ms_logging  # noqa: E402
import math as _ms_math  # noqa: E402
from heatpump_optimizer import snapshots as _ms  # noqa: E402

_MS_T = datetime(2026, 1, 15, 7, 0, tzinfo=timezone.utc)


def _ms_ring(older_bias=0.1):
    """A ring holding one healthy, in-band snapshot ten days before ``_MS_T``."""
    ring = _ms.SnapshotRing()
    ring.take(_MS_T - timedelta(days=10), {"older": True}, {"temperature_bias": older_bias}, True)
    return ring


# README.md's "the last eight are kept", stated as a literal: a check reading
# RING_SIZE follows any change to it. Weekly takes over 120 days, and a stored
# ring of sixteen loaded back.
_ms_weekly = _ms.SnapshotRing()
for _ms_d in range(120):
    if _ms_weekly.due(_MS_T + timedelta(days=_ms_d)):
        _ms_weekly.take(_MS_T + timedelta(days=_ms_d), {"d": _ms_d}, {"temperature_bias": 0.1}, True)
_ms_loaded = _ms.SnapshotRing.from_dict({"snapshots": _ms_weekly.snapshots * 2})
R.check(
    "the ring keeps the last eight weekly snapshots, taken or loaded",
    len(_ms_weekly.snapshots) == 8 and _ms_weekly.snapshots[-1]["learners"] == {"d": 119}
    and len(_ms_loaded.snapshots) == 8,
    f"taken {len(_ms_weekly.snapshots)}, loaded {len(_ms_loaded.snapshots)}",
)

# The band edge: |bias| == BIAS_BAND_C is in band for the alarm, as it is for
# best_restore's filter; one ulp above it counts, the control.
_ms_edge, _ms_over = _ms.SnapshotRing(), _ms.SnapshotRing()
for _ms_d in range(1, 8):
    _ms_edge.observe_bias(_MS_T + timedelta(days=_ms_d), -_ms.BIAS_BAND_C, True)
    _ms_over.observe_bias(_MS_T + timedelta(days=_ms_d), _ms_math.nextafter(_ms.BIAS_BAND_C, 1.0), True)
R.check(
    "a bias exactly on the band edge never counts toward the drift alarm; one ulp over does",
    not _ms_edge.alarmed and _ms_edge._bias_days == 0 and _ms_over.alarmed,
    f"edge alarmed={_ms_edge.alarmed} days={_ms_edge._bias_days}; over alarmed={_ms_over.alarmed}",
)

# Outside an alarm the streak filter is off: a streak still short of
# BIAS_TRIP_DAYS leaves a snapshot taken inside it restorable, as the newest.
_ms_short = _ms_ring()
_ms_short.observe_bias(_MS_T + timedelta(days=1), 0.9, True)
_ms_short.take(_MS_T + timedelta(days=2), {"inside": True}, {"temperature_bias": 0.3}, True)
_ms_short.observe_bias(_MS_T + timedelta(days=2), 0.9, True)
_ms_short_pick = (_ms_short.best_restore() or {}).get("learners")
R.check(
    "before the alarm raises, restore keeps a snapshot taken inside the streak",
    not _ms_short.alarmed and _ms_short._streak_started != "" and _ms_short_pick == {"inside": True},
    f"alarmed={_ms_short.alarmed} streak={_ms_short._streak_started!r} restore={_ms_short_pick}",
)

# The streak's first day is inside it: a snapshot taken that day carries the
# day's drift, so during the alarm only an older one qualifies.
_ms_first = _ms_ring()
_ms_first.observe_bias(_MS_T + timedelta(days=1), 0.9, True)
_ms_first.take(_MS_T + timedelta(days=1, hours=2), {"streak_day": True}, {"temperature_bias": 0.1}, True)
for _ms_d in range(2, 2 + _ms.BIAS_TRIP_DAYS - 1):
    _ms_first.observe_bias(_MS_T + timedelta(days=_ms_d), 0.9, True)
_ms_first_pick = (_ms_first.best_restore() or {}).get("learners")
R.check(
    "during an alarm, a snapshot taken on the streak's first day is skipped for an older one",
    _ms_first.alarmed and _ms_first.snapshots[-1]["taken_at"][:10] == _ms_first._streak_started
    and _ms_first_pick == {"older": True},
    f"alarmed={_ms_first.alarmed} restore={_ms_first_pick}",
)


class _MsSink(_ms_logging.Handler):
    def __init__(self):
        super().__init__(level=_ms_logging.DEBUG)
        self.warnings = []

    def emit(self, record):
        if record.levelno >= _ms_logging.WARNING:
            self.warnings.append(record.getMessage())


def _ms_restore_warnings(accuracy):
    """best_restore's warnings over a one-snapshot ring with this accuracy field."""
    ring = _ms.SnapshotRing.from_dict({"snapshots": [{
        "taken_at": "2026-06-01T00:00:00+00:00", "healthy": True, "alarmed_at_capture": False,
        "accuracy": accuracy, "learners": {}}]})
    sink, logger = _MsSink(), _ms._LOGGER
    level = logger.level
    logger.addHandler(sink)
    logger.setLevel(_ms_logging.DEBUG)
    try:
        picked = ring.best_restore()
    finally:
        logger.removeHandler(sink)
        logger.setLevel(level)
    return picked, [m for m in sink.warnings if m.startswith("Skipping snapshot")]


# best_restore's docstring: a malformed accuracy field is skipped WITH a
# warning naming the snapshot; an absent one (None) is skipped silently.
_ms_bad_pick, _ms_bad = _ms_restore_warnings("CORRUPT")
_ms_none_pick, _ms_none = _ms_restore_warnings(None)
R.check(
    "restore warns once on a malformed accuracy field and never on an absent one",
    _ms_bad_pick is None and _ms_none_pick is None
    and len(_ms_bad) == 1 and "2026-06-01" in _ms_bad[0] and not _ms_none,
    f"malformed warned {_ms_bad}, absent warned {_ms_none}",
)


# ---------------------------------------------------------------------------
# R11-D12-apply-schedule-dhw (survey P2-G2): the what-if editor's "Save as my
# schedule" calls apply_schedule with the hot-water windows and minimum. A
# stored `dhw_windows` is a presence key (dhw_enabled_from_config), so on an
# install with no hot water the save configured a tank it never had and the
# plan heated it. The service now stores no hot-water key on such an entry;
# the call is still validated as sent. Matrix over the DHW axis: absent by
# presence and by the explicit switch, a tank, a combi store; the save with
# and without windows; two entries of both kinds in one call. Null control:
# a hot-water entry stores exactly what the call carried, as before.
# ---------------------------------------------------------------------------
R.section("apply_schedule on an install with no hot water (R11-D12-apply-schedule-dhw)")
import asyncio as _as_asyncio  # noqa: E402

from harness import FakeServiceCall as _AsCall  # noqa: E402
from homeassistant.config_entries import ConfigEntryState as _AsState  # noqa: E402

from heatpump_optimizer import services as _as_services  # noqa: E402

_AS_BASE = {"tibber_token": "x", "weather_entity": "weather.home", "target_temperature": 21.0,
            "min_temperature": 19.0, "max_temperature": 23.0}
#: The card's save payload (WhatIfPanel.onSaveSchedule), windows at their default.
_AS_CARD = {"day_start_hour": 6, "day_end_hour": 22, "dhw_windows": "06:00-08:30, 17:00-22:00",
            "comfort_temp_day": 21.0, "target_temperature": 21.0, "dhw_min_temperature": 42.0}
_AS_DAY = {k: v for k, v in _AS_CARD.items() if not k.startswith("dhw_")}
_AS_ABSENT = {"absent by presence": {}, "absent by the switch": {"dhw_enabled": False}}
_AS_PRESENT = {
    "tank": {"dhw_tank_volume": 180.0},
    "combi store": {"dhw_enabled": True, "combi_store": "layered",
                    "buffer_tank_enabled": True},
}


def _as_apply(entries, payload):
    """Run the real handler over loaded entries; (response, each entry's options)."""
    hass = FakeHass()
    made = []
    for i, data in enumerate(entries):
        entry = FakeEntry(data={**_AS_BASE, **data}, entry_id=f"e{i}")
        entry.state = _AsState.LOADED
        hass.config_entries.entries.append(entry)
        made.append(entry)
    resp = _as_asyncio.run(_as_services.handle_apply_schedule(
        hass, _AsCall("heatpump_optimizer", "apply_schedule", dict(payload))))
    return resp, [dict(e.options) for e in made], made


for _as_name, _as_data in _AS_ABSENT.items():
    for _as_pname, _as_payload in (
        ("the card's save", _AS_CARD),
        ("non-default windows", {**_AS_CARD, "dhw_windows": "05:00-06:00"}),
        ("a save without windows", {k: v for k, v in _AS_CARD.items() if k != "dhw_windows"}),
    ):
        _as_resp, (_as_opts,), (_as_entry,) = _as_apply([_as_data], _as_payload)
        R.check(
            f"apply_schedule, hot water {_as_name}, {_as_pname}: no hot-water key stored, "
            "the day schedule stored, hot water still off",
            _as_opts == _AS_DAY and _as_resp == {"updated": {"e0": _AS_DAY}}
            and not _as_services.dhw_enabled_from_config({**_as_entry.data, **_as_entry.options}),
            f"stored {_as_opts}, answered {_as_resp}",
        )
    _as_resp, (_as_opts,), _ = _as_apply([_as_data], {"dhw_windows": "06:00-08:30",
                                                       "dhw_setpoint": 50.0})
    R.check(
        f"apply_schedule, hot water {_as_name}, hot-water keys only: nothing to apply, nothing stored",
        _as_opts == {} and _as_resp == {"updated": {}, "reason": "nothing to apply"},
        f"stored {_as_opts}, answered {_as_resp}",
    )

for _as_name, _as_data in _AS_PRESENT.items():
    for _as_pname, _as_payload in (
        ("the card's save", _AS_CARD),
        ("a save without windows", {k: v for k, v in _AS_CARD.items() if k != "dhw_windows"}),
    ):
        _as_resp, (_as_opts,), _ = _as_apply([_as_data], _as_payload)
        R.check(
            f"apply_schedule, hot water as a {_as_name}, {_as_pname}: every key stored as sent "
            "(the null control)",
            _as_opts == _as_payload and _as_resp == {"updated": {"e0": _as_payload}},
            f"stored {_as_opts}, answered {_as_resp}",
        )

_as_resp, (_as_with, _as_without), _ = _as_apply([_AS_PRESENT["tank"], {}], _AS_CARD)
R.check(
    "apply_schedule over two entries, one with hot water and one without: each stores its own",
    _as_with == _AS_CARD and _as_without == _AS_DAY
    and _as_resp == {"updated": {"e0": _AS_CARD, "e1": _AS_DAY}},
    f"stored {_as_with} / {_as_without}, answered {_as_resp}",
)

# ---------------------------------------------------------------------------
# Carry 0 of R11-D12-apply-schedule-dhw (p2, orchestrator ruling under mandate
# 6893738184): set_thermal_parameters stored `dhw_windows` or `dhw_tank_volume`
# on an install with no hot water, and both are presence keys, so the call
# switched hot water on. Such a call is now refused before anything is written,
# by the one tank-less check set_boost's hot-water channel runs. Matrix: hot
# water absent (by presence, by the switch) or present (a tank, a combi store)
# x each key, alone and beside a physics field, plus one call over a tank entry
# and a tank-less one. Null controls: a tank-less entry without either key
# stores its fields, and a hot-water entry stores both keys as before.
# ---------------------------------------------------------------------------
R.section("set_thermal_parameters on an install with no hot water (carry 0)")
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _StpCoord  # noqa: E402
from homeassistant.exceptions import ServiceValidationError as _StpRefused  # noqa: E402

_STP_KEYS = {"dhw_windows": "05:00-06:00", "dhw_tank_volume": 150.0}


async def _stp_no_refresh():
    return None


def _stp_call(entries, payload):
    """Run the real handler over loaded coordinators; (each options, entries, refusal).

    The payload passes the service's own schema first, as Home Assistant
    validates it before the handler runs.
    """
    hass = FakeHass()
    made = []
    for i, data in enumerate(entries):
        entry = FakeEntry(data={**_AS_BASE, **data}, entry_id=f"e{i}")
        coord = _StpCoord(hass, entry)
        coord.async_request_refresh = _stp_no_refresh  # the write is the subject, not the solve
        entry.runtime_data = coord
        entry.state = _AsState.LOADED
        hass.config_entries.entries.append(entry)
        made.append(entry)
    refused = None
    try:
        _as_asyncio.run(_as_services.handle_set_thermal_params(
            hass, _AsCall("heatpump_optimizer", "set_thermal_parameters",
                          dict(_as_services.SERVICE_SCHEMA_SET_THERMAL_PARAMS(dict(payload))))))
    except _StpRefused as err:
        refused = err
    return [dict(e.options) for e in made], made, refused


def _stp_off(entry):
    """Hot water off by the stored config and by the coordinator's own reading."""
    return (not _as_services.dhw_enabled_from_config({**entry.data, **entry.options})
            and not entry.runtime_data.thermal_params.dhw_enabled)


for _stp_name, _stp_data in _AS_ABSENT.items():
    (_stp_opts,), _, _stp_err = _stp_call([_stp_data], {"house_thermal_mass": 12.0})
    R.check(
        f"set_thermal_parameters, hot water {_stp_name}, house_thermal_mass alone: accepted "
        "and stored (the null arm)",
        _stp_err is None and _stp_opts.get("house_thermal_mass") == 12.0,
        f"stored {_stp_opts}, refused {_stp_err!r}",
    )
    for _stp_key, _stp_val in _STP_KEYS.items():
        for _stp_pname, _stp_payload in (
            ("alone", {_stp_key: _stp_val}),
            ("beside house_thermal_mass", {_stp_key: _stp_val, "house_thermal_mass": 12.0}),
        ):
            (_stp_opts,), (_stp_entry,), _stp_err = _stp_call([_stp_data], _stp_payload)
            R.check(
                f"set_thermal_parameters, hot water {_stp_name}, {_stp_key} {_stp_pname}: "
                "refused, nothing stored, hot water still off",
                _stp_err is not None
                and _stp_err.translation_key == "set_thermal_params_no_hot_water"
                and _stp_err.translation_placeholders == {"entry_ids": "e0", "keys": _stp_key}
                and _stp_opts == {} and _stp_off(_stp_entry),
                f"stored {_stp_opts}, refused {_stp_err!r}",
            )

# The D12 routing matrix (fix-review block on aa303136): install (one tank entry,
# one tank-less entry, both) x the call's entry_id (none, each entry) x the key
# (each presence key, a key that is not hot water). Without entry_id the call
# reaches every loaded entry. It is refused whole when a reached entry has no
# hot water. With entry_id it reaches that entry alone, so a mixed install can
# set its tank entry's keys. Each row: (install, its entries, entry_id, the ids
# reached, the reached ids without hot water). The single-entry rows without
# entry_id are the null control.
_STP_TANK, _STP_BARE = _AS_PRESENT["tank"], {}
_STP_ROUTES = (
    ("one tank entry", [_STP_TANK], None, ("e0",), ""),
    ("one tank entry", [_STP_TANK], "e0", ("e0",), ""),
    ("one tank-less entry", [_STP_BARE], None, ("e0",), "e0"),
    ("one tank-less entry", [_STP_BARE], "e0", ("e0",), "e0"),
    ("a tank entry and a tank-less one", [_STP_TANK, _STP_BARE], None, ("e0", "e1"), "e1"),
    ("a tank entry and a tank-less one", [_STP_TANK, _STP_BARE], "e0", ("e0",), ""),
    ("a tank entry and a tank-less one", [_STP_TANK, _STP_BARE], "e1", ("e1",), "e1"),
)
for _stp_name, _stp_entries, _stp_target, _stp_reached, _stp_bare_ids in _STP_ROUTES:
    _stp_route = f"entry_id {_stp_target}" if _stp_target else "no entry_id"
    for _stp_key, _stp_val in (*_STP_KEYS.items(), ("house_thermal_mass", 12.0)):
        _stp_payload = {_stp_key: _stp_val, **({"entry_id": _stp_target} if _stp_target else {})}
        _stp_all, _stp_made, _stp_err = _stp_call(_stp_entries, _stp_payload)
        _stp_refuse = _stp_key in _STP_KEYS and bool(_stp_bare_ids)
        if _stp_refuse:
            _stp_ok = (
                _stp_err is not None
                and _stp_err.translation_key == "set_thermal_params_no_hot_water"
                and _stp_err.translation_placeholders == {"entry_ids": _stp_bare_ids,
                                                          "keys": _stp_key}
                and all(o == {} for o in _stp_all)
                and all(_stp_off(e) for e, d in zip(_stp_made, _stp_entries) if d is _STP_BARE))
        else:
            _stp_ok = _stp_err is None and all(
                (o.get(_stp_key) == _stp_val and "entry_id" not in o)
                if e.entry_id in _stp_reached else o == {}
                for o, e in zip(_stp_all, _stp_made))
        R.check(
            f"set_thermal_parameters over {_stp_name}, {_stp_route}, {_stp_key}: "
            + (f"refused naming {_stp_bare_ids}, nothing stored on any entry" if _stp_refuse
               else f"stored on {', '.join(_stp_reached)} only"),
            _stp_ok,
            f"stored {_stp_all}, refused {_stp_err!r}",
        )

# The zone refusals judge the entries the call reaches, as the hot-water one
# does. A one-zone entry beside a two-zone one takes house_thermal_mass when the
# call names it. The two-zone one takes a floor's mass when named. A call
# reaching both is still refused, as before entry_id existed.
_STP_ONE, _STP_TWO = {"two_zone_mode": "off"}, {"upper_floor_thermal_mass": 3.0,
                                                 "lower_floor_thermal_mass": 4.5}
for _stp_key, _stp_target, _stp_reached, _stp_why in (
    ("house_thermal_mass", None, (), "set_thermal_params_house_field_two_zone"),
    ("house_thermal_mass", "e0", ("e0",), None),
    ("upper_floor_thermal_mass", None, (), "set_thermal_params_zone_field_one_zone"),
    ("upper_floor_thermal_mass", "e1", ("e1",), None),
):
    _stp_payload = {_stp_key: 7.0, **({"entry_id": _stp_target} if _stp_target else {})}
    _stp_all, _stp_made, _stp_err = _stp_call([_STP_ONE, _STP_TWO], _stp_payload)
    R.check(
        f"set_thermal_parameters over a one-zone entry and a two-zone one, "
        f"{f'entry_id {_stp_target}' if _stp_target else 'no entry_id'}, {_stp_key}: "
        + (f"refused ({_stp_why}), nothing stored" if _stp_why
           else f"stored on {_stp_target} only"),
        (_stp_err is not None and _stp_err.translation_key == _stp_why
         and all(o == {} for o in _stp_all)) if _stp_why else
        (_stp_err is None and all(
            (o.get(_stp_key) == 7.0) if e.entry_id in _stp_reached else o == {}
            for o, e in zip(_stp_all, _stp_made))),
        f"stored {_stp_all}, refused {_stp_err!r}",
    )

for _stp_name, _stp_data in _AS_PRESENT.items():
    for _stp_key, _stp_val in _STP_KEYS.items():
        (_stp_opts,), (_stp_entry,), _stp_err = _stp_call(
            [_stp_data], {_stp_key: _stp_val, "house_thermal_mass": 12.0})
        R.check(
            f"set_thermal_parameters, hot water as a {_stp_name}, {_stp_key}: accepted and "
            "stored as sent (the null control)",
            _stp_err is None
            and _stp_opts.get(_stp_key) == _stp_val and _stp_opts.get("house_thermal_mass") == 12.0
            and _as_services.dhw_enabled_from_config({**_stp_entry.data, **_stp_entry.options}),
            f"stored {_stp_opts}, refused {_stp_err!r}",
        )


R.section("R11-SEAM-product-text: a refusal carries no English text (#3798)")

# A refusal reaches the user in their language only if nothing English is
# spliced into it. The window and manual-plan errors carry a reason and the
# user's own values; each reason names a key every catalogue words with
# exactly the placeholders its raise passes. The what-if's wood refusals are
# keys of their own. No message keeps an {error} slot, and no raise fills a
# placeholder from an exception's text.
import ast as _sp_ast  # noqa: E402
import string as _sp_string  # noqa: E402
import re as _sp_re  # noqa: E402

from heatpump_optimizer.services import WOOD_SLOT_ERRORS as _sp_wood  # noqa: E402

from heatpump_optimizer.messages import row_of as _sp_row_of  # noqa: E402
_SP_PKG = _fl_pathlib.Path("custom_components/heatpump_optimizer")
_SP_CATS = {
    _p.name: _fl_json.loads(_p.read_text(encoding="utf-8"))["exceptions"]
    for _p in [_SP_PKG / "strings.json", *sorted((_SP_PKG / "translations").glob("*.json"))]
}
_SP_PREFIX = {"DHWWindowError": "windows_", "ManualPlanError": "manual_plan_"}


def _sp_fields(message):
    return {f for _, f, _, _ in _sp_string.Formatter().parse(message) if f}


def _sp_raise_census(path, cls):
    """(key, placeholders, where) for every ``cls(...)`` call in ``path``."""
    out = []
    for node in _sp_ast.walk(_sp_ast.parse(path.read_text(encoding="utf-8"))):
        if (isinstance(node, _sp_ast.Call) and isinstance(node.func, _sp_ast.Name)
                and node.func.id == cls):
            kw = {k.arg: k.value for k in node.keywords if k.arg}
            reason = kw.get("reason")
            out.append((
                f"{_SP_PREFIX[cls]}{reason.value}" if isinstance(reason, _sp_ast.Constant) else None,
                set(kw) - {"reason"} if cls == "ManualPlanError" else {"token"},
                f"{path.name}:{node.lineno}",
            ))
    return out


def _sp_unworded(raises, cats):
    """Raises whose key a catalogue lacks or words with other placeholders."""
    return [f"{where}: {key} {sorted(holders)} in {name}"
            for key, holders, where in raises for name, cat in cats.items()
            if key is None or _sp_fields((cat.get(key) or {}).get("message", "{<missing>}")) != holders]


_sp_raises = (_sp_raise_census(_SP_PKG / "dhw_schedule.py", "DHWWindowError")
              + _sp_raise_census(_SP_PKG / "manual_plan.py", "ManualPlanError"))
R.check(
    "every window and manual-plan refusal names a reason each catalogue words "
    "with exactly the values the raise passes (#3798)",
    not _sp_unworded(_sp_raises, _SP_CATS) and len(_sp_raises) >= 16 and len(_SP_CATS) >= 4,
    f"{len(_sp_raises)} raises; {_sp_unworded(_sp_raises, _SP_CATS)[:6]}",
)
R.check(
    "the census reads an unkeyed reason and an extra placeholder as unworded",
    _sp_unworded([("windows_no_such_rule", {"token"}, "x:1")], _SP_CATS)
    and _sp_unworded([("manual_plan_expiry_not_future", {"expires_at", "now"}, "x:2")], _SP_CATS),
)
R.check(
    "each wood refusal the what-if answers with is a simulate_plan key of its own",
    len(_sp_wood) == 2 and not _sp_unworded(
        [(f"simulate_plan_{c}", {"entry_ids"}, "wood_fuel.py") for c in _sp_wood], _SP_CATS),
    f"{_sp_wood}",
)


def _sp_exception_reads(tree):
    """Lines whose translation_placeholders read an except-bound name other
    than through its .placeholders, .token or .reason."""
    out = []
    for handler in _sp_ast.walk(tree):
        if not (isinstance(handler, _sp_ast.ExceptHandler) and handler.name):
            continue
        for node in _sp_ast.walk(handler):
            if not isinstance(node, _sp_ast.keyword) or node.arg != "translation_placeholders":
                continue
            through = {id(a.value) for a in _sp_ast.walk(node.value)
                       if isinstance(a, _sp_ast.Attribute)
                       and a.attr in ("placeholders", "token", "reason")}
            out += [node.value.lineno for sub in _sp_ast.walk(node.value)
                    if isinstance(sub, _sp_ast.Name) and sub.id == handler.name
                    and id(sub) not in through]
    return out


_sp_reads = {
    _p.name: _sp_exception_reads(_sp_ast.parse(_p.read_text(encoding="utf-8")))
    for _p in sorted(_SP_PKG.glob("*.py"))
}
R.check(
    "no translated error fills a placeholder from an exception's text (#3798)",
    not any(_sp_reads.values()) and len(_sp_reads) > 50,
    f"{ {k: v for k, v in _sp_reads.items() if v} }",
)
R.check(
    "the exception-read rule reads str(err) and err itself, and passes err.placeholders",
    all(_sp_exception_reads(_sp_ast.parse(
        f"try:\n    f()\nexcept E as err:\n    raise X(translation_placeholders={ph})\n"))
        for ph in ("{'error': str(err)}", "{'e': err}"))
    and not _sp_exception_reads(_sp_ast.parse(
        "try:\n    f()\nexcept E as err:\n    raise X(translation_placeholders=err.placeholders)\n")),
)
# #3798 (R11-D12-CAUSE-LANGUAGE-POLICY, owner decision option A): untranslated
# cause text reaches a template only through a slot every language marks with
# a fixed phrase right before it, "<mark>: {slot}". The (key, slot) pairs
# allowed a cause are derived from the marked templates, never listed; the
# coordinator's update-cycle failures keep their cause that way, as
# tests/features.py pins ("a core step raising becomes UpdateFailed, in the
# entity layer's own language").
_SP_MARK = {"strings.json": "technical detail", "en.json": "technical detail",
            "sv.json": "teknisk detalj", "de.json": "technisches Detail",
            "da.json": "teknisk detalje", "nb.json": "teknisk detalj", "fi.json": "tekninen tieto"}
_SP_DOCS = {_p.name: _fl_json.loads(_p.read_text(encoding="utf-8"))
            for _p in [_SP_PKG / "strings.json", *sorted((_SP_PKG / "translations").glob("*.json"))]}


def _sp_templates(docs):
    """{key: {file: text}} over every exception message and issue description."""
    out = {}
    for name, doc in docs.items():
        for sec, field in (("exceptions", "message"), ("issues", "description")):
            for key, v in (doc.get(sec) or {}).items():
                if isinstance(v, dict) and isinstance(v.get(field), str):
                    out.setdefault(key, {})[name] = v[field]
    return out


def _sp_marked(docs):
    """(key, slot) pairs every file marks: '<its mark>: {slot}' in each text."""
    return {(key, slot) for key, texts in _sp_templates(docs).items() if len(texts) == len(docs)
            for slot in set.union(*(_sp_fields(t) for t in texts.values()))
            if all(f"{_SP_MARK[n]}: {{{slot}}}" in t for n, t in texts.items())}


_SP_EXC = ("Exception", "BaseException", "Error", "ProcessWorkerUnavailable")


def _sp_cause_slots(tree):
    """(line, key, slot) for every placeholder value made from an exception's text.

    A value is str()/repr() of, or an f-string over, a name bound by ``except
    ... as`` or a parameter annotated as an exception, directly or through one
    assignment in the same function. Placeholders are the dict passed as
    ``translation_placeholders=`` / ``placeholders=`` beside a constant key, or
    the keywords of ``_raise_update_failed`` / ``_raise_auth_failed``. A cause
    passed through a further call (``_tibber_fetch_failed``'s ``reason``) is
    beyond one hop: the class drive in the plan seam script covers it.
    """
    out = []
    for fn in _sp_ast.walk(tree):
        if not isinstance(fn, (_sp_ast.FunctionDef, _sp_ast.AsyncFunctionDef)):
            continue
        bound = {a.arg for a in fn.args.args + fn.args.kwonlyargs
                 if a.annotation is not None and any(e in _sp_ast.unparse(a.annotation) for e in _SP_EXC)}
        bound |= {h.name for h in _sp_ast.walk(fn) if isinstance(h, _sp_ast.ExceptHandler) and h.name}

        def raw(v, names):
            if isinstance(v, _sp_ast.Call) and isinstance(v.func, _sp_ast.Name) and v.func.id in ("str", "repr"):
                return any(isinstance(n, _sp_ast.Name) and n.id in names for a in v.args for n in _sp_ast.walk(a))
            if isinstance(v, _sp_ast.JoinedStr):
                return any(isinstance(n, _sp_ast.Name) and n.id in names
                           for fv in v.values if isinstance(fv, _sp_ast.FormattedValue)
                           for n in _sp_ast.walk(fv.value))
            return False

        hop = {t.id for a in _sp_ast.walk(fn) if isinstance(a, _sp_ast.Assign) and raw(a.value, bound)
               for t in a.targets if isinstance(t, _sp_ast.Name)}

        def tainted(v):
            return raw(v, bound) or (isinstance(v, _sp_ast.Name) and v.id in hop)

        for call in _sp_ast.walk(fn):
            if not isinstance(call, _sp_ast.Call):
                continue
            kw = {k.arg: k.value for k in call.keywords if k.arg}
            name = call.func.id if isinstance(call.func, _sp_ast.Name) else getattr(call.func, "attr", "")
            if name in ("_raise_update_failed", "_raise_auth_failed") and call.args \
                    and isinstance(call.args[0], _sp_ast.Constant):
                key, slots = call.args[0].value, [(k, v) for k, v in kw.items()]
            else:
                ph = kw.get("translation_placeholders", kw.get("placeholders"))
                consts = [a.value for a in call.args if isinstance(a, _sp_ast.Constant) and isinstance(a.value, str)]
                key = kw["translation_key"].value if isinstance(kw.get("translation_key"), _sp_ast.Constant) \
                    else (consts[0] if consts else None)
                slots = [(k.value, v) for k, v in zip(ph.keys, ph.values) if isinstance(k, _sp_ast.Constant)] \
                    if isinstance(ph, _sp_ast.Dict) else []
            out += [(v.lineno, key, slot) for slot, v in slots if tainted(v)]
    return out


def _sp_cause_refusals(sources, docs):
    marked = _sp_marked(docs)
    return sorted(f"{name}:{line} {key}:{{{slot}}}" for name, src in sources.items()
                  for line, key, slot in _sp_cause_slots(_sp_ast.parse(src))
                  if (key, slot) not in marked and not (key and _sp_row_of(key).urgency == "log"))  # a log row has no translation


_SP_SOURCES = {_p.name: _p.read_text(encoding="utf-8") for _p in sorted(_SP_PKG.glob("*.py"))}
_sp_cause_seen = sorted({(k, s) for src in _SP_SOURCES.values() for _, k, s in _sp_cause_slots(_sp_ast.parse(src))})
R.check(
    "every exception's text spliced into a translation lands in a slot each language marks "
    "as technical detail (#3798)",
    not _sp_cause_refusals(_SP_SOURCES, _SP_DOCS)
    and {("update_failed", "error"), ("solve_worker_fallback", "cause")} <= set(_sp_cause_seen),
    f"refused {_sp_cause_refusals(_SP_SOURCES, _SP_DOCS)}; seen {_sp_cause_seen}",
)
_sp_unmarked = _fl_json.loads(_fl_json.dumps(_SP_DOCS))
_sp_unmarked["sv.json"]["exceptions"]["update_failed"]["message"] = "Fel vid uppdatering av data: {error}"
R.check(
    "null control: the cause rule refuses update_failed once sv drops its mark, and an "
    "unmarked splice of an except-bound name",
    any(" update_failed:{error}" in r for r in _sp_cause_refusals(_SP_SOURCES, _sp_unmarked))
    and _sp_cause_refusals({"x.py": "def f():\n    try:\n        g()\n    except E as err:\n"
                                    "        why = repr(err)\n"
                                    "        h(translation_key='k', translation_placeholders={'w': why})\n"}, _SP_DOCS)
    == ["x.py:6 k:{w}"],
)
_SP_SLOT = _sp_re.compile(r"\{\w+\}")


def _sp_only_slots(text):
    """At least one {name} placeholder, and no word character outside them: one sub and one
    search, no nested quantifier for catalogue text to backtrack through (CodeQL #74)."""
    return bool(_SP_SLOT.search(text)) and not _sp_re.search(r"\w", _SP_SLOT.sub("", text))


def _sp_bare_templates(docs):
    """Templates of every translation but en holding nothing but placeholders, whose key no
    language marks: English prose spliced whole into them reads in the wrong language."""
    marked = {k for k, _ in _sp_marked(docs)}
    return sorted(f"{n}:{k}" for k, texts in _sp_templates(docs).items() if k not in marked
                  for n, t in texts.items() if n not in ("strings.json", "en.json") and _sp_only_slots(t))


R.check(
    "no template of a translation but en is only placeholders, prose spliced whole into it (#3798)",
    not _sp_bare_templates(_SP_DOCS),
    f"{_sp_bare_templates(_SP_DOCS)}",
)
_sp_bare = _fl_json.loads(_fl_json.dumps(_SP_DOCS))
_sp_bare["de.json"]["exceptions"].setdefault("comfort_band_min_above_target", {})["message"] = "{violations}"
R.check(
    "null control: the bare-template rule refuses a restored {violations} template",
    "de.json:comfort_band_min_above_target" in _sp_bare_templates(_sp_bare),
    f"{_sp_bare_templates(_sp_bare)}",
)
# CodeQL #74 (py/redos): the rule reads catalogue text; its cost stays linear in it.
import time as _sp_time  # noqa: E402

_sp_slow = {}
for _sp_tail in ("", "x"):
    _sp_redos = _fl_json.loads(_fl_json.dumps(_SP_DOCS))
    _sp_redos["de.json"]["exceptions"].setdefault("comfort_band_min_above_target", {})["message"] = (
        "{{0}}" * 5000 + _sp_tail)
    _sp_t0 = _sp_time.monotonic()
    _sp_hit = "de.json:comfort_band_min_above_target" in _sp_bare_templates(_sp_redos)
    _sp_slow[_sp_tail or "bare"] = (_sp_hit, round(_sp_time.monotonic() - _sp_t0, 3))
_SP_ONLY_SLOTS_CASES = {"{a}": True, " {{a}}: {b_1}.": True, "": False, " — :": False, "{}": False,
                        "{a} b": False, "{a{b}}": False, "x{a}": False}
R.check(
    "the bare-template predicate needs a {name} placeholder and no word character outside "
    "every one: blank, punctuation-only, empty-brace, prose-beside and nested-name texts are not bare",
    {t: _sp_only_slots(t) for t in _SP_ONLY_SLOTS_CASES} == _SP_ONLY_SLOTS_CASES,
    f"{ {t: _sp_only_slots(t) for t in _SP_ONLY_SLOTS_CASES} }",
)
R.check(
    "the bare-template rule answers 5000 nested placeholders, and the same ending in a word "
    "character, within 0.2 s each, flagging only the first (CodeQL #74)",
    _sp_slow["bare"][0] and not _sp_slow["x"][0] and max(t for _, t in _sp_slow.values()) < 0.2,
    f"{_sp_slow}",
)
# Every shipped translation is a seam of the rule, not a literal pair: each one,
# its comfort_band_contradiction description made bare, is refused by name.
_SP_TRANSLATED = sorted(set(_SP_DOCS) - {"strings.json", "en.json"})
_sp_bare_each = {}
for _sp_n in _SP_TRANSLATED:
    _sp_one = _fl_json.loads(_fl_json.dumps(_SP_DOCS))
    _sp_one[_sp_n]["issues"]["comfort_band_contradiction"]["description"] = "{problem}"
    _sp_bare_each[_sp_n] = f"{_sp_n}:comfort_band_contradiction" in _sp_bare_templates(_sp_one)
R.check(
    "null control: the bare-template rule refuses a bare comfort_band_contradiction in each "
    "translation the package ships, every one but en",
    len(_SP_TRANSLATED) == len(_SP_DOCS) - 2 and _SP_TRANSLATED and all(_sp_bare_each.values()),
    f"{_sp_bare_each}",
)
_SP_CAUSE_KEPT = {k for k, slot in _sp_marked(_SP_DOCS) if slot == "error"}


def _sp_error_slots(cats):
    return sorted(f"{name}:{key}" for name, cat in cats.items() for key, v in cat.items()
                  if key not in _SP_CAUSE_KEPT and "error" in _sp_fields(v.get("message", "")))


R.check(
    "no exception message keeps an {error} slot for English text but the marked "
    "update_failed and tibber_fetch_failed (#3798)",
    not _sp_error_slots(_SP_CATS) and _SP_CAUSE_KEPT >= {"update_failed", "tibber_fetch_failed"}
    and "tibber_auth_failed" not in _SP_CAUSE_KEPT,
    f"{_sp_error_slots(_SP_CATS)}; marked error slots {sorted(_SP_CAUSE_KEPT)}",
)
R.check(
    "the {error}-slot rule reads a service key that regains the slot",
    _sp_error_slots({"x": {"simulate_plan_failed": {"message": "could not run: {error}"}}})
    == ["x:simulate_plan_failed"],
)




# #3798, review of 906ea2f3: each window refusal, overlap kind and wood code
# is driven through its service and read for its key AND its placeholder
# values. A wrong key that exists in the catalogue, or English spliced into a
# value, passes a check of placeholder names alone. The tokens below are the
# part of each call's own text that broke the rule, written out by hand.
_tk_hass = FakeHass()
_fl_seed_prices(_tk_hass)
_tk_entry = FakeEntry(data=_FL_LC_DATA)
_fl_aio.run(_fl_setup_entry(_fl_integ, _tk_hass, _tk_entry))


def _tk_refusal(service, data):
    """(translation_key, placeholders) of the call's refusal, or what it returned."""
    try:
        return ("returned", _fl_aio.run(_tk_hass.services.async_call(
            "heatpump_optimizer", service, data, blocking=True, return_response=True)))
    except _AdHomeAssistantError as err:
        return (err.translation_key, dict(err.translation_placeholders or {}))
    except Exception as err:  # noqa: BLE001 - an untranslated raise IS the finding
        return (type(err).__name__, str(err))


for _tk_spec, _tk_want in (
    ("ab-07:00", ("windows_invalid_time", {"token": "ab"})),
    ("06:75-07:00", ("windows_invalid_minute", {"token": "06:75"})),
    ("25-99", ("windows_invalid_hour", {"token": "25"})),
    ("Mo", ("windows_selector_without_range", {"token": "Mo"})),
    ("07:00", ("windows_invalid_range", {"token": "07:00"})),
    ("07:00-07:00", ("windows_empty_range", {"token": "07:00-07:00"})),
):
    _tk_got = _tk_refusal("apply_schedule", {"dhw_windows": _tk_spec})
    R.check(
        f"apply_schedule refuses dhw_windows {_tk_spec!r} as {_tk_want[0]}, "
        "filled with the user's own token (#3798)",
        _tk_got == _tk_want, f"got {_tk_got!r} want {_tk_want!r}",
    )

# The silent-kind row of the overlap rule: an install with no hot-water window
# stored, whose off window overlaps a silent window. The spec is Tuesday-only,
# so the day is not the first of the week. {day} is the selector token, never
# the English day name.
_tk_got = _tk_refusal("apply_schedule", {
    "quiet_silent_windows": "Tu 06:00-08:00", "quiet_off_windows": "Tu 07:00-09:00"})
_tk_want = ("quiet_windows_overlap_silent",
            {"window": "07:00-09:00", "other": "06:00-08:00", "day": "Tu"})
R.check(
    "an off window overlapping only a silent window is refused with the silent "
    "wording and the day's selector token (#1910, #3798)",
    _tk_got == _tk_want, f"got {_tk_got!r} want {_tk_want!r}",
)
# Its sibling row: the same off window over a hot-water window the call sets, on an entry
# with hot water. Without it the entry keeps no windows, so there is nothing to overlap.
_tk_stored, _tk_entry.options = _tk_entry.options, {**_tk_entry.options, "dhw_enabled": True}
_tk_got = _tk_refusal("apply_schedule", {
    "dhw_windows": "We 06:00-08:30", "quiet_off_windows": "We 07:00-09:00"})
_tk_entry.options = _tk_stored
_tk_want = ("quiet_windows_overlap_hot_water",
            {"window": "07:00-09:00", "other": "06:00-08:30", "day": "We"})
R.check(
    "an off window overlapping a hot-water window is refused with the hot-water "
    "wording and the day's selector token (#1910, #3798)",
    _tk_got == _tk_want, f"got {_tk_got!r} want {_tk_want!r}",
)

# The wood row: a what-if with wood slots on an install with no wood fuel
# configured, and one with a zero-litre slot, each through simulate_plan
# after a real first solve (no plan is simulate_plan_no_plan, another key).
_fl_aio.run(_tk_entry.runtime_data.async_refresh())
_tk_planned = _tk_entry.runtime_data._optimization_result is not None
from homeassistant.util import dt as _tk_dt  # noqa: E402

_tk_at = _tk_dt.now().replace(minute=0, second=0, microsecond=0)
_tk_slot = {"start": (_tk_at + timedelta(hours=1)).isoformat(),
            "end": (_tk_at + timedelta(hours=3)).isoformat(), "liters": 50.0}
_tk_ids = {"entry_ids": _tk_entry.entry_id}
for _tk_slot_row, _tk_key in (
    (_tk_slot, "simulate_plan_wood_fuel_not_ready"),
    ({**_tk_slot, "liters": 0.0}, "simulate_plan_invalid_wood_slots"),
):
    _tk_got = _tk_refusal("simulate_plan", {"wood_slots": [_tk_slot_row]})
    R.check(
        f"simulate_plan with wood slots ({_tk_slot_row['liters']} l, no wood fuel "
        f"configured) is refused as {_tk_key} (#3798)",
        _tk_planned and _tk_got == (_tk_key, _tk_ids),
        f"plan={_tk_planned} got {_tk_got!r}",
    )
# A plan with no prices to price a what-if against: its own key, not no_plan.
_tk_prices = _tk_entry.runtime_data._prices
_tk_entry.runtime_data._prices = []
try:
    _tk_got = _tk_refusal("simulate_plan", {"target_temp": 21.0})
finally:
    _tk_entry.runtime_data._prices = _tk_prices
R.check(
    "simulate_plan with a plan but no prices is refused as simulate_plan_no_prices "
    "(#3798)",
    _tk_planned and _tk_got == ("simulate_plan_no_prices", _tk_ids),
    f"plan={_tk_planned} got {_tk_got!r}",
)


# The same window refusal through the two other services that take quiet
# windows, and a manual-plan refusal: each is its rule's own key, filled with
# the call's own values.
for _tk_service, _tk_data in (
    ("set_thermal_parameters", {"quiet_off_windows": "25-99"}),
    ("simulate_plan", {"quiet_silent_windows": "25-99"}),
    # A hot-water spec is judged by the what-if itself, not before it: the
    # coordinator's answer carries the reason and the token the service words.
    ("simulate_plan", {"dhw_windows": "25-99"}),
):
    _tk_got = _tk_refusal(_tk_service, _tk_data)
    R.check(
        f"{_tk_service} refuses {sorted(_tk_data)[0]} '25-99' as windows_invalid_hour, "
        "filled with the user's own token (#3798)",
        _tk_got == ("windows_invalid_hour", {"token": "25"}), f"got {_tk_got!r}",
    )
_tk_got = _tk_refusal("apply_manual_plan", {
    "expires_at": "2031-01-01T00:00:00",
    "space_slots": [{"start": "2030-06-01T10:00:00", "end": "2030-06-01T09:00:00"}]})
_tk_want = ("manual_plan_end_not_after_start",
            {"start": "2030-06-01T10:00:00", "end": "2030-06-01T09:00:00"})
R.check(
    "apply_manual_plan refuses a slot ending before it starts with its rule's own "
    "key, filled with the slot's own times (#3798)",
    _tk_got == _tk_want, f"got {_tk_got!r} want {_tk_want!r}",
)
# The untranslated fallback of each of those refusals (#3798 remainder,
# R11-SEAM-product-text): the message an install without the translation, or
# a log, reads. It is the key's catalogue English filled from the key's own
# fields, never the exception's English: every route the services take to a
# window or manual-plan refusal is driven, and each message is compared whole. Null control: the exception's
# own text, which the base spliced in, is named in each row's detail.
def _tk_fallback(service, data):
    try:
        _fl_aio.run(_tk_hass.services.async_call(
            "heatpump_optimizer", service, data, blocking=True, return_response=True))
    except _AdHomeAssistantError as err:
        return err.translation_key, err.args[0] if err.args else None, str(err.__cause__ or "")
    return None, None, ""


for _tk_service, _tk_data, _tk_want in (
    ("apply_schedule", {"dhw_windows": "25-99"}, 'Invalid time window: "25" is later than 24:00'),
    ("apply_schedule", {"quiet_off_windows": "25-99"}, 'Invalid time window: "25" is later than 24:00'),
    ("set_thermal_parameters", {"dhw_windows": "25-99"}, 'Invalid time window: "25" is later than 24:00'),
    ("set_thermal_parameters", {"quiet_off_windows": "25-99"}, 'Invalid time window: "25" is later than 24:00'),
    ("simulate_plan", {"dhw_windows": "25-99"}, 'Invalid time window: "25" is later than 24:00'),
    ("apply_manual_plan", {
        "expires_at": "2031-01-01T00:00:00",
        "space_slots": [{"start": "2030-06-01T10:00:00", "end": "2030-06-01T09:00:00"}]},
     "A slot ends at 2030-06-01T09:00:00, which is not after its start at 2030-06-01T10:00:00"),
):
    _tk_key, _tk_msg, _tk_cause = _tk_fallback(_tk_service, _tk_data)
    R.check(
        f"{_tk_service} {sorted(_tk_data)[-1]}: the refusal's untranslated fallback is "
        "built from its key's fields, not the exception's English (#3798)",
        _tk_key is not None and _tk_msg == _tk_want
        and not (_tk_cause and _tk_cause in _tk_msg),
        f"key={_tk_key!r} message={_tk_msg!r} cause={_tk_cause!r}",
    )
# The catalogue fill's own edges: a key the catalogue lacks, or a placeholder
# its message names and the caller does not fill, leaves the key, never a
# raise inside a raise. Null control: a full fill reads the catalogue's text.
from heatpump_optimizer import services as _tk_services  # noqa: E402

R.check(
    "a refusal's fallback for an unknown key or an unfilled placeholder is the key itself",
    _tk_services._english("windows_no_such_rule", {"token": "x"}) == "windows_no_such_rule"
    and _tk_services._english("windows_invalid_hour", {}) == "windows_invalid_hour"
    and _tk_services._english("windows_invalid_hour", {"token": "25"})
    == 'Invalid time window: "25" is later than 24:00',
    _tk_services._english("windows_invalid_hour", {}),
)
# Every other manual-plan rule the service reaches, each read for its key and
# for the values it fills, against the call's own input. The slot times carry
# an explicit offset, so the parsed slot's isoformat() is the caller's string.
# Two slots are sent where the rule picks one, so naming the other is wrong.
from heatpump_optimizer.const import MANUAL_PLAN_WINDOW_HOURS as _TK_MP_HOURS  # noqa: E402

_tk_mp_in = (_tk_at + timedelta(hours=1)).isoformat()
_tk_mp_in_end = (_tk_at + timedelta(hours=2)).isoformat()
_tk_mp_out = (_tk_at + timedelta(hours=_TK_MP_HOURS + 2)).isoformat()
_tk_mp_out_end = (_tk_at + timedelta(hours=_TK_MP_HOURS + 3)).isoformat()
for _tk_case, _tk_data, _tk_want in (
    ("a slot with no end", {"space_slots": [{"start": "2030-06-01T10:00:00+00:00"}]},
     ("manual_plan_invalid_slot", {"slot": repr({"start": "2030-06-01T10:00:00+00:00"})})),
    ("an unparseable start",
     {"space_slots": [{"start": "not-a-date", "end": "2030-06-01T11:00:00+00:00"}]},
     ("manual_plan_invalid_datetime", {"value": "not-a-date"})),
    ("a start that is not text",
     {"space_slots": [{"start": 1030, "end": "2030-06-01T11:00:00+00:00"}]},
     ("manual_plan_invalid_datetime", {"value": "1030"})),
    ("two overlapping slots", {"space_slots": [
        {"start": "2030-06-01T10:00:00+00:00", "end": "2030-06-01T12:00:00+00:00"},
        {"start": "2030-06-01T11:00:00+00:00", "end": "2030-06-01T13:00:00+00:00"}]},
     ("manual_plan_slots_overlap", {"start": "2030-06-01T10:00:00+00:00",
                                    "end": "2030-06-01T12:00:00+00:00",
                                    "next_start": "2030-06-01T11:00:00+00:00"})),
    ("an expiry in the past", {"expires_at": "2000-01-01T00:00:00+00:00", "space_slots": []},
     ("manual_plan_expiry_not_future", {"expires_at": "2000-01-01T00:00:00+00:00"})),
    ("a second slot past the window", {"dhw_slots": [{"start": _tk_mp_in, "end": _tk_mp_in_end},
                    {"start": _tk_mp_out, "end": _tk_mp_out_end}]},
     ("manual_plan_slot_beyond_window", {"start": _tk_mp_out, "hours": str(_TK_MP_HOURS)})),
):
    _tk_got = _tk_refusal("apply_manual_plan", {"expires_at": "2031-01-01T00:00:00+00:00",
                                                **_tk_data})
    R.check(
        f"apply_manual_plan refuses {_tk_case} as {_tk_want[0]}, filled with the "
        "call's own values (#3798)",
        _tk_got == _tk_want, f"got {_tk_got!r} want {_tk_want!r}",
    )
# The diagnosis, when the worker cannot run it: the worker's English goes to
# the log, never into the refusal -- not into a placeholder and not into the
# English fallback str(err) returns. The button's twin of this check is in
# tests/features_actuation.py, the button's seam.
_TK_WORKER_TEXT = "process worker cannot start: tk-planted"
from heatpump_optimizer.coordinator import ProcessWorkerUnavailable as _TkWorkerDown  # noqa: E402


async def _tk_worker_down():
    raise _TkWorkerDown(_TK_WORKER_TEXT)


_tk_coord = _tk_entry.runtime_data
_tk_coord.async_diagnose_interval = _tk_worker_down
_tk_dg_logs = []


class _TkDgCap(_cr_logging.Handler):
    def emit(self, record):
        _tk_dg_logs.append((record.levelname, record.getMessage()))


_tk_dg_cap = _TkDgCap()
_tk_dg_logger = _cr_logging.getLogger("heatpump_optimizer")
_tk_dg_lvl = _tk_dg_logger.level
_tk_dg_logger.addHandler(_tk_dg_cap)
_tk_dg_logger.setLevel(_cr_logging.DEBUG)
try:
    _fl_aio.run(_tk_hass.services.async_call(
        "heatpump_optimizer", "diagnose_interval", {}, blocking=True, return_response=True))
    _tk_action = None
except Exception as _tk_err:  # noqa: BLE001 - the refusal IS the measurement
    _tk_action = _tk_err
finally:
    del _tk_coord.async_diagnose_interval
    _tk_dg_logger.removeHandler(_tk_dg_cap)
    _tk_dg_logger.setLevel(_tk_dg_lvl)
R.check(
    "the diagnose_interval action refuses a worker failure as diagnose_interval_failed "
    "with no worker text in its placeholders or its English fallback (#3798)",
    isinstance(_tk_action, _AdHomeAssistantError)
    and _tk_action.translation_key == "diagnose_interval_failed"
    and dict(_tk_action.translation_placeholders or {}) == _tk_ids
    and "tk-planted" not in str(_tk_action),
    f"raised {type(_tk_action).__name__}: key={getattr(_tk_action, 'translation_key', None)!r} "
    f"placeholders={getattr(_tk_action, 'translation_placeholders', None)!r} str={str(_tk_action)!r}",
)
R.check(
    "#4467: handle_diagnose_interval raises without logging WARNING/ERROR first "
    "(cause chained, worker text kept at DEBUG)",
    isinstance(_tk_action, _AdHomeAssistantError)
    and isinstance(_tk_action.__cause__, _TkWorkerDown)
    and not [r for r in _tk_dg_logs if r[0] in ("WARNING", "ERROR", "CRITICAL")]
    and any(r[0] == "DEBUG" and "tk-planted" in r[1] for r in _tk_dg_logs),
    f"logs={_tk_dg_logs!r} cause={getattr(_tk_action, '__cause__', None)!r}",
)

# -- #4470: a repair asks for something -----------------------------------------
_s4470_text = _fl_json.loads((_CR_PKG / "strings.json").read_text(encoding="utf-8"))[
    "issues"]["accuracy_drift_rolled_back"]["description"]
R.check(
    "#4470: the accuracy_drift_rolled_back repair says what to check instead of that nothing is required",
    "Nothing is required" not in _s4470_text and "Check that sensors read sensibly" in _s4470_text,
    f"{_s4470_text!r}",
)

# -- #4453: apply_topology validates layout after its own dhw/wood toggles -----
_t4453_base = {
    **_FL_LC_DATA,
    "two_zone_mode": "on",
    "lower_floor_temp_entity": "sensor.lower",
    "mixing_valve_mode": "manual",
    "wood_tank_top_entity": "sensor.wood_top",
}
_t4453_cases = [
    (False, {"layout": "two_tank_4way", "wood": True}, True),
    (True, {"layout": "valve_upper_direct_slab", "wood": False}, True),
    (True, {"layout": "two_tank_4way", "wood": False}, False),
    (False, {"layout": "two_tank_4way"}, False),  # null control: wood omitted stays off
]
_t4453_got = []
_t4453_saved_le = _cr_svc._loaded_entries
try:
    for _t_wood, _t_call, _t_want in _t4453_cases:
        _t_entry = _CrEntry(data={**_t4453_base, "wood_furnace_enabled": _t_wood}, options={})
        _t_written = []
        _t_hass = _CrNS(config=_CrNS(language="en"), config_entries=_CrNS(
            async_update_entry=lambda entry, options, _w=_t_written: _w.append(dict(options))))
        _cr_svc._loaded_entries = lambda hass, target_entry=None, _e=_t_entry: [_e]
        try:
            _cr_aio.run(_cr_svc.handle_apply_topology(_t_hass, _CrNS(data=_t_call)))
            _t_ok = True
        except _CrSVE as _t_err:
            _t_ok = False if _t_err.translation_key == "apply_topology_unsupported" else "wrong_key"
        _t4453_got.append((_t_wood, _t_call, _t_ok))
finally:
    _cr_svc._loaded_entries = _t4453_saved_le
R.check(
    "#4453: apply_topology validates layout against data | options | this call's toggles "
    "(and refuses when wood stays off)",
    _t4453_got == [(w, c, want) for w, c, want in _t4453_cases],
    f"got={_t4453_got!r}",
)

# The card's tank bar names no layout: each toggle keeps the stored choice, so
# switching a tank off and on again returns every setup to where it started.
_t4453_two_tank = {**_t4453_base, "wood_furnace_enabled": True}
_t4453_setups = {
    "no hot water": {**_FL_LC_DATA, "dhw_enabled": False},
    "one zone": {**_FL_LC_DATA, "two_zone_mode": "off", "mixing_valve_mode": "manual"},
    "several zones": {**_t4453_base, "wood_furnace_enabled": False, "topology_layout": "valve_upper_direct_slab"},
    "combi tank": {**_FL_LC_DATA, "dhw_enabled": True, "combi_store": "layered",
                   "buffer_tank_volume": 500, "mixing_valve_mode": "manual"},
    "separate tanks, layout derived": _t4453_two_tank,
    "separate tanks, layout stored": {**_t4453_two_tank, "topology_layout": "two_tank_4way"},
    "hybrid": {**_t4453_two_tank, "hybrid_source_enabled": True, "topology_layout": "single_tank_valve"},
}


def _t4453_bar(data, field):
    """The model's layout before, and after the bar's ``field`` goes the other way and back;
    beside the stored layout keys the two calls left in the options."""
    entry = _CrEntry(data=data, options={})
    hass = _CrNS(config_entries=_CrNS(
        async_update_entry=lambda e, options: setattr(e, "options", dict(options))))
    seen = [_cr_svc.ThermalParameters.from_config(dict(data))]
    on = seen[0].dhw_enabled if field == "dhw" else data.get("wood_furnace_enabled", True)
    _cr_svc._loaded_entries = lambda hass, target_entry=None: [entry]
    try:
        for value in (not on, on):
            call = _cr_svc.SERVICE_SCHEMA_APPLY_TOPOLOGY({field: value})
            _cr_aio.run(_cr_svc.handle_apply_topology(hass, _CrNS(data=call)))
            seen.append(_cr_svc.ThermalParameters.from_config({**data, **entry.options}))
    except (_cr_svc.vol.Invalid, _CrSVE, KeyError) as err:
        return f"refused: {type(err).__name__} {err}"
    finally:
        _cr_svc._loaded_entries = _t4453_saved_le
    return seen[0].topology_layout, seen[-1].topology_layout, entry.options.get("topology_layout")


_t4453_trips = {(name, field): _t4453_bar(data, field)
                for name, data in _t4453_setups.items() for field in ("dhw", "wood")}
R.check(
    "#4453: a tank toggle naming no layout is accepted on every supported setup, writes no layout, "
    "and off-and-on again returns the layout the setup started from",
    all(isinstance(t, tuple) and t[0] == t[1] and t[2] is None for t in _t4453_trips.values()),
    f"{_t4453_trips!r}",
)
R.check(
    "#4453: the setups above reach four layouts and one active combi tank (the round trip is not vacuous)",
    len({t[0] for t in _t4453_trips.values() if isinstance(t, tuple)}) == 4
    and [n for n, d in _t4453_setups.items()
         if _cr_svc.ThermalParameters.from_config(dict(d)).one_store] == ["combi tank"],
    f"{_t4453_trips!r}",
)
# A plumbing answer with no layout named is judged on the layout the toggles leave.
_t4453_plumb = []
for _t_data, _t_call in (
    (_t4453_two_tank, {"tank_coupling": "joined"}),
    (_t4453_two_tank, {"tank_coupling": "joined", "wood": False}),
    (_t4453_two_tank, {}),
):
    _t_wrote = []
    _t_hass = _CrNS(config=_CrNS(language="en"), config_entries=_CrNS(async_update_entry=lambda e, options, _w=_t_wrote: _w.append(options)))
    _cr_svc._loaded_entries = lambda hass, target_entry=None, _e=_CrEntry(data=_t_data, options={}): [_e]
    try:
        _cr_aio.run(_cr_svc.handle_apply_topology(_t_hass, _CrNS(data=_t_call)))
        _t4453_plumb.append(len(_t_wrote))
    except (_CrSVE, KeyError) as _t_err:
        _t4453_plumb.append(getattr(_t_err, "translation_key", type(_t_err).__name__))
    finally:
        _cr_svc._loaded_entries = _t4453_saved_le
R.check(
    "#4453: with no layout named, a plumbing answer is accepted on the two-tank layout in force, "
    "refused once the same call's toggle leaves it, and a call naming nothing writes nothing",
    _t4453_plumb == [1, "apply_topology_plumbing_layout", 0],
    f"{_t4453_plumb!r}",
)

# -- #4694: services.py uses _float_range and shared hour/fraction validators --
_s4694_tree = _cr_ast.parse((_CR_PKG / "services.py").read_text(encoding="utf-8"))
_s4694_inline = [
    n.lineno
    for n in _cr_ast.walk(_s4694_tree)
    if isinstance(n, _cr_ast.Call)
    and isinstance(n.func, _cr_ast.Attribute)
    and n.func.attr == "All"
    and any(
        isinstance(a, _cr_ast.Call)
        and isinstance(a.func, _cr_ast.Attribute)
        and a.func.attr == "Coerce"
        and any(isinstance(ca, _cr_ast.Name) and ca.id == "float" for ca in a.args)
        for a in n.args
    )
    and any(
        isinstance(a, _cr_ast.Call)
        and isinstance(a.func, _cr_ast.Attribute)
        and a.func.attr == "Range"
        for a in n.args
    )
]
# Only the single definition inside _float_range may spell vol.All(vol.Coerce(float), vol.Range(...)).
_s4694_sim = {k.schema: v for k, v in _cr_svc.SERVICE_SCHEMA_SIMULATE_PLAN.schema.items()}
_s4694_sch = {k.schema: v for k, v in _cr_svc.SERVICE_SCHEMA_APPLY_SCHEDULE.schema.items()}
_s4694_th = {k.schema: v for k, v in _cr_svc.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema.items()}
R.check(
    "#4694: services.py defines vol.All(vol.Coerce(float), vol.Range(...)) once in _float_range "
    "and shares one validator per hour and silent-fraction setting across schemas",
    len(_s4694_inline) == 1
    and _s4694_sim["day_start_hour"] is _s4694_sch["day_start_hour"]
    and _s4694_sim["day_end_hour"] is _s4694_sch["day_end_hour"]
    and _s4694_sim["silent_mode_power_fraction"] is _s4694_sch["silent_mode_power_fraction"]
    and _s4694_sim["silent_mode_power_fraction"] is _s4694_th["silent_mode_power_fraction"],
    f"inline={_s4694_inline}",
)


def _s4694_ends(schema, field, low, high, step):
    """Whether ``field`` takes both ends of its range and refuses ``step`` beyond each."""
    took = []
    for value in (low, high, low - step, high + step):
        try:
            schema({field: value})
            took.append(True)
        except _cr_svc.vol.Invalid:
            took.append(False)
    return took == [True, True, False, False]


_s4694_thermal = _cr_svc.SERVICE_SCHEMA_SET_THERMAL_PARAMS
_s4694_schedule = _cr_svc.SERVICE_SCHEMA_APPLY_SCHEDULE
_s4694_ranges = [
    (_s4694_schedule, "day_start_hour", 0, 23, 1), (_s4694_schedule, "day_end_hour", 1, 24, 1),
    (_s4694_schedule, "silent_mode_power_fraction", 0.6, 1.0, 0.01),
    (_s4694_thermal, "radiator_power_fraction", 0.0, 1.0, 0.01),
    (_s4694_thermal, "solar_heat_gain_coefficient", 0.1, 1.0, 0.01),
    (_s4694_thermal, "wind_sensitivity_factor", 0.0, 0.5, 0.01),
    (_s4694_thermal, "heat_pump_cop_nominal", 1.5, 6.0, 0.1),
    (_s4694_thermal, "dhw_min_temperature", 35, 55, 0.5),
    (_s4694_thermal, "dhw_idle_min_temperature", 10, 55, 0.5),
    (_s4694_thermal, "dhw_legionella_temperature", 55, 70, 0.5),
    (_s4694_thermal, "rain_heat_loss_multiplier", 1.0, 1.5, 0.01),
    (_s4694_thermal, "buffer_cooling_rate", 0.01, 50, 0.005),
    (_s4694_thermal, "ecl110_displace_min", -30, 0, 0.5),
    (_s4694_thermal, "ecl110_displace_max", 0, 30, 0.5),
]
_s4694_moved = [field for schema, field, *ends in _s4694_ranges if not _s4694_ends(schema, field, *ends)]
_s4694_valve = {_k: _v for _k, _v in _cr_svc.SERVICE_SCHEMA_ASSIGN_ENTITY.schema.items()
                if _k == "manual_setpoint"}
if not _s4694_ends(_cr_svc.vol.Schema(_s4694_valve), "manual_setpoint", 0, 30, 0.5):
    _s4694_moved.append("manual_setpoint")
R.check(
    "#4694: every range spelled through a shared validator takes both its ends and refuses a step beyond each",
    _s4694_moved == [], f"moved={_s4694_moved}",
)

# -- D7-s3-03: a service takes a setting's number exactly where the options page does --
import yaml as _or_yaml  # noqa: E402
from heatpump_optimizer import config_flow as _or_cf  # noqa: E402

_OR_ALIAS = {"target_temp": "target_temperature", "min_temp": "min_temperature", "max_temp": "max_temperature",
             "manual_setpoint": "mixing_valve_target"}
#: Number fields no options number field owns: a length, a rate derived from the
#: tank, and the price whose options maximum follows the instance's currency.
_OR_OWN = {"buffer_cooling_rate", "wood_price_sek_m3", "duration", "extend", "away_setpoint"}


def _or_schema_ranges(schema):
    """Each number field of a service schema with the ``(min, max)`` it takes, None where it states none."""
    out = {}
    for key, rule in schema.schema.items():
        kinds = getattr(rule, "validators", (rule,))
        if any(isinstance(k, _cr_svc.vol.Coerce) for k in kinds):
            out[str(key)] = next(((k.min, k.max) for k in kinds if isinstance(k, _cr_svc.vol.Range)), None)
    return out


def _or_differs(service, taken, selectors):
    """The fields of one service whose schema or form range is not the options page's, and the fields compared."""
    bad, seen = [], 0
    for field, took in taken.items():
        if field in _OR_OWN:
            continue
        seen += 1
        offered = _or_cf.option_range(_OR_ALIAS.get(field, field))
        form = selectors[field]["selector"]["number"]
        if took != offered or (form["min"], form["max"]) != offered:
            bad.append((service, field, took, (form["min"], form["max"]), offered))
    return bad, seen


_or_yaml_doc = _or_yaml.safe_load((_CR_PKG / "services.yaml").read_text(encoding="utf-8"))
_or_forms = {}
for _or_name, _or_doc in _or_yaml_doc.items():
    _or_forms[_or_name] = {}
    for _or_key, _or_row in ((_or_doc or {}).get("fields") or {}).items():
        _or_forms[_or_name].update(_or_row["fields"] if "fields" in _or_row else {_or_key: _or_row})
_or_schemas = {
    "apply_schedule": _cr_svc.SERVICE_SCHEMA_APPLY_SCHEDULE, "simulate_plan": _cr_svc.SERVICE_SCHEMA_SIMULATE_PLAN,
    "assign_entity": _cr_svc.SERVICE_SCHEMA_ASSIGN_ENTITY,
    "set_thermal_parameters": _cr_svc.SERVICE_SCHEMA_SET_THERMAL_PARAMS,
}
_or_reads = {n: _or_differs(n, _or_schema_ranges(s), _or_forms[n]) for n, s in _or_schemas.items()}
R.check(
    "D7-s3-03: every number field a service shares with the options page takes exactly the options page's range, "
    "and its Developer Tools form offers the same",
    not any(bad for bad, _n in _or_reads.values()) and sum(n for _b, n in _or_reads.values()) >= 40,
    f"{_or_reads}",
)
R.check(
    "null control: a copied range that drifts from the options page is seen",
    _or_differs("apply_schedule", {"dhw_setpoint": (30, 75)}, _or_forms["apply_schedule"])[0] != [],
)

# -- R13: what the card types is what the program holds ----------------------
# The card is a second language, so nothing it types can import the constant it
# copies. The three listers below read the candidates out of the card's own
# source; one they cannot place is a problem naming its line, never a skip.
import re as _cp_re  # noqa: E402

sys.path.insert(0, str(_fl_pathlib.Path(__file__).resolve().parent.parent / "tools/audit/archscore"))
from metrics.card import tokenize as _cp_tokenize  # noqa: E402
from heatpump_optimizer import const as _cp_const, currency as _cp_currency, wood_fuel as _cp_wood  # noqa: E402

#: Each slider and number field of the card, by class, and the setting it edits.
_CP_SETTING = {"wi-temp": "comfort_temp_day", "wi-dhw-min": "dhw_min_temperature",
               "wi-quiet-frac": "silent_mode_power_fraction", "sp-setpoint": "mixing_valve_target",
               "wi-wood-liters": "liters"}
#: A bound the card reads instead of typing it: the attribute it comes from.
_CP_READ_BOUND = {("wi-dhw-min", "max"): "dhw_min_temperature_max"}
#: A what-if draft field the card clamps outside its slider, and that slider.
_CP_DRAFT = {"comfort": "wi-temp"}
#: Sliders finer than the settings page on purpose (#3783): a service stores any
#: value in range, and a coarser slider shows a stored 21.3 or 0.62 as another.
_CP_FINER = {"wi-temp", "wi-dhw-min", "wi-quiet-frac"}
#: Fallbacks of attributes that are no option. Before a setpoint is published
#: the hot-water ceiling is the default minimum itself.
_CP_DEFAULT = {"manual_plan_window_hours": _cp_const.MANUAL_PLAN_WINDOW_HOURS,
               "dhw_min_temperature_max": _cp_const.DEFAULT_DHW_MIN_TEMP, "currency": _cp_currency.FALLBACK_CURRENCY}
#: Attributes Home Assistant writes, and the one unit the card assumes for a reading that states none.
_CP_HA = {"device_class", "friendly_name", "options", "restored", "supported_features", "unit_of_measurement"}
_CP_HA_DEFAULT = {"unit_of_measurement": "°C"}
#: Read by the card and published by nobody: the reason and the group that owns it.
#: An entry fails once its name is published, or once the card stops reading it.
_CP_UNPUBLISHED = {
    "zones": ("the card half of the zone rows; docs/architecture.md says none are published yet", "R13-NZONE-FULL-MODEL"),
    "zone_forecast": ("the card half of the room traces, published with the rows", "R13-NZONE-FULL-MODEL"),
    "unique_id": ("Home Assistant puts no unique id in a state, so a renamed away entity is not found by it", "none yet"),
}
_CP_WORD = _cp_re.compile(r"[\w$]+")
_CP_GAP = _cp_re.compile(r"\s+|//[^\n]*|/\*.*?\*/", _cp_re.S)
_CP_REGEX = _cp_re.compile(r"/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/\w*")


class _CpCard:
    """The card as tokens with their lines, its bracket pairs and its functions."""

    def __init__(self, src):
        self.src, self.tok, self.line = src, _cp_tokenize(src, strings=True), []
        at, line = 0, 1
        for tok in self.tok:
            while gap := _CP_GAP.match(src, at):
                line, at = line + src.count("\n", at, gap.end()), gap.end()
            size = (_CP_REGEX.match(src, at).end() - at if tok == "R"
                    else len(tok) + {"W": 0, "H": 1, "M": 1, "T": 0}[tok[1]] if tok[0] == "`" else len(tok))
            self.line.append(line)
            line, at = line + src.count("\n", at, at + size), at + size
        self.close, self.outer, stack = {}, [], []
        for i, tok in enumerate(self.tok):
            if tok in (")", "]", "}"):
                self.close[stack.pop()] = i
            self.outer.append(stack[-1] if stack else None)
            if tok in ("(", "[", "{"):
                stack.append(i)
        self.open = {b: a for a, b in self.close.items()}
        self.functions = []  # (name or "", parameter names, first body token, past the last)
        for i, tok in enumerate(self.tok):
            if tok == "=>":
                head = self.open.get(i - 1, i - 1)
                params = self.args(head) if self.tok[i - 1] == ")" else [(i - 1, i)]
                name, body = self.tok[head - 2] if self.tok[head - 1] == "=" else "", i + 1
            elif tok == "{" and self.tok[i - 1] == ")" and _CP_WORD.fullmatch(self.tok[self.open[i - 1] - 1]):
                head, body = self.open[i - 1], i
                name, params = self.tok[head - 1], self.args(head)
                if name in ("if", "for", "while", "switch", "catch"):
                    continue
            else:
                continue
            last = self.close[body] if self.tok[body] == "{" else self.end(body)
            self.functions.append((name, [self.tok[a] for a, _b in params], body, last))
        self.numbers = {m[1]: float(m[2]) for m in _cp_re.finditer(r"^const (\w+) = (-?[\d.]+);", src, _cp_re.M)}

    def end(self, i):
        """The token that ends the expression starting at ``i``."""
        while i < len(self.tok) and self.tok[i] not in (")", "]", "}", ",", ";"):
            i = self.close.get(i, i) + 1
        return i

    def args(self, paren):
        out, i = [], paren + 1
        while i < self.close[paren]:
            out.append((i, self.end(i)))
            i = out[-1][1] + 1
        return out

    def calls(self, name):
        """The opening parenthesis of each call of ``name``, its definitions left out."""
        return [i + 1 for i, tok in enumerate(self.tok)
                if tok == name and self.tok[i + 1] == "(" and self.tok[self.close[i + 1] + 1] != "{"]

    def inside(self, i, param=None):
        """The innermost function around token ``i``, the innermost with that parameter when one is named."""
        return min((f for f in self.functions if f[2] <= i < f[3] and (param is None or param in f[1])),
                   key=lambda f: f[3] - f[2], default=None)

    def literal(self, a, b):
        """The number, string or absence tokens ``a`` to ``b`` spell; KeyError where they compute one."""
        words = self.tok[a:b]
        if len(words) == 1 and words[0][0] == '"':
            return words[0][1:-1] or None
        if len(words) == 1 and _cp_re.fullmatch(r"[\d.]+", words[0]):
            return float(words[0])
        if words in (["null"], ["false"], ["{", "}"], ["[", "]"]):
            return None
        return self.numbers["".join(words)]


class _CpReads:
    """Every attribute name the card reads: ``found`` is (name, line, token after the read)."""

    def __init__(self, card):
        self.card, self.found, self.lost = card, [], []
        self._seen, self._accessors = set(), {"attrsOf"}
        tok, own = card.tok, next((f for f in card.functions if f[0] == "attrsOf"), ("", [], 0, 0))
        for i, word in enumerate(tok):
            if word == "attributes" and tok[i - 1] in (".", "?.") and not own[2] <= i < own[3]:
                self._follow(i - 2 if tok[i - 2] != ")" else card.open[i - 2], i + 1)
        done = set()
        while self._accessors - done:
            name = (self._accessors - done).pop()
            done.add(name)
            for paren in card.calls(name):
                start = paren - 1
                while tok[start - 1] == ".":
                    start -= 2
                self._follow(start, card.close[paren] + 1)

    def _lose(self, i, why):
        self.lost.append((self.card.line[i], why))

    def _names(self, a, b, depth=0):
        """``(name, line)`` of each value a computed key takes, through parameters to the callers' literals; None if unknown."""
        card, tok = self.card, self.card.tok
        if b - a == 1 and tok[a][0] == '"':
            return [(tok[a][1:-1], card.line[a])]
        if b - a == 3 and tok[a][:2] == "`H" and tok[b - 1][:2] == "`T":
            inner = self._names(a + 1, b - 1, depth)
            return inner and [(tok[a][2:] + k + tok[b - 1][2:], line) for k, line in inner]
        fn = card.inside(a, tok[a]) if b - a == 1 and depth < 4 else None
        if fn is None:
            return None
        at = fn[1].index(tok[a])
        if fn[0]:
            values = [args[at] if at < len(args) else None for args in map(card.args, card.calls(fn[0]))]
        else:  # a callback over a list typed in place: ["a", "b"].map((key) => ..)
            paren = card.outer[fn[2] - 1]
            if paren is None or tok[paren - 3] != "]":
                return None
            values = card.args(card.open[paren - 3])
        found = [v and self._names(*v, depth + 1) for v in values]
        return [pair for one in found for pair in one] if found and all(found) else None

    def _alias(self, name, a, b):
        tok = self.card.tok
        for i in range(a, b):
            if tok[i] == name and tok[i - 1] not in (".", "?.") and not (tok[i + 1] == ":" and tok[i - 1] in ("{", ",")):
                self._follow(i, i + 1)

    def _follow(self, a, b):
        """Tokens ``a`` to ``b`` are an attribute object: record the name read off it, or go where it goes."""
        card, tok = self.card, self.card.tok
        if (a, b) in self._seen:
            return
        self._seen.add((a, b))
        while True:
            if tok[b] in ("||", "??") and tok[b + 1:b + 3] == ["{", "}"]:
                b += 3
            elif card.close.get(a - 1) == b and tok[a - 1] == "(" and not _cp_re.fullmatch(r"[\w$]+|\)|\]", tok[a - 2]):
                a, b = a - 1, b + 1
            else:
                break
        if tok[b] in (".", "?."):
            self.found.append((tok[b + 1], card.line[b + 1], b + 2))
            return
        if tok[b] == "[":
            names = self._names(b + 1, card.close[b])
            if names is None:
                self._lose(b, "a computed attribute name: " + " ".join(tok[b:card.close[b] + 1]))
            self.found.extend((k, line, card.close[b] + 1) for k, line in names or ())
            return
        if tok[b] in ("&&", "?", "===", "!==", "==", "!="):
            return  # tested, not read
        around = card.outer[a]
        while around is not None:
            if tok[around] == "(" and tok[around - 1] == "stringify" or tok[around - 2:around] == ["attributes", ":"]:
                return  # compared whole, or kept in a state the card builds itself, whose own reads are listed
            around = card.outer[around]
        i = a - 1  # back over the operands to what takes the value
        while True:
            if i in card.open:
                i = card.open[i] - 1
            elif tok[i] == "(" and not _cp_re.fullmatch(r"[\w$]+|\)|\]", tok[i - 1]):
                i -= 1
            elif tok[i] in ("&&", "||", "??", ":", "?", "===", "!==", ".") or (
                    _CP_WORD.fullmatch(tok[i]) and tok[i] not in ("return", "const", "let")) or tok[i][0] == '"':
                i -= 1
            else:
                break
        fn = card.inside(a)
        if tok[i] == "!":
            return
        if tok[i] in ("return", "=>") and fn and fn[0]:
            self._accessors.add(fn[0])
        elif tok[i] == "=" and tok[i - 2] in ("const", "let"):
            block = card.outer[i]
            self._alias(tok[i - 1], b, card.close[block] if block is not None else len(tok))
        elif tok[i] in ("(", ",") and self._handed(i if tok[i] == "(" else card.outer[i], a):
            pass
        else:
            self._lose(a, "an attribute object goes where this test cannot follow: " + " ".join(tok[max(0, i - 2):b + 2]))

    def _handed(self, paren, a):
        """Follow the object into the call at ``paren``; False when the callee is not one this test reads."""
        card, tok = self.card, self.card.tok
        if paren is None or tok[paren] != "(":
            return False
        callee = tok[paren - 1]
        if callee in ("if", "while"):
            return True
        at = next(k for k, (x, y) in enumerate(card.args(paren)) if x <= a < y)
        if callee == "]":  # table[key](object): each function of the table
            table = tok[card.open[paren - 1] - 1]
            brace = next((j + 2 for j, t in enumerate(tok) if t == table and tok[j + 1:j + 3] == ["=", "{"]), None)
            taken = [f for f in card.functions if brace is not None and card.outer[f[2] - 1] == brace]
        elif any(f[0] == callee for f in card.functions):
            taken = [f for f in card.functions if f[0] == callee]
        else:  # a parameter: the function each caller hands over
            host = card.inside(a, callee)
            if host is None or not host[0]:
                return False
            spans = [card.args(p)[host[1].index(callee)] for p in card.calls(host[0])]
            taken = [next((f for f in card.functions if x < f[2] and f[3] in (y, y - 1)), None) for x, y in spans]
        if not taken or None in taken:
            return False
        for _name, params, first, last in taken:
            if at < len(params):
                self._alias(params[at], first, last)
        return True


class _CpPublished:
    """The top-level attribute names each entity class publishes, evaluated from the source."""

    def __init__(self, sources):
        self.constants, self.functions, self.classes, self.bound, self.home = {}, {}, {}, {}, {}
        trees = [_cr_ast.parse(text) for text in sources]
        for tree in trees:
            for node in tree.body:
                for target, value in self._assigned(node):
                    if isinstance(target, _cr_ast.Name):
                        self.constants[target.id] = value
        for node in (n for tree in trees for n in _cr_ast.walk(tree)):
            if isinstance(node, (_cr_ast.FunctionDef, _cr_ast.AsyncFunctionDef)):
                self.functions.setdefault(node.name, []).append(node)
                self.home.update({id(x): node for x in _cr_ast.walk(node)})
            elif isinstance(node, _cr_ast.ClassDef):
                self.classes[node.name] = node
            elif isinstance(node, _cr_ast.Dict):
                for key, value in zip(node.keys, node.values):
                    self._bind(key, value)
            else:
                for target, value in self._assigned(node):
                    if isinstance(target, _cr_ast.Subscript):
                        self._bind(target.slice, value)

    @staticmethod
    def _assigned(node):
        """``(target, value)`` of each assignment a statement makes, tuples paired."""
        if not isinstance(node, (_cr_ast.Assign, _cr_ast.AnnAssign, _cr_ast.NamedExpr)) or node.value is None:
            return
        for target in node.targets if isinstance(node, _cr_ast.Assign) else [node.target]:
            if isinstance(target, _cr_ast.Tuple) and isinstance(node.value, _cr_ast.Tuple):
                yield from zip(target.elts, node.value.elts)
            else:
                yield target, node.value

    def _bind(self, key, value):
        for word in self._words(key):
            self.bound.setdefault(word, []).append(value)

    def _words(self, node, depth=0):
        """The strings an expression of constants holds: a dict's are its values'."""
        if isinstance(node, _cr_ast.Constant):
            return {node.value} if isinstance(node.value, str) else set()
        name = getattr(node, "id", getattr(node, "attr", None))
        if name is not None:
            return self._words(self.constants[name], depth + 1) if name in self.constants and depth < 4 else set()
        if isinstance(node, _cr_ast.Call):
            parts = [node.func.value] if isinstance(node.func, _cr_ast.Attribute) else node.args
        else:
            parts = getattr(node, "values", None) or getattr(node, "elts", ())
        return set().union(*(self._words(part, depth) for part in parts))

    def _member(self, cls, name):
        own = next((n for n in cls.body if isinstance(n, _cr_ast.FunctionDef) and n.name == name), None)
        bases = (self.classes.get(getattr(b, "id", "")) for b in cls.bases)
        return own or next((m for b in bases if b and (m := self._member(b, name))), None)

    def _returned(self, fn, cls, seen):
        return set().union(*(self._keys(n.value, fn, cls, seen) for n in _cr_ast.walk(fn)
                             if isinstance(n, _cr_ast.Return) and n.value is not None and self.home[id(n)] is fn))

    def _payload(self, key, seen):
        """The names of the mapping the coordinator stores under ``key``."""
        return set().union(*(self._keys(v, self.home.get(id(v)), None, seen)
                             for word in self._words(key) for v in self.bound.get(word, ())))

    def _keys(self, node, fn, cls, seen):
        """The top-level keys of the mapping an expression yields; nothing for one it cannot read, so the
        card's name is then reported rather than passed."""
        if (id(node), cls) in seen:
            return set()
        seen = seen | {(id(node), cls)}
        go = lambda *parts: set().union(*(self._keys(p, fn, cls, seen) for p in parts))  # noqa: E731
        if isinstance(node, _cr_ast.Dict):
            return set().union(*(go(v) if k is None else self._words(k) for k, v in zip(node.keys, node.values)))
        if isinstance(node, _cr_ast.DictComp):
            return self._words(node.generators[0].iter)
        if isinstance(node, _cr_ast.IfExp):
            return go(node.body, node.orelse)
        if isinstance(node, _cr_ast.BoolOp):
            return go(*node.values)
        if isinstance(node, _cr_ast.NamedExpr):
            return go(node.value)
        if isinstance(node, _cr_ast.Subscript):
            return self._payload(node.slice, seen)
        if isinstance(node, _cr_ast.Name) and fn is not None:
            out = set()
            for target, value in (pair for n in _cr_ast.walk(fn) for pair in self._assigned(n)):
                if getattr(target, "id", None) == node.id:
                    out |= go(value)
                elif isinstance(target, _cr_ast.Subscript) and getattr(target.value, "id", None) == node.id:
                    out |= self._words(target.slice)
            return out
        if isinstance(node, _cr_ast.Attribute) and cls and getattr(getattr(node.value, "func", None), "id", "") == "super":
            bases = [self.classes[b.id] for b in cls.bases if getattr(b, "id", "") in self.classes]
            return set().union(*(self._returned(m, b, seen) for b in bases if (m := self._member(b, node.attr))))
        if not isinstance(node, _cr_ast.Call):
            return set()
        name = getattr(node.func, "id", getattr(node.func, "attr", ""))
        if name == "get" and node.args:
            return self._payload(node.args[0], seen)
        if name == "dict":
            return {k.arg for k in node.keywords if k.arg} | go(*node.args)
        own = cls and getattr(getattr(node.func, "value", None), "id", "") == "self" and self._member(cls, name)
        named = [own] if own else self.functions.get(name, [])
        if len(named) != 1:
            return set()
        passed = {a.arg for a in named[0].args.args}
        whole = any(isinstance(x, _cr_ast.Name) and x.id in passed for r in _cr_ast.walk(named[0])
                    if isinstance(r, _cr_ast.Return) and r.value is not None for x in _cr_ast.walk(r.value))
        return self._returned(named[0], cls if own else None, seen) | (go(*node.args) if whole else set())

    def of(self, name):
        member = self._member(self.classes[name], "extra_state_attributes")
        return self._returned(member, self.classes[name], frozenset()) if member else set()


def _cp_field_problems(card, plan_names):
    """Each limit and step the card types against the settings page's field and the service forms'."""
    out, fields = [], {}
    for tag in _cp_re.finditer(r'<input\b[^>]*?type="(?:range|number)"[^>]*', card.src):
        here = f"card:{card.src.count(chr(10), 0, tag.start()) + 1}"
        typed = dict(_cp_re.findall(r'\b(class|min|max|step)="([^"]*)"', tag[0]))
        cls = typed.get("class", "").split(" ")[-1]
        if cls not in _CP_SETTING:
            out.append(f"{here} a number field of no known setting: {cls!r}")
            continue
        got = {}
        for part in ("min", "max", "step"):
            text = typed.get(part)
            source = _CP_READ_BOUND.get((cls, part))
            if source:
                if source not in plan_names or f'attr("{source}"' not in card.src or "${" not in str(text):
                    out.append(f"{here} {cls} {part}={text!r} is not read from {source}")
                continue
            name = text and _cp_re.sub(r"^\$\{(\w+)\}$", r"\1", text)
            try:
                got[part] = None if text is None else "any" if text == "any" else card.numbers.get(name) or float(name)
            except ValueError:
                out.append(f"{here} {cls} {part}={text!r} cannot be placed")
        fields[cls] = got
        setting = _CP_SETTING[cls]
        if setting == "liters":  # no settings field: the smallest and next amount are ones a burn slot may hold
            stamps = [datetime(2026, 1, 1, h, tzinfo=timezone.utc) for h in (0, 1)]
            slot = {"start": stamps[0].isoformat(), "end": stamps[1].isoformat()}
            if [_cp_wood._wood_slots_error([{**slot, "liters": n}], stamps) for n in
                    (got["min"], got["min"] + got["step"])] != [None, None] or got["max"] is not None:
                out.append(f"{here} {cls} {got} offers an amount the program refuses, or a limit it does not have")
            continue
        rows = [r.widget.config for r in _or_cf._OPTION_FIELDS if r.key == setting and "min" in getattr(r.widget, "config", {})]
        rows += [f[k]["selector"]["number"] for f in _or_forms.values() for k in f if _OR_ALIAS.get(k, k) == setting]
        for held in {(h["min"], h["max"]) for h in rows}:
            out += [f"{here} {cls} {part} is {got[part]:g}, the program's {setting} has {limit:g}"
                    for part, limit in zip(("min", "max"), held) if part in got and got[part] != limit]
        steps = {h["step"] for h in rows} - {"any"}
        ratios = [step / got["step"] for step in steps] if got["step"] != "any" else []
        if any(abs(r - round(r)) > 1e-6 or r < 1 - 1e-6 for r in ratios):
            out.append(f"{here} {cls} step {got['step']:g} skips values the program's {setting} step {sorted(steps)} offers")
        elif any(r > 1 + 1e-6 for r in ratios) != (cls in _CP_FINER):
            out.append(f"{here} {cls} step {got['step']} against {sorted(steps)}: a finer step is declared in _CP_FINER, and only one")
    out += [f"card: no field {cls}, which _CP_SETTING names" for cls in _CP_SETTING if cls not in fields]
    for paren in card.calls("clampNum"):
        if card.tok[paren - 2] == "=" and card.tok[paren - 7:paren - 3] == ["draft", "(", ")", "."]:
            slider = fields.get(_CP_DRAFT.get(card.tok[paren - 3]), {})
            bounds = [card.literal(*span) for span in card.args(paren)[1:]]
            if bounds != [slider.get("min"), slider.get("max")]:
                out.append(f"card:{card.line[paren]} {card.tok[paren - 3]} is held to {bounds}, its slider to {slider}")
    return out


def _cp_fallbacks(card, reads):
    """Each ``(name, line, value)`` the card types in place of an attribute that is absent."""
    tok, typed = card.tok, []
    for paren in (p for name in ("attr", "attrRaw") for p in card.calls(name) if tok[p - 2] == "."):
        args = card.args(paren)
        if tok[args[0][0]][0] != '"':
            continue  # attr's own call of attrRaw
        name, start = tok[args[0][0]][1:-1], paren - 1
        typed += [(name, span) for span in args[1:]]
        typed += [(name, span) for span in _cp_operands(card, card.close[paren] + 1)]
        while tok[start - 1] == ".":
            start -= 2
        if tok[start - 1] == "=":  # const v = plan.attr(..); return v === null ? <typed> : v
            var = tok[start - 2]
            typed += [(name, (i + 4, card.end(i + 4) if ":" not in tok[i + 4:i + 8] else tok.index(":", i + 4)))
                      for i in range(start, card.close[card.outer[start]])
                      if tok[i:i + 4] == [var, "===", "null", "?"] and tok[tok.index(":", i) + 1] == var]
    for name, _line, after in reads.found:
        while tok[after] == ")" and tok[card.open[after] - 1] in ("num", "Number", "readNumber", "String"):
            after += 1
        typed += [(name, span) for span in _cp_operands(card, after)]
    out = []
    for name, (a, b) in typed:
        try:
            value = card.literal(a, b)
        except KeyError:
            if not (b - a == 1 or tok[a] in ("this", "(", "inputAssigned")):
                out.append((name, card.line[a], " ".join(tok[a:b])))
            elif b - a == 1:
                out.append((name, card.line[a], tok[a]))
            continue
        if value not in (None, 0.0):
            out.append((name, card.line[a], value))
    return sorted(set(out), key=str)


def _cp_operands(card, i):
    """The spans of a chain ``|| a || b`` or ``?? a`` that starts at token ``i``."""
    out = []
    while card.tok[i] in ("||", "??"):
        a = i = i + 1
        while card.tok[i] not in ("||", "??", ")", "]", "}", ",", ";", "?", ":"):
            i = card.close.get(i, i) + 1
        out.append((a, i))
    return out


def _cp_fallback_problems(card, reads):
    options = {r.key: r.default for r in _or_cf._OPTION_FIELDS}
    held = {**options, **_CP_DEFAULT, **_CP_HA_DEFAULT}
    return [f"card:{line} {name} falls back to {value!r}, the program's is {held.get(name, 'not known here')!r}"
            for name, line, value in _cp_fallbacks(card, reads) if name not in held or held[name] != value]


def _cp_name_problems(card, reads, published, plan_names):
    """Each attribute name the card reads against what is published; ``attr`` and ``attrRaw`` read the plan sensor."""
    out = [f"card:{line} {why}" for line, why in reads.lost]
    of_plan = {tok[1:-1] for name in ("attr", "attrRaw") for p in card.calls(name) if card.tok[p - 2] == "."
               for tok in [card.tok[p + 1]] if tok[0] == '"'}
    for name, line, _after in reads.found:
        known = plan_names if name in of_plan and _cp_re.search(
            rf'\.attr(?:Raw)?\(\s*"{name}"', "\n".join(card.src.split("\n")[line - 1:line + 1])) else published | _CP_HA
        if name not in known and name not in _CP_UNPUBLISHED:
            out.append(f"card:{line} reads {name}, which {'the plan sensor does not publish' if known is plan_names else 'no entity publishes'}")
    names = {name for name, _line, _after in reads.found}
    out += [f"_CP_UNPUBLISHED {n}: it is published now, drop the entry" for n in _CP_UNPUBLISHED
            if n in (plan_names if n in of_plan else published)]
    return out + [f"{table} {n}: the card reads no such name" for table, held in
                  (("_CP_UNPUBLISHED", _CP_UNPUBLISHED), ("_CP_HA", _CP_HA)) for n in held if n not in names]


_cp_python = _CpPublished([f.read_text(encoding="utf-8") for f in sorted(_CR_PKG.rglob("*.py"))])
_cp_by_entity = {n: _cp_python.of(n) for n in _cp_python.classes}
_cp_published, _cp_plan = set().union(*_cp_by_entity.values()), _cp_by_entity["_PlanSensorBase"]
_cp_src = (_CR_PKG / "www" / "heatpump-optimizer-card.js").read_text(encoding="utf-8")


def _cp_problems(src, published=_cp_published, plan_names=_cp_plan):
    card = _CpCard(src)
    reads = _CpReads(card)
    return (_cp_field_problems(card, plan_names), _cp_fallback_problems(card, reads),
            _cp_name_problems(card, reads, published, plan_names))


def _cp_planted(old, new, kind, *words):
    """Whether a planted problem of ``kind`` (0 field, 1 fallback, 2 name) is named with its line and ``words``."""
    if old not in _cp_src:
        return False
    line = _cp_src.count("\n", 0, _cp_src.index(old)) + 1
    before, after = _cp_live, _cp_problems(_cp_src.replace(old, new, 1))
    fresh = [p for p in after[kind] if p not in before[kind]]
    return any(p.startswith(f"card:{line} ") and all(w in p for w in words) for p in fresh)


_cp_live = _cp_problems(_cp_src)
R.check("R13: every slider and number field of the card has the limits of the settings page and the service forms, "
        "and a step that reaches each value they offer", _cp_live[0] == [], f"{_cp_live[0]}")
R.check("R13: every value the card types for an absent attribute is the program's own default", _cp_live[1] == [], f"{_cp_live[1]}")
R.check("R13: every attribute name the card reads is published, or is declared with its reason and owner",
        _cp_live[2] == [], f"{_cp_live[2]}")
_cp_listed = _CpReads(_CpCard(_cp_src))
R.check("R13: the listers found the card's reads and typed fallbacks, so an empty list above is not an empty search",
        len({n for n, _l, _a in _cp_listed.found}) >= 70 and len(_cp_fallbacks(_cp_listed.card, _cp_listed)) >= 9,
        f"{len({n for n, _l, _a in _cp_listed.found})} {_cp_fallbacks(_cp_listed.card, _cp_listed)}")
_CP_TEMP = 'class="wi-temp" min="16" max="26" step="0.1"'
_cp_plants = {
    "null control: an equal value spelled another way": _cp_problems(_cp_src.replace(_CP_TEMP, _CP_TEMP.replace('"26"', '"26.0"'), 1)) == _cp_live,
    "a wrong limit": _cp_planted(_CP_TEMP, _CP_TEMP.replace("26", "24"), 0, "wi-temp max is 24", "has 26"),
    "a coarse step": _cp_planted('max="1" step="0.01"', 'max="1" step="0.1"', 0, "wi-quiet-frac step 0.1 skips"),
    "an undeclared step": _cp_planted('sp-setpoint" type="number" min="0" max="30"\n            step="any"',
                                      'sp-setpoint" type="number" min="0" max="30" step="0.1"\n', 0, "sp-setpoint step 0.1"),
    "a field of no known setting": _cp_planted(_CP_TEMP, _CP_TEMP.replace("wi-temp", "wi-new"), 0, "wi-new"),
    "a wrong clamp": _cp_planted("clampNum(to, 16, 26)", "clampNum(to, 16, 24)", 0, "comfort is held to [16.0, 24.0]"),
    "a wrong fallback": _cp_planted('"day_start_hour", 7', '"day_start_hour", 6', 1, "falls back to 6.0", "is 7"),
    "a wrong named fallback": _cp_planted('"dhw_min_temperature", DHW_MIN_FALLBACK', '"dhw_min_temperature", DHW_MIN_FLOOR', 1, "35.0", "45.0"),
    "an unknown attribute": _cp_planted('attrRaw("why_now"', 'attrRaw("why_later"', 2, "reads why_later"),
    "an unknown name off another entity": _cp_planted("attrs.drift_alarm", "attrs.drift_alert", 2, "reads drift_alert"),
    "a name it cannot compute": _cp_planted("attrs.drift_alarm", "attrs[suffix]", 2, "a computed attribute name"),
    "a declared name once published": any("zones: it is published now" in p for p in _cp_problems(
        _cp_src, plan_names=_cp_plan | {"zones"})[2]),
}
R.check("R13: null control passes, and each planted disagreement is reported with its line", all(_cp_plants.values()),
        f"{[k for k, v in _cp_plants.items() if not v]}")

# The card shows the published fraction, so it is the one a silent row runs at:
# a stored 0.4 plans at 0.6, whatever wrote it (D7-s3-03).
from types import SimpleNamespace as _HfNs  # noqa: E402
from heatpump_optimizer import climate as _hf_climate, sensor as _hf_sensor, silent_mode as _hf_silent  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _HfConfig  # noqa: E402


def _hf_published(fraction, spec="22:00-06:00"):
    return _hf_sensor._quiet_windows_attributes(_HfNs(
        configured_quiet_windows=lambda: {"quiet_silent_windows_spec": spec},
        effective_config=_HfConfig.from_mapping({"silent_mode_power_fraction": fraction})), {})


_hf_read = {f: _hf_published(f)["silent_mode_power_fraction"] for f in (0.0, 0.4, 0.6, 0.8, 1.0, "unreadable")}
R.check(
    "D7-s3-03: the plan sensor publishes the silent fraction the integration runs at, not a lower stored one",
    _hf_read == {0.0: 0.6, 0.4: 0.6, 0.6: 0.6, 0.8: 0.8, 1.0: 1.0, "unreadable": None}
    and all(_hf_silent.ceiling_kw(f, 5.0) == p * 5.0 for f, p in _hf_read.items() if p is not None)
    and _hf_published(0.4, "") == {},
    f"{_hf_read}",
)


def _ca_attributes(data):
    """The climate entity's attributes over one published payload."""
    entity = object.__new__(_hf_climate.HeatPumpOptimizerClimate)
    entity.coordinator = _HfNs(data=data, effective_config=_HfConfig.from_mapping({}), thermal_params=None)
    return entity.extra_state_attributes


_ca_flags = {"dhw_temperature": True, "slab_temperature": False}
_ca_full = _ca_attributes({
    "current_price": 1.5, "optimization_status": "optimal", "dhw_enabled": True, "dhw_temperature": 48.0,
    "slab_temperature": 24.0, "reading_ok": _ca_flags, "predictive_info": {"pre_heat_urgency": 0.3},
})
_ca_bare = _ca_attributes({"current_action": {}})
R.check(
    "D7-s1-07: the climate attributes copy the payload, show a temperature only where one was measured, "
    "and read an absent flag as off",
    [_ca_full[k] for k in ("current_price", "optimization_status", "dhw_enabled", "dhw_temperature",
                           "slab_temperature", "pre_heat_urgency", "wind_anticipation_factor", "two_zone_enabled")]
    == [1.5, "optimal", True, 48.0, None, 0.3, None, False]
    and _ca_bare["dhw_enabled"] is False and _ca_bare["dhw_heating_cost"] == 0.0 and _ca_bare["current_price"] is None
    and "pre_heat_urgency" not in _ca_bare and _ca_attributes(None) == {},
    f"{_ca_full}",
)

import json as _tk_json  # noqa: E402
from pathlib import Path as _TkPath  # noqa: E402
# simulate_plan, one row per error answer async_simulate can give: each is
# refused with a key every shipped catalogue holds, so no answer carrying an
# error reaches the card, whose result branch would show it raw (#3798). The
# empty-text row is a solve failure whose exception has no message.
_TK_SIM_ROWS = (
    ({"error": "invalid_windows: ab", "error_reason": "invalid_time", "error_token": "ab"},
     ("windows_invalid_time", {"token": "ab"})),
    ({"error": "no_plan"}, ("simulate_plan_no_plan", _tk_ids)),
    ({"error": "no_prices"}, ("simulate_plan_no_prices", _tk_ids)),
    ({"error": "invalid_wood_slots"}, ("simulate_plan_invalid_wood_slots", _tk_ids)),
    ({"error": "wood_fuel_not_ready"}, ("simulate_plan_wood_fuel_not_ready", _tk_ids)),
    ({"error": "solver blew up: tk-planted"}, ("simulate_plan_failed", _tk_ids)),
    ({"error": ""}, ("simulate_plan_failed", _tk_ids)),
)
# Every catalogue the translations directory ships, never a list kept here.
_tk_catalogues = {
    _tk_p.stem: _tk_json.loads(_tk_p.read_text(encoding="utf-8"))["exceptions"]
    for _tk_p in sorted((_TkPath(_tk_services.__file__).parent / "translations").glob("*.json"))
}
R.check("simulate_plan rows read every shipped catalogue", len(_tk_catalogues) >= 6,
        ",".join(_tk_catalogues))
for _tk_answer, _tk_want in _TK_SIM_ROWS + (({"cost_delta": 1.5}, None),):
    async def _tk_sim(overrides, steady=False, _a=_tk_answer):
        return {**_a, "rate_limited": False}
    _tk_coord.async_simulate = _tk_sim
    try:
        _tk_got = _tk_refusal("simulate_plan", {})
    finally:
        del _tk_coord.async_simulate
    if _tk_want is None:  # null control: an accepted answer is returned as it came
        _tk_ok = _tk_got == ("returned", {"results": {_tk_entry.entry_id: {
            "cost_delta": 1.5, "rate_limited": False}}})
    else:
        _tk_ok = _tk_got == _tk_want and all(_tk_want[0] in _c for _c in _tk_catalogues.values())
    R.check(
        f"simulate_plan answers {_tk_answer!r} as {_tk_want and _tk_want[0]!r}, a key every shipped "
        "catalogue translates, never an answer the card would show raw (#3798)",
        _tk_ok, f"got {_tk_got!r} want {_tk_want!r}",
    )

R.section("R11-MUTPIN-name-match: the name matcher's guards and bounds")
# Each guard and bound of name_match.py read at the input that separates it
# from its mutant. A call that raises is reported as a value, so a broken
# guard fails its check rather than crashing the script.
from heatpump_optimizer import name_match as _nmp  # noqa: E402
from heatpump_optimizer.const import CONF_OUTDOOR_TEMP_ENTITY as _NMP_OUTDOOR  # noqa: E402


def _nmp_call(fn, *args, **kwargs):
    """``fn``'s value, or the exception it raised, as a comparable value."""
    try:
        return fn(*args, **kwargs)
    except Exception as exc:  # noqa: BLE001 -- the check names what was raised
        return f"raised {type(exc).__name__}"


def _nmp_record(entity_id, name, device_class="temperature"):
    """A Celsius sensor record shaped like the registry entries the matcher reads."""
    return _fl_dp.EntityRecord(
        "some_brand_heatpump", entity_id.split(".", 1)[-1], entity_id, name, None,
        device_class, "°C", "measurement",
    )


R.check(
    "a phrase with no words scores nothing against any name, and refuses no name",
    _nmp_call(_nmp.score_name, "outdoor temperature", "--") == 0.0
    and _nmp_call(_nmp.score_name, "outdoor temperature", "") == 0.0
    and _nmp_call(_nmp.score_name, "", "outdoor temperature") == 0.0,
    f"words={_nmp_call(_nmp.score_name, 'outdoor temperature', '--')!r} "
    f"empty={_nmp_call(_nmp.score_name, 'outdoor temperature', '')!r}",
)
# Two records are enough to read a device prefix from: their shared leading
# run of words. One record has nothing to share it with.
_nmp_pair = [
    _nmp_record("sensor.rotenso_windmi_outlet_water_temperature_t1", "Outlet water temperature (T1)"),
    _nmp_record("sensor.rotenso_windmi_outdoor_temperature_t4", "Outdoor temperature (T4)"),
]
R.check(
    "two records' shared leading words are the device name; one record has none",
    _nmp_call(_nmp._device_words, _nmp_pair) == ("rotenso", "windmi")
    and _nmp_call(_nmp._device_words, _nmp_pair[:1]) == (),
    f"pair={_nmp_call(_nmp._device_words, _nmp_pair)!r} "
    f"one={_nmp_call(_nmp._device_words, _nmp_pair[:1])!r}",
)
# An entity id that is the whole of another's leading run: the prefix stops
# at the shorter one's end, wherever in the pool the shorter one sits.
_nmp_nested = [
    _nmp_record("sensor.pump_outdoor_temperature", "Outdoor temperature"),
    _nmp_record("sensor.pump", "Pump"),
]
R.check(
    "an entity id that is another's leading words bounds the device prefix",
    _nmp_call(_nmp._device_words, _nmp_nested) == ("pump",)
    and _nmp_call(_nmp._device_words, _nmp_nested[::-1]) == ("pump",),
    f"long-first={_nmp_call(_nmp._device_words, _nmp_nested)!r} "
    f"short-first={_nmp_call(_nmp._device_words, _nmp_nested[::-1])!r}",
)
R.check(
    "the device's own words are stripped from a name that starts with them, and "
    "only from that one",
    _nmp._names(_nmp_pair[0], ("rotenso", "windmi"))
    == ("outlet water temperature t 1", "outlet water temperature t 1")
    and _nmp._names(_nmp_pair[0], ())
    == ("rotenso windmi outlet water temperature t 1", "outlet water temperature t 1"),
    f"{_nmp._names(_nmp_pair[0], ('rotenso', 'windmi'))!r}",
)
# The role's device class is part of the hard filter: a Celsius sensor named
# exactly like the outdoor probe, but published with no temperature device
# class, is not a candidate -- and the same record with the class is one.
_nmp_classless = [_nmp_record("sensor.cabin_outdoor_temperature", "Outdoor temperature", None)]
_nmp_classed = [_nmp_classless[0]._replace(device_class="temperature")]
R.check(
    "a role's device class refuses a candidate that lacks it, name and unit notwithstanding",
    _nmp.matches(_nmp_classless) == []
    and [hit.role for hit in _nmp.matches(_nmp_classed)] == [_NMP_OUTDOOR],
    f"classless={_nmp.matches(_nmp_classless)} classed={_nmp.matches(_nmp_classed)}",
)
# The decision rule's two bounds are inclusive: a best score exactly on the
# threshold, and a lead exactly the margin, each suggest. The scores are
# dyadic, so the subtraction is exact and the boundary is the boundary.
_nmp_on_threshold = _nmp.matches(
    _nmp_classed, threshold=0.5, margin=0.25, name_score=lambda name, phrase: 0.5)
_nmp_lead = [
    _nmp_record("sensor.pump_alpha", "Alpha"),
    _nmp_record("sensor.pump_beta", "Beta"),
]
_nmp_on_margin = _nmp.matches(
    _nmp_lead, threshold=0.5, margin=0.25,
    name_score=lambda name, phrase: 0.75 if "alpha" in name else 0.5)
R.check(
    "a best score exactly on the threshold suggests",
    [(hit.entity_id, hit.score, hit.runner_up) for hit in _nmp_on_threshold]
    == [("sensor.cabin_outdoor_temperature", 0.5, 0.0)],
    f"{_nmp_on_threshold}",
)
R.check(
    "a lead over the runner-up exactly the margin suggests",
    [(hit.entity_id, hit.score, hit.runner_up) for hit in _nmp_on_margin]
    == [("sensor.pump_alpha", 0.75, 0.5)],
    f"{_nmp_on_margin}",
)


R.section("R11-MUTPIN-repairs: the DHW set-point Fix with no value to write")
# `DhwSetpointRepairFlow.async_step_confirm` writes only when the notice names
# its entity AND carries a value (or the degC target an older notice holds).
# A notice naming its entity with neither, or both None, writes nothing and
# still closes the flow, rather than raising on `float(None)` with the notice
# left open. The writing row is the check's null control: the same entity
# with a value is written once, so an empty call list is the guard's reading.
import asyncio as _rp_aio  # noqa: E402

from heatpump_optimizer import repairs as _rp_repairs  # noqa: E402


def _rp_confirm(data):
    """(service calls, flow result or the exception it raised) for one notice."""
    flow = _rp_repairs.DhwSetpointRepairFlow()
    flow.hass = FakeHass({"number.dhw_sp": FakeState("50", unit="\u00b0C")})
    flow.data = data
    try:
        result = _rp_aio.run(flow.async_step_confirm({}))
    except Exception as exc:  # noqa: BLE001 -- the failure is the reading
        result = f"{type(exc).__name__}: {exc}"
    return flow.hass.services.calls, result


_rp_novalue = [_rp_confirm({"entity_id": "number.dhw_sp"}),
               _rp_confirm({"entity_id": "number.dhw_sp", "target": None, "value": None})]
_rp_written = _rp_confirm({"entity_id": "number.dhw_sp", "target": 55.0, "value": 55.0})
R.check(
    "a DHW set-point Fix naming its entity but no value writes nothing and still closes the flow",
    all(calls == [] and isinstance(res, dict) and res.get("type") == "create_entry"
        for calls, res in _rp_novalue)
    and _rp_written[0] == [("number", "set_value", {"entity_id": "number.dhw_sp", "value": 55})]
    and _rp_written[1].get("type") == "create_entry",
    f"no value: {_rp_novalue!r}; with a value: {_rp_written!r}",
)


# ---------------------------------------------------------------------------
# R11-SEAM-product-text: the layout catalog's emitter names, and the buffer
# named by its modelled role. Two layouts name a circuit by its emitter: the
# radiators behind the valve, the slab around it. The model feeds every
# combination of answers that way (R12-OWNER-EMITTER-CONDUCTANCE), so no
# answer changes the catalog.
# ---------------------------------------------------------------------------
R.section("R11-SEAM-product-text: layout and buffer text name what is configured")

from heatpump_optimizer import const as _pt_const  # noqa: E402
from heatpump_optimizer import topology as _pt_topo  # noqa: E402

# Zones x upper answer x lower answer, each an emitter, not given, or invalid.
_pt_answers = (*_pt_topo.EMITTERS, None, "steam")
_pt_cases = [(two, up, lo) for two in (False, True) for up in _pt_answers for lo in _pt_answers]

_pt_languages = ("en", "sv", "de", "fi", "nb", "da")


def _pt_catalog(two, up, lo, language):
    cfg = {"two_zone_mode": "on" if two else "off", "mixing_valve_mode": "manual"}
    if up is not None:
        cfg[_pt_const.CONF_UPPER_EMITTER] = up
    if lo is not None:
        cfg[_pt_const.CONF_LOWER_EMITTER] = lo
    return _pt_topo.describe_setup(cfg, language)["catalog"]


_pt_rows = {
    (two, up, lo, lang): _pt_catalog(two, up, lo, lang)
    for (two, up, lo) in _pt_cases for lang in _pt_languages
}
# Every catalog field outside English reads the language's own text: a
# missing table entry falls back to English, which this check refuses.
_pt_english = [
    (k, e["key"], f) for k, cat in _pt_rows.items() if k[3] != "en"
    for e, en in zip(cat, _pt_rows[(*k[:3], "en")])
    for f in ("label", "description", "requirement") if e[f] == en[f]
]
R.check("layout catalog: every language's label, description and requirement is translated",
        not _pt_english, str(_pt_english[:4]))



def _pt_words(catalog):
    """Everything a layout is offered with but the feeds of the two that lead a slab around the valve."""
    return [{f: v for f, v in e.items() if f != "edges" or e["key"] not in ("valve_upper_direct_slab", "slab_shunt")} for e in catalog]


_pt_moved = [k for k, cat in _pt_rows.items() if _pt_words(cat) != _pt_words(_pt_catalog(k[0], None, None, k[3]))]
R.check(f"layout catalog: emitter answers change nothing but which floor is fed around the valve ({len(_pt_rows)} rows)",
        len(_pt_rows) == 192 and not _pt_moved, str(_pt_moved[:4]))


# The buffer: a buffer the model does not run as a store is the system's
# water (the card's box, R11 D12 G6). Its probe's slot and the config flow's
# summary heading say so. A store keeps "Buffer tank", or "Heat pump tank"
# beside a modelled wood store. The matrix: store or not x valve or not x one
# or two modelled tanks x language.
_pt_buf_want = {
    "en": ("System water temperature", "Buffer tank temperature", "System water",
           "Buffer tank", "Heat pump tank"),
    "sv": ("Systemvattnets temperatur", "Buffertankens temperatur", "Systemvatten",
           "Buffertank", "Värmepumpstank"),
    "de": ("Systemwassertemperatur", "Pufferspeichertemperatur", "Systemwasser",
           "Pufferspeicher", "Wärmepumpenspeicher"),
}
_pt_buf_bad = []
_pt_buf_n = 0
_pt_stores = set()
for _pt_vol in (20.0, 750.0):
    for _pt_valve in ("none", "manual"):
        for _pt_lang, _pt_w in _pt_buf_want.items():
            _pt_d = _pt_topo.describe_setup(
                {"buffer_tank_volume": _pt_vol, "mixing_valve_mode": _pt_valve}, _pt_lang)
            _pt_store = _pt_d["buffer"]["is_store"]
            _pt_stores.add((_pt_valve, _pt_store))
            _pt_slot = [s["label"] for s in _pt_d["slots"]
                        if s["key"] == _pt_const.CONF_BUFFER_TANK_TEMP_ENTITY]
            if _pt_slot != [_pt_w[0] if not _pt_store else _pt_w[1]]:
                _pt_buf_bad.append(("slot", _pt_vol, _pt_valve, _pt_lang, _pt_slot))
            for _pt_two in (False, True):
                _pt_buf_n += 1
                _pt_text = _pt_topo.render_text_summary({**_pt_d, "two_tank_modelled": _pt_two})
                _pt_head = _pt_w[2] if not _pt_store else _pt_w[4 if _pt_two else 3]
                if f"\n{_pt_head}: {_pt_vol:.0f} L" not in _pt_text:
                    _pt_buf_bad.append(("summary", _pt_vol, _pt_valve, _pt_lang, _pt_two))
R.check(
    f"buffer: the slot and the summary heading name the buffer by its modelled role "
    f"({_pt_buf_n} rows, both store answers reached)",
    _pt_buf_n == 24 and not _pt_buf_bad and {st for _, st in _pt_stores} == {False, True},
    f"{_pt_buf_bad[:4]} stores={sorted(_pt_stores)}",
)

# Every published row naming a slot names it as the setup diagram does: the
# sensor advisor's candidates and the gap ranking's rows carry a label the
# card shows (R11-D12-BUFFER-LABEL-P2). The census drives each publisher over
# buffer size x valve x zones x lower emitter answer x language. A slot the
# diagram does not draw (one zone's floor-loop return) keeps its _SLOTS title.
# Preconditions: every row reached both role-named probes in both answers, so
# a publisher that stops offering one refuses here. The functions reading a
# title out of _SLOTS are the ones this census drives (rank_sensor_advisor
# through _slot_labels), so a new reader refuses here too.
import ast as _pt_ast  # noqa: E402
_pt_title_readers = sorted(
    _f.name for _f in _pt_ast.walk(_pt_ast.parse(open(_pt_topo.__file__, encoding="utf-8").read()))
    if isinstance(_f, _pt_ast.FunctionDef) and any(
        isinstance(_c, _pt_ast.comprehension) and getattr(_c.iter, "id", None) == "_SLOTS"
        and isinstance(_c.target, _pt_ast.Tuple) and not _c.target.elts[2].id.startswith("_")
        for _c in _pt_ast.walk(_f)))
R.check("slot names: the functions reading a slot title from _SLOTS are the census's",
        _pt_title_readers == ["_slot_labels", "describe_setup", "rank_sensor_gaps"],
        str(_pt_title_readers))
_pt_role_keys = (_pt_const.CONF_BUFFER_TANK_TEMP_ENTITY, _pt_const.CONF_FLOOR_RETURN_TEMP_ENTITY)
_pt_loop_want = {
    "en": ("Floor loop return", "Radiator loop return"),
    "sv": ("Golvslingans retur", "Radiatorkretsens retur"),
    "de": ("Fußbodenkreis-Rücklauf", "Heizkörperkreis-Rücklauf"),
}
_pt_pub_bad, _pt_pub_n, _pt_pub_seen = [], 0, set()
for _pt_vol in (20.0, 750.0):
    for _pt_valve in ("none", "manual"):
        for _pt_two in ("off", "on"):
            for _pt_lo in (None, "floor", "radiators"):
                for _pt_lang, _pt_w in _pt_buf_want.items():
                    _pt_cfg = {"buffer_tank_volume": _pt_vol, "mixing_valve_mode": _pt_valve,
                               _pt_const.CONF_TWO_ZONE_MODE: _pt_two}
                    if _pt_lo is not None:
                        _pt_cfg[_pt_const.CONF_LOWER_EMITTER] = _pt_lo
                    _pt_d = _pt_topo.describe_setup(_pt_cfg, _pt_lang)
                    _pt_store = _pt_d["buffer"]["is_store"]
                    _pt_radiator = _pt_two == "on" and _pt_lo == "radiators"
                    _pt_want = {k: _pt_topo._tr(lab, _pt_lang) for k, _p, lab, _dm, _c in _pt_topo._SLOTS}
                    _pt_want.update({s["key"]: s["label"] for s in _pt_d["slots"]})
                    _pt_rows = [("advisor", r) for r in
                                _pt_topo.rank_sensor_advisor(_pt_cfg, language=_pt_lang)["candidates"]]
                    _pt_rows += [("gaps", r) for r in _pt_d["sensor_gaps"]]
                    _pt_pub_n += 1
                    for _pt_src, _pt_r in _pt_rows:
                        if _pt_r["label"] != _pt_want.get(_pt_r["key"], _pt_r["key"]):
                            _pt_pub_bad.append((_pt_src, _pt_r["key"], _pt_r["label"], _pt_vol,
                                                _pt_valve, _pt_two, _pt_lo, _pt_lang))
                        if _pt_r["key"] == _pt_role_keys[0]:
                            _pt_pub_seen.add(("buffer", _pt_store, _pt_r["label"]
                                              == _pt_w[0 if not _pt_store else 1]))
                        if _pt_r["key"] == _pt_role_keys[1]:
                            _pt_pub_seen.add(("loop", _pt_radiator, _pt_r["label"]
                                              == _pt_loop_want[_pt_lang][_pt_radiator]))
R.check(
    f"slot names: the advisor and gap rows name each slot as the diagram does ({_pt_pub_n} rows)",
    _pt_pub_n == 72 and not _pt_pub_bad
    and _pt_pub_seen == {("buffer", False, True), ("buffer", True, True),
                         ("loop", False, True), ("loop", True, True)},
    f"{_pt_pub_bad[:4]} seen={sorted(_pt_pub_seen)}",
)


R.section("Setup text in every language over the D12 setup rows (R11-OWNER-LANGUAGES)")

from heatpump_optimizer import topology as _d12_topo  # noqa: E402

# The full install every row below drops one axis from.
_d12_full = {
    "indoor_temp_entity": "sensor.indoor",
    "outdoor_temp_entity": "sensor.outdoor",
    "upper_floor_thermal_mass": 3.0,
    "lower_floor_thermal_mass": 4.5,
    "dhw_tank_volume": 200.0,
    "mixing_valve_mode": "manual",
    "buffer_tank_volume": 750.0,
    "wood_tank_top_entity": "sensor.wood_top",
}
# The summary's English headings; none may survive on a translated install.
_d12_en_headings = ("not configured", "House:", "Heat pump", "Buffer tank", "Mixing valve",
                    "Hot water tank", "Outside", "Wood furnace tank")
# R11-OWNER-LANGUAGES, the D12 combination matrix. Each axis the setup text
# reaches (buffer, DHW, wood, mixing valve, zones, the optional outdoor probe)
# is dropped one at a time from the full install. The minimal install
# stands for all of them absent. Two axes add text rather than drop it: the
# emitter answers and the hot-water coil in the wood tank. A radiator lower
# zone relabels the floor-loop return probe "Radiator loop return". The
# single-zone house reads the lower answer but draws no loop probe, and an
# underfloor or upper-zone answer relabels nothing. The external-heat flag is
# unreached: the setup description reads no such key, so dropping it moves
# nothing. Per row and per language the translation changes only words: the
# same slots, places, entities and inferred plant as English, every slot
# label translated, no English heading. Nor may it keep any English source
# phrase of the translation tables that the English summary carries.
_d12_rows = {
    "full": _d12_full,
    "no buffer": {**_d12_full, "buffer_tank_volume": 0.0},
    "no DHW": {**_d12_full, "dhw_enabled": False},
    "no wood": {**_d12_full, "wood_furnace_enabled": False},
    "no mixing valve": {k: v for k, v in _d12_full.items() if k != "mixing_valve_mode"},
    "one zone": {k: v for k, v in _d12_full.items()
                 if k not in ("upper_floor_thermal_mass", "lower_floor_thermal_mass")},
    "no outdoor probe": {k: v for k, v in _d12_full.items() if k != "outdoor_temp_entity"},
    "minimal": {"indoor_temp_entity": "sensor.i"},
    "lower radiators": {**_d12_full, "lower_floor_emitter": "radiators"},
    "lower underfloor": {**_d12_full, "lower_floor_emitter": "floor"},
    "upper radiators": {**_d12_full, "upper_floor_emitter": "radiators"},
    "one zone, radiators": {**{k: v for k, v in _d12_full.items()
                               if k not in ("upper_floor_thermal_mass",
                                            "lower_floor_thermal_mass")},
                            "lower_floor_emitter": "radiators"},
    "DHW coil in wood tank": {**_d12_full, "dhw_wood_coil_enabled": True},
    # R11-ROOM-SOURCE-ROLE-SLOTS: a room source adds the slots its kind reads
    # (stored: surface and flag; instant: power and flag); the two rows swap the
    # kinds between A and B, so all six role labels reach every language.
    "room sources A stored, B instant": {**_d12_full, "room_source_a_kind": "masonry",
                                         "room_source_b_kind": "air-to-air"},
    "room sources A instant, B stored": {**_d12_full, "room_source_a_kind": "electric-panel",
                                         "room_source_b_kind": "stove"},
}
# The emitter rows that must relabel nothing, each against the row whose
# English text it must equal (null control).
_d12_null_rows = {"lower underfloor": "full", "upper radiators": "full",
                  "one zone, radiators": "one zone"}
# Every English source phrase the translation tables carry.
_d12_sources = set().union(*(set(t) for t in _d12_topo._TRANSLATIONS.values()))


def _d12_shape(setup):
    return (
        [(s["key"], s["place"], s["entity"]) for s in setup["slots"]],
        setup["two_zone"], setup["dhw"], setup["buffer"]["is_store"], setup["wood"]["present"],
    )


_d12_en_text = {_row: _d12_topo.render_text_summary(_d12_topo.describe_setup(_cfg))
                for _row, _cfg in _d12_rows.items()}
_d12_bad = []
for _row, _cfg in _d12_rows.items():
    _en_row = _d12_topo.describe_setup(_cfg)
    _en_row_labels = {s["key"]: s["label"] for s in _en_row["slots"]}
    for _tr_lang in _d12_topo._TRANSLATIONS:
        _tr_row = _d12_topo.describe_setup(_cfg, _tr_lang)
        _tr_row_text = _d12_topo.render_text_summary(_tr_row)
        if _d12_shape(_tr_row) != _d12_shape(_en_row):
            _d12_bad.append(f"{_row}/{_tr_lang}: plant differs from English")
        _same = [s["key"] for s in _tr_row["slots"] if s["label"] == _en_row_labels[s["key"]]]
        if _same:
            _d12_bad.append(f"{_row}/{_tr_lang}: English labels {_same}")
        if any(w in _tr_row_text for w in _d12_en_headings):
            _d12_bad.append(f"{_row}/{_tr_lang}: English heading in the summary")
        _en_left = sorted(k for k in _d12_sources
                          if k in _d12_en_text[_row] and k in _tr_row_text)
        if _en_left:
            _d12_bad.append(f"{_row}/{_tr_lang}: English phrases {_en_left[:3]}")
R.check(
    "every D12 setup row reads the same plant in every language, with every slot "
    "label and summary heading translated",
    not _d12_bad and len(_d12_topo._TRANSLATIONS) >= 5,
    "; ".join(_d12_bad[:8]),
)
# Perturbation: each dropped or added axis moves the row it reaches away from
# the full install, so the matrix cannot pass by comparing one plant over and
# over; the null emitter rows instead read exactly as the row they extend.
_d12_moved = {r for r in _d12_rows if r != "full" and r not in _d12_null_rows}
R.check(
    "and each dropped or added axis moves the English text its row describes "
    "(perturbation)",
    all(_d12_en_text[r] != _d12_en_text["full"] for r in _d12_moved),
    sorted(r for r in _d12_moved if _d12_en_text[r] == _d12_en_text["full"]),
)
_d12_return_label = {
    _row: {s["key"]: s["label"] for s in _d12_topo.describe_setup(_d12_rows[_row])["slots"]}
    .get("floor_return_temp_entity")
    for _row in ("full", "lower radiators", "lower underfloor", "upper radiators",
                 "one zone, radiators")
}
R.check(
    "a radiator lower zone names the loop probe 'Radiator loop return'; an "
    "underfloor or upper-zone answer, or one zone, relabels nothing (null control)",
    _d12_return_label == {"full": "Floor loop return",
                          "lower radiators": "Radiator loop return",
                          "lower underfloor": "Floor loop return",
                          "upper radiators": "Floor loop return",
                          "one zone, radiators": None}
    and all(_d12_en_text[r] == _d12_en_text[base] for r, base in _d12_null_rows.items()),
    _d12_return_label,
)

# ---------------------------------------------------------------------------
# R11-OUTSIDE-SLAB-STATE-KEPT (#4239): the slab estimate kept across a setup
# ---------------------------------------------------------------------------
R.section("#4239: the slab estimate kept across an unload and a setup")
import asyncio  # noqa: E402
import json  # noqa: E402
from datetime import UTC, datetime, timedelta  # noqa: E402
from types import SimpleNamespace  # noqa: E402

import numpy as np  # noqa: E402

from harness import FakeEntry, FakeHass  # noqa: E402
from heatpump_optimizer import const as _tr_const  # noqa: E402
from homeassistant.helpers import storage as _cm_storage  # noqa: E402
from homeassistant.util import dt as _tr_dt  # noqa: E402

import heatpump_optimizer as _sk_integ  # noqa: E402
from harness import FakeState as _SkState, ha_setup_entry as _sk_setup, ha_unload_entry as _sk_unload  # noqa: E402
from heatpump_optimizer import slab_keep as _sk, slab_seed as _sk_seed  # noqa: E402
from heatpump_optimizer.coordinator import _ctx_of as _sk_ctx  # noqa: E402
from heatpump_optimizer.store import QuarantiningStore as _SkStore  # noqa: E402

_SkParams = type(_br_house)

_SK_T0 = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)
_SK_ROOM, _SK_SAVED = 21.0, 25.0
_SK_TAU_H = _tr_const.DEFAULT_SLAB_THERMAL_MASS / _tr_const.DEFAULT_SLAB_HEAT_TRANSFER  # 6.25 h


class _SkHass(FakeHass):
    """A hass whose tasks run: the plain stub closes them, so no loader reads a store."""

    def async_create_task(self, coro, name=None, eager_start=True):
        return asyncio.get_running_loop().create_task(coro)


def _sk_hass(floor_return):
    hass = _SkHass()
    hass.states.set("sensor.indoor", _SkState(str(_SK_ROOM)))
    hass.states.set("sensor.outdoor", _SkState("-2.0"))
    if floor_return is not None:
        hass.states.set("sensor.floor_return", _SkState(str(floor_return)))
    hass.states.set("sensor.prices", _SkState("0.5", attributes={"raw_today": [
        {"start": (_SK_T0 + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.1 * (h % 4), 3)} for h in range(48)]}))
    return hass


def _sk_data(floor_return):
    data = {"price_source": "entity", "price_entity": "sensor.prices",
            _tr_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", _tr_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
    if floor_return is not None:
        data[_tr_const.CONF_FLOOR_RETURN_TEMP_ENTITY] = "sensor.floor_return"
    return data


def _sk_key(entry_id):
    return f"{_tr_const.DOMAIN}_{entry_id}_slab_state"


async def _sk_first_cycle(saved, floor_return=None, entry_id="sk", power=False, pump=None, extra=None):
    """The slab after a setup's first cycle at _SK_T0, ``saved`` on disk beforehand (None: no record).

    ``pump``: the space circulation pump's state word, mapped only when given.
    ``extra``: more entry keys, each an option value or ``(entity, FakeState)``.
    """
    _cm_storage._reset_store_disk()
    _tr_dt.freeze(_SK_T0)
    hass = _sk_hass(floor_return)
    if power:  # the draw `_propagated_slab` replays from the setup's second cycle on
        hass.states.set("sensor.power", _SkState("1.5", attributes={"unit_of_measurement": "kW"}))
    if pump is not None:
        hass.states.set("switch.floor_pump", _SkState(pump))
    for key, value in (extra or {}).items():
        if isinstance(value, tuple):
            hass.states.set(*value)
    if saved is not None:
        await _SkStore(hass, 1, _sk_key(entry_id)).async_save(saved)  # as the first release writes it
    data = {**_sk_data(floor_return), **({_tr_const.CONF_POWER_ENTITY: "sensor.power"} if power else {}),
            **({_tr_const.CONF_SPACE_PUMP_ENTITY: "switch.floor_pump"} if pump is not None else {}),
            **{k: v[0] if isinstance(v, tuple) else v for k, v in (extra or {}).items()}}
    entry = FakeEntry(data=data, entry_id=entry_id)
    assert await _sk_setup(_sk_integ, hass, entry)
    slab = _sk_ctx(entry.runtime_data)._current_state.slab_temperature
    await _sk_unload(_sk_integ, hass, entry)
    return slab


def _sk_run(*args, **kwargs):
    try:
        return asyncio.run(_sk_first_cycle(*args, **kwargs))
    finally:
        _tr_dt.freeze(None)


def _sk_saved(age_min, slab_c=_SK_SAVED):
    return {"slab_c": slab_c, "at": (_SK_T0 - timedelta(minutes=age_min)).isoformat()}


def _sk_advanced(age_min, zone_c=_SK_ROOM, slab_c=_SK_SAVED):
    return zone_c + (slab_c - zone_c) * np.exp(-(age_min / 60.0) / _SK_TAU_H)


_SK_SEED = _SK_ROOM + 1.0
_sk_rows = {
    "none (null control)": (None, _SK_SEED),
    "fresh, 2 min": (_sk_saved(2), _sk_advanced(2)),
    "valid, 6 h": (_sk_saved(360), _sk_advanced(360)),
    "stale, past one slab time constant": (_sk_saved(_SK_TAU_H * 60 + 1), _SK_SEED),
    "stamped 1 h ahead of the clock": (_sk_saved(-60), _SK_SEED),
    "slab not a number": (_sk_saved(2, "warm"), _SK_SEED),
    "no stamp": ({"slab_c": _SK_SAVED}, _SK_SEED),
}
for _sk_name, (_sk_doc, _sk_want) in _sk_rows.items():
    _sk_got = _sk_run(_sk_doc)
    R.check(f"no floor-return sensor, saved slab state {_sk_name}: the first cycle seeds {_sk_want:.3f} "
            "(advanced by the model's own relaxation, else room + 1 K) (#4239)",
            abs(_sk_got - _sk_want) < 1e-9, f"slab {_sk_got!r}")

_sk_powered = [_sk_run(doc, power=True) for doc in (None, _sk_saved(2))]
R.check("a power entity mapped: the first cycle seeds the kept estimate, and room + 1 K with none saved (#4239)",
        abs(_sk_powered[0] - _SK_SEED) < 1e-9 and abs(_sk_powered[1] - _sk_advanced(2)) < 1e-9, f"slab {_sk_powered}")

# An accepted floor-return reading still wins: the first merge (70 % reading + 1 K,
# 30 % model) reads the same with and without a saved state.
_sk_sensed = [_sk_run(doc, floor_return=27.0) for doc in (None, _sk_saved(2))]
R.check("an accepted floor-return reading seeds the slab as before; a saved state is not applied over it (#4239)",
        _sk_sensed == [0.7 * 28.0 + 0.3 * 22.0] * 2, f"slab {_sk_sensed}")
# A refused reading (above the room by more than slab_seed's bound) takes the restored estimate.
_sk_refused = [_sk_run(doc, floor_return=_SK_ROOM + 13.0) for doc in (None, _sk_saved(2))]
R.check("a refused floor-return reading takes the restored estimate, and room + 1 K with none saved (#4239)",
        abs(_sk_refused[0] - _SK_SEED) < 1e-9 and abs(_sk_refused[1] - _sk_advanced(2)) < 1e-9,
        f"slab {_sk_refused}")

# D12 rows beyond the plain install. A floor-return reading a day old takes the
# restored estimate, as no sensor does. Two zones with a lower-floor thermometer
# relax the slab toward that zone. A pump reading cooling restores alike.
_sk_stale = [_sk_run(doc, extra={_tr_const.CONF_FLOOR_RETURN_TEMP_ENTITY: ("sensor.floor_return", _SkState(
    "27.0", last_updated=_SK_T0 - timedelta(days=1)))}) for doc in (None, _sk_saved(2))]
R.check("a stale floor-return reading takes the restored estimate, and room + 1 K with none saved (#4239)",
        abs(_sk_stale[0] - _SK_SEED) < 1e-9 and abs(_sk_stale[1] - _sk_advanced(2)) < 1e-9, f"slab {_sk_stale}")
_sk_two = [_sk_run(doc, extra={_tr_const.CONF_TWO_ZONE_MODE: _tr_const.TWO_ZONE_MODE_ON,
                               _tr_const.CONF_LOWER_FLOOR_TEMP_ENTITY: ("sensor.lower", _SkState("19.0"))})
           for doc in (None, _sk_saved(2))]
R.check("two zones with a lower-floor thermometer: the kept slab relaxes toward the lower floor, and room + 1 K "
        "with none saved (#4239)",
        abs(_sk_two[0] - _SK_SEED) < 1e-9 and abs(_sk_two[1] - _sk_advanced(2, zone_c=19.0)) < 1e-9, f"slab {_sk_two}")
# Two zones with no lower-floor thermometer (D12 row 11 of the #4239 triage): the
# lower zone is the room, so the kept slab relaxes toward the room. The room reads
# 20.0 here, off the model state's 21.0 default lower floor, so a zone left at that
# default reads apart from one set to the room.
_sk_two_bare = [_sk_run(doc, extra={_tr_const.CONF_TWO_ZONE_MODE: _tr_const.TWO_ZONE_MODE_ON,
                                    _tr_const.CONF_INDOOR_TEMP_ENTITY: ("sensor.indoor", _SkState("20.0"))})
                for doc in (None, _sk_saved(2), _sk_saved(60))]
R.check("two zones with no lower-floor thermometer: the kept slab relaxes toward the room, and room + 1 K "
        "with none saved (#4239)",
        abs(_sk_two_bare[0] - 21.0) < 1e-9 and abs(_sk_two_bare[1] - _sk_advanced(2, zone_c=20.0)) < 1e-9
        and abs(_sk_two_bare[2] - _sk_advanced(60, zone_c=20.0)) < 1e-9, f"slab {_sk_two_bare}")
_sk_cool = [_sk_run(doc, extra={_tr_const.CONF_HEAT_PUMP_MODE_ENTITY: ("select.mode", _SkState(
    "Cooling", attributes={"options": ["Heating", "Cooling"]}))})
            for doc in (None, _sk_saved(2))]
R.check("a pump reading cooling restores the kept estimate alike, and room + 1 K with none saved (#4239)",
        abs(_sk_cool[0] - _SK_SEED) < 1e-9 and abs(_sk_cool[1] - _sk_advanced(2)) < 1e-9, f"slab {_sk_cool}")

# Reporter's note 2 on #4239: behind a hydraulic separator the floor loop's pump
# stops while the heat pump idles, and the floor-return probe then reads standing
# pipe water (34 -> 23 C over ten hours), not the floor. A space circulation pump
# that reads off refuses the reading; one on, or with no fresh state, seeds as before.
_sk_flow = {word: [_sk_run(doc, floor_return=27.0, pump=word) for doc in (None, _sk_saved(2))]
            for word in ("off", "on", "unavailable")}
R.check("a floor-return reading while the space circulation pump reads off seeds nothing: the slab takes the "
        "restored estimate, and room + 1 K with none saved (#4239, note 2)",
        abs(_sk_flow["off"][0] - _SK_SEED) < 1e-9 and abs(_sk_flow["off"][1] - _sk_advanced(2)) < 1e-9,
        f"slab {_sk_flow['off']}")
R.check("null control: the pump reading on, or unavailable, leaves the accepted reading to seed as before (#4239, note 2)",
        _sk_flow["on"] == _sk_sensed and _sk_flow["unavailable"] == _sk_sensed, f"slab {_sk_flow}")
_sk_sig = SimpleNamespace(mode=None, mode_observed=False, defrosting=None)

async def _sk_stopped_second_cycle(pump):
    """The slab after a second cycle with no plan to propagate: only ``slab_seed.seed`` can move it."""
    _cm_storage._reset_store_disk()
    _tr_dt.freeze(_SK_T0)
    hass = _sk_hass(27.0)
    hass.states.set("switch.floor_pump", _SkState(pump))
    entry = FakeEntry(data={**_sk_data(27.0), _tr_const.CONF_SPACE_PUMP_ENTITY: "switch.floor_pump"}, entry_id="sk_2nd")
    assert await _sk_setup(_sk_integ, hass, entry)
    coord = entry.runtime_data
    coord._optimization_result = None  # `_propagated_slab` then returns None, as before any solve
    _sk_ctx(coord)._current_state.slab_temperature = _SK_SEED
    _tr_dt.freeze(_SK_T0 + timedelta(minutes=15))
    await coord.async_refresh()
    slab = _sk_ctx(coord)._current_state.slab_temperature
    await _sk_unload(_sk_integ, hass, entry)
    return slab


_sk_2nd = {}
for _sk_word in ("off", "on"):
    try:
        _sk_2nd[_sk_word] = asyncio.run(_sk_stopped_second_cycle(_sk_word))
    finally:
        _tr_dt.freeze(None)
R.check("a later cycle with no plan to propagate: a stopped loop's reading leaves the slab where it was; a running "
        "loop's merges it (#4239, note 2)",
        abs(_sk_2nd["off"] - _SK_SEED) < 1e-9 and abs(_sk_2nd["on"] - (0.7 * 28.0 + 0.3 * _SK_SEED)) < 1e-9,
        f"slab {_sk_2nd}")

R.check("slab_seed.refusal(): a stopped loop refuses a plausible reading as no_flow; a running one does not (#4239, note 2)",
        _sk_seed.refusal(27.0, 21.0, _sk_sig, stopped=True) == _sk_seed.REFUSED_NO_FLOW
        and _sk_seed.refusal(27.0, 21.0, _sk_sig, stopped=False) is None, "")

# The pure restore: a stamp ahead of the clock is unknowable, never age 0; the
# store's own clamp of it (``bounded``) refuses alike; two zones relax toward the lower floor.
_sk_p1 = _SkParams(slab_thermal_mass=5.0, slab_heat_transfer=0.8)
_sk_p2 = _SkParams(slab_thermal_mass=5.0, slab_heat_transfer=0.8, two_zone_enabled=True)


def _sk_kept(saved, ahead, params):
    (key, slab), = _sk_seed.recorded(params)
    return _sk_seed.kept(saved, key, slab, ahead, _SK_T0, _sk_state, params)


_sk_state = SimpleNamespace(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=19.0, slab_temperature=23.5)
R.check("slab_seed.kept(): a raw stamp ahead of now, and a stamp the store bounded to now, are both refused (#4239)",
        _sk_kept(_sk_saved(-1), False, _sk_p1) is None
        and _sk_kept(_sk_saved(0), True, _sk_p1) is None
        and _sk_kept(_sk_saved(0), False, _sk_p1) == _SK_SAVED,
        "")
R.check("slab_seed.kept(): the bound is one slab time constant, inclusive; a two-zone slab relaxes toward the lower floor",
        _sk_kept(_sk_saved(375), False, _sk_p1) is not None
        and _sk_kept(_sk_saved(375.01), False, _sk_p1) is None
        and abs(_sk_kept(_sk_saved(60), False, _sk_p2) - _sk_advanced(60, 19.0)) < 1e-12,
        "")

_sk_short = _SkParams(slab_thermal_mass=0.5, slab_heat_transfer=0.8)  # tau 0.625 h
_sk_massless = _SkParams(slab_heat_transfer=0.8)
_sk_massless.slab_thermal_mass = 0.0  # past the floor the class is built with
R.check("slab_seed.kept(): a slab time constant under an hour restores inside it; a massless slab (tau 0) restores nothing",
        abs(_sk_kept(_sk_saved(10), False, _sk_short)
            - (21.0 + 4.0 * np.exp(-(10 / 60.0) / 0.625))) < 1e-12
        and _sk_kept(_sk_saved(0), False, _sk_massless) is None,
        "")


async def _sk_notes(stamps_min):
    """Notes at ``stamps_min`` past _SK_T0, the slab rising 1 K a note; the record on disk after each."""
    _cm_storage._reset_store_disk()
    keep, disk = _sk.SlabKeep(FakeHass(), "sk_notes"), []
    for k, minute in enumerate(stamps_min):
        await keep.async_note_cycle(SimpleNamespace(**{**vars(_sk_state), "slab_temperature": 22.0 + k}), _sk_p1, _SK_T0 + timedelta(minutes=minute))
        disk.append(json.loads(_cm_storage._DISK[_sk_key("sk_notes")])["slab_c"])
    return disk


async def _sk_unreadable():
    """The first seed when the store's read raises: room + 1 K, never a raise out of the cycle."""
    keep = _sk.SlabKeep(FakeHass(), "sk_unreadable")

    async def _raise():
        raise OSError("disk unreadable")
    store = keep.store()
    store.async_load = _raise
    keep.store = lambda: store
    return (await keep.async_first_seed(_SK_T0, _sk_state, _sk_p1))["slab_temperature"]


R.check("a store whose read raises restores nothing: the first seed is room + 1 K (#4239)",
        asyncio.run(_sk_unreadable()) == _SK_SEED, "")

async def _sk_flush_unnoted():
    """An unload before this setup's first cycle: nothing noted, so nothing written over the saved record."""
    _cm_storage._reset_store_disk()
    await _sk.SlabKeep(FakeHass(), "sk_unnoted").async_flush()
    return _cm_storage._DISK.get(_sk_key("sk_unnoted"))


R.check("an unload before the setup's first cycle writes nothing (#4239)", asyncio.run(_sk_flush_unnoted()) is None, "")

async def _sk_forked():
    """A coordinator forked by ``copy.deepcopy`` after its first restore, as tests/boost_drift_replay.py forks one."""
    import copy
    _cm_storage._reset_store_disk()
    keep = _sk.SlabKeep(FakeHass(), "sk_fork")
    await keep.async_first_seed(_SK_T0, _sk_state, _sk_p1)
    await keep.async_note_cycle(_sk_state, _sk_p1, _SK_T0)
    return copy.deepcopy(keep).noted


R.check("a record that has restored and noted copies with copy.deepcopy, its noted pair with it (#4239)",
        asyncio.run(_sk_forked()) == ({"slab_c": 23.5}, _SK_T0), "")

R.check("the write cadence: a note at the instant of the last write, or inside the hour, writes nothing; one an hour on, "
        "or behind a clock set back, writes (#4239)",
        asyncio.run(_sk_notes((0, 0, 59, 60, 30))) == [22.0, 22.0, 22.0, 25.0, 26.0],
        str(asyncio.run(_sk_notes((0, 0, 59, 60, 30)))))


async def _sk_cycles(path, floor_return=None):
    """Setup, cycles at 0, 15, 75 and 90 minutes, unload, 2 minutes, a second setup; slab and disk."""
    _cm_storage._reset_store_disk()
    hass, entry_id, disk = _sk_hass(floor_return), f"sk_{path}", []
    entry = FakeEntry(data=_sk_data(floor_return), entry_id=entry_id)
    _tr_dt.freeze(_SK_T0)
    assert await _sk_setup(_sk_integ, hass, entry)
    coord = entry.runtime_data
    for minute in (15, 75, 90):
        disk.append(_cm_storage._DISK.get(_sk_key(entry_id)))
        _tr_dt.freeze(_SK_T0 + timedelta(minutes=minute))
        _sk_ctx(coord)._current_state.slab_temperature = 24.0 + minute / 100.0  # an estimate off the seed
        await coord.async_refresh()
    disk.append(_cm_storage._DISK.get(_sk_key(entry_id)))
    before = _sk_ctx(coord)._current_state.slab_temperature
    assert await _sk_unload(_sk_integ, hass, entry)
    disk.append(_cm_storage._DISK.get(_sk_key(entry_id)))
    _tr_dt.freeze(_SK_T0 + timedelta(minutes=92))
    hass = _sk_hass(floor_return) if path == "restart" else hass
    entry2 = FakeEntry(data=_sk_data(floor_return), entry_id=entry_id)
    assert await _sk_setup(_sk_integ, hass, entry2)
    await entry2.runtime_data.async_refresh()  # a reload's setup publishes the handed-over plan, no cycle
    after = _sk_ctx(entry2.runtime_data)._current_state.slab_temperature
    await _sk_unload(_sk_integ, hass, entry2)
    return before, after, [None if d is None else json.loads(d)["at"][11:16] for d in disk]


for _sk_path in ("restart", "reload"):
    try:
        _sk_before, _sk_after, _sk_disk = asyncio.run(_sk_cycles(_sk_path))
    finally:
        _tr_dt.freeze(None)
    _sk_want = _SK_ROOM + (round(_sk_before, 3) - _SK_ROOM) * np.exp(-(2 / 60.0) / _SK_TAU_H)  # saved to 3 dp
    R.check(f"{_sk_path}: the estimate noted at the last cycle is saved at unload and restored, advanced by "
            "two minutes offline, not room + 1 K, at the second setup's first cycle (#4239)",
            abs(_sk_after - _sk_want) < 1e-9 and abs(_sk_after - _SK_SEED) > 1.0, f"before {_sk_before} after {_sk_after}")
    R.check(f"{_sk_path}: written at the setup's first cycle, not again 15 minutes on, again past the hour, "
            "and at unload only when the last noted estimate was not yet written (#4239)",
            _sk_disk == ["12:00", "12:00", "13:15", "13:15", "13:30"], f"stamps on disk {_sk_disk}")

# The sensed arms read differently after a restart and a reload (TRIAGE.md): each
# cycle merges 70 % (reading + 1 K) with 30 % model. A restart's setup runs its first
# cycle, so the second setup's explicit cycle is the second merge from the 22 C
# default; a reload's setup publishes the handed-over plan and runs none. Neither
# reads the kept estimate under an accepted reading.
_sk_merge = 0.7 * 28.0 + 0.3 * 22.0
_sk_sensed_after = {}
for _sk_path in ("restart", "reload"):
    try:
        _sk_sensed_after[_sk_path] = asyncio.run(_sk_cycles(_sk_path, floor_return=27.0))[1]
    finally:
        _tr_dt.freeze(None)
R.check("an accepted floor-return reading after a restart reads two merges from the default, after a reload one; "
        "the kept estimate is applied after neither (#4239)",
        abs(_sk_sensed_after["restart"] - (0.7 * 28.0 + 0.3 * _sk_merge)) < 1e-9
        and abs(_sk_sensed_after["reload"] - _sk_merge) < 1e-9, f"slab {_sk_sensed_after}")


# R11-OUTSIDE-COP-SOURCE-CARD (rasenschachmatt on #4013): with the COP learner
# turned off (#4002) nothing will ever fold, so no precondition is missing. The
# observed-COP sensor is available with no observed value and states the switch
# as its refusal, on every meter class, and a latch from before the switch is
# not shown as a reading of now. The null control is the same rows with the
# learner on: a learner refusal still waits, and a heat-metered latch reads.
R.section("R11-OUTSIDE-COP-SOURCE-CARD: the observed-COP sensor with COP learning off")
from heatpump_optimizer import sensor as _lo_sensor  # noqa: E402
from harness import FakeCoordinator as _LoCoord  # noqa: E402

_LO_METERS = {
    "none": {"measured_power_available": False, "measured_cop": None},
    "electric_only": {"cop_observability": "not_measurable"},
    "heat_metered": {"cop_observability": "heat_metered"},
    "estimated_inputs": {"cop_observability": "estimated_inputs"},
    "cop_sensor_estimate": {"cop_observability": "sensor_estimate"},
    "no_sample_yet": {"measured_cop": None},
}


def _lo_read(refusal, over):
    ent = _lo_sensor.ObservedCOPSensor(_LoCoord({
        "measured_power_available": True, "measured_cop": 2.4, "cop_refusal": refusal,
        "measured_cop_at": "2026-10-24T03:00:00+00:00", **over}), FakeEntry())
    attrs = ent.extra_state_attributes
    return ent.available, ent.native_value, attrs.get("waiting_for"), attrs.get("last_refusal")


_lo_off = {m: _lo_read("cop_learning_off", over) for m, over in _LO_METERS.items()}
R.check("with COP learning off the observed-COP sensor waits for nothing and states the switch, "
        "on every meter class, never a perpetual wait or a stale latch",
        _lo_off == {m: (True, None, None, "cop_learning_off") for m in _LO_METERS}, f"{_lo_off!r}")
_lo_on = {m: _lo_read("draw_off_ask", over)[:3] for m, over in _LO_METERS.items()}
R.check("null control: with the learner on the same meter rows wait as before, and a heat-metered latch reads",
        _lo_on == {"none": (False, None, "measured_power_entity"), "electric_only": (False, 2.4, "heat_meter"),
                   "heat_metered": (True, 2.4, None), "estimated_inputs": (False, 2.4, "metered_inputs"),
                   "cop_sensor_estimate": (True, 2.4, None), "no_sample_yet": (False, None, "first_cop_sample")},
        f"{_lo_on!r}")

# R11-OUTSIDE-HYBRID-SOURCE-P3C (#4001, Markus8510): HybridSourceSensor,
# describe_setup hybrid slot/summary, and all six shipped translations.
R.section("R11-OUTSIDE-HYBRID-SOURCE-P3C: sensor, describe_setup and six languages")
from heatpump_optimizer import hybrid_source as _hs_mod, sensor as _hs_sensor_mod  # noqa: E402
from homeassistant.helpers.entity import EntityCategory as _HsCat  # noqa: E402

_hs_base_cfg = {"tibber_token": "x", "weather_entity": "weather.home", _tr_const.CONF_MIXING_VALVE_MODE: "manual",
                _tr_const.CONF_BUFFER_TANK_VOLUME: 750.0}
_hs_off_setup = _pt_topo.describe_setup(_hs_base_cfg, "en")
_hs_on_cfg = {**_hs_base_cfg, _tr_const.CONF_HYBRID_SOURCE_ENABLED: True, _tr_const.CONF_HYBRID_SOURCE_COST: 0.25,
              _tr_const.CONF_HYBRID_SOURCE_CAPACITY_KW: 12.0, _tr_const.CONF_HYBRID_SOURCE_HOLD_TEMP: 55.0,
              _tr_const.CONF_HYBRID_SOURCE_OWNS_DHW: True}
_hs_on_setup = _pt_topo.describe_setup(_hs_on_cfg, "en")
_hs_ref_setup = _pt_topo.describe_setup(
    {**_hs_base_cfg, _tr_const.CONF_MIXING_VALVE_MODE: "none", _tr_const.CONF_HYBRID_SOURCE_ENABLED: True}, "en")
R.check(
    "describe_setup omits hybrid_source when mode is off (null control) and publishes modelled/refused details when on",
    "hybrid_source" not in _hs_off_setup
    and _hs_on_setup.get("hybrid_source", {}).get("modelled") is True
    and _hs_on_setup.get("hybrid_source", {}).get("refusal") is None
    and _hs_on_setup.get("hybrid_source", {}).get("capacity_kw") == 12.0
    and _hs_ref_setup.get("hybrid_source", {}).get("modelled") is False
    and _hs_ref_setup.get("hybrid_source", {}).get("refusal") == "hybrid_needs_valve",
    f"off={_hs_off_setup.get('hybrid_source')} on={_hs_on_setup.get('hybrid_source')} ref={_hs_ref_setup.get('hybrid_source')}",
)

_hs_langs = ("en", "sv", "de", "fi", "nb", "da")
_hs_summaries = {lg: _pt_topo.render_text_summary(_pt_topo.describe_setup(_hs_on_cfg, lg)) for lg in _hs_langs}
_hs_ref_summaries = {lg: _pt_topo.render_text_summary(_pt_topo.describe_setup(
    {**_hs_base_cfg, _tr_const.CONF_MIXING_VALVE_MODE: "none", _tr_const.CONF_HYBRID_SOURCE_ENABLED: True}, lg))
    for lg in _hs_langs}
_hs_off_sum = _pt_topo.render_text_summary(_hs_off_setup)
R.check(
    "render_text_summary leaves off setups byte-identical and translates the hybrid section across all six languages",
    _hs_off_sum == _pt_topo.render_text_summary(_pt_topo.describe_setup({**_hs_base_cfg, _tr_const.CONF_HYBRID_SOURCE_ENABLED: False}, "en"))
    and all(_hs_summaries[lg] != _hs_summaries["en"] for lg in _hs_langs if lg != "en")
    and all(_hs_ref_summaries[lg] != _hs_ref_summaries["en"] for lg in _hs_langs if lg != "en")
    and "12 kW" in _hs_summaries["en"],
    f"langs={list(_hs_summaries)}",
)

# HybridSourceSensor class, conditional registration, states, attributes, and 6-language JSON translations
_hs_cls = getattr(_hs_sensor_mod, "HybridSourceSensor", None)
_hs_added_off, _hs_added_on = [], []
_hs_fc_off = SimpleNamespace(effective_config=_hs_base_cfg, data={}, currency="SEK", last_update_success=True)
_hs_fc_on = SimpleNamespace(
    effective_config=_hs_on_cfg,
    currency="SEK",
    last_update_success=True,
    data={
        "hybrid_source": {
            "status": "active", "refusal": None, "freeze_reason": "delivering", "space_learning_frozen": True,
            "available": True, "availability_reason": None, "enabled": True, "manual": False,
            "cost_per_kwh": 0.25, "cheaper": True, "cheaper_hour_count": 2, "cheaper_steps": [False, True],
            "step_cheaper": ["pump", "source"], "pump_heat_cost": [0.15, 0.45],
            "planned_source_kwh": 3.0, "planned_pump_heat_kwh": 4.0, "fuel_cost": 0.75, "source_alone_cost": 1.75,
        }
    },
)
for _flag, _fc, _bucket in ((False, _hs_fc_off, _hs_added_off), (True, _hs_fc_on, _hs_added_on)):
    _e = FakeEntry(data=_hs_on_cfg if _flag else _hs_base_cfg, entry_id=f"hs_{_flag}")
    _e.runtime_data = _fc
    _hs_fc_off.entry = _e
    _hs_fc_on.entry = _e
    asyncio.run(_hs_sensor_mod.async_setup_entry(FakeHass(), _e, _bucket.extend))
_hs_ent_on = next((x for x in _hs_added_on if isinstance(x, _hs_cls)), None) if _hs_cls else None
_hs_ent_empty = _hs_cls(SimpleNamespace(effective_config=_hs_on_cfg, data=None, currency="SEK", last_update_success=False, entry=FakeEntry(data=_hs_on_cfg)), FakeEntry(data=_hs_on_cfg)) if _hs_cls else None

R.check(
    "HybridSourceSensor registers only when hybrid_source_enabled is on, uses diagnostic ENUM, and reads block",
    _hs_cls is not None
    and not any(isinstance(x, _hs_cls) for x in _hs_added_off)
    and _hs_ent_on is not None
    and _hs_ent_on.entity_category == _HsCat.DIAGNOSTIC
    and _hs_ent_on.available is True
    and _hs_ent_on.native_value == "active"
    and _hs_ent_on.extra_state_attributes.get("planned_source_kwh") == 3.0
    and _hs_ent_on.extra_state_attributes.get("freeze_reason") == "delivering"
    and _hs_ent_empty.available is False and _hs_ent_empty.native_value is None,
    f"cls={_hs_cls} on={_hs_ent_on and (_hs_ent_on.native_value, _hs_ent_on.extra_state_attributes)}",
)

# The space-plan sensor carries the hybrid block beside why_now for the card;
# the DHW plan never does, it is absent without one, and the recorder skips it.
_hs_plan_blk = {"status": "active", "cost_per_kwh": 0.25, "pump_heat_cost": [0.147]}
_hs_plan_attrs = [
    cls(_LoCoord(data), FakeEntry(data=_hs_on_cfg)).extra_state_attributes
    for cls, data in (
        (_hs_sensor_mod.SpaceHeatingPlanSensor, {"hybrid_source": _hs_plan_blk}),
        (_hs_sensor_mod.DHWHeatingPlanSensor, {"hybrid_source": _hs_plan_blk}),
        (_hs_sensor_mod.SpaceHeatingPlanSensor, {}),
    )
]
R.check(
    "the space plan publishes hybrid_source unrecorded; the DHW plan does not; none without one",
    _hs_plan_attrs[0].get("hybrid_source") == _hs_plan_blk
    and "hybrid_source" not in _hs_plan_attrs[1]
    and "hybrid_source" not in _hs_plan_attrs[2]
    and "hybrid_source" in _hs_sensor_mod.SpaceHeatingPlanSensor._unrecorded_attributes,
    f"attrs={[a.get('hybrid_source') for a in _hs_plan_attrs]}",
)

_hs_tr_root = _TkPath(__file__).resolve().parents[1] / "custom_components/heatpump_optimizer"
_hs_json_err = []
for _rel in ["strings.json", *(f"translations/{lg}.json" for lg in _hs_langs)]:
    _doc = json.loads((_hs_tr_root / _rel).read_text())
    _node = _doc.get("entity", {}).get("sensor", {}).get("hybrid_source")
    if not isinstance(_node, dict) or not _node.get("name"):
        _hs_json_err.append(f"{_rel}:missing")
        continue
    for _st in _hs_mod.STATES:
        if _st not in _node.get("state", {}):
            _hs_json_err.append(f"{_rel}:state.{_st}")
    for _rk in ("hybrid_needs_valve", "hybrid_direct_slab", "hybrid_two_tank", "hybrid_slab_shunt", "hybrid_with_wood"):
        if _rk not in _node.get("state_attributes", {}).get("refusal", {}).get("state", {}):
            _hs_json_err.append(f"{_rel}:refusal.{_rk}")
    for _fk in getattr(_hs_mod, "FREEZE_REASONS", ()):
        if _fk not in _node.get("state_attributes", {}).get("freeze_reason", {}).get("state", {}):
            _hs_json_err.append(f"{_rel}:freeze.{_fk}")
if not json.loads((_hs_tr_root / "icons.json").read_text()).get("entity", {}).get("sensor", {}).get("hybrid_source", {}).get("default"):
    _hs_json_err.append("icons.json:missing")
R.check(
    "strings.json, all six translations and icons.json cover HybridSourceSensor name, states, refusal and freeze_reason",
    not _hs_json_err,
    ", ".join(_hs_json_err[:12]),
)

_hs_avail_no_data = _hs_cls(
    SimpleNamespace(effective_config=_hs_on_cfg, data={}, currency="SEK", last_update_success=True, entry=FakeEntry(data=_hs_on_cfg)),
    FakeEntry(data=_hs_on_cfg),
) if _hs_cls else None
_hs_avail_fail = _hs_cls(
    SimpleNamespace(effective_config=_hs_on_cfg, data={"hybrid_source": {"status": "standby"}}, currency="SEK",
                    last_update_success=False, entry=FakeEntry(data=_hs_on_cfg)),
    FakeEntry(data=_hs_on_cfg),
) if _hs_cls else None
R.check(
    "render_text_summary covers hybrid summary boundaries and HybridSourceSensor.available requires both live poll and payload dict",
    ("55 °C" in _hs_summaries["en"] and "* cost: 0.25" in _hs_summaries["en"]
     and "* owns hot water" in _hs_summaries["en"]
     and "unlimited, top-up to curve" in _hs_ref_summaries["en"]
     and "* cost:" not in _hs_ref_summaries["en"]
     and "* owns hot water" not in _hs_ref_summaries["en"]
     and _hs_avail_no_data is not None and _hs_avail_no_data.available is False
     and _hs_avail_fail is not None and _hs_avail_fail.available is False),
    f"no_data={_hs_avail_no_data and _hs_avail_no_data.available} fail={_hs_avail_fail and _hs_avail_fail.available}",
)

# R11-OUTSIDE-WOOD-MASONRY-HEATER (#4244, joonas141): room-side heat source.
# Failing test first: on the 7-day fired-mass fixture (40 kWh/day, tau=10 h,
# fired 07:00 for 1.5 h) the plan schedules less pump heat than release-removed.
# With the source tracked, house scale folds inside the null arm's band;
# with the release removed, house scale folds below it.
# ---------------------------------------------------------------------------
R.section("R11-OUTSIDE-WOOD-MASONRY-HEATER: room-side heat source forecast & replay")
import asyncio as _rm_aio  # noqa: E402
from dataclasses import replace as _rm_replace  # noqa: E402
import numpy as _rm_np  # noqa: E402
from harness import UTC as _RM_UTC  # noqa: E402
from homeassistant.util import dt as _rm_dt  # noqa: E402
from plants import _t2_coord  # noqa: E402
from heatpump_optimizer import coordinator as _rm_cm  # noqa: E402
from heatpump_optimizer.inputs import InputReader as _RmReader  # noqa: E402
from heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel as _RmTM,
    ThermalParameters as _RmTP,
    ThermalState as _RmTS,
)
_RM_T1 = datetime(2026, 2, 1, 3, 0, 0, tzinfo=_RM_UTC)
_RM_STATE = _RmTS(
    room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=20.0,
    slab_temperature=27.0, outdoor_temperature=-5.0,
)


def _rm_at(c, call):
    _rm_dt.freeze(_RM_T1)
    try:
        return call()
    finally:
        _rm_dt.freeze(None)
from heatpump_optimizer import room_source as _rm_src  # noqa: E402
from heatpump_optimizer.optimizer import (  # noqa: E402
    ForecastSeries as _RmForecast,
    HeatPumpOptimizer as _RmOpt,
    OptimizationConfig as _RmOptCfg,
    SolveInputs as _RmSolveInputs,
)
from plants import room_fired_mass_trace as _rm_trace  # noqa: E402


def _rm_simulate_truth(trace, *, outdoor_c=-5.0, dt_h=0.25):
    """True house with fired mass warming room air directly (scale = 1.0)."""
    p = _RmTP(
        room_thermal_mass=6.0, heat_loss_coefficient=0.20,
        slab_thermal_mass=8.0, slab_heat_transfer=1.5,
        internal_gains=0.3, min_electrical_power=0.6, max_electrical_power=4.0,
    )
    m = _RmTM(p)
    st = _RmTS(room_temperature=21.0, slab_temperature=23.5, outdoor_temperature=outdoor_c)
    states = [st]
    for row in trace:
        st = m.simulate_step(
            st, 0.7, outdoor_c, dt_hours=dt_h,
            room_heat_kw=(0.5 * row["mean_kw"], 0.5 * row["mean_kw"]),
        )
        states.append(st)
    return p, states


def _rm_fold_scale(trace, states, extra_cfg):
    """Run dark 15-minute intervals through the coordinator's house-loss learner."""
    dt_h = 0.25
    t0 = datetime(2026, 1, 1, 0, 0, tzinfo=_RM_UTC)
    c = _t2_coord(
        indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor",
        house_thermal_mass=6.0, house_heat_loss_coefficient=0.20,
        slab_thermal_mass=8.0, slab_heat_transfer=1.5, internal_gains=0.3,
        optimization_interval=15,
        **extra_cfg,
    )
    c._current_state = _rm_replace(states[0], outdoor_temperature=-5.0)
    for i, row in enumerate(trace):
        now = t0 + timedelta(minutes=15 * (i + 1))
        _rm_dt.freeze(now)
        try:
            surf_c = states[i].room_temperature + row["release_kw"] / 0.08
            reader = _RmReader(
                FakeHass({
                    "sensor.indoor": FakeState(f"{states[i + 1].room_temperature:.6f}", last_updated=now),
                    "sensor.outdoor": FakeState("-5.0", last_updated=now),
                    "sensor.masonry_surface": FakeState(f"{surf_c:.4f}", last_updated=now),
                    "binary_sensor.masonry_fire": FakeState("on" if row["flag"] else "off", last_updated=now),
                }),
                c._ctx._config,
                now=lambda _n=now: _n,
            )
            _rm_src.observe_cycle(
                _rm_src.states_for(c), reader, now, states[i].room_temperature, c._ctx._config, dt_h=dt_h,
            )
            interval = LEARNERS_CODE.FabricInterval(states[i], now - timedelta(minutes=15), now, dt_h, 0.7)
            c._current_state = _rm_replace(states[i + 1], outdoor_temperature=-5.0)
            _rm_aio.run(learners_of(c)._async_learn_house(interval))
        finally:
            _rm_dt.freeze(None)
    return learners_of(c).house_heat_loss_scale


_rm_fired_trace = _rm_trace(days=7, firing_kwh=40.0, tau_h=10.0, fire_hour=7.0, burn_h=1.5, surface_coeff=0.08)
_rm_null_trace = _rm_trace(days=7, firing_kwh=0.0, tau_h=10.0, fire_hour=7.0, burn_h=1.5, surface_coeff=0.08)
_rm_p, _rm_fired_states = _rm_simulate_truth(_rm_fired_trace)
_, _rm_null_states = _rm_simulate_truth(_rm_null_trace)
_rm_cfg = {
    "room_source_a_kind": "masonry",
    "room_source_a_surface_entity": "sensor.masonry_surface",
    "room_source_a_flag_entity": "binary_sensor.masonry_fire",
    "room_source_a_surface_coeff": 0.08,
    "room_source_a_firing_kwh": 40.0,
    "room_source_a_burn_hours": 1.5,
    "room_source_a_decay_hours": 10.0,
}
_rm_scale_fired = _rm_fold_scale(_rm_fired_trace, _rm_fired_states, _rm_cfg)
_rm_scale_removed = _rm_fold_scale(_rm_fired_trace, _rm_fired_states, {})
_rm_scale_null = _rm_fold_scale(_rm_null_trace, _rm_null_states, {})

# Plan comparison on peak hour (09:00 after firing) vs release-removed.
_rm_opt = _RmOpt(_RmTM(_rm_p), _RmOptCfg(target_temp=21.0, min_temp=20.0, max_temp=23.0, time_step_minutes=15))
_rm_n = 48
_rm_prices = _rm_np.full(_rm_n, 1.5)
_rm_out = _rm_np.full(_rm_n, -5.0)
_rm_st0 = _rm_fired_states[36]  # 09:00 day 0 after 2h firing
_rm_fc_now = datetime(2026, 1, 1, 9, 0, tzinfo=_RM_UTC)
_rm_fc_coord = _t2_coord(**_rm_cfg)
_rm_src.states_for(_rm_fc_coord)["a"] = _rm_src.SlotState(stored_kwh=_rm_fired_trace[35]["stored_kwh"], release_kw=_rm_fired_trace[35]["release_kw"])
_rm_slot_st = _rm_src.forecast(_rm_src.states_for(_rm_fc_coord), _rm_cfg, _rm_p, _rm_n, 0.25, cooling=False)
_rm_res_fired = _rm_opt.optimize(
    inputs=_RmSolveInputs(
        state=_rm_st0,
        forecast=_RmForecast(prices=_rm_prices, outdoor_temps=_rm_out, room_heat_kw=_rm_slot_st),
        start_time=_rm_fc_now,
    ),
)
_rm_res_removed = _rm_opt.optimize(
    inputs=_RmSolveInputs(
        state=_rm_st0,
        forecast=_RmForecast(prices=_rm_prices, outdoor_temps=_rm_out),
        start_time=_rm_fc_now,
    ),
)
R.check(
    "fired masonry heater plans strictly less pump electricity than release-removed",
    float(_rm_np.sum(_rm_res_fired.power_schedule)) < float(_rm_np.sum(_rm_res_removed.power_schedule)) - 0.5,
    f"fired={float(_rm_np.sum(_rm_res_fired.power_schedule)):.3f} removed={float(_rm_np.sum(_rm_res_removed.power_schedule)):.3f}",
)
R.check(
    "7-day house scale folds inside the null arm's band of truth while release-removed folds below it",
    abs(_rm_scale_fired - _rm_scale_null) <= 0.05 and abs(_rm_scale_fired - 1.0) <= 0.05
    and _rm_scale_removed < _rm_scale_fired - 0.15,
    f"fired={_rm_scale_fired:.4f} null={_rm_scale_null:.4f} removed={_rm_scale_removed:.4f}",
)

# D12 axes: indoor absent/present, layouts & valve_store, two-zone upper/lower/both + #4252 carry,
# batch bitwise parity, payload view & D4 baseline exclusion.
from heatpump_optimizer import valve_store as _rm_vs  # noqa: E402
from heatpump_optimizer.const import CONF_ROOM_SOURCE_A_KIND, CONF_ROOM_SOURCE_A_ZONE  # noqa: E402

# Two-zone + zone placement (upper, lower, both) + batch parity
_rm_p2 = _RmTP(
    two_zone_enabled=True, upper_floor_thermal_mass=4.0, lower_floor_thermal_mass=6.0,
    slab_thermal_mass=8.0, slab_heat_transfer=1.5, upper_floor_heat_loss=0.10,
    lower_floor_heat_loss=0.12,
    inter_zone_transfer=0.2, upper_floor_area_ratio=0.4, radiator_power_fraction=0.6,
    internal_gains=0.3, min_electrical_power=0.5, max_electrical_power=4.0,
)
_rm_m2 = _RmTM(_rm_p2)
_rm_s2 = _RmTS(room_temperature=21.0, slab_temperature=23.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, outdoor_temperature=-5.0)
_rm_cu = _rm_m2.simulate_step(_rm_s2, 1.0, -5.0, dt_hours=0.25, room_heat_kw=(2.0, 0.0))
_rm_cl = _rm_m2.simulate_step(_rm_s2, 1.0, -5.0, dt_hours=0.25, room_heat_kw=(0.0, 2.0))
_rm_c0 = _rm_m2.simulate_step(_rm_s2, 1.0, -5.0, dt_hours=0.25)
_rm_cnull = _rm_m2.simulate_step(_rm_s2, 1.0, -5.0, dt_hours=0.25, room_heat_kw=None)
from heatpump_optimizer.thermal_model import WeatherSeries as _RmWS  # noqa: E402
_rm_ws_b = _RmWS(outdoor_temps=_rm_np.full(8, -5.0), room_heat_kw=_rm_np.tile([1.2, 0.8], (8, 1)))
_rm_pwr_b = _rm_np.full(8, 1.0)
_rm_tr_sc = _rm_m2.simulate_trajectory(_rm_s2, _rm_pwr_b, _rm_ws_b, dt_hours=0.25)
_rm_tr_bt = _rm_m2.simulate_trajectory_batch(_rm_s2, _rm_pwr_b[None, :], _rm_ws_b, dt_hours=0.25)
R.check(
    "two-zone flux warms its targeted floor; None is bit-identical; batch twin matches scalar bitwise",
    _rm_cu.upper_floor_temperature > _rm_c0.upper_floor_temperature
    and _rm_cl.lower_floor_temperature > _rm_c0.lower_floor_temperature
    and (_rm_cu.upper_floor_temperature - _rm_c0.upper_floor_temperature) > 10.0 * (_rm_cu.lower_floor_temperature - _rm_c0.lower_floor_temperature) > 0.0
    and _rm_cnull == _rm_c0
    and _rm_np.array_equal(_rm_tr_bt["upper"][0], _rm_tr_sc[2]) and _rm_np.array_equal(_rm_tr_bt["lower"][0], _rm_tr_sc[3]),
    f"u={_rm_cu.upper_floor_temperature:.4f}/{_rm_c0.upper_floor_temperature:.4f} l={_rm_cl.lower_floor_temperature:.4f}",
)

# Each trajectory path hands the zone columns to its step in order (upper, lower).
_rm_ws_u = _RmWS(outdoor_temps=_rm_np.full(8, -5.0), room_heat_kw=_rm_np.tile([2.0, 0.0], (8, 1)))
_rm_ws_l = _RmWS(outdoor_temps=_rm_np.full(8, -5.0), room_heat_kw=_rm_np.tile([0.0, 2.0], (8, 1)))
_rm_zone_paths = {
    k: [f(w) for w in (_rm_ws_u, _rm_ws_l)] for k, f in {
        "scalar": lambda w: _rm_m2.simulate_trajectory(_rm_s2, _rm_pwr_b, w, dt_hours=0.25)[2:4],
        "batch": lambda w: (lambda b: (b["upper"][0], b["lower"][0]))(
            _rm_m2.simulate_trajectory_batch(_rm_s2, _rm_pwr_b[None, :], w, dt_hours=0.25)),
        "dhw": lambda w: _rm_m2.simulate_trajectory_with_dhw(_rm_s2, _rm_pwr_b, _rm_np.zeros(8), w, dt_hours=0.25)[2:4],
    }.items()
}
R.check(
    "every trajectory path warms the floor its room-heat column names: upper-only heat warms the upper floor more, lower-only the lower",
    all(u[0][1] > l[0][1] and l[1][1] > u[1][1] for u, l in _rm_zone_paths.values()),
    str({k: (u[0][1], l[0][1], u[1][1], l[1][1]) for k, (u, l) in _rm_zone_paths.items()}),
)

# Valve layouts: room heat lowers valve_store.nzone_flow_set cleanly behind valve (single & two-zone)
_rm_pv = _rm_replace(_rm_p, mixing_valve_mode="manual", buffer_tank_volume=300.0)
_rm_pv2 = _rm_replace(_rm_p2, mixing_valve_mode="manual", buffer_tank_volume=300.0)
R.check(
    "valve_store.nzone_flow_set drops when room heat relieves room demand",
    _rm_vs.nzone_flow_set(_rm_pv, np.array([[0.2]]), [-5.0], [22.0], np.array([[2.0]]))[0]
    < _rm_vs.nzone_flow_set(_rm_pv, np.array([[0.2]]), [-5.0], [22.0])[0]
    and _rm_vs.nzone_flow_set(_rm_pv2, np.array([[0.1, 0.12]]), [-5.0], [22.0], np.array([[1.0, 1.0]]))[0]
    < _rm_vs.nzone_flow_set(_rm_pv2, np.array([[0.1, 0.12]]), [-5.0], [22.0])[0]
    and _rm_vs.nzone_flow_set(_rm_pv2, np.array([[0.1, 0.12]]), [-5.0], None, np.array([[1.0, 1.0]]))[0]
    < _rm_vs.nzone_flow_set(_rm_pv2, np.array([[0.1, 0.12]]), [-5.0], None)[0],
    "",
)

# Indoor entity absent -> learners remain not_configured; lower-floor absent -> #4252 carry carries lower zone with room heat
from heatpump_optimizer.thermal_model import learner_room_unread as _rm_lr_unread  # noqa: E402

_rm_no_in = _t2_coord(outdoor_temp_entity="sensor.outdoor", **_rm_cfg)
_rm_has_in = _t2_coord(indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor", **_rm_cfg)
_rm_d_null = _t2_coord()._build_data_dict()
_rm_d_cfg = _rm_has_in._build_data_dict()
_rm_mod_res_base = _rm_opt.optimize(inputs=_RmSolveInputs(state=_rm_st0, forecast=_RmForecast(prices=_rm_prices, outdoor_temps=_rm_out), start_time=_rm_fc_now))
_rm_c2_nolo = _t2_coord(
    indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor",
    two_zone_mode="on", upper_floor_thermal_mass=4.0, lower_floor_thermal_mass=6.0,
    upper_floor_heat_loss=0.10, lower_floor_heat_loss=0.12,
    **_rm_cfg, room_source_a_zone="lower",
)
_rm_src._STATES[_rm_c2_nolo] = {"a": _rm_src.SlotState(release_kw=2.0, mean_kw=2.0, last_at=_RM_T1)}
_rm_c2_nolo_cold = _t2_coord(
    indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor",
    two_zone_mode="on", upper_floor_thermal_mass=4.0, lower_floor_thermal_mass=6.0,
    upper_floor_heat_loss=0.10, lower_floor_heat_loss=0.12,
)
for _rm_carry_c in (_rm_c2_nolo, _rm_c2_nolo_cold):
    _rm_carry_c._current_action = {"power": 2.0}
    _rm_carry_c._current_state = _rm_replace(_RM_STATE, lower_floor_temperature=21.0)
    _rm_dt.freeze(_RM_T1 - timedelta(hours=0.25))
    try:
        learners_of(_rm_carry_c)._close_interval()
    finally:
        _rm_dt.freeze(None)
    _rm_at(_rm_carry_c, lambda _c=_rm_carry_c: _rm_aio.run(learners_of(_c)._closed_interval()))
R.check(
    "payload view exists only when configured; baseline excludes room source (D4); no-indoor stays not_configured; #4252 carry carries room flux",
    "room_sources" not in _rm_d_null and "room_sources" in _rm_d_cfg
    and _rm_res_fired.baseline_power_schedule == _rm_mod_res_base.baseline_power_schedule
    and _rm_res_fired.baseline_cost == _rm_mod_res_base.baseline_cost
    and _rm_res_fired.predicted_savings > _rm_mod_res_base.predicted_savings
    and _rm_lr_unread(_rm_no_in._ctx._config).startswith("not_configured")
    and learners_of(_rm_c2_nolo)._last_house_sample.lower_floor_temperature > learners_of(_rm_c2_nolo_cold)._last_house_sample.lower_floor_temperature,
    f"lo_warm={learners_of(_rm_c2_nolo)._last_house_sample.lower_floor_temperature:.4f} lo_cold={learners_of(_rm_c2_nolo_cold)._last_house_sample.lower_floor_temperature:.4f}",
)

from heatpump_optimizer import boost as _rm_boost  # noqa: E402
_rm_store_orig = _rm_boost.room_source_store
_rm_store_saves: list[dict] = []
_rm_store_builds = 0


class _RmSpyStore:
    async def async_load(self):
        raise AssertionError("unconfigured restore must not touch store")

    async def async_save(self, data):
        _rm_store_saves.append(data)


def _rm_spy_store(coord):
    global _rm_store_builds
    _rm_store_builds += 1
    return _RmSpyStore()


_rm_boost.room_source_store = _rm_spy_store
try:
    _rm_unconf = _t2_coord()
    _rm_aio.run(_rm_boost.restore_room_source(_rm_unconf, {}))
    _rm_aio.run(_rm_boost.persist_room_source(_rm_unconf, {}, throttle=False))
    _rm_unconf_builds = _rm_store_builds
    _rm_dt.freeze(_RM_T1)
    try:
        _rm_aio.run(_rm_boost.persist_room_source(_rm_fc_coord, _rm_cfg, throttle=True))
        _rm_dt.freeze(_RM_T1 + timedelta(seconds=10))
        _rm_aio.run(_rm_boost.persist_room_source(_rm_fc_coord, _rm_cfg, throttle=True))
        _rm_throttled = len(_rm_store_saves)
        _rm_aio.run(_rm_boost.persist_room_source(_rm_fc_coord, _rm_cfg, throttle=False))
        _rm_unthrottled = len(_rm_store_saves)
        _rm_src._STATES[_rm_fc_coord] = {}
        _rm_aio.run(_rm_boost.persist_room_source(_rm_fc_coord, _rm_cfg, throttle=False))
        _rm_empty_skip = len(_rm_store_saves)
    finally:
        _rm_dt.freeze(None)
finally:
    _rm_boost.room_source_store = _rm_store_orig
    _rm_boost._ROOM_SAVED_AT.pop(_rm_fc_coord, None)

R.check(
    "room-source boost persistence skips unconfigured entries, respects 1h throttle unless throttle=False, and skips empty dumps",
    _rm_unconf_builds == 0 and _rm_throttled == 1 and _rm_unthrottled == 2 and _rm_empty_skip == 2,
    f"unconf={_rm_unconf_builds} saves=({_rm_throttled},{_rm_unthrottled},{_rm_empty_skip})",
)

R.section("R11-OWNER-TWO-TANK-COUPLING-COP: the published heat price and the hybrid comparison at the charging outlet")
import numpy as _tt_np  # noqa: E402
from types import SimpleNamespace as _TtNs  # noqa: E402
from heatpump_optimizer import dhw_planner as _tt_dp, heat_price as _tt_hp, hybrid_source as _tt_hs  # noqa: E402
from heatpump_optimizer import optimizer as _tt_opt, thermal_model as _tt_tm  # noqa: E402


def _tt_model(**over):
    p = _tt_tm.ThermalParameters()
    for k, v in over.items():
        setattr(p, k, v)
    return _tt_tm.ThermalModel(p)


# (h) r2-n2: the published hot-water heat price follows the planner's profile, at tank + offset.
_tt_hpm = _tt_model(dhw_enabled=True, charge_offset_dhw_k=8.0)
_tt_hpt = _tt_np.array([40.0, 45.0, 50.0, 55.0])
_tt_hpc = _tt_hp.dhw_cops(_tt_dp.DhwPlanner(_tt_hpm, _tt_opt.OptimizationConfig(horizon_hours=1, time_step_minutes=15)),
                          _tt_np.full(4, -3.0), None, _tt_hpt)
R.check("(h) r2-n2: heat_price.dhw_cops equals marginal_cop('dhw', T) at each step's tank temperature",
        _tt_hpc == [float(_tt_hpm.marginal_cop(-3.0, "dhw", float(t))) for t in _tt_hpt]
        and _tt_hpc[0] < float(_tt_hpm.compute_cop_dhw(-3.0, 40.0)), f"{_tt_hpc}")
_tt_spm = _tt_model(cop_flow_carnot=True, charge_offset_space_k=6.0, mixing_valve_mode="manual")
_tt_spc = _tt_hp.space_cops(_tt_spm, _tt_np.full(3, -3.0), [None] * 3, _tt_np.array([35.0, 40.0, 45.0]))
R.check("heat price: the published space COP behind a throttling valve is the steps' marginal_cop('buffer', tank)",
        _tt_spc == [_tt_spm.marginal_cop(-3.0, "buffer", t) for t in (35.0, 40.0, 45.0)]
        and _tt_spc[1] < _tt_spm.compute_cop(-3.0, flow_temp=40.0), f"{_tt_spc}")


R.section("R11-OWNER-SCENARIO-SAVINGS: counterfactual price resolution, D1/D2 accounting, and backfill")


def _r11_scen_surface_accounting() -> None:
    import asyncio as _aio
    import math as _math
    from datetime import datetime as _dt, timedelta as _td, timezone as _tz

    from homeassistant.components import recorder as _rec
    from homeassistant.components.recorder import statistics as _rec_stats
    from homeassistant.helpers import entity_registry as _er

    from heatpump_optimizer import const as _c, scenario_offer as _so, scenario_savings as _ss
    from heatpump_optimizer.entry_config import EntryConfig as _EC
    from heatpump_optimizer.grid_fee import GridFeeSchedule as _GFS
    from heatpump_optimizer.ledger import MonthlyLedger as _ML, freeze_month_report as _freeze
    from heatpump_optimizer.optimizer import OptimizationConfig as _OC
    from heatpump_optimizer.thermal_model import ThermalModel as _TM, ThermalParameters as _TP

    _utc = _tz.utc
    _now = _dt(2026, 12, 14, 10, 15, tzinfo=_utc)
    _zcc = lambda m: {"month": m}  # noqa: E731

    _rows_15m = [
        {
            "start": (_now + _td(minutes=15 * i)).isoformat(),
            "end": (_now + _td(minutes=15 * (i + 1))).isoformat(),
            "value": 50.0 + 10.0 * i,
        }
        for i in range(4)
    ]
    _ext_state = FakeState(
        "50.0",
        attributes={
            "unit_of_measurement": "EUR/MWh",
            "hypothetical": True,
            "statistic_id": "nuclear_whatif:se3_nuclear_2",
            "today": _rows_15m,
            "tomorrow": [],
        },
    )
    _cfg_ext = _EC.from_mapping({
        _c.CONF_SCENARIO_SAVINGS_ENABLED: True,
        _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_EXTERNAL,
        _c.CONF_SCENARIO_ENTITY: "sensor.nw_se3",
        _c.CONF_SCENARIO_CURRENCY_FACTOR: 11.0,
    })
    _p_ext, _st_ext = _ss.resolve_live_price(_cfg_ext, "SEK", 1.2, _ext_state, 1.25, 0.10, _now, owner=None)
    R.check(
        "R11-SCEN-1: external 15-min EUR/MWh normalizes first, applies currency_factor before VAT+surcharge",
        _st_ext == "ok" and _p_ext is not None and abs(_p_ext - (0.05 * 11.0 * 1.25 + 0.10)) < 1e-6,
        f"p={_p_ext!r} st={_st_ext!r}",
    )

    _cfg_mismatch = _EC.from_mapping({
        _c.CONF_SCENARIO_SAVINGS_ENABLED: True,
        _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_EXTERNAL,
        _c.CONF_SCENARIO_ENTITY: "sensor.nw_se3",
        _c.CONF_SCENARIO_CURRENCY_FACTOR: 1.0,
    })
    _p_mm, _st_mm = _ss.resolve_live_price(_cfg_mismatch, "SEK", 1.2, _ext_state, 1.25, 0.0, _now, owner=None)
    R.check(
        "R11-SCEN-2: currency mismatch with currency_factor=1.0 returns currency_mismatch and None",
        _p_mm is None and _st_mm == "currency_mismatch",
        f"p={_p_mm!r} st={_st_mm!r}",
    )

    _actual_state = FakeState("50.0", attributes={"unit_of_measurement": "EUR/MWh", "hypothetical": False, "today": _rows_15m})
    _p_na, _st_na = _ss.resolve_live_price(_cfg_ext, "SEK", 1.2, _actual_state, 1.0, 0.0, _now, owner=None)
    R.check(
        "R11-SCEN-3: actual (hypothetical=False) external entity is rejected at runtime as entity_unavailable",
        _p_na is None and _st_na == "entity_unavailable",
        f"p={_p_na!r} st={_st_na!r}",
    )

    _led_n11 = _ML()
    _m_open = _dt(2026, 12, 1, 0, 0, tzinfo=_utc)
    for h in range(24):
        _t = _m_open + _td(hours=h)
        _settled = _led_n11.observe_spot_and_settle_savings(
            _t, 1.0,
            {"baseline_kw": 2.0, "stored_kw_th": 1.0, "comfort_kw": 0.2, "steady_cop": 2.0,
             "power": 1.0, "grid_fee": 0.0, "scenario_price": 2.0 if h < 12 else None,
             "fuel": {"wood": (0.5, 0.4)}},
            1.0, 1.0,
        )
        _ss.book_interval(_led_n11, _t, _cfg_ext,
                          {"grid_fee": 0.0, "baseline_kw": 2.0, "stored_kw_th": 1.0,
                           "comfort_kw": 0.2, "steady_cop": 2.0, "scenario_price": 2.0 if h < 12 else None},
                          1.0, 1.0, _settled, utc_now=_m_open)
    _prim_n11 = _led_n11.savings_months(_now)
    _scen_n11 = _ss.merge_scenario_rows(_prim_n11, _led_n11, _cfg_ext, _now)
    # #4295 x this PR: a hybrid-configured month without its fuel basis states no
    # scenario saving, as its primary row states none; unconfigured, it states one.
    _led_hyb, _t_hyb = _ML(), _dt(2026, 1, 1, tzinfo=_utc)
    for i in range(400):
        _t = _t_hyb + _td(minutes=15 * i)
        _s = _led_hyb.observe_spot_and_settle_savings(_t, 1.0, {"power": 1.6, "baseline_kw": 2.0, "grid_fee": 0.0, "scenario_price": 2.0}, 0.4, 0.25)
        _ss.book_interval(_led_hyb, _t, _cfg_ext, {"grid_fee": 0.0, "baseline_kw": 2.0, "scenario_price": 2.0}, 0.4, 0.25, _s, utc_now=_t_hyb)
    _now_hyb = _dt(2026, 2, 10, tzinfo=_utc)

    def _rows_hyb(h):
        return _ss.merge_scenario_rows(_led_hyb.savings_months(_now_hyb, hybrid_configured=h), _led_hyb, _cfg_ext,
                                       _now_hyb, hybrid_configured=h)[0]

    _scen_hyb = {"added": _rows_hyb(True)}
    # As an earlier release booked it: no fuel-account stamp.
    _led_hyb.months["2026-01"]["meta"].pop("fuel_account", None)
    _scen_hyb.update({h: _rows_hyb(h) for h in (False, True)})
    R.check(
        "R11-SCEN-HYB: scenario rows take the hybrid fuel basis the primary row takes",
        _scen_hyb[False]["scenario_savings_sek"] is not None and _scen_hyb[True]["savings_sek"] is None
        and _scen_hyb[True]["scenario_savings_sek"] is None
        and _scen_hyb["added"]["savings_sek"] is not None and _scen_hyb["added"]["scenario_savings_sek"] is not None,
        f"rows={_scen_hyb!r}",
    )
    R.check(
        "R11-SCEN-4 (N11+D2): open month with scenario_coverage=0.5 scales stored_heat_sek by factor, not factor/coverage",
        len(_scen_n11) == 1
        and _scen_n11[0]["scenario_coverage"] == 0.5
        and _scen_n11[0]["scenario_estimated"] is True
        and _scen_n11[0].get("fuel_sek") == _prim_n11[0].get("fuel_sek")
        and abs(_scen_n11[0]["scenario_actual_sek"] - _prim_n11[0]["actual_sek"] * 2.0) < 0.05
        and abs((_scen_n11[0]["scenario_baseline_sek"] - round((24 * 2.0 * 2.0 * (_prim_n11[0]["actual_sek"] / 24.0) + _prim_n11[0]["stored_heat_sek"] * 2.0), 2))) <= 0.1,
        f"row={_scen_n11!r} prim={_prim_n11!r}",
    )

    _led_d2 = _ML()
    for d in range(20):
        _t = _dt(2026, 10, 1 + d, 12, 0, tzinfo=_utc)
        _sp = 2.0 if d < 15 else None
        _led_d2.observe_spot_and_settle_savings(_t, 1.0, {"baseline_kw": 2.0, "comfort_kw": 0.0, "power": 1.0, "grid_fee": 0.0}, 1.0, 1.0)
        _ss.book_interval(_led_d2, _t, _cfg_ext, {"grid_fee": 0.0, "baseline_kw": 2.0, "comfort_kw": 0.0, "scenario_price": _sp}, 1.0, 1.0, True, utc_now=_dt(2026, 10, 1, tzinfo=_utc))
    for d in range(20):
        _t = _dt(2026, 9, 1 + d, 12, 0, tzinfo=_utc)
        _sp = 2.0 if d < 9 else None
        _led_d2.observe_spot_and_settle_savings(_t, 1.0, {"baseline_kw": 2.0, "comfort_kw": 0.0, "power": 1.0, "grid_fee": 0.0}, 1.0, 1.0)
        _ss.book_interval(_led_d2, _t, _cfg_ext, {"grid_fee": 0.0, "baseline_kw": 2.0, "comfort_kw": 0.0, "scenario_price": _sp}, 1.0, 1.0, True, utc_now=_dt(2026, 9, 1, tzinfo=_utc))
    _d2_rows = {r["month"]: r for r in _ss.merge_scenario_rows(_led_d2.savings_months(_now), _led_d2, _cfg_ext, _now)}
    R.check(
        "R11-SCEN-5 (D2): closed month 0.75 extrapolates (scenario_estimated=True), 0.45 withholds monetary None (scenario_estimated=False)",
        _d2_rows["2026-10"]["scenario_coverage"] == 0.75
        and _d2_rows["2026-10"]["scenario_estimated"] is True
        and _d2_rows["2026-10"]["scenario_actual_sek"] == 40.0
        and _d2_rows["2026-10"]["scenario_savings_sek"] == 40.0
        and _d2_rows["2026-09"]["scenario_coverage"] == 0.45
        and _d2_rows["2026-09"]["scenario_estimated"] is False
        and _d2_rows["2026-09"]["scenario_savings_sek"] is None
        and _d2_rows["2026-09"]["scenario_actual_sek"] is None,
        repr(_d2_rows),
    )

    _led_n18 = _ML()
    _cfg_flat = _EC.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_FLAT, _c.CONF_SCENARIO_FLAT_PRICE: 1.5})
    for h in range(24):
        _t = _m_open + _td(hours=h)
        _spot = float("nan") if h < 4 else 1.0
        _bkw = None if h < 4 else 2.0
        _ok = _led_n18.observe_spot_and_settle_savings(_t, _spot, {"baseline_kw": _bkw, "comfort_kw": 0.0, "power": 1.0, "grid_fee": 0.0}, 1.0, 1.0)
        _ss.maybe_book_interval(_led_n18, _t, _cfg_flat, {"grid_fee": 0.0, "baseline_kw": _bkw, "comfort_kw": 0.0, "scenario_price": 1.5}, 1.0, 1.0, _ok, clock=(lambda: _m_open) if h % 2 == 0 else None)
    _rows_n18 = _ss.merge_scenario_rows(_led_n18.savings_months(_now), _led_n18, _cfg_flat, _now)
    R.check(
        "R11-SCEN-6 (N18): scenario_eligible_hours denominator prevents baseline_kw=None/spot=NaN gaps from under-counting live coverage",
        _rows_n18[0]["scenario_coverage"] == 1.0,
        repr(_rows_n18),
    )
    _led_off = _ML()
    _cfg_flat_off = _EC.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: False, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_FLAT, _c.CONF_SCENARIO_FLAT_PRICE: 1.5})
    for h in range(4):
        _t = _m_open + _td(hours=h)
        _ok = _led_off.observe_spot_and_settle_savings(_t, 1.0, {"baseline_kw": 2.0, "comfort_kw": 0.5, "power": 1.0, "grid_fee": 0.0}, 1.0, 1.0)
        _ss.maybe_book_interval(_led_off, _t, _cfg_flat_off, {"grid_fee": 0.0, "baseline_kw": 2.0, "comfort_kw": 0.5, "scenario_price": 1.5}, 1.0, 1.0, _ok, clock=lambda: _m_open)
    _off_keys = sorted(k for m in _led_off.months.values() for part in ("lines", "meta") for k in m.get(part, {}) if k.startswith("scenario"))
    R.check(
        "R11-SCEN-OFF-2: a disabled install books no scenario line or meta on a settled primary interval",
        _ok is True and _off_keys == [],
        repr(_off_keys),
    )
    _cfg_sc2 = _EC.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_SCALED, _c.CONF_SCENARIO_SCALE: 2.0, _c.CONF_SCENARIO_OFFSET: 0.1})
    _ss.backfill_analytical(_led_n18, _cfg_sc2, _GFS(), _now)
    _rows_n18b = _ss.merge_scenario_rows(_led_n18.savings_months(_now), _led_n18, _cfg_sc2, _now)
    _p_n18 = _led_n18.savings_months(_now)[0]
    R.check(
        "R11-SCEN-7 (N18): open-month analytical replacement after live booking preserves exact 0.0% error",
        abs(_rows_n18b[0]["scenario_actual_sek"] - round(_p_n18["actual_sek"] * 2.1, 2)) <= 0.02
        and _rows_n18b[0]["scenario_coverage"] == 1.0,
        f"scen={_rows_n18b!r} prim={_p_n18!r}",
    )

    _rep_a = _freeze(_led_n18, "2026-12", compressor_starts=3, contract_comparison=_zcc("2026-12"))
    _led_clean = _ML.from_dict({"months": {"2026-12": {"lines": {k: v for k, v in _led_n18.months["2026-12"]["lines"].items() if not k.startswith("scenario_")}, "meta": _led_n18.months["2026-12"]["meta"]}}})
    _rep_b = _freeze(_led_clean, "2026-12", compressor_starts=3, contract_comparison=_zcc("2026-12"))
    R.check(
        "R11-SCEN-8 (N4): month_summary and freeze_month_report remain byte-identical with scenario_* lines in ledger",
        _led_n18.month_summary("2026-12") == _led_clean.month_summary("2026-12") and _rep_a == _rep_b,
        f"a={_rep_a!r} b={_rep_b!r}",
    )

    _hass_n19 = FakeHass()
    _rec.install(_hass_n19)
    _led_n19 = _ML()
    _m_oct = _dt(2026, 10, 1, 0, 0, tzinfo=_utc)
    for h in range(48):
        _t = _m_oct + _td(hours=h)
        _fee = 0.2 if h % 2 == 0 else 0.0
        _led_n19.observe_spot_and_settle_savings(_t, 1.0, {"baseline_kw": 2.0, "comfort_kw": 0.0, "power": 0.0, "grid_fee": _fee}, 0.0, 1.0)
        _led_n19.add(_t, "dhw", kwh=0.5, sek=0.5)
    _rec_stats.record_statistics(
        _hass_n19,
        {
            "sensor.sc_p": [{"start": (_m_oct + _td(hours=h)).timestamp(), "end": (_m_oct + _td(hours=h + 1)).timestamp(), "mean": 100.0} for h in range(48)],
            "sensor.hpo_total_energy": [{"start": (_m_oct + _td(hours=h)).timestamp(), "end": (_m_oct + _td(hours=h + 1)).timestamp(), "change": 0.0} for h in range(48)],
            "sensor.hpo_outdoor_temp": [{"start": (_m_oct + _td(hours=h)).timestamp(), "end": (_m_oct + _td(hours=h + 1)).timestamp(), "mean": 68.0} for h in range(48)],
            "sensor.hpo_current_price": [{"start": (_m_oct + _td(hours=h)).timestamp(), "end": (_m_oct + _td(hours=h + 1)).timestamp(), "mean": 1.2 if h % 2 == 0 else 1.0} for h in range(48)],
        },
        metadata={
            "sensor.sc_p": {"unit_of_measurement": "EUR/MWh"},
            "sensor.hpo_total_energy": {"unit_of_measurement": "Wh"},
            "sensor.hpo_outdoor_temp": {"unit_of_measurement": "°F"},
            "sensor.hpo_current_price": {"unit_of_measurement": "SEK/kWh"},
        },
    )
    _er_n19 = _er.async_get(_hass_n19)
    _er_n19.add("sensor.hpo_total_energy", unique_id="n19_total_energy", config_entry_id="n19", platform=_c.DOMAIN)
    _er_n19.add("sensor.hpo_outdoor_temp", unique_id="n19_outdoor_temp", config_entry_id="n19", platform=_c.DOMAIN)
    _er_n19.add("sensor.hpo_current_price", unique_id="n19_current_price", config_entry_id="n19", platform=_c.DOMAIN)
    _cfg_2z = _EC.from_mapping({
        _c.CONF_SCENARIO_SAVINGS_ENABLED: True,
        _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE,
        _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_ENTITY,
        _c.CONF_SCENARIO_ENTITY: "sensor.sc_p",
        _c.CONF_SCENARIO_CURRENCY_FACTOR: 10.0,
        _c.CONF_ENERGY_ENTITY: "sensor.hp_e",
    })
    _tm_2z = _TM(_TP(two_zone_enabled=True, upper_floor_heat_loss=0.12, lower_floor_heat_loss=0.08, house_heat_loss_scale=1.25))
    _entry_n19 = FakeEntry(entry_id="n19", data={"tibber_token": "t", "weather_entity": "w.h"}, options=dict(_cfg_2z.raw))
    _aio.run(_so.async_backfill_entry(
        hass=_hass_n19, entry=_entry_n19, ledger=_led_n19,
        ctx=_ss.BackfillContext(_cfg_2z, _GFS(), _OC(), _tm_2z, 1.0, 0.0, "SEK"),
        utc_now=_now, on_save=lambda: None, on_refresh=lambda: None,
    ))
    _r_n19 = _ss.merge_scenario_rows(_led_n19.savings_months(_now), _led_n19, _cfg_2z, _now)[0]
    R.check(
        "R11-SCEN-9 (N17+N19): two-zone u_calm, °F->°C DHW fallback, zero-energy guard (no NaN), EntryConfig.heat_pump_energy_entity",
        _cfg_2z.heat_pump_energy_entity == "sensor.hp_e"
        and abs(_tm_2z.effective_heat_loss_coefficient(_tm_2z.params.house_heat_loss_base) - 0.25) < 1e-6
        and _r_n19["scenario_coverage"] == 1.0
        and _r_n19["scenario_actual_sek"] == 0.0
        and _math.isfinite(_r_n19["scenario_baseline_sek"])
        and _r_n19["scenario_baseline_sek"] > 0.0,
        repr(_r_n19),
    )

    _hass_fee = FakeHass()
    _rec.install(_hass_fee)
    _rec_stats.record_statistics(
        _hass_fee,
        {
            "sensor.hpo_total_energy": [{"start": (_m_oct + _td(hours=h)).timestamp(), "end": (_m_oct + _td(hours=h + 1)).timestamp(), "change": 0.0} for h in range(48)],
            "sensor.hpo_outdoor_temp": [{"start": (_m_oct + _td(hours=h)).timestamp(), "end": (_m_oct + _td(hours=h + 1)).timestamp(), "mean": 2.0} for h in range(48)],
            "sensor.hpo_current_price": [{"start": (_m_oct + _td(hours=h)).timestamp(), "end": (_m_oct + _td(hours=h + 1)).timestamp(), "mean": 1.2} for h in range(48)],
        },
        metadata={
            "sensor.hpo_total_energy": {"unit_of_measurement": "kWh"},
            "sensor.hpo_outdoor_temp": {"unit_of_measurement": "°C"},
            "sensor.hpo_current_price": {"unit_of_measurement": "SEK/kWh"},
        },
    )
    _er_fee = _er.async_get(_hass_fee)
    _er_fee.add("sensor.hpo_total_energy", unique_id="fee_total_energy", config_entry_id="nfee", platform=_c.DOMAIN)
    _er_fee.add("sensor.hpo_outdoor_temp", unique_id="fee_outdoor_temp", config_entry_id="nfee", platform=_c.DOMAIN)
    _er_fee.add("sensor.hpo_current_price", unique_id="fee_current_price", config_entry_id="nfee", platform=_c.DOMAIN)
    _led_fee = _ML()
    for h in range(48):
        _t = _m_oct + _td(hours=h)
        _led_fee.observe_spot_and_settle_savings(_t, 1.0, {"baseline_kw": 2.0, "comfort_kw": 0.0, "power": 0.0, "grid_fee": 0.2}, 0.0, 1.0)
    _cfg_sc_fee = _EC.from_mapping({
        _c.CONF_SCENARIO_SAVINGS_ENABLED: True,
        _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE,
        _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_SCALED,
        _c.CONF_SCENARIO_SCALE: 2.0,
        _c.CONF_SCENARIO_OFFSET: 0.0,
    })
    _aio.run(_so.async_backfill_entry(
        hass=_hass_fee, entry=FakeEntry(entry_id="nfee", data={"tibber_token": "t", "weather_entity": "w.h"}, options=dict(_cfg_sc_fee.raw)),
        ledger=_led_fee, ctx=_ss.BackfillContext(_cfg_sc_fee, _GFS(mode="rules", fixed=0.2), _OC(), _tm_2z, 1.0, 0.0, "SEK"),
        utc_now=_now, on_save=lambda: None, on_refresh=lambda: None,
    ))
    _r_fee = _ss.merge_scenario_rows(_led_fee.savings_months(_now), _led_fee, _cfg_sc_fee, _now)[0]
    R.check(
        "R11-SCEN-9b: backfill CurrentPriceSensor minus fee(h) removes tariff fee before scaling spot",
        abs(_r_fee["scenario_baseline_sek"] - 211.2) < 0.05,
        repr(_r_fee),
    )

    _q_calls = 0
    _orig_stats = _rec_stats.statistics_during_period

    def _spy_stats(*a, **k):
        nonlocal _q_calls
        _q_calls += 1
        return _orig_stats(*a, **k)

    _rec_stats.statistics_during_period = _spy_stats
    try:
        _aio.run(_so.async_backfill_entry(
            hass=_hass_n19, entry=_entry_n19, ledger=_led_n19,
            ctx=_ss.BackfillContext(_cfg_2z, _GFS(), _OC(), _tm_2z, 1.0, 0.0, "SEK"),
            utc_now=_now, on_save=lambda: None, on_refresh=lambda: None,
        ))
    finally:
        _rec_stats.statistics_during_period = _orig_stats
    R.check("R11-SCEN-10: scenario_backfill_basis idempotence performs 0 recorder queries on repeat", _q_calls == 0, f"calls={_q_calls}")

    _led_ob = _ML()
    _t_sep = _dt(2026, 9, 5, 12, 0, tzinfo=_utc)
    for h in range(10):
        _led_ob.observe_spot_and_settle_savings(_t_sep + _td(hours=h), 1.0, {"baseline_kw": 2.0, "comfort_kw": 0.0, "power": 1.0, "grid_fee": 0.0}, 1.0, 1.0)
    _ss.backfill_analytical(_led_ob, _cfg_flat, _GFS(), _now)
    _aio.run(_so.async_backfill_entry(
        hass=FakeHass(), entry=_entry_n19, ledger=_led_ob,
        ctx=_ss.BackfillContext(_cfg_2z, _GFS(), _OC(), _tm_2z, 1.0, 0.0, "SEK"),
        utc_now=_now, on_save=lambda: None, on_refresh=lambda: None,
    ))
    _ob_row = _ss.merge_scenario_rows(_led_ob.savings_months(_now), _led_ob, _cfg_2z, _now)[0]
    R.check(
        "R11-SCEN-11: closed month with old scenario_basis & missing recorder sets scenario_other_basis=True and None values",
        _ob_row["scenario_other_basis"] is True and _ob_row["scenario_savings_sek"] is None,
        repr(_ob_row),
    )


_r11_scen_surface_accounting()

R.section("R11-OWNER-SCENARIO-SAVINGS: offer lifecycle, repair flow, and sensor surface")


def _r11_scen_surface_lifecycle() -> None:
    import asyncio as _aio
    import json as _json
    from datetime import datetime as _dt, timedelta as _td, timezone as _tz
    from unittest.mock import patch as _patch

    from homeassistant.const import EVENT_HOMEASSISTANT_STARTED as _EVENT_STARTED
    from homeassistant.core import is_callback as _is_callback
    from homeassistant.helpers import entity_registry as _er, storage as _ha_storage

    from heatpump_optimizer import const as _c, repairs as _repairs, scenario_offer as _so, sensor as _sensor

    _now = _dt(2026, 12, 14, 10, 15, tzinfo=_tz.utc)
    _rows_15m = [
        {
            "start": (_now + _td(minutes=15 * i)).isoformat(),
            "end": (_now + _td(minutes=15 * (i + 1))).isoformat(),
            "value": 50.0 + 10.0 * i,
        }
        for i in range(4)
    ]

    _ha_storage._DISK.clear()
    _hass_lc = FakeHass()
    _hass_lc.is_running = False
    _hass_lc.config.components.add("marketplace")
    _er_reg = _er.async_get(_hass_lc)
    _er_reg.add("sensor.nw_status", unique_id="nw1_status", config_entry_id="nw1", platform="nuclear_whatif")
    _er_reg.add("sensor.nw_actual", unique_id="nw1_se3_actual", config_entry_id="nw1", platform="nuclear_whatif")
    _er_reg.add("sensor.nw_se3", unique_id="nw1_se3_nuclear", config_entry_id="nw1", platform="nuclear_whatif")
    _hass_lc.states.set("sensor.nw_actual", FakeState("10", attributes={"hypothetical": False}))
    _hass_lc.states.set("sensor.nw_se3", FakeState("20", attributes={"unit_of_measurement": "EUR/MWh", "hypothetical": True, "today": _rows_15m}))
    _hpo_entry = FakeEntry(entry_id="e_lc", data={"tibber_token": "t", "weather_entity": "weather.home"}, options={})
    _hass_lc.config_entries.entries.append(_hpo_entry)
    with _patch.object(_so, "async_get_integration", side_effect=RuntimeError("missing")):
        _aio.run(_so.async_maybe_offer_external_integration(_hass_lc))
    _nw_entry = FakeEntry(entry_id="nw1", data={})
    _nw_entry.domain = "nuclear_whatif"
    _hass_lc.config_entries.entries.append(_nw_entry)
    _excl = set(_so.excluded_external_entities(_hass_lc))
    _cands = _so.candidate_external_entities(_hass_lc)
    R.check(
        "R11-SCEN-12: excluded_external_entities drops _status and _actual; candidate_external_entities picks nuclear sensor",
        {"sensor.nw_status", "sensor.nw_actual"} <= _excl and _cands == ["sensor.nw_se3"],
        f"excl={_excl!r} cands={_cands!r}",
    )

    _so.schedule_offer_discovery(_hass_lc, _hpo_entry, _spawn_on(_hass_lc))
    _listeners = _hass_lc.bus.listeners_for(_EVENT_STARTED)
    R.check(
        "R11-SCEN-13 (N15): EVENT_HOMEASSISTANT_STARTED listener registered with @callback",
        len(_listeners) == 1 and _is_callback(_listeners[0]),
        f"listeners={_listeners!r}",
    )

    # Strict-remove one-shot bus matching real HA: firing removes the listener so calling raw unsub raises ValueError
    _hass_strict = FakeHass()
    _hass_strict.is_running = False
    _strict_listeners: list[object] = []

    def _strict_listen_once(_ev: str, fn: object):
        _strict_listeners.append(fn)

        def _unsub() -> None:
            _strict_listeners.remove(fn)

        return _unsub

    _hass_strict.bus.async_listen_once = _strict_listen_once
    _unload_cbs: list[object] = []
    _strict_entry = FakeEntry(entry_id="e_strict", data={"tibber_token": "t", "weather_entity": "weather.home"}, options={})
    _strict_entry.async_on_unload = _unload_cbs.append
    _so.schedule_offer_discovery(_hass_strict, _strict_entry, _spawn_on(_hass_strict))
    _fired = list(_strict_listeners)
    _strict_listeners.clear()  # real HA pops the one-time listener before invoking it
    for _fn in _fired:
        _fn(None)
    _unload_err: Exception | None = None
    try:
        for _cb in _unload_cbs:
            _cb()
    except Exception as _err:  # noqa: BLE001
        _unload_err = _err
    R.check(
        "R11-SCEN-13b: unloading after EVENT_HOMEASSISTANT_STARTED fired does not double-remove the one-shot listener",
        len(_fired) == 1 and len(_unload_cbs) == 1 and _unload_err is None,
        f"fired={len(_fired)} unload_err={_unload_err!r}",
    )

    _hass_lc.config.components.add("nuclear_whatif")
    _aio.run(_so.async_maybe_offer_external_integration(_hass_lc))
    _issues = [i[:2] for i in getattr(_hass_lc, "issues", [])]
    _has_offer = (_c.DOMAIN, _so.ISSUE_EXTERNAL_OFFER) in _issues
    _rflow = _aio.run(_repairs.async_create_fix_flow(_hass_lc, _so.ISSUE_EXTERNAL_OFFER, {"entry_id": "e_lc"}))
    _rflow.hass = _hass_lc
    _rflow.issue_id = _so.ISSUE_EXTERNAL_OFFER
    _rflow.data = {"entry_id": "e_lc"}
    _rflow_res = _aio.run(_rflow.async_step_confirm({"offer_action": "decline"}))
    _stored_offer = _json.loads(_ha_storage._DISK.get(f"{_c.DOMAIN}_scenario_offer", "{}"))
    _stored_offer_d = _stored_offer.get("data", _stored_offer)
    _issues_after = [i[:2] for i in getattr(_hass_lc, "issues", [])]
    R.check(
        "R11-SCEN-14: post-restart raises scenario_external_offer; repair decline stores install_declined, connect_offered & connect_declined and clears issue",
        _has_offer
        and _stored_offer_d.get("install_declined") is True
        and _stored_offer_d.get("connect_offered") is True
        and _stored_offer_d.get("connect_declined") is True
        and _rflow_res.get("type") == "create_entry"
        and (_c.DOMAIN, _so.ISSUE_EXTERNAL_OFFER) not in _issues_after,
        f"has_offer={_has_offer} res={_rflow_res!r} offer={_stored_offer!r}",
    )

    _ha_storage._DISK.clear()
    _hass_lc2 = FakeHass()
    _hass_lc2.config.components.add("nuclear_whatif")
    _er_reg2 = _er.async_get(_hass_lc2)
    _er_reg2.add("sensor.nw_se3", unique_id="nw2_se3", config_entry_id="nw2", platform="nuclear_whatif")
    _hass_lc2.states.set("sensor.nw_se3", FakeState("20", attributes={"unit_of_measurement": "EUR/MWh", "hypothetical": True, "today": _rows_15m}))
    _hpo_e2 = FakeEntry(entry_id="e_lc2", data={"tibber_token": "t", "weather_entity": "weather.home"}, options={})
    _hass_lc2.config_entries.entries.append(_hpo_e2)
    _aio.run(_so.async_maybe_offer_external_integration(_hass_lc2))
    _rflow2 = _aio.run(_repairs.async_create_fix_flow(_hass_lc2, _so.ISSUE_EXTERNAL_OFFER, {"entry_id": "e_lc2"}))
    _rflow2.hass = _hass_lc2
    _rflow2.issue_id = _so.ISSUE_EXTERNAL_OFFER
    _rflow2.data = {"entry_id": "e_lc2"}
    _aio.run(_rflow2.async_step_confirm({
        "offer_action": "connect",
        _c.CONF_SCENARIO_ENTITY: "sensor.nw_se3",
        _c.CONF_SCENARIO_CURRENCY_FACTOR: 11.4,
    }))
    _conn_offer = _json.loads(_ha_storage._DISK.get(f"{_c.DOMAIN}_scenario_offer", "{}"))
    _conn_d = _conn_offer.get("data", _conn_offer)
    _conn_issues = [i[:2] for i in getattr(_hass_lc2, "issues", [])]
    R.check(
        "R11-SCEN-14b: repair connect writes external options, reloads entry, and persists connect_offered without connect_declined",
        _hpo_e2.options.get(_c.CONF_SCENARIO_SAVINGS_ENABLED) is True
        and _hpo_e2.options.get(_c.CONF_SCENARIO_SOURCE) == _c.SCENARIO_SOURCE_EXTERNAL
        and _hpo_e2.options.get(_c.CONF_SCENARIO_ENTITY) == "sensor.nw_se3"
        and _hpo_e2.options.get(_c.CONF_SCENARIO_CURRENCY_FACTOR) == 11.4
        and _hass_lc2.config_entries.reloaded == ["e_lc2"]
        and _conn_d.get("connect_offered") is True
        and _conn_d.get("connect_declined") is False
        and (_c.DOMAIN, _so.ISSUE_EXTERNAL_OFFER) not in _conn_issues,
        f"opts={_hpo_e2.options!r} reloaded={_hass_lc2.config_entries.reloaded!r} offer={_conn_offer!r}",
    )

    _coord_off = Coord(FakeHass(), FakeEntry(data={"tibber_token": "t", "weather_entity": "weather.home"}, options={}))
    _gv_off = _coord_off._grid_view()
    _coord_off.data = {"ready": True, **_gv_off}
    _sav_sensor_off = _sensor.MonthlySavingsSensor(_coord_off, _coord_off.entry)
    _coord_on = Coord(FakeHass(), FakeEntry(data={"tibber_token": "t", "weather_entity": "weather.home"}, options={_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_FLAT, _c.CONF_SCENARIO_FLAT_PRICE: 1.2}))
    _gv_on = _coord_on._grid_view()
    _coord_on.data = {"ready": True, **_gv_on}
    _sav_sensor_on = _sensor.MonthlySavingsSensor(_coord_on, _coord_on.entry)
    R.check(
        "R11-SCEN-15 (N3+N20): MonthlySavingsSensor omits scenario_savings when off and exposes it in _unrecorded_attributes when on",
        "scenario_savings" not in _gv_off
        and "scenario_savings" not in _sav_sensor_off.extra_state_attributes
        and "scenario_savings" in _sensor.MonthlySavingsSensor._unrecorded_attributes
        and _sav_sensor_on.extra_state_attributes.get("scenario_savings", {}).get("status") == "ok",
        f"off_gv={'scenario_savings' in _gv_off} on_attr={_sav_sensor_on.extra_state_attributes.get('scenario_savings')!r}",
    )


_r11_scen_surface_lifecycle()


def _r11_scen_coverage_and_mutants() -> None:
    """Exercise remaining branches and mutant sites across repairs, scenario_offer, scenario_savings."""
    import asyncio as _aio
    from dataclasses import replace as _replace
    import json as _json
    import math as _math
    from datetime import datetime as _dt, timedelta as _td, timezone as _tz
    from types import SimpleNamespace as _NS
    from homeassistant.components import recorder as _rec
    from homeassistant.components.recorder import statistics as _rec_stats
    from homeassistant.components.repairs import ConfirmRepairFlow as _ConfirmRepairFlow
    from homeassistant.const import EVENT_HOMEASSISTANT_STARTED as _EV_STARTED
    from homeassistant.helpers import entity_registry as _er, storage as _ha_storage
    from heatpump_optimizer import (
        config_flow as _cf,
        const as _c,
        grid_fee as _gf,
        ledger as _led,
        optimizer as _opt,
        repairs as _repairs,
        scenario_offer as _so,
        scenario_savings as _ss,
        setpoint_check as _spc,
        thermal_model as _tm,
    )
    from heatpump_optimizer.entry_config import EntryConfig as _ECfg

    _ha_storage._DISK.clear()

    # -- repairs.py branches ------------------------------------------------
    _h_rep = FakeHass()
    _er_rep = _er.async_get(_h_rep)
    _er_rep.add("sensor.nw_se3", unique_id="nw_se3", config_entry_id="nw", platform="nuclear_whatif")
    _h_rep.states.set(
        "sensor.nw_se3",
        FakeState("20", attributes={"unit_of_measurement": "EUR/MWh", "hypothetical": True, "today": [{"start": "2026-12-01T00:00:00+00:00", "value": 20.0}]}),
    )
    _e_rep = FakeEntry(entry_id="e_rep", data={"tibber_token": "t", "weather_entity": "weather.home"}, options={})
    _h_rep.config_entries.entries.append(_e_rep)

    _f_dhw = _aio.run(_repairs.async_create_fix_flow(_h_rep, _spc.ISSUE_DHW, {"entity_id": "number.dhw", "target": 52.0}))
    _f_dhw.hass = _h_rep
    _f_dhw.data = {"entity_id": "number.dhw", "target": 52.0}
    _res_dhw = _aio.run(_f_dhw.async_step_init(None))
    _f_space = _aio.run(_repairs.async_create_fix_flow(_h_rep, _spc.ISSUE_SPACE, None))
    _f_unk = _aio.run(_repairs.async_create_fix_flow(_h_rep, "unknown_repair_issue", None))
    _f_offer = _aio.run(_repairs.async_create_fix_flow(_h_rep, _so.ISSUE_EXTERNAL_OFFER, {"entry_id": "e_rep"}))
    _f_offer.hass = _h_rep
    _f_offer.issue_id = _so.ISSUE_EXTERNAL_OFFER
    _f_offer.data = {"entry_id": "e_rep"}
    _res_offer_init = _aio.run(_f_offer.async_step_init(None))
    _res_bad_fac = _aio.run(_f_offer.async_step_confirm({
        "offer_action": "connect",
        _c.CONF_SCENARIO_ENTITY: "sensor.nw_se3",
        _c.CONF_SCENARIO_CURRENCY_FACTOR: 0.0,
    }))
    _res_no_ent = _aio.run(_f_offer.async_step_confirm({
        "offer_action": "connect",
        _c.CONF_SCENARIO_ENTITY: "",
        _c.CONF_SCENARIO_CURRENCY_FACTOR: 1.0,
    }))
    R.check(
        "R11-SCEN-COV-1: repairs dispatch, init forms, and invalid connect errors",
        isinstance(_f_dhw, _repairs.DhwSetpointRepairFlow)
        and _res_dhw.get("type") == "form"
        and _res_dhw.get("step_id") == "confirm"
        and isinstance(_f_space, _ConfirmRepairFlow)
        and isinstance(_f_unk, _ConfirmRepairFlow)
        and _res_offer_init.get("type") == "form"
        and _res_offer_init.get("step_id") == "confirm"
        and _res_bad_fac.get("errors", {}).get(_c.CONF_SCENARIO_CURRENCY_FACTOR) == "scenario_invalid_number"
        and _res_no_ent.get("errors", {}).get(_c.CONF_SCENARIO_ENTITY) == "scenario_entity_required",
        f"dhw={_res_dhw!r} offer={_res_offer_init!r} bad={_res_bad_fac!r} no_ent={_res_no_ent!r}",
    )

    # -- scenario_offer.py discovery, filtering, validation, scaling --------
    _h_so = FakeHass()

    _nw_entry = FakeEntry(entry_id="nw_cfg")
    _nw_entry.domain = "nuclear_whatif"
    _h_so.config_entries.entries.append(_nw_entry)
    _ext_by_entry = _aio.run(_so._external_installed(_h_so))

    _er_so = _er.async_get(_h_so)
    _er_so.add("sensor.np_price", unique_id="np1", config_entry_id="np", platform="nordpool")
    _er_so.add("sensor.nw_diag", unique_id="nw_diag", config_entry_id="nw_cfg", platform="nuclear_whatif", entity_category="diagnostic")
    _er_so.add("sensor.nw_fallback", unique_id="nw_cfg_fallback", config_entry_id="nw_cfg", platform="nuclear_whatif")
    _excl_list = _so.excluded_external_entities(_h_so)
    _cand_fb = _so.candidate_external_entities(_h_so)
    _er_so.add("sensor.nw_pref", unique_id="nw_cfg_se3", config_entry_id="nw_cfg", platform="nuclear_whatif")
    _h_so.states.set("sensor.nw_pref", FakeState("25", attributes={"hypothetical": True, "today": [{"start": "2026-12-01T00:00:00+00:00", "value": 25.0}]}))
    _cand_pref = _so.candidate_external_entities(_h_so)
    _h_so.states.set("sensor.nw_diag", FakeState("25", attributes={"hypothetical": True, "today": [{"start": "2026-12-01T00:00:00+00:00", "value": 25.0}]}))

    _err_req = _so.validate_entity_selection(_h_so, None, _c.SCENARIO_SOURCE_EXTERNAL, "SEK", 1.0)
    _err_plat = _so.validate_entity_selection(_h_so, "sensor.np_price", _c.SCENARIO_SOURCE_EXTERNAL, "SEK", 1.0)
    _sel_cf = _so.currency_factor_selector()
    _err_flat_nan = _so.validate_scenario_input(_h_so, {_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_FLAT, _c.CONF_SCENARIO_FLAT_PRICE: "bad"}, {})
    _err_flat_neg = _so.validate_scenario_input(_h_so, {_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_FLAT, _c.CONF_SCENARIO_FLAT_PRICE: -0.5}, {})
    _err_flat_ok = _so.validate_scenario_input(_h_so, {_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_FLAT, _c.CONF_SCENARIO_FLAT_PRICE: 0.9}, {})
    _err_sc_bad = _so.validate_scenario_input(_h_so, {_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_SCALED, _c.CONF_SCENARIO_SCALE: -1.0, _c.CONF_SCENARIO_OFFSET: float("nan")}, {})
    _err_sc_ok = _so.validate_scenario_input(_h_so, {_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_SCALED, _c.CONF_SCENARIO_SCALE: 1.2, _c.CONF_SCENARIO_OFFSET: 0.1}, {})
    _err_cf_bad = _so.validate_scenario_input(_h_so, {_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_EXTERNAL, _c.CONF_SCENARIO_CURRENCY_FACTOR: 0.0}, {})

    # Offer guard branches (no HPO entries, enabled entry, already offered)
    _aio.run(_so.async_maybe_offer_external_integration(_h_so))
    _n_no_hpo = len(getattr(_h_so, "issues", []))
    _h_so.config_entries.entries.append(FakeEntry(entry_id="hpo1", options={_c.CONF_SCENARIO_SAVINGS_ENABLED: True}))
    _aio.run(_so.async_maybe_offer_external_integration(_h_so))
    _n_enabled = len(getattr(_h_so, "issues", []))
    _h_so.config_entries.entries[-1] = FakeEntry(entry_id="hpo2", options={})
    _aio.run(_so.async_save_offer_state(_h_so, {"install_declined": False, "connect_offered": True, "connect_declined": False}))
    _aio.run(_so.async_maybe_offer_external_integration(_h_so))
    _n_offered = len(getattr(_h_so, "issues", []))

    # Unload before startup event cancels listener
    _h_boot = FakeHass()
    _h_boot.is_running = False
    _h_boot.config.components.add("nuclear_whatif")
    _h_boot.config_entries.entries.append(FakeEntry(entry_id="hpo_b", options={}))
    _unload_cbs = []
    _stub_e = _NS(entry_id="hpo_b", async_on_unload=_unload_cbs.append)
    _so.schedule_offer_discovery(_h_boot, _stub_e, _spawn_on(_h_boot))
    _unload_cbs[0]()
    _unload_cbs[0]()
    _boot_listeners_after = _h_boot.bus.listeners_for(_EV_STARTED)

    # Stat ID, unit scaling, excluded live entity
    _h_so.states.set("sensor.nw_custom_stat", FakeState("10", attributes={"statistic_id": "custom:nw_stat"}))
    _sid_custom = _so._external_stat_id(_h_so, "sensor.nw_custom_stat")
    _sid_er = _so._external_stat_id(_h_so, "sensor.nw_pref")
    _sid_non_nw = _so._external_stat_id(_h_so, "sensor.np_price")
    _live_excl = _so.entry_live_scenario_state(
        _h_so,
        _ECfg.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_EXTERNAL, _c.CONF_SCENARIO_ENTITY: "sensor.nw_diag"}),
        "SEK",
        1.0,
        _dt(2026, 12, 1, 12, 0, tzinfo=_tz.utc),
        owner=None,
    )

    R.check(
        "R11-SCEN-COV-2: candidate/excluded filtering, validation & startup cancel",
        _ext_by_entry is True
        and "sensor.nw_diag" in _excl_list
        and _cand_fb == ["sensor.nw_fallback"]
        and _cand_pref == ["sensor.nw_pref"]
        and _err_req == {_c.CONF_SCENARIO_ENTITY: "scenario_entity_required"}
        and _err_plat == {_c.CONF_SCENARIO_ENTITY: "scenario_entity_not_price"}
        and _sel_cf.config["min"] == 0.001
        and _err_flat_nan == {_c.CONF_SCENARIO_FLAT_PRICE: "scenario_invalid_number"}
        and _err_flat_neg == {_c.CONF_SCENARIO_FLAT_PRICE: "scenario_invalid_number"}
        and _err_flat_ok == {}
        and _err_sc_bad == {_c.CONF_SCENARIO_SCALE: "scenario_invalid_number", _c.CONF_SCENARIO_OFFSET: "scenario_invalid_number"}
        and _err_sc_ok == {}
        and _err_cf_bad == {_c.CONF_SCENARIO_CURRENCY_FACTOR: "scenario_invalid_number"}
        and _n_no_hpo == 0 and _n_enabled == 0 and _n_offered == 0
        and _boot_listeners_after == []
        and _sid_custom == "custom:nw_stat"
        and _sid_er == "nuclear_whatif:se3"
        and _sid_non_nw is None
        and _so._scale_stat_value(2.0, "MWh", "kWh") == 2000.0
        and _so._scale_stat_value(2.0, "kWh", "kWh") == 2.0
        and _so._scale_stat_value(1500.0, "W", "kW") == 1.5
        and _so._scale_stat_value(2.0, "°C", "°C") == 2.0
        and _live_excl[0] is None and _live_excl[1] == "entity_unavailable",
        f"fb={_cand_fb!r} pref={_cand_pref!r} excl={_excl_list!r} sids={(_sid_custom, _sid_er, _sid_non_nw)!r} live={_live_excl!r}",
    )

    # -- Backfill executor abort, raw price stats, schedule_backfill & config/options acceptance --
    _h_bf = FakeHass()
    _rec.install(_h_bf)
    _er_bf = _er.async_get(_h_bf)
    _er_bf.add("sensor.hpo_other", unique_id="e_bf_other", config_entry_id="e_bf", platform=_c.DOMAIN)
    _e_bf = FakeEntry(
        entry_id="e_bf",
        data={"tibber_token": "t", "weather_entity": "weather.home"},
        options={
            _c.CONF_PRICE_ENTITY: "sensor.raw_spot",
            _c.CONF_SCENARIO_SAVINGS_ENABLED: True,
            _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE,
            _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_FLAT,
            _c.CONF_SCENARIO_FLAT_PRICE: 1.0,
            _c.CONF_GRID_FEE_MODE: _gf.MODE_RULES,
            _c.CONF_GRID_FEE_RULES: "Mon-Fri 08:00-18:00 = 0.2",
        },
    )
    _ts_nov = _dt(2026, 11, 2, 10, 0, tzinfo=_tz.utc)
    _ts_now = _dt(2026, 12, 10, 12, 0, tzinfo=_tz.utc)
    _h_start = int(_ts_nov.timestamp())
    _rec_stats.record_statistics(
        _h_bf,
        {
            "sensor.hpo_total_energy": [{"start": _h_start, "change": 2.0}, {"start": _h_start + 3600, "change": None}],
            "sensor.hpo_outdoor_temp": [{"start": _h_start, "mean": 2.0}],
            "sensor.raw_spot": [{"start": _h_start, "mean": 50.0}],
            "sensor.ext_scen": [{"start": _h_start, "mean": None}, {"start": _h_start + 3600, "mean": 30.0}],
        },
        {
            "sensor.hpo_total_energy": {"unit_of_measurement": "kWh"},
            "sensor.hpo_outdoor_temp": {"unit_of_measurement": "°C"},
            "sensor.raw_spot": {"unit_of_measurement": "SEK/kWh"},
            "sensor.ext_scen": {"unit_of_measurement": "SEK/kWh"},
        },
    )
    _cfg_bf = _ECfg.from_mapping({**_e_bf.data, **_e_bf.options})
    _tm_bf = _tm.ThermalModel(_tm.ThermalParameters())
    _oc_bf = _opt.OptimizationConfig()
    _sched_bf = _gf.GridFeeSchedule.from_config(_e_bf.options)
    _ctx_bf = _ss.BackfillContext(cfg=_cfg_bf, schedule=_sched_bf, opt_config=_oc_bf, thermal_model=_tm_bf, vat=1.25, surcharge=0.05)

    # _build_hourly_maps skips None rows and scales raw_price_id
    _targs_bf = _so._collect_stat_targets(_h_bf, _e_bf, _cfg_bf)
    _targs_bf["scen_ent_id"] = "sensor.ext_scen"
    _stats_q = _rec_stats.statistics_during_period(_h_bf, _ts_nov, _ts_nov + _td(hours=2), _targs_bf["stat_ids"] | {"sensor.ext_scen"}, "hour", None, {"mean", "change"})
    _meta_q = _rec_stats.get_metadata(_h_bf, statistic_ids=_targs_bf["stat_ids"] | {"sensor.ext_scen"})
    _hmaps_bf = _so._build_hourly_maps(_stats_q, _meta_q, _targs_bf, _ctx_bf, _tz.utc)

    # Mid-fetch basis mutation triggers cancellation abort
    _led_abort = _led.MonthlyLedger()
    _led_abort.add(_ts_nov, "savings_baseline", kwh=10.0, sek=12.0)
    _led_abort.observe_meta_mean(_ts_nov, _ss.SETTLED_HOURS_META, 24.0)
    _cfg_mut = _ECfg.from_mapping({**_e_bf.data, **_e_bf.options})
    _ctx_mut = _NS(cfg=_cfg_mut, schedule=_sched_bf, opt_config=_oc_bf, thermal_model=_tm_bf, vat=1.0, surcharge=0.0, feed_currency="SEK")
    _orig_exec = _h_bf.data[_rec.DATA_INSTANCE].async_add_executor_job

    async def _mutating_exec(fn, *args):
        res = await _orig_exec(fn, *args)
        _ctx_mut.cfg = _ECfg.from_mapping({**_e_bf.data, **_e_bf.options, _c.CONF_SCENARIO_FLAT_PRICE: 9.9})
        return res

    _h_bf.data[_rec.DATA_INSTANCE].async_add_executor_job = _mutating_exec
    _res_disabled = _aio.run(_so.async_backfill_entry(
        hass=_h_bf,
        entry=_e_bf,
        ledger=_led_abort,
        ctx=_ss.BackfillContext(cfg=_ECfg.from_mapping({}), schedule=_sched_bf, opt_config=_oc_bf, thermal_model=_tm_bf),
        utc_now=_ts_now,
        on_save=lambda: None,
        on_refresh=lambda: None,
    ))
    _res_abort = _aio.run(_so.async_backfill_entry(
        hass=_h_bf,
        entry=_e_bf,
        ledger=_led_abort,
        ctx=_ctx_mut,
        utc_now=_ts_now,
        on_save=lambda: None,
        on_refresh=lambda: None,
    ))

    # schedule_backfill + on_ledger_loaded + task cleanup
    def _keyed_by(hass, entry_id: str) -> list[str]:
        """The hass.data buckets holding state under ``entry_id``."""
        return [key for key, held in hass.data.items() if isinstance(held, dict) and entry_id in held]

    async def _run_schedule() -> tuple[bool, int]:
        _h_sb = FakeHass()
        _saves: list[int] = []
        _refs: list[int] = []
        _unload_sb = []
        _tasks_sb = []
        _led_sb = _led.MonthlyLedger()
        _led_sb.add(_ts_now, "savings_baseline", kwh=1.0, sek=1.0)
        _e_sb = FakeEntry(entry_id="e_sb", data=_e_bf.data, options=_e_bf.options)

        def _spawn_bg(_h, coro, name=""):
            t = _aio.create_task(coro)
            _tasks_sb.append(t)
            return t

        async def _refresh_sb() -> None:
            _refs.append(1)

        _e_sb.async_create_background_task = _spawn_bg
        _e_sb.async_on_unload = _unload_sb.append
        _so.on_ledger_loaded(
            _h_sb, _e_sb, _led_sb, lambda: _gf.GridFeeSchedule(), lambda: _saves.append(1),
            opt_config=_oc_bf, thermal_model=_tm_bf, refresh=_refresh_sb,
            spawn=lambda coro, **_k: _spawn_bg(None, coro),
        )
        for t in _tasks_sb:  # the backfill's own refresh joins it as it ends
            try:
                await t
            except _aio.CancelledError:
                pass
        _done_clean = all(t.done() for t in _tasks_sb)
        # #4469: nothing of the backfill is in hass.data, and the entry's own registry started it.
        return _done_clean and _unload_sb == [] and not _keyed_by(_h_sb, "e_sb") and _refs == [1], len(_saves)

    _task_cleaned, _save_count = _aio.run(_run_schedule())

    # ConfigFlow + OptionsFlow scenario_savings + after_user_step + placeholder + pending
    _ha_storage._DISK.clear()
    _h_fl = FakeHass()
    _er_fl = _er.async_get(_h_fl)
    _er_fl.add("sensor.nw_diag", unique_id="nw_diag", config_entry_id="nw", platform="nuclear_whatif", entity_category="diagnostic")
    _er_fl.add("sensor.nw_eur", unique_id="nw_eur", config_entry_id="nw", platform="nuclear_whatif")
    _h_fl.states.set("sensor.nw_eur", FakeState("20", attributes={"unit_of_measurement": "EUR/MWh", "hypothetical": True, "today": [{"start": "2026-12-01T00:00:00+00:00", "value": 20.0}]}))

    _h_fl.config.components.add("nuclear_whatif")
    _err_excl_sel = _so.validate_entity_selection(_h_fl, "sensor.nw_diag", _c.SCENARIO_SOURCE_EXTERNAL, "SEK", 1.0)
    _err_mism_sel = _so.validate_entity_selection(_h_fl, "sensor.nw_eur", _c.SCENARIO_SOURCE_EXTERNAL, "SEK", 1.0)
    _sel_tpl_ent = _so.entity_selector(_h_fl, {_c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE})
    _err_off_val = _so.validate_scenario_input(_h_fl, {_c.CONF_SCENARIO_SAVINGS_ENABLED: False}, {})
    _err_ext_ok = _so.validate_scenario_input(_h_fl, {_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_EXTERNAL, _c.CONF_SCENARIO_ENTITY: "sensor.nw_eur", _c.CONF_SCENARIO_CURRENCY_FACTOR: 11.4}, {})
    _pend_field = _so.pending_scenario_field(_h_fl, _ECfg.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_SCALED, _c.CONF_SCENARIO_SCALE: 1.0, _c.CONF_SCENARIO_OFFSET: 0.25}), 2.0, _ts_now, owner=None)

    _cf_flow = _cf.HeatPumpOptimizerConfigFlow()
    _cf_flow.hass = _h_fl
    _cf_flow._data = {"tibber_token": "t", "weather_entity": "weather.home", _c.CONF_SCENARIO_SAVINGS_ENABLED: True}
    _cf_reconf = _cf.HeatPumpOptimizerConfigFlow()
    _cf_reconf.hass = _h_fl
    _cf_reconf._data = {"tibber_token": "t", "weather_entity": "weather.home"}
    _cf_reconf._reconfigure_entry = FakeEntry(entry_id="e_rc", data={}, options={})
    _res_after_rc = _aio.run(_so.after_user_step(_cf_reconf, {"tibber_token": "t"}))
    _cf_after_on = _cf.HeatPumpOptimizerConfigFlow()
    _cf_after_on.hass = _h_fl
    _cf_after_on._data = {"tibber_token": "t", "weather_entity": "weather.home"}
    _res_after_on = _aio.run(_so.after_user_step(_cf_after_on, {_c.CONF_SCENARIO_SAVINGS_ENABLED: True}))
    _cf_after_off = _cf.HeatPumpOptimizerConfigFlow()
    _cf_after_off.hass = _h_fl
    _cf_after_off._data = {"tibber_token": "t", "weather_entity": "weather.home", _c.CONF_SCENARIO_ENTITY: "sensor.old"}
    _res_after_off = _aio.run(_so.after_user_step(_cf_after_off, {_c.CONF_SCENARIO_SAVINGS_ENABLED: False}))

    _res_cf = _aio.run(_cf_flow.async_step_scenario_savings({
        _c.CONF_SCENARIO_SAVINGS_ENABLED: True,
        _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE,
        _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_FLAT,
        _c.CONF_SCENARIO_FLAT_PRICE: 1.1,
    }))
    _cf_offer = _json.loads(_ha_storage._DISK.get(f"{_c.DOMAIN}_scenario_offer", "{}"))
    _res_cf_dec = _aio.run(_cf_flow.async_step_scenario_savings({_c.CONF_SCENARIO_SAVINGS_ENABLED: False}))
    _cf_decl_offer = _json.loads(_ha_storage._DISK.get(f"{_c.DOMAIN}_scenario_offer", "{}"))

    _ha_storage._DISK.clear()
    _e_of = FakeEntry(entry_id="e_of", data={"tibber_token": "t", "weather_entity": "weather.home"}, options={_c.CONF_SCENARIO_SAVINGS_ENABLED: False})
    _of_flow = _cf.HeatPumpOptimizerOptionsFlow(_e_of)
    _of_flow.hass = _h_fl
    _res_of = _aio.run(_of_flow.async_step_scenario_savings({
        _c.CONF_SCENARIO_SAVINGS_ENABLED: True,
        _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE,
        _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_FLAT,
        _c.CONF_SCENARIO_FLAT_PRICE: 1.1,
    }))
    _of_offer = _json.loads(_ha_storage._DISK.get(f"{_c.DOMAIN}_scenario_offer", "{}"))
    _e_of2 = FakeEntry(entry_id="e_of2", data={"tibber_token": "t", "weather_entity": "weather.home"}, options={_c.CONF_SCENARIO_SAVINGS_ENABLED: True})
    _of_flow2 = _cf.HeatPumpOptimizerOptionsFlow(_e_of2)
    _of_flow2.hass = _h_fl
    _res_of_dec = _aio.run(_of_flow2.async_step_scenario_savings({_c.CONF_SCENARIO_SAVINGS_ENABLED: False}))
    _of_decl_offer = _json.loads(_ha_storage._DISK.get(f"{_c.DOMAIN}_scenario_offer", "{}"))

    R.check(
        "R11-SCEN-COV-3: backfill hourly maps, basis abort guard, task scheduling, and flow acceptance",
        len(_hmaps_bf["actual_kwh"]) == 1
        and abs(_hmaps_bf["spot_price"][_h_start] - (50.0 * 1.25 + 0.05)) < 1e-6
        and _res_disabled == "ok"
        and _res_abort == "ok"
        and _ss.SCENARIO_BASELINE_LINE not in _led_abort.months.get("2026-11", {}).get("lines", {})
        and _task_cleaned is True and _save_count == 1
        and _err_excl_sel == {_c.CONF_SCENARIO_ENTITY: "scenario_entity_not_price"}
        and _err_mism_sel == {_c.CONF_SCENARIO_CURRENCY_FACTOR: "scenario_currency_mismatch"}
        and "integration" not in _sel_tpl_ent.config["filter"][0]
        and _err_off_val == {} and _err_ext_ok == {}
        and _pend_field == {"scenario_price": 2.25}
        and _res_after_rc.get("step_id") == "user_sensors"
        and _res_after_on.get("step_id") == "scenario_savings"
        and _res_after_off.get("step_id") == "user_sensors"
        and _c.CONF_SCENARIO_ENTITY not in _cf_after_off._data
        and _res_cf.get("step_id") == "user_sensors"
        and _cf_offer.get("data", _cf_offer).get("connect_declined") is False
        and _res_cf_dec.get("step_id") == "user_sensors"
        and _cf_decl_offer.get("data", _cf_decl_offer).get("connect_declined") is True
        and _res_of.get("type") != "form"
        and _of_offer.get("data", _of_offer).get("connect_declined") is False
        and _res_of_dec.get("type") != "form"
        and _of_decl_offer.get("data", _of_decl_offer).get("connect_declined") is True,
        f"hmaps={_hmaps_bf!r} res=({_res_disabled},{_res_abort}) clean={_task_cleaned} saves={_save_count} pend={_pend_field!r}",
    )

    # Offer declined: a disabled install with a configured scenario entity leaves no scenario footprint.
    _cfg_dis_ext = _ECfg.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: False, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_EXTERNAL, _c.CONF_SCENARIO_ENTITY: "sensor.nw_eur", _c.CONF_SCENARIO_CURRENCY_FACTOR: 11.4})
    _reads_dis: list[str] = []
    _get_orig = _h_fl.states.get
    _h_fl.states.get = lambda eid, *a: (_reads_dis.append(eid), _get_orig(eid, *a))[1]
    try:
        _pend_dis = _so.pending_scenario_field(_h_fl, _cfg_dis_ext, 2.0, _ts_now, owner=None)
    finally:
        del _h_fl.states.get
    _h_dis = FakeHass()
    _unload_dis: list = []
    _spawn_dis: list[str] = []
    _e_dis = FakeEntry(entry_id="e_dis", data={"tibber_token": "t", "weather_entity": "weather.home"}, options={_c.CONF_SCENARIO_SAVINGS_ENABLED: False})
    _e_dis.async_on_unload = _unload_dis.append
    _e_dis.async_create_background_task = lambda _h, coro, name="": (_spawn_dis.append(name), coro.close())[1]
    _led_dis = _led.MonthlyLedger()
    _led_dis.add(_ts_now, "savings_baseline", kwh=1.0, sek=1.0)
    _led_dis_before = _json.dumps(_led_dis.months, sort_keys=True, default=str)

    async def _never_refreshed() -> None:
        _spawn_dis.append("refresh")

    _so.on_ledger_loaded(
        _h_dis, _e_dis, _led_dis, lambda: _gf.GridFeeSchedule(), lambda: None,
        opt_config=_oc_bf, thermal_model=_tm_bf, refresh=_never_refreshed,
        spawn=lambda coro, **_k: (_spawn_dis.append("spawn"), coro.close())[1])
    R.check(
        "R11-SCEN-OFF-1: offer declined reads zero scenario states, holds nothing for the entry and spawns no backfill",
        _pend_dis == {} and _reads_dis == []
        and not _keyed_by(_h_dis, "e_dis") and _unload_dis == []
        and _spawn_dis == [] and _json.dumps(_led_dis.months, sort_keys=True, default=str) == _led_dis_before,
        f"pend={_pend_dis!r} reads={_reads_dis!r} held={_keyed_by(_h_dis, "e_dis")!r} unload={_unload_dis!r} spawn={_spawn_dis!r}",
    )

    # -- scenario_savings.py uncovered branches ------------------------------
    _cfg_off = _ECfg.from_mapping({})
    _cfg_ext = _ECfg.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_EXTERNAL, _c.CONF_SCENARIO_ENTITY: "sensor.nw"})
    _cfg_scl = _ECfg.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_SCALED, _c.CONF_SCENARIO_SCALE: 1.5, _c.CONF_SCENARIO_OFFSET: 0.2})
    _cfg_scl1 = _ECfg.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_SCALED, _c.CONF_SCENARIO_SCALE: 1.0, _c.CONF_SCENARIO_OFFSET: 0.25})
    _cfg_ent = _ECfg.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_ENTITY, _c.CONF_SCENARIO_ENTITY: "sensor.alt"})
    _cfg_badf = _replace(_cfg_ext, scenario_currency_factor=0.0)

    _led_ss = _led.MonthlyLedger()
    _ss.clear_scenario_month(_led_ss, "1999-01")

    _live_off = _ss.resolve_live_price(_cfg_off, "SEK", 1.0, None, 1.0, 0.0, _ts_now, owner=None)
    _live_sc_none = _ss.resolve_live_price(_cfg_scl, "SEK", None, None, 1.0, 0.0, _ts_now, owner=None)
    _live_sc_val = _ss.resolve_live_price(_cfg_scl, "SEK", 2.0, None, 1.0, 0.0, _ts_now, owner=None)
    _live_tpl_ent = _ss._resolve_template_price(_cfg_ent, 2.0)
    _live_none_st = _ss.resolve_live_price(_cfg_ent, "SEK", 2.0, None, 1.0, 0.0, _ts_now, owner=None)
    _live_unavail = _ss.resolve_live_price(_cfg_ent, "SEK", 2.0, FakeState("unavailable", attributes={}), 1.0, 0.0, _ts_now, owner=None)
    _live_empty_attr = _ss.resolve_live_price(_cfg_ent, "SEK", 2.0, FakeState("10", attributes={}), 1.0, 0.0, _ts_now, owner=None)
    _live_bad_rows = _ss.resolve_live_price(_cfg_ent, "SEK", 2.0, FakeState("10", attributes={"today": [{"bad": 1}]}), 1.0, 0.0, _ts_now, owner=None)
    _live_bad_fac = _ss.resolve_live_price(_cfg_badf, "SEK", 2.0, FakeState("10", attributes={"today": [{"start": "2026-12-10T12:00:00+00:00", "value": 1.0}]}), 1.0, 0.0, _ts_now, owner=None)
    _live_bad_ts = _ss.resolve_live_price(_cfg_ent, "SEK", 2.0, FakeState("10", attributes={"today": [{"start": "not-iso", "value": 1.0}]}), 1.0, 0.0, _ts_now, owner=None)
    _live_oob = _ss.resolve_live_price(_cfg_ent, "SEK", 2.0, FakeState("10", attributes={"today": [{"start": "2020-01-01T00:00:00+00:00", "value": 1.0}]}), 1.0, 0.0, _ts_now, owner=None)

    # prepare_open_month + book_interval guards
    _led_open = _led.MonthlyLedger()
    _led_open.add(_ts_now, "savings_baseline", kwh=5.0, sek=5.0)
    _ss._set_meta(_led_open, _ts_now, _ss.SCENARIO_BASIS_META, float(_ss.scenario_basis(_cfg_scl)))
    _ss._set_meta(_led_open, _ts_now, _ss.SCENARIO_LIVE_START_META, float(_ss.utc_hour_floor(_ts_now - _td(hours=5)).timestamp()))
    _b1, _c1 = _ss.prepare_open_month(_led_open, _cfg_scl, _ts_now)
    _b2, _c2 = _ss.prepare_open_month(_led_open, _cfg_scl1, _ts_now)

    _led_bk = _led.MonthlyLedger()
    _ss.book_interval(_led_bk, _ts_now, _cfg_scl, {"baseline_kw": 2.0, "scenario_price": 1.0}, 1.0, 0.25, False, utc_now=_ts_now)
    _ss.book_interval(_led_bk, _ts_now, _cfg_scl, {"baseline_kw": 2.0, "scenario_price": 1.0}, 1.0, 0.0, True, utc_now=_ts_now)
    _ss.book_interval(_led_bk, _ts_now, _cfg_scl, {"baseline_kw": 2.0, "scenario_price": 1.0}, 1.0, 0.25, True, utc_now=_ts_now)
    _ss.book_interval(_led_bk, _ts_now - _td(hours=2), _cfg_scl, {"baseline_kw": 2.0, "scenario_price": 1.0}, 1.0, 0.25, True, utc_now=_ts_now)
    _ss.book_interval(_led_bk, _ts_now, _cfg_scl1, {"baseline_kw": 2.0, "scenario_price": 1.0}, 1.0, 0.25, True, utc_now=_ts_now)

    # uniform_month_fee, _analytical_formula, backfill_analytical
    _uf_unk = _ss.uniform_month_fee(_NS(mode="other", fixed=0.0, rules=[]), "2026-12")
    _uf_match = _ss.uniform_month_fee(
        _gf.GridFeeSchedule(
            mode=_gf.MODE_RULES,
            fixed=0.1,
            rules=[_gf.FeeRule(rate=0.0), _gf.FeeRule(rate=0.5, months=frozenset({1})), _gf.FeeRule(rate=0.2, months=frozenset({12}))],
        ),
        "2026-12",
    )
    _uf_tou = _ss.uniform_month_fee(
        _gf.GridFeeSchedule(mode=_gf.MODE_RULES, fixed=0.1, rules=[_gf.FeeRule(rate=0.2, days=frozenset({0}))]),
        "2026-12",
    )
    _af_ext = _ss._analytical_formula(_cfg_ext, 0.1)
    _af_scl1 = _ss._analytical_formula(_cfg_scl1, None)
    _led_ba = _led.MonthlyLedger()
    _led_ba.add(_dt(2026, 10, 5, tzinfo=_tz.utc), "spot", kwh=1.0, sek=1.0)
    _ba_off = _ss.backfill_analytical(_led_ba, _cfg_off, _gf.GridFeeSchedule(), _ts_now)
    _ba_nob = _ss.backfill_analytical(_led_ba, _cfg_scl1, _gf.GridFeeSchedule(), _ts_now)
    _ana_nob = _ss._apply_analytical_month(_led_ba, "2026-10", _cfg_scl1, _gf.GridFeeSchedule(), _ss.scenario_basis(_cfg_scl1), _ts_now)

    # backfill_from_hourly: entity status, flat TOU w/ comfort, entity fee + scaled spot + low-weight DHW, open month
    _ctx_off = _ss.BackfillContext(cfg=_cfg_off, schedule=_gf.GridFeeSchedule(), opt_config=_oc_bf, thermal_model=_tm_bf)
    _bf_off = _ss.backfill_from_hourly(_led_ba, _ctx_off, {}, {"2026-10": _ts_now}, _ts_now)
    _bf_badf = _ss.backfill_from_hourly(_led_ba, _ss.BackfillContext(cfg=_cfg_badf, schedule=_gf.GridFeeSchedule(), opt_config=_oc_bf, thermal_model=_tm_bf), {}, {"2026-10": _ts_now}, _ts_now)
    _bf_curm = _ss.backfill_from_hourly(_led_ba, _ss.BackfillContext(cfg=_cfg_ext, schedule=_gf.GridFeeSchedule(), opt_config=_oc_bf, thermal_model=_tm_bf, feed_currency="SEK"), {"scenario_currency": "EUR"}, {"2026-10": _ts_now}, _ts_now)

    _m_oct = _dt(2026, 10, 1, 0, 0, tzinfo=_tz.utc)
    _h_oct = [int((_m_oct + _td(hours=i)).timestamp()) for i in range(6)]
    _led_pb = _led.MonthlyLedger()
    _led_pb.add(_m_oct, "savings_baseline", kwh=20.0, sek=25.0)
    _led_pb.add(_m_oct, "savings_actual", kwh=15.0, sek=18.0)
    _led_pb.add(_m_oct, _ss.SAVINGS_COMFORT_LINE, kwh=2.0, sek=3.0)
    _led_pb.add(_m_oct, "dhw", kwh=5.0, sek=6.0)
    _led_pb.observe_meta_mean(_m_oct, _ss.SETTLED_HOURS_META, 6.0)
    _led_pb.add(_dt(2026, 9, 1, tzinfo=_tz.utc), "spot", kwh=1.0, sek=1.0)
    # Closed month with pre-populated matching backfill basis to hit 649 skip
    _led_pb.add(_dt(2026, 8, 1, tzinfo=_tz.utc), "savings_baseline", kwh=1.0, sek=1.0)
    _ss._set_meta(_led_pb, _dt(2026, 8, 1, tzinfo=_tz.utc), _ss.SCENARIO_BACKFILL_BASIS_META, float(_ss.scenario_basis(_cfg_bf)))
    # Open month with settled_pre > 0 and warm tout for _thermostat_dhw_weights
    _m_dec = _dt(2026, 12, 1, 0, 0, tzinfo=_tz.utc)
    _h_dec = [int((_m_dec + _td(hours=i)).timestamp()) for i in range(2)]
    _led_pb.add(_m_dec, "savings_baseline", kwh=6.0, sek=8.0)
    _led_pb.add(_m_dec, "savings_actual", kwh=4.0, sek=5.0)
    _led_pb.observe_meta_mean(_m_dec, _ss.SETTLED_HOURS_META, 4.0)

    _hourly_pb = {
        "actual_kwh": {_h_oct[0]: 2.0, _h_oct[1]: float("nan"), _h_dec[0]: 1.5, _h_dec[1]: 1.5},
        "outdoor_temp": {_h_oct[0]: 0.0, _h_oct[1]: 0.0, _h_dec[0]: 30.0, _h_dec[1]: 30.0},
    }
    _cut_pb = {"2026-09": _dt(2026, 10, 1, tzinfo=_tz.utc), "2026-08": _dt(2026, 9, 1, tzinfo=_tz.utc), "2026-10": _dt(2026, 11, 1, tzinfo=_tz.utc), "2026-12": _m_dec + _td(hours=2)}
    _res_pb_flat = _ss.backfill_from_hourly(_led_pb, _ctx_bf, _hourly_pb, _cut_pb, _ts_now)

    # MODE_ENTITY + scaled scenario + external missing bucket guards
    _led_entf = _led.MonthlyLedger()
    _led_entf.add(_m_oct, "savings_baseline", kwh=10.0, sek=12.0)
    _led_entf.add(_m_oct, "savings_actual", kwh=8.0, sek=9.0)
    _led_entf.observe_meta_mean(_m_oct, _ss.SETTLED_HOURS_META, 4.0)
    _ctx_entf = _ss.BackfillContext(cfg=_cfg_scl, schedule=_gf.GridFeeSchedule(mode=_gf.MODE_ENTITY, fixed=0.1), opt_config=_oc_bf, thermal_model=_tm_bf)
    _hourly_entf = {
        "actual_kwh": {_h_oct[0]: 2.0, _h_oct[1]: 2.0, _h_oct[2]: 2.0},
        "outdoor_temp": {_h_oct[0]: 2.0, _h_oct[1]: 2.0, _h_oct[2]: 2.0},
        "grid_fee": {_h_oct[0]: 0.3, _h_oct[2]: 0.3},
        "spot_price": {_h_oct[0]: 1.0},
    }
    _res_pb_scl = _ss.backfill_from_hourly(_led_entf, _ctx_entf, _hourly_entf, {"2026-10": _m_oct + _td(hours=3)}, _ts_now)

    _led_extf = _led.MonthlyLedger()
    _led_extf.add(_m_oct, "savings_baseline", kwh=10.0, sek=12.0)
    _led_extf.observe_meta_mean(_m_oct, _ss.SETTLED_HOURS_META, 2.0)
    _res_pb_ext = _ss.backfill_from_hourly(
        _led_extf,
        _ss.BackfillContext(cfg=_cfg_ext, schedule=_gf.GridFeeSchedule(), opt_config=_oc_bf, thermal_model=_tm_bf),
        {"actual_kwh": {_h_oct[0]: 2.0}, "outdoor_temp": {_h_oct[0]: 2.0}, "scenario_price": {}},
        {"2026-10": _m_oct + _td(hours=1)},
        _ts_now,
    )

    # merge_scenario_rows: disabled, missing month, open month with build_savings_row -> None
    _rows_in = [{"month": "2099-01"}, {"month": "2026-12"}]
    _merged_off = _ss.merge_scenario_rows(_rows_in, _led_bk, _cfg_off, _ts_now)
    _led_mr = _led.MonthlyLedger()
    _led_mr.add(_m_dec, _ss.SCENARIO_BASELINE_LINE, kwh=10.0, sek=12.0)
    _led_mr.add(_m_dec, _ss.SCENARIO_ACTUAL_LINE, kwh=8.0, sek=9.0)
    _ss._set_meta(_led_mr, _m_dec, _ss.SCENARIO_BASIS_META, float(_ss.scenario_basis(_cfg_scl)))
    _led_mr.observe_meta_mean(_m_dec, _ss.SCENARIO_ELIGIBLE_HOURS_META, 2.0)
    _led_mr.observe_meta_mean(_m_dec, _ss.SCENARIO_HOURS_META, 2.0)
    _merged_on = _ss.merge_scenario_rows(_rows_in, _led_mr, _cfg_scl, _m_dec + _td(minutes=5))

    R.check(
        "R11-SCEN-COV-4: scenario_savings labels, live guards, uniform fees, Path B & merge guards",
        _ss.scenario_label(_cfg_ext, "SEK") == "sensor.nw"
        and "spot * 1.5 + 0.2 SEK/kWh" == _ss.scenario_label(_cfg_scl, "SEK")
        and _ss.scenario_label(_cfg_ent, "SEK") == "sensor.alt"
        and _live_off == (None, "ok")
        and _live_sc_none == (None, "ok")
        and _live_sc_val == (3.2, "ok")
        and _live_tpl_ent == (None, "entity_unavailable")
        and _live_none_st == (None, "entity_unavailable")
        and _live_unavail == (None, "entity_unavailable")
        and _live_empty_attr == (None, "entity_unavailable")
        and _live_bad_rows == (None, "entity_unavailable")
        and _live_bad_fac == (None, "entity_unavailable")
        and _live_bad_ts == (None, "entity_unavailable")
        and _live_oob == (None, "entity_unavailable")
        and _c1 < _ts_now.timestamp() and _b1 != _b2
        and len(_led_bk.months["2026-12"]["lines"][_ss.SCENARIO_BASELINE_LINE]) > 0
        and _uf_unk == 0.0 and abs(_uf_match - 0.3) < 1e-9 and _uf_tou is None
        and _af_ext is None and _af_scl1 == (1.0, 0.25)
        and _ba_off == [] and _ba_nob == [] and _ana_nob is False
        and _bf_off == "ok" and _bf_badf == "entity_unavailable" and _bf_curm == "currency_mismatch"
        and _res_pb_flat == "ok" and _ss.SCENARIO_COMFORT_LINE in _led_pb.months["2026-10"]["lines"]
        and _res_pb_scl == "ok" and _res_pb_ext == "ok"
        and _merged_off is _rows_in
        and _merged_on[0] == {"month": "2099-01"} and _merged_on[1] == {"month": "2026-12"},
        f"live={(_live_off, _live_sc_val, _live_bad_ts)!r} uf={(_uf_unk, _uf_match, _uf_tou)!r} bf={(_bf_badf, _bf_curm, _res_pb_flat)!r} merge={_merged_on!r}",
    )


def _r11_scen_ext_placeholder_cov():
    import asyncio as _aio
    from homeassistant.helpers import storage as _ha_storage
    from heatpump_optimizer import config_flow as _cf
    from heatpump_optimizer import repairs as _rep

    _saved_disk = dict(_ha_storage._DISK)
    try:
        _ha_storage._DISK.clear()
        _h_clean = FakeHass()
        # hacs/default#14201: no config or options dialog promotes another project. The
        # clean install (nothing declined, ha-nuclear-whatif not installed) is the one the
        # pitch rendered for; each scenario_savings form there carries the currency alone.
        _cf_clean = _cf.HeatPumpOptimizerConfigFlow()
        _cf_clean.hass = _h_clean
        _cf_clean._data = {"tibber_token": "t", "weather_entity": "weather.home"}
        _of_clean = _cf.HeatPumpOptimizerOptionsFlow(FakeEntry(entry_id="e_clean", data=dict(_cf_clean._data)))
        _of_clean.hass = _h_clean
        _ph = {name: dict(_aio.run(flow.async_step_scenario_savings(None)).get("description_placeholders") or {})
               for name, flow in (("config", _cf_clean), ("options", _of_clean))}
        _h_clean.states.set("sensor.nw_scen", FakeState("1.0", attributes={"hypothetical": True, "unit_of_measurement": "SEK/kWh", "today": [{"start": "2026-12-01T00:00:00+00:00", "value": 1.0}]}))
        _flow = _rep.ScenarioExternalOfferRepairFlow()
        _flow.hass = _h_clean
        _flow.data = None
        _form_res = _aio.run(_flow.async_step_confirm(None))
        _conn_res = _aio.run(_flow._apply_connect(None, {_FL_C.CONF_SCENARIO_ENTITY: "sensor.nw_scen", _FL_C.CONF_SCENARIO_CURRENCY_FACTOR: 1.0}, "SEK"))
        _conn_min = _aio.run(_flow._apply_connect(None, {_FL_C.CONF_SCENARIO_ENTITY: "sensor.nw_scen", _FL_C.CONF_SCENARIO_CURRENCY_FACTOR: 0.001}, "SEK"))
        _conn_max = _aio.run(_flow._apply_connect(None, {_FL_C.CONF_SCENARIO_ENTITY: "sensor.nw_scen", _FL_C.CONF_SCENARIO_CURRENCY_FACTOR: 1000.0}, "SEK"))
        _step_res = _aio.run(_flow.async_step_confirm({"offer_action": "connect", _FL_C.CONF_SCENARIO_ENTITY: "sensor.nw_scen", _FL_C.CONF_SCENARIO_CURRENCY_FACTOR: 1.0}))
    finally:
        _ha_storage._DISK.clear()
        _ha_storage._DISK.update(_saved_disk)
    _pkg = _fl_pathlib.Path(_cf.__file__).parent
    _offer_text = [
        f"{p.name}:{sect}" for p in [_pkg / "strings.json", *sorted((_pkg / "translations").glob("*.json"))]
        for sect in ("config", "options")
        if any(w in _fl_json.loads(p.read_text(encoding="utf-8"))[sect]["step"]["scenario_savings"]["description"]
               for w in ("{external_offer}", "nuclear"))
    ]
    R.check(
        "R11-SCEN-COV-5: the config and options scenario_savings forms carry no external offer "
        "(text or placeholder, every strings file); the repair still connects ha-nuclear-whatif",
        _ph == {"config": {"currency": _ph["config"].get("currency")}, "options": {"currency": _ph["options"].get("currency")}}
        and all(_ph[k]["currency"] for k in _ph)
        and not _offer_text
        and _form_res.get("type") == "form"
        and _conn_res == {}
        and _conn_min == {}
        and _conn_max == {}
        and _step_res.get("type") == "create_entry",
        f"placeholder={_ph!r} form={_form_res!r} conn={_conn_res!r} min={_conn_min!r} max={_conn_max!r} step={_step_res!r}",
    )


_r11_scen_coverage_and_mutants()
_r11_scen_ext_placeholder_cov()


def _r12_scen_seam_and_pins():
    import asyncio as _aio
    import math as _math
    from dataclasses import replace as _replace
    from datetime import datetime as _dt, timedelta as _td, timezone as _tz
    from types import SimpleNamespace as _NS

    from homeassistant.components import recorder as _rec
    from homeassistant.helpers import entity_registry as _er, storage as _ha_storage
    from heatpump_optimizer import (
        config_flow as _cf,
        const as _c,
        grid_fee as _gf,
        inputs as _inp,
        ledger as _led,
        optimizer as _opt,
        scenario_offer as _so,
        scenario_savings as _ss,
        thermal_model as _tm,
    )
    from heatpump_optimizer.currency import declared_currency as _dc
    from heatpump_optimizer.entry_config import EntryConfig as _EC

    # -- #4702 (D7-k3-7): _scale_stat_value delegates to inputs.normalize_* --
    _val = 1500.0
    _unit_bad = []
    for _dst, _fn, _units in (
        ("kW", _inp.normalize_power_kw, ("W", "kW", "MW", "mW", None, "", "kVA")),
        ("kWh", _inp.normalize_energy_kwh, ("Wh", "kWh", "MWh", None, "", "kJ")),
        ("°C", _inp.normalize_temperature_c, ("°C", "C", "degC", "°F", "F", "degF", "K", None, "")),
    ):
        for _u in _units:
            _want = _fn(_val, _u)
            _got = _so._scale_stat_value(_val, _u, _dst)
            _same = (_want is None and _got is None) or (
                _want is not None and _got is not None and _math.isclose(_got, _want, rel_tol=1e-12, abs_tol=1e-12)
            )
            if not _same:
                _unit_bad.append((_dst, _u, _got, _want))
    _ts_s = 1764547200
    _stats_u = {
        "s.mw": [{"start": _ts_s, "mean": 15.0}],
        "s.ovf": [{"start": _ts_s, "mean": float("inf")}],
        "s.kj": [{"start": _ts_s, "change": 1500.0}],
        "s.k": [{"start": _ts_s, "mean": 27.0}],
        "s.cls": [{"start": _ts_s, "mean": 21.0}],
        "s.none": [{"start": _ts_s, "mean": 10.0}],
    }
    _meta_u = {
        "s.mw": (1, {"unit_of_measurement": "MW"}),
        "s.ovf": (2, {"unit_of_measurement": "MW"}),
        "s.kj": (3, {"unit_of_measurement": "kJ"}),
        "s.k": (4, {"unit_of_measurement": "K"}),
        "s.none": (5, {}),
        "s.cls": (6, {"unit_class": "temperature", "unit_of_measurement": "x"}),
    }
    R.check(
        "R12-SCEN-UNIT-1 (#4702): _scale_stat_value matches inputs.normalize_* on all 22 probes; a classed row is "
        "read in the unit asked of the recorder, never rescaled by its metadata; invalid/overflow rows drop",
        not _unit_bad
        and _so._extract_series(_stats_u, _meta_u, "s.mw", "mean", "kW") == {_ts_s: 15.0}
        and _so._extract_series(_stats_u, _meta_u, "s.cls", "mean", "°C") == {_ts_s: 21.0}
        and _so._extract_series(_stats_u, _meta_u, "s.ovf", "mean", "kW") == {}
        and _so._extract_series(_stats_u, _meta_u, "s.kj", "change", "kWh") == {}
        and _so._extract_series(_stats_u, _meta_u, "s.none", "mean", "°C") == {}
        and _so._extract_series(_stats_u, _meta_u, "s.k", "mean", "°C") == {_ts_s: 27.0},
        f"bad={_unit_bad!r}",
    )

    # -- #4701 (D7-k3-2): one shared currency_mismatch helper ---------------
    _mm_fn = getattr(_ss, "currency_mismatch", None)
    _rows24 = [{"start": f"2026-12-19T{h:02d}:00:00+00:00", "value": 1.0} for h in range(24)]
    _grid_bad = []
    if callable(_mm_fn):
        for _u in ("SEK/kWh", "EUR/kWh", "öre/kWh", "NOK/kWh", "€/kWh"):
            for _f in (1.0, 1.0 + 1e-13, 1.0 + 1e-9, 0.09, 11.5):
                _h_g = FakeHass({"sensor.sc": FakeState("1.0", attributes={"unit_of_measurement": _u, "raw_today": _rows24})})
                _cfg_g = _EC.from_mapping({_c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_EXTERNAL, _c.CONF_SCENARIO_CURRENCY_FACTOR: _f})
                _v1 = _c.CONF_SCENARIO_CURRENCY_FACTOR in _so.validate_entity_selection(_h_g, "sensor.sc", _c.SCENARIO_SOURCE_TEMPLATE, "SEK", _f)
                _v2 = _ss._entity_price_check({"unit_of_measurement": _u, "raw_today": _rows24}, None, "SEK", _cfg_g)[1] == "currency_mismatch"
                _v3 = _ss._hourly_entity_status(_cfg_g, {"scenario_currency": _dc(_u, {})}, "SEK") == "currency_mismatch"
                _vw = _mm_fn(_dc(_u, {}), "SEK", _f)
                if not (_v1 == _v2 == _v3 == _vw):
                    _grid_bad.append((_u, _f, _v1, _v2, _v3, _vw))
    _bad_factors_ok = True
    _base_cfg_bf = _EC.from_mapping({_c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_EXTERNAL})
    for _bf in (0.0, -1.0, float("nan"), float("inf")):
        _cfg_bf_f = _replace(_base_cfg_bf, scenario_currency_factor=_bf)
        _s1 = _ss._entity_price_check({"unit_of_measurement": "EUR/kWh", "raw_today": _rows24}, None, "SEK", _cfg_bf_f)[1]
        _s2 = _ss._hourly_entity_status(_cfg_bf_f, {"scenario_currency": "EUR"}, "SEK")
        if _s1 != "entity_unavailable" or _s2 != "entity_unavailable":
            _bad_factors_ok = False
    R.check(
        "R12-SCEN-CUR-1 (#4701): scenario_savings.currency_mismatch is shared across all 3 seams and agrees on 25 probes + invalid factors",
        callable(_mm_fn)
        and _mm_fn("EUR", "SEK", 1.0) is True
        and _mm_fn("EUR", "SEK", 1.0 + 1e-13) is True
        and _mm_fn("EUR", "SEK", 1.0 + 1e-9) is False
        and _mm_fn("SEK", "SEK", 1.0) is False
        and _mm_fn(None, "SEK", 1.0) is False
        and _mm_fn("EUR", "SEK", None) is False
        and _mm_fn("EUR", "SEK", 10 ** 400) is False
        and not _grid_bad
        and _bad_factors_ok,
        f"mm={_mm_fn!r} grid_bad={_grid_bad!r} bad_factors_ok={_bad_factors_ok}",
    )

    # -- #4700 (D7-k3-1): behavioural pins for scenario_savings -------------
    _utc = _tz.utc
    _m_oct = _dt(2026, 10, 1, 0, 0, tzinfo=_utc)
    _m_dec = _dt(2026, 12, 1, 0, 0, tzinfo=_utc)
    _now = _dt(2026, 12, 14, 10, 15, tzinfo=_utc)
    _cfg_off = _EC.from_mapping({})
    _cfg_flat = _EC.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_FLAT, _c.CONF_SCENARIO_FLAT_PRICE: 1.25})
    _cfg_scl = _EC.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_SCALED, _c.CONF_SCENARIO_SCALE: 1.0, _c.CONF_SCENARIO_OFFSET: 0.25})
    _cfg_scl2 = _EC.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_SCALED, _c.CONF_SCENARIO_SCALE: 1.0 + 1e-9, _c.CONF_SCENARIO_OFFSET: 0.25})
    _cfg_scl_t = _EC.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_SCALED, _c.CONF_SCENARIO_SCALE: 1.0 + 1e-13, _c.CONF_SCENARIO_OFFSET: 0.25})
    _cfg_ext = _EC.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_EXTERNAL, _c.CONF_SCENARIO_ENTITY: "sensor.nw"})
    _cfg_ent = _EC.from_mapping({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_ENTITY, _c.CONF_SCENARIO_ENTITY: "sensor.alt"})

    # label + clear_scenario_month preserves primary lines/meta while dropping scenario meta
    _led_clr = _led.MonthlyLedger()
    _led_clr.add(_m_oct, "savings_baseline", kwh=5.0, sek=5.0)
    _led_clr.add(_m_oct, _ss.SCENARIO_BASELINE_LINE, kwh=4.0, sek=4.0)
    _ss._set_meta(_led_clr, _m_oct, _ss.SCENARIO_BASIS_META, 9.0)
    _ss._set_meta(_led_clr, _m_oct, _ss.SETTLED_HOURS_META, 12.0)
    _ss.clear_scenario_month(_led_clr, "2026-10")

    # _entity_price_check, _resolve_template_price, _resolve_entity_price
    _ep_none = _ss._entity_price_check(None, None, "SEK", _cfg_ext)
    _ep_empty = _ss._entity_price_check({}, None, "SEK", _cfg_ext)
    _tp_zero = _ss._resolve_template_price(_cfg_flat_z := _replace(_cfg_flat, scenario_flat_price=0.0), 1.0)
    _tp_neg = _ss._resolve_template_price(_replace(_cfg_flat, scenario_flat_price=-0.01), 1.0)
    _tp_nan = _ss._resolve_template_price(_replace(_cfg_flat, scenario_flat_price=float("nan")), 1.0)
    _st_unk_attrs = FakeState("unknown", attributes={"unit_of_measurement": "SEK/kWh", "today": [{"start": _now.isoformat(), "value": 2.0}]})
    _st_unk_empty = FakeState("unknown", attributes={})
    _st_bad_ts = FakeState("1.0", attributes={"unit_of_measurement": "SEK/kWh", "today": [{"start": "nope", "value": 2.0}]})
    _re_none = _ss._resolve_entity_price(_cfg_ent, "SEK", None, 1.0, 0.0, _now, owner=None)
    _re_unk_e = _ss._resolve_entity_price(_cfg_ent, "SEK", _st_unk_empty, 1.0, 0.0, _now, owner=None)
    _re_unk_a = _ss._resolve_entity_price(_cfg_ent, "SEK", _st_unk_attrs, 1.0, 0.0, _now, owner=None)
    _re_badts = _ss._resolve_entity_price(_cfg_ent, "SEK", _st_bad_ts, 1.0, 0.0, _now, owner=None)

    # prepare_open_month + _prepare_booking_month + book_interval gates
    _led_po = _led.MonthlyLedger()
    _b_miss, _c_miss = _ss.prepare_open_month(_led_po, _cfg_flat, _now)
    _miss_empty = "2026-12" not in _led_po.months
    _led_po.add(_m_dec, _ss.SCENARIO_BASELINE_LINE, kwh=3.0, sek=3.0)
    _ss._set_meta(_led_po, _m_dec, _ss.SCENARIO_BASIS_META, float(_ss.scenario_basis(_cfg_scl)))
    _old_ls = float(_ss.utc_hour_floor(_now - _td(hours=4)).timestamp())
    _ss._set_meta(_led_po, _m_dec, _ss.SCENARIO_LIVE_START_META, _old_ls)
    _, _c_same = _ss.prepare_open_month(_led_po, _cfg_scl, _now)
    _, _c_diff = _ss.prepare_open_month(_led_po, _cfg_flat, _now)
    _po_cleared = _ss.SCENARIO_BASELINE_LINE not in _led_po.months["2026-12"]["lines"]

    _led_pb_m = _led.MonthlyLedger()
    _ok_first = _ss._prepare_booking_month(_led_pb_m, _m_dec, _m_dec, 11, _now)
    _ls_first = _led_pb_m.meta_mean("2026-12", _ss.SCENARIO_LIVE_START_META)
    _ok_before = _ss._prepare_booking_month(_led_pb_m, _m_dec, _dt.fromtimestamp(_ls_first - 1.0, tz=_utc), 11, _now)
    _ok_at = _ss._prepare_booking_month(_led_pb_m, _m_dec, _dt.fromtimestamp(_ls_first, tz=_utc), 11, _now)
    _led_pb_m.add(_m_dec, _ss.SCENARIO_BASELINE_LINE, kwh=1.0, sek=1.0)
    _ok_chg = _ss._prepare_booking_month(_led_pb_m, _m_dec, _m_dec, 22, _now)
    _chg_cleared = _ss.SCENARIO_BASELINE_LINE not in _led_pb_m.months["2026-12"]["lines"]

    _led_bi = _led.MonthlyLedger()
    _pend_ok = {"baseline_kw": 2.0, "scenario_price": 1.0, "grid_fee": 0.5}
    _ss.book_interval(_led_bi, _now, _cfg_off, _pend_ok, 1.0, 0.25, True, utc_now=_now)
    _ss.book_interval(_led_bi, _now, _cfg_flat, _pend_ok, 1.0, 0.25, False, utc_now=_now)
    _ss.book_interval(_led_bi, _now, _cfg_flat, {"scenario_price": 1.0}, 1.0, 0.25, True, utc_now=_now)
    _ss.book_interval(_led_bi, _now, _cfg_flat, _pend_ok, 1.0, 0.0, True, utc_now=_now)
    _ss.book_interval(_led_bi, _now, _cfg_flat, _pend_ok, 1.0, -0.25, True, utc_now=_now)
    _ss.book_interval(_led_bi, _now, _cfg_flat, _pend_ok, float("nan"), 0.25, True, utc_now=_now)
    _bi_none_booked = not _led_bi.months
    _ss.book_interval(_led_bi, _now, _cfg_flat, {**_pend_ok, "comfort_kw": 0.0}, 1.0, 0.25, True, utc_now=_now)
    _bi_no_comf = _ss.SCENARIO_COMFORT_LINE not in _led_bi.months["2026-12"]["lines"]
    _ss.book_interval(_led_bi, _now, _cfg_flat, {**_pend_ok, "comfort_kw": 0.8}, 1.0, 0.25, True, utc_now=_now)
    _bi_comf_kwh = _led_bi.line("2026-12", _ss.SCENARIO_COMFORT_LINE)["kwh"]

    R.check(
        "R12-SCEN-PIN-1 (#4700): scenario_savings label, clear, price resolvers, month prep, and book_interval gates",
        _ss.scenario_label(_cfg_flat, "SEK") == "1.25 SEK/kWh"
        and _ss.scenario_label(_cfg_flat_z, "EUR") == "0 EUR/kWh"
        and "savings_baseline" in _led_clr.months["2026-10"]["lines"]
        and _ss.SCENARIO_BASELINE_LINE not in _led_clr.months["2026-10"]["lines"]
        and _ss.SCENARIO_BASIS_META not in _led_clr.months["2026-10"]["meta"]
        and _ss.SETTLED_HOURS_META in _led_clr.months["2026-10"]["meta"]
        and _ep_none == (None, "entity_unavailable")
        and _ep_empty == (None, "entity_unavailable")
        and _tp_zero == (0.0, "ok") and _tp_neg == (None, "ok") and _tp_nan == (None, "ok")
        and _re_none == (None, "entity_unavailable")
        and _re_unk_e == (None, "entity_unavailable")
        and _re_unk_a == (2.0, "ok")
        and _re_badts == (None, "entity_unavailable")
        and _miss_empty and _b_miss == _ss.scenario_basis(_cfg_flat)
        and _c_same == _old_ls and _c_diff == _ss.utc_hour_floor(_now).timestamp() and _po_cleared
        and _ok_first is True and _ok_before is False and _ok_at is True and _ok_chg is True and _chg_cleared
        and _bi_none_booked and _bi_no_comf and _math.isclose(_bi_comf_kwh, 0.2, abs_tol=1e-9),
        f"bi={(_bi_none_booked, _bi_no_comf, _bi_comf_kwh)!r} po={(_miss_empty, _c_same, _c_diff, _po_cleared)!r}",
    )

    # analytical, thermostat weight, backfill, coverage, and merge pins
    _tm_p = _tm.ThermalModel(_tm.ThermalParameters(max_electrical_power=3.0, internal_gains=0.2, heat_loss_coefficient=0.2))
    _oc_p = _opt.OptimizationConfig()
    _u_calm = float(_tm_p.effective_heat_loss_coefficient(_tm_p.params.house_heat_loss_base))
    _w_cold = _ss._thermostat_weight(_oc_p, _tm_p, -40.0, _m_oct, _u_calm)
    _w_hot = _ss._thermostat_weight(_oc_p, _tm_p, 40.0, _m_oct, _u_calm)
    _tm_zcop = _NS(params=_tm_p.params, compute_cop=lambda _t: 0.0)
    _w_zcop = _ss._thermostat_weight(_oc_p, _tm_zcop, 0.0, _m_oct, _u_calm)

    _led_am = _led.MonthlyLedger()
    _led_am.add(_m_oct, "savings_baseline", kwh=0.0, sek=0.0)
    _led_am.add(_m_oct, "savings_actual", kwh=0.0, sek=0.0)
    _led_am.observe_meta_mean(_m_oct, _ss.SETTLED_HOURS_META, 0.0)
    _am_zero_h = _ss._apply_analytical_month(_led_am, "2026-10", _cfg_flat, _gf.GridFeeSchedule(), 1, _now)
    _led_am.observe_meta_mean(_m_oct, _ss.SETTLED_HOURS_META, 2.0)
    _am_ok = _ss._apply_analytical_month(_led_am, "2026-10", _cfg_flat, _gf.GridFeeSchedule(), 1, _now)
    _am_no_comf = _ss.SCENARIO_COMFORT_LINE not in _led_am.months["2026-10"]["lines"]
    _am_has_base = _ss.SCENARIO_BASELINE_LINE in _led_am.months["2026-10"]["lines"]
    _am_no_m = _ss._apply_analytical_month(_led_am, "2099-01", _cfg_flat, _gf.GridFeeSchedule(), 1, _now)

    _led_st = _led.MonthlyLedger()
    _ss._stamp_month_basis(_led_st, _m_oct, "2026-10", 7, None, clear=False)
    _st_no_ls = _ss.SCENARIO_LIVE_START_META not in _led_st.months["2026-10"]["meta"]
    _ss._stamp_month_basis(_led_st, _m_oct, "2026-10", 7, 1234.0, clear=False)
    _st_has_ls = _led_st.meta_mean("2026-10", _ss.SCENARIO_LIVE_START_META) == 1234.0

    # _apply_backfilled_totals negative energy clamp, zero pre-totals, comfort omission
    _led_bf = _led.MonthlyLedger()
    _led_bf.add(_m_oct, "space", kwh=-2.0, sek=0.0)
    _led_bf.add(_m_oct, "dhw", kwh=-1.0, sek=0.0)
    _cov_rows = [(2.0, -5.0, 1.0), (2.0, 5.0, 1.0)]
    _w_dhw = _ss._thermostat_dhw_weights(_led_bf, "2026-10", _cov_rows)
    _ss._apply_backfilled_totals(_led_bf, _m_oct, "2026-10", _cov_rows, 2.0, (0.0, 4.0, 0.0), [{"kwh": 0.0, "sek": 0.0}] * 3)
    _bf_akwh = _led_bf.line("2026-10", _ss.SCENARIO_ACTUAL_LINE)["kwh"]
    _bf_bkwh = _led_bf.line("2026-10", _ss.SCENARIO_BASELINE_LINE)["kwh"]
    _bf_nocomf = _ss.SCENARIO_COMFORT_LINE not in _led_bf.months["2026-10"]["lines"]

    # _pre_cutoff_context, _backfill_single_month, _month_coverage, _merge_one_row
    _led_pc = _led.MonthlyLedger()
    _led_pc.add(_m_oct, "savings_baseline", kwh=2.0, sek=2.0)
    _led_pc.add(_m_oct, "savings_actual", kwh=1.0, sek=1.0)
    _led_pc.add(_m_oct, _ss.SCENARIO_ACTUAL_LINE, kwh=3.0, sek=3.0)
    _led_pc.observe_meta_mean(_m_oct, _ss.SETTLED_HOURS_META, 2.0)
    _led_pc.observe_meta_mean(_m_oct, _ss.SCENARIO_HOURS_META, 4.0)
    _ss._set_meta(_led_pc, _m_oct, _ss.SCENARIO_BASIS_META, 5.0)
    _pc_closed = _ss._pre_cutoff_context(_led_pc, "2026-10", _led_pc.months["2026-10"], 5, "2026-12")
    _pc_open = _ss._pre_cutoff_context(_led_pc, "2026-10", _led_pc.months["2026-10"], 5, "2026-10")

    _led_bsm = _led.MonthlyLedger()
    _led_bsm.add(_m_oct, "savings_baseline", kwh=10.0, sek=10.0)
    _led_bsm.add(_m_oct, "savings_actual", kwh=8.0, sek=8.0)
    _led_bsm.add(_m_oct, _ss.SCENARIO_BASELINE_LINE, kwh=5.0, sek=5.0)
    _led_bsm.observe_meta_mean(_m_oct, _ss.SETTLED_HOURS_META, 4.0)
    _ss._set_meta(_led_bsm, _m_oct, _ss.SCENARIO_BASIS_META, 999.0)
    _ctx_bsm = _ss.BackfillContext(cfg=_cfg_flat, schedule=_gf.GridFeeSchedule(), opt_config=_oc_p, thermal_model=_tm_p)
    _ss._backfill_single_month(_led_bsm, "2026-10", 111, "2026-12", _m_oct + _td(days=40), _ctx_bsm, {}, _utc, _u_calm)
    _bsm_kept_old = _led_bsm.line("2026-10", _ss.SCENARIO_BASELINE_LINE)["kwh"] == 5.0
    _h0, _h1 = int(_m_oct.timestamp()), int((_m_oct + _td(hours=1)).timestamp())
    _led_bsm2 = _led.MonthlyLedger()
    _led_bsm2.add(_m_oct, "savings_baseline", kwh=10.0, sek=10.0)
    _led_bsm2.add(_m_oct, "savings_actual", kwh=8.0, sek=8.0)
    _led_bsm2.add(_m_oct, _ss.SCENARIO_BASELINE_LINE, kwh=5.0, sek=5.0)
    _led_bsm2.observe_meta_mean(_m_oct, _ss.SETTLED_HOURS_META, 4.0)
    _ss._set_meta(_led_bsm2, _m_oct, _ss.SCENARIO_BASIS_META, 999.0)
    _ss._backfill_single_month(
        _led_bsm2, "2026-10", 111, "2026-12", _m_oct + _td(hours=2), _ctx_bsm,
        {"actual_kwh": {_h0: 2.0, _h1: 2.0}, "outdoor_temp": {_h0: 0.0, _h1: float("nan")}}, _utc, _u_calm,
    )
    _bsm_skipped_nan = _ss.SCENARIO_HOURS_META not in _led_bsm2.months["2026-10"]["meta"]
    _ss._set_meta(_led_bsm2, _m_oct, _ss.SCENARIO_BASIS_META, 999.0)
    _ss._backfill_single_month(
        _led_bsm2, "2026-10", 111, "2026-12", _m_oct + _td(hours=2), _ctx_bsm,
        {"actual_kwh": {_h0: 2.0, _h1: 2.0}, "outdoor_temp": {_h0: 0.0, _h1: 0.0}}, _utc, _u_calm,
    )
    _bsm_replaced = _led_bsm2.meta_mean("2026-10", _ss.SCENARIO_HOURS_META) == 2.0

    # _month_coverage + _merge_one_row cov==1.0 vs cov<1.0
    _led_mc = _led.MonthlyLedger()
    _led_mc.add(_m_oct, _ss.SCENARIO_BASELINE_LINE, kwh=20.0, sek=40.0)
    _led_mc.add(_m_oct, _ss.SCENARIO_ACTUAL_LINE, kwh=10.0, sek=20.0)
    _led_mc.observe_meta_mean(_m_oct, _ss.SETTLED_HOURS_META, 10.0)
    _led_mc.observe_meta_mean(_m_oct, _ss.SCENARIO_ELIGIBLE_HOURS_META, 5.0)
    _led_mc.observe_meta_mean(_m_oct, _ss.SCENARIO_HOURS_META, 20.0)
    _ss._set_meta(_led_mc, _m_oct, _ss.SCENARIO_BASIS_META, float(_ss.scenario_basis(_cfg_flat)))
    _cov_closed, _ob_c = _ss._month_coverage(_led_mc, _led_mc.months["2026-10"], "2026-10", _ss.scenario_basis(_cfg_flat), "2026-12")
    _ss._set_meta(_led_mc, _m_oct, _ss.SCENARIO_HOURS_META, 2.5)
    _cov_open, _ = _ss._month_coverage(_led_mc, _led_mc.months["2026-10"], "2026-10", _ss.scenario_basis(_cfg_flat), "2026-10")
    _led_mc2 = _led.MonthlyLedger()
    _led_mc2.add(_m_oct, _ss.SCENARIO_BASELINE_LINE, kwh=20.0, sek=40.0)
    _led_mc2.add(_m_oct, _ss.SCENARIO_ACTUAL_LINE, kwh=10.0, sek=20.0)
    _led_mc2.observe_meta_mean(_m_oct, _ss.SETTLED_HOURS_META, 10.0)
    _led_mc2.observe_meta_mean(_m_oct, _ss.SCENARIO_HOURS_META, 10.0)
    _ss._set_meta(_led_mc2, _m_oct, _ss.SCENARIO_BASIS_META, float(_ss.scenario_basis(_cfg_flat)))
    _mr_full = _ss._merge_one_row({"month": "2026-10", "estimated": False}, _led_mc2, _ss.scenario_basis(_cfg_flat), "2026-12", _now, False, False)
    _led_mc3 = _led.MonthlyLedger()
    _led_mc3.add(_m_oct, _ss.SCENARIO_BASELINE_LINE, kwh=20.0, sek=40.0)
    _led_mc3.add(_m_oct, _ss.SCENARIO_ACTUAL_LINE, kwh=10.0, sek=20.0)
    _led_mc3.observe_meta_mean(_m_oct, _ss.SETTLED_HOURS_META, 10.0)
    _led_mc3.observe_meta_mean(_m_oct, _ss.SCENARIO_HOURS_META, 5.0)
    _ss._set_meta(_led_mc3, _m_oct, _ss.SCENARIO_BASIS_META, float(_ss.scenario_basis(_cfg_flat)))
    _mr_half = _ss._merge_one_row({"month": "2026-10", "estimated": False}, _led_mc3, _ss.scenario_basis(_cfg_flat), "2026-12", _now, False, False)

    # _pre_cutoff_hours excludes exact cutoff, current_fee MODE_ENTITY, _hourly_total_rate missing fee, backfill_from_hourly off/skip
    _pch = _ss._pre_cutoff_hours(_m_oct, _m_oct + _td(hours=2))
    _hf_ent = _gf.GridFeeSchedule(mode=_gf.MODE_ENTITY, fixed=0.25).current_fee(_m_oct, 0.75)
    _htr_nofee = _ss._hourly_total_rate(_ss.BackfillContext(cfg=_cfg_flat, schedule=_gf.GridFeeSchedule(mode=_gf.MODE_ENTITY, fixed=0.25), opt_config=_oc_p, thermal_model=_tm_p), {"grid_fee": {}}, _h0, _m_oct)
    _led_ba_off = _led.MonthlyLedger()
    _led_ba_off.add(_m_oct, "savings_baseline", kwh=5.0, sek=5.0)
    _led_ba_off.observe_meta_mean(_m_oct, _ss.SETTLED_HOURS_META, 5.0)

    R.check(
        "R12-SCEN-PIN-2 (#4700): scenario_savings analytical, weights, backfill clamps, coverage, and merge pins",
        _ss.uniform_month_fee(_gf.GridFeeSchedule(mode=_gf.MODE_NONE), "2026-10") == 0.0
        and _ss.uniform_month_fee(_gf.GridFeeSchedule(mode=_gf.MODE_ENTITY), "2026-10") is None
        and _ss._analytical_formula(_cfg_scl_t, None) == (1.0, 0.25)
        and _ss._analytical_formula(_cfg_scl2, None) is None
        and _ss.backfill_analytical(_led_ba_off, _cfg_off, _gf.GridFeeSchedule(), _now) == []
        and _w_cold == 3.0 and _w_hot == 0.0 and _w_zcop == 3.0
        and _am_zero_h is False and _am_ok is True and _am_no_comf and _am_has_base and _am_no_m is False
        and _st_no_ls and _st_has_ls
        and _w_dhw == [1.0, 1.0]
        and _math.isclose(_bf_akwh, 4.0, abs_tol=1e-9) and _bf_bkwh == 0.0 and _bf_nocomf
        and _pc_closed == (2.0, 0.0, 2.0, (2.0, 1.0, 0.0))
        and _pc_open == (2.0, 4.0, 0.0, (2.0, 0.0, 0.0))
        and _bsm_kept_old and _bsm_skipped_nan and _bsm_replaced
        and _cov_closed == 1.0 and _ob_c is False and _math.isclose(_cov_open, 0.5, abs_tol=1e-9)
        and _mr_full["scenario_baseline_sek"] == 40.0 and _mr_full["scenario_estimated"] is False
        and _mr_half["scenario_baseline_sek"] == 80.0 and _mr_half["scenario_estimated"] is True
        and _pch == [_h0, _h1] and _hf_ent == 1.0 and _htr_nofee is None
        and _ss._hourly_entity_status(_cfg_flat, {}, "SEK") == "ok"
        and _ss.backfill_from_hourly(_led_ba_off, _ss.BackfillContext(cfg=_cfg_off, schedule=_gf.GridFeeSchedule(), opt_config=_oc_p, thermal_model=_tm_p), {}, {"2026-10": _m_oct + _td(hours=2)}, _now) == "ok"
        and _ss.SCENARIO_BACKFILL_BASIS_META not in _led_ba_off.months["2026-10"]["meta"],
        f"bf=({_bf_akwh},{_bf_bkwh}) bsm=({_bsm_kept_old},{_bsm_skipped_nan},{_bsm_replaced}) mr=({_mr_full},{_mr_half})",
    )

    # _month_coverage's denominator: a closed month's settled hours, the open
    # month's eligible hours where it has any. Scenario hours sit below the
    # eligible hours, so no arm reaches the clamp at 1.0 and hides the choice.
    def _cov(open_m, *, settled, eligible, basis=1, scen=2.0):
        _l = _led.MonthlyLedger()
        _l.add(_m_oct, _ss.SCENARIO_BASELINE_LINE, kwh=1.0, sek=1.0)
        for _k, _v in ((_ss.SETTLED_HOURS_META, settled), (_ss.SCENARIO_ELIGIBLE_HOURS_META, eligible), (_ss.SCENARIO_HOURS_META, scen)):
            _l.observe_meta_mean(_m_oct, _k, _v)
        _ss._set_meta(_l, _m_oct, _ss.SCENARIO_BASIS_META, 1.0)
        return _ss._month_coverage(_l, _l.months["2026-10"], "2026-10", basis, open_m)

    _cov_got = {
        "closed": _cov("2026-12", settled=10.0, eligible=5.0),
        "open": _cov("2026-10", settled=10.0, eligible=5.0),
        "open, nothing eligible": _cov("2026-10", settled=10.0, eligible=0.0),
        "nothing settled": _cov("2026-12", settled=0.0, eligible=0.0),
        "other basis": _cov("2026-12", settled=10.0, eligible=5.0, basis=2),
    }
    R.check(
        "R12-SCEN-PIN-2 (#4700): month coverage divides by settled hours when closed and eligible hours when open",
        _cov_got == {
            "closed": (0.2, False), "open": (0.4, False), "open, nothing eligible": (0.2, False),
            "nothing settled": (0.0, False), "other basis": (0.0, True),
        },
        repr(_cov_got),
    )

    # The offer's caller guard: the same install, with and without nuclear_whatif.
    def _offers(installed):
        _ha_storage._DISK.clear()
        _h = FakeHass()
        _h.config_entries.entries.append(FakeEntry(entry_id="hpo_offer", options={}))
        if installed:
            _h.config.components.add(_so.EXTERNAL_INTEGRATION_DOMAIN)
        _aio.run(_so.async_maybe_offer_external_integration(_h))
        return [i[:2] for i in getattr(_h, "issues", None) or []]

    _offer_got = (_offers(False), _offers(True))
    R.check(
        "R12-SCEN-PIN-3 (#4700): the nuclear_whatif offer is raised only on an install that has it",
        _offer_got == ([], [(_c.DOMAIN, _so.ISSUE_EXTERNAL_OFFER)]),
        repr(_offer_got),
    )

    # -- #4700 (D7-k3-1): behavioural pins for scenario_offer ---------------
    _ha_storage._DISK.clear()
    _h_so = FakeHass()
    _er_so = _er.async_get(_h_so)
    _er_so.add("sensor.nw_a", unique_id="nw_a_suffix", config_entry_id="nw1", platform="nuclear_whatif")
    _er_so.add("sensor.nw_raw", unique_id="other_raw", config_entry_id="nw1", platform="nuclear_whatif")
    _h_so.states.set("sensor.nw_raw", FakeState("10", attributes={"hypothetical": False}))
    _h_so.states.set("sensor.nw_a", FakeState("10", attributes={"hypothetical": True}))
    _ext_none = _aio.run(_so._external_installed(FakeHass()))
    _e_nw_a = _er_so.entities["sensor.nw_a"]
    _e_nw_raw = _er_so.entities["sensor.nw_raw"]

    _cut_map, _earliest = _so._backfill_cutoffs(["2026-12", "2026-10", "2026-11"], _now.timestamp(), _now)
    _targs_tpl = _so._collect_stat_targets(_h_so, FakeEntry(entry_id="e1"), _cfg_ent)
    _mu_bad = _so._meta_unit({"a": (1, "not-a-map")}, "a")
    _mu_ok = _so._meta_unit({"a": (1, {"unit_of_measurement": "MWh"})}, "a")
    _ewf = _so._extract_with_fallbacks(
        {"s1": [{"start": _h0, "mean": 2.0}]}, {"s1": (1, {"unit_of_measurement": "kWh"})},
        ((None, "mean", "kWh"), ("s1", "mean", "kWh")),
    )
    _sc_ser, _sc_cur = _so._extract_scenario_series(
        {"s1": [{"start": _h0, "mean": 1.0}], "s2": [{"start": _h1, "mean": 2.0}]},
        {"s1": (1, {"unit_of_measurement": "EUR/kWh"}), "s2": (2, {"unit_of_measurement": "NOK/kWh"})},
        "s1", "s2",
    )
    _hm_ent = _so._build_hourly_maps(
        {"sensor.hpo_current_price": [{"start": _h0, "mean": 2.0}, {"start": _h1, "mean": 2.0}], "sensor.fee": [{"start": _h0, "mean": 0.4}]},
        {"sensor.hpo_current_price": (1, {"unit_of_measurement": "SEK/kWh"}), "sensor.fee": (2, {"unit_of_measurement": "SEK/kWh"})},
        {"tot_id": "sensor.t", "tout_id": "sensor.o", "cur_price_id": "sensor.hpo_current_price", "raw_price_id": None, "scen_ent_id": None, "ext_stat_id": None},
        _ss.BackfillContext(cfg=_replace(_cfg_flat, grid_fee_entity="sensor.fee"), schedule=_gf.GridFeeSchedule(mode=_gf.MODE_ENTITY, fixed=0.1), opt_config=_oc_p, thermal_model=_tm_p),
        _utc,
    )
    _hm_raw = _so._build_hourly_maps(
        {"sensor.raw": [{"start": _h0, "mean": 10.0}]},
        {"sensor.raw": (1, {"unit_of_measurement": "SEK/kWh"})},
        {"tot_id": "sensor.t", "tout_id": "sensor.o", "cur_price_id": "sensor.cp", "raw_price_id": "sensor.raw", "scen_ent_id": None, "ext_stat_id": None},
        _ss.BackfillContext(cfg=_cfg_flat, schedule=_gf.GridFeeSchedule(), opt_config=_oc_p, thermal_model=_tm_p, vat=1.25, surcharge=0.1),
        _utc,
    )
    _saves_np: list[int] = []
    _refs_np: list[int] = []
    _led_np = _led.MonthlyLedger()
    _res_np = _aio.run(_so.async_backfill_entry(
        hass=_h_so, entry=FakeEntry(entry_id="e1"), ledger=_led_np,
        ctx=_ss.BackfillContext(cfg=_cfg_flat, schedule=_gf.GridFeeSchedule(), opt_config=_oc_p, thermal_model=_tm_p),
        utc_now=_now, on_save=lambda: _saves_np.append(1), on_refresh=lambda: _refs_np.append(1),
    ))
    _h_bf2 = FakeHass()
    _rec.install(_h_bf2)
    _led_b2 = _led.MonthlyLedger()
    _led_b2.add(_m_oct, "savings_baseline", kwh=5.0, sek=5.0)
    _led_b2.observe_meta_mean(_m_oct, _ss.SETTLED_HOURS_META, 5.0)
    _res_b2 = _aio.run(_so.async_backfill_entry(
        hass=_h_bf2, entry=FakeEntry(entry_id="e2"), ledger=_led_b2,
        ctx=_ss.BackfillContext(cfg=_cfg_ext, schedule=_gf.GridFeeSchedule(), opt_config=_oc_p, thermal_model=_tm_p, feed_currency="SEK"),
        utc_now=_now, on_save=lambda: None, on_refresh=lambda: None,
    ))
    _err_sc_val = _so.validate_scenario_input(_h_so, {_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_EXTERNAL, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_SCALED, _c.CONF_SCENARIO_SCALE: -1.0, _c.CONF_SCENARIO_CURRENCY_FACTOR: 1.0}, {})
    _err_gt0 = {}
    _ff_zero = _so._finite_field(_err_gt0, {"k": 0.0}, "k", gt_zero=True)
    _err_min0 = {}
    _ff_min0 = _so._finite_field(_err_min0, {"k": 0.0}, "k", min_val=0.0)
    _of_bad = _cf.HeatPumpOptimizerOptionsFlow(FakeEntry(entry_id="e_ofb", data={"tibber_token": "t", "weather_entity": "weather.home"}, options={_c.CONF_SCENARIO_SAVINGS_ENABLED: False}))
    _of_bad.hass = _h_so
    _res_of_bad = _aio.run(_of_bad.async_step_scenario_savings({_c.CONF_SCENARIO_SAVINGS_ENABLED: True, _c.CONF_SCENARIO_SOURCE: _c.SCENARIO_SOURCE_TEMPLATE, _c.CONF_SCENARIO_TEMPLATE: _c.SCENARIO_TEMPLATE_FLAT, _c.CONF_SCENARIO_FLAT_PRICE: -5.0}))
    _of_offer_kept = _ha_storage._DISK.get(f"{_c.DOMAIN}_scenario_offer")
    _live_tpl_s = _so.entry_live_scenario_state(
        FakeHass({"sensor.alt": FakeState("3.0", attributes={"unit_of_measurement": "SEK/kWh", "today": [{"start": _now.isoformat(), "value": 3.0}]})}),
        _cfg_ent, "SEK", 1.0, _now, owner=None,
    )

    R.check(
        "R12-SCEN-PIN-3 (#4700): scenario_offer discovery, validation, cutoffs, hourly maps, and backfill return pins",
        _ext_none is False
        and _so._is_excluded_er(_e_nw_a, _h_so) is False
        and _so._is_excluded_er(_e_nw_raw, _h_so) is True
        and _so._er_entity_by_suffix(_h_so, "nw1", "_suffix") == "sensor.nw_a"
        and _so._er_entity_by_suffix(_h_so, "nw1", "_missing") is None
        and _so._external_stat_id(_h_so, "sensor.nw_raw") == "nuclear_whatif:other_raw"
        and _earliest == _m_oct and set(_cut_map) == {"2026-10", "2026-11", "2026-12"}
        and _targs_tpl["ext_stat_id"] is None
        and _mu_bad is None and _mu_ok == "MWh"
        and _ewf == {_h0: 2.0}
        and _sc_cur == "EUR" and set(_sc_ser) == {_h0, _h1}
        and _math.isclose(_hm_ent["spot_price"][_h0], 1.5, abs_tol=1e-9)
        and _h1 not in _hm_ent["spot_price"]  # its fee is unknown, so its spot is too
        and _math.isclose(_hm_raw["spot_price"][_h0], 12.6, abs_tol=1e-9)
        and _res_np == "ok" and _saves_np == [1] and _refs_np == [1]
        and _res_b2 == "ok"
        and _err_sc_val == {_c.CONF_SCENARIO_ENTITY: "scenario_entity_required"}
        and _ff_zero is None and _err_gt0 == {"k": "scenario_invalid_number"}
        and _ff_min0 == 0.0 and _err_min0 == {}
        and _res_of_bad.get("type") == "form" and _of_offer_kept is None
        and _live_tpl_s[0] == 3.0 and _live_tpl_s[1] == "ok",
        f"hm_ent={_hm_ent!r} hm_raw={_hm_raw!r} sc_cur={_sc_cur!r} res=({_res_np},{_res_b2})",
    )


_r12_scen_seam_and_pins()


def _r12_survivors_scenario():
    """#4700: the scenario backfill and offer at the gates no earlier check separates."""
    import asyncio
    from datetime import datetime, timedelta, timezone

    from homeassistant.helpers import entity_registry as er
    from heatpump_optimizer import const as c, grid_fee, ledger as led, optimizer, scenario_offer as so, scenario_savings as ss, thermal_model as tm
    from heatpump_optimizer.entry_config import EntryConfig

    oct_, dec = (datetime(2026, m, 1, tzinfo=timezone.utc) for m in (10, 12))
    now = datetime(2026, 12, 14, 10, 15, tzinfo=timezone.utc)

    def cfg(**over):
        return EntryConfig.from_mapping({
            c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_SCENARIO_SOURCE: c.SCENARIO_SOURCE_TEMPLATE,
            c.CONF_SCENARIO_TEMPLATE: c.SCENARIO_TEMPLATE_FLAT, c.CONF_SCENARIO_FLAT_PRICE: 1.25, **over})

    flat = cfg()
    entity = cfg(**{c.CONF_SCENARIO_TEMPLATE: c.SCENARIO_TEMPLATE_ENTITY, c.CONF_SCENARIO_ENTITY: "sensor.alt"})
    external = cfg(**{c.CONF_SCENARIO_SOURCE: c.SCENARIO_SOURCE_EXTERNAL, c.CONF_SCENARIO_ENTITY: "sensor.alt"})
    basis = ss.scenario_basis(flat)

    def got(fn, *args, **kw):
        try:
            return fn(*args, **kw)
        except Exception as err:  # noqa: BLE001 - a gate that lets the division through is named
            return type(err).__name__

    def book(when, lines=(), sums=(), settings=()):
        out = led.MonthlyLedger()
        for name, kwh in dict(lines).items():
            out.add(when, name, kwh=kwh, sek=kwh)
        for name, hours in dict(sums).items():
            out.observe_meta_mean(when, name, hours)
        for name, value in dict(settings).items():
            ss._set_meta(out, when, name, float(value))
        return out

    def ctx(config):
        return ss.BackfillContext(
            cfg=config, schedule=grid_fee.GridFeeSchedule(), opt_config=optimizer.OptimizationConfig(),
            thermal_model=tm.ThermalModel(tm.ThermalParameters(max_electrical_power=3.0, internal_gains=0.2, heat_loss_coefficient=0.2)))

    def hours(start, n, **series):
        stamps = [int((start + timedelta(hours=i)).timestamp()) for i in range(n)]
        return {name: dict.fromkeys(stamps, value) for name, value in series.items()}

    def backfill(ledger, start, cutoff, n=4):
        """The status, or the error's name, of one hourly backfill of ``start``'s month."""
        return got(ss.backfill_from_hourly, ledger, ctx(flat), hours(start, n, actual_kwh=2.0, outdoor_temp=0.0),
                   {led.month_key(start): cutoff}, now)

    # The open month's cutoff: an hour stored without its basis is not this scenario's.
    unowned = book(dec, {ss.SCENARIO_BASELINE_LINE: 1.0}, settings={ss.SCENARIO_LIVE_START_META: dec.timestamp()})
    owned = book(dec, {ss.SCENARIO_BASELINE_LINE: 1.0},
                 settings={ss.SCENARIO_LIVE_START_META: dec.timestamp(), ss.SCENARIO_BASIS_META: basis})
    cutoffs = [got(ss.prepare_open_month, book_, flat, now) for book_ in (unowned, owned)]
    R.check("#4700 open month: a live start stored without this scenario's basis is restarted now, one with it is kept",
            cutoffs == [(basis, ss.utc_hour_floor(now).timestamp()), (basis, dec.timestamp())]
            and ss._meta_int(unowned, "2026-12", ss.SCENARIO_BASIS_META) == basis, f"{cutoffs}")

    # A flat price reads no entity, so the entity's history cannot stop its backfill.
    foreign = {"scenario_currency": "EUR"}
    status = {name: ss._hourly_entity_status(conf, foreign, "SEK") for name, conf in (("flat", flat), ("entity", entity))}
    R.check("#4700 backfill status: a foreign entity currency stops the entity scenario and not the flat one",
            status["flat"] == "ok" and status["entity"] != "ok", f"{status}")
    rates = hours(oct_, 1, scenario_price=3.0, spot_price=1.0)
    rate = {name: ss._hourly_total_rate(ctx(conf), rates, int(oct_.timestamp()), oct_)
            for name, conf in (("flat", flat), ("entity", entity), ("external", external))}
    R.check("#4700 backfill rate: an entity scenario takes the hour's scenario price, not the spot price",
            rate == {"flat": 1.25, "entity": 3.0, "external": 3.0}, f"{rate}")

    # Hot water is spread evenly in proportion to its share: half the space energy adds half the mean weight.
    rows = [(1.0, 1.0, 1.0), (1.0, 1.0, 3.0)]
    weights = [ss._thermostat_dhw_weights(book(oct_, {"space": space, "dhw": dhw}), "2026-10", rows)
               for space, dhw in ((4.0, 2.0), (4.0, 0.0), (0.0, 2.0))]
    R.check("#4700 backfill weights: hot water adds its share of the mean space weight to every hour, and none without space heat",
            weights == [[2.0, 4.0], [1.0, 3.0], [1.0, 3.0]], f"{weights}")

    def spread(totals, energy, cov_hours=1.0):
        ledger = book(oct_, {"space": 1.0})
        err = got(ss._apply_backfilled_totals, ledger, oct_, "2026-10", [(2.0, energy, 1.0)], cov_hours, totals,
                  [{"kwh": 0.0, "sek": 0.0}] * 3)
        return err, ledger.line("2026-10", ss.SCENARIO_ACTUAL_LINE)["kwh"]

    spreads = {"energy": spread((0.0, 4.0, 0.0), 5.0), "idle hours": spread((0.0, 4.0, 0.0), 0.0),
               "nothing": spread((0.0, 0.0, 0.0), 5.0, 0.0)}
    R.check("#4700 backfill totals: hours that drew nothing, or no hours and no energy, book 0 kWh and divide by nothing",
            spreads == {"energy": (None, 4.0), "idle hours": (None, 0.0), "nothing": (None, 0.0)}, f"{spreads}")

    # What live booking already holds is taken off the open month alone, and only once it holds an hour.
    saved = {"savings_baseline": 10.0, "savings_actual": 8.0, "savings_comfort": 6.0,
             ss.SCENARIO_BASELINE_LINE: 3.0, ss.SCENARIO_ACTUAL_LINE: 2.0, ss.SCENARIO_COMFORT_LINE: 1.0}

    def pre(live_h, live_elig):
        ledger = book(dec, saved, {ss.SETTLED_HOURS_META: 10.0, ss.SCENARIO_HOURS_META: live_h, ss.SCENARIO_ELIGIBLE_HOURS_META: live_elig},
                      {ss.SCENARIO_BASIS_META: basis})
        return ss._pre_cutoff_context(ledger, "2026-12", ledger.months["2026-12"], basis, "2026-12")

    pres = {"none live": pre(0.0, 0.0), "live": pre(2.0, 6.0)}
    R.check("#4700 pre-cutoff totals: lines without a live hour are not taken off, and eligible hours are not backfilled twice",
            pres == {"none live": (10.0, 0.0, 10.0, (10.0, 8.0, 6.0)), "live": (10.0, 2.0, 4.0, (7.0, 6.0, 5.0))}, f"{pres}")

    # One month through the hourly backfill, seen in the hours and the marks it leaves.
    def month(start, settled, cutoff, **kw):
        ledger = book(start, {"savings_baseline": 10.0, "savings_actual": 8.0}, {ss.SETTLED_HOURS_META: settled} if settled else {})
        return backfill(ledger, start, cutoff, **kw), ledger, ledger.months[led.month_key(start)]

    closed_st, closed, closed_m = month(oct_, 10.0, oct_ + timedelta(hours=2))
    R.check("#4700 backfill: hours after the cutoff are left to live booking",
            closed_st == "ok" and closed.meta_mean("2026-10", ss.SCENARIO_HOURS_META) == 2.0, f"{closed_st} {closed_m['meta']}")
    R.check("#4700 backfill: a closed month gets no live start and no eligible hours",
            not {ss.SCENARIO_LIVE_START_META, ss.SCENARIO_ELIGIBLE_HOURS_META} & set(closed_m["meta"]), f"{closed_m['meta']}")
    open_st, opened, open_m = month(dec, 10.0, dec + timedelta(hours=2))
    R.check("#4700 backfill: the open month gets its live start at the cutoff and its settled hours as eligible",
            open_st == "ok" and opened.meta_mean("2026-12", ss.SCENARIO_LIVE_START_META) == (dec + timedelta(hours=2)).timestamp()
            and opened.meta_mean("2026-12", ss.SCENARIO_ELIGIBLE_HOURS_META) == 10.0, f"{open_st} {open_m['meta']}")
    bare_st, _bare, bare_m = month(dec, 0.0, dec + timedelta(hours=2))
    R.check("#4700 backfill: an open month with nothing settled books no eligible sample and no scenario line",
            bare_st == "ok" and ss.SCENARIO_ELIGIBLE_HOURS_META not in bare_m["meta"]
            and set(bare_m["lines"]) == {"savings_baseline", "savings_actual"}, f"{bare_st} {bare_m}")

    absent = book(oct_, {"savings_actual": 8.0}, {ss.SETTLED_HOURS_META: 10.0})
    skipped = [got(ss.backfill_from_hourly, absent, ctx(flat), {}, {key: dec}, now) for key in ("2026-10", "2026-09")]
    R.check("#4700 backfill: a month without a savings baseline, or not in the ledger, is passed over unmarked",
            skipped == ["ok", "ok"] and set(absent.months) == {"2026-10"}
            and ss.SCENARIO_BACKFILL_BASIS_META not in absent.months["2026-10"]["meta"], f"{skipped} {absent.months}")
    again = backfill(closed, oct_, oct_ + timedelta(hours=4))
    R.check("#4700 backfill: a month already backfilled at this basis is not done again",
            again == "ok" and closed.meta_mean("2026-10", ss.SCENARIO_HOURS_META) == 2.0, f"{again} {closed_m['meta']}")

    # The offer module: the what-if's own `_actual` sensor carries a readable price and is no scenario.
    def live(unique_id):
        hass = FakeHass({"sensor.alt": FakeState("3.0", attributes={
            "unit_of_measurement": "SEK/kWh", "statistic_id": "nuclear_whatif:alt",
            "today": [{"start": now.isoformat(), "value": 3.0}]})})
        er.async_get(hass).add("sensor.alt", unique_id=unique_id, config_entry_id="nw1", platform="nuclear_whatif")
        return hass, so.entry_live_scenario_state(hass, external, "SEK", 1.0, now, owner=None)

    (hass, kept), (_, dropped) = live("alt"), live("alt_actual")
    R.check("#4700 live price: the what-if's actual-price sensor is unavailable, its scenario sensor is read",
            (kept[:2], dropped[:2]) == ((3.0, "ok"), (None, "entity_unavailable")), f"{kept} {dropped}")
    stats = {name: so._collect_stat_targets(hass, FakeEntry(entry_id="e1"), conf)["ext_stat_id"]
             for name, conf in (("template", entity), ("external", external))}
    R.check("#4700 statistics: only the external source reads the what-if's own statistic",
            stats == {"template": None, "external": "nuclear_whatif:alt"}, f"{stats}")

    class _Flow:
        def __init__(self, entry):
            self._data, self._reconfigure_entry = {}, entry

        async def async_step_user_sensors(self):
            return "sensors"

        async def async_step_scenario_savings(self):
            return "scenario"

    asked = {c.CONF_SCENARIO_SAVINGS_ENABLED: True, "k": 1}
    flows = {name: _Flow(entry) for name, entry in (("new", None), ("reconfigure", object()))}
    went = {name: (asyncio.run(so.after_user_step(flow, asked)), flow._data) for name, flow in flows.items()}
    R.check("#4700 set-up: a new install that asks for the scenario is shown its page, a reconfigure keeps its answers and goes on",
            went == {"new": ("scenario", asked), "reconfigure": ("sensors", asked)}, f"{went}")


_r12_survivors_scenario()


R.section("R11-OWNER-SETUP-PROCESS-VIEW P1: describe_setup's plant, the process view's vocabulary")

# The cells: the product of the plant axes' levels below, plus one toggle per
# hosted-part axis on two bases. Each cell's plant must be complete and
# distinct, and every pipe must implement a drawn edge.

from heatpump_optimizer import const as _pv_c
from heatpump_optimizer import process_plant as _pv_plant
from heatpump_optimizer import room_source as _pv_room_source
from heatpump_optimizer import topology as _pv_topo

from plant_cells import TOGGLES as _PV_TOGGLES, installs as _pv_installs_of, cells as _pv_cells  # noqa: E402

_pv_installs = _pv_installs_of()


def _pv_problems(config, setup):
    """Every way `plant` is not distinct and complete against `edges`."""
    plant = setup["plant"]
    parts = {part["id"]: part for part in plant["parts"]}
    junctions = {j["id"] for j in plant["junctions"]}
    edges = [tuple(e) for e in setup["edges"]]
    problems = []
    if len(parts) != len(plant["parts"]) or len(junctions) != len(plant["junctions"]):
        problems.append("duplicate part or junction id")

    def endpoint_ok(ref):
        if ref in junctions:
            return True
        part, _, port = ref.partition(".")
        return part in parts and port in parts[part]["ports"]

    runs = [(pipe["side"], pipe["from_port"], pipe["to_port"]) for pipe in plant["pipes"]]
    if len(set(runs)) != len(runs):
        problems.append("a pipe drawn twice")
    placed = set()
    for pipe in plant["pipes"]:
        if tuple(pipe["edge"]) not in edges:
            problems.append(f"pipe of an undrawn edge {pipe['edge']}")
        for ref in (pipe["from_port"], pipe["to_port"]):
            if not endpoint_ok(ref):
                problems.append(f"unknown endpoint {ref}")
            placed.add(ref.partition(".")[0])
        for via in pipe["via"]:
            if via not in parts:
                problems.append(f"unknown via {via}")
            placed.add(via)
    for edge in edges:
        sides = sorted({pipe["side"] for pipe in plant["pipes"] if tuple(pipe["edge"]) == edge})
        want = ["potable"] if edge == ("wood_tank", "dhw_tank") else ["return", "supply"]
        if sides != want:
            problems.append(f"edge {edge} has sides {sides}")
        for place in edge:
            if place not in parts:
                problems.append(f"place {place} has no part")
    for part_id, part in parts.items():
        if part_id not in placed and part.get("host") not in parts:
            problems.append(f"part {part_id} has no place")
    for j in junctions:
        if not any(p["to_port"] == j for p in plant["pipes"]) or not any(p["from_port"] == j for p in plant["pipes"]):
            problems.append(f"junction {j} is a dead end")
    p = _pv_topo.ThermalParameters.from_config(config)
    expected = {
        "wood_tank": any("wood_tank" in e for e in edges),
        "diverter": p.dhw_enabled and not p.one_store,
        "hybrid_source": bool(config.get(_pv_c.CONF_HYBRID_SOURCE_ENABLED)),
        "pv": bool(config.get(_pv_c.CONF_PV_ENABLED)),
        "cooling": bool(config.get(_pv_c.CONF_HEAT_PUMP_MODE_ENTITY)) and not config.get(_pv_c.CONF_NO_COOLING_CIRCUIT),
        "room_heat_source": bool(_pv_room_source.specs(config)) or (bool(config.get(_pv_c.CONF_EXTERNAL_HEAT_ENABLED)) and not any("wood_tank" in e for e in edges)),
        "lower_zone": p.two_zone_enabled,
        "wood_boiler": any("wood_tank" in e for e in edges),
        "pump_boiler": any("wood_tank" in e for e in edges),
        "pump_dhw": p.dhw_enabled and bool(config.get(_pv_c.CONF_VVC_PUMP_ENTITY)),
        "pump_space": True,
    }
    for part_id, want in expected.items():
        if (part_id in parts) != want:
            problems.append(f"part {part_id} present={part_id in parts}, expected {want}")
    has_vvc = bool(config.get(_pv_c.CONF_VVC_PUMP_ENTITY))
    if "dhw_tank" in parts:
        has_recirc = "recirc_in" in parts["dhw_tank"]["ports"]
        if has_recirc != has_vvc or ("pump_dhw" in parts) != has_recirc:
            problems.append(f"dhw_tank recirc_in={has_recirc} pump_dhw={'pump_dhw' in parts} vvc={has_vvc}")
    import json as _pv_json
    non_rooms = _pv_json.dumps({k: v for k, v in plant.items() if k != "rooms"})
    for key, val in config.items():
        if not (key.endswith("_entity") or key.endswith("_entities")):
            continue
        for item in val if isinstance(val, list) else [val]:
            if isinstance(item, str) and "." in item and item in non_rooms:
                problems.append(f"entity id {item} ({key}) leaked into plant")
    return problems


_pv_failures = {}
_pv_plants = {}
_pv_count = 0
for _pv_label, _pv_config in _pv_cells():
    _pv_count += 1
    _pv_setup = _pv_topo.describe_setup(dict(_pv_config))
    _pv_plants[_pv_label] = _pv_setup["plant"]
    _pv_bad = _pv_problems(_pv_config, _pv_setup)
    if _pv_bad:
        _pv_failures[_pv_label] = _pv_bad
# The catalog also draws layouts no install can store (the slab shunt): the
# vocabulary covers every catalog edge set, not only the resolvable ones.
_pv_two_zone = {_pv_c.CONF_TWO_ZONE_MODE: "on", _pv_c.CONF_MIXING_VALVE_MODE: "manual"}
for _pv_layout in _pv_topo.LAYOUTS:
    _pv_count += 1
    _pv_edges = [list(e) for e in _pv_topo.layout_edges(_pv_layout, two_zone=True, wood=False)]
    _pv_setup = {"edges": _pv_edges, "plant": _pv_plant.describe_plant(
        _pv_two_zone, _pv_topo.ThermalParameters.from_config(_pv_two_zone), _pv_edges, {})}
    _pv_bad = _pv_problems(_pv_two_zone, _pv_setup)
    if _pv_bad:
        _pv_failures[f"catalog {_pv_layout}"] = _pv_bad
R.check(
    f"R11-OWNER-SETUP-PROCESS-VIEW P1-a: every cell's plant is distinct and complete, each pipe a drawn edge ({_pv_count} cells)",
    not _pv_failures and _pv_count > 0 and len(_pv_installs) > 0,
    str(dict(list(_pv_failures.items())[:3])),
)


def _pv_charge_legs(plant):
    """Whether the diverter's legs meet the plant as the hydraulic reference has them.

    On non-``two_tank_4way`` layouts, the A leg lands on the buffer's top/supply port
    and the exchanger return lands on ``heat_pump.in`` (four tagged legs). On
    ``two_tank_4way`` (D-2 Option B), the A leg lands on ``j_buf_mid`` (joining
    ``buffer_tank.mid``/``supply`` into ``mixing_valve.b``), the exchanger return lands
    on ``j_ret_hp`` (``joining_pipe``) or ``j_hp_return`` (``buffer_bottom``), and the
    combined return enters ``heat_pump.in`` untagged (three tagged legs). None where the
    plant has no diverter."""
    if not any(part["id"] == "diverter" for part in plant["parts"]):
        return None
    buffer = next(part for part in plant["parts"] if part["id"] == "buffer_tank")
    legs = [(pipe["side"], pipe.get("leg"), pipe["from_port"], pipe["to_port"]) for pipe in plant["pipes"] if pipe.get("leg")]
    coupling = plant["templates"].get("coupling")
    if coupling:
        buf_mid = "buffer_tank.mid" if "mid" in buffer["ports"] else "buffer_tank.supply"
        joining = coupling.get("inlet") == _pv_c.PUMP_INLET_JOINING_PIPE
        ret_tee = "j_ret_hp" if joining else "j_hp_return"
        hp_ret_from = "j_inlet" if joining else "j_hp_return"
        pipes = {(p["side"], p["from_port"], p["to_port"]): p for p in plant["pipes"]}
        hp_ret = pipes.get(("return", hp_ret_from, "heat_pump.in"))
        return (("supply", "a", "heat_pump.out", "j_buf_mid") in legs
                and ("supply", "b", "heat_pump.out", "dhw_tank.coil_in") in legs
                and ("return", "b", "dhw_tank.coil_out", ret_tee) in legs
                and ("supply", buf_mid, "j_buf_mid") in pipes
                and ("supply", "j_buf_mid", "mixing_valve.b") in pipes
                and hp_ret is not None and hp_ret.get("leg") is None
                and len(legs) == 3)
    top = "buffer_tank.top" if "top" in buffer["ports"] else "buffer_tank.supply"
    return (("supply", "a", "heat_pump.out", top) in legs and ("return", "b", "dhw_tank.coil_out", "heat_pump.in") in legs
            and len(legs) == 4)


_pv_legs = {label: _pv_charge_legs(plant) for label, plant in _pv_plants.items()}
_pv_legs_two_tank = [label for label, ok in _pv_legs.items()
                     if ok is not None and _pv_plants[label]["templates"].get("coupling")]
R.check(
    "R12-OWNER-PROCESS-FLOW-OVERHAUL D-2 Option B: diverter legs match non-two-tank and two_tank_4way (j_buf_mid / "
    f"combined untagged return into heat_pump.in) ({sum(ok is not None for ok in _pv_legs.values())} cells, "
    f"{len(_pv_legs_two_tank)} two-tank)",
    all(ok is not False for ok in _pv_legs.values()) and len(_pv_legs_two_tank) > 0,
    str([label for label, ok in _pv_legs.items() if ok is False][:3]),
)


def _pv_presence(config):
    return _pv_plant.buffer_presence(config, _pv_topo.ThermalParameters.from_config(config))


_pv_rows = {
    "no volume, no probe": ({}, "absent"),
    "probe only (model default volume)": ({_pv_c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.b"}, "small"),
    # The options flow drops an untouched default volume, so storing the
    # default reads exactly as never storing one.
    "the default volume stored, no probe": ({_pv_c.CONF_BUFFER_TANK_VOLUME: _pv_c.DEFAULT_BUFFER_TANK_VOLUME}, "absent"),
    "the default volume and a probe": ({_pv_c.CONF_BUFFER_TANK_VOLUME: _pv_c.DEFAULT_BUFFER_TANK_VOLUME,
                                        _pv_c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.b"}, "small"),
    "one litre over the default, valve": ({_pv_c.CONF_BUFFER_TANK_VOLUME: _pv_c.DEFAULT_BUFFER_TANK_VOLUME + 1,
                                                  _pv_c.CONF_MIXING_VALVE_MODE: "manual"}, "small"),
    "just under the store minimum": ({_pv_c.CONF_BUFFER_TANK_VOLUME: _pv_c.BUFFER_STORE_MIN_VOLUME - 1}, "small"),
    "at the store minimum, no valve": ({_pv_c.CONF_BUFFER_TANK_VOLUME: _pv_c.BUFFER_STORE_MIN_VOLUME}, "pass_through"),
    "300 L, no valve": ({_pv_c.CONF_BUFFER_TANK_VOLUME: 300.0}, "pass_through"),
    "300 L, valve": ({_pv_c.CONF_BUFFER_TANK_VOLUME: 300.0, _pv_c.CONF_MIXING_VALVE_MODE: "manual"}, "store"),
}
_pv_got = {label: _pv_presence(cfg) for label, (cfg, _want) in _pv_rows.items()}
R.check(
    "R11-OWNER-SETUP-PROCESS-VIEW P1-a: the buffer's presence follows its four predicates at each edge",
    _pv_got == {label: want for label, (_cfg, want) in _pv_rows.items()},
    str(_pv_got),
)


def _pv_part(config, part_id):
    return next((p for p in _pv_topo.describe_setup(config)["plant"]["parts"] if p["id"] == part_id), None)


_pv_two_tank = dict(next(cfg for label, cfg in _pv_cells() if label == "two tank"))
_pv_exchanger = {
    "separate": _pv_part({_pv_c.CONF_DHW_ENABLED: True}, "dhw_tank"),
    "combi": _pv_part({_pv_c.CONF_DHW_ENABLED: True, _pv_c.CONF_COMBI_STORE: _pv_c.COMBI_STORE_LAYERED,
                      _pv_c.CONF_BUFFER_TANK_VOLUME: 300.0, _pv_c.CONF_MIXING_VALVE_MODE: "manual"}, "dhw_tank"),
}
R.check(
    "R12-OWNER-COMBI-LAYERED: a separate tank with no exchanger answer reads coil, typical; a combi store has no answer",
    [(_pv_exchanger[k]["variant"], _pv_exchanger[k]["exchanger"], _pv_exchanger[k]["typical"]) for k in ("separate", "combi")]
    == [("separate", "coil", True), ("internal_coil", None, False)],
    str(_pv_exchanger),
)
# Each published field at each level of its D12 row. The emitter per zone,
# the combi variant per type, the wood coil both ways, each host and role.
_pv_emitters = {
    answers: [(p["id"], p["emitter"]) for p in _pv_topo.describe_setup({
        _pv_c.CONF_TWO_ZONE_MODE: "on",
        **({_pv_c.CONF_UPPER_EMITTER: answers[0], _pv_c.CONF_LOWER_EMITTER: answers[1]} if answers[0] else {}),
    })["plant"]["parts"] if p["kind"] == "zone"]
    for answers in (("radiators", "floor"), ("floor", "radiators"), (None, None))
}
R.check(
    "R11-OWNER-SETUP-PROCESS-VIEW P1: each zone publishes its own emitter answer, radiators or floor, and None unanswered",
    _pv_emitters == {
        ("radiators", "floor"): [("upper_zone", "radiators"), ("lower_zone", "floor")],
        ("floor", "radiators"): [("upper_zone", "floor"), ("lower_zone", "radiators")],
        (None, None): [("upper_zone", None), ("lower_zone", None)],
    },
    str(_pv_emitters),
)
_pv_combi_kinds = (*_pv_c.COMBI_TANK_PRESETS, _pv_c.COMBI_TANK_CUSTOM)
_pv_variants = {
    kind: _pv_part({_pv_c.CONF_DHW_ENABLED: True, _pv_c.CONF_COMBI_STORE: _pv_c.COMBI_STORE_LAYERED,
                    _pv_c.CONF_BUFFER_TANK_VOLUME: 300.0, _pv_c.CONF_MIXING_VALVE_MODE: "manual",
                    _pv_c.CONF_DHW_COMBI_TANK_TYPE: kind}, "dhw_tank")["variant"]
    for kind in (*_pv_combi_kinds, "not_a_type")
}
R.check(
    "R12-OWNER-COMBI-LAYERED: a combi store's variant is its own type for every type, tank_in_tank from combi_store, and an unknown type the default",
    _pv_variants == {**{kind: kind for kind in _pv_combi_kinds}, "not_a_type": _pv_c.DEFAULT_DHW_COMBI_TANK_TYPE}
    and _pv_part({_pv_c.CONF_DHW_ENABLED: True, _pv_c.CONF_COMBI_STORE: _pv_c.COMBI_STORE_TANK_IN_TANK,
                  _pv_c.CONF_BUFFER_TANK_VOLUME: 300.0, _pv_c.CONF_MIXING_VALVE_MODE: "manual"}, "dhw_tank")["variant"] == "tank_in_tank"
    and len(set(_pv_variants.values())) == len(_pv_combi_kinds) > 1,
    str(_pv_variants),
)
_pv_wood_coil = {
    flag: _pv_part({**_pv_two_tank, _pv_c.CONF_DHW_WOOD_COIL_ENABLED: flag}, "dhw_tank")["wood_coil"]
    for flag in (False, True)
}
R.check(
    "R11-OWNER-SETUP-PROCESS-VIEW P1: the two-tank cell's hot water tank publishes wood_coil off and on with its key",
    _pv_wood_coil == {False: False, True: True},
    str(_pv_wood_coil),
)
# tvofi's v11.0.3 review: the process view draws each vessel to its configured
# volume, so each tank part publishes the volume the model runs it at.
_pv_volumes = {
    label: {part["id"]: part["volume_l"] for part in _pv_topo.describe_setup(dict(config))["plant"]["parts"] if "volume_l" in part}
    for label, config in {
        "set": {**_pv_two_tank, _pv_c.CONF_BUFFER_TANK_VOLUME: 750.0, _pv_c.CONF_WOOD_TANK_VOLUME: 750.0,
                _pv_c.CONF_DHW_TANK_VOLUME: 280.0},
        "unset": {k: v for k, v in _pv_two_tank.items() if k not in (_pv_c.CONF_WOOD_TANK_VOLUME, _pv_c.CONF_DHW_TANK_VOLUME)},
        "combi": {_pv_c.CONF_DHW_ENABLED: True, _pv_c.CONF_COMBI_STORE: _pv_c.COMBI_STORE_LAYERED, _pv_c.CONF_BUFFER_TANK_VOLUME: 500.0,
                  _pv_c.CONF_MIXING_VALVE_MODE: "manual", _pv_c.CONF_DHW_TANK_VOLUME: 280.0,
                  _pv_c.CONF_DHW_COMBI_TANK_TYPE: _pv_c.COMBI_TANK_CUSTOM, _pv_c.CONF_COMBI_POTABLE_VOLUME_L: 90.0},
        "bare": {},
    }.items()
}
R.check(
    "R12-OWNER-PROCESS-FLOW-OVERHAUL: every vessel publishes the volume the model runs it at, a combi store its two zone volumes, no buffer none",
    _pv_volumes == {
        "set": {"buffer_tank": 750.0, "wood_tank": 750.0, "dhw_tank": 280.0},
        "unset": {"buffer_tank": _pv_two_tank[_pv_c.CONF_BUFFER_TANK_VOLUME], "wood_tank": _pv_c.DEFAULT_WOOD_TANK_VOLUME,
                  "dhw_tank": _pv_c.DEFAULT_DHW_TANK_VOLUME},
        "combi": {"buffer_tank": 500.0, "dhw_tank": 280.0},
        "bare": {},
    },
    str(_pv_volumes),
)
# The visual review of 2026-12-23: the card reads the mode entity by the mode table's own cooling words, and only where one is configured.
from heatpump_optimizer import pump_mode as _pv_mode  # noqa: E402
_pv_cooling = {
    mode: next(part for part in _pv_topo.describe_setup({**_pv_two_tank, **mode_config})["plant"]["parts"] if part["id"] == "heat_pump").get("cooling_modes")
    for mode, mode_config in {"mode entity": {_pv_c.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode"}, "no mode entity": {}}.items()
}
R.check(
    "R12-OWNER-PROCESS-FLOW-OVERHAUL: the heat pump part publishes the folded words of the cooling modes, and none without a mode entity",
    _pv_cooling["no mode entity"] is None and _pv_cooling["mode entity"] == sorted(
        word for word, key in _pv_mode._ALIASES.items() if _pv_mode.MODES[key].cooling)
    and {"cool", "cooling", "cooldhw"} <= set(_pv_cooling["mode entity"]) and not {"heat", "dhw", "heatdhw"} & set(_pv_cooling["mode entity"]),
    str(_pv_cooling),
)
_pv_hosted = {
    part["id"]: (part.get("host"), part.get("role"))
    for config in (
        {**_pv_two_tank, **_PV_TOGGLES["pv"], **_PV_TOGGLES["cooling"], **_PV_TOGGLES["vvc pump"]},
        _PV_TOGGLES["room heat"],
    )
    for part in _pv_topo.describe_setup(dict(config))["plant"]["parts"]
    if "host" in part or "role" in part
}
R.check(
    "R11-OWNER-SETUP-PROCESS-VIEW P1: each hosted part names its host, and each pump its role",
    _pv_hosted == {
        "wood_boiler": ("wood_tank", None),
        "pump_boiler": ("wood_boiler", "boiler_charging"),
        "pump_dhw": ("dhw_tank", "dhw_circulation"),
        "pump_space": (None, "space_circulation"),
        "pv": ("heat_pump", None),
        "cooling": ("heat_pump", None),
        "room_heat_source": ("upper_zone", None),
    },
    str(_pv_hosted),
)

# #4244 part 2 (roster carry from #4301, item 7f22d122). A room source set by its
# kind key is the plant's room heat source, beside a wood tank too. A source heating
# only the lower floor is hosted there while the plant draws that zone.
def _pv_room_host(config):
    hosts = [part.get("host") for part in _pv_topo.describe_setup(dict(config))["plant"]["parts"] if part["id"] == "room_heat_source"]
    return hosts[0] if hosts else None


_pv_room_hosts = {
    label: _pv_room_host(config)
    for label, config in (
        ("masonry, minimal", _PV_TOGGLES["masonry heater"]),
        ("masonry lower, minimal", _PV_TOGGLES["masonry heater, lower zone"]),
        ("masonry, two tank", {**_pv_two_tank, **_PV_TOGGLES["masonry heater"]}),
        ("masonry lower, two tank", {**_pv_two_tank, **_PV_TOGGLES["masonry heater, lower zone"]}),
        ("no source, two tank", _pv_two_tank),
    )
}
R.check(
    "#4244 part 2: a room source's kind key places the room heat source, at its zone where the plant draws it",
    _pv_room_hosts == {
        "masonry, minimal": "upper_zone",
        "masonry lower, minimal": "upper_zone",
        "masonry, two tank": "upper_zone",
        "masonry lower, two tank": "lower_zone",
        "no source, two tank": None,
    },
    str(_pv_room_hosts),
)
# Two slots on the zones axis (D12): the source is hosted at the lower zone only when every slot
# heats it; one upper slot beside a lower one puts it at the upper zone.
_pv_slot_b = {_pv_c.CONF_ROOM_SOURCE_B_KIND: "stove", _pv_c.CONF_ROOM_SOURCE_B_SURFACE_ENTITY: "sensor.s"}
_pv_two_slot_hosts = {
    label: _pv_room_host({**_pv_two_tank, **_PV_TOGGLES["masonry heater, lower zone"], **_pv_slot_b, **b_zone})
    for label, b_zone in (("b upper", {}), ("b lower", {_pv_c.CONF_ROOM_SOURCE_B_ZONE: "lower"}))
}
R.check(
    "#4244 part 2: two room-source slots, one lower and one upper, host the room heat source at the upper zone; both lower, the lower",
    _pv_two_slot_hosts == {"b upper": "upper_zone", "b lower": "lower_zone"},
    str(_pv_two_slot_hosts),
)
_pv_templates = {
    layout: _pv_topo.describe_setup({**_pv_two_tank, _pv_c.CONF_TOPOLOGY_LAYOUT: layout})["plant"]["templates"]
    for layout in ("two_tank_4way", "single_tank_valve")
}
R.check(
    "R11-OWNER-SETUP-PROCESS-VIEW P1: with no coupling key, two_tank_4way's template reads separate and typical; other layouts offer none",
    _pv_templates == {"two_tank_4way": {"coupling": {"tanks": "separate", "typical": True}}, "single_tank_valve": {}},
    str(_pv_templates),
)
_pv_legs = {
    flag: _pv_topo.describe_setup({_pv_c.CONF_DHW_ENABLED: True, _pv_c.CONF_HEAT_METER_SEES_DHW: flag})["plant"]["meter_leg"]
    for flag in (False, True)
}
_pv_hp_legs = sorted(
    (tuple(p["edge"]), p["side"], p.get("leg"))
    for p in _pv_topo.describe_setup({_pv_c.CONF_DHW_ENABLED: True})["plant"]["pipes"] if p["edge"][0] == "heat_pump"
)
R.check(
    "R11-OWNER-SETUP-PROCESS-VIEW P1: meter_leg follows heat_meter_sees_dhw, and the diverter's legs are a (space) and b (hot water)",
    _pv_legs == {False: "a", True: "common"} and _pv_hp_legs == [
        (("heat_pump", "buffer_tank"), "return", "a"), (("heat_pump", "buffer_tank"), "supply", "a"),
        (("heat_pump", "dhw_tank"), "return", "b"), (("heat_pump", "dhw_tank"), "supply", "b"),
    ],
    f"{_pv_legs} {_pv_hp_legs}",
)


def _pv_runs(plant):
    return [f"{p['side']} {p['from_port']} -> {p['to_port']}" + (f" via {','.join(p['via'])}" if p["via"] else "")
            for p in plant["pipes"]]


def _pv_valves(plant):
    return [(p["id"], p["ways"], p["ports"]) for p in plant["parts"] if "ways" in p]


_pv_slab_config = {**_pv_two_zone, _pv_c.CONF_TOPOLOGY_LAYOUT: "valve_upper_direct_slab"}
_pv_graphs = {
    # Wood on the 4-way's A, the buffer on B, both drawn at mid; the zones in
    # parallel behind one T, their returns joined at one T feeding C and both
    # tank bottoms (the separate-tanks template).
    "two tank": _pv_topo.describe_setup(_pv_two_tank)["plant"],
    "no valve, two zones, no buffer": _pv_topo.describe_setup({_pv_c.CONF_TWO_ZONE_MODE: "on"})["plant"],
    "valve upper, slab direct": _pv_topo.describe_setup(_pv_slab_config)["plant"],
    "slab shunt (catalog only)": _pv_plant.describe_plant(
        _pv_slab_config, _pv_topo.ThermalParameters.from_config(_pv_slab_config),
        _pv_topo.layout_edges("slab_shunt", two_zone=True, wood=False), {}),
}
_pv_want = {
    "two tank": ([("mixing_valve", 4, ["a", "b", "c", "ab"])], [
        "supply heat_pump.out -> j_buf_mid via diverter", "return j_buf_bot -> j_hp_return",
        "return j_hp_return -> heat_pump.in",
        "supply buffer_tank.mid -> j_buf_mid", "supply j_buf_mid -> mixing_valve.b",
        "return j_return_mixing_valve -> mixing_valve.c",
        "return j_return_mixing_valve -> j_buf_bot", "return j_buf_bot -> buffer_tank.bottom",
        "supply wood_tank.mid -> mixing_valve.a",
        "return j_return_mixing_valve -> wood_tank.bottom",
        "supply mixing_valve.ab -> j_supply_mixing_valve via pump_space",
        "supply j_supply_mixing_valve -> upper_zone.in", "return upper_zone.out -> j_return_mixing_valve",
        "supply j_supply_mixing_valve -> lower_zone.in", "return lower_zone.out -> j_return_mixing_valve",
        "supply heat_pump.out -> dhw_tank.coil_in via diverter", "return dhw_tank.coil_out -> j_hp_return",
    ]),
    "no valve, two zones, no buffer": ([], [
        "supply heat_pump.out -> buffer_tank.supply", "return buffer_tank.return -> heat_pump.in",
        "supply buffer_tank.supply -> j_supply_buffer_tank via pump_space",
        "return j_return_buffer_tank -> buffer_tank.return",
        "supply j_supply_buffer_tank -> upper_zone.in", "return upper_zone.out -> j_return_buffer_tank",
        "supply j_supply_buffer_tank -> lower_zone.in", "return lower_zone.out -> j_return_buffer_tank",
    ]),
    "valve upper, slab direct": ([("mixing_valve", 3, ["a", "b", "ab"])], [
        "supply heat_pump.out -> buffer_tank.supply", "return buffer_tank.return -> heat_pump.in",
        "supply buffer_tank.supply -> mixing_valve.a", "return j_return_mixing_valve -> mixing_valve.b",
        "return j_return_mixing_valve -> buffer_tank.return",
        "supply mixing_valve.ab -> upper_zone.in via pump_space", "return upper_zone.out -> j_return_mixing_valve",
        "supply buffer_tank.supply -> lower_zone.in", "return lower_zone.out -> buffer_tank.return",
    ]),
    "slab shunt (catalog only)": ([("mixing_valve", 3, ["a", "b", "ab"]), ("slab_shunt", 3, ["a", "b", "ab"])], [
        "supply heat_pump.out -> buffer_tank.supply", "return buffer_tank.return -> heat_pump.in",
        "supply buffer_tank.supply -> mixing_valve.a", "return j_return_mixing_valve -> mixing_valve.b",
        "return j_return_mixing_valve -> buffer_tank.return",
        "supply mixing_valve.ab -> upper_zone.in via pump_space", "return upper_zone.out -> j_return_mixing_valve",
        "supply buffer_tank.supply -> slab_shunt.a", "return j_return_slab_shunt -> slab_shunt.b",
        "return j_return_slab_shunt -> buffer_tank.return",
        "supply slab_shunt.ab -> lower_zone.in", "return lower_zone.out -> j_return_slab_shunt",
    ]),
}
# Pipe order carries no meaning: the runs compare as sets, sorted.
_pv_want = {label: (valves, sorted(runs)) for label, (valves, runs) in _pv_want.items()}
_pv_got_graphs = {label: (_pv_valves(plant), sorted(_pv_runs(plant))) for label, plant in _pv_graphs.items()}
R.check(
    "R11-OWNER-SETUP-PROCESS-VIEW P1: each layout's pipe graph names its valve kind, ports and Ts as drawn",
    _pv_got_graphs == _pv_want,
    str({k: v for k, v in _pv_got_graphs.items() if v != _pv_want[k]}),
)
_pv_tank_draws = {
    label: sorted(f"{p['side']} {p['from_port']} -> {p['to_port']}" for p in plant["pipes"]
                  if p["from_port"].split(".")[0] in ("buffer_tank", "wood_tank"))
    for label, plant in (
        ("3-way, 300 L", _pv_topo.describe_setup({_pv_c.CONF_TOPOLOGY_LAYOUT: "single_tank_valve",
                                                  _pv_c.CONF_BUFFER_TANK_VOLUME: 300.0,
                                                  _pv_c.CONF_MIXING_VALVE_MODE: "manual"})["plant"]),
        ("4-way", _pv_graphs["two tank"]),
    )
}
R.check(
    "R11-OWNER-SETUP-PROCESS-VIEW P1: a 3-way valve draws a stored buffer from its top; only the 4-way draws each tank at mid",
    _pv_tank_draws == {
        "3-way, 300 L": ["return buffer_tank.bottom -> heat_pump.in", "supply buffer_tank.top -> mixing_valve.a"],
        "4-way": ["supply buffer_tank.mid -> j_buf_mid", "supply wood_tank.mid -> mixing_valve.a"],
    },
    str(_pv_tank_draws),
)
# R12-OWNER-PROCESS-FLOW-OVERHAUL D-2 Option B, D-3, and PR 1 census preconditions.
_pv_two_tank_join = _pv_topo.describe_setup({
    **_pv_two_tank, _pv_c.CONF_TANK_COUPLING: "joined", _pv_c.CONF_PUMP_INLET: _pv_c.PUMP_INLET_JOINING_PIPE,
})["plant"]
_pv_two_tank_join_combi = _pv_topo.describe_setup({
    **_pv_two_tank, _pv_c.CONF_TANK_COUPLING: "joined", _pv_c.CONF_PUMP_INLET: _pv_c.PUMP_INLET_JOINING_PIPE,
    _pv_c.CONF_COMBI_STORE: _pv_c.COMBI_STORE_LAYERED,
})["plant"]
_pv_two_tank_join_nodhw = _pv_topo.describe_setup({
    **_pv_two_tank, _pv_c.CONF_TANK_COUPLING: "joined", _pv_c.CONF_PUMP_INLET: _pv_c.PUMP_INLET_JOINING_PIPE,
    _pv_c.CONF_DHW_ENABLED: False,
})["plant"]
_pv_two_tank_bot_combi = _pv_topo.describe_setup({
    **_pv_two_tank, _pv_c.CONF_COMBI_STORE: _pv_c.COMBI_STORE_LAYERED,
})["plant"]
_pv_two_tank_bot_nodhw = _pv_topo.describe_setup({
    **_pv_two_tank, _pv_c.CONF_DHW_ENABLED: False,
})["plant"]
_pv_two_tank_join_absent = _pv_topo.describe_setup({
    **{k: v for k, v in _pv_two_tank.items() if k != _pv_c.CONF_BUFFER_TANK_VOLUME},
    _pv_c.CONF_TANK_COUPLING: "joined", _pv_c.CONF_PUMP_INLET: _pv_c.PUMP_INLET_JOINING_PIPE,
})["plant"]
_pv_join_want = sorted([
    "supply heat_pump.out -> j_buf_mid via diverter",
    "return j_inlet -> heat_pump.in",
    "return j_inlet -> j_bottom_buf",
    "supply buffer_tank.mid -> j_buf_mid",
    "supply j_buf_mid -> mixing_valve.b",
    "return j_return_mixing_valve -> j_ret_hp",
    "return j_ret_hp -> j_inlet",
    "return j_bottom_buf -> buffer_tank.bottom",
    "return j_bottom_buf -> j_c",
    "return j_c -> mixing_valve.c",
    "supply wood_tank.mid -> mixing_valve.a",
    "return j_c -> wood_tank.bottom",
    "supply mixing_valve.ab -> j_supply_mixing_valve via pump_space",
    "supply j_supply_mixing_valve -> upper_zone.in",
    "return upper_zone.out -> j_return_mixing_valve",
    "supply j_supply_mixing_valve -> lower_zone.in",
    "return lower_zone.out -> j_return_mixing_valve",
    "supply heat_pump.out -> dhw_tank.coil_in via diverter",
    "return dhw_tank.coil_out -> j_ret_hp",
])


def _pv_single_stub_ports(plant):
    """Every vessel port and ``heat_pump.in`` has degree 1 on ``two_tank_4way``."""
    from collections import Counter as _Ctr
    deg = _Ctr()
    for pipe in plant["pipes"]:
        for ref in (pipe["from_port"], pipe["to_port"]):
            if "." in ref:
                deg[ref] += 1
    vessels = {pt["id"] for pt in plant["parts"] if pt["kind"] in ("buffer", "wood_tank", "dhw_tank")}
    return {ref: n for ref, n in deg.items() if n != 1 and (ref == "heat_pump.in" or ref.split(".")[0] in vessels)}


R.check(
    "R12-OWNER-PROCESS-FLOW-OVERHAUL D-2 Option B: two_tank_4way joining_pipe/buffer_bottom variants emit exact tees with fanInOut == 1",
    sorted(_pv_runs(_pv_two_tank_join)) == _pv_join_want
    and "supply j_buf_mid -> dhw_tank.coil_in" in _pv_runs(_pv_two_tank_join_combi)
    and "return dhw_tank.coil_out -> j_return_mixing_valve" in _pv_runs(_pv_two_tank_join_combi)
    and "return j_return_mixing_valve -> j_inlet" in _pv_runs(_pv_two_tank_join_combi)
    and "return j_return_mixing_valve -> j_inlet" in _pv_runs(_pv_two_tank_join_nodhw)
    and "supply j_buf_mid -> dhw_tank.coil_in" in _pv_runs(_pv_two_tank_bot_combi)
    and "return j_buf_bot -> heat_pump.in" in _pv_runs(_pv_two_tank_bot_combi)
    and "return j_buf_bot -> heat_pump.in" in _pv_runs(_pv_two_tank_bot_nodhw)
    and "supply buffer_tank.supply -> j_buf_mid" in _pv_runs(_pv_two_tank_join_absent)
    and "return j_bottom_buf -> buffer_tank.return" in _pv_runs(_pv_two_tank_join_absent)
    and not any(_pv_single_stub_ports(pl) for pl in (
        _pv_two_tank_join, _pv_two_tank_join_combi, _pv_two_tank_join_nodhw,
        _pv_two_tank_bot_combi, _pv_two_tank_bot_nodhw, _pv_two_tank_join_absent,
        _pv_graphs["two tank"],
    ))
    and not any(_pv_single_stub_ports(pl) for pl in _pv_plants.values() if pl["templates"].get("coupling")),
    f"join={sorted(_pv_runs(_pv_two_tank_join))!r} stubs={_pv_single_stub_ports(_pv_two_tank_join)!r}",
)
_pv_vvc_matrix = {}
for _v_name, _v_base in (
    ("none", {}),
    ("separate", {_pv_c.CONF_DHW_ENABLED: True}),
    ("combi", {_pv_c.CONF_DHW_ENABLED: True, _pv_c.CONF_COMBI_STORE: _pv_c.COMBI_STORE_LAYERED,
               _pv_c.CONF_BUFFER_TANK_VOLUME: 300.0, _pv_c.CONF_MIXING_VALVE_MODE: "manual"}),
    ("two_tank", _pv_two_tank),
):
    for _v_key, _v_extra in (("unset", {}), ("empty", {_pv_c.CONF_VVC_PUMP_ENTITY: ""}),
                             ("set", {_pv_c.CONF_VVC_PUMP_ENTITY: "switch.vvc"})):
        _v_plant = _pv_topo.describe_setup({**_v_base, **_v_extra})["plant"]
        _v_parts = {pt["id"]: pt for pt in _v_plant["parts"]}
        _pv_vvc_matrix[(_v_name, _v_key)] = (
            "dhw_tank" in _v_parts,
            "recirc_in" in _v_parts.get("dhw_tank", {}).get("ports", ()),
            "pump_dhw" in _v_parts,
        )
R.check(
    "R12-OWNER-PROCESS-FLOW-OVERHAUL D-3: recirc_in and pump_dhw are emitted iff dhw_tank exists and vvc_pump_entity is set",
    _pv_vvc_matrix == {
        ("none", "unset"): (False, False, False),
        ("none", "empty"): (False, False, False),
        ("none", "set"): (False, False, False),
        ("separate", "unset"): (True, False, False),
        ("separate", "empty"): (True, False, False),
        ("separate", "set"): (True, True, True),
        ("combi", "unset"): (True, False, False),
        ("combi", "empty"): (True, False, False),
        ("combi", "set"): (True, True, True),
        ("two_tank", "unset"): (True, False, False),
        ("two_tank", "empty"): (True, False, False),
        ("two_tank", "set"): (True, True, True),
    },
    str(_pv_vvc_matrix),
)
# Census preconditions: verify all 5 PR 1 census gaps are live in tests/plant_cells.py.
_pv_cell_list = list(_pv_cells())
_pv_cell_setups = [(lbl, cfg, _pv_topo.describe_setup(dict(cfg))) for lbl, cfg in _pv_cell_list]
_pv_has_jacket = any(
    pt.get("exchanger") == "jacket"
    for _l, _c, st in _pv_cell_setups for pt in st["plant"]["parts"] if pt["id"] == "dhw_tank"
)
_pv_valve_modes = {st.get("valve_mode") for _l, _c, st in _pv_cell_setups}
_pv_has_vvc = any(
    "pump_dhw" in {pt["id"] for pt in st["plant"]["parts"]}
    and "recirc_in" in next(pt["ports"] for pt in st["plant"]["parts"] if pt["id"] == "dhw_tank")
    for _l, _c, st in _pv_cell_setups
)
_pv_has_cop = any(bool(cfg.get(_pv_c.CONF_COP_ENTITY)) for _l, cfg, _st in _pv_cell_setups)
_pv_emitter_pairs = {
    tuple(pt.get("emitter") for pt in st["plant"]["parts"] if pt["kind"] == "zone")
    for _l, _c, st in _pv_cell_setups
    if len([pt for pt in st["plant"]["parts"] if pt["kind"] == "zone"]) == 2
}
R.check(
    "R12-OWNER-PROCESS-FLOW-OVERHAUL §6: plant_cells covers jacket, smart_read/smart_write, vvc, cop, and all 4 2-zone emitter combos",
    _pv_has_jacket
    and {"smart_read", "smart_write"}.issubset(_pv_valve_modes)
    and _pv_has_vvc
    and _pv_has_cop
    and {("radiators", "floor"), ("floor", "radiators"), ("floor", "floor"), ("radiators", "radiators")}.issubset(_pv_emitter_pairs),
    f"jacket={_pv_has_jacket} modes={_pv_valve_modes!r} vvc={_pv_has_vvc} cop={_pv_has_cop} emitters={_pv_emitter_pairs!r}",
)
# R12-PLANT-CELLS-TAGGING: mechanical two-axis tags, validity partition, and stale-stored-layout fallback.
from plant_cells import REGIMES as _PV_REGIMES, classify_cell as _pv_classify  # noqa: E402
from heatpump_optimizer import hybrid_source as _pv_hy, mixing_valve as _pv_mv  # noqa: E402
from heatpump_optimizer.wood_fuel import wood_furnace_on as _pv_wood_on  # noqa: E402

_pv_cls_bad = []
_pv_stale_bad = []
_pv_stale_non_cart = []
_pv_regimes_seen = set()
_pv_tags_seen = set()
_pv_valid_n = 0
_pv_invalid_n = 0
_pv_opt_valid_n = 0
_pv_opt_invalid_n = 0
for _lbl, _cfg, _st in _pv_cell_setups:
    _cl = _pv_classify(_cfg, setup=_st)
    _p = _pv_topo.ThermalParameters.from_config(_cfg)
    _pv_regimes_seen.add(_cl["regime"])
    if _cl["regime"] not in _PV_REGIMES or _cl["regime"] != _p.topology_layout:
        _pv_cls_bad.append(f"{_lbl}: regime={_cl['regime']} want={_p.topology_layout}")
    _tags = _cl["tags"]
    if _tags != sorted(set(_tags)) or not _tags:
        _pv_cls_bad.append(f"{_lbl}: bad tags ordering/emptiness")
    _stored = _cfg.get(_pv_c.CONF_TOPOLOGY_LAYOUT)
    _stored_key = str(_stored) if _stored else None
    _cat = {item["key"]: bool(item["valid"]) for item in _st["catalog"]}
    _exp_layout_ok = True if _stored_key is None else _cat.get(_stored_key, False)
    _exp_combi_bad = (_cfg.get(_pv_c.CONF_COMBI_STORE) in _pv_c.COMBI_STORE_VALUES) and not _p.one_store
    _exp_reasons = (["layout_invalid_for_plant"] if not _exp_layout_ok else []) + (["combi_needs_store"] if _exp_combi_bad else [])
    if _cl["stored_layout"] != _stored_key or _cl["invalid_reasons"] != _exp_reasons or _cl["valid"] != (not _exp_reasons):
        _pv_cls_bad.append(f"{_lbl}: validity={_cl}")
    _exp_hy = _pv_hy.refusal(_cfg)
    _exp_rs = _pv_room_source.refusal(_cfg)
    _exp_opt_reasons = _exp_reasons + ([_exp_hy] if _exp_hy is not None else []) + sorted(_exp_rs.values())
    if _cl["hybrid_refusal"] != _exp_hy or _cl["options_invalid_reasons"] != _exp_opt_reasons or _cl["options_valid"] != (not _exp_opt_reasons):
        _pv_cls_bad.append(f"{_lbl}: options_validity={_cl}")
    _tag_set = set(_tags)
    _pv_tags_seen.update(_tag_set)
    _exp_tags = {
        "two_zone" if _p.two_zone_enabled else "single_zone",
        f"buffer_{_pv_plant.buffer_presence(_cfg, _p)}",
        f"valve_{_p.mixing_valve_mode}",
    }
    if _pv_mv.is_throttling(_p.mixing_valve_mode):
        _exp_tags.add("throttling_valve")
    if _pv_wood_on(_cfg):
        _exp_tags.add("wood_furnace")
    if _p.wood_tank_configured:
        _exp_tags.add("wood_probe")
    if _p.two_tank_modelled:
        _exp_tags.add("two_tank_modelled")
        if _p.tank_coupling == _pv_c.TANK_COUPLING_JOINED:
            _exp_tags.add("tanks_joined")
        if _p.pump_inlet == _pv_c.PUMP_INLET_JOINING_PIPE:
            _exp_tags.add("inlet_joining_pipe")
    if _p.dhw_enabled:
        _exp_tags.add("dhw")
        if _cfg.get(_pv_plant.CONF_DHW_EXCHANGER) == "jacket" and not _p.one_store:
            _exp_tags.add("dhw_jacket")
    if _cfg.get(_pv_c.CONF_COMBI_STORE) in _pv_c.COMBI_STORE_VALUES:
        _exp_tags.add("combi_requested")
    if _p.one_store:
        _exp_tags.add("combi_active")
    if _p.dhw_wood_coil_enabled:
        _exp_tags.add("dhw_wood_coil_requested")
    if _p.dhw_coil_active:
        _exp_tags.add("dhw_wood_coil")
    if _cfg.get(_pv_c.CONF_VVC_PUMP_ENTITY):
        _exp_tags.add("vvc_pump")
    if _cfg.get(_pv_c.CONF_HYBRID_SOURCE_ENABLED):
        _exp_tags.add("hybrid_source")
    if _cfg.get(_pv_c.CONF_PV_ENABLED):
        _exp_tags.add("pv")
    if _cfg.get(_pv_c.CONF_HEAT_PUMP_MODE_ENTITY) and not _cfg.get(_pv_c.CONF_NO_COOLING_CIRCUIT):
        _exp_tags.add("cooling")
    if any(pt["id"] == "room_heat_source" for pt in _st["plant"]["parts"]):
        _exp_tags.add("room_heat")
    if _cfg.get(_pv_c.CONF_HEAT_METER_SEES_DHW):
        _exp_tags.add("meter_sees_dhw")
    if _st["plant"]["rooms"]:
        _exp_tags.add("rooms")
    if _cfg.get(_pv_c.CONF_COP_ENTITY):
        _exp_tags.add("cop_sensor")
    if _p.pump_max_outlet_c is not None:
        _exp_tags.add("pump_max_outlet")
    for _place, _emitter in (_st.get("zone_emitters") or {}).items():
        if _emitter:
            _exp_tags.add(f"{_place}_{_emitter}")
    if not _exp_layout_ok:
        _exp_tags.add("stale_stored_layout")
    if _exp_combi_bad:
        _exp_tags.add("combi_needs_store")
    if _exp_hy is not None:
        _exp_tags.add("hybrid_refused")
    if _exp_rs:
        _exp_tags.add("room_source_refused")
    _zone_tags = [_t for _t in _tags if _t in ("single_zone", "two_zone")]
    _buf_tags = [_t for _t in _tags if _t.startswith("buffer_")]
    _valve_tags = [_t for _t in _tags if _t.startswith("valve_")]
    if len(_zone_tags) != 1 or len(_buf_tags) != 1 or len(_valve_tags) != 1:
        _pv_cls_bad.append(f"{_lbl}: non-exclusive zone={_zone_tags} buf={_buf_tags} valve={_valve_tags}")
    if _tag_set != _exp_tags:
        _pv_cls_bad.append(f"{_lbl}: tags extra={sorted(_tag_set - _exp_tags)} missing={sorted(_exp_tags - _tag_set)}")
    if _cl["valid"]:
        _pv_valid_n += 1
    else:
        _pv_invalid_n += 1
    if _cl["options_valid"]:
        _pv_opt_valid_n += 1
    else:
        _pv_opt_invalid_n += 1
    if "stale_stored_layout" in _tag_set:
        _stripped = _pv_topo.describe_setup({k: v for k, v in _cfg.items() if k != _pv_c.CONF_TOPOLOGY_LAYOUT})
        if _cl["stored_layout"] == _cl["regime"] or any(
            _st[k] != _stripped[k] for k in ("layout", "two_tank_modelled", "edges", "plant")
        ):
            _pv_stale_bad.append(_lbl)
        if "/zones=" not in _lbl:
            _pv_stale_non_cart.append(_lbl)
    elif _stored_key is not None and _cl["stored_layout"] != _cl["regime"]:
        _pv_stale_bad.append(f"unflagged:{_lbl}")
_pv_expected_population_tags = {
    "single_zone", "two_zone",
    "buffer_absent", "buffer_small", "buffer_pass_through", "buffer_store",
    "valve_none", "valve_manual", "valve_smart_read", "valve_smart_write",
    "throttling_valve", "wood_furnace", "wood_probe",
    "two_tank_modelled", "tanks_joined", "inlet_joining_pipe",
    "dhw", "dhw_jacket", "combi_requested", "combi_active",
    "dhw_wood_coil_requested", "dhw_wood_coil",
    "vvc_pump", "hybrid_source", "pv", "cooling", "room_heat",
    "meter_sees_dhw", "rooms", "cop_sensor", "pump_max_outlet",
    "upper_zone_radiators", "upper_zone_floor",
    "lower_zone_radiators", "lower_zone_floor",
    "stale_stored_layout", "combi_needs_store", "hybrid_refused",
}
R.check(
    f"R12-PLANT-CELLS-TAGGING: two-axis tags and validity match production predicates across {len(_pv_cell_setups)} cells "
    f"({_pv_valid_n} valid / {_pv_invalid_n} invalid; options {_pv_opt_valid_n}/{_pv_opt_invalid_n})",
    not _pv_cls_bad and _pv_regimes_seen == set(_PV_REGIMES)
    and _pv_expected_population_tags.issubset(_pv_tags_seen)
    and _pv_valid_n + _pv_invalid_n == len(_pv_cell_setups)
    and _pv_valid_n > 0 and _pv_invalid_n > 0 and _pv_opt_valid_n <= _pv_valid_n,
    f"bad={_pv_cls_bad[:4]} missing_pop={sorted(_pv_expected_population_tags - _pv_tags_seen)}",
)
_pv_tt_rh = dict(_pv_cell_list)["two tank + room heat"]
_pv_tt_rh_cls = _pv_classify(_pv_tt_rh)
R.check(
    "R12-PLANT-CELLS-TAGGING: two tank + room heat is the sole non-cartesian stale_stored_layout cell and falls back cleanly",
    not _pv_stale_bad and _pv_stale_non_cart == ["two tank + room heat"]
    and _pv_tt_rh_cls["stored_layout"] == "two_tank_4way"
    and _pv_tt_rh_cls["regime"] == "single_tank_valve"
    and _pv_tt_rh_cls["invalid_reasons"] == ["layout_invalid_for_plant"]
    and {"stale_stored_layout", "room_heat"}.issubset(_pv_tt_rh_cls["tags"])
    and "wood_probe" not in _pv_tt_rh_cls["tags"]
    and "two_tank_modelled" not in _pv_tt_rh_cls["tags"],
    f"stale_bad={_pv_stale_bad[:3]} non_cart={_pv_stale_non_cart} cls={_pv_tt_rh_cls}",
)
# Null control: perturbing a valid cell (dropping wood furnace on two tank, enabling combi without store, or dropping room-source probe) flips validity.
_pv_null_base = dict(_pv_cell_list)["two tank"]
_pv_null_stale = _pv_classify({**_pv_null_base, _pv_c.CONF_WOOD_FURNACE_ENABLED: False})
_pv_null_combi = _pv_classify({_pv_c.CONF_DHW_ENABLED: True, _pv_c.CONF_COMBI_STORE: _pv_c.COMBI_STORE_LAYERED})
_pv_rs_ok_cfg = dict(_pv_cell_list)["minimal + masonry heater"]
_pv_rs_ok = _pv_classify(_pv_rs_ok_cfg)
_pv_rs_bad = _pv_classify({k: v for k, v in _pv_rs_ok_cfg.items() if k != _pv_c.CONF_ROOM_SOURCE_A_SURFACE_ENTITY})
_pv_empty_layout = _pv_classify({_pv_c.CONF_TOPOLOGY_LAYOUT: ""})
_pv_rooms_scalar = _pv_classify({_pv_c.CONF_ROOM_TEMPERATURE_ENTITIES: "sensor.r1"})
_pv_rooms_list = _pv_classify({_pv_c.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.r1"]})
R.check(
    "R12-PLANT-CELLS-TAGGING null control: wood/combi/hybrid/room_source perturbations flip validity; empty layout and scalar rooms match production",
    _pv_classify(_pv_null_base)["valid"] is True
    and _pv_null_stale["valid"] is False and _pv_null_stale["invalid_reasons"] == ["layout_invalid_for_plant"]
    and _pv_null_combi["valid"] is False and _pv_null_combi["invalid_reasons"] == ["combi_needs_store"]
    and _pv_classify({**_pv_null_base, _pv_c.CONF_HYBRID_SOURCE_ENABLED: True})["options_valid"] is False
    and _pv_classify({**_pv_null_base, _pv_c.CONF_HYBRID_SOURCE_ENABLED: True})["valid"] is True
    and _pv_rs_ok["valid"] is True and _pv_rs_ok["options_valid"] is True
    and _pv_rs_ok["options_invalid_reasons"] == [] and "room_source_refused" not in _pv_rs_ok["tags"]
    and _pv_rs_bad["valid"] is True and _pv_rs_bad["invalid_reasons"] == []
    and _pv_rs_bad["options_valid"] is False
    and _pv_rs_bad["options_invalid_reasons"] == ["room_source_needs_input"]
    and "room_source_refused" in _pv_rs_bad["tags"]
    and _pv_empty_layout["stored_layout"] is None and _pv_empty_layout["valid"] is True
    and _pv_empty_layout["invalid_reasons"] == [] and "stale_stored_layout" not in _pv_empty_layout["tags"]
    and "rooms" not in _pv_rooms_scalar["tags"] and "rooms" in _pv_rooms_list["tags"],
    f"stale={_pv_null_stale} combi={_pv_null_combi} rs_bad={_pv_rs_bad} empty={_pv_empty_layout} rooms_scalar={_pv_rooms_scalar['tags']}",
)
# Mutation kills (PR #4959 review): synthetic cells the census population never reaches.
import contextlib as _pv_ctx, io as _pv_io, json as _pv_json  # noqa: E402
from unittest import mock as _pv_mock  # noqa: E402
import plant_cells as _pv_pcm  # noqa: E402

_pv_two_refusals = _pv_classify({
    _pv_c.CONF_ROOM_SOURCE_A_KIND: "masonry", _pv_c.CONF_ROOM_SOURCE_B_KIND: "masonry",
    _pv_c.CONF_ROOM_SOURCE_B_SURFACE_ENTITY: "sensor.w", _pv_c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w",
})
_pv_unknown_layout = _pv_classify({_pv_c.CONF_TOPOLOGY_LAYOUT: "no_such_layout"})
_pv_combi_jacket = _pv_classify({
    **_pv_pcm.TWO_TANK, _pv_c.CONF_COMBI_STORE: _pv_c.COMBI_STORE_LAYERED, _pv_plant.CONF_DHW_EXCHANGER: "jacket"})
_pv_no_cool = _pv_classify({_pv_c.CONF_HEAT_PUMP_MODE_ENTITY: "select.m", _pv_c.CONF_NO_COOLING_CIRCUIT: True})
_pv_combi_no_dhw = _pv_classify({_pv_c.CONF_COMBI_STORE: _pv_c.COMBI_STORE_LAYERED})
with _pv_mock.patch.object(_pv_pcm, "cells", lambda: iter([("minimal", {})])), _pv_ctx.redirect_stdout(_pv_io.StringIO()) as _pv_out:
    _pv_pcm.main()
_pv_main_cls = _pv_json.loads(_pv_out.getvalue())[0]["classification"]
R.check(
    "R12-PLANT-CELLS-TAGGING mutation kills: unknown layout is stale, refusals sorted and complete, jacket/cooling/combi tags and main() classification",
    _pv_unknown_layout["valid"] is False and "stale_stored_layout" in _pv_unknown_layout["tags"]
    and _pv_unknown_layout["invalid_reasons"] == ["layout_invalid_for_plant"]
    and _pv_two_refusals["options_invalid_reasons"] == ["room_source_entity_shared", "room_source_needs_input"]
    and "combi_active" in _pv_combi_jacket["tags"] and "dhw_jacket" not in _pv_combi_jacket["tags"]
    and "cooling" not in _pv_no_cool["tags"]
    and "combi_requested" in _pv_combi_no_dhw["tags"] and "dhw" not in _pv_combi_no_dhw["tags"]
    and _pv_main_cls.get("regime") == "no_valve" and _pv_main_cls.get("valid") is True and bool(_pv_main_cls.get("tags")),
    f"unknown={_pv_unknown_layout} refusals={_pv_two_refusals['options_invalid_reasons']} combi_jacket={_pv_combi_jacket['tags']} main={_pv_main_cls}",
)
_pv_rooms = {
    label: _pv_topo.describe_setup({_pv_c.CONF_ROOM_TEMPERATURE_ENTITIES: value})["plant"]["rooms"]
    for label, value in (("list", ["sensor.r1", "", "sensor.r2"]), ("one", ["sensor.r1"]), ("no list", "sensor.r1"), ("none", None))
}
R.check(
    "R11-OWNER-SETUP-PROCESS-VIEW P1: rooms are the room probes the solve reads, one or many, blanks dropped, a non-list none (#4710)",
    _pv_rooms == {"list": ["sensor.r1", "sensor.r2"], "one": ["sensor.r1"], "no list": [], "none": []},
    str(_pv_rooms),
)
_pv_params = _pv_topo.ThermalParameters.from_config({})
R.check(
    "R11-OWNER-SETUP-PROCESS-VIEW P1: the plant's estimate inputs are the model's own floored parameters",
    _pv_topo.describe_setup({})["plant"]["estimate"] == {
        "max_electrical_power_kw": _pv_params.max_electrical_power,
        "cop_nominal": _pv_params.cop_nominal_floored,
        "emitter_design_delta_t_k": _pv_params.emitter_design_delta_t_floored,
        "radiator_power_fraction": _pv_params.radiator_power_fraction,
        "water_cp_kj_per_kg_k": _pv_c.WATER_CP_KJ_PER_KG_K,
        "water_kg_per_l": _pv_c.WATER_KG_PER_L,
    },
    str(_pv_topo.describe_setup({})["plant"]["estimate"]),
)


R.section("R11-OWNER-TWO-TANK-COUPLING-COP P2: apply_topology stores the two-tank plumbing answers")
from heatpump_optimizer import thermal_model as _tc_tm, valve_store as _tc_vs  # noqa: E402


def _tc_apply(layout, extra, options=None):
    """Run handle_apply_topology on one fake entry; return (written options, refusal or None)."""
    import asyncio as _aio
    from types import SimpleNamespace as _Ns
    from heatpump_optimizer import services as _svc
    from homeassistant.exceptions import ServiceValidationError as _SVE
    entry = _Ns(entry_id="tc", data={"mixing_valve_mode": "manual", "two_zone_mode": "on",
                                     "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt"},
                options=dict(options or {}))
    written = []
    hass = _Ns(config=_Ns(language="en"), config_entries=_Ns(async_update_entry=lambda e, options: written.append(dict(options))))
    saved = _svc._loaded_entries
    _svc._loaded_entries = lambda h, target_entry=None: [entry]
    try:
        _aio.run(_svc.handle_apply_topology(hass, _Ns(data={"layout": layout, **extra})))
    except _SVE as err:
        return written, err
    finally:
        _svc._loaded_entries = saved
    return written, None


_tc_w, _tc_err = _tc_apply("two_tank_4way", {"tank_coupling": "joined", "pump_inlet": "joining_pipe"})
R.check("(g) apply_topology stores both answers in the entry options, and the model reads them back",
        _tc_err is None and _tc_w and _tc_w[-1].get("tank_coupling") == "joined"
        and _tc_w[-1].get("pump_inlet") == "joining_pipe"
        and _tc_vs.tanks_coupled(_tc_tm.ThermalParameters.from_config(_tc_w[-1])), f"{_tc_w} {_tc_err!r}")
_tc_w2, _tc_err2 = _tc_apply("single_tank_valve", {"tank_coupling": "joined"})
R.check("(g) the plumbing answers are refused outside two_tank_4way, and nothing is written",
        _tc_err2 is not None and getattr(_tc_err2, "translation_key", None) == "apply_topology_plumbing_layout"
        and not _tc_w2, f"{_tc_w2} {_tc_err2!r}")
_tc_w3, _tc_err3 = _tc_apply("two_tank_4way", {}, options={"topology_layout": "two_tank_4way"})
R.check("(g) null control: a save naming no plumbing answer writes no plumbing key; the model reads separate tanks",
        _tc_err3 is None and _tc_w3 and "tank_coupling" not in _tc_w3[-1] and "pump_inlet" not in _tc_w3[-1]
        and not _tc_vs.tanks_coupled(_tc_tm.ThermalParameters.from_config(_tc_w3[-1])), f"{_tc_w3} {_tc_err3!r}")
from heatpump_optimizer import topology as _tc_topo  # noqa: E402

_TC_CFG = {"mixing_valve_mode": "manual", "two_zone_mode": "on", "wood_furnace_enabled": True,
           "wood_tank_top_entity": "sensor.wt", "topology_layout": "two_tank_4way"}
from plant_cells import cells as _oi_cells  # noqa: E402

_oi_bad = []
for _oi_label, _oi_config in _oi_cells():
    _oi_plant = _tc_topo.describe_setup(dict(_oi_config))["plant"]
    _oi_coupling = _oi_plant["templates"].get("coupling")
    if ("other_inlet" in _oi_plant) != (_oi_coupling is not None):
        _oi_bad.append(f"{_oi_label}: offered on the wrong layout")
    if any(pipe["from_port"] == pipe["to_port"] for pipe in _oi_plant["pipes"]):
        _oi_bad.append(f"{_oi_label}: a pipe from a T to itself")
    if _oi_coupling is not None:
        _oi_new = "buffer_bottom" if _oi_coupling.get("inlet") == "joining_pipe" else "joining_pipe"
        _oi_saved = _tc_topo.describe_setup({**_oi_config, "pump_inlet": _oi_new})["plant"]
        if _oi_plant.get("other_inlet") != {"pipes": _oi_saved["pipes"], "junctions": _oi_saved["junctions"]}:
            _oi_bad.append(f"{_oi_label}: {_oi_new}")
R.check("process view: the pump inlet not answered is published with the pipes that saving it gives, on every two-tank plant cell, and no pipe joins a T to itself",
        not _oi_bad, str(_oi_bad[:3]))
R.check("process view: the coupling template reads the stored answers; unanswered it is P1's typical separate tanks",
        _tc_topo.describe_setup(_TC_CFG)["plant"]["templates"]["coupling"] == {"tanks": "separate", "typical": True}
        and _tc_topo.describe_setup({**_TC_CFG, "tank_coupling": "joined", "pump_inlet": "joining_pipe"})["plant"][
            "templates"]["coupling"] == {"tanks": "joined", "typical": False, "inlet": "joining_pipe"})
_tc_half = _tc_tm.ThermalParameters.from_config({"tank_coupling": "joined", "pump_inlet": "buffer_bottom"})
R.check("joined tanks with the inlet at the buffer's bottom: no coupling (the inlet gate)",
        _tc_half.tank_coupling == "joined" and not _tc_vs.tanks_coupled(_tc_half), f"{_tc_half.pump_inlet}")

R.section("R11-OWNER-TWO-TANK-COUPLING-COP P3: apply_topology stores the hot-water exchanger answer (carry 3)")
from heatpump_optimizer import const as _hx_c, process_plant as _hx_pp  # noqa: E402

_HX_SEP = {_hx_c.CONF_DHW_ENABLED: True}
_HX_COMBI = {_hx_c.CONF_DHW_ENABLED: True, _hx_c.CONF_COMBI_STORE: _hx_c.COMBI_STORE_LAYERED,
             _hx_c.CONF_BUFFER_TANK_VOLUME: 300.0}
_HX_KEY = _hx_pp.CONF_DHW_EXCHANGER


def _hx_part(config):
    """The plant's hot-water tank part for one stored configuration, or None."""
    parts = _tc_topo.describe_setup(config)["plant"]["parts"]
    return next((x for x in parts if x["id"] == "dhw_tank"), None)


_hx_w, _hx_err = _tc_apply("two_tank_4way", {_HX_KEY: "jacket"}, options=_HX_SEP)
R.check("(g) apply_topology stores the separate tank's exchanger answer, and the plant draws it answered",
        _hx_err is None and _hx_w and _hx_w[-1].get(_HX_KEY) == "jacket"
        and _hx_part({**_TC_CFG, **_hx_w[-1]}) is not None
        and _hx_part({**_TC_CFG, **_hx_w[-1]})["exchanger"] == "jacket"
        and _hx_part({**_TC_CFG, **_hx_w[-1]})["typical"] is False, f"{_hx_w} {_hx_err!r}")
_hx_w1, _hx_err1 = _tc_apply("single_tank_valve", {_HX_KEY: "coil"}, options=_HX_SEP)
R.check("(g) the exchanger answer is the hot-water tank's, not the two-tank layout's: stored on single_tank_valve",
        _hx_err1 is None and _hx_w1 and _hx_w1[-1].get(_HX_KEY) == "coil", f"{_hx_w1} {_hx_err1!r}")
_hx_refusals = {
    "no hot-water tank": _tc_apply("two_tank_4way", {_HX_KEY: "jacket"}),
    "the same call switches the tank off": _tc_apply("two_tank_4way", {"dhw": False, _HX_KEY: "coil"}, options=_HX_SEP),
    "a combi store": _tc_apply("two_tank_4way", {_HX_KEY: "jacket"}, options=_HX_COMBI),
}
_hx_wc, _hx_errc = _tc_apply(
    "two_tank_4way", {_HX_KEY: "jacket"}, options={**_HX_COMBI, _hx_c.CONF_COMBI_STORE: _hx_c.COMBI_STORE_SEPARATE})
R.check("(g) the exchanger answer is refused with no hot-water tank and on a combi store, whose upper zone the pump heats directly, "
        "and accepted once the same house answers that its tanks are two",
        all(err is not None and getattr(err, "translation_key", None) == "apply_topology_exchanger_tank" and not w
            for w, err in _hx_refusals.values())
        and _hx_errc is None and _hx_wc and _hx_wc[-1].get(_HX_KEY) == "jacket", f"{_hx_refusals} {_hx_wc} {_hx_errc!r}")
_hx_w2, _hx_err2 = _tc_apply("two_tank_4way", {"dhw": True, _HX_KEY: "jacket"})
R.check("(g) a call that switches the separate tank on may answer its exchanger in the same write",
        _hx_err2 is None and _hx_w2 and _hx_w2[-1].get(_HX_KEY) == "jacket"
        and _hx_w2[-1].get(_hx_c.CONF_DHW_ENABLED) is True, f"{_hx_w2} {_hx_err2!r}")
_hx_w3, _hx_err3 = _tc_apply("two_tank_4way", {}, options=_HX_SEP)
R.check("(g) null control: a save naming no exchanger writes no exchanger key; the plant reads the typical coil",
        _hx_err3 is None and _hx_w3 and _HX_KEY not in _hx_w3[-1]
        and {k: _hx_part({**_TC_CFG, **_hx_w3[-1]})[k] for k in ("exchanger", "typical")}
        == {"exchanger": "coil", "typical": True}, f"{_hx_w3} {_hx_err3!r}")
R.check("an unrecognised stored exchanger reads as the typical coil; a combi store draws none",
        {k: _hx_part({**_TC_CFG, **_HX_SEP, _HX_KEY: "bogus"})[k] for k in ("exchanger", "typical")}
        == {"exchanger": "coil", "typical": True}
        and _hx_part({**_TC_CFG, **_HX_COMBI, _HX_KEY: "jacket"})["exchanger"] is None)


R.section("R11-ROOM-SOURCE-ROLE-SLOTS: room-source roles as setup slots")
from heatpump_optimizer import topology as _rss_topo  # noqa: E402

_rss_full = {
    "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
    "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 4.5,
    "dhw_tank_volume": 200.0, "mixing_valve_mode": "manual", "buffer_tank_volume": 750.0,
}
# R11-ROOM-SOURCE-ROLE-SLOTS: each room-source entity role is a setup slot
# exactly when the model reads it -- its slot configured, and the probe its
# kind runs on (surface for a stored kind, power for an instant one, the flag
# for both). D12 matrix: no source, A only, A and B, stored and instant kinds,
# with and without a wood tank, single- and two-tank layouts.
from heatpump_optimizer import room_source as _rs_mod  # noqa: E402

_rss_roles = {key: (s, role) for key, s, role in _rs_mod.ENTITY_ROLES}
_rss_wood = {
    "none": {},
    "wood, one tank": {"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt"},
    "wood, two tanks": {
        "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt",
        "mixing_valve_mode": "manual", "topology_layout": "two_tank_4way",
    },
}
_rss_sources = {
    "no source": {},
    "kind none, probes stored": {
        "room_source_a_kind": "none", "room_source_a_surface_entity": "sensor.s",
        "room_source_a_flag_entity": "binary_sensor.f",
    },
    "A stored": {"room_source_a_kind": "masonry"},
    "A instant": {"room_source_a_kind": "air-to-air"},
    "A stored, B instant": {"room_source_a_kind": "stove", "room_source_b_kind": "electric-panel"},
    "B stored alone": {"room_source_b_kind": "fireplace"},
}
_rss_bad, _rss_n, _rss_two_tank = [], 0, set()
for _rss_wl, _rss_wc in _rss_wood.items():
    for _rss_sl, _rss_sc in _rss_sources.items():
        _rss_cfg = {**_rss_full, "wood_furnace_enabled": False, **_rss_wc, **_rss_sc}
        _rss_setup = _rss_topo.describe_setup(_rss_cfg)
        _rss_two_tank.add(_rss_setup["two_tank_modelled"])
        _rss_got = {s["key"] for s in _rss_setup["slots"] if s["key"] in _rss_roles}
        _rss_want = {
            key for key, (s, role) in _rss_roles.items()
            if _rs_mod.slot_active(_rss_cfg, s)
            and role in ("flag", "surface" if _rs_mod.kind_is_stored(_rss_cfg.get(f"room_source_{s}_kind")) else "power")
        }
        _rss_n += 1
        if _rss_got != _rss_want:
            _rss_bad.append((_rss_wl, _rss_sl, sorted(_rss_got), sorted(_rss_want)))
R.check(
    "room-source roles are setup slots exactly when the model reads them",
    _rss_n == 18 and not _rss_bad and _rss_two_tank == {False, True}
    and len(_rss_roles) == 6,
    f"rows={_rss_n} two_tank={sorted(_rss_two_tank)} bad={_rss_bad[:3]}",
)
_rss_a = _rss_topo.describe_setup({**_rss_full, "room_source_a_kind": "masonry",
                               "room_source_a_surface_entity": "sensor.surface"})
_rss_slot = {s["key"]: s for s in _rss_a["slots"]}.get("room_source_a_surface_entity") or {}
R.check(
    "a published room-source slot carries its entity, place, domains and class",
    _rss_slot.get("entity") == "sensor.surface"
    and _rss_slot.get("place") == "upper_zone"
    and _rss_slot.get("domains") == ["sensor"]
    and _rss_slot.get("device_class") == "temperature",
    f"{_rss_slot}",
)
_rss_both = {**_rss_full, "room_source_a_kind": "masonry", "room_source_b_kind": "air-to-air"}
_rss_en = {s["key"]: s["label"] for s in _rss_topo.describe_setup(_rss_both)["slots"] if s["key"] in _rss_roles}
_rss_sv = {s["key"]: s["label"] for s in _rss_topo.describe_setup(_rss_both, "sv")["slots"] if s["key"] in _rss_roles}
R.check(
    "every published room-source slot label is translated on a Swedish install",
    len(_rss_en) == 4 and _rss_sv.keys() == _rss_en.keys()
    and all(_rss_sv[k] != _rss_en[k] for k in _rss_en),
    f"en={_rss_en} sv={_rss_sv}",
)

R.section("issues.floor_return_silence: the silent-minutes boundary (R12-SEAM-kernel-time)")
from heatpump_optimizer import issues as _kt_not_mod  # noqa: E402
_kt_n_t0 = datetime(2026, 10, 25, 0, 50, tzinfo=timezone.utc)
_kt_n_probs = [{"input": "floor_return_temp_entity", "entity_id": "sensor.fr"}]
_, _kt_n_at = _kt_not_mod.floor_return_silence(
    _kt_n_probs, _kt_n_t0, _kt_n_t0 + timedelta(minutes=_kt_not_mod.FLOOR_RETURN_SILENT_MINUTES),
)
_, _kt_n_in = _kt_not_mod.floor_return_silence(
    _kt_n_probs, _kt_n_t0, _kt_n_t0 + timedelta(minutes=_kt_not_mod.FLOOR_RETURN_SILENT_MINUTES, seconds=-1),
)
R.check(
    "R12-SEAM-kernel-time issues floor_return_silence boundary",
    _kt_n_at is not None and _kt_n_in is None,
    f"at={_kt_n_at!r} in={_kt_n_in!r}",
)

R.section("#4502: a refused scenario price row warns once while it lasts, not once per read")
import logging as _spl_logging  # noqa: E402
from heatpump_optimizer import log_latch as _spl_ll  # noqa: E402
from heatpump_optimizer import scenario_offer as _spl_so  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _spl_EC  # noqa: E402
from heatpump_optimizer.ledger import MonthlyLedger as _spl_ML  # noqa: E402

_SPL_T0 = datetime(2026, 12, 20, 0, 0, tzinfo=timezone.utc)


class _SplOwner:
    """A weak-referenceable stand-in for the config entry, which owns the latch."""


class _SplCap(_spl_logging.Handler):
    def __init__(self):
        super().__init__(_spl_logging.INFO)
        self.levels = []

    def emit(self, record):
        self.levels.append(record.levelname)


def _spl_cycles(rows, factor=1.0, main_feed_held=False):
    """Per cycle, the records the two scenario reads of one update write. ``rows`` holds each
    cycle's hour-20 value; the current price is always the plausible 1.0 row's."""
    hass, owner, cap, out, prices = FakeHass(), _SplOwner(), _SplCap(), [], []
    cfg = _spl_EC.from_mapping({
        "scenario_savings_enabled": True, "scenario_source": "external_integration",
        "scenario_entity": "sensor.scenario", "scenario_currency_factor": factor,
    })
    if main_feed_held:
        _spl_ll.log_held(owner, "implausible_price_rows", True, "main feed")
    logger, level = _spl_ll._LOGGER, _spl_ll._LOGGER.level
    logger.addHandler(cap)
    logger.setLevel(_spl_logging.INFO)
    try:
        for i, value in enumerate(rows):
            now = _SPL_T0 + timedelta(minutes=30 * i)
            hass.states.set("sensor.scenario", FakeState("1", attributes={
                "unit_of_measurement": "SEK/kWh",
                "raw_today": [{"start": (_SPL_T0 + timedelta(hours=h)).isoformat(),
                               "value": value if h == 20 else 1.0} for h in range(24)],
            }))
            cap.levels = []
            prices.append(_spl_so.pending_scenario_field(hass, cfg, 1.0, now, owner=owner)["scenario_price"])
            _spl_so.grid_view_bundle(hass, cfg, _spl_ML(), 1.0, now, owner=owner)
            out.append(cap.levels)
    finally:
        logger.removeHandler(cap)
        logger.setLevel(level)
    return out, prices, "implausible_price_rows" in _spl_ll._HELD_CONDITIONS.get(owner, {})


_SPL_SPELL = [["WARNING"], [], [], ["INFO"], [], ["WARNING"], []]
# The rows are judged once, converted: 5000 is refused as it is, 900 at the factor 10; 5000 at 0.001 is plausible.
_spl_got = {
    name: _spl_cycles([bad] * 3 + [1.0] * 2 + [bad] * 2, factor)
    for name, bad, factor in (("published", 5000.0, 1.0), ("converted", 900.0, 10.0))
}
_spl_clean = _spl_cycles([1.0] * 7)
_spl_small = _spl_cycles([5000.0] * 7, 0.001)
_spl_main = _spl_cycles([1.0, 5000.0, 1.0], main_feed_held=True)
R.check(
    "a refused scenario price row logs one WARNING per spell over repeated cycles, then clears and re-arms (#4502)",
    all(levels == _SPL_SPELL and prices == [factor] * 7
        for (levels, prices, _), factor in zip(_spl_got.values(), (1.0, 10.0)))
    and _spl_small[:2] == ([[]] * 7, [0.001] * 7),
    f"{_spl_got} {_spl_small}",
)
R.check(
    "null control: a clean scenario price series logs nothing, and the scenario never clears the main feed's latch",
    _spl_clean[0] == [[]] * 7 and _spl_main[2]
    and _spl_main[0] == [[], ["WARNING"], ["INFO"]],
    f"clean={_spl_clean} main={_spl_main}",
)

R.section("D6-s6-01: a plan that must go under a floor says so on its sensor and in one notice per entry")

# One whole coordinator cycle per case, on the verifier's house (v_fuse.py): -15 C, a 16 A x 3 fuse, the house drawing
# ``house`` kW of its 11 kW. The sensors' attributes and the notice are read where Home Assistant reads them.
from datetime import datetime as _pb_dt, timedelta as _pb_td, timezone as _pb_tz  # noqa: E402
from unittest import mock as _pb_mock  # noqa: E402

from harness import FakeEntry as _PbEntry, FakeHass as _PbHass, FakeState as _PbState  # noqa: E402
from homeassistant.util import dt as _pb_util  # noqa: E402

import heatpump_optimizer as _pb_package  # noqa: E402
from heatpump_optimizer import sensor as _pb_sensor  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _PbCoordinator  # noqa: E402

_PB_NOW = _pb_dt(2026, 2, 3, 5, 0, tzinfo=_pb_tz.utc)
_PB_FUSE = {"main_fuse_amperes": 16, "main_fuse_phases": 3, "fuse_guard_enabled": True}
_PB_MODES = ("Heating + DHW", "Heating", "DHW (Hot Water)", "Cooling", "Cooling + DHW")


async def _pb_none():
    return None


def _pb_coord(config, hass=None, entry_id="one"):
    c = _PbCoordinator(hass or _PbHass(), _PbEntry(entry_id=entry_id, data={
        "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.i",
        "outdoor_temp_entity": "sensor.o", "house_power_entity": f"sensor.h_{entry_id}",
        "heat_pump_power_entity": "sensor.p", **config}))
    c.entry.title = f"House {entry_id}"
    c._prices = [{"total": 1.0, "level": "NORMAL", "starts_at": (_PB_NOW + _pb_td(hours=k - 26)).isoformat()}
                 for k in range(74)]
    c._weather_forecast = [{"datetime": (_PB_NOW + _pb_td(hours=k)).isoformat(), "temperature": -15.0, "wind_speed": 2.0,
                            "precipitation": 0.0, "humidity": 80.0} for k in range(48)]
    c._fetch_tibber_prices = c._fetch_weather_forecast = c._fetch_solar_forecast = _pb_none
    return c


def _pb_cycle(c, house=10.9, mode="Heating + DHW"):
    """One update cycle: per plan sensor its floor-breach attributes, and the notices ``{id: (text key, placeholders)}``."""
    for ent, val, unit in (("sensor.i", 20.5, "°C"), ("sensor.o", -15.0, "°C"),
                           (f"sensor.h_{c.entry.entry_id}", house, "kW"), ("sensor.p", 0.0, "kW")):
        c.hass.states.set(ent, _PbState(str(val), unit=unit))
    c.hass.states.set("select.mode", _PbState(mode, attributes={"options": list(_PB_MODES)}))
    with _pb_mock.patch.object(_pb_util, "now", lambda *a, **k: _PB_NOW), \
            _pb_mock.patch.object(_pb_util, "utcnow", lambda *a, **k: _PB_NOW):
        c.data = asyncio.run(c._async_update_data())
    attrs = [{k: v for k, v in cls(c, c.entry).extra_state_attributes.items() if k.startswith("floor_breach")}
             for cls in (_pb_sensor.SpaceHeatingPlanSensor, _pb_sensor.DHWHeatingPlanSensor)]
    return attrs[0], attrs[1], _pb_notices(c.hass)


def _pb_notices(hass):
    return {i[1]: (i[2]["translation_key"], i[2]["translation_placeholders"])
            for i in getattr(hass, "issues", []) if i[1].startswith("plan_below_")}


_pb_one = _pb_coord(_PB_FUSE)
_pb_space, _pb_dhw, _pb_note = _pb_cycle(_pb_one)
_pb_miss = _pb_one.data["predictive_info"]["power_cap_breach_c"]
R.check(
    "a fuse guard that starves the plan is on the space plan sensor, with its cause, and in one notice (D6-s6-01)",
    _pb_space.get("floor_breach_causes") == ["idle_fuse"] and _pb_space["floor_breach_c"] > 5.0
    and abs(_pb_space["floor_breach_c"] - _pb_miss) <= 0.005
    and _pb_note == {"plan_below_comfort_floor_one": ("plan_below_comfort_floor_idle_fuse", {
        "name": "House one", "shortfall": f"{_pb_space['floor_breach_c']:.1f}"})},
    f"sensor {_pb_space}, the solve's own figure {_pb_miss:.2f}, notices {_pb_note}",
)
_pb_two = _pb_coord(_PB_FUSE, _pb_one.hass, "two")
_pb_two_space, _, _pb_both = _pb_cycle(_pb_two, house=3.0)
R.check(
    "null control: a second entry whose guard holds every floor raises nothing and leaves the first one's notice",
    _pb_two_space == {"floor_breach_c": 0.0, "floor_breach_causes": []} and _pb_both == _pb_note,
    f"second entry {_pb_two_space}, notices {_pb_both}",
)
_pb_cycle(_pb_two, house=10.9)
_pb_raised = _pb_notices(_pb_one.hass)
_pb_two.entry.runtime_data = _pb_two
asyncio.run(_pb_package.async_unload_entry(_pb_two.hass, _pb_two.entry))
_pb_kept = _pb_notices(_pb_one.hass)
_pb_cycle(_pb_coord(_PB_FUSE, _pb_one.hass, "two"), house=3.0)
R.check(
    "an entry that unloads keeps its notice; its next load's first whole cycle, the fuse holding every floor, clears "
    "it and no other's",
    sorted(_pb_raised) == ["plan_below_comfort_floor_one", "plan_below_comfort_floor_two"] and _pb_kept == _pb_raised
    and _pb_notices(_pb_one.hass) == _pb_note,
    f"raised {sorted(_pb_raised)}, unloaded {sorted(_pb_kept)}, left {_pb_notices(_pb_one.hass)}",
)
_pb_off_space, _pb_off_dhw, _pb_off_note = _pb_cycle(_pb_coord({**_PB_FUSE, "fuse_guard_enabled": False}))
R.check(
    "null control: with the guard off neither the attribute nor the notice exists",
    (_pb_off_space, _pb_off_dhw, _pb_off_note) == ({}, {}, {}), f"{_pb_off_space} {_pb_off_dhw} {_pb_off_note}",
)
_pb_h_space, _pb_h_dhw, _pb_h_note = _pb_cycle(_pb_coord({"dhw_enabled": True, "heat_pump_mode_entity": "select.mode"}), mode="Heating")
R.check(
    "a pump mode that makes no hot water is on the hot-water plan sensor and in its own notice, and names no room",
    _pb_h_space == {} and _pb_h_dhw.get("floor_breach_causes") == ["pump_mode"] and _pb_h_dhw["floor_breach_c"] > 0.5
    and {k: v[0] for k, v in _pb_h_note.items()} == {"plan_below_hot_water_floor_one": "plan_below_hot_water_floor_pump_mode"},
    f"space {_pb_h_space}, hot water {_pb_h_dhw}, notices {_pb_h_note}",
)
_pb_q_space, _pb_q_dhw, _pb_q_note = _pb_cycle(_pb_coord({"dhw_enabled": True, "quiet_off_windows": "07:00-23:00"}))
R.check(
    "a quiet Off window long enough to cool the house and the tank is named on both sensors and in both notices",
    _pb_q_space.get("floor_breach_causes") == ["quiet_off"] == _pb_q_dhw.get("floor_breach_causes")
    and sorted(v[0] for v in _pb_q_note.values()) == ["plan_below_comfort_floor_quiet_off", "plan_below_hot_water_floor_quiet_off"],
    f"space {_pb_q_space}, hot water {_pb_q_dhw}, notices {_pb_q_note}",
)
_pb_c_space, _pb_c_dhw, _pb_c_note = _pb_cycle(_pb_coord({**_PB_FUSE, "compressor_modulation": "on_off"}))
R.check(
    "an on/off compressor the fuse holds off is named as the fuse, not as a quiet window",
    _pb_c_space.get("floor_breach_causes") == ["idle_fuse"], f"{_pb_c_space} {_pb_c_note}",
)
_pb_rec = _pb_cycle(_pb_one, house=3.0)
R.check(
    "a recovered plan clears the notice and its sensor reads 0",
    _pb_rec == ({"floor_breach_c": 0.0, "floor_breach_causes": []}, {}, {}), f"{_pb_rec}",
)

# The last solve's figures outlive it: a mode that does not solve must publish none of them, on either surface.
from heatpump_optimizer import const as _pb_const  # noqa: E402

_pb_m = _pb_coord({**_PB_FUSE, "dhw_enabled": True})
_pb_m_seen = {}
for _pb_mode in _pb_const.OPERATION_MODES:
    _pb_m._mode = "auto"
    _pb_m_before = _pb_cycle(_pb_m)
    with _pb_mock.patch.object(_pb_util, "now", lambda *a, **k: _PB_NOW), \
            _pb_mock.patch.object(_pb_util, "utcnow", lambda *a, **k: _PB_NOW):
        asyncio.run(_pb_m.async_set_mode(_pb_mode, refresh=False))
    _pb_m_seen[_pb_mode] = (len(_pb_m_before[2]), [bool(x) for x in _pb_cycle(_pb_m)],
                            "power_cap_breach_c" in _pb_m.data["predictive_info"])
R.check(
    "a mode that does not solve ends both notices and drops both sensors' figures; one that solves under the same limit keeps them",
    _pb_m_seen == {m: (2, [m in ("auto", "economy")] * 3, True) for m in ("auto", "comfort", "economy", "off", "boost")},
    f"mode: (notices before, [room figure, tank figure, notices] after, last solve still held) {_pb_m_seen}",
)

R.section("D6-s6-01: which limit a floor breach is put down to")

import json as _fb_json  # noqa: E402
import pathlib as _fb_pathlib  # noqa: E402

from heatpump_optimizer import plan_breach as _fb  # noqa: E402


def _fb_run(gaps, kw=(0.0,) * 4, *, tank=None, caps=None, reasons=None, off=None, floor=None, info=None):
    res = SimpleNamespace(power_schedule=list(kw), dhw_power_schedule=None, predictive_info=dict(info or {}))
    arr = lambda v: None if v is None else np.array(v)  # noqa: E731
    _fb.publish_causes(res, arr(gaps), arr(tank), _fb.Limits(arr(caps), reasons, arr(off), 3.0, floor))
    return res.predictive_info


_FB_GAPS = [-1.0, 0.2, 0.9, 0.4]
_FB_ROWS = {
    "a cap the plan runs at, by its own reason": (
        dict(kw=[0, 1, 1, 0], caps=[1.0] * 4, reasons=np.array(["idle_silent_mode"] * 4, dtype=object)), ["idle_silent_mode"]),
    "a cap with no reasons is the fuse": (dict(kw=[0, 1, 1, 0], caps=[1.0] * 4), ["idle_fuse"]),
    "a cap the plan stays under is not the cause": (dict(kw=[0, 0.5, 0.5, 0], caps=[1.0] * 4), None),
    "a cap at nameplate holds nothing back": (dict(kw=[0, 3, 3, 0], caps=[3.0] * 4), None),
    "a cap under what an on/off pump runs at": (dict(caps=[1.0] * 4, floor=1.5), ["idle_fuse"]),
    "a cap an on/off pump can run under": (dict(caps=[2.0] * 4, floor=1.5), None),
    "a cap that bound only before the breach": (dict(kw=[1, 0, 0, 0], caps=[1.0, 3, 3, 3]), None),
    "a cap that bound only after the worst step": (dict(kw=[0, 0, 0, 1], caps=[3.0, 3, 3, 1]), None),
    "a cap that bound only at the breach's first step": (dict(kw=[0, 1, 0, 0], caps=[3.0, 1, 3, 3]), ["idle_fuse"]),
    "a cap that bound only at the worst step": (dict(kw=[0, 0, 1, 0], caps=[3.0, 3, 1, 3]), ["idle_fuse"]),
    "a cap at what an on/off pump runs at lets it start": (dict(caps=[1.5] * 4, floor=1.5), None),
    "a small cap the plan runs at": (dict(kw=[0, 0.5, 0.5, 0], caps=[0.5] * 4), ["idle_fuse"]),
    "a small cap the plan stays under": (dict(kw=[0, 0.1, 0.1, 0], caps=[0.5] * 4), None),
    "a cap 0.02 kW above the plan is run at": (dict(kw=[0, 0.98, 0.98, 0], caps=[1.0] * 4), ["idle_fuse"]),
    "a cap 0.03 kW above the plan is not": (dict(kw=[0, 0.97, 0.97, 0], caps=[1.0] * 4), None),
    "a cap 0.02 kW under nameplate is nameplate": (dict(kw=[0, 2.98, 2.98, 0], caps=[3.0 - 0.02] * 4), None),
    "a cap 0.03 kW under nameplate is a cap": (dict(kw=[0, 2.97, 2.97, 0], caps=[2.97] * 4), ["idle_fuse"]),
    "an Off step": (dict(off=[False, False, True, False]), ["quiet_off"]),
    "an Off step and the fuse": (dict(kw=[0, 1, 0, 0], caps=[1.0] * 4, off=[False, False, True, False]), ["idle_fuse", "quiet_off"]),
    "a mode block outranks the cap under it": (
        dict(caps=[0.0] * 4, info={"mode_blocked_space": True}), ["pump_mode"]),
}
for _fb_name, (_fb_kw, _fb_want) in _FB_ROWS.items():
    _fb_got = _fb_run(_FB_GAPS, **_fb_kw)
    R.check(f"the cause of a breach: {_fb_name}", _fb_got.get("power_cap_breach_causes") == _fb_want, f"{_fb_got}")
_fb_none = _fb_run([-1.0, 0.0, -0.2, 0.0], [1] * 4, caps=[1.0] * 4, tank=[-1.0] * 4)
R.check("null control: a held floor adds nothing under a binding cap", _fb_none == {}, f"{_fb_none}")
_fb_edge = _fb_run([0.6, 0.0, 0.9, 0.0], [1, 1, 0, 0], caps=[1.0, 1, 3, 3])
R.check("a room exactly at its floor is not under it: the breach starts after that step", _fb_edge == {}, f"{_fb_edge}")
_fb_cold = _fb_run([0.8, 0.9, 0.1, 0.0], [1, 0, 0, 0], caps=[1.0, 3, 3, 3])
R.check("a room under its floor from the first step is judged from the first step",
        _fb_cold.get("power_cap_breach_causes") == ["idle_fuse"], f"{_fb_cold}")
_fb_tank = _fb_run(None, [1] * 4, caps=[1.0] * 4, tank=[-1.0, 0.3, 2.1234, 0.0])
R.check("a cap that holds the tank under its requirement publishes the hot-water figure and its cause",
        _fb_tank == {"dhw_floor_breach_c": 2.123, "dhw_floor_breach_causes": ["idle_fuse"]}, f"{_fb_tank}")
_fb_kept = _fb_run(None, tank=[0.4] * 4, info={"mode_blocked_dhw": True, "dhw_floor_breach_c": 0.4})
R.check("a figure the solve already published is not written twice", _fb_kept["dhw_floor_breach_c"] == 0.4
        and _fb_kept["dhw_floor_breach_causes"] == ["pump_mode"], f"{_fb_kept}")


def _fb_read(info, kind="space", mode="auto"):
    return _fb.breach_of({"mode": mode, "predictive_info": info}, kind)


R.check(
    "a figure that is absent, or no number, is no breach; the hot-water one is not the room's",
    _fb.breach_of(None, "space") is None and _fb_read(None) is None and _fb_read({}) is None
    and _fb_read({"power_cap_breach_c": "2"}) is None and _fb_read({"power_cap_breach_c": True}) is None
    and _fb_read({"power_cap_breach_c": 2.0}, "dhw") is None
    and _fb_read({"power_cap_breach_c": 2.0}, mode=None) is None
    and _fb_read({"power_cap_breach_c": 2.004}) == {"floor_breach_c": 2.0, "floor_breach_causes": []},
)
_fb_text = [_fb.notice({"floor_breach_c": c, "floor_breach_causes": w}, "space") for c, w in (
    (0.5, ["idle_fuse"]), (0.51, ["idle_fuse"]), (0.51, []), (0.51, ["idle_fuse", "quiet_off"]))]
R.check(
    "a notice needs more than 0.5 K, names one known limit, and names none for none or several",
    _fb_text == [None, "plan_below_comfort_floor_idle_fuse", "plan_below_comfort_floor", "plan_below_comfort_floor"]
    and _fb.notice(None, "dhw") is None, f"{_fb_text}",
)
# Every cause the live solve can hand over has a text in the catalogue, or the notice would show a raw key.
from heatpump_optimizer import payload as _fb_payload  # noqa: E402

_fb_dir = _fb_pathlib.Path(_fb.__file__).parent
_fb_causes = (_fb_payload.REASON_IDLE_FUSE, _fb_payload.REASON_IDLE_SILENT_MODE, _fb_payload.REASON_IDLE_CAPACITY,
              _fb_payload.REASON_PUMP_MODE, _fb.CAUSE_QUIET_OFF)
_fb_want_keys = {k + s for k in _fb.ISSUES.values() for s in ("", *(f"_{c}" for c in _fb_causes))}
_fb_bad = {
    p.name: sorted(_fb_want_keys ^ {k for k in issues if k.startswith("plan_below_")})
    + [k for k in _fb_want_keys & set(issues) if not all(f in issues[k]["description"] for f in ("{name}", "{shortfall}"))]
    for p in (_fb_dir / "strings.json", *sorted((_fb_dir / "translations").glob("*.json")))
    for issues in (_fb_json.loads(p.read_text(encoding="utf-8"))["issues"],)}
R.check("each cause has its notice, with both figures, in strings.json and all six languages",
        len(_fb_bad) == 7 and not any(_fb_bad.values()), f"{_fb_bad}")

# ---------------------------------------------------------------------------
# #4480 (D1-k2-1): a stored record lacking a key its consumer indexes
# ---------------------------------------------------------------------------
R.section("A stored record lacking a key its consumer indexes is skipped by it (#4480, #4482)")
from datetime import date as _ak_date  # noqa: E402
from heatpump_optimizer import price_tiles as _ak_tiles, store_schema as _ak_store  # noqa: E402
from heatpump_optimizer.ledger import stored_reports as _ak_stored_reports  # noqa: E402

# Three tile days, each one fold: the first loses one key per copy.
_ak_days: list = []
for _ak_day in (_ak_date(2026, 2, 7), _ak_date(2026, 2, 8), _ak_date(2026, 2, 9)):
    _ak_days = _ak_tiles.fold(_ak_days, _ak_day, 1.0)
_ak_book: dict = {}
_ak_tiles.restore(_ak_book, {"target_plus_1": {"days": [
    *_ak_days[1:], *({k: v for k, v in _ak_days[0].items() if k != _ak_k} for _ak_k in ("day", "sum", "count"))]}},
    lambda name, part: _ak_store.admitted("ledger", {"price_tiles": {name: part}}))
try:
    _ak_view = _ak_tiles.published(_ak_book, _ak_date(2026, 2, 9))
except (KeyError, TypeError) as _ak_err:
    _ak_view = repr(_ak_err)
R.check(
    "#4480: a tile day row missing its day, sum or count is dropped alone, and the tile still publishes",
    _ak_book.get("target_plus_1", {}).get("days") == _ak_days[1:]
    and isinstance(_ak_view, dict) and _ak_view["target_plus_1"]["horizon_days"] == 2,
    f"{_ak_book!r} -> {_ak_view!r}",
)
_ak_receipt = lambda month, line: {"month": month, "lines": {"spot": line}, "total_kwh": 1.0}  # noqa: E731
try:
    _ak_reports = _ak_stored_reports(
        {"2026-03": _ak_receipt("2026-03", {"kwh": 1.0}), "2026-04": _ak_receipt("2026-04", {}),
         "2026-05": _ak_receipt("2026-05", {"kwh": 1.0, "sek": 2.0})},
        lambda key, part: _ak_store.admitted("ledger", {"month_reports": {key: part}}))
except (KeyError, TypeError) as _ak_err:
    _ak_reports = repr(_ak_err)
R.check(
    "#4480: billed_total skips a stored receipt line without sek, or an empty one; a whole line is billed",
    isinstance(_ak_reports, dict)
    and [(_ak_reports[m]["total_sek"], _ak_reports[m]["basis"]) for m in ("2026-03", "2026-04", "2026-05")]
    == [(0, []), (0, []), (2.0, ["spot"])],
    repr(_ak_reports),
)

# #4482: a map row a clock ahead stamped is dropped by the draw record's load.
from heatpump_optimizer import draw_range as _ak_draw  # noqa: E402
from homeassistant.util import dt as _ak_dt  # noqa: E402

_ak_now = datetime(2026, 3, 15, 12, 0, tzinfo=timezone.utc)
_ak_min = int(_ak_now.timestamp()) // 60
_ak_row = lambda start: (start, 5) + (None,) * 13 + ("hold", "space")  # noqa: E731
_ak_range = _ak_draw.DrawRange()
_ak_range.map.rows.extend(_ak_row(_ak_min + d) for d in (-30, 0, 1, -10))
_ak_data = _ak_range.as_dict()
_ak_kept = [[r[0] - _ak_min for r in _ak_draw.DrawRange.from_dict(_ak_data, *at).map.rows] for at in ((_ak_min,), ())]
R.check(
    "#4482: a draw record's load drops the rows starting after now_min and keeps the rest",
    _ak_kept == [[-30, 0, -10], [-30, 0, 1, -10]],
    repr(_ak_kept),
)


async def _ak_reload():
    hass, entry = FakeHass(), FakeEntry(entry_id="ak_ahead_row", data=dict(_FL_LC_DATA))
    first = Coord(hass, entry)
    await first._async_load_accuracy()
    first._accuracy.draw.idle.append(0.05)  # the tracker writes a draw record only with a sample, idle or ceiling
    first._accuracy.draw.map.rows.extend(_ak_row(_ak_min + d) for d in (-30, 600))
    await first._async_save_accuracy()
    second = Coord(hass, entry)
    await second._async_load_accuracy()
    return [r[0] - _ak_min for r in second._accuracy.draw.map.rows]


_ak_dt.freeze(_ak_now)
try:
    _ak_loaded = asyncio.run(_ak_reload())
finally:
    _ak_dt.freeze(None)
R.check("#4482: the accuracy load drops a map row ahead of the clock", _ak_loaded == [-30], repr(_ak_loaded))


R.section("R12-SEAM-entry-config: every reader of a parsed option agrees with EntryConfig (#4710)")


def _option_readers_disagree():
    """Every reader that hands on a parsed option, driven against ``EntryConfig`` on one stored value.

    The thermal table reads stored numbers raw (``entry_config.stored_repairs`` stores no other kind), so its rows,
    taken from its own source, are driven on numbers only.
    """
    import inspect  # noqa: PLC0415
    import re  # noqa: PLC0415
    from dataclasses import fields  # noqa: PLC0415
    from heatpump_optimizer import away, modbus_prefill, quiet_windows, topology  # noqa: PLC0415
    from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: PLC0415
    c, ec, tp = _FL_C, _FlConfig, ThermalParameters
    declared = {f.name for f in fields(ec) if f.metadata}
    rows = re.findall(r'^ +"(\w+)": "([A-Z0-9_]+)",$', inspect.getsource(tp._tabled_values), re.M)
    readers = [(getattr(c, f"CONF_{k}"), lambda cfg, f=name: tp._tabled_values(cfg)[f]) for name, k in rows]
    tabled = len(readers)
    wood = {c.CONF_WOOD_FURNACE_ENABLED: True}
    readers += [
        (c.CONF_TARGET_TEMP, lambda cfg: tp.from_config(cfg).flow_curve_indoor_target),
        (c.CONF_MIXING_VALVE_TARGET, lambda cfg: tp.from_config(cfg).mixing_valve_target),
        (c.CONF_MIXING_VALVE_TARGET, lambda cfg: topology._slot_extras(c.CONF_MIXING_VALVE_TARGET_ENTITY, cfg)["manual_setpoint"]),
        (c.CONF_BUFFER_MAX_TEMP, lambda cfg: tp.from_config(cfg).buffer_max_temp),
        (c.CONF_MAX_TEMP, lambda cfg: tp.from_config(cfg).comfort_ceiling),
        (c.CONF_HEAT_PUMP_MAX_OUTLET_TEMP, lambda cfg: tp.from_config(cfg).pump_max_outlet_c),
        (c.CONF_WOOD_TANK_VOLUME, lambda cfg: tp.from_config({**cfg, **wood}).wood_tank_volume),
        (c.CONF_WOOD_TANK_VOLUME, lambda cfg: topology.describe_setup({**cfg, **wood})["wood"]["volume_l"]),
        (c.CONF_AWAY_TEMPERATURE, lambda cfg: away.config_from_mapping(cfg).away_temperature),
        (c.CONF_AWAY_DHW_MIN_TEMP, lambda cfg: away.config_from_mapping(cfg).away_dhw_min_temperature),
        (c.CONF_HEAT_PUMP_COP_NOMINAL, lambda cfg: round(
            7.0 / modbus_prefill._plant({"unit_capacity": ("", "7.0", 1.0)}, cfg)[c.CONF_HEAT_PUMP_MAX_POWER], 1)),
    ]
    out = []
    for i, (key, read) in enumerate(readers):
        for value in (3.5, 50) if i < tabled else (None, 0, 0.0, "", "abc", [1], {}, "3.5", 3.5, 50):
            want = getattr(ec.from_mapping({key: value}), key)
            if key == c.CONF_HEAT_PUMP_COP_NOMINAL and read is readers[-1][1]:
                want = round(7.0 / round(7.0 / want, 1), 1)  # through the prefill's own rounding
            try:
                got = read({key: value})
            except Exception as err:  # noqa: BLE001 - a raise is a delivered outcome
                got = repr(err)
            if got != want:
                out.append((key, value, got, want))
    for key, spec in ((c.CONF_QUIET_SILENT_WINDOWS, "quiet_silent_windows_spec"), (c.CONF_QUIET_OFF_WINDOWS, "quiet_off_windows_spec")):
        for value in (None, "", 0, "22:00-06:00"):
            view = quiet_windows.configured_specs({key: value}, lambda _e: None)
            if view[spec] != getattr(ec.from_mapping({key: value}), key):
                out.append((key, value, view))
    undeclared = sorted({key for key, _read in readers} - declared)
    return out, undeclared, len(rows)


_or_wrong, _or_undeclared, _or_rows = _option_readers_disagree()
R.check("every reader of a parsed number reads what EntryConfig reads, a stored zero, None, text and list included (#4710)",
        not _or_wrong and not _or_undeclared and _or_rows >= 40, f"{_or_wrong[:6]} {_or_undeclared} rows={_or_rows}")
R.check("a stored hot water volume of 0 is no tank to the model, never the default tank",
        _pv_topo.ThermalParameters.from_config({_FL_C.CONF_DHW_TANK_VOLUME: 0.0}).dhw_tank_volume == 0.0)
R.check("a stored wood tank volume or nominal COP of 0 is its default, and a volume of 50 l itself (#4710)",
        (_FlConfig.from_mapping({_FL_C.CONF_WOOD_TANK_VOLUME: 0}).wood_tank_volume,
         _FlConfig.from_mapping({_FL_C.CONF_HEAT_PUMP_COP_NOMINAL: 0}).heat_pump_cop_nominal,
         _FlConfig.from_mapping({_FL_C.CONF_WOOD_TANK_VOLUME: 50}).wood_tank_volume)
        == (_FL_C.DEFAULT_WOOD_TANK_VOLUME, _FL_C.DEFAULT_HEAT_PUMP_COP_NOMINAL, 50.0))

R.section("the zone groups' physics: any number of zones on one exact step, and in the diagram (R12-NZONE-PHYSICS)")

import itertools as _nz_it  # noqa: E402
import math as _nz_math  # noqa: E402
from dataclasses import replace as _nz_replace  # noqa: E402
from datetime import UTC as _nz_utc, datetime as _nz_dt, timedelta as _nz_td  # noqa: E402
from unittest import mock as _nz_mock  # noqa: E402

import numpy as np  # noqa: E402

from heatpump_optimizer import const as _nz_const  # noqa: E402
from heatpump_optimizer import diagnosis as _nz_dg  # noqa: E402
from heatpump_optimizer import flow_meter as _nz_fm  # noqa: E402
from heatpump_optimizer import presets as _nz_pre  # noqa: E402
from heatpump_optimizer import process_plant as _nz_pp  # noqa: E402
from heatpump_optimizer import slab_seed as _nz_seed  # noqa: E402
from heatpump_optimizer import thermal_model as _nz_tm  # noqa: E402
from heatpump_optimizer import topology as _nz_topo  # noqa: E402
from heatpump_optimizer import valve_store as _nz_vs  # noqa: E402
from heatpump_optimizer import zone_groups as _nz_zg  # noqa: E402
from heatpump_optimizer import zone_physics as _nz_zp  # noqa: E402
from heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel as _NzM, ThermalParameters as _NzP, ThermalState as _NzS, WeatherSeries as _NzW,
)

_NZ_KS = (1, 2, 3, 4, 8, 9, 16, 32)


def _nz_groups(k_groups, **house):
    """``k_groups`` unlike groups in a row of doorways: every other one has a slab."""
    return tuple(_nz_zg.ZoneGroupSpec(
        f"g{k}", f"g{k}", thermal_mass_kwh_per_k=1.0 + 0.2 * k, ua_share=1.0 + 0.1 * k, emitter_share=1.0 + 0.3 * (k % 3),
        emitter_kind="slab" if k % 2 else "direct", slab_mass_kwh_per_k=2.0 if k % 2 else 0.0,
        slab_transfer_kw_per_k=0.3 if k % 2 else 0.0, area_share=1.0 + 0.05 * k, solar_share=float(k + 1),
        exposure_factor=0.5 if k % 2 else 1.0, adjacency=((f"g{k - 1}", 0.2),) if k else (), **house)
        for k in range(k_groups))


def _zone_step(ops, i, air, slab, emitter_kw, free_kw, outdoor):
    """The groups' air and slab ``[B, K]`` after step ``i``, by ``held_rise`` and ``step_nodes``."""
    rise = _nz_zp.held_rise(ops, np.broadcast_to(free_kw, ops.u_eff.shape), np.full(len(ops.u_eff), outdoor))
    after = _nz_zp.step_nodes(ops.laws[i], np.concatenate([air, slab[:, ops.slabs], emitter_kw], axis=1).T, rise[i]).T
    new_slab = slab.copy()
    new_slab[:, ops.slabs] = after[:, air.shape[1]:]
    return after[:, :air.shape[1]], new_slab


def _nz_step_gap(joined):
    """What 32 rooms of 10 Wh/K gain that no heat explains, kWh, at worst over 64 random steps: 5 kW/K between
    each room and those ``joined(k)`` names, every other room on a slab. The loss is taken over the step: the air inside
    it is the same step made shorter, summed by Gauss-Legendre over spans that double from under the fastest rate."""
    zones = _nz_zg.zone_arrays(tuple(_nz_zg.ZoneGroupSpec(
        f"r{k}", f"r{k}", thermal_mass_kwh_per_k=0.01, emitter_kind="slab" if k % 2 else "direct",
        slab_mass_kwh_per_k=0.02 if k % 2 else 0.0, slab_transfer_kw_per_k=0.5 if k % 2 else 0.0,
        adjacency=tuple((f"r{j}", 5.0) for j in joined(k))) for k in range(32)))
    loss = np.full((1, 32), 0.005)
    rng = np.random.default_rng(3)
    air, slab, q = (rng.uniform(low, high, (64, 32)) for low, high in ((10.0, 30.0), (15.0, 40.0), (0.0, 0.4)))
    free = rng.uniform(0.0, 0.1, 32)
    air1, slab1 = _zone_step(_nz_zp.build_step_operators(zones, loss, 0.25), 0, air, slab, q, free, -10.0)
    gained = (zones.c_air * (air1 - air)).sum(axis=1) + (zones.c_slab * (slab1 - slab)).sum(axis=1)
    points, weights = np.polynomial.legendre.leggauss(10)
    lost, spans = 0.0, [0.0, *(0.25 * 0.5 ** np.arange(14, -1, -1))]
    for start, end in _nz_it.pairwise(spans):
        for point, weight in zip(points, weights):
            inside = _nz_zp.build_step_operators(zones, loss, start + (end - start) * (point + 1.0) / 2.0)
            lost += weight * (end - start) / 2.0 * loss[0] * (_zone_step(inside, 0, air, slab, q, free, -10.0)[0] + 10.0)
    return float(np.abs(gained - (0.25 * (q + free) - lost).sum(axis=1)).max())


def _nz_weather(n, **more):
    rng = np.random.default_rng(12)
    return _NzW(
        outdoor_temps=np.linspace(-6.0, 4.0, n), wind_speeds=rng.uniform(0.0, 8.0, n),
        precipitation=rng.uniform(0.0, 1.5, n), solar_radiation=rng.uniform(0.0, 300.0, n), **more)


# The stiff house: 32 rooms of 10 Wh/K, each joined to every other at 5 kW/K.
_nz_stiff = tuple(_nz_zg.ZoneGroupSpec(
    f"r{k}", f"r{k}", thermal_mass_kwh_per_k=0.01, emitter_kind="slab" if k % 2 else "direct",
    slab_mass_kwh_per_k=0.02 if k % 2 else 0.0, slab_transfer_kw_per_k=0.5 if k % 2 else 0.0,
    adjacency=tuple((f"r{j}", 5.0) for j in range(k))) for k in range(32))
_nz_z = _nz_zg.zone_arrays(_nz_stiff)
_nz_u = np.full((1, 32), 0.005)
_nz_rng = np.random.default_rng(3)
_nz_air, _nz_slab = _nz_rng.uniform(10.0, 30.0, (64, 32)), _nz_rng.uniform(15.0, 40.0, (64, 32))
_nz_q, _nz_free = _nz_rng.uniform(0.0, 0.4, (64, 32)), _nz_rng.uniform(0.0, 0.1, 32)
with np.errstate(all="raise", under="ignore"):  # what decays past the smallest float is 0
    _nz_ops = _nz_zp.build_step_operators(_nz_z, _nz_u, 0.25)
    _nz_air1, _nz_slab1 = _zone_step(_nz_ops, 0, _nz_air, _nz_slab, _nz_q, _nz_free, -10.0)
    _nz_rest, _nz_rest_slab = _zone_step(_nz_ops, 0, _nz_air, _nz_slab, 0.0 * _nz_q, 0.0 * _nz_free, -10.0)
_nz_phi, _nz_gain = _nz_ops.phi[0], _nz_ops.gain[0]
_nz_still = _nz_phi.sum(axis=1) + _nz_gain[:, :32] @ _nz_u[0]
R.check("32 rooms of 10 Wh/K joined at 5 kW/K: no coefficient of the step is negative, heat raises one node by another as it "
        "does the other by the one, and a house at the outdoor temperature stays there",
        _nz_phi.min() >= 0.0 and _nz_gain.min() >= 0.0 and np.allclose(_nz_gain, _nz_gain.T, rtol=0.0, atol=1e-12)
        and _nz_phi.shape == (48, 48) and np.abs(_nz_still - 1.0).max() < 1e-10,
        f"{_nz_phi.min()} {_nz_gain.min()} {np.abs(_nz_still - 1.0).max()}")
_nz_low = np.minimum(np.minimum(_nz_air.min(axis=1), np.where(_nz_z.is_slab, _nz_slab, 99.0).min(axis=1)), -10.0)
_nz_high = np.maximum(_nz_air.max(axis=1), np.where(_nz_z.is_slab, _nz_slab, -99.0).max(axis=1))
R.check("without heat no air and no slab leaves the envelope of the stores and the outdoor air",
        np.all(_nz_rest.min(axis=1) >= _nz_low) and np.all(_nz_rest.max(axis=1) <= _nz_high)
        and np.all(np.where(_nz_z.is_slab, _nz_rest_slab, 0.0).max(axis=1) <= _nz_high))
_nz_euler = _nz_air + 0.25 / _nz_z.c_air * (
    _nz_air @ _nz_z.conductance - _nz_air * _nz_z.conductance.sum(axis=1)
    + _nz_z.k_slab * (_nz_slab - _nz_air) - _nz_u[0] * (_nz_air + 10.0))
R.check("the control: one explicit step of the same house leaves that envelope by thousands of kelvin",
        float((_nz_euler.max(axis=1) - _nz_high).max()) > 1000.0, f"{(_nz_euler.max(axis=1) - _nz_high).max()}")
_nz_gaps = _nz_step_gap(lambda k: range(k - 1, k) if k else ()), _nz_step_gap(range)
R.check("the stores gain exactly the heat in less the loss: under 1e-12 kWh for 32 rooms in a row, and under 1e-10 with "
        "every room joined to every other, where the step's matrix is worse conditioned",
        _nz_gaps[0] < 1e-12 and _nz_gaps[1] < 1e-10, f"{_nz_gaps}")
R.check("a group without a slab keeps its slab's place unmoved",
        np.array_equal(_nz_slab1[:, ~_nz_z.is_slab], _nz_slab[:, ~_nz_z.is_slab]))


# A room of 50 Wh/K behind 0.5 kW/K of emitter, its valve at 45 °C over a full tank.
def _nz_small_room(substeps=None):
    p = _NzP(mixing_valve_mode="manual", buffer_tank_volume=5000.0, max_electrical_power=0.5, cop_nominal=3.0,
              emitter_design_delta_t=3.0, internal_gains=0.0, heat_loss_coefficient=0.01, zone_groups=_nz_groups(1))
    p.zone_groups = (_nz_zg.ZoneGroupSpec("r", "r", thermal_mass_kwh_per_k=0.05),)  # under the parameters' own floor
    real = _nz_zp.nzone_substeps
    with _nz_mock.patch.object(_nz_zp, "nzone_flow_set", lambda *_a: [45.0] * 8), \
            _nz_mock.patch.object(_nz_zp, "nzone_substeps", real if substeps is None else lambda *_a: substeps):
        run = _nz_zp.simulate_nzone(
            _NzM(p), _NzS(room_temperature=20.0, buffer_tank_temperature=60.0), lambda _i, tank, _rows: 0.0 * tank,
            _NzW(outdoor_temps=np.full(8, 20.0)), (1, 8), 0.25)
    return run.air[0, 0]


_nz_small, _nz_over = _nz_small_room(), _nz_small_room(1)
R.check("a 50 Wh/K room behind 0.5 kW/K climbs to its 45 °C flow and never past it; taken in one sub-step it passes 60 °C",
        np.all(np.diff(_nz_small) >= -1e-9) and 40.0 < _nz_small.max() <= 45.0 and _nz_over.max() > 60.0,
        f"{_nz_small.max()} {_nz_over.max()}")

# What a circuit heats and what water it draws are two answers: all four pairs.
_nz_got = {}
for _nz_kind, _nz_by in _nz_it.product(("direct", "slab"), (False, True)):
    _nz_p = _NzP(mixing_valve_mode="manual", zone_groups=(_nz_zg.ZoneGroupSpec(
        "a", "a", emitter_kind=_nz_kind, bypasses_valve=_nz_by, slab_mass_kwh_per_k=2.0 * (_nz_kind == "slab"),
        slab_transfer_kw_per_k=0.3 * (_nz_kind == "slab")),))
    _nz_node = _nz_zg.zone_arrays(_nz_p.zone_groups).node(np.array([[20.0]]), np.array([[24.0]]))
    _nz_kw = _zone_delivery(
        _nz_p, _nz_node, (np.array([50.0]), None), 30.0, np.array([99.0]), 0.0, 0.25, None).stores[0, 0]
    _nz_got[_nz_kind, _nz_by] = _nz_kw / _nz_vs.valve_ua(_nz_p)
R.check("a circuit heats its slab or its air by its emitter, and draws at the curve or at the tank by its bypass",
        all(abs(_nz_got[k] - v) < 1e-9 for k, v in {
            ("direct", False): 10.0, ("direct", True): 30.0, ("slab", False): 6.0, ("slab", True): 26.0}.items()),
        f"{_nz_got}")


# The supported setups (D12): zones x valve x wood tank x second source x room heat x combi draw.
def _nz_plant(k_groups, valve, wood, bypass=False, **more):
    groups = _nz_groups(k_groups)
    if bypass:
        groups = (*groups[:-1], _nz_replace(groups[-1], bypasses_valve=True))
    joined = {"tank_coupling": "joined", "pump_inlet": "joining_pipe"} if wood == "joined" else {}
    return _NzM(_NzP(mixing_valve_mode=valve, cop_flow_carnot=valve != "none", wood_tank_configured=wood is not None,
                       zone_groups=groups, **{**joined, **more}))




_nz_bad, _nz_cells = [], 0
for _nz_k, (_nz_valve, _nz_wood, _nz_by), _nz_lift, _nz_room in _nz_it.product(
        _NZ_KS, (("none", None, False), ("none", "separate", False), ("manual", None, False), ("smart_write", None, True),
                 ("manual", "separate", False), ("manual", "joined", False)), (False, True), (False, True)):
    _nz_m = _nz_plant(_nz_k, _nz_valve, _nz_wood, _nz_by)
    _nz_n = 6
    _nz_w = _nz_weather(
        _nz_n, external_heat_kw=np.full(_nz_n, 1.5 if _nz_wood else 0.0),
        room_heat_kw=np.tile([0.2, 0.1], (_nz_n, 1)) if _nz_room else None,
        second_source=_nz_vs.SecondSource(
            capacity_kw=np.array([0.0, 3.0, 3.0, 0.0, 1.0, 9.0]), design_spread_k=5.0) if _nz_lift else None)
    _nz_start = _NzS(wood_tank_temperature=55.0 if _nz_wood else None)
    _nz_pw = np.random.default_rng(5).uniform(0.0, 3.0, (9, _nz_n))
    _nz_b = _nz_m.simulate_trajectory_batch(_nz_start, _nz_pw, _nz_w)
    _nz_t = _nz_m.simulate_trajectory(_nz_start, _nz_pw[4], _nz_w)
    _nz_st = _nz_start
    for _nz_i in range(_nz_n):
        _nz_st = _nz_m.simulate_step(
            _nz_st, _nz_pw[4, _nz_i], _nz_w.outdoor_temps[_nz_i], _nz_w.wind_speeds[_nz_i], _nz_w.precipitation[_nz_i],
            _nz_w.solar_radiation[_nz_i], external_heat_kw=float(_nz_w.external_heat_kw[_nz_i]),
            source=None if _nz_w.second_source is None else _nz_w.second_source.at(_nz_i),
            room_heat_kw=(0.2, 0.1) if _nz_room else None)
    _nz_cells += 1
    if not (np.array_equal(_nz_b["zone_air"][4, :, -1], _nz_st.zone_temperatures)
            and np.array_equal(_nz_b["zone_slab"][4, :, -1], _nz_st.zone_slab_temperatures)
            and _nz_b["buffer"][4, -1] == _nz_st.buffer_tank_temperature == _nz_t[4][-1]
            and np.array_equal(_nz_b["room"][4], _nz_t[0]) and _nz_t[0][-1] == _nz_st.room_temperature
            and np.array_equal(_nz_b["refused"][4], _nz_t[5]) and np.all(np.isfinite(_nz_b["zone_air"]))):
        _nz_bad.append((_nz_k, _nz_valve, _nz_wood, _nz_by, _nz_lift, _nz_room))
R.check(f"each of the {len(_NZ_KS) * 24} setups: a schedule alone, stepped or run whole, is its row of a batch of nine, bit for bit",
        not _nz_bad and _nz_cells == len(_NZ_KS) * 24, f"{_nz_cells} {_nz_bad[:5]}")


def _nz_step_apart(params):
    """The largest difference, K, between a house stepped 24 times and the same schedule run whole: air, floors and slab."""
    model, state, w = _NzM(params), _NzS(), _nz_weather(24)
    pw = np.random.default_rng(5).uniform(0.0, 3.0, 24)
    whole, apart = model.simulate_trajectory(state, pw, w), 0.0
    for i in range(24):
        state = model.simulate_step(
            state, pw[i], w.outdoor_temps[i], w.wind_speeds[i], w.precipitation[i], w.solar_radiation[i])
        apart = max(apart, *(abs(float(track[i + 1]) - got) for track, got in zip(whole, (
            state.room_temperature, state.slab_temperature, state.upper_floor_temperature, state.lower_floor_temperature))))
    return apart


# Two slabs whose masses and floor areas rank the other way round: the house's slab is the heat they hold.
_nz_unlike = tuple(_nz_zg.ZoneGroupSpec(
    name, name, thermal_mass_kwh_per_k=3.0, emitter_kind="slab", slab_mass_kwh_per_k=mass, slab_transfer_kw_per_k=0.4,
    area_share=area, emitter_share=area) for name, mass, area in (("a", 8.0, 1.0), ("b", 1.0, 3.0)))
_nz_apart_k = {f"{house}, valve {valve}": _nz_step_apart(_NzP(mixing_valve_mode=valve, **more)) for valve in ("none", "manual")
               for house, more in (("one zone", {}), ("two floors", {"two_zone_enabled": True}), ("two unlike slabs", {"zone_groups": _nz_unlike}))}
R.check("a house stepped is the same house run whole to the last bit, its slab temperature too, which weighs the slabs by mass",
        set(_nz_apart_k.values()) == {0.0}, f"{_nz_apart_k}")
_nz_kept = {k: _nz_plant(4, *k).params for k in (("manual", "separate"), ("manual", None), ("none", "separate"), ("manual", "separate", True))}
R.check("groups lay the plant out: two tanks behind a valve, one without a wood tank, none without a valve, and a group around "
        "the valve keeps the wood tank from being its own store",
        [p.topology_layout for p in _nz_kept.values()] == [
            _nz_const.TOPOLOGY_TWO_TANK_4WAY, _nz_const.TOPOLOGY_SINGLE_TANK_VALVE, _nz_const.TOPOLOGY_NO_VALVE,
            _nz_const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB] and not _nz_plant(1, "manual", "separate").params.two_tank_modelled)

# One short step (one sub-step) of four groups on two tanks, every flow checked against its own law.
_nz_two = _nz_plant(4, "manual", "joined", buffer_tank_volume=300.0, wood_tank_volume=500.0)
_nz_p2, _nz_z2 = _nz_two.params, _nz_zg.zone_arrays(_nz_two.params.zone_groups)
_nz_h = 0.02
_nz_s2 = _NzS(room_temperature=20.0, slab_temperature=23.0, buffer_tank_temperature=34.0, wood_tank_temperature=31.0)
_nz_w2 = _NzW(outdoor_temps=np.array([-5.0]), external_heat_kw=np.array([2.0]))
_nz_r2 = _nz_zp.simulate_nzone(_nz_two, _nz_s2, lambda _i, tank, _rows: 6.0 + 0.0 * tank, _nz_w2, (1, 1), _nz_h)
_nz_curve = _nz_vs.nzone_flow_set(_nz_p2, _nz_zg.zone_loss(_nz_two, [0.0], [0.0]), [-5.0], None)[0]
_nz_caps = (_nz_vs.buffer_capacity(_nz_p2), _nz_p2.wood_tank_thermal_mass)
_nz_flux = _nz_vs.two_tank_coupling_kw(_nz_p2, 6.0, 34.0, 31.0, _nz_caps, _nz_h)
_nz_draw, _nz_wood_kw = float(_nz_r2.emitted[0, 0]), float(_nz_r2.wood_draw[0, 0])
_nz_dbuf = _nz_caps[0] * float(_nz_r2.buffer[0, 1] - 34.0) / _nz_h
_nz_dwood = _nz_caps[1] * float(_nz_r2.wood[0, 1] - 31.0) / _nz_h
R.check("four groups on two joined tanks: the wood tank gives wood_share of the draw above the coldest circuit, the pump's "
        "flow carries the coupling flux across, and each tank's change is its flows",
        _nz_flux > 0.0 and _nz_draw > 0.0
        and abs(_nz_wood_kw - float(_nz_vs.wood_share(np.array([31.0]), np.array([34.0]), _nz_curve, np.array([20.0]))[0]) * _nz_draw) < 1e-9 and _nz_wood_kw > 0.0
        and abs(_nz_dbuf - (6.0 - (_nz_draw - _nz_wood_kw) - _nz_vs.buffer_loss_kw(_nz_p2, 34.0) - _nz_flux)) < 1e-8
        and abs(_nz_dwood - (2.0 + _nz_flux - _nz_wood_kw - float(_nz_r2.wood_loss[0, 0]))) < 1e-8,
        f"{_nz_flux} {_nz_draw} {_nz_wood_kw} {_nz_dbuf} {_nz_dwood}")
_nz_empty = _zone_delivery(
    _nz_p2, np.full((1, 4), 20.0), (np.array([24.0]), np.array([24.0])), 40.0, np.array([0.0]), 0.0, 24.0, None)
_nz_asked = _zone_delivery(
    _nz_p2, np.full((1, 4), 20.0), (np.array([24.0]), np.array([24.0])), 40.0, np.array([0.0]), 0.0, 0.01, None)
_nz_held = sum(_nz_caps) * 4.0 / 24.0
R.check("over a day two 24 °C tanks give no more than they hold above the zones, shared as the circuits asked",
        0.0 < float(_nz_empty.stores.sum()) <= _nz_held < float(_nz_asked.stores.sum())
        and np.allclose(_nz_empty.stores / _nz_empty.stores.sum(), _nz_asked.stores / _nz_asked.stores.sum(), atol=1e-12),
        f"{_nz_empty.stores.sum()} {_nz_held} {_nz_asked.stores.sum()}")
_nz_flat = _zone_delivery(
    _nz_p2, np.full((1, 4), 20.0), (np.array([20.0]), np.array([20.0])), 40.0, np.array([-1.0]), 0.0, 0.25, None)
R.check("stores at the zones' own temperature give nothing", not _nz_flat.stores.any())
_nz_hot = _nz_zp.simulate_nzone(
    _nz_two, _nz_replace(_nz_s2, wood_tank_temperature=_nz_const.WOOD_TANK_MAX_TEMP, buffer_tank_temperature=_nz_p2.buffer_max_temp),
    lambda _i, tank, _rows: 30.0 + 0.0 * tank, _NzW(outdoor_temps=np.array([15.0]), external_heat_kw=np.array([9.0])),
    (1, 1), _nz_h)
R.check("a full tank takes no more: each stands at its ceiling and books what it refused",
        _nz_hot.buffer[0, 1] == _nz_p2.buffer_max_temp and _nz_hot.wood[0, 1] == _nz_const.WOOD_TANK_MAX_TEMP
        and _nz_hot.refused[0, 0] > 20.0 and _nz_hot.wood_refused[0, 0] > 5.0, f"{_nz_hot.refused} {_nz_hot.wood_refused}")
_nz_above = _nz_zp.simulate_nzone(
    _nz_two, _nz_replace(_nz_s2, buffer_tank_temperature=_nz_p2.buffer_max_temp + 10.0), lambda _i, tank, _rows: 0.0 * tank, _nz_w2,
    (1, 1), _nz_h)
R.check("a tank read above its ceiling cools at its own rate, never down to the ceiling at once",
        _nz_p2.buffer_max_temp + 5.0 < _nz_above.buffer[0, 1] < _nz_p2.buffer_max_temp + 10.0 and not _nz_above.refused.any())

# A tank above the pump's own outlet takes none of its heat but the part that crosses to the joined
# wood tank: that part is not the buffer's to refuse, and is counted out of it once.
_nz_over_m = _NzM(_nz_replace(_nz_p2, pump_max_outlet_c=45.0, zone_groups=_nz_p2.zone_groups))
_nz_over_s = _nz_replace(_nz_s2, buffer_tank_temperature=50.0, wood_tank_temperature=44.0)
_nz_over_r = _nz_zp.simulate_nzone(_nz_over_m, _nz_over_s, lambda _i, tank, _rows: 6.0 + 0.0 * tank, _nz_w2, (1, 1), _nz_h)
_nz_cross = _nz_vs.two_tank_coupling_kw(_nz_over_m.params, 6.0, 50.0, 44.0, _nz_caps, _nz_h)
_nz_gone = float(_nz_over_r.emitted[0, 0] - _nz_over_r.wood_draw[0, 0]) + _nz_vs.buffer_loss_kw(_nz_over_m.params, 50.0)
R.check("a buffer above the pump's outlet refuses the pump's heat less the coupling flux, and cools by its draw and loss alone",
        _nz_cross > 0.1 and abs(_nz_over_r.refused[0, 0] - (6.0 - _nz_cross)) < 1e-9
        and abs(_nz_caps[0] * float(50.0 - _nz_over_r.buffer[0, 1]) / _nz_h - _nz_gone) < 1e-8,
        f"{_nz_over_r.refused} {_nz_cross} {_nz_gone}")
_nz_burn = _nz_zp.simulate_nzone(_nz_two, _nz_s2, lambda _i, tank, _rows: 0.0 * tank, _NzW(
    outdoor_temps=np.array([15.0]), external_heat_kw=np.array([20.0])), (1, 1), _nz_h)
R.check("a wood fire under the tank's ceiling warms it by all the heat it does not give away",
        _nz_burn.wood[0, 1] > 31.5 and not _nz_burn.wood_refused.any(), f"{_nz_burn.wood}")

# What sub-steps count: the explicit draw and the joined tanks' flow, never the air or the slabs.
_nz_ua = _nz_vs.valve_ua(_nz_p2)
_nz_g = (_nz_vs.coupling_phi(_nz_p2, *_nz_caps) * _nz_p2.max_electrical_power * _nz_p2.cop_nominal_floored
         / _nz_vs.COUPLING_SPREAD_PRIOR_K)
_nz_rate = _nz_ua / min(_nz_caps) + _nz_g * (1.0 / _nz_caps[0] + 1.0 / _nz_caps[1])
_nz_apart = _nz_replace(_nz_p2, tank_coupling=None, zone_groups=_nz_p2.zone_groups)
R.check("the sub-steps are the tanks' draw plus the joined tanks' g x (1/C_buf + 1/C_wood), over the step",
        [_nz_zp.nzone_substeps(_nz_p2, _nz_z2, h, True) for h in (0.25, 4.0)]
        == [_nz_math.ceil(_nz_rate * h) for h in (0.25, 4.0)]
        and _nz_zp.nzone_substeps(_nz_apart, _nz_z2, 4.0, True) == _nz_math.ceil(_nz_ua / min(_nz_caps) * 4.0)
        < _nz_math.ceil(_nz_rate * 4.0), f"{_nz_rate}")
R.check("without a valve one step serves any house, however stiff; behind one a light room's own circuit counts",
        _nz_zp.nzone_substeps(_NzP(zone_groups=_nz_stiff), _nz_z, 0.25, False) == 1
        and _nz_zp.nzone_substeps(_NzP(zone_groups=_nz_stiff, mixing_valve_mode="manual", buffer_tank_volume=5000.0),
                                  _nz_z, 0.25, False)
        == _nz_math.ceil((_nz_vs.valve_ua(_NzP()) / 32 + _NzP().heat_loss_coefficient / 32 + 31 * 5.0) / 0.01 * 0.25))

# A lost wood probe folds the wood heat into the one tank, as a house without one takes it.
_nz_lost, _nz_never = (
    _nz_plant(4, "manual", w).simulate_trajectory(
        _NzS(), np.full(8, 1.0), _NzW(outdoor_temps=np.zeros(8), external_heat_kw=np.full(8, 2.0)))
    for w in ("separate", None))
R.check("two tanks whose wood probe is lost step as the single tank does, its free heat included",
        np.array_equal(_nz_lost[0], _nz_never[0]) and np.array_equal(_nz_lost[4], _nz_never[4]) and _nz_lost[6] is None)

# The older laws are the general ones' one- and two-zone cases.
_nz_house = {"mixing_valve_mode": "manual", "internal_gains": 0.4, "buffer_tank_volume": 500.0}
_nz_law = []
for _nz_two_zone in (False, True):
    _nz_old = _NzM(_NzP(two_zone_enabled=_nz_two_zone, **_nz_house))
    _nz_new = _NzM(_nz_replace(_nz_old.params, zone_groups=_nz_zg.legacy_zone_groups(_nz_old.params)))
    _nz_rk = ((0.3, 0.2), np.array([[0.3, 0.2]])) if _nz_two_zone else ((0.3, 0.2), np.array([[0.5]]))
    _nz_ul = _nz_zg.zone_loss(_nz_old, [4.0], [1.0])
    # A single zone's group is as exposed as the house; the lower floor half.
    _nz_law += [
        np.allclose(_nz_zg.zone_loss(_nz_new, [4.0], [1.0]), _nz_ul, atol=1e-12),
        abs(_nz_vs.nzone_flow_set(_nz_new.params, _nz_ul, [-5.0], [21.5], _nz_rk[1])[0]
            - _nz_vs.nzone_flow_set(_nz_old.params, _nz_ul, [-5.0], [21.5], _nz_rk[1])[0])
        < 1e-9,
        abs(_nz_old.flow_target_for_indoor(21.0, -3.0) - _nz_new.flow_target_for_indoor(21.0, -3.0)) < 1e-9,
        abs(_nz_old.params.house_heat_loss_base - _nz_new.params.house_heat_loss_base) < 1e-12,
        abs(_nz_old.params.envelope_thermal_mass - _nz_new.params.envelope_thermal_mass) < 1e-12,
        abs(_nz_vs.valve_top_draw(_nz_old, _NzS(), -5.0, 2.0, 0.0)
            - _nz_vs.valve_top_draw(_nz_new, _NzS(), -5.0, 2.0, 0.0)) < 1e-9]
_nz_eq = [_nz_vs.valve_top_equilibrium(m, _NzS(), -5.0, 2.0, 0.0, 100.0) for m in (_nz_old, _nz_new)]
R.check("on the groups of a one-zone and of a two-floor house the losses, the valve's curve, its top draw and the house's "
        "totals are the older laws'", all(_nz_law), f"{_nz_law}")
R.check("the two floors settle at the valve's top where the older solve puts them, and the zones with them",
        abs(_nz_eq[0].upper_floor_temperature - _nz_eq[1].upper_floor_temperature) < 1e-9
        and abs(_nz_eq[0].slab_temperature - _nz_eq[1].slab_temperature) < 1e-9
        and abs(_nz_eq[1].zone_temperatures[1] - _nz_eq[0].lower_floor_temperature) < 1e-9
        and _nz_vs.valve_top_equilibrium(_nz_new, _NzS(), 45.0, 0.0, 0.0, 900.0) is None)


def _nz_apart_by(dt, valve, floors=True, **house):
    """The largest room difference, K, over a day between the house's own step, on two floors or as one zone, and its step as groups."""
    old = _NzM(_NzP(two_zone_enabled=floors, mixing_valve_mode=valve, buffer_tank_volume=500.0, **house))
    new = _NzM(_nz_replace(old.params, zone_groups=_nz_zg.legacy_zone_groups(old.params)))
    n = round(24.0 / dt)
    weather = _NzW(outdoor_temps=np.full(n, -3.0), solar_radiation=np.full(n, 80.0))
    a, b = (m.simulate_trajectory(_NzS(), np.full(n, 1.2), weather, dt_hours=dt)[0] for m in (old, new))
    return float(np.abs(a - b).max())


# 4 kW at COP 2 over 8 K is 1 kW/K: a circuit's share of it is one float, whichever factor is multiplied first.
_nz_unit = {"max_electrical_power": 4.0, "cop_nominal": 2.0, "emitter_design_delta_t": 8.0}
_nz_conv = {v: (_nz_apart_by(0.25, v, **_nz_unit), _nz_apart_by(0.025, v, **_nz_unit)) for v in ("none", "manual")}
R.check("two floors run as two groups match the single engine identically",
        all(c == 0.0 and f == 0.0 for c, f in _nz_conv.values()), f"{_nz_conv}")
_nz_light_one = {"room_thermal_mass": 1.5, "slab_thermal_mass": 1.0, "slab_heat_transfer": 0.6, "heat_loss_coefficient": 0.15}
_nz_conv1 = {(name, v): (_nz_apart_by(0.25, v, False, **house), _nz_apart_by(0.025, v, False, **house))
             for name, house in (("the default house", {}), ("a light one", _nz_light_one)) for v in ("none", "manual")}
R.check("one zone run as one group matches the single engine identically",
        all(c == 0.0 and f == 0.0 for c, f in _nz_conv1.values()), f"{_nz_conv1}")

# Heat a circuit cannot pass at the hottest flow is refused, circuit by circuit.
_nz_free_m = _nz_plant(3, "none", None, max_electrical_power=4.0)
_nz_lim = _nz_vs.direct_limits(_nz_free_m.params, 0.25)
_nz_warm = _nz_replace(_NzS(), zone_temperatures=(_nz_lim[1] - 0.5, 20.0, 20.0), zone_slab_temperatures=(20.0, 22.0, 20.0))
_nz_push = _nz_zp.simulate_nzone(
    _nz_free_m, _nz_warm, lambda _i, tank, _rows: 8.0 + 0.0 * tank, _NzW(outdoor_temps=np.array([0.0])), (1, 1), 0.25,
    limits=_nz_lim)
_nz_metered = _nz_zp.simulate_nzone(
    _nz_free_m, _nz_warm, lambda _i, tank, _rows: 8.0 + 0.0 * tank, _NzW(outdoor_temps=np.array([0.0])), (1, 1), 0.25)
_nz_e = _nz_zg.zone_arrays(_nz_free_m.params.zone_groups).emitter_share
_nz_expect = _nz_vs.direct_excess_kw(8.0 * _nz_e[0], _nz_lim[1] - 0.5, _nz_e[0] * _nz_lim[0], _nz_lim[1], 1.0, 0.25)
R.check("without a valve the one group half a kelvin under the hottest flow refuses its own excess and no other does; "
        "heat a meter read is refused nowhere",
        _nz_expect > 0.5 and abs(_nz_push.refused[0, 0] - _nz_expect) < 1e-12 and not _nz_metered.refused.any()
        and _nz_push.air[0, 0, 1] < _nz_metered.air[0, 0, 1], f"{_nz_push.refused} {_nz_expect}")

# The house circuit's meter, the learned ratios and gains, and a state for another number of groups.
_nz_meter_m = _nz_plant(3, "manual", None, buffer_tank_volume=500.0)
_nz_meter_m.simulate_step(_NzS(buffer_tank_temperature=45.0), 1.0, -5.0, house_heat_kw=1.7)
R.check("a metered house circuit is what three groups' emitters get",
        abs(_nz_meter_m._step_emitter_kwh / 0.25 - 1.7) < 1e-3 and _nz_meter_m._step_house.passes > 1,
        f"{_nz_meter_m._step_emitter_kwh / 0.25}")
_nz_ratio = _nz_replace(_nz_plant(3, "none", None).params, zone_loss_ratios=(1.0, 2.0, 1.0))
_nz_even = _nz_plant(3, "none", None).params
R.check("a learned ratio moves its own group's loss alone; ratios for another number of groups are none",
        _nz_ratio.zone_heat_losses[1] == 2.0 * _nz_even.zone_heat_losses[1]
        and _nz_ratio.zone_heat_losses[::2] == _nz_even.zone_heat_losses[::2]
        and abs(sum(_nz_even.zone_heat_losses) - _nz_even.heat_loss_coefficient) < 1e-12
        and _nz_replace(_nz_even, zone_loss_ratios=(2.0,)).zone_loss_ratios == (1.0, 1.0, 1.0))
_nz_floor = _NzP(zone_groups=(_nz_zg.ZoneGroupSpec("a", "a", thermal_mass_kwh_per_k=1e-6),
                               _nz_zg.ZoneGroupSpec("b", "b", emitter_kind="slab", slab_mass_kwh_per_k=1e-6,
                                                    slab_transfer_kw_per_k=0.1))).zone_groups
R.check("a group's masses take the floor every other mass takes, and a direct group no slab",
        (_nz_floor[0].thermal_mass_kwh_per_k, _nz_floor[0].slab_mass_kwh_per_k, _nz_floor[1].slab_mass_kwh_per_k)
        == (_nz_tm.THERMAL_MASS_FLOOR, 0.0, _nz_tm.THERMAL_MASS_FLOOR))
_nz_read = _nz_zg.zone_temperatures(_nz_even, _NzS(room_temperature=19.0, slab_temperature=25.0, zone_temperatures=(1.0,)))
R.check("a state whose zones are another number of groups opens every group at the house's room and slab",
        _nz_read[0].tolist() == [19.0] * 3 and _nz_read[1].tolist() == [25.0] * 3)
_nz_rooms = [
    _nz_plant(k, "none", None).simulate_step(
        _NzS(), 0.0, 20.0, room_heat_kw=kw).zone_temperatures for k, kw in ((2, (1.0, 0.0)), (2, (0.0, 0.0)), (3, (1.0, 0.0)), (3, (0.0, 1.0)))]
R.check("a room's own heat warms the floor it names among two groups, and is shared by area among any other number",
        _nz_rooms[0][0] - _nz_rooms[1][0] > 3.0 * (_nz_rooms[0][1] - _nz_rooms[1][1]) > 0.0 and _nz_rooms[2] == _nz_rooms[3])
_nz_step = _nz_plant(3, "none", None).simulate_step(_NzS(), 1.0, 0.0)
_nz_area = _nz_zg.zone_arrays(_nz_even.zone_groups).area_share
R.check("the house's own readings follow its groups: the room by area, the floors the first two, the slab the slabs'",
        abs(_nz_step.room_temperature - float(_nz_area @ np.array(_nz_step.zone_temperatures))) < 1e-12
        and (_nz_step.upper_floor_temperature, _nz_step.lower_floor_temperature) == _nz_step.zone_temperatures[:2]
        and _nz_step.slab_temperature == _nz_step.zone_slab_temperatures[1])

# What the setups above only compare with themselves, against the laws.
_nz_m3 = _nz_plant(3, "manual", None, buffer_tank_volume=500.0)
_nz_z3, _nz_ua3 = _nz_zg.zone_arrays(_nz_m3.params.zone_groups), _nz_vs.valve_ua(_nz_m3.params)
_nz_s3 = _NzS(buffer_tank_temperature=30.0, zone_temperatures=(19.0, 20.0, 21.0), zone_slab_temperatures=(0.0, 24.0, 0.0))
_nz_c3 = _nz_vs.nzone_flow_set(_nz_m3.params, _nz_zg.zone_loss(_nz_m3, [2.0], [0.0]), [-5.0], None)[0]
_nz_top3 = float((_nz_ua3 * _nz_z3.emitter_share * (_nz_c3 - np.array([19.0, 24.0, 21.0]))).sum())
R.check("three groups draw at most each circuit's own conductance over its own zone at the curve",
        abs(_nz_vs.valve_top_draw(_nz_m3, _nz_s3, -5.0, 2.0, 0.0) - _nz_top3) < 1e-9)
_nz_calm = _nz_zg.zone_loss(_nz_m3, [0.0], [0.0])
_nz_by3 = _nz_plant(3, "manual", None, True, buffer_tank_volume=500.0)
R.check("three groups' flow target is their curve in calm air, including where a circuit goes around the valve",
        _nz_m3.flow_target_for_indoor(21.0, -5.0) == _nz_vs.nzone_flow_set(_nz_m3.params, _nz_calm, [-5.0], [21.0])[0]
        and _nz_by3.flow_target_for_indoor(21.0, -5.0) == _nz_vs.nzone_flow_set(
            _nz_by3.params, _nz_zg.zone_loss(_nz_by3, [0.0], [0.0]), [-5.0], [21.0])[0])
_nz_low_cap = _NzM(_nz_replace(_nz_m3.params, buffer_max_temp=26.0))
_nz_capped = _nz_vs.valve_top_equilibrium(_nz_low_cap, _nz_s3, -5.0, 0.0, 0.0, 0.0)
R.check("a tank capped under the curve settles the groups under its cap, colder than the curve would",
        max(_nz_capped.zone_temperatures) < 26.0
        and _nz_capped.room_temperature < _nz_vs.valve_top_equilibrium(_nz_m3, _nz_s3, -5.0, 0.0, 0.0, 0.0).room_temperature)
_nz_still = _NzM(_NzP(mixing_valve_mode="manual", mixing_valve_target=40.0, buffer_max_temp=32.0, internal_gains=0.0, zone_groups=_nz_groups(1)))
_nz_level = [_nz_vs.valve_top_equilibrium(_nz_still, _NzS(), out, 0.0, 0.0, 0.0) for out in (32.0, 31.0)]
R.check("a circuit whose zone settles at the water's own temperature draws nothing: no equilibrium at the valve's top",
        _nz_level[0] is None and _nz_level[1] is not None and 31.0 < _nz_level[1].room_temperature < 32.0, f"{_nz_level}")
# The unfed third group takes all the sun and ends hotter than any flow: the others still draw.
_nz_unfed = tuple(_nz_replace(g, emitter_share=e, solar_share=s, adjacency=()) for g, e, s in zip(_nz_groups(3), (1.0, 1.0, 0.0), (0.0, 0.0, 1.0)))
_nz_sunny = _nz_vs.valve_top_equilibrium(_NzM(_nz_replace(_nz_m3.params, zone_groups=_nz_unfed)), _nz_s3, 0.0, 0.0, 0.0, 900.0)
R.check("a group with no emitter may stand hotter than the flow: only a fed one stops the valve's equilibrium",
        _nz_sunny is not None and _nz_sunny.zone_temperatures[2] > 45.0, f"{_nz_sunny and _nz_sunny.zone_temperatures}")
_nz_src = _nz_vs.SourceStep(50.0, None, 5.0)
_nz_node3 = np.array([[19.0, 24.0, 21.0]])
_nz_split = _zone_delivery(_nz_m3.params, _nz_node3, (np.array([26.0]), None), 34.0, np.array([3.0]), 0.0, 0.25, _nz_src)
_nz_run3 = _nz_zp.simulate_nzone(
    _nz_m3, _nz_replace(_nz_s3, buffer_tank_temperature=22.0), lambda _i, tank, _rows: 0.0 * tank, _NzW(
        outdoor_temps=np.array([-15.0]), second_source=_nz_vs.SecondSource(capacity_kw=np.array([50.0]), design_spread_k=5.0)),
    (1, 1), 0.25)
R.check("a second source tops every group's circuit up to its heat at the curve, store and source together",
        np.allclose((_nz_split.stores + _nz_split.source).T, _nz_ua3 * _nz_z3.emitter_share * (34.0 - _nz_node3), atol=1e-9)
        and _nz_split.source.min() > 0.0 and _nz_run3.source[0, 0] > 0.0, f"{_nz_split} {_nz_run3.source}")
R.check("the groups' losses with the learned ratios are the house's",
        abs(_nz_ratio.house_heat_loss_base - sum(_nz_ratio.zone_heat_losses)) < 1e-12
        and _nz_ratio.house_heat_loss_base > _nz_even.house_heat_loss_base)
_nz_supply = _zone_delivery(
    _nz_p2, np.full((1, 4), 20.0), (np.array([34.0]), np.array([31.0])), 60.0, np.array([99.0]), 9.0, 0.01, None)
R.check("two tanks under the curve supply the hotter one's water",
        abs(float(_nz_supply.stores.sum()) - 14.0 * _nz_ua) < 1e-9, f"{_nz_supply.stores.sum()} {14.0 * _nz_ua}")
_nz_tiny_wood = _nz_plant(4, "manual", "separate", buffer_tank_volume=3000.0, wood_tank_volume=100.0).params
R.check("the lighter of the two tanks sets the draw's sub-steps, the wood tank too",
        _nz_zp.nzone_substeps(_nz_tiny_wood, _nz_z2, 4.0, True) == _nz_math.ceil(_nz_ua / _nz_tiny_wood.wood_tank_thermal_mass * 4.0))
R.check("a learned charging offset is the coupling's spread from half a kelvin up, the prior under it",
        [_nz_vs.coupling_spread_k(k) for k in (0.49, 0.5, 3.0)] == [_nz_vs.COUPLING_SPREAD_PRIOR_K, 0.5, 3.0])
_nz_fed = _nz_never[4][1], _nz_plant(4, "manual", None).simulate_trajectory(
    _NzS(), np.full(8, 1.0), _NzW(outdoor_temps=np.zeros(8)))[4][1]
R.check("free heat reaches the one tank a house without a wood tank of its own has", _nz_fed[0] > _nz_fed[1] + 1.0, f"{_nz_fed}")
# A light room passes less in a step than its emitter could: its excess is what its mass cannot take, and
# a group without an emitter divides nothing by nothing.
_nz_light = _NzM(_NzP(max_electrical_power=12.0, zone_groups=(
    _nz_replace(_nz_groups(1)[0], thermal_mass_kwh_per_k=0.1), _nz_replace(_nz_groups(3)[2], emitter_share=0.0, adjacency=()))))
_nz_ll = _nz_vs.direct_limits(_nz_light.params, 1.0)
with np.errstate(all="raise"):
    _nz_lr = _nz_zp.simulate_nzone(
        _nz_light, _NzS(room_temperature=_nz_ll[1] - 20.0), lambda _i, tank, _rows: 5.0 + 0.0 * tank,
        _NzW(outdoor_temps=np.array([0.0])), (1, 1), 1.0, limits=_nz_ll)
R.check("a room of 0.1 kWh/K twenty kelvin under the hottest flow takes 2 kW over an hour and refuses the rest",
        _nz_ll[0] * 20.0 > 5.0 and abs(_nz_lr.refused[0, 0] - 3.0) < 1e-9, f"{_nz_ll} {_nz_lr.refused}")
with _nz_mock.patch.object(_nz_zp, "build_step_operators", side_effect=_nz_zp.build_step_operators) as _nz_built:
    _nz_m3.simulate_trajectory(_NzS(), np.ones(6), _NzW(outdoor_temps=np.zeros(6)))
R.check("a schedule run alone factors its steps once, as a batch does", _nz_built.call_count == 1)
_nz_bare = _NzM(_NzP(zone_groups=_nz_groups(1)))
with np.errstate(all="raise"):
    _nz_bare_run = _nz_bare.simulate_trajectory(_NzS(slab_temperature=23.5), np.ones(3), _NzW(outdoor_temps=np.zeros(3)))
R.check("a house whose groups have no slab keeps the slab reading it opened with", _nz_bare_run[1].tolist() == [23.5] * 4)

_nz_b3 = _nz_pp._Builder("no_valve", [("buffer_tank", f"zone_g{k}") for k in range(3)])
_nz_b2 = _nz_pp._Builder("no_valve", [("buffer_tank", "upper_zone"), ("buffer_tank", "lower_zone")])
_nz_b1 = _nz_pp._Builder("no_valve", [("buffer_tank", "zone_g0")])
R.check("a room's own source is drawn in the group it names, in the second zone where it names the lower floor, else in the first",
        [_nz_pp._room_host(b, z) for b, z in ((_nz_b3, "g2"), (_nz_b3, "lower"), (_nz_b3, "both"), (_nz_b3, ""), (_nz_b2, "lower"),
                                              (_nz_b2, "upper"), (_nz_b1, "lower"))]
        == ["zone_g2", "zone_g1", "zone_g0", "zone_g0", "lower_zone", "upper_zone", "zone_g0"])

# The groups in the diagram, the slab estimate, the diagnosis and the presets.


def _nz_stored(k_groups, **options):
    return {"zone_groups": _nz_zg.serialize_zone_groups(_nz_groups(k_groups)), **options}


_nz_valved = {"mixing_valve_mode": "manual", "buffer_tank_volume": 500.0}
_nz_none = _nz_topo.describe_setup(_nz_stored(3))
_nz_tank4 = _nz_topo.describe_setup(_nz_stored(3, **_nz_valved, external_heat_enabled=True, wood_tank_top_entity="sensor.w"))
_nz_zones3 = ["zone_g0", "zone_g1", "zone_g2"]
R.check("three groups are drawn as three zones on the feeder's one supply and one return tee, each with its own emitter, "
        "with no floor beside them",
        [e[1] for e in _nz_none["edges"] if e[0] == "buffer_tank"] == _nz_zones3
        and [(q["id"], q["emitter"]) for q in _nz_none["plant"]["parts"] if q["kind"] == "zone"]
        == [("zone_g0", "radiators"), ("zone_g1", "floor"), ("zone_g2", "radiators")]
        and [j["id"] for j in _nz_none["plant"]["junctions"]] == ["j_supply_buffer_tank", "j_return_buffer_tank"]
        and {(q["from_port"], q["to_port"]) for q in _nz_none["plant"]["pipes"] if "zone_g1" in q["edge"]}
        >= {("j_supply_buffer_tank", "zone_g1.in"), ("zone_g1.out", "j_return_buffer_tank")}
        and _nz_none["zone_emitters"] == dict(zip(_nz_zones3, ("radiators", "floor", "radiators"))))
R.check("the layout three groups run is one the editor offers them; a single group is offered no second tank",
        {e["key"]: e["valid"] for e in _nz_tank4["catalog"]}[_nz_tank4["layout"]] and not {
            e["key"]: e["valid"] for e in _nz_topo.describe_setup(_nz_stored(
                1, **_nz_valved, external_heat_enabled=True, wood_tank_top_entity="sensor.w"))["catalog"]}[_nz_tank4["layout"]])
_nz_solo = _nz_topo.describe_setup(_nz_stored(1))["plant"]
R.check("one group hangs straight on the tank, with no tee",
        _nz_solo["junctions"] == [] and [q["id"] for q in _nz_solo["parts"] if q["kind"] == "zone"] == ["zone_g0"])
_nz_floors4 = _nz_topo.describe_setup({"two_zone_mode": "on", **_nz_valved, "external_heat_enabled": True,
                                       "wood_tank_top_entity": "sensor.w"})
_nz_rest_of = [[q for q in d["plant"]["pipes"] if "zone" not in q["edge"][1]] for d in (_nz_tank4, _nz_floors4)]
R.check("behind the 4-way valve the groups hang on the valve, and every pipe that feeds no zone is the two floors' own",
        [e[1] for e in _nz_tank4["edges"] if e[0] == "mixing_valve"] == _nz_zones3 and len(_nz_rest_of[0]) > 4
        and _nz_rest_of[0] == _nz_rest_of[1] and _nz_tank4["layout"] == _nz_floors4["layout"] == _nz_const.TOPOLOGY_TWO_TANK_4WAY)
_nz_round = _nz_groups(3)
R.check("a layout with a way around the valve feeds the underfloor group there whatever layout is in force, and the shunt likewise",
        _nz_topo.layout_edges(_nz_const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, two_zone=False, wood=False, zone_groups=_nz_round)[1:]
        == [("buffer_tank", "mixing_valve"), ("mixing_valve", "zone_g0"), ("mixing_valve", "zone_g2"), ("buffer_tank", "zone_g1")]
        and _nz_topo.layout_edges(_nz_const.TOPOLOGY_SLAB_SHUNT, two_zone=False, wood=False, zone_groups=_nz_round)[-1]
        == ("slab_shunt", "zone_g1"))
_nz_unheated = (*_nz_groups(2), _nz_replace(_nz_groups(3)[2], emitter_share=0.0, bypasses_valve=True))
_nz_all_layouts = (
    _nz_const.TOPOLOGY_NO_VALVE,
    _nz_const.TOPOLOGY_SINGLE_TANK_VALVE,
    _nz_const.TOPOLOGY_TWO_TANK_4WAY,
    _nz_const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
    _nz_const.TOPOLOGY_SLAB_SHUNT,
)
R.check("an unheated zone group gets no pipe edge in any layout while heated groups keep theirs",
        all(
            "zone_g2" not in {dst for _src, dst in _nz_topo.layout_edges(lay, two_zone=False, wood=False, zone_groups=_nz_unheated)}
            and {"zone_g0", "zone_g1"} <= {dst for _src, dst in _nz_topo.layout_edges(lay, two_zone=False, wood=False, zone_groups=_nz_unheated)}
            for lay in _nz_all_layouts
        ))
_nz_fed = {}
for _nz_up, _nz_low in (("radiators", "floor"), ("floor", "radiators"), ("floor", "floor"), ("radiators", "radiators")):
    _nz_drawn = _nz_topo.describe_setup({
        "two_zone_mode": "on", **_nz_valved, "topology_layout": "valve_upper_direct_slab", "upper_floor_emitter": _nz_up, "lower_floor_emitter": _nz_low})
    _nz_fed[_nz_up, _nz_low] = {zone: source for source, zone in _nz_drawn["edges"] if zone.endswith("_zone")} if [
        e["edges"] for e in _nz_drawn["catalog"] if e["key"] == _nz_drawn["layout"]] == [_nz_drawn["edges"]] else _nz_drawn
R.check("the layout that feeds the slab around the valve draws the floor with floor heating there, above or below",
        _nz_fed == {(up, low): dict(zip(("upper_zone", "lower_zone"), fed)) for (up, low), fed in {
            ("radiators", "floor"): ("mixing_valve", "buffer_tank"), ("floor", "radiators"): ("buffer_tank", "mixing_valve"),
            ("floor", "floor"): ("buffer_tank", "buffer_tank"), ("radiators", "radiators"): ("mixing_valve", "mixing_valve")}.items()}, repr(_nz_fed)[:300])
_nz_mixed = _nz_topo.describe_setup({
    "two_zone_mode": "on", **_nz_valved, "topology_layout": "valve_upper_direct_slab", "zone_emitters": {
        "lower": [{"kind": "radiators"}, {"kind": "floor"}]}})["edges"]
R.check("a floor with radiators beside its floor heating is fed both ways",
        [source for source, zone in _nz_mixed if zone == "lower_zone"] == ["mixing_valve", "buffer_tank"], repr(_nz_mixed))
_nz_at = _nz_dt(2026, 1, 15, 12, 0, tzinfo=_nz_utc)
_nz_sp = _nz_plant(3, "none", None).params
_nz_slab_kept = _nz_seed.kept({"slab_c": 30.0, "at": (_nz_at - _nz_td(hours=2)).isoformat()}, *_nz_seed.recorded(_nz_sp)[0], False, _nz_at,
                              _NzS(room_temperature=15.0, zone_temperatures=(18.0, 22.0, 18.0)), _nz_sp)
_nz_direct = _NzP(two_zone_enabled=True, zone_groups=_nz_groups(1))
_nz_house_kept = _nz_seed.kept({"slab_c": 30.0, "at": (_nz_at - _nz_td(hours=2)).isoformat()}, *_nz_seed.recorded(_nz_direct)[0], False, _nz_at,
                               _NzS(room_temperature=15.0, lower_floor_temperature=25.0, zone_temperatures=(18.0,)), _nz_direct)
R.check("a kept slab estimate relaxes toward the groups that have a slab, at their slabs' own rate, and with no slab among "
        "them toward the room",
        abs(_nz_slab_kept - (22.0 + 8.0 * _nz_math.exp(-2.0 / (2.0 / 0.3)))) < 1e-9
        and abs(_nz_house_kept - (15.0 + 15.0 * _nz_math.exp(-2.0 * _nz_direct.slab_heat_transfer / _nz_direct.slab_thermal_mass))) < 1e-9,
        f"{_nz_slab_kept} {_nz_house_kept}")
_nz_dgm = _nz_plant(3, "none", None)
_nz_after = _nz_dgm.simulate_step(_NzS(zone_temperatures=(18.0, 22.0, 20.0)), 1.0, 0.0)
R.check("the diagnosis reads the first group, where the indoor sensor is, not the house's mean",
        _nz_dg._room_after(_nz_dgm, _NzS(zone_temperatures=(18.0, 22.0, 20.0)), {"electrical_power": 1.0, "outdoor_temp": 0.0})
        == _nz_after.zone_temperatures[0] != _nz_after.room_temperature)
R.check("an unknown foundation is read as none, like an unknown structure and era",
        _nz_pre.derive(_nz_pre.BuildingPreset(foundation="on stilts")) == _nz_pre.derive(_nz_pre.BuildingPreset(foundation="none"))
        and _nz_pre.BuildingPreset(foundation="on stilts").validate().foundation == _nz_pre.FOUNDATION_NONE)


def _nz_meter(groups, **entry):
    """What a save of a whole house meter is refused for, on an entry that stores ``groups``."""
    return _nz_fm.house_meter_refusal(
        dict.fromkeys(_nz_fm.HOUSE_HEAT_KEYS, "sensor.x"),
        {"mixing_valve_mode": "manual", "zone_groups": _nz_zg.serialize_zone_groups(groups), **entry})


_nz_through = _nz_groups(3)
_nz_slab_house = {"two_zone_mode": "on", "topology_layout": "valve_upper_direct_slab"}
_nz_floors = [[_nz_replace(g, emitter_kind="slab", slab_mass_kwh_per_k=2.0, slab_transfer_kw_per_k=0.5) if i == at else
               _nz_replace(g, emitter_kind="direct", slab_mass_kwh_per_k=0.0, slab_transfer_kw_per_k=0.0)
               for i, g in enumerate(_nz_through)] for at in range(4)]
_nz_around = [_nz_meter(groups, **_nz_slab_house) for groups in _nz_floors]
_nz_behind = [_nz_meter([_nz_replace(g, bypasses_valve=True) for g in groups]) for groups in _nz_floors]
R.check("a house meter is refused where the layout feeds any group's slab around the valve, whichever group it is; a group "
        "without a slab, and a bypass stored in a house whose layout has none, are not refused",
        _nz_around == [{"base": "house_flow_meter_direct_slab"}] * 3 + [{}] and _nz_behind == [{}] * 4
        and _nz_meter((), **_nz_slab_house) == {"base": "house_flow_meter_direct_slab"} and _nz_meter(()) == {},
        f"{_nz_around} {_nz_behind}")
_nz_null = _NzP.from_config({"two_zone_mode": "on"})
R.check("null control: an install that stores no groups has none in its parameters or its state (batch always carries zone_air)",
        _nz_null.zone_groups == () == _nz_null.zone_loss_ratios and not _nz_null.nzone_active
        and _NzM(_nz_null).simulate_step(_NzS(), 1.0, 0.0).zone_temperatures is None
        and _NzM(_nz_null).simulate_trajectory_batch(
            _NzS(), np.ones((2, 2)), _NzW(outdoor_temps=np.zeros(2)))["zone_air"].shape == (2, 2, 3))

# ---------------------------------------------------------------------------
# #4700: room_source's unpinned mutation sites
# ---------------------------------------------------------------------------
R.section("room_source: learning gates and their boundaries (#4700)")


from plants import _m47_try  # noqa: E402


def _m47_room_source() -> None:
    from dataclasses import replace
    from types import SimpleNamespace

    from heatpump_optimizer import room_source as rs

    t0 = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)
    t1 = t0 + timedelta(hours=1)
    cfg_coeff = {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.s"}
    cfg_tau = {**cfg_coeff, "room_source_a_flag_entity": "binary_sensor.f"}
    spec_c = rs.specs(cfg_coeff)[0]
    spec_t = rs.specs(cfg_tau)[0]

    got = _m47_try(lambda: rs.learned_spec(spec_c, None))
    R.check("a slot with no state yet keeps its configured spec", got == spec_c, repr(got))
    fixed = replace(spec_c, coeff_learned=False)
    a = rs.learned_spec(fixed, rs.SlotState(coeff_kw_per_k=1.5)).surface_coeff
    b = rs.learned_spec(spec_c, rs.SlotState()).surface_coeff
    R.check("a learned coefficient replaces the configured one only while the slot learns it and has one",
            (a, b) == (spec_c.surface_coeff, spec_c.surface_coeff), f"fixed={a!r} unlearned={b!r}")

    base_prev = {"excess_k": 10.0, "last_at": t0}
    base_next = {"excess_k": 8.0, "last_at": t1}
    rows = (
        ("a flag-off cooling interval", spec_t, {}, {}, 1.0, True),
        ("an end excess exactly at the floor", spec_t, {}, {"excess_k": 3.0}, 1.0, True),
        ("an end excess under the floor", spec_t, {}, {"excess_k": 2.9}, 1.0, False),
        ("a surface that did not cool", spec_t, {}, {"excess_k": 10.0}, 1.0, False),
        ("an interval of no length", spec_t, {}, {}, 0.0, False),
        ("a slot that does not learn its decay time", replace(spec_t, tau_learned=False), {}, {}, 1.0, False),
        ("a fire burning at the start", spec_t, {"firing_since": t0}, {}, 1.0, False),
        ("a fire lit by the end", spec_t, {}, {"firing_since": t1}, 1.0, False),
    )
    wrong = []
    for label, spec, prev_kw, next_kw, dt_h, folds in rows:
        prev = rs.SlotState(**{**base_prev, **prev_kw})
        nxt = rs.SlotState(**{**base_next, **next_kw})
        out = _m47_try(lambda: rs._fold_tau(spec, prev, nxt, dt_h))
        if isinstance(out, str) or (out.tau_samples == 1) != folds or (not folds and out != nxt):
            wrong.append((label, out))
    R.check("the decay time folds from a flag-off cooling interval at or above the excess floor, and from nothing else",
            not wrong, repr(wrong))

    one_zone = SimpleNamespace(two_zone_enabled=False)
    quarter = SimpleNamespace(two_zone_enabled=True, upper_floor_area_ratio=0.25)

    def slot(x, moments, **kw):
        return rs.SlotState(**{"mean_kw": 1.0, "mean_excess_k": x, "coeff_moments": moments, **kw})

    def fold(states, params=one_zone, residual=0.1, capacity=5.0, dt_h=1.0, cfg=cfg_coeff):
        return _m47_try(lambda: rs.fold_coefficient(states, cfg, params, residual, capacity, dt_h))

    wide = (47.0, 8.0, 1.0, 100.0, 8.0)
    refused = []
    for label, kw in (("an interval of no length", {"dt_h": 0.0}), ("no thermal capacity", {"capacity": 0.0})):
        states = {"a": slot(12.0, wide)}
        before = dict(states)
        got = fold(states, **kw)
        if got is not None or states != before:
            refused.append((label, got, states))
    R.check("the coefficient folds nothing over an interval of no length or a house of no capacity",
            not refused, repr(refused))
    two_cfg = {**cfg_coeff, "room_source_b_kind": "masonry", "room_source_b_surface_entity": "sensor.t"}
    states = {"a": slot(12.0, wide), "b": slot(12.0, wide)}
    before = dict(states)
    got = fold(states, cfg=two_cfg)
    R.check("two slots releasing at once fold neither: one residual cannot be split between them",
            got is None and states == before, f"{got!r} {states!r}")

    edges = []
    for label, x, params in (("a mean excess exactly at the floor", 5.0, one_zone),
                             ("a zone weight exactly at the floor", 12.0, quarter)):
        states = {"a": slot(x, wide)}
        got = fold(states, params=params)
        if got != "a" or states["a"].coeff_samples != 1:
            edges.append((label, got, states["a"].coeff_samples))
    R.check("a releasing slot exactly at the excess floor or the zone-weight floor folds, and names itself",
            not edges, repr(edges))

    # var_edge: at x == mean the fold shrinks the variance by 1/64 to exactly 3 K squared.
    var_edge = (63.0, 8.0, 1.0, 73.14285714285714, 8.0)
    wrong = []
    for label, x, moments, learns in (
        ("the 48th sample with a wide spread", 12.0, wide, True),
        ("a spread exactly at its floor", 8.0, var_edge, True),
        ("a wide spread on too few samples", 12.0, (10.0, 8.0, 1.0, 100.0, 8.0), False),
        ("enough samples with too narrow a spread", 8.0, (63.0, 8.0, 1.0, 65.0, 8.0), False),
    ):
        states = {"a": slot(x, moments)}
        fold(states)
        st = states["a"]
        if (st.coeff_kw_per_k != spec_c.surface_coeff) != learns:
            wrong.append((label, st.coeff_kw_per_k))
        if label == "a spread exactly at its floor" and st.coeff_moments[3] - st.coeff_moments[1] ** 2 != 9.0:
            wrong.append(("the edge case is off its edge", st.coeff_moments))
    R.check("the coefficient moves once it has both 48 samples and a 3 K excess spread, each bound included",
            not wrong, repr(wrong))

    # At x == mean the fold leaves the fitted slope as it was: 1.0 kW/K over a 16 K squared spread.
    states = {"a": slot(8.0, (63.0, 8.0, 1.0, 80.0, 24.0))}
    fold(states)
    c0, got = spec_c.surface_coeff, states["a"].coeff_kw_per_k
    R.check("one fold moves the coefficient a twentieth of the way to the fitted slope",
            got is not None and abs(got - (c0 + (1.0 - c0) / 20.0)) < 1e-9, repr(got))
    states = {"a": slot(104.0, (200.0, 8.0, 1.0, 100.0, 8.0))}
    fold(states)
    mean_x = states["a"].coeff_moments[1]
    R.check("past 96 samples a new excess weighs one part in 96 of the running mean",
            abs(mean_x - 9.0) < 1e-9, repr(mean_x))

    raw = rs.dump({"a": rs.SlotState(last_at=t0, coeff_kw_per_k=0.3, coeff_samples=7, tau_h=12.0, tau_samples=4)},
                  cfg_tau, t0)
    states = {}
    rs.restore(states, cfg_tau, raw, t0)
    st = states.get("a", rs.SlotState())
    R.check("a restart restores the learned coefficient and decay time with their sample counts",
            (st.coeff_kw_per_k, st.coeff_samples, st.tau_h, st.tau_samples) == (0.3, 7, 12.0, 4), repr(st))


_m47_room_source()

# ---------------------------------------------------------------------------
# #4700: scenario_offer's unpinned mutation sites
# ---------------------------------------------------------------------------
R.section("scenario_offer: what is read, fetched and stored (#4700)")


def _m47_scenario_offer() -> None:
    import asyncio

    from homeassistant.helpers import entity_registry as er

    from heatpump_optimizer import const as c, scenario_offer as so, scenario_savings as ss
    from heatpump_optimizer.entry_config import EntryConfig
    from heatpump_optimizer.grid_fee import GridFeeSchedule
    from heatpump_optimizer.ledger import MonthlyLedger
    from heatpump_optimizer.optimizer import OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters

    now = datetime(2026, 12, 14, 10, 15, tzinfo=timezone.utc)

    def cfg(source, template=c.SCENARIO_TEMPLATE_FLAT, entity=None, **extra):
        return EntryConfig.from_mapping({
            c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_SCENARIO_SOURCE: source,
            c.CONF_SCENARIO_TEMPLATE: template, c.CONF_SCENARIO_ENTITY: entity, **extra})

    hass = FakeHass()
    reads = []
    real_get = hass.states.get
    hass.states.get = lambda eid: (reads.append(eid), real_get(eid))[1]
    so.entry_live_scenario_state(hass, cfg(c.SCENARIO_SOURCE_TEMPLATE, entity="sensor.x"), "SEK", 1.0, now, owner=None)
    so.entry_live_scenario_state(hass, cfg(c.SCENARIO_SOURCE_EXTERNAL), "SEK", 1.0, now, owner=None)
    R.check("the live price reads a scenario entity only when one is named and the scenario takes one",
            reads == [], repr(reads))

    rows = [{"start": (now + timedelta(minutes=15 * i)).isoformat(),
             "end": (now + timedelta(minutes=15 * (i + 1))).isoformat(), "value": 50.0} for i in range(4)]
    hass = FakeHass()
    reg = er.async_get(hass)
    priced = {"unit_of_measurement": "SEK/kWh", "hypothetical": True, "today": rows}
    for eid, uid in (("sensor.nw_ok", "n_price"), ("sensor.nw_bad", "n_se3_actual")):
        reg.add(eid, unique_id=uid, config_entry_id="n", platform="nuclear_whatif")
        hass.states.set(eid, FakeState("50", attributes=priced))
    got = {eid: so.entry_live_scenario_state(hass, cfg(c.SCENARIO_SOURCE_EXTERNAL, entity=eid), "SEK", 1.0, now, owner=None)[:2]
           for eid in ("sensor.nw_ok", "sensor.nw_bad")}
    R.check("an external entity excluded from selection prices nothing at runtime, though its attributes parse",
            got == {"sensor.nw_ok": (50.0, "ok"), "sensor.nw_bad": (None, "entity_unavailable")}, repr(got))

    hass = FakeHass()
    hass.states.set("sensor.x", FakeState("1", attributes={"statistic_id": "nuclear_whatif:x"}))
    entry = FakeEntry(entry_id="m47", data={})
    ext = [so._collect_stat_targets(hass, entry, cfg(source, c.SCENARIO_TEMPLATE_ENTITY, "sensor.x"))["ext_stat_id"]
           for source in (c.SCENARIO_SOURCE_TEMPLATE, c.SCENARIO_SOURCE_EXTERNAL)]
    R.check("only the external source asks for the entity's external statistic",
            ext == [None, "nuclear_whatif:x"], repr(ext))

    def backfill(conf, ledger):
        calls = []
        status = asyncio.run(so.async_backfill_entry(
            hass=FakeHass(), entry=entry, ledger=ledger,
            ctx=ss.BackfillContext(conf, GridFeeSchedule(), OptimizationConfig(), ThermalModel(ThermalParameters()),
                                   1.0, 0.0, "SEK"),
            utc_now=now, on_save=lambda: calls.append("save"), on_refresh=lambda: calls.append("refresh")))
        return status, calls

    ledger = MonthlyLedger()
    ledger.add(now, "space", kwh=1.0, sek=1.0)
    before = str(ledger.months)
    status, calls = backfill(EntryConfig.from_mapping({}), ledger)
    R.check("a backfill on a disabled install writes, saves and refreshes nothing",
            (status, calls, str(ledger.months)) == ("ok", [], before), f"{status} {calls} {ledger.months}")
    status, calls = backfill(cfg(c.SCENARIO_SOURCE_EXTERNAL, entity="sensor.x",
                                 **{c.CONF_SCENARIO_CURRENCY_FACTOR: -1.0}), MonthlyLedger())
    R.check("a backfill with no month pending ends ok, without judging the hourly inputs",
            (status, calls) == ("ok", ["save", "refresh"]), f"{status} {calls}")

    steps = []

    class _Flow:
        _reconfigure_entry = object()

        def __init__(self):
            self._data = {key: "kept" for key in so.SCENARIO_OPTION_KEYS}

        async def async_step_user_sensors(self):
            steps.append("user_sensors")
            return "user_sensors"

        async def async_step_scenario_savings(self):
            steps.append("scenario_savings")
            return "scenario_savings"

    for want in (True, False):
        steps.clear()
        flow = _Flow()
        submit = {c.CONF_SCENARIO_SAVINGS_ENABLED: want, "name": "n"}
        expect = {**flow._data, **submit}
        got = asyncio.run(so.after_user_step(flow, submit))
        R.check(f"a reconfigure with scenario savings {'on' if want else 'off'} goes once to the sensors step and keeps the stored options",
                (got, steps, flow._data) == ("user_sensors", ["user_sensors"], expect), f"{got} {steps} {flow._data}")


_m47_scenario_offer()

# ---------------------------------------------------------------------------
# #4700: scenario_savings' unpinned mutation sites
# ---------------------------------------------------------------------------
R.section("R12: an interval is cut at price rows and the month start (ledger.interval_parts)")
from heatpump_optimizer import ledger as _ms_l  # noqa: E402
from plants import _ms_at, _ms_close, _ms_hourly, _ms_pending, _ms_t  # noqa: E402
_ms_parts = _ms_l.interval_parts(_ms_pending(_ms_t, _ms_hourly), 0.5)
R.check(
    "a price step inside the interval weighs each price by its own minutes",
    len(_ms_parts) == 1 and _ms_close(_ms_parts[0].spot, 1.0 / 3 + 3.0 * 2 / 3)
    and _ms_parts[0].fee == 0.2 and _ms_parts[0].hours == 0.5,
    repr(_ms_parts),
)
_ms_q = [(_ms_at(1, 10, 10, m), v, f, None) for m, v, f in ((0, 1.0, 0.1), (15, 2.0, 0.1), (30, 4.0, 0.7))]
_ms_parts = _ms_l.interval_parts(_ms_pending(_ms_at(1, 10, 10), _ms_q), 0.75)
R.check(
    "quarter prices and a fee step each fold at their own minutes",
    _ms_close(_ms_parts[0].spot, 7.0 / 3) and _ms_close(_ms_parts[0].fee, 0.3),
    repr(_ms_parts),
)
_ms_parts = _ms_l.interval_parts(_ms_pending(_ms_at(1, 31, 23, 52), [(_ms_at(1, 31, 23, 52), 1.0, 0.2, None)]), 0.5)
R.check(
    "23:52 to 00:22 is 8 minutes of January and 22 of February",
    [_ms_l.month_key(p.when) for p in _ms_parts] == ["2026-01", "2026-02"]
    and _ms_close(_ms_parts[0].hours, 8 / 60) and _ms_close(_ms_parts[1].hours, 22 / 60),
    repr(_ms_parts),
)
# Spring forward: 01:45 to 03:15 wall is half an hour, the 03:00 row a quarter hour in.
_ms_dst = [(_ms_at(3, 29, 1, 45), 1.0, 0.0, None), (_ms_at(3, 29, 3), 5.0, 0.0, None)]
_ms_parts = _ms_l.interval_parts(_ms_pending(_ms_at(3, 29, 1, 45), _ms_dst), 0.5)
R.check("the DST night is cut in real minutes", _ms_parts[0].spot == 3.0, repr(_ms_parts))
_ms_parts = _ms_l.interval_parts(_ms_pending(_ms_t, _ms_hourly), 0.0001)
R.check("an interval left whole carries the elapsed hours", _ms_close(_ms_parts[0].hours, 0.0001), repr(_ms_parts))
_ms_p = _ms_l.interval_parts(_ms_pending(_ms_t, _ms_hourly), 0.5)[0]
R.check(
    "a part is priced per stretch at its own price plus fee, which comes to its mean price plus its mean fee",
    len(_ms_p.priced()) == 2 and all(s is None for _, _, s in _ms_p.priced())
    and _ms_close(_ms_l.drawn(_ms_p.priced(), None, 1.0)[0], _ms_p.spot + _ms_p.fee),
    repr(_ms_p.priced()),
)

R.section("R12: kWh under PV surplus are booked at the export price")
from datetime import timezone as _ms_tz  # noqa: E402
from heatpump_optimizer import scenario_savings as _ms_ss  # noqa: E402
from plants import _ms_line, _ms_settle  # noqa: E402
for _ms_spot in (1.0, -1.0):
    for _ms_sur, _ms_share in ((3.0, 1.0), (1.0, 0.5), (0.0, 0.0)):
        _ms_c = _ms_settle(_ms_pending(_ms_t, [(_ms_t, _ms_spot, 0.2, None)], baseline_kw=4.0,
                                       pv_surplus_kw=_ms_sur, pv_export_price=0.5,
                                       space_reason="solar_surplus", dhw_reason="solar_surplus"), 0.5)
        _ms_total = (1 - _ms_share) * (_ms_spot + 0.2) + _ms_share * 0.5
        _ms_lines = sum(_ms_line(_ms_c, n)["sek"] for n in ("spot", "grid_fee"))
        _ms_bought = _ms_c._ledger.metered_energy("2026-01")
        _ms_solar = _ms_line(_ms_c, "reason:solar_surplus")["kwh"]
        _ms_base = 2.0 * ((1 - min(4.0, _ms_sur) / 4) * (_ms_spot + 0.2) + min(4.0, _ms_sur) / 4 * 0.5)
        R.check(
            f"spot {_ms_spot}, surplus {_ms_sur}: cost, lines, contracts, reasons and savings take the cover, the score day does not",
            _ms_close(_ms_c._energy_totals["total_cost"], _ms_total) and _ms_close(_ms_lines, _ms_total)
            and _ms_close(_ms_bought["kwh"], 1.0 - _ms_share)
            and _ms_close(_ms_bought["sek"], (1 - _ms_share) * _ms_spot)
            and _ms_close(_ms_solar, _ms_share)
            and _ms_close(_ms_line(_ms_c, "reason:scheduled")["kwh"], 1.0 - _ms_share)
            and _ms_close(_ms_line(_ms_c, "savings_baseline")["sek"], _ms_base)
            and _ms_close(_ms_line(_ms_c, "savings_actual")["sek"], _ms_total)
            and _ms_close(_ms_c._score_day["sek"], _ms_spot)
            and (_ms_l.SURPLUS_LINE in _ms_c._ledger.months["2026-01"]["lines"]) == bool(_ms_share)
            and _ms_l.SURPLUS_LINE not in _ms_l.billed_total(_ms_c._ledger.month_summary("2026-01"))[1],
            repr((_ms_c._ledger.months["2026-01"]["lines"], _ms_c._energy_totals)),
        )

_ms_led = _ms_l.MonthlyLedger()
_ms_cfg = SimpleNamespace(scenario_savings_enabled=True, scenario_source="template", scenario_template="flat",
                          scenario_flat_price=2.0, scenario_scale=1.0, scenario_offset=0.0, scenario_entity=None)
_ms_keep = _ms_ss.scenario_basis
_ms_ss.scenario_basis = lambda cfg: 1  # input: the basis hash reads a whole EntryConfig
_ms_ss.book_interval(_ms_led, _ms_t, _ms_cfg, {"baseline_kw": 4.0, "scenario_price": 2.0, "grid_fee": 0.0,
                                              "pv_surplus_kw": 2.0, "pv_export_price": 0.5},
                     1.0, 0.5, True, utc_now=_ms_t.astimezone(_ms_tz.utc))
_ms_ss.scenario_basis = _ms_keep
R.check(
    "the scenario rows price their covered kWh at export too",
    _ms_led.line("2026-01", "scenario_baseline")["sek"] == 2.0 * 1.25
    and _ms_led.line("2026-01", "scenario_actual")["sek"] == 1.0 * 0.5,
    repr(_ms_led.months),
)

R.section("R12: the savings row, fuel accounting and receipts")


def _ms_row(baseline_kwh, actual_kwh, names):
    led = _ms_l.MonthlyLedger()
    led.add_savings_settlement(_ms_t, baseline_kw=2.0, actual_kwh=2.0, spot=1.0, dt=1.0)
    for name, kwh in zip(names, (baseline_kwh, actual_kwh)):
        led.add(_ms_t, name, kwh=kwh, sek=kwh)
    led.add(_ms_t, "savings_actual", kwh=8.0, sek=8.0)
    return led


def _ms_below(led):
    return _ms_l.build_savings_row(led, "2026-01", _ms_at(3, 1, 0), baseline_name="ref",
                                   actual_name="used")["below_meter_floor"]


R.check(
    "the meter floor judges the rows the row publishes, not the literal savings lines (#4571)",
    _ms_below(_ms_row(2.0, 8.0, ("ref", "used"))) is True
    and _ms_below(_ms_row(8.0, 8.0, ("ref", "used"))) is False,
)


def _ms_fuel(first, later, wood=True):
    led = _ms_l.MonthlyLedger()
    for i, snap in enumerate((first, later)):
        led.observe_spot_and_settle_savings(_ms_t + timedelta(hours=i), 1.0, {"baseline_kw": 2.0, **snap}, 1.0, 1.0)
    return led.savings_months(_ms_at(3, 1, 0), wood_configured=wood)[0]["savings_sek"]


_ms_wood = {"wood_heated": True, "fuel": {"wood": [1.0, 0.5]}}
R.check("a source added mid-month keeps the month's saving, its fuel charged",
        _ms_fuel({}, _ms_wood) == 1.5, repr(_ms_fuel({}, _ms_wood)))
R.check("a source held all month is charged the same way", _ms_fuel(_ms_wood, _ms_wood) == 1.0)
R.check("unpriced hours still state no saving",
        _ms_fuel({}, {"wood_heated": True, "fuel": {"wood": [1.0, None]}}) is None)
_ms_old = _ms_l.MonthlyLedger()
_ms_old.add(_ms_t, "savings_baseline", kwh=2.0, sek=2.0)
_ms_old.add(_ms_t, "savings_actual", kwh=1.0, sek=1.0)
_ms_old.observe_meta_mean(_ms_t, _ms_l.REFERENCE_BASIS_META, _ms_l.REFERENCE_BASIS)
_ms_old.observe_spot_and_settle_savings(_ms_t, 1.0, {"baseline_kw": 2.0, **_ms_wood}, 1.0, 1.0)
R.check(
    "a month booked before the fuel line still states no saving, also after a reload",
    _ms_l.MonthlyLedger.from_dict(_ms_old.as_dict()).savings_months(
        _ms_at(3, 1, 0), wood_configured=True)[0]["savings_sek"] is None,
)
R.check(
    "solar narrated only for the covered share; unknown cover leaves it whole",
    _ms_l.explain_metered(2.0, 0.0, space_reason="solar_surplus", dhw_reason=None, covered=0.25)
    == [("scheduled", 1.5), ("solar_surplus", 0.5)]
    and _ms_l.explain_metered(2.0, 0.0, space_reason="solar_surplus", dhw_reason=None) == [("solar_surplus", 2.0)],
)
_ms_led = _ms_l.MonthlyLedger()
_ms_led.add(_ms_t, "spot", kwh=1.0, sek=1.0)
_ms_led.add(_ms_t, "reason:cheap_price", kwh=1.0, sek=1.0)
_ms_rep = _ms_l.freeze_month_report(_ms_led, "2026-01", compressor_starts=0, contract_comparison={})
R.check("a frozen receipt's lines hold no reason: key (#4721)",
        list(_ms_rep["lines"]) == ["spot"] and list(_ms_rep["reasons"]) == ["cheap_price"], repr(_ms_rep["lines"]))
_ms_held = {f"{2000 + i // 12}-{i % 12 + 1:02d}": {} for i in range(_ms_l.KEEP_MONTHS)}
_ms_kept, _ms_closed = _ms_l.roll_receipts(_ms_led, _ms_held, "2026-02", lambda month: {"month": month})
R.check("one more closed month keeps KEEP_MONTHS receipts and drops the oldest (#4721)",
        _ms_closed and len(_ms_kept) == _ms_l.KEEP_MONTHS and "2000-01" not in _ms_kept and "2026-01" in _ms_kept)

R.section("R12: the backfilled scenario prices covered kWh as live booking does")
from datetime import datetime as _ms_dt  # noqa: E402
from plants import _ms_coord  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _MsEntry
from heatpump_optimizer.grid_fee import GridFeeSchedule as _MsFees

_ms_scen = _MsEntry.from_mapping({"scenario_savings_enabled": True, "scenario_source": "template",
                                  "scenario_template": "flat", "scenario_flat_price": 2.0})
_ms_t0 = _ms_dt(2026, 1, 1, tzinfo=_ms_tz.utc)


def _ms_scen_month(surplus, live):
    led = _ms_l.MonthlyLedger()
    for h in range(4):
        when = _ms_t0 + timedelta(hours=h)
        snap = {"baseline_kw": 4.0, "comfort_kw": 1.0, "grid_fee": 0.0, "scenario_price": 2.0,
                "pv_surplus_kw": surplus, "pv_export_price": 0.6}
        led.observe_spot_and_settle_savings(when, 1.0, snap, 4.0, 1.0)
        if live:
            _ms_ss.book_interval(led, when, _ms_scen, snap, 4.0, 1.0, True, utc_now=_ms_t0)
    return led


def _ms_scen_lines(led):
    return [(led.line("2026-01", n)["kwh"], led.line("2026-01", n)["sek"])
            for n in ("scenario_baseline", "scenario_actual", "scenario_comfort")]


def _ms_backfill(surplus, analytical):
    led = _ms_scen_month(surplus, False)
    coord = _ms_coord()
    after = _ms_dt(2026, 2, 10, tzinfo=_ms_tz.utc)
    if analytical:
        _ms_ss.backfill_analytical(led, _ms_scen, _MsFees.from_config({}), after)
    else:
        ctx = _ms_ss.BackfillContext(_ms_scen, _MsFees.from_config({}), coord._ctx._opt_config, coord._thermal_model)
        hours = [int((_ms_t0 + timedelta(hours=h)).timestamp()) for h in range(4)]
        _ms_ss.backfill_from_hourly(led, ctx, {"actual_kwh": {t: 4.0 for t in hours},
                                               "outdoor_temp": {t: 0.0 for t in hours}},
                                    {"2026-01": after}, after)
    return led


for _ms_analytical in (True, False):
    _ms_live, _ms_back = _ms_scen_lines(_ms_scen_month(2.0, True)), _ms_scen_lines(_ms_backfill(2.0, _ms_analytical))
    R.check(
        f"half cover: the {'analytical' if _ms_analytical else 'hourly'} month equals the live one",
        all(_ms_close(a[0], b[0]) and _ms_close(a[1], b[1]) for a, b in zip(_ms_live, _ms_back))
        and _ms_close(_ms_live[1][1], 16.0 * (0.5 * 2.0 + 0.5 * 0.6)),
        f"live {_ms_live} backfilled {_ms_back}",
    )
    _ms_nopv = _ms_backfill(None, _ms_analytical)
    R.check(
        f"no PV: the {'analytical' if _ms_analytical else 'hourly'} month is its scenario price alone, no memo booked",
        all(_ms_close(sek, 2.0 * kwh) for kwh, sek in _ms_scen_lines(_ms_nopv))
        and not [n for n in _ms_nopv.months["2026-01"]["lines"] if n.endswith("_covered")],
        repr(_ms_nopv.months["2026-01"]["lines"]),
    )

R.section("R12 money: figure currency keeps the adopted code while the feed is down (#4559)")
from heatpump_optimizer import config_flow as _br_cf  # noqa: E402
from heatpump_optimizer import coordinator as _nh_cm  # noqa: E402
from heatpump_optimizer import entry_config as _br_ec  # noqa: E402
from heatpump_optimizer import repairs as _ms_repairs  # noqa: E402
from heatpump_optimizer import scenario_offer as _ms_so  # noqa: E402
from heatpump_optimizer.ledger import MonthlyLedger as _MsLedger  # noqa: E402
from unittest import mock as _ms_mock  # noqa: E402
_MS_NOW = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)


def _ms_world(feed_up: bool, instance: str = "SEK", loaded: bool = True):
    hass = FakeHass()
    hass.config.currency = instance
    hass.states.set("sensor.feed", FakeState("0.12", unit="EUR/kWh") if feed_up else FakeState("unavailable"))
    hass.states.set("sensor.alt", FakeState("0.2", attributes={
        "unit_of_measurement": "EUR/kWh",
        "raw_today": [{"start": _MS_NOW.isoformat(), "value": 0.2}]}))
    cfg = {"price_source": "entity", "price_entity": "sensor.feed",
           "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
           "scenario_savings_enabled": True}
    entry = FakeEntry(data=cfg, entry_id="ms")
    if loaded:
        entry.runtime_data = SimpleNamespace(currency="EUR")
    return hass, entry, cfg


def _ms_units(schema) -> set:
    found = set()
    for value in schema.schema.values():
        if hasattr(value, "schema"):
            found |= _ms_units(value.schema)
        elif "unit_of_measurement" in getattr(value, "config", {}):
            found.add(value.config["unit_of_measurement"].partition("/")[0])
    return found


def _ms_surfaces(feed_up: bool, instance: str = "SEK", loaded: bool = True) -> dict:
    hass, entry, cfg = _ms_world(feed_up, instance, loaded)
    flow = _br_cf.HeatPumpOptimizerOptionsFlow(entry)
    flow.hass = hass
    out = {}
    page = asyncio.run(flow.async_step_grid_fees(None))
    out["options page units"] = "".join(sorted(_ms_units(page["data_schema"])))
    out["fee page placeholder"] = page["description_placeholders"]["currency"]
    errs = asyncio.run(flow._grid_fee_errors({"grid_fee_rules": "Mon-Sun 00-24 = 50"}, cfg))
    out["fee bound"] = "EUR" if errs else "instance"
    page = asyncio.run(_ms_so.run_options_scenario_step(flow, None, _br_cf._flatten_section_input))
    out["scenario page"] = page["description_placeholders"]["currency"]
    repair = _ms_repairs.ScenarioExternalOfferRepairFlow()
    repair.hass, repair.data = hass, {"entry_id": "ms"}
    with _ms_mock.patch.object(_ms_so, "target_hpo_entry", lambda *_a: entry):
        out["repair confirm"] = asyncio.run(repair.async_step_confirm(None))["description_placeholders"]["currency"]
    entity_cfg = {"scenario_template": "price_entity", "scenario_entity": "sensor.alt",
                  "scenario_currency_factor": 1.0}
    errs = asyncio.run(_ms_so.async_validate_scenario_input(flow, entity_cfg, cfg))
    out["entity validation"] = "instance" if errs else "EUR"
    flat = _br_ec.EntryConfig.from_mapping(cfg)
    ledger = _MsLedger()
    view = _ms_so.grid_view_bundle(hass, flat, ledger, 0.1, _MS_NOW, owner=entry)
    out["card label"] = view["scenario_savings"]["label"].split()[-1].partition("/")[0]
    priced = _br_ec.EntryConfig.from_mapping({**cfg, **entity_cfg})
    pend = _ms_so.pending_scenario_field(hass, priced, 0.1, _MS_NOW, owner=entry)
    out["pending price"] = "instance" if pend["scenario_price"] is None else "EUR"
    seen = []
    with _ms_mock.patch.object(_ms_so, "schedule_backfill", lambda **kw: seen.append(kw["ctx"].feed_currency)):
        _ms_so.on_ledger_loaded(hass, entry, ledger, _MsFees, lambda: None, opt_config=None, thermal_model=None, refresh=None, spawn=None)
    out["backfill"] = seen[0]
    return out


_ms_down = _ms_surfaces(False)
for _ms_name, _ms_got in _ms_down.items():
    if _ms_name == "fee bound":
        continue
    R.check(f"SEK instance, EUR feed unavailable: {_ms_name} stays EUR", _ms_got == "EUR", _ms_got)
# SEK and EUR share a fee bound, so the bound is judged on a HUF instance.
R.check("HUF instance, EUR feed unavailable: the fee bound stays EUR's",
        _ms_surfaces(False, "HUF")["fee bound"] == "EUR", "")
_ms_up = _ms_surfaces(True, "HUF")
R.check("null: with the feed up every surface is EUR", set(_ms_up.values()) == {"EUR"}, str(_ms_up))
_ms_unloaded = _ms_surfaces(False, loaded=False)
R.check("null: an entry that is not loaded has adopted nothing, the instance's code",
        _ms_unloaded["repair confirm"] == "SEK" and _ms_unloaded["options page units"] == "SEK", str(_ms_unloaded))


def _ms_fetch_currency() -> str:
    hass, _entry, cfg = _ms_world(False)
    entry = FakeEntry(data=cfg)
    coord = Coord(hass, entry)
    coord.currency, entry.runtime_data = "EUR", coord
    seen = []

    async def pull(_session, _cfg, _state, currency, **_kw):
        seen.append(currency)
        return "error", _nh_cm.PriceFailure("down")

    with _ms_mock.patch.object(_nh_cm, "pull_prices", pull):
        try:
            asyncio.run(coord._fetch_tibber_prices())
        except Exception:  # noqa: BLE001 - only the currency handed over is judged
            pass
    return seen[0]


R.check("SEK instance, EUR feed unavailable: the price fetch is read in EUR", _ms_fetch_currency() == "EUR", "")

R.section("R12 money: the COP drift issue prices a month only from a covered month (#4552)")
from heatpump_optimizer.ledger import SETTLED_HOURS_META as _MS_SETTLED  # noqa: E402


def _ms_cop(now: datetime, hours: list[datetime]):
    coord = Coord(FakeHass(), FakeEntry(data={"price_source": "tibber", "weather_entity": "weather.home"}))
    for t in hours:
        coord._ledger.add(t, "spot", kwh=1.0, sek=1.0)
        coord._ledger.observe_meta_mean(t, _MS_SETTLED, 1.0)
    coord._prices = [{"total": 1.0}]
    learners_of(coord).measured_cop = SimpleNamespace(cop=2.0)
    with _ms_mock.patch.object(_nh_cm.dt_util, "now", lambda *a: now):
        coord._raise_cop_issue(4.0)
    return next(i[2] for i in coord.hass.issues if notice_key(i[1]) == "cop_degradation")


_ms_dec = datetime(2026, 12, 1, tzinfo=timezone.utc)
for _ms_h, _ms_m in ((0, 15), (12, 0)):
    _ms_i = _ms_cop(_ms_dec.replace(hour=_ms_h, minute=_ms_m), [_ms_dec + timedelta(hours=n) for n in range(_ms_h)])
    R.check(f"the 1st at {_ms_h:02d}:{_ms_m:02d} states no money figure",
            _ms_i["translation_key"] == "cop_degradation_no_cost"
            and set(_ms_i["translation_placeholders"]) == {"shortfall_percent"}, str(_ms_i))
# December has 744 h; 1 kWh/h at 1 per kWh and a 50 % shortfall is 372 a month.
_ms_i = _ms_cop(_ms_dec.replace(day=15), [_ms_dec + timedelta(hours=n) for n in range(14 * 24)])
_ms_cost = float(_ms_i["translation_placeholders"].get("cost_month", "0"))
R.check("a steady kWh per hour read on the 15th prices the true month within 2 %",
        _ms_i["translation_key"] == "cop_degradation" and abs(_ms_cost / 372.0 - 1.0) < 0.02, str(_ms_i))
_ms_i = _ms_cop(_ms_dec.replace(day=15), [_ms_dec + timedelta(hours=n) for n in range(7 * 24)])
_ms_cost = float(_ms_i["translation_placeholders"].get("cost_month", "0"))
R.check("half the hours unsettled (a coverage gap) scales by the hours settled",
        abs(_ms_cost / 372.0 - 1.0) < 0.02, str(_ms_i))

R.section("R12 money: recorder rows are asked for, and read, in a stated unit")
from heatpump_optimizer.thermal_model import ThermalModel  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters as _BrTP  # noqa: E402
from homeassistant.components.recorder import statistics as _ms_stats  # noqa: E402
from types import SimpleNamespace as _MsNs  # noqa: E402


def _ms_series(sid: str, stored: str, shown: str, value: float, spec: str) -> float | None:
    """One row kept in ``stored``, displayed by the entity in ``shown``."""
    hass = FakeHass()
    hass.states.set(sid, FakeState("1", unit=shown))
    field = "change" if spec == "kWh" else "mean"
    t0 = _MS_NOW.timestamp()
    _ms_stats.record_statistics(hass, {sid: [{"start": t0, field: value}]},
                                metadata={sid: {"unit_of_measurement": stored}})
    target = {"°C": "tout_id", "kWh": "tot_id", "kW": "pwr_id"}[spec]
    targets = {"tot_id": "-", "tout_id": "-", "scen_ent_id": None, "ext_stat_id": None,
               "cur_price_id": "-", "raw_price_id": None, "stat_ids": {sid}, target: sid}
    seen = {}

    def build(stats, meta, _targets, ctx, tz):
        seen.update(_ms_so_build(stats, meta, targets, ctx, tz))
        return seen

    cfg = _br_ec.EntryConfig.from_mapping({"scenario_savings_enabled": True})
    ledger = _MsLedger()
    ledger.add(_MS_NOW - timedelta(days=40), "savings_baseline", kwh=1.0, sek=1.0)
    ctx = _ms_ss.BackfillContext(cfg, _MsFees(), _MsNs(get_comfort_temp=lambda _h: 21.0),
                                 ThermalModel(_BrTP()), 1.0, 0.0, "SEK")
    ctx = ctx._replace(cfg=_br_ec.EntryConfig.from_mapping({
        "scenario_savings_enabled": True, "scenario_template": "scaled", "scenario_scale": 2.0}))
    with _ms_mock.patch.object(_ms_so, "_collect_stat_targets", lambda *_a: targets), \
         _ms_mock.patch.object(_ms_so, "_build_hourly_maps", build), \
         _ms_mock.patch.object(_ms_so, "_hass_components", lambda _h: {"recorder"}), \
         _ms_mock.patch.object(_ms_so.recorder, "get_instance", lambda h: h):
        asyncio.run(_ms_so.async_backfill_entry(
            hass=hass, entry=FakeEntry(entry_id="ms"), ledger=ledger, ctx=ctx,
            utc_now=_MS_NOW + timedelta(hours=2), on_save=lambda: None, on_refresh=lambda: None))
    return seen[{"°C": "outdoor_temp", "kWh": "actual_kwh", "kW": "actual_kwh"}[spec]].get(int(t0))


_ms_so_build = _ms_so._build_hourly_maps
for _ms_args, _ms_want in (
    (("sensor.t", "°C", "°F", 0.0, "°C"), 0.0),
    (("sensor.t", "°F", "°C", 32.0, "°C"), 0.0),
    (("sensor.e", "Wh", "kWh", 1500.0, "kWh"), 1.5),
    (("sensor.p", "W", "kW", 1500.0, "kW"), 1.5),
    (("sensor.t", "°C", "°C", 4.0, "°C"), 4.0),
    (("sensor.e", "kWh", "kWh", 1.5, "kWh"), 1.5),
    (("sensor.p", "kW", "kW", 1.5, "kW"), 1.5),
):
    _ms_got = _ms_series(*_ms_args)
    R.check(f"{_ms_args[3]} stored in {_ms_args[1]}, shown in {_ms_args[2]}, is read as {_ms_want} {_ms_args[4]}",
            _ms_got is not None and abs(_ms_got - _ms_want) < 1e-9, repr(_ms_got))

R.section("R12 money: scenario backfill guards")


_MS_FLAT = _br_ec.EntryConfig.from_mapping({"scenario_savings_enabled": True, "scenario_template": "flat"})
_MS_CTX = _ms_ss.BackfillContext(_MS_FLAT, _MsFees(), _MsNs(get_comfort_temp=lambda _h: 21.0),
                                 ThermalModel(_BrTP()))
_ms_got = _ms_ss.backfill_from_hourly(_MsLedger(), _MS_CTX, {"scenario_currency": "USD"}, {}, _MS_NOW)
R.check("a flat-price scenario needs no price entity: a foreign code in the hourly data is ok",
        _ms_got == "ok", _ms_got)


def _ms_backfill_month(month_start: datetime, kwh_each: float) -> _MsLedger:
    ledger = _MsLedger()
    ledger.add(month_start, "savings_baseline", kwh=10.0, sek=10.0)
    ledger.add(month_start, "savings_actual", kwh=8.0, sek=8.0)
    for _n in range(4):
        ledger.observe_meta_mean(month_start, _MS_SETTLED, 1.0)
    stamps = [int((month_start + timedelta(hours=n)).timestamp()) for n in range(4)]
    hourly = {"actual_kwh": dict.fromkeys(stamps, kwh_each), "outdoor_temp": dict.fromkeys(stamps, 0.0)}
    month = month_start.strftime("%Y-%m")
    _ms_ss.backfill_from_hourly(ledger, _MS_CTX, hourly, {month: month_start + timedelta(hours=4)}, _MS_NOW)
    return ledger


try:
    _ms_got = _ms_backfill_month(_ms_dec, 0.0).line("2026-12", "scenario_actual")["kwh"]
except ZeroDivisionError as err:
    _ms_got = repr(err)
R.check("savings energy with zero entity energy every covered hour books 0, not a division",
        _ms_got == 0.0, repr(_ms_got))
_ms_closed = _ms_backfill_month(datetime(2026, 11, 1, tzinfo=timezone.utc), 1.0)
R.check("a closed month is stamped with no eligible hours (the open month is)",
        _ms_closed.meta_mean("2026-11", "scenario_eligible_hours") is None
        and _ms_backfill_month(_ms_dec, 1.0).meta_mean("2026-12", "scenario_eligible_hours") == 4.0, "")

_ms_led = _MsLedger()
_ms_led.add(_ms_dec, "savings_comfort", kwh=5.0, sek=5.0)
_ms_led.add(_ms_dec, "scenario_comfort", kwh=1.0, sek=1.0)
_ms_got = _ms_ss._pre_cutoff_context(_ms_led, "2026-12", _ms_led.months["2026-12"], 1, "2026-12")[3][2]
R.check("with no live scenario hours a booked comfort line is not subtracted from the pre-cutoff total",
        _ms_got == 5.0, repr(_ms_got))

R.section("R12 money: the settlement's boundaries (mutation sites)")
from heatpump_optimizer import ledger as _mb_l  # noqa: E402
from heatpump_optimizer import narrative as _mb_nar  # noqa: E402
from heatpump_optimizer import optimizer as _mb_om  # noqa: E402
from heatpump_optimizer import pv as _mb_pv  # noqa: E402
from heatpump_optimizer import scenario_offer as _mb_so  # noqa: E402
from heatpump_optimizer import scenario_savings as _mb_ss  # noqa: E402
from heatpump_optimizer import slot_drivers as _mb_sd  # noqa: E402
import numpy as _mb_np  # noqa: E402
from plants import _ms_line, _ms_pending, _ms_settle, _ms_t  # noqa: E402


def _mb_try(call):
    try:
        return call()
    except Exception as err:  # noqa: BLE001 - a raise fails the one check
        return repr(err)


_mb_unpriced = _ms_pending(_ms_t, [(_ms_t, None, 0.2, None)])
_mb_got = _mb_try(lambda: _mb_l.interval_paid_price(_mb_unpriced, _mb_l.interval_parts(_mb_unpriced, 0.5), 1.0))
R.check("an interval with no spot has no paid price", _mb_got is None, repr(_mb_got))

_mb_led = _mb_l.MonthlyLedger()
_mb_got = _mb_try(lambda: _mb_led.add_savings_settlement(_ms_t, baseline_kw=2.0, actual_kwh=0.0, spot=1.0, dt=0.0))
R.check("a settlement of no time books without dividing by it", _mb_got is True, repr(_mb_got))
_mb_led = _mb_l.MonthlyLedger()
_mb_led.add_savings_settlement(_ms_t, baseline_kw=2.0, actual_kwh=2.0, spot=1.0, dt=1.0, planned_kw=1.0,
                               terms=_mb_l.SettleTerms(wood_free=True))
R.check("an interval wood did not heat books the wood-free pair",
        [_mb_led.line("2026-01", n)["kwh"] for n in _mb_l.SAVINGS_WOOD_FREE_LINES] == [1.0, 2.0])

_mb_led = _mb_l.MonthlyLedger()
_mb_led.add(_ms_t, "spot", kwh=1e-6, sek=1e-6)
R.check("exactly 1e-6 kWh bought is energy, not a residue", _mb_led.metered_energy("2026-01")["kwh"] == 1e-6)

_mb_c = _mb_try(lambda: _ms_settle(_ms_pending(_ms_t, [(_ms_t, None, 0.2, None)], pv_surplus_kw=1.0,
                                               pv_export_price=0.5), 0.5))
R.check("a covered interval with no spot still charges the fee on what was bought",
        _ms_line(_mb_c, "grid_fee")["sek"] == _ms_line(_mb_c, "grid_fee")["kwh"] * 0.2
        and _ms_line(_mb_c, "grid_fee")["kwh"] > 0, repr(_ms_line(_mb_c, "grid_fee")))
_mb_c = _ms_settle(_ms_pending(_ms_t, [(_ms_t, 0.3, 0.1, None)], pv_surplus_kw=0.0, pv_export_price=0.5), 0.5)
_mb_fee = _ms_line(_mb_c, "grid_fee")
R.check("with nothing covered the fee line is the bought kWh at the fee, to the bit, and no unnamed line exists",
        _mb_fee["sek"] == _mb_fee["kwh"] * 0.1 and "" not in _mb_c._ledger.months["2026-01"]["lines"],
        repr(_mb_fee))

_mb_led = _mb_l.MonthlyLedger()
_mb_part = _mb_l.interval_parts(_ms_pending(_ms_t, [(_ms_t, 0.3, 0.1, None)]), 0.5)[0]
_mb_l.book_metered(_mb_led, _mb_part, _mb_l.Metered(2.0, 0.0, 0.0, ("immersion", 0.5), 4.0), 1.0, {})
R.check("the resistive carve-out is booked on its own line, at spot",
        _mb_led.line("2026-01", "immersion") == {"kwh": 0.5, "sek": 0.5 * 0.3}, repr(_mb_led.months))

for _mb_cov, _mb_want in ((1.0, [("solar_surplus", 2.0)]), (0.0, [("scheduled", 2.0)])):
    _mb_got = _mb_l.explain_metered(2.0, 0.0, space_reason="solar_surplus", dhw_reason=None, covered=_mb_cov)
    R.check(f"a solar step covered {_mb_cov} narrates one reason, with no empty share",
            _mb_got == _mb_want, repr(_mb_got))

_mb_got = _mb_try(lambda: _mb_nar.group_by_reason([1.0, 1.0], [1.0, 1.0], ["solar_surplus"] * 2, 1.0, [1.0], 0.5))
R.check("a step past the covered list is narrated as bought",
        isinstance(_mb_got, dict) and _mb_got["solar_surplus"]["kwh"] == 1.0 and _mb_got["scheduled"]["kwh"] == 1.0,
        repr(_mb_got))
_mb_got = _mb_nar.group_by_reason([1e-9], [1.0], ["solar_surplus"], 1.0, [0.0], 0.5)
R.check("a bought remainder of exactly 1e-9 kWh is not narrated", "scheduled" not in _mb_got, repr(_mb_got))

_mb_got = _mb_try(lambda: _mb_pv.paid_price(
    _mb_np.array([float("inf"), 1.0]), 0.5, _mb_np.array([1.0, 1.0]), _mb_np.array([0.0, 1.0])).tolist())
R.check("an uncovered step's price is itself even where it is not finite", _mb_got == [float("inf"), 0.5],
        repr(_mb_got))

_mb_got = [_mb_try(lambda m=m: _mb_so._row_unit(m, "sensor.x")) for m in ({}, {"sensor.x": (1, "text")})]
R.check("a series with no or unreadable metadata has no unit", _mb_got == [None, None], repr(_mb_got))
_mb_got = asyncio.run(_mb_so.async_validate_scenario_input(SimpleNamespace(hass=FakeHass()), {}, {}))
R.check("a scenario step left off validates to no errors", _mb_got == {}, repr(_mb_got))


def _mb_spread(pre, cov):
    led = _mb_l.MonthlyLedger()
    memo = [dict(cov) for _ in range(3)]
    _mb_ss._apply_backfilled_totals(led, _ms_t, "2026-01", [(1.0, 1.0, 0.0)] * 2, 2.0, pre, memo)
    return led


for _mb_pre, _mb_cv, _mb_want, _mb_label in (
    ((4.0, 4.0, 0.0), {"kwh": 0.0, "sek": 5.0}, 4.0, "no covered kWh leaves the SEK as priced"),
    ((0.0, 4.0, 0.0), {"kwh": 1.0, "sek": 1.0}, 0.0, "no pre-cutoff kWh spreads no cover"),
    ((4.0, 4.0, 0.0), {"kwh": 1.0, "sek": 1.0}, None, "covered SEK is shared by the kWh spread"),
):
    _mb_got = _mb_try(lambda: _mb_spread(_mb_pre, _mb_cv))
    _mb_line = _mb_got if isinstance(_mb_got, str) else _mb_got.line("2026-01", "scenario_baseline")
    if _mb_want is None:
        _mb_want = _mb_line["kwh"] * 0.75 + 1.0 * min(1.0, _mb_line["kwh"] / 4.0)
    R.check(_mb_label, not isinstance(_mb_line, str) and abs(_mb_line["sek"] - _mb_want) < 1e-9
            and "scenario_comfort" not in _mb_got.months["2026-01"]["lines"], repr(_mb_line))
_mb_led = _mb_l.MonthlyLedger()
_mb_ss._apply_backfilled_totals(_mb_led, _ms_t, "2026-01", [(1.0, 0.0, 0.0)] * 2, 2.0, (4.0, 4.0, 0.0),
                                [{"kwh": 1.0, "sek": 1.0} for _ in range(3)])
_mb_got = _mb_led.line("2026-01", "scenario_actual")
R.check("a line that spreads no kWh takes none of the covered SEK", _mb_got == {"kwh": 0.0, "sek": 0.0}, repr(_mb_got))

_mb_led = _mb_l.MonthlyLedger()
_mb_led.add(_ms_t, "savings_baseline" + _mb_l.COVERED_SUFFIX, kwh=3.0, sek=3.0)
_mb_led.add(_ms_t, "scenario_baseline" + _mb_l.COVERED_SUFFIX, kwh=1.0, sek=1.0)
_mb_got = _mb_ss._pre_covered(_mb_led, "2026-01", 0.0)[0]
R.check("with no live hours the covered memo is all pre-cutoff", _mb_got == {"kwh": 3.0, "sek": 3.0}, repr(_mb_got))

_mb_got = [bool(_mb_sd.stores_heat([0.0, r], 1)[0]) for r in (0.01, 0.015)]
R.check("a step stores heat only above 0.01 K of rise", _mb_got == [False, True], repr(_mb_got))
_mb_got = [bool(_mb_sd.solar_steps([s], [0.0], 1)[0]) for s in (1e-6, 2e-6)]
R.check("a surplus of 1e-6 kW or less makes no solar step", _mb_got == [False, True], repr(_mb_got))

# (capped, uncapped, thermostat heat cost, end cost, held over) -> the start's side.
_mb_held = _mb_om._held_reference
_mb_om._held_reference = lambda *_a: None
for _mb_row, _mb_want in (
    ((-10.0, -6.0, 2.0, 1.0, 0.0), -2.0), ((-6.0, -10.0, 20.0, 1.0, 0.0), -10.0),
    ((-10.0, -10.0, 20.0, 1.0, -7.0), -3.0), ((-10.0, -10.0, 0.0, -3.0, 0.0), -3.0),
    ((-10.0, -10.0, 20.0, -3.0, -10.0), -3.0),
):
    _mb_cap, _mb_unc, _mb_base, _mb_end, _mb_over = _mb_row
    _mb_self = SimpleNamespace(
        model=None, target=21.0, config=SimpleNamespace(dt_hours=1.0),
        _deferred_energy_cost=lambda *_a, caps=None, _u=_mb_unc, _c=_mb_cap, **_k: _u if caps is None else _c)
    _mb_got = _mb_try(lambda: _mb_om.HeatPumpOptimizer._start_gap_cost(
        _mb_self, None, None, None, None, None, {}, None, _mb_base, _mb_om.EndGap(_mb_end, _mb_over)))
    R.check(f"the start gap of {_mb_row} is {_mb_want}", _mb_got == _mb_want, repr(_mb_got))
_mb_om._held_reference = _mb_held

_mb_prices = _mb_np.ones(24)
_mb_prices[-1] = 2.0
_mb_got = _mb_om.classify_space_steps(
    _mb_np.full(24, 2.0), _mb_prices, 21.0 + 0.05 * _mb_np.arange(25), _mb_np.full(24, 18.0),
    _mb_np.array([1.0] * 14 + [1.5] * 10), None, 24,
    outlook=_mb_sd.WeatherOutlook(_mb_np.zeros(24), _mb_np.full(24, 21.0), 1.0))
R.check("a step priced exactly at the cheap cut, under a dearer one, is cheap, not pre-heating",
        _mb_got[5] == "cheap_price", repr(_mb_got[:6]))

def _hah(needs, factors=None, *, target=20.0, outdoor=True):
    """``harsher_ahead`` over hourly steps whose heat need at factor 1 is ``needs`` (below 0: warmer than target)."""
    n = len(needs)
    out = _hah_np.array([target - need for need in needs]) if outdoor else None
    found = _hah_drivers.harsher_ahead(
        _hah_np.ones(n) if factors is None else _hah_np.array(factors), out, _hah_np.full(n, target), n, 1.0)
    return [i for i, ahead in enumerate(found) if ahead]


import numpy as _hah_np
from heatpump_optimizer import slot_drivers as _hah_drivers

_hah_rows = {
    "no outdoor forecast": (_hah([1.0, 9.0], outdoor=False), []),
    "factors shorter than the horizon": (_hah([1.0, 1.0, 1.0], [1.0, 1.0]), []),
    "factors longer than the horizon": (_hah([1.0, 1.0], [1.0, 2.0, 9.0]), [0]),
    "a warm day does not lower the mean need": (_hah([20.0, 20.0, 20.0, 20.0, 1.0, 1.5, -30.0, -30.0]), []),
    "a warmer-than-target step needs nothing": (_hah([-10.0, -5.0]), []),
    "no need at all is no rise": (_hah([0.0, 0.0]), []),
}
R.check(
    "harsher weather ahead is a rise over the larger of this step's need and the horizon's mean, warm steps needing 0",
    all(got == want for got, want in _hah_rows.values()),
    f"{_hah_rows}",
)

R.section("D12-s3-04: a pump whose minimum is above 0.8 of nameplate runs hot water at that minimum")

from dataclasses import replace as _pl_replace  # noqa: E402

import numpy as np  # noqa: E402

from heatpump_optimizer import dhw_charges as _bl_dc  # noqa: E402
from plants import _BL_N, _bl_build, _bl_params, _bl_planner  # noqa: E402

_RL_MINS = (1.0, 2.0, 3.5, 4.0)
_rl_runs = [_bl_dc.run_levels(4.0, low, False, None, None)[0] for low in _RL_MINS]
R.check(
    "a 4 kW pump's hot-water run is at or over its floor at every minimum, so the commit never gives up on it",
    sum(run < low for run, low in zip(_rl_runs, _RL_MINS)) == 0,
    f"runs {_rl_runs}",
)
R.check(
    "the run is 0.8 of nameplate or the minimum, whichever is higher",
    _rl_runs == [3.2, 3.2, 3.5, 4.0],
    f"runs {_rl_runs}",
)
_rl_capped = _bl_dc.run_levels(4.0, 3.5, False, [3.3], None)[0]
R.check("a 3.3 kW cap still bounds a 3.5 kW-minimum pump's run", _rl_capped == 3.3, f"run {_rl_capped}")

_rl_planner = _bl_planner(_pl_replace(_bl_params(0.0), min_electrical_power=3.5, max_electrical_power=4.0),
                          charge_runs=_bl_dc.ChargeRuns(0.5, False, True))
_rl_plan = _bl_build(_rl_planner, np.zeros(_BL_N), p_max=4.0)[0]
_rl_on = _rl_plan[_rl_plan > 1e-6]
R.check(
    "at a 3.5 kW minimum every planned charging step runs at 3.5 kW or more",
    _rl_on.size > 0 and float(_rl_on.min()) >= 3.5 - 1e-9,
    f"{_rl_on.size} charging steps, lowest {float(_rl_on.min()) if _rl_on.size else 0.0:.3f} kW",
)

# --- D6-s4-01/cheap-hours-mean: the Driving grade's drivers split a day's
# energy on that day's mean price, which is known only once the day is whole.
# Four one-hour prices with the mean 3.0: 3 kWh bought at 1.0 save 6 against
# the mean, and 1 kWh at 6.0 loses 3. So 3 of 12 are saved and the grade clips
# to 100. The drivers are +200 and -100 in whatever order the hours came.
import json as _dgs_json  # noqa: E402
from heatpump_optimizer import driving_grade as _dgs  # noqa: E402
from heatpump_optimizer.store_schema import admitted as _dgs_admitted  # noqa: E402

_DGS_HOURS = ((1.0, 3.0), (2.0, 0.0), (3.0, 0.0), (6.0, 1.0))


def _dgs_admit(part):
    return _dgs_admitted("ledger", {"score_day": part})


def _dgs_grade(book):
    drivers: dict[str, float] = {}
    grade = _dgs.fold(drivers, None, book, book["spot_sum"] / book["spot_h"])
    return grade, {row["code"]: round(row["points"], 6) for row in _dgs.published(drivers, grade)}


def _dgs_day(hours, step=1.0, book=None):
    for spot, kwh in hours:
        for _ in range(round(1 / step)):
            book = _dgs.tally(book or {"day": "2026-07-31"}, kwh * step, kwh * step * spot, spot, step)
    return book


_dgs_want = (100.0, {"cheap_hours": 200.0, "dear_hours": -100.0, "earlier_days": 0.0})
_dgs_got = {
    "dear last": _dgs_grade(_dgs_day(_DGS_HOURS)),
    "dear first": _dgs_grade(_dgs_day(_DGS_HOURS[::-1])),
    "quarters": _dgs_grade(_dgs_day(_DGS_HOURS, step=0.25)),
}
R.check("the Driving drivers split a day on the day's mean price, whatever order its prices came in",
        all(got == _dgs_want for got in _dgs_got.values()), f"{_dgs_got}")
_dgs_flat = _dgs_grade(_dgs_day([(spot, 1.0) for spot, _kwh in _DGS_HOURS]))
R.check("null control: energy bought flat through the same prices grades 0 with both drivers at 0",
        _dgs_flat == (0.0, {"cheap_hours": 0.0, "dear_hours": 0.0, "earlier_days": 0.0}), f"{_dgs_flat}")
_dgs_at_mean = _dgs.day_drivers({"kwh": 2.0, "sek": 5.0, "bought": {"1.0": [1.0, 1.0], "3.0": [1.0, 4.0]}}, 3.0, 1.0)
R.check("energy bought at exactly the day's mean price is on the dear side, what it paid over that price included",
        _dgs_at_mean == {"cheap_hours": 2.0, "dear_hours": -1.0}, f"{_dgs_at_mean}")
_dgs_absent = _dgs.day_drivers({"sek": -1.0, "bought": {"-1.0": [1.0, -1.0]}}, 1.0, 1.0)
R.check("a book without its energy total reads it as 0, never as a kWh nobody bought",
        _dgs_absent == {"cheap_hours": 2.0, "dear_hours": 0.0}, f"{_dgs_absent}")
_dgs_paid = _dgs_grade(_dgs_day(((-1.0, 2.0), (2.0, 0.0), (5.0, 1.0))))
R.check("a paid negative-price hour is bought below the day's mean, its signed SEK included",
        _dgs_paid[1]["cheap_hours"] > 100.0 > 0.0 > _dgs_paid[1]["dear_hours"], f"{_dgs_paid}")

# A restart mid-day: the book rides the store as JSON, and the day goes on.
_dgs_half = _dgs.stored_book(_dgs_json.loads(_dgs_json.dumps(_dgs_day(_DGS_HOURS[:2]))), _dgs_admit)
R.check("a day restarted half way splits as the unbroken day does",
        _dgs_grade(_dgs_day(_DGS_HOURS[2:], book=_dgs_half)) == _dgs_want, f"{_dgs_half}")
# The previous release's book kept no prices: only its split was stored, on the
# running mean. The grade stands, and what no price accounts for is no driver's.
_dgs_old = _dgs.stored_book({"day": "2026-07-31", "kwh": 3.0, "sek": 3.0, "spot_sum": 3.0, "spot_h": 2.0,
                             "kwh_lo": 0.0, "sek_lo": 0.0, "free_streak": 0.0}, _dgs_admit)
_dgs_up = _dgs_grade(_dgs_day(_DGS_HOURS[2:], book=_dgs_old))
R.check("a day begun under the previous release keeps its grade, and reads its unpriced energy as earlier",
        _dgs_up == (100.0, {"cheap_hours": 0.0, "dear_hours": -100.0, "earlier_days": 200.0}), f"{_dgs_up}")
_dgs_cells = {"1.0": [0.5, 0.5]}
_dgs_bad = {name: _dgs.stored_book({"day": "2026-07-31", "kwh": 3.0, "sek": 3.0, "bought": bad}, _dgs_admit)
            for name, bad in {
                "short": {**_dgs_cells, "2.0": [1.0]}, "text": {**_dgs_cells, "2.0": [1.0, "x"]},
                "scalar": {**_dgs_cells, "2.0": 1.0}, "map": {**_dgs_cells, "2.0": {"0": 1.0, "1": 1.0}},
                "price": {**_dgs_cells, "dear": [1.0, 1.0]}, "negative": {**_dgs_cells, "2.0": [-1.0, 1.0]},
            }.items()}
R.check("an unreadable price in the stored book costs that price alone",
        all(book.get("bought") == _dgs_cells and book["kwh"] == 3.0 for book in _dgs_bad.values()), f"{_dgs_bad}")
R.check("a stored book whose prices are no map keeps its energy and drops them",
        all("bought" not in _dgs.stored_book({"day": "2026-07-31", "kwh": 3.0, "sek": 3.0, "bought": bad}, _dgs_admit)
            for bad in ([1.0], "x", None, 1.0)))
_dgs_first = _dgs_day(_DGS_HOURS[:1])
_dgs_next = _dgs.tally(_dgs_first, 1.0, 1.0, 1.0, 1.0)
R.check("tally books in a new book: the one it was given keeps its prices",
        (_dgs_first["bought"], _dgs_next["bought"]) == ({"1.0": [3.0, 3.0]}, {"1.0": [4.0, 4.0]}), f"{_dgs_first}")


# ---------------------------------------------------------------------------
# R12-SEAM-services-repairs-F: notices across a reload, a refusal's cause, the
# windows' one overlap rule, and the set-point entity's own maximum.
# ---------------------------------------------------------------------------
R.section("R12-SEAM-services-repairs-F: services and repairs")

import ast as _sf_ast  # noqa: E402
import json as _sf_json  # noqa: E402
import logging as _sf_logging  # noqa: E402
from datetime import datetime as _sf_dt, timedelta as _sf_td, timezone as _sf_tz  # noqa: E402
from pathlib import Path as _sf_Path  # noqa: E402
from types import SimpleNamespace as _SfNS  # noqa: E402
from harness import FakeEntry as _SfEntry, FakeHass as _SfHass, FakeState as _SfState  # noqa: E402
from plants import _LC_DATA as _SF_LC  # noqa: E402
from homeassistant.exceptions import HomeAssistantError as _SfError, ServiceValidationError as _SfInvalid  # noqa: E402
from heatpump_optimizer import config_flow as _sf_flow, issues as _sf_issues  # noqa: E402
from heatpump_optimizer import repairs as _sf_repairs, services as _sf_svc  # noqa: E402
from heatpump_optimizer import setpoint_check as _sf_sp, solve_gate as _sf_gate, topology as _sf_topo  # noqa: E402
from heatpump_optimizer import coordinator as _sf_coordinator, heat_curve as _sf_curve  # noqa: E402
from heatpump_optimizer import fault_hold as _sf_fault_hold, inputs as _sf_inputs, notifier as _sf_notifier, pump_arbiter as _sf_arb, wood_fuel as _sf_wood  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters as _SfParams  # noqa: E402
from heatpump_optimizer import legionella_notices as _sf_notices, supply_hold as _sf_supply  # noqa: E402
import re as _sf_re  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _SfCoord  # noqa: E402

_SF_EN = _sf_json.loads((_sf_Path(_sf_svc.__file__).parent / "strings.json").read_text("utf-8"))


def _sf_coord(states=None, entry_id="sf", hass=None, **data):
    hass = hass or _SfHass(states or {})
    if not hasattr(hass, "issues"):
        hass.issues = []
    return _SfCoord(hass, _SfEntry(data={**_SF_LC, **data}, entry_id=entry_id))


def _sf_up(hass):
    return sorted(notice_key(i[1]) for i in getattr(hass, "issues", []))


def _sf_refusal(call):
    """(translation key, placeholders, str) of what ``call`` raises, or None."""
    try:
        _fl_aio.run(call)
    except (_SfError, _SfInvalid) as err:
        return err.translation_key, dict(err.translation_placeholders or {}), str(err)
    return None


# -- D6-s6-03, D10-s2-02: a notice belongs to the entries that hold it --------------
_SF_CHANGED = ("price_feed_stale", "pump_mode_unreadable", "dhw_legionella_off_step", "dhw_legionella_overdue",
               "dhw_legionella_mode_blocked", "dhw_disinfection_write_failed", "pump_write_ignored", "pump_mode_cooling",
               "pump_mode_cooling_kept")
_sf_one = _sf_coord(entry_id="a")
_sf_other = _sf_coord(entry_id="b", hass=_sf_one.hass)
for _sf_id in _SF_CHANGED:
    _sf_issues.set_issue(_sf_one.hass, _sf_id, True, entry_id="a")
_sf_issues.set_issue(_sf_one.hass, "dhw_legionella_unreachable", True, persistent=True, entry_id="a")
_sf_up_before = _sf_up(_sf_one.hass)
_sf_other._release_registrations()
_sf_issues.clear_unraised(_sf_one.hass, "b")
_sf_up_other = _sf_up(_sf_one.hass)
_sf_one._release_registrations()
_sf_up_released = _sf_up(_sf_one.hass)
_sf_issues.set_issue(_sf_one.hass, "pump_write_ignored", True, entry_id="a")
_sf_issues.clear_unraised(_sf_one.hass, "a")
_sf_up_stands = _sf_up(_sf_one.hass)
_sf_one._release_registrations()
_sf_issues.clear_unraised(_sf_one.hass, "a")
R.check(
    "D6-s6-03: after an entry's release its next settled cycle clears each notice a restart would drop, and keeps the "
    "persistent one; another entry's clears none of them",
    len(_sf_up_before) == 10 and _sf_up_other == _sf_up_before
    and _sf_up(_sf_one.hass) == ["dhw_legionella_unreachable"],
    f"{_sf_up_before} {_sf_up_other} {_sf_up(_sf_one.hass)}",
)
R.check(
    "D10-s2-72: the release itself clears nothing, and a notice the next load raises again stands",
    _sf_up_released == _sf_up_before and _sf_up_stands == ["dhw_legionella_unreachable", "pump_write_ignored"],
    f"{_sf_up_released} {_sf_up_stands}",
)


def _sf_ids(hass):
    return sorted([i[1] for i in getattr(hass, "issues", [])])


def _sf_unload(disabled):
    """``(registry deletes, notices left)`` of unloading an entry that holds a plan breach, a changed-state and two persistent notices."""
    coord, deletes = _sf_coord(entry_id="u"), []
    coord.entry.runtime_data, coord.entry.disabled_by = coord, "user" if disabled else None
    for issue_id, keep in (("plan_below_comfort_floor", False), ("pump_write_ignored", False),
                           ("dhw_legionella_unreachable", True), ("solve_failures", True)):
        _sf_issues.set_issue(coord.hass, issue_id, True, persistent=keep, entry_id="u")
    real = _sf_issues.ir.async_delete_issue
    _sf_issues.ir.async_delete_issue = lambda hass, domain, issue_id: (deletes.append(issue_id), real(hass, domain, issue_id))
    try:
        _fl_aio.run(_pb_package.async_unload_entry(coord.hass, coord.entry))
    finally:
        _sf_issues.ir.async_delete_issue = real
    return sorted(deletes), _sf_ids(coord.hass)


_sf_kept = ["dhw_legionella_unreachable_u", "solve_failures_u"]
_sf_judged = ["plan_below_comfort_floor_u", "pump_write_ignored_u"]
_sf_unloads = {off: _sf_unload(off) for off in (False, True)}
R.check(
    "D10-s2-72: an unload deletes no notice, so an ignored one stays ignored over a reload; an entry switched off "
    "takes down what no later cycle will judge",
    _sf_unloads == {False: ([], sorted(_sf_kept + _sf_judged)), True: (_sf_judged, _sf_kept)}, f"{_sf_unloads}",
)

_sf_h = _SfHass({})
for _sf_by in ("a", "b"):
    _sf_issues.set_issue(_sf_h, "cop_degradation", True, persistent=True, placeholders={"of": _sf_by}, entry_id=_sf_by)
_sf_issues.set_issue(_sf_h, "scenario_external_offer", True)
_sf_two_up = {i[1]: i[2]["translation_placeholders"].get("of") for i in _sf_h.issues}
_sf_issues.clear_issue(_sf_h, "cop_degradation", "b")
_sf_one_up = _sf_ids(_sf_h)
_sf_issues.set_issue(_sf_h, "cop_degradation", True, persistent=True, entry_id="b")
_sf_issues._STANDING.pop(_sf_h)  # a restart: the registry's rows come back, this module's memory does not
_sf_issues.withdraw(_sf_h, "a")
R.check(
    "D10-s2-71: two entries' same notice is two, each with its own values, and a clear takes down one entry's",
    _sf_two_up == {"cop_degradation_a": "a", "cop_degradation_b": "b", "scenario_external_offer": None}
    and _sf_one_up == ["cop_degradation_a", "scenario_external_offer"], f"{_sf_two_up} {_sf_one_up}",
)
R.check(
    "D10-s2-01: a deleted entry's notices go with it, one raised before the last restart too; another entry's and the "
    "domain's stay",
    _sf_ids(_sf_h) == ["cop_degradation_b", "scenario_external_offer"], f"{_sf_ids(_sf_h)}",
)


def _sf_upgraded(entry_ids):
    """What an upgrade from a release that named no entry leaves in the registry, a disabled entry beside them."""
    hass = _SfHass({})
    hass.config_entries.entries[:] = [FakeEntry(entry_id=e) for e in (*entry_ids, "off")]
    hass.config_entries.entries[-1].disabled_by = "user"
    for issue_id in ("dhw_legionella_unreachable", "dhw_disinfection_switch_lost_switch.x", "dhw_disinfection_switch_lost_switch.y_off"):
        _sf_issues.set_issue(hass, issue_id, True, persistent=True, translation_key="k", placeholders={"reached": "51.0"})
    _sf_issues.set_issue(hass, "scenario_external_offer", True)
    for _ in range(2):  # each start asks
        _sf_issues.adopt(hass)
    return {i[1]: (i[2]["translation_key"], i[2]["translation_placeholders"], i[2].get("is_persistent")) for i in hass.issues}


_sf_said = ("k", {"reached": "51.0"}, True)
_sf_adopted = {ids: _sf_upgraded(ids) for ids in (("a",), ("a", "b"))}
R.check(
    "an upgrade hands each enabled entry a persistent notice that named none, once, with its text; the domain's own "
    "and a disabled entry's stay",
    _sf_adopted == {ids: {
        "dhw_disinfection_switch_lost_switch.y_off": _sf_said,
        "scenario_external_offer": ("scenario_external_offer", {}, None),
        **{f"{key}_{e}": _sf_said for e in ids for key in ("dhw_legionella_unreachable", "dhw_disinfection_switch_lost_switch.x")},
    } for ids in (("a",), ("a", "b"))}, f"{_sf_adopted}",
)


def _sf_answered():
    """Which of two old notices, the first ignored by the user, an upgrade leaves ignored."""
    hass = _SfHass({})
    hass.config_entries.entries[:] = [FakeEntry(entry_id="a")]
    for issue_id in ("grid_fee_sign", "cop_degradation"):
        _sf_issues.set_issue(hass, issue_id, True, persistent=True)
    _sf_issues.ir.async_ignore_issue(hass, "heatpump_optimizer", "grid_fee_sign", True)
    _sf_issues.adopt(hass)
    return {key: row.dismissed_version is not None for (_d, key), row in _sf_issues.ir.async_get(hass).issues.items()}


R.check("an upgrade carries the user's answer over: an ignored notice stays ignored, and only that one",
        _sf_answered() == {"grid_fee_sign_a": True, "cop_degradation_a": False}, f"{_sf_answered()}")


def _sf_borne_out(stands):
    """The adopted notices left once an entry has read stores in which each latch stands, or none does."""
    coord = _sf_coord(entry_id="l", dhw_enabled=True, dhw_tank_volume=200.0, dhw_legionella_enabled=True,
                      heat_pump_power_entity="sensor.p", heat_pump_thermal_power_entity="sensor.q")
    for issue_id in ("accuracy_drift", "cop_degradation", "freq_watchdog", "dhw_disinfection_switch_lost_switch.x"):
        _sf_issues.set_issue(coord.hass, issue_id, True, persistent=True, entry_id="l")
    coord._learned.cop_health_cusum.tripped = coord._snapshot_ring.alarmed = coord._freq_fallback = stands

    async def learned():
        """The document holds the latches set above."""

    async def record():
        return {"disinfection_lost": ["switch.x"] if stands else []}
    coord._learned.async_load, coord._legionella.store.async_load = learned, record
    for load in (_sf_coordinator._async_start_learned(coord), coord._async_load_snapshots(), coord._legionella.async_load()):
        _fl_aio.run(load)
    return _sf_up(coord.hass)


_sf_borne = {stands: _sf_borne_out(stands) for stands in (True, False)}
R.check(
    "a notice handed to an entry whose own stores do not bear it out goes when they are read; null control: one whose "
    "latch stands stays",
    _sf_borne == {True: ["accuracy_drift", "cop_degradation", "dhw_disinfection_switch_lost_switch.x", "freq_watchdog"], False: []},
    f"{_sf_borne}",
)

#: How a notice outlives a reload, by its key or the longest stem of it: "cycle", each cycle has the evidence;
#: "stored", the evidence or the notice itself is stored; "domain", no entry's; else the word that keeps it.
_SF_LIVES = {
    **dict.fromkeys((
        "combi_store_layered", "dhw_disinfection_write_failed", "dhw_legionella_above_setpoint", "dhw_legionella_mode_blocked",
        "dhw_legionella_off_step", "dhw_minimum_above_start", "dhw_setpoint_below_disinfection", "dhw_setpoint_maximum_too_low",
        "emitter_kind_unknown", "plan_below_comfort_floor", "plan_below_hot_water_floor", "price_currency_mismatch",
        "price_feed_stale", "price_unit_unrecognised", "pump_fault_hold", "quiet_silent_not_enforced", "space_setpoint_unreadable"), "cycle"),
    **dict.fromkeys((
        "accuracy_drift", "comfort_band_contradiction", "cop_degradation", "dhw_disinfection_switch_lost", "dhw_legionella_overdue",
        "dhw_legionella_unreachable", "dhw_legionella_unverified", "freq_watchdog", "grid_fee_magnitude", "grid_fee_sign",
        "house_cold", "cold_unwatched", "setup_check", "solve_failures", "valve_target_above_comfort"), "stored"),
    "scenario_external_offer": "domain", "store_version": "domain",
    "dhw_disinfection_reverted": '"dhw_disinfection_reverted"', "floor_return_silent": "ISSUE_FLOOR_RETURN_SILENT",
    "no_plan_after_start": "ISSUE_UNPLANNED", "pump_mode_cooling": "ISSUE_COOLING", "pump_mode_cooling_kept": "ISSUE_RETURN",
    "pump_mode_unreadable": '"pump_mode_unreadable"', "pump_write_ignored": "ISSUE_IGNORED",
}
_sf_pkg = "".join(f.read_text("utf-8") for f in _sf_Path(_sf_svc.__file__).parent.glob("*.py"))
_sf_stem = {key: max((s for s in _SF_LIVES if key == s or key.startswith(f"{s}_")), key=len, default=None) for key in _SF_EN["issues"]}
_sf_keeps = {how for how in _SF_LIVES.values() if how not in ("cycle", "stored", "domain")}
R.check(
    "reload census: every notice says how it outlives a reload, none is listed in vain, and each whose evidence takes "
    "longer than a cycle has a writer that keeps it",
    None not in _sf_stem.values() and set(_sf_stem.values()) == set(_SF_LIVES) and len(_sf_keeps) == 7
    and all(_sf_re.search(rf"\bkeep\([\w.]+, {how}, ", _sf_pkg) for how in _sf_keeps),
    f"{[k for k, v in _sf_stem.items() if v is None]} {set(_SF_LIVES) - set(_sf_stem.values())} "
    f"{[h for h in _sf_keeps if not _sf_re.search(rf'{chr(92)}bkeep{chr(92)}([{chr(92)}w.]+, {h}, ', _sf_pkg)]}",
)


_SF_SLOTS = {"space_setpoint_entity": "number.space", "dhw_setpoint_entity": "number.dhw"}


class _SfPump:
    """An arbiter's coordinator with ``config``'s slots."""

    def __init__(self, hass, config=_SF_SLOTS):
        self.hass, self.entry, self.config = hass, FakeEntry(entry_id="k"), config

    def arbiter_inputs(self):
        return _SfNS(hass=self.hass, config=self.config, entry_id="k")


def _sf_hold(pump, taken):
    """One pass over the writes the pump took: ``taken`` by slot."""
    now, real = _sf_dt(2026, 1, 15, 6, tzinfo=_sf_tz.utc), (_sf_arb._settled, _sf_arb._observed)
    _sf_arb.state_for(pump).written = {slot: (value, now - _sf_td(hours=1)) for slot, value in taken.items()}
    _sf_arb._settled, _sf_arb._observed = (lambda *_a: True), (lambda _inp, slot: taken[slot])
    try:
        _sf_arb.hold(pump, now)
    finally:
        _sf_arb._settled, _sf_arb._observed = real


def _sf_slot_cleared(config):
    """Whether the ignored-write notice on the hot-water set-point is up, one pass after a reload onto ``config``."""
    hass = _SfHass({})
    _sf_issues.set_issue(hass, "pump_write_ignored", True, placeholders={"entity": "number.dhw"}, entry_id="k")
    _sf_issues.release(hass, "k")
    _sf_hold(_SfPump(hass, config), {})
    _sf_issues.clear_unraised(hass, "k")
    return "pump_write_ignored" in _sf_up(hass)


_sf_slotted = [_sf_slot_cleared(config) for config in (
    _SF_SLOTS, {"space_setpoint_entity": "number.space"}, {"dhw_setpoint_entity": "number.other"}, {"space_setpoint_entity": "number.dhw"})]
R.check("an ignored write's notice goes once no slot names its entity; null control: while one does, it stands",
        _sf_slotted == [True, False, False, True], f"{_sf_slotted}")


def _sf_kept_by():
    """Each slow notice's writer: ``step(None)`` is a cycle that cannot tell, ``step(True)`` one that reads the cause gone."""
    def mode(hass):
        coord = _sf_coord(entry_id="k", hass=hass, heat_pump_mode_entity="select.mode")

        def step(good):
            coord._pump_signals = _SfNS(mode_source="live" if good else "absent")
            coord._check_pump_mode_expired()
        return step

    def floor(hass):
        watch = _sf_issues.FloorReturnWatch(hass, "k")
        silent = [{"input": "floor_return_temp_entity", "entity_id": "sensor.f", "problem": "unavailable"}]
        return lambda good: watch.handle({"input_problems": [] if good else silent})

    def unplanned(hass):
        gate = _SfNS(entry_id="k", unplanned=None)
        return lambda good: (gate.unplanned or (lambda: None))() if good else _sf_issues.keep_unplanned(hass, gate)

    def reverted(hass):
        raised = [False]

        def step(good):
            switch = _SfNS(controlling=True, unhonoured=False, memo=good, entity_id="switch.d")
            raised[0] = _sf_notices.reverted(hass, "k", switch, raised[0])
        return step

    def cooling(hass):
        held, inp = _sf_arb.ArbiterState(), _SfNS(hass=hass, config={}, entry_id="k")

        def step(good):
            real = _sf_supply.cooling_mode
            _sf_supply.cooling_mode = lambda *_a: None if good else _SfNS(label="Cool", text_key="cool")
            try:
                _sf_supply.note_cooling(held, inp, None)
            finally:
                _sf_supply.cooling_mode = real
        return step

    def returned(hass):
        held, entry = _sf_arb.ArbiterState(), FakeEntry(entry_id="k")
        hass.states.set("sensor.mode", _SfState("Cool"))
        inp = _SfNS(hass=hass, entry_id="k", mode="auto", entry_released=False,
                    config={"no_cooling_circuit": True, "heat_pump_mode_entity": "sensor.mode"})
        return lambda good: _sf_supply._end_return(held, inp) if good else _fl_aio.run(_sf_supply.return_heating(entry, held, inp))

    def ignored(hass):
        pump = _SfPump(hass)
        return lambda good: _sf_hold(pump, {"space_setpoint": 21.0, **({"dhw_setpoint": 50.0} if good else {})})

    return {"pump_mode_unreadable": mode, "floor_return_silent": floor,
            "no_plan_after_start": unplanned, "dhw_disinfection_reverted": reverted, "pump_mode_cooling": cooling,
            "pump_mode_cooling_kept": returned, "pump_write_ignored": ignored}


def _sf_slow(issue_id, writer, up):
    """Whether ``issue_id`` is up after two cycles that cannot tell, and after one that reads the cause gone; ``up``: it was before the reload."""
    hass = _SfHass({})
    if up:
        _sf_issues.set_issue(hass, issue_id, True, placeholders={"entity": "number.dhw"}, entry_id="k")
        _sf_issues.release(hass, "k")
    step, seen = writer(hass), []
    for good in (None, None, True):
        step(good)
        _sf_issues.clear_unraised(hass, "k")
        seen.append(issue_id in _sf_up(hass))
    return tuple(seen)


_sf_slows = {key: (_sf_slow(key, writer, True), _sf_slow(key, writer, False)) for key, writer in _sf_kept_by().items()}
R.check(
    "a notice whose evidence takes longer than a cycle stands over a reload until a reading says the cause is gone; "
    "null control: where none stood, none is raised",
    len(_sf_slows) == 7 and set(_sf_slows.values()) == {((True, True, False), (False, False, False))}, f"{_sf_slows}",
)
R.check("and one no writer keeps goes with the first whole cycle",
        _sf_slow("price_feed_stale", lambda hass: lambda good: None, True) == (False, False, False))


async def _sf_fixed():
    """The set-point notices left after entry a's Fix, entry b reading the same pump."""
    coords = [_sf_coord({"number.dhw": _SfState("50", attributes={"min": 30, "max": 70, "step": 1})}, entry_id="a",
                        dhw_setpoint_entity="number.dhw", dhw_enabled=True, dhw_tank_volume=200.0)]
    coords.append(_sf_coord(entry_id="b", hass=coords[0].hass, dhw_setpoint_entity="number.dhw", dhw_enabled=True,
                            dhw_tank_volume=200.0))
    for coord in coords:
        _sf_arb.check_setpoints(coord)
    hass, before = coords[0].hass, _sf_ids(coords[0].hass)
    issue = next(i for i in hass.issues if i[1] == "dhw_setpoint_below_disinfection_a")
    flow = await _sf_repairs.async_create_fix_flow(hass, issue[1], issue[2]["data"])
    flow.hass, flow.data = hass, {**issue[2]["data"], "entity_id": None}  # the clear alone: nothing is written
    await flow.async_step_confirm({})
    return type(flow).__name__, before, _sf_ids(hass)


_sf_fix = _fl_aio.run(_sf_fixed())
R.check(
    "D10-s2-71: one entry's Fix takes down its own notice and leaves the other entry's",
    _sf_fix == ("DhwSetpointRepairFlow", ["dhw_setpoint_below_disinfection_a", "dhw_setpoint_below_disinfection_b"],
                ["dhw_setpoint_below_disinfection_b"]), f"{_sf_fix}",
)
R.check(
    "D10-s2-02: an arbiter pass raises its notices for the entry it runs for",
    _sf_coord(entry_id="mine").arbiter_inputs().entry_id == "mine",
)


def _sf_names(source):
    """Every module ``source`` imports and every bare name it uses."""
    nodes = list(_sf_ast.walk(_sf_ast.parse(source)))
    imported = {a.name for n in nodes if isinstance(n, (_sf_ast.Import, _sf_ast.ImportFrom)) for a in n.names} | {
        n.module or "" for n in nodes if isinstance(n, _sf_ast.ImportFrom)}
    return imported, {n.id for n in nodes if isinstance(n, _sf_ast.Name)} | {n.arg for n in nodes if isinstance(n, _sf_ast.arg)} | {
        n.attr for n in nodes if isinstance(n, _sf_ast.Attribute)}


def _sf_impure(source):
    imported, names = _sf_names(source)
    return {m for m in imported if m.split(".")[0] in ("homeassistant", "issues")} | names & {"hass", "coord"}


_sf_source = _sf_Path(_sf_sp.__file__).read_text("utf-8")
R.check(
    "D7-s4-74: setpoint_check imports neither homeassistant nor issues and names no hass; each planted breach is found",
    _sf_impure(_sf_source) == set()
    and _sf_impure("from .issues import set_issue") == {"issues"} and _sf_impure("def f(hass): ...") == {"hass"}
    and _sf_impure("from homeassistant.core import HomeAssistant") == {"homeassistant.core"}, f"{_sf_impure(_sf_source)}",
)


def _sf_withdrawn(raised, **off):
    """The notices of ``raised`` left once ``off`` is in force and the two cycle steps that own them have run."""
    data = dict(dhw_enabled=True, dhw_tank_volume=200.0, dhw_legionella_enabled=True, heat_pump_power_entity="sensor.p",
                heat_pump_thermal_power_entity="sensor.q")
    coord = _sf_coord(entry_id="off", **{**data, **off})
    coord._learned.cop_health_cusum.tripped = True
    for issue_id in raised:
        _sf_issues.set_issue(coord.hass, issue_id, True, persistent=True, entry_id="off")
    _fl_aio.run(coord._legionella.async_track_cycle(None))
    _fl_aio.run(_sf_coordinator._async_start_learned(coord))
    return _sf_up(coord.hass), coord._learned.cop_health_cusum.tripped


def _sf_spawned():
    """The loads and saves a coordinator starts when it is set up."""
    names, real = [], _SfCoord._spawn
    _SfCoord._spawn = lambda self, coro: (names.append(coro.__qualname__), real(self, coro))[1]
    try:
        _sf_coord()
    finally:
        _SfCoord._spawn = real
    return names


R.check("D10-s2-02: a set-up starts the learners by the step that ends an unfed watch",
        "_async_start_learned" in _sf_spawned(), f"{_sf_spawned()}")
_SF_FEATURE = ("cop_degradation", "dhw_legionella_unreachable", "dhw_legionella_unverified")
_sf_off_rows = {name: _sf_withdrawn(_SF_FEATURE, **off) for name, off in (
    ("as it was", {}), ("no disinfection", {"dhw_legionella_enabled": False}), ("no hot water", {"dhw_enabled": False}),
    ("no power entity", {"heat_pump_power_entity": None}), ("no heat reading", {"heat_pump_thermal_power_entity": None}))}
R.check(
    "D10-s2-02: a feature switched off withdraws the persistent notice it raised, and only its own; null control: with "
    "nothing switched off all stand",
    _sf_off_rows == {
        "as it was": (list(_SF_FEATURE), True), "no disinfection": (["cop_degradation"], True),
        "no hot water": (["cop_degradation"], True), "no power entity": (list(_SF_FEATURE[1:]), False),
        "no heat reading": (list(_SF_FEATURE[1:]), False)}, f"{_sf_off_rows}",
)


def _sf_cold(dhw):
    """What a house says of disinfection and hot-water windows."""
    coord = _sf_coord(dhw_enabled=dhw, dhw_tank_volume=200.0, dhw_legionella_enabled=True, dhw_windows="06:00-08:00")
    coord._legionella.last_cycle = _sf_dt.now(_sf_tz.utc) - _sf_td(days=10)
    view = coord._dhw_view()
    return (coord._thermal_params.legionella_cycle_active, coord._legionella.due_in_hours() is None,
            view["dhw_legionella_cycle_active"], view["dhw_windows"], view["dhw_hold_hours"] > 0.0,
            view["dhw_next_window_in_hours"] is None)


_sf_cold_rows = {dhw: _sf_cold(dhw) for dhw in (True, False)}
R.check(
    "D12-s1-71: a house without hot water runs no disinfection countdown and states no window or hold; with it, all do",
    _sf_cold_rows == {True: (True, False, True, "06:00-08:00", True, False), False: (False, True, False, "", False, True)},
    f"{_sf_cold_rows}",
)


def _sf_ages(ahead_h):
    """``(plan min, weather h, disinfection h)`` with each stamp ``ahead_h`` past the clock, and the weather's after a failed fetch."""
    coord = _sf_coord(dhw_enabled=True, dhw_tank_volume=200.0)
    stamp = _sf_coordinator.dt_util.now() + _sf_td(hours=ahead_h)
    coord._pipeline.hub.hand_over(stamp)
    coord._weather_stale_since = coord._legionella.last_cycle = stamp
    ages = (coord._plan_age_minutes(), coord.weather_stale_hours(), coord._legionella.hours_since())
    coord._weather_fetch_failed("down")
    return [None if a is None else round(a, 1) for a in ages], coord.weather_stale_hours()


_sf_aged = {h: _sf_ages(h) for h in (2, -2)}
R.check(
    "D1-s2-74: an age whose stamp is ahead of the clock is unknown, never 0, and a weather outage that goes on is said "
    "again from now; null control: 2 h behind reads 2 h",
    _sf_aged == {2: ([None, None, None], 0.0), -2: ([120.0, 2.0, 2.0], 2.0)}, f"{_sf_aged}",
)


def _sf_due_now():
    """The countdown's age the instant a cycle completes, and the overdue notice ten days later with a probe and without."""
    out = []
    for probe in ("sensor.tank", None):
        coord = _sf_coord(dhw_enabled=True, dhw_tank_volume=200.0, dhw_legionella_enabled=True, dhw_temp_entity=probe)
        guard, now = coord._legionella, _sf_coordinator.dt_util.now()
        _sf_coordinator.dt_util.freeze(now)
        try:
            guard.last_cycle = now
            age = guard.hours_since()
            guard.last_cycle = now - _sf_td(days=40)
            guard.check_overdue()
        finally:
            _sf_coordinator.dt_util.freeze(None)
        out.append((age, "dhw_legionella_overdue" in _sf_up(coord.hass)))
    return out


R.check("a cycle that completes now is 0 h old, not unknown; only a house with a tank probe is told a cycle is overdue",
        _sf_due_now() == [(0.0, True), (0.0, False)], f"{_sf_due_now()}")


def _sf_config_notice():
    """What one standing configuration warning writes: a value, the same again, another, none, the first again."""
    hass, notices, creates = _SfHass({}), _sf_issues.ConfigNotices("c"), []
    real = _sf_issues.ir.async_create_issue
    _sf_issues.ir.async_create_issue = lambda h, d, i, **k: (creates.append(i), real(h, d, i, **k))
    try:
        up = []
        for value in (3.0, 3.0, 4.0, None, 3.0):
            notices.report(hass, "grid_fee_sign", value)
            up.append((len(creates), _sf_ids(hass)))
    finally:
        _sf_issues.ir.async_create_issue = real
    _sf_issues.set_issue(hass, "plain", True, entry_id="c")
    return up, [i[2].get("data") for i in hass.issues if i[1] == "plain_c"]


_sf_on = ["grid_fee_sign_c"]
R.check(
    "a configuration warning is written once per offending value and taken down with it; a notice without a Fix "
    "carries no data",
    _sf_config_notice() == ([(1, _sf_on), (1, _sf_on), (2, _sf_on), (2, []), (3, _sf_on)], [None]),
    f"{_sf_config_notice()}",
)


def _sf_fault(state, off):
    """Whether the fault hold stands, with the alarm in ``state`` for an hour."""
    now = _sf_dt(2026, 1, 15, 6, tzinfo=_sf_tz.utc)
    hass = _SfHass({"binary_sensor.fault": _SfState(state, last_updated=now - _sf_td(hours=1))})
    return _sf_fault_hold.holding(FakeEntry(entry_id="f"), hass, {"heat_pump_fault_entity": "binary_sensor.fault", "fault_hold": True},
                                  off=off, now=now)


_sf_faults = [_sf_fault(*case) for case in (("on", False), ("on", True), ("off", False))]
R.check("the fault hold answers yes for an hour-old alarm, and no, not nothing, at Off and with no alarm",
        _sf_faults == [True, False, False], f"{_sf_faults}")


def _sf_manual(payloads):
    hass, fired = _SfHass({}), []
    hass.bus.async_fire = lambda event, data=None, **k: fired.append(event)
    notifier = _sf_notifier.Notifier(hass, "e", lambda coro: coro.close())
    for payload in payloads:
        notifier.handle(payload)
    return fired.count(_sf_notifier.EVENT_MANUAL_PLAN_RELEASED)


def _sf_plan(expires, steps=((3, "comfort"),)):
    return {"manual_plan": {"expires_at": expires, "released_space": [{"step": n, "reason": why} for n, why in steps]}}


_sf_manuals = [_sf_manual(p) for p in (
    (_sf_plan("t1"), {}, _sf_plan("t1")), (_sf_plan("t1"), {}, _sf_plan("t2")),
    (_sf_plan("t1"), _sf_plan("t1", ()), _sf_plan("t1")), (_sf_plan("t1"), _sf_plan("t1")))]
R.check(
    "D17-s3-74: a payload without the manual plan re-arms nothing; a new plan, and a release taken back and made again, "
    "are told", _sf_manuals == [1, 2, 2, 1], f"{_sf_manuals}",
)
_sf_omitted = {name: detect({}) for name, detect in _sf_notifier._DETECTORS}
R.check(
    "omitted-signal census: every notification detector answers nothing, not an empty finding, to a payload without "
    "its signal", len(_sf_omitted) == 5 and set(_sf_omitted.values()) == {None}, f"{_sf_omitted}",
)


def _sf_rescued():
    """How many saves of the learners' store one booster switch-on asks for, and the event it holds then."""
    coord, saved = _sf_coord(), []

    async def save():
        saved.append(list(coord._immersion_events))
    coord._learned.async_save, coord._spawn = save, _fl_aio.run
    coord._record_rescue(_sf_dt(2026, 7, 1, tzinfo=_sf_tz.utc))
    return saved


R.check(
    "D17-s1-04: a hot-water rescue is saved when it is recorded, not when some learner next saves",
    _sf_rescued() == [["2026-07-01T00:00:00+00:00"]], f"{_sf_rescued()}",
)
_sf_recorders = [n for n in _sf_ast.walk(_sf_ast.parse(_sf_Path(_sf_coordinator.__file__).read_text("utf-8")))
                 if isinstance(n, _sf_ast.Attribute) and n.attr == "record_immersion"]
R.check("D17-s1-04: every path records through the one that saves", len(_sf_recorders) == 1, f"{len(_sf_recorders)}")
#: Callee -> how many positional arguments name the entry; ``entry_id=`` always does.
_SF_ATTRIBUTED = {"set_issue": 99, "create_issue": 4, "_create_issue": 4, "clear_issue": 3, "ConfigNotices": 1,
                  "OffStepNotice": 2, "FloorReturnWatch": 2, "_audit_price_units": 3, "note_price_outage": 7,
                  "sync_findings": 3}
#: The sites that speak for no single entry, and why.
_SF_UNATTRIBUTED = {
    "setup_history.py::async_repairs": "entry_id is embedded in the issue id; named to no load, which would judge it before the check ends",
    "repairs.py::async_step_confirm": "the domain's one scenario offer, answered",
    "repairs.py::_apply_connect": "the domain's one scenario offer, answered",
    "scenario_offer.py::*": "the domain's one scenario offer",
    "store.py::*": "a stored file's version, named in the id",
    "arbiter_record.py::load_record": "a notice no release raises any more",
}


def _sf_unattributed(sources):
    """``file::function`` of each call raising or clearing a notice for no entry, and of each raw registry delete."""
    found = set()
    for name, text in sources.items():
        if name == "issues.py":
            continue
        for fn in _sf_ast.walk(_sf_ast.parse(text)):
            if not isinstance(fn, (_sf_ast.FunctionDef, _sf_ast.AsyncFunctionDef)):
                continue
            for call in _sf_ast.walk(fn):
                callee = getattr(getattr(call, "func", None), "attr", getattr(getattr(call, "func", None), "id", ""))
                if callee == "async_delete_issue" or callee in _SF_ATTRIBUTED and not (
                        len(call.args) >= _SF_ATTRIBUTED[callee] or any(k.arg == "entry_id" for k in call.keywords)):
                    found.add(f"{name}::{fn.name}")
    return found


_sf_sources = {f.name: f.read_text("utf-8") for f in _sf_Path(_sf_svc.__file__).parent.glob("*.py")}
_sf_stray = _sf_unattributed(_sf_sources)
_sf_excused = {site for site in _sf_stray if site in _SF_UNATTRIBUTED or f"{site.split('::')[0]}::*" in _SF_UNATTRIBUTED}
_sf_planted = _sf_unattributed({"new.py": "def f(hass):\n    issues.clear_issue(hass, 'x')\n"
                                          "def g(hass):\n    issues.clear_issue(hass, 'x', entry_id)\n"})
R.check(
    "D10-s2-02 census: every site that raises or clears a notice names its entry, or is excused with a reason; a "
    "planted site without one is found",
    _sf_stray - _sf_excused == set() and _sf_planted == {"new.py::f"},
    f"{sorted(_sf_stray - _sf_excused)} planted {_sf_planted}",
)


def _sf_healthy_second(faulty):
    """The notices ``faulty`` raises on entry a, and those left once a healthy entry b has judged the same."""
    hass = _SfHass({"number.dhw": _SfState("40", attributes={"min": 30, "max": 55, "step": 1, "unit_of_measurement": "°C"}),
                    "sensor.price": _SfState("1", attributes={"unit_of_measurement": "bananas"})})
    for entry_id, data in (("a", faulty), ("b", {})):
        coord = _sf_coord(entry_id=entry_id, hass=hass, **data)
        _sf_coordinator._audit_price_units(hass, coord.effective_config, entry_id)
        _sf_arb.check_setpoints(coord)
        coord._audit_comfort_band()
        coord._audit_grid_fee(coord._grid_fee_schedule(), None)
        if entry_id == "a":
            raised = set(_sf_ids(hass))
    return raised, set(_sf_ids(hass))


_sf_pair = _sf_healthy_second(dict(
    price_source="entity", price_entity="sensor.price", dhw_setpoint_entity="number.dhw", dhw_enabled=True,
    dhw_tank_volume=200.0, dhw_legionella_enabled=True, dhw_legionella_temperature=60.0, two_zone_mode="on",
    space_setpoint_entity="number.gone", target_temperature=29.0, max_temperature=23.0, mixing_valve_mode="manual",
    mixing_valve_target=30.0, grid_fee_rules="00:00-24:00=-5", quiet_silent_windows="22:00-06:00"))
R.check(
    "D10-s2-02: a healthy second entry deletes none of the first one's notices",
    len(_sf_pair[0]) >= 7 and _sf_pair[0] <= _sf_pair[1], f"raised {sorted(_sf_pair[0])}, lost {sorted(_sf_pair[0] - _sf_pair[1])}",
)


# -- D6-s6-07: the dialog states the write; a maximum below the target has its own notice --
_sf_said_max: dict = {}


async def _sf_setpoint(top, pump="50", step=1, dhw=True, unit="°C", low=30):
    attrs = {"min": low, "max": top, "step": step, "unit_of_measurement": unit}
    written = []
    coord = _sf_coord({"number.dhw": _SfState(pump, attributes=attrs)}, dhw_setpoint_entity="number.dhw",
                      dhw_tank_volume=200.0, dhw_enabled=dhw, dhw_legionella_enabled=True,
                      dhw_legionella_temperature=60.0)

    async def set_value(call):
        written.append(call.data["value"])
        coord.hass.states.set("number.dhw", _SfState(str(call.data["value"]), attributes=attrs))
    coord.hass.services.async_register("number", "set_value", set_value)
    _sf_arb.check_setpoints(coord)
    said = None
    for issue in [i for i in coord.hass.issues if notice_key(i[1]) == _sf_sp.ISSUE_DHW]:
        flow = await _sf_repairs.async_create_fix_flow(coord.hass, issue[1], issue[2]["data"])
        flow.hass, flow.data = coord.hass, issue[2]["data"]
        said = (await flow.async_step_init())["description_placeholders"]["target"]
        if issue[2]["translation_placeholders"]["target"] != said:
            said = "the notice and its dialog differ"
        await flow.async_step_confirm({})
    _sf_arb.check_setpoints(coord)
    _sf_said_max.update({top: i[2]["translation_placeholders"] for i in coord.hass.issues if notice_key(i[1]) == _sf_sp.ISSUE_DHW_MAX})
    return said, written, [i for i in _sf_up(coord.hass) if i in (_sf_sp.ISSUE_DHW, _sf_sp.ISSUE_DHW_MAX)]


_SF_MAX = [_sf_sp.ISSUE_DHW_MAX]
_sf_sweep = {top: _fl_aio.run(_sf_setpoint(top)) for top in (45, 50, 53, 55, 59, 60, 70)}
R.check(
    "D6-s6-07: over the entity's maximum the dialog states the value written, and a maximum under the "
    "disinfection temperature keeps its own notice after the fix; at 60 and 70 °C there is none",
    _sf_sweep == {45: (None, [], _SF_MAX), 50: (None, [], _SF_MAX), 53: ("53", [53.0], _SF_MAX),
                  55: ("55", [55.0], _SF_MAX), 59: ("59", [59.0], _SF_MAX), 60: ("60", [60.0], []),
                  70: ("60", [60.0], [])},
    f"{_sf_sweep}",
)
R.check(
    "D6-s6-07: the maximum's notice names the entity, its maximum and the configured temperature",
    _sf_said_max.get(55) == {"entity": "number.dhw", "maximum": "55", "target": "60"}, f"{_sf_said_max}",
)
_sf_plants = {
    "no hot water": _fl_aio.run(_sf_setpoint(55, pump="60", dhw=False)),
    "0.5 step": _fl_aio.run(_sf_setpoint(57.5, step=0.5)),
    "0.25 °C under, the write tolerance": _fl_aio.run(_sf_setpoint(59.75, step=0.25)),
    "Fahrenheit, 140 max": _fl_aio.run(_sf_setpoint(140, pump="122", unit="°F", low=86)),
    "Fahrenheit, 131 max": _fl_aio.run(_sf_setpoint(131, pump="122", unit="°F", low=86)),
}
R.check(
    "D6-s6-07: the maximum's notice is silent without hot water, and is judged on the entity's own step and unit",
    _sf_plants == {"no hot water": (None, [], []), "0.5 step": ("57.5", [57.5], _SF_MAX),
                   "0.25 °C under, the write tolerance": ("59.75", [59.75], []),
                   "Fahrenheit, 140 max": ("60", [140.0], []), "Fahrenheit, 131 max": ("55", [131.0], _SF_MAX)},
    f"{_sf_plants}",
)

_sf_off = {dhw: _fl_aio.run(_sf_setpoint(70, pump="50", dhw=dhw)) for dhw in (True, False)}
R.check(
    "D12-s2-78: a house without hot water is offered no write to the set-point entity it left behind",
    _sf_off == {True: ("60", [60.0], []), False: (None, [], [])}, f"{_sf_off}",
)


def _sf_water_findings(dhw):
    """The notices a pump with a low set-point, a low maximum and a wide hysteresis gets from the whole check."""
    config = {"dhw_setpoint_entity": "number.dhw"}
    params = _SfParams(dhw_enabled=dhw, dhw_min_temp=45.0, dhw_setpoint=50.0, dhw_legionella_temp=60.0)
    read = _sf_inputs.SetpointReadings(
        dhw=(40.0, None), dhw_grid=_sf_inputs.SetpointGrid("°C", 1.0, 30.0, 52.0), dhw_hysteresis_k=12.0, space_c=None,
        state_of=lambda entity_id: None)
    return sorted(f.issue_id for f in _sf_sp.evaluate(read, config, params) if f.stands)


_sf_water = {dhw: _sf_water_findings(dhw) for dhw in (True, False)}
_sf_water_all = sorted(v for k, v in vars(_sf_sp).items() if k.startswith("ISSUE_DHW"))
R.check(
    "hot-water finding census: each hot-water check stands on a house with hot water, and none on one without",
    len(_sf_water_all) == 3 and _sf_water == {True: _sf_water_all, False: []}, f"{_sf_water} of {_sf_water_all}",
)

# -- D6-s11-04: a layout refusal speaks the setup page's words ------------------
_SF_PLANTS = ({"two_zone_mode": "off"},
              {"two_zone_mode": "on", "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0},
              {"two_zone_mode": "on", "upper_floor_emitter": "floor"},
              {"two_zone_mode": "off", "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0})


def _sf_layout_words(language):
    """(refusals, placeholders that differ from the setup page) over plants and layouts."""
    seen = wrong = 0
    for plant in _SF_PLANTS:
        entry = _SfNS(data=dict(plant), options={}, entry_id="e", state=_sf_svc.ConfigEntryState.LOADED, domain="heatpump_optimizer")
        hass = _SfNS(config=_SfNS(language=language), config_entries=_SfNS(
            async_entries=lambda *a, _e=entry, **k: [_e], async_get_entry=lambda i, _e=entry: _e,
            async_loaded_entries=lambda *a, _e=entry, **k: [_e], async_update_entry=lambda *a, **k: None))
        page = {row["key"]: row for row in _sf_topo.describe_setup(dict(plant), language)["catalog"]}
        calls = [{"layout": k} for k, layout in _sf_topo.LAYOUTS.items() if layout.selectable]
        for data in [*calls, {"layout": "no_valve", "tank_coupling": "joined"}]:
            got = _sf_refusal(_sf_svc.handle_apply_topology(hass, _SfNS(data={**data, "entry_id": "e"})))
            if got is not None:
                seen += 1
                key = "two_tank_4way" if got[0] == "apply_topology_plumbing_layout" else data["layout"]
                wrong += got[1]["layout"] != page[key]["label"] or got[1].get(
                    "requirement", page[key]["requirement"]) != page[key]["requirement"]
    return seen, wrong


_sf_words = {code: _sf_layout_words(code) for code in ("en", "sv", "de", "fi", "nb", "da", "fr")}
R.check(
    "D6-s11-04: every apply_topology refusal names the layout and its requirement as the setup page does, "
    "in each language, in an unknown one (English) and for a floor named by position",
    all(seen > 8 and wrong == 0 for seen, wrong in _sf_words.values()), f"{_sf_words}",
)

# -- D6-s11-06: one overlap rule for every writer of a window spec --------------
_SF_OFF = {"quiet_off_windows": "06:00-07:00"}
_SF_HIT, _SF_CLEAR = "06:30-08:00", "09:00-10:00"


def _sf_schedule_hass(options, **data):
    saved = []
    coord = _sf_coord(**{"dhw_tank_volume": 200.0, **data, **options})
    entry = coord.entry
    entry.runtime_data, entry.state, entry.domain = coord, _sf_svc.ConfigEntryState.LOADED, "heatpump_optimizer"
    entry.data, entry.options = dict(entry.data), {}

    async def store(params):
        saved.append(params)
    coord.async_update_thermal_params = store

    async def simulate(overrides, steady=False):
        saved.append(overrides)
        return {}
    coord.async_simulate = simulate
    return _SfNS(entry=entry, saved=saved, hass=_SfNS(config=_SfNS(language="en"), config_entries=_SfNS(
        async_get_entry=lambda i: entry, async_entries=lambda *a, **k: [entry],
        async_loaded_entries=lambda *a, **k: [entry],
        async_update_entry=lambda e, options, **k: saved.append(options))))


def _sf_write(service, options, call, **data):
    """The refusal's key, or ``stored``, for one window-writing action."""
    at = _sf_schedule_hass(options, **data)
    got = _sf_refusal({"set": _sf_svc.handle_set_thermal_params, "apply": _sf_svc.handle_apply_schedule,
                       "what-if": _sf_svc.handle_simulate_plan}[service](at.hass, _SfNS(data=dict(call))))
    return got[0] if got else ("stored" if at.saved else "nothing")


_SF_REFUSED = "quiet_windows_overlap_hot_water"
_sf_writes = {s: (
    _sf_write(s, _SF_OFF, {"dhw_windows": _SF_HIT}, dhw_enabled=True),
    _sf_write(s, _SF_OFF, {"dhw_windows": _SF_CLEAR}, dhw_enabled=True),
    _sf_write(s, {}, {"dhw_windows": _SF_HIT}, dhw_enabled=True),
    _sf_write(s, {"dhw_windows": _SF_HIT}, _SF_OFF, dhw_enabled=True),
    # A contradiction stored earlier, sent again unchanged beside another field, or not named at all.
    _sf_write(s, {**_SF_OFF, "dhw_windows": _SF_HIT}, {"dhw_windows": "6:30-08:00", "dhw_setpoint": 52}, dhw_enabled=True),
    _sf_write(s, {**_SF_OFF, "dhw_windows": _SF_HIT}, {"dhw_setpoint": 52}, dhw_enabled=True),
    # A day the off window does not hold.
    _sf_write(s, {"quiet_off_windows": "weekend 06:00-07:00"}, {"dhw_windows": "weekdays 06:30-08:00"}, dhw_enabled=True),
) for s in ("set", "apply", "what-if")}
R.check(
    "D6-s11-06: set_thermal_parameters, apply_schedule and simulate_plan refuse hot-water windows over a stored "
    "off window, as they refuse the off window over stored hot-water windows; a clear window, no off window, a "
    "contradiction the call leaves as it was and another weekday pass",
    set(_sf_writes.values()) == {(_SF_REFUSED, "stored", "stored", _SF_REFUSED, "stored", "stored", "stored")},
    f"{_sf_writes}",
)
R.check(
    "D6-s11-06: an entry without hot water stores no windows, so apply_schedule judges none",
    _sf_write("apply", _SF_OFF, {"dhw_windows": _SF_HIT}, dhw_enabled=False) == "nothing",
)
_sf_unset = {s: (_sf_write(s, {}, _SF_OFF, dhw_enabled=True), _sf_write(s, {}, _SF_OFF, dhw_enabled=False),
                 _sf_write(s, {"dhw_windows": ""}, _SF_OFF, dhw_enabled=True)) for s in ("set", "apply", "what-if")}
R.check(
    "D6-s11-06: with no hot-water windows stored each action judges the default ones the plan uses; an install "
    "without hot water, or with the windows cleared, has none",
    set(_sf_unset.values()) == {(_SF_REFUSED, "stored", "stored")}, f"{_sf_unset}",
)
_sf_canon = _sf_schedule_hass({"dhw_windows": ""}, dhw_enabled=True)
_fl_aio.run(_sf_svc.handle_set_thermal_params(_sf_canon.hass, _SfNS(data={"quiet_off_windows": "6:00-7:00"})))
R.check(
    "set_thermal_parameters stores an off window in the canonical form the plan reads back",
    _sf_canon.saved == [{"quiet_off_windows": "06:00-07:00"}], f"{_sf_canon.saved}",
)
_sf_page = _sf_flow.HeatPumpOptimizerOptionsFlow._hot_water_errors
_sf_page_got = [_fl_aio.run(_sf_page(None, {"dhw_windows": spec, **more}, stored)) for spec, more, stored in (
    (_SF_HIT, {}, _SF_OFF), (_SF_CLEAR, {}, _SF_OFF), (_SF_HIT, {}, {}),
    (_SF_HIT, {}, {**_SF_OFF, "dhw_windows": _SF_HIT}),
    # An unreadable stored spec is no schedule, so any clashing one is a change.
    (_SF_HIT, {}, {**_SF_OFF, "dhw_windows": "not a window"}),
    # The per-weekday fields decide their day: one that clashes, one switched off, one that clears its day's clash.
    (_SF_CLEAR, {"dhw_windows_wed": _SF_HIT}, _SF_OFF),
    (_SF_CLEAR, {"dhw_windows_wed": _SF_HIT, "dhw_windows_by_day": False}, _SF_OFF),
    ("We 06:30-08:00", {"dhw_windows_wed": _SF_CLEAR}, _SF_OFF))]
_sf_prefill = [_sf_flow._prefill_errors({"dhw_windows": spec}, dict(_SF_OFF)) for spec in (_SF_HIT, _SF_CLEAR)]
R.check(
    "the Hot water page refuses an unreadable window on its own field, the ordinary and the holiday one",
    [sorted(_fl_aio.run(_sf_page(None, {k: "not a window"}, {}))) for k in ("dhw_windows", "holiday_dhw_windows")]
    == [["dhw_windows"], ["holiday_dhw_windows"]],
)
R.check(
    "D6-s11-06: the Hot water page and the suggested-keys page refuse the same overlap, with a text of their own",
    _sf_page_got == [{"dhw_windows": "dhw_windows_overlap_off"}, {}, {}, {},
                     *[{"dhw_windows": "dhw_windows_overlap_off"}] * 2, {}, {}]
    and _sf_prefill == [{"dhw_windows": "dhw_windows_overlap_off"}, {}]
    and "dhw_windows_overlap_off" in _SF_EN["options"]["error"],
    f"{_sf_page_got} {_sf_prefill}",
)

# An install without hot water has no hot-water windows to clash: never set up (nothing stored that
# means a tank), switched off, or switched off over a schedule from when it had one.
_SF_NO_TANK = {"never": {}, "off": {"dhw_enabled": False}, "stale": {"dhw_enabled": False, "dhw_windows": _SF_HIT}}
_SF_NIGHT = {"quiet_off_windows": "02:00-03:00"}


def _sf_posted(schema):
    """What the frontend posts for a form: each shown default or suggestion, sections nested."""
    out = {}
    for marker, value in schema.schema.items():
        inner = getattr(value, "schema", None)
        default = getattr(marker, "default", None)
        if isinstance(getattr(inner, "schema", None), dict):
            out[str(marker)] = _sf_posted(inner)
        elif callable(default):
            out[str(marker)] = default()
        elif (shown := (getattr(marker, "description", None) or {}).get("suggested_value")) is not None:
            out[str(marker)] = shown
    return out


def _sf_hot_water_page(stored, **typed):
    """The Hot water page through its real step: its error, or (hot water on, the windows stored)."""
    async def run():
        entry = _SfEntry(data=dict(_SF_LC), options=dict(stored), entry_id="sf-page")
        hass = _SfHass({})
        hass.config_entries.entries.append(entry)
        flow = _sf_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
        flow.hass = hass
        posted = _sf_flow._flatten_section_input(_sf_posted((await flow.async_step_hot_water(None))["data_schema"]))
        _sf_shown.append(posted.get("dhw_windows"))
        got = await flow.async_step_hot_water({**posted, **typed})
        after = {**entry.data, **entry.options}
        if got.get("errors"):
            return got["errors"]["dhw_windows"]
        return (_sf_flow.dhw_enabled_from_config(after), after.get("dhw_windows"))
    return _fl_aio.run(run())


_sf_shown = []
_SF_PAGE_NO = "dhw_windows_overlap_off"
_sf_untouched = {(name, str(off.get("quiet_off_windows"))): (
    _sf_hot_water_page({**stored, **off}), _sf_hot_water_page({**stored, **off}, dhw_min_temperature=31.0))
    for name, stored in _SF_NO_TANK.items() for off in (_SF_OFF, _SF_NIGHT, {})}
R.check(
    "D6-s11-06: without hot water the Hot water page saves as it is shown, and with another field edited, "
    "whatever off window is stored (06:00-07:00, the clear 02:00-03:00, none), and turns no hot water on",
    all(cells == ((False, _SF_NO_TANK[name].get("dhw_windows")),) * 2 for (name, _), cells in _sf_untouched.items())
    and set(_sf_shown) == {_sf_flow.DEFAULT_DHW_WINDOWS, _SF_HIT},
    f"{_sf_untouched} {set(_sf_shown)}",
)
_sf_typed = {name: tuple(_sf_hot_water_page({**stored, **_SF_OFF}, dhw_windows=spec) for spec in ("06:15-08:00", _SF_CLEAR))
             for name, stored in _SF_NO_TANK.items()}
R.check(
    "D6-s11-06: windows typed on the Hot water page turn hot water on, so without hot water a clash is refused "
    "and a clear schedule is stored",
    set(_sf_typed.values()) == {(_SF_PAGE_NO, (True, _SF_CLEAR))}, f"{_sf_typed}",
)
_sf_tank_page = [_sf_hot_water_page({"dhw_enabled": True, **_SF_OFF, **stored}, **typed) for stored, typed in (
    ({"dhw_windows": _SF_CLEAR}, {}), ({"dhw_windows": _SF_CLEAR}, {"dhw_windows": _SF_HIT}), ({}, {}))]
R.check(
    "with hot water on the page's own clear windows save, a clash typed over them is refused, and the default "
    "schedule already in force saves untouched",
    _sf_tank_page == [(True, _SF_CLEAR), _SF_PAGE_NO, (True, _sf_flow.DEFAULT_DHW_WINDOWS)], f"{_sf_tank_page}",
)
_sf_suggested = {name: tuple(_sf_flow._prefill_errors({"dhw_windows": spec}, {**stored, **_SF_OFF}).get("dhw_windows")
                             for spec in (_sf_flow.DEFAULT_DHW_WINDOWS, _SF_HIT, _SF_CLEAR))
                 for name, stored in _SF_NO_TANK.items()}
R.check(
    "D6-s11-06: the suggested-keys page judges what it would store: the default windows are dropped on an install "
    "never set up for hot water, and turn it on where it is switched off",
    _sf_suggested == {"never": (None, _SF_PAGE_NO, None), "off": (_SF_PAGE_NO, _SF_PAGE_NO, None),
                      "stale": (_SF_PAGE_NO, _SF_PAGE_NO, None)}, f"{_sf_suggested}",
)
_sf_no_tank = {(name, s): tuple(_sf_write(s, {**stored, **off}, call, dhw_tank_volume=None) for off, call in (
    (_SF_OFF, {"dhw_windows": _SF_HIT}), (_SF_NIGHT, {"dhw_windows": _SF_HIT}), ({}, _SF_OFF),
    ({}, {**_SF_OFF, "dhw_windows": _SF_HIT}))) for name, stored in _SF_NO_TANK.items() for s in ("set", "apply", "what-if")}
_SF_NO_HW = "set_thermal_params_no_hot_water"
R.check(
    "D6-s11-06: without hot water no action refuses for an overlap, over an off window stored, clear or sent, or a "
    "schedule left from when it had one: simulate_plan runs, apply_schedule keeps the off window alone, and "
    "set_thermal_parameters refuses the windows for want of a tank",
    all(cells == {"set": (_SF_NO_HW, _SF_NO_HW, "stored", _SF_NO_HW), "apply": ("nothing", "nothing", "stored", "stored"),
                  "what-if": ("stored",) * 4}[s] for (_, s), cells in _sf_no_tank.items()), f"{_sf_no_tank}",
)


# -- D6-s11-09 and D6-s8-01/auth-as-solve-failure: a refusal names its own cause --
def _sf_optimize(landed, named=None):
    """Optimize now's answer where the refresh ``landed`` or raised, its cycle having ``named`` a reason on the gate."""
    async def refresh():
        gate.reason = named
    gate = _SfNS(reason="an earlier refresh's")
    coord = _SfNS(mode="auto", async_refresh=refresh, last_update_success=landed)
    held = _sf_gate.gate_for
    _sf_gate.gate_for = lambda c: gate
    try:
        return _fl_aio.run(_sf_gate.async_optimize_now(coord))
    finally:
        _sf_gate.gate_for = held


_sf_reasons = [_sf_optimize(landed, named) for landed, named in (
    (True, None), (True, "solve_failed"), (False, "solve_failed"), (False, "sign_in_refused"), (False, None))]
R.check(
    "D6-s8-01: Optimize now answers what its own refresh named, a price failure's cause or its solve's, and a refresh "
    "that failed naming none is that; null: a refresh that solved answers nothing",
    _sf_reasons == [None, "solve_failed", "solve_failed", "sign_in_refused", "refresh_failed"], f"{_sf_reasons}",
)
_sf_said = {tuple(r): _sf_svc.not_run_error({f"e{n}": x for n, x in enumerate(r)}) for r in (
    ["no_prices"], ["sign_in_refused"], ["solve_failed"], ["refresh_failed"], ["solve_failed", "solve_failed"],
    ["no_prices", "solve_failed"], ["a reason with no text"])}
R.check(
    "D6-s11-09: run_optimization names a cause only when it is every listed entry's, and its fallback is the catalogue's text",
    [e.translation_key.removeprefix("run_optimization_") for e in _sf_said.values()] == [
        "no_prices", "sign_in_refused", "solve_failed", "refresh_failed", "solve_failed", "refresh_failed", "refresh_failed"]
    and all(str(e) == _SF_EN["exceptions"][e.translation_key]["message"].format(**e.translation_placeholders)
            for e in _sf_said.values()),
    f"{[str(e) for e in _sf_said.values()]}",
)
_sf_whatif = [_sf_svc._simulate_refused({f"e{n}": {"error": c} for n, c in enumerate(codes)}).translation_key
              for codes in (["no_plan"], ["no_prices", "no_prices"], ["no_plan", "boom"], ["no_prices", "no_plan"],
                            ["wood_fuel_not_ready"], ["boom"], [""])]
R.check(
    "D6-s11-09: simulate_plan names a cause only when it is every listed entry's",
    _sf_whatif == [f"simulate_plan_{k}" for k in (
        "no_plan", "no_prices", "failed", "failed", "wood_fuel_not_ready", "failed", "failed")],
    f"{_sf_whatif}",
)


def _sf_restore(unloads, snap):
    async def unload(_entry_id):
        return unloads

    async def nothing(*_a, **_k):
        return None
    coord = _sf_coord()
    coord.hass.config_entries = _SfNS(async_unload=unload, async_setup=nothing, async_update_entry=lambda *a, **k: None)
    coord._snapshot_ring = _SfNS(undo_target=lambda: snap)
    coord._async_save_snapshots = nothing
    held = _sf_svc._manual_targets
    _sf_svc._manual_targets = lambda hass, target: [("sf", coord)]
    try:
        return _sf_refusal(_sf_svc.handle_restore_snapshot(coord.hass, _SfNS(data={})))
    finally:
        _sf_svc._manual_targets = held


_sf_undo = _sf_restore(False, {"before_reset": {"stores": {}, "data": {}, "options": {}}})
_sf_none = _sf_restore(True, None)
_sf_undone = _sf_restore(True, {"before_reset": {"stores": {}, "data": {}, "options": {}}})
R.check(
    "D6-s11-09: a reset's undo refused by the unload is not reported as no snapshot; no snapshot still is",
    _sf_undo is not None and _sf_undo[0] == "restore_learned_snapshot_undo_refused"
    and _sf_none is not None and _sf_none[0] == "restore_learned_snapshot_no_snapshot"
    and all(got[2] == _SF_EN["exceptions"][got[0]]["message"].format(**got[1]) for got in (_sf_undo, _sf_none))
    and _sf_undone is None,
    f"{_sf_undo} {_sf_none} {_sf_undone}",
)


# -- D1-s3-79: a failure that lasts is logged once when it starts, and once when it ends --
class _SfLines(_sf_logging.Handler):
    def __init__(self):
        super().__init__(_sf_logging.INFO)
        self.lines = []

    def emit(self, record):
        self.lines.append((record.levelname, record.getMessage()))


async def _sf_repeat(call, refusing, cycles=5):
    """The ERROR lines of ``cycles`` failing calls, and the INFO line of the first one that lands."""
    log, root = _SfLines(), _sf_logging.getLogger("heatpump_optimizer")
    held, disabled = root.level, _sf_logging.root.manager.disable
    _sf_logging.disable(_sf_logging.NOTSET)
    root.setLevel(_sf_logging.INFO)
    root.addHandler(log)
    try:
        for refusing[0] in [True] * cycles + [False] * 2:
            await call()
    finally:
        root.removeHandler(log)
        root.setLevel(held)
        _sf_logging.disable(disabled)
    return (sum(level == "ERROR" for level, _ in log.lines), sum(text.startswith("Resolved") for _, text in log.lines))


def _sf_failing():
    refusing, coord = [False], _sf_coord({"number.freq": _SfState("30", attributes={"min": 20.0, "max": 120.0}),
                                          "switch.pump": _SfState("off")},
                                         compressor_freq_entity="number.freq", freq_control_mode="control",
                                         heat_pump_switch_entity="switch.pump")

    async def refused(*_a, **_k):
        if refusing[0]:
            raise RuntimeError("refused")
    coord.hass.services.async_call = refused
    return refusing, coord


async def _sf_log_counts():
    counts = {}
    for name, topics in (("ECL110 set topic", ("set", None)), ("ECL110 command topic", (None, "cmd"))):
        refusing, coord = _sf_failing()
        counts[name] = await _sf_repeat(
            lambda c=coord, t=topics: _sf_curve.publish_ecl110_topics(c.hass, *t, 0, False, 1, {}), refusing)
    refusing, coord = _sf_failing()
    counts["supply switch"] = await _sf_repeat(lambda: _sf_arb.switch_supply(
        coord.hass, coord.entry, coord.effective_config, "switch.pump", True, "test"), refusing)
    refusing, driven = _sf_failing()
    learners_of(driven).freq_map.recommend = lambda *_a: 45.0

    async def frequency():
        driven._freq_last_write = None
        driven._freq_watchdog.reset()
        await driven._command_frequency()
    counts["compressor frequency"] = await _sf_repeat(frequency, refusing)
    return counts


async def _sf_stand_down():
    """The watchdog's notice after a commanded 45 Hz the entity never follows."""
    coord = _sf_failing()[1]
    coord._commanded_split = lambda: (2.0, 0.0)
    coord._freq_last_write = None  # the boot stamp blocks the first five minutes
    learners_of(coord).freq_map.recommend = lambda *_a: 45.0
    await coord._command_frequency()
    coord.hass.states.set("number.freq", _SfState("90", attributes={"min": 20.0, "max": 120.0}))
    for _ in range(6):
        coord._observe_frequency()
    return [(i[2].get("is_persistent"), i[2]["translation_placeholders"]) for i in coord.hass.issues if notice_key(i[1]) == "freq_watchdog"]


_sf_stood = _fl_aio.run(_sf_stand_down())
R.check(
    "the frequency watchdog's stand-down raises one persistent notice naming the entity",
    _sf_stood == [(True, {"entity": "number.freq"})], f"{_sf_stood}",
)
_sf_counts = _fl_aio.run(_sf_log_counts())
R.check(
    "D1-s3-79: an ECL110 publish, a supply write and a frequency write that fail five cycles running log one ERROR, "
    "and one line when they land again",
    len(_sf_counts) == 4 and set(_sf_counts.values()) == {(1, 1)}, f"{_sf_counts}",
)


def _sf_mode_expiry():
    """(level, notice up) after each of four cycles: read, expired twice, read again."""
    coord, log, root = _sf_coord(), _SfLines(), _sf_logging.getLogger("heatpump_optimizer")
    seen, disabled = [], _sf_logging.root.manager.disable
    _sf_logging.disable(_sf_logging.NOTSET)
    root.addHandler(log)
    try:
        for source in ("sensor", "expired", "expired", "sensor"):
            coord._pump_signals = _SfNS(mode_source=source)
            coord._check_pump_mode_expired()
            seen.append((sum(level == "WARNING" for level, _ in log.lines), "pump_mode_unreadable" in _sf_up(coord.hass)))
    finally:
        root.removeHandler(log)
        _sf_logging.disable(disabled)
    return seen


_sf_expiry = _sf_mode_expiry()
R.check(
    "the unreadable-mode notice warns once when the reading expires, and goes without a warning when it returns",
    _sf_expiry == [(0, False), (1, True), (1, True), (1, False)], f"{_sf_expiry}",
)


# -- D17-s3-05: a manual plan's hot-water slots need a tank, as a boost does --------
def _sf_pin(slots, dhw):
    at = _sf_schedule_hass({}, dhw_enabled=dhw)
    pinned = []

    async def pin(override):
        pinned.append(override)
        return {}
    at.entry.runtime_data.async_apply_manual_plan = pin
    got = _sf_refusal(_sf_svc.handle_apply_manual_plan(at.hass, _SfNS(data=slots)))
    return got[0] if got else len(pinned)


_sf_from = _sf_dt.now(_sf_tz.utc).replace(microsecond=0) + _sf_td(hours=1)
_sf_slot = [{"start": _sf_from.isoformat(), "end": (_sf_from + _sf_td(hours=1)).isoformat()}]
_sf_pins = [_sf_pin(slots, dhw) for slots, dhw in (
    ({"dhw_slots": _sf_slot}, False), ({"dhw_slots": _sf_slot}, True), ({"space_slots": _sf_slot}, False),
    ({"dhw_slots": [], "space_slots": _sf_slot}, False))]
R.check(
    "D17-s3-05: apply_manual_plan refuses hot-water slots on an entry without hot water; with a tank, or with space "
    "slots or an empty hot-water list, the plan is pinned",
    _sf_pins == ["manual_plan_no_hot_water", 1, 1, 1] and "manual_plan_no_hot_water" in _SF_EN["exceptions"],
    f"{_sf_pins}",
)


# -- the unjudged leads -------------------------------------------------------------
def _sf_mass_refused(value):
    """The thermal-mass fields that refuse ``value``, each sent alone."""
    refused = []
    for field in ("house", "slab", "upper_floor", "lower_floor"):
        try:
            _sf_svc.SERVICE_SCHEMA_SET_THERMAL_PARAMS({f"{field}_thermal_mass": value})
        except Exception:  # noqa: BLE001 - voluptuous's own Invalid
            refused.append(field)
    return refused


_sf_masses = {value: len(_sf_mass_refused(value)) for value in (0.099, 0.1, 0.3, 0.5, 60, 80, 80.5)}
R.check(
    "lead 6: set_thermal_parameters refuses each thermal mass the model would raise to its own floor, and each its own options page would",
    _sf_masses == {0.099: 4, 0.1: 3, 0.3: 1, 0.5: 0, 60: 0, 80: 3, 80.5: 4}, f"{_sf_masses}",
)
R.check(
    "lead 5 (does not reproduce): a what-if refuses a wood price or efficiency the options page would, on any fire",
    [_sf_wood._wood_override_fuel({"wood_type": "birch", "wood_packing": next(iter(_sf_wood.WOOD_KWH_M3["birch"])),
                                   "wood_price_sek_m3": price, "wood_furnace_efficiency": eff}, {}) is None
     for price, eff in ((500, 500), (-5, 75), (500, 75))] == [True, True, False],
)
_SF_ROOM = {"room_source_a_kind": "stove", "room_source_a_surface_entity": "sensor.stove"}


def _sf_assign(key, entity, options):
    entry = _SfNS(entry_id="e", data={}, options=dict(options), runtime_data=None, unique_id=None, title="t")
    saved = []
    hass = _SfNS(states=_SfNS(get=lambda e: object()), config=_SfNS(language="en"), config_entries=_SfNS(
        async_entries=lambda *a, **k: [entry], async_entry_for_domain_unique_id=lambda *a: None,
        async_update_entry=lambda e, options, **k: saved.append(options)))
    held = _sf_svc._loaded_entries
    _sf_svc._loaded_entries = lambda h, t=None: [entry]
    try:
        got = _sf_refusal(_sf_svc.handle_assign_entity(hass, _SfNS(data={"key": key, "entity_id": entity})))
    finally:
        _sf_svc._loaded_entries = held
    return got[:2] if got else len(saved)


_sf_shared = {
    "external heat on the stove's sensor": _sf_assign("external_heat_entity", "sensor.stove", _SF_ROOM),
    "the stove's sensor on external heat's": _sf_assign(
        "room_source_a_surface_entity", "sensor.x", {**_SF_ROOM, "external_heat_entity": "sensor.x"}),
    "a sensor of its own": _sf_assign("external_heat_entity", "sensor.other", _SF_ROOM),
    "no room heat source": _sf_assign("external_heat_entity", "sensor.stove", {}),
    "clearing the slot": _sf_assign("external_heat_entity", "", {**_SF_ROOM, "external_heat_entity": "sensor.stove"}),
    "another slot, the sharing already stored": _sf_assign(
        "outdoor_temp_entity", "sensor.out", {**_SF_ROOM, "external_heat_entity": "sensor.stove"}),
}
R.check(
    "assign_entity lead: a sensor the options page calls shared with a room heat source is refused, naming the slot "
    "that holds it; its own sensor, no source, a clear and an unrelated slot are stored",
    list(_sf_shared.values()) == [
        ("assign_entity_shared", {"entity_id": "sensor.stove", "key": "room_source_a_surface_entity"}),
        ("assign_entity_shared", {"entity_id": "sensor.x", "key": "external_heat_entity"}), 1, 1, 1, 1],
    f"{_sf_shared}",
)


R.section("R12-TEXT-act-wrong-first: each device pre-fill text names the route its suggestion really has")
# The routes are read from the two tables the resolver reads, and the field a
# role fills from ``modbus_prefill.infer`` itself. A text that names a route
# names every real one and no other.
_PR_WORDS = {  # catalogue -> (a published definition, the entity's name)
    "strings": ("published definition", "its name"),
    "en": ("published definition", "its name"),
    "da": ("offentliggjort definition", "navnet"),
    "de": ("veröffentlichte Definition", "den Namen"),
    "fi": ("julkaistusta määrittelystä", "nimestä"),
    "nb": ("publisert definisjon", "navnet"),
    "sv": ("publicerad definition", "namnet"),
}
_PR_TABLED = {role for table, _sig, _sep in _fl_dp._SOURCES.values() for role, _scale in table.values()}
_PR_REAL = {
    field: (role in _PR_TABLED, role in _nmp.ROLE_FILTERS)
    for role in _PR_TABLED | set(_nmp.ROLE_FILTERS)
    for field in _fl_mp.infer({role: ("sensor.x", "5", 1.0)}, {})
}
_PR_FILES = [_SP_PKG / "strings.json", *sorted((_SP_PKG / "translations").glob("*.json"))]
R.check("every shipped catalogue has its two route phrases here", {p.stem for p in _PR_FILES} == set(_PR_WORDS))
for _pr_p in _PR_FILES:
    _pr_texts = _fl_json.loads(_pr_p.read_text(encoding="utf-8"))["config"]["step"]["device_prefill"]["data_description"]
    _pr_named = {field: tuple(word in _pr_texts[field] for word in _PR_WORDS[_pr_p.stem]) for field in _PR_REAL}
    _pr_wrong = {f: (named, _PR_REAL[f]) for f, named in _pr_named.items() if any(named) and named != _PR_REAL[f]}
    R.check(f"{_pr_p.stem}: six device pre-fill texts name a route, each the real one",
            not _pr_wrong and sum(any(named) for named in _pr_named.values()) == 6,
            f"(definition, name) told vs real: {_pr_wrong}")



R.section("R12-SEAM-cycle-lifecycle: the offer flags, log latches, fenced causes and the solver process")
# R12-SEAM-cycle-lifecycle's checks that need no set-up entry; the rest drive the real unload in features_actuation.py.
import asyncio as _lc_aio  # noqa: E402
from unittest import mock as _lc_mock  # noqa: E402
from heatpump_optimizer import coordinator as _lc_cm, log_latch as _lc_ll, scenario_offer as _lc_so  # noqa: E402
from heatpump_optimizer import solve_gate as _lc_sg, worker_pipe as _lc_wp  # noqa: E402


def _lc_run(coro):
    return _lc_aio.run(_lc_aio.wait_for(coro, 60))


async def _lc_offer_race():
    """The flags cached when a save lands inside the read, and with no save."""
    out = []
    for saves in (True, False):
        hass, gate = FakeHass(), _lc_aio.Event()

        async def _read(*_a, **_k):
            await gate.wait()
            return {}
        with _lc_mock.patch.object(_lc_so, "load_mapping", _read):
            load = _lc_aio.ensure_future(_lc_so.load_offer_state(hass))
            await _lc_aio.sleep(0)
            if saves:
                await _lc_so.async_save_offer_state(hass, {"connect_declined": True})
            gate.set()
            got = await load
        out.append((got.get("connect_declined"), hass.data[_lc_so._CACHE_KEY].get("connect_declined")))
    return out


_lc_got = _lc_run(_lc_offer_race())
R.check("an offer answer saved while the flags are read stays; control: with no save the read is cached",
        _lc_got == [(True, True), (False, False)], str(_lc_got))


def _lc_latches(others):
    """The keys left on hass once entry A leaves, with or without entry B loaded."""
    hass = FakeHass()
    a, b = FakeEntry(entry_id="lcA", data={"indoor_temp_entity": "sensor.room1", "shared": "sensor.both"},
                     options={"rooms": [{"entity": "sensor.nested"}], "ecl110_displace_set_topic": "a/set"}), \
        FakeEntry(entry_id="lcB", data={"indoor_temp_entity": "sensor.room10", "shared": "sensor.both"})
    a.runtime_data = b.runtime_data = object()
    hass.config_entries.async_entries = lambda _d=None: [a, b] if others else [a]
    for key in ("future_stamp:indoor:sensor.room1", "future_stamp:indoor:sensor.room10", "pump_mode_write:sensor.both",
                "future_stamp:room:sensor.nested", "ecl110_set_topic:a/set", "process_worker_timeout:lcA",
                "process_worker_timeout:lcB", "off_loop_timeout:rank"):
        _lc_ll.log_held(hass, key, True, key)
    _lc_ll.forget_entry(hass, a)
    return sorted(_lc_ll._HELD_CONDITIONS[hass])


R.check("a leaving entry drops its own latches, nested and topic ones too, and no other loaded entry's; alone, all",
        _lc_latches(True) == ["future_stamp:indoor:sensor.room10", "off_loop_timeout:rank",
                              "process_worker_timeout:lcB", "pump_mode_write:sensor.both"]
        and _lc_latches(False) == [], str((_lc_latches(True), _lc_latches(False))))


async def _lc_fences():
    def _bad(text):
        raise ValueError(text)
    with _lc_mock.patch.object(_lc_cm, "_FENCED_CAUSES", {}):
        for i in range(200):
            await _lc_cm._best_effort_cycle_step(lambda i=i: _bad(f"cause {i}"), "lc: %s")
        kept = list(_lc_cm._FENCED_CAUSES)
        return len(kept), kept[-1][1]


R.check("only the newest 64 fenced causes are kept", _lc_run(_lc_fences()) == (64, "ValueError: cause 199"))


async def _lc_stopping(stopping):
    """Whether a job whose worker was killed runs again on a thread."""
    hass, ran = FakeHass(), []
    hass.data[_lc_sg.WORKER_STOPPING] = stopping

    async def _dead(*_a):
        raise _lc_wp.ProcessWorkerUnavailable("killed")
    with _lc_mock.patch.object(_lc_cm, "_await_process", _dead):
        try:
            await _lc_cm._await_off_loop(hass, ran.append, 1)
        except _lc_wp.ProcessWorkerUnavailable:
            return "raised", ran
    return "answered", ran


R.check("a job whose worker Home Assistant's stop killed is not rerun; control: any other lost worker is",
        [_lc_run(_lc_stopping(s)) for s in (True, False)] == [("raised", []), ("answered", [1])])


async def _lc_marks():
    """The writes marked in flight on one key inside two overlapping blocks, after the first, and after both."""
    from heatpump_optimizer import off_restore
    hass, entry, seen = FakeHass(), FakeEntry(entry_id="lc_marks"), []
    async with off_restore.writing(hass, entry, "k"):
        marks = off_restore._RECORDS[entry].writing
        async with off_restore.writing(hass, entry, "k"):
            seen.append(len(marks["k"]))
        seen.append(len(marks["k"]))
    return [*seen, dict(marks)]


R.check("a write in flight is marked until it ends, and the last one takes its key along",
        _lc_run(_lc_marks()) == [2, 1, {}], str(_lc_run(_lc_marks())))


def _lc_send(size, reads):
    """The outcome of a send of ``size`` bytes to a pipe that is read or not."""
    import os
    import threading
    r, w = os.pipe()
    got = []

    def _drain():
        while sum(map(len, got)) < size and (chunk := os.read(r, 65536)):
            got.append(chunk)
    reader = threading.Thread(target=_drain) if reads else None
    job = bytes(range(256)) * (size // 256)
    with os.fdopen(w, "wb") as pipe:
        if reader:
            reader.start()
        out = "hung"

        def _send():
            nonlocal out
            try:
                _lc_wp.send_job(pipe, job)
                out = "sent"
            except _lc_wp.ProcessWorkerTimeout:
                out = "timeout"
        sender = threading.Thread(target=_send, daemon=True)  # one that never ends is left behind
        sender.start()
        sender.join(10)
    if reader:
        reader.join()
    os.close(r)
    return out, b"".join(got) == job


with _lc_mock.patch.object(_lc_wp, "REPLY_FRAME_TIMEOUT_S", 0.3):
    _lc_got = [_lc_send(2 << 20, False), _lc_send(2 << 20, True)]
R.check("a 2 MiB job to a worker that reads nothing times out; control: one that reads gets it whole",
        _lc_got == [("timeout", False), ("sent", True)], str(_lc_got))


R.section("R12-NZONE-LEARNER: zone groups learn their level and their shares on the coordinator's own cycle")

import math as _zn_math  # noqa: E402
from dataclasses import replace as _zn_replace  # noqa: E402
from unittest import mock as _zn_mock  # noqa: E402

import numpy as np  # noqa: E402

from homeassistant.util import dt as _zn_dt  # noqa: E402

from heatpump_optimizer import coordinator as _zn_cm  # noqa: E402
from heatpump_optimizer import room_record as _zn_rr  # noqa: E402
from heatpump_optimizer import zone_groups as _zn_zg  # noqa: E402
from heatpump_optimizer import zone_learning as _zn_zl  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel as _ZnModel, ThermalState as _ZnState  # noqa: E402

_ZN_OFF, _ZN_RIGHT = (1.0, 0.7, 1.4, 1.0), (1.0,) * 4


def _zn_groups(k=4, kinds=("direct", "slab"), **last):
    """``k`` groups of one house, each with a thermostat and a thermometer, joined in a row; ``last`` edits the last one."""
    out = [_zn_zg.ZoneGroupSpec(
        f"g{i}", f"Label {i}", rooms=(f"climate.r{i}",), thermal_mass_kwh_per_k=8.0 / k, emitter_kind=kind,
        slab_mass_kwh_per_k=8.0 / k if kind == "slab" else 0.0, slab_transfer_kw_per_k=2.0 / k if kind == "slab" else 0.0,
        sensor_entity=f"sensor.g{i}", adjacency=((f"g{i + 1}", 0.05),) if i + 1 < k else (),
    ) for i, kind in enumerate((kinds * k)[:k])]
    return (*out[:-1], _zn_replace(out[-1], **last))


def _zn_house(groups, rooms=(), **more):
    """A coordinator with ``groups`` (none: the two floors ``more`` names) and their rooms, or ``rooms``."""
    return Coord(FakeHass({}), FakeEntry(data={
        "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "heat_loss_coefficient": 0.2, "internal_gains": 0.3, "room_temperature_entities": [r for g in groups for r in g.rooms] or list(rooms),
        **({"zone_groups": _zn_zg.serialize_zone_groups(groups)} if groups else {}), **more}))


def _zn_open(params, calls):
    """The plant itself: a closed loop takes nothing, and behind a valve the tank then sees the open ones alone."""
    part = np.maximum(calls if calls.any() else np.ones(len(calls)), 1e-9)
    shares = np.array([g.emitter_share for g in params.zone_groups])
    valved = params.mixing_valve_mode != "none"
    return _zn_replace(
        params, emitter_design_delta_t=params.emitter_design_delta_t * (float(shares.sum() / (shares * part).sum()) if valved else 1.0),
        zone_groups=tuple(_zn_replace(g, emitter_share=float(kw)) for g, kw in zip(params.zone_groups, shares * part)))


async def _zn_inline(_hass, job, *args):
    return job(*args)


def _zn_run(coord, true, days=4, seed=1, sets=None, known=lambda day: True, verdict="separable", window=None, dead=(), apart=True, worker=False):
    """The cycle over a plant of the model's own step: ``(ratio errors, level error, the days the detector was open, each day's ratios)``.

    ``sets``: a set-point per group, whose thermostat opens its own loop; without
    it each group calls at random, by a duty of its own, or, not ``apart``, all the time. ``dead`` sensors do not read.
    The replays run in place unless ``worker``: the pipe to the process costs more than the job.
    """
    params = coord._thermal_params
    if not params.zone_groups:
        params = _zn_replace(params, zone_groups=_zn_zg.legacy_zone_groups(params), zone_loss_ratios=())
    keys = [g.group_id if coord._thermal_params.zone_groups else _zn_cm.LOWER for g in params.zone_groups]
    k, rng = len(keys), np.random.default_rng(seed)
    plant = _zn_replace(params, zone_loss_ratios=tuple(true[:k]))
    state = _ZnState(room_temperature=21.0, outdoor_temperature=0.0, buffer_tank_temperature=32.0,
                     zone_temperatures=tuple(sets or [21.0] * k), zone_slab_temperatures=(24.0,) * k)
    calls, walk, tripped, course = np.ones(k), 0.0, set(), []
    report = {"groups": {g.group_id: {"verdict": verdict} for g in params.zone_groups}}
    process, cycles = _zn_cm._await_process if worker else _zn_inline, int(days * 48)
    with _zn_mock.patch.object(_zn_rr, "report_of", lambda _coord: report), _zn_mock.patch.object(_zn_cm, "_await_process", process), _asyncio.Runner() as loop:
        for i in range(cycles):
            _zn_dt.freeze(datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=30 * i))
            hour, air = (i / 2) % 24, np.array(state.zone_temperatures)
            walk = 0.99 * walk + rng.normal(0, 0.35)
            out, seen = -2 + 4 * _zn_math.sin(2 * _zn_math.pi * (hour - 9) / 24) + walk, air + rng.normal(0, 0.05, k)
            if sets:
                calls = (air < np.array(sets)).astype(float)
            elif apart and i % 3 == 0:
                calls = (rng.random(k) < np.resize((0.5, 0.3, 0.7, 0.5), k)).astype(float)
            heat = 5.2 / k * calls.sum() if sets else min(6.0, max(0.0, 0.2 * (21 - out) - 0.3 + 1.5 * (21 - air.mean())))
            if params.mixing_valve_mode != "none":
                heat = min(9.0, heat + max(0.0, 0.3 * (32 - state.buffer_tank_temperature)))
            coord.hass.states._states.update({
                name: FakeState("unavailable" if name in dead else str(value), unit=unit) for name, value, unit in (
                    ("sensor.indoor", seen[0], "°C"), ("sensor.outdoor", out, "°C"), ("sensor.tank", state.buffer_tank_temperature, "°C"),
                    *((f"sensor.g{z}", t, "°C") for z, t in enumerate(seen)))})
            coord.hass.states._states.update({f"climate.r{z}": FakeState("heat", attributes={
                "current_temperature": float(seen[z]), "temperature": 21.0,
                **({"hvac_action": "heating" if calls[z] else "idle"} if known(i / 48) else {})}) for z in range(k)})
            loop.run(coord._update_current_state())
            # The cycle after reads the heat of the interval between the two, as a meter does.
            coord.hass.states._states["sensor.heat"] = FakeState(str(heat), unit="kW")
            power = heat / coord._thermal_model.compute_cop(out)
            coord.hass.states._states["sensor.power"] = FakeState(str(power), unit="kW")
            coord._current_action = {"power": power}
            now = plant
            if window is not None and i in range(164, 170):
                now = _zn_replace(plant, zone_loss_ratios=tuple(r * (8.0 if z == window else 1.0) for z, r in enumerate(plant.zone_loss_ratios)))
            state = _ZnModel(_zn_open(now, calls)).simulate_step(
                state, 0.0, out, 0.0, 0.0, 0.0, 0.5, hour_of_day=hour, measured_heat_kw=heat)
            if learners_of(coord).vent_cusum.tripped:
                tripped.add(i // 48)
            if i % 48 == 47 or i == cycles - 1:
                course.append(tuple(learners_of(coord).splits[key].ratio for key in keys[1:]))
    _zn_dt.freeze(None)
    return np.array(course[-1]) - np.array(true[1:k]), learners_of(coord).house_heat_loss_scale - 1.0, tripped, course


def _zn_worst(run):
    return round(float(np.abs(run[0]).max()), 3)


_zn_apart = {name: _zn_run(_zn_house(groups), true) for name, groups, true in (
    ("four groups, ratios off", _zn_groups(), _ZN_OFF),
    ("radiators", _zn_groups(kinds=("direct",)), _ZN_OFF), ("slabs", _zn_groups(kinds=("slab",)), _ZN_OFF),
    ("null control, the configuration right", _zn_groups(), _ZN_RIGHT))}
R.check("rooms that call apart: every ratio within 0.05 and the level within 0.04 after four days, on radiators, slabs and both",
        all(_zn_worst(run) < 0.05 and abs(run[1]) < 0.04 for run in _zn_apart.values()),
        f"{ {n: (_zn_worst(r), round(r[1], 3)) for n, r in _zn_apart.items()} }")
_zn_eight = _zn_house(_zn_groups(8))
_zn_wide = _zn_run(_zn_eight, _ZN_OFF * 2, days=3)
R.check("eight groups: every ratio within 0.05 after three days, and what is configured of a group, its conductances too, stays as it was",
        _zn_worst(_zn_wide) < 0.05 and _zn_eight._thermal_params.zone_groups == _zn_groups(8), f"{_zn_worst(_zn_wide)} {_zn_wide[1]:.3f}")
with _zn_mock.patch.object(_zn_zl, "replay_params", lambda params, _calls: params):
    _zn_fixed = _zn_run(_zn_house(_zn_groups()), _ZN_OFF, days=2)
R.check("... null control: with the heat split as configured whoever calls, the same house is over 0.25 wrong",
        _zn_worst(_zn_fixed) > 0.25, f"{_zn_worst(_zn_fixed)}")

_zn_silent = {name: _zn_run(_zn_house(_zn_groups()), _ZN_RIGHT, sets=sets, days=3, known=lambda day: False) for name, sets in (
    ("first group 2.5 K warmer", [23.5, 21.0, 21.0, 21.0]), ("first group 2.5 K cooler", [18.5, 21.0, 21.0, 21.0]))}
R.check("own thermostats that report no calling: the level stays within 0.04 of the truth whatever the first group's set-point, "
        "the open-window detector stays shut, and every ratio stays exactly 1.0",
        all(abs(run[1]) < 0.04 and not run[2] and _zn_worst(run) == 0.0 for run in _zn_silent.values()),
        f"{ {n: (round(r[1], 3), r[2], _zn_worst(r)) for n, r in _zn_silent.items()} }")
_zn_real_mean = LEARNERS_CODE._learned_zone_temperature


def _zn_first_alone(state, params, read=None, by_loss=False):
    return _zn_real_mean(state, params, read and (True, False, False, False), by_loss=by_loss)


with _zn_mock.patch.object(LEARNERS_CODE, "_learned_zone_temperature", _zn_first_alone):
    _zn_first = _zn_run(_zn_house(_zn_groups()), _ZN_RIGHT, sets=[23.5, 21.0, 21.0, 21.0], known=lambda day: False)
R.check("... null control: read on the first group alone, the level of the warmer house is over 0.12 wrong",
        abs(_zn_first[1]) > 0.12, f"{_zn_first[1]:.3f}")

_zn_joint = {name: _zn_run(_zn_house(_zn_groups()), true, sets=[23.5, 21.0, 21.0, 21.0], days=3) for name, true in (
    ("ratios off", _ZN_OFF), ("null control, right", _ZN_RIGHT))}
R.check("first group warmer, calling reported: the level within 0.08 and the ratios within 0.15, learned together with the slabs carried",
        all(abs(run[1]) < 0.08 and _zn_worst(run) < 0.15 for run in _zn_joint.values()),
        f"{ {n: (round(r[1], 3), _zn_worst(r)) for n, r in _zn_joint.items()} }")

_zn_gap = _zn_run(_zn_house(_zn_groups()), _ZN_OFF, known=lambda day: not 143 / 48 <= day < 4, days=5)
_zn_course = _zn_gap[3]
R.check("a day without calling reports: the ratios stand still through it, and learn on undisturbed after it",
        _zn_course[3] == _zn_course[2] != _zn_course[1] and _zn_course[4] != _zn_course[3] and _zn_worst(_zn_gap) < 0.06,
        f"{_zn_course[1:]} {_zn_worst(_zn_gap)}")

_zn_draughts = {z: _zn_run(_zn_house(_zn_groups()), _ZN_RIGHT, sets=[21.0] * 4, window=z) for z in (2, None)}
R.check("a window open for three hours in one group trips the detector; null control, no window does not",
        _zn_draughts[2][2] and not _zn_draughts[None][2], f"{[r[2] for r in _zn_draughts.values()]}")


def _zn_still(groups=None, days=1, **how):
    """The ratios, their counts and the level's count after a day, why each ratio stood still, and the coordinator."""
    coord = _zn_house(groups or _zn_groups())
    ratios = _zn_run(coord, _ZN_OFF, days=days, **how)[3][-1]
    counts = [learners_of(coord).splits[f"g{z}"].samples for z in (1, 2, 3)]
    return ratios, counts, learners_of(coord).house_heat_loss_samples, _zn_zl.watch_of(record_owner(coord), coord._thermal_params).held, coord


_zn_every = {
    "a group without rooms": (_zn_still(_zn_groups(rooms=())), "calling_unknown:g3"),
    "a group with a plain sensor only": (_zn_still(_zn_groups(rooms=("sensor.g3",))), "calling_unknown:g3"),
    "no thermostat reports": (_zn_still(known=lambda day: False), "calling_unknown:g0"),
    **{code: (_zn_still(verdict=code), f"{code}:") for code in ("collinear", "short_history")}}
R.check("one group whose calling is unknown, or a verdict other than separable: every ratio stays exactly 1.0 with no sample, "
        "each says why, and the level learns on",
        all(got[0] == (1.0,) * 3 and got[1] == [0, 0, 0] and got[2] > 40 and len(got[3]) == 3
            and all(why.startswith(want) for why in got[3].values()) for got, want in _zn_every.values()),
        f"{ {n: (*g[:4], w) for n, (g, w) in _zn_every.items()} }")
_zn_reported = _zn_still(worker=True)
R.check("... null control: the same house, every group reporting and separable, learns all three",
        min(_zn_reported[1]) > 40 and _zn_reported[3] == {} and 1.0 not in _zn_reported[0], f"{_zn_reported[:4]}")
_zn_dead, _zn_none = _zn_still(dead=("sensor.g3",)), _zn_still(_zn_groups(sensor_entity=None))
R.check("a thermometer that does not read, or none at all, holds its own group alone; the neighbour that borders it learns",
        _zn_dead[0][2] == _zn_none[0][2] == 1.0 and _zn_dead[1][2] == _zn_none[1][2] == 0 and min(_zn_dead[1][:2] + _zn_none[1][:2]) > 40
        and _zn_dead[3] == {"g3": "unread:g3"} and _zn_none[3] == {"g3": "no_sensor:g3"},
        f"{_zn_dead[:4]} {_zn_none[:4]}")
_zn_blind = _zn_still(dead=("sensor.outdoor",))
R.check("no outdoor reading freezes level and ratios by the lower floor's own reason",
        _zn_blind[0] == (1.0,) * 3 and _zn_blind[2] == 0 and dict(_zn_blind[4]._learner_freezes).get("lower", "").endswith(":outdoor_temp_entity"),
        f"{_zn_blind[:4]} {dict(_zn_blind[4]._learner_freezes)}")

_zn_valve = {"mixing_valve_mode": "manual", "mixing_valve_target": 22.0, "buffer_tank_volume": 500, "buffer_tank_temp_entity": "sensor.tank"}
_zn_valved = _zn_run(_zn_house(_zn_groups(), thermal_power_entity="sensor.heat", **_zn_valve), _ZN_OFF, days=3)
R.check("behind a mixing valve with the pump's heat metered, the ratios are within 0.05",
        _zn_worst(_zn_valved) < 0.05, f"{_zn_worst(_zn_valved)} level {_zn_valved[1]:.3f}")

_ZN_FLOORS = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "lower_floor_temp_entity": "sensor.g1",
              "heat_pump_power_entity": "sensor.power"}
_zn_stated = tuple(_zn_replace(g, rooms=(f"climate.r{z}",), sensor_entity=f"sensor.g{z}")
                   for z, g in enumerate(_zn_zg.legacy_zone_groups(_zn_house((), **_ZN_FLOORS)._thermal_params)))
_zn_two = {true: [_zn_run(_zn_house(groups, **_ZN_FLOORS), (1.0, true), apart=False, days=days)[3][-1][0] for groups in ((), _zn_stated)]
           for true, days in ((1.15, 5), (1.0, 2))}
R.check("two floors stated as two groups that report calling learn the lower floor's own ratio to 0.06, off by 1.15 and right",
        all(abs(floors - groups) < 0.05 and abs(groups - true) < 0.06 for true, (floors, groups) in _zn_two.items()), f"{_zn_two}")

_zn_facts = _zn_cm._freeze_facts


def _zn_frozen(groups, more=(), **facts):
    """(ratios, their counts, the reason noted) after half a day whose cycles all carry ``facts``."""
    coord = _zn_house(groups, **{**(_ZN_FLOORS if not groups else {}), **dict(more)})
    with _zn_mock.patch.object(_zn_cm, "_freeze_facts", lambda c, since=None: _zn_replace(_zn_facts(c, since), **facts)):
        _zn_run(coord, _ZN_OFF, days=0.5, apart=bool(groups))
    learned = [split for zone, split in learners_of(coord).splits.items() if (zone == _zn_cm.LOWER) is not bool(groups)]
    return {s.ratio for s in learned}, {s.samples for s in learned}, dict(coord._learner_freezes).get("lower")


_zn_whys = {name: [_zn_frozen(groups, **facts) for groups in ((), _zn_groups())] for name, facts in (
    ("defrost", {"defrosting": True}), ("a stove", {"external_heat": True}), ("a window", {"ventilation": True}), ("cooling", {"signals": "cooling"}))}
R.check("what freezes the lower floor's ratio freezes every group's, by the same reason: defrost, a stove, a window, cooling",
        all(floors == groups == ({1.0}, {0}, floors[2]) and floors[2] for floors, groups in _zn_whys.values()), f"{_zn_whys}")
_zn_free = {name: [_zn_frozen(groups, more, **facts) for groups in ((), _zn_groups())] for name, more, facts in (
    ("nothing", (), {}), ("away", (), {"away": True}), ("a valve, no meter", {**_zn_valve, "heat_pump_power_entity": None}, {}))}
R.check("... null control: a day without any of them teaches both, and so does one that stops neither: away, or a valve on the commanded heat",
        all(1.0 not in ratios and 0 not in counts and why is None for pair in _zn_free.values() for ratios, counts, why in pair), f"{_zn_free}")


# --- The zone-group editor, in the setup and options flows --------------------
import asyncio as _ze_aio  # noqa: E402
import dataclasses as _ze_dc  # noqa: E402

from heatpump_optimizer import config_flow as _ze_cf, const as _ze_c, zone_answers as _ze_za, zone_flow as _ze_zf  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters as _ZeTP  # noqa: E402

_ZE_ROOMS = ["sensor.kitchen", "climate.bed", "sensor.cellar"]
_ZE_KITCHEN = {_ze_zf.FIELD_LABEL: "Kitchen", _ze_zf.FIELD_ROOMS: [_ZE_ROOMS[0]], _ze_zf.FIELD_EMITTER: "slab",
               _ze_zf.FIELD_AREA: 40.0, _ze_zf.FIELD_LOSS: 1.0}
_ZE_BED = {**_ZE_KITCHEN, _ze_zf.FIELD_LABEL: "Bedroom", _ze_zf.FIELD_ROOMS: [_ZE_ROOMS[1]],
           _ze_zf.FIELD_EMITTER: "direct", _ze_zf.FIELD_DAY: 19.0}
_ZE_CELLAR = {**_ZE_KITCHEN, _ze_zf.FIELD_LABEL: "Cellar", _ze_zf.FIELD_ROOMS: [_ZE_ROOMS[2]],
              _ze_zf.FIELD_EMITTER: "none", _ze_zf.FIELD_DAY: 12.0}


def _ze_keys(shown):
    keys = []

    def walk(schema):
        for marker, value in schema.schema.items():
            keys.append(str(marker))
            if isinstance(getattr(value, "schema", None), type(schema)):
                walk(value.schema)
    walk(shown["data_schema"])
    return keys


def _ze_run(flow, step, user_input=None):
    return _ze_aio.run(getattr(flow, f"async_step_{step}")(user_input))


def _ze_add(flow, zone, rooms=None):
    """Pick "add" on the list, then submit one zone; the wizard reposts its rooms."""
    held = {} if rooms is None else {_ze_c.CONF_ROOM_TEMPERATURE_ENTITIES: rooms}
    _ze_run(flow, "zone_groups", {**held, _ze_zf.FIELD_PICK: _ze_zf.PICK_ADD})
    return _ze_run(flow, "zone_group", dict(zone))


def _ze_options(data):
    entry = FakeEntry(data=dict(data), unique_id="ze")
    hass = FakeHass()
    hass.config_entries.entries.append(entry)
    flow = _ze_cf.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
    flow.hass = hass
    return flow, entry


# Wizard, the editor not asked for: the page's untouched post.
_ze_w = _ze_cf.HeatPumpOptimizerConfigFlow()
_ze_w.hass = FakeHass()
_ze_page = _ze_run(_ze_w, "zones")
_ze_next = _ze_run(_ze_w, "zones", {"two_zone": False, _ze_zf.FIELD_EDITOR: False})
R.check("wizard zones page offers the editor; untouched it goes on to hot water and stores neither key",
        _ze_zf.FIELD_EDITOR in _ze_keys(_ze_page) and _ze_next["step_id"] == "dhw"
        and not {_ze_zf.FIELD_EDITOR, _ze_c.CONF_ZONE_GROUPS} & set(_ze_w._data)
        and _ze_w._data[_ze_c.CONF_TWO_ZONE_MODE] == _ze_c.TWO_ZONE_MODE_OFF, str(_ze_w._data))

# Wizard, three zones.
_ze_w = _ze_cf.HeatPumpOptimizerConfigFlow()
_ze_w.hass = FakeHass()
_ze_list = _ze_run(_ze_w, "zones", {_ze_zf.FIELD_EDITOR: True})
for _ze_zone in (_ZE_KITCHEN, _ZE_BED, _ZE_CELLAR):
    _ze_shown = _ze_add(_ze_w, _ze_zone, _ZE_ROOMS)
_ze_done = _ze_run(_ze_w, "zone_groups", {_ze_c.CONF_ROOM_TEMPERATURE_ENTITIES: _ZE_ROOMS,
                                           _ze_zf.FIELD_PICK: _ze_zf.PICK_DONE})
_ze_stored = _ze_za.stored_groups(_ze_w._data)
R.check("wizard three zones: the list asks the rooms, done stores three groups with their rooms and goes on",
        _ze_list["step_id"] == "zone_groups" and _ze_c.CONF_ROOM_TEMPERATURE_ENTITIES in _ze_keys(_ze_list)
        and _ze_shown["step_id"] == "zone_groups" and _ze_done["step_id"] == "dhw"
        and [(g.label, g.rooms) for g in _ze_stored]
        == [("Kitchen", (_ZE_ROOMS[0],)), ("Bedroom", (_ZE_ROOMS[1],)), ("Cellar", (_ZE_ROOMS[2],))]
        and _ze_w._data[_ze_c.CONF_ROOM_TEMPERATURE_ENTITIES] == _ZE_ROOMS
        and _ze_zf.FIELD_EDITOR not in _ze_w._data, str(_ze_w._data))
_ze_many = _ze_run(_ze_w, "zone_groups", {_ze_c.CONF_ROOM_TEMPERATURE_ENTITIES: [f"sensor.r{n}" for n in range(33)]})
R.check("wizard: more rooms than the list holds is refused and nothing is stored",
        _ze_many["errors"] == {_ze_c.CONF_ROOM_TEMPERATURE_ENTITIES: "too_many_rooms"}
        and _ze_w._data[_ze_c.CONF_ROOM_TEMPERATURE_ENTITIES] == _ZE_ROOMS, str(_ze_many.get("errors")))

# Options: null control, add, refusals.
_ze_base = {_ze_c.CONF_ROOM_TEMPERATURE_ENTITIES: _ZE_ROOMS}
_ze_o, _ze_entry = _ze_options(_ze_base)
_ze_run(_ze_o, "zone_groups")
_ze_null = _ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_DONE})
R.check("options, no groups: done returns to the menu and writes nothing",
        _ze_null["type"] == "menu" and _ze_entry.options == {}, str(_ze_entry.options))

_ze_run(_ze_o, "zone_groups")
_ze_add(_ze_o, _ZE_KITCHEN)
_ze_dup_label = _ze_add(_ze_o, {**_ZE_BED, _ze_zf.FIELD_LABEL: " kitchen "})
_ze_dup_room = _ze_run(_ze_o, "zone_group", {**_ZE_BED, _ze_zf.FIELD_ROOMS: [_ZE_ROOMS[0]]})
_ze_cold = _ze_run(_ze_o, "zone_group", {k: v for k, v in _ZE_CELLAR.items() if k != _ze_zf.FIELD_DAY})
_ze_long = _ze_run(_ze_o, "zone_group", {**_ZE_BED, _ze_zf.FIELD_LABEL: "x" * (_ze_za.LABEL_MAX_CHARS + 1)})
_ze_warm = _ze_run(_ze_o, "zone_group", _ZE_CELLAR)
R.check("options: a taken label, a taken room, an emitterless zone without a target and a long label are refused",
        [r.get("errors") for r in (_ze_dup_label, _ze_dup_room, _ze_cold, _ze_long)]
        == [{"zone_label": "zone_label_taken"}, {"zone_rooms": "zone_room_taken"},
            {"zone_day_c": "zone_target_needed"}, {"zone_label": "zone_label_too_long"}],
        str([r.get("errors") for r in (_ze_dup_label, _ze_dup_room, _ze_cold, _ze_long)]))
R.check("options: the same emitterless zone with a target is accepted",
        _ze_warm["step_id"] == "zone_groups" and "Cellar" in _ze_warm["description_placeholders"]["zones"],
        str(_ze_warm))
_ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_DONE})
_ze_added = _ze_za.stored_groups(_ze_entry.options)
R.check("options add: done writes both zones", [g.label for g in _ze_added] == ["Kitchen", "Cellar"],
        str(_ze_entry.options))

_ze_o2, _ze_e2 = _ze_options(_ze_base)
_ze_run(_ze_o2, "zone_groups")
_ze_add(_ze_o2, _ZE_CELLAR)
_ze_none = _ze_run(_ze_o2, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_DONE})
R.check("options: zones none of which has an emitter are not stored",
        _ze_none["errors"] == {"base": "zone_no_emitter"} and _ze_e2.options == {}, str(_ze_none))

# Edit: a stored actuation slot survives and is in no schema.
_ze_slot = {"climate_entities": ["climate.bed"]}
_ze_held = _ze_za.build_groups(
    [_ze_za.ZoneAnswer("Kitchen", area_m2=40.0), _ze_za.ZoneAnswer("Bedroom")], _ze_base, _ZeTP.from_config(_ze_base))
_ze_held[0]["actuation_slot"] = _ze_slot
_ze_o, _ze_entry = _ze_options({**_ze_base, _ze_c.CONF_ZONE_GROUPS: _ze_held})
_ze_o.hass.config_entries.entries[0].options.clear()
_ze_top = _ze_run(_ze_o, "zone_groups")
_ze_one = _ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: "zone_1"})
_ze_run(_ze_o, "zone_group", {**_ZE_KITCHEN, _ze_zf.FIELD_LABEL: "Hall"})
_ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_DONE})
_ze_edited = _ze_za.stored_groups(_ze_entry.options)
R.check("options edit: the zone keeps its id and actuation slot under a new label",
        [g.label for g in _ze_edited] == ["Hall", "Bedroom"]
        and _ze_edited[0].group_id == _ze_held[0]["group_id"]
        and _ze_entry.options[_ze_c.CONF_ZONE_GROUPS][0]["actuation_slot"]["climate_entities"] == ["climate.bed"],
        str(_ze_entry.options))
R.check("no editor schema carries the actuation slot",
        not [k for k in _ze_keys(_ze_top) + _ze_keys(_ze_one) if "actuation" in k], str(_ze_keys(_ze_one)))

_ze_run(_ze_o, "zone_groups")
_ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: "zone_2"})
_ze_run(_ze_o, "zone_group", {_ze_zf.FIELD_REMOVE: True})
_ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_DONE})
R.check("options remove: the removed zone is gone", [g.label for g in _ze_za.stored_groups(_ze_entry.options)] == ["Hall"],
        str(_ze_entry.options))
_ze_run(_ze_o, "zone_groups")
_ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: "zone_1"})
_ze_run(_ze_o, "zone_group", {_ze_zf.FIELD_REMOVE: True})
_ze_reopened = _ze_run(_ze_o, "zone_groups")
R.check("options: opening the list afresh shows the stored zones, not an abandoned draft",
        "Hall" in _ze_reopened["description_placeholders"]["zones"], str(_ze_reopened["description_placeholders"]))
_ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_CLEAR})
R.check("options clear: the stored groups become None",
        _ze_entry.options[_ze_c.CONF_ZONE_GROUPS] is None, str(_ze_entry.options))

# The two-zone question is hidden only while groups are stored.
_ze_shows = []
for _ze_cfg in (_ze_base, {**_ze_base, _ze_c.CONF_ZONE_GROUPS: _ze_held}):
    _ze_o, _ = _ze_options(_ze_cfg)
    _ze_shows.append((
        _ze_c.CONF_TWO_ZONE_MODE in _ze_keys(_ze_run(_ze_o, "thermal_model_zones")),
        "two_zone" in _ze_keys(_ze_run(_ze_o, "quick_setup"))))
R.check("the two-zone question shows on both pages without stored groups and on neither with them",
        _ze_shows == [(True, True), (False, False)], str(_ze_shows))
_ze_listed = []
for _ze_cfg in (_ze_base, {**_ze_base, _ze_c.CONF_ZONE_GROUPS: _ze_held}):
    _ze_o, _ = _ze_options(_ze_cfg)
    _ze_text = _ze_run(_ze_o, "all_settings")["description_placeholders"]["settings_text"]
    _ze_listed.append(f"[{_ze_c.CONF_TWO_ZONE_MODE}]" in _ze_text)
R.check("the all-settings text lists the two-zone mode only while no groups are stored",
        _ze_listed == [True, False], str(_ze_listed))

# An assistant's list, through the save table's row.
_ze_errors, _ze_saved = _ze_aio.run(_ze_cf._SAVES[_ze_c.CONF_ZONE_GROUPS](
    None, "zone_groups", {_ze_c.CONF_ZONE_GROUPS: [{"label": "A", "rooms": [1], "area_m2": 20}]}, _ze_base))
_ze_refused = _ze_aio.run(_ze_cf._SAVES[_ze_c.CONF_ZONE_GROUPS](
    None, "zone_groups", {_ze_c.CONF_ZONE_GROUPS: []}, _ze_base))[0]
R.check("an assistant's zones are saved as groups, and an empty list is refused",
        _ze_errors == {} and _ze_saved[_ze_c.CONF_ZONE_GROUPS][0]["rooms"] == [_ZE_ROOMS[0]]
        and _ze_refused == {"base": "zone_groups_refused"}, str((_ze_errors, _ze_saved, _ze_refused)))


# Night above day, a refused stored list, and stored numbers off any grid.
_ze_o, _ze_e = _ze_options(_ze_base)
_ze_run(_ze_o, "zone_groups")
_ze_hot = _ze_add(_ze_o, {**_ZE_BED, _ze_zf.FIELD_NIGHT: _ZE_BED[_ze_zf.FIELD_DAY] + 1.0})
_ze_even = _ze_run(_ze_o, "zone_group", {**_ZE_BED, _ze_zf.FIELD_NIGHT: _ZE_BED[_ze_zf.FIELD_DAY]})
_ze_night = [{"label": "A", "area_m2": 20, "day_c": 19, "night_c": 20}]
try:
    _ze_za.suggested_answers(_ze_night, _ze_base)
    _ze_said = ""
except ValueError as err:
    _ze_said = str(err)
_ze_row = _ze_aio.run(_ze_cf._SAVES[_ze_c.CONF_ZONE_GROUPS](
    None, "zone_groups", {_ze_c.CONF_ZONE_GROUPS: _ze_night}, _ze_base))[0]
R.check("night above day is refused by the form and the assistant; night equal to day is taken",
        _ze_hot["errors"] == {_ze_zf.FIELD_NIGHT: "zone_night_above_day"} and _ze_even["step_id"] == "zone_groups"
        and "night above day" in _ze_said and _ze_row == {"base": "zone_groups_refused"},
        str((_ze_hot.get("errors"), _ze_said, _ze_row)))

_ze_o, _ze_e = _ze_options({**_ze_base, _ze_c.CONF_ZONE_GROUPS: [{"group_id": "x"}]})
_ze_list = _ze_run(_ze_o, "zone_groups")
_ze_picks = [o["value"] for m, w in _ze_list["data_schema"].schema.items() if str(m) == _ze_zf.FIELD_PICK
             for o in w.config["options"]]
_ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_CLEAR})
R.check("a stored list no load would use shows as no zones and can still be cleared",
        _ze_za.stored_groups({_ze_c.CONF_ZONE_GROUPS: [{"group_id": "x"}]}) == ()
        and _ze_zf.PICK_CLEAR in _ze_picks and _ze_e.options == {_ze_c.CONF_ZONE_GROUPS: None},
        str((_ze_picks, _ze_e.options)))

_ze_odd = _ze_za.build_groups(
    [_ze_za.ZoneAnswer("A", area_m2=22.537, loss_factor=1.2345, day_c=21.3, night_c=18.17),
     _ze_za.ZoneAnswer("B")], _ze_base, _ZeTP.from_config(_ze_base))
_ze_o, _ze_e = _ze_options({**_ze_base, _ze_c.CONF_ZONE_GROUPS: _ze_odd})
_ze_run(_ze_o, "zone_groups")
_ze_form = _ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: "zone_1"})
_ze_shown = {str(m): (m.default() if callable(m.default) else m.description["suggested_value"])
             for m in _ze_form["data_schema"].schema if callable(m.default) or m.description}
_ze_steps = {str(m): w.config["step"] for m, w in _ze_form["data_schema"].schema.items()
             if type(w).__name__ == "NumberSelector"}
_ze_after = _ze_run(_ze_o, "zone_group", _ze_form["data_schema"](_ze_shown))
R.check("stored numbers off any grid are shown, take any step and submit untouched",
        (_ze_shown[_ze_zf.FIELD_AREA], _ze_shown[_ze_zf.FIELD_LOSS], _ze_shown[_ze_zf.FIELD_DAY])
        == (22.537, 1.2345, 21.3) and set(_ze_steps.values()) == {"any"} and len(_ze_steps) == 4
        and _ze_after["step_id"] == "zone_groups", str((_ze_shown, _ze_steps, _ze_after.get("errors"))))

# D12: three zones saved through the options editor in every shape of house and plant.
_ZE_SHAPES = {
    "single zone": {},
    "two zones on": {_ze_c.CONF_TWO_ZONE_MODE: "on"},
    "two zones from floor keys": {_ze_c.CONF_TWO_ZONE_MODE: "auto", _ze_c.CONF_UPPER_FLOOR_THERMAL_MASS: 4.0,
                                  _ze_c.CONF_LOWER_FLOOR_THERMAL_MASS: 9.0},
}
_ZE_VALVE = {_ze_c.CONF_MIXING_VALVE_MODE: "manual"}
_ZE_PLANTS = {
    "no valve": {},
    "throttling valve": _ZE_VALVE,
    "slab fed direct": {**_ZE_VALVE, _ze_c.CONF_TOPOLOGY_LAYOUT: _ze_c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB},
    "buffer as store": {**_ZE_VALVE, _ze_c.CONF_BUFFER_TANK_VOLUME: 500.0},
    "wood tank": {**_ZE_VALVE, _ze_c.CONF_WOOD_FURNACE_ENABLED: True,
                  _ze_c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top", _ze_c.CONF_WOOD_TANK_VOLUME: 500.0},
}


def _ze_cell(data):
    """What is wrong with three zones saved and cleared over ``data``, as a list."""
    key, wrong = _ze_c.CONF_ZONE_GROUPS, []
    before = _ZeTP.from_config(data)
    flow, entry = _ze_options(data)
    _ze_run(flow, "zone_groups")
    _ze_run(flow, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_DONE})
    if entry.options:
        wrong.append("an empty finish wrote")
    _ze_run(flow, "zone_groups")
    for zone in (_ZE_KITCHEN, _ZE_BED, _ZE_CELLAR):
        _ze_add(flow, zone)
    _ze_run(flow, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_DONE})
    stored = entry.options.get(key)
    config = {**entry.data, **entry.options}
    house = _ZeTP.from_config(config)
    if stored is None or len(house.zone_groups) != 3:
        return [*wrong, "not stored or not loaded"]
    again = _ze_za.build_groups(_ze_za.answers_of(config), config, house)
    _ze_run(flow, "zone_groups")
    _ze_run(flow, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_DONE})
    if again != stored or entry.options[key] != stored:
        wrong.append("a rebuild moved the stored groups")
    slab = sum(g.slab_mass_kwh_per_k for g in house.zone_groups)
    between = sum(weight for g in house.zone_groups for _, weight in g.adjacency)
    if not np.isclose(slab, house.slab_thermal_mass) or not np.isclose(between, house.inter_zone_transfer):
        wrong.append(f"slab {slab} or conductance {between} not the house's")
    direct = data.get(_ze_c.CONF_TOPOLOGY_LAYOUT) == _ze_c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB
    if [g.bypasses_valve for g in house.zone_groups] != [direct, False, False]:
        wrong.append("bypass differs from the plant")
    if before.wood_tank_configured and not house.two_tank_modelled:
        wrong.append("the wood tank is no longer modelled")
    _ze_run(flow, "zone_groups")
    _ze_run(flow, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_CLEAR})
    if _ZeTP.from_config({**entry.data, **entry.options}) != before:
        wrong.append("clearing did not restore the house")
    return wrong


_ze_wrong, _ze_seen = {}, set()
for _ze_shape, _ze_s in _ZE_SHAPES.items():
    for _ze_plant, _ze_p in _ZE_PLANTS.items():
        for _ze_dhw in (False, True):
            _ze_data = {**_ze_base, **_ze_s, **_ze_p, _ze_c.CONF_DHW_ENABLED: _ze_dhw}
            _ze_h = _ZeTP.from_config(_ze_data)
            _ze_seen.add((_ze_h.two_zone_enabled, _ze_h.slab_fed_direct, _ze_h.buffer_is_store,
                          _ze_h.wood_tank_configured, _ze_h.dhw_enabled))
            if _ze_found := _ze_cell(_ze_data):
                _ze_wrong[f"{_ze_shape} / {_ze_plant} / dhw {_ze_dhw}"] = _ze_found
R.check("the combination cells reach two zones, a direct slab, a store, a wood tank and hot water",
        all({row[i] for row in _ze_seen} == {False, True} for i in range(5)), str(sorted(_ze_seen)))
R.check("every house x plant x hot water cell: saved zones load, rebuild unchanged, keep slab and coupling, "
        "clear back to the house, and an empty finish writes nothing", not _ze_wrong, str(_ze_wrong))

# The plant changed under stored zones: the plan runs on the new plant at once, as
# if the zones had been saved in it, and a later save changes nothing.
from heatpump_optimizer import hybrid_source as _ze_hy, room_source as _ze_rs, services as _ze_sv  # noqa: E402

_ZE_WOOD = _ZE_PLANTS["wood tank"]
_ZE_DIRECT = _ZE_PLANTS["slab fed direct"]
#: Each plant: its settings, the layout a house of three zones runs in it, and why a hybrid source may not.
_ZE_CHANGES = {
    "no valve": ({}, "no_valve", "hybrid_needs_valve"),
    "throttling valve": (_ZE_VALVE, "single_tank_valve", None),
    "one tank chosen": ({**_ZE_VALVE, _ze_c.CONF_TOPOLOGY_LAYOUT: "single_tank_valve"}, "single_tank_valve", None),
    "slab fed direct": (_ZE_DIRECT, "valve_upper_direct_slab", "hybrid_direct_slab"),
    "direct, valve removed": ({**_ZE_DIRECT, _ze_c.CONF_MIXING_VALVE_MODE: "none"}, "no_valve", "hybrid_needs_valve"),
    "buffer as store": (_ZE_PLANTS["buffer as store"], "single_tank_valve", None),
    "wood tank": (_ZE_WOOD, "two_tank_4way", "hybrid_two_tank"),
    "wood tank, direct chosen": ({**_ZE_DIRECT, **_ZE_WOOD}, "two_tank_4way", "hybrid_two_tank"),
    "wood tank, one tank chosen": (
        {**_ZE_WOOD, _ze_c.CONF_TOPOLOGY_LAYOUT: "single_tank_valve"}, "single_tank_valve", "hybrid_with_wood"),
}
_ZE_SOURCES = {
    "heat pump alone": {},
    "hybrid source": {_ze_c.CONF_HYBRID_SOURCE_ENABLED: True, _ze_c.CONF_HYBRID_SOURCE_CAPACITY_KW: 6.0},
    "stove in the bedroom": {
        _ze_c.CONF_ROOM_SOURCE_A_KIND: "stove", _ze_c.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.stove",
        _ze_c.CONF_ROOM_SOURCE_A_ZONE: "bedroom"},
}
_ZE_THREE = (_ze_za.ZoneAnswer("Kitchen", emitter="slab", area_m2=40.0), _ze_za.ZoneAnswer("Bedroom"),
             _ze_za.ZoneAnswer("Cellar", emitter="none", day_c=12.0))


def _ze_saved_in(config, answers=_ZE_THREE):
    return {**config, _ze_c.CONF_ZONE_GROUPS: _ze_za.build_groups(answers, config, _ZeTP.from_config(config))}


def _ze_moved(rest, was, now):
    """What is wrong with zones saved in plant ``was`` once the entry holds plant ``now``, as a list."""
    settings, layout, refused = _ZE_CHANGES[now]
    fresh = _ZeTP.from_config(_ze_saved_in({**rest, **settings}))
    held = {**rest, **settings, _ze_c.CONF_ZONE_GROUPS: _ze_saved_in(
        {**rest, **_ZE_CHANGES[was][0]})[_ze_c.CONF_ZONE_GROUPS]}
    wrong = []
    for when, config in (("at once", held), ("after a save", _ze_saved_in(held, _ze_za.answers_of(held)))):
        house = _ZeTP.from_config(config)
        around = [g.bypasses_valve for g in house.zone_groups]
        if house != fresh or house.topology_layout != layout or around != [layout == "valve_upper_direct_slab", False, False]:
            wrong.append(f"{when}: {house.topology_layout}, around the valve {around}")
        if _ze_hy.refusal({**config, **_ZE_SOURCES["hybrid source"]}) != refused:
            wrong.append(f"{when}: a hybrid source is told {_ze_hy.refusal(config)}")
        if _ZE_SOURCES["stove in the bedroom"].items() <= config.items() and [
                spec.zone for spec in _ze_rs.specs(config)] != ["bedroom"]:
            wrong.append(f"{when}: the stove left its zone")
    return wrong


_ze_pairs = {
    f"{shape} / {source} / {was} -> {now}": _ze_moved({**_ze_base, **_ZE_SHAPES[shape], **_ZE_SOURCES[source]}, was, now)
    for shape in _ZE_SHAPES for source in _ZE_SOURCES for was in _ZE_CHANGES for now in _ZE_CHANGES}
_ze_stale = {pair: wrong for pair, wrong in _ze_pairs.items() if wrong}
R.check("zones saved in any plant, then any other: the plan runs the new plant at once and after a save, in every "
        "house shape, with a hybrid source, a stove in a zone or neither",
        len(_ze_pairs) == 729 and not _ze_stale, f"{len(_ze_stale)} of {len(_ze_pairs)}: {list(_ze_stale.items())[:4]}")


def _ze_applied(config, layout):
    """The layout and bypasses in force after ``apply_topology`` stores ``layout``, or its refusal."""
    entry = FakeEntry(data=dict(config), unique_id="ze")
    hass = FakeHass()
    hass.config_entries.entries.append(entry)
    held, _ze_sv._loaded_entries = _ze_sv._loaded_entries, lambda hass, target=None: [entry]
    try:
        _ze_aio.run(_ze_sv.handle_apply_topology(
            hass, _fl_types.SimpleNamespace(data=_ze_sv.SERVICE_SCHEMA_APPLY_TOPOLOGY({"layout": layout}))))
    except _ze_sv.ServiceValidationError as err:
        return err.translation_key
    finally:
        _ze_sv._loaded_entries = held
    house = _ZeTP.from_config({**entry.data, **entry.options})
    return house.topology_layout, [g.bypasses_valve for g in house.zone_groups]


_ze_there = {
    shape: [_ze_applied(_ze_saved_in({**_ze_base, **settings, **plant}), layout) for plant, layout in (
        (_ZE_VALVE, "valve_upper_direct_slab"), (_ZE_DIRECT, "single_tank_valve"), (_ZE_WOOD, "valve_upper_direct_slab"))]
    for shape, settings in _ZE_SHAPES.items()}
R.check("the card's layout choice reaches a house with stored zones in both directions, whatever its one- or two-zone "
        "answer; with a wood tank the direct slab is refused",
        all(got == [("valve_upper_direct_slab", [True, False, False]), ("single_tank_valve", [False] * 3),
                    "apply_topology_unsupported"] for got in _ze_there.values()), str(_ze_there))
_ze_one_zone = [_ze_applied(_ze_saved_in({**_ze_base, **_ZE_SHAPES["two zones on"], **_ZE_VALVE}, answers), "valve_upper_direct_slab")
                for answers in (_ZE_THREE[:1], (_ZE_THREE[1], _ZE_THREE[1]._replace(label="Hall")))]
_ze_counts = [[g.bypasses_valve for g in _ZeTP.from_config(_ze_saved_in({**_ze_base, **_ZE_DIRECT}, _ZE_THREE[:n])).zone_groups]
              for n in (1, 2)]
R.check("one stored zone is a one-zone house, which has no direct slab layout; zones without underfloor heating have "
        "no circuit to feed around the valve",
        _ze_one_zone == ["apply_topology_unsupported", ("single_tank_valve", [False, False])]
        and _ze_counts == [[False], [True, False]], str((_ze_one_zone, _ze_counts)))

# The wood tank entered on the options page itself, over zones saved with the slab fed direct.
_ze_o, _ze_e = _ze_options(_ze_saved_in({**_ze_base, **_ZE_SHAPES["two zones on"], **_ZE_DIRECT}))
_ze_walk = [_ZeTP.from_config({**_ze_e.data, **_ze_e.options}).topology_layout]
_ze_aio.run(_ze_o._save_or_menu(dict(_ZE_WOOD), "thermal_model_building"))
_ze_walk.append(_ZeTP.from_config({**_ze_e.data, **_ze_e.options}).topology_layout)
R.check("a wood tank saved on an options page over stored zones is simulated as a store at once",
        _ze_walk == ["valve_upper_direct_slab", "two_tank_4way"], str(_ze_walk))

# What a stored zone holds, field by field: the user's own answer, or the house's, derived whenever the entry is read.
from heatpump_optimizer import topology as _ze_topo, zone_solver as _ze_zs  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _ZeEC  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig as _ZeOC  # noqa: E402
from heatpump_optimizer.zone_groups import ZoneGroupSpec as _ZeSpec  # noqa: E402

_ZE_ANSWERED = {
    "group_id", "label", "rooms", "ua_share", "emitter_share", "emitter_kind", "solar_share", "area_share", "exposure_factor",
    "sensor_entity", "comfort_day_c", "comfort_night_c", "actuation_slot", "from_house"}
_ZE_DERIVED = {
    "thermal_mass_kwh_per_k", "slab_mass_kwh_per_k", "slab_transfer_kw_per_k", "bypasses_valve", "comfort_min_c",
    "comfort_max_c", "adjacency"}
_ZE_FOUR = (*_ZE_THREE, _ze_za.ZoneAnswer("Study", area_m2=12.0, day_c=22.0, night_c=20.0),
            _ze_za.ZoneAnswer("Attic", emitter="slab", area_m2=15.0, day_c=19.0))
_ze_fields = {f.name for f in _ze_dc.fields(_ZeSpec)}
_ze_kept = {key for plant in _ZE_PLANTS.values() for g in _ze_saved_in({**_ze_base, **plant}, _ZE_FOUR)[_ze_c.CONF_ZONE_GROUPS] for key in g}
R.check("every field of a stored zone is the user's own answer or derived from the house, and a save writes only the answers",
        _ZE_ANSWERED | _ZE_DERIVED == _ze_fields and not _ZE_ANSWERED & _ZE_DERIVED and _ze_kept <= _ZE_ANSWERED,
        str((_ze_fields ^ (_ZE_ANSWERED | _ZE_DERIVED), _ze_kept & _ZE_DERIVED)))


def _ze_bands(config):
    """Each stored zone's floor, ceiling, day and night target in the plan of the entry ``config``."""
    return [(z.min_temp, z.max_temp, z.comfort_temp_day, z.comfort_temp_night)
            for z in _ze_zs.zone_configs(_ZeOC.from_mapping(config))]


def _ze_figures(config):
    """All a plan reads of the zones: their own comfort and what the model holds of them."""
    return _ze_bands(config), _ZeTP.from_config(config).zone_groups


def _ze_followed(rest, change):
    """(whether the change moved the zones of a new save, the times the zones saved before it did not follow)."""
    was, now = _ze_saved_in(rest, _ZE_FOUR), {**rest, **change}
    fresh = _ze_figures(_ze_saved_in(now, _ZE_FOUR))
    held = {**now, _ze_c.CONF_ZONE_GROUPS: was[_ze_c.CONF_ZONE_GROUPS]}
    again = _ze_saved_in(held, _ze_za.answers_of(held))
    return fresh != _ze_figures(was), [when for when, config in (("at once", held), ("after a save", again)) if _ze_figures(config) != fresh]


#: The house settings the zones are derived from, two values each: the band, the fabric, the plumbing.
_ZE_FLOORS = _ZE_SHAPES["two zones from floor keys"]
_ZE_HOUSE = {
    _ze_c.CONF_MIN_TEMP: ({}, (16.0, 20.0)), _ze_c.CONF_COMFORT_TEMP_NIGHT: ({}, (19.0, 20.5)),
    _ze_c.CONF_COMFORT_TEMP_DAY: ({}, (20.0, 22.5)), _ze_c.CONF_MAX_TEMP: ({}, (21.5, 26.0)),
    _ze_c.CONF_HOUSE_THERMAL_MASS: ({}, (4.0, 30.0)), _ze_c.CONF_SLAB_THERMAL_MASS: ({}, (3.0, 25.0)),
    _ze_c.CONF_SLAB_HEAT_TRANSFER: ({}, (0.3, 3.0)), _ze_c.CONF_INTER_ZONE_TRANSFER: ({}, (0.05, 1.5)),
    _ze_c.CONF_UPPER_FLOOR_THERMAL_MASS: (_ZE_FLOORS, (3.0, 12.0)), _ze_c.CONF_LOWER_FLOOR_THERMAL_MASS: (_ZE_FLOORS, (3.0, 12.0)),
    _ze_c.CONF_TWO_ZONE_MODE: ({**_ZE_FLOORS, _ze_c.CONF_TWO_ZONE_MODE: "auto"}, ("off",)),
    _ze_c.CONF_TOPOLOGY_LAYOUT: (_ZE_VALVE, ("valve_upper_direct_slab",)),
    _ze_c.CONF_MIXING_VALVE_MODE: (_ZE_DIRECT, ("none",)),
    _ze_c.CONF_WOOD_TANK_TOP_ENTITY: ({**_ZE_DIRECT, _ze_c.CONF_WOOD_FURNACE_ENABLED: True}, ("sensor.wood_top",)),
}
_ze_followers = {(key, value): _ze_followed({**_ze_base, **rest}, {key: value})
                 for key, (rest, values) in _ZE_HOUSE.items() for value in values}
R.check("a changed house setting reaches the stored zones at once and after a second save: the band's four, the masses, the "
        "slab, the exchange and the plumbing, each of which does move a zone",
        all(got == (True, []) for got in _ze_followers.values()), str({k: v for k, v in _ze_followers.items() if v != (True, [])}))
_ze_numbers = {f.name: f.default for f in _ze_dc.fields(_ZeEC) if type(f.default) in (int, float)}
_ze_unfollowed = {(key, by): late for key, default in _ze_numbers.items() for by in (0.8, 1.25)
                  if (late := _ze_followed(_ze_base, {key: default * by or by})[1])}
R.check("... and so does every number the entry declares, in either direction",
        len(_ze_numbers) > 60 and set(_ZE_HOUSE) - set(_ze_numbers) <= {
            _ze_c.CONF_TWO_ZONE_MODE, _ze_c.CONF_TOPOLOGY_LAYOUT, _ze_c.CONF_MIXING_VALVE_MODE, _ze_c.CONF_WOOD_TANK_TOP_ENTITY,
            _ze_c.CONF_UPPER_FLOOR_THERMAL_MASS, _ze_c.CONF_LOWER_FLOOR_THERMAL_MASS}
        and not _ze_unfollowed, f"{len(_ze_numbers)}: {_ze_unfollowed or set(_ZE_HOUSE) - set(_ze_numbers)}")
_ze_live = _ZeTP.from_config(_ze_saved_in(_ze_base, _ZE_FOUR))
_ze_live = _ze_dc.replace(_ze_live, room_thermal_mass=30.0, slab_heat_transfer=3.0)
R.check("the thermal parameters service moves the zones of the running plan, before the entry is read again",
        _ze_live.zone_groups == _ZeTP.from_config(_ze_saved_in({
            **_ze_base, _ze_c.CONF_HOUSE_THERMAL_MASS: 30.0, _ze_c.CONF_SLAB_HEAT_TRANSFER: 3.0}, _ZE_FOUR)).zone_groups)


def _ze_away(change):
    """The zones' floors, and how far away lowered each, in a house saved before ``change`` to its band."""
    config = _ZeOC.from_mapping({**_ze_saved_in(_ze_base, _ZE_FOUR), **change})
    bands, _ = _ze_aw.solve_bands(config, _fl_types.SimpleNamespace(dhw_min_temp=45.0, dhw_idle_min_temp=40.0),
                                  _ze_aw.AwayState(active=True, target_temperature=16.0, setback_temperature=16.0))
    gone = _ze_dc.replace(config, **bands)
    return [z.min_temp for z in _ze_zs.zone_configs(gone)], _ze_zs.zone_away_drops(gone, config.min_temp - gone.min_temp)


from heatpump_optimizer import away as _ze_aw  # noqa: E402

_ze_gone, _ze_drops = _ze_away({_ze_c.CONF_MIN_TEMP: 18.0})
_ze_home = [band[0] for band in _ze_bands({**_ze_saved_in(_ze_base, _ZE_FOUR), _ze_c.CONF_MIN_TEMP: 18.0})]
R.check("away lowers each zone's floor from the one it has at home, the house's margin under its own target included",
        np.allclose(np.add(_ze_gone, _ze_drops), _ze_home) and len(set(_ze_home)) > 2 and max(_ze_gone) == 16.0,
        str((_ze_home, _ze_gone, _ze_drops)))


def _ze_day(change=None, until=None):
    """Each zone's (floor, ceiling, day, night target) at 21:00 and 09:00 with the house away until ``until``."""
    config = _ZeOC.from_mapping({**_ze_saved_in(_ze_base, _ZE_FOUR), **(change or {})})
    away = _ze_aw.AwayState(active=until is not None, target_temperature=16.0, setback_temperature=16.0, return_time=until)
    with _ze_mock.patch.object(_ze_aw, "_planned_end", lambda _config, _state: until):
        bands, _ = _ze_aw.solve_bands(config, _fl_types.SimpleNamespace(dhw_min_temp=45.0, dhw_idle_min_temp=40.0), away)
    return [[(own.in_force_at(at).min_temp, own.in_force_at(at).max_temp, own.in_force_at(at).comfort_temp_day)
             for at in (_ZE_EVENING, _ZE_MORNING)] for own in _ze_zs.zone_configs(_ze_dc.replace(config, **bands))]


from datetime import datetime as _ze_dt, timezone as _ze_tz  # noqa: E402
from unittest import mock as _ze_mock  # noqa: E402

_ZE_EVENING, _ZE_BACK, _ZE_MORNING = (_ze_dt(2026, 1, 15, 21, tzinfo=_ze_tz.utc), _ze_dt(2026, 1, 16, 6, tzinfo=_ze_tz.utc),
                                      _ze_dt(2026, 1, 16, 9, tzinfo=_ze_tz.utc))
_ze_lower = {_ze_c.CONF_MIN_TEMP: 18.0}
_ze_trip, _ze_stay = _ze_day(_ze_lower, _ZE_BACK), _ze_day(_ze_lower)
R.check("a return inside the plan: each zone is set back until then, and has the band of a house at home, margins included, after it",
        [day[1] for day in _ze_trip] == [day[1] for day in _ze_stay] and all(
            gone[0][0] <= 16.0 and gone[0][2] <= 16.0 for gone in _ze_trip)
        and len({day[1][0] for day in _ze_trip}) > 2, str((_ze_trip, _ze_stay)))
_ze_small = _ze_bands(_ze_saved_in(_ze_base, [_ze_za.ZoneAnswer("A", area_m2=1.0, loss_factor=0.5, day_c=17.0)]))[0]
R.check("a heated zone of a share under one has its own target day and night and the ceiling of a heated zone; a comfort that says neither is a heated one's, held to the house's own bounds",
        _ze_small[1:] == (17.0 + _ze_c.DEFAULT_MAX_TEMP - _ze_c.DEFAULT_COMFORT_TEMP_DAY, 17.0, 17.0) and _ze_zs.ZoneComfort("a").heated and not _ze_zs.ZoneComfort("a").from_house,
        str(_ze_small))
_ze_owls = [_ze_zs.with_house_band(_ZeOC(), _ze_zs.ZoneComfort("a", day_c=day, night_c=night, heated=heated, from_house=True))
            for day, night in ((24.0, 19.0), (19.0, 24.0)) for heated in (True, False)]
R.check("a zone's band holds both its targets, whichever is the warmer, with an emitter and without",
        [z.max_c for z in _ze_owls] == [24.0 + _ZeOC().max_temp - _ZeOC().comfort_temp_day, 24.0] * 2
        and len({z.min_c for z in _ze_owls}) == 1 and _ze_owls[0].min_c <= 19.0, str(_ze_owls))
_ze_fabric = _ZeTP.from_config(_ze_saved_in(_ze_base, _ZE_FOUR)).zone_groups
R.check("only the underfloor zones have a part of the house's slab",
        [(g.slab_mass_kwh_per_k > 0.0, g.slab_transfer_kw_per_k > 0.0) for g in _ze_fabric]
        == [(g.emitter_kind == "slab",) * 2 for g in _ze_fabric] and {g.emitter_kind for g in _ze_fabric} == {"slab", "direct"},
        str(_ze_fabric))


# The layouts the card can choose: it matches the drawn pipes against the catalog, and the first valid entry with them wins.
def _ze_choices(config):
    """The layouts of ``config``'s editor catalog by their drawing, each with whether it can be stored."""
    drawn = {}
    for entry in _ze_topo.describe_setup(config)["catalog"]:
        drawn.setdefault(frozenset(map(tuple, entry["edges"])), []).append((entry["key"], entry["valid"]))
    return drawn


_ze_twice, _ze_chosen = {}, {}
for _ze_shape, _ze_s in _ZE_SHAPES.items():
    for _ze_plant, (_ze_p, *_) in _ZE_CHANGES.items():
        _ze_data = _ze_saved_in({**_ze_base, **_ze_s, **_ze_p})
        _ze_drawn = _ze_choices(_ze_data)
        _ze_twice |= {(_ze_shape, _ze_plant): keys for keys in _ze_drawn.values() if len(keys) > 1}
        for _ze_edges, ((_ze_key, _ze_ok),) in ((e, k) for e, k in _ze_drawn.items() if len(k) == 1):
            if _ze_ok:
                _ze_got = _ze_applied(_ze_data, _ze_key)
                _ze_chosen[_ze_shape, _ze_plant, _ze_key] = _ze_got[0] == _ze_key and _ze_edges == frozenset(map(tuple, _ze_topo.layout_edges(
                    _ze_key, two_zone=False, wood=_ze_plant.startswith("wood"), dhw=_ZeTP.from_config(_ze_data).dhw_enabled,
                    zone_groups=_ZeTP.from_config({**_ze_data, _ze_c.CONF_TOPOLOGY_LAYOUT: _ze_key}).zone_groups)))
R.check("in a house with zones every layout of the card's catalog has a drawing of its own, and each it may store is the one "
        "the house then runs, the direct slab among them",
        not _ze_twice and all(_ze_chosen.values())
        and all(_ze_chosen.get((shape, "throttling valve", "valve_upper_direct_slab")) for shape in _ZE_SHAPES),
        str((_ze_twice, [k for k, ok in _ze_chosen.items() if not ok])))


# The editor's edges, each a behaviour a changed line would alter.
from heatpump_optimizer import assistant as _ze_as, assistant_flow as _ze_af  # noqa: E402


def _ze_refusal(value, config=_ze_base):
    try:
        _ze_za.suggested_answers(value, config)
    except ValueError as err:
        return str(err)
    return ""


def _ze_field(shown, key):
    return next(((m, w) for m, w in shown["data_schema"].schema.items() if str(m) == key), (None, None))


def _ze_picks_of(shown):
    return [o["value"] for o in _ze_field(shown, _ze_zf.FIELD_PICK)[1].config["options"]]


def _ze_build(answers, config):
    return _ze_za.build_groups(answers, config, _ZeTP.from_config(config))


_ze_one_zone = [{"label": "A", "area_m2": 20}]
R.check("the assistant's zones: each refusal names what is wrong",
        ["rooms is not a list" in _ze_refusal([{**_ze_one_zone[0], "rooms": "1"}]),
         "emitter is none of" in _ze_refusal([{**_ze_one_zone[0], "emitter": "steam"}]),
         "label is not a name" in _ze_refusal([{"label": 7, "area_m2": 20}]),
         "label is not a name" in _ze_refusal([{"label": "a\nb", "area_m2": 20}]),
         "label is not a name" in _ze_refusal([{"label": "x" * 41, "area_m2": 20}]),
         "label needed" in _ze_refusal([{"label": " ", "area_m2": 20}]),
         "night needs day" in _ze_refusal([{**_ze_one_zone[0], "night_c": 18}])] == [True] * 7)
_ze_stored_two = {**_ze_base, _ze_c.CONF_ZONE_GROUPS: _ze_held}
R.check("the assistant's zones: a kept zone named twice is refused, and zone 1 is the first stored one",
        "named twice" in _ze_refusal([{"zone": 1, "area_m2": 20}, {"zone": 1, "label": "B", "area_m2": 20}], _ze_stored_two)
        and _ze_za.suggested_answers([{"zone": 1, "area_m2": 20}], _ze_stored_two)[0].label == "Kitchen")
_ze_whole = {"label": "x" * 40, "rooms": [1], "emitter": "slab", "area_m2": 1000, "loss_factor": 5.0, "day_c": 28,
             "night_c": 5}
R.check("the assistant's zones: a 40-character name and figures on both bounds are taken",
        _ze_refusal([_ze_whole]) == "" and _ze_refusal([{"label": "A", "area_m2": 1, "loss_factor": 0.1}]) == "")
_ze_eight = {"zone": 1, "label": "A", "rooms": [1], "emitter": "slab", "area_m2": 20, "loss_factor": 1.0, "day_c": 20,
             "night_c": 19}
R.check("the assistant's zones: a zone carrying every key it may is accepted",
        len(_ze_eight) == 8 and _ze_refusal([_ze_eight], _ze_stored_two) == "")
_ze_both = _ze_za.ZoneAnswer("A", rooms=(_ZE_ROOMS[0],))
try:
    _ze_build([_ze_both, _ze_both._replace(label="B")], _ze_base)
    _ze_dup = False
except ValueError:
    _ze_dup = True
R.check("a list the store would refuse is never built", _ze_dup)

_ze_twins = _ze_build([_ze_za.ZoneAnswer("Loft!"), _ze_za.ZoneAnswer("Loft?"), _ze_za.ZoneAnswer("y" * 40)], _ze_base)
R.check("new zones get distinct ids from their names, the second suffixed 2 and a long name cut to 28",
        [g["group_id"] for g in _ze_twins] == ["loft", "loft_2", "y" * 28], str([g["group_id"] for g in _ze_twins]))
_ze_third = _ze_build([_ze_za.ZoneAnswer("A", area_m2=30.0, loss_factor=1 / 3)], _ze_base)
R.check("a stored zone reads back its loss factor to four places",
        _ze_za.answers_of({**_ze_base, _ze_c.CONF_ZONE_GROUPS: _ze_third})[0].loss_factor == 0.3333)
_ze_tight = {**_ze_base, _ze_c.CONF_MIN_TEMP: 21.0, _ze_c.CONF_COMFORT_TEMP_NIGHT: 20.0,
             _ze_c.CONF_MAX_TEMP: 21.0, _ze_c.CONF_COMFORT_TEMP_DAY: 22.0}
_ze_band = _ze_bands({**_ze_tight, _ze_c.CONF_ZONE_GROUPS: _ze_build([_ze_za.ZoneAnswer("A", day_c=19.0, night_c=17.0)], _ze_tight)})[0]
R.check("a house band narrower than its targets adds no margin to a zone's",
        _ze_band[:2] == (17.0, 19.0), str(_ze_band))
_ze_own = _ze_build([_ze_za.ZoneAnswer("A", area_m2=1.0, loss_factor=0.5, day_c=19.0)], _ze_base)
_ze_own[0].update(solar_share=7.0)
_ze_again = _ze_build(_ze_za.answers_of({**_ze_base, _ze_c.CONF_ZONE_GROUPS: _ze_own}),
                      {**_ze_base, _ze_c.CONF_ZONE_GROUPS: _ze_own})[0]
R.check("a save beside an unchanged target writes no floor or ceiling, and one stored there is refused; a stored share of the sun stays",
        not {"comfort_min_c", "comfort_max_c"} & set(_ze_again) and _ze_again["solar_share"] == 7.0
        and not _ZeEC.from_mapping({**_ze_base, _ze_c.CONF_ZONE_GROUPS: [{**_ze_own[0], "comfort_min_c": 10.0}]}).zone_groups, str(_ze_again))
_ze_cold_room = _ze_build([_ze_za.ZoneAnswer("A", area_m2=1.0, loss_factor=0.5), _ze_za.ZoneAnswer("B", emitter="none", day_c=12.0)], _ze_base)
_ze_cold_entry = {**_ze_base, _ze_c.CONF_ZONE_GROUPS: _ze_cold_room}
_ze_now_heated = _ze_build([a._replace(emitter="direct") for a in _ze_za.answers_of(_ze_cold_entry)], _ze_cold_entry)
_ze_ceilings = tuple(_ze_bands({**_ze_base, _ze_c.CONF_ZONE_GROUPS: groups})[1][1] for groups in (
    _ze_cold_room, _ze_now_heated, _ze_build([_ze_za.ZoneAnswer("A"), _ze_za.ZoneAnswer("B", emitter="none", day_c=26.0)], _ze_base)))
R.check("a room without an emitter may be as warm as the house: the plan does not cool the heated rooms to keep it "
        "near its own low target; given an emitter, its band follows its target",
        _ze_ceilings == (_ze_c.DEFAULT_MAX_TEMP, 12.0 + _ze_c.DEFAULT_MAX_TEMP - _ze_c.DEFAULT_COMFORT_TEMP_DAY, 26.0)
        and _ze_bands(_ze_cold_entry)[1][0] < 12.0, str(_ze_ceilings))
_ze_table = _ze_zs.zone_table(_ZeTP.from_config(_ze_cold_entry))


def _ze_pull(heated_c, cold_c):
    """What one step costs for standing off the targets, 21 °C in the heated room and 12 °C in the one without an emitter."""
    air = np.array([[[heated_c], [cold_c]]])
    sides = tuple(np.array(rows) for rows in ([[21.0], [12.0]], [[19.0], [10.0]], [[23.0], [23.0]], [[2.0], [2.0]]))
    return float(_ze_zs.comfort_terms(air, sides, _ze_table, 5.0, (2.0, 0.025))[1][0])


_ze_pulls = [_ze_pull(*at) for at in ((21.0, 12.0), (21.0, 17.0), (21.0, 11.0), (22.0, 12.0), (20.0, 12.0))]
R.check("a room without an emitter costs nothing for standing above its target, so the plan does not hold the heated rooms "
        "under theirs to cool it; below its target it does, and a heated room does on both sides",
        _ze_pulls[:2] == [0.0, 0.0] and _ze_pulls[2] > 0.0 and _ze_pulls[3] == _ze_pulls[4] > 0.0, str(_ze_pulls))
_ze_floors = {**_ze_base, **_ZE_SHAPES["two zones from floor keys"]}
R.check("in a two-zone house the zones share both floors' air mass",
        np.isclose(sum(g.thermal_mass_kwh_per_k for g in _ZeTP.from_config(_ze_saved_in(
            _ze_floors, [_ze_za.ZoneAnswer("A"), _ze_za.ZoneAnswer("B")])).zone_groups), 4.0 + 9.0))

# The forms.
_ze_o, _ze_e = _ze_options(_ze_base)
_ze_new = _ze_run(_ze_o, "zone_group")
R.check("a new zone's form: its fields, 20 m2 at factor 1, the rooms as a many-picker, m2 as the unit, no remove",
        _ze_keys(_ze_new) == [_ze_zf.FIELD_LABEL, _ze_zf.FIELD_ROOMS, _ze_zf.FIELD_EMITTER, _ze_zf.FIELD_AREA,
                              _ze_zf.FIELD_LOSS, _ze_zf.FIELD_DAY, _ze_zf.FIELD_NIGHT]
        and _ze_field(_ze_new, _ze_zf.FIELD_AREA)[0].default() == 20.0
        and _ze_field(_ze_new, _ze_zf.FIELD_LOSS)[0].default() == 1.0
        and _ze_field(_ze_new, _ze_zf.FIELD_AREA)[1].config["unit_of_measurement"] == "m\u00b2"
        and _ze_field(_ze_new, _ze_zf.FIELD_ROOMS)[1].config["multiple"] is True
        and _ze_field(_ze_new, _ze_zf.FIELD_ROOMS)[1].config["include_entities"] == _ZE_ROOMS, str(_ze_keys(_ze_new)))
_ze_o, _ze_e = _ze_options({})
_ze_bare = _ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_ADD})
R.check("with no room thermometer the form has no room picker", _ze_zf.FIELD_ROOMS not in _ze_keys(_ze_bare))
_ze_o, _ze_e = _ze_options({})
_ze_closed = _ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_DONE, _ze_c.CONF_AFTER_SAVE: _ze_c.AFTER_SAVE_CLOSE})
R.check("finishing nothing with close closes the dialog and writes no key",
        _ze_closed["type"] == "create_entry" and _ze_closed["data"] == {}, str(_ze_closed))
_ze_o, _ze_e = _ze_options(_ze_stored_two)
_ze_list = _ze_run(_ze_o, "zone_groups")
_ze_edit = _ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: "zone_2"})
_ze_gone = _ze_run(_ze_o, "zone_group", {_ze_zf.FIELD_REMOVE: True})
R.check("the list numbers its zones from 1 and offers add, done and clear; an edit offers remove, unticked",
        _ze_picks_of(_ze_list) == ["zone_1", "zone_2", "add", "done", "clear"]
        and _ze_field(_ze_edit, _ze_zf.FIELD_REMOVE)[0].default() is False and _ze_gone["step_id"] == "zone_groups",
        str(_ze_picks_of(_ze_list)))
_ze_o, _ze_e = _ze_options(_ze_base)
_ze_run(_ze_o, "zone_groups")
_ze_fits = _ze_add(_ze_o, {**_ZE_BED, _ze_zf.FIELD_LABEL: "x" * 40, _ze_zf.FIELD_NIGHT: 17.5})
R.check("a 40-character name is taken and the list shows the zone's area and targets",
        _ze_fits["step_id"] == "zone_groups"
        and _ze_fits["description_placeholders"]["zones"] == "- **" + "x" * 40 + "**: 40 m\u00b2, 19 / 17.5 \u00b0C",
        str(_ze_fits.get("description_placeholders")))
vars(_ze_o)["_zone_editor"].draft = (_ze_both, _ze_both._replace(label="B"))
_ze_bad = _ze_run(_ze_o, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_DONE})
R.check("a draft the store refuses is shown as refused and nothing is written",
        _ze_bad["errors"] == {"base": "zone_groups_refused"} and _ze_e.options == {}, str(_ze_bad.get("errors")))
_ze_many_zones = _ze_build([_ze_za.ZoneAnswer(f"Z{n}") for n in range(32)], _ze_base)
_ze_o, _ = _ze_options({**_ze_base, _ze_c.CONF_ZONE_GROUPS: _ze_many_zones})
R.check("a full list offers no add", "add" not in _ze_picks_of(_ze_run(_ze_o, "zone_groups")))

# The wizard.
_ze_w = _ze_cf.HeatPumpOptimizerConfigFlow()
_ze_w.hass = FakeHass()
_ze_asked = _ze_field(_ze_run(_ze_w, "zones"), _ze_zf.FIELD_EDITOR)[0].description
R.check("the wizard offers the editor unticked, and an answer without it goes on to hot water",
        _ze_asked == {"suggested_value": False} and _ze_run(_ze_w, "zones", {})["step_id"] == "dhw")
_ze_w._data[_ze_c.CONF_ZONE_GROUPS] = _ze_held
_ze_run(_ze_w, "zone_groups")
_ze_full = _ze_run(_ze_w, "zone_groups", {_ze_c.CONF_ROOM_TEMPERATURE_ENTITIES: [f"sensor.r{n}" for n in range(32)],
                                           _ze_zf.FIELD_PICK: _ze_zf.PICK_ADD})
_ze_cleared = _ze_run(_ze_w, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_CLEAR})
R.check("the wizard takes 32 rooms; a cleared room list and cleared zones leave no key behind",
        _ze_full["step_id"] == "zone_group" and _ze_cleared["step_id"] == "dhw"
        and not {_ze_c.CONF_ROOM_TEMPERATURE_ENTITIES, _ze_c.CONF_ZONE_GROUPS} & set(_ze_w._data), str(_ze_w._data))
_ze_w = _ze_cf.HeatPumpOptimizerConfigFlow()
_ze_w.hass = FakeHass()
_ze_run(_ze_w, "zone_groups")
_ze_add(_ze_w, _ZE_KITCHEN, _ZE_ROOMS)
_ze_run(_ze_w, "zone_groups", {_ze_c.CONF_ROOM_TEMPERATURE_ENTITIES: _ZE_ROOMS[1:], _ze_zf.FIELD_PICK: "zone_1"})
R.check("a room removed in the wizard leaves the zone that held it",
        vars(_ze_w)["_zone_editor"].draft[0].rooms == (), str(vars(_ze_w)["_zone_editor"].draft))

# The assistant's side.
_ze_told = _ze_as.describe_zones([{"area_m2": 20}, {"area_m2": 10}])
R.check("the review names unnamed zones from 1", _ze_told.startswith("zone 1,") and "; zone 2," in _ze_told, _ze_told)
_ze_made = _ze_as.suggest_structure(k for k in ("a", _ze_c.CONF_ZONE_GROUPS))
_ze_fields = _ze_made["items"]["selector"]["object"]["fields"]
R.check("the structured reply's keys survive a one-shot iterable",
        _ze_fields["key"]["selector"]["select"]["options"] == ["a", _ze_c.CONF_ZONE_GROUPS] and "value_zones" in _ze_fields)
_ze_item = {"key": _ze_c.CONF_ZONE_GROUPS, "value_zones": ["junk"], "reason": "r"}
R.check("a structured zone that is no object is passed on for the validator to refuse",
        _ze_as._item_from_structured(_ze_item)["value"] == ["junk"])
_ze_same = _ze_as.stored_value(_ze_c.CONF_ZONE_GROUPS, _ze_stored_two)
_ze_catalog = _ze_as.with_zones(_ze_as.CatalogSnapshot({}, frozenset(), frozenset(), {}), _ze_stored_two)
_ze_left = _ze_af._revalidate_items(
    [_ze_as.AcceptedSuggestion(_ze_c.CONF_ZONE_GROUPS, _ze_same, "r", "zone_groups")], [], _ze_catalog,
    _ze_stored_two, lambda a, b: a == b)[0]
R.check("a staged zone list equal to the stored zones is no change on review", _ze_left == (), str(_ze_left))
_ze_wide_house = {
    **_ze_base, _ze_c.CONF_MIN_TEMP: 18.0, _ze_c.CONF_COMFORT_TEMP_NIGHT: 20.0,
    _ze_c.CONF_COMFORT_TEMP_DAY: 21.0, _ze_c.CONF_MAX_TEMP: 24.0}
_ze_wide = _ze_bands({**_ze_wide_house, _ze_c.CONF_ZONE_GROUPS: _ze_build([_ze_za.ZoneAnswer("A", day_c=19.0, night_c=17.0)], _ze_wide_house)})[0]
R.check("a zone's band is the house's own margins around its targets",
        _ze_wide[:2] == (15.0, 22.0), str(_ze_wide))
R.check("the assistant may propose as many zones as the list holds",
        _ze_refusal([{"label": f"Z{n}", "area_m2": 20} for n in range(32)]) == "")
R.check("a structured zones value that is no list is passed on as it is",
        _ze_as._item_from_structured({"key": "k", "value_zones": "ab"})["value"] == "ab")


import heatpump_optimizer.entry_config as _ze_ec  # noqa: E402

# A room source reads the zone name "both" as every zone, so no group may answer to it.
_ze_free = {**_ze_base}
_ze_named = _ze_za.build_groups(
    [_ze_za.ZoneAnswer("Both"), _ze_za.ZoneAnswer("Hall")], _ze_free, _ZeTP.from_config(_ze_free))
_ze_hall = {**_ze_free, _ze_c.CONF_ZONE_GROUPS: _ze_named}
_ze_relabelled = _ze_za.build_groups(
    [a._replace(label="Attic" if a.label == "Both" else "Both") for a in _ze_za.answers_of(_ze_hall)],
    _ze_hall, _ZeTP.from_config(_ze_hall))
_ze_slot = {"climate_entities": ["climate.a"], "valve_entities": [], "control_mode": "monitor", "min_flow_share": 0.0}
_ze_old = {**_ze_free, _ze_c.CONF_ZONE_GROUPS: [
    {**_ze_named[0], "group_id": "both", "actuation_slot": _ze_slot}, _ze_named[1]]}
_ze_old_house = _ZeTP.from_config(_ze_old)
_ze_renamed = _ze_za.build_groups(_ze_za.answers_of(_ze_old), _ze_old, _ze_old_house)
_ze_ids = [[g["group_id"] for g in groups] for groups in (_ze_named, _ze_relabelled, _ze_renamed)]
R.check('no save gives a zone group the id "both": a new zone, a renamed one, and one already stored under it',
        all("both" not in ids and len(set(ids)) == 2 for ids in _ze_ids) and _ze_ids[0] == _ze_ids[1], str(_ze_ids))
R.check('an entry holding the id "both" still loads its zones, and the save that renames it keeps what no form shows',
        len(_ze_old_house.zone_groups) == 2 and _ze_renamed[0].get("actuation_slot") == _ze_slot
        and [g["label"] for g in _ze_renamed] == ["Both", "Hall"], str(_ze_renamed))


class _ZeLog(logging.Handler):
    def __init__(self):
        super().__init__()
        self.said = []

    def emit(self, record):
        self.said.append(record.getMessage())


def _ze_warned(stored):
    log, handler = logging.getLogger("heatpump_optimizer.entry_config"), _ZeLog()
    log.addHandler(handler)
    try:
        _ze_ec.warn_refused_zone_groups(stored)
    finally:
        log.removeHandler(handler)
    return handler.said


_ze_told, _ze_quiet = _ze_warned(_ze_old), _ze_warned(_ze_hall)
R.check('setup says in words that the zone stored as "both" gets another id at the next save; other ids say nothing',
        len(_ze_told) == 1 and "Both" in _ze_told[0] and "Zone groups" in _ze_told[0] and _ze_quiet == [],
        str((_ze_told, _ze_quiet)))



R.section("R12-SEAM-card-visual-F: the status sensor has no attributes before the first refresh")
from heatpump_optimizer.sensor import OptimizationStatusSensor as _sv_Status  # noqa: E402

_sv_coord = Coord(FakeHass(), FakeEntry(data={}))
_sv_got = []
for _sv_data in ({}, {"solve_time_ms": 3}):
    _sv_coord.data = _sv_data
    _sv_got.append(_sv_Status(_sv_coord, FakeEntry(data={})).extra_state_attributes)
R.check("the status sensor publishes no attributes before the first refresh; null: with data it does",
        _sv_got[0] == {} and _sv_got[1].get("solve_time_ms") == 3 and _sv_got[1].get("control_connected") is False,
        f"{_sv_got}")

R.section("The what-if preview takes a wood price the options page can hold, and no other")

from heatpump_optimizer import config_flow as _wp_cf  # noqa: E402
from heatpump_optimizer import currency as _wp_cur  # noqa: E402
from heatpump_optimizer import services as _wp_svc  # noqa: E402


def _wp_takes(value):
    try:
        _wp_svc.SERVICE_SCHEMA_SIMULATE_PLAN({"wood_price_sek_m3": value})
    except _wp_svc.vol.Invalid:
        return False
    return True


# The options page's own maximum in the currency whose units are smallest.
_wp_top = max(_wp_cf._money(10000, 10, "/m³").of(SimpleNamespace(config=SimpleNamespace(currency=code)), {}).config["max"]
              for code in ("SEK", "EUR", *_wp_cur._UNITS_PER_SEK))
_wp_bad = [v for v in ("inf", "-inf", "nan", -0.01, _wp_top + 1, 1e12) if _wp_takes(v)]
R.check("a non-finite, negative or over-large wood price is refused by the preview", _wp_bad == [], f"accepted {_wp_bad}")
R.check("... null control: zero, a SEK price and the options page's largest in any currency are still taken",
        _wp_top == 50_000_000 and all(_wp_takes(v) for v in (0, 900, 10000, _wp_top)), f"{_wp_top}")

R.section("R12-OUTSIDE-REPORT-LEARN-WHY: why now, judged by the plan's own objective")
# slot_drivers.judge_runs takes each circuit's first run out of the solved
# plan, plays the rest and reads the objective's terms. The reported house:
# two zones, no valve, 500 L, an 18 C setback with no return, dear now, cheaper
# at night, cheapest at noon. It heats now for a zone that would fall later.
from dataclasses import replace as _why_replace  # noqa: E402
from datetime import datetime, timedelta, timezone as _why_tz  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from unittest import mock as _why_mock  # noqa: E402
from zoneinfo import ZoneInfo as _WhyZone  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer import payload as _why_pay, slot_drivers as _why, valve_store as _why_vs, zone_groups as _why_zg  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _WhyOpt, OptimizationConfig as _WhyCfg  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel as _WhyTM, ThermalParameters as _WhyTP, ThermalState as _WhyState  # noqa: E402
from profiles import solve_inputs as _why_inputs  # noqa: E402

_WHY_T0 = datetime(2026, 1, 15, 14, 0, tzinfo=_why_tz.utc)
_WHY_HOUR = (14 + np.arange(96) / 4) % 24
_WHY_DEAR = np.where((_WHY_HOUR >= 14) & (_WHY_HOUR < 22), 3.0, np.where((_WHY_HOUR >= 10) & (_WHY_HOUR < 14), 2.1, 2.33))
_WHY_AWAY = dict(target_temp=18.0, min_temp=18.0, max_temp=23.0)
_WHY_HOME = dict(target_temp=21.0, min_temp=19.0, max_temp=23.0)


def _why_solve(prices, outdoor, room, cfg=_WHY_AWAY, tank=55.0, limits=None, source=None, **params):
    n = len(prices)
    opt = _WhyOpt(_WhyTM(_WhyTP(**params)), _WhyCfg(horizon_hours=n // 4, time_step_minutes=15, **cfg))
    asked = _why_inputs(
        initial_state=_WhyState(room_temperature=room, upper_floor_temperature=room, lower_floor_temperature=room + 0.2,
                               slab_temperature=22.0, outdoor_temperature=outdoor, dhw_temperature=tank),
        prices=prices, outdoor_temps=np.full(n, outdoor), start_time=_WHY_T0, **(limits or {}))
    if source is not None:
        asked = _why_replace(asked, forecast=_why_replace(asked.forecast, second_source=_why_vs.SecondSource(
            capacity_kw=np.full(n, 2.0), design_spread_k=5.0), source_cost=np.full(n, source)))
    return opt, opt.optimize(inputs=asked)


def _why_same_plan(a, b):
    return (a.power_schedule, a.dhw_power_schedule, a.predicted_cost, a.objective_value, a.room_temp_trajectory) == (
        b.power_schedule, b.dhw_power_schedule, b.predicted_cost, b.objective_value, b.room_temp_trajectory)


# A pump of 1.35 kW needs nearly every hour of the day to hold the upper floor's 18.0 C, so leaving out the first step costs about
# 10 in the objective. With the default pump the same house is a tie: the step can wait 15 minutes for about 0.01, inside the
# solver's own spread of 0.04 between BLAS kernels, and the check then turned on the processor it ran on.
_why_opt, _why_far = _why_solve(_WHY_DEAR, -6.0, 18.6, two_zone_enabled=True, buffer_tank_volume=500.0, max_electrical_power=1.35)
_why_now = _why_opt.get_current_action(_why_far, _WHY_T0)
_why_space = _why_now["why_now"]["channels"][0]
_why_floor = _why_space.get("floor") or {}
R.check("the reported house heats at the dearest price for a floor it is above now: the reason is the later floor, and it "
        "names the upper zone, its minimum, and where and when it would be under it",
        _why_far.power_schedule[0] > 0.05 and _why_now["price"] == 3.0 and _why_far.upper_temp_trajectory[1] > 18.15
        and _why_now["space_reason"] == "later_floor" == _why_space["reason"] and _why_space["channel"] == "space"
        and _why_floor.get("zone") == "upper" and _why_floor["limit_c"] in (17.5, 18.0) and _why_floor["without_c"] < _why_floor["limit_c"]
        and datetime.fromisoformat(_why_floor["at"]) > _WHY_T0 + timedelta(hours=1), str(_why_now["why_now"]))
_why_rows = _why_space["drivers"]
R.check("its rows are the objective's terms, one per zone for the minimum, largest first: the upper zone's minimum leads to "
        "running, the energy points to idle; the shares sum to 100",
        (_why_rows[0]["code"], _why_rows[0]["zone"], _why_rows[0]["direction"]) == ("floor", "upper", "run")
        and next(r for r in _why_rows if r["code"] == "energy")["direction"] == "idle"
        and next(r for r in _why_rows if r["code"] == "energy")["cost"] < 0.0
        and {(r["code"], r["zone"]) for r in _why_rows} == {
            ("energy", ""), ("grid", ""), ("end_heat", ""), ("comfort", ""), ("ceiling", ""), ("floor", "upper"), ("floor", "lower")}
        and [abs(r["weight"]) for r in _why_rows] == sorted((abs(r["weight"]) for r in _why_rows), reverse=True)
        and abs(sum(abs(r["weight"]) for r in _why_rows) - 100.0) < 0.5, str(_why_rows))

# Null: a house that heats in a cheap hour keeps price as its reason.
_why_copt, _why_cheap = _why_solve(np.where(np.arange(48) < 4, 0.5, 2.0), -5.0, 21.0, _WHY_HOME)
_why_cact = _why_copt.get_current_action(_why_cheap, _WHY_T0)
R.check("a house heating in a cheap hour keeps the cheap price as its reason",
        _why_cheap.power_schedule[0] > 0.05 and _why_cact["space_reason"] == "cheap_price"
        and _why_cact["why_now"]["channels"][0]["reason"] == "cheap_price", str(_why_cact["why_now"])[:300])

# Every supported kind of house the solve tells apart. Per row: the terms are
# the objective, the rises are the objective with and without the run, no plan
# moves when the judgement is left out, and the rows name that house's zones.
_WHY_N = 24
_why_wave = np.where(np.arange(_WHY_N) % 8 < 3, 1.0, 2.5)
_why_mats = {
    "one zone": {}, "two zones": dict(two_zone_enabled=True),
    "two zones, 500 L": dict(two_zone_enabled=True, buffer_tank_volume=500.0),
    "two zone groups": dict(two_zone_enabled=True, zone_groups=_why_zg.legacy_zone_groups(_WhyTP(two_zone_enabled=True))),
    "one zone, valve and store": dict(buffer_tank_volume=750.0, mixing_valve_mode="smart_write"),
    "two zones, valve and store": dict(two_zone_enabled=True, buffer_tank_volume=750.0, mixing_valve_mode="manual"),
    "one zone, hot water": dict(dhw_enabled=True), "two zones, hot water": dict(two_zone_enabled=True, dhw_enabled=True),
    "hot water, part-load derate": dict(dhw_enabled=True, cop_partload_derate=0.3),
    "valve, store and a gas boiler": dict(buffer_tank_volume=750.0, mixing_valve_mode="manual", source=0.6),
    "combi store": dict(two_zone_enabled=True, dhw_enabled=True, one_store=True, buffer_tank_volume=750.0,
                        mixing_valve_mode="manual"),
    "wood tank and coil": dict(two_zone_enabled=True, dhw_enabled=True, wood_tank_configured=True, dhw_wood_coil_enabled=True,
                               buffer_tank_volume=750.0, mixing_valve_mode="manual"),
}
_why_lims = {
    "mold floor": dict(min_temp_floors=np.full(_WHY_N, 20.0)), "confidence margin": dict(min_temp_margins=np.full(_WHY_N, 0.5)),
    "sun surplus": dict(pv_surplus=np.full(_WHY_N, 1.5)), "wood heat": dict(external_heat_kw=np.full(_WHY_N, 1.0)),
    "fuse cap": dict(power_caps_extra=np.full(_WHY_N, 2.0)),
    "room heating pinned on": dict(space_pins=np.where(np.arange(_WHY_N) < 4, 1.0, np.nan)),
}
_why_cfgs = {"start price": dict(cycling_cost=2.0), "power fee": dict(peak_price_per_kw=50.0, peak_threshold_kw=1.0),
             "price weight 2": dict(price_weight=2.0), "on/off pump": dict(clamp_planned_levels=True),
             "mode leg minimums": dict(mode_leg_heat_min_minutes=30, mode_leg_dhw_min_minutes=30)}
_why_cells = [(k, v, {}, {}) for k, v in _why_mats.items()] + [(k, {}, v, {}) for k, v in _why_lims.items()] + [
    (k, {}, {}, v) for k, v in _why_cfgs.items()]
_why_bad, _why_seen, _why_whole = {}, set(), set()
for _why_name, _why_p, _why_l, _why_c in _why_cells:
    _why_calls = []

    def _why_spy(score, kept, space, dhw, times, dt_hours, raises, _real=_why.judge_runs, _into=_why_calls):
        with _why_mock.patch.object(_WhyTM, "simulate_trajectory_with_dhw", autospec=True,
                                    side_effect=_WhyTM.simulate_trajectory_with_dhw) as whole:
            out = _real(score, kept, space, dhw, times, dt_hours, raises)
        _why_whole.update([_why_name] if whole.called else [])
        _into.append((score, kept, space, dhw, out))
        return out

    _why_args = (_why_wave, -8.0, 19.6, {**_WHY_HOME, **_why_c}, 42.0, _why_l)
    with _why_mock.patch.object(_why, "judge_runs", _why_spy):
        _, _why_a = _why_solve(*_why_args, **_why_p)
    with _why_mock.patch.object(_why, "judge_runs", lambda *a: {}):
        _, _why_b = _why_solve(*_why_args, **_why_p)
    _why_score, _why_kept, _why_sp, _why_dh, _why_out = next(
        (c for c in reversed(_why_calls) if c[1].total == _why_a.objective_value), _why_calls[-1])
    _why_gap = abs(sum(c for (_t, z), c in _why_kept.terms.items() if z != "hot_water") - _why_kept.total)
    _why_errs = []
    for _why_circ, _why_run in _why_out.items():
        _why_cut = np.array(_why_sp if _why_circ == "space" else _why_dh)
        _why_cut[_why_run.steps.start:_why_run.steps.stop] = 0.0
        _why_w = _why_score(_why_cut, _why_dh) if _why_circ == "space" else _why_score(_why_sp, _why_cut)
        _why_errs.append(abs(sum(r for (_t, z), r in _why_run.rises.items() if z != "hot_water") - (_why_w.total - _why_kept.total)))
        _why_seen |= {_why_circ, *(z for (_t, z) in _why_run.rises if z)}
    _why_zones = {z for (_t, z) in _why_kept.terms if z} - {"hot_water"}
    _why_tank = 0.0 if "hot_water" not in _why_kept.held else float(np.max(np.abs(
        _why_kept.held["hot_water"][0] - _why_a.dhw_temp_trajectory[1:])))  # the tank's own, not another store's
    if not (_why_same_plan(_why_a, _why_b) and _why_a.objective_value == _why_kept.total and max(_why_gap, _why_tank - 3.0) < 1e-6 and "space" in _why_out
            and max(_why_errs) < 1e-6 and _why_zones == ({"upper", "lower"} if _why_p.get("two_zone_enabled") else {"house"})
            and ("hot_water" in _why_out) == bool(_why_p.get("dhw_enabled"))):
        _why_bad[_why_name] = (_why_same_plan(_why_a, _why_b), _why_gap, _why_tank, _why_errs, _why_zones, sorted(_why_out))
R.check(f"on {len(_why_cells)} kinds of house the account is the objective's own, every circuit that heats has one, "
        "and no plan, cost or temperature moves for it",
        not _why_bad and _why_seen == {"space", "hot_water", "house", "upper", "lower"} and len(_why_cells) == 23, f"{_why_bad} {_why_seen}")

R.check("the account walks the whole plan again only where the tank shares a store with the house; another tank walks alone",
        _why_whole == {"wood tank and coil"}, str(sorted(_why_whole)))
_why_tanks = []
for _why_derate in (0.0, 0.3):
    _why_m = _WhyTM(_WhyTP(dhw_enabled=True, cop_partload_derate=_why_derate,
                           defrost_derate=SimpleNamespace(factor=lambda out, humidity: 1.0 - (humidity or 50.0) / 500.0)))
    _why_hw, _why_dr, _why_od = np.where(np.arange(8) % 3 == 0, 1.5, 0.0), np.linspace(0.0, 0.7, 8), np.linspace(-9.0, 8.0, 8)
    _why_air = _br_tm.WeatherSeries(outdoor_temps=_why_od, humidity=np.full(8, 95.0))
    _why_walks = [_why_m.simulate_trajectory_with_dhw(
        _WhyState(dhw_temperature=48.0), np.full(8, 1.0), _why_hw, _why_replace(_why_air, **own), dt_hours=0.25, dhw_draw_rates=_why_dr)
        for own in (dict(dhw_alone=True), {}, dict(dhw_alone=True, humidity=None))]
    _why_tanks.append(([w[4].tolist() for w in _why_walks], [
        _br_charges.planned_tank(_why_m, walk, None, _why_hw, _why_air, 48.0, _why_dr, 0.25).tolist() for walk in (None, _why_walks[1])]))
R.check("a tank of its own is read to the bit as the house's walk has it at the hot water's own level and in the forecast's humidity, "
        "with a published walk and without, with a part-load derate and without",
        all(read == [walks[0]] * 2 and walks[2] != walks[0] for walks, read in _why_tanks)
        and [walks[1] == walks[0] for walks, _ in _why_tanks] == [True, False], str(_why_tanks)[:300])

_, _why_off = _why_solve(_why_wave, -8.0, 19.6, _WHY_HOME, 42.0, dict(space_blocked=True), dhw_enabled=True)
R.check("a blocked circuit has no run to account for, and the other keeps its own",
        list(_why_off.run_why) == ["hot_water"] and set(_why_off.space_reasons) == {"pump_mode"}, str(_why_off.run_why)[:200])

# Hot water, and a step where both circuits run.
_why_hopt, _why_hot = _why_solve(_why_wave, -8.0, 19.6, _WHY_HOME, 42.0, dhw_enabled=True)
_why_hrun = _why_hot.run_why["hot_water"]
_why_hch = {c["channel"]: c for c in _why.why_now_at(_why_hot, _why_hrun.steps.start)["channels"]}
R.check("a hot-water run is for the tank: its floor row leads, with the tank's own minimum",
        _why_hch["hot_water"]["floor"]["zone"] == "hot_water" and _why_hch["hot_water"]["drivers"][0]["code"] == "floor"
        and _why_hch["hot_water"]["drivers"][0]["zone"] == "hot_water"
        and _why_hch["hot_water"]["floor"]["without_c"] < _why_hch["hot_water"]["floor"]["limit_c"]
        and _why_hch["hot_water"]["reason"] == _why_hot.dhw_reasons[_why_hrun.steps.start], str(_why_hch["hot_water"]))


def _why_res(**kw):
    """A plan of four known steps; both circuits run steps 1 and 2."""
    run = _why.RunWhy(range(1, 3), {("floor", "upper"): 30.0, ("energy", ""): -10.0}, {
        "zone": "upper", "limit_c": 18.0, "without_c": 17.0, "at": "x"})
    tank = _why.RunWhy(range(1, 2), {("comfort", ""): 0.0, ("energy", ""): 0.0}, None)
    return SimpleNamespace(**{**dict(
        prices=[1.0] * 4, price_known=[True] * 4, timestamps=[_WHY_T0 + timedelta(minutes=15 * i) for i in range(4)],
        space_reasons=["idle", "later_floor", "later_floor", "idle"], dhw_reasons=["idle", "dhw_ready", "idle", "idle"],
        run_why={"space": run, "hot_water": tank}), **kw})


_why_mix = [_why.why_now_at(_why_res(), i) for i in range(4)]
R.check("a step both circuits run on carries both accounts; an idle one carries its reason alone, and a run's own ends bound it",
        [[("drivers" in c, "floor" in c) for c in w["channels"]] for w in _why_mix]
        == [[(False, False)] * 2, [(True, True), (True, False)], [(True, True), (False, False)], [(False, False)] * 2]
        and _why_mix[1]["t"] == (_WHY_T0 + timedelta(minutes=15)).isoformat()
        and [c["reason"] for c in _why_mix[1]["channels"]] == ["later_floor", "dhw_ready"], str(_why_mix))
R.check("the shares are of all rows' magnitudes, signed; rows that all stand still read 0 and neutral",
        [(r["code"], r["weight"], r["direction"], r["cost"]) for r in _why_mix[1]["channels"][0]["drivers"]]
        == [("floor", 75.0, "run", 30.0), ("energy", -25.0, "idle", -10.0)]
        and [(r["weight"], r["direction"]) for r in _why_mix[1]["channels"][1]["drivers"]] == [(0.0, "neutral")] * 2, str(_why_mix[1]))
R.check("a share is published to a tenth of a percent and its cost to a hundredth",
        [(r["weight"], r["cost"]) for r in _why._drivers({("floor", "house"): 2.0 / 3.0, ("energy", ""): -1.0 / 3.0})]
        == [(66.7, 0.67), (-33.3, -0.33)], "")
R.check("a row's direction is its own cost's sign, however small its share beside the others; only a cost of 0.00 points neither way",
        [(r["direction"], r["weight"]) for r in _why._drivers({("floor", "house"): 5000.0, ("energy", ""): -10.0, ("grid", ""): 0.004})]
        == [("run", 99.8), ("idle", -0.2), ("neutral", 0.0)] and [_why._direction(c) for c in (0.01, -0.01, 0.0)]
        == ["run", "idle", "neutral"], "")

# The cold two-zone house: the minimum's penalty dwarfs the energy row's share, and it must still say it saves.
# 2.2 kW just holds the minimum when it heats from the first step (about 2 in the objective); a larger pump could as well wait.
_why_kopt, _why_cold = _why_solve(_WHY_DEAR, -10.0, 19.5, _WHY_HOME, two_zone_enabled=True, max_electrical_power=2.2)
_why_kch = _why_kopt.get_current_action(_why_cold, _WHY_T0)["why_now"]["channels"][0]
_why_ken = next(r for r in _why_kch["drivers"] if r["code"] == "energy")
R.check("in a two-zone house in the cold the run's energy, a cost under 0.5 % of the rows, points to idle and not to nothing",
        _why_ken["direction"] == "idle" and _why_ken["cost"] < -100.0 and abs(_why_ken["weight"]) < 0.5
        and _why_kch["floor"]["with_c"] >= _why_kch["floor"]["limit_c"], str((_why_ken, _why_kch["floor"])))

# A pump too small for the coldest day: the kept plan misses the minimum too, and publishes by how much.
_why_uopt, _why_under = _why_solve(_WHY_DEAR, -15.0, 19.0, two_zone_enabled=True, max_electrical_power=1.0)
_why_ufl = _why_uopt.get_current_action(_why_under, _WHY_T0)["why_now"]["channels"][0]["floor"]
_why_uk = int(round((datetime.fromisoformat(_why_ufl["at"]) - _WHY_T0) / timedelta(minutes=15)))
R.check("a pump too small for the coldest day: the floor carries the kept plan's own temperature then, under the minimum and over the one without the run",
        _why_ufl["without_c"] < _why_ufl["with_c"] < _why_ufl["limit_c"]
        and _why_ufl["with_c"] == round(float(_why_under.upper_temp_trajectory[_why_uk]), 1), str(_why_ufl))
R.check("no account past the plan, on an unknown price, or with no circuit planned; no price list means every price is known",
        [_why.why_now_at(r, i) for r, i in (
            (_why_res(), 4), (_why_res(prices=[float("nan")] * 4), 0), (_why_res(price_known=[False] * 4), 0),
            (_why_res(price_known=[True]), 1), (_why_res(space_reasons=[], dhw_reasons=[]), 0))] == [None] * 5
        and _why.why_now_at(_why_res(price_known=[]), 1) is not None
        and "why_now" not in _why.step_reasons(_why_res(), 4)
        and _why.step_reasons(_why_res(), 4)["space_reason"] is None is _why.step_reasons(_why_res(), 4)["dhw_reason"]
        and _why.step_reasons(_why_res(), 1)["space_reason"] == "later_floor", "")
R.check("the first run is the one going on or the next, to its last heating step, and none where nothing heats",
        [_why._first_run([bool(k) for k in p]) for p in ([1, 1, 0, 1], [0, 1, 1], [0, 0], [0, 1, 0])]
        == [range(0, 2), range(1, 3), None, range(1, 2)], "")

# The run's floor: only where a minimum rises most, and the worst added step.
_why_ends = [_WHY_T0 + timedelta(minutes=15 * i) for i in range(1, 5)]


def _why_plan(cost, temps, energy=0.0):
    return _why.PlanScore(cost + energy, {("energy", ""): energy, ("floor", "house"): cost},
                          {"house": (np.asarray(temps, dtype=float), np.full(4, 18.0))})


def _why_judge(without, kept=_why_plan(1.0, [25, 17.0, 19, 19], 5.0), space=(0.0, 2.0, 2.0, 0.0)):
    seen = []
    out = _why.judge_runs(lambda s, d: seen.append(s) or without, kept, np.array(space), None, _why_ends_start, 0.25)
    return out, seen


_why_ends_start = [t - timedelta(minutes=15) for t in _why_ends]
(_why_j1, _why_s1) = _why_judge(_why_plan(9.0, [19, 16.9, 17.5, 17.8]))
(_why_j2, _why_s2) = _why_judge(_why_plan(1.0, [19, 17.0, 19, 19], 6.0))
(_why_j3, _why_s3) = _why_judge(_why_plan(1.0, [19, 17.0, 19, 19], 4.0))
(_why_j4, _why_s4) = _why_judge(_why_plan(9.0, [19, 16.9, 17.5, 17.8]), space=(0.0,) * 4)
R.check("the run is taken out whole and once; the floor it is for is the step it adds most to, at that step's end, not the "
        "coldest; a run no minimum misses names none, a plan with no run is not judged",
        _why_s1[0].tolist() == [0.0] * 4 and len(_why_s1) == 1 and _why_j1["space"].steps == range(1, 3)
        and _why_j1["space"].floor == {"zone": "house", "limit_c": 18.0, "with_c": 19.0, "without_c": 17.5, "at": _why_ends[2].isoformat()}
        and _why_j1["space"].rises == {("floor", "house"): 8.0, ("energy", ""): -5.0}
        and _why_j2["space"].floor is None is _why_j3["space"].floor and _why_j4 == {} and _why_s4 == [],
        f"{_why_j1} {_why_j2} {_why_j3} {_why_j4}")
_why_fold = datetime(2026, 10, 25, 2, 45, tzinfo=_WhyZone("Europe/Stockholm"))
R.check("the time of the missed minimum is the step's real end across the autumn clock change",
        _why._missed_floor("house", _why_plan(1.0, [19] * 4), _why_plan(9.0, [17, 19, 19, 19]), [_why_fold] * 4, 0.25)["at"]
        == "2026-10-25T02:00:00+01:00", "")
_why_flat = _why_judge(_why.PlanScore(1.0, {("floor", "house"): 1.0}, {"house": (np.full(4, 19.0), np.full(4, 18.0))}),
                       kept=_why.PlanScore(1.0, {("floor", "house"): 1.0}, {"house": (np.full(4, 19.0), np.full(4, 18.0))}))[0]
_why_bit = _why_judge(_why.PlanScore(1.5, {("floor", "house"): 1.5}, {"house": (np.full(4, 17.96), np.full(4, 18.04))}),
                      kept=_why.PlanScore(1.0, {("floor", "house"): 1.0}, {"house": (np.full(4, 19.0), np.full(4, 18.04))}))[0]
R.check("a minimum that costs nothing more without the run is not what the run is for; one that costs a little more is, to a tenth",
        _why_flat["space"].floor is None and (_why_bit["space"].floor["limit_c"], _why_bit["space"].floor["without_c"]) == (18.0, 18.0),
        f"{_why_flat} {_why_bit}")
_why_codes = ["scheduled", "scheduled", "cheap_price", "scheduled"]
R.check("only a judged run's unexplained steps are named for the later floor, and none without one",
        _why.mark_later_floor(_why_codes, _why.RunWhy(range(1, 3), {}, _why_floor)) == ["scheduled", "later_floor", "cheap_price", "scheduled"]
        and _why.mark_later_floor(_why_codes, _why.RunWhy(range(1, 3), {}, None)) == _why_codes == _why.mark_later_floor(_why_codes, None)
        and _why_pay.REASON_LATER_FLOOR not in _why_pay.IDLE_REASONS, "")
_why_dry = _why_plan(1.0, [19] * 4)
R.check("a plan whose hot water owes nothing keeps its score; one that owes some prices it beside the objective",
        _why_dry.with_hot_water(3.0, np.zeros(5), None) is _why_dry
        and _why_dry.with_hot_water(3.0, np.arange(5.0), np.ones(4)).terms[("floor", "hot_water")] == 3.0
        and _why_dry.with_hot_water(3.0, np.arange(5.0), np.ones(4)).held["hot_water"][0].tolist() == [1.0, 2.0, 3.0, 4.0]
        and _why_dry.with_hot_water(3.0, np.arange(5.0), np.ones(4)).total == _why_dry.total, "")

# A house far from both bounds, and one over its ceiling: the ceiling row is the penalty the minimum is not.
_why_zs = [_why.zone_scores(
    lambda room, up, low, lo, hi: (float(np.sum(np.maximum(lo - up[1:], 0) + np.maximum(lo - low[1:], 0)
                                                + np.maximum(up[1:] - hi, 0) + np.maximum(low[1:] - hi, 0))), 0.25),
    {"house": np.full(3, 0.0), "upper": np.array([9.0, 17.0, 24.0]), "lower": np.array([9.0, 20.0, 16.0])},
    True, np.full(2, 18.0), np.full(2, 23.0), {"energy": 4.0}, 7.25)]
R.check("the penalty is split into each zone's own minimum and what is over the ceiling",
        _why_zs[0].terms == {("energy", ""): 4.0, ("comfort", ""): 0.25, ("floor", "upper"): 1.0, ("floor", "lower"): 2.0, ("ceiling", ""): 1.0}
        and {z: (t.tolist(), f.tolist()) for z, (t, f) in _why_zs[0].held.items()}
        == {"upper": ([17.0, 24.0], [18.0, 18.0]), "lower": ([20.0, 16.0], [18.0, 18.0])}, str(_why_zs[0]))


R.section("R12-NZONE-CARD-DOCS: the card's zone fixture keeps the shape the plan sensor declares")
import types as _zr_types  # noqa: E402
import typing as _zr_typing  # noqa: E402

import zone_rows as _zr  # noqa: E402

from heatpump_optimizer import payload as _zr_payload  # noqa: E402
from heatpump_optimizer import sensor as _zr_sensor  # noqa: E402

_ZR_T = [f"2026-01-15T00:{m:02d}:00" for m in (0, 15, 30, 45)]


def _zr_shown(sensor=_zr_sensor):
    """What the plan sensor publishes over four steps for a horizon whose groups have a series, and its row count."""
    groups = _zr.groups(3)
    series = _zr.attributes(groups, len(_ZR_T))
    columns = {key: [1.0] * len(_ZR_T) for key in ("price", "outdoor", "space_power", "dhw_power", "room", "upper", "lower", "pv_surplus", "space_heat_price")}
    data = {"zones": series["zones"], "space_plan": {"slots": []},
            "horizon": {"t": _ZR_T, **columns, "price_known": [True] * len(_ZR_T), "space_reason": [None] * len(_ZR_T), "zone_temps": series["zone_forecast"], "schedule_steps": len(_ZR_T)}}
    coord = Coord(FakeHass(), FakeEntry(data={}))
    coord.data = data
    shown = sensor.SpaceHeatingPlanSensor(coord, FakeEntry(data={})).extra_state_attributes
    return shown, len(shown["forecast"])


def _zr_contract(row=None, held=None, series=dict[str, list[float]], **more):
    """A payload module that declares ``zones`` and the groups' series as the design does, but for what is asked."""
    view = _zr_typing.TypedDict("ZoneView", {**_zr.ROW, **(row or {})})
    holder = _zr_typing.TypedDict("ZonesView", {"zones": held or list[view]}, total=False)
    horizon = _zr_typing.TypedDict("PlanHorizon", {"t": list[str], "zone_temps": series}, total=False)
    return _zr_types.SimpleNamespace(**{"ZoneView": view, "ZonesView": holder, "PlanHorizon": horizon, **more})


_zr_attrs, _zr_rows = _zr_shown()
R.check("the producer declares nothing of the zones yet, or the shape the card is tested with",
        not (_zr_faults := _zr.shape_faults(_zr_payload, _zr_attrs, _zr_rows)), f"{_zr_faults}")
_zr_landed = hasattr(_zr_payload, "ZoneView")
R.check("the plan sensor shows both attributes from the release that declares them, and neither before",
        all((name in _zr_attrs) is _zr_landed for name in _zr.ATTRIBUTES), f"landed={_zr_landed}: {sorted(_zr_attrs)}")
_zr_good = _zr.attributes(_zr.groups(3), 4)
_zr_series = _zr_good["zone_forecast"]
_zr_planted = {
    "a renamed field": (_zr_contract({"target": float}), {}),
    "a field of another type": (_zr_contract({"temperature": str}), {}),
    "rows by id": (_zr_contract(held=dict[str, dict]), {}),
    "the rows under another name": (_zr_types.SimpleNamespace(ZonesView=_zr_contract().ZonesView), {}),
    "a series that is no list": (_zr_contract(series=dict[str, dict[str, float]]), {}),
    **{name: (_zr_contract(), {**_zr_good, **shown}) for name, shown in {
        "a series of rows": {"zone_forecast": [{"id": "g0", "values": [1.0] * 4}]},
        "a series of steps as rows": {"zone_forecast": {key: [{"t": t, "v": v} for t, v in enumerate(values)] for key, values in _zr_series.items()}},
        "a series of words": {"zone_forecast": {key: [str(v) for v in values] for key, values in _zr_series.items()}},
        "a series with one word": {"zone_forecast": {key: [*values[:3], "20.9"] for key, values in _zr_series.items()}},
        "a series that maps its steps": {"zone_forecast": {key: dict(enumerate(values)) for key, values in _zr_series.items()}},
        "a series one step short": {"zone_forecast": {key: values[:3] for key, values in _zr_series.items()}},
        "series by label": {"zone_forecast": {row["label"]: _zr_series[row["group_id"]] for row in _zr_good["zones"]}},
        "series by place": {"zone_forecast": {f"zone_{key}": values for key, values in _zr_series.items()}},
        "a series for some of the groups": {"zone_forecast": {"g0": _zr_series["g0"]}},
        "shown rows by id": {"zones": {row["group_id"]: row for row in _zr_good["zones"]}},
        "no rows shown": {"zones": []},
        "rows that say id": {"zones": [{"id" if key == "group_id" else key: value for key, value in row.items()} for row in _zr_good["zones"]]},
        "rows without a temperature": {"zones": [{key: value for key, value in row.items() if key != "temperature"} for row in _zr_good["zones"]]},
        "rows with a field more": {"zones": [{**row, "ratio": 1.0} for row in _zr_good["zones"]]},
        "a row without a reading": {"zones": [*_zr_good["zones"][:2], {**_zr_good["zones"][2], "temperature": None}]},
        "a flag that is a word": {"zones": [{**row, "measured": "yes"} for row in _zr_good["zones"]]},
        "a figure that is a flag": {"zones": [{**row, "target_c": True} for row in _zr_good["zones"]]},
    }.items()},
    "rows alone": (_zr_contract(), {"zones": _zr_good["zones"]}),
    "series alone": (_zr_contract(), {"zone_forecast": _zr_series}),
}
_zr_red = {name: _zr.shape_faults(contract, shown, 4) for name, (contract, shown) in _zr_planted.items()}
R.check("... red case: each planted difference is a fault, and the design's own shape is none (null control)",
        all(_zr_red.values()) and not _zr.shape_faults(_zr_contract(), _zr_good, 4),
        f"passed: {[name for name, faults in _zr_red.items() if not faults]}; {_zr.shape_faults(_zr_contract(), _zr_good, 4)}")
_zr_whole = {"zones": [{**row, "temperature": 21, "verdict": None} for row in _zr_good["zones"]],
             "zone_forecast": {key: [21, None, *values[2:]] for key, values in _zr_series.items()}}
R.check("... null control: a whole number of degrees, a step without a value and a verdict not reached yet are no fault", not _zr.shape_faults(_zr_contract(), _zr_whole, 4))
R.check("the fixture's rows hold every declared field with a value of its type, and its learner rows LearnerProgress's",
        all(set(row) == set(_zr.ROW) and all(_zr._is_a(row[key], kind) for key, kind in _zr.ROW.items()) for row in _zr_good["zones"])
        and all(set(p) <= set(_zr_payload.LearnerProgress.__annotations__) >= {"phase", "waiting_for"} for p in _zr.progress(_zr.groups(4)).values()))
# -- #4931 widened: every worker caller stays silent at WARNING under WORKER_STOPPING
import ast as _w4931_ast  # noqa: E402
import asyncio as _w4931_aio  # noqa: E402
import logging as _w4931_log  # noqa: E402


def _w4931_capture(coro_fn):
    records = []
    handler = _w4931_log.Handler(_w4931_log.WARNING)
    handler.emit = lambda rec: records.append(rec.getMessage())
    lg = _w4931_log.getLogger("heatpump_optimizer")
    lg.addHandler(handler)
    try:
        _w4931_aio.run(coro_fn())
    finally:
        lg.removeHandler(handler)
    return records


def _w4931_boom():
    raise _lc_wp.ProcessWorkerUnavailable("process worker exited rc=None: write to closed file")


# (a) Room history skipped via _best_effort_cycle_step(..., hass=...)
_w4931_h_stop, _w4931_h_run = FakeHass(), FakeHass()
_w4931_h_stop.data[_lc_sg.WORKER_STOPPING] = True
_w4931_h_run.data[_lc_sg.WORKER_STOPPING] = False
_lc_cm._FENCED_CAUSES.clear()
_w4931_room_stop = _w4931_capture(lambda: _lc_cm._best_effort_cycle_step(_w4931_boom, "Room history skipped: %s", hass=_w4931_h_stop))
_w4931_room_run = _w4931_capture(lambda: _lc_cm._best_effort_cycle_step(_w4931_boom, "Room history skipped: %s", hass=_w4931_h_run))
R.check("#4931: Room history skipped logs nothing when WORKER_STOPPING is set; warns once when not set",
        _w4931_room_stop == [] and len(_w4931_room_run) == 1 and "Room history skipped" in _w4931_room_run[0],
        f"stop={_w4931_room_stop} run={_w4931_room_run}")

# (b) What-if simulation failed via _warn_unless_stopping and _run_what_if
_w4931_wi_stop = _w4931_capture(lambda: _w4931_aio.sleep(0) if _lc_cm._warn_unless_stopping(_w4931_h_stop, "What-if simulation failed: %s", RuntimeError("pipe closed")) is None else None)
_w4931_wi_run = _w4931_capture(lambda: _w4931_aio.sleep(0) if _lc_cm._warn_unless_stopping(_w4931_h_run, "What-if simulation failed: %s", RuntimeError("pipe closed")) is None else None)
_lc_cm._FENCED_CAUSES.clear()
_w4931_rw_stop = _w4931_capture(lambda: _lc_cm._run_what_if(_lc_sg.SolveGate(), ((_w4931_boom, "Price tile skipped: %s"),), 30.0, _w4931_h_stop))
_w4931_rw_run = _w4931_capture(lambda: _lc_cm._run_what_if(_lc_sg.SolveGate(), ((_w4931_boom, "Price tile skipped: %s"),), 30.0, _w4931_h_run))
R.check("#4931: What-if simulation failed and _run_what_if log nothing when WORKER_STOPPING is set; warn when not set",
        _w4931_wi_stop == [] and len(_w4931_wi_run) == 1 and "What-if simulation failed" in _w4931_wi_run[0]
        and _w4931_rw_stop == [] and len(_w4931_rw_run) == 1 and "Price tile skipped" in _w4931_rw_run[0],
        f"wi=({_w4931_wi_stop}, {_w4931_wi_run}) rw=({_w4931_rw_stop}, {_w4931_rw_run})")

# (c) AST countermeasure: every caller of _await_off_loop / _await_optimize / _await_process in coordinator.py is audited
_w4931_tree = _w4931_ast.parse((_SP_PKG / "coordinator.py").read_text(encoding="utf-8"))
_w4931_targets = {"_await_off_loop", "_await_optimize", "_await_process"}
_w4931_callers: set[str] = set()


def _w4931_walk(node, enclosing="<module>"):
    cur = node.name if isinstance(node, (_w4931_ast.FunctionDef, _w4931_ast.AsyncFunctionDef)) else enclosing
    if isinstance(node, _w4931_ast.Call) and isinstance(node.func, _w4931_ast.Name) and node.func.id in _w4931_targets:
        _w4931_callers.add(cur)
    for child in _w4931_ast.iter_child_nodes(node):
        _w4931_walk(child, cur)


_w4931_walk(_w4931_tree)
_w4931_audited = {
    "_await_off_loop", "_await_optimize", "_learning_ports", "_hybrid_replayed",
    "_sysid_step_off_loop", "estimate", "_with_sensor_advisor",
    "_async_update_data", "_pipeline", "async_diagnose_interval",
    "async_simulate", "_held_solve",
}
_w4931_run_wi_calls = [
    n for n in _w4931_ast.walk(_w4931_tree)
    if isinstance(n, _w4931_ast.Call) and isinstance(n.func, _w4931_ast.Name) and n.func.id == "_run_what_if"
]
_w4931_run_wi_ok = bool(_w4931_run_wi_calls) and all(
    len(n.args) >= 4 or any(k.arg == "hass" for k in n.keywords) for n in _w4931_run_wi_calls
)
_w4931_be_worker_calls = [
    n for n in _w4931_ast.walk(_w4931_tree)
    if isinstance(n, _w4931_ast.Call) and isinstance(n.func, _w4931_ast.Name) and n.func.id == "_best_effort_cycle_step"
    and any(
        isinstance(sub, _w4931_ast.Call) and isinstance(sub.func, _w4931_ast.Name) and sub.func.id in _w4931_targets
        for sub in _w4931_ast.walk(n)
    )
]
_w4931_be_ok = bool(_w4931_be_worker_calls) and all(
    any(k.arg == "hass" and not (isinstance(k.value, _w4931_ast.Constant) and k.value.value is None) for k in n.keywords)
    for n in _w4931_be_worker_calls
)
_w4931_sim_fn = next(
    n for n in _w4931_ast.walk(_w4931_tree)
    if isinstance(n, _w4931_ast.AsyncFunctionDef) and n.name == "async_simulate"
)
_w4931_sim_warns_raw = any(
    isinstance(n, _w4931_ast.Call) and isinstance(n.func, _w4931_ast.Attribute) and n.func.attr == "warning"
    for n in _w4931_ast.walk(_w4931_sim_fn)
)
_w4931_sim_guarded = any(
    isinstance(n, _w4931_ast.Call) and isinstance(n.func, _w4931_ast.Name) and n.func.id == "_warn_unless_stopping"
    for n in _w4931_ast.walk(_w4931_sim_fn)
)
R.check("#4931 AST countermeasure: every worker caller in coordinator.py is audited and stop-guarded",
        _w4931_callers == _w4931_audited and _w4931_run_wi_ok and _w4931_be_ok
        and _w4931_sim_guarded and not _w4931_sim_warns_raw,
        f"callers={sorted(_w4931_callers)} diff={_w4931_callers ^ _w4931_audited} rw={_w4931_run_wi_ok} be={_w4931_be_ok} sim={(_w4931_sim_guarded, _w4931_sim_warns_raw)}")


R.section("R12-ONE-ENGINE-P2: the zone groups' step is exact for heat and weather held over it")

from heatpump_optimizer import zone_groups as _ox_zg, zone_physics as _ox_zp  # noqa: E402


def _ox_spec(name, air, ua, slab=0.0, transfer=0.0, joined=()):
    return _ox_zg.ZoneGroupSpec(name, name, thermal_mass_kwh_per_k=air, ua_share=ua, emitter_share=ua or 1.0, area_share=ua or 1.0, solar_share=ua,
                                emitter_kind="slab" if slab else "direct", slab_mass_kwh_per_k=slab, slab_transfer_kw_per_k=transfer, adjacency=joined)


def _ox_step(groups, loss, dt, air, slab, emitter, free, outdoor):
    ops = _ox_zp.build_step_operators(_ox_zg.zone_arrays(groups), np.array([loss]), dt)
    return _zone_step(ops, 0, np.array([air]), np.array([slab]), np.array([emitter]), np.array(free), outdoor)


_ox_four = (_ox_spec("a", 2.0, 0.3), _ox_spec("b", 1.0, 0.2, 3.0, 0.4, (("a", 0.1),)),
            _ox_spec("c", 3.0, 0.35, 5.0, 0.6, (("b", 0.1),)), _ox_spec("d", 0.6, 0.15, joined=(("c", 0.1),)))
_ox_t = np.arange(96)
_ox_model = _NzM(_NzP(zone_groups=_ox_four))
_ox_runs = [_ox_model.simulate_trajectory_batch(
    _NzS(room_temperature=21.0, slab_temperature=23.0), np.repeat(np.where(_ox_t % 16 < 8, 1.5, 0.0), cut)[None],
    _NzW(outdoor_temps=np.repeat(-5.0 + 5.0 * np.sin(_ox_t / 15.0), cut),
                  wind_speeds=np.repeat(4.0 + 4.0 * np.cos(_ox_t / 5.0), cut),
                  solar_radiation=np.repeat(np.maximum(0.0, 300.0 * np.sin(_ox_t / 15.0 - 1.0)), cut)), dt_hours=0.25 / cut) for cut in (1, 90)]
_ox_err = {k: float(np.abs(_ox_runs[0][k] - _ox_runs[1][k][:, :, ::90]).max()) for k in ("zone_air", "zone_slab")}
R.check("four groups without a valve end a day of quarter-hours within 0.001 K of the same day in 10 s steps",
        max(_ox_err.values()) < 0.001, f"{_ox_err}")

_ox_day = ([21.0, 19.0, 22.0, 18.0], [21.0, 27.0, 30.0, 18.0], [0.5, 1.0, 0.8, 0.3], [0.1, 0.0, 0.2, 0.05], -7.0)
_ox_whole = _ox_step(_ox_four, (0.05, 0.03, 0.06, 0.02), 1.0, *_ox_day)
_ox_half = _ox_step(_ox_four, (0.05, 0.03, 0.06, 0.02), 0.5, *_ox_day)
_ox_twice = _ox_step(_ox_four, (0.05, 0.03, 0.06, 0.02), 0.5, _ox_half[0][0].tolist(), _ox_half[1][0].tolist(), *_ox_day[2:])
_ox_split = max(float(np.abs(a - b).max()) for a, b in zip(_ox_whole, _ox_twice))
R.check("an hour is the same in one step as in two halves", _ox_split < 1e-11, f"{_ox_split}")
_ox_alone = _ox_step((_ox_spec("a", 2.0, 1.0),), (0.4,), 3.0, [20.0], [15.0], [0.8], [0.4], -5.0)
R.check("a room alone decays to where its heat meets its loss, exp(-U t / C) of the way left",
        abs(_ox_alone[0][0, 0] - (-2.0 + 22.0 * _nz_math.exp(-0.6))) < 1e-12 and _ox_alone[1][0, 0] == 15.0, f"{_ox_alone}")

# A group with neither loss nor neighbour has a rate of 0, which rounds to either side of it.
with np.errstate(all="raise", under="ignore"):
    _ox_tight = _ox_step((_ox_spec("a", 2.0, 1.0), _ox_spec("b", 0.5, 0.0), _ox_spec("c", 0.7, 0.0, 3.0, 0.9)), (0.4, 0.0, 0.0), 0.25,
                         [20.0, 20.0, 20.0], [20.0, 20.0, 20.0], [0.0, 1.0, 1.0], [0.0, 1.0, 0.85], -5.0)
R.check("a group that loses nothing keeps all of its heat, with a slab and without",
        abs(_ox_tight[0][0, 1] - 21.0) < 1e-10
        and abs(0.7 * (_ox_tight[0][0, 2] - 20.0) + 3.0 * (_ox_tight[1][0, 2] - 20.0) - 0.25 * 1.85) < 1e-10, f"{_ox_tight}")

_ox_row = _ox_zg.zone_arrays(tuple(_ox_spec(f"r{k}", 5.0, 0.1, joined=((f"r{k - 1}", 0.05),) if k else ()) for k in range(32)))
_ox_far = _ox_zp.build_step_operators(_ox_row, np.full((1, 32), 0.01), 0.25)
R.check("32 rooms in a row: what one end gets of the other in a quarter-hour is under the rounding, and never negative",
        _ox_far.phi.min() >= 0.0 and _ox_far.gain.min() >= 0.0 and _ox_far.phi[0, 0, 31] < 1e-15 < _ox_far.phi[0, 0, 1], f"{_ox_far.phi.min()} {_ox_far.gain.min()}")
_ox_again = [_ox_zp.build_step_operators(_ox_row, np.full((1, 32), loss), dt) for loss, dt in ((0.01, 0.25), (0.02, 0.25), (0.01, 0.5))]
R.check("the same weather is solved once, and another loss or another length anew",
        [ops is _ox_far for ops in _ox_again] == [True, False, False]
        and _ox_again[1].phi[0, 0, 0] < _ox_far.phi[0, 0, 0] > _ox_again[2].phi[0, 0, 0])

R.section("R12-ONE-ENGINE-P3: direct slab curve and bypassing zone groups")
from heatpump_optimizer import thermal_model as _ds_tm, valve_store as _ds_vs, zone_groups as _ds_zg  # noqa: E402

# R12-ONE-ENGINE-P3: a direct slab uses the same steady zone-law curve as a valve-fed slab,
# and flow_target_for_indoor delegates to nzone_flow_set so smart_write, sysid and flow_lift match.
_ds_cfg = {"two_zone_mode": "on", "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0, "topology_layout": "valve_upper_direct_slab"}
_ds_dir = _ds_tm.ThermalParameters.from_config(_ds_cfg)
_ds_fed = _ds_tm.ThermalParameters.from_config({**_ds_cfg, "topology_layout": "slab_shunt"})
_ds_md, _ds_mf = _ds_tm.ThermalModel(_ds_dir), _ds_tm.ThermalModel(_ds_fed)
_ds_ud, _ds_uf = _ds_zg.zone_loss(_ds_md, [0.0], [0.0]), _ds_zg.zone_loss(_ds_mf, [0.0], [0.0])
R.check("R12-ONE-ENGINE-P3: direct slab nzone_flow_set and flow_target_for_indoor match the valve-fed zone law",
        _ds_dir.slab_fed_direct and not _ds_fed.slab_fed_direct
        and np.array_equal(_ds_ud, _ds_uf)
        and _ds_vs.nzone_flow_set(_ds_dir, _ds_ud, [-15.0], [21.0])[0]
            == _ds_vs.nzone_flow_set(_ds_fed, _ds_uf, [-15.0], [21.0])[0]
        and _ds_md.flow_target_for_indoor(21.0, -15.0)
            == _ds_vs.nzone_flow_set(_ds_dir, _ds_ud, [-15.0], [21.0])[0]
        and _ds_vs.nzone_flow_set(_ds_dir, _ds_ud, [-15.0], [21.0], np.array([[0.5, 0.3]]))[0]
            == _ds_vs.nzone_flow_set(_ds_fed, _ds_uf, [-15.0], [21.0], np.array([[0.5, 0.3]]))[0],
        f"{_ds_md.flow_target_for_indoor(21.0, -15.0)} vs {_ds_mf.flow_target_for_indoor(21.0, -15.0)}")
_ds_g2 = [
    {"group_id": "slab", "label": "Slab", "area_share": 0.5, "ua_share": 0.08, "emitter_share": 0.6,
     "emitter_kind": "slab", "slab_mass_kwh_per_k": 4.0, "slab_transfer_kw_per_k": 0.6, "bypasses_valve": True},
    {"group_id": "direct", "label": "Direct", "area_share": 0.5, "ua_share": 0.08, "emitter_share": 0.4},
]
_ds_g3 = [*_ds_g2, {"group_id": "extra", "label": "Extra", "area_share": 0.3, "ua_share": 0.04, "emitter_share": 0.2}]
_ds_nz_rows = []
for _ds_lbl, _ds_grps, _ds_tz in (("2g_off", _ds_g2, "off"), ("3g_off", _ds_g3, "off"), ("2g_on", _ds_g2, "on")):
    _ds_ok = len(_ds_zg.validate_zone_groups_payload(_ds_grps)) == len(_ds_grps)
    _ds_p = _ds_tm.ThermalParameters.from_config({
        "zone_groups": _ds_grps, "mixing_valve_mode": "smart_write", "buffer_tank_volume": 500.0,
        "internal_gains": 0.5, "two_zone_mode": _ds_tz, "topology_layout": "valve_upper_direct_slab",
    })
    _ds_m = _ds_tm.ThermalModel(_ds_p)
    _ds_st = _ds_tm.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=-15.0, buffer_tank_temperature=40.0)
    _ds_want = _ds_vs.nzone_flow_set(_ds_p, _ds_zg.zone_loss(_ds_m, [0.0], [0.0]), [-15.0], [23.0])[0]
    _ds_got = _ds_m.flow_target_for_indoor(23.0, -15.0)
    _ds_def = _ds_p.mixing_valve_target or _ds_p.comfort_ceiling
    _ds_circ = _ds_vs._valve_draw_circuits(_ds_m, _ds_st, -15.0, 0.0, 0.0)[1][1]
    _ds_nz_rows.append((
        _ds_lbl, _ds_ok, _ds_p.nzone_active, _ds_p.slab_fed_direct,
        _ds_p.topology_layout == "valve_upper_direct_slab",
        _ds_got == _ds_want, _ds_m.flow_target_for_indoor(_ds_def, -15.0) == _ds_circ,
        round(_ds_got - _ds_want, 6),
    ))
R.check("R12-ONE-ENGINE-P3: bypassing zone groups stay on nzone_flow_set and match _valve_draw_circuits",
        all(all(r[1:7]) for r in _ds_nz_rows), f"{_ds_nz_rows}")

R.section("R12-ONE-ENGINE-CPU: cache-blocked comfort, cached flow balance, span scatter, and end-only slabs match bit for bit")

from heatpump_optimizer import batchmath as _oc_bm, zone_solver as _oc_zs  # noqa: E402

_oc_rng = np.random.default_rng(19)
_oc_over = _oc_rng.uniform(-0.5, 0.5, (5, 13))
_oc_over[0, 0], _oc_over[1, 2] = -0.0, float("nan")
_oc_hinge_ok = True
for _oc_w in (0.0, 0.05, 0.2):
    _oc_buf, _oc_out = _oc_over.copy(), np.empty_like(_oc_over)
    _oc_ret = _oc_bm.rounded_hinge(_oc_buf, _oc_w, out=_oc_out, scratch=_oc_buf)
    _oc_ref = _oc_bm.rounded_hinge(_oc_over, _oc_w)
    _oc_hinge_ok = _oc_hinge_ok and _oc_ret is _oc_out and np.array_equal(_oc_out, _oc_ref, equal_nan=True)
R.check("rounded_hinge with out and aliased scratch matches fresh allocation bit for bit across widths, -0.0 and NaN",
        _oc_hinge_ok)

_oc_zones = _oc_zs.zone_table(_NzP(zone_groups=_ox_four))
_oc_air = _oc_rng.uniform(17.5, 24.5, (140, 4, 96))
_oc_air[135, 2, 10] = float("nan")
_oc_comf_ok = True
for _oc_w, _oc_shape in ((0.0, (96,)), (0.1, (4, 96)), (0.1, (96,))):
    _oc_lo = np.full(_oc_shape, 20.0)
    _oc_hi = np.full(_oc_shape, 22.0)
    _oc_tg = np.full(_oc_shape, 21.0)
    _oc_bd = np.full(_oc_shape, 1.0)
    _oc_u = _oc_bm.rounded_hinge(_oc_lo - _oc_air, _oc_w)
    _oc_o = _oc_bm.rounded_hinge(_oc_air - _oc_hi, _oc_w)
    _oc_usq = _oc_bm.row_sums((_oc_u ** 2).reshape(140 * 4, 96)).reshape(140, 4)
    _oc_osq = _oc_bm.row_sums((_oc_o ** 2).reshape(140 * 4, 96)).reshape(140, 4)
    _oc_ul1 = _oc_bm.row_sums(_oc_u.reshape(140 * 4, 96)).reshape(140, 4)
    _oc_off = _oc_bm.row_sums((((_oc_air - _oc_tg) / _oc_bd) ** 2).reshape(140 * 4, 96)).reshape(140, 4)
    _oc_q, _oc_l, _oc_nr = np.zeros(140), np.zeros(140), np.zeros(140)
    for _oc_k, _oc_z in enumerate(_oc_zones):
        _oc_q = _oc_q + _oc_z.cost_weight * _oc_usq[:, _oc_k] * 10.0 + _oc_z.cost_weight * _oc_osq[:, _oc_k] * 5.0
        _oc_l = _oc_l + _oc_ul1[:, _oc_k]
        _oc_nr = _oc_nr + _oc_z.cost_weight * _oc_off[:, _oc_k]
    _oc_got = _oc_zs.comfort_terms(_oc_air, (_oc_tg, _oc_lo, _oc_hi, _oc_bd), _oc_zones, 1.25, (2.0, 0.1), _oc_w)
    _oc_comf_ok = (_oc_comf_ok
                   and np.array_equal(_oc_got[0], 1.25 * _oc_q + 1.25 * _oc_l * 2.0, equal_nan=True)
                   and np.array_equal(_oc_got[1], 0.1 * 1.25 * _oc_nr, equal_nan=True))
R.check("chunked comfort_terms matches the full-array formula bit for bit across broadcast, chunk boundary and NaN",
        _oc_comf_ok)

_oc_calm = np.full((3, 4, 96), 21.0)
_oc_calm_got = _oc_zs.comfort_terms(
    _oc_calm, (np.full((4, 96), 21.0), np.full((4, 96), 20.0), np.full((4, 96), 22.0), np.full((4, 96), 1.0)),
    _oc_zones, 1.0, (2.0, 0.1), 0.1)
_oc_calm_nan = _oc_calm.copy()
_oc_calm_nan[1, 2, 5] = float("nan")
_oc_calm_nan_got = _oc_zs.comfort_terms(
    _oc_calm_nan, (np.full((4, 96), 21.0), np.full((4, 96), 20.0), np.full((4, 96), 22.0), np.full((4, 96), 1.0)),
    _oc_zones, 1.0, (2.0, 0.1), 0.1)
R.check("comfort_terms skips non-breaching chunks with exact zero cost and propagates isolated NaN",
        np.array_equal(_oc_calm_got[0], np.zeros(3)) and np.array_equal(_oc_calm_got[1], np.zeros(3))
        and bool(np.isnan(_oc_calm_nan_got[0][1])) and _oc_calm_nan_got[0][0] == 0.0)

_oc_in_ok = True
for _oc_temp in (20.01, 21.99):
    _oc_in_air = np.full((2, 4, 8), _oc_temp)
    _oc_in_c = (np.full((4, 8), 21.0), np.full((4, 8), 20.0), np.full((4, 8), 22.0), np.full((4, 8), 1.0))
    _oc_in_got = _oc_zs.comfort_terms(_oc_in_air, _oc_in_c, _oc_zones, 1.0, (2.0, 0.1), 0.1)
    _oc_in_u = _oc_bm.rounded_hinge(_oc_in_c[1] - _oc_in_air, 0.1)
    _oc_in_o = _oc_bm.rounded_hinge(_oc_in_air - _oc_in_c[2], 0.1)
    _oc_in_q, _oc_in_l = np.zeros(2), np.zeros(2)
    for _oc_k, _oc_z in enumerate(_oc_zones):
        _oc_in_l += _oc_bm.row_sums(_oc_in_u[:, _oc_k])
        _oc_in_q += _oc_z.cost_weight * _oc_bm.row_sums(_oc_in_u[:, _oc_k] ** 2) * 10.0
        _oc_in_q += _oc_z.cost_weight * _oc_bm.row_sums(_oc_in_o[:, _oc_k] ** 2) * 5.0
    _oc_in_ok = _oc_in_ok and bool(np.all(_oc_in_got[0] > 0.0)) and np.array_equal(_oc_in_got[0], _oc_in_q + _oc_in_l * 2.0)
R.check("comfort_terms evaluates parabola-interior air within half-width of either bound", _oc_in_ok)

_oc_arrays = _nz_zg.zone_arrays(_ox_four)
_oc_ws_ok = True
for _oc_shape in ((4,), (5, 4), (3, 5, 4)):
    _oc_vals = _oc_rng.uniform(15.0, 30.0, _oc_shape)
    _oc_ws_ok = (_oc_ws_ok
                 and np.array_equal(_nz_zg._weighted_sum_last(_oc_vals, _oc_arrays.area_share),
                                    _nz_zg.sum_groups(_oc_vals * _oc_arrays.area_share)))
_oc_h_air = _oc_rng.uniform(18.0, 23.0, (3, 5, 4))
_oc_h_slab = _oc_rng.uniform(20.0, 27.0, (3, 5, 4))
_oc_h_got = _nz_zg.house_temperatures(_oc_arrays, _oc_h_air, _oc_h_slab)
_oc_h_ref_air = _nz_zg.sum_groups(_oc_h_air * _oc_arrays.area_share)
_oc_h_ref_slab = _nz_zg.sum_groups(_oc_h_slab * _oc_arrays.c_slab) / _oc_arrays.c_slab.sum()
_oc_ws_ok = (_oc_ws_ok and np.array_equal(_oc_h_got[0], _oc_h_ref_air)
             and np.array_equal(_oc_h_got[3], _oc_h_ref_slab))
R.check("_weighted_sum_last and house_temperatures match sum_groups across 1D/2D/3D shapes including last zone",
        _oc_ws_ok)

_oc_p_v = _NzP(zone_groups=_ox_four, mixing_valve_mode="smart_write", buffer_tank_volume=300.0, max_electrical_power=4.0)
_oc_p_v2 = _nz_replace(_oc_p_v, max_electrical_power=8.0)
_oc_m_v = _NzM(_oc_p_v)
_oc_loss_a = np.full((8, 4), 0.05)
_oc_loss_b = np.full((8, 4), 0.08)
_oc_out = np.full(8, -2.0)
_oc_ua, _oc_ua2 = (tuple(_nz_vs.zone_conductances(p)) for p in (_oc_p_v, _oc_p_v2))
_oc_fb = _nz_vs._flow_balance(_oc_arrays, _oc_loss_a.tobytes(), _oc_ua)
_oc_fs1 = _nz_vs.nzone_flow_set(_oc_p_v, _oc_loss_a, _oc_out, None, None)
_oc_fs2 = _nz_vs.nzone_flow_set(_oc_p_v, _oc_loss_a, _oc_out, None, None)
_oc_fs3 = _nz_vs.nzone_flow_set(_oc_p_v, _oc_loss_b, _oc_out, None, None)
_oc_fs4 = _nz_vs.nzone_flow_set(_oc_p_v, _oc_loss_a, _oc_out, None, np.full((8, 4), 0.4))
_oc_fs_ua2 = _nz_vs.nzone_flow_set(_oc_p_v2, _oc_loss_a, _oc_out, None, None)
_oc_fs_ua2_ref = _nz_vs._flow_balance.__wrapped__(_oc_arrays, _oc_loss_a.tobytes(), _oc_ua2)
_oc_fs_ua1_ref = _nz_vs._flow_balance.__wrapped__(_oc_arrays, _oc_loss_a.tobytes(), _oc_ua)
R.check("cached nzone_flow_set is immutable and responds to loss, room heat and valve ua changes",
        not _oc_fb[0].flags.writeable and isinstance(_oc_fb[1], tuple) and isinstance(_oc_fb[2], tuple)
        and _oc_fs1 == _oc_fs2 and _oc_fs3[0] > _oc_fs1[0] > _oc_fs4[0]
        and _nz_vs.valve_ua(_oc_p_v) != _nz_vs.valve_ua(_oc_p_v2)
        and _oc_fs1 != _oc_fs_ua2 and _oc_fb[1] == _oc_fs_ua1_ref[1]
        and _nz_vs._flow_balance(_oc_arrays, _oc_loss_a.tobytes(), _oc_ua2)[1] == _oc_fs_ua2_ref[1],
        f"{_oc_fs1[0]} {_oc_fs3[0]} {_oc_fs4[0]} {_oc_fs_ua2[0]}")

_oc_plans = np.tile(np.linspace(0.0, 2.0, 16), (17, 1))
_oc_plans[1:] += np.eye(16) * 0.1
_oc_plans = np.concatenate([_oc_plans[:1], _oc_plans])  # duplicate row 0 -> apart == n
_oc_w = _nz_weather(16)
_oc_s = _NzS(room_temperature=20.0, slab_temperature=22.0, buffer_tank_temperature=38.0)
_oc_ph = _nz_tm._nzone_pump_heat(_oc_m_v, _oc_plans, _oc_plans, _oc_w)
_oc_r_full = _nz_zp.simulate_nzone(_oc_m_v, _oc_s, _oc_ph, _oc_w, _oc_plans.shape, 0.25, apart=None, full_tracks=True)
_oc_r_part = _nz_zp.simulate_nzone(_oc_m_v, _oc_s, _oc_ph, _oc_w, _oc_plans.shape, 0.25, apart=_nz_zp.parted(_oc_plans), full_tracks=True)
_oc_r_end = _nz_zp.simulate_nzone(_oc_m_v, _oc_s, _oc_ph, _oc_w, _oc_plans.shape, 0.25, apart=_nz_zp.parted(_oc_plans), full_tracks=False)
_oc_r_one = _nz_zp.simulate_nzone(
    _oc_m_v, _oc_s, _nz_tm._nzone_pump_heat(_oc_m_v, _oc_plans[5:6], _oc_plans[5:6], _oc_w), _oc_w, (1, 16), 0.25)
_oc_bt_full = _oc_m_v.simulate_trajectory_batch(_oc_s, _oc_plans, _oc_w, dt_hours=0.25, full_tracks=True)
_oc_bt_end = _oc_m_v.simulate_trajectory_batch(_oc_s, _oc_plans, _oc_w, dt_hours=0.25, full_tracks=False)
R.check("simulate_nzone span scatter matches full walk and single row bit for bit, duplicate row included",
        all((a is None and b is None) or np.array_equal(a, b) for a, b in zip(_oc_r_full, _oc_r_part))
        and all((a is None and b is None) or np.array_equal(a[5:6], b) for a, b in zip(_oc_r_part, _oc_r_one)))
R.check("full_tracks=False matches full_tracks=True bit for bit on air, end slabs, buffer and house end summaries",
        np.array_equal(_oc_r_part.slab[:, :, -1:], _oc_r_end.slab)
        and np.array_equal(_oc_bt_full["zone_air"], _oc_bt_end["zone_air"])
        and np.array_equal(_oc_bt_full["zone_slab"][:, :, -1:], _oc_bt_end["zone_slab"])
        and np.array_equal(_oc_bt_full["buffer"], _oc_bt_end["buffer"])
        and all(np.array_equal(_oc_bt_full[k][:, -1:], _oc_bt_end[k]) for k in ("room", "upper", "lower", "slab")))

_oc_w_src = _nz_weather(
    16, second_source=_nz_vs.SecondSource(capacity_kw=np.full(16, 50.0), design_spread_k=5.0))
_oc_s_cold = _NzS(room_temperature=20.0, slab_temperature=22.0, buffer_tank_temperature=22.0)
_oc_src_full = _oc_m_v.simulate_trajectory_batch(_oc_s_cold, _oc_plans, _oc_w_src, dt_hours=0.25, full_tracks=True)
_oc_src_end = _oc_m_v.simulate_trajectory_batch(_oc_s_cold, _oc_plans, _oc_w_src, dt_hours=0.25, full_tracks=False)
R.check("full_tracks=False keeps the second-source flow book bit for bit",
        _oc_src_full["source"] is not None and float(_oc_src_full["source"].max()) > 0.0
        and np.array_equal(_oc_src_full["source"], _oc_src_end["source"]),
        f"{_oc_src_full['source'] is not None and float(_oc_src_full['source'].max())}")

_oc_empty_ok = (
    _nz_zp.parted(np.empty((0, 8))).tolist() == []
    and _nz_zp.parted(np.empty((1, 0))).tolist() == [0]
    and _nz_zp.parted(np.empty((3, 0))).tolist() == [0, 0, 0]
)
for _oc_eshape in ((0, 8), (3, 0)):
    _oc_ep = np.empty(_oc_eshape)
    _oc_er = _nz_zp.simulate_nzone(
        _oc_m_v, _oc_s, _nz_tm._nzone_pump_heat(_oc_m_v, _oc_ep, _oc_ep, _nz_weather(_oc_eshape[1])),
        _nz_weather(_oc_eshape[1]), _oc_eshape, 0.25, apart=_nz_zp.parted(_oc_ep), full_tracks=False)
    _oc_empty_ok = (_oc_empty_ok and _oc_er.air.shape == (_oc_eshape[0], 4, _oc_eshape[1] + 1)
                    and _oc_er.slab.shape == (_oc_eshape[0], 4, 1))
R.check("parted and simulate_nzone handle empty batch or empty horizon cleanly", _oc_empty_ok)



R.section("R12-OWNER-COMBI-LAYERED: combi repair flow, topology and assistant")
import asyncio as _cls_aio  # noqa: E402
from unittest import mock as _cls_mock  # noqa: E402
from heatpump_optimizer import assistant as _cls_asst, const as _cls_c, repairs as _cls_rep  # noqa: E402
from heatpump_optimizer import thermal_model as _cls_tm, topology as _cls_topo  # noqa: E402

_cls_active_cfg = {
    "dhw_enabled": True,
    "mixing_valve_mode": "manual",
    "buffer_tank_volume": 500.0,
    "dhw_tank_volume": 200.0,
    "dhw_combi_tank_enabled": True,
    "dhw_combi_tank_type": "internal_coil",
    "combi_dhw_effectiveness": 0.85,
    "combi_potable_volume_l": 30.0,
    "dhw_setpoint": 45.0,
    "dhw_min_temperature": 40.0,
    "buffer_max_temperature": 60.0,
}
_cls_mig = _cls_tm.store_as_two_tanks(_cls_active_cfg)
_cls_desc = _cls_topo.describe_setup({**_cls_mig, "buffer_tank_temp_entity": "sensor.buf"}, "en")
_cls_rg = _cls_asst.build_row_gates()["combi_dhw_effectiveness"]
R.check(
    "topology.describe_setup, _combi_store_probed and assistant row gate read combi_store / one_store (F4e)",
    _cls_desc["dhw_source"] == "combi"
    and _cls_topo._combi_store_probed({**_cls_mig, "buffer_tank_temp_entity": "sensor.buf"}) is True
    and _cls_rg(_cls_mig) is True and _cls_rg({}) is False
    and _cls_c.COMBI_STORE_SEPARATE in _cls_asst._FALLBACK_SELECT_OPTIONS[_cls_c.CONF_COMBI_STORE],
    f"src={_cls_desc['dhw_source']} probed={_cls_topo._combi_store_probed({**_cls_mig, 'buffer_tank_temp_entity': 'sensor.buf'})}",
)

_cls_entries = {}
for _cls_choice in ("layered", "uniform", "tank_in_tank"):
    _cls_entry = SimpleNamespace(entry_id=f"e_{_cls_choice}", data={_cls_c.CONF_COMBI_STORE: "unasked"}, options={})
    _cls_reloaded = []
    _cls_cleared = []
    _cls_flow = _cls_rep.CombiStoreRepairFlow()
    _cls_flow.hass = SimpleNamespace(
        config_entries=SimpleNamespace(
            async_get_entry=lambda eid, _e=_cls_entry: _e if eid == _e.entry_id else None,
            async_entries=lambda domain=None, _e=_cls_entry: [_e],
            async_update_entry=lambda e, options: setattr(e, "options", dict(options)),
            async_reload=lambda eid, _r=_cls_reloaded: _cls_aio.sleep(0) if not _r.append(eid) else _cls_aio.sleep(0),
        ),
        data={},
    )
    _cls_flow.data = {"entry_id": _cls_entry.entry_id}
    _cls_flow.async_show_form = lambda **kw: {"type": "form", **kw}
    _cls_flow.async_create_entry = lambda **kw: {"type": "create_entry", **kw}
    _cls_form = _cls_aio.run(_cls_flow.async_step_init(None))
    with _cls_mock.patch.object(_cls_rep, "clear_issue", lambda hass, iid, eid=None, _c=_cls_cleared: _c.append((iid, eid))):
        _cls_done = _cls_aio.run(_cls_flow.async_step_confirm({_cls_c.CONF_COMBI_STORE: _cls_choice}))
    _cls_entries[_cls_choice] = (
        _cls_form["type"],
        _cls_done["type"],
        _cls_entry.options.get(_cls_c.CONF_COMBI_STORE),
        _cls_entry.options.get(_cls_c.CONF_COMBI_CHARGE_BELOW),
        _cls_reloaded,
        _cls_cleared,
    )
R.check(
    "CombiStoreRepairFlow prompts, writes combi_store + share (0.7 uniform, 0.0 layered/tank_in_tank), reloads and clears issue",
    all(
        v[0] == "form" and v[1] == "create_entry" and v[2] == k
        and v[3] == (0.7 if k == "uniform" else 0.0)
        and v[4] == [f"e_{k}"] and v[5] == [(_cls_c.ISSUE_COMBI_STORE_LAYERED, f"e_{k}")]
        for k, v in _cls_entries.items()
    ),
    repr(_cls_entries),
)


# -- one owner per rule (R12-SIMPLIFY-P14) -------------------------------------
from heatpump_optimizer import const as _p14_c, draw_range as _p14_dr, drift as _p14_drift  # noqa: E402
from heatpump_optimizer import entity as _p14_ent, entry_config as _p14_ec, heat_curve as _p14_hc  # noqa: E402
from heatpump_optimizer.inputs import newly_read as _p14_newly  # noqa: E402


def _p14_reads(config):
    return bool(config.get("on"))


_p14_new = [_p14_newly("e", view, now, _p14_reads) for view, now in (
    ({"e": "s.b", "on": True}, {"e": "s.a", "on": True}),
    ({"e": "s.a", "on": True}, {"e": "s.a"}),
    ({"e": "s.b"}, {"e": "s.a"}),
    ({"e": "s.a", "on": True}, {"e": "s.a", "on": True}),
    ({"e": "s.a"}, {"e": "s.a"}),
    ({"e": "s.a"}, {"e": "s.a", "on": True}),
)]
R.check(
    "a source is read when it is chosen and when a save switches it on; null: not while it is in force, nor while unread",
    _p14_new == [True, True, True, False, False, False], f"{_p14_new}",
)
from heatpump_optimizer import scenario_offer as _p14_so  # noqa: E402

_p14_h = FakeHass({"sensor.bare": FakeState("1.0", attributes={"unit_of_measurement": "SEK/kWh"})})
_p14_scen = {_p14_c.CONF_SCENARIO_SOURCE: _p14_c.SCENARIO_SOURCE_TEMPLATE, _p14_c.CONF_SCENARIO_TEMPLATE: _p14_c.SCENARIO_TEMPLATE_ENTITY,
             _p14_c.CONF_SCENARIO_ENTITY: "sensor.bare", _p14_c.CONF_SCENARIO_CURRENCY_FACTOR: 1.0}
_p14_on = {_p14_c.CONF_SCENARIO_SAVINGS_ENABLED: True}
_p14_turned = [_p14_so.validate_scenario_input(_p14_h, _p14_on, {**_p14_scen, **was}) for was in ({}, _p14_on)]
R.check(
    "a scenario switched on reads the entity it held while off; null: one in force is not read again",
    list(_p14_turned[0]) == [_p14_c.CONF_SCENARIO_ENTITY] and _p14_turned[1] == {}, f"{_p14_turned}",
)
_p14_same = [_p14_c.same_setting(a, b) for a, b in (
    (1.0, 1.0 + 1e-10), ("1.0", 1), (0.0, 5e-10), ([1], [1]), (None, None),
    (1.0, 1.0 + 1e-8), ("07", "7"), (0.0, 2e-9), ("x", 1), (1, "x"), (None, 0), (True, False), (True, 1), (10**400, 1))]
R.check(
    "same_setting takes a number for its text and its rounded copy; null: two texts, a bool, None and a non-number differ",
    _p14_same == [True] * 5 + [False] * 9, f"{_p14_same}",
)
_p14_slots = {slot: _p14_hc.commanded({slot: "x/y"}) for slot in _p14_ent.ECL110_TOPIC_SLOTS}
_p14_shown = [_p14_ent.published_displace({"ecl110_displace": 2.0, "ecl110_effective_displace": 1.5}, cfg, *key)
              for cfg in ({_p14_c.CONF_ECL110_COMMAND_TOPIC: "x/y"}, {_p14_c.CONF_ECL110_STATE_TOPIC: "x/y"})
              for key in ((), ("ecl110_effective_displace",))]
R.check(
    "each heat-curve output alone commands the displace, and both displacements show; null: the state topic does neither",
    _p14_slots == {slot: slot != _p14_c.CONF_ECL110_STATE_TOPIC for slot in _p14_slots} and len(_p14_slots) == 4
    and _p14_shown == [2.0, 1.5, None, None],
    f"{_p14_slots} {_p14_shown}",
)
_p14_fix = _p14_ec.stored_repairs({
    "pump_duty_mode": ["x"], "scenario_source": None, "dhw_setpoint": "50", "target_temperature": True,
    "scenario_template": "no such template", "dhw_min_temperature": 41, "name": 7})
R.check(
    "one repair names a choice that is no text and a number that is none; null: text in a choice, a number and a key with no parse stay",
    _p14_fix == {"pump_duty_mode": _p14_c.DEFAULT_PUMP_DUTY_MODE, "scenario_source": None, "dhw_setpoint": 50.0,
                 "target_temperature": _p14_c.DEFAULT_TARGET_TEMP},
    f"{_p14_fix}",
)
_p14_floor = [_p14_dr._stored_floor({"floor_kw": raw}, 1.0, 5)[0]
              for raw in (2.5, 1.0, True, "2.5", float("nan"), float("inf"), 10**400, None)]
_p14_floats = [_p14_drift._finite_floats(raw) for raw in ([1, 2.5], [], [1, True], [1, float("nan")], [10**400], ["1"], None)]
R.check(
    "a stored floor and a stored drift reference take finite numbers only; null: 2.5 and [1, 2.5] are read",
    _p14_floor == [2.5] + [None] * 7 and _p14_floats == [[1.0, 2.5], []] + [None] * 5, f"{_p14_floor} {_p14_floats}",
)

R.section("R12 survivor checks: surface seam (ledger, valve_store)")
from heatpump_optimizer import ledger as _r12s_ledger  # noqa: E402
from heatpump_optimizer import valve_store as _r12s_vs  # noqa: E402

_r12s_ml = _r12s_ledger.MonthlyLedger()
_r12s_when = datetime(2026, 3, 1, tzinfo=UTC)
_r12s_ml.add(_r12s_when, "spot", kwh=10.0, sek=10.0)
_r12s_ml.add(_r12s_when, "reason:floor", kwh=2.0, sek=2.0)
_r12s_ml.add(_r12s_when, _r12s_ledger.SCENARIO_LINE_PREFIX + "alt", kwh=1.0, sek=1.0)
_r12s_rep = _r12s_ledger.freeze_month_report(_r12s_ml, "2026-03", compressor_starts=0, contract_comparison={})
R.check(
    "freeze_month_report excludes both reason and scenario lines from billed lines",
    sorted(_r12s_rep["lines"]) == ["spot"],
    f"lines={sorted(_r12s_rep['lines'])}",
)
_r12s_vec_span0 = _r12s_vs.wood_share(np.array([20.0]), np.array([30.0]), 25.0, np.array([25.0]))
_r12s_vec_m0 = _r12s_vs.wood_share(np.array([20.0]), np.array([20.0]), 25.0, np.array([19.0]), margin=0.0)
R.check(
    "wood_share stays finite for scalars and arrays when flow_set == floor_temp or margin == 0",
    float(_r12s_vs.wood_share(np.array([20.0]), np.array([30.0]), 25.0, np.array([25.0]))[0]) == 0.0
    and bool(np.isfinite(_r12s_vec_span0[0])) and float(_r12s_vec_span0[0]) == 0.0
    and bool(np.isfinite(_r12s_vec_m0[0])) and float(_r12s_vec_m0[0]) == 0.0,
    f"span0={_r12s_vec_span0!r} m0={_r12s_vec_m0!r}",
)

R.section("D1-s2-71 (#5143): the savers that wait for the startup read")
# D1-s2-71 (#5143): the sibling savers of D1-s2-52. Each seeds its store, then
# restarts against a startup read held open and saves during it; the document
# on disk must still hold the seeded value.
import asyncio as _asyncio  # noqa: E402
import json as _ss_json  # noqa: E402
from datetime import timedelta as _ss_td  # noqa: E402

from heatpump_optimizer import boost as _ss_boost, const as _ss_const, notifier as _ss_notifier  # noqa: E402
from heatpump_optimizer import entry_tasks as _ss_tasks, store as _ss_store  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _SsCoord  # noqa: E402
from homeassistant.helpers import storage as _ss_storage  # noqa: E402
from heatpump_optimizer import pump_arbiter as _ss_arbiter, room_record as _ss_room_record  # noqa: E402
from heatpump_optimizer import room_source as _ss_room_source, tank_memory as _ss_tanks  # noqa: E402
from heatpump_optimizer.inputs import InputReading as _SsReading  # noqa: E402
from heatpump_optimizer.manual_plan import ManualOverride as _SsOverride  # noqa: E402
from homeassistant.util import dt as _ss_dt  # noqa: E402

class _SsHass(FakeHass):
    """A spawned load or save is a real task, as in Home Assistant."""

    def async_create_task(self, coro):
        return _asyncio.get_running_loop().create_task(coro)


_SS_DATA = {
    "tibber_token": "x", "weather_entity": "weather.home",
    _ss_const.CONF_ROOM_SOURCE_A_KIND: sorted(_ss_const.ROOM_SOURCE_STORED_KINDS)[0],
    _ss_const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.stove",
}


def _ss_coordinator(entry_id):
    return _SsCoord(_SsHass(), FakeEntry(data=dict(_SS_DATA), entry_id=entry_id))


async def _ss_made(entry_id):
    coord = _ss_coordinator(entry_id)
    await _asyncio.wait(set(coord.tasks._kept), timeout=5)
    return coord


def _ss_disk(entry_id, suffix):
    found = [v for k, v in _ss_storage._DISK.items() if entry_id in k and k.endswith(suffix)]
    return _ss_json.loads(found[0]) if found else {}


async def _ss_held(body):
    """Run ``body(gate)`` with every store's read parked until the gate opens."""
    gate, orig = _asyncio.Event(), _ss_storage.Store.async_load

    async def _gated(self):
        await gate.wait()
        return await orig(self)

    _ss_storage.Store.async_load = _gated
    try:
        return await body(gate)
    finally:
        _ss_storage.Store.async_load = orig


def _ss_tank_reading(value, problem=None):
    return _SsReading(key="k", entity_id="sensor.b", value=value, text=None, flag=None,
                      age_minutes=0.0, max_age_minutes=None, problem=problem, quiet=False, unit="C")


async def _ss_case(name, make, load, learn, save, suffix, marker, racing=lambda o: None, seed_save=None):
    entry_id = f"ss_race_{name}"
    seed = await make(entry_id)
    await load(seed)
    learn(seed)
    await (seed_save or save)(seed)
    want = marker(_ss_disk(entry_id, suffix))

    async def body(gate):
        # A coordinator's own reads start in its constructor; the others here.
        obj = await make(entry_id, settle=False)
        reading = _asyncio.get_running_loop().create_task(load(obj))
        await _asyncio.sleep(0)
        racing(obj)
        saving = _asyncio.get_running_loop().create_task(save(obj))
        await _asyncio.sleep(0)
        gate.set()
        await _asyncio.wait({reading, saving, *getattr(getattr(obj, "tasks", None), "_kept", ())}, timeout=5)
        saving.result()
        return marker(_ss_disk(entry_id, suffix))

    got = await _ss_held(body)
    return name, bool(want) and got == want, want, got


async def _ss_coord(entry_id, settle=True):
    return await _ss_made(entry_id) if settle else _ss_coordinator(entry_id)


async def _ss_nothing(_obj):
    return None


def _ss_notifier_of(hass):
    async def make(entry_id, settle=True):
        return _ss_notifier.Notifier(hass, entry_id, _asyncio.create_task)
    return make


def _ss_rooms_of(hass):
    async def make(entry_id, settle=True):
        return _ss_room_record._Record(hass, _ss_store.QuarantiningStore(
            hass, _ss_room_record.ROOM_HISTORY_STORE_VERSION, f"{entry_id}_room_history"))
    return make


def _ss_tanks_of(hass):
    async def make(entry_id, settle=True):
        return _ss_tanks.TankMemory(hass, entry_id)
    return make


def _ss_learn_snapshot(c):
    c._snapshot_ring.take(_ss_dt.now(), {"thermal": {"scale": 1.0}}, {"temperature_bias": 0.1}, True)


def _ss_learn_rooms(rec):
    rec.history.times.append((int(_ss_dt.now().timestamp()) // 1800 - 2) * 30)
    for column in rec.history.house.values():
        column.append(100)


def _ss_learn_duty(c):
    held = _ss_arbiter.state_for(c)
    held.night_before["silent"] = False
    held.dropped["silent"] = 1


async def _ss_seed_tanks(memory):
    await memory.store().async_save(
        {"dhw": {"level_c": 51.0, "at": _ss_dt.now().isoformat(), "entity_id": "sensor.d"}})


async def _ss_boost_save(c):
    """The scheduled writer, as a press or an adopted action asks for it."""
    _ss_boost._schedule_persist(c)
    await _asyncio.wait_for(_asyncio.gather(
        *[t for t in c.tasks._kept if "persist" in t.get_coro().__qualname__]), timeout=5)


async def _ss_room_source_case():
    entry_id = "ss_race_room_source"
    seed = await _ss_made(entry_id)
    states = _ss_room_source.states_for(seed)
    states["a"] = _ss_room_source.SlotState(stored_kwh=5.0, last_at=_ss_dt.now())
    await _ss_boost.persist_room_source(seed, seed.effective_config, throttle=False)
    kept = lambda: round(next(iter(_ss_disk(entry_id, "room_source").values()), {}).get("stored_kwh", 0.0), 1)
    want = kept()

    async def body(gate):
        coord = _ss_coordinator(entry_id)
        await _asyncio.sleep(0)
        _ss_room_source.states_for(coord)["a"] = _ss_room_source.SlotState(stored_kwh=0.0, last_at=_ss_dt.now())
        saving = _asyncio.get_running_loop().create_task(
            _ss_boost.persist_room_source(coord, coord.effective_config, throttle=False))
        await _asyncio.sleep(0)
        gate.set()
        await _asyncio.wait({saving, *coord.tasks._kept}, timeout=5)
        saving.result()
        return kept()

    got = await _ss_held(body)
    return "room_source", bool(want) and got == want, want, got


async def _ss_all():
    hass = _SsHass()
    rows = [
        await _ss_case("dhw_profile", _ss_coord, _ss_nothing,
                       lambda c: setattr(c._dhw_learner, "daytype_samples", [9, 4]),
                       lambda c: c._dhw_learner.async_save_profile(), "dhw_profile",
                       lambda d: d.get("profile_weekday_samples")),
        await _ss_case("dhw_draws", _ss_coord, _ss_nothing,
                       lambda c: setattr(c._dhw_learner.draw_stats, "_open_label", "06-09"),
                       lambda c: c._dhw_learner.async_save_draws(), "dhw_draws", lambda d: d.get("open_label")),
        await _ss_case("manual_plan", _ss_coord, _ss_nothing,
                       lambda c: setattr(c, "_manual_override", _SsOverride(
                           [], None, _ss_dt.now() + _ss_td(hours=20))),
                       lambda c: c._async_save_manual_plan(), "manual_plan", lambda d: d.get("expires_at")),
        await _ss_case("snapshots", _ss_coord, _ss_nothing, _ss_learn_snapshot,
                       lambda c: c._async_save_snapshots(), "snapshots", lambda d: d.get("snapshots")),
        await _ss_case("boost", _ss_coord, _ss_nothing,
                       lambda c: setattr(_ss_boost.held_for(c), "ignore_extheat_block", True),
                       _ss_boost_save, "_boost", lambda d: d.get("ignore_extheat_block")),
        await _ss_case("pump_duty", _ss_coord, _ss_arbiter._load, _ss_learn_duty,
                       _ss_arbiter._persist, "pump_duty", lambda d: d.get("night_before")),
        await _ss_case("legionella", _ss_coord, _ss_nothing,
                       lambda c: setattr(c._legionella, "last_cycle", _ss_dt.now() - _ss_td(days=3)),
                       lambda c: c._legionella.async_save(), "legionella", lambda d: d.get("last_cycle"),
                       racing=lambda c: setattr(c._legionella, "counted_from", _ss_dt.now())),
        await _ss_case("notifier", _ss_notifier_of(hass), lambda n: n.async_load(),
                       lambda n: n._sent.update(k="v"), lambda n: n._async_save(), "notifier",
                       lambda d: d.get("sent")),
        await _ss_case("room_record", _ss_rooms_of(hass),
                       lambda r: _ss_room_record._load(r, _ss_dt.now()), _ss_learn_rooms,
                       _ss_room_record._persist, "room_history", lambda d: d.get("times")),
        await _ss_case("tank_memory", _ss_tanks_of(hass), lambda m: m.async_restore(), lambda m: None,
                       lambda m: m.async_note(_ss_dt.now(), (
                           (_ss_tank_reading(None, "unavailable"), None), (_ss_tank_reading(30.0), "sensor.b"))),
                       "tank_memory", lambda d: d.get("dhw", {}).get("level_c"), seed_save=_ss_seed_tanks),
        await _ss_room_source_case(),
    ]
    return rows


async def _ss_stuck():
    """A read that never ends: the unload still ends, and the document stays."""
    entry_id = "ss_stuck"
    seed = await _ss_made(entry_id)
    _ss_boost.held_for(seed).ignore_extheat_block = True
    await _ss_boost.persist(seed)
    wait, _ss_tasks.END_WAIT_S = _ss_tasks.END_WAIT_S, 0.05
    plain = _ss_storage.Store.async_load

    async def body(_gate):
        coord = _ss_coordinator(entry_id)
        await _asyncio.sleep(0)
        # Only the startup reads stay parked; one the unload starts runs.
        _ss_storage.Store.async_load = plain
        _ss_boost._schedule_persist(coord)
        saving = next(t for t in coord.tasks._kept if "persist" in t.get_coro().__qualname__)
        await _asyncio.wait_for(coord.async_shutdown(), timeout=5)
        await _asyncio.wait_for(
            _ss_boost.persist_room_source(coord, coord.effective_config, throttle=False), timeout=5)
        return saving.done()

    try:
        done = await _ss_held(body)
    finally:
        _ss_tasks.END_WAIT_S = wait
    return done, _ss_disk(entry_id, "_boost").get("ignore_extheat_block")


async def _ss_long_boost():
    """A stored boost past its window is saved back by the restore itself."""
    entry_id = "ss_long"
    seed = await _ss_made(entry_id)
    key = f"{_ss_const.DOMAIN}_{entry_id}_boost"
    _ss_storage._DISK[key] = _ss_json.dumps(
        {"dhw": {"until": (_ss_dt.now() + _ss_td(hours=5)).isoformat()}})
    coord = _ss_coordinator(entry_id)
    _done, left = await _asyncio.wait(set(coord.tasks._kept), timeout=5)
    return len(left), _ss_json.loads(_ss_storage._DISK[key])["dhw"]["until"] < (
        _ss_dt.now() + _ss_td(hours=3)).isoformat()


_ss_rows = _asyncio.run(_ss_all())
R.check(
    "every store saver waits for the startup read before it builds its document (D1-s2-71, #5143)",
    all(ok for _n, ok, _w, _g in _ss_rows),
    f"clobbered (name, seeded, after): {[(n, w, g) for n, ok, w, g in _ss_rows if not ok]}",
)
_ss_ended = _asyncio.run(_ss_stuck())
R.check(
    "a startup read that never ends still lets the unload end, and its store keeps the document (#5143)",
    _ss_ended == (True, True),
    f"(waiting save ended, stored flag) = {_ss_ended}",
)
_ss_saved_back = _asyncio.run(_ss_long_boost())
R.check(
    "the session restore saves a boost held to its window back without waiting for itself (#5143)",
    _ss_saved_back == (0, True),
    f"(tasks left, stored end held) = {_ss_saved_back}",
)


# -- R13-MESSAGE-PATH (ADR-R13-011): one table of what the owner is told, and the cold alarm ----------------------
R.section("R13-MESSAGE-PATH: the message table, what is told once, and the cold alarm")
import asyncio as _mp_aio  # noqa: E402
import contextlib as _mp_ctx  # noqa: E402
import types as _mp_types  # noqa: E402
from datetime import datetime as _MpDt, timedelta as _MpTd, timezone as _mp_tz  # noqa: E402
from unittest import mock as _mp_mock  # noqa: E402
from dataclasses import replace as _mp_replace  # noqa: E402

import homeassistant.helpers.storage as _mp_storage  # noqa: E402
from homeassistant.core import CoreState as _MpState, Event as _MpEvent  # noqa: E402
from homeassistant.util import dt as _mp_clock  # noqa: E402
from heatpump_optimizer import cold_watch as _mp_cw, issues as _mp_is, messages as _mp_me, notifier as _mp_no  # noqa: E402
from heatpump_optimizer import pump_schedule as _mp_ps, quiet_windows as _mp_qw, rooms as _mp_rooms, services as _mp_svc  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _MpConfig  # noqa: E402
from heatpump_optimizer import log_latch as _log_latch  # noqa: E402

_MP_PKG = _fl_pathlib.Path(_mp_no.__file__).parent
_MP_DOCS = {p.stem: _fl_json.loads(p.read_text("utf-8")) for p in sorted((_MP_PKG / "translations").glob("*.json"))}
_MP_T0 = _MpDt(2027, 1, 11, 12, 0, tzinfo=_mp_tz.utc)  # a Monday
_MP_H = _MpTd(hours=1)

# The table.
_mp_keys = sorted(_MP_DOCS["en"]["issues"])
_mp_ids = [*_mp_keys, *(prefix for prefix, _detect in _mp_no._DETECTORS)]
R.check(
    "every notice text and every detector's id has a row, and every row a text, a detector or a log line",
    [k for k in _mp_ids if _mp_me.row_of(k) is _mp_me.UNLISTED] == []
    and [k for k, row in _mp_me.MESSAGES.items() if not row.line and not any(i.startswith(k) for i in _mp_ids)] == [],
    f"{[k for k in _mp_ids if _mp_me.row_of(k) is _mp_me.UNLISTED]}",
)
R.check(
    "a log row has its line and no text in Repairs; no other row has a line",
    all(bool(row.line) == (row.urgency == "log") for row in _mp_me.MESSAGES.values())
    and [k for k in _mp_keys if _mp_me.row_of(k).urgency == "log"] == [],
    f"{[k for k in _mp_keys if _mp_me.row_of(k).urgency == 'log']}",
)
R.check(
    "act now is heat or hot water failing now, and nothing else",
    sorted({k for k in _mp_ids if _mp_me.row_of(k).urgency == "act_now"}) == [
        "dhw_disinfection_switch_lost", "house_cold", "pump_fault_hold", "pump_mode_cooling_cool", "pump_mode_cooling_cooldhw",
        "pump_mode_cooling_kept_cool", "pump_mode_cooling_kept_cooldhw"],
    f"{sorted({k for k in _mp_ids if _mp_me.row_of(k).urgency == 'act_now'})}",
)
R.check("an id of another version's is in a group no switch sends",
        _mp_me.row_of("gone_since_v9") is _mp_me.UNLISTED and _mp_me.UNLISTED.group not in {r.group for r in _mp_me.MESSAGES.values()})
_mp_bare = [k for k in _mp_ids if _mp_me.row_of(k).urgency != "log"]
_mp_silenced = {(a, b) for a in _mp_bare for b in _mp_bare
                if a != b and not any(b in message for message in _mp_me.due({a: "up", b: "up"}, {a: "up"}))}
R.check(
    "over every ordered pair of ids, a standing notice silences another only where its words say the same",
    _mp_silenced == {("house_cold", "plan_below_comfort_floor"), ("house_cold", "comfort"), ("plan_below_comfort_floor", "comfort")},
    f"{len(_mp_bare)} ids: {sorted(_mp_silenced)}",
)
_mp_four = {"input_stale:a": "stale", "price_x": "up", "house_cold": "up", "input_stale:b": "stale", "pump_fault_hold": "up"}
R.check(
    "trouble first: each act-now a message of its own, what else is new one message a group; nothing twice",
    _mp_me.due(_mp_four, {}) == [["house_cold"], ["pump_fault_hold"], ["input_stale:a", "input_stale:b"], ["price_x"]]
    and _mp_me.due(_mp_four, _mp_four) == [] and _mp_me.due(_mp_four, _mp_four | {"price_x": "other"}) == [["price_x"]]
    and _mp_me.due(_mp_four, _mp_four, {"house_cold"}) == [["house_cold"]] and _mp_me.due({"solve_shortened": "up"}, {}) == [],
    f"{_mp_me.due(_mp_four, {})}",
)
_mp_groups = sorted({r.group for r in _mp_me.MESSAGES.values()})
_mp_second = {g: [k for k in _mp_bare if _mp_me.row_of(k).group == g and _mp_me.row_of(k).urgency == "look"][:2] for g in _mp_groups}
R.check("in each group with two kinds, a second notice beside a first is told",
        all(_mp_me.due(dict.fromkeys(two, "up"), {two[0]: "up"}) == [[two[1]]] for g, two in _mp_second.items()
            if len(two) == 2 and two[1] not in _mp_me.EXPLAINS.get(two[0], ())),
        f"{_mp_second}")

# The rule of the cold alarm.


def _mp_run(rows, start=_mp_cw.Cold()):
    """The hours at which the alarm came and went over ``rows`` of (hour, room, floor, heat allowed)."""
    cold, seen = start, []
    for hour, room, floor, *allowed in rows:
        was, cold = cold, _mp_cw.step(cold, _MP_T0 + hour * _MP_H, room, floor, *allowed)
        if was.standing != cold.standing:
            seen.append((round(hour, 2), cold.standing))
    return seen, cold


def _mp_flat(hours, room, floor=20.0, step=0.5, start=0.0, allowed=True):
    return [(start + i * step, room, floor, allowed) for i in range(int(hours / step) + 1)]


R.check(
    "a room over 2 K under the floor for over 4 h raises the alarm; exactly 2 K, or 4 h, does not",
    _mp_run(_mp_flat(6, 17.9))[0] == [(4.5, True)] and _mp_run(_mp_flat(24, 18.0))[0] == [] and _mp_run(_mp_flat(4, 15.0))[0] == [],
    f"{_mp_run(_mp_flat(6, 17.9))[0]} {_mp_run(_mp_flat(24, 18.0))[0]}",
)
_mp_rise = [(i / 2, 15.0 + 0.03 * i, 20.0) for i in range(40)]
R.check("a room that gains 0.2 K in the 4 h raises none; one that gains less does",
        _mp_run(_mp_rise)[0] == [] and _mp_run([(i / 2, 15.0 + 0.01 * i, 20.0) for i in range(40)])[0] == [(4.5, True)],
        f"{_mp_run(_mp_rise)[0]}")
R.check("it ends within 0.5 K of the floor, not before, and the last of it is what the watch keeps",
        _mp_run(_mp_flat(5, 15.0) + [(6, 19.4, 20.0), (7, 19.5, 20.0)])[0] == [(4.5, True), (7, False)])
R.check(
    "an Off window sets the clock back; mode off ends all of it",
    _mp_run(_mp_flat(4, 15.0) + [(4.25, 15.0, 20.0, False)] + _mp_flat(4, 15.0, start=4.5))[0] == []
    and _mp_run(_mp_flat(5, 15.0) + [(5.5, 15.0, None)])[1] == _mp_cw.Cold(),
)
R.check(
    "a plan's value or a silent sensor starts nothing and ends nothing; two bad readings 4.5 h apart raise none, 2.9 h apart are one spell",
    _mp_run(_mp_flat(12, None))[0] == [] and _mp_run(_mp_flat(5, 15.0) + _mp_flat(40, None, start=5.5))[0] == [(4.5, True)]
    and _mp_run([(0, 12.0, 20.0), (4.5, 12.0, 20.0)])[0] == [] and _mp_run([(0, 12.0, 20.0), (2.9, 12.0, 20.0), (5.8, 12.0, 20.0)])[0] == [(5.8, True)],
)
_mp_back = [(0, 15.0, 15.0), (1, 15.0, 21.0)] + [(1 + i, 15.0 + 0.04 * i, 21.0) for i in range(1, 110)]
R.check("a floor raised from 15 to 21 raises none while the room is on its way; a constant one of 21 does",
        _mp_run(_mp_back)[0] == [] and _mp_run([(h, room, 21.0) for h, room, _f in _mp_back])[0] == [(5, True)],
        f"{_mp_run(_mp_back)[0]}")
_mp_dead = [(h, 16.0, 16.0) for h in range(72)] + [(72 + h, 16.0, 19.0) for h in range(140)]
_mp_slow = [(h, 16.0, 16.0) for h in range(72)] + [(72 + h, 16.0 + 0.2 * (h // 35), 21.0) for h in range(140)]
with _mp_mock.patch.object(_mp_cw, "STALLED", _MpTd(days=30)):
    _mp_dead_was = _mp_run(_mp_dead)[0]
R.check(
    "a pump that died on a holiday date is found a day and a half after the floor rose again, not five; a room that gains 0.2 K in "
    "each 35 h keeps the older floor for its five days",
    _mp_run(_mp_dead)[0] == [(72 + 36 + 5, True)] and _mp_dead_was == [(71 + 120 + 1 + 5, True)]
    and _mp_run(_mp_slow)[0][0][0] > 190,
    f"{_mp_run(_mp_dead)[0]} without the rule {_mp_dead_was}, slow {_mp_run(_mp_slow)[0]}",
)
_mp_mold = [_mp_run([(h / 4, 21.0, 15.0 + 0.9 * (h % 40) / 40) for h in range(400)], _mp_cw.Cold())[1]]
R.check("a floor that follows the outdoor reading is kept in half-degree steps, rounded down",
        [c for _, c in _mp_mold[0].floors] in ([15.0], [15.5]) and _mp_cw.step(_mp_cw.Cold(), _MP_T0, 17.0, 19.74).floors == ((_MP_T0, 19.5),),
        f"{_mp_mold[0].floors}")
_mp_ahead = _mp_cw.Cold(((_MP_T0 + 9000 * _MP_H, 12.0), (_MP_T0, 20.0)), ((_MP_T0 + 9000 * _MP_H, 15.0),), _MP_T0 + 9000 * _MP_H, False, (_MP_T0 + 9000 * _MP_H, 30.0))
R.check("a stamp ahead of a corrected clock has no age: the alarm comes as on a fresh start",
        _mp_run(_mp_flat(6, 9.0), _mp_ahead)[0] == [(4.5, True)], f"{_mp_run(_mp_flat(6, 9.0), _mp_ahead)[0]}")


def _mp_restarted(rows):
    """``rows`` with the state stored and read back before each of them, where the watch says it is worth keeping."""
    cold, disk, seen = _mp_cw.Cold(), None, []
    for hour, room, floor, *allowed in rows:
        now = _MP_T0 + hour * _MP_H
        cold = _mp_cw.load(disk, now) if disk else cold
        was, cold = cold, _mp_cw.step(cold, now, room, floor, *allowed)
        if _mp_cw.worth_keeping(was, cold):
            disk = _fl_json.loads(_fl_json.dumps(_mp_cw.dump(cold)))
        if was.standing != cold.standing:
            seen.append((round(hour, 2), cold.standing))
    return seen


R.check("a restart before every cycle moves what the alarm does by no more than a cycle",
        all([(up, abs(a - b) <= 1.0) for (a, up), (b, _) in zip(_mp_restarted(rows), _mp_run(rows)[0], strict=True)]
            == [(up, True) for _, up in _mp_run(rows)[0]] for rows in (_mp_flat(6, 17.9), _mp_dead, _mp_slow, _mp_back, _mp_flat(5, 15.0) + _mp_flat(6, 20.0, start=6))))
R.check("readings 3 h apart are one spell, more are not; a room that has gained exactly 0.2 K in the 4 h is rising; "
        "one exactly 0.5 K under the floor is back",
        _mp_run([(h * 3.0, 12.0, 20.0) for h in range(4)])[0] == [(6.0, True)] and _mp_run([(h * 3.01, 12.0, 20.0) for h in range(6)])[0] == []
        and _mp_run([(i, 15.0 + 0.05 * i, 20.0) for i in range(12)])[0] == []
        and [_mp_cw.step(_mp_cw.Cold(((_MP_T0, 15.0),)), _MP_T0 + _MP_H, room, 20.0).floors[0][1] for room in (19.5, 19.4)] == [20.0, 15.0],
        f"{_mp_run([(i, 15.0 + 0.05 * i, 20.0) for i in range(12)])[0]}")
R.check("a stored state that is no state is a fresh start",
        all(_mp_cw.load(raw, _MP_T0) == _mp_cw.Cold() for raw in (None, {}, [], {"floors": [["x", 1]]}, {
            **_mp_cw.dump(_mp_run(_mp_flat(5, 15.0))[1]), "since": "yesterday"}, {
            **_mp_cw.dump(_mp_run(_mp_flat(5, 15.0))[1]), "readings": [["2027-01-01T00:00:00+00:00", None]]})))

# Off windows that leave no room for the rule.


def _mp_off(every, length):
    return ",".join(f"{h:02d}:00-{h + length:02d}:00" for h in range(0, 24, every))


R.check(
    "the weekday with the shortest longest stretch without an Off window; none at all counts on from the week before",
    [_mp_qw.longest_open_h(s) for s in (None, "22:00-06:00", _mp_off(6, 2), _mp_off(4, 1))] == [192.0, 16.0, 4.0, 3.0],
    f"{[_mp_qw.longest_open_h(s) for s in (None, '', '22:00-06:00', _mp_off(6, 2), _mp_off(4, 1))]}",
)
_mp_gap = lambda **c: _mp_no.cold_gap(_MpConfig.from_mapping({"indoor_temp_entity": "sensor.i", **c}))  # noqa: E731
_mp_list = {"indoor_temp_entity": None, "room_temperature_entities": ["sensor.a", "sensor.b"]}
R.check(
    "a house nothing measures, a room list over two floors, and windows with no stretch long enough are told they are not watched; no other is",
    [_mp_gap(), _mp_gap(indoor_temp_entity=None), _mp_gap(**_mp_list), _mp_gap(**_mp_list, two_zone_mode="on"),
     _mp_gap(quiet_off_windows="22:00-06:00"), _mp_gap(quiet_off_windows=_mp_off(6, 2)),
     _mp_gap(quiet_off_windows=_mp_off(8, 2), optimization_interval=60), _mp_gap(quiet_off_windows=_mp_off(8, 2), optimization_interval=120)]
    == [None, "cold_unwatched", None, "cold_unwatched", None, "cold_unwatched_windows", None, "cold_unwatched_windows"],
    f"{[_mp_gap(quiet_off_windows=_mp_off(8, 2), optimization_interval=i) for i in (60, 120)]}",
)
R.check("an Off window asks for no heat, a silent one does",
        [_mp_qw.off_now(c, _MP_T0) for c in ({"quiet_off_windows": "11:00-13:00"}, {"quiet_silent_windows": "11:00-13:00"}, {"quiet_off_windows": "13:00-14:00"}, {})]
        == [True, False, False, False])

# The floor beside the reading.
_mp_zone = lambda *rooms_, share=0.5: _mp_types.SimpleNamespace(rooms=rooms_, emitter_share=share)  # noqa: E731
_mp_params = _mp_types.SimpleNamespace(two_floors=False, zone_groups=(_mp_zone("a"), _mp_zone("b", "c")))
_mp_two = _mp_types.SimpleNamespace(two_floors=True, zone_groups=())
_mp_read = [_mp_rooms.RoomReading(e, t, None if t else "stale") for e, t in (("a", 21.0), ("b", 12.0), ("c", None), ("d", 18.0))]
R.check(
    "the indoor sensor stands in the first zone; a room list's mean is beside its read rooms' own floors; two floors or too few rooms give no reading",
    _mp_ps.measured_beside_floor(_mp_params, 16.5, (16.0, 20.0), _mp_read) == (16.5, 16.0)
    and _mp_ps.measured_beside_floor(_mp_params, None, (20.0, 11.0), _mp_read) == (17.0, 17.0)
    and _mp_ps.measured_beside_floor(_mp_two, None, (20.0,), _mp_read) == (None, 20.0)
    and _mp_ps.measured_beside_floor(_mp_params, None, (20.0, 11.0), _mp_read[:1] + _mp_read[2:3] * 2) == (None, 20.0),
    f"{_mp_ps.measured_beside_floor(_mp_params, None, (20.0, 11.0), _mp_read)}",
)


# No heat of the pump's reaches a zone without an emitter (live review of b5d3054f28, M2): a cold garage is no cold house.
_mp_garage = lambda *zones: _mp_types.SimpleNamespace(two_floors=False, zone_groups=zones)  # noqa: E731
_mp_cases = (
    _mp_ps.measured_beside_floor(_mp_garage(_mp_zone("a"), _mp_zone("b", share=0.0)), None, (19.0, 15.5), _mp_read[:2]),
    _mp_ps.measured_beside_floor(_mp_garage(_mp_zone("b", share=0.0), _mp_zone("a")), None, (15.5, 19.0), [*_mp_read[:2], _mp_read[3]]),
    _mp_ps.measured_beside_floor(_mp_garage(_mp_zone("b", share=0.0), _mp_zone("a")), 8.0, (15.5, 19.0), ()),
    _mp_ps.measured_beside_floor(_mp_garage(_mp_zone("b", share=0.0), _mp_zone("a")), 8.0, (15.5, 19.0), _mp_read[:2]),
)
R.check("a zone without an emitter is left out of the reading and its floor, the first zone too, whose sensor then tells nothing",
        _mp_cases == ((21.0, 19.0), (19.5, 19.0), (None, 19.0), (21.0, 19.0)), f"{_mp_cases}")
_mp_zoned = lambda first, second, **c: _mp_no.cold_gap(_mp_replace(  # noqa: E731
    _MpConfig.from_mapping({"indoor_temp_entity": "sensor.i"}), zone_groups=(_mp_zone("a", share=first), _mp_zone("b", share=second)), **c))
_mp_gaps = [_mp_zoned(0.5, 0.0), _mp_zoned(0.0, 0.5), _mp_zoned(0.0, 0.5, room_temperature_entities=("b",)),
            _mp_zoned(0.5, 0.0, indoor_temp_entity=None, room_temperature_entities=("b",))]
R.check("a house whose only thermometers stand in zones without an emitter is told that the cold is not watched",
        _mp_gaps == [None, "cold_unwatched", None, "cold_unwatched"], f"{_mp_gaps}")


# A home: the real set-up of the notifier over the fakes, a clock of its own, and the shipped texts.


class _MpCoord:
    def __init__(self, config):
        self.effective_config, self.listeners, self.data = _MpConfig.from_mapping(config), [], {}
        self.room, self.floor = 21.0, 20.0

    def async_add_listener(self, cb, context=None):
        self.listeners.append(cb)
        return lambda: self.listeners.remove(cb)

    def measured_beside_floor(self, now):
        return self.room, self.floor


class _MpHome:
    """One run of Home Assistant after another over one store and one registry; ``told`` are the ids of the messages fired."""

    def __init__(self, entry_id, language="en", **config):
        self.entry_id, self.language, self.now = entry_id, language, _MP_T0
        self.config = {"indoor_temp_entity": "sensor.indoor", **config}
        self.issues, self.ticks = [], 0.0

    async def start(self, state=_MpState.running, keep=False):
        """Set the entry up. A notice that is not persistent is gone from Repairs until its check raises it."""
        self.hass, self.entry = FakeHass(), FakeEntry(entry_id=self.entry_id)
        self.entry.title = "Home"
        self.hass.state, self.hass.config.language = state, self.language
        self.hass.issues = self.issues if keep else []
        self.coord, self.saves = _MpCoord(self.config), []
        self.entry.async_create_background_task = lambda hass, coro, name, eager_start=True: self.saves.append(coro)
        await _mp_no.async_setup_notifier(self.hass, self.entry, self.coord)
        await self.settle()
        return self

    async def settle(self):
        while self.saves:
            await self.saves.pop(0)

    async def cycle(self, hours=0.5, room="same", **data):
        """One coordinator update ``hours`` on."""
        self.now += hours * _MP_H
        self.ticks += hours * 3600.0
        _mp_clock.freeze(self.now)
        self.coord.room = self.coord.room if room == "same" else room
        self.coord.data = {"plan_stale": False, "input_problems": [], **data}
        before = len(self.hass.bus.fired)
        for cb in list(self.coord.listeners):
            cb()
        await self.settle()
        return self.told(before)

    def told(self, since=0):
        return [d["id"] for e, d in self.hass.bus.fired[since:] if e == _mp_no.EVENT_MESSAGE]

    def say(self, issue_id, up=True, heard=False, **more):
        """A check raises or clears a notice; ``heard``: the registry tells its listeners between two cycles."""
        _mp_is.set_issue(self.hass, issue_id, up, entry_id=self.entry_id, **more)
        for cb in () if not heard else self.hass.bus.listeners_for("repairs_issue_registry_updated"):
            cb(_MpEvent("repairs_issue_registry_updated", {"domain": "heatpump_optimizer", "issue_id": issue_id, "action": "create"}))

    async def ask(self, since=None, until=None, groups=None, reader=None):
        """The ids and the words ``get_messages`` answers, for a reader where one is named."""
        self.hass.config_entries = _mp_types.SimpleNamespace(async_entries=lambda d: [self.entry], async_get_entry=lambda e: self.entry)
        self.entry.runtime_data, self.entry.state = self.coord, _mp_svc.ConfigEntryState.LOADED
        data = {k: v for k, v in (("since", since or _MP_T0), ("until", until), ("groups", groups), ("reader", reader)) if v is not None}
        found = await _mp_svc.handle_get_messages(self.hass, _mp_types.SimpleNamespace(data=data))
        await self.settle()
        self.words = [m["message"] for m in found["messages"]]
        return [m["id"] for m in found["messages"]]

    async def timer(self):
        """The armed timers run out; their delays."""
        armed, self.hass.timers = list(getattr(self.hass, "timers", [])), []
        for _delay, action in armed:
            action(self.now)
        await self.settle()
        return [delay for delay, _action in armed]

    def up(self):
        return sorted(_mp_is.up_now(self.hass, self.entry_id))


_mp_asked = set()


class _MpTexts(dict):
    """The loaded texts, noting each one asked for."""

    def get(self, key, default=None):
        _mp_asked.add(key)
        return super().get(key, default)


def _mp_texts(hass, language, category, integration=None):
    texts = _MP_DOCS[language][category]
    return _MpTexts({f"component.heatpump_optimizer.{category}.{key}.{part}": text for key, parts in texts.items() for part, text in parts.items()})


@_mp_ctx.contextmanager
def _mp_world(steady=_MpTd(0)):
    """The shipped texts, and a run's own clock that follows the home's; ``steady`` for ``messages.STEADY``."""
    homes = []

    def made(*a, **k):
        homes.append(_MpHome(*a, **k))
        return homes[-1]
    clock = _mp_types.SimpleNamespace(monotonic=lambda: homes[-1].ticks if homes else 0.0)
    with _mp_mock.patch.object(_mp_no, "async_get_cached_translations", _mp_texts), _mp_mock.patch.object(_mp_no, "time", clock), \
            _mp_mock.patch.object(_mp_me, "STEADY", steady):
        _mp_clock.freeze(_MP_T0)
        try:
            yield made
        finally:
            _mp_clock.freeze(None)


async def _mp_lives():
    out = {}
    with _mp_world() as home:
        h = await home("mp_cold").start()
        out["cold"] = [await h.cycle(room=15.0) for _ in range(12)]
        out["cold_event"] = next(d for e, d in h.hass.bus.fired if e == _mp_no.EVENT_MESSAGE)
        out["cold_up"] = [(i, k["severity"]) for _d, i, k in h.hass.issues if "house_cold" in i]
        out["day"] = sum([await h.cycle(room=15.0) for _ in range(48 * 3)], [])
        h.say("plan_below_comfort_floor")
        out["explained"] = await h.cycle()
        out["ended"] = await h.cycle(room=19.8), h.up()

        h = await home("mp_silent").start()
        for _ in range(12):
            await h.cycle(room=15.0)
        out["silent"] = sum([await h.cycle(room=None) for _ in range(60)], []), h.up()
        await h.start()
        out["silent_restart"] = h.up(), sum([await h.cycle(room=None) for _ in range(20)], []), h.up()
        out["silent_back"] = await h.cycle(room=15.0), await h.cycle(room=15.0)
        out["off"] = await h.cycle(room=15.0, mode="off"), h.up()

        h = await home("mp_unread").start()
        out["unread"] = sum([await h.cycle(room=None) for _ in range(30)], []), h.up()

        h = await home("mp_late").start(_MpState.starting)
        h.say("price_feed_stale")
        early = [await h.cycle(room=15.0) for _ in range(12)], sorted(_mp_no._NOTIFIERS[h.entry]._outbox.told), await h.timer()
        h.hass.at_started.pop()(h.hass)
        out["late"] = early, await h.timer(), h.told()
        out["reload"] = [(await h.start(keep=True)).told(), await h.cycle(0.1, room=15.0)]
        h = await home("mp_stopped").start(_MpState.starting)
        h.say("price_feed_stale")
        await h.cycle()
        for undo in h.entry._on_unload:
            undo()
        out["unloaded"] = len(h.coord.listeners), h.hass.bus.listeners, getattr(h.hass, "at_started", []), getattr(h.hass, "timers", [])

        h = await home("mp_night").start()
        since, h.now = h.now, h.now + _MP_H
        h.say("price_feed_stale"), h.say("grid_fee_sign"), h.say("pump_fault_hold")
        await h.cycle(plan_stale=True, plan_age_minutes=95.0)
        h.say("grid_fee_sign", False)
        ask = h.ask
        out["morning"] = await ask(since=since), await ask(since=since, groups=["plan"]), await ask(since=h.now + _MP_H), await ask(since=since, groups=[]), await ask(since=since, until=h.now)
        out["ignored"] = h.up()
        h.hass.issues[:] = [(d, i, {**k, "dismissed_version": "12.0.0"}) for d, i, k in h.hass.issues]
        out["ignored"] = h.up(), await ask(since=since)

        for settle in (_mp_no.SETTLE_S, 0.0):
            with _mp_mock.patch.object(_mp_no, "SETTLE_S", settle):
                h = await home(f"mp_twice_{settle:g}").start()
                seen = []
                for _run in range(3):
                    runs = [await h.cycle(0.01)]
                    for hours, issue_id in ((0.2, "pump_fault_hold"), (0.5, "plan_below_comfort_floor"), (2.0, "price_feed_stale")):
                        await h.cycle(hours)
                        h.say(issue_id)
                        runs += [await h.cycle(0.01)]
                    seen.append(sum(runs, []))
                    await h.start()
                out["twice", settle] = seen
        h = await home("mp_mended").start()
        h.say("pump_fault_hold")
        await h.cycle()
        await h.start()
        out["mended"] = [await h.cycle(2.9), sorted(_mp_no._NOTIFIERS[h.entry]._outbox.told), await h.cycle(0.2), sorted(_mp_no._NOTIFIERS[h.entry]._outbox.told)]
        h.say("pump_fault_hold")
        out["again"] = await h.cycle()

        receipt = {"insight": {"monthly_report": {"month": "2026-12", "total_sek": 612.0}}, "currency": "SEK"}
        h = home("mp_old", indoor_temp_entity=None)
        _mp_storage._DISK["heatpump_optimizer_mp_old_notifier"] = _fl_json.dumps({"sent": {"receipt": "2026-12", "plan_stale": "stale"}})
        _mp_storage._VERSIONS["heatpump_optimizer_mp_old_notifier"] = 1
        h.issues = [("heatpump_optimizer", i, {"translation_key": None, "active": False}) for i in ("accuracy_drift", "pump_fault_hold_mp_old")]
        await h.start(keep=True)
        h.say("accuracy_drift", heard=True)
        out["updated"] = h.told(), await h.cycle(room=None, plan_stale=True, **receipt)
        h.say("pump_fault_hold"), h.say("price_feed_stale")
        out["updated"] = *out["updated"], await h.cycle(room=None), h.up()
        h = await home("mp_fresh", indoor_temp_entity=None).start()
        out["fresh"] = h.told(), await h.cycle(room=None, **receipt), await h.cycle(
            room=None, insight={"monthly_report": {"month": "2027-01", "total_sek": 700.0}}, currency="SEK")
        h = await home("mp_windows", quiet_off_windows=_mp_off(6, 2)).start()
        h.now = _MP_T0.replace(hour=0) - 0.5 * _MP_H
        out["windows"] = sum([await h.cycle(room=15.0) for _ in range(200)], []), h.up()
        h = await home("mp_airing", quiet_off_windows="13:00-14:00").start()
        out["window"] = [await h.cycle(room=15.0) for _ in range(14)]
    return out


async def _mp_nights():
    """Quiet hours from ``_MP_T0`` to ten hours on, told at their start, over restarts (live review of b5d3054f28, M1)."""
    out, end, stale = {}, _MP_T0 + 10 * _MP_H, [{"input": "x", "entity_id": "sensor.x", "problem": "stale", "age_minutes": 99.0}]
    gone = [{**stale[0], "problem": "unavailable", "age_minutes": None}]
    with _mp_world() as home:
        for name, off in (("floor", 9.5), ("over", 10.2)):  # restarted before the night ends; off over its end
            h = await home(f"mp_night_{name}").start()
            h.say("floor_return_silent")
            told = await h.cycle(0.5)
            await h.cycle(off - 0.5)
            await h.start()
            asked = [await h.cycle(0.5), await h.ask(until=end, reader="a")]
            h.say("floor_return_silent")
            out[name] = [told, *asked, await h.cycle(0.5), await h.cycle(0.5), await h.ask(until=end, reader="a")]
        h = await home("mp_night_input").start()
        told = await h.cycle(0.5, input_problems=stale)
        await h.start()
        after = [await h.cycle(4.0, input_problems=gone), await h.cycle(5.5, input_problems=gone)]
        out["input"] = [told, *after, await h.ask(until=end, reader="a"), h.words, await h.cycle(0.5), await h.cycle(0.5, input_problems=gone)]
        h = await home("mp_night_reader").start()
        h.say("price_feed_stale")
        await h.cycle(0.5)
        await h.cycle(9.5)
        first = [await h.ask(until=end, groups=["pump"], reader="pump"), await h.ask(until=end, reader="a")]
        await h.start()
        h.say("price_feed_stale")
        await h.cycle(0.1)
        out["reader"] = [*first, await h.ask(until=end, reader="a"), await h.ask(until=end, reader="b"), await h.ask(until=end), await h.ask(until=end)]
        h = await home("mp_night_plain").start()
        h.say("price_feed_stale")
        await h.cycle(0.5)
        await h.start()
        plain = await h.ask(until=end)
        h.say("price_feed_stale")
        out["plain"] = [plain, await h.cycle(0.5)]
    return out


async def _mp_steady():
    """The shipped wait: what flickers, what stands, what is urgent, and what is owed."""
    out, stale = {}, [{"input": "x", "entity_id": "sensor.x", "problem": "stale", "age_minutes": 99.0}]
    with _mp_world(_mp_me.STEADY) as home:
        h = await home("mp_flap").start()
        seen = []
        for _ in range(6):  # every other cycle's read fails
            h.say("price_feed_stale")
            seen += await h.cycle(0.5)
            h.say("price_feed_stale", False)
            seen += await h.cycle(0.5)
        out["flap"] = seen
        h.say("pump_fault_hold", heard=True)
        burst = h.told()
        h.say("price_feed_stale"), h.say("price_x")
        out["stands"] = [burst, *[await h.cycle(0.5, input_problems=stale) for _ in range(4)]]
        h = await home("mp_owed").start()
        h.say("price_feed_stale")
        for _ in range(3):
            await h.cycle(0.5)
        await h.start()
        await h.ask(reader="a")
        h.say("price_feed_stale")
        out["owed"] = await h.cycle(0.1)
    return out


async def _mp_edges():
    """What the lives above leave open: an end inside the run, an event that comes back, the stored count, the boundaries."""
    out = {}
    with _mp_world() as home:
        h = await home("mp_back").start()
        h.say("price_feed_stale")
        stale = [{"input": "x", "entity_id": "sensor.x", "problem": "stale", "age_minutes": 99.0}]
        seen = [await h.cycle(0.1, input_problems=stale)]
        h.say("price_feed_stale", False)
        seen += [await h.cycle(0.1), await h.cycle(0.1, input_problems=stale)]
        h.say("price_feed_stale")
        out["back"] = [*seen, await h.cycle(0.1, input_problems=stale)]
        h = await home("mp_count").start()
        for _ in range(10):
            await h.cycle(room=15.0)
        kept = _mp_no._NOTIFIERS[h.entry]._outbox.told
        counts = [kept["house_cold"].times]
        await h.cycle(1.0, room=15.0)
        out["count"] = [*counts, kept["house_cold"].times]
        h = await home("mp_half").start()
        for _ in range(7):
            await h.cycle(room=15.0)
        await h.start()
        out["half"] = [await h.cycle(room=15.0) for _ in range(3)]
        asked = []
        with _mp_mock.patch.object(_mp_no, "async_get_translations", _mp_mock.AsyncMock(side_effect=lambda *a: asked.append(a[1:]))):
            h = await home("mp_loads", "sv", two_zone_mode="on").start()
        out["loads"] = asked, [delay for delay, _action in getattr(h.hass, "timers", [])], log_rows(h.hass, "lower_floor_modelled"), h.up()
        h = await home("mp_lower", two_zone_mode="on", lower_floor_temp_entity="sensor.l").start()
        out["lower"] = log_rows(h.hass, "lower_floor_modelled")
    box = _mp_no.Outbox({"price_x": _mp_no.Told("up", _MP_T0)})
    out["held"] = [box.held_back(since, until, None) for since, until in (
        (_MP_T0, _MP_T0 + _MP_H), (_MP_T0 + _mp_second_, _MP_T0 + _MP_H), (_MP_T0 - _MP_H, _MP_T0), (_MP_T0 - _MP_H, _MP_T0 + _mp_second_))]
    box.sync({}, _MP_T0, _mp_no.SETTLE_S - 1.0, ())
    still = list(box.told)
    box.sync({}, _MP_T0, _mp_no.SETTLE_S, ())
    out["settle"] = still, list(box.told)
    return out


_mp_second_ = _MpTd(seconds=1)
_mp = _mp_aio.run(_mp_lives())
_mp_night = _mp_aio.run(_mp_nights())
R.check(
    "a message quiet hours held back is not lost to a restart: what the morning's reader asks for before its check has found it "
    "again is told when it is found, once",
    _mp_night["floor"] == _mp_night["over"] == [["floor_return_silent"], [], [], ["floor_return_silent"], [], []], f"{_mp_night}")
R.check("a stale sensor that reads unavailable after the restart is the same trouble, in words of its own; alone it is not told",
        _mp_night["input"] == [["input_stale:x"], [], [], ["input_stale:x"], ["sensor.x gives no reading."], [], []], f"{_mp_night['input']}")
R.check("each reader gets a message once, over a restart too; who names no reader gets it every time and takes nothing",
        _mp_night["reader"] == [[], ["price_feed_stale"], [], ["price_feed_stale"], ["price_feed_stale"], ["price_feed_stale"]]
        and _mp_night["plain"] == [[], []], f"{_mp_night['reader']} {_mp_night['plain']}")
_mp_wait = _mp_aio.run(_mp_steady())
R.check("a read that fails every other cycle is no message (live review of b5d3054f28, M3)", _mp_wait["flap"] == [], f"{_mp_wait['flap']}")
R.check("what only asks for a look is told once it has stood an hour, what is new then one message a group; the urgent at once",
        _mp_wait["stands"] == [["pump_fault_hold"], [], [], ["price_feed_stale", "input_stale:x"], []], f"{_mp_wait['stands']}")
R.check("one owed to a reader has stood already", _mp_wait["owed"] == ["price_feed_stale"], f"{_mp_wait['owed']}")
_mp_edge = _mp_aio.run(_mp_edges())
R.check("a notice and an event that end inside the run are told again when they come back",
        _mp_edge["back"] == [["input_stale:x", "price_feed_stale"][::-1], [], ["input_stale:x"], ["price_feed_stale"]], f"{_mp_edge['back']}")
R.check("the store counts the tellings, which set the next wait; a cold spell's clock goes on over a restart",
        _mp_edge["count"] == [1, 2] and _mp_edge["half"] == [[], [], ["house_cold"]], f"{_mp_edge['count']} {_mp_edge['half']}")
R.check("the set-up loads the two kinds of text in the owner's language and arms no timer where Home Assistant runs",
        _mp_edge["loads"][0] == [("sv", "issues", {"heatpump_optimizer"}), ("sv", "exceptions", {"heatpump_optimizer"})]
        and _mp_edge["loads"][1] == [], f"{_mp_edge['loads']}")
R.check("a lower floor without a thermometer is one line in the log, no repair; with one, none",
        _mp_edge["loads"][2:] == (["lower_floor_modelled:mp_loads"], []) and _mp_edge["lower"] == [], f"{_mp_edge['loads'][2:]} {_mp_edge['lower']}")
R.check("the action's span takes its first instant and not its last; what is not found again ends at 3 h, not before",
        _mp_edge["held"] == [["price_x"], [], [], ["price_x"]] and _mp_edge["settle"] == (["price_x"], []), f"{_mp_edge['held']} {_mp_edge['settle']}")
_mp_logged = FakeHass()
_mp_is.set_issue(_mp_logged, "solve_worker_fallback", True, placeholders={"cause": "OSError: no fork"}, entry_id="e")
_mp_lines = [log_rows(_mp_logged, "solve_"), list(_log_latch._HELD_CONDITIONS[_mp_logged].values()), getattr(_mp_logged, "issues", [])]
_mp_is.clear_issue(_mp_logged, "solve_worker_fallback", "e")
R.check("a log row is a line with its cause while it lasts, never a repair, and its end is the end of the line",
        _mp_lines[0] == ["solve_worker_fallback:e"] and "(OSError: no fork)" in _mp_lines[1][0] and not _mp_lines[2] and log_rows(_mp_logged, "solve_") == [],
        f"{_mp_lines}")
_mp_sums = {saving: _mp_no._receipt_told({"month": "m", "total_sek": 1.0, "currency": "SEK", "saving_sek": saving, "saving_pct": None,
                                          "saving_includes_wood": False, "saving_below_meter_floor": False})[0][0] for saving in (0.0, 0.4, -0.4)}
R.check("a month that came out even, or a little better, was no dearer",
        _mp_sums == {0.0: "message_receipt_saving", 0.4: "message_receipt_saving", -0.4: "message_receipt_dearer"}, f"{_mp_sums}")
R.check(
    "a cold house is told once, as an error in Repairs, 4 h after the first cold reading, with the reading in its words",
    _mp["cold"] == [[]] * 9 + [["house_cold"]] + [[], ["house_cold"]] and _mp["cold_up"] == [("house_cold_mp_cold", "error")]
    and _mp["cold_event"] == {
        "entry_id": "mp_cold", "id": "house_cold", "urgency": "act_now", "group": "house", "title": "Home",
        "message": "The house is too cold: 15.0 °C", "url": "/config/repairs", "button": "Open Repairs"},
    f"{_mp['cold']} {_mp['cold_up']} {_mp['cold_event']}",
)
R.check(
    "a house that stays cold is told again after an hour, then twice a day: 3 in its first day, 8 in the 78 h",
    _mp["day"] == ["house_cold"] * 6 and _mp_me.again_after("house_cold", 1) == _MP_H and _mp_me.again_after("house_cold", 2)
    == _mp_me.again_after("house_cold", 9) == 12 * _MP_H and _mp_me.again_after("pump_fault_hold", 1) is None,
    f"{_mp['day']}",
)
R.check("the plan's cold is not told beside the measured one; it is once that has ended and it still stands",
        _mp["explained"] == [] and _mp["ended"] == (["plan_below_comfort_floor"], ["plan_below_comfort_floor"]), f"{_mp['explained']} {_mp['ended']}")
R.check(
    "a silent sensor neither ends the alarm nor repeats it, over a restart too, where Repairs shows it from the set-up on; "
    "read again, it is the same one; mode off ends it",
    _mp["silent"] == (["house_cold"] * _mp["silent"][0].count("house_cold"), ["house_cold"]) and len(_mp["silent"][0]) <= 1
    and _mp["silent_restart"] == (["house_cold"], [], ["house_cold"]) and _mp["silent_back"] == (["house_cold"], [])
    and _mp["off"] == ([], []),
    f"{_mp['silent']} {_mp['silent_restart']} {_mp['silent_back']} {_mp['off']}",
)
R.check("a cycle whose reading did not come raises none", _mp["unread"] == ([], []), f"{_mp['unread']}")
R.check(
    "before Home Assistant has started nothing is fired and nothing marked told; 60 s after it, both are; a reload repeats nothing",
    _mp["late"] == (([[]] * 12, [], []), [60.0], ["house_cold", "price_feed_stale"]) and _mp["reload"] == [[], []],
    f"{_mp['late']} {_mp['reload']}",
)
R.check("an unload drops the listeners, the wait for the start and the timer",
        _mp["unloaded"] == (0, [], [], []) , f"{_mp['unloaded']}")
R.check(
    "the morning's answer has what quiet hours held back and still stands, by group, and neither the urgent nor the ended",
    _mp["morning"] == (["price_feed_stale", "plan_stale"], ["plan_stale"], [], [], []) and _mp["ignored"] == ([], ["plan_stale"]),
    f"{_mp['morning']} {_mp['ignored']}",
)
_mp_three = ["pump_fault_hold", "plan_below_comfort_floor", "price_feed_stale"]
R.check(
    "two restarts repeat nothing that each check finds again in its own time; null control, without the 3 h to settle they do",
    _mp["twice", _mp_no.SETTLE_S] == [_mp_three, [], []] and _mp["twice", 0.0] == [_mp_three] * 3, f"{_mp['twice', _mp_no.SETTLE_S]} {_mp['twice', 0.0]}",
)
R.check("what a restart does not find again in 3 h has ended, and is told when it comes back",
        _mp["mended"] == [[], ["pump_fault_hold"], [], []] and _mp["again"] == ["pump_fault_hold"], f"{_mp['mended']} {_mp['again']}")
R.check(
    "a home that updates is told nothing that stood, not its last receipt, nor that nobody watches the cold; what begins after is told",
    _mp["updated"] == ([], [], ["price_feed_stale"], ["accuracy_drift", "cold_unwatched", "price_feed_stale", "pump_fault_hold"]), f"{_mp['updated']}",
)
R.check("a fresh install hears that the cold is not watched and not of a month before it, and the next month's receipt",
        _mp["fresh"] == (["cold_unwatched"], [], ["receipt"]), f"{_mp['fresh']}")
R.check("Off windows of 2 h in 6 raise the notice that nobody watches, and never the alarm; one window only delays it",
        _mp["windows"] == ([], ["cold_unwatched"]) and _mp["window"].index(["house_cold"]) == 12, f"{_mp['windows']} {_mp['window']}")

# The texts, in every language: short, filled, and there.


async def _mp_said(language):
    """Every event's message, and the titles of the new notices, in ``language``."""
    receipt = lambda **m: {"insight": {"monthly_report": {"month": "2026-12", "total_sek": 612.4}}, "currency": "SEK",  # noqa: E731
                           "savings_months": [{"month": "2026-12", **m}]}
    base = {"insight": {}}
    cases = {
        "saving": receipt(savings_sek=148.0, savings_pct=19.4), "dearer": receipt(savings_sek=-20.0), "cost": receipt(),
        "wood": receipt(savings_sek=148.0, saving_wood_cost="estimated"), "meter": receipt(below_meter_floor=True),
        "unpriced": {**receipt(saving_wood_cost="not_counted"), "wood_fuel": {"show_whatif": True}},
        "stale": {"input_problems": [{"input": "x", "entity_id": "sensor.hall", "problem": "stale", "age_minutes": 190.4}]},
        "ahead": {"input_problems": [{"input": "x", "entity_id": "sensor.gone", "problem": "stale", "age_minutes": None}]},
        "plan": {"plan_stale": True, "plan_age_minutes": 95.2},
        "manual": {"manual_plan": {"expires_at": "x", "released_space": [{"step": 1}, {"step": 2}], "released_dhw": [{"step": 1}]}},
        "comfort": {"min_temperature": 19.0, "horizon": {"t": ["2027-01-12T05:30:00+00:00"], "room": [18.26], "space_reason": [""]}},
    }
    out = {}
    with _mp_world() as home:
        for name, data in cases.items():
            h = await home(f"mp_say_{language}_{name}", language).start()
            h.hass.states = FakeHass({"sensor.hall": FakeState("20", attributes={"friendly_name": "Hall"})}).states
            await h.cycle(**{**base, **data, "insight": {}})
            await h.cycle(**{**base, **data})
            out[name] = [d["message"] for e, d in h.hass.bus.fired if e == _mp_no.EVENT_MESSAGE]
    return out


_mp_words = {lang: _mp_aio.run(_mp_said(lang)) for lang in _MP_DOCS}
R.check("every event's message in English",
        _mp_words["en"] == {
            "saving": ["The heat pump's costs in 2026-12: 612 SEK, 148 SEK (19 %) less than with a plain thermostat."],
            "dearer": ["The heat pump's costs in 2026-12: 612 SEK, 20 SEK more than with a plain thermostat."],
            "cost": ["The heat pump's costs in 2026-12: 612 SEK."],
            "wood": ["The heat pump's costs in 2026-12: 612 SEK, 148 SEK less than with a plain thermostat. The saving subtracts an estimated firewood cost."],
            "meter": ["The heat pump's costs in 2026-12: 612 SEK. No saving is stated for a month whose baseline used under half the energy the meter recorded: "
                      "a baseline that low is a fault, not a saving."],
            "unpriced": ["The heat pump's costs in 2026-12: 612 SEK. The saving includes heat from wood. Firewood's cost is not counted: its price or the "
                         "sensors that estimate it are missing."],
            "stale": ["Hall has sent nothing new for 190 minutes."], "ahead": ["sensor.gone reports a time that is ahead of the clock."],
            "plan": ["The heating plan is 95 minutes old, and no new one has been made."],
            "manual": ["Safety rules have released part of your manual heating plan. Steps released: 2.\n"
                       "Safety rules have released part of your manual hot water plan. Steps released: 1."],
            "comfort": ["The plan expects the house to fall to 18.3 °C at 05:30, below your minimum of 19.0 °C."]},
        f"{_mp_words['en']}")
_mp_open = {lang: [m for said in cases.values() for m in said if "{" in m or "message_" in m or not m] for lang, cases in _mp_words.items()}
R.check("in each language every message has its words and leaves no placeholder open, and no two languages share one",
        not any(_mp_open.values()) and all(len({_mp_words[lang][case][0] for lang in _MP_DOCS}) == len(_MP_DOCS) for case in _mp_words["en"]),
        f"{_mp_open}")
_mp_ours = {f"component.heatpump_optimizer.exceptions.{k}.message" for k in _MP_DOCS["en"]["exceptions"] if k.startswith("message_")}
R.check("every sentence of the texts is one the notifier asks for, and every one it asks for is there",
        _mp_ours == {k for k in _mp_asked if ".exceptions." in k}, f"{sorted(_mp_ours ^ {k for k in _mp_asked if '.exceptions.' in k})}")
_mp_titles = {(lang, k): doc["issues"][k]["title"] for lang, doc in _MP_DOCS.items() for k in doc["issues"]}
R.check("a notice's title is short enough to be a phone message",
        max(map(len, _mp_titles.values())) <= 110, f"{max(_mp_titles.items(), key=lambda t: len(t[1]))}")

sys.exit(R.close("FEATURE CHECKS (surface)"))

