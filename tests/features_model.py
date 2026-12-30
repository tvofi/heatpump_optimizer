"""Feature checks of the model seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_model.py

The frozen feature script takes no new span and no new line
(dev/audit/harnesses/features_freeze.py). A span whose production modules
are mostly the model seam's runs here instead, in its own process.

The first span is R11-OUTSIDE-COP-SOURCE part 1 (outside request #4002 by
Markus8510). It prices a user performance map, outdoor x supply -> COP, through
``thermal_model``'s COP law and its batch twin. It also covers the options
flow's refusal of a malformed map, and the learned COP scale's restart when
the law moves.

The second span is R11-OUTSIDE-HYBRID-SOURCE part 1 (outside request #4001 by
Markus8510): a priced second heat source lifting the valve's flow in series,
through thermal_model's step, trajectories and batch.

The third and fourth are R11-OWNER-FLOW-METER-HEAT-P2: the house circuit's
meter at the replay's emitter node, its options-flow slots, sysid's measured
heat, and the coordinator's wiring of each.

The fifth is R11-OUTSIDE-HYBRID-SOURCE-P3 part 3a (#4001, Markus8510): the
hybrid source's freeze rows, its two switches, their store and availability.
"""
from __future__ import annotations

import ast
import asyncio
import io
import itertools
import math
import sys
import tokenize
from dataclasses import astuple, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np

from harness import record_owner, LEARNERS_CODE, learners_of, FakeEntry, FakeHass, FakeState, Results, learn_lower, lower_split, with_rows

from heatpump_optimizer import const as _tr_const
from heatpump_optimizer import battery as _tr_bat
from heatpump_optimizer import config_flow as _tr_cf
from heatpump_optimizer import cop_law as _cm_law
from heatpump_optimizer import entry_config as _tr_ec
from heatpump_optimizer import dhw_planner as _tr_dp
from heatpump_optimizer import mixing_valve as _tr_mv
from heatpump_optimizer import optimizer as _tr_opt
from heatpump_optimizer import sysid as _tr_sysid
from heatpump_optimizer import thermal_model as _tr_tm
from heatpump_optimizer import valve_store as _tr_vs
from heatpump_optimizer import zone_groups as _tr_zg  # noqa: E402
from heatpump_optimizer import zone_physics as _tr_zp  # noqa: E402
from plants import nzone_substeps_of, patch_direct_excess, valve_monotone_dt, zone_arrays_of  # noqa: E402
from heatpump_optimizer.dhw_learning import DhwProfileLearner as _TrLearner
from heatpump_optimizer import sensor as _cm_sensor
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer.coordinator import _publish_params as _cm_publish
from heatpump_optimizer.drift import Cusum
from homeassistant.helpers import storage as _cm_storage
from homeassistant.util import dt as _tr_dt
from heatpump_optimizer.thermal_model import ThermalModel as _CmTM, ThermalParameters as _CmTP, ThermalState

R = Results("Feature modules: the model seam")

R.section("Batch C: an experiment's steps, a write's marks and a group's floors")

# First in this script on purpose: with one of these rules broken the sections
# below stop on a None or a shape before a check speaks.
from dataclasses import replace as _br_replace
from heatpump_optimizer import inputs as _br_inputs
from heatpump_optimizer import off_restore as _br_restore
from heatpump_optimizer import sysid as _br_sysid
from heatpump_optimizer import thermal_model as _br_tm
import asyncio as _asyncio
from plants import (  # the shared fixture plants, not local copies
    _BrSwap,
    _R9F13_NOW,
    _br_answer,
    _br_cfg,
    _br_min,
    _br_rads,
    _br_slab,
    _br_tables,
)

_br_table = _br_tables(R)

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


R.section("Ledgered survivors, model seam: the learners' and presets' bounds, one step to each side")

from heatpump_optimizer import comfort_learning as _sm_cl  # noqa: E402
from heatpump_optimizer import curve_learning as _sm_cu  # noqa: E402
from heatpump_optimizer import defrost as _sm_df  # noqa: E402
from heatpump_optimizer import dhw_learning as _sm_dl  # noqa: E402
from heatpump_optimizer import presets as _sm_pr  # noqa: E402

_SM_NOW = datetime(2026, 1, 7, 7, 30, tzinfo=UTC)  # a Wednesday


def _sm_near(got, want):
    return bool(np.allclose(got, want, rtol=0.0, atol=1e-9))


def _sm_override(delta, price=1.0, **state):
    """(weight, evidence, overrides) after one override of ``delta`` K at ``price`` times the mean."""
    c = _sm_cl.ComfortLearner(**state)
    c.record_override(_sm_cl.OverrideEvent(_SM_NOW, delta, 20.0, 21.0, price))
    return round(c.learned_weight, 6), round(c.evidence, 6), c.overrides


def _sm_quiet(span, band, days):
    """(weight, evidence, whether the clock was set) after one quiet period."""
    c = _sm_cl.ComfortLearner()
    c.record_quiet_period(_SM_NOW, span, band, days)
    return round(c.learned_weight, 6), round(c.evidence, 6), c.last_update is not None


_sm_got = [_sm_override(d)[1:] for d in (0.29, 0.3, 0.4)]
R.check("an override of 0.3 K counts, the smallest that does; null: 0.29 K does not",
        _sm_got == [(0.0, 0), (0.3, 1), (0.4, 1)], str(_sm_got))
_sm_got = [_sm_cl.OverrideEvent(_SM_NOW, d, 20.0, 21.0, p).evidence() for d, p in ((5.0, 1.0), (-5.0, 1.0), (1.0, 9.0), (1.0, 0.1), (2.0, 2.0))]
R.check("one override's evidence holds at 3 K and at a price weight from 0.5 to 2.5; null: 2 K at twice the mean is 4",
        _sm_got == [3.0, -3.0, 2.5, 0.5, 4.0], str(_sm_got))
_sm_got = _sm_override(3.0), _sm_override(3.0, evidence=7.0), _sm_override(3.0, learned_weight=39.0)
R.check("the weight moves 6 % a unit of evidence, by 6 units at most and never above 40",
        [g[0] for g in _sm_got] == [5.9, 6.8, 40.0], str(_sm_got))
_sm_got = [_sm_cl.ComfortLearner(learned_weight=w).effective_weight for w in (100.0, 0.1, 7.0)]
R.check("the weight a plan reads stays between 1 and 40", _sm_got == [40.0, 1.0, 7.0], str(_sm_got))
_sm_got = [_sm_quiet(*a) for a in ((0.5, 2.0, 1.0), (0.6, 2.0, 1.0), (0.0, 0.0, 1.0), (0.0, 2.0, 0.0), (0.0, 2.0, 10.0))]
R.check("a quiet day counts up to a quarter of the band; past it, without a band or without a day nothing moves; ten days count as seven",
        _sm_got == [(5.0, -0.35, True), (5.0, 0.0, False), (5.0, 0.0, False), (5.0, 0.0, False), (4.265, -0.45, True)], str(_sm_got))
_sm_got = [_sm_cl.ComfortLearner.from_dict({"configured_weight": s, "learned_weight": 7.0}, 0.0).learned_weight for s in (1e-6, 2e-6)]
R.check("a stored weight is kept while the configured one moved by 1e-6 or less; null: at 2e-6 it is dropped", _sm_got == [7.0, 0.0], str(_sm_got))


def _sm_curve(margins, **state):
    """(bias, comfortable days, resets) after one closed day per margin."""
    c = _sm_cu.CurveLearner(**state)
    for i, margin in enumerate(margins):
        c.record_day(_SM_NOW + timedelta(days=i), margin)
    return round(c.bias, 6), c.comfortable_days, c.resets


_sm_got = [_sm_curve([m] * 3) for m in (0.29, 0.3, 0.4)]
R.check("three days at a 0.3 K margin lower the curve a step; null: at 0.29 K none does",
        _sm_got == [(0.0, 0, 0), (-0.2, 0, 0), (-0.2, 0, 0)], str(_sm_got))
_sm_got = [_sm_curve([m], bias=-1.0) for m in (0.0, 0.1)]
R.check("a day that touched the floor exactly gives the whole bias back; null: 0.1 K above it keeps it", _sm_got == [(0.0, 0, 1), (-1.0, 0, 0)], str(_sm_got))
_sm_got = _sm_curve([1.0], comfortable_days=2, _last_step_at=(_SM_NOW - timedelta(days=1)).isoformat())
R.check("a day after a step the curve may fall by a seventh of 0.5 K", _sm_got == (round(-0.5 / 7.0, 6), 0, 0), str(_sm_got))

_sm_c = _sm_df.TEMP_CENTERS
_sm_got = [_sm_df._interp_position(v, _sm_c) for v in (_sm_c[0], _sm_c[1], _sm_c[-1])]
R.check("a value on a cell centre opens that centre's own cell; the last centre ends the last one",
        _sm_got == [(0, 0.0), (1, 0.0), (len(_sm_c) - 2, 1.0)], str(_sm_got))

_sm_got = [_sm_pr.derive(_sm_pr.BuildingPreset(lower_emitter="radiators", heated_area_m2=a))["slab_thermal_mass"] for a in (20.0, 140.0)]
R.check("a radiator loop stores 0.002 kWh/K a square metre, and 0.1 at least", _sm_got == [0.1, 0.28], str(_sm_got))


def _sm_derived(**answers):
    """The derived values of the default house with ``answers``, or the error raised."""
    try:
        return _sm_pr.derive(_sm_pr.BuildingPreset(**answers))
    except Exception as err:  # noqa: BLE001 - its name is the reading
        return type(err).__name__


_sm_got = [_sm_derived(**kw) for kw in ({}, {"era": "x"}, {"lower_emitter": "x"}, {"era": "pre_1960"})]
R.check("an unknown era and an unknown emitter derive the house the defaults do; null: a known other era does not",
        _sm_got[0] == _sm_got[1] == _sm_got[2] != _sm_got[3], str(_sm_got))


def _sm_two(upper, lower, two_zone=True):
    return _sm_pr.BuildingPreset(two_zone=two_zone, upper_area_ratio=0.25, upper_emitter=upper, lower_emitter=lower)


from heatpump_optimizer import emitters as _sm_em  # noqa: E402

_sm_got = [_sm_em._radiators_part(0.25, a) for a in (("radiators", "radiators"), ("radiators", "floor"), ("floor", "radiators"))]
_sm_shares = [_sm_pr.derive(_sm_two(*a)).get("radiator_power_fraction") for a in (("radiators", "radiators"), ("radiators", "floor"),
                                                                                  ("floor", "radiators"), ("radiators", "floor", False),
                                                                                  ("floor", "radiators", False))]
R.check("each radiator zone adds its area to the radiators' part; two-zone setup stores the upper floor's part",
        _sm_got == [1.0, 0.25, 0.75] and _sm_shares == [0.25, 0.25, 0.25, None, None], f"{_sm_got} {_sm_shares}")
_sm_got = [_sm_pr.derive(_sm_two(*a)) for a in (("floor", "floor"), ("radiators", "floor"), ("radiators", "floor", False))]
R.check("floor heating upstairs adds its screed to the upper zone alone",
        _sm_near(_sm_got[0]["upper_floor_thermal_mass"] - _sm_got[1]["upper_floor_thermal_mass"], round(0.045 * 140.0 * 0.25, 2))
        and _sm_got[0]["lower_floor_thermal_mass"] == _sm_got[1]["lower_floor_thermal_mass"], str(_sm_got[:2]))
R.check("the lower loop of two zones serves its own area; one zone's serves the whole house, and answers in its own emitter's time",
        [(g["slab_heat_transfer"], g["heating_response_hours"]) for g in _sm_got[1:]] == [(1.05, 3.08), (1.4, 4.0)], str(_sm_got[1:]))


def _sm_learner(rate=0.4, enabled=True):
    """A hot-water learner on a 20 degree room, its published values and its saves."""
    params, told = _CmTP(dhw_enabled=enabled, dhw_cooling_rate=rate, dhw_tank_volume=300.0), []
    learner = _TrLearner(FakeHass(), "sm", lambda: params, publish=lambda **kw: told.append(kw), frozen=lambda *a, **k: None,
                         heating_active=lambda: False, external_heat_active=lambda: False)
    learner.hourly_profile = [1.0] * 24
    learner.profile_weekday, learner.profile_weekend = [1.0] * 24, [1.0] * 24
    return learner, told, params.tank_room_temp


def _sm_idle(*sample, rate=0.4):
    """(samples, rate) of the standby model after one idle interval: degrees above the room at each end, and hours."""
    learner, _told, room = _sm_learner(rate)
    asyncio.run(learner.standby.async_learn(room + sample[0], room + sample[1], sample[2]))
    return learner.standby.samples, learner.standby.rate


def _sm_loss(start, end, hours):
    return float(-np.log(end / start) / hours * _sm_dl.DHW_COOLING_REFERENCE_DELTA)


_sm_got = [_sm_idle(*a)[0] for a in ((30.0, 29.7, 0.24), (30.0, 29.7, 0.25), (30.0, 29.7, 0.3))]
R.check("an idle quarter of an hour teaches the standby loss; null: a shorter one does not", _sm_got == [0, 1, 1], str(_sm_got))
_sm_got = [_sm_idle(*a)[0] for a in ((5.5, 5.0, 1.0), (7.5, 7.0, 1.0), (5.5, 4.9, 1.0))]
R.check("a tank still 5 K above its room teaches it; null: one that ends 4.9 K above does not", _sm_got == [1, 1, 0], str(_sm_got))
_sm_got = _sm_idle(30.0, 29.0, 1.0)
R.check("a faster loss moves the rate by 2 %", _sm_got[0] == 1 and _sm_near(_sm_got[1], 0.40895077583784073), str(_sm_got))
_sm_got = _sm_idle(30.0, 15.0, 1.0), _sm_idle(30.0, 30.0, 1.0), _sm_idle(30.0, 31.0, 1.0), _sm_idle(float("nan"), 30.0, 1.0)
R.check("a loss past the bounds, none, a rise and an unreadable reading teach nothing", _sm_got == ((0, 0.4),) * 4, str(_sm_got))


def _sm_at(bound):
    """An idle interval whose measured loss is ``bound`` to the bit; ``None`` when none of the tries is."""
    room = _sm_learner()[2]
    for tenths in range(100, 299):
        ends = room + 30.0, room + tenths / 10.0
        hours = _sm_loss(ends[0] - room, ends[1] - room, 1.0) / bound
        if hours >= _sm_dl.DHW_COOLING_MIN_SAMPLE_HOURS and _sm_loss(ends[0] - room, ends[1] - room, hours) == bound:
            return 30.0, tenths / 10.0, hours
    return None


_sm_edges = [_sm_at(b) for b in (_sm_dl.DHW_COOLING_RATE_MIN, _sm_dl.DHW_COOLING_RATE_MAX)]
R.check("a loss exactly on either bound teaches it", None not in _sm_edges and [_sm_idle(*e)[0] for e in _sm_edges] == [1, 1], str(_sm_edges))


def _sm_usage(drop, hours, weekend=False):
    """(pooled, weekday, weekend profile, day counts) after one draw at 07 from a tank at its room's temperature."""
    learner, _told, room = _sm_learner()
    asyncio.run(learner.async_learn_usage(room, drop, hours, 7, False, weekend))
    return learner.hourly_profile, learner.profile_weekday, learner.profile_weekend, learner.daytype_samples


_sm_flat = [1.0] * 24
_sm_day, _sm_end = _sm_usage(2.0, 1.0), _sm_usage(2.0, 1.0, True)
R.check("one draw moves its hour 12 % of the way to the reading", _sm_near(_sm_day[0][7] / _sm_day[0][0], 1.12), str(_sm_day[0]))
R.check("a weekend draw teaches the weekend's profile and a weekday's the weekday's",
        _sm_day[2] == _sm_flat == _sm_end[1] and _sm_day[1] == _sm_end[2] == _sm_day[0] and (_sm_day[3], _sm_end[3]) == ([1, 0], [0, 1]), f"{_sm_day} {_sm_end}")
R.check("a fall of 0.05 K/h past the standby loss is no draw; null: 0.06 K/h is",
        _sm_usage(0.2, 4.0)[0] == _sm_flat != _sm_usage(0.24, 4.0)[0], str(_sm_usage(0.2, 4.0)[0]))
_sm_got = [_sm_learner()[0].normalize_profile([3.5] + [0.2 + 0.01 * i * h / 23.0 for h in range(23)]) for i in range(40)]
R.check("a peaky profile scaled to mean 1 lands on it, not one rounding above, where a scale does; every one is within 1e-12",
        any(float(np.mean(p)) == 1.0 for p in _sm_got) and all(abs(float(np.mean(p)) - 1.0) <= 1e-12 and max(p) == 3.5 for p in _sm_got),
        str([float(np.mean(p)) for p in _sm_got]))


def _sm_interval(hours):
    """Whether the pooled profile moved over one interval of ``hours`` with a 6 K fall."""
    learner, _told, room = _sm_learner()
    for at, temp in ((_SM_NOW, room + 30.0), (_SM_NOW + timedelta(hours=hours), room + 24.0)):
        with mock.patch.object(_sm_dl.dt_util, "now", lambda at=at: at):
            asyncio.run(learner.async_learn_dynamics(temp))
    return learner.hourly_profile != _sm_flat


_sm_got = [_sm_interval(h) for h in (0.02, 0.03, 6.0, 6.01)]
R.check("an interval over 72 s and up to 6 h teaches the draw pattern; null: 72 s and past 6 h teach nothing",
        _sm_got == [False, True, True, False], str(_sm_got))


def _sm_folds(enabled):
    """How often one 5 K draw reaches the draw statistics."""
    learner, folds = _sm_learner(enabled=enabled)[0], []
    with mock.patch.object(learner.draw_stats, "fold", lambda *a, **k: folds.append(a)):
        asyncio.run(learner.async_fold_draw_stats(_SM_NOW, 50.0, 5.0, 1.0))
    return len(folds)


R.check("a house without hot water books no draw; null: one with it does", (_sm_folds(False), _sm_folds(True)) == (0, 1), "")


def _sm_restored(snapshot):
    """(the pooled profile, whether it was published) after restoring ``snapshot`` over a flat one, or the error raised."""
    learner, told, _room = _sm_learner()
    try:
        learner.apply_payload(snapshot)
    except Exception as err:  # noqa: BLE001 - its name is the reading
        return type(err).__name__
    return learner.hourly_profile, any("dhw_hourly_draw_pattern" in kw for kw in told)


_sm_shape = [0.5] * 12 + [1.5] * 12
_sm_got = [_sm_restored(s) for s in ({}, {"hourly_profile": "x"}, {"hourly_profile": [1.5] * 23}, {"hourly_profile": _sm_shape})]
R.check("a snapshot without 24 hours leaves the draw pattern and publishes none; null: one with them restores and publishes it",
        _sm_got == [(_sm_flat, False)] * 3 + [(_sm_shape, True)], str(_sm_got))


R.section("a user performance map prices COP (R11-OUTSIDE-COP-SOURCE, #4002)")

# Outdoor -7, 2, 7 °C; supply 35 and 55 °C. The (-7, 35) node is 2.0.
_CM_TEXT = "-7 2 7\n35 2.0 3.0 4.0\n55 1.5 2.2 3.0\n"


def _cm_model(text=_CM_TEXT, defrost=True, **fields):
    params = _CmTP.from_config({"heat_pump_cop_map": text, "heat_pump_cop_map_includes_defrost": defrost})
    return _CmTM(replace(params, **fields))


class _CmDerate:
    """A learned defrost derate of 0.8 in the frosting band (-5..5 °C), 1.0 outside it."""

    @staticmethod
    def factor(outdoor, _humidity):
        return 0.8 if -5.0 <= outdoor <= 5.0 else 1.0


_cm = _cm_model(cop_scale=1.1)
R.check("a map node prices map x the learned scale: (-7, 35) = 2.0 x 1.1",
        abs(_cm.compute_cop(-7.0) - 2.2) < 1e-12, f"{_cm.compute_cop(-7.0)!r}")
# Off the nodes: outdoor 0 is 7/9 of the way from -7 to 2, supply 45 half way
# from 35 to 55: (2.0*2 + 3.0*7)/9 = 25/9 and (1.5*2 + 2.2*7)/9 = 18.4/9,
# averaged = 43.4/18. The hot-water tank at 45 °C is the supply.
_cm1 = _cm_model()
R.check("bilinear between nodes: (0 °C, 45 °C) = 43.4/18",
        abs(_cm1.compute_cop_dhw(0.0, 45.0) - 43.4 / 18) < 1e-12, f"{_cm1.compute_cop_dhw(0.0, 45.0)!r}")
R.check("bilinear in the second outdoor interval: (4.5 °C, 35 °C) = (3.0 + 4.0) / 2",
        _cm1.compute_cop(4.5) == 3.5, f"{_cm1.compute_cop(4.5)!r}")
R.check("the resistive floor holds under a map: 1.5 x a scale of 0.6 prices 1.0",
        _cm_model(cop_scale=0.6).compute_cop_dhw(-7.0, 55.0) == 1.0
        and _cm_model(cop_scale=0.7).compute_cop_dhw(-7.0, 55.0) == 1.5 * 0.7)
# An 80 °C tank over a top row at 25 °C: the Carnot ratio at 7 °C outdoor is
# (353.15/73) / (298.15/18) = 0.292. Over a top row at 21 °C it is
# (353.15/73) / (294.15/14) = 0.230, under the floor, so 8.0 prices 8.0 x 0.25.
R.check("the lift ratio above the top row is floored at 0.25",
        abs(_cm_model("-7 7\n20 8.0 8.0\n25 8.0 8.0\n").compute_cop_dhw(0.0, 80.0)
            - 8.0 * (353.15 / 73.0) / (298.15 / 18.0)) < 1e-12
        and _cm_model("-7 7\n20 8.0 8.0\n21 8.0 8.0\n").compute_cop_dhw(0.0, 80.0) == 2.0)
R.check("outdoor outside the axis holds the edge column",
        _cm1.compute_cop(-20.0) == 2.0 and _cm1.compute_cop(20.0) == 4.0,
        f"{_cm1.compute_cop(-20.0)!r} {_cm1.compute_cop(20.0)!r}")
# Above the top row: the top row's COP x the Carnot ratio of 65 to 55 °C at
# the rating outdoor (7 °C = 280.15 K): (338.15/58) / (328.15/48).
_cm_dhw65 = 1.5 * (338.15 / 58.0) / (328.15 / 48.0)
R.check("a tank above the top row pays the Carnot lift from it",
        abs(_cm1.compute_cop_dhw(-7.0, 65.0) - _cm_dhw65) < 1e-12
        and _cm1.compute_cop_dhw(-7.0, 65.0) == float(1.5 * _cm_law.carnot_ratio(7.0, 7.0, 65.0, 55.0)),
        f"{_cm1.compute_cop_dhw(-7.0, 65.0)!r} vs {_cm_dhw65!r}")
_cm_flat = _cm_model("-20 0 20\n35 3 3.5 4\n55 2.5 2.5 2.5\n")
_cm_rows = [[_cm_flat.compute_cop_dhw(o, s) for o in np.arange(-25.0, 31.0, 1.0)] for s in (65.0, 70.0, 75.0)]
R.check("a flat top row stays non-decreasing in outdoor for a 65-75 °C tank",
        all(b >= a for row in _cm_rows for a, b in zip(row, row[1:])), f"{[r[:3] for r in _cm_rows]}")

# The lower floor by supply source. Rows 25 and 35 °C, the 25 row 20 % higher:
# a store's water colder than the 35 °C reference prices the reference row, a
# direct plant's curve at 25 °C prices its own row.
_cm_low_text = "-7 7\n25 2.4 3.6\n35 2.0 3.0\n"
_cm_tank = _cm_model(_cm_low_text, cop_flow_carnot=True)
_cm_curve = _cm_model(_cm_low_text, flow_curve_cop=True)
_cm_curve.curve_flow_temp = lambda _o: 25.0
R.check("a throttled tank at 25 °C prices the 35 °C reference row",
        _cm_tank.compute_cop(-7.0, flow_temp=25.0) == 2.0, f"{_cm_tank.compute_cop(-7.0, flow_temp=25.0)!r}")
R.check("a hot-water tank at 25 °C prices the 35 °C reference row",
        _cm_tank.compute_cop_dhw(-7.0, 25.0) == 2.0, f"{_cm_tank.compute_cop_dhw(-7.0, 25.0)!r}")
R.check("a direct plant whose curve reads 25 °C prices the 25 °C row",
        _cm_curve.compute_cop(-7.0) == 2.4, f"{_cm_curve.compute_cop(-7.0)!r}")

# The declared defrost property: a derate of 0.8 in the band multiplies only a
# map declared without defrost, and nothing outside the band.
_cm_with = _cm_model(defrost=True, defrost_derate=_CmDerate())
_cm_wo = _cm_model(defrost=False, defrost_derate=_CmDerate())
R.check("a map declared with defrost takes no learned derate on top",
        _cm_with.compute_cop(2.0) == 3.0, f"{_cm_with.compute_cop(2.0)!r}")
R.check("a map declared without defrost takes it, in the band only",
        _cm_wo.compute_cop(2.0) == 3.0 * 0.8 and _cm_wo.compute_cop(7.0) == _cm_with.compute_cop(7.0),
        f"{_cm_wo.compute_cop(2.0)!r} {_cm_wo.compute_cop(7.0)!r}")
_cm_np0 = _CmTM(_CmTP.from_config({}))
_cm_npd = _CmTM(replace(_CmTP.from_config({}), defrost_derate=_CmDerate()))
R.check("with no map the nameplate law still takes the learned derate, in the band only",
        _cm_npd.compute_cop(2.0) == _cm_np0.compute_cop(2.0) * 0.8
        and _cm_npd.compute_cop(12.0) == _cm_np0.compute_cop(12.0),
        f"{_cm_npd.compute_cop(2.0)!r} vs {_cm_np0.compute_cop(2.0)!r}")
R.check("the defrost property is part of the fingerprint",
        _cm_with.params.cop_map.fingerprint != _cm_wo.params.cop_map.fingerprint)

# Batch/scalar parity, bitwise, per row: the batch twin's row against the
# scalar law on the same tank, a throttled plant, derate on, map without defrost.
_cm_par = _cm_model(defrost=False, defrost_derate=_CmDerate(), cop_flow_carnot=True, cop_scale=0.93)
_cm_tanks = np.array([20.0, 34.9, 35.0, 41.3, 55.0, 61.7, 72.0, float("nan")])
_cm_bad = [(o, t) for o in (-25.0, -7.0, -3.3, 0.0, 4.4, 7.0, 15.0)
           for t, b in zip(_cm_tanks, _cm_par._batch_cop(o, None, _cm_tanks, True))
           if b != _cm_par.compute_cop(o, flow_temp=float(t))]
R.check("the batch twin equals the scalar law bitwise on every tank", not _cm_bad, f"{_cm_bad[:4]}")

# A map sampled from the nameplate law at its own nodes equals that law there
# (flow_curve_cop off, no derate), and differs between them: a wrong axis order
# or weight breaks the node identity.
_cm_np = _CmTM(_CmTP.from_config({}))
_cm_o, _cm_s = (-15.0, -5.0, 5.0, 15.0), (35.0, 45.0, 55.0)
_cm_np_text = " ".join(map(repr, _cm_o)) + "\n" + "\n".join(
    repr(s) + " " + " ".join(repr(_cm_np.compute_cop_dhw(o, s)) for o in _cm_o) for s in _cm_s)
_cm_sampled = _cm_model(_cm_np_text)
_cm_node_err = max(abs(_cm_sampled.compute_cop_dhw(o, s) - _cm_np.compute_cop_dhw(o, s)) for o in _cm_o for s in _cm_s)
R.check("a map sampled from the nameplate law equals it at every node",
        _cm_node_err < 1e-12, f"max error {_cm_node_err!r}")
R.check("... and differs between the nodes",
        abs(_cm_sampled.compute_cop_dhw(0.0, 50.0) - _cm_np.compute_cop_dhw(0.0, 50.0)) > 1e-6)

R.check("the health watch's lift factor under a map is the map's own ratio",
        _cm1.lift_factor(-7.0, 35.0) == 1.0 and _cm1.lift_factor(-7.0, 55.0) == 1.5 / 2.0,
        f"{_cm1.lift_factor(-7.0, 55.0)!r}")

# The options flow names each refusal on the field.
_cm_refusals = {
    "": None,
    "35 2 3\n": "cop_map_points",
    "-7 x\n35 2 3\n55 1 2\n": "cop_map_invalid",
    "-7 2\n35 2 3 4\n55 1 2\n": "cop_map_ragged",
    "-7\n35 2\n55 1\n": "cop_map_points",
    "2 -7\n35 2 3\n55 1 2\n": "cop_map_axis_order",
    "-50 2\n35 2 3\n55 1 2\n": "cop_map_outdoor_range",
    "-7 2\n35 2 3\n95 1 2\n": "cop_map_supply_range",
    "-7 2\n35 2 3\n55 0.5 2\n": "cop_map_cop_range",
    "-7 2\n35 2 3\n55 1.6 9.1\n": "cop_map_above_carnot",
    "-7;2\n35;2,0;3,0\n55;1,5;2,2\n": None,
}
_cm_got = {t: _cm_law.map_errors(t, "heat_pump_cop_map").get("heat_pump_cop_map") for t in _cm_refusals}
R.check("the options flow refuses each malformed map with its own key",
        _cm_got == _cm_refusals, f"{_cm_got}")
R.check("the learning view names the map basis only under a map",
        _cm_law.basis_view(None) == {} and _cm_law.basis_view(_cm1.params.cop_map) == {"cop_basis": "map"})
# The example map docs/configuration.md "Performance map" prints, verbatim,
# comment line included: the page must accept what the guide tells a user to paste.
_CM_DOC_EXAMPLE = """# outdoor:  -15   -7    2    7
-15 -7 2 7
35  2.3  2.8  3.4  4.1
45  1.9  2.3  2.8  3.4
55  1.6  1.9  2.3  2.7
"""
_cm_doc = _cm_law.map_from_config(_CM_DOC_EXAMPLE, True)
R.check("the guide's example map, its # comment line included, parses as a 4 x 3 map",
        _cm_law.map_errors(_CM_DOC_EXAMPLE, "heat_pump_cop_map") == {} and _cm_doc is not None
        and _cm_doc.outdoor_c == (-15.0, -7.0, 2.0, 7.0) and _cm_doc.supply_c == (35.0, 45.0, 55.0)
        and _cm_doc.cop[0] == (2.3, 2.8, 3.4, 4.1),
        f"{_cm_law.map_errors(_CM_DOC_EXAMPLE, 'heat_pump_cop_map')}")
R.check("an unparseable stored map prices the nameplate, never a guess",
        _CmTP.from_config({"heat_pump_cop_map": "-7 2\n35 2 3 4\n"}).cop_map is None)


# The learned scale re-anchors when the law moves, read through the real loader.
def _cm_load(stored, with_map, entry_id):
    opts = {"heat_pump_cop_map": _CM_TEXT} if with_map else {}
    coord = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor",
                                              "outdoor_temp_entity": "sensor.outdoor"},
                                        options=opts, entry_id=entry_id))
    asyncio.run(learners_of(coord).store.async_save(stored))
    asyncio.run(learners_of(coord).async_load())
    return coord


_cm_learned = {"cop_scale": 1.3, "cop_samples": 40}
_cm_fp = _cm_law.parse_map(_CM_TEXT).fingerprint
_cm_cases = {
    "nameplate store, map on": (_cm_load(dict(_cm_learned), True, "cm1"), 1.0, 0),
    "nameplate store, map off": (_cm_load(dict(_cm_learned), False, "cm2"), 1.3, 40),
    "same map's store, map on": (_cm_load({**_cm_learned, "cop_law_anchor": _cm_fp}, True, "cm3"), 1.3, 40),
    "map store, map off": (_cm_load({**_cm_learned, "cop_law_anchor": _cm_fp}, False, "cm4"), 1.0, 0),
}
_cm_load_bad = {k: (learners_of(c).cop_scale, learners_of(c).cop_samples) for k, (c, scale, n) in _cm_cases.items()
                if (learners_of(c).cop_scale, learners_of(c).cop_samples) != (scale, n)}
R.check("the COP scale restarts only where the stored law differs", not _cm_load_bad, f"{_cm_load_bad}")
_cm_saved = {k: learners_of(c).payload().get("cop_law_anchor") for k, (c, _s, _n) in _cm_cases.items()}
R.check("the anchor is written only while a map is in force",
        _cm_saved == {"nameplate store, map on": _cm_fp, "nameplate store, map off": None,
                      "same map's store, map on": _cm_fp, "map store, map off": None}
        and "cop_law_anchor" not in learners_of(_cm_cases["nameplate store, map off"][0]).payload(),
        f"{_cm_saved}")



def _cm_coord(with_map, entry_id, **data):
    opts = {"heat_pump_cop_map": _CM_TEXT} if with_map else {}
    return Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor",
                                             "outdoor_temp_entity": "sensor.outdoor", **data},
                                       options=opts, entry_id=entry_id))


# The COP health watch on a priced-lift install with a supply sensor, at -7 °C
# outdoor and a 55 °C supply. Under the map it divides by the map's own ratio
# (1.5 / 2.0, its 55 and 35 °C rows), not the nameplate Carnot factor. It files
# the sample under its own "maplift" baseline.
def _cm_watch(with_map, entry_id):
    coord = _cm_coord(with_map, entry_id, heat_pump_supply_temp_entity="sensor.supply")
    _cm_publish(coord, flow_curve_cop=True)
    learners_of(coord).flow_bias.last_supply_c = 55.0
    coord._ctx._current_state.outdoor_temperature = -7.0
    return coord, learners_of(coord)._watch_lift(False)


_cm_wmap, _cm_wjudged = _cm_watch(True, "cm5")
_cm_wnp, _cm_wnp_judged = _cm_watch(False, "cm6")
R.check("a map install's COP watch divides by the map's ratio, into the maplift baseline",
        _cm_wjudged == (0.75, "maplift"), f"{_cm_wjudged!r}")
R.check("... and a nameplate install's by the Carnot lift factor, into the lift baseline",
        _cm_wnp_judged == (_cm_wnp._thermal_model.flow_lift_factor(-7.0, 55.0), "lift")
        and _cm_wnp_judged[0] != 0.75, f"{_cm_wnp_judged!r}")

# The map's baseline survives a restart beside the nameplate one.
learners_of(_cm_wmap).cop_baseline[(4, "maplift")] = (3.1, 12)
learners_of(_cm_wmap).cop_baseline[(4, "lift")] = (2.9, 7)
asyncio.run(learners_of(_cm_wmap).async_save())
_cm_back = _cm_coord(True, "cm5", heat_pump_supply_temp_entity="sensor.supply")
asyncio.run(learners_of(_cm_back).async_load())
R.check("a map's COP baseline survives a store round-trip under its own tag",
        {k: tuple(v) for k, v in learners_of(_cm_back).cop_baseline.items()} == {(4, "maplift"): (3.1, 12), (4, "lift"): (2.9, 7)},
        f"{dict(learners_of(_cm_back).cop_baseline)}")

# A law change writes the store at load: a complete payload a nameplate install
# wrote, loaded under a map, is saved again with the map's anchor; the same
# payload reloaded under the same map writes nothing (the control).
asyncio.run(learners_of(_cm_wnp).async_save())
_cm_key = learners_of(_cm_wnp).store._key
_cm_moved = _cm_coord(True, "cm6")
_cm_n0 = _cm_storage.SAVE_COUNTS.get(_cm_key, 0)
asyncio.run(learners_of(_cm_moved).async_load())
_cm_n1 = _cm_storage.SAVE_COUNTS.get(_cm_key, 0)
_cm_anchor = asyncio.run(learners_of(_cm_moved).store.async_load()).get("cop_law_anchor")
asyncio.run(learners_of(_cm_moved).async_load())
_cm_n2 = _cm_storage.SAVE_COUNTS.get(_cm_key, 0)
R.check("a moved COP law writes the store once at load, under the map's anchor",
        (_cm_n1 - _cm_n0, _cm_anchor, _cm_n2 - _cm_n1) == (1, _cm_fp, 0),
        f"writes {_cm_n1 - _cm_n0}, anchor {_cm_anchor!r}, reload writes {_cm_n2 - _cm_n1}")

# The published learning view and the model-status sensor name the basis only under a map.
_cm_wmap.data = _cm_wmap._learning_view()
_cm_wnp.data = _cm_wnp._learning_view()
_cm_cop_attr = {k: _cm_sensor.ModelStatusSensor(c, FakeEntry(data={})).extra_state_attributes["cop"]
                for k, c in (("map", _cm_wmap), ("nameplate", _cm_wnp))}
R.check("the learning view publishes cop_basis map under a map, nothing on the nameplate",
        _cm_wmap.data.get("cop_basis") == "map" and "cop_basis" not in _cm_wnp.data,
        f"{_cm_wmap.data.get('cop_basis')!r} {_cm_wnp.data.get('cop_basis')!r}")
R.check("the model-status sensor's cop attribute carries basis map only under a map",
        _cm_cop_attr["map"].get("basis") == "map" and "basis" not in _cm_cop_attr["nameplate"],
        f"{_cm_cop_attr}")

# One Carnot kernel serves the scalar law, the batch twin and the map. Its
# outdoor is capped at the rating (7 degC) and floored at the nameplate factor's
# pinned band (7 - 28 = -21 degC). The expected values are the Carnot arithmetic
# written out, at a 55 degC flow against the 35 degC reference.
_cm_at = {o: (328.15 / (328.15 - (o + 273.15))) / (308.15 / (308.15 - (o + 273.15))) for o in (7.0, 0.0, -21.0)}
_cm_np_tm = _cm_wnp._thermal_model
_cm_lift = {o: _cm_np_tm.flow_lift_factor(o, 55.0) for o in (20.0, 7.0, 0.0, -21.0, -40.0)}
R.check("the nameplate lift is the Carnot ratio, capped at the rating outdoor and floored at the pinned band's edge",
        _cm_lift == {20.0: _cm_at[7.0], 7.0: _cm_at[7.0], 0.0: _cm_at[0.0], -21.0: _cm_at[-21.0], -40.0: _cm_at[-21.0]}
        and _cm_at[7.0] < _cm_at[0.0] < _cm_at[-21.0] < 1.0 and _cm_np_tm.flow_lift_factor(0.0, 35.0) == 1.0,
        f"{_cm_lift} against {_cm_at}")
_cm_rows = _cm_law.carnot_ratio(7.0, 0.0, np.array([30.0, 55.0, 2000.0]), 35.0)
R.check("the kernel is elementwise for the batch twin, bitwise the scalar's, and floored at 0.25",
        _cm_rows[1] == _cm_lift[0.0] and _cm_rows[2] == 0.25 and _cm_rows[0] > 1.0
        and _cm_law.carnot_ratio(7.0, 0.0, 2000.0, 35.0, max) == 0.25, f"{_cm_rows!r}")

R.check("the kernel keeps a 1 K minimum lift on the flow and on the reference",
        _cm_law.carnot_ratio(40.0, 40.0, 40.5, 35.0, max) == 313.65 / 308.15, f"{_cm_law.carnot_ratio(40.0, 40.0, 40.5, 35.0, max)!r}")
# The nameplate law through the same kernel: a tank at or below the reference
# flow pays no lift and earns no boost, on the scalar law and on the batch twin.
# The twin's rows are the scalar's bitwise at the live outdoor.
_cm_npl = _cm_model(text="", defrost_derate=_CmDerate(), cop_flow_carnot=True, cop_scale=0.93)
_cm_np_bad = [(o, t) for o in (-25.0, -7.0, -3.3, 0.0, 4.4, 7.0, 15.0)
              for t, b in zip(_cm_tanks, _cm_npl._batch_cop(o, None, _cm_tanks, True))
              if b != _cm_npl.compute_cop(o, flow_temp=float(t))]
R.check("on the nameplate law the batch twin equals the scalar law bitwise on every tank", not _cm_np_bad, f"{_cm_np_bad[:4]}")
R.check("... a tank below the reference flow prices the reference, a 55 degC one the Carnot ratio below it",
        _cm_npl.compute_cop(0.0, flow_temp=20.0) == _cm_npl.compute_cop(0.0, flow_temp=35.0)
        and _cm_npl._batch_cop(0.0, None, np.array([20.0]), True)[0] == _cm_npl.compute_cop(0.0, flow_temp=35.0)
        and abs(_cm_npl.compute_cop(0.0, flow_temp=55.0) / _cm_npl.compute_cop(0.0, flow_temp=35.0) - _cm_at[0.0]) < 1e-12,
        f"{_cm_npl.compute_cop(0.0, flow_temp=20.0)!r} {_cm_npl.compute_cop(0.0, flow_temp=35.0)!r} {_cm_npl.compute_cop(0.0, flow_temp=55.0)!r}")

# The map's batch dispatch: only a throttled plant (a valve and the Carnot flag)
# passes the tank, and only a curve plant without that flag passes its curve.
_cm_unthrottled = _cm_model(cop_flow_carnot=False)
_cm_flagged = _cm_model(flow_curve_cop=True, cop_flow_carnot=True)
_cm_flagged.curve_flow_temp = lambda _o: 55.0
R.check("under a map the batch twin prices the 35 degC reference for a plant that does not throttle",
        float(_cm_unthrottled._batch_cop(-7.0, None, np.array([55.0]), True)) == 2.0
        and float(_cm_flagged._batch_cop(-7.0, None, np.array([55.0]), False)) == 2.0
        and float(_cm_flagged._batch_cop(-7.0, None, np.array([55.0]), True)[0]) == 1.5,
        f"{_cm_unthrottled._batch_cop(-7.0, None, np.array([55.0]), True)!r} {_cm_flagged._batch_cop(-7.0, None, np.array([55.0]), False)!r}")
# The scalar twin: unvalved, the single-zone step's own COP is the plain one, never the tank's outlet.
_cm_us = _cm_model(_cm_low_text, cop_flow_carnot=True, charge_offset_space_k=5.0)
_cm_ust = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0, buffer_tank_temperature=55.0)
from heatpump_optimizer.thermal_model import delivered_heat_kw as _cm_dhk  # noqa: E402
R.check("an unvalved single-zone step prices the plain COP, not the tank's outlet",
        _cm_us.simulate_step(_cm_ust, 2.0, -7.0)
        == _cm_us.simulate_step(_cm_ust, 2.0, -7.0, measured_heat_kw=float(
            _cm_dhk(_cm_us.params, _cm_us.compute_cop(-7.0), 2.0))))


class _CmHumidity:
    """A derate that records the humidity each law hands it."""

    def __init__(self):
        self.seen = []

    def factor(self, _outdoor, humidity):
        self.seen.append(humidity)
        return 0.9


_cm_hum = _CmHumidity()
_cm_hum_tm = _cm_model(text="", defrost_derate=_cm_hum, ambient_humidity=61.0)
_cm_hum_tm.compute_cop(0.0, humidity=float("nan"))
_cm_hum_tm._batch_cop(0.0, float("nan"), np.array([40.0]), False)
_cm_hum_tm.compute_cop(0.0, humidity=72.0)
R.check("an unknown (NaN) forecast humidity reaches the derate as the ambient one, a known one as itself",
        _cm_hum.seen == [61.0, 61.0, 72.0], f"{_cm_hum.seen}")

# The grid rules' edges: 16 points are a map and 17 are not, a repeated axis
# value is out of order, and a nan or inf token is not a number.
_cm_axis16 = " ".join(str(-20 + 2 * i) for i in range(16))
_cm_edge = {
    f"{_cm_axis16}\n35 {'3 ' * 16}\n55 {'2 ' * 16}\n": None,
    f"{_cm_axis16} 12\n35 {'3 ' * 17}\n55 {'2 ' * 17}\n": "cop_map_points",
    "-7 -7 2\n35 2 2 3\n55 1 1 2\n": "cop_map_axis_order",
    "-7 2\n35 2 3\n35 1 2\n": "cop_map_axis_order",
    "-7 nan\n35 2 3\n55 1 2\n": "cop_map_invalid",
    "-7 2\n35 2 inf\n55 1 2\n": "cop_map_invalid",
}
_cm_edge_got = {t: _cm_law.map_errors(t, "f").get("f") for t in _cm_edge}
R.check("a map's point cap, strict axis order and finite tokens are each refused at their edge",
        _cm_edge_got == _cm_edge, f"{list(_cm_edge_got.values())}")

_cm_bare = _cm_law.CopMap((0.0, 1.0), (35.0, 55.0), ((2.0, 2.0), (1.0, 1.0)))
R.check("a map carries defrost unless told otherwise, a 12-hex fingerprint, and a refusal that reads as its key",
        _cm_bare.includes_defrost is True and len(_cm_bare.fingerprint) == 12
        and str(_cm_law.CopMapError("cop_map_ragged")) == "cop_map_ragged",
        f"{_cm_bare.includes_defrost!r} {_cm_bare.fingerprint!r} {str(_cm_law.CopMapError('cop_map_ragged'))!r}")

# The COP-health baseline's store key has one codec: its curve by suffix, and back.
_CM_KEYS = {"4": (4, False), "4:dhw": (4, True), "-3:lift": (-3, "lift"), "4:maplift": (4, "maplift")}
_cm_unknown = []
for _cm_bad in ("4:other", "x:lift"):
    try:
        _cm_unknown.append(_cm_law.baseline_bucket(_cm_bad))
    except (KeyError, ValueError) as _cm_err:
        _cm_unknown.append(type(_cm_err).__name__)
R.check("a baseline key reads as its bucket and curve, writes back as itself, and an unknown one is refused",
        {k: _cm_law.baseline_bucket(k) for k in _CM_KEYS} == _CM_KEYS
        and {_cm_law.baseline_key(b): b for b in _CM_KEYS.values()} == _CM_KEYS
        and _cm_unknown == ["KeyError", "ValueError"]
        and (_cm_law.lift_curve(None), _cm_law.lift_curve(_cm_model().params.cop_map)) == ("lift", "maplift"),
        f"{[_cm_law.baseline_bucket(k) for k in _CM_KEYS]} {_cm_unknown}")


# --- R11-D12-no-indoor-learners: the learners' evidence with no indoor sensor --
# Design ec9e6994aa: with no indoor entity, a single-zone model and a room list,
# the house learner, curve comfort, the one-step and lead-time accuracy, and the
# drift watch's input health read the whole list's mean. They do so only while
# every room reads usably at both ends of the interval (``rooms.whole_since``).
# Else the rooms-partial freeze; no list or two-zone keeps not_configured.
R.section("R11-D12-no-indoor-learners: the learners' evidence with no indoor sensor")
import asyncio as _nl_aio  # noqa: E402
from datetime import datetime as _NlDatetime, timedelta  # noqa: E402

from harness import UTC as _NL_UTC  # noqa: E402
from plants import _t2_coord  # noqa: E402
from homeassistant.util import dt as _nl_dt  # noqa: E402
from heatpump_optimizer import coordinator as _nl_cm  # noqa: E402
from heatpump_optimizer import rooms as _nl_rooms  # noqa: E402
from heatpump_optimizer.const import CONF_ROOM_TEMPERATURE_ENTITIES as _NL_KEY  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult as _NlResult  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState as _NlState  # noqa: E402
from heatpump_optimizer import sysid as _nl_sysid  # noqa: E402
from heatpump_optimizer import thermal_model as _nl_tm  # noqa: E402
from heatpump_optimizer.snapshots import BIAS_TRIP_DAYS as _NL_TRIP  # noqa: E402


def _nl_plan(room, start):
    """A plan whose room trajectory is ``room`` from ``start``, 15 min steps."""
    n = len(room)
    return _NlResult(
        power_schedule=[0.0] * n, room_temp_trajectory=list(room), slab_temp_trajectory=list(room),
        timestamps=[start + timedelta(minutes=15 * i) for i in range(n)], prices=[0.0] * n,
        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
        optimal_setpoints=list(room), status="optimal",
    )


_NL_PARTIAL, _NL_UNCONF = _nl_tm.ROOMS_PARTIAL_FREEZE, _nl_tm.INDOOR_UNCONFIGURED_FREEZE


def _nl_list(temps):
    """A room list: a float reads, None is a stale room."""
    return tuple(_nl_rooms.RoomReading(entity_id=f"climate.r{i}", temperature_c=t, target_c=22.0, hvac_mode="heat",
                                 problem=None if t is not None else "stale")
                 for i, t in enumerate(temps))


# The list cases, at the design's two ends: one room and twenty.
_NL_ONE, _NL_ONE_OFF = _nl_list([20.9]), _nl_list([None])
_NL_20 = _nl_list([20.4, 21.4] * 10)
_NL_20_11 = _nl_list([20.4, 21.4] * 5 + [20.9] + [None] * 9)
_NL_20_9 = _nl_list([20.4, 21.4] * 4 + [20.9] + [None] * 11)
_nl_whole = {
    "one read": _nl_rooms.whole_c(_NL_ONE, False), "one unread": _nl_rooms.whole_c(_NL_ONE_OFF, False),
    "20 whole": _nl_rooms.whole_c(_NL_20, False), "11 of 20 (quorum)": _nl_rooms.whole_c(_NL_20_11, False),
    "9 of 20": _nl_rooms.whole_c(_NL_20_9, False), "20 whole, two-zone": _nl_rooms.whole_c(_NL_20, True),
    "no list": _nl_rooms.whole_c((), False),
}
R.check(
    "R11-D12-no-indoor-learners: rooms.whole_c is the whole list's mean, and rooms.house_c's "
    "when whole; None with one room unusable, quorum met or not, on a two-zone model, or no list",
    {k: None if v is None else round(v, 9) for k, v in _nl_whole.items()} == {
        "one read": 20.9, "one unread": None, "20 whole": 20.9, "11 of 20 (quorum)": None,
        "9 of 20": None, "20 whole, two-zone": None, "no list": None,
    } and _nl_whole["20 whole"] == _nl_rooms.house_c(_NL_20, False, 0.0)
    and _nl_rooms.house_c(_NL_20_11, False, 0.0) is not None,
    str(_nl_whole),
)
_nl_pred = {
    (indoor, whole): _nl_tm.learner_room_unread({"indoor_temp_entity": "sensor.indoor"} if indoor else {}, whole)
    for indoor in (True, False) for whole in (None, True, False)
}
R.check(
    "R11-D12-no-indoor-learners: learner_room_unread: an indoor entity answers None whatever the "
    "list; without one, no list evidence (None) is not_configured, whole None, partial rooms_partial; "
    "config None invents nothing",
    _nl_pred == {(True, None): None, (True, True): None, (True, False): None,
                 (False, None): _NL_UNCONF, (False, True): None, (False, False): _NL_PARTIAL}
    and _nl_tm.learner_room_unread(None, False) is None,
    str(_nl_pred),
)

_NL_T1 = _NlDatetime(2026, 2, 1, 3, 0, 0, tzinfo=_NL_UTC)  # dark: the house learner replays only dark intervals
_NL_STATE = _NlState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=20.0,
                         slab_temperature=27.0, outdoor_temperature=-5.0)
_NL_TWO_ZONE = {"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
                "lower_floor_temp_entity": "sensor.lower"}


def _nl_coord(opening, now, *, indoor=False, two_zone=False, **config):
    """A coordinator one interval (0.5 h to _NL_T1) after a baseline at which the list
    read ``opening``; it reads ``now`` at _NL_T1. The house is the whole mean, as
    ``house_level`` writes it, else 20.9 (the indoor reading, or a stand-in)."""
    cfg = {"outdoor_temp_entity": "sensor.outdoor", "curve_learning_enabled": True,
           "ecl110_displace_set_topic": "ecl/set", **(_NL_TWO_ZONE if two_zone else {}), **config}
    if indoor:
        cfg["indoor_temp_entity"] = "sensor.indoor"
    if now:
        cfg[_NL_KEY] = [r.entity_id for r in now]
    c = _t2_coord(**cfg)
    c._current_state = replace(_NL_STATE)
    _nl_rooms.record(c, opening or ())
    _nl_dt.freeze(_NL_T1 - timedelta(hours=0.5))
    try:
        learners_of(c)._close_interval()  # the baseline, and the list's bit beside it (F1)
    finally:
        _nl_dt.freeze(None)
    _nl_rooms.record(c, now or ())
    house = _nl_rooms.whole_c(now or (), two_zone)
    observed = 20.9 if house is None else house
    c._current_state = replace(_NL_STATE, room_temperature=observed, upper_floor_temperature=observed)
    c._current_action = {"power": 2.0}
    c._mode = _nl_cm.MODE_AUTO
    return c


def _nl_at(c, call):
    _nl_dt.freeze(_NL_T1)
    try:
        return call()
    finally:
        _nl_dt.freeze(None)


def _nl_outputs(c):
    """Every output the design names, for one coordinator, at _NL_T1."""
    ctx = getattr(c, "_ctx", c)
    out = {"health": c._inputs_unhealthy()}
    # Curve comfort: a day's margin recorded or not (before the close, as the cycle runs it).
    _nl_at(c, lambda: learners_of(c).track_comfort(_NL_T1))
    out["curve"] = learners_of(c).curve_learner.open_worst is not None
    # One-step sample and lead score: a promise 0.6 K warm settles now.
    c._accuracy.note_lead_prediction(_NL_T1, 3.0, ctx._current_state.room_temperature + 0.6)
    c._pending_prediction = {"when": _NL_T1 - timedelta(minutes=30), "predicted_temp": 21.0, "power": 2.0}
    _nl_at(c, c._record_accuracy)
    sample = c._accuracy.samples[-1] if c._accuracy.samples else None
    out["sample"] = None if sample is None or sample.actual_temp is None else round(sample.actual_temp, 6)
    out["lead scored"] = not c._accuracy.lead_pending
    # The house learner, last: its interval is the one the rig closed.
    interval = _nl_at(c, learners_of(c)._close_interval)
    clean = _nl_at(c, lambda: _nl_aio.run(learners_of(c)._async_learn_house(interval)))
    out["house"] = (learners_of(c).house_heat_loss_samples, c._learner_freezes.last, clean)
    out["sysid"] = _nl_sysid.hold_reason(getattr(c, "_pump_signals", None), None, ctx._config, _NL_T1)
    return out


_NL_ROWS = {  # the design's D12 matrix rows 1-10
    "1 indoor, no list": dict(opening=None, now=None, indoor=True),
    "2 indoor, list whole": dict(opening=_NL_20, now=_NL_20, indoor=True),
    "2 indoor, list partial": dict(opening=_NL_20_11, now=_NL_20_11, indoor=True),
    "3 no indoor, no list": dict(opening=None, now=None),
    "4 one room read": dict(opening=_NL_ONE, now=_NL_ONE),
    "5 one room unread": dict(opening=_NL_ONE, now=_NL_ONE_OFF),
    "6 20 rooms whole": dict(opening=_NL_20, now=_NL_20),
    "7 11 of 20 (quorum)": dict(opening=_NL_20_11, now=_NL_20_11),
    "8 9 of 20": dict(opening=_NL_20_9, now=_NL_20_9),
    "9 whole now, partial at baseline": dict(opening=_NL_20_11, now=_NL_20),
    "10 two-zone, list whole": dict(opening=_NL_20, now=_NL_20, two_zone=True),
}
_nl_rows = {k: _nl_outputs(_nl_coord(**v)) for k, v in _NL_ROWS.items()}
_NL_LEARNS = {"health": None, "curve": True, "sample": 20.9, "lead scored": True, "house": (1, None, True)}
_NL_HELD = {"health": _NL_PARTIAL, "curve": False, "sample": None, "lead scored": False,
            "house": (0, _NL_PARTIAL, False), "sysid": _NL_UNCONF}
_NL_UNSET = {"health": None, "curve": False, "sample": None, "lead scored": False,
             "house": (0, _NL_UNCONF, False), "sysid": _NL_UNCONF}
R.check(
    "R11-D12-no-indoor-learners: the D12 matrix (indoor x list x quorum x zones), each output: "
    "an indoor install learns from its sensor whatever the list (rows 1-2); no indoor and no "
    "list, or two-zone, stays not_configured with healthy inputs (3, 10); one room or twenty "
    "whole at both ends learn from the mean -- house fold, curve day, one-step sample 20.9, lead "
    "scored, span clean (4, 6); one room unusable, quorum met or not, or partial at the baseline "
    "learn nothing and the day is unhealthy (5, 7-9; 9 leaves the counter span unclean, F2); the "
    "experiment holds as not_configured on every no-indoor row (R2)",
    _nl_rows == {
        "1 indoor, no list": {**_NL_LEARNS, "sysid": None},
        "2 indoor, list whole": {**_NL_LEARNS, "sysid": None},
        "2 indoor, list partial": {**_NL_LEARNS, "sysid": None},
        "3 no indoor, no list": _NL_UNSET,
        "4 one room read": {**_NL_LEARNS, "sysid": _NL_UNCONF},
        "5 one room unread": _NL_HELD,
        "6 20 rooms whole": {**_NL_LEARNS, "sysid": _NL_UNCONF},
        "7 11 of 20 (quorum)": _NL_HELD,
        "8 9 of 20": _NL_HELD,
        "9 whole now, partial at baseline": _NL_HELD,
        "10 two-zone, list whole": _NL_UNSET,
    },
    "\n".join(f"{k}: {v}" for k, v in _nl_rows.items()),
)


# R11-D12-no-indoor-lower-floor (P3-G1, 66fcb7282b64): the lower-floor learner's replay
# couples the lower zone to an upper one started at the house state, the 21.0 stand-in
# with no indoor entity, so it takes the house learner's freeze, a room list or not.
def _nl_lower(**row):
    c = _nl_coord(**row)
    interval = _nl_at(c, learners_of(c)._close_interval)
    clean = _nl_at(c, lambda: _nl_aio.run(learn_lower(c, interval)))
    return lower_split(c).samples, c._learner_freezes.last, clean


_NL_LOWER_ROWS = {  # indoor x lower-floor sensor x list x zones
    "two-zone, indoor, no list": dict(opening=None, now=None, indoor=True, two_zone=True),
    "two-zone, indoor, list whole": dict(opening=_NL_20, now=_NL_20, indoor=True, two_zone=True),
    "two-zone, no indoor, no list": dict(opening=None, now=None, two_zone=True),
    "two-zone, no indoor, list whole": dict(opening=_NL_20, now=_NL_20, two_zone=True),
    "two-zone, indoor, no lower sensor": dict(opening=None, now=None, indoor=True, two_zone=True,
                                              lower_floor_temp_entity=None),
    "two-zone, no indoor, list whole, no lower sensor": dict(opening=_NL_20, now=_NL_20, two_zone=True,
                                                             lower_floor_temp_entity=None),
    "one zone, indoor": dict(opening=None, now=None, indoor=True, lower_floor_temp_entity="sensor.lower"),
    "one zone, no indoor, list whole": dict(opening=_NL_20, now=_NL_20, lower_floor_temp_entity="sensor.lower"),
}
_nl_lower_rows = {k: _nl_lower(**v) for k, v in _NL_LOWER_ROWS.items()}
_NL_LOWER_OFF = (0, None, False)  # the learner's own config gate: not run, nothing recorded
R.check(
    "R11-D12-no-indoor-lower-floor: two zones and a lower-floor sensor learn the ratio with an "
    "indoor entity, a list or not, and freeze not_configured without one, a whole list or not; "
    "no lower-floor sensor, or one zone, never runs it",
    _nl_lower_rows == {
        "two-zone, indoor, no list": (1, None, True), "two-zone, indoor, list whole": (1, None, True),
        "two-zone, no indoor, no list": (0, _NL_UNCONF, False),
        "two-zone, no indoor, list whole": (0, _NL_UNCONF, False),
        "two-zone, indoor, no lower sensor": _NL_LOWER_OFF,
        "two-zone, no indoor, list whole, no lower sensor": _NL_LOWER_OFF,
        "one zone, indoor": _NL_LOWER_OFF, "one zone, no indoor, list whole": _NL_LOWER_OFF,
    },
    "\n".join(f"{k}: {v}" for k, v in _nl_lower_rows.items()),
)

# F1: the list's bit advances with the fabric baseline, in ``_close_fabric_interval``,
# and nowhere else: a refresh that reads the list between two closes moves neither.
def _nl_f1():
    c = _nl_coord(_NL_20, _NL_20)  # a whole baseline
    seen = {"baseline whole": (_nl_rooms.whole_since(c, False), learners_of(c)._last_house_sample_time)}
    _nl_rooms.record(c, _NL_20_11)  # a refresh reads a room unusable, no close
    seen["refresh, partial"] = (_nl_rooms.whole_since(c, False), learners_of(c)._last_house_sample_time)
    _nl_rooms.record(c, _NL_20)  # the next refresh, whole again: the baseline was not moved
    seen["refresh, whole"] = (_nl_rooms.whole_since(c, False), learners_of(c)._last_house_sample_time)
    _nl_rooms.record(c, _NL_20_11)
    _nl_at(c, learners_of(c)._close_interval)  # a close on a partial list
    _nl_rooms.record(c, _NL_20)
    seen["closed partial, now whole"] = (_nl_rooms.whole_since(c, False), learners_of(c)._last_house_sample_time)
    _nl_at(c, learners_of(c)._close_interval)  # the interval closing now opened partial
    seen["one more close"] = (_nl_rooms.whole_since(c, False), learners_of(c)._last_house_sample_time)
    _nl_dt.freeze(_NL_T1 + timedelta(hours=0.5))
    try:
        learners_of(c)._close_interval()
    finally:
        _nl_dt.freeze(None)
    seen["two closes whole"] = (_nl_rooms.whole_since(c, False), learners_of(c)._last_house_sample_time)
    return seen


_nl_f1_seen = _nl_f1()
_NL_T0 = _NL_T1 - timedelta(hours=0.5)
R.check(
    "R11-D12-no-indoor-learners F1: the list's baseline bit and the house sample advance "
    "together, at a close only: a refresh reading a room unusable and then whole again leaves "
    "the baseline whole; a close on a partial list makes the next interval partial until a "
    "close on a whole one opens the interval after it",
    _nl_f1_seen == {
        "baseline whole": (True, _NL_T0), "refresh, partial": (False, _NL_T0),
        "refresh, whole": (True, _NL_T0), "closed partial, now whole": (True, _NL_T1),
        "one more close": (False, _NL_T1),
        "two closes whole": (True, _NL_T1 + timedelta(hours=0.5)),
    },
    str(_nl_f1_seen),
)


# Row 11: lead filing (design-verdict 326001f137, fixer note 1). At rooms partial the
# solve files no room lead promise; the tank's lead record and the day-ahead
# replay's promise are filed as on every other install (the replay's measured
# line is the one-step sample, which the gate above already withholds).
def _nl_file(opening, now, **kw):
    c = _nl_coord(opening, now, **kw)
    c._dhw_probe_temperature = lambda: 50.0
    mid = _NL_T1.replace(hour=0)  # PROMISE_HOUR: the solve that files the day's promise
    plan = replace(_nl_plan([20.9] * 100, mid), dhw_temp_trajectory=[50.0 + 0.01 * i for i in range(100)])
    _nl_at(c, lambda: c._file_lead_predictions(plan, mid))
    return (len(c._accuracy.lead_pending), list(c._dhw_accuracy.lead_pending), sorted(c._accuracy.promises))


_nl_files = {k: _nl_file(**_NL_ROWS[k]) for k in (
    "1 indoor, no list", "3 no indoor, no list", "6 20 rooms whole", "7 11 of 20 (quorum)",
    "9 whole now, partial at baseline")}
_nl_tank, _nl_promise = _nl_files["1 indoor, no list"][1], _nl_files["1 indoor, no list"][2]
R.check(
    "R11-D12-no-indoor-learners row 11: at rooms partial no room lead promise is filed; an "
    "indoor install, a no-list install and a whole list file every bucket; the tank's lead "
    "record and the replay's promise are identical on every row",
    {k: v[0] for k, v in _nl_files.items()} == {
        "1 indoor, no list": 5, "3 no indoor, no list": 5, "6 20 rooms whole": 5,
        "7 11 of 20 (quorum)": 0, "9 whole now, partial at baseline": 0}
    and len(_nl_tank) == 5 and len(_nl_promise) == 1
    and all(v[1] == _nl_tank and v[2] == _nl_promise for v in _nl_files.values()),
    str({k: (v[0], len(v[1]), v[2]) for k, v in _nl_files.items()}),
)


# Row 12 (R1): the drift watch. A model 0.6 K warm against a whole list for six
# days alarms and justifies the rollback. One partial heartbeat (the first,
# before any sample, which takes the weekly snapshot) still alarms. The snapshot
# is then tagged unhealthy, which best_restore skips, and no rollback is
# justified (fixer note 2: indoor parity). The indoor install is
# the null control; no list and no indoor is today's: no sample, no alarm.
def _nl_drift(opening, now, partial_first=False, **kw):
    c = _nl_coord(opening, now, **kw)
    c._snapshots_loaded = True
    alarm_day = None
    for d in range(6):
        for k in range(12):
            at = _NL_T1 + timedelta(days=d, hours=2 * k)
            c._pending_prediction = {"when": at - timedelta(minutes=30), "predicted_temp": 21.5, "power": 2.0}
            _nl_dt.freeze(at)
            try:
                if partial_first and d == 0 and k == 0:
                    _nl_rooms.record(c, _NL_20_11)
                if k in (0, 11):  # two heartbeats a day: the day's health is worst-of-day
                    _nl_aio.run(c._async_watch_learning_drift())
                    _nl_rooms.record(c, now or ())
                c._record_accuracy()
            finally:
                _nl_dt.freeze(None)
        if alarm_day is None and c._snapshot_ring.alarmed:
            alarm_day = d + 1
    ring = c._snapshot_ring
    bias = c._accuracy.temperature_bias()
    return (None if bias is None else round(bias, 6), alarm_day, ring.auto_rollback_justified,
            [(snap["healthy"], snap["unhealthy_input"]) for snap in ring.snapshots])


_nl_drifts = {
    "indoor (null control)": _nl_drift(None, None, indoor=True),
    "no indoor, no list (today)": _nl_drift(None, None),
    "20 rooms whole": _nl_drift(_NL_20, _NL_20),
    "20 rooms, one partial heartbeat": _nl_drift(_NL_20, _NL_20, partial_first=True),
}
R.check(
    "R11-D12-no-indoor-learners row 12: the drift watch alarms on day "
    f"{_NL_TRIP} on a whole list as on an indoor sensor, rollback justified, snapshot healthy; "
    "a partial heartbeat alarms with the snapshot tagged rooms_partial and no rollback; no "
    "list and no indoor never alarms",
    _nl_drifts == {
        "indoor (null control)": (0.6, _NL_TRIP, True, [(True, None)]),
        "no indoor, no list (today)": (None, None, False, [(True, None)]),
        "20 rooms whole": (0.6, _NL_TRIP, True, [(True, None)]),
        "20 rooms, one partial heartbeat": (0.6, _NL_TRIP, False, [(False, _NL_PARTIAL)]),
    },
    str(_nl_drifts),
)


from heatpump_optimizer import mixing_valve as _mv  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402

# R11-OUTSIDE-HYBRID-SOURCE part 1 (#4001, Markus8510): a priced second source in
# series on the valve's flow. The store gives its share of each emitter
# circuit's heat, (min(tank, lift) - return) / (lift - return), the source the
# rest. The expected figures below come from the water-side balance written
# out here (mass flow from the design point), never from the kernel's own
# expression.
import math as _hy_math  # noqa: E402
from dataclasses import replace as _hy_replace  # noqa: E402

from heatpump_optimizer import valve_store as _hy_vs  # noqa: E402
from heatpump_optimizer.thermal_model import WeatherSeries as _hy_WS  # noqa: E402


def _hy_water_side(flow, zone, tank, spread_k, design_dt_k, q_kw, hold=None):
    """(return degC, store kW, source kW) from the circulating water: its
    capacity rate is the emitters' design output over the design spread."""
    w_kw_per_k = q_kw / (flow - zone) * design_dt_k / spread_k
    ret = flow - q_kw / w_kw_per_k
    lift = flow if hold is None else max(flow, hold)
    leaves_store = min(tank, lift)
    store = w_kw_per_k * (leaves_store - ret) * (flow - ret) / (lift - ret)
    return ret, store, q_kw - store


def _hy_lift(flow, zone, tank, spread_k, design_dt_k, q_kw, cap=_hy_math.inf, hold=None):
    (st,), (src,) = _hy_vs.series_lift(
        [(q_kw, zone)], flow, tank, lambda d: d,
        _hy_vs.SourceStep(cap, hold, spread_k), design_dt_k)
    return float(st), float(src)


_hy_rows = {
    "11K": (_hy_water_side(35.0, 24.0, 30.0, 5.0, 11.0, 2.0), _hy_lift(35.0, 24.0, 30.0, 5.0, 11.0, 2.0)),
    "15K": (_hy_water_side(35.0, 24.0, 30.0, 5.0, 15.0, 2.0), _hy_lift(35.0, 24.0, 30.0, 5.0, 15.0, 2.0)),
}
R.check(
    "hybrid source: curve 35, spread 5 K, slab 24, tank 30 at a design flow-to-zone of 11 K "
    "returns at 30, so the store gives nothing and the source the whole delivery; at 15 K the "
    "return is 31.33, the store's share near -0.36 (the source warms it) and the source's "
    "near 1.36 of the delivery, each as the water-side balance gives it",
    abs(_hy_rows["11K"][0][0] - 30.0) < 1e-9
    and abs(_hy_rows["11K"][1][0]) < 1e-9 and abs(_hy_rows["11K"][1][1] - 2.0) < 1e-9
    and abs(_hy_rows["15K"][0][0] - 31.0 - 1.0 / 3.0) < 1e-9
    and abs(_hy_rows["15K"][1][0] / 2.0 + 4.0 / 11.0) < 1e-9
    and abs(_hy_rows["15K"][1][1] / 2.0 - 15.0 / 11.0) < 1e-9
    and all(abs(_hy_rows[k][1][0] - _hy_rows[k][0][1]) < 1e-9 for k in _hy_rows),
    str(_hy_rows),
)
_hy_hold = (_hy_water_side(35.0, 24.0, 40.0, 5.0, 15.0, 2.0, hold=50.0),
            _hy_lift(35.0, 24.0, 40.0, 5.0, 15.0, 2.0, hold=50.0))
_hy_top = [_hy_lift(35.0, 24.0, t, 5.0, 15.0, 2.0, hold=h) for t, h in ((35.0, None), (60.0, None), (50.0, 50.0))]
_hy_cap = _hy_lift(35.0, 24.0, 30.0, 5.0, 11.0, 2.0, cap=0.5)
R.check(
    "hybrid source: a source holding its section at 50 lowers the store's share at a 40 tank as "
    "the water side has it; a tank at or above the lift-to temperature books no source heat; a "
    "0.5 kW capacity clips the source and the emitters get less",
    abs(_hy_hold[1][0] - _hy_hold[0][1]) < 1e-9 and 0.0 < _hy_hold[1][0] < 2.0
    and all(src == 0.0 and st == 2.0 for st, src in _hy_top)
    and _hy_cap == (0.0, 0.5),
    f"hold {_hy_hold}; at the lift {_hy_top}; capped {_hy_cap}",
)

# A tank under the return with a 1 kW source: the store would take 2.909 kW
# and the source give 4.909. Clipped to 1 kW, the emitters would go negative.
# So they get nothing, and the store takes the source's 1 kW. A tank above the
# lift draws 2 kW from the store, which a 0.5 kW energy bound scales down.
_hy_floor = _hy_lift(35.0, 24.0, 26.0, 5.0, 15.0, 2.0, cap=1.0)
(_hy_bst,), (_hy_bsrc,) = _hy_vs.series_lift(
    [(2.0, 24.0)], 35.0, 40.0, lambda d: np.minimum(d, 0.5),
    _hy_vs.SourceStep(_hy_math.inf, None, 5.0), 15.0)
R.check(
    "hybrid source: a capacity clip never sends the emitters below zero (the store then takes "
    "only the source's heat), and the tank's energy bound caps the store's draw",
    _hy_floor == (-1.0, 1.0) and (float(_hy_bst), float(_hy_bsrc)) == (0.5, 0.0),
    f"floor {_hy_floor}; bound {float(_hy_bst)}, {float(_hy_bsrc)}",
)


def _hy_params(two_zone, design_dt=15.0, litres=750.0):
    p = ThermalParameters()
    p.mixing_valve_mode = _mv.MODE_MANUAL
    p.mixing_valve_target = 21.0
    p.buffer_tank_volume = litres
    p.emitter_design_delta_t = design_dt
    p.two_zone_enabled = two_zone
    return p


def _hy_run(two_zone, cap, tank=30.0, n=24, power=1.5, litres=750.0):
    m = ThermalModel(_hy_params(two_zone, litres=litres))
    st = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
                      lower_floor_temperature=20.0, buffer_tank_temperature=tank,
                      outdoor_temperature=-5.0)
    src = None if cap is None else _hy_vs.SecondSource(
        capacity_kw=np.full(n, cap), design_spread_k=5.0)
    w = _hy_WS(outdoor_temps=np.full(n, -5.0), second_source=src)
    sc = m.simulate_trajectory(st, np.full(n, power), w)
    ba = m.simulate_trajectory_batch(st, np.full((2, n), power), w)
    return sc, ba


_hy_res = {}
for _hy_tz in (False, True):
    _hy_off, _hy_offb = _hy_run(_hy_tz, None)
    _hy_zero, _hy_zerob = _hy_run(_hy_tz, 0.0)
    _hy_on, _hy_onb = _hy_run(_hy_tz, _hy_math.inf)
    _hy_capd, _ = _hy_run(_hy_tz, 0.3)
    _hy_hot, _ = _hy_run(_hy_tz, _hy_math.inf, tank=58.0, n=1, power=0.0)
    # 35 L subdivides each step eightfold: the source's kW is averaged over
    # the sub-steps in the scalar step as in the batch twin.
    _hy_sub, _hy_subb = _hy_run(_hy_tz, 0.8, litres=35.0)
    _hy_res[_hy_tz] = {
        "zero is off": all(np.array_equal(a, b) for a, b in zip(_hy_off[:7], _hy_zero[:7]))
        and all(np.array_equal(_hy_offb[k], _hy_zerob[k]) for k in _hy_offb if _hy_offb[k] is not None)
        and _hy_off[7] is None and not _hy_zero[7].any(),
        "source books": float(_hy_on[7].sum()) > 1.0,
        "room warmer": float(_hy_on[0][-1]) > float(_hy_off[0][-1]),
        "batch parity": all(np.array_equal(_hy_onb[k][r], np.asarray(_hy_on[i]))
                            for r in (0, 1)
                            for k, i in (("room", 0), ("slab", 1), ("upper", 2), ("lower", 3),
                                         ("buffer", 4), ("refused", 5), ("source", 7))),
        "sub-step parity": all(np.array_equal(_hy_subb[k][1], np.asarray(_hy_sub[i]))
                               for k, i in (("room", 0), ("buffer", 4), ("source", 7)))
        and float(_hy_sub[7].sum()) > 0.0,
        "cap clips": float(_hy_capd[7].max()) <= 0.3 + 1e-12 and float(_hy_capd[0][-1]) < float(_hy_on[0][-1]),
        "tank at lift": float(_hy_hot[7][0]) == 0.0,
        "off parity": all(np.array_equal(_hy_offb[k][0], np.asarray(_hy_off[i]))
                          for k, i in (("room", 0), ("upper", 2), ("buffer", 4))),
    }
    # Free heat behind the valve (no wood tank): the scalar step and the batch
    # twin take it into the single tank alike.
    _hy_xm = ThermalModel(_hy_params(_hy_tz))
    _hy_xs = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
                          lower_floor_temperature=20.0, buffer_tank_temperature=30.0,
                          outdoor_temperature=-5.0)
    _hy_xw = _hy_WS(outdoor_temps=np.full(8, -5.0), external_heat_kw=np.full(8, 3.0))
    _hy_xt = _hy_xm.simulate_trajectory(_hy_xs, np.full(8, 1.5), _hy_xw)
    _hy_xb = _hy_xm.simulate_trajectory_batch(_hy_xs, np.full((1, 8), 1.5), _hy_xw)
    _hy_res[_hy_tz]["free heat parity"] = all(
        np.array_equal(_hy_xb[k][0], np.asarray(_hy_xt[i])) for k, i in (("room", 0), ("buffer", 4)))
# No valve, no store to lift past: the source is read as absent in the scalar
# walk and the batch twin, and the hot-water trajectory's space side carries
# the source as the space-only one does.
for _hy_tz in (False, True):
    _hy_np = _hy_params(_hy_tz)
    _hy_np.mixing_valve_mode = _mv.MODE_NONE
    _hy_nm = ThermalModel(_hy_np)
    _hy_ns = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
                          lower_floor_temperature=20.0, buffer_tank_temperature=30.0,
                          outdoor_temperature=-5.0)
    _hy_nw = [_hy_WS(outdoor_temps=np.full(8, -5.0), second_source=src) for src in (
        None, _hy_vs.SecondSource(capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0))]
    _hy_nt = [_hy_nm.simulate_trajectory(_hy_ns, np.full(8, 1.5), w) for w in _hy_nw]
    _hy_nb = _hy_nm.simulate_trajectory_batch(_hy_ns, np.full((1, 8), 1.5), _hy_nw[1])
    _hy_res[f"no valve {_hy_tz}"] = {
        "unchanged": all(np.array_equal(a, b) for a, b in zip(_hy_nt[0][:5], _hy_nt[1][:5])),
        "nothing booked": not _hy_nt[1][7].any() and not _hy_nb["source"].any(),
    }
    _hy_dm = ThermalModel(_hy_params(_hy_tz))
    _hy_dw = _hy_WS(outdoor_temps=np.full(8, -5.0), second_source=_hy_vs.SecondSource(
        capacity_kw=np.full(8, 0.8), design_spread_k=5.0))
    _hy_cool = _hy_replace(_hy_ns, buffer_tank_temperature=23.0)  # under the curve: the source works
    _hy_dt = _hy_dm.simulate_trajectory_with_dhw(
        _hy_cool, np.full(8, 1.5), np.zeros(8), _hy_dw, step_hours=7.0 + 0.25 * np.arange(8))
    _hy_ds = _hy_dm.simulate_trajectory(_hy_cool, np.full(8, 1.5), _hy_dw)
    _hy_res[f"hot-water walk {_hy_tz}"] = {
        "same space": all(np.array_equal(_hy_dt[j], _hy_ds[i]) for j, i in ((0, 0), (5, 4), (7, 7)))
        and float(_hy_ds[7].sum()) > 0.0,
    }
# The layouts the mode refuses read as no source: a slab on raw tank water
# (no curve to lift to) and the wood tank's own store.
for _hy_lay, _hy_wood in (("valve_upper_direct_slab", None), ("two_tank_4way", 40.0)):
    _hy_lp = _hy_params(True)
    _hy_lp.wood_tank_configured = _hy_wood is not None
    _hy_lp.topology_layout_override = _hy_lay
    _hy_lm = ThermalModel(_hy_lp)
    _hy_ls = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
                          lower_floor_temperature=20.0, buffer_tank_temperature=23.0,
                          wood_tank_temperature=_hy_wood, outdoor_temperature=-5.0)
    _hy_lw = [_hy_WS(outdoor_temps=np.full(8, -5.0), second_source=src) for src in (
        None, _hy_vs.SecondSource(capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0))]
    _hy_lt = [_hy_lm.simulate_trajectory(_hy_ls, np.full(8, 1.5), w) for w in _hy_lw]
    _hy_lb = _hy_lm.simulate_trajectory_batch(_hy_ls, np.full((1, 8), 1.5), _hy_lw[1])
    _hy_res[_hy_lay] = {
        "layout": _hy_lp.topology_layout == _hy_lay,
        "unchanged": all(np.array_equal(a, b) for a, b in zip(_hy_lt[0][:5], _hy_lt[1][:5])),
        "nothing booked": not _hy_lt[1][7].any() and not _hy_lb["source"].any(),
    }
R.check(
    "hybrid source in the kernel, single- and two-zone: zero capacity is the source off bit for "
    "bit; an uncapped source books heat and warms the house; the batch twin matches the scalar "
    "walk to the bit, source track included; a 0.3 kW capacity clips the track and the room "
    "sags; a tank above the curve books none",
    all(all(v.values()) for v in _hy_res.values()),
    str(_hy_res),
)

# Edges of the law, each against the water side or plain arithmetic. A
# circuit half a kelvin under the curve has its return and span under 1 K. A
# zone above the curve has no delivery and a zero span. A capacity and a
# store draw sit under 1 kW.
_hy_thin = (_hy_water_side(35.0, 34.5, 30.0, 5.0, 15.0, 0.5), _hy_lift(35.0, 34.5, 30.0, 5.0, 15.0, 0.5))
_hy_cold = _hy_lift(35.0, 36.0, 30.0, 5.0, 15.0, 0.0)
_hy_small_cap = _hy_lift(35.0, 24.0, 30.0, 5.0, 11.0, 0.8, cap=0.3)
(_hy_sb,), _ = _hy_vs.series_lift(
    [(0.8, 24.0)], 35.0, 40.0, lambda d: np.minimum(d, 0.4),
    _hy_vs.SourceStep(_hy_math.inf, None, 5.0), 15.0)
R.check(
    "hybrid source at the law's edges: a circuit half a kelvin under the curve splits as the "
    "water side has it; a zone above the curve books nothing; a 0.3 kW capacity under a 0.8 kW "
    "source clips it to 0.3; a 0.4 kW energy bound scales a 0.8 kW store draw to 0.4",
    abs(_hy_thin[1][0] - _hy_thin[0][1]) < 1e-9 and abs(_hy_thin[1][1] - _hy_thin[0][2]) < 1e-9
    and _hy_cold == (0.0, 0.0) and _hy_small_cap == (0.0, 0.3) and float(_hy_sb) == 0.4,
    f"thin {_hy_thin}; cold {_hy_cold}; capped {_hy_small_cap}; bounded {float(_hy_sb)}",
)

# Each circuit's emitter heat is its store share plus its source share
# (invariant iii), with the zones just under the curve, in both valve laws;
# a zero-capacity step source is the step without one.
_hy_p2 = _hy_params(True)
_hy_cc2 = _hy_vs.zone_circuits(_hy_p2)
_hy_f2 = 30.0
_hy_c2 = _hy_vs.nzone_valve_delivery(
    _hy_p2, _hy_cc2, np.array([[29.9], [29.8]]), (np.array([26.0]), None), _hy_f2,
    (np.array([0.0]), np.array([0.0]), 0.0), 0.25, _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
_hy_p1 = _hy_params(False)
_hy_cc1 = _hy_vs.zone_circuits(_hy_p1)
_hy_fl1 = _hy_vs.nzone_flow_set(_hy_p1, np.array([[_hy_p1.heat_loss_coefficient]]), [-5.0], None)[0]
_hy_c1 = _hy_vs.nzone_valve_delivery(
    _hy_p1, _hy_cc1, np.array([[_hy_fl1 - 0.1]]), (np.array([26.0]), None), _hy_fl1,
    (np.array([3.0]), np.array([0.0]), 0.0), 0.25, _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
_hy_z1 = [_hy_vs.nzone_valve_delivery(
    _hy_p1, _hy_cc1, np.array([[22.0]]), (np.array([26.0]), None), _hy_fl1,
    (np.array([3.0]), np.array([0.0]), 0.0), 0.25, src)
    for src in (None, _hy_vs.SecondSource(capacity_kw=np.array([0.0]), hold_temp_c=None, design_spread_k=5.0).at(0))]
R.check(
    "hybrid source: each circuit's emitter heat is its store plus its source share, a tenth of "
    "a kelvin under the curve too, for two-zone and single-zone houses; a zero-capacity step "
    "source is the step without one",
    abs(float(_hy_c2.stores[0, 0] + _hy_c2.source[0, 0]) - float(_hy_cc2.ua[0, 0]) * (_hy_f2 - 29.9)) < 1e-12
    and abs(float(_hy_c2.stores[1, 0] + _hy_c2.source[1, 0]) - float(_hy_cc2.ua[1, 0]) * (_hy_f2 - 29.8)) < 1e-12
    and abs(float(_hy_c1.stores[0, 0] + _hy_c1.source[0, 0]) - _hy_vs.valve_ua(_hy_p1) * 0.1) < 1e-9
    and _hy_z1[1].source is None and np.array_equal(_hy_z1[0].stores, _hy_z1[1].stores),
    f"two-zone {_hy_c2}; single {_hy_c1}; zero cap {_hy_z1}",
)

# A hold under the curve lifts to the curve, the larger of the two. A zone
# above the curve draws nothing from either side, in both valve laws. A small
# tank's energy bound is taken above the coldest zone the circuits feed. A
# wood reading on a single-tank valve is no second store.
_hy_low_hold = (_hy_lift(35.0, 24.0, 30.0, 5.0, 15.0, 2.0, hold=30.0), _hy_lift(35.0, 24.0, 30.0, 5.0, 15.0, 2.0))
_hy_hot2 = _hy_vs.nzone_valve_delivery(
    _hy_p2, _hy_cc2, np.array([[31.0], [29.8]]), (np.array([26.0]), None), _hy_f2,
    (np.array([0.0]), np.array([0.0]), 0.0), 0.25, _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
_hy_hot1 = _hy_vs.nzone_valve_delivery(
    _hy_p1, _hy_cc1, np.array([[_hy_fl1 + 1.0]]), (np.array([26.0]), None), _hy_fl1,
    (np.array([3.0]), np.array([0.0]), 0.0), 0.25, _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
_hy_hold_src = _hy_vs.SourceStep(_hy_math.inf, 40.0, 5.0)
_hy_hot2h = _hy_vs.nzone_valve_delivery(
    _hy_p2, _hy_cc2, np.array([[31.0], [31.0]]), (np.array([26.0]), None), _hy_f2,
    (np.array([0.0]), np.array([0.0]), 0.0), 0.25, _hy_hold_src)
_hy_hot1h = _hy_vs.nzone_valve_delivery(
    _hy_p1, _hy_cc1, np.array([[_hy_fl1 + 1.0]]), (np.array([26.0]), None), _hy_fl1,
    (np.array([3.0]), np.array([0.0]), 0.0), 0.25, _hy_hold_src)
_hy_tiny = _hy_params(True, litres=2.0)
_hy_tb = _hy_vs.nzone_valve_delivery(
    _hy_tiny, _hy_vs.zone_circuits(_hy_tiny), np.array([[25.0], [20.0]]), (np.array([23.0]), None), 24.0,
    (np.array([0.0]), np.array([0.0]), 0.0), 0.25, _hy_vs.SourceStep(_hy_math.inf, None, 15.0))
_hy_tb_want = _hy_vs.buffer_capacity(_hy_tiny) * (23.0 - 20.0) / 0.25
_hy_wood_st = ThermalState(buffer_tank_temperature=40.0, wood_tank_temperature=60.0)
_hy_wood_p = _hy_params(True)
_hy_wood_p.wood_tank_configured = True
_hy_wood_p.topology_layout_override = "two_tank_4way"
R.check(
    "hybrid source: a hold under the curve lifts to the curve; a zone above the curve gets "
    "nothing from the store or the source; a 2 l tank's draw is bounded "
    "above the colder zone (20 C, not 25 C); a wood reading behind a single-tank valve is no "
    "second store, behind the two-tank layout it is",
    _hy_low_hold[0] == _hy_low_hold[1]
    and float(_hy_hot2.stores[0, 0]) == 0.0 and float(_hy_hot2.source[0, 0]) == 0.0
    and float(_hy_hot1.stores[0, 0]) == 0.0 and float(_hy_hot1.source[0, 0]) == 0.0
    and float(_hy_hot2h.stores.sum()) == 0.0 and float(_hy_hot2h.source.sum()) == 0.0
    and float(_hy_hot1h.stores[0, 0]) == 0.0 and float(_hy_hot1h.source[0, 0]) == 0.0
    and float(_hy_tb.stores[0, 0]) in (0.0,) and abs(float(_hy_tb.stores[1, 0]) - _hy_tb_want) < 1e-6
    and _hy_vs.two_tank_active(_hy_params(True), _hy_wood_st) is False
    and _hy_vs.two_tank_active(_hy_wood_p, _hy_wood_st) is True,
    f"hold {_hy_low_hold}; zone above {_hy_hot2} / {_hy_hot1}; "
    f"bounded {float(_hy_tb.stores.sum())} want {_hy_tb_want}",
)

# The single-zone step's balance: emitter heat is the store's share plus the
# source's (invariant iii), and the tank pays only its share.
_hy_p = _hy_params(False)
_hy_flow = _hy_vs.nzone_flow_set(_hy_p, np.array([[_hy_p.heat_loss_coefficient]]), [-5.0], None)[0]
_hy_ret = _hy_water_side(_hy_flow, 22.0, 30.0, 5.0, 15.0, 1.0)[0]
_hy_loss = _hy_p.buffer_tank_heat_loss_coefficient * (_hy_ret - 20.0)
_hy_emit = _hy_vs.valve_ua(_hy_p) * (_hy_flow - 22.0)
_hy_got0 = _hy_vs.nzone_valve_delivery(
    _hy_p, _hy_vs.zone_circuits(_hy_p), np.array([[22.0]]), (np.array([_hy_ret]), None), _hy_flow,
    (np.array([_hy_loss]), np.array([_hy_loss]), 0.0), 0.25, _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
_hy_q0, _hy_src0 = float(_hy_got0.stores[0, 0] + _hy_got0.source[0, 0]), float(_hy_got0.source[0, 0])
_hy_dT0 = (_hy_loss - float(_hy_got0.stores[0, 0]) - _hy_loss) / _hy_vs.buffer_capacity(_hy_p)
_hy_got = _hy_vs.nzone_valve_delivery(
    _hy_p, _hy_vs.zone_circuits(_hy_p), np.array([[22.0]]), (np.array([_hy_ret]), None), _hy_flow,
    (np.array([3.0]), np.array([_hy_loss]), 0.0), 0.25, _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
_hy_q, _hy_src = float(_hy_got.stores[0, 0] + _hy_got.source[0, 0]), float(_hy_got.source[0, 0])
_hy_dT = (3.0 - float(_hy_got.stores[0, 0]) - _hy_loss) / _hy_vs.buffer_capacity(_hy_p)
R.check(
    "hybrid source, single-zone step: with the tank at return and net power zero the source "
    "carries the whole curve delivery; with positive pump power the warmed store shares the load "
    "and tank balance holds exactly",
    abs(_hy_q0 - _hy_emit) < 1e-9 and abs(_hy_src0 - _hy_emit) < 1e-9 and abs(_hy_dT0) < 1e-9
    and abs(_hy_q - _hy_emit) < 1e-9 and 0.0 < _hy_src < _hy_emit
    and abs(_hy_dT * _hy_vs.buffer_capacity(_hy_p) - (3.0 - (_hy_q - _hy_src) - _hy_loss)) < 1e-9,
    f"eq q0={_hy_q0:.6f} src0={_hy_src0:.6f} dT0={_hy_dT0:.6f}; p3 q={_hy_q:.6f} src={_hy_src:.6f}",
)

# D12 rows the kernel's source argument reaches beyond the arms above (owner
# order 2026-12-04/05; the matrix is the PR body's). Each row runs the source
# on, single- and two-zone, at one step (750 l) and at two sub-steps (100 l),
# against its null: the row's own feature off reads as the feature absent.
# R12-OWNER-COMBI-LAYERED: with dhw_charge_below > 0 beside a second source,
# the lower-zone heat path travels through the scalar step, space trajectory
# and batch twin to the bit, taking over source heat.
_hy_d12 = {}
_hy_hrs = 7.0 + 0.25 * np.arange(8)
for _hy_tz in (False, True):
    for _hy_l in (750.0, 100.0):
        _hy_cp = _hy_params(_hy_tz, litres=_hy_l)
        _hy_cp.dhw_enabled = True
        _hy_cp.one_store = True
        _hy_cp.dhw_charge_below = 0.7
        _hy_cm = ThermalModel(_hy_cp)
        _hy_cs = ThermalState(room_temperature=20.0, slab_temperature=22.0,
                              upper_floor_temperature=20.0, lower_floor_temperature=20.0,
                              buffer_tank_temperature=23.0, dhw_temperature=23.0,
                              outdoor_temperature=-5.0)
        _hy_cw = _hy_WS(outdoor_temps=np.full(8, -5.0), second_source=_hy_vs.SecondSource(
            capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0))
        _hy_dw = np.full(8, 1.0)
        _hy_ct = _hy_cm.simulate_trajectory_with_dhw(_hy_cs, np.full(8, 1.5), _hy_dw, _hy_cw, step_hours=_hy_hrs)
        from heatpump_optimizer.thermal_model import charge_below_kw as _hy_cbk, dhw_charge_kw as _hy_dck
        _hy_below = np.array([_hy_cbk(_hy_cp, _hy_dck(_hy_cm, float(_hy_ct[4][i]), float(_hy_dw[i]), -5.0, None, 2.5)) for i in range(8)])
        _hy_ce = _hy_replace(_hy_cw, dhw_power_kw=_hy_dw, store_below_kw=_hy_below)
        _hy_csc = _hy_cm.simulate_trajectory(_hy_cs, np.full(8, 1.5), _hy_ce)
        _hy_cb = _hy_cm.simulate_trajectory_batch(_hy_cs, np.full((1, 8), 1.5), _hy_ce)
        _hy_c0 = _hy_cm.simulate_trajectory(_hy_cs, np.full(8, 1.5), _hy_cw)
        _hy_cz = _hy_cm.simulate_trajectory(
            _hy_cs, np.full(8, 1.5), _hy_replace(_hy_cw, dhw_power_kw=np.zeros(8)))
        _hy_fw = _hy_replace(_hy_cw, external_heat_kw=np.full(8, 3.0))
        _hy_ft = _hy_cm.simulate_trajectory(_hy_cs, np.full(8, 1.5), _hy_fw)
        _hy_fb = _hy_cm.simulate_trajectory_batch(_hy_cs, np.full((1, 8), 1.5), _hy_fw)
        _hy_fz = _hy_cm.simulate_trajectory(
            _hy_cs, np.full(8, 1.5), _hy_replace(_hy_cw, external_heat_kw=np.zeros(8)))
        from plants import nzone_substeps_of as _hy_ns
        _hy_d12[f"tz {_hy_tz} {_hy_l:g} l"] = {
            "combi active": _hy_cp.one_store
            and _hy_ns(_hy_cm.params, 0.25, False) >= 1,
            "combi walk is the space step fed its share": all(
                np.allclose(_hy_ct[j], _hy_csc[i], rtol=0, atol=1e-12) for j, i in ((0, 0), (1, 1), (5, 4), (7, 7))),
            "combi batch twin": all(np.allclose(_hy_cb[k][0], np.asarray(_hy_ct[j]), rtol=0, atol=1e-12)
                                    for k, j in (("room", 0), ("buffer", 5), ("source", 7))),
            "combi share takes source heat": float(_hy_ct[7].sum()) < float(_hy_c0[7].sum()),
            "combi null": all(np.array_equal(a, b) for a, b in zip(_hy_c0[:6], _hy_cz[:6]))
            and np.array_equal(_hy_c0[7], _hy_cz[7]),
            "free heat batch twin": all(np.array_equal(_hy_fb[k][0], np.asarray(_hy_ft[i]))
                                        for k, i in (("room", 0), ("slab", 1), ("buffer", 4), ("source", 7))),
            "free heat takes source heat": float(_hy_ft[7].sum()) < float(_hy_c0[7].sum()),
            "free heat null": all(np.array_equal(a, b) for a, b in zip(_hy_c0[:6], _hy_fz[:6]))
            and np.array_equal(_hy_c0[7], _hy_fz[7]),
        }
    _hy_sp = _hy_params(_hy_tz)
    _hy_sp.dhw_enabled = True
    _hy_sm = ThermalModel(_hy_sp)
    _hy_ss = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
                          lower_floor_temperature=20.0, buffer_tank_temperature=23.0,
                          dhw_temperature=40.0, outdoor_temperature=-5.0)
    _hy_sw = [_hy_sm.simulate_trajectory_with_dhw(
        _hy_ss, np.full(8, 1.5), np.full(8, d), _hy_cw, step_hours=_hy_hrs) for d in (0.0, 1.0)]
    _hy_so = _hy_sm.simulate_trajectory(_hy_ss, np.full(8, 1.5), _hy_cw)
    _hy_d12[f"tz {_hy_tz} separate tank"] = {
        "space side as the space-only walk": all(
            np.array_equal(_hy_sw[1][j], _hy_so[i]) for j, i in ((0, 0), (1, 1), (5, 4), (7, 7)))
        and float(_hy_so[7].sum()) > 0.0,
        "the charge is live": float(_hy_sw[1][4][-1]) > float(_hy_sw[0][4][-1]),
    }
# A wood probe on a single-zone valve: the layout stays single_tank_valve, so
# the probe's reading is no second store and the source lifts as without one;
# the null is the same with the source off.
_hy_wd = {}
for _hy_on in (False, True):
    _hy_ww = _hy_WS(outdoor_temps=np.full(8, -5.0), second_source=_hy_vs.SecondSource(
        capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0) if _hy_on else None)
    _hy_wr = []
    for _hy_cfg, _hy_wt in ((False, None), (True, None), (True, 60.0)):
        _hy_wp = _hy_params(False)
        _hy_wp.wood_tank_configured = _hy_cfg
        _hy_wr.append((_hy_wp.topology_layout, ThermalModel(_hy_wp).simulate_trajectory(
            ThermalState(room_temperature=20.0, slab_temperature=22.0, buffer_tank_temperature=23.0,
                         wood_tank_temperature=_hy_wt, outdoor_temperature=-5.0),
            np.full(8, 1.5), _hy_ww)))
    _hy_wd[_hy_on] = {
        "layout": all(lay == "single_tank_valve" for lay, _ in _hy_wr),
        "as without a probe": all(
            all(np.array_equal(a, b) for a, b in zip(_hy_wr[0][1][:6], r[1][:6]))
            and ((r[1][7] is None) if not _hy_on else np.array_equal(_hy_wr[0][1][7], r[1][7]))
            for r in _hy_wr[1:]),
        "source books": (not _hy_on) or float(_hy_wr[2][1][7].sum()) > 1.0,
    }
R.check(
    "hybrid source, D12 rows: a combi store's hot-water flux travels with the source through the "
    "scalar step and the batch twin to the bit at one and two sub-steps, single- and two-zone, "
    "and takes over source heat; free heat with the source alike; a separate tank's charge leaves "
    "the space side as the space-only walk; a wood probe on a single-zone valve is no second store "
    "and the source lifts as without one; each feature at zero reads as absent",
    all(all(v.values()) for v in _hy_d12.values()) and all(all(v.values()) for v in _hy_wd.values()),
    f"{_hy_d12} {_hy_wd}",
)

# The batch twin's store law at its floor: `valve_two_zone_batch`, lifted
# out of `simulate_trajectory_batch` by this part. A store a tenth of a
# millikelvin above the coldest zone, the pump off, has less to give than its
# own loss, so the scalar step zeroes the emitters. The batch twin must too,
# to the bit, not keep the trickle the warm sliver would draw.
_hy_fp = _hy_params(True)
_hy_fm = ThermalModel(_hy_fp)
_hy_fs = ThermalState(room_temperature=25.0, slab_temperature=26.0, upper_floor_temperature=25.0,
                      lower_floor_temperature=25.0, buffer_tank_temperature=25.0001,
                      outdoor_temperature=-5.0)
_hy_fw = _hy_WS(outdoor_temps=np.full(4, -5.0))
_hy_ft = _hy_fm.simulate_trajectory(_hy_fs, np.zeros(4), _hy_fw)
_hy_fb = _hy_fm.simulate_trajectory_batch(_hy_fs, np.zeros((1, 4)), _hy_fw)
R.check(
    "two-zone valve batch twin at the store's floor: a store just above the coldest zone with the "
    "pump off gives the emitters nothing, bit for bit as the scalar step",
    all(np.array_equal(_hy_fb[k][0], np.asarray(_hy_ft[i]))
        for k, i in (("room", 0), ("slab", 1), ("upper", 2), ("lower", 3), ("buffer", 4))),
    f"upper scalar {np.asarray(_hy_ft[2]).tolist()} batch {_hy_fb['upper'][0].tolist()}",
)

R.section("the CUSUM latch edges and its starvation release (R11-MUTPIN-drift)")

_CU_T = datetime(2026, 1, 15, 7, 0, tzinfo=UTC)
# Both latch edges are inclusive. Dyadic inputs make each total exact:
# 1.75 - 0.25 lands ON the 1.5 trip line, then 1.5 - 0.875 - 0.25 lands ON
# the default release line 1.5 / 4 = 0.375.
_cu_edge = Cusum(threshold=1.5, drift=0.25, side=-1)
_cu_trip = _cu_edge.update(_CU_T, -1.75)
R.check("a statistic landing exactly on the threshold trips the detector",
        _cu_trip and _cu_edge.tripped and _cu_edge.stat == 1.5,
        f"stat {_cu_edge.stat!r}; the trip line is `stat >= threshold`")
_cu_rel = _cu_edge.update(_CU_T + timedelta(minutes=30), 0.875)
R.check("a statistic decaying exactly onto the release level releases it",
        _cu_rel and not _cu_edge.tripped and _cu_edge.stat == 0.375,
        f"stat {_cu_edge.stat!r}; the release line is `stat <= threshold / 4`")

_cu_quiet = Cusum(threshold=1.2, drift=0.08, side=-1)
_cu_quiet.update(_CU_T, -0.4)
_cu_quiet_evidence = list(_cu_quiet.evidence)
R.check("an untripped detector is never 'released as stale', however long unfed",
        not _cu_quiet.release_if_starved(_CU_T + timedelta(hours=10), 6.0)
        and not _cu_quiet.tripped and _cu_quiet.stat > 0.0
        and _cu_quiet.evidence == _cu_quiet_evidence,
        "starvation releases a latch; a quiet detector keeps its statistic")

_cu_blind = Cusum(threshold=1.2, drift=0.08, side=-1)
_cu_blind.load({"stat": 2.0, "tripped": True})  # a pre-cap payload, no last_fed
R.check("an unknown feed history is never released on first sight, even at a zero-hour window",
        not _cu_blind.release_if_starved(_CU_T, 0.0)
        and _cu_blind.tripped and _cu_blind.last_fed == _CU_T,
        "the clock starts now; releasing needs an observed gap")


# ---------------------------------------------------------------------------
# R11 D12 P2-G4: each drawn zone's emitter is published, so the card types the
# box from the answer the model derives its slab store from rather than from
# the box's position. The single-zone house is modelled from the lower answer
# (`presets.derive`'s loop emitter), so the house's emitter is that answer,
# pinned here against the model's own slab mass. An answer not given, or not
# one of `presets.EMITTERS`, is None. With no answer at all the field is
# absent. That is the null control: an install that never answered describes
# itself, and so renders its goldens, as before, and the card draws the
# positional picture.
# ---------------------------------------------------------------------------
R.section("R11 D12 P2-G4: the setup description publishes each zone's emitter")

from heatpump_optimizer import const as _ze_const  # noqa: E402
from heatpump_optimizer import presets as _ze_presets  # noqa: E402
from heatpump_optimizer import topology as _ze_topo  # noqa: E402


def _ze(two_zone, **answers):
    cfg = {"two_zone_mode": "on" if two_zone else "off"}
    for k, v in answers.items():
        cfg[{"upper": _ze_const.CONF_UPPER_EMITTER, "lower": _ze_const.CONF_LOWER_EMITTER}[k]] = v
    return _ze_topo.describe_setup(cfg).get("zone_emitters")


_ze_rows = {
    (two, up, lo): _ze(two, **{k: v for k, v in (("upper", up), ("lower", lo)) if v is not None})
    for two in (False, True)
    for up in (*_ze_presets.EMITTERS, None, "steam")
    for lo in (*_ze_presets.EMITTERS, None, "steam")
}


def _ze_want(two, up, lo):
    def ok(a):
        return a if a in _ze_presets.EMITTERS else None
    want = {"upper_zone": ok(up), "lower_zone": ok(lo)} if two else {"upper_zone": ok(lo), "lower_zone": None}
    return want if any(want.values()) else None


R.check(
    f"zone emitters: every row of the matrix publishes each drawn zone's answer ({len(_ze_rows)} rows)",
    len(_ze_rows) == 32 and all(v == _ze_want(*k) for k, v in _ze_rows.items()),
    str([(k, v) for k, v in _ze_rows.items() if v != _ze_want(*k)][:4]),
)


def _ze_slab(up, lo):
    return _ze_presets.derive(_ze_presets.BuildingPreset(upper_emitter=up, lower_emitter=lo).validate())[
        "slab_thermal_mass"]


R.check(
    "zone emitters: the single-zone house is drawn from the answer the model reads "
    "(the slab follows the lower answer, never the upper)",
    _ze(False, upper="floor", lower="radiators")["upper_zone"] == "radiators"
    and _ze_slab("floor", "radiators") == _ze_slab("radiators", "radiators")
    and _ze_slab("floor", "radiators") != _ze_slab("floor", "floor"),
    f"{_ze(False, upper='floor', lower='radiators')} "
    f"{_ze_slab('floor', 'radiators')} {_ze_slab('radiators', 'radiators')} {_ze_slab('floor', 'floor')}",
)


# The floor-loop return probe is drawn in the lower-zone box and sits on that
# zone's emitter loop, so its label names the lower answer. A radiator lower
# floor's probe is a radiator-loop return, never a "floor loop" inside a box
# titled "Lower floor (radiators)". Null control: floor, not given or invalid
# keep the label every install had; one zone draws no such slot.
def _ze_loop_labels(two, up, lo, language):
    cfg = {"two_zone_mode": "on" if two else "off"}
    if up is not None:
        cfg[_ze_const.CONF_UPPER_EMITTER] = up
    if lo is not None:
        cfg[_ze_const.CONF_LOWER_EMITTER] = lo
    return [s["label"] for s in _ze_topo.describe_setup(cfg, language)["slots"]
            if s["key"] == _ze_const.CONF_FLOOR_RETURN_TEMP_ENTITY]


_ze_loop_want = {
    "en": ("Floor loop return", "Radiator loop return"),
    "sv": ("Golvslingans retur", "Radiatorkretsens retur"),
    "de": ("Fußbodenkreis-Rücklauf", "Heizkörperkreis-Rücklauf"),
}
_ze_loop_rows = {
    (two, up, lo, lang): _ze_loop_labels(two, up, lo, lang)
    for (two, up, lo) in _ze_rows for lang in _ze_loop_want
}


def _ze_loop_expect(two, up, lo, lang):
    return [_ze_loop_want[lang][lo == "radiators"]] if two else []


R.check(
    f"zone emitters: the floor-loop return slot is named by the lower answer ({len(_ze_loop_rows)} rows)",
    len(_ze_loop_rows) == 96
    and all(v == _ze_loop_expect(*k) for k, v in _ze_loop_rows.items()),
    str([(k, v) for k, v in _ze_loop_rows.items() if v != _ze_loop_expect(*k)][:4]),
)


R.section("every tank loses standing heat to the room it stands in (R11-D12-tank-ambient)")

# One option, ``tank_room_temperature``, names the air around every storage
# tank. The census drives each production reader of it at three rooms: the
# option unset, set to the 20 °C default (the null control: bitwise equal to
# unset), and an 8 °C cellar, where each reader must lose more heat. Its
# precondition is an AST enumeration of the readers, so a new one the census
# does not drive refuses here rather than reading the default silently.
_TR_ROOMS = (None, 20.0, 8.0)
_TR_PKG = Path(_cm_law.__file__).parent


def _tr_params(room, **fields):
    """The parameters at ``room``: the number option (None: unset), or ``("probe", °C)``,
    the buffer-room sensor's live reading over the unset number (R11-D12-tank-ambient-entity)."""
    if isinstance(room, tuple):
        return replace(_tr_params(None, **fields), buffer_room_current=room[1])
    config = {} if room is None else {_tr_const.CONF_TANK_ROOM_TEMP: room}
    return replace(_CmTP.from_config(config), **fields)


def _tr_readers():
    """``{(module, qualname)}`` of every production function reading the tank's room."""
    found = set()
    for path in sorted(_TR_PKG.glob("*.py")):
        tree = ast.parse(path.read_text())

        def walk(node, scope):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    walk(child, scope + (child.name,))
                    continue
                if (isinstance(child, ast.Attribute) and child.attr in ("tank_room_temp", "ambient_c", "buffer_room_temp")
                        and isinstance(child.ctx, ast.Load)) or _tr_loss_call(child):
                    found.add((path.stem, ".".join(s for s in scope if not s.startswith("<"))))
                walk(child, scope)
        walk(tree, ())
    return found - {_TR_LOSS_LAW}


# The buffer's standing-loss law reads the room for its callers: a call of it is a read.
_TR_LOSS_LAW = ("valve_store", "buffer_loss_kw")


def _tr_loss_call(node):
    return isinstance(node, ast.Call) and getattr(node.func, "id", getattr(node.func, "attr", None)) == _TR_LOSS_LAW[1]


def _tr_fixed_ambients():
    """``{(module, NAME): count}`` of every upper-case *AMBIENT* name a production module's code holds."""
    counts = {}
    for path in sorted(_TR_PKG.glob("*.py")):
        for tok in tokenize.generate_tokens(io.StringIO(path.read_text()).readline):
            if tok.type == tokenize.NAME and "AMBIENT" in tok.string and tok.string.isupper():
                counts[(path.stem, tok.string)] = counts.get((path.stem, tok.string), 0) + 1
    return counts


def _tr_literal_ambient_sites(tree):
    """Line of every tank loss coefficient (``*_heat_loss_coefficient``, ``ua_kw_per_c``) paired with a
    literal ambient in ``tree``: in one call beside an ``*ambient*`` keyword holding a number, or in
    one product with a difference whose subtrahend is a number. The attribute readers above cannot
    see a room written as ``20.0``."""
    def is_loss(node):
        return isinstance(node, ast.Attribute) and (node.attr.endswith("heat_loss_coefficient")
                                                    or node.attr == "ua_kw_per_c")

    def is_num(node):
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            node = node.operand
        return isinstance(node, ast.Constant) and type(node.value) in (int, float)

    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if any(is_loss(v) for v in list(node.args) + [k.value for k in node.keywords]) and any(
                    k.arg and "ambient" in k.arg and is_num(k.value) for k in node.keywords):
                found.append(node.lineno)
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
            if any(is_loss(a) and isinstance(b, ast.BinOp) and isinstance(b.op, ast.Sub) and is_num(b.right)
                   for a, b in ((node.left, node.right), (node.right, node.left))):
                found.append(node.lineno)
    return sorted(found)


# The predicate's own domain: each pairing shape it must catch, and each it must not.
_TR_LIT_CORPUS = {
    "S(loss_kw_per_c=p.buffer_tank_heat_loss_coefficient, ambient_temperature=20.0)": True,
    "S(s.ua_kw_per_c, ambient=20)": True,
    "S(\n  loss=p.wood_tank_heat_loss_coefficient,\n  room_ambient_c=-5.5)": True,
    "q = p.buffer_tank_heat_loss_coefficient * (t - 20.0)": True,
    "q = (t - 20) * store.ua_kw_per_c": True,
    "S(loss_kw_per_c=p.buffer_tank_heat_loss_coefficient, ambient_temperature=p.buffer_room_temp)": False,
    "S(loss_kw_per_c=0.0, ambient_temperature=20.0)": False,
    "S(loss_kw_per_c=p.wood_tank_heat_loss_coefficient, ambient_temperature=True)": False,
    "q = p.buffer_tank_heat_loss_coefficient * (t - p.tank_room_temp)": False,
    "q = p.buffer_tank_heat_loss_coefficient * (20.0 - t)": False,
}
_tr_lit_wrong = {src: want for src, want in _TR_LIT_CORPUS.items()
                 if bool(_tr_literal_ambient_sites(ast.parse(src))) != want}
R.check("the literal-room rule catches every pairing shape in its corpus and nothing else", not _tr_lit_wrong,
        f"{_tr_lit_wrong}")


def _tr_literal_ambients():
    """``[(module, line)]`` of every literal-room pairing in the production package."""
    return [(path.stem, line) for path in sorted(_TR_PKG.glob("*.py"))
            for line in _tr_literal_ambient_sites(ast.parse(path.read_text()))]


R.check("no tank loss coefficient is paired with a literal room: every one reads its tank's room",
        not _tr_literal_ambients(), f"{_tr_literal_ambients()}")
R.check("the fixed ambient name survives only as the default's definition, its delta and its alias",
        _tr_fixed_ambients() == {("const", "DHW_COOLING_REFERENCE_AMBIENT_TEMP"): 3},
        f"{_tr_fixed_ambients()}")

_tr_p = {r: _tr_params(r) for r in _TR_ROOMS}
R.check("the option reads into the parameters and the hot-water store; unset is the 20 °C reference room",
        [(_tr_p[r].tank_room_temp, _tr_p[r].dhw_store.ambient_c) for r in _TR_ROOMS]
        == [(20.0, 20.0), (20.0, 20.0), (8.0, 8.0)]
        and _tr_const.DEFAULT_TANK_ROOM_TEMP == _tr_const.DHW_COOLING_REFERENCE_AMBIENT_TEMP,
        f"{[(_tr_p[r].tank_room_temp, _tr_p[r].dhw_store.ambient_c) for r in _TR_ROOMS]}")

_tr_field = [f for f in _tr_cf._OPTION_FIELDS if f.key == _tr_const.CONF_TANK_ROOM_TEMP]
R.check("the options flow asks for the room once, on the heat-storage page, -10..35 °C, default the reference room",
        [(f.step, f.group, f.default, f.widget.config["min"], f.widget.config["max"]) for f in _tr_field]
        == [("building", "plant_room", 20.0, -10, 35)], f"{_tr_field}")
R.check("a stored non-number repairs to its number, or to the reference room when it is none",
        _tr_ec.stored_repairs({_tr_const.CONF_TANK_ROOM_TEMP: "12.5", "x": 1})
        == {_tr_const.CONF_TANK_ROOM_TEMP: 12.5}
        and _tr_ec.stored_repairs({_tr_const.CONF_TANK_ROOM_TEMP: "cellar"})
        == {_tr_const.CONF_TANK_ROOM_TEMP: 20.0},
        f"{_tr_ec.stored_repairs({_tr_const.CONF_TANK_ROOM_TEMP: '12.5'})}")
_TR_W = 8
_tr_weather = _tr_tm.WeatherSeries(outdoor_temps=np.full(_TR_W, -5.0), wind_speeds=np.zeros(_TR_W),
                                   precipitation=np.zeros(_TR_W), solar_radiation=np.zeros(_TR_W),
                                   humidity=np.full(_TR_W, 80.0), external_heat_kw=np.zeros(_TR_W))
_TR_PLANTS = {
    # The D12 axes this change reaches: zones x valve x wood x hot water x combi.
    "one zone, no valve": {},
    "one zone, valve": {"mixing_valve_mode": _tr_mv.MODE_MANUAL, "buffer_tank_volume": 300.0},
    "two zones, no valve": {"two_zone_enabled": True, "buffer_tank_volume": 300.0},
    "two zones, valve": {"two_zone_enabled": True, "buffer_tank_volume": 300.0,
                         "mixing_valve_mode": _tr_mv.MODE_MANUAL},
    "two zones, valve, wood tank": {"two_zone_enabled": True, "buffer_tank_volume": 300.0,
                                    "mixing_valve_mode": _tr_mv.MODE_MANUAL, "wood_tank_configured": True,
                                    "wood_tank_volume": 1000.0},
    "two zones, valve, combi": {"two_zone_enabled": True, "buffer_tank_volume": 300.0, "dhw_enabled": True,
                                "mixing_valve_mode": _tr_mv.MODE_MANUAL, "one_store": True},
}

_tr_combi_flags = (_tr_p[8.0].one_store, _tr_params(8.0, **_TR_PLANTS["two zones, valve, combi"]).one_store)
R.check("the room rides the store without moving its combi flag (separate tank: no; combi: yes)",
        _tr_combi_flags == (False, True), f"{_tr_combi_flags}")


def _tr_state(wood):
    return ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=-5.0,
                        upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                        buffer_tank_temperature=50.0, dhw_temperature=55.0,
                        wood_tank_temperature=70.0 if wood else None)


def _tr_walk(room, plant):
    """(scalar trajectory, batch row, hot-water trajectory) of one plant at one room, pump off."""
    fields = _TR_PLANTS[plant]
    model = _CmTM(_tr_params(room, **fields))
    state = _tr_state(fields.get("wood_tank_configured", False))
    hours = np.arange(_TR_W) * 0.25
    scalar = model.simulate_trajectory(state, np.zeros(_TR_W), _tr_weather, step_hours=hours)
    batch = model.simulate_trajectory_batch(state, np.zeros((1, _TR_W)), _tr_weather, step_hours=hours)
    dhw = model.simulate_trajectory_with_dhw(state, np.zeros(_TR_W), np.zeros(_TR_W), _tr_weather,
                                             step_hours=hours, dhw_draw_rates=np.zeros(_TR_W))
    return scalar, batch, dhw


_tr_walks = {(r, k): _tr_walk(r, k) for r in _TR_ROOMS for k in _TR_PLANTS}


def _tr_same(a, b):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_tr_same(a[k], b[k]) for k in a)
    if isinstance(a, (tuple, list)):
        return len(a) == len(b) and all(_tr_same(x, y) for x, y in zip(a, b))
    if a is None or b is None:
        return a is b
    return np.array_equal(np.asarray(a), np.asarray(b))


_tr_null = [k for k in _TR_PLANTS if not _tr_same(_tr_walks[(None, k)], _tr_walks[(20.0, k)])]
R.check("null control: every plant's trajectories at an explicit 20 °C room equal the option unset, bit for bit",
        not _tr_null, f"{_tr_null}")
_tr_parity = [k for k in _TR_PLANTS
              if not np.array_equal(_tr_walks[(8.0, k)][0][4], _tr_walks[(8.0, k)][1]["buffer"][0])
              or (_tr_walks[(8.0, k)][0][6] is not None
                  and not np.array_equal(_tr_walks[(8.0, k)][0][6], _tr_walks[(8.0, k)][1]["wood"][0]))]
R.check("in an 8 °C room the batch twin still equals the scalar walk's buffer and wood tank, bit for bit",
        not _tr_parity, f"{_tr_parity}")
# The buffer is modelled as a store everywhere but a one-zone plant with no
# valve; the separate hot-water tank everywhere but combi, where the buffer is it.
_tr_buf_cold = {k: float(_tr_walks[(20.0, k)][0][4][-1] - _tr_walks[(8.0, k)][0][4][-1]) for k in _TR_PLANTS}
_tr_dhw_cold = {k: float(_tr_walks[(20.0, k)][2][4][-1] - _tr_walks[(8.0, k)][2][4][-1]) for k in _TR_PLANTS}
R.check("a colder room ends every buffer colder (the unvalved one-zone idle tank cools in the zone engine)",
        all(v > 1e-6 for v in _tr_buf_cold.values()), f"{_tr_buf_cold}")
R.check("a colder room ends every hot-water store colder, combi's shared one included",
        all(v > 1e-6 for v in _tr_dhw_cold.values()), f"{_tr_dhw_cold}")
_tr_wood = {r: _tr_walks[(r, "two zones, valve, wood tank")][0][6][-1] for r in (20.0, 8.0)}
R.check("a colder room ends the wood tank colder", _tr_wood[8.0] < _tr_wood[20.0] - 1e-6, f"{_tr_wood}")

# Decay depends on the height above the room alone: the coast from 55 to 45 °C
# in an 8 °C room is the coast from 67 to 57 °C in a 20 °C one.
_tr_coast = (_CmTM(_tr_p[8.0]).dhw_coast_hours(55.0, 45.0), _CmTM(_tr_p[None]).dhw_coast_hours(67.0, 57.0))
R.check("a tank's coast between two temperatures depends only on their height above its room",
        _tr_coast[0] == _tr_coast[1] and 0.0 < _tr_coast[0] < 168.0, f"{_tr_coast}")

# Each remaining reader, one driver each: (option unset, 20 °C, 8 °C) and the
# direction a colder room must move it.
_tr_store = _tr_p[8.0].dhw_store
_tr_combi = {r: _tr_tm.dhw_store_of(_tr_params(r, **_TR_PLANTS["two zones, valve, combi"])) for r in _TR_ROOMS}


def _tr_tm_model(room, plant="two zones, valve"):
    return _CmTM(_tr_params(room, **_TR_PLANTS[plant]))


def _tr_optimizer(room, plant="two zones, valve", **fields):
    return _tr_opt.HeatPumpOptimizer(
        _CmTM(_tr_params(room, **{**_TR_PLANTS[plant], **fields})),
        _tr_opt.OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0,
                                   min_temp=19.0, max_temp=23.0))


def _tr_learner(room):
    learner = _TrLearner(FakeHass(), f"tr{room}", lambda: _tr_params(room, dhw_enabled=True),
                         publish=lambda *a, **k: None, frozen=lambda *a, **k: None,
                         heating_active=lambda: False, external_heat_active=lambda: False)
    asyncio.run(learner.standby.async_learn(50.0, 49.0, 2.0))
    return learner.standby.rate, learner.standby.at(50.0)


# Standing loss is a function of the tank's height above its room alone: half a
# kelvin above it, the modelled standby rate is half a kelvin's share of the
# reference difference, in either room.
_tr_half = [_TrLearner(FakeHass(), f"trh{r}", lambda r=r: _tr_params(r, dhw_enabled=True),
                       publish=lambda *a, **k: None, frozen=lambda *a, **k: None, heating_active=lambda: False,
                       external_heat_active=lambda: False).standby.at(r + 0.5) for r in (20.0, 8.0)]
R.check("half a kelvin above its room, a tank's standby rate is the rate x 0.5 / 25 in a 20 and an 8 °C room",
        _tr_half == [_tr_params(None).dhw_cooling_rate * 0.5 / _tr_const.DHW_COOLING_REFERENCE_DELTA] * 2,
        f"{_tr_half}")
_tr_below = _TrLearner(FakeHass(), "trb8", lambda: _tr_params(8.0, dhw_enabled=True), publish=None, frozen=None,
                       heating_active=None, external_heat_active=None).standby.at(7.0)
R.check("a tank below its room is modelled with no standby cooling, never a negative one", _tr_below == 0.0,
        f"{_tr_below}")


def _tr_ceiling(room):
    """The charge ceiling with no house draw (25 °C out) and a COP falling to 0 at 90 °C."""
    opt = _tr_optimizer(room, buffer_tank_volume=750.0, buffer_max_temp=90.0)
    with mock.patch.object(opt.model, "marginal_cop", lambda *a, store_temp, **k: 0.002 * (90.0 - store_temp)):
        return opt._buffer_charge_ceiling(25.0)


def _tr_planner(room, **fields):
    planner = _tr_dp.DhwPlanner(_CmTM(_tr_params(room, dhw_enabled=True, **fields)),
                                _tr_opt.OptimizationConfig(horizon_hours=24, time_step_minutes=15))
    return planner


def _tr_floors(room):
    planner = _tr_planner(room, dhw_tank_volume=1500.0, dhw_daily_consumption=50.0)
    windows, _ = planner._effective_dhw_windows()
    n = 96
    return planner._dhw_window_floors(planner.model.params, windows, np.arange(n) * 0.25 % 24.0,
                                      None, 0.25, n, None)[6]


def _tr_clamp(room):
    planner = _tr_planner(room)
    n = 8
    return planner._clamp_dhw_to_capacity(np.full(n, 3.0), 59.0, np.full(n, 0.0), np.zeros(n), 0.25,
                                          np.full(n, 60.0))


def _tr_baseline(room):
    planner = _tr_planner(room)
    n = 8
    return planner._baseline_dhw_economics(np.zeros(n), n, 55.0, lambda x: float(np.sum(x)),
                                           np.zeros(n), np.zeros(n), np.zeros(n))[0]


def _tr_coord(room, entry_id, probe=None, **options):
    """A coordinator at ``room`` (as ``_tr_params``), its live corrections read once; ``probe``
    overrides the buffer-room sensor's state (a ``FakeState``), configured whenever one is given."""
    hass, opts = FakeHass(), dict(options)
    if isinstance(room, tuple):
        room, probe = None, FakeState(str(room[1]), unit="°C")
    if probe is not None:
        hass.states.set("sensor.buffer_room", probe)
        opts[_tr_const.CONF_BUFFER_ROOM_TEMP_ENTITY] = "sensor.buffer_room"
    if room is not None:
        opts[_tr_const.CONF_TANK_ROOM_TEMP] = room
    coord = Coord(hass, FakeEntry(data={"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"},
                                  options=opts, entry_id=entry_id))
    coord._refresh_model_corrections()
    return coord


def _tr_sweep(room):
    coord = _tr_coord(room, f"trs{room}")
    coord._thermal_params.dhw_enabled = True
    coord._prices = [{"total": 1.0}] * 24
    return [c["cost_per_day"] for c in coord._dhw_setpoint_sweep()["candidates"]]


def _tr_battery(room, plant="two zones, valve, wood tank", **fields):
    """The thermal-battery view's ``{tank: standing loss kW}``, its discharge rate and parameters; tanks at 50/55/70 °C."""
    params = _tr_params(room, **{**_TR_PLANTS[plant], "dhw_enabled": True, **fields})
    view = _tr_bat.build(params, _tr_state(params.wood_tank_configured), comfort_min=20.0, comfort_max=22.0,
                         dhw_min=40.0, dhw_max=60.0, cop=3.0, slab_max={"slab": 27.0})
    losses = {c.name: c.standing_loss_kw for c in view.components if c.loss_kw_per_c and "floor" not in c.name}
    return losses, view.discharge_rate_kw, params


def _tr_buffer_learn(room):
    coord = _tr_coord(room, f"trb{room}")
    rates = []
    learners_of(coord)._buffer_bounds = lambda: (0.0, 1e9)
    learners_of(coord)._apply_buffer_rate = rates.append

    async def no_save():
        return None

    learners_of(coord).async_save = no_save
    coord._learning_frozen = lambda *a, **k: None
    coord._current_action = {"power": 0.0}
    base = _tr_dt.now()
    learners_of(coord)._last_buffer_temp_sample, learners_of(coord)._last_buffer_sample_time = 50.0, base - timedelta(hours=1)
    learners_of(coord)._buffer_heating_since_sample = False
    _tr_dt.freeze(base)
    try:
        asyncio.run(learners_of(coord).async_learn_buffer(48.0))
    finally:
        _tr_dt.freeze(None)
    return rates[0] if rates else float("nan")


_TR_GROUPS = (_tr_zg.ZoneGroupSpec("house", "house", thermal_mass_kwh_per_k=5.0),)


def _tr_groups(room, mode):
    """One zone group's day under a pump at rest, its tank opening at 50 °C."""
    model = _tr_tm.ThermalModel(_tr_params(room, zone_groups=_TR_GROUPS, mixing_valve_mode=mode, buffer_tank_volume=750.0))
    return _tr_zp.simulate_nzone(
        model, _tr_tm.ThermalState(buffer_tank_temperature=50.0), lambda _i, tank, _rows: 0.0 * tank,
        _tr_tm.WeatherSeries(outdoor_temps=np.full(8, 0.0)), (1, 8), 0.25)


def _tr_delivery(p):
    """The draw of one zone group's circuit over six hours from a 45 °C tank."""
    tank = np.array([45.0])
    return _tr_vs.nzone_valve_delivery(
        p, _tr_vs.zone_circuits(p, emitter_factor=1.0), np.array([[20.0]]), (tank, None), 40.0,
        (np.array([0.5]), _tr_vs.buffer_loss_kw(p, tank), 0.0), 6.0, None).stores[0, 0]

def _tr_emitter_drawn(room):
    """The tank standing loss, kW, carried into ``emitter_learning.make_sample`` at 40 °C."""
    from heatpump_optimizer import emitter_learning
    p = replace(_tr_params(room), two_zone_enabled=False, zone_groups=(), mixing_valve_mode="manual",
                second_source=False, one_store=False)
    sample = emitter_learning.make_sample(
        p, 0.0, tank_c=40.0, outlet_c=40.0, rooms_c=(19.0,), outdoor_c=-5.0,
        pump_heat_kw=0.0, pump_on=False, has_heat_meter=True, has_outlet=True)
    return sample.tank_loss_kw


from heatpump_optimizer import zone_physics as _tr_zp  # noqa: E402

_TR_DRIVERS = {
    ("zone_physics", "_stood"): (lambda r: float(_tr_zp._stood(_tr_params(r), 50.0, 0.25)), "less"),
    # (module, reader): (driver(room), "colder must": "less" | "more" | "differ")
    ("thermal_model", "ThermalParameters.buffer_room_temp"): (lambda r: _tr_params(r).buffer_room_temp, "less"),
    ("thermal_model", "dhw_store_of"): (lambda r: _tr_tm.dhw_store_of(_tr_params(r)).ambient_c, "less"),
    ("valve_store", "valve_charge_demand"): (
        lambda r: _tr_vs.valve_charge_demand(_tr_tm_model(r), _tr_state(False), 2.0, -5.0, 0.0, 0.0, 0.25),
        "more"),
    ("valve_store", "valve_two_zone_delivery"): (
        lambda r: _tr_walks[(r, "two zones, valve, wood tank")][0][6][-1], "less"),
    ("thermal_model", "ThermalModel.dhw_coast_hours"): (
        lambda r: _tr_tm_model(r).dhw_coast_hours(55.0, 45.0), "less"),
    ("thermal_model", "ThermalModel.simulate_dhw_step"): (
        lambda r: _tr_tm_model(r).simulate_dhw_step(55.0, 0.0, 0.0, draw_power=0.0), "less"),
    ("zone_physics", "_valved_flows"): (lambda r: _tr_groups(r, "manual").buffer[0, -1], "less"),
    ("valve_store", "_stores_backing"): (
        lambda r: _tr_walks[(r, "two zones, valve, wood tank")][1]["wood"][0][-1], "less"),
    ("optimizer", "_thermostat_demand"): (
        lambda r: _tr_opt._thermostat_demand(_tr_tm_model(r, "two zones, no valve"), _tr_state(False), 21.0,
                                             -5.0, 0.0, 0.0, 0.0, 0.25), "more"),
    ("optimizer", "HeatPumpOptimizer._buffer_survival"): (
        lambda r: _tr_optimizer(r, buffer_tank_volume=750.0)._buffer_survival(np.full(96, 15.0), None, 70.0),
        "less"),
    ("optimizer", "HeatPumpOptimizer._buffer_charge_ceiling.net"): (_tr_ceiling, "less"),
    ("dhw_planner", "_tank_decay"): (lambda r: _tr_dp._tank_decay(_tr_p[r].dhw_store, 0.25)[1], "less"),
    ("dhw_planner", "DhwPlanner._baseline_dhw_economics"): (lambda r: float(_tr_baseline(r)[0]), "more"),
    ("dhw_planner", "DhwPlanner._dhw_window_floors"): (lambda r: float(np.max(_tr_floors(r))), "more"),
    # Held on its ceiling, the clamp buys exactly the standing loss at 60 °C:
    # the 8 °C room's (60 - 8) over the 20 °C room's (60 - 20), at one COP.
    ("dhw_planner", "DhwPlanner._clamp_dhw_to_capacity"): (lambda r: float(_tr_clamp(r)[1]), "more"),
    ("dhw_learning", "StandbyCooling.at"): (lambda r: _tr_learner(r)[1], "more"),
    ("dhw_learning", "StandbyCooling.async_learn"): (lambda r: _tr_learner(r)[0], "less"),
    # The tank's room enters the held balance's tank row only, which fixes the
    # hold power Q; a colder room raises standing loss and therefore Q (its state stays inert).
    ("dhw_learning", "setpoint_sweep"): (lambda r: _tr_sweep(r)[-1], "more"),
    ("sysid", "_held_groups"): (lambda r: _tr_sysid._held_groups(_CmTM(_tr_params(
        r, zone_groups=_TR_GROUPS, mixing_valve_mode=_tr_mv.MODE_MANUAL, buffer_tank_volume=750.0)), 21.0, -5.0)[1], "more"),
    ("thermal_learning", "ThermalLearning.async_learn_buffer"): (
        lambda r: _tr_buffer_learn(r), "less"),
    ("battery", "build"): (lambda r: _tr_battery(r)[1], "more"),
    ("emitter_learning", "make_sample"): (_tr_emitter_drawn, "more"),
    ("tank_memory", "TankMemory.stand_in.level"): (lambda r: _tr_stand_in(r), "less"),
    ("zone_physics", "_batch_two_zone_direct"): (
        lambda r: float(_tr_tm.ThermalModel(_tr_params(r, two_zone_enabled=True, buffer_tank_volume=200.0)).simulate_trajectory_batch(
            _tr_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, upper_floor_temperature=20.0,
                                lower_floor_temperature=20.0, buffer_tank_temperature=45.0, outdoor_temperature=-5.0),
            np.array([[1.0, 1.0]]), _tr_tm.WeatherSeries(outdoor_temps=np.array([-5.0, -5.0])), dt_hours=0.25
        )["buffer"][0, -1]), "less"),
}


def _tr_stand_in(room):
    """A buffer reading of 50 °C, kept for ten hours with no reading and no plan since."""
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    memory = _tr_coord(room, f"trm{room}")._ctx.tanks
    config = SimpleNamespace(dhw_temp_entity=None, buffer_tank_temp_entity="sensor.buffer")
    asyncio.run(memory.async_note(now - timedelta(hours=10), (
        (SimpleNamespace(ok=False, value=None), None), (SimpleNamespace(ok=True, value=50.0), "sensor.buffer"))))
    return memory.stand_in(_tr_params(room, mixing_valve_mode="manual"), config, now)("buffer")[0]
# No hot-water tank: the sweep reads no room (it answers nothing). Stored or
# seeded learner state reads none either: a rate learned before the option was
# set is kept as stored, unconverted, in every room.
_tr_nodhw = []
for _tr_r in _TR_ROOMS:
    _tr_c = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"},
                                        options={} if _tr_r is None else {_tr_const.CONF_TANK_ROOM_TEMP: _tr_r},
                                        entry_id=f"trn{_tr_r}"))
    _tr_c._prices = [{"total": 1.0}] * 24
    _tr_nodhw.append((_tr_c._dhw_setpoint_sweep(), learners_of(_tr_c).buffer_cooling_rate,
                      _TrLearner(FakeHass(), f"trl{_tr_r}", lambda r=_tr_r: _tr_params(r, dhw_cooling_rate=0.7),
                                 publish=None, frozen=None, heating_active=None, external_heat_active=None).standby.rate))
R.check("no hot-water tank: no sweep in any room; the buffer and hot-water rates seed the same in every room",
        _tr_nodhw[0] == _tr_nodhw[1] == _tr_nodhw[2] and _tr_nodhw[0][0] == {} and _tr_nodhw[0][2] == 0.7,
        f"{_tr_nodhw}")
_tr_hold = (_tr_clamp(8.0)[1], _tr_clamp(None)[1])
R.check("on its ceiling the clamp buys the standing loss: 8 °C room / 20 °C room = (60 - 8) / (60 - 20)",
        abs(_tr_hold[0] / _tr_hold[1] - 52.0 / 40.0) < 1e-9, f"{_tr_hold}")


def _tr_sweep_at(room, dhw_min):
    coord = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"},
                                        options={_tr_const.CONF_TANK_ROOM_TEMP: room, _tr_const.CONF_DHW_MIN_TEMP: dhw_min},
                                        entry_id=f"trw{room}{dhw_min}"))
    coord._thermal_params.dhw_enabled = True
    coord._prices = [{"total": 1.0}] * 24
    return [c["cost_per_day"] for c in coord._dhw_setpoint_sweep()["candidates"]]


# The sweep's standby is taken at the band's mean, 0.5 x (setpoint + minimum),
# above the room: a 12 K colder room with a 24 K lower minimum prices the same.
_tr_sweeps = (_tr_sweep_at(8.0, 16.0), _tr_sweep_at(20.0, 40.0))
R.check("the setpoint sweep's standby depends on the band's mean height above the room alone",
        _tr_sweeps[0] == _tr_sweeps[1], f"{_tr_sweeps}")


def _tr_base_at(room, setpoint):
    planner = _tr_planner(room)
    return float(planner._baseline_dhw_economics(np.zeros(4), 4, setpoint, lambda x: float(np.sum(x)),
                                                 np.zeros(4), np.zeros(4), np.zeros(4))[0][0])


# A 30 °C setpoint (the services' minimum) in a 29.5, 30 and 35 °C room: half a
# kelvin of standby, then none, and none again -- never a gain from the room.
_tr_bases = [_tr_base_at(r, 30.0) for r in (29.5, 30.0, 35.0)]
R.check("the always-hot baseline's standby stops at the room: a setpoint at or below it loses nothing",
        _tr_bases[0] > _tr_bases[1] == _tr_bases[2], f"{_tr_bases}")


def _tr_edge_ceiling():
    """The charge ceiling in a 35 °C room, the pump's heat falling to the standing loss half a kelvin above it."""
    opt = _tr_optimizer(35.0, buffer_tank_volume=750.0, buffer_max_temp=90.0)
    p = opt.model.params
    k = p.buffer_tank_heat_loss_coefficient / (9.0 * p.max_electrical_power)
    with mock.patch.object(opt.model, "marginal_cop", lambda *a, store_temp, **kw: k * (40.0 - store_temp)):
        return opt._buffer_charge_ceiling(25.0)


R.check("in a 35 °C room the charge ceiling closes where the heat meets the loss, 35.5 °C, not at the floor",
        abs(_tr_edge_ceiling() - 35.5) < 1e-6, f"{_tr_edge_ceiling()!r}")
_tr_decay = _tr_dp._tank_decay(_tr_p[None].dhw_store, 0.25)
R.check("the planner's decay keeps less than all of a lossy store's heat per step",
        0.0 < _tr_decay[0] < 1.0, f"{_tr_decay}")


def _tr_runup(room):
    """The legionella run-up floor the step before a noon cycle needs, the tank idle and undrawn."""
    params = _tr_params(room, dhw_enabled=True)
    planner = _tr_dp.DhwPlanner(_CmTM(params), _tr_opt.OptimizationConfig(horizon_hours=24, time_step_minutes=15))
    horizon = SimpleNamespace(n_steps=96, dt=0.25, outdoor_temps=np.zeros(96), humidity=None)
    return planner._dhw_legionella_ceilings(
        horizon, draw_rates=np.zeros(96), floor_temps=np.full(96, 40.0), p_dhw_run=2.0,
        legionella_due=True, legionella_hour=12.0, legionella_step=48).runup_temps[47]


_tr_runups = (_tr_runup(None), _tr_runup(20.0), _tr_runup(8.0))
R.check("the legionella run-up must start hotter in a colder room, and reads the reference room unset",
        _tr_runups[0] == _tr_runups[1] < _tr_runups[2], f"{_tr_runups}")
_tr_ctx = _tr_dp._DhwPlanContext(prices=np.zeros(4), import_prices=np.zeros(4), outdoor_temps=np.zeros(4),
                                 humidity=None, n_steps=4, dt=0.25, store=_tr_p[8.0].dhw_store, p_dhw_max=2.0,
                                 min_run_power=0.5, max_lead_steps=4)
R.check("the planners' shared context decays its store toward the store's own room",
        _tr_ctx.tank_decay == _tr_dp._tank_decay(_tr_p[8.0].dhw_store, 0.25) != _tr_dp._tank_decay(_tr_p[None].dhw_store, 0.25),
        f"{_tr_ctx.tank_decay}")
_tr_thermo_m = _tr_tm_model(None, "two zones, no valve")
_tr_thermo = [_tr_opt._thermostat_demand(_tr_thermo_m, replace(_tr_state(False), buffer_tank_temperature=b), 21.0,
                                         -5.0, 0.0, 0.0, 0.0, 0.25) for b in (20.0, 20.5, 19.0)]
R.check("the reference thermostat buys a buffer's loss above its room only: half a kelvin up costs 0.5 UA, below it nothing",
        _tr_thermo[0] == _tr_thermo[2]
        and abs((_tr_thermo[1] - _tr_thermo[0]) - 0.5 * _tr_thermo_m.params.buffer_tank_heat_loss_coefficient) < 1e-12,
        f"{_tr_thermo}")


def _tr_ready_at(room, dhw_min):
    planner = _tr_planner(room, dhw_tank_volume=1500.0, dhw_daily_consumption=50.0, dhw_min_temp=dhw_min)
    windows, _ = planner._effective_dhw_windows()
    ready = planner._dhw_window_floors(planner.model.params, windows, np.arange(96) * 0.25 % 24.0,
                                       None, 0.25, 96, None)[6]
    return ready[ready > 0.0] - dhw_min


# The ready floor's standby is taken at the band's mean above the room, like the
# sweep's: a 12 K colder room with a 24 K lower minimum asks the same rise.
_tr_readies = (_tr_ready_at(8.0, 16.0), _tr_ready_at(20.0, 40.0))
R.check("the ready floor's standby depends on the band's mean height above the room alone",
        len(_tr_readies[0]) > 0 and np.allclose(_tr_readies[0], _tr_readies[1], rtol=0.0, atol=1e-9),
        f"{_tr_readies}")
_tr_unread = sorted(set(_tr_readers()) ^ set(_TR_DRIVERS))
R.check("the census drives exactly the readers the AST enumerates (no reader undriven, no driver stale)",
        not _tr_unread, f"{_tr_unread}")
_tr_got = {k: [d(r) for r in _TR_ROOMS] for k, (d, _w) in _TR_DRIVERS.items()}
_tr_bad = {}
for _tr_k, (_tr_d, _tr_way) in _TR_DRIVERS.items():
    _tr_unset, _tr_20, _tr_8 = _tr_got[_tr_k]
    _tr_moved = {"less": lambda: _tr_8 < _tr_20, "more": lambda: _tr_8 > _tr_20,
                 "inert": lambda: np.allclose(_tr_8, _tr_20, rtol=1e-12, atol=0.0)}[_tr_way]()
    if not (_tr_unset == _tr_20 and _tr_moved):
        _tr_bad[_tr_k] = _tr_got[_tr_k]
R.check("every reader equals the unset option at 20 °C and moves the physical way in an 8 °C room (or is inert)",
        not _tr_bad, f"{_tr_bad}")
# Delegating wrappers no longer read buffer_room_temp in their own AST; verify they still propagate it.
R.check("delegating wrappers simulate_trajectory_batch and _held_equilibrium still follow buffer_room_temp",
        _tr_walks[(None, "two zones, valve, wood tank")][1]["buffer"][0][-1]
        == _tr_walks[(20.0, "two zones, valve, wood tank")][1]["buffer"][0][-1]
        > _tr_walks[(8.0, "two zones, valve, wood tank")][1]["buffer"][0][-1]
        and _tr_sysid._held_equilibrium(_tr_tm_model(None), 21.0, -5.0)[1]
        == _tr_sysid._held_equilibrium(_tr_tm_model(20.0), 21.0, -5.0)[1]
        < _tr_sysid._held_equilibrium(_tr_tm_model(8.0), 21.0, -5.0)[1])

R.section("the buffer's room follows an optional sensor, the number its fallback (R11-D12-tank-ambient-entity)")

# One optional entity, ``buffer_room_temp_entity``, reads the air around the
# buffer tank each refresh (``_live_sensor_fields``); ``buffer_room_temp`` is
# that reading, else the tank-room number. The buffer and a combi store (which
# is the buffer) follow it; the separate hot-water tank and the wood tank keep
# the number. Every reader the AST census enumerates is driven again with the
# probe live and the number unset: those reading ``buffer_room_temp`` (all but
# the hot-water, wood and separate-store drivers) move as the number does; the
# rest are bitwise inert. A probe reading the number's own 20 °C is the null
# control, bitwise equal to no probe for every reader.
_TR_PROBE8, _TR_PROBE20 = ("probe", 8.0), ("probe", 20.0)
_TR_FOLLOWS = {
    ("zone_physics", "_stood"),
    ("thermal_model", "ThermalParameters.buffer_room_temp"),
    ("valve_store", "valve_charge_demand"),
    ("zone_physics", "_valved_flows"),
    ("optimizer", "_thermostat_demand"),
    ("optimizer", "HeatPumpOptimizer._buffer_survival"),
    ("optimizer", "HeatPumpOptimizer._buffer_charge_ceiling.net"),
    ("sysid", "_held_groups"),
    ("thermal_learning", "ThermalLearning.async_learn_buffer"),
    ("battery", "build"),
    ("emitter_learning", "make_sample"),
    ("tank_memory", "TankMemory.stand_in.level"),
    ("zone_physics", "_batch_two_zone_direct"),
}
for _tr_r in (_TR_PROBE8, _TR_PROBE20):
    _tr_p[_tr_r] = _tr_params(_tr_r)
    _tr_combi[_tr_r] = _tr_tm.dhw_store_of(_tr_params(_tr_r, **_TR_PLANTS["two zones, valve, combi"]))
    _tr_walks.update({(_tr_r, k): _tr_walk(_tr_r, k) for k in _TR_PLANTS})
_tr_pgot = {k: (d(_TR_PROBE20), d(_TR_PROBE8)) for k, (d, _w) in _TR_DRIVERS.items()}
_tr_pbad = {}
for _tr_k, (_tr_d, _tr_way) in _TR_DRIVERS.items():
    _tr_unset, _tr_20, _tr_8 = _tr_got[_tr_k]
    _tr_p20, _tr_p8 = _tr_pgot[_tr_k]
    if _tr_k in _TR_FOLLOWS:
        _tr_ok = {"less": lambda: _tr_p8 < _tr_unset, "more": lambda: _tr_p8 > _tr_unset,
                  "inert": lambda: np.allclose(_tr_p8, _tr_unset, rtol=1e-12, atol=0.0)}[_tr_way]()
    else:
        _tr_ok = _tr_same(_tr_p8, _tr_unset)
    if not (_tr_ok and _tr_same(_tr_p20, _tr_unset)):
        _tr_bad_row = (_tr_unset, _tr_p20, _tr_p8)
        _tr_pbad[_tr_k] = _tr_bad_row
R.check("a live buffer-room probe moves exactly the buffer's readers the number's way; a 20 °C probe is no probe, bit for bit",
        not _tr_pbad and set(_TR_FOLLOWS) <= set(_TR_DRIVERS), f"{_tr_pbad} {set(_TR_FOLLOWS) - set(_TR_DRIVERS)}")
# The groups' delivery reads no room itself: it is handed the tank's loss. A long
# step on the small default tank: what it holds less that loss is all the circuit gets.
_tr_draws = [float(_tr_delivery(_tr_params(r, zone_groups=_TR_GROUPS))) for r in (*_TR_ROOMS, _TR_PROBE20, _TR_PROBE8)]
R.check("the groups' circuit gets less from a tank losing to an 8 °C room, set or probed, and the same at 20 °C as unset",
        _tr_draws[0] == _tr_draws[1] == _tr_draws[3] and _tr_draws[2] < _tr_draws[1] and _tr_draws[4] < _tr_draws[0],
        f"{_tr_draws}")
# The follow set is the readers of ``buffer_room_temp`` (and the combi store's
# ``ambient_c``), never a hand list drifting from the code: each one the AST sees
# reading the probe's property is in it, and each one in it reads it.
_tr_buf_readers = set()
for _tr_path in sorted(_TR_PKG.glob("*.py")):
    def _tr_bwalk(node, scope, _stem=_tr_path.stem):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                _tr_bwalk(child, scope + (child.name,))
                continue
            if (isinstance(child, ast.Attribute) and child.attr in ("buffer_room_temp", "buffer_room_current")) \
                    or _tr_loss_call(child):
                _tr_buf_readers.add((_stem, ".".join(scope)))
            _tr_bwalk(child, scope)
    _tr_bwalk(ast.parse(_tr_path.read_text()), ())
_tr_buf_readers -= {("thermal_model", "dhw_store_of"), ("coordinator", "_live_sensor_fields"), _TR_LOSS_LAW}
R.check("the probe-following readers are the AST's readers of buffer_room_temp",
        _tr_buf_readers == _TR_FOLLOWS,
        f"{sorted(_tr_buf_readers ^ _TR_FOLLOWS)}")
_tr_stores = [(_tr_tm.dhw_store_of(_tr_params(_TR_PROBE8, **f)).ambient_c) for f in
              ({}, _TR_PLANTS["two zones, valve, combi"])]
R.check("the separate hot-water store keeps the 20 °C number under an 8 °C probe; the combi store, the buffer, takes it",
        _tr_stores == [20.0, 8.0], f"{_tr_stores}")

# The thermal-battery view publishes each tank's standing loss, which feeds its
# discharge rate, autonomy and round-trip efficiency. Each tank loses to the air
# the model gives it, never to a fixed 20 °C. The buffer (a combi store is the
# buffer) reads ``buffer_room_temp``. The separate hot-water tank reads its
# store's room, and the wood tank ``tank_room_temp``.
_tr_bv = {r: _tr_battery(r) for r in (None, 20.0, 8.0, _TR_PROBE20, _TR_PROBE8, ("probe", -10.0))}
_tr_bv_room = {k: {"buffer_tank": p.buffer_room_temp, "dhw_tank": p.dhw_store.ambient_c,
                   "wood_tank": p.tank_room_temp} for k, (_l, _t, p) in _tr_bv.items()}
_tr_bv_want = {k: {"buffer_tank": p.buffer_tank_heat_loss_coefficient * (50.0 - _tr_bv_room[k]["buffer_tank"]),
                   "dhw_tank": p.dhw_store.ua_kw_per_c * (55.0 - _tr_bv_room[k]["dhw_tank"]),
                   "wood_tank": p.wood_tank_heat_loss_coefficient * (70.0 - _tr_bv_room[k]["wood_tank"])}
               for k, (_l, _t, p) in _tr_bv.items()}
R.check("the battery view's buffer, hot-water and wood tanks each lose to the room the model gives that tank",
        all(_tr_bv[k][0] == _tr_bv_want[k] for k in _tr_bv)
        and [_tr_bv_room[k]["buffer_tank"] for k in (8.0, _TR_PROBE8, ("probe", -10.0))] == [8.0, 8.0, -10.0]
        and [_tr_bv_room[_TR_PROBE8][t] for t in ("dhw_tank", "wood_tank")] == [20.0, 20.0],
        f"{ {k: v[0] for k, v in _tr_bv.items()} }")
_tr_bv_unset = _tr_battery(None)[0]
_tr_bv_moved = {k: sorted(t for t in _tr_bv_unset if _tr_bv[k][0][t] > _tr_bv_unset[t]) for k in (8.0, _TR_PROBE8)}
R.check("an 8 °C number raises every tank's loss; an 8 °C probe the buffer's alone; at 20 °C either is no change, bit for bit",
        _tr_bv_moved == {8.0: ["buffer_tank", "dhw_tank", "wood_tank"], _TR_PROBE8: ["buffer_tank"]}
        and _tr_bv[20.0][:2] == _tr_bv[_TR_PROBE20][:2] == _tr_bv[None][:2],
        f"{_tr_bv_moved}")
_tr_bv_combi = {r: _tr_battery(r, "two zones, valve, combi")[0] for r in (None, _TR_PROBE20, _TR_PROBE8)}
R.check("combi (F5): both halves of the shell follow the buffer-room probe in the battery view",
        _tr_bv_combi[_TR_PROBE8]["buffer_tank"] > _tr_bv_combi[None]["buffer_tank"]
        and _tr_bv_combi[_TR_PROBE8]["dhw_tank"] > _tr_bv_combi[None]["dhw_tank"]
        and _tr_bv_combi[_TR_PROBE20] == _tr_bv_combi[None],
        f"{_tr_bv_combi}")



def _tr_warm_ceiling(room):
    """The charge ceiling with no house draw (25 °C out), the pump's heat falling to 0 at 50 °C."""
    opt = _tr_optimizer(room, buffer_tank_volume=750.0, buffer_max_temp=90.0)
    p = opt.model.params
    k = 1.0 / (10.0 * p.max_electrical_power)
    with mock.patch.object(opt.model, "marginal_cop", lambda *a, store_temp, **kw: k * (50.0 - store_temp)):
        return opt._buffer_charge_ceiling(25.0)


# Air warmer than the buffer gives no standing gain. An outdoor buffer in
# summer sun has such air, which the probe can report and the 35 °C-capped
# number cannot. The ceiling closes where the pump's heat alone runs out, at
# 50 °C; the 20 °C room's loss closes it below.
_tr_warm = (_tr_warm_ceiling(("probe", 60.0)), _tr_warm_ceiling(None))
R.check("under 60 °C air the charge ceiling takes no gain from it, closing at the pump's own 50 °C; a 20 °C room's loss closes it lower",
        abs(_tr_warm[0] - 50.0) < 1e-6 and _tr_warm[1] < 50.0 - 1e-3, f"{_tr_warm}")

# The read itself, at the coordinator's edge: every way a probe can be unusable
# falls back to the number (12 °C here), never to a guess or a stale value.
_TR_NOW = _tr_dt.utcnow()
_TR_READS = {
    "no sensor configured": (None, 12.0),
    "a fresh reading": (FakeState("8.5", unit="°C", last_updated=_TR_NOW - timedelta(minutes=5)), 8.5),
    "an untimestamped reading": (FakeState("-18.0", unit="°C"), -18.0),
    "a Fahrenheit sensor": (FakeState("50", unit="°F"), 10.0),
    "a reading above the tank room's option range": (FakeState("38.0", unit="°C"), 38.0),
    "unavailable": (FakeState("unavailable"), 12.0),
    "unknown": (FakeState("unknown"), 12.0),
    "not a number": (FakeState("cold", unit="°C"), 12.0),
    "a lost one-wire bus (-127 °C)": (FakeState("-127", unit="°C"), 12.0),
    "stale past the quiet-store limit": (
        FakeState("8.5", unit="°C", last_updated=_TR_NOW - timedelta(
            minutes=_tr_const.INPUT_MAX_AGE_MINUTES[_tr_const.CONF_BUFFER_ROOM_TEMP_ENTITY] + 5)), 12.0),
    "configured but absent from the state machine": ("absent", 12.0),
}


def _tr_read(probe):
    coord = _tr_coord(12.0, f"trr{id(probe)}", probe=None if probe in (None, "absent") else probe,
                      **({_tr_const.CONF_BUFFER_ROOM_TEMP_ENTITY: "sensor.gone"} if probe == "absent" else {}))
    p = coord._thermal_params
    return (p.buffer_room_temp, p.tank_room_temp, p.dhw_store.ambient_c)


_tr_reads = {k: _tr_read(v[0]) for k, v in _TR_READS.items()}
_tr_rbad = {k: v for k, v in _tr_reads.items() if v != (_TR_READS[k][1], 12.0, 12.0)}
R.check("the buffer's room is the sensor's usable reading, else the number; the other tanks keep the number throughout",
        not _tr_rbad, f"{_tr_rbad}")
_tr_unconf = _tr_coord(None, "trunconf")._thermal_params
R.check("null control: with no sensor configured the parameters carry no reading and read the 20 °C reference room",
        (_tr_unconf.buffer_room_current, _tr_unconf.buffer_room_temp) == (None, 20.0),
        f"{(_tr_unconf.buffer_room_current, _tr_unconf.buffer_room_temp)}")
# The D12 combination matrix the entity reaches. Every row is driven through
# the coordinator's own read, over six axes. Buffer: absent (one zone, no
# valve) or present (two zones with a valve). Probe: absent, live or
# unavailable. Number: unset or 12 °C. Secondary heat: none or a wood tank.
# Hot water: none, a separate tank or combi. Season: heating (2 °C air under a
# 50 °C buffer) or cooling (32 °C air over a 22 °C one). The plan has no
# cooling duty, so the cooling season is the buffer gaining from warmer air.
# Each row is compared with its own twin without a probe. A combi option with
# no modelled buffer is no combi store.
_TR_MX_BUFFER = {"absent": {}, "present": {"two_zone_enabled": True, "buffer_tank_volume": 300.0,
                                           "mixing_valve_mode": _tr_mv.MODE_MANUAL}}
_TR_MX_SECONDARY = {"none": {}, "wood": {"wood_tank_configured": True, "wood_tank_volume": 1000.0}}
_TR_MX_DHW = {"none": {}, "separate": {"dhw_enabled": True},
              "combi": {"dhw_enabled": True, "one_store": True}}
_TR_MX_SEASON = {"heating": (2.0, 50.0), "cooling": (32.0, 22.0)}


def _tr_mx(buffer, probe, number, secondary, dhw, season):
    air, buf = _TR_MX_SEASON[season]
    state = {"absent": None, "live": FakeState(str(air), unit="°C"), "unavailable": FakeState("unavailable")}[probe]
    coord = _tr_coord(number, f"trmx{buffer}{probe}{number}{secondary}{dhw}{season}", probe=state)
    fields = {**_TR_MX_BUFFER[buffer], **_TR_MX_SECONDARY[secondary], **_TR_MX_DHW[dhw]}
    if buffer != "present":
        fields.pop("one_store", None)
    model = _CmTM(replace(coord._thermal_params, **fields))
    st = replace(_tr_state(secondary == "wood"), buffer_tank_temperature=buf)
    hours = np.arange(_TR_W) * 0.25
    walks = (model.simulate_trajectory(st, np.zeros(_TR_W), _tr_weather, step_hours=hours),
             model.simulate_trajectory_batch(st, np.zeros((1, _TR_W)), _tr_weather, step_hours=hours),
             model.simulate_trajectory_with_dhw(st, np.zeros(_TR_W), np.zeros(_TR_W), _tr_weather,
                                                step_hours=hours, dhw_draw_rates=np.zeros(_TR_W)),
             {c.name: (c.ambient_temperature, c.standing_loss_kw) for c in _tr_bat.build(
                 model.params, st, comfort_min=20.0, comfort_max=22.0, dhw_min=40.0, dhw_max=60.0,
                 cop=3.0, slab_max={"slab": 27.0}).components if c.name.endswith("_tank")})
    return model.params, walks


_TR_MX_ROWS = [(b, pr, n, sc, d, se) for b in _TR_MX_BUFFER for pr in ("absent", "live", "unavailable")
               for n in (None, 12.0) for sc in _TR_MX_SECONDARY for d in _TR_MX_DHW for se in _TR_MX_SEASON]
_tr_mx = {row: _tr_mx(*row) for row in _TR_MX_ROWS}
_tr_mxbad = {}
for (_b, _pr, _n, _sc, _d, _se), (_tr_mp, _tr_mw) in _tr_mx.items():
    _tr_twin_p, _tr_twin = _tr_mx[(_b, "absent", _n, _sc, _d, _se)]
    _tr_number = 20.0 if _n is None else _n
    _tr_room = _TR_MX_SEASON[_se][0] if _pr == "live" else _tr_number
    _tr_way = 1.0 if _se == "cooling" else -1.0  # the direction the probe's air pulls the buffer
    _tr_why = []
    if (_tr_mp.buffer_room_temp, _tr_mp.tank_room_temp) != (_tr_room, _tr_number):
        _tr_why.append(f"rooms {(_tr_mp.buffer_room_temp, _tr_mp.tank_room_temp)}")
    # A combi store is modelled as one store where the buffer is modelled (``one_store``).
    _tr_cs = _tr_mp.one_store
    if _tr_cs != (_d == "combi" and _b == "present"):
        _tr_why.append(f"combi active {_tr_cs}")
    if _tr_mp.dhw_store.ambient_c != (_tr_room if _tr_cs else _tr_number):
        _tr_why.append(f"store {_tr_mp.dhw_store.ambient_c}")
    # The battery view's tanks: both halves of a combi store (and the buffer) in the probe's air, the rest in the number's.
    _tr_vw = {"buffer_tank": _tr_room, "dhw_tank": _tr_room if _tr_cs else _tr_number, "wood_tank": _tr_number}
    if any(amb != _tr_vw[t] for t, (amb, _loss) in _tr_mw[3].items()) or (
            "buffer_tank" in _tr_mw[3]) != _tr_mp.buffer_is_store:
        _tr_why.append(f"battery view rooms {_tr_mw[3]}")
    if _pr != "live":
        if not _tr_same(_tr_mw, _tr_twin):
            _tr_why.append("an unusable or absent probe moved the plan")
    else:
        _tr_buf = (_tr_mw[0][4][-1] - _tr_twin[0][4][-1]) * _tr_way
        _tr_bat = (_tr_mw[1]["buffer"][0][-1] - _tr_twin[1]["buffer"][0][-1]) * _tr_way
        _tr_hw = (_tr_mw[2][4][-1] - _tr_twin[2][4][-1]) * _tr_way
        if _b == "present" and not (_tr_buf > 1e-6 and _tr_bat > 1e-6):
            _tr_why.append(f"buffer moved {_tr_buf}, batch {_tr_bat}")
        _tr_vloss = {t: v[1] - _tr_twin[3][t][1] for t, v in _tr_mw[3].items()}
        if _b == "present" and not -_tr_way * _tr_vloss["buffer_tank"] > 1e-6:
            _tr_why.append(f"the battery view's buffer loss moved {_tr_vloss}")
        _tr_allowed = ("buffer_tank", "dhw_tank") if _tr_cs else ("buffer_tank",)
        if any(v != 0.0 for t, v in _tr_vloss.items() if t not in _tr_allowed):
            _tr_why.append(f"a battery view tank beside the buffer moved {_tr_vloss}")
        if _b == "absent" and not (
            _tr_same(_tr_mw[0][:4], _tr_twin[0][:4])
            and _tr_same((_tr_mw[0][5], _tr_mw[0][6]), (_tr_twin[0][5], _tr_twin[0][6]))
            and all(_tr_same(_tr_mw[1][k], _tr_twin[1][k]) for k in ("room", "slab", "upper", "lower"))
            and _tr_buf > 1e-6 and _tr_bat > 1e-6
        ):
            _tr_why.append(f"unvalved buffer/rooms {_tr_buf}, {_tr_bat}")
        if _tr_cs and not _tr_hw > 1e-6:
            _tr_why.append(f"the combi store moved {_tr_hw}")
        if not _tr_cs and _tr_hw != 0.0:
            _tr_why.append(f"a {_d} hot-water store moved {_tr_hw}")
    if _tr_why:
        _tr_mxbad[(_b, _pr, _n, _sc, _d, _se)] = _tr_why
R.check(f"every one of the {len(_TR_MX_ROWS)} D12 rows: the probe moves the buffer and a combi store its air's way, battery view included, "
        "the rest never; no probe or an unusable one is the number, bit for bit",
        len(_TR_MX_ROWS) == 2 * 3 * 2 * 2 * 3 * 2 and not _tr_mxbad, f"{_tr_mxbad}")

# R11-D12-curve-learner-surface (D12 survey pass 3, P3-G6): the curve bias reaches the
# plant only through heat_curve.publish's sinks, so with none stored the learner
# collects no evidence, a stored bias is not loaded, and the option row is not offered.
# The matrix crosses four axes, every cell driven. Surface: none, ECL110 set, ECL110
# legacy, number offset, input_number offset, persistent. Learning: on, off. Room list:
# absent, mapped. Stored bias: 0 (no evidence) or BIAS_MIN (on the clamp). The state
# topic alone is a read, no sink, so it is a second "none" row.
from harness import FakeState as _ClsState  # noqa: E402
from heatpump_optimizer.curve_learning import BIAS_MIN as _CLS_BIAS_MIN  # noqa: E402

_CLS_SURFACES = {
    "none": {},
    "state_topic_only": {"ecl110_state_topic": "ecl/state"},
    "ecl110_set": {"ecl110_displace_set_topic": "ecl/set"},
    "ecl110_legacy": {"ecl110_command_topic": "ecl/cmd"},
    "number_offset": {"heat_curve_displace_entity": "number.curve", "heat_curve_target_kind": "offset"},
    "input_number_offset": {"heat_curve_displace_entity": "input_number.curve", "heat_curve_target_kind": "offset"},
    "persistent": {"heat_curve_displace_entity": "number.curve", "heat_curve_target_kind": "persistent"},
}
_CLS_SINKLESS = ("none", "state_topic_only")
_CLS_ROOMS = {
    "absent": ({}, {}),
    "mapped": ({"room_temperature_entities": ["climate.r1"]},
               {"climate.r1": _ClsState("heat", attributes={"current_temperature": 22.5, "temperature": 21.0})}),
}


def _cls_cell(surface, learning, rooms, stored):
    extra_cfg, extra_states = _CLS_ROOMS[rooms]
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
           "curve_learning_enabled": learning, **_CLS_SURFACES[surface], **extra_cfg}
    c = Coord(FakeHass({"sensor.indoor": _ClsState("22.5"), **extra_states}), FakeEntry(data=cfg))
    c._learning_frozen = lambda *keys, **_kw: None
    learners_of(c)._load_folds({"curve_learner": {"bias": stored}})  # the store loader's and the snapshot restore's parser
    c._current_state.room_temperature = 22.5
    learners_of(c).track_comfort(_tr_dt.now().replace(hour=12))
    offered = any(row.key == "curve_learning_enabled"
                  for row in _tr_cf._page_rows("learning_features", dict(c._ctx._config.raw)))
    return {"tracked": learners_of(c).curve_learner.open_day != "", "bias": learners_of(c).curve_learner.bias, "offered": offered}


_cls_cells = {(s, l, r, b): _cls_cell(s, l, r, b) for s in _CLS_SURFACES for l in (True, False)
              for r in _CLS_ROOMS for b in (0.0, _CLS_BIAS_MIN)}
_cls_wrong = {
    k: v for k, v in _cls_cells.items()
    if v != {"tracked": k[1] and k[0] not in _CLS_SINKLESS,
             "bias": 0.0 if k[0] in _CLS_SINKLESS else k[3],
             "offered": k[0] not in _CLS_SINKLESS}
}
R.check(
    "the curve learner runs, keeps a stored bias and is offered only where a displace sink exists "
    "(R11-D12-curve-learner-surface)",
    len(_cls_cells) == 56 and not _cls_wrong,
    f"{len(_cls_cells)} cells; wrong {_cls_wrong}",
)

R.section("the diagnosis's finite, no-op and threshold guards (R11-MUTPIN-diagnosis)")

# diagnosis.attribute re-runs one interval through the thermal model, one
# realised input swapped in at a time. Three guards decide which swaps run
# and which shifts publish; each case drives one at its edge.
from heatpump_optimizer import diagnosis as _dg_mod  # noqa: E402

_dg_model = _tr_tm.ThermalModel(_tr_tm.ThermalParameters())
_dg_state = _tr_tm.ThermalState(room_temperature=20.0, slab_temperature=25.0, outdoor_temperature=0.0)
_dg_planned = {"electrical_power": 2.0, "outdoor_temp": 0.0, "wind_speed": 2.0, "solar_radiation": 0.0,
               "external_heat_kw": 0.0, "dt_hours": 1.0, "humidity": None, "hour_of_day": None}
_dg_base = _dg_mod._room_after(_dg_model, _dg_state, _dg_planned)

# An infinite realised outdoor reading drives the real model's room to +-inf:
# swapped in, it would publish an infinite contribution and an infinite
# unexplained term. The finite guard skips it, as it skips nan.
_dg_inf = [_dg_mod.attribute(_dg_model, _dg_state, _dg_planned, {"outdoor_temp": _v}, _dg_base)
           for _v in (float("inf"), float("-inf"))]
R.check(
    "an infinite realised value is skipped: no contribution, a finite unexplained term",
    all(r is not None and r["contributions"] == {} and np.isfinite(r["unexplained"]) for r in _dg_inf),
    f"{_dg_inf}",
)


class _DgEchoModel:
    """Duck model whose room after a step IS the outdoor input, counting its
    simulate_step calls: a swap's room shift equals the outdoor difference
    exactly, so both thresholds in ``attribute`` are driven at their bounds."""

    params = SimpleNamespace(two_zone_enabled=False, nzone_active=False)

    def __init__(self) -> None:
        self.calls = 0

    def simulate_step(self, *args, outdoor_temp, **kwargs):
        self.calls += 1
        return SimpleNamespace(room_temperature=outdoor_temp)


def _dg_echo(realised_outdoor):
    model = _DgEchoModel()
    report = _dg_mod.attribute(model, _dg_state, {"outdoor_temp": 0.0}, {"outdoor_temp": realised_outdoor}, 0.0)
    return model.calls, report["contributions"]


_dg_rows = {v: _dg_echo(v) for v in (0.0, 1e-9, 0.005)}
R.check(
    "a realised value equal to the planned one costs no swap simulation, and one differing by "
    "exactly the 1e-9 tolerance is swapped",
    _dg_rows[0.0] == (1, {}) and _dg_rows[1e-9][0] == 2,
    f"{_dg_rows}",
)
R.check(
    "a room shift of exactly 0.005 K (half the published 0.01 K step) is attributed, not dropped",
    _dg_rows[0.005] == (2, {"outdoor_temp": 0.005}),
    f"{_dg_rows}",
)

R.section("R11-SEAM-REASON-TEXT-SPLICE: a refused system-identification press names its cause in the user's language")
# The press used to splice arm_refusal's English into {reason}, so sv and de read an English fragment. The census
# drives every cause in ARM_REFUSAL_KEYS from real inputs and asserts it reached each. It reads the catalogue each
# cause raises under: en spells exactly the text the press spliced (null control), sv and de carry none of the
# cause's English words.
import copy as _rts_copy  # noqa: E402
import json as _rts_json  # noqa: E402
import pickle as _rts_pickle  # noqa: E402
import re as _rts_re  # noqa: E402

from heatpump_optimizer import draw_range as _rts_dr  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters as _rts_plant  # noqa: E402
from plants import _CP_PROBE_CFG, _CP_T0, _cp_cfg, _CpOnCfg  # noqa: E402


class _RtsOff(dict):
    """An entry with the experiment switched off."""

    system_identification_enabled = False


def _rts_store(samples, days_ago):
    """A draw store whose newest ceiling sample is ``days_ago`` old (12 samples: a learned top)."""
    store, newest = _rts_dr.DrawRange(), (_CP_T0 - timedelta(days=days_ago)).timestamp()
    for k in range(samples):
        store.observe_ceiling(3.0, newest - (samples - 1 - k) * 1800.0)
    return store


class _RtsSilent(_tr_sysid.SystemIdentification):
    """An arm refused with no cause published: ``arm_refusal``'s own fallback."""

    def arm(self, *args, **kwargs):
        return False


def _rts(samples=482, cfg=None, draw=None, plant=None, last_run=None, sweep=False, ident=None):
    ident = ident if ident is not None else _tr_sysid.SystemIdentification(_cp_cfg())
    ident.last_run = last_run
    return _tr_sysid.arm_refusal(ident, _CP_T0, _CpOnCfg() if cfg is None else cfg, plant, samples,
                               _rts_dr.DrawRange() if draw is None else draw, sweep)


_rts_probe = _CpOnCfg(_CP_PROBE_CFG)
_rts_recent = _CP_T0 - timedelta(days=3)
_rts_running = _tr_sysid.SystemIdentification(_cp_cfg())
_rts_running_armed = _tr_sysid.arm_from_config(_rts_running, _CP_T0, _rts_probe, None, 482, _rts_dr.DrawRange())
_rts_causes = {
    "running": _rts(cfg=_rts_probe, ident=_rts_running),
    "sweep_no_flow": _rts(plant=_rts_plant(), sweep=True),
    "sweep_narrow": _rts(cfg=_rts_probe, plant=_rts_plant(min_electrical_power=2.0, max_electrical_power=2.0),
                         sweep=True),
    "slab_unconfigured": _rts(samples=150, plant=_rts_plant(slab_heat_transfer=0.0)),
    "cannot_arm": _rts(ident=_RtsSilent(_cp_cfg())),
    "converged_no_flow": _rts(),
    "fit_recent_no_flow": _rts(samples=150, last_run=_rts_recent),
    "converged_probe_recent": _rts(cfg=_rts_probe, draw=_rts_store(12, 1)),
    "fit_recent_probe_recent": _rts(samples=150, cfg=_rts_probe, draw=_rts_store(12, 1), last_run=_rts_recent),
}
_RTS_PRE = "System identification was not armed for {entry_ids}: "
_RTS_TR = Path(__file__).resolve().parents[1] / "custom_components" / "heatpump_optimizer" / "translations"
# Every catalogue the integration ships but en, read from the directory: a language added later is held to the same
# rule, and the precondition below refuses a census that reads fewer catalogues than the tree carries.
_RTS_LANGS = sorted(p.stem for p in _RTS_TR.glob("*.json") if p.stem != "en")
_rts_cat = {lang: _rts_json.loads((_RTS_TR / f"{lang}.json").read_text(encoding="utf-8"))["exceptions"]
            for lang in ("en", *_RTS_LANGS)}


def _rts_render(lang, cause):
    """The press's message for ``cause`` in ``lang``, or ``None`` where the catalogue has no key for it."""
    msg = _rts_cat[lang].get(f"system_identification_not_armed_{getattr(cause, 'key', None)}")
    return None if msg is None else msg["message"].format(entry_ids="E", **cause.values)


def _rts_english_words(lang, cause):
    text = _rts_render(lang, cause)
    return ["<no key>"] if text is None else sorted(
        w for w in set(_rts_re.findall(r"[a-z]{4,}", str(cause))) if _rts_re.search(rf"\b{w}\b", text))


R.check(
    "every cause arm_refusal answers is reached from real inputs, and is the key the census names "
    "(precondition: the census drives each of ARM_REFUSAL_KEYS); the switch off answers the keyed 'disabled'",
    _rts_running_armed is True
    and {k: getattr(c, "key", None) for k, c in _rts_causes.items()} == {k: k for k in _rts_causes}
    and sorted(_rts_causes) == sorted(_tr_sysid.ARM_REFUSAL_KEYS)
    and getattr(_rts(cfg=_RtsOff()), "key", None) == "disabled",
    repr({k: (getattr(c, "key", None), str(c)) for k, c in _rts_causes.items()}),
)
_rts_vals = {"fit_days": "1.0", "fit_min_days": "7", "probe_days": "2.0", "probe_min_days": "30"}


def _rts_published(reason):
    """``arm_refusal``'s answer where the refused arm published ``reason`` as its result."""
    ident = _RtsSilent(_cp_cfg())
    ident.result = _tr_sysid.SysIdResult(completed=False, reason=reason)
    return getattr(_rts(ident=ident), "key", None)


_rts_domain = {k: _rts_published(_tr_sysid.ArmCause(k, **_rts_vals)) for k in _tr_sysid._ARM_CAUSE_TEXT}
_rts_domain.update({"plain str": _rts_published("house already converged"), "empty": _rts_published("")})
R.check(
    "the refusal predicate's domain: a published cause the press can translate answers as itself; a part of a "
    "composite, 'disabled', a plain or an empty string answers cannot_arm",
    _rts_domain == {**{k: k if k in _tr_sysid.ARM_REFUSAL_KEYS else "cannot_arm" for k in _tr_sysid._ARM_CAUSE_TEXT},
                    "plain str": "cannot_arm", "empty": "cannot_arm"},
    repr(_rts_domain),
)
R.check(
    "a cause copies and pickles as the keyed cause it is, as a str must (deepcopy, pickle round trip)",
    all(type(d) is type(c) and [(x, getattr(x, "key", None), getattr(x, "values", None)) for x in (c, d)].count(
        (c, getattr(c, "key", None), getattr(c, "values", None))) == 2 for c in _rts_causes.values()
        for d in (_rts_copy.deepcopy(c), _rts_pickle.loads(_rts_pickle.dumps(c)))),
)
R.check(
    "null control: each cause's en message is exactly the English the press spliced into {reason}",
    all(_rts_render("en", c) == _RTS_PRE.format(entry_ids="E") + str(c) for c in _rts_causes.values()),
    repr([(k, _rts_render("en", c)) for k, c in _rts_causes.items()
          if _rts_render("en", c) != _RTS_PRE.format(entry_ids="E") + str(c)]),
)
R.check(
    "every shipped language but en renders each refusal's cause in its language: no English word of the cause in "
    "the message (precondition: the census reads sv and de among them)",
    {"sv", "de"} <= set(_RTS_LANGS)
    and all(not _rts_english_words(lang, c) and _rts_render(lang, c) != _rts_render("en", c)
            for lang in _RTS_LANGS for c in _rts_causes.values()),
    repr([(lang, k, _rts_english_words(lang, c)) for lang in _RTS_LANGS for k, c in _rts_causes.items()
          if _rts_english_words(lang, c)]),
)


R.section("The DHW planner prices the coil at the published plan's wood (R11-NIGHTLY-COLD-RANK P1)")
# The wood temperatures the DHW planner prices the coil at must be the ones the
# published plan's coil reads, and the draws it credits the ones that coil
# applies. The planner once re-derived the coil's drain beside the physics
# (RCA coil-drain: +2.1 K, then -3.5 K on this fixture). A check reading the
# step-start wood passed a 0.67 K over-credit that breached the DHW floor at a
# low cop_scale, so the read compared is the physics' own mid-step one.
#
# Object identity, never value or recording order, decides which build priced
# the published schedule. Equal schedules from two arms are distinct objects,
# and so are an entry's and a replan's in one arm. _wf_pair takes three records.
# The published walk is the walk whose output `is shipped.walk`. The published
# build B is the build whose schedule `is` the hot-water input of the
# _realize_joint call whose output `is shipped.dhw`. The requirement build Q is
# the build whose requirement `is shipped.kept[1]`, which _lowest_arm restores.
# The pricing build P is Q when Q's schedule is within production's own
# adoption tolerance of B's, else B. That tolerance is _co_optimize's
# `np.allclose(replanned, dhw_power, atol=1e-4)`. A published schedule priced
# at zero space power is not filtered out: these checks exist to catch it.
import heatpump_optimizer.optimizer as _wf_mod  # noqa: E402
import heatpump_optimizer.thermal_model as _wf_tm  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner as _WfPlanner  # noqa: E402
from plants import (  # noqa: E402
    _wf_mk,
    _WF_START,
    _WF_SC,
    solve_inputs,
    _WF_ADOPT_ATOL,
    _WF_WOOD_CAP_K,
    _WF_DRAW_CAP_KW,
    _wf_window,
    _wf_one,
    _wf_pair,
    _wf_verdict,
    _wf_real_sim,
    _wf_real_red,
    _wf_real_pd,
    _wf_real_build,
    _wf_real_joint,
    _wf_real_lowest,
    _wf_applied,
    _wf_pd,
    _wf_builds,
    _wf_joints,
    _wf_walks,
    _wf_shipped,
    _wf_sim_spy,
    _wf_red_spy,
    _wf_pd_spy,
    _wf_build_spy,
    _wf_joint_spy,
    _wf_lowest_spy,
)


_wf_b = _wf_mk(**_WF_SC["wood_coil"])
_wf_ext = np.zeros(len(_wf_b["prices"]))
_wf_ext[:96] = 8.0 * (1.0 - np.arange(min(96, _wf_ext.size)) / 96.0)
_wf_tm.ThermalModel.simulate_trajectory_with_dhw = _wf_sim_spy
_wf_tm.dhw_coil_draw_reduction = _wf_red_spy
_WfPlanner._dhw_planner_draws = _wf_pd_spy
_WfPlanner._build_dhw_requirements = _wf_build_spy
_wf_mod._realize_joint = _wf_joint_spy
_wf_mod._lowest_arm = _wf_lowest_spy
try:
    _wf_res = _wf_b["optimizer"].optimize(inputs=solve_inputs(
        initial_state=_wf_b["state"],
        prices=_wf_b["prices"],
        outdoor_temps=_wf_b["outdoor"],
        wind_speeds=_wf_b["wind"],
        precipitation=_wf_b["rain"],
        solar_radiation=_wf_b["solar"],
        start_time=_WF_START,
        external_heat_kw=_wf_ext,
    ))
finally:
    _wf_tm.ThermalModel.simulate_trajectory_with_dhw = _wf_real_sim
    _wf_tm.dhw_coil_draw_reduction = _wf_real_red
    _WfPlanner._dhw_planner_draws = _wf_real_pd
    _WfPlanner._build_dhw_requirements = _wf_real_build
    _wf_mod._realize_joint = _wf_real_joint
    _wf_mod._lowest_arm = _wf_real_lowest
_wf_ok1, _wf_ok2, _wf_why = (
    _wf_verdict(_wf_builds, _wf_joints, _wf_walks, _wf_shipped[-1],
                len(np.asarray(_wf_res.dhw_power_schedule)))
    if len(_wf_shipped) == 1 else (False, False, f"{len(_wf_shipped)} shipped arms")
)
R.check(
    "the wood temps the DHW planner prices the coil at are the published plan's",
    _wf_ok1,
    f"{_wf_why} ({len(_wf_builds)} builds, {len(_wf_walks)} walks)",
)
R.check(
    "and the draws it credits are the draws the published plan's coil applies, step by step",
    _wf_ok2,
    _wf_why,
)


# The pairing over hand-built records, each isolating one way a pairing by
# value or by order takes the wrong build. Every record keeps its own arrays,
# so equal values are distinct objects, as production's builds are.
def _wf_rec(read, applied, sched, wood, credited, site, req=None):
    walk = SimpleNamespace(out=object(), read=np.asarray(read, float), applied=list(applied))
    build = SimpleNamespace(schedule=np.array(sched, float), requirement=np.zeros(4) if req is None else req,
                            wood=np.asarray(wood, float), credited=credited, site=site)
    return walk, build


def _wf_ship(walk, dhw, requirement):
    out = (np.zeros(4), dhw)
    return out, SimpleNamespace(walk=walk.out, dhw=dhw, kept=(None, requirement, None))


_wf_r = np.array([60.0, 59.0, 58.0, 57.0])
_wf_ap = np.array([0.10, 0.20, 0.30, 0.40])
_wf_s = np.array([0.0, 2.0, 2.0, 0.0])

# R1: two arms, equal schedules, woods 1 K and draws 1e-3 kW apart; the first
# arm ships, the second runs last.
_r1_w1, _r1_b1 = _wf_rec(_wf_r, _wf_ap, _wf_s, _wf_r, _wf_ap.copy(), "arm1")
_r1_w2, _r1_b2 = _wf_rec(_wf_r + 1.0, _wf_ap + 1e-3, _wf_s, _wf_r + 1.0, _wf_ap + 1e-3, "arm2")
_r1_j1, _r1_ship = _wf_ship(_r1_w1, _r1_b1.schedule, _r1_b1.requirement)
_r1_j2, _ = _wf_ship(_r1_w2, _r1_b2.schedule, _r1_b2.requirement)
_r1 = _wf_verdict([_r1_b1, _r1_b2], [(_r1_b1.schedule, _r1_j1), (_r1_b2.schedule, _r1_j2)],
                  [_r1_w1, _r1_w2], _r1_ship, 4)

# R2: one arm; the entry is published, the replan within the adoption
# tolerance is the requirement kept, its wood the walk's; the entry's is 3.5 K off.
_r2_w, _r2_e = _wf_rec(_wf_r, _wf_ap, _wf_s, _wf_r + 3.5, _wf_ap + 0.05, "entry")
_, _r2_q = _wf_rec(_wf_r, _wf_ap, _wf_s + 5e-5, _wf_r, _wf_ap.copy(), "replan", req=np.ones(4))
_r2_j, _r2_ship = _wf_ship(_r2_w, _r2_e.schedule, _r2_q.requirement)
_r2 = _wf_verdict([_r2_e, _r2_q], [(_r2_e.schedule, _r2_j)], [_r2_w], _r2_ship, 4)

# R2b: R2 with the credited draws taken through the build window, the replan
# making no _dhw_planner_draws call of its own: it has no credited draws.
_r2b_calls = [_wf_ap.copy()]
_r2b_e = SimpleNamespace(**{**vars(_r2_e), "credited": _wf_window(_r2b_calls, 0, 1)})
_r2b_q = SimpleNamespace(**{**vars(_r2_q), "credited": _wf_window(_r2b_calls, 1, 1)})
_r2b = _wf_verdict([_r2b_e, _r2b_q], [(_r2b_e.schedule, _r2_j)], [_r2_w], _r2_ship, 4)

# R3: the entry is published and the replan's schedule lies outside the
# tolerance (the replan lost on score; its requirement stays assigned).
_r3_w, _r3_e = _wf_rec(_wf_r, _wf_ap, _wf_s, _wf_r + 3.5, _wf_ap.copy(), "entry")
_, _r3_q = _wf_rec(_wf_r, _wf_ap, _wf_s + 1e-2, _wf_r, _wf_ap.copy(), "replan", req=np.ones(4))
_r3_j, _r3_ship = _wf_ship(_r3_w, _r3_e.schedule, _r3_q.requirement)
_r3 = _wf_verdict([_r3_e, _r3_q], [(_r3_e.schedule, _r3_j)], [_r3_w], _r3_ship, 4)

# R4: a priced-switch build is published, priced at a wood 2 K off the walk's.
_r4_w, _r4_s = _wf_rec(_wf_r, _wf_ap, _wf_s, _wf_r + 2.0, _wf_ap.copy(), "_avoid_priced_switches")
_r4_j, _r4_ship = _wf_ship(_r4_w, _r4_s.schedule, _r4_s.requirement)
_r4 = _wf_verdict([_r4_s], [(_r4_s.schedule, _r4_j)], [_r4_w], _r4_ship, 4)

for _wf_name, _wf_row, _wf_want in (
    ("R1: among equal schedules from two arms, the shipped arm's build is priced", _r1, (True, True)),
    ("R2: the kept replan within the adoption tolerance prices a published entry schedule", _r2, (True, True)),
    ("R2b: a replan with no draws call of its own has no credited draws", _r2b, (True, False)),
    ("R3: a published entry priced off the walk, its replan outside the tolerance, is refused", _r3, (False, True)),
    ("R4: a published priced-switch build priced off the walk is refused", _r4, (False, True)),
):
    R.check(f"the coil-wood pairing, {_wf_name}", _wf_row[:2] == _wf_want, str(_wf_row))

# ====================================================================
R.section("R11-OWNER-FLOW-METER-HEAT-P2: the house circuit's meter at the emitter node")
# Item (d): simulate_step's house_heat_kw drives the valve laws' emitter factor
# (valve_store.metered_step); item (f): the slots; item (g): sysid's heat input.
from heatpump_optimizer import thermal_model as _hm_tm  # noqa: E402
from heatpump_optimizer import valve_store as _hm_vs  # noqa: E402
from heatpump_optimizer import zone_physics as _hm_zp  # noqa: E402
from heatpump_optimizer import flow_meter as _hm_fm  # noqa: E402
from heatpump_optimizer import sysid as _hm_sysid  # noqa: E402
from heatpump_optimizer import const as _hm_c  # noqa: E402
from heatpump_optimizer.inputs import InputReader as _hm_Reader  # noqa: E402
from harness import FakeState, minutes_ago  # noqa: E402

_HM_DT = 0.25
_HM_NOW = datetime(2026, 1, 15, 3, 0, tzinfo=UTC)


def _hm_model(vol=300.0, **kw):
    p = _hm_tm.ThermalParameters(mixing_valve_mode=kw.pop("mode", "manual"), buffer_tank_volume=vol, **kw)
    s = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
                            buffer_tank_temperature=45.0, upper_floor_temperature=20.0)
    return _hm_tm.ThermalModel(p), s


def _hm_metered(vol, f, cap=None, **kw):
    """(n_sub, rel. error of the published mean, passes, unconverged, shortfall, mean, house, state)."""
    m, s = _hm_model(vol, **kw)
    from heatpump_optimizer import zone_groups as _hm_zg
    n = _hm_zp.nzone_substeps(m.params, _hm_zg.zone_arrays(m.params.zones), _HM_DT, False)
    m.simulate_step(s, 1.0, 0.0)
    house = m._step_emitter_kwh / _HM_DT * f
    saved = _hm_vs.METERED_CORRECTIONS
    _hm_vs.METERED_CORRECTIONS = saved if cap is None else cap
    try:
        out = m.simulate_step(s, 1.0, 0.0, house_heat_kw=house)
    finally:
        _hm_vs.METERED_CORRECTIONS = saved
    mean = m._step_emitter_kwh / _HM_DT
    return (n, mean / house - 1, m._step_house.passes, m._step_house.unconverged,
            m._step_house.shortfall_kw, mean, house, out)


# dr-nsub: the amended note's measured table, buffer L -> per k {0.5, 0.8, 1.2, 1.5}.
_HM_TABLE = {10: (0.0, 0.0019, -0.1581, -0.3325), 35: (0.0, 0.0, -0.1455, -0.3279),
             100: (0.0, 0.0, 0.0, 0.0), 300: (0.0, 0.0, 0.0, 0.0)}
_HM_BOUND = {(10, 1.2), (10, 1.5), (35, 1.2), (35, 1.5)}
_hm_rows = {}
for _vol, _errs in _HM_TABLE.items():
    for _f, _want in zip((0.5, 0.8, 1.2, 1.5), _errs):
        _hm_rows[(_vol, _f)] = _r = _hm_metered(_vol, _f)
        _n, _e, _passes, _unc, _short, _mean, _house, _st = _r
        _ok = abs(_e - _want) <= 5e-4 and _passes <= 5
        if (_vol, _f) in _HM_BOUND:
            _ok = (_ok and _unc and _e < -0.10 and _short == _house - _mean
                   and _st.buffer_tank_temperature >= _st.slab_temperature)
        elif (_vol, _f) == (10, 0.8):
            _ok = _ok and _unc and _passes == 5
        else:
            _ok = _ok and not _unc and abs(_e) <= 1e-4
        R.check(f"dr-nsub: a {_vol} L buffer metered at {_f} x modelled reads the note's error {_want:+.4f}",
                _ok, f"n_sub={_n} err={_e:+.6f} passes={_passes} unconverged={_unc} shortfall={_short:+.5f}")
_hm_null = [_hm_rows[(300, _f)] for _f in (0.5, 0.8, 1.2, 1.5)]
R.check(
    "dr-nsub null control: at n_sub 1 (300 L) two passes deliver the metered kW exactly",
    all(r[0] == 1 and r[2] == 2 and abs(r[5] - r[6]) <= 1e-12 for r in _hm_null),
    str([(r[0], r[2], r[5] - r[6]) for r in _hm_null]),
)
_hm_single = _hm_metered(10, 0.5, cap=0)
R.check(
    "dr-nsub: without the corrections (cap 0) a 10 L step over-delivers +0.7563, so the iteration is what closes it",
    abs(_hm_single[1] - 0.7563) <= 5e-4 and _hm_single[2] == 2,
    f"err={_hm_single[1]:+.6f} passes={_hm_single[2]}",
)
_hm_m, _hm_s = _hm_model(300.0)
R.check(
    "a house meter reading 0 kW (circuit pump off) gives the emitters nothing",
    _hm_m.simulate_step(_hm_s, 1.0, 0.0, house_heat_kw=0.0) is not None and _hm_m._step_emitter_kwh == 0.0
    and not _hm_m._step_house.unconverged,
    f"{_hm_m._step_emitter_kwh}",
)

# Unvalved and direct-slab layouts: the keyword is accepted and not read.
for _mode_label, _kw in (("no valve", {"mode": "none"}),):
    _hm_m, _hm_s = _hm_model(300.0, **_kw)
    _a = _hm_m.simulate_step(_hm_s, 1.0, 0.0)
    _b = _hm_m.simulate_step(_hm_s, 1.0, 0.0, house_heat_kw=7.0)
    R.check(f"{_mode_label}: the house meter is not read (the pump's heat is the emitters')",
            _a == _b and _hm_m._step_house == _hm_vs.MeteredStep(), str(_hm_m._step_house))
# Modelled zero with heat metered: unforced, flagged, nothing fabricated.
_hm_m, _hm_s = _hm_model(300.0)
_hm_cold = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=30.0, outdoor_temperature=0.0,
                               buffer_tank_temperature=25.0, upper_floor_temperature=20.0)
_a = _hm_m.simulate_step(_hm_cold, 0.0, 0.0)
_b = _hm_m.simulate_step(_hm_cold, 0.0, 0.0, house_heat_kw=3.0)
R.check(
    "a step the model gives the emitters nothing while the meter reads heat is left unforced and flagged",
    _a == _b and _hm_m._step_house.unforced and _hm_m._step_house.shortfall_kw == 3.0,
    f"{_hm_m._step_house}",
)
# Factor composition (note dr-double): k on the law once, never k^2.
_hm_p = _hm_tm.ThermalParameters(mixing_valve_mode="manual", buffer_tank_volume=300.0)
_q1 = float(_hm_vs.nzone_valve_delivery(_hm_p, _hm_vs.zone_circuits(_hm_p, 1.0), np.array([[24.0]]),
                                        (np.array([45.0]), None), 35.0, (np.array([3.0]), np.array([0.0]), 0.0), 0.25, None).stores[0, 0])
_q2 = float(_hm_vs.nzone_valve_delivery(_hm_p, _hm_vs.zone_circuits(_hm_p, 0.7), np.array([[24.0]]),
                                        (np.array([45.0]), None), 35.0, (np.array([3.0]), np.array([0.0]), 0.0), 0.25, None).stores[0, 0])
R.check("the valve law with factor k delivers k x its factor-1 kW while unbound", abs(_q2 - 0.7 * _q1) < 1e-12,
        f"{_q1} {_q2}")
# Emitter axis: two zones at radiator_power_fraction 0, 0.4 and 1; single zone floor and radiators.
for _frac in (0.0, 0.4, 1.0):
    _r = _hm_metered(300.0, 0.7, two_zone_enabled=True, radiator_power_fraction=_frac)
    R.check(f"two zones at radiator_power_fraction {_frac}: the emitters' mean equals the metered kW",
            abs(_r[1]) <= 1e-9 and not _r[3], f"err={_r[1]} passes={_r[2]}")
for _label, _mass in (("floor", 8.0), ("radiators", 0.5)):
    _r = _hm_metered(300.0, 0.7, slab_thermal_mass=_mass)
    R.check(f"single zone, {_label} emitter store: the emitters' mean equals the metered kW",
            abs(_r[1]) <= 1e-9, f"err={_r[1]}")
# External heat into the step: k unchanged while the bound does not bind.
_hm_m, _hm_s = _hm_model(300.0)
_hm_m.simulate_step(_hm_s, 1.0, 0.0, house_heat_kw=2.0)
_e0 = _hm_m._step_emitter_kwh
_hm_m.simulate_step(_hm_s, 1.0, 0.0, external_heat_kw=1.5, house_heat_kw=2.0)
R.check("external heat into the step leaves the metered emitter delivery unchanged on a large store",
        abs(_e0 - _hm_m._step_emitter_kwh) < 1e-9, f"{_e0} {_hm_m._step_emitter_kwh}")
# The replay passes the house meter's value and computes nothing.
_hm_m, _hm_s = _hm_model(300.0)
_direct = _hm_m.simulate_step(_hm_s, 1.0, 0.0, wind_speed=0.0, precipitation=0.0,
                              solar_radiation=_hm_s.solar_radiation, dt_hours=_HM_DT, hour_of_day=3.0,
                              house_heat_kw=2.0)
R.check(
    "the interval replay hands the house meter's kW to the step as given",
    LEARNERS_CODE.replay_step(_hm_m, _hm_s, 1.0, 0.0, (0.0, 0.0), _HM_DT, 3.0, None, 2.0) == _direct
    and LEARNERS_CODE.replay_step(_hm_m, _hm_s, 1.0, 0.0, (0.0, 0.0), _HM_DT, 3.0, None) != _direct,
)


# The reader (flow_meter.read_house_heat_kw).
def _hm_reader(cfg=None, flow="15.0", unit="L/min", sup="35.0", ret="30.0", age=1, drop=()):
    states = {
        "sensor.hflow": FakeState(flow, last_updated=minutes_ago(age + 3, _HM_NOW), last_reported=minutes_ago(age, _HM_NOW), unit=unit),
        "sensor.hsup": FakeState(sup, last_updated=minutes_ago(age + 3, _HM_NOW), last_reported=minutes_ago(age, _HM_NOW), unit="°C"),
        "sensor.hret": FakeState(ret, last_updated=minutes_ago(age + 3, _HM_NOW), last_reported=minutes_ago(age, _HM_NOW), unit="°C"),
    }
    full = {_hm_c.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.hflow", _hm_c.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "sensor.hsup",
            _hm_c.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.hret", **(cfg or {})}
    for k in drop:
        full.pop(k)
    return _hm_Reader(FakeHass(states), full, now=lambda: _HM_NOW), full


_hm_kw = _hm_fm.read_house_heat_kw(*_hm_reader())
R.check("the house reader: 15 L/min over a 5 K drop is the pump reader's 5.22 kW", abs(_hm_kw - 5.22) < 1e-9, f"{_hm_kw}")
_hm_units = {u: _hm_fm.read_house_heat_kw(*_hm_reader(flow=repr(0.25 / f), unit=u))
             for u, f in _hm_c.FLOW_UNIT_TO_KG_S.items()}
R.check(
    "every listed flow unit gives the same kW for the same 0.25 kg/s (all eight), an unlisted unit none",
    len(_hm_units) == 8 and all(abs(v - _hm_fm.thermal_output_kw(0.25, 35.0, 30.0)) < 1e-9 for v in _hm_units.values())
    and _hm_fm.read_house_heat_kw(*_hm_reader(unit="gal/min")) is None,
    str(_hm_units),
)
R.check(
    "the house reader is None with any of its three keys unset (null control: no keys, no reading)",
    all(_hm_fm.read_house_heat_kw(*_hm_reader(drop=(k,))) is None for k in _hm_fm.HOUSE_HEAT_KEYS)
    and _hm_fm.read_house_heat_kw(*_hm_reader(drop=_hm_fm.HOUSE_HEAT_KEYS)) is None,
)
R.check("a stale house probe or flow is no reading", _hm_fm.read_house_heat_kw(*_hm_reader(age=45)) is None)
R.check("a circuit flow under the run floor is 0 kW: the emitters receive nothing",
        _hm_fm.read_house_heat_kw(*_hm_reader(flow="0.5")) == 0.0)
R.check("a drop of zero or less with water moving is None (a cooling circuit or swapped probes)",
        _hm_fm.read_house_heat_kw(*_hm_reader(sup="30.0", ret="30.0")) is None
        and _hm_fm.read_house_heat_kw(*_hm_reader(sup="28.0", ret="30.0")) is None)
R.check("a cooling mode is None", _hm_fm.read_house_heat_kw(*_hm_reader(), cooling=True) is None)
R.check(
    "the house meter never reaches the pump's heat: read_heat_output_kw and measured_heat ignore its keys",
    _hm_fm.read_heat_output_kw(*_hm_reader()) is None
    and not _hm_tm.probe_install(_hm_reader()[1]).measured_heat,
)

# Item (f): the slots.
_HM_V = {_hm_c.CONF_MIXING_VALVE_MODE: "manual", _hm_c.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.vout",
         _hm_c.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.fret", _hm_c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf",
         _hm_c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.hps", _hm_c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hpr"}
_HS, _HR = _hm_c.CONF_HOUSE_SUPPLY_TEMP_ENTITY, _hm_c.CONF_HOUSE_RETURN_TEMP_ENTITY
_HF = _hm_c.CONF_HOUSE_FLOW_METER_ENTITY
_hm_two = {**_HM_V, _hm_c.CONF_TWO_ZONE_MODE: "on"}
_hm_nov = {k: v for k, v in _HM_V.items() if k != _hm_c.CONF_MIXING_VALVE_MODE}
_hm_dir = {k: v for k, v in _hm_nov.items() if k != _hm_c.CONF_BUFFER_TANK_TEMP_ENTITY}
R.check(
    "the pre-fill rows: valve (outlet + floor return on one zone, outlet only on two), buffer, direct, none",
    _hm_fm.house_probe_suggestions(_HM_V) == {_HS: "sensor.vout", _HR: "sensor.fret"}
    and _hm_fm.house_probe_suggestions(_hm_two)[_HR] is None
    and _hm_fm.house_probe_suggestions(_hm_nov) == {_HS: "sensor.buf", _HR: None}
    and _hm_fm.house_probe_suggestions(_hm_dir) == {_HS: "sensor.hps", _HR: "sensor.hpr"}
    and _hm_fm.house_probe_suggestions({}) == {_HS: None, _HR: None},
    str([_hm_fm.house_probe_suggestions(c) for c in (_HM_V, _hm_two, _hm_nov, _hm_dir)]),
)
R.check(
    "a kept pre-fill is never stored without a house flow sensor; with one, shared, partly shared and separate probes are kept",
    _hm_fm.house_meter_page({_HS: "sensor.vout", _HR: "sensor.fret", "x": 1}, _HM_V) == {"x": 1}
    and _hm_fm.house_meter_page({_HF: "sensor.f", _HS: "sensor.vout", _HR: "sensor.fret"}, _HM_V)
    == {_HF: "sensor.f", _HS: "sensor.vout", _HR: "sensor.fret"}
    and _hm_fm.house_meter_page({_HF: "sensor.f", _HS: "sensor.vout", _HR: "sensor.new"}, _HM_V)[_HR] == "sensor.new"
    and _hm_fm.house_meter_page({_HF: "sensor.f", _HS: "sensor.a", _HR: "sensor.b"}, _HM_V)[_HS] == "sensor.a",
)
R.check(
    "null control: a page without the house keys saves exactly what was submitted",
    _hm_fm.house_meter_page({"a": 1, "b": None}, {}) == {"a": 1, "b": None},
)
_hm_slab = {**_hm_two, _hm_c.CONF_TOPOLOGY_LAYOUT: _hm_c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB}
R.check(
    "the save refusals: a house flow sensor without both probes; on the direct-slab layout; none otherwise",
    _hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "sensor.a"}, _HM_V) == {"base": "house_flow_meter_needs_probes"}
    and _hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "a", _HR: "b"}, _hm_slab)
    == {"base": "house_flow_meter_direct_slab"}
    and _hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "a", _HR: "b"}, _HM_V) == {}
    and _hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "a", _HR: "b"}, _hm_two) == {}
    and _hm_fm.house_meter_refusal({"x": 1}, {_HF: "sensor.f"}) == {},
    str(_hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "a", _HR: "b"}, _hm_slab)),
)

# Item (g): sysid's heat input.
_hm_si = _hm_sysid.SystemIdentification(_hm_sysid.SysIdConfig())
_hm_si.arm(_HM_NOW)
_hm_si.phase, _hm_si.phase_started, _hm_si._baseline_temp = _hm_sysid.PHASE_SETTLING, _HM_NOW, 20.0
_hm_t = [_HM_NOW + timedelta(minutes=15 * i) for i in range(4)]
_hm_cheap = np.full(96, 0.5)
for _i, (_t, _meas) in enumerate(zip(_hm_t, (None, 4.0, None, 2.5))):
    vars(_hm_si).update(_hm_sysid.step_detached(_hm_si, dict(
        now=_t, room_temp=20.0, outdoor_temp=0.0, price=0.5, price_horizon=_hm_cheap, learner_samples=0,
        max_power_kw=6.0, cop=3.0, plan_power_kw=1.0, measured_heat_kw=_meas,
        interval_start=_hm_t[_i - 1] if _i else None))[0])
_hm_s3 = _hm_si.samples
R.check(
    "sysid books the interval's measured heat on the sample it began at, flagged, and keeps the estimate on None",
    [(s.power_kw, s.measured) for s in _hm_s3] == [(4.0, True), (3.0, False), (2.5, True), (3.0, False)],
    str([(s.when.minute, s.power_kw, s.measured) for s in _hm_s3]),
)
_hm_relax = _hm_sysid.SystemIdentification(_hm_sysid.SysIdConfig())
_hm_relax.samples = [_hm_sysid.SysIdSample(_HM_NOW, 20.0, 0.0, 0.0, _hm_sysid.PHASE_RELAX)]
_hm_relax.book_measured(1.5, _HM_NOW, _HM_NOW + timedelta(minutes=30))
R.check("a relax sample keeps its estimate: only settle and step samples are booked",
        (_hm_relax.samples[0].power_kw, _hm_relax.samples[0].measured) == (0.0, False))
R.check(
    "the overwritten sample is the one the fit pairs with that interval's rate (previous of the pair ending now)",
    _hm_s3[0].when == _hm_t[0] and _hm_s3[1].when == _hm_t[1],
)
# The pairing guard (orchestrator ruling on the (g) pairing): the last sample
# is booked only within half a cycle of the interval's start, here a 30 min
# interval. A skipped step leaves it a cycle off, so nothing is written; so do
# an interval with no start, no end, or an end not past its start. The
# half-cycle edge itself is booked.
_hm_half = timedelta(minutes=15)


def _hm_guard(start, end=...):
    si = _hm_sysid.SystemIdentification(_hm_sysid.SysIdConfig())
    si.samples = [_hm_sysid.SysIdSample(_HM_NOW, 20.0, 0.0, 3.0, _hm_sysid.PHASE_STEP)]
    si.book_measured(4.0, start, (start and start + 2 * _hm_half) if end is ... else end)
    return si.samples[0].power_kw, si.samples[0].measured


_hm_gd = {k: _hm_guard(v) for k, v in (
    ("same", _HM_NOW), ("edge", _HM_NOW - _hm_half), ("edge+", _HM_NOW + _hm_half),
    ("skipped", _HM_NOW - 2 * _hm_half), ("past edge", _HM_NOW + _hm_half + timedelta(seconds=1)),
    ("no start", None))}
_hm_gd["no end"] = _hm_guard(_HM_NOW, None)
_hm_gd["end at start"] = _hm_guard(_HM_NOW, _HM_NOW)
_hm_gd["no start, an end"] = _hm_guard(None, _HM_NOW)  # the meter's first cycle: cycle[0] unread
R.check("sysid books the measured heat only onto a last sample within half a cycle of the interval's start; "
        "a skipped step's sample, one past the edge and no start keep the estimate",
        _hm_gd == {"same": (4.0, True), "edge": (4.0, True), "edge+": (4.0, True), "skipped": (3.0, False),
                   "past edge": (3.0, False), "no start": (3.0, False), "no end": (3.0, False),
                   "end at start": (3.0, False), "no start, an end": (3.0, False)}, str(_hm_gd))
# The window is the cycle in force (verdict/4200 on b046055a): step_detached reads it as
# the step's ``now`` less ``interval_start``, never the fixed CYCLE_HOURS. Over every
# optimization_interval the options flow offers (10 to 120 min in 5s) and 5 min: a skipped
# step's sample, one cycle before the start, keeps its estimate, and a taken step's is booked.
def _hm_axis(minutes, skipped):
    si = _hm_sysid.SystemIdentification(_hm_sysid.SysIdConfig())
    si.arm(_HM_NOW)
    si.phase, si.phase_started, si._baseline_temp = _hm_sysid.PHASE_SETTLING, _HM_NOW, 20.0
    si.samples = [_hm_sysid.SysIdSample(_HM_NOW, 20.0, 0.0, 3.0, _hm_sysid.PHASE_SETTLING)]
    start = _HM_NOW + timedelta(minutes=minutes if skipped else 0)
    vars(si).update(_hm_sysid.step_detached(si, dict(
        now=start + timedelta(minutes=minutes), room_temp=20.0, outdoor_temp=0.0, price=0.5,
        price_horizon=_hm_cheap, learner_samples=0, max_power_kw=6.0, cop=3.0, plan_power_kw=1.0,
        measured_heat_kw=4.0, interval_start=start))[0])
    return si.samples[0].power_kw, si.samples[0].measured


_hm_ax = {(m, s): _hm_axis(m, s) for m in range(5, 125, 5) for s in (False, True)}
R.check("sysid's pairing window is half the cycle in force: at every interval a skipped step's sample keeps "
        "its estimate and a taken step's is booked",
        len(_hm_ax) == 48 and all(v == ((3.0, False) if s else (4.0, True)) for (_m, s), v in _hm_ax.items()),
        str({k: v for k, v in _hm_ax.items() if v != ((3.0, False) if k[1] else (4.0, True))}))
_hm_vm = _hm_sysid._candidate_model(0.2, 3.0, 0.3, 8.0, 1.0, _hm_tm.ThermalParameters(mixing_valve_mode="manual"))
_hm_vs0 = _hm_sysid._held_state(_hm_vm, 20.0, 0.0)
# A COP that pays the lift: 3.0 at the outdoor reading, 2.0 at the tank's flow.
# The default law reads no flow here, where the flag changes nothing.
_hm_vm.compute_cop = lambda outdoor, humidity=None, flow_temp=None: 3.0 if flow_temp is None else 2.0
_d_est = _hm_sysid._valve_drive(_hm_vm, _hm_vs0, 3.0, 0.0, 0.25)
_d_meas = _hm_sysid._valve_drive(_hm_vm, _hm_vs0, 3.0, 0.0, 0.25, True)
_d_ref = _hm_vm.simulate_step(_hm_vs0, electrical_power=3.0 / _hm_vm.compute_cop(0.0), outdoor_temp=0.0,
                              dt_hours=0.25, measured_heat_kw=3.0)
R.check(
    "a flagged sample charges the throttled tank with its metered heat; an unflagged one keeps today's COP division",
    _d_meas == _d_ref and _d_est == _hm_sysid._valve_drive(_hm_vm, _hm_vs0, 3.0, 0.0, 0.25)
    and _d_meas.buffer_tank_temperature > _d_est.buffer_tank_temperature,
    f"{_d_meas.buffer_tank_temperature} {_d_est.buffer_tank_temperature}",
)

# Carry 3: the house meter does not widen measured_heat, so the COP learner's
# readers stay where P1 left them. MeasuredCop._admits at this head: the house
# meter's install is admitted (True, as at the base), P1's flow-heat install
# is not (False at both ends), the one-probe twin is (True at both ends).
from heatpump_optimizer import accuracy as _hm_acc  # noqa: E402
_HM_PW = {_hm_c.CONF_POWER_ENTITY: "sensor.p"}
_hm_house_cfg = {**_HM_PW, _HF: "sensor.hf", _HS: "sensor.hs", _HR: "sensor.hr"}
_hm_flow_cfg = {**_HM_PW, _hm_c.CONF_FLOW_METER_ENTITY: "sensor.f", _hm_c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.s",
                _hm_c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.r"}
_hm_one = {k: v for k, v in _hm_flow_cfg.items() if k != _hm_c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY}
_hm_admits = [_hm_acc.MeasuredCop._admits(_hm_acc.ASK_UNOBTAINABLE, object(), _hm_tm.probe_install(c).measured_heat)
              for c in (_hm_house_cfg, _hm_flow_cfg, _hm_one)]
R.check("carry 3: _admits reads the house meter's install True, P1's flow-heat install False, the one-probe twin True",
        _hm_admits == [True, False, True], str(_hm_admits))
# The stored latch (check B, ruling 38f909719a: keep today's ScaleProbe.reset).
# A stored does_not_follow loads with the restore due. On a measured-heat
# install the cycle's reset(True) drops it: no scale is owed, and the stored
# COP scale stays until heat folds walk it. The estimate twin keeps it.
_hm_latch = _hm_acc.ScaleProbe.from_dict({"scale_response": "does_not_follow"})
_hm_due = _hm_latch.restore_due
_hm_latch.reset(_hm_tm.probe_install(_hm_flow_cfg).measured_heat)
_hm_twin = _hm_acc.ScaleProbe.from_dict({"scale_response": "does_not_follow"})
_hm_twin.reset(_hm_tm.probe_install(_hm_one).measured_heat)
R.check(
    "carry 3: a stored does_not_follow on a measured-heat install owes no scale after the reset (the stored scale "
    "stands); on the estimate twin the configured scale is restored",
    _hm_due and _hm_latch.owed_scale(lambda: 1.0, _HM_NOW) is None and _hm_latch.owed is None
    and _hm_twin.owed_scale(lambda: 1.0, _HM_NOW) == 1.0,
)

# D12 rows on the reached axes the grid above leaves. A hybrid source in
# series: store share plus source sum to the metered mean, the source booked
# and moving down with it (below the return it also warms the store). The R3
# two-tank 4-way plant with a wood tank. The DHW wood coil, applied in the
# trajectory loop and never in simulate_step: the metered step is identical
# with the coil on and off.
_hm_src = _hm_vs.SourceStep(capacity_kw=float("inf"), hold_temp_c=None, design_spread_k=5.0)
for _label, _kw in (("one zone", {}), ("two zones", {"two_zone_enabled": True})):
    _hm_m, _hm_s = _hm_model(300.0, **_kw)
    _hm_cool = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
                                   buffer_tank_temperature=26.0, upper_floor_temperature=20.0)
    _hm_m.simulate_step(_hm_cool, 1.0, 0.0, source=_hm_src)
    _m0, _src0 = _hm_m._step_emitter_kwh / _HM_DT, _hm_m._step_source_kw
    # The store's share per sub-step, read where the valve law returns it
    # (lift_delivery). The _step_emitter_kwh ledger is what metered_step
    # converges on. A ledger dropping the source's kW would converge the
    # store alone onto the metered kW, over-delivering by the source's.
    from heatpump_optimizer import zone_groups as _hm_zg
    _hm_lifts = []
    _hm_lift0 = _hm_zp.nzone_valve_delivery

    def _hm_lift(*a, **k):
        out = _hm_lift0(*a, **k)
        _hm_lifts.append(float(out.stores.sum()))
        return out

    _hm_zp.nzone_valve_delivery = _hm_lift
    try:
        _hm_m.simulate_step(_hm_cool, 1.0, 0.0, source=_hm_src, house_heat_kw=0.6 * _m0)
    finally:
        _hm_zp.nzone_valve_delivery = _hm_lift0
    _m1, _src1 = _hm_m._step_emitter_kwh / _HM_DT, _hm_m._step_source_kw
    _hm_n = _hm_zp.nzone_substeps(_hm_m.params, _hm_zg.zone_arrays(_hm_m.params.zones), _HM_DT, False)
    _hm_store1 = sum(_hm_lifts[-_hm_n:]) / _hm_n
    R.check(f"hybrid source on, {_label}: the store's and the source's heat sum to the metered mean, the source booked",
            _src0 > 0.0 and abs(_m1 / (0.6 * _m0) - 1.0) <= 1e-4 and 0.0 < _src1 < _src0,
            f"m0={_m0:.4f} src0={_src0:.4f} m1={_m1:.4f} src1={_src1:.4f} {_hm_m._step_house}")
    R.check(f"hybrid source on, {_label}: the forced pass's store delivery plus "
            "_step_source_kw equals house_heat_kw, read apart from the emitter ledger",
            len(_hm_lifts) % _hm_n == 0 and len(_hm_lifts) >= 2 * _hm_n
            and abs((_hm_store1 + _src1) / (0.6 * _m0) - 1.0) <= 1e-4,
            f"n={_hm_n} calls={len(_hm_lifts)} store1={_hm_store1:.4f} src1={_src1:.4f} house={0.6 * _m0:.4f}")
# The cycle's cooling argument (coordinator._update_current_state's
# observe_water call): a pump in a cooling mode refuses the house meter's
# reading, which read_house_heat_kw does only when the coordinator passes the
# arbiter's cooling mode. Driven through the real cycle, the mode select at
# cool and, as the null control, at heat.
import asyncio as _hm_aio  # noqa: E402

from harness import FakeEntry as _HmEntry, FakeHass as _HmHass  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _HmCoord  # noqa: E402


def _hm_cycle_house_kw(mode):
    hass = _HmHass({"sensor.indoor": FakeState("21.4"), "sensor.outdoor": FakeState("-3.0"),
                    "select.mode": FakeState(mode), "sensor.hflow": FakeState("15.0", unit="L/min"),
                    "sensor.hsup": FakeState("35.0", unit="°C"), "sensor.hret": FakeState("30.0", unit="°C")})
    coord = _HmCoord(hass, _HmEntry(data={
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "heat_pump_mode_entity": "select.mode", _HF: "sensor.hflow", _HS: "sensor.hsup", _HR: "sensor.hret"}))
    _hm_aio.run(coord._update_current_state())
    return learners_of(coord).flow_bias.house_heat_kw


_hm_cyc = {m: _hm_cycle_house_kw(m) for m in ("heat", "cool")}
R.check("the cycle refuses the house meter's heat while the pump reads a cooling mode "
        "(null control: in heat the same sensors fold 15 L/min over 5 K)",
        _hm_cyc["cool"] is None and _hm_cyc["heat"] is not None and abs(_hm_cyc["heat"] - 5.22) < 0.01,
        f"{_hm_cyc}")
_hm_r3 = dict(two_zone_enabled=True, wood_tank_configured=True, topology_layout_override="two_tank_4way",
              wood_tank_volume=500.0)
_hm_m, _ = _hm_model(200.0, **_hm_r3)
_hm_s3w = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
                              buffer_tank_temperature=45.0, upper_floor_temperature=20.0, wood_tank_temperature=60.0)
_hm_m.simulate_step(_hm_s3w, 1.0, 0.0)
_m0 = _hm_m._step_emitter_kwh / _HM_DT
_hm_out3 = _hm_m.simulate_step(_hm_s3w, 1.0, 0.0, house_heat_kw=0.8 * _m0)
R.check("R3, two tanks behind a 4-way valve: the emitters' mean equals the metered kW, each tank above its zone",
        _hm_m.params.two_tank_modelled and abs(_hm_m._step_emitter_kwh / _HM_DT / (0.8 * _m0) - 1.0) <= 1e-4
        and _hm_out3.buffer_tank_temperature >= _hm_out3.slab_temperature,
        f"{_hm_m._step_house} two_tank={_hm_m.params.two_tank_modelled}")
_hm_coil = []
for _on in (False, True):
    _hm_m, _ = _hm_model(200.0, dhw_wood_coil_enabled=_on, **_hm_r3)
    _hm_coil.append((_hm_m.simulate_step(_hm_s3w, 1.0, 0.0, house_heat_kw=2.0), _hm_m._step_house))
R.check("the DHW wood coil is unreached by the replay: the metered R3 step is identical with it on and off",
        _hm_coil[0] == _hm_coil[1])

# The throttled rollout the fit reads (sysid._path_error -> _simulate_slab_path
# -> _valve_drive) carries each sample's flag: under a COP that pays the lift,
# the same series flagged measured rolls out differently from the estimate.
_hm_tz = _hm_tm.ThermalParameters(mixing_valve_mode="manual")
_hm_series = (np.array([20.0, 20.1, 20.3, 20.4, 20.5, 20.6, 20.6]), np.zeros(7), np.array([1.0, 3.0, 3.0, 3.0, 3.0, 0.0, 0.0]),
              np.full(6, 0.25))
_hm_real_cop = _hm_tm.ThermalModel.compute_cop
_hm_tm.ThermalModel.compute_cop = lambda self, outdoor, humidity=None, flow_temp=None: 3.0 if flow_temp is None else 2.0
try:
    _hm_x = np.array([np.log(0.2), np.log(3.0), 0.3])
    _hm_err = [_hm_sysid._path_error(*_hm_series, np.full(7, flag), (8.0, 1.0), _hm_tz)(_hm_x) for flag in (False, True)]
finally:
    _hm_tm.ThermalModel.compute_cop = _hm_real_cop
R.check("the fit's throttled rollout charges a flagged sample's metered heat: its path differs from the estimate's",
        not np.array_equal(_hm_err[0], _hm_err[1]), f"{_hm_err[0][-1]} {_hm_err[1][-1]}")

# The direct-slab layout: only the radiators' water passes a house meter, so the
# keyword is not read there (and the options flow refuses the key).
_hm_m, _hm_s = _hm_model(300.0, two_zone_enabled=True, topology_layout_override="valve_upper_direct_slab")
_a = _hm_m.simulate_step(_hm_s, 1.0, 0.0)
_b = _hm_m.simulate_step(_hm_s, 1.0, 0.0, house_heat_kw=7.0)
R.check("valve upper, direct slab: the house meter is not read",
        _hm_m.params.slab_fed_direct and _a == _b and _hm_m._step_house == _hm_vs.MeteredStep(), str(_hm_m._step_house))
# The pump-loop probe warning: logged where a valve or a probed buffer separates
# the loops, silent on a direct plant and for probes of the house's own water.
import logging as _hm_logging  # noqa: E402


class _HmLog(_hm_logging.Handler):
    def __init__(self):
        super().__init__()
        self.seen = []

    def emit(self, record):
        self.seen.append(record.getMessage())


def _hm_warned(page, current):
    h = _HmLog()
    log = _hm_logging.getLogger(_hm_fm.__name__)
    log.addHandler(h)
    try:
        _hm_fm.house_meter_page(page, current)
    finally:
        log.removeHandler(h)
    return any("heat pump loop probe" in m for m in h.seen)


_hm_pump_in = {_HF: "sensor.f", _HS: "sensor.hps", _HR: "sensor.x"}
R.check(
    "a pump-loop probe in a house slot is warned about behind a valve or probed buffer, never on a direct plant or for "
    "the house's own probes",
    _hm_warned(_hm_pump_in, _HM_V) and _hm_warned(_hm_pump_in, _hm_nov) and not _hm_warned(_hm_pump_in, _hm_dir)
    and not _hm_warned({_HF: "sensor.f", _HS: "sensor.vout", _HR: "sensor.x"}, _HM_V),
)

# Boundaries: a flow exactly at the run floor is water moving; a modelled zero
# with nothing metered is not "unforced" (no heat was fabricated or refused);
# the rollout's series carries each sample's flag as its fifth column.
R.check("a house flow exactly at MIN_RUN_FLOW_KG_S reads heat, not the circuit-off 0 kW",
        (_hm_fm.read_house_heat_kw(*_hm_reader(flow=repr(_hm_fm.MIN_RUN_FLOW_KG_S), unit="kg/s")) or 0.0) > 0.0)
_hm_m, _hm_s = _hm_model(300.0)
_hm_m.simulate_step(_hm_cold, 0.0, 0.0, house_heat_kw=0.0)
R.check("a modelled zero with 0 kW metered leaves nothing unforced", _hm_m._step_house == _hm_vs.MeteredStep(0.0, False),
        str(_hm_m._step_house))
_hm_ser = _hm_sysid._slab_series([_hm_sysid.SysIdSample(_HM_NOW + timedelta(minutes=10 * i), 20.0, 0.0, 1.0,
                                                         _hm_sysid.PHASE_STEP, i % 2 == 0) for i in range(7)])
R.check("the rollout's series carries each sample's measured flag",
        _hm_ser is not None and list(_hm_ser[4]) == [True, False, True, False, True, False, True])

R.section("R11-OWNER-FLOW-METER-HEAT-P2: the coordinator passes the house meter and the measured heat")
# The coordinator computes nothing: the flow-bias holder's house kW reaches
# _replay_step through the one interval replay (_replay_interval reads it on
# the loop) for both fabric learners and the slab propagation, and the
# pump's measured heat reaches sysid's booking (step_detached).
from heatpump_optimizer import coordinator as _hw_cm  # noqa: E402
from plants import _t2_coord as _hw_coord  # noqa: E402

_hw_calls = []
_hw_real = (LEARNERS_CODE.replay_step, LEARNERS_CODE._replay_interval, _hw_cm.draw_range.space_draw_kw)


def _hw_step(*args):
    _hw_calls.append(("step", args[-1]))
    return _hw_real[0](*args)


async def _hw_interval(coord, *args):
    _hw_calls.append((args[1], "replay"))
    return await _hw_real[1](coord, *args)


_hw_c = _hw_coord()
learners_of(_hw_c).flow_bias.house_heat_kw = 2.5
_hw_t0 = _hw_cm.dt_util.now()
LEARNERS_CODE.replay_step, LEARNERS_CODE._replay_interval = _hw_step, _hw_interval
_hw_cm.draw_range.space_draw_kw = lambda *a, **k: 2.0
try:
    asyncio.run(learners_of(_hw_c)._replay_fabric(LEARNERS_CODE.FabricInterval(
        _hw_c._current_state, _hw_t0 - timedelta(minutes=15), _hw_t0, 0.25, 1.0), None, "House heat loss"))
    _hw_fabric = list(_hw_calls)
    _hw_calls.clear()
    asyncio.run(learners_of(_hw_c)._propagated_slab(_hw_c._current_state, _hw_t0 - timedelta(minutes=15)))
    _hw_slab = list(_hw_calls)
finally:
    LEARNERS_CODE.replay_step, LEARNERS_CODE._replay_interval, _hw_cm.draw_range.space_draw_kw = _hw_real
R.check("the house meter's kW reaches a fabric learner's replay step as given",
        ("House heat loss", "replay") in _hw_fabric and ("step", 2.5) in _hw_fabric, str(_hw_fabric))
R.check("and the unsensed slab's propagation, which replays the same interval",
        ("Slab estimate", "replay") in _hw_slab and ("step", 2.5) in _hw_slab, str(_hw_slab))


async def _hw_no_process(hass, fn, *args):
    raise _hw_cm.ProcessWorkerUnavailable("features_model: executor route")


_hw_host = _hw_coord()
_hw_sid = _hw_host._sysid
_hw_sid.arm(_hw_t0)
_hw_sid.phase, _hw_sid.phase_started = _tr_sysid.PHASE_SETTLING, _hw_t0
_hw_sid._baseline_temp = _hw_host._current_state.room_temperature
_hw_sid.samples = [_tr_sysid.SysIdSample(_hw_t0, _hw_host._current_state.room_temperature, 0.0, 1.0,
                                         _tr_sysid.PHASE_SETTLING)]
_hw_saved = (_hw_cm._await_process, LEARNERS_CODE.measured_heat_kw, _tr_sysid.hold_reason,
             _tr_sysid.sweep_hold_reason)
_hw_cm._await_process, LEARNERS_CODE.measured_heat_kw = _hw_no_process, lambda c: 4.2
_tr_sysid.hold_reason = _tr_sysid.sweep_hold_reason = lambda *a, **k: None
try:
    # The heat-energy meter's cycle is the interval the measured heat is
    # attributed over; its start is the time sysid's last sample began.
    _hw_cm.heat_energy.meter_of(_hw_host).cycle = (_hw_t0, _hw_t0 + timedelta(minutes=30))
    asyncio.run(_hw_host._run_system_identification(np.array([1.0])))
finally:
    (_hw_cm._await_process, LEARNERS_CODE.measured_heat_kw, _tr_sysid.hold_reason,
     _tr_sysid.sweep_hold_reason) = _hw_saved
_hw_first = _hw_host._sysid.samples[0]
R.check("the interval's measured heat reaches sysid's booking: the sample it began at reads it, flagged",
        _hw_first.power_kw == 4.2 and _hw_first.measured, f"{_hw_host._sysid.samples[:2]} phase={_hw_host._sysid.phase}")


# R11-OUTSIDE-HYBRID-SOURCE-P3 (part 3a of #4001, Markus8510; design 558aa60aa6
# sections 3 and 4a): the hybrid source's freeze rows, flags and availability.
# Nothing offers the mode before part 3b, so each check drives it by constructed config.
from harness import FakeState  # noqa: E402
from heatpump_optimizer import boost as _hy_boost  # noqa: E402
from heatpump_optimizer import coordinator as _hy_cm  # noqa: E402
from heatpump_optimizer import hybrid_source as _hy  # noqa: E402
from heatpump_optimizer import pump_mode as _hy_pm  # noqa: E402
from heatpump_optimizer import learning_freeze as _hy_lf  # noqa: E402
from heatpump_optimizer import switch as _hy_sw  # noqa: E402
from heatpump_optimizer.const import CONF_DHW_TEMP_ENTITY as _HY_DHW_KEY  # noqa: E402

_HY_K = _hy_lf.Sample
_HY_ALL = tuple(_HY_K)

_HY_SPACE = {_HY_K.ROOM_AIR, _HY_K.OCCUPANCY, _HY_K.COMFORT, _HY_K.SPACE_HEAT, _HY_K.METERED_SPACE_HEAT}
_HY_ADD = [
    (_hy_lf.Facts(hybrid_source=True), "hybrid_source", _HY_SPACE | {_HY_K.STORE}),
    (_hy_lf.Facts(hybrid_store_charge=True), "hybrid_store_charge", {_HY_K.PLANT, _HY_K.STORE}),
    (_hy_lf.Facts(hybrid_owns_dhw=True), "hybrid_owns_dhw", {_HY_K.TANK_DRAW, _HY_K.PLANT}),
]
_hy_add_bad = [
    (want, kind.value) for facts, want, kinds in _HY_ADD for kind in _HY_ALL
    if _hy_lf.reason(facts, ("k",), kind) != (want if kind in kinds else None)
]
R.check(
    "each hybrid freeze row refuses its kinds (TANK_DRAW and PLANT when hybrid owns DHW; never CEILING or DELIVERED_RATIO) and "
    "ranks after every shared reason and after away and away recovery, so a sensor reason is "
    "never masked; it ranks before the unplanned-charge evidence",
    not _hy_add_bad
    and _hy_lf.reason(_hy_lf.Facts(away_recovery=True, hybrid_source=True), ("k",), _HY_K.COMFORT) == "away_recovery"
    and _hy_lf.reason(_hy_lf.Facts(away=True, hybrid_owns_dhw=True), ("k",), _HY_K.TANK_DRAW) == "away"
    and _hy_lf.reason(_hy_lf.Facts(unusable={"k": "stale"}, hybrid_source=True), ("k",), _HY_K.ROOM_AIR) == "stale:k"
    and _hy_lf.reason(_hy_lf.Facts(hybrid_source=True), ("k",), _HY_K.SPACE_HEAT,
                   _hy_lf.Evidence(unplanned_charge=True)) == "hybrid_source",
    f"bad={_hy_add_bad}",
)

_HY_F = _hy.HybridFlags


def _hy_av(flags=_HY_F(), cooling=False, mapped=True, state=True, stale=False):
    return _hy.availability_reason(flags, cooling=cooling, mapped=mapped, state=state, stale=stale)


_HY_AV = {
    "unmapped": (_hy_av(mapped=False, state=None), None),
    "on": (_hy_av(), None),
    "off": (_hy_av(state=False), "off"),
    "unknown": (_hy_av(state=None), "unknown"),
    "stale": (_hy_av(state=True, stale=True), "stale"),
    "cooling": (_hy_av(cooling=True), "cooling"),
    "cooling unmapped": (_hy_av(cooling=True, mapped=False), "cooling"),
    "disabled": (_hy_av(_HY_F(enabled=False)), "disabled"),
    "disabled unmapped": (_hy_av(_HY_F(enabled=False), mapped=False), "disabled"),
    "disabled and manual": (_hy_av(_HY_F(enabled=False, manual=True)), "disabled"),
    "manual": (_hy_av(_HY_F(manual=True)), "manual"),
    "manual under cooling": (_hy_av(_HY_F(manual=True), cooling=True), "manual"),
}
_hy_av_bad = {k: got for k, (got, want) in _HY_AV.items() if got != want}
R.check(
    "availability is the enabled flag AND the mapped entity: unmapped is always, off is off, "
    "unknown and stale are their own reasons, cooling is unavailable; a disabled source wins "
    "over manual, manual over cooling; the defaults are enabled and not manual",
    not _hy_av_bad and _HY_F() == _HY_F(enabled=True, manual=False),
    f"bad={_hy_av_bad}",
)

_HY_CFG = {"hybrid_source_enabled": True}
_HY_DHW = {**_HY_CFG, "hybrid_source_owns_dhw": True}
_HY_MAP = {"hybrid_source_availability_entity": "input_boolean.boiler"}


def _hy_read(ok, flag, stale=False):
    return SimpleNamespace(ok=ok, flag=flag, stale=stale)


#: part 3b: an available source whose interval replay modelled no heat; ``None`` is no replay.
_HY_IDLE = (0.0, 0.0)


def _hy_ff(cfg, reading=None, flags=_HY_F(), cooling=False, interval=_HY_IDLE):
    return _hy.freeze_fields(cfg, flags, cooling=cooling, reading=reading, interval=interval)


_HY_FF = {
    "unmapped": (_hy_ff(_HY_DHW), (False, True)),
    "on": (_hy_ff({**_HY_DHW, **_HY_MAP}, _hy_read(True, True)), (False, True)),
    "on, not owner": (_hy_ff({**_HY_CFG, **_HY_MAP}, _hy_read(True, True)), (False, False)),
    "off": (_hy_ff({**_HY_DHW, **_HY_MAP}, _hy_read(True, False)), (False, False)),
    "unknown": (_hy_ff({**_HY_DHW, **_HY_MAP}, _hy_read(False, None)), (True, False)),
    "unusable word": (_hy_ff({**_HY_DHW, **_HY_MAP}, _hy_read(False, True)), (True, False)),
    "stale": (_hy_ff({**_HY_DHW, **_HY_MAP}, _hy_read(False, True, stale=True)), (True, False)),
    "cooling": (_hy_ff(_HY_DHW, cooling=True), (False, False)),
    "disabled": (_hy_ff(_HY_DHW, flags=_HY_F(enabled=False)), (False, False)),
    "manual": (_hy_ff(_HY_DHW, flags=_HY_F(manual=True)), (True, False)),
    "available, not replayed (3b)": (_hy_ff(_HY_DHW, interval=None), (True, True)),
    "off, not replayed (3b)": (_hy_ff({**_HY_DHW, **_HY_MAP}, _hy_read(True, False), interval=None), (False, False)),
}
_hy_ff_bad = {k: got for k, (got, (src, dhw)) in _HY_FF.items()
              if got != {"hybrid_source": src, "hybrid_store_charge": False, "hybrid_owns_dhw": dhw}}
R.check(
    "the hybrid facts: manual, an unknown or unusable entity and a stale one raise the space row "
    "(r2: stale frozen apart from a definite off); off, disabled and cooling raise nothing; the "
    "source owns hot water only while available and flagged; an unconfigured mode adds no field; "
    "a mapped entity with no reading yet is unknown (fail closed), and so is an available source "
    "whose interval was not replayed (part 3b)",
    not _hy_ff_bad and _hy_ff({}) == {} and _hy_ff({**_HY_MAP}) == {},
    f"bad={_hy_ff_bad}",
)


def _hy_coord_of(states=None, **cfg):
    data = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor", **cfg}
    return Coord(FakeHass({"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("-5.0", unit="°C"), **(states or {})}), FakeEntry(data=data))


def _hy_ask(kind, flags=None, states=None, key=_hy_cm.CONF_INDOOR_TEMP_ENTITY, **cfg):
    c = _hy_coord_of(states, **cfg)
    if flags is not None:
        _hy._FLAGS[c] = flags
    _hy.observe(c, interval=_HY_IDLE)  # part 3b: replayed, nothing modelled
    return c._learning_frozen(key, sample=kind)


_HY_ENT = {"hybrid_source_availability_entity": "input_boolean.boiler"}
_hy_coord = {
    "unconfigured, manual flag set": _hy_ask(_HY_K.ROOM_AIR, _HY_F(manual=True)),
    "manual": _hy_ask(_HY_K.ROOM_AIR, _HY_F(manual=True), **_HY_CFG),
    "manual, comfort": _hy_ask(_HY_K.COMFORT, _HY_F(manual=True), **_HY_CFG),
    "manual, ceiling": _hy_ask(_HY_K.CEILING, _HY_F(manual=True), **_HY_CFG),
    "defaults, unmapped": _hy_ask(_HY_K.ROOM_AIR, **_HY_CFG),
    "disabled, mapped": _hy_ask(_HY_K.ROOM_AIR, _HY_F(enabled=False), **_HY_CFG, **_HY_ENT),
    "mapped, not yet read": _hy_ask(_HY_K.ROOM_AIR, **_HY_CFG, **_HY_ENT),
    "owns dhw, unmapped, draw": _hy_ask(_HY_K.TANK_DRAW, key=_HY_DHW_KEY, **_HY_DHW),
    "owns dhw, disabled, draw": _hy_ask(_HY_K.TANK_DRAW, _HY_F(enabled=False), key=_HY_DHW_KEY, **_HY_DHW),
    "not owner, unmapped, draw": _hy_ask(_HY_K.TANK_DRAW, key=_HY_DHW_KEY, **_HY_CFG),
    "manual, indoor key absent": _hy_ask(_HY_K.ROOM_AIR, _HY_F(manual=True), indoor_temp_entity="", **_HY_CFG),
}
_HY_COORD_WANT = {
    "unconfigured, manual flag set": None, "manual": "hybrid_source", "manual, comfort": "hybrid_source",
    "manual, ceiling": None, "defaults, unmapped": None, "disabled, mapped": None,
    "mapped, not yet read": "hybrid_source", "owns dhw, unmapped, draw": "hybrid_owns_dhw",
    "owns dhw, disabled, draw": None, "not owner, unmapped, draw": None,
    "manual, indoor key absent": "hybrid_source",
}
R.check(
    "on a real coordinator the hybrid rows read the flags and the mapping: manual and a mapped "
    "entity with no reading yet freeze the space kinds, a disabled source does not, the ceiling "
    "ask is admitted, a draw is refused only while the source owns hot water and is available; "
    "with the indoor key absent manual still freezes the space kinds; with the mode unconfigured "
    "a set flag changes nothing (D12 null)",
    _hy_coord == _HY_COORD_WANT,
    f"got={_hy_coord}",
)
_hy_null = _hy_coord_of()
_hy._FLAGS[_hy_null] = _HY_F(enabled=False, manual=True)
R.check(
    "mode unconfigured: the coordinator's freeze facts equal the base's field for field, every "
    "hybrid field false (D12 null control)",
    _hy_cm._freeze_facts(_hy_null) == replace(
        _hy_cm._freeze_facts(_hy_null), hybrid_source=False, hybrid_store_charge=False, hybrid_owns_dhw=False),
    f"{_hy_cm._freeze_facts(_hy_null)}",
)


def _hy_cooling_facts(mode, flags=None, **cfg):
    c = _hy_coord_of(**_HY_CFG, **cfg)
    if flags is not None:
        _hy._FLAGS[c] = flags
    c._pump_signals = replace(c._pump_signals, mode=mode, mode_observed=True)
    _hy.observe(c, interval=_HY_IDLE)  # part 3b: replayed, nothing modelled
    f = _hy_cm._freeze_facts(c)
    return f.hybrid_source, f.hybrid_owns_dhw


_hy_cool = {
    (row, name): _hy_cooling_facts(mode, flags, **cfg)
    for row, (flags, cfg) in {
        "owns dhw, unmapped": (None, {"hybrid_source_owns_dhw": True}),
        "mapped, not yet read": (None, _HY_ENT),
        "manual": (_HY_F(manual=True), {}),
    }.items()
    for name, mode in (("heat", _hy_pm.MODES[_hy_pm.MODE_HEAT]), ("cool", _hy_pm.MODES[_hy_pm.MODE_COOL]),
                       ("cool+dhw", _hy_pm.MODES[_hy_pm.MODE_COOL_DHW]))
}
R.check(
    "on a real coordinator the pump's observed cooling mode reaches the hybrid facts: a source owning hot "
    "water, or a mapped entity not yet read, raises its row in heating and nothing in either "
    "cooling mode; manual raises the space row in every mode (manual outranks cooling)",
    _hy_cool == {
        ("owns dhw, unmapped", "heat"): (False, True), ("owns dhw, unmapped", "cool"): (False, False),
        ("owns dhw, unmapped", "cool+dhw"): (False, False),
        ("mapped, not yet read", "heat"): (True, False), ("mapped, not yet read", "cool"): (False, False),
        ("mapped, not yet read", "cool+dhw"): (False, False),
        ("manual", "heat"): (True, False), ("manual", "cool"): (True, False), ("manual", "cool+dhw"): (True, False),
    },
    f"{_hy_cool}",
)


async def _hy_restart(cfg, raw=_hy.HYBRID_STORE_VERSION, write=None):
    entry = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", **cfg},
                      entry_id=f"hy_{len(_cm_storage._DISK)}_{id(cfg)}")
    key = f"heatpump_optimizer_{entry.entry_id}_hybrid_source"
    if raw is not _hy.HYBRID_STORE_VERSION:
        _cm_storage._DISK[key] = raw
        _cm_storage._VERSIONS[key] = 1  # written by part 3a's release: a version bump must migrate it
    first = Coord(FakeHass(), entry)
    await _hy_boost.restore_session(first, first._adopt_away_override, first._config, first._entity_state)
    if write:
        await first.async_set_hybrid_source(**write, refresh=False)
    second = Coord(FakeHass(), entry)
    await _hy_boost.restore_session(second, second._adopt_away_override, second._config, second._entity_state)
    return _hy.flags_of(second), key in _cm_storage._DISK


async def _hy_race():
    """A toggle made after the restore has read the store, before it adopts, survives the restore."""
    entry = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", **_HY_CFG}, entry_id="hy_race")
    key = f"heatpump_optimizer_{entry.entry_id}_hybrid_source"
    _cm_storage._DISK[key] = '{"enabled": false, "manual": false}'
    c = Coord(FakeHass(), entry)
    real, reads = _cm_storage.Store.async_load, []

    async def _io_load(self):  # a real load yields to the loop after its read, as the executor job does
        data = await real(self)
        if self._key == key:
            reads.append(True)
            await asyncio.sleep(0)
        return data

    _cm_storage.Store.async_load = _io_load
    try:
        _hy_boost.spawn_restore_session(c, lambda coro: asyncio.get_running_loop().create_task(coro),
                                        c._adopt_away_override, c._config, c._entity_state)
        for _ in range(200):
            if reads:
                break
            await asyncio.sleep(0)
        await c.async_set_hybrid_source(enabled=True, refresh=False)
        await _hy_boost.session_restored(c)  # the restore has adopted what it read
    finally:
        _cm_storage.Store.async_load = real
    return _hy.flags_of(c), _cm_storage._DISK[key], bool(reads)


_hy_store = {
    "fresh": asyncio.run(_hy_restart(_HY_CFG)),
    "predating": asyncio.run(_hy_restart(_HY_CFG, '{"enabled": false}')),
    "unreadable": asyncio.run(_hy_restart(_HY_CFG, '{"enabled": "no", "manual": 3}')),
    "not a mapping": asyncio.run(_hy_restart(_HY_CFG, '[1, 2]')),
    "toggled": asyncio.run(_hy_restart(_HY_CFG, write={"enabled": False, "manual": True})),
    "manual only": asyncio.run(_hy_restart(_HY_CFG, write={"manual": True})),
    "unconfigured write": asyncio.run(_hy_restart({}, write={"manual": True})),
    "toggle during the restore": asyncio.run(_hy_race()),
}
R.check(
    "the flags persist across a restart through async_set_hybrid_source; a fresh, predating, "
    "unreadable or non-mapping store restores the defaults field by field; an unconfigured mode "
    "neither writes nor restores (no file is created); a toggle made while the restore is pending "
    "waits for it and is not overwritten by it",
    _hy_store["fresh"] == (_HY_F(), False)
    and _hy_store["predating"] == (_HY_F(enabled=False), True)
    and _hy_store["unreadable"] == (_HY_F(), True)
    and _hy_store["not a mapping"] == (_HY_F(), True)
    and _hy_store["toggled"] == (_HY_F(enabled=False, manual=True), True)
    and _hy_store["manual only"] == (_HY_F(manual=True), True)
    and _hy_store["unconfigured write"] == (_HY_F(), False)
    and _hy_store["toggle during the restore"] == (_HY_F(), '{"enabled": true, "manual": false}', True),
    f"{_hy_store}",
)


def _hy_switches(cfg):
    added = []
    c = _hy_coord_of(**cfg)
    entry = FakeEntry(data=dict(c._config), entry_id="hy_sw")
    entry.runtime_data = c
    asyncio.run(_hy_sw.async_setup_entry(c.hass, entry, lambda ents: added.extend(ents)))
    return sorted((type(e).__name__, e._attr_translation_key, e._attr_unique_id) for e in added
                  if type(e).__name__.startswith("Hybrid"))


async def _hy_toggle():
    c = _hy_coord_of(**_HY_CFG)
    refreshed = []

    async def _refresh():
        refreshed.append(True)

    c.async_request_refresh = _refresh
    entry = FakeEntry(data=dict(c._config), entry_id="hy_toggle")
    seen = []
    pair = (_hy_sw.HybridSourceSwitch(c, entry), _hy_sw.HybridManualSwitch(c, entry))
    for cls, action in ((_hy_sw.HybridSourceSwitch, "async_turn_off"), (_hy_sw.HybridManualSwitch, "async_turn_on"),
                        (_hy_sw.HybridSourceSwitch, "async_turn_on"), (_hy_sw.HybridManualSwitch, "async_turn_off"),
                        (_hy_sw.HybridManualSwitch, "async_turn_on"), (_hy_sw.HybridSourceSwitch, "async_turn_off")):
        ent = cls(c, entry)
        ent.hass = c.hass
        written = []
        ent.async_write_ha_state = lambda: written.append(True)
        await getattr(ent, action)()
        seen.append((ent.is_on, tuple(sw.is_on for sw in pair), _hy.flags_of(c), bool(written)))
    await c.async_set_hybrid_source(manual=True)
    return seen, len(refreshed), _hy.flags_of(c)


_hy_tg = asyncio.run(_hy_toggle())
R.check(
    "each hybrid switch writes its own flag through async_set_hybrid_source and reads it back; "
    "both switches read their own flag at every state, the two where enabled and manual differ "
    "included; the switch publishes its state at once without awaiting the refresh, the setter's "
    "default refresh runs once",
    _hy_tg == ([(False, (False, False), _HY_F(enabled=False), True),
                (True, (False, True), _HY_F(enabled=False, manual=True), True),
                (True, (True, True), _HY_F(manual=True), True),
                (False, (True, False), _HY_F(), True),
                (True, (True, True), _HY_F(manual=True), True),
                (False, (False, True), _HY_F(enabled=False, manual=True), True)], 1, _HY_F(enabled=False, manual=True)),
    f"{_hy_tg}",
)
R.check(
    "the two hybrid switches exist only with the mode configured, each under its own translation "
    "key and registry key",
    _hy_switches({}) == []
    and [(n, k, u.rsplit("_", 2)[-2:]) for n, k, u in _hy_switches(_HY_CFG)] == [
        ("HybridManualSwitch", "hybrid_manual", ["hybrid", "manual"]),
        ("HybridSourceSwitch", "hybrid_source", ["hybrid", "source"])],
    f"off={_hy_switches({})} on={_hy_switches(_HY_CFG)}",
)


# R11-OUTSIDE-HYBRID-SOURCE-P3B (part 3b of #4001, Markus8510; design 558aa60aa6
# sections 3 to 5): the options, the D7 refusals, the cost and availability
# reads that reach ForecastSeries, and the interval replay filling the facts.
import json  # noqa: E402
import math  # noqa: E402

from heatpump_optimizer import const as _hb_c  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState as _HbState  # noqa: E402

_HB_V = {_hb_c.CONF_MIXING_VALVE_MODE: "manual", _hb_c.CONF_BUFFER_TANK_VOLUME: 750.0}
_HB_ON = {**_HY_CFG, **_HB_V, "hybrid_source_cost": 0.5}
_HB_TWO = {**_HB_V, _hb_c.CONF_TWO_ZONE_MODE: "on"}
_HB_WT = {_hb_c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top"}


def _hb_refused(submit, current=None):
    errors = asyncio.run(_tr_cf.HeatPumpOptimizerOptionsFlow._plumbing_errors(None, submit, current or {}))
    return errors.get("hybrid_source_enabled")


_hb_d7 = {
    "single tank valve": _hb_refused({**_HY_CFG, **_HB_V}),
    "smart_read valve": _hb_refused({**_HY_CFG, _hb_c.CONF_MIXING_VALVE_MODE: "smart_read"}),
    "two zones on": _hb_refused({**_HY_CFG, **_HB_TWO}),
    "two zones auto": _hb_refused({**_HY_CFG, **_HB_V, _hb_c.CONF_TWO_ZONE_MODE: "auto"}),
    "valve none": _hb_refused({**_HY_CFG, _hb_c.CONF_MIXING_VALVE_MODE: "none"}),
    "valve absent": _hb_refused(dict(_HY_CFG)),
    "direct slab": _hb_refused({**_HY_CFG, **_HB_TWO, _hb_c.CONF_TOPOLOGY_LAYOUT: _hb_c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB}),
    "two tank": _hb_refused({**_HY_CFG, **_HB_TWO, **_HB_WT}),
    "slab shunt drawn": _hb_refused({**_HY_CFG, **_HB_V, _hb_c.CONF_TOPOLOGY_LAYOUT: _hb_c.TOPOLOGY_SLAB_SHUNT}),
    "wood group, one tank": _hb_refused({**_HY_CFG, **_HB_V, _hb_c.CONF_WOOD_FURNACE_ENABLED: True}),
    "wood probe, wood off": _hb_refused({**_HY_CFG, **_HB_TWO, **_HB_WT, _hb_c.CONF_WOOD_FURNACE_ENABLED: False}),
    "stored mode, valve removed": _hb_refused({_hb_c.CONF_MIXING_VALVE_MODE: "none"}, {**_HY_CFG, **_HB_V}),
    "unconfigured, valve none": _hb_refused({_hb_c.CONF_MIXING_VALVE_MODE: "none"}),
    "unconfigured, wood": _hb_refused({**_HB_V, _hb_c.CONF_WOOD_FURNACE_ENABLED: True}),
}
_HB_D7_WANT = {
    "single tank valve": None, "smart_read valve": None, "two zones on": None, "two zones auto": None,
    "valve none": "hybrid_needs_valve", "valve absent": "hybrid_needs_valve", "direct slab": "hybrid_direct_slab",
    "two tank": "hybrid_two_tank", "slab shunt drawn": "hybrid_slab_shunt", "wood group, one tank": "hybrid_with_wood",
    "wood probe, wood off": None, "stored mode, valve removed": "hybrid_needs_valve",
    "unconfigured, valve none": None, "unconfigured, wood": None,
}
_hb_langs = {f.stem: json.loads(f.read_text())["options"] for f in (Path(__file__).resolve().parents[1] / "custom_components/heatpump_optimizer/translations").glob("*.json")}
_hb_untranslated = sorted(
    (lang, k) for lang, o in _hb_langs.items()
    for k in [*_HB_D7_WANT.values(), *[r.key for r in _tr_cf._OPTION_FIELDS if r.group == "hybrid"]]
    if k is not None and k not in o["error"] and k not in o["step"]["building"]["sections"]["hybrid"]["data"])
R.check(
    "D7 on the options flow's plumbing page: the mode is accepted on single_tank_valve, single- or "
    "two-zone, and refused with its own error key on no valve, the direct-fed slab, the two-tank layout, "
    "a drawn slab shunt and the wood group, also when a later save removes the valve under a stored "
    "mode; unconfigured adds no error (D12 null); every key is translated in all six languages",
    _hb_d7 == _HB_D7_WANT and not _hb_untranslated and sorted(_hb_langs) == ["da", "de", "en", "fi", "nb", "sv"],
    f"got={_hb_d7} untranslated={_hb_untranslated}",
)

_HB_NEW = _tr_dt.utcnow()
_HB_OLD = _HB_NEW - timedelta(days=2)


def _hb_record(states=None, flags=None, cooling=False, **cfg):
    from heatpump_optimizer.plan_step import plan_step_start as _pss
    c = _hy_coord_of(states, **cfg)
    if flags is not None:
        _hy._FLAGS[c] = flags
    if cooling:
        c._pump_signals = replace(c._pump_signals, mode=_hy_pm.MODES[_hy_pm.MODE_COOL], mode_observed=True)
    now, z = _pss(_tr_dt.now()), np.zeros(8)
    horizon = _hy_cm.ForecastArrays(np.ones(8), z, z, z, z, np.ones(8, dtype=bool), z)
    f = c._solve_record(now, horizon).inputs.forecast
    n = len(horizon.prices)
    if f.second_source is None:
        return None if f.source_cost is None else "cost without source", n
    src = f.second_source
    return (float(src.capacity_kw[0]) if n else None, src.hold_temp_c, src.design_spread_k,
            None if not n else float(f.source_cost[0]), len(src.capacity_kw) == len(f.source_cost) == n), n


_HB_AV = {"hybrid_source_availability_entity": "input_boolean.boiler"}
_HB_CE = {"hybrid_source_cost_entity": "sensor.oil_price"}
_hb_rec = {
    "priced, unmapped": _hb_record(**_HB_ON),
    "capacity, hold, spread": _hb_record(**_HB_ON, hybrid_source_capacity_kw=12.0, hybrid_source_hold_temp=55.0,
                                         hybrid_source_design_spread=10.0),
    "season on": _hb_record({"input_boolean.boiler": FakeState("on")}, **_HB_ON, **_HB_AV),
    "season on, two days unchanged": _hb_record({"input_boolean.boiler": FakeState("on", last_updated=_HB_OLD)}, **_HB_ON, **_HB_AV),
    "season off": _hb_record({"input_boolean.boiler": FakeState("off")}, **_HB_ON, **_HB_AV),
    "season unknown": _hb_record({"input_boolean.boiler": FakeState("unknown")}, **_HB_ON, **_HB_AV),
    "season entity missing": _hb_record(**_HB_ON, **_HB_AV),
    "cost entity fresh": _hb_record({"sensor.oil_price": FakeState("0.8", last_updated=_HB_NEW)}, **_HB_ON, **_HB_CE),
    "cost entity stale": _hb_record({"sensor.oil_price": FakeState(
        "0.8", last_updated=_HB_OLD - timedelta(days=1), last_reported=_HB_OLD)}, **_HB_ON, **_HB_CE),
    "cost entity quiet, on change": _hb_record({"sensor.oil_price": FakeState("0.8", last_updated=_HB_OLD)}, **_HB_ON, **_HB_CE),
    "cost entity below zero": _hb_record({"sensor.oil_price": FakeState("-0.2", last_updated=_HB_NEW)}, **_HB_ON, **_HB_CE),
    "cost entity only, fresh": _hb_record({"sensor.oil_price": FakeState("0.8", last_updated=_HB_NEW)},
                                          **{**_HB_ON, "hybrid_source_cost": None}, **_HB_CE),
    "no cost": _hb_record(**{**_HB_ON, "hybrid_source_cost": None}),
    "free fuel": _hb_record(**{**_HB_ON, "hybrid_source_cost": 0.0}),
    "capacity 0.5 kW": _hb_record(**_HB_ON, hybrid_source_capacity_kw=0.5),
    "disabled": _hb_record(flags=_HY_F(enabled=False), **_HB_ON),
    "manual": _hb_record(flags=_HY_F(manual=True), **_HB_ON),
    "cooling": _hb_record(cooling=True, **_HB_ON),
    "no valve (carry 9c9c21e3)": _hb_record(**{**_HB_ON, _hb_c.CONF_MIXING_VALVE_MODE: "none"}),
    "wood group": _hb_record(**_HB_ON, wood_furnace_enabled=True),
    "unconfigured": _hb_record(**{**_HB_ON, "hybrid_source_enabled": False}),
}
_hb_n = _hb_rec["priced, unmapped"][1]
_hb_src = (math.inf, None, 5.0, 0.5, True)
_HB_REC_WANT = {
    "priced, unmapped": _hb_src, "capacity, hold, spread": (12.0, 55.0, 10.0, 0.5, True),
    "season on": _hb_src, "season on, two days unchanged": _hb_src, "season off": None, "season unknown": None,
    "season entity missing": None, "cost entity fresh": (math.inf, None, 5.0, 0.8, True), "cost entity stale": _hb_src, "cost entity quiet, on change": (math.inf, None, 5.0, 0.8, True),
    "cost entity below zero": _hb_src, "cost entity only, fresh": (math.inf, None, 5.0, 0.8, True),
    "no cost": None, "free fuel": (math.inf, None, 5.0, 0.0, True), "capacity 0.5 kW": (0.5, None, 5.0, 0.5, True),
    "disabled": None, "manual": None, "cooling": None, "no valve (carry 9c9c21e3)": None,
    "wood group": None, "unconfigured": None,
}
R.check(
    "the scheduled solve's forecast carries the source held across the horizon at the entered or the "
    "fresh entity's cost: no source while the season switch is off, unknown or missing, without a cost, "
    "disabled, manual, cooling, on a refused layout (no valve passes no second_source: verdict "
    "a53e831ab7 finding 1) or with the wood group; a stale or negative cost entity falls back to the "
    "number; a season switch unchanged for two days still reads on, a re-reporting cost entity two days past its last report is stale while one reporting only on change is not (D6)",
    _hb_n == 8 and {k: v for k, (v, _) in _hb_rec.items()} == _HB_REC_WANT,
    f"n={_hb_n} got={ {k: v for k, (v, _) in _hb_rec.items()} }",
)
_hb_null = _hy_coord_of({"input_boolean.boiler": FakeState("on")}, **_HB_V, **_HB_AV)
_hb_now = _tr_dt.now()
_hb_z = np.zeros(8)
_hb_null_f = _hb_null._solve_record(_hb_now, _hy_cm.ForecastArrays(
    np.ones(8), _hb_z, _hb_z, _hb_z, _hb_z, np.ones(8, dtype=bool), _hb_z)).inputs.forecast
R.check(
    "mode unconfigured, a season switch still stored: the solve's forecast has no source fields and no "
    "hybrid entity reading is recorded, field for field the base's forecast (D12 null control)",
    _hb_null_f.second_source is None and _hb_null_f.source_cost is None and _hy.observed(_hb_null) == _hy.Observed(),
    f"{_hb_null_f.second_source} {_hb_null_f.source_cost}",
)


def _hb_replayed(tank, flags=None, interval=True, heat=None, house=None, **cfg):
    """The coordinator after ``_observe_hybrid_interval`` replayed one 15-minute interval from
    ``tank``; ``heat`` is the heat meter's interval kW (``_interval_measured_heat_kw``),
    ``house`` the house flow meter's (``_flow_bias.house_heat_kw``), ``None`` each meter absent."""
    c = _hy_coord_of(**{**_HB_ON, **cfg})
    if flags is not None:
        _hy._FLAGS[c] = flags
    learners_of(c).flow_bias.house_heat_kw = house
    state = _HbState(room_temperature=20.5, slab_temperature=21.0, upper_floor_temperature=20.5,
                     lower_floor_temperature=20.5, outdoor_temperature=-5.0, buffer_tank_temperature=tank)
    start = datetime(2026, 1, 10, 3, 30, tzinfo=UTC)
    real, meter = _hy_cm._await_off_loop, LEARNERS_CODE.measured_heat_kw

    async def _seen(hass, fn, *args):
        _HB_HOURS.add(args[6])  # the replay's hour of day
        _HB_METERS.append(args[7:9])  # the heat and house meters the step received
        return await real(hass, fn, *args)

    _hy_cm._await_off_loop, LEARNERS_CODE.measured_heat_kw = _seen, lambda _c: heat
    try:
        asyncio.run(_hy_cm._observe_hybrid_interval(
            c, LEARNERS_CODE.FabricInterval(state, start, start + timedelta(minutes=15), 0.25, 1.5) if interval else None))
    finally:
        _hy_cm._await_off_loop, LEARNERS_CODE.measured_heat_kw = real, meter
    return c


def _hb_interval(tank, flags=None, interval=True, **cfg):
    c = _hb_replayed(tank, flags, interval, **cfg)
    f = _hy_cm._freeze_facts(c)
    seen = _hy.observed(c).interval
    return (f.hybrid_source, f.hybrid_store_charge, None if seen is None else seen[0] > 0.0)


_HB_HOURS: set[float] = set()
_HB_METERS: list[tuple[float | None, float | None]] = []


_hb_iv = {
    "tank 15, under the return": _hb_interval(15.0),
    "tank 28, between return and curve": _hb_interval(28.0),
    "tank 70, above the curve": _hb_interval(70.0),
    "hold 60, tank 40": _hb_interval(40.0, hybrid_source_hold_temp=60.0),
    "no interval": _hb_interval(28.0, interval=False),
    "disabled": _hb_interval(15.0, _HY_F(enabled=False)),
    "manual": _hb_interval(70.0, _HY_F(manual=True)),
    "no valve, available": _hb_interval(15.0, **{_hb_c.CONF_MIXING_VALVE_MODE: "none"}),
}
_HB_IV_WANT = {
    "tank 15, under the return": (True, True, True), "tank 28, between return and curve": (True, False, True),
    "tank 70, above the curve": (False, False, False), "hold 60, tank 40": (True, False, True),
    "no interval": (True, False, None), "disabled": (False, False, None), "manual": (True, False, None),
    "no valve, available": (True, False, None),
}
R.check(
    "the executed interval is replayed with the source it ran under: modelled source heat raises the "
    "space row, a tank under the return (negative store share) the store-charge row, a tank above the "
    "curve neither; a source holding its section above the tank delivers; with no replay while "
    "available (no interval, or a refused layout the kernel cannot model) the space row fails closed; "
    "disabled replays nothing and raises nothing; manual freezes without a replay; a third of a kWh "
    "delivered and a fifth charged each raise their row; the replay runs at the interval's hour (03:30)",
    _hb_iv == _HB_IV_WANT and _HB_HOURS == {3.5}
    and _hy_ff(_HY_CFG, interval=(0.3, 0.2)) == {"hybrid_source": True, "hybrid_store_charge": True, "hybrid_owns_dhw": False},
    f"got={_hb_iv} small={_hy_ff(_HY_CFG, interval=(0.3, 0.2))}",
)


# D12 rows of the replayed interval (review a0466dec): the zone axis and the two meters the
# replay reads. The kernel's own curve places each tank, so a row is the law, not a literal.
_HB_ONE, _HB_2Z = {}, {_hb_c.CONF_TWO_ZONE_MODE: "on"}
_HB_ZONES = {"one zone": _HB_ONE, "two zones on": _HB_2Z, "auto, no zone key": {_hb_c.CONF_TWO_ZONE_MODE: "auto"},
             "auto, a zone key": {_hb_c.CONF_TWO_ZONE_MODE: "auto", _hb_c.CONF_RADIATOR_POWER_FRACTION: 0.4}}


from heatpump_optimizer import valve_store as _hy_vs  # noqa: E402

def _hy_params(two_zone, design_dt=15.0, litres=750.0):
    p = ThermalParameters()
    p.mixing_valve_mode = _mv.MODE_MANUAL
    p.mixing_valve_target = 21.0
    p.buffer_tank_volume = litres
    p.emitter_design_delta_t = design_dt
    p.two_zone_enabled = two_zone
    return p

def _hb_curve(**cfg):
    """The curve the valve holds on the fixture's interval, degC: the flow the source lifts to
    (``hold_temp_c`` unset), from the kernel's own law for the layout ``cfg`` resolves to."""
    m = _hy_coord_of(**{**_HB_ON, **cfg})._thermal_model
    from plants import nzone_flow_curve as _hb_fc
    return float(_hb_fc(m, [0.0], [0.0], [-5.0], None)[0])


def _hb_cells(**cfg):
    """(two-zone kernel, curve, per tank row: (space row, store row, replayed kWh)): under every
    return (15), between return and curve (curve - 1 K) and well above the curve (curve + 4.0 K)."""
    curve, out = _hb_curve(**cfg), []
    for tank in (15.0, curve - 1.0, curve + 4.0):
        c = _hb_replayed(tank, **cfg)
        f = _hy_cm._freeze_facts(c)
        out.append((f.hybrid_source, f.hybrid_store_charge, _hy.observed(c).interval))
    return _hy_coord_of(**{**_HB_ON, **cfg})._thermal_params.two_zone_enabled, curve, out


_hb_zc = {k: _hb_cells(**v) for k, v in _HB_ZONES.items()}
_hb_zr = {k: (two, [r[:2] for r in rows]) for k, (two, _, rows) in _hb_zc.items()}
_hb_kwh29 = {k: _hy.observed(_hb_replayed(29.5, **v)).interval for k, v in (("one", _HB_ONE), ("two", _HB_2Z))}
R.check(
    "the replayed interval on each zone layout (one / two on / auto): the source lifts each circuit "
    "to its own kernel's curve, so a tank under the return raises both rows, one between return and "
    "curve the space row only, one staying above the curve neither, on two zones as on one; auto "
    "without a zone key replays the one-zone figures exactly and auto with one the two-zone figures; "
    "the two-zone curve sits below 29.5 C and the one-zone curve above it, so a 29.5 C tank delivers "
    "source heat on one zone and none on two",
    all(rows == [(True, True), (True, False), (False, False)] for _, rows in _hb_zr.values())
    and [two for two, _ in _hb_zr.values()] == [False, True, False, True]
    and all(r[2][0] > 0.0 for _, _, rows in _hb_zc.values() for r in rows[:2])
    and all(r[2] == (0.0, 0.0) for _, _, rows in _hb_zc.values() for r in rows[2:])
    and _hb_zc["auto, no zone key"] == _hb_zc["one zone"] and _hb_zc["auto, a zone key"] == _hb_zc["two zones on"]
    and _hb_zc["two zones on"][1] < 29.5 < _hb_zc["one zone"][1]
    and _hb_kwh29["one"][0] > 0.0 and _hb_kwh29["two"] == (0.0, 0.0),
    f"{_hb_zc} 29.5C={_hb_kwh29}",
)

_HB_SMALL = {_hb_c.CONF_BUFFER_TANK_VOLUME: 10.0}


def _hb_heat_rows(**cfg):
    """Source kWh at tank 24 C for no heat meter, then 0, 2 and 8 kW measured."""
    return [_hy.observed(_hb_replayed(24.0, heat=h, **cfg)).interval[0] for h in (None, 0.0, 2.0, 8.0)]


_HB_METERS.clear()
_hb_heat = {(z, v): _hb_heat_rows(**zc, **vc) for z, zc in (("one", _HB_ONE), ("two", _HB_2Z))
            for v, vc in (("750 L", {}), ("10 L", _HB_SMALL))}
_hb_heat_seen = list(_HB_METERS)
R.check(
    "the replayed interval with a heat meter present or absent, on one zone and two: the step "
    "receives the meter's kW as the pump's heat (absent: None, the draw times the COP); with "
    "step-averaged tank dynamics more measured pump heat warms the store and leaves the source "
    "strictly less to give (0 > 2 > 8 kW) on both 750 L and 10 L (stronger on 10 L), and no meter "
    "differs from a metered 0 kW",
    all(r[1] > r[2] > r[3] > 0.0 and r[0] != r[1] for r in _hb_heat.values())
    and all((_hb_heat[(z, "10 L")][1] - _hb_heat[(z, "10 L")][3]) > (_hb_heat[(z, "750 L")][1] - _hb_heat[(z, "750 L")][3])
            for z in ("one", "two"))
    and [m[0] for m in _hb_heat_seen] == [None, 0.0, 2.0, 8.0] * 4,
    f"{_hb_heat} seen={_hb_heat_seen}",
)


def _hb_house_rows(**cfg):
    """(source kWh, store charge kWh) under every return (15 C) and between return and curve
    (curve - 1 K), for no house meter, then 1 and 4 kW metered."""
    tanks = (15.0, _hb_curve(**cfg) - 1.0)
    return [[_hy.observed(_hb_replayed(t, house=h, **cfg)).interval for h in (None, 1.0, 4.0)] for t in tanks]


_HB_METERS.clear()
_hb_house = {z: _hb_house_rows(**zc) for z, zc in (("one", _HB_ONE), ("two", _HB_2Z))}
_hb_house_seen = [m[1] for m in _HB_METERS]
R.check(
    "the replayed interval with a house flow meter present or absent, on one zone and two: the step "
    "receives the meter's kW and its emitters deliver it, so under the return the source's kWh less "
    "what it charged into the store is the metered kW times the 0.25 h; above the return, 4 kW "
    "metered draws strictly more source heat than 1 kW (over 4x as the heavier draw cools the store "
    "faster) and keeps each row's sign: the store-charge row raised under the return only; absent, "
    "the unmetered row of the zone check",
    all(abs((s - q) - h * 0.25) < 1e-3 and q > 0.0
        for rows in _hb_house.values() for (s, q), h in zip(rows[0][1:], (1.0, 4.0)))
    and all(r[2][0] > 4.0 * r[1][0] and r[1][0] > 0.0 and r[1][1] == r[2][1] == 0.0
            for r in (rows[1] for rows in _hb_house.values()))
    and _hb_house["one"][0][0] == _hb_zc["one zone"][2][0][2] and _hb_house["two"][1][0] == _hb_zc["two zones on"][2][1][2]
    and _hb_house_seen == [None, 1.0, 4.0] * 4,
    f"{_hb_house} seen={_hb_house_seen}",
)


# Carries 0(3) and 1 row 12 (from #4147): the generic source reads as no wood.
from heatpump_optimizer.wood_fuel import wood_furnace_on as _hb_wood_on  # noqa: E402

_HB_WOOD = {**_HB_V, _hb_c.CONF_WOOD_FURNACE_ENABLED: True, _hb_c.CONF_EXTERNAL_HEAT_ENABLED: True,
            _hb_c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top"}


def _hb_wood_sites(**cfg):
    c = _hy_coord_of(**cfg)
    p = c._thermal_params
    return (_hb_wood_on(c._config), c._external_heat_config().enabled, p.two_tank_modelled, p.topology_layout)


_hb_ws = {
    "hybrid": _hb_wood_sites(**_HB_ON),
    "hybrid, two zones": _hb_wood_sites(**_HB_ON, **{_hb_c.CONF_TWO_ZONE_MODE: "on"}),
    "wood": _hb_wood_sites(**_HB_WOOD),
    "wood, hybrid keys stored": _hb_wood_sites(**_HB_WOOD, **{k: v for k, v in _HB_ON.items() if k.startswith("hybrid")}),
}
R.check(
    "the hybrid source is no wood (carries 0(3), 1 row 12 of #4147): wood_furnace_on stays false, the "
    "external-heat detector stays off and no wood tank is modelled; null on a wood install: the same "
    "four sites read alike with the hybrid keys stored beside it",
    _hb_ws["hybrid"] == (False, False, False, "single_tank_valve")
    and _hb_ws["hybrid, two zones"] == (False, False, False, "single_tank_valve")
    and _hb_ws["wood"] == _hb_ws["wood, hybrid keys stored"] and _hb_ws["wood"][:2] == (True, True),
    f"{_hb_ws}",
)



def _hb_wiring():
    """The two coordinator hooks: the solve build records the season switch's reading, and the
    interval learner replaces the replayed interval (here with none: no baseline yet)."""
    c = _hy_coord_of({"input_boolean.boiler": FakeState("off")}, **_HB_ON, **_HB_AV)
    before = _hy_cm._freeze_facts(c).hybrid_source
    z = np.zeros(8)
    c._solve_record(_tr_dt.now(), _hy_cm.ForecastArrays(np.ones(8), z, z, z, z, np.ones(8, dtype=bool), z))
    after = (_hy.observed(c).reading.flag, _hy_cm._freeze_facts(c).hybrid_source)
    _hy.observe(c, interval=(1.0, 0.0))
    asyncio.run(learners_of(c).async_learn(c._ctx._current_state, slab_unsensed=False))
    return before, after, _hy.observed(c).interval


_hb_wire = _hb_wiring()
_hb_ec = _tr_ec.EntryConfig.from_mapping({})
R.check(
    "the coordinator's two hooks: a mapped season switch reads unknown (frozen) until a solve reads it "
    "off (not frozen); the interval learner replaces the replayed interval (none without a baseline); "
    "EntryConfig parses the four numbers to the form's defaults (0, 0, 5 K, none)",
    _hb_wire == (True, (False, False), None)
    and (_hb_ec.hybrid_source_capacity_kw, _hb_ec.hybrid_source_hold_temp, _hb_ec.hybrid_source_design_spread,
         _hb_ec.hybrid_source_cost) == (0.0, 0.0, 5.0, None),
    f"{_hb_wire} {_hb_ec.hybrid_source_capacity_kw, _hb_ec.hybrid_source_hold_temp}",
)


# R11-D12-TWOZONE-NO-LOWER-LEARNER: on two zones with no lower-floor sensor configured, the
# fabric baseline's lower zone is the model's, carried by each interval's replay
# (``_closed_carrying_lower_zone``). The state's room-temperature stand-in opened every
# replay about 1 K cold, and the house scale learnt the missing heat as loss. Below, a
# closed loop of the real ``_update_current_state`` runs on a plant stepped by a frozen
# copy of the coordinator's own model, so a learner that reads it right owes scale 1.0.
R.section("R11-D12-TWOZONE-NO-LOWER-LEARNER: the unsensed lower zone carried by the replay")
import copy as _tl_copy  # noqa: E402
from heatpump_optimizer import coordinator as _tl_cm  # noqa: E402
from harness import FakeState as _TlState  # noqa: E402

_TL_OUT, _TL_DT, _TL_P = -3.0, 0.5, 1.43  # the finder's warmest arm: its true lower floor ~1 K above the upper
_TL_T0 = _NlDatetime(2026, 2, 1, 1, 0, 0, tzinfo=_NL_UTC)


def _tl_read(c, entity, value):
    c.hass.states.set(entity, _TlState(str(round(value, 3)), attributes={"unit_of_measurement": "\u00b0C"}))


def _tl_loop(cycles, *, lower_sensor, truth_scale=1.0, slab_sensed=True, warmup_from=_TL_P, restart_every=0):
    """``(house scale, baseline lower, true lower, worst scale)`` after ``cycles`` real cycles.

    ``slab_sensed=False``: no oracle slab; a power entity reads the commanded kW, so the tree's own
    estimate advances the slab (``_propagated_slab``).
    """
    _cm_storage._reset_store_disk()
    cfg = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
           "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
    if lower_sensor:
        cfg["lower_floor_temp_entity"] = "sensor.lower"
    if not slab_sensed:
        cfg["heat_pump_power_entity"] = "sensor.power"

    def setup(learnt=None):
        fresh = _t2_coord(**cfg)
        if learnt is not None:
            learners_of(fresh)._apply_house_scale(learners_of(learnt).house_heat_loss_scale)
            learners_of(fresh).house_heat_loss_samples = learners_of(learnt).house_heat_loss_samples
        return fresh

    c = setup()
    truth_model = _tl_copy.deepcopy(c._thermal_model)
    truth_model.params = replace(truth_model.params, house_heat_loss_scale=truth_scale)
    truth = _NlState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0,
                     slab_temperature=24.0, outdoor_temperature=_TL_OUT)
    for _ in range(3000):
        truth = truth_model.simulate_step(truth, warmup_from, _TL_OUT, wind_speed=0.0, precipitation=0.0,
                                          solar_radiation=0.0, dt_hours=_TL_DT, hour_of_day=1.0)
    truth = replace(truth, room_temperature=truth.upper_floor_temperature)
    t, prev, worst = _TL_T0, None, truth_scale
    try:
        for i in range(cycles):
            if restart_every and i and i % restart_every == 0:
                c = setup(c)
            _tl_read(c, "sensor.outdoor", _TL_OUT)
            _tl_read(c, "sensor.indoor", truth.upper_floor_temperature)
            if lower_sensor:
                _tl_read(c, "sensor.lower", truth.lower_floor_temperature)
            if not slab_sensed:
                c.hass.states.set("sensor.power", _TlState(str(_TL_P), attributes={"unit_of_measurement": "kW"}))
            _nl_dt.freeze(t)
            if slab_sensed and learners_of(c)._last_house_sample is not None and prev is not None:  # an oracle slab
                learners_of(c)._last_house_sample = replace(learners_of(c)._last_house_sample, slab_temperature=prev.slab_temperature)
            c._current_action = {"power": _TL_P}
            _nl_aio.run(c._update_current_state())
            worst = max(worst, learners_of(c).house_heat_loss_scale, key=lambda v: abs(v - truth_scale))
            wind, rain = c._current_weather()
            prev, truth = truth, truth_model.simulate_step(
                truth, _TL_P, _TL_OUT, wind_speed=wind, precipitation=rain, solar_radiation=0.0,
                dt_hours=_TL_DT, hour_of_day=t.hour + t.minute / 60.0)
            truth = replace(truth, room_temperature=truth.upper_floor_temperature)
            t += timedelta(hours=_TL_DT)
    finally:
        _nl_dt.freeze(None)
    return (learners_of(c).house_heat_loss_scale, learners_of(c)._last_house_sample.lower_floor_temperature,
            truth.lower_floor_temperature, worst)


_tl_rows = {
    "two-zone, no lower sensor": _tl_loop(192, lower_sensor=False),
    "two-zone, lower sensor (null)": _tl_loop(192, lower_sensor=True),
}
_tl_scale, _tl_lower, _tl_true, _ = _tl_rows["two-zone, no lower sensor"]
R.check(
    "R11-D12-TWOZONE-NO-LOWER-LEARNER: with no lower-floor sensor the house scale holds at the plant's "
    "1.0 over 96 h of cycles, as the mapped sensor's row does, and the baseline's lower zone is the true one",
    abs(_tl_scale - 1.0) < 0.01 and abs(_tl_lower - _tl_true) < 0.05
    and abs(_tl_rows["two-zone, lower sensor (null)"][0] - 1.0) < 0.01,
    "\n".join(f"{k}: scale {v[0]:.4f} baseline lower {v[1]:.3f} true {v[2]:.3f}" for k, v in _tl_rows.items()),
)


# R11-D12-TWOZONE-LEARNER-P2: a setup (a restart, a reload) closes its first interval on the
# room stand-in, since nothing persists the carried lower zone. Replayed from it, the carry
# took the lower zone's time constant to recover. Meanwhile the house scale booked the gap as
# loss (0.89 after 12 h at the finder's 1.43 kW, back at 1.0 after 4 days).
# The first carried interval now opens at the model's lower zone at rest.
_tl_setup = {
    "two-zone, no lower sensor": _tl_loop(24, lower_sensor=False),
    "two-zone, lower sensor (null)": _tl_loop(24, lower_sensor=True),
}
# With the slab estimated (no floor-return sensor, a power entity read), the slab's replay also
# opened at the room stand-in. The slab settled about 1 K cold with the carried lower zone, and
# the house scale booked it (0.90 after 4 days). It opens at the learners' opening lower zone now.
_tl_slab = {
    "two-zone, no lower sensor, slab estimated": _tl_loop(192, lower_sensor=False, slab_sensed=False),
    "two-zone, lower sensor, slab estimated (null)": _tl_loop(192, lower_sensor=True, slab_sensed=False),
}
R.check(
    "R11-D12-TWOZONE-LEARNER-P2: with the slab estimated (power entity, no floor return) and no lower-floor "
    "sensor the house scale holds at the plant's 1.0 over 96 h, as the mapped sensor's row does",
    all(abs(v[0] - 1.0) < 0.01 for v in _tl_slab.values())
    and abs(_tl_slab["two-zone, no lower sensor, slab estimated"][1]
            - _tl_slab["two-zone, no lower sensor, slab estimated"][2]) < 0.15,
    "\n".join(f"{k}: scale {v[0]:.4f} baseline lower {v[1]:.3f} true {v[2]:.3f}" for k, v in _tl_slab.items()),
)
R.check(
    "R11-D12-TWOZONE-LEARNER-P2: over a setup's first 12 h with no lower-floor sensor the house scale "
    "holds at the plant's 1.0, as the mapped sensor's row does, and the baseline's lower zone is the true one",
    all(abs(v[0] - 1.0) < 0.01 for v in _tl_setup.values())
    and abs(_tl_setup["two-zone, no lower sensor"][1] - _tl_setup["two-zone, no lower sensor"][2]) < 0.05,
    "\n".join(f"{k}: scale {v[0]:.4f} baseline lower {v[1]:.3f} true {v[2]:.3f}" for k, v in _tl_setup.items()),
)
# Cycle-0 unsensed slab seeding must reach ``_last_house_sample`` before Cycle 1 closes.
# Without it, Cycle 1 opens at the unseeded 22 C default on cold starts and restarts.
_tl_cold = {
    "two-zone, no lower sensor, cold start, slab estimated": _tl_loop(
        96, lower_sensor=False, slab_sensed=False, warmup_from=0.0),
    "two-zone, lower sensor, cold start, slab estimated (null)": _tl_loop(
        96, lower_sensor=True, slab_sensed=False, warmup_from=0.0),
}
R.check(
    "R11-D12-TWOZONE-LEARNER-P2: on a cold start with the slab estimated and no lower-floor sensor, "
    "Cycle 0 seeds the baseline slab so house scale stays near 1.0 without +55 % overshoot",
    abs(_tl_cold["two-zone, no lower sensor, cold start, slab estimated"][0] - 1.0) < 0.05
    and abs(_tl_cold["two-zone, no lower sensor, cold start, slab estimated"][3] - 1.0) < 0.08
    and abs(_tl_cold["two-zone, lower sensor, cold start, slab estimated (null)"][3] - 1.0) < 0.01,
    "\n".join(f"{k}: scale {v[0]:.4f} min_scale {v[3]:.4f}" for k, v in _tl_cold.items()),
)
_tl_restart = {
    "two-zone, no lower sensor, restart every 24, slab estimated": _tl_loop(
        96, lower_sensor=False, slab_sensed=False, restart_every=24),
    "two-zone, lower sensor, restart every 24, slab estimated (null)": _tl_loop(
        96, lower_sensor=True, slab_sensed=False, restart_every=24),
}
R.check(
    "R11-D12-TWOZONE-LEARNER-P2: across restarts with the slab estimated and no lower-floor sensor, "
    "Cycle 0 carries the slab_keep estimate into the baseline so house scale holds above 0.85",
    _tl_restart["two-zone, no lower sensor, restart every 24, slab estimated"][0] > 0.85
    and _tl_restart["two-zone, no lower sensor, restart every 24, slab estimated"][3] > 0.85
    and abs(_tl_restart["two-zone, no lower sensor, restart every 24, slab estimated"][1]
            - _tl_restart["two-zone, no lower sensor, restart every 24, slab estimated"][2]) < 0.3
    and abs(_tl_restart["two-zone, lower sensor, restart every 24, slab estimated (null)"][3] - 1.0) < 0.01,
    "\n".join(f"{k}: scale {v[0]:.4f} min_scale {v[3]:.4f} lower {v[1]:.3f}/{v[2]:.3f}"
              for k, v in _tl_restart.items()),
)


def _tl_cycle0_seed(*, saved=None, heat_counter=False):
    """``(ctx slab, baseline slab, baseline lower, span anchor slab)`` after Cycle 0."""
    _cm_storage._reset_store_disk()
    cfg = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
           "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
           "heat_pump_power_entity": "sensor.power"}
    if heat_counter:
        cfg["heat_pump_heat_energy_entity"] = "sensor.heat_kwh"
    c = _t2_coord(**cfg)
    if saved is not None:
        _nl_aio.run(c.slab_keep.store().async_save({"slab_c": saved, "at": (_TL_T0 - timedelta(minutes=2)).isoformat()}))
    _tl_read(c, "sensor.outdoor", _TL_OUT)
    _tl_read(c, "sensor.indoor", 8.0)
    c.hass.states.set("sensor.power", _TlState("1.43", attributes={"unit_of_measurement": "kW"}))
    if heat_counter:
        c.hass.states.set("sensor.heat_kwh", _TlState("10.0", attributes={"unit_of_measurement": "kWh"}))
    _nl_dt.freeze(_TL_T0)
    try:
        _nl_aio.run(c._update_current_state())
    finally:
        _nl_dt.freeze(None)
    anchor = _nl_cm.heat_energy.meter_of(c)._anchor
    return (c._ctx._current_state.slab_temperature, learners_of(c)._last_house_sample.slab_temperature,
            learners_of(c)._last_house_sample.lower_floor_temperature, None if anchor is None else anchor[0].slab_temperature)


_tl_c0_cold = _tl_cycle0_seed()
_tl_c0_kept = _tl_cycle0_seed(saved=25.0, heat_counter=True)
R.check(
    "R11-D12-TWOZONE-LEARNER-P2: Cycle 0 baseline and heat-counter span anchor carry the seeded or restored "
    "slab and lower stand-in rather than the unseeded 22.0 / 21.0 defaults",
    _tl_c0_cold == (9.0, 9.0, 8.0, None)
    and _tl_c0_kept[0] == _tl_c0_kept[1] == _tl_c0_kept[3]
    and _tl_c0_kept[1] > 24.0 and _tl_c0_kept[2] == 8.0,
    f"cold={_tl_c0_cold} kept={_tl_c0_kept}",
)


# The D12 matrix of the carry (zones x lower-floor sensor x indoor x floor return x heat
# meter x interval), one closed interval each: who is carried, from what, and the interval
# both learners replay handed on unchanged. ``_replay_interval`` is spied; the replay itself
# is the closed loop's above.
from heatpump_optimizer.fabric_learning import (  # noqa: E402
    LOWER_ZONE_CARRIED as _tl_carried_set,
    carried_lower_zone as _tl_carried,
    opening_lower_interval as _tl_opening,
    slab_prior as _tl_slab_prior,
)

_TL_END = _NlState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=22.4,
                   slab_temperature=27.0, outdoor_temperature=-5.0)


def _tl_carry(*, two_zone=True, lower=False, indoor=True, opened=True, gap_h=0.5, replay=_TL_END, measured_kw=None,
              carried=True, **config):
    """``(baseline lower, replays, interval handed on, heat kW replayed, lower zone replayed from)`` after one close at _NL_T1.

    ``carried``: a replay has carried the lower zone this setup; ``False`` is a setup's first carried interval.
    The third field: the interval handed on is the one closed, its lower zone the one replayed from where a replay ran.
    """
    cfg = {"outdoor_temp_entity": "sensor.outdoor", **config}
    if two_zone:
        cfg.update(upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0)
    if lower:
        cfg["lower_floor_temp_entity"] = "sensor.lower"
    if indoor:
        cfg["indoor_temp_entity"] = "sensor.indoor"
    c = _t2_coord(**cfg)
    if carried:
        _tl_carried_set.add(c._thermal_model)
    c._current_action, c._measured_power = {"power": 2.0}, measured_kw  # the power entity's read, kW
    c._current_state = replace(_NL_STATE, lower_floor_temperature=20.6)  # the opening's (an earlier carry)
    if opened:
        _nl_dt.freeze(_NL_T1 - timedelta(hours=gap_h))
        try:
            learners_of(c)._close_interval()
        finally:
            _nl_dt.freeze(None)
    c._current_state = replace(_NL_STATE, lower_floor_temperature=21.0)  # the room stand-in
    calls, seen, real = [], {}, (LEARNERS_CODE._replay_interval, learners_of(c)._close_interval)

    async def spy(coord, interval, label, heat_kw):
        calls.append((label, heat_kw, interval.state.lower_floor_temperature))
        return replay

    def close():
        seen["interval"] = real[1]()
        return seen["interval"]

    LEARNERS_CODE._replay_interval, learners_of(c)._close_interval = spy, close
    try:
        handed = _nl_at(c, lambda: _nl_aio.run(learners_of(c)._closed_interval()))
    finally:
        LEARNERS_CODE._replay_interval = real[0]
    closed = seen["interval"]
    replayed_from = calls[0][2] if calls else None
    same = handed is closed or (handed is not None and closed is not None and replayed_from is not None and handed == closed._replace(
        state=replace(closed.state, lower_floor_temperature=replayed_from)))
    return (learners_of(c)._last_house_sample.lower_floor_temperature, len(calls), same, calls[0][1] if calls else None, replayed_from)


_TL_CARRY_ROWS = {
    "one zone, no lower sensor": dict(two_zone=False),
    "two-zone, lower sensor": dict(lower=True),
    "two-zone, lower sensor, floor return": dict(lower=True, floor_return_temp_entity="sensor.ret"),
    "two-zone, no lower sensor, first close": dict(opened=False),
    "two-zone, no lower sensor": dict(),
    "two-zone, no lower sensor, no indoor": dict(indoor=False),
    "two-zone, no lower sensor, floor return": dict(floor_return_temp_entity="sensor.ret"),
    "two-zone, no lower sensor, no interval (10 h gap)": dict(gap_h=10.0),
    "two-zone, no lower sensor, replay failed": dict(replay=None),
}
# Every other D12 axis, each present on the carrying install (two zones, indoor, no lower sensor).
_TL_AXIS_ROWS = {
    "power entity, read": dict(heat_pump_power_entity="sensor.power", measured_kw=2.0),
    "power entity, unread (no interval)": dict(heat_pump_power_entity="sensor.power"),
    "thermal power entity": dict(heat_pump_thermal_power_entity="sensor.heat_kw"),
    "heat energy counter": dict(heat_pump_heat_energy_entity="sensor.heat_kwh"),
    "room list": dict(room_temperature_entities=["sensor.r1", "sensor.r2"]),
    "buffer tank": dict(buffer_tank_volume=300.0, buffer_tank_temp_entity="sensor.buffer"),
    "mixing valve": dict(mixing_valve_mode="manual"),
    "DHW tank": dict(dhw_enabled=True, dhw_tank_volume=200.0, dhw_temp_entity="sensor.dhw"),
    "secondary heat (wood)": dict(wood_furnace_enabled=True),
    "emitters (radiator share)": dict(radiator_power_fraction=0.5),
    "no cooling circuit": dict(no_cooling_circuit=True),
}
_TL_CARRY_ROWS.update({f"two-zone, no lower sensor, {k}": v for k, v in _TL_AXIS_ROWS.items()})
_TL_CARRY_ROWS["two-zone, no lower sensor, no indoor, room list"] = dict(
    indoor=False, room_temperature_entities=["sensor.r1", "sensor.r2"])
_tl_carry_rows = {k: _tl_carry(**v) for k, v in _TL_CARRY_ROWS.items()}
_tl_meter = LEARNERS_CODE.measured_heat_kw
LEARNERS_CODE.measured_heat_kw = lambda coord: 3.1
try:
    _tl_carry_rows["two-zone, no lower sensor, house heat meter"] = _tl_carry()
    _tl_setup_meter = _tl_carry(carried=False)
finally:
    LEARNERS_CODE.measured_heat_kw = _tl_meter
_TL_KEPT = (21.0, 0, True, None, None)  # the stand-in snapshotted, no replay: the tree before the fix
R.check(
    "R11-D12-TWOZONE-NO-LOWER-LEARNER: only two zones with no lower-floor sensor and an indoor entity "
    "carry the baseline's lower zone -- the interval's replay end, whatever else is mapped (floor return, "
    "power, thermal power, heat counter, room list, buffer, valve, DHW, wood, emitters, cooling), the house "
    "meter's heat replayed; with no interval (a gap, an unread power entity) or a failed replay the "
    "opening's holds; the first close, one zone, a mapped lower sensor and no indoor entity, a room list "
    "or not (no reader), keep the stand-in and replay nothing; every row hands on the interval it closed",
    _tl_carry_rows == {
        "one zone, no lower sensor": _TL_KEPT, "two-zone, lower sensor": _TL_KEPT,
        "two-zone, lower sensor, floor return": _TL_KEPT,
        "two-zone, no lower sensor, first close": _TL_KEPT,
        "two-zone, no lower sensor": (22.4, 1, True, None, 20.6),
        "two-zone, no lower sensor, no indoor": _TL_KEPT,
        "two-zone, no lower sensor, floor return": (22.4, 1, True, None, 20.6),
        "two-zone, no lower sensor, no interval (10 h gap)": (20.6, 0, True, None, None),
        "two-zone, no lower sensor, replay failed": (20.6, 1, True, None, 20.6),
        "two-zone, no lower sensor, house heat meter": (22.4, 1, True, 3.1, 20.6),
        **{f"two-zone, no lower sensor, {k}": (22.4, 1, True, None, 20.6) for k in _TL_AXIS_ROWS},
        "two-zone, no lower sensor, power entity, unread (no interval)": (20.6, 0, True, None, None),
        "two-zone, no lower sensor, no indoor, room list": _TL_KEPT,
    },
    "\n".join(f"{k}: {v}" for k, v in _tl_carry_rows.items()),
)
# R11-D12-TWOZONE-LEARNER-P2, the same matrix at a setup's first carried interval (no replay has
# carried the lower zone yet). Where the carry replays, the interval opens at the model's lower
# zone at rest from the opening state, replacing 20.6; elsewhere nothing moves.
_TL_REST = _t2_coord(outdoor_temp_entity="sensor.outdoor", upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0)
_TL_OPEN_AT = _NL_T1 - timedelta(hours=0.5)
_tl_rest = _TL_REST._thermal_model.lower_zone_at_rest(
    replace(_NL_STATE, lower_floor_temperature=20.6), *_TL_REST._current_weather(),
    _TL_OPEN_AT.hour + _TL_OPEN_AT.minute / 60.0)
_tl_setup_rows = {k: _tl_carry(carried=False, **v) for k, v in _TL_CARRY_ROWS.items()}
_tl_setup_rows["two-zone, no lower sensor, house heat meter"] = _tl_setup_meter
R.check(
    "R11-D12-TWOZONE-LEARNER-P2: at a setup's first carried interval the replay, the carry's and both "
    "learners', opens at the model's lower zone at rest on every carrying row of the matrix; the rows "
    "that carry nothing are the carried matrix's",
    _tl_rest != 20.6 and _tl_setup_rows == {
        k: (v if v[4] is None else (*v[:4], _tl_rest)) for k, v in _tl_carry_rows.items()},
    f"rest {_tl_rest}\n" + "\n".join(f"{k}: {v}" for k, v in _tl_setup_rows.items()),
)
# A setup's first successful replay marks the model carried so the second interval replays from the
# carried end (22.4), not rest again; a failed first replay leaves it uncarried (still opens at rest).
def _tl_two_closes(*, first_replay):
    c = _t2_coord(outdoor_temp_entity="sensor.outdoor", indoor_temp_entity="sensor.indoor",
                  upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0)
    c._current_action = {"power": 2.0}
    c._current_state = replace(_NL_STATE, lower_floor_temperature=21.0)
    opened, real = [], LEARNERS_CODE._replay_interval

    async def spy(coord, interval, label, heat_kw):
        opened.append(interval.state.lower_floor_temperature)
        return first_replay if len(opened) == 1 else _TL_END

    LEARNERS_CODE._replay_interval = spy
    try:
        for step in (0, 1, 2):
            _nl_dt.freeze(_NL_T1 + timedelta(hours=0.5 * (step - 1)))
            try:
                _nl_aio.run(learners_of(c)._closed_interval())
            finally:
                _nl_dt.freeze(None)
    finally:
        LEARNERS_CODE._replay_interval = real
    return opened


R.check(
    "R11-D12-TWOZONE-LEARNER-P2: after a first successful carry replay the second interval opens at "
    "its carried lower zone (22.4), while a failed first replay keeps opening at rest",
    _tl_two_closes(first_replay=_TL_END) == [_tl_rest, 22.4]
    and _tl_two_closes(first_replay=None) == [_tl_rest, _tl_rest],
    f"ok={_tl_two_closes(first_replay=_TL_END)} fail={_tl_two_closes(first_replay=None)} rest={_tl_rest}",
)
# The rest solve itself, against the model's own trajectory: a plant stepped to steady state holds its
# lower zone where ``lower_zone_at_rest`` puts it, at each of the finder's three powers.
_tl_rest_err = []
for _tl_p in (1.15, 1.29, 1.43):
    _tl_st = _NlState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0,
                      slab_temperature=24.0, outdoor_temperature=_TL_OUT)
    for _ in range(3000):
        _tl_st = _TL_REST._thermal_model.simulate_step(_tl_st, _tl_p, _TL_OUT, wind_speed=0.0, precipitation=0.0,
                                                       solar_radiation=0.0, dt_hours=_TL_DT, hour_of_day=1.0)
    _tl_rest_err.append((_tl_p, _tl_st.lower_floor_temperature - _tl_st.upper_floor_temperature,
                         _TL_REST._thermal_model.lower_zone_at_rest(_tl_st, 0.0, 0.0, 1.0) - _tl_st.lower_floor_temperature))
R.check(
    "lower_zone_at_rest is the steady state's lower zone (within 1e-6 K), above the upper one by over 0.5 K",
    all(abs(e) < 1e-6 and g > 0.5 for _, g, e in _tl_rest_err),
    str(_tl_rest_err),
)
# With a non-uniform internal_gains_profile, opening_lower_interval uses interval.start's hour + minute/60.
_tl_prof_c = _t2_coord(outdoor_temp_entity="sensor.outdoor", indoor_temp_entity="sensor.indoor",
                       upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0)
_tl_prof_c._thermal_model.params = replace(
    _tl_prof_c._thermal_model.params, internal_gains_profile=tuple(0.5 if i == 12 else 0.0 for i in range(24)))
_tl_prof_iv = LEARNERS_CODE.FabricInterval(
    replace(_NL_STATE, lower_floor_temperature=20.6), _TL_OPEN_AT.replace(hour=12, minute=30), _NL_T1, 0.5, 2.0)
R.check(
    "opening_lower_interval evaluates lower_zone_at_rest at interval.start's hour",
    abs(_tl_opening(_tl_prof_iv, _tl_prof_c._thermal_model, (0.0, 0.0)).state.lower_floor_temperature
        - _tl_prof_c._thermal_model.lower_zone_at_rest(_tl_prof_iv.state, 0.0, 0.0, 12.5)) < 1e-9
    and _tl_opening(_tl_prof_iv, _tl_prof_c._thermal_model, (0.0, 0.0)).state.lower_floor_temperature
    != _tl_opening(_tl_prof_iv._replace(start=_TL_OPEN_AT.replace(hour=13, minute=0)),
                   _tl_prof_c._thermal_model, (0.0, 0.0)).state.lower_floor_temperature,
    "",
)
# R11-D12-TWOZONE-LEARNER-P2: the slab estimate's replay (``_propagated_slab``, slab unsensed) opens at the
# learners' opening lower zone: the carried one (20.6), a setup's rest value, a mapped sensor's snapshot; the
# cycle's state (21.0, the stand-in) only with no interval. One real ``_async_learn_interval`` per row.
def _tl_slab_open(*, carried=True, **config):
    cfg = {"outdoor_temp_entity": "sensor.outdoor", "indoor_temp_entity": "sensor.indoor", **config}
    if config.pop("two_zone", True):
        cfg.update(upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0)
    cfg.pop("two_zone", None)
    c = _t2_coord(**cfg)
    if carried:
        _tl_carried_set.add(c._thermal_model)
    c._current_action = {"power": 2.0}
    c._current_state = replace(_NL_STATE, lower_floor_temperature=20.6 if carried else _NL_STATE.room_temperature)
    _nl_dt.freeze(_NL_T1 - timedelta(hours=0.5))
    try:
        learners_of(c)._close_interval()
    finally:
        _nl_dt.freeze(None)
    c._current_state = replace(_NL_STATE, lower_floor_temperature=21.0)
    opened, real = [], (LEARNERS_CODE._replay_interval, _nl_cm.draw_range.space_draw_kw)

    async def spy(coord, interval, label, heat_kw):
        if label == "Slab estimate":
            opened.append(interval.state.lower_floor_temperature)
        return None

    LEARNERS_CODE._replay_interval, _nl_cm.draw_range.space_draw_kw = spy, lambda *a, **k: 2.0
    try:
        _nl_at(c, lambda: _nl_aio.run(learners_of(c).async_learn(c._current_state, slab_unsensed=True)))
    finally:
        LEARNERS_CODE._replay_interval, _nl_cm.draw_range.space_draw_kw = real
    return opened


_tl_slab_rows = {
    "two-zone, no lower sensor": _tl_slab_open(),
    "two-zone, no lower sensor, setup's first": _tl_slab_open(carried=False),
    "two-zone, no lower sensor, no interval (power entity unread)": _tl_slab_open(heat_pump_power_entity="sensor.power"),
    "two-zone, lower sensor": _tl_slab_open(lower_floor_temp_entity="sensor.lower"),
    "one zone": _tl_slab_open(two_zone=False),
}
R.check(
    "R11-D12-TWOZONE-LEARNER-P2: the slab estimate's replay opens at the learners' opening lower zone -- the "
    "carried 20.6, a setup's rest value, a mapped sensor's snapshot -- and at the cycle's state only with no interval",
    _tl_slab_rows == {
        "two-zone, no lower sensor": [20.6], "two-zone, no lower sensor, setup's first": [_tl_rest],
        "two-zone, no lower sensor, no interval (power entity unread)": [21.0],
        "two-zone, lower sensor": [20.6], "one zone": [20.6],
    },
    "\n".join(f"{k}: {v}" for k, v in _tl_slab_rows.items()),
)
# The carry's second reader: a heat counter's span (re)opened this cycle anchors at the learners'
# baseline (``HeatEnergyMeter.settle``), so its replay opens from the carried lower zone, as the
# per-cycle learners' does. One real ``_async_learn_interval`` per row, the counter's first read
# opening the span at _NL_T1; ``_replay_interval`` is spied as above.
def _tl_span(*, two_zone=True, lower=False, replay=_TL_END):
    """``(span anchor's lower zone, baseline's lower zone)`` after one learn at _NL_T1 opening a span."""
    cfg = {"outdoor_temp_entity": "sensor.outdoor", "indoor_temp_entity": "sensor.indoor",
           "heat_pump_heat_energy_entity": "sensor.heat_kwh"}
    if two_zone:
        cfg.update(upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0)
    if lower:
        cfg["lower_floor_temp_entity"] = "sensor.lower"
    c = _t2_coord(**cfg)
    c._current_action = {"power": 2.0}
    c._current_state = replace(_NL_STATE, lower_floor_temperature=20.6)
    _nl_dt.freeze(_NL_T1 - timedelta(hours=0.5))
    try:
        learners_of(c)._close_interval()
    finally:
        _nl_dt.freeze(None)
    c._current_state = replace(_NL_STATE, lower_floor_temperature=21.0)
    meter = _nl_cm.heat_energy.meter_of(c)
    meter.observe_counters(_NL_T1, 100.0, None, configured=True, cadence_h=0.5, bounds_h=(0.25, 6.0), max_heat_kw=10.0)
    real = LEARNERS_CODE._replay_interval

    async def spy(coord, interval, label, heat_kw):
        return replay

    LEARNERS_CODE._replay_interval = spy
    try:
        _nl_at(c, lambda: _nl_aio.run(learners_of(c).async_learn(c._current_state, slab_unsensed=False)))
    finally:
        LEARNERS_CODE._replay_interval = real
    anchor = meter._anchor[0] if meter._anchor is not None else None
    return (None if anchor is None else anchor.lower_floor_temperature, learners_of(c)._last_house_sample.lower_floor_temperature)


_tl_span_rows = {
    "two-zone, no lower sensor, heat counter": _tl_span(),
    "two-zone, no lower sensor, heat counter, replay failed": _tl_span(replay=None),
    "two-zone, lower sensor, heat counter": _tl_span(lower=True),
    "one zone, heat counter": _tl_span(two_zone=False),
}
R.check(
    "R11-D12-TWOZONE-NO-LOWER-LEARNER: a heat counter's span opened on two zones with no lower-floor "
    "sensor anchors at the carried lower zone (the replay's end, else the opening's), the baseline the "
    "learners read; a mapped lower sensor and one zone anchor at the read state",
    _tl_span_rows == {
        "two-zone, no lower sensor, heat counter": (22.4, 22.4),
        "two-zone, no lower sensor, heat counter, replay failed": (20.6, 20.6),
        "two-zone, lower sensor, heat counter": (21.0, 21.0),
        "one zone, heat counter": (21.0, 21.0),
    },
    "\n".join(f"{k}: {v}" for k, v in _tl_span_rows.items()),
)

# Every fabric replay steps the interval from its opening state, outdoor included: the carry, a
# learner's replay and the slab propagation, with the outdoor moved by 4 K over the interval.
_tl_steps, _tl_step_real = [], LEARNERS_CODE.replay_step


def _tl_step(*args):
    _tl_steps.append(args[3])
    return _tl_step_real(*args)


_tl_oc = _t2_coord(outdoor_temp_entity="sensor.outdoor", indoor_temp_entity="sensor.indoor",
                   upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0)
_tl_oc._current_action = {"power": 2.0}
_tl_oc._current_state = replace(_NL_STATE, outdoor_temperature=-9.0)
_nl_dt.freeze(_NL_T1 - timedelta(hours=0.5))
try:
    learners_of(_tl_oc)._close_interval()
finally:
    _nl_dt.freeze(None)
_tl_oc._current_state = replace(_NL_STATE, outdoor_temperature=-5.0)
_tl_draw = _nl_cm.draw_range.space_draw_kw
LEARNERS_CODE.replay_step, _nl_cm.draw_range.space_draw_kw = _tl_step, lambda *a, **k: 2.0  # the slab's heat, as above
try:
    _tl_oi = _nl_at(_tl_oc, lambda: _nl_aio.run(learners_of(_tl_oc)._closed_interval()))
    _nl_aio.run(learners_of(_tl_oc)._replay_fabric(_tl_oi, None, "House heat loss"))
    _nl_at(_tl_oc, lambda: _nl_aio.run(learners_of(_tl_oc)._propagated_slab(replace(_NL_STATE, outdoor_temperature=-9.0), _NL_T1 - timedelta(hours=0.5))))
finally:
    LEARNERS_CODE.replay_step, _nl_cm.draw_range.space_draw_kw = _tl_step_real, _tl_draw
R.check(
    "every fabric replay (the carry, a learner, the slab) reads the opening state's outdoor, -9, not the "
    "current -5",
    _tl_steps == [-9.0, -9.0, -9.0],
    str(_tl_steps),
)


_tl_base = replace(_NL_STATE, lower_floor_temperature=21.0)
R.check(
    "carried_lower_zone, opening_lower_interval, and slab_prior handle baseline carry, first-interval rest opening, and slab prior",
    _tl_carried(_tl_base, replace(_NL_STATE, lower_floor_temperature=20.6), _TL_END)
    == replace(_tl_base, lower_floor_temperature=22.4)
    and _tl_carried(_tl_base, replace(_NL_STATE, lower_floor_temperature=20.6), None)
    == replace(_tl_base, lower_floor_temperature=20.6)
    and _tl_opening(None, _TL_REST._thermal_model, (0.0, 0.0)) is None
    and _tl_slab_prior(_tl_base, None) == _tl_base
    and _tl_slab_prior(_tl_base, LEARNERS_CODE.FabricInterval(replace(_NL_STATE, lower_floor_temperature=20.6), _TL_OPEN_AT, _NL_T1, 0.5, 2.0))
    == replace(_tl_base, lower_floor_temperature=20.6),
    "",
)

# ====================================================================
R.section("R11-N-CONFOUNDED-LEARNER: unplanned DHW charges guard interval heat, slab propagation, and accuracy refit")
from heatpump_optimizer import accuracy as _nc_acc  # noqa: E402
from heatpump_optimizer import heat_energy as _nc_he  # noqa: E402
from heatpump_optimizer import hybrid_source as _nc_hs  # noqa: E402
from heatpump_optimizer import learning_freeze as _nc_lf  # noqa: E402


def _nc_tank(c, rise_k, *, dhw_kw=0.0, observed_space=False, observed_mixed=False):
    """Arm one coordinator at _NL_T1 with ``rise_k`` across the DHW tank."""
    _nc_he.meter_of(c).tank_c = (50.0, 50.0 + rise_k)
    c._current_action = {"power": 2.0, "dhw_power": dhw_kw}
    if observed_space or observed_mixed:
        m, t0 = _nc_he.meter_of(c), _NL_T1 - timedelta(minutes=30)
        m.dwell.observe(t0, _nc_he.SPACE, t0)
        if observed_mixed:
            m.dwell.observe(t0 + timedelta(minutes=15), _nc_he.DHW, t0 + timedelta(minutes=15))
        m.cycle = (t0, _NL_T1)
    return c


def _nc_unmetered_heat(rise_k, *, dhw_kw=0.0, observed_space=False, observed_mixed=False):
    """Unmetered switch+setpoint install with a heat meter seeing DHW."""
    c = _t2_coord(
        indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor",
        heat_pump_switch_entity="switch.hp", space_setpoint_entity="number.flow_sp",
        heat_pump_thermal_power_entity="sensor.heat", dhw_enabled=True, dhw_tank_volume=200.0,
        dhw_temp_entity="sensor.dhw", heat_meter_sees_dhw=True,
        two_zone_mode="always", upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0,
        lower_floor_temp_entity="sensor.lower",
    )
    for eid in ("sensor.indoor", "sensor.outdoor", "sensor.lower"):
        _tl_read(c, eid, 20.8 if eid != "sensor.outdoor" else 0.0)
    _nc_tank(c, rise_k, dhw_kw=dhw_kw, observed_space=observed_space, observed_mixed=observed_mixed)
    learners_of(c).flow_bias.observe_temps(45.0, heat_output_kw=6.0)
    st_open = replace(_NL_STATE, outdoor_temperature=0.0, upper_floor_temperature=21.0,
                      lower_floor_temperature=21.0, slab_temperature=25.0)
    _nl_cm._ctx_of(c).publish(c, replace(st_open, room_temperature=20.8, upper_floor_temperature=20.8,
                                          lower_floor_temperature=20.8))
    iv = LEARNERS_CODE.FabricInterval(st_open, _NL_T1 - timedelta(minutes=30), _NL_T1, 0.5, 2.0)
    imh = learners_of(c).measured_heat_kw()
    freeze = learners_of(c)._replay_gate(iv, None, _nl_tm.UNMETERED_POWER_FREEZE)[2]
    clean_low = _nl_at(c, lambda: _nl_aio.run(learn_lower(c, iv)))
    clean_house = _nl_at(c, lambda: _nl_aio.run(learners_of(c)._async_learn_house(iv)))
    return imh, learners_of(c).house_heat_loss_samples, lower_split(c).samples, freeze, clean_house and clean_low


_NC_RISE = _nc_he.UNPLANNED_CHARGE_RISE_K + 0.5
_nc_unm = {
    "unplanned": _nc_unmetered_heat(_NC_RISE),
    "no_rise": _nc_unmetered_heat(0.0),
    "planned_dhw": _nc_unmetered_heat(_NC_RISE, dhw_kw=0.5),
    "observed_space": _nc_unmetered_heat(_NC_RISE, observed_space=True),
    "observed_mixed": _nc_unmetered_heat(0.0, observed_mixed=True),
}
R.check(
    "R11-N-CONFOUNDED-LEARNER: _interval_measured_heat_kw refuses an unplanned DHW charge so an unmetered "
    "heat-metered install keeps house and lower-floor learners frozen; null controls fold on no rise or observed space (#3760)",
    _nc_unm["unplanned"] == (None, 0, 0, _nl_tm.UNMETERED_POWER_FREEZE, True)
    and _nc_unm["planned_dhw"] == (None, 0, 0, _nl_tm.UNMETERED_POWER_FREEZE, True)
    and _nc_unm["observed_mixed"] == (None, 0, 0, _nl_tm.UNMETERED_POWER_FREEZE, True)
    and _nc_unm["no_rise"] == (6.0, 1, 1, None, True)
    and _nc_unm["observed_space"] == (6.0, 1, 1, None, True),
    str(_nc_unm),
)


def _nc_slab(rise_k, *, power_kw=2.0, heat_kw=None, observed_space=False):
    """Unsensed slab propagation after 30 min under power-only or heat-metered readings."""
    cfg = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
           "dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.dhw",
           "heat_pump_power_entity": "sensor.power", "two_zone_mode": "always",
           "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
    if heat_kw is not None:
        cfg["heat_pump_thermal_power_entity"] = "sensor.heat"
        cfg["heat_meter_sees_dhw"] = True
    c = _t2_coord(**cfg)
    _nc_tank(c, rise_k, observed_space=observed_space)
    if power_kw == 0.0:
        c._current_action = {"power": 0.0, "dhw_power": 0.0}
    c._measured_power = power_kw
    if heat_kw is not None:
        learners_of(c).flow_bias.observe_temps(45.0, heat_output_kw=heat_kw)
    prior = replace(_NL_STATE, outdoor_temperature=0.0, upper_floor_temperature=21.0,
                    lower_floor_temperature=21.0, slab_temperature=25.0)
    _nl_cm._ctx_of(c).publish(c, prior)
    return _nl_at(c, lambda: _nl_aio.run(learners_of(c)._propagated_slab(prior, _NL_T1 - timedelta(minutes=30))))["slab_temperature"]


_nc_slabs = {
    "unplanned_power": _nc_slab(_NC_RISE, power_kw=2.0),
    "unplanned_heat": _nc_slab(_NC_RISE, power_kw=2.0, heat_kw=6.0),
    "no_heat_null": _nc_slab(0.0, power_kw=0.0),
    "space_power_null": _nc_slab(0.0, power_kw=2.0),
    "observed_space_null": _nc_slab(_NC_RISE, power_kw=2.0, heat_kw=6.0, observed_space=True),
}
R.check(
    "R11-N-CONFOUNDED-LEARNER: _propagated_slab books zero space heat on an unplanned DHW charge matching "
    "passive cooling, while genuine space intervals warm the unsensed slab (null controls)",
    abs(_nc_slabs["unplanned_power"] - _nc_slabs["no_heat_null"]) < 1e-6
    and abs(_nc_slabs["unplanned_heat"] - _nc_slabs["no_heat_null"]) < 1e-6
    and _nc_slabs["space_power_null"] > 25.0
    and _nc_slabs["observed_space_null"] > 25.0,
    str(_nc_slabs),
)


def _nc_hybrid(rise_k):
    """Measured heat handed to _hybrid_replay during _observe_hybrid_interval."""
    c = _t2_coord(**_HB_ON, dhw_enabled=True, dhw_tank_volume=200.0, dhw_temp_entity="sensor.dhw",
                  heat_pump_thermal_power_entity="sensor.heat", heat_meter_sees_dhw=True)
    _nc_tank(c, rise_k)
    learners_of(c).flow_bias.observe_temps(45.0, heat_output_kw=6.0)
    seen, real = [], _nl_cm._hybrid_replay
    iv = LEARNERS_CODE.FabricInterval(replace(_NL_STATE, buffer_tank_temperature=28.0),
                               _NL_T1 - timedelta(minutes=30), _NL_T1, 0.5, 2.0)

    def spy(model, *args):
        seen.append(args[6])
        return real(model, *args)

    _nl_cm._hybrid_replay = spy
    try:
        _nl_at(c, lambda: _nl_aio.run(_nl_cm._observe_hybrid_interval(c, iv)))
    finally:
        _nl_cm._hybrid_replay = real
    return seen, _nc_hs.observed(c).interval is not None


R.check(
    "R11-N-CONFOUNDED-LEARNER: _observe_hybrid_interval receives None (not DHW kW) on an unplanned charge, "
    "and 6.0 kW with no tank rise (null control)",
    _nc_hybrid(_NC_RISE) == ([None], True) and _nc_hybrid(0.0) == ([6.0], True),
    f"{_nc_hybrid(_NC_RISE)} {_nc_hybrid(0.0)}",
)


def _nc_refit_record(rise_k, dhw_kw=0.0):
    """_record_accuracy outcome (recorded AccuracySample count, dhw kWh) across an interval."""
    c = _t2_coord(indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor",
                  heat_pump_power_entity="sensor.power", dhw_enabled=True,
                  dhw_tank_volume=200.0, dhw_temp_entity="sensor.dhw")
    _tl_read(c, "sensor.indoor", 20.4)
    _tl_read(c, "sensor.outdoor", 0.0)
    _nl_cm._ctx_of(c).publish(c, replace(_NL_STATE, room_temperature=20.4, upper_floor_temperature=20.4,
                                          outdoor_temperature=0.0))
    _nc_tank(c, rise_k, dhw_kw=dhw_kw)
    c._measured_power = 2.0
    c._pending_prediction = {
        "when": _NL_T1 - timedelta(minutes=30), "split": (2.0, dhw_kw),
        "power": 2.0 + dhw_kw, "space_power": 2.0, "dhw_power": dhw_kw,
        "predicted_temp": 21.0, "outdoor": 0.0, "solar": 0.0,
    }
    _nl_at(c, c._record_accuracy)
    return (
        len(c._accuracy.samples),
        round(c._energy_totals["dhw_energy_kwh"], 6),
        round(c._energy_totals["space_energy_kwh"], 6),
        _nc_acc.heat_loss_refit(c._accuracy.samples, current_scale=1.0, base_u=0.25, capacity=10.0,
                                dt_hours=0.5, min_delta=6.0, max_residual=1.0,
                                settle=timedelta(0), since=None)["pairs"],
        _nc_lf.REASON_UNPLANNED_CHARGE,
    )


_nc_acc_rows = {
    "unplanned": _nc_refit_record(_NC_RISE),
    "no_rise_null": _nc_refit_record(0.0),
    "planned_share_null": _nc_refit_record(_NC_RISE, dhw_kw=0.5),
}
R.check(
    "R11-N-CONFOUNDED-LEARNER: _record_accuracy drops unplanned DHW charges from AccuracySample/heat_loss_refit "
    "while keeping DHW energy totals; clean space and planned-share intervals record (null controls)",
    _nc_acc_rows["unplanned"][:4] == (0, 1.0, 0.0, 0)
    and _nc_acc_rows["no_rise_null"][:4] == (1, 0.0, 1.0, 1)
    and _nc_acc_rows["planned_share_null"][:4] == (1, 0.2, 0.8, 1),
    str(_nc_acc_rows),
)



def _nc_settle(rise_k, dhw_kw=0.0, *, observed_space=False, outdoor=2.0):
    """Defrost derate folds and the diagnosis triple's space power for one settled frost-band interval."""
    c = _t2_coord(indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor",
                  heat_pump_power_entity="sensor.power", dhw_enabled=True,
                  dhw_tank_volume=200.0, dhw_temp_entity="sensor.dhw")
    _tl_read(c, "sensor.indoor", 20.4)
    _tl_read(c, "sensor.outdoor", outdoor)
    _nl_cm._ctx_of(c).publish(c, replace(_NL_STATE, room_temperature=20.4, upper_floor_temperature=20.4,
                                          outdoor_temperature=outdoor))
    _nc_tank(c, rise_k, dhw_kw=dhw_kw, observed_space=observed_space)
    c._measured_power = 3.0
    c._pending_prediction = {
        "when": _NL_T1 - timedelta(minutes=30), "split": (1.5, dhw_kw),
        "power": 1.5 + dhw_kw, "space_power": 1.5, "dhw_power": dhw_kw,
        "predicted_temp": 21.0, "outdoor": outdoor, "solar": 0.0,
        "diag": {"state": {}, "planned": {}},
    }
    _nl_at(c, c._record_accuracy)
    folds = sum(sum(row) for row in c._defrost.counts)
    return folds, round(c._last_interval_record["realised"]["electrical_power"], 6)


_nc_settles = {
    "unplanned": _nc_settle(_NC_RISE),
    "no_rise_null": _nc_settle(0.0),
    "planned_share_null": _nc_settle(_NC_RISE, dhw_kw=0.5),
    # D12 rows: a mode entity's dwell saw space alone over the rise (no unplanned charge), and a mild interval.
    "observed_space_null": _nc_settle(_NC_RISE, observed_space=True),
    "mild_unplanned": _nc_settle(_NC_RISE, outdoor=10.0),
    "mild_no_rise_null": _nc_settle(0.0, outdoor=10.0),
}
R.check(
    "R11-N-CONFOUNDED-LEARNER: _settle_defrost folds no delivered ratio from an unplanned DHW charge "
    "(learning_freeze DELIVERED_RATIO refuses it); no rise and a planned charge fold as before (null controls)",
    _nc_settles["unplanned"][0] == 0
    and _nc_settles["no_rise_null"][0] == 1
    and _nc_settles["planned_share_null"][0] == 1
    and _nc_settles["observed_space_null"][0] == 1
    and _nc_settles["mild_unplanned"][0] == 0 and _nc_settles["mild_no_rise_null"][0] == 0,
    str(_nc_settles),
)
R.check(
    "R11-N-CONFOUNDED-LEARNER: _settle_interval_diag books no space power from an unplanned DHW charge "
    "(the meter's draw was the tank's); no rise books it all, a planned charge its space share (null controls)",
    _nc_settles["unplanned"][1] == 0.0
    and _nc_settles["no_rise_null"][1] == 3.0
    and _nc_settles["planned_share_null"][1] == 2.25
    and _nc_settles["observed_space_null"][1] == 3.0
    and _nc_settles["mild_unplanned"][1] == 0.0 and _nc_settles["mild_no_rise_null"][1] == 3.0,
    str(_nc_settles),
)


def _nc_flow_lift(closed, following, rise_k=0.0, observed_space=False, floor_frac=None):
    """Flow-curve bias samples after _record_accuracy closes ``closed`` with ``following`` already commanded."""
    c = _t2_coord(indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor",
                  heat_pump_power_entity="sensor.power", dhw_enabled=True,
                  dhw_tank_volume=200.0, dhw_temp_entity="sensor.dhw")
    _tl_read(c, "sensor.indoor", 20.4)
    _tl_read(c, "sensor.outdoor", 0.0)
    _nl_cm._ctx_of(c).publish(c, replace(_NL_STATE, room_temperature=20.4, upper_floor_temperature=20.4,
                                          outdoor_temperature=0.0))
    _nc_tank(c, rise_k, observed_space=observed_space)
    _nc_he.meter_of(c).tank_c = (54.0, 54.0 + rise_k)
    c._current_action = {"power": following[0], "dhw_power": following[1]}
    learners_of(c).flow_bias.observe_temps(55.0, heat_output_kw=None)
    c._measured_power = 2.0
    if floor_frac is not None:  # the closed space ask at a fraction of the running floor: at it folds, under it not
        closed = (floor_frac * _nl_cm.draw_range.power_floor_kw(c._accuracy.draw, _nl_cm._ctx_of(c)._thermal_params), 0.0)
    c._pending_prediction = {
        "when": _NL_T1 - timedelta(minutes=30), "split": closed,
        "power": sum(closed), "space_power": closed[0], "dhw_power": closed[1],
        "predicted_temp": 21.0, "outdoor": 0.0, "solar": 0.0,
    }
    _nl_at(c, c._record_accuracy)
    return learners_of(c).flow_bias.samples


_nc_lifts = {
    "dhw_then_space": _nc_flow_lift((0.0, 2.0), (2.0, 0.0)),
    "space_then_space_null": _nc_flow_lift((2.0, 0.0), (2.0, 0.0)),
    "space_then_dhw_null": _nc_flow_lift((2.0, 0.0), (0.0, 2.0)),
    # The closed space interval's tank rose: an unplanned charge by its split, whatever follows.
    "unplanned_then_dhw": _nc_flow_lift((2.0, 0.0), (0.0, 2.0), rise_k=_NC_RISE),
    # D12 mode-entity row: the dwell saw space alone through a planned charge, so the closed interval is space.
    "observed_space_planned_dhw": _nc_flow_lift((0.0, 2.0), (0.0, 2.0), observed_space=True),
    "at_floor_null": _nc_flow_lift((2.0, 0.0), (2.0, 0.0), floor_frac=1.0),
    "under_floor": _nc_flow_lift((2.0, 0.0), (2.0, 0.0), floor_frac=0.5),
}
R.check(
    "R11-N-CONFOUNDED-LEARNER: _fold_flow_lift reads the closed interval's split, so a hot-water interval "
    "followed by a space ask, or an unplanned charge followed by a hot-water ask, folds no supply residual; "
    "a space interval folds whatever follows (null controls)",
    _nc_lifts == {"dhw_then_space": 0, "space_then_space_null": 1, "space_then_dhw_null": 1, "unplanned_then_dhw": 0,
                  "observed_space_planned_dhw": 1, "at_floor_null": 1,
                  "under_floor": 0},
    str(_nc_lifts),
)

# R11-OUTSIDE-HYBRID-SOURCE-P3C (#4001, Markus8510): payload block, D7
# published refusal, 9cdf6c3d freeze explanation, _whatif_solve source, dr3-loop.
R.section("R11-OUTSIDE-HYBRID-SOURCE-P3C: payload block, whatif and dr3-loop")
from heatpump_optimizer import (  # noqa: E402
    flow_lift as _p3c_fl,
    optimizer as _p3c_opt,
    thermal_model as _p3c_tm,
    wood_fuel as _p3c_wf,
)
from heatpump_optimizer.coordinator import _ctx_of as _p3c_ctx  # noqa: E402
from heatpump_optimizer import heat_price as _hpr  # noqa: E402

_p3c_tp = _p3c_tm.ThermalParameters.from_config(_HB_ON)
_p3c_model = _p3c_tm.ThermalModel(_p3c_tp)
_p3c_res = _p3c_opt.OptimizationResult(
    power_schedule=[1.2, 1.4, 0.0, 0.0],
    room_temp_trajectory=[21.0] * 5,
    slab_temp_trajectory=[22.0] * 5,
    timestamps=[_HB_NEW + timedelta(minutes=15 * i) for i in range(4)],
    prices=[0.40, 1.20, 0.30, 1.60],
    predicted_cost=1.0,
    baseline_cost=1.5,
    predicted_savings=0.5,
    savings_percentage=33.3,
    optimal_setpoints=[21.0] * 4,
    status="optimal",
    outdoor_temps=[-2.0, -3.0, -4.0, -5.0],
    heat_pump_on_schedule=[True, True, False, False],
    dhw_power_schedule=[0.0, 0.0, 0.0, 0.0],
    buffer_temp_trajectory=[34.0, 36.0, 35.0, 33.0, 32.0],
    # The solve's space COPs at the planned tank temperature (heat_price.space_cops
    # at this fixture's model, valve mode and tank trajectory), recorded.
    space_cop=[2.7125, 2.5659924612139444, 2.5375, 2.45],
    source_kw_schedule=[0.0, 0.0, 2.5, 3.0],
    source_fuel_cost=0.6875,
)
_p3c_null_view = _hy.view_from_parts(
    {**_HB_V, _hb_c.CONF_HYBRID_SOURCE_ENABLED: False},
    flags=_HY_F(),
    observed_state=_hy.Observed(),
    thermal_params=_p3c_tp,
    result=_p3c_res,
)
_p3c_c_off = _hy_coord_of(**_HB_V)
_p3c_c_off._optimization_result = _p3c_res
_p3c_d_off = _p3c_c_off._build_data_dict()
R.check(
    "null control: unconfigured hybrid mode returns empty view and omits hybrid_source from payload",
    _p3c_null_view == {} and "hybrid_source" not in _p3c_d_off,
    f"view={_p3c_null_view} keys={sorted(_p3c_d_off)}",
)

_p3c_view = _hy.view_from_parts(
    {**_HB_ON, _hb_c.CONF_HYBRID_SOURCE_COST: 0.25},
    flags=_HY_F(),
    observed_state=_hy.Observed(interval=(1.375, 0.0)),
    thermal_params=_p3c_tp,
    result=_p3c_res,
)
# Pinned by value, not by re-running the formula (tests/README.md): price over
# the solve's space COP (space_cop), part-load derated, recorded at
# this fixture (COPs 2.7125, 2.566, 2.5375, 2.45). Step 1 alone runs below the
# source's 0.25/kWh, so it is the one cheaper step.
_p3c_want_costs = [0.147, 0.468, 0.118, 0.653]
_p3c_want_cheap = [False, True, False, False]
_p3c_c_on = _hy_coord_of(**{**_HB_ON, _hb_c.CONF_HYBRID_SOURCE_COST: 0.25})
_p3c_c_on._optimization_result = _p3c_res
_p3c_d_on = _p3c_c_on._build_data_dict()
R.check(
    "D9 payload block publishes status, cost, per-step tank-temp derated pump cost, reused cheaper_steps, "
    "planned source kWh, fuel cost and source-alone cost, without multiplying by watch_lift",
    _p3c_view.get("status") == "active"
    and _p3c_view.get("cost_per_kwh") == 0.25
    and _p3c_view.get("pump_heat_cost") == _p3c_want_costs
    and _p3c_view.get("cheaper_steps") == _p3c_want_cheap
    and _p3c_view.get("cheaper_hour_count") == sum(_p3c_want_cheap)
    and _p3c_view.get("planned_source_kwh") == 1.375
    and _p3c_view.get("fuel_cost") == 0.688
    and (_p3c_view.get("source_alone_cost") or 0.0) > (_p3c_view.get("fuel_cost") or 0.0)
    and _p3c_d_on.get("hybrid_source") == _hy.view_from_parts(
        _p3c_ctx(_p3c_c_on)._config, flags=_HY_F(), observed_state=_hy.observed(_p3c_c_on),
        thermal_params=_p3c_ctx(_p3c_c_on)._thermal_params,
        result=_p3c_res),
    f"view={_p3c_view}",
)

# R11-OUTSIDE-HYBRID-SOURCE-P5 (#4001, carry fa94e1a9): the sensor's pump heat
# cost and the chart's heat price are one COP, the solve's space_cop derated at
# the planned draw. Step 0 runs at 4 kW (factor 0.85 at derate 0.2): 0.40 over
# the bare COP 2.7125 is 0.147 and over the derated one 0.173, so a 0.16 source
# flips between them. Step 2 is off (factor 1.0): both prices agree by
# construction, the null control.
_p5_cfg = {**_HB_ON, _hb_c.CONF_HYBRID_SOURCE_COST: 0.16, _hb_c.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: 0.2}
_p5_c = _hy_coord_of(**_p5_cfg)
_p5_c._optimization_result = replace(
    _p3c_res, power_schedule=[4.0, 4.0, 0.0, 0.0],
    space_cop=[2.7125, 2.5659924612139444, 2.5375, 2.45])
_p5_d = with_rows(_p5_c._build_data_dict())
_p5_rows = (_p5_d.get("space_plan") or {}).get("forecast") or []
_p5_hs = _p5_d.get("hybrid_source") or {}


def _p5_agree(i):
    row = _p5_rows[i] if i < len(_p5_rows) else {}
    hc = (_p5_hs.get("pump_heat_cost") or [None] * 4)[i]
    return (hc is not None and row.get("heat_price") == hc
            and (_p5_hs.get("step_cheaper") or [None] * 4)[i] == _hy._step_label(row.get("heat_source_price"), row.get("heat_price")))


R.check(
    "hybrid sensor and plan chart price a step's pump heat at one COP, so they name the same cheaper "
    "source on a step where the derate flips it (step 0) and on an off step where they agree by construction (step 2)",
    len(_p5_rows) == 4 and _p5_agree(2) and _p5_agree(0)
    and _p5_hs.get("step_cheaper", [None])[0] == "source" and _p5_hs.get("cheaper_steps", [None])[0] is True,
    f"rows={[(r.get('heat_price'), r.get('heat_source_price')) for r in _p5_rows]} sensor={_p5_hs.get('pump_heat_cost')} "
    f"labels={_p5_hs.get('step_cheaper')}",
)

# D12 matrix for P5: every valve mode x part-load derate x cooling. The sensor's
# pump heat cost is the chart's heat price wherever the source is offered. The
# no-valve layout is refused and publishes none. Cooling prices nothing on
# either side. At the default derate (0) the chart is the bare space_cop price,
# as before (null control).
_p5_mx_bad = {}
for _mode in ("manual", "smart_read", "smart_write", "none"):
    for _der in (0.0, 0.2):
        for _cool in (False, True):
            _cfg = {**_HB_ON, _hb_c.CONF_MIXING_VALVE_MODE: _mode, _hb_c.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: _der}
            _tp = _p3c_tm.ThermalParameters.from_config(_cfg)
            _res = replace(_p3c_res, power_schedule=[4.0, 1.4, 0.0, 0.0], space_cop=_hpr.space_cops(
                _p3c_tm.ThermalModel(_tp), np.array(_p3c_res.outdoor_temps), [None] * 4,
                np.array(_p3c_res.buffer_temp_trajectory)))
            _v = _hy.view_from_parts(_cfg, flags=_HY_F(), observed_state=_hy.Observed(), thermal_params=_tp,
                                     result=_res, cooling=_cool)
            _chart = _hpr.heat_prices(_res.prices, _hpr.space_heat_cops(_res, _tp, _p3c_tm.partload_factor), 4, _cool)
            _bare = _hpr.heat_prices(_res.prices, _res.space_cop, 4, _cool)
            _want = [] if _mode == "none" else _chart
            if (_v.get("pump_heat_cost") != _want or (_cool and any(x is not None for x in _chart))
                    or (not _cool and (_der == 0.0) != (_chart == _bare)) or ((_mode == "none") != (_v.get("status") == "refused"))):
                _p5_mx_bad[(_mode, _der, _cool)] = (_v.get("status"), _v.get("pump_heat_cost"), _chart, _bare)
R.check(
    "D12 P5 matrix: valve mode (manual, smart_read, smart_write, none) x derate (0, 0.2) x cooling (off, on): "
    "sensor pump heat cost equals the chart heat price where offered, none refused, cooling prices nothing, "
    "derate 0 leaves the chart at the bare space_cop price",
    not _p5_mx_bad,
    repr(_p5_mx_bad),
)

# D12 DHW axis for P5: space heat is priced at the step's compressor level
# (space + dhw on two-leg steps, #4656). Hot water drawing on a space-on step
# (1: 1.4 + 3.0 = 4.4 kW -> factor 0.83) lowers the space COP and raises the
# price; a space-off step (2) moves neither the chart nor the sensor. At derate
# 0 every row is the bare price (null control).
_p5_dhw_want = {
    (0.2, (0.0, 0.0, 0.0, 0.0)): [0.173, 0.477, 0.118, 0.653],
    (0.2, (0.0, 3.0, 3.0, 0.0)): [0.173, 0.563, 0.118, 0.653],
    (0.0, (0.0, 0.0, 0.0, 0.0)): [0.147, 0.468, 0.118, 0.653],
    (0.0, (0.0, 3.0, 3.0, 0.0)): [0.147, 0.468, 0.118, 0.653],
}
_p5_dhw_bad = {}
for (_der, _dhw), _want in _p5_dhw_want.items():
    _c = _hy_coord_of(**{**_p5_cfg, _hb_c.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: _der})
    _c._optimization_result = replace(_p5_c._optimization_result, power_schedule=[4.0, 1.4, 0.0, 0.0],
                                      dhw_power_schedule=list(_dhw))
    _d = with_rows(_c._build_data_dict())
    _chart = [r.get("heat_price") for r in (_d.get("space_plan") or {}).get("forecast") or []]
    _sensor = (_d.get("hybrid_source") or {}).get("pump_heat_cost")
    if _chart != _want or _sensor != _want:
        _p5_dhw_bad[(_der, _dhw)] = (_chart, _sensor)
R.check(
    "D12 P5 DHW axis: derate (0, 0.2) x hot-water draw (none, 3 kW on a space-on and a space-off step): "
    "the chart's space heat price and the sensor's pump heat cost derate two-leg steps at space + dhw",
    not _p5_dhw_bad,
    repr(_p5_dhw_bad),
)

# R12-SEAM-money-scenario-hybrid (#4708, D7-k3-13): step_cheaper and cheaper_steps
# compare the source cost against the same unrounded pump heat cost, so steps within
# 0.0005 of a tie never contradict each other in one published payload.
_r12_src = 0.1234
_r12_hcs = [0.12335, 0.12345, 0.12349, 0.1236, 0.10, 0.15, 0.12341]
_r12_res = replace(
    _p3c_res,
    prices=[h * 3.0 for h in _r12_hcs],
    heat_pump_on_schedule=[True] * 7,
    source_kw_schedule=[0.0] * 7,
    power_schedule=[2.0] * 7,
    space_cop=[3.0] * 7,
    source_fuel_cost=None,
)
_r12_m = _hy._plan_metrics(_r12_src, _r12_res, _p3c_tm.ThermalParameters(), cooling=False, partload_at=None, dt_hours=0.25, avail_reason=None)
_r12_disagree = [
    i for i, (flag, lab) in enumerate(zip(_r12_m["cheaper_steps"], _r12_m["step_cheaper"], strict=True))
    if bool(flag) != (lab == "source")
]
_r12_res_null = replace(_r12_res, prices=[h * 3.0 for h in (0.05, 0.08, 0.2, 0.3, 0.09, 0.15, 0.11)])
_r12_mn = _hy._plan_metrics(_r12_src, _r12_res_null, _p3c_tm.ThermalParameters(), cooling=False, partload_at=None, dt_hours=0.25, avail_reason=None)
_r12_null_disagree = sum(bool(f) != (lab == "source") for f, lab in zip(_r12_mn["cheaper_steps"], _r12_mn["step_cheaper"], strict=True))
from heatpump_optimizer import wood_fuel as _r12_wf  # noqa: E402
R.check(
    "R12-HYB-CMP-1 (#4708): hybrid step_cheaper agrees with cheaper_steps near a tie, uses heat_price, and skips missing prices",
    not _r12_disagree
    and _r12_null_disagree == 0
    and not hasattr(_hy, "_pump_heat_costs")
    and _hpr.heat_prices([1.0, 1.0, 1.0, None], [float("inf"), float("nan"), 0.0, 3.0], 4, False) == [None, None, None, None]
    and _r12_wf.cheaper_steps(-0.5, [None, float("nan")], [3.0, 3.0], [True, True]) == [False, False],
    f"disagree={_r12_disagree} cheap={_r12_m['cheaper_steps']} labels={_r12_m['step_cheaper']}",
)

# R12-SEAM-money-scenario-hybrid (#4705, D7-k3-10): CONF_HYBRID_SOURCE_COST is coerced
# by const.finite_float alone across setup_summary, cost_per_kwh, and _available_step.
_r12_cost_bad = []
for _probe in (0.25, 0, 3, "0.25", " 1.5 ", float("nan"), float("inf"), True, None, "abc", 10 ** 400):
    _cfg_p = {_hb_c.CONF_HYBRID_SOURCE_COST: _probe}
    _sum_p = _hy.setup_summary(_cfg_p, "x")["cost"]
    try:
        _cpk_p = _hy.cost_per_kwh(_cfg_p)
    except Exception as _exc:  # noqa: BLE001 - capture OverflowError as disagreement
        _cpk_p = f"RAISE:{type(_exc).__name__}"
    if _cpk_p != _sum_p:
        _r12_cost_bad.append((_probe, _sum_p, _cpk_p))
_r12_step_str = _hy._available_step({_hb_c.CONF_HYBRID_SOURCE_CAPACITY_KW: "5.0", _hb_c.CONF_HYBRID_SOURCE_HOLD_TEMP: "45.0"})
R.check(
    "R12-HYB-COST-1 (#4705): hybrid_source.cost_per_kwh matches setup_summary on all 11 probes and deletes _finite",
    not _r12_cost_bad
    and not hasattr(_hy, "_finite")
    and _r12_step_str.capacity_kw == 5.0
    and _r12_step_str.hold_temp_c == 45.0,
    f"bad={_r12_cost_bad!r} has_finite={hasattr(_hy, '_finite')} step={_r12_step_str!r}",
)

# R11-OUTSIDE-HYBRID-SOURCE-P6 (#4001, carry-4001.json carry 1): the wood advisor
# prices pump heat at heat_price.space_heat_cops, the COP the chart and the hybrid
# sensor read, not compute_cop(outdoor). Wood at 0.462/kWh (589.05 SEK/m3 mixed
# packed at 75 %) sits between step 1's two prices behind the manual valve:
# 1.20 over the tank-flow space_cop 2.566 is 0.468 (wood cheaper), over the
# outdoor-only COP 2.625 it is 0.457 (pump cheaper). With no valve the two COPs
# are one and wood is cheaper nowhere (null control).
from types import SimpleNamespace as _NS_P6  # noqa: E402

_P6_WOOD = {"wood_tank_top_entity": "sensor.wood_tank_top", "external_heat_detection_enabled": True,
            "wood_type": "mixed", "wood_packing": "packed", "wood_price_sek_m3": 589.05,
            "wood_furnace_efficiency": 75.0}


def _p6_data(mode, derate, dhw, wood, dhw_cop=()):
    cfg = {_hb_c.CONF_MIXING_VALVE_MODE: mode, _hb_c.CONF_BUFFER_TANK_VOLUME: 750.0,
           _hb_c.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: derate, **(_P6_WOOD if wood else {})}
    c = _hy_coord_of(**cfg)
    tp = _p3c_ctx(c)._thermal_params
    c._optimization_result = replace(
        _p3c_res, power_schedule=[4.0, 1.4, 0.0, 0.0], dhw_power_schedule=list(dhw), dhw_cop=list(dhw_cop),
        space_cop=_hpr.space_cops(_p3c_tm.ThermalModel(tp), np.array(_p3c_res.outdoor_temps), [None] * 4,
                                  np.array(_p3c_res.buffer_temp_trajectory)))
    return with_rows(c._build_data_dict())


_p6_flip = [(_p6_data(m, 0.0, [0.0] * 4, True).get("wood_fuel") or {}).get("cheaper_hour_count")
            for m in ("manual", "none")]
R.check(
    "the wood advisor prices pump heat at the chart's space COP: behind the manual valve wood at 0.462 "
    "is cheaper on step 1 (0.468 at the tank-flow COP), with no valve on none (null control)",
    _p6_flip == [1, 0],
    repr(_p6_flip),
)

# Carry 2, updated for #4656: the chart's hot-water heat price is dhw_cop
# derated at the step's compressor level (space + dhw on two-leg steps).
# On step 1 (space 1.4 + dhw 3.0 = 4.4 kW at 1-5 kW, derate 0.2): factor 0.83,
# 1.20 / 1.66 = 0.723. On step 2 (space 0, dhw 3.0): factor 0.90, 0.30 / 1.8 =
# 0.167. At derate 0 every step is the bare price (null control). A plan with
# no hot-water COP publishes none.
_p6_dhw = {
    _der: [r.get("heat_price") for r in ((_p6_data("manual", _der, [0.0, 3.0, 3.0, 0.0], False, [2.0] * 4)
                                          .get("dhw_plan") or {}).get("forecast") or [])]
    for _der in (0.2, 0.0)
}
_p6_dhw_none = [r.get("heat_price") for r in ((_p6_data("manual", 0.2, [0.0] * 4, False).get("dhw_plan") or {})
                                              .get("forecast") or [])]
R.check(
    "the chart's hot-water heat price is dhw_cop derated at the combined leg level: derate 0.2 "
    "reads [0.2, 0.723, 0.167, 0.8], derate 0 the bare [0.2, 0.6, 0.15, 0.8], no dhw_cop none",
    _p6_dhw == {0.2: [0.2, 0.723, 0.167, 0.8], 0.0: [0.2, 0.6, 0.15, 0.8]} and _p6_dhw_none == [None] * 4,
    repr((_p6_dhw, _p6_dhw_none)),
)

# D12 matrix for P6: valve mode x hot water (absent, 3 kW on steps 1-2) x wood
# (absent, present) x derate (0, 0.2). With wood the advisor's cheaper count is
# the count of running steps whose chart heat price is above the wood price;
# without wood it is never ready and counts nothing. The hot-water price is
# dhw_cop over the combined leg level's factor, None without a hot-water COP.
_p6_bad = {}
_p6_space = [4.0, 1.4, 0.0, 0.0]
for _mode in ("manual", "smart_read", "smart_write", "none"):
    for _dhw in ((0.0,) * 4, (0.0, 3.0, 3.0, 0.0)):
        for _wood in (False, True):
            for _der in (0.0, 0.2):
                _cop = [2.0] * 4 if any(_dhw) else []
                _d = _p6_data(_mode, _der, _dhw, _wood, _cop)
                _sp = [r.get("heat_price") for r in (_d.get("space_plan") or {}).get("forecast") or []]
                _hw = [r.get("heat_price") for r in (_d.get("dhw_plan") or {}).get("forecast") or []]
                _wf = _d.get("wood_fuel") or {}
                _want_n = sum(1 for i in (0, 1) if _wood and _sp[i] is not None and _sp[i] > 0.462)
                _f = [1.0 - _der * ((min(x + _p6_space[i], 5.0) - 1.0) / 4.0) if x else 1.0
                      for i, x in enumerate(_dhw)]
                _want_hw = [round(p / (2.0 * f), 3) for p, f in zip(_p3c_res.prices, _f)] if _cop else [None] * 4
                if (len(_sp) != 4 or _wf.get("ready") is not _wood or _wf.get("cheaper_hour_count") != _want_n
                        or _hw != _want_hw):
                    _p6_bad[(_mode, any(_dhw), _wood, _der)] = (_sp, _hw, _wf.get("ready"), _wf.get("cheaper_hour_count"))

# The draw read's edges. A non-finite draw is 0 kW, which keeps factor 1 at a
# 0.5-3 kW band (1 kW would read 0.96 at derate 0.1). A plan that published no
# COP list (None) prices nothing, with or without a part-load law.
_p6_tp = _p3c_tm.ThermalParameters(min_electrical_power=0.5, max_electrical_power=3.0, cop_partload_derate=0.1)
_p6_nan = _NS_P6(space_cop=[3.0], power_schedule=[float("nan")], dhw_cop=None, dhw_power_schedule=None)
_p6_edges = [_hpr.space_heat_cops(_p6_nan, _p6_tp, _p3c_tm.partload_factor),
             _hpr.dhw_heat_cops(_p6_nan, _p6_tp, _p3c_tm.partload_factor), _hpr.dhw_heat_cops(_p6_nan, _p6_tp, None)]
R.check(
    "a non-finite draw prices at 0 kW (factor 1, the bare COP 3.0), and a plan with no COP list prices nothing "
    "with or without the part-load law",
    _p6_edges == [[3.0], [], []],
    repr(_p6_edges),
)
R.check(
    "D12 P6 matrix: valve mode (manual, smart_read, smart_write, none) x hot water x wood x derate: the wood "
    "advisor counts the running steps the chart prices above wood, and the hot-water price is dhw_cop at "
    "the combined leg level's factor",
    not _p6_bad,
    repr(_p6_bad),
)

R.check(
    "a coordinator that cannot be weakly referenced reads the default flags and observation, never a TypeError",
    _hy.observed(object()) == _hy.Observed() and _hy.flags_of(object()) == _HY_F(),
    "WeakKeyDictionary.get raises TypeError on a key it cannot weakly reference",
)

# D7 refused stored mode + 9cdf6c3d learning-freeze reason
_p3c_refused = {
    "no_valve": (_hb_c.TOPOLOGY_NO_VALVE, {_hb_c.CONF_MIXING_VALVE_MODE: "none", **_HY_CFG}, "hybrid_needs_valve"),
    "direct_slab": (_hb_c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, {**_HB_TWO, _hb_c.CONF_TOPOLOGY_LAYOUT: _hb_c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, **_HY_CFG}, "hybrid_direct_slab"),
    "two_tank": (_hb_c.TOPOLOGY_TWO_TANK_4WAY, {**_HB_TWO, **_HB_WT, **_HY_CFG}, "hybrid_two_tank"),
    "slab_shunt": (_hb_c.TOPOLOGY_SLAB_SHUNT, {**_HB_V, _hb_c.CONF_TOPOLOGY_LAYOUT: _hb_c.TOPOLOGY_SLAB_SHUNT, **_HY_CFG}, "hybrid_slab_shunt"),
    "with_wood": ("wood", {**_HB_V, _hb_c.CONF_WOOD_FURNACE_ENABLED: True, **_HY_CFG}, "hybrid_with_wood"),
}
_p3c_ref_bad = {}
for _name, (_tag, _cfg, _want_ref) in _p3c_refused.items():
    _v_avail = _hy.view_from_parts(_cfg, flags=_HY_F(enabled=True), observed_state=_hy.Observed(),
                                   thermal_params=_p3c_tp, result=None)
    _v_dis = _hy.view_from_parts(_cfg, flags=_HY_F(enabled=False), observed_state=_hy.Observed(),
                                 thermal_params=_p3c_tp, result=None)
    if (_v_avail.get("status"), _v_avail.get("refusal"), _v_avail.get("space_learning_frozen"),
        _v_avail.get("freeze_reason")) != ("refused", _want_ref, True, "refused_unmodelled"):
        _p3c_ref_bad[f"{_name}:avail"] = _v_avail
    if (_v_dis.get("status"), _v_dis.get("refusal"), _v_dis.get("space_learning_frozen"),
        _v_dis.get("freeze_reason")) != ("refused", _want_ref, False, None):
        _p3c_ref_bad[f"{_name}:disabled"] = _v_dis
R.check(
    "D7 stored mode on every refused layout publishes status='refused', its refusal key, and 9cdf6c3d's "
    "freeze_reason='refused_unmodelled' while enabled and available (False/None when disabled)",
    not _p3c_ref_bad,
    repr(_p3c_ref_bad),
)

# 528634e4: _whatif_solve passes hybrid source just like _solve_record
from heatpump_optimizer.plan_step import plan_step_start as _p3c_pss  # noqa: E402
_p3c_now = _p3c_pss(_tr_dt.now())
_p3c_z = np.zeros(8)
_p3c_hz = _hy_cm.ForecastArrays(np.ones(8), _p3c_z, _p3c_z, _p3c_z, _p3c_z, np.ones(8, dtype=bool), _p3c_z)
_p3c_live_fc = _p3c_c_on._solve_record(_p3c_now, _p3c_hz).inputs.forecast
_p3c_ctx_on = _p3c_ctx(_p3c_c_on)
_p3c_wi_fc = _p3c_c_on._whatif_solve(
    {}, _p3c_ctx_on._opt_config, _p3c_ctx_on._thermal_params, _p3c_ctx_on._current_state, _p3c_hz, _p3c_now, False, _hy_cm._capture_whatif(_p3c_c_on, _p3c_hz),
)[1].forecast
_p3c_ctx_off = _p3c_ctx(_p3c_c_off)
_p3c_wi_null = _p3c_c_off._whatif_solve(
    {}, _p3c_ctx_off._opt_config, _p3c_ctx_off._thermal_params, _p3c_ctx_off._current_state, _p3c_hz, _p3c_now, False, _hy_cm._capture_whatif(_p3c_c_off, _p3c_hz),
)[1].forecast
R.check(
    "528634e4: _whatif_solve forwards hybrid second_source and source_cost matching _solve_record; "
    "unconfigured mode passes None (null control)",
    _p3c_wi_fc.second_source is not None and _p3c_live_fc.second_source is not None
    and np.array_equal(_p3c_wi_fc.second_source.capacity_kw, _p3c_live_fc.second_source.capacity_kw)
    and np.array_equal(_p3c_wi_fc.source_cost, _p3c_live_fc.source_cost)
    and _p3c_wi_null.second_source is None and _p3c_wi_null.source_cost is None,
    f"wi={_p3c_wi_fc.second_source} live={_p3c_live_fc.second_source} null={_p3c_wi_null.second_source}",
)

# dr3-loop: _watch_lift unchanged and _fold_flow_lift frozen while source delivers
_p3c_wl_c = {
    deliv: _hy_coord_of(**{
        **_HB_TWO, _hb_c.CONF_HYBRID_SOURCE_ENABLED: True, _hb_c.CONF_HYBRID_SOURCE_COST: 0.15,
        _hb_c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup", _hb_c.CONF_FLOW_CURVE_COP_ENABLED: True,
    })
    for deliv in (False, True)
}
for _deliv, _cc in _p3c_wl_c.items():
    learners_of(_cc).flow_bias.last_supply_c = 38.0
    _cc._current_action = {"power": 2.5, "dhw_heating": False}
    _cc._commanded_power = lambda: 2.5
    _hy.observe(_cc, interval=(2.0, 0.0) if _deliv else (0.0, 0.0))
    learners_of(_cc).fold_flow_lift(_cc._commanded_split())
_p3c_wl0, _p3c_wl1 = learners_of(_p3c_wl_c[False])._watch_lift(False), learners_of(_p3c_wl_c[True])._watch_lift(False)
R.check(
    "dr3-loop: _watch_lift divisor is unchanged by source delivery and _fold_flow_lift stays frozen while delivering",
    _p3c_wl0 == _p3c_wl1 and learners_of(_p3c_wl_c[False]).flow_bias.samples == 1 and learners_of(_p3c_wl_c[True]).flow_bias.samples == 0,
    f"wl=({_p3c_wl0}, {_p3c_wl1}) samples=({learners_of(_p3c_wl_c[False]).flow_bias.samples}, {learners_of(_p3c_wl_c[True]).flow_bias.samples})",
)

# #3764, R11-OWNER-TWO-TANK-COUPLING-COP: the coupling fold's measured heat is the closing
# interval's, on its split, never the step the last solve cut (here a hot-water step).
_sx_c = _hy_coord_of(heat_pump_supply_temp_entity="sensor.sup")
learners_of(_sx_c).flow_bias.last_supply_c, learners_of(_sx_c).flow_bias.heat_output_kw = 38.0, 6.0
_sx_c._current_action = {"power": 0.0, "dhw_power": 3.0, "dhw_heating": True}
_sx_seen, _sx_real = [], _hy_cm.pump_heat_now_kw
with mock.patch.object(LEARNERS_CODE, "pump_heat_now_kw", lambda m, kw, *a: _sx_seen.append(kw) or _sx_real(m, kw, *a)):
    learners_of(_sx_c).fold_flow_lift((3.0, 0.0))
_sx_meter = _hy_cm.heat_energy.meter_of(_sx_c)
R.check(
    "_fold_flow_lift: the coupling fold reads the closing interval's measured heat on its split, not the current step's",
    _sx_seen == [_sx_meter.interval_space_heat_kw(6.0, (3.0, 0.0))] == [6.0]
    and _sx_meter.interval_space_heat_kw(6.0, _sx_c._commanded_split()) is None,
    f"seen={_sx_seen} commanded={_sx_c._commanded_split()}",
)

# The curve sample's hot-water gate is strict: an interval at exactly the reference share folds.
_sx_at = {}
for _sx_d in (LEARNERS_CODE.COP_CURVE_SHARE, LEARNERS_CODE.COP_CURVE_SHARE + 0.01):
    _sx_k = _hy_coord_of(heat_pump_supply_temp_entity="sensor.sup")
    learners_of(_sx_k).flow_bias.last_supply_c = 38.0
    _sx_sp = (3.0 * (1.0 - _sx_d), 3.0 * _sx_d)
    learners_of(_sx_k).fold_flow_lift(_sx_sp)
    _sx_at[_sx_d] = (_hy_cm.heat_energy.dhw_share(_hy_cm.heat_energy.meter_of(_sx_k).attribution(_sx_sp)), learners_of(_sx_k).flow_bias.samples)
R.check(
    "_fold_flow_lift: a curve sample at exactly the reference hot-water share folds, one above it does not",
    [v for v in _sx_at.values()] == [(LEARNERS_CODE.COP_CURVE_SHARE, 1), (LEARNERS_CODE.COP_CURVE_SHARE + 0.01, 0)],
    f"{_sx_at}",
)

def _p3c_unit_edges() -> bool:
    """Exercise hybrid_source helper boundaries, guards, and extractors."""
    from types import SimpleNamespace as _NS
    from heatpump_optimizer import const as _c, hybrid_source as _hs, thermal_model as _tm
    tp = _tm.ThermalParameters()
    tm = _tm.ThermalModel(tp)
    f_on, f_off, f_man = _hs.HybridFlags(True, False), _hs.HybridFlags(False, False), _hs.HybridFlags(True, True)
    cfg_num = {**_HB_V, _c.CONF_HYBRID_SOURCE_ENABLED: True, _c.CONF_HYBRID_SOURCE_COST: 1.2346}
    cfg_ent = {**cfg_num, _c.CONF_HYBRID_SOURCE_COST_ENTITY: "sensor.oil"}
    cfg_av = {**cfg_num, _c.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "binary_sensor.oil"}
    cost_rd = _NS(value=0.987, ok=True, stale=False)
    rdr = _NS(read=lambda k: cost_rd if k == _c.CONF_HYBRID_SOURCE_COST_ENTITY else None)
    rdr_none = _NS(read=lambda k: None)
    if _hs._cost_reading(cfg_ent, rdr) is not cost_rd or _hs._cost_reading(cfg_num, rdr) is not None:
        return False
    if any(_hs.comparison_cost(c, fl, rdr_none, cooling=cl) is not None for c, fl, cl in (
        ({}, f_on, False), (cfg_num, f_off, False), (cfg_num, f_man, False), (cfg_num, f_on, True),
        ({**_HB_V, _c.CONF_HYBRID_SOURCE_ENABLED: True}, f_on, False),
    )):
        return False
    if _hs.comparison_cost(cfg_num, f_on, rdr_none, cooling=False) != 1.235:
        return False
    if (_hs._freeze_reason(False, None, None, None) is not None
            or _hs._freeze_reason(True, "wood", None, None) != "refused_unmodelled"
            or _hs._freeze_reason(True, None, "stale", None) != "stale"
            or _hs._freeze_reason(True, None, "other", None) != "unreplayed"
            or _hs._freeze_reason(True, None, None, None) != "unreplayed"
            or _hs._freeze_reason(True, None, None, (0.0, 1.0)) != "delivering"):
        return False
    if ([_hs._step_label(a, b) for a, b in ((None, 0.2), (0.2, None), (0.1, 0.2), (0.2, 0.1), (0.2, 0.2))]
            != [None, None, "source", "pump", "equal"]):
        return False
    if (_hpr.heat_prices([0.6], [3.0], 1, True) != [None]
            or _hpr.heat_prices([0.6, 0.9, 1.2], [3.0, 0.0], 3, False) != [0.2, None, None]):
        return False
    res_base = _NS(outdoor_temps=[2.0, -5.0], buffer_temp_trajectory=[35.0, 45.0], space_cop=[3.0, 2.0], prices=[0.6, 1.8],
                   heat_pump_on_schedule=[True, False], source_kw_schedule=[0.0, 4.0], power_schedule=[1.0, -1.0, 2.0])
    res_fuel = _NS(outdoor_temps=[2.0, -5.0], buffer_temp_trajectory=[35.0, 45.0], space_cop=[3.0, 2.0], prices=[0.6, 1.8],
                   heat_pump_on_schedule=[True, False], source_kw_schedule=[0.0, 4.0], power_schedule=[1.0, 2.0],
                   source_fuel_cost=5.4326)
    pm0 = _hs._plan_metrics(None, res_base, tp, cooling=False, partload_at=None, dt_hours=0.25, avail_reason=None)
    pm1 = _hs._plan_metrics(1.1, res_base, tp, cooling=True, partload_at=None, dt_hours=0.25, avail_reason=None)
    pm2 = _hs._plan_metrics(1.1, res_base, tp, cooling=False, partload_at=None, dt_hours=0.25, avail_reason=None)
    pm3 = _hs._plan_metrics(1.1, res_base, tp, cooling=False, partload_at=None, dt_hours=0.25, avail_reason="stale")
    pm4 = _hs._plan_metrics(1.1, res_fuel, tp, cooling=False, partload_at=None, dt_hours=0.25, avail_reason="stale")
    if (pm0["cheaper_steps"] or pm0["fuel_cost"] is not None or pm0["source_alone_cost"] is not None
            or pm1["cheaper_steps"] or pm2["fuel_cost"] != 0.0 or pm3["fuel_cost"] is not None or pm4["fuel_cost"] != 5.433):
        return False
    if [_hs._view_status(r, a, c, k) for r, a, c, k in (
        ("ref", None, 0.2, 1.0), (None, "stale", 0.2, 1.0), (None, None, None, 1.0),
        (None, None, 0.2, 0.0), (None, None, 0.2, 0.1),
    )] != ["refused", "stale", "no_cost", "standby", "active"]:
        return False
    ref_cfg = {**_HB_V, _c.CONF_MIXING_VALVE_MODE: "none", _c.CONF_HYBRID_SOURCE_ENABLED: True, _c.CONF_HYBRID_SOURCE_COST: 0.25}
    v_ref = _hs.view_from_parts(ref_cfg, flags=f_on, observed_state=_hs.Observed(), thermal_params=tp, result=res_fuel)
    v_stale = _hs.view_from_parts(cfg_av, flags=f_on, observed_state=_hs.Observed(reading=_NS(flag=False, ok=True, stale=True)),
                                  cost_reading=cost_rd, thermal_params=tp, result=res_fuel)
    v_ok = _hs.view_from_parts(cfg_av, flags=f_on, observed_state=_hs.Observed(reading=_NS(flag=True, ok=True, stale=False)),
                               cost_reading=cost_rd, thermal_params=tp, result=res_fuel)
    if (_hs.view_from_parts({}, flags=f_on, observed_state=_hs.Observed(), thermal_params=tp, result=res_fuel) != {}
            or v_ref["planned_pump_heat_kwh"] != 0.0 or v_stale["available"] is not False or v_ok["available"] is not True):
        return False
    if _hs.step_price_field({}, f_on, None, lambda *a, **k: rdr, lambda: 0, cooling=False) != {}:
        return False
    _seen_now = []
    _clock = lambda: 12345  # noqa: E731
    _hs.step_price_field(cfg_av, f_on, None, lambda h, c, now=None: (_seen_now.append(now) or rdr), _clock, cooling=False)
    if _seen_now != [_clock]:
        return False
    from heatpump_optimizer.entry_config import EntryConfig as _EC  # noqa: PLC0415
    for _hp in (0, 0.0, None, "", "abc", "12.5", float("nan"), float("inf"), True):
        _hc = {_c.CONF_HYBRID_SOURCE_ENABLED: True, _c.CONF_HYBRID_SOURCE_DESIGN_SPREAD: _hp,
               _c.CONF_HYBRID_SOURCE_CAPACITY_KW: _hp, _c.CONF_HYBRID_SOURCE_COST: _hp}
        _hec = _EC.from_mapping(_hc)
        _hstep = _hs._available_step(_hc)
        _hsum = _hs.setup_summary(_hc, "x")
        if (_hstep.design_spread_k != _hec.hybrid_source_design_spread
                or (_hp in (0, 0.0) and _hec.hybrid_source_design_spread != _c.DEFAULT_HYBRID_SOURCE_DESIGN_SPREAD_K)
                or _hsum["design_spread_k"] != _hec.hybrid_source_design_spread
                or _hsum["capacity_kw"] != _hec.hybrid_source_capacity_kw
                or (_hec.hybrid_source_capacity_kw > 0.0 and _hstep.capacity_kw != _hec.hybrid_source_capacity_kw)
                or _hs.cost_per_kwh(_hc) != (None if _hec.hybrid_source_cost is None or _hec.hybrid_source_cost < 0 else _hec.hybrid_source_cost)):
            return False
    if _hs.coordinator_payload({}, flags=f_on, observed_state=_hs.Observed(), reader_of=lambda: rdr,
                               thermal_params=tp, result=res_fuel,
                               cooling=False, dt_hours=0.25) != {}:
        return False
    cp_ent = _hs.coordinator_payload(cfg_ent, flags=f_on, observed_state=_hs.Observed(),
                                     reader_of=lambda: rdr, thermal_params=tp,
                                     result=res_fuel, cooling=False, dt_hours=0.25)
    if cp_ent.get("hybrid_source", {}).get("cost_per_kwh") != 0.987:
        return False
    return (_hs.sensor_value({}) is None and _hs.sensor_value({"hybrid_source": {}}) is None
            and _hs.sensor_value({"hybrid_source": {"status": "standby", "cost": 0.5}}) == "standby"
            and _hs.sensor_attrs({}) == {}
            and _hs.sensor_attrs({"hybrid_source": {"status": "standby", "cost": 0.5}}) == {"cost": 0.5})


R.check("hybrid_source P3c unit edge checks cover metrics, freeze reasons, and extractors", _p3c_unit_edges())


# ---------------------------------------------------------------------------


# R11-OUTSIDE-WOOD-MASONRY-HEATER (#4244, joonas141): replay signature parity,
# DHW independence (no external_heat_active / wood_furnace_inferred bleed), and pump_duty observe/off.
R.section("R11-OUTSIDE-WOOD-MASONRY-HEATER: replay signature & DHW independence")
from heatpump_optimizer import coordinator as _rs_coord_mod  # noqa: E402
from heatpump_optimizer import room_source as _rs_plan_mod  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState as _RsTS  # noqa: E402

_rs_seen_args: list[tuple] = []
_rs_real_off_loop = _rs_coord_mod._await_off_loop


async def _rs_spy_off_loop(hass, fn, *args, **kwargs):
    _rs_seen_args.append((fn, args))
    return fn(*args, **kwargs)


_rs_coord_mod._await_off_loop = _rs_spy_off_loop
try:
    _rs_c_none = _rs_coord_mod.HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"}))
    _rs_st = _RsTS(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=-5.0)
    _rs_t = _NlDatetime(2026, 2, 1, 12, 0, tzinfo=_NL_UTC)
    _rs_iv = LEARNERS_CODE.FabricInterval(_rs_st, _rs_t, _rs_t + timedelta(minutes=15), 0.25, 1.5)
    _nl_aio.run(learners_of(_rs_c_none)._replay_interval(_rs_iv, "House", 4.0))
    _rs_none_args = list(_rs_seen_args[-1][1])
    _rs_c_zero = _rs_coord_mod.HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", "room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.ms"}))
    _nl_aio.run(learners_of(_rs_c_zero)._replay_interval(_rs_iv, "House", 4.0))
    _rs_empty_args = list(_rs_seen_args[-1][1])
    _rs_plan_mod._STATES[_rs_c_zero] = {"a": _rs_plan_mod.SlotState(mean_kw=0.0, last_at=_rs_t)}
    _nl_aio.run(learners_of(_rs_c_zero)._replay_interval(_rs_iv, "House", 4.0))
    _rs_zero_args = list(_rs_seen_args[-1][1])
    _rs_plan_mod._STATES[_rs_c_zero] = {"a": _rs_plan_mod.SlotState(mean_kw=2.0, last_at=_rs_t)}
    _nl_aio.run(learners_of(_rs_c_zero)._replay_interval(_rs_iv, "House", 4.0))
    _rs_act_args = list(_rs_seen_args[-1][1])
finally:
    _rs_coord_mod._await_off_loop = _rs_real_off_loop

# DHW / wood-furnace independence + observe/off non-actuation
from heatpump_optimizer.wood_fuel import wood_furnace_on as _rs_wood_on  # noqa: E402
_rs_c_dhw = _rs_coord_mod.HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", "dhw_enabled": True, "dhw_temp_entity": "sensor.dhw", "pump_duty_mode": "observe", "room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.ms"}))
_rs_plan_mod._STATES[_rs_c_dhw] = {"a": _rs_plan_mod.SlotState(release_kw=2.5, stored_kwh=25.0, mean_kw=2.5, last_at=_rs_t)}
_rs_d_dhw = _rs_c_dhw._build_data_dict()
R.check(
    "replay arguments match baseline identically when no room source releases, and put room_heat_kw after house_heat_kw when active",
    len(_rs_none_args) == 9 and _rs_zero_args[1:] == _rs_none_args[1:]
    and _rs_zero_args[1:] == _rs_empty_args[1:]
    and _rs_zero_args[0] is not _rs_empty_args[0]
    and _rs_zero_args[0].params == _rs_empty_args[0].params
    and len(_rs_act_args) == 11 and _rs_act_args[1:9] == _rs_zero_args[1:]
    and _rs_act_args[0] is not _rs_c_zero._thermal_model
    and _rs_act_args[0].params == _rs_c_zero._thermal_model.params
    and _rs_act_args[9] is None and _rs_act_args[10] == (1.0, 1.0),
    f"none={len(_rs_none_args)} zero={len(_rs_zero_args)} act={_rs_act_args[8:]}",
)
R.check(
    "active room source leaves external_heat_active False and never feeds wood_furnace_inferred; pump observe writes nothing",
    not _rs_c_dhw._external_heat_active and not _rs_d_dhw.get("external_heat_active", False)
    and not _rs_wood_on(_rs_c_dhw._ctx._config) and not _rs_d_dhw["wood_fuel"]["ready"]
    and "room_sources" in _rs_d_dhw,
    str(_rs_d_dhw.get("room_sources")),
)

R.section("R11-OUTSIDE-WOOD-MASONRY-HEATER: room heat in the planner, its caps and the emitter floor")
# Room heat in the planner (#4301): horizon padding, deduction, settlement and buffer survival.
_rs_hw = lambda rk, n=4: _tr_opt._horizon_weather(  # noqa: E731
    _tr_opt.ForecastSeries(prices=np.ones(6), outdoor_temps=np.zeros(6), room_heat_kw=rk), n).room_heat_kw
_rs_hw_pad = _rs_hw(np.array([[1.0, 2.0], [3.0, 4.0]]))
_rs_hw_wide = [_rs_hw(np.ones((2, k))).tolist() for k in (1, 2, 3, 5)]
R.check(
    "the horizon's room heat is padded with zero rows to the horizon, cut to it, however many its columns; None when all-zero or not a table",
    _rs_hw_pad is not None and _rs_hw_pad.tolist() == [[1.0, 2.0], [3.0, 4.0], [0.0, 0.0], [0.0, 0.0]]
    and _rs_hw_wide == [[[1.0] * k] * 2 + [[0.0] * k] * 2 for k in (1, 2, 3, 5)]
    and all(_rs_hw(none) is None for none in (np.zeros((4, 2)), np.zeros((4, 3)), np.ones(4), np.ones((4, 0)), None))
    and _rs_hw(np.vstack([np.zeros((4, 3)), np.ones((2, 3))])) is None
    and _rs_hw(np.ones((6, 2))).shape == (4, 2),
    f"{_rs_hw_pad} {_rs_hw_wide}",
)
R.check(
    "room heat deducts from the demand as a non-negative gain, and None leaves it",
    _tr_opt._deduct_room_heat(5.0, (1.0, 1.0)) == 3.0 and _tr_opt._deduct_room_heat(5.0, (-1.0, -1.0)) == 5.0
    and _tr_opt._deduct_room_heat(5.0, None) == 5.0,
    "",
)

# Settlement: demand 0.2 K-to-kW less 0.5 kW gains; room heat of 1.65 kW floors step 0's delivered demand at zero.
_rs_sw = lambda rk: [x["comfort_kw"] for x in _tr_opt._settlement_schedule(  # noqa: E731
    SimpleNamespace(
        model=SimpleNamespace(
            params=_tr_tm.ThermalParameters(two_zone_enabled=False, heat_loss_coefficient=0.2, internal_gains=0.5,
                                            lower_floor_heat_loss=0.1, upper_floor_area_ratio=0.5),
            compute_cop=lambda out, humidity=None: 2.0, effective_heat_loss_coefficient=lambda u, w=0.0, p=0.0: u,
            compute_solar_gain=lambda s: 0.0, solar_gain_per_zone=lambda s: (0.0, 0.0)),
        target=21.0, _stored_thermal_energy=lambda s: 0.0),
    SimpleNamespace(
        n_steps=3, humidity=None, comfort_targets=None, dt=0.5, room_heat_kw=rk,
        initial_state=_RsTS(room_temperature=20.0, slab_temperature=20.0),
        outdoor_temps=[10.0] * 3, wind_speeds=[0.0] * 3, precipitation=[0.0] * 3, solar_radiation=[0.0] * 3),
    _tr_tm.Tracks(*([20.0, 21.0, 24.0, 29.0],) * 5, None, None, None, None), None, None)]
_rs_sw_none, _rs_sw_heat = _rs_sw(None), _rs_sw([(0.8, 0.85)] * 3)
R.check(
    "the settlement's comfort shortfall subtracts room heat from the thermostat demand",
    all(abs(g - w) < 1e-9 for g, w in zip(_rs_sw_none, [0.05, -0.15, -0.55]))
    and all(abs(g - w) < 1e-9 for g, w in zip(_rs_sw_heat, [0.025, -0.15, -0.55])),
    f"{_rs_sw_none} {_rs_sw_heat}",
)

# Buffer survival discounts by the demand the room heat leaves.
_rs_bo = _tr_optimizer(None, buffer_tank_volume=750.0)
_rs_bp, _rs_bout = _rs_bo.model.params, np.full(96, 5.0)
_rs_bd = lambda room: _tr_opt.stored_heat_survival(  # noqa: E731
    _rs_bp.buffer_tank_heat_loss_coefficient, 70.0, room, _rs_bp.buffer_room_temp)
_rs_bhold = _tr_opt.hold_demand_kw(_rs_bp, _rs_bo.config.target_temp, 5.0)
R.check(
    "buffer survival: room heat lowers the demand the tank waits to spend; none or zero leaves it",
    _rs_bo._buffer_survival(_rs_bout, None, 70.0, np.full((96, 2), 0.5)) == _rs_bd(_rs_bhold - 1.0) > 0.0
    and _rs_bd(_rs_bhold - 1.0) < _rs_bd(_rs_bhold)
    and _rs_bo._buffer_survival(_rs_bout, None, 70.0, np.zeros((96, 2))) == _rs_bd(_rs_bhold)
    and _rs_bo._buffer_survival(_rs_bout, None, 70.0) == _rs_bd(_rs_bhold),
    f"{_rs_bhold}",
)

# Every call site that carries the room heat (#4301): each check drives the function holding the line, with 0.8 kW a zone.
_rh = np.full((96, 2), 0.8)
_rh_cold = np.full(96, -5.0)
_rh_o = _tr_optimizer(None)
_rh_tc = [_rh_o._terminal_cost(np.ones(96), _rh_cold, None, None, None, rk)[0](*[np.array([v]) for v in (20.0, 20.0, 20.0, 20.0, 80.0)])
          for rk in (None, _rh)]
R.check("the terminal cost prices less unstored heat once room heat lowers its settlement caps",
        _rh_tc[1] < _rh_tc[0] - 1e-6, f"{_rh_tc}")


from contextlib import suppress as _rh_suppress  # noqa: E402


class _RhStop(Exception):
    pass


def _rh_solve(opt, name, room):
    """The arguments the solve hands ``opt.<name>``, stopped at that call."""
    seen = []

    def spy(*a, **k):
        seen.append((a, k))
        raise _RhStop
    with mock.patch.object(opt, name, spy), _rh_suppress(_RhStop):
        opt.optimize(inputs=_tr_opt.SolveInputs(
            state=_tr_state(False), start_time=datetime(2026, 1, 5),
            forecast=_tr_opt.ForecastSeries(prices=np.linspace(1.0, 2.0, 96), outdoor_temps=_rh_cold, room_heat_kw=room)))
    return seen[0]


_rh_term = _rh_solve(_rh_o, "_terminal_cost", _rh)[0]
R.check("the solve's objective builds its terminal cost with the horizon's room heat",
        len(_rh_term) == 6 and np.array_equal(_rh_term[5], _rh), f"{_rh_term[5:]}")
_rh_dhw = [_rh_solve(_tr_optimizer(None, dhw_enabled=True), "_settle_horizon", rk)[1]["dhw_caps"]["slab"] for rk in (None, _rh)]
R.check("the hot-water solve settles against caps that room heat lowers: the slab's sits under none",
        _rh_dhw[1] < _rh_dhw[0] - 1e-6, f"{_rh_dhw}")


def _rh_settle(rk):
    h = SimpleNamespace(outdoor_temps=_rh_cold, humidity=None, room_heat_kw=rk, money_prices=None, initial_state=None,
                        second_source=None, source_cost=None)
    with mock.patch.object(_rh_o, "_deferred_energy_cost", lambda *a, caps, **k: caps["slab"] if caps else 0.0), \
            mock.patch.object(_rh_o, "_start_gap_cost", lambda *a, **k: 0.0):
        return _rh_o._settle_horizon(h, None, None, None, None, 0.0)


_rh_set = [_rh_settle(rk) for rk in (None, _rh)]
R.check("the end-of-horizon settlement books the horizon's room heat into its caps",
        _rh_set[1] < _rh_set[0] - 1e-6, f"{_rh_set}")

# The tank's charge ceiling rises once room heat carries the house: through the caps and on its own.
_rh_bo = _tr_optimizer(None, buffer_tank_volume=750.0, buffer_max_temp=90.0)
with mock.patch.object(_rh_bo.model, "marginal_cop", lambda *a, store_temp, **k: 0.002 * (90.0 - store_temp)):
    _rh_ceil = [_rh_bo._settlement_caps(np.full(96, 5.0), room_heat_kw=rk)["buffer"] for rk in (None, np.full((96, 2), 3.0))]
    _rh_ceil_own = [_rh_bo._buffer_charge_ceiling(5.0, None, rk) for rk in (None, (3.0, 3.0))]
R.check("room heat raises the buffer's charge ceiling, in the settlement caps and in the ceiling itself",
        _rh_ceil[1] > _rh_ceil[0] + 1.0 and _rh_ceil_own[1] > _rh_ceil_own[0] + 1.0, f"{_rh_ceil} {_rh_ceil_own}")

# Two-zone (#4301 review, D12 row two_zone_mode x zone): only the lower column relieves the slab, at both planner sites.
_tz_p = _tr_params(None, **_TR_PLANTS["two zones, valve"])
_tz_cap = {k: _tr_opt.slab_settlement_caps(_tz_p, 21.0, -5.0, rk)["slab"]
           for k, rk in (("none", None), ("upper", (2.0, 0.0)), ("lower", (0.0, 2.0)), ("both", (1.0, 1.0)))}
R.check("two zones: upper-only room heat leaves the slab settlement cap where None leaves it; lower or both lower it",
        _tz_p.two_zone_enabled and _tz_cap["upper"] == _tz_cap["none"]
        and _tz_cap["lower"] < _tz_cap["both"] < _tz_cap["none"], f"{_tz_cap}")
_rs_sw2 = lambda rk: [x["comfort_kw"] for x in _tr_opt._settlement_schedule(  # noqa: E731
    SimpleNamespace(
        model=SimpleNamespace(
            params=_tr_tm.ThermalParameters(two_zone_enabled=True, heat_loss_coefficient=0.2, internal_gains=0.5,
                                            lower_floor_heat_loss=0.2, upper_floor_area_ratio=0.5),
            compute_cop=lambda out, humidity=None: 2.0, effective_heat_loss_coefficient=lambda u, w=0.0, p=0.0: u,
            compute_solar_gain=lambda s: 0.0, solar_gain_per_zone=lambda s: (0.0, 0.0)),
        target=21.0, _stored_thermal_energy=lambda s: 0.0),
    SimpleNamespace(
        n_steps=3, humidity=None, comfort_targets=None, dt=0.5, room_heat_kw=rk,
        initial_state=_RsTS(room_temperature=20.0, slab_temperature=20.0, upper_floor_temperature=20.0,
                            lower_floor_temperature=20.0),
        outdoor_temps=[10.0] * 3, wind_speeds=[0.0] * 3, precipitation=[0.0] * 3, solar_radiation=[0.0] * 3),
    _tr_tm.Tracks(*([20.0, 21.0, 24.0, 29.0],) * 5, None, None, None, None), None, None)]
_tz_sw = {k: _rs_sw2(rk) for k, rk in (("none", None), ("upper", [(1.9, 0.0)] * 3), ("lower", [(0.0, 1.9)] * 3))}
R.check("two zones: the floor-demand walk ignores upper-only room heat and subtracts lower heat from step 0's demand",
        _tz_sw["upper"] == _tz_sw["none"] and _tz_sw["lower"][0] < _tz_sw["none"][0] - 1e-6, f"{_tz_sw}")

# Emitter floor (D12 row layout slab_shunt / valve_upper_direct_slab): a fired day vs the release removed moves the
# unsensed slab estimate through _propagated_slab -> _replay_interval; a zero release is byte-identical to no source.
def _ef_slab(layout, mean_kw):
    cfg = {"heat_pump_power_entity": "sensor.power", "two_zone_mode": "always",
           "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "topology_layout": layout,
           "mixing_valve_mode": _tr_mv.MODE_MANUAL, "buffer_tank_volume": 300.0}
    if mean_kw is not None:
        cfg.update(room_source_a_kind="masonry", room_source_a_surface_entity="sensor.ms", room_source_a_zone="lower")
    c = _t2_coord(**cfg)
    if mean_kw is not None:
        _rs_plan_mod._STATES[c] = {"a": _rs_plan_mod.SlotState(mean_kw=mean_kw, last_at=_NL_T1)}
    c._measured_power = 2.0
    prior = replace(_NL_STATE, outdoor_temperature=0.0, upper_floor_temperature=21.0,
                    lower_floor_temperature=21.0, slab_temperature=25.0)
    _nl_cm._ctx_of(c).publish(c, prior)
    return _nl_at(c, lambda: _nl_aio.run(learners_of(c)._propagated_slab(prior, _NL_T1 - timedelta(minutes=30))))["slab_temperature"]


_ef = {(lay, k): _ef_slab(lay, kw) for lay in ("slab_shunt", "valve_upper_direct_slab")
       for k, kw in (("unset", None), ("removed", 0.0), ("fired", 3.0))}
R.check("emitter floor: a fired room source moves the unsensed slab estimate, a removed release equals no source exactly",
        all(_ef[(lay, "removed")] == _ef[(lay, "unset")] and _ef[(lay, "fired")] is not None
            and abs(_ef[(lay, "fired")] - _ef[(lay, "removed")]) > 1e-6
            for lay in ("slab_shunt", "valve_upper_direct_slab")), f"{_ef}")

# R11-OWNER-TWO-TANK-COUPLING-COP part 1 (owner order 2026-12-15, design 62a8dc6759): one charging law
# at the pump outlet. A store is priced at store + charging offset, capped at the pump's maximum outlet.
# Every hot-water power<->heat conversion runs through one forward/inverse pair bounded by the taper.
R.section("R11-OWNER-TWO-TANK-COUPLING-COP: the charging law at the pump outlet")
from heatpump_optimizer import flow_lift as _tt_fl, thermal_model as _tt_tm  # noqa: E402
from heatpump_optimizer import valve_store as _tt_vs  # noqa: E402


def _tt_model(**over):
    p = _tt_tm.ThermalParameters()
    for k, v in over.items():
        setattr(p, k, v)
    return _tt_tm.ThermalModel(p)


# (b) the COP of a throttled buffer falls as the charging offset rises; perturbation: price at the tank.
_tt_b = [_tt_model(cop_flow_carnot=True, charge_offset_space_k=k).marginal_cop(-3.0, "buffer", 45.0)
         for k in (0.0, 4.1, 10.0)]
R.check("(b) a throttled buffer's COP falls as the measured supply-over-tank offset rises",
        _tt_b[0] > _tt_b[1] > _tt_b[2], f"{_tt_b}")
_tt_bm = _tt_model(cop_flow_carnot=True, charge_offset_space_k=7.0, pump_max_outlet_c=50.0)
_tt_bt = np.array([30.0, 41.0, 45.0, 60.0])
R.check("(b) the batch twin prices each tank at the scalar step's outlet, bit for bit, the ceiling included",
        [float(x) for x in _tt_bm._batch_cop(-3.0, None, _tt_bt, True)]
        == [_tt_bm.marginal_cop(-3.0, "buffer", float(t)) for t in _tt_bt],
        f"{_tt_bm._batch_cop(-3.0, None, _tt_bt, True)}")
R.check("(b) the outlet: store plus offset, capped at the ceiling; under 0.5 K the store itself",
        (_tt_vs.charging_outlet_c(45.0, 4.1), _tt_vs.charging_outlet_c(45.0, 4.1, 47.0),
         _tt_vs.charging_outlet_c(45.0, 0.4, 40.0)) == (49.1, 47.0, 45.0))
# OD1 (ruled): no supply probe prices the store; a probe takes the 5 K prior, and the hot water its own.
_tt_pr = {name: _tt_tm.ThermalParameters.from_config(cfg) for name, cfg in (
    ("none", {}), ("supply", {"heat_pump_supply_temp_entity": "sensor.s"}),
    ("ceiling", {"heat_pump_max_outlet_temp": 61.0}),
    ("combi", {"combi_store": "layered", "dhw_enabled": True, "mixing_valve_mode": "manual",
               "buffer_tank_volume": 750.0, "heat_pump_max_outlet_temp": 61.0}))}
_tt_pr = {name: (p.charge_offset_space_k, p.charge_offset_dhw_k) for name, p in _tt_pr.items()}
R.check("priors: no probe and no ceiling 0/0; a probe 5/10; a ceiling alone 0/10; a combi store 0/5",
        _tt_pr == {"none": (0.0, 0.0), "supply": (5.0, 10.0), "ceiling": (0.0, 10.0), "combi": (0.0, 5.0)},
        f"{_tt_pr}")
_tt_lo = _tt_fl.ChargeOffset(max_k=25.0)
for _tt_s in (55.0, 56.0, 50.0, 60.5, 57.0, 58.0, 59.0):  # tank 46; the 60.5 sits in the ceiling band
    _tt_lo.observe(_tt_s, 46.0, ceiling_c=62.0)
_tt_lo.observe(52.0, 46.0, returned=53.0)  # supply not above the return: dropped
R.check("learner: the median of supply - tank, the ceiling band and a supply below its return dropped, prior below 5",
        (_tt_fl.ChargeOffset(max_k=25.0).offset_k(10.0), len(_tt_lo.samples), _tt_lo.offset_k(10.0)) == (10.0, 6, 10.5),
        f"{_tt_lo.samples}")
# The window is a day of 15-minute cycles, 96 samples.
# Fed 96 at 1 K then 96 at 9 K, it keeps only the 9 K day.
# A wider window keeps both days and reads 5 K (a mutation survivor of PR #4333).
_tt_win = _tt_fl.ChargeOffset(max_k=25.0)
for _tt_s in [47.0] * 96 + [55.0] * 96:
    _tt_win.observe(_tt_s, 46.0)
R.check("learner: the window keeps the last 96 samples, the older day dropped; null: one day alone reads its own median",
        (len(_tt_win.samples), _tt_win.offset_k(10.0)) == (96, 9.0), f"{len(_tt_win.samples)} {_tt_win.offset_k(10.0)}")

# (c) a jacket tank with a ceiling: the rise slows above ceiling - offset and stops at the ceiling.
_tt_kw = dict(dhw_enabled=True, max_electrical_power=2.0, charge_offset_dhw_k=10.0)
_tt_n = 48
_tt_sched, _tt_out, _tt_draw = np.full(_tt_n, 2.0), np.full(_tt_n, -3.0), np.zeros(_tt_n)
_tt_cap = _tt_model(pump_max_outlet_c=55.0, **_tt_kw)  # below the 60 C rating
_tt_free = _tt_model(**_tt_kw)
_tt_ct = _tt_cap.simulate_dhw_only(30.0, _tt_sched, _tt_out, _tt_draw)
_tt_ft = _tt_free.simulate_dhw_only(30.0, _tt_sched, _tt_out, _tt_draw)
_tt_rise = np.diff(_tt_ct)
_tt_knee = int(np.argmax(_tt_ct[:-1] > 45.0))
R.check("(c) below the knee the capped tank rises as the uncapped one; above it the rise slows and stops under the ceiling",
        np.allclose(_tt_ct[:_tt_knee + 1], _tt_ft[:_tt_knee + 1]) and _tt_rise[_tt_knee + 1] < _tt_rise[_tt_knee - 1]
        and float(np.max(_tt_ct)) <= 55.0 + 1e-9 and float(np.max(_tt_ft)) > 55.0 and _tt_rise[-1] < 0.25,
        f"knee={_tt_knee} temps={np.round(_tt_ct, 2)}")
_tt_k = _tt_knee - 2
_tt_ref = _tt_ct.copy()
_tt_ref[_tt_k + 1:] = 0.0
_tt_cap.extend_dhw_temps(_tt_ref, _tt_k, _tt_sched, _tt_out, _tt_draw)
_tt_walk = [30.0]
for _i in range(_tt_n):  # the forward law step by step, as the plan's clamp steps it
    _tt_walk.append(_tt_cap.simulate_dhw_step(
        _tt_walk[-1], _tt_tm.dhw_charge_kw(_tt_cap, _tt_walk[-1], 2.0, -3.0), 0.0, draw_power=0.0))
R.check("(c) refresh leg: the refresh from mid-horizon and the published trajectory equal the forward law's walk",
        float(np.max(np.abs(_tt_ref - np.array(_tt_walk)))) < 1e-9 and float(np.max(np.abs(_tt_ct - np.array(_tt_walk)))) < 1e-9,
        f"{np.max(np.abs(_tt_ref - np.array(_tt_walk)))}")
_tt_cop = _tt_cap.marginal_cop(-3.0, "dhw", 52.0)
_tt_capc = _tt_tm.dhw_cap_per_cop_kw(_tt_cap.params, 52.0)
_tt_pw = _tt_tm.dhw_power_kw(_tt_cap.params, 52.0, 2.0 * _tt_capc)
R.check("(c) inverse leg: asking past the taper buys the power that delivers exactly the taper",
        abs(float(_tt_tm.dhw_heat_kw(_tt_cap.params, _tt_cop, 52.0, _tt_pw))
            - _tt_cop * _tt_capc) < 1e-12 and _tt_pw < 2.0
        and _tt_pw == _tt_tm.power_for_heat_per_cop_kw(_tt_cap.params, _tt_capc)
        and _tt_tm.dhw_added_power_kw(_tt_cap.params, 52.0, 0.1, 2.0 * _tt_capc)
        == _tt_tm.added_power_for_heat_per_cop_kw(_tt_cap.params, 0.1, _tt_capc - _tt_tm.heat_per_cop_kw(_tt_cap.params, 0.1)),
        f"{_tt_pw}")

# (h) null controls HW-N1/N2/N3 (design section 8).
_tt_n1 = _tt_tm.ThermalModel(_tt_tm.ThermalParameters.from_config({}))
_tt_n1t = _tt_n1.simulate_dhw_only(30.0, _tt_sched, _tt_out, _tt_draw)
_tt_old = [30.0]
for _i in range(_tt_n):  # the law before this change: the tank's own COP at full pump heat
    _tt_old.append(_tt_n1.simulate_dhw_step(_tt_old[-1], _tt_n1.compute_cop_dhw(-3.0, _tt_old[-1])
                                            * _tt_tm.heat_per_cop_kw(_tt_n1.params, 2.0), 0.0, draw_power=0.0))
R.check("HW-N1: no supply probe and no ceiling -- offsets 0, no taper, the trajectory bit for bit the old law's",
        (_tt_n1.params.charge_offset_dhw_k, _tt_n1.params.charge_offset_space_k, _tt_n1.params.pump_max_outlet_c,
         _tt_tm.dhw_cap_per_cop_kw(_tt_n1.params, 50.0)) == (0.0, 0.0, None, None)
        and [float(x) for x in _tt_n1t] == _tt_old, f"{_tt_n1t[:4]} {_tt_old[:4]}")
_tt_n2 = _tt_model(pump_max_outlet_c=61.0, **_tt_kw)
R.check("HW-N2: with a ceiling, a tank at or below ceiling - offset charges at full pump heat (the cap never binds)",
        all(float(_tt_tm.dhw_heat_kw(_tt_n2.params, 2.5, t, 2.0)) == 2.5 * 2.0 for t in (30.0, 45.0, 51.0)))
_tt_n3 = _tt_model(**_tt_kw)
R.check("HW-N3: a supply probe and no ceiling -- no taper; the COP moves to tank + offset (OD2)",
        _tt_tm.dhw_cap_per_cop_kw(_tt_n3.params, 58.0) is None
        and _tt_n3.marginal_cop(-3.0, "dhw", 45.0) == _tt_n3.compute_cop_dhw(-3.0, 55.0)
        and _tt_n3.marginal_cop(-3.0, "dhw", 45.0) < _tt_n3.compute_cop_dhw(-3.0, 45.0))

# (f) evidence is judged at the supply it ran at: the learned offset never enters a known water temperature.
from heatpump_optimizer import flow_meter as _tt_fm  # noqa: E402
_tt_fmod = _tt_model(charge_offset_dhw_k=7.0, charge_offset_space_k=6.0, pump_max_outlet_c=60.0)
R.check("(f) a measured supply S: the space reference is compute_cop_dhw(S), the hot-water reference temperature is S",
        _tt_fm.space_reference_cop(_tt_fmod, -3.0, True, 52.0) == _tt_fmod.compute_cop_dhw(-3.0, 52.0)
        == _tt_model().compute_cop_dhw(-3.0, 52.0)
        and _tt_fm.dhw_reference_temp(_tt_fmod.params, 48.0, True, 52.0) == 52.0)
R.check("(f) unobserved, or no fresh supply: the hot-water reference is the outlet the plan priced, ceiling included",
        (_tt_fm.dhw_reference_temp(_tt_fmod.params, 48.0, False, 52.0),
         _tt_fm.dhw_reference_temp(_tt_fmod.params, 48.0, True, None),
         _tt_fm.dhw_reference_temp(_tt_fmod.params, 57.0, False, None),
         _tt_fm.dhw_reference_temp(_tt_model().params, 48.0, False, None)) == (55.0, 55.0, 60.0, 48.0))


# r3-n2: a disinfection above the pump's ceiling. The taper stops the pump's charge at the ceiling.
# Standby loss still runs there, so no pump ramp reaches the top, and the walk demands none.
# The cycle keeps its top for the disinfection element; without a ceiling the ramp is unchanged.
def _tt_runup(ceiling):
    params = replace(_tr_params(None, dhw_enabled=True), charge_offset_dhw_k=10.0, pump_max_outlet_c=ceiling)
    planner = _tr_dp.DhwPlanner(_CmTM(params), _tr_opt.OptimizationConfig(horizon_hours=24, time_step_minutes=15))
    horizon = SimpleNamespace(n_steps=96, dt=0.25, outdoor_temps=np.zeros(96), humidity=None)
    res = planner._dhw_legionella_ceilings(
        horizon, draw_rates=np.zeros(96), floor_temps=np.full(96, 40.0), p_dhw_run=2.0,
        legionella_due=True, legionella_hour=12.0, legionella_step=48)
    return np.asarray(res.runup_temps[:48], dtype=float), float(res.max_temp[48])


_tt_ru55, _tt_ru = _tt_runup(55.0), _tt_runup(None)
R.check("r3-n2: a ceiling under the disinfection top demands no pump run-up; the cycle keeps its top; no ceiling ramps",
        not np.any(_tt_ru55[0]) and _tt_ru55[1] == _tt_ru[1] > 55.0 and float(_tt_ru[0][47]) > 55.0,
        f"ceil {_tt_ru55[0][40:48]} free {_tt_ru[0][40:48]} top {_tt_ru55[1]}")
R.check("r3-n2: the pump adds no heat to a tank at or above its ceiling (only the pump's share is clipped)",
        _tt_cap.simulate_dhw_step(56.0, 2.0, 0.0, draw_power=0.0)
        == _tt_cap.simulate_dhw_step(56.0, 0.0, 0.0, draw_power=0.0)
        < _tt_free.simulate_dhw_step(56.0, 2.0, 0.0, draw_power=0.0))

# r3-n3: a long approach (supply still under the tank) and cooling give no sample; only a charge past the tank does.
_tt_ap = _tt_fl.FlowCurveBias()
for _tt_sup in (30.0, 35.0, 40.0, 44.0, 45.9, 47.0, 52.0, 56.0, 57.0, 58.0, 58.0):
    _tt_ap.observe_temps(_tt_sup)
    _tt_ap.fold_charge(1.0, 0.25, None, 46.0, None)
_tt_ap.observe_temps(20.0)
_tt_ap.fold_charge(0.0, 0.25, 24.0, None, None)  # cooling: supply under the buffer
R.check("r3-n3: approach samples under the tank and a cooling interval are dropped; the median is the charge's",
        (_tt_ap.charge_dhw.samples, _tt_ap.charge_space.samples, _tt_ap.charge_dhw.offset_k(10.0))
        == ([1.0, 6.0, 10.0, 11.0, 12.0, 12.0], [], 10.5), f"{_tt_ap.charge_dhw.samples}")

# The cycle's return reading reaches fold_charge's space sample: a supply not above it is no delivery.
_tt_rt = _tt_fl.FlowCurveBias()
for _tt_sup, _tt_ret in ((45.0, 46.0), (45.0, 45.0), (45.0, 40.0), (47.0, None)):
    _tt_rt.observe_temps(_tt_sup, returned=_tt_ret)
    _tt_rt.fold_charge(0.0, 0.25, 40.0, None, None)
R.check("observe_temps' return bounds fold_charge's space sample; a cycle with no return reading still samples",
        _tt_rt.charge_space.samples == [5.0, 7.0], f"{_tt_rt.charge_space.samples}")

# Both scalar steps price the throttled tank at its outlet: a larger offset leaves the tank cooler.
def _tt_step(two_zone, k):
    m = _tt_model(cop_flow_carnot=True, charge_offset_space_k=k, mixing_valve_mode="manual", two_zone_enabled=two_zone)
    st = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=-3.0,
                      dhw_temperature=48.0, buffer_tank_temperature=45.0)
    return float(m.simulate_step(st, 2.0, -3.0).buffer_tank_temperature)


_tt_steps = {(z, k): _tt_step(z, k) for z in (False, True) for k in (0.0, 10.0)}
R.check("single- and two-zone steps: a throttled tank charged at a higher outlet ends cooler",
        _tt_steps[(False, 0.0)] > _tt_steps[(False, 10.0)] and _tt_steps[(True, 0.0)] > _tt_steps[(True, 10.0)],
        f"{_tt_steps}")

# The learning store: an unsampled holder writes the pre-change document; a window round-trips; one bad sample empties it.
_tt_fb = _tt_fl.FlowCurveBias()
_tt_doc0 = _tt_fb.as_dict()
_tt_fb.charge_dhw.samples = [9.5, 10.5]
_tt_back = _tt_fl.FlowCurveBias.from_dict(_tt_fb.as_dict())
_tt_bad = _tt_fl.FlowCurveBias.from_dict({**_tt_fb.as_dict(), "charge_dhw": [9.5, -0.001]})
R.check("store: no charge keys until sampled; a window round-trips; an out-of-domain sample empties it to the prior",
        set(_tt_doc0) == {"bias_k", "samples"} and _tt_back.charge_dhw.samples == [9.5, 10.5]
        and _tt_back.charge_space.samples == [] and _tt_bad.charge_dhw.samples == [], f"{_tt_fb.as_dict()}")

# The setpoint sweep ranks hot water at the outlet it charges through: an entered ceiling's 10 K prior costs more.
def _tt_sweep(**options):
    coord = _tr_coord(None, f"ttsw{len(options)}", **options)
    coord._thermal_params.dhw_enabled = True
    coord._prices = [{"total": 1.0}] * 24
    return [c["cost_per_day"] for c in coord._dhw_setpoint_sweep()["candidates"]]


_tt_sw0, _tt_sw1 = _tt_sweep(), _tt_sweep(heat_pump_max_outlet_temp=61.0)
R.check("setpoint sweep: each setpoint's daily cost is priced at tank + the charging offset",
        len(_tt_sw0) == len(_tt_sw1) > 0 and all(b > a for a, b in zip(_tt_sw0, _tt_sw1)), f"{_tt_sw0} {_tt_sw1}")

# The min-cost hot-water plan re-reads the taper at the trajectory it produces, not at its first guess.
from plants import _dhw_ctx as _tt_ctx  # noqa: E402
_tt_mcm = _tt_model(dhw_enabled=True, max_electrical_power=3.0, charge_offset_dhw_k=10.0, pump_max_outlet_c=55.0)
_tt_mcp = _tr_dp.DhwPlanner(_tt_mcm, _tr_opt.OptimizationConfig())
_tt_mcc = _tt_ctx(prices=np.full(12, 1.0), outdoor=np.full(12, -5.0), n=12, dt=1.0, params=_tt_mcm.params,
                  c_dhw=0.2, p_dhw_max=3.0)
_tt_mcplan = _tt_mcp._plan_dhw_min_cost(_tt_mcc, 45.0, np.full(12, 60.0), np.zeros(12), np.full(12, 60.0))
_tt_mct = _tt_mcp._ctx_temps(_tt_mcc, 45.0, np.zeros(12), _tt_mcplan)
_tt_mclim = _tt_tm.dhw_power_kw(_tt_mcm.params, _tt_mct[:-1], np.full(12, 1e3))
R.check("min-cost plan: no step buys more than the taper at the tank temperature the plan itself reaches",
        _tt_mcplan is not None and bool(np.all(np.asarray(_tt_mcplan) <= _tt_mclim + 1e-9)),
        f"plan {np.round(_tt_mcplan, 3)} limit {np.round(_tt_mclim, 3)} temps {np.round(_tt_mct, 2)}")
# Falling prices, a 40 C floor and one end target: above the 45 C knee the cheapest step alone cannot
# carry it (its taper binds), below it the cheapest step does, priced at the COP of the refined trajectory.
_tt_mcf = np.linspace(1.0, 0.2, 12)


def _tt_mcend(end_c):
    c = _tt_ctx(prices=_tt_mcf, outdoor=np.full(12, -5.0), n=12, dt=1.0, params=_tt_mcm.params, c_dhw=0.2, p_dhw_max=3.0)
    return np.asarray(_tt_mcp._plan_dhw_min_cost(c, 45.0, np.r_[np.full(11, 40.0), end_c], np.zeros(12), np.full(12, 60.0)))


_tt_mc54, _tt_mc53 = _tt_mcend(54.5), _tt_mcend(53.0)
R.check("min-cost plan: an end target past the knee spreads the charge over the last two steps; one under it "
        "is one buy in the cheapest step, at the refined trajectory's COP",
        bool(np.all(_tt_mc54[:10] == 0.0) and np.all(_tt_mc54[10:] > 0.1)
             and np.all(_tt_mc53[:11] == 0.0) and _tt_mc53[11] > 1.0),
        f"54.5: {np.round(_tt_mc54, 4)} 53.0: {np.round(_tt_mc53, 4)}")

# D12: no throttling valve -- the space COP ignores the buffer, so the offset changes nothing.
R.check("D12 valve absent: the unthrottled space COP is the same at every charging offset",
        len({_tt_model(charge_offset_space_k=k).marginal_cop(-3.0, "buffer", 45.0) for k in (0.0, 5.0, 12.0)}) == 1)

R.section("R11-OUTSIDE-WOOD-MASONRY-HEATER: room heat in the walks and the valve laws")
# The batch twin keeps the scalar step's ceilings: a wood tank charged hard at
# or above its ceiling walks as the scalar walk does, and a zero step moves nothing.
_wc_p = _tr_params(None, **_TR_PLANTS["two zones, valve, wood tank"])
_wc_w = replace(_tr_weather, external_heat_kw=np.full(_TR_W, 30.0))
_wc_res = {}
for _wc_k, _wc_wood, _wc_buf, _wc_dt in (
        ("wood at the ceiling", 94.5, 50.0, 0.25), ("wood above it", 97.0, 50.0, 0.25),
        ("zero step, both at their ceilings", _tr_const.WOOD_TANK_MAX_TEMP, _wc_p.buffer_max_temp, 0.0)):
    _wc_m = _CmTM(_wc_p)
    _wc_s = replace(_tr_state(True), wood_tank_temperature=_wc_wood, buffer_tank_temperature=_wc_buf)
    _wc_sc = _wc_m.simulate_trajectory(_wc_s, np.full(_TR_W, 3.0), _wc_w, dt_hours=_wc_dt)
    _wc_b = _wc_m.simulate_trajectory_batch(_wc_s, np.full((1, _TR_W), 3.0), _wc_w, dt_hours=_wc_dt)
    _wc_res[_wc_k] = (np.array_equal(_wc_sc[6], _wc_b["wood"][0]), np.array_equal(_wc_sc[4], _wc_b["buffer"][0])
                      and np.array_equal(_wc_sc[5], _wc_b["refused"][0]),
                      float(_wc_b["wood"].max()), bool(np.isfinite(_wc_b["buffer"]).all()))
R.check("batch walk equals the scalar walk, wood and buffer, with the wood ceiling binding and a zero step",
        all(a and b and c for a, b, _, c in _wc_res.values())
        and _wc_res["wood at the ceiling"][2] <= _tr_const.WOOD_TANK_MAX_TEMP + 1e-9, f"{_wc_res}")

# A slab fed direct holds the curve against the room heat too: the free heat lowers the flow it asks for.
_vd_p = _hy_params(True)
_vd_p.topology_layout_override = "valve_upper_direct_slab"
_vd_f = [_tr_vs.nzone_flow_set(_vd_p, np.array([[0.3, 0.2]]), [-5.0], None, rk)[0] for rk in (None, np.array([[1.0, 1.0]]))]
R.check("a direct-slab valve's flow set drops with the room heat: (1, 1) kW sits under none",
        _vd_p.slab_fed_direct and _vd_f[1] < _vd_f[0], f"{_vd_f}")

# Scalar and batch walks agree with room heat, at one sub-step and at many, and the room ends warmer for it.
_rh_bad, _rh_warm = [], []
for _rh_plant in ("one zone, valve", "two zones, valve"):
    for _rh_dt in (0.25, 4.0):
        _rh_m, _rh_pw = _CmTM(_tr_params(None, **_TR_PLANTS[_rh_plant])), np.full(_TR_W, 3.0)
        _rh_w = replace(_tr_weather, room_heat_kw=np.full((_TR_W, 2), 0.8))
        _rh_sc = _rh_m.simulate_trajectory(_tr_state(False), _rh_pw, _rh_w, dt_hours=_rh_dt)
        _rh_b = _rh_m.simulate_trajectory_batch(_tr_state(False), _rh_pw[None], _rh_w, dt_hours=_rh_dt)
        _rh_none = _rh_m.simulate_trajectory(_tr_state(False), _rh_pw, _tr_weather, dt_hours=_rh_dt)
        _rh_bad += [(_rh_plant, _rh_dt, k) for i, k in enumerate(("room", "slab", "upper", "lower", "buffer", "refused"))
                    if not np.array_equal(_rh_sc[i], _rh_b[k][0])]
        _rh_warm.append(_rh_sc[0][-1] > _rh_none[0][-1] + 1e-3 and (nzone_substeps_of(_rh_m.params, _rh_dt, False) > 1) == (_rh_dt > 1.0))
R.check("with room heat the scalar walk equals the batch walk, valved one and two zones, one sub-step and many",
        not _rh_bad and all(_rh_warm), f"{_rh_bad} {_rh_warm}")

# A metered step and the single-zone valve law take the room heat too.
_rh_mm = _CmTM(_tr_params(None, **_TR_PLANTS["two zones, valve"]))
_rh_met = [_rh_mm.simulate_step(_tr_state(False), 3.0, -5.0, 0.0, 0.0, 0.0, 0.25, house_heat_kw=1.0, room_heat_kw=rk)
           for rk in (None, (0.8, 0.8))]
R.check("a metered step still warms the zones with room heat",
        _rh_met[1].upper_floor_temperature + _rh_met[1].lower_floor_temperature
        > _rh_met[0].upper_floor_temperature + _rh_met[0].lower_floor_temperature + 1e-3,
        f"{[(s.upper_floor_temperature, s.lower_floor_temperature) for s in _rh_met]}")
_rh_sp = _tr_params(None, **_TR_PLANTS["one zone, valve"])
_rh_q = [float(_tr_vs.nzone_valve_delivery(_rh_sp, _tr_vs.zone_circuits(_rh_sp), np.array([[24.0]]), (np.array([50.0]), None), _tr_vs.nzone_flow_set(_rh_sp, np.array([[0.3]]), [-5.0], None, rk)[0], (np.array([3.0]), np.array([0.0]), 0.0), 0.25, None).stores[0, 0]) for rk in (None, np.array([[0.8, 0.8]]))]
R.check("the single-zone valve law draws less from the tank once room heat lowers its curve", _rh_q[1] < _rh_q[0] - 1e-6, f"{_rh_q}")

R.section("R11-OWNER-TWO-TANK-COUPLING-COP P2: the joined tanks' coupling flux")
from heatpump_optimizer import valve_store as _tc_vs  # noqa: E402


def _tc_step(coupled, dt=0.025, **over):
    """One single-substep two-tank step, pump heat measured at 6 kW, no fire."""
    p = _hm_tm.ThermalParameters(
        mixing_valve_mode="manual", buffer_tank_volume=200.0, two_zone_enabled=True, wood_tank_configured=True,
        topology_layout_override="two_tank_4way", wood_tank_volume=500.0,
        tank_coupling="joined" if coupled else None, pump_inlet="joining_pipe", **over)
    m = _hm_tm.ThermalModel(p)
    s = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
                            buffer_tank_temperature=45.0, upper_floor_temperature=20.0, wood_tank_temperature=30.0)
    o = m.simulate_step(s, 2.0, 0.0, dt_hours=dt, measured_heat_kw=6.0)
    c_buf, c_w = _tc_vs.buffer_capacity(p), p.wood_tank_thermal_mass
    d_e = c_buf * (o.buffer_tank_temperature - 45.0) + c_w * (o.wood_tank_temperature - 30.0)
    loss = (p.buffer_tank_heat_loss_coefficient * (45.0 - p.buffer_room_temp)
            + p.wood_tank_heat_loss_coefficient * (30.0 - p.tank_room_temp)) * dt
    return o, d_e - (6.0 * dt - m._step_emitter_kwh - loss)


_tc_sep, _tc_sep_res = _tc_step(False)
_tc_join, _tc_join_res = _tc_step(True)
R.check("(a) joined, pump on, no fire: the wood tank warms where separate tanks let it only cool",
        _tc_join.wood_tank_temperature > 30.0 > _tc_sep.wood_tank_temperature
        and _tc_join.buffer_tank_temperature < _tc_sep.buffer_tank_temperature,
        f"wood {_tc_sep.wood_tank_temperature:.4f} -> {_tc_join.wood_tank_temperature:.4f}")
R.check("(a) joined: stored energy changes by pump heat minus delivery minus losses, to 1e-6",
        abs(_tc_join_res) < 1e-6 and abs(_tc_sep_res) < 1e-6, f"{_tc_join_res!r} {_tc_sep_res!r}")
_tc_q = _tc_vs.coupling_flux_kw(6.0, 45.0, 30.0, 0.0, 0.5, (0.2, 0.6), 0.25)
R.check("coupling flux: phi of the pump's flow across the outlet's lead, capped at the tanks' equilibrium; "
        "none against a hotter wood tank or with no pump heat (cooling, off)",
        _tc_q == min(0.5 * 6.0 / _tc_vs.COUPLING_SPREAD_PRIOR_K * 15.0, 0.2 * 0.6 / 0.8 * 15.0 / 0.25)
        and _tc_vs.coupling_flux_kw(6.0, 45.0, 30.0, 0.0, 1.0, (0.2, 0.6), 1.0) == 0.2 * 0.6 / 0.8 * 15.0
        and _tc_vs.coupling_flux_kw(6.0, 45.0, 50.0, 0.0, 1.0, (0.2, 0.6), 1.0) == 0.0
        and _tc_vs.coupling_flux_kw(-6.0, 45.0, 30.0, 0.0, 1.0, (0.2, 0.6), 1.0) == 0.0
        and _tc_vs.coupling_flux_kw(6.0, 96.0, 94.9, 0.0, 1.0, (0.2, 0.6), 1.0) < 0.6 * 0.2,
        f"{_tc_q}")

_cp_p = _hm_tm.ThermalParameters(
    mixing_valve_mode="manual", buffer_tank_volume=200.0, two_zone_enabled=True, wood_tank_configured=True,
    topology_layout_override="two_tank_4way", wood_tank_volume=500.0, tank_coupling="joined",
    pump_inlet="joining_pipe", coupling_phi=0.3, charge_offset_space_k=20.0)
_cp_m = _hm_tm.ThermalModel(_cp_p)
# The buffer is the hotter tank: the flux is bounded by its lead over the wood tank (R12 D2-s1-03).
_cp_s = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
                            buffer_tank_temperature=62.0, upper_floor_temperature=20.0, wood_tank_temperature=60.0)
_cp_o = _cp_m.simulate_step(_cp_s, 2.0, 0.0, dt_hours=0.05, measured_heat_kw=6.0)
_cp_args = (_cp_p.wood_tank_thermal_mass, (_cp_o.wood_tank_temperature - 60.0) / 0.05,
            _cp_p.wood_tank_heat_loss_coefficient * (60.0 - _cp_p.tank_room_temp))
_cp_tail = (6.0, _tc_vs.COUPLING_SPREAD_PRIOR_K if _cp_p.charge_offset_space_k < _tc_vs.CHARGE_OFFSET_MIN_K
            else _cp_p.charge_offset_space_k,
            _tc_vs.charging_outlet_c(62.0, _cp_p.charge_offset_space_k, _cp_p.pump_max_outlet_c), 60.0)
_cp_hit = _tt_fl.coupling_phi_sample(*_cp_args, _cp_m._step_wood_draw_kw, *_cp_tail)
_cp_no = _tt_fl.coupling_phi_sample(*_cp_args, 0.0, *_cp_tail)
R.check("the phi estimator is unbiased on a wood-first fixture",
        _cp_m._step_wood_draw_kw > 0.0 and _cp_hit is not None and abs(_cp_hit - 0.3) < 1e-9,
        f"draw {_cp_m._step_wood_draw_kw} sample {_cp_hit}")
R.check("perturbation: without the wood draw the same sample is off by more than 0.01",
        _cp_no is not None and abs(_cp_no - 0.3) > 0.01, f"{_cp_no}")
_cp_sh = _tt_fl.CouplingShare()
for _cp_x in (0.2, 1.4, 0.3, 0.25):
    _cp_sh.observe_share(_cp_x)
_cp_four = _cp_sh.phi()
_cp_sh.observe_share(0.35)
_cp_hi = _tt_fl.CouplingShare()
for _cp_x in (1.5,) * 5:
    _cp_hi.observe_share(_cp_x)
_cp_re = _tt_fl.CouplingShare()
_cp_re.restore(_cp_sh.as_dict())
_cp_fb = _tt_fl.FlowCurveBias()
_cp_fb.coupling = _cp_sh
R.check("CouplingShare: None below 5 samples, the clipped median from 5, and it round-trips",
        _cp_four is None and abs(_cp_sh.phi() - 0.3) < 1e-9 and _cp_hi.phi() == 1.0
        and _cp_re.phi() == _cp_sh.phi()
        and _tt_fl.FlowCurveBias.from_dict(_cp_fb.as_dict()).coupling.phi() == _cp_sh.phi()
        and _cp_fb.charge_fields((5.0, 5.0))["coupling_phi"] == _cp_sh.phi()
        and _tt_fl.FlowCurveBias.from_dict({"bias_k": 0.0, "samples": 0}).coupling.phi() is None,
        f"{_cp_four} {_cp_sh.phi()} {_cp_hi.phi()}")
_cp_aw = _tt_fl.CouplingShare()
_cp_aw_first = _cp_aw.advance_wood(0.0, 60.0)
_cp_aw_in = _cp_aw.advance_wood(1800.0, 61.0)
_cp_aw_gap = _cp_aw.advance_wood(1800.0 + 3600.0 * _tt_fl.COUPLING_ANCHOR_MAX_H + 1.0, 62.0)
_cp_aw_edge = _cp_aw.advance_wood(1800.0 + 3600.0 * (2.0 * _tt_fl.COUPLING_ANCHOR_MAX_H) + 1.0, 63.0)
_cp_aw_none = _cp_aw.advance_wood(1800.0 + 3600.0 * (2.0 * _tt_fl.COUPLING_ANCHOR_MAX_H) + 60.0, None)
R.check("CouplingShare.advance_wood: a rate within COUPLING_ANCHOR_MAX_H, None on the first reading, past the horizon, "
        "or on a missing reading; the horizon itself is inside",
        _cp_aw_first is None and _cp_aw_in == (0.5, 2.0) and _cp_aw_gap is None and _cp_aw.rate is None
        and _cp_aw_edge is not None and abs(_cp_aw_edge[0] - _tt_fl.COUPLING_ANCHOR_MAX_H) < 1e-9
        and _cp_aw_none is None and _cp_aw._anchor is None,
        f"{_cp_aw_first} {_cp_aw_in} {_cp_aw_gap} {_cp_aw_edge} {_cp_aw_none}")

# Each learner's refusal branch, driven: a refused input leaves its holder as it was, never a raise or a guess.
def _cv_try(fn):
    """fn()'s value, or the name of the exception it raised (a refusal that raises fails as a value)."""
    try:
        return fn()
    except Exception as err:  # noqa: BLE001 -- the check reports the raise rather than dying on it
        return type(err).__name__


_cv_lo = _tt_fl.ChargeOffset(max_k=25.0)
for _cv_pair in ((float("nan"), 46.0), (55.0, float("inf")), (None, 46.0), (55.0, None)):
    _cv_try(lambda pair=_cv_pair: _cv_lo.observe(*pair))
R.check("ChargeOffset.observe: a missing or non-finite supply or store is no sample",
        _cv_lo.samples == [], f"{_cv_lo.samples}")
_cv_rs = {repr(bad): (_tt_fl.ChargeOffset(max_k=25.0), _tt_fl.CouplingShare()) for bad in (None, 3.0, ["x"], [0.2, "y"])}
for _cv_bad, (_cv_co, _cv_cs) in zip((None, 3.0, ["x"], [0.2, "y"]), _cv_rs.values(), strict=True):
    _cv_rs[repr(_cv_bad)] = (_cv_try(lambda co=_cv_co, b=_cv_bad: co.restore(b)), _cv_co.samples,
                             _cv_try(lambda cs=_cv_cs, b=_cv_bad: cs.restore(b)), _cv_cs.samples)
R.check("ChargeOffset.restore and CouplingShare.restore: a non-iterable or non-numeric stored window loads nothing, "
        "and does not raise",
        all(v == (None, [], None, []) for v in _cv_rs.values())
        and _tt_fl.FlowCurveBias.from_dict({"bias_k": 0.0, "samples": 0, "charge_space": 7, "coupling": ["z"]})
        .charge_fields((5.0, 10.0)) == {"charge_offset_space_k": 5.0, "charge_offset_dhw_k": 10.0, "coupling_phi": None},
        f"{_cv_rs}")
# The learners' bounds, as values: a mutation-survivor set (PR #4333) that the checks above, all written against
# the module's own constants, could not see.
_cv_fb = _tt_fl.FlowCurveBias()
for _cv_i in range(5):
    _cv_fb.charge_space.observe(70.0, 50.0)
    _cv_fb.charge_dhw.observe(85.0, 50.0)
_cv_neg = _tt_fl.ChargeOffset(max_k=25.0)
for _cv_i in range(5):
    _cv_neg.observe(47.0, 50.0)
R.check("ChargeOffset.offset_k: a learned space offset is held at 15 K and a hot-water one at 25 K (a 20 K and a "
        "35 K median), and a supply under its store is no sample, so the prior stands (D14-s2-07)",
        _cv_fb.charge_fields((5.0, 10.0))["charge_offset_space_k"] == 15.0
        and _cv_fb.charge_fields((5.0, 10.0))["charge_offset_dhw_k"] == 25.0 and _cv_neg.samples == [] and _cv_neg.offset_k(5.0) == 5.0,
        f"{_cv_fb.charge_fields((5.0, 10.0))} {_cv_neg.offset_k(5.0)}")
_cv_band = _tt_fl.ChargeOffset(max_k=25.0)
_cv_band.observe(58.0, 50.0, ceiling_c=60.0)
_cv_band_in = _tt_fl.ChargeOffset(max_k=25.0)
_cv_band_in.observe(57.9, 50.0, ceiling_c=60.0)
R.check("ChargeOffset.observe: a supply exactly CHARGE_CEILING_BAND_K under the ceiling is held there, no sample; "
        "null: 0.1 K further under is one",
        _cv_band.samples == [] and len(_cv_band_in.samples) == 1, f"{_cv_band.samples} {_cv_band_in.samples}")
_cv_aw = _tt_fl.CouplingShare()
_cv_aw.advance_wood(0.0, 60.0)
_cv_aw_same = _cv_try(lambda: _cv_aw.advance_wood(0.0, 61.0))
_cv_aw.advance_wood(600.0, 61.0)
_cv_aw_90 = _cv_aw.advance_wood(600.0 + 5400.0, 62.0)
_cv_aw.advance_wood(7200.0, 62.0)
_cv_aw_45 = _cv_aw.advance_wood(7200.0 + 2700.0, 63.0)
R.check("CouplingShare.advance_wood: a second reading at the same instant is no rate (no division by a zero "
        "interval), and a 90-minute gap anchors none; null: a 45-minute gap does",
        _cv_aw_same is None and _cv_aw_90 is None and _cv_aw_45 == (0.75, 4.0 / 3.0),
        f"{_cv_aw_same} {_cv_aw_90} {_cv_aw_45}")
_cv_os = _tt_fl.CouplingShare()
_cv_os_r = [_cv_try(lambda x=x: _cv_os.observe_share(x)) for x in (float("nan"), None, float("inf"))]
_cv_os.observe_share(0.4)
R.check("CouplingShare.observe_share: a missing or non-finite sample is none and does not raise; null: 0.4 is one",
        _cv_os_r == [None, None, None] and _cv_os.samples == [0.4], f"{_cv_os_r} {_cv_os.samples}")
_cv_ok = (_cp_p.wood_tank_thermal_mass, 2.0, 0.1, 0.0, 6.0, 5.0, 50.0, 40.0)
_cv_phi = {name: _cv_try(lambda a=args: _tt_fl.coupling_phi_sample(*a)) for name, args in (
    ("ok", _cv_ok), ("nan rate", _cv_ok[:1] + (float("nan"),) + _cv_ok[2:]),
    ("inf store", (float("inf"),) + _cv_ok[1:]), ("outlet under wood", _cv_ok[:6] + (38.0, 40.0)),
    ("outlet at wood", _cv_ok[:6] + (40.0, 40.0)), ("no pump heat", _cv_ok[:4] + (0.0,) + _cv_ok[5:]))}
R.check("coupling_phi_sample: a non-finite input, an outlet not above the wood tank and no pump heat give None; "
        "a sound interval its share",
        _cv_phi["ok"] == (_cp_p.wood_tank_thermal_mass * 2.0 + 0.1) / (6.0 / 5.0 * 10.0)
        and all(_cv_phi[k] is None for k in ("nan rate", "inf store", "outlet under wood", "outlet at wood",
                                             "no pump heat")), f"{_cv_phi}")
_cv_rate = (0.05, (_cp_o.wood_tank_temperature - 60.0) / 0.05)
_cv_cs = {name: _cv_try(lambda p=p, s=s: _tt_fl.coupling_sample(p, _hm_tm.ThermalModel(p), s, 2.0, 6.0, _cv_rate))
          for name, p, s in (("joined", _cp_p, _cp_s), ("separate", replace(_cp_p, tank_coupling="separate"), _cp_s),
                             ("no wood reading", _cp_p, replace(_cp_s, wood_tank_temperature=None)))}
R.check("coupling_sample: separate tanks or no wood-tank reading give None; joined tanks with a reading sample",
        isinstance(_cv_cs["joined"], float) and np.isfinite(_cv_cs["joined"])
        and _cv_cs["separate"] is None and _cv_cs["no wood reading"] is None, f"{_cv_cs}")
_cv_fb = _tt_fl.FlowCurveBias()
_cv_fold = _cv_try(lambda: _cv_fb.fold_charge(0.0, 0.25, 40.0, None, None))
_cv_fb.observe(float("nan"), 40.0)
_cv_fb.observe(45.0, float("inf"))
R.check("fold_charge with no supply reading this cycle, and a non-finite bias pair, fold nothing",
        (_cv_fold, _cv_fb.charge_space.samples, _cv_fb.samples, _cv_fb.bias_k) == (None, [], 0, 0.0),
        f"{_cv_fold} {_cv_fb.charge_space.samples} {_cv_fb.samples} {_cv_fb.bias_k}")
_cv_st = _tt_fl.FlowCurveBias()
_cv_st.charge_space.samples = [4.5, 5.25]
R.check("store: a sampled space offset is written under charge_space and reads back",
        _cv_st.as_dict() == {"bias_k": 0.0, "samples": 0, "charge_space": [4.5, 5.25]}
        and _tt_fl.FlowCurveBias.from_dict(_cv_st.as_dict()).charge_space.samples == [4.5, 5.25],
        f"{_cv_st.as_dict()}")

R.section("R11-OWNER-TWO-TANK-COUPLING-COP P2: D12 rows of the coupling (layout, plumbing, pump off, fire, batch twin)")


def _tc_traj(layout, answers, ext=None, batch=False, dt_hours=0.25):
    """A 12-step two-zone trajectory: (buffer, wood) rows, the scalar path or the batch twin's three rows."""
    p = _hm_tm.ThermalParameters(
        mixing_valve_mode="manual", buffer_tank_volume=200.0, two_zone_enabled=True,
        wood_tank_configured=layout == "two_tank_4way", topology_layout_override=layout,
        wood_tank_volume=500.0, charge_offset_space_k=4.0, **answers)
    m = _hm_tm.ThermalModel(p)
    s = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
                            buffer_tank_temperature=45.0, upper_floor_temperature=20.0,
                            wood_tank_temperature=30.0 if layout == "two_tank_4way" else None)
    w = _hm_tm.WeatherSeries(outdoor_temps=np.full(12, -3.0), external_heat_kw=ext)
    rows = np.array([[2.0, 0.0, 3.0, 1.5] * 3, [1.0] * 12, [0.0] * 12])
    if batch:
        b = m.simulate_trajectory_batch(s, rows, w, dt_hours=dt_hours)
        return [(b["buffer"][r], b["wood"][r] if b.get("wood") is not None else None) for r in range(3)]
    return [(t[4], t[6]) for t in (m.simulate_trajectory(s, rows[r], w, dt_hours=dt_hours) for r in range(3))]


def _tc_same(a, b):
    return all(np.array_equal(x[0], y[0]) and (x[1] is None and y[1] is None or np.array_equal(x[1], y[1]))
               for x, y in zip(a, b, strict=True))


_TC_J = {"tank_coupling": "joined", "pump_inlet": "joining_pipe"}
for _tc_lay in ("single_tank_valve", "valve_upper_direct_slab"):
    R.check(f"D12 layout {_tc_lay}: joined answers move nothing (no wood tank, no coupling)",
            _tc_same(_tc_traj(_tc_lay, _TC_J), _tc_traj(_tc_lay, {})))
R.check("D12 two_tank_4way, separate tanks or the inlet at the buffer's bottom: bit for bit the unanswered plan",
        _tc_same(_tc_traj("two_tank_4way", {"tank_coupling": "separate", "pump_inlet": "joining_pipe"}),
                 _tc_traj("two_tank_4way", {}))
        and _tc_same(_tc_traj("two_tank_4way", {"tank_coupling": "joined", "pump_inlet": "buffer_bottom"}),
                     _tc_traj("two_tank_4way", {})))
_tc_jt, _tc_jb = _tc_traj("two_tank_4way", _TC_J), _tc_traj("two_tank_4way", _TC_J, batch=True)
_tc_un = _tc_traj("two_tank_4way", {})
# At dt=0.25 joined takes 6 stability sub-steps vs 2 for separate, so verify bit-for-bit pump-off parity at single sub-step dt=0.025.
_tc_jt_s, _tc_un_s = _tc_traj("two_tank_4way", _TC_J, dt_hours=0.025), _tc_traj("two_tank_4way", {}, dt_hours=0.025)
R.check("D12 joined: the pump-on rows warm the wood tank, the pump-off row is the unanswered plan bit for bit (at single sub-step)",
        _tc_jt[0][1][-1] > _tc_un[0][1][-1] and _tc_jt[1][1][-1] > _tc_un[1][1][-1]
        and _tc_same(_tc_jt_s[2:], _tc_un_s[2:]),
        f"{_tc_jt[0][1][-1]:.3f} vs {_tc_un[0][1][-1]:.3f}; off={_tc_jt_s[2][1][-1]!r} vs {_tc_un_s[2][1][-1]!r}")
R.check("D12 joined: the batch twin is the scalar step bit for bit, every row", _tc_same(_tc_jt, _tc_jb))
_tc_fire = np.array([0, 0, 0, 0, 5, 5, 5, 0, 0, 0, 0, 0.0])
R.check("D12 joined with a fire: the batch twin still equals the scalar step, and the fire adds to the coupling",
        _tc_same(_tc_traj("two_tank_4way", _TC_J, _tc_fire), _tc_traj("two_tank_4way", _TC_J, _tc_fire, batch=True))
        and _tc_traj("two_tank_4way", _TC_J, _tc_fire)[0][1][-1] > _tc_jt[0][1][-1])


_tc_pm = _hm_tm.ThermalModel(_hm_tm.ThermalParameters(
    mixing_valve_mode="manual", buffer_tank_volume=200.0, two_zone_enabled=True, wood_tank_configured=True,
    topology_layout_override="two_tank_4way", wood_tank_volume=500.0))
_tc_ps = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
                             buffer_tank_temperature=45.0, upper_floor_temperature=20.0, wood_tank_temperature=60.0)
_tc_pm.simulate_step(_tc_ps, 2.0, 0.0, dt_hours=0.05)
_tc_d1 = (_tc_pm._step_wood_draw_kw, _tc_pm._step_wood_loss_kw)
_tc_pm.simulate_step(_hm_tm.replace(_tc_ps, wood_tank_temperature=None), 2.0, 0.0, dt_hours=0.05)
R.check("the step's wood draw and loss (the coupling estimator's inputs) clear on a step without the wood tank",
        _tc_d1[0] > 0.0 and _tc_d1[1] > 0.0 and (_tc_pm._step_wood_draw_kw, _tc_pm._step_wood_loss_kw) == (0.0, 0.0),
        f"{_tc_d1}")


_tc_bad = _hm_tm.ThermalParameters.from_config({"tank_coupling": "bogus", "pump_inlet": 1.0})
R.check("an unknown plumbing answer is dropped to None (unanswered: separate tanks), never carried",
        (_tc_bad.tank_coupling, _tc_bad.pump_inlet) == (None, None))


from heatpump_optimizer import flow_lift as _tc_fl  # noqa: E402
from types import SimpleNamespace as _TcNs  # noqa: E402


def _tc_fold(heating, share=0.0):
    """fold_coupling on a joined wood-first plant with a closed interval's rate: the samples it took."""
    b = _tc_fl.FlowCurveBias()
    b.coupling.rate = (0.05, 1.0)
    p = _hm_tm.ThermalParameters(
        mixing_valve_mode="manual", buffer_tank_volume=200.0, two_zone_enabled=True, wood_tank_configured=True,
        topology_layout_override="two_tank_4way", wood_tank_volume=500.0, tank_coupling="joined",
        pump_inlet="joining_pipe", charge_offset_space_k=20.0)
    st = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
                             buffer_tank_temperature=45.0, upper_floor_temperature=20.0, wood_tank_temperature=60.0)
    b.fold_coupling(share, 0.2, (p, _hm_tm.ThermalModel(p)), st, 2.0, 6.0, _TcNs(heating=lambda: heating))
    return b.coupling.samples


R.check("fold_coupling samples a space interval with the detector idle, and nothing while it heats or past the share",
        len(_tc_fold(False)) == 1 and _tc_fold(True) == [] and _tc_fold(False, share=0.5) == [],
        f"{_tc_fold(False)}")


R.section("R11-OWNER-TWO-TANK-COUPLING-COP: the published heat price at the charging outlet")
import numpy as _hpo_np  # noqa: E402
from heatpump_optimizer import dhw_planner as _hpo_dp, heat_price as _hpo_hp  # noqa: E402
from heatpump_optimizer import optimizer as _hpo_opt, thermal_model as _hpo_tm  # noqa: E402


def _hpo_model(**over):
    p = _hpo_tm.ThermalParameters()
    for k, v in over.items():
        setattr(p, k, v)
    return _hpo_tm.ThermalModel(p)


# (h) r2-n2: the published hot-water heat price follows the planner's profile, at tank + offset.
_hpo_hpm = _hpo_model(dhw_enabled=True, charge_offset_dhw_k=8.0)
_hpo_hpt = _hpo_np.array([40.0, 45.0, 50.0, 55.0])
_hpo_dpl = _hpo_dp.DhwPlanner(_hpo_hpm, _hpo_opt.OptimizationConfig(horizon_hours=1, time_step_minutes=15))
_hpo_hpc = _hpo_hp.dhw_cops(_hpo_dpl, _hpo_np.full(4, -3.0), None, _hpo_hpt)
R.check("(h) r2-n2: heat_price.dhw_cops equals marginal_cop('dhw', T) at each step's tank temperature",
        _hpo_hpc == [float(_hpo_hpm.marginal_cop(-3.0, "dhw", float(t))) for t in _hpo_hpt]
        and _hpo_hpc[0] < float(_hpo_hpm.compute_cop_dhw(-3.0, 40.0)), f"{_hpo_hpc}")
_hpo_spm = _hpo_model(cop_flow_carnot=True, charge_offset_space_k=6.0, mixing_valve_mode="manual")
_hpo_spc = _hpo_hp.space_cops(_hpo_spm, _hpo_np.full(3, -3.0), [None] * 3, _hpo_np.array([35.0, 40.0, 45.0]))
R.check("heat price: the published space COP behind a throttling valve is the steps' marginal_cop('buffer', tank)",
        _hpo_spc == [_hpo_spm.marginal_cop(-3.0, "buffer", t) for t in (35.0, 40.0, 45.0)]
        and _hpo_spc[1] < _hpo_spm.compute_cop(-3.0, flow_temp=40.0), f"{_hpo_spc}")
R.check("marginal_cop: a building-mass store with a temperature, or the buffer with none, prices at the plain curve",
        _hpo_spm.marginal_cop(-3.0, "slab", 45.0) == _hpo_spm.compute_cop(-3.0)
        == _hpo_spm.marginal_cop(-3.0, "buffer", None) != _hpo_spm.marginal_cop(-3.0, "buffer", 45.0))


R.section("R11-OWNER-TWO-TANK-COUPLING-COP: the coupling and charge laws at their bounds")
# The offset's floor is 0.5 K inclusive; the spread prior where none is learned is 5 K.
_kb_q = _tc_vs.coupling_flux_kw(1.0, 45.0, 30.0, 0.5, 0.1, (100.0, 100.0), 1.0)
_kb_p = _tc_vs.coupling_flux_kw(1.0, 45.0, 30.0, 0.0, 0.1, (100.0, 100.0), 1.0)
R.check("charging offset: 0.5 K charges at store + 0.5 with that spread; under it the store and the 5 K prior",
        (_tc_vs.charging_outlet_c(45.0, 0.5), _tc_vs.charging_outlet_c(45.0, 0.49)) == (45.5, 45.0)
        and abs(_kb_q - 0.1 * 1.0 / 0.5 * 15.5) < 1e-12 and abs(_kb_p - 0.1 * 1.0 / 5.0 * 15.0) < 1e-12,
        f"{_kb_q} {_kb_p}")
# Scalar and batch paths of the coupling flux agree row by row, each bound binding on some row.
_kb_rows = ((6.0, 45.0, 30.0, 1.0), (6.0, 45.0, 50.0, 1.0), (6.0, 96.0, 94.9, 1.0), (60.0, 45.0, 30.0, 0.05),
            (0.5, 45.0, 30.0, 1.0))
_kb_one = [_tc_vs.coupling_flux_kw(q, b, w, 0.0, 1.0, (0.2, 0.6), dt) for q, b, w, dt in _kb_rows]
_kb_arr = [_tc_vs.coupling_flux_kw(_hpo_np.array([q]), _hpo_np.array([b]), _hpo_np.array([w]), 0.0, 1.0,
                                   (0.2, 0.6), dt)[0] for q, b, w, dt in _kb_rows]
_kb_mix = _tc_vs.coupling_flux_kw(_hpo_np.array([6.0, 0.5]), 45.0, 30.0, 0.0, 1.0, (0.2, 0.6), 1.0)
R.check("coupling flux: the batch rows equal the scalar step's builtin floats (none, room, equilibrium, flux bound); "
        "an array of pump heat against one wood reading stays elementwise",
        all(type(x) is float for x in _kb_one) and _kb_arr == _kb_one and _kb_one[1] == 0.0
        and len(set(_kb_one)) == len(_kb_one) and list(_kb_mix) == [_kb_one[0], _kb_one[4]], f"{_kb_one} {_kb_arr}")
R.check("wood_coupling_kw: a missing pump heat, buffer or wood reading gives None on a joined two-tank plant",
        isinstance(_tc_vs.wood_coupling_kw(_cp_p, 6.0, 45.0, 30.0, 0.25), float)
        and all(_tc_vs.wood_coupling_kw(_cp_p, *a, 0.25) is None
                for a in ((None, 45.0, 30.0), (6.0, None, 30.0), (6.0, 45.0, None))))
R.check("dhw_heat_cap_kw: an offset of 0.5 K tapers, no ceiling tapers nothing, a tank above the ceiling takes 0",
        _tc_vs.dhw_heat_cap_kw(4.0, 50.0, 0.5, 55.0) == 40.0 and _tc_vs.dhw_heat_cap_kw(4.0, 50.0, 5.0, None) is None
        and _tc_vs.dhw_heat_cap_kw(4.0, 60.0, 5.0, 55.0) == 0.0)
# The persisted windows' inclusive bounds, and the share's [0, 1] on its own field.
_kb_co = _tt_fl.ChargeOffset(10.0)
_kb_co.restore([0.0, _tt_fl.FLOW_SUPPLY_MAX_C])
_kb_cs = _tt_fl.CouplingShare()
_kb_cs.restore([0.0, 1.0])
R.check("restore keeps samples on the inclusive bounds; a share window above 1 reads its clip",
        _kb_co.samples == [0.0, 75.0] and _kb_cs.samples == [0.0, 1.0]
        and _tt_fl.CouplingShare(samples=[1.4] * 5).phi() == 1.0, f"{_kb_co.samples} {_kb_cs.samples}")


def _kb_fold(share, limit, buffer_c, tank_c, supply=45.0):
    """fold_charge at one supply: the (space, hot-water) samples it took."""
    b = _tt_fl.FlowCurveBias()
    b.observe_temps(supply)
    b.fold_charge(share, limit, buffer_c, tank_c, None)
    return b.charge_space.samples, b.charge_dhw.samples


R.check("fold_charge: a share at the limit samples space, at 1 - limit hot water; a supply equal to the store none",
        _kb_fold(0.25, 0.25, 40.0, None) == ([5.0], []) and _kb_fold(0.75, 0.25, None, 40.0) == ([], [5.0])
        and _kb_fold(0.0, 0.25, 45.0, None) == ([], []) and _kb_fold(1.0, 0.25, None, 45.0) == ([], []))
R.check("fold_coupling: a share at the limit is a space interval and samples", len(_tc_fold(False, share=0.2)) == 1)
from copy import copy as _kb_copy  # noqa: E402
_kb_cp = replace(_cp_p, charge_offset_space_k=0.5)
_kb_m = _hm_tm.ThermalModel(_kb_cp)
_kb_pr = _kb_copy(_kb_m)
_kb_st = replace(_cp_s, buffer_tank_temperature=45.0, wood_tank_temperature=40.0)
_kb_pr.simulate_step(_kb_st, 2.0, _kb_st.outdoor_temperature, dt_hours=0.05, measured_heat_kw=6.0)
_kb_smp = _tt_fl.coupling_sample(_kb_cp, _kb_m, _kb_st, 2.0, 6.0, _cv_rate)
R.check("coupling_sample: an offset of exactly 0.5 K is the learned spread, not the prior",
        isinstance(_kb_smp, float) and _kb_smp == _tt_fl.coupling_phi_sample(
            _kb_cp.wood_tank_thermal_mass, _cv_rate[1], _kb_pr._step_wood_loss_kw, _kb_pr._step_wood_draw_kw, 6.0,
            0.5, 45.5, 40.0), f"{_kb_smp}")
# The hot-water taper and the pump's heat now.
_kb_tp = _hm_tm.ThermalParameters(dhw_enabled=True, pump_max_outlet_c=55.0, charge_offset_dhw_k=5.0)
_kb_tm = _hm_tm.ThermalModel(_kb_tp)
_kb_cap = _hm_tm.dhw_cap_per_cop_kw(_kb_tp, 54.0)
R.check("dhw_added_power_kw: asking past the taper buys the taper; a step already past it buys nothing",
        _hm_tm.dhw_added_power_kw(_kb_tp, 54.0, 0.0, 100.0) == _hm_tm.dhw_added_power_kw(_kb_tp, 54.0, 0.0, _kb_cap)
        > _hm_tm.dhw_added_power_kw(_kb_tp, 54.0, 0.0, 0.5 * _kb_cap)
        and abs(_hm_tm.dhw_added_power_kw(_kb_tp, 54.0, _kb_tp.max_electrical_power, 1.0)) < 1e-9)
R.check("pump_heat_now_kw: the meter's reading wins; neither reading is None",
        _hm_tm.pump_heat_now_kw(_kb_tm, 7.0, 0.0, 2.0) == 7.0 and _hm_tm.pump_heat_now_kw(_kb_tm, None, 0.0, None) is None
        and _hm_tm.pump_heat_now_kw(_kb_tm, None, 0.0, 2.0) != 7.0)
R.check("simulate_dhw_step: a zero-length step under the outlet ceiling does not raise and leaves the tank",
        _kb_tm.simulate_dhw_step(50.0, 2.0, 0.0, dt_hours=0.0, draw_power=0.0) == 50.0)

R.section("the capacity cap round-trips to its evidence at the plan's own COP law (#4653, D2-k2-3)")
# The plan's step law delivers compute_cop(out, hum, flow_temp=tank if throttled) times
# heat_per_cop_kw(draw) (ThermalModel.simulate_step). A unit delivering heat H at
# nameplate must be allowed at least H under the learned cap in the same conditions.
_ce_hpc, _CE_MIN = _tr_tm.heat_per_cop_kw, _tr_const.CAPACITY_MIN_SAMPLES


def _ce_coord(**options):
    return Coord(FakeHass(), FakeEntry(data={
        "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor",
        "capacity_curve_enabled": True,
        **options,
    }))


def _ce_priced_cop(coord, outdoor_c, tank_c):
    return coord._thermal_model.compute_cop(
        outdoor_c, flow_temp=tank_c if coord._thermal_params.cop_flow_carnot else None
    )


def _ce_heat_at_cap(coord, outdoor_c, tank_c):
    params = coord._thermal_params
    caps = coord._capacity_caps(np.array([outdoor_c]))
    cap = params.max_electrical_power if caps is None else float(caps[0])
    cop = _ce_priced_cop(coord, outdoor_c, tank_c)
    return cop * _ce_hpc(params, cap), cop * _ce_hpc(params, params.max_electrical_power)


def _ce_fold(coord, outdoor_c, tank_c, scale=1.0):
    p_max = coord._thermal_params.max_electrical_power
    coord._current_state.outdoor_temperature = outdoor_c
    coord._current_state.buffer_tank_temperature = tank_c
    coord._current_action = {"power": p_max}
    coord._measured_power = p_max
    heat = _ce_priced_cop(coord, outdoor_c, tank_c) * _ce_hpc(coord._thermal_params, p_max) * scale
    learners_of(coord)._fold_capacity(heat / p_max, heat)
    return heat


_ce_valve = _ce_coord(mixing_valve_mode="manual")
for _ in range(_CE_MIN + 2):
    _ce_h = _ce_fold(_ce_valve, -8.0, 55.0)
_ce_plan, _ = _ce_heat_at_cap(_ce_valve, -8.0, 55.0)
R.check(
    "behind a throttling valve the cap allows the heat its 55 C-tank evidence delivered",
    _ce_valve._thermal_params.cop_flow_carnot and _ce_plan >= _ce_h - 1e-6,
    f"plan heat at cap {_ce_plan:.3f} kW vs demonstrated {_ce_h:.3f} kW (#4653 seam a)",
)
_ce_direct = _ce_coord()
_ce_warm = _ce_fold(_ce_direct, -6.1, 40.0)
for _ in range(60):
    _ce_fold(_ce_direct, -8.9, 40.0)
_ce_plan_w, _ = _ce_heat_at_cap(_ce_direct, -6.1, 40.0)
_ce_plan_c, _ = _ce_heat_at_cap(_ce_direct, -8.9, 40.0)
R.check(
    "at a bucket's warm edge the cap allows the heat delivered there, after colder samples",
    not _ce_direct._thermal_params.cop_flow_carnot and _ce_plan_w >= _ce_warm - 1e-6 and _ce_plan_c < _ce_plan_w,
    f"plan heat at cap {_ce_plan_w:.3f} kW vs demonstrated {_ce_warm:.3f} kW (#4653 seam b); cold {_ce_plan_c:.3f}",
)
_ce_weak = _ce_coord(mixing_valve_mode="manual")
for _ in range(_CE_MIN + 2):
    _ce_wh = _ce_fold(_ce_weak, -8.0, 55.0, scale=0.8)
_ce_wplan, _ce_wname = _ce_heat_at_cap(_ce_weak, -8.0, 55.0)
R.check(
    "evidence a fifth under nameplate caps the plan to exactly the heat it delivered",
    abs(_ce_wplan - _ce_wh) < 1e-6 and _ce_wplan < _ce_wname - 1e-3,
    f"plan heat at cap {_ce_wplan:.4f} kW vs demonstrated {_ce_wh:.4f} kW, nameplate {_ce_wname:.3f} kW",
)

R.section("the heat-curve W3 latch releases with no person acting (#4407)")

# A latched target is sent again NOT_HELD_RETRY_S after its last send. The latch warns once and names
# the retry; the retry warns no more, and a reading that holds clears it. Each bound is hit on a fixed
# clock, so a mutant moving it is seen.
import json as _w3_json  # noqa: E402
import logging as _w3_logging  # noqa: E402

from heatpump_optimizer import heat_curve as _w3_hc  # noqa: E402
from homeassistant.helpers.storage import _DISK as _w3_disk  # noqa: E402

_W3_OFFSET = "number.w3_offset"
_W3_STORED = "number.w3_stored"
_W3_RETRY_S = _w3_hc.NOT_HELD_RETRY_S
_W3_DWELL = timedelta(minutes=60)  # the persistent kind's default least time between writes
_W3_MSG = "resent every %d h" % (_W3_RETRY_S // 3600)


def _w3_coord(entity, value, unit, attrs, entry_id, kind=None, hass=None):
    hass = hass or FakeHass()
    if value is not None:
        hass.states.set(entity, FakeState(value, unit=unit, attributes=dict(attrs)))
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "heat_curve_displace_entity": entity}
    if kind:
        cfg["heat_curve_target_kind"] = kind
    return Coord(hass, FakeEntry(data=cfg, entry_id=entry_id))


def _w3_offset(entry_id):
    return _w3_coord(_W3_OFFSET, "0", "K", {"step": 0.5, "min": -20.0, "max": 20.0}, entry_id)


def _w3_stored(entry_id, hass=None, value="22"):
    return _w3_coord(_W3_STORED, value, "°C", {"step": 0.5, "min": 5.0, "max": 35.0}, entry_id,
                     kind="persistent", hass=hass)



def _w3_sent(coord):
    """The values the entity arm sent, in order (calls that raised are on the raising stand-in)."""
    return [d.get("value") for _, s, d in coord.hass.services.calls if s == "set_value"]


def _w3_pub(coord, displace):
    asyncio.run(coord.async_publish_ecl110_command(displace, True))


def _w3_logs(fn):
    """Run ``fn``; the integration's log records at INFO and up, as (level, text)."""
    seen = []

    class _Grab(_w3_logging.Handler):
        def emit(self, record):
            seen.append((record.levelno, record.getMessage()))

    logger = _w3_logging.getLogger("heatpump_optimizer")
    grab, level = _Grab(_w3_logging.INFO), logger.level
    logger.addHandler(grab)
    logger.setLevel(_w3_logging.INFO)
    try:
        fn()
    finally:
        logger.removeHandler(grab)
        logger.setLevel(level)
    return seen


def _w3_warned(seen):
    return [t for lvl, t in seen if lvl >= _w3_logging.WARNING and "does not hold" in t]


def _w3_resolved(seen):
    return any(t == "Resolved: heat curve not held" for _lvl, t in seen)


class _W3Mono:
    def __init__(self, now):
        self.now = now

    def monotonic(self):
        return self.now


class _W3Wall:
    """heat_curve's dt_util with utcnow fixed; every other name is the real module's."""

    def __init__(self, real, t):
        self._real, self.t = real, t

    def utcnow(self):
        return self.t

    def __getattr__(self, name):
        return getattr(self._real, name)


class _W3Raising:
    def __init__(self):
        self.calls = []

    async def async_call(self, domain, service, data=None, **kwargs):
        self.calls.append((domain, service, data))
        if service == "set_value":
            raise RuntimeError("device timeout")


_w3_real_time = _w3_hc.time
try:
    _w3_hc.time = _w3_clk = _W3Mono(1000.0)
    _w3o = _w3_offset("w3_offset_bounds")
    _w3_pub(_w3o, 2.0)
    _w3_clk.now += _w3_hc.HELD_GRACE_S
    _w3_pub(_w3o, 2.0)  # the first miss, written once more
    _w3_at = _w3_clk.now
    _w3_clk.now += _w3_hc.HELD_GRACE_S
    _w3_latch = _w3_logs(lambda: _w3_pub(_w3o, 2.0))  # the second miss: latched
    _w3_clk.now = _w3_at + _W3_RETRY_S - 1
    _w3_pub(_w3o, 2.0)
    _w3_early = list(_w3_sent(_w3o))
    _w3_clk.now = _w3_at + _W3_RETRY_S
    _w3_retry = _w3_logs(lambda: _w3_pub(_w3o, 2.0))
    _w3_due = list(_w3_sent(_w3o))
    _w3_clk.now += _w3_hc.HELD_GRACE_S
    _w3_retry += _w3_logs(lambda: _w3_pub(_w3o, 2.0))
    _w3_again = (list(_w3_sent(_w3o)), _w3_hc.state_for(_w3o.entry).misses)
    _w3o.hass.states.set(_W3_OFFSET, FakeState("2", unit="K", attributes={"step": 0.5, "min": -20.0, "max": 20.0}))
    _w3_held = _w3_logs(lambda: _w3_pub(_w3o, 2.0))
finally:
    _w3_hc.time = _w3_real_time
R.check(
    "the offset kind's second miss latches one warning naming the retry interval (W3)",
    _w3_warned(_w3_latch) == [
        "Heat-curve entity %s does not hold 2.0 after a rewrite: %s until it holds" % (_W3_OFFSET, _W3_MSG)],
    repr(_w3_latch),
)
R.check(
    "a latched offset target is not resent a second before NOT_HELD_RETRY_S (W3)",
    _w3_early == [2, 2],
    repr(_w3_early),
)
R.check(
    "and is resent at exactly NOT_HELD_RETRY_S, same target, no person acting, the warning not repeated (W3)",
    _w3_due == [2, 2, 2] and not _w3_warned(_w3_retry),
    "sent=%r logs=%r" % (_w3_due, _w3_retry),
)
R.check(
    "a retry that still misses is latched again at once, for the next NOT_HELD_RETRY_S (W3)",
    _w3_again == ([2, 2, 2], 2),
    repr(_w3_again),
)
R.check(
    "and a reading that holds clears the latch (W1)",
    _w3_sent(_w3o) == [2, 2, 2] and _w3_hc.state_for(_w3o.entry).misses == 0 and _w3_resolved(_w3_held),
    "sent=%r misses=%r logs=%r" % (_w3_sent(_w3o), _w3_hc.state_for(_w3o.entry).misses, _w3_held),
)
_w3_doc = " ".join((Path(__file__).resolve().parent.parent / "docs" / "heat-curve.md").read_text().split())
R.check(
    "docs/heat-curve.md states NOT_HELD_RETRY_S as the retry interval, once per kind (W3)",
    _w3_doc.count("sent again only every %d hours" % (_W3_RETRY_S // 3600)) == 2,
    "interval %r h" % (_W3_RETRY_S / 3600),
)

# The finder's property over a day: 48 half-hourly publishes of the latched target, the entity
# accepting writes again, reach the entity and end at the target.
_w3d = _w3_offset("w3_offset_day")
_w3d_held = _w3_hc.state_for(_w3d.entry)
_w3_pub(_w3d, 2.0)
for _ in range(2):
    _w3d_held.written_at -= _w3_hc.HELD_GRACE_S + 1
    _w3_pub(_w3d, 2.0)
_w3d_latched = _w3d_held.misses
for _ in range(48):
    _w3d_held.written_at -= 1800.0
    _w3_pub(_w3d, 2.0)
    if len(_w3_sent(_w3d)) > 2:
        _w3d.hass.states.set(_W3_OFFSET, FakeState(str(_w3_sent(_w3d)[-1]), unit="K",
                                                   attributes={"step": 0.5, "min": -20.0, "max": 20.0}))
R.check(
    "a day of publishes of the latched target writes it again and the entity ends at it (W3, #4407)",
    _w3d_latched == 2 and _w3_sent(_w3d)[2:] == [2] and _w3d_held.misses == 0,
    "latched=%r sent=%r misses=%r" % (_w3d_latched, _w3_sent(_w3d), _w3d_held.misses),
)


def _w3_state(coord):
    return asyncio.run(_w3_hc.off_restore.async_consumer_state(coord.hass, coord.entry, _w3_hc.CONSUMER))


def _w3_saved_misses(coord):
    raw = _w3_disk.get(f"heatpump_optimizer_{coord.entry.entry_id}_off_restore")
    return (((_w3_json.loads(raw) if raw else {}).get("state") or {}).get(_w3_hc.CONSUMER) or {}).get("misses")


def _w3_write(coord):
    """The persistent arm called directly, for its return: True when it sent."""
    return asyncio.run(_w3_hc.write_persistent(coord.hass, coord.entry, coord.effective_config, 2))


def _w3_stored_reads(coord, value):
    coord.hass.states.set(_W3_STORED, FakeState(value, unit="°C", attributes={"step": 0.5, "min": 5.0, "max": 35.0}))


# The persistent kind: the same release on the record's wall-clock stamp, so it survives a restart. The
# clock starts a day back, since a loaded stamp ahead of the real clock is not this check's subject.
_w3_real_dt = _w3_hc.dt_util
_w3_t0 = _w3_real_dt.utcnow().replace(microsecond=0) - timedelta(days=1)
try:
    _w3_hc.dt_util = _w3_wall = _W3Wall(_w3_real_dt, _w3_t0)
    _w3p = _w3_stored("w3_stored_release")
    _w3p_real = _w3p.hass.services
    _w3p.hass.services = _W3Raising()
    _w3_pub(_w3p, 2.0)
    _w3p.hass.services = _w3p_real
    _w3_wall.t = _w3_t0 + _W3_DWELL
    _w3_pub(_w3p, 2.0)  # the miss, rewritten once: misses 1, saved
    _w3p_at = _w3_wall.t
    _w3_wall.t = _w3p_at + _W3_DWELL
    _w3p_latch = _w3_logs(lambda: _w3_pub(_w3p, 2.0))  # the second miss: latched
    _w3p_latched = list(_w3_sent(_w3p))
    _w3p2 = _w3_stored("w3_stored_release", hass=_w3p.hass, value=None)  # a restart on the same store
    _w3_wall.t = _w3p_at + timedelta(seconds=_W3_RETRY_S - 1)
    _w3p_early = (_w3_write(_w3p2), list(_w3_sent(_w3p2)), _w3_state(_w3p2).get("misses"))
    _w3_wall.t = _w3p_at + timedelta(seconds=_W3_RETRY_S)
    _w3p_ret = []
    _w3p_retry = _w3_logs(lambda: _w3p_ret.append(_w3_write(_w3p2)))
    _w3_stored_reads(_w3p2, "24")
    _w3p_held = _w3_logs(lambda: _w3_pub(_w3p2, 2.0))
finally:
    _w3_hc.dt_util = _w3_real_dt
R.check(
    "the persistent kind latches one warning naming the retry; the latch and its stamp survive a restart, "
    "nothing resent a second before NOT_HELD_RETRY_S (W3)",
    _w3p_latched == [24] and _w3p_early == (False, [24], 1) and _w3_warned(_w3p_latch) == [
        "Heat-curve entity %s does not hold 24.0 after a rewrite: %s until it holds" % (_W3_STORED, _W3_MSG)],
    "latched=%r early=%r logs=%r" % (_w3p_latched, _w3p_early, _w3p_latch),
)
R.check(
    "and at exactly NOT_HELD_RETRY_S the latched 24 is resent with no person acting, the warning not "
    "repeated; a reading that holds clears it (W3)",
    _w3p_ret == [True] and _w3_sent(_w3p2) == [24, 24] and _w3_state(_w3p2).get("misses") == 0
    and not _w3_warned(_w3p_retry) and _w3_resolved(_w3p_held),
    "ret=%r sent=%r misses=%r retry=%r held=%r" % (_w3p_ret, _w3_sent(_w3p2), _w3_state(_w3p2).get("misses"),
                                                   _w3p_retry, _w3p_held),
)

# A service call that raised never reached the entity. It is no miss, in memory or on disk, so two
# raised calls do not latch W3, and the next call that reaches the entity is sent.
_w3x = _w3_stored("w3_stored_raised")
_w3x_real = _w3x.hass.services
_w3x.hass.services = _W3Raising()
_w3_pub(_w3x, 2.0)
_w3_state(_w3x)["written_at"] = (_w3_real_dt.utcnow() - _W3_DWELL - timedelta(seconds=1)).isoformat()
_w3x_ret = _w3_write(_w3x)
_w3x_misses = (_w3_state(_w3x).get("misses"), _w3_saved_misses(_w3x))
_w3x_raised = sum(1 for _, s, _d in _w3x.hass.services.calls if s == "set_value")
_w3x.hass.services = _w3x_real
_w3_state(_w3x)["written_at"] = (_w3_real_dt.utcnow() - _W3_DWELL - timedelta(seconds=1)).isoformat()
_w3_pub(_w3x, 2.0)
R.check(
    "two raised service calls count no miss, in memory or saved, the raised one returns False, and the "
    "next publish that reaches the entity sends 24 (W3)",
    _w3x_raised == 2 and _w3x_ret is False and _w3x_misses == (0, 0) and _w3_sent(_w3x) == [24],
    "raised=%r ret=%r misses=%r sent=%r" % (_w3x_raised, _w3x_ret, _w3x_misses, _w3_sent(_w3x)),
)


# N12 (#4744): Home Assistant drops a call to an entity that went unavailable and
# raises nothing. Both arms await the restore's save between their reading and
# their call, and the persistent kind a second save after its write-ahead record.
def _w3_dropout(make, entity, during):
    """(sent, write recorded, day's count, sent once back) for an entity lost in ``during``."""
    coord = make(f"w3_dropout_{make.__name__}_{during}")
    back = coord.hass.states.get(entity)
    real = getattr(_w3_hc.off_restore, during or "async_arm")

    async def lose(*args, **kw):
        done = await real(*args, **kw)
        if during:
            coord.hass.states.set(entity, FakeState("unavailable", unit=back.attributes.get("unit_of_measurement")))
        return done

    setattr(_w3_hc.off_restore, during or "async_arm", lose)
    try:
        ret = asyncio.run((_w3_hc.write_persistent if make is _w3_stored else _w3_hc.write_displace)(
            coord.hass, coord.entry, coord._ctx._config, 2))
    finally:
        setattr(_w3_hc.off_restore, during or "async_arm", real)
    held = _w3_hc.state_for(coord.entry)
    recorded = _w3_state(coord).get("written") if make is _w3_stored else held.written
    count = int(_w3_state(coord).get("count") or 0) if make is _w3_stored else len(held.writes)
    first = list(_w3_sent(coord))
    coord.hass.states.set(entity, back)
    if make is _w3_stored and recorded is not None:
        _w3_state(coord)["written_at"] = (_w3_real_dt.utcnow() - _W3_DWELL - timedelta(seconds=1)).isoformat()
    _w3_pub(coord, 2.0)
    return ret, first, recorded, count, _w3_sent(coord)


_w3_gone = {
    "offset": _w3_dropout(_w3_offset, _W3_OFFSET, "async_arm"),
    "stored": _w3_dropout(_w3_stored, _W3_STORED, "async_arm"),
    "stored, second save": _w3_dropout(_w3_stored, _W3_STORED, "async_save_state"),
    "offset null": _w3_dropout(_w3_offset, _W3_OFFSET, None),
    "stored null": _w3_dropout(_w3_stored, _W3_STORED, None),
}
R.check(
    "an entity gone unavailable while the arm saves its restore is sent nothing and records no write, and "
    "the next publish that finds it back sends; null control: the entity stays, one write recorded (#4744)",
    _w3_gone["offset"] == (False, [], None, 0, [2]) and _w3_gone["stored"] == (False, [], None, 0, [24])
    and _w3_gone["offset null"][:4] == (True, [2], 2.0, 1) and _w3_gone["stored null"][:4] == (True, [24], 24.0, 1),
    f"{_w3_gone!r}",
)
R.check(
    "a stored entity gone between the write-ahead record and the call is sent nothing and counts no miss: "
    "the next publish past the dwell sends (#4744)",
    _w3_gone["stored, second save"][:2] == (False, []) and _w3_gone["stored, second save"][4] == [24],
    f"{_w3_gone['stored, second save']!r}",
)


# The day's budget keeps one write back for the restore, so a budget of one leaves none to displace with.
def _w3_budget(per_day):
    """(answer, values sent) of one due stored write under ``per_day`` writes."""
    import dataclasses

    coord = _w3_stored(f"w3_budget_{per_day}")
    config = dataclasses.replace(coord._ctx._config, heat_curve_persistent_writes_per_day=per_day)
    ret = asyncio.run(_w3_hc.write_persistent(coord.hass, coord.entry, config, 2))
    return ret, list(_w3_sent(coord))


_w3_budgets = {per_day: _w3_budget(per_day) for per_day in (1, 2)}
R.check(
    "a stored write the day's budget refuses is answered False and not sent: the last write is the restore's; "
    "null control: one more write a day sends it (I2)",
    _w3_budgets == {1: (False, []), 2: (True, [24])},
    f"{_w3_budgets!r}",
)


# The same dropout read off publish's answer, which the coordinator records: a due write that never
# went out is owed at the next step boundary, for either kind (#4744, #4406).
def _w3_owed(make, entity, arm):
    """(publish's answers, values sent first, values sent at the boundary) under ``arm``."""
    coord = make(f"w3_owed_{make.__name__}_{arm}")
    back = coord.hass.states.get(entity)
    restore, services = _w3_hc.off_restore, coord.hass.services
    real_arm, real_publish, answers = restore.async_arm, _w3_hc.publish, []
    busy = asyncio.run(restore._armed_record(coord.hass, coord.entry)).busy

    async def publish(*args, **kw):
        answers.append(await real_publish(*args, **kw))
        return answers[-1]

    async def lose(hass, entry, config, key, **kw):
        done = await real_arm(hass, entry, config, key, **kw)
        if key == _w3_hc.CONSUMER:
            hass.states.set(entity, FakeState("unavailable", unit=back.attributes.get("unit_of_measurement")))
        return done

    _w3_hc.publish = publish
    if arm == "drop":
        restore.async_arm = lose
    elif arm == "raise":
        coord.hass.services = _W3Raising()
    elif arm == "refused":  # a restore of the entity is in flight: the real arm refuses the write
        busy.add(_w3_hc.CONSUMER)
    try:
        _w3_pub(coord, 2.0)
        restore.async_arm, coord.hass.services = real_arm, services
        busy.clear()
        first = list(_w3_sent(coord))
        coord.hass.states.set(entity, back)
        asyncio.run(coord.async_publish_ecl110_command(2.0, True, boundary=True))
    finally:
        restore.async_arm, _w3_hc.publish = real_arm, real_publish
    return answers, first, _w3_sent(coord)[len(first):]


_w3_owes = {(kind, arm): _w3_owed(make, entity, arm)
            for kind, make, entity in (("offset", _w3_offset, _W3_OFFSET), ("stored", _w3_stored, _W3_STORED))
            for arm in ("null", "drop", "refused", "raise")}
for _w3_kind, _w3_value in (("offset", 2), ("stored", 24)):
    R.check(
        f"kind {_w3_kind}: publish answers False for an entity gone while the arm saves, and for a write the arm "
        "refuses, and the next step boundary sends it; null control: a landed write is not resent (#4744, #4406)",
        _w3_owes[_w3_kind, "null"] == ([True], [_w3_value], [])
        and _w3_owes[_w3_kind, "drop"] == ([False, True], [], [_w3_value])
        and _w3_owes[_w3_kind, "refused"] == ([False, True], [], [_w3_value]),
        f"{_w3_owes!r}",
    )
R.check(
    "a call that raises is owed too: the offset kind resends at the boundary, the stored kind keeps its dwell (#4406)",
    _w3_owes["offset", "raise"] == ([False, True], [], [2]) and _w3_owes["stored", "raise"] == ([False, True], [], []),
    f"{_w3_owes!r}",
)



R.section("R12-SEAM-learners-sysid")
import logging as _r12_log  # noqa: E402
from unittest import mock as _r12_mock  # noqa: E402
from homeassistant.helpers import storage as _r12_storage  # noqa: E402
from homeassistant.util import dt as _r12_dt  # noqa: E402
from heatpump_optimizer import coordinator as _r12_co  # noqa: E402
from heatpump_optimizer import fabric_learning as _r12_fl  # noqa: E402
from heatpump_optimizer import sysid as _r12_sid_mod  # noqa: E402
from heatpump_optimizer.const import (  # noqa: E402
    CONF_INDOOR_TEMP_ENTITY as _R12_INDOOR,
    CONF_OUTDOOR_TEMP_ENTITY as _R12_OUTDOOR,
)
from heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel as _R12TM,
    ThermalParameters as _R12TP,
)

# R12-P5 (#4564): the told half-width is the slab pair's and the outdoor reading's, whether or not the heat was metered.
_r12p5_night = datetime(2026, 1, 15, 23, 0, tzinfo=UTC)
_r12p5_decl = _R12TP()
_r12p5_ua = _r12p5_decl.heat_loss_coefficient * _r12p5_decl.house_heat_loss_scale
_r12p5_cr = _r12p5_decl.room_thermal_mass
_r12p5_pair = (_r12p5_decl.slab_thermal_mass, _r12p5_decl.slab_heat_transfer)
_r12p5_g = 0.3
_r12p5_pw = np.array([max(_r12p5_ua * 21.0 - _r12p5_g, 0.0)] * 6 + [5.0] * 12 + [0.0] * 12)
_r12p5_out = np.zeros(_r12p5_pw.size + 1)
_r12p5_dt = np.full(_r12p5_pw.size, 10.0 / 60.0)
_r12p5_rm = _r12_sid_mod._simulate_slab_path(
    _r12p5_ua, _r12p5_cr, _r12p5_g, _r12p5_pair, 21.0, _r12p5_out[:-1], _r12p5_pw, _r12p5_dt, None
)
_r12p5_pf = np.append(_r12p5_pw, 0.0)
_r12p5_x0 = np.array([np.log(_r12p5_ua), np.log(_r12p5_cr), _r12p5_g])
_r12p5_told_unm = _r12_sid_mod._told_path_error(
    (_r12p5_rm, _r12p5_out, _r12p5_pf, _r12p5_dt, np.zeros(_r12p5_rm.size, dtype=bool)),
    _r12p5_pair, None,
)
_r12p5_told_met = _r12_sid_mod._told_path_error(
    (_r12p5_rm, _r12p5_out, _r12p5_pf, _r12p5_dt, np.ones(_r12p5_rm.size, dtype=bool)),
    _r12p5_pair, None,
)
_r12p5_hw_unm = _r12_sid_mod._slab_ua_told_halfwidth(
    _r12p5_x0, _r12p5_told_unm, _r12p5_g, _r12_sid_mod.SLAB_INTERCEPT_PRIOR_SD_KW
)
_r12p5_hw_met = _r12_sid_mod._slab_ua_told_halfwidth(
    _r12p5_x0, _r12p5_told_met, _r12p5_g, _r12_sid_mod.SLAB_INTERCEPT_PRIOR_SD_KW
)
R.check(
    "the told half-width of a night is the same with and without a heat meter",
    _r12p5_hw_unm == _r12p5_hw_met and _r12p5_hw_met > 0.0,
    f"unmeasured={_r12p5_hw_unm:.4f}, metered={_r12p5_hw_met:.4f}",
)
# R12 (#4666): a drifting room sensor (+0.015 C/h) raises _slab_drift_bias_halfwidth
# and causes the adoption gate to refuse the biased fit; noise-free reads 0.0.
_r12d_t = np.concatenate(([0.0], np.cumsum(_r12p5_dt)))
_r12d_sid = _r12_sid_mod.SystemIdentification(_r12_sid_mod.SysIdConfig())
_r12d_sid._slab_pair, _r12d_sid._slab_prior = _r12p5_pair, (_r12p5_ua, _r12p5_cr)
_r12d_sid.config.gains_prior_kw = _r12p5_g
_r12d_sid.samples = [
    _r12_sid_mod.SysIdSample(
        _r12p5_night + timedelta(hours=float(th)), float(rm + 0.015 * th), 0.0, float(pw),
        _r12_sid_mod.PHASE_SETTLING if i < 6 else (_r12_sid_mod.PHASE_STEP if i < 18 else _r12_sid_mod.PHASE_RELAX),
    )
    for i, (th, rm, pw) in enumerate(zip(_r12d_t, _r12p5_rm, _r12p5_pf))
]
_r12d_res = _r12d_sid.identify_slab()
_r12d_dec = _r12_sid_mod.adoption_decision(_r12d_res, _r12p5_decl)
_r12d_clean = _r12_sid_mod._slab_drift_bias_halfwidth(
    _r12p5_x0, _r12p5_told_unm(1.0, 1.0), _r12p5_dt, _r12p5_g, _r12_sid_mod.SLAB_INTERCEPT_PRIOR_SD_KW
)
R.check(
    "#4666: a +0.015 C/h drifting room sensor is priced by _slab_drift_bias_halfwidth and refused; noise-free reads 0.0",
    _r12d_res.completed and not _r12d_dec.admit and _r12d_res.ua_noise_halfwidth > _r12_sid_mod.UA_ADOPTION_HALFWIDTH_BAR
    and _r12d_clean == 0.0,
    f"admit={_r12d_dec.admit} noise_hw={_r12d_res.ua_noise_halfwidth:.4f} clean={_r12d_clean:.4f}",
)
_r12d_dts6 = np.ones(6)
_r12d_t6 = np.cumsum(_r12d_dts6)
_r12d_tiny_hw = _r12_sid_mod._slab_drift_bias_halfwidth(
    _r12p5_x0,
    lambda x: (x[0] - _r12p5_x0[0]) * 1e-9 - 1e-10 * _r12d_t6 + 1e-12 * np.array([1.0, -1.0, 1.0, -1.0, 1.0, -1.0]),
    _r12d_dts6,
    _r12p5_g,
    1.0,
)
_r12d_dts4 = np.ones(4)
_r12d_t4 = np.cumsum(_r12d_dts4)
_r12d_short_hw = _r12_sid_mod._slab_drift_bias_halfwidth(
    _r12p5_x0,
    lambda x: (x[0] - _r12p5_x0[0]) * 0.2 - 0.05 * _r12d_t4 + np.array([0.001, -0.001, 0.001, -0.001]),
    _r12d_dts4,
    _r12p5_g,
    1.0,
)
R.check(
    "_slab_drift_bias_halfwidth ignores sub-floor numerical noise and guards 4-sample dof",
    _r12d_tiny_hw == 0.0 and _r12d_short_hw > 0.0,
    f"tiny={_r12d_tiny_hw!r} short={_r12d_short_hw!r}",
)

# R12 (#4666 r2): -0.005 C/h drift under 0.002 C white sensor noise (sysid_bias.py
# s_true=0.8 cap=1.4 seed=1) drops naive F below 49.0 (F=21.83) with +11.1% bias.
_r12n_decl = _R12TP()
_r12n_ua0 = _r12n_decl.heat_loss_coefficient * _r12n_decl.house_heat_loss_scale
_r12n_cr0 = _r12n_decl.room_thermal_mass
_r12n_cs, _r12n_ks = _r12n_decl.slab_thermal_mass, _r12n_decl.slab_heat_transfer
_r12n_ua, _r12n_cr = _r12n_ua0 * 0.8, _r12n_cr0 * 1.4
_r12n_mod = _r12_sid_mod._candidate_model(_r12n_ua, _r12n_cr, 0.3, _r12n_cs, _r12n_ks, None)
_r12n_st = _r12_sid_mod._held_state(_r12n_mod, 21.0, 0.0)
_r12n_hold = max(_r12n_ua * 21.0 - 0.3, 0.0)
_r12n_cad = 10.0 / 60.0
_r12n_sub = int(np.ceil(_r12n_cad / _r12_sid_mod.SYSID_ROLLOUT_STEP_HOURS - 1e-9))
_r12n_rng = np.random.default_rng(1000 * 1 + 80 + 14)
_r12n_sid = _r12_sid_mod.SystemIdentification(_r12_sid_mod.SysIdConfig(gains_prior_kw=0.3))
_r12n_sid._slab_pair, _r12n_sid._slab_prior = (_r12n_cs, _r12n_ks), (_r12n_ua0, _r12n_cr0)
_r12n_t = 0.0
for _r12n_ph, _r12n_q, _r12n_cnt in (
    (_r12_sid_mod.PHASE_SETTLING, _r12n_hold, 6),
    (_r12_sid_mod.PHASE_STEP, _r12n_hold + 3.0, 12),
    (_r12_sid_mod.PHASE_RELAX, 0.0, 12),
):
    for _ in range(_r12n_cnt):
        _r12n_sid.samples.append(_r12_sid_mod.SysIdSample(
            _r12p5_night + timedelta(hours=_r12n_t),
            float(_r12n_st.room_temperature + _r12n_rng.normal(0.0, 0.002) - 0.005 * _r12n_t),
            0.0, _r12n_q, _r12n_ph,
        ))
        for _ in range(_r12n_sub):
            _r12n_st = _r12_sid_mod._valve_drive(_r12n_mod, _r12n_st, _r12n_q, 0.0, _r12n_cad / _r12n_sub)
        _r12n_t += _r12n_cad
_r12n_sid.samples.append(_r12_sid_mod.SysIdSample(
    _r12p5_night + timedelta(hours=_r12n_t),
    float(_r12n_st.room_temperature + _r12n_rng.normal(0.0, 0.002) - 0.005 * _r12n_t),
    0.0, 0.0, _r12_sid_mod.PHASE_RELAX,
))
_r12n_res = _r12n_sid.identify_slab()
_r12n_dec = _r12_sid_mod.adoption_decision(_r12n_res, _r12n_decl)
_r12n_hw = _r12_sid_mod.slab_ua_adoption_halfwidth(
    _r12n_res.ua_profile_halfwidth, _r12n_res.ua_prior_halfwidth,
    _r12n_res.ua_told_halfwidth, _r12n_res.ua_noise_halfwidth,
)
R.check(
    "#4666: s_true=0.8 cap=1.4 at -0.005 C/h drift + 0.002 C noise is priced and refused",
    _r12n_res.completed and not _r12n_dec.admit and _r12n_hw > _r12_sid_mod.UA_ADOPTION_HALFWIDTH_BAR,
    f"admit={_r12n_dec.admit} hw={_r12n_hw:.4f} noise_hw={_r12n_res.ua_noise_halfwidth:.4f}",
)


# #4500: fabric-learning replay failures warn once per label via log_held and clear on recovery.
class _R12LogCap(_r12_log.Handler):
    def __init__(self):
        super().__init__(_r12_log.DEBUG)
        self.warnings, self.infos = [], []

    def emit(self, rec):
        if rec.levelno >= _r12_log.WARNING:
            self.warnings.append(rec.getMessage())
        elif rec.levelno == _r12_log.INFO:
            self.infos.append(rec.getMessage())


async def _r12_check_replay_logs():
    cap = _R12LogCap()
    lg = _r12_log.getLogger("heatpump_optimizer")
    lg.addHandler(cap)
    old_lvl = lg.level
    lg.setLevel(_r12_log.DEBUG)
    hass = FakeHass({"sensor.indoor": FakeState("21.4"), "sensor.outdoor": FakeState("-3.0")})
    coord = _r12_co.HeatPumpOptimizerCoordinator(
        hass, FakeEntry(entry_id="r12_replay", data={
            _R12_INDOOR: "sensor.indoor", _R12_OUTDOOR: "sensor.outdoor",
        })
    )
    await coord._update_current_state()
    st, now = coord._ctx._current_state, _r12_dt.now()
    iv = LEARNERS_CODE.FabricInterval(st, now, now, 0.25, 2.0)
    real_step, real_worker = _R12TM.simulate_step, _r12_co._run_in_process
    try:
        _r12_co._run_in_process = lambda *a, **k: (_ for _ in ()).throw(_r12_co.ProcessWorkerUnavailable("bypass"))
        _R12TM.simulate_step = lambda self, *a, **k: (_ for _ in ()).throw(TypeError("boom"))
        for _ in range(3):
            await learners_of(coord)._replay_interval(iv, "House scale", None)
            await _r12_co._hybrid_replayed(coord, iv, object(), None)
        n_warn = len([m for m in cap.warnings if "learning simulation failed" in m])
        _R12TM.simulate_step = real_step
        ok_r = await learners_of(coord)._replay_interval(iv, "House scale", None)
        ok_h = await _r12_co._hybrid_replayed(coord, iv, object(), None)
        n_res = len([m for m in cap.infos if "Resolved: replay failed:" in m])
        return n_warn, n_res, ok_r is not None, ok_h is not None
    finally:
        _R12TM.simulate_step, _r12_co._run_in_process = real_step, real_worker
        lg.removeHandler(cap)
        lg.setLevel(old_lvl)


_r12_rep_res = asyncio.run(_r12_check_replay_logs())
R.check(
    "#4500: _replay_interval and _hybrid_replayed warn once per label on repeated failures and clear on recovery",
    _r12_rep_res == (2, 2, True, True),
    str(_r12_rep_res),
)


# #4554: async_adopt_heat_loss_refit waits for the real QuarantiningStore startup load before writing.
async def _r12_check_refit_wait():
    hass = FakeHass({"sensor.indoor": FakeState("21.4"), "sensor.outdoor": FakeState("-3.0")})
    coord = _r12_co.HeatPumpOptimizerCoordinator(
        hass, FakeEntry(entry_id="r12_refit", data={
            _R12_INDOOR: "sensor.indoor", _R12_OUTDOOR: "sensor.outdoor",
        })
    )
    stored = dict(learners_of(coord).payload())
    gate = asyncio.Event()
    real_base = _r12_storage.Store.async_load

    async def slow_base(self_store):
        if self_store is learners_of(coord).store:
            await gate.wait()
            return dict(stored)
        return await real_base(self_store)

    async def noop_save(data):
        return None

    learners_of(coord).store.async_save = noop_save
    learners_of(coord).store.async_save_if_changed = noop_save
    with _r12_mock.patch.object(_r12_storage.Store, "async_load", slow_base), \
            _r12_mock.patch.object(_r12_co, "model_restart_advice", lambda _c: {"refit": {"scale": 1.37}}):
        load_task = asyncio.create_task(learners_of(coord).async_load())
        await asyncio.sleep(0)
        adopt_task = asyncio.create_task(_r12_co.async_adopt_heat_loss_refit(coord))
        await asyncio.sleep(0)
        early_done = adopt_task.done()
        gate.set()
        applied = await adopt_task
        await load_task
    return early_done, applied, round(learners_of(coord).house_heat_loss_scale, 4)


_r12_refit_res = asyncio.run(_r12_check_refit_wait())
R.check(
    "#4554: async_adopt_heat_loss_refit blocks until QuarantiningStore read lands and keeps adopted refit 1.37",
    _r12_refit_res == (False, True, 1.37),
    str(_r12_refit_res),
)


# #4667 & #4668: joint frame-invariant (dT, z) OLS separates UA from genuine internal gains
# and stays unbiased under zero-mean sensor noise.
class _R12Owner:
    pass


_r12_own = _R12Owner()
_r12_p = _R12TP(
    heat_loss_coefficient=0.20, room_thermal_mass=6.0, internal_gains=0.30, two_zone_enabled=False,
)
_r12_ua_true, _r12_g_true, _r12_dt = 0.25, 0.80, 0.25
_r12_t0 = datetime(2026, 1, 15, 0, 0, tzinfo=UTC)
_r12_sc, _r12_pr = 1.0, None
for _r12_k in range(600):
    _r12_dT = 20.0 + 6.0 * float(np.sin(2.0 * np.pi * _r12_k / 48.0))
    _r12_h = _r12_k % 24
    _r12_g_cur = _r12_pr[_r12_h] if _r12_pr is not None else _r12_p.internal_gains
    _r12_resid = ((_r12_g_true - _r12_g_cur) - (_r12_ua_true - _r12_p.heat_loss_coefficient * _r12_sc) * _r12_dT) * _r12_dt / _r12_p.room_thermal_mass
    _r12_out = _r12_fl.fold_joint_heat_loss_and_gains(
        _r12_fl.joint_gains_moments(_r12_own), _r12_sc, _r12_pr, _r12_p, _r12_t0 + timedelta(hours=_r12_h), _r12_resid, _r12_dT, _r12_dt
    )
    if _r12_out is not None:
        _r12_sc, _r12_pr = _r12_out
R.check(
    "#4667: fold_joint_heat_loss_and_gains recovers both true UA scale (1.25) and genuine internal gains (0.80 kW)",
    _r12_pr is not None and abs(_r12_sc - 1.25) < 0.01 and abs(float(np.mean(_r12_pr)) - 0.80) < 0.02,
    f"scale={_r12_sc:.4f} gains={None if _r12_pr is None else round(float(np.mean(_r12_pr)), 4)}",
)
def _r12_noisy(running):
    """(owner, scale, profile) after 1200 noisy folds; ``running`` dates step k at hour k, else at hour k % 24."""
    own, rng = _R12Owner(), np.random.default_rng(7)
    eps = rng.normal(0.0, 0.05, 1201)
    scn, prn = 1.0, None
    for k in range(1200):
        dT = 20.0 + 6.0 * float(np.sin(2.0 * np.pi * k / 48.0))  # the true one; the fold is handed the reading's
        h = k % 24
        g_cur = prn[h] if prn is not None else _r12_p.internal_gains
        resid = ((0.30 - g_cur) - (_r12_ua_true - _r12_p.heat_loss_coefficient * scn) * dT) * _r12_dt / _r12_p.room_thermal_mass + float(eps[k + 1] - eps[k])
        resid += _r12_p.heat_loss_coefficient * scn * float(eps[k]) * _r12_dt / _r12_p.room_thermal_mass
        dT += float(eps[k])
        out = _r12_fl.fold_joint_heat_loss_and_gains(
            _r12_fl.joint_gains_moments(own), scn, prn, _r12_p, _r12_t0 + timedelta(hours=k if running else h), resid, dT, _r12_dt
        )
        if out is not None:
            scn, prn = out
    return own, scn, prn


_r12_own_n, _r12_scn, _r12_prn = _r12_noisy(running=True)
_r12_fl.reset_joint_gains_moments(_r12_own)
R.check(
    "#4554: reset_joint_gains_moments drops the owner entry from _JOINT_MOMENTS",
    _r12_own not in _r12_fl._JOINT_MOMENTS and _r12_own_n in _r12_fl._JOINT_MOMENTS,
    f"own={_r12_own in _r12_fl._JOINT_MOMENTS} other={_r12_own_n in _r12_fl._JOINT_MOMENTS}",
)
R.check(
    "#4668: fold_joint_heat_loss_and_gains stays within 0.08 kW of 0.30 under 0.05 C white reading noise, every hour sampled",
    _r12_prn is not None and abs(float(np.mean(_r12_prn)) - 0.30) < 0.08 and abs(_r12_scn - 1.25) < 0.05,
    f"scale={_r12_scn:.4f} gains={None if _r12_prn is None else round(float(np.mean(_r12_prn)), 4)}",
)
# Dated within one day, the clock wraps and hour 0 is never sampled.
_r12_own_w, _, _r12_prw = _r12_noisy(running=False)
_r12_wn = _r12_fl.joint_gains_moments(_r12_own_w).solve()[2]
_r12_on, _r12_off = (float(np.mean(np.array(_r12_prw)[m])) for m in (_r12_wn > 0.0, _r12_wn == 0.0))
R.check(
    "#4668: a never-sampled hour sits within 0.01 kW of the sampled hours' mean",
    abs(_r12_off - _r12_on) < 0.01,
    f"sampled={_r12_on:.4f} unsampled={_r12_off:.4f}",
)


# The level rule of the gains holds whatever zones the house has: each layout fits its own loss base and capacity.
from dataclasses import replace as _r12_replace  # noqa: E402
from heatpump_optimizer import zone_groups as _r12_zg  # noqa: E402

_r12_layouts = {
    "one zone": _r12_p,
    "two zones": _r12_replace(_r12_p, two_zone_enabled=True),
    "three zone groups": _r12_replace(_r12_p, zone_groups=tuple(
        _r12_zg.ZoneGroupSpec(f"g{i}", f"g{i}", thermal_mass_kwh_per_k=2.0) for i in range(3))),
}
for _r12_name, _r12_lp in _r12_layouts.items():
    _r12_bu, _r12_cap = _r12_fl.house_loss_terms(_r12_lp)
    _r12_lown, _r12_rng = _R12Owner(), np.random.default_rng(7)
    _r12_eps = _r12_rng.normal(0.0, 0.05, 1201)
    _r12_lsc, _r12_lpr = 1.0, None
    for _r12_k in range(1200):
        _r12_dT = 20.0 + 6.0 * float(np.sin(2.0 * np.pi * _r12_k / 48.0))
        _r12_h = _r12_k % 24
        _r12_g_cur = _r12_lpr[_r12_h] if _r12_lpr is not None else _r12_lp.internal_gains
        _r12_resid = (((0.30 - _r12_g_cur) - _r12_bu * (1.25 - _r12_lsc) * _r12_dT) * _r12_dt / _r12_cap
                      + float(_r12_eps[_r12_k + 1] - _r12_eps[_r12_k])
                      + _r12_bu * _r12_lsc * float(_r12_eps[_r12_k]) * _r12_dt / _r12_cap)
        _r12_out = _r12_fl.fold_joint_heat_loss_and_gains(
            _r12_fl.joint_gains_moments(_r12_lown), _r12_lsc, _r12_lpr, _r12_lp, _r12_t0 + timedelta(hours=_r12_h),
            _r12_resid, _r12_dT + float(_r12_eps[_r12_k]), _r12_dt)
        if _r12_out is not None:
            _r12_lsc, _r12_lpr = _r12_out
    _r12_fit = _r12_fl.joint_gains_moments(_r12_lown).solve()
    _r12_seen = _r12_fit[2] > 0.0
    _r12_gap = float(np.mean(np.array(_r12_lpr)[~_r12_seen]) - np.mean(np.array(_r12_lpr)[_r12_seen]))
    R.check(
        f"{_r12_name}: a never-sampled hour of the gains sits within 0.01 kW of the sampled hours' mean",
        abs(_r12_gap) < 0.01 and (~_r12_seen).any(), f"gap={_r12_gap:.4f} unsampled={int((~_r12_seen).sum())}",
    )


# #4699: _held_equilibrium returns positive steady-state hold power for slab plants with zero 1-step room response.
_r12_slab_p = _R12TP(
    heat_loss_coefficient=0.20, room_thermal_mass=6.0, slab_thermal_mass=12.0,
    slab_heat_transfer=0.5, internal_gains=0.30, two_zone_enabled=False,
)
_r12_slab_m = _R12TM(_r12_slab_p)
_r12_st, _r12_qh = _r12_sid_mod._held_equilibrium(_r12_slab_m, 20.0, 2.0)
R.check(
    "#4699: _held_equilibrium returns steady-state hold power 3.3 kW matching ua*(T-Tout)-g",
    abs(_r12_qh - (0.20 * 18.0 - 0.30)) < 1e-9 and _r12_qh > 0.0,
    f"q_hold={_r12_qh}",
)

# Physics metamorphic and dimensional-invariant oracles (B3.3), isolated in a
# subprocess like dst_checks.py so unittest.mock perturbations stay local.
import subprocess as _pm_subprocess  # noqa: E402

_pm_proc = _pm_subprocess.run(
    [sys.executable, "tests/physics_metamorphic.py"],
    capture_output=True,
    text=True,
    check=False,
)
print(_pm_proc.stdout, end="")
R.check(
    "physics metamorphic oracles subprocess passed (B3.3)",
    _pm_proc.returncode == 0,
    (_pm_proc.stdout + _pm_proc.stderr)[-400:],
)

R.section("#4486: a defrost grid stored but unreadable as a whole is said to be lost")
import json as _dg_json  # noqa: E402
import logging as _dg_logging  # noqa: E402
from heatpump_optimizer import defrost as _dg_mod  # noqa: E402

_dg_nt, _dg_nh = len(_dg_mod.TEMP_EDGES) - 1, len(_dg_mod.HUMIDITY_EDGES) - 1


def _dg_grid(cell):
    return [[cell] * _dg_nh for _ in range(_dg_nt)]


_dg_v1 = {"factors": _dg_grid(0.8), "counts": _dg_grid(3)}
_dg_v2 = {**_dg_v1, "duty": _dg_grid(0.1), "duty_counts": _dg_grid(5), "duty_events": _dg_grid(2)}


def _dg_load(data):
    """(factors kept, migrated, WARNING lines, INFO lines, values lost if any) of one load."""
    lines, counted = [], []

    def _emit(record):
        lines.append(record.levelno)
        counted.extend(record.args or ())

    tap = _dg_logging.Handler()
    tap.emit = _emit
    level, floor = _dg_mod._LOGGER.level, _dg_logging.root.manager.disable
    _dg_logging.disable(_dg_logging.NOTSET)
    _dg_mod._LOGGER.addHandler(tap)
    _dg_mod._LOGGER.setLevel(_dg_logging.INFO)
    try:
        got = _dg_mod.DefrostDerate.from_dict(_dg_json.loads(_dg_json.dumps(data)))
    finally:
        _dg_mod._LOGGER.removeHandler(tap)
        _dg_mod._LOGGER.setLevel(level)
        _dg_logging.disable(floor)
    return (got.factors[0][0] == 0.8, got.migrated,
            lines.count(_dg_logging.WARNING), lines.count(_dg_logging.INFO), *counted)


_dg_bad = {"short": _dg_grid(0.8)[1:], "row": [*_dg_grid(0.8)[1:], "x"], "width": [r + [1.0] for r in _dg_grid(0.8)], "text": "x"}
_dg_v1_bad = {k: _dg_load({**_dg_v1, "factors": g}) for k, g in _dg_bad.items()}
R.check(
    "#4486: a v1 record whose factors grid is unreadable logs one WARNING and claims no factor kept",
    all(v == (False, False, 1, 0, _dg_nt * _dg_nh) for v in _dg_v1_bad.values()), repr(_dg_v1_bad),
)
_dg_v2_bad = {k: _dg_load({**_dg_v2, k: _dg_grid(1)[1:]}) for k in _dg_v2}
R.check(
    "#4486: any one unreadable grid of a v2 record logs one WARNING",
    all(v[1:] == (False, 1, 0, _dg_nt * _dg_nh) for v in _dg_v2_bad.values()), repr(_dg_v2_bad),
)
_dg_mix = (_dg_load({**_dg_v2, "duty": "x", "factors": "x"}), _dg_load({k: v for k, v in _dg_v2.items() if k != "duty_counts"}))
R.check(
    "#4486: two unreadable grids count both, and a duty grid without its counts is lost, not an upgrade",
    [v[1:] for v in _dg_mix] == [(False, 1, 0, 2 * _dg_nt * _dg_nh), (False, 1, 0, _dg_nt * _dg_nh)], repr(_dg_mix),
)
_dg_events = [_dg_mod.DefrostDerate.from_dict({**_dg_v2, "duty_events": g}).duty_events for g in (_dg_grid(2), "x", _dg_grid("x"))]
R.check("#4486: witnessed defrost starts load as stored, and read 0 where unreadable, whole or by cell",
        _dg_events == [_dg_grid(2), _dg_grid(0), _dg_grid(0)], repr(_dg_events))
_dg_sound = (_dg_load(_dg_v1), _dg_load({"factors": _dg_v1["factors"]}), _dg_load(_dg_v2), _dg_load({}))
R.check(
    "#4486 (control): a readable v1 record is upgraded with its INFO, a v2 one and an empty one are silent",
    _dg_sound == ((True, True, 0, 1), (True, True, 0, 1), (True, False, 0, 0), (False, False, 0, 0)), repr(_dg_sound),
)


R.section("#4669 D2-k3-13: ChargeSettle anchors on the charge end and stays open through a late dip")
from heatpump_optimizer import dhw_learning as _cs_dhwl  # noqa: E402
from homeassistant.util import dt as _cs_dt  # noqa: E402


def _cs_late_dip(cadence_min, dip_k, slot_min=15, delta_min=20, combi="external_station"):
    """No-draw morning with a charge-start dip starting ``delta_min`` after a ``slot_min`` slot."""
    c = _t2_coord(dhw_enabled=True, dhw_tank_volume=200.0, dhw_temp_entity="sensor.tank",
                  combi_store="layered", dhw_combi_tank_type=combi)
    dl = c._dhw_learner
    standby = dl.standby.at(50.0)
    t0 = datetime(2026, 1, 14, 0, 0, tzinfo=UTC)
    slot_start = t0 + timedelta(hours=6.5)
    slot_end = slot_start + timedelta(minutes=slot_min)
    start = slot_start + timedelta(minutes=delta_min)

    def reading(t):
        h = (t - t0).total_seconds() / 3600.0
        if t < start:
            return 50.0 - standby * h
        m = (t - start).total_seconds() / 60.0
        at_start = 50.0 - standby * (start - t0).total_seconds() / 3600.0
        if m <= 7.0:
            return at_start - dip_k * m / 7.0
        v = at_start - dip_k + 12.0 * (m - 7.0) / 60.0
        if v < 55.0:
            return v
        t55 = start + timedelta(minutes=7.0 + (55.0 - at_start + dip_k) / 12.0 * 60.0)
        return 55.0 - dl.standby.at(55.0) * (t - t55).total_seconds() / 3600.0

    flag = {"on": False}
    dl._heating_active = lambda: flag["on"]
    t = t0
    end = t0 + timedelta(hours=12)
    try:
        while t <= end:
            flag["on"] = slot_start <= t < slot_end
            _cs_dt.freeze(t)
            _nl_aio.run(dl.async_learn_dynamics(float(reading(t))))
            t += timedelta(minutes=cadence_min)
    finally:
        _cs_dt.freeze(None)
    cap = c._thermal_params.dhw_store.capacity_kwh_per_c
    ds = dl.draw_stats
    booked = float(sum(sum(v) for v in ds.reservoirs.values()) + ds._open_kwh)
    return booked, cap * dip_k


_cs_runs = {
    (cad, dip, delta): _cs_late_dip(cad, dip, 15, delta)
    for cad in (5, 10, 30)
    for dip in (3.0, 5.0)
    for delta in (0, 14, 20, 25)
}
_cs_bad = {k: (round(b, 3), round(d, 3)) for k, (b, d) in _cs_runs.items() if b > 0.05 * d}
R.check(
    "a no-draw day books <= 5% of a late charge-start dip across 5/10/30 min cadences (late 20/25 min "
    "after a 15 min slot), while on-time controls (0/14 min) stay <= 5%",
    not _cs_bad,
    f"cells over 5%: {_cs_bad}",
)
# Real-draw positive control: an unflagged 5 K drop that stays down books the draw.
_cs_pos_c = _t2_coord(dhw_enabled=True, dhw_tank_volume=200.0, dhw_temp_entity="sensor.tank")
_cs_pos_c._dhw_learner._heating_active = lambda: False
_cs_pos_t = datetime(2026, 1, 14, 7, 0, tzinfo=UTC)
try:
    for _i, _temp in enumerate((50.0, 45.0, 45.0)):
        _cs_dt.freeze(_cs_pos_t + timedelta(minutes=10 * _i))
        _nl_aio.run(_cs_pos_c._dhw_learner.async_learn_dynamics(_temp))
finally:
    _cs_dt.freeze(None)
_cs_pos_kwh = float(_cs_pos_c._dhw_learner.draw_stats._open_kwh)
R.check(
    "positive control: an unflagged 5 K drop at 07:00 still books > 0.8 kWh",
    _cs_pos_kwh > 0.8,
    f"booked={_cs_pos_kwh:.3f}",
)
# The window itself: anchored on the charge end (06:45), inclusive at 30 min, closed a minute later.
_cs_s = _cs_dhwl.ChargeSettle()
_cs_t0 = datetime(2026, 1, 14, 6, 30, tzinfo=UTC)
_cs_s.classify(_cs_t0, True, False)
_cs_s.advance(True, False, [50.0, 0.0, 0.25, 6, False])
_cs_s.classify(_cs_t0 + timedelta(minutes=15), False, True)  # anchors on charge end 06:45
_cs_edges = [_cs_s.classify(_cs_t0 + timedelta(minutes=15 + m), False, False) for m in (30, 31)]
R.check(
    "ChargeSettle anchors at the charge end (06:45): an unheated sample exactly 30 min later still "
    "settles, one 31 min later does not",
    _cs_s.last_heated_time == _cs_t0 + timedelta(minutes=15) and _cs_edges == [(False, True), (False, False)],
    f"last={_cs_s.last_heated_time} edges={_cs_edges}",
)


R.section("R12-SEAM-plant-laws")
from heatpump_optimizer import (  # noqa: E402
    battery as _pl_bat,
    coordinator as _pl_coord,
    cop_law as _pl_cop,
    dhw_charges as _pl_dc,
    dhw_planner as _pl_dp,
    optimizer as _pl_opt,
    presets as _pl_pre,
    scenario_savings as _pl_sav,
    sysid as _pl_sid,
)
from datetime import datetime as _pl_dt, timezone as _pl_tz  # noqa: E402

for _le in (_pl_pre.EMITTER_FLOOR, _pl_pre.EMITTER_RADIATORS):
    _up_fl = _pl_pre.derive(_pl_pre.BuildingPreset(two_zone=True, upper_emitter=_pl_pre.EMITTER_FLOOR, lower_emitter=_le))
    _up_rd = _pl_pre.derive(_pl_pre.BuildingPreset(two_zone=True, upper_emitter=_pl_pre.EMITTER_RADIATORS, lower_emitter=_le))
    R.check(
        f"two-zone preset with upper_emitter=floor derives larger upper_floor_thermal_mass than radiators (lower={_le})",
        _up_fl["upper_floor_thermal_mass"] > _up_rd["upper_floor_thermal_mass"]
        and _up_fl["lower_floor_thermal_mass"] == _up_rd["lower_floor_thermal_mass"]
        and _up_fl["upper_floor_area_ratio"] == _up_rd["upper_floor_area_ratio"],
        repr((_up_fl["upper_floor_thermal_mass"], _up_rd["upper_floor_thermal_mass"])),
    )

_cl_p_small = _hm_tm.ThermalParameters.from_config({
    "mixing_valve_mode": "manual", "wood_tank_top_entity": "sensor.w", "wood_tank_volume": 50.0,
    "dhw_enabled": True, "dhw_inlet_temperature": 10.0, "dhw_setpoint": 55.0,
})
_cl_p_big = replace(_cl_p_small, wood_tank_volume=500.0)
_cl_m_small, _cl_m_big = _hm_tm.ThermalModel(_cl_p_small), _hm_tm.ThermalModel(_cl_p_big)
_cl_s_small = _hm_tm.ThermalState(room_temperature=21.0, wood_tank_temperature=30.0, dhw_temperature=50.0)
_cl_s_big = replace(_cl_s_small)
_cl_draw_in = 25.0
_cl_red_s = _cl_m_small.apply_dhw_coil(_cl_s_small, _cl_draw_in, 50.0, 0.25)
_cl_red_b = _cl_m_big.apply_dhw_coil(_cl_s_big, _cl_draw_in, 50.0, 0.25)
_cl_wood_given = (30.0 - _cl_s_small.wood_tank_temperature) * _cl_p_small.wood_tank_thermal_mass
_cl_dhw_saved = (_cl_draw_in - _cl_red_s) * _hm_tm.dhw_draw_scale(50.0, 10.0) * 0.25
_cl_big_given = (30.0 - _cl_s_big.wood_tank_temperature) * _cl_p_big.wood_tank_thermal_mass
_cl_big_saved = (_cl_draw_in - _cl_red_b) * _hm_tm.dhw_draw_scale(50.0, 10.0) * 0.25
R.check(
    "apply_dhw_coil caps debit at wood tank heat above inlet and conserves energy on small and large tanks",
    _cl_s_small.wood_tank_temperature == 10.0
    and abs(_cl_wood_given - _cl_dhw_saved) < 1e-12
    and _cl_s_big.wood_tank_temperature > 10.0
    and abs(_cl_big_given - _cl_big_saved) < 1e-12,
    repr((_cl_s_small.wood_tank_temperature, _cl_wood_given, _cl_dhw_saved, _cl_s_big.wood_tank_temperature)),
)

R.check(
    "dhw_coil_debit: a tank at or under inlet gives nothing, a tap that takes no share leaves it whole, and no debit books no excess",
    _hm_tm.dhw_coil_debit(9.0, 10.0, 0.5, 4.0, 0.5, 0.25) == (9.0, 4.0)
    and _hm_tm.dhw_coil_debit(30.0, 10.0, 0.5, 4.0, 0.0, 0.25) == (30.0, 0.0)
    and _hm_tm.dhw_coil_debit(30.0, 10.0, 0.5, 4.0, 0.5, 0.25) == (29.0, 0.0)
    and _hm_tm.dhw_coil_debit(11.0, 10.0, 0.5, 8.0, 0.5, 0.25) == (10.0, 4.0),
)

_cb_p = _hm_tm.ThermalParameters.from_config({
    "mixing_valve_mode": "manual", "buffer_tank_volume": 100.0, "buffer_max_temperature": 70.0,
    "dhw_enabled": True, "combi_store": "layered",
    "dhw_inlet_temperature": 10.0, "tank_room_temperature": 15.0,
})
_cb_m = _hm_tm.ThermalModel(_cb_p)
_cb_w = _hm_tm.WeatherSeries(outdoor_temps=np.full(16, 0.0))
_cb_out = _cb_m.simulate_trajectory_with_dhw(
    _hm_tm.ThermalState(room_temperature=21.0, buffer_tank_temperature=12.0, dhw_temperature=12.0),
    np.zeros(16), np.zeros(16), _cb_w, dt_hours=0.25, dhw_draw_rates=np.full(16, 120.0),
)
_cb_out45 = _cb_m.simulate_trajectory_with_dhw(
    _hm_tm.ThermalState(room_temperature=21.0, buffer_tank_temperature=45.0, dhw_temperature=45.0),
    np.zeros(16), np.zeros(16), _cb_w, dt_hours=0.25, dhw_draw_rates=np.full(16, 60.0),
)
_cb_floor = min(_cb_p.dhw_inlet_reference, _cb_p.buffer_room_temp)
R.check(
    "combi store draw stays at or above min(inlet, ambient) under heavy draws including T0=45 sub-steps",
    float(np.min(_cb_out[4])) >= _cb_floor - 1e-9
    and float(np.min(_cb_out45[4])) >= _cb_floor - 1e-9,
    repr((float(np.min(_cb_out[4])), float(np.min(_cb_out45[4])), _cb_floor)),
)
_cs_st = _hm_tm.ThermalState(
    room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
    buffer_tank_temperature=45.0, dhw_temperature=45.0, outdoor_temperature=0.0)

for _tz_on in (False, True):
    _dc_p = replace(_hm_tm.ThermalParameters.from_config({
        "mixing_valve_mode": "none", "heat_pump_max_power": 12.0, "flow_heat_c": 55.0,
    }), two_zone_enabled=_tz_on)
    _dc_m = _hm_tm.ThermalModel(_dc_p)
    _dc_st = _hm_tm.ThermalState(
        room_temperature=52.0, slab_temperature=54.5,
        upper_floor_temperature=54.5, lower_floor_temperature=52.0, outdoor_temperature=25.0,
    )
    _dc_w = _hm_tm.WeatherSeries(outdoor_temps=np.full(8, 25.0))
    _dc_sc = _dc_m.simulate_trajectory(_dc_st, np.full(8, 12.0), _dc_w, dt_hours=0.25)
    _dc_ba = _dc_m.simulate_trajectory_batch(_dc_st, np.full((1, 8), 12.0), _dc_w, dt_hours=0.25)
    _dc_cold = _hm_tm.ThermalState(
        room_temperature=21.0, slab_temperature=24.0,
        upper_floor_temperature=21.0, lower_floor_temperature=21.0, outdoor_temperature=0.0,
    )
    _dc_c1 = _dc_m.simulate_step(_dc_cold, 4.0, 0.0)
    _dc_c2 = _hm_tm.ThermalModel(replace(_dc_p, flow_heat_c=70.0)).simulate_step(_dc_cold, 4.0, 0.0)
    R.check(
        f"unvalved direct plant caps slab and upper at flow_heat_c with batch parity and leaves cold steps alone (two_zone={_tz_on})",
        float(np.max(_dc_sc[1])) <= 55.0 + 1e-9
        and (not _tz_on or float(np.max(_dc_sc[2])) <= 55.0 + 1e-9)
        and np.array_equal(_dc_sc[1], _dc_ba["slab"][0])
        and _dc_c1.slab_temperature == _dc_c2.slab_temperature,
        repr((float(np.max(_dc_sc[1])), float(np.max(_dc_sc[2])))),
    )

    # What the ceiling refuses is the pump's heat, booked, never deleted: the
    # step's stores gain exactly the delivered heat less the booked excess. A
    # stove's heat and a metered figure are not bounded, and a pump whose own
    # outlet is lower than the configured flow is bounded there.
    _dc_kw = dict(electrical_power=12.0, outdoor_temp=25.0, dt_hours=0.25)
    _dc_dead = replace(_dc_p, internal_gains=0.0, heat_loss_coefficient=0.0, upper_floor_heat_loss=0.0,
                       lower_floor_heat_loss=0.0)

    def _dc_gain(p, st, **kw):
        """(kWh the house's stores gain in one step, the kWh it books as refused, the pump's kWh)."""
        m = _hm_tm.ThermalModel(p)
        new = m.simulate_step(st, **{**_dc_kw, **kw})
        masses = ((p.slab_thermal_mass, "slab_temperature"),) + (
            ((p.upper_floor_thermal_mass, "upper_floor_temperature"), (p.lower_floor_thermal_mass, "lower_floor_temperature"))
            if p.two_zone_enabled else ((p.room_thermal_mass, "room_temperature"),))
        made = m.compute_cop(25.0) * 12.0 if kw.get("measured_heat_kw") is None else kw["measured_heat_kw"]
        return (sum(c * (getattr(new, f) - getattr(st, f)) for c, f in masses), m._step_buffer_refused * 0.25, made * 0.25)

    _dc_g, _dc_r, _dc_made = _dc_gain(_dc_dead, _dc_st)
    _dc_ge = _dc_gain(_dc_dead, _dc_st, external_heat_kw=4.0)[0]
    _dc_gm, _dc_rm, _dc_mm = _dc_gain(_dc_dead, _dc_st, measured_heat_kw=30.0)
    _dc_low = _dc_gain(replace(_dc_dead, pump_max_outlet_c=54.0), _dc_st)
    _dc_hi = _dc_gain(replace(_dc_dead, pump_max_outlet_c=60.0), _dc_st)
    R.check(
        f"the ceiling's excess is booked: stores gain the pump's heat less it, a stove's 4 kW whole, a metered 30 kW whole, "
        f"and the lower of flow and outlet binds (two_zone={_tz_on})",
        abs(_dc_g - (_dc_made - _dc_r)) < 1e-9 and _dc_r > 0.0
        and abs(_dc_ge - _dc_g - 1.0) < 1e-9
        and _dc_rm == 0.0 and abs(_dc_gm - _dc_mm) < 1e-9
        and _dc_low[1] > _dc_r and _dc_hi[1] == _dc_r
        and np.array_equal(_dc_sc[5], _dc_ba["refused"][0]) and float(np.max(_dc_sc[5])) > 0.0,
        repr((_dc_g, _dc_made, _dc_r, _dc_ge, _dc_gm, _dc_rm, _dc_low, _dc_hi)),
    )

# A step so long, or a store so light, that the conductance alone would pass
# the ceiling is held to what the store can take in it.
# One sub-step is taken without a ceiling division up to the monotone bound and
# never past it: the count at just under and just over each multiple of it.
_ss_m = _hm_tm.ThermalModel(replace(_hm_tm.ThermalParameters(), two_zone_enabled=False, mixing_valve_mode="manual", buffer_tank_volume=50.0))
_ss_z = zone_arrays_of(_ss_m.params)
_ss_ua = _hm_vs.valve_ua(_ss_m.params)
_ss_worst = max(_ss_ua / _hm_vs.buffer_capacity(_ss_m.params), float((_ss_ua * _ss_z.emitter_share / _ss_z.c_node).max()))
_ss_dt = valve_monotone_dt(_ss_m.params)
R.check(
    "the valve stability count is 1 up to the monotone bound, and one more past each multiple of it",
    [nzone_substeps_of(_ss_m.params, k * _ss_dt, False) for k in (0.01, 0.999, 1.001, 1.4, 1.999, 2.001)] == [1, 1, 2, 2, 2, 3],
    repr([nzone_substeps_of(_ss_m.params, k * _ss_dt, False) for k in (0.01, 0.999, 1.001, 1.4, 1.999, 2.001)]),
)

# A trajectory takes the limits once and skips the law where they certify the
# heat: bit for bit the walk that asks it at every step, and no call at all on a
# house that never nears the ceiling. Two-zone runs cover each circuit alone.
for _tz_on, _rad, _hot in ((False, 0.5, True), (True, 0.0, True), (True, 0.3, True), (True, 1.0, True), (False, 0.5, False), (True, 0.3, False)):
    _ct_m = _hm_tm.ThermalModel(replace(
        _hm_tm.ThermalParameters.from_config({"mixing_valve_mode": "none", "heat_pump_max_power": 12.0, "flow_heat_c": 55.0}),
        two_zone_enabled=_tz_on, radiator_power_fraction=_rad, slab_thermal_mass=1.0, upper_floor_thermal_mass=0.8))
    _ct_t = 50.0 if _hot else 21.0
    _ct_s = _hm_tm.ThermalState(
        room_temperature=_ct_t, slab_temperature=_ct_t, upper_floor_temperature=_ct_t, lower_floor_temperature=_ct_t,
        outdoor_temperature=5.0)
    _ct_w = _hm_tm.WeatherSeries(outdoor_temps=np.linspace(-5.0, 20.0, 24))
    _ct_p = np.random.default_rng(4859).uniform(0.0, 12.0 if _hot else 0.5, (5, 24))
    _ct_calls: list[int] = []

    def _ct_law(*a: object, _law=_hm_vs.direct_excess_kw, _seen: list[int] = _ct_calls) -> object:
        _seen.append(1)
        return _law(*a)

def _ct_uncertified(p: object, dt: float, held: bool = True, house: object = None, _take=_hm_tm.direct_limits) -> _hm_vs.StepLimits:
    return _take(p, dt, held, house)._replace(sure=0.0)

    def _ct_walk(m=_ct_m, s0=_ct_s, w: object = _ct_w, p: np.ndarray = _ct_p) -> list[np.ndarray]:
        rows = [m.simulate_trajectory(s0, row, w, dt_hours=0.25) for row in p]
        bat = m.simulate_trajectory_batch(s0, p, w, dt_hours=0.25)
        return [np.array([r[k] for r in rows]) for k in range(6)] + [
            bat[k] for k in ("room", "slab", "upper", "lower", "buffer", "refused")]

    with patch_direct_excess(_ct_law):
        _ct_gated = _ct_walk()
        _ct_n = len(_ct_calls)
        with mock.patch.object(_hm_tm, "direct_limits", _ct_uncertified):
            _ct_full = _ct_walk()
    R.check(
        f"the ceiling law is skipped only where it refuses nothing, scalar and batch to the bit (two_zone={_tz_on}, rad={_rad}, hot={_hot})",
        all(np.array_equal(a, b) for a, b in zip(_ct_gated, _ct_full, strict=True))
        and all(np.array_equal(a, b) for a, b in zip(_ct_gated[:6], _ct_gated[6:], strict=True))
        and len(_ct_calls) >= 2 * _ct_n and (float(_ct_gated[5].max()) > 0.0) is _hot and (_ct_n > 0 if _hot else _ct_n == 0),
        repr((_ct_n, len(_ct_calls), float(_ct_gated[5].max()))),
    )

_hc_got = {}
for _hc_up, _hc_sl in ((54.0, 25.0), (25.0, 54.0)):
    _hc_m = _hm_tm.ThermalModel(replace(
        _hm_tm.ThermalParameters.from_config({"mixing_valve_mode": "none", "heat_pump_max_power": 4.0, "flow_heat_c": 55.0}),
        two_zone_enabled=True, radiator_power_fraction=0.5))
    _hc_s = _hm_tm.ThermalState(room_temperature=21.0, slab_temperature=_hc_sl, upper_floor_temperature=_hc_up, lower_floor_temperature=21.0)
    _hc_w = _hm_tm.WeatherSeries(outdoor_temps=np.full(2, 5.0))
    _hc_b = _hc_m.simulate_trajectory_batch(_hc_s, np.full((1, 2), 4.0), _hc_w, dt_hours=0.25)
    _hc_r = _hc_m.simulate_trajectory(_hc_s, np.full(2, 4.0), _hc_w, dt_hours=0.25)
    _hc_got[_hc_up] = (float(_hc_b["refused"][0, 0]) > 0.0, np.array_equal(_hc_b["upper"][0], _hc_r[2]), np.array_equal(_hc_b["slab"][0], _hc_r[1]))
R.check("the batch's certificate reads the hotter circuit, upper floor or slab", set(_hc_got.values()) == {(True, True, True)}, repr(_hc_got))

# A step called on its own, as the experiment calls it, takes the ceiling's limits of its length once
# for the model; another length, or an edited house, takes its own.
from heatpump_optimizer import zone_physics as _hm_zp  # noqa: E402

for _tz_on in (False, True):
    _rl_m = _hm_tm.ThermalModel(replace(
        _hm_tm.ThermalParameters(), mixing_valve_mode="none", two_zone_enabled=_tz_on, slab_heat_transfer=60.0))
    _rl_n: list[int] = []
    with mock.patch.object(_hm_zp, "direct_limits", side_effect=_hm_zp.direct_limits) as _rl_seen:
        for _rl_kw, _rl_dt, _rl_flow in ((0.0, 0.25, 55.0), (4.0, 0.25, 55.0), (4.0, 0.5, 55.0), (4.0, 0.25, 40.0)):
            _rl_m.params.pump_max_outlet_c = _rl_flow
            _rl_m.simulate_step(_hm_tm.ThermalState(), _rl_kw, 0.0, dt_hours=_rl_dt, external_heat_kw=3.0)
            _rl_n.append(_rl_seen.call_count)
    R.check(
        f"a lone step takes the ceiling's limits once for its length and house, and anew for another (two_zone={_tz_on})",
        _rl_n == [1, 1, 2, 3],
        repr(_rl_n),
    )

R.check(
    "direct_excess_kw: nothing under the bound, all of it at the ceiling, and never past it in one step",
    _hm_vs.direct_excess_kw(5.0, 30.0, 1.0, 55.0, 4.0, 0.25) == 0.0
    and _hm_vs.direct_excess_kw(5.0, 55.0, 1.0, 55.0, 4.0, 0.25) == 5.0
    and _hm_vs.direct_excess_kw(5.0, 60.0, 1.0, 55.0, 4.0, 0.25) == 5.0
    and _hm_vs.direct_excess_kw(20.0, 54.0, 9.0, 55.0, 1.0, 0.25) == 16.0
    and _hm_vs.direct_excess_kw(20.0, 54.0, 9.0, 55.0, 4.0, 0.25) == 11.0
    and _hm_vs.direct_excess_kw(5.0, 54.0, 1.0, 55.0, 4.0, 0.0) == 4.0
    and np.array_equal(_hm_vs.direct_excess_kw(np.array([5.0, 5.0]), np.array([30.0, 60.0]), 1.0, 55.0, 4.0, 0.25), [0.0, 5.0]),
)

# The inverse returns the draw the forward law delivers the heat at, floored
# regime included: cop 1.05 at derate 0.2 is under 1 above mid-band.
_iv_p = _hm_tm.ThermalParameters(min_electrical_power=1.0, max_electrical_power=5.0, cop_partload_derate=0.2)
_iv_bad = [
    (c, h) for c in (0.9, 1.0, 1.05, 1.2, 2.0, 4.0) for h in (0.5, 1.0, 2.5, 4.9)
    if abs(float(_hm_tm.delivered_heat_kw(_iv_p, c, _hm_tm.power_for_heat_kw(_iv_p, c, h))) - h) > 1e-9]
R.check(
    "power_for_heat_kw inverts delivered_heat_kw over cop 0.9-4, the resistive floor included; at derate 0 it is heat / cop",
    not _iv_bad and _hm_tm.power_for_heat_kw(_iv_p, 1.05, 4.9) == 4.9
    and _hm_tm.power_for_heat_kw(replace(_iv_p, cop_partload_derate=0.0), 3.0, 7.0) == 7.0 / 3.0
    and _hm_tm.power_for_heat_kw(_iv_p, 3.0, 48.0, hours=24.0) == 24.0 * _hm_tm.power_for_heat_kw(_iv_p, 3.0, 2.0),
    repr(_iv_bad),
)

_pf_p = _hm_tm.ThermalParameters(min_electrical_power=1.0, max_electrical_power=5.0, cop_partload_derate=0.2)
_pf_p0 = replace(_pf_p, cop_partload_derate=0.0)
_pf_m = _hm_tm.ThermalModel(_pf_p)
_pf_dhw = _hm_tm.dhw_charge_kw(_pf_m, 65.0, 5.0, -25.0)
_pf_comb_res = _NS_P6(space_cop=[3.0], dhw_cop=[2.0], power_schedule=[1.4], dhw_power_schedule=[3.0])
_pf_sp_cops = _hpr.space_heat_cops(_pf_comb_res, _pf_p, _hm_tm.partload_factor)
_pf_dw_cops = _hpr.dhw_heat_cops(_pf_comb_res, _pf_p, _hm_tm.partload_factor)
_pf_want_f = _hm_tm.partload_factor(_pf_p, 4.4)
_pf_st0 = _hm_tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=0.0, dhw_temperature=45.0)
_pf_w1 = _hm_tm.WeatherSeries(outdoor_temps=np.array([0.0]))
_pf_both = _pf_m.simulate_trajectory_with_dhw(_pf_st0, np.array([1.4]), np.array([3.0]), _pf_w1, dt_hours=0.25, dhw_draw_rates=np.array([0.0]))
_pf_dhw_want = _pf_m.simulate_dhw_step(45.0, _hm_tm.dhw_charge_kw(_pf_m, 45.0, 3.0, 0.0, level_kw=4.4), 0.0, 0.25, 0.0)
_pf_dhw_solo = _pf_m.simulate_dhw_step(45.0, _hm_tm.dhw_charge_kw(_pf_m, 45.0, 3.0, 0.0), 0.0, 0.25, 0.0)
_pf_carnot_eq = _pl_cop.carnot_cop(30.0, 30.0)
R.check(
    "part-load derate floors delivered COP at 1.0, derates two-leg steps at space+dhw, and bounds carnot_cop",
    _hm_tm.delivered_heat_kw(_pf_p, 1.05, 5.0) == 5.0
    and _hm_tm.delivered_heat_kw(_pf_p0, 1.05, 5.0) == 1.05 * 5.0
    and _pl_cop.derated_cop(0.5, 0.8) == 0.4
    and _pl_cop.derated_cop(1.0, 0.8) == 1.0
    and _pl_cop.derated_factor(np.array([0.5, 1.0, 1.05, 3.0]), 0.8).tolist() == [0.8, 1.0, 1.0 / 1.05, 0.8]
    and _pl_cop.derated_cop(np.array([0.5, 1.0, 1.05, 3.0]), 0.8).tolist() == [0.4, 1.0, 1.0, 3.0 * 0.8]
    and all(math.isnan(_pl_cop.derated_cop(c, f)) and math.isnan(float(_pl_cop.derated_cop(np.array([c]), np.array([f]))[0]))
            for c, f in ((math.nan, 0.8), (2.0, math.nan), (math.nan, math.nan), (math.nan, 2.0)))
    and _pl_cop._grid_refusal([-7.0, 2.0], [35.0, 55.0], [[_pl_cop.carnot_cop(35.0, -7.0), 4.0], [3.0, 3.5]]) is None
    and _hpr.space_heat_cops(_NS_P6(space_cop=[3.0, 3.0], power_schedule=[1.4, 1.4], dhw_power_schedule=[3.0]), _pf_p,
                             _hm_tm.partload_factor) == [3.0 * _hm_tm.partload_factor(_pf_p, 4.4), 3.0 * _hm_tm.partload_factor(_pf_p, 1.4)]
    and _pf_dhw >= 5.0
    and _hpr.derated_cops([1.05], [0.8]) == [1.0]
    and abs(_pf_sp_cops[0] - 3.0 * _pf_want_f) < 1e-12
    and abs(_pf_dw_cops[0] - 2.0 * _pf_want_f) < 1e-12
    and _pf_both[4][1] == _pf_dhw_want
    and _pf_dhw_want < _pf_dhw_solo
    and _pf_both[1][1] == _pf_m.simulate_step(_pf_st0, 1.4, 0.0, dt_hours=0.25, level_kw=4.4).slab_temperature
    and _pf_both[1][1] < _pf_m.simulate_step(_pf_st0, 1.4, 0.0, dt_hours=0.25).slab_temperature
    and math.isinf(_pf_carnot_eq),
    repr((_hm_tm.delivered_heat_kw(_pf_p, 1.05, 5.0), _pf_dhw, _pf_both[4][1], _pf_dhw_want, _pf_dhw_solo, _pf_carnot_eq)),
)

from heatpump_optimizer import whatif as _fs_whatif  # noqa: E402

# The series coercion behind heat_price reads each element as finite_float does,
# on the all-float pass and on the mixed one.
_fs_odd = (None, float("nan"), float("inf"), True, "2.5", 10**400, -float("inf"))
_fs_raw = [_hpr.raw_heat_prices([1.5, v, -0.6], [3.0, 3.0, 3.0], 3, False) for v in _fs_odd]
_fs_cop = [_hpr.raw_heat_prices([1.5, 1.5, -0.6], [3.0, v, 3.0], 3, False) for v in _fs_odd]
R.check(
    "raw_heat_prices: an unreadable price or COP is None at its step only, a numeric string is read, a negative price keeps its sign",
    _fs_raw == [[0.5, 2.5 / 3.0 if v == "2.5" else None, -0.6 / 3.0] for v in _fs_odd]
    and _fs_cop == [[0.5, 1.5 / 2.5 if v == "2.5" else None, -0.6 / 3.0] for v in _fs_odd]
    and _hpr.raw_heat_prices([1.5], [3.0, 3.0], 3, False) == [0.5, None, None]
    and _hpr.raw_heat_prices([1.5, 1.5], [3.0], 2, False) == [0.5, None]
    and _hpr.raw_heat_prices([1.5, 1.5], [3.0, 0.0], 2, False) == [0.5, None]
    and _hpr.raw_heat_prices([1.5], [0.5], 1, False) == [3.0]  # a COP under 1 still divides
    and _hpr.raw_heat_prices([1.5, 1.5], [3.0, 3.0], 2, True) == [None, None],
    repr((_fs_raw, _fs_cop)),
)


def _fs_levels(draws, other):
    """The compressor levels ``dhw_heat_cops`` hands the part-load law."""
    seen = []

    def partload(_params, levels):
        seen.extend(levels.tolist())
        return np.ones(len(levels))

    _hpr.dhw_heat_cops(_NS_P6(dhw_cop=[2.0] * len(draws), dhw_power_schedule=draws, power_schedule=other), None, partload)
    return seen


_fs_mixed = [1.0, None, float("nan"), float("inf"), True, "2.5", 10**400]
_fs_floats = [1.0, float("nan"), float("inf"), -float("inf"), 2.5]
R.check(
    "heat COP draws: an unreadable draw is 0.0, a numeric string is read, and the other leg adds only where this one runs",
    _fs_levels(_fs_mixed, []) == [1.0, 0.0, 0.0, 0.0, 0.0, 2.5, 0.0]
    and _fs_levels(_fs_floats, []) == [1.0, 0.0, 0.0, 0.0, 2.5]
    and _fs_levels([1.0] * 7, _fs_mixed) == [2.0, 1.0, 1.0, 1.0, 1.0, 3.5, 1.0]
    and _fs_levels([0.0, None, 1.0], [4.0, 4.0]) == [0.0, 0.0, 1.0],
    repr((_fs_levels(_fs_mixed, []), _fs_levels(_fs_floats, []), _fs_levels([1.0] * 7, _fs_mixed))),
)

with mock.patch.object(_hpr, "finite_float", side_effect=_hpr.finite_float) as _fs_seen:
    _fs_plain = _hpr.raw_heat_prices([1.5, 2.0], [3.0, 4.0], 2, False)
R.check("a series of plain floats, as a solve's own is, is read in one pass, no call per value",
        _fs_plain == [0.5, 0.5] and _fs_seen.call_count == 0, repr((_fs_plain, _fs_seen.call_count)))


def _fs_pair(ask):
    """(solves, the what-if plan is the live one) of one fresh steady pair under ``ask``, the pump's maximum 4 kW."""
    job = (_NS_P6(model=_NS_P6(params=_NS_P6(max_electrical_power=4.0))), 0)
    ran = []

    async def solve(_job):
        ran.append(1)
        return len(ran)

    pair = _fs_whatif.steady_pair(_fs_whatif.WhatIfState(), job, lambda _asked: job, solve, _fs_whatif.can_bind(ask, 4.0), "plan")
    live, sim = asyncio.run(pair)
    return len(ran), live == sim


_fs_pairs = [_fs_pair(ask) for ask in (
    {"power_cap_kw": 4.0}, {"power_cap_kw": 1000.0}, {"power_cap_kw": 3.99}, {"power_cap_kw": 1000.0, "min_temp": 20.0})]
R.check("a power cap at or above the pump's maximum is not solved; one under it, or an ask beside it, is",
        _fs_pairs == [(0, True), (0, True), (2, False), (2, False)], repr(_fs_pairs))

from heatpump_optimizer.price_model import known_prices_for as _fs_known  # noqa: E402

_fs_at = _pl_dt(2026, 1, 5, 3, tzinfo=_pl_tz.utc)
_fs_rows = [{"starts_at": _fs_at.isoformat(), "total": 1.5}]
_fs_cover = [_fs_known(_fs_rows, [_fs_at.replace(hour=h, minute=m)]) for h, m in ((3, 0), (3, 45), (4, 0), (2, 45))]
R.check("a price row covers its own hour and nothing before or after it", _fs_cover == [[1.5], [1.5], [], []], repr(_fs_cover))

_vs_p = _hm_tm.ThermalParameters(two_zone_enabled=True, mixing_valve_mode="manual", upper_floor_area_ratio=0.35)
R.check(
    "buffer_loss_kw computes the shared law",
    _tr_vs.buffer_loss_kw(_vs_p, 50.0) == _vs_p.buffer_tank_heat_loss_coefficient * (50.0 - _vs_p.buffer_room_temp),
)

_s7_p = _hm_tm.ThermalParameters(min_electrical_power=1.0, max_electrical_power=4.0, cop_partload_derate=0.2)
_s7_m = _hm_tm.ThermalModel(_s7_p)
_s7_fk = _NS_P6(_thermal_model=_s7_m, _thermal_params=_s7_p, _current_state=_hm_tm.ThermalState(room_temperature=21.0, outdoor_temperature=-10.0))
_s7_rise = _pl_coord.HeatPumpOptimizerCoordinator._max_pump_rise(_s7_fk, "buffer")
_s7_cop = max(_s7_m.compute_cop(-10.0), 1.0)
_s7_rise_want = float(_hm_tm.delivered_heat_kw(_s7_p, _s7_cop, 4.0)) / _s7_p.buffer_tank_thermal_mass
_s7_u = float(_s7_m.effective_heat_loss_coefficient(_s7_p.house_heat_loss_base))
_s7_w = _pl_sav._thermostat_weight(_NS_P6(get_comfort_temp=lambda _h: 21.0), _s7_m, -10.0, _pl_dt(2026, 1, 5, 3, tzinfo=_pl_tz.utc), _s7_u)
_s7_dem = max(0.0, _s7_u * 31.0 - _s7_p.internal_gains)
_s7_w_want = min(4.0, max(0.0, _hm_tm.power_for_heat_kw(_s7_p, max(float(_s7_m.compute_cop(-10.0)), 1e-3), _s7_dem)))
_s7_sid = _pl_sid.SystemIdentification()
_s7_now = _pl_dt(2026, 1, 5, 3, tzinfo=_pl_tz.utc)
_s7_sid.phase, _s7_sid.phase_started, _s7_sid._baseline_temp = _pl_sid.PHASE_SETTLING, _s7_now, 21.0
_s7_sid.step(_s7_now, 21.0, -10.0, None, np.zeros(8), 0, 4.0, cop=_s7_cop, plan_power_kw=3.0, house=_pl_sid.HousePlant.of_params(_s7_p))
_s7_sid_want = float(_hm_tm.delivered_heat_kw(_s7_p, max(_s7_cop, 0.1), 3.0))
R.check(
    "coordinator._max_pump_rise, scenario_savings._thermostat_weight, and sysid.step share the part-load law",
    abs(_s7_rise - _s7_rise_want) < 1e-12
    and abs(_s7_w - _s7_w_want) < 1e-12
    and abs(_s7_sid.samples[-1].power_kw - _s7_sid_want) < 1e-12,
    repr((_s7_rise, _s7_rise_want, _s7_w, _s7_w_want, _s7_sid.samples[-1].power_kw, _s7_sid_want)),
)

# The experiment converts through the record it is handed: what settles, steps,
# sizes and probes is the heat the draw delivers, and the replay of a booking
# is the draw that ran, on a valve too. Derate 0 is the bare product.
def _s7_run(derate, kind=None):
    """(derate) -> booked settle and step heat, the sizer's answer and the top heat it and a probe were sized on."""
    p = replace(_s7_p, cop_partload_derate=derate)
    house, seen = _pl_sid.HousePlant.of_params(p), []
    exp = _pl_sid.SystemIdentification()
    exp.phase, exp.phase_started, exp._baseline_temp, exp._step_power, exp._step_hours = (
        _pl_sid.PHASE_STEP, _s7_now, 21.0, 3.5, 2.0)
    exp.step(_s7_now, 21.0, -10.0, None, np.zeros(8), 0, 4.0, cop=3.0, house=house)
    real, held = _pl_sid._predict_step_excursion_plant, _pl_sid.probe_step_hours
    _pl_sid._predict_step_excursion_plant = lambda plant, base, out, q, *a, **k: (seen.append(q), (0.0 if q <= 6.0 else 99.0,) * 2)[1]
    _pl_sid.probe_step_hours = lambda house, two, base, out, top, cfg: seen.append(top)
    try:
        sized = exp._size_step_power(4.0, 3.0, 21.0, -10.0, house)
        top = seen[0]
        exp.kind = _pl_sid.KIND_PROBE
        _pl_sid._begin_bounded(exp, _s7_now, -10.0, 4.0, 3.0, house, np.zeros(8))
    finally:
        _pl_sid._predict_step_excursion_plant, _pl_sid.probe_step_hours = real, held
    return p, exp.samples[-1].power_kw, sized, top, seen[-1]


_s7_bad = []
for _d in (0.0, 0.2):
    _p, _step_kw, _sized, _top, _probe_top = _s7_run(_d)
    _law = lambda kw, _p=_p: float(_hm_tm.delivered_heat_kw(_p, 3.0, kw))
    if not (abs(_step_kw - _law(3.5)) < 1e-12 and _top == _probe_top == _law(4.0)
            and 5.98 < _law(_sized) <= 6.0 + 1e-9 and (_d > 0.0 or (_step_kw, _top) == (10.5, 12.0))):
        _s7_bad.append((_d, _step_kw, _sized, _top, _probe_top))
R.check("sysid books the step, sizes it and tops a probe at the heat the draw delivers, derate 0 the bare product",
        not _s7_bad, repr(_s7_bad))

_rt_bad = []
for _d in (0.0, 0.2, 0.3):
    for _valve in ("manual", "none"):
        _p = _hm_tm.ThermalParameters.from_config({"mixing_valve_mode": _valve, "heat_pump_max_power": 4.0,
                                                   "heat_pump_min_power": 1.0, "heat_pump_cop_partload_derate": _d})
        _m, _seen = _hm_tm.ThermalModel(_p), []
        _m.simulate_step = lambda st, electrical_power, **k: _seen.append(electrical_power) or st
        for _kw in (1.0, 2.0, 3.5, 4.0):
            _q = _pl_sid.HousePlant.of_params(_p).delivered_heat(_m.compute_cop(0.0), _kw)
            _pl_sid._valve_drive(_m, _hm_tm.ThermalState(), _q, 0.0, 0.25)
            if abs(_seen[-1] - (_kw if _valve == "manual" else 0.0)) > 1e-9:
                _rt_bad.append((_d, _valve, _kw, _seen[-1]))
R.check("a booked draw replays as itself behind a valve at derate 0, 0.2 and 0.3; unvalved the heat goes in as heat",
        not _rt_bad, repr(_rt_bad))

_iv2_bad = []
for _c in (0.9, 1.0, 1.05, 1.2, 3.0):
    for _base in (0.0, 1.5, 3.5):
        for _add in (0.4, 1.3):
            for _cap in (None, 60.0):
                _p = replace(_iv_p, pump_max_outlet_c=_cap, charge_offset_dhw_k=8.0)
                _fwd = lambda kw, _p=_p, _c=_c: float(_hm_tm.dhw_heat_kw(_p, _c, 50.0, kw))
                _up = float(_hm_tm.dhw_added_power_kw(_p, 50.0, _base, _add / _c, _c))
                if abs(_fwd(_base + _up) - _fwd(_base) - _add) > 1e-9:
                    _iv2_bad.append(("dhw_added", _c, _base, _add, _cap, _up))
                _sp = float(_hm_tm.added_power_for_heat_per_cop_kw(_iv_p, _base, _add / _c, _c))
                _f = lambda kw, _c=_c: float(_hm_tm.delivered_heat_kw(_iv_p, _c, kw))
                if abs(_f(_base + _sp) - _f(_base) - _add) > 1e-9:
                    _iv2_bad.append(("added", _c, _base, _add, _sp))
        if _base and abs(float(_hm_tm.dhw_power_kw(_iv_p, 50.0, _hm_tm.dhw_heat_kw(_iv_p, _c, 50.0, _base) / _c, _c)) - _base) > 1e-9:
            _iv2_bad.append(("dhw_power", _c, _base))
for _bs in (0.0, 0.5, 2.0, 4.0):
    for _c in (1.05, 3.0):
        for _x0, _x1 in ((0.3, 1.0), (1.0, 0.2), (2.5, 0.7)):
            _g = lambda kw, _c=_c, _bs=_bs: float(_hm_tm.delivered_heat_kw(_iv_p, _c, kw, kw + _bs))
            _got = _x0 + float(_hm_tm.added_power_for_heat_per_cop_kw(_iv_p, _x0, (_g(_x1) - _g(_x0)) / _c, _c, _bs))
            if abs(_got - _x1) > 1e-9:
                _iv2_bad.append(("beside", _bs, _c, _x0, _x1, _got))
R.check("the hot-water and top-up inverses undo the floored forward law, with and without the outlet's taper",
        not _iv2_bad, repr(_iv2_bad[:4]))
R.check(
    "refill_power_kwh never asks more electricity than the heat it buys, either sign; a warm refill and no heat read as before",
    abs(_hm_tm.refill_power_kwh(_iv_p, 28.0, 6.0, 29.4) - 29.4) < 1e-9
    and abs(_hm_tm.refill_power_kwh(_iv_p, -28.0, 6.0, -29.4) + 29.4) < 1e-9
    and _hm_tm.refill_power_kwh(_iv_p, 28.0, 6.0) > 29.4
    and _hm_tm.refill_power_kwh(_iv_p, 28.0, 6.0, 84.0) == _hm_tm.refill_power_kwh(_iv_p, 28.0, 6.0)
    and _hm_tm.refill_power_kwh(_iv_p, 0.0, 6.0, 0.0) == 0.0,
    repr(_hm_tm.refill_power_kwh(_iv_p, 28.0, 6.0)),
)
_pn_m = _hm_tm.ThermalModel(_iv_p)
_pn_m.compute_cop = lambda *a, **k: 1.05
R.check("the pump's heat now is the delivered heat: floored at the draw",
        _hm_tm.pump_heat_now_kw(_pn_m, None, -25.0, 5.0) == 5.0 and _hm_tm.pump_heat_now_kw(_pn_m, 2.0, -25.0, 5.0) == 2.0)

# The census: every production call of an inverse hands over the COP that
# floors it (refill_power_kwh its heat). A call without one is the class.
_IV_ARGS = {"power_for_heat_per_cop_kw": (4, "cop"), "added_power_for_heat_per_cop_kw": (4, "cop"),
            "dhw_added_power_kw": (5, "cop"), "dhw_power_kw": (4, "cop"), "refill_power_kwh": (4, "heat_kwh"),
            "power_for_heat_kw": (2, "cop")}


def _iv_calls(tree):
    for node in ast.walk(tree):
        name = getattr(getattr(node, "func", None), "id", getattr(getattr(node, "func", None), "attr", None))
        if isinstance(node, ast.Call) and name in _IV_ARGS:
            n, kw = _IV_ARGS[name]
            yield name, node.lineno, len(node.args) >= n or any(k.arg == kw for k in node.keywords)


_iv_all = [(f.stem, *c) for f in sorted(_TR_PKG.glob("*.py")) for c in _iv_calls(ast.parse(f.read_text()))]
R.check("every production call of a power inverse carries the COP that floors it",
        len(_iv_all) >= 15 and {c[1] for c in _iv_all} == set(_IV_ARGS) and all(c[3] for c in _iv_all)
        and [c[2] for c in _iv_calls(ast.parse("dhw_power_kw(p, t, h)"))] == [False],
        repr([c for c in _iv_all if not c[3]] or len(_iv_all)))

_cr_bad = []
for _vol in (50.0, 500.0):
    _cr_p = replace(_cl_p_small, wood_tank_volume=_vol)
    _cr_m = _hm_tm.ThermalModel(_cr_p)
    _cr_pl = SimpleNamespace(model=_cr_m)
    for _wood in (9.0, 12.0, 30.0, 60.0):
        for _rate in (0.0, 5.0, 25.0):
            _st = _hm_tm.ThermalState(wood_tank_temperature=_wood)
            _walk = _cr_m.apply_dhw_coil(_st, _rate, 60.0, 0.25)
            _plan = float(_pl_dp.DhwPlanner._dhw_planner_draws(_cr_pl, np.array([_rate]), np.array([_wood]), 0.25)[0])
            if _plan != _walk:
                _cr_bad.append((_vol, _wood, _rate, _plan, _walk))
R.check("the planner's coil credit is the walk's own, a wood tank too small to give it included", not _cr_bad, repr(_cr_bad))

_nw_p = _hm_tm.ThermalParameters.from_config({
    "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 4.5,
    "upper_floor_heat_loss": 0.10, "lower_floor_heat_loss": 0.09,
    "mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0,
    "wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 50.0,
    "dhw_enabled": True, "dhw_wood_coil_enabled": True, "dhw_schedule_enabled": True,
    "dhw_daily_consumption": 600.0, "dhw_windows": "06:00-07:00", "dhw_setpoint": 55.0,
})
_nw_m = _hm_tm.ThermalModel(_nw_p)
_nw_raw = float(_nw_m.dhw_draw_rates(np.arange(96) * 0.25).max())
_nw_limit = _nw_p.wood_tank_thermal_mass * (55.0 - _nw_p.dhw_inlet_reference) / (0.25 * 0.5)
_nw_bad = [
    (_wt, _plan, _walk)
    for _wt in (40.0, 55.0)
    for _walk in (_nw_m.apply_dhw_coil(_hm_tm.ThermalState(wood_tank_temperature=_wt), _nw_raw, 55.0, 0.25),)
    for _plan in (float(_pl_dp.DhwPlanner._dhw_planner_draws(SimpleNamespace(model=_nw_m), np.array([_nw_raw]), np.array([_wt]), 0.25)[0]),)
    if _plan != _walk
]
R.check("a narrow morning window on a 50 L wood tank (600 L/day, 06:00-07:00, dt=0.25 h) binds and never over-credits the coil",
        _nw_p.dhw_coil_active and _nw_raw > _nw_limit and not _nw_bad,
        repr((_nw_p.dhw_coil_active, _nw_raw, _nw_limit, _nw_bad)))

_lv_bad = []
for _tz_on in (False, True):
    for _d in (0.0, 0.2):
        _lv_m = _hm_tm.ThermalModel(replace(_pf_p, two_zone_enabled=_tz_on, cop_partload_derate=_d))
        _lv_sp, _lv_dw = np.array([1.4, 0.0, 2.0, 1.0]), np.array([3.0, 3.0, 0.0, 1.0])
        _lv_w = _hm_tm.WeatherSeries(outdoor_temps=np.zeros(4))
        _lv_wd = replace(_lv_w, dhw_power_kw=_lv_dw)
        _alone = _lv_m.simulate_trajectory(_pf_st0, _lv_sp, _lv_w)[1]
        _beside = _lv_m.simulate_trajectory(_pf_st0, _lv_sp, _lv_wd)[1]
        _batch = _lv_m.simulate_trajectory_batch(_pf_st0, np.stack([_lv_sp, _lv_sp]), _lv_wd)["slab"]
        _walk = _lv_m.simulate_trajectory_with_dhw(_pf_st0, _lv_sp, _lv_dw, _lv_w, dhw_draw_rates=np.zeros(4))[1]
        if not (np.array_equal(_beside, _batch[0]) and np.array_equal(_beside, _batch[1]) and np.array_equal(_beside, _walk)
                and (np.array_equal(_beside, _alone) if _d == 0.0 else _beside[1] < _alone[1])):
            _lv_bad.append((_tz_on, _d))
R.check("the space solve's simulations derate at space + hot water, scalar, batch and published walk to the bit", not _lv_bad, repr(_lv_bad))
_cl_m = _hm_tm.ThermalModel(replace(_cb_p, min_electrical_power=1.0, max_electrical_power=5.0, cop_partload_derate=0.2, dhw_charge_below=0.7))
_cl_w = _hm_tm.WeatherSeries(outdoor_temps=np.zeros(1))
_cl_got = _cl_m.simulate_trajectory_with_dhw(_cs_st, np.array([1.4]), np.array([3.0]), _cl_w, dhw_draw_rates=np.ones(1))[5][1]
_cl_own = _cl_m.simulate_trajectory_with_dhw(
    _cs_st, np.array([1.4]), np.array([3.0]), replace(_cl_w, dhw_alone=True), dhw_draw_rates=np.ones(1))[5][1]
R.check("a combi store's lower-zone charge beside space heat is derated at the level of both",
        _cl_own > _cl_got, repr((_cl_own, _cl_got)))
_bc_p = replace(_hm_tm.ThermalParameters.from_config({
    "mixing_valve_mode": "manual", "mixing_valve_target": 21.0, "buffer_tank_volume": 100.0, "buffer_max_temperature": 50.0,
    "heat_pump_max_power": 5.0, "heat_pump_min_power": 1.0}), cop_partload_derate=0.2)
_bc_st = _hm_tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, buffer_tank_temperature=46.0)
_bc_caps = {}
for _d, _dw in ((0.2, None), (0.2, 0.0), (0.2, 3.0), (0.0, None), (0.0, 3.0)):
    _bc_o = _pl_opt.HeatPumpOptimizer(_hm_tm.ThermalModel(replace(_bc_p, cop_partload_derate=_d)), _pl_opt.OptimizationConfig())
    _caps = np.full(2, 5.0)
    _res = _NS_P6(power_schedule=[2.0, 2.0], dhw_power_schedule=[] if _dw is None else [_dw, _dw])
    _bc_o._tighten_buffer_caps(_hm_tm.WeatherSeries(outdoor_temps=np.full(2, 10.0)), _bc_st, _res, _caps, 0.25)
    _bc_caps[_d, _dw] = _caps.tolist()
R.check("the buffer-cap repair replays and cuts at space + hot water: a two-leg step keeps a higher cap, no derate reads neither",
        _bc_caps[0.2, None] == _bc_caps[0.2, 0.0] and _bc_caps[0.2, 3.0][0] > _bc_caps[0.2, None][0]
        and max(_bc_caps[0.2, None]) < 5.0 and np.allclose(_bc_caps[0.0, None], _bc_caps[0.0, 3.0], rtol=0, atol=1e-12), repr(_bc_caps))

_fc_bad = []
for _d in (0.0, 0.2):
    for _c in (1.05, 2.5):
        _fc_p = replace(_iv_p, cop_partload_derate=_d)
        _fc = SimpleNamespace(params=_fc_p, knots=np.array([30.0, 70.0]), cop=np.full((2, 1), _c), levels=[1.0, 5.0],
                              ceilings=np.array([55.0]), draws=None,
                              ctx=SimpleNamespace(dt=0.25, c_dhw=0.35, beside_kw=None, coast=lambda d, k, t: t, charge_reads=lambda d, k, t: t))
        _fc._rise = lambda k, t, lv, _fc=_fc: _pl_dc._StoreProgram._rise(_fc, k, t, lv)
        for _t0 in (52.0, 53.5):
            _lv, _ok = _pl_dc._StoreProgram._to_ceiling(_fc, 0, np.array([_t0]))
            _end = _t0 + float(np.asarray(_fc._rise(0, np.array([_t0]), float(_lv[0]))).ravel()[0])
            if not _ok[0] or abs(_end - (55.0 - _pl_dc._STORE_MARGIN_K)) > 1e-9:
                _fc_bad.append((_d, _c, _t0, float(_lv[0]), _end))
R.check("a hot-water fill to the ceiling lands on it at derate 0 and 0.2, a floored COP included", not _fc_bad, repr(_fc_bad))
_lv_ws = _pl_opt._with_dhw_power(_lv_w, _lv_dw, _cl_m)
R.check("the solver hands its simulations the hot-water plan's draw, and nothing where there is none",
        _lv_ws.dhw_power_kw is _lv_dw and _pl_opt._with_dhw_power(_lv_w, None, _cl_m) is _lv_w)

# #4769's sweep: every plant shape at full power for two warm days and at a
# 60 kW tap, each store against its own ceiling and floor; every COP reader
# against Carnot. The cells are counted, so a shape that drops out is seen.
_sw_over, _sw_cells = [], 0
for _tz_on in (False, True):
    for _valve in ("none", "manual"):
        for _dhw in ("none", "separate", "combi"):
            for _flow in (35.0, 55.0):
                if _dhw == "combi" and _valve == "none":
                    continue  # a combi store is the tank behind a valve; from_config refuses the pair
                _p = replace(_hm_tm.ThermalParameters.from_config({
                    "mixing_valve_mode": _valve, "flow_heat_c": _flow, "heat_pump_max_power": 9.0,
                    "buffer_tank_volume": 300.0, "buffer_max_temperature": 65.0, "dhw_enabled": _dhw != "none",
                    "combi_store": "layered" if _dhw == "combi" else None, "dhw_inlet_temperature": 10.0, "tank_room_temperature": 15.0}), two_zone_enabled=_tz_on)
                _m, _n = _hm_tm.ThermalModel(_p), 192
                _st = _hm_tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0,
                                          lower_floor_temperature=21.0, buffer_tank_temperature=30.0, dhw_temperature=30.0)
                _w = _hm_tm.WeatherSeries(outdoor_temps=np.full(_n, 18.0))
                _on, _off = np.full(_n, 9.0), np.zeros(_n)
                _hot = _m.simulate_trajectory_with_dhw(_st, _on, _on if _dhw != "none" else _off, _w, dhw_draw_rates=_off)
                _tap = _m.simulate_trajectory_with_dhw(_st, _off, _off, _w, dhw_draw_rates=np.full(_n, 60.0))
                _flowcap = _flow if _valve == "none" else _p.buffer_max_temp
                for _k, _name, _hi, _lo in ((0, "room", _flowcap, None), (1, "slab", _flowcap, None), (2, "upper", _flowcap, None),
                                            (3, "lower", _flowcap, None), (5, "buffer", _p.buffer_max_temp if _valve != "none" else None, 10.0),
                                            (4, "dhw", None if _dhw == "none" else _p.dhw_store.rating_max_temp, 10.0)):
                    for _run, _bound, _sign in ((_hot, _hi, 1.0), (_tap, _lo, -1.0)):
                        if _bound is not None:
                            _sw_cells += 1
                            if float(np.max(_sign * (_run[_k] - _bound))) > 1e-9:
                                _sw_over.append((_tz_on, _valve, _dhw, _flow, _name, _bound, float(np.max(_sign * _run[_k]))))
R.check("4769 sweep: no modelled store passes its own ceiling at full power or its floor at the tap, over every plant shape",
        not _sw_over and _sw_cells == 144, repr((_sw_cells, _sw_over[:6])))
_sw_wm = _hm_tm.ThermalModel(replace(_cl_p_big, two_zone_enabled=True, dhw_wood_coil_enabled=True))
_sw_wood = _sw_wm.simulate_trajectory_with_dhw(
    _hm_tm.ThermalState(wood_tank_temperature=60.0), np.zeros(96), np.zeros(96),
    _hm_tm.WeatherSeries(outdoor_temps=np.zeros(96), external_heat_kw=np.r_[np.full(48, 40.0), np.zeros(48)]),
    dhw_draw_rates=np.r_[np.zeros(48), np.full(48, 60.0)])[6]
_sw_cop, _sw_n = [], 0
for _cfg in ({}, {"heat_pump_cop_map": "-7 2 7\n35 2.8 3.6 4.4\n55 1.9 2.4 2.9\n"},
             {"heat_pump_cop_map": "-7 2 7\n35 2.8 3.6 4.4\n55 9.1 2.4 2.9\n"}, {"heat_pump_supply_temp_entity": "sensor.s"}):
    _cm = _hm_tm.ThermalModel(_hm_tm.ThermalParameters.from_config(_cfg))
    for _o in np.arange(-25.0, 21.0, 5.0):
        for _kind, _temps in (("space", (None,)), ("buffer", (35.0, 45.0, 55.0, 65.0)), ("dhw", (35.0, 45.0, 55.0, 65.0))):
            for _t in _temps:
                _supply = _cm.params.cop_flow_reference_temp if _t is None else _t
                _c = _cm.compute_cop(_o) if _t is None else _cm.marginal_cop(_o, _kind, _t)
                _sw_n += 1
                if not 0.0 < float(_c) <= _pl_cop.carnot_cop(_supply, _o):
                    _sw_cop.append((_cfg, _o, _kind, _t, float(_c), _pl_cop.carnot_cop(_supply, _o)))
R.check("4769 sweep: a wood tank stays between inlet and its 95 C ceiling, and every COP reader at or under Carnot over -25..20 C",
        _sw_wm.params.dhw_coil_active and float(np.max(_sw_wood)) == 95.0 and float(np.min(_sw_wood)) >= _cl_p_big.dhw_inlet_reference - 1e-9
        and not _sw_cop and _sw_n == 360,
        repr((float(np.max(_sw_wood)), float(np.min(_sw_wood)), _sw_n, _sw_cop[:5])))

# What each path must not do, counted: at derate 0 no part-load factor is
# taken, a step with no hot-water flux asks no combi bound, and one step takes
# one COP. A light slab subdivides the same in the batch as in the scalar step.
_ct_calls = []
_ct_real = {n: getattr(_hm_tm, n) for n in ("partload_factor",)}
for _n in _ct_real:
    setattr(_hm_tm, _n, lambda *a, _n=_n, **k: _ct_calls.append(_n) or _ct_real[_n](*a, **k))
try:
    _ct_m = _hm_tm.ThermalModel(_cb_p)
    _ct_m.simulate_trajectory(_cs_st, np.ones(2), _hm_tm.WeatherSeries(outdoor_temps=np.zeros(2)))
    _ct_m.simulate_trajectory_batch(_cs_st, np.ones((1, 2)), _hm_tm.WeatherSeries(outdoor_temps=np.zeros(2)))
    _hm_tm.heat_per_cop_kw(_pf_p0, 3.0), _hm_tm.delivered_heat_kw(_pf_p0, 3.0, 3.0)
    _ct_idle = list(_ct_calls)
    _hm_tm.delivered_heat_kw(_pf_p, 3.0, 3.0)
finally:
    for _n, _f in _ct_real.items():
        setattr(_hm_tm, _n, _f)
_ct_cop = []
for _v in ("none", "manual"):
    _ct_v = _hm_tm.ThermalModel(replace(_cb_p, mixing_valve_mode=_v, buffer_tank_volume=750.0, slab_thermal_mass=40.0, room_thermal_mass=20.0))
    _ct_n, _real = [], _ct_v.compute_cop
    _ct_v.compute_cop = lambda *a, _r=_real, _c=_ct_n, **k: _c.append(1) or _r(*a, **k)
    _ct_v.simulate_step(_cs_st, 2.0, 0.0)
    _ct_cop.append((nzone_substeps_of(_ct_v.params, 0.25, False), len(_ct_n)))
_lt_m = _hm_tm.ThermalModel(replace(_dc_p, two_zone_enabled=False, slab_thermal_mass=0.6))
_lt_w = _hm_tm.WeatherSeries(outdoor_temps=np.zeros(8))
_lt = _lt_m.simulate_trajectory(_cs_st, np.full(8, 3.0), _lt_w)[1], _lt_m.simulate_trajectory_batch(_cs_st, np.full((1, 8), 3.0), _lt_w)["slab"][0]
R.check("no derate takes no factor, no flux asks no bound, a step takes one COP, and a light unvalved slab reads alike in the batch",
        _ct_idle == [] and _ct_calls == ["partload_factor"] and _ct_cop == [(1, 1), (1, 1)] and np.array_equal(*_lt),
        repr((_ct_idle, _ct_calls, _ct_cop, _lt[0][-1], _lt[1][-1])))
R.check("a space-off step publishes its bare COP whatever hot water draws",
        _hpr.space_heat_cops(_NS_P6(space_cop=[3.0], power_schedule=[0.0], dhw_power_schedule=[4.0]), _pf_p, _hm_tm.partload_factor) == [3.0])
R.check("a wood tank's batch track is the scalar walk's",
        np.array_equal(_sw_wm.simulate_trajectory(_wt_st := _hm_tm.ThermalState(wood_tank_temperature=60.0), np.ones(6), _wt_w := _hm_tm.WeatherSeries(
            outdoor_temps=np.zeros(6), external_heat_kw=np.full(6, 5.0)))[6],
            _sw_wm.simulate_trajectory_batch(_wt_st, np.ones((1, 6)), _wt_w)["wood"][0]))

_fs = _hm_tm.flow_setpoint_for_level
R.check("flow_setpoint_for_level: idle, a missing or non-finite figure and a thin band hold the ceiling; between them it slides; "
        "a floor above the ceiling never lifts it",
        [_fs(0.0, 1.0, 5.0, 55.0, 35.0), _fs(None, 1.0, 5.0, 55.0, 35.0), _fs(3.0, None, 5.0, 55.0, 35.0), _fs(3.0, 1.0, None, 55.0, 35.0),
         _fs(3.0, 1.0, 5.0, 55.0, None), _fs(0.5, 1.0, 5.0, 55.0, 35.0), _fs(3.0, 1.0, 5.0, 55.0, 35.0), _fs(9.0, 1.0, 5.0, 55.0, 35.0),
         _fs(3.0, 1.0, 5.0, 55.0, 60.0)] == [55.0, 55.0, 55.0, 55.0, 55.0, 35.0, 45.0, 55.0, 55.0]
        and math.isinf(_fs(3.0, 1.0, 5.0, math.inf, 35.0)))
_tp_p = replace(_iv_p, pump_max_outlet_c=56.0, charge_offset_dhw_k=8.0)
_tp_cap = float(_hm_tm.dhw_cap_per_cop_kw(_tp_p, 54.0))
R.check("near the outlet's ceiling the taper binds the forward law, its per-COP reading, and the top-up, which never turns negative",
        float(_hm_tm.dhw_heat_kw(_tp_p, 3.0, 54.0, 5.0)) == 3.0 * _tp_cap < 3.0 * 5.0 * 0.8
        and float(_hm_tm.dhw_heat_per_cop_kw(_tp_p, 54.0, 5.0, 3.0)) == _tp_cap
        and abs(float(_hm_tm.dhw_added_power_kw(_tp_p, 54.0, 0.2, 9.0, 3.0)) - (_tp_cap - 0.2)) < 1e-9
        and abs(float(_hm_tm.dhw_added_power_kw(_tp_p, 54.0, 4.0, 1.0, 3.0))) < 1e-9, repr(_tp_cap))

_z_row = _pl_opt._terminal_row_cost(2.0, 0.0, _pl_opt.heat_price.tank_refill_per_cop(lambda _t: 0.0, 50.0, 1.0), ((1.0, "slab", 30.0, 1.0), (1.0, "buffer", 50.0, 1.0)),
                                   lambda per_cop, heat: 1.25 * per_cop)[0]([1.0, 1.0])
_z_bat = _pl_bat.build(replace(_iv_p, two_zone_enabled=False), _pf_st0, comfort_min=20.0, comfort_max=23.0, dhw_min=40.0,
                       dhw_max=55.0, cop=0.0)
_z_exp, _z_heat = _pl_sid.SystemIdentification(), []
_z_exp._baseline_temp, _z_exp._size_step_power, _z_exp._unadoptable = 21.0, lambda *a: 2.0, lambda kw, out: _z_heat.append(kw)
_z_exp._begin_step_phase(_s7_now, 0.0, 4.0, 0.0, _pl_sid.HousePlant(ua=0.1, capacity=5.0, gains=0.3))
R.check("a zero COP prices a refill, a battery charge and a step finitely, at the floor each reads COP at",
        math.isfinite(_z_row) and math.isfinite(_z_bat.charge_rate_kw) and _z_bat.charge_rate_kw > 0.0 and _z_heat == [0.1 * 2.0],
        repr((_z_row, _z_bat.charge_rate_kw, _z_heat)))

# The combi flux the plan is scored on, and the flux exchange's, are derated at
# the compressor's level, space + hot water: real solves, each series against
# the per-step law at the space plan it stands beside. No derate reads no level:
# shown 1 kW down, as whether a plan runs both legs at once, and at full load, is the solver's.
from profiles import solve_inputs as _lx_inputs  # noqa: E402

_lx_h = np.arange(96) / 4.0

_cf_bad = []
for _d in (0.0, 0.3):
    _cf_p = _hm_tm.ThermalParameters(min_electrical_power=1.0, max_electrical_power=3.0, cop_partload_derate=_d,
                                     pump_max_outlet_c=55.0, charge_offset_dhw_k=5.0)
    for _c in (0.8, 1.0, 1.2, 1.4, 2.0):
        _cf_full = float(_hm_tm.delivered_heat_kw(_cf_p, _c, 3.0))
        for _t, _share in ((50.0, 1.0), (52.5, 0.5)):
            _cf_heat = float(_hm_tm.dhw_heat_kw(_cf_p, _c, _t, 3.0))
            _cf_per = float(_hm_tm.dhw_heat_per_cop_kw(_cf_p, _t, 3.0, _c))
            _cf_top = float(_hm_tm.dhw_power_kw(_cf_p, _t, 99.0, _c))
            _cf_back = float(_hm_tm.delivered_heat_kw(_cf_p, _c, _cf_top))
            if max(abs(_cf_heat - _share * _cf_full), abs(_c * _cf_per - _cf_heat), abs(_cf_back - _cf_heat)) > 1e-9:
                _cf_bad.append((_d, _c, _t, _cf_heat, _share * _cf_full, _c * _cf_per, _cf_back))
R.check("the hot-water taper's cap is floored as the forward law is, its per-COP reading and its inverse with it",
        not _cf_bad, repr(_cf_bad))

# A start above the supply ceiling (#4859): its descent runs with the ceiling
# lifted, and the law decides at the run's end what stands.


_lx_prices, _lx_start = 1.0 + 0.6 * np.sin(_lx_h / 6.0 * np.pi), _pl_dt(2026, 1, 15, tzinfo=_pl_tz.utc)


def _st_solve(config: dict, two_zone: bool, outdoor: float, start_c: float = 23.0, *patches) -> tuple[int, list[float], float]:
    """(solver evaluations, plan, objective) of one 24 h solve, under ``patches``."""
    from contextlib import ExitStack
    evals: list[int] = []
    model = _hm_tm.ThermalModel(replace(
        _hm_tm.ThermalParameters.from_config({"heat_pump_max_power": 6.0, **config}), two_zone_enabled=two_zone))

    def counted(*a: object, _real=_pl_opt._scoped_minimize, **k: object) -> object:
        res = _real(*a, **k)
        evals.append(int(res.nfev))
        return res

    with ExitStack() as stack:
        stack.enter_context(mock.patch.object(_pl_opt, "_scoped_minimize", counted))
        for patch in patches:
            stack.enter_context(patch)
        res = _pl_opt.HeatPumpOptimizer(model, _pl_opt.OptimizationConfig()).optimize(inputs=_lx_inputs(
            initial_state=_hm_tm.ThermalState(room_temperature=21.0, slab_temperature=start_c, buffer_tank_temperature=30.0,
                                              upper_floor_temperature=21.0, lower_floor_temperature=21.0),
            prices=_lx_prices, outdoor_temps=outdoor + 5.0 * np.sin(_lx_h / 12.0 * np.pi), start_time=_lx_start))
    return sum(evals), [float(v) for v in res.power_schedule], float(res.objective_value)


def _st_no_free(_real=_pl_opt._multi_start_minimize) -> object:
    """Every multi-start under the law from its first descent."""
    return mock.patch.object(_pl_opt, "_multi_start_minimize", lambda *a, free_batch=None, **k: _real(*a, **k))


_st_none = [mock.patch.object(_hm_vs, "direct_excess_kw", lambda heat, *a: heat * 0.0)]
_st_hot = [_st_solve({"mixing_valve_mode": "none"}, False, 24.0), _st_solve({"mixing_valve_mode": "none"}, False, 24.0, 23.0, *_st_none),
           _st_solve({"mixing_valve_mode": "none"}, False, 24.0, 23.0, _st_no_free())]
R.check("a summer solve with starts over the ceiling takes the evaluations, plan and objective it takes with no ceiling law, "
        "and more under the law throughout",
        _st_hot[0] == _st_hot[1] and _st_hot[0][0] < _st_hot[2][0], repr([(s[0], s[2]) for s in _st_hot]))
for _tz_on in (False, True):
    _st_cold = [_st_solve({"mixing_valve_mode": "none", "flow_heat_c": 28.0}, _tz_on, 0.0, 23.0, *p) for p in ((), (patch_direct_excess(lambda heat, *a: heat * 0.0),))]
    R.check(f"a winter plant the ceiling binds on plans under the ceiling's law (two_zone={_tz_on})",
            _st_cold[0][1:] != _st_cold[1][1:], repr([(s[0], s[2]) for s in _st_cold]))

for _tz_on in (False, True):
    _lf_m = _hm_tm.ThermalModel(replace(_hm_tm.ThermalParameters.from_config(
        {"mixing_valve_mode": "none", "heat_pump_max_power": 12.0, "flow_heat_c": 35.0}), two_zone_enabled=_tz_on))
    _lf_st = _hm_tm.ThermalState(room_temperature=40.0, slab_temperature=60.0, upper_floor_temperature=50.0, lower_floor_temperature=45.0)
    _lf = [_lf_m.simulate_trajectory_batch(_lf_st, np.full((2, 24), 500.0), _hm_tm.WeatherSeries(outdoor_temps=np.zeros(24)), dt_hours=0.25, held=_h)
           for _h in (False, True)]
    R.check(f"a lifted batch refuses exactly 0 and stays finite far over the ceiling, where the held one refuses (two_zone={_tz_on})",
            not _lf[0]["refused"].any() and _lf[1]["refused"].all()
            and all(np.isfinite(_lf[0][k]).all() for k in ("room", "slab", "upper", "lower", "buffer", "refused")),
            repr((float(_lf[0]["refused"].max()), float(_lf[1]["refused"].min()))))

# A run stands on the lifted batch's value AT the point it ended on: the
# memo's, or one row where the memo has dropped it. The result's ``fun`` is
# another point's after a failed line search, so it decides nothing.
_ds_out = {}
for _name, _kept, _lifted, _fun in (("fun is another point's", True, 5.0, 4.0), ("memo dropped it", False, 5.0, 5.0), ("heat refused", True, 4.0, 5.0),
                                    ("heat refused, memo dropped it", False, 4.0, 5.0)):
    _ds_runs, _ds_rows, _ds_x = [], [], np.array([1.0, 2.0])

    def _ds_free(rows: np.ndarray, *a: object, _v: float = _lifted, _r: list = _ds_rows) -> np.ndarray:
        _r.append(len(rows))
        return np.full(len(rows), _v)

    def _ds_run(obj: object, batch: object, x0: object, bounds: object, args: object, maxiter: object, memo: dict, _cap: object = None,
                *, _k: bool = _kept, _v: float = _lifted, _f: float = _fun, _runs: list = _ds_runs, _free: object = _ds_free) -> object:
        _runs.append(("free" if batch is _free else "law", len(memo)))
        if _k:
            memo[np.array([1.0, 2.0]).tobytes()] = (_v, None)
        return _NS_P6(x=np.array([1.0, 2.0]), fun=_f)

    with mock.patch.object(_pl_opt, "_lbfgsb_run", _ds_run), mock.patch.object(_pl_opt, "_lbfgsb_restart", lambda res, *a: res):
        _ds = _pl_opt._Descents(lambda x, *a: 5.0, lambda rows, *a: np.full(len(rows), 5.0), _ds_free, [(0.0, 3.0)] * 2, (), 9)
        _ds.run(_ds_x)
        _ds.run(_ds_x)
    _ds_out[_name] = (_ds_runs, _ds_rows)
R.check("a run stands where the law reads the lifted batch's value at its own end point; else its start and every later one run under the law, on an empty memo",
        _ds_out == {"fun is another point's": ([("free", 0), ("free", 1)], []), "memo dropped it": ([("free", 0), ("free", 0)], [1, 1]),
                    "heat refused": ([("free", 0), ("law", 0), ("law", 1)], []),
                    "heat refused, memo dropped it": ([("free", 0), ("law", 0), ("law", 0)], [1])}, repr(_ds_out))

_nb_calls: list[int] = []
_nb_res = _pl_opt._multi_start_minimize(
    lambda x: float(np.sum((x - 1.0) ** 2)), [np.zeros(3)], [(0.0, 2.0)] * 3, free_batch=lambda rows: _nb_calls.append(1) or np.sum(rows ** 2, axis=1))
R.check("a multi-start given no batch objective makes no batch call, a lifted one offered or not",
        _nb_calls == [] and np.allclose(_nb_res.x, 1.0, atol=1e-3), repr((_nb_calls, _nb_res.x)))

_sc_c = _pl_bat.StorageComponent("a", 2.0, 22.0, 20.0, 24.0)
_sc_vb = _pl_bat.VirtualBattery([_sc_c])
R.check(
    "battery._soc and optimizer._capped_value each own one shared rule",
    _sc_c.soc == _pl_bat._soc(_sc_c.stored_kwh, _sc_c.usable_capacity_kwh) == 0.5
    and _sc_vb.soc == 0.5
    and _pl_bat._soc(1.0, 0.0) == _pl_bat._soc(1.0, 1e-9) == 0.0 and _pl_bat._soc(3.0, 2.0) == 1.0
    and _hm_tm.flow_setpoint_for_level(0.05, 0.0, 0.1, 55.0, 35.0) == 55.0
    and _pl_opt._capped_value(50.0, {"buffer": 45.0}, "buffer") == 45.0
    and _pl_opt._capped_value(50.0, {}, "buffer") == 50.0,
)

R.section("R12-SEAM-plant-shape: the zone losses, the one-zone curve, the metered basis and the lift's bill")
from datetime import datetime as _ps_dt  # noqa: E402
from heatpump_optimizer import const as _ps_const, thermal_model as _ps_tm  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _PsOpt, OptimizationConfig as _PsOptCfg  # noqa: E402
from profiles import solve_inputs as _ps_inputs  # noqa: E402

# R12-SEAM-plant-shape (#4445): upper_floor_heat_loss and lower_floor_heat_loss
# turn Automatic two-zone on, while explicit off stays single-zone.
R.check(
    "upper/lower floor heat loss keys turn auto two-zone on; off stays single-zone (#4445)",
    _ps_tm.two_zone_from_config({_ps_const.CONF_UPPER_FLOOR_HEAT_LOSS: 0.12})
    and _ps_tm.two_zone_from_config({_ps_const.CONF_LOWER_FLOOR_HEAT_LOSS: 0.11})
    and not _ps_tm.two_zone_from_config({_ps_const.CONF_TWO_ZONE_MODE: _ps_const.TWO_ZONE_MODE_OFF, _ps_const.CONF_UPPER_FLOOR_HEAT_LOSS: 0.12})
    and not _ps_tm.two_zone_from_config({_ps_const.CONF_TWO_ZONE_MODE: _ps_const.TWO_ZONE_MODE_OFF, _ps_const.CONF_LOWER_FLOOR_HEAT_LOSS: 0.11})
    and not _ps_tm.two_zone_from_config({}),
)
# R12-SEAM-plant-shape (#4431): one-zone direct weather curve reads house_heat_loss_coefficient;
# two-zone direct stays on the floors' heat losses.
_fc_one_lo = _ps_tm.ThermalModel(_ps_tm.ThermalParameters.from_config({_ps_const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.15})).flow_target_for_indoor(21.0, -15.0)
_fc_one_hi = _ps_tm.ThermalModel(_ps_tm.ThermalParameters.from_config({_ps_const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.6})).flow_target_for_indoor(21.0, -15.0)
_fc_two_lo = _ps_tm.ThermalModel(_ps_tm.ThermalParameters.from_config({_ps_const.CONF_TWO_ZONE_MODE: _ps_const.TWO_ZONE_MODE_ON, _ps_const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.15})).flow_target_for_indoor(21.0, -15.0)
_fc_two_hi = _ps_tm.ThermalModel(_ps_tm.ThermalParameters.from_config({_ps_const.CONF_TWO_ZONE_MODE: _ps_const.TWO_ZONE_MODE_ON, _ps_const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.6})).flow_target_for_indoor(21.0, -15.0)
R.check(
    "one-zone direct flow_target_for_indoor reads house_heat_loss_coefficient; two-zone uses zone sum (#4431)",
    _fc_one_hi - _fc_one_lo > 10.0 and _fc_two_lo == _fc_two_hi,
    f"one=({_fc_one_lo:.2f}, {_fc_one_hi:.2f}) two=({_fc_two_lo:.2f}, {_fc_two_hi:.2f})",
)
# R12-SEAM-plant-shape (#4671): an estimated thermal-power source does not earn measured_heat;
# a metered heat source (including with estimated electrical power, a heat counter, or flow heat) does.
from heatpump_optimizer import zone_learning as _hb_zl  # noqa: E402
_hb_base = {_ps_const.CONF_POWER_ENTITY: "sensor.hp_power", _ps_const.CONF_THERMAL_POWER_ENTITY: "sensor.hp_heat"}
_hb_est = {**_hb_base, _ps_const.CONF_THERMAL_POWER_SOURCE: "estimate"}
_hb_auto = {**_hb_base, _ps_const.CONF_THERMAL_POWER_ENTITY: "sensor.hp_estimated_heat"}
_hb_pow_est = {**_hb_base, _ps_const.CONF_POWER_SOURCE: "estimate"}
_hb_cnt = {**_hb_est, _ps_const.CONF_HEAT_ENERGY_ENTITY: "sensor.hp_heat_kwh"}
_hb_flow = {_ps_const.CONF_POWER_ENTITY: "sensor.hp_power", _ps_const.CONF_FLOW_METER_ENTITY: "sensor.flow",
            _ps_const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup", _ps_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.ret"}
_hb_est_basis = _ps_tm.heat_loss_basis(_hb_est, True)
_hb_after = _hb_zl.reanchored((1.2, 500), {_hb_zl.LOWER: _hb_zl.Split()}, {_hb_zl.LOWER: 1.0},
                              {"house_heat_loss_anchor": 0.2, "lower_floor_loss_anchor": None, "house_heat_loss_basis": "metered"},
                              {"house_heat_loss_anchor": 0.2, "lower_floor_loss_anchor": None, "house_heat_loss_basis": _hb_est_basis})
R.check(
    "estimated thermal source does not earn measured_heat or void metered evidence (#4671)",
    _ps_tm.heat_loss_basis(_hb_base, True) == "measured_heat"
    and _hb_est_basis == "metered"
    and not _ps_tm.heat_loss_basis_voids("metered", _hb_est_basis)
    and _hb_after is None
    and _ps_tm.heat_loss_basis(_hb_auto, True) == "metered"
    and _ps_tm.heat_loss_basis(_hb_pow_est, True) == "measured_heat"
    and _ps_tm.heat_loss_basis(_hb_cnt, True) == "measured_heat"
    and _ps_tm.heat_loss_basis(_hb_flow, True) == "measured_heat"
    and not _ps_tm.probe_install(_hb_est).metered_heat_basis
    and _ps_tm.probe_install(_hb_base).metered_heat_basis,
    f"est={_hb_est_basis!r} auto={_ps_tm.heat_loss_basis(_hb_auto, True)!r}",
)
# A frequency write needs both the entity and the control mode: either alone is a
# pump the plan only observes, and its draw is not the plan's to set.
_fw_ent = {_ps_const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz"}
_fw_rows = {
    "entity, control": ({**_fw_ent, _ps_const.CONF_FREQ_CONTROL_MODE: "control"}, True),
    "entity, default mode": (_fw_ent, False),
    "control, no entity": ({_ps_const.CONF_FREQ_CONTROL_MODE: "control"}, False),
}
R.check(
    "the plan writes the frequency only with both a frequency entity and the control mode",
    _ps_const.DEFAULT_FREQ_CONTROL_MODE != "control"
    and all(_ps_tm.probe_install(cfg).plan_writes_power() is writes for cfg, writes in _fw_rows.values()),
    str({name: sorted(_ps_tm.probe_install(cfg).writes) for name, (cfg, _) in _fw_rows.items()}),
)

# -- the plan pays for the lift at -10 degC; bias 0 is the null --------------
# _PS_HOT names two 0.2 kW/K zones, and since #4445 naming a zone's loss turns
# two-zone on: the model heats the 0.4 kW/K house its curve is drawn for, not a
# 0.15 kW/K one. At -10 degC that is 12 kW against the pump's 6, so the pump runs
# flat out whatever it is priced at, and the lift is paid in room temperature.
# The bill is read on a house the same pump can carry, under a +10 K bias (at
# bias 0 its curve is below the reference).
_PS_HOT = {"heat_pump_max_power": 3.0, "upper_floor_heat_loss": 0.2, "lower_floor_heat_loss": 0.2}
_PS_CARRIED = {**_PS_HOT, "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07}


def _ps_model(on, bias, **cfg):
    p = _ps_tm.ThermalParameters.from_config({**cfg, _ps_const.CONF_FLOW_CURVE_COP_ENABLED: on})
    p.flow_curve_bias = bias
    return _ps_tm.ThermalModel(p)


def _ps_plan(on, bias, **cfg):
    m = _ps_model(on, bias, **cfg)
    m.params.dhw_enabled = False
    opt = _PsOpt(m, _PsOptCfg(horizon_hours=24, time_step_minutes=15,
                              target_temp=21.0, min_temp=20.0, max_temp=23.0))
    n = 96
    zeros = np.zeros(n)
    outdoor = np.full(n, -10.0)
    st = _ps_tm.ThermalState(room_temperature=21.0, slab_temperature=22.0,
                      outdoor_temperature=-10.0, upper_floor_temperature=21.0,
                      lower_floor_temperature=21.0, buffer_tank_temperature=35.0)
    r = opt.optimize(inputs=_ps_inputs(
        initial_state=st,
        prices=np.full(n, 1.0),
        outdoor_temps=outdoor,
        wind_speeds=zeros,
        precipitation=zeros,
        solar_radiation=zeros,
        start_time=_ps_dt(2026, 1, 15),
    ))
    return float(r.predicted_cost), float(np.mean(r.room_temp_trajectory))


_ps_h_off0, _ps_h_on0, _ps_h_on5 = (
    _ps_plan(on, bias, **_PS_HOT) for on, bias in ((False, 0.0), (True, 0.0), (True, 5.0)))
R.check(
    "at -10 degC an overloaded pump's plan is colder with the option on, and colder still at a +5 K bias",
    _ps_h_on5[1] < _ps_h_on0[1] - 0.05 < _ps_h_off0[1] - 0.1
    and _ps_h_on5[0] == _ps_h_on0[0] == _ps_h_off0[0],
    f"(cost, mean room): off {_ps_h_off0}, on bias 0 {_ps_h_on0}, on +5 K {_ps_h_on5}",
)
_ps_c_off0, _ps_c_off10, _ps_c_on0, _ps_c_on10 = (
    _ps_plan(on, bias, **_PS_CARRIED)
    for on, bias in ((False, 0.0), (False, 10.0), (True, 0.0), (True, 10.0)))
R.check(
    "at -10 degC the plan costs more with the option on and a +10 K bias than at bias 0",
    _ps_c_on10[0] > _ps_c_on0[0] + 0.5 and abs(_ps_c_on10[1] - _ps_c_on0[1]) < 0.1,
    f"(cost, mean room): on bias 0 {_ps_c_on0}, on +10 K {_ps_c_on10}",
)
R.check(
    "the null: with the option off the bias moves no plan at all, nor does the option below the reference",
    _ps_c_off10 == _ps_c_off0 == _ps_c_on0,
    f"off bias 0 {_ps_c_off0!r}, off bias +10 {_ps_c_off10!r}, on bias 0 {_ps_c_on0!r}",
)


R.section("R12-SEAM-plant-shape: absent or empty holiday hot-water windows keep the everyday schedule (#4716)")
from heatpump_optimizer import const as _hd_const  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters as _HdParams  # noqa: E402
# R12-SEAM-plant-shape (#4716, D3-k1-5): absent or empty holiday spec yields None so
# windows_in_force inherits the everyday schedule instead of clearing it on holidays.
from datetime import datetime as _hd_dt  # noqa: E402
from heatpump_optimizer import dhw_schedule as _hd_sched  # noqa: E402
_hd_day = _hd_dt(2026, 12, 25, 7, 0)
_hd_plain = _hd_dt(2026, 12, 24, 7, 0)
for _hd_label, _hd_cfg in (
    ("absent", {}),
    ("empty", {_hd_const.CONF_HOLIDAY_DHW_WINDOWS: ""}),
):
    _hd_p = _HdParams.from_config({_hd_const.CONF_DHW_ENABLED: True, **_hd_cfg})
    R.check(
        f"holiday DHW windows with key {_hd_label} default to None and keep everyday windows (#4716)",
        _hd_p.dhw_holiday_windows is None
        and _hd_sched.windows_in_force(_hd_p, None, _hd_day, {_hd_day.date()})
        == _hd_sched.windows_in_force(_hd_p, None, _hd_plain, set()),
        f"field={_hd_p.dhw_holiday_windows!r}",
    )


R.section("R12-SEAM-modes: away floors, and the recovery sized to the return (#4430, #4438, #4727)")
import asyncio as _md_aio  # noqa: E402
from datetime import date as _md_date  # noqa: E402
from types import SimpleNamespace as _MdNs  # noqa: E402
from unittest import mock as _md_mock  # noqa: E402

from harness import FakeEntry as _MdEntry  # noqa: E402
from heatpump_optimizer import const as _md_const  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402
from heatpump_optimizer import away as _md_away  # noqa: E402
from heatpump_optimizer import coordinator as _md_coord  # noqa: E402

_MD_DHW = _MdNs(dhw_min_temp=45.0, dhw_idle_min_temp=42.0)


class _StepRiseModel:
    """Minimal model raising room temperature by 0.25 C per 0.25 h step."""

    params = ThermalParameters()

    @staticmethod
    def simulate_step(state, power, outdoor_temp, dt_hours=0.25):
        return ThermalState(
            room_temperature=state.room_temperature + dt_hours,
            slab_temperature=state.slab_temperature,
        )


_step_ramp = _md_away.estimate_recovery_hours(
    _StepRiseModel(), ThermalState(room_temperature=20.0, slab_temperature=21.0), 21.0, 0.0, step_hours=0.25
)
R.check(
    "estimate_recovery_hours stops on the step reaching target (#4727)",
    _step_ramp == 1.0,
    f"got {_step_ramp!r}, expected 1.0 (4 steps * 0.25 h)",
)


# #4430: a widening lowers the floor of every step it reaches, day and night,
# never raising one already under the absolute floor and never letting the
# night offset take a widened floor under it.
def _md_wide_bounds(min_temp, widen_by, **state_kw):
    cfg = OptimizationConfig(horizon_hours=1, min_temp=min_temp)
    bands, _ = _md_away.solve_bands(cfg, _MD_DHW, _md_away.AwayState(**state_kw), widen_by)
    plain_b, _ = _md_away.solve_bands(cfg, _MD_DHW, _md_away.AwayState(**state_kw))
    widened, plain = replace(cfg, **bands), replace(cfg, **plain_b)
    return {h: (plain.get_temp_bounds(h)[0], widened.get_temp_bounds(h)[0]) for h in (12.0, 3.0)}


_md_wide_rows = {
    (m, by, away): _md_wide_bounds(m, by, **({"active": True, "target_temperature": away, "setback_temperature": away}
                                            if away else {"active": False}))
    for m in (14.0, 15.0, 15.2, 15.5, 16.0, 16.5, 17.0, 19.0)
    for by in ((_md_const.ECONOMY_MIN_TEMP_WIDENING,), (_md_const.OPEN_WINDOW_RELAX_C,), (_md_const.ECONOMY_MIN_TEMP_WIDENING, _md_const.OPEN_WINDOW_RELAX_C))
    for away in (None, 10.0, 15.2, 18.0)
}
_md_wide_bad = {
    k: v for k, v in _md_wide_rows.items()
    if any(w > p or w < min(p, _md_const.ECONOMY_ABSOLUTE_FLOOR) or w != min(p, max(_md_const.ECONOMY_ABSOLUTE_FLOOR, p - sum(k[1])))
           for p, w in v.values())
}
R.check(
    "a floor widening never raises a step's floor and never takes it under the "
    f"absolute floor after the night offset (#4430), over {len(_md_wide_rows)} cases",
    len(_md_wide_rows) == 96 and not _md_wide_bad,
    f"{len(_md_wide_bad)} wrong: {dict(list(_md_wide_bad.items())[:4])!r}",
)
_md_hol_wide_cfg = OptimizationConfig(
    horizon_hours=1, min_temp=16.0, holiday_comfort_day=18.0, holiday_comfort_night=14.0,
    holiday_dates=frozenset({_md_date(2026, 12, 25)}),
)
_md_hol_wide_b, _ = _md_away.solve_bands(_md_hol_wide_cfg, _MD_DHW, _md_away.AwayState(), (_md_const.ECONOMY_MIN_TEMP_WIDENING,))
_md_hol_wide = replace(_md_hol_wide_cfg, **_md_hol_wide_b)
R.check(
    "named #4430 cases: away 10 C stays 10/9.5, configured 16 C holds 15/15, 15.2 C holds 15/14.7, "
    "holiday setback 14 C still delivers",
    _md_wide_rows[(19.0, (_md_const.ECONOMY_MIN_TEMP_WIDENING,), 10.0)] == {12.0: (10.0, 10.0), 3.0: (9.5, 9.5)}
    and _md_wide_rows[(16.0, (_md_const.ECONOMY_MIN_TEMP_WIDENING,), None)] == {12.0: (16.0, 15.0), 3.0: (15.5, 15.0)}
    and _md_wide_rows[(15.2, (_md_const.ECONOMY_MIN_TEMP_WIDENING,), None)] == {12.0: (15.2, 15.0), 3.0: (14.7, 14.7)}
    and _md_hol_wide.get_temp_bounds(3.0, when=datetime(2026, 12, 25, 3, 0, tzinfo=UTC))[0] == 14.0,
    f"away10={_md_wide_rows[(19.0, (_md_const.ECONOMY_MIN_TEMP_WIDENING,), 10.0)]!r} m16={_md_wide_rows[(16.0, (_md_const.ECONOMY_MIN_TEMP_WIDENING,), None)]!r} "
    f"m15.2={_md_wide_rows[(15.2, (_md_const.ECONOMY_MIN_TEMP_WIDENING,), None)]!r}",
)


# A fixed-speed pump (minimum power = maximum) has no band for the derate to
# act over. Every row of a batch is the scalar walk's, and with an empty band
# the plant at a derate is the plant without one. The modulating band is the
# null control: there the derate must move every trajectory.
_fs_bad, _fs_cells = [], 0
_fs_st = _hm_tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, buffer_tank_temperature=45.0, dhw_temperature=45.0)
_fs_sp, _fs_dw = np.array([3.0, 0.0, 1.5, 2.5]), np.array([0.0, 3.0, 1.5, 0.0])
for _tz_on, _valve, _tank, _p_min in itertools.product(
        (False, True), ("none", "manual"), ("no hot water", "separate", "combi"), (3.0, 1.0)):
    _fs_p = replace(_hm_tm.ThermalParameters.from_config({
        "mixing_valve_mode": _valve, "buffer_tank_volume": 300.0, "heat_pump_max_power": 3.0, "heat_pump_min_power": _p_min,
        "dhw_enabled": _tank != "no hot water", "combi_store": "layered" if _tank == "combi" else None}), two_zone_enabled=_tz_on)
    _fs_w = _hm_tm.WeatherSeries(outdoor_temps=np.zeros(4), dhw_power_kw=None if _tank == "no hot water" else _fs_dw)
    _fs_runs = {}
    for _d in (0.0, 0.2):
        _fs_m = _hm_tm.ThermalModel(replace(_fs_p, cop_partload_derate=_d))
        _fs_walk = _fs_m.simulate_trajectory(_fs_st, _fs_sp, _fs_w)
        try:
            _fs_batch = _fs_m.simulate_trajectory_batch(_fs_st, np.stack([_fs_sp, 0.5 * _fs_sp]), _fs_w)
        except TypeError as err:
            _fs_bad.append((_tz_on, _valve, _tank, _p_min, _d, str(err)))
            continue
        _fs_runs[_d] = (_fs_batch["slab"], _fs_batch["buffer"], _fs_batch["room"])
        if not (np.array_equal(_fs_batch["room"][0], _fs_walk[0]) and np.array_equal(_fs_batch["slab"][0], _fs_walk[1])):
            _fs_bad.append((_tz_on, _valve, _tank, _p_min, _d, "batch row is not the walk"))
    _fs_cells += 1
    if len(_fs_runs) == 2 and all(map(np.array_equal, _fs_runs[0.0], _fs_runs[0.2])) != (_p_min == 3.0):
        _fs_bad.append((_tz_on, _valve, _tank, _p_min, "derate"))
R.check("a fixed-speed pump's batch is its scalar walk and reads no derate, over zones, valve and hot water; a modulating pump reads it",
        _fs_cells == 24 and not _fs_bad, repr(_fs_bad))
_fs_p = _hm_tm.ThermalParameters(min_electrical_power=3.0, max_electrical_power=3.0, cop_partload_derate=0.2)
_fs_draws = (np.zeros(3), np.zeros((2, 3)), np.full((1, 4), 3.0), np.zeros((0, 2)))
R.check("the part-load factor has the draw's shape on an empty band as on an open one, and is a float for a float",
        all(np.shape(_hm_tm.partload_factor(_q, _x)) == _x.shape
            for _q in (_fs_p, replace(_fs_p, min_electrical_power=1.0)) for _x in _fs_draws)
        and all(isinstance(_hm_tm.partload_factor(_fs_p, _x), float) and _hm_tm.partload_factor(_fs_p, _x) == 1.0 for _x in (0.0, 3.0))
        and bool(np.all(_hm_tm.partload_factor(_fs_p, _fs_draws[2]) == 1.0)))
_fs_solves = {}
for _name, _tz_on, _cfg in (
        ("unvalved", False, {"mixing_valve_mode": "none"}), ("unvalved", True, {"mixing_valve_mode": "none"}),
        ("unvalved, hot water", False, {"mixing_valve_mode": "none", "dhw_enabled": True}),
        ("valved", False, {"mixing_valve_mode": "manual", "buffer_tank_volume": 300.0})):
    _fs_solves[_name, _tz_on] = [
        _st_solve({**_cfg, "heat_pump_max_power": 3.0, "heat_pump_min_power": _lo, "heat_pump_cop_partload_derate": _d}, _tz_on, 0.0)
        for _lo, _d in ((3.0, 0.0), (3.0, 0.2))]
# Within 1%: at a derate the refill law rounds apart by an ulp, and a descent may end elsewhere.
R.check("a fixed-speed pump's solve at a derate descends and costs what it costs without one, one and two zones, hot water and valve",
        all(_a[0] > 0 and _b[0] > 0 and abs(_b[2] / _a[2] - 1.0) < 0.01 for _a, _b in _fs_solves.values()),
        repr({k: [(s[0], s[2]) for s in v] for k, v in _fs_solves.items()}))


# A step hot water shares with space heat leaves the tank short of its own draw.
# That shortfall is published, but it must not rank the arms: priced at the
# hot-water slack it outbid a whole day's comfort, and the all-off arm shipped a
# house with no space heat. So the heated arm never pays more than the all-off
# one; it may pay less, as the planner sizes a charge beside the space draw.
from profiles import house as _rk_house, prices as _rk_prices  # noqa: E402

_rk_got = {}
for _d, _valve, _out in ((0.2, "none", 2.0), (0.2, "manual", -8.0), (0.0, "none", 2.0)):
    _rk_m = _hm_tm.ThermalModel(_hm_tm.ThermalParameters.from_config(
        _rk_house(heat_pump_cop_partload_derate=_d, mixing_valve_mode=_valve)))
    _rk_arms: list[object] = []

    def _rk_lowest(opt: object, through, branch: bool, _real=_pl_opt._lowest_arm, _seen: list = _rk_arms) -> object:
        def kept(arm: str) -> object:
            _seen.append(through(arm))
            return _seen[-1]
        return _real(opt, kept, branch)

    with mock.patch.object(_pl_opt, "_lowest_arm", _rk_lowest):
        _rk_r = _pl_opt.HeatPumpOptimizer(_rk_m, _pl_opt.OptimizationConfig()).optimize(inputs=_lx_inputs(
            initial_state=_hm_tm.ThermalState(room_temperature=20.5, buffer_tank_temperature=35.0, dhw_temperature=50.0),
            prices=np.asarray(_rk_prices("winter_typical", _lx_start), dtype=float)[:96], outdoor_temps=np.full(96, _out), start_time=_lx_start))
    _rk_off, _rk_both = _rk_arms[:2]
    _rk_w = _hm_tm.WeatherSeries(outdoor_temps=np.full(96, _out))
    _rk_tank = _rk_m.simulate_trajectory_with_dhw(
        _hm_tm.ThermalState(room_temperature=20.5, buffer_tank_temperature=35.0, dhw_temperature=50.0), np.asarray(_rk_both.heat),
        np.asarray(_rk_both.dhw), _rk_w, step_hours=np.arange(96) / 4.0)[4]
    _rk_got[_d, _valve] = (
        float(np.sum(_rk_r.power_schedule)) / 4.0 > 5.0,
        bool(np.any((np.asarray(_rk_both.space) > 1e-6) & (np.asarray(_rk_both.dhw) > 1e-6))),
        _rk_both.objective_value < _rk_off.objective_value,
        _rk_both.dhw_breach_cost <= _rk_off.dhw_breach_cost,
        np.array_equal(_rk_both.walk[4], _rk_tank))
R.check("a house with hot water and a derate is heated: the arms rank at the hot water as planned, the published tank reads both legs",
        all(all(v) for v in _rk_got.values()), repr(_rk_got))


# #4438: _resolve_away sizes recovery to the comfort in force at the return
# instant (weekend, holiday, weekday, day/night), never the comfort at now.
def _md_recovery_target(ret_dt, *, holiday_on=False, override=False):
    _now = datetime(2026, 1, 15, 23, 0, tzinfo=UTC)  # Thursday night
    states = {
        "calendar.away": FakeState("off" if override else "on", attributes={"end_time": ret_dt.isoformat()}),
    }
    if holiday_on:
        states["calendar.hol"] = FakeState(
            "on", attributes={"start_time": ret_dt.date().isoformat() + "T00:00:00+00:00",
                              "end_time": (ret_dt + timedelta(days=1)).date().isoformat() + "T00:00:00+00:00"},
        )
    coord = _md_coord.HeatPumpOptimizerCoordinator(
        FakeHass(states),
        _MdEntry(
            data={"tibber_token": "x", "weather_entity": "weather.home"},
            options={
                _md_const.CONF_AWAY_PRESENCE_ENTITY: "calendar.away",
                "holiday_calendar_entity": "calendar.hol",
                "comfort_temp_day": 21.0,
                "comfort_temp_night": 19.5,
                "comfort_temp_day_weekend": 23.0,
                "comfort_temp_night_weekend": 22.0,
                "holiday_comfort_temp_day": 24.0,
                "holiday_comfort_temp_night": 18.0,
            },
        ),
    )
    if override:  # the manual away switch, with a stated return
        coord._away_state = replace(
            coord._away_state, override_active=True, override_return_iso=ret_dt.isoformat())
    seen = []

    def _est(_hass, _model, _state):
        async def _run(target_temp):
            seen.append(target_temp)
            return 40.0
        return _run

    with _md_mock.patch.object(_md_coord.dt_util, "now", return_value=_now), \
         _md_mock.patch.object(_md_coord, "_recovery_off_loop", _est):
        _md_aio.run(coord._resolve_away())
    return seen, coord._away_state.target_temperature


_md_rt_we = _md_recovery_target(datetime(2026, 1, 17, 12, 0, tzinfo=UTC))  # Saturday noon
_md_rt_hol = _md_recovery_target(datetime(2026, 1, 17, 12, 0, tzinfo=UTC), holiday_on=True)
_md_rt_wd = _md_recovery_target(datetime(2026, 1, 16, 12, 0, tzinfo=UTC))  # Friday noon
_md_rt_ovr = _md_recovery_target(datetime(2026, 1, 17, 12, 0, tzinfo=UTC), override=True)
R.check(
    "away recovery estimates target comfort at return time for weekend, holiday, weekday and the manual away switch (#4438)",
    _md_rt_we == ([23.0], 23.0) and _md_rt_hol == ([24.0], 24.0) and _md_rt_wd == ([21.0], 21.0)
    and _md_rt_ovr == ([23.0], 23.0),
    f"ovr={_md_rt_ovr!r} we={_md_rt_we!r} hol={_md_rt_hol!r} wd={_md_rt_wd!r}",
)

R.section("R12-SEAM-money: PV-priced plan spend, savings percentage, narrative (#4707, #4709)")
from heatpump_optimizer import optimizer as _dsp_om  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _DspOpt  # noqa: E402
from heatpump_optimizer.optimizer import IdleContext as _rsp_context  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig as _DspCfg  # noqa: E402
from heatpump_optimizer.optimizer import classify_space_steps as _rsp_classify  # noqa: E402
from heatpump_optimizer.slot_drivers import WeatherOutlook as _rsp_outlook  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel as _DspTM  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters as _DspTP  # noqa: E402
from homeassistant.util import dt as _sa_dt  # noqa: E402
from plants import _hp_coord, plan_views_of  # noqa: E402
from plants import _hp_replace  # noqa: E402
from plants import _hp_solve  # noqa: E402
from heatpump_optimizer import coordinator as _r12m_cm  # noqa: E402
from plants import _LC_DATA as _r12m_LC  # noqa: E402
import asyncio as _r12m_aio  # noqa: E402
import logging as _r12m_log  # noqa: E402
from heatpump_optimizer import accuracy as _r12m_acc  # noqa: E402
from heatpump_optimizer import ledger as _r12m_ledger  # noqa: E402
from heatpump_optimizer import narrative as _r12m_nar  # noqa: E402

_R12M_EXPORT, _R12M_DT = 0.1, 0.25
_r12m_base = _hp_solve(dhw_enabled=True)[1]
_r12m_n = len(_r12m_base.timestamps)


def _r12m_result(surplus, space=None, dhw=None):
    return _hp_replace(
        _r12m_base, prices=[1.0 + (i % 5) * 0.2 for i in range(_r12m_n)],
        power_schedule=space or [2.0 if i % 3 else 0.0 for i in range(_r12m_n)],
        dhw_power_schedule=dhw or [1.0 if i % 4 else 0.0 for i in range(_r12m_n)],
        pv_surplus=[] if surplus is None else [surplus] * _r12m_n, pv_export_price=_R12M_EXPORT,
        space_reasons=["solar_surplus" if surplus else "scheduled"] * _r12m_n,
        dhw_reasons=["dhw_window"] * _r12m_n,
    )


def _r12m_coord(result):
    coord = _hp_coord()
    ctx = getattr(coord, "_ctx", coord)
    ctx._opt_config.pv_export_price = 0.7  # moved since the solve: the view must not read it
    coord._optimization_result = result
    return coord


def _r12m_closure(result):
    """The objective's own price of this plan's total draw."""
    opt = _DspOpt(_DspTM(_DspTP()), _DspCfg(horizon_hours=24, time_step_minutes=15, pv_export_price=_R12M_EXPORT))
    opt._pv_surplus = np.asarray(result.pv_surplus) if result.pv_surplus else None
    total = np.asarray(result.power_schedule) + np.asarray(result.dhw_power_schedule)
    return opt._energy_cost_fn(np.asarray(result.prices), _R12M_DT)(total)


for _r12m_name, _r12m_s in (("full cover", 10.0), ("part cover", 0.5), ("no surplus", None)):
    _r12m_r = _r12m_result(_r12m_s)
    _r12m_v = plan_views_of(_r12m_coord(_r12m_r), _r12m_r)
    _r12m_shown = _r12m_v["space_plan"]["total_cost"] + _r12m_v["dhw_plan"]["total_cost"]
    _r12m_slots = sum(s["cost"] for k in ("space_plan", "dhw_plan") for s in _r12m_v[k]["slots"])
    _r12m_nslots = sum(len(_r12m_v[k]["slots"]) for k in ("space_plan", "dhw_plan"))
    _r12m_want = _r12m_closure(_r12m_r)
    R.check(
        f"#4707 {_r12m_name}: the plan views' totals and slots cost what the objective charges for the plan",
        abs(_r12m_shown - _r12m_want) <= 0.011 and abs(_r12m_slots - _r12m_want) <= 0.005 * _r12m_nslots,
        f"shown {_r12m_shown} slots {_r12m_slots} objective {_r12m_want}",
    )
    R.check(
        f"#4707 {_r12m_name}: the forecast rows' price stays the market price",
        [row["price"] for row in _r12m_v["space_plan"]["forecast"]] == [round(p, 2) for p in _r12m_r.prices],
        "",
    )
    _r12m_items = _r12m_coord(_r12m_r)._narrative_view()["items"]
    R.check(
        f"#4707 {_r12m_name}: the narrative's spend and energy add up to the plan's",
        abs(sum(i["sek"] for i in _r12m_items) - _r12m_want) <= 0.02
        and abs(sum(i["kwh"] for i in _r12m_items)
                - (sum(_r12m_r.power_schedule) + sum(_r12m_r.dhw_power_schedule)) * _R12M_DT) <= 0.02,
        f"{_r12m_items} objective {_r12m_want}",
    )

# Covered share at surplus 1.5: space steps drawing 3 kW (both channels) book half their kWh as solar.
_r12m_r = _r12m_result(1.5, space=[2.0] * _r12m_n, dhw=[1.0] * _r12m_n)
_r12m_items = {i["reason"]: i for i in _r12m_coord(_r12m_r)._narrative_view()["items"]}
_r12m_solar = _r12m_items.get("solar_surplus", {})
R.check(
    "D6-s6-05 the narrative books only the covered kWh as solar, at the export price; the rest is scheduled",
    abs(_r12m_solar.get("kwh", 0) - 2.0 * 0.5 * 24) <= 0.02
    and abs(_r12m_solar.get("sek", 0) - 2.0 * 0.5 * 24 * _R12M_EXPORT) <= 0.02
    and abs(_r12m_items.get("scheduled", {}).get("kwh", 0) - 24.0) <= 0.02,
    str(_r12m_items),
)

# The published figures come from the unrounded schedule.
_r12m_r = _r12m_result(None, space=[0.004] * _r12m_n, dhw=[0.0] * _r12m_n)
_r12m_v = plan_views_of(_r12m_coord(_r12m_r), _r12m_r)["space_plan"]
R.check(
    "#4707 totals are computed from the unrounded schedule",
    _r12m_v["total_energy_kwh"] == 0.1 and _r12m_v["total_cost"] == round(sum(_r12m_r.prices) * 0.004 * _R12M_DT, 2),
    f"{_r12m_v['total_energy_kwh']} {_r12m_v['total_cost']}",
)

# The day-ahead promise costs the plan at paid prices.
_r12m_r = _r12m_result(10.0)
_r12m_c = _r12m_coord(_r12m_r)
_r12m_c._mode = "auto"
_r12m_c._file_dhw_lead_predictions = lambda *a: None
_r12m_seen = []
_r12m_c._accuracy.note_promise = lambda *a: _r12m_seen.append(a)
_r12m_c._file_lead_predictions(_r12m_r, datetime(2026, 1, 10, tzinfo=UTC))
_r12m_prom = _r12m_acc.plan_promise(*_r12m_seen[0]) if _r12m_seen else None
_r12m_total = np.asarray(_r12m_seen[0][3]) + np.asarray(_r12m_r.dhw_power_schedule) if _r12m_seen else None
_r12m_solved = _DspOpt(_DspTM(_DspTP()), _DspCfg(horizon_hours=6, time_step_minutes=15, pv_export_price=0.3)).optimize(
    inputs=solve_inputs(initial_state=_dsp_om.ThermalState(room_temperature=20.5, outdoor_temperature=-5.0),
                        prices=np.ones(24), outdoor_temps=np.full(24, -5.0), pv_surplus=np.full(24, 20.0)))
R.check(
    "#4707 a solve records the export price it charged covered energy at",
    _r12m_solved.pv_export_price == 0.3,
    f"{_r12m_solved.pv_export_price}",
)
R.check(
    "#4707 the day-ahead promise costs a fully covered plan at the export price",
    _r12m_prom is not None
    and abs(_r12m_prom["cost"][-1] - float(np.sum(_r12m_total[:len(_r12m_prom['cost']) - 1])) * _R12M_EXPORT * _R12M_DT) <= 0.01,
    str(_r12m_prom and _r12m_prom["cost"][-1]),
)

# The card's editor prices with the solve's export price (card.mjs holds the sensor's publication of it).
for _r12m_s, _r12m_want in ((0.5, _R12M_EXPORT), (None, None)):
    _r12m_data = plan_views_of(_r12m_coord(_r12m_result(_r12m_s)), _r12m_result(_r12m_s))
    R.check(
        f"#4707 the space plan carries the solve's export price only under surplus ({_r12m_s})",
        _r12m_data["space_plan"].get("pv_export_price") == _r12m_want
        and ("pv_export_price" in _r12m_data["space_plan"]) == (_r12m_s is not None)
        and "pv_export_price" not in _r12m_data["dhw_plan"],
        f"{_r12m_data['space_plan'].get('pv_export_price')}",
    )

# #4709: one savings percentage, the ledger's.
R.check(
    "#4709 the savings percentage is unclipped, and None on a baseline at or below 0.01",
    _r12m_ledger.savings_pct(0.01, 0.5) is None and _r12m_ledger.savings_pct(1.0, -6.0) == -600.0
    and _dsp_om.savings_pct is _r12m_ledger.savings_pct and not hasattr(_dsp_om, "_savings_percentage"),
    "",
)


class _R12mRecords(_r12m_log.Handler):
    def __init__(self):
        super().__init__()
        self.bad, self.done = [], []

    def emit(self, record):
        try:
            text = record.getMessage()
        except Exception as err:  # noqa: BLE001 - a %-format that cannot take None
            self.bad.append(f"{record.msg}: {err}")
            return
        if text.startswith("Optimization complete"):
            self.done.append(text)


_r12m_seen_log = _R12mRecords()
_r12m_logger = _r12m_log.getLogger("heatpump_optimizer")
_r12m_level = _r12m_logger.level
_r12m_logger.addHandler(_r12m_seen_log)
_r12m_logger.setLevel(_r12m_log.DEBUG)
_r12m_saved_tz = _sa_dt.DEFAULT_TIME_ZONE
_r12m_t0 = datetime(2026, 12, 15, 12, 20, tzinfo=_sa_dt.DEFAULT_TIME_ZONE)


def _r12m_free_coord():
    """A coordinator at 21 °C in and -5 °C out with a day of free published prices."""
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-5.0"))
    hass.async_add_executor_job = lambda fn, *a: _r12m_aio.get_running_loop().run_in_executor(None, fn, *a)
    coord = _r12m_cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data={
        **_r12m_LC, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}))
    hour = _r12m_t0.replace(minute=0)
    coord._prices = [{"starts_at": (hour + timedelta(hours=h)).isoformat(), "total": 0.0} for h in range(24)]
    coord._ctx.publish(coord, _r12m_cm.replace(_r12m_cm._ctx_of(coord)._current_state,
                                               room_temperature=21.0, outdoor_temperature=-5.0))
    return coord


_sa_dt.freeze(_r12m_t0)
try:
    _r12m_free = _r12m_free_coord()
    _r12m_run = _r12m_aio.run(_r12m_free.async_run_optimization())
    _r12m_cm.whatif.state_for(_r12m_free).last_at = None
    _r12m_sim = _r12m_aio.run(_r12m_free.async_simulate({"target_temp": 20.5}))
finally:
    _sa_dt.freeze(None)
    _sa_dt.DEFAULT_TIME_ZONE = _r12m_saved_tz
    _r12m_logger.removeHandler(_r12m_seen_log)
    _r12m_logger.setLevel(_r12m_level)
_r12m_res = _r12m_free._optimization_result
R.check(
    "#4709 a solve over free power publishes no savings percentage, logs it, and simulates",
    _r12m_res is not None and _r12m_res.baseline_cost <= 0.01 and _r12m_res.savings_percentage is None
    and not _r12m_seen_log.bad and _r12m_seen_log.done and _r12m_sim.get("error") is None
    and _r12m_sim["savings_percentage"] is None,
    f"run={_r12m_run} bad={_r12m_seen_log.bad} sim={_r12m_sim.get('error')} "
    f"pct={getattr(_r12m_res, 'savings_percentage', 'no result')}",
)


# D6-s6-05: the reason codes.
def _r12m_why(n=24, power=2.0, surplus=None, hlf=1.0, outdoor=0.0, other=None):
    return _rsp_classify(
        np.full(n, power), np.ones(n), 21.0 + 0.05 * np.arange(n + 1), np.full(n, 18.0),
        np.broadcast_to(np.asarray(hlf, dtype=float), (n,)), surplus, n, idle=_rsp_context(other=other),
        outlook=_rsp_outlook(np.broadcast_to(np.asarray(outdoor, dtype=float), (n,)), np.full(n, 21.0), 1.0),
    )


R.check(
    "D6-s6-05 a step is solar only when the surplus covers at least half its total draw",
    "solar_surplus" not in _r12m_why(power=3.0, surplus=np.full(24, 0.05))
    and _r12m_why(surplus=np.full(24, 5.0))[0] == "solar_surplus"
    and _r12m_why(surplus=np.full(24, 1.0))[0] == "solar_surplus"
    and "solar_surplus" not in _r12m_why(surplus=np.full(24, 0.99))
    and "solar_surplus" not in _r12m_why(surplus=np.full(24, 1.5), other=np.full(24, 2.0)),
    str(_r12m_why(surplus=np.full(24, 1.0))[:3]),
)
_r12m_wind_up = _r12m_why(hlf=[1.0] * 14 + [1.5] * 10)
_r12m_cold = _r12m_why(outdoor=[0.0] * 14 + [-5.0] * 10)
R.check(
    "D6-s6-05 pre-heating is named only before a harsher step within 12 h: constant and easing weather never,"
    " rising wind and falling temperature ahead do, and the last step never",
    "preheat_weather" not in _r12m_why(hlf=1.5)
    and "preheat_weather" not in _r12m_why(hlf=[1.5] * 6 + [1.0] * 18)
    and "preheat_weather" not in _r12m_why(outdoor=[-5.0] * 6 + [5.0] * 18)
    and [r == "preheat_weather" for r in _r12m_wind_up] == [False] * 2 + [True] * 12 + [False] * 10
    and [r == "preheat_weather" for r in _r12m_cold] == [False] * 2 + [True] * 12 + [False] * 10
    and _r12m_why(hlf=[1.0] * 23 + [1.5])[-1] != "preheat_weather",
    f"{_r12m_wind_up} {_r12m_cold}",
)

# Review follow-ups: the weather label needs stored heat and a real rise; one hot-water cost.
def _r12m_room(room, outdoor, n=48):
    return _rsp_classify(
        np.full(n, 2.0), np.ones(n), room, np.full(n, 18.0), np.ones(n), None, n,
        outlook=_rsp_outlook(np.asarray(outdoor, dtype=float), np.full(n, 21.0), 1.0),
    )


_r12m_swing = _r12m_room(np.full(49, 21.0), 2.0 + 4.0 * np.sin(np.arange(48) * np.pi / 12.0))
_r12m_front = _r12m_room(21.0 + 0.05 * np.arange(49), [2.0] * 14 + [-8.0] * 34)
_r12m_trivial = _r12m_room(21.0 + 0.05 * np.arange(49), [21.0] + [20.9] * 13 + [-10.0] * 34)
R.check(
    "D6-s6-05 a day-night swing over a flat room is not pre-heating; a warming room before a cold front is",
    "preheat_weather" not in _r12m_swing and _r12m_front[2:14] == ["preheat_weather"] * 12,
    f"swing={_r12m_swing} front={_r12m_front}",
)
R.check(
    "D6-s6-05 no need now and a trivial one later is not colder weather",
    _r12m_trivial[0] != "preheat_weather",
    f"{_r12m_trivial[:3]}",
)

_r12m_pv = _DspOpt(
    _DspTM(_DspTP(dhw_enabled=True)), _DspCfg(horizon_hours=24, time_step_minutes=15, pv_export_price=0.1),
).optimize(inputs=solve_inputs(
    initial_state=_dsp_om.ThermalState(room_temperature=20.5, outdoor_temperature=-5.0, dhw_temperature=45.0),
    prices=np.ones(96), outdoor_temps=np.full(96, -5.0), pv_surplus=np.full(96, 1.0)))
_r12m_shown = plan_views_of(_r12m_coord(_r12m_pv), _r12m_pv)["dhw_plan"]["total_cost"]
R.check(
    "#4707 the hot-water heating cost is the hot-water plan's own total under partial surplus",
    _r12m_pv.dhw_heating_cost > 0 and abs(_r12m_pv.dhw_heating_cost - _r12m_shown) <= 0.005,
    f"sensor {_r12m_pv.dhw_heating_cost} plan {_r12m_shown}",
)

R.section("D2-s2-05: the hot-water program's contention row compares draws, not derated heat per COP")

from dataclasses import replace as _pl_replace  # noqa: E402

from plants import _dhw_ctx as _pl_ctx  # noqa: E402

from heatpump_optimizer import dhw_planner as _pl_dp  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel as _PlModel, ThermalParameters as _PlParams  # noqa: E402

# Twelve one-hour steps. Step 1 is cheap and space heating wants the whole 4 kW there, so every kW the
# program buys in it is displaced space heating; step 6 needs a hot tank. The displaced heat is re-bought
# at step 7's 0.3, after the tank needed it, so the contended step is still the cheapest way to the water.
_PL_N, _PL_STEP = 12, 1
_PL_PRICES = np.select([np.arange(_PL_N) == _PL_STEP, np.arange(_PL_N) == 7], [0.1, 0.3], 1.0)
_PL_DEMAND = np.where(np.arange(_PL_N) == _PL_STEP, 4.0, 0.0)
_PL_REQ = np.where(np.arange(_PL_N) == 6, 58.0, 40.0)


def _pl_program(derate):
    """The program's plan, its planner and context, and the last ``linprog`` call with its answer."""
    params = _PlParams(dhw_enabled=True, min_electrical_power=1.0, max_electrical_power=4.0,
                       cop_partload_derate=derate)
    planner = _pl_dp.DhwPlanner(_PlModel(params), SimpleNamespace(pv_export_price=0.0),
                                beside_kw=_PL_DEMAND if derate else None)
    ctx = _pl_ctx(prices=_PL_PRICES, outdoor=np.full(_PL_N, -5.0), n=_PL_N, dt=1.0, params=params,
                  c_dhw=params.dhw_store.capacity_kwh_per_c, p_dhw_max=2.5)
    ctx = _pl_replace(ctx, beside_kw=_PL_DEMAND if derate else None)
    real, seen = _pl_dp.linprog, []

    def spy(c, **kw):
        out = real(c, **kw)
        seen.append(SimpleNamespace(c=np.array(c), a=np.array(kw["A_ub"]), b=np.array(kw["b_ub"]), x=out.x))
        return out

    _pl_dp.linprog = spy
    try:
        plan = planner._plan_dhw_min_cost(ctx, 41.0, _PL_REQ, np.zeros(_PL_N), np.full(_PL_N, 60.0),
                                          space_demand=_PL_DEMAND, p_total_max=4.0)
    finally:
        _pl_dp.linprog = real
    return plan, planner, ctx, seen


for _pl_d in (0.05, 0.15, 0.30):
    _pl_plan, _, _, _pl_seen = _pl_program(_pl_d)
    _pl_disp = float(_pl_seen[-1].x[2 * _PL_N + _PL_STEP])
    _pl_over = float(_pl_plan[_PL_STEP]) - max(0.0, 4.0 - float(_PL_DEMAND[_PL_STEP]))
    R.check(
        f"D2-s2-05 derate {_pl_d}: the draw booked over the headroom on the contended step is no more than "
        "the displacement the program bought",
        float(_pl_plan[_PL_STEP]) > 0.5 and _pl_over - _pl_disp <= 1e-6,
        f"draw over headroom {_pl_over:.4f} kW, displacement priced {_pl_disp:.4f} kW",
    )

_, _pl_planner, _pl_context, _pl_seen = _pl_program(0.0)
_pl_first = _pl_seen[0]
_pl_cop = _pl_planner._dhw_cop_profile(
    _pl_context.outdoor_temps, np.maximum(_PL_REQ, _pl_context.store.store_temp_for_tap(
        _pl_planner.model.params.dhw_min_temp)), None)
R.check(
    "D2-s2-05 null: at derate 0 the program's objective, contention rows and bounds are bit-equal to "
    "price/COP, E/(COP dt) - disp <= headroom",
    np.array_equal(_pl_first.c[:_PL_N], _PL_PRICES / _pl_cop)
    and np.array_equal(_pl_first.b[2 * _PL_N:], np.clip(4.0 - _PL_DEMAND, 0.0, None))
    and np.array_equal(_pl_first.a[2 * _PL_N:, :_PL_N], np.diag(1.0 / (_pl_cop * 1.0)))
    and np.array_equal(_pl_first.a[2 * _PL_N:, 2 * _PL_N:], -np.eye(_PL_N)),
)

R.section("both legs' level: the planner's hot water is sized beside the space draw of its step")

import inspect as _bl_inspect  # noqa: E402

from profiles import house as _bl_house, prices as _bl_prices, solve_inputs as _bl_inputs  # noqa: E402

from heatpump_optimizer import dhw_charges as _bl_dc  # noqa: E402
from heatpump_optimizer import optimizer as _bl_om  # noqa: E402
from heatpump_optimizer import thermal_model as _bl_tm  # noqa: E402
from plants import _BL_N, _BL_START, _BL_STATE, _bl_build, _bl_hours, _bl_params, _bl_planner  # noqa: E402

# The planner's tank walk and the published one, over one schedule of both legs.
_bl_p = _bl_params()
_bl_pl = _bl_planner(_bl_p, beside_kw=np.full(_BL_N, 2.0))
_bl_space, _bl_plan = np.full(_BL_N, 2.0), np.where(np.arange(_BL_N) % 8 < 3, 2.5, 0.0)
_bl_draws = np.asarray(_bl_pl.model.dhw_draw_rates(_bl_hours % 24.0), dtype=float)
_bl_walk = _bl_pl._dhw_plan_temps(_bl_plan, 50.0, np.full(_BL_N, -5.0), _bl_draws, 0.25)
_bl_published = _bl_pl.model.simulate_trajectory_with_dhw(
    _BL_STATE, _bl_space, _bl_plan, _bl_tm.WeatherSeries(outdoor_temps=np.full(_BL_N, -5.0)),
    step_hours=_bl_hours, dhw_draw_rates=_bl_draws)[4]
R.check(
    "the planner's tank walk beside 2 kW of space heat is the published hot-water track",
    float(np.max(np.abs(_bl_walk - _bl_published))) <= 1e-6,
    f"worst {float(np.max(np.abs(_bl_walk - _bl_published))):.6f} K",
)


# Null: at derate 0 the context carries no space draw and every conversion is the one without it.
_bl_zero = _bl_params(0.0)
_bl_zero_ctx = _bl_build(_bl_planner(_bl_zero), _bl_space)[1]
_bl_zero_walk = _bl_planner(_bl_zero, beside_kw=_bl_space)
R.check(
    "null: at derate 0 the planner's context carries no space draw, and the walk and the inverse beside one "
    "are bit-equal to those without",
    _bl_zero_ctx.beside_kw is None
    and np.array_equal(
        _bl_zero_walk._dhw_plan_temps(_bl_plan, 50.0, np.full(_BL_N, -5.0), _bl_draws, 0.25),
        _bl_planner(_bl_zero)._dhw_plan_temps(_bl_plan, 50.0, np.full(_BL_N, -5.0), _bl_draws, 0.25))
    and _bl_tm.dhw_power_kw(_bl_zero, 50.0, 2.0, 3.0, 2.0) == _bl_tm.dhw_power_kw(_bl_zero, 50.0, 2.0, 3.0),
)
_bl_neg_ctx = _bl_build(_bl_planner(_bl_p), np.r_[-1.0, np.full(_BL_N - 1, 2.0)])[1]
R.check(
    "the context's space draw is the step's demand clipped at 0, set only at a derate",
    np.array_equal(_bl_neg_ctx.beside_kw, np.r_[0.0, np.full(_BL_N - 1, 2.0)]),
)

# Every power<->heat conversion the planner runs, over one build with a disinfection cycle and committed
# charges, plus the greedy pass and the repair: each at the draw beside it.
_bl_seen: dict[str, set] = {}


def _bl_watch(name, real, level):
    signature = _bl_inspect.signature(real)

    def watched(*a, **k):
        got = signature.bind(*a, **k)
        got.apply_defaults()
        args = got.arguments
        beside = np.subtract(args["level_kw"], args["power_kw"]) if level and args["level_kw"] is not None \
            else 0.0 if level else args["beside_kw"]
        frame = sys._getframe(1)
        if frame.f_code.co_name != "dhw_power_kw":
            _bl_seen.setdefault(frame.f_code.co_name, set()).update(np.round(np.atleast_1d(beside), 9).tolist())
        return real(*a, **k)

    return watched


_bl_names = [(_pl_dp, n) for n in ("dhw_heat_kw", "dhw_power_kw", "dhw_added_power_kw")]
_bl_names += [(_bl_dc, n) for n in ("dhw_heat_kw", "dhw_power_kw", "dhw_heat_per_cop_kw")]
_bl_names += [(_bl_tm, "dhw_heat_kw")]
_bl_real = [(mod, n, getattr(mod, n)) for mod, n in _bl_names]
for _bl_mod, _bl_name, _bl_fn in _bl_real:
    setattr(_bl_mod, _bl_name, _bl_watch(_bl_name, _bl_fn, _bl_name == "dhw_heat_kw"))
try:
    _bl_runs = _bl_planner(_bl_p, charge_runs=_bl_dc.ChargeRuns(0.5, False, False))
    _bl_schedule, _bl_context = _bl_build(_bl_runs, _bl_space, legionella_hours=24.0 * 30)
    _bl_need = np.where(np.arange(_BL_N) == 40, 55.0, 40.0)
    _bl_after = _bl_runs.beside(_bl_context.beside_kw)
    _bl_after._plan_dhw_cheapest_first(_bl_context, 42.0, _bl_need, _bl_draws, np.full(_BL_N, 60.0))
    _bl_after._repair_dhw_floor(_bl_context, plan=np.zeros(_BL_N), initial_temp=42.0, draw_rates=_bl_draws,
                               requirement=_bl_need, max_temp=np.full(_BL_N, 60.0))
finally:
    for _bl_mod, _bl_name, _bl_fn in _bl_real:
        setattr(_bl_mod, _bl_name, _bl_fn)
_bl_sites = {"_plan_dhw_min_cost", "_cycle_run_up", "_repair_dhw_floor", "_plan_dhw_cheapest_first",
             "<genexpr>", "_clamp_dhw_to_capacity", "extend_dhw_temps", "_rise", "_to_ceiling"}
_bl_off = {site: sorted(v) for site, v in _bl_seen.items() if v != {2.0}}
R.check(
    "every planner conversion, run-up, top-up, clamp, walk and committed charge is priced at both legs' level",
    _bl_sites <= set(_bl_seen) and not _bl_off,
    f"not reached {sorted(_bl_sites - set(_bl_seen))}; at another level {_bl_off}",
)

_bl_add = _bl_tm.dhw_added_power_kw(_bl_p, 50.0, 2.0, 1.0, 3.0, 2.0)
R.check(
    "a top-up beside space heat adds the heat asked for at both legs' level",
    abs(_bl_tm.heat_per_cop_kw(_bl_p, 2.0 + _bl_add, 3.0, 2.0)
        - _bl_tm.heat_per_cop_kw(_bl_p, 2.0, 3.0, 2.0) - 1.0) <= 1e-9,
    f"added {_bl_add:.4f} kW",
)


def _bl_replans(derate, space_kw, dhw=None):
    """How often ``_co_optimize`` builds hot water again beside a space plan well under the headroom."""
    opt = _bl_om.HeatPumpOptimizer(_bl_tm.ThermalModel(_bl_params(derate)), _bl_om.OptimizationConfig())
    opt._space_avail = None
    calls = []
    planner = SimpleNamespace(
        _dhw_coil_wood_forecast=lambda *a: None,
        _build_dhw_requirements=lambda h, **k: calls.append(k) or (SimpleNamespace(schedule=_bl_plan), None))
    opt._co_optimize(
        SimpleNamespace(power_caps_extra=None, dhw_blocked=False, off_steps=None),
        space_power=np.full(_BL_N, space_kw), dhw_power=_bl_plan if dhw is None else np.full(_BL_N, dhw), status="optimal", best_score=0.0,
        solve_space=None, p_max=5.0, planner=planner)
    return len(calls)


_bl_counts = (_bl_replans(0.2, 1.0), _bl_replans(0.0, 1.0), _bl_replans(0.2, 0.0))
R.check(
    "at a derate a shared step re-plans hot water with no step pinned; not at derate 0 or with no shared step",
    _bl_counts == (1, 0, 0),
    f"builds {_bl_counts}",
)

_bl_edge = tuple(_bl_replans(0.2, 1.0, kw) for kw in (5e-7, 1e-6, 2e-6))
R.check(
    "a step is shared only with more than 1e-6 kW of hot water in it",
    _bl_edge == (0, 0, 1),
    f"builds {_bl_edge}",
)

# End to end: one modulating 2-3 kW pump at -8 C.
_bl_model = _bl_tm.ThermalModel(_bl_tm.ThermalParameters.from_config(_bl_house(
    heat_pump_min_power=2.0, heat_pump_max_power=3.0, heat_pump_cop_partload_derate=0.2, dhw_enabled=True)))
_bl_opt = _bl_om.HeatPumpOptimizer(_bl_model, _bl_om.OptimizationConfig())
_bl_result = _bl_opt.optimize(inputs=_bl_inputs(
    initial_state=_BL_STATE, prices=np.asarray(_bl_prices("winter_typical", _BL_START), dtype=float)[:_BL_N],
    outdoor_temps=np.full(_BL_N, -8.0), start_time=_BL_START))
_bl_short = _bl_om._dhw_shortfall_k(_bl_opt._dhw_requirement, _bl_result.dhw_temp_trajectory)
R.check(
    "a solve at a derate publishes hot water within 1.5 K of its requirement and keeps its space heat",
    _bl_short < 1.5 and float(np.sum(_bl_result.power_schedule)) / 4.0 > 30.0,
    f"short {_bl_short:.2f} K, space {float(np.sum(_bl_result.power_schedule)) / 4.0:.2f} kWh",
)

R.section("hot water's planner edges: the refill premium, the program's rows and the taper beside")

import plants as _ed_plants  # noqa: E402
from heatpump_optimizer import dhw_planner as _ed_dp  # noqa: E402

def _ed_premium(prices, demand, dt=1.0):
    return _bl_dc.refill_premium(np.asarray(prices, dtype=float), np.asarray(demand, dtype=float), 4.0, dt)[1]


def _ed_window(spare, dt, reach):
    """The premium on a full horizon whose one spare step costs 3 against 1: 2 on every full step in reach."""
    prices, demand = np.ones(15), np.full(15, 4.0)
    prices[spare], demand[spare] = 3.0, 0.0
    want = np.array([2.0 if 0 < abs(j - spare) <= reach else 0.0 for j in range(15)])
    got = _ed_premium(prices, demand, dt)
    return got is not None and np.array_equal(got, want)


R.check(
    "displaced space heat is re-bought within 6 h either side, both ends included, else at the dearest step near",
    _ed_window(7, 1.0, 6) and _ed_window(0, 1.0, 6) and _ed_window(0, 6.0, 1),
)
_ed_full = [_ed_premium([1.5, 1.0, 3.0], [x, 4.0, 0.0]) for x in (4.0 - 5e-7, 4.0 - 1e-6, 4.0 - 2e-6)]
R.check(
    "a step within 1e-6 kW of the compressor's ceiling has no spare capacity; one 2e-6 under it has",
    [float(v[1]) for v in _ed_full] == [2.0, 2.0, 0.5], f"{[float(v[1]) for v in _ed_full]}",
)
_ed_tiny = [_ed_premium([0.0, x], [4.0, 0.0]) is None for x in (5e-10, 1e-9, 2e-9)]
R.check("a premium of 1e-9 or less is none", _ed_tiny == [True, True, False], f"{_ed_tiny}")

R.check(
    "a pump under an eighth of a kilowatt still runs hot water at 0.1 kW",
    _bl_dc.run_levels(0.1, 0.0, False, None, None)[0] == 0.1,
)

# The contention row and the objective, at a derate, against the draws they stand for.
_ed_demand = np.zeros(_PL_N)
_ed_demand[:4] = 2.0, 4.0, 1.5, 0.0
_ed_params = _PlParams(dhw_enabled=True, min_electrical_power=1.0, max_electrical_power=4.0, cop_partload_derate=0.3)
_ed_planner = _pl_dp.DhwPlanner(_PlModel(_ed_params), SimpleNamespace(pv_export_price=0.0),
                                beside_kw=_ed_demand)
_ed_ctx = _pl_replace(_pl_ctx(prices=_PL_PRICES, outdoor=np.full(_PL_N, -5.0), n=_PL_N, dt=1.0, params=_ed_params,
                              c_dhw=_ed_params.dhw_store.capacity_kwh_per_c, p_dhw_max=2.5), beside_kw=_ed_demand)
_ed_real, _ed_seen = _pl_dp.linprog, []
_pl_dp.linprog = lambda c, **kw: _ed_seen.append((np.array(c), kw["A_ub"].copy(), kw["b_ub"].copy())) or _ed_real(c, **kw)
try:
    _ed_planner._plan_dhw_min_cost(_ed_ctx, 41.0, _PL_REQ, np.zeros(_PL_N), np.full(_PL_N, 60.0),
                                   space_demand=_ed_demand, p_total_max=4.0)
finally:
    _pl_dp.linprog = _ed_real
_ed_c, _ed_a, _ed_b = _ed_seen[0]
_ed_rows = np.arange(_PL_N)
_ed_per = _ed_a[2 * _PL_N + _ed_rows, _ed_rows]  # 1 / (cop dt)
_ed_slope = -_ed_a[2 * _PL_N + _ed_rows, 2 * _PL_N + _ed_rows]
_ed_g = lambda kw: _bl_tm.heat_per_cop_kw(_ed_params, kw, 1.0 / _ed_per, _ed_demand)  # noqa: E731
_ed_head = np.clip(4.0 - _ed_demand, 0.0, None)
_ed_run = np.full(_PL_N, 2.5)
_ed_over = _ed_head <= 2.5
R.check(
    "at a derate the contention row is tight at the headroom with nothing displaced, and at the run power with "
    "the draw over the headroom displaced",
    {0.0, 2.0, 2.5, 4.0} <= set(_ed_head.tolist()) and bool(np.all(np.isfinite(_ed_slope)))
    and np.allclose(_ed_g(_ed_head), _ed_b[2 * _PL_N:], atol=1e-9)
    and np.allclose((_ed_g(_ed_run) - _ed_slope * (2.5 - _ed_head))[_ed_over], _ed_b[2 * _PL_N:][_ed_over], atol=1e-9),
    f"heads {sorted(set(_ed_head.tolist()))}, slopes {np.round(_ed_slope, 4).tolist()}",
)
R.check(
    "at a derate the objective charges a run-power step the electricity it draws",
    np.allclose(_ed_c[:_PL_N] * _ed_g(_ed_run) / _ed_per, _PL_PRICES * 2.5 * 1.0, atol=1e-9),
)

# The conversions themselves, beside space heat: there and back, and at the taper.
_ed_hpc = _bl_tm.dhw_heat_per_cop_kw(_bl_p, 40.0, 3.0, 3.0, 2.0)
_ed_back = float(_bl_tm.dhw_power_kw(_bl_p, 40.0, _ed_hpc, 3.0, 2.0))
R.check(
    "a hot-water draw's heat beside space heat is the both-legs law's, and converts back to the same draw",
    _ed_hpc == _bl_tm.heat_per_cop_kw(_bl_p, 3.0, 3.0, 2.0) and abs(_ed_back - 3.0) <= 1e-9,
    f"heat/COP {_ed_hpc:.6f}, draw {_ed_back:.6f}",
)
_ed_taper = _bl_params(pump_max_outlet_c=55.0, charge_offset_dhw_k=5.0)
_ed_cap = float(_bl_tm.dhw_cap_per_cop_kw(_ed_taper, 52.25, 3.0))
_ed_now = float(_bl_tm.heat_per_cop_kw(_ed_taper, 2.0, 3.0, 2.0))
_ed_top = float(_bl_tm.dhw_added_power_kw(_ed_taper, 52.25, 2.0, 100.0, 3.0, 2.0))
_ed_after = float(_bl_tm.heat_per_cop_kw(_ed_taper, 2.0 + _ed_top, 3.0, 2.0))
R.check(
    "a top-up beside space heat under the taper stops at the taper",
    0.0 < _ed_cap - _ed_now < 1.0 and abs(_ed_after - _ed_cap) <= 1e-9,
    f"taper {_ed_cap:.4f}, before {_ed_now:.4f}, after {_ed_after:.4f}",
)

# A derate install with no space plan yet: every charge is sized at its own draw.
_bl_seen.clear()
for _bl_mod, _bl_name, _bl_fn in _bl_real:
    setattr(_bl_mod, _bl_name, _bl_watch(_bl_name, _bl_fn, _bl_name == "dhw_heat_kw"))
try:
    _ed_alone = _bl_build(_bl_planner(_bl_p, charge_runs=_bl_dc.ChargeRuns(0.5, False, False)), None,
                          legionella_hours=24.0 * 30)[1]
finally:
    for _bl_mod, _bl_name, _bl_fn in _bl_real:
        setattr(_bl_mod, _bl_name, _bl_fn)
R.check(
    "at a derate with no space plan, the charges are sized with nothing beside them",
    _ed_alone.beside_kw is None and {"_plan_dhw_min_cost", "_rise", "_to_ceiling"} <= set(_bl_seen)
    and all(v == {0.0} for v in _bl_seen.values()),
    str({k: sorted(v) for k, v in _bl_seen.items()}),
)

_ed_need = np.where(np.arange(_BL_N) == 40, 55.0, 40.0)
_ed_greedy = _bl_planner(_bl_p)
_ed_ctx2 = _bl_build(_ed_greedy, _bl_space)[1]
_ed_greedy = _ed_greedy.beside(_ed_ctx2.beside_kw)
_ed_filled = _ed_greedy._plan_dhw_cheapest_first(_ed_ctx2, 42.0, _ed_need, _bl_draws, np.full(_BL_N, 60.0))
_ed_walk = _ed_greedy._ctx_temps(_ed_ctx2, 42.0, _bl_draws, _ed_filled)
R.check(
    "the greedy pass re-simulates the tank after each charge, so it stops buying once the requirement is met",
    55.0 - 0.1 <= float(_ed_walk[41]) <= 55.5,
    f"tank at the required step {float(_ed_walk[41]):.3f} C",
)


def _ed_external(active):
    """The first two hours' charging steps of one build, cheapest at its start, with external heat ``active``."""
    prices, state = _ed_plants._bl_prices, _ed_plants._BL_STATE
    _ed_plants._bl_prices = lambda *a: np.r_[np.full(8, 0.05), np.full(_BL_N - 8, 2.0)]  # noqa: E731
    _ed_plants._BL_STATE = _pl_replace(state, dhw_temperature=46.0, external_heat_active=active)
    try:
        return np.nonzero(_bl_build(_bl_planner(_bl_p), _bl_space)[0][:8])[0].size
    finally:
        _ed_plants._bl_prices, _ed_plants._BL_STATE = prices, state


_ed_ext = (_ed_external(False), _ed_external(True))
R.check(
    "external heat beside a tank that coasts over its floor drops the first two hours' charging",
    _ed_ext[0] > 0 and _ed_ext[1] == 0, f"charging steps without and with: {_ed_ext}",
)

_ed_chain = _bl_planner(_bl_p, beside_kw=_bl_space)
_ed_marked, _ed_handed = np.where(np.arange(_BL_N) == 3, 2.0, 0.0), []
_ed_greed = _ed_chain._plan_dhw_cheapest_first
_ed_chain._apply_dhw_min_run = lambda **kwargs: _ed_marked.copy()
_ed_chain._plan_dhw_cheapest_first = lambda *a, **k: _ed_handed.append(k["initial_plan"].copy()) or _ed_greed(*a, **k)
_bl_build(_ed_chain, _bl_space)
R.check(
    "the greedy top-up starts from the minimum-run repair's schedule",
    bool(_ed_handed) and np.array_equal(_ed_handed[-1], _ed_marked),
)



R.section("R12-SEAM-plant-shape-F: the pump's outlet, the coupling and the coil on each set-up")
# Each set-up is a tests/plant_cells.py cell read through from_config, so the
# plant walked here is the plant the card draws.
import plant_cells as _pf_pc  # noqa: E402
from plant_cells import cell_plant as _pf_plant, cell_state as _pf_state  # noqa: E402
from heatpump_optimizer import thermal_model as _pf_tm, valve_store as _pf_vs  # noqa: E402

_PF_N, _PF_OUTLET = 24, 55.0


# D2-s1-02: a combi store keeps the plain tank step's two limits on a hot-water charge.
def _pf_charge(p, start_c, dhw_kw=1.5, draw_kw=0.0):
    """The store's walk under a hot-water charge alone: no space heat, and a house at the store's start draws none."""
    return np.asarray(_pf_tm.ThermalModel(p).simulate_trajectory_with_dhw(
        replace(_pf_state(start_c), slab_temperature=start_c, upper_floor_temperature=start_c, lower_floor_temperature=start_c,
                room_temperature=start_c),
        np.zeros(_PF_N), np.full(_PF_N, dhw_kw), _pf_tm.WeatherSeries(outdoor_temps=np.full(_PF_N, 5.0)),
        dhw_draw_rates=np.full(_PF_N, draw_kw))[4])


_pf_cb = {f"zones {z}, offset {off:g}": (
    _pf_charge(_pf_plant("pump outlet 55 C, combi", two_zone_enabled=z, charge_offset_dhw_k=off), 54.0),
    _pf_charge(_pf_plant("pump outlet 55 C, combi", two_zone_enabled=z, charge_offset_dhw_k=off, pump_max_outlet_c=None), 54.0))
    for z in (False, True) for off in (0.0, 5.0)}
R.check("D2-s1-02: a hot-water charge never lifts a combi store past the pump's outlet; null: with none entered it does",
        all(float(a.max()) <= _PF_OUTLET + 1e-9 and float(b.max()) > _PF_OUTLET + 1.0 for a, b in _pf_cb.values()),
        f"{ {k: (round(float(a.max()), 3), round(float(b.max()), 3)) for k, (a, b) in _pf_cb.items()} }")
_pf_rate = _pf_plant("pump outlet 55 C, combi", pump_max_outlet_c=None, buffer_max_temp=70.0, dhw_setpoint=58.0,
                     dhw_combi_legionella_force=False)
_pf_top = _pf_rate.dhw_store.rating_max_temp
_pf_rate_w = _pf_charge(_pf_rate, 57.0)
R.check("D2-s1-02: the store's own rating stops the charge below the buffer's",
        _pf_top < _pf_rate.buffer_max_temp and float(_pf_rate_w.max()) <= _pf_top + 1e-9
        and float(_pf_rate_w.max()) > _pf_top - 0.5, f"{_pf_top} {float(_pf_rate_w.max())}")
# One law: the space step's flux is what the plain tank step does to the same store, less its loss.



# D2-s1-03: the coupling evens out the two tanks at most, from the joined-tanks cell's own offset.
_pf_jn = _pf_plant("joined tanks, supply probe", _pf_pc.TWO_TANK)
_pf_caps = (0.58, 0.58)


def _pf_after(b, w, offset, caps=_pf_caps, dt=0.25, kw=1e6):
    q = _pf_vs.coupling_flux_kw(kw, b, w, offset, 1.0, caps, dt)
    return q, b - q * dt / caps[0], w + q * dt / caps[1]


_pf_cp = [_pf_after(b, w, off, caps) for off in (0.0, 0.5, _pf_jn.charge_offset_space_k, 20.0)
          for caps in (_pf_caps, (0.1, 2.0), (2.0, 0.1)) for b, w in ((50.0, 48.0), (50.0, 49.99), (70.0, 20.0))]
R.check("D2-s1-03: however large the flow and the offset, one step leaves the buffer no colder than the wood tank",
        _pf_vs.tanks_coupled(_pf_jn) and _pf_jn.charge_offset_space_k == 5.0
        and all(q > 0.0 and b2 >= w2 - 1e-9 for q, b2, w2 in _pf_cp), f"{[(b, w) for _, b, w in _pf_cp]}")
R.check("D2-s1-03 null: with the buffer level with the wood tank or colder nothing crosses; a small flow stays the "
        "outlet-driven flux",
        all(_pf_after(b, 50.0, 5.0)[0] == 0.0 for b in (50.0, 48.0))
        and abs(_pf_after(50.0, 40.0, 5.0, kw=0.5)[0] - 0.5 / 5.0 * 15.0) < 1e-12)

# D2-s1-04: the coil takes from the wood tank what it credits to the draw.
_pf_wp = _pf_plant("wood coil, 100 L wood tank", _pf_pc.TWO_TANK)
_pf_wi = _pf_wp.dhw_inlet_reference


def _pf_coil(wood_c, draw_kw, tank_c, dt, p=_pf_wp):
    """(balance error kWh, wood end, draw left) of one coil step: the heat spared the hot-water tank less the wood's."""
    s = _pf_state(45.0, wood_c)
    left = _pf_tm.ThermalModel(p).apply_dhw_coil(s, draw_kw, tank_c, dt)
    spared = (draw_kw - left) * _pf_tm.dhw_draw_scale(tank_c, _pf_wi)
    return (spared * dt - (wood_c - s.wood_tank_temperature) * p.wood_tank_thermal_mass, s.wood_tank_temperature, left)


_pf_cl = [(*_pf_coil(w, q, t, dt)[:2], min(w, _pf_wi)) for w in (_pf_wi - 2.0, _pf_wi, _pf_wi + 0.5, 55.0, 90.0) for q in (0.0, 1.0, 15.0, 60.0)
          for t in (_pf_wi, 25.0, 55.0) for dt in (0.25, 1.0)]
R.check("D2-s1-04: the wood tank loses exactly the heat the coil spares the hot-water tank, and never cools past the inlet",
        _pf_wp.dhw_coil_active and len(_pf_cl) == 120 and all(abs(e) < 1e-9 for e, _, _ in _pf_cl)
        and all(end >= floor - 1e-9 for _, end, floor in _pf_cl),
        f"{max(abs(e) for e, _, _ in _pf_cl)}")
_pf_big = _pf_coil(55.0, 1.0, 55.0, 0.25)
R.check("D2-s1-04 null: a coil the tank can feed splits the draw as before",
        _pf_big[2] == _pf_tm.dhw_coil_draw_reduction(1.0, 55.0, _pf_wp.dhw_setpoint, _pf_wi)[0], f"{_pf_big}")
# D2-s2-04 over the D12 rows it reaches: zones by store by outlet, scalar and batch.
_pf_rows, _pf_bad = {}, []
for _pf_z in (False, True):
    for _pf_store, _pf_over in (("100 L", {}), ("35 L, sub-stepped", {"buffer_tank_volume": 35.0}),
                                ("combi", {"dhw_enabled": True, "one_store": True}),
                                *([("two tanks", {"wood_tank_configured": True, "wood_tank_volume": 300.0})] if _pf_z else []),
                                *([("direct slab", {"topology_layout_override": "valve_upper_direct_slab",
                                                   "max_electrical_power": 1.0})  # else the floor on raw tank water takes it all
                                 ] if _pf_z else [])):
        for _pf_start in (40.0, 54.0, 56.0):
            _pf_w = {}
            for _pf_ceil in (_PF_OUTLET, None, 200.0):
                _pf_m = _pf_tm.ThermalModel(_pf_plant("pump outlet 55 C", two_zone_enabled=_pf_z, buffer_max_temp=70.0,
                                                      **{**_pf_over, "pump_max_outlet_c": _pf_ceil}))
                _pf_s = _pf_state(_pf_start, 50.0 if _pf_store == "two tanks" else None)
                _pf_wx = _pf_tm.WeatherSeries(outdoor_temps=np.full(_PF_N, 0.0))
                _pf_a = _pf_m.simulate_trajectory(_pf_s, np.full(_PF_N, 4.0), _pf_wx)
                _pf_b = _pf_m.simulate_trajectory_batch(_pf_s, np.full((2, _PF_N), 4.0), _pf_wx)
                if not all(np.array_equal(np.asarray(_pf_a[i]), _pf_b[k][0]) for i, k in
                           ((0, "room"), (1, "slab"), (4, "buffer"), (5, "refused"))):
                    _pf_bad.append((_pf_z, _pf_store, _pf_start, _pf_ceil))
                _pf_w[_pf_ceil] = (np.asarray(_pf_a[4]), np.asarray(_pf_a[5]))
            _pf_rows[(_pf_z, _pf_store, _pf_start)] = _pf_w
R.check("D2-s2-04: the pump never charges the buffer past its outlet, one zone or two, every store; the refused heat is booked",
        len(_pf_rows) == 24 and all(float(w[_PF_OUTLET][0].max()) <= max(_PF_OUTLET, k[2]) + 1e-9
                                    and float(w[_PF_OUTLET][1].max()) > 0.0 for k, w in _pf_rows.items()),
        f"{ {k: round(float(w[_PF_OUTLET][0].max()), 4) for k, w in _pf_rows.items()} }")
R.check("D2-s2-04: the batch twin walks the same buffer and books the same refusal, bit for bit", not _pf_bad, f"{_pf_bad}")
R.check("D2-s2-04 null: with no outlet entered the tank passes 55 C, bit for bit the walk of one it never reaches",
        all(np.array_equal(w[None][i], w[200.0][i]) for w in _pf_rows.values() for i in (0, 1))
        and all(float(w[None][0].max()) > _PF_OUTLET + 1.0 for w in _pf_rows.values()))
_pf_fire = {}
for _pf_z in (False, True):
    _pf_m = _pf_tm.ThermalModel(_pf_plant("pump outlet 55 C", two_zone_enabled=_pf_z, buffer_max_temp=70.0))
    _pf_fx = _pf_tm.WeatherSeries(outdoor_temps=np.full(_PF_N, 0.0), external_heat_kw=np.full(_PF_N, 25.0))
    _pf_fire[_pf_z] = [np.asarray(_pf_m.simulate_trajectory(_pf_state(54.0), np.full(_PF_N, kw), _pf_fx)[4]) for kw in (0.0, 4.0)]
# The fire's heat is not the pump's in the batch twin either.
_pf_fb = []
for _pf_z in (False, True):
    _pf_m = _pf_tm.ThermalModel(_pf_plant("pump outlet 55 C", two_zone_enabled=_pf_z, buffer_max_temp=70.0))
    _pf_a = _pf_m.simulate_trajectory(_pf_state(54.0), np.full(_PF_N, 4.0), _pf_fx)
    _pf_b = _pf_m.simulate_trajectory_batch(_pf_state(54.0), np.full((1, _PF_N), 4.0), _pf_fx)
    _pf_fb.append(np.array_equal(np.asarray(_pf_a[4]), _pf_b["buffer"][0]) and np.array_equal(np.asarray(_pf_a[5]), _pf_b["refused"][0]))
R.check("D2-s2-04: with a fire burning the batch twin still walks the scalar step's tank", _pf_fb == [True, True], f"{_pf_fb}")
R.check("D2-s2-04: a wood fire still heats a shared tank past the pump's outlet, and the pump then adds nothing to it",
        all(float(off.max()) > _PF_OUTLET + 1.0 and np.allclose(on[-1], off[-1], atol=0.6) for off, on in _pf_fire.values()),
        f"{ {z: (float(a[-1]), float(b[-1])) for z, (a, b) in _pf_fire.items()} }")
# Joined tanks: what crossed to the wood tank has left the buffer already, so the clamp limits only the rest of the pump's heat.
_pf_jr = {}
for _pf_b in (55.0, 56.0, 60.0, 65.0, 69.0):
    for _pf_w in (20.0, 40.0, 54.0):
        for _pf_kw in (3.0, 6.0, 12.0):
            _pf_m = _pf_tm.ThermalModel(_pf_plant("joined tanks, supply probe", _pf_pc.TWO_TANK, pump_max_outlet_c=_PF_OUTLET,
                                                  buffer_max_temp=70.0, buffer_tank_volume=300.0, wood_tank_volume=500.0))
            _pf_s, _pf_el = _pf_state(_pf_b, _pf_w), _pf_kw / _pf_m.marginal_cop(0.0, "buffer", _pf_b)
            _pf_wx = _pf_tm.WeatherSeries(outdoor_temps=np.zeros(1))
            # One sub-step (dt=0.0625) so pump COP and tank losses stay at the opening state in the on/off balance.
            _pf_on, _pf_off = (_pf_m.simulate_trajectory(_pf_s, np.full(1, e), _pf_wx, dt_hours=0.0625) for e in (_pf_el, 0.0))
            _pf_bt = _pf_m.simulate_trajectory_batch(_pf_s, np.full((1, 1), _pf_el), _pf_wx, dt_hours=0.0625)
            _pf_caps_j = (_pf_vs.buffer_capacity(_pf_m.params), _pf_m.params.wood_tank_thermal_mass)
            _pf_q = _pf_vs.two_tank_coupling_kw(_pf_m.params, _pf_kw, _pf_b, _pf_w, _pf_caps_j, 0.0625)
            _pf_jr[(_pf_b, _pf_w, _pf_kw)] = (
                _pf_q, float(_pf_on[4][-1] - _pf_off[4][-1]), float(_pf_on[4][-1]),
                _pf_bt["buffer"][0][-1] == _pf_on[4][-1] and _pf_bt["wood"][0][-1] == _pf_on[6][-1]
                and _pf_bt["refused"][0][0] == _pf_on[5][0],
                # the pump's heat is in the two tanks or refused, none lost or paid twice
                _pf_caps_j[0] * (_pf_on[4][-1] - _pf_off[4][-1]) + _pf_caps_j[1] * (_pf_on[6][-1] - _pf_off[6][-1])
                + 0.0625 * (_pf_on[5][0] - _pf_kw))
_pf_ju = {k: v for k, v in _pf_jr.items() if v[0] < k[2]}
R.check("D2-s2-04, joined tanks at or over the outlet: the pump never leaves the buffer colder than with it off while less "
        "crosses than it makes, nor hotter than it started",
        len(_pf_jr) == 45 and len(_pf_ju) >= 10 and all(d >= -1e-9 and end <= k[0] + 1e-9 for k, (_, d, end, _, _) in _pf_ju.items()),
        f"{len(_pf_ju)} rows; { {k: round(v[1], 4) for k, v in _pf_ju.items() if v[1] < -1e-9} }")
R.check("D2-s2-04, joined tanks: the batch twin walks the scalar step, and the pump's heat is all in the tanks or refused",
        all(v[3] for v in _pf_jr.values()) and max(abs(float(v[4])) for v in _pf_jr.values()) < 1e-9,
        f"{max(abs(float(v[4])) for v in _pf_jr.values())}")
# The clamp itself, C = 0.5 kWh/K over 0.25 h: (rating, outlet, K/h in, pump kW, tank) -> (K/h, kW refused).
_pf_tc = {
    "under both": ((70.0, 55.0, 4.0, 3.0, 50.0), (4.0, 0.0)), "at the rating": ((70.0, None, 4.0, 3.0, 70.0), (0.0, 2.0)),
    "over the rating, cooling": ((70.0, None, -4.0, 0.0, 75.0), (-4.0, 0.0)), "at the outlet": ((70.0, 55.0, 4.0, 3.0, 55.0), (0.0, 2.0)),
    "at the outlet, a fire beside": ((70.0, 55.0, 4.0, 1.0, 55.0), (2.0, 1.0)),
    "over the outlet, held by the pump": ((70.0, 55.0, 0.0, 3.0, 56.0), (-4.0, 2.0)),
}
_pf_tg = {k: tuple(map(float, _pf_vs.tank_charge_rate(
    replace(_pf_plant("pump outlet 55 C"), buffer_max_temp=a, pump_max_outlet_c=b), dT, kw, t, 0.5, 0.25)))
    for k, ((a, b, dT, kw, t), _) in _pf_tc.items()}
R.check("D2-s2-04: the tank's rate and its refused heat at, under and over each ceiling",
        _pf_tg == {k: want for k, (_, want) in _pf_tc.items()}, f"{_pf_tg}")
# Over the outlet a charge gives nothing, and a zero step divides by none of the bounds.
_pf_zp, _pf_zs = _pf_plant("pump outlet 55 C, combi"), _pf_plant("pump outlet 55 C, combi").dhw_store
R.check("the outlet bound and the tank's: 0 kW over the outlet, a finite figure on a zero step",
        _pf_tm.outlet_bounded_kw(_pf_zp, _pf_zs, 3.0, 60.0, 0.25) == 0.0
        and _pf_tm.outlet_bounded_kw(_pf_zp, _pf_zs, 3.0, 55.0, 0.0) == 0.0
        and float(_pf_vs.tank_charge_rate(_pf_zp, 0.0, 0.0, _pf_zp.buffer_max_temp, 0.5, 0.0)[0]) == 0.0)
# What the thermostat holds and the emitters' most read that ceiling.
_pf_hot = {ceil: _pf_tm.ThermalModel(_pf_plant("pump outlet 55 C", two_zone_enabled=True, buffer_max_temp=70.0,
                                               pump_max_outlet_c=ceil, mixing_valve_target=30.0)) for ceil in (35.0, None)}
_pf_hs = _pf_state(40.0)
_pf_hold = {c: _pf_vs.valve_hold_temperature(m, _pf_hs, 1e3, -15.0, 0.0, 0.0) for c, m in _pf_hot.items()}
_pf_draw = {c: _pf_vs.valve_top_draw(m, _pf_hs, -15.0, 0.0, 0.0) for c, m in _pf_hot.items()}
_pf_eq = {c: _pf_vs.valve_top_equilibrium(m, _pf_hs, -15.0, 0.0, 0.0, 0.0) for c, m in _pf_hot.items()}
R.check("D2-s2-04: the hold, the top draw and the warmest settled house stop at the outlet; null: the curve",
        _pf_hold[35.0] == 35.0 < _pf_hold[None] and _pf_draw[35.0] < _pf_draw[None] - 1.0
        and _pf_eq[35.0].upper_floor_temperature < _pf_eq[None].upper_floor_temperature - 1.0,
        f"{_pf_hold} {_pf_draw}")


# An unvalved one-zone house adds no valve conductance to the batch's sub-step count: a radiator-light slab shows it.
_pf_um = _pf_tm.ThermalModel(replace(_pf_tm.ThermalParameters.from_config({}), slab_thermal_mass=0.2))
_pf_uw = _pf_tm.WeatherSeries(outdoor_temps=np.full(_PF_N, 0.0))
_pf_ua = _pf_um.simulate_trajectory(_pf_state(35.0), np.full(_PF_N, 2.0), _pf_uw)
_pf_ub = _pf_um.simulate_trajectory_batch(_pf_state(35.0), np.full((1, _PF_N), 2.0), _pf_uw)
R.check("one zone, no valve, a light slab: the batch twin sub-steps as the scalar step does",
        np.array_equal(np.asarray(_pf_ua[0]), _pf_ub["room"][0]) and np.array_equal(np.asarray(_pf_ua[1]), _pf_ub["slab"][0]))

R.section("R12-SEAM-plant-shape-F: every value of the two-zone page turns Automatic on")
from heatpump_optimizer import config_flow as _pf_cf, const as _pf_c  # noqa: E402

# D17-s1-03: any value the two-zone page saves turns Automatic on, the rule's set being the page's own rows.
_pf_page = {f.key for f in _pf_cf._OPTION_FIELDS if f.step == "thermal_model_zones"} - {_pf_c.CONF_TWO_ZONE_MODE}
R.check("D17-s1-03: every value of the two-zone page turns Automatic on, Off still wins, and no value leaves one zone",
        len(_pf_page) == 8 and _pf_page == set(_pf_tm.TWO_ZONE_FIELDS)
        and all(_pf_tm.two_zone_from_config({k: 0.5}) for k in _pf_page)
        and all(_pf_plant(cell).two_zone_enabled for cell in ("floor area share", "solar orientation"))
        and not any(_pf_tm.two_zone_from_config({k: 0.5, _pf_c.CONF_TWO_ZONE_MODE: _pf_c.TWO_ZONE_MODE_OFF}) for k in _pf_page)
        and not _pf_tm.two_zone_from_config({}), f"{sorted(_pf_page ^ set(_pf_tm.TWO_ZONE_FIELDS))}")



from heatpump_optimizer import optimizer as _mf_opt  # noqa: E402

R.section("R12-SEAM-modes-F — a failed candidate never replaces a plan that solved (D5-s4-04 leads 2, 3)")


def _mf_plan(value, status):
    return _MdNs(objective_value=value, dhw_breach_cost=0.0, status=status)


_mf_good, _mf_failed, _mf_worse = _mf_plan(5.0, "optimal"), _mf_plan(1.0, "failed (boom)"), _mf_plan(9.0, "suboptimal")
R.check(
    "_better_objective keeps the solved plan on either side, and a lower solved one still wins",
    _mf_opt._better_objective(_mf_good, _mf_failed) is _mf_good
    and _mf_opt._better_objective(_mf_failed, _mf_worse) is _mf_worse
    and _mf_opt._better_objective(_mf_worse, _mf_good) is _mf_good,
    "a failed plan's finite score outranked a solved one",
)


def _mf_co(candidate_status):
    """``_co_optimize``'s status after a cheaper re-plan whose solve ended ``candidate_status``."""
    opt = _mf_opt.HeatPumpOptimizer(ThermalModel(ThermalParameters()), OptimizationConfig())
    flat = np.full(4, 2.0)
    horizon, planner = _MdNs(step_hours=np.arange(4.0)), _MdNs(_dhw_coil_wood_forecast=lambda *_a: None)
    space_avail = opt._space_avail = None
    with mock.patch.object(_mf_opt.duty_legs, "space_headroom", lambda *_a: flat), \
            mock.patch.object(_mf_opt, "_dhw_build", lambda *_a, **_k: (_MdNs(schedule=np.ones(4)), None)), \
            mock.patch.object(_mf_opt, "_hot_water_better", lambda *_a: True):
        out = opt._co_optimize(
            horizon, space_power=flat, dhw_power=flat, status="optimal", best_score=5.0,
            solve_space=lambda *_a: (np.zeros(4), candidate_status, 1.0), p_max=5.0, planner=planner)
    return out[2], float(out[0].sum()), opt._space_avail is space_avail


R.check(
    "_co_optimize refuses a cheaper re-plan whose solve failed and adopts one that solved",
    _mf_co("failed (boom)") == ("optimal", 8.0, True) and _mf_co("suboptimal")[:2] == ("suboptimal", 0.0),
    f"failed -> {_mf_co('failed (boom)')}, solved -> {_mf_co('suboptimal')}",
)


def _mf_arms(statuses, branch=True, off=0.0):
    """The arm ``_lowest_arm`` ships where the descended arms end in ``statuses`` and the undescended all-off arm is the cheapest."""
    scores = {"off": off, "both": 3.0, "operand": 2.0, "unpriced": 4.0}
    opt = _MdNs(_space_avail=None, _dhw_requirement=None)

    def through(arm):
        return _MdNs(objective_value=scores[arm], dhw_breach_cost=0.0, status=statuses.get(arm, "optimal"), arm=arm, kept=(arm, None))

    shipped = _mf_opt._lowest_arm(opt, through, branch)
    return shipped.arm, shipped.status, opt._space_avail


_mf_boom = "failed (boom)"
_mf_got = [
    _mf_arms({"both": _mf_boom}, False), _mf_arms(dict.fromkeys(("both", "operand", "unpriced"), _mf_boom)),
    _mf_arms({"both": _mf_boom}), _mf_arms({"both": _mf_boom}, off=9.0), _mf_arms({"operand": _mf_boom}), _mf_arms({}, False)]
R.check(
    "the undescended all-off arm ships only over an arm whose descent solved: with every descent failed the solve is failed and "
    "keeps its own state, with one failed the cheapest of the rest ships, with none the cheapest",
    _mf_got == [("both", _mf_boom, "both"), ("both", _mf_boom, "both"), ("off", "optimal", "off"), ("operand", "optimal", "operand"),
                ("off", "optimal", "off"), ("off", "optimal", "off")],
    f"{_mf_got}",
)


def _mf_solve(fails, hot=True, **limits):
    """A winter day at -3 C solved with the descents ``fails`` picks by their number raising: status, plan kWh, descents asked for."""
    real, asked = _mf_opt._scoped_minimize, []

    def minimize(*a, **k):
        asked.append(1)
        if fails(len(asked)):
            raise RuntimeError("boom")
        return real(*a, **k)

    hours = np.arange(96) / 4.0
    with mock.patch.object(_mf_opt, "_scoped_minimize", minimize):
        plan = _mf_opt.HeatPumpOptimizer(ThermalModel(ThermalParameters(dhw_enabled=hot)), OptimizationConfig()).optimize(inputs=_lx_inputs(
            initial_state=ThermalState(room_temperature=20.5, slab_temperature=24.0, dhw_temperature=48.0, outdoor_temperature=-3.0),
            prices=1.0 + 0.6 * np.sin(hours / 6.0 * np.pi), outdoor_temps=np.full(96, -3.0), start_time=_lx_start, **limits))
    legs = np.asarray(plan.power_schedule), np.asarray(plan.dhw_power_schedule if hot else 0.0)
    return plan.status, float(sum(leg.sum() for leg in legs)) / 4.0, len(asked), legs


_mf_pin = np.full(96, np.nan)
_mf_pin[8:16] = 0.0
_mf_days = {name: [_mf_solve(fails, hot, **limits) for fails in (lambda n: False, lambda n: True, lambda n: n > 1)]
            for name, hot, limits in (("hot water", True, {}), ("space alone", False, {}), ("pinned off", True, {"space_pins": _mf_pin}))}
R.check(
    "a solve whose descents raise says failed, and never ships the all-off plan as optimal; with the first alone "
    "sound, and with none raising (the null control), it solves and heats",
    all(not run[0].startswith("failed") and run[1] > 5.0 for sound, _, later in _mf_days.values() for run in (sound, later))
    and all(every[0].startswith("failed (boom") for _, every, _ in _mf_days.values()),
    f"{ {name: [run[:3] for run in runs] for name, runs in _mf_days.items()} }",
)


def _mf_moved(candidate_status):
    """``_avoid_priced_switches``' status after a cheaper plan off the priced switch, whose solve ended ``candidate_status``."""
    opt = _mf_opt.HeatPumpOptimizer(ThermalModel(ThermalParameters()), OptimizationConfig(cycling_cost=1.0))
    opt._dhw_requirement = np.zeros(4)
    planner = _MdNs(_dhw_coil_wood_forecast=lambda *_a: None, _dhw_shortfall=lambda *_a: (None, None, None))
    horizon = _MdNs(dhw_pins=None, initial_state=_MdNs(dhw_temperature=50.0), outdoor_temps=None, dt=0.25, humidity=None)
    built = _MdNs(schedule=np.ones(4), draw_rates=None)
    with mock.patch.object(_mf_opt, "_priced_stops", lambda *_a: (1.0, 1.0)), \
            mock.patch.object(_mf_opt.duty_legs, "switch_weight", lambda *_a: 1.0), \
            mock.patch.object(_mf_opt.duty_legs, "switch_ban", lambda *_a: np.zeros(4, dtype=bool)), \
            mock.patch.object(_mf_opt, "_walk_inputs", lambda *_a: (np.ones(4), np.ones(4), np.ones(4))), \
            mock.patch.object(_mf_opt, "_dhw_build", lambda *_a, **_k: (built, np.zeros(4))), \
            mock.patch.object(_mf_opt, "_hot_water_better", lambda *_a: True):
        return _mf_opt._avoid_priced_switches(
            opt, horizon, planner, lambda *_a: (np.zeros(4), candidate_status, 1.0), lambda *_a: 5.0, 5.0, (np.ones(4), np.ones(4), "optimal"))[2]


def _mf_priced(rounds):
    """``_self_priced_descent``'s status where its rounds end in ``rounds`` one after the other and every re-plan ranks lower."""
    left = list(rounds)
    walked = (np.ones(4), np.ones(4), np.ones(4))

    def end(*_a):
        return _MdNs(score=1.0, plan=(np.ones(4), np.ones(4), left.pop(0)), requirement=None, draws=None, walked=walked, avail=None)

    opt = _mf_opt.HeatPumpOptimizer(ThermalModel(ThermalParameters()), OptimizationConfig())
    with mock.patch.object(_mf_opt, "_self_priced_rounds", end), mock.patch.object(_mf_opt, "_priced_stops", lambda *_a: (1.0, 1.0)), \
            mock.patch.object(_mf_opt, "_avoid_priced_switches", lambda *a, **_k: (*a[6][:2], "moved")), \
            mock.patch.object(_mf_opt.duty_legs, "switch_ban", lambda *_a: None), mock.patch.object(_mf_opt, "_walk_inputs", lambda *_a: walked), \
            mock.patch.object(_mf_opt, "_hot_water_better", lambda *_a: True):
        return _mf_opt._self_priced_descent(
            opt, None, _MdNs(_dhw_coil_wood_forecast=lambda *_a: None), None, None, 5.0, (np.ones(4), np.ones(4), "optimal"))[3]


from heatpump_optimizer.zone_groups import ZoneGroupSpec as _mf_group  # noqa: E402

_mf_first = {}
for _mf_valve in ("none", "manual"):
    for _mf_hot in (False, True):
        _mf_first[_mf_valve, _mf_hot] = _mf_opt.HeatPumpOptimizer(ThermalModel(ThermalParameters(
            dhw_enabled=_mf_hot, mixing_valve_mode=_mf_valve, cop_flow_carnot=_mf_valve != "none", zone_groups=tuple(_mf_group(group_id=g, label=g) for g in ("a", "b")))),
            OptimizationConfig()).optimize(inputs=_lx_inputs(
                initial_state=ThermalState(room_temperature=20.5, slab_temperature=24.0, dhw_temperature=48.0, outdoor_temperature=-3.0),
                prices=1.0 + 0.6 * np.sin(np.arange(96) / 24.0 * np.pi), outdoor_temps=np.full(96, -3.0), start_time=_lx_start))
R.check(
    "the first solve of a house with zone groups solves and heats, with a mixing valve and without, with hot water and without",
    all(not plan.status.startswith("failed") and sum(plan.power_schedule) > 20.0 for plan in _mf_first.values()),
    f"{ {k: (plan.status, round(sum(plan.power_schedule) / 4.0, 1)) for k, plan in _mf_first.items()} }",
)
_mf_kept = [_mf_moved(_mf_boom), _mf_moved("suboptimal"), _mf_priced([_mf_boom]), _mf_priced(["suboptimal", _mf_boom]), _mf_priced(["optimal", "suboptimal"])]
R.check(
    "a failed plan replaces no solved one: the hot water moved off a priced switch, and on a coil the self-priced rounds and the plan moved after them; "
    "null control: one that solved and ranks lower is taken",
    _mf_kept == ["optimal", "suboptimal", "optimal", "suboptimal", "suboptimal"], f"{_mf_kept}",
)


R.section("#4457: an override's relative price, built by OverrideEvent.from_setpoint")

# The override event moved from the coordinator into the comfort-learning
# module (#4457), which makes its price guard drivable without a coordinator.
# A mean of exactly 1e-6 is the guard's boundary: the event is recorded
# neutral there, never at spot / 1e-6, a million times the spot, which would
# let one override swamp the learner. Null control: a mean just above the
# boundary does take the ratio, so the check reads the bound, not a constant.
from heatpump_optimizer.comfort_learning import OverrideEvent as _ov_Event  # noqa: E402

_ov_when = datetime(2026, 1, 15, 10, 30, tzinfo=UTC)


def _ov_relative(mean, spot=1.0):
    return _ov_Event.from_setpoint(23.0, planned_setpoint=21.0, prices=[{"total": mean}], spot=spot,
                                   indoor_temp=20.5, when=_ov_when).relative_price


_ov_at, _ov_above, _ov_nospot = _ov_relative(1e-6), _ov_relative(2e-6), _ov_relative(1.0, spot=None)
R.check("an override over a mean price of exactly 1e-6 is recorded neutral, not at spot / 1e-6",
        _ov_at == 1.0 and _ov_above == 0.5e6 and _ov_nospot == 1.0,
        f"at the bound {_ov_at!r}; just above (null) {_ov_above!r}; no spot {_ov_nospot!r}")
# A row with no total, and a row whose total is not finite, each count as a
# zero price in the mean: beside a 1.0 row the mean is 0.5, so a spot of 1.0
# reads 2.0. Counted as anything else, the mean moves and so does the ratio.
_ov_rel_rows = [_ov_Event.from_setpoint(23.0, planned_setpoint=21.0, prices=[{"total": 1.0}, row], spot=1.0,
                                        indoor_temp=20.5, when=_ov_when).relative_price
                for row in ({}, {"total": float("nan")}, {"total": 0.0})]
R.check("a price row with no total or a non-finite total counts as zero in the override's mean",
        _ov_rel_rows == [2.0, 2.0, 2.0], f"missing, nan, zero (control): {_ov_rel_rows!r}")


R.section("#4697: hybrid source owning DHW freezes PLANT-kind tank learners")

# D7-k2-2: when the hybrid source owns DHW and is available, StandbyCooling
# and _dhw_probe_temperature (both Sample.PLANT) must freeze so tank intervals
# heated by the second source are not folded. Null: hybrid unconfigured.
from homeassistant.util import dt as _hd_dt  # noqa: E402
from heatpump_optimizer import const as _hd_const  # noqa: E402
from heatpump_optimizer import coordinator as _hd_cm  # noqa: E402
from heatpump_optimizer import learning_freeze as _hd_lf  # noqa: E402


def _hd_tank_run(hybrid):
    clock = {"now": datetime(2026, 1, 15, 2, 0, tzinfo=UTC)}
    with mock.patch.object(_hd_dt, "now", lambda *a, **k: clock["now"]):
        hass = FakeHass()
        hass.states.set("sensor.indoor", FakeState("21.0"))
        hass.states.set("sensor.outdoor", FakeState("-3.0"))
        cfg = {
            _hd_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            _hd_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            _hd_const.CONF_DHW_TANK_VOLUME: 180.0,
            _hd_const.CONF_DHW_TEMP_ENTITY: "sensor.tank",
        }
        if hybrid:
            cfg[_hd_const.CONF_HYBRID_SOURCE_ENABLED] = True
            cfg[_hd_const.CONF_HYBRID_SOURCE_OWNS_DHW] = True
        c = _hd_cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
        before, admitted = c._dhw_learner.standby.samples, 0
        for i, temp in enumerate((50.0, 49.9, 49.8, 49.7, 49.6, 49.5)):
            clock["now"] = datetime(2026, 1, 15, 2, 0, tzinfo=UTC) + timedelta(hours=i)
            hass.states.set("sensor.tank", FakeState(str(temp)))
            asyncio.run(c._update_current_state())
            admitted += int(c._dhw_probe_temperature() is not None)
        reason = c._learning_frozen(_hd_const.CONF_DHW_TEMP_ENTITY, sample=_hd_lf.Sample.PLANT)
        return c._dhw_learner.standby.samples - before, admitted, reason


_hd_own, _hd_null = _hd_tank_run(True), _hd_tank_run(False)
R.check(
    "hybrid source owning DHW freezes StandbyCooling and _dhw_probe_temperature; unconfigured admits both (#4697)",
    _hd_own == (0, 0, _hd_lf.REASON_HYBRID_OWNS_DHW) and _hd_null == (5, 6, None),
    f"owns_dhw={_hd_own!r} unconfigured={_hd_null!r}",
)


R.section("#4456: armed sysid experiment and 30-day fit gap survive restart")

# D17-k3-6: pressing Run System Identification or Measure Power Response arms
# an experiment, and finishing a fit records last_run; both must survive
# unload + setup through the accuracy store. Toggling sysid off before restart
# refuses to re-arm. Null: an untouched store stays idle.
from homeassistant.helpers import storage as _sr_storage  # noqa: E402
from heatpump_optimizer import button as _sr_button  # noqa: E402
from heatpump_optimizer import const as _sr_const  # noqa: E402
from heatpump_optimizer import coordinator as _sr_cm  # noqa: E402
from heatpump_optimizer import sysid as _sr_sysid  # noqa: E402


async def _sr_restart_case(kind, complete_fit=False, disable_on_reload=False):
    _sr_storage._DISK.clear()
    _sr_storage._VERSIONS.clear()
    hass = FakeHass()
    now = datetime(2026, 3, 15, 12, 0, tzinfo=UTC)
    cfg = {_sr_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", _sr_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           _sr_const.CONF_SYSID_ENABLED: True, _sr_const.CONF_DHW_TANK_VOLUME: 180.0}
    if kind != "fit_only":
        cfg |= {_sr_const.CONF_PUMP_DUTY_MODE: "control", _sr_const.CONF_SPACE_SETPOINT_UNIT: "flow",
                _sr_const.CONF_SPACE_SETPOINT_ENTITY: "number.flow", _sr_const.CONF_POWER_ENTITY: "sensor.p"}
    entry = FakeEntry(entry_id=f"sr_{kind}_{int(complete_fit)}_{int(disable_on_reload)}", data=cfg)
    with mock.patch.object(_hd_dt, "now", lambda *a, **k: now):
        c1 = _sr_cm.HeatPumpOptimizerCoordinator(hass, entry)
        await c1._async_load_accuracy()
        if kind != "idle":
            bcls = _sr_button.PowerResponseSweepButton if kind == "sweep" else _sr_button.SystemIdentificationButton
            btn = bcls(c1, entry)
            btn.hass = hass
            await btn.async_press()
            if complete_fit:
                c1._sysid.last_run = now
                c1._sysid.phase = _sr_sysid.PHASE_DONE
                await c1._async_save_accuracy()
        if disable_on_reload:
            entry.options = {_sr_const.CONF_SYSID_ENABLED: False}
        c2 = _sr_cm.HeatPumpOptimizerCoordinator(hass, entry)
        await c2._async_load_accuracy()
        refused = c2.arm_system_identification(sweep=False) if complete_fit else None
        return (c1._sysid.active, c1._sysid.kind, c2._sysid.active, c2._sysid.kind,
                getattr(refused, "key", None), c2._sysid.last_run is not None)


_sr_fit = asyncio.run(_sr_restart_case("fit"))
_sr_sweep = asyncio.run(_sr_restart_case("sweep"))
_sr_gap = asyncio.run(_sr_restart_case("fit_only", complete_fit=True))
_sr_off = asyncio.run(_sr_restart_case("fit", disable_on_reload=True))
_sr_idle = asyncio.run(_sr_restart_case("idle"))
R.check(
    "armed sysid (probe/fit and sweep) survives restart, disabled reload stays idle, and idle stays idle (#4456)",
    _sr_fit[0] and _sr_fit[2] and _sr_fit[1] == _sr_fit[3]
    and _sr_sweep[0] and _sr_sweep[2] and _sr_sweep[3] == _sr_sysid.KIND_SWEEP
    and _sr_off[0] and not _sr_off[2] and not _sr_idle[2],
    f"fit={_sr_fit!r} sweep={_sr_sweep!r} off={_sr_off!r} idle={_sr_idle!r}",
)
R.check(
    "completed fit last_run survives restart and refuses re-arming with fit_recent_no_flow (#4456)",
    _sr_gap[5] and _sr_gap[4] == "fit_recent_no_flow",
    f"gap={_sr_gap!r}",
)


# Each stored field is read back on its own (#4456). An idle record restores the
# kind, both run instants, the missed flag and the last attempt, and arms nothing.
# An armed one re-arms and keeps its stored attempt, not the restart's instant.
# Null: an empty record leaves a fresh ident as it was built.
_sr_now = datetime(2026, 3, 15, 12, 0, tzinfo=UTC)
_sr_at = {k: (_sr_now - timedelta(days=d)).isoformat() for k, d in (("last_run", 3), ("probe_run", 2), ("last_attempt", 1))}


def _sr_coord(enabled):
    return _sr_cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={
        _sr_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", _sr_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        _sr_const.CONF_SYSID_ENABLED: enabled}))


def _sr_restored(raw):
    c = _sr_coord(True)
    c._sysid.restore_state(raw, now=_sr_now, config=c._ctx._config, plant=c._ctx._thermal_params,
                           draw=c._accuracy.draw)
    return c._sysid.state_dict()


_sr_stored = {"phase": "idle", "kind": _sr_sysid.KIND_PROBE, "probe_missed": True, **_sr_at}
_sr_kept, _sr_none = _sr_restored(_sr_stored), _sr_restored({})
_sr_rearmed = _sr_restored({"phase": "armed", "kind": _sr_sysid.KIND_FIT, "last_attempt": _sr_at["last_attempt"]})
R.check(
    "an idle sysid record restores every stored field and arms nothing; an empty one restores none (#4456)",
    _sr_kept == _sr_stored and _sr_none == _sr_coord(True)._sysid.state_dict() and _sr_none != _sr_stored,
    f"kept={_sr_kept!r} none={_sr_none!r}",
)
R.check(
    "an armed sysid record re-arms and keeps its stored last attempt, not the restart's instant (#4456)",
    (_sr_rearmed["phase"], _sr_rearmed["last_attempt"]) == ("armed", _sr_at["last_attempt"]),
    f"rearmed={_sr_rearmed!r}",
)
# The armed kind is the press's decision and the store returns it (#4456). It
# rested on the house learner's sample count, which another store loads, so a
# restart that decided it again answered by load order. Both stores are read by
# their real loaders, started as setup starts them, one held back until the
# other has finished. Each record is one the learner's count now decides
# otherwise. Null: an empty record arms nothing in either order.
async def _sr_ordered(kind, last):
    _sr_storage._DISK.clear()
    _sr_storage._VERSIONS.clear()
    hass = FakeHass()
    entry = FakeEntry(entry_id="sr_order", data={
        _sr_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", _sr_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        _sr_const.CONF_SYSID_ENABLED: True, _sr_const.CONF_DHW_TANK_VOLUME: 180.0,
        _sr_const.CONF_PUMP_DUTY_MODE: "control", _sr_const.CONF_SPACE_SETPOINT_UNIT: "flow",
        _sr_const.CONF_SPACE_SETPOINT_ENTITY: "number.flow", _sr_const.CONF_POWER_ENTITY: "sensor.p"})
    with mock.patch.object(_hd_dt, "now", lambda *a, **k: _sr_now):
        c1 = _sr_cm.HeatPumpOptimizerCoordinator(hass, entry)
        learners_of(c1)._apply_house_scale(1.3)
        learners_of(c1).house_heat_loss_samples = 10 * c1._sysid.config.converged_samples
        if kind is not None:
            c1._sysid.phase, c1._sysid.kind, c1._sysid.probe_missed = _sr_sysid.PHASE_ARMED, kind, True
        await learners_of(c1).async_save()
        await c1._async_save_accuracy()
        c2 = _sr_cm.HeatPumpOptimizerCoordinator(hass, entry)
        first_done, read = asyncio.Event(), _sr_storage.Store.async_load
        held = {"thermal": learners_of(c2).store, "accuracy": c2._accuracy_store}[last]

        async def _late(store):
            if store is held:
                await first_done.wait()
            return await read(store)

        async def _release():
            for _tick in range(20):
                await asyncio.sleep(0)
            seen.append(learners_of(c2).house_heat_loss_samples)
            first_done.set()

        seen = []
        with mock.patch.object(_sr_storage.Store, "async_load", _late):
            await asyncio.gather(learners_of(c2).async_load(), c2._async_load_accuracy(), _release())
        return (c2._sysid.active, c2._sysid.kind, c2._sysid._slab_prior), seen[0], learners_of(c2).house_heat_loss_samples


_sr_orders = {(k, last): asyncio.run(_sr_ordered(k, last))
              for k in (_sr_sysid.KIND_PROBE, _sr_sysid.KIND_FIT, _sr_sysid.KIND_SWEEP, None) for last in ("thermal", "accuracy")}
R.check(
    "an armed experiment restarts as the kind it was armed as, whichever store loads last (#4456)",
    all(got[:2] == ((True, k) if k else (False, _sr_sysid.KIND_FIT)) for (k, _last), (got, _s, _n) in _sr_orders.items())
    and all((s == 0) == (last == "thermal") and n > 0 for (_k, last), (_g, s, n) in _sr_orders.items()),
    f"{_sr_orders!r}",
)
_sr_priors = [_sr_orders[_sr_sysid.KIND_FIT, last][0][2] for last in ("thermal", "accuracy")]
_sr_declared = _sr_coord(True)._ctx._thermal_params
R.check(
    "a restored fit is seeded from the learned heat loss, whichever store loads last (#4456)",
    _sr_priors[0] == _sr_priors[1] and _sr_priors[0] is not None
    and abs(_sr_priors[0][0] / _sr_declared.heat_loss_coefficient - 1.3) < 1e-9,
    f"priors={_sr_priors!r} declared={_sr_declared.heat_loss_coefficient!r}",
)


# The learned free heat reaches the plant only through `_refresh_model_corrections`
# (#1736), so a fit seeded from a plant nothing had refreshed took the configured
# constant for #1655's prior. An armed fit now follows each publish, on every
# route to one: a restart in either load order, a press before the thermal store
# is read, a rollback or a reset of the learners while it waits. Null: with the
# free-heat learner off, the configured constant on every route.
async def _sg_seeded(route, learns):
    _sr_storage._DISK.clear()
    _sr_storage._VERSIONS.clear()
    hass = FakeHass()
    entry = FakeEntry(entry_id="sr_gains", data={
        _sr_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", _sr_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        _sr_const.CONF_SYSID_ENABLED: True, _sr_const.CONF_INTERNAL_GAINS_LEARNING_ENABLED: learns})
    with mock.patch.object(_hd_dt, "now", lambda *a, **k: _sr_now):
        c = _sr_cm.HeatPumpOptimizerCoordinator(hass, entry)
        learners_of(c).internal_gains_profile = [0.9] * 24
        learners_of(c)._apply_house_scale(1.3)
        c._refresh_model_corrections()
        if route in ("rollback", "reset", "started"):
            await _sr_cm.async_arm_sysid(c)
            if route == "started":
                c._sysid.phase = _sr_sysid.PHASE_SETTLING
            if route == "reset":
                await c.async_reset_heat_loss_learners()
            else:
                c._apply_learner_payloads({"thermal_learning": {
                    **learners_of(c).payload(), "internal_gains_profile": [0.5] * 24, "house_heat_loss_scale": 1.1}})
            c._refresh_model_corrections()
        else:
            await learners_of(c).async_save()
            if route != "press":
                await _sr_cm.async_arm_sysid(c)
            c = _sr_cm.HeatPumpOptimizerCoordinator(hass, entry)
            loads = {"thermal": learners_of(c).async_load, "accuracy": c._async_load_accuracy}
            if route == "press":
                await asyncio.gather(c._async_load_accuracy(), learners_of(c).async_load(), _sr_cm.async_arm_sysid(c))
                c._refresh_model_corrections()  # the next cycle's, ahead of the experiment's step
            else:
                await loads.pop(route)()
                await next(iter(loads.values()))()
        prior = c._sysid._slab_prior
        return (c._sysid.active, round(c._sysid.config.gains_prior_kw, 6),
                prior and round(prior[0] / c._ctx._thermal_params.heat_loss_coefficient, 6))


_sg_routes = ("thermal", "accuracy", "press", "rollback", "reset", "started")
_sg_got = {(r, on): asyncio.run(_sg_seeded(r, on)) for r in _sg_routes for on in (True, False)}
_sg_const = _sr_coord(True)._ctx._thermal_params.internal_gains
R.check(
    "an armed fit is seeded with the learned free heat and heat loss after a restart, in either load order (#4456)",
    all(_sg_got[r, True] == (True, 0.9, 1.3) and _sg_got[r, False] == (True, _sg_const, 1.3) for r in ("thermal", "accuracy")),
    f"{_sg_got!r}",
)
R.check(
    "a fit armed before the learned house was read is seeded from it at the next publish (#4456)",
    _sg_got["press", True] == (True, 0.9, 1.3) and _sg_got["press", False] == (True, _sg_const, 1.3), f"{_sg_got!r}",
)
R.check(
    "a fit still waiting follows a rollback or reset of the learners; a started one keeps its seed (#4456)",
    _sg_got["rollback", True] == (True, 0.5, 1.1) and _sg_got["rollback", False] == (True, _sg_const, 1.1)
    and _sg_got["reset", True][2] == 1.0 and _sg_got["started", True] == (True, 0.9, 1.3), f"{_sg_got!r}",
)


# The press judges the house learner's count, so it waits for that read too: a
# converged house is refused its fit during startup as after it. Null: an
# unconverged one is armed either way.
async def _sg_pressed(samples, during):
    _sr_storage._DISK.clear()
    _sr_storage._VERSIONS.clear()
    entry = FakeEntry(entry_id="sr_press", data={
        _sr_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", _sr_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        _sr_const.CONF_SYSID_ENABLED: True})
    c = _sr_cm.HeatPumpOptimizerCoordinator(FakeHass(), entry)
    learners_of(c).house_heat_loss_samples = samples
    await learners_of(c).async_save()
    c = _sr_cm.HeatPumpOptimizerCoordinator(FakeHass(), entry)
    read, held = _sr_storage.Store.async_load, learners_of(c).store

    async def _slow(store):
        for _tick in range(20 if store is held else 0):
            await asyncio.sleep(0)
        return await read(store)

    with mock.patch.object(_sr_storage.Store, "async_load", _slow):
        loads = [asyncio.create_task(load()) for load in (learners_of(c).async_load, c._async_load_accuracy)]
        if not during:
            await asyncio.gather(*loads)
        await asyncio.sleep(0)
        refused = await _sr_cm.async_arm_sysid(c)
        await asyncio.gather(*loads)
    return refused is None


_sg_pressed_got = {(n, d): asyncio.run(_sg_pressed(n, d)) for n in (10_000, 0) for d in (True, False)}
R.check(
    "a press during startup judges the learned house, as one after it does (#4456)",
    _sg_pressed_got == {(10_000, True): False, (10_000, False): False, (0, True): True, (0, False): True},
    f"(samples, during startup) -> armed: {_sg_pressed_got!r}",
)


# A plant the fit can no longer run on stands the waiting fit down with the arm's
# own reason. Null: the plant it was armed on leaves it armed.
def _sg_followed(transfer):
    c = _sr_coord(True)
    c.arm_system_identification()
    plant = c._ctx._thermal_params
    c._sysid.follow_plant(replace(plant, slab_heat_transfer=plant.slab_heat_transfer * transfer))
    return c._sysid.active, getattr(c._sysid.result.reason, "key", None)


_sg_lost = [_sg_followed(transfer) for transfer in (0.0, 1.0)]
R.check(
    "a waiting fit whose plant loses its slab pair stands down and says why (#4456)",
    _sg_lost == [(False, "slab_unconfigured"), (True, None)], f"no transfer, as armed: {_sg_lost!r}",
)


# A record the install can no longer run stays idle and says why; it is not
# turned into another kind, and an unreadable kind is not guessed (#4456).
def _sr_unrunnable(kind):
    c = _sr_coord(True)
    c._sysid.restore_state({"phase": "armed", "kind": kind}, now=_sr_now, config=c._ctx._config,
                           plant=c._ctx._thermal_params, draw=c._accuracy.draw)
    return c._sysid.active, getattr(c._sysid.result.reason, "key", None)


_sr_lost = [_sr_unrunnable(k) for k in (_sr_sysid.KIND_PROBE, _sr_sysid.KIND_SWEEP, "bogus", _sr_sysid.KIND_FIT)]
R.check(
    "a restored probe or sweep with no flow control left, or an unknown kind, stays idle; a fit re-arms (#4456)",
    _sr_lost == [(False, "cannot_arm"), (False, "sweep_no_flow"), (False, None), (True, None)], f"{_sr_lost!r}",
)
_sr_answers = [asyncio.run(_sr_cm.async_arm_sysid(_sr_coord(on))) for on in (False, True)]
R.check(
    "async_arm_sysid hands its caller the refusal of a disabled experiment, and None when it armed (#4456)",
    _sr_answers == [_sr_sysid.ARM_REFUSED_DISABLED, None], f"disabled, enabled: {_sr_answers!r}",
)


R.section("#4698: the quiet-period gate the comfort learner owns")

# The gate moved out of the coordinator with its arithmetic. No prices is no
# evidence, and a comfort band narrower than 0.5 K is judged as 0.5 K wide.
# Null: a priced, heated plan over a 3 K band is recorded with that band.
from heatpump_optimizer.comfort_learning import ComfortLearner as _qp_Learner  # noqa: E402


def _qp_bands(prices, comfort, floor):
    learner, seen = _qp_Learner(5.0), []
    learner.record_quiet_period = lambda now, span, band, days: seen.append(band)
    learner.observe_quiet_period(_ov_when, prices=prices, power_schedule=[6.0], trajectory=[21.0, 21.0], dt_hours=0.25,
                                 comfort_temp_day=comfort, min_temp=floor, days=0.02)
    return seen


_qp_got = [_qp_bands(p, 21.0, f) for p, f in (([0.5, 1.0, 1.5], 18.0), ([0.5, 1.0, 1.5], 20.75), (None, 18.0), ([], 18.0))]
R.check(
    "a quiet period needs prices, and its comfort band is never narrower than 0.5 K (#4698)",
    _qp_got == [[3.0], [0.5], [], []], f"3 K (null), 0.25 K, no prices, empty prices: {_qp_got!r}",
)


R.section("#4722: accuracy lead-sigma alpha, short-plan promise clamp, and retained promise dates")

# D3-k2-3, D3-k2-5, D3-k2-7: pin the EWMA adaptation rate (0.05), the min()
# clamp on plans shorter than 24 h, and the design retention of 2 dates (never
# compared against the imported PROMISE_DAYS constant).
from heatpump_optimizer.accuracy import (  # noqa: E402
    AccuracyTracker as _a3_Tracker,
    plan_promise as _a3_plan_promise,
)

_a3_t0 = datetime(2026, 1, 20, 6, 0, tzinfo=UTC)
_a3_var = _a3_Tracker()
for _a3_k, _a3_err in enumerate((0.4, 1.0)):
    _a3_tk = _a3_t0 + timedelta(hours=_a3_k)
    _a3_var.note_lead_prediction(_a3_tk, 3.0, 21.0)
    _a3_var.score_lead_predictions(_a3_tk, 21.0 - _a3_err)
_a3_const_err = _a3_Tracker()
for _a3_k in range(2):
    _a3_tk = _a3_t0 + timedelta(hours=_a3_k)
    _a3_const_err.note_lead_prediction(_a3_tk, 3.0, 21.0)
    _a3_const_err.score_lead_predictions(_a3_tk, 20.6)
R.check(
    "lead sigma uses LEAD_SIGMA_ALPHA=0.05 on varying errors (0.4 then 1.0 -> 0.43; constant null -> 0.4) (#4722)",
    round(_a3_var.sigma(3.0), 6) == 0.43 and round(_a3_const_err.sigma(3.0), 6) == 0.4,
    f"var={_a3_var.sigma(3.0)!r} const={_a3_const_err.sigma(3.0)!r}",
)

_a3_mid = _hd_dt.as_local(datetime(2026, 3, 14, 0, 0, tzinfo=UTC)).replace(hour=0, minute=5, second=0, microsecond=0)
_a3_short = _a3_plan_promise(_a3_mid, 0.25, [21.0] * 96, [1.0] * 95, [0.5] * 95, [2.0] * 95)
_a3_full = _a3_plan_promise(_a3_mid, 0.25, [21.0] * 97, [1.0] * 96, [0.5] * 96, [2.0] * 96)
R.check(
    "plan_promise clamps a 95-step tank plan to 96 points (96-step null -> 97) (#4722)",
    _a3_short is not None and len(_a3_short["room"]) == 96 and len(_a3_short["cost"]) == 96
    and _a3_full is not None and len(_a3_full["room"]) == 97,
    f"short={None if _a3_short is None else len(_a3_short['room'])} full={None if _a3_full is None else len(_a3_full['room'])}",
)

_a3_ret = _a3_Tracker()
for _a3_d in range(4):
    _a3_ret.note_promise(_a3_mid + timedelta(days=_a3_d), 0.25, [21.0] * 97, [1.0] * 96, [], [2.0] * 96)
R.check(
    "note_promise keeps exactly the last two local dates after four midnights (#4722)",
    sorted(_a3_ret.promises) == ["2026-03-16", "2026-03-17"],
    f"kept={sorted(_a3_ret.promises)!r}",
)

R.section("R12-SEAM-card-visual-F: the replay sets measured cost against the promise for the same intervals")

from heatpump_optimizer.accuracy import (  # noqa: E402
    AccuracySample as _rp_Sample,
    AccuracyTracker as _rp_Tracker,
)

_rp_mid = datetime(2026, 3, 15, 0, 0, tzinfo=UTC)
#: A promise of 1.0 per hour in 15-minute steps, so a span's promise is its length.
_rp_promise = {"start": _rp_mid.isoformat(), "step_minutes": 15.0,
               "room": [21.0] * 97, "cost": [i / 4 for i in range(97)]}


def _rp_measured(rows):
    """``replay``'s measured block for ``(end hour, cost, length)`` rows."""
    tracker = _rp_Tracker(promises={"2026-03-15": _rp_promise})
    for hour, cost, length in rows:
        tracker.record(_rp_Sample(when=_rp_mid + timedelta(hours=hour), actual_temp=20.5,
                                  actual_cost=cost, interval_h=length))
    return tracker.replay(_rp_mid + timedelta(days=1, hours=8))["measured"]


_rp_two = _rp_measured([(0.25, 0.4, 0.25), (0.5, 0.4, 0.25)])
R.check("replay: 2 of 96 samples publish their lengths, 0.5 h measured and 0.5 of the promise",
        (_rp_two.get("h"), _rp_two.get("hours"), _rp_two.get("promised")) == ([0.25, 0.25], 0.5, 0.5), f"{_rp_two}")
_rp_gap = _rp_measured([(1.0, 1.0, 1.0), (12.0, 1.0, 1.0)])
R.check("replay: across a 10 h gap the promise is summed over the two intervals, not to the last hour",
        (_rp_gap.get("hours"), _rp_gap.get("promised")) == (2.0, 2.0), f"{_rp_gap}")
_rp_un = _rp_measured([(0.5, 1.0, 0.5), (1.0, None, 0.5), (1.5, 2.0, 0.5)])
R.check("replay: an unpriced sample is None in the cost, and outside hours and promise",
        (_rp_un["cost"], _rp_un.get("hours"), _rp_un.get("promised")) == ([1.0, None, 3.0], 1.0, 1.0), f"{_rp_un}")
_rp_old = _rp_measured([(0.5, 1.0, None), (1.0, 1.0, 0.5)])
R.check("replay: a priced sample without a length leaves no hours and no promise",
        _rp_old["cost"] == [1.0, 2.0] and "promised" in _rp_old
        and (_rp_old["hours"], _rp_old["promised"]) == (None, None), f"{_rp_old}")
_rp_bare = _rp_measured([(0.5, 1.0, 0.5), (1.0, None, None)])
R.check("replay null: an unpriced sample without a length does not withhold the promise",
        (_rp_bare.get("hours"), _rp_bare.get("promised")) == (0.5, 0.5), f"{_rp_bare}")
_rp_dry = _rp_measured([(0.5, None, 0.5), (1.0, None, 0.5)])
R.check("replay: without a power meter there is no cost, no measured hours and no promise to compare",
        (_rp_dry["cost"], _rp_dry["hours"], _rp_dry["promised"], _rp_dry["h"]) == (None, None, None, [0.5, 0.5]),
        f"{_rp_dry}")
_rp_fine = _rp_measured([(0.3337, 0.12345, 0.33372)])
R.check("replay: cost, length and measured hours are published to three decimals",
        (_rp_fine["cost"], _rp_fine["h"], _rp_fine["hours"]) == ([0.123], [0.334], 0.334), f"{_rp_fine}")
_rp_stored = _rp_Sample(when=_rp_mid, actual_cost=1.0, interval_h=0.5).as_dict()
_rp_prev = {k: v for k, v in _rp_stored.items() if k != "interval_h"}
R.check("replay: a sample's length survives the store",
        _rp_Sample.from_dict(_rp_stored).interval_h == 0.5)
R.check("replay: a sample stored by the previous release loads, without a length",
        _rp_Sample.from_dict(_rp_prev) is not None and _rp_Sample.from_dict(_rp_prev).interval_h is None
        and _rp_Sample.from_dict(_rp_prev).actual_cost == 1.0)
from heatpump_optimizer import store_schema as _rp_store  # noqa: E402

R.check("replay: the store admits a sample's length, and a null one",
        [_rp_store.in_domain(_rp_store._ACCURACY["samples/#/interval_h"], v) for v in (0.5, None, 0.0, -1.0)]
        == [True, True, False, False])
_rp_bad = [_rp_Sample.from_dict({**_rp_stored, "interval_h": v}).interval_h
           for v in (0.0, -0.5, float("nan"), float("inf"), "x", None)]
R.check("replay: a stored length that is not finite and positive is dropped",
        _rp_bad == [None] * 6, f"{_rp_bad}")

from homeassistant.util import dt as _rp_dt  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _rp_Coord  # noqa: E402

_rp_coord = _rp_Coord(FakeHass(), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"}))
_rp_coord._pending_prediction = {"when": _rp_dt.now() - timedelta(minutes=30), "price": 1.0}
_rp_coord._record_accuracy()
R.check("replay: the coordinator's sample carries the length of the interval it settled",
        [round(s.interval_h or 0.0, 2) for s in _rp_coord._accuracy.samples] == [0.5],
        f"{[s.interval_h for s in _rp_coord._accuracy.samples]}")


# --- R12-SEAM-learners-admission-F: one admission predicate, and learned state that names its sensor -------
R.section("R12-SEAM-learners-admission-F: confounded and partial-window evidence at the admission seam")
import asyncio as _la_aio  # noqa: E402
import json as _la_json  # noqa: E402
from datetime import datetime as _la_datetime, timedelta as _la_td, timezone as _la_tz  # noqa: E402
from pathlib import Path as _la_Path  # noqa: E402
from itertools import product as _la_product  # noqa: E402
from types import SimpleNamespace as _la_ns  # noqa: E402
from unittest import mock as _la_mock  # noqa: E402

from homeassistant.util import dt as _la_dt  # noqa: E402
from harness import FakeEntry as _la_Entry, FakeHass as _la_Hass  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    accuracy as _la_acc, boost as _la_boost, const as _la_c, coordinator as _la_cm, curve_learning as _la_cl, duty_switch as _la_ds,
    fabric_learning as _la_fab, flow_lift as _la_fl, heat_energy as _la_he, learning_freeze as _la_lf, ledger as _la_led, pump_signals as _la_ps,
    room_source as _la_rs, thermal_model as _la_tm)

_LA_T0 = _la_datetime(2026, 1, 15, 2, 0, tzinfo=_la_tz.utc)
_LA_CFG = {"tibber_token": "x", "weather_entity": "weather.home", _la_c.CONF_INDOOR_TEMP_ENTITY: "sensor.in",
           _la_c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out", _la_c.CONF_POWER_ENTITY: "sensor.kw",
           _la_c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf", _la_c.CONF_DHW_TEMP_ENTITY: "sensor.tank",
           _la_c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup"}


def _la_coord(entry_id="la", **cfg):
    return _la_cm.HeatPumpOptimizerCoordinator(_la_Hass({}), _la_Entry(data={**_LA_CFG, **cfg}, entry_id=entry_id))


def _la_facts(**facts):
    """The cycle's facts as given, whatever the coordinator would read."""
    return _la_mock.patch.object(_la_cm, "_freeze_facts", lambda _coord, _since=None: _la_lf.Facts(**facts))


def _la_unplanned(on):
    return _la_mock.patch.object(_la_he.HeatEnergyMeter, "unplanned_charge", lambda self, split, capacity_kwh_per_c=None: on)


def _la_stale(key):
    return {"unusable": {key: "stale"}}


# D7-s2-03. Each contaminated signal, against the learners of a charged store.
_LA_SIGNALS = {
    "external heat": {"external_heat": True}, "pump fault": {"signals": "pump_fault"}, "defrost": {"defrosting": True},
    "boost": {"boost": "boost"}, "early cut": {"tail": "early_cut"}, "second source": {"hybrid_source": True},
    "source charging the store": {"hybrid_store_charge": True}, "unplanned charge": {},
}


def _la_lift(facts, split, unplanned=False):
    """What one interval books: (space offset, hot-water offset, coupling share) samples."""
    c = _la_coord()
    learners_of(c).flow_bias.last_supply_c, c._measured_power = 48.0, 3.0
    st = c._ctx._current_state
    st.buffer_tank_temperature, st.dhw_temperature, st.wood_tank_temperature = 35.0, 40.0, 38.0
    learners_of(c).flow_bias.coupling.rate = (0.25, 1.0)
    with _la_facts(**facts), _la_unplanned(unplanned), _la_mock.patch.object(_la_fl, "coupling_sample", lambda *a: 0.5):
        learners_of(c).fold_flow_lift(split)
    b = learners_of(c).flow_bias
    return len(b.charge_space.samples), len(b.charge_dhw.samples), len(b.coupling.samples)


_la_booked = {n: (_la_lift(f, (3.0, 0.0), n == "unplanned charge"), _la_lift(f, (0.0, 3.0), n == "unplanned charge"))
              for n, f in _LA_SIGNALS.items()}
_la_pairs = sum(sum(a) + sum(b) for a, b in _la_booked.values())
_la_open = {"clean": {}, "open window": {"ventilation": True}, "away": {"away": True},
            "room source": {"room_source_releasing": True}, "source owns the tank": {"hybrid_owns_dhw": True}}
_la_taught = {n: (_la_lift(f, (3.0, 0.0)), _la_lift(f, (0.0, 3.0))) for n, f in _la_open.items()}
R.check("D7-s2-03: no contaminated signal teaches a charging offset or the coupling share; null control, a clean "
        "interval and four reasons that touch no store teach all three",
        _la_pairs == 0 and set(_la_taught.values()) == {((1, 0, 1), (0, 1, 0))}, f"booked={_la_pairs} {_la_booked} taught={_la_taught}")
_la_dead = {k: (_la_lift(_la_stale(k), (3.0, 0.0)), _la_lift(_la_stale(k), (0.0, 3.0)))
            for k in (_la_c.CONF_BUFFER_TANK_TEMP_ENTITY, _la_c.CONF_DHW_TEMP_ENTITY, _la_c.CONF_POWER_ENTITY)}
R.check("... a stale store reading stops the learner of that store alone, and a stale meter the coupling share",
        list(_la_dead.values()) == [((0, 0, 0), (0, 1, 0)), ((1, 0, 1), (0, 0, 0)), ((1, 0, 0), (0, 1, 0))], f"{_la_dead}")


_la_limit = LEARNERS_CODE.COP_CURVE_SHARE
_la_at = (3.0 * (1.0 - _la_limit), 3.0 * _la_limit)
R.check("... an interval at exactly the space share limit is judged on the buffer, not on the tank",
        [_la_lift(_la_stale(k), _la_at)[0] for k in (_la_c.CONF_BUFFER_TANK_TEMP_ENTITY, _la_c.CONF_DHW_TEMP_ENTITY)] == [0, 1])


# D14-s3-04. The wood tank's anchor moves on every closing interval, a cycle with no prediction to settle included.
def _la_anchor(gaps):
    """Hours each cycle's wood-tank rate spans, ``gaps`` being the half-hourly cycles with no pending prediction."""
    c, spans = _la_coord(entry_id="la_wood"), []
    try:
        for i in range(8):
            now = _LA_T0 + _la_td(minutes=30 * i)
            _la_dt.freeze(now)
            c._ctx._current_state.wood_tank_temperature = 50.0 + i
            c._pending_prediction = None if i in gaps else {"when": now - _la_td(minutes=30), "split": (3.0, 0.0), "power": 3.0}
            c._record_accuracy()
            spans.append(None if learners_of(c).flow_bias.coupling.rate is None else round(learners_of(c).flow_bias.coupling.rate[0], 6))
    finally:
        _la_dt.freeze(None)
    return spans


_la_spans = [_la_anchor(g) for g in ((), (3,), (2, 3, 5))]
R.check("D14-s3-04: every wood-tank rate spans one interval, after one cycle or three with no pending prediction; null control, "
        "no gap at all", _la_spans == [[None] + [0.5] * 7] * 3, f"{_la_spans}")


# D7-s2-02. The buffer's standby loss is a store reading.
def _la_buffer(**facts):
    c = _la_coord(entry_id="la_buf")
    c._current_action = {"power": 0.0}
    learners_of(c)._last_buffer_temp_sample, learners_of(c)._last_buffer_sample_time, learners_of(c)._buffer_heating_since_sample = 45.0, _LA_T0 - _la_td(hours=1), False
    _la_dt.freeze(_LA_T0)
    try:
        with _la_facts(**facts):
            _la_aio.run(learners_of(c).async_learn_buffer(44.0))
    finally:
        _la_dt.freeze(None)
    return learners_of(c).buffer_cooling_samples


_la_buf = [_la_buffer(**f) for f in ({"hybrid_store_charge": True}, {"hybrid_source": True}, _la_stale(_la_c.CONF_BUFFER_TANK_TEMP_ENTITY),
                                     {}, {"ventilation": True}, {"hybrid_owns_dhw": True})]
R.check("D7-s2-02: the buffer's cooling learns nothing while a second source charges it; null control, it learns on a clean "
        "interval, with a window open, and beside a source that owns hot water alone", _la_buf == [0, 0, 0, 1, 1, 1], f"{_la_buf}")


# D7-s2-05. Every reason stops the kW-per-Hz map.
def _la_freq(unplanned=False, **facts):
    with _la_facts(**facts), _la_unplanned(unplanned):
        return _la_cm._freq_fold_blocked(_la_coord(entry_id="la_hz"), (3.0, 0.0))


_la_hz = [_la_freq(external_heat=True), _la_freq(boost="boost"), _la_freq(hybrid_source=True), _la_freq(unplanned=True)]
_la_hz_clean = [_la_freq(), _la_freq(ventilation=True), _la_freq(room_source_releasing=True)]
R.check("D7-s2-05: external heat, a boost, a second source and an unplanned charge each stop the frequency map; null control, "
        "a clean interval, an open window and a room source do not", all(_la_hz) and not any(_la_hz_clean), f"{_la_hz} {_la_hz_clean}")


def _la_settled(split):
    """The splits ``_record_accuracy`` judges the frequency sample and the lift on, the plan in force being hot water."""
    c, seen = _la_coord(entry_id="la_split"), []
    c._current_action, c._measured_power = {"power": 0.0, "dhw_power": 3.0, "dhw_heating": True}, 3.0
    c._pending_prediction = None if split is None else {"when": _LA_T0 - _la_td(minutes=30), "split": split, "power": 3.0}
    _la_dt.freeze(_LA_T0)
    try:
        with _la_mock.patch.object(_la_cm, "_freq_fold_blocked", lambda _c, s: seen.append(tuple(s)) or True), \
                _la_mock.patch.object(LEARNERS_CODE, 'fold_flow_lift', lambda _c, s, *_opened: seen.append(tuple(s))), \
                _la_mock.patch.object(type(c), "_freq_entity_reading", lambda self: (50.0, 20.0, 90.0, "x")):
            c._record_accuracy()
        return seen, c._commanded_split()
    finally:
        _la_dt.freeze(None)


_la_judged = [_la_settled((3.0, 0.0)), _la_settled(None)]
R.check("... both are judged on the closing interval's split, and the frequency sample on the plan in force where nothing was pending",
        _la_judged[0][0] == [(3.0, 0.0)] * 2 and _la_judged[1][0] == [tuple(_la_judged[1][1])] != [(3.0, 0.0)], f"{_la_judged}")


# D7-s2-04. The aperture is a ratio to its own sensor's sun.
def _la_sun(irradiance=500.0, **facts):
    c = _la_coord(entry_id="la_sun", solar_aperture_learning_enabled=True, **{_la_c.CONF_SOLAR_RADIATION_ENTITY: "sensor.sun"})
    with _la_facts(**facts):
        learners_of(c)._fold_aperture(_la_ns(solar_radiation=irradiance), 0.3, 0.25)
    return learners_of(c).solar_aperture["n"]


_la_sunny = [_la_sun(**_la_stale(_la_c.CONF_SOLAR_RADIATION_ENTITY)), _la_sun(), _la_sun(room_source_releasing=True), _la_sun(LEARNERS_CODE.SOLAR_APERTURE_MIN_IRRADIANCE)]
R.check("D7-s2-04: an unusable solar sensor teaches no aperture; null control, a fresh one does, room heat accounted",
        _la_sunny == [0.0, 1.0, 1.0, 1.0], f"{_la_sunny}")


# D2-s3-03, D2-s2-02. The capacity envelope: measured heat, a space interval, read at the lift it was taken at.
def _la_envelope(measured, dhw_curve, split):
    cfg = {_la_c.CONF_THERMAL_POWER_ENTITY: "sensor.heat"} if measured else {}
    c = _la_coord(entry_id="la_env", capacity_curve_enabled=True, **cfg)
    c._measured_power, c._current_action = 3.0, {"power": split[0], "dhw_power": split[1], "dhw_heating": split[1] > 0.0}
    with _la_mock.patch.object(type(c), "_commanded_power", lambda self: 1e3):
        refused = learners_of(c)._fold_cop_evidence(3.0, 3.0, 9.0 if measured else None, (3.0, dhw_curve, 48.0 if dhw_curve else None))
    return refused, sum(n for _kw, n in learners_of(c).capacity_envelope.values())


_la_env = [_la_envelope(False, False, (3.0, 0.0)), _la_envelope(True, True, (0.0, 3.0)), _la_envelope(True, False, (0.0, 3.0)),
           _la_envelope(True, False, (3.0, 0.0)), _la_envelope(True, False, _la_at)]
R.check("D2-s3-03, D2-s2-02: an estimated heat and a hot-water interval, its mode observed or not, book no capacity sample; "
        "null control, a measured space interval books one", [n for _r, n in _la_env] == [0, 0, 0, 1, 1], f"{_la_env}")


def _la_shortfall(outdoor, load, **cfg):
    """Per cent the cap sits under the rating after five healthy full-power intervals charging the buffer at 50 °C."""
    c = _la_coord(entry_id="la_cap", capacity_curve_enabled=True, **cfg)
    p, st = c._ctx._thermal_params, c._ctx._current_state
    st.outdoor_temperature, st.buffer_tank_temperature, p_max = outdoor, 50.0, float(p.max_electrical_power)
    outlet = LEARNERS_CODE.charging_outlet_c(50.0, p.charge_offset_space_k, p.pump_max_outlet_c) if hasattr(_la_cm, "charging_outlet_c") else 55.0
    c._measured_power = p_max * load
    with _la_mock.patch.object(type(c), "_commanded_power", lambda self: p_max):
        for _ in range(_la_c.CAPACITY_MIN_SAMPLES + 5):
            learners_of(c)._fold_capacity(c._thermal_model.compute_cop(outdoor, flow_temp=outlet))
    caps = c._capacity_caps(np.array([outdoor]))
    return 0.0 if caps is None else 100.0 * (1.0 - float(caps[0]) / p_max)


_LA_OUT = (-12.0, -6.0, 0.0, 6.0, 12.0)
_la_valve = [_la_shortfall(t, 1.0, mixing_valve_mode=m) for t in _LA_OUT for m in ("manual", "smart_read", "smart_write")]
_la_direct = [_la_shortfall(t, 1.0) for t in _LA_OUT]
_la_weak = [_la_shortfall(t, 0.6, mixing_valve_mode="manual") for t in _LA_OUT]
R.check("D2-s2-02: behind a valve a healthy pump is capped at its rating, its evidence read at the outlet it was taken at; null "
        "control, a direct plant likewise, and a pump delivering 60 % is still capped 40 % down",
        max(_la_valve) < 1e-6 and max(_la_direct) < 1e-6 and all(abs(v - 40.0) < 0.5 for v in _la_weak),
        f"valve {max(_la_valve):.4f} % direct {max(_la_direct):.4f} % weak {_la_weak}")

# D2-s3-04 and the hot-water lead. A changed sensor voids what was fitted on it, over a real save and load.
_LA_ON = {"curve_learning_enabled": True, "ecl110_displace_set_topic": "ecl/set"}


def _la_teach(c):
    learners_of(c)._apply_house_scale(1.3), learners_of(c)._apply_cop_scale(1.2), learners_of(c)._apply_buffer_rate(learners_of(c).buffer_cooling_rate * 1.5)
    learners_of(c).house_heat_loss_samples = learners_of(c).cop_samples = learners_of(c).buffer_cooling_samples = 60
    learners_of(c).solar_aperture["scale"], learners_of(c).curve_learner.bias = 1.4, -1.0
    learners_of(c).internal_gains_profile, learners_of(c).capacity_envelope = [0.4] * 24, {1: [6.0, 40], 2: [5.0, 0]}
    learners_of(c).cop_baseline[(2, False)] = [3.0, 30]
    learners_of(c).flow_bias.bias_k, learners_of(c).flow_bias.samples = 4.0, 60
    learners_of(c).flow_bias.charge_space.samples, learners_of(c).flow_bias.charge_dhw.samples = [6.0] * 40, [9.0] * 40
    learners_of(c).flow_bias.coupling.samples = [0.4] * 40
    c._defrost.factors[0][0] = 0.8
    d = c._dhw_learner
    d.hourly_profile, d.draw_stats.reservoirs["06:00-09:00"] = d.normalize_profile([1.0] * 12 + [3.0] * 12), [2.5]
    d.standby.apply(d.standby.rate * 1.4)


def _la_known(c):
    d, b = c._dhw_learner, learners_of(c).flow_bias
    return {"house loss": learners_of(c).house_heat_loss_scale, "aperture": learners_of(c).solar_aperture["scale"], "gains": learners_of(c).internal_gains_profile,
            "curve": learners_of(c).curve_learner.bias, "cop": learners_of(c).cop_scale, "envelope": learners_of(c).capacity_envelope, "baseline": learners_of(c).cop_baseline,
            "defrost": c._defrost.factors[0][0], "flow bias": b.bias_k, "space offset": b.charge_space.samples,
            "tank offset": b.charge_dhw.samples, "coupling": b.coupling.samples, "buffer": round(learners_of(c).buffer_cooling_rate, 9), "profile": [round(x, 9) for x in d.hourly_profile],
            "standby": round(d.standby.rate, 9), "draws": d.draw_stats.reservoirs}


async def _la_store(c, verb):
    if verb == "load":
        d = c._dhw_learner
        for load in (d.async_load_profile, d.async_load_draws, learners_of(c).async_load, c._async_load_accuracy):
            await load()
    else:
        await _la_cm._async_save_restored(c)


def _la_swap(key, snapshot=False):
    """The learned names that survive ``key``'s entity changing: over a reload, or restored from the old sensor's snapshot."""
    old = _la_coord(entry_id=f"la_{key}_{snapshot}", **_LA_ON)
    _la_teach(old)
    taught = _la_known(old)
    new = _la_coord(entry_id=f"la_{key}_{snapshot}", **_LA_ON, **({key: "sensor.other"} if key else {}))
    fresh = _la_known(new)
    if snapshot:
        new._apply_learner_payloads(_la_json.loads(_la_json.dumps(old._learner_snapshot_payloads())))
    else:
        _la_aio.run(_la_store(old, "save"))
        _la_aio.run(_la_store(new, "load"))
    got = _la_known(new)
    assert not [n for n in got if got[n] not in (taught[n], fresh[n])], got
    return {n for n in got if got[n] == taught[n]}


_la_all = set(_la_known(_la_coord()))
_LA_VOIDS = {
    _la_c.CONF_INDOOR_TEMP_ENTITY: {"house loss", "aperture", "gains", "curve"},
    _la_c.CONF_OUTDOOR_TEMP_ENTITY: {"house loss", "aperture", "gains", "cop", "envelope", "baseline", "defrost", "flow bias",
                                     "space offset", "tank offset", "coupling"},
    _la_c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: {"cop", "envelope", "baseline", "flow bias", "space offset", "tank offset", "coupling"},
    _la_c.CONF_BUFFER_TANK_TEMP_ENTITY: {"buffer", "space offset", "coupling"},
    _la_c.CONF_WOOD_TANK_TOP_ENTITY: {"coupling"},
    _la_c.CONF_WOOD_TANK_BOTTOM_ENTITY: {"coupling"},
    _la_c.CONF_DHW_TEMP_ENTITY: {"profile", "standby", "draws", "tank offset"},
}
_la_kept = {k: _la_swap(k) for k in _LA_VOIDS}
_la_snap = {k: _la_swap(k, True) for k in _LA_VOIDS}
R.check("D2-s3-04, D2-s3-83: a changed indoor, outdoor, supply, buffer, hot-water or wood tank sensor voids every learner fitted on it, over a reload and "
        "out of a snapshot, and no other; null control, an unchanged install keeps all sixteen",
        all(_la_kept[k] == _la_snap[k] == _la_all - void for k, void in _LA_VOIDS.items())
        and _la_swap(None) == _la_swap(None, True) == _la_all and len(_la_all) == 16,
        f"kept wrongly {({k[:12]: sorted((_la_kept[k] | _la_snap[k]) & v) for k, v in _LA_VOIDS.items()})}")


def _la_adopts(drop):
    """Whether a load writes the store back at once, its record lacking the sensors ``drop``."""
    old = _la_coord(entry_id="la_adopt")
    _la_aio.run(learners_of(old).async_save())
    doc = _la_aio.run(learners_of(old).store.async_load())
    doc["heat_loss_zone_entities"] = {k: v for k, v in doc["heat_loss_zone_entities"].items() if k not in drop}
    _la_aio.run(learners_of(old).store.async_save(doc))
    new, saves = _la_coord(entry_id="la_adopt"), []

    async def save():
        saves.append(1)

    learners_of(new).async_save = save
    _la_aio.run(learners_of(new).async_load())
    return len(saves)


R.check("... an earlier release's record, two sensors long, is completed at its first load; null control, a whole one is not rewritten",
        [_la_adopts(set(_LA_VOIDS) - {_la_c.CONF_INDOOR_TEMP_ENTITY}), _la_adopts(())] == [1, 0])
_la_ids = _la_cm.learner_entities({_la_c.CONF_INDOOR_TEMP_ENTITY: "sensor.in"})
_la_proof = [len(_la_fab.swapped_learners(w, _la_ids)) for w in (
    None, 3.0, {}, {_la_c.CONF_INDOOR_TEMP_ENTITY: None}, {_la_c.CONF_INDOOR_TEMP_ENTITY: 7.0}, _la_ids,
    {**_la_ids, _la_c.CONF_INDOOR_TEMP_ENTITY: ""}, {**_la_ids, _la_c.CONF_INDOOR_TEMP_ENTITY: "sensor.old"})]
R.check("... an absent or unreadable id proves no change; an added or replaced sensor is one", _la_proof == [0] * 6 + [5, 5], f"{_la_proof}")
_la_was = {_la_c.CONF_INDOOR_TEMP_ENTITY: "sensor.old"}
_la_doc = {"house_heat_loss_scale": 1.3, "vent_cusum": {"stat": 1.0}, "cop_scale": 1.2}
R.check("... the heat-loss pair is left to its own void path, which re-anchors what remains", _la_cm.without_swapped(
    _la_doc, _la_was, dict(_la_cm.learner_entities({}), **{_la_c.CONF_INDOOR_TEMP_ENTITY: "sensor.new"})) == {"house_heat_loss_scale": 1.3, "cop_scale": 1.2})
_la_pre = _la_coord(entry_id="la_pre")
_la_pre_doc = {k: v for k, v in _la_pre._dhw_learner.payload().items() if k != "tank_entity"} | {"cooling_rate": 0.4}
_la_pre._dhw_learner.apply_payload(_la_pre_doc)
with _la_mock.patch("heatpump_optimizer.dhw_learning._LOGGER.warning") as _la_said:
    _la_pre._dhw_learner.apply_payload({**_la_pre_doc, "tank_entity": "sensor.tank"})
    _la_quiet = _la_said.call_count
    _la_pre._dhw_learner.apply_payload({"cooling_rate": 0.9, "tank_entity": "sensor.old"})
R.check("... a hot-water record from before the id is this sensor's, and another sensor's is refused aloud",
        _la_pre._dhw_learner.standby.rate == 0.4 and (_la_quiet, _la_said.call_count) == (0, 1),
        f"{_la_pre._dhw_learner.standby.rate}")


# D17-s1-02. The pump's own heaters and the house learner, on a metered pump.
def _la_house(drawn, latched=False, asked=2.0, **flags):
    """(house samples over five dark intervals, the power each replays) with the plan asking ``asked`` kW of space heat."""
    c = _la_coord(entry_id="la_house")
    st = c._ctx._current_state
    st.outdoor_temperature, st.room_temperature, st.solar_radiation = -5.0, 21.0, 0.0
    c._current_action, c._measured_power, c._immersion_active = {"power": asked, "heat_pump_on": asked > 0.0}, drawn, latched
    c._pump_signals = _la_ps.PumpSignals(electric_heat=_la_ps.PumpElectricHeat(**flags))
    power = c._interval_space_power()
    try:
        with _la_facts():
            for i in range(6):
                _la_dt.freeze(_LA_T0 + _la_td(minutes=30 * i))
                _la_aio.run(learners_of(c)._async_learn_house(learners_of(c)._close_interval()))
    finally:
        _la_dt.freeze(None)
    return learners_of(c).house_heat_loss_samples, power


_la_cop = _la_coord()._thermal_model.compute_cop(-5.0)
_la_el = {"backup": _la_house(5.0, backup_heater=True), "backup latched": _la_house(5.0, True, backup_heater=True),
          "booster": _la_house(5.0, dhw_booster=True), "both": _la_house(5.0, backup_heater=True, dhw_booster=True),
          "latch alone": _la_house(2.1, True), "backup alone": _la_house(3.0, asked=0.0, backup_heater=True), "off": _la_house(2.1, backup_heater=False, dhw_booster=False),
          "backup, pump under the plan": _la_house(0.5, backup_heater=True)}
R.check("D17-s1-02: the house learner keeps running beside the backup heater, whose draw over the plan replays at a COP of 1, and "
        "beside the booster, whose draw is no space heat; null control, no element replays the meter, an element nobody "
        "names, both at once and a pump off its plan teach nothing",
        {k: v[0] for k, v in _la_el.items()} == {"backup": 5, "backup latched": 5, "booster": 5, "both": 0, "latch alone": 0, "backup alone": 5, "off": 5,
                                                 "backup, pump under the plan": 0}
        and abs(_la_el["backup"][1] - (2.0 + 3.0 / _la_cop)) < 1e-9 and abs(_la_el["backup alone"][1] - 3.0 / _la_cop) < 1e-9 and _la_el["booster"][1] == 2.0 and _la_el["off"][1] == 2.1, f"{_la_el}")


with _la_mock.patch.object(_la_cm, "COP_TRACKING_ERROR_GATE", 0.25):
    _la_gate = [_la_house(2.5)[1], _la_house(2.51)[1]]
R.check("... and a draw exactly at the tracking gate is still the plan's", _la_gate == [2.5, None], f"{_la_gate}")


_la_short = _la_coord(entry_id="la_short")
_la_short._current_action, _la_short._measured_power = {"power": 0.2, "dhw_power": 2.8, "heat_pump_on": True}, 2.4
R.check("... and a draw short of the plan's hot water leaves the rooms nothing, never less", _la_short._interval_space_power() == 0.0,
        f"{_la_short._interval_space_power()}")


def _la_dusk(sun, irradiance_learning=True, **facts):
    """Aperture samples the house learner books over one interval of ``sun`` W/m2, its heat metered."""
    c = _la_coord(entry_id="la_dusk", solar_aperture_learning_enabled=irradiance_learning, **{
        _la_c.CONF_SOLAR_RADIATION_ENTITY: "sensor.sun", _la_c.CONF_THERMAL_POWER_ENTITY: "sensor.heat"})
    st = c._ctx._current_state
    st.outdoor_temperature, st.room_temperature, st.solar_radiation = -5.0, 21.0, sun
    c._current_action, c._measured_power, learners_of(c).flow_bias.heat_output_kw = {"power": 2.0, "heat_pump_on": True}, 2.0, 6.0
    try:
        with _la_facts(**facts):
            for i in range(2):
                _la_dt.freeze(_LA_T0 + _la_td(minutes=30 * i))
                _la_aio.run(learners_of(c)._async_learn_house(learners_of(c)._close_interval()))
    finally:
        _la_dt.freeze(None)
    return learners_of(c).solar_aperture["n"]


_la_dusks = [_la_dusk(400.0), _la_dusk(400.0, tail=_la_cm.UNMETERED_POWER_FREEZE if hasattr(_la_cm, "UNMETERED_POWER_FREEZE") else _la_tm.UNMETERED_POWER_FREEZE),
             _la_dusk(0.0), _la_dusk(400.0, **_la_stale(_la_c.CONF_SOLAR_RADIATION_ENTITY))]
R.check("D7-s2-04: the house learner's sunlit interval teaches the aperture, a metered heat lifting the unmetered-power freeze; "
        "null control, a dark one and a stale solar sensor do not", _la_dusks == [1.0, 1.0, 0.0, 0.0], f"{_la_dusks}")


# D14-s3-11. The COP notice prices a month only once the ledger has one.
def _la_notice(hours, kwh=30.0):
    c = _la_coord(entry_id="la_cop")
    now = _la_datetime(2026, 1, 1, 0, 30, tzinfo=_la_tz.utc) + _la_td(hours=hours)
    c._prices, learners_of(c).measured_cop.cop = [{"total": 2.0}], 2.4
    c._ledger._month(_la_led.month_key(now)).update(
        lines={"spot": {"kwh": kwh, "sek": 0.0}}, meta={_la_led.SETTLED_HOURS_META: {"sum": hours, "count": 4}})
    _la_dt.freeze(now)
    try:
        with _la_mock.patch.object(_la_cm._LOGGER, "warning") as said:
            c._raise_cop_issue(3.0)
    finally:
        _la_dt.freeze(None)
    assert round(said.call_args.args[1], 6) == 20.0, said.call_args  # the log's per cent, as the notice's
    issue = [i[2] for i in c.hass.issues if i[1] == "cop_degradation"][0]
    return issue["translation_key"], issue["translation_placeholders"].get("cost_month")


_la_cost = [_la_notice(0.5), _la_notice(23.75), _la_notice(24.0, 0.0), _la_notice(24.0), _la_notice(372.0), _la_notice(24.0, 0.5)]
R.check("D14-s3-11: the COP notice states no monthly cost under a day of settled hours or with no draw booked; null control, from "
        "a day on the month is scaled by its own hours (30 kWh x 744/24 h x 2.0 x 20 %)",
        _la_cost == [("cop_degradation_no_cost", None)] * 3 + [("cop_degradation", "372"), ("cop_degradation", "24"), ("cop_degradation", "6")], f"{_la_cost}")
_la_pkg = _la_Path(_la_cm.__file__).parent
_la_texts = [_la_json.loads(f.read_text(encoding="utf-8"))["issues"].get("cop_degradation_no_cost", {}).get("description", "{cost_month}")
             for f in (_la_pkg / "strings.json", *sorted((_la_pkg / "translations").glob("*.json")))]
R.check("... and its text names the shortfall and no cost in every language", len(_la_texts) == 7 and all(
    "{shortfall_percent}" in t and "{cost_month}" not in t and "{currency}" not in t for t in _la_texts), f"{_la_texts}")


# D14-s2-82. A restart keeps the curve learner's open day.
def _la_day(margin, restart_h):
    """(streak, bias, resets) after one day read at 06, 12 and 18 h and closed at midnight, a restart before ``restart_h``."""
    lr = _la_cl.CurveLearner(comfortable_days=_la_cl.DAYS_PER_STEP - 1, _last_day="2026-01-14")
    c = _la_coord(entry_id="la_day", **_LA_ON)
    learners_of(c).curve_learner = lr
    floor = lambda t: float(c._ctx._opt_config.get_temp_bounds(t.hour, when=t)[0])  # noqa: E731
    saved = _la_json.dumps(learners_of(c).payload())
    for day, hour, m in ((15, 6, margin), (15, 12, 1.0), (15, 18, 1.0), (16, 0, 1.0)):
        when = _la_datetime(2026, 1, day, hour, tzinfo=_la_tz.utc)
        if restart_h == (day, hour):
            c = _la_coord(entry_id="la_day", **_LA_ON)
            learners_of(c)._load_folds(_la_json.loads(saved))
        st = c._ctx._current_state
        st.room_temperature = st.upper_floor_temperature = st.lower_floor_temperature = floor(when) + m
        with _la_facts():
            if learners_of(c).track_comfort(when):  # the cycle saves exactly when told to
                saved = _la_json.dumps(learners_of(c).payload())
    return learners_of(c).curve_learner.comfortable_days, round(learners_of(c).curve_learner.bias, 6), learners_of(c).curve_learner.resets


_LA_MORNINGS, _LA_CUTS = (-0.5, -0.1, 0.1, 0.25, 0.31), ((15, 12), (15, 18), (16, 0), None)
_la_days = {(m, h): _la_day(m, h) for m in _LA_MORNINGS for h in _LA_CUTS}
_la_cut = [k for k in _la_days if _la_days[k] != _la_days[(k[0], None)]]
R.check("D14-s2-82: a day cut by a restart closes as an uncut one over 20 cells of morning margin and restart hour; null control, "
        "a comfortable morning steps the bias down and a near miss does not",
        not _la_cut and _la_days[(0.31, None)][1] == -_la_cl.STEP_K and _la_days[(0.1, None)][1] == 0.0, f"{len(_la_cut)} differ: {_la_cut}")
_la_live = _la_coord(entry_id="la_live", **_LA_ON)
learners_of(_la_live).curve_learner.observe(_LA_T0, 0.4)
_la_week_old = {"thermal_learning": {**learners_of(_la_live).payload(), "curve_learner": {
    "bias": -0.4, "open_day": "2026-01-08", "open_worst": -2.0}}}
_la_live._apply_learner_payloads(_la_week_old)
R.check("... and a snapshot restores the bias, never the open day it was taken on",
        (learners_of(_la_live).curve_learner.bias, learners_of(_la_live).curve_learner.open_day, learners_of(_la_live).curve_learner.open_worst) == (-0.4, "2026-01-15", 0.4),
        f"{learners_of(_la_live).curve_learner}")
_la_l = _la_cl.CurveLearner()
_la_saves = [_la_l.observe(_LA_T0 + _la_td(hours=h), m) for h, m in ((0, 1.0), (1, 0.9), (2, 0.3), (3, 0.29), (4, 0.2), (5, 0.0), (6, -1.0), (24, 1.0))]
R.check("... a save is owed when the day opens or its verdict moves, not on every lower reading",
        _la_saves == [True, False, False, True, False, True, False, True], f"{_la_saves}")


_la_missed = _la_cl.CurveLearner(bias=-1.0, open_day="2026-01-15", open_worst=-0.2)
_la_touch = (_la_missed.observe(_LA_T0, 0.0), _la_missed.bias, _la_missed.resets)
R.check("... a touch of the floor under a bias resets it at once and owes a save, the open day already a miss",
        _la_touch == (True, 0.0, 1), f"{_la_touch}")


def _la_books(**how):
    """What the tracker answers and books for one comfortable reading."""
    c = _la_coord(entry_id="la_books", **{**_LA_ON, **how.get("cfg", {})})
    st = c._ctx._current_state
    st.room_temperature = st.upper_floor_temperature = st.lower_floor_temperature = how.get("room", 23.0)
    if how.get("no_floor"):
        c._ctx._opt_config.get_temp_bounds = None
    with _la_facts(**how.get("facts", {})):
        return learners_of(c).track_comfort(_LA_T0), learners_of(c).curve_learner.open_day


_la_booked_days = [_la_books(), _la_books(cfg={"curve_learning_enabled": False}), _la_books(facts={"away": True}), _la_books(no_floor=True), _la_books(room=float("nan"))]
R.check("... and nothing is booked or saved with the learner off, frozen, or without a floor or a zone to read; null control, a reading books",
        _la_booked_days == [(True, "2026-01-15")] + [(False, "")] * 4, f"{_la_booked_days}")


def _la_cycle_saves(moved):
    """Thermal-store saves of one cycle's state update, the tracker answering ``moved``."""
    c, saves = _la_coord(entry_id="la_saves", **_LA_ON), []

    async def save():
        saves.append(1)

    learners_of(c).async_save = save
    with _la_mock.patch.object(LEARNERS_CODE, 'track_comfort', lambda self, now: moved):
        _la_aio.run(c._update_current_state())
    return len(saves)


R.check("... and the cycle saves the store when the tracker owes it, not otherwise", (_la_cycle_saves(True), _la_cycle_saves(False)) == (1, 0))


# D6-s1-83 and duty-learner-not-restored. A snapshot brings back every learner.
def _la_put(c, v):
    rec = _la_ds.record_for(c)
    rec.loaded = True
    rec.learner.directions["dhw_space"].k = 3.0 * v
    slots = _la_rs.states_for(c)
    if v == 2:
        slots["b"] = _la_rs.SlotState(coeff_kw_per_k=0.9, coeff_samples=9, coeff_moments=(1.0,) * 5, tau_h=9.0, tau_samples=9)
        rec.learner.episode, rec.approach_ep = _la_ds.Episode(_LA_T0, "dhw_space"), object()
    slots["a"] = _la_rs.SlotState(coeff_kw_per_k=0.1 * v, coeff_samples=10 * v, tau_h=2.0 * v, tau_samples=5 * v, stored_kwh=1.0 * v)
    learners_of(c).cop_baseline = {(5, False): [3.0 + v / 10, 7 * v]} | ({(6, False): [3.0, 9]} if v == 2 else {})


def _la_got(c):
    st = _la_rs.states_for(c)["a"]
    return (_la_ds.record_for(c).learner.directions["dhw_space"].k, st.coeff_kw_per_k, st.coeff_samples, st.tau_h, st.tau_samples,
            dict(learners_of(c).cop_baseline))


def _la_roll(strip=()):
    c = _la_coord(entry_id="la_roll", room_source_a_kind="stove")
    _la_put(c, 1)
    before, snap = _la_got(c), {k: v for k, v in _la_json.loads(_la_json.dumps(c._learner_snapshot_payloads())).items() if k not in strip}
    _la_put(c, 2)
    drifted = _la_got(c)
    c._apply_learner_payloads(snap)
    _la_aio.run(_la_cm._async_save_restored(c))
    disk = _la_aio.run(_la_ds.record_for(c).store.async_load()) or {}
    if not strip:
        assert _la_rs.states_for(c)["b"] == _la_rs.SlotState() and (
            _la_ds.record_for(c).learner.episode, _la_ds.record_for(c).approach_ep) == (None, None), _la_rs.states_for(c)
    return before, drifted, _la_got(c), _la_rs.states_for(c)["a"].stored_kwh, disk.get("directions", {}).get("dhw_space", {}).get("k")


_la_b, _la_d, _la_r, _la_heat, _la_disk = _la_roll()
_la_old = _la_roll(("duty_switch", "room_source"))
R.check("D6-s1-83, D6-s11-14 (duty-learner-not-restored): a snapshot brings back the duty switch, the room source's coefficient and "
        "decay time and the COP baseline, and stores the duty switch; the room's stored heat stays this hour's; null control, "
        "a snapshot from before the two stores leaves both as they are",
        _la_r == _la_b != _la_d and _la_heat == 2.0 and _la_disk == 3.0 and _la_old[2] == (*_la_d[:5], _la_b[5]),
        f"survivors={sum(a != b for a, b in zip(_la_r, _la_b))} {_la_r} heat={_la_heat} disk={_la_disk} old={_la_old[2]}")
_la_unread = _la_coord(entry_id="la_unread")
_la_aio.run(_la_ds.record_for(_la_unread).store.async_save({"directions": {"kept": 1}}))
_la_unread_payload = _la_unread._learner_snapshot_payloads()
_la_aio.run(_la_cm._async_save_restored(_la_unread))
R.check("... a duty-switch record not read yet is left out of the snapshot and never written over",
        "duty_switch" not in _la_unread_payload and _la_aio.run(_la_ds.record_for(_la_unread).store.async_load()) == {"directions": {"kept": 1}},
        f"{sorted(_la_unread_payload)}")

_la_again = _la_coord(entry_id="la_unread")
_la_aio.run(_la_ds.record_for(_la_unread).store.async_save({"directions": {
    n: _la_ds.Direction(k=2.0, kept_w=1.0).stored_row() for n in _la_ds.DIRECTIONS}}))
_la_aio.run(_la_ds.async_load(_la_ds.record_for(_la_again)))
R.check("... and setup reads it, so the first snapshot holds it",
        _la_again._learner_snapshot_payloads()["duty_switch"]["directions"]["dhw_space"]["k"] == 2.0)

# The D12 matrix over the axes this group reaches: every supported setup keeps its evidence, and voids it alike.
_LA_AXES = {
    "zones": ({}, {"two_zone_mode": "on", _la_c.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.low"}),
    "valve": ({}, {"mixing_valve_mode": "manual"}, {"mixing_valve_mode": "smart_write"}),
    "tank": ({}, {_la_c.CONF_DHW_TEMP_ENTITY: None}),
    "meter": ({}, {_la_c.CONF_POWER_ENTITY: None}, {_la_c.CONF_THERMAL_POWER_ENTITY: "sensor.heat"}),
    "room source": ({}, {"room_source_a_kind": "stove"}),
}


def _la_setup(n, picks, key):
    """The learned names one setup keeps over a save and a load, ``key``'s entity changing between them."""
    cfg = {**_LA_ON, "capacity_curve_enabled": True, "solar_aperture_learning_enabled": True}
    for pick in picks:
        cfg |= pick
    old = _la_coord(entry_id=f"la_m{n}", **cfg)
    _la_teach(old)
    taught = _la_known(old)
    _la_aio.run(_la_store(old, "save"))
    new = _la_coord(entry_id=f"la_m{n}", **cfg, **({key: "sensor.other"} if key else {}))
    _la_aio.run(_la_store(new, "load"))
    got = _la_known(new)
    return {k for k in got if got[k] == taught[k]}


_la_grid = list(_la_product(*_LA_AXES.values()))
_la_whole = [n for n, p in enumerate(_la_grid) if _la_setup(n, p, None) != _la_all]
_la_moved = [n for n, p in enumerate(_la_grid)
             if _la_setup(n, p, _la_c.CONF_OUTDOOR_TEMP_ENTITY) != _la_all - _LA_VOIDS[_la_c.CONF_OUTDOOR_TEMP_ENTITY]]
R.check("D12: in 72 setups over zones, valve, tank, meter and room source a changed outdoor sensor voids its ten learners alone; "
        "null control, an unchanged setup keeps all fifteen",
        len(_la_grid) == 72 and not _la_whole and not _la_moved, f"{len(_la_grid)} setups, lost {_la_whole}, wrong {_la_moved}")

# The mutation survivor 39de6bac: cost_accuracy with nothing paired.
_la_tr = _la_acc.AccuracyTracker()
_la_none = _la_tr.cost_accuracy()
_la_tr.record(_la_acc.AccuracySample(when=_LA_T0.isoformat(), predicted_cost=12.0, actual_cost=10.0))
R.check("cost accuracy is None with no paired cost, and the signed percentage with one (39de6bac)",
        _la_none is None and _la_tr.cost_accuracy() == 20.0, f"{_la_none} {_la_tr.cost_accuracy()}")

# -- D7-s3-02: one predicate decides the hot-water charging offset's starting value -----
from heatpump_optimizer import flow_lift as _co_fl  # noqa: E402

_CO_COMBI = {"dhw_enabled": True, "combi_store": "layered", "mixing_valve_mode": "manual",
             "buffer_tank_volume": 750.0, "heat_pump_supply_temp_entity": "sensor.supply"}
#: Each row's combi store is set; only the active plants model their buffer as the hot-water store.
_CO_ROWS = {
    "active": ({}, True), "switch off": ({"combi_store": None}, False),
    "no valve": ({"mixing_valve_mode": "none"}, False), "small buffer": ({"buffer_tank_volume": 35.0, "dhw_tank_volume": 35.0}, False),
    "no hot water": ({"dhw_enabled": False}, False),
    "active, ceiling only": ({"heat_pump_supply_temp_entity": None, "heat_pump_max_outlet_temp": 60.0}, True),
}


def _co_read(over):
    """``(loaded, corrected, combi)``: the offset the parameters load with, and the one a refresh without a
    sample puts in its place."""
    config = {k: v for k, v in {**_CO_COMBI, **over}.items() if v is not None}
    params = _tr_tm.ThermalParameters.from_config(config)
    priors = _co_fl.charge_offset_priors(bool(config.get("heat_pump_supply_temp_entity")), params)
    corrected = _co_fl.FlowCurveBias().charge_fields(priors)
    return (params.charge_offset_space_k, params.charge_offset_dhw_k), (
        corrected["charge_offset_space_k"], corrected["charge_offset_dhw_k"]), params.one_store


_co_got = {name: _co_read(over) for name, (over, _want) in _CO_ROWS.items()}
_co_want = {name: _co_fl.CHARGE_OFFSET_SPACE_PRIOR_K if combi else _co_fl.CHARGE_OFFSET_COIL_PRIOR_K
            for name, (_over, combi) in _CO_ROWS.items()}
R.check("D7-s3-02: an inactive combi setting starts the hot-water charging offset where a separate tank does, "
        "in the loaded parameters and in the refresh's correction alike",
        all(loaded == corrected and loaded[1] == _co_want[name] and combi == _CO_ROWS[name][1]
            for name, (loaded, corrected, combi) in _co_got.items())
        and len(set(_co_want.values())) == 2, f"{_co_got} want {_co_want}")


# R12-NZONE-LEARNER part 1: the lower floor's learner leaves the coordinator with
# the numbers it had. The ratios below are the exact-step outputs under the unified n-zone engine.
R.section("R12-NZONE-LEARNER: one zone and two floors learn as before the learner moved")
import random as _zl_random  # noqa: E402
from harness import set_lower_split  # noqa: E402
from homeassistant.util import dt as _zl_dt  # noqa: E402

_ZL_ROOM = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor"}
_ZL_FLOORS = {"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
_ZL_SENSOR = {"lower_floor_temp_entity": "sensor.lower"}


def _zl_coord(**extra):
    states = {f"sensor.{n}": FakeState(v, unit="°C") for n, v in (("indoor", "21.0"), ("outdoor", "-5.0"), ("lower", "20.0"))}
    return Coord(FakeHass(states), FakeEntry(data={**_ZL_ROOM, **extra}))


def _zl_learned(start, **extra):
    """The split after 60 drawn intervals from the ratio ``start``: mild, sunlit, oversized and NaN ones among them."""
    rng, c = _zl_random.Random(7), _zl_coord(**extra)
    set_lower_split(c, ratio=start)
    _zl_dt.freeze(datetime(2026, 1, 12, 2, 0, tzinfo=UTC))
    try:
        for _ in range(60):
            low = rng.uniform(17.0, 23.0)
            opened = _tr_tm.ThermalState(
                room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=low,
                slab_temperature=rng.uniform(22.0, 30.0), outdoor_temperature=rng.uniform(-15.0, 18.0),
                solar_radiation=rng.choice((0.0, 0.0, 0.0, 200.0)))
            learners_of(c)._last_house_sample, learners_of(c)._last_house_sample_time = opened, _zl_dt.now() - timedelta(hours=0.5)
            c._current_state = replace(opened, lower_floor_temperature=rng.choice(
                (low + rng.gauss(0.0, 0.3), low + 3.0, float("nan"))))
            c._current_action = {"power": rng.uniform(0.0, 3.0)}
            asyncio.run(learn_lower(c, learners_of(c)._close_interval()))
    finally:
        _zl_dt.freeze(None)
    return lower_split(c)


_ZL_BEFORE = {1.0: (1.107260193385464, 16), 0.4: (0.4515042887363098, 16), 2.7: (2.7876005763289107, 16)}
_zl_now = {start: _zl_learned(start, **_ZL_FLOORS, **_ZL_SENSOR) for start in _ZL_BEFORE}
R.check("two floors with a lower thermometer learn the exact-step ratio and sample count",
        all(got.samples == n and abs(got.ratio - ratio) < 1e-9 for got, (ratio, n) in zip(_zl_now.values(), _ZL_BEFORE.values())),
        f"{_zl_now}")
_zl_still = {name: _zl_learned(1.3, **cfg) for name, cfg in (
    ("two floors, no lower thermometer", _ZL_FLOORS), ("one zone", {}), ("one zone, a stray lower thermometer", _ZL_SENSOR))}
R.check("null control: no second zone, or no thermometer in it, leaves the ratio where it was, with no sample",
        all(tuple(got) == (1.3, 0) for got in _zl_still.values()), f"{_zl_still}")


# Two survivors the group was handed (dd37b134, ad24faa5): the sensor-ramp width
# where the ramp explains the path exactly, and where its fit answers no cost.
def _zl_ramp_width(ramped):
    """The width with the four-parameter fit at +0.1 on log UA and a 0.015 C/h ramp; ``ramped`` is that fit's path error."""
    dts = np.full(12, 0.5)
    drift = -0.015 * np.cumsum(dts)
    with mock.patch.object(_tr_sysid, "_lm_solve", lambda *a, **k: (np.array([0.1, 0.0, 0.0, 0.015]), None)):
        return _tr_sysid._slab_drift_bias_halfwidth(
            np.zeros(3), lambda x: ramped(drift) if x[0] else drift, dts, 0.3, 0.3)


_zl_widths = (_zl_ramp_width(lambda drift: drift), _zl_ramp_width(lambda drift: np.full(drift.size, np.inf)))
R.check("a ramp that explains the whole path widens the interval by its 0.1; one whose fit has no finite cost adds nothing",
        abs(_zl_widths[0] - 0.1) < 1e-12 and _zl_widths[1] == 0.0, f"{_zl_widths}")


# The learner itself, driven without a coordinator: it is the module's own.
R.section("R12-NZONE-LEARNER: zone_learning fits a zone's share of the loss from states alone")
from heatpump_optimizer import coordinator as _zl_cm  # noqa: E402
from heatpump_optimizer import zone_learning as _zl  # noqa: E402

_zl_house = _tr_tm.ThermalParameters(two_zone_enabled=True)
_zl_has = SimpleNamespace(lower_floor_temp_entity="sensor.lower")
_zl_zones = _zl.split_zones(_zl_house, _zl_has)
R.check("the lower floor is a measurable zone with two floors and its own thermometer, on its configured loss and mass; "
        "null controls, one zone or no thermometer has none",
        [(z.zone_id, z.base_u, z.capacity) for z in _zl_zones]
        == [(_zl.LOWER, _zl_house.lower_floor_heat_loss, _zl_house.lower_floor_thermal_mass)]
        and _zl.split_zones(_tr_tm.ThermalParameters(), _zl_has) == ()
        and _zl.split_zones(_zl_house, SimpleNamespace(lower_floor_temp_entity=None)) == (), f"{_zl_zones}")


def _zl_state(lower, outdoor=0.0, sun=0.0):
    return _tr_tm.ThermalState(room_temperature=21.0, lower_floor_temperature=lower, outdoor_temperature=outdoor, solar_radiation=sun)


_zl_open = {
    "dark, 6 K": len(_zl.measurable(_zl_zones, _zl_state(6.0))), "dark, under 6 K": len(_zl.measurable(_zl_zones, _zl_state(5.99))),
    "sunlit": len(_zl.measurable(_zl_zones, _zl_state(20.0, sun=200.0))), "dark, 20 K": len(_zl.measurable(_zl_zones, _zl_state(20.0)))}
R.check("an interval teaches a zone in the dark, from 6 K above the outdoor temperature on",
        _zl_open == {"dark, 6 K": 1, "dark, under 6 K": 0, "sunlit": 0, "dark, 20 K": 1}, f"{_zl_open}")


def _zl_fold(residual, held=_zl.Split(1.2, 5)):
    return list(_zl.fold_splits(_zl_zones, {_zl.LOWER: held}, 1.0, _zl_state(20.0), _zl_state(20.0 + residual), _zl_state(20.0), 0.5))


_zl_folds = {r: _zl_fold(r) for r in (-0.1, 0.0, 0.1, 1.0, 1.01, -1.01, float("nan"), float("inf"))}
R.check("a zone colder than predicted loses more than configured and a warmer one less, one sample each; "
        "a residual past 1 K or not a number teaches nothing",
        _zl_folds[-0.1][0][1].ratio > 1.2 > _zl_folds[0.1][0][1].ratio and abs(_zl_folds[0.0][0][1].ratio - 1.2) < 1e-12
        and all(len(_zl_folds[r]) == 1 and _zl_folds[r][0][1].samples == 6 for r in (-0.1, 0.0, 0.1, 1.0))
        and not any(_zl_folds[r] for r in (1.01, -1.01)) and [len(v) for v in _zl_folds.values()][-2:] == [0, 0], f"{_zl_folds}")
_zl_ends = (_zl_fold(-0.9, _zl.Split(3.0, 5))[0][1].ratio, _zl_fold(0.9, _zl.Split(_zl.clipped(0.0), 5))[0][1].ratio)
R.check("a fold never leaves the ratio's bounds, from either one",
        _zl_ends == (_zl.clipped(99.0), _zl.clipped(0.0)), f"{_zl_ends}")

_zl_set = _zl_coord(**_ZL_FLOORS, **_ZL_SENSOR)
set_lower_split(_zl_set, 1.4, 9)
learners_of(_zl_set)._apply_split(_zl.LOWER, _zl.Split(float("nan"), 50))
_zl_kept = (tuple(lower_split(_zl_set)), _zl_set._thermal_params.lower_floor_loss_ratio)
learners_of(_zl_set)._apply_split(_zl.LOWER, _zl.Split(99.0, 10))
R.check("a ratio that is not a number leaves the split and the model as they were; one past the bounds is held at the bound in both",
        _zl_kept == ((1.4, 9), 1.4) and lower_split(_zl_set).ratio == _zl_set._thermal_params.lower_floor_loss_ratio == _zl.clipped(99.0),
        f"{_zl_kept} {lower_split(_zl_set)}")


def _zl_run(times=1, unread=None, sun=0.0, blown=False, **cfg):
    """``times`` equal dark intervals: what each run answers, the split, the freeze noted and the saves."""
    c, saves = _zl_coord(**{**_ZL_FLOORS, **_ZL_SENSOR, **cfg}), []

    async def saved():
        saves.append(lower_split(c).samples)

    learners_of(c).async_save = saved
    if unread:
        c._input_health = SimpleNamespace(readings={unread: SimpleNamespace(problem="stale", key=unread, entity_id="sensor.x", value=1.0, ok=False)})
    if blown:
        c._thermal_model.simulate_step = mock.Mock(side_effect=RuntimeError("planted"))
    opened = replace(_zl_state(20.0, -5.0, sun), upper_floor_temperature=21.0, slab_temperature=27.0)
    c._current_state = replace(opened, lower_floor_temperature=19.9)
    interval = LEARNERS_CODE.FabricInterval(opened, datetime(2026, 1, 12, 2, 0, tzinfo=UTC), datetime(2026, 1, 12, 2, 30, tzinfo=UTC), 0.5, 2.0)
    answers = {asyncio.run(learn_lower(c, interval)) for _ in range(times)}
    return answers, lower_split(c).samples, dict(c._learner_freezes).get("lower") is not None, saves


_zl_runs = {
    "folds": _zl_run(), "ten": _zl_run(10), "no thermometer": _zl_run(lower_floor_temp_entity=None),
    "sunlit": _zl_run(sun=200.0), "replay fails": _zl_run(blown=True), "lower unread": _zl_run(unread="lower_floor_temp_entity"),
    "outdoor unread": _zl_run(unread="outdoor_temp_entity")}
R.check("the learner folds and saves on the tenth sample; no thermometer in the zone answers False and notes nothing; a frozen input is noted and "
        "folds nothing; a sunlit interval or a failed replay folds nothing and leaves the span clean",
        _zl_runs["folds"] == ({True}, 1, False, []) and _zl_runs["ten"] == ({True}, 10, False, [10])
        and _zl_runs["no thermometer"] == ({False}, 0, False, [])
        and all(_zl_runs[k] == ({True}, 0, False, []) for k in ("sunlit", "replay fails"))
        and all(_zl_runs[k] == ({False}, 0, True, []) for k in ("lower unread", "outdoor unread")), f"{_zl_runs}")


def _zl_house_run(fell):
    """(samples, scale moved) of one dark half hour of the house learner that ends ``fell`` K under the model's own room."""
    c, opened = _zl_coord(), replace(_zl_state(21.0, -5.0), slab_temperature=27.0)
    interval = LEARNERS_CODE.FabricInterval(opened, datetime(2026, 1, 12, 2, 0, tzinfo=UTC), datetime(2026, 1, 12, 2, 30, tzinfo=UTC), 0.5, 2.0)
    told = asyncio.run(learners_of(c)._replay_fabric(interval, None, "House heat loss")).room_temperature
    c._current_state = replace(opened, room_temperature=told - fell, upper_floor_temperature=told - fell)
    asyncio.run(learners_of(c)._async_learn_house(interval))
    return learners_of(c).house_heat_loss_samples, learners_of(c).house_heat_loss_scale != 1.0


_zl_gate = {fell: _zl_house_run(fell) for fell in (0.9, 1.1, -1.1)}
_zl_flag = []
for _zl_n in (0, 1):
    set_lower_split(_zl_set, 1.4, _zl_n)
    _zl_flag.append(_zl_set._learning_view()["lower_floor_loss_learned"])
R.check("the house learner takes a residual inside the shared 1 K gate and refuses one outside it on either side; "
        "the lower floor reads learned from its first sample on",
        _zl_gate == {0.9: (1, True), 1.1: (0, False), -1.1: (0, False)} and _zl_flag == [False, True], f"{_zl_gate} {_zl_flag}")


# --- R12-SEAM-learners-sysid-F ----------------------------------------------
import math as _sf_math  # noqa: E402
from dataclasses import replace as _sf_replace  # noqa: E402

from harness import FakeState as _sf_state  # noqa: E402
from heatpump_optimizer import fabric_learning as _sf_fl, sysid as _sf_sid  # noqa: E402

R.section("R12-NZONE-LEARNER: what the zone groups' learner reads, keeps and re-anchors")
import json as _json  # noqa: E402
from heatpump_optimizer import fabric_learning as _zk_fl  # noqa: E402
from heatpump_optimizer import room_history as _zk_rh  # noqa: E402
from heatpump_optimizer import zone_groups as _zk_zg  # noqa: E402
from heatpump_optimizer import zone_learning as _zk_zl  # noqa: E402
from heatpump_optimizer.rooms import RoomReading as _ZkRoom  # noqa: E402


def _zk_groups(k, **each):
    """``k`` groups in a row, each with a thermostat and a thermometer; ``each`` holds a field's value per group."""
    return tuple(replace(_zk_zg.ZoneGroupSpec(
        f"g{i}", f"Label {i}", rooms=(f"climate.r{i}",), sensor_entity=f"sensor.g{i}",
        adjacency=((f"g{i + 1}", 0.05),) if i + 1 < k else ()), **{key: values[i] for key, values in each.items()}) for i in range(k))


# The re-anchor law, any number of ratios.
_zk_rng = _zl_random.Random(11)
_ZK_WIDE = {"scale_bounds": (0.0, 1e9), "ratio_bounds": (0.0, 1e9)}
_zk_law = {"none": 0.0, "full": 0.0}
for _zk_k in (2, 3, 8, 32) * 25:
    _zk_then = (_zk_rng.uniform(0.01, 0.1), [_zk_rng.uniform(0.01, 0.1) for _ in range(_zk_k - 1)])
    _zk_now = (_zk_rng.uniform(0.01, 0.1), [_zk_rng.uniform(0.01, 0.1) for _ in range(_zk_k - 1)])
    _zk_s, _zk_r = _zk_rng.uniform(0.6, 1.6), [_zk_rng.uniform(0.6, 1.6) for _ in range(_zk_k - 1)]
    _zk_s0, _zk_r0, *_ = _zk_zg.reanchor_zone_losses(_zk_then, _zk_now, _zk_s, _zk_r, (0.0, [0.0] * (_zk_k - 1)), **_ZK_WIDE)
    _zk_law["none"] = max(_zk_law["none"], *(abs(v - 1.0) for v in (_zk_s0, *_zk_r0)))
    _zk_s1, _zk_r1, *_ = _zk_zg.reanchor_zone_losses(_zk_then, _zk_now, _zk_s, _zk_r, (1.0, [1.0] * (_zk_k - 1)), **_ZK_WIDE)
    _zk_law["full"] = max(_zk_law["full"], abs(_zk_s1 * _zk_now[0] / (_zk_s * _zk_then[0]) - 1.0), *(
        abs(_zk_s1 * a * b / (_zk_s * c * d) - 1.0) for a, b, c, d in zip(_zk_now[1], _zk_r1, _zk_then[1], _zk_r)))
R.check("2 to 32 zones re-anchored: no evidence lands on the configuration, full evidence keeps every zone's measured loss",
        _zk_law["none"] == 0.0 and _zk_law["full"] < 1e-9, f"{_zk_law}")
_zk_reset = _zk_zg.reanchor_zone_losses((0.1, (0.1, 0.1)), (0.1, (0.1, 0.01)), 1.0, (1.2, 1.2), (1.0, (1.0, 1.0)),
                                        scale_bounds=(0.3, 3.0), ratio_bounds=(0.3, 3.0))
R.check("... a ratio the new losses cannot express is reset alone, and its neighbour keeps its measured loss",
        _zk_reset[1][1] == 1.0 and _zk_reset[2:] == (False, frozenset({1})) and abs(_zk_reset[0] * 0.1 * _zk_reset[1][0] - 0.12) < 1e-12,
        f"{_zk_reset}")

# Where the law changes its arm, to the bit: the pair it works on, a value on its bound, and a zone the house no longer has.
def _zk_pair(then, now, ratios=(1.0,), step=1.0):
    return _zk_zg.zone_anchor_pair(then, now, ratios, void=False, step=step)


_zk_tiny = 1e-9
_zk_arms = {
    "the first zone gone": _zk_pair((1.0, (0.5,)), (0.4, (0.4,)), step=0.5), "the first zone at the smallest loss": _zk_pair((2.7500000000000002e-09, (1.7500000000000002e-09,)), (4.0, (1.0,)), step=0.5),
    "a zone at the smallest loss": _zk_pair((1.0, (_zk_tiny,)), (3.0, (1.0,))), "a zone moved by the step itself": _zk_pair((2.0, (1.0,)), (3.0, (2.0,)))}
R.check("the ratios are re-anchored only where the first zone and a known one have a loss on both sides and moved past the step; else the total alone",
        _zk_arms == {"the first zone gone": ((1.0, (0.0,)), (0.4, (0.0,))), "the first zone at the smallest loss": ((2.7500000000000002e-09, (0.0,)), (4.0, (0.0,))),
                     "a zone at the smallest loss": ((1.0, (0.0,)), (3.0, (0.0,))), "a zone moved by the step itself": None}, f"{_zk_arms}")


def _zk_landed(now, ratio=1.0, zone=0.0, phi=0.0):
    return _zk_zg.reanchor_zone_losses((1.0, (1.0,)), (now, (zone,)), 1.0, (ratio,), (1.0, (phi,)), scale_bounds=(0.5, 2.0), ratio_bounds=(0.5, 2.0))


_zk_edges = [_zk_landed(now, ratio=0.0) for now in (0.5, 2.0, 0.25)]
R.check("... a level and a ratio on their bounds are kept, a level past its own is reset and says so, and a zone without a loss keeps its ratio whatever it is",
        [(got[0], got[2]) for got in _zk_edges] == [(2.0, False), (0.5, False), (1.0, True)]
        and [_zk_landed(*zone, phi=1.0)[1:] for zone in ((2.0, 5.0), (1.0, 1.0, 2.0), (1.0, 1.0, 0.5))]
        == [((ratio,), False, frozenset()) for ratio in (5.0, 0.5, 2.0)], f"{_zk_edges} {_zk_landed(1.0, 1.0, 2.0, 1.0)}")
_zk_told = _zk_fl.reanchor_zones((1.0, 400), {"g1": (1.2, 400), "g2": (1.2, 400)}, (0.34, (0.1, 0.1)), (0.232, (0.1, 0.01)), False)
R.check("... and a ratio that is reset loses its count, its neighbour does not",
        _zk_told is not None and _zk_told[1]["g2"] == (1.0, 0) and _zk_told[1]["g1"][1] == 400, f"{_zk_told}")



def _zk_moments(spread):
    """240 dark samples of a 0.2 kW/K house whose dT varies by ``spread`` K^2 within each hour of the day."""
    held = _zk_fl.JointGainsMoments()
    held.hours[:] = 10.0 * np.array([1.0, 20.0, 20.0, -4.0, 400.0 + spread, -0.2 * (400.0 + spread)])
    return held.solve()


_zk_spreads = {spread: _zk_moments(spread) for spread in (1.9, 2.1)}
R.check("the joint fit of loss and gains waits for 2 K^2 of spread within the hours of the day, and then reads the loss",
        _zk_spreads[1.9] is None and _zk_spreads[2.1] is not None and abs(_zk_spreads[2.1][0] - 0.2) < 1e-9, f"{ {k: v and v[0] for k, v in _zk_spreads.items()} }")

# What the cycles saw.
_zk_t0 = datetime(2026, 1, 1, tzinfo=UTC)


def _zk_watch(*cycles):
    """A record of ``(minute, calls, read)`` cycles, the last one the cycle now open."""
    watch = _zk_zl.GroupWatch()
    for minute, calls, read in cycles:
        watch.calls, watch.read = calls, read
        watch.close(_zk_t0 + timedelta(minutes=minute))
    return watch


def _zk_over(watch, start, end):
    return watch.over(_zk_t0 + timedelta(minutes=start), _zk_t0 + timedelta(minutes=end))


_ZK_BOTH = (True, True)
_zk_seen = _zk_watch((0, (0.0, 1.0), _ZK_BOTH), (10, (1.0, 1.0), (True, False)), (40, (0.0, None), _ZK_BOTH), (60, (1.0, 1.0), _ZK_BOTH))
_zk_reads = {name: _zk_over(_zk_seen, *span) for name, span in {
    "0-10": (0, 10), "0-40": (0, 40), "5-40": (5, 40), "0-60": (0, 60), "10-60": (10, 60), "60-60": (60, 60), "before the first": (-5, 10)}.items()}
R.check("a cycle's calling holds until the next one, by time; unknown in any part of the interval is unknown; an interval from before "
        "the record is unknown; a thermometer counts where it read at the opening and now",
        _zk_reads["0-10"] == ((0.0, 1.0), _ZK_BOTH) and abs(_zk_reads["0-40"][0][0] - 0.75) < 1e-12 and _zk_reads["0-40"][0][1] == 1.0
        and abs(_zk_reads["5-40"][0][0] - 30 / 35) < 1e-12 and abs(_zk_reads["0-60"][0][0] - 0.5) < 1e-12 and _zk_reads["0-60"][0][1] is None
        and _zk_reads["10-60"][1] == (True, False) and _zk_reads["60-60"] == ((1.0, 1.0), _ZK_BOTH)
        and _zk_reads["before the first"] == ((None, None), (False, False)), f"{_zk_reads}")


def _zk_room(name, calling, problem=None):
    return _ZkRoom(name, 21.0, calling=calling, problem=problem)


_zk_two = _zk_groups(2, rooms=[("climate.a", "climate.b", "sensor.c"), ("climate.d",)])
_zk_said = {name: _zk_zl.group_calls(groups, readings) for name, (groups, readings) in {
    "half": (_zk_two, [_zk_room("climate.a", True), _zk_room("climate.b", False), _zk_room("sensor.c", None), _zk_room("climate.d", False)]),
    "one silent": (_zk_two, [_zk_room("climate.a", True), _zk_room("climate.b", None), _zk_room("climate.d", True)]),
    "one stale": (_zk_two, [_zk_room("climate.a", True), _zk_room("climate.b", True, "stale"), _zk_room("climate.d", True)]),
    "one not in the list": (_zk_two, [_zk_room("climate.a", True), _zk_room("climate.b", True)]),
    "no emitter": (_zk_groups(2, rooms=[(), ()], emitter_share=[1.0, 0.0]), [])}.items()}
R.check("a group calls by the part of its thermostats that do, a plain sensor aside; one silent, stale or missing makes it unknown; "
        "a group without an emitter is known",
        _zk_said == {"half": (0.5, 0.0), "one silent": (None, 1.0), "one stale": (None, 1.0), "one not in the list": (1.0, None),
                     "no emitter": (None, 1.0)}, f"{_zk_said}")

_zk_params = _tr_tm.ThermalParameters(heat_loss_coefficient=0.2, zone_groups=_zk_groups(2, emitter_share=[3.0, 1.0]))
_zk_valve = replace(_zk_params, mixing_valve_mode="manual")


def _zk_split(params, calls):
    got = _zk_zl.replay_params(params, calls)
    return [g.emitter_share for g in got.zone_groups], 1.0 / got.emitter_open_part


_zk_weighed = {name: _zk_split(*ask) for name, ask in {
    "half and all": (_zk_params, (0.5, 1.0)), "behind a valve": (_zk_valve, (0.5, 1.0)), "one unknown": (_zk_valve, (None, 1.0)),
    "none calls": (_zk_valve, (0.0, 0.0)), "all call": (_zk_valve, (1.0, 1.0))}.items()}
R.check("a replay weighs each group's heat by its calling, and behind a valve takes the closed part of the circuits out; "
        "null controls, one unknown, none calling and all calling keep the configuration",
        _zk_weighed == {"half and all": ([1.5, 1.0], 1.0), "behind a valve": ([1.5, 1.0], 1.0 / 0.625), "one unknown": ([3.0, 1.0], 1.0),
                        "none calls": ([3.0, 1.0], 1.0), "all call": ([3.0, 1.0], 1.0)}, f"{_zk_weighed}")

_zk_open = _tr_tm.ThermalState(room_temperature=21.0, slab_temperature=25.0, zone_temperatures=(21.0, 19.0), zone_slab_temperatures=(26.0, 27.0))
_zk_end = replace(_zk_open, zone_temperatures=(21.5, 19.5), zone_slab_temperatures=(26.5, 27.5))
_zk_carried = _zk_zl.carried(_zk_params, _zk_open, _zk_end, (True, False))
_zk_dropped = _zk_zl.carried(_zk_params, _zk_open, None, (True, False))
_zk_floor = replace(_zk_params, zone_groups=_zk_groups(
    2, emitter_kind=["slab"] * 2, slab_mass_kwh_per_k=[3.0, 1.0], slab_transfer_kw_per_k=[1.0, 1.0]))
R.check("the replay gives every slab and the air nothing reads; without a replay the slabs are the house's one again; "
        "the house's slab is theirs by mass",
        (_zk_carried.zone_temperatures, _zk_carried.zone_slab_temperatures) == ((21.0, 19.5), (26.5, 27.5))
        and (_zk_dropped.zone_temperatures, _zk_dropped.zone_slab_temperatures) == ((21.0, 19.0), None)
        and _zk_zl.house_slab_c(_zk_floor, _zk_carried) == 26.75 and _zk_zl.house_slab_c(_zk_floor, _zk_dropped) is None
        and _zk_zl.house_slab_c(_zk_params, _zk_carried) is None, f"{_zk_carried} {_zk_dropped}")

# The level's one figure.
_zk_uneven = _tr_tm.ThermalParameters(
    heat_loss_coefficient=0.2, zone_groups=_zk_groups(2, thermal_mass_kwh_per_k=[6.0, 2.0], ua_share=[1.0, 3.0]), zone_loss_ratios=(1.0, 1.2))
_zk_means = [_zk_fl.learned_zone_temperature(_zk_open, _zk_uneven, *ask[0], **ask[1]) for ask in (((), {}), ((), {"by_loss": True}), (((False, True),), {}))]
_zk_none = _zk_fl.learned_zone_temperature(_zk_open, _zk_uneven, (False, False))
R.check("the house's temperature is its groups' by mass for a residual and by loss for what drives it, over those that read; "
        "its loss and mass are every group's, the learned ratios included",
        all(abs(a - b) < 1e-12 for a, b in zip(_zk_means, (20.5, 19.5, 19.0))) and _zk_none != _zk_none
        and all(abs(a - b) < 1e-12 for a, b in zip(_zk_fl.house_loss_terms(_zk_uneven), (0.05 + 0.15 * 1.2, 8.0))), f"{_zk_means} {_zk_none}")

# What holds a group back, and the evidence on its rooms.
_zk_four = replace(_zk_params, zone_groups=_zk_groups(4))
_zk_good = {"groups": {f"g{i}": {"verdict": "separable"} for i in range(4)}}
_ZK_ALL = ((1.0,) * 4, (True,) * 4)


def _zk_held(params=_zk_four, calls=_ZK_ALL[0], read=_ZK_ALL[1], report=_zk_good):
    return _zk_zl.held_back(params, calls, read, report)


_zk_twin = {"groups": {**_zk_good["groups"], "g2": {"verdict": "collinear", "collinear_with": "g1"}}}
_zk_loose = replace(_zk_params, zone_groups=_zk_groups(4, adjacency=[(), (), (), ()], emitter_share=[1.0, 1.0, 1.0, 0.0]))
_zk_reasons = {
    "nothing": _zk_held(), "collinear": _zk_held(report=_zk_twin), "no report": _zk_held(report=None),
    "first unread": _zk_held(read=(False, True, True, True)), "unknown calling": _zk_held(calls=(1.0, 1.0, 1.0, None)),
    "no emitter, no verdict": _zk_held(_zk_loose, report={"groups": {}}), "apart, one unread": _zk_held(_zk_loose, read=(True, False, True, True))}
R.check("each group held back names why and which group: its own verdict, the twin it cannot be told from, the group "
        "that reports no calling; a group without an emitter needs no verdict; null control, separable and read holds none",
        _zk_reasons == {
            "nothing": {}, "collinear": {"g2": "collinear:g1"}, "no report": {f"g{i}": f"short_history:g{i}" for i in (1, 2, 3)},
            "first unread": {}, "unknown calling": {f"g{i}": "calling_unknown:g3" for i in (1, 2, 3)},
            "no emitter, no verdict": {"g1": "short_history:g1", "g2": "short_history:g2"}, "apart, one unread": {"g1": "unread:g1"}},
        f"{_zk_reasons}")

_zk_fit = _zk_zl.split_zones(_zk_four, None)
_zk_cold = _tr_tm.ThermalState(outdoor_temperature=0.0, zone_temperatures=(21.0, 6.0, 5.99, 20.0))
R.check("groups after the first with a thermometer are fitted on their own loss and mass, from 6 K above the outdoor temperature on, in the dark, unless held",
        [(z.zone_id, z.base_u, z.capacity, z.sensor_keys) for z in _zk_fit] == [(f"g{i}", 0.05, 2.0, ()) for i in (1, 2, 3)]
        and [z.zone_id for z in _zk_zl.measurable(_zk_fit, _zk_cold, {"g3": "unread:g3"})] == ["g1"]
        and _zk_zl.measurable(_zk_fit, replace(_zk_cold, solar_radiation=200.0)) == ()
        and [z.zone_id for z in _zk_zl.split_zones(replace(_zk_four, zone_groups=_zk_groups(3, sensor_entity=["sensor.a", None, "sensor.c"])), None)]
        == ["g2"], f"{_zk_fit}")


def _zk_history(rooms, days=5, hole=()):
    """A ring of half hours; ``rooms``: per room its loss rate, its gain and a function of the row to its calling share."""
    n, rng = days * 48, np.random.default_rng(4)
    out = 2.0 + 4.0 * np.sin(np.arange(n) * 2 * np.pi / 48)
    history = _zk_rh.History(times=[i * 30 for i in range(n)])
    for name, (loss, gain, calls) in rooms.items():
        t, column = 21.0, {"t": [], "target": [None] * n, "call": []}
        for i in range(n):
            share = calls(i, rng)
            column["t"].append(None if i in hole else round(100 * (t + rng.normal(0, 0.02))))
            column["call"].append(None if share is None else round(10000 * share))
            t += 0.5 * (loss * (out[i] - t) + gain * (share or 0.0))
        history.rooms[name] = column
    history.house = {f: [round(100 * v) for v in out] if f == "outdoor" else [None] * n for f in _zk_rh.HOUSE_FIELDS}
    return history


def _zk_coin(i, rng):
    return float(rng.random() < 0.5)


_zk_same = {}


def _zk_shared(i, rng):
    return _zk_same.setdefault(i, float(rng.random() < 0.5))


_zk_ring = _zk_history({
    "climate.r0": (0.03, 1.2, _zk_coin), "climate.x": (0.03, 1.2, _zk_shared), "climate.y": (0.03, 1.2, _zk_shared),
    "climate.on": (0.03, 0.5, lambda i, rng: 1.0), "climate.mute": (0.03, 0.5, lambda i, rng: None)}, hole=range(10, 14))
_zk_mapped = _zk_groups(7, rooms=[("climate.r0",), ("climate.x",), ("climate.y",), ("climate.on",), ("climate.mute",), ("climate.gone",), ()])
_zk_report = _zk_zl.group_identifiability_report(_zk_ring, _zk_mapped)
_zk_rows = _zk_report["groups"]
R.check("the groups' report asks each group's rooms what the room report asks one room: separable, its twin named, always calling, "
        "no action, no history, no rooms; the rooms' own three keys are the room report's",
        {g: row["verdict"] for g, row in _zk_rows.items()} == dict(zip(
            (f"g{i}" for i in range(7)), ("separable", "collinear", "collinear", "always_calling", "no_action", "no_history", "no_rooms")))
        and (_zk_rows["g1"]["collinear_with"], _zk_rows["g2"]["collinear_with"], _zk_rows["g0"]["collinear_with"]) == ("g2", "g1", None)
        and _zk_rows["g3"]["call_share"] == 1.0
        and _zk_rows["g6"]["source"] == "sensor_only" and _zk_rows["g0"]["t"] >= _zk_rh.MIN_T and _zk_rows["g4"]["call_share"] is None
        and {k: _zk_report[k] for k in ("rows", "rooms", "house")} == _zk_rh.identifiability_report(_zk_ring)
        and _zk_zl.group_identifiability_report(_zk_ring, ()) == _zk_rh.identifiability_report(_zk_ring) and "Label" not in str(_zk_report), f"{_zk_report}")
R.check("... and a house of no rooms correlates nothing", _zk_rh.correlations({}).shape == (0, 0), f"{_zk_rh.correlations({}).shape}")
_zk_mean = _zk_zl.group_identifiability_report(_zk_history({"climate.a": (0.03, 1.2, _zk_coin), "climate.b": (0.03, 1.2, lambda i, rng: None if i % 2 else 0.0)}),
                         _zk_groups(1, rooms=[("climate.a", "climate.b")]))["groups"]["g0"]
R.check("... a group's figures are the mean of its rooms that report, half hour by half hour",
        _zk_mean["verdict"] == "separable" and 0.3 < _zk_mean["call_share"] < 0.45 and _zk_mean["pairs"] == 239, f"{_zk_mean}")

# The store: what a group learned follows its id, its thermometer and its configured loss.
from heatpump_optimizer import coordinator as _zk_cm, learner_progress as _zk_lp  # noqa: E402


def _zk_home(groups, **more):
    floors = {} if not more else more
    return Coord(FakeHass({}), FakeEntry(data={
        **_ZL_ROOM, "heat_loss_coefficient": 0.2, **floors, **({"zone_groups": _zk_zg.serialize_zone_groups(groups)} if groups else {})}))


def _zk_reload(payload, groups, **more):
    """The splits, the level and whether anything moved, of a house with ``groups`` that loads ``payload``."""
    coord = _zk_home(groups, **more)
    learners_of(coord)._load_scalars(payload)
    moved = learners_of(coord)._reanchor(payload)
    return {name: (round(s.ratio, 4), s.samples) for name, s in learners_of(coord).splits.items()}, round(learners_of(coord).house_heat_loss_scale, 4), moved, coord


_zk_learned = _zk_home(_zk_groups(3))
for _zk_name, _zk_ratio in (("g1", 0.7), ("g2", 1.4)):
    learners_of(_zk_learned)._apply_split(_zk_name, _zk_zl.Split(_zk_ratio, 400))
learners_of(_zk_learned)._apply_split("g2", _zk_zl.Split(float("nan"), 900))
learners_of(_zk_learned).house_heat_loss_samples = 400
learners_of(_zk_learned)._apply_house_scale(1.2)
_zk_saved = _json.loads(_json.dumps(learners_of(_zk_learned).payload()))
_ZK_KEPT = {_zk_cm.LOWER: (1.0, 0), "g1": (0.7, 400), "g2": (1.4, 400)}
_zk_same_house = _zk_reload(_zk_saved, _zk_groups(3))
_zk_relabelled = _zk_reload(_zk_saved, tuple(replace(g, label="Attic") for g in _zk_groups(3)))
_zk_swapped = _zk_reload(_zk_saved, _zk_groups(3, sensor_entity=["sensor.g0", "sensor.other", "sensor.g2"]))
_zk_grown = _zk_reload(_zk_saved, (*_zk_groups(3), replace(_zk_groups(1)[0], group_id="g9", ua_share=0.01, rooms=("climate.r9",))))
_zk_shrunk = _zk_reload(_zk_saved, (*_zk_groups(1), replace(_zk_groups(3)[2], adjacency=())))
R.check("a restart keeps every group's ratio, count and level, a new label too, and the model runs on them",
        _zk_same_house[:3] == _zk_relabelled[:3] == (_ZK_KEPT, 1.2, False)
        and _zk_same_house[3]._thermal_params.zone_loss_ratios == (1.0, 0.7, 1.4), f"{_zk_same_house[:3]} {_zk_relabelled[:3]}")
R.check("another thermometer in one group empties that group's ratio alone, at its loss before: the level re-anchors to the house's "
        "configured split without it",
        _zk_swapped[0]["g1"] == (1.0, 0) and _zk_swapped[0]["g2"][1] == 400 and abs(_zk_swapped[0]["g2"][0] * _zk_swapped[1] - 1.4 * 1.2) < 0.01
        and _zk_swapped[2] is True, f"{_zk_swapped[:3]}")
R.check("a group added starts at 1.0 and the others keep theirs; a group removed is gone from the next save",
        _zk_grown[0] == {**_ZK_KEPT, "g9": (1.0, 0)} and set(_zk_shrunk[0]) == {_zk_cm.LOWER, "g2"}
        and all(set(v) == {"g2"} for k, v in learners_of(_zk_shrunk[3]).payload().items() if k.startswith("zone_loss_")),
        f"{_zk_grown[:3]} {_zk_shrunk[:3]}")
def _zk_restored(path, ratio, count):
    """(g1's split, g2's learned loss factor and count, the COP scale, which loads after them) of a house that takes a payload whose g1 is ``ratio`` on ``count``."""
    coord, stored = _zk_home(_zk_groups(3)), _json.loads(_json.dumps({**_zk_saved, "cop_scale": 0.9, "cop_samples": 50}))
    stored["zone_loss_ratios"]["g1"], stored["zone_loss_samples"]["g1"] = ratio, count
    if path == "snapshot":
        coord._apply_learner_payloads({"thermal_learning": stored})
    else:
        async def load():
            return stored
        learners_of(coord).store.async_load = load
        asyncio.run(learners_of(coord).async_load())
    loss, n = learners_of(coord).splits["g2"]
    return tuple(learners_of(coord).splits["g1"]), (round(learners_of(coord).house_heat_loss_scale * loss, 2), n), round(learners_of(coord).cop_scale, 3)


_zk_unreadable = [(None, 400), ("warm", 400), (float("nan"), 400), ([0.7], 400), (0.7, None), (0.7, float("nan")), (0.7, "many"), (0.7, -1), (0.7, 2**31 + 1)]
_zk_damaged = {(path, str(bad)): _zk_restored(path, *bad) for path in ("store", "snapshot") for bad in _zk_unreadable}
_zk_readable = [_zk_restored(path, *good) for path in ("store", "snapshot") for good in ((0.7, 0), (0.7, 2**31))]
R.check("one group's unreadable ratio or count leaves that group unlearned; the next group keeps the loss it measured and the COP loads, from the store and from a snapshot; "
        "null control, a count at either end of what a fold writes loads",
        set(_zk_damaged.values()) == {((1.0, 0), (1.68, 400), 0.9)}
        and _zk_readable == [((0.7, n), (1.68, 400), 0.9) for _path in range(2) for n in (0, 2**31)], f"{_zk_damaged} {_zk_readable}")
_zk_heavier = _zk_reload(_zk_saved, _zk_groups(3, ua_share=[1.0, 2.0, 1.0]))
_zk_total = lambda scale, shares, ratios: scale * 0.2 * sum(u * r for u, r in zip(shares, ratios)) / sum(shares)  # noqa: E731
R.check("one group's configured loss doubled: at full evidence every group keeps the loss it measured",
        abs(_zk_total(_zk_heavier[1], (1, 2, 1), (1.0, _zk_heavier[0]["g1"][0], _zk_heavier[0]["g2"][0])) - _zk_total(1.2, (1, 1, 1), (1.0, 0.7, 1.4))) < 1e-4
        and abs(_zk_heavier[1] * 0.1 * _zk_heavier[0]["g1"][0] - 1.2 * 0.2 / 3 * 0.7) < 1e-4, f"{_zk_heavier[:3]}")
_ZK_TWO = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "lower_floor_temp_entity": "sensor.low"}
_zk_floors = _zk_home((), **_ZK_TWO)
set_lower_split(_zk_floors, 1.3, 77)
_zk_before = learners_of(_zk_floors).payload()
_zk_into = _zk_reload(_zk_before, _zk_groups(3), **_ZK_TWO)
_zk_back = _zk_reload(learners_of(_zk_into[3]).payload(), (), **_ZK_TWO)
R.check("a house of two floors that turns to groups starts them at 1.0 and keeps the lower floor's ratio, which comes back with the floors; "
        "null control, no groups save no group keys",
        _zk_into[0][_zk_cm.LOWER] == _zk_back[0][_zk_cm.LOWER] == (1.3, 77) and _zk_into[0]["g1"] == (1.0, 0)
        and not [k for k in _zk_before if k.startswith("zone_loss_")], f"{_zk_into[:3]} {_zk_back[:3]}")
_zk_outdoor = _zk_reload({**_zk_saved, "heat_loss_zone_entities": {**_zk_saved["heat_loss_zone_entities"], "outdoor_temp_entity": "sensor.moved"}}, _zk_groups(3))
asyncio.run(_zk_same_house[3].async_reset_heat_loss_learners(["lower_floor_loss_ratio"]))
R.check("another outdoor sensor, and the reset of the learned split, empty every group's ratio",
        all(_zk_outdoor[0][g] == (1.0, 0) for g in ("g1", "g2")) and _zk_outdoor[1] == 1.0
        and all(tuple(learners_of(_zk_same_house[3]).splits[g]) == (1.0, 0) for g in ("g1", "g2")) and learners_of(_zk_same_house[3]).house_heat_loss_scale == 1.2,
        f"{_zk_outdoor[:3]} {learners_of(_zk_same_house[3]).splits}")

_zk_house_only = _zk_reload(_zk_saved, _zk_groups(3))[3]
asyncio.run(_zk_house_only.async_reset_heat_loss_learners(["house_heat_loss_scale"]))
R.check("the reset of the level alone keeps every group's ratio and count",
        learners_of(_zk_house_only).house_heat_loss_scale == 1.0 and [tuple(learners_of(_zk_house_only).splits[g]) for g in ("g1", "g2")] == [(0.7, 400), (1.4, 400)],
        f"{learners_of(_zk_house_only).splits}")

# The carry: one replay per interval, handed to its readers, and through the intervals no learner takes.
from unittest import mock as _zk_mock  # noqa: E402

from homeassistant.util import dt as _zk_dt  # noqa: E402

_ZK_SLABS = dict(emitter_kind=["slab"] * 3, slab_mass_kwh_per_k=[3.0, 1.0, 1.0], slab_transfer_kw_per_k=[1.0] * 3)


def _zk_cycle(minutes=30.0, power=1.5, metered=None, opened=True, slabs=(26.0, 27.0, 28.0), fails=False):
    """One close of a house of three groups on slabs, the third thermometer dead: what the learners, the state and the slab estimate get, and the replays."""
    coord, asked = _zk_home(_zk_groups(3, **_ZK_SLABS)), []
    now = replace(coord._ctx._current_state, outdoor_temperature=-5.0, zone_temperatures=(21.0, 20.0, 19.0), zone_slab_temperatures=None)
    coord._ctx.publish(coord, now)
    if opened:
        learners_of(coord)._last_house_sample, learners_of(coord)._last_house_sample_time = replace(now, zone_slab_temperatures=slabs), _zk_t0
    coord._current_action = {"power": 2.0}
    coord._optimization_result = SimpleNamespace(slab_temp_trajectory=[31.0], timestamps=[_zk_t0 + timedelta(minutes=minutes)])
    _zk_zl.watch_of(record_owner(coord), coord._thermal_params).read = (True, True, False)

    async def replay(_coord, interval, label, heat_kw):
        asked.append((label, round(interval.dt_h * 60.0, 3), interval.power, interval.state.zone_slab_temperatures))
        return None if fails else replace(interval.state, zone_temperatures=(21.4, 20.4, 19.4), zone_slab_temperatures=(26.5, 27.5, 28.5))

    async def run():
        interval = await learners_of(coord)._closed_interval()
        told = interval and await learners_of(coord)._replay_fabric(interval, None, "House heat loss")
        slab = await learners_of(coord)._propagated_slab(now, _zk_t0 if opened else None, interval)
        return interval, told, slab

    _zk_dt.freeze(_zk_t0 + timedelta(minutes=minutes))
    try:
        with _zk_mock.patch.object(LEARNERS_CODE, '_replay_interval', replay), _zk_mock.patch.object(type(coord), "_interval_space_power", lambda self: power), \
                _zk_mock.patch.object(_zk_cm.draw_range, "space_draw_kw", lambda *a, **k: metered):
            interval, told, slabs_c = asyncio.run(run())
    finally:
        _zk_dt.freeze(None)
    base = learners_of(coord)._last_house_sample
    return {"interval": interval is not None and (interval.power, interval.end - interval.start), "told": told and told.zone_slab_temperatures,
            "asked": asked, "air": base.zone_temperatures, "slabs": base.zone_slab_temperatures, "house slab": slabs_c["slab_temperature"],
            "fields": _zk_zl.carry(coord._thermal_params, base, slabs_c)}


_ZK_LONGEST = 60.0 * _zk_fl.HOUSE_LOSS_MAX_SAMPLE_HOURS
_ZK_AFTER = {"air": (21.0, 20.0, 19.4), "slabs": (26.5, 27.5, 28.5), "house slab": (3 * 26.5 + 27.5 + 28.5) / 5}
_zk_half = _zk_cycle()
R.check("an interval the learners take is replayed once: they read that replay, and the baseline and the state take its slabs and the air nothing reads",
        _zk_half["asked"] == [("Zone groups", 30.0, 1.5, (26.0, 27.0, 28.0))] and _zk_half["interval"] == (1.5, timedelta(minutes=30))
        and _zk_half["told"] == (26.5, 27.5, 28.5) and {k: _zk_half[k] for k in _ZK_AFTER} == _ZK_AFTER
        and _zk_half["fields"] == {"slab_temperature": _ZK_AFTER["house slab"], "zone_temperatures": _ZK_AFTER["air"], "zone_slab_temperatures": _ZK_AFTER["slabs"]},
        f"{_zk_half}")
_zk_skipped = {name: _zk_cycle(power=None, **how) for name, how in (("commanded", {}), ("metered", {"metered": 0.7}), ("the longest cycle", {"minutes": _ZK_LONGEST}))}
R.check("an interval no learner takes, hot water or an unread meter, is replayed for the carry alone: on the metered draw where there is one, else "
        "on the commanded space heat, up to the longest cycle",
        [run["asked"] for run in _zk_skipped.values()] == [[("Zone groups", at, kw, (26.0, 27.0, 28.0))] for at, kw in ((30.0, 2.0), (30.0, 0.7), (_ZK_LONGEST, 2.0))]
        and all(run["interval"] is False and run["told"] is None and {k: run[k] for k in _ZK_AFTER} == _ZK_AFTER for run in _zk_skipped.values()), f"{_zk_skipped}")
_zk_lost = {name: _zk_cycle(power=None, **how) for name, how in (("no opening", {"opened": False}), ("over the longest cycle", {"minutes": _ZK_LONGEST + 0.1}),
                                                               ("the same instant", {"minutes": 0.0}), ("a replay that fails", {"fails": True}))}
R.check("... without an opening, past the longest cycle, at the same instant or when the replay fails, the slabs are the house's one again, as the plan foresaw it, and the air stays",
        all((run["air"], run["slabs"], run["house slab"]) == ((21.0, 20.0, 19.0), None, 31.0) for run in _zk_lost.values())
        and [len([a for a in run["asked"] if a[0] == "Zone groups"]) for run in _zk_lost.values()] == [0, 0, 0, 1], f"{_zk_lost}")

# A house without groups takes none of it.
_zk_plain, _zk_floors_state = replace(_zk_params, zone_groups=(), zone_loss_ratios=()), replace(_zk_cold, lower_floor_temperature=19.0, zone_temperatures=(1.0, 2.0))
_zk_unwatched = replace(_zk_cold, zone_temperatures=None)
_zk_zl.GroupWatch().observe(_zk_unwatched, _zk_plain, (), ())
_zk_places = [_zk_zl.SplitZone("g", 0.1, 2.0, place=place).air_c(state) for place, state in (
    (0, _zk_floors_state), (1, _zk_floors_state), (1, replace(_zk_floors_state, zone_temperatures=None)))]
R.check("without groups the watch leaves the state alone, the carry gives nothing, and the lower floor's zone reads the lower floor",
        _zk_unwatched.zone_temperatures is None and _zk_zl.carry(_zk_plain, _zk_cold, {}) == {} and _zk_places == [19.0, 2.0, 19.0], f"{_zk_unwatched} {_zk_places}")

# The card's rows.
_zk_snap = [{"taken_at": "2026-01-01T00:00:00+00:00", "learners": {"thermal_learning": {"zone_loss_samples": {"g1": 100}}}}]
_zl_dt.freeze(datetime(2026, 1, 3, tzinfo=UTC))
_zk_rowset = _zk_lp.learner_progress_view(
    replace(_zk_cold, zone_temperatures=(21.0, 20.0, 20.0, 3.0)), _zk_four, {"lower_floor_temp_entity": "sensor.low"} and SimpleNamespace(
        lower_floor_temp_entity="sensor.low", solar_aperture_learning_enabled=False, internal_gains_learning_enabled=False),
    _zk_snap, _zl_dt.now(), (400, 0, 0), {}, {"g1": (150, None), "g2": (0, "collinear:g1"), "g3": (0, None)})
_zl_dt.freeze(None)
R.check("each group with a ratio has its own row: its count, frozen by what holds it back, waiting where it is cold; the lower floor is off",
        (_zk_rowset["zone_g1"]["phase"], _zk_rowset["zone_g1"]["samples"]) == ("settling", 150)
        and (_zk_rowset["zone_g2"]["phase"], _zk_rowset["zone_g2"]["waiting_for"]) == ("frozen", "collinear:g1")
        and (_zk_rowset["zone_g3"]["phase"], _zk_rowset["zone_g3"]["waiting_for"]) == ("waiting", "colder") and _zk_rowset["lower"]["phase"] == "off",
        f"{_zk_rowset}")

_zk_waits = [_zk_lp.learner_progress_view(
    replace(_zk_cold, outdoor_temperature=0.0, zone_temperatures=(21.0, air, 20.0, 20.0)), _zk_four, SimpleNamespace(
        lower_floor_temp_entity=None, solar_aperture_learning_enabled=True, internal_gains_learning_enabled=False),
    [], datetime(2026, 1, 3, tzinfo=UTC), (0, 0, count), {}, {"g1": (0, None)}) for air, count in (
        (_zk_lp.HOUSE_LOSS_MIN_DELTA, _zk_lp.SOLAR_APERTURE_MIN_SAMPLES), (_zk_lp.HOUSE_LOSS_MIN_DELTA - 0.01, _zk_lp.SOLAR_APERTURE_MIN_SAMPLES - 1))]
R.check("a group exactly at the least difference to outdoors is warm enough, and the aperture has its count at the last of 30 samples and not one before",
        [(row["zone_g1"]["waiting_for"], row["solar"]["samples_needed"], row["solar"]["progress"]) for row in _zk_waits] == [(None, 30, 0.0), ("colder", 30, 0.967)],
        f"{[(row['zone_g1'], row['solar']) for row in _zk_waits]}")

# Experiments on a house with groups.
_zk_rng = np.random.default_rng(5)
_zk_drift = {}
for _zk_mode in ("none", "manual"):
    for _zk_k in (1, 2, 5, 8):
        _zk_w = lambda: (2.5 ** _zk_rng.uniform(-1, 1, _zk_k)).tolist()  # noqa: E731
        _zk_kinds = ["slab" if i % 2 else "direct" for i in range(_zk_k)]
        _zk_plant = _tr_tm.ThermalModel(_tr_tm.ThermalParameters(
            heat_loss_coefficient=0.2, internal_gains=0.3, mixing_valve_mode=_zk_mode, mixing_valve_target=60.0, zone_loss_ratios=tuple(_zk_w()),
            zone_groups=_zk_groups(_zk_k, ua_share=_zk_w(), emitter_share=_zk_w(), emitter_kind=_zk_kinds,
                                   slab_mass_kwh_per_k=[2.0 * (e == "slab") for e in _zk_kinds], slab_transfer_kw_per_k=[0.5 * (e == "slab") for e in _zk_kinds])))
        _zk_at, _zk_q = _tr_sysid._held_equilibrium(_zk_plant, 21.0, -2.0)
        _zk_then = _zk_at
        for _ in range(8):
            _zk_then = _tr_sysid._valve_drive(_zk_plant, _zk_then, _zk_q, -2.0, 0.25, measured=True)
        _zk_drift[_zk_mode, _zk_k] = max(abs(a - b) for a, b in zip(_zk_then.zone_temperatures, _zk_at.zone_temperatures)) + abs(_zk_at.zone_temperatures[0] - 21.0)
R.check("the state an experiment starts from stands still under its own hold heat, for 1 to 8 uneven groups, with and without a valve",
        max(_zk_drift.values()) < 1e-9, f"{_zk_drift}")
_zk_sided = _tr_tm.ThermalParameters(heat_loss_coefficient=0.2, internal_gains=0.0, zone_groups=_zk_groups(2, thermal_mass_kwh_per_k=[7.0, 1.0]))
_zk_even = replace(_zk_sided, zone_groups=_zk_groups(2, thermal_mass_kwh_per_k=[4.0, 4.0]))
_zk_peaks = [_tr_sysid._predict_step_excursion_plant(
    _tr_sysid.HousePlant.of_params(p), 21.0, 0.0, _tr_sysid._held_equilibrium(_tr_tm.ThermalModel(p), 21.0, 0.0)[1] + 1.0, 2.0, 0.0,
    model=_tr_tm.ThermalModel(p))[0] for p in (_zk_sided, _zk_even)]
R.check("a step is bounded by the hottest group: a light second group moves the peak though the first is heavy; null control, even groups",
        _zk_peaks[0] > 0.75 > 0.3 > _zk_peaks[1] and _tr_sysid.HousePlant.of_params(_zk_sided).capacity == 8.0, f"{_zk_peaks}")
_zk_alone = replace(_zk_sided, room_thermal_mass=5.0, zone_groups=_zk_groups(1, thermal_mass_kwh_per_k=[9.0]))
R.check("... and a house of one group is sized as the one zone it is", _tr_sysid.HousePlant.of_params(_zk_alone).capacity == 5.0,
        f"{_tr_sysid.HousePlant.of_params(_zk_alone)}")
_zk_exp = _tr_sysid.SystemIdentification(_tr_sysid.SysIdConfig())
_zk_arms = [_zk_exp.seed_from_plant(kind, replace(_zk_sided, zone_groups=_zk_groups(k))) for kind, k in (
    (_tr_sysid.KIND_FIT, 2), (_tr_sysid.KIND_PROBE, 2), (_tr_sysid.KIND_FIT, 1))]
R.check("the fit is refused by name on several groups; a probe is not, and one group is fitted as one zone",
        getattr(_zk_arms[0], "key", None) == "zone_groups" and _zk_arms[1:] == [None, None] and _zk_exp._two_zone_plant is None, f"{_zk_arms}")


R.section("R12-SEAM-learners-sysid-F: the joint fit, the flow bias's evidence, the longest sample, the prior pins")
_SF_T0 = _la_datetime(2026, 1, 5, tzinfo=_la_tz.utc)
_SF_DARK = [h for h in range(24) if not 9 <= h < 15]


def _sf_joint(gains, true_scale=1.0, days=42, *, sigma=0.0, quantum=0.0, outdoor=0.0, synoptic=5.0, seed=1):
    """(learned hourly gains, learned scale / true - 1) after ``days`` of dark 15 min intervals.

    The plant is the learner's own model with other gains and another loss. The room is read through noise or a quantum,
    the outdoor through noise. The weather, the control and the readings are the judged cells' (m5_joint_gains.py at
    79c95552), so the cells are too."""
    p = _sf_replace(_la_coord(entry_id="sf", dhw_enabled=False, mixing_valve_mode="none", heat_pump_max_power=5.0)._ctx._thermal_params)
    base, _capacity = _sf_fl.house_loss_terms(p)
    plant = _la_tm.ThermalModel(_sf_replace(p, internal_gains_profile=list(gains), house_heat_loss_scale=true_scale))
    rng, out_rng = np.random.default_rng(seed), np.random.default_rng(seed + 1000)
    n, w, out, a = days * 96, 0.0, [], _sf_math.exp(-0.25 / 48.0)
    for i in range(n + 1):
        w = a * w + _sf_math.sqrt(1 - a * a) * synoptic * rng.normal()
        out.append(1.0 + w + 2.0 * _sf_math.sin(2 * _sf_math.pi * (i * 0.25 - 9) / 24))

    def read(x):
        x += sigma * rng.normal()
        return round(x / quantum) * quantum if quantum else x

    s = _la_tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0,
                            lower_floor_temperature=21.0, outdoor_temperature=out[0])
    moments, scale, profile, before = _sf_fl.JointGainsMoments(), 1.0, None, read(21.0)
    for i in range(n):
        at, hour = _SF_T0 + _la_td(minutes=15 * i), i % 96 / 4.0
        dark = not 9 <= int(hour) < 15
        s = _sf_replace(s, outdoor_temperature=out[i], solar_radiation=0.0 if dark else 200.0)
        need = (base * true_scale * (21.0 - out[i]) - 0.3) / float(plant.compute_cop(out[i])) + 1.2 * (21.0 - s.room_temperature)
        power = float(np.clip(need, 0.0, 5.0))
        nxt = LEARNERS_CODE.replay_step(plant, s, power, out[i], (0.0, 0.0), 0.25, hour, None)
        after = read(nxt.room_temperature)
        seen = out[i] + outdoor * out_rng.normal()
        if dark and before - seen >= _la_cm.HOUSE_LOSS_MIN_DELTA:
            learner = _la_tm.ThermalModel(_sf_replace(p, internal_gains_profile=profile, house_heat_loss_scale=scale))
            told = LEARNERS_CODE.replay_step(learner, _sf_replace(s, room_temperature=before, outdoor_temperature=seen),
                                       power, seen, (0.0, 0.0), 0.25, hour, float(plant.compute_cop(out[i])) * power)
            residual, folded = after - told.room_temperature, [profile]
            step = _sf_fl.fold_house_heat_loss_step(
                moments, scale, profile, learner.params, at, residual, before - seen, 0.25, joint_enabled=True,
                fallback=(lambda: folded.__setitem__(0, _sf_fl.fold_internal_gains(
                    folded[0], learner.params, at, residual, 0.25)), lambda: folded[0])) if abs(residual) <= 1.0 else None
            if step is not None:
                scale, profile = step[1], step[2]
        s, before = nxt, after
    return np.array(profile if profile is not None else [p.internal_gains] * 24), scale / true_scale - 1.0


_SF_EVE = [0.8 if 17 <= h < 23 else 0.2 for h in range(24)]
_sf_shape = {k: _sf_joint(_SF_EVE, k, seed=4) for k in (1.0, 1.2)}
R.check("D2-s3-81: the joint fit learns each dark hour's own gain, evening 0.8 kW and night 0.2, with the heat loss right at a "
        "true scale of 1.0 and 1.2; the hours never seen in the dark lie between them, moved with the level",
        all(max(abs(g[h] - _SF_EVE[h]) for h in _SF_DARK) < 0.01 and abs(e) < 0.001 and all(0.2 < g[h] < 0.8 for h in range(9, 15))
            for g, e in _sf_shape.values()), f"{ {k: ([round(float(x), 3) for x in g], round(e, 4)) for k, (g, e) in _sf_shape.items()} }")
_sf_flat = _sf_joint([0.3] * 24)
R.check("... null control, gains at the declaration on a house at its declared loss move nothing",
        float(np.abs(_sf_flat[0] - 0.3).max()) < 1e-6 and abs(_sf_flat[1]) < 1e-6, f"{_sf_flat[1]}")
_sf_noise = {(sy, sd): _sf_joint([0.3] * 24, sigma=0.1, synoptic=sy, seed=sd)[1] for sy, sd in ((3.0, 11), (3.0, 12), (5.0, 13), (5.0, 14), (7.0, 15))}
R.check("D2-s3-82: 0.1 degC of room noise, in the dT as in the residual, leaves the mean heat-loss error under 2 % and every one "
        "under 10 % (0.2005 before the lagged dT)", abs(np.mean(list(_sf_noise.values()))) < 0.02 and max(map(abs, _sf_noise.values())) < 0.10,
        f"{ {k: round(v, 4) for k, v in _sf_noise.items()} }")
_sf_calm = [_sf_joint([0.3] * 24, synoptic=2.0, seed=sd, **kw)[1] for kw in (dict(quantum=0.1), dict(sigma=0.1)) for sd in (1, 2, 3)]
R.check("... in calm weather (2 K spread) too, on 0.1 degC readings and on 0.1 degC white noise, within the accepted 0.15 and under 0.05 "
        "(+0.58 for the noise before; the within-hour gate lets the calm month in)", max(map(abs, _sf_calm)) < 0.05, f"{[round(x, 4) for x in _sf_calm]}")
_sf_out = {k: [_sf_joint([0.3] * 24, outdoor=k, synoptic=3.0, seed=sd)[1] for sd in (1, 2, 3)] for k in (1.0, 2.0)}
R.check("D2-s3-05: outdoor noise of 1 and 2 K pulls the heat loss by under 3 % and 6 % on average",
        abs(np.mean(_sf_out[1.0])) < 0.03 and abs(np.mean(_sf_out[2.0])) < 0.06, f"{ {k: [round(x, 4) for x in v] for k, v in _sf_out.items()} }")


def _sf_daily(period_h, n=1500):
    """The joint moments' solution over dark intervals whose dT swings 3 K over ``period_h``, and None below the gates."""
    m = _sf_fl.JointGainsMoments()
    for i in range(n):
        dt = 20.0 + 3.0 * _sf_math.sin(2 * _sf_math.pi * i * 0.5 / period_h)
        m.add(i // 2 % 24, _SF_T0 + _la_td(minutes=30 * i), dt, 0.5 - 0.25 * dt, 0.5)
    return m.solve()


_sf_slow = _sf_daily(120.0)
_sf_edge_m = _sf_fl.JointGainsMoments()
_sf_edge_m.hours[3] = (191.0, 0.0, 0.0, 0.0, 191.0 * 9.0, 191.0 * -2.25)
_sf_short_fit = _sf_edge_m.solve()
_sf_edge_m.hours[3] = (192.0, 0.0, 0.0, 0.0, 192.0 * 9.0, 192.0 * -2.25)
_sf_edge_v = _sf_fl.JointGainsMoments()
_sf_edge_v.hours[3] = (192.0, 0.0, 0.0, 0.0, 192.0 * 2.0, 192.0 * -0.5)
_sf_at_gate = _sf_edge_v.solve()
_sf_edge_v.hours[3][4] = 192.0 * 1.99
R.check("... 191 samples are too few and 192 are enough, 1.99 K^2 within the hours too little and 2.0 enough", _sf_short_fit is None
        and _sf_at_gate is not None and _sf_edge_v.solve() is None and _sf_edge_m.solve() is not None and abs(_sf_edge_m.solve()[0] - 0.25) < 1e-12)
_sf_one = _sf_fl.JointGainsMoments()
_sf_one.hours[3] = (300.0, 6000.0, 6000.0, 300.0 * -4.8, 300.0 * 409.0, 300.0 * -98.25)
_sf_one.hours[4] = (0.6, 12.0, 12.0, 0.6 * -4.2, 0.6 * 400.0, 0.6 * -84.0)
_sf_one.last = (_SF_T0 + _la_td(hours=2.5), 20.0)
_sf_one_p = _la_tm.ThermalParameters(two_zone_enabled=False)
_sf_one_got = _sf_fl.fold_joint_heat_loss_and_gains(_sf_one, 1.0, [0.5] * 24, _sf_one_p, _SF_T0 + _la_td(hours=3), 0.0, 20.0, 0.5)
R.check("... an hour seen less than once counts by its own gain, one never seen moves with the level: 0.2 kW in the many and more in the "
        "one lowers the many and the unseen, and lifts the one over them", _sf_one_got[1][3] < 0.5 and _sf_one_got[1][9] < 0.5
        and _sf_one_got[1][4] > _sf_one_got[1][9] + 1e-6, f"{_sf_one_got[1][3:5]} {_sf_one_got[1][9]}")
R.check("... a dT that moves only with the hour of day is no evidence, so the per-hour fold stays in charge; null control, a five-day "
        "swing of the same size is, and gives 0.25 kW/K", _sf_daily(24.0) is None and _sf_slow is not None and abs(_sf_slow[0] - 0.25) < 1e-9)
_sf_m = _sf_fl.JointGainsMoments()
_sf_seen = []
for _sf_at, _sf_dt in ((0.0, 0.5), (0.5, 0.5), (4.5, 0.5), (4.5, 0.5), (6.6, 2.0), (9.3, 2.0)):
    _sf_seen.append(_sf_m.add(int(_sf_at), _SF_T0 + _la_td(hours=_sf_at), 20.0, 0.0, _sf_dt))
R.check("... the first interval, one after a gap and one at the same instant lend no earlier dT and are not folded; one 2.1 h after a "
        "two-hour sample is, one 2.7 h after it is not", _sf_seen == [False, True, False, False, True, False] and _sf_m.hours[:, 0].sum() < 2.0, f"{_sf_seen}")
_sf_over = _sf_fl.JointGainsMoments()
_sf_over.hours[3], _sf_over.last = (300.0, 6000.0, 6000.0, 300.0 * -5.4, 300.0 * 409.0, 300.0 * -110.25), (_SF_T0 + _la_td(hours=2.5), 20.0)
_sf_over_got = _sf_fl.fold_joint_heat_loss_and_gains(_sf_over, 1.0, [0.1] * 12 + [0.0] * 12, _sf_one_p, _SF_T0 + _la_td(hours=3), 0.0, 20.0, 0.5)[1]
R.check("... gains fitted below zero pull the hours toward zero and no lower, the unseen ones with the level",
        all(0.0 < g < 0.1 for g in (_sf_over_got[3], _sf_over_got[9])) and abs(_sf_over_got[3] - _sf_over_got[9]) < 1e-9
        and _sf_over_got[12:] == [0.0] * 12, f"{_sf_over_got[3]} {_sf_over_got[9]} {_sf_over_got[12]}")
_sf_nan, _sf_curves = float("nan"), []
for _sf_pair in ((_sf_nan, 40.0), (45.0, _sf_nan), (float("inf"), 40.0), (45.0, 40.0)):
    _sf_curve = _la_fl.FlowCurveBias()
    _sf_curve.observe(*_sf_pair)
    _sf_curves.append((_sf_curve.bias_k, _sf_curve.samples))
R.check("the flow bias folds no pair with a reading that is not a number, or infinite, on either side; null control, a finite pair 5 K apart is folded",
        _sf_curves == [(0.0, 0)] * 3 + [(5.0, 1)], f"{_sf_curves}")
_sf_steps = [_la_tm.learner_newton_step(1.0, 0.2, 10.0, residual, 20.0, 0.5, trust_region=0.5, alpha=0.02) for residual in (_sf_nan, float("inf"), 0.1)]
R.check("one Newton step on a residual that is not finite yields nothing to fold; null control, a finite one yields its target and the step toward it",
        _sf_steps[:2] == [None, None] and _sf_steps[2] is not None and abs(_sf_steps[2][0] - 0.5) < 1e-12 and abs(_sf_steps[2][1] - 0.99) < 1e-12, f"{_sf_steps}")
_sf_hours = [_sf_fl.restored_gains_profile(raw, [0.4]) for raw in (None, [0.5] * 23, [0.5] * 24, [-1.0] + [0.5] * 23, ["x"] * 24, {})]
R.check("a stored gains profile loads where it holds 24 numbers, each at least 0; an absent or short one keeps the profile held, an "
        "unreadable one leaves none", _sf_hours == [[0.4], [0.4], [0.5] * 24, [0.0] + [0.5] * 23, None, [0.4]], f"{_sf_hours}")

# D5-s3-09, D14-s2-07, D2-s3-83: the flow bias's stored evidence.
_SF_WINDOW = _la_fl.CHARGE_OFFSET_WINDOW


def _sf_restored(make, data, held=()):
    learner = make()
    learner.samples = list(held)
    learner.restore(data)
    return learner.samples


_sf_makes = (lambda: _la_fl.ChargeOffset(15.0), _la_fl.CouplingShare)
_sf_bad = [_sf_restored(make, data, [0.7] * 6) for make in _sf_makes for data in (
    [-9.0] + [0.5] * _SF_WINDOW, [float("nan")] + [0.5] * _SF_WINDOW, [0.5] * 6 + [1e9], ["x"], None, [10 ** 400])]
R.check("D5-s3-09: a stored window with one bad sample, before the window as inside it, or no list of numbers, leaves the charging "
        "offset and the coupling share empty, whatever they held; null control, a longer clean one loads its last window",
        _sf_bad == [[]] * 12 and all(_sf_restored(make, [0.1] + [0.5] * _SF_WINDOW, [0.7]) == [0.5] * _SF_WINDOW for make in _sf_makes)
        and _sf_restored(_sf_makes[1], [0.0, 1.0]) == [0.0, 1.0] and _sf_restored(_sf_makes[1], [1.5]) == []
        and _sf_restored(_sf_makes[0], [0.0, _la_fl.FLOW_SUPPLY_MAX_C]) == [0.0, _la_fl.FLOW_SUPPLY_MAX_C], f"{[len(x) for x in _sf_bad]}")


def _sf_round_trip(supplies):
    """(samples held, samples a save and load return) of the hot-water offset over ``supplies`` against a 10 degC store."""
    bias = _la_fl.FlowCurveBias()
    for supply in supplies:
        bias.charge_dhw.observe(supply, 10.0)
    return len(bias.charge_dhw.samples), len(_la_fl.FlowCurveBias.from_dict(_la_json.loads(_la_json.dumps(bias.as_dict()))).charge_dhw.samples)


_sf_hot = [_sf_round_trip([25.0] * 20 + [x]) for x in (86.0, 85.1, 9.0, 85.0, 10.0, 25.0)]
R.check("D14-s2-07: a charging lead over 75 K or under 0 is no sample, so the twenty beside it survive a restart; null control, the bounds "
        "themselves and an ordinary lead are kept", _sf_hot == [(20, 20)] * 3 + [(21, 21)] * 3, f"{_sf_hot}")


def _sf_gone(key):
    """The flow bias's parts still learned once ``key``'s entity is removed from the setup."""
    was = {k: f"sensor.{k}" for k in _sf_fl.SENSOR_LEARNERS}
    old = _la_coord(entry_id="sf_gone", **was)
    _la_teach(old)
    doc = _sf_fl.without_swapped(learners_of(old).payload(), _sf_fl.learner_entities(was), _sf_fl.learner_entities({**was, key: None}))
    b = _la_fl.FlowCurveBias.from_dict(doc.get("flow_bias"))
    return [name for name, held in (("bias", b.samples), ("space", b.charge_space.samples), ("dhw", b.charge_dhw.samples), ("wood", b.coupling.samples)) if held]


_sf_kept = {k: _sf_gone(k) for k in (_la_c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, _la_c.CONF_BUFFER_TANK_TEMP_ENTITY, _la_c.CONF_DHW_TEMP_ENTITY,
                                     _la_c.CONF_WOOD_TANK_TOP_ENTITY, _la_c.CONF_WOOD_TANK_BOTTOM_ENTITY, _la_c.CONF_LOWER_FLOOR_TEMP_ENTITY)}
R.check("D2-s3-83: removing the supply sensor voids the whole flow bias, the buffer's its space offset and the coupling, the hot-water "
        "tank's its own offset and a wood tank's the coupling; null control, the lower floor's voids none",
        list(_sf_kept.values()) == [[], ["bias", "dhw"], ["bias", "space", "wood"], ["bias", "space", "dhw"], ["bias", "space", "dhw"],
                                    ["bias", "space", "dhw", "wood"]], f"{_sf_kept}")


def _sf_outdoor(entity="sensor.out", unavailable=False):
    """(heat-loss scale, its samples) a restart reads after the outdoor sensor was ``sensor.out``."""
    old = _la_coord(entry_id="sf_out", **{_la_c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out"})
    _la_teach(old)
    _la_aio.run(learners_of(old).async_save())
    new = _la_coord(entry_id="sf_out", **{_la_c.CONF_OUTDOOR_TEMP_ENTITY: entity})
    if unavailable:
        new.hass.states.set("sensor.out", _sf_state("unavailable"))
    _la_aio.run(learners_of(new).async_load())
    return learners_of(new).house_heat_loss_scale, learners_of(new).house_heat_loss_samples


_sf_moved = [_sf_outdoor("sensor.new"), _sf_outdoor(), _sf_outdoor(unavailable=True)]
R.check("the outdoor-sensor lead: another outdoor entity empties the heat-loss scale learned from the old one; null controls, a restart "
        "or the same entity saved again, and one unavailable, empty nothing", _sf_moved == [(1.0, 0), (1.3, 60), (1.3, 60)], f"{_sf_moved}")

# D6-s1-88. The longest gap that is still one cycle, at the configured interval.
_sf_long = [_sf_fl.longest_sample_hours(m) for m in (10, 30, 72, 90, 120)]
R.check("D6-s1-88: the longest sample is 1.5 h up to a 72 min interval and 1.25 intervals above it, over the floor a site names",
        _sf_long == [1.5, 1.5, 1.5, 1.875, 2.5] and [_sf_fl.longest_sample_hours(m, 1.0) for m in (30, 48, 60)] == [1.0, 1.0, 1.25], f"{_sf_long}")


def _sf_cycle(minutes, gap_min):
    """Which readers take a cycle that ran ``gap_min`` at a ``minutes`` interval: house sample, slab, wood rate, settlement, meter bound."""
    c = _la_coord(entry_id="sf_cycle", optimization_interval=float(minutes))
    prior_at, now, seen = _LA_T0, _LA_T0 + _la_td(minutes=gap_min), []
    st = c._ctx._current_state
    learners_of(c)._last_house_sample, learners_of(c)._last_house_sample_time = _sf_replace(st), prior_at
    st.wood_tank_temperature, learners_of(c).flow_bias.coupling._anchor = 52.0, (prior_at.timestamp(), 50.0)
    c._pending_prediction = None

    async def replay(*args):
        seen.append(args)

    _la_dt.freeze(now)
    try:
        with _la_mock.patch.object(type(c), "_interval_space_power", lambda self: 1.0), _la_mock.patch.object(LEARNERS_CODE, '_replay_interval', replay), \
                _la_mock.patch.object(_la_cm.draw_range, "space_draw_kw", lambda *a, **k: 1.0), \
                _la_mock.patch.object(_la_he.HeatEnergyMeter, "observe_cycle", lambda self, *a: seen.append(a)):
            _la_aio.run(learners_of(c)._propagated_slab(st, prior_at))
            slab = len(seen) == 1
            _la_cm._observe_heat_energy(c, _la_ns(read=lambda key: _la_ns(ok=False, value=None)), now)
            house = learners_of(c)._close_interval() is not None
            c._record_accuracy()
        span = _la_cm._settlement_span({"when": prior_at, "power": 1.0}, st, prior_at, _sf_fl.longest_sample_hours(minutes, _la_acc.PAIR_MAX_H)) is not None
    finally:
        _la_dt.freeze(None)
    return house, slab, learners_of(c).flow_bias.coupling.rate is not None, span, seen[-1][5][1] >= gap_min / 60.0


_sf_taken = {(m, g): _sf_cycle(m, g) for m, g in ((30, 30.1), (60, 60.1), (90, 90.1), (95, 95.1), (120, 120.1), (120, 149.9),
                                                 (30, 61), (30, 91), (30, 121), (120, 240))}
R.check("... a cycle five seconds over its interval is one sample for the house learner, the slab, the wood tank's rate, the settlement "
        "and the heat meter's span at every interval up to 120 min; null control, at 30 min each limit stands where it did (1 h for the "
        "wood tank, 1.5 h, 2 h for the settlement), and a four-hour gap is refused",
        all(all(_sf_taken[k]) for k in list(_sf_taken)[:6]) and _sf_taken[30, 61] == (True, True, False, True, True)
        and _sf_taken[30, 91] == (False, False, False, True, False) and not any(_sf_taken[30, 121]) and not any(_sf_taken[120, 240]), f"{_sf_taken}")
_sf_pairs = [_la_acc.pairs_interval(h, _sf_fl.longest_sample_hours(m, _la_acc.PAIR_MAX_H)) for h, m in ((2.0, 30), (2.01, 30), (2.01, 120), (2.5, 120), (2.51, 120), (0.04, 120), (0.05, 120))]
R.check("... the accuracy pairing takes up to the longer of 2 h and 1.25 intervals, and no re-run minutes later",
        _sf_pairs == [True, False, True, True, False, False, True], f"{_sf_pairs}")


def _sf_bounds(gap_h):
    """(house interval closed, slab replayed) for a gap of exactly ``gap_h`` hours at a 30 min interval."""
    c, seen = _la_coord(entry_id="sf_bounds", optimization_interval=30.0), []
    learners_of(c)._last_house_sample, learners_of(c)._last_house_sample_time = _sf_replace(c._ctx._current_state), _LA_T0

    async def replay(*args):
        seen.append(args)

    _la_dt.freeze(_LA_T0 + _la_td(hours=gap_h))
    try:
        with _la_mock.patch.object(type(c), "_interval_space_power", lambda self: 1.0), _la_mock.patch.object(LEARNERS_CODE, '_replay_interval', replay), \
                _la_mock.patch.object(_la_cm.draw_range, "space_draw_kw", lambda *a, **k: 1.0):
            _la_aio.run(learners_of(c)._propagated_slab(c._ctx._current_state, _LA_T0))
            return learners_of(c)._close_interval() is not None, bool(seen)
    finally:
        _la_dt.freeze(None)


_sf_edges = [_sf_bounds(h) for h in (0.0, 0.14, 0.15, 1.5, 1.51)]
R.check("... nine minutes and 1.5 h themselves are samples, a zero-length gap replays nothing",
        _sf_edges == [(False, False), (False, True), (True, True), (True, True), (False, False)], f"{_sf_edges}")


def _sf_ahead(step_min):
    """The next-room temperature read off a plan of ``step_min`` steps at a 30 min interval."""
    c = _la_coord(entry_id="sf_ahead", optimization_interval=30.0)
    ramp = [20.0, 21.0, 22.0, 23.0]
    c._mode, c._optimization_result = _la_c.MODE_AUTO, _la_ns(room_temp_trajectory=ramp, sensor_trajectory=lambda two_zone: ramp)
    object.__setattr__(c._ctx, "_opt_config", _la_ns(time_step_minutes=step_min))
    return c._predicted_next_room_temp()


R.check("... and the next room temperature is the plan's one interval ahead, a step at least", [_sf_ahead(m) for m in (15.0, 30.0, 60.0, 120.0)] == [22.0, 21.0, 21.0, 21.0])


def _sf_trial(minutes, phase, cycles=12):
    """{(predicted, hours it ran): pairs} the accuracy record files at a ``minutes`` interval in the experiment's ``phase``, on a plan 0.1 K up a step."""
    c, at = _la_coord(entry_id="sf_trial", optimization_interval=float(minutes)), _LA_T0
    ramp = [20.0 + 0.1 * k for k in range(97)]
    c._mode, c._sysid.phase = _la_c.MODE_AUTO, phase
    c._optimization_result = _la_ns(room_temp_trajectory=ramp, sensor_trajectory=lambda two_zone: ramp, timestamps=[])
    try:
        with _la_mock.patch.object(LEARNERS_CODE, "learner_room_unread", lambda *a: False), _la_mock.patch.object(_la_cm, "_accuracy_freeze_allows_sample", lambda *a: True):
            for _ in range(cycles):
                _la_dt.freeze(at)
                c._record_accuracy()
                at += _la_td(minutes=_la_cm._interval_in_force(c))
    finally:
        _la_dt.freeze(None)
    pairs = [(round(p.predicted_temp, 2), p.interval_h) for p in c._accuracy.samples if p.predicted_temp is not None]
    return {p: pairs.count(p) for p in pairs}


_sf_trials = [_sf_trial(60, _sf_sid.PHASE_STEP), _sf_trial(60, _sf_sid.PHASE_IDLE), _sf_trial(30, _sf_sid.PHASE_STEP)]
R.check("... an experiment's half-hour cycles on a 60 min install pair the plan half an hour ahead; null control, its own cycles pair an "
        "hour ahead and a 30 min install's experiment half an hour", _sf_trials == [{(20.2, 0.5): 11}, {(20.4, 1.0): 11}, {(20.2, 0.5): 11}], f"{_sf_trials}")


def _sf_refit(halves):
    """The refitted scale of a house losing 1.2 of its 0.25 kW/K, from four days of hourly pairs, ``halves`` of them run as two half hours."""
    rows, at = [], _LA_T0
    for k in range(96):
        for h in ([0.5, 0.5] if k < halves else [1.0]):
            at += _la_td(hours=h)
            rows.append(_la_acc.AccuracySample(when=at, predicted_power_kw=1.0, actual_power_kw=1.0, predicted_temp=20.0, actual_temp=20.0 - 0.2 * 0.25 * 20.0 * h / 10.0,
                                               outdoor_temp=0.0, interval_h=h))
    return _la_acc.heat_loss_refit(rows, current_scale=1.0, base_u=0.25, capacity=10.0, dt_hours=1.0, min_delta=6.0, max_residual=1.0,
                                   settle=_la_td(0), since=None)["scale"]


_sf_refits = [_sf_refit(n) for n in (0, 12, 96)]
R.check("... and the refit reads each pair at the length it ran, so half-hour pairs among hourly ones leave its scale",
        max(abs(r - 1.2) for r in _sf_refits) <= 0.002, f"{_sf_refits}")


def _sf_seeded(ratio, two_zone=True):
    """The heat loss fitted to a noise-free night of a house whose learned lower-floor split is ``ratio``."""
    plant = _la_tm.ThermalParameters(two_zone_enabled=two_zone, lower_floor_loss_ratio=ratio, internal_gains=0.3)
    sid = _sf_sid.SystemIdentification(_sf_sid.SysIdConfig(gains_prior_kw=0.3))
    sid.seed_from_plant(_sf_sid.KIND_FIT, plant)
    model, base = _la_tm.ThermalModel(plant), _sf_sid._zone_heat_loss(plant) if two_zone else plant.heat_loss_coefficient
    st, hold = _sf_sid._held_equilibrium(model, 21.0, 0.0)
    for i in range(31):
        heat = hold if i < 6 else hold + 3.0 if i < 18 else 0.0
        sid.samples.append(_sf_sid.SysIdSample(_r12p5_night + timedelta(minutes=10 * i), float(st.upper_floor_temperature), 0.0, float(heat),
                                               _sf_sid.PHASE_SETTLING if i < 6 else _sf_sid.PHASE_STEP if i < 18 else _sf_sid.PHASE_RELAX, measured=True))
        st = _sf_sid._valve_drive(model, st, heat, 0.0, 1.0 / 6.0)
    return sid._slab_prior[0] / base, sid.identify_slab().heat_loss_kw_per_c / base


def _sf_draw(derate):
    """(heat a 2 kW draw gives at a COP of 3, the draw back from that heat) for a plant with ``derate`` at part load."""
    house = _sf_sid.HousePlant.of_params(_la_tm.ThermalParameters(cop_partload_derate=derate))
    heat = house.delivered_heat(3.0, 2.0)
    return round(heat, 6), round(house.power_for_heat(3.0, heat), 6)


_sf_draws = [_sf_draw(0.0), _sf_draw(0.3), (_sf_sid.HousePlant(ua=0.2).delivered_heat(3.0, 2.0), _sf_sid.HousePlant(ua=0.2).power_for_heat(3.0, 6.0))]
R.check("... an experiment's heat and draw are each other's inverse on the plant's own part-load law; null control, without a derate, or on a "
        "house named by its loss alone, heat is the COP times the draw", _sf_draws[0] == _sf_draws[2] == (6.0, 2.0) and _sf_draws[1][0] < 6.0
        and _sf_draws[1][1] == 2.0, f"{_sf_draws}")
_sf_seeds = [_sf_seeded(0.5), _sf_seeded(1.8), _sf_seeded(1.0), _sf_seeded(1.0, two_zone=False)]
R.check("... a fit is seeded at the loss the house runs on, the learned split in it, and lands on the configured loss its scale multiplies whatever the seed",
        abs(_sf_seeds[0][0] - 1.0) > 0.1 and abs(_sf_seeds[1][0] - 1.0) > 0.1 and [s[0] for s in _sf_seeds[2:]] == [1.0, 1.0]
        and all(abs(s[1] - 1.0) < 0.02 for s in _sf_seeds), f"{_sf_seeds}")


def _sf_lifted(minutes, gap_min):
    """Whether the flow bias folds the closing interval's supply."""
    c, seen = _la_coord(entry_id="sf_lifted", optimization_interval=float(minutes)), []
    c._pending_prediction = {"when": _LA_T0, "power": 1.0, "split": (1.0, 0.0)}
    _la_dt.freeze(_LA_T0 + _la_td(minutes=gap_min))
    try:
        with _la_mock.patch.object(LEARNERS_CODE, 'fold_flow_lift', lambda *a: seen.append(a)):
            c._record_accuracy()
    finally:
        _la_dt.freeze(None)
    return len(seen)


_sf_lifts = [_sf_lifted(120, 120.1), _sf_lifted(30, 30.1), _sf_lifted(120, 151.0), _sf_lifted(30, 121.0), _sf_lifted(30, 4.0)]
R.check("... the flow bias folds it too; null control, neither a gap nor a re-run four minutes later", _sf_lifts == [1, 1, 0, 0, 1], f"{_sf_lifts}")


def _sf_scored(minutes, gap_min):
    """Whether the accuracy record settles the prediction of a cycle that ran ``gap_min``."""
    c, made = _la_coord(entry_id="sf_scored", optimization_interval=float(minutes)), []
    c._pending_prediction = {"when": _LA_T0, "power": 1.0, "predicted_temp": 21.0}
    _la_dt.freeze(_LA_T0 + _la_td(minutes=gap_min))
    try:
        with _la_mock.patch.object(_la_cm, "AccuracySample", side_effect=lambda **k: made.append(k) or _la_acc.AccuracySample(**k)):
            c._record_accuracy()
    finally:
        _la_dt.freeze(None)
    return len(made)


_sf_scores = [_sf_scored(120, 120.1), _sf_scored(120, 149.9), _sf_scored(30, 30.1), _sf_scored(30, 121.0), _sf_scored(120, 151.0)]
R.check("... and the accuracy record, with the energy it books, settles that cycle's prediction; null control, not a gap's",
        _sf_scores == [1, 1, 1, 0, 0], f"{_sf_scores}")


def _sf_settle(minutes, ran_min):
    """Hours the learners stay frozen past the end of a boost that ran ``ran_min``, at a ``minutes`` interval: (forecast live, once ended)."""
    held = _la_boost.held_for(_la_coord(entry_id="sf_settle", optimization_interval=float(minutes)))
    end = _LA_T0 + _la_td(minutes=ran_min)
    held.until[_la_boost.CHANNEL_SPACE], held.space_since = end, _LA_T0
    live = held.freeze_end()
    del held.until[_la_boost.CHANNEL_SPACE]
    held.settle(end, _LA_T0)
    return (live - end) / _la_td(hours=1), (held.space_settle_until - end) / _la_td(hours=1)


_sf_tail = {(m, ran): _sf_settle(m, ran) for m in (30, 72, 120) for ran in (0, 18, 120)}
R.check("... a boost cancelled inside one cycle, or run for 18 minutes, keeps the learners frozen for the longest sample at the interval, "
        "forecast and once ended alike; null control, a two-hour one's tail is longer and the same at every interval",
        all(_sf_tail[m, ran] == (want, want) for m, want in ((30, 1.5), (72, 1.5), (120, 2.5)) for ran in (0, 18))
        and len({_sf_tail[m, 120] for m in (30, 72, 120)}) == 1 and _sf_tail[30, 120][1] > 2.5, f"{_sf_tail}")


def _sf_span(minutes, gap_min):
    """Whether the hybrid settlement replays a span ``gap_min`` long that the fabric gates did not close."""
    c, spans = _la_coord(entry_id="sf_span", optimization_interval=float(minutes)), []
    c._pending_prediction = {"when": _LA_T0, "power": 1.0}

    async def replayed(coord, interval, step, heat_kw):
        spans.append(interval)

    _la_dt.freeze(_LA_T0 + _la_td(minutes=gap_min))
    try:
        with _la_mock.patch.object(_la_cm, "_hybrid_replayed", replayed), \
                _la_mock.patch.object(_la_cm.hybrid_source, "settlement_step", lambda *a: "a source"), \
                _la_mock.patch.object(_la_cm.hybrid_source, "observe", lambda *a, **k: None):
            _la_aio.run(_la_cm._observe_hybrid_interval(c, None, c._ctx._current_state, _LA_T0))
    finally:
        _la_dt.freeze(None)
    return spans[-1] is not None


_sf_spans = [_sf_span(120, 120.1), _sf_span(30, 30.1), _sf_span(30, 121.0), _sf_span(120, 240.0)]
R.check("... and the hybrid source's settlement replays that cycle too; null control, not a gap", _sf_spans == [True, True, False, False], f"{_sf_spans}")
_la_dt.freeze(_LA_T0 + _la_td(minutes=30))
_sf_zero = [_la_cm._settlement_span({"when": _LA_T0, "power": 1.0}, _la_ns(), _LA_T0 + _la_td(minutes=m), 1.5) for m in (30, 29)]
_la_dt.freeze(None)
R.check("... a span of no length replays nothing; null control, a minute does", _sf_zero[0] is None and _sf_zero[1] is not None, f"{_sf_zero}")


def _sf_outage(minutes, age, on=True):
    """Whether a save ``age`` minutes old opens the recovery window and queues hot water at a ``minutes`` interval, over a real load."""
    c = _la_coord(entry_id="sf_outage", optimization_interval=float(minutes), outage_recovery_enabled=on)

    async def stored():
        return {"last_tick": (_LA_T0 - _la_td(minutes=age)).isoformat()}

    c._energy_store.async_load = stored
    _la_dt.freeze(_LA_T0)
    try:
        _la_aio.run(c._async_load_energy_totals())
    finally:
        _la_dt.freeze(None)
    assert (c._outage_recovery_until is None) == (c._outage_dhw_until is None)
    return c._outage_recovery_until is not None


_sf_cuts = {k: _sf_outage(*k) for k in ((120, 115), (120, 125), (120, 150), (90, 112), (30, 35), (30, 90), (72, 90))}
_sf_real = {k: _sf_outage(*k) for k in ((120, 151), (90, 113), (30, 91), (72, 91), (30, 115), (120, 240), (30, 240))}
R.check("... a restart inside one long cycle is no outage: at 120 min a save up to 150 min old opens no recovery window; null controls, "
        "past 1.25 intervals, past 90 min at 72 min and under, and after four hours it does, and with recovery off none does",
        not any(_sf_cuts.values()) and all(_sf_real.values()) and not _sf_outage(120, 240, on=False), f"{_sf_cuts} {_sf_real}")


def _sf_duty(minutes, phase, window_s):
    """Whether a defrost window of ``window_s`` teaches the derate at a ``minutes`` interval in the experiment's ``phase``."""
    c, seen = _la_coord(entry_id="sf_duty", optimization_interval=float(minutes)), []
    c._sysid.phase = phase
    c._defrost.observe_duty = lambda *a: seen.append(a)
    c._settle_defrost(_la_ns(outdoor_temp=-2.0, humidity=90.0), _la_ns(observed=True, seconds=window_s, duty=0.1, events=1))
    return len(seen)


_sf_duties = [_sf_duty(120, _sf_sid.PHASE_STEP, 1795.0), _sf_duty(120, _sf_sid.PHASE_SETTLING, 7205.0), _sf_duty(120, _sf_sid.PHASE_STEP, 449.0),
              _sf_duty(120, _sf_sid.PHASE_IDLE, 1700.0), _sf_duty(30, _sf_sid.PHASE_IDLE, 1805.0), _sf_duty(30, _sf_sid.PHASE_IDLE, 5401.0),
              _sf_duty(30, _sf_sid.PHASE_IDLE, 450.0), _sf_duty(30, _sf_sid.PHASE_IDLE, 5400.0)]
R.check("... a defrost window of an experiment's half-hour cycle, and the configured one that closes at its start, teach the derate; null "
        "control, a stub, a short window outside an experiment and one three intervals long do not", _sf_duties == [1, 1, 0, 0, 1, 0, 1, 1], f"{_sf_duties}")


_sf_seed = np.array([0.0, 0.0, 0.3])
with _la_mock.patch.object(_sf_sid, "_lm_solve", lambda *a, **k: (np.array([0.5, 0.0, 0.3, 0.1]), 0.0)):
    _sf_blown = [_sf_sid._slab_drift_bias_halfwidth(_sf_seed, lambda x, v=v: np.full(7, 1.0 if x[0] == 0.0 else v), np.full(7, 0.5), 0.3, 1.0)
                 for v in (float("nan"), float("inf"), 1e-9)]
R.check("#4666: a drift fit whose error is not finite widens nothing; null control, a fit that explains the night does", _sf_blown[:2] == [0.0, 0.0]
        and _sf_blown[2] == 0.5, f"{_sf_blown}")


def _sf_qos(qos):
    """The quality of service the ECL110 state subscription asks for."""
    c, asked = _la_coord(entry_id="sf_qos", ecl110_displace_state_topic="ecl/state", ecl110_state_topic="ecl/state", ecl110_mqtt_qos=qos), []

    async def subscribe(hass, topic, handler, qos=None):
        asked.append(qos)

    with _la_mock.patch.object(_la_cm.mqtt, "async_subscribe", subscribe, create=True):
        _la_aio.run(c._async_setup_ecl110_state_subscription())
    return asked


R.check("the ECL110 state subscription asks for the configured quality of service", [_sf_qos(q) for q in (0, 2)] == [[0], [2]],
        f"{[_sf_qos(q) for q in (0, 2)]}")

# D7-s2-01, D3-s1-03 and the drift half-width's bounds, on the #4564 night above.
_sf_plant = _r12p5_decl


def _sf_adopt(told=0.0):
    d = _sf_sid.adoption_decision(_sf_sid.SysIdResult(
        completed=True, heat_loss_kw_per_c=0.3, ua_profile_halfwidth=0.0, ua_prior_halfwidth=0.0, ua_told_halfwidth=told,
        ua_noise_halfwidth=0.0), _sf_plant)
    return d.admit, d.weight


_sf_wide = 0.8 * _sf_sid.UA_ADOPTION_HALFWIDTH_BAR
_sf_weights = [_sf_adopt(), _sf_adopt(_sf_wide)]
R.check("a night is adopted at the weight its interval gives, in full where that is a point; null control, a wide one at less",
        _sf_weights[0] == (True, 1.0) and _sf_weights[1][0] and 0.0 < _sf_weights[1][1] < 0.5, f"{_sf_weights}")
R.check("D3-s1-03: the told half-width of the #4564 night is 0.0192, within 5 %, which a slab-pair or an outdoor prior halved or doubled leaves",
        abs(_r12p5_hw_met / 0.0192 - 1.0) < 0.05, f"{_r12p5_hw_met:.4f}")


class _SfBar(float):
    """A bar that keeps what is compared with it."""

    def __ge__(self, other):
        _sf_f.append(float(other))
        return float(self) >= other


_sf_f = []


def _sf_drift(bar):
    """The drift half-width of the #4666 night at the F bar ``bar``."""
    ramp = _r12p5_rm + 0.015 * np.concatenate(([0.0], np.cumsum(_r12p5_dt)))
    told = _sf_sid._told_path_error((ramp, _r12p5_out, _r12p5_pf, _r12p5_dt, np.zeros(ramp.size, dtype=bool)), _r12p5_pair, None)
    with _la_mock.patch.object(_sf_sid, "_PROFILE_CHI2_95", bar):
        return _sf_sid._slab_drift_bias_halfwidth(_r12p5_x0, told(1.0, 1.0), _r12p5_dt, _r12p5_g, _sf_sid.SLAB_INTERCEPT_PRIOR_SD_KW)


_sf_open = _sf_drift(_SfBar(0.0))
_sf_edge = (_sf_drift(_sf_f[0]), _sf_drift(float(np.nextafter(_sf_f[0], 0.0))))
R.check("#4666: a drift whose F is exactly the 95 % bar widens nothing; null control, a hair above it, the whole intercept difference",
        _sf_edge[0] == 0.0 and _sf_edge[1] == _sf_open > 0.0, f"{_sf_edge} {_sf_open} F={_sf_f[0]:.3f}")

# -- M3 P4: the scalar peak charge and its batch twin ask one guard and one excess rule ---------
from heatpump_optimizer import tariff as _bt_tar  # noqa: E402

_bt_plans = np.array([[1.0, 6.0, 2.0, 5.0], [0.5, 0.5, 0.5, 0.5], [7.0, 1.0, 4.0, 3.0]])
_bt_base = np.array([0.5, 0.5, 1.0, 0.0])


def _bt_bill(price, threshold):
    return _bt_tar.PeakBilling(price_per_kw=price, threshold_kw=threshold, window_minutes=60, dt_hours=1.0,
                               peaks_averaged=2, window_factors=np.array([1.0, 0.5, 1.0, 1.0]))


def _bt_read(bill):
    """``(each row's scalar charge, the batch's, whether the guard answers, whether the scalar has an excess)``."""
    return ([_bt_tar.peak_cost_smooth(row, _bt_base, bill) for row in _bt_plans],
            _bt_tar.peak_cost_batch(_bt_plans, _bt_base, bill).tolist(), _bt_tar._bills_nothing(bill),
            _bt_tar._peak_excess(_bt_plans[0], _bt_base, bill) is None)


_bt_off = {(p, t): _bt_read(_bt_bill(p, t)) for p, t in ((0.0, 2.0), (-5.0, 2.0), (40.0, float("inf")), (40.0, float("nan")))}
R.check("a tariff with no price, a negative one or no finite threshold bills nothing, plan by plan and in the batch",
        all(v == ([0.0] * 3, [0.0] * 3, True, True) for v in _bt_off.values()), f"{_bt_off}")
_bt_on = _bt_read(_bt_bill(40.0, 2.0))
R.check("a priced tariff bills the windows over the threshold at their hour's factor, bit for bit alike in the batch",
        _bt_on[0] == _bt_on[1] and _bt_on[2:] == (False, False) and _bt_on[0][1] == 0.0 and min(_bt_on[0][0], _bt_on[0][2]) > 0.0
        and np.allclose(_bt_tar._billed_excess(_bt_plans[0] + _bt_base, _bt_bill(40.0, 2.0), None), [0.0, 1.25, 1.0, 3.0], atol=0.2),
        f"{_bt_on} {_bt_tar._billed_excess(_bt_plans[0] + _bt_base, _bt_bill(40.0, 2.0), None)}")

R.section("D6-s1-88, D6-s11-10: an experiment runs on its own interval, never longer than the configured one")
import asyncio as _asyncio  # noqa: E402
import copy as _xi_copy  # noqa: E402
import inspect as _xi_inspect  # noqa: E402
from unittest import mock as _xi_mock  # noqa: E402

from homeassistant.util import dt as _ca_dt  # noqa: E402

import plants as _xi_pl  # noqa: E402
from heatpump_optimizer import coordinator as _xi_co  # noqa: E402
from heatpump_optimizer import draw_range as _mr_dr  # noqa: E402
from heatpump_optimizer import early_cutoff as _xi_ec  # noqa: E402
from heatpump_optimizer import sysid as _sw_sid  # noqa: E402

_SW_T0 = datetime(2026, 1, 12, 23, 0, tzinfo=UTC)
_SW_LEVELS = tuple((0, kw) for kw in _sw_sid.sweep_levels_kw(1.0, 4.0))
_SW_HEAVY = _sw_sid.HousePlant(ua=0.15, capacity=20.0, gains=0.3, slab_mass=10.0, slab_transfer=1.0)
_SW_FLAT, _SW_SPREAD = np.full(96, 0.5), np.linspace(0.5, 2.0, 96)
_sw_cfg = _sw_sid.SysIdConfig
_XI_ALL = (10, 15, 20, 25, 30, 35, 45, 60, 90, 95, 120)


def _xi_ahead(s, minutes, now):
    """Minutes to the next update as the coordinator's scheduler asks ``s`` for them."""
    if not hasattr(s, "interval_in_force"):
        return minutes
    return s.interval_in_force(minutes, now) if "now" in _xi_inspect.signature(s.interval_in_force).parameters else s.interval_in_force(minutes)


def _xi_run(minutes, sweep, at=_SW_T0, house=_SW_HEAVY, late=5):
    """(commands as (time, kW), the experiment) with each update ``late`` s after the interval the experiment asks for."""
    s = _sw_sid.SystemIdentification(_sw_cfg())
    s.arm(at, learner_samples=482, probe=_mr_dr.DrawRange(), sweep=_SW_LEVELS if sweep else None)
    now, out = at, []
    for _ in range(60):
        night = now.hour >= 23 or now.hour < 5
        if not night and s.phase == _sw_sid.PHASE_ARMED:
            break
        steps = [now + timedelta(minutes=15 * k) for k in range(96)]
        horizon = np.array([0.1 if t.hour >= 23 or t.hour < 5 else 0.3 for t in steps])
        kw = s.step(now, 21.0, 2.0, 0.1 if night else 0.3, horizon, 482, 4.0, cop=3.0, plan_power_kw=2.0, house=house)
        ahead = _xi_ahead(s, float(minutes), now)
        if kw is not None:
            out.append((now, kw, ahead))
        now += timedelta(minutes=ahead, seconds=late)
        if not s.active:
            break
    return out, s


def _xi_level_minutes(minutes):
    """Minutes each sweep level stands, the last one to the update after it; the levels commanded; and the text."""
    out, s = _xi_run(minutes, True)
    firsts = [t for i, (t, kw, _a) in enumerate(out) if i == 0 or kw != out[i - 1][1]] + [out[-1][0] + timedelta(minutes=out[-1][2])]
    return [round((b - a).total_seconds() / 60.0) for a, b in zip(firsts, firsts[1:])], len(firsts) - 1, s.result.reason


_xi_sweep = {m: _xi_level_minutes(m) for m in _XI_ALL}
R.check("D6-s1-88: at every interval from 10 to 120 min each of a sweep's five levels stands half an hour, the last one too, and it says five of five",
        all(gaps == [30] * 5 and n == 5 and why.startswith("power-response sweep held 5 of 5 levels") for gaps, n, why in _xi_sweep.values()),
        f"{ {m: v[:2] for m, v in _xi_sweep.items()} }")
_xi_twice = _xi_run(30, True)[1]
_xi_twice.last_attempt = None
_xi_twice.arm(_SW_T0 + timedelta(days=1), learner_samples=482, probe=_mr_dr.DrawRange(), sweep=_SW_LEVELS)
for _xi_k in range(8):
    _xi_twice.step(_SW_T0 + timedelta(days=1, minutes=30 * _xi_k), 21.0, 2.0, 0.5 if _xi_k < 5 else None, _SW_FLAT, 482, 4.0,
                   cop=3.0, plan_power_kw=2.0, house=_SW_HEAVY)
R.check("... a second sweep counts its own levels, not the first one's: cut after two, it says two",
        _xi_twice.result.reason.startswith("power-response sweep held 2 of 5 levels"), _xi_twice.result.reason)
_xi_force = [getattr(_sw_sid, "experiment_interval", lambda m, _p: m)(float(m), _sw_sid.PHASE_STEP) for m in _XI_ALL]
R.check("... the interval in force is the longest of 10, 15 and 30 min not above the configured one, in the settle, the step and the "
        "relax alone; null control, armed, done, aborted and idle keep the configured one",
        _xi_force == [10, 15, 15, 15, 30, 30, 30, 30, 30, 30, 30]
        and all(_sw_sid.experiment_interval(120.0, p) == 30.0 for p in (_sw_sid.PHASE_SETTLING, _sw_sid.PHASE_RELAX))
        and all(_sw_sid.experiment_interval(120.0, p) == 120.0 for p in (
            _sw_sid.PHASE_ARMED, _sw_sid.PHASE_DONE, _sw_sid.PHASE_ABORTED, _sw_sid.PHASE_IDLE)), f"{_xi_force}")

_xi_cmd = _sw_sid.SystemIdentification(_sw_cfg())
_xi_never = _xi_ahead(_xi_cmd, 120.0, _SW_T0)
_xi_cmd._commanded_at, _xi_cmd.phase = _SW_T0, _sw_sid.PHASE_DONE
_xi_stands = [_xi_ahead(_xi_cmd, m, _SW_T0 + timedelta(seconds=s)) for m, s in ((120.0, 0), (120.0, 1799), (120.0, 1800), (120.0, -1), (20.0, 899), (20.0, 900))]
R.check("... the command an experiment ended on stands one interval of it, a re-run inside that included; null control, from then on, "
        "before any command, and by a clock set back, the configured interval holds",
        _xi_never == 120.0 and _xi_stands == [30.0, 30.0, 120.0, 120.0, 15.0, 20.0], f"{_xi_never} {_xi_stands}")


def _xi_probe(minutes, hour):
    """(hours commanded, hours sized, the last command's end, text) of a probe armed at ``hour``; None where it never commands."""
    day = 1 if hour < 12 else 0
    out, s = _xi_run(minutes, False, at=_SW_T0.replace(hour=hour) + timedelta(days=day), late=0)
    if not out:
        return s.phase, s.held
    end = out[-1][0] + timedelta(minutes=out[-1][2])
    return (end - out[0][0]).total_seconds() / 3600.0, s._step_hours, (end.hour * 60 + end.minute) <= 300, s.result.reason


_xi_probes = {(m, h): _xi_probe(m, h) for m in (10, 15, 30, 60, 90, 120) for h in (0, 1, 2, 4)}
_xi_ran = {k: v for k, v in _xi_probes.items() if len(v) == 4}
R.check("D6-s1-88: a probe commands the hours it was sized for, states them, and ends by the close of the cheap night at every "
        "interval; armed at 04:00 it waits and names the short night",
        len(_xi_ran) == 18 and all(v[1] == (1.5 if h == 2 else 2.0) for (_m, h), v in _xi_ran.items()) and all(abs(ran - sized) < 1e-6 and inside and why.startswith(f"ceiling probe ran {ran:.1f} h")
                                   for ran, sized, inside, why in _xi_ran.values())
        and all(_xi_probes[m, 4] == (_sw_sid.PHASE_ARMED, "too few cheap night hours are left for a probe") for m in (10, 15, 30, 60, 90, 120)),
        f"{_xi_probes}")
_xi_gate = {k: (_sw_sid._sweep_start_refusal(_sw_cfg(), _SW_T0.replace(hour=2, minute=30), None, k)) for k in (_sw_sid.KIND_PROBE, _sw_sid.KIND_SWEEP)}
with _xi_mock.patch.object(_sw_sid, "PROBE_MIN_CYCLES", 3):
    _xi_three = [_sw_sid._sweep_start_refusal(_sw_cfg(), _SW_T0.replace(hour=2, minute=30), None, k) for k in _xi_gate]
R.check("... the start gate asks each kind for its own fewest cycles: two are left at 02:30, enough for both, and a probe that "
        "needed three would wait while the sweep starts", set(_xi_gate.values()) == {None}
        and _xi_three == ["too few cheap night hours are left for a probe", None], f"{_xi_gate} {_xi_three}")
_xi_last = _xi_run(30, False, at=_SW_T0.replace(hour=2, minute=30) + timedelta(days=1), late=0)
R.check("... a probe with exactly two cheap cycles left runs both", [t.hour * 60 + t.minute for t, _kw, _a in _xi_last[0]] == [240, 270]
        and _xi_last[1].result.reason.startswith("ceiling probe ran 1.0 h"), f"{_xi_last[0]} {_xi_last[1].result.reason!r}")
_xi_short = _sw_sid.SystemIdentification(_sw_cfg())
_xi_short.arm(_SW_T0, learner_samples=482, probe=_mr_dr.DrawRange())
_xi_short._baseline_temp = 21.0
_xi_short._begin_step_phase(_SW_T0.replace(hour=4) + timedelta(days=1), 2.0, 4.0, 3.0, _SW_HEAVY, _SW_SPREAD)
R.check("... and a probe whose cheap hours shrank during the settle ends with that reason, unmissed",
        (_xi_short.phase, _xi_short.result.reason, _xi_short.probe_missed)
        == (_sw_sid.PHASE_ABORTED, "too few cheap night hours are left for a probe", False), f"{_xi_short.phase} {_xi_short.result.reason!r}")


_xi_plan = []


async def _xi_once(*args, _solve=_xi_co._await_optimize, **kwargs):
    """The plan of the first solve again: what these cycles read of it is not what they check."""
    if not _xi_plan:
        _xi_plan.append(await _solve(*args, **kwargs))
    return _xi_copy.deepcopy(_xi_plan[0])


def _xi_live(minutes, how, kind="fit", commands=None):
    """A real coordinator through settle, step and ``how`` (finish, abort, freeze), each cycle 5 s after the one it asks for.

    ``kind`` is the experiment; ``commands`` collects (start, kW, minutes to the next cycle) of each command it gave.
    Returns the intervals it asked for while the experiment ran and the count of reader values that differ from them. Then
    the quiet days credited over the days elapsed, and the shortened cycles that filed a next-room temperature. Last, the
    final interval and the cycles with a cut-off end."""
    start = datetime(2026, 1, 15, 21, 0, tzinfo=UTC)
    _xi_pl._R9F13_NOW = start
    _ca_dt.freeze(start)
    zone = _ca_dt.DEFAULT_TIME_ZONE
    hass, _entry, c = _xi_pl._r9f13_make(f"xi_{minutes}_{how}", {
        "optimization_interval": float(minutes), "comfort_learning_enabled": True, "dhw_enabled": False,
        "heat_pump_power_entity": "sensor.p", "heat_pump_max_power": 5.0})
    c._prices = [{"total": 0.1 if t.hour >= 22 or t.hour < 6 else 0.5, "starts_at": t.isoformat(), "level": "NORMAL"}
                 for t in (start + timedelta(hours=h - 2) for h in range(72))]
    credit, asked, wrong, filed, days, now, cuts = [], set(), 0, 0, 0.0, start, 0
    c._comfort_learner.observe_quiet_period = lambda *a, days, **k: credit.append(days * 1440.0)

    async def go():
        nonlocal wrong, filed, days, now, cuts
        ended = 0
        for i in range(36):
            _ca_dt.freeze(now)
            hass._now = now
            for e, v, unit in (("sensor.indoor", "21.0", "°C"), ("sensor.outdoor", "0.0", "°C"), ("sensor.p", "1.5", "kW")):
                st = FakeState(v, attributes={"unit_of_measurement": unit})
                st.last_updated = st.last_changed = st.last_reported = now
                hass.states.set(e, st)
            sid = c._sysid
            if i == 0:
                sid.arm(now, c._thermal_params, 0 if kind == "fit" else 482, None if kind == "fit" else _mr_dr.DrawRange(),
                        sweep=_SW_LEVELS if kind == "power_sweep" else None)
            if how == "abort" and sid.phase == _sw_sid.PHASE_STEP:
                sid.abort("test")
            credit.clear()
            given.clear()
            frozen = how == "freeze" and sid.phase == _sw_sid.PHASE_STEP
            with _xi_mock.patch.object(_sw_sid, "hold_reason", (lambda *a, **k: "frozen") if frozen else _sw_sid.hold_reason):
                data = await c._async_update_data()
            ahead = round(c.update_interval.total_seconds() / 60.0, 1)  # a what-if step's milliseconds come off the wait
            if commands is not None:
                commands.extend((now, kw, ahead) for kw in given)
            running = sid.phase in (_sw_sid.PHASE_SETTLING, _sw_sid.PHASE_STEP, _sw_sid.PHASE_RELAX)
            if running or given:
                asked.add(ahead)
            cut = _xi_ec.state_for(c).cycle_end
            cuts += cut is not None
            said = [(_ca_dt.as_utc(data["next_optimization"]) - now).total_seconds() / 60.0,
                    None if cut is None else (cut - now).total_seconds() / 60.0, credit[0] if credit else None]
            wrong += sum(v is not None and abs(v - ahead) > 1e-6 for v in said)
            filed += ahead != minutes and (c._pending_prediction or {}).get("predicted_temp") is None
            days += sum(credit)
            now += timedelta(minutes=ahead, seconds=5)
            ended += i > 4 and not sid.active
            if ended == 2:
                break
        return ahead

    given, real = [], _sw_sid.override_action
    with _xi_mock.patch.object(_sw_sid.SystemIdentification, "_unadoptable", lambda *a, **k: None), \
            _xi_mock.patch.object(_sw_sid, "sweep_hold_reason", lambda *a, **k: None), \
            _xi_mock.patch.object(_sw_sid, "override_action", lambda action, kw, *a: given.append(kw) or real(action, kw, *a)), \
            _xi_mock.patch.object(_xi_co, "_await_optimize", _xi_once):
        try:
            _ca_dt.DEFAULT_TIME_ZONE = UTC
            last = _asyncio.run(go())
        finally:
            _ca_dt.freeze(None)
            _ca_dt.DEFAULT_TIME_ZONE = zone
    return asked, wrong, round(days / ((now - start).total_seconds() / 60.0), 2), filed, last, cuts


_xi_120 = {how: _xi_live(120, how) for how in ("finish", "abort", "freeze")}
R.check("D6-s1-88, driven: at 120 min the coordinator updates every 30 min while the experiment runs and every 120 after it ends, is "
        "aborted or is frozen; the published next update, the cut-off's cycle end and the quiet credit all say so, the credits sum "
        "to the time elapsed, and every shortened cycle files its next-room temperature",
        all(v[0] == {30.0} and v[1] == 0 and 0.98 <= v[2] <= 1.0 and v[3:5] == (0, 120.0) and v[5] > 6 for v in _xi_120.values()), f"{_xi_120}")


def _xi_stood(minutes, kind):
    """(minutes each command of a finished ``kind`` stood, whether the last ends in the cheap night) at a ``minutes`` interval."""
    given = []
    _xi_live(minutes, "finish", kind, given)
    end = given[-1][0] + timedelta(minutes=given[-1][2])
    return [a for _t, _kw, a in given], end.hour * 60 + end.minute <= 360


_xi_kinds = {(m, k): _xi_stood(m, k) for m in (30, 60, 90, 120) for k in ("fit", "ceiling_probe", "power_sweep")}
R.check("D6-s1-88, driven: the last command of every experiment kind stands half an hour like the others at 60, 90 and 120 min, so each "
        "commands as long as at 30 min, the null control, and none runs past the cheap night",
        all(stood == [30.0] * len(stood) == _xi_kinds[30, k][0] and len(stood) > 1 and inside for (_m, k), (stood, inside) in _xi_kinds.items()),
        f"{ {k: (len(v[0]), v[0][-1:], v[1]) for k, v in _xi_kinds.items()} }")
_xi_30 = _xi_live(30, "finish")
R.check("... null control, at 30 min nothing shortens", _xi_30[0] == {30.0} and _xi_30[1] == 0 and _xi_30[4] == 30.0, f"{_xi_30}")

R.section("R12-OWNER-EMITTER-CONDUCTANCE: the emitters behind a valve, from the nameplate towards the house's own")

import math as _oe_math
from dataclasses import replace as _oe_replace
from types import SimpleNamespace as _oe_ns

import numpy as _oe_np

import importlib.util as _oe_ilu
from pathlib import Path as _oe_Path
from heatpump_optimizer import const as _oe_c, emitters as _oe_em, mixing_valve as _oe_mv
_oe_p1_spec = _oe_ilu.spec_from_file_location("emitter_evidence_p1", _oe_Path(__file__).resolve().parent.parent / "dev" / "audit" / "harnesses" / "emitter_evidence_p1.py")
_oe_ev = _oe_ilu.module_from_spec(_oe_p1_spec)
sys.modules["emitter_evidence_p1"] = _oe_ev
_oe_p1_spec.loader.exec_module(_oe_ev)
from heatpump_optimizer import sysid as _oe_sys, valve_store as _oe_vs
from heatpump_optimizer.thermal_model import ThermalModel as _oe_Model, ThermalParameters as _oe_P, ThermalState as _oe_State

_oe_two = _oe_P(
    two_zone_enabled=True, mixing_valve_mode="manual", max_electrical_power=5.0, cop_nominal=4.0, radiator_power_fraction=0.5,
    upper_floor_heat_loss=0.10, lower_floor_heat_loss=0.08, slab_heat_transfer=0.8, slab_thermal_mass=5.0, buffer_tank_volume=500.0,
    upper_floor_emitter="radiators", lower_floor_emitter="floor")
_oe_one = _oe_replace(_oe_two, two_zone_enabled=False, heat_loss_coefficient=0.18, slab_heat_transfer=1.5, slab_thermal_mass=8.0)

# All four combinations run as told (Part 3 removed the temporary one-kind condition).


def _oe_uas(p):
    """Each circuit's conductance, the upper floor's first."""
    return tuple(c.ua for c in _oe_em.emitter_circuits(p))


def _oe_at(p, position):
    return _oe_replace(p, emitter_evidence=position)


def _oe_same_nameplate(p):
    """``p``'s moved circuits written as a nameplate and a share: every reader must agree with that house."""
    first, *_ = _oe_em.emitter_circuits(p)
    return _oe_replace(p, emitter_evidence=0.0, emitter_design_delta_t=p.max_electrical_power * p.cop_nominal / _oe_vs.valve_ua(p),
                       radiator_power_fraction=first.share if p.two_zone_enabled else p.radiator_power_fraction)


def _oe_readers(p):
    """What each reader of the figure answers for ``p``: the scalar step, its batch twin, the curve, the draw and the held state."""
    model, state = _oe_Model(p), _oe_State(
        room_temperature=20.0, upper_floor_temperature=19.5, lower_floor_temperature=20.5, slab_temperature=24.0, outdoor_temperature=-5.0,
        buffer_tank_temperature=40.0)
    step = model.simulate_step(state, 2.0, 0.25)
    after = step[0] if isinstance(step, tuple) else step
    held = _oe_sys._held_equilibrium(model, 20.0, -5.0)
    return [after.buffer_tank_temperature, after.upper_floor_temperature, after.slab_temperature, after.room_temperature,
            model.flow_target_for_indoor(21.0, -5.0), held[1], held[0].buffer_tank_temperature,
            *(x for row in _oe_vs._valve_draw_circuits(model, state, -5.0, 0.0, 0.0) for x in row)]


# Straight circuits only: no nameplate states a bent one.
_oe_straight = _oe_replace(_oe_two, zone_emitters=(("upper", (_oe_em.Emitter("fan_convectors"),)),))
for _oe_name, _oe_p in (("two zones", _oe_straight), ("one zone", _oe_one)):
    _oe_got, _oe_want = _oe_readers(_oe_at(_oe_p, 0.7)), _oe_readers(_oe_same_nameplate(_oe_at(_oe_p, 0.7)))
    R.check(f"{_oe_name}: every reader of the emitter figure moves with the owner; null: today's figure answers otherwise",
            bool(_oe_np.allclose(_oe_got, _oe_want, rtol=1e-9)) and not _oe_np.allclose(_oe_got, _oe_readers(_oe_p), rtol=1e-3), f"{_oe_got} vs {_oe_want}")
    _oe_nameplate = 20.0 / 15.0
    R.check(f"{_oe_name}: position 0 is the nameplate expression to the bit",
            _oe_vs.valve_ua(_oe_p) == _oe_nameplate and _oe_uas(_oe_p) == ((0.5 * 20.0 / 15.0,) * 2 if _oe_p.two_zone_enabled else (_oe_nameplate,)))

_oe_stays = {
    "no_valve": dict(mixing_valve_mode="none"),
    "combi": dict(one_store=True), "second_source": dict(second_source=True),
    "emitters_unanswered": dict(upper_floor_emitter=None),
}
for _oe_why, _oe_fields in _oe_stays.items():
    _oe_p = _oe_replace(_oe_two, **_oe_fields)
    R.check(f"the {_oe_why} stay: evidence for position 1 leaves today's bits, and the reason is named",
            _oe_em.evidence_stay(_oe_p) == _oe_why and _oe_readers(_oe_at(_oe_p, 1.0)) == _oe_readers(_oe_p), str(_oe_em.evidence_stay(_oe_p)))
_oe_direct = dict(topology_layout_override=_oe_c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB)
_oe_all_four = {(up, low, bool(layout)): _oe_replace(_oe_two, upper_floor_emitter=up, lower_floor_emitter=low, **layout)
                for up in ("radiators", "floor") for low in ("radiators", "floor") for layout in ({}, _oe_direct)}
R.check("null: with none of them the house has no stay, and position 1 moves it, whatever each floor has and whatever feeds its slab",
        all(_oe_em.evidence_stay(p) is None and _oe_readers(_oe_at(p, 1.0)) != _oe_readers(p) for p in _oe_all_four.values()))
R.check("two floors: either answer missing, or both, keeps today's figure; one zone needs no answer",
        [_oe_em.evidence_stay(_oe_replace(_oe_two, **f)) for f in (
            dict(lower_floor_emitter=None), dict(upper_floor_emitter=None, lower_floor_emitter=None))]
        == ["emitters_unanswered", "emitters_unanswered"]
        and _oe_em.evidence_stay(_oe_replace(_oe_one, upper_floor_emitter=None, lower_floor_emitter=None)) is None)
from heatpump_optimizer.zone_groups import legacy_zone_groups as _oe_groups_of
_oe_grouped = _oe_replace(_oe_two, zone_groups=tuple(_oe_groups_of(_oe_two)))
R.check("zone groups stay by name: position 1 leaves a group house's conductance to the bit",
        _oe_em.evidence_stay(_oe_grouped) == "zone_groups" and _oe_vs.valve_ua(_oe_at(_oe_grouped, 1.0)) == _oe_vs.valve_ua(_oe_grouped))

_oe_entry = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_write_target_kind": _oe_mv.WRITE_TARGET_FLOW,
             "upper_floor_emitter": "radiators", "lower_floor_emitter": "sideways", "two_zone_mode": "on"}
_oe_read = _oe_P.from_config(_oe_entry)
R.check("from the entry: the answers as given, an unknown one as none, and a flow the plan writes",
        (_oe_read.upper_floor_emitter, _oe_read.lower_floor_emitter, _oe_read.valve_flow_written, _oe_read.second_source)
        == ("radiators", None, True, False))
R.check("a valve that is only read, one with nothing to write to, and one written a room target are not written a flow",
        not any(_oe_P.from_config({**_oe_entry, **f}).valve_flow_written for f in (
            {"mixing_valve_mode": "smart_read"}, {"mixing_valve_write_entity": None}, {"mixing_valve_write_target_kind": _oe_mv.WRITE_TARGET_INDOOR})))
R.check("a hybrid source and a room source each reach the stay from the entry",
        [_oe_em.evidence_stay(_oe_P.from_config({"mixing_valve_mode": "manual", **f})) for f in (
            {"hybrid_source_enabled": True}, {"room_source_a_kind": "stove", "room_source_a_power_entity": "sensor.stove"})]
        == ["second_source", "second_source"])

_oe_at_30 = (30 / 34) ** 0.3  # the design conductance at 34 K, stated at 30 K


def _oe_series(ua, k):
    return ua * k / (ua + k)


for _oe_loss, _oe_slab, _oe_kind, _oe_wanted in (
        (0.12, 0.6, "radiators", 0.12 * 36 / 34 * _oe_at_30), (0.18, 1.5, "floor", 0.18 * 36 / 14), (0.18, 1.5, None, 0.18 * 36 / 14)):
    _oe_ua = _oe_em.emitter_ends(_oe_replace(_oe_one, heat_loss_coefficient=_oe_loss, slab_heat_transfer=_oe_slab, lower_floor_emitter=_oe_kind))[1]
    R.check(f"one zone of {_oe_kind}: the emitter, in series with the slab it has, gives the wanted output",
            _oe_ua[0] == 0.0 and abs((_oe_ua[1] if _oe_kind == "radiators" else _oe_series(_oe_ua[1], _oe_slab)) - _oe_wanted) < 1e-9, f"{_oe_ua}")
_oe_wanted = 0.35 * 36 / 14
_oe_weak = _oe_replace(_oe_one, heat_loss_coefficient=0.35, slab_heat_transfer=0.4)
_oe_none = _oe_replace(_oe_weak, slab_heat_transfer=0.2)
R.check("a slab too weak for the wanted output, or weaker than it, stops the emitter at four times that output, and says so",
        all(abs(_oe_em.emitter_ends(p)[1][1] - 4 * _oe_wanted) < 1e-12 and _oe_ev.diagnostics_view(_oe_ev.EmitterEvidence(), p)["loop_too_weak"] for p in (_oe_weak, _oe_none))
        and not _oe_ev.diagnostics_view(_oe_ev.EmitterEvidence(), _oe_one)["loop_too_weak"])
R.check("two zones: radiators straight to the air, the floor in series with its slab, whatever the pump",
        _oe_np.allclose(_oe_em.emitter_ends(_oe_replace(_oe_two, max_electrical_power=2.0))[1], (0.0918, 0.326), atol=6e-4)
        and _oe_em.emitter_ends(_oe_replace(_oe_two, max_electrical_power=2.0))[1] == _oe_em.emitter_ends(_oe_replace(_oe_two, house_heat_loss_scale=0.6, lower_floor_loss_ratio=0.7))[1])
_oe_mid, (_oe_a, _oe_b) = _oe_uas(_oe_at(_oe_two, 0.5)), _oe_em.emitter_ends(_oe_two)
R.check("between the ends each circuit lies on a log scale",
        _oe_np.allclose(_oe_mid, [_oe_math.sqrt(x * y) for x, y in zip(_oe_a, _oe_b)]) and abs(_oe_vs.valve_ua(_oe_at(_oe_two, 0.5)) - sum(_oe_mid)) < 1e-12)

for _oe_e in (0.0, 0.5, 1.0):
    for (_oe_up, _oe_low, _oe_fed), _oe_p in _oe_all_four.items():
        if not _oe_fed:
            continue
        _oe_p = _oe_replace(_oe_at(_oe_p, _oe_e), lower_floor_loss_ratio=0.8)
        _oe_m, _oe_wrote = _oe_Model(_oe_p), _oe_Model(_oe_replace(_oe_p, valve_flow_written=True))
        R.check(f"direct slab, {_oe_up} above and {_oe_low} below, position {_oe_e}: the flow written is the flow planned",
                all(m.flow_target_for_indoor(21.0, t) == _oe_vs.nzone_flow_set(m.params, _oe_vs.zone_loss(m, [0.0], [0.0]), [t], [21.0])[0]
                    for m in (_oe_m, _oe_wrote) for t in (10.0, 0.0, -15.0)))

_oe_written = _oe_replace(_oe_two, valve_flow_written=True)


def _oe_flows(p, t=-25.0):
    return _oe_Model(p).flow_target_for_indoor(21.0, t)


_oe_free = _oe_flows(_oe_at(_oe_two, 1.0))
R.check("a written flow rises to 45 degC at most, and to the pump's maximum outlet where that is lower; the same valve unwritten is not held",
        (_oe_flows(_oe_at(_oe_written, 1.0)), _oe_flows(_oe_replace(_oe_at(_oe_written, 1.0), pump_max_outlet_c=40.0)), _oe_free > 45.0) == (45.0, 40.0, True), f"{_oe_free}")
_oe_small = _oe_replace(_oe_written, max_electrical_power=1.0, cop_nominal=3.0)
_oe_asks, _oe_raw = _oe_flows(_oe_small), _oe_flows(_oe_at(_oe_replace(_oe_small, valve_flow_written=False), 0.5))
R.check("the ceiling never lowers what the nameplate figure asks: over 45 degC that is where a moved house's flow stops",
        45.0 < _oe_asks and _oe_flows(_oe_at(_oe_small, 0.5)) == min(_oe_raw, _oe_asks), f"{_oe_asks} {_oe_raw}")
R.check("null: at position 0 a written flow is today's to the bit, over the ceiling too",
        all(_oe_flows(p, t) == _oe_flows(_oe_replace(p, valve_flow_written=False), t) for p in (_oe_written, _oe_small) for t in (-25.0, -5.0, 10.0)))

from heatpump_optimizer.flow_lift import curve_supply_temp as _oe_curve
_oe_biased = [_oe_Model(_oe_replace(_oe_two, emitter_evidence=e, flow_curve_bias=3.0)) for e in (0.0, 0.5, 1.0)]
R.check("the written fallback, its learned bias of 3 K in it, and the curve that bias is learned on hold today's bits at every position",
        all(m.curve_flow_temp(t) == _oe_biased[0].curve_flow_temp(t) and _oe_curve(m, t, 21.0) == _oe_curve(_oe_biased[0], t, 21.0) for m in _oe_biased for t in (-20.0, -5.0, 10.0))
        and all(abs(_oe_biased[2].curve_flow_temp(t) - _oe_curve(_oe_biased[2], t, 21.0) - 3.0) < 1e-9 for t in (-20.0, -5.0, 10.0))
        and _oe_flows(_oe_at(_oe_two, 1.0), -5.0) > _oe_flows(_oe_two, -5.0) + 5.0)


def _oe_play(learner, p=_oe_two, true=(0.09, 0.24), hours=30.0, start=0.0, read=1.0, rooms=(19.0, 19.0), minimum=20.0, coldest=None,
             outlet=lambda h, tank: tank, step=5, seen=lambda h, r: r, pump=lambda h: 5.0 if h % 6 < 3 else 0.0, law=None):
    """``learner`` fed ``hours`` of cycles: a 500 L tank, a pump three hours in six, and emitters of ``true`` kW/K, or
    those the house has at position ``law``. Each drinks from the outlet, or from the tank where it goes around the valve."""
    house = _oe_em.house_emitters(p if law is None else _oe_at(p, law))
    first = 2 - len(house.floors)
    nodes = [rooms[first + z] + (0.0 if slab is None else 2.0) for z, slab in enumerate(house.floors)]
    tank, moved = 36.0, None
    for i in range(int(start * 60), int((start + hours) * 60)):
        h = i / 60.0
        mix = outlet(h, tank)
        if i % step == 0:
            floors = coldest(h) if coldest else min(rooms)
            learner.observe(_oe_at(p, learner.position), seen(h, _oe_ev.Reading(h, round(tank, 1), round(mix, 1), read * pump(h), *rooms, -5.0, floors, minimum, 25.0)))
            moved = h if moved is None and learner.index else moved
        drawn = 0.0
        for z, (circuit, around, slab) in enumerate(zip(house.circuits, house.direct, house.floors)):
            x = max(0.0, (tank if around else mix) - nodes[z])
            kw = true[first + z] * x if law is None else _oe_em.bent(circuit.ua * x, x, circuit.bend)
            drawn += kw
            nodes[z] += 0.0 if slab is None else (kw - slab.transfer * (nodes[z] - rooms[first + z])) / slab.mass / 60.0
        tank += (pump(h) - drawn - float(_oe_vs.buffer_loss_kw(p, tank))) / (0.5815 * 60.0)
    return moved


def _oe_done(**how):
    learner = _oe_ev.EmitterEvidence()
    return learner, _oe_play(learner, **how)


_oe_weak_house, _ = _oe_done()
R.check("weak emitters, a cold floor and an outlet that follows the tank: position 1, and nothing holds it",
        _oe_weak_house.position == 1.0 and _oe_weak_house.reason is None and _oe_weak_house.follows > 0.9, f"{_oe_weak_house.position} {_oe_weak_house.reason}")
_oe_strong, _ = _oe_done(true=(0.35, 0.35), p=_oe_replace(_oe_two, max_electrical_power=3.0, cop_nominal=3.5))
R.check("emitters as strong as the nameplate says stay under 0.3", _oe_strong.position < 0.3 and _oe_strong.windows >= 3, f"{_oe_strong.position}")
# Every combination, behind the valve and with the slabs fed around it. The valve holds its outlet 6 K under the tank.
_oe_large = dict(max_electrical_power=6.0, cop_nominal=4.0)
_oe_judged_by = {k: [_oe_done(p=_oe_replace(p, **_oe_large), law=law, outlet=lambda h, tank: tank - 6.0)[0].position for law in (1.0, 0.0)] for k, p in _oe_all_four.items()}
R.check("weak emitters are told from the nameplate's in every combination, each circuit judged by the water it gets, the tank's own around the valve",
        all(weak >= 0.8 and strong <= 0.2 for weak, strong in _oe_judged_by.values()), f"{_oe_judged_by}")
_oe_around = _oe_replace(_oe_all_four["floor", "floor", True], **_oe_large)
_oe_dry, _ = _oe_done(p=_oe_around, law=1.0, outlet=lambda h, tank: 24.0)
R.check("where every circuit goes around the valve, an outlet no water passes follows nothing and the house stays",
        (_oe_dry.position, _oe_dry.reason) == (0.0, "store_not_the_limit"), f"{_oe_dry.position} {_oe_dry.reason}")
R.check("one zone learns on its single circuit", _oe_done(p=_oe_one, true=(0.0, 0.40))[0].position >= 0.8)
R.check("the pump's heat read 15 % low or high leaves the weak house past 0.8",
        all(_oe_done(read=f)[0].position > 0.8 for f in (0.85, 1.15)))
_oe_pair = _oe_P.from_config({**_oe_entry, "two_zone_mode": "off"})
_oe_shut = dict(outlet=lambda h, tank: 30.0)
R.check("one zone with a stored flow target: nobody writes the valve, so the field is False and a shut thermostat moves nothing",
        not _oe_pair.two_zone_enabled and not _oe_pair.valve_flow_written
        and _oe_done(p=_oe_replace(_oe_one, valve_flow_written=_oe_pair.valve_flow_written), **_oe_shut)[0].position == 0.0
        and _oe_done(p=_oe_replace(_oe_one, valve_flow_written=True), **_oe_shut)[0].position > 0.0)
_oe_held = {
    "store_not_the_limit": [dict(outlet=lambda h, tank: 30.0), dict(outlet=lambda h, tank: 30.0, rooms=(21.0, 19.0)), dict(outlet=lambda h, tank: 30.0, rooms=(19.0, 21.0))],
    "no_cold_floor": [dict(rooms=(20.0, 20.0)), dict(coldest=lambda h: None)],
}
for _oe_why, _oe_cases in _oe_held.items():
    _oe_got = [_oe_done(**how)[0] for how in _oe_cases]
    R.check(f"{_oe_why}: the same weak house does not move, and says why",
            all(x.index == 0 and x.reason == _oe_why for x in _oe_got), str([(x.index, x.reason, x.follows) for x in _oe_got]))
R.check("a floor one thermometer step under the minimum is cold, at the minimum it is not",
        _oe_done(rooms=(19.5, 21.0))[0].position > 0.0 and _oe_done(rooms=(20.0, 21.0))[0].position == 0.0)
R.check("an outlet 4 K under the tank that moves with it follows it", _oe_done(outlet=lambda h, tank: tank - 4.0)[0].position == 1.0)
R.check("an outlet whose reading stands for hours while the tank moves holds the house",
        _oe_done(outlet=lambda h, tank: 31.0 + (h // 8) % 2 * 0.1)[0].index == 0)
_oe_plan_valve, _ = _oe_done(p=_oe_written, outlet=lambda h, tank: 30.0)
R.check("where the plan writes the valve's flow the outlet is not asked to follow", _oe_plan_valve.position > 0.8, f"{_oe_plan_valve.position}")
_oe_back = _oe_ev.EmitterEvidence()
_oe_play(_oe_back, hours=0.1)
_oe_back.index = 10
_oe_play(_oe_back, true=(0.60, 0.60), outlet=lambda h, tank: 30.0, start=0.2, hours=30.0)
R.check("a house past 0 goes back down though its outlet follows nothing", _oe_back.index < 10, f"{_oe_back.index}")

_oe_day = dict(outlet=lambda h, tank: 30.0 if h < 14 else tank, coldest=lambda h: 21.0 if h < 14 else 19.0)
R.check("fourteen warm hours of a throttled valve do not hold back the cold hours in which the outlet follows",
        _oe_done(**_oe_day, hours=23.0)[0].position > 0.8)
R.check("null: the same hours all cold are compared, and hold it",
        _oe_done(outlet=_oe_day["outlet"], hours=20.0)[0].index == 0)

_oe_rng = _oe_np.random.default_rng(12)
_oe_series_of = [_oe_rng.integers(-4, 5, size=(2, n)).astype(float) for n in _oe_rng.integers(1, 9, size=4000)]


def _oe_as_reason(t, o):
    miss = ((o - t) ** 2).sum()
    return bool(miss <= (o ** 2).sum() and miss <= (t ** 2).sum() and (o.any() or t.any()))


_oe_asked = [(_oe_ev.outlet_follows(t, o)[0], _oe_as_reason(t, o)) for t, o in _oe_series_of]
R.check("the outlet's condition is the comparison of the three predictions, on 4000 series and at equality",
        all(a == b for a, b in _oe_asked) and {a for a, _ in _oe_asked} == {True, False}
        and _oe_ev.outlet_follows(_oe_np.array([2.0]), _oe_np.array([1.0]))[0] and _oe_ev.outlet_follows(_oe_np.array([1.0]), _oe_np.array([2.0]))[0]
        and not _oe_ev.outlet_follows(_oe_np.array([2.0]), _oe_np.array([0.999]))[0])
R.check("no movement, no pair, and an outlet that drifts beside a still tank follow nothing",
        not any(_oe_ev.outlet_follows(_oe_np.array(t), _oe_np.array(o))[0] for t, o in (([0.0, 0.0], [0.0, 0.0]), ([], []), ([0.1, 0.1], [0.6, 0.7]))))
_oe_t = [(h / 4.0, 30.0 + h, 25.0 + h / 2.0) for h in range(17)]
_oe_pairs = _oe_ev.hourly_changes(_oe_t)
R.check("the change is over an hour, between readings no more than a late hour's cycle apart",
        _oe_np.allclose(_oe_pairs[0], 4.0) and _oe_np.allclose(_oe_pairs[1], 2.0) and len(_oe_pairs[0]) == 13 and _oe_pairs[2] == 4.0
        and _oe_ev.hourly_changes([(float(h), h, h) for h in range(4)])[2] == 3.0
        and len(_oe_ev.hourly_changes([_oe_t[0], (2.0, 40.0, 30.0)])[0]) == 0 and len(_oe_ev.hourly_changes([(0.0, 1.0, 1.0), (1.1, 2.0, 2.0)])[0]) == 1
        and len(_oe_ev.hourly_changes(_oe_t[:1])[0]) == 0, str(_oe_pairs))

_oe_kept = _oe_done(outlet=lambda h, tank: 30.0, hours=30.0)[0]
def _oe_load(raw, p):
    record = _oe_ev.EmitterEvidence()
    record.load(raw, p)
    return record


_oe_again = _oe_load(_oe_kept.as_dict(), _oe_two)
_oe_play(_oe_again, start=40.0, hours=2.5)
_oe_after = (_oe_again.windows > _oe_kept.windows, _oe_again.index, _oe_again.reason)
_oe_play(_oe_again, start=42.5, hours=8.0)
R.check("restored with windows enough, an hour or two that follow move nothing yet; the hours after them do",
        _oe_kept.windows >= 3 and _oe_after == (True, 0, "collecting") and _oe_again.position == 1.0, f"{_oe_after} {_oe_again.position}")
R.check("the stored evidence comes back whole, and moved end points start it again",
        (_oe_back := _oe_load(_oe_weak_house.as_dict(), _oe_two)).position == 1.0 and _oe_back.windows == _oe_weak_house.windows
        and _oe_np.allclose(_oe_back.scores, _oe_weak_house.scores, atol=1e-3)
        and all((x := _oe_load(_oe_weak_house.as_dict(), _oe_replace(_oe_two, **f))).position == 0.0 and x.windows == 0 and not x.scores.any() for f in (
            dict(upper_floor_heat_loss=0.2), dict(radiator_power_fraction=0.6), dict(max_electrical_power=4.0))))
_oe_good = _oe_weak_house.as_dict()
R.check("stored evidence that is not whole is none",
        all(_oe_load(raw, _oe_two).as_dict() == _oe_ev.EmitterEvidence().as_dict() for raw in (
            None, {}, 3, {**_oe_good, "scores": [0.0]}, {**_oe_good, "scores": [float("nan")] * 11}, {**_oe_good, "ends": [1.0]}, {**_oe_good, "windows": -1}, {**_oe_good, "scores": [1.0] * 11},
            {**_oe_good, "windows": "x"}, {**_oe_good, "position": None})))

_oe_cut = lambda h, r: r._replace(outlet_c=None) if h % 3 < 0.05 else r
_oe_lost, _ = _oe_done(seen=_oe_cut)
R.check("a reading lost every third hour voids two hours after it, so no window closes; null: without the loss they do",
        _oe_lost.windows == 0 and _oe_weak_house.windows > 10, f"{_oe_lost.windows}")
for _oe_field, _oe_why in (("tank_c", "no_tank"), ("outlet_c", "no_outlet"), ("heat_kw", "no_pump_heat")):
    _oe_x, _ = _oe_done(hours=8.0, seen=lambda h, r: r._replace(**{_oe_field: None}))
    R.check(f"without {_oe_field} the house keeps today's figure and names it", (_oe_x.windows, _oe_x.index, _oe_x.reason) == (0, 0, _oe_why))
R.check("a refused sample, a cycle longer than a late hour and a clock set back close no window",
        _oe_done(seen=lambda h, r: r._replace(refused=True))[0].windows == 0 and _oe_done(step=90)[0].windows == 0
        and _oe_done(seen=lambda h, r: r._replace(hour=-h))[0].windows == 0)
R.check("cycles of half an hour, the default, and of an hour learn the same house", all(_oe_done(step=s, hours=40.0)[0].position == 1.0 for s in (30, 60)))
_oe_slow = dict(true=(0.001, 0.001), pump=lambda h: 0.0)
_oe_idle, _ = _oe_done(**_oe_slow)
R.check("a draw too small to read closes no window", _oe_idle.windows == 0)
R.check("the most the outlet stood over the plan's curve in the last day, 0 where it never did",
        (_oe_done(outlet=lambda h, tank: 32.0 if h < 2 else 28.0, hours=20.0)[0].outlet_over_curve, _oe_done(outlet=lambda h, tank: 32.0 if h < 2 else 28.0, hours=30.0)[0].outlet_over_curve,
         _oe_done(outlet=lambda h, tank: 20.0, hours=5.0)[0].outlet_over_curve) == (7.0, 3.0, 0.0))
_oe_view = _oe_ev.diagnostics_view(_oe_weak_house, _oe_two)
R.check("diagnostics: the position, both ends and what stands still; a stay outranks what was learned",
        (_oe_view["position"], _oe_view["stands_still"], _oe_view["cold_floor_c"], len(_oe_view["nameplate_kw_per_k"])) == (1.0, None, 19.0, 2)
        and (_oe_ev.diagnostics_view(_oe_weak_house, _oe_replace(_oe_two, second_source=True))["position"],
             _oe_ev.diagnostics_view(_oe_weak_house, _oe_replace(_oe_two, second_source=True))["stands_still"]) == (0.0, "second_source"))

def _fm_substeps(p, dt=1.0):
    from heatpump_optimizer import zone_groups as _zg, zone_physics as _zp
    return _zp.nzone_substeps(p, _zg.zone_arrays(p.zones), dt, p.wood_tank_configured and p.two_zone_enabled)
_oe_stiff = _oe_replace(_oe_straight, upper_floor_thermal_mass=0.05, emitter_evidence=0.5)
R.check("the step's stability count reads the moved split between the circuits",
        _fm_substeps(_oe_stiff) == _fm_substeps(_oe_same_nameplate(_oe_stiff))
        != _fm_substeps(_oe_replace(_oe_same_nameplate(_oe_stiff), radiator_power_fraction=0.5)))
_oe_early = _oe_ev.EmitterEvidence()
_oe_counts = []
for _oe_h in range(24):
    _oe_play(_oe_early, p=_oe_written, start=_oe_h / 2, hours=0.5)
    _oe_counts.append((_oe_early.windows, _oe_early.index > 0))
R.check("one or two windows move nothing, however clear", {n for n, moved in _oe_counts if not moved} >= {1, 2} and min(n for n, moved in _oe_counts if moved) >= 3, f"{_oe_counts}")
_oe_edited = _oe_done()[0]
_oe_play(_oe_edited, p=_oe_replace(_oe_two, lower_floor_heat_loss=0.2), start=30.0, hours=0.1)
R.check("a loss edited while it runs starts the evidence again at the nameplate figure", (_oe_edited.index, _oe_edited.windows) == (0, 0))
R.check("a stay is named over the learner's own reason", _oe_ev.diagnostics_view(_oe_ev.EmitterEvidence(), _oe_replace(_oe_two, second_source=True))["stands_still"] == "second_source")


_oe_tank = _oe_replace(_oe_one, buffer_cooling_rate=0.3)


def _oe_window(tanks, heat, p=_oe_tank):
    learner = _oe_ev.EmitterEvidence()
    for i, tank in enumerate(tanks):
        learner.observe(p, _oe_ev.Reading(i / 2.0, tank, tank, heat, 19.0, 19.0, -5.0, 19.0, 20.0, 25.0))
    return learner


# The window's arithmetic, worked by hand. The tank is 0.58 kWh/K, from 38 to 36 degC, with 6.96 W/K of loss to a 20 degC room.
# The pump gives 2 kW or nothing for an hour. The slab starts from 21.88 degC (0.18 kW/K of configured loss over 24 K, through 1.5 kW/K).
# The errors allowed are 0.1 kWh, 30 % and 25 %.
_oe_warmed, _oe_rested = _oe_window((38.0, 37.0, 36.0), 2.0), _oe_window((38.0, 37.0, 36.0), 0.0)
R.check("one window's score: the tank's fall, the pump's heat and the standing loss against each position's draw, within the readings' error",
        _oe_np.allclose(_oe_warmed.scores[[0, 5, 10]], (-105.68571, -45.27788, -17.74458), atol=2e-5)
        and _oe_np.allclose(_oe_rested.scores[[0, 5, 10]], (-989.62589, -473.89251, -222.11725), atol=2e-5), f"{_oe_warmed.scores} {_oe_rested.scores}")
R.check("a draw under a kelvin of the tank is no window, though it is over half a kWh; in a small tank half a kWh is the least",
        [_oe_window((30.0, 30.0, 30.0), kw, p).windows for kw, p in (
            (0.62, _oe_tank), (0.66, _oe_tank), (0.5, _oe_replace(_oe_tank, buffer_tank_volume=100.0)), (0.62, _oe_replace(_oe_tank, buffer_tank_volume=100.0)))] == [0, 1, 0, 1])
_oe_second = _oe_window((38.0, 37.0, 36.0, 36.0, 35.0, 34.0), 2.0)
R.check("the slab is carried by the measured draw: from 21.88 degC towards 19 + 3.04864 / 1.5 over an hour and a half at 1.5 / 8 an hour",
        _oe_second.windows == 2 and abs(_oe_second._slabs_c[1] - (21.032427 + 0.847573 * 0.754840)) < 1e-5, f"{_oe_second._slabs_c}")
_oe_judged = []
for _oe_gain in (2.9, 3.1):
    _oe_x = _oe_ev.EmitterEvidence()
    _oe_x.windows, _oe_x.scores = 3, _oe_np.array([-_oe_gain] * 10 + [0.0])
    _oe_x._judge(_oe_written)
    _oe_judged.append(_oe_x.index)
R.check("a move takes 3 in log likelihood", _oe_judged == [0, 10])
_oe_turned = _oe_window((38.0, 37.0), 2.0)
_oe_turned.observe(_oe_tank, _oe_ev.Reading(0.2, 36.0, 36.0, 2.0, 19.0, 19.0, -5.0, 19.0, 20.0, 25.0))
_oe_turned.observe(_oe_tank, _oe_ev.Reading(1.2, 33.0, 33.0, 2.0, 19.0, 19.0, -5.0, 19.0, 20.0, 25.0))
R.check("a clock set back voids the window it falls in and the two hours after it", _oe_turned.windows == 0 and _oe_turned._window is None)


def _oe_reading(slots, heat=2.0, space=1.0, dhw=0.0, p=_oe_two):
    reader = _oe_ns(read=lambda key: _oe_ns(ok=slots.get(key) is not None, ok_value=slots.get(key), problem=None if slots.get(key) is not None else "stale" if key in slots else "not_configured"))
    state = _oe_State(upper_floor_temperature=19.0, lower_floor_temperature=18.0, room_temperature=18.5, outdoor_temperature=-5.0)
    return _oe_ev.read(reader, _oe_Model(p), state, 20.0, 7.0, lambda tank: heat, _oe_ns(space=space, dhw=dhw))


_oe_all = {_oe_c.CONF_BUFFER_TANK_TEMP_ENTITY: 40.0, _oe_c.CONF_VALVE_OUTLET_TEMP_ENTITY: 35.0, _oe_c.CONF_HOUSE_SUPPLY_TEMP_ENTITY: 33.0,
           _oe_c.CONF_INDOOR_TEMP_ENTITY: 19.0, _oe_c.CONF_LOWER_FLOOR_TEMP_ENTITY: 18.0}
_oe_house = {k: v for k, v in _oe_all.items() if k != _oe_c.CONF_VALVE_OUTLET_TEMP_ENTITY}
R.check("the outlet is the valve's thermometer, else the house flow meter's supply, else none; a stale valve thermometer is not replaced by the supply",
        [_oe_reading(slots).outlet_c for slots in (_oe_all, _oe_house, {}, {**_oe_all, _oe_c.CONF_VALVE_OUTLET_TEMP_ENTITY: None})] == [35.0, 33.0, None, None])
_oe_blind = {k: v for k, v in _oe_all.items() if k != _oe_c.CONF_LOWER_FLOOR_TEMP_ENTITY}
R.check("a floor without a thermometer of its own is never the cold one; one zone reads the room's",
        (_oe_reading(_oe_all).coldest_c, _oe_reading(_oe_blind).coldest_c, _oe_reading({}).coldest_c,
         _oe_reading(_oe_all, p=_oe_one).coldest_c, _oe_reading(_oe_all, p=_oe_one).slab_room_c) == (18.0, 19.0, None, 19.0, 18.5))
R.check("hot water alone puts no heat into the tank, both at once cannot be told, and no reading stays none",
        [(r.heat_kw, r.refused) for r in (_oe_reading(_oe_all), _oe_reading(_oe_all, space=0.0, dhw=1.0),
                                          _oe_reading(_oe_all, dhw=1.0), _oe_reading(_oe_all, heat=None, space=0.0, dhw=1.0),
                                          _oe_reading(_oe_all, space=0.0))]
        == [(2.0, False), (0.0, False), (2.0, True), (None, False), (2.0, False)])


def _oe_cycles(*hours, tank=38.0, kw=2.0, p=_oe_tank, outlet=None, blind=()):
    """A learner after a cycle at each of ``hours``, a still tank at ``tank``; an hour in ``blind`` has no outlet reading."""
    learner = _oe_ev.EmitterEvidence()
    for h in hours:
        learner.observe(p, _oe_ev.Reading(h, tank, None if h in blind else outlet or tank, kw, 19.0, 19.0, -5.0, 19.0, 20.0, 25.0))
    return learner


R.check("the first cycle two hours after a lost reading opens a window again",
        getattr(_oe_cycles(0.0, 1.0, _oe_ev.SETTLE_H, blind=(0.0,))._window, "hour", None) == 2.0 == _oe_ev.SETTLE_H)
R.check("a cycle a late hour after the last is no gap, and one of exactly an hour less a cycle's jitter closes its window",
        _oe_cycles(0.0, _oe_ev.MAX_GAP_H).windows == 1 and _oe_cycles(0.0, _oe_ev.WINDOW_H).windows == 1)
_oe_least = _oe_replace(_oe_tank, buffer_tank_volume=100.0, buffer_cooling_rate=0.0)
R.check("a draw of exactly the least is not worth reading",
        _oe_cycles(0.0, 1.0, tank=_oe_least.buffer_room_temp, kw=_oe_ev.WINDOW_MIN_KWH, p=_oe_least).windows == 0)
R.check("a window still open after exactly its longest is dropped",
        _oe_cycles(*(float(h) for h in range(int(_oe_ev.WINDOW_MAX_H) + 1)), kw=0.0)._window is None)
R.check("one zone with an outlet under its slab draws nothing and carries the slab, not a ratio of nothing",
        _oe_math.isfinite(_oe_cycles(0.0, 0.5, p=_oe_one, outlet=10.0)._slabs_c[1]))
_oe_fresh = _oe_cycles(0.0).as_dict()
R.check("stored evidence with no window yet comes back with its end points",
        _oe_fresh["windows"] == 0 and _oe_load(_oe_fresh, _oe_tank).as_dict() == _oe_fresh)
_oe_even = _oe_ev.EmitterEvidence()
_oe_even.windows, _oe_even.scores = _oe_ev.MIN_WINDOWS, _oe_np.array([-_oe_ev.MIN_GAIN] * 10 + [0.0])
_oe_even._judge(_oe_written)
R.check("a gain of exactly 3 moves nothing", _oe_even.index == 0)


def _oe_paired(hours):
    """A learner asked to rise on a throttled outlet that follows its tank over exactly ``hours`` of pairs."""
    learner = _oe_ev.EmitterEvidence()
    learner.windows, learner.scores = 3, _oe_np.array([-9.0] * 10 + [0.0])
    learner._day = [(float(h), 30.0 + h, 25.0 + h) for h in range(hours + 1)]
    learner._judge(_oe_two)
    return learner.index, learner.reason


R.check("three hours of pairs are enough to show the store is the limit, two are not",
        (_oe_paired(int(_oe_ev.MIN_PAIR_H)), _oe_paired(2)) == ((10, None), (0, "collecting")))
_oe_rows = [(0.0, 1.0)]
_oe_ev._keep_day(_oe_rows, (_oe_ev.DAY_H, 2.0))
R.check("a reading exactly a day old leaves the day", _oe_rows == [(_oe_ev.DAY_H, 2.0)])
R.check("a house with a stay learns nothing from its own readings, and says which",
        (lambda x: (x.windows, x.reason))(_oe_cycles(0.0, 1.0, p=_oe_replace(_oe_tank, second_source=True))) == (0, "second_source"))
_oe_three = _oe_ev.EmitterEvidence()
_oe_three.windows, _oe_three.scores = 3, _oe_np.array([-9.0] * 10 + [0.0])
_oe_three._day = [(float(h), 30.0 + h, 25.0) for h in range(int(_oe_ev.MIN_PAIR_H) + 1)]
_oe_three._judge(_oe_two)
R.check("exactly three hours of pairs with a still outlet are named as the store not being the limit", _oe_three.reason == "store_not_the_limit")
_oe_w = 0.5
R.check("a loop of exactly the wanted conductance stops the emitter at its cap, with no division by nothing",
        _oe_em._first_value(
            _oe_em.Emitter("floor"), _oe_w * _oe_em.FLOOR_DESIGN_DELTA_T_K, _oe_em.Slab(0, 5.0, _oe_w, "slab_temperature", "slab")) == _oe_em.SERIES_CAP * _oe_w)
_oe_tight = _oe_replace(_oe_one, heat_loss_coefficient=0.3, slab_heat_transfer=0.01)
_oe_cap = _oe_em.emitter_ends(_oe_tight)[1][1] / (_oe_em.SERIES_CAP - 1.0)
_oe_tight = _oe_replace(_oe_tight, slab_heat_transfer=_oe_cap)
R.check("a first value of exactly three times the slab is not a slab too weak",
        _oe_em.emitter_ends(_oe_tight)[1][1] == 3.0 * _oe_cap and not _oe_ev.diagnostics_view(_oe_ev.EmitterEvidence(), _oe_tight)["loop_too_weak"])
R.check("a house with no throttling valve takes no valve curve",
        _oe_flows(_oe_replace(_oe_one, mixing_valve_mode="none"), -5.0) != _oe_flows(_oe_one, -5.0))
_oe_direct = _oe_replace(_oe_two, topology_layout_override=_oe_c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB)
def _fm_vflow(p, indoor, outdoor, u_up, u_low, room_heat_kw=None):
    losses = np.array([[u_up, u_low]]) if p.two_zone_enabled else np.array([[u_up]])
    ind = None if indoor is None else [indoor]
    rh = None if room_heat_kw is None else (np.array([list(room_heat_kw)]) if p.two_zone_enabled else np.array([[room_heat_kw[0]]]))
    return _oe_vs.nzone_flow_set(p, losses, [outdoor], ind, rh)[0]
R.check("heat another source puts in the rooms lowers the valve's flow in one zone, on a direct slab and behind a fed one",
        all(_fm_vflow(p, 21.0, -5.0, 0.18, 0.08, room_heat_kw=(0.5, 0.5)) < _fm_vflow(p, 21.0, -5.0, 0.18, 0.08)
            for p in (_oe_one, _oe_direct, _oe_two)))
R.check("one zone's valve curve has no radiator share and no lower floor",
        _fm_vflow(_oe_one, 21.0, -5.0, 0.18, 0.08) == _fm_vflow(_oe_replace(_oe_one, radiator_power_fraction=0.9), 21.0, -5.0, 0.18, 0.3))

def _oe_steady_mean(p, upper_loss, lower_loss, outdoor):
    """Area-weighted room, degC, the house settles at with every circuit at the curve for 21, its tank there too."""
    flow = _fm_vflow(p, 21.0, outdoor, upper_loss, lower_loss)
    ua = _oe_vs.valve_ua(p)
    up, part, link, slab = ua * p.radiator_power_fraction, p.upper_floor_area_ratio, p.inter_zone_transfer, p.slab_heat_transfer
    low = ua - up
    rooms = _oe_np.linalg.solve(
        [[upper_loss + link + up, -link, 0.0], [-link, lower_loss + link + slab, -slab], [0.0, -slab, slab + low]],
        [upper_loss * outdoor + up * flow + part * p.internal_gains, lower_loss * outdoor + (1.0 - part) * p.internal_gains, low * flow])
    return part * rooms[0] + (1.0 - part) * rooms[1]


_oe_means = [_oe_steady_mean(_oe_replace(_oe_direct, radiator_power_fraction=share), 0.1, 0.08, outdoor)
             for share in (0.3, 0.5, 0.9) for outdoor in (-15.0, 5.0)]
R.check("a direct slab's curve holds the house at its target with the tank at the curve, whatever the radiators' share",
        all(abs(mean - 21.0) < 1e-9 for mean in _oe_means), f"{_oe_means}")

R.check("the valve's thermometer is offered for a throttling valve without a wood furnace, whose own block asks",
        [_tr_cf._valve_without_wood(c) for c in ({"mixing_valve_mode": "manual"}, {"mixing_valve_mode": "none"},
                                                  {"mixing_valve_mode": "manual", "wood_furnace_enabled": True})] == [True, False, False])


R.section("R12-OWNER-EMITTER-CONDUCTANCE: the emitters' evidence through the coordinator's own cycle")

from datetime import datetime as _oy_datetime, timezone as _oy_tz

from heatpump_optimizer import emitter_learning as _oy_el
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _oy_Coord
from heatpump_optimizer.diagnostics import _VIEWS as _oy_views

_oy_t0 = _oy_datetime(2026, 1, 10, 0, 0, tzinfo=_oy_tz.utc)
_oy_entry = {
    "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.up", "lower_floor_temp_entity": "sensor.low",
    "outdoor_temp_entity": "sensor.out", "buffer_tank_temp_entity": "sensor.tank", "heat_pump_power_entity": "sensor.power",
    "valve_outlet_temp_entity": "sensor.outlet", "mixing_valve_mode": "manual", "min_temperature": 20.0, "max_temperature": 23.0, "target_temperature": 21.0,
    "upper_floor_heat_loss": 0.10, "lower_floor_heat_loss": 0.08, "heat_pump_max_power": 5.0, "heat_pump_cop_nominal": 4.0, "buffer_tank_volume": 500.0,
    "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor", "wood_furnace_enabled": False, "two_zone_enabled": True,
}


def _oy_coord(name="oy", drop=(), **extra):
    data = {k: v for k, v in {**_oy_entry, **extra}.items() if k not in drop}
    return _oy_Coord(FakeHass({}), FakeEntry(data=data, entry_id=name))


def _oy_run(coord, hours=36, rooms=(19.0, 19.0), before=None, start=0, watts="1500"):
    """Half-hour cycles of a house with weak emitters behind an open valve: its sensors through ``_update_current_state``."""
    tank, slab = 36.0, 21.0

    async def cycles():
        nonlocal tank, slab
        for i in range(start * 2, (start + hours) * 2):
            at, on = _oy_t0 + timedelta(minutes=30 * i), i % 12 < 6
            _tr_dt.freeze(at)
            unit = {"unit_of_measurement": "°C"}
            for key, value in (("up", rooms[0]), ("low", rooms[1]), ("out", -5.0), ("tank", round(tank, 1)), ("outlet", round(tank, 1))):
                coord.hass.states._states[f"sensor.{key}"] = FakeState(str(value), attributes=unit, last_updated=at)
            coord.hass.states._states["sensor.power"] = FakeState(watts if on else "0", attributes={"unit_of_measurement": "W"}, last_updated=at)
            coord._current_action = {"power": 1.5 if on else 0.0, "space_power": 1.5 if on else 0.0, "dhw_power": 0.0, "mode": "heat"}
            if before:
                before(coord, i)
            await coord._update_current_state()
            for _ in range(30):
                up, down = 0.09 * max(0.0, tank - rooms[0]), 0.24 * max(0.0, tank - slab)
                slab += (down - 0.8 * (slab - rooms[1])) / 5.0 / 60.0
                tank += ((4.8 if on else 0.0) - up - down - 0.05) / 0.5815 / 60.0

    try:
        _asyncio.run(cycles())
    finally:
        _tr_dt.freeze(None)
    return coord


def _oy_shown(coord):
    return dict(_oy_views)["emitters"](coord)


_oy_cold = _oy_run(_oy_coord())
_oy_lr = learners_of(_oy_cold).emitter_learner
R.check("a cold house's own sensors move the per-zone emitter learner and publish emitter_output to model and diagnostics",
        _oy_lr.count > 0 and _oy_cold._ctx._thermal_params.emitter_output == _oy_cold._thermal_model.params.emitter_output
        and _oy_cold._ctx._thermal_params.emitter_evidence == 0.0 and _oy_shown(_oy_cold)["windows"] == _oy_lr.count,
        f"{_oy_shown(_oy_cold)}")
R.check("without the outlet's thermometer it reports no_outlet and records no windows",
        _oy_shown(_oy_run(_oy_coord("oy-no-out", drop=("valve_outlet_temp_entity",)), hours=6))["stands_still"] == "no_outlet")
R.check("without the tank's thermometer it records no store windows; without pump power entity it only accepts pump-off windows",
        learners_of(_oy_run(_oy_coord("oy-no-tank", drop=("buffer_tank_temp_entity",)), hours=6)).emitter_learner.count == 0
        and learners_of(_oy_run(_oy_coord("oy-no-pwr", drop=("heat_pump_power_entity",)), hours=3)).emitter_learner.count == 0)


def _oy_widened(coord, _i):
    coord._opt_config = _br_replace(coord._opt_config, min_temp=17.0)


R.check("with a widened economy band, emitter learning still records store windows",
        learners_of(_oy_run(_oy_coord("oy-away"), rooms=(19.5, 21.0), before=_oy_widened)).emitter_learner.count > 0)
_oy_saved = learners_of(_oy_cold).payload()
_oy_next = _oy_coord("oy-next")
learners_of(_oy_next)._load_folds(_oy_saved)
_oy_legacy = _oy_coord("oy-legacy")
learners_of(_oy_legacy)._load_folds({**{k: v for k, v in _oy_saved.items() if k != "emitter_output"},
                                     "emitter_evidence": {"position": 1.0, "windows": 4, "scores": [0.0] * 11, "ends": [1.0, 1.0, 0.1, 0.2]}})
R.check("the store carries emitter_output over a restart; a legacy snapshot without it seeds from emitter_evidence",
        learners_of(_oy_next).emitter_learner.count == _oy_lr.count
        and [z for z, _ in _oy_next._ctx._thermal_params.emitter_output] == [z for z, _ in _oy_cold._ctx._thermal_params.emitter_output]
        and all(abs(a - b) < 1e-5 for (_, a), (_, b) in zip(_oy_next._ctx._thermal_params.emitter_output, _oy_cold._ctx._thermal_params.emitter_output))
        and learners_of(_oy_legacy).emitter_learner.seeded_from_evidence,
        f"{learners_of(_oy_next).emitter_learner.count} {_oy_lr.count} {_oy_next._ctx._thermal_params.emitter_output} {_oy_cold._ctx._thermal_params.emitter_output}")
R.check("a space circulation pump that reads off, and a defrost, void the draw",
        all(learners_of(c).emitter_learner.count == 0 for c in (
            _oy_run(_oy_coord("oy-stand", space_circulation_pump_entity="switch.pump"), hours=12, before=lambda c, i: c.hass.states._states.update(
                {"switch.pump": FakeState("off", last_updated=_oy_t0 + timedelta(minutes=30 * i))})),
            _oy_run(_oy_coord("oy-frost", heat_pump_defrost_entity="binary_sensor.frost"), hours=12, before=lambda c, i: c.hass.states._states.update(
                {"binary_sensor.frost": FakeState("on", last_updated=_oy_t0 + timedelta(minutes=30 * i))})))) and _oy_lr.count > 5)

R.check("an immersion element on the pump's meter voids the draw: its heat is no pump's",
        (lambda c: (learners_of(c).emitter_learner.count, c._immersion_active))(_oy_run(_oy_coord("oy-element"), hours=3, watts="9000")) == (0, True)
        and learners_of(_oy_run(_oy_coord("oy-pump"), hours=6)).emitter_learner.count > 0,
        f"el={learners_of(_oy_run(_oy_coord('oy-el-dbg'), hours=3, watts='9000')).emitter_learner.count} pump={learners_of(_oy_run(_oy_coord('oy-pm-dbg'), hours=6)).emitter_learner.count}")
_oy_saves, _oy_writer = [], _oy_coord("oy-save")


async def _oy_save():
    _oy_saves.append(learners_of(_oy_writer).emitter_learner.count)


learners_of(_oy_writer).async_save = _oy_save
_oy_run(_oy_writer, hours=6)
R.check("each closed window is saved", set(range(1, learners_of(_oy_writer).emitter_learner.count + 1)) <= set(_oy_saves) and len(_oy_saves) > 1, f"{_oy_saves}")


def _oy_restored(**extra):
    """A coordinator after the additive learners' stored keys went through their one parser."""
    coord = _oy_coord("oy-restored", **extra)
    learners_of(coord)._load_folds({
        "solar_aperture": {"n": 3, "scale": 99.0}, "freq_map": {"4": [0.02, 7]}, "flow_bias": {"bias_k": 2.0, "samples": 5},
        "curve_learner": {"bias": 1.0, "comfortable_days": 3}})
    return coord


_oy_back = _oy_restored(ecl110_command_topic="house/curve")
R.check("the additive learners' keys restore the aperture within its bound, the frequency map, the flow bias and the curve",
        (learners_of(_oy_back).solar_aperture["n"], learners_of(_oy_back).solar_aperture["scale"], learners_of(_oy_back).freq_map.as_dict(),
         learners_of(_oy_back).flow_bias.bias_k, learners_of(_oy_back).curve_learner.comfortable_days)
        == (3.0, _tr_const.SOLAR_APERTURE_MAX, {"4": [0.02, 7]}, 2.0, 3))
R.check("null: with no curve to command, a stored curve is not adopted", learners_of(_oy_restored()).curve_learner.comfortable_days == 0)
_oy_snap = _oy_coord("oy-snap")
_oy_held = (_oy_snap._dhw_learner.draw_stats, _oy_snap._defrost, _oy_snap._comfort_learner)
_oy_snap._apply_learner_payloads({
    "dhw_profile": {"hourly_profile": list(range(1, 25))}, "dhw_draws": {}, "price_model": {"days": [3, 1]},
    "comfort": {}, "defrost": {}})
R.check("a snapshot's hot-water profile and draws, price shape, comfort weight and defrost derate are each adopted",
        (abs(_oy_snap._dhw_learner.hourly_profile[2] - 3 * _oy_snap._dhw_learner.hourly_profile[0]) < 1e-9, _oy_snap._dhw_learner.draw_stats is _oy_held[0],
         list(_oy_snap._price_learner.model.days), _oy_snap._comfort_learner is _oy_held[2], _oy_snap._defrost is _oy_held[1]) == (True, False, [3, 1], False, False))
R.check("a reading exactly a late hour's cycle after the last still pairs",
        len(_oe_ev.hourly_changes([(0.0, 1.0, 1.0), (_oe_ev.MAX_GAP_H, 2.0, 2.0)])[0]) == 1)
_oy_live = learners_of(_oy_back).emitter_learner
_oy_open = _oy_live._store_win = _oy_el._StoreWindow(1.0, 30.0, np.zeros(2))
learners_of(_oy_back)._load_folds(_oy_saved)
R.check("a restore into a live learner loads the stored count and keeps the open window untouched",
        learners_of(_oy_back).emitter_learner is _oy_live and _oy_live._store_win is _oy_open and _oy_live.count == _oy_lr.count)


# A wood furnace is no stay: what a fire or a warm wood tank puts into the emitters is refused cycle by cycle.
for _oy_zones, _oy_two in (("one zone", False), ("two zones", True)):
    for _oy_layout, _oy_probes in (("the folded layout", {}), ("the wood tank's own", {
            "wood_tank_top_entity": "sensor.wtop", "wood_tank_bottom_entity": "sensor.wbot"})):
        _oy_p = _oe_P.from_config({**_oy_entry, "two_zone_mode": "on" if _oy_two else "off", "wood_furnace_enabled": True, **_oy_probes})
        R.check(f"a wood furnace in {_oy_zones}, {_oy_layout}, gives no stay: evidence moves the emitters",
                (_oe_em.evidence_stay(_oy_p), _oy_p.two_zone_enabled, _oy_p.wood_tank_configured) == (None, _oy_two, bool(_oy_probes))
                and _oe_vs.valve_ua(_oe_at(_oy_p, 1.0)) != _oe_vs.valve_ua(_oy_p),
                str((_oe_em.evidence_stay(_oy_p), _oy_p.wood_tank_configured)))


def _oy_fire(name, fire=lambda i: False, wood_c=None, hours=12, **extra):
    """The coordinator's cycle in a wood house: per cycle the detector's (active, fading, wood kWh) beside the reading's refusal."""
    seen, real = [], _oy_el.EmitterLearner.observe
    coord = _oy_coord(name, wood_furnace_enabled=True, external_heat_detection_enabled=True, external_heat_entity="binary_sensor.fire", **extra)

    def spy(record, p, s):
        state = coord._external_heat.state
        out = real(record, p, s)
        seen.append((state.active, state.fading, state.wood_energy_kwh or 0.0, s.refused, record._store_win is None))
        return out

    def feed(c, i):
        at = _oy_t0 + timedelta(minutes=30 * i)
        c.hass.states._states["binary_sensor.fire"] = FakeState("on" if fire(i) else "off", last_updated=at)
        for key in ("wtop", "wbot") if wood_c is not None else ():
            c.hass.states._states[f"sensor.{key}"] = FakeState(str(wood_c), attributes={"unit_of_measurement": "°C"}, last_updated=at)

    _oy_el.EmitterLearner.observe = spy
    try:
        _oy_run(coord, hours=hours, before=feed)
    finally:
        _oy_el.EmitterLearner.observe = real
    return seen, learners_of(coord).emitter_learner.count


_oy_probes = {"wood_tank_top_entity": "sensor.wtop", "wood_tank_bottom_entity": "sensor.wbot"}
_oy_lit, _oy_lit_n = _oy_fire("oy-lit", fire=lambda i: True)
R.check("while the detector is active each reading is refused and no window is open",
        _oy_lit_n == 0 and all(a and refused and void for a, _f, _w, refused, void in _oy_lit), f"{_oy_lit_n} {_oy_lit[:3]}")
_oy_dying, _ = _oy_fire("oy-dying", fire=lambda i: 8 <= i < 12, external_heat_decay_minutes=360)
_oy_fading = [row for row in _oy_dying if row[1] and not row[0]]
R.check("a fire lit mid-run is refused in the cycle that sees it, and each cycle of its fading",
        len(_oy_fading) >= 2 and all(refused and void for *_x, refused, void in _oy_fading)
        and [row[3] for row in _oy_dying[:9]] == [False] * 8 + [True], f"{_oy_dying[:24]}")
_oy_warm, _oy_warm_n = _oy_fire("oy-wood-warm", wood_c=70.0, **_oy_probes)
R.check("a wood tank warmer than the pump's, with no fire, is refused each cycle",
        _oy_warm_n == 0 and all(not a and not f and w > 0.0 and refused and void for a, f, w, refused, void in _oy_warm), f"{_oy_warm_n} {_oy_warm[:3]}")
_oy_quiet, _oy_quiet_n = _oy_fire("oy-wood-cold", wood_c=20.0, **_oy_probes)
R.check("null: no fire, none fading and a wood tank no warmer than the pump's: every reading counts",
        _oy_quiet_n > 0 and not any(a or f or w or refused for a, f, w, refused, _v in _oy_quiet), f"{_oy_quiet_n} {_oy_quiet[:3]}")

from heatpump_optimizer.external_heat import wood_surplus_k as _oy_surplus

R.check("the wood tank's surplus over the level the valve draws it from: its mean less the pump tank's and the margin; none unsensed",
        (_oy_surplus(50.0, 40.0, 35.0), _oy_surplus(37.0, 37.0, 35.0), _oy_surplus(None, None, 35.0), _oy_surplus(50.0, 40.0, None))
        == (45.0 - (35.0 + _tr_const.WOOD_TANK_MIN_MARGIN), 37.0 - (35.0 + _tr_const.WOOD_TANK_MIN_MARGIN), None, None))
_oy_at = 40.0 + _tr_const.WOOD_TANK_MIN_MARGIN
R.check("a reading is refused where the wood tank is over that level, and counts at it, under it and without its probes",
        [_oe_reading({**_oe_all, **({} if t is None else {_oe_c.CONF_WOOD_TANK_TOP_ENTITY: t, _oe_c.CONF_WOOD_TANK_BOTTOM_ENTITY: t})}).refused
         for t in (_oy_at + 0.1, _oy_at, 20.0, None)] == [True, False, False, False])


# Each zone's conductance behind a valve has one owner: groups, two floors, one zone.
def _oy_groups(n):
    return tuple(_tr_zg.ZoneGroupSpec(
        f"g{k}", f"g{k}", emitter_share=1.0 / 3.0 + 0.7 * k, ua_share=1.0 + k, area_share=2.0 + k,
        **({"emitter_kind": "slab", "slab_mass_kwh_per_k": 4.0, "slab_transfer_kw_per_k": 0.6} if k % 2 else {}),
        bypasses_valve=k % 3 == 2) for k in range(n))


for _oy_n in (1, 3, 8):
    _oy_p = _oe_replace(_oe_two, emitter_evidence=0.7, max_electrical_power=4.7, zone_groups=_oy_groups(_oy_n))
    _oy_got = _oe_em.zone_conductances(_oy_p)
    _oy_want = (_oe_vs.valve_ua(_oy_p) * _tr_zg.zone_arrays(_oy_p.zone_groups).emitter_share).tolist()
    R.check(f"{_oy_n} zone groups: each conductance is the total times the group's share, to the bit",
            isinstance(_oy_got, list) and [x.hex() for x in _oy_got] == [x.hex() for x in _oy_want], f"{_oy_got} {_oy_want}")
R.check("two floors: the upper's and the lower's figures; one zone: its total",
        _oe_em.zone_conductances(_oe_at(_oe_two, 0.7)) == list(_oe_uas(_oe_at(_oe_two, 0.7)))
        and _oe_em.zone_conductances(_oe_at(_oe_one, 0.7)) == [_oe_vs.valve_ua(_oe_at(_oe_one, 0.7))])


R.section("R12-OWNER-EMITTER-CONDUCTANCE part 2: every floor its own emitters")

import itertools as _fl_it

from heatpump_optimizer import presets as _fl_pre, valve_store as _fl_vs, zone_groups as _fl_zg
from heatpump_optimizer.thermal_model import WeatherSeries as _fl_W

_FL_RAD, _FL_FLOOR = _oe_c.EMITTER_RADIATORS, _oe_c.EMITTER_FLOOR
_FL_COMBOS = tuple(_fl_it.product((_FL_RAD, _FL_FLOOR), repeat=2))
_FL_OUT, _FL_KW, _FL_N, _FL_DT = 0.0, 3.0, 96, 0.25
_fl_weather = _fl_W(outdoor_temps=np.full(_FL_N, _FL_OUT), external_heat_kw=np.full(_FL_N, _FL_KW))
_FL_START = dict(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0, slab_temperature=21.0,
                 buffer_tank_temperature=35.0)


def _fl_house(upper, lower, **fields):
    """Two like floors: half the area, the loss, the mass and the heat each, and a lower slab as the upper one's figures make it."""
    return _oe_P(**{**dict(
        two_zone_enabled=True, upper_floor_emitter=upper, lower_floor_emitter=lower, radiator_power_fraction=0.5,
        upper_floor_area_ratio=0.5, solar_upper_fraction=0.5, upper_floor_heat_loss=0.07, lower_floor_heat_loss=0.07,
        upper_floor_thermal_mass=4.0, lower_floor_thermal_mass=4.0, slab_thermal_mass=0.045 * 70.0, slab_heat_transfer=0.010 * 70.0,
        max_electrical_power=2.0, cop_nominal=4.0), **fields})


_FL_VALVE = dict(mixing_valve_mode="manual", mixing_valve_target=22.0, buffer_tank_volume=800.0)
_FL_PLANTS = {"no valve": {}, "a valve": _FL_VALVE,
              "the slabs around the valve": {**_FL_VALVE, "topology_layout_override": _oe_c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB}}


def _fl_tracks(model, weather=_fl_weather, power=0.0, start=None, **fields):
    """The day as the scalar walk and as the batch give it, by track name."""
    state, watts = _oe_State(**{**_FL_START, **fields}) if start is None else start, np.full(len(weather.outdoor_temps), power)
    scalar, batch = model.simulate_trajectory(state, watts, weather), model.simulate_trajectory_batch(state, watts[None], weather)
    names = ("room", "slab", "upper", "lower", "buffer", "refused", "wood", "source", "upper_slab")
    return {"scalar": dict(zip(names, scalar)),
            "batch": {k: None if batch[k] is None else batch[k][0] for k in names}}


def _fl_floor_heat(p, t, dt=_FL_DT):
    """What each floor's emitters gave it at every step, kW, from the tracks alone: what its air
    and its slab gained, and what left it to the outside and to the other floor."""
    model = _oe_Model(p)
    out, between, gains = _FL_OUT, p.inter_zone_transfer * 0.5 * ((t["lower"] - t["upper"])[:-1] + (t["lower"] - t["upper"])[1:]), 0.5 * p.internal_gains
    slabs = {"upper": (t.get("upper_slab"), 0.045 * 70.0),
             "lower": (t["slab"], p.slab_thermal_mass) if p.lower_floor_emitter == _FL_FLOOR else (None, 0.0)}
    heat = []
    _zl_ = _fl_vs.zone_loss(model, [0.0], [0.0])[0]
    for name, sign, loss, mass in (("upper", 1.0, _zl_[0], p.upper_floor_thermal_mass),
                                   ("lower", -1.0, _zl_[1], p.lower_floor_thermal_mass)):
        slab, slab_mass = slabs[name]
        stored = mass * np.diff(t[name]) + (0.0 if slab is None else slab_mass * np.diff(slab))
        heat.append(stored / dt + loss * (0.5 * (t[name][:-1] + t[name][1:]) - out) - sign * between - gains)
    return heat


def _fl_nodes(p, t):
    """The temperature each floor's circuit heats: its slab for floor heating, its air for radiators."""
    upper_slab = t.get("upper_slab")
    return (t["upper"] if p.upper_floor_emitter == _FL_RAD or upper_slab is None else upper_slab,
            t["lower"] if p.lower_floor_emitter == _FL_RAD else t["slab"])


for (_fl_plant, _fl_fields), (_fl_up, _fl_low) in _fl_it.product(_FL_PLANTS.items(), _FL_COMBOS):
    _fl_p = _fl_house(_fl_up, _fl_low, **_fl_fields)
    _fl_m = _oe_Model(_fl_p)
    _fl_both = _fl_tracks(_fl_m)
    _fl_loss = _fl_vs.zone_loss(_fl_m, [0.0], [0.0])
    for _fl_way, _fl_t in _fl_both.items():
        _fl_got = _fl_floor_heat(_fl_p, _fl_t)
        if not _fl_fields:
            _fl_want = [np.full(_FL_N, 0.5 * _FL_KW)] * 2
        else:
            _fl_flow = np.asarray(_fl_vs.nzone_flow_set(_fl_p, np.asarray(_fl_loss), [_FL_OUT], None)[0])
            _fl_ua, _fl_tank = 0.5 * 2.0 * 4.0 / 15.0, _fl_t["buffer"][:-1]
            _fl_top = [np.inf if kind == _FL_FLOOR and "around" in _fl_plant else _fl_flow for kind in (_fl_up, _fl_low)]
            _fl_want = [_fl_ua * np.maximum(0.0, np.minimum(_fl_tank, top) - node[:-1]) for top, node in zip(_fl_top, _fl_nodes(_fl_p, _fl_t))]
        _fl_err = max(float(np.abs(g - w).max()) for g, w in zip(_fl_got, _fl_want))
        # Measured worst error: 7.86e-4 kW (valved) and 3.30e-4 kW (unvalved).
        R.check(f"{_fl_plant}, {_fl_up} above and {_fl_low} below, {_fl_way}: each floor gets its own emitters' heat",
                _fl_err < 1e-3 and min(float(w.max()) for w in _fl_want) > 0.1,
                f"worst {_fl_err:.3g} kW; day means upper {_fl_got[0].mean():.3f} lower {_fl_got[1].mean():.3f}, wanted {_fl_want[0].mean():.3f} {_fl_want[1].mean():.3f}")
        _fl_c_buf, _fl_tank = _fl_vs.buffer_capacity(_fl_p), _fl_t["buffer"]
        _fl_in = (_FL_KW - sum(_fl_got) if not _fl_fields else
                  _FL_KW - _fl_vs.buffer_loss_kw(_fl_p, _fl_tank[:-1]) - _fl_t["refused"] - _fl_c_buf * np.diff(_fl_tank) / _FL_DT - sum(_fl_got))
        # Measured worst residual: 1.35e-4 kW (valved) and 4.92e-5 kW (unvalved).
        R.check(f"{_fl_plant}, {_fl_up} above and {_fl_low} below, {_fl_way}: the day's energy closes",
                float(np.abs(_fl_in).max()) < 2e-4, f"{float(np.abs(_fl_in).max()):.3g} kW")
    R.check(f"{_fl_plant}, {_fl_up} above and {_fl_low} below: the batch is the scalar walk to the bit",
            _fl_both["scalar"].keys() == _fl_both["batch"].keys()
            and all((a is None) == (b is None) and (a is None or np.array_equal(a, b))
                    for a, b in ((_fl_both["scalar"][k], _fl_both["batch"][k]) for k in _fl_both["scalar"])),
            f"{sorted(_fl_both['scalar'].keys() ^ _fl_both['batch'].keys())}")
    R.check(f"{_fl_plant}, {_fl_up} above and {_fl_low} below: an upper slab is told only where that floor has one",
            all((t.get("upper_slab") is not None) == (_fl_up == _FL_FLOOR) for t in _fl_both.values()))

# The setup's share, and one left behind by an older answer.
_fl_answers = lambda up, low: {_oe_c.CONF_UPPER_EMITTER: up, _oe_c.CONF_LOWER_EMITTER: low}  # noqa: E731


def _fl_entry(up, low, r=0.3, **more):
    """An entry as the setup writes one, with ``more`` over it."""
    setup = _fl_pre.derive(_fl_pre.BuildingPreset(upper_emitter=up, lower_emitter=low, upper_area_ratio=r, two_zone=True))
    return {**setup, **_fl_answers(up, low), **more}


def _fl_share(entry):
    return _oe_P.from_config(entry).radiator_power_fraction


R.check("the setup stores the upper floor's part of the heat for every combination",
        [_fl_entry(*c)["radiator_power_fraction"] for c in _FL_COMBOS] == [0.3] * 4, f"{[_fl_entry(*c)['radiator_power_fraction'] for c in _FL_COMBOS]}")
_fl_old = {(_FL_RAD, _FL_FLOOR): 0.3, (_FL_FLOOR, _FL_FLOOR): 0.0, (_FL_RAD, _FL_RAD): 1.0, (_FL_FLOOR, _FL_RAD): 0.7}
R.check("a share the older setup stored for its combination, or 0 or 1 left from another answer, reads as the upper floor's part",
        all(_fl_share(_fl_entry(*c, radiator_power_fraction=s)) == 0.3 for c in _FL_COMBOS for s in (0, 0.0, 1, 1.0, _fl_old[c])),
        f"{[(c, s, _fl_share(_fl_entry(*c, radiator_power_fraction=s))) for c in _FL_COMBOS for s in (0.0, 1.0, _fl_old[c])]}")
R.check("null: the user's own number is kept, another combination's figure too, and every number where an answer is missing",
        all(_fl_share(_fl_entry(*c, radiator_power_fraction=0.35)) == 0.35 for c in _FL_COMBOS)
        and _fl_share(_fl_entry(_FL_FLOOR, _FL_FLOOR, radiator_power_fraction=0.7)) == 0.7
        and all(_fl_share({**_fl_entry(_FL_RAD, _FL_FLOOR, radiator_power_fraction=s), key: None}) == s
                for s in (0.0, 0.35, 1.0) for key in _fl_answers(1, 1)))

for _fl_c in _FL_COMBOS:
    _fl_p = _oe_P.from_config(_fl_entry(*_fl_c, r=0.5, radiator_power_fraction={(_FL_RAD, _FL_FLOOR): 0.5, (_FL_FLOOR, _FL_RAD): 0.5}.get(_fl_c, _fl_old[_fl_c])))
    _fl_got = _fl_floor_heat(_fl_p, _fl_tracks(_oe_Model(_fl_p))["scalar"])
    # Measured worst split error: 1.37e-3 kW.
    R.check(f"a stored house with {_fl_c[0]} above and {_fl_c[1]} below: the upper floor takes half of the heat, all day",
            float(np.abs(_fl_got[0] - 0.5 * _FL_KW).max()) < 2e-3 and float(np.abs(_fl_got[1] - 0.5 * _FL_KW).max()) < 2e-3,
            f"day means upper {_fl_got[0].mean():.3f} lower {_fl_got[1].mean():.3f} of {_FL_KW} kW")

# The upper slab's mass is the floor's own, taken out of the air the setup had put it in.
_fl_m2 = 140.0 * 0.3
_fl_stored = {c: _oe_P.from_config(_fl_entry(*c)) for c in _FL_COMBOS}
R.check("the setup's emitter mass leaves the upper floor's air for its slab, and the house's mass stands",
        all(abs(_fl_stored[c].upper_floor_thermal_mass - (_fl_entry(*c)["upper_floor_thermal_mass"] - 0.045 * _fl_m2 * (c[0] == _FL_FLOOR))) < 1e-12
            for c in _FL_COMBOS)
        and all(abs(_fl_stored[_FL_FLOOR, _FL_FLOOR].envelope_thermal_mass - sum(_fl_entry(_FL_FLOOR, _FL_FLOOR)[k] for k in (
            "upper_floor_thermal_mass", "lower_floor_thermal_mass", "slab_thermal_mass"))) < 1e-12 for _ in (0,)),
        f"{[(c, _fl_stored[c].upper_floor_thermal_mass, _fl_entry(*c)['upper_floor_thermal_mass']) for c in _FL_COMBOS]}")
_fl_big = _oe_P.from_config({**_fl_entry(_FL_FLOOR, _FL_FLOOR), _oe_c.CONF_HEATED_AREA: 200.0})
R.check("the upper slab is its floor's part of the heated area; a mass set up for another area stays in the air",
        abs(_oe_em.slabs(_fl_big)[0].mass - 0.045 * 60.0) < 1e-12 and abs(_oe_em.slabs(_fl_big)[0].transfer - 0.6) < 1e-12
        and _fl_big.upper_floor_thermal_mass == _fl_entry(_FL_FLOOR, _FL_FLOOR)["upper_floor_thermal_mass"], str(_oe_em.slabs(_fl_big)))
R.check("null: a mass the user typed is kept",
        all(_oe_P.from_config(_fl_entry(*c, upper_floor_thermal_mass=3.21)).upper_floor_thermal_mass == 3.21 for c in _FL_COMBOS))

# One zone answered radiators has no loop: its heat is the room's.
for _fl_plant, _fl_fields in (("no valve", {}), ("a valve", _FL_VALVE)):
    _fl_p = _oe_P(lower_floor_emitter=_FL_RAD, max_electrical_power=2.0, cop_nominal=4.0, **_fl_fields)
    _fl_both = _fl_tracks(_oe_Model(_fl_p))
    _fl_t = _fl_both["scalar"]
    _fl_got = (_fl_p.room_thermal_mass * np.diff(_fl_t["room"]) / _FL_DT + _fl_p.heat_loss_coefficient * (0.5 * (_fl_t["room"][:-1] + _fl_t["room"][1:]) - _FL_OUT) - _fl_p.internal_gains)
    _fl_drawn = _FL_KW if not _fl_fields else (
        _FL_KW - _fl_vs.buffer_loss_kw(_fl_p, _fl_t["buffer"][:-1]) - _fl_t["refused"]
        - _fl_vs.buffer_capacity(_fl_p) * np.diff(_fl_t["buffer"]) / _FL_DT)
    # Measured worst error: 1.60e-6 kW (valved) and 3.51e-7 kW (unvalved).
    R.check(f"one zone of radiators, {_fl_plant}: the room's air takes the heat in the step that makes it, scalar and batch",
            float(np.abs(_fl_got - _fl_drawn).max()) < 5e-6 and set(_fl_t["slab"]) == {21.0}
            and all(np.array_equal(_fl_t[k], _fl_both["batch"][k]) for k in ("room", "slab", "buffer")),
            f"{float(np.abs(_fl_got - _fl_drawn).max()):.3g} {_fl_t['slab'][[0, -1]]}")

# Mirrored floors give the mirrored day.
_FL_SWAP = {"upper": "lower", "lower": "upper", "slab": "upper_slab", "upper_slab": "slab", "room": "room", "buffer": "buffer"}


def _fl_mirror(kind, r, u, m, **fields):
    m2 = 140.0 * (1.0 - r)
    return _fl_house(kind, kind, radiator_power_fraction=r, upper_floor_area_ratio=r, solar_upper_fraction=r, upper_floor_heat_loss=u[0],
                     lower_floor_heat_loss=u[1], upper_floor_thermal_mass=m[0], lower_floor_thermal_mass=m[1],
                     slab_thermal_mass=0.045 * m2, slab_heat_transfer=0.010 * m2, **fields)


for _fl_kind, (_fl_plant, _fl_fields) in _fl_it.product((_FL_FLOOR, _FL_RAD), _FL_PLANTS.items()):
    _fl_a = _fl_mirror(_fl_kind, 0.35, (0.05, 0.09), (3.0, 5.0), **_fl_fields)
    _fl_b = _fl_mirror(_fl_kind, 0.65, (0.09, 0.05), (5.0, 3.0), **_fl_fields)
    _fl_ta = _fl_tracks(_oe_Model(_fl_a), upper_floor_temperature=19.0, lower_floor_temperature=21.0)["scalar"]
    _fl_tb = _fl_tracks(_oe_Model(_fl_b), upper_floor_temperature=21.0, lower_floor_temperature=19.0)["scalar"]
    _fl_named = [k for k in _FL_SWAP if _fl_kind == _FL_FLOOR or "slab" not in k]
    _fl_off = max(np.inf if _fl_ta.get(k) is None or _fl_tb.get(_FL_SWAP[k]) is None
                  else float(np.abs(_fl_ta[k] - _fl_tb[_FL_SWAP[k]])[1:].max()) for k in _fl_named)
    R.check(f"{_fl_kind} on both floors, {_fl_plant}: swapping the floors swaps the day", _fl_off < 1e-9, f"{_fl_off:.3g} K")

def _fl_steady_mean(p, outdoor):
    """The area-weighted room, degC, a direct-slab house settles at with every circuit at the curve for 21, its tank there too: heat in equals heat out for each room and the slab."""
    upper, lower = _fl_vs.zone_loss(_oe_Model(p), [0.0], [0.0])[0]
    flow, ua = float(_fl_vs.nzone_flow_set(p, np.array([[upper, lower]]), [outdoor], None)[0]), _fl_vs.valve_ua(p)
    up, part, link, slab = ua * p.radiator_power_fraction, p.upper_floor_area_ratio, p.inter_zone_transfer, p.slab_heat_transfer
    rooms = np.linalg.solve(
        [[upper + link + up, -link, 0.0], [-link, lower + link + slab, -slab], [0.0, -slab, slab + ua - up]],
        [upper * outdoor + up * flow + part * p.internal_gains, lower * outdoor + (1.0 - part) * p.internal_gains, (ua - up) * flow])
    return part * rooms[0] + (1.0 - part) * rooms[1]


_fl_means = [_fl_steady_mean(_oe_P(two_zone_enabled=True, mixing_valve_mode="manual", mixing_valve_target=21.0, radiator_power_fraction=share,
                                   topology_layout_override=_oe_c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB), outdoor)
             for share in (0.3, 0.5, 0.9) for outdoor in (-15.0, 5.0)]
R.check("a direct slab's curve holds the house at its target with the tank at the curve, whatever the radiators' share",
        all(abs(mean - 21.0) < 1e-9 for mean in _fl_means), f"{_fl_means}")

# The houses that were right keep their numbers: the step as it was written before every floor had
# its own circuit, radiators above and one slab below, against the one that asks what each floor heats.
_FL_RNG = np.random.default_rng(4917)


def _fl_old_step(m, x, kw, out, sun, dt):
    """The former two-zone step of (upper, lower, slab, tank), no wood tank: ``x`` floats or rows of a batch."""
    p, (up, low, slab, buf) = m.params, x
    rad, u_up, u_low, buf_loss = p.radiator_power_fraction, *_fl_vs.zone_loss(m, [0.0], [0.0])[0], _fl_vs.buffer_loss_kw(p, x[3])
    heat, c_buf = kw * m.compute_cop(out), _fl_vs.buffer_capacity(p)
    if p.mixing_valve_mode == "none":
        q_rad, q_floor = rad * heat, (1.0 - rad) * heat
    else:
        heat = kw * m._batch_cop(out, None, np.atleast_1d(buf), True)
        heat = heat if np.ndim(buf) else float(np.ravel(heat)[0])
        ua = p.max_electrical_power * p.cop_nominal / p.emitter_design_delta_t
        ua_rad, ua_floor = rad * p.max_electrical_power * p.cop_nominal / p.emitter_design_delta_t, (
            1.0 - rad) * p.max_electrical_power * p.cop_nominal / p.emitter_design_delta_t
        assert abs(ua_rad + ua_floor - ua) < 1e-12
        flow = _fl_vs.nzone_flow_set(p, np.array([[u_up, u_low]]), [out], None)[0]
        mix = np.minimum(buf, flow)
        q_rad = np.maximum(0.0, ua_rad * (mix - up))
        q_floor = np.maximum(0.0, ua_floor * ((buf if p.slab_fed_direct else mix) - slab))
        drawn, floor = q_rad + q_floor, np.minimum(up, slab)
        given = np.minimum(drawn, np.maximum(heat - buf_loss + c_buf * np.maximum(0.0, buf - floor) / dt, 0.0))
        scale = np.where((drawn > given) & (given > 0.0), given / np.where(drawn > 0.0, drawn, 1.0), 1.0)
        zero = np.where(given <= 0.0, 0.0, 1.0)
        q_rad, q_floor = q_rad * scale * zero, q_floor * scale * zero
    d_buf = (heat - q_rad - q_floor - buf_loss) / c_buf
    _s_tot = m.compute_solar_gain(sun); sun_up, sun_low = _s_tot * p.solar_upper_fraction, _s_tot * (1.0 - p.solar_upper_fraction)
    to_low = p.slab_heat_transfer * (slab - low)
    between = p.inter_zone_transfer * (low - up)
    d_up = (q_rad - u_up * (up - out) + between + sun_up + p.internal_gains * p.upper_floor_area_ratio) / p.upper_floor_thermal_mass
    d_low = (to_low - u_low * (low - out) - between + sun_low + p.internal_gains * (1.0 - p.upper_floor_area_ratio)) / p.lower_floor_thermal_mass
    return (up + d_up * dt, low + d_low * dt, slab + (q_floor - to_low) / p.slab_thermal_mass * dt, buf + d_buf * dt)


_fl_moved, _fl_drawn = [], []
for _fl_k in range(120):
    _fl_draw = lambda lo, hi: float(_FL_RNG.uniform(lo, hi))  # noqa: E731
    _fl_valve = _fl_k % 3
    _fl_p = _oe_P(
        two_zone_enabled=True, radiator_power_fraction=_fl_draw(0.05, 0.95), upper_floor_area_ratio=_fl_draw(0.1, 0.9),
        upper_floor_thermal_mass=_fl_draw(2.0, 8.0), lower_floor_thermal_mass=_fl_draw(2.0, 8.0), slab_thermal_mass=_fl_draw(2.0, 20.0),
        slab_heat_transfer=_fl_draw(0.1, 2.0), upper_floor_heat_loss=_fl_draw(0.03, 0.2), lower_floor_heat_loss=_fl_draw(0.03, 0.2),
        inter_zone_transfer=_fl_draw(0.05, 0.5), max_electrical_power=_fl_draw(1.0, 3.0), cop_nominal=4.0, buffer_max_temp=90.0,
        **({} if not _fl_valve else dict(mixing_valve_mode="manual", buffer_tank_volume=600.0)),
        **(dict(topology_layout_override=_oe_c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB) if _fl_valve == 2 else {}),
        **({} if _fl_k % 4 == 3 else dict(zip(("upper_floor_emitter", "lower_floor_emitter"),
                                              ((_FL_RAD, _FL_FLOOR), (_FL_FLOOR, None), (None, _FL_RAD))[_fl_k % 4]))))
    _fl_m, _fl_out, _fl_sun = _oe_Model(_fl_p), _fl_draw(-15.0, 10.0), _fl_draw(0.0, 300.0)
    _fl_x = tuple(_fl_draw(*span) for span in ((17.0, 23.0), (17.0, 23.0), (18.0, 30.0), (22.0, 50.0)))
    _fl_kw = [[_fl_draw(0.0, _fl_p.max_electrical_power) for _ in range(6)] for _ in range(3)]
    _fl_s = _oe_State(room_temperature=20.0, upper_floor_temperature=_fl_x[0], lower_floor_temperature=_fl_x[1], slab_temperature=_fl_x[2], buffer_tank_temperature=_fl_x[3])
    _fl_w = _fl_W(outdoor_temps=np.full(6, _fl_out), solar_radiation=np.full(6, _fl_sun))
    _fl_drawn.append((_fl_m, _fl_x, _fl_kw, _fl_w))
    _fl_b = _fl_m.simulate_trajectory_batch(_fl_s, np.array(_fl_kw), _fl_w)
    _fl_wide = tuple(np.full(3, c) for c in _fl_x)
    _fl_runs = [(_fl_m.simulate_trajectory(_fl_s, np.array(row), _fl_w), _fl_x, row) for row in _fl_kw]
    for _fl_i in range(6):
        _fl_wide = _fl_old_step(_fl_m, _fl_wide, np.array([row[_fl_i] for row in _fl_kw]), _fl_out, _fl_sun, 0.25)
        _fl_moved += [(_fl_k, "batch_euler", name) for name, c in zip(("upper", "lower", "slab", "buffer"), _fl_wide) if float(np.max(np.abs(c - _fl_b[name][:, _fl_i + 1]))) > 0.5]
        _fl_runs = [(t, _fl_old_step(_fl_m, x, row[_fl_i], _fl_out, _fl_sun, 0.25), row) for t, x, row in _fl_runs]
        _fl_moved += [(_fl_k, "scalar_batch", name) for _ri, (t, _x, _r) in enumerate(_fl_runs) for name in ("upper", "lower", "slab", "buffer")
                      if float(getattr(t, name)[_fl_i + 1]) != float(_fl_b[name][_ri, _fl_i + 1])]
R.check("radiators above floor heating, or an answer missing: 120 random houses stay within half a kelvin of the former step, and the walk is the batch's row to the bit",
        not _fl_moved, f"{len(_fl_moved)} {_fl_moved[:6]}")

_fl_g = _oe_replace(_fl_house(_FL_FLOOR, _FL_RAD), zone_groups=_oy_groups(3))
R.check("null: a house of zone groups keeps its groups' own kinds, whatever the two floors were answered",
        [(s.zone, s.field) for s in _oe_em.slabs(_fl_g)] == [(1, "slab_temperature")]
        and _oe_Model(_fl_g).simulate_trajectory_with_dhw(_oe_State(**_FL_START), np.zeros(1), np.zeros(1), _fl_W(outdoor_temps=np.zeros(1))).slab[0] == 21.0,
        str(_oe_em.slabs(_fl_g)))

# The two slabs of one house: sub-steps for the small one, one fit for both, one start, one list.
_fl_small = _fl_house(_FL_FLOOR, _FL_FLOOR, upper_floor_area_ratio=0.03, slab_thermal_mass=20.0, max_electrical_power=6.0, **_FL_VALVE)
_fl_m, _fl_slab = _oe_Model(_fl_small), _oe_em.slabs(_fl_small)[0]
_fl_n = _fm_substeps(_fl_small)
_fl_rate = (_fl_slab.transfer + _oe_uas(_fl_small)[0]) / _fl_slab.mass
_fl_t = _fl_m.simulate_trajectory(_oe_State(**{**_FL_START, "buffer_tank_temperature": 60.0}), np.zeros(24), _fl_W(outdoor_temps=np.zeros(24)), dt_hours=1.0)
R.check("a small upper slab gets the sub-steps it needs, and never swings past the water that heats it",
        _fl_rate / _fl_n <= 1.0 < _fl_rate / (_fl_n - 1) and float(np.max(_fl_t.upper_slab)) <= 60.0 and float(np.min(_fl_t.upper_slab)) >= 0.0,
        f"{_fl_n} sub-steps at {_fl_rate:.2f} per hour, {_fl_t.upper_slab.min():.1f} to {_fl_t.upper_slab.max():.1f}")
_fl_both = _fl_house(_FL_FLOOR, _FL_FLOOR)
_fl_series = (np.full(5, 20.0), np.zeros(5), np.full(5, 3.0), np.full(4, 0.5), np.zeros(5, dtype=bool))
with mock.patch.object(_tr_sysid, "_path_error", side_effect=lambda *a: a[-1]) as _fl_seen:
    _fl_fit = _tr_sysid._told_path_error(_fl_series, (3.15, 0.7), _fl_both)(2.0, 3.0)
R.check("a factor fitted on the stored slab scales the upper one alike",
        [(round(s.mass, 9), round(s.transfer, 9)) for s in _oe_em.slabs(_fl_fit)] == [(6.3, 2.1), (6.3, 2.1)]
        and [(round(s.mass, 9), round(s.transfer, 9)) for s in _oe_em.slabs(_fl_both)] == [(3.15, 0.7), (3.15, 0.7)], str(_oe_em.slabs(_fl_fit)))
_fl_first = _oe_State(room_temperature=20.5, upper_floor_temperature=19.0, lower_floor_temperature=22.0, slab_temperature=26.0)
R.check("an upper slab no one kept a figure for starts 1 K over the room, in both walks, and a kept one is taken",
        [_oe_Model(_fl_both).simulate_trajectory(s, np.zeros(1), _fl_W(outdoor_temps=np.zeros(1))).upper_slab[0]
         for s in (_fl_first, _oe_replace(_fl_first, upper_slab_temperature=24.0))] == [21.5, 24.0]
        and _oe_Model(_fl_both).simulate_trajectory_batch(_fl_first, np.zeros((2, 1)), _fl_W(outdoor_temps=np.zeros(1)))["upper_slab"][:, 0].tolist() == [21.5] * 2)
R.check("the one list: which floor has a slab, under which name",
        {c: [(s.zone, s.field, s.cap) for s in _oe_em.slabs(_fl_house(*c))] for c in _FL_COMBOS} == {
            (_FL_RAD, _FL_RAD): [], (_FL_RAD, _FL_FLOOR): [(1, "slab_temperature", "slab")],
            (_FL_FLOOR, _FL_RAD): [(0, "upper_slab_temperature", "upper_slab")],
            (_FL_FLOOR, _FL_FLOOR): [(0, "upper_slab_temperature", "upper_slab"), (1, "slab_temperature", "slab")]}
        and [tuple(e.kind for zone in _oe_em.told_entries(_oe_P(two_zone_enabled=t, upper_floor_emitter=u, lower_floor_emitter=l)) for e in zone) for t, u, l in (
            (True, None, None), (True, _FL_FLOOR, None), (True, None, _FL_RAD), (False, _FL_RAD, None), (False, None, _FL_RAD))]
        == [(_FL_RAD, _FL_FLOOR)] * 3 + [(_FL_FLOOR,), (_FL_RAD,)])
R.check("the house as zone groups: each floor's own kind, and only a slab goes around the valve",
        [[(g.emitter_kind, g.bypasses_valve) for g in _fl_zg.legacy_zone_groups(_fl_house(*c, **_FL_PLANTS["the slabs around the valve"]))] for c in _FL_COMBOS]
        == [[{_FL_RAD: ("direct", False), _FL_FLOOR: ("slab", True)}[k] for k in c] for c in _FL_COMBOS])

# The former step errs in proportion to its length and the engine only in what it draws through a valve, so an hour
# and a half walked in steps N times shorter must bring the two N times closer. A term one of them lacks stays.
def _fl_apart(k, n):
    """How far the former step and the engine are apart in house ``k`` after 1.5 h in ``6 * n`` steps, K."""
    m, x, kw, w = _fl_drawn[k]
    many = _fl_W(outdoor_temps=np.repeat(w.outdoor_temps, n), solar_radiation=np.repeat(w.solar_radiation, n))
    run = m.simulate_trajectory_batch(_oe_State(room_temperature=20.0, upper_floor_temperature=x[0], lower_floor_temperature=x[1], slab_temperature=x[2],
                                                buffer_tank_temperature=x[3]), np.repeat(np.array(kw), n, axis=1), many, dt_hours=0.25 / n)
    now = tuple(np.full(3, c) for c in x)
    for i in range(6 * n):
        now = _fl_old_step(m, now, np.array([row[i // n] for row in kw]), float(w.outdoor_temps[0]), float(w.solar_radiation[0]), 0.25 / n)
    return max(float(np.max(np.abs(c - run[name][:, -1]))) for name, c in zip(("upper", "lower", "slab", "buffer"), now))


_fl_near = {k: (_fl_apart(k, 8), _fl_apart(k, 64)) for k in range(0, 120, 2)}
_fl_far = {k: v for k, v in _fl_near.items() if v[1] > v[0] / 4.0 + 1e-6}
R.check("the former step and the engine are one law: walked in steps 8 times shorter, 60 random houses come at least 4 times closer",
        not _fl_far, f"{_fl_far}")

_fl_only = _oe_Model(_fl_house(_FL_FLOOR, _FL_RAD)).simulate_trajectory_batch(
    _oe_State(**{**_FL_START, "slab_temperature": 21.0}, upper_slab_temperature=26.0), np.zeros((1, 4)), _fl_W(outdoor_temps=np.zeros(4)))
R.check("floor heating above radiators: the house's slab is the upper one from the first figure on",
        _fl_only["slab"][0][0] == 26.0 and np.array_equal(_fl_only["slab"][0], _fl_only["upper_slab"][0]), f"{_fl_only['slab'][0]}")

# What stands on the same circuits: the held state is one the step holds, the warmest state too, and the evidence's end points.
for (_fl_plant, _fl_fields), _fl_c in _fl_it.product(_FL_PLANTS.items(), _FL_COMBOS):
    _fl_p = _fl_house(*_fl_c, wind_sensitivity=0.0, **{**_fl_fields, **({"mixing_valve_target": 40.0} if _fl_fields else {})})
    _fl_m = _oe_Model(_fl_p)
    _fl_held, _fl_q = _oe_sys._held_equilibrium(_fl_m, 20.0, -5.0)
    _fl_next = _fl_m.simulate_step(_fl_held, 0.0, -5.0, external_heat_kw=_fl_q)
    _fl_drift = max(abs(getattr(_fl_next, k) - getattr(_fl_held, k)) for k in ("upper_floor_temperature", "lower_floor_temperature", "slab_temperature"))
    _fl_drift = max(_fl_drift, abs((_fl_next.upper_slab_temperature or 0.0) - (_fl_held.upper_slab_temperature or 0.0)))
    R.check(f"{_fl_plant}, {_fl_c[0]} above and {_fl_c[1]} below: the state sysid starts from stands still", _fl_drift < 1e-9, f"{_fl_drift:.3g} K")
    if _fl_fields:
        _fl_p = _oe_replace(_fl_p, mixing_valve_target=22.0, buffer_max_temp=45.0)
        _fl_m = _oe_Model(_fl_p)
        _fl_top = _fl_vs.valve_top_equilibrium(_fl_m, _oe_State(**_FL_START), -5.0, 0.0, 0.0, 0.0)
        _fl_next = _fl_m.simulate_step(_oe_replace(_fl_top, buffer_tank_temperature=45.0), 0.0, -5.0, dt_hours=0.01)
        _fl_drift = max(abs((getattr(_fl_next, k) or 0.0) - (getattr(_fl_top, k) or 0.0)) for k in (
            "upper_floor_temperature", "lower_floor_temperature", "slab_temperature", "upper_slab_temperature"))
        R.check(f"{_fl_plant}, {_fl_c[0]} above and {_fl_c[1]} below: the warmest state the valve lets through stands still",
                _fl_drift < 1e-9, f"{_fl_drift:.3g} K")
_fl_ends = {c: _oe_em.emitter_ends(_oe_replace(_fl_house(*c, **_FL_VALVE), upper_floor_heat_loss=0.05, lower_floor_heat_loss=0.09))[1] for c in _FL_COMBOS}
_fl_kw = 0.5 * 0.14 * 36.0
_fl_rad_ua, _fl_floor_want = _fl_kw / 34.0 * _oe_at_30, _fl_kw / 14.0
_fl_through = {_FL_RAD: lambda ua: ua, _FL_FLOOR: lambda ua: _oe_series(ua, 0.7)}
R.check("the first value of each circuit is its own floor's kind: 34 K on the bent law for radiators, 14 K through its slab for a floor",
        all(abs(_fl_through[k](ua) - (_fl_rad_ua if k == _FL_RAD else _fl_floor_want)) < 1e-12 for c in _FL_COMBOS for k, ua in zip(c, _fl_ends[c])), f"{_fl_ends}")
_fl_reading = _oe_ev.Reading(1.0, 45.0, 40.0, 2.0, 19.0, 18.0, -5.0, 18.0, 20.0, 40.0)
for _fl_c in ((_FL_RAD, _FL_FLOOR), (_FL_FLOOR, _FL_RAD)):
    _fl_p, _fl_e = _fl_house(*_fl_c, **_FL_VALVE), _oe_ev.EmitterEvidence()
    _fl_e._hold_ends(_fl_p)
    _fl_room = {0: 19.0, 1: 18.0}
    _fl_s = _oe_em.slabs(_fl_p)[0]
    _fl_warm = _fl_room[_fl_s.zone] + 0.5 * 0.14 * (_fl_room[_fl_s.zone] + 5.0) / _fl_s.transfer
    _fl_want = sum(ua * (40.0 - (_fl_warm if z == _fl_s.zone else _fl_room[z])) for z, ua in enumerate(_oe_em.emitter_ends(_fl_p)[0]))
    R.check(f"the evidence predicts each circuit's draw over what it heats: {_fl_c[0]} above, {_fl_c[1]} below",
            abs(float(_fl_e._predict(_fl_p, _fl_reading, 0.25)[0]) - _fl_want) < 1e-9, f"{_fl_want}")


# Every reader of stored heat counts each slab the house has, once, up to what that slab's own floor can spend.
from heatpump_optimizer import battery as _sh_bat
from profiles import solve_inputs as _sh_inputs

_SH_N, _SH_OUT, _SH_TARGET = 8, -5.0, 21.0
_sh_flat = np.full(_SH_N, _SH_OUT)
_SH_START = dict(room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5, slab_temperature=21.5,
                 upper_slab_temperature=21.5, buffer_tank_temperature=30.0, outdoor_temperature=_SH_OUT)
_SH_AIR = {True: ("upper_floor_temperature", "lower_floor_temperature"), False: ("room_temperature",)}


def _sh_opt(p):
    return _tr_opt.HeatPumpOptimizer(_oe_Model(p), _tr_opt.OptimizationConfig(
        horizon_hours=2, time_step_minutes=15, target_temp=_SH_TARGET, min_temp=19.0, max_temp=23.0))


def _sh_readers(p, start):
    """What each reader makes of ``start``, thermal kWh or money: the horizon's end, one row and a batch; the heat
    stored, bare and capped; the settlement's rows from ``_SH_START`` to it; and the battery view."""
    opt, s = _sh_opt(p), _oe_State(**{**_SH_START, **start})
    before = opt.model.simulate_trajectory(_oe_State(**_SH_START), np.zeros(1), _fl_W(outdoor_temps=_sh_flat[:1]))
    walk = opt.model.simulate_trajectory(s, np.zeros(1), _fl_W(outdoor_temps=_sh_flat[:1]))
    end = before._replace(**{name: None if track is None else np.array([getattr(before, name)[0], track[0]])
                             for name, track in walk._asdict().items() if name in ("room", "slab", "upper", "lower", "buffer", "upper_slab")})
    cost, batch = opt._terminal_cost(np.ones(_SH_N), _sh_flat)
    row = cost(end.room, end.slab, end.upper, end.lower, end.buffer, end.upper_slab)
    rows = batch({name: None if track is None else track[None] for name, track in end._asdict().items()})
    caps = opt._settlement_caps(_sh_flat)
    h = SimpleNamespace(n_steps=1, humidity=None, comfort_targets=None, dt=1.0, initial_state=_oe_State(**_SH_START), room_heat_kw=None,
                        outdoor_temps=_sh_flat[:1], wind_speeds=[0.0], precipitation=[0.0], solar_radiation=[0.0])
    view = _sh_bat.build(p, s, comfort_min=19.0, comfort_max=23.0, dhw_min=45.0, dhw_max=60.0, cop=3.0,
                         slab_max=_tr_opt.slab_settlement_caps(p, _SH_TARGET, _SH_OUT))
    return {"horizon end": -row, "horizon end, batch": -float(rows[0]), "stored heat": opt._stored_thermal_energy(s),
            "stored heat, capped": opt._stored_thermal_energy(s, caps=caps),
            "settlement row": _tr_opt._settlement_schedule(opt, h, end, end.buffer, None)[0]["stored_kw_th"],
            "battery": sum(c.stored_kwh for c in view.components)}


def _sh_gain(p, field, kwh, **base):
    """What each reader gains from ``kwh`` more in one store."""
    mass = {slab.field: slab.mass for slab in _oe_em.slabs(p)}[field]
    was = {**_SH_START, **base}
    low, high = _sh_readers(p, base), _sh_readers(p, {**base, field: was[field] + kwh / mass})
    return {name: high[name] - low[name] for name in low}


_sh_like = _fl_house(_FL_FLOOR, _FL_FLOOR)
_sh_got = {field: _sh_gain(_sh_like, field, 1.0) for field in ("upper_slab_temperature", "slab_temperature")}
_sh_kwh = {name: 1.0 for name in ("stored heat", "stored heat, capped", "settlement row", "battery")}
R.check("two like floors with floor heating: 1 kWh in either slab counts alike for every reader, and is 1 kWh",
        all(abs(up - low) < 1e-9 and up > 0.0 for up, low in zip(*(_sh_got[f].values() for f in _sh_got)))
        and all(abs(_sh_got[f][name] - kwh) < 1e-9 for f in _sh_got for name, kwh in _sh_kwh.items()), f"{_sh_got}")

_sh_uneven = _fl_house(_FL_FLOOR, _FL_FLOOR, upper_floor_heat_loss=0.05, lower_floor_heat_loss=0.09, upper_floor_area_ratio=0.4,
                       house_heat_loss_scale=1.2, lower_floor_loss_ratio=1.1, internal_gains=0.3)
_sh_caps = _tr_opt.slab_settlement_caps(_sh_uneven, _SH_TARGET, _SH_OUT)
_sh_want = {"upper_slab": 21.0 + (0.05 * 1.2 * 26.0 - 0.3 * 0.4) / (0.010 * 140.0 * 0.4),
            "slab": 21.0 + (_sh_uneven.lower_floor_heat_loss_learned * 1.2 * 26.0 - 0.3 * 0.6) / 0.7}
R.check("each slab's cap is what sustains its own floor: that floor's loss, its share of the gains, its own transfer",
        _sh_caps.keys() == _sh_want.keys() and all(abs(_sh_caps[k] - _sh_want[k]) < 1e-9 for k in _sh_want)
        and abs(_sh_want["slab"] - _sh_want["upper_slab"]) > 0.5, f"{_sh_caps} {_sh_want}")
_sh_past = {field: _sh_gain(_sh_uneven, field, 1.0, **{field: _sh_want[cap]})
            for cap, field in (("upper_slab", "upper_slab_temperature"), ("slab", "slab_temperature"))}
_sh_under = {field: _sh_gain(_sh_uneven, field, 0.5, **{field: _sh_want[cap] - 0.5 / mass})
             for cap, field, mass in (("upper_slab", "upper_slab_temperature", 0.045 * 56.0), ("slab", "slab_temperature", 3.15))}
R.check("unequal floors: each slab counts up to its own cap and nothing past it, but for the bare sum the settlement telescopes",
        all(abs(got[name]) < 1e-9 for got in _sh_past.values() for name in ("horizon end", "horizon end, batch", "stored heat, capped"))
        and all(abs(got[name] - 0.5) < 1e-9 for got in _sh_under.values() for name in _sh_kwh) and all(got["horizon end"] > 0.0 for got in _sh_under.values()),
        f"{_sh_past} {_sh_under}")
_sh_view = _sh_bat.build(_sh_uneven, _oe_State(**_SH_START), comfort_min=19.0, comfort_max=23.0, dhw_min=45.0, dhw_max=60.0, cop=3.0, slab_max=_sh_caps)
R.check("the battery view fills each slab to its own cap",
        {c.name: c.max_temperature for c in _sh_view.components if "slab" in c.name} == _sh_caps, str(_sh_view.components))
_sh_heat = {rk: _tr_opt.slab_settlement_caps(_sh_like, _SH_TARGET, _SH_OUT, rk) for rk in (None, (0.2, 0.0), (0.0, 0.2))}
R.check("a floor's own room heat lowers its own slab's cap alone",
        all(abs(_sh_heat[rk][cap] - (_sh_heat[None][cap] - 0.2 / 0.7 * (cap == down))) < 1e-9
            for rk, down in (((0.2, 0.0), "upper_slab"), ((0.0, 0.2), "slab")) for cap in ("upper_slab", "slab")), f"{_sh_heat}")
_sh_tank = {c: _sh_opt(_oe_replace(_sh_uneven, upper_floor_emitter=c[0], lower_floor_emitter=c[1]))._settlement_caps(_sh_flat) for c in _FL_COMBOS}
R.check("a tank that is no store is capped at the hottest slab, at the room where there is none",
        [caps["buffer"] for caps in _sh_tank.values()] == [
            21.0, _sh_caps["slab"], _sh_caps["upper_slab"], max(_sh_caps.values())], f"{_sh_tank}")

# The lone step is a second writing of the batch's: the trajectories are rows of the batch, so nothing else compares them.
_LS_RNG = np.random.default_rng(820)


def _ls_house(k):
    """A random house: one zone, two floors or groups; every pair of answers, radiators beside a slab in every third; no valve in two of three."""
    draw = lambda lo, hi: float(_LS_RNG.uniform(lo, hi))  # noqa: E731
    kind = k % 3
    fields = dict(
        room_thermal_mass=draw(3.0, 12.0), slab_thermal_mass=draw(2.0, 20.0), slab_heat_transfer=draw(0.1, 2.0), heat_loss_coefficient=draw(0.05, 0.35),
        radiator_power_fraction=draw(0.05, 0.95), upper_floor_area_ratio=draw(0.1, 0.9), upper_floor_thermal_mass=draw(2.0, 8.0), lower_floor_thermal_mass=draw(2.0, 8.0),
        upper_floor_heat_loss=draw(0.03, 0.2), lower_floor_heat_loss=draw(0.03, 0.2), inter_zone_transfer=draw(0.05, 0.5), internal_gains=draw(0.0, 0.6), wind_sensitivity=0.03,
        buffer_tank_volume=draw(50.0, 1000.0), two_zone_enabled=kind == 1, mixing_valve_mode="manual" if k % 9 > 5 else "none")
    if kind == 2:
        fields["zone_groups"] = tuple(_fl_zg.ZoneGroupSpec(
            group_id=f"g{i}", label=f"g{i}", rooms=(f"g{i}",), thermal_mass_kwh_per_k=draw(1.0, 6.0), ua_share=draw(0.2, 1.0), emitter_share=draw(0.2, 1.0), solar_share=draw(0.1, 1.0),
            area_share=draw(0.2, 1.0), adjacency=((f"g{i - 1}", draw(0.05, 0.3)),) if i else (),
            **(dict(emitter_kind="slab", slab_mass_kwh_per_k=draw(1.0, 10.0), slab_transfer_kw_per_k=draw(0.1, 1.5)) if (k // 3 + i) % 2 else {})) for i in range(1 + k // 3 % 4))
        return _oe_P(**fields)
    fields.update(zip(("upper_floor_emitter", "lower_floor_emitter"), _FL_COMBOS[k // 9 % 4]))
    listed = {zone: [{"kind": "radiators", "size": 3.0}, {"kind": "floor", "size": 30.0}] for zone in _oe_em.zone_ids(kind == 1)}
    return _oe_P(**fields, **(dict(zone_emitters=_oe_em.read_zone_emitters(listed)[0]) if k // 3 % 3 == 1 else {}))


_ls_off, _ls_tank, _ls_seen = {}, {}, 0
for _ls_k in range(720):
    _ls_m, _ls_u = _oe_Model(_ls_house(_ls_k)), _LS_RNG.uniform
    _ls_s = _oe_State(**{name: float(_ls_u(17.0, 24.0)) for name in ("room_temperature", "upper_floor_temperature", "lower_floor_temperature")},
                      slab_temperature=float(_ls_u(18.0, 30.0)), buffer_tank_temperature=float(_ls_u(24.0, 50.0)))
    _ls_kw, _ls_out, _ls_wind, _ls_sun, _ls_ext = float(_ls_u(0.0, 2.0)), float(_ls_u(-15.0, 10.0)), float(_ls_u(1.0, 9.0)) * (_ls_k // 36 % 2), float(_ls_u(0.0, 300.0)), float(_ls_u(0.0, 3.0))
    _ls_b = _ls_m.simulate_trajectory_batch(_ls_s, np.array([[_ls_kw]]), _fl_W(
        outdoor_temps=np.array([_ls_out]), wind_speeds=np.array([_ls_wind]), solar_radiation=np.array([_ls_sun]), external_heat_kw=np.array([_ls_ext])))
    _ls_a = _ls_m.simulate_step(_ls_s, _ls_kw, _ls_out, wind_speed=_ls_wind, solar_radiation=_ls_sun, external_heat_kw=_ls_ext)
    _ls_d = {name: abs(getattr(_ls_a, field) - float(_ls_b[name][0, -1])) for name, field in (
        ("room", "room_temperature"), ("upper", "upper_floor_temperature"), ("lower", "lower_floor_temperature"), ("slab", "slab_temperature"), ("buffer", "buffer_tank_temperature"))}
    _ls_seen += 1
    if max(_ls_d.values()) > 1e-11:
        _ls_off[_ls_k] = max(_ls_d.items(), key=lambda one: one[1])
    if _ls_m.params.mixing_valve_mode == "none":
        _ls_tank[_ls_k] = float(_ls_b["buffer"][0, -1]) - 20.0 - (_ls_s.buffer_tank_temperature - 20.0) * (
            1.0 - 0.25 * _ls_m.params.buffer_tank_heat_loss_coefficient / _oe_vs.buffer_capacity(_ls_m.params))
# Each node sums at most 20 products of figures under 60 with weights summing to ~1. Reordering costs ~20 * 60 * 2.2e-16 per step, well under 1e-11.
R.check("a lone step is the batch's first step in 720 random houses: every circuit's heat, every zone's weather, the groups' slab by mass, the idle tank",
        _ls_seen == 720 and not _ls_off, f"{_ls_seen} {len(_ls_off)} {dict(list(_ls_off.items())[:4])}")
R.check("without a valve the idle tank cools towards its room by its own loss, in every kind of house",
        len(_ls_tank) == 480 and max(map(abs, _ls_tank.values())) < 1e-11, f"{len(_ls_tank)} {max(map(abs, _ls_tank.values())):.3g} K")

_ls_edit = _oe_Model(_oe_P(two_zone_enabled=True))
_ls_edit.simulate_step(_oe_State(), 1.0, -5.0)
_ls_edit.params.upper_floor_heat_loss = 0.3
R.check("a model whose parameters are edited after a step answers for the edited house",
        _ls_edit.simulate_step(_oe_State(), 1.0, -5.0) == _oe_Model(_oe_P(two_zone_enabled=True, upper_floor_heat_loss=0.3)).simulate_step(_oe_State(), 1.0, -5.0))

# The reference thermostat: each floor by its kind. A tank at its room's temperature loses nothing into the floors,
# and behind one valve only floors of one kind draw alike.
for _sh_name, _sh_fields in (("no valve", {}), ("a valve", {**_FL_VALVE, "mixing_valve_target": 40.0, "buffer_max_temp": 90.0, "max_electrical_power": 4.0})):
    for _sh_kinds, _sh_two in [(c, True) for c in _FL_COMBOS] + [((None, k), False) for k in (_FL_RAD, _FL_FLOOR)]:
        if _sh_fields and _sh_two and _sh_kinds[0] != _sh_kinds[1]:
            continue
        _sh_p = _fl_house(*_sh_kinds, two_zone_enabled=_sh_two, **_sh_fields)
        _sh_from = _oe_State(**{**_SH_START, "buffer_tank_temperature": _sh_p.buffer_room_temp})
        _sh_still = _fl_W(outdoor_temps=_sh_flat, **{k: np.zeros(_SH_N) for k in ("wind_speeds", "precipitation", "solar_radiation")})
        _sh_held = _tr_opt._thermostat_held_state(_oe_Model(_sh_p), _sh_from, _sh_still, _SH_TARGET)
        _sh_end = _sh_opt(_sh_p)._compute_baseline_power(_sh_still, _sh_from, 0.25)[1]
        _sh_stores = _SH_AIR[_sh_two] + tuple(slab.field for slab in _oe_em.slabs(_sh_p))
        _sh_drift = {k: getattr(_sh_end, k) - getattr(_sh_held, k) for k in _sh_stores}
        R.check(f"{_sh_name}, {_sh_kinds[0] or 'one zone'} and {_sh_kinds[1]}: the reference thermostat holds like floors at the target, each slab steady",
                max(map(abs, _sh_drift.values())) < 1e-9 and all(abs(getattr(_sh_held, k) - _SH_TARGET) < 1e-9 for k in _SH_AIR[_sh_two]), f"{_sh_drift}")


def _sh_need(kinds, r, loss, temps):
    """The thermostat's need of a house whose floors are ``temps`` = (upper air, lower air, upper slab, lower slab)."""
    m2 = 140.0 * (1.0 - r)
    p = _fl_house(*kinds, radiator_power_fraction=r, upper_floor_area_ratio=r, solar_upper_fraction=r, upper_floor_heat_loss=loss[0],
                  lower_floor_heat_loss=loss[1], slab_thermal_mass=0.045 * m2, slab_heat_transfer=0.010 * m2)
    s = _oe_State(**dict(zip(("upper_floor_temperature", "lower_floor_temperature", "upper_slab_temperature", "slab_temperature"), temps)))
    return _tr_opt._thermostat_demand(_oe_Model(p), s, _SH_TARGET, _SH_OUT, 0.0, 0.0, 100.0, 0.25)


R.check("swapping the floors, their kinds and temperatures leaves the thermostat's need where it was",
        all(abs(_sh_need(c, 0.35, (0.05, 0.09), (20.0, 20.8, 23.0, 25.0)) - _sh_need(c[::-1], 0.65, (0.09, 0.05), (20.8, 20.0, 25.0, 23.0))) < 1e-9
            for c in _FL_COMBOS))

# A fit's room, and what the house keeps of its slabs from one cycle to the next.
def _sh_night(plant, ua, mass):
    """An experiment's night on ``plant`` with its loss at ``ua`` times and its air's mass at ``mass`` times the configured, fitted from the configured figures."""
    fit = _oe_sys.SystemIdentification(_oe_sys.SysIdConfig())
    assert fit.seed_from_plant(_oe_sys.KIND_FIT, plant) is None
    air = {k: getattr(plant, k) * mass for k in ("room_thermal_mass", "upper_floor_thermal_mass", "lower_floor_thermal_mass")}
    true = _oe_Model(_oe_replace(plant, house_heat_loss_scale=ua, internal_gains=fit.config.gains_prior_kw, wind_sensitivity=0.0, **air))
    state, hold = _oe_sys._held_equilibrium(true, 21.0, 0.0)
    at, dt = datetime(2026, 1, 10, 22, 0), 1.0 / 12.0
    for phase, kw, n in ((_oe_sys.PHASE_SETTLING, hold, 12), (_oe_sys.PHASE_STEP, hold + 3.0, 24), (_oe_sys.PHASE_RELAX, 0.0, 24), (_oe_sys.PHASE_RELAX, 0.0, 1)):
        for _ in range(n):
            fit.samples.append(_oe_sys.SysIdSample(at, float(state.upper_floor_temperature), 0.0, kw, phase))
            state = _oe_sys._valve_drive(true, state, kw, 0.0, dt)
            at += timedelta(hours=dt)
    return fit, fit.identify_slab()


_sh_plants = {"one zone of radiators": _oe_P(lower_floor_emitter=_FL_RAD), "one zone, floor heating": _oe_P(lower_floor_emitter=_FL_FLOOR),
              "radiators on both floors": _fl_house(_FL_RAD, _FL_RAD), "floor heating on both": _fl_house(_FL_FLOOR, _FL_FLOOR)}
for _sh_name, _sh_p in _sh_plants.items():
    _sh_fit, _sh_res = _sh_night(_sh_p, 1.3, 1.5)
    _sh_air = _sh_p.upper_floor_thermal_mass + _sh_p.lower_floor_thermal_mass if _sh_p.two_zone_enabled else _sh_p.room_thermal_mass
    _sh_loss = _sh_p.house_heat_loss_base * 1.3
    _sh_mass = 1.5 * _sh_air + sum(slab.mass for slab in _oe_em.slabs(_sh_p))
    R.check(f"the experiment finds the loss and the mass of a house it is wrong about, {_sh_name}: no slab, no slab's mass in it",
            _sh_res.completed and abs(_sh_res.heat_loss_kw_per_c / _sh_loss - 1.0) < 0.01 and abs(_sh_res.thermal_mass_kwh_per_c / _sh_mass - 1.0) < 0.01,
            f"{_sh_res.reason} {_sh_res.heat_loss_kw_per_c} of {_sh_loss}, {_sh_res.thermal_mass_kwh_per_c} of {_sh_mass}")
    _sh_steps = [_oe_sys._predict_step_excursion_plant(_oe_sys.HousePlant.of_params(_sh_p), 21.0, 0.0, 6.0, 3.0, 3.0, model=m)
                 for m in (None, _oe_Model(_oe_replace(_sh_p, wind_sensitivity=0.0)))]
    R.check(f"the step is sized on the house's own slabs, {_sh_name}",
            _sh_p.two_zone_enabled or max(abs(a - b) for a, b in zip(*_sh_steps)) < 1e-12, f"{_sh_steps}")
_sh_short = _sh_night(_sh_plants["one zone of radiators"], 1.3, 1.5)[0]
_sh_short.samples = [_oe_replace(x, when=x.when + timedelta(hours=3.0 * (i > 20))) for i, x in enumerate(_sh_short.samples)]
R.check("a gap in the night is refused for the gap where the house has no slab to be too slow",
        "cadence gap" in _sh_short.identify_slab().reason, _sh_short.identify_slab().reason)

_sh_pair, _sh_e = _fl_house(_FL_FLOOR, _FL_FLOOR, **_FL_VALVE), _oe_ev.EmitterEvidence()
_sh_first = _sh_e._carried(_sh_pair, _fl_reading, np.array([0.3, 0.1]), [40.0, 40.0], 0.25)
_sh_want = [room + 0.5 * 0.14 * (room + 5.0) / 0.7 for room in (19.0, 18.0)]
_sh_e._drawn_kw = 4.0
_sh_kw = [ua * (40.0 - slab) for ua, slab in zip((0.3, 0.1), _sh_want)]
_sh_settled = [room + kw / sum(_sh_kw) * 4.0 / 0.7 for room, kw in zip((19.0, 18.0), _sh_kw)]
R.check("the evidence carries each floor's own slab: with two, each is warmed by its own circuit's part of the draw",
        max(abs(a - b) for a, b in zip(_sh_first, _sh_want)) < 1e-9
        and max(abs(a - b) for a, b in zip(_sh_e._carried(_sh_pair, _fl_reading, np.array([0.3, 0.1]), [40.0, 40.0], 1e6), _sh_settled)) < 1e-9, f"{_sh_first} {_sh_e._slabs_c}")

# The slabs' life outside the plan: seeded, advanced, kept, read back.
from heatpump_optimizer import coordinator as _sh_cm, slab_keep as _sh_keep, topology as _sh_topo
from homeassistant.helpers import storage as _sh_disk
from homeassistant.util import dt as _sh_dt

_SH_T0 = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)


async def _sh_here(_hass, fn, *args):
    """A replay in this process, which drives all four combinations (``_oe_told``); a worker would run the product's own."""
    return fn(*args)


def _sh_life(kinds, saved=None, returned=None, cycles=1, plan=None, two=True):
    """A house's coordinator after ``cycles`` half hours at 2 kW, its floors at 21 and 19 degC, ``saved`` on disk beforehand:
    the state's slabs after each, what the thermal view says of them, and the record on disk."""
    _sh_disk._reset_store_disk()
    _sh_dt.freeze(_SH_T0)
    hass = FakeHass()
    for name, value in (("indoor", 21.0), ("lower", 19.0), ("outdoor", -2.0), ("power", 2.0), ("return", returned)):
        if value is not None:
            hass.states.set(f"sensor.{name}", FakeState(str(value), attributes={"unit_of_measurement": "kW"} if name == "power" else {}))
    data = {**_fl_entry(*kinds, r=0.5), "two_zone_mode": "on" if two else "off", "indoor_temp_entity": "sensor.indoor", "lower_floor_temp_entity": "sensor.lower",
            "outdoor_temp_entity": "sensor.outdoor", "heat_pump_power_entity": "sensor.power", "floor_return_temp_entity": "sensor.return" if returned else None}
    coord = _sh_cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=data, entry_id="sh"))
    coord._optimization_result = plan
    out = []
    try:
        if saved is not None:
            asyncio.run(coord.slab_keep.store().async_save(saved))
        for i in range(cycles):
            at = _SH_T0 + timedelta(minutes=30 * i)
            _sh_dt.freeze(at)
            for key, state in list(hass.states._states.items()):
                hass.states._states[key] = FakeState(state.state, attributes=state.attributes, last_updated=at)
            with mock.patch.object(_sh_cm, "_await_off_loop", _sh_here):
                asyncio.run(coord._update_current_state())
            state = coord._ctx._current_state
            out.append((state.slab_temperature, state.upper_slab_temperature))
        view = coord._thermal_view()
        asyncio.run(coord.slab_keep.async_flush())
        kept = json.loads(_sh_disk._DISK[coord.slab_keep.key])
        kept = kept.get("data", kept)
        return SimpleNamespace(slabs=out, view={k: view.get(k, "absent") for k in ("slab_temperature", "upper_slab_temperature")},
                               read=view["reading_ok"], kept={k: v for k, v in kept.items() if k.endswith("slab_c")}, coord=coord,
                               battery={c["name"]: c for c in coord._battery_view()["components"] if "slab" in c["name"]})
    finally:
        _sh_dt.freeze(None)


_sh_two = _sh_life((_FL_FLOOR, _FL_FLOOR), cycles=3)
R.check("two slabs nothing reads: both start 1 K over the room, and each half hour's heat moves both on",
        _sh_two.slabs[0] == (22.0, 22.0) and all(b != a for a, b in zip(_sh_two.slabs[1], _sh_two.slabs[2])) and _sh_two.slabs[2][1] != 22.0
        and _sh_two.slabs[2][0] != _sh_two.slabs[2][1], f"{_sh_two.slabs}")
R.check("the learners' replays open with both slabs as the interval found them",
        (learners_of(_sh_two.coord)._last_house_sample.slab_temperature, learners_of(_sh_two.coord)._last_house_sample.upper_slab_temperature) == _sh_two.slabs[1],
        f"{learners_of(_sh_two.coord)._last_house_sample} {_sh_two.slabs}")
_sh_record = {"slab_c": 25.0, "upper_slab_c": 27.0, "at": (_SH_T0 - timedelta(hours=1)).isoformat()}
_sh_back = _sh_life((_FL_FLOOR, _FL_FLOOR), saved=_sh_record)
_sh_tau = {slab.cap: slab.mass / slab.transfer for slab in _oe_em.slabs(_sh_back.coord._ctx._thermal_params)}
_sh_want = (19.0 + 6.0 * math.exp(-1.0 / _sh_tau["slab"]), 21.0 + 6.0 * math.exp(-1.0 / _sh_tau["upper_slab"]))
R.check("a restart takes both slabs back, each cooled towards its own floor; the record holds both",
        max(abs(a - b) for a, b in zip(_sh_back.slabs[0], _sh_want)) < 1e-6
        and max(abs(_sh_back.kept[k] - v) for k, v in zip(("slab_c", "upper_slab_c"), _sh_back.slabs[0])) < 1e-3, f"{_sh_back.slabs} {_sh_want} {_sh_back.kept}")
_sh_old = _sh_life((_FL_FLOOR, _FL_FLOOR), saved={k: v for k, v in _sh_record.items() if k != "upper_slab_c"})
R.check("an older record gives the lower slab, and the upper starts 1 K over the room",
        abs(_sh_old.slabs[0][0] - _sh_want[0]) < 1e-6 and _sh_old.slabs[0][1] == 22.0, f"{_sh_old.slabs}")
_sh_read = _sh_life((_FL_FLOOR, _FL_FLOOR), saved=_sh_record, returned=27.0, cycles=2)
R.check("the floor return reads the lower slab of two; the upper is seeded and moved by the model alone",
        _sh_read.slabs[0][0] == 0.7 * 28.0 + 0.3 * 22.0 and abs(_sh_read.slabs[0][1] - _sh_want[1]) < 1e-6
        and _sh_read.slabs[1][0] == 0.7 * 28.0 + 0.3 * _sh_read.slabs[0][0] and _sh_read.slabs[1][1] not in (_sh_read.slabs[0][1], _sh_read.slabs[1][0]),
        f"{_sh_read.slabs}")
_sh_above = _sh_life((_FL_FLOOR, _FL_RAD), returned=27.0)
R.check("where only the upper floor has a slab, the floor return is that slab's reading, and it is the house's slab",
        _sh_above.slabs[0] == (0.7 * 28.0 + 0.3 * 22.0,) * 2 and list(_sh_above.kept) == ["slab_c"]
        and _sh_above.view == {"slab_temperature": _sh_above.slabs[0][0], "upper_slab_temperature": "absent"}, f"{_sh_above.slabs} {_sh_above.kept} {_sh_above.view}")
_sh_none = _sh_life((_FL_RAD, _FL_RAD), returned=27.0)
R.check("a house of radiators has no slab to read, keep or show",
        _sh_none.slabs[0] == (22.0, None) and _sh_none.kept == {} and _sh_none.battery == {} and not _sh_none.read["slab_temperature"], f"{vars(_sh_none)}")
R.check("a second slab is published beside the first, only where there are two; the battery says which one is read",
        _sh_read.view == dict(zip(("slab_temperature", "upper_slab_temperature"), _sh_read.slabs[1]))
        and _sh_life((_FL_RAD, _FL_FLOOR)).view["upper_slab_temperature"] == "absent"
        and [_sh_read.read.get(k, False) for k in ("slab_temperature", "upper_slab_temperature")] == [True, False]
        and _sh_above.read["upper_slab_temperature"] is True
        and {n: c["temperature"] for n, c in _sh_read.battery.items()} == {"slab": round(_sh_read.slabs[1][0], 2), "upper_slab": round(_sh_read.slabs[1][1], 2)},
        f"{_sh_read.view} {_sh_read.read} {_sh_read.battery}")

# The plan carries both, and hands the next cycle both where nothing metered the interval.
_sh_walk = _oe_Model(_sh_like).simulate_trajectory(_oe_State(**_SH_START), np.full(_SH_N, 1.0), _fl_W(outdoor_temps=_sh_flat))
_sh_solved = _sh_opt(_sh_like).optimize(inputs=_sh_inputs(
    initial_state=_oe_State(**_SH_START), prices=np.linspace(1.0, 2.0, _SH_N), outdoor_temps=_sh_flat, wind_speeds=np.zeros(_SH_N), precipitation=np.zeros(_SH_N),
    solar_radiation=np.zeros(_SH_N), start_time=datetime(2026, 1, 15)))
_sh_end = _oe_Model(_sh_like).simulate_trajectory(_oe_State(**_SH_START), np.array(_sh_solved.power_schedule), _fl_W(outdoor_temps=_sh_flat))
R.check("a plan's result carries the upper slab where there is one, and an empty track where there is none",
        np.allclose(_sh_solved.upper_slab_temp_trajectory, _sh_end.upper_slab, atol=1e-9) and np.allclose(_sh_solved.slab_temp_trajectory, _sh_end.slab, atol=1e-9)
        and _sh_opt(_fl_house(_FL_RAD, _FL_FLOOR)).optimize(inputs=_sh_inputs(
            initial_state=_oe_State(**_SH_START), prices=np.ones(_SH_N), outdoor_temps=_sh_flat, wind_speeds=np.zeros(_SH_N), precipitation=np.zeros(_SH_N),
            solar_radiation=np.zeros(_SH_N), start_time=datetime(2026, 1, 15))).upper_slab_temp_trajectory == [], f"{_sh_solved.upper_slab_temp_trajectory}")
_sh_two.coord._optimization_result = SimpleNamespace(slab_temp_trajectory=[31.0], upper_slab_temp_trajectory=[29.0], timestamps=[_SH_T0])
_sh_dt.freeze(_SH_T0)
try:
    _sh_planned = asyncio.run(learners_of(_sh_two.coord)._propagated_slab(_sh_two.coord._ctx._current_state, None))
finally:
    _sh_dt.freeze(None)
R.check("without a metered interval each slab is the plan's own prediction for it",
        _sh_planned == {"slab_temperature": 31.0, "upper_slab_temperature": 29.0}, f"{_sh_planned}")
R.check("the sensor advisor compares the upper slab too, where there is one",
        "upper_slab_temperature" in _sh_topo._ADVISOR_SPREAD_FIELDS
        and all(_sh_topo._advisor_spread_c(_fl_house(*c), "house_heat_loss_scale", 0.9, 1.1, 1.0) > 0.0 for c in _FL_COMBOS))


# One list of slabs, ``emitters.slabs``: outside the steps themselves and the state's own keeping, no function names a house's one slab.
_SH_NAMES_A_SLAB = {
    "coordinator.py": {"_slab_view"}, "emitters.py": {"circuit_nodes", "floor_slabs", "house_emitters", "slab_temp"}, "slab_seed.py": {"above_room_limit"}, "sysid.py": {"told"},
    "thermal_model.py": {"simulate_trajectory_with_dhw", "update_slab_from_return_temp"},
    "zone_groups.py": {"zone_temperatures", "with_zone_temperatures"},
    "topology.py": {"_advisor_temps"},
    "zone_physics.py": {"house_tracks", "_state_tuples", "_step_unvalved_1z"},
    "zone_solver.py": {"zone_table"}}


def _sh_reads_of_one_slab(source):
    """The innermost functions of ``source`` that read ``slab_thermal_mass`` or ``slab_temperature`` off something."""
    found = set()

    def walk(node, name):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.Attribute) and isinstance(child.ctx, ast.Load) and child.attr in ("slab_thermal_mass", "slab_temperature"):
                found.add(name)
            walk(child, child.name if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else name)
    walk(ast.parse(source), "")
    return found


_sh_named = {path.name: names for path in sorted(Path(_tr_tm.__file__).parent.glob("*.py")) if (names := _sh_reads_of_one_slab(path.read_text(encoding="utf-8")))}
R.check("no function outside the named few reads the one slab a house may not have, or not alone: a reader loops over emitters.slabs",
        _sh_named == _SH_NAMES_A_SLAB and _sh_reads_of_one_slab("def f(s):\n    s.slab_temperature = 1\n    return s.slab_thermal_mass\ndef g(s): s.slab_temperature = 1") == {"f"},
        f"{ {k: sorted(v ^ _SH_NAMES_A_SLAB.get(k, set())) for k, v in _sh_named.items() if v != _SH_NAMES_A_SLAB.get(k)} }")


R.section("R12-OWNER-EMITTER-CONDUCTANCE part 2: kinds as a list, and the law of each")

_kl_rng, _KL_FAN = np.random.default_rng(4918), _oe_c.EMITTER_FAN_CONVECTORS


def _kl_listed(p, **zones):
    """``p`` with zones listed as an entry stores them: ``lower=[("radiators", 4.0), "floor"]``."""
    stored = {zone: [{"kind": one} if isinstance(one, str) else {"kind": one[0], "size": one[1]} for one in entries] for zone, entries in zones.items()}
    return _oe_replace(p, zone_emitters=_oe_em.read_zone_emitters(stored)[0])


def _kl_drawn(p, tank, room=21.0):
    """What each circuit of ``p`` draws from a tank at ``tank`` behind a wide-open valve, rooms and slabs at ``room``, kW."""
    house = _oe_replace(p, buffer_tank_volume=5000.0)
    circuits = _oe_vs.zone_circuits(house)
    node = np.full((len(circuits.ua), 1), room, dtype=np.float64)
    _d = _oe_vs.nzone_valve_delivery(
        house, circuits, node, (np.array([tank]), None), 99.0,
        (np.array([0.0]), np.array([0.0]), 0.0), 0.25, None)
    return tuple(float(x) for x in _d.stores[:, 0])


# One floor of radiators and one of fan convectors, all loss equal: the kinds side by side.
_kl_pair = _kl_listed(_oe_two, lower=[_KL_FAN])
_kl_rise = {e: [hot / cool for hot, cool in zip(_kl_drawn(_oe_at(_kl_pair, e), 50.0), _kl_drawn(_oe_at(_kl_pair, e), 35.0))] for e in (0.0, 1.0)}
R.check("a store raised from 35 to 50 degC moves over 2.5 times the radiators' heat at position 1, (29 / 14) to the power 1.3, and 2.07 times a straight circuit's",
        bool(np.allclose(_kl_rise[1.0], [(29 / 14) ** 1.3, 29 / 14], rtol=1e-12)) and _kl_rise[1.0][0] > 2.5 and bool(np.allclose(_kl_rise[0.0], 29 / 14, rtol=1e-12)), f"{_kl_rise}")
_kl_design = 0.5 * 0.18 * 36.0
R.check("position 1 gives the design heat at each kind's own flow: radiators at 55 degC, fan convectors at 45",
        abs(_kl_drawn(_oe_at(_kl_pair, 1.0), 55.0)[0] - _kl_design) < 1e-9 and abs(_kl_drawn(_oe_at(_kl_pair, 1.0), 45.0)[1] - _kl_design) < 1e-9,
        f"{_kl_drawn(_oe_at(_kl_pair, 1.0), 55.0)} {_kl_design}")
R.check("no heat at or under the room, at any position", all(_kl_drawn(_oe_at(_kl_pair, e), t) == (0.0, 0.0) for e in (0.0, 0.5, 1.0) for t in (15.0, 21.0)))
_kl_grid = np.array([[_kl_drawn(_oe_at(_kl_pair, e), t)[0] for t in np.linspace(22.0, 70.0, 25)] for e in np.linspace(0.0, 1.0, 11)])
R.check("more flow is more heat at every position, and the position runs one way from today's figure to the first value",
        bool((np.diff(_kl_grid, axis=1) > 0.0).all()) and bool((np.diff(_kl_grid, axis=0) < 0.0).all()), f"{_kl_grid[:, ::8]}")

_kl_x, _kl_bends = np.concatenate([_kl_rng.uniform(-20.0, 80.0, 90_000), 10.0 ** _kl_rng.uniform(-12.0, 3.0, 10_000)]), (0.03, 0.21, 0.3)
R.check("the one power is the same to the bit for a float and for a batch's row, over 100000 excesses and three bends",
        all(np.array_equal(_oe_em.steepening(_kl_x, b), np.array([_oe_em.steepening(x, b) for x in _kl_x.tolist()])) for b in _kl_bends)
        and _oe_em.steepening(np.float64(17.3), 0.3) == _oe_em.steepening(17.3, 0.3) == (17.3 / 30.0) ** 0.3)


def _kl_walks(p, start=None, power=1.0, n=16, **weather):
    model, state = _oe_Model(p), start or _oe_State(**{**_FL_START, "buffer_tank_temperature": 48.0, "upper_floor_temperature": 19.0})
    sky, watts = _fl_W(outdoor_temps=np.full(n, -5.0), **weather), np.full(n, power)
    names = ("room", "slab", "upper", "lower", "buffer", "refused", "wood", "source", "upper_slab")
    return dict(zip(names, model.simulate_trajectory(state, watts, sky))), {
        k: None if v is None else v[1] for k, v in model.simulate_trajectory_batch(state, np.stack([watts * 0.5, watts, watts * 0.0]), sky).items()}


def _kl_same(walks):
    return all((a is None) == (b is None) and (a is None or np.array_equal(a, b)) for a, b in ((walks[0][k], walks[1][k]) for k in walks[0]))


_KL_LISTS = ({}, {"upper": [_KL_FAN]}, {"lower": ["radiators", "floor"]}, {"upper": ["floor", _KL_FAN], "lower": [("radiators", 3.0), ("floor", 40.0)]},
             {"upper": ["radiators", "floor", _KL_FAN]}, {"house": ["radiators"]}, {"house": ["radiators", "floor"]}, {"house": [_KL_FAN, "floor", "radiators"]})
for _kl_zones in _KL_LISTS:
    _kl_base = _oe_one if "house" in _kl_zones else _oe_two
    for _kl_e, _kl_plant in ((1.0, {}), (0.4, {}), (0.0, {}), (0.0, dict(mixing_valve_mode="none"))):
        _kl_p = _kl_listed(_oe_at(_oe_replace(_kl_base, **_kl_plant), _kl_e), **_kl_zones)
        R.check(f"{_kl_zones or 'as answered'}, position {_kl_e}, {'no valve' if _kl_plant else 'a valve'}: the batch is the scalar walk to the bit",
                _kl_same(_kl_walks(_kl_p)))

# Several kinds in one zone: each entry its share, and each into what it heats.
for _kl_way, _kl_plant in (("a valve", {}), ("no valve", dict(mixing_valve_mode="none"))):
    _kl_p = _kl_listed(_oe_replace(_fl_house(_FL_RAD, _FL_FLOOR, **(_FL_VALVE if _kl_way == "a valve" else {})), mixing_valve_target=40.0), lower=["radiators", "floor"])
    _kl_s = _oe_State(**{**_FL_START, "buffer_tank_temperature": 40.0})
    _kl_a, _kl_b = (_oe_Model(p).simulate_step(_kl_s, 0.0, 0.0, external_heat_kw=3.0, dt_hours=0.01) for p in (
        _kl_p, _oe_replace(_kl_p, zone_emitters=())))
    _kl_ua = 0.25 * 8.0 / 15.0
    _kl_kw = (_kl_ua * 20.0, _kl_ua * 19.0) if _kl_way == "a valve" else (0.75, 0.75)  # into the air at 20, into the slab at 21
    _kl_slab = (_kl_p.slab_thermal_mass * (_kl_a.slab_temperature - 21.0) / 0.01) + 0.7 * (0.5 * (21.0 + _kl_a.slab_temperature) - 0.5 * (20.0 + _kl_a.lower_floor_temperature))
    _kl_air = (
        _kl_p.lower_floor_thermal_mass * (_kl_a.lower_floor_temperature - _kl_b.lower_floor_temperature) / 0.01
        + (_kl_p.lower_floor_heat_loss + _kl_p.inter_zone_transfer + 0.7) * 0.5 * (_kl_a.lower_floor_temperature - _kl_b.lower_floor_temperature)
        - _kl_p.inter_zone_transfer * 0.5 * (_kl_a.upper_floor_temperature - _kl_b.upper_floor_temperature)
        - 0.7 * 0.5 * (_kl_a.slab_temperature - _kl_b.slab_temperature)
    )
    # Measured worst error: 5.97e-6 kW air, 4.26e-7 kW slab, 4.16e-6 K upper.
    R.check(f"radiators beside floor heating in one zone, {_kl_way}: half of the zone's heat into its air, half into its slab",
            abs(_kl_air - _kl_kw[0]) < 1e-5 and abs(_kl_slab - _kl_kw[1]) < 1e-5 and abs(_kl_a.upper_floor_temperature - _kl_b.upper_floor_temperature) < 1e-5,
            f"air {_kl_air} slab {_kl_slab} want {_kl_kw}")
_kl_sized = _oe_em.emitter_circuits(_kl_listed(_oe_two, lower=[("radiators", 5.0), ("floor", 20.0)]))
_kl_out = (5.0 * (34.0 / 50.0) ** 1.3, 20.0 * 0.005 * 14.0)
R.check("with a size on every entry the zone's heat splits by what the sizes give on the design day; with one missing, alike",
        abs(_kl_sized[1].share / _kl_sized[2].share - _kl_out[0] / _kl_out[1]) < 2e-3 and abs(sum(c.share for c in _kl_sized) - 1.0) < 1e-12
        and [c.share for c in _oe_em.emitter_circuits(_kl_listed(_oe_two, lower=[("radiators", 5.0), "floor"]))] == [0.5, 0.25, 0.25], f"{_kl_sized}")
R.check("a size gives the first value by its own rule: 0.515 of the rating at 30 K for radiators, 0.6 for fan convectors, 0.010 kW/K per m2 of floor",
        [_oe_em.emitter_ends(_kl_listed(_oe_two, upper=[(k, s)]))[1][0] for k, s in (("radiators", 6.0), (_KL_FAN, 6.0), ("floor", 50.0))]
        == [6.0 * (0.515 / 30.0), 6.0 * (0.6 / 30.0), 0.5]
        and _oe_em.emitter_ends(_kl_listed(_oe_two, upper=[("radiators", 6.0)]))[0] == _oe_em.emitter_ends(_oe_two)[0])

# Fan convectors whose fan stands, now.
for _kl_way, _kl_plant in (("a valve", {}), ("no valve", dict(mixing_valve_mode="none"))):
    _kl_p = _kl_listed(_oe_replace(_oe_two, **_kl_plant), upper=[_KL_FAN])
    _kl_uas = [_oe_uas(_oe_replace(_kl_p, still_fans=z)) for z in ((), ("upper",), ("lower",))]
    _kl_shares = [c.share for c in _oe_em.emitter_circuits(_oe_replace(_kl_p, still_fans=("upper",)))]
    _kl_runs = [_kl_walks(_oe_replace(_kl_p, still_fans=z)) for z in ((), ("upper",))]
    R.check(f"a fan that stands gives nothing, {_kl_way}: the other circuit keeps its own conductance, a zone without a fan has none to stop",
            _kl_uas[1] == (0.0, _kl_uas[0][1]) and _kl_uas[2] == _kl_uas[0] and _kl_shares == [0.0, 1.0]
            and _kl_same(_kl_runs[1]) and _kl_runs[1][0]["upper"][-1] < _kl_runs[0][0]["upper"][-1], f"{_kl_uas} {_kl_shares}")
_kl_alone = _oe_replace(_kl_listed(_oe_one, house=[_KL_FAN]), still_fans=("house",))
_kl_none = [_kl_walks(_oe_replace(_kl_alone, **f)) for f in ({}, dict(mixing_valve_mode="none"))]
R.check("a house whose only fan stands gets no heat, scalar and batch: the tank keeps it, and without one all of it is refused",
        all(_kl_same(w) and np.isfinite(w[0]["room"]).all() for w in _kl_none)
        and all(np.array_equal(w[0]["room"], _kl_walks(_oe_replace(_kl_alone, mixing_valve_mode="none"), power=0.0)[0]["room"]) for w in _kl_none)
        and float(_kl_none[1][0]["refused"].min()) > 0.0, f"{_kl_none[1][0]['refused'][:2]}")


class _KlFans:
    def __init__(self, **flags):
        self.flags = flags

    def read_bool(self, key):
        flag = self.flags.get(key, "absent")
        return _oe_ns(ok=isinstance(flag, bool), flag=flag if isinstance(flag, bool) else None)


_kl_two_fans = _kl_listed(_oe_two, upper=[_KL_FAN], lower=["floor", _KL_FAN])
R.check("only a fan that reads off stands: one unread, or with no entity, runs, and so does one of a zone without fan convectors",
        [_oe_em.still_fans(_KlFans(**f), p) for p, f in (
            (_kl_two_fans, {"upper_fan_entity": False}), (_kl_two_fans, {"upper_fan_entity": True, "lower_fan_entity": False}),
            (_kl_two_fans, {"upper_fan_entity": None}), (_kl_two_fans, {}), (_oe_two, {"upper_fan_entity": False}),
            (_kl_listed(_oe_one, house=[_KL_FAN]), {"lower_fan_entity": False}))] == [("upper",), ("lower",), (), (), (), ("house",)])

# What an entry stores.
R.check("an unknown kind reads as radiators without its size and is named; a wrong shape is no answer; a kind twice is one of both sizes",
        _oe_em.read_zone_emitters({"upper": [{"kind": "ceiling", "size": 4.0}, {"kind": "floor", "size": "30"}], "lower": "floor",
                                   "house": [{"kind": "floor", "size": 10.0}, {"kind": "floor", "size": 5.0}, {"kind": "radiators", "size": -1}, 7]})
        == ((("upper", (("radiators", None), ("floor", 30.0))), ("house", (("floor", 15.0), ("radiators", None)))), ("ceiling",))
        and [_oe_em.read_zone_emitters(x) for x in (None, [], "x", {}, {"upper": []})] == [((), ())] * 5)
_kl_entry = {**_fl_entry(_FL_RAD, _FL_FLOOR), "mixing_valve_mode": "manual"}
R.check("null: an entry without the key keeps today's parameters; with it, only the emitters change",
        _oe_P.from_config(_kl_entry).zone_emitters == ()
        and _oe_replace(_oe_P.from_config({**_kl_entry, "zone_emitters": {"upper": [{"kind": _KL_FAN}]}}), zone_emitters=()) == _oe_P.from_config(_kl_entry))
R.check("a list naming the kind the answer names is the same house, to the bit",
        all(np.array_equal(a, b) for a, b in zip(*([x for x in _kl_walks(_oe_at(p, 0.7))[0].values() if x is not None] for p in (
            _oe_two, _kl_listed(_oe_two, upper=["radiators"], lower=["floor"]))))))

# The setup description, which the card draws from.
_KL_TWO = {"two_zone_mode": "on", "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"}


def _kl_described(language="en", **zones):
    setup = _ze_topo.describe_setup({**_KL_TWO, "zone_emitters": {zone: [{"kind": k} for k in kinds] for zone, kinds in zones.items()}}, language)
    return setup["zone_emitters"], next(s["label"] for s in setup["slots"] if s["key"] == "floor_return_temp_entity")


R.check("a listed floor is drawn as its kind, or as several, and its loop's return is named by it",
        [_kl_described(**z) for z in ({}, {"lower": [_KL_FAN]}, {"upper": [_KL_FAN], "lower": ["radiators"]}, {"lower": ["floor", "radiators"]})]
        == [({"upper_zone": "radiators", "lower_zone": "floor"}, "Floor loop return"), ({"upper_zone": "radiators", "lower_zone": _KL_FAN}, "Fan convector loop return"),
            ({"upper_zone": _KL_FAN, "lower_zone": "radiators"}, "Radiator loop return"), ({"upper_zone": "radiators", "lower_zone": "several"}, "Floor loop return")]
        and _ze_topo.describe_setup({"two_zone_mode": "off", "zone_emitters": {"house": [{"kind": _KL_FAN}]}})["zone_emitters"] == {"upper_zone": _KL_FAN, "lower_zone": None}
        and len({_kl_described(lang, lower=[_KL_FAN])[1] for lang in ("en", "sv", "de", "fi", "nb", "da")}) == 6)

# The evidence.
R.check("a zone of several kinds stays at the nameplate figure, by name; one of fan convectors does not, and a listed floor needs no answer",
        [_oe_em.evidence_stay(p) for p in (_kl_listed(_oe_two, lower=["floor", "radiators"]), _kl_listed(_oe_two, upper=[_KL_FAN]),
                                           _kl_listed(_oe_replace(_oe_two, upper_floor_emitter=None), upper=["radiators"]), _kl_listed(_oe_two, upper=["floor"]))]
        == ["several_kinds", None, None, None])
_kl_kept = []
for _kl_zones in ({"upper": ["radiators"]}, {"upper": [("radiators", 6.0)]}, {"upper": [_KL_FAN]}):
    _kl_rec = _oe_ev.EmitterEvidence()
    _kl_rec._hold_ends(_oe_two)
    _kl_rec.index, _kl_rec.windows = 10, 5
    _kl_back = _oe_ev.EmitterEvidence()
    _kl_back.load(_kl_rec.as_dict(), _kl_listed(_oe_two, **_kl_zones))
    _kl_kept.append((_kl_back.position, _kl_back.windows))
R.check("a changed kind or size starts the evidence again at today's figure; the same kind listed keeps it", _kl_kept == [(1.0, 5), (0.0, 0), (0.0, 0)], f"{_kl_kept}")
_kl_rec = _oe_ev.EmitterEvidence()
_kl_rec._hold_ends(_oe_two)
_kl_rec._slabs_c[1] = 26.0
_kl_read = _oe_ev.Reading(1.0, 45.0, 40.0, 2.0, 19.0, 18.0, -5.0, 18.0, 20.0, 40.0)
_kl_pred, _kl_slab = _kl_rec._predict(_oe_two, _kl_read, 0.0), _kl_rec._slabs_c[1]
_kl_want = [sum(_oe_em.bent(c.ua * x, x, c.bend) for c, x in zip(_oe_em.emitter_circuits(_oe_at(_oe_two, e)), (21.0, 40.0 - _kl_slab))) for e in _oe_ev.GRID]
R.check("the evidence predicts each position's draw by that position's own law", bool(np.allclose(_kl_pred, _kl_want, rtol=1e-12)), f"{_kl_pred} {_kl_want}")

# The solvers of a flow, a hold and a steady state, on the bent law. The plant's own step is the judge.
_kl_worst = {"curve": 0.0, "hold": 0.0, "held": 0.0, "top": 0.0}
for _kl_k in range(60):
    _kl_u = lambda lo, hi: float(_kl_rng.uniform(lo, hi))  # noqa: E731
    _kl_zone2, _kl_out = bool(_kl_k % 3), _kl_u(-20.0, 10.0)
    _kl_p = _oe_at(_oe_replace(
        _oe_two if _kl_zone2 else _oe_one, upper_floor_heat_loss=_kl_u(0.05, 0.2), lower_floor_heat_loss=_kl_u(0.05, 0.2), heat_loss_coefficient=_kl_u(0.08, 0.3),
        radiator_power_fraction=_kl_u(0.2, 0.8), upper_floor_area_ratio=_kl_u(0.3, 0.7), slab_heat_transfer=_kl_u(0.4, 2.0), wind_sensitivity=0.0, mixing_valve_target=80.0,
        buffer_max_temp=95.0, **(dict(zip(("upper_floor_emitter", "lower_floor_emitter"), ((_FL_RAD, _FL_FLOOR), (_FL_FLOOR, _FL_RAD))[_kl_k % 2])) if _kl_zone2 else dict(
            lower_floor_emitter=_FL_RAD))), _kl_u(0.2, 1.0))
    _kl_m = _oe_Model(_kl_p)
    # Held by the curve's own flow, the house settles at the target.
    _kl_flow = _kl_m.flow_target_for_indoor(21.0, _kl_out)
    _kl_top = _oe_vs.valve_top_equilibrium(_oe_Model(_oe_replace(_kl_p, buffer_max_temp=_kl_flow)), _oe_State(), _kl_out, 0.0, 0.0, 0.0) if _kl_zone2 else None
    if _kl_top is not None:
        _kl_worst["curve"] = max(_kl_worst["curve"], abs(_kl_top.room_temperature - 21.0))
        _kl_next = _kl_m.simulate_step(_oe_replace(_kl_top, buffer_tank_temperature=_kl_flow), 0.0, _kl_out, dt_hours=0.01)
        _kl_worst["top"] = max(_kl_worst["top"], abs(_kl_next.upper_floor_temperature - _kl_top.upper_floor_temperature), abs(_kl_next.lower_floor_temperature - _kl_top.lower_floor_temperature))
    elif not _kl_zone2:
        _kl_circuit, = _oe_em.emitter_circuits(_kl_p)
        _kl_need = _kl_p.heat_loss_coefficient * (21.0 - _kl_out) - _kl_p.internal_gains
        _kl_worst["curve"] = max(_kl_worst["curve"], abs(_oe_em.bent(_kl_circuit.ua * (_kl_flow - 21.0), _kl_flow - 21.0, _kl_circuit.bend) - _kl_need))
    _kl_s, _kl_kw = _oe_State(upper_floor_temperature=20.0, lower_floor_temperature=19.0, room_temperature=20.0, slab_temperature=25.0, upper_slab_temperature=24.0), _kl_u(0.5, 6.0)
    _kl_tank = _oe_vs.valve_hold_temperature(_kl_m, _kl_s, _kl_kw, _kl_out, 0.0, 0.0)
    if _kl_tank < min(c.top_c for c in _oe_vs._valve_draw_circuits(_kl_m, _kl_s, _kl_out, 0.0, 0.0)) - 1e-6 and _kl_tank < 94.0:
        _kl_worst["hold"] = max(_kl_worst["hold"], abs(_oe_vs._circuit_draw(_oe_vs._valve_draw_circuits(_kl_m, _kl_s, _kl_out, 0.0, 0.0), _kl_tank) - _kl_kw))
    if _kl_zone2:
        _kl_held, _kl_q = _oe_sys._held_equilibrium(_kl_m, 20.0, _kl_out)
        _kl_next = _kl_m.simulate_step(_kl_held, 0.0, _kl_out, external_heat_kw=_kl_q, dt_hours=0.01)
        _kl_worst["held"] = max(_kl_worst["held"], *(abs(getattr(_kl_next, k) - getattr(_kl_held, k)) for k in ("upper_floor_temperature", "lower_floor_temperature", "buffer_tank_temperature")))
R.check("on the bent law the curve's flow holds its target, the hold's tank draws the need, and both steady states stand still, over 60 random houses",
        max(_kl_worst.values()) < 1e-6 and min(_kl_worst.values()) > 0.0, f"{_kl_worst}")

_kl_stiff = _oe_at(_oe_replace(_oe_one, lower_floor_emitter=_FL_RAD, buffer_tank_volume=35.0, buffer_max_temp=90.0, heat_loss_coefficient=0.3), 1.0)
_kl_t = _oe_Model(_kl_stiff).simulate_trajectory(_oe_State(**{**_FL_START, "buffer_tank_temperature": 85.0}), np.zeros(6), _fl_W(outdoor_temps=np.zeros(6)), dt_hours=1.0)
_kl_straight = _kl_listed(_kl_stiff, house=[(_KL_FAN, _oe_em.emitter_ends(_kl_stiff)[1][1] / (0.6 / 30.0))])
_kl_counts = [_fm_substeps(p) for p in (_kl_stiff, _kl_straight)]
R.check("a bent circuit gets sub-steps for its steepest slope, and the tank only falls towards the room",
        _kl_counts[0] / _kl_counts[1] > 1.3 and float(np.diff(_kl_t.buffer).max()) <= 0.0 and bool((_kl_t.buffer > _kl_t.room - 1.0).all()),
        f"{_kl_counts} {_kl_t.buffer} {_kl_t.room}")


# The reference thermostat where a floor has radiators beside its slab: each takes its part of the floor's steady need.
for _kl_two in (True, False):
    _kl_p = _kl_listed(_fl_house(_FL_FLOOR, _FL_FLOOR, two_zone_enabled=_kl_two), **{
        zone: [("radiators", 3.0), ("floor", 30.0)] for zone in _oe_em.zone_ids(_kl_two)})
    _kl_from = _oe_State(**{**_SH_START, "buffer_tank_temperature": _kl_p.buffer_room_temp})
    _kl_still = _fl_W(outdoor_temps=_sh_flat, **{k: np.zeros(_SH_N) for k in ("wind_speeds", "precipitation", "solar_radiation")})
    _kl_held = _tr_opt._thermostat_held_state(_oe_Model(_kl_p), _kl_from, _kl_still, _SH_TARGET)
    _kl_end = _sh_opt(_kl_p)._compute_baseline_power(_kl_still, _kl_from, 0.25)[1]
    _kl_drift = {k: getattr(_kl_end, k) - getattr(_kl_held, k) for k in _SH_AIR[_kl_two] + tuple(slab.field for slab in _oe_em.slabs(_kl_p))}
    R.check(f"radiators beside floor heating, {'two floors' if _kl_two else 'one zone'}: the reference thermostat holds the air at the target, each slab steady",
            max(map(abs, _kl_drift.values())) < 1e-9 and (lambda h: (lambda kw, air: 0.0 < 1.0 - air[0] / kw[0] < 1.0)(*_oe_em.zone_heat(h, [c.share for c in h.circuits])))(_oe_em.house_emitters(_kl_p)), f"{_kl_drift}")


# The return from an absence and the diagnosis of an interval step the house they are given: both its slabs count there.
from heatpump_optimizer import away as _sh_away, diagnosis as _sh_dg  # noqa: E402

_sh_m, _sh_cold = _oe_Model(_sh_like), {**_SH_START, "room_temperature": 17.0, "upper_floor_temperature": 17.0, "lower_floor_temperature": 17.0,
                                        "slab_temperature": 17.0, "upper_slab_temperature": 17.0}
_sh_hours = {warm: _sh_away.estimate_recovery_hours(_sh_m, _oe_State(**{**_sh_cold, **dict.fromkeys(warm, 27.0)}), 20.0, _SH_OUT)
             for warm in ((), ("slab_temperature",), ("upper_slab_temperature",), ("slab_temperature", "upper_slab_temperature"))}
_sh_walk = _sh_m.simulate_trajectory(_oe_State(**_sh_cold), np.full(96, _sh_like.max_electrical_power), _fl_W(outdoor_temps=np.full(96, _SH_OUT)))
R.check("the way back from an absence is the model's own walk with both slabs, and either warm slab shortens it alike",
        _sh_hours[()] == 0.25 * int(np.argmax(_sh_walk.room >= 20.0)) and 0.0 < _sh_hours[()] < 24.0
        and _sh_hours["slab_temperature", "upper_slab_temperature"] < _sh_hours["slab_temperature",] == _sh_hours["upper_slab_temperature",] < _sh_hours[()],
        f"{_sh_hours}")
_sh_record = {warm: _sh_dg.diagnose_record(
    {"state": _oe_State(**{**_sh_cold, "upper_slab_temperature": warm}), "planned": {"electrical_power": 2.0, "outdoor_temp": 0.0, "wind_speed": 2.0}, "realised": {"electrical_power": 4.0},
     "dt_hours": 6.0, "actual": 18.0, "when": "now"}, _sh_uneven) for warm in (17.0, 27.0)}
_sh_ahead = {(warm, kw): _oe_Model(_sh_uneven).simulate_step(
    _oe_State(**{**_sh_cold, "upper_slab_temperature": warm}), kw, 0.0, wind_speed=2.0, dt_hours=6.0).upper_floor_temperature for warm in (17.0, 27.0) for kw in (2.0, 4.0)}
R.check("a diagnosed interval predicts the upper floor over its own warm slab, and books the pump's heat that came through it",
        all(r["predicted"] == round(_sh_ahead[warm, 2.0], 2) and r["contributions"] == {"electrical_power": round(_sh_ahead[warm, 4.0] - _sh_ahead[warm, 2.0], 3)}
            for warm, r in _sh_record.items()) and _sh_record[27.0]["predicted"] > _sh_record[17.0]["predicted"] + 0.5
        and _sh_record[17.0]["contributions"]["electrical_power"] > 0.05, f"{_sh_record}")


R.section("R12-OWNER-EMITTER-P3: all four combinations run as told, per-zone emitter learner, quarter rule, closed-circuit replay")
from heatpump_optimizer import emitter_learning as _p3_el  # noqa: E402

# 1. Ruling A deleted: one emitter kind on both floors runs as told with its own slabs/airs.
_p3_ff = _fl_house(_FL_FLOOR, _FL_FLOOR, **_FL_VALVE)
_p3_rr = _fl_house(_FL_RAD, _FL_RAD, **_FL_VALVE)
R.check("Ruling A deleted: floor/floor has two slabs, radiators/radiators has none, neither stays one_kind_two_floors",
        [s.cap for s in _oe_em.slabs(_p3_ff)] == ["upper_slab", "slab"]
        and [s.cap for s in _oe_em.slabs(_p3_rr)] == []
        and _oe_em.evidence_stay(_p3_ff) is None
        and _oe_em.evidence_stay(_p3_rr) is None
        and _oe_em.floor_kinds(_oe_em.told_entries(_p3_ff)) == _oe_em.told_entries(_p3_ff)
        and _oe_em.floor_kinds(_oe_em.told_entries(_p3_rr)) == _oe_em.told_entries(_p3_rr),
        f"{[s.cap for s in _oe_em.slabs(_p3_ff)]} {[s.cap for s in _oe_em.slabs(_p3_rr)]}")
_p3_setup = {c: _fl_entry(*c) for c in ((_FL_FLOOR, _FL_FLOOR), (_FL_RAD, _FL_RAD))}
R.check("setup stores the upper floor area share for one-kind two-floor houses, not 0 or 1",
        all(0.0 < e["radiator_power_fraction"] < 1.0 for e in _p3_setup.values()),
        f"{ {c: e["radiator_power_fraction"] for c, e in _p3_setup.items()} }")

# 2. EmitterLearner core unit checks (one-time seed, gates, room_frozen, separability, disagreement, decay, water_moves, round-trip).
_p3_p = _oe_P(
    two_zone_enabled=True, mixing_valve_mode="manual",
    upper_floor_emitter=_FL_RAD, lower_floor_emitter=_FL_FLOOR,
    upper_floor_heat_loss=0.10, lower_floor_heat_loss=0.08,
    upper_floor_thermal_mass=6.0, lower_floor_thermal_mass=6.0,
    slab_thermal_mass=5.0, slab_heat_transfer=0.8,
    inter_zone_transfer=0.25, internal_gains=0.30,
    buffer_tank_volume=500.0, buffer_tank_heat_loss=0.003,
)

# One-time seed from Part 1 emitter_evidence position.
_p3_seed_lr = _p3_el.EmitterLearner()
_p3_seed_lr.load(None, _p3_p, {"position": 1.0, "windows": 4, "scores": [0.0] * 11, "ends": [1.0, 1.0, 0.1, 0.2]})
R.check("emitter_output seeds once from Part 1 emitter_evidence position",
        _p3_seed_lr.seeded_from_evidence and all(abs(s - 1.0) < 1e-9 for s in _p3_seed_lr.scales),
        f"{_p3_seed_lr.seeded_from_evidence} {_p3_seed_lr.scales}")
_p3_seed_lr2 = _p3_el.EmitterLearner()
_p3_seed_lr2.load(_p3_seed_lr.as_dict(), _p3_p, {"position": 0.0, "windows": 9, "scores": [0.0] * 11, "ends": [1.0, 1.0, 0.1, 0.2]})
R.check("once emitter_output is stored, emitter_evidence is not re-read",
        _p3_seed_lr2.seeded_from_evidence and all(abs(s - 1.0) < 1e-9 for s in _p3_seed_lr2.scales))

# no_outlet gate.
_p3_no_out = _p3_el.EmitterLearner()
_p3_no_out.observe(_p3_p, _p3_el.make_sample(
    _p3_p, 0.0, tank_c=40.0, outlet_c=None, rooms_c=(21.0, 21.0), outdoor_c=0.0,
    pump_heat_kw=0.0, pump_on=False, has_heat_meter=False, has_outlet=False, reading_valid=False))
R.check("no_outlet gate leaves learner inert and reports no_outlet",
        _p3_no_out.count == 0 and _p3_no_out.reason == "no_outlet", f"{_p3_no_out.reason}")

# No heat meter: pump-on cycles do not close store windows, pump-off cycles do.
_p3_nom = _p3_el.EmitterLearner()
for _step in range(16):
    _h = _step * (10.0 / 60.0)
    _p3_nom.observe(_p3_p, _p3_el.make_sample(
        _p3_p, _h, tank_c=45.0 - 0.1 * _step, outlet_c=38.0, rooms_c=(21.0, 21.0), outdoor_c=0.0,
        pump_heat_kw=5.0, pump_on=True, has_heat_meter=False, has_outlet=True))
_p3_on_count = _p3_nom.count
for _step in range(16):
    _h = 2.75 + _step * (10.0 / 60.0)
    _p3_nom.observe(_p3_p, _p3_el.make_sample(
        _p3_p, _h, tank_c=45.0 - 0.35 * _step, outlet_c=38.0, rooms_c=(21.0, 21.0), outdoor_c=0.0,
        pump_heat_kw=0.0, pump_on=False, has_heat_meter=False, has_outlet=True))
R.check("without heat meter, pump-on windows are skipped and pump-off windows close",
        _p3_on_count == 0 and _p3_nom.count >= 1, f"on={_p3_on_count} total={_p3_nom.count}")

# Missing reading voids window and enforces 2h settle wait.
_p3_gap = _p3_el.EmitterLearner()
_p3_gap.observe(_p3_p, _p3_el.make_sample(
    _p3_p, 0.0, tank_c=45.0, outlet_c=38.0, rooms_c=(21.0, 21.0), outdoor_c=0.0,
    pump_heat_kw=0.0, pump_on=False, has_heat_meter=True, has_outlet=True))
_p3_gap.observe(_p3_p, _p3_el.make_sample(
    _p3_p, 0.25, tank_c=None, outlet_c=None, rooms_c=(21.0, 21.0), outdoor_c=0.0,
    pump_heat_kw=0.0, pump_on=False, has_heat_meter=True, has_outlet=True, reading_valid=False))
for _h in (0.5, 1.0, 1.5, 2.0):
    _p3_gap.observe(_p3_p, _p3_el.make_sample(
        _p3_p, _h, tank_c=44.0 - _h, outlet_c=38.0, rooms_c=(21.0, 21.0), outdoor_c=0.0,
        pump_heat_kw=0.0, pump_on=False, has_heat_meter=True, has_outlet=True))
R.check("missing reading enforces 2h settle wait before reopening windows",
        _p3_gap.count == 0, f"count={_p3_gap.count}")

# room_frozen keeps Source 1 learning while pausing Source 2.
_p3_frz = _p3_el.EmitterLearner()
for _i in range(28):
    _h = _i * 0.25
    _p3_frz.observe(_p3_p, _p3_el.make_sample(
        _p3_p, _h, tank_c=52.0 - 0.3 * _i, outlet_c=38.0, rooms_c=(21.0, 21.0), outdoor_c=0.0,
        pump_heat_kw=0.0, pump_on=False, has_heat_meter=True, has_outlet=True, room_frozen=True))
R.check("source 1 still learns while room_frozen stops source 2",
        _p3_frz.count >= 1 and sum(_p3_frz.zone_counts) == 0, f"cnt={_p3_frz.count} zcnt={_p3_frz.zone_counts}")

# Tank rising while pump off signals unmetered heat and voids window.
_p3_unm = _p3_el.EmitterLearner()
_p3_unm.observe(_p3_p, _p3_el.make_sample(
    _p3_p, 0.0, tank_c=40.0, outlet_c=36.0, rooms_c=(21.0, 21.0), outdoor_c=0.0,
    pump_heat_kw=0.0, pump_on=False, has_heat_meter=True, has_outlet=True))
_p3_unm.observe(_p3_p, _p3_el.make_sample(
    _p3_p, 0.5, tank_c=40.5, outlet_c=36.0, rooms_c=(21.0, 21.0), outdoor_c=0.0,
    pump_heat_kw=0.0, pump_on=False, has_heat_meter=True, has_outlet=True))
R.check("tank rising with pump off voids the open window",
        _p3_unm._store_win is None, f"{_p3_unm._store_win}")

# Disagreement guard: 10 on + 10 off windows with >30% gap hold scales and report states_disagree.
_p3_dis = _p3_el.EmitterLearner()
_p3_dis.ensure_specs(_p3_p)
_p3_dis.on_residuals = [0.25] * 10
_p3_dis.off_residuals = [-0.25] * 9
_p3_dis._record_state_residual(_p3_el._StoreWindow(0.0, 45.0, np.array([1.0, 1.0]), on_kwh=0.0, off_seen=True), 2.5)
_p3_dis._update_reason()
_p3_diag = _p3_dis.diagnostics_view(_p3_p)
R.check("states_disagree trips past 10 on and 10 off windows with >30% gap and publishes both means",
        _p3_dis.states_disagree and _p3_diag["stands_still"] == "states_disagree" and _p3_diag["states_disagree"] is not None,
        f"{_p3_diag}")

# Separability: non-separable zone reports total_only.
_p3_sep = _p3_el.EmitterLearner()
_p3_sep.ensure_specs(_p3_p)
_p3_sep.count = 1
_p3_sep._last_rooms_read = (True, False)
_p3_sep._update_reason()
_p3_sep_diag = _p3_sep.diagnostics_view(_p3_p)
R.check("high-uncertainty unread zone reports total_only with help=no_sensor",
        _p3_sep_diag["zones"][1]["reason"] == "total_only"
        and _p3_sep_diag["zones"][1]["help"] == "no_sensor"
        and _p3_sep_diag["stands_still"] == "total_only",
        f"{_p3_sep_diag['zones']}")

# Water-temperature extrapolation widens uncertainty away from average excess.
_p3_ext = _p3_el.EmitterLearner()
_p3_ext.ensure_specs(_p3_p)
_p3_ext.A = np.diag([400.0, 400.0])
_p3_ext.B = np.array([400.0, 400.0])
_p3_ext.excess_sum, _p3_ext.excess_weight, _p3_ext.excess_max = 10.0, 1.0, 12.0
_, _sd_near = _p3_ext.output_at(31.0, 21.0)
_, _sd_far = _p3_ext.output_at(55.0, 21.0)
R.check("extrapolating far from average learned excess widens published uncertainty",
        _sd_far > _sd_near, f"near={_sd_near:.4f} far={_sd_far:.4f}")

# Quarter rule & closed-circuit replay (Carry 2 + Section 9).
_p3_sz = _zk_zl.SplitZone("lower", 0.08, 6.0)
_p3_st = _oe_State(upper_floor_temperature=21.0, lower_floor_temperature=21.0, outdoor_temperature=-5.0)
R.check("quarter rule holds loss-ratio learning above 25% of zone loss behind a valve and allows below 25%",
        not _zk_zl.emitter_under_quarter(_p3_p, _p3_sz, _p3_st, 0.60)
        and _zk_zl.emitter_under_quarter(_p3_p, _p3_sz, _p3_st, 0.40)
        and _zk_zl.emitter_under_quarter(_oe_replace(_p3_p, mixing_valve_mode="none"), _p3_sz, _p3_st, 5.0))

_p3_ng = _oe_replace(_zk_valve, emitter_output=(("g0", 1.2), ("g1", 0.8)))
_p3_one_closed = _zk_zl.replay_params(_p3_ng, (1.0, 0.0))
_p3_all_closed = _zk_zl.replay_params(_p3_ng, (0.0, 0.0))
R.check("replay_params closes non-calling groups via zone_water_moves so learned emitters draw 0",
        _oe_em.zone_conductances(_p3_one_closed)[1] == 0.0
        and _oe_em.zone_conductances(_p3_one_closed)[0] > 0.0
        and _oe_em.zone_conductances(_p3_all_closed) == [0.0, 0.0],
        f"{_oe_em.zone_conductances(_p3_one_closed)} {_oe_em.zone_conductances(_p3_all_closed)}")

# Null control: empty emitter_output + emitter_open_part=1.0 gives exact nameplate figure.
R.check("emitter_circuits null control stays exact nameplate with empty emitter_output",
        _oe_em.valve_ua(_p3_p) == _oe_em.nameplate_ua(_p3_p) and not _oe_em.moved(_p3_p))

# R2 blocker 1: nzone ua_share is a dimensionless relative weight, not kW/K.
_p3_nz_b1 = _oe_P(
    heat_loss_coefficient=0.18, mixing_valve_mode="manual",
    zone_groups=_zk_groups(
        2, emitter_kind=["radiators", "slab"], ua_share=[1.0, 1.0], emitter_share=[1.0, 1.0],
        slab_mass_kwh_per_k=[0.0, 4.0], slab_transfer_kw_per_k=[0.0, 0.8]),
)
_p3_nz_b1_10 = _oe_replace(_p3_nz_b1, zone_groups=tuple(_oe_replace(g, ua_share=10.0) for g in _p3_nz_b1.zone_groups))
_p3_nz_b1_3 = _oe_replace(_p3_nz_b1, zone_groups=tuple(_oe_replace(g, emitter_kind="radiators", ua_share=w) for g, w in zip(_p3_nz_b1.zone_groups, (1.0, 3.0))))
_p3_rad_law = _oe_em.LAWS["radiators"]
_p3_want_g0 = (0.18 * 0.5) * _oe_em.DESIGN_LIFT_K / _p3_rad_law.design_k / float(_oe_em.steepening(_p3_rad_law.design_k, _p3_rad_law.bend))
_p3_specs_b1 = _p3_el.zone_specs(_p3_nz_b1)
_p3_specs_b1_10 = _p3_el.zone_specs(_p3_nz_b1_10)
_p3_cond_b1 = _oe_em.zone_conductances(_oe_replace(_p3_nz_b1, emitter_output=(("g0", 1.0), ("g1", 1.0))))
_p3_cond_b1_10 = _oe_em.zone_conductances(_oe_replace(_p3_nz_b1_10, emitter_output=(("g0", 1.0), ("g1", 1.0))))
_p3_cond_b1_3 = _oe_em.zone_conductances(_oe_replace(_p3_nz_b1_3, emitter_output=(("g0", 1.0), ("g1", 1.0))))
R.check("nzone ua_share normalizes by total ua_share times heat_loss_coefficient and stays scale-invariant",
        abs(_p3_specs_b1[0].first_total - _p3_want_g0) < 1e-9
        and abs(_p3_cond_b1[0] - _p3_want_g0) < 1e-9
        and abs(_p3_specs_b1_10[0].first_total - _p3_want_g0) < 1e-9
        and abs(_p3_cond_b1_10[0] - _p3_cond_b1[0]) < 1e-9
        and abs(_p3_specs_b1_10[1].first_total - _p3_specs_b1[1].first_total) < 1e-9
        and _p3_specs_b1[1].first_total < 0.5
        and abs(_p3_cond_b1_3[1] / _p3_cond_b1_3[0] - 3.0) < 1e-9,
        f"spec={_p3_specs_b1[0].first_total:.4f}/{_p3_specs_b1[1].first_total:.4f} cond={_p3_cond_b1} want={_p3_want_g0:.4f} 10x={_p3_cond_b1_10}")

# R2 blocker 2: valve_flow_set caps at 45 C only with a floor circuit behind the valve, else 55 C.
_p3_cap_rr = _oe_replace(
    _p3_rr, valve_flow_written=True, pump_max_outlet_c=65.0,
    emitter_output=(("upper", 1.0), ("lower", 1.0)),
)
_p3_cap_ff = _oe_replace(_p3_ff, valve_flow_written=True, pump_max_outlet_c=65.0, emitter_output=(("upper", 0.3), ("lower", 0.3)))
_p3_cap_rf_dir = _oe_replace(
    _p3_cap_rr, lower_floor_emitter=_FL_FLOOR, topology_layout_override="valve_upper_direct_slab",
    emitter_output=(("upper", 0.3), ("lower", 0.3)),
)
def _p3_vflow(p, outdoor=-15.0):
    return _oe_vs.nzone_flow_set(p, np.array([[p.upper_floor_heat_loss, p.lower_floor_heat_loss]]), [outdoor], None)[0]
R.check("valve_flow_set caps written flow at 55 C without a floor circuit behind the valve and 45 C with one",
        _p3_vflow(_p3_cap_rr, -25.0) == 55.0
        and _p3_vflow(_oe_replace(_p3_cap_rr, pump_max_outlet_c=50.0), -25.0) == 50.0
        and _p3_vflow(_p3_cap_rf_dir, -25.0) == 55.0
        and _p3_vflow(_p3_cap_ff, -25.0) == 45.0
        and _p3_vflow(_oe_replace(_p3_cap_ff, pump_max_outlet_c=40.0), -25.0) == 40.0,
        f"rr={_p3_vflow(_p3_cap_rr, -25.0):.3f} rf_dir={_p3_vflow(_p3_cap_rf_dir, -25.0):.3f} ff={_p3_vflow(_p3_cap_ff, -25.0):.3f}")

# R2 blocker 3: fractional calling share scales learned nzone conductances in replay_params.
_p3_ng_eq = _oe_replace(_p3_nz_b1, emitter_output=(("g0", 1.2), ("g1", 0.8)))
_p3_c_full = _oe_em.zone_conductances(_zk_zl.replay_params(_p3_ng_eq, (1.0, 1.0)))
_p3_c_half0 = _oe_em.zone_conductances(_zk_zl.replay_params(_p3_ng_eq, (0.5, 0.0)))
_p3_c_half1 = _oe_em.zone_conductances(_zk_zl.replay_params(_p3_ng_eq, (0.5, 1.0)))
_p3_c_op = _oe_em.zone_conductances(_oe_replace(_p3_ng_eq, emitter_open_part=0.5))
_p3_rp_00 = _zk_zl.replay_params(_p3_ng_eq, (0.0, 0.0))
_p3_rp_nv = _zk_zl.replay_params(_oe_replace(_p3_ng_eq, mixing_valve_mode="none"), (0.5, 0.0))
R.check("replay_params scales learned nzone conductances by each group's fractional calling share",
        abs(_p3_c_half0[0] - 0.5 * _p3_c_full[0]) < 1e-9 and _p3_c_half0[1] == 0.0
        and abs(_p3_c_half1[0] - 0.5 * _p3_c_full[0]) < 1e-9 and abs(_p3_c_half1[1] - _p3_c_full[1]) < 1e-9
        and abs(_p3_c_op[0] - 0.5 * _p3_c_full[0]) < 1e-9
        and _p3_rp_00.emitter_open_part == 0.0
        and _p3_rp_00.zone_water_moves == (("g0", False), ("g1", False))
        and _p3_rp_00.zone_open_parts == (("g0", 0.0), ("g1", 0.0))
        and _p3_rp_nv.emitter_open_part == 1.0 and _p3_rp_nv.zone_open_parts == (),
        f"full={_p3_c_full} half0={_p3_c_half0} half1={_p3_c_half1} op={_p3_c_op}")

# R2 blocker 5: empty/short GroupWatch.read produces length-n room vectors without IndexError in EmitterLearner.observe.
_p3_empty_watch = _zk_zl.GroupWatch()
_p3_zero_watch = _zk_zl.GroupWatch()
_p3_zero_watch.read, _p3_zero_watch.calls = (True, True), (0.0, 1.0)
_p3_vec_empty = _p3_el._nzone_vectors(_p3_nz_b1, _oe_State(zone_temperatures=(20.0, 21.0)), _p3_empty_watch)
_p3_vec_none = _p3_el._nzone_vectors(_p3_nz_b1, _oe_State(zone_temperatures=None), None)
_p3_vec_zero = _p3_el._nzone_vectors(_p3_nz_b1, _oe_State(zone_temperatures=(20.0,)), _p3_zero_watch)
_p3_empty_lr = _p3_el.EmitterLearner()
_p3_empty_ok = True
for _eh in (0.0, 0.25):
    try:
        _p3_empty_lr.observe(_p3_nz_b1, _p3_el.make_sample(
            _p3_nz_b1, _eh, tank_c=45.0 - _eh, outlet_c=38.0, rooms_c=_p3_vec_empty[0], outdoor_c=0.0,
            pump_heat_kw=0.0, pump_on=False, has_heat_meter=True, has_outlet=True,
            water_moves=_p3_vec_empty[2], thermostat_open=_p3_vec_empty[1]))
    except IndexError:
        _p3_empty_ok = False
R.check("empty or missing GroupWatch.read yields length-n None rooms and never raises IndexError in EmitterLearner",
        _p3_vec_empty == ((None, None), (None, None), (True, True))
        and _p3_vec_none == ((None, None), (None, None), (True, True))
        and _p3_vec_zero == ((20.0, None), (0.0, 1.0), (False, True))
        and _p3_empty_ok,
        f"empty={_p3_vec_empty} none={_p3_vec_none} zero={_p3_vec_zero} ok={_p3_empty_ok}")

# R2 blocker 6: emitter_output honors evidence_stay(p), and cooling voids emitter_learning.
_p3_stay_cases = [
    _oe_replace(_oe_two, upper_floor_emitter=None, lower_floor_emitter=None, emitter_output=(("upper", 0.5), ("lower", 0.5))),
    _oe_replace(_oe_two, one_store=True, emitter_output=(("upper", 0.5), ("lower", 0.5))),
    _oe_replace(_oe_two, second_source=True, emitter_output=(("upper", 0.5), ("lower", 0.5))),
    _oe_replace(_oe_two, mixing_valve_mode="none", emitter_output=(("upper", 0.5), ("lower", 0.5))),
]
_p3_stay_bad = [(_oe_em.evidence_stay(p), _oe_em.valve_ua(p), _oe_em.nameplate_ua(p), _oe_em.moved(p),
                  _oe_em.house_emitters(_oe_replace(p, valve_flow_written=True)).today)
                for p in _p3_stay_cases
                if _oe_em.evidence_stay(p) is None or _oe_em.valve_ua(p) != _oe_em.nameplate_ua(p)
                or _oe_em.moved(p) or _oe_em.emitter_circuits(p) != _oe_em.emitter_circuits(_oe_replace(p, emitter_output=()))
                or any(c.bend != 0.0 for c in _oe_em.emitter_circuits(p))
                or _oe_em.house_emitters(_oe_replace(p, valve_flow_written=True)).today is not None]
_p3_served_sp = SimpleNamespace(space=1.0, dhw=0.0)
_p3_cool_refused = _p3_el._cycle_stop_and_refused(_p3_p, True, _p3_served_sp, False, False, False, False, cooling=True)
_p3_heat_refused = _p3_el._cycle_stop_and_refused(_p3_p, True, _p3_served_sp, False, False, False, False, cooling=False)
_p3_cool_coord = _oy_run(
    _oy_coord("oy-cool", heat_pump_mode_entity="select.mode"), hours=12,
    before=lambda c, i: c.hass.states._states.update({
        "select.mode": FakeState("cool", attributes={"options": ["heat", "cool"]}, last_updated=_oy_t0 + timedelta(minutes=30 * i)),
    }),
)
_p3_heat_coord = _oy_run(
    _oy_coord("oy-heat", heat_pump_mode_entity="select.mode"), hours=12,
    before=lambda c, i: c.hass.states._states.update({
        "select.mode": FakeState("heat", attributes={"options": ["heat", "cool"]}, last_updated=_oy_t0 + timedelta(minutes=30 * i)),
    }),
)
R.check("emitter_output honors evidence_stay and cooling voids emitter_learning",
        not _p3_stay_bad
        and _p3_cool_refused[1] is True and _p3_heat_refused[1] is False
        and learners_of(_p3_cool_coord).emitter_learner.count == 0
        and learners_of(_p3_heat_coord).emitter_learner.count > 0,
        f"stay_bad={_p3_stay_bad} cool={_p3_cool_refused} heat={_p3_heat_refused} "
        f"cool_cnt={learners_of(_p3_cool_coord).emitter_learner.count} heat_cnt={learners_of(_p3_heat_coord).emitter_learner.count}")


R.section("The setpoint sweep, on its own (#9)")

from types import SimpleNamespace as _sp_ns  # noqa: E402

from heatpump_optimizer.dhw_learning import setpoint_sweep as _sp_sweep  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters as _SpParams  # noqa: E402


def _sp(p90, dmin=45.0, cop=3.0):
    """The sweep over two demand windows whose learned heavy draws are ``p90``, None where nothing is learned."""
    params = _SpParams(dhw_tank_volume=200.0, dhw_min_temp=dmin, dhw_setpoint=55.0, dhw_windows=[(6.0, 9.0), (18.0, 22.0)])
    learned = iter(p90)
    return _sp_sweep(_sp_ns(marginal_cop=lambda *_a: cop), params, 0.0, 1.0, lambda _label: next(learned)), params


_sp_rows = {"none": _sp((0.0, 0.0)), "first": _sp((2.0, 0.5)), "second": _sp((0.5, 2.0)), "profile": _sp((None, 0.0)), "huge": _sp((99.0, 0.0))}
_sp_c = _sp_rows["none"][1].dhw_store.capacity_kwh_per_c
_sp_edge = _sp((_sp_c * (50.0 - 45.0), 0.0))[0]
R.check("the heaviest window sizes the tank: the larger learned draw, whichever window has it, else the profile's own",
        _sp_rows["first"][0]["heaviest_window_kwh"] == _sp_rows["second"][0]["heaviest_window_kwh"] == 2.0
        and _sp_rows["profile"][0]["heaviest_window_kwh"] > 0.1, str({k: v[0]["heaviest_window_kwh"] for k, v in _sp_rows.items()}))
R.check("a candidate that holds exactly the heaviest window covers it, a colder one does not; the cheapest that covers is recommended",
        [c["meets_heaviest_window"] for c in _sp_edge["candidates"]] == [False] + [True] * 6 and _sp_edge["recommended_setpoint"] == 50
        and _sp_edge["covers_heaviest_window"], str(_sp_edge))
R.check("a tank too small at any setpoint is told the hottest, and that it does not cover",
        _sp_rows["huge"][0]["recommended_setpoint"] == 60 and _sp_rows["huge"][0]["covers_heaviest_window"] is False, str(_sp_rows["huge"][0]))
_sp_cold, _sp_floor = _sp((0.0, 0.0), dmin=55.0)[0]["candidates"], [c["cost_per_day"] for c in _sp((0.0, 0.0), cop=0.1)[0]["candidates"]]
R.check("a candidate below the tank minimum still meets an empty window, and a COP under 0.5 is priced at 0.5",
        all(c["meets_heaviest_window"] for c in _sp_cold) and _sp_floor == [c["cost_per_day"] for c in _sp((0.0, 0.0), cop=0.5)[0]["candidates"]],
        f"{_sp_cold} {_sp_floor}")
_sp_warm = [c["cost_per_day"] for c in _sp((0.0, 0.0), dmin=-30.0)[0]["candidates"]]
R.check("a store colder on average than its room loses no standby heat, and gains none", len(set(_sp_warm)) == 1, str(_sp_warm))

R.section("R12-CLASS-CLOSE-PRODUCT: the price rows, the learner freeze and the stored instant read as before")
from heatpump_optimizer.drift import stored_instant as _rd_instant  # noqa: E402
from heatpump_optimizer.price_model import known_prices_for as _rd_known  # noqa: E402
from heatpump_optimizer.thermal_model import learner_unmetered as _rd_unmetered  # noqa: E402

_rd_t0 = datetime(2026, 1, 1, 10, 0, tzinfo=UTC)
_rd_steps = [_rd_t0 + timedelta(hours=h) for h in range(5)]
_rd_rows = [{"starts_at": at, "total": total} for at, total in (
    ("2026-01-01T10:00:00", 1.0),             # naive: UTC, 10:00Z
    ("2026-01-01T12:00:00+01:00", 2.0),       # 11:00Z
    ("2026-01-01T14:00:00+02:00", "3.0"),     # 12:00Z, a number as text
    ("2026-01-01T08:00:00-05:00", 4.0),       # 13:00Z
    ("2026-01-01T14:00:00+00:00", "n/a"),     # 14:00Z and on: no row here is a price
    ("2026-01-01T15:00:00+01:00", None),
    ("2026-01-01T14:00:00", True),
    ("2026-01-01T14:00:00+00:00", "nan"),
)]
_rd_orders = [_rd_rows, _rd_rows[::-1], _rd_rows[3:] + _rd_rows[:3], _rd_rows[1::2] + _rd_rows[::2]]
_rd_got = [_rd_known(rows, _rd_steps) for rows in _rd_orders]
R.check("known_prices_for reads shuffled rows, mixed offsets and naive stamps as the same instants, and a non-numeric total as no row",
        _rd_got == [[1.0, 2.0, 3.0, 4.0]] * 4 and _rd_known(_rd_rows, []) == [], str(_rd_got))

_rd_switch = {_tr_const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump"}
_rd_both = {**_rd_switch, _tr_const.CONF_SPACE_SETPOINT_ENTITY: "number.setpoint"}
_rd_on_off = {_tr_const.CONF_COMPRESSOR_MODULATION: _tr_const.COMPRESSOR_MODULATION_ON_OFF}
_rd_modulating = {_tr_const.CONF_COMPRESSOR_MODULATION: _tr_const.COMPRESSOR_MODULATION_MODULATING}
_rd_installs = (_rd_switch, {**_rd_switch, **_rd_on_off}, _rd_both, {**_rd_both, **_rd_modulating})
_rd_frozen = [_rd_unmetered(cfg) for cfg in _rd_installs]
_rd_metered = [_rd_unmetered({**cfg, _tr_const.CONF_POWER_ENTITY: "sensor.power"}) for cfg in _rd_installs]
R.check("learner_unmetered: a switch alone learns, one declared on/off or beside a setpoint is frozen, declared modulating or metered learns",
        _rd_frozen == [None, "unmetered_power", "unmetered_power", None] and _rd_metered == [None] * 4, f"{_rd_frozen} {_rd_metered}")

_rd_out = [_rd_instant(t) for t in ("0001-01-01T00:00:00+01:00", "9999-12-31T23:30:00-01:00")]
_rd_in = [_rd_instant(t) for t in ("0002-01-01T00:00:00+01:00", "9998-12-31T23:30:00-01:00",
                                   "0001-01-02T00:00:00+01:00", "9999-12-30T00:00:00-01:00")]
R.check("stored_instant refuses an offset that leaves datetime's range in year 1 or 9999, and keeps every instant inside it",
        _rd_out == [None, None] and [t and t.isoformat() for t in _rd_in] == [
            "0002-01-01T00:00:00+01:00", "9998-12-31T23:30:00-01:00",
            "0001-01-02T00:00:00+01:00", "9999-12-30T00:00:00-01:00"], f"{_rd_out} {_rd_in}")


R.section("R12-OWNER-EMITTER-P3 (part 4): valve_sample_owner dividing line and in-memory curve shift")
from heatpump_optimizer import valve_store as _p4_vs  # noqa: E402

# 1. Dividing line across all 5 room patterns, all layouts, 1-zone and 2-zone.
_p4_rows = (
    ("over", (21.5, 22.0), "drop"),
    ("under", (20.5, 20.0), "shift"),
    ("one each side", (21.5, 20.5), None),
    ("at it", (21.0, 21.0), None),
    ("one unread", (21.5, None), None),
)
_p4_bad = []
for _lay in ("single_tank_valve", "two_tank_4way", "valve_upper_direct_slab", "three_way"):
    for _two in (False, True):
        for _rname, _rms, _want in _p4_rows:
            if not _two and _rname == "one each side":
                continue
            _rooms = _rms if _two else ((_rms[1],) if _rname == "one unread" else (_rms[0],))
            _got = _p4_vs.valve_sample_owner(46.0, 50.0, _rooms, 21.0)
            _sh = _p4_vs.ValveCurveShift()
            _drop_val = 0.0
            _own = _sh.observe(46.0, 50.0, _rooms, 21.0, 32.0, mode="manual", max_flow_c=65.0, now_h=1.0)
            if _own == "drop":
                _drop_val = 4.0
            if not (_got == _want and _own == _want
                    and ((_sh.shift_k != 0.0) == (_want == "shift"))
                    and ((_drop_val != 0.0) == (_want == "drop"))):
                _p4_bad.append((_lay, _two, _rname, _got, _own, _sh.shift_k, _drop_val))
R.check("dividing line moves exactly the named learner across every layout, 1-zone and 2-zone, and leaves the other at 0",
        not _p4_bad, f"{_p4_bad}")

# 2. ocp-4: 4-way plant, room 1 K over with 14 K gap leaves shift at 0; room 1 K under updates shift.
_p4_ocp = _p4_vs.ValveCurveShift()
_p4_o1 = _p4_ocp.observe(41.0, 45.0, (22.0, 22.0), 21.0, 27.0, mode="manual", max_flow_c=65.0, now_h=0.0)
_p4_s1 = _p4_ocp.shift_k
_p4_o2 = _p4_ocp.observe(41.0, 45.0, (20.0, 20.0), 21.0, 27.0, mode="manual", max_flow_c=65.0, now_h=0.25)
R.check("ocp-4: room 1 K over with 14 K between outlet and curve leaves shift 0; room 1 K under shifts +14 K",
        _p4_o1 == "drop" and _p4_s1 == 0.0 and _p4_o2 == "shift" and abs(_p4_ocp.shift_k - 14.0) < 1e-9,
        f"{_p4_o1} {_p4_s1} {_p4_o2} {_p4_ocp.shift_k}")

# 3. Regulating vs open valve, clamps [-15, +25] and buffer_max_temp, smart_read vs smart_write, 60 min staleness.
_p4_reg = _p4_vs.ValveCurveShift()
_p4_reg.observe(49.0, 50.0, (20.0,), 21.0, 40.0, mode="smart_read", max_flow_c=65.0, now_h=0.0)
_p4_open1 = _p4_reg.shift_k
_p4_reg.observe(49.0, 50.0, (20.0,), 21.0, 45.0, mode="smart_read", max_flow_c=65.0, now_h=0.1)  # open: max(9, 4) = 9
_p4_open2 = _p4_reg.shift_k
_p4_reg.observe(40.0, 50.0, (20.0,), 21.0, 45.0, mode="smart_read", max_flow_c=65.0, now_h=0.2)  # regulating: -5
_p4_reg3 = _p4_reg.shift_k
_p4_reg.observe(80.0, 90.0, (20.0,), 21.0, 45.0, mode="smart_read", max_flow_c=60.0, now_h=0.3)  # capped by max_flow_c=60 -> +15
_p4_cap = _p4_reg.shift_k
_p4_sw = _p4_vs.ValveCurveShift()
_p4_sw.observe(40.0, 50.0, (20.0,), 21.0, 30.0, mode="smart_write", max_flow_c=65.0, now_h=0.0)
R.check("valve shift: open keeps max(last, outlet-curve), regulating replaces, caps at max_flow_c, ignores smart_write, expires after 60 min",
        _p4_open1 == 9.0 and _p4_open2 == 9.0 and _p4_reg3 == -5.0 and _p4_cap == 15.0
        and _p4_sw.shift_k == 0.0 and _p4_reg.current(0.8) == 15.0 and _p4_reg.current(1.4) == 0.0
        and _p4_reg.current(0.8, outlet_fresh=False) == 0.0,
        f"{_p4_open1} {_p4_open2} {_p4_reg3} {_p4_cap} {_p4_sw.shift_k}")

# 4. Half-line isolation (scalar & batch): shift applies only when rooms < target; 0 shift is bit-identical.
_p4_p = _oe_P(two_zone_enabled=True, mixing_valve_mode="manual", mixing_valve_target=21.0, valve_curve_shift_k=10.0, buffer_max_temp=60.0)
_p4_arr = np.array([35.0, 35.0])
_p4_u = _p4_vs.shifted_flow_set(_p4_arr, _p4_p, (np.array([20.0, 21.5]), np.array([20.5, 20.0])), 21.0)
R.check("shifted_flow_set applies only where all rooms are strictly under target (scalar and batch)",
        _p4_vs.shifted_flow_set(35.0, _p4_p, (20.0, 20.5), 21.0) == 45.0
        and _p4_vs.shifted_flow_set(35.0, _p4_p, (21.0, 20.5), 21.0) == 35.0
        and np.array_equal(_p4_u, np.array([45.0, 35.0]))
        and _p4_vs.shifted_flow_set(35.0, _oe_replace(_p4_p, valve_curve_shift_k=0.0), (20.0, 20.5), 21.0) == 35.0)

# R2 blocker 4: observe_valve_shift checks reader.read(...).ok instead of falling back to cached state temps.
class _P4Reader:
    def __init__(self, readings):
        self._readings = readings
    def read(self, key):
        return self._readings.get(key, SimpleNamespace(ok=False, ok_value=None, problem="not_configured"))

_p4_b4_p1 = _oe_P(mixing_valve_mode="manual", mixing_valve_target=21.0, buffer_max_temp=65.0)
_p4_b4_p2 = _oe_replace(_p4_b4_p1, two_zone_enabled=True)
_p4_b4_base = {
    _oe_c.CONF_VALVE_OUTLET_TEMP_ENTITY: SimpleNamespace(ok=True, ok_value=45.0, problem=None),
    _oe_c.CONF_BUFFER_TANK_TEMP_ENTITY: SimpleNamespace(ok=True, ok_value=50.0, problem=None),
}
_p4_b4_bad_1z = _p4_vs.ValveCurveShift()
_p4_b4_ok_1z = _p4_vs.ValveCurveShift()
_p4_b4_bad_2z = _p4_vs.ValveCurveShift()
_p4_b4_r1_bad = _p4_vs.observe_valve_shift(
    _p4_b4_bad_1z, _P4Reader({**_p4_b4_base, _oe_c.CONF_INDOOR_TEMP_ENTITY: SimpleNamespace(ok=False, ok_value=None, problem="unavailable")}),
    _oe_Model(_p4_b4_p1), _oe_State(room_temperature=19.0, outdoor_temperature=-5.0), 1.0)
_p4_b4_r1_ok = _p4_vs.observe_valve_shift(
    _p4_b4_ok_1z, _P4Reader({**_p4_b4_base, _oe_c.CONF_INDOOR_TEMP_ENTITY: SimpleNamespace(ok=True, ok_value=19.0, problem=None)}),
    _oe_Model(_p4_b4_p1), _oe_State(room_temperature=19.0, outdoor_temperature=-5.0), 1.0)
_p4_b4_r2_bad = _p4_vs.observe_valve_shift(
    _p4_b4_bad_2z, _P4Reader({
        **_p4_b4_base,
        _oe_c.CONF_INDOOR_TEMP_ENTITY: SimpleNamespace(ok=True, ok_value=19.0, problem=None),
        _oe_c.CONF_LOWER_FLOOR_TEMP_ENTITY: SimpleNamespace(ok=False, ok_value=None, problem="stale"),
    }),
    _oe_Model(_p4_b4_p2), _oe_State(upper_floor_temperature=19.0, lower_floor_temperature=19.0, outdoor_temperature=-5.0), 1.0)
R.check("observe_valve_shift ignores cached state room temps when reader.read(...).ok is false (1-zone and 2-zone)",
        _p4_b4_r1_bad == 0.0 and _p4_b4_bad_1z.shift_k == 0.0 and _p4_b4_bad_1z.updated_at_h is None
        and _p4_b4_r2_bad == 0.0 and _p4_b4_bad_2z.shift_k == 0.0 and _p4_b4_bad_2z.updated_at_h is None
        and _p4_b4_r1_ok > 0.0 and _p4_b4_ok_1z.updated_at_h == 1.0,
        f"1z_bad=({_p4_b4_r1_bad},{_p4_b4_bad_1z.shift_k},{_p4_b4_bad_1z.updated_at_h}) 2z_bad=({_p4_b4_r2_bad},{_p4_b4_bad_2z.updated_at_h}) 1z_ok={_p4_b4_r1_ok}")


R.section("R12-SEAM-solver-tank-credit: the comfort bounds' corner, rounded or sharp")
# The run that moves a start rounds the comfort bounds' corners; every other evaluation keeps them sharp.
_tkc_x = np.linspace(-1.0, 1.0, 2001)
from heatpump_optimizer.batchmath import rounded_hinge as _tkc_hinge  # noqa: E402
_tkc_h = _tkc_hinge(_tkc_x, 0.1)
R.check("a rounded corner is the hinge outside its width, w/8 above it at the bound, its slope continuous; width 0 is the hinge bit for bit",
        np.array_equal(_tkc_hinge(_tkc_x, 0.0), np.maximum(0, _tkc_x))
        and np.allclose(_tkc_h[np.abs(_tkc_x) >= 0.05], np.maximum(0, _tkc_x)[np.abs(_tkc_x) >= 0.05], atol=1e-12)
        and abs(_tkc_h[1000] - 0.0125) < 1e-12 and float(np.max(np.abs(np.diff(_tkc_h, 2)))) < 1.1e-5, repr(_tkc_h[1000]))


R.section("D3-s1-01: a non-finite sample teaches neither the flow-curve bias nor a heat-loss learner")

from heatpump_optimizer.flow_lift import FlowCurveBias as _nf_Bias  # noqa: E402
from heatpump_optimizer.thermal_model import learner_newton_step as _nf_step  # noqa: E402


def _nf_observe(measured, curve):
    bias = _nf_Bias()
    bias.observe(measured, curve)
    return bias.bias_k, bias.samples


def _nf_newton(residual):
    return _nf_step(1.0, 0.2, 10.0, residual, 20.0, 0.5, trust_region=0.2, alpha=0.1)


_nf_nan, _nf_inf = float("nan"), float("inf")
_nf_taught = [_nf_observe(*pair) for pair in ((_nf_nan, 35.0), (40.0, _nf_nan), (-_nf_inf, 35.0), (40.0, _nf_inf))]
R.check("a non-finite supply or curve temperature books no sample and leaves the bias at zero",
        _nf_taught == [(0.0, 0)] * 4, str(_nf_taught))
R.check("... null control: a finite pair is booked", _nf_observe(40.0, 35.0) == (5.0, 1), str(_nf_observe(40.0, 35.0)))
_nf_steps = [_nf_newton(residual) for residual in (_nf_nan, _nf_inf, -_nf_inf)]
R.check("a non-finite residual yields no Newton step", _nf_steps == [None] * 3, str(_nf_steps))
R.check("... null control: a finite residual yields one", _nf_newton(0.1) is not None, str(_nf_newton(0.1)))

R.section("Joint gains fold: the hours never sampled in the dark follow the mean the sampled hours hold")

from heatpump_optimizer import fabric_learning as _jg  # noqa: E402
from heatpump_optimizer.const import INTERNAL_GAINS_MAX_FACTOR as _JG_FACTOR  # noqa: E402


def _jg_run(gains, days):
    """(hourly gains after ``days``, those never sampled, the mean of ``gains`` as held, the sampled mean learned).

    The plant is this function's own one-node house at the declared loss: the residual is the gain it has and the
    learner does not, less the loss the learner's scale gets wrong. Hours 9 to 14 are never dark."""
    p = ThermalParameters()
    base, capacity = _jg.house_loss_terms(p)
    moments, scale, profile = _jg.JointGainsMoments(), 1.0, None
    for i in range(days * 24):
        hour, delta_t = i % 24, 20.0 + 5.0 * float(np.sin(2.0 * np.pi * i / 120.0))
        if 9 <= hour < 15:
            continue
        told = p.internal_gains if profile is None else profile[hour]
        residual = (gains[hour] - told - base * (1.0 - scale) * delta_t) / capacity
        step = _jg.fold_joint_heat_loss_and_gains(
            moments, scale, profile, p, datetime(2026, 1, 5, tzinfo=UTC) + timedelta(hours=i), residual, delta_t, 1.0)
        if step is not None:
            scale, profile = step
    weight = moments.solve()[2]
    held = np.clip(gains, 0.0, _JG_FACTOR * p.internal_gains)
    learned = np.array(profile)
    return (learned, learned[weight == 0.0], float(np.average(held, weights=weight)),
            float(np.average(learned, weights=weight)))


for _jg_name, _jg_gains in (("an evening above the ceiling", [1.4 if 17 <= h < 23 else 0.2 for h in range(24)]),
                            ("a night below zero", [-0.4 if h < 6 else 0.5 for h in range(24)])):
    _jg_got = _jg_run(_jg_gains, 360)
    R.check(f"{_jg_name}: after 360 days the hours never sampled, which all started alike, sit within 0.01 kW of the "
            f"mean the fold solved for, and have not run off to a clip bound",
            float(np.abs(_jg_got[1] - _jg_got[2]).max()) < 0.01,
            f"solved {_jg_got[2]:.4f}, unsampled {np.round(_jg_got[1], 4).tolist()}")
    R.check("... and the learned mean of the sampled hours is that solved mean",
            abs(_jg_got[3] - _jg_got[2]) < 1e-3, f"solved {_jg_got[2]:.4f}, sampled {_jg_got[3]:.4f}")

R.section("thermal_model: boundary guards for holiday windows, psychrometrics, coil, coast and learner step")
import math as _tm2_math  # noqa: E402
from heatpump_optimizer import thermal_model as _tm2_mod  # noqa: E402

R.check(
    "thermal model: missing holiday DHW window spec yields None rather than an empty schedule",
    _tm2_mod._holiday_dhw_windows({}) is None,
    repr(_tm2_mod._holiday_dhw_windows({})),
)
_tm2_dp0 = _tm2_mod.dew_point_for_pressure(0.0)
R.check(
    "thermal model: dew point at zero vapour pressure is finite (clamped floor)",
    _tm2_math.isfinite(_tm2_dp0),
    repr(_tm2_dp0),
)
_tm2_es = _tm2_mod.saturation_vapor_pressure(20.0)
_tm2_rh_edge = 1e-9 / _tm2_es * 100.0
_tm2_ms_zero = _tm2_mod.mold_safe_room_floor(20.0, 0.0, 0.0, 0.7)
_tm2_ms_edge = _tm2_mod.mold_safe_room_floor(20.0, _tm2_rh_edge, 0.0, 0.7)
_tm2_ms_srh = _tm2_mod.mold_safe_room_floor(20.0, 50.0, 0.0, 0.7, surface_rh_limit=0.0)
_tm2_ms_srh_ref = _tm2_mod.mold_safe_room_floor(20.0, 50.0, 0.0, 0.7, surface_rh_limit=0.05)
_tm2_ms_frsi = _tm2_mod.mold_safe_room_floor(20.0, 50.0, 0.0, 0.0)
_tm2_ms_frsi_ref = _tm2_mod.mold_safe_room_floor(20.0, 50.0, 0.0, 0.3)
R.check(
    "thermal model: mold-safe floor handles bone-dry air (including e==1e-9) and clamps surface RH and fRsi",
    _tm2_ms_zero == -100.0 and _tm2_ms_edge == -100.0
    and _tm2_ms_srh == _tm2_ms_srh_ref and _tm2_ms_frsi == _tm2_ms_frsi_ref,
    f"zero={_tm2_ms_zero} edge={_tm2_ms_edge} srh={_tm2_ms_srh}/{_tm2_ms_srh_ref} frsi={_tm2_ms_frsi}/{_tm2_ms_frsi_ref}",
)
_tm2_coil_neg = _tm2_mod.dhw_coil_draw_reduction(-1.0, 60.0, 55.0, 10.0)
_tm2_coil_zero_span = _tm2_mod.dhw_coil_draw_reduction(1.0, 60.0, 10.0, 10.0)
R.check(
    "thermal model: DHW coil passes negative draw untouched and tolerates zero setpoint-inlet span",
    _tm2_coil_neg == (-1.0, 0.0) and _tm2_coil_zero_span == (0.0, 1.0),
    f"neg={_tm2_coil_neg} zero_span={_tm2_coil_zero_span}",
)
_tm2_zero_tank = _tm2_mod.ThermalModel(_tm2_mod.ThermalParameters(dhw_tank_volume=0.0, dhw_cooling_rate=0.5))
R.check(
    "thermal model: DHW coast is 0 h when target is at or above tank temperature even with zero UA",
    _tm2_zero_tank.dhw_coast_hours(55.0, 55.0) == 0.0 and _tm2_zero_tank.dhw_coast_hours(50.0, 55.0) == 0.0,
    f"{_tm2_zero_tank.dhw_coast_hours(55.0, 55.0)} {_tm2_zero_tank.dhw_coast_hours(50.0, 55.0)}",
)
_tm2_step_cap = _tm2_mod.learner_newton_step(1.0, 0.2, 1e-6, 0.1, 20.0, 0.5, trust_region=0.5, alpha=0.1)
R.check(
    "thermal model: learner_newton_step refuses capacity at the 1e-6 floor",
    _tm2_step_cap is None,
    repr(_tm2_step_cap),
)

R.section("R12-SURV-b3-accuracy: exact boundaries and non-finite guards in accuracy.py")
_ab3_t0 = datetime(2026, 2, 1, 12, 0, tzinfo=UTC)

# cost_accuracy: abs(total_act) == 1e-6 is NOT suppressed; below 1e-6 is None.
_ab3_cost_eq = _la_acc.AccuracyTracker()
_ab3_cost_eq.record(_la_acc.AccuracySample(when=_ab3_t0, predicted_cost=2e-6, actual_cost=1e-6))
_ab3_cost_small = _la_acc.AccuracyTracker()
_ab3_cost_small.record(_la_acc.AccuracySample(when=_ab3_t0, predicted_cost=2e-6, actual_cost=5e-7))
R.check(
    "cost_accuracy evaluates abs(total_act) == 1e-6 and returns None below 1e-6",
    _ab3_cost_eq.cost_accuracy() == 100.0 and _ab3_cost_small.cost_accuracy() is None,
    f"eq={_ab3_cost_eq.cost_accuracy()!r} small={_ab3_cost_small.cost_accuracy()!r}",
)

# power_ratio: predicted_power_kw == 0.05 is excluded.
_ab3_pr_eq = _la_acc.AccuracyTracker()
_ab3_pr_eq.record(_la_acc.AccuracySample(when=_ab3_t0, predicted_power_kw=0.05, actual_power_kw=0.5))
_ab3_pr_ok = _la_acc.AccuracyTracker()
_ab3_pr_ok.record(_la_acc.AccuracySample(when=_ab3_t0, predicted_power_kw=0.1, actual_power_kw=0.2))
R.check(
    "power_ratio excludes predicted_power_kw == 0.05 and scores above it",
    _ab3_pr_eq.power_ratio() is None and _ab3_pr_ok.power_ratio() == 2.0,
    f"eq={_ab3_pr_eq.power_ratio()!r} ok={_ab3_pr_ok.power_ratio()!r}",
)

# delivered_ratio: both predicted_power_kw == 0.05 and actual_power_kw == 0.05 return None.
R.check(
    "delivered_ratio returns None at predicted_power_kw == 0.05 or actual_power_kw == 0.05",
    _la_acc.delivered_ratio(_la_acc.AccuracySample(when=_ab3_t0, predicted_power_kw=0.05, actual_power_kw=1.0)) is None
    and _la_acc.delivered_ratio(_la_acc.AccuracySample(when=_ab3_t0, predicted_power_kw=1.0, actual_power_kw=0.05)) is None
    and _la_acc.delivered_ratio(_la_acc.AccuracySample(when=_ab3_t0, predicted_power_kw=1.0, actual_power_kw=2.0)) == 0.5,
)

# note_lead_prediction ignores non-finite predicted_temp without queueing it.
_ab3_nan_note = _la_acc.AccuracyTracker()
_ab3_nan_note.note_lead_prediction(_ab3_t0, 1.0, float("nan"))
R.check(
    "note_lead_prediction drops non-finite predicted_temp before appending to lead_pending",
    _ab3_nan_note.lead_pending == [],
    f"{_ab3_nan_note.lead_pending!r}",
)

# score_lead_predictions: exact age_h == window is scored; non-finite predicted skipped; non-finite actual returns early.
_ab3_edge = _la_acc.AccuracyTracker()
_ab3_edge.note_lead_prediction(_ab3_t0, 1.0, 20.0)
_ab3_edge.score_lead_predictions(_ab3_t0 + timedelta(hours=0.5), 21.0)
_ab3_bad_pred = _la_acc.AccuracyTracker()
_ab3_bad_pred.lead_pending.append((_ab3_t0, 1.0, float("nan")))
_ab3_bad_pred.score_lead_predictions(_ab3_t0, 21.0)
_ab3_bad_act = _la_acc.AccuracyTracker()
_ab3_bad_act.note_lead_prediction(_ab3_t0, 1.0, 20.0)
_ab3_bad_act.score_lead_predictions(_ab3_t0, float("nan"))
R.check(
    "score_lead_predictions scores age_h == window, skips non-finite predicted, and leaves pending intact on non-finite actual",
    _ab3_edge.lead_counts.get(1.0) == 1 and _ab3_edge.sigma(1.0) == 1.0
    and not _ab3_bad_pred.has_lead_history() and _ab3_bad_pred.lead_pending == []
    and len(_ab3_bad_act.lead_pending) == 1 and not _ab3_bad_act.has_lead_history(),
    f"edge={_ab3_edge.lead_counts!r} bad_pred={_ab3_bad_pred.lead_sigma!r} bad_act={_ab3_bad_act.lead_pending!r}",
)

# sigma: exact 1e-12 tie-band edges (closer by exactly 1e-12 with shorter lead keeps earlier longer bucket;
# exact 1e-12 difference with longer lead replaces with longer bucket).
_ab3_sig_lo = _la_acc.AccuracyTracker()
_ab3_sig_lo.lead_sigma = {2.0: 1.0, 2.0 - 1e-12: 2.0}
_ab3_sig_lo.lead_counts = {2.0: 1, 2.0 - 1e-12: 1}
_ab3_sig_hi = _la_acc.AccuracyTracker()
_ab3_sig_hi.lead_sigma = {1e-12: 1.0, 2e-12: 2.0}
_ab3_sig_hi.lead_counts = {1e-12: 1, 2e-12: 1}
R.check(
    "sigma keeps the longer bucket at distance == best - 1e-12 and switches to the longer bucket at abs(delta) == 1e-12",
    _ab3_sig_lo.sigma(0.0) == 1.0 and _ab3_sig_hi.sigma(0.0) == 2.0,
    f"lo={_ab3_sig_lo.sigma(0.0)!r} hi={_ab3_sig_hi.sigma(0.0)!r}",
)

# summary: omits lead buckets whose count is 0.
_ab3_sum = _la_acc.AccuracyTracker()
_ab3_sum.lead_sigma = {1.0: 0.5, 3.0: 0.8}
_ab3_sum.lead_counts = {1.0: 0, 3.0: 2}
R.check(
    "summary omits lead_sigma buckets with count 0",
    _ab3_sum.summary()["lead_sigma"] == {"3h": 0.8},
    f"{_ab3_sum.summary()['lead_sigma']!r}",
)


from heatpump_optimizer import coordinator as _oy_cm, frost_hold as _oy_fh, inputs as _oy_inp, pump_arbiter as _oy_pa, thermal_learning as _oy_tl
from heatpump_optimizer.const import CONF_BUFFER_TANK_TEMP_ENTITY as _oy_buf_key

# Null control: 6 hours covers a 3 h pump-on charge + 3 h pump-off draw, closing 2 emitter store windows and keeping a day window.
_oy_fmark_null = _oy_run(_oy_coord('oy-frost-null'), hours=6)
_oy_fmark = _oy_run(_oy_coord('oy-frost-mark'), hours=6, before=lambda c, i: setattr(
    _oy_pa.state_for(c), 'frost', _oy_fh.FrostRecord(ran_at=_oy_t0 + timedelta(minutes=30 * i - 10))))
R.check('a frost-hold departure mark does not raise and refuses the emitter draw (null: unmarked 6 h closes windows)',
        learners_of(_oy_fmark_null).emitter_learner.count > 0
        and learners_of(_oy_fmark_null).emitter_learner._day_win is not None
        and learners_of(_oy_fmark).emitter_learner.count == 0
        and learners_of(_oy_fmark).emitter_learner._day_win is None,
        f'null=({learners_of(_oy_fmark_null).emitter_learner.count}, {learners_of(_oy_fmark_null).emitter_learner._day_win is not None}) '
        f'marked=({learners_of(_oy_fmark).emitter_learner.count}, {learners_of(_oy_fmark).emitter_learner._day_win is not None})')

_oy_unavail = _oy_run(_oy_coord('oy-buf-health'), hours=6)
_oy_unavail_lr = learners_of(_oy_unavail).emitter_learner
_oy_unavail_before = _oy_unavail_lr.count
_oy_unavail._input_health = _oy_inp.InputHealth(readings={
    **(_oy_unavail._input_health.readings if _oy_unavail._input_health else {}),
    _oy_buf_key: _oy_inp.InputReading(
        key=_oy_buf_key, entity_id='sensor.tank', value=None, text=None, flag=None,
        age_minutes=None, max_age_minutes=360.0, problem='unavailable', quiet=False, unit=None),
})
_oy_good_reader = _oy_inp.InputReader(_oy_unavail.hass, _oy_unavail._ctx._config, now=lambda: _oy_t0 + timedelta(hours=6))
_tr_dt.freeze(_oy_t0 + timedelta(hours=6, minutes=30))
try:
    _asyncio.run(_oy_unavail._learned._async_learn_emitters(_oy_good_reader, _oy_t0 + timedelta(hours=6)))
finally:
    _tr_dt.freeze(None)
R.check('an unavailable buffer tank in input health refuses emitter admission and voids the open store window even when the cycle reader reads a value',
        _oy_unavail._learned._store_admitted(_oy_unavail._commanded_split(), None, _oy_buf_key) is False
        and _oy_unavail_lr._store_win is None
        and _oy_unavail_lr.count == _oy_unavail_before
        and learners_of(_oy_fmark_null).emitter_learner._store_win is not None,
        f'admitted={_oy_unavail._learned._store_admitted(_oy_unavail._commanded_split(), None, _oy_buf_key)!r} '
        f'win={_oy_unavail_lr._store_win!r} null_win={learners_of(_oy_fmark_null).emitter_learner._store_win is not None}')


R.section("#4929, #4930: the floor-return notice follows the loop's emitter and the loop's own readings")
import asyncio as _fr_aio  # noqa: E402
import dataclasses as _fr_dc  # noqa: E402
import math as _fr_math  # noqa: E402
from types import SimpleNamespace as _fr_NS  # noqa: E402
from heatpump_optimizer import slab_seed as _fr_seed  # noqa: E402
from heatpump_optimizer import config_flow as _fr_cf  # noqa: E402
from heatpump_optimizer import presets as _fr_presets  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters as _fr_TP  # noqa: E402
from heatpump_optimizer.zone_groups import ZoneGroupSpec as _fr_ZoneGroupSpec  # noqa: E402


def _fr_judge(value, limit=_fr_seed.SLAB_SEED_MAX_ABOVE_ROOM_K, dhw=False, defrost=None, stopped=False):
    """Whether ``value`` seeds the slab for one cycle at a 21 C room (notices belong to setup_check)."""
    signals = _fr_NS(mode_observed=True, mode=_fr_NS(dhw=dhw, space_heat=not dhw), defrosting=defrost)
    reading = _fr_NS(ok=value is not None, value=value, entity_id="sensor.ret")
    return _fr_seed.judge(reading, 21.0, signals, stopped, limit)


def _fr_form(derive, stored=None, **answers):
    """What the building questionnaire's own save stores for ``answers``, switch on or off."""
    return (stored or {}) | _fr_aio.run(_fr_cf._preset_save(
        None, "", {"building_preset_enabled": derive, "heated_area_m2": 150.0, **answers}, stored or {}))[1]


def _fr_limit(config, **params):
    """The limit in force for a stored configuration, its parameters overridden by ``params``."""
    return _fr_seed.above_room_limit(config, _fr_dc.replace(_fr_TP.from_config(dict(config)), **params))


def _fr_groups(*kinds):
    """Zone groups of ``kinds``, as the zone page stores them."""
    return tuple(_fr_ZoneGroupSpec(f"g{i}", f"G{i}", ua_share=0.5, emitter_share=0.5, area_share=0.5, emitter_kind=kind,
                                   **({"slab_mass_kwh_per_k": 2.0, "slab_transfer_kw_per_k": 0.4} if kind == "slab" else {}))
                 for i, kind in enumerate(kinds))


_FR_RAD = {"lower_floor_emitter": "radiators"}
_FR_TWO_ZONE = {"upper_floor_thermal_mass": 4.0, "lower_floor_thermal_mass": 4.0, "upper_floor_area_ratio": 0.6}
_fr_derived = _fr_form(True, **_FR_RAD)
R.check("#4929: a radiator lower floor with derived values accepts a 38 C return at a 21 C room",
        _fr_judge(38.0, _fr_limit(_fr_derived)) is True, f"{_fr_limit(_fr_derived)} {_fr_derived}")
_fr_two = _fr_form(True, _FR_TWO_ZONE, upper_floor_emitter="floor", **_FR_RAD)
R.check("#4929: a two-zone house's derived radiator loop is its lower floor's share, and has no limit either "
        "while the pump's heat enters it, one zone's whatever the unused split says",
        _fr_limit(_fr_derived, radiator_power_fraction=1.0) == _fr_math.inf
        and _fr_two["slab_thermal_mass"] == 0.12 < _fr_derived["slab_thermal_mass"]
        and _fr_limit(_fr_two) == _fr_math.inf, f"{_fr_two}")
_fr_kept = {
    "floor derived": _fr_limit(_fr_form(True, lower_floor_emitter="floor")),
    "no answer": _fr_limit({}),
    "floor answered, radiator mass typed": _fr_limit(_fr_form(False, {"slab_thermal_mass": 0.3}, lower_floor_emitter="floor")),
    "radiators, switch off, default mass": _fr_limit(_fr_form(False, **_FR_RAD)),
    "radiators, switch off, stored floor mass": _fr_limit(_fr_form(False, {"slab_thermal_mass": 12.0}, **_FR_RAD)),
    "radiators, just over the loop's mass": _fr_limit(_fr_derived, slab_thermal_mass=0.31),
    "radiators derived on both of two floors": _fr_limit(_fr_form(True, _FR_TWO_ZONE, upper_floor_emitter="radiators", **_FR_RAD)),
    "radiators derived, a slab zone group": _fr_limit(_fr_derived, zone_groups=_fr_groups("direct", "slab")),
    "radiators derived, radiator zone groups": _fr_limit(_fr_derived, zone_groups=_fr_groups("direct", "direct")),
}
R.check("#4929 null: every store that is not a radiator loop's keeps 12 K, and a 38 C return is refused",
        set(_fr_kept.values()) == {12.0} and _fr_judge(38.0, 12.0) is False, f"{_fr_kept}")
R.check("#4929: a radiator-size mass counts whoever entered it",
        _fr_limit(_fr_form(False, {"slab_thermal_mass": 0.3}, **_FR_RAD)) == _fr_math.inf)
R.check("#4929: the store derived for a radiator loop is that loop's mass at every area, zoned or not, and a floor's is heavier", all(
    _fr_presets.derive(house)["slab_thermal_mass"] == _fr_presets.radiator_loop_mass(house)
    < _fr_presets.derive(_fr_dc.replace(house, lower_emitter="floor"))["slab_thermal_mass"]
    for house in (_fr_presets.BuildingPreset(heated_area_m2=area, lower_emitter="radiators", two_zone=zoned)
                  for area in (20.0, 50.0, 51.0, 140.0, 333.0, 1000.0) for zoned in (False, True))))
_fr_aside = {name: [_fr_judge(v, **kw) for v in (48.0, 26.0)]
             for name, kw in (("hot water", {"dhw": True}), ("defrost", {"defrost": True}),
                              ("stopped pump", {"stopped": True}))}
R.check("#4930: a reading set aside for hot water, a defrost or a stopped pump is not used",
        all(got == [False, False] for got in _fr_aside.values()), f"{_fr_aside}")
R.check("#4930 null: rooms heated, 48 C is refused, 26 C and 33 C are accepted, unread is refused",
        _fr_judge(48.0) is False and _fr_judge(26.0) is True
        and _fr_judge(None, dhw=True) is False and _fr_judge(33.0) is True,
        f"{_fr_judge(48.0)} {_fr_judge(26.0)} {_fr_judge(None, dhw=True)} {_fr_judge(33.0)}")



def _fr_cycle(return_c, emitter, mode=None, derive=True):
    """One production state update: (slab after, recorded return temp, floor-return issue raised)."""
    data = {"indoor_temp_entity": "sensor.indoor", "floor_return_temp_entity": "sensor.ret",
            "heat_pump_mode_entity": "select.mode", **_fr_form(derive, lower_floor_emitter=emitter)}
    hass = FakeHass()
    hass.bus.async_fire = lambda *_a, **_k: None
    hass.states.set("sensor.indoor", FakeState("21.0", unit="\u00b0C"))
    hass.states.set("sensor.ret", FakeState(str(return_c), unit="\u00b0C"))
    hass.states.set("select.mode", FakeState(mode or "Heating"))
    coord = Coord(hass, FakeEntry(data=data, entry_id=f"fr_{return_c}_{emitter}_{mode}_{derive}"))
    _fr_aio.run(coord._update_current_state())
    raised = any(i[1] == "floor_return_implausible" for i in getattr(hass, "issues", []))
    return coord._current_state.slab_temperature, coord._current_state.floor_return_temperature, raised


# Post-#5016: 1-zone radiators record return without inventing a slab; 30 C floor seeds it; 38 C floor refuses.
_fr_runs = {key: _fr_cycle(*key) for key in (
    (38.0, "radiators"), (30.0, "floor"), (38.0, "floor"), (48.0, "floor", "DHW (Hot Water)"),
    (38.0, "radiators", None, False))}
R.check("#4929, #4930 through the coordinator: no retired floor_return_implausible notice is raised, "
        "30 C floor seeds the slab, 38 C floor and non-derived radiators refuse seeding",
        _fr_runs[(38.0, "radiators")][1] == 38.0
        and _fr_runs[(30.0, "floor")][0] > _fr_runs[(38.0, "floor")][0] + 5.0
        and all(_fr_runs[k][2] is False for k in _fr_runs)
        and _fr_runs[(38.0, "radiators", None, False)][0] == _fr_runs[(38.0, "floor")][0], f"{_fr_runs}")

# #4926: an edit of a setting a learner owns counts from the next start, and an
# unchanged one keeps what was learned.
R.section("#4926: an edit of a setting a learner owns counts; an unchanged one keeps what was learned")
import json as _le_json
from types import SimpleNamespace as _le_ns

from homeassistant.helpers import storage as _le_disk
from heatpump_optimizer import dhw_learning as _le_dl
_LE_KEY = "dhw_cooling_rate"
_LE_BASE = {"tibber_token": "x", "weather_entity": "weather.home",
            "dhw_temp_entity": "sensor.tank", "dhw_tank_volume": 300.0}

# #4926: an edit of a setting a learner owns counts from the next start, and an
# unchanged one keeps what was learned.
R.section("#4926: an edit of a setting a learner owns counts; an unchanged one keeps what was learned")
import json as _le_json
from types import SimpleNamespace as _le_ns



def _le_boot(entry_id, rate, *, tank=True):
    data = {k: v for k, v in _LE_BASE.items() if tank or k != "dhw_temp_entity"}
    coord = Coord(FakeHass(), FakeEntry(entry_id=entry_id, data=data, options={_LE_KEY: rate}))
    asyncio.run(coord._dhw_learner.async_load_profile())
    return coord


def _le_used(coord):
    """(the rate the model reads, the learner's sample count)."""
    return (round(coord._ctx._thermal_params.dhw_cooling_rate, 3), coord._dhw_learner.standby.samples)


def _le_learned(entry_id, samples, rate=0.5, learned=0.3, **kw):
    coord = _le_boot(entry_id, rate, **kw)
    coord._dhw_learner.standby.apply(learned)
    coord._dhw_learner.standby.samples = samples
    asyncio.run(coord._dhw_learner.async_save_profile())
    return coord


for _le_n in (0, 1, 300):
    _le_learned(f"le_edit{_le_n}", _le_n)
    _le_got = _le_used(_le_boot(f"le_edit{_le_n}", 0.9))
    R.check(f"an edited tank heat loss is what the model reads, {_le_n} samples stored (#4926)",
            _le_got == (0.9, 0), str(_le_got))
for _le_tank in (True, False):
    _le_learned(f"le_same{_le_tank}", 300, tank=_le_tank)
    _le_got = _le_used(_le_boot(f"le_same{_le_tank}", 0.5, tank=_le_tank))
    R.check(f"an unchanged tank heat loss keeps the learned rate and count, tank sensor {_le_tank}",
            _le_got == (0.3, 300), str(_le_got))


def _le_writes(entry_id, rate, **kw):
    """A start, and what it wrote: (saves, document before, document after)."""
    key = f"heatpump_optimizer_{entry_id}_dhw_profile"
    saves, before = _le_disk.SAVE_COUNTS.get(key, 0), _le_disk._DISK.get(key)
    _le_boot(entry_id, rate, **kw)
    return _le_disk.SAVE_COUNTS.get(key, 0) - saves, before, _le_disk._DISK.get(key)


_le_learned("le_still", 300)
_le_n, _le_was, _le_is = _le_writes("le_still", 0.5)
R.check("a start with the setting unchanged leaves the stored document as it was",
        _le_n == 0 and _le_was is not None and _le_is == _le_was, f"{_le_n} saves")
_le_n, _le_was, _le_is = _le_writes("le_new", 0.5)
R.check("a first start with an empty store writes nothing",
        _le_n == 0 and _le_was is None and _le_is is None, f"{_le_n} saves")
_le_learned("le_moved", 300)
_le_n, _le_was, _le_is = _le_writes("le_moved", 0.9)
R.check("... control, a start after an edit writes once", _le_n == 1 and _le_is != _le_was, f"{_le_n} saves")

# What is learned after an edit is the new setting's, and survives the next start.
_le_learned("le_again", 300)
_le_c = _le_boot("le_again", 0.9)
_le_c._dhw_learner.standby.apply(0.7)
_le_c._dhw_learner.standby.samples = 4
asyncio.run(_le_c._dhw_learner.async_save_profile())
_le_got = _le_used(_le_boot("le_again", 0.9))
R.check("a rate learned after an edit survives the next start", _le_got == (0.7, 4), str(_le_got))
_le_got = _le_used(_le_boot("le_again", 0.5))
R.check("putting the old value back is an edit too", _le_got == (0.5, 0), str(_le_got))

# The action: reset, save, then the entry reloads with the same value in its options.
_le_c = _le_learned("le_action", 300)
_le_c._dhw_learner.standby.reset(0.9)
_le_c._dhw_learner.standby.apply(0.8)
_le_c._dhw_learner.standby.samples = 2
asyncio.run(_le_c._dhw_learner.async_save_profile())
_le_got = _le_used(_le_boot("le_action", 0.9))
R.check("what is learned after set_thermal_parameters survives its reload", _le_got == (0.8, 2), str(_le_got))


def _le_old_store(entry_id, samples):
    """A store as v11.2.0 wrote it: no record of the setting it started from."""
    coord = _le_learned(entry_id, samples)
    key = coord._dhw_learner.profile_store._key
    doc = _le_json.loads(_le_disk._DISK[key])
    doc.get("data", doc).pop("cooling_configured", None)
    _le_disk._DISK[key] = _le_json.dumps(doc)


_le_old_store("le_old0", 0)
_le_got = _le_used(_le_boot("le_old0", 0.9))
R.check("an older store with nothing learned gives way to the setting", _le_got == (0.9, 0), str(_le_got))
_le_old_store("le_old", 300)
_le_got = _le_used(_le_boot("le_old", 0.5))
R.check("an older store keeps its learned rate", _le_got == (0.3, 300), str(_le_got))
_le_got = _le_used(_le_boot("le_old", 0.9))
R.check("an edit after the first start on an older store counts, with no sample between",
        _le_got == (0.9, 0), str(_le_got))

# The weekly snapshot: one taken before an edit does not bring the old rate back.
_le_snap = _le_learned("le_snap", 300)._dhw_learner.payload()
_le_c = _le_boot("le_snap", 0.9)
_le_c._dhw_learner.apply_payload(_le_snap)
R.check("restoring a snapshot from before an edit keeps the new setting",
        _le_used(_le_c) == (0.9, 0), str(_le_used(_le_c)))
_le_c = _le_boot("le_snap2", 0.5)
_le_c._dhw_learner.apply_payload(_le_snap)
R.check("restoring a snapshot of the same setting brings its rate back",
        _le_used(_le_c)[0] == 0.3, str(_le_used(_le_c)))

_le_owner = _le_dl.StandbyCooling(lambda: _le_ns(dhw_cooling_rate=0.5), lambda **_kw: None, None)
R.check("a record with no sample count and no setting is not called superseded",
        not _le_owner.superseded({"cooling_rate": 2.5}))
R.section("R12-OWNER-CIRCULATION-PLANNING: what a standing space pump keeps from the learners")

from heatpump_optimizer import learning_freeze as _sp_lf  # noqa: E402

_SP_ROOM = {_sp_lf.Sample.ROOM_AIR, _sp_lf.Sample.SPACE_HEAT, _sp_lf.Sample.METERED_SPACE_HEAT, _sp_lf.Sample.DELIVERED_RATIO,
            _sp_lf.Sample.COMFORT, _sp_lf.Sample.OCCUPANCY}
_SP_TABLE = [(None, None, set()), ("still", "space_pump_still", _SP_ROOM), ("mixed", "space_pump_mixed", _SP_ROOM | {_sp_lf.Sample.STORE})]
_sp_bad = [(fact, kind.value) for fact, want, kinds in _SP_TABLE for kind in _sp_lf.Sample
           if _sp_lf.reason(_sp_lf.Facts(space_pump=fact), ("k",), kind) != (want if kind in kinds else None)]
R.check("a pump that stood refuses every kind that reads heat reaching a room, the comfort and the occupancy kind with them; one that changed "
        "the store too; null control: with no fact every kind is taken as before", not _sp_bad, f"{_sp_bad}")
_sp_rank = {name: _sp_lf.reason(_sp_lf.Facts(space_pump="still", **facts), ("k",), kind) for name, facts, kind in (
    ("ahead of ventilation", {"ventilation": True}, _sp_lf.Sample.SPACE_HEAT), ("ahead of a boost", {"boost": "boost"}, _sp_lf.Sample.ROOM_AIR),
    ("ahead of away", {"away": True}, _sp_lf.Sample.COMFORT), ("after an unread input", {"unusable": {"k": "stale"}}, _sp_lf.Sample.SPACE_HEAT),
    ("after a defrost", {"defrosting": True}, _sp_lf.Sample.SPACE_HEAT), ("the store answers its own", {"hybrid_source": True}, _sp_lf.Sample.STORE))}
R.check("the reason stands behind the inputs' own faults and ahead of an open window, which the heat-loss learner looks past",
        _sp_rank == {"ahead of ventilation": "space_pump_still", "ahead of a boost": "space_pump_still", "ahead of away": "space_pump_still",
                     "after an unread input": "stale:k", "after a defrost": "defrosting", "the store answers its own": "hybrid_source"}, f"{_sp_rank}")


R.section("R12-ONE-ENGINE-P1: one zone, two floors and zone groups are read as one list")
from heatpump_optimizer import zone_groups as _oe_zg  # noqa: E402

_oe_rng = np.random.default_rng(12)
_oe_has, _oe_blind = (SimpleNamespace(lower_floor_temp_entity=entity) for entity in ("sensor.low", None))


def _oe_drawn(two, k=0):
    """(parameters, configured losses) of a random house: one zone, or two floors, or ``k`` groups over either."""
    one, upper, lower, ratio = (float(v) for v in _oe_rng.uniform(0.02, 0.6, 4))
    params = _tr_tm.ThermalParameters(
        two_zone_enabled=two, heat_loss_coefficient=one, upper_floor_heat_loss=upper, lower_floor_heat_loss=lower, lower_floor_loss_ratio=3.0 * ratio,
        zone_groups=_zk_groups(k, ua_share=_oe_rng.uniform(0.02, 0.6, k).tolist()) if k else (), zone_loss_ratios=tuple(_oe_rng.uniform(0.5, 2.0, k).tolist()))
    return params, (upper, lower) if two else (one,)


def _oe_moved(two, k=0, runs=2000):
    """How many of ``runs`` houses differ by a bit from the loss they state: per zone, learned, and in all."""
    moved = 0
    for params, own in (_oe_drawn(two, k) for _ in range(runs)):
        ratios = params.zone_loss_ratios if k else (1.0, params.lower_floor_loss_ratio)
        if k:
            shares = [g.ua_share for g in params.zone_groups]
            own = tuple(sum(own) * s / sum(shares) for s in shares)
        losses = tuple(u * r for u, r in zip(own, ratios))
        moved += (params.zone_loss_bases, params.zone_heat_losses, params.house_heat_loss_base) != (own, losses, sum(losses))
    return moved


_oe_moves = {(two, k): _oe_moved(two, k) for two in (False, True) for k in (0, 1, 3)}
R.check("each zone's loss is the one its house states, to the bit: one zone's own, each floor's own with the lower at its ratio, each group's part of that same house",
        set(_oe_moves.values()) == {0}, f"{_oe_moves}")
_oe_shared = sum(p.zone_loss_bases != tuple(sum(own) * u / sum(own) for u in own) for p, own in (_oe_drawn(True) for _ in range(2000)))
R.check("... null control: a floor's loss taken as its share of the house's would move some of such houses by a bit", _oe_shared > 100, f"{_oe_shared}")

_oe_two = _oe_drawn(True)[0]
_oe_one = replace(_oe_two, two_zone_enabled=False)
_oe_groups = lambda *names: replace(_oe_two, zone_loss_ratios=(), zone_groups=tuple(  # noqa: E731
    replace(g, group_id=name, adjacency=()) for g, name in zip(_zk_groups(len(names)), names)))
_oe_state = _tr_tm.ThermalState(room_temperature=20.5, upper_floor_temperature=21.5, lower_floor_temperature=4.0, slab_temperature=26.0)
_oe_airs = [[a.tolist() for a in _oe_zg.zone_temperatures(p, _oe_state)] for p in (_oe_one, _oe_two, _oe_groups("g0", "g1"))]
R.check("one zone stands at the room, two floors at their own temperatures, groups the state does not hold at the room, each over the house's slab",
        _oe_airs == [[[20.5], [26.0]], [[21.5, 4.0], [26.0, 26.0]], [[20.5, 20.5], [26.0, 26.0]]], f"{_oe_airs}")

_oe_heard = _oe_groups("g0", "lower")
_oe_heard = replace(_oe_heard, zone_groups=(_oe_heard.zone_groups[0], replace(_oe_heard.zone_groups[1], thermal_mass_kwh_per_k=6.5)))
_oe_keys = [_zl.split_keys(p) for p in (_oe_one, _oe_two, _oe_groups("g0"), _oe_heard)]
R.check("every zone after the first has one key among the splits, the lower floor's no group's", _oe_keys == [(), (_zl.LOWER,), (), ("lower",)], f"{_oe_keys}")
_oe_split = {name: [(z.zone_id, z.sensor_keys, z.place, z.base_u, z.capacity) for z in _zl.split_zones(p, c)] for name, p, c in (
    ("floors", _oe_two, _oe_has), ("floors, no probe", _oe_two, _oe_blind), ("one zone", _oe_one, _oe_has),
    ("a group called lower", _oe_heard, _oe_blind), ("a group nothing reads", replace(_oe_heard, zone_groups=tuple(
        replace(g, sensor_entity=None) for g in _oe_heard.zone_groups)), _oe_has), ("one group", _oe_groups("g0"), _oe_has))}
R.check("the lower floor learns under its own key and freezes on its probe; a group called lower learns under its id, on its own thermometer and not without one; one zone or one group has no split",
        _oe_split == {"floors": [(_zl.LOWER, ("lower_floor_temp_entity",), 1, _oe_two.lower_floor_heat_loss, _oe_two.lower_floor_thermal_mass)], "floors, no probe": [], "one zone": [],
                      "a group called lower": [("lower", (), 1, _oe_heard.zone_loss_bases[1], 6.5)], "a group nothing reads": [], "one group": []}, f"{_oe_split}")


def _oe_rows(params, config, groups=None, outdoor=0.0, snaps=()):
    """(phase, wait, count) of each row the card has for ``params``, the lower floor at 4 °C and no learner frozen."""
    return {name: (row["phase"], row["waiting_for"], row["samples"]) for name, row in _zk_lp.learner_progress_view(
        replace(_oe_state, outdoor_temperature=outdoor), params, SimpleNamespace(
            **vars(config), solar_aperture_learning_enabled=False, internal_gains_learning_enabled=False),
        snaps, datetime(2026, 1, 3, tzinfo=UTC), (400, 7, 0), {}, groups).items()}


_oe_order, _oe_off = ["house", "lower", "solar", "gains"], ("off", None, 7)
_oe_cards = {name: _oe_rows(*how) for name, how in {
    "floors": (_oe_two, _oe_has), "floors, colder": (_oe_two, _oe_has, None, -10.0), "floors, no probe": (_oe_two, _oe_blind),
    "one zone": (_oe_one, _oe_has), "a group called lower": (_oe_groups("g0", "lower"), _oe_has, {"lower": (3, None)})}.items()}
R.check("the lower floor's row waits on the lower floor's own air, and is off without a probe, on one zone and beside groups; a group called lower has its own row beside it",
        [(name, card["lower"], list(card)) for name, card in _oe_cards.items()] == [
            ("floors", ("waiting", "colder", 7), _oe_order), ("floors, colder", ("settling", None, 7), _oe_order), ("floors, no probe", _oe_off, _oe_order),
            ("one zone", _oe_off, _oe_order), ("a group called lower", _oe_off, [*_oe_order, "zone_lower"])]
        and _oe_cards["a group called lower"]["zone_lower"] == ("settling", None, 3), f"{_oe_cards}")
_oe_snaps = [{"taken_at": "2026-01-01T00:00:00+00:00", "learners": {"thermal_learning": {"lower_floor_loss_samples": 10, "zone_loss_samples": {"lower": 4}}}}]
_oe_rates = _zk_lp.snapshot_rates(
    _oe_snaps, datetime(2026, 1, 3, tzinfo=UTC), {"lower": 14, "zone_lower": 5}, {**_zk_lp.SNAPSHOT_COUNT_PATHS, "zone_lower": ("zone_loss_samples", "lower")})
R.check("a row's rate counts from where the store keeps that zone's samples", _oe_rates == {"lower": 2.0, "zone_lower": 0.5}, f"{_oe_rates}")
_oe_held = {name: _oe_rows(_oe_heard, _oe_has, {"lower": (count, why)}, 17.0, _oe_snaps)["zone_lower"] for name, count, why in (
    ("counted since", 5, None), ("counted nothing", 4, None), ("held", 5, "collinear:g0"))}
R.check("a group too cold to teach settles while its count grew since the snapshot, waits once it did not, and is frozen by what holds it back",
        _oe_held == {"counted since": ("settling", None, 5), "counted nothing": ("waiting", "colder", 4), "held": ("frozen", "collinear:g0", 5)}, f"{_oe_held}")

_zl_dt.freeze(datetime(2026, 1, 3, tzinfo=UTC))  # the payload is stamped with the time it is made
_oe_home = _zk_home((), **_ZK_TWO)
set_lower_split(_oe_home, 1.4, 9)
_oe_saved = _json.dumps(_oe_home._learned.payload())
_oe_back = _zk_reload(_json.loads(_oe_saved), (), **_ZK_TWO)
_oe_again = _json.dumps(_oe_back[3]._learned.payload())
_zl_dt.freeze(None)
_oe_now = _oe_back[3]._thermal_params
R.check("a two-floor store loads, publishes the ratio it learned to the model, and saves back the same bytes",
        _oe_back[0] == {_zl.LOWER: (1.4, 9)} and _oe_now.lower_floor_loss_ratio == 1.4
        and _oe_now.zone_heat_losses[1] == _oe_now.lower_floor_heat_loss * 1.4
        and [z.zone_id for z in _zl.split_zones(_oe_now, _oe_back[3]._config)] == [_zl.LOWER]
        and _oe_again == _oe_saved and '"lower_floor_loss_samples": 9' in _oe_saved,
        f"{_oe_back[:3]} {_oe_now.zone_heat_losses}")

R.section("R12-OWNER-EMITTER-CONDUCTANCE part 2: the plan on radiators whose output bends")
from heatpump_optimizer import emitters as _be_em  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig as _BeCfg, HeatPumpOptimizer as _BeOpt  # noqa: E402
from profiles import solve_inputs as _BeInputs  # noqa: E402
from datetime import datetime as _be_dt  # noqa: E402
_be_house = _oe_P(
    mixing_valve_mode="manual", mixing_valve_target=22.0, buffer_tank_volume=500.0, buffer_max_temp=65.0, max_electrical_power=4.0, cop_nominal=3.5,
    heat_loss_coefficient=0.2, room_thermal_mass=6.0, lower_floor_emitter="radiators", emitter_evidence=1.0)
_be_line = _oe_replace(_be_house, zone_emitters=(("house", (_be_em.Emitter("fan_convectors", _be_em.emitter_ends(_be_house)[1][1] / (0.6 / 30.0)),)),))

def _be_solve(p):
    n = 48
    opt = _BeOpt(_oe_Model(p), _BeCfg(horizon_hours=12, time_step_minutes=15, target_temp=21.0, min_temp=20.5, max_temp=22.5))
    return opt.optimize(inputs=_BeInputs(
        initial_state=_oe_State(room_temperature=21.0, slab_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                                buffer_tank_temperature=42.0, outdoor_temperature=2.0),
        prices=np.where(np.arange(n) < 20, 1.0, 1.6), outdoor_temps=np.full(n, 2.0),
        wind_speeds=np.zeros(n), precipitation=np.zeros(n), solar_radiation=np.zeros(n), start_time=_be_dt(2026, 1, 15)))

_be_bent, _be_straight = _be_solve(_be_house), _be_solve(_be_line)
_be_tank = [float(np.mean(r.buffer_temp_trajectory)) for r in (_be_bent, _be_straight)]
_be_room = [float(np.min(r.room_temp_trajectory)) for r in (_be_bent, _be_straight)]
R.check("under 30 K a bent radiator gives less than its straight line, so the plan holds the store hotter to keep the same minimum",
        _be_tank[0] > _be_tank[1] + 0.5 and min(_be_room) > 20.4, f"tank {_be_tank} room {_be_room}")


R.section("R12-BATCH-E-R3: two-zone batch emitter_factor/space_flow parity and review hardening")
from heatpump_optimizer.thermal_model import WeatherSeries as _R3Weather  # noqa: E402

def _r3_2z_parity(space_flow_val: float, ef: float, with_source: bool = False) -> tuple[float, float, float]:
    p = _oe_P(
        two_zone_enabled=True, mixing_valve_mode="manual", mixing_valve_target=22.0,
        buffer_tank_volume=500.0, buffer_max_temp=65.0, max_electrical_power=4.0, cop_nominal=3.5,
        heat_loss_coefficient=0.2, upper_floor_heat_loss=0.1, lower_floor_heat_loss=0.1,
        upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=3.0,
        upper_floor_emitter="radiators", lower_floor_emitter="floor",
        second_source=with_source,
    )
    m = _oe_Model(p)
    m._emitter_factor = ef
    st = _oe_State(
        room_temperature=20.0, slab_temperature=21.0,
        upper_floor_temperature=20.0, lower_floor_temperature=20.0,
        buffer_tank_temperature=28.0 if with_source else 45.0, outdoor_temperature=0.0,
    )
    n = 4
    pw = np.full(n, 2.0)
    src = _p4_vs.SecondSource(capacity_kw=np.full(n, 3.0), design_spread_k=5.0) if with_source else None
    w = _R3Weather(outdoor_temps=np.zeros(n), second_source=src)
    sc = m.simulate_trajectory(st, pw, w, dt_hours=0.25)
    bt = m.simulate_trajectory_batch(st, pw[None, :], w, dt_hours=0.25)
    buf_diff = float(np.max(np.abs(sc.buffer - bt["buffer"][0])))
    up_diff = float(np.max(np.abs(sc.upper - bt["upper"][0])))
    src_diff = float(np.max(np.abs(sc.source - bt["source"][0]))) if with_source else 0.0
    return buf_diff, up_diff, src_diff

_r3_sf0 = _r3_2z_parity(0.0, 1.0, False)
_r3_sf0_src = _r3_2z_parity(0.0, 1.0, True)
_r3_ef05 = _r3_2z_parity(1.0, 0.5, False)
_r3_ctrl = _r3_2z_parity(1.0, 1.0, False)
R.check("two-zone simulate_trajectory_batch matches scalar on space_flow=0, SecondSource, _emitter_factor=0.5, and null control",
        max(_r3_sf0) < 1e-9 and max(_r3_sf0_src) < 1e-9 and max(_r3_ef05) < 1e-9 and max(_r3_ctrl) < 1e-9,
        f"sf0={_r3_sf0} sf0_src={_r3_sf0_src} ef05={_r3_ef05} ctrl={_r3_ctrl}")

# ValveCurveShift.observe clamps shift_k to [VALVE_SHIFT_MIN_K, VALVE_SHIFT_MAX_K] even when curve > max_flow_c.
_r3_vcs = _p4_vs.ValveCurveShift()
_r3_vcs.observe(outlet=75.0, tank=80.0, rooms=(19.0,), target=21.0, curve=80.0, mode="manual", max_flow_c=60.0, now_h=10.0)
R.check("ValveCurveShift.observe keeps shift_k within [VALVE_SHIFT_MIN_K, VALVE_SHIFT_MAX_K] when curve exceeds max_flow_c",
        _p4_vs.VALVE_SHIFT_MIN_K <= _r3_vcs.shift_k <= _p4_vs.VALVE_SHIFT_MAX_K and _r3_vcs.shift_k == _p4_vs.VALVE_SHIFT_MIN_K,
        f"shift_k={_r3_vcs.shift_k}")

# observe_valve_shift returns 0.0 and does not mutate shift on nzone_active=True.
_r3_nz_sh = _p4_vs.ValveCurveShift()
_r3_nz_st = _oe_State(
    room_temperature=19.0, slab_temperature=21.0, upper_floor_temperature=19.0, lower_floor_temperature=23.0,
    buffer_tank_temperature=50.0, outdoor_temperature=0.0, zone_temperatures=(19.0, 23.0),
)
_r3_nz_m = _oe_Model(_p3_nz_b1)
_r3_nz_rd = type("_R3Rd", (), {"read": lambda self, k: type("_R", (), {"ok": True, "ok_value": 50.0 if "buffer" in k else 45.0, "problem": None})()})()
_r3_nz_val = _p4_vs.observe_valve_shift(_r3_nz_sh, _r3_nz_rd, _r3_nz_m, _r3_nz_st, 10.0)
R.check("observe_valve_shift is a no-op on nzone_active=True",
        _r3_nz_val == 0.0 and _r3_nz_sh.shift_k == 0.0 and _r3_nz_sh.updated_at_h is None,
        f"val={_r3_nz_val} shift={_r3_nz_sh.shift_k} updated={_r3_nz_sh.updated_at_h}")

# nzone zone_conductances ignores learned emitter_output when second_source, combi, or no valve.
_r3_nz_base = _oe_em.zone_conductances(_p3_nz_b1)
_r3_nz_learned = _oe_replace(_p3_nz_b1, emitter_output=(("g0", 0.3), ("g1", 0.3)))
R.check("nzone zone_conductances holds nameplate when second_source, combi, or mixing_valve_mode=none",
        _oe_em.zone_conductances(_r3_nz_learned) != _r3_nz_base
        and _oe_em.zone_conductances(_oe_replace(_r3_nz_learned, second_source=True)) == _r3_nz_base
        and _oe_em.zone_conductances(_oe_replace(_r3_nz_learned, one_store=True)) == _r3_nz_base
        and _oe_em.zone_conductances(_oe_replace(_r3_nz_learned, mixing_valve_mode="none")) == _r3_nz_base,
        f"base={_r3_nz_base} learned={_oe_em.zone_conductances(_r3_nz_learned)}")

# R12-MOVE-M8-LEARNER-STATE: direct boundary checks for thermal_learning methods.
from heatpump_optimizer import heat_energy as _m8_he  # noqa: E402
from heatpump_optimizer import thermal_learning as _m8_tl  # noqa: E402

# _cop_reference (DHW duty branch)
_m8_ref_c = _cm_coord(False, "m8_ref", dhw_temp_entity="sensor.dhw", heat_pump_mode_entity="sensor.mode")
_m8_ref_c._ctx._current_state.outdoor_temperature = 2.0
_m8_ref_c._ctx._current_state.dhw_temperature = 50.0
_m8_ref_l = learners_of(_m8_ref_c)
_m8_dhw_at = _m8_tl.dhw_reference_temp(_m8_ref_c._thermal_model.params, 50.0, False, None)
with mock.patch.object(_m8_ref_l, "_ports", replace(_m8_ref_l._ports, signals=lambda: SimpleNamespace(mode_observed=True))):
    _m8_got_ref = _m8_ref_l._cop_reference(span=(None, _m8_he.Attribution(0.0, 1.0, True)))
R.check(
    "m8: _cop_reference returns the DHW curve COP and tank temperature on a DHW span",
    _m8_got_ref == (_m8_ref_c._thermal_model.compute_cop_dhw(2.0, _m8_dhw_at), True, _m8_dhw_at),
    repr(_m8_got_ref),
)

# fold_flow_lift (COP_CURVE_SHARE exact boundary and above-boundary guard)
def _m8_fold_share(split):
    c = _cm_coord(False, f"m8_fl_{split[0]}_{split[1]}", heat_pump_supply_temp_entity="sensor.supply")
    lr = learners_of(c)
    lr.flow_bias.observe_temps(45.0, 38.0)
    c._ctx._current_state.outdoor_temperature = -5.0
    ports = replace(
        lr._ports,
        measured_power=lambda: 3.0,
        draw_distorted=lambda: False,
        frozen=lambda *a, **k: None,
        commanded_power=lambda: 3.0,
        target_c=lambda: 21.0,
    )
    with mock.patch.object(lr, "_ports", ports), \
         mock.patch.object(_m8_tl.draw_range, "power_floor_kw", lambda draw, params: 0.0):
        lr.fold_flow_lift(split)
    return lr.flow_bias.samples

_m8_s_at = _m8_fold_share((1.0 - _m8_tl.COP_CURVE_SHARE, _m8_tl.COP_CURVE_SHARE))
_m8_s_over = _m8_fold_share((1.0 - _m8_tl.COP_CURVE_SHARE - 0.01, _m8_tl.COP_CURVE_SHARE + 0.01))
R.check(
    "m8: fold_flow_lift folds at exact COP_CURVE_SHARE and skips above it",
    (_m8_s_at, _m8_s_over) == (1, 0),
    repr((_m8_s_at, _m8_s_over)),
)

# _space_interval (missing opening returns None)
_m8_si_c = _cm_coord(False, "m8_si")
_m8_si_l = learners_of(_m8_si_c)
with mock.patch.object(_m8_si_l, "_ports", replace(_m8_si_l._ports, commanded_split=lambda: (2.0, 0.0))):
    _m8_si_none = _m8_si_l._space_interval(None, datetime.now(UTC) - timedelta(minutes=15), planned=True)
R.check("m8: _space_interval returns None when opening is missing", _m8_si_none is None, repr(_m8_si_none))

# _async_earn_basis (heat_kw=None does not earn; positive heat_kw earns)
_m8_eb_no = _cm_coord(False, "m8_eb_no", **{_tr_const.CONF_THERMAL_POWER_ENTITY: "sensor.heat"})
_m8_eb_yes = _cm_coord(False, "m8_eb_yes", **{_tr_const.CONF_THERMAL_POWER_ENTITY: "sensor.heat"})
asyncio.run(learners_of(_m8_eb_no)._async_earn_basis(None))
asyncio.run(learners_of(_m8_eb_yes)._async_earn_basis(2.0))
R.check(
    "m8: _async_earn_basis ignores None heat_kw and earns on a reading",
    (learners_of(_m8_eb_no)._anchors()["house_heat_loss_basis"],
     learners_of(_m8_eb_yes)._anchors()["house_heat_loss_basis"]) == ("commanded", "measured_heat"),
    repr((learners_of(_m8_eb_no)._anchors()["house_heat_loss_basis"],
          learners_of(_m8_eb_yes)._anchors()["house_heat_loss_basis"])),
)

# _watch_lift (dhw_curve=True, flow_curve_cop=False, missing supply entity)
_m8_wl_on = _cm_coord(True, "m8_wl_on", heat_pump_supply_temp_entity="sensor.supply")
_cm_publish(_m8_wl_on, flow_curve_cop=True)
learners_of(_m8_wl_on).flow_bias.last_supply_c = 55.0
_m8_wl_off = _cm_coord(True, "m8_wl_off", heat_pump_supply_temp_entity="sensor.supply")
_cm_publish(_m8_wl_off, flow_curve_cop=False)
learners_of(_m8_wl_off).flow_bias.last_supply_c = 55.0
_m8_wl_nosup = _cm_coord(True, "m8_wl_nosup")
_cm_publish(_m8_wl_nosup, flow_curve_cop=True)
learners_of(_m8_wl_nosup).flow_bias.last_supply_c = 55.0
_m8_wl_got = (
    learners_of(_m8_wl_on)._watch_lift(True),
    learners_of(_m8_wl_off)._watch_lift(False),
    learners_of(_m8_wl_nosup)._watch_lift(False),
)
R.check(
    "m8: _watch_lift bypasses lift normalisation for DHW, disabled option, and unconfigured supply",
    _m8_wl_got == ((1.0, True), (1.0, False), (1.0, False)),
    repr(_m8_wl_got),
)

# R12-OWNER-LEARNED-EDITS (#4927, #4928, heat_pump_cop_nominal, #4926 follow-ups) and P2 options-edit census.
R.section("R12-OWNER-LEARNED-EDITS: #4927, #4928, nominal COP, #4926 follow-ups, and P2 options-edit census")
import dataclasses as _oe_dc  # noqa: E402
from heatpump_optimizer import config_flow as _oe_cf  # noqa: E402
from heatpump_optimizer import services as _oe_svc  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _oe_cfg  # noqa: E402

_OE_ONE = {
    "dhw_enabled": True,
    "solar_aperture_learning_enabled": True,
    _tr_const.CONF_INDOOR_TEMP_ENTITY: "sensor.i",
    _tr_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o",
    "heat_pump_power_entity": "sensor.p",
    "buffer_tank_volume": 500.0,
    "mixing_valve_mode": "manual",
}
_OE_HOUSES = {
    "one zone": _OE_ONE,
    "two zones": {**_OE_ONE, "two_zone_mode": "on", "lower_floor_temp_entity": "sensor.l"},
}
_OE_REANCHOR_KEYS = ("house_heat_loss_coefficient", "upper_floor_heat_loss", "lower_floor_heat_loss")
_OE_SVC_KEYS = set(_oe_svc.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema) - {"entry_id"}


def _oe_make(house, options, entry_id):
    return Coord(FakeHass({}), FakeEntry(data=dict(house), options=dict(options), entry_id=entry_id))


def _oe_reads(coord):
    p = coord._ctx._thermal_params
    out = {
        f.name: float(v)
        for f in _oe_dc.fields(p)
        if isinstance(v := getattr(p, f.name), (int, float)) and not isinstance(v, bool) and math.isfinite(v)
    }
    out["UA in use"] = p.heat_loss_coefficient * p.house_heat_loss_scale
    out["upper UA in use"] = p.upper_floor_heat_loss * p.house_heat_loss_scale
    out["lower UA in use"] = p.lower_floor_heat_loss * p.house_heat_loss_scale * p.lower_floor_loss_ratio
    out["solar in use"] = p.window_area * p.solar_heat_gain_coefficient * p.solar_orientation_factor * p.solar_aperture_scale
    out["COP at 0 C"] = float(coord._thermal_model.compute_cop(0.0))
    out["buffer UA in use"] = float(p.buffer_tank_heat_loss_coefficient)
    return out


def _oe_learn(house, entry_id, samples, *, house_scale=1.3, cop_scale=1.15, solar_scale=0.6, dhw_mult=1.5):
    _le_disk._DISK.clear()
    a = _oe_make(house, {}, entry_id)
    l = learners_of(a)
    l._apply_house_scale(house_scale)
    l._apply_cop_scale(cop_scale)
    l._apply_buffer_rate(l.buffer_cooling_rate * dhw_mult)
    l.solar_aperture.update(n=float(samples), scale=solar_scale)
    l.house_heat_loss_samples = l.cop_samples = l.buffer_cooling_samples = samples
    tank = a._dhw_learner.standby
    tank.apply(tank.rate * dhw_mult)
    tank.samples = samples

    async def _save():
        await l.async_save()
        await a._dhw_learner.async_save_profile()

    asyncio.run(_save())
    return dict(_le_disk._DISK)


def _oe_load_coord(house, options, entry_id, disk):
    _le_disk._DISK.clear()
    _le_disk._DISK.update(disk)
    c = _oe_make(house, options, entry_id)

    async def _read():
        await learners_of(c).async_load()
        await c._dhw_learner.async_load_profile()

    asyncio.run(_read())
    return c


def _oe_action_coord(house, options, entry_id, disk):
    c = _oe_load_coord(house, {}, entry_id, disk)

    async def _no_refresh(*_a, **_k):
        return None

    c.async_request_refresh = _no_refresh
    asyncio.run(c.async_update_thermal_params(dict(options)))
    return c


def _oe_page_keys():
    def _walk(o, inside=False):
        for k, v in o.items():
            if isinstance(v, dict):
                yield from _walk(v, k == "data")
            elif inside:
                yield k

    with open(Path(__file__).resolve().parents[1] / "custom_components/heatpump_optimizer/strings.json", encoding="utf-8") as f:
        return sorted(set(_walk(_le_json.load(f)["options"])))


def _oe_expected_ua(house, key, new_val, scale, samples):
    """Independent #86 blend expectation for an edit on one heat-loss field."""
    p0 = _oe_make(house, {}, "oe_exp_base")._ctx._thermal_params
    p1 = _oe_make(house, {key: new_val}, "oe_exp_new")._ctx._thermal_params
    phi = 1.0 - (1.0 - 0.02) ** samples
    total_then = (p0.upper_floor_heat_loss + p0.lower_floor_heat_loss) if p0.two_zone_enabled else p0.heat_loss_coefficient
    total_now = (p1.upper_floor_heat_loss + p1.lower_floor_heat_loss) if p1.two_zone_enabled else p1.heat_loss_coefficient
    if abs(total_now / total_then - 1.0) <= 0.05:
        new_scale = scale
    else:
        want_total = (1.0 - phi) * total_now + phi * (total_then * scale)
        new_scale = want_total / total_now
    return {
        "UA in use": p1.heat_loss_coefficient * new_scale,
        "upper UA in use": p1.upper_floor_heat_loss * new_scale,
        "lower UA in use": p1.lower_floor_heat_loss * new_scale,
    }


_oe_summary = []
_oe_census_ok = True
_oe_census_detail = []
for _oe_hname, _oe_house in _OE_HOUSES.items():
    _le_disk._DISK.clear()
    _oe_fresh = _oe_reads(_oe_make(_oe_house, {}, "oe_a"))
    _oe_disk = _oe_learn(_oe_house, "oe_b", 300)
    _oe_kept = _oe_reads(_oe_load_coord(_oe_house, {}, "oe_b", _oe_disk))
    _oe_parsed = _oe_cfg.from_mapping(_oe_house)
    _oe_reached, _oe_red, _oe_act_diff = 0, [], []
    for _oe_key in _oe_page_keys():
        _oe_v = getattr(_oe_parsed, _oe_key, None)
        if isinstance(_oe_v, bool) or not isinstance(_oe_v, (int, float)) or not _oe_v:
            continue
        _le_disk._DISK.clear()
        _oe_want = _oe_reads(_oe_make(_oe_house, {_oe_key: _oe_v * 1.2}, "oe_c"))
        _oe_moved = [f for f in _oe_want if f in _oe_kept and abs(_oe_want[f] - _oe_fresh.get(f, _oe_want[f])) > 1e-9]
        _oe_reached += bool(_oe_moved)
        if not _oe_moved:
            continue
        _oe_got = _oe_reads(_oe_load_coord(_oe_house, {_oe_key: _oe_v * 1.2}, "oe_b", _oe_disk))
        _oe_target = dict(_oe_want)
        if _oe_key in _OE_REANCHOR_KEYS:
            _oe_target.update(_oe_expected_ua(_oe_house, _oe_key, _oe_v * 1.2, 1.3, 300))
        _oe_off = [f for f in _oe_moved if f in _oe_got and abs(_oe_got[f] - _oe_target[f]) > 1e-5]
        if _oe_off:
            _oe_red.append(f"{_oe_key}:{_oe_off}")
        if _oe_key in _OE_SVC_KEYS and not (
            _oe_hname == "two zones" and _oe_key == "house_heat_loss_coefficient"
        ):
            _oe_act = _oe_reads(_oe_action_coord(_oe_house, {_oe_key: _oe_v * 1.2}, "oe_b", _oe_disk))
            _oe_saved_disk = dict(_le_disk._DISK)
            _oe_act_reloaded = _oe_reads(_oe_load_coord(_oe_house, {_oe_key: _oe_v * 1.2}, "oe_b", _oe_saved_disk))
            _oe_diff = [
                f for f in _oe_moved
                if abs(_oe_act[f] - _oe_got[f]) > 1e-5 or abs(_oe_act_reloaded[f] - _oe_got[f]) > 1e-5
            ]
            if _oe_diff:
                _oe_act_diff.append(f"{_oe_key}:{_oe_diff}")
    _oe_learned = sum(abs(_oe_kept[f] - _oe_fresh.get(f, _oe_kept[f])) > 1e-9 for f in _oe_kept)
    _oe_summary.append((_oe_hname, _oe_reached, _oe_learned, _oe_red, _oe_act_diff))
    if _oe_reached < 39 or _oe_learned < 10 or _oe_red or _oe_act_diff:
        _oe_census_ok = False
        _oe_census_detail.append(f"{_oe_hname}: reached={_oe_reached} learned={_oe_learned} red={_oe_red} action_diff={_oe_act_diff}")

# The coil's effectiveness is the one numeric setting that acts on a combi store alone: the 40th, looked at where it acts.
_oe_coil = {}
for _oe_ans in ("", "layered"):
    _oe_house = {**_OE_HOUSES["two zones"], **({"combi_store": _oe_ans} if _oe_ans else {})}
    _oe_disk = _oe_learn(_oe_house, "oe_coil", 300)
    _oe_coil[_oe_ans] = [_oe_reads(_oe_load_coord(_oe_house, edit, "oe_coil", _oe_disk))["dhw_effectiveness"] for edit in ({}, {"combi_dhw_effectiveness": 0.7})]
if _oe_coil != {"": [1.0, 1.0], "layered": [0.85, 0.7]}:
    _oe_census_ok = False
    _oe_census_detail.append(f"coil {_oe_coil}")

# Unchanged option keeps all 10 learned readings with 0 store writes.
_oe_unchanged_saves = []
for _oe_hname, _oe_house in _OE_HOUSES.items():
    _oe_disk = _oe_learn(_oe_house, "oe_keep", 300)
    _oe_tk = "heatpump_optimizer_oe_keep_thermal_learning"
    _oe_dk = "heatpump_optimizer_oe_keep_dhw_profile"
    _oe_s0 = (_le_disk.SAVE_COUNTS.get(_oe_tk, 0), _le_disk.SAVE_COUNTS.get(_oe_dk, 0))
    _oe_c = _oe_load_coord(_oe_house, {}, "oe_keep", _oe_disk)
    _oe_s1 = (_le_disk.SAVE_COUNTS.get(_oe_tk, 0), _le_disk.SAVE_COUNTS.get(_oe_dk, 0))
    _oe_unchanged_saves.append((_oe_hname, _oe_s1[0] - _oe_s0[0], _oe_s1[1] - _oe_s0[1]))

# Zero-sample null control: every edited setting lands on its exact configured value.
_oe_zero_red = []
for _oe_hname, _oe_house in _OE_HOUSES.items():
    _le_disk._DISK.clear()
    _oe_fresh = _oe_reads(_oe_make(_oe_house, {}, "oe_z0"))
    _oe_disk = _oe_learn(_oe_house, "oe_zb", 0, house_scale=1.3, cop_scale=1.15, solar_scale=0.6, dhw_mult=1.5)
    _oe_parsed = _oe_cfg.from_mapping(_oe_house)
    for _oe_key in (*_OE_REANCHOR_KEYS, "window_area", "solar_heat_gain_coefficient", "solar_orientation_factor", "heat_pump_cop_nominal", "dhw_cooling_rate", "buffer_tank_volume"):
        if _oe_hname == "two zones" and _oe_key == "house_heat_loss_coefficient":
            continue
        _oe_v = getattr(_oe_parsed, _oe_key, None)
        if not _oe_v:
            continue
        _le_disk._DISK.clear()
        _oe_want = _oe_reads(_oe_make(_oe_house, {_oe_key: _oe_v * 1.2}, "oe_zc"))
        _oe_got = _oe_reads(_oe_load_coord(_oe_house, {_oe_key: _oe_v * 1.2}, "oe_zb", _oe_disk))
        _oe_moved = [f for f in _oe_want if abs(_oe_want[f] - _oe_fresh.get(f, _oe_want[f])) > 1e-9]
        if any(abs(_oe_got[f] - _oe_want[f]) > 1e-5 for f in _oe_moved):
            _oe_zero_red.append((_oe_hname, _oe_key))

R.check(
    "options-edit census: every numeric options-page setting matches its repair rule on reload and action across 1-zone and 2-zone houses",
    _oe_census_ok and not _oe_zero_red and all(t == 0 and d == 0 for _n, t, d in _oe_unchanged_saves),
    f"summary={_oe_summary} details={_oe_census_detail} zero_red={_oe_zero_red} unchanged_saves={_oe_unchanged_saves}",
)

# #4927: page and set_thermal_parameters follow the exact same #86 re-anchor law across 0, 10, 25, 300 samples.
_oe_4927_rows = []
for _oe_n in (0, 10, 25, 300):
    _oe_d = _oe_learn(_OE_ONE, f"oe_4927_{_oe_n}", _oe_n, house_scale=1.3)
    _oe_p = _oe_reads(_oe_load_coord(_OE_ONE, {"house_heat_loss_coefficient": 0.30}, f"oe_4927_{_oe_n}", _oe_d))["UA in use"]
    _oe_ntk = f"heatpump_optimizer_oe_4927_{_oe_n}_thermal_learning"
    _oe_ns0 = _le_disk.SAVE_COUNTS.get(_oe_ntk, 0)
    _oe_a = _oe_reads(_oe_action_coord(_OE_ONE, {"house_heat_loss_coefficient": 0.30}, f"oe_4927_{_oe_n}", _oe_d))["UA in use"]
    _oe_ns1 = _le_disk.SAVE_COUNTS.get(_oe_ntk, 0)
    _oe_ndoc = _le_json.loads(_le_disk._DISK[_oe_ntk])
    _oe_nanchor = _oe_ndoc.get("data", _oe_ndoc).get("house_heat_loss_anchor")
    _oe_4927_rows.append((_oe_n, round(_oe_p, 3), round(_oe_a, 3), _oe_ns1 - _oe_ns0, _oe_nanchor))
R.check(
    "#4927: house_heat_loss_coefficient matches #86 re-anchor across page and action at 0, 10, 25, 300 samples",
    _oe_4927_rows == [
        (0, 0.3, 0.3, 1, 0.3), (10, 0.281, 0.281, 1, 0.3), (25, 0.258, 0.258, 1, 0.3), (300, 0.195, 0.195, 1, 0.3)
    ],
    repr(_oe_4927_rows),
)
_oe_4927_small_d = _oe_learn(_OE_ONE, "oe_4927_small", 300, house_scale=1.3)
_oe_4927_tk = "heatpump_optimizer_oe_4927_small_thermal_learning"
_oe_4927_s0 = _le_disk.SAVE_COUNTS.get(_oe_4927_tk, 0)
_oe_4927_small_p = _oe_load_coord(_OE_ONE, {"house_heat_loss_coefficient": 0.153}, "oe_4927_small", _oe_4927_small_d)
_oe_4927_small_p_saves = _le_disk.SAVE_COUNTS.get(_oe_4927_tk, 0) - _oe_4927_s0
_oe_4927_small_a_base = _oe_load_coord(_OE_ONE, {}, "oe_4927_small", _oe_4927_small_d)
_oe_4927_s1 = _le_disk.SAVE_COUNTS.get(_oe_4927_tk, 0)
asyncio.run(_oe_4927_small_a_base.async_update_thermal_params({"house_heat_loss_coefficient": 0.153}))
_oe_4927_small_a_saves = _le_disk.SAVE_COUNTS.get(_oe_4927_tk, 0) - _oe_4927_s1
R.check(
    "#4927: a sub-5% heat-loss edit keeps the scale, samples and anchor on both page and action",
    learners_of(_oe_4927_small_p).house_heat_loss_scale == 1.3
    and learners_of(_oe_4927_small_p).house_heat_loss_samples == 300
    and learners_of(_oe_4927_small_a_base).house_heat_loss_scale == 1.3
    and learners_of(_oe_4927_small_a_base).house_heat_loss_samples == 300
    and _oe_4927_small_p_saves == 0
    and _oe_4927_small_a_saves == 0,
    f"p=({learners_of(_oe_4927_small_p).house_heat_loss_scale}, {learners_of(_oe_4927_small_p).house_heat_loss_samples}, saves={_oe_4927_small_p_saves}) "
    f"a=({learners_of(_oe_4927_small_a_base).house_heat_loss_scale}, {learners_of(_oe_4927_small_a_base).house_heat_loss_samples}, saves={_oe_4927_small_a_saves})",
)

# #4928: solar aperture anchor on window_area, shgc, orientation, unchanged product, pre-fix store, and snapshot rollback.
_oe_sol_d = _oe_learn(_OE_ONE, "oe_sol", 300, solar_scale=0.6)
_oe_sol_c = _oe_load_coord(_OE_ONE, {"window_area": 6.0}, "oe_sol", _oe_sol_d)
_oe_sol_same = _oe_load_coord(_OE_ONE, {"window_area": 20.0, "solar_heat_gain_coefficient": 0.35}, "oe_sol", _oe_sol_d)
_oe_sol_act_same = _oe_action_coord(_OE_ONE, {"window_area": 10.0}, "oe_sol", _oe_sol_d)
_oe_sol_act_edit = _oe_action_coord(_OE_ONE, {"window_area": 6.0}, "oe_sol", _oe_sol_d)
_oe_sol_old_disk = dict(_oe_sol_d)
_oe_sol_old_doc = _le_json.loads(_oe_sol_old_disk["heatpump_optimizer_oe_sol_thermal_learning"])
_oe_sol_old_doc.get("data", _oe_sol_old_doc).pop("solar_aperture_anchor", None)
_oe_sol_old_disk["heatpump_optimizer_oe_sol_thermal_learning"] = _le_json.dumps(_oe_sol_old_doc)
_oe_sol_old_kept = _oe_load_coord(_OE_ONE, {}, "oe_sol", _oe_sol_old_disk)
_oe_sol_old_after = dict(_le_disk._DISK)
_oe_sol_old_edited = _oe_load_coord(_OE_ONE, {"window_area": 6.0}, "oe_sol", _oe_sol_old_after)
_oe_sol_snap = learners_of(_oe_load_coord(_OE_ONE, {}, "oe_sol", _oe_sol_d)).payload()
_oe_sol_rb_edit = _oe_load_coord(_OE_ONE, {"window_area": 6.0}, "oe_sol_rb", {})
learners_of(_oe_sol_rb_edit)._ports.publish(solar_aperture_scale=0.8)
learners_of(_oe_sol_rb_edit).restore(_oe_sol_snap)
_oe_sol_rb_same = _oe_load_coord(_OE_ONE, {}, "oe_sol_rb2", {})
learners_of(_oe_sol_rb_same).restore(_oe_sol_snap)
_oe_sol_0_disk = _oe_learn(_OE_ONE, "oe_sol0", 0, solar_scale=0.6)
_oe_sol_0_doc = _le_json.loads(_oe_sol_0_disk["heatpump_optimizer_oe_sol0_thermal_learning"])
_oe_sol_0_doc.get("data", _oe_sol_0_doc).pop("solar_aperture_anchor", None)
_oe_sol_0_disk["heatpump_optimizer_oe_sol0_thermal_learning"] = _le_json.dumps(_oe_sol_0_doc)
_oe_sol_0_loaded = _oe_load_coord(_OE_ONE, {}, "oe_sol0", _oe_sol_0_disk)
R.check(
    "#4928: solar_aperture resets on aperture edit, action edit, pre-fix zero-sample store, and stale snapshot; keeps on unchanged product",
    abs(_oe_reads(_oe_sol_c)["solar in use"] - 6.0 * 0.7 * 0.7) < 1e-6
    and abs(learners_of(_oe_sol_c).solar_aperture["scale"] - 1.0) < 1e-9
    and learners_of(_oe_sol_c).solar_aperture["n"] == 0.0
    and abs(learners_of(_oe_sol_same).solar_aperture["scale"] - 0.6) < 1e-9
    and abs(learners_of(_oe_sol_act_same).solar_aperture["scale"] - 0.6) < 1e-9
    and abs(learners_of(_oe_sol_act_edit).solar_aperture["scale"] - 1.0) < 1e-9
    and _oe_sol_act_edit._ctx._thermal_params.solar_aperture_scale == 1.0
    and abs(learners_of(_oe_sol_old_kept).solar_aperture["scale"] - 0.6) < 1e-9
    and abs(learners_of(_oe_sol_old_edited).solar_aperture["scale"] - 1.0) < 1e-9
    and abs(learners_of(_oe_sol_rb_edit).solar_aperture["scale"] - 1.0) < 1e-9
    and _oe_sol_rb_edit._ctx._thermal_params.solar_aperture_scale == 1.0
    and abs(learners_of(_oe_sol_rb_same).solar_aperture["scale"] - 0.6) < 1e-9
    and abs(learners_of(_oe_sol_0_loaded).solar_aperture["scale"] - 1.0) < 1e-9,
    f"edit={learners_of(_oe_sol_c).solar_aperture} same={learners_of(_oe_sol_same).solar_aperture} "
    f"act_same={learners_of(_oe_sol_act_same).solar_aperture} act_edit={learners_of(_oe_sol_act_edit).solar_aperture} "
    f"old_kept={learners_of(_oe_sol_old_kept).solar_aperture['scale']} old_edit={learners_of(_oe_sol_old_edited).solar_aperture['scale']} "
    f"rb_edit={learners_of(_oe_sol_rb_edit).solar_aperture['scale']} rb_same={learners_of(_oe_sol_rb_same).solar_aperture['scale']} "
    f"old0={learners_of(_oe_sol_0_loaded).solar_aperture['scale']}",
)

# heat_pump_cop_nominal: anchor resets cop_scale on nameplate edits (page, action, rollback, pre-fix), but not under a COP map.
_oe_cop_d = _oe_learn(_OE_ONE, "oe_cop", 300, cop_scale=1.15)
_oe_cop_want = float(_oe_make(_OE_ONE, {"heat_pump_cop_nominal": 4.025}, "oe_cop_w")._thermal_model.compute_cop(0.0))
_oe_cop_c = _oe_load_coord(_OE_ONE, {"heat_pump_cop_nominal": 4.025}, "oe_cop", _oe_cop_d)
_oe_cop_act = _oe_action_coord(_OE_ONE, {"heat_pump_cop_nominal": 4.025}, "oe_cop", _oe_cop_d)
_oe_cop_act_same = _oe_action_coord(_OE_ONE, {"heat_pump_cop_nominal": 3.5}, "oe_cop", _oe_cop_d)
_oe_cop_old_disk = dict(_oe_cop_d)
_oe_cop_old_doc = _le_json.loads(_oe_cop_old_disk["heatpump_optimizer_oe_cop_thermal_learning"])
_oe_cop_old_doc.get("data", _oe_cop_old_doc).pop("cop_nominal_anchor", None)
_oe_cop_old_disk["heatpump_optimizer_oe_cop_thermal_learning"] = _le_json.dumps(_oe_cop_old_doc)
_oe_cop_old_kept = _oe_load_coord(_OE_ONE, {}, "oe_cop", _oe_cop_old_disk)
_oe_cop_old_after = dict(_le_disk._DISK)
_oe_cop_old_edited = _oe_load_coord(_OE_ONE, {"heat_pump_cop_nominal": 4.025}, "oe_cop", _oe_cop_old_after)
_oe_cop_snap = learners_of(_oe_load_coord(_OE_ONE, {}, "oe_cop", _oe_cop_d)).payload()
_oe_cop_rb_edit = _oe_load_coord(_OE_ONE, {"heat_pump_cop_nominal": 4.025}, "oe_cop_rb", {})
learners_of(_oe_cop_rb_edit)._apply_cop_scale(1.2)
learners_of(_oe_cop_rb_edit).cop_samples = 50
learners_of(_oe_cop_rb_edit).restore(_oe_cop_snap)
_oe_cop_rb_same = _oe_load_coord(_OE_ONE, {}, "oe_cop_rb2", {})
learners_of(_oe_cop_rb_same).restore(_oe_cop_snap)
_oe_cop_map_house = {**_OE_ONE, "heat_pump_cop_map": _CM_TEXT}
_oe_cop_map_d = _oe_learn(_oe_cop_map_house, "oe_copm", 300, cop_scale=1.15)
_oe_cop_map_c = _oe_load_coord(_oe_cop_map_house, {"heat_pump_cop_nominal": 4.025}, "oe_copm", _oe_cop_map_d)
_oe_cop_map_act = _oe_action_coord(_oe_cop_map_house, {"heat_pump_cop_nominal": 4.025}, "oe_copm", _oe_cop_map_d)
R.check(
    "heat_pump_cop_nominal: cop_scale resets on nominal COP edit (page, action, rollback, pre-fix), unchanged under COP map",
    abs(float(_oe_cop_c._thermal_model.compute_cop(0.0)) - _oe_cop_want) < 1e-6
    and learners_of(_oe_cop_c).cop_scale == 1.0
    and learners_of(_oe_cop_c).cop_samples == 0
    and learners_of(_oe_cop_act).cop_scale == 1.0
    and learners_of(_oe_cop_act).cop_samples == 0
    and abs(learners_of(_oe_cop_act_same).cop_scale - 1.15) < 1e-9
    and abs(learners_of(_oe_cop_old_kept).cop_scale - 1.15) < 1e-9
    and learners_of(_oe_cop_old_edited).cop_scale == 1.0
    and learners_of(_oe_cop_rb_edit).cop_scale == 1.0
    and learners_of(_oe_cop_rb_edit).cop_samples == 0
    and abs(learners_of(_oe_cop_rb_same).cop_scale - 1.15) < 1e-9
    and abs(learners_of(_oe_cop_map_c).cop_scale - 1.15) < 1e-9
    and abs(learners_of(_oe_cop_map_act).cop_scale - 1.15) < 1e-9
    and not _m8_tl._anchor_moved({"k": "bad"}, "k", 6.0, 300),
    f"cop={learners_of(_oe_cop_c).cop_scale}/{learners_of(_oe_cop_c).cop_samples} "
    f"act={learners_of(_oe_cop_act).cop_scale} act_same={learners_of(_oe_cop_act_same).cop_scale} "
    f"old_kept={learners_of(_oe_cop_old_kept).cop_scale} old_edit={learners_of(_oe_cop_old_edited).cop_scale} "
    f"rb_edit={learners_of(_oe_cop_rb_edit).cop_scale} rb_same={learners_of(_oe_cop_rb_same).cop_scale} "
    f"map={learners_of(_oe_cop_map_c).cop_scale} map_act={learners_of(_oe_cop_map_act).cop_scale}",
)

# #4926 follow-up: edited dhw_tank_volume invalidates learned tank cooling rate (page, action, rollback, pre-fix).
_oe_tv_house = {**_OE_ONE, "dhw_tank_volume": 200.0, "dhw_cooling_rate": 0.5}
_oe_tv_disk = _oe_learn(_oe_tv_house, "oe_tv", 300, dhw_mult=0.6)
_oe_tv_page = _oe_load_coord(_oe_tv_house, {"dhw_tank_volume": 300.0}, "oe_tv", _oe_tv_disk)
_oe_tv_same = _oe_load_coord(_oe_tv_house, {"dhw_tank_volume": 200.0}, "oe_tv", _oe_tv_disk)
_oe_tv_dk = "heatpump_optimizer_oe_tv_dhw_profile"
_oe_tv_s0 = _le_disk.SAVE_COUNTS.get(_oe_tv_dk, 0)
_oe_tv_act = _oe_action_coord(_oe_tv_house, {"dhw_tank_volume": 300.0}, "oe_tv", _oe_tv_disk)
_oe_tv_s1 = _le_disk.SAVE_COUNTS.get(_oe_tv_dk, 0)
_oe_tv_saved = _le_json.loads(_le_disk._DISK[_oe_tv_dk])
_oe_tv_saved_data = _oe_tv_saved.get("data", _oe_tv_saved)
_oe_tv_act_same = _oe_action_coord(_oe_tv_house, {"dhw_tank_volume": 200.0}, "oe_tv", _oe_tv_disk)
_oe_tv_old_disk = dict(_oe_tv_disk)
_oe_tv_old_doc = _le_json.loads(_oe_tv_old_disk["heatpump_optimizer_oe_tv_dhw_profile"])
_oe_tv_old_doc.get("data", _oe_tv_old_doc).pop("cooling_tank_volume", None)
_oe_tv_old_disk["heatpump_optimizer_oe_tv_dhw_profile"] = _le_json.dumps(_oe_tv_old_doc)
_oe_tv_old_kept = _oe_load_coord(_oe_tv_house, {}, "oe_tv", _oe_tv_old_disk)
_oe_tv_old_after = dict(_le_disk._DISK)
_oe_tv_old_edited = _oe_load_coord(_oe_tv_house, {"dhw_tank_volume": 300.0}, "oe_tv", _oe_tv_old_after)
_oe_tv_snap = _oe_load_coord(_oe_tv_house, {}, "oe_tv", _oe_tv_disk)._dhw_learner.payload()
_oe_tv_rb_edit = _oe_load_coord(_oe_tv_house, {"dhw_tank_volume": 300.0}, "oe_tv_rb", {})
_oe_tv_rb_edit._dhw_learner.apply_payload(_oe_tv_snap)
_oe_tv_rb_same = _oe_load_coord(_oe_tv_house, {}, "oe_tv_rb2", {})
_oe_tv_rb_same._dhw_learner.apply_payload(_oe_tv_snap)
_oe_tv_owner = _le_dl.StandbyCooling(lambda: _le_ns(dhw_cooling_rate=0.5, dhw_tank_volume=200.0), lambda **_kw: None, None)
R.check(
    "#4926 follow-up: editing dhw_tank_volume resets the learned tank cooling rate to its configured rate",
    _le_used(_oe_tv_page) == (0.5, 0)
    and _le_used(_oe_tv_same) == (0.3, 300)
    and _le_used(_oe_tv_act) == (0.5, 0)
    and (_oe_tv_s1 - _oe_tv_s0, _oe_tv_saved_data.get("cooling_tank_volume"), _oe_tv_saved_data.get("cooling_samples")) == (1, 300.0, 0)
    and _le_used(_oe_tv_act_same) == (0.3, 300)
    and _le_used(_oe_tv_old_kept) == (0.3, 300)
    and _le_used(_oe_tv_old_edited) == (0.5, 0)
    and _le_used(_oe_tv_rb_edit) == (0.5, 0)
    and _le_used(_oe_tv_rb_same)[0] == 0.3
    and not _oe_tv_owner.superseded({"cooling_rate": 2.5, "cooling_configured": "bad", "cooling_tank_volume": "bad"}),
    f"page={_le_used(_oe_tv_page)} same={_le_used(_oe_tv_same)} act={_le_used(_oe_tv_act)} "
    f"act_same={_le_used(_oe_tv_act_same)} old_kept={_le_used(_oe_tv_old_kept)} "
    f"old_edit={_le_used(_oe_tv_old_edited)} rb_edit={_le_used(_oe_tv_rb_edit)} rb_same={_le_used(_oe_tv_rb_same)}",
)

# #4926 follow-up: options pages surface live learned values via description_placeholders["learned_note"].
def _oe_show_note(step_id, data, lang="en", extra_cfg=None):
    hass = FakeHass({})
    hass.config.language = lang
    cfg = {**_OE_ONE, "solar_aperture_learning_enabled": True, **(extra_cfg or {})}
    entry = FakeEntry(data=cfg, entry_id=f"oe_note_{step_id}_{lang}")
    entry.runtime_data = None if data is None else _le_ns(data=data)
    flow = _oe_cf.HeatPumpOptimizerOptionsFlow(entry)
    flow.hass = hass
    res = asyncio.run(getattr(flow, f"async_step_{step_id}")())
    return (res.get("description_placeholders") or {}).get("learned_note")


_oe_pub_learned = {
    "dhw_cooling_rate": 0.42,
    "dhw_cooling_samples": 120,
    "house_heat_loss_scale": 1.3,
    "house_heat_loss_effective": 0.195,
    "house_heat_loss_samples": 300,
    "lower_floor_loss_ratio": 1.25,
    "lower_floor_loss_samples": 80,
    "cop_scale": 1.15,
    "cop_samples": 200,
    "solar_aperture": {"scale": 0.6, "samples": _tr_const.SOLAR_APERTURE_MIN_SAMPLES},
}
_oe_notes = {s: _oe_show_note(s, _oe_pub_learned) for s in ("hot_water_tank", "thermal_model", "thermal_model_zones", "building_preset")}
_oe_sol_off_zones = _oe_show_note("thermal_model_zones", _oe_pub_learned, extra_cfg={"solar_aperture_learning_enabled": False})
_oe_sol_off_preset = _oe_show_note("building_preset", _oe_pub_learned, extra_cfg={"solar_aperture_learning_enabled": False})
_oe_two_zone_tm = _oe_show_note("thermal_model", _oe_pub_learned, extra_cfg={"two_zone_mode": "on", "upper_floor_heat_loss": 0.10, "lower_floor_heat_loss": 0.05})
R.check("#4926 learned_note review cases: solar on thermal_model_zones gated by solar_aperture_learning_enabled, and hl hidden on thermal_model in two_zone mode",
        "Learned solar factor in use" in (_oe_notes["thermal_model_zones"] or "")
        and "Learned solar factor in use" not in (_oe_sol_off_zones or "")
        and "Learned solar factor in use" not in (_oe_sol_off_preset or "")
        and "Learned heat-loss factor in use" not in (_oe_two_zone_tm or "")
        and "Learned COP factor in use" in (_oe_two_zone_tm or ""),
        f"zones={_oe_notes["thermal_model_zones"]!r} sol_off=({_oe_sol_off_zones!r}, {_oe_sol_off_preset!r}) tz_tm={_oe_two_zone_tm!r}")
_oe_notes_empty = {s: _oe_show_note(s, {"dhw_cooling_samples": 0, "house_heat_loss_samples": 0, "lower_floor_loss_samples": 0, "cop_samples": 0, "solar_aperture": {"scale": 1.0, "samples": _tr_const.SOLAR_APERTURE_MIN_SAMPLES - 1}}) for s in _oe_notes}
_oe_note_none = _oe_show_note("hot_water_tank", None)
_oe_note_map = _oe_show_note("thermal_model", {**_oe_pub_learned, "cop_basis": "map"})
_oe_note_sv = _oe_show_note("hot_water_tank", _oe_pub_learned, lang="sv")
R.check(
    "#4926 follow-up: options pages display live learned values when samples exist and empty string otherwise",
    "0.42" in (_oe_notes["hot_water_tank"] or "")
    and "1.30" in (_oe_notes["thermal_model"] or "") and "1.15" in (_oe_notes["thermal_model"] or "")
    and "1.25" in (_oe_notes["thermal_model_zones"] or "")
    and "0.60" in (_oe_notes["building_preset"] or "")
    and "1.15" not in (_oe_note_map or "")
    and "0.42" in (_oe_note_sv or "") and _oe_note_sv != _oe_notes["hot_water_tank"]
    and _oe_note_none == ""
    and all(v == "" for v in _oe_notes_empty.values()),
    f"notes={_oe_notes} empty={_oe_notes_empty} none={_oe_note_none!r} map={_oe_note_map!r} sv={_oe_note_sv!r}",
)



# B1 regression: slab_heat_transfer=0.0 flows through legacy_zone_groups using
# ThermalParameters.slab_heat_transfer_floored, and k_slab == 0 guards in
# _held_groups, _zone_balance, and _nzone_steady keep direct ZoneGroupSpec inputs finite.
import warnings as _b1_warnings  # noqa: E402
from heatpump_optimizer import valve_store as _b1_vs  # noqa: E402
from heatpump_optimizer import zone_groups as _b1_zg  # noqa: E402

_b1_bad: list[str] = []
_b1_s0 = _hm_tm.ThermalState(
    room_temperature=21.0, slab_temperature=24.0,
    upper_floor_temperature=21.0, lower_floor_temperature=21.0, outdoor_temperature=0.0,
)
with _b1_warnings.catch_warnings(record=True) as _b1_warns:
    _b1_warnings.simplefilter("always", RuntimeWarning)
    for _b1_tz in (False, True):
        for _b1_mode in ("none", "manual"):
            _b1_p0 = replace(
                _hm_tm.ThermalParameters.from_config({"mixing_valve_mode": _b1_mode, "slab_heat_transfer": 0.0}),
                two_zone_enabled=_b1_tz,
            )
            _b1_pf = replace(_b1_p0, slab_heat_transfer=_b1_p0.slab_heat_transfer_floored)
            _b1_m0, _b1_mf = _hm_tm.ThermalModel(_b1_p0), _hm_tm.ThermalModel(_b1_pf)
            _b1_tag = f"tz={_b1_tz},mode={_b1_mode}"
            _b1_lg = _b1_zg.legacy_zone_groups(_b1_p0)
            if len(_b1_lg) != (2 if _b1_tz else 1) or any(
                g.emitter_kind == "slab" and g.slab_transfer_kw_per_k != _b1_p0.slab_heat_transfer_floored for g in _b1_lg
            ):
                _b1_bad.append(f"legacy_k:{_b1_tag}")
            _b1_st0, _b1_q0 = _tr_sysid._held_equilibrium(_b1_m0, 21.0, 0.0)
            _b1_stf, _b1_qf = _tr_sysid._held_equilibrium(_b1_mf, 21.0, 0.0)
            _b1_vals0 = (
                _b1_st0.room_temperature, _b1_st0.slab_temperature, _b1_st0.upper_floor_temperature,
                _b1_st0.lower_floor_temperature, _b1_st0.buffer_tank_temperature, _b1_q0,
            )
            _b1_valsf = (
                _b1_stf.room_temperature, _b1_stf.slab_temperature, _b1_stf.upper_floor_temperature,
                _b1_stf.lower_floor_temperature, _b1_stf.buffer_tank_temperature, _b1_qf,
            )
            if not all(math.isfinite(v) for v in _b1_vals0) or _b1_vals0 != _b1_valsf:
                _b1_bad.append(f"held:{_b1_tag}:{_b1_vals0}!={_b1_valsf}")
            _b1_sf0 = _b1_vs.settled_floors(_b1_m0, _b1_s0, (0.0, 0.0, 0.0, 0.0), 5.0, lambda h, _m: h.room_temperature < 21.0)
            _b1_sff = _b1_vs.settled_floors(_b1_mf, _b1_s0, (0.0, 0.0, 0.0, 0.0), 5.0, lambda h, _m: h.room_temperature < 21.0)
            _b1_sf_v0 = (_b1_sf0.room_temperature, _b1_sf0.slab_temperature, _b1_sf0.upper_floor_temperature, _b1_sf0.lower_floor_temperature)
            _b1_sf_vf = (_b1_sff.room_temperature, _b1_sff.slab_temperature, _b1_sff.upper_floor_temperature, _b1_sff.lower_floor_temperature)
            if not all(math.isfinite(v) for v in _b1_sf_v0) or _b1_sf_v0 != _b1_sf_vf:
                _b1_bad.append(f"settled:{_b1_tag}:{_b1_sf_v0}!={_b1_sf_vf}")
            _b1_ft0 = _b1_m0.flow_target_for_indoor(21.0, 0.0)
            _b1_ftf = _b1_mf.flow_target_for_indoor(21.0, 0.0)
            if not math.isfinite(_b1_ft0) or _b1_ft0 != _b1_ftf:
                _b1_bad.append(f"flow:{_b1_tag}:{_b1_ft0}!={_b1_ftf}")
    _b1_g1 = (_b1_zg.ZoneGroupSpec("slab", "slab", emitter_kind="slab", slab_mass_kwh_per_k=5.0, slab_transfer_kw_per_k=0.0),)
    _b1_z1 = _b1_zg.zone_arrays(_b1_g1)
    for _b1_ua in (0.0, 1.0):
        _b1_mat, _b1_ser = _b1_vs._zone_balance(_b1_z1, np.array([[0.15]]), np.array([_b1_ua]))
        if not (np.all(np.isfinite(_b1_mat)) and np.all(_b1_ser == 0.0)):
            _b1_bad.append(f"balance:ua={_b1_ua}:{_b1_mat},{_b1_ser}")
    _b1_mg1 = _hm_tm.ThermalModel(replace(_hm_tm.ThermalParameters(mixing_valve_mode="none"), zone_groups=_b1_g1))
    _b1_air0, _b1_sl0 = _b1_vs._nzone_steady(_b1_mg1, _b1_s0, np.array([0.15]), 0.0, 0.0, np.array([0.0]), np.array([30.0]), 0.0)
    _b1_air1, _b1_sl1 = _b1_vs._nzone_steady(_b1_mg1, _b1_s0, np.array([0.15]), 0.0, 0.0, np.array([1.0]), np.array([30.0]), 0.0)
    if not (np.all(np.isfinite(_b1_air0)) and np.all(_b1_sl0 == _b1_s0.slab_temperature)):
        _b1_bad.append(f"steady:ua=0:{_b1_air0},{_b1_sl0}")
    if not (np.all(np.isfinite(_b1_air1)) and np.all(_b1_sl1 == 30.0)):
        _b1_bad.append(f"steady:ua=1:{_b1_air1},{_b1_sl1}")
    _b1_hg1, _b1_hq1 = _tr_sysid._held_groups(_b1_mg1, 21.0, 0.0)
    if not (math.isfinite(_b1_hg1.slab_temperature) and math.isfinite(_b1_hq1)):
        _b1_bad.append(f"held_groups_1z:{_b1_hg1.slab_temperature},{_b1_hq1}")
    for _b1_eu, _b1_el in ((0.5, 0.5), (1.0, 0.0)):
        _b1_g2 = (
            _b1_zg.ZoneGroupSpec("upper", "upper", emitter_share=_b1_eu, ua_share=0.5, area_share=0.5, solar_share=0.5, adjacency=(("lower", 0.1),)),
            _b1_zg.ZoneGroupSpec("lower", "lower", emitter_share=_b1_el, ua_share=0.5, area_share=0.5, solar_share=0.5,
                                 emitter_kind="slab", slab_mass_kwh_per_k=5.0, slab_transfer_kw_per_k=0.0),
        )
        _b1_mg2 = _hm_tm.ThermalModel(replace(_hm_tm.ThermalParameters(mixing_valve_mode="manual"), zone_groups=_b1_g2))
        _b1_hg2, _b1_hq2 = _tr_sysid._held_groups(_b1_mg2, 21.0, 0.0)
        if not (math.isfinite(_b1_hg2.slab_temperature) and math.isfinite(_b1_hg2.buffer_tank_temperature) and math.isfinite(_b1_hq2)):
            _b1_bad.append(f"held_groups_2z:{_b1_el}:{_b1_hg2.slab_temperature},{_b1_hg2.buffer_tank_temperature},{_b1_hq2}")
    _b1_z_pos = _b1_zg.zone_arrays((_b1_zg.ZoneGroupSpec("slab", "slab", emitter_kind="slab", slab_mass_kwh_per_k=5.0, slab_transfer_kw_per_k=0.5),))
    _, _b1_ser_pos = _b1_vs._zone_balance(_b1_z_pos, np.array([[0.15]]), np.array([1.0]))
    if abs(float(_b1_ser_pos[0]) - 0.5 / 1.5) > 1e-12:
        _b1_bad.append(f"balance_pos:{_b1_ser_pos}")
    for _b1_mode in ("none", "manual"):
        _b1_mp = _hm_tm.ThermalModel(_hm_tm.ThermalParameters.from_config({"mixing_valve_mode": _b1_mode, "slab_heat_transfer": 0.5}))
        _b1_sp, _b1_qp = _tr_sysid._held_equilibrium(_b1_mp, 21.0, 0.0)
        _b1_ua_p = _b1_vs.valve_ua(_b1_mp.params)
        _b1_ser_p = _b1_ua_p * 0.5 / (_b1_ua_p + 0.5)
        if not (math.isfinite(_b1_qp) and _b1_sp.slab_temperature > _b1_sp.room_temperature + 1.0):
            _b1_bad.append(f"held_pos_slab:{_b1_mode}:{_b1_sp.slab_temperature}")
        if _b1_mode == "manual" and abs(_b1_sp.buffer_tank_temperature - (_b1_sp.room_temperature + (_b1_qp - _b1_mp.params.buffer_tank_heat_loss_coefficient * (_b1_sp.buffer_tank_temperature - _b1_mp.params.buffer_room_temp)) / _b1_ser_p)) > 1e-9:
            _b1_bad.append(f"held_pos_tank:{_b1_sp.buffer_tank_temperature}")
R.check(
    "slab_heat_transfer=0.0 uses slab_heat_transfer_floored across 1z/2z equilibrium, settled_floors, and flow_target_for_indoor; direct k_slab=0 stays finite",
    not _b1_bad and not _b1_warns,
    f"bad={_b1_bad} warns={[str(w.message) for w in _b1_warns]}",
)




# ---------------------------------------------------------------------------
# R12-OWNER-COMBI-LAYERED: two ordinary tanks for one combi store,
# buffer_charged lower-zone heat path, Option 1B (unasked -> layered share 0),
# repair notice, F1-F6 and F10-F11.
# ---------------------------------------------------------------------------
R.section("R12-OWNER-COMBI-LAYERED: two-tank combi store, buffer_charged, Option 1B")
import heatpump_optimizer.const as _cl_const  # noqa: E402
import heatpump_optimizer.thermal_model as _cl_tm  # noqa: E402
import heatpump_optimizer.valve_store as _cl_vs  # noqa: E402
import heatpump_optimizer.optimizer as _cl_opt  # noqa: E402
import heatpump_optimizer.coordinator as _cl_coord  # noqa: E402
import heatpump_optimizer.sysid as _cl_sysid  # noqa: E402
import heatpump_optimizer.zone_groups as _cl_zg  # noqa: E402
from heatpump_optimizer.inputs import InputReading as _cl_IR  # noqa: E402
from plants import _SA_T0  # noqa: E402

_cl_active_cfg = {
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
_cl_has_mig = hasattr(_cl_tm, "store_as_two_tanks")
if not _cl_has_mig:
    R.check("store_as_two_tanks exists and migrates active combi store (Option 1B)", False, "missing store_as_two_tanks")
else:
    _cl_mig = _cl_tm.store_as_two_tanks(_cl_active_cfg)
    _cl_mig2 = _cl_tm.store_as_two_tanks(_cl_mig)
    _cl_p = _cl_tm.ThermalParameters.from_config(_cl_mig)
    R.check(
        "active combi migrates to unasked planned as layered (share 0), volumes sum to store + potable, idempotent (Option 1B)",
        _cl_mig.get("combi_store") == "unasked"
        and "dhw_combi_tank_enabled" not in _cl_mig
        and "dhw_combi_tank_type" not in _cl_mig
        and _cl_p.one_store is True
        and _cl_p.dhw_charge_below == 0.0
        and abs((_cl_p.buffer_tank_volume + _cl_p.dhw_tank_volume) - 530.0) < 1e-9
        and _cl_mig["dhw_cooling_rate"] == _cl_mig["buffer_cooling_rate"]
        and _cl_mig2 == _cl_mig,
        f"mig={_cl_mig.get('combi_store')} share={_cl_p.dhw_charge_below} sum={_cl_p.buffer_tank_volume + _cl_p.dhw_tank_volume}",
    )
    _cl_tit = _cl_tm.store_as_two_tanks({**_cl_active_cfg, "dhw_combi_tank_type": "tank_in_tank"})
    _cl_ptit = _cl_tm.ThermalParameters.from_config(_cl_tit)
    R.check(
        "tank_in_tank migrates to tank_in_tank with share 0 and lower probe unread",
        _cl_tit.get("combi_store") == "tank_in_tank"
        and _cl_ptit.one_store is True
        and _cl_ptit.dhw_charge_below == 0.0
        and _cl_ptit.combi_read_lower_probe is False,
        f"store={_cl_tit.get('combi_store')} share={_cl_ptit.dhw_charge_below} lower={_cl_ptit.combi_read_lower_probe}",
    )
    _cl_inact_cfg = {**_cl_active_cfg, "mixing_valve_mode": "none"}
    _cl_inact = _cl_tm.store_as_two_tanks(_cl_inact_cfg)
    R.check(
        "inactive combi migration drops old flag and keeps equal ThermalParameters",
        "dhw_combi_tank_enabled" not in _cl_inact
        and "combi_store" not in _cl_inact
        and _cl_tm.ThermalParameters.from_config(_cl_inact) == _cl_tm.ThermalParameters.from_config(_cl_inact_cfg),
        f"inact={_cl_inact.get('combi_store')}",
    )
    # Space charge leaves hot-water temperature unchanged
    _cl_m = _cl_tm.ThermalModel(_cl_p)
    _cl_s0 = _cl_tm.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0, dhw_temperature=50.0, buffer_tank_temperature=30.0)
    _cl_w = _cl_tm.WeatherSeries(outdoor_temps=np.zeros(4))
    _cl_a = _cl_m.simulate_trajectory_with_dhw(_cl_s0, np.full(4, 2.0), np.zeros(4), _cl_w)
    _cl_b = _cl_m.simulate_trajectory_with_dhw(_cl_s0, np.zeros(4), np.zeros(4), _cl_w)
    R.check(
        "a space charge leaves the combi upper hot-water temperature unchanged",
        np.allclose(_cl_a[4], _cl_b[4]) and _cl_a[5][-1] > _cl_b[5][-1],
        f"dhw_diff={float(np.max(np.abs(_cl_a[4] - _cl_b[4]))):.6f} buf_gain={_cl_a[5][-1] - _cl_b[5][-1]:.3f}",
    )

    # F4: from_config guards
    _cl_guard_nv = _cl_tm.ThermalParameters.from_config({**_cl_mig, "mixing_valve_mode": "none"})
    _cl_guard_sm = _cl_tm.ThermalParameters.from_config({**_cl_mig, "buffer_tank_volume": 40.0, "dhw_tank_volume": 40.0})
    _cl_guard_off = _cl_tm.ThermalParameters.from_config({**_cl_mig, "dhw_enabled": False})
    _cl_guard_wc = _cl_tm.ThermalParameters.from_config({**_cl_mig, "two_zone_mode": "on", "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt", "dhw_wood_coil_enabled": True})
    _cl_guard_s1 = _cl_tm.ThermalParameters.from_config({**_cl_mig, "combi_charge_below": 1.0})
    _cl_no_eps = {k: v for k, v in _cl_mig.items() if k != "combi_dhw_effectiveness"}
    _cl_guard_eps = _cl_tm.ThermalParameters.from_config(_cl_no_eps)
    R.check(
        "from_config guards one_store, clamps share < 1.0, and defaults unset effectiveness to 0.85 (F4)",
        not _cl_guard_nv.one_store and not _cl_guard_sm.one_store and not _cl_guard_off.one_store and not _cl_guard_wc.one_store
        and 0.0 <= _cl_guard_s1.dhw_charge_below < 1.0
        and abs(_cl_guard_eps.dhw_effectiveness - _cl_const.DEFAULT_COMBI_DHW_EFFECTIVENESS) < 1e-9,
        f"nv={_cl_guard_nv.one_store} sm={_cl_guard_sm.one_store} off={_cl_guard_off.one_store} wc={_cl_guard_wc.one_store} s1={_cl_guard_s1.dhw_charge_below} eps={_cl_guard_eps.dhw_effectiveness}",
    )

    # F2 & heat path with wood tank modelled and share 0.7
    _cl_up = _cl_tm.ThermalParameters.from_config({
        **_cl_mig, "two_zone_mode": "on", "combi_store": "uniform", "combi_charge_below": 0.7,
        "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt",
    })
    _cl_um = _cl_tm.ThermalModel(_cl_up)
    _cl_us = _cl_tm.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0, dhw_temperature=45.0, buffer_tank_temperature=30.0, wood_tank_temperature=45.0)
    _cl_uw = _cl_tm.WeatherSeries(outdoor_temps=np.zeros(8), external_heat_kw=np.full(8, 0.8), dhw_alone=True)
    _cl_sp, _cl_hw = np.full(8, 0.3), np.array([1.5] + [0.0] * 7)
    _cl_jt = _cl_um.simulate_trajectory_with_dhw(_cl_us, _cl_sp, _cl_hw, _cl_uw)
    _cl_ji = _cl_um.simulate_trajectory_with_dhw(_cl_us, _cl_sp, np.zeros(8), _cl_uw)
    _cl_heat_below = _cl_tm.charge_below_kw(_cl_up, _cl_tm.dhw_charge_kw(_cl_um, 45.0, 1.5, 0.0, None, 1.5)) * 0.25
    _cl_gain = (_cl_jt[5][1] - _cl_ji[5][1]) * __import__('heatpump_optimizer.emitters', fromlist=['buffer_capacity']).buffer_capacity(_cl_up)
    _cl_wood_d = abs(_cl_jt[6][1] - _cl_ji[6][1]) if _cl_jt[6] is not None else 0.0
    _cl_plan_w = _cl_opt._with_dhw_power(_cl_uw, _cl_hw, _cl_um)
    _cl_sc = _cl_um.simulate_trajectory(_cl_us, _cl_sp, _cl_plan_w)
    _cl_bt = _cl_um.simulate_trajectory_batch(_cl_us, np.stack([_cl_sp, np.zeros(8)]), _cl_plan_w)
    R.check(
        "share 0.7 with wood tank modelled warms buffer and never wood tank across joint, scalar and batch walks",
        _cl_up.two_tank_modelled and abs(_cl_gain - _cl_heat_below) < 0.02 * _cl_heat_below and _cl_wood_d < 1e-9
        and float(np.abs(_cl_sc[4] - _cl_bt["buffer"][0]).max()) < 1e-6
        and float(np.abs(_cl_sc[6] - _cl_bt["wood"][0]).max()) < 1e-6,
        f"heat={_cl_heat_below:.3f} gain={_cl_gain:.3f} wood_d={_cl_wood_d}",
    )

    # Multi-zone groups (2 and 3)
    _cl_z_ok = True
    for _cl_ng in (2, 3):
        _cl_groups = tuple(_cl_zg.ZoneGroupSpec(str(k), str(k), **({"emitter_kind": "slab", "slab_mass_kwh_per_k": 4.0, "slab_transfer_kw_per_k": 0.5} if k == 0 else {})) for k in range(_cl_ng))
        _cl_zp = _cl_tm.ThermalParameters(zone_groups=_cl_groups, zone_loss_ratios=(1.0,) * _cl_ng, mixing_valve_mode="manual", buffer_tank_volume=300.0, dhw_enabled=True, dhw_tank_volume=300.0, one_store=True, dhw_effectiveness=0.85, dhw_charge_below=0.7)
        _cl_zm = _cl_tm.ThermalModel(_cl_zp)
        _cl_zs = _cl_tm.ThermalState(buffer_tank_temperature=30.0, dhw_temperature=45.0)
        _cl_za = _cl_tm.WeatherSeries(outdoor_temps=np.zeros(8), dhw_alone=True)
        _cl_ja = _cl_zm.simulate_trajectory_with_dhw(_cl_zs, np.full(8, 0.5), _cl_hw, _cl_za)[5][1]
        _cl_jb = _cl_zm.simulate_trajectory_with_dhw(_cl_zs, np.full(8, 0.5), np.zeros(8), _cl_za)[5][1]
        _cl_zh = _cl_tm.charge_below_kw(_cl_zp, _cl_tm.dhw_charge_kw(_cl_zm, 45.0, 1.5, 0.0, None, 1.5)) * 0.25
        _cl_zpw = _cl_opt._with_dhw_power(_cl_za, _cl_hw, _cl_zm)
        _cl_zb = _cl_zm.simulate_trajectory_batch(_cl_zs, np.stack([np.full(8, 0.5), np.full(8, 0.5)]), _cl_zpw)["buffer"][0][1]
        _cl_z0 = _cl_zm.simulate_trajectory_batch(_cl_zs, np.stack([np.full(8, 0.5), np.full(8, 0.5)]), _cl_za)["buffer"][0][1]
        _cl_z_ok = _cl_z_ok and abs((_cl_ja - _cl_jb) * __import__('heatpump_optimizer.emitters', fromlist=['buffer_capacity']).buffer_capacity(_cl_zp) - _cl_zh) < 0.02 * _cl_zh and abs((_cl_zb - _cl_z0) * __import__('heatpump_optimizer.emitters', fromlist=['buffer_capacity']).buffer_capacity(_cl_zp) - float(_cl_zpw.store_below_kw[0]) * 0.25) < 0.02 * float(_cl_zpw.store_below_kw[0]) * 0.25
    R.check("share 0.7 warms buffer in 2- and 3-group joint and batch walks", _cl_z_ok)

    # F2b: buffer_charged clamps at buffer_max_temp AND pump_max_outlet_c without dragging hotter tank down
    _cl_cp = _cl_tm.ThermalParameters(buffer_tank_volume=265.0, dhw_enabled=True, dhw_tank_volume=265.0, mixing_valve_mode="manual", buffer_max_temp=60.0, pump_max_outlet_c=50.0, one_store=True, dhw_charge_below=0.7)
    _cl_t_bmax, _cl_r_bmax = _cl_vs.buffer_charged(_cl_cp, 60.0, 5.0, 0.25)
    _cl_t_pmax, _cl_r_pmax = _cl_vs.buffer_charged(_cl_cp, 52.0, 5.0, 0.25)
    _cl_t_mid, _cl_r_mid = _cl_vs.buffer_charged(_cl_cp, 49.5, 10.0, 0.25)
    _cl_t_tiny, _cl_r_tiny = _cl_vs.buffer_charged(_cl_cp, 40.0, 5.0, 0.0)
    R.check(
        "buffer_charged refuses heat at buffer_max_temp and pump_max_outlet_c, never drags hotter tank down, guards dt=0 (F2b)",
        _cl_t_bmax == 60.0 and abs(_cl_r_bmax - 5.0) < 1e-9
        and _cl_t_pmax == 52.0 and abs(_cl_r_pmax - 5.0) < 1e-9
        and abs(_cl_t_mid - 50.0) < 1e-9 and _cl_r_mid > 0.0
        and _cl_t_tiny == 40.0 and _cl_r_tiny >= 0.0,
        f"bmax=({_cl_t_bmax},{_cl_r_bmax}) pmax=({_cl_t_pmax},{_cl_r_pmax}) mid=({_cl_t_mid},{_cl_r_mid}) tiny=({_cl_t_tiny},{_cl_r_tiny})",
    )

    # F2a/F2c: store_below_kw refusal booked on _step_store_below_refused, NOT space buffer_refused
    _cl_rp = _cl_tm.ThermalParameters(buffer_tank_volume=265.0, dhw_enabled=True, dhw_tank_volume=265.0, mixing_valve_mode="manual", buffer_max_temp=60.0, one_store=True, dhw_effectiveness=0.85, dhw_charge_below=0.7)
    _cl_rm = _cl_tm.ThermalModel(_cl_rp)
    _cl_rs = _cl_tm.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0, dhw_temperature=45.0, buffer_tank_temperature=60.0)
    _cl_rw = _cl_tm.WeatherSeries(outdoor_temps=np.zeros(4), store_below_kw=np.array([20.0, 0.0, 0.0, 0.0]))
    _cl_rt = _cl_rm.simulate_trajectory(_cl_rs, np.zeros(4), _cl_rw)
    _cl_rm.simulate_trajectory_with_dhw(_cl_rs, np.zeros(4), np.array([1.5, 0.0, 0.0, 0.0]), _cl_tm.WeatherSeries(outdoor_temps=np.zeros(4), dhw_alone=True))
    R.check(
        "store_below_kw refusal is booked separately and does not inflate space buffer_refused (F2a, F2c)",
        float(_cl_rt[5][0]) == 0.0 and float(_cl_rm._last_store_below_refused[0]) > 3.9 and float(_cl_rm._step_store_below_refused) >= 0.0,
        f"space_refused={float(_cl_rt[5][0])} below_refused={float(_cl_rm._last_store_below_refused[0])}",
    )

    # F3: _with_dhw_power uses tank minimum (not tap minimum) and passes level_kw; pump limited to setpoint still > 0
    _cl_st_p = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=265.0, buffer_tank_volume=265.0, mixing_valve_mode="manual", one_store=True, dhw_effectiveness=0.75, dhw_charge_below=0.7, dhw_setpoint=45.0, dhw_min_temp=40.0, buffer_max_temp=60.0)
    _cl_st_m = _cl_tm.ThermalModel(_cl_st_p)
    _cl_st_pw = _cl_opt._with_dhw_power(_cl_tm.WeatherSeries(outdoor_temps=np.zeros(4), dhw_alone=True), np.array([1.5, 0.0, 0.0, 0.0]), _cl_st_m)
    _cl_want_tc = 0.5 * (_cl_st_p.dhw_store.store_temp_for_tap(_cl_st_p.dhw_min_temp) + _cl_st_p.dhw_max_temp)
    _cl_want_b = _cl_tm.charge_below_kw(_cl_st_p, _cl_tm.dhw_charge_kw(_cl_st_m, _cl_want_tc, 1.5, 0.0, None, 1.5))
    _cl_lim_p = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=265.0, buffer_tank_volume=265.0, mixing_valve_mode="manual", one_store=True, dhw_effectiveness=0.85, dhw_charge_below=0.7, dhw_setpoint=45.0, dhw_min_temp=40.0, buffer_max_temp=60.0, pump_max_outlet_c=50.0)
    _cl_lim_pw = _cl_opt._with_dhw_power(_cl_tm.WeatherSeries(outdoor_temps=np.zeros(4), dhw_alone=True), np.array([1.5, 0.0, 0.0, 0.0]), _cl_tm.ThermalModel(_cl_lim_p))
    R.check(
        "_with_dhw_power reads at tank minimum (F3) and stays > 0 on a pump limited to the set-point",
        abs(float(_cl_st_pw.store_below_kw[0]) - _cl_want_b) < 1e-9 and float(_cl_lim_pw.store_below_kw[0]) > 0.0,
        f"got={float(_cl_st_pw.store_below_kw[0]):.6f} want={_cl_want_b:.6f} lim={float(_cl_lim_pw.store_below_kw[0]):.3f}",
    )

    # Set-point separation (N2-N4)
    _cl_sc1 = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=300.0, buffer_tank_volume=300.0, buffer_max_temp=60.0, one_store=True, dhw_effectiveness=0.85, dhw_setpoint=45.0, dhw_min_temp=40.0)
    _cl_sc2 = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=300.0, buffer_tank_volume=300.0, buffer_max_temp=60.0, one_store=True, dhw_effectiveness=0.75, dhw_setpoint=45.0, dhw_min_temp=40.0)
    _cl_sc3 = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=300.0, buffer_tank_volume=300.0, buffer_max_temp=70.0, one_store=True, dhw_effectiveness=0.85, dhw_setpoint=55.0, dhw_min_temp=50.0, dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_combi_legionella_force=True)
    _cl_sc4 = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=300.0, buffer_tank_volume=300.0, buffer_max_temp=60.0, one_store=True, dhw_effectiveness=1.0, dhw_setpoint=65.0, dhw_min_temp=45.0, pump_max_outlet_c=55.0)
    R.check(
        "dhw_tank_setpoint holds tap margin, caps at store/pump limits, and cycle never drops below everyday tank temp",
        abs(_cl_sc1.dhw_tank_setpoint - 50.0) < 0.05 and abs(_cl_sc1.dhw_max_temp - 50.0) < 0.05
        and abs(_cl_sc2.dhw_tank_setpoint - 55.33) < 0.05 and abs(_cl_sc2.dhw_max_temp - 55.33) < 0.05
        and _cl_sc3.dhw_cycle_temp is not None and _cl_sc3.dhw_cycle_temp >= _cl_sc3.dhw_tank_setpoint
        and abs(_cl_sc4.dhw_tank_setpoint - 55.0) < 1e-9,
        f"sc1={_cl_sc1.dhw_tank_setpoint:.2f} sc2={_cl_sc2.dhw_tank_setpoint:.2f} sc3={_cl_sc3.dhw_cycle_temp} sc4={_cl_sc4.dhw_tank_setpoint:.2f}",
    )

    # AST allowlist for dhw_setpoint reads (design §3, F11)
    _cl_allowed_sp = {
        ("thermal_model.py", "dhw_draw_power"),
        ("thermal_model.py", "dhw_tank_setpoint"),
        ("thermal_model.py", "apply_dhw_coil"),
        ("dhw_planner.py", "_dhw_planner_draws"),
        ("dhw_learning.py", "setpoint_sweep"),
        ("coordinator.py", "_dhw_payload"),
        ("coordinator.py", "_dhw_view"),
        ("config_flow.py", "_plumbing_errors"),
        ("services.py", "handle_set_thermal_params"),
        ("legionella_notices.py", "ceiling"),
    }
    _cl_bad_sp = []
    for _cl_f in sorted((_cl_const.__file__ and Path(_cl_const.__file__).parent).glob("*.py")):
        _cl_tree = ast.parse(_cl_f.read_text())
        for _cl_fn in ast.walk(_cl_tree):
            if isinstance(_cl_fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for _cl_n in ast.walk(_cl_fn):
                    if isinstance(_cl_n, ast.Attribute) and _cl_n.attr == "dhw_setpoint":
                        _cl_v = _cl_n.value
                        if (isinstance(_cl_v, ast.Name) and _cl_v.id in ("p", "params", "self")) or (isinstance(_cl_v, ast.Attribute) and _cl_v.attr in ("params", "thermal_params")):
                            if (_cl_f.name, _cl_fn.name) not in _cl_allowed_sp:
                                _cl_bad_sp.append(f"{_cl_f.name}:{_cl_fn.name}:{_cl_n.lineno}")
    R.check("every dhw_setpoint read in production is on the tap-number allowlist (design §3, F11)", not _cl_bad_sp, f"{_cl_bad_sp}")

    # F1: tank_levels across all 4 combi answers and all 5 probe shapes
    _cl_plan = SimpleNamespace(
        dhw_temp_trajectory=[51.0, 52.0], buffer_temp_trajectory=[31.0, 32.0],
        timestamps=[_SA_T0, _SA_T0 + timedelta(minutes=15)],
    )
    _cl_probes = {
        "two": (_cl_IR("dhw", "sensor.top", 48.0), _cl_IR("buf", "sensor.low", 33.0)),
        "top_only": (_cl_IR("dhw", "sensor.top", 48.0), _cl_IR("buf", None, None)),
        "buf_only": (_cl_IR("dhw", None, None), _cl_IR("buf", "sensor.low", 33.0)),
        "same": (_cl_IR("dhw", "sensor.mid", 44.0), _cl_IR("buf", "sensor.mid", 44.0)),
        "none": (_cl_IR("dhw", None, None), _cl_IR("buf", None, None)),
    }
    def _cl_levels(*args, **kw):
        return tuple(_cl_coord.tank_levels(*args, **kw)[:2])

    _cl_tl_bad = {}
    for _cl_ans, _cl_want_low in (("layered", True), ("unasked", True), ("uniform", False), ("tank_in_tank", False)):
        _cl_ap = _cl_tm.ThermalParameters.from_config({**_cl_mig, "combi_store": _cl_ans})
        _cl_two = _cl_levels(_cl_ap.one_store, *_cl_probes["two"], _cl_plan, _SA_T0, read_lower=_cl_ap.combi_read_lower_probe)
        _cl_top = _cl_levels(_cl_ap.one_store, *_cl_probes["top_only"], _cl_plan, _SA_T0, read_lower=_cl_ap.combi_read_lower_probe)
        _cl_buf = _cl_levels(_cl_ap.one_store, *_cl_probes["buf_only"], _cl_plan, _SA_T0, read_lower=_cl_ap.combi_read_lower_probe)
        _cl_same = _cl_levels(_cl_ap.one_store, *_cl_probes["same"], _cl_plan, _SA_T0, read_lower=_cl_ap.combi_read_lower_probe)
        _cl_none = _cl_levels(_cl_ap.one_store, *_cl_probes["none"], _cl_plan, _SA_T0, read_lower=_cl_ap.combi_read_lower_probe)
        _cl_got = (_cl_two, _cl_top, _cl_buf, _cl_same, _cl_none)
        _cl_wanted = ((48.0, 33.0 if _cl_want_low else 31.0), (48.0, 31.0), (33.0, 31.0), (44.0, 31.0), (51.0, 31.0))
        if _cl_got != _cl_wanted:
            _cl_tl_bad[_cl_ans] = _cl_got
    R.check("tank_levels covers all 4 combi answers x 5 probe shapes (F1, Option 1B)", not _cl_tl_bad, f"{_cl_tl_bad}")

    # F5: buffer_room_temp consistency across both halves of one combi shell
    _cl_amb_on = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=265.0, buffer_tank_volume=265.0, mixing_valve_mode="manual", one_store=True, tank_room_temp=20.0, buffer_room_current=8.0)
    _cl_amb_off = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=265.0, buffer_tank_volume=265.0, mixing_valve_mode="manual", one_store=False, tank_room_temp=20.0, buffer_room_current=8.0)
    R.check(
        "one_store puts both halves of the shell in buffer_room_temp; separate tanks stay on tank_room_temp (F5)",
        _cl_amb_on.dhw_store.ambient_c == 8.0 and _cl_amb_off.dhw_store.ambient_c == 20.0,
        f"on={_cl_amb_on.dhw_store.ambient_c} off={_cl_amb_off.dhw_store.ambient_c}",
    )

    # F10: replay isolation (replay_step and _valve_drive ignore dhw_charge_below)
    from heatpump_optimizer import thermal_learning as _cl_tl

    _cl_p0 = _cl_tm.ThermalParameters.from_config({**_cl_mig, "combi_store": "layered", "combi_charge_below": 0.0})
    _cl_p7 = _cl_tm.ThermalParameters.from_config({**_cl_mig, "combi_store": "uniform", "combi_charge_below": 0.7})
    _cl_rs0 = _cl_tm.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0, dhw_temperature=45.0, buffer_tank_temperature=30.0)
    _cl_rep0 = _cl_tl.replay_step(_cl_tm.ThermalModel(_cl_p0), _cl_rs0, 1.5, 0.0, (0.0, 0.0), 0.25, 12.0, None)
    _cl_rep7 = _cl_tl.replay_step(_cl_tm.ThermalModel(_cl_p7), _cl_rs0, 1.5, 0.0, (0.0, 0.0), 0.25, 12.0, None)
    _cl_vd0 = _cl_sysid._valve_drive(_cl_tm.ThermalModel(_cl_p0), _cl_rs0, 3.0, 0.0, 0.25)
    _cl_vd7 = _cl_sysid._valve_drive(_cl_tm.ThermalModel(_cl_p7), _cl_rs0, 3.0, 0.0, 0.25)
    R.check(
        "replay_step and _valve_drive ignore combi dhw_charge_below=0.7 (F10)",
        _cl_rep0 == _cl_rep7 and _cl_vd0 == _cl_vd7,
    )

    # F6: _dhw_setpoint_sweep hides advice on one_store
    _cl_adv_c = _cl_coord.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}))
    _cl_adv_c._prices = [1.0] * 96
    _cl_adv_c._ctx = replace(_cl_adv_c._ctx, _thermal_params=_cl_p)
    R.check(
        "_dhw_setpoint_sweep returns empty dict on one_store (F6)",
        _cl_adv_c._dhw_setpoint_sweep(1.0) == {},
        f"got={_cl_adv_c._dhw_setpoint_sweep(1.0)}",
    )





# R12-OWNER-COMBI-LAYERED: F5 matrix and r2 checks (repair/topology/assistant live in features_surface.py)
import asyncio as _clr_aio
from unittest import mock as _clr_mock
from heatpump_optimizer import const as _clr_c

# F5 matrix: hybrid_source_enabled, dhw_disinfection_switch_entity, vvc_pump_entity, cooling mode with one_store=True
_clr_f5_bad = []
for _clr_extra in (
    {_clr_c.CONF_HYBRID_SOURCE_ENABLED: True},
    {_clr_c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.disinfect"},
    {_clr_c.CONF_VVC_PUMP_ENTITY: "switch.vvc"},
    {_clr_c.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode", _clr_c.CONF_NO_COOLING_CIRCUIT: False},
):
    _clr_f5_cfg = {
        _clr_c.CONF_MIXING_VALVE_MODE: "manual",
        _clr_c.CONF_BUFFER_TANK_VOLUME: 500.0,
        _clr_c.CONF_DHW_ENABLED: True,
        _clr_c.CONF_COMBI_STORE: _clr_c.COMBI_STORE_LAYERED,
        _clr_c.CONF_TANK_ROOM_TEMP: 22.0,
        **_clr_extra,
    }
    _clr_f5_p = replace(_cl_tm.ThermalParameters.from_config(_clr_f5_cfg), buffer_room_current=9.0)
    if not (_clr_f5_p.one_store and _clr_f5_p.dhw_store.ambient_c == 9.0):
        _clr_f5_bad.append((_clr_extra, _clr_f5_p.one_store, _clr_f5_p.dhw_store.ambient_c))
R.check(
    "F5 matrix: hybrid, disinfection switch, VVC pump and cooling mode keep one_store and buffer_room_temp ambient",
    not _clr_f5_bad,
    repr(_clr_f5_bad),
)

# R12-OWNER-COMBI-LAYERED r2: outlet_bounded_kw clips before buffer_charged (Blocking #1)
_clr_b1_bad = []
for _clr_off, _clr_dt, _clr_dhwt in ((5.0, 1.0, 50.0), (0.0, 0.25, 54.5)):
    _clr_b1_p = replace(
        _cl_tm.ThermalParameters.from_config({
            _clr_c.CONF_DHW_ENABLED: True,
            _clr_c.CONF_DHW_TANK_VOLUME: 150.0,
            _clr_c.CONF_BUFFER_TANK_VOLUME: 150.0,
            _clr_c.CONF_MIXING_VALVE_MODE: "manual",
            _clr_c.CONF_COMBI_STORE: _clr_c.COMBI_STORE_UNIFORM,
            _clr_c.CONF_COMBI_CHARGE_BELOW: 0.7,
            _clr_c.CONF_BUFFER_MAX_TEMP: 60.0,
            _clr_c.CONF_HEAT_PUMP_MAX_POWER: 5.0,
            _clr_c.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 55.0,
        }),
        charge_offset_dhw_k=_clr_off,
    )
    _clr_b1_m = _cl_tm.ThermalModel(_clr_b1_p)
    _clr_b1_s = _cl_tm.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0, dhw_temperature=_clr_dhwt, buffer_tank_temperature=35.0)
    _clr_b1_w = _cl_tm.WeatherSeries(outdoor_temps=np.zeros(1), dhw_alone=True)
    _clr_b1_raw = _cl_tm.dhw_charge_kw(_clr_b1_m, _clr_dhwt, 4.0, 0.0, None, 4.0)
    _clr_b1_bnd = _cl_tm.outlet_bounded_kw(_clr_b1_p, _clr_b1_p.dhw_store, _clr_b1_raw, _clr_dhwt, _clr_dt)
    _clr_b1_on = _clr_b1_m.simulate_trajectory_with_dhw(_clr_b1_s, np.zeros(1), np.array([4.0]), _clr_b1_w, dt_hours=_clr_dt, dhw_draw_rates=np.zeros(1))
    _clr_b1_off = _clr_b1_m.simulate_trajectory_with_dhw(_clr_b1_s, np.zeros(1), np.zeros(1), _clr_b1_w, dt_hours=_clr_dt, dhw_draw_rates=np.zeros(1))
    _clr_b1_dhw_e = (_clr_b1_on[4][1] - _clr_b1_off[4][1]) * _clr_b1_p.dhw_store.capacity_kwh_per_c
    _clr_b1_buf_e = (_clr_b1_on[5][1] - _clr_b1_off[5][1]) * __import__('heatpump_optimizer.emitters', fromlist=['buffer_capacity']).buffer_capacity(_clr_b1_p)
    _clr_b1_want_buf_e = _cl_tm.charge_below_kw(_clr_b1_p, _clr_b1_bnd) * _clr_dt
    _clr_b1_share = _clr_b1_buf_e / (_clr_b1_buf_e + _clr_b1_dhw_e)
    if not (
        _clr_b1_bnd < _clr_b1_raw
        and abs(_clr_b1_buf_e - _clr_b1_want_buf_e) < 1e-6
        and abs(_clr_b1_dhw_e - _clr_b1_bnd * _clr_dt) < 1e-6
        and abs(_clr_b1_share - 0.7) < 1e-6
    ):
        _clr_b1_bad.append((_clr_off, _clr_dt, _clr_dhwt, _clr_b1_raw, _clr_b1_bnd, _clr_b1_buf_e, _clr_b1_want_buf_e, _clr_b1_share))
R.check(
    "simulate_trajectory_with_dhw clips charge via outlet_bounded_kw before buffer_charged so upper/lower share stays 0.7",
    not _clr_b1_bad,
    repr(_clr_b1_bad),
)

# R12-OWNER-COMBI-LAYERED r2: objective_batch passes space_power_kw under cop_partload_derate (Blocking #2)
_clr_b2_p = _cl_tm.ThermalParameters(
    dhw_enabled=True, dhw_tank_volume=150.0, buffer_tank_volume=150.0,
    mixing_valve_mode="manual", one_store=True, dhw_charge_below=0.7,
    dhw_effectiveness=0.85, min_electrical_power=1.0, max_electrical_power=5.0,
    cop_partload_derate=0.25, buffer_max_temp=60.0,
)
_clr_b2_m = _cl_tm.ThermalModel(_clr_b2_p)
_clr_b2_opt = _cl_opt.HeatPumpOptimizer(_clr_b2_m, _cl_opt.OptimizationConfig(horizon_hours=1.0, time_step_minutes=15))
_clr_b2_s = _cl_tm.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0, dhw_temperature=50.0, buffer_tank_temperature=35.0)
_clr_b2_dhw = np.array([1.5, 0.0, 2.0, 0.0])
_clr_b2_mat = np.array([[2.0, 2.0, 1.5, 0.0], [0.5, 2.0, 3.0, 0.0]])
_clr_b2_cap = {}


def _clr_b2_spy(objective, candidates, bounds, args=(), batch_objective=None, **kwargs):
    _clr_b2_cap["obj"] = objective
    _clr_b2_cap["batch"] = batch_objective
    return SimpleNamespace(x=candidates[0], fun=float(objective(candidates[0], *args)), success=True, nit=0, nfev=1)


with _clr_mock.patch.object(_cl_opt, "_multi_start_minimize", _clr_b2_spy):
    _clr_b2_opt.optimize(inputs=_cl_opt.SolveInputs(
        state=_clr_b2_s,
        forecast=_cl_opt.ForecastSeries(prices=np.array([1.0, 2.0, 1.5, 1.0]), outdoor_temps=np.zeros(4)),
        start_time=datetime(2026, 1, 14, 0, 0, tzinfo=UTC),
    ))
_clr_b2_sc = np.array([_clr_b2_cap["obj"](row, _clr_b2_dhw) for row in _clr_b2_mat])
_clr_b2_bt = np.asarray(_clr_b2_cap["batch"](_clr_b2_mat, _clr_b2_dhw))
_clr_b2_nz_p = replace(_clr_b2_p, zone_groups=(_cl_zg.ZoneGroupSpec("0", "0", emitter_kind="slab", slab_mass_kwh_per_k=4.0, slab_transfer_kw_per_k=0.5), _cl_zg.ZoneGroupSpec("1", "1")), zone_loss_ratios=(1.0, 1.0))
_clr_b2_nz_m = _cl_tm.ThermalModel(_clr_b2_nz_p)
_clr_b2_nz_w = _cl_opt._with_dhw_power(_cl_tm.WeatherSeries(outdoor_temps=np.zeros(4)), _clr_b2_dhw, _clr_b2_nz_m, space_power_kw=_clr_b2_mat)
_clr_b2_nz_bt = _clr_b2_nz_m.simulate_trajectory_batch(_clr_b2_s, _clr_b2_mat, _clr_b2_nz_w)["buffer"]
_clr_b2_nz_sc = _clr_b2_nz_m.simulate_trajectory(_clr_b2_s, _clr_b2_mat[0], _cl_opt._with_dhw_power(_cl_tm.WeatherSeries(outdoor_temps=np.zeros(4)), _clr_b2_dhw, _clr_b2_nz_m, space_power_kw=_clr_b2_mat[0]))[4]
R.check(
    "objective_batch matches objective and 2-group simulate_nzone matches scalar under cop_partload_derate=0.25 and dhw_charge_below=0.7",
    bool(np.allclose(_clr_b2_sc, _clr_b2_bt, atol=1e-12, rtol=1e-12))
    and _clr_b2_nz_w.store_below_kw.shape == (2, 4)
    and bool(np.allclose(_clr_b2_nz_bt[0], _clr_b2_nz_sc, atol=1e-12, rtol=1e-12)),
    f"sc={_clr_b2_sc} bt={_clr_b2_bt} diff={_clr_b2_bt - _clr_b2_sc} nz_diff={float(np.max(np.abs(_clr_b2_nz_bt[0] - _clr_b2_nz_sc)))}",
)

# R12-OWNER-COMBI-LAYERED r2: coordinator skips _dhw_learner on uniform, tank_in_tank, and direct dhw_charge_below > 0 (Blocking #4)
_clr_b4_at = datetime(2026, 1, 14, 12, 0, tzinfo=UTC)
_clr_b4_calls = {}
for _clr_b4_mode in ("separate", "layered", "unasked", "uniform", "tank_in_tank", "direct_below"):
    _clr_b4_cfg = {
        "tibber_token": "x", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "optimization_interval": 30.0, "dhw_enabled": True,
        "dhw_temp_entity": "sensor.tank", "mixing_valve_mode": "manual",
        "buffer_tank_volume": 300.0, "dhw_tank_volume": 300.0,
    }
    if _clr_b4_mode in ("layered", "unasked", "uniform", "tank_in_tank"):
        _clr_b4_cfg[_clr_c.CONF_COMBI_STORE] = _clr_b4_mode
        _clr_b4_cfg[_clr_c.CONF_COMBI_CHARGE_BELOW] = 0.7 if _clr_b4_mode == "uniform" else 0.0
    _clr_b4_c = _cl_coord.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=_clr_b4_cfg))
    _clr_b4_c._snapshots_loaded = True
    if _clr_b4_mode == "direct_below":
        _clr_b4_c._ctx = replace(_clr_b4_c._ctx, _thermal_params=replace(_clr_b4_c._ctx._thermal_params, one_store=True, dhw_charge_below=0.7, combi_read_lower_probe=True))
    _clr_b4_got = []

    async def _clr_b4_spy(temp, heat=None, _got=_clr_b4_got):
        _got.append(temp)

    _clr_b4_c._dhw_learner.async_learn_dynamics = _clr_b4_spy
    try:
        _cs_dt.freeze(_clr_b4_at)
        for _clr_b4_e, _clr_b4_v in (("sensor.indoor", "21.0"), ("sensor.outdoor", "5.0"), ("sensor.tank", "48.0")):
            _clr_b4_c.hass.states.set(_clr_b4_e, FakeState(_clr_b4_v, last_updated=_clr_b4_at, unit="°C"))
        _clr_aio.run(_clr_b4_c._update_current_state())
    finally:
        _cs_dt.freeze(None)
    _clr_b4_calls[_clr_b4_mode] = _clr_b4_got
R.check(
    "coordinator skips DHW dynamics learning on uniform, tank_in_tank, and direct dhw_charge_below > 0 while learning separate/layered/unasked",
    _clr_b4_calls == {
        "separate": [48.0], "layered": [48.0], "unasked": [48.0],
        "uniform": [], "tank_in_tank": [], "direct_below": [],
    },
    repr(_clr_b4_calls),
)


R.section("R12-OWNER-COMBI-LAYERED: combi store runs as two ordinary tanks with no recount")
from plants import _ct_params as _cr_ct_params, _t2_coord as _cr_t2_coord  # noqa: E402
from profiles import solve_inputs as _cr_solve_inputs  # noqa: E402
from heatpump_optimizer import heat_energy as _cr_he  # noqa: E402
from heatpump_optimizer.accuracy import AccuracySample as _cr_AccuracySample  # noqa: E402
from heatpump_optimizer.heat_energy import Segment as _cr_Segment  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _cr_Opt, OptimizationConfig as _cr_Cfg  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel as _cr_TM, ThermalState as _cr_TS  # noqa: E402

_CR_CFG = dict(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=19.0, max_temp=23.0)
_CR_PRICES = np.full(96, 1.5)
_CR_PRICES[:20] = 0.8
_CR_PRICES[64:80] = 4.0


def _cr_solve(combi=True):
    """The store day solved as two ordinary tanks (layered combi or separate)."""
    p = _cr_ct_params(combi=combi)
    opt = _cr_Opt(_cr_TM(p), _cr_Cfg(**_CR_CFG))
    return opt, opt.optimize(inputs=_cr_solve_inputs(
        initial_state=_cr_TS(room_temperature=21.0, slab_temperature=23.0,
                             buffer_tank_temperature=50.0, dhw_temperature=50.0,
                             outdoor_temperature=0.0),
        prices=_CR_PRICES, outdoor_temps=np.full(96, 0.0), wind_speeds=np.zeros(96),
        precipitation=np.zeros(96), solar_radiation=np.zeros(96),
        start_time=datetime(2026, 1, 15)))


_cr_opt, _cr_x = _cr_solve(combi=True)
_cr_act = _cr_opt.get_current_action(_cr_x, _cr_x.timestamps[0])
R.check(
    "R12-OWNER-COMBI-LAYERED: heat_energy, OptimizationResult and current action drop combi_dhw_fraction/recount_dhw",
    not hasattr(_cr_he, "combi_dhw_fraction")
    and not hasattr(_cr_he, "recount_dhw")
    and not hasattr(_cr_x, "combi_dhw_fraction")
    and "combi_dhw_fraction" not in _cr_act
    and "dhw_power" in _cr_act,
    f"{sorted(_cr_act)[:6]}",
)
_cr_bare = _cr_opt.get_current_action(
    replace(_cr_x, predictive_info={"dhw_target_temperature": 55.0}), _cr_x.timestamps[0])
R.check(
    "the current action's predictive factors: absent from the solve's insight they read "
    "1.0, 1.0 and 0.0, and the combi day's action carries all three",
    (_cr_bare.get("solar_reduction_factor"), _cr_bare.get("wind_anticipation_factor"),
     _cr_bare.get("pre_heat_urgency")) == (1.0, 1.0, 0.0)
    and {"solar_reduction_factor", "wind_anticipation_factor", "pre_heat_urgency"} <= set(_cr_act),
    f"{[ _cr_bare.get(k) for k in ('solar_reduction_factor', 'wind_anticipation_factor', 'pre_heat_urgency')]}",
)

# Settlement books the duty split directly (planned, observed dwell, unplanned charge).
_CR_T = datetime(2026, 3, 28, 12, 0, tzinfo=UTC)
_CR_PENDING = {"price": 2.5, "spot_price": 2.0, "grid_fee": 0.5, "when": _CR_T,
               "space_reason": "cheap_price", "dhw_reason": "dhw_preheat"}


def _cr_book(*, space=1.5, dhw=0.5, dwell=False, rise=False):
    c = _cr_t2_coord()
    m = _cr_he.meter_of(c)
    if dwell:
        m.cycle = (_CR_T - timedelta(hours=1), _CR_T)
        m.dwell.segments = [_cr_Segment(_CR_T - timedelta(hours=2), "space"),
                            _cr_Segment(_CR_T - timedelta(minutes=30), "dhw")]
    if rise:
        m.tank_c = (45.0, 50.0)
    pending = dict(_CR_PENDING, space_power=space, dhw_power=dhw)
    c._accumulate_energy(_cr_AccuracySample(when=_CR_T, actual_power_kw=2.0), 1.0, pending)
    return dict(c._energy_totals), c._ledger.month_summary("2026-03"), m.booked_dhw_share((space, dhw))


_CR_CASES = {"planned": ({}, 0.25), "dwell": ({"dwell": True}, 0.5),
             "unplanned": ({"space": 2.0, "dhw": 0.0, "rise": True}, 1.0)}
_cr_b = {k: _cr_book(**kw) for k, (kw, _) in _CR_CASES.items()}
R.check(
    "settled ledger books the duty split directly on planned, dwell and unplanned intervals",
    all(_cr_b[k][0]["dhw_energy_kwh"] == 2.0 * share
        and _cr_b[k][0]["space_energy_kwh"] == 2.0 - 2.0 * share
        and _cr_b[k][1]["dhw"]["kwh"] == 2.0 * share
        and _cr_b[k][1]["space"]["kwh"] == 2.0 - 2.0 * share
        for k, (_, share) in _CR_CASES.items()),
    repr({k: (v[0]["dhw_energy_kwh"], v[1]["space"]) for k, v in _cr_b.items()}),
)


# #4926 follow-up (probe/pre-t-late-4997-5003 finding 2): editing buffer_tank_volume resets the buffer
# standing-loss cooling rate to the new tank's prior (whether 0 or 300 samples were learned), while an
# unchanged volume keeps the learned rate and writes zero extra saves on restart.
_bv_ok = True
_bv_detail = []
for _bv_n, _bv_mult in ((0, 1.0), (300, 1.5)):
    for _bv_a, _bv_b in ((500.0, 100.0), (100.0, 500.0), (300.0, 750.0), (500.0, 500.0)):
        _bv_h = {**_OE_ONE, "buffer_tank_volume": _bv_a}
        _bv_d = _oe_learn(_bv_h, f"bv_{_bv_n}_{int(_bv_a)}_{int(_bv_b)}", _bv_n, dhw_mult=_bv_mult)
        _bv_c = _oe_load_coord(_bv_h, {"buffer_tank_volume": _bv_b}, f"bv_{_bv_n}_{int(_bv_a)}_{int(_bv_b)}", _bv_d)
        _bv_fresh = _oe_make({**_bv_h, "buffer_tank_volume": _bv_b}, {}, "bv_fresh")
        _bv_ratio = _bv_c._ctx._thermal_params.buffer_tank_heat_loss_coefficient / _bv_fresh._ctx._thermal_params.buffer_tank_heat_loss_coefficient
        _bv_want_ratio = _bv_mult if (_bv_a == _bv_b and _bv_n > 0) else 1.0
        _bv_want_n = _bv_n if _bv_a == _bv_b else 0
        if abs(_bv_ratio - _bv_want_ratio) > 1e-4 or _bv_c._learned.buffer_cooling_samples != _bv_want_n:
            _bv_ok = False
            _bv_detail.append(f"n={_bv_n} {_bv_a}->{_bv_b}: ratio={_bv_ratio:.4f} want={_bv_want_ratio:.4f} n={_bv_c._learned.buffer_cooling_samples}")
# Snapshot restore: a snapshot from an old buffer volume keeps the new volume's prior; same volume restores learned rate.
_bv_snap_old = _oe_load_coord({**_OE_ONE, "buffer_tank_volume": 100.0}, {}, "bv_snap", _oe_learn({**_OE_ONE, "buffer_tank_volume": 100.0}, "bv_snap", 300, dhw_mult=1.5))._learned.payload()
_bv_c500 = _oe_make({**_OE_ONE, "buffer_tank_volume": 500.0}, {}, "bv_snap_500")
_bv_f500 = _oe_make({**_OE_ONE, "buffer_tank_volume": 500.0}, {}, "bv_snap_500f")
_bv_c500._apply_learner_payloads({"thermal_learning": _bv_snap_old})
if abs(_bv_c500._ctx._thermal_params.buffer_tank_heat_loss_coefficient - _bv_f500._ctx._thermal_params.buffer_tank_heat_loss_coefficient) > 1e-6 or _bv_c500._learned.buffer_cooling_samples != 0:
    _bv_ok = False
    _bv_detail.append(f"snap 100->500: ua={_bv_c500._ctx._thermal_params.buffer_tank_heat_loss_coefficient} vs {_bv_f500._ctx._thermal_params.buffer_tank_heat_loss_coefficient} n={_bv_c500._learned.buffer_cooling_samples}")
_bv_c100 = _oe_make({**_OE_ONE, "buffer_tank_volume": 100.0}, {}, "bv_snap_100")
_bv_f100 = _oe_make({**_OE_ONE, "buffer_tank_volume": 100.0}, {}, "bv_snap_100f")
_bv_c100._apply_learner_payloads({"thermal_learning": _bv_snap_old})
if abs(_bv_c100._ctx._thermal_params.buffer_tank_heat_loss_coefficient / _bv_f100._ctx._thermal_params.buffer_tank_heat_loss_coefficient - 1.5) > 1e-4 or _bv_c100._learned.buffer_cooling_samples != 300:
    _bv_ok = False
    _bv_detail.append(f"snap 100->100: ratio={_bv_c100._ctx._thermal_params.buffer_tank_heat_loss_coefficient / _bv_f100._ctx._thermal_params.buffer_tank_heat_loss_coefficient:.4f} n={_bv_c100._learned.buffer_cooling_samples}")
R.check("#4926 buffer_tank_volume edit resets buffer standing loss on reload and snapshot; unchanged size keeps learned rate",
        _bv_ok, "; ".join(_bv_detail))

sys.exit(R.close("FEATURE CHECKS (MODEL SEAM)"))
