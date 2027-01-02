"""Feature checks of the plan seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_plan.py

The frozen feature script takes no new span and no new line
(dev/audit/harnesses/features_freeze.py). A span whose production modules
are mostly the plan seam's runs here instead, in its own process. Its
fixtures are built below rather than imported: a seam script shares no
process and no kill path with the frozen file.

The spans here:

- R11-OWNER-MODE-LEGS (#3859): the minimum heating and hot-water mode legs,
  through ``duty_legs`` (the plan rule), ``duty_switch`` (the execution
  check) and ``optimizer`` (the solve's availability).
- R11-OUTSIDE-HONEST-DHW-RUNS (#3805): hot-water charges committed as runs
  (``dhw_charges``), and the commit stage of a solve that prices a stop.
- R11-OUTSIDE-START-APPROACH (#3907): a run's first steps draw what the
  pump draws (``approach``, ``runs.received``, ``draw_range``).

- R11-D12-CAUSE-LANGUAGE-POLICY (#3798): each failure class's translation key
  and placeholder values, through ``price_model``, ``comfort_band`` and
  ``solve_gate`` (with the store's and the pump arbiter's repairs).

The span 'R11 seam actuation writes' (#3897) drives each write rail the step
tick added, at its own branch, through ``pump_arbiter`` and ``freq_control``.
"""
from __future__ import annotations

import asyncio as _asyncio
import json
import sys
from dataclasses import replace
import copy
from datetime import datetime, timedelta
from types import SimpleNamespace

import numpy as np
from homeassistant.util import dt as _sa_dt

from harness import SEPARATE_TANK, EndedTask, with_learners, learners_of, LEARNERS_CODE, FakeEntry as _DsFakeEntry, FakeHass, FakeState, Results, UTC, with_rows
from plants import _run_supply  # noqa: E402
from profiles import house as _un_house, prices as _un_prices, solve_inputs, weather as _un_weather

from heatpump_optimizer import boost as boost_mod
from heatpump_optimizer import duty_legs as _ds_legs
from heatpump_optimizer import duty_switch as _ds_mod
from heatpump_optimizer import frost_hold as _ml_frost_hold
from heatpump_optimizer import moisture
from heatpump_optimizer import optimizer as _dsp_om
from heatpump_optimizer import pump_arbiter as _sa_pa
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer import running_signal as _ds_rs
from heatpump_optimizer.entry_config import EntryConfig as _DsConfig
from heatpump_optimizer import dhw_start as _bl_start
from heatpump_optimizer.freq_control import FREQ_MIN_SAMPLES, FrequencyMap
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _DspOpt, OptimizationConfig as _DspCfg
from heatpump_optimizer.thermal_model import ThermalModel as _DspTM, ThermalParameters as _DspTP, ThermalState as _UnState, vapor_pressure

R = Results("Feature modules: the plan seam")

R.section("Batch C: what the coordinator does with one interval, a rule at a time")

# First in this script on purpose: with one of these rules broken the sections
# below stop on a None or a shape before a check speaks.
from dataclasses import replace as _br_replace
from heatpump_optimizer import away as _br_away
from heatpump_optimizer import const as _br_const
from heatpump_optimizer import coordinator as _br_co
from heatpump_optimizer import zone_learning as _br_zl
from heatpump_optimizer.optimizer import OptimizationConfig as _BrConfig
from homeassistant.util import dt as _fh_dt
from plants import (  # the shared fixture plants, not local copies
    _BrSwap,
    _R9F13_NOW,
    _br_answer,
    _br_at_noon,
    _br_coord,
    _br_min,
    _br_probe,
    _br_start,
    _br_tables,
    _br_two,
    _r9f13_make,
)

_br_table = _br_tables(R)


# The slab between two readings.
def _br_slab_now(hours):
    coord = _br_coord(f"slab_{hours}", _measured_power=1.0)

    async def replay(_coord, since, _label, _heat):
        return _br_replace(_br_start, slab_temperature=30.0 + since.dt_h)

    with _BrSwap(_br_co, _open_loop_plan_value=lambda *_args: 24.25), _BrSwap(LEARNERS_CODE, _replay_interval=replay):
        return _br_at_noon(lambda: learners_of(coord)._propagated_slab(_br_start, None if hours is None else _br_min(-60.0 * hours)))["slab_temperature"]


_br_table("the slab is carried over an interval of up to an hour and a half, that one included, and read off the plan over none or a longer one",
          _br_slab_now, ((0.5,), 30.5), ((1.5,), 31.5), ((1.51,), 24.25), ((0.0,), 24.25), ((-0.1,), 24.25), ((None,), 24.25))


# The lower floor's own loss.
def _br_taught(probe=True, frozen=None, fold=True, clean=True, was=None, off=0.4, predicted=True, out=0.0):
    """What one interval leaves the lower floor's split at, what it answered, and whether it saved."""
    saves, notes = [], []
    coord = _br_coord("taught")
    coord._ctx._thermal_params.two_zone_enabled = probe
    coord._ctx = _br_replace(coord._ctx, _current_state=_br_replace(_br_start, lower_floor_temperature=20.0 + off))
    learners_of(coord).splits[_br_zl.LOWER] = _br_zl.Split(1.0, 0) if was is None else was
    coord._learner_freezes = SimpleNamespace(note_freeze=lambda *args: notes.append(args))
    learners_of(coord).async_save = lambda: _br_answer(saves.append(1))
    began = _br_replace(_br_start, lower_floor_temperature=21.0, outdoor_temperature=out)
    span = SimpleNamespace(state=began, dt_h=0.5, power=1.0, start=_br_min(-30), end=_R9F13_NOW)
    zones = _br_zl.split_zones(_br_two, _br_probe) if probe else ()
    with _BrSwap(LEARNERS_CODE, _replay_gate=lambda *_args: (None, clean, frozen, fold), _replay_fabric=lambda *_args: _br_answer(_br_replace(_br_start, lower_floor_temperature=20.0) if predicted else None), space_evidence=lambda *_args, **_kw: None, learner_room_unread=lambda *_args: None), \
            _BrSwap(_br_co.zone_learning, split_zones=lambda *_args: zones), \
            _BrSwap(coord, _learning_frozen=lambda *_args, **_kw: None):
        answer = _br_at_noon(lambda: learners_of(coord)._async_learn_splits(span))
    held = learners_of(coord).splits[_br_zl.LOWER]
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
    learners_of(coord)._apply_split(_br_zl.LOWER, _br_zl.Split(ratio, 3))
    held = learners_of(coord).splits[_br_zl.LOWER]
    return held.ratio, held.samples, _br_co._ctx_of(coord)._thermal_params.lower_floor_loss_ratio


_br_was_ratio = _br_co._ctx_of(_br_coord("ratio"))._thermal_params.lower_floor_loss_ratio
_br_table("a learned ratio is held and planned with inside its bounds, and one that is no number changes nothing",
          _br_applied, ((1.4,), (1.4, 3, 1.4)), ((9.0,), (3.0, 3, 3.0)), ((float("nan"),), (1.0, 0, _br_was_ratio)))


def _br_learned(samples):
    coord = _br_coord("learned")
    learners_of(coord).splits[_br_zl.LOWER] = _br_zl.Split(1.2, samples)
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


_br_table("the next reading is compared with the plan at the end of the interval: at least one step on, at the shorter "
          "interval of an experiment too, and with none in a mode that plans nothing",
          lambda case: _br_next(**case),
          (({},), (2.0, 30.0)), (({"interval": 5.0},), (1.0, 5.0)), (({"step": 0.5},), (30.0, 30.0)), (({"interval": 60.0},), (4.0, 60.0)),
          (({"interval": 60.0, "commanded": True},), (2.0, 30.0)), (({"mode": "off"},), (None, 30.0)))

# Away.
_br_table("away lowers the hot water's floors to the holiday's, and never raises one already under it",
          lambda active, least, idle: [_br_away.solve_bands(
              _BrConfig(), SimpleNamespace(dhw_min_temp=least, dhw_idle_min_temp=idle),
              _br_away.AwayState(active=active, dhw_min_temperature=40.0))[1][k] for k in ("dhw_min_temp", "dhw_idle_min_temp")],
          ((True, 50.0, 45.0), [40.0, 40.0]), ((True, 35.0, 45.0), [35.0, 40.0]), ((False, 50.0, 45.0), [50.0, 45.0]))


R.section("Ledgered survivors, plan seam: a price series at its ends, and the wear account's first start")

from heatpump_optimizer import price_model as _sp_pm  # noqa: E402
from heatpump_optimizer import wear as _sp_wear  # noqa: E402

_SP_T0 = datetime(2026, 1, 7, 0, 0, tzinfo=UTC)


def _sp_extend(known, n, starts, model=None):
    """The extended prices of ``n`` steps with ``starts`` known step times, or the error raised."""
    try:
        return [round(float(p), 9) for p in _sp_pm.extend_price_series(known, n, [_SP_T0 + timedelta(hours=i) for i in range(starts)], model)[0]]
    except Exception as err:  # noqa: BLE001 - its name is the reading
        return type(err).__name__


def _sp_shape(value):
    """A trusted model whose every shape factor is ``value`` and whose guess is the level it is given."""
    return SimpleNamespace(shape_for=lambda when: np.full(24, value), confidence=lambda when: 1.0,
                           predict=lambda when, level: level, sigma=lambda when, level: 0.0)


_sp_got = [_sp_extend([2.0] * 4, 6, s, _sp_shape(0.5)) for s in (6, 4, 2)]
R.check("a price series longer than its step times is extended from the last of them; null: with every time the same",
        _sp_got == [[2.0] * 4 + [4.0] * 2] * 3, str(_sp_got))
_sp_got = [_sp_extend([2.0], 2, 2, _sp_shape(v)) for v in (1e-6, 2e-6)]
R.check("a shape averaging 1e-6 over the known hours does not scale the level; null: 2e-6 does", _sp_got == [[2.0, 2.0], [2.0, 1e6]], str(_sp_got))


def _sp_asked(known):
    """How often a four-step horizon with ``known`` published hours asks the model for its shape."""
    asked, model = [], _sp_shape(0.5)
    model.shape_for = lambda when: asked.append(when) or np.full(24, 0.5)
    _sp_extend([2.0] * known, 4, 4, model)
    return len(asked)


_sp_got = [_sp_asked(k) for k in (3, 4, 5)]
R.check("published prices over the whole horizon ask the model nothing; null: one hour short asks it for each known hour", _sp_got == [3, 0, 0], str(_sp_got))
_sp_got = [_sp_pm._entries_by_day([{"starts_at": _SP_T0.isoformat(), "total": t}]) for t in ("nan", "inf", 1.5)]
R.check("a price entry that is no finite number is no entry; null: a finite one is", _sp_got == [{}, {}, {"2026-01-07": {0: {0: 1.5}}}], str(_sp_got))

_sp_got = _sp_wear.StartCounter.from_dict({"months": {"2026-01": 1, "2026-02": 0, "2026-03": 2}}).months
R.check("a month with one start is restored; null: one with none is not", _sp_got == {"2026-01": 1, "2026-03": 2}, str(_sp_got))
_sp_got = [_sp_wear.wear_price_per_start(c, 1000) for c in (float("inf"), float("nan"), -5.0, 0.0, 5000.0)]
R.check("a replacement cost that is not a positive amount wears nothing; null: 5000 over 1000 starts is 5", _sp_got == [0.0] * 4 + [5.0], str(_sp_got))


R.section("Batch D: what one room reading may cut, and what keeps the pump on")

from plants import _BrSwap, _R9F13_NOW, _br_at_noon  # noqa: E402

from heatpump_optimizer import early_cutoff as _bb_cut  # noqa: E402

_bb_ns = SimpleNamespace


# The temperature it cuts at.
def _bb_defrost(ok, flag, tank=None):
    with _BrSwap(_bb_cut, entry_reader=lambda *_args, **_kw: _bb_ns(read_bool=lambda _key: _bb_ns(ok=ok, flag=flag)), tank_reason=lambda _inp: tank):
        return _bb_cut._plant_exempt(_bb_ns(hass=None, config={}))


_br_table("a defrost keeps the pump on where its flag is up and usable; else a cold tank does, or nothing",
          _bb_defrost, ((True, True, "tank_cold"), "defrost"), ((True, False), None), ((False, True), None), ((False, False), None), ((True, False, "tank_cold"), "tank_cold"))


R.section("Batch D: the peak charge and its batch twin ask one guard and one excess rule")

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


R.section("minimum heating and hot-water mode legs (R11-OWNER-MODE-LEGS, #3859)")
# The fixtures, rebuilt from the duty-switch sections of tests/features.py: the
# arbiter's coordinator surface, a plan of steps, and the split ``_share`` serves.
from plants import _DS_T0, _DS_OPTS, _DS_LEG, _ML_OFF, _ds_plan, _ds_pkg  # noqa: E402
from plants import _SA_T0, _sh_inputs, _sh_none  # noqa: E402


class _DsArb:
    """The arbiter's coordinator surface: a both step split hot water first, then a space step."""

    def __init__(self, extra=None, entry_id=None):
        self.hass = FakeHass({
            "select.pump_mode": FakeState("Heating + DHW", attributes={"options": list(_DS_OPTS)}),
            "sensor.freq": FakeState("40"),
            "binary_sensor.defrost": FakeState("on"),
        })
        self._config = {
            "pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode",
            "compressor_freq_sensor": "sensor.freq", **_ML_OFF, **(extra or {}),
        }
        self.plan = SimpleNamespace(
            timestamps=[_DS_T0, _DS_T0 + timedelta(minutes=15)], power_schedule=[1.0, 1.5],
            dhw_power_schedule=[1.0, 0.0], optimal_setpoints=[21.0, 21.0])
        self.params = SimpleNamespace(
            dhw_setpoint=48.0, dhw_tank_setpoint=48.0, dhw_max_temp=60.0, dhw_cycle_temp=None, min_electrical_power=1.0,
            max_electrical_power=5.0, **SEPARATE_TANK)
        # A FakeEntry, weak-referenceable as a real entry is: off_restore keys its record on it.
        self.entry = _DsFakeEntry(entry_id=entry_id or f"ds{id(self)}")
        self.passes = 0
        self.mode, self.disinfecting, self.room_c = "auto", False, 20.0
        self.defrosting, self.tank_c, self.action = None, 45.0, {"heat_pump_on": True}

    def signal(self):
        """The coordinator's attach of the running signal, over this surface's frequency source."""
        _ds_rs.attach(_ds_rs.signal_for(self), *_ds_rs.source(
            self.hass, _DsConfig.from_mapping(self._config), lambda: self.params, lambda kw: False))
        return _ds_rs.signal_for(self)

    def arbiter_inputs(self):
        self.passes += 1
        # The coordinator attaches the running signal at the first pass's frozen clock.
        self.signal()
        return _sa_pa.ArbiterInputs(
            hass=self.hass, config=self._config, mode=self.mode, plan=self.plan, plan_stale=False,
            entry_released=False, state=SimpleNamespace(
                outdoor_temperature=2.0, room_temperature=self.room_c, dhw_temperature=self.tank_c),
            thermal=SimpleNamespace(params=self.params), params=self.params,
            action=self.action, measured_power_kw=None, disinfecting=self.disinfecting,
            defrosting=self.defrosting)


def _ds_split(learner, plan=None, minutes=range(15), between=None, c=None):
    """The duty ``_share`` serves at each minute of ``minutes``; ``between(c, minute)`` runs before each read."""
    if c is None:
        c = _DsArb()
        rec = _ds_mod.record_for(c)
        rec.learner, rec.loaded = learner, True
    c.plan = plan or c.plan
    out = ""
    for m in minutes:
        if between is not None:
            between(c, m)
        out += str(_sa_pa._share(c, c.arbiter_inputs(), "both", _DS_T0 + timedelta(minutes=m)))[0]
    return out


def _dsp_opt():
    """A solver over an install with hot water and a buffer tank, no stop priced."""
    params = _DspTP()
    params.mixing_valve_mode = "none"
    params.buffer_tank_volume = 750.0
    params.min_electrical_power, params.max_electrical_power = 1.5, 5.5
    params.dhw_enabled = True
    cfg = _DspCfg(clamp_planned_levels=False, cycling_cost=0.3)
    cfg.duty_switch_stop_probability, cfg.duty_switch_off_seconds = (0.0, 0.0), (0.0, 0.0)
    cfg.duty_switch_unlatched = (False, False)
    return _DspOpt(_DspTM(params), cfg)


# --- R11-OWNER-MODE-LEGS (#3859): minimum heating and hot-water mode legs ------
# Design: design/R11-OWNER-MODE-LEGS 0e59437a. Two rules, each driven through
# the production symbols. The plan rule is ``duty_legs``'s R1/R2 to a fixed
# point, idle continuing the mode. The execution check is
# ``duty_switch.served_leg``: no leaving a young leg, and no entering a leg the
# plan keeps for less than its minimum.
# Every number is invented. tests/features.py's duty-switch checks run with both
# options at 0, the null control that reproduces today's writes.
_ML_ON = {"mode_leg_heat_min_minutes": 10, "mode_leg_dhw_min_minutes": 10}


def _ml_rule(heat=0.0, dhw=0.0, before=_ds_legs.IDLE):
    return _ds_legs.LegRule("dhw", None, heat, dhw, before)


def _ml_legs(space_kw, dhw_kw, **rule):
    """Each step's legs as ``duty:minutes`` strings."""
    return [" ".join(f"{d}:{m:g}" for d, m in step)
            for step in _ds_legs.plan_legs(space_kw, dhw_kw, rule=_ml_rule(**rule))]


def _ml_writes(plans, options=_ML_ON, until_s=1740, every=60, hook=None):
    """Mode writes ``(second, mode)`` of passes every ``every`` s from 00:00, each plan in ``plans``
    (second -> plan) adopted by a pass at that second, the cycle's; ``hook(c, second)`` runs first."""
    c = _DsArb(options)
    _ds_mod.record_for(c).loaded = True
    writes = []

    async def run():
        for s in sorted(set(range(0, until_s + 1, every)) | set(plans)):
            now = _DS_T0 + timedelta(seconds=s)
            _sa_dt.freeze(now)
            c.plan = plans.get(s, c.plan)
            if hook is not None:
                hook(c, s)
            await _sa_pa.apply(c, now)
            mode = _sa_pa.state_for(c).written.get("mode")
            if mode and (not writes or writes[-1][1] != mode[0]):
                writes.append((s, mode[0]))
                c.hass.states.set("select.pump_mode", FakeState(
                    next(o for o in _DS_OPTS if _sa_pa.pump_mode.resolve(o) == mode[0]),
                    attributes={"options": list(_DS_OPTS)}))
    try:
        _asyncio.run(run())
    finally:
        _sa_dt.freeze(None)
    return writes


_ML_H, _ML_D, _ML_HD = _sa_pa.pump_mode.MODE_HEAT, _sa_pa.pump_mode.MODE_DHW, _sa_pa.pump_mode.MODE_HEAT_DHW
_ml_space2 = _ds_plan((0, 1.0, 0.0), (900, 1.0, 0.0))
# T1: a re-solve at 00:09:48 turns the executing space step into a both step whose
# hot-water leg (10 min, dhw 2.0 of 3.0 kW) ends 12 s later.
_ml_t1_both = _ds_plan((0, 1.0, 2.0), (900, 1.0, 0.0))
_ml_t1 = {name: _ml_writes(plans, options) for name, (plans, options) in {
    "fixed": ({0: _ml_space2, 588: _ml_t1_both}, _ML_ON),
    "off": ({0: _ml_space2, 588: _ml_t1_both}, {}),
    "adopted at 00:00": ({0: _ml_t1_both}, _ML_ON),
}.items()}
R.check(
    "T1, a cycle pass inside a re-solved both step enters its 10-min hot-water leg 12 s before the leg's end and "
    "keeps it its minimum (#5079); with the options at 0 the tick writes Heating 12 s on; null "
    "control, the same plan adopted at 00:00 writes hot water at 00:00 and Heating at 00:10",
    _ml_t1 == {"fixed": [(0, _ML_H), (588, _ML_D), (1200, _ML_H)], "off": [(0, _ML_H), (588, _ML_D), (600, _ML_H)],
               "adopted at 00:00": [(0, _ML_D), (600, _ML_H)]},
    str(_ml_t1),
)
# T1b: a re-solve changes the executing step's single duty: 00:00 becomes a hot-water
# step with 4 min left (00:11) or 11 min left (00:04, the null).
_ml_t1b_dhw = _ds_plan((0, 0.0, 1.0), (900, 1.0, 0.0))
_ml_t1b = {name: _ml_writes(plans, options) for name, (plans, options) in {
    "fixed": ({0: _ml_space2, 660: _ml_t1b_dhw}, _ML_ON),
    "off": ({0: _ml_space2, 660: _ml_t1b_dhw}, {}),
    "re-solved at 00:04": ({0: _ml_space2, 240: _ml_t1b_dhw}, _ML_ON),
    "next step idle": ({0: _ml_space2, 660: _ds_plan((0, 0.0, 1.0), (900, 0.0, 0.0))}, _ML_ON),
}.items()}
R.check(
    "T1b, #5079: a re-solve's hot-water step with 4 min left is entered at once and its minimum carries it into the "
    "next step, Heating at 00:21 (with the options at 0 it is a 4-min leg); null controls, 11 min left is written "
    "at once and left for Heating at the step's end, and 4 min followed by an idle step, which keeps the mode, "
    "is written",
    _ml_t1b == {"fixed": [(0, _ML_H), (660, _ML_D), (1260, _ML_H)], "off": [(0, _ML_H), (660, _ML_D), (900, _ML_H)],
                "re-solved at 00:04": [(0, _ML_H), (240, _ML_D), (900, _ML_H)],
                "next step idle": [(0, _ML_H), (660, _ML_D)]},
    str(_ml_t1b),
)
# T2: hot water written at 00:00; a re-solve a minute later makes the step space.
_ml_dhw2 = _ds_plan((0, 0.0, 1.0), (900, 0.0, 1.0))


def _ml_boost_space(c, s):
    if s == 60:
        boost_mod.held_for(c).set(boost_mod.CHANNEL_SPACE, True, _DS_T0 + timedelta(seconds=s))


_ml_t2 = {
    "fixed": _ml_writes({0: _ml_dhw2, 60: _ml_space2}),
    "off": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, {}),
    "leg already 10.5 min old": _ml_writes({0: _ml_dhw2, 630: _ml_space2}),
    "space boost": _ml_writes({0: _ml_dhw2}, hook=_ml_boost_space),
}
R.check(
    "T2, a hot-water leg younger than its minimum is not left: the re-solve at 00:01 switches to Heating at "
    "00:10, not 00:01 (options at 0: 00:01); null controls, a leg already past its minimum and a space boost "
    "pressed at 00:01 switch at once",
    _ml_t2 == {"fixed": [(0, _ML_D), (600, _ML_H)], "off": [(0, _ML_D), (60, _ML_H)],
               "leg already 10.5 min old": [(0, _ML_D), (630, _ML_H)],
               "space boost": [(0, _ML_D), (60, _ML_HD)]},
    str(_ml_t2),
)
# T3, R1: (space, both with a 6-min hot-water share, space); null, after a hot-water step.
_ml_t3 = {m: _ml_legs([1.0, 1.5, 1.0], [0.0, 1.0, 0.0], dhw=m)[1] for m in (0, 10, 12, 15)}
_ml_t3_null = {m: _ml_legs([0.0, 1.5, 1.0], [1.0, 1.0, 0.0], dhw=m)[1] for m in (0, 10, 12, 15)}
R.check(
    "T3, R1: a lone 6-min hot-water leg is lengthened to M = 10 (heating 5), and served whole hot water at "
    "M = 12 (heating 3 < SPLIT_MIN_MINUTES) and 15; null control, the same step after a hot-water step is "
    "unchanged at every M",
    _ml_t3 == {0: "dhw:6 space:9", 10: "dhw:10 space:5", 12: "dhw:15", 15: "dhw:15"}
    and set(_ml_t3_null.values()) == {"dhw:6 space:9"} and _ds_legs.SPLIT_MIN_MINUTES == 5.0,
    f"{_ml_t3} {_ml_t3_null}",
)
# T4, R2: (dhw, both with hot water 8 and heating 7, dhw); null, the next step space.
_ml_t4 = (_ml_legs([0.0, 7.0, 0.0], [1.0, 8.0, 1.0], heat=10), _ml_legs([0.0, 7.0, 1.0], [1.0, 8.0, 0.0], heat=10),
          _ml_legs([0.0, 7.0, 0.0], [1.0, 8.0, 1.0], heat=7))
R.check(
    "T4, R2: a 7-min heating leg between hot-water legs is served as hot water at N = 10; null controls, the "
    "next step serving space keeps the split, and N = 7 keeps it",
    _ml_t4 == (["dhw:15"] * 3, ["dhw:15", "dhw:8 space:7", "space:15"], ["dhw:15", "dhw:8 space:7", "dhw:15"]),
    str(_ml_t4),
)
# T5: a cascade. (space, both hot water 6 heating 9, dhw) at M = 10, N = 8: R1 lengthens the
# hot-water leg to 10, which leaves a 5-min heating leg between hot-water legs that R2 then merges.
_ml_t5 = (_ml_legs([1.0, 1.5, 0.0], [0.0, 1.0, 1.0], heat=8, dhw=10),
          _ml_legs([1.0, 1.5, 0.0], [0.0, 1.0, 1.0], dhw=10), _ml_legs([1.0, 1.5, 0.0], [0.0, 1.0, 1.0], heat=8))
R.check(
    "T5, the rule runs to a fixed point: R1's lengthening leaves a 5-min heating leg between hot-water legs, "
    "which R2 merges; controls, R1 alone stops at that leg and R2 alone (9 >= 8) merges nothing",
    _ml_t5 == (["space:15", "dhw:15", "dhw:15"], ["space:15", "dhw:10 space:5", "dhw:15"],
               ["space:15", "dhw:6 space:9", "dhw:15"]),
    str(_ml_t5),
)
# T6: idle continues the mode.
_ml_t6 = (_ml_legs([0.0, 5.0, 0.0, 0.0], [1.0, 10.0, 0.0, 1.0], heat=10), _ml_legs([0.0, 5.0, 0.0], [1.0, 10.0, 1.0], heat=10))
R.check(
    "T6, an idle step continues the heating leg before it: (dhw, both with heating 5, idle, dhw) is not "
    "merged; null control, without the idle step it is",
    _ml_t6 == (["dhw:15", "dhw:10 space:5", "idle:15", "dhw:15"], ["dhw:15", "dhw:15", "dhw:15"]),
    str(_ml_t6),
)
# T6b: R2's two sides, each alone. (a) a DHW-first both step at the plan's end, heating 9 < N = 10,
# nothing to its right; null, a hot-water step after it. (b) a space-first rule: an idle step, then a
# both step with heating 9 first; null, a hot-water step in place of the idle one.
_ml_space_first = _ds_legs.LegRule("space", None, 10.0, 0.0, _ds_legs.IDLE)


def _ml_space_first_legs(space_kw, dhw_kw):
    return [" ".join(f"{d}:{m:g}" for d, m in step)
            for step in _ds_legs.plan_legs(space_kw, dhw_kw, rule=_ml_space_first)]


_ml_space_first_fed = {before: _ds_legs.LegRule("space", None, 10.0, 0.0, before)
                       for before in (_ds_legs.DHW, _ds_legs.SPACE)}
# T6d: R2's sides at the plan's two edges, space first. (a) step 0's heating leg has the pump's leg
# on its left; null, the pump in heating. (b) the plan's last step's heating leg has its own
# hot-water leg on its right; null, N = 9.
_ml_t6d = tuple([" ".join(f"{d}:{m:g}" for d, m in step) for step in _ds_legs.plan_legs(space, dhw, rule=rule)]
                for space, dhw, rule in (
                    ([1.5, 0.0], [1.0, 1.0], _ml_space_first_fed[_ds_legs.DHW]),
                    ([1.5, 0.0], [1.0, 1.0], _ml_space_first_fed[_ds_legs.SPACE]),
                    ([0.0, 1.5], [1.0, 1.0], _ml_space_first),
                    ([0.0, 1.5], [1.0, 1.0], _ds_legs.LegRule("space", None, 9.0, 0.0, _ds_legs.IDLE))))
R.check(
    "T6d, R2 reads the plan's edges: a space-first heating leg in step 0 after the pump's hot-water leg, and one "
    "in the last step before its own hot-water leg, merge at N = 10; null controls, the pump in heating and N = 9 "
    "keep them",
    _ml_t6d == (["dhw:15", "dhw:15"], ["space:9 dhw:6", "dhw:15"], ["dhw:15", "dhw:15"], ["dhw:15", "space:9 dhw:6"]),
    str(_ml_t6d),
)
# T6e: leg_minimum's refusals and bounds, and the rule over a batch equal to it per row.
_ml_t6e_min = [_ds_legs.leg_minimum(v) for v in (None, "abc", float("nan"), -1.0, 7.5, 20.0)]
_ml_t6e_rows = ([1.0, 1.5, 0.0, 0.0], [0.0, 1.5, 1.0, 0.0])
_ml_t6e_dhw = ([0.0, 1.0, 1.0, 1.0], [1.0, 1.0, 0.0, 1.0])
_ml_t6e_rule = _ml_rule(heat=10, dhw=10)
_ml_t6e_batch = _ds_legs.leg_ends(np.array(_ml_t6e_rows), np.array(_ml_t6e_dhw), rule=_ml_t6e_rule)
_ml_t6e_each = [_ds_legs.leg_ends(np.array(s), np.array(d), rule=_ml_t6e_rule) for s, d in zip(_ml_t6e_rows, _ml_t6e_dhw)]
R.check(
    "T6e, a minimum leg that is not a finite number is 0 and one outside 0..LEG_MIN_MAX_MINUTES is clamped; the "
    "rule over a two-row batch equals it per row, and the rows differ, so the batch cannot pass by repeating one",
    _ml_t6e_min == [0.0, 0.0, 0.0, 0.0, 7.5, _ds_legs.LEG_MIN_MAX_MINUTES] and _ds_legs.LEG_MIN_MAX_MINUTES == 15.0
    and all(np.array_equal(_ml_t6e_batch[k][i], _ml_t6e_each[i][k]) for i in range(2) for k in range(3))
    and not np.array_equal(_ml_t6e_each[0][0], _ml_t6e_each[1][0]),
    f"{_ml_t6e_min} {_ml_t6e_batch} {_ml_t6e_each}",
)
_ml_t6b = (_ml_legs([1.5], [1.0], heat=10), _ml_legs([1.5, 0.0], [1.0, 1.0], heat=10),
           _ml_space_first_legs([0.0, 1.5, 0.0], [0.0, 1.0, 1.0]),
           _ml_space_first_legs([0.0, 1.5, 0.0], [1.0, 1.0, 1.0]))
R.check(
    "T6b, R2 merges a heating leg only with hot water on both sides: a 9-min heating leg at the plan's end, "
    "nothing to its right, is kept at N = 10, and so is a space-first 9-min heating leg after an idle step; null "
    "controls, a hot-water step after the first and in place of the idle step before the second merge each",
    _ml_t6b == (["dhw:6 space:9"], ["dhw:15", "dhw:15"], ["idle:15", "space:9 dhw:6", "dhw:15"],
                ["dhw:15", "dhw:15", "dhw:15"]),
    str(_ml_t6b),
)
# T6c: an idle step stops the compressor, so a hot-water leg after it is entered from a stop
# (#3805, Bankaifan; R11-OUTSIDE-DHW-SHORT-CHARGE). The pump in hot water or heating, two idle
# steps, then a DHW-first both step with a 6-min hot-water leg at M = 10: lengthened either way,
# where before this group the pump's hot-water leg joined it. Null control: hot water in step 1
# continues into step 2's leg, which keeps 6.
_ml_t6c = (_ml_legs([0.0, 0.0, 1.5], [0.0, 0.0, 1.0], dhw=10, before=_ds_legs.DHW),
           _ml_legs([0.0, 0.0, 1.5], [0.0, 0.0, 1.0], dhw=10, before=_ds_legs.SPACE),
           _ml_legs([0.0, 0.0, 1.5], [0.0, 1.0, 1.0], dhw=10, before=_ds_legs.DHW))
R.check(
    "T6c, idle steps between the pump's leg and step 2's 6-min hot-water leg are a stop, so M = 10 lengthens it "
    "whether the pump is in hot water or heating; null control, hot water in step 1 continues into it and it "
    "keeps 6",
    _ml_t6c == (["idle:15", "idle:15", "dhw:10 space:5"], ["idle:15", "idle:15", "dhw:10 space:5"],
                ["idle:15", "dhw:15", "dhw:6 space:9"]),
    str(_ml_t6c),
)


def _ml_short(legs, heat, dhw, before):
    """Legs on the mode timeline under their minimum: hot-water runs under ``dhw``, heating runs under
    ``heat`` between hot-water runs, idle continuing the run before it and ``before`` ahead of the plan.
    A property of the output, not the rule's formula."""
    runs, code = [], {"dhw": "dhw", "space": "space", "idle": None}
    for step in legs:
        for duty, minutes in step:
            mode = code[duty] or (runs[-1][0] if runs else before)
            if runs and runs[-1][0] == mode:
                runs[-1][1] += minutes
            else:
                runs.append([mode, minutes])
    if runs and before is not None and runs[0][0] == before:
        runs[0][1] = float("inf")  # joined to the leg the pump is in, of unknown length
    out = [r for r in runs if r[0] == "dhw" and r[1] < dhw - 1e-9]
    return out + [r for i, r in enumerate(runs[1:-1], 1)
                  if r[0] == "space" and r[1] < heat - 1e-9 and runs[i - 1][0] == runs[i + 1][0] == "dhw"]


_ml_rng = np.random.default_rng(3859)
_ml_t7 = {"fixed": 0, "off": 0, "plans": 0}
for _ml_i in range(400):
    _ml_n = 12
    _ml_sp = np.where(_ml_rng.random(_ml_n) < 0.7, _ml_rng.uniform(0.5, 4.0, _ml_n), 0.0)
    _ml_dh = np.where(_ml_rng.random(_ml_n) < 0.5, _ml_rng.uniform(0.5, 4.0, _ml_n), 0.0)
    _ml_m, _ml_nn = (float(_ml_rng.choice([5, 10, 12, 15])) for _ in range(2))
    _ml_b = int(_ml_rng.choice([_ds_legs.IDLE, _ds_legs.SPACE, _ds_legs.DHW]))
    _ml_bn = {_ds_legs.IDLE: None, _ds_legs.SPACE: "space", _ds_legs.DHW: "dhw"}[_ml_b]
    _ml_t7["plans"] += 1
    _ml_t7["fixed"] += bool(_ml_short(_ds_legs.plan_legs(_ml_sp, _ml_dh, rule=_ml_rule(_ml_nn, _ml_m, _ml_b)),
                                      _ml_nn, _ml_m, _ml_bn))
    _ml_t7["off"] += bool(_ml_short(_ds_legs.plan_legs(_ml_sp, _ml_dh, rule=_ml_rule(0.0, 0.0, _ml_b)),
                                    _ml_nn, _ml_m, _ml_bn))
R.check(
    "T7, 400 seeded random 12-step plans with M and N drawn from {5, 10, 12, 15}: no plan has a leg under its "
    "minimum; null control, the same plans under the rule with both minimums at 0 have such legs, so the "
    "generator reaches the case",
    _ml_t7["fixed"] == 0 and _ml_t7["off"] > 0 and _ml_t7["plans"] == 400,
    str(_ml_t7),
)
# T7b: the default rule is free. Both minimums 0 serve today's legs without running
# the fixed point, the cost the solve's batch path pays per candidate. A minimum
# stops at its first pass that changes nothing: one change and one confirming pass.
_ml_t7b_runs, _ml_t7b_real = [], _ds_legs._mode_runs


def _ml_t7b_count(*args, **kwargs):
    _ml_t7b_runs.append(1)
    return _ml_t7b_real(*args, **kwargs)


_ml_t7b = {}
_ds_legs._mode_runs = _ml_t7b_count
try:
    for _ml_t7b_name, _ml_t7b_rule in (("off", {}), ("heat 10", {"heat": 10.0}), ("dhw 10", {"dhw": 10.0})):
        _ml_t7b_runs.clear()
        _ml_legs([1.0, 1.0, 0.0], [0.0, 1.0, 1.0], **_ml_t7b_rule)
        _ml_t7b[_ml_t7b_name] = len(_ml_t7b_runs)
finally:
    _ds_legs._mode_runs = _ml_t7b_real
R.check(
    "T7b, a rule with both minimums 0 serves its plan without one run computation, and a heating or a "
    "hot-water minimum of 10 stops after the pass that changes nothing (2 runs, not the cap's 7); null "
    "control, each minimum runs the fixed point",
    _ml_t7b == {"off": 0, "heat 10": 2, "dhw 10": 2},
    str(_ml_t7b),
)
# T8: availability. R1 at M = 10 on a 6-min hot-water share moves 4 heating minutes;
# R2 removes a step's heating; an untouched plan prices nothing.
_ml_t8_r1 = _ds_legs.availability(np.array([1.0, 1.5, 1.0]), np.array([0.0, 1.0, 0.0]), 0.0, rule=_ml_rule(dhw=10))
_ml_t8_r2 = _ds_legs.availability(np.array([0.0, 7.0, 0.0]), np.array([1.0, 8.0, 1.0]), 0.0, rule=_ml_rule(heat=10))
_ml_t8_clamped = _ds_legs.delivered_space(np.array([0.0, 7.0, 0.0]), np.array([1.0, 8.0, 1.0]), _ml_t8_r2, 1.0)
_ml_t8_dc = _ds_legs.space_headroom(15.0, np.array([1.0, 8.0, 1.0]), _ml_t8_r2, None)
_ml_t8_null = [_ds_legs.availability(np.array([1.0, 1.5, 1.0]), np.array([0.0, 1.0, 0.0]), 0.0, rule=r)
               for r in (_ml_rule(), _ml_rule(heat=10, dhw=6))]
R.check(
    "T8, the plan prices what is served: an R1 step's heating availability is 1 - (M - x)/15 (x = 6, M = 10), "
    "an R2 step delivers no space heat on a clamped install and leaves no space headroom on a duty-cycle one; "
    "null control, a rule that moves nothing gives None, today's arrays",
    np.allclose(_ml_t8_r1, [1.0, 1.0 - 4.0 / 15.0, 1.0]) and _ml_t8_clamped[1] == 0.0 and _ml_t8_dc[1] == 0.0
    and _ml_t8_null == [None, None],
    f"{_ml_t8_r1} {_ml_t8_r2} {_ml_t8_clamped} {_ml_t8_dc} {_ml_t8_null}",
)
# #4655: a heating draw booked beside hot water that no leg serves. Per case: space, hot water (kW), floor, rule.
def _un_rule(**kw):
    """The leg rule of an install whose duty the arbiter commands."""
    return _ml_rule(**kw)._replace(served=True)


_un_cases = {
    "a 3-min heating share": ([1.0, 0.0], [4.0, 0.0], None, _un_rule()),
    "a draw under the plan's floor": ([0.9, 0.0], [1.5, 0.0], 1.0, _un_rule()),
    "a 7.5-min leg a 10-min minimum takes": ([0.0, 2.0, 0.0], [1.0, 2.0, 1.0], None, _un_rule(heat=10)),
    "null: an even split": ([2.0, 0.0], [2.0, 0.0], None, _un_rule()),
    "null: the same draw with no floor": ([0.9, 0.0], [1.5, 0.0], None, _un_rule()),
    "null: the 3-min share where the pump orders its own duties": ([1.0, 0.0], [4.0, 0.0], None, _ml_rule()),
    "null: a hot-water share too short": ([4.0, 0.0], [1.0, 0.0], None, _un_rule()),
    "null: merged by the off time, served a step later": (
        [0.6, 1.0], [0.9, 0.0], None, _ds_legs.LegRule("dhw", 2.5, served=True)),
}
_un_read = {name: np.flatnonzero(_ds_legs.unserved_heating(*case)).tolist() for name, case in _un_cases.items()}
R.check(
    "#4655: a both step whose heating leg is under 5 min, under the plan's floor or taken by a minimum leg "
    "is named unserved; null controls, a split step, a pump that orders its own "
    "duties, a dropped hot-water share and a merged leg are not",
    list(_un_read.values()) == [[0], [0], [1], [], [], [], [], []],
    str(_un_read),
)
# Clearing step 2's 1.7-min share ends the merge that kept step 1's heating for step 2. Step 1 then splits, and its
# 6-min heating leg stands between two hot-water legs under the 10-min minimum: it is unserved in its turn.
_un_chain = (np.array([0.0, 0.6, 0.6, 0.0, 2.0]), np.array([1.0, 0.9, 4.8, 1.0, 0.0]), None,
             _ds_legs.LegRule("dhw", 2.5, heat_min=10.0, served=True))
_un_whole = (np.array([0.0, 2.0]), np.array([2.0, 2.0]), None, _un_rule())
R.check(
    "#4655: clearing goes on until no draw is unserved, and leaves the served draw; null control, a plan whose "
    "every draw is served is returned as the same array",
    _ds_legs.served_heating(*_un_chain).tolist() == [0.0, 0.0, 0.0, 0.0, 2.0]
    and np.flatnonzero(_ds_legs.unserved_heating(*_un_chain)).tolist() == [2]
    and _ds_legs.served_heating(*_un_whole) is _un_whole[0],
    str(_ds_legs.served_heating(*_un_chain)),
)


def _un_kwh(opt, space, dhw):
    """The heating kWh of a plan that no leg serves, under the solve's own floor and rule."""
    lost = _ds_legs.unserved_heating(space, dhw, _dsp_om._duty_floor(opt), _dsp_om._leg_rule(opt))
    return round(float(np.asarray(space)[lost].sum()) * 0.25, 4)


_un_stage = []


class _UnOpt(_DspOpt):
    """The production optimizer, noting what each space solve returns unserved, before the published pair."""

    def _solve_space(self, dhw_plan, *args, **kwargs):
        out = super()._solve_space(dhw_plan, *args, **kwargs)
        if (args[7] if len(args) > 7 else kwargs.get("arm", _dsp_om._BOTH)) != _dsp_om._OFF:
            _un_stage.append(_un_kwh(self, out[0], dhw_plan))
        return out


def _un_solve(climate, curve, zones, **cfg):
    """One production solve of the summer or winter day; the plan's unserved kWh, heating kWh and status."""
    start = datetime(2026, 1, 15, 0, 0)
    c = {**_un_house(), "heat_pump_switch_entity": "switch.hp", "space_setpoint_entity": "number.sp",
         "space_setpoint_unit": "flow", "pump_duty_mode": "control", **cfg}
    params = _DspTP.from_config(c)
    params.dhw_enabled, params.two_zone_enabled = True, zones == 2
    opt = _UnOpt(_DspTM(params), replace(_DspCfg.from_mapping(c), horizon_hours=24, time_step_minutes=15))
    n = opt.config.n_steps
    out, wind, rain, sun = (np.asarray(a[:n], dtype=float) for a in _un_weather(climate, start))
    res = opt.optimize(inputs=solve_inputs(
        initial_state=_UnState(
            room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0]),
            upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
            dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0),
        prices=np.asarray(_un_prices(curve, start)[:n], dtype=float), outdoor_temps=out, wind_speeds=wind,
        precipitation=rain, solar_radiation=sun, start_time=start))
    space, dhw = np.asarray(res.power_schedule), np.asarray(res.dhw_power_schedule)
    return _un_kwh(opt, space, dhw), round(float(space.sum()) * 0.25, 2), res.status


_un_legs = {"mode_leg_heat_min_minutes": 10.0, "mode_leg_dhw_min_minutes": 10.0}
_un_plans = {
    (climate, mod, zones, bool(legs)): _un_solve(
        climate, f"{climate.split('_')[0]}_typical", zones, compressor_modulation=mod, **legs)
    for climate, mod, zones, legs in (
        ("summer_cool", "on_off", 1, {}), ("summer_cool", "modulating", 1, {}),
        ("winter_cold", "on_off", 1, {}), ("winter_cold", "modulating", 1, {}),
        ("summer_cool", "on_off", 1, _un_legs), ("winter_cold", "modulating", 1, _un_legs),
        ("summer_cool", "on_off", 2, {}))
}
R.check(
    "#4655: no whole solve books a heating draw its legs do not serve, over two climates, a clamped and a "
    "modulating pump, one and two zones, and minimum legs on or off; each solve is optimal, winter still heats",
    all(lost == 0.0 and status == "optimal" and (heat > 0 or key[0] == "summer_cool")
        for key, (lost, heat, status) in _un_plans.items()),
    str(_un_plans),
)
R.check(
    "#4655: each space solve already returns a plan whose heating is served, so its score is the shipped plan's",
    len(_un_stage) >= len(_un_plans) and not any(_un_stage),
    str(_un_stage),
)
# The published pair holds the rule for a hot-water plan rebuilt beside a kept space plan.
_un_opt = _dsp_opt()
_un_opt.config.serves_duty_legs = True
_un_pair = _dsp_om._walk_inputs(_un_opt, np.array([1.0, 2.0, 2.0]), np.array([4.0, 2.0, 0.0]), 5.5)
R.check(
    "#4655: the published pair drops a 3-min heating share and its received heat; null control, the split step "
    "and the heating step keep theirs",
    _un_pair[0].tolist() == [0.0, 2.0, 2.0] and _un_pair[2].tolist() == [0.0, 2.0, 2.0],
    str(_un_pair),
)
# T9: the arbiter serves, minute by minute, the legs the planner's leg_ends reads.
_ml_t9_plans = {
    "R2 sandwich": _ds_plan((0, 7.0, 8.0), (900, 0.0, 1.0)),
    "R1 lengthened": _ds_plan((0, 1.5, 1.0), (900, 1.0, 0.0)),
    "joined to the pump's hot-water leg": _ds_plan((0, 1.0, 1.0), (900, 1.0, 0.0)),
}


def _ml_t9(plan, before):
    c = _DsArb(_ML_ON)
    rec = _ds_mod.record_for(c)
    rec.loaded, rec.solve_before = True, before
    served = _ds_split(None, plan, c=c)
    rule = _ml_rule(10, 10, before)
    first, last, _two = _ds_legs.leg_ends(plan.power_schedule, plan.dhw_power_schedule, rule=rule)
    legs = _ds_legs.plan_legs(plan.power_schedule, plan.dhw_power_schedule, rule=rule)[0]
    timeline = "".join((legs[0][0] if m < legs[0][1] else legs[-1][0])[0] for m in range(15))
    return served, timeline, (_DS_LEG[served[0]], _DS_LEG[served[-1]]) == (int(first[0]), int(last[0]))


_ml_t9_runs = {name: _ml_t9(plan, before) for (name, plan), before in zip(
    _ml_t9_plans.items(), (_ds_legs.DHW, _ds_legs.SPACE, _ds_legs.DHW))}
R.check(
    "T9, arbiter and planner read one rule: the duty served each minute of a both step equals plan_legs' "
    "timeline and leg_ends' first and last leg, for a merged step, a lengthened one, and a 7.5-min hot-water "
    "leg joined to the hot-water leg the pump is in, which is today's split",
    all(served == timeline and ends for served, timeline, ends in _ml_t9_runs.values())
    and [served for served, _t, _e in _ml_t9_runs.values()] == ["d" * 15, "d" * 10 + "s" * 5, "d" * 8 + "s" * 7],
    str(_ml_t9_runs),
)


def _ml_hook(what):
    def hook(c, s):
        if s != 60:
            return
        at = _DS_T0 + timedelta(seconds=s)
        if what == "block":
            boost_mod.held_for(c).set(boost_mod.CHANNEL_DHW, True, at, block=True)
        elif what == "disinfection":
            c.disinfecting = True
        elif what == "comfort":
            c.mode = "comfort"
        elif what == "boost":
            boost_mod.held_for(c).set(boost_mod.CHANNEL_SPACE, True, at)
    return hook


_ml_t10 = {what: _ml_writes({0: _ml_dhw2, 60: _ml_space2}, hook=_ml_hook(what), until_s=300)
           for what in ("none", "boost", "block", "disinfection", "comfort")}
R.check(
    "T10, a boost, a hot-water block, a disinfection hold and a mode the plan does not command are never held: "
    "each writes its own mode at 00:01 over a 1-min hot-water leg; null control, without one the leg is held "
    "past 00:05",
    _ml_t10 == {"none": [(0, _ML_D)], "boost": [(0, _ML_D), (60, _ML_H)], "block": [(0, _ML_D), (60, _ML_H)],
                "disinfection": [(0, _ML_D), (60, _ML_HD)], "comfort": [(0, _ML_D), (60, _ML_HD)]},
    str(_ml_t10),
)
# T11: the options. Absent is 10; out of range or not a number is 10; 0 and 15 are kept.
_ml_cfg = {repr(v): (_DsConfig.from_mapping({"mode_leg_heat_min_minutes": v}).mode_leg_heat_min_minutes,
                     _DsConfig.from_mapping({"mode_leg_dhw_min_minutes": v}).mode_leg_dhw_min_minutes)
           for v in (0, 15, 15.5, -1, "x", None, float("nan"))}
from heatpump_optimizer import config_flow as _ml_cf, const as _ml_const  # noqa: E402
from heatpump_optimizer import optimizer as _ml_om  # noqa: E402

_ml_rows = {f.key: (f.step, f.default, f.widget.config["min"], f.widget.config["max"]) for f in _ml_cf._OPTION_FIELDS
            if f.key in (_ml_const.CONF_MODE_LEG_HEAT_MIN_MINUTES, _ml_const.CONF_MODE_LEG_DHW_MIN_MINUTES)}
_ml_texts = {name: json.loads((_ds_pkg / name).read_text())["options"]["step"]["entities_pump"]
             for name in ("strings.json", "translations/en.json", "translations/sv.json", "translations/de.json")}
_ml_c13 = _DsArb({"mode_leg_heat_min_minutes": 13, "mode_leg_dhw_min_minutes": 12})
_ml_fields = _ds_mod.planner_fields(_ml_c13, _DsConfig.from_mapping(_ml_c13._config))
_ml_solve = _ml_om._leg_rule(SimpleNamespace(config=_ml_om.OptimizationConfig(**_ml_fields)))
_ml_arb = _ds_mod.leg_rule(_ds_mod.record_for(_ml_c13), _DsConfig.from_mapping(_ml_c13._config))
R.check(
    "T11, the options: absent reads 10 (DEFAULT_MODE_LEG_MIN_MINUTES); 0 and 15 are kept, and 15.5, -1, text, "
    "None and NaN read the default; both rows sit on the entities_pump page with default 10 and bounds "
    "0..LEG_MIN_MAX_MINUTES, labelled and described in strings.json and the three translations; N = 13 and "
    "M = 12 reach both the solve's rule and the arbiter's",
    _DsConfig.from_mapping({}).mode_leg_heat_min_minutes == _DsConfig.from_mapping({}).mode_leg_dhw_min_minutes
    == _ml_const.DEFAULT_MODE_LEG_MIN_MINUTES == 10.0
    and _ml_cfg == {"0": (0.0, 0.0), "15": (15.0, 15.0), "15.5": (10.0, 10.0), "-1": (10.0, 10.0),
                    "'x'": (10.0, 10.0), "None": (10.0, 10.0), "nan": (10.0, 10.0)}
    and set(_ml_rows.values()) == {("entities_pump", 10.0, 0, _ds_legs.LEG_MIN_MAX_MINUTES)} and len(_ml_rows) == 2
    and _ds_legs.LEG_MIN_MAX_MINUTES == 15
    and all(key in text[part] for text in _ml_texts.values() for part in ("data", "data_description")
            for key in _ml_rows)
    and (_ml_solve.heat_min, _ml_solve.dhw_min) == (_ml_arb.heat_min, _ml_arb.dhw_min) == (13.0, 12.0),
    f"{_ml_cfg} {_ml_rows} {_ml_solve} {_ml_arb}",
)
# The left neighbour: the leg the pump is in as a solve starts is step 0's left in both rules.
_ml_bc = _DsArb(_ML_ON)
_ml_brec = _ds_mod.record_for(_ml_bc)
_ml_brec.leg = (_ML_D, _DS_T0, _ML_H)
_ml_before = (_ds_mod.planner_fields(_ml_bc, _DsConfig.from_mapping(_ml_bc._config))["duty_leg_before"],
              _ml_brec.solve_before,
              _ml_legs([1.5, 1.0], [1.0, 0.0], dhw=10, before=_ds_legs.DHW)[0],
              _ml_legs([1.5, 1.0], [1.0, 0.0], dhw=10, before=_ds_legs.SPACE)[0])
R.check(
    "the leg the pump is in reaches the solve as step 0's left neighbour and the arbiter reads it back: a pump in "
    "hot water joins step 0's 6-min hot-water leg to it (unchanged); null control, a pump in heating lengthens it",
    _ml_before == (_ds_legs.DHW, _ds_legs.DHW, "dhw:6 space:9", "dhw:10 space:5"),
    str(_ml_before),
)
# The solve's own rule carries it (#3869 review, block 2): optimizer._leg_rule's
# legs, priced from OptimizationConfig.duty_leg_before, are the arbiter's. A rule
# that dropped the neighbour would price a lengthened hot-water leg the arbiter,
# which reads rec.solve_before, never serves.
_ml_solve_legs = {
    before: " ".join(f"{d}:{m:g}" for d, m in _ds_legs.plan_legs(
        [1.5, 1.0], [1.0, 0.0], rule=_ml_om._leg_rule(SimpleNamespace(config=_ml_om.OptimizationConfig(
            mode_leg_heat_min_minutes=0.0, mode_leg_dhw_min_minutes=10.0, duty_leg_before=before))))[0])
    for before in (_ds_legs.DHW, _ds_legs.SPACE)
}
R.check(
    "the solve's leg rule (optimizer._leg_rule) joins step 0's 6-min hot-water leg to a pump in hot water; "
    "null control, a pump in heating lengthens it to 10",
    _ml_solve_legs == {_ds_legs.DHW: "dhw:6 space:9", _ds_legs.SPACE: "dhw:10 space:5"},
    str(_ml_solve_legs),
)


# --- R11-OUTSIDE-DHW-SHORT-CHARGE: a hot-water leg entered from a stop -------
# Outside report on #3805 by Bankaifan: a 10-min hot-water release from a
# stopped compressor left the tank flat, and R1 read the release as part of a
# run an idle step continued. Design: design/R11-OUTSIDE-DHW-SHORT-CHARGE
# 4e70edba68. R1 cuts a hot-water run at its entry from a stop (after an idle
# step, or step 0 of a stopped plan) and, since carry 0af54cf3 (design note d6),
# at its exit into an idle step; R2 reads today's run. Every number is invented.
def _sc_leg(space_kw, dhw_kw, step, first="dhw", before=_ds_legs.IDLE, stopped=False):
    rule = _ds_legs.LegRule(first, None, 0.0, 10.0, before, stopped)
    return " ".join(f"{d}:{m:g}" for d, m in _ds_legs.plan_legs(space_kw, dhw_kw, 0.5, rule)[step])


_sc_cases = {
    "after an idle step": _sc_leg([0, 0, 0, 1], [0, 1.5, 0, 0.5], 3),
    "control, no hot water before": _sc_leg([0, 0, 0, 1], [0, 0, 0, 0.5], 3),
    "null, a continuing charge": _sc_leg([0, 0, 0, 1], [0, 1.5, 1.5, 0.5], 3),
}
R.check(
    "#3805 (Bankaifan): a split step's hot-water leg entered from an idle step is served dhw_min (10), not the "
    "5 min an idle step's mode time made of it; null control, a leg continuing a charge keeps 5; control, no "
    "earlier hot water lengthens it either way",
    _sc_cases == {"after an idle step": "dhw:10 space:5", "control, no hot water before": "dhw:10 space:5",
                  "null, a continuing charge": "dhw:5 space:10"},
    str(_sc_cases),
)
# Carry 0af54cf3 (design note d6): a hot-water share entered from running heating and
# followed by an idle step is a charge the stop ends. Bankaifan's recording (#3529,
# comment 7556716141, 2026-12-05 to 07) holds four charges entered from running
# heating; the supply passed the tank 1.5, 7 and 14.5 min after the entry, and the fourth,
# 3 min long, never passed it (dev/audit/harnesses/dhw_short_charge.py series). So R1
# cuts the run at its exit into an idle step too.
_sc_exit = {
    "space first, idle after": _sc_leg([0, 1, 0, 0], [0, 0.5, 0, 0], 1, first="space"),
    "space first, idle then hot water": _sc_leg([0, 1, 0, 0], [0, 0.5, 0, 1], 1, first="space"),
    "step 0 from running heating, idle after": _sc_leg([1, 0, 0, 0], [0.5, 0, 0, 0], 0, first="space",
                                                       before=_ds_legs.SPACE),
    "control, heating after": _sc_leg([0, 1, 1, 0], [0, 0.5, 0, 0], 1, first="space"),
    "control, the plan's end": _sc_leg([0, 0, 0, 1], [0, 0, 0, 0.5], 3, first="space"),
    "null, a continuing charge": _sc_leg([0, 1, 0, 0], [0, 0.5, 1, 0], 1, first="space"),
    "unchanged, hot water first": _sc_leg([1, 1, 0, 0], [0, 0.5, 0, 0], 1),
}
R.check(
    "carry 0af54cf3 (Bankaifan's recording): a hot-water share after heating in its own step, an idle step "
    "right of it, is served dhw_min (10), not the 5 min the idle step's mode time made of it, also with hot "
    "water again after the stop and at step 0 from running heating; controls, heating after it, or the plan's "
    "end with nothing known right of it, lengthen it by the 5 min it lacks either way; null control, a charge continuing into the next step keeps 5; hot water first after heating (its "
    "exit is the step's own heating leg) keeps today's 10 at both",
    _sc_exit == {"space first, idle after": "space:5 dhw:10", "space first, idle then hot water": "space:5 dhw:10",
                 "step 0 from running heating, idle after": "space:5 dhw:10",
                 "control, heating after": "space:5 dhw:10", "control, the plan's end": "space:5 dhw:10",
                 "null, a continuing charge": "space:10 dhw:5",
                 "unchanged, hot water first": "dhw:10 space:5"},
    str(_sc_exit),
)
# R2 reads the whole heating run, not one cut at its entry: a space-first leg after an idle step
# continues the heating run before it (15 + 15 + 9 min), so N = 10 keeps it between hot water.
_sc_r2 = " | ".join(" ".join(f"{d}:{m:g}" for d, m in step) for step in _ds_legs.plan_legs(
    [0, 1, 0, 1.5], [1, 0, 0, 1], 0.5, _ds_legs.LegRule("space", None, 10.0, 0.0, _ds_legs.IDLE, True)))
R.check(
    "#3805 (Bankaifan): R2 still reads a heating run an idle step continues: a 9-min space-first leg after "
    "heating and an idle step, hot water on both sides, is kept at N = 10",
    _sc_r2 == "dhw:15 | space:15 | idle:15 | space:9 dhw:6",
    _sc_r2,
)
_sc_step0 = {stopped: _sc_leg([1, 0, 0, 0], [0.5, 0, 0, 0], 0, before=_ds_legs.DHW, stopped=stopped)
             for stopped in (True, False)}
R.check(
    "#3805 (Bankaifan): step 0's hot-water leg of a plan starting stopped in hot water is lengthened to 10; "
    "null control, a running hot-water leg joins it and keeps 5",
    _sc_step0 == {True: "dhw:10 space:5", False: "dhw:5 space:10"},
    str(_sc_step0),
)


def _sc_parity(settled, pending=None):
    """The solve's rule and the arbiter's from one planner_fields call, and the duty served at 00:06."""
    c = _DsArb(_ML_ON)
    rec = _ds_mod.record_for(c)
    rec.leg = (_ML_D, _DS_T0 - timedelta(hours=1), _ML_H)
    rec.signal.tracker.settled = settled
    rec.signal.tracker.pending = None if pending is None else (pending, _DS_T0)
    cfg = _DsConfig.from_mapping(c._config)
    solve = _ml_om._leg_rule(SimpleNamespace(config=_ml_om.OptimizationConfig(**_ds_mod.planner_fields(c, cfg))))
    arbiter = _ds_mod.leg_rule(rec, cfg)
    plan = _ds_plan((0, 1.0, 0.5), (900, 0.0, 0.0), (1800, 0.0, 0.0))
    served = _ds_mod.served_leg(rec, plan, 0, "both", _DS_T0 + timedelta(minutes=6), cfg, 15.0)
    planned = _ds_legs.plan_legs(plan.power_schedule, plan.dhw_power_schedule, rule=solve)[0][0]
    return solve == arbiter, solve.stopped, served, planned


_sc_par = {"stopped": _sc_parity(False), "running": _sc_parity(True), "unknown": _sc_parity(None),
           "stop pending": _sc_parity(True, pending=False)}
R.check(
    "#3805 (Bankaifan): a pump in hot water whose compressor reads settled stopped as the solve starts prices and "
    "serves one rule (optimizer._leg_rule == duty_switch.leg_rule, both from one planner_fields write), so the "
    "arbiter serves step 0's lengthened 10-min hot-water leg at 00:06; null control, a running, unknown or "
    "pending class reads not stopped and serves heating at 00:06 after today's 5-min leg",
    _sc_par == {"stopped": (True, True, "dhw", ("dhw", 10.0)), "running": (True, False, "space", ("dhw", 5.0)),
                "unknown": (True, False, "space", ("dhw", 5.0)), "stop pending": (True, False, "space", ("dhw", 5.0))},
    str(_sc_par),
)
# The leg record: heard from every landed mode write, before the store is loaded.
_ml_rc = _ds_mod._Record(None, None)
_ds_mod.note_mode_write(_ml_rc, _DS_T0, None, _ML_H, _ds_mod.SwitchContext())
_ds_mod.note_mode_write(_ml_rc, _DS_T0 + timedelta(minutes=1), _ML_H, _ML_H, _ds_mod.SwitchContext())
_ml_leg1 = _ml_rc.leg
_ds_mod.note_mode_write(_ml_rc, _DS_T0 + timedelta(minutes=2), _ML_H, _ML_D, _ds_mod.SwitchContext())
R.check(
    "the leg record starts at a mode change and not at a re-send, names the mode before it, and is kept by a "
    "record whose store is not read (a restart's empty record holds nothing)",
    _ml_leg1 == (_ML_H, _DS_T0, None) and _ml_rc.leg == (_ML_D, _DS_T0 + timedelta(minutes=2), _ML_H)
    and not _ml_rc.loaded,
    f"{_ml_leg1} {_ml_rc.leg}",
)
# A leg whose stamp is ahead of now has an unknowable age and holds nothing.
_ml_fut = _ds_mod._Record(None, None, leg=(_ML_D, _DS_T0 + timedelta(minutes=5), _ML_H))
_ml_fut_duty = _ds_mod._kept_leg(_ml_fut, "space", _DS_T0, _ml_rule(10, 10),
                                 _ds_legs.plan_legs([1.0, 1.0], [0.0, 0.0]), _DS_T0)
_ml_now_duty = _ds_mod._kept_leg(_ds_mod._Record(None, None, leg=(_ML_D, _DS_T0, _ML_H)), "space",
                                 _DS_T0 + timedelta(minutes=5), _ml_rule(10, 10),
                                 _ds_legs.plan_legs([1.0, 1.0], [0.0, 0.0]), _DS_T0)
R.check(
    "a hot-water leg stamped ahead of the reading clock is not held (its age is unknowable, never 0); null "
    "control, the same leg 5 min old is held",
    _ml_fut_duty == "space" and _ml_now_duty == "dhw",
    f"{_ml_fut_duty} {_ml_now_duty}",
)
# The minimum legs keep only a single duty: idle and an unknown duty pass a young
# hot-water leg through (#3869 review, round 4: each bound below was unpinned).
_ml_young = _ds_mod._Record(None, None, leg=(_ML_D, _DS_T0, _ML_H))
_ml_space_plan = _ds_legs.plan_legs([1.0, 1.0], [0.0, 0.0])
_ml_pass = [_ds_mod._kept_leg(_ml_young, wanted, _DS_T0 + timedelta(minutes=2), _ml_rule(10, 10), _ml_space_plan,
                              _DS_T0) for wanted in ("idle", None, "space")]
R.check(
    "a 2-min hot-water leg under a 10-min minimum passes idle and an unknown duty through unchanged; "
    "null control, it holds against heating",
    _ml_pass == ["idle", None, "dhw"],
    str(_ml_pass),
)
# The hot-water minimum's two ends: a leg entered this instant is held, and one
# exactly the minimum old is not.
_ml_ends = [_ds_mod._kept_leg(_ml_young, "space", _DS_T0 + timedelta(minutes=m), _ml_rule(0, 10), _ml_space_plan,
                              _DS_T0) for m in (0, 10)]
R.check(
    "a hot-water leg is held from the instant it starts (age 0) and released when exactly its 10-min minimum old",
    _ml_ends == ["dhw", "space"],
    str(_ml_ends),
)
# Entering heating needs the plan to keep it at least the heating minimum: a
# space-first step of 10 min heating keeps exactly 10 and is entered; one of 9 is not.
_ml_old = _ds_mod._Record(None, None, leg=(_ML_D, _DS_T0 - timedelta(minutes=30), _ML_H))
_ml_enter = [_ds_mod._kept_leg(_ml_old, "space", _DS_T0, _ml_rule(10, 10),
                               _ds_legs.plan_legs([space], [1.0], rule=_ds_legs.LegRule("space", None)), _DS_T0)
             for space in (2.0, 1.5)]
R.check(
    "a heating leg the plan keeps exactly the 10-min heating minimum is entered; null control, one kept 9 min is "
    "not, and the 30-min-old hot-water leg stays",
    _ml_enter == ["space", "dhw"],
    str(_ml_enter),
)
# A heating minimum of 0 keeps nothing: heating is entered even where the plan's
# step holds hot water, at the step's start and 5 min into it.
_ml_zero = [_ds_mod._kept_leg(_ml_old, "space", _DS_T0 + timedelta(minutes=m), _ml_rule(0, 10),
                              _ds_legs.plan_legs([0.0], [1.0]), _DS_T0) for m in (0, 5)]
R.check(
    "with a heating minimum of 0, heating is entered from an old hot-water leg though the plan's step holds hot "
    "water, at the step's start and 5 min into it",
    _ml_zero == ["space", "space"],
    str(_ml_zero),
)
# #4401 (D16-k1-2): an isolated both step has space 2.5 and hot water 2.0 kW, a 6.67-min hot-water share. Under
# 10/10 minimum legs R1 lengthens it to hot water 10, heating 5. That is exactly SPLIT_MIN_MINUTES, not under it,
# so the step splits at every index of a 96-step horizon. Run minutes are differences of a cumulative sum. Before
# the fix the comparison read float noise, and 44 of the 96 indices served whole hot water. Null control: with the
# hot-water minimum at 12 the heating leg is 3, and every index serves whole hot water.
_ml_iso = []
for _ml_m in (10, 12):
    _ml_kinds = set()
    for _ml_i in range(96):
        _ml_sp, _ml_dh = [0.0] * 96, [0.0] * 96
        _ml_sp[_ml_i], _ml_dh[_ml_i] = 2.5, 2.0
        _ml_kinds.add(tuple(d for d, _ in _ds_legs.plan_legs(_ml_sp, _ml_dh, rule=_ml_rule(10, _ml_m))[_ml_i]))
    _ml_iso.append(_ml_kinds)
R.check(
    "#4401: an isolated both step lengthened to hot water 10, heating 5 (exactly SPLIT_MIN_MINUTES) splits at "
    "every one of 96 indices, never decided by the index's float noise; null control, a 12-min hot-water minimum "
    "(heating 3) serves whole hot water at every index",
    _ml_iso == [{("dhw", "space")}, {("dhw",)}],
    str(_ml_iso),
)
# #4401: the other leg-minute comparisons against SPLIT_MIN_MINUTES read the same tolerance. Space 1.6 and hot
# water 0.8 give a 5-min share that computes 4.999999999999999; it still splits. Space 0.35 and hot water 0.7
# leave heating 4.999999999999998; it still splits. A second share of 7.5 is not merged against SPLIT_MIN_MINUTES
# plus a 2.5-min off time (space = hot water 0.7, the next step heating). Null controls: a 4-min share goes to
# heating, a 4-min heating remainder to hot water, and a 6-min second share is merged onto the first leg. For
# ``under`` itself, half the tolerance short is no shortfall, twice it is one, and exactly the tolerance is none.
_ml_tie = (
    [[d for d, _ in st] for st in _ds_legs.plan_legs([1.6, 2.2], [0.8, 0.0])][0],
    [[d for d, _ in st] for st in _ds_legs.plan_legs([0.35000000000000003, 2.2], [0.7000000000000001, 0.0])][0],
    [[d for d, _ in st] for st in _ds_legs.plan_legs([0.7000000000000001, 1.0], [0.7000000000000001, 0.0],
                                                    rule=_ds_legs.LegRule("dhw", 2.5))][0],
    [[d for d, _ in st] for st in _ds_legs.plan_legs([1.1, 2.2], [0.4, 0.0])][0],
    [[d for d, _ in st] for st in _ds_legs.plan_legs([0.4, 2.2], [1.1, 0.0])][0],
    [[d for d, _ in st] for st in _ds_legs.plan_legs([0.6, 1.0], [0.9, 0.0], rule=_ds_legs.LegRule("dhw", 2.5))][0],
    (bool(_ds_legs.short_of(5.0 - 5e-7, 5.0)), bool(_ds_legs.short_of(5.0 - 2e-6, 5.0)),
     bool(_ds_legs.short_of(4.0 - _ds_legs.LEG_TOLERANCE_MINUTES, 4.0))),
)
R.check(
    "#4401: a 5-min share computing 4.999999999999999, a 5-min heating remainder computing 4.999999999999998 and "
    "a 7.5-min second share computing 7.499999999999999 all split; null controls, a 4-min share, a 4-min "
    "remainder and a 6-min second share collapse; under() reads half the tolerance as no shortfall, twice it as one",
    _ml_tie == (["dhw", "space"], ["dhw", "space"], ["dhw", "space"], ["space"], ["dhw"], ["dhw"],
                (False, True, False)),
    str(_ml_tie),
)
# #4401, #5079: _planned_minutes' run bounds. Plan (space first): step 0 space 10 then hot water 5, step 1 hot
# water, step 2 heating, step 3 hot water, step 4 heating. The run covering now is read whole, however late the pass.
_ml_kr_plan = _ds_legs.plan_legs([2.0, 0.0, 1.0, 0.0, 1.0], [1.0, 1.0, 0.0, 1.0, 0.0],
                                 rule=_ds_legs.LegRule("space", None))
_ml_kr = [_ds_mod._planned_minutes(_ml_kr_plan, _DS_T0, _DS_T0 + timedelta(minutes=m), "dhw") for m in (9, 10, 29, 30, 45.5, 59)]
R.check(
    "#4401, #5079: the planned hot-water run reads its own 20 min from its start to its last minute, 15 min in step 3, "
    "and nothing before it begins or at its end",
    _ml_kr == [0.0, 20.0, 20.0, 0.0, 15.0, 15.0],
    f"{_ml_kr} {_ml_kr_plan}",
)
# #4401 (D16-k2-9): a both step follows a heating step, its hot-water leg stretched by R1 to the 10-min minimum.
# A pass enters it from the heating leg at every index 1..95 of a 96-step plan, 5 s into the step and 2 min into it.
# The comparison holds within LEG_TOLERANCE_MINUTES; the stretched leg reads 9.999999999999996 min at some indices.
# Null control: a plan whose hot-water leg is 6.67 min (minimum legs off in the plan) is entered at none.
_ml_hb_rec = _ds_mod._Record(None, None, leg=(_ML_H, _DS_T0, None))
_ml_hb = {"5 s in": set(), "2 min in": set(), "short plan": set()}
for _ml_i in range(1, 96):
    _ml_sp, _ml_dh = [0.0] * 96, [0.0] * 96
    _ml_sp[_ml_i - 1], _ml_sp[_ml_i], _ml_dh[_ml_i] = 1.0, 2.5, 2.0
    _ml_ti = _DS_T0 + timedelta(minutes=15 * _ml_i)
    for _ml_k, _ml_pr, _ml_at in (("5 s in", _ml_rule(10, 10), 5), ("2 min in", _ml_rule(10, 10), 120),
                                  ("short plan", _ml_rule(0, 0), 5)):
        _ml_hb[_ml_k].add(_ds_mod._kept_leg(_ml_hb_rec, "dhw", _ml_ti + timedelta(seconds=_ml_at), _ml_rule(10, 10),
                                            _ds_legs.plan_legs(_ml_sp, _ml_dh, rule=_ml_pr)[_ml_i:], _ml_ti))
R.check(
    "#4401: a both step after heating, its hot-water leg stretched to the 10-min minimum, is entered from heating "
    "5 s and 2 min into the step at every index 1..95; null control, a 6.67-min planned leg is entered at no index",
    _ml_hb == {"5 s in": {"dhw"}, "2 min in": {"dhw"}, "short plan": {"space"}},
    str(_ml_hb),
)


def _ml_entered(minimum, late, wanted="dhw"):
    """(minutes past the step's start that ``wanted``, planned for that step alone, is entered, minutes it runs).

    The plan comes ``late`` minutes into the step, the pump in the other duty for an hour; a pass each minute."""
    here, other = (_ML_D, "space") if wanted == "dhw" else (_ML_H, "dhw")
    rec = _ds_mod._Record(None, None, leg=(_ML_H if wanted == "dhw" else _ML_D, _DS_T0 - timedelta(minutes=60), None))
    legs = tuple(((duty, 15.0),) for duty in (wanted, other, other))
    served = []
    for minute in range(late, 45):
        now = _DS_T0 + timedelta(minutes=minute)
        duty = _ds_mod._kept_leg(rec, legs[minute // 15][0][0], now, _ml_rule(minimum, minimum), legs[minute // 15:],
                                 _DS_T0 + timedelta(minutes=minute // 15 * 15))
        mode = here if duty == wanted else _ML_H if wanted == "dhw" else _ML_D
        if mode != rec.leg[0]:
            rec.leg = (mode, now, rec.leg[0])
        served.append(duty)
    return late + served.index(wanted) if wanted in served else None, served.count(wanted)


_ml_late_runs = {(m, late): _ml_entered(m, late) for m in (0, 10, 15) for late in (0, 2, 5, 8, 13)}
R.check(
    "#5079: a hot-water run the plan gives a whole step starts at once however late the plan came, and its minimum "
    "carries it into the next step",
    all(got == (late, max(15 - late, m)) for (m, late), got in _ml_late_runs.items()),
    str({k: v for k, v in _ml_late_runs.items() if v != (k[1], max(15 - k[1], k[0]))}),
)
# Hot water runs, and ``late`` minutes into a step the plan makes it heating, with hot water again after it.
_ml_late_heat = {(m, late): _ml_entered(m, late, "space") for m in (0, 10, 15) for late in (0, 1, 2, 5, 6, 7, 13)}
R.check(
    "#5079: heating before more hot water is entered only with its shortest run left, give or take a pass a minute late: "
    "5 min of it would cut one charge in two; null control, with the minimum at 0 it is entered with 2 min left",
    all(got == ((late, max(15 - late, m)) if 15 - max(late - 1, 0) >= m else (None, 0)) for (m, late), got in _ml_late_heat.items()),
    str(_ml_late_heat),
)
# Heating's share of a step never goes below 0. Take a step whose heating leg
# the hot-water minimum shortened from 10 to 5 min, moving 1/3 of it. Charged a
# stop's lost time of 0.8 of a step, it keeps 0, not -0.13.
_ml_avail = [float(_ds_legs.availability([2.0], [1.0], lost, rule=_ml_rule(0, 10))[0]) for lost in (0.8, 0.2)]
R.check(
    "a step that loses 1/3 to the hot-water minimum and 0.8 to a stop leaves heating a share of 0, never negative; "
    "null control, a 0.2 stop leaves 1 - 1/3 - 0.2",
    _ml_avail[0] == 0.0 and abs(_ml_avail[1] - (1.0 - 5.0 / 15.0 - 0.2)) < 1e-12,
    str(_ml_avail),
)

# R11-OWNER-MODE-LEGS: a solve prices the heating minutes the minimum legs move
# to hot water even where no stop is priced; a 7.5-min heating leg between
# hot-water legs at N = 10 is served as hot water.
_dsp_ml_opt = _dsp_opt()
_dsp_ml_opt.config.mode_leg_heat_min_minutes = 10.0
_dsp_ml = (_dsp_om._stop_availability(_dsp_ml_opt, np.array([0.0, 2.0, 0.0]), np.array([1.0, 2.0, 1.0]), 5.5),
           _dsp_om._stop_availability(_dsp_opt(), np.array([0.0, 2.0, 0.0]), np.array([1.0, 2.0, 1.0]), 5.5))
R.check(
    "a solve with no stop priced reads the minimum legs' availability (half of a merged both step's heating "
    "minutes gone); null control, the same solve with the options at 0 reads None, today's arrays",
    _dsp_ml[0] is not None and _dsp_ml[0].tolist() == [1.0, 0.5, 1.0] and _dsp_ml[1] is None,
    str(_dsp_ml),
)

# T2f (R11-OWNER-FROST-HOLD's pin, built here as #3869 merges second): a frost hold standing while a hot-water leg
# younger than its minimum is latched writes the frost row (Heating) at once, and does not keep the hot-water leg.
# The hold is set by the production writer ``frost_hold.gate`` on the pass's OFF, as the coordinator's supply gate
# does; with no outdoor reading the latch is set. Every number is invented.
_ML_FROST = {**_ML_ON, "frost_hold": True, "frost_hold_below_c": 2.0, "heat_pump_switch_entity": "switch.hp"}


def _ml_frost_from(second):
    def hook(c, s):
        c.hass.states.set("switch.hp", FakeState("on"))
        if s >= second:
            _ml_frost_hold.gate(_sa_pa.state_for(c), c.arbiter_inputs, False)
    return hook


_ml_t2f = {
    "frost": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, _ML_FROST, hook=_ml_frost_from(60)),
    "no frost": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, _ML_FROST, hook=_ml_frost_from(10 ** 6)),
    "frost, leg already 10.5 min old": _ml_writes({0: _ml_dhw2, 630: _ml_space2}, _ML_FROST, hook=_ml_frost_from(630)),
}
R.check(
    "T2f, a frost hold standing at 00:01 over a hot-water leg 1 min old writes Heating at 00:01, not at 00:10 "
    "when the leg's minimum ends; null controls, the same re-solve with no hold keeps hot water to 00:10, and "
    "a hold over a leg already 10.5 min old writes Heating at once",
    _ml_t2f == {"frost": [(0, _ML_D), (60, _ML_H)], "no frost": [(0, _ML_D), (600, _ML_H)],
                "frost, leg already 10.5 min old": [(0, _ML_D), (630, _ML_H)]},
    str(_ml_t2f),
)

# T2x (R11-OWNER-MODE-LEGS carry 0 to R11-OWNER-FAULT-HOLD, built here because #3872 merges second): a fault hold
# standing over a hot-water leg younger than its minimum writes nothing, so the hold wins over the leg. The alarm has
# been on since 23:50:30, so ``fault_hold`` latches at 00:00:30, one pass after the leg starts. Every number is invented.
_ML_FAULT = {**_ML_ON, "fault_hold": True, "heat_pump_fault_entity": "binary_sensor.pump_fault"}


def _ml_fault(state, clears_at=None):
    def hook(c, s):
        if s == 0:
            c.hass.states.set("binary_sensor.pump_fault", FakeState(state, last_updated=_DS_T0 - timedelta(seconds=570)))
        if clears_at is not None and s == clears_at:
            c.hass.states.set("binary_sensor.pump_fault", FakeState("off", last_updated=_DS_T0 + timedelta(seconds=s)))
    return hook


_ml_t2x = {
    "fault": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, _ML_FAULT, hook=_ml_fault("on")),
    "no fault": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, _ML_FAULT, hook=_ml_fault("off")),
    "fault clears at 00:05": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, _ML_FAULT, hook=_ml_fault("on", 300)),
}
R.check(
    "T2x, a fault hold standing from 00:00:30 over a 1-min hot-water leg writes no mode, not even Heating at 00:10 "
    "when the leg's minimum ends; null controls, the same re-solve with no fault switches at 00:10, and a fault "
    "clearing at 00:05 hands the still-young leg back to its minimum, Heating at 00:10",
    _ml_t2x == {"fault": [(0, _ML_D)], "no fault": [(0, _ML_D), (600, _ML_H)],
                "fault clears at 00:05": [(0, _ML_D), (600, _ML_H)]},
    str(_ml_t2x),
)


# --- R11-SEAM-inputs-freshness: age and expiry of live inputs ---
# A both step after heating, its hot-water leg exactly the 10-min minimum, is entered by the arbiter's pass 40 s and
# 100 s into the step (#4401, #5079).
_ml_late_plan = _ds_plan((0, 1.0, 0.0), (900, 2.5, 2.0))
_ml_late = [_ml_writes({0: _ml_late_plan, s: _ml_late_plan}, until_s=0, every=1) for s in (940, 1000)]
R.check(
    "#4401, #5079: the arbiter's pass 40 s or 100 s into a step enters its 10-min hot-water leg at once",
    _ml_late == [[(0, _ML_H), (940, _ML_D)], [(0, _ML_H), (1000, _ML_D)]],
    str(_ml_late),
)


from unittest import mock as _ml_mock  # noqa: E402


def _ml_flow(space, dhw, level, kept=True, low=1.0, high=5.0):
    """The flow set-point, °C, written for heating in a step planned at ``space`` and ``dhw`` kW.

    ``kept``: a minimum leg kept it in this pass. 35 is the band's lowest, 55 the ceiling, ``level`` the level mapped."""
    plan = SimpleNamespace(timestamps=[_DS_T0, _DS_T0 + timedelta(minutes=15)], power_schedule=[space, space],
                           dhw_power_schedule=[dhw, dhw], duty_floor_kw=None)
    got = SimpleNamespace(level_kw=level, low_kw=low, high_kw=high, heat_c=55.0, floor_c=35.0)
    with _ml_mock.patch.object(_sa_pa, "_map_inputs", lambda *_a: got), _ml_mock.patch.object(_sa_pa, "_bounded", lambda _i, _r, v, *_a, **_k: v):
        return _sa_pa._flow_target(SimpleNamespace(plan=plan, mode="eco", config={}), "space", _DS_T0,
                                    rec=SimpleNamespace(kept_at=_DS_T0 if kept else _DS_T0 - timedelta(minutes=1)))


from harness import with_config as _ml_config  # noqa: E402
from plants import _PA_T0 as _ML_T0, _PA_TUYA as _ML_TUYA, _PaCoord as _MlCoord, _pa_run as _ml_run  # noqa: E402


def _ml_boosted(how, maximum, unit="flow"):
    """The space set-point a person's order writes, °C, a minute after a pass whose minimum leg kept heating in a
    quarter planned as hot water alone; ``how`` None is no order."""
    coord = _MlCoord(_ML_TUYA, duties="dds-")
    coord.hass.states.set("number.water_set", FakeState("40", attributes={"min": 25} if maximum is None else {"min": 25, "max": maximum}))
    coord._thermal_params = SimpleNamespace(**{**vars(coord._thermal_params), "min_electrical_power": 0.4, "max_electrical_power": 2.0})
    _ml_config(coord, {"space_setpoint_unit": unit, "mode_leg_heat_min_minutes": 10, "mode_leg_dhw_min_minutes": 10})
    rec = _ds_mod.record_for(coord)
    rec.leg = (_ML_H, _ML_T0 - timedelta(minutes=1), _ML_D)
    _ml_run(coord, 1)
    kept = rec.kept_at == _ML_T0 + timedelta(minutes=1)
    if how == "switch":
        boost_mod.held_for(coord).set("space", True, _ML_T0 + timedelta(minutes=2))
    elif how is not None:
        coord._mode = how
    _ml_run(coord, 2)
    return kept, _sa_pa.state_for(coord).written["space_setpoint"][0]


_ml_orders = {(how, maximum, unit): _ml_boosted(how, maximum, unit) for how in ("switch", "boost") for maximum, unit in (
    (60, "flow"), (75, "flow"), (None, "flow"), (None, "return"))}
_ml_kept_c = _ml_boosted(None, 60)
R.check(
    "#5079: a person's heating boost, by its switch or the global mode, writes its ceiling over a quarter planned as hot "
    "water alone, whatever the entity's maximum, a minute after a pass that kept heating there at the lowest level",
    all(kept for kept, _c in _ml_orders.values()) and _ml_kept_c[0] and _ml_kept_c[1] < 45.0
    and {key: c for key, (_kept, c) in _ml_orders.items()} == {(how, m, u): c for how in ("switch", "boost") for m, u, c in (
        (60, "flow", 60.0), (75, "flow", 55.0), (None, "flow", 55.0), (None, "return", 55.0))},
    f"{_ml_orders} {_ml_kept_c}",
)


def _ml_idled(minute, minimum=10, served=True):
    """A charge the plan began at 17:00 meets a plan idle from then on, ``minute`` minutes in, through the coordinator's
    own inputs: ``(the duty of the step, the supply the step commands, whether the plan is the coordinator's own)``."""
    now = _R9F13_NOW.replace(hour=17) + timedelta(minutes=minute)
    _sa_dt.freeze(now)
    try:
        _hass, _entry, c = _r9f13_make(f"ml_idled_{minute}_{minimum}_{served}", {
            "dhw_enabled": True, "mode_leg_dhw_min_minutes": minimum, "pump_duty_mode": "control"})
        start = _R9F13_NOW.replace(hour=17)
        c._optimization_result = SimpleNamespace(
            timestamps=[start + timedelta(minutes=15 * k) for k in range(4)], power_schedule=[0.0] * 4, dhw_power_schedule=[0.0] * 4,
            heat_pump_on_schedule=[False] * 4, duty_floor_kw=None, dhw_room_kw=[5.0] * 4, status="optimal")
        rec = _ds_mod.record_for(c)
        rec.leg, rec.charge_kw = (_ML_D, start, _ML_H), (2.0, start) if served else None
        inp = c.arbiter_inputs()
        return _sa_pa.step_duty(inp.plan, now), _ds_mod.plan_step_runs(inp.plan, 0), inp.plan is c._optimization_result
    finally:
        _sa_dt.freeze(None)


_ml_idles = [_ml_idled(1), _ml_idled(9.9), _ml_idled(10), _ml_idled(1, minimum=0), _ml_idled(1, served=False)]
R.check(
    "#5079: a hot-water run the plan started keeps its power, not only its mode, to its shortest length when the next plan is "
    "idle; null controls, past it, with the shortest at 0, and for a charge no plan started, the plan is read as it is",
    _ml_idles == [("dhw", True, False)] * 2 + [("idle", False, True)] * 3,
    str(_ml_idles),
)


def _ml_limited(name, minimum=10, slots=None, house_kw=0.3, order=None, **options):
    """A 4 kW charge the plan began at 17:14 meets, at 17:16, a plan solved for a warm house under ``options``: the supply
    the control commands and the hot water it is served at, kW. ``slots``: a hand-set plan's hot water; ``order``: one on the coordinator."""
    now = _R9F13_NOW.replace(hour=17) + timedelta(minutes=16)
    _sa_dt.freeze(now)
    try:
        hass, _entry, c = _r9f13_make(f"ml_limited_{name}", {
            "dhw_enabled": True, "dhw_tank_volume": 200, "dhw_temp_entity": "sensor.dhw", "dhw_legionella_enabled": False,
            "mode_leg_dhw_min_minutes": minimum, "pump_duty_mode": "control", "house_power_entity": "sensor.house", **options})
        for entity, state in (("sensor.dhw", FakeState("50", unit="°C")), ("sensor.indoor", FakeState("25", unit="°C")),
                              ("sensor.house", FakeState(str(house_kw), unit="kW"))):
            hass.states.set(entity, state)
        _ml_aio.run(c._update_current_state())
        if slots is not None:
            c._manual_override = _ml_manual.ManualOverride(space_slots=None, dhw_slots=slots, expires_at=now + timedelta(hours=4))
        with _ml_mock.patch.object(_ml_cm, "_await_optimize", _r9f13_inline):
            _ml_aio.run(c.async_run_optimization())
        rec, began = _ds_mod.record_for(c), now - timedelta(minutes=2)
        rec.leg, rec.charge_kw = (_ML_D, began, _ML_H), (4.0, began)
        if order is not None:
            order(c, now)
        inp = c.arbiter_inputs()
        assert not _ds_mod.plan_step_runs(c._optimization_result, 0), name  # the plan itself is idle
        return _sa_pa.step_supply(inp, boost_mod.held_for(c), now), round(float((inp.plan.dhw_power_schedule or [0.0])[0]), 2)
    finally:
        _sa_dt.freeze(None)


import asyncio as _ml_aio  # noqa: E402
from heatpump_optimizer import coordinator as _ml_cm, manual_plan as _ml_manual  # noqa: E402
from plants import _r9f13_inline  # noqa: E402

_ml_quarter = _R9F13_NOW.replace(hour=17)
_ml_fuse = {"fuse_guard_enabled": True, "main_fuse_amperes": 25, "main_fuse_phases": 1}
_ml_ended = {
    "main fuse": _ml_limited("fuse", house_kw=5.7, **_ml_fuse),
    "off window": _ml_limited("window", quiet_off_windows="17:15-19:00"),
    "hand-set plan": _ml_limited("hand", slots=[(_ml_quarter, _ml_quarter + timedelta(minutes=15))]),
    "a block of hot water": _ml_limited("block", order=lambda c, now: boost_mod.held_for(c).set("dhw", True, now, block=True)),
    "hot water switched off": _ml_limited("no_dhw", dhw_enabled=False),
    "shortest run 0": _ml_limited("none", minimum=0),
}
_ml_paused = _ml_limited("off", order=lambda c, now: setattr(c, "_mode", "off"))
_ml_room = {name: _ml_limited(f"room_{kw}", house_kw=kw, **_ml_fuse) for name, kw in (("cap above", 0.3), ("cap below", 3.0))}
_ml_free = _ml_limited("free")
R.check(
    "#5079: a limit or a person's order that leaves the step no hot water ends the charge at once: the main fuse, an off window, a "
    "hand-set plan, a block of hot water, hot water switched off; a mode that is off leaves the supply to the action",
    set(_ml_ended.values()) == {(False, 0.0)} and _ml_paused[0] is None,
    f"{_ml_ended} {_ml_paused}",
)
R.check(
    "#5079: a charge carried draws no more than the step's cap leaves, 2.75 kW under 5.75 less 3; null controls, a cap above it "
    "and none, carry it at its own 4 kW",
    (_ml_free, _ml_room["cap above"]) == ((True, 4.0),) * 2 and _ml_room["cap below"][0] is True and 2.0 < _ml_room["cap below"][1] <= 2.75,
    f"{_ml_free} {_ml_room}",
)
_ml_flows = [_ml_flow(0.0, 2.0, 0.0), _ml_flow(0.0, 2.0, 0.0, low=0.0), _ml_flow(0.0, 2.0, 5.0), _ml_flow(3.0, 0.0, 3.0),
             _ml_flow(0.0, 2.0, 0.0, kept=False), _ml_flow(0.0, 2.0, 0.0, high=1.0), _ml_flow(0.0, 2.0, 0.0, low=None)]
R.check(
    "#5079: heating a minimum leg keeps through a step planned as hot water alone is asked at the band's lowest, not at "
    "the ceiling; a boost's level, a planned level, heating served on a person's order over the same step, and a pump "
    "with no band to map keep theirs",
    [round(c, 1) for c in _ml_flows] == [35.0, 35.4, 55.0, 45.0, 55.0, 55.0, 55.0],
    str(_ml_flows),
)


def _ml_serve(space_kw):
    """``serve_solved`` over one step beside 3 kW of hot water, ``around`` solving ``space_kw`` again each time."""
    calls, space, bounds = [], np.array([space_kw]), [(0.0, 5.0)]
    out, boxed = _ds_legs.serve_solved(space, bounds, np.array([3.0]), None, _ds_legs.DEFAULT_RULE._replace(served=True),
                                       lambda served, b: calls.append(1) or np.array([space_kw]))
    return len(calls), out.tolist(), boxed, out is space and boxed is bounds


_ml_serves = (_ml_serve(0.5), _ml_serve(3.0))
R.check(
    "#4655: a draw no leg serves is re-solved around once, then cleared inside its bar; null control, a "
    "served plan is returned as it came, with no re-solve",
    _ml_serves == ((1, [0.0], [(0.0, 0.0)], False), (0, [3.0], [(0.0, 5.0)], True)),
    str(_ml_serves),
)

def _ml_run_once(batch):
    """How often ``run_once`` minimizes over two calls with the same input."""
    from heatpump_optimizer import fd_gradient
    calls = []
    for _ in range(2):
        fd_gradient.run_once(lambda fun, x0, **k: calls.append(1) or {}, batch, None, np.zeros(1))
    return len(calls)


R.check(
    "D9-s1-01: a run with no batch objective is never reused; null control, one with a batch runs once",
    (_ml_run_once(None), _ml_run_once(lambda rows: rows)) == (2, 1),
    f"{_ml_run_once(None)} {_ml_run_once(lambda rows: rows)}",
)


def _ml_around(engaged, resolved):
    """What re-solves the barred plan of ``optimizer._served_space``, on a scope of named stand-ins."""
    names = ("_engaged", "_resolved_runs", "_lbfgsb_run", "_duty_floor", "_leg_rule")
    kept, serve, asked = [getattr(_dsp_om, n) for n in names], _ds_legs.serve_solved, []
    fakes = (lambda opt: engaged, lambda opt, dhw, it, cands: asked.append("runs") or resolved,
             lambda *a: asked.append(("lbfgsb", a[0], a[1])) or SimpleNamespace(x=np.array([3.0])),
             lambda opt: None, lambda opt: None)
    for n, fake in zip(names, fakes):
        setattr(_dsp_om, n, fake)
    _ds_legs.serve_solved = lambda space, bounds, dhw, floor, rule, around: (around(np.array([1.0]), bounds), bounds)
    try:
        space = _dsp_om._served_space(None, np.zeros(1), ([(0.0, 5.0)], "objective", "batch", None), np.zeros(1), 300)[0]
    finally:
        _ds_legs.serve_solved = serve
        for n, real in zip(names, kept):
            setattr(_dsp_om, n, real)
    return asked, space.tolist()


_ml_arounds = (_ml_around(True, (0.0, np.array([2.0]))), _ml_around(True, None), _ml_around(False, None))
R.check(
    "#4655: the barred plan is re-solved by the commit stage where runs are engaged (the served plan itself where "
    "it has nothing to move), else by one descent on the solve's objective and its batch",
    _ml_arounds == ((["runs"], [2.0]), (["runs"], [1.0]), ([("lbfgsb", "objective", "batch")], [3.0])),
    str(_ml_arounds),
)

R.section("R11-SEAM-inputs-freshness: the entry's reader, its clock, and live-input expiry")
# The fixtures this span's checks read from tests/features.py, rebuilt here (a seam script shares no process with the frozen file).
from datetime import datetime, timedelta, timezone
from harness import FakeHass, FakeState, Results, UTC, SHIPPED_CATALOGUES, TRANSLATED_LANGS, minutes_ago, with_config
from heatpump_optimizer import presets, price_tiles, pv
from heatpump_optimizer.inputs import (
    InputReader,
    InputReading,
    normalize_power_kw,
    parse_bool,
    stale_summary,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
import ast as _ifr_ast  # noqa: E402
import asyncio as _ifr_asyncio  # noqa: E402
from heatpump_optimizer import coordinator as _ifr_cm  # noqa: E402
from heatpump_optimizer import inputs as _ifr_in  # noqa: E402

from harness import FakeEntry as _ifr_entry  # noqa: E402

_ifr_now = datetime.now(timezone.utc)
_IFR_PV_ENTITY = "sensor.pv_now"
_ifr_pv_cfg = pv.PVConfig(production_entity=_IFR_PV_ENTITY)


def _ifr_coord(**config):
    """A live coordinator over the fake bus, with config overrides applied."""
    return Coord(FakeHass(), _ifr_entry(
        data=dict({"tibber_token": "x", "weather_entity": "weather.home"}, **config)))

# ADR-002 part 2: inputs.py imports nothing from Home Assistant, and a reader
# built with no clock reads the standard library's UTC now.
_ifr_tree = _ifr_ast.parse(open(_ifr_in.__file__, encoding="utf-8").read())
_ifr_ha = sorted(
    {a.name for n in _ifr_ast.walk(_ifr_tree) if isinstance(n, _ifr_ast.Import) for a in n.names}
    | {n.module or "" for n in _ifr_ast.walk(_ifr_tree) if isinstance(n, _ifr_ast.ImportFrom)}
)
_ifr_ha = [m for m in _ifr_ha if m.split(".")[0] == "homeassistant"]
_ifr_clock = _ifr_in.InputReader(FakeHass(), {})._utcnow()
R.check(
    "inputs.py imports nothing from Home Assistant; a reader with no clock "
    "reads the standard library's UTC now (ADR-002 part 2)",
    not _ifr_ha and abs((_ifr_clock - datetime.now(timezone.utc)).total_seconds()) < 60,
    f"imports {_ifr_ha}, clock {_ifr_clock}",
)


# D1-s2-52: the humidity read takes the entry's staleness settings, as the
# other readers do. Aged 10 h: withheld under the default watchdog, delivered
# with the watchdog off.
def _ifr_humidity(**cfg):
    c = _ifr_coord(indoor_humidity_entity="sensor.rh", **cfg)
    stamp = _ifr_now - timedelta(hours=10)
    c.hass.states.set("sensor.rh", FakeState("55.0", last_updated=stamp, last_reported=stamp))
    air = moisture.live_air(_br_co._live_reader(c), c._ctx._config, 21.0)
    return air and air[0]


_ifr_rh = (_ifr_humidity(), _ifr_humidity(staleness_watchdog_enabled=False))
R.check(
    "the humidity read obeys the entry's watchdog switch (D1-s2-52)",
    _ifr_rh == (None, 55.0),
    f"default, watchdog off: {_ifr_rh}",
)


# D1-s2-02: the PV meter is read under its age limit; a future stamp is no age.
def _ifr_pv(age_min):
    c = _ifr_coord()
    stamp = _ifr_now - timedelta(minutes=age_min)
    c.hass.states.set(_IFR_PV_ENTITY, FakeState(
        "5000", attributes={"unit_of_measurement": "W"},
        last_updated=stamp, last_reported=stamp))
    return c._pv_measured_production(_ifr_pv_cfg)


_ifr_pv_cells = {age: _ifr_pv(age) for age in (5, 20, 31, 180, 1440, -90)}
R.check(
    "a PV meter silent past its limit, or stamped ahead of now, is no "
    "measurement; a live one still is (D1-s2-02)",
    _ifr_pv_cells[5] == 5.0 and _ifr_pv_cells[20] == 5.0
    and all(_ifr_pv_cells[a] is None for a in (31, 180, 1440, -90)),
    f"{_ifr_pv_cells}",
)


# Hourly rows starting ``start_h`` hours from now; the wind is the row index.
def _ifr_rows(start_h, n=48):
    base = _ifr_now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=start_h)
    return [{"datetime": (base + timedelta(hours=i)).isoformat(),
             "temperature": 0.7, "wind_speed": float(i), "precipitation": 0.0}
            for i in range(n)]


# D14-s2-02: the row booked as now is the covering one, and none past the end.
_ifr_wx = _ifr_coord()
_ifr_wx._weather_forecast = _ifr_rows(-30)
_ifr_wind_held = _ifr_wx._current_weather()
_ifr_wx._weather_forecast = _ifr_rows(-60)
_ifr_wind_past = _ifr_wx._current_weather()
R.check(
    "a held forecast books the row covering now, and no wind past its last "
    "row (D14-s2-02)",
    _ifr_wind_held == (30.0, 0.0) and _ifr_wind_past == (0.0, 0.0),
    f"30 h held {_ifr_wind_held}, past the end {_ifr_wind_past}",
)


# D1-s2-03: a reply whose rows all lie in the past is a failed fetch, not a
# recovery; one reaching now still recovers (the null control).
def _ifr_fetch(start_h):
    c = _ifr_coord(weather_entity="weather.home")
    c.hass.states.set("weather.home", FakeState("cloudy"))
    rows = _ifr_rows(start_h)

    async def _call(domain, service, data=None, **kwargs):
        return {"weather.home": {"forecast": [dict(r) for r in rows]}}

    c.hass.services.async_call = _call
    _ifr_asyncio.run(c._fetch_weather_forecast())
    return c._weather_stale_since is not None


_ifr_stuck = {h: _ifr_fetch(h) for h in (-49, -72, -47, 0)}
R.check(
    "a forecast that stopped advancing marks the data stale; one reaching now "
    "does not (D1-s2-03)",
    _ifr_stuck == {-49: True, -72: True, -47: False, 0: False},
    f"start hour -> stale: {_ifr_stuck}",
)

# The reason the fetch latches names the arm: an empty reply and an all-past
# one are both failures, but distinct ones; a reply reaching now is none.
_ifr_reasons = [
    _ifr_cm.forecast_reply_problem(rows, _ifr_now, "weather.home")
    for rows in ([], _ifr_rows(-49), _ifr_rows(0))
]
R.check(
    "a fetched forecast's failure reason tells an empty reply from one that "
    "ended before now, and a reply reaching now has none (D1-s2-03, D8-02)",
    _ifr_reasons == ["Empty forecast returned for weather.home",
                     "Forecast for weather.home ends before now", None],
    f"empty / all past / reaching now: {_ifr_reasons}",
)

# D14-s2-01: a pushed pump flag quiet for 255 min stays stale for control (a
# flag latched on yesterday is no evidence today) but is no Input Problem;
# the same flag polled and silent is one (the null control).
_ifr_quiet_health = []
_ifr_polled_health = []
for _ifr_key in sorted(k for k in _ifr_in.QUIET_WHEN_PUSHED_KEYS if k.startswith("heat_pump_")):
    for _ifr_rep, _ifr_out in ((None, _ifr_quiet_health), (254, _ifr_polled_health)):
        _ifr_r = InputReader(
            FakeHass({"sensor.x": FakeState(
                "off", last_updated=minutes_ago(255, _ifr_now),
                last_reported=None if _ifr_rep is None else minutes_ago(_ifr_rep, _ifr_now))}),
            {_ifr_key: "sensor.x"}, now=lambda: _ifr_now,
        )
        _ifr_reading = _ifr_r.read_bool(_ifr_key)
        _ifr_out.append((_ifr_reading.stale, _ifr_r.health.stale_keys, len(_ifr_r.health.details())))
R.check(
    "the six pushed pump flags quiet 255 min stay stale for control but "
    "publish no stale input or problem; polled and silent they still do (D14-s2-01)",
    len(_ifr_quiet_health) == 6
    and all(st and not keys and not n for st, keys, n in _ifr_quiet_health)
    and all(st and keys and n for st, keys, n in _ifr_polled_health),
    f"quiet {_ifr_quiet_health}, polled {_ifr_polled_health}",
)


# D17-s2-02 / #4934: a live outdoor sensor plans the current hour; the next
# hour decays exponentially from step 0 toward forecast (tau=OUTDOOR_ANCHOR_TAU_HOURS),
# decay_hours=0.0 leaves later hours forecast, and with no live reading the forecast is unchanged.
def _ifr_outdoor(reading):
    c = _ifr_coord()
    c._weather_forecast = [dict(r, temperature=-5.0) for r in _ifr_rows(-1)]
    if reading is not None:
        rd = InputReader(FakeHass({"sensor.o": FakeState(
            reading, last_updated=_ifr_now, last_reported=_ifr_now)}),
            {"outdoor_temp_entity": "sensor.o"}, now=lambda: _ifr_now)
        rd.read("outdoor_temp_entity")
        c._input_health = rd.health
    hour = _ifr_now.astimezone().replace(minute=0, second=0, microsecond=0)
    out = c._weather_series(96, hour.replace(hour=0), hour.hour * 4)[0]
    return out[0], out[3], out[4]


import math as _ifr_math  # noqa: E402
from heatpump_optimizer import plan_step as _ifr_ps  # noqa: E402
_ifr_out_live = _ifr_outdoor("-25.0")
_ifr_out_none = _ifr_outdoor(None)
_ifr_hr = _ifr_now.astimezone().replace(minute=0, second=0, microsecond=0)
_ifr_no_decay = _ifr_ps.hold_current_hour(
    [-5.0] * 5, [_ifr_hr + timedelta(minutes=15 * i) for i in range(5)], -25.0, decay_hours=0.0
)
_ifr_exp_h1 = -5.0 + (-25.0 - (-5.0)) * _ifr_math.exp(-1.0 / _ifr_ps.OUTDOOR_ANCHOR_TAU_HOURS)
R.check(
    "a live outdoor sensor plans the current hour, the next hour decays toward "
    "forecast (D17-s2-02 / #4934)",
    _ifr_out_live[:2] == (-25.0, -25.0)
    and -25.0 < _ifr_out_live[2] < -5.0
    and abs(_ifr_out_live[2] - _ifr_exp_h1) < 1e-12
    and _ifr_out_none == (-5.0, -5.0, -5.0)
    and _ifr_no_decay == [-25.0, -25.0, -25.0, -25.0, -5.0],
    f"live {_ifr_out_live}, exp_h1 {_ifr_exp_h1}, none {_ifr_out_none}, no_decay {_ifr_no_decay}",
)

# The covering row's edges: no rows, untimestamped rows (positional), before
# the first row (row 0), the covering row at zero wind, and the outdoor
# lookup's own end rule.
_ifr_fresh = _ifr_rows(1)
_ifr_wx._weather_forecast = _ifr_rows(0)
_ifr_edges = (
    _ifr_cm.covering_forecast_row([], _ifr_now),
    _ifr_cm.covering_forecast_row([{"temperature": 1.0}, {"temperature": 2.0}], _ifr_now),
    _ifr_cm.covering_forecast_row(_ifr_fresh, _ifr_now) is _ifr_fresh[0],
    _ifr_wx._current_weather(),
    _ifr_cm.forecast_outdoor_now(_ifr_rows(-60), _ifr_now),
    _ifr_cm.forecast_outdoor_now(_ifr_rows(0), _ifr_now),
)
R.check(
    "the covering row: none for no rows, row 0 untimestamped or before the "
    "first row, zero wind kept, and no outdoor value past the end",
    _ifr_edges == (None, {"temperature": 1.0}, True, (0.0, 0.0), None, 0.7),
    f"{_ifr_edges}",
)

# An unavailable input stays an Input Problem: the quiet mark is the stale
# branch's alone.
_ifr_gone = InputReader(
    FakeHass({"sensor.x": FakeState("unavailable", last_updated=_ifr_now)}),
    {"heat_pump_defrost_entity": "sensor.x"}, now=lambda: _ifr_now,
)
_ifr_gone.read_bool("heat_pump_defrost_entity")
R.check(
    "an unavailable pushed flag is still listed as an input problem",
    [d["input"] for d in _ifr_gone.health.details()] == ["heat_pump_defrost_entity"],
    f"{_ifr_gone.health.details()}",
)

# The cycle's two entry readers: the state read and the external-heat read
# both run, and the cycle's health hands on the live outdoor value.
_ifr_cyc = _ifr_coord(outdoor_temp_entity="sensor.o")
_ifr_cyc.hass.states.set("sensor.o", FakeState(
    "-3.0", last_updated=_ifr_now, last_reported=_ifr_now))
_ifr_asyncio.run(_ifr_cyc._update_current_state())
_ifr_cyc._update_external_heat_detection(_br_co._live_reader(_ifr_cyc))
R.check(
    "a cycle reads through the entry's reader and its health hands on the "
    "live outdoor value",
    _ifr_cyc._current_state.outdoor_temperature == -3.0
    and _ifr_cyc._input_health.live("outdoor_temp_entity") == -3.0
    and _ifr_cyc._input_health.live("indoor_temp_entity") is None,
    f"state {_ifr_cyc._current_state.outdoor_temperature}, live "
    f"{_ifr_cyc._input_health.live('outdoor_temp_entity')}",
)

# D1-s3-02: a JSON bool is never an ECL110 displacement; a number still is.
_ifr_ecl = [_ifr_cm._parse_ecl110_state(p, None)[0]
            for p in ("true", "false", '{"displace": true}', "7", '{"displace": "3"}')]
R.check(
    "the ECL110 parser refuses a JSON bool and keeps a number (D1-s3-02)",
    _ifr_ecl == [None, None, None, 7.0, 3.0],
    f"{_ifr_ecl}",
)


R.section("R11 seam actuation writes — the added write rails, each driven at its own branch")
# Each check drives one rail #3897 added and reads the value the rail decides;
# the arm beside it is its null control (the same drive the rail lets through).
import asyncio as _rb_asyncio  # noqa: E402
from datetime import timedelta as _rb_td  # noqa: E402
from types import SimpleNamespace as _rb_ns  # noqa: E402
from harness import FakeEntry as _rb_entry, FakeHass as _rb_hass  # noqa: E402
from heatpump_optimizer import pump_arbiter as _rb_pa  # noqa: E402
from heatpump_optimizer.const import CONF_ECL110_DISPLACE_SET_TOPIC as _rb_set_key  # noqa: E402


from plants import _rb_coord  # noqa: E402


def _rb_freq(attrs=True, **extra):
    """A control-stage coordinator whose map has evidence for 45 Hz at 2 kW."""
    state = FakeState("45", attributes={"min": 20.0, "max": 120.0} if attrs else {})
    c = _rb_coord({"number.freq": state}, compressor_freq_entity="number.freq",
                  freq_control_mode="control", **extra)
    c._measured_power = 2.0
    c._current_action = {"power": 1.5, "dhw_power": 0.5}
    for _ in range(FREQ_MIN_SAMPLES + 1):
        learners_of(c).freq_map.observe(45.0, 2.0, 20.0, 120.0)
    c._freq_last_write = None
    return c


def _rb_sent(c):
    return [d["value"] for dom, svc, d in c.hass.services.calls if (dom, svc) == ("number", "set_value")]


# coordinator._command_frequency: a write the watchdog dedups stamps no rate
# limit — else the next real change waits five minutes for a write never made.
_rb_dd = _rb_freq()
_rb_dd_ret = _rb_asyncio.run(_rb_dd._command_frequency())
_rb_dd_first = (_rb_sent(_rb_dd), _rb_dd._freq_last_write is not None, _rb_dd_ret)
_rb_dd._freq_last_write = None
_rb_asyncio.run(_rb_dd._command_frequency())
R.check(
    "a deduplicated frequency write stamps no rate limit; null control, the first write sent, stamped "
    "and returned False (sent, so nothing pending for the step tick)",
    _rb_dd_first[:2] == ([45.0], True) and _rb_dd_first[2] is False and _rb_sent(_rb_dd) == [45.0] and _rb_dd._freq_last_write is None,
    f"first={_rb_dd_first} sent={_rb_sent(_rb_dd)} stamp={_rb_dd._freq_last_write}",
)

# A send that raises records nothing: no stamp, no command.
_rb_er = _rb_freq()


async def _rb_boom(*_a, **_k):
    raise RuntimeError("number.set_value failed")


_rb_er.hass.services.async_call = _rb_boom
_rb_asyncio.run(_rb_er._command_frequency())
R.check(
    "a frequency send that raises stamps no rate limit and records no command",
    _rb_er._freq_last_write is None and _rb_er._freq_watchdog.commanded is None,
    f"stamp={_rb_er._freq_last_write} commanded={_rb_er._freq_watchdog.commanded}",
)

# The clamp to the stage's range holds whatever the map answers, on an entity
# stating no range of its own (where the grid snap clamps nothing).
_rb_cl = {}
for _rb_ans in (130.0, 60.0):
    _rb_c = _rb_freq(attrs=False, compressor_freq_min_hz=20.0, compressor_freq_max_hz=100.0)
    learners_of(_rb_c).freq_map.recommend = lambda *_a, _v=_rb_ans: _v
    _rb_asyncio.run(_rb_c._command_frequency())
    _rb_cl[_rb_ans] = _rb_sent(_rb_c)
R.check(
    "a map answer above the configured maximum is written at the maximum; null control, one inside it unchanged",
    _rb_cl == {130.0: [100.0], 60.0: [60.0]},
    repr(_rb_cl),
)

# coordinator.async_publish_ecl110_command: at a step boundary an unchanged
# displace and supply publish nothing; a changed one, or a non-boundary call, does.
_rb_ecl = _rb_coord(**{_rb_set_key: "ecl110/displace/set"})


def _rb_pubs():
    return sum(1 for dom, svc, _d in _rb_ecl.hass.services.calls if (dom, svc) == ("mqtt", "publish"))


_rb_asyncio.run(_rb_ecl.async_publish_ecl110_command(5.0, True))
_rb_e0 = _rb_pubs()
_rb_asyncio.run(_rb_ecl.async_publish_ecl110_command(5.0, True, boundary=True))
_rb_e1 = _rb_pubs()
_rb_asyncio.run(_rb_ecl.async_publish_ecl110_command(5.0, True))
_rb_e2 = _rb_pubs()
_rb_asyncio.run(_rb_ecl.async_publish_ecl110_command(6.0, True, boundary=True))
_rb_e3 = _rb_pubs()
R.check(
    "an unchanged ECL110 command at a step boundary publishes nothing; null controls, a non-boundary "
    "repeat and a changed boundary value each publish",
    _rb_e0 > 0 and _rb_e1 == _rb_e0 and _rb_e2 > _rb_e1 and _rb_e3 > _rb_e2,
    f"{(_rb_e0, _rb_e1, _rb_e2, _rb_e3)}",
)

# R11-OWNER-FAULT-HOLD over that dedup: a displace the fault hold kept back was
# never sent, so the first boundary after the clear still sends it. Null
# control: the same boundary value with no fault in between is deduplicated.
_RB_FAULT = "binary_sensor.pump_fault"


def _rb_fault_seq(fault):
    c = _rb_coord(**{_rb_set_key: "ecl110/displace/set", "heat_pump_fault_entity": _RB_FAULT})
    sent = lambda: [d["payload"] for dom, svc, d in c.hass.services.calls if (dom, svc) == ("mqtt", "publish")]  # noqa: E731
    now = _sa_dt.now()
    c.hass.states.set(_RB_FAULT, FakeState("off", last_updated=now - _rb_td(hours=2)))
    _rb_asyncio.run(c.async_publish_ecl110_command(5.0, True))
    if fault:
        c.hass.states.set(_RB_FAULT, FakeState("on", last_updated=now - _rb_td(minutes=30)))
    _rb_asyncio.run(c.async_publish_ecl110_command(6.0, True, boundary=True))
    c.hass.states.set(_RB_FAULT, FakeState("off", last_updated=now))
    _rb_asyncio.run(c.async_publish_ecl110_command(6.0, True, boundary=True))
    return sent()


_rb_fh = {"fault": _rb_fault_seq(True), "no fault": _rb_fault_seq(False)}
R.check(
    "a boundary displace the fault hold kept back is sent at the first boundary after the clear; null control, "
    "with no fault the same boundary value is sent once and then deduplicated",
    _rb_fh == {"fault": ["5", "6"], "no fault": ["5", "6"]},
    repr(_rb_fh),
)

# #4406 over that dedup: a boundary displace an arm failed to take was never in
# force, so heat_curve.publish answers False and the next boundary re-sends it;
# once taken, the third is deduplicated. Null controls: a boundary repeating the
# cycle's value sends nothing, and with no failure the boundary value is sent once.
_RB_HC_ENT = "number.hc_offset"


def _rb_arm_seq(fail):
    """(MQTT payloads, entity values) that landed when ``fail``'s arm raises once at the first boundary of three."""
    hc = FakeState("0", unit="K", attributes={"step": 0.5, "min": -20.0, "max": 20.0})
    c = _rb_coord({_RB_HC_ENT: hc}, **{_rb_set_key: "ecl110/displace/set", "heat_curve_displace_entity": _RB_HC_ENT})
    real, armed = c.hass.services.async_call, {"on": False}

    async def flaky(domain, service, data=None, **kw):
        if armed["on"] and service == {"mqtt": "publish", "entity": "set_value"}[fail]:
            armed["on"] = False
            raise RuntimeError("device timeout (injected once)")
        return await real(domain, service, data, **kw)

    c.hass.services.async_call = flaky
    _rb_asyncio.run(c.async_publish_ecl110_command(1.0, True))
    _rb_asyncio.run(c.async_publish_ecl110_command(1.0, True, boundary=True))  # the cycle's own: deduplicated
    armed["on"] = fail is not None
    for _ in range(3):
        _rb_asyncio.run(c.async_publish_ecl110_command(2.0, True, boundary=True))
    calls = c.hass.services.calls
    return ([d["payload"] for dom, svc, d in calls if (dom, svc) == ("mqtt", "publish")],
            [d["value"] for _dom, svc, d in calls if svc == "set_value"])


_rb_arm = {fail: _rb_arm_seq(fail) for fail in (None, "mqtt", "entity")}
R.check(
    "a boundary displace whose MQTT or entity arm raised is re-sent at the next boundary, the arm that took it "
    "not rewritten; null control, with no failure the same boundary value is sent once and then deduplicated",
    _rb_arm == {None: (["1", "2"], [1.0, 2.0]), "mqtt": (["1", "2"], [1.0, 2.0]),
                "entity": (["1", "2", "2"], [1.0, 2.0])},
    repr(_rb_arm),
)

# coordinator._cut_action: the re-cut (no optimizer) re-lays the boost overlay;
# a cut by the cycle's optimizer leaves the overlay to the cycle.
_rb_cut = _rb_coord()
_rb_laid = []
_rb_cut._overlay_boost = lambda: _rb_laid.append("overlay")
_rb_cut._optimization_result = None
_rb_cut._cut_action()
_rb_cut._cut_action(_rb_ns())
R.check(
    "a re-cut re-lays the boost overlay, a cut by the optimizer does not",
    _rb_laid == ["overlay"],
    repr(_rb_laid),
)

_rb_t0 = _SA_T0 + _rb_td(minutes=3)


# pump_arbiter.step_transition: where the step's tail ran, the transition does
# not publish again; at a step already cut, it publishes and runs no tail.
async def _rb_transition(cut):
    held = _rb_pa.ArbiterState()
    inp = _sh_inputs(3)()
    ran, published = [], []

    async def _tail(**kw):
        ran.append(kw.get("reason"))
        return False

    async def _publish():
        published.append(True)

    async def _write(_on):
        return None

    held.wiring = _rb_pa.SupplyWiring(lambda: inp, _sh_none, _write, _run_supply, tail=_tail)
    if cut:
        held.step_cut = _rb_pa.plan_step_start(_rb_t0)
    await _rb_pa.step_transition(held, _publish, "peak_guard", _rb_t0)
    return ran, published


_rb_tr = {_rb_k: _rb_asyncio.run(_rb_transition(_rb_k)) for _rb_k in (False, True)}
R.check(
    "a transition that ran the step's tail does not publish again; null control, at a step already cut it publishes",
    _rb_tr == {False: (["peak_guard"], []), True: ([], [True])},
    repr(_rb_tr),
)


# ---------------------------------------------------------------------------
# R11-OUTSIDE-HONEST-DHW-RUNS (pull request 3529, Bankaifan): hot-water
# charges ship as runs. On a solve that plans runs the planner commits its
# plan (dhw_charges.commit_charges): the store program's plan or the lifted
# plan, each only if charge_refusal passes it on the planner's own walk; the
# uncommitted plan is the one unconditional fallback. The finding, the store
# program and the tail are the contributor's.
# ---------------------------------------------------------------------------
R.section("R11-OUTSIDE-HONEST-DHW-RUNS: hot-water charges committed on the planner's own store")
import golden as _hdr_golden  # noqa: E402
import heatpump_optimizer.dhw_planner as _hdr_dp  # noqa: E402
import heatpump_optimizer.dhw_charges as _hdr_dc  # noqa: E402
import heatpump_optimizer.optimizer as _hdr_om  # noqa: E402
from heatpump_optimizer import runs as _hdr_runs  # noqa: E402
from heatpump_optimizer.thermal_model import MIN_RUNNING_DRAW_KW as _HDR_RUNS_AT  # noqa: E402
from dataclasses import replace as _hdr_with  # noqa: E402
import dataclasses  # noqa: E402
from datetime import datetime, timedelta  # noqa: E402
from types import SimpleNamespace  # noqa: E402

import numpy as np  # noqa: E402
from profiles import solve_inputs  # noqa: E402

from heatpump_optimizer.dhw_planner import DhwPlanner  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _StoreOpt, OptimizationConfig as _StoreCfg  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402

from plants import _dhw_ctx, _hsr_opt  # noqa: E402


# The issue's MFS 600 S (_ct_params) and the flux exchange's prices,
# from tests/plants.py. The two price bands are set here, as tests/features.py
# sets them on the same array.
from plants import _CT_PRICES, _ct_params  # noqa: E402

_CT_PRICES[:20] = 0.8
_CT_PRICES[64:80] = 4.0


_HDR_N = 32


def _hdr_rig(*, start=0.5, clamped=False, running=False, prices=None, draws=None, t0=50.0, p_min=1.0, n=_HDR_N, dt=0.25,
             p_run=4.8):
    """A planner that plans runs, on the default 200 l tank, and its context."""
    params = ThermalParameters(min_electrical_power=p_min, max_electrical_power=6.0)
    planner = DhwPlanner(
        ThermalModel(params), SimpleNamespace(pv_export_price=0.0),
        charge_runs=_hdr_dc.ChargeRuns(start, running, clamped))
    prices = np.full(n, 1.0) if prices is None else np.asarray(prices, dtype=float)
    ctx = _dhw_ctx(prices=prices, outdoor=np.full(n, 5.0), n=n, dt=dt, c_dhw=params.dhw_store.capacity_kwh_per_c,
                   p_dhw_max=p_run, params=params, min_run_power=0.6, max_lead_steps=n)
    draws = np.zeros(n) if draws is None else np.asarray(draws, dtype=float)
    return SimpleNamespace(
        planner=planner, ctx=ctx, tank=(t0, draws), floor=_hdr_runs.floor_kw(p_min),
        temps=lambda plan: planner._ctx_temps(ctx, t0, draws, np.asarray(plan, dtype=float)))


def _hdr_commit(rig, plan, requirement, *, ceiling=55.0, start_below=None, space=None, forced_off=None):
    n = rig.ctx.n_steps
    return _hdr_dc.commit_charges(
        rig.planner, np.asarray(plan, dtype=float), (rig.ctx, *rig.tank),
        (np.broadcast_to(np.asarray(requirement, dtype=float), (n,)), np.full(n, ceiling)),
        forced_off, start_below, space)


def _hdr_under(plan, floor):
    """Charging steps under the floor that are not a charge's last step."""
    plan = np.asarray(plan, dtype=float)
    low = (plan > _HDR_RUNS_AT) & (plan < floor - 1e-9)
    last = np.r_[plan[1:] <= 0.0, True] & np.r_[False, plan[:-1] >= floor - 1e-9]
    return int(np.sum(low & ~last))


def _hdr_programs(fn, replace=None):
    """``fn()`` with the store program's plans recorded, or replaced."""
    seen, real = [], _hdr_dc._StoreProgram.plan

    def plan(self, may_start):
        out = real(self, may_start) if replace is None else replace(self, may_start)
        seen.append(None if out is None else np.array(out))
        return out

    _hdr_dc._StoreProgram.plan = plan
    try:
        return fn(), seen
    finally:
        _hdr_dc._StoreProgram.plan = real


# 1. The failing case, on the two goldens that price a start on an install
# that can duty-cycle. Each is solved as the tree solves it and with the
# planner handed no ChargeRuns (the uncommitted plan, what shipped before).
def _hdr_capture(name, committed):
    real, solve, seen = _hdr_om._charge_runs, _hdr_om.HeatPumpOptimizer.optimize, []
    if not committed:
        _hdr_om._charge_runs = lambda _opt, _running: None
    _hdr_om.HeatPumpOptimizer.optimize = lambda self, **kw: (seen.append(self), solve(self, **kw))[1]
    try:
        got = _hdr_golden.capture(name, _hdr_golden.SCENARIOS[name])
    finally:
        _hdr_om._charge_runs, _hdr_om.HeatPumpOptimizer.optimize = real, solve
    space, dhw = (np.asarray(got[k], dtype=float) for k in ("power_schedule", "dhw_power_schedule"))
    short = np.asarray(seen[-1]._dhw_requirement) - np.asarray(got["dhw_temp_trajectory"], dtype=float)[1:]
    return SimpleNamespace(
        dhw=dhw, low=_hdr_under(dhw, 1.0), short=float(np.max(short)),
        starts=_hdr_runs.start_count(space + dhw, 1.0), got=got)


_hdr_fix = {name: (_hdr_capture(name, True), _hdr_capture(name, False)) for name in ("cycling_cost", "everything_on")}
R.check(
    "acceptance: on an install that can duty-cycle, with a start priced, no shipped hot-water step lies "
    "between the running rule and the floor but a charge's last; the same solves with the planner handed "
    "no ChargeRuns ship such steps (the plan before this group, the control)",
    all(new.low == 0 and old.low > 0 for new, old in _hdr_fix.values()),
    f"{ {k: (new.low, old.low) for k, (new, old) in _hdr_fix.items()} }",
)
R.check(
    "the committed plans hold the tank no further under its floor than the uncommitted ones (0.05 K, the "
    "planners' tolerance), and the combined draw starts no more often",
    all(new.short <= max(old.short, 0.0) + 0.05 and new.starts <= old.starts + 1e-9 for new, old in _hdr_fix.values()),
    f"{ {k: (round(new.short, 3), round(old.short, 3), new.starts, old.starts) for k, (new, old) in _hdr_fix.items()} }",
)

# Null control: a solve that plans no runs hands the planner nothing, and a
# planner handed nothing returns its plan object untouched.
_hdr_free_opt = _hsr_opt(0.0, False, 1.1)
_hdr_none = _hdr_rig()
_hdr_none.planner.charge_runs = None
_hdr_trickle = np.zeros(_HDR_N)
_hdr_trickle[[6, 14, 22, 29]] = 0.6
R.check(
    "unengaged (no start priced, an install that can duty-cycle) the optimizer hands the planner no "
    "ChargeRuns, engaged it hands the start price the solve plans with (a clamped install configured "
    "at zero: the clamped default, never the raw configured zero), the running reading and the clamp; a "
    "planner handed none returns the plan it was given, the same object",
    _hdr_om._charge_runs(_hdr_free_opt, True) is None
    and _hdr_om._charge_runs(_hsr_opt(0.25, False, 1.1), True) == (0.25, True, False)
    and _hdr_om._charge_runs(_hsr_opt(0.0, True, 1.1), False)
    == (_hdr_om.CLAMPED_DEFAULT_START_PRICE, False, True)
    and _hdr_commit(_hdr_none, _hdr_trickle, 50.0) is _hdr_trickle,
    f"{_hdr_om._charge_runs(_hsr_opt(0.25, False, 1.1), True)}",
)

# 2a. Ruling b, the boolean. The tank sags under a 51 degC start temperature
# before each of the plan's four trickles. The program's first plan charges
# longer early, so the charge it opens later begins on a tank the pump would
# not start; that step is cleared and the program runs again.
_hdr_a = _hdr_rig(t0=51.2, draws=np.r_[np.zeros(8), np.full(24, 0.25)])
_hdr_a_below = np.full(_HDR_N, 51.0)
_hdr_a_out, _hdr_a_seen = _hdr_programs(lambda: _hdr_commit(_hdr_a, _hdr_trickle, 50.0, start_below=_hdr_a_below))
R.check(
    "ruling b: the store program is handed where the pump would start; a charge its own walk refuses "
    "clears that step and the program runs again, and what ships is the program's last plan, committed, "
    "in more than one round and fewer than STARTABLE_ROUNDS",
    1 < len(_hdr_a_seen) < _hdr_dc.STARTABLE_ROUNDS
    and np.array_equal(_hdr_a_out, _hdr_a_seen[-1])
    and not np.array_equal(_hdr_a_seen[0], _hdr_a_seen[-1])
    and _hdr_under(_hdr_a_out, 1.0) == 0 and bool(np.any(_hdr_a_out > 0.0))
    and _hdr_dc.charge_refusal(_hdr_a_out, _hdr_a_below, _hdr_a.temps, np.full(_HDR_N, -np.inf)) is None
    and _hdr_dc.charge_refusal(_hdr_a_seen[0], _hdr_a_below, _hdr_a.temps, np.full(_HDR_N, -np.inf))[0] == "start",
    f"rounds {len(_hdr_a_seen)}, shipped on {np.flatnonzero(_hdr_a_out > 0).tolist()}",
)
# With no start condition known every charge is taken to start (verdict
# item r7): the first plan ships, and drop_unstartable is never asked.
_hdr_a_free, _hdr_a_free_seen = _hdr_programs(lambda: _hdr_commit(_hdr_a, _hdr_trickle, 50.0))
R.check(
    "with no start condition known the program runs once and its plan ships (null of the rounds above)",
    len(_hdr_a_free_seen) == 1 and np.array_equal(_hdr_a_free, _hdr_a_free_seen[0])
    and _hdr_dc.charge_refusal(_hdr_a_seen[0], None, _hdr_a.temps, np.full(_HDR_N, -np.inf)) is None,
    f"{len(_hdr_a_free_seen)}",
)

# 2b. The start clause, called directly: a plan whose second charge opens on
# a tank at its start temperature.
_hdr_b_plan = np.zeros(8)
_hdr_b_plan[[1, 5]] = 2.0
_hdr_b_walk = np.array([49.0, 49.0, 52.0, 51.5, 51.2, 51.0, 54.0, 53.5, 53.0])
R.check(
    "the acceptance refuses a plan whose second charge opens at its start temperature on the supplied "
    "walk, at that step; one degree lower it passes",
    _hdr_dc.charge_refusal(_hdr_b_plan, np.full(8, 51.0), lambda _p: _hdr_b_walk, np.full(8, -np.inf)) == ("start", 5)
    and _hdr_dc.charge_refusal(_hdr_b_plan, np.full(8, 52.0), lambda _p: _hdr_b_walk, np.full(8, -np.inf)) is None,
    f"{_hdr_dc.charge_refusal(_hdr_b_plan, np.full(8, 51.0), lambda _p: _hdr_b_walk, np.full(8, -np.inf))}",
)

# 2c. The lifted plan passes through the acceptance too (design verdict
# point 1). The program is handed no feasible plan; raising the first
# trickle to the floor warms the second's opening step past its start
# temperature, so the uncommitted plan ships. Null: with the floor at 0.7 kW
# the lift is a quarter of that and the lifted plan ships.
_hdr_c_plan = np.zeros(_HDR_N)
_hdr_c_plan[[4, 16]] = 0.6


def _hdr_lifted(p_min, plan=_hdr_c_plan, requirement=45.0, t0=50.0, start_below=None):
    rig = _hdr_rig(t0=t0, p_min=p_min)
    walk = rig.temps(plan)
    below = np.full(_HDR_N, float(walk[16]) + 0.5) if start_below is None else start_below
    out = _hdr_programs(lambda: _hdr_commit(rig, plan, requirement, start_below=below), lambda *_a: None)[0]
    return out, rig, below


_hdr_c_out, _hdr_c_rig, _hdr_c_below = _hdr_lifted(1.0)
_hdr_c_null = _hdr_lifted(0.7)[0]
_hdr_c_lift = np.where(_hdr_c_plan > 0.0, 1.0, 0.0)
R.check(
    "the lifted plan ships only through the acceptance: where raising a charge to the floor leaves a "
    "later one unstartable the uncommitted plan ships, the same object; with a floor the lift does not "
    "carry that far the lifted plan ships",
    _hdr_c_out is _hdr_c_plan
    and _hdr_dc.charge_refusal(_hdr_c_lift, _hdr_c_below, _hdr_c_rig.temps, np.full(_HDR_N, -np.inf)) == ("start", 16)
    and np.array_equal(_hdr_c_null, np.where(_hdr_c_plan > 0.0, 0.7, 0.0)),
    f"{np.round(_hdr_c_null[_hdr_c_null > 0], 2)}",
)

# 2d. A charge at the first step (#3863's start rule, dhw_start): the commit
# judges it as the floor repair does. On a tank at its start temperature it
# starts only while a charge is under way (ThermalState.dhw_charge_under_way);
# commit_charges hands that reading to the acceptance and to the program's
# start mask. Null: under way, the same charge passes. Called without the
# reading, both take a charge to be under way, as dhw_start's functions do.
_hdr_d0_plan = np.zeros(8)
_hdr_d0_plan[0] = 2.0
_hdr_d0_walk = np.array([52.0, 54.0, 53.8, 53.6, 53.4, 53.2, 53.0, 52.8, 52.6])
_hdr_d0 = [
    _hdr_dc.charge_refusal(_hdr_d0_plan, np.full(8, 51.0), lambda _p: _hdr_d0_walk, np.full(8, -np.inf), running)
    for running in (False, True)
] + [_hdr_dc.charge_refusal(_hdr_d0_plan, np.full(8, 51.0), lambda _p: _hdr_d0_walk, np.full(8, -np.inf))]
_hdr_d0_rig = _hdr_rig(t0=52.0)
_hdr_d0_seen = []
_hdr_d0_kept = (_hdr_dc.charge_refusal, _hdr_dc.startable_steps)
_hdr_dc.charge_refusal = lambda *a: _hdr_d0_seen.append(("refusal", a[4:])) or _hdr_d0_kept[0](*a)
_hdr_dc.startable_steps = lambda *a: _hdr_d0_seen.append(("mask", a[3:])) or _hdr_d0_kept[1](*a)
try:
    for _hdr_d0_running in ((False,), (True,), ()):
        _hdr_d0_seen.append(("run", _hdr_d0_running))
        _hdr_dc.commit_charges(
            _hdr_d0_rig.planner, np.where(np.arange(_HDR_N) < 2, 0.6, 0.0), (_hdr_d0_rig.ctx, *_hdr_d0_rig.tank),
            (np.full(_HDR_N, 45.0), np.full(_HDR_N, 55.0)), None, np.full(_HDR_N, 51.0), None, *_hdr_d0_running)
finally:
    _hdr_dc.charge_refusal, _hdr_dc.startable_steps = _hdr_d0_kept
R.check(
    "a charge at the first step on a tank at its start temperature is refused for its start unless a "
    "charge is under way, and the commit hands that reading to the acceptance and the program's start mask",
    _hdr_d0 == [("start", 0), None, None]
    and set(_hdr_d0_seen[_hdr_d0_seen.index(("run", (False,))) + 1 : _hdr_d0_seen.index(("run", (True,)))])
    == {("refusal", (False,)), ("mask", (False,))}
    and set(_hdr_d0_seen[_hdr_d0_seen.index(("run", (True,))) + 1 :]) - {("run", ())}
    == {("refusal", (True,)), ("mask", (True,))},
    f"{_hdr_d0}, {sorted(set(_hdr_d0_seen))}",
)

# 2d, through the planner. The solve hands commit_charges the state's
# dhw_charge_under_way. With the compressor running the store program
# enters on a run and places step 0 as a continuation. So only that reading
# refuses a charge the pump would not start. The case: everything_on,
# engaged (a start priced), compressor running, tank at 52 degC over a 3 K
# hysteresis. With no charge under way step 0 is off. The null, the same
# solve under way, keeps the step-0 charge.
def _hdr_p0_capture(under_way):
    kept, kept_runs, runs = _hdr_om.HeatPumpOptimizer.optimize, _hdr_om._charge_runs, []

    def solve(self, *, inputs):
        state = _hdr_with(
            inputs.state, dhw_charge_under_way=under_way, dhw_start_hysteresis_k=3.0, dhw_temperature=52.0)
        return kept(self, inputs=_hdr_with(inputs, state=state, compressor_running=True))

    _hdr_om.HeatPumpOptimizer.optimize = solve
    _hdr_om._charge_runs = lambda opt, running: (runs.append(kept_runs(opt, running)), runs[-1])[1]
    try:
        got = _hdr_golden.capture("everything_on", _hdr_golden.SCENARIOS["everything_on"])
    finally:
        _hdr_om.HeatPumpOptimizer.optimize, _hdr_om._charge_runs = kept, kept_runs
    return float(np.asarray(got["dhw_power_schedule"], dtype=float)[0]), runs


_hdr_p0 = {under_way: _hdr_p0_capture(under_way) for under_way in (False, True)}
R.check(
    "an engaged solve with the compressor running and the tank at its start temperature ships no "
    "hot-water charge at step 0 unless a charge is under way; under way, the same solve keeps it",
    _hdr_p0[False][0] == 0.0 and _hdr_p0[True][0] > _HDR_RUNS_AT
    and all(runs and all(r is not None and r.running for r in runs) for _p, runs in _hdr_p0.values()),
    f"{ {k: (round(p, 3), runs) for k, (p, runs) in _hdr_p0.items()} }",
)

# 2d. The shortfall clause, cycling_cost's shape: two trickles fill the tank
# to its ceiling. Lifted, the first leaves the second no room, the rating
# clamp cuts it under a runnable block and zeroes it, and the tank ends
# under the floor the uncommitted plan held.
_hdr_d_plan = np.zeros(_HDR_N)
_hdr_d_plan[[4, 5]] = 0.6
_hdr_d_rig = _hdr_rig(t0=52.6)
_hdr_d_req = np.where(np.arange(_HDR_N) >= 5, 54.5, 45.0)
_hdr_d_out = _hdr_programs(lambda: _hdr_commit(_hdr_d_rig, _hdr_d_plan, _hdr_d_req), lambda *_a: None)[0]
_hdr_d_lift = _hdr_d_rig.planner._ctx_clamp(
    _hdr_d_rig.ctx, 52.6, _hdr_d_rig.tank[1], np.full(_HDR_N, 55.0), np.where(_hdr_d_plan > 0.0, 1.0, 0.0))
_hdr_d_held = np.minimum(_hdr_d_req, _hdr_d_rig.temps(_hdr_d_plan)[1:])
R.check(
    "the acceptance refuses a lifted plan whose clamped tail leaves the tank under a floor the "
    "uncommitted plan held, and the uncommitted plan ships; against no floor the same plan passes",
    _hdr_d_out is _hdr_d_plan
    and _hdr_d_lift[5] == 0.0 and _hdr_d_lift[4] == 1.0
    and _hdr_dc.charge_refusal(_hdr_d_lift, None, _hdr_d_rig.temps, _hdr_d_held) == ("floor", 5)
    and _hdr_dc.charge_refusal(_hdr_d_lift, None, _hdr_d_rig.temps, np.full(_HDR_N, -np.inf)) is None,
    f"{_hdr_dc.charge_refusal(_hdr_d_lift, None, _hdr_d_rig.temps, _hdr_d_held)}, "
    f"worst gap {float(np.max(_hdr_d_held - _hdr_d_rig.temps(_hdr_d_lift)[1:])):.3f} K",
)

# 3. The kernel both programs call (runs.advance, runs.read_back), driven
# here on an affine store with hard bounds and two charging levels, against
# an exhaustive search over every on/off/level sequence of nine steps. The
# kernel's cost is read off its own read-back, so the action index is
# pinned with it. Null: the search with the bounds ignored.
def _hdr_small(seed, cells=800, bounds=True):
    rng = np.random.default_rng(seed)
    n, heats, decay, top = 9, (1.0, 2.5), 0.97, 20.0
    price, drift = rng.uniform(0.5, 2.0, n), rng.uniform(-1.5, -0.2, n)
    floors, ceiling = rng.uniform(2.0, 6.0, n), float(rng.uniform(9.0, 13.0))
    start, first = float(rng.choice([0.0, 0.7])), float(rng.uniform(6.0, 9.0))
    width = top / cells

    def place(k):
        def rule(v, _charged):
            j = np.rint(v / width).astype(np.int64)
            inside = (v >= floors[k]) & (v <= ceiling) & (j >= 0) & (j <= cells)
            return np.clip(j, 0, cells), np.where(inside, 0.0, np.inf)
        return rule

    def actions(k):
        return ([lambda v, _r, h=h: (decay * v + drift[k] + h, price[k] * h) for h in heats],
                [lambda v, _r: (decay * v + drift[k], 0.0)])

    cost = np.full((2, cells + 1), np.inf)
    val = np.zeros_like(cost)
    cost[1, int(round(first / width))], val[1, int(round(first / width))] = 0.0, first
    trail = []
    for k in range(n):
        cost, val, back = _hdr_runs.advance(cost, val, _hdr_runs.state_moves(1, 1, np.nan), actions(k), start, place(k), 1)
        trail.append(back)
    grid = np.indices((3,) * n).reshape(n, -1).T  # 0 off, 1 and 2 the levels
    v, paid, ok, was = np.full(len(grid), first), np.zeros(len(grid)), np.ones(len(grid), dtype=bool), np.zeros(len(grid), dtype=bool)
    for k in range(n):
        on = grid[:, k] > 0
        heat = np.where(on, np.take(heats, np.maximum(grid[:, k] - 1, 0)), 0.0)
        v = decay * v + drift[k] + heat
        paid += price[k] * heat + start * (on & ~was)
        ok &= (v >= floors[k]) & (v <= ceiling) if bounds else True
        was = on
    best = float(np.min(np.where(ok, paid, np.inf)))
    if not np.isfinite(cost).any():
        return best, np.inf, np.inf
    mask, action = _hdr_runs.read_back(trail, cost, 1)
    replay = sum(price[k] * heats[action[k]] for k in range(n) if mask[k]) + start * int(np.sum(mask & ~np.r_[False, mask[:-1]]))
    return best, float(np.min(cost)), float(replay)


_hdr_k = [_hdr_small(s) for s in range(60)]
_hdr_k_null = [_hdr_small(s, bounds=False) for s in range(60)]
_hdr_k_same = sum(abs(b - c) <= 1e-9 and abs(c - r) <= 1e-9 for b, c, r in _hdr_k if np.isfinite(b))
_hdr_k_live = sum(bool(np.isfinite(b)) for b, _c, _r in _hdr_k)
R.check(
    "the generalised kernel's cost equals an exhaustive search's on every feasible nine-step case with "
    "two levels and hard bounds at 800 cells, and the cost of the path its read-back returns (mask and "
    "action index) is that cost; the kernel never beats the search, and declares no plan only where the "
    "search finds none",
    _hdr_k_live >= 30 and _hdr_k_same == _hdr_k_live
    and all(c >= b - 1e-9 for b, c, _r in _hdr_k)
    and all(np.isfinite(c) == np.isfinite(b) for b, c, _r in _hdr_k),
    f"{_hdr_k_same} of {_hdr_k_live} feasible, of 60",
)
R.check(
    "null control: a search that ignores the bounds finds a cheaper plan than the kernel in most cases, "
    "so the agreement above is the bounds' and not the search's",
    sum(b < c - 1e-9 for b, c, _r in _hdr_k_null) >= 40,
    f"{sum(b < c - 1e-9 for b, c, _r in _hdr_k_null)} of 60",
)
R.check(
    "the move rule begins no run on a free step it is told the pump would not start, and still does on "
    "a forced-on step; told nothing it is the rule commit always had",
    not any(s for _a, _b, s in _hdr_runs.state_moves(2, 2, np.nan, False))
    and any(s for _a, _b, s in _hdr_runs.state_moves(2, 2, 1.0, False))
    and _hdr_runs.state_moves(2, 2, np.nan) == _hdr_runs.state_moves(2, 2, np.nan, True)
    and sum(s for _a, _b, s in _hdr_runs.state_moves(2, 2, np.nan)) == 1,
    f"{_hdr_runs.state_moves(2, 2, np.nan, False)}",
)

# 4. Two levels (the contributor's forward-carry). Three trickles hold a
# 51.5 degC floor late in the horizon, the steps before them dear. Two
# steps at the floor hold it for less than a fill to the ceiling does, and
# a whole step at the run power would pass the ceiling. Without the floor level the fill ships, dearer.
_hdr_l_plan = np.zeros(_HDR_N)
_hdr_l_plan[[17, 18, 19]] = 0.6
_hdr_l_req = np.where(np.arange(_HDR_N) >= 19, 51.5, 45.0)
_hdr_l_prices = np.where(np.arange(_HDR_N) < 16, 3.0, 1.0)  # dear early: no fill while the tank is warm


def _hdr_levels(floor_level):
    real = _hdr_dc._StoreProgram.__init__

    def init(self, *a, **k):
        real(self, *a, **k)
        if not floor_level:
            self.levels = self.levels[-1:]

    _hdr_dc._StoreProgram.__init__ = init
    try:
        return _hdr_commit(_hdr_rig(prices=_hdr_l_prices), _hdr_l_plan, _hdr_l_req)
    finally:
        _hdr_dc._StoreProgram.__init__ = real


_hdr_l_two, _hdr_l_one = _hdr_levels(True), _hdr_levels(False)
R.check(
    "a second level at the floor: the long charge at the floor ships where it is the cheaper one (every "
    "step at the floor, more than one step), and with the floor level taken from the program the plan "
    "that ships buys more energy",
    np.all(_hdr_l_two[_hdr_l_two > 0] == 1.0) and int(np.sum(_hdr_l_two > 0)) > 1
    and float(np.sum(_hdr_l_one)) > float(np.sum(_hdr_l_two)) + 0.5 and _hdr_under(_hdr_l_one, 1.0) == 0,
    f"kW-steps {float(np.sum(_hdr_l_two)):.2f} with the floor level, {float(np.sum(_hdr_l_one)):.2f} without",
)

# 5. A start priced as one start, on the combined draw. Two candidates, the
# same in both arms: the program's (replaced here by a fixed late charge,
# less energy) and the lifted plan, whose charge follows a space run.
_hdr_p_plan = np.zeros(_HDR_N)
_hdr_p_plan[[12, 13]] = 0.6
_hdr_p_late = np.zeros(_HDR_N)
_hdr_p_late[20] = 1.0
_hdr_p_space = np.zeros(_HDR_N)
_hdr_p_space[8:12] = 2.0
_hdr_p_req = np.where(np.arange(_HDR_N) >= 24, 49.4, 45.0)


def _hdr_priced(space, start=2.0, replace=lambda *_a: _hdr_p_late.copy()):
    return _hdr_programs(lambda: _hdr_commit(_hdr_rig(start=start), _hdr_p_plan, _hdr_p_req, space=space), replace)[0]


_hdr_p_beside, _hdr_p_alone, _hdr_p_free = _hdr_priced(_hdr_p_space), _hdr_priced(None), _hdr_priced(_hdr_p_space, 0.0)
R.check(
    "the commit ranks its candidates by energy plus the starts of the combined draw: beside a space run "
    "the charge that follows it ships though it buys more energy (no start of its own), with no space "
    "plan the cheaper late charge ships (each is one start), and with no start priced the cheaper ships "
    "beside the space run too",
    np.array_equal(_hdr_p_beside, np.where(_hdr_p_plan > 0, 1.0, 0.0))
    and np.array_equal(_hdr_p_alone, _hdr_p_late) and np.array_equal(_hdr_p_free, _hdr_p_late)
    and _hdr_runs.start_count(_hdr_p_space + _hdr_p_beside, 1.0) == _hdr_runs.start_count(_hdr_p_space, 1.0) == 1.0,
    f"{np.flatnonzero(_hdr_p_beside > 0).tolist()} {np.flatnonzero(_hdr_p_alone > 0).tolist()}",
)
# The program's own start price (design verdict item r11): what a start
# pays inside the program is the share the space plan's step before leaves.
_hdr_p_own = _hdr_priced(_hdr_p_space, replace=None)
_hdr_p_own_alone = _hdr_priced(None, replace=None)
R.check(
    "the store program prices a start by the share of it the space plan's step before leaves open: "
    "beside a space run its charge begins inside or straight after the run and adds no start to the "
    "combined draw; with no space plan it stays on the plan's own steps",
    _hdr_runs.start_count(_hdr_p_space + _hdr_p_own, 1.0) == 1.0
    and 9 <= int(np.flatnonzero(_hdr_p_own > 0)[0]) <= 12
    and set(np.flatnonzero(_hdr_p_own_alone > 0).tolist()) <= {12, 13}
    and _hdr_runs.start_count(_hdr_p_own_alone, 1.0) == 1.0,
    f"{np.flatnonzero(_hdr_p_own > 0).tolist()} {np.flatnonzero(_hdr_p_own_alone > 0).tolist()}",
)

# 8. Program cases (the contributor's). A floor at step 8 and a dearer
# price there: the charge runs step 8 at the floor and fills the tank in
# step 9, under the floor, ending inside it (the tail).
_hdr_t_plan = np.zeros(_HDR_N)
_hdr_t_plan[[7, 8, 9]] = 0.6
_hdr_t_req = np.where(np.arange(_HDR_N) == 9, 54.85, np.where(np.arange(_HDR_N) == 8, 52.9, 45.0))
_hdr_t_prices = np.where(np.arange(_HDR_N) == 9, 0.5, 1.0)
_hdr_t = {
    clamped: _hdr_commit(
        _hdr_rig(clamped=clamped, t0=51.55, prices=_hdr_t_prices), _hdr_t_plan, _hdr_t_req)
    for clamped in (False, True)
}
R.check(
    "the tail: on an install that can end a run at any moment a charge that would pass the ceiling ends "
    "inside its last step, under the floor, after a step at the floor; an install that cannot ships no "
    "step under the floor for the same tank",
    _hdr_t[False][8] == 1.0 and 0.6 <= _hdr_t[False][9] < 1.0 and _hdr_t[False][10] == 0.0
    and _hdr_under(_hdr_t[False], 1.0) == 0
    and bool(np.any(_hdr_t[True] > 0.0)) and float(np.min(_hdr_t[True][_hdr_t[True] > 0.0])) >= 1.0,
    f"{np.round(_hdr_t[False][6:11], 3)} {np.round(_hdr_t[True][6:11], 3)}",
)
_hdr_f_off = np.zeros(_HDR_N, dtype=bool)
_hdr_f_off[[17, 18]] = True
_hdr_f_plan = np.zeros(_HDR_N)
_hdr_f_plan[[14, 15]] = 0.9
_hdr_f_out = _hdr_commit(_hdr_rig(prices=_hdr_l_prices), _hdr_f_plan, _hdr_l_req, forced_off=_hdr_f_off)
_hdr_f_free = _hdr_commit(_hdr_rig(prices=_hdr_l_prices), _hdr_f_plan, _hdr_l_req)
R.check(
    "a forced-off step stays off in the committed plan; the same tank with none forced charges on one "
    "of those steps (the control)",
    bool(np.any(_hdr_f_out > 0.0)) and not np.any(_hdr_f_out[_hdr_f_off] > 0.0) and bool(np.any(_hdr_f_free[_hdr_f_off] > 0.0)),
    f"{np.flatnonzero(_hdr_f_out > 0).tolist()} {np.flatnonzero(_hdr_f_free > 0).tolist()}",
)
_hdr_5_n = 96
_hdr_5_plan = np.zeros(_hdr_5_n)
_hdr_5_plan[[20, 40, 60, 80]] = 1.8
_hdr_5_rig = _hdr_rig(n=_hdr_5_n, dt=1.0 / 12.0, draws=np.full(_hdr_5_n, 0.4))
_hdr_5_out = _hdr_dc.commit_charges(
    _hdr_5_rig.planner, _hdr_5_plan, (_hdr_5_rig.ctx, *_hdr_5_rig.tank),
    (np.minimum(48.5, _hdr_5_rig.temps(_hdr_5_plan)[1:]), np.full(_hdr_5_n, 55.0)), None, None, None)
_hdr_5_on = _hdr_5_out > 0.0
_hdr_5_runs = [len(g) for g in "".join("1" if v else "0" for v in _hdr_5_on).split("0") if g]
_hdr_5_gaps = [len(g) for g in "".join("1" if v else "0" for v in _hdr_5_on).strip("0").split("1") if g]
R.check(
    "at a 5-minute step every committed charge and every pause between two is at least the two steps "
    "MIN_RUN and MIN_PAUSE cover, where the uncommitted plan's charges were one step each",
    len(_hdr_5_runs) >= 1 and min(_hdr_5_runs) >= 2 and (not _hdr_5_gaps or min(_hdr_5_gaps) >= 2)
    and not np.array_equal(_hdr_5_out, _hdr_5_plan),
    f"runs {_hdr_5_runs}, pauses {_hdr_5_gaps}",
)
# Nothing to commit: a plan that already runs, with no start priced, ships
# as it is (design verdict item r9: the rule that ships the uncommitted plan
# is this one, not the ranking).
_hdr_r_plan = np.zeros(_HDR_N)
_hdr_r_plan[[17, 18]] = 1.4
_hdr_r_seen = _hdr_programs(lambda: (
    _hdr_commit(_hdr_rig(start=0.0), _hdr_r_plan, _hdr_l_req) is _hdr_r_plan,
    _hdr_commit(_hdr_rig(start=0.0), _hdr_l_plan, _hdr_l_req) is _hdr_l_plan,
    _hdr_commit(_hdr_rig(start=0.5), _hdr_r_plan, _hdr_l_req) is _hdr_r_plan))
R.check(
    "with no start priced a plan whose charges already run ships as it is, the same object, and the "
    "program is not asked; one with a step under the floor, or with a start priced, is committed",
    _hdr_r_seen[0][0] is True and _hdr_r_seen[0][1] is False and len(_hdr_r_seen[1]) == 2,
    f"{_hdr_r_seen[0]}, program calls {len(_hdr_r_seen[1])}",
)
R.check(
    "charges_run: a step under the floor is a charge that runs only as the last step of a charge whose "
    "step before ran at the floor or above, and only where a run may end inside a step",
    _hdr_dc.charges_run(np.array([0.0, 1.0, 0.7, 0.0]), 1.0, True)
    and not _hdr_dc.charges_run(np.array([0.0, 1.0, 0.7, 0.0]), 1.0, False)
    and not _hdr_dc.charges_run(np.array([0.0, 1.0, 0.7, 1.0]), 1.0, True)
    and not _hdr_dc.charges_run(np.array([0.0, 0.7, 0.0, 0.0]), 1.0, True)
    and not _hdr_dc.charges_run(np.array([0.0, 0.8, 0.7, 0.0]), 1.0, True)
    and _hdr_dc.charges_run(np.array([1.0, 0.7]), 1.0, True)
    and _hdr_dc.charges_run(np.array([0.0, 1.0, 3.0, 0.0]), 1.0, False),
    "",
)


# The external-heat and peak-guard suppression runs after the commit point
# (design verdict item r3): on a solve that plans runs it takes a committed
# charge whole or leaves it whole.
_hdr_s_plan = np.array([0.0, 1.0, 1.0, 0.7, 0.0, 1.0, 1.0, 0.0, 0.0, 2.0, 0.0, 0.0])
_hdr_s_mask = np.array([True, True, True, False, False, True, True, True, False, False, False, False])
_hdr_s_kept = _hdr_dc.whole_charges(_hdr_dc.ChargeRuns(0.5, False, False), _hdr_s_plan, _hdr_s_mask)
_hdr_s_left = np.where(_hdr_s_kept, 0.0, _hdr_s_plan)
R.check(
    "a suppression takes a committed charge whole or leaves it whole: the charge it would cut before its "
    "tail stays (no lone step under the floor), the one it covers goes, and the steps outside any "
    "charge stay suppressed; on a solve that plans no runs the mask is returned as it is, which leaves "
    "the tail alone (the control)",
    np.array_equal(_hdr_s_left, [0.0, 1.0, 1.0, 0.7, 0.0, 0.0, 0.0, 0.0, 0.0, 2.0, 0.0, 0.0])
    and _hdr_dc.charges_run(_hdr_s_left, 1.0, True)
    and bool(_hdr_s_kept[0] and _hdr_s_kept[7])
    and _hdr_dc.whole_charges(None, _hdr_s_plan, _hdr_s_mask) is _hdr_s_mask
    and not _hdr_dc.charges_run(np.where(_hdr_s_mask, 0.0, _hdr_s_plan), 1.0, True),
    f"{_hdr_s_left}",
)

# The constants and the boundaries a mutant moved without a check failing.
# The grid, the table spacing and the margin are design choices (the
# contributor's spike on one install): pinned by value, so a change is a
# decision and not a drift. The two tolerances are the planners' 0.05 K.
R.check(
    "the store program's grid is 0.25 K, its COP table 1 K and its margin 0.02 K, and the commit's "
    "tolerance is the planner's 0.05 K (design choices, pinned by value)",
    (_hdr_dc._STORE_GRID_K, _hdr_dc._COP_KNOT_K, _hdr_dc._STORE_MARGIN_K) == (0.25, 1.0, 0.02)
    and _hdr_dc.SHORTFALL_K == 0.05,
    f"{_hdr_dc._STORE_GRID_K} {_hdr_dc._COP_KNOT_K} {_hdr_dc._STORE_MARGIN_K} {_hdr_dc.SHORTFALL_K}",
)
_hdr_e_held = np.full(8, 50.05)
_hdr_e_edge = _hdr_e_held - _hdr_dc.SHORTFALL_K
R.check(
    "the acceptance's floor clause passes a walk exactly the tolerance under the floor and refuses the "
    "next float down",
    _hdr_dc.charge_refusal(_hdr_b_plan, None, lambda _p: np.r_[50.0, _hdr_e_edge], _hdr_e_held) is None
    and _hdr_dc.charge_refusal(
        _hdr_b_plan, None, lambda _p: np.r_[50.0, np.nextafter(_hdr_e_edge, 0.0)], _hdr_e_held) == ("floor", 0),
    "",
)
# What a start pays inside the program, read off the program itself.
_hdr_q_space = np.r_[np.zeros(4), np.full(4, 2.0), np.full(4, 0.5), np.zeros(_HDR_N - 12)]


def _hdr_start_price(running, space=_hdr_q_space):
    rig = _hdr_rig(start=2.0, running=running)
    return _hdr_dc._StoreProgram(
        rig.planner, rig.ctx, _hdr_p_plan, rig.tank, (np.full(_HDR_N, 45.0), np.full(_HDR_N, 55.0)), None, space,
    ).start_price


R.check(
    "the program's start price is the start cost less the share of a start the space plan's step before "
    "carries: all of it after an idle step, none after a step at the floor or above, half after half the "
    "floor, and none on the first step while the compressor runs",
    np.array_equal(_hdr_start_price(False)[[0, 4, 5, 8, 9, 12, 13]], [2.0, 2.0, 0.0, 0.0, 1.0, 1.0, 2.0])
    and _hdr_start_price(True)[0] == 0.0 and _hdr_start_price(True)[1] == 2.0,
    f"{_hdr_start_price(False)[:14]}",
)
_hdr_cap_rig = _hdr_rig(start=2.0)
_hdr_cap_rig.planner.model.params.pump_max_outlet_c = 55.0  # R11-OWNER-TWO-TANK-COUPLING-COP: knee 45 C at the 10 K prior
_hdr_cap_rig.planner.model.params.charge_offset_dhw_k = 10.0
_hdr_cap = _hdr_dc._StoreProgram(_hdr_cap_rig.planner, _hdr_cap_rig.ctx, _hdr_p_plan, _hdr_cap_rig.tank,
                                 (np.full(_HDR_N, 45.0), np.full(_HDR_N, 55.0)), None, _hdr_q_space)
_hdr_cap_r = [float(_hdr_cap._rise(0, t, 4.8)) for t in (40.0, 50.0, 55.0)]
R.check(
    "R11-OWNER-TWO-TANK-COUPLING-COP: the store program's step rises through the charging law: full below "
    "the knee, tapered past it, nothing at the pump's ceiling",
    _hdr_cap_r[0] > _hdr_cap_r[1] > 0.0 == _hdr_cap_r[2],
    f"{_hdr_cap_r}",
)
# A tank that starts over its ceiling coasts: the ceiling binds a charging
# step only. A fill needs room: a tank already at its mark is not filled.
_hdr_h_plan = np.zeros(_HDR_N)
_hdr_h_plan[[26, 27]] = 0.6
_hdr_h_rig = _hdr_rig(t0=56.0, draws=np.full(_HDR_N, 0.5))
_hdr_h_out, _hdr_h_seen = _hdr_programs(lambda: _hdr_commit(
    _hdr_h_rig, _hdr_h_plan, np.minimum(49.0, _hdr_h_rig.temps(_hdr_h_plan)[1:])))
_hdr_h_prog = _hdr_dc._StoreProgram(
    _hdr_h_rig.planner, _hdr_h_rig.ctx, _hdr_h_plan, _hdr_h_rig.tank,
    (np.full(_HDR_N, 45.0), np.full(_HDR_N, 55.0)), None, np.zeros(_HDR_N))
_hdr_h_mark = np.array([(55.0 - _hdr_dc._STORE_MARGIN_K - _hdr_h_rig.ctx.tank_decay[1]
                         + 0.5 * 0.25 / _hdr_h_rig.ctx.c_dhw) / _hdr_h_rig.ctx.tank_decay[0]])
R.check(
    "a store that begins over its ceiling pauses there and the program still finds its plan (the ceiling "
    "binds charging arrivals only); a tank that coasts onto its mark has no room and is not filled, one "
    "a kelvin under is",
    _hdr_h_seen[0] is not None and np.array_equal(_hdr_h_out, _hdr_h_seen[-1]) and _hdr_under(_hdr_h_out, 1.0) == 0
    and abs(float(_hdr_h_rig.ctx.coast(_hdr_h_rig.tank[1], 0, _hdr_h_mark)[0]) - (55.0 - _hdr_dc._STORE_MARGIN_K)) < 1e-9
    and not bool(_hdr_h_prog._to_ceiling(0, _hdr_h_mark + 1e-6)[1][0])
    and bool(_hdr_h_prog._to_ceiling(0, _hdr_h_mark - 1.0)[1][0]),
    f"{np.flatnonzero(_hdr_h_out > 0).tolist()}",
)
# The kernel hands an action whether the cells it leaves were running, and
# the cell rule whether the arrival is in a run: one step from a pause.
_hdr_g_cost = np.array([[np.inf], [0.0]])
_hdr_g = _hdr_runs.advance(
    _hdr_g_cost, np.zeros((2, 1)), _hdr_runs.state_moves(1, 1, np.nan),
    ([lambda v, ran: (v, np.inf if ran else 1.0)], [lambda v, ran: (v, 5.0 if ran else 2.0)]), 0.0,
    lambda v, charged: (np.zeros(v.size, dtype=np.int64), np.full(v.size, 10.0 if charged else 20.0)), 1)[0]
R.check(
    "from a pause the kernel tells a running and a pausing action their cells were not running, and "
    "tells the cell rule which arrival is in a run",
    _hdr_g[0, 0] == 11.0 and _hdr_g[1, 0] == 22.0,
    f"{_hdr_g.ravel()}",
)
# Run and pause lengths are two numbers: with a 30-minute shortest pause at
# a 15-minute step, a charge may be one step and no pause between two is.
_hdr_m_real = _hdr_runs.MIN_PAUSE
_hdr_runs.MIN_PAUSE = timedelta(minutes=30)
try:
    _hdr_m_rig = _hdr_rig(draws=np.full(_HDR_N, 0.9), running=True)
    _hdr_m_plan = np.where(np.arange(_HDR_N) % 2 == 1, 0.8, 0.0)
    _hdr_m_out = _hdr_commit(_hdr_m_rig, _hdr_m_plan, np.minimum(47.0, _hdr_m_rig.temps(_hdr_m_plan)[1:]))
finally:
    _hdr_runs.MIN_PAUSE = _hdr_m_real
_hdr_m_on = "".join("1" if v else "0" for v in _hdr_m_out > 0.0)
R.check(
    "the shortest run and the shortest pause are held apart: with a two-step pause at a one-step run, "
    "every pause between two committed charges is two steps or more, the plan charges on its first step "
    "(the compressor runs, so that is no start and waits for no pause), and its charges hold the floors",
    not np.array_equal(_hdr_m_out, _hdr_m_plan) and "101" not in _hdr_m_on and _hdr_m_on[0] == "1"
    and _hdr_under(_hdr_m_out, 1.0) == 0
    and _hdr_dc.charge_refusal(
        _hdr_m_out, None, _hdr_m_rig.temps, np.minimum(47.0, _hdr_m_rig.temps(_hdr_m_plan)[1:])) is None,
    _hdr_m_on,
)
# The program enters on a run while the compressor runs: a tank that must be
# charged on the first step is held where the pump would not start a charge
# then, and is not from a pause. Asked with every start allowed, both hold
# it, so the entry alone decides.
_hdr_y_draws = np.r_[3.0, np.zeros(_HDR_N - 1)]
_hdr_y_blocked = np.r_[False, np.ones(_HDR_N - 1, dtype=bool)]


def _hdr_entry(running, may_start):
    rig = _hdr_rig(running=running, t0=46.0, draws=_hdr_y_draws)
    return _hdr_dc._StoreProgram(
        rig.planner, rig.ctx, np.zeros(_HDR_N), rig.tank, (np.full(_HDR_N, 45.0), np.full(_HDR_N, 55.0)), None,
        np.zeros(_HDR_N),
    ).plan(may_start.copy())


_hdr_y_run, _hdr_y_pause = _hdr_entry(True, _hdr_y_blocked), _hdr_entry(False, _hdr_y_blocked)
_hdr_y_free = [_hdr_entry(r, np.ones(_HDR_N, dtype=bool)) for r in (True, False)]
R.check(
    "while the compressor runs the store program enters on a run: a tank the first step's draw takes "
    "under its floor is charged on that step where the pump would start no charge there, and from a "
    "pause the same program has no plan; with every start allowed both enter to the same plan",
    _hdr_y_run is not None and _hdr_y_run[0] > 0.0 and _hdr_y_pause is None
    and all(p is not None and p[0] > 0.0 for p in _hdr_y_free) and np.array_equal(*_hdr_y_free)
    and np.array_equal(_hdr_y_run, _hdr_y_free[0]),
    f"{None if _hdr_y_run is None else np.round(_hdr_y_run[:4], 2)} {_hdr_y_pause is None}",
)
# The program says so where no mask keeps the store in bounds. A program
# plan refused for anything but a start is not asked for again. A plan
# the rating leaves with a step under the floor inside a charge is refused.
_hdr_n_prog = _hdr_dc._StoreProgram(
    _hdr_h_rig.planner, _hdr_h_rig.ctx, _hdr_h_plan, (50.0, np.zeros(_HDR_N)),
    (np.full(_HDR_N, 70.0), np.full(_HDR_N, 55.0)), None, np.zeros(_HDR_N))
_hdr_n_low = np.zeros(_HDR_N)
_hdr_n_low[[17, 18, 19]] = [1.0, 0.7, 1.0]
_hdr_n_out, _hdr_n_seen = _hdr_programs(
    lambda: _hdr_commit(_hdr_rig(start=0.0), _hdr_l_plan, _hdr_l_req, start_below=np.full(_HDR_N, 80.0)),
    lambda *_a: _hdr_n_low.copy())
_hdr_n_cold, _hdr_n_cold_seen = _hdr_programs(
    lambda: _hdr_commit(_hdr_rig(), _hdr_l_plan, _hdr_l_req, start_below=np.full(_HDR_N, 80.0)),
    lambda *_a: np.zeros(_HDR_N))
R.check(
    "the store program returns no plan where a floor is over the ceiling; a program plan with a step "
    "under the floor inside a charge does not ship though it is the cheapest and holds every floor, and "
    "neither it nor one refused for a floor is asked for a second time",
    _hdr_n_prog.plan(np.ones(_HDR_N, dtype=bool)) is None
    and _hdr_dc.charge_refusal(_hdr_n_low, None, _hdr_rig().temps, np.minimum(_hdr_l_req, _hdr_rig().temps(_hdr_l_plan)[1:])) is None
    and float(np.sum(_hdr_n_low)) < float(np.sum(_hdr_n_out)) and not np.array_equal(_hdr_n_out, _hdr_n_low)
    and len(_hdr_n_seen) == 1 and len(_hdr_n_cold_seen) == 1 and bool(np.any(_hdr_n_cold > 0.0)),
    f"{len(_hdr_n_seen)} {len(_hdr_n_cold_seen)} {np.round(_hdr_n_out[_hdr_n_out > 0], 2)}",
)
# A pump whose run power is its floor still commits: one level.
_hdr_o_out = _hdr_commit(_hdr_rig(p_run=1.0), _hdr_l_plan, _hdr_l_req)
_hdr_o_none = _hdr_commit(_hdr_rig(p_run=0.9), _hdr_l_plan, _hdr_l_req)
R.check(
    "a run power equal to the floor commits at that one level; a run power under the floor ships the "
    "plan as it is, the same object",
    bool(np.any(_hdr_o_out > 0.0)) and bool(np.all(_hdr_o_out[_hdr_o_out > 0.0] == 1.0)) and _hdr_o_none is _hdr_l_plan,
    f"{np.round(_hdr_o_out[_hdr_o_out > 0], 2)}",
)


# The build hands the suppression its mask through whole_charges, with the
# planner's own ChargeRuns: the external-heat golden, its planner told the
# solve plans runs.
def _hdr_suppressed():
    real, runs_arg, seen = _hdr_dp.whole_charges, _hdr_om._charge_runs, []

    def spy(charge_runs, plan, mask):
        out = real(charge_runs, plan, mask)
        seen.append((charge_runs, bool(np.all(out <= mask))))
        return out

    _hdr_dp.whole_charges, _hdr_om._charge_runs = spy, lambda _o, running: _hdr_dc.ChargeRuns(0.5, running, False)
    try:
        _hdr_golden.capture("external_heat_active", _hdr_golden.SCENARIOS["external_heat_active"])
    finally:
        _hdr_dp.whole_charges, _hdr_om._charge_runs = real, runs_arg
    return seen


_hdr_w = _hdr_suppressed()
R.check(
    "a build under external heat passes its suppression mask through whole_charges with the planner's "
    "ChargeRuns, and what comes back suppresses no step the mask did not",
    len(_hdr_w) >= 1 and all(c == (0.5, False, False) and within for c, within in _hdr_w),
    f"{len(_hdr_w)} call(s)",
)




# The cell rule's floor bound, met exactly: a store that coasts onto the
# floor less the tolerance, plus the margin, is inside it; one float higher
# a floor puts the same coast outside, and the program charges at once.
def _hdr_w_edge(t0=50.0):
    rig = _hdr_rig(t0=t0, draws=np.full(_HDR_N, 0.5))
    at = float(rig.ctx.coast(rig.tank[1], 0, np.array([t0]))[0])
    edge = bound = at + _hdr_dc.SHORTFALL_K - _hdr_dc._STORE_MARGIN_K
    for _ in range(64):
        bound = edge - _hdr_dc.SHORTFALL_K + _hdr_dc._STORE_MARGIN_K
        if bound == at:
            break
        edge = np.nextafter(edge, np.inf if bound < at else -np.inf)

    def plan(first):
        floors = np.full(_HDR_N, 45.0)
        floors[0] = first
        return _hdr_dc._StoreProgram(
            rig.planner, rig.ctx, _hdr_l_plan, rig.tank, (floors, np.full(_HDR_N, 55.0)), None, np.zeros(_HDR_N),
        ).plan(np.ones(_HDR_N, dtype=bool))

    return bound == at, plan(edge), plan(np.nextafter(edge, np.inf))


_hdr_w_met, _hdr_w_on, _hdr_w_over = _hdr_w_edge()
R.check(
    "the store program keeps a store that coasts exactly onto its floor bound (the floor less the tolerance, "
    "plus the margin) in its cell and coasts through the first step; a first floor one float higher leaves "
    "the coast outside and the program charges on the first step",
    _hdr_w_met and _hdr_w_on is not None and _hdr_w_on[0] == 0.0
    and _hdr_w_over is not None and _hdr_w_over[0] > 0.0,
    f"{None if _hdr_w_on is None else np.flatnonzero(_hdr_w_on).tolist()} "
    f"{None if _hdr_w_over is None else np.flatnonzero(_hdr_w_over).tolist()}",
)
# The grid's top: a combi flux that carries the store one cell past the
# grid's top knot leaves it in no cell, and no mask keeps it in bounds; the
# same flux onto the top knot itself plans (the control).
_hdr_y_rig = _hdr_rig()
_hdr_y_coast = float(_hdr_y_rig.ctx.coast(_hdr_y_rig.tank[1], 0, np.array([50.0]))[0])


def _hdr_y_plan(top):
    draws = np.zeros(_HDR_N)
    draws[0] = -(top - _hdr_y_coast) * _hdr_y_rig.ctx.c_dhw / _hdr_y_rig.ctx.dt
    prog = _hdr_dc._StoreProgram(
        _hdr_y_rig.planner, _hdr_y_rig.ctx, _hdr_l_plan, (_hdr_y_rig.tank[0], draws),
        (np.full(_HDR_N, 45.0), np.full(_HDR_N, 55.0)), None, np.zeros(_HDR_N))
    return float(prog.knots[-1]), prog.plan(np.ones(_HDR_N, dtype=bool))


_hdr_y_knot, _hdr_y_on = _hdr_y_plan(56.0)
_hdr_y_past = _hdr_y_plan(56.0 + _hdr_dc._STORE_GRID_K)[1]
R.check(
    "the store program's grid ends at its top knot: a store a combi flux carries one cell past it has no "
    "plan, and the same store carried onto the top knot plans",
    _hdr_y_knot == 56.0 and _hdr_y_on is not None and _hdr_y_past is None,
    f"top knot {_hdr_y_knot}; onto it {None if _hdr_y_on is None else np.flatnonzero(_hdr_y_on).tolist()}; "
    f"past it {_hdr_y_past}",
)
# A space plan under zero is no space run: a charge the program plans under
# it keeps its start, so the dear early charge does not undercut the plan
# that ships with no space plan at all.
_hdr_z_early = np.zeros(_HDR_N)
_hdr_z_early[[14, 15]] = 1.0
_hdr_z_space = np.where(_hdr_z_early > 0.0, -10.0, 0.0)
_hdr_z_rig = _hdr_rig(start=2.0, prices=_hdr_l_prices)
_hdr_z_none, _hdr_z_under = (
    _hdr_programs(lambda s=s: _hdr_commit(_hdr_z_rig, _hdr_l_plan, _hdr_l_req, space=s), lambda *_a: _hdr_z_early.copy())[0]
    for s in (np.zeros(_HDR_N), _hdr_z_space))
R.check(
    "a space plan under zero commits as no space plan: under the program's dear early charge it hides "
    "no start, and the plan that ships is the one that ships with a zero space plan, not the early charge "
    "(which the acceptance passes)",
    np.array_equal(_hdr_z_under, _hdr_z_none) and not np.array_equal(_hdr_z_none, _hdr_z_early)
    and _hdr_dc.charge_refusal(
        _hdr_z_early, None, _hdr_z_rig.temps, np.minimum(_hdr_l_req, _hdr_z_rig.temps(_hdr_l_plan)[1:])) is None,
    f"{np.flatnonzero(_hdr_z_none).tolist()} {np.flatnonzero(_hdr_z_under).tolist()}",
)


# The charge bound, met exactly: on 5-minute steps a floor-level charge
# from 50 degC that ends exactly on step 0's ceiling less the margin, plus
# the tolerance, is inside it. The fill to the ceiling sits more than
# the tolerance under the floor there, so it is no stand-in. One float
# lower, a ceiling leaves that charge outside, and the start moves off step 0.
def _hdr_u_plans():
    rig = _hdr_rig(dt=1.0 / 12.0, draws=np.full(_HDR_N, 0.5), prices=np.where(np.arange(_HDR_N) < 1, 0.2, 3.0))
    floors = np.where(np.arange(_HDR_N) >= 4, 50.0, 45.0)

    def program(first):
        ceilings = np.full(_HDR_N, 60.0)
        ceilings[0] = first
        return _hdr_dc._StoreProgram(
            rig.planner, rig.ctx, _hdr_l_plan, rig.tank, (floors, ceilings), None, np.zeros(_HDR_N))

    lands = float(rig.ctx.coast(rig.tank[1], 0, np.array([50.0]))[0]) + float(
        program(60.0)._rise(0, np.array([50.0]), rig.floor)[0])
    edge = lands + _hdr_dc._STORE_MARGIN_K - 1e-9
    for _ in range(64):
        bound = edge - _hdr_dc._STORE_MARGIN_K + 1e-9
        if bound == lands:
            break
        edge = np.nextafter(edge, np.inf if bound < lands else -np.inf)
    on = program(edge)
    fill = float(on._to_ceiling(0, np.array([50.0]))[0][0])
    return (bound == lands, fill < rig.floor - 1e-9, on.plan(np.ones(_HDR_N, dtype=bool)),
            program(np.nextafter(edge, -np.inf)).plan(np.ones(_HDR_N, dtype=bool)))


_hdr_u_met, _hdr_u_under, _hdr_u_on, _hdr_u_off = _hdr_u_plans()
R.check(
    "the store program keeps a charge that ends exactly on its charge bound (the ceiling less the margin, "
    "plus the tolerance) in its cell: on 5-minute steps a floor-level charge onto step 0's bound starts "
    "the plan at step 0, where the fill to the ceiling sits under the floor; a ceiling one float lower "
    "moves the start off step 0",
    _hdr_u_met and _hdr_u_under and _hdr_u_on is not None and _hdr_u_on[0] == 1.0
    and _hdr_u_off is not None and _hdr_u_off[0] == 0.0,
    f"{None if _hdr_u_on is None else np.flatnonzero(_hdr_u_on).tolist()} "
    f"{None if _hdr_u_off is None else np.flatnonzero(_hdr_u_off).tolist()}",
)
# The program's ceiling is the higher of the maximum and the uncommitted
# plan's own walk: a plan that charges steps 0-2 at the run power over a
# 55 degC maximum, in the cheap early hours, ships those steps. A program
# held at the maximum alone cannot carry that walk, and moves the charge.
_hdr_v_rig = _hdr_rig(prices=np.where(np.arange(_HDR_N) < 8, 0.5, 2.0), draws=np.full(_HDR_N, 0.3))
_hdr_v_plan = np.where(np.arange(_HDR_N) < 3, 4.8, 0.0)
_hdr_v_max = _hdr_commit(_hdr_v_rig, _hdr_v_plan, 45.0)
R.check(
    "the store program's ceiling is the higher of the maximum and the uncommitted plan's own walk: a plan "
    "charging steps 0-2 at the run power past a 55 degC maximum ships exactly that plan",
    float(np.max(_hdr_v_rig.temps(_hdr_v_plan))) > 55.0 and np.array_equal(_hdr_v_max, _hdr_v_plan),
    f"walk max {float(np.max(_hdr_v_rig.temps(_hdr_v_plan))):.2f}; ships {np.flatnonzero(_hdr_v_max).tolist()}",
)
# The commit's early returns: a store with no capacity, and a plan that
# charges nowhere, ship the plan given, the same object, unwalked (no walk
# divides by a capacity of zero) and the program unasked. The null control,
# the same rig and a plan that charges, walks it and asks the program.
_hdr_x_rig = _hdr_rig()
_hdr_x_empty = dataclasses.replace(
    _hdr_x_rig.ctx, store=dataclasses.replace(_hdr_x_rig.ctx.store, capacity_kwh_per_c=0.0))


def _hdr_x_commit(ctx, plan):
    real, walks = DhwPlanner._ctx_temps, []

    def walk(self, *a, **k):
        walks.append(1)
        return real(self, *a, **k)

    DhwPlanner._ctx_temps = walk
    try:
        out, seen = _hdr_programs(lambda: _hdr_dc.commit_charges(
            _hdr_x_rig.planner, plan, (ctx, *_hdr_x_rig.tank), (np.full(_HDR_N, 45.0), np.full(_HDR_N, 55.0)),
            None, None, None))
    finally:
        DhwPlanner._ctx_temps = real
    return out, len(seen) + len(walks)


_hdr_x_zero = np.zeros(_HDR_N)
(_hdr_x_a, _hdr_x_a_seen), (_hdr_x_b, _hdr_x_b_seen), (_hdr_x_c, _hdr_x_c_seen) = (
    _hdr_x_commit(_hdr_x_empty, _hdr_l_plan), _hdr_x_commit(_hdr_x_rig.ctx, _hdr_x_zero),
    _hdr_x_commit(_hdr_x_rig.ctx, _hdr_l_plan))
R.check(
    "commit_charges ships the plan given, unwalked and with the store program unasked, for a store with no "
    "capacity and for a plan that charges nowhere; the same rig with a plan that charges walks it and asks",
    _hdr_x_empty.c_dhw == 0.0 and _hdr_x_a is _hdr_l_plan and _hdr_x_a_seen == 0
    and _hdr_x_b is _hdr_x_zero and _hdr_x_b_seen == 0 and _hdr_x_c_seen > 0,
    f"no capacity: same {_hdr_x_a is _hdr_l_plan}, walks and programs {_hdr_x_a_seen}; nowhere: same "
    f"{_hdr_x_b is _hdr_x_zero}, {_hdr_x_b_seen}; control: {_hdr_x_c_seen}",
)


# The commit stage of a solve that prices a stop, moved from tests/features.py's
# R10-DUTY-SWITCH-PLANNER-PRICE block, which restates its days for this group.
# The solve is that block's (_dsp_solve): a duty-cycle install with hot water
# and a 750 l buffer, Bankaifan's pair (every hot water to heating switch
# stopped the compressor, 501 s off), prices at phase 30.
_HDR_DSP_STEPS = np.arange(96)
_HDR_DSP_PRICES = 1.3 + 0.9 * np.sin(2 * np.pi * (_HDR_DSP_STEPS - 30) / 96.0)


# The hot-water horizon is unbranched (``branch_descents=False``), as in
# tests/features.py's ``_dsp_solve``: a branched horizon adds a commit call per
# arm, each handed one relaxed plan, which the commit-stage checks do not read.
def _hdr_dsp_solve(out_mean=2.0):
    """One full priced duty-cycle ``optimize`` with both descents, its hot-water
    horizon unbranched."""
    params = ThermalParameters()
    params.mixing_valve_mode = "none"
    params.buffer_tank_volume = 750.0
    params.min_electrical_power, params.max_electrical_power = 1.5, 5.5
    params.dhw_enabled = True
    cfg = _StoreCfg(clamp_planned_levels=False, cycling_cost=0.3)
    cfg.duty_switch_stop_probability, cfg.duty_switch_off_seconds = (1.0, 0.0), (501.0, 0.0)
    cfg.duty_switch_unlatched = (False, False)
    outdoor = out_mean + 3.0 * np.sin(2 * np.pi * (_HDR_DSP_STEPS - 50) / 96.0)
    opt = _StoreOpt(ThermalModel(params), cfg)
    opt._optimize_with_dhw = lambda h, planner, run=opt._optimize_with_dhw: run(
        _hdr_with(h, branch_descents=False), planner)
    return opt.optimize(inputs=solve_inputs(
        initial_state=ThermalState(
            room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
            slab_temperature=21.0, outdoor_temperature=float(outdoor[0]), buffer_tank_temperature=30.0,
            dhw_temperature=45.0, dhw_hours_since_legionella=20.0),
        prices=_HDR_DSP_PRICES, outdoor_temps=outdoor, start_time=datetime(2026, 1, 10, tzinfo=UTC), dhw_pins=None))


# What the commit stage guarantees is read where it decides: each commit call
# scores the committed form of every relaxed plan (one per descent) on the
# true objective, start term included, and ships the lowest. The solve's final
# objective is not that score: stages after the commit move it. So which arm
# alone ships the lower final objective is a property of one non-convex solve
# per arm, and it moved with the CPU class (``fixer.md`` step 15). With hot
# water committed as runs, the 2 degC day's operand arm alone scored under both
# descents on one CI runner class and on arm64, and above them on another.
# The 1 degC day chosen over four x86 kernel classes failed on arm64.
_hdr_st_real_best, _hdr_st_real_commit = _hdr_om._best_runs, _hdr_om._commit_runs


def _hdr_st_commit_calls(**kw):
    """Per commit call of one priced duty-cycle solve with both descents:
    each descent's committed (score, plan) and the plan that shipped."""
    calls = []

    def best(*args):
        out = _hdr_st_real_best(*args)
        calls[-1][0].append((float(out[0]), np.array(out[1], float)))
        return out

    def commit(*args, **kwargs):
        calls.append(([], None))
        out = _hdr_st_real_commit(*args, **kwargs)
        calls[-1] = (calls[-1][0], np.array(out[0], float))
        return out

    _hdr_om._best_runs, _hdr_om._commit_runs = best, commit
    try:
        _hdr_dsp_solve(**kw)
    finally:
        _hdr_om._best_runs, _hdr_om._commit_runs = _hdr_st_real_best, _hdr_st_real_commit
    return calls


_hdr_st_stage = {day: _hdr_st_commit_calls(**kw) for day, kw in (("mild", {"out_mean": 1.0}), ("cold", {"out_mean": -1.0}))}
_hdr_st_stage_calls = [c for calls in _hdr_st_stage.values() for c in calls]
_hdr_st_stage_scores = [[round(c[0], 6) for c in cands] for cands, _ in _hdr_st_stage_calls]
R.check(
    "a solve that prices a stop commits both descents and ships the lower: on the "
    "duty-cycle days at 1 and -1 degC every commit call scores one committed plan per "
    "descent and ships the one that scores lowest",
    bool(_hdr_st_stage_calls)
    and all(
        len(cands) == 2 and shipped is not None
        and np.array_equal(shipped, min(cands, key=lambda c: c[0])[1])
        for cands, shipped in _hdr_st_stage_calls
    ),
    f"{_hdr_st_stage_scores}",
)
R.check(
    "and the choice is live: on some commit call the unpriced descent's committed plan "
    "scores below the operand's, so shipping the first descent's plan would ship the higher",
    any(len(cands) == 2 and cands[1][0] < cands[0][0] - 1e-9 for cands, _ in _hdr_st_stage_calls),
    f"{_hdr_st_stage_scores}",
)


R.section("R11-OUTSIDE-START-APPROACH: a run's first steps draw what the pump draws (Bankaifan, comment 6944433306 on #3670)")
# Series D's shape (Bankaifan's): from off, 1.25 kW falling 12.6 W/min to the
# 0.53 kW floor; series H's: 0.785 kW for the first interval after the gate.

# The fixture: a live coordinator over the fake bus with config overrides
# applied (_t2_coord, from tests/plants.py).
from datetime import timezone  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from plants import _t2_coord, plan_views_of, solved_slice  # noqa: E402

# Figures are one install's; the checks pin the mechanism, not the install.
from types import SimpleNamespace as _sa_NS  # noqa: E402
import dataclasses as _sa_dc  # noqa: E402
from heatpump_optimizer import approach as _sa_ap, draw_range as _sa_dr, runs as _sa_runs  # noqa: E402
from heatpump_optimizer import optimizer as _sa_om  # noqa: E402
from heatpump_optimizer.accuracy import COP_REFUSED_OFF_ASK as _SA_OFF_ASK, MeasuredCop as _SaCop  # noqa: E402

_SA_P = _sa_NS(min_electrical_power=0.53, max_electrical_power=3.0)
_SA_STEP_S = 300.0


def _sa_feed(draw, rows, t0=1.0e9, params=_SA_P):
    """Fold (drawn, space ask, hot water ask, gates) rows, 5 min each; the time after."""
    t = t0
    for drawn, space, dhw, *gates in rows:
        g = {"frozen": False, "distorted": False, "defrost": False, **(gates[0] if gates else {})}
        _sa_dr.fold(draw, drawn, (space, dhw), params, span=_sa_dr.Span(t, t + _SA_STEP_S), **g)
        t += _SA_STEP_S
    return t


def _sa_run(n_floor=12, ramp=0.785):
    """One series-D run from off, then a pause opening with series H's wind-down."""
    return ([(1.25 - 0.0126 * 5 * i, 0.53, 0.0) for i in range(12)] + [(0.53, 0.53, 0.0)] * n_floor
            + [(ramp, 0.0, 0.0)] + [(0.02, 0.0, 0.0)] * 11)


def _sa_learned(runs_n=5, **kw):
    d = _sa_dr.DrawRange()
    t = _sa_feed(d, [(0.02, 0.0, 0.0)])
    for _ in range(runs_n):
        t = _sa_feed(d, _sa_run(**kw), t)
    return d, t


_sa_d, _sa_t = _sa_learned()
# One outlier run (2.0 kW in its first bin) beside four of series D: a bin's
# level is its median, so the first bin still reads 1.25 kW (a max or a mean moves).
_sa_o, _sa_ot = _sa_learned(runs_n=4)
_sa_ot = _sa_feed(_sa_o, [(2.0, 0.53, 0.0)] + _sa_run()[1:], _sa_ot)
_sa_oa = _sa_dr.solve_approach(_sa_o, _SA_P, _sa_ot)
_sa_a = _sa_dr.solve_approach(_sa_d, _SA_P, _sa_t)
_sa_none, _ = _sa_learned(runs_n=0)
_sa_two, _sa_t2 = _sa_learned(runs_n=2)
# 3. The learner at both ends: zero evidence and a bin under its count read
# none; five runs reproduce series D's excess within one bin's width
# (5/60 h at 0.72 kW over the floor, 0.06 kWh; spike s1 read 0.377 kWh).
R.check(
    "approach learner: zero evidence and two runs (bins under MIN_COUNT) read no approach; five series-D "
    "runs read an entry whose energy over the floor is series D's within one bin, and series H's ramp",
    _sa_dr.solve_approach(_sa_none, _SA_P, 1e9) is None and _sa_dr.solve_approach(_sa_two, _SA_P, _sa_t2) is None
    and _sa_a is not None and abs(_sa_a.entry_kwh(0.53) - 0.377) < 5 / 60 * 0.72
    and _sa_a.ramp.size == 1 and abs(_sa_a.ramp[0] - 0.785) < 1e-9 and _sa_a.age_h == 0.0
    and _sa_oa is not None and abs(_sa_oa.entry[0] - 1.25) < 1e-9,
    f"entry {None if _sa_a is None else _sa_a.entry} kwh {None if _sa_a is None else _sa_a.entry_kwh(0.53)}",
)


def _sa_gated(**gates):
    d, t = _sa_learned(runs_n=0)
    for _ in range(5):
        t = _sa_feed(d, [(r[0], r[1], r[2], gates) for r in _sa_run()], t)
    return _sa_dr.solve_approach(d, _SA_P, t)


_sa_high, _ = _sa_learned(runs_n=0)
_sa_th = 1.0e9
for _ in range(5):
    _sa_th = _sa_feed(_sa_high, [(r[0], 1.5 if r[1] else 0.0, 0.0) for r in _sa_run(ramp=0.02)], _sa_th)
R.check(
    "approach learner folds nothing from a frozen, a distorted or a defrost interval, nor an entry asked above "
    "the floor (a higher ask draws more by asking more)",
    all(_sa_gated(**{k: True}) is None for k in ("frozen", "distorted", "defrost"))
    and _sa_dr.solve_approach(_sa_high, _SA_P, _sa_th) is None,
    str([_sa_gated(**{k: True}) for k in ("frozen", "distorted", "defrost")]),
)
_sa_stored = _sa_d.as_dict()
_sa_stored["approach"]["entry"][0][0] = "x"
_sa_back = _sa_dr.DrawRange.from_dict(_sa_stored)
_sa_moved = _sa_dr.DrawRange.from_dict(_sa_d.as_dict())
_sa_moved.approach.observe(0.02, (0.0, 0.0), 0.53, _sa_t, _sa_t + 300, sample=True, standby_kw=0.25,
                           tolerance=0.15, config=(0.5, 3.0))
R.check(
    "a stored approach round-trips, a bad cell costs only that cell, and a changed configured range drops it",
    _sa_dr.DrawRange.from_dict(_sa_d.as_dict()).approach.as_dict() == _sa_d.approach.as_dict()
    and len(_sa_back.approach.entry[0]) == len(_sa_d.approach.entry[0]) - 1
    and len(_sa_back.approach.entry[1]) == len(_sa_d.approach.entry[1])
    and all(len(b) == 0 for b in _sa_moved.approach.entry),
    str(_sa_back.approach.entry[0]),
)
# A restart (a gap longer than an interval) leaves the run's age unknown: no
# entry is read across it, and the age reads None (books no entry at step 0).
_sa_gap = _sa_dr.DrawRange.from_dict(_sa_d.as_dict())
_sa_gap_t = _sa_feed(_sa_gap, [(1.25, 0.53, 0.0)], _sa_t + 3600)
R.check(
    "after a gap the live run's age is unknown and no entry sample is folded across it",
    _sa_gap.approach.age_h(_sa_gap_t) is None
    and [len(b) for b in _sa_gap.approach.entry] == [len(b) for b in _sa_d.approach.entry],
    str(_sa_gap.approach.age_h(_sa_gap_t)),
)

# The learner's boundaries. Three runs (MIN_COUNT) already read a profile. An
# ask exactly at the floor's tolerance is an entry sample; a draw exactly at
# standby is no ramp sample. An interval starting exactly one interval after
# the last ended is no gap, so the run continues; a gap inside a live run
# leaves its age unknown. A sample at the age the profile covers is outside it.
def _sa_obs(prof, drawn, space, t, **kw):
    return prof.observe(drawn, (space, 0.0), 0.53, t, t + 300.0, sample=True, standby_kw=0.25,
                        tolerance=0.15, config=(0.53, 3.0), **kw)


_sa_three = _sa_dr.solve_approach(_sa_learned(runs_n=3)[0], _SA_P, _sa_learned(runs_n=3)[1])
_sa_b = _sa_dr.DrawRange.from_dict(_sa_d.as_dict()).approach
_sa_bt = _sa_t
_sa_bn = len(_sa_b.entry[0])
_sa_obs(_sa_b, 1.25, (1.0 + 0.15) * 0.53, _sa_bt)
_sa_at_edge = len(_sa_b.entry[0]) == _sa_bn + 1
_sa_cont = _sa_b.age_h(_sa_bt + 900.0)
_sa_obs(_sa_b, 1.2, 0.53, _sa_bt + 600.0)
_sa_cont_after = _sa_b.age_h(_sa_bt + 900.0)
_sa_obs(_sa_b, 1.2, 0.53, _sa_bt + 7200.0)
_sa_gap_age = _sa_b.age_h(_sa_bt + 7500.0)
_sa_r0 = _sa_dr.DrawRange.from_dict(_sa_d.as_dict()).approach
_sa_obs(_sa_r0, 0.6, 0.53, _sa_t)
_sa_rk = len(_sa_r0.ramp[0])
_sa_standby = _sa_obs(_sa_r0, 0.25, 0.0, _sa_t + 300.0)
_sa_cov = _sa_dr.DrawRange.from_dict(_sa_d.as_dict()).approach
_sa_obs(_sa_cov, 1.25, 0.53, _sa_t)
_sa_edge_age = _sa_a.entry.size * 5 * 60.0
_sa_kinds = [_sa_obs(_sa_cov, 0.6, 0.53, _sa_t + age) for age in np.arange(300.0, _sa_edge_age + 1.0, 300.0)][-2:]
R.check(
    "approach learner boundaries: three runs read a profile; an ask at the tolerance's edge is an entry sample; a "
    "draw at standby is no ramp sample; an interval one interval after the last is no gap; a gap in a live run "
    "reads its age unknown; the last covered bin is inside and the next is not",
    _sa_three is not None and _sa_at_edge and _sa_cont_after is not None and _sa_cont_after > 0.0
    and _sa_gap_age is None and _sa_standby is None and len(_sa_r0.ramp[0]) == _sa_rk
    and _sa_kinds == ["inside", None],
    f"three {_sa_three is not None} edge {_sa_at_edge} cont {_sa_cont_after} gap {_sa_gap_age} "
    f"standby {_sa_standby} kinds {_sa_kinds}",
)

# 4. The ramp-down: the first pause interval after a space run is a ramp sample and
# no idle reading (design note s3); with no run before it, it is the idle store's.
_SA_GATE = _sa_NS(written_c=20.0, gate_c=20.0, ceiling_c=45.0)
_sa_r, _sa_rt = _sa_learned(runs_n=1)
_sa_r2 = _sa_dr.DrawRange.from_dict(_sa_r.as_dict())
_sa_rt = _sa_feed(_sa_r2, [(1.0, 0.53, 0.0)], _sa_rt)
_sa_idle0 = len(_sa_r2.idle)
_sa_dr.fold(_sa_r2, 0.785, (0.0, 0.0), _SA_P, frozen=False, distorted=False, defrost=False, command=_SA_GATE, span=_sa_dr.Span(_sa_rt, _sa_rt + 300))
_sa_r3 = _sa_dr.DrawRange.from_dict(_sa_r.as_dict())
_sa_rt3 = _sa_feed(_sa_r3, [(0.02, 0.0, 0.0)], _sa_rt - 300)
_sa_dr.fold(_sa_r3, 0.785, (0.0, 0.0), _SA_P, frozen=False, distorted=False, defrost=False, command=_SA_GATE, span=_sa_dr.Span(_sa_rt3, _sa_rt3 + 300))
R.check(
    "the first pause interval after a space run folds a ramp sample and no idle reading; after a pause "
    "(null control) the same interval is an idle reading and no ramp sample",
    len(_sa_r2.idle) == _sa_idle0 and len(_sa_r2.approach.ramp[0]) == len(_sa_r.approach.ramp[0]) + 1
    and len(_sa_r3.idle) == len(_sa_r.idle) + 1 and len(_sa_r3.approach.ramp[0]) == len(_sa_r.approach.ramp[0]),
    f"idle {_sa_idle0}->{len(_sa_r2.idle)}, null idle {len(_sa_r.idle)}->{len(_sa_r3.idle)}",
)

# The received draw. A 15-minute run at the floor from off takes the mean of
# the profile's first three bins. A live run of unknown age books no entry. A
# charge before a space run leaves it an entry (2: the space edge, not the start).
_sa_plan = np.array([0.0, 0.53, 0.0, 0.0])
_sa_got = _sa_runs.received(_sa_plan, 0.0, _sa_a, dt=0.25, p_max=3.0)
_sa_unknown = _sa_runs.received(_sa_plan[1:], 0.0, _sa_a._replace(age_h=None), dt=0.25, p_max=3.0)
_sa_charge = _sa_runs.received(np.array([0.0, 0.53, 0.53]), np.array([1.0, 0.0, 0.0]), _sa_a, dt=0.25, p_max=3.0)
R.check(
    "runs.received: a 15-minute run from off takes the mean of the first three bins, the pause after it the "
    "ramp's share; unknown age books nothing; no approach is the shipped array itself",
    abs(_sa_got[1] - float(np.mean(_sa_a.entry[:3]))) < 1e-9 and abs(_sa_got[2] - _sa_a.ramp[0] / 3) < 1e-9
    and _sa_got[0] == 0.0 and np.array_equal(_sa_unknown, _sa_plan[1:])
    and _sa_runs.received(_sa_plan, 0.0, None, dt=0.25, p_max=3.0) is _sa_plan
    and _sa_runs.received(_sa_plan, 0.0, _sa_a, dt=0.25, p_max=0.8)[1] == 0.8,
    f"{_sa_got} unknown {_sa_unknown}",
)
R.check(
    "a charge before a space run leaves the run an entry while the combined draw starts once",
    abs(_sa_charge[1] - float(np.mean(_sa_a.entry[:3]))) < 1e-9
    and _sa_runs.edge_count(np.array([1.0, 0.53, 0.53])) == 1,
    str(_sa_charge),
)
_sa_rows = np.stack([_sa_plan, np.array([0.53, 0.53, 0.0, 0.53])])
_sa_b = _sa_runs.received(_sa_rows, 0.0, _sa_a._replace(age_h=0.5), dt=0.25, p_max=3.0)
R.check(
    "runs.received of a batch is the one-row answer per row, bit for bit, the live age continued at step 0",
    all(np.array_equal(_sa_b[i], _sa_runs.received(_sa_rows[i], 0.0, _sa_a._replace(age_h=0.5), dt=0.25, p_max=3.0)) for i in range(2))
    and abs(_sa_b[1][0] - float(np.mean(_sa_a.entry[6:9]))) < 1e-9,
    str(_sa_b),
)

# The learner's and the reader's edges the checks above leave open (#3907's
# mutation repair): each a value the profile, runs.received or the solve's
# reader holds at an edge of its domain, beside the null that moves it.
_SV_CFG = (0.53, 3.0)


def _sv_obs(prof, drawn, split, t):
    return prof.observe(drawn, split, 0.53, t, t + 300.0, sample=True, standby_kw=0.25,
                        tolerance=0.15, config=_SV_CFG)


def _sv_prof(entry=(), ramp=(), **extra):
    return _sa_ap.ApproachProfile.from_dict(
        {"config": list(_SV_CFG), "entry": [list(b) for b in entry], "ramp": [list(b) for b in ramp], **extra})


# The run clock: a stamp one float step short of a bin's edge reads into that
# bin (the age slack), the age at the entry instant is 0, not unknown; a
# stored live run with no entry stamp reads unknown.
_SV_T = 1.7e9
_sv_c = _sa_ap.ApproachProfile()
for _sv_k, _sv_split in enumerate([(0.0, 0.0), (0.53, 0.0), (0.53, 0.0)]):
    _sv_obs(_sv_c, 1.2, _sv_split, _SV_T + (_sv_k - 1) * 300.0)
_sv_c_age0 = _sv_c.age_h(_SV_T)
_sv_obs(_sv_c, 1.2, (0.53, 0.0), float(np.nextafter(_SV_T + 600.0, 0.0)))
R.check(
    "approach clock: a stamp one float step before a bin's edge reads into that bin; the age at the entry "
    "instant is 0.0; a stored live run without its entry stamp reads not running",
    [len(b) for b in _sv_c.entry[:3]] == [1, 1, 1] and _sv_c_age0 == 0.0
    and _sv_prof(running=True).running is None and _sv_prof(running=True, entered_s=_SV_T).running is True,
    f"entry {[len(b) for b in _sv_c.entry[:3]]} age0 {_sv_c_age0} running {_sv_prof(running=True).running}",
)

# The profile's shape: two hours of entry bins, fifteen minutes of ramp
# bins, nine samples a bin (the latest), and a stored 0.0 kW cell is a sample (only a negative one is not).
_sv_deep = _sv_prof(entry=[[1.0] * 3 + [2.0] * 9], ramp=[[0.0, -1.0, 1.0]])
R.check(
    "approach profile: the entry spans two hours and the ramp fifteen minutes, a bin keeps its latest nine samples, a stored 0.0 cell is "
    "kept and a negative one dropped",
    len(_sa_ap.ApproachProfile().entry) * _sa_ap.BIN_MIN == 120.0
    and len(_sa_ap.ApproachProfile().ramp) * _sa_ap.BIN_MIN == 15.0
    and list(_sv_deep.entry[0]) == [2.0] * 9 and list(_sv_deep.ramp[0]) == [0.0, 1.0],
    f"bins {len(_sa_ap.ApproachProfile().entry)} bin0 {list(_sv_deep.entry[0])} ramp0 {list(_sv_deep.ramp[0])}",
)

# Reading levels: a bin exactly at the floor's tolerance ends the profile;
# no floor (0.0) or no profile reads none. Null: the same bins one step
# above the edge read a level each.
_SV_EDGE = (1.0 + 0.15) * 0.53
_sv_at = _sv_prof(entry=[[_SV_EDGE] * 3, [1.0] * 3], ramp=[[_SV_EDGE] * 3])
_sv_above = _sv_prof(entry=[[_SV_EDGE + 0.01] * 3, [1.0] * 3], ramp=[[_SV_EDGE + 0.01] * 3])
R.check(
    "approach levels: a bin at the tolerance's edge ends the entry and the ramp (null: one above reads a level "
    "each); a zero floor and no profile read none",
    _sa_ap.entry_levels(_sv_at, 0.53, 0.15).size == 0 and _sa_ap.ramp_levels(_sv_at, 0.53, 0.15).size == 0
    and _sa_ap.entry_levels(_sv_above, 0.53, 0.15).size == 2 and _sa_ap.ramp_levels(_sv_above, 0.53, 0.15).size == 1
    and _sa_ap.entry_levels(_sv_above, 0.0, 0.15).size == 0 and _sa_ap.ramp_levels(_sv_above, 0.0, 0.15).size == 0
    and _sa_ap.entry_levels(None, 0.53, 0.15).size == 0 and _sa_ap.ramp_levels(None, 0.53, 0.15).size == 0,
    f"at {_sa_ap.entry_levels(_sv_at, 0.53, 0.15)} above {_sa_ap.entry_levels(_sv_above, 0.53, 0.15)}",
)

# A hot-water charge straight after a space run is no wind-down sample: it
# asks something. Null: the same interval asking nothing is one.
_sv_runs = []
for _sv_dhw in (1.0, 0.0):
    _sv_p = _sa_ap.ApproachProfile()
    _sv_obs(_sv_p, 0.02, (0.0, 0.0), _SV_T)
    _sv_obs(_sv_p, 1.2, (0.53, 0.0), _SV_T + 300.0)
    _sv_runs.append((_sv_obs(_sv_p, 1.5, (0.0, _sv_dhw), _SV_T + 600.0), len(_sv_p.ramp[0])))
R.check(
    "a charge right after a space run folds no ramp sample; the same interval asking nothing does",
    _sv_runs == [(None, 0), ("ramp", 1)],
    str(_sv_runs),
)

# runs.received at its edges: an entry with no ramp learned is still read; a
# shipped level above the entry's stays as shipped; a step exactly at the
# running rule's draw is no run (edge_count's rule). Null: one above it is.
# A step whose hot water already fills p_max takes no excess, never less than
# shipped; an entry bin under the level adds no energy below it.
_SV_BIN_H = _sa_ap.BIN_MIN / 60.0
_sv_ent = _sa_runs.Approach(np.array([1.25, 1.0]), np.zeros(0), 0.0, _SV_BIN_H)
_SV_RUN = _sa_runs.MIN_RUNNING_DRAW_KW
_sv_rx = [_sa_runs.received(np.array([0.0, q]), 0.0, _sv_ent, dt=_SV_BIN_H, p_max=3.0)[1]
          for q in (0.53, 2.0, _SV_RUN, _SV_RUN + 0.01)]
_sv_full = _sa_runs.received(np.array([0.0, 0.53]), np.array([0.0, 1.0]), _sv_ent, dt=_SV_BIN_H, p_max=1.2)[1]
_sv_kwh = _sa_runs.Approach(np.array([1.25, 0.4]), np.zeros(0), 0.0, _SV_BIN_H).entry_kwh(0.53)
R.check(
    "runs.received: an entry with no ramp is read; a level above the entry's stays shipped; a step at the "
    "running rule's draw is no entry (null: above it is); a step whose hot water fills p_max stays shipped; an "
    "entry bin under the level adds no energy",
    abs(_sv_rx[0] - 1.25) < 1e-12 and _sv_rx[1] == 2.0 and _sv_rx[2] == _SV_RUN
    and abs(_sv_rx[3] - 1.25) < 1e-12 and _sa_runs.edge_count(np.array([0.0, _SV_RUN])) == 0
    and _sv_full == 0.53 and abs(_sv_kwh - (1.25 - 0.53) * _SV_BIN_H) < 1e-12,
    f"{_sv_rx} full {_sv_full} kwh {_sv_kwh}",
)

# The solve's reader: no window, or evidence keyed to another configured
# range, reads no approach; an entry learned with no wind-down (every pause
# at standby) is read; a published schedule that is empty or absent is
# returned as it is. Null: the same window under its own range reads one.
_sv_ne, _sv_net = _sa_learned(ramp=0.02)
_sv_ne_a = _sa_dr.solve_approach(_sv_ne, _SA_P, _sv_net)
_sv_empty: list = []
_sv_now = datetime.fromtimestamp(_sa_t, timezone.utc)
R.check(
    "solve_approach: none without a window or under another configured range (null: its own reads one); an "
    "entry with no ramp learned is read; an empty or absent published schedule is returned as it is",
    _sa_dr.solve_approach(None, _SA_P, _sa_t) is None
    and _sa_dr.solve_approach(_sa_d, _sa_NS(min_electrical_power=0.6, max_electrical_power=3.0), _sa_t) is None
    and _sa_dr.solve_approach(_sa_d, _SA_P, _sa_t) is not None
    and _sv_ne_a is not None and _sv_ne_a.ramp.size == 0 and _sv_ne_a.entry.size > 0
    and _sa_dr.received_schedule(_sa_d, _SA_P, _sv_empty, _sv_empty, _sv_now, 0.25) is _sv_empty
    and _sa_dr.received_schedule(_sa_d, _SA_P, None, None, _sv_now, 0.25) is None,
    f"no-ramp {_sv_ne_a}",
)

# 1. The objective: _shipped_and_received hands the true objective the received
# draw, and a descent and an install with no approach the shipped one.
_sa_opt = _sa_om.HeatPumpOptimizer(
    _sa_om.ThermalModel(_sa_dc.replace(_sa_om.ThermalParameters(), min_electrical_power=0.53, max_electrical_power=3.0)),
    _sa_dc.replace(_sa_om.OptimizationConfig(), clamp_planned_levels=True))
_sa_opt._approach = _sa_a
_sa_sr = _sa_om._shipped_and_received(_sa_opt, _sa_plan, None, None)
_sa_sd = _sa_om._shipped_and_received(_sa_opt, _sa_plan, None, None, "relaxed")
_sa_opt._approach = None
_sa_s0 = _sa_om._shipped_and_received(_sa_opt, _sa_plan, None, None)
R.check(
    "the true objective's received draw is runs.received of the shipped plan; a descent and no approach "
    "receive the shipped array itself",
    np.array_equal(_sa_sr[2], _sa_got) and _sa_sr[0] is _sa_plan and _sa_sd[2] is _sa_plan and _sa_s0[2] is _sa_plan,
    f"{_sa_sr[2]}",
)

# The published trajectory simulates the received draw the objective scored,
# on every plant row the received draw reaches (D12, owner order 2026-12-04/05).
# The simulation whose room trajectory a full solve publishes is runs.received
# of the plan it ships, through a priced stop's share where the solve scored one
# (duty_legs.delivered_space). Each row learns its approach at its own floor
# (series D scaled), so no row reads as another configured range. Null per row:
# with no approach the walk simulates the shipped plan, through the same share.
from unittest import mock as _sa_mk  # noqa: E402
from heatpump_optimizer import duty_legs as _sa_dl  # noqa: E402

_SA_TP, _SA_MOD = _sa_om.ThermalParameters, {"min_electrical_power": 0.53, "max_electrical_power": 3.0}


def _sa_scaled(params):
    """Five series-D runs scaled to ``params``' floor: the window, the time after, solve_approach's answer."""
    d, k = _sa_dr.DrawRange(), params.min_electrical_power / 0.53
    t = _sa_feed(d, [(0.02, 0.0, 0.0)], params=params)
    for _ in range(5):
        t = _sa_feed(d, [(w * k, a * k, h) for w, a, h in _sa_run()], t, params)
    return d, t, _sa_dr.solve_approach(d, params, t)


def _sa_solve(approach, params, cfg=None, branch=False, out_c=9.0):
    """One full ``optimize`` of ``params``' plant. It returns the shipped plans, the space draw its published
    walk simulated and the stop's availability it scored. It also returns the branch flag each ``_lowest_arm``
    call ran with, the entry energy each ``runs.candidates`` call booked, and the objective pair (with its args) each
    ``_multi_start_minimize`` call descended on."""
    opt = _sa_om.HeatPumpOptimizer(
        _sa_om.ThermalModel(params), cfg or _sa_dc.replace(_sa_om.OptimizationConfig(), clamp_planned_levels=True))
    n, seen, arms, booked, pairs = opt.config.n_steps, [], [], [], []
    real, real_dhw, real_owd, real_lo, real_cand, real_msm = (
        opt.model.simulate_trajectory, opt.model.simulate_trajectory_with_dhw, opt._optimize_with_dhw,
        _sa_om._lowest_arm, _sa_runs.candidates, _sa_om._multi_start_minimize)

    def msm(objective, candidates, bounds, args=(), *a, **k):
        pairs.append((objective, k.get("batch_objective"), args))
        return real_msm(objective, candidates, bounds, args, *a, **k)

    def spy(sim, key):
        def run(*a, **k):
            out = sim(*a, **k)
            seen.append((np.array(k.get(key)), [np.asarray(o) for o in out if o is not None]))
            return out
        return run

    # A combi store's walk is the joint one, and its room, fed from the store through the valve, can
    # read the same on another space draw: the store's trajectory identifies the walk too.
    opt.model.simulate_trajectory = spy(real, "power_schedule")
    opt.model.simulate_trajectory_with_dhw = spy(real_dhw, "space_power_schedule")
    if branch:  # every descent arm through every stage call, forced as the R11-SEAM-solver-coopt checks force it
        opt._optimize_with_dhw = lambda h, planner: real_owd(_hdr_with(h, branch_descents=True), planner)
    state = _sa_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out_c)
    inputs = solve_inputs(initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
                          outdoor_temps=np.full(n, out_c), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc))
    with _sa_mk.patch.object(_sa_om, "_lowest_arm", lambda o, through, b: arms.append(b) or real_lo(o, through, b)), \
            _sa_mk.patch.object(_sa_runs, "candidates", lambda *a, **k: booked.append(k.get("entry_kwh")) or real_cand(*a, **k)), \
            _sa_mk.patch.object(_sa_om, "_multi_start_minimize", msm):
        result = opt.optimize(inputs=_sa_dc.replace(inputs, approach=approach))
    # The published simulation: the call whose room trajectory, and store trajectory where one is
    # published, the result carries.
    room, store = np.asarray(result.room_temp_trajectory), np.asarray(result.buffer_temp_trajectory)
    published = [p for p, out in seen if np.array_equal(out[0], room)
                 and (store.size == 0 or any(np.array_equal(o, store) for o in out))]
    hot = result.dhw_power_schedule is not None and len(result.dhw_power_schedule) > 0
    return _sa_NS(space=np.asarray(result.power_schedule), hot=hot,
                  dhw=np.asarray(result.dhw_power_schedule, dtype=float) if hot else np.zeros(n),
                  published=published[-1] if published else None, avail=opt._space_avail,
                  floor=_sa_om._duty_floor(opt), arms=arms, booked=booked, pairs=pairs, opt=opt)


def _sa_walked(s, approach, p_max):
    """What a published walk simulates: runs.received of the shipped plan, then a scored stop's share."""
    got = _sa_runs.received(s.space, s.dhw, approach, dt=0.25, p_max=p_max)
    return got if s.avail is None or not s.hot else _sa_dl.delivered_space(got, s.dhw, s.avail, s.floor)


_sa_dsc = _sa_om.OptimizationConfig(cycling_cost=0.3)
_sa_dsc.duty_switch_stop_probability, _sa_dsc.duty_switch_off_seconds = (1.0, 0.0), (501.0, 0.0)
_sa_dsc.duty_switch_unlatched = (False, False)
# name, plant, solve options. The buffer row's house is at 0 C: at 9 C its buffer carries the day and no run ships.
_SA_ROWS = [
    ("space-only solve", _SA_TP(dhw_enabled=False, **_SA_MOD), {}),
    ("hot-water solve", _SA_TP(dhw_enabled=True, **_SA_MOD), {}),
    ("combi hot-water store", _SA_TP(
        one_store=True, dhw_effectiveness=0.85, combi_potable_volume_l=40.0, buffer_tank_volume=272.0,
        mixing_valve_mode="smart_write", valve_write_configured=True, dhw_enabled=True, dhw_tank_volume=272.0, **_SA_MOD), {}),
    ("buffer tank behind a valve", _SA_TP(buffer_tank_volume=750.0, mixing_valve_mode="manual", **_SA_MOD), {"out_c": 0.0}),
    ("two zones behind a mixing valve", _SA_TP(
        two_zone_enabled=True, buffer_tank_volume=750.0, mixing_valve_mode="manual", **_SA_MOD), {}),
    ("secondary heat: a wood tank beside two zones", _SA_TP(
        two_zone_enabled=True, mixing_valve_mode="manual", buffer_tank_volume=750.0, wood_tank_configured=True,
        wood_tank_volume=500.0, **_SA_MOD), {"out_c": 0.0}),
    ("on/off pump, min == max", _SA_TP(min_electrical_power=1.25, max_electrical_power=1.25), {}),
    ("duty-cycle reading: no start price, levels unclamped", _SA_TP(dhw_enabled=False, **_SA_MOD),
     {"cfg": _sa_dc.replace(_sa_om.OptimizationConfig(), cycling_cost=0.0, clamp_planned_levels=False)}),
    ("each descent arm under a priced stop, branch_descents=True", _SA_TP(
        buffer_tank_volume=750.0, mixing_valve_mode="none", dhw_enabled=True, min_electrical_power=1.5,
        max_electrical_power=5.5), {"cfg": _sa_dsc, "branch": True}),
]
_sa_plants = {}
for _sa_name, _sa_p, _sa_kw in _SA_ROWS:
    _sa_rd, _sa_rt, _sa_ra = _sa_scaled(_sa_p)
    _sa_s1, _sa_s0 = _sa_solve(_sa_ra, _sa_p, **_sa_kw), _sa_solve(None, _sa_p, **_sa_kw)
    _sa_plants[_sa_name] = (_sa_p, _sa_rd, _sa_rt, _sa_ra, _sa_s1, _sa_s0)
    _sa_pm = _sa_p.max_electrical_power
    R.check(
        f"the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped "
        f"plan ({_sa_name})",
        _sa_ra is not None and _sa_s1.published is not None and _sa_s0.published is not None
        and np.allclose(_sa_s1.published, _sa_walked(_sa_s1, _sa_ra, _sa_pm))
        and (not np.any(_sa_s1.space) or not np.allclose(_sa_s1.published, _sa_walked(_sa_s1, None, _sa_pm)))
        and np.allclose(_sa_s0.published, _sa_walked(_sa_s0, None, _sa_pm))
        and float(np.max(_sa_s1.published)) <= _sa_pm + 1e-9
        and (all(_sa_s1.arms + _sa_s0.arms) if _sa_kw.get("branch") else not any(_sa_s1.arms + _sa_s0.arms))
        and bool(_sa_s1.arms) == bool(_sa_s0.arms) == _sa_s1.hot,
        f"published {None if _sa_s1.published is None else np.round(_sa_s1.published[:8], 3)} shipped "
        f"{np.round(_sa_s1.space[:8], 3)} arms {_sa_s1.arms}",
    )
# Under R12 two-ordinary-tanks combi (dhw_charge_below=0), space draws do not drain the upper
# hot-water tank, so every row draws whether or not hot_water_breach_cost is patched to zero
# (_better_objective breach ranking itself is tested under R11-D0-COMBI-DHW-BREACH-PRICE).
_sa_off_rows = sorted(name for name, (*_, s1, s0) in _sa_plants.items() if not np.any(s1.space))
_sa_cb = _sa_plants["combi hot-water store"]
with _sa_mk.patch.object(_sa_om, "hot_water_breach_cost", lambda *_a: 0.0):
    _sa_cb_unpriced = _sa_solve(_sa_cb[3], _sa_cb[0])
R.check(
    "every row draws, and on the decoupled R12 combi store zeroing hot_water_breach_cost leaves the "
    "space plan unchanged (D0-s3-02)",
    _sa_off_rows == [] and np.allclose(_sa_cb_unpriced.space, _sa_cb[4].space),
    f"off {_sa_off_rows}; unpriced delta {float(np.max(np.abs(_sa_cb_unpriced.space - _sa_cb[4].space)))}",
)

# Unengaged (no start price, levels unclamped) the multi-start descends on the
# true objective and its batch twin, both on the received draw: the batch is the
# scalar objective row for row under the approach, and the approach moves both.
# Null: the same pair with the optimizer's approach cleared.
_sa_ue1 = _sa_plants["duty-cycle reading: no start price, levels unclamped"][4]
_sa_uo, _sa_ub, _sa_ua = _sa_ue1.pairs[0] if _sa_ue1.pairs else (None, None, ())
_sa_um = np.stack([_sa_ue1.space, np.roll(_sa_ue1.space, 4), np.full_like(_sa_ue1.space, 0.53)])
_sa_uv1 = None if _sa_ub is None else (_sa_ub(_sa_um, *_sa_ua), [_sa_uo(r, *_sa_ua) for r in _sa_um])
_sa_ue1.opt._approach = None
_sa_uv0 = None if _sa_ub is None else (_sa_ub(_sa_um, *_sa_ua), [_sa_uo(r, *_sa_ua) for r in _sa_um])
R.check(
    "unengaged, the batch objective is the scalar objective row for row on the received draw; the approach "
    "moves both (null: the pair with no approach)",
    _sa_uv1 is not None and np.allclose(_sa_uv1[0], _sa_uv1[1], rtol=1e-12, atol=1e-9)
    and np.allclose(_sa_uv0[0], _sa_uv0[1], rtol=1e-12, atol=1e-9) and not np.allclose(_sa_uv1[0], _sa_uv0[0]),
    f"{_sa_uv1} null {_sa_uv0}",
)

# The run generator books the entry energy runs.received adds: each bin's excess
# under the configured maximum. So an on/off pump (min == max), whose received
# entry is capped at its level, books none and its band stamp shows none, while
# a modulating one books the entry's. Null: no approach books nothing.
_sa_ofp, _sa_ofd, _sa_oft, _sa_ofa, _sa_of1, _sa_of0 = _sa_plants["on/off pump, min == max"]
_sa_mdp, _, _, _sa_mda, _sa_md1, _sa_md0 = _sa_plants["space-only solve"]
_sa_ofband = _sa_dr.solve_band(_sa_ofd, _sa_ofp, _sa_NS(plan_writes_power=lambda: False), _sa_oft).as_dict()
R.check(
    "the run generator books the entry energy runs.received adds: none on an on/off pump (min == max), whose "
    "band stamp shows none, nor one read at a level above its maximum (never a negative entry), the entry's "
    "above the floor on a modulating one; none with no approach",
    bool(_sa_of1.booked) and all(b == 0.0 for b in _sa_of1.booked) and _sa_ofa.entry_kwh(1.25) > 0.0
    and _sa_ofband["approach_kwh"] == 0.0 and _sa_ofa.entry_kwh(2.0, 1.25) == 0.0
    and bool(_sa_md1.booked) and all(b == _sa_mda.entry_kwh(_sa_runs.floor_kw(0.53)) > 0.0 for b in _sa_md1.booked)
    and all(b == 0.0 for b in _sa_of0.booked + _sa_md0.booked),
    f"on/off {_sa_of1.booked[:2]} band {_sa_ofband['approach_kwh']} modulating {_sa_md1.booked[:2]} null {_sa_md0.booked[:2]}",
)

# 7, the coordinator's wiring: the pending prediction it files for the live
# step carries the expected draw (the accuracy sample's predicted power, the
# cost error, the defrost derate's delivered ratio), and the day-ahead promise
# is costed on the received schedule. Null: the same coordinator with no
# learned approach files the shipped total and the shipped schedule.
def _sa_coord(runs_n, **config):
    """A coordinator whose window learned ``runs_n`` series-D runs, scaled to its own floor."""
    c = _t2_coord(**config)
    params = getattr(c, "_ctx", c)._thermal_params
    k = params.min_electrical_power / 0.53
    t = _sa_feed(c._accuracy.draw, [(0.02, 0.0, 0.0)], params=params)
    for _ in range(runs_n):
        t = _sa_feed(c._accuracy.draw, [(d * k, a * k, h) for d, a, h in _sa_run()], t, params)
    c._current_action = {**c._current_action, "power": params.min_electrical_power, "dhw_power": 0.0}
    c._pending_prediction = None
    with _sa_frozen_now(t):
        c._record_accuracy()
    return c, params.min_electrical_power


import contextlib as _sa_cl  # noqa: E402
from unittest import mock as _sa_mock  # noqa: E402


@_sa_cl.contextmanager
def _sa_frozen_now(epoch_s):
    """The coordinator's clock at ``epoch_s``: the learned run's clock reads it."""
    at = datetime.fromtimestamp(epoch_s, tz=timezone.utc)
    with _sa_mock.patch("heatpump_optimizer.coordinator.dt_util.now", lambda *a: at):
        yield


_sa_c1, _sa_f = _sa_coord(5)
_sa_c0, _ = _sa_coord(0)
_sa_pend1, _sa_pend0 = _sa_c1._pending_prediction["power"], _sa_c0._pending_prediction["power"]


def _sa_promise(c, f):
    """The space schedule the coordinator files as the day-ahead promise of a plan with one run."""
    seen = []
    c._mode = "auto"
    c._file_dhw_lead_predictions = lambda *a: None
    c._accuracy.note_promise = lambda *a: seen.append(list(a[3]))
    plan = _sa_NS(sensor_trajectory=lambda _two: [21.0] * 5, power_schedule=[0.0, f, 0.0, 0.0, 0.0],
                           dhw_power_schedule=[0.0] * 5, prices=[0.1] * 5)
    c._file_lead_predictions(plan, datetime(2026, 1, 10, tzinfo=timezone.utc))
    return seen[0] if seen else None


_sa_prom1, _sa_prom0 = _sa_promise(_sa_c1, _sa_f), _sa_promise(_sa_c0, _sa_f)
R.check(
    "the coordinator files the expected draw as the interval's predicted power, above the shipped floor on an "
    "entry, and the promise costed on the received schedule; with no learned approach the shipped total and "
    "the shipped schedule",
    _sa_pend1 > 1.5 * _sa_f and _sa_pend0 == _sa_f
    and _sa_prom1 is not None and _sa_prom1[1] > 1.5 * _sa_f and _sa_prom0 == [0.0, _sa_f, 0.0, 0.0, 0.0],
    f"pending {_sa_pend1} null {_sa_pend0} floor {_sa_f} promise {_sa_prom1} null {_sa_prom0}",
)

# The COP fold of the interval the coordinator filed inside the approach reads
# it as off its ask; the same fold with no learned approach does not.
def _sa_cop(c):
    c._measured_power = 1.2
    return learners_of(c)._fold_cop(c._accuracy.draw)


_sa_cop1, _sa_cop0 = _sa_cop(_sa_c1), _sa_cop(_sa_c0)
# A charge between two space runs moves the run clock (``fold``'s ``charged``):
# the run after it is an entry, its sample inside the profile adds no window pair.
_sa_ch = _sa_dr.DrawRange.from_dict(_sa_d.as_dict())
_sa_cht = _sa_feed(_sa_ch, [(0.53, 0.53, 0.0)] * 2, _sa_t)
_sa_dr.fold(_sa_ch, 1.4, (0.0, 1.0), _SA_P, frozen=False, distorted=False, defrost=False, span=_sa_dr.Span(_sa_cht, _sa_cht + 300, True))
_sa_chn = len(_sa_ch.samples)
_sa_feed(_sa_ch, [(1.25, 0.53, 0.0)], _sa_cht + 300)
R.check(
    "the COP fold refuses the interval filed inside the approach as off its ask, and not with none learned; a "
    "charge between two space runs leaves the second an entry",
    _sa_cop1 == _SA_OFF_ASK and _sa_cop0 != _SA_OFF_ASK and len(_sa_ch.samples) == _sa_chn
    and _sa_ch.approach.entered_s == _sa_cht + 300,
    f"cop {_sa_cop1} null {_sa_cop0} pairs {_sa_chn}->{len(_sa_ch.samples)}",
)

# The fabric learner's tracking gate reads the expected draw: an entry metered
# at series D's first-step level is kept (the metered figure, less no hot
# water); with no learned approach the same reading is tracking and skipped.
def _sa_fabric(runs_n):
    c, f = _sa_coord(runs_n, heat_pump_power_entity="sensor.hp_power")
    c._measured_power = 1.2 * f / 0.53
    return c._interval_space_power(), c._measured_power


_sa_fab1, _sa_fab0 = _sa_fabric(5), _sa_fabric(0)
R.check(
    "the fabric interval of an entry inside the learned approach keeps its metered space figure; with none "
    "learned the tracking gate skips it (spike s3)",
    _sa_fab1[0] == _sa_fab1[1] and _sa_fab0[0] is None,
    f"kept {_sa_fab1} null {_sa_fab0}",
)

# The power meter row (D12): the coordinator's own fold (_record_accuracy, the
# pending prediction's split and the meter read at its close) learns the
# approach where a meter is mapped. Where none is (_measured_power None, as the
# power reading leaves it) it learns none, so every solve reads no approach, and
# its run clock still runs. A dwell the meter saw on hot water moves only the
# clock, so a space run after a charge is an entry on either row.
def _sa_cycle(c, split, drawn, t, charged=False):
    """One settled interval through the coordinator's fold: filed at ``t``, the meter read at ``t`` + 5 min."""
    c._pending_prediction = {"when": datetime.fromtimestamp(t, timezone.utc), "split": split,
                             "power": sum(split), "flow_command": None, "mode": None}
    c._measured_power = drawn
    with _sa_frozen_now(t + _SA_STEP_S), _sa_mk.patch("heatpump_optimizer.heat_energy.ran_hot_water", lambda a: charged):
        c._record_accuracy()
    return t + _SA_STEP_S


def _sa_metered(mapped):
    c = _t2_coord(**({"heat_pump_power_entity": "sensor.hp_power"} if mapped else {}))
    params = getattr(c, "_ctx", c)._thermal_params
    k, read = params.min_electrical_power / 0.53, (lambda kw: kw) if mapped else (lambda kw: None)
    t = _sa_cycle(c, (0.0, 0.0), read(0.02), 1.0e9)
    for _ in range(5):
        for w, a, h in _sa_run():
            t = _sa_cycle(c, (a * k, h), read(w * k), t)
    learned = _sa_dr.solve_approach(c._accuracy.draw, params, t)
    t = _sa_cycle(c, (0.53 * k, 0.0), read(0.53 * k), t)
    t = _sa_cycle(c, (0.0, 1.0), read(1.4 * k), t, charged=True)
    entry = t
    _sa_cycle(c, (0.53 * k, 0.0), read(1.25 * k), t)
    return learned, c._accuracy.draw.approach.entered_s == entry, c._accuracy.draw.approach.running


_sa_mt1, _sa_mt0 = _sa_metered(True), _sa_metered(False)
R.check(
    "the coordinator's fold learns the approach with a power meter mapped and none with it omitted, whose run "
    "clock still runs; a space run after a dwell the meter saw on hot water is an entry on both",
    _sa_mt1[0] is not None and _sa_mt1[0].entry.size > 0 and _sa_mt1[1]
    and _sa_mt0[0] is None and _sa_mt0[1] and _sa_mt0[2] is True,
    f"mapped {_sa_mt1} omitted {_sa_mt0}",
)

# The plan's band stamp carries the learned entry energy, and the status
# sensor's pump_min_power row shows it. Null: none learned stamps None.
from heatpump_optimizer import sensor as _sa_sensor  # noqa: E402

_SA_CAP = _sa_NS(plan_writes_power=lambda: False)
_sa_band1 = _sa_dr.solve_band(_sa_d, _SA_P, _SA_CAP, _sa_t).as_dict()
_sa_band0 = _sa_dr.solve_band(_sa_none, _SA_P, _SA_CAP, 1e9).as_dict()
R.check(
    "the solve band stamps the learned entry energy above the floor and pump_min_power shows it; none learned "
    "stamps None",
    abs(_sa_band1["approach_kwh"] - round(_sa_a.entry_kwh(0.53), 3)) < 1e-9 and _sa_band0["approach_kwh"] is None
    and _sa_sensor._pump_min_power(_sa_band1)["pump_min_power"]["approach_kwh"] == _sa_band1["approach_kwh"],
    f"{_sa_band1['approach_kwh']} null {_sa_band0['approach_kwh']}",
)

# Under a priced stop the received draw passes through the stop's share after
# the approach (design note s6): delivered_space of runs.received, never the
# reverse. Null: with no approach it is delivered_space of the shipped plan.
from heatpump_optimizer import duty_legs as _sa_legs  # noqa: E402

_sa_opt._approach = _sa_a
_sa_hw = np.array([0.0, 0.0, 1.0, 0.0])
_sa_av = np.array([1.0, 0.5, 1.0, 1.0])
_sa_st = _sa_om._shipped_and_received(_sa_opt, _sa_plan, _sa_hw, _sa_av)[2]
_sa_want = _sa_legs.delivered_space(_sa_runs.received(_sa_plan, _sa_hw, _sa_a, dt=0.25, p_max=3.0), _sa_hw, _sa_av, _sa_om._duty_floor(_sa_opt))
_sa_opt._approach = None
_sa_st0 = _sa_om._shipped_and_received(_sa_opt, _sa_plan, _sa_hw, _sa_av)[2]
R.check(
    "under a priced stop the received draw is the stop's share of the approach's draw; with no approach, of "
    "the shipped plan",
    np.array_equal(_sa_st, _sa_want) and not np.array_equal(_sa_st, _sa_st0)
    and np.array_equal(_sa_st0, _sa_legs.delivered_space(_sa_plan, _sa_hw, _sa_av, _sa_om._duty_floor(_sa_opt))),
    f"{_sa_st} vs {_sa_st0}",
)

# 5. The generator: with no approach the masks are the base's; with one, a
# run out of a pause books the entry's energy, so the committed plan runs
# fewer floor steps for the same relaxed energy.
_sa_q, _sa_pr = np.full(12, 0.3), np.linspace(0.1, 0.3, 12)
_sa_m0 = _sa_runs.candidates(_sa_q, _sa_pr, 0.53, 3.0, 0.05, dt=0.25)
_sa_m00 = _sa_runs.candidates(_sa_q, _sa_pr, 0.53, 3.0, 0.05, dt=0.25, entry_kwh=0.0)
_sa_m1 = _sa_runs.candidates(_sa_q, _sa_pr, 0.53, 3.0, 0.05, dt=0.25, entry_kwh=_sa_a.entry_kwh(0.53))
# Rule: a mask's energy is its floor steps at 0.53 kW x 0.25 h plus the entry's
# energy per run begun out of a pause; the commit ends within half a floor step
# of the relaxed plan's 0.9 kWh. Null: the same rule on the base masks with no entry.
def _sa_energy(mask, entry):
    begun = int(np.sum(mask & ~np.r_[False, mask[:-1]]))
    return float(mask.sum()) * 0.53 * 0.25 + begun * entry


R.check(
    "runs.commit: no entry energy leaves the masks equal; with the learned entry the tightest mask's floor "
    "steps plus one entry per run out of a pause meet the relaxed energy within half a floor step",
    all(np.array_equal(a, b) for a, b in zip(_sa_m0, _sa_m00)) and len(_sa_m0) == len(_sa_m00)
    and abs(_sa_energy(_sa_m1[0], _sa_a.entry_kwh(0.53)) - 0.9) <= 0.53 * 0.25 / 2
    and abs(_sa_energy(_sa_m0[0], 0.0) - 0.9) <= 0.53 * 0.25 / 2 and int(_sa_m1[0].sum()) < int(_sa_m0[0].sum()),
    f"{[int(m.sum()) for m in _sa_m0]} vs {[int(m.sum()) for m in _sa_m1]}, "
    f"energy {_sa_energy(_sa_m1[0], _sa_a.entry_kwh(0.53))}",
)

# 7. The axis: the expected draw at an entry is the received total, which the
# accuracy sample pairs with the meter; the COP judge refuses the interval; an
# entry sample inside the profile adds no pair to the window. Null: no profile.
_sa_e = _sa_dr.DrawRange.from_dict(_sa_d.as_dict())
_sa_exp = _sa_dr.expect(_sa_e, (0.53, 0.0), _SA_P, _sa_t, 0.25)
_sa_in = _sa_dr.inside_approach(_sa_e)
_sa_n = _sa_dr.DrawRange.from_dict(_sa_none.as_dict())
_sa_exp0 = _sa_dr.expect(_sa_n, (0.53, 0.0), _SA_P, 1e9, 0.25)
_sa_pairs = len(_sa_e.samples)
_sa_feed(_sa_e, [(1.25, 0.53, 0.0)], _sa_t)
R.check(
    "the expected draw of an entry step is the received total and flags the step inside the approach; the "
    "COP judge refuses it as off its ask; its sample adds no window pair. Null: no profile expects the "
    "shipped total, flags nothing, and the judge reads the floor as before",
    abs(_sa_exp - float(np.mean(_sa_a.entry[:3]))) < 1e-9 and _sa_in == _sa_exp
    and _SaCop.judge_floor(_sa_exp, 1.2, _sa_NS(flow_lift_power_floor_kw=0.2, min_electrical_power=0.53, max_electrical_power=3.0), None, False, True) == _SA_OFF_ASK
    and _SaCop.judge_floor(_sa_exp, 1.2, _sa_NS(flow_lift_power_floor_kw=0.2, min_electrical_power=0.53, max_electrical_power=3.0), None, False, False) is None
    and len(_sa_e.samples) == _sa_pairs
    and _sa_exp0 == 0.53 and _sa_dr.inside_approach(_sa_n) is None,
    f"expected {_sa_exp} null {_sa_exp0} pairs {_sa_pairs}->{len(_sa_e.samples)}",
)

# 8. The solve's wiring. Both coordinator roads into the optimizer are the
# scheduled record and the what-if scratch solve. Each hands SolveInputs the
# profile draw_range.solve_approach reads off the coordinator's own window,
# for that road's params, at the solve's instant. The optimizer prices that
# field (inputs.approach) and nothing else. Null: a coordinator that learned
# no runs hands None on both roads.
from heatpump_optimizer import whatif as _sa_whatif  # noqa: E402
from heatpump_optimizer.plan_step import plan_step_start as _sa_pss  # noqa: E402


def _sa_roads(c):
    """The approach each solve road hands the optimizer, each beside
    solve_approach's own answer for that road's params at that instant."""
    now = _sa_pss(dt_util.now())
    horizon = c._forecast_arrays(now)
    rec = c._solve_record(now, horizon)
    config, params, state = c._solve_hubs(len(horizon.prices))
    w_inputs = c._whatif_solve({}, config, params, state, horizon, now, False, _br_co._capture_whatif(c, horizon, params, now))[1]
    w_params = _sa_whatif.scratch_copies(config, params, {})[1]
    return (rec.inputs.approach, _sa_dr.solve_approach(c._accuracy.draw, rec.params, now.timestamp()),
            w_inputs.approach, _sa_dr.solve_approach(c._accuracy.draw, w_params, now.timestamp()))


def _sa_same(a, b):
    """Two profiles agree field by field, neither absent."""
    return (a is not None and b is not None and np.array_equal(a.entry, b.entry)
            and np.array_equal(a.ramp, b.ramp) and a.age_h == b.age_h and a.bin_h == b.bin_h)


_sa_w1, _sa_w0 = _sa_roads(_sa_c1), _sa_roads(_sa_c0)
R.check(
    "the scheduled solve record and the what-if scratch solve hand the optimizer the approach solve_approach "
    "reads off the coordinator's window at the solve's instant, a profile with entry levels; null: the "
    "coordinator that learned no runs hands None on both roads",
    _sa_same(_sa_w1[0], _sa_w1[1]) and _sa_same(_sa_w1[2], _sa_w1[3]) and _sa_w1[0].entry.size > 0
    and _sa_w0 == (None, None, None, None),
    f"record {_sa_w1[0]} want {_sa_w1[1]}; what-if {_sa_w1[2]} want {_sa_w1[3]}; null {_sa_w0}",
)


R.section("#3795: the seen-sets hold the persisted retention window")
from plants import _t2_quarterly  # noqa: E402
# -- #3795: the seen-sets hold the persisted retention window, no more -----
# `store_payload` keeps the newest days of each set, so a restart bounded
# them and an uptime did not: one long-lived learner kept every day it had
# ever folded. The window is read off the payload (what a restart keeps),
# never restated here, and the production constant is checked against it.
from datetime import date as _ret_date, timedelta as _ret_timedelta  # noqa: E402

from heatpump_optimizer import price_model as _ret_pm  # noqa: E402


def _ret_days(count):
    return [
        (_ret_date(2026, 1, 1) + _ret_timedelta(days=d)).isoformat()
        for d in range(count)
    ]


def _ret_folded(count):
    """One learner, never restarted, folding `count` quarter-resolution days."""
    learner = _ret_pm.PriceShapeLearner()
    for day in _ret_days(count):
        learner.fold(_t2_quarterly(day))
    return learner


_RET_BEYOND = 30
_ret_probe = _ret_pm.PriceShapeLearner()
_ret_probe.days_seen = set(_ret_days(1000))
_RET_WINDOW = len(_ret_probe.store_payload()["days_seen"])
R.check(
    "#3795: the retention constant is the window the payload persists",
    getattr(_ret_pm, "DAYS_SEEN_RETENTION", None) == _RET_WINDOW
    and 0 < _RET_WINDOW < 1000,
    f"constant {getattr(_ret_pm, 'DAYS_SEEN_RETENTION', None)!r} "
    f"payload keeps {_RET_WINDOW}",
)

_ret_long = _ret_folded(_RET_WINDOW + _RET_BEYOND)
_ret_newest = set(_ret_days(_RET_WINDOW + _RET_BEYOND)[-_RET_WINDOW:])
R.check(
    "#3795: after window+N folded days both seen-sets hold the newest window",
    _ret_long.days_seen == _ret_newest
    and _ret_long.quarter_days_seen == _ret_newest,
    f"days {len(_ret_long.days_seen)} qdays {len(_ret_long.quarter_days_seen)} "
    f"window {_RET_WINDOW} -- an uptime must hold what a restart would",
)
R.check(
    "#3795: the bound re-folds nothing -- every day entered the model once",
    sum(_ret_long.model.days) == _RET_WINDOW + _RET_BEYOND
    and sum(_ret_long.model.quarter_days) == _RET_WINDOW + _RET_BEYOND
    and _ret_long.fold(_t2_quarterly(max(_ret_newest))) is False,
    f"model days {_ret_long.model.days} quarter days "
    f"{_ret_long.model.quarter_days} over {_RET_WINDOW + _RET_BEYOND} folds",
)

_ret_loaded = _ret_pm.PriceShapeLearner()
_ret_loaded.restore(
    {
        "model": {},
        "days_seen": _ret_days(_RET_WINDOW + _RET_BEYOND),
        "quarter_days_seen": _ret_days(_RET_WINDOW + _RET_BEYOND),
    }
)
R.check(
    "#3795: a stored list longer than the window is pruned on load",
    _ret_loaded.days_seen == _ret_newest
    and _ret_loaded.quarter_days_seen == _ret_newest,
    f"days {len(_ret_loaded.days_seen)} qdays "
    f"{len(_ret_loaded.quarter_days_seen)} window {_RET_WINDOW}",
)

# Null control: inside the window the bound evicts nothing, on either path.
_ret_exact = _ret_folded(_RET_WINDOW)
_ret_exact_loaded = _ret_pm.PriceShapeLearner()
_ret_exact_loaded.restore(
    {"model": {}, "days_seen": _ret_days(_RET_WINDOW),
     "quarter_days_seen": _ret_days(_RET_WINDOW - 1)}
)
R.check(
    "#3795 null: exactly a window of days is kept whole, folded or loaded",
    _ret_exact.days_seen == set(_ret_days(_RET_WINDOW))
    and _ret_exact.quarter_days_seen == set(_ret_days(_RET_WINDOW))
    and _ret_exact_loaded.days_seen == set(_ret_days(_RET_WINDOW))
    and _ret_exact_loaded.quarter_days_seen == set(_ret_days(_RET_WINDOW - 1)),
    f"folded {len(_ret_exact.days_seen)}/{len(_ret_exact.quarter_days_seen)} "
    f"loaded {len(_ret_exact_loaded.days_seen)}/"
    f"{len(_ret_exact_loaded.quarter_days_seen)} window {_RET_WINDOW}",
)

# The previous release persisted the newest 90 days of each set. That literal
# is the stored state of every install in the field, so it is stated here:
# a narrower window would forget days a restart used to remember.
_RET_PREVIOUS_RELEASE_DAYS = 90
_ret_previous = _ret_pm.PriceShapeLearner()
_ret_previous.restore(
    {
        "model": {},
        "days_seen": _ret_days(_RET_PREVIOUS_RELEASE_DAYS),
        "quarter_days_seen": _ret_days(_RET_PREVIOUS_RELEASE_DAYS),
    }
)
R.check(
    "#3795: a full list the previous release stored loads whole",
    _ret_previous.days_seen == set(_ret_days(_RET_PREVIOUS_RELEASE_DAYS))
    and _ret_previous.quarter_days_seen
    == set(_ret_days(_RET_PREVIOUS_RELEASE_DAYS))
    and _RET_WINDOW == _RET_PREVIOUS_RELEASE_DAYS,
    f"days {len(_ret_previous.days_seen)} qdays "
    f"{len(_ret_previous.quarter_days_seen)} window {_RET_WINDOW}",
)

R.section("firewood's estimated cost against the planned saving (R11-OWNER-WOOD-COST-SAVING)")
# Owner ruling 2026-12-02: the planned saving subtracts each heat source's
# planned fuel (``optimizer._planned_fuel_sek``); wood's is its price per kWh
# times the free-heat series the kernel saw. The objective never weighs it, so
# the plan is the unpriced one; without a price, or without a fire forecast,
# the saving is the base's bit for bit. Both solve paths: space-only and the
# hot-water joint solve.
import dataclasses as _wc_dc  # noqa: E402

from profiles import DT as _WC_DT, house as _wc_house, prices as _wc_prices  # noqa: E402
from profiles import solve_inputs as _wc_inputs, weather as _wc_weather  # noqa: E402

_WcState, _WC_WOOD = _dsp_om.ThermalState, _dsp_om.WOOD_SOURCE

_WC_START = datetime(2026, 1, 15)
_WC_HOURS = 6


def _wc_solve(dhw: bool, price: float | None, fire: bool = True):
    """One six-hour solve with a two-hour fading burn (``fire``), wood priced
    at ``price`` per kWh or unpriced; (result, the burn's kWh)."""
    cfg = _wc_house(two_zone=False, dhw=dhw)
    params = _dsp_om.ThermalParameters.from_config(cfg)
    params.dhw_enabled = dhw
    opt = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(params), _dsp_om.OptimizationConfig(
        horizon_hours=_WC_HOURS, time_step_minutes=15, target_temp=cfg["target_temperature"],
        min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"]))
    n = int(_WC_HOURS / _WC_DT)
    outdoor, wind, rain, solar = (np.asarray(a, dtype=float)[:n] for a in _wc_weather("winter_cold", _WC_START))
    burn = int(2.0 / _WC_DT)
    ext = np.array([8.0 * (1.0 - i / burn) if i < burn else 0.0 for i in range(n)]) if fire else None
    state = _WcState(
        room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(outdoor[0]),
        upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
        dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0)
    inputs = _wc_inputs(
        initial_state=state, prices=np.asarray(_wc_prices("winter_typical", _WC_START), dtype=float)[:n],
        outdoor_temps=outdoor, wind_speeds=wind, precipitation=rain, solar_radiation=solar,
        start_time=_WC_START, external_heat_kw=ext)
    if price is not None:
        inputs = _wc_dc.replace(inputs, forecast=_wc_dc.replace(inputs.forecast, fuel_sek_per_kwh={_WC_WOOD: price}))
    return opt.optimize(inputs=inputs), (float(np.sum(ext)) * _WC_DT if fire else 0.0)


_wc_h = SimpleNamespace(external_heat_kw=np.full(4, 2.0), dt=0.25)
_wc_planned = tuple(_dsp_om._planned_fuel_sek(SimpleNamespace(**vars(_wc_h), fuel_sek_per_kwh=costs))
                    for costs in (None, {_WC_WOOD: None}, {"gas": 1.0}, {_WC_WOOD: 0.5}))
R.check(
    "planned fuel lists only a priced, registered supplier: no price, a None price or an unregistered source plan none",
    _wc_planned == ({}, {}, {}, {_WC_WOOD: 0.5 * 8.0 * 0.25}),
    repr(_wc_planned),
)

for _wc_dhw in (False, True):
    _wc_path = "hot-water joint solve" if _wc_dhw else "space-only solve"
    (_wc_base, _wc_kwh), (_wc_p1, _), (_wc_p2, _) = (_wc_solve(_wc_dhw, p) for p in (None, 0.5, 1.0))
    _wc_drop1 = _wc_base.predicted_savings - _wc_p1.predicted_savings
    _wc_drop2 = _wc_base.predicted_savings - _wc_p2.predicted_savings
    R.check(
        f"{_wc_path}: a priced fire lowers the planned saving by price x the burn's kWh, "
        "and doubling the price doubles the drop",
        _wc_kwh > 0 and abs(_wc_drop1 - 0.5 * _wc_kwh) < 1e-9 and abs(_wc_drop2 - 2.0 * _wc_drop1) < 1e-9
        and _wc_p1.fuel_cost == {_WC_WOOD: 0.5 * _wc_kwh},
        f"kWh {_wc_kwh} drops {_wc_drop1} {_wc_drop2} fuel {_wc_p1.fuel_cost}",
    )
    R.check(
        f"{_wc_path}: the firewood price moves no plan: schedules and objective equal the unpriced solve's",
        _wc_p2.power_schedule == _wc_base.power_schedule
        and _wc_p2.dhw_power_schedule == _wc_base.dhw_power_schedule
        and _wc_p2.objective_value == _wc_base.objective_value
        and _wc_p2.predicted_cost == _wc_base.predicted_cost,
        f"{_wc_p2.objective_value} vs {_wc_base.objective_value}",
    )
    (_wc_cold, _), (_wc_cold_priced, _) = (_wc_solve(_wc_dhw, p, fire=False) for p in (None, 0.5))
    R.check(
        f"{_wc_path}: no price, or a price with no fire forecast, keeps the saving bit for bit",
        _wc_base.fuel_cost == {} and _wc_cold.fuel_cost == {}
        and _wc_cold_priced.fuel_cost == {_WC_WOOD: 0.0}
        and _wc_cold_priced.predicted_savings == _wc_cold.predicted_savings,
        f"{_wc_cold_priced.predicted_savings!r} vs {_wc_cold.predicted_savings!r}",
    )


R.section("The descent's capacity threshold (R11-HOTFIX-SOLVE-COST)")
# A descent (optimizer._descent_pair) prices the capacity threshold as a
# softplus DESCENT_HINGE_KW wide (tariff.threshold_excess); the objective a
# plan is scored by keeps the hard hinge. The twins stay row-for-row
# identical on both arms, which is what keeps the solver's iterate path.
from heatpump_optimizer.tariff import (  # noqa: E402
    DESCENT_HINGE_KW as _hz_w,
    PeakBilling as _HzBill,
    peak_cost as _hz_exact,
    peak_cost_batch as _hz_batch,
    peak_cost_smooth as _hz_smooth,
    threshold_excess as _hz_excess,
)
from heatpump_optimizer.thermal_model import ThermalState as _HzState  # noqa: E402
from profiles import house as _hz_house, prices as _hz_prices, weather as _hz_weather  # noqa: E402

R.check(
    "the descent's softplus width is the design's 0.002 kW; a wider one "
    "moves more plans further",
    _hz_w == 0.002,
    f"DESCENT_HINGE_KW = {_hz_w!r}",
)
# Rule: the softplus sits hinge_kw * ln 2 above the hard hinge at the
# threshold and meets it a kilowatt either side (threshold_excess's bound).
_hz_soft = _hz_excess(np.array([2.0, 3.0, 4.0]), 3.0, _hz_w)
R.check(
    "the descent's threshold excess is the hard hinge but for at most "
    "hinge_kw * ln 2, reached at the threshold",
    abs(_hz_soft[1] - _hz_w * np.log(2.0)) < 1e-12
    and abs(_hz_soft[0]) < 1e-12 and abs(_hz_soft[2] - 1.0) < 1e-12,
    f"excess at 2, 3, 4 kW over 3 kW: {_hz_soft.tolist()}",
)

# Rule: per (offset, window, factors) arm, row b of the batch equals the
# scalar on row b's plan, under the softplus width; rows span separated
# peaks, a plateau, windows on and just off the threshold, and none above.
_hz_rng = np.random.default_rng(43)
_hz_rows = np.vstack([
    _hz_rng.uniform(0.0, 9.0, size=96),
    np.full(96, 7.0),
    np.full(96, 1.5),
    np.full(96, 1.499),
    _hz_rng.uniform(0.0, 2.5, size=96),
])
_hz_base = np.full(96, 1.5)
_hz_facs = np.tile(np.array([1.0, 0.0, 0.5, 1.0]), 24)
_hz_bad = []
for _hz_off in (0, 1, 3):
    for _hz_win in (60, 15, 45):
        for _hz_fac in (None, _hz_facs[: 96 // max(1, _hz_win // 15)]):
            _hz_bill = _HzBill(3.0, 20.0, _hz_win, 0.25, 3, _hz_off, window_factors=_hz_fac)
            _hz_got = _hz_batch(_hz_rows, _hz_base, _hz_bill, _hz_w)
            _hz_bad += [
                f"off={_hz_off} win={_hz_win} row={b}" for b in range(_hz_rows.shape[0])
                if _hz_got[b] != _hz_smooth(_hz_rows[b], _hz_base, _hz_bill, _hz_w)]
R.check(
    "peak_cost_batch is peak_cost_smooth on every row under the descent's "
    "softplus threshold, bit for bit",
    not _hz_bad,
    f"first divergences: {_hz_bad[:3]}",
)

_hz_opt = _DspOpt(
    _DspTM(_DspTP.from_config(_hz_house(two_zone=False))),
    _DspCfg(peak_price_per_kw=20.0, peak_threshold_kw=3.0),
)
_hz_cap, _hz_capb = _hz_opt._grid_terms(96, 0.25)
_hz_load = _hz_opt.config.baseline_load_array(96)
_hz_on = np.full(96, 3.0) - _hz_load  # every hourly window exactly on the threshold
_hz_pb = _hz_opt._peak_billing(96, 0.25, None)
R.check(
    "the scored capacity term keeps the hard threshold, and a descent's "
    "takes the softplus, scalar and batch alike",
    _hz_cap(_hz_on) == _hz_smooth(_hz_on, _hz_load, _hz_pb) == _hz_exact(_hz_on, _hz_load, _hz_pb) == 0.0
    and _hz_capb(_hz_on[None, :])[0] == 0.0
    and _hz_cap(_hz_on, "relaxed") == _hz_smooth(_hz_on, _hz_load, _hz_pb, _hz_w) > 0.0
    and _hz_capb(_hz_on[None, :], "unpriced")[0] == _hz_cap(_hz_on, "unpriced"),
    f"scored {_hz_cap(_hz_on)!r}, descent {_hz_cap(_hz_on, 'relaxed')!r}",
)


class _HzCaptured(Exception):
    """Ends optimize() at the multi-start, once its objective pair is held."""


def _hz_capture():
    """The production with-DHW objective twins from one real capacity-tariff solve."""
    params = _DspTP.from_config(_hz_house(two_zone=False))
    params.dhw_enabled = True
    opt = _DspOpt(_DspTM(params), _DspCfg(
        horizon_hours=24, time_step_minutes=15,
        peak_price_per_kw=60.0, peak_threshold_kw=0.5))
    start = datetime(2026, 1, 15, 0, 45)
    pr = _hz_prices("winter_typical", start)[:96]
    ot, wi, ra, so = (np.asarray(a, dtype=float)[:96] for a in _hz_weather("winter_cold", start))
    held = {}

    def _msm(objective, candidates, bounds, *a, **kw):
        held.update(objective=objective, batch=kw.get("batch_objective"), args=kw.get("args", a))
        raise _HzCaptured

    orig = _dsp_om._multi_start_minimize
    _dsp_om._multi_start_minimize = _msm
    try:
        opt.optimize(inputs=solve_inputs(
            initial_state=_HzState(
                room_temperature=21.0, slab_temperature=22.0,
                outdoor_temperature=float(ot[0]), upper_floor_temperature=21.0,
                lower_floor_temperature=21.0, dhw_temperature=50.0,
                dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0),
            prices=pr, outdoor_temps=ot, wind_speeds=wi, precipitation=ra,
            solar_radiation=so, start_time=start))
    except _HzCaptured:
        pass
    finally:
        _dsp_om._multi_start_minimize = orig
    return held


# Flat plans in 0.05 kW steps walk the metering windows across the
# threshold, where the softplus and the hard hinge differ; the reach check
# is the walk's own precondition.
_hz_held = _hz_capture()
_hz_grid = np.repeat(np.arange(0.0, 6.0, 0.05)[:, None], 96, axis=1)
_hz_obj, _hz_args = _hz_held["objective"], _hz_held["args"]
_hz_vals = _hz_held["batch"](_hz_grid, *_hz_args, descent="relaxed")
_hz_rows_d = [float(_hz_obj(row, *_hz_args, descent="relaxed")) for row in _hz_grid]
R.check(
    "the objective twins agree row for row, bit for bit, on a descent",
    [float(v) for v in _hz_vals] == _hz_rows_d,
    f"first divergences: {[i for i, v in enumerate(_hz_vals) if float(v) != _hz_rows_d[i]][:3]}",
)
R.check(
    "and that walk reaches the threshold, where a descent prices "
    "differently from the scored objective",
    any(_hz_rows_d[i] != float(_hz_obj(row, *_hz_args)) for i, row in enumerate(_hz_grid)),
    "no row's descent objective differs from its scored one",
)

R.section("R11-SEAM-solver-coopt: a first solve publishes at most each descent arm alone")
# Rests on outside pull request 3529 (Bankaifan's two descents). The stage
# shipped the lower plan per stage call, and the hot-water re-plans after it
# were handed that plan. So a solve could publish above one descent arm run
# alone through every stage call. Where a stop is priced and no pin or
# throttled cap can re-solve after it, the first solve runs each arm through
# every call and ships the lowest. The house is the finder's
# (dev/audit/harnesses/r11_honest_starts_runs.py, scan mode, price phase 30).
# At -2 degC the duty-cycle install published 0.06 above its operand arm on
# all four kernel classes the design measured.
import heatpump_optimizer.optimizer as _sco_om  # noqa: E402

_SCO_PAIR, _SCO_OFF, _SCO_STEPS = (1.0, 0.0), (501.0, 0.0), np.arange(96)
_sco_real_plans, _sco_real_better = _sco_om._relaxed_plans, _sco_om._better_objective


def _sco_rank(got):
    """The score an arm ranks on (``_better_objective``): the objective plus the priced hot-water shortfall."""
    return float(got.objective_value) + getattr(got, "dhw_breach_cost", 0.0)


_sco_real_owd = _sco_om.HeatPumpOptimizer._optimize_with_dhw
_sco_real_caps = _sco_om.HeatPumpOptimizer._build_space_power_caps


def _sco_solve(clamp=False, pair=_SCO_PAIR, cost=0.3, valve="none", pins=None):
    """The scan's house at -2 degC: the optimizer and its published result."""
    params = _sco_om.ThermalParameters()
    params.mixing_valve_mode, params.buffer_tank_volume = valve, 750.0
    params.valve_write_configured = valve == "smart_write"
    params.min_electrical_power, params.max_electrical_power, params.dhw_enabled = 1.5, 5.5, True
    cfg = _sco_om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=cost)
    cfg.duty_switch_stop_probability, cfg.duty_switch_off_seconds = pair, _SCO_OFF
    opt = _sco_om.HeatPumpOptimizer(_sco_om.ThermalModel(params), cfg)
    outdoor = -2.0 + 3.0 * np.sin(2 * np.pi * (_SCO_STEPS - 50) / 96.0)
    return opt, opt.optimize(inputs=solve_inputs(
        initial_state=_sco_om.ThermalState(
            room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
            slab_temperature=21.0, outdoor_temperature=float(outdoor[0]), buffer_tank_temperature=30.0,
            dhw_temperature=45.0, dhw_hours_since_legionella=20.0),
        prices=1.3 + 0.9 * np.sin(2 * np.pi * (_SCO_STEPS - 30) / 96.0), outdoor_temps=outdoor,
        start_time=datetime(2026, 1, 10, tzinfo=timezone.utc), dhw_pins=pins))


def _sco_arm(arm, caps=None):
    """``arm`` alone, or both: each one descends both and keeps one, never the
    production arm switch, so a mutant of that switch moves one side only.
    Returns the solve, each stage call's (starts, arm, plans, result), the score
    of each arm ranked against its incumbent, and each multi-start's descents that really ran. ``caps`` stands in for
    ``_build_space_power_caps``."""
    calls, scored, descents, ran = [], [], [], []
    real_multi, minimize = _sco_om._multi_start_minimize, _sco_om._scoped_minimize

    def multi(objective, starts, bounds, **kw):
        before = len(ran)
        got = real_multi(objective, starts, bounds, **kw)
        descents.append(len(ran) - before)
        return got

    def plans(*args):
        res, relaxed = _sco_real_plans(*(args if arm == "both" else args[:6]))
        calls.append((len(args[4]), args[6] if len(args) > 6 else "both", len(relaxed), res is not None))
        return res, {"operand": relaxed[:1], "unpriced": relaxed[-1:]}.get(arm, relaxed)

    def better(left, right):
        scored.append(_sco_rank(right))
        return _sco_real_better(left, right)

    _sco_om._relaxed_plans, _sco_om._better_objective = plans, better
    _sco_om._multi_start_minimize, _sco_om._scoped_minimize = multi, lambda *a, **k: ran.append(1) or minimize(*a, **k)
    _sco_om.HeatPumpOptimizer._build_space_power_caps = caps or _sco_real_caps
    try:
        return _sco_solve(), calls, scored, descents
    finally:
        _sco_om._multi_start_minimize, _sco_om._scoped_minimize = real_multi, minimize
        _sco_om._relaxed_plans, _sco_om._better_objective = _sco_real_plans, _sco_real_better
        _sco_om.HeatPumpOptimizer._build_space_power_caps = _sco_real_caps


def _sco_same(a, b):
    return (a is None and b is None) or (a is not None and b is not None and np.array_equal(a, b))


_sco = {arm: _sco_arm(arm) for arm in ("both", "operand", "unpriced")}
_sco_of = {arm: _sco_rank(got[0][1]) for arm, got in _sco.items()}
_sco_win = min(("operand", "unpriced"), key=_sco_of.get)
R.check(
    "a first solve with a stop priced publishes at most each descent arm run alone "
    "through every stage call (R11-SEAM-solver-coopt; Bankaifan, pull request 3529)",
    _sco_of["both"] <= min(_sco_of["operand"], _sco_of["unpriced"]) + 1e-9,
    f"{_sco_of}",
)
_sco_both_opt, _sco_calls, _sco_scored, _sco_descents = _sco["both"][0][0], *_sco["both"][1:]
R.check(
    "the branched solve scores the operand and the unpriced arm exactly as each runs alone, "
    "descends once from the first call's starts, one descent and its result per single-arm stage call, "
    "and ships the winning arm's availability and hot-water requirement (R11-SEAM-solver-coopt)",
    _sco_scored[:2] == [_sco_of["operand"], _sco_of["unpriced"]] and len(_sco_scored) == 3  # then the all-off arm
    and sum(n > 2 for n in _sco_descents) == 2  # the relaxed and the unpriced descent, once each: a single arm's repeat runs none
    and all(plans == (2 if arm == "both" else 1) and res for _, arm, plans, res in _sco_calls)
    and {arm for _, arm, *_ in _sco_calls} == {"both", "operand", "unpriced"}
    and _sco_same(_sco_both_opt._space_avail, _sco[_sco_win][0][0]._space_avail)
    and _sco_same(_sco_both_opt._dhw_requirement, _sco[_sco_win][0][0]._dhw_requirement),
    f"scored {_sco_scored} arms {_sco_of} calls {_sco_calls} descents {_sco_descents} winner {_sco_win}",
)

# ``_lowest_arm`` alone, with a ``through`` that records the state each arm
# starts from and leaves its own, and keeps what the production arm keeps (``_arm_state``).
_sco_lo_opt = SimpleNamespace(_space_avail="entry avail", _dhw_requirement="entry requirement")
_sco_lo_seen = []


def _sco_lo_through(arm):
    _sco_lo_seen.append((arm, _sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement))
    _sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement = f"avail {arm}", f"requirement {arm}"
    kept = _sco_om._arm_state(_sco_lo_opt)
    return SimpleNamespace(objective_value=_sco_lo_scores[arm], dhw_breach_cost=0.0, status="optimal", arm=arm, kept=kept)


_sco_lo_scores = {"off": 4.0, "both": 3.0, "operand": 1.0, "unpriced": 2.0}


_sco_lo = getattr(_sco_om, "_lowest_arm", None)
_sco_lo_branched = _sco_lo and _sco_lo(_sco_lo_opt, _sco_lo_through, True)
_sco_lo_state = (_sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement)
_sco_lo_entries = list(_sco_lo_seen)
_sco_lo_seen.clear()
_sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement = "entry avail", "entry requirement"
_sco_lo_plain = _sco_lo and _sco_lo(_sco_lo_opt, _sco_lo_through, False)
R.check(
    "each descent arm starts from the solve's entry availability and requirement, the lowest ships with "
    "its own, and an unbranched solve runs the both arm alone (R11-SEAM-solver-coopt)",
    _sco_lo is not None
    and [a for a, *_ in _sco_lo_entries] == ["off", "both", "operand", "unpriced"]
    and all(entry[1:] == ("entry avail", "entry requirement") for entry in _sco_lo_entries)
    and _sco_lo_branched.arm == "operand"
    and _sco_lo_state == ("avail operand", "requirement operand")
    and [a for a, *_ in _sco_lo_seen] == ["off", "both"] and _sco_lo_plain.arm == "both",
    f"{_sco_lo_entries} {_sco_lo_state} {_sco_lo_seen}",
)
# The all-off arm (D0-s3-02) runs first and
# ships only where it scores lower than every descended arm by the 1e-9 tie
# margin: on a tie the descended plan ships, with its own state restored.
_sco_lo_off = []
for _sco_lo_scores["off"] in (0.5, 1.0, 1.0 - 2e-9):
    _sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement = "entry avail", "entry requirement"
    _sco_lo_seen.clear()
    _sco_lo_off.append((_sco_lo(_sco_lo_opt, _sco_lo_through, True).arm, _sco_lo_opt._space_avail,
                        _sco_lo(_sco_lo_opt, _sco_lo_through, False).arm))
_sco_lo_scores["off"] = 4.0
R.check(
    "the all-off arm ships, with its own state, only where it scores lower than every descended arm by more "
    "than the 1e-9 tie margin; a tie ships the descended plan (D0-s3-02)",
    _sco_lo_off == [("off", "avail off", "off"), ("operand", "avail operand", "off"), ("off", "avail off", "off")],
    f"{_sco_lo_off}",
)
_sco_flags = []


def _sco_flagged(self, h, planner):
    _sco_flags.append(getattr(h, "branch_descents", None))
    return _sco_real_owd(self, h, planner)


def _sco_unbranched(self, h, planner):
    """``_optimize_with_dhw`` as a solve that never branches over the arms."""
    return _sco_real_owd(self, _hdr_with(h, branch_descents=False) if hasattr(h, "branch_descents") else h, planner)


def _sco_caps(throttling):
    """``_build_space_power_caps`` as an install whose space power is capped."""
    return lambda self, n, *a: (throttling, np.full(n, 5.5), None)


def _sco_with(owd, throttled=False, **kw):
    _sco_om.HeatPumpOptimizer._optimize_with_dhw = owd
    if throttled:
        _sco_om.HeatPumpOptimizer._build_space_power_caps = _sco_caps(True)
    try:
        return _sco_solve(**kw)[1]
    finally:
        _sco_om.HeatPumpOptimizer._optimize_with_dhw = _sco_real_owd
        _sco_om.HeatPumpOptimizer._build_space_power_caps = _sco_real_caps


# Running every arm from the same first stage call must not publish above the
# solve that never branches. An arm set without the both arm did, by 0.1152 on
# the modulating clamped install at -2 degC (the design's fix2).
_sco_mod_branched = _sco_with(_sco_flagged, clamp=True)
_sco_mod_today = _sco_with(_sco_unbranched, clamp=True)
R.check(
    "a branched first solve publishes at most the same solve unbranched, and only the first "
    "solve branches (R11-SEAM-solver-coopt; Bankaifan, pull request 3529)",
    float(_sco_mod_branched.objective_value) <= float(_sco_mod_today.objective_value) + 1e-9
    and _sco_flags[:1] == [True] and not any(_sco_flags[1:]),
    f"{_sco_mod_branched.objective_value} {_sco_mod_today.objective_value} {_sco_flags}",
)
# The flag's on side under a cap. ``power_caps`` exists on an install that
# does not throttle whenever extra caps, a blocked mode or an Off window is
# set. No cap repair follows there, so its first solve still branches and
# publishes at most each arm run alone under the same cap.
_sco_flags.clear()
_sco_om.HeatPumpOptimizer._optimize_with_dhw = _sco_flagged
try:
    _sco_capped = {arm: _sco_arm(arm, _sco_caps(False))[0][1] for arm in ("both", "operand", "unpriced")}
finally:
    _sco_om.HeatPumpOptimizer._optimize_with_dhw = _sco_real_owd
_sco_capped_of = {arm: _sco_rank(got) for arm, got in _sco_capped.items()}
R.check(
    "a first solve under a space-power cap that does not throttle still branches over the "
    "descent arms and publishes at most each arm run alone (R11-SEAM-solver-coopt; Bankaifan, "
    "pull request 3529)",
    _sco_flags[:1] == [True]
    and _sco_capped_of["both"] <= min(_sco_capped_of["operand"], _sco_capped_of["unpriced"]) + 1e-9,
    f"{_sco_capped_of} {_sco_flags}",
)

# The flag's off side. A manual pin, a throttled cap, an unpriced stop or an
# unpriced start leaves every solve on today's path, bit for bit. A smart_write
# valve on the store throttles, so its first solve, its hold candidate and its
# cap repair all stay there.
_sco_off = {}
for _sco_cell, _sco_kw in (
    ("pinned", {"pins": np.r_[np.zeros(4), np.full(92, np.nan)]}),
    ("throttled", {"throttled": True}),
    ("no stop", {"pair": (0.0, 0.0)}),
    ("no start", {"cost": 0.0}),
    ("store", {"valve": "smart_write"}),
):
    _sco_flags.clear()
    _sco_on = _sco_with(_sco_flagged, **_sco_kw)
    _sco_plain = _sco_with(_sco_unbranched, **_sco_kw)
    _sco_off[_sco_cell] = (list(_sco_flags), _sco_on.power_schedule == _sco_plain.power_schedule
                           and _sco_on.dhw_power_schedule == _sco_plain.dhw_power_schedule
                           and _sco_on.objective_value == _sco_plain.objective_value
                           and _sco_on.status == _sco_plain.status)
R.check(
    "no solve branches over the descent arms under a manual pin, a throttled cap, no priced "
    "stop or no priced start, and each ships today's plan bit for bit (R11-SEAM-solver-coopt)",
    all(flags and not any(flags) and same for flags, same in _sco_off.values())
    and len(_sco_off["store"][0]) >= 2,
    f"{_sco_off}",
)
# Each descent's relaxed plans are held in its own box, whatever ends its
# multi-start returns: the operand's in the headroom, the unpriced one's in
# the bound no stop cuts, each arm alone as in both. The multi-start is
# stubbed to return an end below zero and past both boxes.
_sco_box_cfg = _sco_om.OptimizationConfig(cycling_cost=0.3)
_sco_box_cfg.duty_switch_stop_probability, _sco_box_cfg.duty_switch_off_seconds = _SCO_PAIR, _SCO_OFF
_sco_box_opt = _sco_om.HeatPumpOptimizer(_sco_om.ThermalModel(_sco_om.ThermalParameters()), _sco_box_cfg)
_sco_box_scope = ([(0.0, 9.0)] * 3, lambda *a, **k: 0.0, lambda *a, **k: np.zeros(1), None)
_sco_real_ms = _sco_om._multi_start_minimize
_sco_om._multi_start_minimize = lambda *a, **k: SimpleNamespace(x=np.zeros(3), ends=np.array([[-0.5, 3.0, 0.75]]), evaluations=1)
try:
    _sco_box = {arm: [end.tolist() for p in _sco_om._relaxed_plans(
        _sco_box_opt, lambda start: (np.array([1.0, 2.0, 0.5]), _sco_box_scope), _sco_box_scope,
        np.full(3, 2.5), [np.zeros(3)], np.zeros(3), arm)[1] for end in p] for arm in ("both", "operand", "unpriced")}
finally:
    _sco_om._multi_start_minimize = _sco_real_ms
R.check(
    "each descent's relaxed plan is clipped into its own box, the operand's to the headroom and "
    "the unpriced one's to the bound no stop cuts, alone or both (R11-SEAM-solver-coopt)",
    _sco_box == {"both": [[0.0, 2.5, 0.75], [0.0, 2.0, 0.5]], "operand": [[0.0, 2.5, 0.75]],
                 "unpriced": [[0.0, 2.0, 0.5]]},
    f"{_sco_box}",
)

R.section("R11-D17-lower-setpoint-max: the published lower-zone set-point stays at or below max_temperature")
# The published lower-zone set-point was min_temp + p_norm * (span + 1.0), so
# a full-power step published it 1.0 K above max_temperature. Cells: zones
# {one, two} x lower emitter {floor, radiators} (radiator_power_fraction 0
# and 1) x max_temperature {default, raised}, power swept below, across and
# past the band. Null arms: one zone publishes no zone set-points; the upper
# spans [min_temp, max_temp].
_zs_bad = []
for _zs_two in (False, True):
    for _zs_frac in (0.0, 1.0):
        for _zs_max in (_dsp_om.OptimizationConfig().max_temp, _dsp_om.OptimizationConfig().max_temp + 2.0):
            _zs_cfg = _dsp_om.OptimizationConfig(max_temp=_zs_max)
            _zs_up, _zs_lo = _dsp_om.HeatPumpOptimizer(
                _dsp_om.ThermalModel(_dsp_om.ThermalParameters(
                    min_electrical_power=1.0, max_electrical_power=6.0,
                    two_zone_enabled=_zs_two, radiator_power_fraction=_zs_frac,
                )),
                _zs_cfg,
            )._zone_setpoints(np.linspace(0.0, 7.0, 15), [None] * 15)
            _zs_ok = (
                (_zs_up, _zs_lo) == ([], []) if not _zs_two else
                max(_zs_lo) == _zs_max
                and min(_zs_lo) == _zs_cfg.min_temp
                and (_zs_up[0], _zs_up[-1]) == (_zs_cfg.min_temp, _zs_max)
            )
            if not _zs_ok:
                _zs_bad.append((_zs_two, _zs_frac, _zs_max, _zs_up, _zs_lo))
R.check(
    "R11-D17-lower-setpoint-max: the published lower-zone set-point never "
    "exceeds max_temperature and reaches it at full power; one zone publishes none",
    not _zs_bad,
    f"{_zs_bad}",
)

R.section("D14-s3-02: the solve an unload cancels, and the forecast both solve builds hand the solve")
# The fixture is this script's own: a coordinator whose refresh reaches the
# solve, with prices and weather for 48 h from the last whole hour.
import worker_deadlines as _uf_wd  # noqa: E402
from heatpump_optimizer.optimizer import ForecastSeries as _UfSeries  # noqa: E402


class _UfHass(FakeHass):
    """Real tasks once a loop runs; the constructor's store loads are closed."""

    def async_create_task(self, coro, name=None, eager_start=None):
        try:
            return _asyncio.get_running_loop().create_task(coro)
        except RuntimeError:
            coro.close()
            return EndedTask()


def _uf_coord(flat=False):
    states = {"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("-5.0", unit="°C")}
    coord = Coord(_UfHass(states), _DsFakeEntry(data={
        "tibber_token": "x", "weather_entity": "weather.home", "heat_pump_switch_entity": "switch.heat_pump",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}))
    coord._skip_solve_once = False
    t0 = _sa_dt.now().replace(minute=0, second=0, microsecond=0) - timedelta(hours=1)
    coord._prices = [{"total": 0.8 if flat else round(0.6 + 0.5 * (h % 12) / 12.0, 4), "starts_at": (t0 + timedelta(hours=h)).isoformat(),
                      "level": "NORMAL"} for h in range(48)]
    coord._weather_forecast = [{"datetime": (t0 + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 3.0,
                                "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    coord._solar_radiation_forecast = [0.0] * 48

    async def _none():
        return None

    for name in ("_update_current_state", "_fetch_tibber_prices", "_fetch_weather_forecast",
                 "_fetch_solar_forecast", "_async_learn_price_shape"):
        setattr(coord, name, _none)
    return coord


_uf_wd.unload_mid_solve(R, _uf_coord)
_uf_plan = _uf_wd.shortened_solves(R, _uf_coord)
_uf_wd.pace_kept(R, _uf_coord, _uf_plan)

# ForecastArrays.series() folded the two field-by-field ForecastSeries builds:
# the scheduled build and the what-if hand their solves the horizon's own series.
_uf_c = _uf_coord()
_uf_mod = sys.modules[type(_uf_c).__module__]
_uf_now = _sa_dt.now()
_uf_h = _uf_c._forecast_arrays(_uf_now)
_uf_cfg, _uf_par, _uf_st = _uf_c._solve_hubs(len(_uf_h.prices))
_uf_builds = {
    "live": _uf_c._solve_record(_uf_mod.plan_step_start(_uf_now), _uf_h).inputs.forecast,
    "whatif": _uf_c._whatif_solve({}, _uf_cfg, _uf_par, _uf_st, _uf_h, _uf_now, False, _br_co._capture_whatif(_uf_c, _uf_h, _uf_par, _uf_now))[1].forecast,
}
_uf_names = ("prices", "outdoor_temps", "wind_speeds", "precipitation", "solar_radiation",
             "price_known", "pv_surplus", "price_sigma")
_uf_bad = {k: ["type"] if not isinstance(fc, _UfSeries) else
           [n for n in _uf_names if not np.array_equal(getattr(fc, n), getattr(_uf_h, n))]
           + ([] if (fc.humidity is None) == (_uf_mod._humidity_with_data(_uf_h.humidity) is None) else ["humidity"])
           for k, fc in _uf_builds.items()}
R.check(
    "the scheduled build and the what-if hand their solves the horizon's forecast series",
    _uf_bad == {"live": [], "whatif": []} and len(_uf_h.prices) > 0,
    f"mismatched fields {_uf_bad}; steps {len(_uf_h.prices)}",
)

# --- R11-D12-clamped-caps: a per-step cap under p_min on a clamped install ----
# On a clamped (on/off) install a step whose composed cap sits under the
# compressor's floor is off for both channels, and the cost is reported
# through power_cap_breach_c: the ceiling wins (design/r11-d12-clamped-caps).
# Every row below solves the golden house (no wall clock) at p_min 3.0, p_max
# 3.5; the cap is 2.1 kW unless a row says otherwise. Each D12 axis the
# change reaches is one row; cooling and the control surfaces do not reach it.
import golden as _cc_golden  # noqa: E402
from profiles import solve_inputs as _cc_inputs  # noqa: E402
from heatpump_optimizer import const as _cc_c  # noqa: E402
from heatpump_optimizer import runs as _cc_runs  # noqa: E402
from heatpump_optimizer import silent_mode as _cc_silent  # noqa: E402

_CC_PMIN, _CC_PMAX, _CC_CAP = 3.0, 3.5, 2.1
_CC_VALVE = {_cc_c.CONF_MIXING_VALVE_MODE: "smart_write", _cc_c.CONF_MIXING_VALVE_TARGET: 22.0}


def _cc_solve(cap=_CC_CAP, *, dhw=True, clamp=True, pmin=_CC_PMIN, two_zone=False, cfg=None,
              state=None, pins=None, ext=None, humidity=None, weather="winter_cold",
              again_less=0.0):
    """One golden solve; ``cap`` a kW scalar for every step, an array, or None. A cap repair's re-solve is judged ``again_less`` cheaper."""
    sc = _cc_golden.make(
        dhw=dhw, two_zone=two_zone, weather_profile=weather,
        config_overrides={"buffer_tank_volume": 0.0, **(cfg or {})},
        opt_overrides={"clamp_planned_levels": clamp},
        param_overrides={"min_electrical_power": pmin, "max_electrical_power": _CC_PMAX},
        state_overrides=state)
    n = len(sc["prices"])
    caps = None if cap is None else (np.full(n, float(cap)) if np.isscalar(cap) else np.asarray(cap, dtype=float))
    seen = {}
    opt = sc["optimizer"]
    real_repair = opt._repair_throttled_buffer_caps

    def repair(weather_, init, result, power_caps, *a):
        *a, solve = a
        def solved(starts):
            got = solve(starts)
            got.objective_value -= again_less
            seen.setdefault("again", []).append(got)
            seen.setdefault("caps", []).append(np.array(power_caps, dtype=float))
            return seen["again"][-1]
        out = real_repair(weather_, init, result, power_caps, *a, solved)
        seen["repair"], seen["kept"] = np.array(power_caps, dtype=float), out
        return out

    opt._repair_throttled_buffer_caps = repair
    res = opt.optimize(inputs=_cc_inputs(
        initial_state=sc["state"], prices=sc["prices"], outdoor_temps=sc["outdoor"],
        wind_speeds=sc["wind"], precipitation=sc["rain"], solar_radiation=sc["solar"],
        start_time=_cc_golden.START, power_caps_extra=caps, dhw_pins=pins,
        external_heat_kw=ext, humidity=humidity))
    space = np.asarray(res.power_schedule, dtype=float)
    dhw_kw = np.asarray(res.dhw_power_schedule or np.zeros_like(space), dtype=float)
    total = space + dhw_kw
    cap_v = np.full(n, np.inf) if caps is None else caps
    return SimpleNamespace(
        res=res, space=space, dhw=dhw_kw, total=total, caps=cap_v, n=n, sc=sc,
        over=int(np.sum(total > cap_v + 1e-3)),
        sub=int(np.sum((total > 1e-6) & (total < pmin - 1e-3))),
        breach=res.predictive_info.get("power_cap_breach_c"),
        repair=seen.get("repair"), again=seen.get("again", []), caps_again=seen.get("caps", []), kept=seen.get("kept"))


def _cc_holds(row, name):
    """The ruling's three facts on a capped clamped row: under every cap, never
    in (0, p_min), and the shortfall reported."""
    R.check(
        f"clamped caps {name}: space + DHW stay under the cap at every step, none in (0, p_min), the breach is reported",
        row.over == 0 and row.sub == 0 and row.breach is not None and float(row.breach) > 0.0,
        f"over={row.over} sub={row.sub} breach={row.breach} max={float(row.total.max()):.3f}",
    )


# The predicate's unit rows (runs.py): identity on no floor, no caps or no
# sub-floor step; the union; a short mask padded to the caps' length.
_cc_off = np.array([True, False, False])
R.check(
    "clamped caps: the Off-mask predicate returns its own argument when there is no floor, no cap or no sub-floor step",
    _cc_runs.off_under_floor(_cc_off, [1.0, 1.0, 1.0], None) is _cc_off
    and _cc_runs.off_under_floor(_cc_off, None, 3.0) is _cc_off
    and _cc_runs.off_under_floor(_cc_off, [3.0, 3.5, 3.0], 3.0) is _cc_off
    and _cc_runs.off_under_floor(None, [3.0, 3.5], 3.0) is None,
)
R.check(
    "clamped caps: a cap within float noise of the floor, or exactly 1e-9 under it, is not under it",
    _cc_runs.off_under_floor(None, [3.0 - 1e-12], 3.0) is None
    and _cc_runs.off_under_floor(None, [3.0 - 1e-9], 3.0) is None
    and _cc_runs.off_under_floor(None, [3.0 - 2e-9], 3.0) is not None,
)
R.check(
    "clamped caps: a cap under the floor joins the Off mask; a short mask is padded, never truncated",
    _cc_runs.off_under_floor(_cc_off, [3.5, 2.1, 3.5, 2.9999], 3.0).tolist() == [True, True, False, True]
    and _cc_runs.off_under_floor(None, [2.1, 3.0], 3.0).tolist() == [True, False]
    and _cc_runs.off_under_floor(np.array([False, False, False, True]), [2.1], 3.0).tolist() == [True, False, False, True],
    str(_cc_runs.off_under_floor(_cc_off, [3.5, 2.1, 3.5, 2.9999], 3.0)),
)

# Matrix A's source axis: the silent window, the fuse guard and the capacity
# envelope each produce the cap through their own production code.
_cc_c0 = _cc_solve()
_cc_holds(_cc_c0, "C0 (control: DHW, no buffer, all-day cap)")
R.check(
    "clamped caps C0: an all-day sub-floor cap plans no hot water at all",
    float(_cc_c0.dhw.sum()) == 0.0, f"{float(_cc_c0.dhw.sum()) * 0.25:.3f} kWh",
)
_cc_holds(_cc_solve(dhw=False), "C0 without DHW")
_cc_silent_caps = _cc_silent.caps(_cc_golden.START, 96, 0.25, _cc_silent.parse_windows("00:00-23:59"), 0.6, _CC_PMAX)
_cc_holds(_cc_solve(_cc_silent_caps), "silent-sourced (silent_mode.caps, fraction 0.6)")
_cc_fuse = _DsConfig.from_mapping({_cc_c.CONF_MAIN_FUSE_A: 9.13, _cc_c.CONF_MAIN_FUSE_PHASES: 1}).fuse_kw()
_cc_holds(_cc_solve(np.clip(np.full(96, _cc_fuse), 0.0, None)), f"fuse-sourced ({_cc_fuse:.2f} kW, one phase)")
_cc_env_host = SimpleNamespace(
    _config=SimpleNamespace(capacity_curve_enabled=True),
    _thermal_params=SimpleNamespace(max_electrical_power=_CC_PMAX, charge_offset_space_k=0.0, pump_max_outlet_c=None),
    _current_state=SimpleNamespace(buffer_tank_temperature=35.0),
    _capacity_envelope={b: (0.5, 10_000) for b in range(-20, 20)},
)
_cc_env_row = _cc_golden.make(param_overrides={"min_electrical_power": _CC_PMIN, "max_electrical_power": _CC_PMAX})
_cc_env_caps = Coord._capacity_caps(with_learners(_cc_env_host), _cc_env_row["outdoor"], None, _cc_env_row["optimizer"].model)
_cc_holds(_cc_solve(_cc_env_caps), "envelope-sourced (_capacity_caps on its floor)")

# The modulation and floor axes: a pump that can duty-cycle, or whose floor is
# under the cap, keeps planning the capped steps (the predicate's floor is None
# or nothing is under it).
_cc_mod = _cc_solve(clamp=False)
R.check(
    "clamped caps: a modulating pump keeps running at the capped steps, under the cap (null row)",
    _cc_mod.over == 0 and float(_cc_mod.space.sum()) > 1.0, f"over={_cc_mod.over} space={float(_cc_mod.space.sum()):.3f}",
)
_cc_low = _cc_solve(pmin=1.2)
R.check(
    "clamped caps: a clamped pump whose floor is under the cap keeps running at it (null row)",
    _cc_low.over == 0 and _cc_low.sub == 0 and float(_cc_low.space.sum()) > 1.0,
    f"over={_cc_low.over} sub={_cc_low.sub} space={float(_cc_low.space.sum()):.3f}",
)

# A negative external cap is no cap below zero: it reads as 0, so the space
# ceiling the solve sees is never under 0 (the builder clips it).
_cc_neg_steps = np.arange(96) < 4
_cc_neg = _cc_solve(np.where(_cc_neg_steps, -1.0, _CC_PMAX), clamp=False)
_cc_neg_caps = _cc_neg.sc["optimizer"]._build_space_power_caps(96, np.where(_cc_neg_steps, -1.0, _CC_PMAX), False)[1]
R.check(
    "clamped caps: a negative external cap reads as 0 in the space ceiling, and the plan stays at 0 there",
    _cc_neg_caps is not None and float(_cc_neg_caps.min()) == 0.0
    and float(np.abs(_cc_neg.space[:4]).max()) <= 1e-9,
    f"ceiling min={None if _cc_neg_caps is None else float(_cc_neg_caps.min())} space[:4]={_cc_neg.space[:4].tolist()}",
)

# The D12 axes (Matrix B): mixing valve, buffer, zones, secondary heat,
# optional sensors, emitters, combi store.
_cc_holds(_cc_solve(cfg=_CC_VALVE), "V1 (mixing valve throttling)")
_cc_holds(_cc_solve(cfg={**_CC_VALVE, "buffer_tank_volume": 200.0}), "V2 (valve + 200 L buffer)")
_cc_holds(_cc_solve(cfg={"buffer_tank_volume": 200.0}), "B1 (200 L buffer, no valve)")
_cc_holds(_cc_solve(two_zone=True), "Z1 (two zones)")
_cc_holds(_cc_solve(ext=np.full(96, 1.0)), "X1 (secondary heat, 1 kW)")
_cc_holds(_cc_solve(humidity=np.full(96, 85.0)), "S1 (humidity sensor present)")
_cc_holds(_cc_solve(cfg={
    _cc_c.CONF_BUILDING_PRESET_ENABLED: True, _cc_c.CONF_BUILDING_STRUCTURE: "concrete_slab",
    _cc_c.CONF_BUILDING_ERA: "1980_2005", _cc_c.CONF_BUILDING_FOUNDATION: "none",
    _cc_c.CONF_UPPER_EMITTER: "floor", _cc_c.CONF_LOWER_EMITTER: "floor"}), "E1 (floor emitters, slab preset)")
_cc_holds(_cc_solve(cfg={_cc_c.CONF_COMBI_STORE: _cc_c.COMBI_STORE_LAYERED}), "K1 (combi DHW store)")

# V3: the throttled-buffer repair lowers a cap under p_min after the Off door
# has read the caps; with no external cap at all, such a step is off too.
_cc_v3_cfg = {**_CC_VALVE, "buffer_tank_volume": 50.0, _cc_c.CONF_BUFFER_MAX_TEMP: 45.0}
_cc_v3 = _cc_solve(None, cfg=_cc_v3_cfg, state={"buffer_tank_temperature": 44.5}, weather="winter_mild")
_cc_v3_rep = _cc_v3.repair
_cc_v3_over = lambda row: int(np.sum(row.space > row.repair[: row.n] + 1e-3))
_cc_v3_under = _cc_solve(None, cfg=_cc_v3_cfg, state={"buffer_tank_temperature": 44.5}, weather="winter_mild", again_less=10.0)
R.check(
    "clamped caps V3: a repaired buffer cap is 0 or at least p_min, none of the plan in (0, p_min), and the repair keeps "
    "the re-solve with the least refused heat; null: discounting objective still yields to less refused heat",
    _cc_v3_rep is not None
    and not bool(np.any((_cc_v3_rep > 1e-9) & (_cc_v3_rep < _CC_PMIN - 1e-9)))
    and _cc_v3.sub == 0 and len(_cc_v3.again) >= 2 and _cc_v3.kept is _cc_v3.again[-1]
    and bool(np.all(_cc_v3.space <= _cc_v3.caps_again[-1][: _cc_v3.n] + 1e-3))
    and _cc_v3_under.kept is _cc_v3_under.again[-1]
    and bool(np.all(_cc_v3_under.space <= _cc_v3_under.caps_again[-1][: _cc_v3.n] + 1e-3)),
    "repair=None" if _cc_v3_rep is None else
    f"sub-floor repaired={int(np.sum((_cc_v3_rep > 1e-9) & (_cc_v3_rep < _CC_PMIN - 1e-9)))} "
    f"over-repair={_cc_v3_over(_cc_v3)} sub={_cc_v3.sub} kept={_cc_v3.kept.objective_value} "
    f"again={[r.objective_value for r in _cc_v3.again]}, null {_cc_v3_under.kept.objective_value} {[r.objective_value for r in _cc_v3_under.again]}",
)
R.check(
    "clamped caps V3: the row reaches the repair's zeroing (not vacuous)",
    _cc_v3_rep is not None and bool(np.any(_cc_v3_rep <= 1e-9)),
    "no repaired cap reads 0" if _cc_v3_rep is not None else "repair not run",
)
# V4 (null): where the pump's floor is under every repaired cap, the floor
# zeroes nothing the repair lowered.
_cc_v4 = _cc_solve(None, pmin=1.2, cfg=_cc_v3_cfg, state={"buffer_tank_temperature": 44.5}, weather="winter_mild")
R.check(
    "clamped caps V4: at p_min 1.2 the same throttled buffer repair zeroes no cap (null row)",
    _cc_v4.repair is not None and bool(np.all(_cc_v4.repair > 1e-9)),
    "repair=None" if _cc_v4.repair is None else f"min repaired={float(_cc_v4.repair.min()):.3f}",
)

# L0/L1: the anti-legionella cycle moves out of capped steps; with none left
# it is not placed, and with no cap it is (the control).
_cc_leg = {_cc_c.CONF_DHW_LEGIONELLA_ENABLED: True, _cc_c.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 7}
_cc_l1 = _cc_solve(cfg=_cc_leg, state={"dhw_hours_since_legionella": 7 * 24 - 8.0})
_cc_l0 = _cc_solve(None, cfg=_cc_leg, state={"dhw_hours_since_legionella": 7 * 24 - 8.0})
_cc_l1_info, _cc_l0_info = _cc_l1.res.predictive_info, _cc_l0.res.predictive_info
R.check(
    "clamped caps L1: no anti-legionella cycle is placed when every step is capped under p_min; L0 places it uncapped",
    _cc_l1_info.get("dhw_legionella_step_hour") is None and _cc_l1.over == 0
    and _cc_l0_info.get("dhw_legionella_due") is True and _cc_l0_info.get("dhw_legionella_step_hour") is not None,
    f"L1 hour={_cc_l1_info.get('dhw_legionella_step_hour')} over={_cc_l1.over}; "
    f"L0 due={_cc_l0_info.get('dhw_legionella_due')} hour={_cc_l0_info.get('dhw_legionella_step_hour')}",
)

# F1: a manual DHW force-on pin loses to a sub-floor cap; at a cap of p_min
# (the control) the same pin is planned. Steps 40-43: a pin in the first two
# hours ships nothing even uncapped (the design's F-note), so it would pin nothing.
_cc_pins = np.full(96, np.nan)
_cc_pins[40:44] = 1.0
_cc_pin_steps = (np.arange(96) >= 40) & (np.arange(96) < 44)
_cc_f1 = _cc_solve(cap=np.where(_cc_pin_steps, _CC_CAP, _CC_PMAX), pins=_cc_pins)
_cc_f0 = _cc_solve(cap=np.where(_cc_pin_steps, _CC_PMIN, _CC_PMAX), pins=_cc_pins)
R.check(
    "clamped caps F1: a DHW force-on pin at a sub-floor cap step ships no hot water there and the shortfall is reported; at p_min it runs",
    float(_cc_f1.dhw[40:44].sum()) == 0.0 and _cc_f1.over == 0 and _cc_f1.breach is not None
    and float(_cc_f0.dhw[40:44].sum()) > 0.0,
    f"F1 dhw@pin={float(_cc_f1.dhw[40:44].sum()):.3f} over={_cc_f1.over} breach={_cc_f1.breach}; "
    f"F0 dhw@pin={float(_cc_f0.dhw[40:44].sum()):.3f}",
)

# P1/P2: a partial window (the first 32 steps): hot water is re-bought outside
# it, and the shortfall the window leaves in the tank is reported (D6-s6-01).
_cc_part = np.where(np.arange(96) < 32, _CC_CAP, _CC_PMAX)
_cc_p1 = _cc_solve(_cc_part)
_cc_p1_short = float(np.max(np.asarray(_cc_p1.sc["optimizer"]._dhw_requirement)
                            - np.asarray(_cc_p1.res.dhw_temp_trajectory)[1:]))
R.check(
    "clamped caps P1: a partial window plans hot water only outside it, nothing over the cap, and reports the tank it leaves short",
    _cc_p1.over == 0 and _cc_p1.sub == 0 and float(_cc_p1.dhw[:32].sum()) == 0.0
    and float(_cc_p1.dhw[32:].sum()) > 0.0 and _cc_p1_short > 0.5
    and _cc_p1.res.predictive_info.get("dhw_floor_breach_c") == round(_cc_p1_short, 3),
    f"over={_cc_p1.over} sub={_cc_p1.sub} dhw_in={float(_cc_p1.dhw[:32].sum()):.3f} "
    f"dhw_out={float(_cc_p1.dhw[32:].sum()):.3f} floor_breach={_cc_p1.res.predictive_info.get('dhw_floor_breach_c')}",
)
_cc_p2 = _cc_solve(_cc_part, dhw=False)
R.check(
    "clamped caps P2: a partial window without DHW keeps space under the cap and off the band's gap",
    _cc_p2.over == 0 and _cc_p2.sub == 0, f"over={_cc_p2.over} sub={_cc_p2.sub}",
)

# The reason a capped step publishes: no room under the cap reads as the fuse's.
_cc_reasons = _cc_c0.res.space_reasons
_cc_dreasons = _cc_c0.res.dhw_reasons
R.check(
    "clamped caps: a step capped under p_min publishes idle_fuse on both channels",
    all(r == "idle_fuse" for r in _cc_reasons[:96]) and all(r == "idle_fuse" for r in _cc_dreasons[:96]),
    f"space={sorted(set(_cc_reasons))} dhw={sorted(set(_cc_dreasons))}",
)

# --- R11-D12-clamped-floor: the clamped install's floor in the cap sources ---
# The same golden house (p_min 3.0, p_max 3.5). (a) The capacity envelope is
# floored at a clamped pump's p_min, so it trims but never switches the pump
# off; a modulating pump's envelope keeps its CAPACITY_FLOOR_FRACTION floor
# (null). (b) The hot-water block reads the cap per step: a step capped under
# its lowest running level is off for hot water, the rest bound it, so one
# step at 0.0 no longer re-rates every block.
from heatpump_optimizer import dhw_charges as _cf_dch  # noqa: E402
from heatpump_optimizer.plan_step import plan_step_start as _cf_pss  # noqa: E402

_cf_env_floor = Coord._capacity_caps(with_learners(_cc_env_host), _cc_env_row["outdoor"], None, _cc_env_row["optimizer"].model, _CC_PMIN)
_cf_env_high = Coord._capacity_caps(with_learners(_cc_env_host), _cc_env_row["outdoor"], None, _cc_env_row["optimizer"].model, 5.0)
R.check(
    "clamped floor: the envelope cap is floored at a clamped pump's p_min (3.0), at 0.6 of nameplate "
    "(2.1) with no floor handed in, and a floor over nameplate caps nothing",
    _cf_env_floor is not None and float(_cf_env_floor.min()) == _CC_PMIN
    and _cc_env_caps is not None and abs(float(_cc_env_caps.min()) - _CC_CAP) < 1e-9 and _cf_env_high is None,
    f"floor={None if _cf_env_floor is None else float(_cf_env_floor.min())} "
    f"none={None if _cc_env_caps is None else float(_cc_env_caps.min())} high={_cf_env_high}",
)
# A small nameplate (1.5 kW) with no floor handed in: the envelope keeps 0.6 of it, 0.9 kW.
_cf_env_small = Coord._capacity_caps(with_learners(SimpleNamespace(
    _config=SimpleNamespace(capacity_curve_enabled=True), _current_state=_cc_env_host._current_state,
    _thermal_params=SimpleNamespace(max_electrical_power=1.5, charge_offset_space_k=0.0, pump_max_outlet_c=None),
    _capacity_envelope=learners_of(_cc_env_host).capacity_envelope)), _cc_env_row["outdoor"], None, _cc_env_row["optimizer"].model)
R.check(
    "clamped floor: with no floor handed in, a 1.5 kW nameplate's envelope is floored at 0.6 of it (0.9 kW)",
    _cf_env_small is not None and abs(float(_cf_env_small.min()) - 0.9) < 1e-9,
    f"min={None if _cf_env_small is None else float(_cf_env_small.min())}",
)
_cf_env_row = _cc_solve(_cf_env_floor)
R.check(
    "clamped floor: under the envelope floored at p_min the clamped pump keeps heating, under the cap, none in (0, p_min)",
    _cf_env_row.over == 0 and _cf_env_row.sub == 0 and float(_cf_env_row.space.sum()) > 1.0,
    f"over={_cf_env_row.over} sub={_cf_env_row.sub} space={float(_cf_env_row.space.sum()):.3f}",
)


def _cf_coord(modulation):
    """A live coordinator on a learned envelope (every bucket at 0.1 kW
    thermal), 48 hours of flat price and weather: the scheduled solve's road."""
    states = {"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("-5.0", unit="°C")}
    coord = Coord(FakeHass(states), _DsFakeEntry(data={
        "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor", _cc_c.CONF_CAPACITY_CURVE_ENABLED: True,
        _cc_c.CONF_COMPRESSOR_MODULATION: modulation, _cc_c.CONF_HEAT_PUMP_MIN_POWER: _CC_PMIN,
        _cc_c.CONF_HEAT_PUMP_MAX_POWER: _CC_PMAX}))
    t0 = _sa_dt.now().replace(minute=0, second=0, microsecond=0) - timedelta(hours=1)
    coord._prices = [{"total": 1.0, "starts_at": (t0 + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
    coord._weather_forecast = [{"datetime": (t0 + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 3.0,
                                "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    coord._solar_radiation_forecast = [0.0] * 48
    learners_of(coord).capacity_envelope = {b: [0.1, 10] for b in range(-20, 20)}
    now = _sa_dt.now()
    return coord._solve_record(_cf_pss(now), coord._forecast_arrays(now)).inputs.limits.power_caps_extra


_cf_onoff_caps, _cf_mod_caps = _cf_coord(_cc_c.COMPRESSOR_MODULATION_ON_OFF), _cf_coord(_cc_c.COMPRESSOR_MODULATION_MODULATING)
R.check(
    "clamped floor: the scheduled solve hands the optimizer the envelope floored at p_min on an on/off "
    "compressor, and at 0.6 of nameplate on a modulating one (null)",
    _cf_onoff_caps is not None and abs(float(np.min(_cf_onoff_caps)) - _CC_PMIN) < 1e-9
    and _cf_mod_caps is not None and abs(float(np.min(_cf_mod_caps)) - _CC_CAP) < 1e-9,
    f"on_off={None if _cf_onoff_caps is None else float(np.min(_cf_onoff_caps))} "
    f"modulating={None if _cf_mod_caps is None else float(np.min(_cf_mod_caps))}",
)

# (b) and (c): the run levels' unit rows, then the solve.
_cf_lv = _cf_dch.run_levels
_cf_rows = (
    ("modulating, no cap: the floor over 0.8 of nameplate is the run, 0.6 of it the lowest, the mask untouched",
     _cf_lv(3.5, 3.0, False, None, None), (3.0, 1.8, None)),
    ("clamped, no cap: the same levels (the commit stage lifts them)", _cf_lv(3.5, 3.0, True, None, None), (3.0, 1.8, None)),
    ("modulating, caps: a step under the lowest level is off, the rest bound the run",
     _cf_lv(3.5, 3.0, False, [3.5, 0.0, 2.0, 1.0], None), (2.0, 1.8, [False, True, False, True])),
    ("clamped, caps: a step under the floor (2.9 is over the lowest level) is off, the rest bound the run",
     _cf_lv(3.5, 3.0, True, [3.5, 2.9, 2.5, 3.2], None), (3.0, 1.8, [False, True, True, False])),
    ("clamped, a cap at the floor, over 0.8 of nameplate, bounds nothing",
     _cf_lv(3.5, 3.0, True, [3.5, 3.0], None), (3.0, 1.8, None)),
    ("every step capped off: the mask is all off, the run unbounded by them",
     _cf_lv(3.5, 3.0, True, [0.0, 0.0], None), (3.0, 1.8, [True, True])),
    ("a quiet window's off step keeps its place, its cap not read",
     _cf_lv(3.5, 1.2, False, [3.5, 0.9], np.array([False, True])), (2.8, 0.72, [False, True])),
    ("a cap at the lowest level bounds the run there", _cf_lv(3.5, 0.0, False, [0.15, 3.5], None), (0.15, 0.15, None)),
    ("a 0.2 kW nameplate runs at 0.8 of it, over the 0.1 kW planning floor", _cf_lv(0.2, 0.0, False, None, None), (0.16, 0.15, None)),
    ("a clamped 0.05 kW floor under a 0.07 kW cap: the 0.1 kW planning floor wins", _cf_lv(0.2, 0.05, True, [0.07, 3.5], None), (0.1, 0.1, None)),
)


def _cf_same(got, want):
    return (abs(got[0] - want[0]) < 1e-9 and abs(got[1] - want[1]) < 1e-9
            and ((got[2] is None) if want[2] is None else (got[2] is not None and list(map(bool, got[2])) == want[2])))


_cf_bad = [(name, got) for name, got, want in _cf_rows if not _cf_same(got, want)]
R.check(
    f"clamped floor: the hot-water run levels read their domain right ({len(_cf_rows)} rows)",
    not _cf_bad, f"wrong: {_cf_bad}",
)


def _cf_dhw(clamp, pmin, zero_step):
    """The golden solve, uncapped or with one step capped at 0.0."""
    return _cc_solve(None if zero_step is None else np.where(np.arange(96) == zero_step, 0.0, _CC_PMAX), clamp=clamp, pmin=pmin)


for _cf_clamp, _cf_pmin in ((True, _CC_PMIN), (False, _CC_PMIN), (False, 1.2)):
    _cf_free, _cf_one = _cf_dhw(_cf_clamp, _cf_pmin, None), _cf_dhw(_cf_clamp, _cf_pmin, 50)
    _cf_e0, _cf_e1 = float(_cf_free.dhw.sum()) * 0.25, float(_cf_one.dhw.sum()) * 0.25
    R.check(
        f"clamped floor: one step capped at 0.0 (clamped={_cf_clamp}, p_min {_cf_pmin}) leaves the hot-water "
        "energy within one step's charge of the uncapped plan, nothing at the capped step",
        abs(_cf_e1 - _cf_e0) <= _CC_PMAX * 0.25 + 1e-6 and float(_cf_one.dhw[50]) == 0.0 and _cf_one.over == 0,
        f"uncapped {_cf_e0:.2f} kWh, one step at 0.0 {_cf_e1:.2f} kWh, dhw@50={float(_cf_one.dhw[50]):.3f}",
    )



R.section("R11-MUTPIN-battery: the virtual battery's empty-store guards and the slab ceiling's clamp")

# The battery view divides by a store's usable span, its stored energy and its
# standing loss. Each division sits behind a tolerance. At or under it, the
# figure reads empty (SOC 0, round trip 0) or unknowable (autonomy None). The
# bound is inclusive: a figure AT it is the empty case.
from heatpump_optimizer import battery as _mb_bat  # noqa: E402
from heatpump_optimizer import optimizer as _mb_om  # noqa: E402


def _mb_read(fn):
    """What a view property returns, or the division it raised, by name."""
    try:
        return fn()
    except ZeroDivisionError as exc:
        return f"raised {type(exc).__name__}"


def _mb_build(state, *, comfort=(19.0, 23.0), slab_max=None, **fields):
    return _mb_bat.build(
        _mb_om.ThermalParameters(**fields), state,
        comfort_min=comfort[0], comfort_max=comfort[1],
        dhw_min=45.0, dhw_max=60.0, cop=3.0, slab_max=None if slab_max is None else {"slab": slab_max},
    )


# A summer day: outdoors warmer than every zone, so no zone loses heat, and
# the slab is modelled lossless. With no tank store the battery has no
# discharge at all; a DHW tank or a buffer store, losing to a fixed 20 °C,
# still discharges, and its autonomy is a finite figure (the null rows).
_mb_summer = _mb_om.ThermalState(
    room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=25.0,
    upper_floor_temperature=21.0, lower_floor_temperature=21.0,
    dhw_temperature=52.0, buffer_tank_temperature=40.0,
)
_mb_rows = {
    "single zone": {},
    "two zones": {"two_zone_enabled": True},
    "DHW tank": {"dhw_enabled": True},
    "buffer store": {"buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"},
}
_mb_aut = {}
for _mb_name, _mb_fields in _mb_rows.items():
    _mb_v = _mb_build(_mb_summer, **_mb_fields)
    _mb_aut[_mb_name] = (
        _mb_read(lambda: _mb_v.discharge_rate_kw),
        _mb_read(lambda: _mb_v.hours_of_autonomy),
        _mb_read(lambda: _mb_v.as_dict()["hours_of_autonomy"]),
    )
R.check(
    "a battery with no standing loss reports no autonomy rather than dividing by zero, "
    "single- or two-zone (hours_of_autonomy's rate guard)",
    all(_mb_aut[k] == (0.0, None, None) for k in ("single zone", "two zones")),
    f"{_mb_aut}",
)
R.check(
    "and a tank store losing heat in summer still reports a finite autonomy",
    all(
        isinstance(_mb_aut[k][1], float) and _mb_aut[k][0] > 0.0 and _mb_aut[k][1] > 0.0
        for k in ("DHW tank", "buffer store")
    ),
    f"{_mb_aut}",
)

# A comfort band of zero width with the slab's cap at its floor: nothing is
# usable, though the slab still holds heat above it. The state of charge is
# then 0, not a division by an empty span; widening the band is the null row.
_mb_cold = _mb_om.ThermalState(
    room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0,
    upper_floor_temperature=21.0, lower_floor_temperature=21.0,
)
_mb_soc = {}
for _mb_name, _mb_fields in (("single zone", {}), ("two zones", {"two_zone_enabled": True})):
    _mb_flat = _mb_build(_mb_cold, comfort=(21.0, 21.0), slab_max=21.0, **_mb_fields)
    _mb_wide = _mb_build(_mb_cold, comfort=(19.0, 23.0), slab_max=27.0, **_mb_fields)
    _mb_soc[_mb_name] = (
        _mb_read(lambda: _mb_flat.usable_capacity_kwh),
        _mb_read(lambda: _mb_flat.stored_kwh) > 0.0,
        _mb_read(lambda: _mb_flat.soc),
        _mb_read(lambda: _mb_flat.as_dict()["state_of_charge_percent"]),
        _mb_read(lambda: _mb_wide.soc),
    )
R.check(
    "a battery with no usable span reports a state of charge of 0 though it holds heat, "
    "single- or two-zone (VirtualBattery.soc's span guard)",
    all(v[:4] == (0.0, True, 0.0, 0.0) for v in _mb_soc.values()),
    f"{_mb_soc}",
)
R.check(
    "and the same house with a comfort band reports a charge between 0 and 1",
    all(isinstance(v[4], float) and 0.0 < v[4] < 1.0 for v in _mb_soc.values()),
    f"{_mb_soc}",
)

# The tolerances themselves: a store whose usable span, stored energy and
# standing loss sit exactly on them, beside one at twice each.
_mb_edge = {}
for _mb_k in (1.0, 2.0):
    _mb_store = _mb_bat.StorageComponent(
        name="edge", capacity_kwh_per_c=_mb_k * 1e-9, temperature=22.0,
        min_temperature=21.0, max_temperature=22.0,
    )
    _mb_leak = _mb_bat.StorageComponent(
        name="leak", capacity_kwh_per_c=1.0, temperature=22.0,
        min_temperature=21.0, max_temperature=23.0,
        loss_kw_per_c=_mb_k * 1e-6, ambient_temperature=21.0,
    )
    _mb_vb = _mb_bat.VirtualBattery(components=[_mb_store])
    _mb_edge[_mb_k] = {
        "component soc": _mb_store.soc,
        "battery soc": _mb_vb.soc,
        "round trip": _mb_vb.round_trip_efficiency(),
        "autonomy": _mb_bat.VirtualBattery(components=[_mb_leak]).hours_of_autonomy,
    }
R.check(
    "a store AT the tolerances reads empty: span 1e-9 kWh is SOC 0 for the store and "
    "the battery, stored 1e-9 kWh is a round trip of 0, and a 1e-6 kW loss is no autonomy",
    _mb_edge[1.0] == {"component soc": 0.0, "battery soc": 0.0, "round trip": 0.0, "autonomy": None},
    f"{_mb_edge[1.0]}",
)
R.check(
    "and one at twice each is not: a full store, a whole round trip, an autonomy",
    _mb_edge[2.0]["component soc"] == 1.0 and _mb_edge[2.0]["battery soc"] == 1.0
    and _mb_edge[2.0]["round trip"] == 1.0
    and abs(_mb_edge[2.0]["autonomy"] - 5e5) < 1e-3,
    f"{_mb_edge[2.0]}",
)

# The slab's reported ceiling is bounded by the plant's own, whatever cap the
# caller passes: 531 °C is the unclamped settlement cap at the schema's
# minimum transfer, and a 45 °C rating is a low-temperature store. A cap under
# the rating passes through untouched (the null row).
_mb_ceil = {}
for _mb_name, _mb_fields in (("single zone", {}), ("two zones", {"two_zone_enabled": True})):
    for _mb_cap, _mb_rating in ((531.0, 70.0), (531.0, 45.0), (27.0, 70.0)):
        _mb_v = _mb_build(_mb_cold, slab_max=_mb_cap, buffer_max_temp=_mb_rating, **_mb_fields)
        _mb_ceil[(_mb_name, _mb_cap, _mb_rating)] = next(
            c.max_temperature for c in _mb_v.components if c.name == "slab"
        )
R.check(
    "the slab's reported ceiling is clamped to the plant's rating, single- or two-zone "
    "(battery.build's slab clamp)",
    all(v == min(k[1], k[2]) for k, v in _mb_ceil.items())
    and {v for k, v in _mb_ceil.items() if k[1] == 531.0} == {70.0, 45.0},
    f"{_mb_ceil}",
)


R.section("R11-OUTSIDE-RUNS-RESIDUE: the commit stage re-solves only what can move, and revalues nothing")
# ``_resolved_runs`` driven directly on a three-step box with a quadratic
# objective, the batch twin counting the points it values (row 0 of each
# batch is the point itself, ``_fd_rows``). A candidate whose runs box fixes
# every level (a fixed-speed install: floor and ceiling one level) has nothing
# to re-solve; the winner's polish starts where its run stopped, a point that
# run already valued.
_orr_target = np.array([2.5, 0.0, 4.0])


def _orr_scope(valued):
    def objective(x, *_a):
        return float(np.sum((np.asarray(x, float) - _orr_target) ** 2))

    def batch(rows, *_a):
        rows = np.asarray(rows, float)
        valued.append(rows[0].tobytes())
        return np.sum((rows - _orr_target) ** 2, axis=1)

    return [(0.0, 5.0)] * 3, objective, batch, None


def _orr_resolve(p_min, p_max, plans):
    params = _dsp_om.ThermalParameters()
    params.min_electrical_power, params.max_electrical_power = p_min, p_max
    opt = _DspOpt(_dsp_om.ThermalModel(params), _DspCfg(clamp_planned_levels=True, cycling_cost=0.3))
    valued, runs_on = [], []
    real_run = _dsp_om._lbfgsb_run

    def run(*args, **kwargs):
        runs_on.append([tuple(b) for b in args[3]])
        return real_run(*args, **kwargs)

    _dsp_om._lbfgsb_run = run
    try:
        out = _dsp_om._resolved_runs(opt, None, 300, [(np.array(x, float), _orr_scope(valued)) for x in plans])
    finally:
        _dsp_om._lbfgsb_run = real_run
    return out, valued, runs_on


_orr_fixed, _orr_fixed_valued, _orr_fixed_runs = _orr_resolve(5.0, 5.0, [[5.0, 0.0, 5.0], [0.0, 0.0, 5.0]])
R.check(
    "a candidate whose runs box fixes every level is not re-solved: on a fixed-speed "
    "install's two candidates no L-BFGS-B run starts and the stage has nothing to add (None)",
    _orr_fixed is None and not _orr_fixed_runs and not _orr_fixed_valued,
    f"result {_orr_fixed}, runs {_orr_fixed_runs}, points valued {len(_orr_fixed_valued)}",
)
_orr_mixed, _orr_mixed_valued, _orr_mixed_runs = _orr_resolve(1.0, 5.0, [[2.0, 0.0, 3.0], [1.0, 0.0, 0.0]])
_orr_repeats = len(_orr_mixed_valued) - len(set(_orr_mixed_valued))
R.check(
    "a modulating install's candidates are each re-solved once, inside their own runs box, "
    "and the winner's polish values no point its run already valued",
    len(_orr_mixed_runs) == 3 and _orr_mixed_runs[0] == _orr_mixed_runs[2] and _orr_repeats == 0
    and _orr_mixed is not None and np.allclose(_orr_mixed[1], [2.5, 0.0, 4.0], atol=1e-4),
    f"runs {len(_orr_mixed_runs)} boxes {_orr_mixed_runs}, repeated points {_orr_repeats}, "
    f"result {None if _orr_mixed is None else _orr_mixed[1].round(6).tolist()}",
)

# The stage that reads it: an engaged fixed-speed solve, 5.5 kW floor and
# ceiling, start price 0.3, no hot water. Each relaxed plan is committed
# through ``_best_runs``. It ships its lowest-scoring candidate when the
# re-solve has nothing to add, and never falls back to the projection on that None.
_orr_real_best, _orr_real_rr = _dsp_om._best_runs, _dsp_om._resolved_runs
_orr_best_calls, _orr_rr_none = [], []


def _orr_best(*args):
    try:
        out = _orr_real_best(*args)
    except Exception as err:  # noqa: BLE001 - recorded: the check reads it
        _orr_best_calls.append(repr(err))
        raise
    _orr_best_calls.append("ok")
    return out


def _orr_rr(*args):
    out = _orr_real_rr(*args)
    _orr_rr_none.append(out is None)
    return out


_orr_params = _dsp_om.ThermalParameters()
_orr_params.min_electrical_power = _orr_params.max_electrical_power = 5.5
_orr_params.dhw_enabled, _orr_params.buffer_tank_volume, _orr_params.mixing_valve_mode = False, 750.0, "none"
_orr_steps = np.arange(96)
_orr_out = 2.0 + 3.0 * np.sin(2 * np.pi * (_orr_steps - 50) / 96.0)
_dsp_om._best_runs, _dsp_om._resolved_runs = _orr_best, _orr_rr
try:
    _DspOpt(_dsp_om.ThermalModel(_orr_params), _DspCfg(clamp_planned_levels=True, cycling_cost=0.3)).optimize(inputs=solve_inputs(
        initial_state=_dsp_om.ThermalState(
            room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
            slab_temperature=21.0, outdoor_temperature=float(_orr_out[0]), buffer_tank_temperature=30.0,
            dhw_temperature=50.0),
        prices=1.3 + 0.9 * np.sin(2 * np.pi * (_orr_steps - 30) / 96.0), outdoor_temps=_orr_out,
        start_time=datetime(2026, 1, 10, tzinfo=UTC)))
finally:
    _dsp_om._best_runs, _dsp_om._resolved_runs = _orr_real_best, _orr_real_rr
R.check(
    "an engaged fixed-speed solve commits through the stage with nothing to re-solve: every "
    "_best_runs call returns, and on each the re-solve had no level to move (None)",
    bool(_orr_best_calls) and set(_orr_best_calls) == {"ok"}
    and all(_orr_rr_none) and len(_orr_rr_none) == len(_orr_best_calls),
    f"_best_runs {_orr_best_calls}, re-solve None {_orr_rr_none}",
)

R.section("R11-D12-CAUSE-LANGUAGE-POLICY: each failure class keys its own sentence, digits only (#3798)")
# Every known failure class driven through its producer and read for its key
# and placeholder VALUES in every catalogue; tests/features_surface.py's #3798
# span holds the barrier over the marked templates. Fixtures built here.
import string as _cl_string  # noqa: E402
import re as _cl_re  # noqa: E402
from pathlib import Path as _ClPath  # noqa: E402
import heatpump_optimizer as _cl_integ  # noqa: E402
from harness import ha_setup_entry as _cl_setup_entry  # noqa: E402

_CL_PKG = _ClPath("custom_components/heatpump_optimizer")
_CL_DOCS = {_p.name: json.loads(_p.read_text(encoding="utf-8"))
            for _p in [_CL_PKG / "strings.json", *sorted((_CL_PKG / "translations").glob("*.json"))]}
_CL_MARK = {"strings.json": "technical detail", "en.json": "technical detail",
            "sv.json": "teknisk detalj", "de.json": "technisches Detail",
            "da.json": "teknisk detalje", "nb.json": "teknisk detalj", "fi.json": "tekninen tieto"}


def _cl_fields(message):
    return {f for _, f, _, _ in _cl_string.Formatter().parse(message) if f}


def _cl_templates(docs):
    """{key: {file: text}} over every exception message and issue description."""
    out = {}
    for name, doc in docs.items():
        for sec, field in (("exceptions", "message"), ("issues", "description")):
            for key, v in (doc.get(sec) or {}).items():
                if isinstance(v, dict) and isinstance(v.get(field), str):
                    out.setdefault(key, {})[name] = v[field]
    return out


def _cl_marked(key, slot):
    """Whether every catalogue writes '<its mark>: {slot}' in ``key``'s text."""
    texts = _CL_TPL.get(key, {})
    return len(texts) == len(_CL_DOCS) and all(f"{_CL_MARK[n]}: {{{slot}}}" in t for n, t in texts.items())


def _cl_seed_prices(hass, entity_id="sensor.prices", hours=48, base=0.5):
    """A Nord-Pool-style sensor with ``hours`` fresh hourly rows."""
    now = _sa_dt.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set(entity_id, FakeState(str(base), attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(base + 0.1 * (h % 4), 3)}
        for h in range(hours)]}))

# -- R11-D12-CAUSE-LANGUAGE-POLICY (#3798, option A): every known failure class
# is driven through its producer and read for its key and placeholder VALUES.
# A key that exists, filled with English, passes a check of names alone, so a
# known class's values must hold no letter (an entity id and the pump's two
# state values excepted); the raw fallback's slot must be marked.
import aiohttp as _cl_aiohttp  # noqa: E402
import logging as _cl_logging  # noqa: E402
from datetime import timezone as _cl_tz  # noqa: E402
from heatpump_optimizer import comfort_band as _cl_band, const as _cl_const  # noqa: E402
from heatpump_optimizer import price_model as _cl_pm, pump_arbiter as _cl_pump  # noqa: E402
from heatpump_optimizer import solve_gate as _cl_gate, store as _cl_store  # noqa: E402
from heatpump_optimizer import coordinator as _cl_cmod  # noqa: E402

_CL_TPL = _cl_templates(_CL_DOCS)
_CL_LETTER = _cl_re.compile(r"[^\W\d_]")


def _cl_rendered(key, ph):
    """Why ``key`` filled with ``ph`` is not one placeholder set in every catalogue ("" when it is)."""
    texts = _CL_TPL.get(key, {})
    if set(texts) != set(_CL_DOCS):
        return f"{key} in {sorted(texts)}"
    bad = [n for n, t in texts.items() if _cl_fields(t) != set(ph)]
    return f"{key}: {bad} name {[sorted(_cl_fields(texts[n])) for n in bad]}, given {sorted(ph)}" if bad else ""


class _ClResp:
    def __init__(self, status, payload):
        self.status, self._payload = status, payload

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def json(self):
        return self._payload


class _ClSession:
    def __init__(self, *replies):
        self.replies = list(replies)

    def post(self, *args, **kwargs):
        return _ClResp(*self.replies.pop(0))


_CL_TIB = {_cl_const.CONF_TIBBER_TOKEN: "t"}
_CL_ENT = {_cl_const.CONF_PRICE_SOURCE: _cl_const.PRICE_SOURCE_ENTITY, _cl_const.CONF_PRICE_ENTITY: "sensor.p"}
_cl_err = {"errors": [{"message": "x"}]}
_cl_nohome = {"data": {"viewer": {"homes": []}}}
_cl_two = {"data": {"viewer": {"homes": [{"currentSubscription": s} for s in (None, {"priceInfo": {}}, {"priceInfo": {}})]}}}
_CL_CASES = (
    # (label, config, session replies, entity state, verdict, class, placeholders, the English text byte for byte)
    ("no token", {}, (), None, "fail", "no_token", {}, "No Tibber token configured"),
    ("401", _CL_TIB, ((401, None),), None, "reauth", "auth", {"status": "401"},
     "Tibber refused the token (HTTP 401); reauthentication started"),
    ("403 on the fallback query", _CL_TIB, ((200, None), (403, None)), None, "reauth", "auth", {"status": "403"},
     "Tibber refused the token (HTTP 403); reauthentication started"),
    ("500", _CL_TIB, ((500, None),), None, "fail", "http_status", {"status": "500"}, "Tibber API error: 500"),
    ("503 on the fallback query", _CL_TIB, ((200, _cl_nohome), (503, None)), None, "fail", "http_status",
     {"status": "503"}, "No homes found in Tibber data"),
    ("no data", _CL_TIB, ((200, None), (200, None)), None, "fail", "no_prices", {}, "Tibber API returned no data"),
    ("no homes", _CL_TIB, ((200, _cl_nohome), (200, _cl_nohome)), None, "fail", "no_homes", {},
     "No homes found in Tibber data"),
    ("several homes", _CL_TIB, ((200, _cl_two), (200, _cl_two)), None, "fail", "several_homes", {"homes": "2, 3"},
     "Tibber homes 2, 3 of the account have a subscription and the first has none; no home was chosen"),
    ("no usable rows", _CL_TIB, ((200, {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {
        "today": [{"total": "x"}]}}}]}}}),) * 2, None, "fail", "no_prices", {}, "Tibber returned no usable price rows"),
    ("API errors", _CL_TIB, ((200, _cl_err), (200, _cl_err)), None, "fail", "raw",
     {"error": "Tibber API errors: [{'message': 'x'}]"}, "Tibber API errors: [{'message': 'x'}]"),
    ("entity unconfigured", {_cl_const.CONF_PRICE_SOURCE: _cl_const.PRICE_SOURCE_ENTITY}, (), None, "fail",
     "entity_empty", {}, "Price entity is empty"),
    ("entity empty", _CL_ENT, (), None, "fail", "entity_empty", {}, "Price entity is empty"),
    ("entity unavailable", _CL_ENT, (), FakeState("unavailable", attributes={}), "fail", "entity_empty", {},
     "Price entity is empty"),
    ("entity state, no attributes", _CL_ENT, (), FakeState("1.0", attributes={}), "fail",
     "entity_no_series", {}, "Price entity published no today/tomorrow series"),
    ("entity no series", _CL_ENT, (), FakeState("1.0", attributes={"unit_of_measurement": "SEK/kWh"}), "fail",
     "entity_no_series", {}, "Price entity published no today/tomorrow series"),
    ("entity no usable row", _CL_ENT, (), FakeState("1.0", attributes={"raw_today": [{"value": "x"}]}), "fail",
     "entity_no_series", {}, "Price entity published no today/tomorrow series"),
)
_cl_price_bad = []
for _cl_label, _cl_cfg, _cl_replies, _cl_state, _cl_verdict, _cl_kind, _cl_ph, _cl_text in _CL_CASES:
    _cl_v, _cl_f = _asyncio.run(_cl_pm.pull_prices(_ClSession(*_cl_replies), _cl_cfg, _cl_state))
    _cl_key = "tibber_auth_failed" if _cl_kind == "auth" else f"tibber_fetch_failed{_cl_f.price_suffix}"
    _cl_got = (_cl_v, _cl_f.kind, _cl_f.price_placeholders(), str(_cl_f))
    _cl_why = [w for w in (
        "" if _cl_got == (_cl_verdict, _cl_kind, _cl_ph, _cl_text) else f"got {_cl_got!r}",
        _cl_rendered(_cl_key, _cl_ph),
        "" if _cl_kind == "auth" else _cl_rendered(f"price_feed_stale{_cl_f.price_suffix}", _cl_ph),
        "" if _cl_kind == "raw" or not any(_CL_LETTER.search(v) for v in _cl_ph.values())
        else f"letters in {_cl_ph}",
    ) if w]
    if _cl_why:
        _cl_price_bad.append(f"{_cl_label}: {'; '.join(_cl_why)}")
R.check(
    "every price failure class keys its own sentence in every language, digits only, its English kept "
    f"byte for byte for the log ({len(_CL_CASES)} producers, Tibber and entity) (#3798)",
    not _cl_price_bad and len({c[5] for c in _CL_CASES}) == 9,  # network: driven below
    "; ".join(_cl_price_bad),
)
_cl_net = [(type(e).__name__, _cl_pm.fetch_error(e, "d").kind) for e in (
    _cl_aiohttp.ClientConnectionError("x"), TimeoutError(), _cl_aiohttp.ServerTimeoutError("x"), ValueError("x"))]
R.check(
    "a network fault and a timeout are the network class; any other exception stays raw, its text marked",
    _cl_net == [("ClientConnectionError", "network"), ("TimeoutError", "network"),
                ("ServerTimeoutError", "network"), ("ValueError", "raw")]
    and not _cl_rendered("tibber_fetch_failed_network", {})
    and _cl_marked("tibber_fetch_failed", "error") and _cl_marked("price_feed_stale", "error"),
    f"{_cl_net}",
)

# The coordinator's latch: a class reaches the raised UpdateFailed and, while
# the last prices still cover now, the bridged repair under the same issue id.
_cl_ehass = FakeHass()
_cl_seed_prices(_cl_ehass)
_cl_entry = _DsFakeEntry(data={"price_source": "entity", "price_entity": "sensor.prices",
                               "weather_entity": "weather.home"})
_asyncio.run(_cl_setup_entry(_cl_integ, _cl_ehass, _cl_entry))
_cl_coord = _cl_entry.runtime_data


def _cl_latch(failure, *, covered, auth=False):
    _cl_ehass.issues = []
    _cl_coord._tibber_outage_cycles = 0
    _cl_saved = _cl_coord._known_prices_for
    _cl_coord._known_prices_for = lambda steps: [1.0] if covered else []
    try:
        _cl_coord._tibber_fetch_failed(failure, auth=auth)
        raised = None
    except Exception as err:  # noqa: BLE001 - the raised error is the reading
        raised = err
    finally:
        _cl_coord._known_prices_for = _cl_saved
        _cl_coord._tibber_reauth_started = True  # no reauth flow from the probe
    stale = [i[2] for i in _cl_ehass.issues if i[1] == "price_feed_stale"]
    return (type(raised).__name__ if raised else None, getattr(raised, "translation_key", None),
            dict(getattr(raised, "translation_placeholders", None) or {}), str(raised) if raised else None,
            [(k.get("translation_key"), k.get("translation_placeholders")) for k in stale])


_cl_homes = _cl_pm.PriceFailure("No homes found in Tibber data", _cl_pm.NO_HOMES)
_cl_raw = _cl_pm.PriceFailure("Tibber API errors: x")
_cl_auth = _cl_pm.PriceFailure("Tibber refused the token (HTTP 401); reauthentication started", _cl_pm.AUTH, 401)
_cl_latched = {
    "uncovered": _cl_latch(_cl_homes, covered=False),
    "covered": _cl_latch(_cl_homes, covered=True),
    "raw uncovered": _cl_latch(_cl_raw, covered=False),
    "raw covered": _cl_latch(_cl_raw, covered=True),
    "auth": _cl_latch(_cl_auth, covered=True, auth=True),
}
R.check(
    "the outage latch raises a known class under its own key with no prose, bridges it under its own "
    "repair key, and keeps the raw text only in the marked fallback; a refused token raises {status} (#3798)",
    _cl_latched == {
        "uncovered": ("UpdateFailed", "tibber_fetch_failed_no_homes", {}, "No homes found in Tibber data", []),
        "covered": (None, None, {}, None, [("price_feed_stale_no_homes", {})]),
        "raw uncovered": ("UpdateFailed", "tibber_fetch_failed", {"error": "Tibber API errors: x"},
                          "Tibber API errors: x", []),
        "raw covered": (None, None, {}, None, [("price_feed_stale", {"error": "Tibber API errors: x"})]),
        "auth": ("ConfigEntryAuthFailed", "tibber_auth_failed", {"status": "401"},
                 "Tibber refused the token (HTTP 401); reauthentication started", []),
    },
    f"{_cl_latched}",
)


async def _cl_fetch_raising(err):
    _cl_saved = _cl_cmod.pull_prices

    async def _raise(*args, **kwargs):
        if isinstance(err, tuple):  # a scripted verdict, not an exception
            return err
        raise err
    _cl_cmod.pull_prices = _raise
    try:
        return _cl_latch_async(await _cl_try(_cl_coord._fetch_tibber_prices()))
    finally:
        _cl_cmod.pull_prices = _cl_saved


async def _cl_try(coro):
    try:
        await coro
    except Exception as err:  # noqa: BLE001 - the raised error is the reading
        return err
    return None


def _cl_latch_async(err):
    return (type(err).__name__ if err else None, getattr(err, "translation_key", None),
            dict(getattr(err, "translation_placeholders", None) or {}))


_cl_coord._tibber_outage_cycles = 0
_cl_saved_known = _cl_coord._known_prices_for
_cl_coord._known_prices_for = lambda steps: []
try:
    _cl_fetched = {name: _asyncio.run(_cl_fetch_raising(err)) for name, err in (
        ("timeout", TimeoutError()), ("client", _cl_aiohttp.ClientConnectionError("refused")),
        ("other", RuntimeError("boom")), ("fail", ("fail", _cl_homes)), ("reauth", ("reauth", _cl_auth)))}
finally:
    _cl_coord._known_prices_for = _cl_saved_known
    _cl_coord._tibber_outage_cycles = 0
R.check(
    "a timeout or a client error out of the fetch raises the network sentence; another exception the "
    "marked raw text; a failed or refused pull reaches the latch with its class (#3798)",
    _cl_fetched == {
        "timeout": ("UpdateFailed", "tibber_fetch_failed_network", {}),
        "client": ("UpdateFailed", "tibber_fetch_failed_network", {}),
        "other": ("UpdateFailed", "tibber_fetch_failed", {"error": "Unexpected error fetching prices: boom"}),
        "fail": ("UpdateFailed", "tibber_fetch_failed_no_homes", {}),
        "reauth": ("ConfigEntryAuthFailed", "tibber_auth_failed", {"status": "401"}),
    },
    f"{_cl_fetched}",
)


async def _cl_gated_run(fail):
    """Optimize now on the real coordinator whose refresh is one cycle that raises out of ``fail``."""
    async def _cycle():
        _cl_coord.last_update_success = (await _cl_try(fail())) is None
    with _BrSwap(_cl_coord, async_refresh=_cycle, _known_prices_for=lambda steps: [], _tibber_start_reauth=lambda: None, _mode=_cl_const.MODE_AUTO,
                 _tibber_outage_cycles=0, last_update_success=True):
        return await _cl_gate.async_optimize_now(_cl_coord)


async def _cl_unnamed():
    raise _cl_cmod.UpdateFailed("other")


async def _cl_price_fail(reason, auth=False):
    _cl_coord._tibber_fetch_failed(reason, auth=auth)


_cl_gated = {name: _asyncio.run(_cl_gated_run(fail)) for name, fail in (
    ("raw", lambda: _cl_price_fail(_cl_raw)), ("no homes", lambda: _cl_price_fail(_cl_homes)),
    ("refused token", lambda: _cl_price_fail(_cl_auth, True)), ("other", _cl_unnamed))}
R.check(
    "every price failure class reads as no prices to Optimize now and a refused token as the sign-in, named by the "
    "coordinator as it raises them; any other failed refresh names no cause (#3798, D6-s8-01)",
    _cl_gated == {"raw": "no_prices", "no homes": "no_prices", "refused token": "sign_in_refused", "other": "refresh_failed"},
    f"{_cl_gated}",
)

# The store's two producers and the pump's unheld write: digits, an entity id
# and two state values in the repair; the log line keeps its bytes.
_cl_hass = FakeHass()
_cl_hass.issues = []
_cl_records = []


class _ClTap(_cl_logging.Handler):
    def emit(self, record):
        _cl_records.append(record.getMessage())


_cl_tap = _ClTap()
_cl_latch_log = _cl_logging.getLogger("heatpump_optimizer.log_latch")  # the store's warnings are latched
for _cl_log in (_cl_latch_log, _cl_pump._LOGGER):
    _cl_log.addHandler(_cl_tap)


class _ClStore:
    key = _store_key = "heatpump_optimizer_x"
    _issue_hass = _cl_hass


class _ClStoreY(_ClStore):
    key = _store_key = "heatpump_optimizer_y"
    _major = 1
    _surface_version = _cl_store.QuarantiningStore._surface_version


try:
    _cl_store.QuarantiningStore._surface_version(_ClStore(), "store_version_newer",
                                                 "it was saved by a newer release than this one")
    try:  # the mismatch through its producer, the migration hook
        _asyncio.run(_cl_store.QuarantiningStore._async_migrate_func(_ClStoreY(), 3, 0, {}))
    except NotImplementedError:
        pass
    finally:
        _cl_store._NEWER_ON_DISK.discard(_ClStoreY._store_key)

    # The second miss of a space write, through ``hold``: the reading helpers are
    # stubbed so only the miss bookkeeping and the repair's placeholders run.
    _cl_t0 = datetime(2026, 1, 5, tzinfo=_cl_tz.utc)

    class _ClPumpCoord:
        hass = _cl_hass

        def arbiter_inputs(self):
            return SimpleNamespace(config={}, hass=_cl_hass, entry_id="cl")

    _cl_pc = _ClPumpCoord()
    _cl_held = _cl_pump.state_for(_cl_pc)
    _cl_held.written, _cl_held.misses = {"space_setpoint": (23.0, _cl_t0)}, {"space_setpoint": 1}
    _cl_saved_pump = (_cl_pump._observed, _cl_pump._slot_entity, _cl_pump._differs, _cl_pump._clamp_cut)
    _cl_pump._observed = lambda inp, slot: 21.5
    _cl_pump._slot_entity = lambda config, slot: "number.pump_space"
    _cl_pump._differs = lambda slot, observed, value: True
    _cl_pump._clamp_cut = lambda *args: False
    try:
        _cl_pump.hold(_cl_pc, _cl_t0 + timedelta(hours=1))
    finally:
        _cl_pump._observed, _cl_pump._slot_entity, _cl_pump._differs, _cl_pump._clamp_cut = _cl_saved_pump
finally:
    for _cl_log in (_cl_latch_log, _cl_pump._LOGGER):
        _cl_log.removeHandler(_cl_tap)
_cl_repairs = [(i[1], i[2].get("translation_key"), i[2].get("translation_placeholders")) for i in _cl_hass.issues]
R.check(
    "a newer store and a version mismatch each key their own sentence with digits; an unheld pump write "
    "fills the entity id and its two values; every log line keeps its English (#3798)",
    _cl_repairs == [
        ("store_version_heatpump_optimizer_x", "store_version_newer", {"store": "heatpump_optimizer_x"}),
        ("store_version_heatpump_optimizer_y", "store_version",
         {"store": "heatpump_optimizer_y", "stored": "3", "reads": "1"}),
        ("pump_write_ignored", "pump_write_ignored",
         {"entity": "number.pump_space", "observed": "21.5", "value": "23.0"}),
    ]
    and not any(_cl_rendered(k, ph) for _, k, ph in _cl_repairs)
    and _cl_records == [
        "heatpump_optimizer_x: it was saved by a newer release than this one; no migration reads it, so its "
        "loader starts afresh",
        "heatpump_optimizer_y: it was saved at version 3 and this release reads 1; no migration reads it, so its "
        "loader starts afresh",
        "Pump duty: the pump does not hold a write, number.pump_space: 21.5 (set by the optimizer: 23.0); retrying",
    ],
    f"{_cl_repairs} {[_cl_rendered(k, ph) for _, k, ph in _cl_repairs]} {_cl_records}",
)

# The comfort band: each of the six variants, on the weekday band and on a
# configured weekend and holiday pair; an absent pair adds nothing (null).
_CL_BASE = {"target_temperature": 21.0, "min_temperature": 19.0, "max_temperature": 23.0,
            "comfort_temp_day": 21.0, "comfort_temp_night": 19.0, "day_start_hour": 6, "day_end_hour": 22}
_cl_wk = {_cl_const.CONF_COMFORT_TEMP_DAY_WEEKEND: 25.0, _cl_const.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 26.0,
          _cl_const.CONF_DAY_START_HOUR_WEEKEND: 9, _cl_const.CONF_DAY_END_HOUR_WEEKEND: 8}
_cl_hol = {_cl_const.CONF_HOLIDAY_COMFORT_DAY: 24.0, _cl_const.CONF_HOLIDAY_COMFORT_NIGHT: 17.0,
           _cl_const.CONF_HOLIDAY_DAY_START_HOUR: 7, _cl_const.CONF_HOLIDAY_DAY_END_HOUR: 21}
_CL_BAND_CASES = (
    ("weekday min above target", {"min_temperature": 22.0}, ("min_above_target", {"minimum": "22", "target": "21"})),
    ("weekday max below target", {"target_temperature": 24.5}, ("max_below_target", {"maximum": "23", "target": "24.5"})),
    ("weekday night above day", {"comfort_temp_night": 22.0}, ("night_above_day", {"night": "22", "day": "21"})),
    ("weekday empty day", {"day_start_hour": 22, "day_end_hour": 6}, ("day_window_empty", {"start": "22", "end": "6"})),
    ("weekday day outside", {"comfort_temp_day": 23.5},
     ("day_outside_band", {"value": "23.5", "minimum": "19", "maximum": "23"})),
    ("weekday night below limit", {"comfort_temp_night": 18.0},
     ("night_below_limit", {"night": "18", "limit": "18.5"})),
    # Over the maximum the day is over it too and leads, so this is what a
    # service raises when only the night is newly over it.
    ("weekday night outside", {"comfort_temp_day": 23.5, "comfort_temp_night": 23.5},
     ("night_outside_band", {"value": "23.5", "minimum": "19", "maximum": "23"})),
    ("weekend pair", _cl_wk, ("night_above_day", {"night": "26", "day": "25"})),
    ("holiday pair", _cl_hol, ("day_outside_band", {"value": "24", "minimum": "19", "maximum": "23"})),
)
_cl_band_bad, _cl_band_counts = [], {}
for _cl_label, _cl_upd, (_cl_var, _cl_nums) in _CL_BAND_CASES:
    _cl_found = _cl_band.violations(_cl_upd, _CL_BASE)
    if _cl_label == "weekday night outside":
        _cl_found = [v for v in _cl_found if v.field == "comfort_temp_night"]
    _cl_ph = _cl_band.numbers(_cl_found)
    _cl_band_counts[_cl_label] = len(_cl_found)
    _cl_want = {**_cl_nums, "count": str(len(_cl_found))}
    for _cl_family in ("comfort_band", "comfort_band_contradiction"):
        _cl_k = _cl_band.variant_key(_cl_found, _cl_family)
        _cl_why = [w for w in (
            "" if (_cl_k, _cl_ph) == (f"{_cl_family}_{_cl_var}", _cl_want) else f"got {(_cl_k, _cl_ph)!r}",
            _cl_rendered(_cl_k, _cl_ph or {}),
            "" if not any(_CL_LETTER.search(v) for v in (_cl_ph or {}).values()) else "letters",
        ) if w]
        if _cl_why:
            _cl_band_bad.append(f"{_cl_label}/{_cl_family}: {'; '.join(_cl_why)}")
R.check(
    "each comfort contradiction, on the weekday band and a weekend and holiday pair, keys its variant in "
    "both families with digits and the count; the log message keeps every finding (#3798)",
    not _cl_band_bad and {c[2][0] for c in _CL_BAND_CASES} == {
        "min_above_target", "max_below_target", "night_above_day", "day_window_empty", "day_outside_band",
        "night_outside_band", "night_below_limit"}
    and _cl_band_counts["weekend pair"] == 4
    and _cl_band.describe(_cl_band.violations(_cl_wk, _CL_BASE)).count("; ") == 3,
    f"{_cl_band_bad} counts {_cl_band_counts}",
)
_cl_real_violations = _cl_band.violations
_cl_band.violations = lambda candidate, current: _cl_real_violations({"target_temperature": 24.5}, _CL_BASE)
try:
    _cl_ehass.issues = []
    _cl_coord._config_notices._raised.clear()
    _cl_coord._audit_comfort_band()
finally:
    _cl_band.violations = _cl_real_violations
_cl_contra = [(i[2].get("translation_key"), i[2].get("translation_placeholders")) for i in _cl_ehass.issues
              if i[1] == "comfort_band_contradiction"]
R.check(
    "a stored contradiction raises its variant's repair under the one issue id, digits and the count (#3798)",
    _cl_contra == [("comfort_band_contradiction_max_below_target", {"maximum": "23", "target": "24.5", "count": "1"})],
    f"{_cl_contra}",
)
R.check(
    "null control: a consistent band, and absent weekend and holiday pairs, raise no variant and no numbers",
    _cl_band.violations({}, _CL_BASE) == [] and _cl_band.numbers([]) is None
    and _cl_band.variant_key([], "comfort_band") is None,
    f"{_cl_band.violations({}, _CL_BASE)}",
)

# --- R11-OUTSIDE-DHW-RESTART-HEATING-CUT: the duty the pump serves --------
# Outside report #3529 (Bankaifan): a charge the pump began on its own after a
# restart was cut by the first plan's heating write. Design 073fa554da: an
# optional actual-duty role. Times are the contributor's replay in UTC.
from dataclasses import dataclass as _rc_dataclass, replace as _rc_dc_replace  # noqa: E402

# No product import of its own: the span's home is read from the product modules it imports.
_rc_pm, _rc_ps, _RcReader = _sa_pa.pump_mode, _ds_mod.pump_signals, _sa_pa.InputReader
_RC_HD = _rc_pm.MODE_HEAT_DHW
_RC_DAY = datetime(2026, 12, 7, tzinfo=UTC)


def _rc_t(hms):
    h, m, sec = (int(x) for x in hms.split(":"))
    return _RC_DAY + timedelta(hours=h, minutes=m, seconds=sec)


_RC_PLAN = SimpleNamespace(timestamps=[_rc_t("11:45:00"), _rc_t("12:00:00")], power_schedule=[1.5, 1.5],
                           dhw_power_schedule=[0.0, 0.0], optimal_setpoints=[21.0, 21.0])
_RC_CHARGE = ("dhw", _rc_t("11:51:45"))


def _rc_rec(mode=_RC_HD, at="11:42:17", previous=None):
    """The record after the restart's baseline write (Heating + DHW at 11:42:17)."""
    rec = _ds_mod._Record(None, None)
    rec.leg = (mode, _rc_t(at), previous)
    return rec


def _rc_served(rec, hms, observed, duty="space", cfg=_ML_ON, plan=_RC_PLAN):
    now = _rc_t(hms)
    i = 0 if now < plan.timestamps[-1] else len(plan.timestamps) - 1
    return _ds_mod.served_leg(rec, plan, i, duty, now, _DsConfig.from_mapping(cfg), 15.0, observed)


def _rc_inp(options):
    arb = _DsArb()
    arb.hass = FakeHass({"select.pump_mode": FakeState("Heating + DHW", attributes={"options": list(options)}),
                         "sensor.freq": FakeState("40")})
    return arb.arbiter_inputs()


def _rc_run(options):
    """m1a/m1b: each pass's served duty and the mode written, at 11:54:13, 11:55:13 and 11:56:13."""
    rec, inp, out = _rc_rec(), _rc_inp(options), []
    for hms, observed in (("11:54:13", _RC_CHARGE), ("11:55:13", ("idle", _rc_t("11:54:45"))),
                          ("11:56:13", ("idle", _rc_t("11:54:45")))):
        served = _rc_served(rec, hms, observed)
        mode = _sa_pa._mode_for(inp, served)
        if mode != rec.leg[0]:
            _ds_mod.note_mode_write(rec, _rc_t(hms), rec.leg[0], mode, _ds_mod.SwitchContext())
        out.append((hms, served, mode, rec.leg[1].strftime("%H:%M:%S"), rec.leg_observed))
    return out


_rc_m1b = _rc_run(_DS_OPTS)
_rc_m1a = _rc_run(("Heating", "Heating + DHW"))
R.check(
    "#3529 m1b (Bankaifan): DHW only is written at 11:54:13 for the charge observed since 11:51:45, "
    "and Heating at the first pass after the sensor left hot water",
    _rc_m1b == [("11:54:13", "dhw", _ML_D, "11:51:45", True), ("11:55:13", "space", _ML_H, "11:55:13", False),
                ("11:56:13", "space", _ML_H, "11:55:13", False)],
    str(_rc_m1b),
)
R.check(
    "#3529 m1a (Bankaifan): with no DHW-only option, Heating + DHW stays written at 11:54:13 and Heating "
    "follows at 11:55:13",
    _rc_m1a == [("11:54:13", "dhw", _RC_HD, "11:42:17", False), ("11:55:13", "space", _ML_H, "11:55:13", False),
                ("11:56:13", "space", _ML_H, "11:55:13", False)],
    str(_rc_m1a),
)
_rc_null = [_rc_served(_rc_rec(), "11:54:13", None), _rc_served(_rc_rec(), "11:54:13", ("idle", _rc_t("11:50:00")))]
R.check(
    "#3529 m0/m4 null control: unmapped, or a pump reading idle, the step's heating passes at 11:54:13 as at the base",
    _rc_null == ["space", "space"],
    str(_rc_null),
)


def _rc_kept(observed_at, leg_observed, hms="11:56:00", cfg=_ML_ON):
    """A DHW-only leg from 11:51:45, kept from the role (``leg_observed``) or the plan's own."""
    rec = _rc_rec(_ML_D, "11:51:45", None if leg_observed else _ML_H)
    rec.leg_observed = leg_observed
    return _rc_served(rec, hms, observed_at, cfg=cfg)


_rc_bound = {
    "defrost holds": _rc_kept(("defrost", _rc_t("11:55:00")), True),
    "unread holds": _rc_kept(None, True),
    "space releases": _rc_kept(("space", _rc_t("11:55:00")), True),
    "idle releases": _rc_kept(("idle", _rc_t("11:55:00")), True),
    "hot water past dhw_min releases": _rc_kept(_RC_CHARGE, True, hms="12:01:45"),
    "hot water under dhw_min holds": _rc_kept(_RC_CHARGE, True, hms="12:01:44"),
    "m5 own leg, idle": _rc_kept(("idle", _rc_t("11:55:00")), False),
    "m5 own leg, space": _rc_kept(("space", _rc_t("11:55:00")), False),
}
R.check(
    "#3529 m2/m5/s4: a leg kept from the role holds through a defrost or no reading, ends on space or idle, and "
    "at dhw_min under hot water; a leg the plan wrote keeps today's rule",
    _rc_bound == {"defrost holds": "dhw", "unread holds": "dhw", "space releases": "space", "idle releases": "space",
                  "hot water past dhw_min releases": "space", "hot water under dhw_min holds": "dhw",
                  "m5 own leg, idle": "dhw", "m5 own leg, space": "dhw"},
    str(_rc_bound),
)
_rc_short = SimpleNamespace(timestamps=[_rc_t("11:45:00"), _rc_t("12:00:00")], power_schedule=[0.0, 1.5],
                            dhw_power_schedule=[1.5, 0.0], optimal_setpoints=[21.0, 21.0])
_rc_m3 = {
    "long hot water": _rc_served(_rc_rec(), "11:45:00", ("space", _rc_t("11:40:00")), duty="dhw", plan=_rc_short),
    "short hot water": _rc_served(_rc_rec(), "11:52:00", ("space", _rc_t("11:40:00")), duty="dhw", plan=_rc_short),
    "future start": _rc_served(_rc_rec(), "11:54:13", ("dhw", _rc_t("11:58:00"))),
    "future start, the leg": _ds_mod._current_leg(_rc_rec(), _rc_t("11:52:00"), ("space", _rc_t("11:58:00"))),
    "m8 dhw_min 0": _rc_served(_rc_rec(), "11:54:13", _RC_CHARGE, cfg={**_ML_ON, "mode_leg_dhw_min_minutes": 0}),
}
R.check(
    "#3529 m3/m8: observed heating has no mode before it and keeps 0 min, so a 15-min hot-water step is entered "
    "at its start and with 8 min left of it (#5079); a start ahead of now is no leg, and with dhw_min 0 nothing is kept",
    _rc_m3 == {"long hot water": "dhw", "short hot water": "dhw", "future start": "space",
               "future start, the leg": None, "m8 dhw_min 0": "space"},
    str(_rc_m3),
)
# s1: a planned hot-water step the pump is already serving is the plan's own leg: not backdated, not bound.
_rc_s1 = _rc_rec()
_rc_s1_duty = _rc_served(_rc_s1, "11:54:13", _RC_CHARGE, duty="dhw")
_ds_mod.note_mode_write(_rc_s1, _rc_t("11:54:13"), _RC_HD, _ML_D, _ds_mod.SwitchContext())
R.check(
    "#3529 m5/s1: a planned hot-water step under an observed charge is the plan's leg, stamped at its write and "
    "not marked as kept from the role",
    _rc_s1_duty == "dhw" and _rc_s1.leg == (_ML_D, _rc_t("11:54:13"), _RC_HD) and not _rc_s1.leg_observed,
    f"{_rc_s1_duty} {_rc_s1.leg} {_rc_s1.leg_observed}",
)


def _rc_episode(observed, wanted):
    """A restart's empty leg record, the select last written Heating: does the DHW-only write open an episode?"""
    rec = _ds_mod._Record(None, None)
    rec.loaded, rec.signal.tracker.settled = True, True
    served = _rc_served(rec, "11:54:13", observed, duty=wanted)
    ctx = _ds_mod.SwitchContext(supply_on=True, plan_control=True, target_demand=True, plan_stays=True,
                                source_leg_s=3600.0)
    _ds_mod.note_mode_write(rec, _rc_t("11:54:13"), _ML_H, _ML_D, ctx)
    return served, rec.learner.episode is not None


_rc_eps = {"kept from the role": _rc_episode(_RC_CHARGE, "space"), "null, the plan's own": _rc_episode(None, "dhw")}
R.check(
    "#3529 (note r2): a Heating to DHW write keeping a charge observed under way opens no learner episode; null "
    "control, the same write for a planned hot-water step opens one",
    _rc_eps == {"kept from the role": ("dhw", False), "null, the plan's own": ("dhw", True)},
    str(_rc_eps),
)
_rc_dflt = _ds_mod.DutySwitchLearner()
_rc_dflt.mode_write(_rc_t("11:54:13"), _ML_H, _ML_D, True, _ds_mod.SwitchContext(
    supply_on=True, plan_control=True, target_demand=True, plan_stays=True, source_leg_s=3600.0))
R.check(
    "#3529: a mode write whose caller names no origin opens its episode as before the role existed",
    _rc_dflt.episode is not None,
)
_rc_edge = {"start this instant": _rc_served(_rc_rec(), "11:54:13", ("dhw", _rc_t("11:54:13"))),
            "start 1 s ahead": _rc_served(_rc_rec(), "11:54:13", ("dhw", _rc_t("11:54:14")))}
R.check(
    "#3529: a charge observed from this very instant is kept (age 0); null control, a start 1 s ahead of now is none",
    _rc_edge == {"start this instant": "dhw", "start 1 s ahead": "space"},
    str(_rc_edge),
)
_rc_stale = _rc_rec()
_rc_served(_rc_stale, "11:54:13", _RC_CHARGE)
_ds_mod.note_mode_write(_rc_stale, _rc_t("11:54:14"), _RC_HD, _ML_D, _ds_mod.SwitchContext())
R.check(
    "#3529: a kept charge's mark is read only by its own pass's write: one a second later starts its leg at the "
    "write, unmarked",
    _rc_stale.leg == (_ML_D, _rc_t("11:54:14"), _RC_HD) and not _rc_stale.leg_observed,
    str(_rc_stale.leg),
)


@_rc_dataclass
class _RcState:
    dhw_charge_under_way: bool = False


def _rc_flag(duty, running, mode=None):
    signals = _rc_ps.PumpSignals() if mode is None else _rc_ps.PumpSignals(mode=_rc_pm.MODES[mode], mode_observed=True)
    return _rc_ps.with_dhw_under_way(_RcState(), signals, running, {}, duty).dhw_charge_under_way


_rc_flags = {
    "hot water, stopped": _rc_flag("dhw", False), "heating, running": _rc_flag("space", True),
    "idle, running": _rc_flag("idle", True), "defrost under DHW only (s3)": _rc_flag("defrost", True, _ML_D),
    "null, none under Heating + DHW": _rc_flag(None, True, _RC_HD), "null, none": _rc_flag(None, True),
}
R.check(
    "#3529 consumer 1: an observed duty decides the charge flag alone; a defrost, or no reading, keeps today's "
    "inference",
    _rc_flags == {"hot water, stopped": True, "heating, running": False, "idle, running": False,
                  "defrost under DHW only (s3)": True, "null, none under Heating + DHW": False, "null, none": True},
    str(_rc_flags),
)
_rc_sf_rec = _ds_mod._Record(None, None)
_rc_sf = {label: _ds_mod.solve_fields(_rc_sf_rec, _RcState(), _rc_ps.PumpSignals(mode=_rc_pm.MODES[_RC_HD], mode_observed=True),
                                      {"power": 0.0, "dhw_power": 0.0}, observed)["state"].dhw_charge_under_way
          for label, observed in (("charge observed", _RC_CHARGE), ("null, none", None))}
R.check(
    "#3529: a scheduled solve's charge flag reads the observed charge with no plan step under way; null control, "
    "none observed reads the planned draw, none",
    _rc_sf == {"charge observed": True, "null, none": False},
    str(_rc_sf),
)
_rc_now = _rc_t("11:54:13")


def _rc_coord_charge(duty, dhw_enabled):
    """The coordinator's scheduled-solve record: its charge flag, the role reading ``duty`` since 2 min ago."""
    c = _t2_coord()
    getattr(c, "_ctx", c)._thermal_params.dhw_enabled = dhw_enabled
    now = _sa_pss(_sa_dt.now())
    c._current_action = {**c._current_action, "power": 0.0, "dhw_power": 0.0}
    c._pump_signals = _rc_dc_replace(c._pump_signals, duty=duty, duty_since=now - timedelta(minutes=2))
    return c._solve_record(now, c._forecast_arrays(now)).inputs.state.dhw_charge_under_way


_rc_cc = {"charge observed": _rc_coord_charge("dhw", True), "m9 no hot water planned": _rc_coord_charge("dhw", False),
          "null, none": _rc_coord_charge(None, True)}
R.check(
    "#3529: the coordinator hands a scheduled solve the observed charge where hot water is planned; null controls, "
    "m9 and no reading hand none",
    _rc_cc == {"charge observed": True, "m9 no hot water planned": False, "null, none": False},
    str(_rc_cc),
)


def _rc_read(state, config=None, stamp=_rc_t("11:51:45"), reported=_rc_now):
    states = {} if state is None else {"sensor.op": FakeState(state, last_updated=stamp, last_reported=reported)}
    cfg = {"heat_pump_duty_entity": "sensor.op"} if config is None else config
    reader = _RcReader(FakeHass(states), cfg, now=lambda: _rc_now)
    return _rc_ps.read(reader), reader


_rc_sig, _rc_hr = _rc_read("hot_water")
_rc_reads = {
    "hot_water": (_rc_sig.duty, _rc_sig.duty_since),
    "no_request": _rc_read("no_request")[0].duty, "unknown word": _rc_read("cooling")[0].duty,
    "stale": _rc_read("hot_water", stamp=_rc_t("11:00:00"), reported=_rc_t("11:00:00"))[0].duty, "unmapped": _rc_read("hot_water", config={})[0].duty,
    "gate on": _rc_ps.observed_duty(_rc_sig.duty, _rc_sig.duty_since, True),
    "m9 gate off": _rc_ps.observed_duty(_rc_sig.duty, _rc_sig.duty_since, False),
}
_rc_unknown = [d["problem"] for d in _rc_read("cooling")[1].health.details()]
R.check(
    "#3529: the role reads hot_water with its last_changed and no_request as idle; an unknown word, a stale or an "
    "unmapped entity is no reading; m9, no hot water planned, hands none on; payload declares every key shown",
    _rc_reads == {"hot_water": ("dhw", _rc_t("11:51:45")), "no_request": "idle", "unknown word": None,
                  "stale": None, "unmapped": None, "gate on": ("dhw", _rc_t("11:51:45")), "m9 gate off": None}
    and _rc_unknown == ["unknown_value"] and "duty" not in _rc_read(None, config={})[0].as_dict()
    and _rc_sig.as_dict()["duty"] == "dhw" and set(_rc_sig.as_dict()) <= set(_rc_ps.HeatPumpSignals.__annotations__),
    f"{_rc_reads} {_rc_unknown}",
)
_rc_words = {w: _rc_pm.served_duty(w) for w in ("hot_water", "DHW", "Heating", "space heating", "heat", "Defrosting",
                                                 "defrost", "idle", "no_request", "standby", "cooling", "", None)}
R.check(
    "#3529: the role's vocabulary folds case and separators; cooling, an empty state and None name no duty",
    _rc_words == {"hot_water": "dhw", "DHW": "dhw", "Heating": "space", "space heating": "space", "heat": "space",
                  "Defrosting": "defrost", "defrost": "defrost", "idle": "idle", "no_request": "idle",
                  "standby": "idle", "cooling": None, "": None, None: None},
    str(_rc_words),
)
def _rc_share(duty_state, dhw_enabled, config_key=True):
    """``_share`` at the wall clock (the arbiter's reader has no other), the role reading since 2 min ago."""
    now = _sa_dt.utcnow()
    arb = _DsArb({**_ML_ON, **({"heat_pump_duty_entity": "sensor.op"} if config_key else {})})
    arb.hass = FakeHass({"select.pump_mode": FakeState("Heating + DHW", attributes={"options": list(_DS_OPTS)}),
                         "sensor.freq": FakeState("40"),
                         "sensor.op": FakeState(duty_state, last_updated=now - timedelta(minutes=2), last_reported=now)})
    arb.plan = SimpleNamespace(timestamps=[now - timedelta(minutes=5), now + timedelta(minutes=10)],
                               power_schedule=[1.5, 1.5], dhw_power_schedule=[0.0, 0.0], optimal_setpoints=[21.0] * 2)
    if dhw_enabled is not None:  # None: a params object that does not say, as a harness's
        arb.params.dhw_enabled = dhw_enabled
    return _sa_pa._share(arb, arb.arbiter_inputs(), "space", now)


_rc_shares = {"hot water": _rc_share("hot_water", True), "m9 no hot water planned": _rc_share("hot_water", False),
              "unmapped": _rc_share("hot_water", True, config_key=False), "idle": _rc_share("no_request", True),
              "params silent on hot water": _rc_share("hot_water", None)}
R.check(
    "#3529: the arbiter's share reads the role each pass and keeps a 2-min-old charge against a heating step; "
    "null controls, m9 (no hot water planned, or params that do not say), unmapped or idle serve heating",
    _rc_shares == {"hot water": "dhw", "m9 no hot water planned": "space", "unmapped": "space", "idle": "space",
                   "params silent on hot water": "space"},
    str(_rc_shares),
)

R.section("R11-OUTSIDE-HYBRID-SOURCE-P2 part 2 (#4001, Markus8510): the priced source in the objective")
# -- R11-OUTSIDE-HYBRID-SOURCE-P2 part 2 (#4001, Markus8510): the priced source
# inside the objective. A source with a cost prices its heat in both objective
# twins, caps the terminal refill and is replayed; the reference never sees it.
import math as _hs_math  # noqa: E402
from dataclasses import replace as _hs_replace  # noqa: E402

# Read through the optimizer, which imports each: the span's seam is the plan's.
_hs_WS, _hs_Src = _dsp_om.WeatherSeries, _dsp_om.SecondSource
_hs_vs = SimpleNamespace(priced_source=_dsp_om.priced_source, end_price=_dsp_om.end_price)

_HS_N = 48
# A fuel price inside the pump's own heat-price range on this forecast, so the
# plan mixes the two. At 0.3 the plan leaves the source idle and its fuel is
# solver residue, 2e-6 on one BLAS kernel and 0.0 on another (#4202).
_HS_MID_COST = 0.1
_hs_steps = np.arange(_HS_N)
_hs_out = -5.0 + 3.0 * np.sin(2 * np.pi * _hs_steps / 96.0)
_hs_prices = 1.0 + 0.8 * np.sin(2 * np.pi * (_hs_steps - 30) / 96.0)


def _hs_opt():
    p = _dsp_om.ThermalParameters(mixing_valve_mode="manual", buffer_tank_volume=750.0)
    p.mixing_valve_target = 21.0
    return _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(p), _dsp_om.OptimizationConfig())


def _hs_state():
    return _dsp_om.ThermalState(
        room_temperature=20.5, slab_temperature=21.0, upper_floor_temperature=20.5,
        lower_floor_temperature=20.5, outdoor_temperature=-5.0, buffer_tank_temperature=35.0)


def _hs_series(cost, cap=_hs_math.inf):
    return _dsp_om.ForecastSeries(
        prices=_hs_prices, outdoor_temps=_hs_out,
        second_source=None if cap is None else _hs_Src(
            capacity_kw=np.full(_HS_N, cap), design_spread_k=5.0),
        source_cost=None if cost is None else np.full(_HS_N, cost))


def _hs_solve(cost, cap=_hs_math.inf):
    return _hs_opt().optimize(inputs=_dsp_om.SolveInputs(
        state=_hs_state(), forecast=_hs_series(cost, cap),
        start_time=datetime(2026, 1, 10, tzinfo=UTC)))


_hs_off = _hs_solve(None, None)
_hs_free = _hs_solve(0.0)
_hs_dear = _hs_solve(50.0)
R.check(
    "part 2: the source's fuel is priced inside the objective: free fuel runs the pump zero kWh, "
    "fuel dearer than any pump heat leaves the source idle and the pump running (#4001)",
    sum(_hs_free.power_schedule) == 0.0 and sum(_hs_free.source_kw_schedule) > 0.0
    and sum(_hs_dear.power_schedule) > 0.0 and _hs_dear.source_fuel_cost < 0.01,
    f"free pump {sum(_hs_free.power_schedule)} source {sum(_hs_free.source_kw_schedule or [0])}; "
    f"dear pump {sum(_hs_dear.power_schedule)} fuel {_hs_dear.source_fuel_cost}",
)
_hs_nocost = _hs_solve(None)
R.check(
    "part 2 null control: no source, or a source with no cost, is the solve without one: "
    "same plan bit for bit, no fuel and no source schedule (#4001)",
    _hs_nocost.power_schedule == _hs_off.power_schedule
    and _hs_nocost.objective_value == _hs_off.objective_value
    and _hs_off.source_kw_schedule is None and _hs_off.source_fuel_cost is None
    and _hs_nocost.source_fuel_cost is None
    and _hs_vs.priced_source(_hs_Src(capacity_kw=np.zeros(_HS_N), design_spread_k=5.0), np.ones(_HS_N), _HS_N) == (None, None),
)

# The scalar objective and its batch twin, captured on the solve's own horizon.
_hs_h = []
_hs_real_space_only = _dsp_om.HeatPumpOptimizer._optimize_space_only


def _hs_capture(self, h):
    _hs_h.append(h)
    return _hs_real_space_only(self, h)


_dsp_om.HeatPumpOptimizer._optimize_space_only = _hs_capture
try:
    _hs_cap_opt = _hs_opt()
    _hs_mid = _hs_cap_opt.optimize(inputs=_dsp_om.SolveInputs(
        state=_hs_state(), forecast=_hs_series(_HS_MID_COST), start_time=datetime(2026, 1, 10, tzinfo=UTC)))
finally:
    _dsp_om.HeatPumpOptimizer._optimize_space_only = _hs_real_space_only
_hs_hz = _hs_h[0]
_, _hs_obj, _hs_objb, _hs_paid = _hs_cap_opt._solve_objectives(_hs_hz)
R.check(
    "part 2: the fuel is never in predicted_cost, which stays the electricity the plan buys (#4001)",
    sum(_hs_mid.power_schedule) > 0.0 and _hs_mid.source_fuel_cost > 0.1
    and _hs_mid.predicted_cost == float(_hs_paid(np.asarray(_hs_mid.power_schedule)))
    and _hs_free.predicted_cost == 0.0
    and abs(_hs_mid.source_fuel_cost - _HS_MID_COST * 0.25 * _hs_math.fsum(_hs_mid.source_kw_schedule)) < 1e-9,
    f"pump {sum(_hs_mid.power_schedule)} fuel {_hs_mid.source_fuel_cost} predicted {_hs_mid.predicted_cost}",
)
_hs_rng = np.random.default_rng(4001)
_hs_mat = _hs_rng.uniform(0.0, 3.0, size=(6, _HS_N))
_hs_mat[0] = 0.0
_hs_rows = [_hs_obj(row) for row in _hs_mat]
_hs_batch = _hs_objb(_hs_mat)
_hs_hz_off = _hs_replace(_hs_hz, second_source=None, source_cost=None)
_, _hs_obj_off, _, _ = _hs_cap_opt._solve_objectives(_hs_hz_off)
R.check(
    "part 2: the batch twin equals the scalar objective bit for bit per row with the source priced, "
    "and the source moves the objective of a schedule that leaves heat to it (#4001)",
    all(a == b for a, b in zip(_hs_rows, _hs_batch.tolist()))
    and _hs_obj(_hs_mat[0]) != _hs_obj_off(_hs_mat[0]),
    f"scalar {_hs_rows} batch {_hs_batch.tolist()}",
)

# The terminal cap: a deficit is bought back at most at the source's price.
_hs_tc_opt = _hs_opt()
_hs_tc_args = (_hs_prices, _hs_out)
_hs_tc_plain = _hs_tc_opt._terminal_cost(*_hs_tc_args)[0]
_hs_tc_cheap = _hs_tc_opt._terminal_cost(*_hs_tc_args, source_price=0.01)[0]
_hs_tc_dear = _hs_tc_opt._terminal_cost(*_hs_tc_args, source_price=1e6)[0]
_hs_cold = [np.full(3, 15.0)] * 5
R.check(
    "part 2: the terminal refill is capped at the source's price where it is cheaper, "
    "and unchanged where it is dearer (#4001)",
    0.0 < _hs_tc_cheap(*_hs_cold) < _hs_tc_plain(*_hs_cold)
    and _hs_tc_dear(*_hs_cold) == _hs_tc_plain(*_hs_cold)
    and _hs_vs.end_price(_hs_hz.second_source, _hs_hz.source_cost) == _HS_MID_COST
    and _hs_vs.end_price(None, None) is None,
    f"cheap {_hs_tc_cheap(*_hs_cold)} plain {_hs_tc_plain(*_hs_cold)}",
)

# The replay and the reference.
_hs_zero = np.zeros(_HS_N)
_hs_rp = [
    _hs_tc_opt._replay_end_state(_hs_state(), _hs_zero, _hs_WS.from_horizon(hz), 0.25)
    for hz in (_hs_hz_off, _hs_hz)]
_hs_ws_on = _hs_WS.from_horizon(_hs_hz)
_hs_ws_off = _hs_WS.from_horizon(_hs_hz_off)
_hs_bl_on = _hs_tc_opt._compute_baseline_power(_hs_ws_on, _hs_state(), 0.25)
_hs_bl_off = _hs_tc_opt._compute_baseline_power(_hs_ws_off, _hs_state(), 0.25)
R.check(
    "part 2: the plan's end state is replayed with the source's heat, and the savings reference "
    "is the pump alone: no reference path reads the source (#4001)",
    _hs_rp[1].room_temperature > _hs_rp[0].room_temperature
    and _hs_ws_on.second_source is _hs_hz.second_source
    and np.array_equal(_hs_bl_on[0], _hs_bl_off[0])
    and _hs_bl_on[1].room_temperature == _hs_bl_off[1].room_temperature,
    f"replay {_hs_rp[0].room_temperature} -> {_hs_rp[1].room_temperature}",
)
_hs_ps_cost = np.full(_HS_N, 0.4)
_hs_ps_cost[0] = np.nan
_hs_ps_cost[-1] = 0.7
_hs_ps, _hs_pc = _hs_vs.priced_source(
    _hs_Src(capacity_kw=np.full(_HS_N - 2, 0.5), design_spread_k=5.0), _hs_ps_cost[:-3], _HS_N)
_hs_end_cap = np.full(_HS_N, 2.0)
_hs_end_cap[-1] = 0.0
# A capacity reading below zero is a source that is off on that step, published as 0 kW.
_hs_neg_cap = np.full(_HS_N, 1.5)
_hs_neg_cap[2] = -3.0
_hs_neg = _hs_vs.priced_source(_hs_Src(capacity_kw=_hs_neg_cap, design_spread_k=5.0), np.full(_HS_N, 0.4), _HS_N)[0]
# A cost below zero is no price: that step carries no capacity and no fuel, and
# a source priced below zero on every step is no source.
_hs_negc_cost = np.full(_HS_N, 0.4)
_hs_negc_cost[4] = -1.0
_hs_negc, _hs_negc_c = _hs_vs.priced_source(
    _hs_Src(capacity_kw=np.full(_HS_N, 1.5), design_spread_k=5.0), _hs_negc_cost, _HS_N)
_hs_negc_all = _hs_vs.priced_source(
    _hs_Src(capacity_kw=np.full(_HS_N, 1.5), design_spread_k=5.0), np.full(_HS_N, -1.0), _HS_N)
R.check(
    "part 2: a step with no cost, or past the forecast, carries no source capacity and no cost; "
    "a capacity below zero is published as none, a cost below zero carries no capacity and no fuel; "
    "the terminal cap reads the last step's cost, and only where the source is on there (#4001)",
    _hs_ps is not None and _hs_ps.capacity_kw[0] == 0.0 and _hs_pc[0] == 0.0
    and _hs_neg.capacity_kw[2] == 0.0 and _hs_neg.capacity_kw[3] == 1.5
    and _hs_negc.capacity_kw[4] == 0.0 and _hs_negc_c[4] == 0.0
    and _hs_negc.capacity_kw[5] == 1.5 and _hs_negc_c[5] == 0.4
    and _hs_negc_all == (None, None)
    and _hs_ps.capacity_kw[1] == 0.5 and _hs_pc[1] == 0.4
    and not _hs_ps.capacity_kw[_HS_N - 3:].any() and not _hs_pc[_HS_N - 3:].any()
    and _hs_vs.end_price(_hs_Src(capacity_kw=np.full(_HS_N, 2.0), design_spread_k=5.0), _hs_ps_cost) == 0.7
    and _hs_vs.end_price(_hs_Src(capacity_kw=_hs_end_cap, design_spread_k=5.0), _hs_ps_cost) is None,
    f"capacity {_hs_ps and _hs_ps.capacity_kw[:3]} cost {_hs_pc}",
)

# The hot-water path publishes the source's schedule and fuel like the space path.
_hs_dp = _dsp_om.ThermalParameters(
    mixing_valve_mode="manual", buffer_tank_volume=750.0, dhw_enabled=True, dhw_tank_volume=200.0)
_hs_dp.mixing_valve_target = 21.0
_hs_dhw = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_hs_dp), _dsp_om.OptimizationConfig()).optimize(
    inputs=_dsp_om.SolveInputs(
        state=_dsp_om.ThermalState(
            room_temperature=20.5, slab_temperature=21.0, upper_floor_temperature=20.5,
            lower_floor_temperature=20.5, outdoor_temperature=-5.0, buffer_tank_temperature=35.0,
            dhw_temperature=48.0, dhw_hours_since_legionella=20.0),
        forecast=_hs_series(0.0), start_time=datetime(2026, 1, 10, tzinfo=UTC)))
R.check(
    "part 2: the hot-water solve path publishes the source's kW schedule and its fuel (#4001)",
    _hs_dhw.dhw_power_schedule != [] and _hs_dhw.source_kw_schedule is not None
    and sum(_hs_dhw.source_kw_schedule) > 0.0 and _hs_dhw.source_fuel_cost == 0.0,
    f"dhw {sum(_hs_dhw.dhw_power_schedule)} source {_hs_dhw.source_kw_schedule and sum(_hs_dhw.source_kw_schedule)}",
)
# D12 matrix over the plant axes part 2 reaches (owner order 2026-12-04/05):
# layout (one zone / two zones), valve mode, tank volume at its range, emitter
# spread, and PV surplus. Per row: a zero-capacity source is the solve without
# one bit for bit (the null), and free fuel never plans more pump kWh than off.
_hs_mx = {}
for _hs_tz in (False, True):
    for _hs_mode in ("manual", "smart_write"):
        for _hs_l in (100.0, 750.0, 3000.0):
            for _hs_pv in (None, np.full(24, 1.0)):
                _hs_mp = _dsp_om.ThermalParameters(
                    mixing_valve_mode=_hs_mode, buffer_tank_volume=_hs_l, two_zone_enabled=_hs_tz,
                    emitter_design_delta_t=15.0 if _hs_tz else 5.0)
                _hs_mp.mixing_valve_target = 21.0
                _hs_mcfg = _dsp_om.OptimizationConfig()

                def _hs_m(cap, cost, _p=_hs_mp, _c=_hs_mcfg, _pv=_hs_pv):
                    return _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_p), _c).optimize(
                        inputs=_dsp_om.SolveInputs(
                            state=_hs_state(), start_time=datetime(2026, 1, 10, tzinfo=UTC),
                            forecast=_dsp_om.ForecastSeries(
                                prices=_hs_prices[:24], outdoor_temps=_hs_out[:24], pv_surplus=_pv,
                                second_source=None if cap is None else _hs_Src(
                                    capacity_kw=np.full(24, cap), design_spread_k=5.0),
                                source_cost=None if cost is None else np.full(24, cost))))
                _hs_m_off, _hs_m_zero, _hs_m_free = _hs_m(None, None), _hs_m(0.0, 0.0), _hs_m(_hs_math.inf, 0.0)
                _hs_mx[(_hs_tz, _hs_mode, _hs_l, _hs_pv is not None)] = (
                    _hs_m_zero.power_schedule == _hs_m_off.power_schedule
                    and _hs_m_zero.objective_value == _hs_m_off.objective_value
                    and _hs_m_zero.source_kw_schedule is None,
                    sum(_hs_m_free.power_schedule) <= sum(_hs_m_off.power_schedule) + 1e-9,
                )
R.check(
    "part 2 D12 matrix: on every layout, valve mode, tank volume and PV row a zero-capacity source "
    "is the solve without one bit for bit, and free fuel never plans more pump kWh (#4001)",
    len(_hs_mx) == 24 and all(a and b for a, b in _hs_mx.values()),
    f"{ {k: v for k, v in _hs_mx.items() if not all(v)} }",
)
# R11-OUTSIDE-HYBRID-SOURCE-P3B carry 17e604f4: the design's section-4 rows the
# matrix above leaves (verdict a53e831ab7 finding 3): an on/off compressor, the
# capacity tariff, a combi store, tanks of 10 and 35 L and the smart-read valve.
# Per row the null (zero capacity is no source bit for bit) and free <= off. A
# grid fee reaches the solve inside the prices, so the price rows carry it. With
# no valve the null holds and the source is never passed (the coordinator's
# refusal, tests/features_model.py); free <= off is not claimed there (finding 1).
_hs_rows5 = {
    "on/off compressor": ({}, {"clamp_planned_levels": True}),
    "capacity tariff": ({}, {"peak_price_per_kw": 5.0, "peak_threshold_kw": 1.0}),
    "combi store": ({"dhw_enabled": True, "dhw_tank_volume": 200.0, "one_store": True}, {}),
    "tank 10 L": ({"buffer_tank_volume": 10.0}, {}),
    "tank 35 L": ({"buffer_tank_volume": 35.0}, {}),
    "smart_read valve": ({"mixing_valve_mode": "smart_read"}, {}),
    "no valve": ({"mixing_valve_mode": "none"}, {}),
}
_hs_mx5 = {}
for _hs_name, (_hs_pf, _hs_cf) in _hs_rows5.items():
    _hs_p5 = _dsp_om.ThermalParameters(**{"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, **_hs_pf})
    _hs_p5.mixing_valve_target = 21.0
    _hs_st5 = _hs_replace(_hs_state(), dhw_temperature=48.0, dhw_hours_since_legionella=20.0) if _hs_p5.dhw_enabled else _hs_state()

    def _hs_m5(cap, cost, _p=_hs_p5, _c=_hs_cf, _s=_hs_st5):
        return _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_p), _dsp_om.OptimizationConfig(**_c)).optimize(
            inputs=_dsp_om.SolveInputs(
                state=_s, start_time=datetime(2026, 1, 10, tzinfo=UTC),
                forecast=_dsp_om.ForecastSeries(
                    prices=_hs_prices[:24], outdoor_temps=_hs_out[:24],
                    second_source=None if cap is None else _hs_Src(capacity_kw=np.full(24, cap), design_spread_k=5.0),
                    source_cost=None if cost is None else np.full(24, cost))))
    _hs_o5, _hs_z5, _hs_f5 = _hs_m5(None, None), _hs_m5(0.0, 0.0), _hs_m5(_hs_math.inf, 0.0)
    _hs_mx5[_hs_name] = (
        _hs_z5.power_schedule == _hs_o5.power_schedule and _hs_z5.objective_value == _hs_o5.objective_value
        and _hs_z5.source_kw_schedule is None,
        _hs_name == "no valve" or sum(_hs_f5.power_schedule) <= sum(_hs_o5.power_schedule) + 1e-9,
        _hs_p5.one_store if _hs_name == "combi store" else True,
    )
R.check(
    "part 3b D12 rows (carry 17e604f4): on an on/off compressor, under the capacity tariff, with a combi "
    "store, a 10 or 35 L tank and a smart-read valve, a zero-capacity source is the solve without one bit "
    "for bit and free fuel never plans more pump kWh; with no valve the null holds (#4001)",
    len(_hs_mx5) == 7 and all(all(v) for v in _hs_mx5.values()),
    f"{ {k: v for k, v in _hs_mx5.items() if not all(v)} }",
)
# Carry 2b6ab7c0 (design 558aa60aa6 section 5): the terminal cap reads the COP
# map. The same source price binds under a map whose heat costs more than it and
# leaves a cheaper map's refill untouched, so the cap moves when the map moves.
_hs_maps = {"low": "-15 -7 2 7\n35 1.2 1.3 1.4 1.5\n55 1.0 1.1 1.2 1.3\n",
            "high": "-15 -7 2 7\n35 5.0 5.5 6.0 6.5\n55 4.0 4.5 5.0 5.5\n"}
_hs_tcm = {}
for _hs_k, _hs_txt in _hs_maps.items():
    _hs_mo = _hs_opt()
    _hs_mo.model.params.cop_map = _dsp_om.ThermalParameters.from_config(
        {"heat_pump_cop_map": _hs_txt, "heat_pump_cop_map_includes_defrost": True}).cop_map
    _hs_tcm[_hs_k] = (_hs_mo._terminal_cost(*_hs_tc_args)[0](*_hs_cold),
                      _hs_mo._terminal_cost(*_hs_tc_args, source_price=0.1)[0](*_hs_cold),
                      _hs_mo.model.params.cop_map is not None)
R.check(
    "part 3b map-on fixture (carry 2b6ab7c0): the terminal refill follows the COP map, and one source "
    "price caps the low-COP map's refill while the high-COP map's stays its own (#4001)",
    _hs_tcm["low"][2] and _hs_tcm["high"][2]
    and _hs_tcm["high"][0] < _hs_tcm["low"][0]
    and _hs_tcm["low"][1] < _hs_tcm["low"][0]
    and _hs_tcm["high"][1] == _hs_tcm["high"][0],
    f"{_hs_tcm}",
)
import subprocess as _hs_sp  # noqa: E402
R.check(
    "part 2: the hot-water planner reads no source (pricing pump hot water against it is part 5) (#4001)",
    _hs_sp.run(["git", "grep", "-n", "second_source", "--",
                "custom_components/heatpump_optimizer/dhw_planner.py"],
               capture_output=True, text=True).stdout == "",
)

R.section("R11-OUTSIDE-HYBRID-SOURCE-P4 part 4 (#4001, Markus8510): planned fuel and refill cap")
# Failing test & planned-fuel checks (design 558aa60aa6 section 8 / carry 6c34322b):
# hybrid heat enters _planned_fuel_sek under "hybrid", subtracts from
# predicted_savings on both _optimize_space_only and _optimize_with_dhw, keeps
# predicted_cost electricity-only and source_fuel_cost / source_kw_schedule intact.
_hs_p4_pump_off = _hs_opt().optimize(inputs=_dsp_om.SolveInputs(
    state=_hs_state(),
    forecast=_hs_series(2.0),
    limits=_dsp_om.SolveLimits(space_pins=np.zeros(_HS_N, dtype=bool)),
    start_time=datetime(2026, 1, 10, tzinfo=UTC)))
R.check(
    "part 4 failing test: pump forced off with dear boiler covering load cannot show positive saving (#4001)",
    _hs_p4_pump_off.source_fuel_cost is not None
    and _hs_p4_pump_off.source_fuel_cost > 0.0
    and _hs_p4_pump_off.fuel_cost == {"hybrid": _hs_p4_pump_off.source_fuel_cost}
    and _hs_p4_pump_off.predicted_savings <= 0.0,
    f"fuel={_hs_p4_pump_off.fuel_cost} src={_hs_p4_pump_off.source_fuel_cost} "
    f"sav={_hs_p4_pump_off.predicted_savings}",
)

_hs_p4_mid = _hs_solve(_HS_MID_COST)
_hs_p4_dhw_p = _dsp_om.ThermalParameters(
    mixing_valve_mode="manual", buffer_tank_volume=750.0, dhw_enabled=True)
_hs_p4_dhw_p.mixing_valve_target = 21.0
_hs_p4_dhw_opt = _dsp_om.HeatPumpOptimizer(
    _dsp_om.ThermalModel(_hs_p4_dhw_p), _dsp_om.OptimizationConfig())
_hs_p4_dhw_res = _hs_p4_dhw_opt.optimize(inputs=_dsp_om.SolveInputs(
    state=_hs_replace(_hs_state(), dhw_temperature=50.0, dhw_hours_since_legionella=20.0),
    forecast=_hs_series(_HS_MID_COST),
    start_time=datetime(2026, 1, 10, tzinfo=UTC)))
R.check(
    "part 4: fuel_cost records hybrid == source_fuel_cost on both space-only and DHW paths (#4001)",
    _hs_p4_mid.source_fuel_cost is not None and _hs_p4_mid.source_fuel_cost > 0.0
    and _hs_p4_mid.fuel_cost == {"hybrid": _hs_p4_mid.source_fuel_cost}
    and _hs_free.fuel_cost == {"hybrid": 0.0}
    and _hs_p4_dhw_res.source_fuel_cost is not None and _hs_p4_dhw_res.source_fuel_cost > 0.0
    and _hs_p4_dhw_res.fuel_cost == {"hybrid": _hs_p4_dhw_res.source_fuel_cost},
    f"space={_hs_p4_mid.fuel_cost}/{_hs_p4_mid.source_fuel_cost} "
    f"free={_hs_free.fuel_cost} dhw={_hs_p4_dhw_res.fuel_cost}/{_hs_p4_dhw_res.source_fuel_cost}",
)

# Perturbation at fixed zero-pump schedule (space_pins=False): doubling source_cost
# doubles fuel_cost['hybrid'] and drops predicted_savings by source_fuel_cost while
# predicted_cost stays identical.
_hs_p4_zeros = _dsp_om.SolveLimits(space_pins=np.zeros(_HS_N, dtype=bool))
_hs_p4_fix1 = _hs_opt().optimize(inputs=_dsp_om.SolveInputs(
    state=_hs_state(), forecast=_hs_series(_HS_MID_COST), limits=_hs_p4_zeros,
    start_time=datetime(2026, 1, 10, tzinfo=UTC)))
_hs_p4_fix2 = _hs_opt().optimize(inputs=_dsp_om.SolveInputs(
    state=_hs_state(), forecast=_hs_series(2.0 * _HS_MID_COST), limits=_hs_p4_zeros,
    start_time=datetime(2026, 1, 10, tzinfo=UTC)))
_hs_p4_drop = _hs_p4_fix1.predicted_savings - _hs_p4_fix2.predicted_savings
R.check(
    "part 4 perturbation: doubling source_cost at fixed pump schedule doubles fuel_cost and drops saving by source_fuel_cost",
    _hs_p4_fix1.source_fuel_cost > 0.0
    and _hs_p4_fix1.power_schedule == _hs_p4_fix2.power_schedule
    and _hs_p4_fix1.predicted_cost == _hs_p4_fix2.predicted_cost
    and abs(_hs_p4_fix2.fuel_cost["hybrid"] - 2.0 * _hs_p4_fix1.fuel_cost["hybrid"]) < 1e-9
    and abs(_hs_p4_drop - _hs_p4_fix1.source_fuel_cost) < 1e-9,
    f"drop={_hs_p4_drop} f1={_hs_p4_fix1.fuel_cost} f2={_hs_p4_fix2.fuel_cost}",
)

# Null controls: cost None, cap None, and zero capacity leave savings identical
# to mode off; zero capacity/free keep savings unmoved; _start_gap_cost stays source-free.
_hs_p4_nocost = _hs_solve(None, _hs_math.inf)
_hs_p4_zerocap = _hs_solve(0.5, 0.0)
_hs_p4_gap_opt = _hs_opt()
_hs_p4_h_on = _hs_hz
_hs_p4_h_off = _hs_hz_off
_hs_p4_w_on = _dsp_om.WeatherSeries.from_horizon(_hs_p4_h_on)
_hs_p4_w_off = _dsp_om.WeatherSeries.from_horizon(_hs_p4_h_off)
_hs_p4_caps = _hs_p4_gap_opt._settlement_caps(_hs_p4_h_on.outdoor_temps)
_hs_p4_sg_on = _hs_p4_gap_opt._start_gap_cost(
    _hs_p4_h_on.initial_state, _hs_p4_w_on, _hs_p4_h_on.comfort_targets,
    _hs_p4_h_on.money_prices, _hs_p4_h_on.outdoor_temps, _hs_p4_caps, _hs_p4_h_on.humidity, 1.0, _dsp_om.EndGap(0.5))
_hs_p4_sg_off = _hs_p4_gap_opt._start_gap_cost(
    _hs_p4_h_off.initial_state, _hs_p4_w_off, _hs_p4_h_off.comfort_targets,
    _hs_p4_h_off.money_prices, _hs_p4_h_off.outdoor_temps, _hs_p4_caps, _hs_p4_h_off.humidity, 1.0, _dsp_om.EndGap(0.5))
R.check(
    "part 4 null: cost None, cap 0, and _start_gap_cost preserve mode-off savings and bit identity",
    _hs_off.fuel_cost == {} and _hs_p4_nocost.fuel_cost == {}
    and _hs_p4_nocost.predicted_savings == _hs_off.predicted_savings
    and _hs_p4_zerocap.fuel_cost == {}
    and _hs_p4_zerocap.predicted_savings == _hs_off.predicted_savings
    and _hs_p4_sg_on == _hs_p4_sg_off,
    f"nocost={_hs_p4_nocost.fuel_cost} zerocap={_hs_p4_zerocap.fuel_cost} sg=({_hs_p4_sg_on},{_hs_p4_sg_off})",
)

# Refill cap in _deferred_energy_cost and _settle_horizon:
# 1) Deficit capped at cheap source_price, unchanged at dear source_price;
# 2) Sign-symmetric surplus credit capped equally (_charge + _credit == 0);
# 3) Balanced stored_gap == 0.0 with cop_dhw != cop stays unchanged (both signs);
# 4) Negative electricity price preserved even with source_price == 0.0;
# 5) _settle_horizon passes end_price to both house_end and end (DHW), wood declares none.
_hs_p4_ref_p = _dsp_om.ThermalParameters(
    mixing_valve_mode="manual", buffer_tank_volume=750.0, dhw_enabled=True)
_hs_p4_ref_p.mixing_valve_target = 21.0
_hs_p4_ref_opt = _dsp_om.HeatPumpOptimizer(
    _dsp_om.ThermalModel(_hs_p4_ref_p), _dsp_om.OptimizationConfig())
_hs_p4_warm = _hs_replace(_hs_state(), room_temperature=22.0, slab_temperature=23.0, buffer_tank_temperature=45.0,
                          dhw_temperature=52.0, dhw_hours_since_legionella=10.0)
_hs_p4_cool = _hs_replace(_hs_state(), room_temperature=19.5, slab_temperature=20.0, buffer_tank_temperature=30.0,
                          dhw_temperature=50.0, dhw_hours_since_legionella=10.0)
_hs_p4_hi_px = np.full(_HS_N, 2.0)
_hs_p4_neg_px = np.full(_HS_N, -0.5)
_hs_p4_out_c = np.full(_HS_N, -5.0)
_hs_p4_uncap = _hs_p4_ref_opt._deferred_energy_cost(
    _hs_p4_warm, _hs_p4_cool, _hs_p4_hi_px, _hs_p4_out_c)
_hs_p4_cheap = _hs_p4_ref_opt._deferred_energy_cost(
    _hs_p4_warm, _hs_p4_cool, _hs_p4_hi_px, _hs_p4_out_c, source_price=0.05)
_hs_p4_dear = _hs_p4_ref_opt._deferred_energy_cost(
    _hs_p4_warm, _hs_p4_cool, _hs_p4_hi_px, _hs_p4_out_c, source_price=10.0)
_hs_p4_surp_uncap = _hs_p4_ref_opt._deferred_energy_cost(
    _hs_p4_cool, _hs_p4_warm, _hs_p4_hi_px, _hs_p4_out_c)
_hs_p4_surp_cheap = _hs_p4_ref_opt._deferred_energy_cost(
    _hs_p4_cool, _hs_p4_warm, _hs_p4_hi_px, _hs_p4_out_c, source_price=0.05)
_hs_p4_gap_e = (_hs_p4_ref_opt._stored_thermal_energy(_hs_p4_warm)
                - _hs_p4_ref_opt._stored_thermal_energy(_hs_p4_cool))
# Balanced stored_gap == 0.0: push energy from room to DHW using exact mass ratio
_hs_p4_bal_a = _hs_replace(_hs_state(), room_temperature=21.5, dhw_temperature=45.0)
_hs_p4_droom = _hs_p4_ref_opt.model.params.room_thermal_mass * 1.0
_hs_p4_ddhw_dt = _hs_p4_droom / _hs_p4_ref_opt.model.params.dhw_store.capacity_kwh_per_c
_hs_p4_bal_b = _hs_replace(_hs_p4_bal_a, room_temperature=20.5, dhw_temperature=45.0 + _hs_p4_ddhw_dt)
_hs_p4_bal_gap = (_hs_p4_ref_opt._stored_thermal_energy(_hs_p4_bal_a, include_dhw=True)
                  - _hs_p4_ref_opt._stored_thermal_energy(_hs_p4_bal_b, include_dhw=True))
_hs_p4_bal_pos0 = _hs_p4_ref_opt._deferred_energy_cost(_hs_p4_bal_a, _hs_p4_bal_b, _hs_p4_hi_px, _hs_p4_out_c, include_dhw=True)
_hs_p4_bal_posc = _hs_p4_ref_opt._deferred_energy_cost(_hs_p4_bal_a, _hs_p4_bal_b, _hs_p4_hi_px, _hs_p4_out_c, include_dhw=True, source_price=0.05)
_hs_p4_bal_neg0 = _hs_p4_ref_opt._deferred_energy_cost(_hs_p4_bal_b, _hs_p4_bal_a, _hs_p4_hi_px, _hs_p4_out_c, include_dhw=True)
_hs_p4_bal_negc = _hs_p4_ref_opt._deferred_energy_cost(_hs_p4_bal_b, _hs_p4_bal_a, _hs_p4_hi_px, _hs_p4_out_c, include_dhw=True, source_price=0.05)
# The source heats space only: with the tank in the gap, its price caps the house's share alone.
_hs_p4_bal_h0 = _hs_p4_ref_opt._deferred_energy_cost(_hs_p4_bal_a, _hs_p4_bal_b, _hs_p4_hi_px, _hs_p4_out_c)
_hs_p4_bal_hc = _hs_p4_ref_opt._deferred_energy_cost(_hs_p4_bal_a, _hs_p4_bal_b, _hs_p4_hi_px, _hs_p4_out_c, source_price=0.05)
_hs_p4_neg_el0 = _hs_p4_ref_opt._deferred_energy_cost(_hs_p4_warm, _hs_p4_cool, _hs_p4_neg_px, _hs_p4_out_c)
_hs_p4_neg_elc = _hs_p4_ref_opt._deferred_energy_cost(_hs_p4_warm, _hs_p4_cool, _hs_p4_neg_px, _hs_p4_out_c, source_price=0.0)
# _settle_horizon on DHW & wood-only (wood declares no refill cap)
_hs_p4_dhw_caps = _hs_p4_ref_opt._settlement_caps(_hs_p4_h_on.outdoor_temps, dhw_cap=50.0)
_hs_p4_h_cheap = _hs_replace(_hs_p4_h_on, source_cost=np.full(_HS_N, 0.05), prices=_hs_p4_hi_px, raw_prices=None,
                             outdoor_temps=_hs_p4_out_c)
_hs_p4_h_none = _hs_replace(_hs_p4_h_off, prices=_hs_p4_hi_px, raw_prices=None, outdoor_temps=_hs_p4_out_c)
_hs_p4_h_wood = _hs_replace(_hs_p4_h_none, external_heat_kw=np.full(_HS_N, 2.0), fuel_sek_per_kwh={"wood": 0.01})
_hs_p4_sh_on = _hs_p4_ref_opt._settle_horizon(
    _hs_p4_h_cheap, _hs_p4_w_on, _hs_p4_h_cheap.comfort_targets, _hs_p4_warm, _hs_p4_cool, 1.0,
    dhw_caps=_hs_p4_dhw_caps)
_hs_p4_sh_off = _hs_p4_ref_opt._settle_horizon(
    _hs_p4_h_none, _hs_p4_w_off, _hs_p4_h_none.comfort_targets, _hs_p4_warm, _hs_p4_cool, 1.0,
    dhw_caps=_hs_p4_dhw_caps)
_hs_p4_sh_wood = _hs_p4_ref_opt._settle_horizon(
    _hs_p4_h_wood, _hs_p4_w_off, _hs_p4_h_wood.comfort_targets, _hs_p4_warm, _hs_p4_cool, 1.0,
    dhw_caps=_hs_p4_dhw_caps)
R.check(
    "part 4 refill cap: cheap source_price caps deficit & surplus symmetrically, leaves dear, zero-gap (cop!=cop_buf), "
    "negative-spot and wood-only intact, caps the house's share alone beside the tank, and _settle_horizon applies end_price (#4001)",
    0.0 < _hs_p4_cheap < _hs_p4_uncap
    and abs(_hs_p4_cheap - _hs_p4_gap_e * 0.05) < 1e-9
    and _hs_p4_dear == _hs_p4_uncap
    and abs(_hs_p4_cheap + _hs_p4_surp_cheap) < 1e-12
    and _hs_p4_surp_cheap > _hs_p4_surp_uncap
    and abs(_hs_p4_bal_gap) < 1e-12
    and _hs_p4_bal_pos0 != 0.0 and _hs_p4_bal_hc != _hs_p4_bal_h0
    and abs(_hs_p4_bal_posc - (_hs_p4_bal_pos0 - _hs_p4_bal_h0 + _hs_p4_bal_hc)) < 1e-9
    and _hs_p4_bal_neg0 != 0.0 and _hs_p4_bal_negc != _hs_p4_bal_neg0
    and _hs_p4_neg_el0 < 0.0 and _hs_p4_neg_elc == _hs_p4_neg_el0
    and _hs_p4_sh_on < _hs_p4_sh_off
    and _hs_p4_sh_wood == _hs_p4_sh_off,
    f"uncap={_hs_p4_uncap} cheap={_hs_p4_cheap} dear={_hs_p4_dear} surp={_hs_p4_surp_cheap} "
    f"bal=({_hs_p4_bal_pos0},{_hs_p4_bal_posc},{_hs_p4_bal_neg0},{_hs_p4_bal_negc},{_hs_p4_bal_h0},{_hs_p4_bal_hc}) "
    f"neg={(_hs_p4_neg_el0,_hs_p4_neg_elc)} sh={(_hs_p4_sh_on,_hs_p4_sh_off,_hs_p4_sh_wood)}",
)

# Fix review 22e34a8a defect 2: the start's side of the settlement is valued at the
# source's price, as the end's is. An unlimited cheap source then books no saving
# above the thermostat's whole bill on a cold or target-matched start. The tank's
# share of the end stays the pump's to refill: the source heats space only.
_hs_r3_opt = _dsp_om.HeatPumpOptimizer(
    _dsp_om.ThermalModel(_dsp_om.ThermalParameters(
        mixing_valve_mode="manual", buffer_tank_volume=750.0, heat_loss_coefficient=0.25)),
    _dsp_om.OptimizationConfig(horizon_hours=12.0, time_step_minutes=15.0, target_temp=21.0,
                               min_temp=20.0, max_temp=22.0, comfort_weight=0.0, cycling_cost=0.0))
_hs_r3_over = {}
for _hs_r3_t in (18.0, 21.0):
    _hs_r3_res = _hs_r3_opt.optimize(inputs=_dsp_om.SolveInputs(
        state=_dsp_om.ThermalState(room_temperature=_hs_r3_t, slab_temperature=_hs_r3_t + 1.0,
                                   buffer_tank_temperature=35.0, outdoor_temperature=-10.0,
                                   dhw_temperature=50.0),
        start_time=datetime(2026, 1, 10, tzinfo=UTC),
        forecast=_dsp_om.ForecastSeries(
            prices=np.full(48, 2.0), outdoor_temps=np.full(48, -10.0),
            second_source=_hs_Src(capacity_kw=np.full(48, _hs_math.inf), design_spread_k=5.0),
            source_cost=np.full(48, 0.05))))
    if not _hs_r3_res.predicted_savings <= _hs_r3_res.baseline_cost:
        _hs_r3_over[_hs_r3_t] = (_hs_r3_res.predicted_savings, _hs_r3_res.baseline_cost)
_hs_r3_dhw_lo = _hs_replace(_hs_p4_warm, dhw_temperature=45.0)
_hs_r3_dhw_hi = _hs_replace(_hs_p4_warm, dhw_temperature=55.0)


def _hs_r3_tank_share(h, w):
    return (_hs_p4_ref_opt._settle_horizon(h, w, h.comfort_targets, _hs_r3_dhw_hi, _hs_r3_dhw_lo, 1.0,
                                           dhw_caps=_hs_p4_dhw_caps)
            - _hs_p4_ref_opt._settle_horizon(h, w, h.comfort_targets, _hs_r3_dhw_hi, _hs_r3_dhw_hi, 1.0,
                                             dhw_caps=_hs_p4_dhw_caps))


_hs_r3_share_on = _hs_r3_tank_share(_hs_p4_h_cheap, _hs_p4_w_on)
_hs_r3_share_off = _hs_r3_tank_share(_hs_p4_h_none, _hs_p4_w_off)
R.check(
    "part 4 settlement: a cheap unlimited source books no saving above the baseline bill on a cold or matched "
    "start, and the tank's end share is priced as without the source (fix review 22e34a8a)",
    not _hs_r3_over and _hs_r3_share_off > 1.0 and abs(_hs_r3_share_on - _hs_r3_share_off) < 1e-9,
    f"over={_hs_r3_over} tank=({_hs_r3_share_on},{_hs_r3_share_off})",
)

R.section("hot-water approach learned per install (R11-OUTSIDE-DHW-APPROACH-LEARNER, Bankaifan #3529)")
# Bankaifan's 60 s series (#3529, comment 7556716141), cut by dev/audit/harnesses/dhw_short_charge.py.
import bisect as _ap_bisect  # noqa: E402
from pathlib import Path as _ApPath  # noqa: E402

from heatpump_optimizer import dhw_approach as _ap  # noqa: E402
from heatpump_optimizer.const import COMBI_TANK_PRESETS as _AP_PRESETS  # noqa: E402
from heatpump_optimizer.inputs import InputReader as _ApReader  # noqa: E402

_AP_FIX = json.loads((_ApPath(__file__).resolve().parents[1] / "dev" / "audit" / "harnesses" / "dhw_short_charge"
                      / "contrib-2026-12-05-to-07.json").read_text())
_AP_MODE, _AP_SUP, _AP_TANK = "sensor.e_7ed5f45e6c", "sensor.heat_pump_supply_temp", "sensor.dhw_temp"
_AP_MIN = timedelta(minutes=1)
_AP_CFG = SimpleNamespace(mode_leg_heat_min_minutes=10.0, mode_leg_dhw_min_minutes=10.0)
_AP_S = _ap.Sample
_AP_PASSES = (_AP_S(14.5, True, False), _AP_S(15.5, True, True), _AP_S(1.5, True, False), _AP_S(7.0, True, False))


def _ap_rows(entity):
    return [(datetime.fromisoformat(r[0]), float(r[1])) for r in _AP_FIX["states"][entity]]


def _ap_at(rows, t):
    """The row in force at ``t``: its value and its age in minutes, as a polling source reports it."""
    i = _ap_bisect.bisect_right([r[0] for r in rows], t) - 1
    return (rows[i][1], (t - rows[i][0]).total_seconds() / 60.0) if i >= 0 else (None, None)


def _ap_charges():
    """Each run of the operating-mode sensor in hot water: entry and exit."""
    out, entry = [], None
    for row in _AP_FIX["states"][_AP_MODE]:
        t = datetime.fromisoformat(row[0])
        if row[1] == "hot_water" and entry is None:
            entry = t
        elif row[1] != "hot_water" and entry is not None:
            out.append((entry, t))
            entry = None
    return out


class _ApStore:
    saved = None

    async def async_save(self, data):
        self.saved = data


def _ap_ctx(t, sup, tank, **over):
    s, sa = _ap_at(sup, t)
    k, ka = _ap_at(tank, t)
    return _ds_mod.SwitchContext(**{"supply_c": s, "supply_age_min": sa, "supply_polls": True, "tank_c": k,
                                    "tank_age_min": ka, "tank_polls": True, **over})


def _ap_drive(sup=None, served=10.0, rec=None, **over):
    """Every fixture charge through note_mode_write and a note_pass each minute, as the arbiter drives them."""
    sup, tank = sup or _ap_rows(_AP_SUP), _ap_rows(_AP_TANK)
    if rec is None:
        rec = _ds_mod._Record(None, _ApStore())
        rec.loaded, rec.served_dhw_min = True, served
    for entry, exit_ in _ap_charges():
        _ds_mod.note_mode_write(rec, entry, _ML_H, _ML_D, _ap_ctx(entry, sup, tank, **over))
        t = entry + _AP_MIN
        while t < exit_:
            _asyncio.run(_ds_mod.note_pass(rec, t, _ap_ctx(t, sup, tank, **over)))
            t += _AP_MIN
        _ds_mod.note_mode_write(rec, exit_, _ML_D, _ML_H, _ap_ctx(exit_, sup, tank, **over))
    return rec


_ap_rec = _ap_drive()
_ap_got = _ap_rec.learner.approach
_ap_series = (14.5, 15.5, 1.5, 7.0)  # dhw_short_charge.py series, the passed charges
_ap_rule = _ds_legs.entry_rule(_ds_legs.DEFAULT_RULE, _AP_CFG, _ds_legs.IDLE, False, _ap_got.minutes)
_ap_base = _ds_legs.entry_rule(_ds_legs.DEFAULT_RULE, _AP_CFG, _ds_legs.IDLE, False)
R.check(
    "the fixture's charges, driven on the 1-min tick, keep the four passes within one tick of the series and tally "
    "the two short legs; the estimate is 10.75 within one tick and serves the hot-water leg it; null: no approach "
    "serves the configured 10",
    len(_ap_got.samples) == 4 and _ap_got.short == 2 and all(s.passed for s in _ap_got.samples)
    and all(abs(s.minutes - m) <= 1.0 for s, m in zip(_ap_got.samples, _ap_series))
    and abs(_ap_got.minutes - 10.75) <= 1.0 and _ap_rule.dhw_min == _ap_got.minutes > 10.0
    and len(_ap_rec.store.saved["dhw_approach"]["samples"]) == 4
    and _ap_base.dhw_min == 10.0,
    f"{_ap_got} {_ap_got.minutes} {_ap_rule} {_ap_base}",
)
_ap_table = (_ap.estimate(_AP_PASSES, False), _ap.estimate(_AP_PASSES[:1] + _AP_PASSES[2:], False),
             _ap.estimate((*_AP_PASSES, _AP_S(10.75, False, False)), False),
             _ap.estimate((*_AP_PASSES[2:], *(_AP_S(10.75, False, False),) * 3), False),
             _ap.estimate((_AP_S(5.0, True, False), _AP_S(6.0, True, False), *(_AP_S(9.0, False, False),) * 2), False))
R.check(
    "the product-limit median of the design's table: the passes give 10.75 (the midpoint at survival 0.5), without "
    "15.5 they give 7.0, one leg censored at 10.75 lifts it to 14.5, two passes beside three such legs give 10.75; "
    "survival reaching 0.5 exactly at the last pass reads the largest kept duration, 9",
    _ap_table == (10.75, 7.0, 14.5, 10.75, 9.0), str(_ap_table),
)


def _ap_run(at, latch=True, steps=14):
    """From the passes, append legs censored at ``at`` minutes (or at the minimum served, ``None``)."""
    a = _ap.Approach(_AP_PASSES)
    a.raised = a.minutes > 0.0
    seq = [a.minutes]
    for _ in range(steps):
        served = max(10.0, seq[-1]) if at is None else at
        a.book_leg(served, False, False, served)
        a.raised = a.raised and latch
        seq.append(a.minutes)
    return seq


_ap_latched, _ap_served, _ap_unlatched = _ap_run(10.75), _ap_run(None), _ap_run(10.75, latch=False)
R.check(
    "once raised, legs cut at the learned minimum before the pass never undo the raise: appending legs censored at "
    "10.75 past every pass's eviction holds the estimate at or above 10.75, as the design's sequence",
    _ap_latched == [10.75] + [14.5] * 6 + [15.0] + [10.75] * 7 and min(_ap_latched) >= 10.75, str(_ap_latched),
)
R.check(
    "the gate's own control: the same run with the raised flag cleared at each step reaches 0 at the 10th append",
    _ap_unlatched[10] == 0.0 and all(v > 0.0 for v in _ap_unlatched[:10]), str(_ap_unlatched),
)
R.check(
    "legs censored at the minimum served each time climb to the cap and stay there: a frozen supply that never "
    "passes reads as a long approach, bounded by one plan step",
    _ap_served == [10.75, 14.5, 14.5] + [15.0] * 12 and max(_ap_served) <= _ds_legs.LEG_MIN_MAX_MINUTES,
    str(_ap_served),
)
R.check(
    "eviction lowers by design: the 15.5 pass leaving the window drops the estimate from 15.0 to 10.75",
    _ap_latched[7:9] == [15.0, 10.75], str(_ap_latched[6:10]),
)
_ap_short = _ap.Approach(_AP_PASSES)
_ap_short_before = _ap_short.minutes
_ap_short.book_leg(4.0, False, False, 10.0)
R.check(
    "a leg censored below the minimum it was served is tallied, not kept, and leaves the estimate unchanged",
    _ap_short.short == 1 and len(_ap_short.samples) == 4 and _ap_short.minutes == _ap_short_before,
    f"{_ap_short}",
)
_ap_fresh = _ap.Approach()
for _ in range(3):
    _ap_fresh.book_leg(12.0, False, False, 10.0)
R.check(
    "a fresh install never raises from censored evidence alone: three long legs without a pass read 0 and set no "
    "flag; null control, one pass among them raises",
    _ap_fresh.minutes == 0.0 and not _ap_fresh.raised
    and _ap.estimate((*_ap_fresh.samples, _AP_S(9.0, True, False)), False) > 0.0,
    f"{_ap_fresh}",
)

# The stamp a comparison is taken at (carries r1, r4).
_ap_five = []
for _ap_row in _ap_rows(_AP_SUP):
    if not _ap_five or _ap_row[0] - _ap_five[-1][0] >= timedelta(minutes=5):
        _ap_five.append(_ap_row)
_ap_slow = _ap_drive(_ap_five).learner.approach
R.check(
    "a supply reporting every 5 min closes each charge at its first report above the tank: never before the 1-min "
    "close, at most 5 min after it",
    len(_ap_slow.samples) == 4
    and all(0.0 <= s.minutes - f.minutes <= 5.0 for s, f in zip(_ap_slow.samples, _ap_got.samples)),
    f"{_ap_slow}",
)
_ap_ep = _ap.Episode(_DS_T0, False, 10.0)
_ap_when = _DS_T0 + timedelta(minutes=3)
_ap_stamps = {
    "polling, stamped before entry": _ap.passed_minutes(_ap_ep, _ap_when, (50.0, 4.0, True), (45.0, 3.5, True)),
    "polling, stamped at entry": _ap.passed_minutes(_ap_ep, _ap_when, (50.0, 3.0, True), (45.0, 3.0, True)),
    "polling, stamped after entry": _ap.passed_minutes(_ap_ep, _ap_when, (50.0, 1.0, True), (45.0, 0.0, True)),
    "on-change supply, held": _ap.passed_minutes(_ap_ep, _ap_when, (50.0, 40.0, False), (45.0, 0.5, True)),
    "on-change tank falls below a held supply": _ap.passed_minutes(
        _ap_ep, _ap_when, (50.0, 4.0, True), (45.0, 30.0, False)),
    "age ahead of the clock": _ap.passed_minutes(_ap_ep, _ap_when, (50.0, -1.0, True), (45.0, 0.0, True)),
    "supply at the tank": _ap.passed_minutes(_ap_ep, _ap_when, (45.0, 0.0, True), (45.0, 0.0, True)),
}
R.check(
    "a comparison of polling readings both stamped before entry is no close; one stamped after closes at the "
    "later stamp; an "
    "on-change source is current at the tick, so its report or the tank's fall closes there; an unknowable age "
    "or supply at the tank does not close",
    _ap_stamps == {"polling, stamped before entry": None, "polling, stamped at entry": None,
                   "polling, stamped after entry": 3.0,
                   "on-change supply, held": 3.0, "on-change tank falls below a held supply": 3.0,
                   "age ahead of the clock": None, "supply at the tank": None},
    str(_ap_stamps),
)


def _ap_one(first=None, later=None, **ctx):
    """One episode opened at T0 with supply below the tank, a pass at +1 min with ``later``, then supply above."""
    rec = _ds_mod._Record(None, _ApStore())
    rec.loaded, rec.served_dhw_min = True, 10.0
    base = {"supply_c": 30.0, "supply_age_min": 0.0, "supply_polls": True, "tank_c": 45.0, "tank_age_min": 0.0,
            "tank_polls": True}
    _ds_mod.note_mode_write(rec, _DS_T0, _ML_H, _ML_D, _ds_mod.SwitchContext(**{**base, **ctx, **(first or {})}))
    opened = rec.approach_ep is not None
    _asyncio.run(_ds_mod.note_pass(rec, _DS_T0 + _AP_MIN, _ds_mod.SwitchContext(**{**base, **ctx, **(later or {})})))
    _asyncio.run(_ds_mod.note_pass(rec, _DS_T0 + 2 * _AP_MIN, _ds_mod.SwitchContext(
        **{**base, **ctx, **(later or {}), "supply_c": 50.0})))
    return opened, rec.learner.approach.samples, rec.approach_ep


_ap_cases = {
    "reference": _ap_one(),
    "feedback loop moved": _ap_one(later={"loop_moved": True}),
    "electric heat lit": _ap_one(later={"electric_heat": True}),
    "electric heat lit as supply passes": _ap_one(later={"electric_heat": True, "supply_c": 50.0}),
    "defrost": _ap_one(later={"defrosting": True}),
    "not plan control": _ap_one(later={"plan_control": False}),
    "supply off": _ap_one(later={"supply_on": False}),
}  # R12-OWNER-COMBI-LAYERED: a combi store is two ordinary tanks, so it no longer voids an episode.
_ap_case_shape = {k: (v[0], len(v[1]), v[2] is None) for k, v in _ap_cases.items()}
R.check(
    "the episode void set: the power-feedback loop keeps the episode, which closes passed; electric heat, defrost, "
    "a non-plan mode or supply off drop it unbooked; void_cause still names feedback_loop",
    _ap_case_shape == {"reference": (True, 1, True), "feedback loop moved": (True, 1, True),
                       "electric heat lit": (True, 0, True), "electric heat lit as supply passes": (True, 0, True),
                       "defrost": (True, 0, True),
                       "not plan control": (True, 0, True), "supply off": (True, 0, True)}
    and _ds_mod.SwitchContext(loop_moved=True).void_cause() == "feedback_loop",
    str(_ap_case_shape),
)
_ap_opens = {
    "supply at the tank": _ap_one(first={"supply_c": 45.0})[0],
    "no supply reading": _ap_one(first={"supply_c": None})[0],
    "no tank reading": _ap_one(first={"tank_c": None})[0],
    "boost held": _ap_one(first={"boost_held": True})[0],
}
_ap_off = _ds_mod._Record(None, _ApStore())
_ap_off.loaded = True
_ds_mod.note_mode_write(_ap_off, _DS_T0, _ML_H, _ML_D, _ds_mod.SwitchContext(supply_c=30.0, tank_c=45.0))
_ap_unloaded = _ds_mod._Record(None, _ApStore())
_ap_unloaded.served_dhw_min = 10.0
_ds_mod.note_mode_write(_ap_unloaded, _DS_T0, _ML_H, _ML_D, _ds_mod.SwitchContext(supply_c=30.0, tank_c=45.0))
_ap_resend = _ds_mod._Record(None, _ApStore(), leg=(_ML_D, _DS_T0, _ML_H))
_ap_resend.loaded, _ap_resend.served_dhw_min = True, 10.0
_ds_mod.note_mode_write(_ap_resend, _DS_T0, _ML_D, _ML_D, _ds_mod.SwitchContext(supply_c=30.0, tank_c=45.0))
R.check(
    "no episode opens with supply at or above the tank, a reading absent, a void cause, the "  # R12-OWNER-COMBI-LAYERED: no combi void
    "hot-water minimum off (0 served), a store not loaded, or a re-send of hot water",
    _ap_opens == dict.fromkeys(_ap_opens, False) and _ap_off.approach_ep is None
    and _ap_unloaded.approach_ep is None and _ap_resend.approach_ep is None,
    f"{_ap_opens} {_ap_off.approach_ep} {_ap_unloaded.approach_ep} {_ap_resend.approach_ep}",
)


def _ap_kept(stamp):
    """Hot water written over a charge the actual-duty role kept since T0 - 2 min, at a pass stamped ``stamp``."""
    rec = _ds_mod._Record(None, _ApStore(), leg=(_ML_H, _DS_T0 - 30 * _AP_MIN, None))
    rec.loaded, rec.served_dhw_min = True, 10.0
    rec.observed_keep = ("dhw", _DS_T0 - 2 * _AP_MIN, stamp)
    _ds_mod.note_mode_write(rec, _DS_T0, _ML_H, _ML_D, _ds_mod.SwitchContext(supply_c=30.0, tank_c=45.0))
    return rec.approach_ep is not None, rec.leg_observed


_ap_keeps = {"kept at this pass": _ap_kept(_DS_T0), "kept at an earlier pass": _ap_kept(_DS_T0 - _AP_MIN)}
R.check(
    "a hot-water write keeping a charge the pump started (the #3529 observed leg) opens no approach episode; "
    "the same write with the keep stamped at another pass opens one",
    _ap_keeps == {"kept at this pass": (False, True), "kept at an earlier pass": (True, False)},
    str(_ap_keeps),
)
_ap_det = _DsArb(_ML_ON)
_ap_det_rec = _ds_mod.record_for(_ap_det)
_ap_det_rec.loaded, _ap_det_rec.served_dhw_min = True, 10.0
_ds_mod.note_mode_write(_ap_det_rec, _DS_T0, _ML_H, _ML_D, _ds_mod.SwitchContext(supply_c=30.0, tank_c=45.0))
_ap_det_open = _ap_det_rec.approach_ep is not None
_ds_mod.detach(_ap_det)
R.check(
    "detaching the record drops an open approach episode uncounted, as it drops the switch episode",
    _ap_det_open and _ap_det_rec.approach_ep is None and not _ap_det_rec.learner.approach.samples,
    f"{_ap_det_open} {_ap_det_rec.approach_ep}",
)
_ap_left = _ds_mod._Record(None, _ApStore())
_ap_left.loaded, _ap_left.served_dhw_min = True, 10.0
_ap_lctx = _ds_mod.SwitchContext(supply_c=30.0, tank_c=45.0, supply_polls=True, supply_age_min=0.0)
_ds_mod.note_mode_write(_ap_left, _DS_T0, _ML_H, _ML_D, _ap_lctx)
_ds_mod.note_mode_write(_ap_left, _DS_T0 + timedelta(minutes=12), _ML_D, _ML_H, _ap_lctx)
_ap_zero = _ds_mod._Record(None, _ApStore())
_ap_zero.loaded, _ap_zero.served_dhw_min = True, 10.0
_ds_mod.note_mode_write(_ap_zero, _DS_T0, _ML_H, _ML_D, _ap_lctx)
_ds_mod.note_mode_write(_ap_zero, _DS_T0, _ML_D, _ML_H, _ap_lctx)
R.check(
    "a mode write leaving hot water books the open episode censored at its duration and closes it; one leaving "
    "at the entry's instant is tallied short of its minimum",
    _ap_left.learner.approach.samples == (_AP_S(12.0, False, False),) and _ap_left.approach_ep is None
    and _ap_zero.learner.approach.short == 1 and _ap_zero.dirty,
    f"{_ap_left.learner.approach} {_ap_zero.learner.approach}",
)


def _ap_parity(approach, cfg=None):
    """The solve's rule and the arbiter's from one planner_fields call, with a learned approach."""
    c = _DsArb(_ML_ON)
    rec = _ds_mod.record_for(c)
    rec.loaded = True
    rec.learner = _ds_mod.DutySwitchLearner(approach=approach)
    cfg = cfg or _DsConfig.from_mapping(c._config)
    solve = _ml_om._leg_rule(SimpleNamespace(config=_ml_om.OptimizationConfig(**_ds_mod.planner_fields(c, cfg))))
    return solve, _ds_mod.leg_rule(rec, cfg), rec.served_dhw_min


_ap_par = {"learned": _ap_parity(_ap.Approach(_AP_PASSES, True)), "empty": _ap_parity(_ap.Approach()),
           # R12-OWNER-COMBI-LAYERED: a combi store no longer switches the approach off, so it has no null of its own.
           "minimum off": _ap_parity(_ap.Approach(_AP_PASSES, True), cfg=SimpleNamespace(
               mode_leg_heat_min_minutes=10.0, mode_leg_dhw_min_minutes=0.0))}
R.check(
    "planner and arbiter read one latched approach: equal LegRules, the hot-water minimum raised to 10.75 and "
    "served as such; null controls, an empty record and a minimum of 0 serve what they serve today",
    all(s == a for s, a, _ in _ap_par.values())
    and [(v[0].dhw_min, v[2]) for v in _ap_par.values()] == [(10.75, 10.75), (10.0, 10.0), (0.0, 0.0)]
    and all(v[0].heat_min == 10.0 for v in _ap_par.values()),
    str({k: (v[0].dhw_min, v[1].dhw_min, v[2]) for k, v in _ap_par.items()}),
)
_ap_full = _ds_mod.DutySwitchLearner(approach=_ap.Approach(_AP_PASSES, True, 2))
_ap_back = _ds_mod.DutySwitchLearner.from_record(json.loads(json.dumps(_ap_full.stored_record())))
_ap_old = _ds_mod.DutySwitchLearner().stored_record()
_ap_bad = [_ds_mod.DutySwitchLearner.from_record({**_ap_old, "dhw_approach": bad}).approach for bad in (
    {"samples": [], "short": 0}, {"samples": [[1.0, True]], "raised": False, "short": 0},
    {"samples": [[-1.0, True, False]], "raised": False, "short": 0}, {"samples": [], "raised": 1, "short": 0},
    {"samples": [[float("nan"), True, False]], "raised": False, "short": 0},
    {"samples": [[1.0, True, False]] * 11, "raised": False, "short": 0}, "x",
    {"samples": [[0.0, False, False]], "raised": False, "short": 0},
    {"samples": [[1440.5, False, False]], "raised": False, "short": 0},
    {"samples": [], "raised": True, "short": 10**9 + 1})]
_ap_edges = [_ap.Approach.from_stored(doc) for doc in (
    {"samples": [[1440.0, False, False]], "raised": False, "short": 0},
    {"samples": [[1.0, True, False]] * 10, "raised": True, "short": 0},
    {"samples": [], "raised": True, "short": 10**9})]
R.check(
    "the samples and the raised flag survive the store; a record without the key (every older one) reads empty, "
    "flag clear, and writes no key; a malformed or out-of-bound key (a 0-min or 1440.5-min leg, 11 samples) reads "
    "empty and keeps the directions; the bounds themselves (1440 min, 10 samples, tallies of 0 and 1e9) load",
    _ap_back == _ap_full and "dhw_approach" not in _ap_old
    and _ds_mod.DutySwitchLearner.from_record(_ap_old) == _ds_mod.DutySwitchLearner()
    and all(b == _ap.Approach() for b in _ap_bad)
    and [len(e.samples) for e in _ap_edges] == [1, 10, 0] and _ap_edges[1].raised and _ap_edges[2].short == 10**9,
    f"{_ap_back.approach} {_ap_bad} {_ap_edges}",
)
_ap_pub = (_ds_mod.DutySwitchLearner().published(_DS_T0), _ap_full.published(_DS_T0))
R.check(
    "the compressor-starts sensor publishes the estimate, the kept count and the short tally once a leg is booked; "
    "an install with none publishes no new key",
    _ap_pub == ({}, {"dhw_approach_minutes": 10.75, "dhw_approach_kept": 4, "dhw_approach_short": 2}),
    str(_ap_pub),
)


def _ap_inputs(supply, tank, params=None):
    """approach_inputs over states with units, through the arbiter's InputReader."""
    hass = FakeHass({"sensor.sup": FakeState(supply[0], attributes={"unit_of_measurement": supply[1]}),
                     "sensor.tank": FakeState(tank[0], attributes={"unit_of_measurement": tank[1]})})
    reader = _ApReader(hass, {"heat_pump_supply_temp_entity": "sensor.sup", "dhw_temp_entity": "sensor.tank"})
    return _ds_mod.approach_inputs(reader)


_ap_hass = FakeHass({"sensor.sup": FakeState("30.0", attributes={"unit_of_measurement": "°C"})})
_ap_hass.states.get("sensor.sup").last_updated = _DS_T0
_ap_hass.states.get("sensor.sup").last_reported = _DS_T0 + timedelta(minutes=1)
_ap_seen = _ds_mod.approach_inputs(_ApReader(_ap_hass, {"heat_pump_supply_temp_entity": "sensor.sup"}))
_ap_quiet = _ap_inputs(("30.0", "°C"), ("45.0", "°C"))
R.check(
    "a source seen re-reporting reads as polling and one that reports on change does not; an unconfigured DHW probe "
    "reads no value and no polling",
    _ap_seen["supply_polls"] is True and _ap_seen["tank_polls"] is False and _ap_seen["tank_c"] is None
    and _ap_quiet["supply_polls"] is False and _ap_quiet["tank_polls"] is False,
    f"{_ap_seen} {_ap_quiet}",
)
_ap_units = {u: _ap_inputs(v, ("45.0", "°C")) for u, v in (
    ("°C", ("30.0", "°C")), ("°F", ("86.0", "°F")), ("K", ("303.15", "K")))}
R.check(
    "the supply and the tank are read in °C through InputReader.read whatever their units: a supply in °F or K "
    "beside a tank in °C gives the same readings as all-°C",
    all(abs(v["supply_c"] - 30.0) < 1e-6 and v["tank_c"] == 45.0 for v in _ap_units.values()),
    str({u: (v["supply_c"], v["tank_c"]) for u, v in _ap_units.items()}),
)


R.check(
    "R12-OWNER-COMBI-LAYERED: approach_inputs reads supply and tank directly without a combi bypass",
    set(_ap_quiet) == {"supply_c", "supply_age_min", "supply_polls", "tank_c", "tank_age_min", "tank_polls"},
    str(_ap_quiet),
)


# --- heat price per plan step (#4167, requested by rasenschachmatt) -----------
R.section("the plan publishes each step's heat price: its price over the COP it planned (#4167)")

from plants import (  # noqa: E402
    _HP_MAP, _HP_STEPS, _HP_T0, _HpDhwPlanner, _HpTM, _HpTP, _hp, _hp_coord, _hp_learned_derate, _hp_mode,
    _hp_replace, _hp_sim_cops, _hp_solve, _hp_weather,
)


_hp_hum = np.full(96, 92.0)
_hp_cases = {
    "nameplate law": _hp_solve(),
    "performance map": _hp_solve(_HpTP.from_config({"heat_pump_cop_map": _HP_MAP})),
    "learned scale 0.8": _hp_solve(cop_scale=0.8),
    "valve, flow-priced COP": _hp_solve(mixing_valve_mode="manual", cop_flow_carnot=True),
    "two zones": _hp_solve(two_zone_enabled=True),
    "humidity forecast": _hp_solve(humidity=_hp_hum, ambient_humidity=None),
    "humidity forecast, learned defrost derate": _hp_solve(
        humidity=_hp_hum, ambient_humidity=None, defrost_derate=_hp_learned_derate()),
}
_hp_mismatch = {}
for _hp_name, (_hp_m, _hp_r, _hp_w) in _hp_cases.items():
    _hp_h = _hp_hum if _hp_name.startswith("humidity forecast") else None
    for _hp_i in _HP_STEPS:
        _hp_flow, _hp_seen = _hp_sim_cops(_hp_m, _hp_r, _hp_w, _hp_i, _hp_h)
        if not _hp_seen or (_hp_flow, _hp_r.space_cop[_hp_i]) != _hp_seen[0]:
            _hp_mismatch[(_hp_name, _hp_i)] = (_hp_r.space_cop[_hp_i], _hp_seen[:1])
R.check(
    "each published space COP is the first COP the simulator prices that step at, under every COP source,"
    " a valve, two zones and a humidity forecast (#4167)",
    not _hp_mismatch and all(len(r.space_cop) == 96 for _m, r, _w in _hp_cases.values()),
    str(_hp_mismatch),
)
_hp_np = _hp_cases["nameplate law"][1].space_cop
R.check(
    "a humidity forecast moves the published space COP only through a learned defrost derate: with one it"
    " differs from the nameplate law, without one it equals it (#4201 verdict 56ec2387; null control)",
    _hp_cases["humidity forecast, learned defrost derate"][1].space_cop != _hp_np
    and _hp_cases["humidity forecast"][1].space_cop == _hp_np,
    str({k: _hp_cases[k][1].space_cop[:2] for k in ("nameplate law", "humidity forecast",
                                                     "humidity forecast, learned defrost derate")}),
)
R.check(
    "the COP source moves the published COP: map, learned scale and flow-priced valve each differ from the"
    " nameplate law (#4167 perturbation)",
    all(_hp_cases[k][1].space_cop != _hp_np for k in ("performance map", "learned scale 0.8", "valve, flow-priced COP")),
    str({k: v[1].space_cop[:2] for k, v in _hp_cases.items()}),
)

# Sub-steps: a small store behind a valve splits each step; the published
# figure is the first sub-step's, and the residual against the step mean is
# measured here, not asserted away.
_hp_sm, _hp_sr, _hp_sw = _hp_solve(mixing_valve_mode="manual", cop_flow_carnot=True, buffer_tank_volume=20.0)
from plants import nzone_substeps_of as _hp_ns
_hp_nsub = _hp_ns(_hp_sm.params, 0.25, False)
_hp_res = []
for _hp_i in _HP_STEPS:
    _hp_flow, _hp_seen = _hp_sim_cops(_hp_sm, _hp_sr, _hp_sw, _hp_i)
    _hp_cops = [c for _f, c in _hp_seen]
    _hp_res.append(((_hp_flow, _hp_sr.space_cop[_hp_i]) == _hp_seen[0], abs(_hp_cops[0] - sum(_hp_cops) / len(_hp_cops))))
print(f"  heat price sub-steps: n_sub={_hp_nsub}, max |first - mean| COP={max(r for _e, r in _hp_res):.4f}")
R.check(
    "with sub-steps the published COP is the first sub-step's (#4167)",
    _hp_nsub > 1 and all(e for e, _r in _hp_res),
    f"n_sub={_hp_nsub} {_hp_res}",
)

_hp_dm, _hp_dr, _hp_dw = _hp_solve(dhw_enabled=True)
_hp_prof = _HpDhwPlanner(_hp_dm, _DspCfg(horizon_hours=24, time_step_minutes=15), None, None)._dhw_cop_profile(
    np.asarray(_hp_dr.outdoor_temps), np.asarray(_hp_dr.dhw_temp_trajectory[:-1]), None)
R.check(
    "the published hot-water COP is the planner's own profile at the published tank trajectory (#4167)",
    len(_hp_dr.dhw_cop) == 96 and _hp_dr.dhw_cop == [float(c) for c in _hp_prof],
    f"{_hp_dr.dhw_cop[:3]} vs {list(_hp_prof[:3])}",
)
_hp_combi = _hp_solve(dhw_enabled=True, one_store=True, combi_potable_volume_l=2.0, mixing_valve_mode="manual", buffer_tank_volume=151.0, dhw_tank_volume=151.0)[1]
R.check(
    "no hot-water channel publishes no hot-water COP; a two-tank combi store publishes its own (#4167, R12-OWNER-COMBI-LAYERED)",
    _hp_np and _hp_cases["nameplate law"][1].dhw_cop == []
    and _hp.dhw_cops(None, np.zeros(4), None, None) == []
    and len(_hp_combi.dhw_cop) == 96 and len(_hp_combi.space_cop) == 96,
    f"{_hp_cases['nameplate law'][1].dhw_cop[:2]} combi={len(_hp_combi.dhw_cop)} {len(_hp_combi.space_cop)}",
)
R.check(
    "a throttled plan without a tank trajectory publishes no space COP, never a guessed flow (#4167)",
    _hp.space_cops(_hp_cases["valve, flow-priced COP"][0], np.zeros(3), [None] * 3, None) == []
    and len(_hp.space_cops(_hp_cases["nameplate law"][0], np.zeros(3), [None] * 3, None)) == 3,
    "",
)

_hp_dplan = _HpDhwPlanner(_hp_dm, _DspCfg(horizon_hours=24, time_step_minutes=15), None, None)
R.check(
    "a tank trajectory exactly one entry per step is enough for both channels' COPs (#4167)",
    len(_hp.space_cops(_hp_cases["valve, flow-priced COP"][0], np.zeros(4), [None] * 4, np.full(4, 40.0))) == 4
    and len(_hp.dhw_cops(_hp_dplan, np.zeros(4), None, np.full(4, 50.0))) == 4,
    "",
)

_hp_g = _hp.heat_prices([2.0, -0.5, 0.0, None, 1.0, 1.0, 1.0], [4.0, 2.0, 3.0, 3.0, float("nan"), 0.0], 8, False)
R.check(
    "heat price: price over COP to 3 decimals, sign kept; None on a missing price, a non-finite or"
    " non-positive COP, and past either list (#4167)",
    _hp_g == [0.5, -0.25, 0.0, None, None, None, None, None]
    and _hp.heat_prices([1.0, 1.0], [3.0, 0.5], 2, False) == [0.333, 2.0],
    str(_hp_g),
)
R.check(
    "while the pump reads cooling every heat price is None (#4167)",
    _hp.heat_prices([1.0, 2.0], [3.0, 3.0], 2, True) == [None, None],
    "",
)

# Views: the rows carry the finished price; the coordinator divides nothing else.
_hp_c = _hp_coord()
_hp_v = plan_views_of(_hp_c, _hp_dr)
_hp_rows = _hp_v["space_plan"]["forecast"], _hp_v["dhw_plan"]["forecast"]
R.check(
    "each space and hot-water forecast row carries price over that channel's planned COP (#4167)",
    [r["heat_price"] for r in _hp_rows[0]] == [round(p / c, 3) for p, c in zip(_hp_dr.prices, _hp_dr.space_cop)]
    and [r["heat_price"] for r in _hp_rows[1]] == [round(p / c, 3) for p, c in zip(_hp_dr.prices, _hp_dr.dhw_cop)],
    str([r["heat_price"] for r in _hp_rows[0][:3]]),
)
_hp_nodhw = plan_views_of(_hp_c, _hp_cases["nameplate law"][1])
_hp_short = plan_views_of(_hp_c, _hp_replace(_hp_dr, price_known=[False] * 10, pv_surplus=[1.0] * 10))
R.check(
    "past a short price_known or pv_surplus list a row reads known and no surplus, never an error (#4167 views fold)",
    [r["price_known"] for r in _hp_short["space_plan"]["forecast"]] == [False] * 10 + [True] * 86
    and [r["pv_surplus"] for r in _hp_short["space_plan"]["forecast"]] == [1.0] * 10 + [None] * 86
    and [r["price_known"] for r in _hp_short["dhw_plan"]["forecast"]] == [False] * 10 + [True] * 86,
    "",
)
R.check(
    "without a hot-water channel the hot-water rows' heat price is None and the space rows' is valued (#4167)",
    all(r["heat_price"] is None for r in _hp_nodhw["dhw_plan"]["forecast"])
    and all(r["heat_price"] is not None for r in _hp_nodhw["space_plan"]["forecast"]),
    "",
)
# Through the published payload, so the caller's cooling read is what is pinned.
_hp_c._optimization_result = _hp_dr
_hp_heat = with_rows(_hp_c._build_data_dict())
_hp_c._pump_signals = _hp_replace(_hp_c._pump_signals, mode=_hp_mode.capability("cooling"))
_hp_cool = with_rows(_hp_c._build_data_dict())
R.check(
    "while the pump's mode reads cooling, no published row carries a heat price; heating mode does (#4167)",
    _hp_mode.capability("cooling").cooling
    and all(r["heat_price"] is None for k in ("space_plan", "dhw_plan") for r in _hp_cool[k]["forecast"])
    and all(r["heat_price"] is not None for k in ("space_plan", "dhw_plan") for r in _hp_heat[k]["forecast"]),
    str([r["heat_price"] for r in _hp_cool["space_plan"]["forecast"][:3]]),
)

# Price source: steps priced from the learned prior are valued like any other;
# negative prices keep their sign.
_hp_known = [True] * 32 + [False] * 64
_hp_pm, _hp_pr, _hp_pw = _hp_solve(price_known=_hp_known)
_hp_pv = plan_views_of(_hp_coord(), _hp_pr)["space_plan"]["forecast"]
R.check(
    "a step priced from the learned prior carries a heat price, marked by its row's price_known (#4167)",
    all(r["heat_price"] is not None for r in _hp_pv) and [r["price_known"] for r in _hp_pv] == _hp_known,
    "",
)
_hp_sun = np.where(np.arange(96) % 96 >= 40, 3.0, 0.0) * (np.arange(96) < 64)
_hp_vm, _hp_vr, _hp_vw = _hp_solve(pv_surplus=_hp_sun)
_hp_vv = plan_views_of(_hp_coord(), _hp_vr)["space_plan"]["forecast"]
_hp_cov = [(r, p, c) for r, p, c in zip(_hp_vv, _hp_vr.prices, _hp_vr.space_cop) if (r["pv_surplus"] or 0) > 0]
R.check(
    "a step PV surplus covers carries the import price over its COP, not the export price (#4167)",
    len(_hp_cov) == 24 and all(r["heat_price"] == round(p / c, 3) for r, p, c in _hp_cov),
    str([(r["pv_surplus"], r["heat_price"]) for r, _p, _c in _hp_cov[:3]]),
)
_hp_nm, _hp_nr, _hp_nw = _hp_solve(profile="summer_negative")
_hp_nv = plan_views_of(_hp_coord(), _hp_nr)["space_plan"]["forecast"]
R.check(
    "a negative price gives a negative heat price (#4167)",
    any(p < 0 for p in _hp_nr.prices)
    and all((r["heat_price"] < 0) == (p < 0) for r, p in zip(_hp_nv, _hp_nr.prices) if p != 0),
    str([(p, r["heat_price"]) for r, p in zip(_hp_nv, _hp_nr.prices)][:4]),
)

# The view divides the unrounded plan price, not the row's 2-decimal one: a
# price 0.0049 off a cent moves the 3-decimal quotient on some step.
_hp_fine = _hp_replace(_hp_dr, prices=[p + 0.0049 for p in _hp_dr.prices])
_hp_fv = plan_views_of(_hp_coord(), _hp_fine)["space_plan"]["forecast"]
_hp_fine_rows = list(zip(_hp_fv, _hp_fine.prices, _hp_fine.space_cop))
R.check(
    "a row's heat price divides the plan's unrounded price, not the row's rounded one (#4201 price_rounded_view)",
    all(r["heat_price"] == round(p / c, 3) for r, p, c in _hp_fine_rows)
    and any(round(p / c, 3) != round(r["price"] / c, 3) for r, p, c in _hp_fine_rows),
    str([(r["price"], p, r["heat_price"]) for r, p, c in _hp_fine_rows[:3]]),
)

# --- D12 combination matrix of the heat price's COP inputs (#4201 verdict 56ec2387) ---
# Rule: the installs are every combination (2^k) of the
# dev/audit/config/supported_installs.json axes whose `present` config moves a
# ThermalParameters field. Each is crossed with every optional COP input the
# plan's laws read. Those inputs are the COP source (nameplate, a map declaring
# defrost, one declaring none, a learned scale, a weather-curve lift with a
# learned bias), the defrost derate (none, learned) and humidity (absent,
# configured ambient, forecast). The rest reach no COP, asserted below: axes,
# control levels and invariants moving no parameter; PV surplus, price source
# and sign, and cooling act on the price side, pinned by the checks above.
R.section("D12: the published COPs over every supported install crossed with each optional COP input (#4201)")

import dataclasses as _hpx_dc  # noqa: E402
import itertools as _hpx_it  # noqa: E402
from pathlib import Path as _HpxPath  # noqa: E402

from heatpump_optimizer import const as _hpx_const, mixing_valve as _hpx_mv  # noqa: E402

_hpx_reg = json.loads((_HpxPath(__file__).resolve().parents[1] / "dev/audit/config/supported_installs.json").read_text())


def _hpx_cfg(keys):
    return {getattr(_hpx_const, k): v for k, v in keys.items()}


_hpx_base = _HpTP.from_config({})
_hpx_reach = [a for a in _hpx_reg["axes"] if _HpTP.from_config(_hpx_cfg(a["present"])) != _hpx_base]
_hpx_inert = ([_hpx_cfg(a["present"]) for a in _hpx_reg["axes"] if a not in _hpx_reach]
              + [_hpx_cfg(a.get("absent_also", {})) for a in _hpx_reg["axes"]]
              + [_hpx_cfg(v) for v in _hpx_reg["control"]["levels"].values()]
              + [_hpx_cfg(v) for v in _hpx_reg["invariant"]])
R.check(
    "census precondition: every supported-install axis, control level and invariant either moves a"
    " ThermalParameters field and is crossed below, or moves none and so reaches no COP (#4201)",
    {a["id"] for a in _hpx_reach} >= {"dhw", "valve", "buffer", "two_zone"}
    # The emitter answers reach two fields only the emitters' evidence reads, which is 0 here: no COP.
    and all(_hpx_dc.replace(_HpTP.from_config(c), upper_floor_emitter=None, lower_floor_emitter=None) == _hpx_base for c in _hpx_inert),
    str([a["id"] for a in _hpx_reach]),
)

_hpx_out, _hpx_wind, _hpx_rain, _hpx_sun = _hp_weather("winter_cold", _HP_T0)
_hpx_n = len(_hpx_out)
_hpx_buf = np.linspace(35.0, 45.0, _hpx_n + 1)
_hpx_dhw_t = np.linspace(45.0, 55.0, _hpx_n + 1)
_hpx_der = _hp_learned_derate()
_hpx_map = _HpTP.from_config({"heat_pump_cop_map": _HP_MAP}).cop_map
_HPX_SRC = {
    "nameplate": ({}, {}),
    "map, defrost declared": ({"heat_pump_cop_map": _HP_MAP}, {}),
    "map, no defrost": ({"heat_pump_cop_map": _HP_MAP}, {"cop_map": _hpx_dc.replace(_hpx_map, includes_defrost=False)}),
    "learned scale 0.8": ({}, {"cop_scale": 0.8}),
    "curve lift, learned bias 15 K": ({_hpx_const.CONF_FLOW_CURVE_COP_ENABLED: True}, {"flow_curve_bias": 15.0}),
}
_HPX_HUM = {"absent": (None, None), "ambient": (92.0, None), "forecast": (None, np.full(_hpx_n, 92.0))}
_HPX_DER = {"none": None, "learned": _hpx_der}
_hpx_cells, _hpx_disagree = {}, []
for _hpx_bits in _hpx_it.product((0, 1), repeat=len(_hpx_reach)):
    _hpx_ic = {}
    for _b, _a in zip(_hpx_bits, _hpx_reach):
        if _b:
            _hpx_ic.update(_hpx_cfg(_a["present"]))
    for _hpx_s, (_hpx_sc, _hpx_sf) in _HPX_SRC.items():
        _hpx_p0 = _HpTP.from_config({**_hpx_ic, **_hpx_sc})
        for (_hpx_d, _hpx_dv), (_hpx_h, (_hpx_amb, _hpx_fc)) in _hpx_it.product(_HPX_DER.items(), _HPX_HUM.items()):
            _hpx_m = _HpTM(_hpx_dc.replace(_hpx_p0, defrost_derate=_hpx_dv, ambient_humidity=_hpx_amb, **_hpx_sf))
            _hpx_hs = [None if _hpx_fc is None else float(_hpx_fc[i]) for i in range(_hpx_n)]
            _hpx_sp = _hp.space_cops(_hpx_m, _hpx_out, _hpx_hs, _hpx_buf)
            _hpx_flow = _hpx_mv.is_throttling(_hpx_m.params.mixing_valve_mode)
            for _i in _HP_STEPS:
                _res = SimpleNamespace(buffer_temp_trajectory=list(_hpx_buf) if _hpx_flow else [],
                                       room_temp_trajectory=[21.0] * _hpx_n, slab_temp_trajectory=[22.0] * _hpx_n,
                                       power_schedule=[3.0] * _hpx_n)
                _f, _seen = _hp_sim_cops(_hpx_m, _res, (_hpx_out, _hpx_wind, _hpx_rain, _hpx_sun), _i, _hpx_fc)
                if not _seen or _seen[0] != (_f, _hpx_sp[_i]):
                    _hpx_disagree.append((_hpx_bits, _hpx_s, _hpx_d, _hpx_h, _i))
            _hpx_dh = _hp.dhw_cops(_HpDhwPlanner(_hpx_m, _DspCfg(horizon_hours=24, time_step_minutes=15), None, None),
                                   _hpx_out, _hpx_fc, _hpx_dhw_t) if _hpx_m.params.dhw_enabled else []
            _hpx_cells[(_hpx_bits, _hpx_s, _hpx_d, _hpx_h)] = (
                _hpx_sp, _hp.space_cops(_hpx_m, _hpx_out, _hpx_hs, _hpx_buf + 5.0), _hpx_dh)
_hpx_ax = {a["id"]: j for j, a in enumerate(_hpx_reach)}
print(f"  D12 heat-price matrix: {len(_hpx_reach)} install axes -> {2 ** len(_hpx_reach)} installs x"
      f" {len(_HPX_SRC)} COP sources x {len(_HPX_DER)} derates x {len(_HPX_HUM)} humidities = {len(_hpx_cells)} cells")
R.check(
    "in every cell each published space COP is the first COP the simulator prices that step at (#4201)",
    len(_hpx_cells) == 2 ** len(_hpx_reach) * len(_HPX_SRC) * len(_HPX_DER) * len(_HPX_HUM) and not _hpx_disagree,
    str(_hpx_disagree[:4]),
)


def _hpx_flip(kind, flips, expect):
    """Per cell, the cells ``flips(cell)`` names (one input flipped); the count whose space COP (``kind`` 0)
    or hot-water COP (``kind`` 2) moved, and the pairs where moving disagrees with ``expect(cell, other)``."""
    bad, moved = [], 0
    for key, cell in _hpx_cells.items():
        for other in flips(key):
            got = cell[kind] != _hpx_cells[other][kind]
            moved += got
            if got != expect(key, other):
                bad.append((key, other))
    return moved, bad


def _hpx_reads_derate(key):
    return key[2] == "learned" and key[1] != "map, defrost declared"


_hpx_rows = []
for _name, _kind, _flips, _expect in (
    ("humidity (ambient or forecast, against absent) moves the space COP iff a learned derate is read"
     " (not under a map declaring defrost)", 0,
     lambda k: [(k[0], k[1], k[2], h) for h in ("ambient", "forecast")] if k[3] == "absent" else [],
     lambda k, o: _hpx_reads_derate(k)),
    ("a learned derate moves the space COP iff humidity is present and the law reads it", 0,
     lambda k: [(k[0], k[1], "learned", k[3])] if k[2] == "none" else [],
     lambda k, o: o[3] != "absent" and o[1] != "map, defrost declared"),
    ("each COP source moves the space COP from the nameplate law; the curve lift only off a valve, whose tank"
     " is the flow", 0,
     lambda k: [(k[0], s, k[2], k[3]) for s in _HPX_SRC if s != "nameplate"] if k[1] == "nameplate" else [],
     lambda k, o: not (o[1].startswith("curve") and k[0][_hpx_ax["valve"]])),
    ("a throttling valve moves the space COP", 0,
     lambda k: [(tuple(1 if j == _hpx_ax["valve"] else b for j, b in enumerate(k[0])),) + k[1:]]
     if not k[0][_hpx_ax["valve"]] else [],
     lambda k, o: True),
    ("humidity moves the hot-water COP iff a learned derate is read", 2,
     lambda k: [(k[0], k[1], k[2], h) for h in ("ambient", "forecast")]
     if k[3] == "absent" and k[0][_hpx_ax["dhw"]] else [],
     lambda k, o: _hpx_reads_derate(k)),
    ("a map or scale moves the hot-water COP; the curve lift does not, the tank is its flow", 2,
     lambda k: [(k[0], s, k[2], k[3]) for s in _HPX_SRC if s != "nameplate"]
     if k[1] == "nameplate" and k[0][_hpx_ax["dhw"]] else [],
     lambda k, o: not o[1].startswith("curve")),
    ("null control: a buffer tank, wood, two zones or a hot-water tank never moves the space COP", 0,
     lambda k: [(tuple(1 if j == _hpx_ax[a] else b for j, b in enumerate(k[0])),) + k[1:]
                for a in ("buffer", "wood", "two_zone", "dhw") if a in _hpx_ax and not k[0][_hpx_ax[a]]],
     lambda k, o: False),
):
    _moved, _bad = _hpx_flip(_kind, _flips, _expect)
    _hpx_rows.append((_name, _moved, _bad))
    R.check(f"D12 row: {_name} (#4201)", not _bad, f"moved {_moved}; mismatches {_bad[:3]}")
_hpx_bt = [(k, c[0] != c[1]) for k, c in _hpx_cells.items()]
R.check(
    "D12 row: the planned tank temperature moves the space COP iff a throttling valve makes it the flow (#4201)",
    all(m == bool(k[0][_hpx_ax["valve"]]) for k, m in _hpx_bt),
    f"moved {sum(m for _k, m in _hpx_bt)} of {len(_hpx_bt)}",
)
R.check(
    "D12 row: a hot-water tank publishes a hot-water COP on every install with one, none without (#4201)",
    all((len(c[2]) == _hpx_n) == bool(k[0][_hpx_ax["dhw"]]) for k, c in _hpx_cells.items()),
    "",
)

R.section("R11-MUTPIN-silent-mode: silent_mode.caps's first guard returns before the step walk")

# caps's first guard is an early-out: on each of its boundaries the walk would
# find nothing below nameplate and return None anyway, so the None alone cannot
# see a moved bound (`>` for `>=`, `<` for `<=`). The guard owns that the step
# grid is never built, so spy on `utc_step_starts`; a negative horizon, which
# the walk would refuse (np.full), must be None as well.
from zoneinfo import ZoneInfo as _SmbZone  # noqa: E402

from heatpump_optimizer import silent_mode as _smb_sm  # noqa: E402
from heatpump_optimizer.dhw_schedule import parse_windows as _smb_parse  # noqa: E402

_smb_eve = datetime(2026, 1, 15, 20, 0, tzinfo=_SmbZone("Europe/Stockholm"))
_smb_grid_seen: list[int] = []
_smb_grid_real = _smb_sm.utc_step_starts


def _smb_grid_spy(*args, **kwargs):
    _smb_grid_seen.append(1)
    return _smb_grid_real(*args, **kwargs)


_smb_bound_cases = {
    "fraction exactly 1.0": (96, 1.0, 5.0),
    "nameplate exactly 0.0": (96, 0.7, 0.0),
    "horizon exactly 0 steps": (0, 0.7, 5.0),
    "horizon of -1 steps": (-1, 0.7, 5.0),
}
_smb_bound_out: dict[str, str] = {}
_smb_sm.utc_step_starts = _smb_grid_spy
try:
    for _smb_bk, (_smb_bn, _smb_bf, _smb_bp) in _smb_bound_cases.items():
        _smb_grid_seen.clear()
        try:
            _smb_br = repr(_smb_sm.caps(_smb_eve, _smb_bn, 0.25,
                                        _smb_parse("22:00-06:00"), _smb_bf, _smb_bp))
        except Exception as _smb_be:  # noqa: BLE001 -- the mutant's raise is the reading
            _smb_br = type(_smb_be).__name__
        _smb_bound_out[_smb_bk] = f"{_smb_br}, grids built {len(_smb_grid_seen)}"
finally:
    _smb_sm.utc_step_starts = _smb_grid_real
R.check(
    "on each bound of the first guard caps returns None before building the step grid",
    all(v == "None, grids built 0" for v in _smb_bound_out.values()),
    f"{_smb_bound_out}",
)

R.section("R11-D0-COMBI-DHW-BREACH-PRICE: the score candidates rank on prices the walk's hot-water shortfall")

from datetime import timezone as _bp_tz  # noqa: E402
from heatpump_optimizer import dhw_planner as _bp_dp  # noqa: E402
import logging as _bp_logging  # noqa: E402

# The price is the cost LP's slack: each step more than SHORTFALL_K under the requirement pays its gap, K,
# at 1000 x (max |price| + 1); a step exactly SHORTFALL_K short pays nothing. Index 0 is the initial tank.
_bp_p = np.array([0.1, -0.4, 0.3, 0.2, 0.1])
_bp_req = np.array([50.0, 50.0, 50.0, 50.0, 0.05])
R.check(
    "the hot-water breach price is the cost LP's slack price on each step's gap beyond SHORTFALL_K",
    _bp_dp.shortfall_price(_bp_p) == 1400.0
    and _bp_dp.hot_water_breach_cost(_bp_req, np.array([99.0, 50.0, 49.96, 49.0, 47.5, 0.0]), _bp_p) == 4900.0
    and _bp_dp.hot_water_breach_cost(_bp_req, np.array([0.0, 51.0, 50.0, 49.96, 50.0, 0.0]), _bp_p) == 0.0
    # A trajectory as long as the requirement has no initial entry to drop; a longer one is read on the overlap.
    and _bp_dp.hot_water_gaps([45.0, 40.0], [40.0, 45.0]).tolist() == [5.0, -5.0]
    and _bp_dp.hot_water_gaps([45.0, 40.0], [50.0, 44.0, 40.0, 30.0]).tolist() == [1.0, 0.0],
    f"{_bp_dp.shortfall_price(_bp_p)} "
    f"{_bp_dp.hot_water_breach_cost(_bp_req, np.array([99.0, 50.0, 49.96, 49.0, 47.5, 0.0]), _bp_p)}",
)

# Two builds may place one disinfection at two times. A plan pays for the cycle it misses and not for the way up to it, so
# plans are ranked on the same need wherever their builds put the cycle. The null is the same requirement without its mark.
_bp_due = np.array([45.0, 45.0, 55.0, 60.0]).view(_bp_dp.Requirement)
_bp_due.owed = np.array([45.0, 45.0, 45.0, 60.0])
_bp_late, _bp_never = np.array([45.0, 45.0, 45.0, 45.0, 60.0]), np.array([45.0, 45.0, 45.0, 45.0, 50.0])
_bp_owes = [_bp_dp.hot_water_breach_cost(need, tank, _bp_p) for need, tank in (
    (_bp_due, _bp_late), (_bp_due, _bp_never), (np.asarray(_bp_due), _bp_late))]
R.check("a plan pays for the disinfection cycle it misses, not for the way up to it", _bp_owes == [0.0, 14000.0, 14000.0], repr(_bp_owes))
_bp_cy = _DspOpt(_DspTM(_DspTP(dhw_enabled=True, max_electrical_power=6.0)), _DspCfg())
_bp_cy.optimize(inputs=solve_inputs(
    initial_state=_UnState(room_temperature=21.0, dhw_temperature=45.0, dhw_hours_since_legionella=330.0), prices=1.0 + 0.5 * np.sin(np.arange(96) / 8),
    outdoor_temps=np.zeros(96), wind_speeds=np.zeros(96), precipitation=np.zeros(96), solar_radiation=np.zeros(96), start_time=datetime(2026, 1, 15)))
_bp_way = np.flatnonzero(np.asarray(_bp_cy._dhw_requirement) > _bp_cy._dhw_requirement.owed + 1e-9)
R.check("a build marks the way up to its cycle: the steps just before it, and no other",
        _bp_way.size > 0 and _bp_way[-1] == int(np.argmax(_bp_cy._dhw_requirement.owed)) - 1 and bool(np.all(np.diff(_bp_way) == 1)), repr(_bp_way))

# The cost LP prices its own slack through the same function. With free slack (the price patched to 0) it
# buys no hot water for a tank 15 K under a requirement it can reach. At the LP's price it heats the tank.
from plants import _dhw_ctx as _bp_ctx  # noqa: E402

_bp_opt = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(dhw_enabled=True)), _dsp_om.OptimizationConfig())


def _bp_lp():
    plan = _bp_dp.DhwPlanner(_bp_opt.model, _bp_opt.config, _bp_opt._pv_surplus, _bp_opt._price_known)._plan_dhw_min_cost(
        _bp_ctx(prices=np.full(12, 1.0), outdoor=np.full(12, -5.0), n=12, dt=1.0, params=_bp_opt.model.params,
                c_dhw=0.2, p_dhw_max=3.0), 45.0, np.full(12, 60.0), np.zeros(12), np.full(12, 60.0))
    return None if plan is None else float(np.sum(plan))


_bp_lp1 = _bp_lp()
with _sa_mk.patch.object(_bp_dp, "shortfall_price", lambda prices: 0.0):
    _bp_lp0 = _bp_lp()
R.check(
    "the cost LP's slack is priced by shortfall_price: free slack buys no hot water, the LP's price heats the tank",
    _bp_lp1 is not None and _bp_lp1 > 0.0 and _bp_lp0 == 0.0,
    f"priced {_bp_lp1} free {_bp_lp0}",
)



def _bp_report(requirement, trajectory):
    """``dhw_floor_breach_c`` as ``_publish_breach_reports`` writes it for a blocked hot-water channel."""
    o = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters()),
                                  _dsp_om.OptimizationConfig(horizon_hours=6, time_step_minutes=60))
    o._dhw_requirement = np.array(requirement, dtype=float)
    res = SimpleNamespace(predictive_info={}, sensor_trajectory=lambda _two: [21.0, 21.0, 21.0],
                          dhw_temp_trajectory=trajectory)
    o._publish_breach_reports(res, None, True, True, 2, np.array([19.0, 19.0]), None, None)
    return res.predictive_info.get("dhw_floor_breach_c")


# The breach report reads the same gaps: its worst step under the requirement, and 0.0 where every step holds.
R.check(
    "dhw_floor_breach_c is the worst of hot_water_gaps, clipped at zero: 0.4 K under at worst, 0.0 when held",
    _bp_report([45.0, 40.0], [50.0, 44.6, 40.0]) == 0.4 and _bp_report([45.0, 40.0], [50.0, 46.0, 41.0]) == 0.0,
    f"{_bp_report([45.0, 40.0], [50.0, 44.6, 40.0])} {_bp_report([45.0, 40.0], [50.0, 46.0, 41.0])}",
)

# P09: hot_water_gaps owns the SHORTFALL_K dead band; dead_band=0.0 keeps raw gaps for _dhw_shortfall / combi callers.
_bp_db_req = np.array([50.0, 0.05, 50.0, 45.0])
_bp_db_tk = np.array([99.0, 49.96, 0.0, 49.94, 50.0])
_bp_db_band = _bp_dp.hot_water_gaps(_bp_db_req, _bp_db_tk)
_bp_db_raw = _bp_dp.hot_water_gaps(_bp_db_req, _bp_db_tk, dead_band=0.0)
R.check(
    "hot_water_gaps applies SHORTFALL_K by default, keeps negative gaps, and dead_band=0.0 preserves raw gaps",
    _bp_db_band[0] == 0.0 and _bp_db_band[1] == 0.0 and abs(_bp_db_band[2] - 0.06) < 1e-9 and _bp_db_band[3] == -5.0
    and abs(_bp_db_raw[0] - 0.04) < 1e-9 and _bp_db_raw[1] == 0.05
    and _bp_dp.hot_water_breach_cost([], [], np.array([])) == 0.0,
    repr((_bp_db_band.tolist(), _bp_db_raw.tolist())),
)

# Both writers of dhw_floor_breach_c (_publish_breach_reports and plan_breach.publish_causes) share SHORTFALL_K.
def _bp_cause_info(requirement, trajectory):
    gaps = _bp_dp.hot_water_gaps(requirement, trajectory)
    res = SimpleNamespace(predictive_info={}, power_schedule=[1.0] * len(requirement), dhw_power_schedule=[0.0] * len(requirement))
    _dsp_om.plan_breach.publish_causes(res, None, gaps, _dsp_om.plan_breach.Limits(np.ones(len(requirement)), None, None, 3.0, None))
    return res.predictive_info


R.check(
    "dhw_floor_breach_c uses the SHORTFALL_K dead band on both _publish_breach_reports and publish_causes",
    _bp_report([50.0, 0.05], [99.0, 49.96, 0.0]) == 0.0
    and _bp_report([50.0, 50.0], [99.0, 49.94, 50.0]) == 0.06
    and _bp_cause_info([50.0, 0.05], [99.0, 49.96, 0.0]) == {}
    and _bp_cause_info([50.0, 50.0], [99.0, 49.94, 50.0]) == {"dhw_floor_breach_c": 0.06, "dhw_floor_breach_causes": ["idle_fuse"]},
    repr((_bp_report([50.0, 0.05], [99.0, 49.96, 0.0]), _bp_cause_info([50.0, 0.05], [99.0, 49.96, 0.0]))),
)

# On a part-load derate solve, result.dhw_breach_cost books the published walk while _better_objective keeps dhw_alone (M09).
_bp_rk_lo = SimpleNamespace(objective_value=284.0, dhw_breach_cost=7024.3115, _ranked_dhw_breach_cost=0.0, status="optimal")
_bp_rk_hi = SimpleNamespace(objective_value=285.0, dhw_breach_cost=0.0, _ranked_dhw_breach_cost=0.0, status="optimal")
_bp_rk_null_lo = SimpleNamespace(objective_value=284.0, dhw_breach_cost=7024.3115, status="optimal")
R.check(
    "_better_objective reads _ranked_dhw_breach_cost when present (null: absent falls back to dhw_breach_cost)",
    _dsp_om._better_objective(_bp_rk_lo, _bp_rk_hi) is _bp_rk_lo
    and _dsp_om._better_objective(_bp_rk_null_lo, _bp_rk_hi) is _bp_rk_hi,
)


def _bp_derate_booked():
    cfg = dict(_cc_golden.SCENARIOS["extreme_prices"])
    cfg["param_overrides"] = {**(cfg.get("param_overrides") or {}), "cop_partload_derate": 0.3,
                              "buffer_tank_volume": 300.0, "mixing_valve_mode": "smart_write",
                              "valve_write_configured": True}
    cfg["opt_overrides"] = {**(cfg.get("opt_overrides") or {}), "price_weight": 2.0}
    seen_arms, seen_res, kept_opt = [], [], {}
    real_lo, real_bo, real_opt = _dsp_om._lowest_arm, _dsp_om._better_objective, _dsp_om.HeatPumpOptimizer.optimize

    def spy_lo(opt, through, branch):
        def keep_arm(arm):
            got = through(arm)
            seen_arms.append(got)
            return got
        return real_lo(opt, keep_arm, branch)

    def spy_bo(left, right):
        if isinstance(left, _dsp_om.OptimizationResult) and isinstance(right, _dsp_om.OptimizationResult):
            seen_res.append((left, right))
        return real_bo(left, right)

    def cap_opt(self, *a, **k):
        res = real_opt(self, *a, **k)
        kept_opt["opt"], kept_opt["res"] = self, res
        return res

    with _sa_mk.patch.object(_dsp_om, "_lowest_arm", spy_lo), \
            _sa_mk.patch.object(_dsp_om, "_better_objective", spy_bo), \
            _sa_mk.patch.object(_dsp_om.HeatPumpOptimizer, "optimize", cap_opt):
        try:
            _cc_golden.capture("extreme_prices", cfg)
        except SystemExit:
            pass
    o, res = kept_opt["opt"], kept_opt["res"]
    walk_cost = _bp_dp.hot_water_breach_cost(o._dhw_requirement, res.dhw_temp_trajectory, res.prices) * o.config.price_weight
    ranked = [(p._ranked_dhw_breach_cost, p.dhw_breach_cost) for pair in seen_res for p in pair]
    return res.dhw_breach_cost, walk_cost, seen_arms[1].dhw_breach_cost, ranked


_bp_db_booked, _bp_db_walk, _bp_db_ranked, _bp_db_pairs = _bp_derate_booked()
R.check(
    "part-load derate smart_write: result.dhw_breach_cost books the published walk while _lowest_arm and _better_objective keep dhw_alone",
    _bp_db_walk > 0.0 and _bp_db_ranked == 0.0 and _bp_db_booked == _bp_db_walk
    and len(_bp_db_pairs) >= 2 and all(r == 0.0 for r, _ in _bp_db_pairs) and any(b > 0.0 for _, b in _bp_db_pairs),
    repr((_bp_db_booked, _bp_db_walk, _bp_db_ranked, _bp_db_pairs)),
)


def _bp_solve(plant, priced=True):
    """``plant`` at 0 C, every descent arm forced: per ``_lowest_arm`` call the shipped arm's tank walk and
    its worst hot-water shortfall, K, and the published tank trajectory; ``priced=False`` zeroes the price."""
    _bp_fields = {f.name for f in _sa_dc.fields(_dsp_om.ThermalParameters)}
    if set(plant) <= _bp_fields:
        params = _dsp_om.ThermalParameters(
            min_electrical_power=0.53, max_electrical_power=3.0, dhw_enabled=True, dhw_tank_volume=200.0, **plant)
    else:
        params = _sa_dc.replace(
            _dsp_om.ThermalParameters.from_config({"dhw_enabled": True, "dhw_tank_volume": 200.0, **plant}),
            min_electrical_power=0.53, max_electrical_power=3.0, dhw_windows=[], cop_flow_carnot=False)
    opt = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(params),
        _dsp_om.OptimizationConfig(clamp_planned_levels=True))
    n, real_lo, real_owd, calls = opt.config.n_steps, _dsp_om._lowest_arm, opt._optimize_with_dhw, []
    prices, cost_of = 0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n), _dsp_om.hot_water_breach_cost

    def served(*a):
        got = real_lo(*a)
        req = np.asarray(got.kept[1], dtype=float)
        calls.append((np.asarray(got.walk[4], dtype=float), cost_of(req, got.walk[4], prices)))
        return got
    opt._optimize_with_dhw = lambda h, planner: real_owd(_sa_dc.replace(h, branch_descents=True), planner)
    state = _dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0)
    inputs = solve_inputs(initial_state=state, prices=prices,
                          outdoor_temps=np.full(n, 0.0), start_time=datetime(2026, 1, 10, tzinfo=_bp_tz.utc))
    with _sa_mk.patch.object(_dsp_om, "_lowest_arm", served), \
            _sa_mk.patch.object(_dsp_om, "hot_water_breach_cost", _dsp_om.hot_water_breach_cost if priced
                                else (lambda *a: 0.0)):
        res = opt.optimize(inputs=inputs)
    tank = np.asarray(res.dhw_temp_trajectory, dtype=float)
    return calls, [short for walk, short in calls if np.array_equal(walk, tank)], res


# R12 two-tank layered combi decouples space valve holds from upper hot water: one pass holds hot water, priced == unpriced.
_bp_combi = {"combi_store": "layered", "combi_dhw_effectiveness": 0.85, "combi_potable_volume_l": 40.0,
             "buffer_tank_volume": 504.0, "mixing_valve_mode": "smart_write"}
_bp_c1, _bp_s1, _bp_cr1 = _bp_solve(_bp_combi)
_bp_c0, _bp_s0, _bp_cr0 = _bp_solve(_bp_combi, priced=False)
R.check(
    "combi store at 0 C: R12 two-tank single pass holds hot water and stays byte-identical priced and unpriced",
    len(_bp_c1) == 1 and all(s <= 0.05 for _, s in _bp_c1)
    and bool(_bp_s1) and bool(_bp_s0)
    and np.asarray(_bp_cr1.power_schedule).tobytes() == np.asarray(_bp_cr0.power_schedule).tobytes()
    and np.asarray(_bp_cr1.dhw_power_schedule).tobytes() == np.asarray(_bp_cr0.dhw_power_schedule).tobytes()
    and _bp_cr1.objective_value == _bp_cr0.objective_value,
    f"calls {[round(s, 3) for _, s in _bp_c1]} published {_bp_s1} unpriced {_bp_s0}",
)

# The D12 rows where no candidate's walk falls more than SHORTFALL_K under its requirement. There the
# price adds 0.0, and the plan is byte-identical priced and unpriced. The rows: a separate store with and
# without a buffer behind a valve, and a combi flag with no store to carry it. Each row asserts its own
# precondition, that every candidate holds.
_bp_held = []
for _bp_name, _bp_plant in (
    ("separate store, no buffer", {}),
    ("separate store, 750 l buffer behind a valve", {"buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}),
    ("combi enabled, no buffer", {**_bp_combi, "buffer_tank_volume": 0.0}),
    ("separate store, 750 l buffer, smart-write valve", {"buffer_tank_volume": 750.0, "mixing_valve_mode": "smart_write", "valve_write_configured": True}),
):
    _bp_rc1, _, _bp_r1 = _bp_solve(_bp_plant)
    _bp_rc0, _, _bp_r0 = _bp_solve(_bp_plant, priced=False)
    _bp_held.append(_bp_r1.dhw_breach_cost)
    R.check(
        f"no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced ({_bp_name})",
        bool(_bp_rc1) and all(s <= 0.05 for _, s in _bp_rc1)
        and np.asarray(_bp_r1.power_schedule).tobytes() == np.asarray(_bp_r0.power_schedule).tobytes()
        and np.asarray(_bp_r1.dhw_power_schedule).tobytes() == np.asarray(_bp_r0.dhw_power_schedule).tobytes()
        and _bp_r1.objective_value == _bp_r0.objective_value,
        f"shorts {[round(s, 3) for _, s in _bp_rc1]}",
    )

# The solve's clock is the module's one time import, ``_time_mod``. A fake clock reads 0 s at the start
# and 1 s after: both paths publish and log 1000.0 ms. A hot-water solve's first yield is the 0.002 s at
# the seam between its LP and gradient stages; a space-only solve has no such yield. The 0.002 s is a
# design choice, timing only.
class _BpClock:
    def __init__(self):
        self.reads, self.slept = 0, []

    def monotonic(self):
        self.reads += 1
        return 0.0 if self.reads == 1 else 1.0

    def sleep(self, seconds):
        self.slept.append(seconds)


class _BpLog(_bp_logging.Handler):
    def __init__(self):
        super().__init__()
        self.ms = []

    def emit(self, record):
        if "completed in" in record.msg:
            self.ms.append(record.args[0])


_bp_clocked = []
for _bp_hot in (False, True):
    _bp_o = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(dhw_enabled=_bp_hot)),
                                      _dsp_om.OptimizationConfig())
    _bp_n, _bp_c, _bp_h = _bp_o.config.n_steps, _BpClock(), _BpLog()
    _dsp_om._LOGGER.addHandler(_bp_h)
    _bp_level, _ = _dsp_om._LOGGER.level, _dsp_om._LOGGER.setLevel(_bp_logging.INFO)
    try:
        with _sa_mk.patch.object(_dsp_om, "_time_mod", _bp_c):
            _bp_r = _bp_o.optimize(inputs=solve_inputs(
                initial_state=_dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0),
                prices=0.2 + 0.1 * np.sin(np.arange(_bp_n) * 4 * np.pi / _bp_n), outdoor_temps=np.full(_bp_n, 0.0),
                start_time=datetime(2026, 1, 10, tzinfo=_bp_tz.utc)))
    finally:
        _dsp_om._LOGGER.removeHandler(_bp_h)
        _dsp_om._LOGGER.setLevel(_bp_level)
    _bp_clocked.append((_bp_r.solve_time_ms, _bp_h.ms, _bp_c.slept[:1]))
    _bp_held += [] if _bp_hot else [_bp_r.dhw_breach_cost]
R.check(
    "the solve times itself on the module's clock: 1000.0 ms published and logged on both paths; a hot-water "
    "solve yields 0.002 s first, at its LP-to-gradient seam, and a space-only solve does not",
    _bp_clocked == [(1000.0, [1000.0], [0]), (1000.0, [1000.0], [0.002])],
    f"{_bp_clocked}",
)

# Each side's breach cost counts in the ranking: an incumbent that breaches yields to a dearer plan that
# holds, and a cheaper challenger that breaches does not displace one that holds.
_bp_plan = lambda objective, breach: SimpleNamespace(objective_value=objective, dhw_breach_cost=breach, status="optimal")  # noqa: E731
_bp_short, _bp_holds, _bp_cheap = _bp_plan(1.0, 5.0), _bp_plan(2.0, 0.0), _bp_plan(0.5, 5.0)
R.check(
    "_better_objective ranks objective plus breach cost on both sides: a breaching incumbent yields to a "
    "dearer plan that holds, and a cheaper breaching challenger keeps the incumbent that holds",
    _dsp_om._better_objective(_bp_short, _bp_holds) is _bp_holds
    and _dsp_om._better_objective(_bp_holds, _bp_cheap) is _bp_holds,
)


def _bp_hold():
    """#4183 two-peak -10 C house with a hot-water tank of its own: the fixed and held valve's ``(objective, DHW miss)``, and whether the hold shipped."""
    opt = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(
        two_zone_enabled=True, buffer_tank_volume=750.0, mixing_valve_mode="smart_write", valve_write_configured=True, buffer_max_temp=70.0,
        cop_flow_carnot=True, max_electrical_power=6.0, dhw_enabled=True, dhw_tank_volume=200.0)),
        _dsp_om.OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=17.0, max_temp=23.0))
    hours, sides, real = np.arange(96) / 4, [], _dsp_om._better_objective

    def ranked(left, right):
        if isinstance(right, _dsp_om.OptimizationResult):
            sides.extend((r.objective_value, r.dhw_breach_cost) for r in (left, right))
        return real(left, right)
    prices = np.select([hours < 5, (hours >= 7) & (hours < 10), (hours >= 16) & (hours < 20)], [0.9, 4.8, 7.4], 1.8)
    state = _dsp_om.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                                 buffer_tank_temperature=35.0, dhw_temperature=45.0, outdoor_temperature=-10.0)
    with _sa_mk.patch.object(_dsp_om, "_better_objective", ranked):
        plan = opt.optimize(inputs=solve_inputs(initial_state=state, prices=prices, outdoor_temps=np.full(96, -10.0), start_time=datetime(2026, 1, 15)))
    return sides, bool(plan.valve_target_schedule)


_bp_own = _bp_hold()
R.check(
    "and the buffer of a house with a hot-water tank of its own, for the same hot water",
    _bp_own[1] and len(_bp_own[0]) == 2 and _bp_own[0][1][0] < _bp_own[0][0][0] and abs(_bp_own[0][1][1] - _bp_own[0][0][1]) < 1e-6, repr(_bp_own))

# Result publishes the walk's priced shortfall: positive on a cold under-powered tank, 0.0 where every row holds.
_bp_short_o = _dsp_om.HeatPumpOptimizer(
    _dsp_om.ThermalModel(_dsp_om.ThermalParameters(
        min_electrical_power=0.4, max_electrical_power=0.55, dhw_enabled=True, dhw_tank_volume=200.0)),
    _dsp_om.OptimizationConfig(clamp_planned_levels=True))
_bp_short_n = _bp_short_o.config.n_steps
_bp_short_r = _bp_short_o.optimize(inputs=solve_inputs(
    initial_state=_dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0, dhw_temperature=30.0),
    prices=0.2 + 0.1 * np.sin(np.arange(_bp_short_n) * 4 * np.pi / _bp_short_n),
    outdoor_temps=np.full(_bp_short_n, 0.0), start_time=datetime(2026, 1, 10, tzinfo=_bp_tz.utc)))
R.check(
    "the result carries its walk's priced hot-water shortfall: positive on a breaching hot-water plan, 0.0 where "
    "every step holds and off a hot-water solve",
    _bp_short_r.dhw_breach_cost > 0.0 and _bp_cr1.dhw_breach_cost == 0.0 and _bp_held == [0.0, 0.0, 0.0, 0.0, 0.0],
    f"breaching {_bp_short_r.dhw_breach_cost} combi {_bp_cr1.dhw_breach_cost} held {_bp_held}",
)


def _bp_rank(plant, out_c, clamp, priced=True, fixed_gap_k=0.0):
    """``plant`` at ``out_c``, two lists. Per ``_co_optimize`` call: whether it scored its re-planned hot-water
    candidate, whether it adopted it (the returned plan is not the incumbent's), and, on a refusal, whether the
    requirement it entered with stands (``None`` once adopted). Per valve hold ranking: each side's objective
    and ``dhw_breach_cost``, and the side taken. ``priced=False`` zeroes the price. ``fixed_gap_k`` adds the
    price of one step that many K beyond SHORTFALL_K to every walk priced before the hold candidate is
    derived: the fixed target's, whose arms all carry it alike."""
    opt = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(**{
        "min_electrical_power": 0.53, "max_electrical_power": 3.0, "dhw_enabled": True, "dhw_tank_volume": 200.0,
        **plant})), _dsp_om.OptimizationConfig(clamp_planned_levels=clamp))
    real_co, real_derive, real_better, seen = opt._co_optimize, opt._derive_hold_schedule, _dsp_om._better_objective, {}
    coopt, holds = [], []

    def co(h, **kw):
        if kw["solve_space"].keywords.get("arm") == _dsp_om._OFF:  # the all-off arm, run first (#4183), is not ranked here
            return real_co(h, **kw)
        scored, entry = [], opt._dhw_requirement
        got = real_co(h, **{**kw, "solve_space": lambda *a, **k: scored.append(1) or kw["solve_space"](*a, **k)})
        adopted = got[1] is not kw["dhw_power"]
        coopt.append((bool(scored), adopted, None if adopted else opt._dhw_requirement is entry))
        return got

    def derive(*a, **k):
        got = real_derive(*a, **k)
        seen["proposed"] = got is not None
        return got

    def better(left, right):
        got = real_better(left, right)
        if seen.get("proposed") and not holds and isinstance(right, _dsp_om.OptimizationResult):
            holds.append((left.objective_value, left.dhw_breach_cost, right.objective_value, right.dhw_breach_cost,
                          "hold" if got is right else "fixed"))
        return got
    def cost(requirement, tank, prices):
        planted = 0.0 if seen.get("proposed") is not None else fixed_gap_k * _bp_dp.shortfall_price(prices)
        return real_cost(requirement, tank, prices) + planted
    real_cost = _dsp_om.hot_water_breach_cost
    opt._co_optimize, opt._derive_hold_schedule = co, derive
    n = opt.config.n_steps
    with _sa_mk.patch.object(_dsp_om, "_better_objective", better), \
            _sa_mk.patch.object(_dsp_om, "hot_water_breach_cost", cost if priced else (lambda *a: 0.0)):
        opt.optimize(inputs=solve_inputs(
            initial_state=_dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out_c),
            prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n), outdoor_temps=np.full(n, out_c),
            start_time=datetime(2026, 1, 10, tzinfo=_bp_tz.utc)))
    return coopt, holds


# _co_optimize's re-planned hot-water plan on a separate store is a second hot-water plan, ranked with its
# walk's priced shortfall (_hot_water_score). A weak 1.5 kW pump at 0 C, levels free: the candidate scores
# lower on electricity but its walk falls under the requirement where the incumbent's holds, and it is
# refused. A 120 l tank at -10 C, levels clamped: the candidate scores higher but holds where the incumbent
# falls short, and it is adopted. Null: the price zeroed reverses both. Each row asserts it scored a candidate;
# a refusal leaves the requirement the call entered with.
_bp_weak = {"max_electrical_power": 1.5, "min_electrical_power": 0.4}
_bp_co = [(_bp_rank(plant, out_c, clamp)[0][:1], _bp_rank(plant, out_c, clamp, priced=False)[0][:1])
          for plant, out_c, clamp in ((_bp_weak, 0.0, False), ({"dhw_tank_volume": 120.0}, -10.0, True))]
R.check(
    "_co_optimize ranks its re-planned hot-water candidate with each walk's priced shortfall: a cheaper plan that "
    "breaches is refused, a dearer one that holds is adopted, a refusal keeps the entry requirement (null: unpriced, "
    "both reverse)",
    _bp_co == [([(True, False, True)], [(True, True, None)]), ([(True, True, None)], [(True, False, True)])],
    f"{_bp_co}",
)

# _hot_water_better walks each side's realized plan and weighs its breach at price_weight. A clamped install's
# 0.2 kW of hot water, under the 0.53 kW floor, walks as its projection. A candidate scoring 1.5 lower whose
# breach is 1 more is refused at price_weight 2.0. Null: at 1.0 it is adopted.
def _bp_better(weight):
    o = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(min_electrical_power=0.53)),
                                  _dsp_om.OptimizationConfig(clamp_planned_levels=True, price_weight=weight))
    walked, space, dhw = [], np.array([1.0, 1.0, 0.0, 0.0]), np.array([0.2, 2.0, 0.0, 0.0])
    h = SimpleNamespace(initial_state=None, step_hours=None, dt=1.0, valve_targets=None, prices=None)
    with _sa_mk.patch.object(_dsp_om.WeatherSeries, "from_horizon", lambda h: None), \
            _sa_mk.patch.object(_DspTM, "simulate_trajectory_with_dhw",
                                lambda self, **k: walked.append(k["dhw_power_schedule"]) or (None,) * 8), \
            _sa_mk.patch.object(_dsp_om, "hot_water_breach_cost", lambda requirement, tank, prices: requirement):
        verdict = _dsp_om._hot_water_better(o, h, None, (0.0, space, dhw, 0.0), (-1.5, space, dhw, 1.0))
    real = _dsp_om._realize_joint(True, space, dhw, 0.53, o.model.params.max_electrical_power)[1]
    return verdict, len(walked) == 2 and not np.array_equal(real, dhw) and all(np.array_equal(w, real) for w in walked)


_bp_w2, _bp_w1 = _bp_better(2.0), _bp_better(1.0)
R.check(
    "_hot_water_better walks the realized plan and weighs the breach at price_weight: refused at 2.0, adopted at "
    "1.0 (null)",
    _bp_w2 == (False, True) and _bp_w1 == (True, True),
    f"weight 2.0 {_bp_w2} weight 1.0 {_bp_w1}",
)

# _avoid_priced_switches (the switch pass) ranks its candidate with the same sum. The horizon and planner are
# the ones optimize hands the pass on a priced install (hot water to heating stops the compressor); the
# incumbent heats right after the afternoon charge, so the pass bans that charge and re-plans it. With the
# planner's shortfall reading zero, a candidate scoring 1.0 lower whose walk falls further under its
# requirement than the incumbent's is refused. Null: the price zeroed, it is adopted. The fixture asserts the
# switch it prices, the charge it bans and that the walks differ.
def _bp_switch_fixture():
    params = _DspTP(min_electrical_power=1.5, max_electrical_power=5.5, dhw_enabled=True, buffer_tank_volume=750.0)
    opt = _DspOpt(_DspTM(params), _DspCfg(clamp_planned_levels=False, cycling_cost=0.3))
    opt.config.duty_switch_stop_probability, opt.config.duty_switch_off_seconds = (1.0, 0.0), (501.0, 0.0)
    real, seen, n = _dsp_om._avoid_priced_switches, [], opt.config.n_steps
    with _sa_mk.patch.object(_dsp_om, "_avoid_priced_switches", lambda *a: seen.append(a[1:3] + a[5:6]) or real(*a)):
        opt.optimize(inputs=solve_inputs(
            initial_state=_dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0),
            prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n), outdoor_temps=np.full(n, 0.0),
            start_time=datetime(2026, 1, 10, tzinfo=_bp_tz.utc)))
    h, planner, p_max = seen[0]
    plan, requirement = _dsp_om._dhw_build(planner, h, p_max, wood_temps=planner._dhw_coil_wood_forecast(h))
    space, dhw = np.zeros(n), np.asarray(plan.schedule, float)
    space[68:70] = 3.0
    return opt, h, planner, p_max, (space, dhw, "optimal"), requirement


_bp_sw_opt, _bp_sw_h, _bp_sw_planner, _bp_sw_pmax, _bp_sw_incumbent, _bp_sw_req = _bp_switch_fixture()
_bp_sw_avail = np.ones(_bp_sw_opt.config.n_steps)
_bp_sw_stops, _bp_sw_floor = _dsp_om._priced_stops(_bp_sw_opt), _dsp_om._duty_floor(_bp_sw_opt)
_bp_sw_shipped = _dsp_om._realize_joint(False, *_bp_sw_incumbent[:2], 1.5, _bp_sw_pmax)
_bp_sw_ban = _ds_legs.switch_ban(_bp_sw_shipped[0], _bp_sw_stops, _bp_sw_floor, _dsp_om._leg_rule(_bp_sw_opt))


def _bp_switch_run(cost):
    """One switch pass at a candidate scoring 1.0 lower; what it returned, left behind, and each walk's cost."""
    _bp_sw_opt._dhw_requirement, _bp_sw_opt._space_avail, walks = _bp_sw_req, _bp_sw_avail, []
    planner = SimpleNamespace(_build_dhw_requirements=_bp_sw_planner._build_dhw_requirements,
                              _dhw_coil_wood_forecast=_bp_sw_planner._dhw_coil_wood_forecast,
                              _dhw_shortfall=lambda *a: (None, np.zeros(_bp_sw_opt.config.n_steps), None))
    with _sa_mk.patch.object(_dsp_om, "hot_water_breach_cost", lambda *a: walks.append(cost(*a)) or walks[-1]):
        out = _dsp_om._avoid_priced_switches(
            _bp_sw_opt, _bp_sw_h, planner, lambda dhw, warm: (np.asarray(warm, float) * 0.5, "candidate", -1.0),
            lambda *a: 0.0, _bp_sw_pmax, _bp_sw_incumbent)
    return out, _bp_sw_opt._dhw_requirement, _bp_sw_opt._space_avail, walks


_bp_sw_priced, _bp_sw_free = _bp_switch_run(_dsp_om.hot_water_breach_cost), _bp_switch_run(lambda *a: 0.0)
_bp_sw_walks = _bp_sw_priced[3]
R.check(
    "a candidate scoring lower whose tank walk breaches further than the incumbent's is refused on its priced "
    "shortfall, the incumbent's requirement and availability put back (null: unpriced, it is adopted)",
    _ds_legs.switch_weight(*_bp_sw_shipped, _bp_sw_stops, _bp_sw_pmax, _bp_sw_floor, _dsp_om._leg_rule(_bp_sw_opt)) > 0
    and _bp_sw_incumbent[1][67] > 0 and _bp_sw_ban[67]
    and len(_bp_sw_walks) == 2 and _bp_sw_walks[0] > _bp_sw_walks[1] + 1.0
    and _bp_sw_priced[0] is _bp_sw_incumbent and _bp_sw_priced[1] is _bp_sw_req
    and _bp_sw_priced[2] is _bp_sw_avail and _bp_sw_free[0] is not _bp_sw_incumbent,
    f"walk costs {_bp_sw_walks}, free adopted {_bp_sw_free[0] is not _bp_sw_incumbent}",
)

# D12, the mixing-valve axis on a separate store: a smart-write valve over a 750 l buffer, which is a store,
# draws optimize's valve hold candidate. A separate store's own walk sits on SHORTFALL_K's edge. At -10 C the
# fixed target breached 0.11 K beyond it under Haswell and held under SkylakeX. So at -5 C, where both walks
# hold, the fixed target's walk is charged one step 1 K beyond it. Priced, the dearer hold candidate that holds
# ships; null: unpriced, the fixed target does.
_bp_sw = {"buffer_tank_volume": 750.0, "mixing_valve_mode": "smart_write", "valve_write_configured": True}
_bp_h1 = _bp_rank(_bp_sw, -5.0, True, fixed_gap_k=1.0)[1]
_bp_h0 = _bp_rank(_bp_sw, -5.0, True, priced=False, fixed_gap_k=1.0)[1]
R.check(
    "separate store under a smart-write valve: the hold candidate ranks with each side's breach cost, the dearer "
    "hold that holds ships over the fixed target that breaches (null: unpriced, the fixed target ships)",
    len(_bp_h1) == 1 and _bp_h1[0][1] > 0.0 == _bp_h1[0][3] and _bp_h1[0][2] > _bp_h1[0][0]
    and _bp_h1[0][4] == "hold" and len(_bp_h0) == 1 and _bp_h0[0][4] == "fixed",
    f"priced {_bp_h1} unpriced {_bp_h0}",
)


# ===========================================================================
R.section("The all-off arm prices its hot water at its own walk (R11-NIGHTLY-COLD-RANK P2, #4183)")
# design/r11-nightly-cold-rank 5c457b70: on a coil the all-off arm (D0-s3-02) ships only its own
# self-priced loop build, priced at W(S, D) (_walk_inputs), or is withdrawn. Each row is the P1
# fixture under the spies above; "forced" ranks the all-off arm in (_better_objective returns its
# right argument, the all-off arm ranked last), the reviewer's forced predicate on #4183.
from plants import (  # noqa: E402
    _wf_mod,
    _wf_tm,
    _wf_mk,
    _WF_START,
    _WF_SC,
    _WfPlanner,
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
from heatpump_optimizer.runs import Approach as _CrApproach  # noqa: E402
_cr_ext = np.zeros(len(_wf_mk(**_WF_SC["wood_coil"])["prices"]))
_cr_ext[:96] = 8.0 * (1.0 - np.arange(min(96, _cr_ext.size)) / 96.0)  # P1's fade-8 kW heat, as tests/features_model.py
_cr_real_avoid, _cr_real_loop = _wf_mod._avoid_priced_switches, _wf_mod._published_walk
_cr_rec: dict = {}


def _cr_avoid_spy(*a, **k):
    _cr_rec["avoid_arms"].append(sys._getframe(1).f_locals.get("arm"))
    return _cr_real_avoid(*a, **k)


def _cr_loop_spy(*a):
    out = _cr_real_loop(*a)
    if a[7] == "off" and a[8] is not None:  # the all-off arm on a coil: its self-pricing loop's result
        _cr_rec["loops"].append(out)
    return out


def _cr_fc_spy(self, h, *a, **k):
    _cr_rec.setdefault("hp", (self, h))
    return _cr_real_fc(self, h, *a, **k)


_cr_real_fc = _WfPlanner._dhw_coil_wood_forecast


def _cr_scope_spy(*a, **k):
    caller = sys._getframe(1)
    if caller.f_code.co_name == "_solve_space" and caller.f_locals.get("arm") == "off":
        _cr_rec["off_scopes"].append((a[2] is caller.f_locals["init_base"], caller.f_locals["warm_start"] is not None))
    return _cr_real_scope(*a, **k)


_cr_real_scope = _wf_mod._space_scope


def _cr_better_spy(left, right):
    _cr_rec["ranked"].append((left, right))
    return right if _cr_rec["force"] else _wf_real_better(left, right)


_wf_real_better = _wf_mod._better_objective


import dataclasses  # noqa: E402


def _cr_solve(force=True, opt=None, params=None, state=None, config=None, extra=(), pins=None, approach=None,
              blocked=False):
    """One wood_coil solve with the P1 fade-8 kW heat, every record spied; the row's verdict and records."""
    sc = dict(_WF_SC["wood_coil"])
    sc["config_overrides"] = {**sc["config_overrides"], **(config or {})}
    sc["state_overrides"] = {**sc["state_overrides"], **(state or {})}
    b = _wf_mk(**sc, opt_overrides=opt, param_overrides=params)
    for rows in (_wf_applied, _wf_pd, _wf_builds, _wf_joints, _wf_walks, _wf_shipped):
        rows.clear()
    _cr_rec.clear()
    _cr_rec.update(avoid_arms=[], loops=[], ranked=[], joint_space=[], off_scopes=[], force=force)
    patches = [
        (_wf_tm.ThermalModel, "simulate_trajectory_with_dhw", _wf_sim_spy), (_wf_tm, "dhw_coil_draw_reduction", _wf_red_spy),
        (_WfPlanner, "_dhw_planner_draws", _wf_pd_spy), (_WfPlanner, "_build_dhw_requirements", _wf_build_spy),
        (_wf_mod, "_realize_joint", _wf_joint_spy), (_wf_mod, "_lowest_arm", _wf_lowest_spy),
        (_wf_mod, "_avoid_priced_switches", _cr_avoid_spy), (_wf_mod, "_published_walk", _cr_loop_spy),
        (_wf_mod, "_better_objective", _cr_better_spy), (_WfPlanner, "_dhw_coil_wood_forecast", _cr_fc_spy),
        (_wf_mod, "_space_scope", _cr_scope_spy), *extra,
    ]
    saved = [(o, n, getattr(o, n)) for o, n, _ in patches]
    try:
        for o, n, v in patches:
            setattr(o, n, v)
        res = b["optimizer"].optimize(inputs=dataclasses.replace(solve_inputs(
            initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
            precipitation=b["rain"], solar_radiation=b["solar"], start_time=_WF_START, external_heat_kw=_cr_ext,
            space_pins=pins, space_blocked=blocked), approach=approach))
    finally:
        for o, n, v in saved:
            setattr(o, n, v)
    shipped = _wf_shipped[-1]
    p, walk, _, _, why = _wf_pair(_wf_builds, _wf_joints, _wf_walks, shipped)
    ok = _wf_verdict(_wf_builds, _wf_joints, _wf_walks, shipped, len(np.asarray(res.dhw_power_schedule)))
    return SimpleNamespace(res=res, shipped=shipped, p=p, walk=walk, ok=ok, why=why, builds=list(_wf_builds),
                           joints=list(_wf_joints), store=b["optimizer"].model.params.buffer_is_store, **_cr_rec)


def _cr_site(row):
    return None if row.p is None else row.p.site


def _cr_loop_builds(row):
    return sum(x.site == "_published_walk" for x in row.builds)


# T1: forced, the all-off arm ships its loop's last build, both P1 caps hold, and the published DHW floor
# is that build's requirement (outer-plan-fields). Red at 45822d096a: 0.0622 K / 5.8e-4 kW, P = the entry build.
_cr1 = _cr_solve()
R.check("T1: a forced all-off arm on a coil ships its self-priced build within both P1 caps",
        _cr1.ok[:2] == (True, True) and _cr_site(_cr1) == "_published_walk"
        and _cr1.shipped.kept[1] is _cr1.p.requirement and len(_cr1.loops) == 1 and _cr1.loops[0] is not None
        and _cr1.store,
        f"{_cr1.ok[2]}; loops {len(_cr1.loops)}; buffer a store {_cr1.store}")
_cr_ib = {"w": [], "a": [], "base": []}
_cr_pgw, _cr_aw, _cr_ss = (_wf_mod._price_guess_weights, _wf_mod.HeatPumpOptimizer._anticipatory_weights,
                           _wf_mod.HeatPumpOptimizer._solve_space)


def _cr_ib_spy(store, real):
    def spy(*args, **kwargs):
        out = real(*args, **kwargs)
        _cr_ib[store].append(np.array(out, dtype=float))
        return out
    return spy


def _cr_ss_spy(self, dhw_plan, warm_start, h, p_max, init_base, *args, **kwargs):
    shape = _cr_ib["w"][-1] * _cr_ib["a"][-1] if _cr_ib["w"] and _cr_ib["a"] else None
    _cr_ib["base"].append((np.array(init_base, dtype=float), p_max, self.model.params.min_electrical_power, shape))
    return _cr_ss(self, dhw_plan, warm_start, h, p_max, init_base, *args, **kwargs)


# The all-off arm stands undescended at its initial guess, so the guess band is behaviour, not a solver hint.
# Every space solve starts inside [0.5 p_min, 0.8 p_max]. At a 2 kW floor the unbanded shape falls under it on
# this fixture, so the band is exercised rather than met by the inputs alone.
_cr_solve(params={"min_electrical_power": 2.0},
          extra=[(_wf_mod, "_price_guess_weights", _cr_ib_spy("w", _cr_pgw)),
                 (_wf_mod.HeatPumpOptimizer, "_anticipatory_weights", _cr_ib_spy("a", _cr_aw)),
                 (_wf_mod.HeatPumpOptimizer, "_solve_space", _cr_ss_spy)])
_cr_ib_base, _cr_ib_pmax, _cr_ib_pmin, _cr_ib_shape = _cr_ib["base"][0] if _cr_ib["base"] else (np.zeros(0), 0, 0, None)
_cr_ib_raw = np.zeros(0) if _cr_ib_shape is None else _cr_ib_pmax * 0.6 * _cr_ib_shape
_cr_ib_lo, _cr_ib_hi = 0.5 * _cr_ib_pmin, 0.8 * _cr_ib_pmax
R.check("every space solve starts inside the guess band [0.5 p_min, 0.8 p_max], which the fixture's shape leaves",
        len(_cr_ib["base"]) > 0 and _cr_ib_raw.shape == _cr_ib_base.shape
        and bool(np.any((_cr_ib_raw < _cr_ib_lo) | (_cr_ib_raw > _cr_ib_hi)))
        and all(bool(np.all((b >= 0.5 * pn - 1e-12) & (b <= 0.8 * pm + 1e-12))) for b, pm, pn, _ in _cr_ib["base"]),
        f"solves {len(_cr_ib['base'])}; band [{_cr_ib_lo:.3f}, {_cr_ib_hi:.3f}]; "
        f"raw [{float(np.min(_cr_ib_raw, initial=np.inf)):.3f}, {float(np.max(_cr_ib_raw, initial=-np.inf)):.3f}]")


# T1 unforced: with the walk's hot-water shortfall priced (R11-D0-COMBI-DHW-BREACH-PRICE), the breaching
# all-off arm loses to the descended arm that holds its requirement, so the descended arm ships without a
# separate shortfall gate.
_cr1g = _cr_solve(force=False)
R.check("T1 unforced: the breaching all-off arm loses to a holding descended arm on breach-priced ranking",
        _cr1g.ok[:2] == (True, True) and len(_cr1g.loops) == 1 and _cr1g.loops[0] is not None
        and _cr1g.shipped.dhw_breach_cost == 0.0 and _cr_site(_cr1g) != "_published_walk"
        and not hasattr(_cr1g.shipped, "dhw_shortfall_k"),
        f"breach_cost {_cr1g.shipped.dhw_breach_cost}; site {_cr_site(_cr1g)}")
# T1 on the D12 buffer axis: the same coil house with no buffer volume.
_cr1nb = _cr_solve(config={"buffer_tank_volume": 0.0})
R.check("T1 with no buffer volume: the coil's forced all-off arm ships its self-priced build within both P1 caps",
        _cr1nb.ok[:2] == (True, True) and _cr_site(_cr1nb) == "_published_walk"
        and len(_cr1nb.loops) == 1 and _cr1nb.loops[0] is not None and not _cr1nb.store,
        f"{_cr1nb.ok[2]}; loops {len(_cr1nb.loops)}; buffer a store {_cr1nb.store}")

# T2: priced stops and a start price; the all-off arm makes no priced-switch candidate (no :492 build).
_cr2 = _cr_solve(opt={"cycling_cost": 0.3, "duty_switch_stop_probability": (1.0, 0.0),
                      "duty_switch_off_seconds": (501.0, 0.0)})
R.check("T2: with priced stops the all-off arm on a coil runs no priced-switch candidate and ships its loop build",
        _cr2.ok[:2] == (True, True) and _cr_site(_cr2) == "_published_walk"
        and "off" not in _cr2.avoid_arms and _cr2.avoid_arms,
        f"{_cr2.ok[2]}; priced-switch arms {_cr2.avoid_arms}")


# T3: the loop's build alternates two schedules, so its walk never repeats: the arm is withdrawn, never
# ranked, and the descended arm ships within P1's caps. The first round's build is the zeroed one. Priced, the
# all-off arm's _co_optimize adopts the plan the loop then builds, which would repeat at round one.
def _cr_flip(planner, h, p_max, **k):
    plan, requirement = _cr_real_build(planner, h, p_max, **k)
    if sys._getframe(1).f_code.co_name == "_published_walk":
        _cr_rec["flips"] = _cr_rec.get("flips", 0) + 1
        plan = dataclasses.replace(plan, schedule=plan.schedule * ((_cr_rec["flips"] + 1) % 2))
    return plan, requirement


_cr_real_build = _wf_mod._dhw_build
_cr3 = _cr_solve(extra=[(_wf_mod, "_dhw_build", _cr_flip)])
R.check("T3: a self-pricing loop that does not converge withdraws the all-off arm; the descended arm ships",
        _cr3.loops == [None] and all(None not in pair for pair in _cr3.ranked)
        and _cr3.ok[:2] == (True, True) and _cr_site(_cr3) != "_published_walk",
        f"{_cr3.ok[2]}; loops {_cr3.loops}; ranked {len(_cr3.ranked)}")

# T5: clamped (compressor_modulation=on_off): the walk reads the projected pair, and the loop prices and
# converges there. The planner books hot water at levels, so D~ = D at p_min 1, 2 and 3 kW. The arm's scope
# keeps space inside the band too. So W moves the pair through the received heat: here a learned run entry
# (4 kW for an hour) on a forced-on space run. Non-vacuity: the walk's pair (H, D~) is more than 1e-3 kW
# from the published _realize_joint call's input (S, D).
def _cr_joint_spy(*a, **k):
    out = _wf_joint_spy(*a, **k)
    _cr_rec["joint_space"].append((a[1], out))
    return out


_cr5_pins = np.full(len(_cr_ext), np.nan)
_cr5_pins[8:40] = 0.5
_cr5 = _cr_solve(opt={"clamp_planned_levels": True}, pins=_cr5_pins, extra=[(_wf_mod, "_realize_joint", _cr_joint_spy)],
                 approach=_CrApproach(np.full(4, 4.0), np.zeros(0), 0.0, 0.25))
_cr5_in = [(sp, d, out) for (d, out), (sp, _) in zip(_cr5.joints, _cr5.joint_space) if out[1] is _cr5.shipped.dhw]
_cr5_moved = max((float(np.max(np.abs(np.r_[_cr5.shipped.heat - sp, out[1] - d]))) for sp, d, out in _cr5_in), default=0.0)
R.check("T5: on a clamped install the all-off arm's build is priced at the realised pair its walk reads",
        _cr5_moved > 1e-3 and _cr5.ok[:2] == (True, True) and _cr_site(_cr5) == "_published_walk"
        and _cr5.shipped.kept[1] is _cr5.p.requirement,
        f"{_cr5.ok[2]}; max |W - (S, D)| {_cr5_moved:.4f} kW over {len(_cr5_in)} published joint(s)")

# T6: the coil configured, its top wood probe stale or missing. external_heat.wood_mean_temperature returns None
# whatever the bottom reads (external_heat.py:79-94 at merge base dc0facbae7; 47-62 at 7544061f). The two-tank
# reader in coordinator.py (6586-6599 at dc0facbae7) then sets wood_tank_temperature None: the single-tank
# abstraction. The arm takes the coil-absent path: no loop, the priced-switch
# candidate kept, no coil read on the published walk.
for _cr6_bottom in ({}, {"wood_tank_bottom_entity": "sensor.wood_bottom"}):
    _cr6 = _cr_solve(state={"wood_tank_temperature": None}, config=_cr6_bottom,
                     opt={"cycling_cost": 0.3, "duty_switch_stop_probability": (1.0, 0.0),
                          "duty_switch_off_seconds": (501.0, 0.0)})
    R.check(f"T6: a coil with no wood reading ({'bottom probe' if _cr6_bottom else 'no bottom probe'}) "
            "runs no self-pricing loop and keeps the priced-switch candidate",
            not _cr6.loops and _cr_loop_builds(_cr6) == 0 and "off" in _cr6.avoid_arms
            and _cr6.walk is not None and not np.any(np.isfinite(_cr6.walk.read)),
            f"loops {len(_cr6.loops)}; loop builds {_cr_loop_builds(_cr6)}; priced-switch arms {_cr6.avoid_arms}; "
            f"applied {len(_cr6.walk.applied) if _cr6.walk is not None else None}")

# T7: the pump's mode reads cool (or DHW), so space is blocked (``space_blocked``, a unit that heats no rooms).
# The all-off arm still converges at its own walk and, forced, ships within P1's caps. Unforced it ties
# the descended arm, which ships its own last self-priced round (R11-ZERO-POWER-BUILDS-T3).
_cr7 = _cr_solve(force=False, blocked=True)
_cr7f = _cr_solve(blocked=True)
R.check("T7: with space blocked by the pump's mode the coil's all-off arm converges and, forced, ships in P1's caps",
        len(_cr7.loops) == 1 and _cr7.loops[0] is not None and _cr7f.ok[:2] == (True, True)
        and _cr_site(_cr7f) == "_published_walk" and not np.any(np.asarray(_cr7f.res.power_schedule) > 0),
        f"forced {_cr7f.ok[2]}; natural {_cr7.ok[2]}")


# Off-arm byte-identity on a coil (design 5b13f25a). _coopt_due runs _co_optimize on the all-off arm and on
# coil-absent solves, skipping it on descended coil arms. The all-off loop keeps zero pinned demand and matches
# T1 bit for bit.
_cr_off_co: list[str] = []
_cr_off_demands: list[np.ndarray] = []
_cr_real_co = _wf_mod.HeatPumpOptimizer._co_optimize


def _cr_off_co_spy(self, *a, **k):
    _cr_off_co.append(sys._getframe(1).f_locals.get("arm"))
    return _cr_real_co(self, *a, **k)


def _cr_off_db_spy(planner, h, p_max, **k):
    if sys._getframe(1).f_code.co_name == "_published_walk":
        _cr_off_demands.append(np.array(k["space_demand"], dtype=float))
    return _cr_real_build(planner, h, p_max, **k)


_cr_off_id = _cr_solve(extra=[
    (_wf_mod.HeatPumpOptimizer, "_co_optimize", _cr_off_co_spy),
    (_wf_mod, "_dhw_build", _cr_off_db_spy),
])
_cr_t6_co: list[str] = []


def _cr_t6_co_spy(self, *a, **k):
    _cr_t6_co.append(sys._getframe(1).f_locals.get("arm"))
    return _cr_real_co(self, *a, **k)


_cr_solve(state={"wood_tank_temperature": None}, extra=[(_wf_mod.HeatPumpOptimizer, "_co_optimize", _cr_t6_co_spy)])
R.check("off-arm byte-identity on a coil: _co_optimize and the all-off loop run unchanged without pinned demand",
        _wf_mod._coopt_due("off", np.ones(4)) and not _wf_mod._coopt_due("both", np.ones(4))
        and _wf_mod._coopt_due("both", None) and _cr_off_co == ["off"] and "both" in _cr_t6_co
        and bool(_cr_off_demands) and all(not np.any(d > 0) for d in _cr_off_demands)
        and len(_cr_off_id.loops) == 1 and _cr_off_id.loops[0] is not None
        and all(np.array_equal(a, b) for a, b in zip(_cr_off_id.loops[0][:3], _cr1.loops[0][:3]))
        and _cr_off_id.loops[0][3] == _cr1.loops[0][3]
        and _cr_off_id.res.power_schedule == _cr1.res.power_schedule,
        f"co_arms {_cr_off_co}; t6_co {_cr_t6_co}; off demands {len(_cr_off_demands)}")


# The descended arms on a coil ship their own last self-priced round too (R11-ZERO-POWER-BUILDS-T3, design
# 5b13f25a). The entry solve seeds _self_priced_rounds, the priced-switch candidate builds at loop A's coil read,
# and an adopted candidate re-prices with its ban held. Each row ranks the descended arm ahead of the all-off
# arm, so the descended arm ships. At 448d4ad113 the P1 pair was _co_optimize's or the entry build (1.1728 K
# under AVX512-off).
_cr_real_rounds, _cr_real_desc, _cr_real_hwb = (_wf_mod._self_priced_rounds, _wf_mod._self_priced_descent,
                                                _wf_mod._hot_water_better)


def _cr_rounds_spy(*a, **k):
    out = _cr_real_rounds(*a, **k)
    _cr_rec.setdefault("rounds", []).append((a[6], out))
    return out


def _cr_desc_spy(*a, **k):
    _cr_rec.setdefault("desc", []).append(sys._getframe(1).f_locals.get("arm"))
    return _cr_real_desc(*a, **k)


def _cr_no_off_better(left, right):
    caller = sys._getframe(1)
    if caller.f_code.co_name == "_lowest_arm" and right is caller.f_locals.get("off"):
        _cr_rec["ranked"].append((left, right))
        return left
    return _cr_better_spy(left, right)


_CR_DESC = [(_wf_mod, "_self_priced_rounds", _cr_rounds_spy), (_wf_mod, "_self_priced_descent", _cr_desc_spy),
            (_wf_mod, "_better_objective", _cr_no_off_better)]
_CR_STOPS = {"cycling_cost": 0.3, "duty_switch_stop_probability": (1.0, 0.0), "duty_switch_off_seconds": (501.0, 0.0)}


def _cr_ships_round(row, k):
    """Whether the shipped plan is the k-th rounds call's last round: P1's pair is its build, its requirement."""
    rounds = getattr(row, "rounds", [])
    last = rounds[k][1] if -len(rounds) <= k < len(rounds) else None
    return (last is not None and row.p is not None and row.p.schedule is last.plan[1]
            and row.shipped.kept[1] is last.requirement)


for _crd_name, _crd_kw in (("natural", {}), ("no buffer volume", {"config": {"buffer_tank_volume": 0.0}}),
                           ("forced-on space pins", {"pins": _cr5_pins}),
                           ("clamped, priced stops", {"opt": {"clamp_planned_levels": True, **_CR_STOPS}})):
    _crd = _cr_solve(force=False, extra=_CR_DESC, **_crd_kw)
    R.check(f"a descended arm on a coil ships its own last self-priced round within both P1 caps ({_crd_name})",
            _crd.ok[:2] == (True, True) and _crd.desc and "off" not in _crd.desc and _cr_ships_round(_crd, -1)
            and _cr_site(_crd) == "_self_priced_rounds",
            f"{_crd.ok[2]}; descended arms {_crd.desc}; rounds {len(getattr(_crd, 'rounds', []))}")

_crd_loopa = _cr_solve(force=False, opt={"clamp_planned_levels": True, **_CR_STOPS},
                       extra=[*_CR_DESC, (_wf_mod, "_avoid_priced_switches", lambda *a, **k: a[6])])
R.check("clamped, priced stops on a coil still converges within both P1 caps without switch adoption (loop A alone)",
        _crd_loopa.ok[:2] == (True, True) and _cr_ships_round(_crd_loopa, 0)
        and len(getattr(_crd_loopa, "rounds", [])) == 1 and _cr_site(_crd_loopa) == "_self_priced_rounds",
        f"{_crd_loopa.ok[2]}; rounds {len(getattr(_crd_loopa, 'rounds', []))}")


# Synthetic warm-start S0 drift on descended arms (warm_start is None scaled 0.25x, simulating SIMD basin
# divergence): base fails P1 while self-pricing absorbs the shift and keeps both P1 caps at 0.0000 K.
_cr_real_ss = _wf_mod.HeatPumpOptimizer._solve_space


def _cr_drift_ss(self, dhw_plan, warm_start, h, p_max, init_base, reference_power, obj, objb, arm="both"):
    power, st, sc = _cr_real_ss(self, dhw_plan, warm_start, h, p_max, init_base, reference_power, obj, objb, arm)
    if arm != _wf_mod._OFF and warm_start is None:
        power = power * 0.25
        sc = float(obj(power, dhw_plan))
    return power, st, sc


_crd_drift = _cr_solve(force=False, extra=[*_CR_DESC, (_wf_mod.HeatPumpOptimizer, "_solve_space", _cr_drift_ss)])
R.check("a descended arm absorbs a warm-start space re-descent shift within both P1 caps",
        _crd_drift.ok[:2] == (True, True) and _cr_site(_crd_drift) == "_self_priced_rounds",
        f"{_crd_drift.ok[2]}")


# A descended arm whose rounds never repeat W still ships, never withdrawn (the both arm is the solve's
# fallback): its third round's build, the zeroed one, with that round's requirement. The swapped schedule is
# not the one P1's build spy recorded, so the round is read from the rounds' own result.
def _cr_dflip(planner, h, p_max, **k):
    plan, requirement = _cr_real_build(planner, h, p_max, **k)
    if sys._getframe(1).f_code.co_name == "_self_priced_rounds":
        _cr_rec["dflips"] = _cr_rec.get("dflips", 0) + 1
        plan = dataclasses.replace(plan, schedule=plan.schedule * ((_cr_rec["dflips"] + 1) % 2))
        _cr_rec["dlast"] = plan.schedule
    return plan, requirement


_crd5 = _cr_solve(force=False, extra=[*_CR_DESC, (_wf_mod, "_dhw_build", _cr_dflip)])
R.check("a descended arm whose self-pricing rounds do not converge ships its last round, never withdrawn",
        _crd5.desc == ["both"] and getattr(_crd5, "dflips", 0) == 9 and len(getattr(_crd5, "rounds", [])) == 1
        and _crd5.rounds[0][1].plan[1] is getattr(_crd5, "dlast", None)
        and _crd5.shipped.kept[1] is _crd5.rounds[0][1].requirement
        and not np.any(np.asarray(_crd5.shipped.dhw) > 0),
        f"flips {getattr(_crd5, 'dflips', 0)}; descended arms {_crd5.desc}; {_crd5.ok[2]}")


# An adopted priced-switch candidate (stubbed: the incumbent's hot water moved four steps) re-prices itself with
# its ban held, and ships only where it still ranks lower than the incumbent's last round (_hot_water_better
# forced either way at that one call). The candidate pass is handed the incumbent's own requirement and the coil
# read of its walk.
def _cr_adopt(opt, h, planner, solve_space, objective, p_max, incumbent, wood_temps=None):
    _cr_rec.setdefault("adopt", []).append((wood_temps, opt._dhw_requirement))
    moved = np.roll(incumbent[1], 4)
    space, status, _ = solve_space(moved, incumbent[0])
    return space, moved, status


def _cr_hwb_at(won):
    def spy(*a, **k):
        if sys._getframe(1).f_code.co_name == "_self_priced_descent":
            return won
        return _cr_real_hwb(*a, **k)
    return spy


_crd6 = {won: _cr_solve(force=False, opt=_CR_STOPS, extra=[*_CR_DESC, (_wf_mod, "_avoid_priced_switches", _cr_adopt),
                                                          (_wf_mod, "_hot_water_better", _cr_hwb_at(won))])
         for won in (True, False)}


def _cr_adopt_ok(row):
    """The candidate pass saw loop A's requirement and its walk's coil read; loop B held a non-empty ban."""
    rounds, adopt = getattr(row, "rounds", []), getattr(row, "adopt", [])
    if len(rounds) != 2 or len(adopt) != 1 or rounds[0][0] is not None or rounds[1][0] is None:
        return False
    planner, h = row.hp
    kept, ban = rounds[0][1], np.asarray(rounds[1][0], dtype=bool)
    return (adopt[0][1] is kept.requirement and adopt[0][0] is not None and bool(np.any(ban))
            and np.allclose(adopt[0][0], _cr_real_fc(planner, h, kept.walked[2], kept.walked[1]), atol=0.0))


_crd6_ban = np.asarray(getattr(_crd6[True], "rounds", [(None,)] * 2)[-1][0], dtype=bool)
R.check("an adopted priced-switch candidate re-prices with its ban held and ships its own last round where it "
        "ranks lower; the candidate is priced at the incumbent's own walk",
        _cr_adopt_ok(_crd6[True]) and _cr_ships_round(_crd6[True], 1)
        and not np.any(np.asarray(_crd6[True].p.schedule)[_crd6_ban] > 0),
        f"{_crd6[True].ok[2]}; rounds {len(getattr(_crd6[True], 'rounds', []))}")
R.check("and where the re-priced candidate ranks no lower, the incumbent's last round ships, its state restored",
        _cr_adopt_ok(_crd6[False]) and _cr_ships_round(_crd6[False], 0)
        and _crd6[False].shipped.kept[0] is getattr(_crd6[False], "rounds", [(None, None)])[0][1].avail,
        f"{_crd6[False].ok[2]}; rounds {len(getattr(_crd6[False], 'rounds', []))}")


# When _self_priced_rounds breaks on round 0 (np.array_equal), score is None and space_of is skipped;
# _self_priced_descent evaluates objective(*plan[:2], None, avail) with that round's saved avail, matching
# _solve_space's score even after loop B shifts opt._space_avail.
_cr_fb_args: list = []


def _cr_fb_cap(*a):
    if not _cr_fb_args:
        _cr_fb_args.extend(a)
    return _cr_real_desc(*a)


_cr_solve(force=False, opt={"clamp_planned_levels": True, **_CR_STOPS},
          extra=[(_wf_mod, "_self_priced_descent", _cr_fb_cap)])
_cr_fb_opt, _cr_fb_h, _cr_fb_planner, _cr_fb_spof, _cr_fb_obj, _cr_fb_pmax, _cr_fb_plan = _cr_fb_args
for _cr_fb_i in np.flatnonzero(_cr_fb_plan[0] > 0.5)[::-1]:  # the last space step whose hot-water block charges a stop
    _cr_fb_dhw0 = np.zeros(_cr_fb_h.n_steps, dtype=float)
    _cr_fb_dhw0[max(0, int(_cr_fb_i) - 2):int(_cr_fb_i)] = _cr_fb_pmax
    _cr_fb_sp0, _cr_fb_st0, _cr_fb_sc0 = _cr_fb_spof(_cr_fb_dhw0, None)
    if _cr_fb_opt._space_avail is not None:
        break
_cr_fb_dhw1 = np.roll(_cr_fb_dhw0, 4)
_cr_fb_avail0, _cr_fb_req0 = _cr_fb_opt._space_avail, _cr_fb_opt._dhw_requirement
_cr_fb_avail1 = np.zeros(_cr_fb_h.n_steps)
_cr_fb_wrong_sc = float(_cr_fb_obj(_cr_fb_sp0, _cr_fb_dhw0, _cr_fb_avail1))
_cr_fb_none_sc = float(_cr_fb_obj(_cr_fb_sp0, _cr_fb_dhw0, None))
_cr_fb_dr = _cr_fb_opt.model.dhw_draw_rates(np.asarray(_cr_fb_h.step_hours, dtype=float) % 24.0)
_cr_fb_solves, _cr_fb_scores, _cr_fb_obj_calls = [], [], []


def _cr_fb_build(planner, h, p_max, **k):
    sch = _cr_fb_dhw0 if k.get("placement_ban") is None else _cr_fb_dhw1
    return SimpleNamespace(schedule=np.array(sch, dtype=float), draw_rates=_cr_fb_dr), (
        _cr_fb_req0 if k.get("placement_ban") is None else "req1")


def _cr_fb_avoid(opt, h, planner, space_of, objective, p_max, incumbent, wood_temps=None):
    opt._space_avail, opt._dhw_requirement = _cr_fb_avail1, "req1"
    return _cr_fb_sp0 * 0.5, _cr_fb_dhw1, "candidate"


def _cr_fb_obj_spy(*a, **k):
    _cr_fb_obj_calls.append(a)
    return _cr_fb_obj(*a, **k)


def _cr_fb_hwb(opt, h, dr, inc, cand):
    _cr_fb_scores.append((inc[0], cand[0]))
    return False


with _sa_mk.patch.object(_wf_mod, "_dhw_build", _cr_fb_build), \
        _sa_mk.patch.object(_wf_mod, "_avoid_priced_switches", _cr_fb_avoid), \
        _sa_mk.patch.object(_wf_mod, "_hot_water_better", _cr_fb_hwb):
    _cr_fb_out = _wf_mod._self_priced_descent(
        _cr_fb_opt, _cr_fb_h, _cr_fb_planner,
        lambda d, w: _cr_fb_solves.append(d) or (_cr_fb_sp0, "optimal", 0.0),
        _cr_fb_obj_spy, _cr_fb_pmax, (_cr_fb_sp0, _cr_fb_dhw0, _cr_fb_st0))
R.check("when _self_priced_rounds breaks on round 0 (score is None), _self_priced_descent evaluates "
        "objective(*plan[:2], avail) using each round's saved avail",
        _cr_fb_avail0 is not None and len(_cr_fb_solves) == 0 and len(_cr_fb_scores) == 1
        and len(_cr_fb_obj_calls) == 2 and abs(_cr_fb_scores[0][0] - _cr_fb_sc0) < 1e-12
        and abs(_cr_fb_scores[0][0] - _cr_fb_wrong_sc) > 1e-3
        and abs(_cr_fb_scores[0][0] - _cr_fb_none_sc) > 1e-3
        and abs(_cr_fb_scores[0][1] - float(_cr_fb_obj(_cr_fb_sp0 * 0.5, _cr_fb_dhw1, _cr_fb_avail1))) < 1e-12
        and _cr_fb_out[1] is not None and _cr_fb_opt._space_avail is _cr_fb_avail0
        and _cr_fb_opt._dhw_requirement is _cr_fb_req0,
        f"avail0 {_cr_fb_avail0 is not None}; solves {len(_cr_fb_solves)}; scores {_cr_fb_scores}; "
        f"sc0 {_cr_fb_sc0} wrong {_cr_fb_wrong_sc}")

# _self_priced_rounds pins space_demand to p_max only where dhw > 1e-6 and space >= headroom - 1e-3,
# and breaks on the round-end W convergence check when W settles within atol without exact schedule equality.
_cr_sr_opt = SimpleNamespace(_space_avail=None, _dhw_requirement=None,
                             config=SimpleNamespace(clamp_planned_levels=False, duty_switch_off_seconds=(0.0, 0.0)),
                             model=SimpleNamespace(params=SimpleNamespace(min_electrical_power=1.0)))
_cr_sr_h = SimpleNamespace(power_caps_extra=None, dhw_blocked=None, off_steps=None, held_kw=None)
_cr_sr_dhw = np.array([1.0, 1e-6, 1.0, 0.0])
_cr_sr_sp = np.array([5.0 - 1e-3, 5.0, 1.0, 5.0])
_cr_sr_seen: list[list[float]] = []
with _sa_mk.patch.object(_wf_mod.duty_legs, "space_headroom", lambda *a: np.full(4, 5.0)), \
        _sa_mk.patch.object(_wf_mod, "_walk_inputs", lambda o, s, d, pm: (s, np.asarray(d, float), s)), \
        _sa_mk.patch.object(_wf_mod, "_dhw_build", lambda p, h, pm, **k: (
            _cr_sr_seen.append(np.asarray(k["space_demand"], float).tolist())
            or SimpleNamespace(schedule=_cr_sr_dhw, draw_rates=None), "r_pin")):
    _wf_mod._self_priced_rounds(_cr_sr_opt, _cr_sr_h, SimpleNamespace(_dhw_coil_wood_forecast=lambda *a: np.zeros(4)),
                                lambda d, s: (s, "ok", 0.0), 6.0, (_cr_sr_sp, _cr_sr_dhw, "ok"), None)
_cr_sr_calls: list[int] = []
_cr_sr_wt_calls: list[int] = []
_cr_sr_fb_builds: list[int] = []
_cr_sr_fb_spaces: list[int] = []
with _sa_mk.patch.object(_wf_mod.duty_legs, "space_headroom", lambda *a: np.full(4, 6.0)), \
        _sa_mk.patch.object(_wf_mod, "_walk_inputs", lambda o, s, d, pm: (s, np.asarray(d, float), s)), \
        _sa_mk.patch.object(_wf_mod, "_dhw_build", lambda p, h, pm, **k: (
            _cr_sr_calls.append(len(_cr_sr_calls))
            or SimpleNamespace(schedule=np.full(4, 1.0 + 1e-5 * len(_cr_sr_calls)), draw_rates=None), "r_conv")):
    _wf_mod._self_priced_rounds(_cr_sr_opt, _cr_sr_h, SimpleNamespace(_dhw_coil_wood_forecast=lambda *a: np.zeros(4)),
                                lambda d, s: (s, "ok", 0.0), 6.0, (np.zeros(4), np.zeros(4), "ok"), None)
with _sa_mk.patch.object(_wf_mod.duty_legs, "space_headroom", lambda *a: np.full(4, 6.0)), \
        _sa_mk.patch.object(_wf_mod, "_walk_inputs", lambda o, s, d, pm: (s, np.asarray(d, float), s)), \
        _sa_mk.patch.object(_wf_mod, "_dhw_build", lambda p, h, pm, **k: (
            _cr_sr_wt_calls.append(len(_cr_sr_wt_calls))
            or SimpleNamespace(schedule=np.full(4, 1.0 + 1e-5 * len(_cr_sr_wt_calls)), draw_rates=None), "r_wt")):
    _wf_mod._self_priced_rounds(
        _cr_sr_opt, _cr_sr_h,
        SimpleNamespace(_dhw_coil_wood_forecast=lambda h, s, d: np.full(4, 0.5 if float(d[0]) >= 1.0 + 2e-5 - 1e-9 else 0.0)),
        lambda d, s: (s, "ok", 0.0), 6.0, (np.zeros(4), np.zeros(4), "ok"), None)
with _sa_mk.patch.object(_wf_mod.duty_legs, "space_headroom", lambda *a: np.full(4, 6.0)), \
        _sa_mk.patch.object(_wf_mod, "_walk_inputs", lambda o, s, d, pm: (s, np.asarray(d, float), s)), \
        _sa_mk.patch.object(_wf_mod, "_dhw_build", lambda p, h, pm, **k: (
            _cr_sr_fb_builds.append(len(_cr_sr_fb_builds))
            or SimpleNamespace(schedule=np.full(4, 1.0 if len(_cr_sr_fb_builds) % 2 else 2.0), draw_rates=None), "r_fb")):
    _cr_sr_fb_out = _wf_mod._self_priced_rounds(
        _cr_sr_opt, _cr_sr_h,
        SimpleNamespace(_dhw_coil_wood_forecast=lambda *a: np.full(4, float(min(len(_cr_sr_fb_builds), 6)))),
        lambda d, s: _cr_sr_fb_spaces.append(len(_cr_sr_fb_spaces)) or (s, "ok", 9.9),
        6.0, (np.zeros(4), np.zeros(4), "ok"), None)
R.check("_self_priced_rounds pins space_demand at dhw > 1e-6 and space >= headroom - 1e-3, and breaks on W convergence",
        _cr_sr_seen == [[6.0, 5.0, 1.0, 5.0]] and len(_cr_sr_calls) == 2 and len(_cr_sr_wt_calls) == 3
        and len(_cr_sr_fb_builds) == 7 and len(_cr_sr_fb_spaces) == 6 and _cr_sr_fb_out.score is None,
        f"demands {_cr_sr_seen}; conv calls {len(_cr_sr_calls)}; wt {len(_cr_sr_wt_calls)}; "
        f"fb {len(_cr_sr_fb_builds)}/{len(_cr_sr_fb_spaces)} score={_cr_sr_fb_out.score}")

# The candidate pass builds at the coil read it is handed, else at the zero-power forecast (the no-coil and
# all-off paths), on the switch fixture above.
_cr_wt_seen: list = []
_cr_wt = np.full(_bp_sw_opt.config.n_steps, 61.5)
for _cr_wt_arg in ({"wood_temps": _cr_wt}, {}):
    _bp_sw_opt._dhw_requirement, _bp_sw_opt._space_avail = _bp_sw_req, _bp_sw_avail
    _wf_mod._avoid_priced_switches(
        _bp_sw_opt, _bp_sw_h,
        SimpleNamespace(_build_dhw_requirements=lambda h, **k: _cr_wt_seen.append(k.get("wood_temps"))
                        or _bp_sw_planner._build_dhw_requirements(h, **k),
                        _dhw_coil_wood_forecast=lambda h, *a: None,
                        _dhw_shortfall=lambda *a: (None, np.zeros(_bp_sw_opt.config.n_steps), None)),
        lambda dhw, warm: (np.asarray(warm, float), "candidate", 0.0), lambda *a: 0.0, _bp_sw_pmax,
        _bp_sw_incumbent, **_cr_wt_arg)
R.check("the priced-switch candidate is built at the coil read it is handed, else at the zero-power forecast",
        len(_cr_wt_seen) == 2 and _cr_wt_seen[0] is _cr_wt and _cr_wt_seen[1] is None,
        f"wood temps seen {[None if w is None else float(np.max(w)) for w in _cr_wt_seen]}")


# The all-off arm's scope is taken at the solve's initial guess even where _co_optimize's re-plan hands
# it a warm start, so the re-plan's score and the arm's first are scored on one availability vector.
_cr_scopes = [x for row in (_cr1, _cr2, _cr3, _cr5, _cr7, _cr7f) for x in row.off_scopes]
R.check("the all-off arm scopes every space solve at the initial guess, a re-plan's warm start included",
        bool(_cr_scopes) and all(at_init for at_init, _ in _cr_scopes) and any(w for _, w in _cr_scopes),
        f"off-arm scopes (at init_base, warm start handed): {_cr_scopes}")


# The coil-present predicate is read once per arm: at T1's and T6's horizons the forecast is None or not
# alike at no plan, at the entry pair and with every level raised by 0.5 kW.
def _cr_stable(row):
    planner, h = row.hp
    entry = np.asarray(row.builds[0].schedule, dtype=float)
    pairs = ((None, None), (np.zeros_like(entry), entry), (np.full_like(entry, 0.5), entry + 0.5))
    return [_cr_real_fc(planner, h, *pair) is None for pair in pairs]


R.check("the all-off arm's coil-present predicate is stable over the plans one solve walks",
        _cr_stable(_cr1) == [False] * 3 and _cr_stable(_cr6) == [True] * 3,
        f"T1 {_cr_stable(_cr1)}, T6 {_cr_stable(_cr6)}")


# The loop over stubs. A build whose schedule follows the wood it is priced at never repeats its walk, and
# the arm is withdrawn after the design's three rounds, read as a literal so a moved ``_SELF_PRICED_ROUNDS``
# reads red. A fixed build, unlike the incoming plan, converges in the round after it first appears and
# ships that round's build, never the incoming plan's requirement.
def _cr_stub_loop(moves):
    calls = []
    opt = SimpleNamespace(_dhw_requirement="incoming")
    planner = SimpleNamespace(
        _dhw_coil_wood_forecast=lambda h, heat, dhw: dhw + 1.0,
        _build_dhw_requirements=lambda h, **k: (
            calls.append(k) or SimpleNamespace(schedule=k["wood_temps"] if moves else np.ones(4)), f"r{len(calls)}"))
    h = SimpleNamespace(power_caps_extra=None, dhw_blocked=None, off_steps=None, held_kw=None, dhw_pins=None, space_pins=None)
    real_walk = _wf_mod._walk_inputs
    _wf_mod._walk_inputs = lambda o, space, dhw, p_max: (space, np.asarray(dhw, float), space)
    try:
        out = _cr_real_loop(opt, h, planner, lambda d, w: (np.zeros(4), "optimal", 0.0), None, 6.0,
                            (np.zeros(4), np.zeros(4), "optimal"), "off", np.zeros(4))
    finally:
        _wf_mod._walk_inputs = real_walk
    return out, len(calls), opt._dhw_requirement


_cr_mv, _cr_fx = _cr_stub_loop(True), _cr_stub_loop(False)
R.check("the self-pricing loop withdraws a walk that does not repeat and ships its own converged build",
        _cr_mv[0] is None and _cr_mv[1] == 3
        and _cr_fx[0] is not None and _cr_fx[1] == 2 and _cr_fx[2] == "r2",
        f"moving {_cr_mv[1:]} {_cr_mv[0] is None}; fixed {_cr_fx[1:]}")

# The shortfall helper on hand-built values. The walk's initial tank is dropped only when the walk is longer
# than the requirement. An absent or empty input, or a walk over it, reads 0.0.
_cr_k = _wf_mod._dhw_shortfall_k
_cr_short = [_cr_k(None, [40.0]), _cr_k([50.0], None), _cr_k([50.0], []), _cr_k([], [40.0]),
             _cr_k([50.0, 50.0], [49.0, 50.0]), _cr_k([50.0, 50.0], [40.0, 49.0, 50.5]),
             _cr_k([50.0, 50.0], [40.0, 49.0, 50.0, 30.0]), _cr_k([50.0, 50.0, 50.0], [49.0, 50.0]),
             _cr_k([50.0, 50.0], [60.0, 60.0, 60.0])]
R.check("the shortfall helper reads the planned steps alone and returns 0.0 for absent or empty inputs",
        _cr_short == [0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0, 0.0],
        f"shortfall {_cr_short}")


# R11-OUTSIDE-HYBRID-SOURCE-P3C: third price-panel series field on space_plan.forecast
R.section("R11-OUTSIDE-HYBRID-SOURCE-P3C: heat_source_price on space forecast")
from heatpump_optimizer import coordinator as _p3c_p_cm, const as _p3c_p_c, hybrid_source as _p3c_p_hy, optimizer as _p3c_p_opt  # noqa: E402
from harness import FakeEntry as _P3cEntry, FakeHass as _P3cHass  # noqa: E402


def _p3c_plan_step(**cfg):
    data = {"tibber_token": "x", "weather_entity": "weather.home",
            _p3c_p_c.CONF_MIXING_VALVE_MODE: "manual", _p3c_p_c.CONF_BUFFER_TANK_VOLUME: 750.0, **cfg}
    c = _p3c_p_cm.HeatPumpOptimizerCoordinator(_P3cHass(), _P3cEntry(data=data))
    res = _p3c_p_opt.OptimizationResult(
        timestamps=[datetime(2026, 2, 1, 0, 0, tzinfo=timezone.utc) + timedelta(minutes=15 * i) for i in range(4)],
        prices=[0.4, 0.9, 1.2, 0.5],
        outdoor_temps=[-2.0] * 4,
        power_schedule=[1.0] * 4,
        dhw_power_schedule=[0.0] * 4,
        room_temp_trajectory=[21.0] * 5,
        upper_temp_trajectory=[21.0] * 5,
        lower_temp_trajectory=[21.0] * 5,
        slab_temp_trajectory=[22.0] * 5,
        buffer_temp_trajectory=[34.0] * 5,
        dhw_temp_trajectory=[],
        space_reasons=["scheduled"] * 4,
        dhw_reasons=[],
        pv_surplus=[0.0] * 4,
        price_known=[True] * 4,
        space_cop=[3.2] * 4,
        dhw_cop=[],
        predicted_cost=1.0,
        baseline_cost=1.5,
        predicted_savings=0.5,
        savings_percentage=33.3,
        optimal_setpoints=[21.0] * 4,
        heat_pump_on_schedule=[True] * 4,
        status="optimal",
    )
    view = plan_views_of(c, res, {"power": 1.0, "mode": "auto"}, cooling=bool(cfg.get("_cooling")))
    return view["space_plan"]["forecast"][0]


_p3c_sf_off = _p3c_plan_step()
_p3c_sf_on = _p3c_plan_step(**{_p3c_p_c.CONF_HYBRID_SOURCE_ENABLED: True, _p3c_p_c.CONF_HYBRID_SOURCE_COST: 0.325})
_p3c_sf_nocost = _p3c_plan_step(**{_p3c_p_c.CONF_HYBRID_SOURCE_ENABLED: True})
_p3c_sf_ref = _p3c_plan_step(**{_p3c_p_c.CONF_MIXING_VALVE_MODE: "none", _p3c_p_c.CONF_HYBRID_SOURCE_ENABLED: True,
                                 _p3c_p_c.CONF_HYBRID_SOURCE_COST: 0.325})
R.check(
    "space_plan.forecast includes heat_source_price when a valid non-refused hybrid source cost exists, "
    "and omits it when mode is off, refused or has no cost (null control)",
    "heat_source_price" not in _p3c_sf_off
    and "heat_source_price" not in _p3c_sf_nocost
    and "heat_source_price" not in _p3c_sf_ref
    and _p3c_sf_on.get("heat_source_price") == 0.325,
    f"off={_p3c_sf_off} on={_p3c_sf_on} ref={_p3c_sf_ref}",
)


# ---------------------------------------------------------------------------
# R11-OUTSIDE-SOLAR-FORECAST-SENSOR: planner, meter, snow and summary paths
# ---------------------------------------------------------------------------
R.section("R11-OUTSIDE-SOLAR-FORECAST-SENSOR: PV forecast sensors with meter, snow, planners and baselines")
from heatpump_optimizer import const as _pvp_const  # noqa: E402
from heatpump_optimizer import open_meteo as _pvp_om  # noqa: E402
from heatpump_optimizer import pv as _pvp_pv  # noqa: E402
from heatpump_optimizer import pv_forecast as _pvp_fc  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner as _PvpDhwPlanner  # noqa: E402
from heatpump_optimizer.inputs import entry_reader as _pvp_reader  # noqa: E402

_PVP_T0 = datetime(2026, 6, 15, 0, 0, tzinfo=UTC)
_PVP_KEY = _pvp_const.CONF_PV_FORECAST_ENTITIES


def _pvp_coord(states: dict, **cfg_over) -> Coord:
    hass = FakeHass(states)
    cfg = {
        _pvp_const.CONF_WEATHER_ENTITY: "weather.home",
        _pvp_const.CONF_PV_ENABLED: True,
        _pvp_const.CONF_PV_PEAK_KW: 6.0,
        _pvp_const.CONF_PV_EFFICIENCY: 0.8,
        _pvp_const.CONF_PV_EXPORT_PRICE: 0.2,
        **cfg_over,
    }
    entry = _DsFakeEntry(data=cfg)
    _sa_dt.freeze(_PVP_T0)
    try:
        c = Coord(hass, entry)
        c._prices = [
            {"total": 1.0, "starts_at": (_PVP_T0 + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
            for h in range(24)
        ]
        return c
    finally:
        _sa_dt.freeze(None)


def _pvp_rows(pairs):
    return [{"start": (_PVP_T0 + timedelta(minutes=m0)).isoformat(),
             "end": (_PVP_T0 + timedelta(minutes=m1)).isoformat(), "value": v} for m0, m1, v in pairs]


def _pvp_call(coord: Coord, solar_rad: np.ndarray, n_steps: int) -> tuple[np.ndarray, dict]:
    _sa_dt.freeze(_PVP_T0)
    try:
        return coord._pv_forecast(solar_rad, n_steps, midnight=_PVP_T0, step_offset=0)
    finally:
        _sa_dt.freeze(None)


# 1. P3 removal + null control when key unset: no _pv_production attribute, legacy 5/6 summary keys.
_pvp_null = _pvp_coord({})
_pvp_null_s, _pvp_null_sum = _pvp_call(_pvp_null, np.full(8, 500.0), 8)
R.check(
    "P3 removes coordinator._pv_production and leaves the summary shape untouched when pv_forecast_entities is unset",
    not hasattr(_pvp_null, "_pv_production")
    and set(_pvp_null_sum) == {"forecast_production_kwh", "forecast_surplus_kwh", "surplus_hours",
                               "peak_production_kw", "export_price"}
    and np.allclose(_pvp_null_s, np.full(8, 2.0)),  # 500/1000 * 6.0 * 0.8 - 0.4 = 2.0
    f"has_attr={hasattr(_pvp_null, '_pv_production')} keys={sorted(_pvp_null_sum)} s={_pvp_null_s[0]}",
)

# 2. Meter present vs absent, and g4 (meter present, key set, peak_kw == 0 -> step 0 uncapped meter).
_pvp_fc_st = FakeState("0", unit="kW", attributes={"forecast": _pvp_rows([(0, 60, 3.0)])}, last_updated=_PVP_T0)
_pvp_c_nometer = _pvp_coord({"sensor.fc": _pvp_fc_st}, **{_PVP_KEY: ["sensor.fc"]})
_pvp_s_nometer, _pvp_sum_nometer = _pvp_call(_pvp_c_nometer, np.full(4, 100.0), 4)

_pvp_c_meter = _pvp_coord(
    {"sensor.fc": _pvp_fc_st, "sensor.meter": FakeState("8.5", unit="kW", last_updated=_PVP_T0)},
    **{_PVP_KEY: ["sensor.fc"], _pvp_const.CONF_PV_PRODUCTION_ENTITY: "sensor.meter"},
)
_pvp_s_meter, _pvp_sum_meter = _pvp_call(_pvp_c_meter, np.full(4, 100.0), 4)

_pvp_c_g4 = _pvp_coord(
    {"sensor.fc": _pvp_fc_st, "sensor.meter": FakeState("8.5", unit="kW", last_updated=_PVP_T0)},
    **{_PVP_KEY: ["sensor.fc"], _pvp_const.CONF_PV_PRODUCTION_ENTITY: "sensor.meter", _pvp_const.CONF_PV_PEAK_KW: 0.0},
)
_pvp_s_g4, _pvp_sum_g4 = _pvp_call(_pvp_c_g4, np.full(4, 100.0), 4)
R.check(
    "step 0 takes the meter capped at peak_kw when positive, uncapped when peak_kw is 0 (g4), and user forecast when absent",
    np.allclose(_pvp_s_nometer, [2.6, 2.6, 2.6, 2.6])
    and np.allclose(_pvp_s_meter, [5.6, 2.6, 2.6, 2.6])
    and _pvp_sum_meter.get("measured_production_kw") == 8.5
    and np.allclose(_pvp_s_g4, [8.1, 2.6, 2.6, 2.6])
    and _pvp_sum_g4.get("forecast_source") == "sensor",
    f"nometer={_pvp_s_nometer} meter={_pvp_s_meter} g4={_pvp_s_g4}",
)

# 3. Roof snow damping (g3): covered steps stay on user forecast; uncovered steps take damped irradiance.
_pvp_partial_st = FakeState("0", unit="kW", attributes={"forecast": _pvp_rows([(0, 30, 4.0)])}, last_updated=_PVP_T0)
_pvp_snow_c = _pvp_coord(
    {"sensor.fc": _pvp_partial_st},
    **{_PVP_KEY: ["sensor.fc"], _pvp_const.CONF_SNOW_ROOF_FACTOR_ENABLED: True},
)
_pvp_snow_c._weather_forecast = [
    {"datetime": (_PVP_T0 + timedelta(hours=h)).isoformat(), "temperature": -2.0,
     "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0}
    for h in range(12)
]
_pvp_snow_c._solar_radiation_forecast = [1000.0] * 12
_pvp_snow_c._last_heavy_snow = _PVP_T0 - timedelta(hours=1)
_sa_dt.freeze(_PVP_T0)
try:
    _pvp_snow_arr = _pvp_snow_c._forecast_arrays(_PVP_T0)
finally:
    _sa_dt.freeze(None)
# First 2 steps covered by user sensor (4.0 - 0.4 = 3.6); steps 2..3 damped 50% irradiance -> 0.5*6*0.8 - 0.4 = 2.0.
R.check(
    "roof snow damping leaves covered forecast steps untouched while damping uncovered modelled steps (g3)",
    np.allclose(_pvp_snow_arr.pv_surplus[:4], [3.6, 3.6, 2.0, 2.0], atol=1e-6)
    and _pvp_snow_c._pv_summary.get("forecast_source") == "mixed",
    f"snow_pv={_pvp_snow_arr.pv_surplus[:4]} sum={_pvp_snow_c._pv_summary}",
)

# 4. Export price (entity present vs absent, export price 0) and house power baseline (present vs absent).
_pvp_exp_c = _pvp_coord(
    {"sensor.fc": _pvp_fc_st, "sensor.exp": FakeState("0.45", unit="SEK/kWh", last_updated=_PVP_T0),
     "sensor.house": FakeState("1.5", unit="kW", last_updated=_PVP_T0)},
    **{_PVP_KEY: ["sensor.fc"], _pvp_const.CONF_PV_EXPORT_PRICE_ENTITY: "sensor.exp",
       _pvp_const.CONF_HOUSE_POWER_ENTITY: "sensor.house"},
)
_pvp_exp_c._measured_house_power = 1.5
_pvp_exp_c._measured_power = None
_pvp_exp_s, _pvp_exp_sum = _pvp_call(_pvp_exp_c, np.full(4, 100.0), 4)
_pvp_zero_exp_c = _pvp_coord({"sensor.fc": _pvp_fc_st}, **{_PVP_KEY: ["sensor.fc"], _pvp_const.CONF_PV_EXPORT_PRICE: 0.0})
_pvp_zexp_s, _pvp_zexp_sum = _pvp_call(_pvp_zero_exp_c, np.full(4, 100.0), 4)
R.check(
    "export price entity sets export_price without changing surplus, and house power meter shifts baseline load",
    np.allclose(_pvp_exp_s, [1.5, 1.5, 1.5, 1.5], atol=1e-6)
    and _pvp_exp_sum.get("export_price") == 0.45
    and np.allclose(_pvp_zexp_s, [2.6, 2.6, 2.6, 2.6], atol=1e-6)
    and _pvp_zexp_sum.get("export_price") == 0.0,
    f"exp={_pvp_exp_s}/{_pvp_exp_sum} zexp={_pvp_zexp_s}",
)

# 5. solar_source weather vs open_meteo and CONF_SOLAR_RADIATION_ENTITY present vs absent leave covered steps equal.
_pvp_rad_sets = []
for _pvp_src in ("weather", "open_meteo"):
    for _pvp_has_rad in (False, True):
        _sts = {"sensor.fc": _pvp_fc_st}
        _cfg_s = {_PVP_KEY: ["sensor.fc"], _pvp_const.CONF_SOLAR_FORECAST_SOURCE: _pvp_src}
        if _pvp_has_rad:
            _sts["sensor.rad"] = FakeState("950", unit="W/m²", last_updated=_PVP_T0)
            _cfg_s[_pvp_const.CONF_SOLAR_RADIATION_ENTITY] = "sensor.rad"
        _c_s = _pvp_coord(_sts, **_cfg_s)
        _c_s._weather_forecast = [{"datetime": (_PVP_T0 + timedelta(hours=h)).isoformat(), "temperature": 15.0,
                                   "wind_speed": 1.0, "precipitation": 0.0, "humidity": 80.0} for h in range(4)]
        _c_s._solar_radiation_forecast = [200.0] * 4
        if _pvp_src == "open_meteo":
            _om_s = _pvp_om.OpenMeteoSolar(_c_s.hass, latitude=59.3, longitude=18.0)
            _om_s._forecast = _pvp_om.IrradianceSeries(
                times=tuple(_PVP_T0 + timedelta(hours=h + 1) for h in range(4)),
                values=(900.0, 900.0, 900.0, 900.0),
                resolution=timedelta(hours=1),
            )
            _c_s._open_meteo = _om_s
        _sa_dt.freeze(_PVP_T0)
        try:
            _arr_s = _c_s._forecast_arrays(_PVP_T0)
        finally:
            _sa_dt.freeze(None)
        _pvp_rad_sets.append(tuple(np.round(_arr_s.pv_surplus[:4], 6)))
R.check(
    "covered user forecast steps are invariant across weather/open_meteo and solar_radiation_entity cells",
    len(set(_pvp_rad_sets)) == 1 and _pvp_rad_sets[0] == (2.6, 2.6, 2.6, 2.6),
    str(_pvp_rad_sets),
)

# 6. Both HeatPumpOptimizer (with/without buffer tank) and DhwPlanner price the user pv_surplus.
_pvp_n = 24
_pvp_opt_cfg = _DspCfg(horizon_hours=6.0, time_step_minutes=15.0, pv_export_price=0.2)
_pvp_prm = _DspTP(dhw_enabled=True, dhw_tank_volume=200.0, dhw_setpoint=55.0, dhw_min_temp=45.0,
                  buffer_tank_volume=200.0, min_electrical_power=1.0, max_electrical_power=4.0)
_pvp_hi_c = _pvp_coord(
    {"sensor.fc": FakeState("0", unit="kW", attributes={"forecast": _pvp_rows([(0, 360, 4.4)])}, last_updated=_PVP_T0)},
    **{_PVP_KEY: ["sensor.fc"]},
)
_pvp_hi_surplus, _ = _pvp_call(_pvp_hi_c, np.zeros(_pvp_n), _pvp_n)  # 4.4 - 0.4 = 4.0 kW
_pvp_lo_surplus = np.zeros(_pvp_n)
_pvp_prices = np.full(_pvp_n, 2.0)
_pvp_out = np.full(_pvp_n, 2.0)
_pvp_dhw_prices_hi = _PvpDhwPlanner(_DspTM(_pvp_prm), _pvp_opt_cfg, pv_surplus=_pvp_hi_surplus)._dhw_planning_prices(
    _pvp_prices, 2.0,
)
_pvp_dhw_prices_lo = _PvpDhwPlanner(_DspTM(_pvp_prm), _pvp_opt_cfg, pv_surplus=_pvp_lo_surplus)._dhw_planning_prices(
    _pvp_prices, 2.0,
)
_pvp_state_buf = _dsp_om.ThermalState(
    room_temperature=19.2, upper_floor_temperature=19.2, lower_floor_temperature=19.2,
    slab_temperature=19.5, outdoor_temperature=2.0, buffer_tank_temperature=30.0, dhw_temperature=46.0,
)
_pvp_state_nb = _dsp_om.ThermalState(
    room_temperature=19.2, upper_floor_temperature=19.2, lower_floor_temperature=19.2,
    slab_temperature=19.5, outdoor_temperature=2.0,
)
_pvp_opt = _DspOpt(_DspTM(_pvp_prm), _pvp_opt_cfg)
_pvp_res_hi = _pvp_opt.optimize(inputs=solve_inputs(
    initial_state=_pvp_state_buf, prices=_pvp_prices, outdoor_temps=_pvp_out,
    start_time=_PVP_T0, pv_surplus=_pvp_hi_surplus,
))
_pvp_res_lo = _pvp_opt.optimize(inputs=solve_inputs(
    initial_state=_pvp_state_buf, prices=_pvp_prices, outdoor_temps=_pvp_out,
    start_time=_PVP_T0, pv_surplus=_pvp_lo_surplus,
))
_pvp_nb_prm = _DspTP(dhw_enabled=False, buffer_tank_volume=0.0, min_electrical_power=1.0, max_electrical_power=4.0)
_pvp_nobuf_opt = _DspOpt(_DspTM(_pvp_nb_prm), _pvp_opt_cfg)
_pvp_nb_hi = _pvp_nobuf_opt.optimize(inputs=solve_inputs(
    initial_state=_pvp_state_nb, prices=_pvp_prices, outdoor_temps=_pvp_out,
    start_time=_PVP_T0, pv_surplus=_pvp_hi_surplus,
))
_pvp_nb_lo = _pvp_nobuf_opt.optimize(inputs=solve_inputs(
    initial_state=_pvp_state_nb, prices=_pvp_prices, outdoor_temps=_pvp_out,
    start_time=_PVP_T0, pv_surplus=_pvp_lo_surplus,
))
R.check(
    "both HeatPumpOptimizer (with and without buffer) and DhwPlanner price the user pv_surplus",
    float(_pvp_res_hi.pv_self_consumed_kwh) > float(_pvp_res_lo.pv_self_consumed_kwh)
    and float(_pvp_nb_hi.pv_self_consumed_kwh) > float(_pvp_nb_lo.pv_self_consumed_kwh)
    and float(np.max(_pvp_dhw_prices_hi)) < float(np.min(_pvp_dhw_prices_lo)),
    f"opt={_pvp_res_hi.pv_self_consumed_kwh}/{_pvp_res_lo.pv_self_consumed_kwh} "
    f"nobuf={_pvp_nb_hi.pv_self_consumed_kwh}/{_pvp_nb_lo.pv_self_consumed_kwh} "
    f"dhw_px={_pvp_dhw_prices_hi[0]}/{_pvp_dhw_prices_lo[0]}",
)

R.section("#4439: a newline or ';' between grid-fee rules always separates them")
from heatpump_optimizer import const as _rmt_const  # noqa: E402
from heatpump_optimizer import grid_fee as _rmt_gf  # noqa: E402
from heatpump_optimizer import price_model as _rmt_pm  # noqa: E402
from heatpump_optimizer import tariff as _rmt_tf  # noqa: E402
from heatpump_optimizer import coordinator as _rmt_cm  # noqa: E402

_rmt_pairs = (
    ("= 0.07", "06:00-22:00 = 0.25", (0.07, 0.25)),
    ("= 0,23", "07:00-20:00 = 0,10", (0.23, 0.10)),
    ("Jan = 0.1", "06:00-22:00 = 0.2", (0.1, 0.2)),
    ("Nov-Mar = 0.05", "06:00-09:00 = 0.4", (0.05, 0.4)),
)
_rmt_seps = ("\n", "\r\n", "\r", ";", "; ", "\n\n")
_rmt_bad = []
for _rmt_a, _rmt_b, _rmt_want in _rmt_pairs:
    for _rmt_sep in _rmt_seps:
        _rmt_spec = _rmt_a + _rmt_sep + _rmt_b
        try:
            _rmt_got = tuple(round(r.rate, 9) for r in _rmt_gf.parse_rules(_rmt_spec))
        except _rmt_gf.GridFeeError as _rmt_err:
            _rmt_got = repr(_rmt_err)
        _rmt_problem = _rmt_gf.spec_problem(_rmt_spec)
        _rmt_fee = _rmt_gf.GridFeeSchedule.from_config({
            _rmt_const.CONF_GRID_FEE_MODE: _rmt_gf.MODE_RULES,
            _rmt_const.CONF_GRID_FEE_RULES: _rmt_spec,
            _rmt_const.CONF_GRID_FEE_FIXED: 0.0,
        }).current_fee(datetime(2026, 1, 15, 7, 0))
        if _rmt_got != _rmt_want or _rmt_problem is not None or abs(_rmt_fee - sum(_rmt_want)) > 1e-9:
            _rmt_bad.append((_rmt_spec, _rmt_got, _rmt_problem, _rmt_fee))
R.check(
    "a newline, CR or ';' between rules always separates them (#4439)",
    not _rmt_bad,
    f"{len(_rmt_bad)}/{len(_rmt_pairs) * len(_rmt_seps)} misparsed: {_rmt_bad[:3]!r}",
)
# Decimal comma inside a chunk stays intact; comma followed by space still splits.
_rmt_dec = _rmt_gf.parse_rules("= 0,25, 06:00-22:00 = 0,10")
R.check(
    "decimal commas remain intact within each chunk (#4439 null control)",
    tuple(round(r.rate, 9) for r in _rmt_dec) == (0.25, 0.10),
    repr(_rmt_dec),
)

R.section("#4725: grid_fee.min_component tie between fixed and rules keeps fixed")
_rmt_tie_rules = _rmt_gf.GridFeeSchedule(
    mode=_rmt_gf.MODE_RULES, fixed=-0.10, rules=_rmt_gf.parse_rules("= -0.10")
)
_rmt_tie_lower = _rmt_gf.GridFeeSchedule(
    mode=_rmt_gf.MODE_RULES, fixed=-0.10, rules=_rmt_gf.parse_rules("= -0.11")
)
_rmt_tie_ent = _rmt_gf.GridFeeSchedule(mode=_rmt_gf.MODE_ENTITY, fixed=-0.10)
R.check(
    "min_component keeps source 'fixed' on an exact tie with a negative rule or entity (#4725)",
    _rmt_gf.min_component(_rmt_tie_rules) == (-0.10, "fixed")
    and _rmt_gf.min_component(_rmt_tie_ent, entity_value=-0.10) == (-0.10, "fixed")
    and _rmt_gf.min_component(_rmt_tie_lower) == (-0.11, "rules"),
    f"{_rmt_gf.min_component(_rmt_tie_rules)} {_rmt_gf.min_component(_rmt_tie_lower)}",
)

R.section("#4665: rules-mode fee windows integrate piecewise across off-grid edges")
from zoneinfo import ZoneInfo as _RmtZI  # noqa: E402

_rmt_tz = _RmtZI("Europe/Stockholm")
_rmt_mon = datetime(2026, 1, 12, 0, 0, tzinfo=_rmt_tz)
_rmt_off_sched = _rmt_gf.GridFeeSchedule(
    mode=_rmt_gf.MODE_RULES, fixed=0.0, rules=_rmt_gf.parse_rules("Mon-Fri 06:10-21:50 = 0.30")
)
_rmt_steps = [
    (_rmt_mon.astimezone(UTC) + timedelta(minutes=15 * i)).astimezone(_rmt_tz)
    for i in range(7 * 96)
]
_rmt_vec = _rmt_off_sched.fee_vector(_rmt_steps)
def _rmt_mean_fee(start):
    vals = []
    for m in range(15):
        t = (start.astimezone(UTC) + timedelta(minutes=m)).astimezone(_rmt_tz)
        h = t.hour + t.minute / 60.0
        vals.append(0.30 if (t.weekday() < 5 and (6 + 10 / 60.0) <= h < (21 + 50 / 60.0)) else 0.0)
    return float(np.mean(vals))
_rmt_want_vec = np.array([_rmt_mean_fee(s) for s in _rmt_steps])
R.check(
    "off-grid rules-mode fee window matches exact time-mean over every 15-min step (#4665)",
    float(np.max(np.abs(_rmt_vec - _rmt_want_vec))) < 1e-12
    and abs(_rmt_vec[24] - 0.10) < 1e-12
    and abs(_rmt_vec[87] - 0.10) < 1e-12
    and abs(_rmt_vec[25] - 0.30) < 1e-12,
    f"max_dev={float(np.max(np.abs(_rmt_vec - _rmt_want_vec))):.4f} s24={_rmt_vec[24]:.4f} s87={_rmt_vec[87]:.4f}",
)
# Midnight crossing on Friday->Saturday and wrapping night rule.
_rmt_wrap = _rmt_gf.GridFeeSchedule(
    mode=_rmt_gf.MODE_RULES, fixed=0.0, rules=_rmt_gf.parse_rules("Mon-Fri 22:10-05:50 = 0.30")
)
_rmt_fri_mid = _rmt_wrap.interval_fee(
    datetime(2026, 1, 16, 23, 50, tzinfo=_rmt_tz),
    datetime(2026, 1, 17, 0, 10, tzinfo=_rmt_tz),
)
R.check(
    "interval_fee splits across midnight and wrapping windows cleanly (#4665)",
    abs(_rmt_fri_mid - 0.15) < 1e-12
    and _rmt_gf.GridFeeSchedule(mode=_rmt_gf.MODE_NONE, fixed=1.0).interval_fee(
        _rmt_steps[0], _rmt_steps[1]
    ) == 0.0
    and _rmt_gf.GridFeeSchedule(mode=_rmt_gf.MODE_ENTITY, fixed=0.1).interval_fee(
        _rmt_steps[0], _rmt_steps[1], entity_value=0.25
    ) == 0.35,
    f"fri_mid={_rmt_fri_mid}",
)
# DST transitions in Europe/Stockholm (#4665): exact UTC real-time coverage.
_rmt_sf_s = datetime(2026, 3, 29, 0, 50, tzinfo=UTC).astimezone(_rmt_tz)  # 01:50 CET
_rmt_sf_e = datetime(2026, 3, 29, 1, 10, tzinfo=UTC).astimezone(_rmt_tz)  # 03:10 CEST
_rmt_fb_s = datetime(2026, 10, 25, 0, 50, tzinfo=UTC).astimezone(_rmt_tz)  # 02:50 CEST
_rmt_fb_e = datetime(2026, 10, 25, 1, 5, tzinfo=UTC).astimezone(_rmt_tz)   # 02:05 CET
_rmt_fb3_s = datetime(2026, 10, 24, 23, 50, tzinfo=UTC).astimezone(_rmt_tz)  # 01:50 CEST
_rmt_fb3_e = datetime(2026, 10, 25, 2, 10, tzinfo=UTC).astimezone(_rmt_tz)   # 03:10 CET
_rmt_r_0203 = _rmt_gf.FeeRule(rate=1.0, hours=((2.0, 3.0),))
_rmt_r_0304 = _rmt_gf.FeeRule(rate=1.0, hours=((3.0, 4.0),))
_rmt_r_0230_04 = _rmt_gf.FeeRule(rate=1.0, hours=((2.5, 4.0),))
_rmt_r_0230_0330 = _rmt_gf.FeeRule(rate=1.0, hours=((2.5, 3.5),))
def _rmt_cov(rule, start, end):
    return _rmt_gf.GridFeeSchedule(mode=_rmt_gf.MODE_RULES, rules=[rule]).interval_fee(start, end)
_rmt_dst_vals = (
    _rmt_cov(_rmt_r_0304, _rmt_sf_s, _rmt_sf_e),
    _rmt_cov(_rmt_r_0203, _rmt_sf_s, _rmt_sf_e),
    _rmt_cov(_rmt_r_0230_04, _rmt_sf_s, _rmt_sf_e),
    _rmt_cov(_rmt_r_0203, _rmt_fb_s, _rmt_fb_e),
    _rmt_cov(_rmt_r_0230_0330, _rmt_fb_s, _rmt_fb_e),
    _rmt_cov(_rmt_r_0203, _rmt_fb3_s, _rmt_fb3_e),
    _rmt_cov(_rmt_r_0304, _rmt_fb3_s, _rmt_fb3_e),
)
_rmt_dst_want = (0.5, 0.0, 0.5, 1.0, 2.0 / 3.0, 120.0 / 140.0, 10.0 / 140.0)
R.check(
    "interval_fee matches exact UTC seconds across Europe/Stockholm DST transitions (#4665)",
    all(abs(a - b) < 1e-12 for a, b in zip(_rmt_dst_vals, _rmt_dst_want)),
    f"got={_rmt_dst_vals} want={_rmt_dst_want}",
)

R.section("#4663: distinct_days prices today's windows against max(k-th, today's billed peak)")
_rmt_ct = _rmt_tf.CapacityTariff(
    enabled=True, price_per_kw=60.0, peaks_averaged=3, window_minutes=60, distinct_days=True
)
_rmt_tr = _rmt_tf.PeakTracker()
for _rmt_d, _rmt_kw in ((3, 5.0), (5, 4.5), (8, 4.0)):
    _rmt_t0 = datetime(2026, 1, _rmt_d, 9, 0, tzinfo=_rmt_tz)
    for _rmt_m in range(0, 61, 5):
        _rmt_tr.observe(_rmt_t0 + timedelta(minutes=_rmt_m), _rmt_kw if _rmt_m < 60 else 0.5, _rmt_ct)
_rmt_today = datetime(2026, 1, 14, 0, 0, tzinfo=_rmt_tz)
for _rmt_m in range(0, 6 * 60, 5):
    _rmt_tr.observe(_rmt_today.replace(hour=6) + timedelta(minutes=_rmt_m), 6.0 if _rmt_m < 60 else 1.0, _rmt_ct)
_rmt_start = _rmt_today.replace(hour=12)
_rmt_pw_today = np.full(48, 6.0)
_rmt_base = np.full(48, 1.0)
_rmt_thr = _rmt_tr.threshold_kw(_rmt_ct)
_rmt_tp = _rmt_tr.today_peak(_rmt_ct, _rmt_start)
_rmt_fields = _rmt_cm.solve_record.tariff_fields(_rmt_ct, _rmt_thr, _rmt_tp)
_rmt_opt = _DspOpt(_DspTM(_DspTP()), _DspCfg(**_rmt_fields, baseline_load_kw=_rmt_base.tolist()))
_rmt_bill = _rmt_opt._peak_billing(48, 0.25, _rmt_start)
_rmt_cost_today = _rmt_tf.peak_cost(_rmt_pw_today, _rmt_base, _rmt_bill)
# Tomorrow's 6 kW peak is NOT shielded by today's 6 kW peak.
_rmt_pw_2d = np.concatenate([np.full(48, 4.5), np.full(48, 5.0)])
_rmt_bill_2d = _rmt_opt._peak_billing(96, 0.25, _rmt_start)
_rmt_cost_2d = _rmt_tf.peak_cost(_rmt_pw_2d, np.full(96, 1.0), _rmt_bill_2d)
_rmt_batch = _rmt_tf.peak_cost_batch(
    np.vstack([_rmt_pw_2d, np.zeros(96)]), np.full(96, 1.0), _rmt_bill_2d
)
_rmt_smooth = _rmt_tf.peak_cost_smooth(_rmt_pw_2d, np.full(96, 1.0), _rmt_bill_2d)
R.check(
    "today's already-billed peak shields today only, leaving tomorrow at k-th peak (#4663)",
    abs(_rmt_thr - 4.5) < 1e-9
    and abs(_rmt_cost_today - 20.0) < 1e-9
    and abs(_rmt_cost_2d - 30.0) < 1e-9
    and _rmt_batch[0] == _rmt_smooth,
    f"thr={_rmt_thr} today={_rmt_cost_today} 2d={_rmt_cost_2d} batch={_rmt_batch[0]} smooth={_rmt_smooth}",
)
# Also verify distinct_days=False ignores today_peak (null control).
_rmt_ct_nd = _rmt_tf.CapacityTariff(
    enabled=True, price_per_kw=60.0, peaks_averaged=3, window_minutes=60, distinct_days=False
)
R.check(
    "distinct_days=False returns no today_peak override (#4663 null control)",
    _rmt_tr.today_peak(_rmt_ct_nd, _rmt_start) is None,
    repr(_rmt_tr.today_peak(_rmt_ct_nd, _rmt_start)),
)

R.section("#4659 & #4692: continuous top-k blend across tie band with shared kernels")
_rmt_xs = np.array([5.6375, 5.6375, 5.6375, 5.6375, 4.0, 3.0, 2.0, 1.0])
_rmt_ts = np.linspace(-2e-3, 2e-3, 4001)
_rmt_rows = np.tile(_rmt_xs, (_rmt_ts.size, 1))
_rmt_rows[:, 3] += _rmt_ts
_rmt_bv = _rmt_tf._plateau_aware_topk_sum_batch(_rmt_rows, 3)
_rmt_sv = np.array([_rmt_tf._plateau_aware_topk_sum(r, 3) for r in _rmt_rows])
_rmt_max_jump = float(np.max(np.abs(np.diff(_rmt_bv))))
_rmt_nan_row = np.array([5.0, float("nan"), 4.0, 3.0])
R.check(
    "plateau top-k blends continuously across _PEAK_TIE_BAND with scalar/batch parity (#4659)",
    _rmt_max_jump < 1e-3
    and np.array_equal(_rmt_bv, _rmt_sv)
    and np.isnan(_rmt_tf._plateau_aware_topk_sum(_rmt_nan_row, 2))
    and np.isnan(_rmt_tf._plateau_aware_topk_sum_batch(_rmt_nan_row[None, :], 2)[0]),
    f"max_jump={_rmt_max_jump:.6f} eq={np.array_equal(_rmt_bv, _rmt_sv)}",
)
# Shared kernels from #4692 exist and preserve smooth top-k parity.
_rmt_lw = _rmt_tf._logistic_weights(np.array([1.0, 2.0, 3.0]), 2.0, 0.5)
_rmt_rp = _rmt_tf._rows_with_positive(np.array([[0.0, -1.0], [0.0, 0.1], [0.0, 0.0]]))
R.check(
    "shared _logistic_weights and _rows_with_positive match expected values (#4692)",
    abs(float(_rmt_lw[1]) - 0.5) < 1e-12
    and list(_rmt_rp) == [1]
    and _rmt_tf._smooth_topk_sum_batch(_rmt_xs[None, :], 3, 0.05)[0] == _rmt_tf._smooth_topk_sum(_rmt_xs, 3, 0.05),
    f"lw={_rmt_lw} rp={_rmt_rp}",
)

R.section("#4502: external price rows are bounded by market plausibility, not finiteness only")
_rmt_t0 = datetime(2026, 3, 2, 6, 0, tzinfo=UTC)
_rmt_e_rows = [{"start": (_rmt_t0 + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(4)]
_rmt_e_rows[1] = {"start": _rmt_e_rows[1]["start"], "value": 1e300}
_rmt_e_rows[2] = {"start": _rmt_e_rows[2]["start"], "value": -5.0}
_rmt_parsed_e = _rmt_pm.prices_from_entity_attributes({"raw_today": _rmt_e_rows}, vat=1.0, surcharge=0.0)
_rmt_parsed_t = _rmt_pm.prices_from_tibber_payload({
    "data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [
        {"startsAt": _rmt_t0.isoformat(), "total": 1.2},
        {"startsAt": (_rmt_t0 + timedelta(hours=1)).isoformat(), "total": 1e300},
        {"startsAt": (_rmt_t0 + timedelta(hours=2)).isoformat(), "total": -1e5},
    ]}}}]}}
})
_rmt_all_bad = _rmt_pm.prices_from_entity_attributes({"raw_today": [
    {"start": _rmt_t0.isoformat(), "value": 1e300}
]})
_rmt_vnd = _rmt_pm.prices_from_entity_attributes(
    {"unit_of_measurement": "VND/kWh", "raw_today": [{"start": _rmt_t0.isoformat(), "value": 3000.0}]},
    vat=1.0, surcharge=0.0,
)
R.check(
    "entity and Tibber ingress drop implausible prices, keep negative spot and VND (#4502)",
    isinstance(_rmt_parsed_e, list) and [r["total"] for r in _rmt_parsed_e] == [0.5, -5.0, 0.5]
    and isinstance(_rmt_parsed_t, list) and [r["total"] for r in _rmt_parsed_t] == [1.2]
    and isinstance(_rmt_all_bad, str)
    and isinstance(_rmt_vnd, list) and len(_rmt_vnd) == 1,
    f"e={_rmt_parsed_e!r} t={_rmt_parsed_t!r} all_bad={_rmt_all_bad!r} vnd={_rmt_vnd!r}",
)
import asyncio as _rmt_asyncio  # noqa: E402
from types import SimpleNamespace as _RmtNS  # noqa: E402

_rmt_bool_kept = _rmt_pm.prices_from_entity_attributes({"raw_today": [
    {"value": v, "start": (_rmt_t0 + timedelta(hours=h)).isoformat()} for h, v in enumerate((True, False, 1.5))
]})
class _RmtResp:
    def __init__(self, status, body):
        self.status, self._body = status, body
    async def __aenter__(self):
        return self
    async def __aexit__(self, *_a):
        return False
    async def json(self):
        return self._body
class _RmtSess:
    def __init__(self, replies):
        self._replies = list(replies)
    def post(self, *_a, **_kw):
        return _RmtResp(*self._replies.pop(0))
_rmt_vnd_payload = {
    "data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [
        {"startsAt": _rmt_t0.isoformat(), "total": 2500.0},
        {"startsAt": (_rmt_t0 + timedelta(hours=1)).isoformat(), "total": 3000.0},
    ]}}}]}}
}
_rmt_pull_tib_q = _rmt_asyncio.run(_rmt_pm.pull_prices(
    _RmtSess([(200, _rmt_vnd_payload)]), {_rmt_const.CONF_TIBBER_TOKEN: "tok"}, currency="VND",
))
_rmt_pull_tib_h = _rmt_asyncio.run(_rmt_pm.pull_prices(
    _RmtSess([(200, {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": []}}}]}}}), (200, _rmt_vnd_payload)]),
    {_rmt_const.CONF_TIBBER_TOKEN: "tok"},
    currency="VND",
))
_rmt_pull_ent = _rmt_asyncio.run(_rmt_pm.pull_prices(
    None,
    {_rmt_const.CONF_PRICE_SOURCE: _rmt_const.PRICE_SOURCE_ENTITY, _rmt_const.CONF_PRICE_ENTITY: "sensor.p"},
    _RmtNS(state="2500", attributes={"raw_today": [{"start": _rmt_t0.isoformat(), "value": 2500.0}]}),
    currency="VND",
))
R.check(
    "the price ingress rejects bool and pull_prices forwards currency (#4502)",
    [r["total"] for r in _rmt_bool_kept] == [1.5]
    and _rmt_pull_tib_q[0] == "ok" and [r["total"] for r in _rmt_pull_tib_q[1]] == [2500.0, 3000.0]
    and _rmt_pull_tib_h[0] == "ok" and [r["total"] for r in _rmt_pull_tib_h[1]] == [2500.0, 3000.0]
    and _rmt_pull_ent[0] == "ok" and [r["total"] for r in _rmt_pull_ent[1]] == [2500.0],
    f"bool={_rmt_bool_kept!r} tib_q={_rmt_pull_tib_q!r} tib_h={_rmt_pull_tib_h!r} ent={_rmt_pull_ent!r}",
)

import logging as _rmt_logging  # noqa: E402


class _RmtOwner:
    pass


class _RmtCap(_rmt_logging.Handler):
    def __init__(self):
        super().__init__(level=_rmt_logging.INFO)
        self.records = []

    def emit(self, record):
        self.records.append((record.levelno, record.getMessage()))


_rmt_owner = _RmtOwner()
_rmt_bad_rows = [{"total": 1e300, "starts_at": _rmt_t0.isoformat()}, {"total": 1.5, "starts_at": (_rmt_t0 + timedelta(hours=1)).isoformat()}]
_rmt_good_rows = [{"total": 1.5, "starts_at": _rmt_t0.isoformat()}]
_rmt_log = _rmt_logging.getLogger("heatpump_optimizer.log_latch")
_rmt_cap = _RmtCap()
_rmt_prev_lvl = _rmt_log.level
_rmt_log.addHandler(_rmt_cap)
_rmt_log.setLevel(_rmt_logging.INFO)
try:
    _rmt_pm._keep_plausible_rows(_rmt_bad_rows, 1000.0, owner=_rmt_owner)
    _rmt_pm._keep_plausible_rows(_rmt_bad_rows, 1000.0, owner=_rmt_owner)
    _rmt_pm._keep_plausible_rows(_rmt_good_rows, 1000.0, owner=_rmt_owner)
    _rmt_pm._keep_plausible_rows(_rmt_bad_rows, 1000.0, owner=_rmt_owner)
    _rmt_q_bad = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [
        {"startsAt": _rmt_t0.isoformat(), "total": 1e300},
    ]}}}]}}}
    _rmt_h_ok = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [
        {"startsAt": _rmt_t0.isoformat(), "total": 1.5},
    ]}}}]}}}
    _rmt_qh_owner = _RmtOwner()
    _rmt_qh_start = len(_rmt_cap.records)
    _rmt_asyncio.run(_rmt_pm.pull_prices(_RmtSess([(200, _rmt_q_bad), (200, _rmt_h_ok)]), {_rmt_const.CONF_TIBBER_TOKEN: "tok"}, owner=_rmt_qh_owner))
    _rmt_asyncio.run(_rmt_pm.pull_prices(_RmtSess([(200, _rmt_q_bad), (200, _rmt_h_ok)]), {_rmt_const.CONF_TIBBER_TOKEN: "tok"}, owner=_rmt_qh_owner))
finally:
    _rmt_log.setLevel(_rmt_prev_lvl)
    _rmt_log.removeHandler(_rmt_cap)
_rmt_direct_lvls = [lvl for lvl, _ in _rmt_cap.records[:_rmt_qh_start]]
_rmt_qh_warns = [m for lvl, m in _rmt_cap.records[_rmt_qh_start:] if lvl == _rmt_logging.WARNING]
R.check(
    "_keep_plausible_rows latches repeated warnings through log_held and clears on recovery (#4502)",
    _rmt_direct_lvls == [_rmt_logging.WARNING, _rmt_logging.INFO, _rmt_logging.WARNING]
    and len(_rmt_qh_warns) == 1,
    f"direct={_rmt_cap.records[:_rmt_qh_start]!r} qh_warns={_rmt_qh_warns!r}",
)

# --- R12-SEAM-solver-publish: #4361, #4362, #4441, #4657, #4660, #4661 ---
R.section("R12-SEAM-solver-publish: published plan agrees with what it solved")
from dataclasses import replace as _rsp_replace  # noqa: E402
from datetime import timezone as _rsp_tz  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    mixing_valve as _rsp_mv,
    payload as _rsp_pay,
    quiet_windows as _rsp_qw,
    runs as _rsp_runs,
)
from heatpump_optimizer.optimizer import (  # noqa: E402
    SolveLimits as _RspLimits,
    classify_space_steps as _rsp_classify,
    IdleContext as _rsp_context,
)
from heatpump_optimizer.slot_drivers import WeatherOutlook as _rsp_outlook  # noqa: E402

# #4661: unvalved two-zone publishes buffer_temp_trajectory (single-zone unvalved stays empty).
_rsp_cfg = _DspCfg(horizon_hours=2.0, time_step_minutes=15.0)
_rsp_2z_p = _DspTP(
    two_zone_enabled=True, mixing_valve_mode=_rsp_mv.MODE_NONE, dhw_enabled=False,
    buffer_tank_volume=200.0, min_electrical_power=1.0, max_electrical_power=4.0,
)
_rsp_2z_opt = _DspOpt(_DspTM(_rsp_2z_p), _rsp_cfg)
_rsp_2z_st = _dsp_om.ThermalState(
    room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0,
    lower_floor_temperature=21.0, buffer_tank_temperature=40.0, outdoor_temperature=0.0,
)
_rsp_2z_res = _rsp_2z_opt.optimize(inputs=solve_inputs(
    initial_state=_rsp_2z_st, prices=np.full(8, 1.0), outdoor_temps=np.zeros(8), start_time=_PVP_T0,
))
_rsp_1z_p = _DspTP(
    two_zone_enabled=False, mixing_valve_mode=_rsp_mv.MODE_NONE, dhw_enabled=False,
    buffer_tank_volume=200.0, min_electrical_power=1.0, max_electrical_power=4.0,
)
_rsp_1z_res = _DspOpt(_DspTM(_rsp_1z_p), _rsp_cfg).optimize(inputs=solve_inputs(
    initial_state=_rsp_2z_st, prices=np.full(8, 1.0), outdoor_temps=np.zeros(8), start_time=_PVP_T0,
))
R.check(
    "#4661: unvalved two-zone publishes buffer_temp_trajectory; unvalved single-zone stays empty",
    len(_rsp_2z_res.buffer_temp_trajectory) == 9
    and abs(_rsp_2z_res.buffer_temp_trajectory[0] - 40.0) < 1e-9
    and _rsp_1z_res.buffer_temp_trajectory == [],
    f"2z_len={len(_rsp_2z_res.buffer_temp_trajectory)} 1z_len={len(_rsp_1z_res.buffer_temp_trajectory)}",
)

# #4660: single-zone valved _stored_thermal_energy includes buffer tank; unvalved ignores it.
_rsp_1zv_p = _DspTP(
    two_zone_enabled=False, mixing_valve_mode=_rsp_mv.MODE_MANUAL, dhw_enabled=False,
    buffer_tank_volume=200.0, min_electrical_power=1.0, max_electrical_power=4.0,
)
_rsp_1zv_opt = _DspOpt(_DspTM(_rsp_1zv_p), _rsp_cfg)
_rsp_1zu_opt = _DspOpt(_DspTM(_rsp_1z_p), _rsp_cfg)
_rsp_st_hi = _dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, buffer_tank_temperature=50.0)
_rsp_st_lo = _dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, buffer_tank_temperature=40.0)
_rsp_dv = _rsp_1zv_opt._stored_thermal_energy(_rsp_st_hi) - _rsp_1zv_opt._stored_thermal_energy(_rsp_st_lo)
_rsp_du = _rsp_1zu_opt._stored_thermal_energy(_rsp_st_hi) - _rsp_1zu_opt._stored_thermal_energy(_rsp_st_lo)
_rsp_w2t_p = _DspTP(
    two_zone_enabled=True, mixing_valve_mode=_rsp_mv.MODE_MANUAL, dhw_enabled=False,
    buffer_tank_volume=200.0, wood_tank_configured=True, wood_tank_volume=500.0,
    min_electrical_power=1.0, max_electrical_power=4.0,
)
_rsp_w2t_off_p = _DspTP(
    two_zone_enabled=True, mixing_valve_mode=_rsp_mv.MODE_NONE, dhw_enabled=False,
    buffer_tank_volume=200.0, wood_tank_configured=False, wood_tank_volume=500.0,
    min_electrical_power=1.0, max_electrical_power=4.0,
)
_rsp_wst_hi = _dsp_om.ThermalState(
    room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0,
    lower_floor_temperature=21.0, buffer_tank_temperature=40.0, wood_tank_temperature=60.0,
)
_rsp_wst_lo = _dsp_om.ThermalState(
    room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0,
    lower_floor_temperature=21.0, buffer_tank_temperature=40.0, wood_tank_temperature=50.0,
)
_rsp_wdv_on = (
    _DspOpt(_DspTM(_rsp_w2t_p), _rsp_cfg)._stored_thermal_energy(_rsp_wst_hi)
    - _DspOpt(_DspTM(_rsp_w2t_p), _rsp_cfg)._stored_thermal_energy(_rsp_wst_lo)
)
_rsp_wdv_off = (
    _DspOpt(_DspTM(_rsp_w2t_off_p), _rsp_cfg)._stored_thermal_energy(_rsp_wst_hi)
    - _DspOpt(_DspTM(_rsp_w2t_off_p), _rsp_cfg)._stored_thermal_energy(_rsp_wst_lo)
)
R.check(
    "#4660: single-zone valved stored energy includes buffer; unvalved ignores it; wood tank requires two_tank_modelled",
    abs(_rsp_dv - 10.0 * _rsp_1zv_p.buffer_tank_thermal_mass) < 1e-9
    and abs(_rsp_du) < 1e-9
    and abs(_rsp_wdv_on - 10.0 * _rsp_w2t_p.wood_tank_thermal_mass) < 1e-9
    and abs(_rsp_wdv_off) < 1e-9,
    f"dv={_rsp_dv} want={10.0 * _rsp_1zv_p.buffer_tank_thermal_mass} du={_rsp_du} wdv_on={_rsp_wdv_on} wdv_off={_rsp_wdv_off}",
)

# #4660: single-zone valved _deferred_energy_cost re-prices buffer share at buffer marginal COP.
_rsp_dc_base_cfg = {
    "mixing_valve_mode": _rsp_mv.MODE_MANUAL, "dhw_enabled": False,
    "buffer_tank_volume": 200.0,
}
_rsp_1zv_dc_p = _DspTP.from_config(_rsp_dc_base_cfg)
_rsp_2zv_dc_p = _rsp_replace(_rsp_1zv_dc_p, two_zone_enabled=True)
_rsp_1zu_dc_p = _DspTP.from_config({**_rsp_dc_base_cfg, "mixing_valve_mode": _rsp_mv.MODE_NONE})
_rsp_dc_plain_p = _rsp_replace(_rsp_1zv_dc_p, cop_flow_carnot=False)
_rsp_dc_hi = _dsp_om.ThermalState(
    room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0,
    lower_floor_temperature=21.0, buffer_tank_temperature=45.0,
)
_rsp_dc_lo = _dsp_om.ThermalState(
    room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0,
    lower_floor_temperature=21.0, buffer_tank_temperature=35.0,
)
_rsp_dc_px = np.full(8, 1.0)
_rsp_dc_out = np.zeros(8)
_rsp_dc_caps = {"buffer": 55.0}
_rsp_dc_1zv = _DspOpt(_DspTM(_rsp_1zv_dc_p), _rsp_cfg)._deferred_energy_cost(
    _rsp_dc_hi, _rsp_dc_lo, _rsp_dc_px, _rsp_dc_out, caps=_rsp_dc_caps,
)
_rsp_dc_2zv = _DspOpt(_DspTM(_rsp_2zv_dc_p), _rsp_cfg)._deferred_energy_cost(
    _rsp_dc_hi, _rsp_dc_lo, _rsp_dc_px, _rsp_dc_out, caps=_rsp_dc_caps,
)
_rsp_dc_plain = _DspOpt(_DspTM(_rsp_dc_plain_p), _rsp_cfg)._deferred_energy_cost(
    _rsp_dc_hi, _rsp_dc_lo, _rsp_dc_px, _rsp_dc_out, caps=_rsp_dc_caps,
)
_rsp_dc_1zu = _DspOpt(_DspTM(_rsp_1zu_dc_p), _rsp_cfg)._deferred_energy_cost(
    _rsp_dc_hi, _rsp_dc_lo, _rsp_dc_px, _rsp_dc_out, caps=_rsp_dc_caps,
)
_rsp_dc_m = _DspTM(_rsp_1zv_dc_p)
_rsp_dc_want = 10.0 * _rsp_1zv_dc_p.buffer_tank_thermal_mass * float(np.mean(
    [1.0 / _rsp_dc_m.marginal_cop(0.0, "buffer", store_temp=35.05 + 0.1 * k) for k in range(100)]))
R.check(
    "#4660: single-zone valved _deferred_energy_cost re-prices the buffer at the COP of the span; unvalved is zero",
    _rsp_1zv_dc_p.two_zone_enabled is False
    and _rsp_2zv_dc_p.two_zone_enabled is True
    and _rsp_1zv_dc_p.buffer_tank_volume == 200.0
    and _rsp_1zv_dc_p.cop_flow_carnot is True
    and _rsp_1zu_dc_p.cop_flow_carnot is False
    and abs(_rsp_dc_1zv - _rsp_dc_2zv) < 1e-9
    and _rsp_dc_1zv > _rsp_dc_plain + 0.05
    and abs(_rsp_dc_1zv - _rsp_dc_want) < 1e-3
    and abs(_rsp_dc_1zu) < 1e-9,
    f"dc_1zv={_rsp_dc_1zv:.6f} dc_2zv={_rsp_dc_2zv:.6f} dc_plain={_rsp_dc_plain:.6f} dc_1zu={_rsp_dc_1zu:.6f}",
)

# #4660: single-zone throttling combi store must not be double-counted as both buffer and DHW.
_rsp_cb_hi = _dsp_om.ThermalState(
    room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0,
    lower_floor_temperature=21.0, buffer_tank_temperature=45.0, dhw_temperature=45.0,
)
_rsp_cb_lo = _dsp_om.ThermalState(
    room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0,
    lower_floor_temperature=21.0, buffer_tank_temperature=35.0, dhw_temperature=35.0,
)
_rsp_cb_caps = {"buffer": 55.0, "dhw": 55.0}
_rsp_cb_rows = []
for _rsp_cb_mode in (_rsp_mv.MODE_MANUAL, _rsp_mv.MODE_SMART_READ, _rsp_mv.MODE_SMART_WRITE):
    _rsp_cb_1z_p = _DspTP.from_config({
        "mixing_valve_mode": _rsp_cb_mode, "buffer_tank_volume": 200.0,
        "dhw_enabled": True, "combi_store": "layered",
    })
    _rsp_cb_2z_p = _rsp_replace(_rsp_cb_1z_p, two_zone_enabled=True)
    _rsp_cb_1z_opt = _DspOpt(_DspTM(_rsp_cb_1z_p), _rsp_cfg)
    _rsp_cb_2z_opt = _DspOpt(_DspTM(_rsp_cb_2z_p), _rsp_cfg)
    _rsp_cb_gap_1z = (
        _rsp_cb_1z_opt._stored_thermal_energy(_rsp_cb_hi, include_dhw=True, caps=_rsp_cb_caps)
        - _rsp_cb_1z_opt._stored_thermal_energy(_rsp_cb_lo, include_dhw=True, caps=_rsp_cb_caps)
    )
    _rsp_cb_gap_2z = (
        _rsp_cb_2z_opt._stored_thermal_energy(_rsp_cb_hi, include_dhw=True, caps=_rsp_cb_caps)
        - _rsp_cb_2z_opt._stored_thermal_energy(_rsp_cb_lo, include_dhw=True, caps=_rsp_cb_caps)
    )
    _rsp_cb_dc_1z = _rsp_cb_1z_opt._deferred_energy_cost(
        _rsp_cb_hi, _rsp_cb_lo, _rsp_dc_px, _rsp_dc_out, include_dhw=True, caps=_rsp_cb_caps,
    )
    _rsp_cb_dc_2z = _rsp_cb_2z_opt._deferred_energy_cost(
        _rsp_cb_hi, _rsp_cb_lo, _rsp_dc_px, _rsp_dc_out, include_dhw=True, caps=_rsp_cb_caps,
    )
    _rsp_cb_rows.append((
        _rsp_cb_mode, _rsp_cb_1z_p.two_zone_enabled, _rsp_cb_2z_p.two_zone_enabled,
        _rsp_cb_1z_p.one_store, _rsp_cb_2z_p.one_store,
        _rsp_cb_gap_1z, _rsp_cb_gap_2z,
        10.0 * (_rsp_cb_1z_p.buffer_tank_thermal_mass + _rsp_cb_1z_p.dhw_store.capacity_kwh_per_c),
        _rsp_cb_dc_1z, _rsp_cb_dc_2z,
    ))
R.check(
    "#4660: single-zone valved combi store matches two-zone stored gap and deferred cost (two disjoint tanks)",
    all(
        tz1 is False and tz2 is True and c1 is True and c2 is True
        and abs(g1 - g2) < 1e-9 and abs(g1 - want) < 1e-9 and abs(d1 - d2) < 1e-9
        for _, tz1, tz2, c1, c2, g1, g2, want, d1, d2 in _rsp_cb_rows
    ),
    "; ".join(
        f"{m}: tz={tz1}/{tz2} combi={c1}/{c2} gap={g1:.6f}/{g2:.6f} want={want:.6f} dc={d1:.6f}/{d2:.6f}"
        for m, tz1, tz2, c1, c2, g1, g2, want, d1, d2 in _rsp_cb_rows
    ),
)

# #4657: space-only predicted_cost uses received draw (matching DHW path), null without approach.
_rsp_appr = _rsp_runs.Approach(
    np.array([4.0, 4.0, 4.0]), np.array([1.2, 0.8, 0.4]), 0.0, 5.0 / 60.0,
)
_rsp_px = np.array([1.0, 1.0, 2.0, 2.0, 0.5, 0.5, 1.5, 1.5])
_rsp_sp_a = _DspOpt(_DspTM(_rsp_1z_p), _rsp_cfg).optimize(inputs=_rsp_replace(
    solve_inputs(initial_state=_rsp_2z_st, prices=_rsp_px, outdoor_temps=np.zeros(8), start_time=_PVP_T0),
    approach=_rsp_appr,
))
_rsp_recv_a = _rsp_runs.received(np.asarray(_rsp_sp_a.power_schedule, float), 0.0, _rsp_appr, dt=0.25, p_max=4.0)
_rsp_e_recv = float(np.sum(_rsp_px * _rsp_recv_a * 0.25))
_rsp_e_ship = float(np.sum(_rsp_px * np.asarray(_rsp_sp_a.power_schedule, float) * 0.25))
_rsp_sp_n = _DspOpt(_DspTM(_rsp_1z_p), _rsp_cfg).optimize(inputs=solve_inputs(
    initial_state=_rsp_2z_st, prices=_rsp_px, outdoor_temps=np.zeros(8), start_time=_PVP_T0,
))
_rsp_e_null = float(np.sum(_rsp_px * np.asarray(_rsp_sp_n.power_schedule, float) * 0.25))
R.check(
    "#4657: space-only predicted_cost equals received draw cost when approach is active, shipped when None",
    abs(_rsp_sp_a.predicted_cost - _rsp_e_recv) < 1e-6
    and abs(_rsp_e_recv - _rsp_e_ship) > 1e-4
    and abs(_rsp_sp_n.predicted_cost - _rsp_e_null) < 1e-6,
    f"pred={_rsp_sp_a.predicted_cost} recv={_rsp_e_recv} ship={_rsp_e_ship} null_err={_rsp_sp_n.predicted_cost - _rsp_e_null}",
)

# #4361: schedule row carries dhw_power (0.0 when absent or past shorter array).
_rsp_d1 = solved_slice(_rsp_2z_res)
_rsp_dhw_res = _DspOpt(_DspTM(_rsp_1z_p), _rsp_cfg).optimize(inputs=solve_inputs(
    initial_state=_rsp_2z_st, prices=np.full(8, 1.0), outdoor_temps=np.zeros(8), start_time=_PVP_T0,
))
_rsp_dhw_res.power_schedule = [0.0] * 8
_rsp_dhw_res.dhw_power_schedule = [4.0] + [0.0] * 7
_rsp_d2 = solved_slice(_rsp_dhw_res)
_rsp_dhw_res.dhw_power_schedule = [4.0]
_rsp_d3 = solved_slice(_rsp_dhw_res)
R.check(
    "#4361: schedule row carries dhw_power matching dhw_power_schedule (0.0 when empty or past end)",
    _rsp_d2["schedule"][0].get("dhw_power") == 4.0
    and _rsp_d2["schedule"][1].get("dhw_power") == 0.0
    and _rsp_d1["schedule"][0].get("dhw_power") == 0.0
    and _rsp_d3["schedule"][0].get("dhw_power") == 4.0
    and _rsp_d3["schedule"][1].get("dhw_power") == 0.0,
    f"d2[0]={_rsp_d2['schedule'][0].get('dhw_power')} d1[0]={_rsp_d1['schedule'][0].get('dhw_power')} d3[1]={_rsp_d3['schedule'][1].get('dhw_power')}",
)

# #4362: flat steady wind never triggers preheat_weather; a coming storm spike does; an exact 1.1x rise stays excluded.
def _rsp_weather(factors):
    n = len(factors)
    return _rsp_classify(
        np.full(n, 2.0), np.full(n, 2.0), 21.0 + 0.05 * np.arange(n + 1), np.full(n, 18.0), np.asarray(factors), None, n,
        outlook=_rsp_outlook(np.zeros(n), np.full(n, 21.0)),
    )


_rsp_flat_why = _rsp_weather([1.18] * 16)
_rsp_spike_why = _rsp_weather([1.0] * 12 + [1.5] * 4)
_rsp_edge_why = _rsp_weather([1.0, 1.1, 1.1, 1.1])
R.check(
    "#4362: a flat high heat-loss factor and an exact 1.1x rise never emit preheat_weather; steps before a spike do",
    "preheat_weather" not in _rsp_flat_why
    and all(r == "preheat_weather" for r in _rsp_spike_why[:12])
    and "preheat_weather" not in _rsp_spike_why[12:]
    and "preheat_weather" not in _rsp_edge_why,
    f"flat={set(_rsp_flat_why)} spike={_rsp_spike_why} edge={_rsp_edge_why}",
)

# #4441: cap provenance separates silent mode and capacity envelope from fuse guard.
_rsp_oo_p = _DspTP(
    dhw_enabled=False, min_electrical_power=4.0, max_electrical_power=5.0,
)
_rsp_oo_cfg = _DspCfg(horizon_hours=4.0, time_step_minutes=15.0, clamp_planned_levels=True)
_rsp_scfg = {"silent_mode_windows": "15:00-19:00", "silent_mode_power_fraction": 0.6}
_rsp_t15 = datetime(2026, 1, 15, 14, 0, tzinfo=_rsp_tz.utc)
_rsp_q = _rsp_qw.compose_with_silent(None, _rsp_scfg, None, _rsp_t15, 16, 0.25, 5.0)
_rsp_oo_res = _DspOpt(_DspTM(_rsp_oo_p), _rsp_oo_cfg).optimize(inputs=_rsp_replace(
    solve_inputs(initial_state=_rsp_2z_st, prices=np.full(16, 1.0), outdoor_temps=np.zeros(16), start_time=_rsp_t15),
    limits=_RspLimits(power_caps_extra=_rsp_q.caps, power_caps_reasons=_rsp_q.cap_reasons),
))
_rsp_fuse_q = _rsp_qw.compose_with_silent(np.full(16, 3.0), {}, None, _rsp_t15, 16, 0.25, 5.0)
_rsp_fuse_res = _DspOpt(_DspTM(_rsp_oo_p), _rsp_oo_cfg).optimize(inputs=_rsp_replace(
    solve_inputs(initial_state=_rsp_2z_st, prices=np.full(16, 1.0), outdoor_temps=np.zeros(16), start_time=_rsp_t15),
    limits=_RspLimits(power_caps_extra=_rsp_fuse_q.caps, power_caps_reasons=_rsp_fuse_q.cap_reasons),
))
_rsp_env_c, _rsp_env_r = _rsp_qw.tighten_caps(None, None, np.full(16, 3.0), _rsp_pay.REASON_IDLE_CAPACITY)
_rsp_env_res = _DspOpt(_DspTM(_rsp_oo_p), _rsp_oo_cfg).optimize(inputs=_rsp_replace(
    solve_inputs(initial_state=_rsp_2z_st, prices=np.full(16, 1.0), outdoor_temps=np.zeros(16), start_time=_rsp_t15),
    limits=_RspLimits(power_caps_extra=_rsp_env_c, power_caps_reasons=_rsp_env_r),
))
_rsp_tie_c, _rsp_tie_r = _rsp_qw.tighten_caps(
    np.full(4, 3.0), np.full(4, _rsp_pay.REASON_IDLE_FUSE, dtype=object),
    np.array([3.0, 2.5, 3.5, 2.9]), _rsp_pay.REASON_IDLE_SILENT_MODE,
)
_rsp_mark_short = _rsp_pay.mark_cap_reasons(
    [_rsp_pay.REASON_IDLE_FUSE, _rsp_pay.REASON_IDLE_FUSE],
    [_rsp_pay.REASON_IDLE_CAPACITY],
)
R.check(
    "#4441: silent-mode cap emits idle_silent_mode, capacity emits idle_capacity, fuse emits idle_fuse and wins ties",
    all(r == _rsp_pay.REASON_IDLE_SILENT_MODE for r in _rsp_oo_res.space_reasons[4:])
    and _rsp_pay.REASON_IDLE_FUSE not in _rsp_oo_res.space_reasons
    and all(r == _rsp_pay.REASON_IDLE_CAPACITY for r in _rsp_env_res.space_reasons)
    and all(r == _rsp_pay.REASON_IDLE_FUSE for r in _rsp_fuse_res.space_reasons)
    and list(_rsp_tie_c) == [3.0, 2.5, 3.0, 2.9]
    and list(_rsp_tie_r) == [
        _rsp_pay.REASON_IDLE_FUSE, _rsp_pay.REASON_IDLE_SILENT_MODE,
        _rsp_pay.REASON_IDLE_FUSE, _rsp_pay.REASON_IDLE_SILENT_MODE,
    ]
    and _rsp_mark_short == [_rsp_pay.REASON_IDLE_CAPACITY, _rsp_pay.REASON_IDLE_FUSE],
    f"silent={set(_rsp_oo_res.space_reasons[4:])} env={set(_rsp_env_res.space_reasons)} fuse={set(_rsp_fuse_res.space_reasons)} tie_c={list(_rsp_tie_c)} tie={list(_rsp_tie_r)} mark_short={_rsp_mark_short}",
)


R.section("R12-SEAM-learners-sysid: solve gate listener raise (#4360)")
from homeassistant.util import dt as _r12sg_dt  # noqa: E402
from heatpump_optimizer import solve_gate as _r12sg_gate  # noqa: E402
from plants import _R9F13_NOW as _R12SG_NOW, _r9f13_make as _r12sg_make  # noqa: E402


async def _r12sg_listener_raise(raises):
    """The solve's opening listener update raises (#4360: a listener loop with no per-listener
    fence, as Home Assistant before 2026.12 and this stub run it): the gate is freed."""
    _hass, _entry, coord = _r12sg_make(f"sg_listener_raise_{raises}")
    real = coord.async_update_listeners
    first = [raises]

    def _update():
        if first[0]:
            first[0] = False
            raise ValueError("cannot reshape array of size 0 into shape (0,newaxis)")
        real()

    coord.async_update_listeners = _update
    try:
        reason = await coord.async_run_optimization()
    except Exception as err:  # noqa: BLE001 - the defect let it escape before the try
        reason = f"escaped {type(err).__name__}"
    return reason, _r12sg_gate.gate_for(coord).solving


_r12sg_dt.freeze(_R12SG_NOW)
_r12sg_lr, _r12sg_lr_null = _asyncio.run(_r12sg_listener_raise(True)), _asyncio.run(_r12sg_listener_raise(False))
_r12sg_dt.freeze(None)
R.check(
    "#4360: a listener raising in the solve's opening update frees the solve gate and reads "
    "'solve_failed', never a latched gate; null control, the same solve with no raise frees it too",
    _r12sg_lr == ("solve_failed", False) and _r12sg_lr_null[1] is False and _r12sg_lr_null[0] != "solve_failed",
    f"raise {_r12sg_lr}; null {_r12sg_lr_null}",
)

# ===========================================================================
# R12-SEAM-solver-objective (#4690, #4586)
# ===========================================================================
R.section("R12 solver objective: grid draw, valve gate")


def _r12_opt(cfg=None, **params):
    return _sco_om.HeatPumpOptimizer(
        _sco_om.ThermalModel(_sco_om.ThermalParameters(**params)), cfg or _sco_om.OptimizationConfig())


# #4690: one owner of what the grid sees. The clamped install's stop takes half a step from the space draw.
_r12_sp, _r12_dhw = np.array([1.0, 2.0]), np.array([0.5, 0.0])
_r12_gd = _r12_opt(_sco_om.OptimizationConfig(clamp_planned_levels=True),
                   min_electrical_power=0.5, max_electrical_power=5.0, dhw_enabled=True)
_r12_sr = _sco_om._shipped_and_received(_r12_gd, _r12_sp, _r12_dhw, np.array([0.5, 1.0]))
_r12_sr0 = _sco_om._shipped_and_received(_r12_gd, _r12_sp, None, None)
R.check(
    "R12 #4690: the shipped and the received draw each come with their hot water added; null: without hot water "
    "both are the space draw itself",
    len(_r12_sr) == 5 and not np.array_equal(_r12_sr[2], _r12_sp)
    and np.array_equal(_r12_sr[3], _r12_sp + _r12_dhw) and np.array_equal(_r12_sr[4], _r12_sr[2] + _r12_dhw)
    and _r12_sr0[3] is _r12_sp and _r12_sr0[4] is _r12_sp,
    f"{_r12_sr}",
)


# The price of a room over its ceiling: quadratic alone, averaged over the zones, in both twins.
def _r12_terms(two, upper, lower, batch=False):
    """Zones held at ``upper`` and ``lower`` against a 19-23 C band and a 21 C target: penalty, pull."""
    opt = _r12_opt(two_zone_enabled=two)
    room, up, low = np.full(5, upper), np.full(5, upper), np.full(5, lower)
    band = (np.full(4, 21.0), np.full(4, 19.0), np.full(4, 23.0), np.full(4, 2.0))
    if not batch:
        return opt._comfort_terms(room, up, low, *band)
    return tuple(float(t[1]) for t in opt._comfort_terms_batch(*[np.stack([x, x]) for x in (room, up, low)], *band))


_r12_pairs = {
    f"{'two zones' if two else 'one zone'}, {name}, {d} K": (_r12_terms(two, *over), (12.5 if two else 25.0) * (d / 0.5) ** 2, _r12_terms(two, *over, batch=True))
    for two in (False, True) for d in (1e-3, 0.5) for name, over in (("upper", (23.0 + d, 21.0)), ("lower", (21.0, 23.0 + d)))
    if two or name == "upper"}
R.check(
    "a zone over the ceiling pays five times its square, one of two zones half of that, scalar and batch",
    all(abs(o[0] - u) <= 1e-8 * u and o == b for o, u, b in _r12_pairs.values()), str(_r12_pairs))
R.check("null: at the bounds nothing is charged",
        _r12_terms(False, 23.0, 21.0)[0] == _r12_terms(True, 23.0, 23.0)[0] == _r12_terms(True, 19.0, 19.0)[0] == 0.0)
R.check("a zone's pull is quadratic in its deviation",
        all(abs(_r12_terms(True, *b)[1] - 4.0 * _r12_terms(True, *a)[1]) < 1e-12 < _r12_terms(True, *a)[1]
            for a, b in (((20.5, 21.0), (20.0, 21.0)), ((21.0, 20.5), (21.0, 20.0)))))


# #4586: a hold is planned only where a write entity can carry it.
def _r12_holds(entity):
    """The smart-write store's parameters and published hold steps on the golden smart-write day, where a hold pays."""
    import copy

    import golden as _r12_golden

    spec = copy.deepcopy(_r12_golden.SCENARIOS["valve_storage_smart_write"])
    spec["config_overrides"]["mixing_valve_write_entity"] = entity
    day = _r12_golden.make(**spec)
    res = day["optimizer"].optimize(inputs=solve_inputs(
        initial_state=day["state"], prices=day["prices"], outdoor_temps=day["outdoor"], wind_speeds=day["wind"],
        precipitation=day["rain"], solar_radiation=day["solar"], start_time=_r12_golden.START))
    return day["optimizer"].model.params, len(res.valve_target_schedule or [])


(_r12_vp1, _r12_vh1), (_r12_vp0, _r12_vh0) = _r12_holds("number.valve"), _r12_holds("")
R.check(
    "R12 #4586: smart_write without a write entity keeps its mode and plans no hold; null: with one it plans it",
    _r12_vh0 == 0 < _r12_vh1 and _r12_vp0.mixing_valve_mode == _r12_vp1.mixing_valve_mode == "smart_write"
    and _sco_om.ThermalParameters().valve_write_configured is False,
    f"hold steps {_r12_vh0} without, {_r12_vh1} with",
)

# ===========================================================================
# R12-SEAM-solver-objective (#4590): a branched first solve runs each descent once
# ===========================================================================
R.section("R12 #4590: one descent per distinct input in a branched first solve")


def _r12_descents(first=True, pair=_SCO_PAIR):
    """Every multi-start of one hot-water solve as its key and how many descents it really ran, and the solve's result."""
    seen, ran, real, minimize = [], [], _sco_om._multi_start_minimize, _sco_om._scoped_minimize

    def spy(objective, starts, bounds, args=(), **kw):
        fun = objective.func if isinstance(objective, _sco_om.partial) else objective
        words = dict(objective.keywords) if isinstance(objective, _sco_om.partial) else {}
        key = (getattr(fun, "__qualname__", ""), words.get("descent"),
               tuple(None if words.get(k) is None else np.asarray(words[k]).tobytes() for k in ("avail", "buffer_exo_kw")),
               tuple(bounds), tuple(np.asarray(a).tobytes() for a in args), tuple(x.tobytes() for x in starts))
        before = len(ran)
        got = real(objective, starts, bounds, args=args, **kw)
        seen.append((key, len(ran) - before))
        return got

    with _sa_mk.patch.object(_sco_om, "_multi_start_minimize", spy), \
            _sa_mk.patch.object(_sco_om, "_scoped_minimize", lambda *a, **k: ran.append(1) or minimize(*a, **k)):
        _, res = _sco_solve(pair=pair)
    return seen, res


_r12_seen, _r12_res = _r12_descents()
_r12_seen0, _ = _r12_descents(pair=(0.0, 0.0))
_r12_first = dict(reversed(_r12_seen))
_r12_again = [n for i, (key, n) in enumerate(_r12_seen) if key in {k for k, _ in _r12_seen[:i]}]
R.check(
    "R12 #4590: a priced duty switch's arms never run the same descent twice",
    len(_r12_first) > 1 and all(n > 0 for n in _r12_first.values()) and len(_r12_again) >= 1 and not any(_r12_again),
    f"descents run by each distinct multi-start {list(_r12_first.values())}, by its repeats {_r12_again}",
)
R.check("R12 #4590 null: with no stop priced nothing branches and nothing repeats",
        len({k for k, _ in _r12_seen0}) == len(_r12_seen0) >= 1, f"{len(_r12_seen0)} multi-starts")
with _sa_mk.patch.object(_sco_om, "_run_once", lambda minimize, _batch, fun, x0, **settings: minimize(fun, x0, **settings)):
    _r12_nomemo, _r12_res0 = _r12_descents()
R.check("R12 #4590: the plan is the one the repeated descents ship, to the bit",
        np.array_equal(_r12_res0.power_schedule, _r12_res.power_schedule)
        and _r12_res0.objective_value == _r12_res.objective_value and _r12_res0.dhw_power_schedule == _r12_res.dhw_power_schedule
        and sum(n for _, n in _r12_nomemo) > sum(n for _, n in _r12_seen),
        f"{sum(n for _, n in _r12_nomemo)} descents without the saving, {sum(n for _, n in _r12_seen)} with")

# R12-SEAM-cycle (#4454, #4479, #4548, #4565, #4687, #4688, #4696)
R.section("R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies")
import asyncio as _r12sc_aio  # noqa: E402
import copy as _r12sc_copy  # noqa: E402
import threading as _r12sc_thr  # noqa: E402
from concurrent.futures import ThreadPoolExecutor as _r12sc_Pool  # noqa: E402
from datetime import datetime as _r12sc_dt, timedelta as _r12sc_td  # noqa: E402
from unittest import mock as _r12sc_mock  # noqa: E402
from harness import FakeEntry as _r12sc_Entry  # noqa: E402
from plants import _LC_DATA as _r12sc_LC  # noqa: E402
from heatpump_optimizer import coordinator as _r12sc_cm  # noqa: E402
from heatpump_optimizer import mixing_valve as _r12sc_mv  # noqa: E402
from heatpump_optimizer import solve_gate as _r12sc_sg  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process as _r12sc_oip  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState as _r12sc_TS  # noqa: E402


def _r12sc_coord(now, extra={}, pool=None):
    """A coordinator at 21 °C in and -5 °C out with a day of published prices from ``now``."""
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-5.0"))
    hass.async_add_executor_job = lambda fn, *a: _r12sc_aio.get_running_loop().run_in_executor(pool, fn, *a)
    coord = _r12sc_cm.HeatPumpOptimizerCoordinator(hass, _r12sc_Entry(data={
        **_r12sc_LC, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", **extra}))
    coord._prices = [
        {"starts_at": (now + _r12sc_td(hours=h)).isoformat(), "total": 0.5 + 0.2 * (h % 4)}
        for h in range(24)
    ]
    coord._ctx.publish(coord, _r12sc_cm.replace(_r12sc_cm._ctx_of(coord)._current_state, room_temperature=21.0, outdoor_temperature=-5.0))
    return hass, coord


# 1) #4454: fewer than four published price steps must refuse with no_prices
#    even though extend_price_series pads the horizon to n_steps.
_r12sc_t0 = _r12sc_dt(2026, 12, 15, 12, 20, tzinfo=_sa_dt.DEFAULT_TIME_ZONE)
_r12sc_saved_tz = _sa_dt.DEFAULT_TIME_ZONE
_sa_dt.freeze(_r12sc_t0)
try:
    def _r12sc_price_rows(n_hours):
        base = _r12sc_t0.replace(minute=0, second=0, microsecond=0)
        return [{"starts_at": (base + _r12sc_td(hours=h)).isoformat(), "total": 0.5 + 0.1 * (h % 3)} for h in range(n_hours)]

    _r12sc_c_p = _r12sc_coord(_r12sc_t0)[1]
    _r12sc_c_p._prices = _r12sc_price_rows(1)  # at :20 -> 3 published quarters, 93 prior-filled
    _r12sc_fa1 = _r12sc_c_p._forecast_arrays(_r12sc_t0)
    _r12sc_run1 = _r12sc_aio.run(_r12sc_c_p.async_run_optimization())
    _r12sc_c_p._optimization_result = _r12sc_oip(
        _r12sc_c_p._pipeline.reads.optimizer(_r12sc_c_p._solve_record(_r12sc_cm.plan_step_start(_r12sc_t0), _r12sc_cm.ForecastArrays(
            np.ones(8), np.zeros(8), np.zeros(8), np.zeros(8), np.zeros(8), np.ones(8, dtype=bool), np.zeros(8)))),
        _r12sc_c_p._solve_record(_r12sc_cm.plan_step_start(_r12sc_t0), _r12sc_cm.ForecastArrays(
            np.ones(8), np.zeros(8), np.zeros(8), np.zeros(8), np.zeros(8), np.ones(8, dtype=bool), np.zeros(8))).inputs,
    )
    _r12sc_cm.whatif.state_for(_r12sc_c_p).last_at = None
    _r12sc_sim1 = _r12sc_aio.run(_r12sc_c_p.async_simulate({"target_temp": 20.5})).get("error")

    _r12sc_c_p._prices = _r12sc_price_rows(2)  # at :20 -> 7 published quarters
    _r12sc_fa2 = _r12sc_c_p._forecast_arrays(_r12sc_t0)
    _r12sc_run2 = _r12sc_aio.run(_r12sc_c_p.async_run_optimization())
    _r12sc_cm.whatif.state_for(_r12sc_c_p).last_at = None
    _r12sc_sim2 = _r12sc_aio.run(_r12sc_c_p.async_simulate({"target_temp": 20.5})).get("error")
finally:
    _sa_dt.freeze(None)
    _sa_dt.DEFAULT_TIME_ZONE = _r12sc_saved_tz

R.check(
    "fewer than four published price steps refuse with no_prices even when padded (#4454)",
    len(_r12sc_fa1.prices) > 4 and int(np.sum(_r12sc_fa1.price_known)) == 3
    and _r12sc_run1 == "no_prices" and _r12sc_sim1 == "no_prices"
    and int(np.sum(_r12sc_fa2.price_known)) >= 4
    and _r12sc_run2 is None and _r12sc_sim2 is None,
    f"fa1_len={len(_r12sc_fa1.prices)} fa1_known={int(np.sum(_r12sc_fa1.price_known))} "
    f"run1={_r12sc_run1!r} sim1={_r12sc_sim1!r} fa2_known={int(np.sum(_r12sc_fa2.price_known))} "
    f"run2={_r12sc_run2!r} sim2={_r12sc_sim2!r}",
)

_r12sc_known = {k: _r12sc_fa1._replace(price_known=np.arange(96) < k).has_min_prices() for k in (0, 3, 4, 5)}
R.check(
    "the published-price floor sits at four steps: three refuse, four solve (#4454)",
    _r12sc_known == {0: False, 3: False, 4: True, 5: True},
    f"{_r12sc_known}",
)

# 2) #4479: what-if steady pair reads one snapshot per call and keys the cache on it.
def _r12sc_wi_coord(now, pool, extra={}):
    """``_r12sc_coord`` with the mold guard's humidity sensor and a plan in force."""
    hass, coord = _r12sc_coord(now, {"indoor_humidity_entity": "sensor.rh", "mold_guard_enabled": True, **extra}, pool)
    hass.states.set("sensor.rh", FakeState("50", last_updated=_sa_dt.utcnow()))
    rec = coord._solve_record(_r12sc_cm.plan_step_start(now), coord._forecast_arrays(now))
    coord._optimization_result = _r12sc_oip(coord._pipeline.reads.optimizer(rec), rec.inputs)
    return hass, coord

def _r12sc_same(coord):
    """An ask that restates the comfort weight in force: the pair solves it, and it changes nothing."""
    return {"comfort_weight": _r12sc_cm._ctx_of(coord)._opt_config.comfort_weight}


#: What moves between the two asks of a sequential arm, beside the humidity.
_R12SC_MOVES = {
    "seq": lambda c: c.hass.states.set("sensor.rh", FakeState("68", last_updated=_sa_dt.utcnow())),
    "seq_null": lambda c: None,
    "seq_prices": lambda c: setattr(c, "_prices", [{**r, "total": 1.5 * r["total"]} for r in c._prices]),
    "seq_ua": lambda c: setattr(_r12sc_cm._ctx_of(c)._thermal_params, "heat_loss_coefficient", 1.3 * _r12sc_cm._ctx_of(c)._thermal_params.heat_loss_coefficient),
}

async def _r12sc_steady_case(mode):
    _r12sc_tz = _sa_dt.DEFAULT_TIME_ZONE
    _sa_dt.DEFAULT_TIME_ZONE = _r12sc_cm.dt_util.DEFAULT_TIME_ZONE
    now = _r12sc_dt(2026, 12, 15, 12, 0, tzinfo=_r12sc_tz)
    _sa_dt.freeze(now)
    orig_proc, orig_oip = _r12sc_cm._await_process, _r12sc_cm.optimize_in_process
    pool = _r12sc_Pool(max_workers=2)
    try:
        hass, coord = _r12sc_wi_coord(now, pool)

        async def _no_worker(*_a, **_k):
            raise _r12sc_cm.ProcessWorkerUnavailable("r12sc")

        held_inputs = []
        paused, resume = _r12sc_thr.Event(), _r12sc_thr.Event()

        def _hooked(opt, inp):
            if inp.held_start:
                held_inputs.append(inp)
                if len(held_inputs) == 1 and mode == "race":
                    paused.set()
                    resume.wait(30)
            return _r12sc_oip(opt, inp)

        _r12sc_cm._await_process = _no_worker
        _r12sc_cm.optimize_in_process = _hooked
        overrides = _r12sc_same(coord)
        if mode in _R12SC_MOVES:
            resume.set()
            await coord.async_simulate(dict(overrides), limited=False, steady=True)
            _R12SC_MOVES[mode](coord)
            held_inputs.clear()
        task = _r12sc_aio.ensure_future(coord.async_simulate(dict(overrides), limited=False, steady=True))
        if mode == "race":
            while not paused.is_set() and not task.done():
                await _r12sc_aio.sleep(0.005)
            hass.states.set("sensor.rh", FakeState("68", last_updated=_sa_dt.utcnow()))
            resume.set()
        payload = await task
        gap = 0.0
        if len(held_inputs) >= 2:
            a, b = held_inputs[0].limits.min_temp_floors, held_inputs[1].limits.min_temp_floors
            gap = 0.0 if a is None and b is None else float(np.max(np.abs(np.asarray(a) - np.asarray(b))))
        return len(held_inputs), gap, float(payload.get("monthly_steady_cost_delta") or 0.0)
    finally:
        _r12sc_cm._await_process, _r12sc_cm.optimize_in_process = orig_proc, orig_oip
        pool.shutdown(wait=True)
        _sa_dt.freeze(None)
        _sa_dt.DEFAULT_TIME_ZONE = _r12sc_tz

_r12sc_wi_race = _r12sc_aio.run(_r12sc_steady_case("race"))
_r12sc_wi_seq = _r12sc_aio.run(_r12sc_steady_case("seq"))
_r12sc_wi_null = _r12sc_aio.run(_r12sc_steady_case("seq_null"))
_r12sc_wi_moved = {m: _r12sc_aio.run(_r12sc_steady_case(m)) for m in ("seq_prices", "seq_ua")}
R.check(
    "what-if steady pair reads one snapshot during an in-call race and re-solves after a state change (#4479)",
    _r12sc_wi_race[0] == 2 and _r12sc_wi_race[1] == 0.0 and _r12sc_wi_race[2] == 0.0
    and _r12sc_wi_seq[0] == 2 and _r12sc_wi_seq[1] == 0.0 and _r12sc_wi_seq[2] == 0.0
    and _r12sc_wi_null[0] == 1 and _r12sc_wi_null[2] == 0.0,
    f"race={_r12sc_wi_race} seq={_r12sc_wi_seq} null={_r12sc_wi_null}",
)
R.check(
    "a price or a house parameter that moves between two asks reprices the live half: an ask that changes nothing reads 0 (#4479)",
    all(n == 2 and delta == 0.0 for n, _gap, delta in _r12sc_wi_moved.values()),
    f"{_r12sc_wi_moved}",
)

# 2b) #4479's class: every input the kept half's solve is built from, one at a
#     time. The rows are the dataclasses' own fields, never a list kept here, so
#     a field added later is driven without an edit. The two solves are stubbed:
#     what is counted is whether the live half ran again.
import dataclasses as _r12sc_dc  # noqa: E402

from heatpump_optimizer import draw_range as _r12sc_dr  # noqa: E402
from heatpump_optimizer import rooms as _r12sc_rooms  # noqa: E402
from heatpump_optimizer.valve_store import SecondSource as _r12sc_Src  # noqa: E402
from heatpump_optimizer.zone_groups import ZoneGroupSpec as _r12sc_Group  # noqa: E402
from heatpump_optimizer.optimizer import ZoneComfort as _r12sc_Zone  # noqa: E402

_R12SC_NIGHT = {f"number.hp_night_mode_{e}_{u}": "0" for e in ("start", "end") for u in ("hour", "minute")}
_R12SC_QUIET = {
    "heat_pump_capacity_limited_entity": "binary_sensor.hp_night_mode_frequency_reduction_active",
    "quiet_silent_windows": "13:00-20:00",
    "silent_mode_power_fraction": 0.5,
    "fuse_guard_enabled": True, "main_fuse_amperes": 16, "capacity_curve_enabled": True,
}
#: What the live half never reads, so a move of it must keep the half: the wood
#: stove's step, the monthly scaling, a snowfall series no solve is handed, and
#: the charge flag the last scheduled solve's own (``solved_charge``) replaces.
#: Three more series only ``issued_forecasts`` records: the raw rain and sun, and
#: the grid fee already inside ``prices``. The solve reads ``precipitation``,
#: ``solar_radiation`` and ``prices`` instead, and a move of those re-solves.
#: And the target a degree tile moves its own from, and a floor's widening: the live half asks for neither.
#: And what ends within the horizon (``SolveReadings.lasting``), which a month's figure is solved without.
_R12SC_UNREAD = {
    "snapshot.dt_hours", "snapshot.horizon_hours", "horizon.snowfall", "state.dhw_charge_under_way",
    "horizon.raw_precipitation", "horizon.raw_solar_radiation", "horizon.grid_fee",
    "snapshot.taken_at",  # the instant the card's slot is spent at
    "snapshot.moved_from_c", "snapshot.source_reading", "snapshot.widen_by",
    "snapshot.space_pins", "snapshot.dhw_pins", "snapshot.external_heat_kw", "snapshot.room_heat_kw", "snapshot.caps", "snapshot.cap_reasons",
    "snapshot.outside_kw", "snapshot.plan_life_min", "snapshot.user_blocked",  # a limit of another automation, and what it gives way for
}


def _r12sc_moved(value, name):
    """``value`` changed, type kept: what one field reads after a live write."""
    if isinstance(value, bool):
        return not value
    if isinstance(value, (int, float)):
        return type(value)(value + 1) if np.isfinite(value) else 1.0
    if isinstance(value, np.ndarray):
        assert value.size, f"{name} is empty, so no move of it could be seen"
        if value.dtype == bool:  # the last step's flag: all of them off is no_prices, no ask at all
            return np.append(value[:-1], not value[-1])
        return np.where(np.isfinite(value), value, 0.0) + 1.0
    if isinstance(value, str):
        return value + "x"
    if isinstance(value, frozenset):
        return value | {_r12sc_dt(2026, 12, 16).date()}
    if name == "zones":  # a house without zone groups gains one
        return (*value, _r12sc_Zone("moved"))
    if name == "zone_groups":
        return (*value, _r12sc_Group("moved", "moved"))
    if isinstance(value, tuple):
        return tuple(_r12sc_moved(v, name) for v in value) or (1.0,)
    if isinstance(value, list):
        return [*value, *(value[:1] or [(1.0, 2.0)])]
    if value is None:
        return 1.0
    if isinstance(value, dict):
        key = next(iter(value), None)
        return {**value, key: 1.0 if key is None else _r12sc_moved(value[key], name)}
    learner = _r12sc_copy.deepcopy(value)  # a learner: the first thing it holds moves, its type does not
    slots = [f.name for f in _r12sc_dc.fields(learner)] if _r12sc_dc.is_dataclass(learner) else list(getattr(learner, "__slots__", ())) or list(vars(learner))
    object.__setattr__(learner, slots[0], _r12sc_moved(getattr(learner, slots[0]), slots[0]))
    return learner


def _r12sc_drawn(params, first_kw):
    """A draw range that learned five runs opening at ``first_kw`` over the floor."""
    draw, t, lo = _r12sc_dr.DrawRange(), _r12sc_t0.timestamp() - 86400.0, float(params.min_electrical_power)
    run = [(lo + first_kw * (1 - i / 12), lo, 0.0) for i in range(12)] + [(lo, lo, 0.0)] * 12 + [(0.02, 0.0, 0.0)] * 12
    for drawn, space, dhw in [(0.02, 0.0, 0.0)] + run * 5:
        _r12sc_dr.fold(draw, drawn, (space, dhw), params, span=_r12sc_dr.Span(t, t + 300.0), frozen=False, distorted=False, defrost=False)
        t += 300.0
    return draw


async def _r12sc_key_census():
    now = _r12sc_dt(2026, 12, 15, 12, 0, tzinfo=_sa_dt.DEFAULT_TIME_ZONE)
    _sa_dt.freeze(now)
    try:
        hass, coord = _r12sc_wi_coord(now, None, _R12SC_QUIET)
        for eid, reading in _R12SC_NIGHT.items():
            hass.states.set(eid, FakeState(reading))
        plan, live_runs, moves, same = coord._optimization_result, [], {}, _r12sc_same(coord)
        real_horizon, real_hubs, real_capture = coord._forecast_arrays, coord._solve_hubs, _r12sc_cm._capture_whatif
        n = len(real_horizon(now).prices)

        def _source(kw, cost):
            return {"second_source": _r12sc_Src(capacity_kw=np.full(n, kw), design_spread_k=5.0), "source_cost": np.full(n, cost)}

        params = _r12sc_cm._ctx_of(coord)._thermal_params
        base = {
            "source": _source(3.0, 0.4), "draw": _r12sc_drawn(params, 0.8), "margins": np.full(n, 0.1),
            "lift": _r12sc_rooms.HeldLift(lift_c=0.4, anchor_c=0.5),
            "caps": np.full(n, 3.0), "silent_ceiling_kw": 4.0, "cap_reasons": np.full(n, "idle_fuse", dtype=object),
            "lasting_caps": (np.full(n, 4.5), np.full(n, "idle_fuse", dtype=object)),
            "space_pins": np.ones(n), "dhw_pins": np.ones(n), "external_heat_kw": np.full(n, 0.5),
            "room_heat_kw": np.full((n, 1), 0.5), "away_floor_drop_c": 1.0,
        }
        # Each snapshot field's move, by hand: most are not numbers.
        snap_moves = {
            "config_raw": lambda v: {**v, "quiet_silent_windows": "13:00-21:00"},
            "quiet_states": lambda v: {},
            "taken_at": lambda v: v + timedelta(days=2),
            "silent_ceiling_kw": lambda v: 3.5,  # over the floor a silent cap is raised to
            "source": lambda v: _source(3.0, 0.5),
            "lasting_caps": lambda v: (v[0] - 1.5, v[1]),  # under the silent window's own ceiling too
            "cap_reasons": lambda v: np.full(n, "idle_capacity", dtype=object),
            "fuel_sek_per_kwh": lambda v: {k: 0.3 for k in v},
            "draw": lambda v: _r12sc_drawn(params, 0.6),
            "lift": lambda v: _r12sc_dc.replace(v, lift_c=0.3),
            "configured_c": lambda v: v - 10.0,  # under this house's floors, or the cap could not be seen to move
        }

        async def _off_loop(_hass, fn, *args):
            if fn is not _r12sc_cm.optimize_in_process:
                return (((0.0,), 0.0), ((0.0,), 0.0))  # reference_days: no setpoint moved
            live_runs.append(args)
            return plan

        async def _shadow(*_a, **_k):
            return plan

        def _capture(c, horizon, params, at):
            snap = _r12sc_dc.replace(real_capture(c, horizon, params, at), **base)
            return _r12sc_dc.replace(snap, **{
                f: snap_moves.get(f, lambda v, f=f: _r12sc_moved(v, f))(getattr(snap, f)) for f in moves.get("snapshot", ())})

        def _horizon(at):
            got = real_horizon(at)._replace(grid_fee=np.full(n, 0.2))  # this house has no fee: an empty series cannot move
            return got._replace(**{f: _r12sc_moved(getattr(got, f), f) for f in moves.get("horizon", ())})

        def _hubs(*a, **k):
            hubs = dict(zip(("config", "params", "state"), real_hubs(*a, **k)))
            for owner, hub in hubs.items():
                for f in moves.get(owner, ()):
                    setattr(hub, f, _r12sc_moved(getattr(hub, f), f))
            return tuple(hubs.values())

        async def _live_solves():
            live_runs.clear()
            answer = await coord.async_simulate(dict(same), limited=False, steady=True)
            return len(live_runs) - 1 if _r12sc_cm.whatif.STEADY_KEY in answer else None

        coord._forecast_arrays, coord._solve_hubs = _horizon, _hubs
        rows = {
            "snapshot": [f.name for f in _r12sc_dc.fields(_r12sc_cm.solve_record.SolveReadings)],
            "horizon": list(_r12sc_cm.ForecastArrays._fields),
        }
        for owner, hub in zip(("config", "params", "state"), real_hubs(n)):
            rows[owner] = [f.name for f in _r12sc_dc.fields(hub) if not f.name.endswith("_cache")]
        out = {}
        with _r12sc_mock.patch.multiple(_r12sc_cm, _await_off_loop=_off_loop, _await_optimize=_shadow, _capture_whatif=_capture):
            out["first"], out["again"] = await _live_solves(), await _live_solves()
            for owner, names in rows.items():
                for name in names:
                    moves[owner] = (name,)
                    out[f"{owner}.{name}"] = await _live_solves()
                    moves.clear()
                    out[f"{owner}.{name} back"] = await _live_solves()
        return out
    finally:
        _sa_dt.freeze(None)

_r12sc_census = _r12sc_aio.run(_r12sc_key_census())
_r12sc_want = {
    k: 0 if k == "again" or k.removesuffix(" back") in _R12SC_UNREAD else 1 for k in _r12sc_census
}
R.check(
    "every live input the kept what-if half is built from re-solves it when it moves, and nothing else does (#4479)",
    len(_r12sc_census) > 300 and _r12sc_census == _r12sc_want,
    f"rows={len(_r12sc_census)} wrong={ {k: v for k, v in _r12sc_census.items() if v != _r12sc_want[k]} }",
)

_r12sc_out = np.array([-20.0, 10.0])
_r12sc_mf = _r12sc_cm.solve_record.mold_floors_for(_r12sc_out, vapor_pressure(21.0, 60.0), 0.7)
_r12sc_no_mf = [_r12sc_cm.solve_record.mold_floors_for(_r12sc_out, moisture.MoistureMean().while_read(moisture.live_air(
    SimpleNamespace(read=lambda key, entity_id, rh=rh: SimpleNamespace(ok_value=rh)), SimpleNamespace(indoor_humidity_entity="s", indoor_humidity_temp_entity=None), room)), 0.7)
    for rh, room in ((None, 21.0), (60.0, None), (60.0, float("nan")))]
_r12sc_cap = float(np.mean(_r12sc_mf))
_r12sc_capped = _r12sc_cm.solve_record.capped_floors(_r12sc_mf, _r12sc_cap)
R.check(
    "a what-if's mold floor is higher the colder it is outside and stops at the simulated target; no humidity or no room reading is no floor (#4479)",
    _r12sc_mf[0] > _r12sc_mf[1] and _r12sc_capped.tolist() == [_r12sc_cap, _r12sc_mf[1]] and _r12sc_no_mf == [None] * 3,
    f"floors={_r12sc_mf} capped at {_r12sc_cap}: {_r12sc_capped} none={_r12sc_no_mf}",
)

# (the target an ask moves from, the ask): the card's moves from the configured 21, an away solve's tile from 16.
_wic_cap = [_r12sc_cm.solve_record.SolveReadings.mold_cap_c(SimpleNamespace(configured_c=21.0, moved_from_c=moved), ask) for moved, ask in (
    (21.0, {}), (21.0, {"target_temp": 18.0}), (21.0, {"target_temp": 21.3}), (16.0, {"target_temp": 17.0}), (16.0, {}))]
R.check(
    "a simulated target override caps its own what-if floor",
    _wic_cap == [21.0, 18.0, 21.3, 22.0, 21.0]
    and _r12sc_cm.solve_record.capped_floors(np.array([17.0, 19.0]), 18.0).tolist() == [17.0, 18.0]
    and _r12sc_cm.solve_record.capped_floors(None, 18.0) is None,
    f"{_wic_cap}",
)

# 2c) a live half whose job has no digest is solved every time and never kept.
_r12sc_held = _r12sc_cm.whatif.WhatIfState()
_r12sc_nokey_runs = []
_r12sc_opt = SimpleNamespace(model=SimpleNamespace(params=SimpleNamespace(max_electrical_power=4.0)))  # what the pair reads of a job

async def _r12sc_nokey(job, anchor=_R12SC_QUIET):
    async def _solve(j):
        _r12sc_nokey_runs.append(j)
        return j
    return await _r12sc_cm.whatif.steady_pair(_r12sc_held, anchor, lambda _asked: job, _solve, {"comfort_weight": 1.0}, None)

_r12sc_nk = [_r12sc_aio.run(_r12sc_nokey((_r12sc_opt, lambda: 0))) for _ in range(2)]
_r12sc_nk_kept, _r12sc_nk_runs = _r12sc_held.live_steady, len(_r12sc_nokey_runs)
_r12sc_aio.run(_r12sc_nokey((_r12sc_opt, 1)))
_r12sc_aio.run(_r12sc_nokey((_r12sc_opt, 1)))
_r12sc_same_plan = len(_r12sc_nokey_runs)
_r12sc_aio.run(_r12sc_nokey((_r12sc_opt, 1), dict(_R12SC_QUIET)))  # an equal plan, another object
R.check(
    "a live half that cannot be digested still prices the ask and is never kept; one that can is (#4479)",
    None not in _r12sc_nk and _r12sc_nk_kept is None and _r12sc_nk_runs == 4 and _r12sc_same_plan == 4 + 2 + 1,
    f"pairs={len(_r12sc_nk)} kept={_r12sc_nk_kept} runs={_r12sc_nk_runs}/{_r12sc_same_plan}",
)
R.check(
    "a new plan object solves its own live half, whatever its inputs equal (#4479)",
    len(_r12sc_nokey_runs) - _r12sc_same_plan == 2,
    f"runs under a second plan: {len(_r12sc_nokey_runs) - _r12sc_same_plan}",
)

# 2d) a power cap the pump cannot reach is no ask: neither half of the steady pair is solved.
async def _r12sc_cap_case(extra, ask, rule=True):
    """One fresh what-if: its held-start solves, the pump's maximum and the answer less its solve times."""
    tz = _sa_dt.DEFAULT_TIME_ZONE
    _sa_dt.DEFAULT_TIME_ZONE = _r12sc_cm.dt_util.DEFAULT_TIME_ZONE
    now = _r12sc_dt(2026, 12, 15, 12, 0, tzinfo=tz)
    _sa_dt.freeze(now)
    pool, held = _r12sc_Pool(max_workers=2), []

    async def _no_worker(*_a, **_k):
        raise _r12sc_cm.ProcessWorkerUnavailable("r12sc")

    def _counted(opt, inp):
        if inp.held_start:
            held.append(inp)
        return _r12sc_oip(opt, inp)

    try:
        coord = _r12sc_wi_coord(now, pool, extra)[1]
        top = _r12sc_cm._ctx_of(coord)._thermal_params.max_electrical_power
        with _r12sc_mock.patch.multiple(_r12sc_cm, _await_process=_no_worker, optimize_in_process=_counted), \
                _r12sc_mock.patch.object(_r12sc_cm.whatif, "can_bind",
                                         _r12sc_cm.whatif.can_bind if rule else lambda asked, _top: dict(asked)):
            answer = await coord.async_simulate(ask(top), limited=False, steady=True)
        return len(held), {k: v for k, v in answer.items() if k != "solve_time_ms"}
    finally:
        pool.shutdown(wait=True)
        _sa_dt.freeze(None)
        _sa_dt.DEFAULT_TIME_ZONE = tz


for _r12sc_house, _r12sc_extra in (("one zone", {}), ("two zones, hot water", {"two_zone_mode": "on", "dhw_tank_volume": 200.0})):
    _r12sc_caps = {name: _r12sc_aio.run(_r12sc_cap_case(_r12sc_extra, ask, rule)) for name, ask, rule in (
        ("at the maximum", lambda top: {"power_cap_kw": top}, True),
        ("far above", lambda top: {"power_cap_kw": 1000.0}, True),
        ("just under", lambda top: {"power_cap_kw": top - 0.01}, True),
        ("beside a temperature", lambda top: {"power_cap_kw": 1000.0, "min_temp": 20.0}, True),
        ("rule removed", lambda top: {"power_cap_kw": 1000.0}, False))}
    _r12sc_runs = {k: (n, a.get(_r12sc_cm.whatif.STEADY_KEY)) for k, (n, a) in _r12sc_caps.items()}
    R.check(
        f"a cap the pump cannot reach solves neither half and reads 0; one that can bind, or an ask beside it, solves both ({_r12sc_house})",
        [_r12sc_runs[k] for k in ("at the maximum", "far above")] == [(0, 0.0)] * 2
        and [_r12sc_runs[k][0] for k in ("just under", "beside a temperature")] == [2, 2],
        str(_r12sc_runs),
    )
    _r12sc_with, _r12sc_without = _r12sc_caps["far above"][1], _r12sc_caps["rule removed"][1]
    R.check(
        f"with the rule removed the unreachable cap is solved twice and every figure of the answer is the same ({_r12sc_house})",
        _r12sc_caps["rule removed"][0] == 2 and _r12sc_with == _r12sc_without and _r12sc_with.get(_r12sc_cm.whatif.STEADY_KEY) == 0.0,
        str(sorted(k for k in set(_r12sc_with) | set(_r12sc_without) if _r12sc_with.get(k) != _r12sc_without.get(k))),
    )

# 3) #4548: a refresh request arriving during the disinfection-follower await
#    in _async_update_data's finally must be absorbed and trigger a trailing refresh.
async def _r12sc_follower_case(send_request):
    hass = FakeHass()
    entry = _r12sc_Entry(data={**_r12sc_LC, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"})
    coord = _r12sc_cm.HeatPumpOptimizerCoordinator(hass, entry)
    entries = {"n": 0}
    rec = {"flag_set": None, "absorbed": None}
    spawned = []
    orig_update = coord._async_update_data

    async def _counted():
        entries["n"] += 1
        return await orig_update()

    async def _fail_read():
        raise RuntimeError("r12sc: stop before solve")

    async def _fake_follow(_lock):
        if send_request and entries["n"] == 1:
            rec["flag_set"] = coord._refresh_task is not None
            await coord.async_request_refresh()
            rec["absorbed"] = _r12sc_sg.gate_for(coord).trailing

    coord._async_update_data = _counted
    coord._async_read_inputs = _fail_read
    coord._legionella.follower.async_follow_missed = _fake_follow
    coord.entry.async_create_background_task = lambda _h, coro, **_k: spawned.append(coro)
    await coord.async_request_refresh()
    while spawned:
        await spawned.pop(0)
    return entries["n"], rec

_r12sc_fol_req = _r12sc_aio.run(_r12sc_follower_case(True))
_r12sc_fol_null = _r12sc_aio.run(_r12sc_follower_case(False))
R.check(
    "refresh request during disinfection-follower await is absorbed as trailing (#4548)",
    _r12sc_fol_req == (2, {"flag_set": True, "absorbed": True})
    and _r12sc_fol_null[0] == 1,
    f"req={_r12sc_fol_req} null={_r12sc_fol_null}",
)

# 4) #4565: off-loop replay, recovery, and sysid jobs never pass the live model/experiment.
async def _r12sc_offloop_copies():
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-5.0"))
    cfg = {**_r12sc_LC, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
           "mixing_valve_mode": _r12sc_mv.MODE_MANUAL}
    coord = _r12sc_cm.HeatPumpOptimizerCoordinator(hass, _r12sc_Entry(data=cfg))
    seen = []
    orig_proc = _r12sc_cm._await_process

    async def _no_worker(*_a, **_k):
        raise _r12sc_cm.ProcessWorkerUnavailable("r12sc")

    async def _capture(fn, *args):
        seen.append((fn.__name__, args))
        return fn(*args)

    _r12sc_cm._await_process = _no_worker
    hass.async_add_executor_job = _capture
    try:
        st = _r12sc_TS(room_temperature=21.0, slab_temperature=26.0, outdoor_temperature=-5.0, buffer_tank_temperature=40.0)
        now = _r12sc_dt(2026, 12, 15, 12, 0, tzinfo=_sa_dt.DEFAULT_TIME_ZONE)
        iv = LEARNERS_CODE.FabricInterval(st, now - _r12sc_td(minutes=15), now, 0.25, 1.2)
        await learners_of(coord)._replay_interval(iv, "test", None)
        await _r12sc_cm._hybrid_replayed(coord, iv, object(), None)
        est = _r12sc_cm._recovery_off_loop(hass, coord._thermal_model, st)
        await est(21.0)
        try:
            await _r12sc_cm._sysid_step_off_loop(hass, coord._sysid, now=now)
        except Exception:  # noqa: BLE001
            pass
    finally:
        _r12sc_cm._await_process = orig_proc
    return coord, seen

_r12sc_ol_coord, _r12sc_ol_seen = _r12sc_aio.run(_r12sc_offloop_copies())
_r12sc_ol_bad = [
    name for name, args in _r12sc_ol_seen
    if args and (args[0] is _r12sc_ol_coord._thermal_model or args[0] is _r12sc_ol_coord._sysid)
]
R.check(
    "off-loop replay, recovery, and sysid jobs hand copies, never live coordinator objects (#4565)",
    len(_r12sc_ol_seen) == 4 and _r12sc_ol_bad == [],
    f"seen={[n for n, _ in _r12sc_ol_seen]} live_leaks={_r12sc_ol_bad}",
)

# 5) #4687: _known_prices_for reads ingress's 'total' key, never private _raw_value fallbacks.
_r12sc_kp_t0 = _r12sc_dt(2026, 12, 15, 12, 0, tzinfo=_sa_dt.DEFAULT_TIME_ZONE)
_r12sc_kp_coord = _r12sc_coord(_r12sc_kp_t0)[1]
_r12sc_kp_coord._prices = [
    {"starts_at": _r12sc_kp_t0.isoformat(), "total": 1.25},
    {"starts_at": (_r12sc_kp_t0 + _r12sc_td(hours=1)).isoformat(), "value": 9.99},
    {"starts_at": (_r12sc_kp_t0 + _r12sc_td(hours=2)).isoformat(), "price": 8.88},
]
_r12sc_kp_got = _r12sc_kp_coord._known_prices_for([_r12sc_kp_t0, _r12sc_kp_t0 + _r12sc_td(hours=1)])
R.check(
    "_known_prices_for reads only ingress's 'total' key and drops _raw_value (#4687)",
    _r12sc_kp_got == [1.25] and not hasattr(_r12sc_cm, "_raw_value"),
    f"got={_r12sc_kp_got} has_raw_value={hasattr(_r12sc_cm, '_raw_value')}",
)

# 6) #4688: async_shutdown leaves tasks still running after the wait cap tracked
#    until their own done callbacks remove them.
async def _r12sc_shutdown_keeps_inflight():
    c = _r12sc_coord(_r12sc_t0)[1]
    c.hass.async_create_task = lambda coro, **_k: _r12sc_aio.get_running_loop().create_task(coro)
    gate = _r12sc_aio.Event()

    async def _slow():
        while not gate.is_set():
            try:
                await gate.wait()
            except _r12sc_aio.CancelledError:
                pass  # work that ignores the unload's cancel

    task = c._spawn(_slow())
    orig_wait = _r12sc_aio.wait

    async def _fast_wait(tasks, timeout=None):
        return await orig_wait(tasks, timeout=0.02)

    with _r12sc_mock.patch.object(_r12sc_aio, "wait", _fast_wait):
        await c.async_shutdown()
    kept_while_running = task in c.tasks._kept
    gate.set()
    await task
    await _r12sc_aio.sleep(0)
    dropped_when_done = task not in c.tasks._kept
    return kept_while_running, dropped_when_done

_r12sc_sd_res = _r12sc_aio.run(_r12sc_shutdown_keeps_inflight())
R.check(
    "async_shutdown keeps in-flight background tasks tracked until their done callback runs (#4688)",
    _r12sc_sd_res == (True, True),
    f"kept_while_running, dropped_when_done = {_r12sc_sd_res}",
)

# 7) #4696: _update_current_state reads the context after each await, never republishing a replaced one.
class _R12ScMsg:
    def __init__(self, payload):
        self.payload = payload

def _r12sc_repub_case(event, seam):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    c = _r12sc_cm.HeatPumpOptimizerCoordinator(hass, _r12sc_Entry(data={
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}))

    async def _noop():
        return None

    c.async_request_refresh = _noop
    calls = {"n": 0}
    orig = getattr(c.slab_keep, seam)

    async def _wrapped(*a, **k):
        calls["n"] += 1
        if calls["n"] == 1:
            if event == "params":
                await c.async_update_thermal_params({"house_heat_loss_coefficient": 0.4242})
            else:
                c._async_handle_ecl110_state_message(_R12ScMsg('{"displace": 1.0, "effective_displace": 2.5}'))
        return await orig(*a, **k)

    setattr(c.slab_keep, seam, _wrapped)
    if seam == "async_note_cycle":
        c.slab_keep.saved_at = None
    _r12sc_aio.run(c._update_current_state())
    ctx = _r12sc_cm._ctx_of(c)
    if event == "params":
        return ctx._thermal_params.heat_loss_coefficient == 0.4242
    return ctx._current_state.ecl110_effective_displace == 2.5

_r12sc_rp = [
    _r12sc_repub_case("params", "async_first_seed"),
    _r12sc_repub_case("ecl110", "async_first_seed"),
    _r12sc_repub_case("ecl110", "async_note_cycle"),
]
R.check(
    "_update_current_state never republishes a replaced context or pre-await state (#4696)",
    _r12sc_rp == [True, True, True],
    f"outcomes={_r12sc_rp}",
)

R.section("R12-SEAM-modes-F: a degree tile holds its degree before an away return as after it")
import asyncio as _mt_aio  # noqa: E402
from dataclasses import replace as _mt_replace  # noqa: E402
from datetime import datetime as _mt_dt, timedelta as _mt_td, timezone as _mt_tz  # noqa: E402
from types import SimpleNamespace as _MtNs  # noqa: E402

from heatpump_optimizer import coordinator as _mt_coord, price_tiles as _mt_tiles, whatif as _mt_whatif  # noqa: E402
from heatpump_optimizer.away import AwayState as _MtAway, solve_bands as _mt_solve_bands  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig as _MtCfg  # noqa: E402

_MT_T0 = _mt_dt(2026, 1, 15, 8, 0, tzinfo=_mt_tz.utc)
_MT_STATES = {
    "home": _MtAway(),
    "return in 6 h": _MtAway(active=True, setback_temperature=16.0, target_temperature=16.0,
                             return_time=_MT_T0 + _mt_td(hours=6), hours_until_return=6.0),
}


class _MtOwner:
    """The two attributes the tile refresh reads, and a simulate that keeps what it was asked."""

    def __init__(self, asked):
        self._ctx, self.asked = _MtNs(_config=_MtNs(price_tiles_enabled=True)), asked

    async def _simulate_against(self, overrides, *, base, steady):
        self.asked.append((overrides, base))
        return {}


def _mt_targets(state):
    """Per degree tile, the comfort target its solve reads now and at the return; then whether the cap tile's record is the solve's own."""
    bands, _ = _mt_solve_bands(_MtCfg(), _MtNs(dhw_min_temp=45.0, dhw_idle_min_temp=42.0), state)
    record, asked = _mt_coord.solve_record.SolveRecord(
        _mt_replace(_MtCfg(), **bands), _MtNs(max_electrical_power=5.0), None, None, None, None), []
    for turn in range(2):
        owner = _MtOwner(asked)
        _mt_tiles.rotation(owner).cursor = turn
        _mt_aio.run(_mt_coord.HeatPumpOptimizerCoordinator._maybe_refresh_price_tile(owner, record))
    solved = [_mt_whatif.scratch_copies(base.config, None, overrides)[0] for overrides, base in asked]
    return [[c.in_force_at(_MT_T0 + _mt_td(hours=h)).get_comfort_temp(12.0) for h in (0, 6)] for c in solved], \
        _mt_tiles.tile_base(record, {"power_cap_kw": 3.0}) is record


_mt_got = {name: _mt_targets(state) for name, state in _MT_STATES.items()}
R.check(
    "a degree tile moves the set-back schedule before the return by the degree it moves the configured one by; "
    "at home it moves the one schedule, and the cap tile's record is the solve's own",
    _mt_got == {"home": ([[20.0, 20.0], [22.0, 22.0]], True), "return in 6 h": ([[15.0, 20.0], [17.0, 22.0]], True)},
    f"{_mt_got}",
)

R.section("R12-CLASS-CLOSE-PRODUCT: the mold floor a what-if holds while the house is away")
from unittest import mock as _wm_mock  # noqa: E402

from harness import FakeEntry as _WmEntry, FakeHass as _WmHass, FakeState as _WmState  # noqa: E402
from plants import _LC_DATA as _WM_DATA  # noqa: E402
from heatpump_optimizer import solve_gate as _wm_gate  # noqa: E402

_WM_STATES = {
    "home": None,
    "away": _MtAway(active=True, target_temperature=16.0),
    "back in 6 h": _MtAway(active=True, target_temperature=16.0, return_time=_MT_T0 + _mt_td(hours=6), hours_until_return=6.0),
}


def _wm_house(state, more={}):
    """A house at 21 °C with 80 % humidity and -5 °C outside, target 21 °C, in ``state``; and its live solve's record."""
    hass = _WmHass()
    for entity, value in (("sensor.indoor", "21.0"), ("sensor.outdoor", "-5.0")):
        hass.states.set(entity, _WmState(value))
    hass.states.set("sensor.rh", _WmState("80", last_updated=_MT_T0))
    c = _mt_coord.HeatPumpOptimizerCoordinator(hass, _WmEntry(data={
        **_WM_DATA, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "indoor_humidity_entity": "sensor.rh", "mold_guard_enabled": True, "price_tiles_enabled": True,
        "main_fuse_amperes": 20, **more}))
    c._prices = [{"starts_at": (_MT_T0 + _mt_td(hours=h)).isoformat(), "total": 0.5} for h in range(24)]
    c._ctx.publish(c, _mt_replace(c._ctx._current_state, room_temperature=21.0, outdoor_temperature=-5.0))
    if state is not None:
        c._away_state = state
    return c, c._solve_record(_mt_coord.plan_step_start(_MT_T0), c._forecast_arrays(_MT_T0))


async def _wm_floors(state, more={}):
    """The mold floor each solve is handed, °C: the live plan, two card asks, the degree tiles, the cap tile and the fuse advisor."""
    c, record = _wm_house(state, {"heat_pump_max_power": 16.0, **more})  # a pump the fuse advisor's cap binds
    c._optimization_result, handed = object(), [record.inputs]

    async def _keep(_hass, _optimizer, inputs):
        handed.append(inputs)
        raise RuntimeError("the inputs are the measurement")
    with _wm_mock.patch.object(_mt_coord, "_await_optimize", _keep):
        for ask in ({"power_cap_kw": 9.0}, {"target_temp": 18.0}):
            await c.async_simulate(ask, limited=False)
        for turn in range(3):
            _mt_tiles.rotation(c).cursor, _mt_tiles.rotation(c).steady_taken = turn, _MT_T0 - _mt_td(days=1)
            _wm_gate.gate_for(c).background_taken = False
            await c._maybe_refresh_price_tile(record)
        _wm_gate.gate_for(c).background_taken = False
        await c._maybe_run_fuse_advisor(record)
    return [None if (f := i.limits.min_temp_floors) is None else round(float(np.max(f)), 2) for i in handed]


_mt_coord.dt_util.freeze(_MT_T0)
try:
    _wm_got = {name: _mt_aio.run(_wm_floors(state)) for name, state in _WM_STATES.items()}
    _wm_off = _mt_aio.run(_wm_floors(_WM_STATES["away"], {"mold_guard_enabled": False}))
    _wm_c, _wm_record = _wm_house(None)
    _wm_bill = {t: _mt_coord.optimize_in_process(_mt_coord.HeatPumpOptimizer(_wm_c._pipeline.reads.optimizer(_wm_record).model, _mt_replace(
        _wm_record.config, target_temp=t, comfort_temp_day=t, comfort_temp_night=t)), _wm_record.inputs).baseline_cost
        for t in (15.0, 16.0, 17.0, 20.0, 21.0, 22.0)}
finally:
    _mt_coord.dt_util.freeze(None)
R.check(
    "away or home, a what-if holds the live plan's mold floor: a card ask caps it at the target it asks for, a degree "
    "tile a degree from the configured one, and the cap tile and the fuse advisor at the configured one",
    _wm_got == dict.fromkeys(_WM_STATES, [21.0, 21.0, 18.0, 20.0, 22.0, 21.0, 21.0]),
    f"live, card cap, card 18, tile -1, tile +1, cap tile, advisor: {_wm_got}",
)
R.check("with the mold guard off no what-if made while away holds a mold floor", _wm_off == [None] * 7, f"{_wm_off}")
_wm_step = {t: [round(_wm_bill[t + d] - _wm_bill[t], 6) for d in (-1.0, 1.0)] for t in (16.0, 21.0)}
R.check(
    "a degree tile's money, the thermostat's bill for a degree, is the same at the setback as at the target the guard holds",
    np.allclose(_wm_step[16.0], _wm_step[21.0], atol=1e-3) and _wm_step[21.0][0] < -0.1 and _wm_step[21.0][1] > 0.1,
    f"one degree down and up, at 16 and at 21: {_wm_step}",
)

R.section("R12: what a kWh costs at a draw (pv.paid_price)")
from heatpump_optimizer import pv as _ms_pv  # noqa: E402
import numpy as _ms_np  # noqa: E402
R.check(
    "full, part and no cover price the covered share at export, either sign of the margin",
    [_ms_pv.paid_price(2.0, 0.5, 2.0, s) for s in (3.0, 1.0, 0.0, None)] == [0.5, 1.25, 2.0, 2.0]
    and _ms_pv.paid_price(-1.0, 0.5, 2.0, 1.0) == -0.25 and _ms_pv.covered_share(0.0, 1.0) == 0.0,
)
_ms_arr = _ms_pv.paid_price(_ms_np.array([2.0, float("nan"), 0.1]), 0.5, _ms_np.array([2.0, 2.0, 0.0]),
                            _ms_np.array([1.0, 0.0, 4.0]))
R.check(
    "it is elementwise, an uncovered price is itself and NaN stays NaN",
    _ms_arr[0] == 1.25 and bool(_ms_np.isnan(_ms_arr[1])) and _ms_arr[2] == 0.1,
    repr(_ms_arr),
)

R.section("R12: the pending snapshot carries the interval's prices and surplus")
from homeassistant.util import dt as _fh_dt  # noqa: E402
from plants import _ms_at, _ms_close, _ms_coord, _ms_hourly, _ms_mean, _ms_pending, _ms_t  # noqa: E402
_ms_c = _ms_coord(pv_enabled=True, pv_peak_kw=5.0, pv_export_price=0.5, grid_fee_mode="rules",
                  grid_fee_rules="09:55-23:00 = 0.4")
_ms_c._prices = [{"total": 1.0, "starts_at": _ms_at(1, 10, h).isoformat()} for h in (10, 11)]
_ms_c._pv_surplus = (_ms_at(1, 10, 10, 30), _ms_np.array([9.0, 0.7]))
_fh_dt.freeze(_ms_t)
try:
    _ms_c._record_accuracy()
finally:
    _fh_dt.freeze(None)
_ms_snap = _ms_c._pending_prediction
_ms_rows = _ms_snap.get("price_steps") or []
R.check(
    "rows run from now over quarter edges two hours on, fee piecewise, the unpublished hour unknown",
    len(_ms_rows) == 9 and _ms_rows[0][0] == _ms_t and _ms_rows[-1][0] >= _ms_at(1, 10, 12, 45)
    and _ms_rows[0][1] == 1.0 and _ms_close(_ms_rows[0][2], 0.2) and _ms_rows[1][2] == 0.4 and _ms_rows[-1][1] is None,
    repr(_ms_rows),
)
R.check(
    "it holds the surplus of the step containing now and the export price; PV off holds neither",
    ([r[4] for r in _ms_rows[:3]], _ms_snap.get("pv_export_price")) == ([0.7, None, None], 0.5)
    and _ms_pv.step_snapshot([(_ms_t,)], _ms_c._pv_surplus, _ms_pv.PVConfig())["price_steps"][0][1] is None,
    repr(_ms_rows[:3]),
)
_ms_c = _ms_coord()
_ms_c._measured_power = 2.0
_ms_c._pending_prediction = _ms_pending(_ms_t, _ms_hourly, power=4.0, pv_surplus_kw=1.0, pv_export_price=0.0,
                                       predicted_temp=None, outdoor=None)
_fh_dt.freeze(_ms_at(1, 10, 11, 20))
try:
    _ms_c._record_accuracy()
finally:
    _fh_dt.freeze(None)
_ms_smp = _ms_c._accuracy.samples[-1]
R.check(
    "predicted and actual cost take the interval's mean price at each one's own draw",
    _ms_close(_ms_smp.predicted_cost, 4.0 * 0.5 * (_ms_mean + 0.2) * 0.75)
    and _ms_close(_ms_smp.actual_cost, 2.0 * 0.5 * (_ms_mean + 0.2) * 0.5),
    repr((_ms_smp.predicted_cost, _ms_smp.actual_cost)),
)

R.section("R12: a wholly covered month settles no contract on a float residue")
_ms_c = _ms_coord(contract_fixed_price=1.0)
for _ms_name, _ms_kwh in (("spot", 0.1), ("spot", 0.2), ("surplus_covered", 0.3)):
    _ms_c._ledger.add(_ms_t, _ms_name, kwh=_ms_kwh, sek=_ms_kwh * 0.5)
_ms_c._ledger.observe_meta_mean(_ms_t, "spot_price", 1.0)
_ms_cmp = _ms_c._contract_comparison("2026-01")
R.check(
    "no load profile value and no cheapest contract",
    _ms_cmp["kwh"] == 0.0 and "load_profile_value_per_kwh" not in _ms_cmp and "cheapest" not in _ms_cmp,
    repr(_ms_cmp),
)
from heatpump_optimizer import ledger as _ms_l  # noqa: E402

_ms_why = {why: dict(_ms_l.explain_metered(1.0, 0.0, space_reason=why, dhw_reason=None, covered=0.5))
           for why in ("cheap_price", _ms_l.REASON_SOLAR_SURPLUS)}
R.check(
    "half covered by the sun, a kWh bought for its price keeps that reason whole; only a solar one is split",
    _ms_why == {"cheap_price": {"cheap_price": 1.0},
                _ms_l.REASON_SOLAR_SURPLUS: {_ms_l.REASON_SOLAR_SURPLUS: 0.5, _ms_l.REASON_SCHEDULED: 0.5}},
    repr(_ms_why),
)


def _ms_surplus_in(minutes, enabled=True):
    """The surplus ``minutes`` into a series of two quarters, 3 and 1 kW, or the error it raised."""
    try:
        return _ms_pv.surplus_at((_ms_at(1, 10, 10), _ms_np.array([3.0, 1.0])), _ms_at(1, 10, 10, minutes), _ms_pv.PVConfig(enabled=enabled))
    except IndexError as err:
        return err


_ms_read = [_ms_surplus_in(m) for m in (0, 15, 29, 30)]
R.check("a surplus series ends with its last quarter: the step behind it has none", _ms_read == [3.0, 1.0, 1.0, None], repr(_ms_read))
R.check("with PV switched off a series still held gives no surplus", _ms_surplus_in(0, enabled=False) is None)
R.check(
    "a surplus series with no start gives no surplus",
    _ms_pv.surplus_at((None, _ms_np.array([3.0])), _ms_t, _ms_pv.PVConfig(enabled=True)) is None,
)

R.section("R12 (D12): the settlement's conservation laws over the combination matrix")
from datetime import datetime as _ms_dt  # noqa: E402
from datetime import timezone as _ms_tz  # noqa: E402

from generality_matrix import TWO_ZONE_KEYS as _MX_TWO, generate_covering_array as _mx_pairs
from harness import FakeState as _MxState

from heatpump_optimizer import price_model as _mx_prices

# The full product is 5184 cells (tens of minutes), so it is pruned to the
# repository's pairwise covering array: every pair of levels meets in a cell.
_MX_AXES = {
    "source": ["tibber", "entity"], "fee": ["none", "fixed", "windows", "entity"],
    "pv": ["none", "part", "full"], "house": ["one_unvalved", "one_valved", "two_zone"],
    "water": ["none", "tank", "combi"], "second": ["none", "wood", "hybrid"],
    "meter": ["yes", "no"], "scenario": ["off", "on"], "baseline": ["yes", "no"],
}
_MX_CELLS = _mx_pairs(_MX_AXES)
_MX_T0, _MX_T1 = _ms_dt(2026, 1, 31, 23, 40, tzinfo=_ms_tz.utc), _ms_dt(2026, 2, 1, 0, 25, tzinfo=_ms_tz.utc)


def _mx_config(cell, flat):
    cfg = {"price_source": cell["source"], "price_entity": "sensor.price"}
    if cell["fee"] == "fixed":
        cfg.update(grid_fee_mode="rules", grid_fee_fixed=0.25)
    elif cell["fee"] == "windows":
        cfg.update(grid_fee_mode="rules", grid_fee_fixed=0.2,
                   grid_fee_rules="00:00-24:00 = 0.6" if flat else "00:00-06:00 = 0.6")
    elif cell["fee"] == "entity":
        cfg.update(grid_fee_mode="entity", grid_fee_entity="sensor.fee")
    if cell["pv"] != "none" and not flat:
        cfg.update(pv_enabled=True, pv_peak_kw=15.0, pv_export_price=0.5)
    if cell["house"] == "one_valved":
        cfg.update(mixing_valve_mode="smart_write", two_zone_mode="off")
    elif cell["house"] == "two_zone":
        cfg.update(_MX_TWO, two_zone_mode="on")
    cfg["dhw_enabled"] = cell["water"] != "none"
    if cell["water"] == "combi":
        cfg.update(combi_store="layered", dhw_combi_tank_type="custom")
    if cell["second"] == "wood":
        cfg.update(wood_furnace_enabled=True, wood_price_sek_m3=900.0, external_heat_detection_enabled=True)
    elif cell["second"] == "hybrid":
        cfg.update(hybrid_source_enabled=True, hybrid_source_cost=0.6)
    if cell["meter"] == "yes":
        cfg["heat_pump_power_entity"] = "sensor.hp_power"
    if cell["scenario"] == "on":
        cfg.update(scenario_savings_enabled=True, scenario_source="template", scenario_template="flat",
                   scenario_flat_price=2.0)
    return cfg


def _mx_published(source, t0, t1, p0, p1):
    rows = [(t0, p0), (t1, p1)]
    if source == "tibber":
        return _mx_prices.prices_from_tibber_payload({"data": {"viewer": {"homes": [{"currentSubscription": {
            "priceInfo": {"today": [{"total": v, "startsAt": t.isoformat()} for t, v in rows]}}}]}}})
    return _mx_prices.prices_from_entity_attributes(
        {"unit_of_measurement": "SEK/kWh", "raw_today": [{"start": t.isoformat(), "value": v} for t, v in rows]})


def _mx_coord(cell, flat):
    coord = _ms_coord(**_mx_config(cell, flat))
    coord.hass.states.set("sensor.fee", _MxState("0.3", attributes={"unit_of_measurement": "SEK/kWh"}))
    t0 = _MX_T0.replace(minute=0) if not flat else _ms_dt(2026, 1, 10, 10, tzinfo=_ms_tz.utc)
    coord._prices = _mx_published(cell["source"], t0, t0 + timedelta(hours=1), 1.0, 1.0 if flat else 2.0)
    if cell["pv"] != "none" and not flat:
        coord._pv_surplus = (_MX_T0.replace(minute=30), _ms_np.full(16, 0.8 if cell["pv"] == "part" else 10.0))
    coord._current_action = {"power": 1.5, "dhw_power": 0.0 if cell["water"] == "none" else 0.5,
                             "space_reason": "cheap_price", "dhw_reason": "dhw_preheat",
                             "baseline_kw": 3.0 if cell["baseline"] == "yes" else None}
    return coord


def _mx_drive(coord, cell, t0, t1, one_row=False):
    """Capture at ``t0`` and settle at ``t1``, both through ``_record_accuracy``."""
    coord._measured_power = None
    _fh_dt.freeze(t0)
    try:
        coord._record_accuracy()
        if one_row:
            coord._pending_prediction = {k: v for k, v in coord._pending_prediction.items() if k != "price_steps"}
        coord._measured_power = 2.4 if cell["meter"] == "yes" else None
        _fh_dt.freeze(t1)
        coord._record_accuracy()
    finally:
        _fh_dt.freeze(None)
    return coord


def _mx_broken(coord, cell):
    """The conservation laws ``coord``'s production totals break, by name."""
    broken, totals = [], coord._energy_totals
    months = {m: coord._ledger.months.get(m, {}).get("lines", {}) for m in ("2026-01", "2026-02")}

    def total(names, key, lines):
        return sum(lines.get(n, {}).get(key, 0.0) for n in names)

    def law(name, a, b):
        if abs(a - b) > 1e-9:
            broken.append((name, a, b))

    drawn_kw = 2.4 if cell["meter"] == "yes" else 1.5 + (0.0 if cell["water"] == "none" else 0.5)
    law("kWh", totals["total_energy_kwh"], drawn_kw * 0.75)
    law("channels kWh", totals["space_energy_kwh"] + totals["dhw_energy_kwh"], totals["total_energy_kwh"])
    law("channels cost", totals["space_cost"] + totals["dhw_cost"], totals["total_cost"])
    law("month costs", sum(total(("dhw", "space"), "sek", lines) for lines in months.values()), totals["total_cost"])
    for (month, lines), minutes in zip(months.items(), (20, 25)):
        law(f"{month} share", total(("dhw", "space"), "kwh", lines), drawn_kw * minutes / 60)
        law(f"{month} bill", total(_ms_l.BILLED_LINES, "sek", lines), total(("dhw", "space"), "sek", lines))
        reasons = [n for n in lines if n.startswith("reason:")]
        law(f"{month} reason kWh", total(reasons, "kwh", lines), total(("spot",), "kwh", lines))
        law(f"{month} reason sek", total(reasons, "sek", lines), total(("spot",), "sek", lines))
        if ("grid_fee" in lines) != (cell["fee"] != "none" and cell["pv"] != "full"):
            broken.append((f"{month} fee line", sorted(lines)))
        if ("surplus_covered" in lines) != (cell["pv"] != "none"):
            broken.append((f"{month} surplus memo", sorted(lines)))
        if cell["pv"] == "none":  # each month at its own price and fee: the cell did cross both steps
            price, fees = (1.0, 0.2) if month == "2026-01" else (2.0, 0.8)
            fee = {"none": 0.0, "fixed": 0.25, "windows": fees, "entity": 0.3}[cell["fee"]]
            law(f"{month} price", total(("spot",), "sek", lines), price * total(("spot",), "kwh", lines))
            law(f"{month} fee", total(("grid_fee",), "sek", lines), fee * total(("spot",), "kwh", lines))
        for name in ("savings_baseline", "savings_actual"):
            if (name in lines) != (cell["baseline"] == "yes"):
                broken.append((f"{month} {name}", sorted(lines)))
    return broken


_mx_bad, _mx_null, _mx_planted = [], [], []
for _mx_cell in _MX_CELLS:
    _mx_c = _mx_drive(_mx_coord(_mx_cell, False), _mx_cell, _MX_T0, _MX_T1)
    if _mx_found := _mx_broken(_mx_c, _mx_cell):
        _mx_bad.append((_mx_cell, _mx_found))
    if _mx_cell["fee"] != "none" and _mx_cell["pv"] != "full" and not _mx_planted:
        for _mx_month in _mx_c._ledger.months.values():
            _mx_month["lines"].pop("grid_fee", None)
        _mx_planted = _mx_broken(_mx_c, _mx_cell)
    _mx_at = _ms_dt(2026, 1, 10, 10, 0, tzinfo=_ms_tz.utc)
    _mx_a, _mx_b = (_mx_drive(_mx_coord(_mx_cell, True), _mx_cell, _mx_at, _mx_at + timedelta(minutes=45), one)
                    for one in (False, True))
    if (_mx_a._ledger.months != _mx_b._ledger.months or _mx_a._energy_totals != _mx_b._energy_totals
            or not _mx_a._energy_totals["total_cost"]):
        _mx_null.append((_mx_cell, _mx_a._ledger.months, _mx_b._ledger.months))
R.check(
    f"matrix: {len(_MX_CELLS)} pairwise cells keep kWh, cost, bill, reason, month-share and savings laws",
    not _mx_bad, f"{len(_mx_bad)} broken, first {_mx_bad[:1]}",
)
R.check(
    "matrix null control: flat price and fee, no PV, one month book what a one-row pending books, bit for bit",
    not _mx_null, f"{len(_mx_null)} differ, first {_mx_null[:1]}",
)
R.check(
    "matrix planted fault: a cell whose fee lines are dropped breaks the bill law",
    any(name.endswith("bill") for name, *_ in _mx_planted), repr(_mx_planted),
)

R.section("scenario_savings: cutoffs, spreading and backfill gates (#4700)")
from plants import _m47_try  # noqa: E402


def _m47_scenario_savings() -> None:
    from heatpump_optimizer import const as c, scenario_savings as ss
    from heatpump_optimizer.entry_config import EntryConfig
    from heatpump_optimizer.grid_fee import GridFeeSchedule
    from heatpump_optimizer.ledger import SETTLED_HOURS_META, MonthlyLedger
    from heatpump_optimizer.optimizer import OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters

    utc = timezone.utc
    now = datetime(2026, 12, 14, 10, 15, tzinfo=utc)
    flat = EntryConfig.from_mapping({c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_SCENARIO_FLAT_PRICE: 2.0})
    basis = ss.scenario_basis(flat)
    ctx = ss.BackfillContext(flat, GridFeeSchedule(), OptimizationConfig(), ThermalModel(ThermalParameters()),
                             1.0, 0.0, "SEK")

    def month(mon, **metas):
        """A ledger holding one month with the given meta sums."""
        led = MonthlyLedger()
        stamp = datetime(2026, mon, 1, 12, tzinfo=utc)
        led._month(f"2026-{mon:02d}")
        for name, value in metas.items():
            led.observe_meta_mean(stamp, name, value)
        return led, stamp

    hour = ss.utc_hour_floor(now).timestamp()
    stored = now - timedelta(days=2)
    led, _ = month(12, **{ss.SCENARIO_LIVE_START_META: stored.timestamp()})
    orphan = _m47_try(lambda: ss.prepare_open_month(led, flat, now)[1])
    led, _ = month(12, **{ss.SCENARIO_BASIS_META: basis})
    unstarted = _m47_try(lambda: ss.prepare_open_month(led, flat, now)[1])
    R.check("the open month keeps a stored cutoff only when its basis is stored with it",
            (orphan, unstarted) == (hour, hour), f"no basis={orphan!r} no start={unstarted!r}")

    external = EntryConfig.from_mapping({
        c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_SCENARIO_SOURCE: c.SCENARIO_SOURCE_EXTERNAL,
        c.CONF_SCENARIO_FLAT_PRICE: 7.0})
    rate = ss._hourly_total_rate(ctx._replace(cfg=external), {"scenario_price": {0: 3.0}}, 0, now)
    R.check("an entity-priced scenario books the entity's hourly price, never the flat template's",
            rate == 3.0, repr(rate))

    led, stamp = month(12)
    led.add(stamp, "space", kwh=10.0, sek=0.0)
    led.add(stamp, "dhw", kwh=5.0, sek=0.0)
    weights = ss._thermostat_dhw_weights(led, "2026-12", [(1.0, 1.0, 1.0), (1.0, 1.0, 3.0)])
    R.check("hot water energy is spread flat over covered hours, in proportion to space heating",
            weights == [2.0, 4.0], repr(weights))

    def spread(e_kwh, cov_hours, pre):
        led, stamp = month(11)
        out = _m47_try(lambda: ss._apply_backfilled_totals(
            led, stamp, "2026-11", [(1.0, e_kwh, 1.0), (1.0, e_kwh, 1.0)], cov_hours, pre, [{"kwh": 0.0, "sek": 0.0}] * 3))
        return out, [led.line("2026-11", name)["kwh"]
                     for name in (ss.SCENARIO_BASELINE_LINE, ss.SCENARIO_ACTUAL_LINE, ss.SCENARIO_COMFORT_LINE)]

    got = spread(1.0, 0.0, (0.0, 0.0, 0.0))
    R.check("no covered hour and nothing to spread books zero energy without dividing",
            got == (None, [0.0, 0.0, 0.0]), repr(got))
    got = spread(0.0, 2.0, (4.0, 6.0, 0.0))
    R.check("measured energy with every covered hour at zero books no actual energy, and the baseline whole",
            got == (None, [4.0, 0.0, 0.0]), repr(got))

    led, stamp = month(11)
    led.add(stamp, "savings_baseline", kwh=12.0, sek=0.0)
    led.add(stamp, ss.SCENARIO_BASELINE_LINE, kwh=5.0, sek=0.0)
    pre = ss._pre_cutoff_context(led, "2026-11", led.months["2026-11"], basis, "2026-12")[3]
    R.check("a closed month's earlier scenario line is not subtracted from what is still to backfill",
            pre[0] == 12.0, repr(pre))

    led, _ = month(12, **{ss.SCENARIO_BASIS_META: basis, SETTLED_HOURS_META: 10.0,
                          ss.SCENARIO_HOURS_META: 2.0, ss.SCENARIO_ELIGIBLE_HOURS_META: 6.0})
    spread_h = ss._pre_cutoff_context(led, "2026-12", led.months["2026-12"], basis, "2026-12")[2]
    R.check("the hours left to backfill are the settled ones less the larger of the live and eligible hours",
            spread_h == 4.0, repr(spread_h))

    def single(mon, settled, cutoff, savings_actual=0.0):
        led, stamp = month(mon, **{SETTLED_HOURS_META: settled})
        led.add(stamp, "savings_baseline", kwh=10.0, sek=10.0)
        led.add(stamp, "savings_actual", kwh=savings_actual, sek=savings_actual)
        start = datetime(2026, mon, 1, tzinfo=utc)
        stamps = [int((start + timedelta(hours=h)).timestamp()) for h in range(24)]
        hourly = {"actual_kwh": dict.fromkeys(stamps, 1.0), "outdoor_temp": dict.fromkeys(stamps, 0.0)}
        key = f"2026-{mon:02d}"
        out = _m47_try(lambda: ss._backfill_single_month(
            led, key, basis, "2026-12", cutoff, ctx, hourly, utc, 0.25))
        return out, {name: led.meta_mean(key, name) for name in
                     (ss.SCENARIO_HOURS_META, ss.SCENARIO_LIVE_START_META, ss.SCENARIO_ELIGIBLE_HOURS_META)}, led, key

    cut = datetime(2026, 12, 1, 5, tzinfo=utc)
    out, metas, _, _ = single(12, 100.0, cut)
    R.check("the open month backfills only the hours before its cutoff and starts live accounting there",
            out is None and metas == {ss.SCENARIO_HOURS_META: 5.0, ss.SCENARIO_LIVE_START_META: cut.timestamp(),
                                      ss.SCENARIO_ELIGIBLE_HOURS_META: 100.0}, f"{out} {metas}")
    out, metas, _, _ = single(11, 100.0, cut)
    R.check("a closed month gets no live start and no eligible hours from its backfill",
            out is None and metas[ss.SCENARIO_LIVE_START_META] is None
            and metas[ss.SCENARIO_ELIGIBLE_HOURS_META] is None, f"{out} {metas}")
    out, metas, led, key = single(12, 0.0, cut, savings_actual=3.0)
    booked = sorted(n for n in led.months[key]["lines"] if n.startswith("scenario_"))
    R.check("a month with hourly data but no settled hour books no scenario line, hours or eligible hours",
            out is None and booked == [] and metas[ss.SCENARIO_HOURS_META] is None
            and metas[ss.SCENARIO_ELIGIBLE_HOURS_META] is None, f"{out} {booked} {metas}")

    led, stamp = month(11)
    led.add(stamp, "space", kwh=1.0, sek=1.0)
    led.add(datetime(2026, 10, 1, 12, tzinfo=utc), "savings_baseline", kwh=1.0, sek=1.0)
    led.observe_meta_mean(datetime(2026, 10, 1, 12, tzinfo=utc), ss.SCENARIO_BACKFILL_BASIS_META, basis)
    before = str(led.months)
    cutoffs = {f"2026-{m:02d}": now for m in (9, 10, 11)}
    out = _m47_try(lambda: ss.backfill_from_hourly(led, ctx, {}, cutoffs, now))
    R.check("the hourly backfill leaves alone a month that is missing, has no savings baseline, or is already done",
            out == "ok" and str(led.months) == before, f"{out} {led.months}")


_m47_scenario_savings()

R.section("One solve repeats neither a descent nor a COP column (D9-s1-01, D9-s1-02)")
# Within one solve, a descent with the same inputs runs once, and a
# store temperature's COP column is computed once. Priced starts and stops with hot water repeat both.
import pickle as _ro_pickle  # noqa: E402

_RO_PARAMS = _SA_TP(dhw_enabled=True, **_SA_MOD)


def _ro_solve(opt, level=0.2):
    n = opt.config.n_steps
    state = _sa_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0)
    return opt.optimize(inputs=solve_inputs(
        initial_state=state, prices=level + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
        outdoor_temps=np.full(n, 0.0), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc)))


def _ro_opt():
    return _sa_om.HeatPumpOptimizer(
        _sa_om.ThermalModel(_RO_PARAMS), _sa_dc.replace(_sa_dsc, clamp_planned_levels=True))


def _ro_counted(remember):
    """One solve: its plans, the reusable runs asked and their distinct inputs, the runs scipy made,
    with ``remember`` off, the memo forgets before each lookup."""
    asked, made = [], []
    run, once, scipy_run = _sa_om._lbfgsb_run, _sa_om._run_once, _sa_om._scoped_minimize

    def lbfgsb(objective, batch, x0, bounds, args, maxiter, memo=None, cap=None):
        if memo is not None and batch is not None:
            asked.append((batch.func, _ro_pickle.dumps((batch.keywords, x0, bounds, args, maxiter))))
        return run(objective, batch, x0, bounds, args, maxiter, memo, cap)

    def forget_run(minimize, batch, *a, **k):
        if batch is not None and not remember:
            once.__globals__["_DESCENTS_RUN"].clear()
        return once(minimize, batch, *a, **k)

    def counted_min(*a, **k):
        made.append(1)
        return scipy_run(*a, **k)

    with _sa_mk.patch.object(_sa_om, "_lbfgsb_run", lbfgsb), _sa_mk.patch.object(_sa_om, "_run_once", forget_run), \
            _sa_mk.patch.object(_sa_om, "_scoped_minimize", counted_min):
        r = _ro_solve(_ro_opt())
    plans = (np.asarray(r.power_schedule), np.asarray(r.dhw_power_schedule))
    return plans, len(asked), len(set(asked)), len(made)


_ro_on, _ro_off = _ro_counted(True), _ro_counted(False)
# The runs that move a start pass no memo and are never reused; with none here, scipy's count is the lookups'.
R.check(
    "one solve runs each distinct descent once (D9-s1-01)",
    _ro_on[3] == _ro_on[2] < _ro_on[1] and _ro_off[3] == _ro_off[1] == _ro_on[1] and all(map(np.array_equal, _ro_on[0], _ro_off[0])),
    f"asked={_ro_on[1]} distinct={_ro_on[2]} run={_ro_on[3]}; forgetting: asked={_ro_off[1]} run={_ro_off[3]}",
)
_ro_reused = _ro_opt()
_ro_first, _ro_second, _ro_fresh = _ro_solve(_ro_reused), _ro_solve(_ro_reused, 0.9), _ro_solve(_ro_opt(), 0.9)
R.check(
    "no descent crosses a solve: a second solve at other prices is a fresh optimizer's (D9-s1-01)",
    all(np.array_equal(getattr(_ro_second, f), getattr(_ro_fresh, f)) for f in ("power_schedule", "dhw_power_schedule"))
    and not np.array_equal(_ro_first.power_schedule, _ro_second.power_schedule),
)

R.section("#4724: away's unknown state, calendar return time and local comfort")
import asyncio  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from zoneinfo import ZoneInfo as _AwZone  # noqa: E402

from homeassistant.util import dt as _wp_dt  # noqa: E402

from heatpump_optimizer import away as _ec_away  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402

_aw_none = {e: _ec_away.interpret_presence(None, e) for e in ("person.a", "device_tracker.b")}
R.check(
    "#4724: a person or device tracker with no state reads unknown, never away",
    _aw_none == {"person.a": None, "device_tracker.b": None}, str(_aw_none),
)


async def _aw_recovery(_target):
    return 1.0


def _aw_return(attributes):
    """The return time ``resolve`` takes from a calendar's attributes."""
    state = asyncio.run(_ec_away.resolve(
        _ec_away.AwayConfig(presence_entity="calendar.trip"),
        now=datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc), presence_raw="on",
        presence_attributes=attributes, return_raw=None, comfort_temp=21.0,
        estimate_recovery=_aw_recovery))
    return None if state.return_time is None else state.return_time.day


_aw_days = {key: f"2026-01-{day}T08:00:00+00:00"
            for key, day in (("end_time", 14), ("end", 15), ("next_event_end", 16))}
_aw_rows = {
    "all parse": _aw_return(_aw_days),
    "first unparseable": _aw_return({**_aw_days, "end_time": "soon"}),
    "only the last": _aw_return({"next_event_end": _aw_days["next_event_end"]}),
    "later unparseable": _aw_return({**_aw_days, "end": "soon", "next_event_end": "soon"}),
}
R.check(
    "#4724: a calendar's return time is the first of end_time, end and next_event_end "
    "that parses; a later key never overrides it",
    _aw_rows == {"all parse": 14, "first unparseable": 15, "only the last": 16, "later unparseable": 14},
    str(_aw_rows),
)


def _aw_comfort(zone):
    """The comfort in force at a 06:30Z return, with the home in ``zone``."""
    saved = _wp_dt.DEFAULT_TIME_ZONE
    _wp_dt.DEFAULT_TIME_ZONE = zone
    try:
        when = datetime(2026, 1, 14, 6, 30, tzinfo=timezone.utc)
        return _ec_away.comfort_lookup(
            OptimizationConfig(comfort_temp_day=21.0, comfort_temp_night=19.5, day_start_hour=7),
            None, None, when)(when)
    finally:
        _wp_dt.DEFAULT_TIME_ZONE = saved


_aw_sthlm, _aw_utc = _aw_comfort(_AwZone("Europe/Stockholm")), _aw_comfort(timezone.utc)
R.check(
    "#4724: comfort at a return is read on the home's clock: 06:30Z is day comfort in Stockholm",
    _aw_sthlm == 21.0, f"{_aw_sthlm}",
)
R.check("#4724 null control: with the home in UTC the same instant reads the night comfort",
        _aw_utc == 19.5, f"{_aw_utc}")



R.section("R12-SEAM-actuation-feedback: the booked level is the level delivered")
# D16-k2-8 and D3-k3-4: the frequency between two evidenced mids, and the frequency map's first folds.
_bl_map = FrequencyMap()
for _ in range(FREQ_MIN_SAMPLES):
    _bl_map.observe(45.0, 2.0, 20.0, 120.0)
    _bl_map.observe(95.0, 6.0, 20.0, 120.0)
_bl_hz = [_bl_map.recommend(kw, 20.0, 120.0) for kw in (4.0, 3.0, 6.0, 2.0, 1.0, 6.1)]
R.check(
    "between two evidenced mids the frequency is their linear crossing (#4405); null control: at a mid, and below "
    "the lowest, that mid, and above the highest the entity's maximum",
    _bl_hz == [70.0, 57.5, 95.0, 45.0, 45.0, 120.0],
    f"{_bl_hz}",
)
_bl_fold, _bl_seen = FrequencyMap(), []
for _kw in (1.0, 2.0, 3.0, 4.0, 5.0, 6.0):
    _bl_fold.observe(50.0, _kw, 0.0, 100.0)
    _bl_seen.append(next(iter(_bl_fold.buckets.values()))[0])
R.check(
    "a frequency bucket's first five folds are a plain mean and the sixth is its first weighted one (#4728)",
    FREQ_MIN_SAMPLES == 5 and all(abs(a - b) < 1e-12 for a, b in zip(_bl_seen, (0.02, 0.03, 0.04, 0.05, 0.06)))
    and 0.06 < _bl_seen[5] < 0.07 - 1e-4,
    f"{_bl_seen}",
)


_bl_run = [0.0, 2.0, 2.0, 0.0, 2.0]
R.check(
    "a dropped run is zero from the step served to its end, and a later run stays",
    _bl_start.without_run(_bl_run, 1) == [0.0, 0.0, 0.0, 0.0, 2.0] and _bl_start.without_run(_bl_run, 2) == [0.0, 2.0, 0.0, 0.0, 2.0]
    and _bl_start.without_run(_bl_run, 4) == [0.0, 2.0, 2.0, 0.0, 0.0] and _bl_start.without_run([0.5, 0.5], 0) == [0.0, 0.0],
)
_bl_mid = FrequencyMap()
for _ in range(FREQ_MIN_SAMPLES):
    _bl_mid.observe(10.0, 1.0, 0.0, 33.3)
R.check("the frequency at an evidenced mid is on one decimal", _bl_mid.recommend(0.5, 0.0, 33.3) in (8.3, 11.7), f"{_bl_mid.recommend(0.5, 0.0, 33.3)}")

R.section("R12-SEAM-plant-shape-F: the solved plan, its repair and the published store stop at the pump's outlet")
from dataclasses import replace  # noqa: E402
from datetime import datetime as _pf_dt  # noqa: E402
import logging as _pf_log  # noqa: E402
import plant_cells as _pf_pc  # noqa: E402
from plant_cells import cell_plant as _pf_plant, cell_state as _pf_state  # noqa: E402
from profiles import solve_inputs as _pf_inputs  # noqa: E402
from heatpump_optimizer import battery as _pf_battery, thermal_model as _pf_tm  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner as _PfPlanner  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _PfOpt, OptimizationConfig as _PfCfg  # noqa: E402

_PF_OUTLET = 55.0
_pf_wp = _pf_plant("wood coil, 100 L wood tank", _pf_pc.TWO_TANK)
_pf_model = _pf_tm.ThermalModel(_pf_wp)
_pf_dp = _PfPlanner(_pf_model, _PfCfg())
_pf_pl = [(float(_pf_dp._dhw_planner_draws(np.array([15.0]), np.array([55.0]), dt)[0]), _pf_model.apply_dhw_coil(_pf_state(45.0, 55.0), 15.0, t, dt))
          for dt in (0.25, 1.0) for t in (25.0, 40.0, 55.0)]
R.check("D2-s1-04: the planner credits what the walk's coil gives at the mixed-use temperature or above, never more below it",
        all(plan >= walk - 1e-9 for plan, walk in _pf_pl)
        and all(abs(_pf_pl[i][0] - _pf_pl[i][1]) < 1e-9 for i in (1, 2, 4, 5)), f"{_pf_pl}")

# The plan's own ceilings read the same bound.
_pf_cm = _pf_plant("pump outlet 55 C", buffer_max_temp=70.0)
R.check("D2-s2-04: the charge ceiling is the lower of the rating and the outlet, the settlement never pays above it and the published store ends there",
        (_pf_cm.buffer_charge_max_c, replace(_pf_cm, pump_max_outlet_c=None).buffer_charge_max_c,
         replace(_pf_cm, pump_max_outlet_c=80.0).buffer_charge_max_c) == (55.0, 70.0, 70.0)
        and _PfOpt(_pf_tm.ThermalModel(_pf_cm), _PfCfg())._buffer_charge_ceiling(15.0) <= _PF_OUTLET
        and _PfOpt(_pf_tm.ThermalModel(replace(_pf_cm, pump_max_outlet_c=None)), _PfCfg())._buffer_charge_ceiling(15.0)
        > _PF_OUTLET
        and [next(x for x in _pf_battery.build(p, _pf_state(40.0), comfort_min=20.0, comfort_max=23.0, dhw_min=40.0, dhw_max=60.0,
                                               cop=3.0).components if x.name == "buffer_tank").max_temperature
             for p in (_pf_cm, replace(_pf_cm, pump_max_outlet_c=None))] == [55.0, 70.0])


# The solved plan, end to end, on the combi cell, the tank cell and the small-tank coil cell.
def _pf_solve(p, wood_c=None):
    n = 48
    opt = _PfOpt(_pf_tm.ThermalModel(p), _PfCfg(horizon_hours=12, time_step_minutes=15, target_temp=21.0, min_temp=20.7, max_temp=21.3))
    return opt, opt.optimize(inputs=_pf_inputs(
        initial_state=_pf_state(50.0, wood_c), prices=np.where(np.arange(n) < 16, 0.1, 20.0), outdoor_temps=np.full(n, 0.0),
        wind_speeds=np.zeros(n), precipitation=np.zeros(n), solar_radiation=np.zeros(n), start_time=_pf_dt(2026, 1, 15)))


_pf_sv = {(cell, ceil): _pf_solve(_pf_plant(cell, buffer_tank_volume=200.0 if "combi" in cell else 300.0, buffer_max_temp=70.0, pump_max_outlet_c=ceil,
                                             heat_loss_coefficient=0.2, dhw_setpoint=65.0 if "combi" in cell else 55.0))[1]
          for cell in ("pump outlet 55 C", "pump outlet 55 C, combi") for ceil in (_PF_OUTLET, None)}
_pf_pk = {k: float(np.max(r.buffer_temp_trajectory)) for k, r in _pf_sv.items()}
# The combi store's own user limit, 65 C, lies over the outlet here, so it is the outlet that stops it.
R.check("the solved plan charges the tank and the combi store up to the outlet and no further; null: none entered, past it",
        all(v <= _PF_OUTLET + 1e-6 if c else v > _PF_OUTLET + 0.5 for (_, c), v in _pf_pk.items()), f"{_pf_pk}")

# The coil's re-plan against the solved wood walk runs: its pass logs and drops any error it meets.
_pf_skips = []
_pf_h = _pf_log.Handler()
_pf_h.emit = lambda rec: _pf_skips.append(rec.getMessage())
_pf_lg = _pf_log.getLogger("heatpump_optimizer.optimizer")
_pf_lv = _pf_lg.level
_pf_lg.addHandler(_pf_h)
_pf_lg.setLevel(_pf_log.DEBUG)
_pf_due = []
_pf_pd_real = _PfPlanner._dhw_planner_draws
_PfPlanner._dhw_planner_draws = lambda self, *a: (_pf_due.append(sys._getframe(1).f_code.co_name), _pf_pd_real(self, *a))[1]
try:
    _pf_solve(_pf_wp, 70.0)
finally:
    _PfPlanner._dhw_planner_draws = _pf_pd_real
    _pf_lg.removeHandler(_pf_h)
    _pf_lg.setLevel(_pf_lv)
R.check("D2-s1-04: the coil cell's solve re-plans hot water at the bounded credit, no pass skipped",
        "_co_optimize" in _pf_due and not [m for m in _pf_skips if "skipped" in m], f"{set(_pf_due)} {_pf_skips[-2:]}")
# The repair cuts a refusing step to what still fills the tank to the outlet, at the COP of a tank there, not at the rating.
_pf_rp = _pf_plant("pump outlet 55 C", buffer_tank_volume=300.0, buffer_max_temp=70.0)
_pf_ro, _pf_rr = _pf_solve(_pf_rp)
_pf_rs = replace(_pf_state(54.0), slab_temperature=45.0)
_pf_rx = _pf_tm.WeatherSeries(outdoor_temps=np.zeros(1))
_pf_rk = np.full(1, 5.0)
_pf_rc = _pf_ro._tighten_buffer_caps(_pf_rx, _pf_rs, replace(_pf_rr, power_schedule=np.full(1, 5.0)), _pf_rk, 0.25)
_pf_re = _pf_ro.model.simulate_trajectory(_pf_rs, _pf_rk, _pf_rx)
R.check("D2-s2-04: the ceiling repair cuts a refusing step to the power that just fills the tank to the outlet",
        _pf_rc and 0.0 < _pf_rk[0] < 5.0 and abs(float(_pf_re[4][-1]) - _PF_OUTLET) < 0.1, f"{_pf_rk} {float(_pf_re[4][-1])}")

R.section("Away: a return time is read on the home's own clock")

from zoneinfo import ZoneInfo as _az_zone  # noqa: E402

from heatpump_optimizer import away as _az_away  # noqa: E402

_az_opt = _DspCfg(comfort_temp_day=21.0, comfort_temp_night=19.5, day_start_hour=7, day_end_hour=22)
_az_return = datetime(2026, 1, 14, 6, 30, tzinfo=UTC)


def _az_target(zone):
    """The comfort target at 06:30Z with the home in ``zone``; the stub's zone is restored."""
    was = _sa_dt.DEFAULT_TIME_ZONE
    _sa_dt.DEFAULT_TIME_ZONE = zone
    try:
        return _az_away.comfort_lookup(_az_opt, FakeHass(), None, _az_return)(_az_return)
    finally:
        _sa_dt.DEFAULT_TIME_ZONE = was


_az_read = (_az_target(_az_zone("Europe/Stockholm")), _az_target(_sa_dt.DEFAULT_TIME_ZONE))
R.check("a return at 06:30Z to a home in Stockholm, 07:30 there, gets the day comfort; in UTC it is still night",
        _az_read == (21.0, 19.5), f"{_az_read}")

R.section("D15-F4: the duty ledger's idle step is inside the pump-duty store's declaration")
from datetime import datetime as _id_dt, timedelta as _id_td, timezone as _id_tz  # noqa: E402
from types import SimpleNamespace as _id_ns  # noqa: E402

from heatpump_optimizer import duty_ledger as _id_dl, store as _id_store  # noqa: E402
from heatpump_optimizer.arbiter_record import ArbiterState as _id_State  # noqa: E402
from heatpump_optimizer.plan_step import PLAN_STEP_MINUTES as _id_STEP  # noqa: E402


def _id_off(duty):
    """The paths off the declaration in a row ``duty_ledger.observe`` closed for a step planned ``duty``."""
    held, inp = _id_State(), _id_ns(state=_id_ns(dhw_temperature=45.0), plan=object())
    for n in range(2):
        closed = _id_dl.observe(held, inp, duty, _id_dt(2026, 1, 5, 6, tzinfo=_id_tz.utc) + n * _id_td(minutes=_id_STEP),
                                ran=False, dhw_mode=False, dhw_echo=False, start_below=None, faulted=False)
    return closed["planned"], _id_store.off_domain("heatpump_optimizer_e_pump_duty", {"log": [closed]})


_id_got = {duty: _id_off(duty) for duty in ("idle", "dhw", "space", "both", None, "cooling")}
R.check("a closed row planned idle names no path off the store's declaration",
        _id_got["idle"] == ("idle", []), f"{_id_got['idle']}")
R.check("... null control: dhw, space, both and no plan are inside too, and an undeclared duty stays outside",
        all(_id_got[d] == (d, []) for d in ("dhw", "space", "both", None))
        and _id_got["cooling"] == ("cooling", ["log/0/planned"]), f"{_id_got}")

R.section("A learner replay Home Assistant's stop broke is no fault")
import asyncio as _rs_asyncio  # noqa: E402
import logging as _rs_logging  # noqa: E402
from datetime import datetime as _rs_dt, timedelta as _rs_td, timezone as _rs_tz  # noqa: E402
from unittest import mock as _rs_mock  # noqa: E402

from harness import FakeEntry as _rs_Entry  # noqa: E402

from heatpump_optimizer import coordinator as _rs_cm, solve_gate as _rs_sg  # noqa: E402
from heatpump_optimizer.worker_pipe import ProcessWorkerUnavailable as _rs_Unavailable  # noqa: E402


def _rs_warnings(stopping):
    """What ``_replay_interval`` answers, and the WARNING records, when the worker's pipe is closed under it."""
    coord, records = Coord(FakeHass(), _rs_Entry(data={})), []
    coord.hass.data[_rs_sg.WORKER_STOPPING] = stopping
    start = _rs_dt(2026, 1, 5, 6, tzinfo=_rs_tz.utc)
    interval = LEARNERS_CODE.FabricInterval(coord._ctx._current_state, start, start + _rs_td(minutes=30), 0.5, 1.0)

    async def _dead(*_a):  # the worker, and without the mark the executor it degrades to
        raise _rs_Unavailable("process worker exited rc=None: write to closed file")
    coord.hass.async_add_executor_job = _dead

    handler = _rs_logging.Handler(_rs_logging.WARNING)
    handler.emit = lambda record: records.append(record.getMessage())
    _rs_logging.getLogger("heatpump_optimizer").addHandler(handler)
    try:
        with _rs_mock.patch.object(_rs_cm, "_await_process", _dead):
            got = [_rs_asyncio.run(learners_of(coord)._replay_interval(interval, "House", None)) for _ in range(2)]
    finally:
        _rs_logging.getLogger("heatpump_optimizer").removeHandler(handler)
    return got, records


_rs_stop, _rs_run = _rs_warnings(True), _rs_warnings(False)
R.check("with the stop's mark set a replay the closed pipe broke logs nothing", _rs_stop == ([None, None], []), f"{_rs_stop}")
R.check("... null control: without the mark the same failure warns once over two replays",
        _rs_run == ([None, None], ["House learning simulation failed: process worker exited rc=None: write to closed file"]),
        f"{_rs_run}")

R.section("R12-MOVE-M2: the solved half of the payload is built outside the coordinator")
import os as _pub_os  # noqa: E402
import subprocess as _pub_sub  # noqa: E402
from dataclasses import replace as _pub_with  # noqa: E402
from datetime import datetime as _pub_dt, timedelta as _pub_td, timezone as _pub_tz  # noqa: E402
from heatpump_optimizer import published_plan as _pub  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult as _PubResult  # noqa: E402

# Three 0.3 h steps, two zones. The 0.7 kW surplus covers part of step 0 at an export price of 0. Several per-step lists stop early; every number has more decimals than its row shows.
_pub_t = [_pub_dt(2026, 1, 10, tzinfo=_pub_tz.utc) + _pub_td(hours=0.3 * i) for i in range(4)]
_pub_iso = [t.isoformat() for t in _pub_t]
_pub_res = _PubResult(
    timestamps=_pub_t[:3], power_schedule=[1.236, 0.0, 2.0], dhw_power_schedule=[0.0, 1.561, 0.0], prices=[1.0, 2.002, 3.0],
    outdoor_temps=[-1.234, -2.0, -3.0], room_temp_trajectory=[20.0, 21.111, 21.222, 21.333], slab_temp_trajectory=[22.0] * 4,
    upper_temp_trajectory=[1.0, 19.111, 19.222, 19.333], lower_temp_trajectory=[2.0, 18.111, 18.222, 18.333],
    dhw_temp_trajectory=[50.0, 51.234, 52.346], optimal_setpoints=[20.5, 21.5, 22.5], displace_schedule=[0.5, 0.25],
    space_reasons=["cheap_price"], dhw_reasons=[None, "dhw_window"], price_known=[True, False], pv_surplus=[0.7],
    space_cop=[4.0, 2.0, 3.0], dhw_cop=[2.0, 2.0, 2.0], solar_gain_trajectory=[], valve_target_schedule=[38.04, 41.26, 39.0],
    predicted_cost=1.5, baseline_cost=2.5, predicted_savings=1.0, savings_percentage=40.0, status="optimal",
    predictive_info={"a": np.array([1.5]), "b": (np.int64(2), np.float32(0.5)), "c": {"d": "x"}},
)
_pub_coord = _t2_coord(two_zone_mode="on")
_pub_coord._opt_config.time_step_minutes, _pub_acc = 18, _pub_coord._dhw_accuracy
for _pub_lead, _pub_err in ((0.3, 0.4), (0.6, 0.904), (0.9, 1.5)):
    _pub_acc.lead_sigma[_pub_lead], _pub_acc.lead_counts[_pub_lead] = _pub_err, 20
_pub_act = {"dhw_heating_active": True, "why_now": {"k": 1}}
_pub_args = dict(active=(True, False), params=_pub_coord._ctx._thermal_params, dt_hours=0.3, dhw_accuracy=_pub_acc,
                 source_field={"heat_source_price": 0.9})


def _pub_rows(keys, *rows, **every):
    return [dict(zip(keys.split(), row, strict=True), **every) for row in rows]


def _pub_slot(first, last, power, energy, price, cost, *why):
    slot = {"start": _pub_iso[first], "end": _pub_iso[last], "duration_hours": 0.3, "avg_power_kw": power,
            "energy_kwh": energy, "avg_price": price, "cost": cost}
    return slot | ({"reason": why[0], "reasons": list(why)} if why else {})


_pub_want = {
    "predicted_cost": 1.5, "baseline_cost": 2.5, "predicted_savings": 1.0, "savings_percentage": 40.0,
    "deferred_energy_cost": 0.0, "optimization_status": "optimal", "solve_time_ms": 0.0, "dhw_heating_cost": 0.0,
    "plan_shortened": False, "plan_shortened_refused": None,
    "dhw_heating_active": True, "projected_peak_kw": 0.0, "projected_peak_cost": 0.0, "compressor_starts": 0,
    "pv_self_consumed_kwh": 0.0, "plan_price_known": [True, False], "why_now": {"k": 1},
    "predictive_info": {"a": [1.5], "b": [2, 0.5], "c": {"d": "x"}},
    "dhw_schedule": _pub_rows("time dhw_power dhw_temp", (_pub_iso[0], 0.0, 51.2), (_pub_iso[1], 1.56, 52.3)),
    "schedule": _pub_rows(
        "time power dhw_power setpoint price room_temp upper_temp lower_temp displace",
        (_pub_iso[0], 1.236, 0.0, 20.5, 1.0, 21.111, 19.111, 18.111, 0.5),
        (_pub_iso[1], 0.0, 1.561, 21.5, 2.002, 21.222, 19.222, 18.222, 0.25),
        (_pub_iso[2], 2.0, 0.0, 22.5, 3.0, 21.333, 19.333, 18.333, 0.0), solar_gain=0.0, heat_pump_on=True),
    "space_plan": {
        "forecast": _pub_rows(
            "t price price_known outdoor space_power room upper lower reason pv_surplus heat_price",
            (_pub_iso[0], 1.0, True, -1.23, 1.24, 21.11, 19.11, 18.11, "cheap_price", 0.7, 0.25),
            (_pub_iso[1], 2.0, False, -2.0, 0.0, 21.22, 19.22, 18.22, None, None, 1.001),
            (_pub_iso[2], 3.0, True, -3.0, 2.0, 21.33, 19.33, 18.33, None, None, 1.0), heat_source_price=0.9),
        "slots": [_pub_slot(0, 1, 1.24, 0.371, 0.4337, 0.16, "cheap_price"), _pub_slot(2, 3, 2.0, 0.6, 3.0, 1.8)],
        "total_energy_kwh": 0.97, "total_cost": 1.96, "pv_export_price": 0.0, "active_now": True, "valve_target_schedule": [38.0, 41.3, 39.0]},
    "dhw_plan": {
        "forecast": _pub_rows(
            "t price price_known outdoor dhw_power dhw_temp dhw_temp_lo dhw_temp_hi reason heat_price",
            (_pub_iso[0], 1.0, True, -1.23, 0.0, 51.23, 50.83, 51.63, None, 0.5),
            (_pub_iso[1], 2.0, False, -2.0, 1.56, 52.35, 51.45, 53.25, "dhw_window", 1.001),
            (_pub_iso[2], 3.0, True, -3.0, 0.0, None, None, None, None, 1.5)),
        "slots": [_pub_slot(1, 2, 1.56, 0.468, 2.002, 0.94, "dhw_window")],
        "total_energy_kwh": 0.47, "total_cost": 0.94, "active_now": False},
}
_pub_before = repr((_pub_res, _pub_act))
_pub_first, _pub_again = (solved_slice(_pub_res, _pub_act, **_pub_args) for _ in range(2))
R.check("a two-zone plan with hot water is published as these exact rows, slots and totals",
        {k: v for k, v in _pub_first.items() if k != "horizon"} == _pub_want, str({k: _pub_first.get(k) for k in _pub_want if _pub_first.get(k) != _pub_want[k]}))
R.check("the solver's numpy leaves are published as plain numbers and lists",
        repr(_pub_first["predictive_info"]) == repr(_pub_want["predictive_info"]), repr(_pub_first["predictive_info"]))
R.check("one plan published twice gives equal slices and changes neither the plan nor the action",
        _pub_again == _pub_first and repr((_pub_res, _pub_act)) == _pub_before, "")
_pub_plain = solved_slice(_pub_res, active=(False, True))
R.check("one zone, no action and no scored record: no floors, no band, nothing heating from the action, no why-now",
        [(r["upper_temp"], r["lower_temp"]) for r in _pub_plain["schedule"]] == [(None, None)] * 3
        and [(r["upper"], r["lower"]) for r in _pub_plain["space_plan"]["forecast"]] == [(None, None)] * 3
        and [(r["dhw_temp_lo"], r["dhw_temp_hi"]) for r in _pub_plain["dhw_plan"]["forecast"]] == [(None, None)] * 3
        and (_pub_plain["space_plan"]["active_now"], _pub_plain["dhw_plan"]["active_now"]) == (False, True)
        and _pub_plain["dhw_heating_active"] is False and "why_now" not in _pub_plain, str(_pub_plain)[:300])
_pub_short = {name: solved_slice(_pub_with(_pub_res, **{name: [1.0]}), **_pub_args)
              for name in ("prices", "power_schedule", "dhw_power_schedule")}
R.check("past the end of a short list a price, a space power and a hot-water power each count as 0, never an error",
        [_pub_short[n][p][k] for n, p, k in (
            ("prices", "space_plan", "total_cost"), ("prices", "dhw_plan", "total_cost"),
            ("power_schedule", "space_plan", "total_energy_kwh"), ("dhw_power_schedule", "dhw_plan", "total_energy_kwh"))]
        == [0.16, 0.0, 0.3, 0.3]
        and [r["dhw_power"] for r in _pub_short["dhw_power_schedule"]["schedule"]] == [1.0, 0.0, 0.0], "")
_pub_empty = solved_slice(_pub_with(_pub_res, timestamps=[]), **_pub_args)
R.check("a plan with no step publishes two empty plans and an empty schedule",
        (_pub_empty["space_plan"], _pub_empty["dhw_plan"], _pub_empty["schedule"]) == ({}, {}, []), "")
_pub_live, _pub_cool = (plan_views_of(_pub_coord, _pub_res, {"power": 1.0, "heat_pump_on": True}, cooling=c) for c in (False, True))
_pub_bare = solved_slice(_pub_res, **{**_pub_args, "source_field": {}})
R.check("the coordinator hands over its own step, plant, tank record, running action and cooling mode",
        _pub_live == {k: _pub_bare[k] for k in _pub_live}
        and [r["heat_price"] for v in _pub_cool.values() for r in v["forecast"]] == [None] * 6
        and "heat_source_price" not in _pub_bare["horizon"] and "heat_source_price" not in _pub_bare["space_plan"]["forecast"][0],
        str({k: v for k, v in _pub_live.items() if v != _pub_bare[k]}))
_pub_none = _pub.unsolved_payload({})
R.check("a payload with no solve carries a solved one's keys, why_now aside, each inert but the running action's hot water",
        set(_pub_none) == set(_pub_want) - {"why_now", "schedule", "dhw_schedule"} | {"horizon"} and _pub_none == {
            **dict.fromkeys(("predicted_cost", "baseline_cost", "predicted_savings", "savings_percentage", "deferred_energy_cost")),
            **dict.fromkeys(("solve_time_ms", "dhw_heating_cost", "projected_peak_kw", "projected_peak_cost",
                             "compressor_starts", "pv_self_consumed_kwh"), 0),
            "optimization_status": "not_run", "dhw_heating_active": False, "horizon": {}, "plan_shortened": False, "plan_shortened_refused": None,
            "plan_price_known": [], "predictive_info": {}, "space_plan": {}, "dhw_plan": {}}
        and _pub.unsolved_payload(_pub_act) == {**_pub_none, "dhw_heating_active": True}, str(_pub_none))

# D9-s2-01: the payload held every planned step four times over. The shipped rows are the four projections of one horizon.
from heatpump_optimizer import plan_rows as _pub_draw  # noqa: E402
from heatpump_optimizer.payload import PlanHorizon as _PubHorizon  # noqa: E402

_pub_day = _t2_coord()
_pub_day._optimization_result = _hp_dr
_pub_held = _pub_day._build_data_dict()
_pub_size = len(json.dumps(_pub_held, default=str, separators=(",", ":")))
_pub_bare_plans = [{k: v for k, v in _pub_held[p].items() if k != "slots"} for p in ("space_plan", "dhw_plan")]
_pub_text = json.dumps([_pub_held.get("horizon"), *_pub_bare_plans])
R.check("D9-s2-01: a solved payload at the default horizon is under 50,000 bytes and carries each planned step's time once",
        len(_hp_dr.timestamps) == 96 and _pub_size < 50_000
        and {_pub_text.count(f'"{t.isoformat()}"') for t in _hp_dr.timestamps} == {1}, f"{_pub_size} bytes")
R.check("D9-s2-01: the horizon's columns are the declared ones and each is as long as the plan",
        set(_pub_first["horizon"]) == set(_PubHorizon.__annotations__)
        and {len(v) for v in _pub_first["horizon"].values() if isinstance(v, list)} == {3}, str(_pub_first["horizon"]))
R.check("D9-s2-01: a plan with no hot water publishes no hot-water schedule row, and 0.0 kW in the schedule",
        (lambda d: d["dhw_schedule"] == [] and [r["dhw_power"] for r in d["schedule"]] == [0.0] * 3
         and [r["dhw_power"] for r in d["dhw_plan"]["forecast"]] == [None] * 3)(
            solved_slice(_pub_with(_pub_res, dhw_power_schedule=[], dhw_temp_trajectory=[]), **_pub_args)), "")
R.check("D9-s2-01: a hot-water plan with no tank temperature publishes every schedule row, at 0.0 degrees",
        [r["dhw_temp"] for r in solved_slice(_pub_with(_pub_res, dhw_temp_trajectory=[]), **_pub_args)["dhw_schedule"]] == [0.0] * 3, "")
_pub_cut = {name: len(solved_slice(_pub_with(_pub_res, **{name: list(vals)}), **_pub_args)["schedule"]) for name, vals in (
    ("power_schedule", [1.0]), ("optimal_setpoints", [20.0]), ("prices", [1.0]), ("room_temp_trajectory", [20.0, 21.0]),
    ("solar_gain_trajectory", [0.1]), ("displace_schedule", [0.5]))}
_pub_cut["zones"] = len(solved_slice(_pub_with(
    _pub_res, upper_temp_trajectory=[1.0, 2.0], lower_temp_trajectory=[1.0, 2.0]), **_pub_args)["schedule"])
R.check("D9-s2-01: the schedule ends with its shortest series, and a plan shorter than its steps raises nowhere",
        _pub_cut == {"power_schedule": 1, "optimal_setpoints": 1, "prices": 1, "room_temp_trajectory": 1,
                     "solar_gain_trajectory": 1, "displace_schedule": 3, "zones": 1}, str(_pub_cut))
from heatpump_optimizer.diagnostics import _plan_summary as _pub_summary  # noqa: E402

R.check("D9-s2-01: the diagnostics count the plan's steps for each channel, and none before a plan",
        [[_pub_summary(d, _pub_t[0])[c]["steps"] for c in ("space", "dhw")] for d in (_pub_held, _pub_none, {})]
        == [[96, 96], [0, 0], [0, 0]], "")
R.check("D9-s2-01: before a plan the four row lists are empty",
        [rows(_pub_draw.horizon_of(d)) for d in (None, {}, _pub_none) for rows in (
            _pub_draw.schedule_rows, _pub_draw.dhw_schedule_rows, _pub_draw.space_forecast, _pub_draw.dhw_forecast)] == [[]] * 12, "")


def _pub_loads(module):
    """What a fresh interpreter has loaded, of the solver, the hub and Home Assistant, once ``module`` is
    imported; the package's own ``__init__``, which is Home Assistant's entry, is left out."""
    code = ("import importlib, sys, types; pkg = types.ModuleType('heatpump_optimizer'); "
            "pkg.__path__ = ['custom_components/heatpump_optimizer']; sys.modules[pkg.__name__] = pkg; "
            f"importlib.import_module('heatpump_optimizer.{module}'); "
            "print(*sorted({'homeassistant', 'scipy', 'heatpump_optimizer.accuracy', 'heatpump_optimizer.coordinator', "
            "'heatpump_optimizer.optimizer'} & set(sys.modules)))")
    ran = _pub_sub.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=120,
                       env={**_pub_os.environ, "PYTHONPATH": "tests/hastub"})
    return ran.stdout.split() if ran.returncode == 0 else ["failed", ran.stderr[-300:]]


_pub_loaded, _pub_control = _pub_loads("published_plan"), _pub_loads("optimizer")
R.check("loading the published plan loads neither Home Assistant, the coordinator, the accuracy record nor the solver;"
        " loading the solver is seen by the same reading",
        _pub_loaded == [] and {"scipy", "heatpump_optimizer.optimizer"} <= set(_pub_control)
        and "homeassistant" in _pub_loads("accuracy"), f"{_pub_loaded} {_pub_control}")

R.section("R12-SEAM-solver-tank-credit: a tank's heat is priced over its span, the reference opens settled")


def _tkc_case(two_zone, valve, prices, volume=500.0, target=21.0, dhw=False):
    """A 12 h day at -3 C from level floors at the target, the tank at 35 C."""
    from profiles import house, solve_inputs

    p = _dsp_om.ThermalParameters.from_config(house(two_zone=two_zone, dhw=dhw, mixing_valve_mode=valve))
    p.dhw_enabled, p.buffer_tank_volume, p.cop_flow_carnot = dhw, volume, valve != "none"
    opt = _DspOpt(_dsp_om.ThermalModel(p), _dsp_om.OptimizationConfig(horizon_hours=12.0, time_step_minutes=30.0, target_temp=target))
    state = _dsp_om.ThermalState(
        room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=-3.0, upper_floor_temperature=21.0,
        lower_floor_temperature=21.0, buffer_tank_temperature=35.0)
    return opt, solve_inputs(
        initial_state=state, prices=prices, outdoor_temps=np.full(24, -3.0),
        start_time=datetime(2026, 1, 15, tzinfo=UTC))


_tkc_spread = np.r_[np.full(4, 3.0), np.full(6, 0.2), np.full(14, 4.0)]
_tkc_peak = {}
for _tkc_name, _tkc_px in (("spread", _tkc_spread), ("flat", np.full(24, 1.5))):
    _tkc_opt, _tkc_in = _tkc_case(False, "manual", _tkc_px)
    _tkc_peak[_tkc_name] = float(np.max(_tkc_opt.optimize(inputs=_tkc_in).buffer_temp_trajectory))
R.check(
    "a price spread that pays for storage still charges a valved house's tank, and a flat price does not",
    _tkc_peak["spread"] > _tkc_peak["flat"] + 5.0,
    repr(_tkc_peak),
)


def _tkc_two_floor(level_reference, dhw):
    """A two-floor plan and its saving, the booked reference opening settled or with its floors level."""
    from unittest import mock

    opt, inputs = _tkc_case(True, "none", _tkc_spread, dhw=dhw)
    seen, real, held = [], _dsp_om._multi_start_minimize, _dsp_om._thermostat_held_state

    def starts(objective, candidates, *a, **k):
        seen.append([np.asarray(c).tolist() for c in candidates])
        return real(objective, candidates, *a, **k)

    level = (lambda m, s, w, t, dt: _dsp_om._level_held_state(m, s, w, t)) if level_reference else held
    with mock.patch.object(_dsp_om, "_multi_start_minimize", starts), \
            mock.patch.object(_dsp_om, "_thermostat_held_state", level):
        return opt.optimize(inputs=inputs), seen



for _tkc_dhw in (False, True):
    (_tkc_settled, _tkc_s0), (_tkc_level, _tkc_s1) = _tkc_two_floor(False, _tkc_dhw), _tkc_two_floor(True, _tkc_dhw)
    R.check(
        f"where a two-floor reference opens moves the published saving, and a plan's starts open on the reference it books (hot water {_tkc_dhw})",
        len(_tkc_s0) > 0 and _tkc_s0[0] != _tkc_s1[0]
        and abs(_tkc_settled.predicted_savings - _tkc_level.predicted_savings) > 0.05,
        f"{_tkc_settled.predicted_savings} {_tkc_level.predicted_savings}",
    )
_tkc_opt, _tkc_in = _tkc_case(True, "none", _tkc_spread)
_tkc_day = _dsp_om.WeatherSeries(
    outdoor_temps=np.r_[-3.0, np.full(23, 6.0)], wind_speeds=np.r_[4.0, np.zeros(23)],
    precipitation=np.r_[1.0, np.zeros(23)], solar_radiation=np.r_[60.0, np.zeros(23)], humidity=np.r_[90.0, np.full(23, 40.0)])
_tkc_first = _dsp_om.WeatherSeries(**{k: np.full(2, v) for k, v in (
    ("outdoor_temps", -3.0), ("wind_speeds", 4.0), ("precipitation", 1.0), ("solar_radiation", 60.0), ("humidity", 90.0))})
_tkc_a, _tkc_b, _tkc_c = (_dsp_om._thermostat_held_state(_tkc_opt.model, _tkc_in.state, w, 21.0, *dt)
                          for w, dt in ((_tkc_day, (0.25,)), (_tkc_first, (0.25,)), (_tkc_day, ())))
_tkc_r = _tkc_opt.model.params.upper_floor_area_ratio
R.check(
    "a two-floor held state reads the first step's weather alone, a quarter hour by default, its room the floors' area mean",
    _tkc_a == _tkc_b == _tkc_c
    and abs(_tkc_a.room_temperature - _tkc_r * _tkc_a.upper_floor_temperature - (1 - _tkc_r) * _tkc_a.lower_floor_temperature) < 1e-9,
    repr((_tkc_a, _tkc_b, _tkc_c)),
)
_tkc_opt.config.comfort_temp_day = _tkc_opt.config.comfort_temp_night = 21.0
_tkc_hs = _tkc_opt.optimize(inputs=_dsp_om.replace(_tkc_in, held_start=True))
_tkc_hh = _dsp_om._thermostat_held_state(_tkc_opt.model, _tkc_in.state, _dsp_om.WeatherSeries(
    outdoor_temps=np.full(2, -3.0), wind_speeds=np.zeros(2), precipitation=np.zeros(2), solar_radiation=np.zeros(2)),
    21.0, 0.5)
R.check("a held-start solve of a two-floor house starts from its settled floors",
        abs(_tkc_hs.upper_temp_trajectory[0] - _tkc_hh.upper_floor_temperature) < 1e-9
        and _tkc_hh.upper_floor_temperature != _tkc_hh.lower_floor_temperature,
        repr((_tkc_hs.upper_temp_trajectory[0], _tkc_hh)))
_tkc_w = _dsp_om.WeatherSeries(
    outdoor_temps=np.full(2, -3.0), wind_speeds=np.zeros(2), precipitation=np.zeros(2), solar_radiation=np.zeros(2))
_tkc_warm = _dsp_om.replace(_tkc_w, outdoor_temps=np.full(2, 24.0))
_tkc_same = []
for _tkc_tz, _tkc_v, _tkc_wx in ((False, "none", _tkc_w), (False, "manual", _tkc_w), (True, "none", _tkc_warm), (True, "manual", _tkc_warm)):
    _tkc_opt, _tkc_in = _tkc_case(_tkc_tz, _tkc_v, _tkc_spread)
    _tkc_same.append(_dsp_om._thermostat_held_state(_tkc_opt.model, _tkc_in.state, _tkc_wx, 21.0, 0.5)
                     == _dsp_om._level_held_state(_tkc_opt.model, _tkc_in.state, _tkc_wx, 21.0))
R.check("null: a one-zone house, and a two-floor house needing no heat, hold the level state bit for bit",
        all(_tkc_same), repr(_tkc_same))
_tkc_mild = _dsp_om.replace(_tkc_w, outdoor_temps=np.full(2, 15.0))
_tkc_opt, _tkc_in = _tkc_case(True, "none", _tkc_spread)
_tkc_mh = _dsp_om._thermostat_held_state(_tkc_opt.model, _tkc_in.state, _tkc_mild, 21.0, 0.5)
R.check("a two-floor house needing under a kilowatt still opens settled",
        _tkc_mh.upper_floor_temperature != _tkc_mh.lower_floor_temperature, repr(_tkc_mh))


def _tkc_gap(dhw_ends=None, buf_ends=None, valve="none", volume=500.0, caps=None):
    """The settlement of two end states a tank apart, at 1 per kWh and 0 C."""
    opt, inputs = _tkc_case(False, valve, _tkc_spread, volume)
    a, b = (_dsp_om.replace(inputs.state) for _ in range(2))
    if dhw_ends:
        a.dhw_temperature, b.dhw_temperature = dhw_ends
    if buf_ends:
        a.buffer_tank_temperature, b.buffer_tank_temperature = buf_ends
    return opt, opt._deferred_energy_cost(a, b, np.ones(24), np.zeros(24), include_dhw=dhw_ends is not None, caps=caps)


def _tkc_paid(opt, store, low, high, mass):
    """What charging it buys: each hundredth of a kelvin at the COP the step prices it at."""
    return mass * 0.01 * sum(1.0 / opt.model.marginal_cop(0.0, store, store_temp=low + 0.01 * (k + 0.5))
                             for k in range(round((high - low) * 100)))


_tkc_hw, _tkc_up = _tkc_gap(dhw_ends=(35.0, 55.0))
_tkc_dn = _tkc_gap(dhw_ends=(55.0, 35.0))[1]
_tkc_hwp = _tkc_paid(_tkc_hw, "dhw", 35.0, 55.0, _tkc_hw.model.params.dhw_store.capacity_kwh_per_c)
R.check("the hot-water tank settles at what charging it cost, a credit and a charge alike",
        abs(_tkc_up + _tkc_hwp) < 1e-3 and abs(_tkc_dn - _tkc_hwp) < 1e-3, repr((_tkc_up, _tkc_dn, _tkc_hwp)))
_tkc_bo, _tkc_bu = _tkc_gap(buf_ends=(30.5, 58.25), valve="manual", caps={"buffer": 55.0})
_tkc_bp = _tkc_paid(_tkc_bo, "buffer", 30.5, 55.0, _tkc_bo.model.params.buffer_tank_thermal_mass)
R.check("the buffer settles over its span up to its cap, between whole degrees too",
        abs(_tkc_bu + _tkc_bp) < 2e-3, repr((_tkc_bu, _tkc_bp)))
_tkc_so, _tkc_sm = _tkc_gap(buf_ends=(30.0, 50.0), valve="manual", volume=35.0, caps={"buffer": 45.0})
R.check("and so does a tank too small to plan around",
        abs(_tkc_sm + _tkc_paid(_tkc_so, "buffer", 30.0, 45.0, _tkc_so.model.params.buffer_tank_thermal_mass)) < 1e-4, repr(_tkc_sm))

_tkc_lin = [_dsp_om.heat_price.tank_span_per_cop(lambda t: 100.0 / t, a, b) for a, b in ((30.25, 50.5), (50.5, 30.25), (41.2, 41.7), (40.0, 40.0))]
_tkc_out = _dsp_om.heat_price.tank_refill_per_cop(lambda t: 100.0 / max(t, 1e-9), 40.5, 2.0)
R.check(
    "the span price is the integral of 1 / COP: exact where 1 / COP is linear, signed, zero on no span",
    abs(_dsp_om.heat_price.tank_span_per_cop(lambda t: 2.0 if t <= 30.0 else 4.0, 30.0, 32.0) - 0.625) < 1e-12
    and abs(_dsp_om.heat_price.tank_span_per_cop(lambda t: 2.0 if t <= 30.0 else 4.0, 32.0, 30.0) + 0.625) < 1e-12
    and abs(_dsp_om.heat_price.tank_refill_per_cop(lambda t: 4.0 if t < 20.0 else 2.0, 10.0, 2.0)(50.0) - 12.5) < 1e-12
    and np.allclose(_tkc_lin, [(50.5**2 - 30.25**2) / 200, (30.25**2 - 50.5**2) / 200, (41.7**2 - 41.2**2) / 200, 0.0], atol=1e-12)
    and _tkc_out(0.0) == 0.0 and abs(_tkc_out(21.0) - 2.0 * (40.5**2 - 30.0**2) / 200) < 1e-12,
    repr((_tkc_lin, _tkc_out(21.0))),
)

R.section("R12-SEAM-solver-tank-credit: a combi store serves the hot water wherever a plan can")


def _cbs_solve(ceiling, prices, outlet, cell="pump outlet 55 C, combi", volume=300.0, **house):
    """The combi cell from 50 C, 12 h at 0 C: (result, opt)."""
    opt = _PfOpt(_dsp_om.ThermalModel(_pf_plant(cell, dhw_enabled=True, buffer_tank_volume=volume, buffer_max_temp=70.0, pump_max_outlet_c=outlet,
                                               heat_loss_coefficient=0.2, **house)),
                 _PfCfg(horizon_hours=12, time_step_minutes=15, target_temp=21.0, min_temp=20.7, max_temp=ceiling))
    res = opt.optimize(inputs=_pf_inputs(
        initial_state=_pf_state(50.0, None), prices=np.where(np.arange(48) < 16, *prices), outdoor_temps=np.full(48, 0.0),
        wind_speeds=np.zeros(48), precipitation=np.zeros(48), solar_radiation=np.zeros(48), start_time=_pf_dt(2026, 1, 15)))
    return (res, opt)


_cbs_opt = _PfOpt(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(min_electrical_power=0.5, max_electrical_power=6.0)), _PfCfg())


def _cbs_beside(space, dhw, ceiling=None, cap=None):
    """``space`` held to the bounds ``_space_scope`` gives heating beside ``dhw`` on a 6 kW pump."""
    h = SimpleNamespace(power_caps=None if ceiling is None else np.array(ceiling),
                        power_caps_extra=None if cap is None else np.array(cap), space_pins=None)
    scope = _dsp_om._space_scope(_cbs_opt, h, None, np.array(dhw), 6.0, sum, sum)[1]
    return [min(kw, high) for kw, (_low, high) in zip(space, scope[0])]


_cbs_held = (_cbs_beside([6.0, 6.0, 1.0], [0.0, 4.5, 4.5], cap=[5.0, 4.0, 6.0]), _cbs_beside([6.0, 6.0, 1.0], [0.0, 4.5, 4.5]),
             _cbs_beside([6.0], [0.5], ceiling=[2.0]))
R.check("on a combi store heating keeps what hot water leaves the pump, and a capped step what it leaves the cap, never less for a heating ceiling the cap repair lowered; null: a pair within them stands",
        _cbs_held == ([5.0, 0.0, 1.0], [6.0, 1.5, 1.0], [2.0]), repr(_cbs_held))
_cbs_tk = np.array([99.0, 49.0, 49.98, 51.0])


from heatpump_optimizer.dhw_planner import owed_gaps as _cbs_owed  # noqa: E402


def _cbs_short(temps):
    """The kelvin ``owed_gaps`` leaves a walk under a flat 50 C requirement, with no dead band."""
    return float(np.sum(np.maximum(0.0, _cbs_owed(np.full(3, 50.0), temps, dead_band=0.0))))


R.check("a store's shortfall is every kelvin under the requirement, no dead band; the initial tank and a warmer step count nothing",
        abs(_cbs_short(_cbs_tk) - 1.02) < 1e-9 and [_cbs_short(row) for row in (_cbs_tk, _cbs_tk + 2.0)] == [_cbs_short(_cbs_tk), 0.0],
        repr([_cbs_short(row) for row in (_cbs_tk, _cbs_tk + 2.0)]))
# R12-OWNER-COMBI-LAYERED: the flux exchange and its check are gone with the one-node combi store.


def _cbs_descent(money, priced):
    """Where one descent stands at each evaluation, a day 0.4 kW short of its store in ``money`` a krona: the shortfall at 9 000 a kW, the energy at 1 to 2."""
    stood = []

    def day(rows, **_):
        stood.append(rows[0].copy())
        return money * (rows @ np.linspace(1.0, 2.0, 8) + 9000.0 * np.maximum(0.0, 8.4 - rows.sum(axis=1)))
    batch = _dsp_om.partial(day, store_short=priced)  # ``_lbfgsb_run`` asks only whether the keyword is set
    start, box = np.r_[np.ones(7), 1.0], [(0.0, 6.0)] * 7 + [(0.0, 1.0)]
    res = _dsp_om._lbfgsb_run(lambda x: float(batch(x[None])[0]), batch, start, box, (), 300, {})
    return stood, float(res.fun), float(batch(np.asarray(res.x)[None])[0]), max(float(np.linalg.norm(x - start)) for x in stood[:3])


_cbs_un = [_cbs_descent(money, "priced") for money in (1.0, 64.0, 0.125)]
R.check("a descent that prices a store's shortfall opens with a stride of one kW however steep the price, and stands at the same plans in every currency, its value in its own; "
        "null: one that prices none opens at the bounds",
        all(np.array_equal(got[0], _cbs_un[0][0]) and abs(got[1] - got[2]) <= 1e-9 * abs(got[2]) for got in _cbs_un)
        and abs(_cbs_un[0][3] - 1.0) < 1e-3 and _cbs_descent(1.0, None)[3] > 10.0, repr([(len(got[0]), got[1:]) for got in _cbs_un + [_cbs_descent(1.0, None)]]))
_cbs_two = SimpleNamespace(model=SimpleNamespace(params=SimpleNamespace(several_zones=True)), _breach_width_k=0.0)
_cbs_seen, _cbs_run = [], _dsp_om._lbfgsb_run
_dsp_om._lbfgsb_run = lambda f, g, x, b, a, m: (_cbs_seen.append((f, g, b, a, m, _cbs_two._breach_width_k)), SimpleNamespace(x=x + 1.0))[1]
try:
    _cbs_mv = _dsp_om._with_continuation(_cbs_two, (np.sum, "g"), "b", [np.full(2, k) for k in (3.0, 0.0, 2.0, 1.0)], 7)
    _cbs_two.model.params.several_zones = False
    _cbs_st = _dsp_om._with_continuation(_cbs_two, (np.sum, "g"), "b", [np.zeros(2)], 7)
finally:
    _dsp_om._lbfgsb_run = _cbs_run
R.check("the continuation moves every two-floor start over corners 0.1 K wide, leaves them sharp and hands on the lowest two; null: a one-floor start stands",
        [m.tolist() for m in _cbs_mv] == [[k, k] for k in (1.0, 2.0)] and _cbs_seen == [(np.sum, "g", "b", (), 7, 0.1)] * 4
        and _cbs_two._breach_width_k == 0.0 and _dsp_om.HeatPumpOptimizer._breach_width_k == 0.0 and _cbs_st[0].tolist() == [0.0, 0.0], repr(_cbs_seen))


def _cbs_cycle_need(combi):
    """A cycle due on a combi store or a tank of its own: the steps after it asked for its temperature, and how many of them a plan pays for."""
    opt = _PfOpt(_dsp_om.ThermalModel(_pf_plant("pump outlet 55 C, combi" if combi else "pump outlet 55 C", dhw_enabled=True, buffer_tank_volume=300.0, buffer_max_temp=70.0,
                                               pump_max_outlet_c=65.0)), _PfCfg(horizon_hours=12, time_step_minutes=15, target_temp=21.0, min_temp=20.7))
    opt.optimize(inputs=_pf_inputs(
        initial_state=replace(_pf_state(50.0), dhw_hours_since_legionella=330.0), prices=np.where(np.arange(48) < 16, 0.5, 1.5), outdoor_temps=np.zeros(48),
        wind_speeds=np.zeros(48), precipitation=np.zeros(48), solar_radiation=np.zeros(48), start_time=_pf_dt(2026, 1, 15)))
    need, top = opt._dhw_requirement, float(opt.model.params.dhw_legionella_temp)
    hit = bool(np.any(need.owed >= top - 1e-9))
    after = np.arange(need.size) > int(np.argmax(need.owed >= top - 1e-9))
    return hit, int(np.sum(np.asarray(need)[after] >= top - 1e-9)), int(np.sum(need.owed[after] >= top - 1e-9))


_cbs_need = {combi: _cbs_cycle_need(combi) for combi in (True, False)}
# Under R12 two-tank layered combi, store.limited is False (same as separate tank), so hold_steps is 0 while the cycle itself is owed.
R.check("a due cycle on a two-tank combi store asks for no post-peak hold steps, same as a separate tank, while placing the cycle",
        _cbs_need[True] == (True, 0, 0) and _cbs_need[False] == (True, 0, 0), repr(_cbs_need))


from heatpump_optimizer import dhw_charges as _cbs_dc  # noqa: E402


def _cbs_miss_and_tap(res, opt):
    """Peak tank shortfall under requirement (K) and tap temperature at peak need (°C)."""
    p, need, traj = opt.model.params, np.asarray(opt._dhw_requirement), np.asarray(res.dhw_temp_trajectory)[1:]
    k_peak = int(np.argmax(need))
    inlet = p.dhw_inlet_reference
    tap = inlet + p.dhw_effectiveness * (traj[k_peak] - inlet) if p.one_store else traj[k_peak]
    return float(np.maximum(0.0, need - traj).max()), float(tap), float(p.dhw_min_temp), float(p.dhw_effectiveness)


def _cbs_full_breach(res, opt):
    """Priced miss of the same store charged at full power in every step."""
    n = len(res.prices)
    full = opt.model.simulate_dhw_only(
        initial_temp=float(res.dhw_temp_trajectory[0]),
        dhw_power_schedule=np.full(n, opt.model.params.max_electrical_power),
        outdoor_temps=np.full(n, 0.0),
        draw_rates=opt.model.dhw_draw_rates((np.arange(n) * 0.25) % 24.0),
        dt_hours=0.25,
    )
    return float(_bp_dp.hot_water_breach_cost(opt._dhw_requirement, full, res.prices))


_cbs_cells = [(c, px, None) for px in ((0.1, 6.0), (0.5, 1.5)) for c in (21.2, 21.3, 23.0)] + [(23.0, (0.5, 1.5), 55.0), (23.0, (0.1, 6.0), 55.0)]
_cbs_got = [_cbs_solve(*cell) for cell in _cbs_cells]
_cbs_cmp = [(res.dhw_breach_cost, _cbs_full_breach(res, opt), _cbs_miss_and_tap(res, opt)) for res, opt in _cbs_got]
# Without an outlet limit a plan that misses nothing exists in all six cells (5 kW for the five steps before the need is one), so nothing else
# may ship. Under 55 C none does: the step of the need loses 0.084 K beside the draw from the coldest store, and full power leaves 0.105 K.
R.check("a combi store misses no hot water in the six cells without an outlet limit; under 55 C, where every plan misses, no more than the same store "
        "at full power in every step, and the tap stays >= dhw_min",
        all((got == 0.0 if cell[2] is None else 0.0 < got <= full + 1e-6) and mt[1] >= mt[2] for cell, (got, full, mt) in zip(_cbs_cells, _cbs_cmp)),
        repr([(c, round(got, 2), round(full, 2), round(mt[1], 2)) for c, (got, full, mt) in zip(_cbs_cells, _cbs_cmp)]))


def _cbs_late(res):
    """What the pump is planned in the day's last three hours, kWh: heating and hot water fill the one store."""
    return float(np.sum(np.asarray(res.power_schedule)[-12:] + np.asarray(res.dhw_power_schedule)[-12:]) / 4)


def _cbs_tied(sign, cell, **house):
    """``cell`` with equal prices ranked early first (``sign`` 1) or late first (-1). ``np.argsort`` orders ties by the
    processor's sort, so a day of two prices starts a cap round elsewhere on an x86-64-v3 box than on an older or an ARM one."""
    ranked = _dsp_om._price_ranked_start
    with _sa_mk.patch.object(_dsp_om, "_price_ranked_start", lambda prices, *a: ranked(prices + sign * 1e-9 * np.arange(len(prices)), *a)):
        return _cbs_solve(*cell, **house)


# The plan that ships is one in every cell, without late heat; tap holds >= dhw_min at peak need (R12-F5).
_cbs_tail = {(c, sign): _cbs_tied(sign, (c, (0.5, 1.5), 55.0)) for c in (21.2, 21.3, 21.5, 23.0) for sign in (1, -1)}
R.check("a combi store is not heated on to the day's end: no late heat, the lower objective and tap >= dhw_min in four cells, whichever way the processor orders equal prices",
        all(_cbs_late(r) < 0.05 and r.objective_value < 40.0 and r.predicted_cost < 31.0 and _cbs_miss_and_tap(r, o)[1] >= _cbs_miss_and_tap(r, o)[2] for r, o in _cbs_tail.values()),
        repr({k: (round(_cbs_late(r), 2), round(r.objective_value, 2), round(r.predicted_cost, 2), round(_cbs_miss_and_tap(r, o)[1], 2)) for k, (r, o) in _cbs_tail.items()}))
_cbs_big = [_cbs_tied(sign, (23.0, (0.5, 1.5), 55.0), volume=1000.0) for sign in (1, -1)]
# A plan of 41.4 at 27.9 SEK exists here and no arm finds it. Main ships 42.8 to 43.7 at 28.3 to 29.2 SEK and leaves hot water out.
R.check("nor is a 1000 L store, for which no round lowers a ceiling: 43.4 at 29.8 SEK",
        all(_cbs_late(r) < 0.05 and r.objective_value < 44.0 and r.predicted_cost < 30.5 and _cbs_miss_and_tap(r, o)[1] >= _cbs_miss_and_tap(r, o)[2] for r, o in _cbs_big),
        repr([(r.objective_value, r.predicted_cost, round(_cbs_miss_and_tap(r, o)[1], 2)) for r, o in _cbs_big]))
# R12-OWNER-COMBI-LAYERED: the combi shortfall price recentering (combi_shortfall_steps) is gone with the price.

_cbs_hot, _cbs_sp = np.array([2.0, 2.0, 0.0, 0.0]), np.array([1.0, 1.0, 3.0, 4.0])


def _cbs_relaxed():
    """``_relaxed_plans`` where a stop is priced, from a start past the bound no stop cuts: the starts each descent is handed."""
    met, opt = [], SimpleNamespace(config=SimpleNamespace(start_price=1.0))
    bounds = [(0.0, 9.0)] * 4
    with _sa_mk.patch.multiple(_dsp_om, _priced_stops=lambda o: (0.5, 0.5), _descend=lambda o, at, starts, plan, descent: (
            met.append((descent, [s.tolist() for s in starts])), SimpleNamespace(x=_cbs_sp, ends=_cbs_sp[None], fun=float(len(met))))[1]):
        _dsp_om._relaxed_plans(opt, lambda start: (np.full(4, 5.0), (bounds,)), (bounds,), np.full(4, 9.0), [np.full(4, 7.0)], _cbs_hot)
    return met


R.check("the unpriced descent's starts are clipped to the bound no stop cuts",
        _cbs_relaxed() == [("relaxed", [[7.0] * 4]), ("unpriced", [[5.0] * 4])], repr(_cbs_relaxed()))


def _cbs_worked(house, plain=False):
    """``house`` solved: the result, the whole solves, hot-water builds, tank steps, searches and objective evaluations it took, and what
    each greedy pass bought for what it was asked. ``plain`` walks the tank to the horizon's end each time and reuses nothing."""
    volume, loss, out, prices, ceiling = house
    n, count, bought, om, Model = len(prices), {"solves": 0, "builds": 0, "steps": 0, "searches": 0, "evals": 0}, {}, _dsp_om, _dsp_om.ThermalModel
    build, step, run, greedy = DhwPlanner._build_dhw_requirements, Model.simulate_dhw_step, om._lbfgsb_run, DhwPlanner._plan_dhw_cheapest_first
    ranked = om._price_ranked_start

    def tally(name, fn):
        return lambda *a, **k: (count.__setitem__(name, count[name] + 1), fn(*a, **k))[1]

    def searched(*a, **k):
        res = run(*a, **k)
        count["evals"] += int(res.nfev)
        return res

    def buys(self, ctx, **k):
        got = greedy(self, ctx, **k)
        asked = tuple(np.asarray(x, dtype=float).tobytes() for x in (ctx.p_dhw_max, *(k[key] for key in sorted(k))))
        bought.setdefault(asked, set()).add(got.tobytes())
        return got

    with _sa_mk.patch.multiple(om, _lbfgsb_run=tally("searches", searched),
                               _price_ranked_start=lambda p, *a: ranked(p - 1e-9 * np.arange(len(p)), *a),
                               _run_once=(lambda minimize, batch, fun, x0, **k: minimize(fun, x0, **k)) if plain else om._run_once), \
            _sa_mk.patch.multiple(DhwPlanner, _build_dhw_requirements=tally("builds", build), _plan_dhw_cheapest_first=buys), \
            _sa_mk.patch.object(_PfOpt, "_optimize_with_dhw", tally("solves", _PfOpt._optimize_with_dhw)), \
            _sa_mk.patch.object(_cbs_dc, "WALK_STEPS", 10**9 if plain else _cbs_dc.WALK_STEPS), \
            _sa_mk.patch.object(Model, "simulate_dhw_step", tally("steps", step)):
        opt = _PfOpt(Model(_pf_plant("pump outlet 55 C, combi", buffer_tank_volume=volume, buffer_max_temp=70.0, pump_max_outlet_c=55.0, heat_loss_coefficient=loss)),
                     _PfCfg(horizon_hours=n // 4, time_step_minutes=15, target_temp=21.0, min_temp=20.7, max_temp=ceiling))
        res = opt.optimize(inputs=_pf_inputs(
            initial_state=_pf_state(50.0, None), prices=prices, outdoor_temps=np.full(n, out), wind_speeds=np.zeros(n),
            precipitation=np.zeros(n), solar_radiation=np.zeros(n), start_time=_pf_dt(2026, 1, 15)))
    return res, count, bought, opt


_cbs_half = np.arange(48) / 4 % 12
_cbs_dips = (250.0, 0.2, 0.0, np.where((_cbs_half > 2) & (_cbs_half < 5), 0.4, 1.4), 21.5)
_cbs_slow, _cbs_paid = _cbs_worked(_cbs_dips), _cbs_worked(_cbs_dips, plain=True)
# R12-F5 joined with hotwater-f1: measured 2 builds, 3 434 steps vs 8 840 without early walk stop.
R.check("the work is bounded in counts, no clock: 250 L filled to its limit over two price dips is solved once, in under 12 hot-water builds and 10 000 tank steps; null: "
        "with every walk to the horizon's end it takes more steps",
        _cbs_slow[1]["solves"] == 1 and 0 < _cbs_slow[1]["builds"] < 12 and _cbs_slow[1]["steps"] < 10_000 and _cbs_slow[1]["steps"] < _cbs_paid[1]["steps"], repr((_cbs_slow[1], _cbs_paid[1])))
R.check("and that house's hot water stays served",
        _cbs_slow[0].dhw_breach_cost <= _cbs_full_breach(_cbs_slow[0], _cbs_slow[3]) + 1e-6,
        repr((_cbs_slow[0].dhw_breach_cost, _cbs_full_breach(_cbs_slow[0], _cbs_slow[3]), _cbs_slow[0].objective_value)))
_cbs_both = [_cbs_worked((250.0, 0.22, 9.0, _cbs_dips[3], 21.3), plain) for plain in (False, True)]
R.check("reuse and the tank walk that ends at the first shortfall change the work alone: the same purchases for each greedy pass, the same plan and value to the last bit",
        {k: v for k, v in _cbs_both[1][2].items()} == _cbs_both[0][2] and all(len(v) == 1 for v in _cbs_both[0][2].values()) and len(_cbs_both[0][2]) >= 1
        and all(np.array_equal(getattr(_cbs_both[0][0], n), getattr(_cbs_both[1][0], n)) for n in ("power_schedule", "dhw_power_schedule", "objective_value", "dhw_breach_cost"))
        and _cbs_both[0][1]["evals"] <= _cbs_both[1][1]["evals"] and _cbs_both[0][1]["steps"] < _cbs_both[1][1]["steps"], repr([w[1] for w in _cbs_both]))


def _cbs_loop(told, plans, first="optimal", first_refused=0.0):
    """The cap repair on stubs, from a plan scoring 5: ``told`` says round by round whether a ceiling was lowered, ``plans`` how each solve
    ends, ``(status, score)`` or ``(status, score, refused_kw)``. The rounds run, what ships, and whose hot-water requirement is left on the optimizer."""
    def plan(status, score, refused=0.0):
        return SimpleNamespace(status=status, objective_value=score, dhw_breach_cost=0.0,
                               power_schedule=(_cbs_sp + refused).tolist(), dhw_power_schedule=_cbs_hot.tolist())
    ran, lowered = [], iter(told)
    ref_map = {float((_cbs_sp + first_refused)[0]): np.full(_cbs_sp.size, first_refused)}
    for entry in plans:
        ref = entry[2] if len(entry) > 2 else 0.0
        ref_map[float((_cbs_sp + ref)[0])] = np.full(_cbs_sp.size, ref)
    me = SimpleNamespace(_space_avail=None, _dhw_requirement=5.0, _limits=None, _tighten_buffer_caps=lambda *a, **k: next(lowered),
                         model=SimpleNamespace(params=SimpleNamespace(max_electrical_power=5.0, dhw_charge_below=0),
                                               simulate_trajectory=lambda power_schedule, **k: (None,) * 5 + (ref_map[float(power_schedule[0])], None, None)))

    def solve(starts):
        ran.append(len(starts))
        me._dhw_requirement = plans[len(ran) - 1][1]
        return plan(*plans[len(ran) - 1])
    got = _PfOpt._repair_throttled_buffer_caps(
        me, _dsp_om.WeatherSeries(outdoor_temps=np.zeros(4)), None, plan(first, 5.0, first_refused), np.full(4, 5.0), 0.25, np.ones(4), None, None, solve)
    return len(ran), got.objective_value, me._dhw_requirement


_cbs_ran = [_cbs_loop(told, [("optimal", s) for s in scores]) for told, scores in (
    ((False,), ()), ((True, False), (4.0,)), ((True,) * 3, (4.0, 3.0, 2.0)), ((True,) * 3, (6.0,)), ((True,) * 3, (4.0, 6.0)))]
R.check("the cap repair is one loop for every house: it solves again while a ceiling was lowered, three times at most, and a re-solve that ranks no lower "
        "ends it, the plan before it shipping with its own hot-water requirement",
        _cbs_ran == [(0, 5.0, 5.0), (1, 4.0, 4.0), (3, 2.0, 2.0), (1, 5.0, 5.0), (2, 4.0, 4.0)], repr(_cbs_ran))
_cbs_bad = [_cbs_loop((True,) * 3, plans, first) for plans, first in (
    ([("failed: x", 1.0)], "optimal"), ([("optimal", 4.0), ("failed: x", 1.0)], "optimal"), ([("optimal", s) for s in (7.0, 6.0, 5.5)], "failed: y"))]
R.check("a re-solve that fails never replaces a solved plan, however low its score; null: a failed plan is replaced by what follows",
        _cbs_bad == [(1, 5.0, 5.0), (2, 4.0, 4.0), (3, 5.5, 5.5)], repr(_cbs_bad))
_cbs_ref = [
    _cbs_loop((True, False), [("optimal", 6.0, 0.0)], first_refused=2.0),
    _cbs_loop((True, False), [("optimal", 4.0, 2.0)], first_refused=0.0),
    _cbs_loop((True, False), [("optimal", 6.0, 2.0)], first_refused=2.0),
    _cbs_loop((True, False), [("optimal", 4.0, 2.0)], first_refused=2.0),
    _cbs_loop((True, False), [("failed: x", 1.0, 0.0)], first_refused=2.0),
    _cbs_loop((True, False), [("optimal", 6.0, 2.0)], first="failed: y", first_refused=0.0),
]
R.check("a plan that sends less heat into a full store beats one whose lower score credits refused draw; equal refusal ranks by objective and a failed solve never wins",
        _cbs_ref == [(1, 6.0, 6.0), (1, 5.0, 5.0), (1, 5.0, 5.0), (1, 4.0, 4.0), (1, 5.0, 5.0), (1, 6.0, 6.0)], repr(_cbs_ref))


# R12-OWNER-COMBI-LAYERED: no descent prices a store's shortfall, so the price ladder, its null and the priced twin are gone.
_cbs_free = {px: _cbs_solve(23.0, px, 55.0) for px in ((0.0, 0.0), (-0.3, -0.3), (-0.2, 0.0))}
R.check("a day whose every price is 0, or below it, is solved as any other: a plan, no hot water missed beyond full power",
        all(r.status == "optimal" and r.dhw_breach_cost <= _cbs_full_breach(r, o) + 1e-6 for r, o in _cbs_free.values()),
        repr({px: (r.status, round(r.dhw_breach_cost, 2), round(_cbs_full_breach(r, o), 2)) for px, (r, o) in _cbs_free.items()}))

# --- R12-NZONE-SOLVER: each zone group's own comfort figures ------------------
R.section("The work limit counts what one start after the other runs")
from functools import partial as _wl_partial  # noqa: E402
from heatpump_optimizer.lockstep import run_together as _wl_together  # noqa: E402


def _wl_house(run_in_order, outlet, outdoor, slab, phase):
    """A two-floor house under a low supply ceiling: its plan, its work against the limit, and how each start ran."""
    ran, spent, h, descend = [], [], np.arange(48) / 4, _dsp_om._multi_start_minimize

    def descended(*args, **kwargs):
        res = descend(*args, **kwargs)
        spent.append(res.evaluations)
        return res

    def noted(work, count):
        def start(index, law, shared):
            out = work(index, law, shared)
            ran.append((index, law, out[1]))
            return out
        return run_in_order(start, count)

    opt = _DspOpt(
        _DspTM(_DspTP(two_zone_enabled=True, dhw_enabled=True, pump_max_outlet_c=outlet, heat_loss_coefficient=0.25)),
        _DspCfg(horizon_hours=12, time_step_minutes=15, target_temp=21.0, min_temp=20.0, max_temp=23.0))
    with _sa_mk.patch.object(_dsp_om, "run_in_order", noted), _sa_mk.patch.object(_dsp_om, "_multi_start_minimize", descended):
        res = opt.optimize(inputs=solve_inputs(
            initial_state=_UnState(room_temperature=20.5, slab_temperature=slab, upper_floor_temperature=20.5,
                                       lower_floor_temperature=20.5, buffer_tank_temperature=30.0, dhw_temperature=45.0),
            prices=1.2 + 0.8 * np.sin(2 * np.pi * (h - phase) / 12), outdoor_temps=np.full(48, outdoor), wind_speeds=np.zeros(48),
            precipitation=np.zeros(48), solar_radiation=np.zeros(48), start_time=datetime(2026, 1, 15)))
    return np.asarray(res.power_schedule).tobytes(), sum(spent), ran


def _wl_alone(work, count):
    """``run_in_order`` as it was before the starts ran side by side."""
    ran = []
    for i in range(count):
        ran += _wl_together([_wl_partial(work, i, any(not isinstance(o, Exception) and o[1] for o in ran))])
    return ran


_wl_pairs = [(_wl_house(_dsp_om.run_in_order, *house), _wl_house(_wl_alone, *house))
             for house in ((31.0, 0.0, 23.0, 3), (30.5, 2.0, 22.0, 3), (31.5, 2.0, 22.0, 0), (31.5, 2.0, 23.0, 3))]
_wl_twice = [{i for i, law, _ in side[2] if law and (i, False, False) in side[2]} for side, _ in _wl_pairs]
_wl_turned = [[i for i, law, turned in side[2] if turned and not law] for side, _ in _wl_pairs]
R.check(
    "starts side by side ship the plan of one after the other and spend the same of the work limit, where starts ran twice and where one turned behind another",
    all(side[:2] == one[:2] and side[1] > 0 for side, one in _wl_pairs) and any(_wl_twice) and any(len(t) > 1 for t in _wl_turned)
    and all(len(one[2]) < len(side[2]) for (side, one), twice in zip(_wl_pairs, _wl_twice) if twice),
    f"evaluations {[(side[1], one[1]) for side, one in _wl_pairs]}, twice {_wl_twice}, turned {_wl_turned}",
)

R.section("Zone groups: the comfort figures a group stores (R12-NZONE-SOLVER)")
import itertools as _nz_it  # noqa: E402
from dataclasses import replace as _nz_replace  # noqa: E402

from heatpump_optimizer import away as _nz_away, price_tiles as _nz_tiles, whatif as _nz_whatif  # noqa: E402
from heatpump_optimizer.zone_groups import ZoneGroupSpec as _NzSpec, serialize_zone_groups as _nz_stored  # noqa: E402

_NZ_DAY = datetime(2026, 12, 24)  # a Thursday
_NZ_GONE = _nz_away.AwayState(active=True, target_temperature=16.0)
_NZ_TANK = SimpleNamespace(dhw_min_temp=45.0, dhw_idle_min_temp=40.0)
_NZ_HOLIDAY = {"holiday_dates": frozenset({_NZ_DAY.date()}), "holiday_comfort_day": 17.0, "holiday_comfort_night": 16.0}
_NZ_GROUPS = {
    "none": {},
    "cold": {"comfort_min_c": 16.0, "comfort_day_c": 17.0, "comfort_night_c": 16.5},
    "warm": {"comfort_min_c": 21.0, "comfort_day_c": 22.5, "comfort_night_c": 22.0},
    "store": {"comfort_min_c": 13.0, "comfort_day_c": 14.0, "comfort_night_c": 14.0},
    "low": {"comfort_min_c": 24.0},
    "high": {"comfort_max_c": 18.0},
}


def _nz_house(groups=_NZ_GROUPS, **figures):
    """The configuration a stored group list gives, through the entry's one parse."""
    stored = _nz_stored([_NzSpec(name, name, **own) for name, own in groups.items()])
    return _nz_replace(_DspCfg.from_mapping({"zone_groups": stored}), **figures)


def _nz_figures(config):
    """Day target, day floor, night target, night floor on the test's date."""
    return tuple(round(f, 2) for hour in (12, 2) for when in [_NZ_DAY.replace(hour=hour)]
                 for f in (config.get_comfort_temp(hour, when), config.get_temp_bounds(hour, when)[0]))


def _nz_solved(config, state=None, widen_by=()):
    """solve_bands' figures: the house's, then by group those of a group that stores them all."""
    bands = _nz_away.solve_bands(config, _NZ_TANK, state, widen_by)[0]
    house = _nz_replace(config, **bands)
    return _nz_figures(house), {
        zone.group_id: _nz_figures(_nz_replace(house, **{k: v for k, v in entry.items() if k != "mold_cap_c"}))
        for zone, entry in zip(house.zones, house.zone_bands)}


# Read off the approved design's table, each figure written out by hand:
# (house figures, mode, widening, house, {group: figures}).
_NZ_CASES = (
    ({}, None, (), (21.0, 19.0, 19.5, 18.5),
     {"cold": (17.0, 16.0, 16.5, 15.5), "warm": (22.5, 21.0, 22.0, 20.5), "store": (14.0, 13.0, 14.0, 12.5)}),
    ({}, None, (1.5,), (21.0, 17.5, 19.5, 17.0),
     {"cold": (17.0, 15.0, 16.5, 15.0), "store": (14.0, 13.0, 14.0, 12.5)}),
    ({"min_temp": 17.0}, None, (1.5,), (21.0, 15.5, 19.5, 15.0), {"cold": (17.0, 15.0, 16.5, 15.0)}),
    ({}, None, (1.5, 1.0), (21.0, 16.5, 19.5, 16.0), {"cold": (17.0, 15.0, 16.5, 15.0)}),
    ({}, _NZ_GONE, (), (16.0, 16.0, 16.0, 15.5),
     {"cold": (16.0, 16.0, 16.0, 15.5), "warm": (16.0, 16.0, 16.0, 15.5), "store": (14.0, 13.0, 14.0, 12.5)}),
    ({}, _NZ_GONE, (1.5,), (16.0, 15.0, 16.0, 15.0), {"cold": (16.0, 15.0, 16.0, 15.0)}),
    (_NZ_HOLIDAY, None, (), (17.0, 17.0, 16.0, 16.0),
     {"cold": (17.0, 16.0, 16.0, 15.5), "warm": (17.0, 17.0, 16.0, 16.0),
      "store": (14.0, 13.0, 14.0, 12.5)}),
)
_nz_got = [_nz_solved(_nz_house(**figures), state, widen) for figures, state, widen, _, _ in _NZ_CASES]
R.check(
    "a group's own figures take the rules of economy, an open window, away and a holiday; the group that "
    "stores none is the house in each (null)",
    all(house == want_house and groups["none"] == house and all(groups[g] == f for g, f in want.items())
        for (house, groups), (_, _, _, want_house, want) in zip(_nz_got, _NZ_CASES)),
    repr(_nz_got),
)


def _nz_entries(config, state=None, widen_by=()):
    bands = _nz_away.solve_bands(config, _NZ_TANK, state, widen_by)[0]
    return dict(zip((z.group_id for z in config.zones), bands["zone_bands"]))


_nz_weekend = {"comfort_temp_day_weekend": 22.0, "comfort_temp_night_weekend": 20.5, "max_temp": 24.0}
_nz_plain = _nz_entries(_nz_house(**_nz_weekend))
R.check(
    "a group's entry holds only the fields its stored figures decide: a weekend figure moves with the "
    "everyday one, inside the group's bounds, and a group that stores none has an empty entry",
    _nz_plain == {
        "none": {}, "low": {"min_temp": 24.0}, "high": {"max_temp": 18.0, "mold_cap_c": 18.0},
        "cold": {"min_temp": 16.0, "comfort_temp_day": 17.0, "comfort_temp_day_weekend": 18.0, "target_temp": 17.0,
                 "comfort_temp_night": 16.5, "comfort_temp_night_weekend": 17.5, "mold_cap_c": 17.0},
        "warm": {"min_temp": 21.0, "comfort_temp_day": 22.5, "comfort_temp_day_weekend": 23.5, "target_temp": 22.5,
                 "comfort_temp_night": 22.0, "comfort_temp_night_weekend": 23.0, "mold_cap_c": 22.5},
        "store": {"min_temp": 13.0, "comfort_temp_day": 14.0, "comfort_temp_day_weekend": 15.0, "target_temp": 14.0,
                  "comfort_temp_night": 14.0, "comfort_temp_night_weekend": 15.0, "mold_cap_c": 14.0}},
    repr(_nz_plain),
)
_nz_bounded = _nz_entries(_nz_house({
    "low": {"comfort_min_c": 24.0, "comfort_day_c": 25.0}, "high": {"comfort_max_c": 18.0, "comfort_night_c": 17.0},
    "under": {"comfort_max_c": 18.0, "comfort_night_c": 18.0},
    "wide": {"comfort_max_c": 25.0, "comfort_night_c": 17.0}}, comfort_temp_night_weekend=15.0))
R.check(
    "a bound the group does not store stays 0.5 K from the one it does, on both sides",
    _nz_bounded["low"]["comfort_temp_day"] == _nz_bounded["low"]["target_temp"] == 24.5
    and _nz_bounded["high"]["comfort_temp_night"] == 17.5
    and _nz_bounded["under"]["comfort_temp_night"] == 18.0
    and _nz_bounded["wide"]["comfort_temp_night"] == 19.0
    and _nz_bounded["under"]["comfort_temp_night_weekend"] == 17.5,
    repr(_nz_bounded),
)
_nz_left = _nz_entries(_nz_house(), _NZ_GONE, (1.5,))
R.check(
    "the mold guard's cap is the group's target before away; away and economy move the rest",
    [_nz_left[g].get("mold_cap_c") for g in ("none", "low", "cold", "warm", "store", "high")]
    == [None, None, 17.0, 22.5, 14.0, 18.0]
    and _nz_left["low"] == {"unwidened_min_temp": 16.0, "min_temp": 15.0}
    and _nz_left["warm"]["target_temp"] == 16.0,
    repr(_nz_left),
)
R.check(
    "a house that stores no groups solves with the fields it had before groups existed (null)",
    all("zone_bands" not in _nz_away.solve_bands(_DspCfg(), _NZ_TANK, state, widen)[0]
        for state, widen in _nz_it.product((None, _NZ_GONE), ((), (1.5,))))
    and _DspCfg.from_mapping({}) == _DspCfg.from_mapping({"zone_groups": []})
    and _DspCfg.from_mapping({}).zones == (),
)

_nz_tile_house = _nz_replace(_nz_house(), **_nz_away.solve_bands(_nz_house(), _NZ_TANK)[0])
_nz_asks = dict(_nz_tiles.specs(_nz_tile_house, 6.0))
_nz_null_asks = dict(_nz_tiles.specs(_DspCfg(), 6.0))
_nz_shifts = [_nz_whatif.scratch_copies(_nz_tile_house, _DspTP(), ask)[0] for ask in _nz_asks.values()]
R.check(
    "a degree tile on a house with groups also asks for the degree its groups move by, and the scratch "
    "configuration takes it beside the bands; the cap tile and a house without groups ask as before (null)",
    [c.zone_shift_c for c in _nz_shifts] == [-1.0, 1.0, 0.0]
    and all(c.zone_bands == _nz_tile_house.zone_bands != () for c in _nz_shifts)
    and {name: {k: v for k, v in ask.items() if k != "zone_shift_c"} for name, ask in _nz_asks.items()} == _nz_null_asks
    and not any("zone_shift_c" in ask for ask in _nz_null_asks.values()),
    repr(_nz_asks),
)


def _nz_hubs(stored):
    c = Coord(FakeHass({}), _DsFakeEntry({"zone_groups": stored}))
    return c._solve_hubs(4)[0]


_nz_list = _nz_stored([_NzSpec(name, name, **own) for name, own in _NZ_GROUPS.items()])
_nz_live = _nz_hubs(_nz_list)
R.check(
    "the scheduled solve's configuration carries the bands of every stored group; a "
    "house without groups carries none (null)",
    len(_nz_live.zone_bands) == len(_nz_live.zones) == len(_NZ_GROUPS)
    and _nz_live.zone_bands[1]["min_temp"] == 16.0
    and _nz_hubs([]).zone_bands == (),
    repr(_nz_live.zone_bands),
)

# What the solve reads back: one configuration per group, an override included.
from heatpump_optimizer import rooms as _nz_rooms, zone_solver as _nz_zs  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState as _NzState, WeatherSeries as _NzWeather  # noqa: E402
from profiles import house as _nz_plant, solve_inputs as _nz_inputs  # noqa: E402

_NZ_TARGETS = (*_nz_zs._DAY_TARGETS, *_nz_zs._NIGHT_TARGETS)
_NZ_BOUNDS = ("min_temp", "max_temp", "unwidened_min_temp")


def _nz_banded(config, state=None, widen_by=()):
    return _nz_replace(config, **_nz_away.solve_bands(config, _NZ_TANK, state, widen_by)[0])


def _nz_read(config, ask):
    """The house's configuration and each group's after the real scratch_copies."""
    scratch = _nz_whatif.scratch_copies(config, _DspTP(), ask)[0]
    return scratch, dict(zip((z.group_id for z in scratch.zones), _nz_zs.zone_configs(scratch)))


_nz_asked = _nz_house({
    "none": {}, "own": _NZ_GROUPS["cold"], "low": {"comfort_min_c": 22.0}})
_nz_house_ask = {"min_temp": 18.0, "comfort_temp_day": 19.0}
_nz_tile_asks = dict(_nz_tiles.specs(_nz_banded(_nz_asked), 6.0))
# The approved design's table: (configuration, ask, house, own, low), each day target, day floor, night floor.
_NZ_ASKS = (
    (_nz_banded(_nz_asked), {}, (21.0, 19.0, 18.5), (17.0, 16.0, 15.5), (22.0, 22.0, 21.5)),
    (_nz_banded(_nz_asked), _nz_tile_asks["target_minus_1"], (20.0, 19.0, 18.5), (16.0, 16.0, 15.5), (21.0, 22.0, 21.5)),
    (_nz_banded(_nz_asked), _nz_tile_asks["target_plus_1"], (22.0, 19.0, 18.5), (18.0, 16.0, 15.5), (23.0, 22.0, 21.5)),
    (_nz_asked, _nz_house_ask, (19.0, 18.0, 17.5), (17.0, 16.0, 15.5), (22.0, 22.0, 21.5)),
    (_nz_banded(_nz_asked, _NZ_GONE), {}, (16.0, 16.0, 15.5), (16.0, 16.0, 15.5), (16.0, 16.0, 15.5)),
    (_nz_banded(_nz_asked, _NZ_GONE), _nz_house_ask, (19.0, 18.0, 17.5), (16.0, 16.0, 15.5), (19.0, 16.0, 15.5)),
)


def _nz_three(config):
    day, floor, _, night_floor = _nz_figures(config)
    return day, floor, night_floor


_nz_answers = [(_nz_three(house), *(_nz_three(groups[g]) for g in ("none", "own", "low")))
               for house, groups in (_nz_read(config, ask) for config, ask, *_ in _NZ_ASKS)]
R.check(
    "an ask reaches a group as saving it would: one without the figure follows the house, one with its own "
    "keeps it, and a degree tile moves both",
    _nz_answers == [(house, house, own, low) for _, _, house, own, low in _NZ_ASKS],
    repr(_nz_answers),
)
_nz_gaps = _nz_zs.zone_configs(_nz_house({"low": {"comfort_min_c": 24.0}, "high": {"comfort_max_c": 18.0}}))
R.check(
    "a group that stores one bound past the house's other keeps a band 0.5 K wide",
    [(c.min_temp, c.max_temp, c.comfort_temp_day) for c in _nz_gaps] == [(24.0, 24.5, 24.0), (17.5, 18.0, 18.0)],
    repr([(c.min_temp, c.max_temp, c.comfort_temp_day) for c in _nz_gaps]),
)
_nz_low_wide = _nz_zs.zone_configs(_nz_banded(_nz_house({"high": {"comfort_max_c": 18.0}}), None, (1.5,)))[0]
R.check(
    "economy on a group that stores only a maximum: its night floor stops where the house's floor, cut 0.5 K under that maximum, puts it",
    (_nz_low_wide.min_temp, _nz_low_wide.unwidened_min_temp, _nz_low_wide.max_temp) == (17.5, 17.5, 18.0),
    repr((_nz_low_wide.min_temp, _nz_low_wide.unwidened_min_temp, _nz_low_wide.max_temp)),
)
_nz_low_holiday = _nz_zs.zone_configs(_nz_house({"low": {"comfort_min_c": 22.0, "comfort_max_c": 23.0}}, **_NZ_HOLIDAY))[0]
R.check(
    "the house's holiday setback reaches a group whose stored minimum is above it, as it does the house",
    _nz_figures(_nz_low_holiday) == (17.0, 17.0, 16.0, 16.0),
    repr(_nz_figures(_nz_low_holiday)),
)

# Every subset of a group's four figures at two levels, on a plain and a full schedule.
_nz_many = {
    f"g{i}": {key: value for key, value, on in zip(
        ("comfort_min_c", "comfort_night_c", "comfort_day_c", "comfort_max_c"), level, mask) if on}
    for i, (level, mask) in enumerate(_nz_it.product(
        ((16.0, 16.5, 17.0, 18.0), (20.0, 21.0, 22.0, 24.0)), _nz_it.product((0, 1), repeat=4)))}
_nz_rich = {**_NZ_HOLIDAY, "comfort_temp_day_weekend": 22.0, "comfort_temp_night_weekend": 20.5}


def _nz_moves(config, base, ask, step):
    """The groups with a target the tile does not move by ``step``, or a bound it moves."""
    before, after = _nz_read(config, {})[1], _nz_read(base, ask)[1]
    return [g for g, was in before.items() if any(
        (value := getattr(was, n)) is not None and abs(getattr(after[g], n) - value - step) > 1e-9 for n in _NZ_TARGETS)
        or any(getattr(was, n) != getattr(after[g], n) for n in _NZ_BOUNDS)]


_nz_still, _nz_unshifted, _nz_inverted = [], 0, []
for _nz_schedule, _nz_state, _nz_widen in _nz_it.product(({}, _nz_rich), (None, _NZ_GONE), ((), (1.5,))):
    _nz_cfg = _nz_house(_nz_many, **_nz_schedule)
    _nz_rec = _nz_banded(_nz_cfg, _nz_state, _nz_widen)
    _nz_inverted += [c for c in _nz_zs.zone_configs(_nz_rec) if c.min_temp > c.max_temp]
    for _nz_name, _nz_step in (("target_minus_1", -1.0), ("target_plus_1", 1.0)):
        _nz_ask = dict(_nz_tiles.specs(_nz_rec, 6.0))[_nz_name]
        _nz_still += _nz_moves(_nz_rec, _nz_rec, _nz_ask, _nz_step)
        if _nz_state is None and not _nz_widen:  # the what-if of a house at home applies no bands
            _nz_still += _nz_moves(_nz_cfg, _nz_cfg, _nz_ask, _nz_step)
        _nz_unshifted += len(_nz_moves(_nz_rec, _nz_rec, {k: v for k, v in _nz_ask.items() if k != "zone_shift_c"}, _nz_step))
R.check(
    "a degree tile moves every target of every group by its degree and no bound, with bands and without; "
    "without the shift it misses groups (control), and no floor stands over its ceiling",
    not _nz_still and _nz_unshifted > 100 and not _nz_inverted,
    f"unmoved {_nz_still[:5]} without the shift {_nz_unshifted} inverted {len(_nz_inverted)}",
)
_nz_saved = [
    (ask, g) for ask in ({"comfort_temp_day": 19.0}, {"min_temp": 17.0}, {"max_temp": 22.0}, {"target_temp": 20.0}, _nz_house_ask)
    for g, got in _nz_read(_nz_house(_nz_many, **_nz_rich), ask)[1].items()
    if any(getattr(got, n) != getattr(_nz_read(_nz_banded(_nz_house(_nz_many, **{**_nz_rich, **ask})), {})[1][g], n)
           for n in (*_NZ_TARGETS, "min_temp", "max_temp"))]
R.check("on a house that is not away an ask equals saving the setting and solving", not _nz_saved, repr(_nz_saved[:4]))
_nz_drop_cfg = _nz_banded(_nz_house(), _NZ_GONE, (1.5,))
R.check(
    "away's drop is each group's own: its floor before away less its floor before any widening",
    _nz_zs.zone_away_drops(_nz_drop_cfg, 3.0) == [3.0, 0.0, 5.0, 0.0, 8.0, 1.5]
    and _nz_zs.zone_away_drops(_nz_house(), None) == [None] * 6,
    repr(_nz_zs.zone_away_drops(_nz_drop_cfg, 3.0)),
)


# The solver on groups. A plant of ``groups`` in a house of the shared profile.
def _nz_opt(groups, dhw=False, config=None, **plant):
    stored = {**_nz_plant(dhw=dhw, **plant), "zone_groups": _nz_stored(groups)}
    params = _DspTP.from_config(stored)
    params.dhw_enabled = dhw
    return _DspOpt(_DspTM(params), config or _DspCfg.from_mapping(stored))


def _nz_emitter(slab):
    return {"emitter_kind": "slab", "slab_mass_kwh_per_k": 4.0, "slab_transfer_kw_per_k": 0.4} if slab else {}


def _nz_pair(slab, warm=21.0, cool=19.0):
    """Two equal groups that differ in their targets alone."""
    return [_NzSpec(g, g, thermal_mass_kwh_per_k=3.0, adjacency=((other, 0.2),), comfort_day_c=day, comfort_night_c=day,
                    comfort_min_c=day - 2.0, **_nz_emitter(slab))
            for g, other, day in (("a", "b", warm), ("b", "a", cool))]


def _nz_calm(n, out):
    return _NzWeather(outdoor_temps=np.full(n, out), wind_speeds=np.zeros(n), precipitation=np.zeros(n),
                      solar_radiation=np.zeros(n))


_NZ_START = _NzState(room_temperature=20.0, slab_temperature=23.0, upper_floor_temperature=20.0,
                     lower_floor_temperature=20.0, buffer_tank_temperature=35.0, outdoor_temperature=-5.0)
_NZ_VALVED = {"mixing_valve_mode": "smart_read", "buffer_tank_volume": 500.0}


def _nz_held(opt, out=-5.0):
    return _dsp_om._level_held_state(opt.model, _NZ_START, _nz_calm(4, out), opt.target)


def _nz_steady_kw(opt, targets, out=-5.0):
    """The steady need by hand: each group's loss to outdoors, less the gains; the exchange cancels in the sum."""
    p = opt.model.params
    share = p.house_heat_loss_base * p.house_heat_loss_scale / len(targets)
    return sum(share * (t - out) for t in targets) - p.internal_gains


_nz_refs = {}
for _nz_slab, _nz_plant_kw, (_nz_w, _nz_c) in _nz_it.product((False, True), ({}, _NZ_VALVED), ((21.0, 19.0), (21.0, 21.0))):
    _nz_o = _nz_opt(_nz_pair(_nz_slab, _nz_w, _nz_c), **_nz_plant_kw)
    _nz_h = _nz_held(_nz_o)
    _nz_kw = _nz_zs.thermostat_demand_kw(_nz_o.model, _nz_h, _nz_h.zone_temperatures, (-5.0, 0.0, 0.0, 0.0), 0.25)
    _nz_refs[_nz_slab, bool(_nz_plant_kw), _nz_c] = (
        _nz_h.zone_temperatures, round(_nz_kw - _nz_steady_kw(_nz_o, (_nz_w, _nz_c)), 9))
R.check(
    "the level reference holds each group at its own target and draws the steady need there: direct and slab, "
    "valved and not; the house of equal targets is the null",
    all(temps == (21.0, cool) and off == 0.0 for (_, _, cool), (temps, off) in _nz_refs.items()),
    repr(_nz_refs),
)
# The booked reference opens settled (ruling 2026-12-24): the stock two floors and the same house stored as two
# groups book the same day, at the same temperatures. One group opens level. A store room no emitter heats settles too:
# opened level, the reference buys the heat that room loses all day and books it as drift.
from heatpump_optimizer.zone_groups import legacy_zone_groups as _nz_floors_of  # noqa: E402
_nz_same = {}
for _nz_name, _nz_plant_kw in (("none", {}), ("valve", _NZ_VALVED), ("direct slab", {**_NZ_VALVED, "topology_layout": "valve_upper_direct_slab"})):
    _nz_stock = _DspTP.from_config(_nz_plant(dhw=False, two_zone=True, **_nz_plant_kw))
    _nz_ends = []
    for _nz_o in (_DspOpt(_DspTM(_nz_stock), _DspCfg()), _nz_opt(_nz_floors_of(_nz_stock), config=_DspCfg(), two_zone=True, **_nz_plant_kw)):
        _nz_h = _dsp_om._thermostat_held_state(_nz_o.model, _NZ_START, _nz_calm(4, -5.0), _nz_o.target)
        _nz_kw, _nz_e = _nz_o._compute_baseline_power(_nz_calm(96, -5.0), _NZ_START, 0.25)
        _nz_ends.append([_nz_h.upper_floor_temperature, _nz_h.lower_floor_temperature, _nz_h.slab_temperature,
                         float(_nz_kw.sum()) * 0.25, _nz_e.upper_floor_temperature, _nz_e.lower_floor_temperature])
    _nz_same[_nz_name] = _nz_ends
_nz_solo = _nz_opt([_NzSpec("a", "a", **_nz_emitter(True))])
R.check(
    "two floors and the same house as two groups open the reference alike and book the same day, without a valve, "
    "behind one and around one; one group opens level",
    all(np.allclose(stock, groups, atol=1e-3) and abs(stock[0] - stock[1]) > 0.1 for stock, groups in _nz_same.values())
    and _dsp_om._thermostat_held_state(_nz_solo.model, _NZ_START, _nz_calm(4, -5.0), _nz_solo.target) == _nz_held(_nz_solo),
    repr(_nz_same),
)
_nz_moved = {}
for _nz_name, _nz_plant_kw in (("none", {}), ("valve", _NZ_VALVED)):
    _nz_o = _nz_opt([_nz_pair(True)[0], _nz_replace(_nz_pair(True)[1], emitter_share=0.0)], **_nz_plant_kw)
    for _nz_way, _nz_h in (("settled", _dsp_om._thermostat_held_state(_nz_o.model, _NZ_START, _nz_calm(4, -5.0), _nz_o.target)),
                           ("level", _nz_held(_nz_o))):
        _, _nz_e = _nz_o._compute_baseline_power(_nz_calm(96, -5.0), _NZ_START, 0.25, start=_nz_h)
        _nz_moved[_nz_name, _nz_way] = float(np.abs(np.subtract(_nz_e.zone_temperatures, _nz_h.zone_temperatures)).max())
R.check(
    "a house with a store room no emitter heats opens the reference settled: a day later no group has moved, and "
    "opened level one has",
    all(k < 0.1 if way == "settled" else k > 0.5 for (_, way), k in _nz_moved.items()),
    repr(_nz_moved),
)

_nz_o = _nz_opt(_nz_pair(True))
_nz_h, _nz_l = _dsp_om._thermostat_held_state(_nz_o.model, _NZ_START, _nz_calm(4, -5.0), _nz_o.target), _nz_held(_nz_o)
R.check(
    "groups open settled whatever the two-floor flag says",
    abs(_nz_h.zone_temperatures[1] - _nz_l.zone_temperatures[1]) > 0.5 and _nz_l.zone_temperatures == (21.0, 19.0),
    f"{_nz_h.zone_temperatures} {_nz_l.zone_temperatures}",
)
# A group warmer than the water draws nothing, and a tank over the curve feeds no more than the curve.
from heatpump_optimizer import valve_store as _nz_vs  # noqa: E402
_nz_sunny = [_nz_replace(g, solar_share=share, adjacency=()) for g, share in zip(_nz_pair(False), (1.0, 0.0))]
_nz_o = _nz_opt(_nz_sunny, **_NZ_VALVED)
_nz_sky0 = (5.0, 0.0, 0.0, 600.0)
_nz_rows = _nz_vs._valve_draw_circuits(_nz_o.model, _NZ_START, *_nz_sky0[:3])
_nz_cool, _nz_hot, _nz_top0 = (_nz_vs._settled_groups(_nz_o.model, _NZ_START, _nz_sky0, _nz_rows, level) for level in (15.0, 60.0, _nz_rows[0][1]))
_nz_p, _nz_u = _nz_o.model.params, _nz_zs.demand_terms(_nz_o.model, _nz_zs.zone_table(_nz_o.model.params), *_nz_sky0[1:])[0]
R.check(
    "a settled group the sun holds above the water draws nothing and stands where its gains hold it; a tank over the curve feeds the curve",
    abs(_nz_cool[0].zone_temperatures[0] - (5.0 + (_nz_u[1] + _nz_u[2]) / _nz_u[0])) < 1e-9 and _nz_cool[0].zone_temperatures[0] > 15.0
    and _nz_cool[0].zone_temperatures[1] < 15.0 < _nz_rows[0][1] < 60.0 and _nz_hot == _nz_top0,
    f"{_nz_cool} {_nz_hot} {_nz_rows}",
)

# One pump feeds both groups in a fixed split, so the reference can keep both only where the split is their needs'.
_nz_drift = {}
for _nz_slab in (False, True):
    _nz_o = _nz_opt(_nz_pair(_nz_slab))
    _nz_p = _nz_o.model.params
    _nz_side = _nz_p.house_heat_loss_scale * _nz_p.house_heat_loss_base / 2.0 + 0.4  # a kelvin of loss, two of exchange
    _nz_need = [_nz_steady_kw(_nz_o, (21.0, 19.0)) / 2.0 + side for side in (_nz_side, -_nz_side)]
    _nz_o = _nz_opt([_nz_replace(g, emitter_share=kw) for g, kw in zip(_nz_pair(_nz_slab), _nz_need)])
    _nz_kw, _nz_end = _nz_o._compute_baseline_power(_nz_calm(96, -5.0), _NZ_START, 0.25)
    _nz_drift[_nz_slab] = (np.ptp(_nz_kw), max(abs(t - own) for t, own in zip(_nz_end.zone_temperatures, (21.0, 19.0))))
R.check(
    "a day of the reference from its held state stays there: a level draw and each group at its target",
    all(swing < 0.02 and off < 0.05 for swing, off in _nz_drift.values()),
    repr(_nz_drift),
)


def _nz_weak(slab):
    opt = _nz_opt(_nz_pair(slab))
    opt.model.params.max_electrical_power = 1.0
    return opt


def _nz_unreachable(opt, held):
    need = _nz_zs.thermostat_demand_kw(opt.model, held, held.zone_temperatures, (-15.0, 0.0, 0.0, 0.0), 0.25)
    return _dsp_om._held_unreachable(opt.model, held, need, (-15.0, 0.0, 0.0, 0.0), None)


_nz_sags = {}
for _nz_slab in (False, True):
    _nz_o = _nz_weak(_nz_slab)
    _nz_h = _nz_held(_nz_o, -15.0)
    _nz_t = max(_nz_h.zone_temperatures)
    _nz_up = _nz_zs.held_zones(_nz_o.model, _NZ_START, (-15.0, 0.0, 0.0, 0.0), tuple(min(t, _nz_t + 0.01) for t in (21.0, 19.0)))
    _nz_sags[_nz_slab] = (_nz_h.zone_temperatures, _nz_unreachable(_nz_o, _nz_h), _nz_unreachable(_nz_o, _nz_up))
R.check(
    "with too small a pump the held groups sag to the highest state the step can hold, none above its own target",
    all(t[0] < 21.0 and t[1] <= 19.0 and t[1] == min(19.0, t[0]) and not here and above
        for t, here, above in _nz_sags.values()),
    repr(_nz_sags),
)
# A warm evening: outdoors 18 C, a room at 21 beside a store at 16. A pump that makes nothing leaves the sag where
# no group draws on another, at the coldest target and not at the outdoor temperature above it.
_nz_o = _nz_opt([_nz_replace(g, solar_share=1.0) for g in _nz_pair(False, 21.0, 16.0)])
_nz_o.model.params.max_electrical_power, _nz_o.model.params.internal_gains = 1e-6, 0.0
_nz_mild = _nz_held(_nz_o, 18.0).zone_temperatures
R.check(
    "the sag's search opens at the coldest target where outdoors is warmer than it",
    max(_nz_mild) < 16.1,
    repr(_nz_mild),
)

_nz_stock1 = _DspOpt(_DspTM(_DspTP.from_config(_nz_plant())), _DspCfg())
_nz_stock1.model.params.max_electrical_power = 1.0
_nz_one = _dsp_om._level_held_state(_nz_stock1.model, _NZ_START, _nz_calm(4, -15.0), 21)
_nz_leads = [np.zeros(3)]
R.check(
    "null: one zone without groups sags to one temperature under a small pump, and its solve descends its own starts alone",
    _nz_one.room_temperature < 20.0 and _nz_one.zone_temperatures is None
    and _dsp_om._with_group_continuation(_nz_stock1, 0, (None, None), [], _nz_leads, 1) is _nz_leads,
    f"{_nz_one.room_temperature}",
)

# Behind the valve with a pump large enough, the curve's top is the ceiling. Two level groups settle there, as two
# floors do; a store room it would heat past its own target is not left there, and the sag caps it.
_nz_tops = {}
for _nz_c in (21.0, 14.0):
    _nz_o = _nz_opt(_nz_pair(False, 21.0, _nz_c), **_NZ_VALVED, mixing_valve_target=15.0)
    _nz_o.model.params.max_electrical_power = 50.0
    _nz_at = _nz_zs.held_zones(_nz_o.model, _NZ_START, (-15.0, 0.0, 0.0, 0.0), _nz_o.target)
    _nz_at.buffer_tank_temperature = 60.0
    _nz_top = _dsp_om._held_at_valve_top(_nz_o.model, _nz_at, 1e3, (-15.0, 0.0, 0.0, 0.0), None)
    _nz_tops[_nz_c] = (None if _nz_top is None else max(_nz_top.zone_temperatures) < 21.0, _nz_held(_nz_o, -15.0).zone_temperatures[1])
R.check(
    "where the valve's curve is the ceiling, groups settle at it only while none passes its own target",
    _nz_tops[21.0][0] is True and _nz_tops[14.0][0] is None and _nz_tops[14.0][1] <= 14.0,
    repr(_nz_tops),
)

_nz_o = _nz_opt(_nz_pair(True))
_nz_sky = (-5.0, 3.0, 0.0, 100.0)
_nz_short = [_nz_zs.shortfall_kw(_nz_o.model, _nz_o.target, (t, t), _nz_sky, None)
             for t in ((21.0, 19.0), (21.0, 18.0), (22.0, 18.0))]
_nz_ua = _nz_zs.demand_terms(_nz_o.model, _nz_zs.zone_table(_nz_o.model.params), *_nz_sky[1:])[1][0]
R.check(
    "a plan that gives each group its own target has no comfort shortfall, and one group's warmth does not pay for another's cold",
    _nz_short[0] == 0.0 and abs(_nz_short[1] - _nz_ua) < 1e-9 and _nz_short[2] < _nz_short[1]
    and abs(_nz_short[2] - (_nz_short[1] - _nz_ua)) < 1e-9,
    f"{_nz_short} per kelvin {_nz_ua}",
)

_nz_caps = _nz_zs.zone_caps(_nz_o.model.params, (21.0, 19.0), -5.0)
_nz_sustained = _nz_zs.held_zones(_nz_o.model, _NZ_START, (-5.0, 0.0, 0.0, 0.0), (21.0, 19.0)).zone_slab_temperatures
R.check(
    "stored heat counts each group's air to its own target and its slab to what sustains it, its neighbour's draw included",
    (_nz_caps["air:a"], _nz_caps["air:b"]) == (21.0, 19.0)
    and np.allclose([_nz_caps["slab:a"], _nz_caps["slab:b"]], _nz_sustained, atol=1e-9)
    and _nz_caps["slab:a"] - 21.0 > _nz_caps["slab:b"] - 19.0,
    f"{_nz_caps} {_nz_sustained}",
)

_nz_wide = _nz_zs.zone_table(_nz_opt([_NzSpec("a", "a", ua_share=3.0, area_share=1.0), _NzSpec("b", "b", ua_share=1.0, area_share=3.0)]).model.params)
_nz_wide_p = _nz_opt([_NzSpec("a", "a", ua_share=3.0), _NzSpec("b", "b", ua_share=1.0)]).model.params
_nz_wide_ua = _nz_wide_p.house_heat_loss_base * _nz_wide_p.house_heat_loss_scale
R.check(
    "the house's demand is each group's loss at its own target; one figure for the house weighs them by loss; "
    "two floors' room heat over other groups is shared by area, a figure per group is that group's",
    abs(_nz_zs.steady_loss_kw(_nz_wide_p, (21.0, 17.0), -5.0) - _nz_wide_ua * (0.75 * 26.0 + 0.25 * 22.0)) < 1e-9
    and _nz_zs.steady_loss_kw(_nz_wide_p, (21.0, 21.0), -5.0) == _nz_zs.steady_loss_kw(_nz_wide_p, 21.0, -5.0)
    and _nz_zs.ua_mean(_nz_wide_p, (21.0, 17.0)) == 20.0 and _nz_zs.ua_mean(_nz_wide_p, 21.0) == 21.0
    and _nz_zs.zone_room_heat(_nz_wide, (0.1, 0.2)) == (0.1, 0.2)
    and np.allclose(_nz_zs.zone_room_heat(_nz_wide, (0.1, 0.2, 0.1)), (0.1, 0.3)),
    f"{_nz_zs.zone_room_heat(_nz_wide, (0.1, 0.2, 0.1))}",
)
_nz_two_air = np.array([[21.0, 18.9, 21.0, 19.0], [17.0, 17.0, 16.4, 16.0]])
_nz_bound = _nz_zs.binding_room(_nz_two_air, np.array([[19.0] * 3, [16.0] * 3]))
R.check(
    "the binding group is the one with the least margin over its own floor, not the coldest; the first of equals",
    _nz_bound[0].tolist() == [21.0, 18.9, 16.4, 19.0] and _nz_bound[1].tolist() == [19.0, 16.0, 19.0],
    repr(_nz_bound),
)

_nz_weak_slab = [_nz_pair(False)[0], _nz_replace(_nz_pair(True)[1], slab_transfer_kw_per_k=0.001)]
_nz_wp = _nz_opt(_nz_weak_slab).model.params
_nz_wc = _nz_zs.zone_caps(_nz_wp, (21.0, 19.0), -5.0)
def _nz_slab_cap(params, target, out_mean, room_heat_kw=None):
    caps = _dsp_om.slab_settlement_caps(params, target, out_mean, room_heat_kw)
    slabs = [(z.slab_mass, caps[z.slab]) for z in _nz_zs.zone_table(params) if z.slab is not None]
    if not slabs:
        return target
    return slabs[0][1] if len(slabs) == 1 else sum(m * c for m, c in slabs) / sum(m for m, _ in slabs)


_nz_mean = _nz_slab_cap(_nz_o.model.params, 21.0, -5.0)
_nz_alike = _nz_zs.zone_caps(_nz_o.model.params, 21.0, -5.0)
R.check(
    "a direct group has no slab to cap, a weak slab's cap stops at the store's own; the house's one slab cap is the groups' mean by mass",
    set(_nz_wc) == {"air:a", "air:b", "slab:b"} and _nz_wc["slab:b"] == _nz_wp.buffer_max_temp
    and abs(_nz_mean - 0.5 * (_nz_alike["slab:a"] + _nz_alike["slab:b"])) < 1e-9
    and _nz_slab_cap(_nz_opt(_nz_pair(False)).model.params, 21.0, -5.0) == 21.0,
    f"{_nz_wc} {_nz_mean} {_nz_alike}",
)
_nz_tanked = _nz_opt(_nz_pair(True), dhw=True, **_NZ_VALVED)
_nz_full = _nz_replace(_NZ_START, buffer_tank_temperature=50.0, dhw_temperature=55.0)
_nz_owed = {name: _nz_tanked._deferred_energy_cost(
    _nz_full, _nz_replace(_nz_full, **left), np.ones(24), np.full(24, 0.0), include_dhw=True)
    for name, left in (("none", {}), ("buffer", {"buffer_tank_temperature": 40.0}), ("hot water", {"dhw_temperature": 45.0}))}
_nz_tp, _nz_tm = _nz_tanked.model.params, _nz_tanked.model
_nz_priced = {
    "buffer": _nz_tp.buffer_tank_thermal_mass * _dsp_om.heat_price.tank_span_per_cop(_dsp_om._tank_cop(_nz_tm, "buffer", 0.0, None), 40.0, 50.0),
    "hot water": _nz_tp.dhw_store.capacity_kwh_per_c * _dsp_om.heat_price.tank_span_per_cop(_dsp_om._tank_cop(_nz_tm, "dhw", 0.0, None), 45.0, 55.0)}
R.check(
    "beside zone groups the tank and the hot water a plan leaves cold are bought back, each at its own span's COP",
    _nz_owed["none"] == 0.0 and all(abs(_nz_owed[name] - kwh) < 1e-6 for name, kwh in _nz_priced.items()),
    f"{_nz_owed} {_nz_priced}",
)
_nz_stock_caps = [(_nz_slab_cap(_nz_two_p, 21.0, out), _nz_zs.zone_caps(_nz_two_p, 21.0, out)["slab"])
                  for _nz_two_p in (_DspTP.from_config(_nz_plant(two_zone=flag)) for flag in (False, True)) for out in np.linspace(-20.0, 5.0, 60)]
R.check("the house's one slab cap is its zone's own, to the bit, without groups",
        all(a == b for a, b in _nz_stock_caps) and len({a for a, _ in _nz_stock_caps}) > 100, repr(_nz_stock_caps[:2]))
_nz_wood = _nz_opt(_nz_pair(True), **_NZ_VALVED)
_nz_wood.model.params.wood_tank_configured, _nz_wood.model.params.wood_tank_volume = True, 500.0
_nz_ws = [_nz_wood._stored_thermal_energy(_nz_replace(_NZ_START, wood_tank_temperature=t)) for t in (40.0, 50.0)]
R.check(
    "the wood tank beside zone groups is a store of the settlement",
    _nz_wood.model.params.two_tank_modelled and _nz_ws[1] > _nz_ws[0] + 1.0 and abs(_nz_ws[1] - _nz_ws[0] - 10.0 * _nz_wood.model.params.wood_tank_thermal_mass) < 1e-9,
    f"{_nz_wood.model.params.two_tank_modelled} {_nz_ws}",
)

# The K-form against the two-floor functions it replaced, their answers on the same inputs taken from the tree before the move.
_NZ_FROZEN = [
    "0x1.0e7fffffffffbp+7",
    "0x1.01851eb851eb7p-1",
    "0x1.033897396d092p+5",
    "0x1.0ed78d4fdf3b6p+8",
    "0x1.769999999999ap+4",
    "0x1.4d6625d51f878p+1",
]
_nz_two = _DspOpt(_DspTM(_DspTP.from_config({**_nz_plant(two_zone=True), "upper_floor_area_ratio": 0.6})), _DspCfg())
_nz_kstate = _NzState(room_temperature=20.4, upper_floor_temperature=20.4, lower_floor_temperature=19.7,
                      slab_temperature=24.3, buffer_tank_temperature=31.0, outdoor_temperature=-4.0)
_nz_air = np.array([[20.0, 18.2, 23.4, 21.1]]), np.array([[20.0, 19.4, 17.1, 21.9]])
_nz_frozen = [
    *_nz_two._comfort_terms(_nz_air[0][0], *(a[0] for a in _nz_air), np.full(3, 21.0), np.full(3, 19.0), np.full(3, 23.0), np.full(3, 2.0)),
    _nz_zs.thermostat_demand_kw(_nz_two.model, _nz_kstate, 21.0, (-4.0, 5.0, 0.7, 120.0), 0.25),
    _nz_two._stored_thermal_energy(_nz_kstate, caps={"room": 20.0, "slab": 23.0}),
    _nz_slab_cap(_nz_two.model.params, 21.0, -4.0, (0.1, 0.2)),
    _nz_two._terminal_cost(np.linspace(0.5, 1.5, 3), np.full(3, -4.0))[0](*(_nz_air[i][0] for i in (0, 1, 0, 1, 1))),
]
R.check(
    "two floors read the zone table to the bit: comfort, demand, stored heat, slab cap and terminal cost as the older forms had them",
    [float(v).hex() for v in _nz_frozen] == _NZ_FROZEN,
    repr([float(v).hex() for v in _nz_frozen]),
)


def _nz_solve(opt, n=48, out=-2.0, prices=None, state=_NZ_START, **more):
    steps = np.arange(n)
    return opt.optimize(inputs=_nz_inputs(
        initial_state=state, prices=1.0 + 0.8 * np.sin(steps / n * 4 * np.pi) if prices is None else prices,
        outdoor_temps=np.full(n, out), wind_speeds=np.full(n, 2.0), precipitation=np.zeros(n),
        solar_radiation=np.zeros(n), start_time=datetime(2026, 1, 15), **more))


_nz_both = {flag: _nz_solve(_nz_opt(_nz_pair(True), two_zone=flag), n=24) for flag in (False, True)}
_nz_flagged = _nz_both[True]
R.check(
    "groups stored on a house whose two-floor flag is still set take the groups' arm, their ids in order; "
    "no floors, no per-zone setpoints, and the sensor's track is the first group's",
    list(_nz_flagged.zone_temps) == ["a", "b"] and _nz_flagged.zone_trajectories(True) is None
    and _nz_flagged.upper_setpoints == [] and _nz_flagged.sensor_trajectory(True) == _nz_flagged.zone_temps["a"]
    and _nz_flagged.status == _nz_both[False].status == "optimal",
    f"{_nz_flagged.status} {list(_nz_flagged.zone_temps)}",
)
_nz_step = _nz_both[False].settlement_schedule[5]
_nz_mid = [0.5 * (track[5] + track[6]) for track in _nz_both[False].zone_temps.values()]
_nz_so = _nz_opt(_nz_pair(True))
_nz_by_hand = _nz_zs.shortfall_kw(_nz_so.model, (21.0, 19.0), (_nz_mid, _nz_mid), (-2.0, 2.0, 0.0, 0.0), None) / _nz_step["steady_cop"]
R.check(
    "the published settlement books the groups' own shortfall, each against its own target",
    abs(_nz_step["comfort_kw"] - _nz_by_hand) < 1e-9 and _nz_by_hand > 0.0,
    f"{_nz_step} {_nz_by_hand}",
)
_nz_cold_start = _nz_replace(_NZ_START, zone_temperatures=(20.5, 15.0), zone_slab_temperatures=(24.0, 16.0))
_nz_off = _nz_solve(_nz_opt(_nz_pair(True)), n=24, state=_nz_cold_start, space_pins=None,
                    power_caps_extra=np.zeros(24))
_nz_b = np.array(_nz_off.zone_temps["b"][1:])
R.check(
    "the breach report and the reasons read the group with the least margin over its own floor, not the first",
    abs(_nz_off.predictive_info["power_cap_breach_c"] - float(np.max(16.5 - _nz_b))) < 2e-3  # night floors
    and min(_nz_off.zone_temps["a"]) - 18.5 > min(_nz_off.zone_temps["b"]) - 16.5,
    f"{_nz_off.predictive_info.get('power_cap_breach_c')} {_nz_b.min()}",
)

# One zone cut into K equal, equally coupled groups is the same house. K = 1's own objective moves by 0.9 % over
# four BLAS kernels on the day whose floor binds, so the two sides may stand twice that apart.
_NZ_SPLIT_REL = 0.018


def _nz_cut(k):
    return [_NzSpec(f"z{i}", f"z{i}", thermal_mass_kwh_per_k=6.0 / k,
                    adjacency=tuple((f"z{j}", 0.1) for j in range(k) if j != i)) for i in range(k)]


_nz_split = {
    (k, out, dhw): _nz_solve(_nz_opt(_nz_cut(k), dhw=dhw), n=96, out=out)
    for k, out, dhw in ((1, 5.0, False), (8, 5.0, False), (1, -18.0, False), (2, -18.0, False), (8, -18.0, False),
                        (1, -18.0, True), (8, -18.0, True))}
_nz_cost = {key: r.objective_value for key, r in _nz_split.items()}
_nz_tracks = {key: np.array(list(r.zone_temps.values())) for key, r in _nz_split.items()}
R.check(
    "one zone cut into K equal groups plans as the one: the same cost, on a mild day the same temperatures, "
    "and all its groups alike, with hot water and without",
    abs(_nz_cost[8, 5.0, False] / _nz_cost[1, 5.0, False] - 1.0) < 1e-5
    and np.max(np.abs(_nz_tracks[8, 5.0, False] - _nz_tracks[1, 5.0, False])) < 0.05
    and all(_nz_cost[k, -18.0, dhw] < _nz_cost[1, -18.0, dhw] * (1.0 + _NZ_SPLIT_REL)
            for k, dhw in ((2, False), (8, False), (8, True)))
    and all(np.max(np.ptp(t, axis=0)) < 1e-6 for t in _nz_tracks.values()),
    repr(_nz_cost),
)

# Bounds, the mold guard and the room lift, one row per group.
_nz_k4 = _nz_house({
    "a": {}, "b": _NZ_GROUPS["cold"], "c": _NZ_GROUPS["store"], "d": {"comfort_day_c": 20.0, "comfort_night_c": 20.0}})
_nz_specs = [_NzSpec(z.group_id, z.group_id, rooms=(f"sensor.{z.group_id}1", f"sensor.{z.group_id}2"),
                     comfort_day_c=z.day_c, comfort_night_c=z.night_c, comfort_min_c=z.min_c, comfort_max_c=z.max_c)
             for z in _nz_k4.zones]
_nz_k4 = _DspCfg.from_mapping({"zone_groups": _nz_stored(_nz_specs)})
_nz_k4_opt = _DspOpt(_DspTM(_DspTP.from_config({"zone_groups": _nz_stored(_nz_specs)})), _nz_k4)
_nz_noon = datetime(2026, 1, 15, 10)  # a Thursday
_nz_when, _nz_hours = _dsp_om._step_clock(_nz_noon, 8, 0.25)


def _nz_floors(config=_nz_k4, **limits):
    opt = _DspOpt(_nz_k4_opt.model, config)
    return opt._build_comfort_bounds(_nz_hours, 8, limits.get("min_temp_margins"), limits.get("floors"), _nz_when,
                                     limits.get("room_lifts"), limits.get("zone_lifts"))[1]


_nz_gone_cfg = _nz_replace(_nz_k4, **_nz_away.solve_bands(_nz_k4, _NZ_TANK, _NZ_GONE)[0])
_nz_mold = {name: _nz_floors(config, floors=np.full(8, 18.0))[:, 0].tolist()
            for name, config in (("home", _nz_k4), ("away", _nz_gone_cfg))}
R.check(
    "the mold guard holds a store room at its own target, also while away, and a group without figures at the house's floor",
    _nz_mold == {"home": [19.0, 17.0, 14.0, 19.0], "away": [18.0, 17.0, 14.0, 18.0]},
    repr(_nz_mold),
)


def _nz_room(entity, temp, target=21.0):
    return _nz_rooms.RoomReading(entity, temp, target_c=target, hvac_mode="heat")


_nz_readings = [_nz_room(f"sensor.{g}{i}", t, t) for g, t in (("a", 21.0), ("c", 14.0), ("d", 20.0)) for i in (1, 2)] + [
    _nz_room("sensor.b1", 15.9, 17.0), _nz_room("sensor.b2", 17.0, 17.0), _nz_room("sensor.loose", 12.0)]
_nz_warm = (21.0, 17.0, 14.0, 20.0)
_nz_lift = _nz_rooms.resolve(_nz_readings, None, None, _nz_k4, 20.0, _nz_noon, zone_temps=_nz_warm)
_nz_limits = _nz_rooms.floor_limits(_nz_lift, None, _nz_k4, _nz_noon, 8)
_nz_raised = _nz_floors(**_nz_limits) - _nz_floors()
_nz_unread = [_nz_replace(r, problem="stale") if r.entity_id.startswith("sensor.a") else r for r in _nz_readings]
_nz_partial = _nz_rooms.resolve(_nz_unread, _nz_lift, None, _nz_k4, 20.0, _nz_noon, zone_temps=_nz_warm)
R.check(
    "a room short of its target lifts the floor of its own group alone; a colder room in no group lifts nothing",
    (_nz_lift.entity_id, [h.lift_c for h in _nz_lift.groups]) == ("sensor.b1", [0.0, 1.0, 0.0, 0.0])
    and np.allclose(_nz_raised, np.array([0.0, 1.0, 0.0, 0.0])[:, None]),
    f"{_nz_lift} {_nz_raised}",
)
R.check(
    "a group whose rooms do not read lifts nothing and blocks no other; without the groups' temperatures the lift is gated by name",
    _nz_partial.groups[0].gate == "quorum" and _nz_partial.groups[1].lift_c == _nz_lift.groups[1].lift_c and _nz_partial.gate is None
    and _nz_rooms.resolve([r for r in _nz_unread if "b" not in r.entity_id], None, None, _nz_k4, 20.0, _nz_noon, zone_temps=_nz_warm).gate is None
    and _nz_rooms.resolve(_nz_readings, None, None, _nz_k4, 20.0, _nz_noon).gate == "house_unknown"
    and _nz_rooms.resolve(_nz_readings, None, "away", _nz_k4, 20.0, _nz_noon, zone_temps=_nz_warm).gate == "away",
    repr(_nz_partial),
)
_nz_late = datetime(2026, 1, 15, 4)
_nz_night = _nz_rooms.floor_limits(
    _nz_replace(_nz_lift, groups=tuple(_nz_replace(h, lift_c=1.0, anchor_c=5.0) for h in _nz_lift.groups)),
    None, _nz_k4, _nz_late, 4)["zone_lifts"][:, 0].tolist()
R.check(
    "each group's lift stops at its own target: the room between its own night floor and night target",
    _nz_night == [1.0, 1.0, 1.0, 1.0] and _nz_rooms.floor_limits(
        _nz_replace(_nz_lift, groups=tuple(_nz_replace(h, lift_c=3.0, anchor_c=5.0) for h in _nz_lift.groups)),
        None, _nz_k4, _nz_late, 4)["zone_lifts"][:, 0].tolist() == [1.0, 1.0, 1.5, 1.5],
    f"{_nz_night}",
)
_nz_under = _nz_rooms.floor_limits(
    _nz_replace(_nz_lift, groups=tuple(_nz_replace(h, lift_c=1.0, anchor_c=-1.0) for h in _nz_lift.groups)), None, _nz_k4, _nz_late, 4)
R.check(
    "a group under its floor ramps from the floor, not from where it stands",
    np.allclose(_nz_under["zone_lifts"], 0.0625 * np.arange(4)),
    repr(_nz_under["zone_lifts"]),
)
from heatpump_optimizer import slot_drivers as _nz_sd  # noqa: E402
_nz_rows = _nz_sd.away_floor_drops(_nz_gone_cfg, _nz_hours, _nz_when, 3.0)
_nz_bare = _DspOpt(_nz_k4_opt.model, _DspCfg())
R.check(
    "the why-now drop has a row per group; a caller whose configuration names no groups solves the model's",
    _nz_rows.shape == (4, 8) and _nz_rows[:, 0].tolist() == [3.0, 0.0, 0.0, 3.0]
    and _nz_bare.target == _nz_k4_opt.target == (21.0, 17.0, 14.0, 20.0),
    f"{_nz_rows[:, 0]} {_nz_bare.target}",
)
_nz_score_runs = {
    (tz, dhw): _nz_solve(
        _DspOpt(_DspTM(_DspTP(
            dhw_enabled=dhw, two_zone_enabled=tz,
            zone_groups=_nz_floors_of(_DspTP(dhw_enabled=dhw, two_zone_enabled=tz)))), _DspCfg()),
        n=16, state=_nz_replace(_NZ_START, dhw_temperature=50.0))
    for tz, dhw in ((True, False), (True, True), (False, True))
}
_nz_zs_2d = _nz_sd.zone_scores(
    lambda a, b, lo, hi: (float(np.sum(np.maximum(lo[0] - a[1:], 0) + np.maximum(lo[1] - b[1:], 0)
                                       + np.maximum(a[1:] - hi[0], 0) + np.maximum(b[1:] - hi[1], 0))), 0.25),
    {"house": np.array([0.0, 17.0, 24.0]), "attic": np.array([0.0, 19.0, 18.0])},
    True, np.array([[18.0, 18.0], [20.0, 20.0]]), np.array([[23.0, 23.0], [22.0, 22.0]]),
    {"energy": 4.0}, 9.25,
)
R.check(
    "zone groups score per-group floors and ceilings across space-only and hot-water solves, even when a group is named house",
    all(res.status == "optimal" and np.isfinite(res.objective_value)
        and all(("floor", g) in res.run_why["space"].rises for g in res.zone_temps)
        and (not dhw or ("floor", "hot_water") in res.run_why["space"].rises)
        for (_tz, dhw), res in _nz_score_runs.items())
    and _nz_zs_2d.terms == {("energy", ""): 4.0, ("comfort", ""): 0.25, ("floor", "house"): 1.0,
                            ("floor", "attic"): 3.0, ("ceiling", ""): 1.0}
    and {z: (t.tolist(), f.tolist()) for z, (t, f) in _nz_zs_2d.held.items()}
    == {"house": ([17.0, 24.0], [18.0, 18.0]), "attic": ([19.0, 18.0], [20.0, 20.0])},
    repr(({k: (v.status, list(v.zone_temps), list(v.run_why)) for k, v in _nz_score_runs.items()}, _nz_zs_2d)),
)


# A return from away inside the plan, at step 4 of 8: each group's figures stand twice.
_nz_return = _nz_away.AwayState(
    active=True, target_temperature=16.0, return_time=_nz_noon + timedelta(hours=2), hours_until_return=2.0)


def _nz_halves(base=_nz_k4, model=_nz_k4_opt.model, widen=()):
    """Targets and floors, one row per group and step: home, gone to the end, back at step 4."""
    out = []
    for state in (None, _NZ_GONE, _nz_return):
        opt = _DspOpt(model, _nz_replace(base, **_nz_away.solve_bands(base, _NZ_TANK, state, widen)[0]))
        out.append(np.array(opt._build_comfort_bounds(_nz_hours, 8, None, np.full(8, 18.0), _nz_when)[:2]))
    return out


_nz_home, _nz_gone8, _nz_back = _nz_halves()
_nz_turns = [_nz_halves(widen=(1.5,)), _nz_halves(_nz_replace(
    _nz_k4, holiday_dates=frozenset({_nz_noon.date()}), holiday_comfort_day=17.0, holiday_comfort_night=16.0))]
R.check(
    "away with a return inside the plan holds every group at its set-back figures before it and at its own normal ones "
    "from it on, widened and on a holiday too; without a return the setback stands to the end (null)",
    _nz_back[:, :, 3].tolist() == [[16.0, 16.0, 14.0, 16.0], [18.0, 17.0, 14.0, 18.0]]
    and _nz_back[:, :, 4].tolist() == [[21.0, 17.0, 14.0, 20.0], [19.0, 17.0, 14.0, 19.0]]
    and all(np.array_equal(b, np.concatenate([g[:, :, :4], h[:, :, 4:]], axis=2))
            for h, g, b in ((_nz_home, _nz_gone8, _nz_back), *_nz_turns))
    and np.ptp(_nz_gone8, axis=2).max() == 0.0,
    f"{_nz_back[:, :, 2:6].tolist()}",
)
_nz_alone = [_nz_halves(_nz_house({"a": {}}), _nz_opt([_NzSpec("a", "a")]).model), _nz_halves(_DspCfg(), _DspTM(_DspTP()))]
R.check(
    "one group without figures of its own reads the house's band on both sides of the return, step by step (null)",
    all(np.array_equal(a[:, 0], b) for a, b in zip(*_nz_alone)) and _nz_alone[1][2][1].tolist() == [18.0] * 4 + [19.0] * 4,
    f"{_nz_alone[0][2].tolist()} {_nz_alone[1][2].tolist()}",
)
_nz_back_cfg = _nz_replace(_nz_k4, **_nz_away.solve_bands(_nz_k4, _NZ_TANK, _nz_return)[0])
_nz_rows = _nz_sd.away_floor_drops(_nz_back_cfg, _nz_hours, _nz_when, 3.0)
_nz_drops = _nz_zs.zone_away_drops(_nz_banded(_nz_house(), _nz_return, (1.5,)), 3.0)
_nz_rec = _mt_coord.solve_record.SolveRecord(_nz_back_cfg, _nz_k4_opt.model.params, None, None, None, None)
_nz_tiled = []
for _nz_ask in list(dict(_nz_tiles.specs(_nz_back_cfg, 6.0)).values())[:2]:
    _nz_cfg = _nz_whatif.scratch_copies(_nz_tiles.tile_base(_nz_rec, _nz_ask).config, _nz_k4_opt.model.params, _nz_ask)[0]
    _nz_o = _DspOpt(_nz_k4_opt.model, _nz_cfg)
    _nz_tiled.append((_nz_o._build_comfort_bounds(_nz_hours, 8, None, None, _nz_when)[0] - _nz_back[0]).tolist())
R.check(
    "each group's why-now drop is its own and ends at the return, and a degree tile moves every group's target on both sides of it",
    _nz_rows.tolist() == [[3.0] * 4 + [0.0] * 4, [0.0] * 8, [0.0] * 8, [3.0] * 4 + [0.0] * 4]
    and _nz_drops == _nz_zs.zone_away_drops(_nz_drop_cfg, 3.0) == [3.0, 0.0, 5.0, 0.0, 8.0, 1.5]
    and _nz_tiled == [[[step] * 8] * 4 for step in (-1.0, 1.0)],
    f"{_nz_rows.tolist()} {_nz_drops} {_nz_tiled}",
)


# Through a whole solve, at one group and at three: the weather ahead is judged at the target of
# the group a step is judged on. The outdoor air falls from 6 to -10 C half way.
def _nz_weather_asked(groups):
    """The targets ``harsher_ahead`` got from one solve, the binding group's own by hand, and the plan."""
    opt, seen, real = _nz_opt(groups), [], _nz_sd.harsher_ahead
    try:
        _nz_sd.harsher_ahead = lambda *args: (seen.append(np.array(args[2])), real(*args))[1]
        plan = _nz_solve(opt, n=24, out=np.repeat([6.0, -10.0], 12), prices=np.ones(24))
    finally:
        _nz_sd.harsher_ahead = real
    when, hours = _dsp_om._step_clock(datetime(2026, 1, 15), 24, opt.config.dt_hours)
    targets, floors = opt._build_comfort_bounds(hours, 24, None, None, when)[:2]
    margin = np.array(list(plan.zone_temps.values()))[:, 1:] - floors
    return seen, targets[np.argmin(margin, axis=0), np.arange(24)], plan


_nz_own = [_NzSpec(g, g, comfort_day_c=day, comfort_night_c=day, comfort_min_c=low)
           for g, day, low in (("a", 21.0, 17.0), ("b", 19.0, 18.5), ("c", 14.0, 11.0))]
_nz_ahead = [_nz_weather_asked(groups) for groups in ([_NzSpec("a", "a")], _nz_own)]
R.check(
    "a solve with one group and with three says why its steps run: the weather ahead is judged at the binding "
    "group's target, and heat stored before the cold is named",
    all(len(seen) == 1 and np.array_equal(seen[0], asked) and plan.status == "optimal"
        and "preheat_weather" in plan.space_reasons for seen, asked, plan in _nz_ahead)
    and 19.0 in _nz_ahead[1][1],
    f"{[(np.shape(s), a.tolist(), p.status, p.space_reasons) for s, a, p in _nz_ahead]}",
)

# The valve holds one target for all groups: a solve on a day with a price peak proposes the warmest floor.
_nz_hold_opt = _nz_opt(_nz_pair(True), **{**_NZ_VALVED, "mixing_valve_mode": "smart_write"})
_nz_hold_opt.model.params.valve_write_configured = True
_nz_seen = []
_nz_derive = _nz_hold_opt._derive_hold_schedule
_nz_hold_opt._derive_hold_schedule = lambda *a: (_nz_seen.append((a, _nz_derive(*a))), _nz_seen[-1][1])[1]
_nz_peak = np.where(np.arange(48) < 12, 0.2, np.where(np.arange(48) < 36, 1.0, 5.0))
_nz_held_plan = _nz_solve(_nz_hold_opt, prices=_nz_peak)
_nz_target = _nz_seen[0][1]
R.check(
    "a house with groups and a valve the plan may write solves a day with a price peak; a hold asks the "
    "warmest of the groups' floors",
    _nz_held_plan.status == "optimal" and _nz_target is not None and _nz_target.shape == (48,)
    and set(_nz_target.tolist()) - {float(_nz_target.max())} <= set(np.max(_nz_seen[0][0][2], axis=0).tolist()),
    f"{_nz_held_plan.status} {_nz_target}",
)

# A room source per group (R12-NZONE-CYCLE-SURFACE part 2): the source's heat reaches the plan at any number of zones.
from heatpump_optimizer import room_source as _nz_rs  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _NzEntry, stored_repairs as _nz_repairs  # noqa: E402
from heatpump_optimizer.zone_groups import legacy_zone_groups as _nz_legacy  # noqa: E402

_NZ_STOVE = {"room_source_a_kind": "stove", "room_source_a_surface_entity": "sensor.stove"}
_NZ_LIT = {"a": _nz_rs.SlotState(release_kw=2.0, stored_kwh=6.0, mean_kw=2.0, mean_excess_k=25.0)}


def _nz_stove(opt, zone, groups=()):
    """The stove's forecast for ``opt``'s house as the cycle makes it, standing at ``zone``."""
    cfg = {**_NZ_STOVE, "room_source_a_zone": zone, "zone_groups": _nz_stored(groups)}
    return _nz_rs.forecast(_NZ_LIT, cfg, opt.model.params, 24, 0.25, cooling=False)


def _nz_warmed(opt, room, **more):
    """How much warmer ``room``'s heat makes each zone of ``opt``'s plan with the pump held off, ``[zone, step]``."""
    held = {"n": 24, "power_caps_extra": np.zeros(24), **more}
    plans = [_nz_solve(opt, room_heat_kw=heat, **held) for heat in (room, None)]
    tracks = [np.array(list(plan.zone_temps.values()) or [plan.room_temp_trajectory]) for plan in plans]
    return tracks[0] - tracks[1]


_nz_three = [_NzSpec("a", "a", area_share=1.0), _NzSpec("b", "b", area_share=2.0), _NzSpec("c", "c", area_share=5.0)]
_nz_o3 = _nz_opt(_nz_three)


def _nz_priced(rows, *args, held=True):
    """A batch whose lowest point moves with the linear floor price, as a zone group's does."""
    return np.sum((np.atleast_2d(rows) - 2.0 * _nz_o3._floor_l1_scale) ** 2, axis=1)


_nz_kept = _dsp_om._multi_start_minimize(
    lambda x, *a: float(_nz_priced(x)[0]), [np.full(3, 1.5), np.full(3, 0.5), np.full(3, 3.0)], [(0.0, 4.0)] * 3, batch_objective=_nz_priced,
    move_starts=_dsp_om.partial(_dsp_om._with_group_continuation, _nz_o3, 0, (lambda x, *a: float(_nz_priced(x)[0]), _nz_priced), [(0.0, 4.0)] * 3),
    free_batch=_dsp_om.partial(_nz_priced, held=False))
R.check(
    "a zone group's plain start descends again at the full floor price: its descent at the lower price is not taken for it (D9-s1-01)",
    np.all(np.abs(_nz_kept.ends - 2.0) < 1e-2) and _nz_o3._floor_l1_scale > 0.999, repr(_nz_kept.ends),
)
_nz_lit3 = {zone: _nz_warmed(_nz_o3, _nz_stove(_nz_o3, zone, _nz_three)) for zone in ("c", "upper", "lower", "both", "gone")}
_nz_where = {zone: (gain[:, -1] > 0.1).tolist() for zone, gain in _nz_lit3.items()}
R.check(
    "a room source in the third of three groups warms that group in the plan and no other; upper and lower are the first "
    "and the second group; both, or a group that is gone, warms every group",
    _nz_where == {"c": [False, False, True], "upper": [True, False, False], "lower": [False, True, False],
                  "both": [True] * 3, "gone": [True] * 3}
    and not _nz_lit3["c"][:2].any() and np.array_equal(_nz_lit3["both"], _nz_lit3["gone"]),
    repr(_nz_where),
)
_nz_one_zone = _nz_opt([])
_nz_one_group = _nz_opt(_nz_legacy(_nz_one_zone.model.params))
_nz_lit1 = {zone: _nz_warmed(_nz_one_group, _nz_stove(_nz_one_group, zone, _nz_legacy(_nz_one_zone.model.params)))
            for zone in ("house", "both", "upper", "lower")}
_nz_lit0 = _nz_warmed(_nz_one_zone, _nz_stove(_nz_one_zone, "both"))
R.check(
    "one group's plan takes a room source's heat as the house without groups does, whatever zone the source names",
    all(np.array_equal(gain, _nz_lit1["house"]) for gain in _nz_lit1.values())
    and _nz_lit0[0, -1] > 0.1 and np.max(np.abs(_nz_lit1["house"] - _nz_lit0)) < 0.02,
    f"{_nz_lit1['house'][0, -1]} {_nz_lit0[0, -1]} {np.max(np.abs(_nz_lit1['house'] - _nz_lit0))}",
)
_nz_floors = _nz_opt([], two_zone=True)
_nz_up = _nz_stove(_nz_floors, "upper")
_nz_by_hand = np.column_stack([_nz_rs.slot_forecast(_nz_rs.specs(_NZ_STOVE)[0], _NZ_LIT["a"], 24, 0.25), np.zeros(24)])
_nz_up_plans = [_nz_solve(_nz_floors, n=24, room_heat_kw=room) for room in (_nz_up, _nz_by_hand, None)]
_nz_up_tracks = [(p.power_schedule, p.upper_temp_trajectory, p.lower_temp_trajectory, p.objective_value) for p in _nz_up_plans]
R.check(
    "null: two floors with the source upstairs take its whole heat in the first of two columns, and plan it to the bit",
    np.array_equal(_nz_up, _nz_by_hand) and repr(_nz_up_tracks[0]) == repr(_nz_up_tracks[1])
    and max(np.subtract(_nz_up_tracks[0][1], _nz_up_tracks[2][1])) > 0.1,
    repr([track[3] for track in _nz_up_tracks]),
)
def _nz_dhw_gain(k, **plant):
    """What 1 kW in the last of ``k`` groups adds to each group's end temperature with hot water made meanwhile."""
    opt, ends = _nz_opt([_NzSpec(f"g{i}", f"g{i}") for i in range(k)], dhw=True, **plant), []
    for room in (np.tile(np.eye(k)[-1], (8, 1)), None):
        trail = _dsp_om.WalkTrail()
        opt.model.simulate_trajectory_with_dhw(
            _nz_replace(_NZ_START, dhw_temperature=45.0), np.zeros(8), np.full(8, 1.0),
            _nz_replace(_nz_calm(8, -5.0), room_heat_kw=room), trail=trail)
        ends.append(trail.states[-1].zone_temperatures)
    return np.subtract(*ends)


_nz_dhw_gains = {}
for _nz_k, (_nz_name, _nz_plant_kw) in _nz_it.product((1, 2, 3, 6), (("none", {}), ("valve", _NZ_VALVED))):
    try:
        _nz_dhw_gains[_nz_k, _nz_name] = _nz_dhw_gain(_nz_k, **_nz_plant_kw)
    except IndexError:
        _nz_dhw_gains[_nz_k, _nz_name] = np.full(_nz_k, np.nan)
R.check(
    "with hot water on, a room source in the last of one, two, three and six groups warms that group and no other; behind a "
    "valve the others gain only what that group then leaves of the tank's heat",
    all(gain[-1] > 0.5 and np.max(gain[:-1], initial=0.0) <= (0.1 * gain[-1] if name == "valve" else 0.0)
        for (_, name), gain in _nz_dhw_gains.items()),
    repr({key: gain.round(3).tolist() for key, gain in _nz_dhw_gains.items()}),
)
_nz_dhw_lit = {}
for _nz_k in (1, 3):
    _nz_specs_k = [_NzSpec(f"g{i}", f"g{i}") for i in range(_nz_k)]
    _nz_dhw_opt = _nz_opt(_nz_specs_k, dhw=True)
    _nz_dhw_lit[_nz_k] = _nz_warmed(_nz_dhw_opt, _nz_stove(_nz_dhw_opt, f"g{_nz_k - 1}", _nz_specs_k))[:, -1]
R.check(
    "the plan with hot water takes the last group's source at one and at three groups",
    all(gain[-1] > 0.1 and np.max(np.abs(gain[:-1]), initial=0.0) < 1e-9 for gain in _nz_dhw_lit.values()),
    repr(_nz_dhw_lit),
)
_nz_means = [_dsp_om._day_mean_weather(_nz_replace(_nz_calm(24, -5.0), room_heat_kw=rows), 24).room_heat_kw
             for rows in (np.outer(np.arange(24.0), np.arange(1.0, k + 1.0)) for k in (1, 2, 3, 5))]
R.check(
    "the day without weather holds each group's own mean of its room heat, at one, two, three and five columns",
    [m.tolist() for m in _nz_means] == [[[11.5 * (j + 1) for j in range(k)]] * 24 for k in (1, 2, 3, 5)],
    repr([m[0].tolist() for m in _nz_means]),
)
_nz_named = [_NzSpec("lower", "l"), _NzSpec("upper", "u"), _NzSpec("both", "b", area_share=2.0)]
_nz_ns = SimpleNamespace(zone_groups=tuple(_nz_named))
_nz_weighed = {zone: _nz_rs._zone_weights(zone, _nz_ns) for zone in ("lower", "upper", "both")}
R.check(
    "a group whose id is a floor's name is that group wherever it stands; both is always every group by area",
    _nz_weighed == {"lower": (1.0, 0.0, 0.0), "upper": (0.0, 1.0, 0.0), "both": (0.25, 0.25, 0.5)}
    and _nz_rs._zone_weights("attic", SimpleNamespace(two_zone_enabled=True, upper_floor_area_ratio=0.3)) == (0.3, 0.7)
    and _nz_rs._zone_weights("lower", None) == (0.5, 0.5),
    repr(_nz_weighed),
)
_nz_parsed = {}
for _nz_name, _nz_has in _nz_it.product(("c", "gone", "upper", "lower", "both", "Not an id", "", None, 3, ("c",)), (False, True)):
    _nz_entry = _NzEntry.from_mapping({"room_source_a_zone": _nz_name, "room_source_b_zone": _nz_name,
                                       **({"zone_groups": _nz_stored(_nz_three)} if _nz_has else {})})
    _nz_parsed[_nz_name, _nz_has] = _nz_entry.room_source_a_zone, _nz_entry.room_source_b_zone
R.check(
    "either room source's zone reads as a stored group's id or one of the three names; a group that is not stored, "
    "and anything that is no id, is both, and a value that is no text is repaired as before",
    all(got == ((name if name in ("upper", "lower", "both") or (name == "c" and has) else "both"),) * 2
        for (name, has), got in _nz_parsed.items())
    and _NzEntry.from_mapping({}).room_source_a_zone == "both"
    and _nz_repairs({"room_source_a_zone": ["c"], "room_source_b_zone": "c"}) == {"room_source_a_zone": "both"},
    repr(_nz_parsed),
)


def _nz_folded(params, zone, groups=()):
    slots = dict(_NZ_LIT)
    _nz_rs.fold_coefficient(slots, {**_NZ_STOVE, "room_source_a_zone": zone, "zone_groups": _nz_stored(groups)},
                            params, 0.1, 6.0, 0.25)
    return slots["a"].coeff_moments


_nz_house_fold = _nz_folded(_nz_one_zone.model.params, "both")
_nz_group_folds = [_nz_folded(_nz_opt(_nz_three, two_zone=flag).model.params, zone, _nz_three)
                   for flag in (False, True) for zone in ("a", "c", "both")]
R.check(
    "the house's residual reads a source in any group in full, the two-floor flag set or not; of two floors, only its part upstairs",
    _nz_house_fold is not None and _nz_group_folds == [_nz_house_fold] * 6
    and _nz_folded(_nz_floors.model.params, "lower") is None
    and _nz_folded(_nz_floors.model.params, "upper") == _nz_house_fold != _nz_folded(_nz_floors.model.params, "both"),
    f"{_nz_house_fold} {_nz_group_folds}",
)
_nz_two_on = {**_NZ_STOVE, "room_source_a_zone": "c", "room_source_b_kind": "electric-panel", "room_source_b_zone": "both",
              "room_source_b_power_entity": "sensor.panel", "zone_groups": _nz_stored(_nz_three)}
_nz_past = _nz_rs.interval_kw({**_NZ_LIT, "b": _nz_rs.SlotState(mean_kw=0.8)}, _nz_two_on, _nz_o3.model.params)
_nz_stepped = [_nz_o3.model.simulate_step(_NZ_START, 0.0, -5.0, 0.0, 0.0, 0.0, 0.25, room_heat_kw=kw).zone_temperatures
               for kw in (_nz_past, None)]
_nz_gained = np.subtract(*_nz_stepped)
R.check(
    "two sources' heat of the last interval adds up per group, and the replay's step gives each group its own; "
    "a source not observed yet adds nothing, and one that gave none is no heat at all",
    np.allclose(_nz_past, (0.1, 0.2, 2.5)) and _nz_rs.interval_kw(_NZ_LIT, _nz_two_on, _nz_o3.model.params) == (0.0, 0.0, 2.0)
    and _nz_rs.interval_kw({"b": _nz_rs.SlotState()}, _nz_two_on, _nz_o3.model.params) is None and np.all(np.diff(_nz_gained) > 0.0) and _nz_gained[0] > 0.0,
    f"{_nz_past} {_nz_gained}",
)
R.section("R12 hotfix: a finished plan is published before anything else solves")

from plants import _R9F13_NOW as _NP_NOW, _r9f13_make as _np_make  # noqa: E402
from heatpump_optimizer import coordinator as _np_cm, issues as _np_issues, solve_gate as _np_gate  # noqa: E402


async def _np_drive(first=False, ask=None, limit_min=None, waits=True, entity=None):
    """One cycle of the real coordinator, its what-if three seconds long, and what happened in which order.

    ``first``: no cycle has landed a plan since the start. ``ask``: a refresh is
    requested during the ``solve`` or the what-if (``tile``). ``limit_min``: the interval.
    ``entity``: what an entity's listener does with a published plan.
    """
    _hass, entry, co = _np_make("np", {"price_tiles_enabled": True, "optimization_interval": 15})
    seen, gate, real_solve, later = [], _np_gate.gate_for(co), _np_cm._await_optimize, []
    entry.async_create_background_task = lambda _h, coro, name, **_k: (later.append(name), coro.close())

    def note(what):
        seen.append((what, (co.data or {}).get("optimization_status")))

    async def solve(*args):
        note("solve")
        if ask == "solve" and len(seen) < 4:
            await co.async_request_refresh()
        return await real_solve(*args)

    async def tile(_record):
        note("tile")
        _np_gate.admit_background(gate, "tile")
        if ask == "tile":
            await co.async_request_refresh()
        if waits:
            await _asyncio.sleep(3.0)

    async def act():
        note("act")

    co._maybe_refresh_price_tile, co._apply_action = tile, act
    gate.landed = not first
    if entity:
        co.async_update_listeners = lambda: entity(co)
    if limit_min:
        co._sysid.interval_in_force = lambda *_a: limit_min
    _np_cm._await_optimize, ended = solve, "returned"
    try:
        await _asyncio.wait_for(co._async_update_data(), 20.0)
    except TimeoutError:
        ended = "held back"
    finally:
        _np_cm._await_optimize = real_solve
    return seen, ended, later, co.update_interval.total_seconds()


def _np_run(**how):
    _sa_dt.freeze(_NP_NOW)
    try:
        return _asyncio.run(_np_drive(**how))
    finally:
        _sa_dt.freeze(None)


_np_first = _np_run(first=True)
R.check("the first cycle after a start publishes its plan before the pump is written, and adds no what-if",
        _np_first[0] == [("solve", None), ("act", "optimal")] and _np_first[1] == "returned", str(_np_first))
_np_later = _np_run(waits=False)
R.check("a later cycle publishes its plan first too, then runs one what-if; the next cycle is due one interval on",
        _np_later[0] == [("solve", None), ("act", "optimal"), ("tile", "optimal")] and _np_later[2] == []
        and 890.0 < _np_later[3] <= 900.0, str(_np_later))
_np_asked = _np_run(ask="solve")
R.check("a refresh asked for during the solve is one cycle of its own after the plan is out: no second solve inside this "
        "one, and no what-if before it (#1754)",
        [k for k, _s in _np_asked[0]] == ["solve", "act"] and len(_np_asked[2]) == 1, str(_np_asked))
_np_gives = _np_run(ask="tile")
R.check("a refresh asked for during the what-if ends it, and follows",
        _np_gives[1] == "returned" and len(_np_gives[2]) == 1, str(_np_gives))
_np_due = _np_run(limit_min=0.02)
R.check("a what-if ends when the next cycle is due, which then waits no further interval",
        _np_due[1:] == ("returned", [], 1.0), str(_np_due))


async def _np_same_turn():
    """Requests made while the what-if runs, twice in a row, and in the loop turn in which its limit runs out."""
    out = []
    for limit_s, asks in ((60.0, 2), (0.0, 1)):
        gate, loop, asked = _np_gate.SolveGate(), _asyncio.get_running_loop(), []
        began = loop.time()
        try:
            async with _asyncio.timeout(limit_s) as gate.what_if:
                ask = lambda: asked.extend(_np_gate.absorb_request(gate, True) for _ in range(asks))  # noqa: E731, B023
                while limit_s == 0.0 and not gate.what_if.expired():
                    loop.call_soon(lambda: gate.what_if.expired() and not asked and ask())  # noqa: B023
                    await _asyncio.sleep(0)
                if limit_s:
                    ask()
                await _asyncio.Event().wait()
        except TimeoutError:
            pass
        out.append((asked, gate.trailing, loop.time() - began < 5.0))
    return out


_np_turns = _asyncio.run(_np_same_turn())
R.check("requests in a row end the what-if at once, not at its limit, and one made as that runs out is taken like any other",
        _np_turns == [([True, True], True, True), ([True], True, True)], str(_np_turns))


async def _np_unsolved():
    """A cycle that solved nothing: what it hands on and publishes, and whether a plan counts as out."""
    co, sent = _np_make("np_unsolved")[2], []

    async def step(_run, skipped):
        sent.append(skipped)

    return await _np_gate.async_publish_solved(_np_gate.gate_for(co), co.data, co._mode, True, dict, None, step), sent, _np_gate.gate_for(co).landed


_np_none = _asyncio.run(_np_unsolved())
R.check("a cycle that solved nothing publishes nothing early, and no plan counts as out", _np_none == ((), [], False), str(_np_none))


def _np_breaks(co):
    if co.data and not co.optimization_running:
        raise RuntimeError("an entity's own fault")


_np_broken = _np_run(first=True, entity=_np_breaks)
R.check("an entity that raises on the published plan does not keep the pump from its write",
        [k for k, _s in _np_broken[0]] == ["solve", "act"] and _np_broken[1] == "returned", str(_np_broken))


def _np_late(landed, solving, mode="auto"):
    """The warning two intervals after a start: what it says."""
    _hass, _entry, co = _np_make("np_late")
    gate, said = _np_gate.gate_for(co), []
    co._mode, gate.landed, gate.solving = mode, landed, solving
    real, _np_issues._LOGGER = _np_issues._LOGGER, SimpleNamespace(warning=lambda msg, *a: said.append(msg % a))
    try:
        _asyncio.run(_np_issues.async_warn_unplanned(co.hass, _np_gate.gate_for(co), co.entry.title, 30.0, lambda: co._mode, _NP_NOW))
    finally:
        _np_issues._LOGGER = real
    return said


async def _np_light():
    _hass, _entry, co = _np_make("np_light")
    co._skip_solve_once = True
    return (await co._async_update_data())["first_solve_pending_bound_s"], [t[0] for t in getattr(co.hass, "timers", [])]


_np_said = [_np_late(False, True), _np_late(False, False), _np_late(True, True), _np_late(False, True, "off")]
R.check("no plan two intervals after a start is said once in the log, and whether the solve still runs; a published plan or "
        "a mode without plans says nothing",
        "still running" in str(_np_said[0]) and "has not finished" in str(_np_said[1]) and _np_said[2:] == [[], []], str(_np_said))
_np_mark = _asyncio.run(_np_light())
_np_every = _np_make("np_every")[2].update_interval.total_seconds()
R.check("the card may say 'calculating the first plan' for as long as a first solve can run, and a start arms the warning",
        _np_mark[0] == _np_every + _np_cm.PROCESS_REPLY_TIMEOUT_S and 2.0 * _np_every in _np_mark[1], f"{_np_mark} {_np_every}")

R.section("R12-CLASS-CLOSE-PRODUCT part 2: a slow machine's what-ifs run one solve per interval, and finish")

from heatpump_optimizer import fuse_advisor as _sm_fuse, price_tiles as _sm_tiles, whatif as _sm_whatif  # noqa: E402
import contextlib  # noqa: E402
from heatpump_optimizer import pump_mode as _ur_mode  # noqa: E402

_SM_PLANTS = {"one zone": {}, "hot water": {"dhw_tank_volume": 200.0},
              "wood and hot water": {"wood_tank_volume": 750.0, "dhw_tank_volume": 200.0}}


_SM_SOLVED = {}


def _sm_solve(optimizer, inputs):
    """The solve, once per distinct problem: the section asks many of them again."""
    key = _sm_whatif.job_key((optimizer, inputs))
    if key is None or key not in _SM_SOLVED:
        _SM_SOLVED[key] = _np_cm.optimize_in_process(optimizer, inputs)
    return copy.copy(_SM_SOLVED[key])


class _SmHouse:
    """One coordinator whose main solve takes ``plan_s`` and whose what-if solves really run, each ``solve_s`` long on the gate's clock.

    One with 11-minute what-if solves starts as a slow machine: one of three was cut off just before.
    """

    def __init__(self, entry_id, plan_s, solve_s, extra=None):
        _hass, self.entry, self.co = _np_make(entry_id, {"price_tiles_enabled": True, "optimization_interval": 15, **(extra or {})})
        self.gate, self.at, self.plan_s, self.solve_s = _np_gate.gate_for(self.co), 0.0, plan_s, solve_s
        self.solves, self.published, self.during, self.publish_fault = [], 0, None, None
        if 3 * solve_s >= 900.0:
            self.gate.took["cut off before"] = 900.0, 0.0, False

    async def cycle(self, limit_min=15.0):
        """One main solve and the what-if after it; the names of the solves that ran."""
        self.solves.append([])

        async def solve(_hass, optimizer, inputs):
            if self.gate.solving:
                self.at += self.plan_s
            else:
                await self.extra("solve")
            return _sm_solve(optimizer, inputs)

        async def off_loop(_hass, fn, *args):
            if fn is _np_cm.optimize_in_process:
                await self.extra("held")
            elif fn is _sm_whatif.reference_cost:
                await self.extra("reference")
            return _sm_solve(*args) if fn is _np_cm.optimize_in_process else fn(*args)

        async def publish(_coord, _data=None):
            self.published += 1
            if self.publish_fault:
                raise self.publish_fault

        with mock.patch.object(_np_cm, "_await_optimize", solve), mock.patch.object(_np_cm, "_await_off_loop", off_loop), \
                mock.patch.object(_np_cm, "_publish_uncycled", publish), \
                mock.patch.object(_np_gate, "time", SimpleNamespace(monotonic=lambda: self.at)):
            await self.co.async_run_optimization()
            extras, self.gate.extras = self.gate.extras, ()
            async with _np_gate.what_if_time(self.gate, limit_min):
                for run, skipped in extras:
                    await _np_cm._best_effort_cycle_step(run, skipped)
        self.at += 900.0
        return self.solves[-1]

    async def extra(self, what):
        self.solves[-1].append(what)
        if self.during is not None:
            await self.during(what)
        self.at += self.solve_s if what != "reference" else 1.0

    def run(self, cycles, **how):
        async def go():
            return [list(await self.cycle(**how)) for _ in range(cycles)]
        return _asyncio.run(go())


async def _sm_plan(house):
    """One main solve of ``house`` alone."""
    async def solve(_hass, optimizer, inputs):
        return _sm_solve(optimizer, inputs)

    with mock.patch.object(_np_cm, "_await_optimize", solve):
        await house.co.async_run_optimization()


def _sm_only(house, name):
    """Every tile but ``name`` was refreshed just now."""
    turns = _sm_tiles.rotation(house.co)
    _asyncio.run(_sm_plan(house))
    turns.ended.update({n: (_NP_NOW, house.gate.asked) for n in _sm_tiles.TILE_NAMES if n != name})


from unittest import mock  # noqa: E402

_sa_dt.freeze(_NP_NOW)
try:
    # A slow machine: the plan 9 minutes, a what-if solve 11, the interval 15.
    _sm_a = _SmHouse("sm_a", 540.0, 660.0)
    _sm_ran = _sm_a.run(5)
    _sm_book = _sm_tiles.book(_sm_a.co)
    R.check("9-minute plans and 11-minute what-if solves: each tile is finished, a degree by its reference alone and the cap "
            "tile over three intervals, and then nothing runs",
            _sm_ran == [["reference"], ["reference"], ["solve"], ["held"], ["held"]] and sorted(_sm_book) == sorted(_sm_tiles.TILE_NAMES)
            and _sm_a.run(2) == [[], []], f"{_sm_ran} {sorted(_sm_book)}")
    R.check("what the cycle knows is published ahead of a what-if that runs, and only then", _sm_a.published == 5, str(_sm_a.published))

    # An entity that raises on that publication.
    _sm_fault = _SmHouse("sm_fault", 540.0, 660.0)
    _sm_fault.publish_fault = RuntimeError("an entity's own fault")
    R.check("a publication that fails costs the what-if nothing", _sm_fault.run(1) == [["reference"]] and "target_minus_1" in _sm_tiles.book(_sm_fault.co))

    # The same cap tile asked whole and in parts, the house and the clock moving between the parts.
    _sm_fast, _sm_slow = _SmHouse("sm_fast", 1.0, 1.0), _SmHouse("sm_slow", 540.0, 660.0)
    _sm_only(_sm_slow, "power_cap_75")
    _sm_whole = {}

    async def _sm_ask_whole():
        await _sm_plan(_sm_fast)
        record = _sm_fast.gate.extras[1][0].args[0]
        _name, _caps = _sm_tiles.specs(record.config, record.params.max_electrical_power)[2]
        _sm_whole.update(await _sm_fast.co._simulate_against(dict(_caps), base=record, steady=True))

    _asyncio.run(_sm_ask_whole())

    async def _sm_moves(_what):
        _sm_slow.co._ctx._current_state.room_temperature += 0.7
        _sa_dt.freeze(_NP_NOW + timedelta(minutes=24 * len(_sm_slow.solves)))

    _sm_slow.during = _sm_moves
    _sm_parts = _sm_slow.run(3)
    _sm_day = _sm_tiles.book(_sm_slow.co)["power_cap_75"]["days"][0]
    R.check("a tile cut into single solves reads the figure of the same what-if run whole, whatever the house does meanwhile",
            _sm_parts == [["solve"], ["held"], ["held"]] and _sm_day["sum"] == _sm_whole["monthly_steady_cost_delta"]
            and _sm_whole["monthly_steady_cost_delta"] != 0.0, f"{_sm_parts} {_sm_day} {_sm_whole.get('monthly_steady_cost_delta')}")
    _sa_dt.freeze(_NP_NOW)

    # Prices of a new day arrive after the first part.
    _sm_new = _SmHouse("sm_new", 540.0, 660.0)
    _sm_only(_sm_new, "power_cap_75")
    _sm_first = _sm_new.run(1)
    _sm_new.co._prices = [*_sm_new.co._prices, {**_sm_new.co._prices[-1], "starts_at": (_NP_NOW + timedelta(days=4)).isoformat()}]
    _sm_again = _sm_new.run(5)
    R.check("inputs that change under way start the tile over, never mixed: new prices make every tile due and the cap tile takes three solves again",
            _sm_first == [["solve"]] and sorted(map(str, _sm_again)) == sorted(map(str, [["reference"], ["reference"], ["solve"], ["held"], ["held"]]))
            and [r for r in _sm_again if r != ["reference"]] == [["solve"], ["held"], ["held"]], f"{_sm_first} {_sm_again}")

    # A refresh request ends the second part; the first one is kept.
    _sm_req = _SmHouse("sm_req", 540.0, 660.0)
    _sm_only(_sm_req, "power_cap_75")
    _sm_req.run(1)

    async def _sm_asks(_what):
        _np_gate.absorb_request(_sm_req.gate, True)
        await _asyncio.Event().wait()

    _sm_req.during = _sm_asks
    _sm_ended = _sm_req.run(1)
    _sm_req.during, _sm_trailed = None, _np_gate.take_trailing(_sm_req.gate)
    _sm_after = _sm_req.run(2)
    R.check("a refresh asked for ends the running solve and follows; the solve is tried after the next plan and the finished one is kept",
            _sm_ended == [["held"]] and _sm_trailed and _sm_req.gate.took["power_cap_75"][0] == 3 * 660.0 and _sm_after == [["held"], ["held"]]
            and "power_cap_75" in _sm_tiles.book(_sm_req.co), f"{_sm_ended} {_sm_after} {_sm_req.gate.took}")

    # One solve alone outlasts the interval.
    _sm_long = _SmHouse("sm_long", 540.0, 660.0)

    async def _sm_hangs(what):
        if what != "reference":
            await _asyncio.Event().wait()

    _sm_long.during = _sm_hangs
    _sm_cut = _sm_long.run(6, limit_min=0.001)
    with mock.patch.object(_np_gate, "time", SimpleNamespace(monotonic=lambda: _sm_long.at)):
        _sm_says = _sm_long.co._insight_view()["price_tiles"]
    _sm_long.at += 24 * 3600.0
    _sm_long.gate.took["cut off before"] = 900.0, _sm_long.at, False
    _sm_tiles.rotation(_sm_long.co).ended["power_cap_75"] = _NP_NOW - timedelta(hours=24), _sm_long.gate.asked
    _sm_retry = _sm_long.run(2, limit_min=0.001)
    R.check("a single solve that outlasts the interval is started once and not again for a day; the degree tiles still come, and the tile says why",
            _sm_cut == [["reference"], ["reference"], ["solve"], [], [], []] and _sm_retry == [["solve"], []]
            and _sm_says["power_cap_75"] == {"status": "too_slow"} and _sm_says["target_minus_1"]["status"] == "paced",
            f"{_sm_cut} {_sm_retry} {_sm_says}")

    # One degree solve cut off on a machine that is fast enough: a busy hour, not a slow machine.
    _sm_busy = _SmHouse("sm_busy", 5.0, 6.0)

    async def _sm_hang(_what):
        await _asyncio.Event().wait()

    _sm_busy.during = _sm_hang
    _sm_busy.run(1, limit_min=0.001)
    _sm_busy.during, _sm_booked = None, dict(_sm_busy.gate.took)
    _sm_busy.gate.took.update({n: (900.0, at, one) for n, (_s, at, one) in _sm_booked.items()})  # the interval, which the check cut short
    _sm_after_busy = _sm_busy.run(1), _sm_busy.gate.slow
    _sm_busy.at += 24 * 3600.0
    _sm_next_day = _sm_busy.run(1), _sm_busy.gate.slow
    R.check("one what-if cut off by a busy hour paces the machine for a day, no longer: then every what-if runs whole again",
            list(_sm_booked) == ["target_minus_1"] and _sm_after_busy == ([["reference"]], True) and _sm_next_day[1] is False and _sm_next_day[0] != [["reference"]],
            f"{_sm_after_busy} {_sm_next_day}")

    # A solve done, the next one ended by the user's Off, then a cycle that solves nothing.
    _sm_off = _SmHouse("sm_off", 540.0, 660.0)
    _sm_only(_sm_off, "power_cap_75")
    _sm_off.run(1)

    async def _sm_offs(_what):
        _np_gate.absorb_request(_sm_off.gate, True)
        await _asyncio.Event().wait()

    async def _sm_idle(gate):
        async with _np_gate.what_if_time(gate, 15.0) as spent:
            pass
        return spent()

    _sm_off.during = _sm_offs
    _sm_off.run(1)
    _np_gate.take_trailing(_sm_off.gate)
    _sm_spent = _asyncio.run(_sm_idle(_sm_off.gate))
    R.check("a cycle that solves nothing books no time for a what-if an earlier one ended, and takes none off the wait",
            _sm_spent == 0.0 and list(_sm_off.gate.took) == ["cut off before"] and "power_cap_75" not in _sm_tiles.rotation(_sm_off.co).ended,
            f"{_sm_spent} {_sm_off.gate.took} {_sm_tiles.rotation(_sm_off.co).ended}")

    # The fuse advice begun, then a pump mode that is no evidence for it.
    _sm_block = _SmHouse("sm_block", 540.0, 660.0, {"main_fuse_amperes": 25, "heat_pump_max_power": 16.0})
    _sm_begun = _sm_block.run(1)
    _sm_blocked, _sm_rec_b = [], _sm_block.co._solve_record(_NP_NOW, _sm_block.co._forecast_arrays(_NP_NOW))

    async def _sm_steps():
        gate, record = _sm_block.gate, _sm_rec_b
        for _ in range(3):
            async with _np_gate.what_if_time(gate, 15.0):
                await _sm_block.co._maybe_run_fuse_advisor(record)
                with mock.patch.object(_np_cm, "_publish_uncycled", mock.AsyncMock()), \
                        mock.patch.object(_np_cm, "_await_off_loop", mock.AsyncMock(side_effect=lambda _h, fn, *a: fn(*a))):
                    await _sm_block.co._maybe_refresh_price_tile(record)
                _sm_blocked.append(sorted(_sm_tiles.rotation(_sm_block.co).ended))

    with mock.patch.object(type(_sm_block.co._pump_signals), "dhw_blocked", True):
        _asyncio.run(_sm_steps())
    R.check("fuse advice that is no longer asked for holds up the tiles for one cycle, and takes no tile's turn",
            _sm_begun == [["solve"]] and _sm_blocked == [[], ["target_minus_1"], ["target_minus_1", "target_plus_1"]], f"{_sm_begun} {_sm_blocked}")

    # A later part takes the silent ceiling judged when its readings were captured.
    _sm_age, _sm_nows = _SmHouse("sm_age", 1.0, 1.0), []
    _asyncio.run(_sm_plan(_sm_age))
    _sm_base = _sm_age.gate.extras[0][0].args[0]
    _sm_hzn = _sm_age.co._forecast_arrays(_NP_NOW)
    _sm_snap = _np_cm._capture_whatif(_sm_age.co, _sm_hzn, _sm_base.params, _NP_NOW)
    _sa_dt.freeze(_NP_NOW + timedelta(minutes=48))
    with mock.patch.object(_np_cm.quiet_windows, "measured_ceiling_kw", lambda *_a, **_k: _sm_nows.append(1)):
        _sm_age.co._whatif_solve({}, _sm_base.config, _sm_base.params, _sm_base.inputs.state, _sm_hzn, _NP_NOW, False, _sm_snap)
    _sa_dt.freeze(_NP_NOW)
    R.check("a solve built 48 minutes after its snapshot judges no reading again: the snapshot's silent ceiling stands",
            _sm_nows == [], str(_sm_nows))

    # The fuse advice, three solves, before the tiles. Its candidate cap binds: the pump can draw more than it.
    def _sm_fused(name, extra, rule=True):
        """Four intervals of one house with a 25 A main fuse, and the caps its advisor asked for."""
        house, asked = _SmHouse(name, 540.0, 660.0, {"main_fuse_amperes": 25, **extra}), []
        load = float(house.co._baseline_house_load(1)[0])
        ask = house.co._simulate_against
        house.co._simulate_against = lambda overrides, **how: (asked.append(dict(overrides)), ask(overrides, **how))[1]
        with mock.patch.object(_sm_whatif, "can_bind", _sm_whatif.can_bind if rule else lambda o, _top: dict(o)):
            ran = house.run(4)
        cap = house.co.effective_config.fuse_kw_at(20) - load
        return ran, house.co._fuse_advisor, asked, cap, _np_cm._ctx_of(house.co)._thermal_params.max_electrical_power

    _sm_fran, _sm_advised, _sm_caps, _sm_cap, _sm_top = _sm_fused("sm_fuse", {"heat_pump_max_power": 16.0})
    R.check("the weekly fuse advice is finished over three intervals and leaves the next to a tile",
            _sm_fran == [["solve"], ["held"], ["held"], ["reference"]] and _sm_advised["candidate_fuse_a"] == 20
            and _sm_caps[:3] == [{"power_cap_kw": _sm_cap}] * 3 and 0.0 < _sm_cap < _sm_top,
            f"{_sm_fran} {_sm_advised} {_sm_caps} {_sm_cap} {_sm_top}")

    _sm_free = {rule: _sm_fused(f"sm_fuse_free_{rule}", {}, rule) for rule in (True, False)}
    _sm_verdicts = [[advised.get(k) for k in ("feasible", "comfort_shortfall_c", "worst_margin_kw", "cost_delta_sek_month")]
                    for _ran, advised, *_ in _sm_free.values()]
    R.check("fuse advice on a cap the pump cannot reach solves nothing in its interval, leaves the next to a tile and gives the verdict solving it gives",
            [ran for ran, *_ in _sm_free.values()] == [[[], ["reference"], ["reference"], ["solve"]],
                                                      [["solve"], ["held"], ["held"], ["reference"]]]
            and all(cap > top for *_, cap, top in _sm_free.values())
            and _sm_verdicts[0] == _sm_verdicts[1] and None not in _sm_verdicts[0], f"{_sm_free} {_sm_verdicts}")

    # NULL CONTROL: every what-if fits, so the rotation, the full solves and the published view are v11.1.1's.
    _sm_null = _SmHouse("sm_null", 5.0, 6.0)
    _sm_nran = _sm_null.run(3)
    _sm_nview = _sm_null.co._insight_view()["price_tiles"]
    R.check("where every what-if fits, a degree tile is a full solve, the cap's first turn solves nothing and no tile carries a status",
            _sm_nran == [["solve"], ["solve"], []] and not _sm_null.gate.slow
            and _sm_nview == _sm_tiles.published(_sm_tiles.book(_sm_null.co), _NP_NOW.date()) and len(_sm_nview) == 2
            and all("status" not in t for t in _sm_nview.values()), f"{_sm_nran} {_sm_nview}")

    # The plan's own time says a machine is slow, before any what-if has been measured.
    _sm_own = _SmHouse("sm_own", 540.0, 660.0, {"main_fuse_amperes": 25, "heat_pump_max_power": 16.0})
    _sm_own.gate.took.clear()

    def _sm_half_day():
        """Cycles over 12 hours: the most solves one ran, the what-ifs booked as cut, the tiles and the fuse advice finished."""
        _sm_tiles.rotation(_sm_own.co).ended.clear()
        _sm_tiles.book(_sm_own.co).clear()
        _sm_own.co._fuse_advisor, _sm_own.co._fuse_advisor_due = {}, None
        end, ran = _sm_own.at + 12 * 3600.0, []
        while _sm_own.at < end:
            ran += _sm_own.run(1)
        return (max(len([w for w in r if w != "reference"]) for r in ran), [n for n, v in _sm_own.gate.took.items() if v[0] == 900.0],
                sorted(_sm_tiles.rotation(_sm_own.co).ended), _sm_own.co._fuse_advisor.get("candidate_fuse_a"), _sm_own.gate.slow)

    _sm_want = 1, [], sorted(_sm_tiles.TILE_NAMES), 20, True
    _sm_first_day = _sm_half_day()
    R.check("a 9-minute plan paces the what-ifs before the first one: one solve per interval, none cut, every tile and the fuse advice finished",
            _sm_first_day == _sm_want, str(_sm_first_day))
    _sm_own.at += _np_gate.MEASURED_FOR_S + 1.0
    _sm_later = _sm_half_day()
    R.check("once the measured what-ifs are too old to count, the plan's time still paces the machine and nothing is cut",
            _sm_later == _sm_want, str(_sm_later))

    _sm_ten = _SmHouse("sm_ten", 10.0, 12.0, {"main_fuse_amperes": 25, "heat_pump_max_power": 16.0})
    _sm_tran = _sm_ten.run(2)
    R.check("a 10-second plan is not slow and its fuse advice runs whole in one cycle",
            _sm_tran == [["solve", "held", "held"], ["solve"]] and not _sm_ten.gate.slow, f"{_sm_tran} {_sm_ten.gate.plan_s}")
    _sm_view = _sm_a.co._insight_view()["price_tiles"]
    _sa_dt.freeze(_NP_NOW + timedelta(hours=24))
    _sm_old = _sm_a.co._insight_view()["price_tiles"]
    _sa_dt.freeze(_NP_NOW)
    R.check("a slow machine's tile shows its figure with the time, is being calculated before the first, and drops one older than its day of prices",
            all(t["status"] == "paced" and "computed_at" in t and "monthly_cost_delta" in t for t in _sm_view.values())
            and _sm_old == {n: {"status": "calculating"} for n in _sm_tiles.TILE_NAMES}
            and _sm_tiles.view({}, _NP_NOW, lambda _n: "paced") == _sm_old
            and _sm_tiles.view({}, _NP_NOW, lambda _n: "too_slow")["power_cap_75"] == {"status": "too_slow"}, f"{_sm_view} {_sm_old}")

    # The reference without the descent is the solve's own.
    _sm_same = {}
    for _sm_plant, _sm_extra in _SM_PLANTS.items():
        _sm_h = _SmHouse(f"sm_ref_{len(_sm_same)}", 1.0, 1.0, _sm_extra)
        _asyncio.run(_sm_h.co.async_run_optimization())
        _sm_rec = _sm_h.gate.extras[0][0].args[0]
        _sm_same[_sm_plant] = (_sm_whatif.reference_cost(_sm_h.co._pipeline.reads.optimizer(_sm_rec), _sm_rec.inputs), _sm_h.co._optimization_result.baseline_cost)
    R.check("the thermostat's cost without the descent is the solve's baseline cost to the last bit, on each kind of store",
            all(a == b for a, b in _sm_same.values()), str(_sm_same))
finally:
    _sa_dt.freeze(None)


async def _ur_ask(name, extra, rule=True, *, amps=25, away=False, mode=None, top=None, tile=False):
    """One main solve of a house with an ``amps`` A main fuse, then one fuse-advisor pass as that cycle runs it.

    ``top`` overrides the record's pump maximum with ``top(cap)``; ``rule`` False makes ``whatif.can_bind`` keep every ask.
    ``solves`` counts both kinds: the what-if's in the worker and the steady pair's held ones.
    """
    house = _SmHouse(name, 1.0, 1.0, {"main_fuse_amperes": amps, **extra})
    co, asked, solves = house.co, [], []
    if away:
        await co.async_set_away(True, refresh=False)  # the override; the solve re-resolves the state
    if mode is not None:
        co._pump_signals = replace(co._pump_signals, mode=mode, mode_observed=True)  # a mode the pump reports
    await _sm_plan(house)
    record = house.gate.extras[0][0].args[0]
    cap = co.effective_config.fuse_kw_at({25: 20, 20: 16}[amps]) - float(co._baseline_house_load(1)[0])
    if top is not None:
        record.params.max_electrical_power = top(cap)
    real = co._simulate_against

    async def ask(overrides, **how):
        asked.append(dict(overrides))
        return await real(overrides, **how)

    async def solve(_hass, optimizer, inputs):
        solves.append("worker")
        return _sm_solve(optimizer, inputs)

    async def off_loop(_hass, fn, *args):
        if fn is _np_cm.optimize_in_process:
            solves.append("held")
            return _sm_solve(*args)
        return fn(*args)

    co._simulate_against = ask
    off = contextlib.nullcontext() if rule else mock.patch.object(_sm_whatif, "can_bind", lambda o, _top: dict(o))
    with off, mock.patch.object(_np_cm, "_await_optimize", solve), mock.patch.object(_np_cm, "_await_off_loop", off_loop), \
            mock.patch.object(_np_cm, "_publish_uncycled", mock.AsyncMock()):
        async with _np_gate.what_if_time(house.gate, 15.0):
            await co._maybe_run_fuse_advisor(record)
            out = SimpleNamespace(asked=list(asked), solves=list(solves), advice=dict(co._fuse_advisor), cap=cap,
                                  top=record.params.max_electrical_power, away=co._away_state.active)
            if tile:
                await co._maybe_refresh_price_tile(record)
                out.tile_solves, out.taken = len(solves) - len(out.solves), house.gate.background_taken
                house.gate.background_taken = False
                await co._maybe_refresh_price_tile(record)
                out.free_solves = len(solves) - len(out.solves) - out.tile_solves
    return out


_UR_HOUSES = {
    "one zone": ({}, {}),
    "two zones": ({"two_zone_mode": "on"}, {}),
    "hot water tank": ({"dhw_tank_volume": 200.0}, {}),
    "two zones, no hot water": ({"two_zone_mode": "on", "dhw_tank_volume": 0.0}, {}),
    "wood furnace, priced fuel": ({"wood_furnace_enabled": True, "wood_price_sek_m3": 900.0, "wood_tank_volume": 750.0,
                                   "dhw_tank_volume": 200.0}, {}),
    "away": ({"dhw_tank_volume": 200.0}, {"away": True}),
    "cooling": ({}, {"mode": _ur_mode.capability("cooling")}),
}

_sa_dt.freeze(_NP_NOW)
try:
    _ur_rows = {name: tuple(_asyncio.run(_ur_ask(f"ur_{i}_{rule}", extra, rule, **how)) for rule in (True, False))
                for i, (name, (extra, how)) in enumerate(_UR_HOUSES.items())}
    _ur_reach = _asyncio.run(_ur_ask("ur_reach", {"heat_pump_max_power": 16.0}, amps=20))
    _ur_at = _asyncio.run(_ur_ask("ur_at", {}, top=lambda cap: cap))
    _ur_under = _asyncio.run(_ur_ask("ur_under", {}, top=lambda cap: cap + 0.01))
    _ur_slot = _asyncio.run(_ur_ask("ur_slot", {}, tile=True))
finally:
    _sa_dt.freeze(None)

_ur_on, _ur_off = _ur_rows["one zone"]
R.check("a fuse cap over the pump's maximum runs no solve and publishes, field for field, the advice solving it publishes",
        _ur_on.cap > _ur_on.top and _ur_on.asked == [{"power_cap_kw": _ur_on.cap}] and _ur_on.solves == [] and _ur_off.solves
        and _ur_on.advice == _ur_off.advice and None not in _ur_on.advice.values() and "error" not in _ur_on.advice,
        f"{_ur_on} {_ur_off}")
R.check("null control: a cap the pump can reach is still asked once, as it is, and solved",
        _ur_reach.cap < _ur_reach.top == 16.0 and _ur_reach.asked == [{"power_cap_kw": _ur_reach.cap}] and _ur_reach.solves,
        str(_ur_reach))
R.check("a cap exactly at the pump's maximum cannot bind and is not solved; 0.01 kW under the maximum it is",
        _ur_at.top == _ur_at.cap and _ur_at.solves == [] and _ur_under.solves, f"{_ur_at} {_ur_under}")
R.check("advice read off the plan still takes the cycle's what-if slot: no price tile runs beside it, and one does where the slot is free",
        _ur_slot.solves == [] and _ur_slot.tile_solves == 0 and _ur_slot.taken is True and _ur_slot.free_solves > 0, str(_ur_slot))
_ur_differs = {name: {k: (on.advice.get(k), off.advice.get(k)) for k in {*on.advice, *off.advice} if on.advice.get(k) != off.advice.get(k)}
               for name, (on, off) in _ur_rows.items()}
R.check(
    "on each kind of house the advice read off the plan equals the advice solving the cap gives; under cooling neither publishes any",
    not any(_ur_differs.values()) and _ur_rows["away"][0].away
    and all(on.cap > on.top and on.solves == [] for on, _off in _ur_rows.values())
    and all(bool(on.advice) is (name != "cooling") and bool(off.solves) is (name != "cooling")
            for name, (on, off) in _ur_rows.items()),
    f"differs={_ur_differs} rows={ {n: (on.advice, off.advice, on.solves, off.solves) for n, (on, off) in _ur_rows.items()} }",
)

_sm_specs = [("target_minus_1", {}), ("target_plus_1", {}), ("power_cap_75", {})]


def _sm_due(age_h, key="k", going=None, held=lambda _n: False, stored=None):
    turn = _sm_tiles.Rotation()
    turn.ended.update({n: (_NP_NOW - timedelta(hours=h), "k") for n, h in age_h.items()})
    out = _sm_tiles.due(turn, stored or {}, _sm_specs, key, _NP_NOW, going, held)
    return out and out[0]


_sm_all = {"target_minus_1": 1.0, "target_plus_1": 2.0, "power_cap_75": 3.0}
_sm_dues = [_sm_due(_sm_all), _sm_due({**_sm_all, "target_plus_1": 6.0}), _sm_due({**_sm_all, "target_plus_1": 5.99}), _sm_due(_sm_all, key="new"),
            _sm_due({**_sm_all, "power_cap_75": -1.0}), _sm_due(_sm_all, going="target_plus_1"), _sm_due({}, held=lambda n: n != "power_cap_75"),
            _sm_due({}, held=lambda _n: True),
            _sm_due({"target_minus_1": 1.0, "target_plus_1": 1.0}, stored={"power_cap_75": {"computed_at": (_NP_NOW - timedelta(hours=1)).isoformat()}})]
R.check("a tile is due after six hours, under another key, where its stamp is ahead of the clock or while under way; not where it is held back, nor before "
        "its stored figure is six hours old after a restart",
        _sm_dues == [None, "target_plus_1", None, "target_minus_1", "power_cap_75", "target_plus_1", "power_cap_75", None, None], str(_sm_dues))


async def _sm_slow_at(seconds, hours_ago=0.0, single=False):
    """Whether a machine whose one what-if took ``seconds`` is slow for a 15-minute interval, and what a tile then says."""
    gate = _np_gate.SolveGate(took={"power_cap_75": (seconds, 1e6 - hours_ago * 3600.0, single)})
    with mock.patch.object(_np_gate, "time", SimpleNamespace(monotonic=lambda: 1e6)):
        async with _np_gate.what_if_time(gate, 15.0):
            pass
        return gate.slow, _np_gate.tile_status(gate, True, "power_cap_75"), _np_gate.tile_status(gate, True, "target_plus_1"), _np_gate.tile_status(gate, False, "power_cap_75")


_sm_slows = [_asyncio.run(_sm_slow_at(*a)) for a in ((899.0,), (900.0,), (900.0, 0.0, True), (900.0, 23.9), (900.0, 24.0), (600.0, 0.0, True))]
R.check("slow is one measurement: a what-if of the last day took the interval",
        _sm_slows == [(False, None, None, None), (True, "paced", "paced", None), (True, "too_slow", "paced", None), (True, "paced", "paced", None),
                      (False, None, None, None), (False, None, None, None)], str(_sm_slows))


async def _sm_slow_plan(plan_s):
    gate = _np_gate.SolveGate(plan_s=plan_s)
    async with _np_gate.what_if_time(gate, 15.0):
        pass
    return gate.slow


_sm_plans = [_asyncio.run(_sm_slow_plan(s)) for s in (299.99, 300.0)]
R.check("slow by the plan alone where three of its solves take the interval, not just under it", _sm_plans == [False, True], str(_sm_plans))


_sm_gate = _np_gate.SolveGate(slow=True, asked="k", took={"slow": (900.0, _np_gate.time.monotonic(), True)}, limit_s=900.0)
_sm_adm = [_np_gate.admit_background(_sm_gate, "slow"), _np_gate.admit_background(_sm_gate, "a"), _np_gate.admit_background(_sm_gate, "b")]
_sm_gate.background_taken = False
_sm_adm += [_np_gate.admit_background(_sm_gate, "b"), _np_gate.admit_background(_sm_gate, "a")]
_sm_gate.background_taken, _sm_gate.asked = False, "new"
_sm_adm += [_np_gate.admit_background(_sm_gate, "a")]
R.check("one what-if per plan; none that is too slow, none beside one under way; that one goes on, and under new inputs a new one begins",
        [a is None for a in _sm_adm] == [True, False, True, True, False, False] and _sm_adm[4] is _sm_adm[1] and _sm_adm[5] is not _sm_adm[1], str(_sm_adm))

_sm_turns, _sm_taken = _sm_tiles.Rotation(), _np_gate.SolveGate(background_taken=True)
R.check("a tile whose cycle already has its what-if keeps its place in the rotation",
        _sm_tiles.begin(_sm_taken, _sm_turns, {}, _sm_specs, _NP_NOW) is None and _sm_turns.cursor == 0, str(_sm_turns))

_sm_answer = {"power_cap_breach_c": 0.5, "baseline_min_room_temperature": 19.0, "min_room_temperature": 18.8, "projected_peak_kw": 9.0,
              _sm_whatif.STEADY_KEY: 12.0}
_sm_advice = [_sm_fuse.fuse_advice({**_sm_answer, **more}, "2026-01", 25.0, 20.0, 13.8, _sm_whatif.STEADY_KEY)
              for more in ({}, {"min_room_temperature": 19.5}, {"power_cap_breach_c": 0.1}, {"min_room_temperature": None}, {"power_cap_breach_c": 0.05, "min_room_temperature": None})]
R.check("the fuse verdict blames the cap for the cold it adds to the uncapped plan and no more, never less than none; 0.05 K is still feasible",
        [a["comfort_shortfall_c"] for a in _sm_advice] == [0.2, 0.0, 0.1, 0.5, 0.05] and [a["feasible"] for a in _sm_advice] == [False, True, False, False, True]
        and _sm_advice[0]["worst_margin_kw"] == 4.8 and _sm_advice[0]["cost_delta_sek_month"] == 12.0, str(_sm_advice))
_sm_stands = [_sm_fuse.advice_stands(*args) for args in (
    ({"month": "2026-01"}, None, _NP_NOW),
    ({"month": "2026-01"}, _NP_NOW + timedelta(days=7), _NP_NOW + timedelta(days=7, seconds=-1)),
    ({"month": "2026-01"}, _NP_NOW + timedelta(days=7), _NP_NOW + timedelta(days=7)),
    ({"month": "2025-12"}, _NP_NOW + timedelta(days=1), _NP_NOW + timedelta(seconds=86399), "2026-01"),
    ({"month": "2025-12"}, _NP_NOW + timedelta(days=1), _NP_NOW + timedelta(days=1), "2026-01"),
    ({"month": "2026-01"}, _NP_NOW + timedelta(days=7), _NP_NOW.replace(month=2, day=1)))]
R.check("the fuse verdict stands while due is ahead inside its month, or inside the month a failed ask awaits retry", _sm_stands == [False, True, False, True, False, False], str(_sm_stands))


async def _sm_failing(advice, start, age, answer, days=5):
    """How often the fuse advisor asks in ``days`` of 15-minute cycles, and what it then holds."""
    _hass, _entry, co = _np_make("sm_failing", {"main_fuse_amperes": 25, "optimization_interval": 15})
    gate, asked = _np_gate.gate_for(co), []
    co._fuse_advisor, co._fuse_advisor_due = dict(advice), None if age is None else start + timedelta(days=7) - age

    async def ask(overrides, **_how):
        asked.append(_sa_dt.now())
        return {**answer, **({} if "error" in answer else {"overrides": overrides})}

    co._simulate_against = ask
    for k in range(days * 96):
        _sa_dt.freeze(start + timedelta(minutes=15 * k))
        async with _np_gate.what_if_time(gate, 15.0):
            await co._maybe_run_fuse_advisor(object())
    return len(asked), co._fuse_advisor


_sm_dec = {"month": "2025-12", "candidate_kw": 13.8, "feasible": True}
try:
    _sm_fails = {k: _asyncio.run(_sm_failing(*a)) for k, a in {
        "last month's verdict": (_sm_dec, _NP_NOW.replace(day=2), timedelta(days=3), {"error": "x"}),
        "this month's verdict, a week old": ({**_sm_dec, "month": "2026-01"}, _NP_NOW, timedelta(days=7), {"error": "x"}),
        "no verdict": ({}, _NP_NOW, None, {"error": "x"}),
        "an answer": (_sm_dec, _NP_NOW.replace(day=2), timedelta(days=3), _sm_answer)}.items()}
finally:
    _sa_dt.freeze(None)
R.check("fuse advice that fails is asked for once a day and keeps the verdict it has, whatever month that is of; an answer stands for the week",
        [n for n, _held in _sm_fails.values()] == [5, 5, 5, 1] and _sm_fails["last month's verdict"][1]["candidate_kw"] == 13.8
        and _sm_fails["last month's verdict"][1]["month"] == "2025-12" and _sm_fails["no verdict"][1]["error"] == "x"
        and _sm_fails["an answer"][1]["month"] == "2026-01", str(_sm_fails))


async def _sm_landing():
    """The no-plan timer fires while the first plan is being published."""
    _hass, _entry, co = _np_make("sm_landing")
    gate, seen = _np_gate.gate_for(co), []
    gate.extras = ((None, "x"),)

    async def step(run, _skipped):
        await run()

    async def publish(_data):
        await _np_issues.async_warn_unplanned(co.hass, gate, "House", 30.0, lambda: "auto", _NP_NOW)

    with mock.patch.object(_np_issues.ir, "async_create_issue", lambda *a, **k: seen.append(a)):
        await _np_gate.async_publish_solved(gate, {}, "auto", True, dict, publish, step)
    return seen


R.check("a plan being published is a plan: no repair is raised beside it", _asyncio.run(_sm_landing()) == [])


def _sm_notice(then):
    """The no-plan notice of one entry: up two intervals after a start, and after ``then``."""
    _hass, entry, co = _np_make(f"sm_notice_{then}")
    entry.title, gate, seen = "House", _np_gate.gate_for(co), []

    async def step(run, _skipped):
        await run()

    async def publish(_data):
        return None

    with mock.patch.object(_np_issues.ir, "async_create_issue", lambda _h, _d, i, **k: seen.append((i, k["translation_placeholders"]))), \
            mock.patch.object(_np_issues.ir, "async_delete_issue", lambda _h, _d, i: seen.append(("clear", i))):
        _asyncio.run(_np_gate.async_publish_solved(_np_gate.gate_for(co), co.data, co._mode, True, dict, publish, step))
        _asyncio.run(_np_issues.async_warn_unplanned(co.hass, _np_gate.gate_for(co), co.entry.title, 30.0, lambda: co._mode, _NP_NOW))
        gate.extras = ((None, "x"),) if then == "plan" else ()
        co._mode = "off" if then == "fixed" else co._mode
        for _ in range(2):
            _asyncio.run(_np_gate.async_publish_solved(_np_gate.gate_for(co), co.data, co._mode, True, dict, publish, step))
    return seen


_sm_up = ("no_plan_after_start", {"name": "House", "minutes": "30"})
_sm_seen = {then: _sm_notice(then) for then in ("plan", "fixed", "nothing")}
R.check("no plan two intervals after a start is a repair, cleared once by the first plan or by a mode without plans, and by nothing else",
        _sm_seen == {"plan": [_sm_up, ("clear", "no_plan_after_start")], "fixed": [_sm_up, ("clear", "no_plan_after_start")], "nothing": [_sm_up]},
        str(_sm_seen))


async def _sm_next():
    """The published next update during a two-second what-if and after it, and the wait then left."""
    _hass, _entry, co = _np_make("sm_next", {"price_tiles_enabled": True, "optimization_interval": 15})
    _np_gate.gate_for(co).landed, seen, real = True, [], _np_cm._await_optimize

    async def tile(_record):
        _np_gate.admit_background(_np_gate.gate_for(co), "t")
        await _np_cm._publish_uncycled(co)
        seen.append(co.data["next_optimization"])
        _sa_dt.freeze(_NP_NOW + timedelta(seconds=2))
        await _asyncio.sleep(2.0)

    co._maybe_refresh_price_tile = tile
    data = await co._async_update_data()
    return seen[0], data["next_optimization"], co.update_interval.total_seconds()


_sa_dt.freeze(_NP_NOW)
try:
    _sm_n = _asyncio.run(_sm_next())
finally:
    _sa_dt.freeze(None)
R.check("the published next update is the cycle's own due time during and after a what-if, not a full interval after it",
        _sm_n[0] == _sm_n[1] == _NP_NOW + timedelta(minutes=15) and 897.0 < _sm_n[2] <= 898.0, str(_sm_n))


async def _sm_payloads(entry_id, extra):
    """Three cycles 15 minutes apart, the readings moved before each; per later cycle what stood published before it,
    the publication ahead of the write, a full build of that instant, the cycle's end and a full build after it."""
    hass, _entry, co = _np_make(entry_id, extra)
    seen, cycles = [], []

    async def act():
        seen.append((dict(co.data), co._build_data_dict()))

    co._apply_action = act
    for k in range(3):
        _sa_dt.freeze(_NP_NOW + timedelta(minutes=15 * k))
        co._prices[2] = {**co._prices[2], "total": 1.0 + k}  # the running hour
        hass.states.set("sensor.outdoor", FakeState(str(-3.0 + 2 * k)))
        hass.states.set("sensor.dhw", FakeState(str(45.0 + 3 * k)))
        before = co.data
        if k:  # what only the plan before may say, and the advisor's last ranking
            co.data = {**before, "why_now": "stale", "manual_plan": "stale", "first_solve_pending_since": _NP_NOW,
                       "sensor_advisor": {"ranked": k}}
        await co.async_refresh()
        full = await _np_cm._with_sensor_advisor(co, co._build_data_dict())
        cycles.append((before, *seen[-1], co.data, full))
    return cycles[1:], len(seen)


for _sm_name, _sm_extra, _sm_moving in (
        ("hot water", {"dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.dhw"}, ("current_price", "outdoor_temperature", "dhw_temperature", "input_ages_at")),
        ("two zones, no tank", {"two_zone_mode": "on"}, ("current_price", "outdoor_temperature", "input_ages_at"))):
    try:
        _sm_cycles, _sm_writes = _asyncio.run(_sm_payloads(f"sm_payloads_{len(_sm_moving)}", _sm_extra))
    finally:
        _sa_dt.freeze(None)
    _sm_off = [sorted({k for k in set(early) | set(ref) if k != "sensor_advisor" and (k not in early or k not in ref or early[k] != ref[k])})
               for _before, early, ref, _end, _full in _sm_cycles]
    R.check(f"the publication ahead of the write equals a full build of that cycle, key by key ({_sm_name})",
            _sm_writes == 3 and _sm_off == [[], []] and all(len(ref) > 100 for _b, _e, ref, _d, _f in _sm_cycles), str(_sm_off))
    _sm_still = [[k for k in (*_sm_moving, "last_optimization") if early.get(k) is None or early.get(k) == before.get(k) or early.get(k) != end.get(k)]
                 for before, early, _ref, end, _full in _sm_cycles]
    R.check(f"it carries this cycle's readings and new plan, none of the cycle before's ({_sm_name})", _sm_still == [[], []], str(_sm_still))
    _sm_old = [(early.get("why_now"), early.get("manual_plan"), early.get("first_solve_pending_since"), early.get("sensor_advisor"))
               for _before, early, _ref, _end, _full in _sm_cycles]
    R.check(f"it says nothing of the plan before, and the advisor's ranking stands as last published ({_sm_name})",
            all(why != "stale" and manual is None and since is None for why, manual, since, _adv in _sm_old)
            and [adv for *_, adv in _sm_old] == [{"ranked": 1}, {"ranked": 2}], str(_sm_old))
    _sm_wrong = [sorted(k for k in set(end) | set(full) if k not in end or k not in full or end[k] != full[k]) for *_, end, full in _sm_cycles]
    R.check(f"the cycle's end publishes every key as a full build of that moment gives it ({_sm_name})",
            _sm_wrong == [[], []] and all(end.get(k) for *_, end, _full in _sm_cycles
                                          for k in ("insight", "battery", "energy_totals_counting_since", "currency")), str(_sm_wrong))

R.section("one frame around both solve paths (R12-MOVE-M6-SOLVE-FRAME)")
# Both paths take their shared steps from ``_framed``. The steps are counted in the source, and what crosses
# the frame is read off real solves: a path that hands on another load, or a frame that drops one, moves a
# figure below. A learned approach is what tells the draw received from the draw shipped.
import ast as _fr_ast  # noqa: E402
from collections import Counter as _FrCounter  # noqa: E402
from pathlib import Path as _FrPath  # noqa: E402

_FR_STEPS = {
    "_compute_baseline_power", "_settle_horizon", "_planned_fuel_sek", "_solve_objectives",
    "_anticipatory_weights", "_build_result",
}


def _fr_sites(source):
    """Each shared step's call sites, and where the saving is worked out; the reference day is no solve path."""
    found = _FrCounter()
    for fn in _fr_ast.walk(_fr_ast.parse(source)):
        if isinstance(fn, _fr_ast.FunctionDef) and fn.name not in ("reference_day", "_start_anchor"):
            for node in _fr_ast.walk(fn):
                if isinstance(node, _fr_ast.Call):
                    found[getattr(node.func, "attr", getattr(node.func, "id", None))] += 1
                elif isinstance(node, _fr_ast.Assign) and isinstance(node.targets[0], _fr_ast.Name) and node.targets[0].id == "savings":
                    found["savings"] += 1
    return {step: found[step] for step in sorted(_FR_STEPS | {"savings"})}


_fr_counted = _fr_sites(_FrPath(_dsp_om.__file__).read_text(encoding="utf-8"))
R.check(
    "each step the two solve paths share has one call site; a step that is not found reads 0 and fails too",
    set(_fr_counted.values()) == {1}, repr(_fr_counted))


def _fr_solve(params, state=None, approach=False, blocked=False, fuel=False):
    """One solve of a cold winter morning, and what each step of it was handed (``got``) and gave (``gave``)."""
    hot = params.get("dhw_enabled", False)
    plant = _dsp_om.ThermalParameters.from_config(_un_house(dhw=hot))
    for key, value in {"dhw_enabled": hot, **params}.items():
        setattr(plant, key, value)
    opt = _DspOpt(_dsp_om.ThermalModel(plant), _DspCfg(horizon_hours=8, time_step_minutes=15))
    n, begins, got, gave = opt.config.n_steps, datetime(2026, 1, 10, tzinfo=UTC), {}, {}
    out, wind, rain, sun = (np.asarray(series, dtype=float)[:n] for series in _un_weather("winter_cold", begins))
    inputs = solve_inputs(
        initial_state=_dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0]),
                                           **{"buffer_tank_temperature": 40.0, "dhw_temperature": 50.0, **(state or {})}),
        prices=np.asarray(_un_prices("winter_typical", begins), dtype=float)[:n], outdoor_temps=out, wind_speeds=wind,
        precipitation=rain, solar_radiation=sun, start_time=begins, dhw_blocked=blocked)
    if approach:
        inputs = replace(inputs, approach=_dsp_om.runs.Approach(
            entry=np.full(8, 3.0), ramp=np.zeros(0), age_h=0.0, bin_h=0.25))
    if fuel:
        inputs = replace(inputs, forecast=replace(
            inputs.forecast, second_source=_dsp_om.SecondSource(capacity_kw=np.full(n, 2.0), design_spread_k=5.0),
            source_cost=np.full(n, 0.02), external_heat_kw=np.full(n, 1.0), fuel_sek_per_kwh={"wood": 0.4}))

    def spied(owner, name):
        real = getattr(owner, name)

        def call(*args, **kwargs):
            out = real(*args, **kwargs)
            got[name], gave[name] = (args, kwargs), out
            if name == "_shipped_and_received" and args[2] is None:
                got.setdefault("_shipped_space", []).append((args[1], out[2]))
            return out
        return _sa_mk.patch.object(owner, name, call)

    with spied(_DspOpt, "_compute_baseline_power"), spied(_DspOpt, "_settle_horizon"), \
            spied(_DspOpt, "_solve_objectives"), spied(_DspOpt, "_build_result"), spied(_dsp_om, "_planned_fuel_sek"), \
            spied(_dsp_om, "_shipped_and_received"), spied(_dsp_om.DhwPlanner, "_baseline_dhw_economics"):
        return opt.optimize(inputs=inputs), got, gave


_FR_COMBI = {**_SA_MOD, "max_electrical_power": 5.0, "mixing_valve_mode": "smart_write", "valve_write_configured": True,
             "buffer_tank_volume": 504.0, "dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_combi_tank_enabled": True,
             "combi_dhw_effectiveness": 0.85, "combi_potable_volume_l": 40.0}
_fr_runs = {
    "space": _fr_solve({}, approach=True),
    "space, a fuel beside the pump": _fr_solve({}, fuel=True),
    "hot water": _fr_solve({"dhw_enabled": True}, approach=True),
    "hot water, a fuel beside the pump": _fr_solve({"dhw_enabled": True}, fuel=True),
    "hot water blocked on a cold tank": _fr_solve({"dhw_enabled": True}, state={"dhw_temperature": 15.0}, blocked=True),
    "combi store": _fr_solve(_FR_COMBI),
}


def _fr_paid(name):
    """The figures of one solve worked out from the steps' own answers, beside the published ones."""
    result, got, gave = _fr_runs[name]
    bill, reference = gave["_solve_objectives"][3], gave["_compute_baseline_power"][0]
    if "_baseline_dhw_economics" in gave:
        received, (extra, base, paid, _hot) = got["_baseline_dhw_economics"][0][6], gave["_baseline_dhw_economics"]
    else:
        shipped = np.asarray(result.power_schedule)
        received = next(recv for sent, recv in got["_shipped_space"] if np.array_equal(sent, shipped))
        extra = 0.0
        base, paid = float(bill(reference)), float(bill(received))
    return SimpleNamespace(
        result=result, got=got, gave=gave, reference=reference, received=received, extra=extra, bill=bill,
        figures=(paid, base, base - paid - gave["_settle_horizon"] - sum(gave["_planned_fuel_sek"].values())))


_fr_all = {name: _fr_paid(name) for name in _fr_runs}
R.check(
    "a published bill is the draw as received, the reference's bill is the thermostat's, and the saving is what is "
    "left of the two after the settlement and the fuels",
    all((s.result.predicted_cost, s.result.baseline_cost, s.result.predicted_savings) == s.figures for s in _fr_all.values())
    and all(sum(_fr_all[name].gave["_planned_fuel_sek"].values()) > 0.0 for name in _fr_all if "a fuel" in name),
    repr({name: (s.result.predicted_cost, s.result.baseline_cost, s.result.predicted_savings, s.figures)
          for name, s in _fr_all.items()}))
_fr_space = _fr_all["space"]
R.check(
    "the space path bills the draw the house receives, not the one shipped: under a learned approach the two pay "
    "differently (null: without one, they are the same draw)",
    _fr_space.result.predicted_cost == float(_fr_space.bill(_fr_space.received))
    != float(_fr_space.bill(np.asarray(_fr_space.result.power_schedule)))
    and np.array_equal(_fr_all["space, a fuel beside the pump"].received,
                       np.asarray(_fr_all["space, a fuel beside the pump"].result.power_schedule)),
    f"{_fr_space.result.predicted_cost} {_fr_space.bill(np.asarray(_fr_space.result.power_schedule))}")
R.check(
    "the published baseline is the thermostat's draw; with hot water it is that and the always-hot tank's",
    all(np.allclose(s.result.baseline_power_schedule, s.reference + s.extra, atol=1e-9) for s in _fr_all.values())
    and all(np.any(np.asarray(s.extra) > 0.0) == ("space" not in name) for name, s in _fr_all.items()),
    repr({name: float(np.sum(s.result.baseline_power_schedule)) for name, s in _fr_all.items()}))
_fr_ends = {name: (s.got["_settle_horizon"][0], s.got["_settle_horizon"][1].get("dhw_caps")) for name, s in _fr_all.items()}
R.check(
    "the settlement is handed the tank's cap where there is a tank, and a reference that ends with it at the setpoint "
    "without writing that into the baseline's own end",
    all((caps is None) == ("space" in name) for name, (_a, caps) in _fr_ends.items())
    and all("dhw" in caps and args[4].dhw_temperature == _fr_runs[name][1]["_solve_objectives"][0][0].model.params.dhw_setpoint
            for name, (args, caps) in _fr_ends.items() if caps is not None)
    and all(s.gave["_compute_baseline_power"][1].dhw_temperature != s.got["_settle_horizon"][0][4].dhw_temperature
            for name, s in _fr_all.items() if "space" not in name),
    repr({name: (args[4].dhw_temperature, caps) for name, (args, caps) in _fr_ends.items()}))
_fr_stamped = {name: (s.result.dhw_breach_cost > 0.0, len(s.result.dhw_cop))
               for name, s in _fr_all.items()}
R.check(
    "what the hot-water path alone works out reaches the result: the shortfall of a tank that may not heat, and the "
    "tank's COP per step",
    _fr_stamped["hot water"] == (False, 32) and _fr_stamped["hot water blocked on a cold tank"] == (True, 32)
    and _fr_stamped["space"] == (False, 0), repr(_fr_stamped))

R.section("R12-OWNER-NIGHT-MINIMUM: night_min_offset floor and comfort band")
from datetime import date as _no_date  # noqa: E402
from heatpump_optimizer import away as _no_away  # noqa: E402
from heatpump_optimizer import const as _no_const  # noqa: E402

_NO_DHW = SimpleNamespace(dhw_min_temp=45.0, dhw_idle_min_temp=42.0)

# The night floor sits night_min_offset K under min_temperature.
from heatpump_optimizer import comfort_band as _no_band  # noqa: E402


def _no_floors(**stored):
    cfg = _DspCfg.from_mapping({"min_temperature": 19.0, **stored})
    return cfg.get_temp_bounds(3.0)[0], cfg.get_temp_bounds(12.0)[0]


_no_got = [_no_floors(), _no_floors(night_min_offset=0), _no_floors(night_min_offset=1), _no_floors(night_min_offset=3)]
R.check(
    "the night floor is min_temperature less night_min_offset, 0.5 K unset; the day floor is not moved",
    _no_got == [(18.5, 19.0), (19.0, 19.0), (18.0, 19.0), (16.0, 19.0)],
    repr(_no_got),
)
_no_wide = [
    _DspCfg(min_temp=m, unwidened_min_temp=u, night_min_offset=off).get_temp_bounds(3.0)[0]
    for m, u, off in ((15.0, 16.0, 1.0), (16.5, 18.0, 1.0), (15.0, 15.5, 1.0), (15.0, 16.0, 0.0), (15.0, 16.0, 3.0))
]
R.check(
    "a widened night floor stops at the lower of 15 C and the unwidened night floor across offsets",
    _no_wide == [15.0, 15.5, 14.5, 15.0, 13.0],
    repr(_no_wide),
)
_no_wide_solved = []
for _no_m, _no_o in ((15.5, 1.0), (17.0, 1.0)):
    _no_wc = _DspCfg(horizon_hours=1, min_temp=_no_m, night_min_offset=_no_o)
    _no_wb, _ = _no_away.solve_bands(_no_wc, _NO_DHW, _no_away.AwayState(), (_no_const.ECONOMY_MIN_TEMP_WIDENING,))
    _no_wide_solved.append(replace(_no_wc, **_no_wb).get_temp_bounds(3.0)[0])
R.check(
    "solve_bands widening applies night_min_offset on the unwidened night floor",
    _no_wide_solved == [14.5, 15.0],
    repr(_no_wide_solved),
)
_no_hol = _DspCfg(
    horizon_hours=1, min_temp=19.0, night_min_offset=3.0, holiday_comfort_day=18.0, holiday_comfort_night=14.0,
    holiday_dates=frozenset({_no_date(2026, 12, 25)}),
)
_no_hol_night = _no_hol.get_temp_bounds(3.0, when=datetime(2026, 12, 25, 3, 0, tzinfo=UTC))[0]
R.check(
    "a holiday setback below the night floor still wins at a 3 K offset",
    _no_hol_night == 14.0 and _no_hol.get_temp_bounds(3.0)[0] == 16.0,
    repr(_no_hol_night),
)


def _no_judged(night, key=_no_const.CONF_COMFORT_TEMP_NIGHT, **extra):
    candidate = {_no_const.CONF_MIN_TEMP: 19.0, key: night, **extra}
    return _no_band.errors(candidate, {}), _no_band.numbers(_no_band.violations(candidate, {}))


_no_night = _no_const.CONF_COMFORT_TEMP_NIGHT
_no_off = _no_const.CONF_NIGHT_MIN_OFFSET
_no_under = _no_judged(18.0)
R.check(
    "a night temperature under the night limit is night_below_limit, with the night and the limit",
    _no_under == ({_no_night: "night_below_limit"}, {"night": "18", "limit": "18.5", "count": "1"}),
    repr(_no_under),
)
_no_zero = _no_judged(18.8, **{_no_off: 0})
R.check(
    "at offset 0 the night limit is the minimum itself",
    _no_zero == ({_no_night: "night_below_limit"}, {"night": "18.8", "limit": "19", "count": "1"}),
    repr(_no_zero),
)
_no_between = [_no_judged(18.5)[0], _no_judged(18.8)[0], _no_judged(18.0, **{_no_off: 1.0})[0]]
R.check(
    "from the night limit up to the minimum the night temperature is accepted",
    _no_between == [{}] * 3,
    repr(_no_between),
)
_no_float = _no_judged(18.9, **{_no_off: 0.1})[0]
R.check(
    "a night temperature on a limit that rounds in binary (19 - 0.1) is not below it",
    _no_float == {},
    repr(_no_float),
)
_no_day = _no_judged(18.8, key=_no_const.CONF_COMFORT_TEMP_DAY, **{_no_const.CONF_COMFORT_TEMP_NIGHT: 18.8})[0]
R.check(
    "the day temperature under the minimum is refused as before, whatever the night may do",
    _no_day == {_no_const.CONF_COMFORT_TEMP_DAY: "comfort_outside_band"},
    repr(_no_day),
)
_no_over = _no_judged(23.5, **{_no_const.CONF_COMFORT_TEMP_DAY: 23.5})[0]
R.check(
    "a night temperature over the maximum is still comfort_outside_band",
    _no_over == {_no_const.CONF_COMFORT_TEMP_DAY: "comfort_outside_band", _no_night: "comfort_outside_band"},
    repr(_no_over),
)
_no_clean = [_no_judged(19.0)[0], _no_judged(16.0, key=_no_const.CONF_HOLIDAY_COMFORT_NIGHT)[0]]
R.check(
    "a night on the minimum, and a holiday night under the limit, are no error",
    _no_clean == [{}, {}],
    repr(_no_clean),
)



# Helpers moved with #4934 from tests/features_model.py
import math as _oa_math  # noqa: E402
from datetime import timezone as _oa_tz  # noqa: E402
from heatpump_optimizer import optimizer as _pl_opt  # noqa: E402
from heatpump_optimizer import thermal_model as _hm_tm  # noqa: E402
from profiles import solve_inputs as _lx_inputs  # noqa: E402
_lx_start = datetime(2026, 1, 15, tzinfo=_oa_tz.utc)
R.section("#4934: outdoor forecast anchoring to live thermometer via plan_step.hold_current_hour")
from heatpump_optimizer import plan_step as _oa_ps  # noqa: E402
_oa_starts = [_lx_start + timedelta(minutes=15 * i) for i in range(16)]
_oa_ot = [12.0] * 16
_oa_same = _oa_ps.hold_current_hour(list(_oa_ot), _oa_starts, 12.0, decay_hours=_oa_ps.OUTDOOR_ANCHOR_TAU_HOURS)
_oa_cold = _oa_ps.hold_current_hour(list(_oa_ot), _oa_starts, 10.0, decay_hours=_oa_ps.OUTDOOR_ANCHOR_TAU_HOURS)
_oa_warm = _oa_ps.hold_current_hour(list(_oa_ot), _oa_starts, 14.0, decay_hours=_oa_ps.OUTDOOR_ANCHOR_TAU_HOURS)
_oa_none = _oa_ps.hold_current_hour(list(_oa_ot), _oa_starts, None, decay_hours=_oa_ps.OUTDOOR_ANCHOR_TAU_HOURS)
_oa_nan = _oa_ps.hold_current_hour(list(_oa_ot), _oa_starts, float("nan"), decay_hours=_oa_ps.OUTDOOR_ANCHOR_TAU_HOURS)
_oa_short = _oa_ps.hold_current_hour(list(_oa_ot), _oa_starts[:6], 10.0, decay_hours=_oa_ps.OUTDOOR_ANCHOR_TAU_HOURS)
_oa_no_decay = _oa_ps.hold_current_hour(list(_oa_ot), _oa_starts, 10.0)
R.check("#4934 null control: matching live thermometer or None leaves forecast unchanged; decay_hours=0 keeps later hours raw",
        _oa_same == _oa_ot and _oa_none == _oa_ot and _oa_no_decay == [10.0] * 4 + [12.0] * 12
        and all(v == 12.0 for v in _oa_short[6:]) and _oa_short[4] < 12.0 and _oa_nan[4] == 12.0)
R.check("#4934: 2 K colder live thermometer anchors hour 0 to 10 C and decays exponentially into hours 1+",
        _oa_cold[:4] == [10.0] * 4
        and abs(_oa_cold[4] - (12.0 - 2.0 * _oa_math.exp(-1.0 / _oa_ps.OUTDOOR_ANCHOR_TAU_HOURS))) < 1e-12
        and 10.0 < _oa_cold[4] < _oa_cold[8] < _oa_cold[15] < 12.0
        and 12.0 < _oa_warm[15] < _oa_warm[8] < 14.0,
        f"cold={_oa_cold[:10]}")

# Live coordinator._weather_series end-to-end check (the exact path hold_current_hour owns):
_oa_p = _hm_tm.ThermalParameters.from_config({
    "target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0,
    "heat_pump_max_power": 6.0, "heat_pump_min_power": 1.0,
    "house_heat_loss_coefficient": 1.0, "dhw_tank_volume": 50.0, "buffer_tank_volume": 200.0,
})
_oa_m = _hm_tm.ThermalModel(_oa_p)
_oa_cfg = _pl_opt.OptimizationConfig(target_temp=21.0, min_temp=17.0, max_temp=23.0)
_oa_fc_starts = [_lx_start + timedelta(minutes=15 * i) for i in range(96)]
_oa_fc_raw = [12.0] * 96
_oa_fc_anchored = np.asarray(_oa_ps.hold_current_hour(_oa_fc_raw, _oa_fc_starts, 10.0, decay_hours=_oa_ps.OUTDOOR_ANCHOR_TAU_HOURS), dtype=float)
_oa_px = np.concatenate([np.full(24, 1.5), np.full(24, 1.0), np.full(24, 1.8), np.full(24, 1.1)])
_oa_st_cold = _hm_tm.ThermalState(room_temperature=17.3, slab_temperature=18.5, outdoor_temperature=10.0, buffer_tank_temperature=30.0, dhw_temperature=50.0)
_oa_r_raw = _pl_opt.HeatPumpOptimizer(_oa_m, _oa_cfg).optimize(inputs=_lx_inputs(
    initial_state=_oa_st_cold, prices=_oa_px, outdoor_temps=np.asarray(_oa_fc_raw, dtype=float), start_time=_lx_start))
_oa_r_anc = _pl_opt.HeatPumpOptimizer(_oa_m, _oa_cfg).optimize(inputs=_lx_inputs(
    initial_state=_oa_st_cold, prices=_oa_px, outdoor_temps=_oa_fc_anchored, start_time=_lx_start))
_oa_sim_anc = _oa_m.simulate_trajectory_with_dhw(
    _oa_st_cold, np.asarray(_oa_r_anc.power_schedule[:16]), np.asarray(_oa_r_anc.dhw_power_schedule[:16]),
    _hm_tm.WeatherSeries(outdoor_temps=np.full(16, 10.0)), step_hours=np.arange(16) / 4.0)[0]
_oa_sim_raw = _oa_m.simulate_trajectory_with_dhw(
    _oa_st_cold, np.asarray(_oa_r_raw.power_schedule[:16]), np.asarray(_oa_r_raw.dhw_power_schedule[:16]),
    _hm_tm.WeatherSeries(outdoor_temps=np.full(16, 10.0)), step_hours=np.arange(16) / 4.0)[0]
R.check("#4934: anchored forecast plans more near-term heat and keeps light house warmer under real 10 C",
        float(np.sum(_oa_r_anc.power_schedule[:16])) > float(np.sum(_oa_r_raw.power_schedule[:16]))
        and float(np.min(_oa_sim_anc)) > float(np.min(_oa_sim_raw)),
        f"anc_kwh={float(np.sum(_oa_r_anc.power_schedule[:16]))/4:.3f} raw_kwh={float(np.sum(_oa_r_raw.power_schedule[:16]))/4:.3f} min_anc={float(np.min(_oa_sim_anc)):.2f} min_raw={float(np.min(_oa_sim_raw)):.2f}")



R.section("freq_control: boundary guards for FrequencyMap and FrequencyWatchdog")
from heatpump_optimizer import freq_control as _fc2_mod  # noqa: E402

_fc2_map = _fc2_mod.FrequencyMap()
_fc2_map.observe(5.0, 0.5, 20.0, 60.0)
_fc2_map.observe(40.0, 0.05, 20.0, 60.0)
_fc2_map.observe(40.0, 1.0, 40.0, 40.0)
R.check(
    "freq map: rejects hz below hz_min, kw at 0.05 floor, and zero span without crashing",
    _fc2_map.buckets == {},
    repr(_fc2_map.buckets),
)
_fc2_map.observe(60.0, 1.0, 20.0, 60.0)
_fc2_map.observe(20.0, 20.0 * _fc2_mod.FREQ_MAX_KW_PER_HZ, 20.0, 60.0)
R.check(
    "freq map: clips hz==hz_max into the top decile and accepts ratio==FREQ_MAX_KW_PER_HZ",
    sorted(_fc2_map.buckets) == [0, _fc2_mod.FREQ_DECILES - 1],
    repr(_fc2_map.buckets),
)
_fc2_sparse = _fc2_mod.FrequencyMap()
_fc2_sparse.observe(40.0, 2.0, 20.0, 60.0)
_fc2_seeded = _fc2_mod.FrequencyMap()
for _ in range(_fc2_mod.FREQ_MIN_SAMPLES):
    _fc2_seeded.observe(42.0, 2.1, 20.0, 60.0)
_fc2_mid_hz, _fc2_pred_kw = _fc2_seeded._evidenced(20.0, 60.0)[0]
R.check(
    "freq map: requires FREQ_MIN_SAMPLES, rejects zero span in _evidenced/summary, and matches exact target",
    _fc2_sparse.recommend(2.0, 20.0, 60.0) is None
    and _fc2_seeded.recommend(2.0, 40.0, 40.0) is None
    and _fc2_seeded.summary(40.0, 40.0)["5"]["mid_hz"] == 0.0
    and _fc2_seeded.evidence_exhausted(_fc2_pred_kw, 20.0, 60.0) is False,
    f"sparse={_fc2_sparse.recommend(2.0, 20.0, 60.0)} pred={_fc2_pred_kw}",
)
_fc2_loaded = _fc2_mod.FrequencyMap.from_dict({"0": [_fc2_mod.FREQ_MAX_KW_PER_HZ, 5]})
R.check(
    "freq map: from_dict accepts a ratio exactly at FREQ_MAX_KW_PER_HZ",
    0 in _fc2_loaded.buckets,
    repr(_fc2_loaded.buckets),
)
_fc2_wd_none = _fc2_mod.FrequencyWatchdog()
_fc2_wd_edge = _fc2_mod.FrequencyWatchdog()
_fc2_wd_edge.note_command(40.0)
_fc2_wd_edge.note_report(40.0, active=True)  # consume grace
_fc2_none_ret = _fc2_wd_edge.note_report(None, active=True)
_fc2_edge_trips = [_fc2_wd_edge.note_report(40.0 + _fc2_mod.FREQ_DIVERGENCE_HZ, active=True) for _ in range(3)]
_fc2_wd_over = _fc2_mod.FrequencyWatchdog()
_fc2_wd_over.note_command(40.0)
_fc2_wd_over.note_report(40.0, active=True)  # consume grace
_fc2_over_trips = [_fc2_wd_over.note_report(46.0, active=True) for _ in range(3)]
R.check(
    "freq watchdog: ignores missing command/report, holds at FREQ_DIVERGENCE_HZ, and trips past 5 Hz",
    _fc2_wd_none.note_report(40.0, active=True) is False
    and _fc2_none_ret is False
    and _fc2_edge_trips == [False, False, False] and not _fc2_wd_edge.tripped and _fc2_wd_edge.strikes == 0
    and _fc2_over_trips == [False, False, True] and _fc2_wd_over.tripped,
    f"edge={_fc2_edge_trips}/{_fc2_wd_edge.strikes} over={_fc2_over_trips}",
)

R.section("#5065: nothing is booked in a step that is over when the plan lands")

from datetime import timedelta as _ll_delta  # noqa: E402
from unittest import mock as _ll_mock  # noqa: E402

from harness import FakeState as _LlState  # noqa: E402
from homeassistant.util import dt as _ll_dt  # noqa: E402
from plants import _r9f13_inline as _ll_inline  # noqa: E402
from heatpump_optimizer import coordinator as _ll_cm, solve_gate as _ll_gate  # noqa: E402

_LL_FIVE = _R9F13_NOW.replace(hour=17)


def _ll_evening(solve_s, *before, asked=10.0, tanks=None, **more):
    """``(the coordinator, the plan in force until then, the new one, the limits it was solved under)``.

    The tank is read at 44 °C in its 17:00 window, ``asked`` minutes past, by a solve of ``solve_s`` seconds.
    The solves before it took ``before`` seconds each with the tank warm; None is one that failed at once.
    ``tanks`` are the readings of all of them in turn, °C, where the tank is not warm until the last.
    """
    _ll_dt.freeze(_LL_FIVE)
    hass, _entry, c = _r9f13_make(f"ll_{solve_s}_{before}_{asked}", {
        "dhw_enabled": True, "dhw_tank_volume": 150, "dhw_temp_entity": "sensor.dhw", "dhw_schedule_enabled": True,
        "dhw_windows": "17:00-21:00", "dhw_legionella_enabled": False, **more})
    seen = []

    async def cycle(at_min, seconds, tank):
        at = [at_min * 60.0]

        async def solve(hass, optimizer, inputs):
            seen.append(inputs.limits)
            result = None if seconds is None else await _ll_inline(hass, optimizer, inputs)
            at[0] += seconds or 0.1
            _ll_dt.freeze(_LL_FIVE + _ll_delta(seconds=at[0]))
            if result is None:
                raise RuntimeError("no plan")
            return result

        _ll_dt.freeze(_LL_FIVE + _ll_delta(seconds=at[0]))
        for name, value in (("sensor.dhw", tank), ("sensor.indoor", 21.0)):
            hass.states.set(name, _LlState(str(value), unit="°C"))
        await c._update_current_state()
        with _ll_mock.patch.object(_ll_cm, "_await_optimize", solve), \
                _ll_mock.patch.object(_ll_gate, "time", SimpleNamespace(monotonic=lambda: at[0])):
            await c.async_run_optimization()

    async def evening():
        read = tanks or (*[55.0] * len(before), 44.0)
        for k, seconds in enumerate(before):
            await cycle(asked - 25.0 * (len(before) - k), seconds, read[k])
        was = c._optimization_result
        await cycle(asked, solve_s, read[-1])
        return c, was, c._optimization_result, seen[-1]

    try:
        return _asyncio.run(evening())
    finally:
        _ll_dt.freeze(None)


def _ll_duty(plan, landed_min):
    """The hot-water duty the pump gets in the quarter the plan lands in and the next: kW each."""
    step = int(landed_min // 15)
    return [round(float(kw), 1) for start, kw in zip(plan.timestamps, plan.dhw_power_schedule)
            if (start - _LL_FIVE).total_seconds() / 900.0 in (step, step + 1)]


_ll_c, _ll_was, _ll_slow, _ll_slow_limits = _ll_evening(480.0, 480.0)
R.check("a solve of 8 minutes across a quarter's end: the cold tank is charged in the quarter the plan lands in or the next",
        max(_ll_duty(_ll_slow, 18.0)) >= 2.0, f"{_ll_duty(_ll_slow, 18.0)} {[round(float(x), 1) for x in _ll_slow.dhw_power_schedule[:5]]}")
_ll_i = _ll_was.timestamps.index(_ll_slow.timestamps[0])
_ll_ran, _ll_share = _ll_was.power_schedule[_ll_i], _ll_was.dhw_power_schedule[_ll_i]
R.check("the quarter that is over carries no more hot water, nor heating, than the plan then in force ran there: a share beside heating is no charge",
        0.1 < _ll_share < 1.0 and _ll_slow.dhw_power_schedule[0] <= _ll_share + 1e-6 and _ll_slow.power_schedule[0] <= _ll_ran + 1e-6,
        f"{_ll_slow.dhw_power_schedule[0]} {_ll_share} {_ll_slow.power_schedule[0]} {_ll_ran}")
_ll_fast = _ll_evening(20.0, 20.0)
R.check("null control: a solve of 20 seconds is held in no quarter and charges the tank at once, across a quarter's end too",
        _ll_fast[3].held_kw is None and _ll_duty(_ll_fast[2], 10.0)[0] >= 2.0 and _ll_evening(20.0, 20.0, asked=14.8)[3].held_kw is None,
        f"{_ll_fast[3].held_kw} {_ll_duty(_ll_fast[2], 10.0)}")
R.check("the tank a plan starts from is the one measured, whatever the plan before it booked",
        abs(_ll_slow.dhw_temp_trajectory[0] - 44.0) < 1e-9 and abs(_ll_fast[2].dhw_temp_trajectory[0] - 44.0) < 1e-9)


#: The houses the rule crosses: what each adds to the evening's options, and whether it has hot water.
_LL_HOUSES = (
    ("no hot water", {"dhw_enabled": False}, False), ("two zones", {"two_zone_mode": "on"}, True),
    ("a commanded valve on a store", {"mixing_valve_mode": "smart_write", "mixing_valve_target_entity": "number.valve", "buffer_tank_volume": 750.0}, True),
    ("a hand-set valve on a store", {"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0}, True),
    ("levels held to the pump's floor", {"heat_pump_switch_entity": "switch.pump"}, True),
    ("a main fuse", {"fuse_guard_enabled": True, "main_fuse_amperes": 22, "main_fuse_phases": 1}, True),
)


def _ll_house(more):
    """The step that is over, ``(heating, its ceiling, hot water, its ceiling)`` in kW, and the charge in the two quarters after it."""
    _c, was, plan, _limits = _ll_evening(480.0, 480.0, **more)
    i = was.timestamps.index(plan.timestamps[0])
    return (plan.power_schedule[0], was.power_schedule[i], (plan.dhw_power_schedule or [0.0])[0], (was.dhw_power_schedule or [0.0] * (i + 1))[i],
            max(_ll_duty(plan, 18.0), default=0.0))


_ll_houses = {name: (_ll_house(more), wet) for name, more, wet in _LL_HOUSES}
R.check("in every kind of house the quarter that is over carries nothing added, and the charge follows at once",
        all(heat <= top + 1e-6 and hot <= hot_top + 1e-6 and (next_kw >= 2.0) == wet for (heat, top, hot, hot_top, next_kw), wet in _ll_houses.values()), f"{_ll_houses}")


#: Houses whose charge runs far under the pump's 5 kW: 9.13 A on one phase leaves 2.1 kW.
_LL_FUSE = {"fuse_guard_enabled": True, "main_fuse_amperes": 9.13, "main_fuse_phases": 1}
_LL_SMALL_CHARGES = (
    ("a main fuse", _LL_FUSE), ("two zones under a main fuse", {**_LL_FUSE, "two_zone_mode": "on"}),
    ("a store under a main fuse", {**_LL_FUSE, "mixing_valve_mode": "manual", "buffer_tank_volume": 750.0}),
    ("levels held to the pump's floor under a main fuse", {**_LL_FUSE, "heat_pump_switch_entity": "switch.pump"}),
    ("a smaller fuse", {**_LL_FUSE, "main_fuse_amperes": 7.0}),
)


def _ll_kept(more):
    """A cold tank read at 17:00 and again at 17:15, solves of 8 minutes: hot water, kW, in the first plan's
    second quarter, and in the plan after it in that same quarter, which is over when it lands."""
    _c, was, plan, limits = _ll_evening(480.0, 480.0, 480.0, asked=40.0, tanks=(55.0, 46.0, 47.0), **more)
    i = was.timestamps.index(plan.timestamps[0])
    return round(float(was.dhw_power_schedule[i]), 2), round(float(plan.dhw_power_schedule[0]), 2), limits.held_kw.shape[1]


_ll_small = {name: _ll_kept(more) for name, more in _LL_SMALL_CHARGES}
R.check("a charge a fuse makes small is still a charge: the next slow plan keeps the quarter it runs in",
        all(0.1 < was < 2.5 and 0.1 < now <= was + 1e-6 and steps == 2 for was, now, steps in _ll_small.values()), f"{_ll_small}")


_ll_c, _ll_was, _ll_part, _ = _ll_evening(480.0, 480.0, asked=0.0, **_LL_FUSE)
R.check("a plan that lands in the quarter it starts in charges at once, at the charge's own level and not at the quarter's mean",
        abs(_ll_part.dhw_power_schedule[0] - 2.1) < 0.02 and _ll_part.power_schedule[0] + _ll_part.dhw_power_schedule[0] <= 2.1 + 1e-6,
        f"{_ll_part.dhw_power_schedule[:4]} {_ll_part.power_schedule[:4]}")


def _ll_first_charge(*args, **more):
    """Minutes past 17:00 of the new plan's first real charge, and how many quarters are over, or partly over, for the solve."""
    _c, _was, plan, limits = _ll_evening(*args, **more)
    first = next(start for start, kw in zip(plan.timestamps, plan.dhw_power_schedule) if kw >= 2.0)
    return (first - _LL_FIVE).total_seconds() / 60.0, 0 if limits.held_kw is None else limits.held_kw.shape[1]


# (case, (this solve, the ones before, seconds), (first charge, minutes past 17:00, quarters held)); asked for at 17:10.
for _ll_name, _ll_times, _ll_want in (
    ("none timed yet: as before, this one plan may book the quarter it loses", (480.0,), (0.0, 0)),
    ("too short: the same, and the next guess is this solve's own time", (480.0, 20.0), (0.0, 0)),
    ("too long: the charge waits for the quarter the guess ends in, no further", (20.0, 480.0), (15.0, 2)),
    ("longer than a quarter: every quarter that is over is held", (1260.0, 1260.0), (30.0, 3)),
    ("a solve before it that failed at once does not shorten the guess", (480.0, 480.0, 480.0, None), (15.0, 2)),
):
    _ll_got = _ll_first_charge(*_ll_times)
    R.check(f"the guess at the solve's time, {_ll_name}", _ll_got == _ll_want, f"{_ll_got}, want {_ll_want}")

R.section("R12 survivor checks: plan seam (grid_fee, plan_slots, pv)")
from heatpump_optimizer import grid_fee as _r12p_gf  # noqa: E402
from heatpump_optimizer import plan_slots as _r12p_ps  # noqa: E402
from heatpump_optimizer import pv as _r12p_pv  # noqa: E402

try:
    _r12p_gf.parse_rules("0.5")
    _r12p_missing_eq = False
except _r12p_gf.GridFeeError as _r12p_err:
    _r12p_missing_eq = "no '= rate'" in str(_r12p_err)
_r12p_abs_tie = _r12p_gf.max_abs_component(
    _r12p_gf.GridFeeSchedule(mode=_r12p_gf.MODE_RULES, fixed=0.25, rules=_r12p_gf.parse_rules("= -0.25"))
)
R.check(
    "grid_fee rejects a rule without = rate and keeps source fixed on a max_abs tie",
    _r12p_missing_eq and _r12p_abs_tie == (0.25, "fixed"),
    f"missing_eq={_r12p_missing_eq} abs_tie={_r12p_abs_tie!r}",
)
_r12p_t0 = datetime(2026, 6, 1, 12, 0, tzinfo=UTC)
_r12p_s_shared = _r12p_ps.plan_slots([_r12p_t0], [1.0], [5.0], 1e-9, other_powers=[1.0])
_r12p_s_energy = _r12p_ps.plan_slots([_r12p_t0], [1.0], [5.0], 1e-9)
R.check(
    "plan_slots omits shared_kwh and zeros avg_price at exact 1e-9 boundary",
    len(_r12p_s_shared) == 1 and "shared_kwh" not in _r12p_s_shared[0]
    and len(_r12p_s_energy) == 1 and _r12p_s_energy[0]["avg_price"] == 0.0,
    f"shared={_r12p_s_shared!r} energy={_r12p_s_energy!r}",
)
_r12p_blend0 = _r12p_pv.blended_block_prices(np.array([1.5]), np.array([0.0]), 0.3, 0.0)
_r12p_nonfin = _r12p_pv.forecast_production_kw(np.array([np.inf, np.nan]), _r12p_pv.PVConfig(enabled=True, peak_kw=0.0))
_r12p_disabled = _r12p_pv.forecast_production_kw(np.full(4, 1000.0), _r12p_pv.PVConfig(enabled=False, peak_kw=8.0))
_r12p_sum_edge = _r12p_pv.summarize(np.array([1e-6]), np.array([1e-6]), 1.0)
R.check(
    "pv clamps zero block_kw, zeroes disabled/zero-peak arrays on non-finite irradiance, and treats 1e-6 surplus as zero hours",
    bool(np.isfinite(_r12p_blend0[0])) and float(_r12p_blend0[0]) == 1.5
    and _r12p_nonfin.tolist() == [0.0, 0.0]
    and float(_r12p_disabled.sum()) == 0.0
    and _r12p_sum_edge["surplus_hours"] == 0.0,
    f"blend0={_r12p_blend0!r} nonfin={_r12p_nonfin!r} dis={_r12p_disabled!r} sum={_r12p_sum_edge!r}",
)

R.section("R12-SURV-b3-tariff: zero-threshold and zero-window guards in tariff.py")
_tb3_neg_zero = _rmt_tf._smooth_topk_sum(np.array([-5.0, 0.0]), 1, 0.1)
_tb3_batch_k0 = _rmt_tf._smooth_topk_sum_batch(np.array([[1.0, 2.0]]), 0, 0.1)
_tb3_mask_tariff = _rmt_tf.CapacityTariff(peak_hours=((17, 19),), offpeak_factor=0.5, window_minutes=60)
_tb3_wf0 = _rmt_tf.window_factors(_tb3_mask_tariff, datetime(2026, 2, 1, 12, 0, tzinfo=UTC), 0)
_tb3_wf2 = _rmt_tf.window_factors(_tb3_mask_tariff, datetime(2026, 2, 1, 12, 0, tzinfo=UTC), 2)
R.check(
    "tariff smooth top-k guards [-5, 0] and k=0, and window_factors returns None for n_windows == 0",
    _tb3_neg_zero == 0.0
    and np.array_equal(_tb3_batch_k0, np.array([0.0]))
    and _tb3_wf0 is None
    and _tb3_wf2 is not None and _tb3_wf2.size == 2,
    f"neg_zero={_tb3_neg_zero!r} k0={_tb3_batch_k0!r} wf0={_tb3_wf0!r} wf2={_tb3_wf2!r}",
)

R.section("R13-HOTFIX-LIVE-1: why now names what raised the lower limit, and from which setting (#5066)")
# The reported house: a lower limit of 19.5 C, a target of 21 C and a humidity whose mold floor is over the target.
from heatpump_optimizer import zone_groups as _fr_zg  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _FrOpt, OptimizationConfig as _FrCfg  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel as _FrTM, ThermalParameters as _FrTP, ThermalState as _FrState  # noqa: E402
from profiles import solve_inputs as _fr_inputs  # noqa: E402
from heatpump_optimizer import solve_record as _fr_wi  # noqa: E402
from heatpump_optimizer.zone_solver import ZoneComfort as _FrZone  # noqa: E402

_FR_HOME = dict(target_temp=21.0, min_temp=19.5, max_temp=23.0)
_fr_mold = _fr_wi.capped_floors(_fr_wi.mold_floors_for(np.full(96, -6.0), vapor_pressure(20.6, 65.0), 0.75), 21.0)


_FR_T0 = datetime(2026, 1, 15, 14, 0, tzinfo=timezone.utc)
_FR_HOUR = (14 + np.arange(96) / 4) % 24
_FR_DEAR = np.where((_FR_HOUR >= 14) & (_FR_HOUR < 22), 3.0, np.where((_FR_HOUR >= 10) & (_FR_HOUR < 14), 2.1, 2.33))


def _fr_floor(limits=None, cfg=_FR_HOME, **params):
    opt = _FrOpt(_FrTM(_FrTP(max_electrical_power=1.9, **params)), _FrCfg(horizon_hours=24, time_step_minutes=15, **cfg))
    res = opt.optimize(inputs=_fr_inputs(
        initial_state=_FrState(room_temperature=20.6, upper_floor_temperature=20.6, lower_floor_temperature=20.8,
                               slab_temperature=22.0, outdoor_temperature=-6.0, dhw_temperature=55.0),
        prices=_FR_DEAR, outdoor_temps=np.full(96, -6.0), start_time=_FR_T0, **(limits or {})))
    return opt.get_current_action(res, _FR_T0)["why_now"]["channels"][0].get("floor") or {}


def _fr_said(floor):
    return floor.get("limit_c"), floor.get("configured_c"), floor.get("raised_by")


_fr_margin, _fr_lift = np.full(96, 0.4), np.full(96, 0.6)
_fr_cases = {
    "the mold guard holds the target": (dict(min_temp_floors=_fr_mold), (21.0, 19.5, "mold_guard")),
    "null: the guard is off": ({}, (19.5, 19.5, "none")),
    "null: a guard under the setting": (dict(min_temp_floors=np.full(96, 18.0)), (19.5, 19.5, "none")),
    "the forecast margin": (dict(min_temp_margins=_fr_margin), (19.9, 19.5, "forecast_margin")),
    "the room lift": (dict(min_temp_margins=_fr_lift, room_lifts=_fr_lift), (20.1, 19.5, "room_lift")),
    "a margin under the guard: the guard sets the limit": (
        dict(min_temp_margins=_fr_margin, min_temp_floors=_fr_mold), (21.0, 19.5, "mold_guard")),
    "a guard under the margin: the margin sets the limit": (
        dict(min_temp_margins=_fr_margin, min_temp_floors=np.full(96, 19.7)), (19.9, 19.5, "forecast_margin")),
    "a margin and a larger lift: the lift": (
        dict(min_temp_margins=_fr_margin + _fr_lift, room_lifts=_fr_lift), (20.5, 19.5, "room_lift")),
}
_fr_got = {(name, hot): _fr_said(_fr_floor(limits, dhw_enabled=hot)) for name, (limits, _) in _fr_cases.items() for hot in (False, True)}
R.check("#5066: the limit a run is for carries the setting it was raised from and the one thing that set it, on both solve "
        "paths; where nothing raised it, it says so", float(np.min(_fr_mold)) == 21.0 and all(
            _fr_got[name, hot] == want for name, (_, want) in _fr_cases.items() for hot in (False, True)),
        str({k: (v, _fr_cases[k[0]][1]) for k, v in _fr_got.items() if v != _fr_cases[k[0]][1]}))

# A zone group answers for its own setting: the guard is cut at each group's own target. Here it raises one group only,
# which is the first row in one house and the second in the other. The record's own arithmetic is pinned in guard_pins.py.
_fr_groups = _fr_zg.legacy_zone_groups(_FrTP(two_zone_enabled=True))
_fr_rows = {}
for _fr_warm, _fr_cool in (("upper", "lower"), ("lower", "upper")):
    _fr_own = {_fr_warm: _FrZone(_fr_warm, min_c=19.0, day_c=21.0, night_c=21.0), _fr_cool: _FrZone(_fr_cool, min_c=15.0, day_c=16.0, night_c=16.0)}
    _fr_f = _fr_floor(dict(min_temp_floors=_fr_mold), {**_FR_HOME, "zones": (_fr_own["upper"], _fr_own["lower"])},
                      two_zone_enabled=True, zone_groups=_fr_groups)
    _fr_rows[_fr_warm] = (_fr_f.get("zone"), *_fr_said(_fr_f))
R.check("#5066: with zone groups the limit is the named group's own, raised from that group's own setting",
        _fr_rows == {z: (z, 21.0, 19.0, "mold_guard") for z in ("upper", "lower")}, str(_fr_rows))

R.section("#5184: what a krona is worth in each currency, and the what-if on the plan's own level")
from heatpump_optimizer import currency as _cl_cur, whatif as _cl_whatif  # noqa: E402
_cl_levels = {code: _cl_cur.price_level(code) for code in ("SEK", "eur", "NOK", "JPY", "TWD", "XXX", "", None)}
R.check("#5184: the krona's level is exactly 1, so is an unknown code's; a rate gives the others and a code without one its round number",
        _cl_levels["SEK"] == _cl_levels["XXX"] == _cl_levels[""] == _cl_levels[None] == 1.0
        and [round(_cl_levels[c], 3) for c in ("eur", "NOK", "JPY", "TWD")] == [0.088, 0.956, 15.328, 5.0], repr(_cl_levels))
_cl_both = {code: round(units / _cl_cur.price_level(code), 2) for code, units in _cl_cur._UNITS_PER_SEK.items()}
R.check("#5184: the two tables of what a currency is worth agree: a round bound is 0.9 to 2.5 times the level, in every code with both",
        len(_cl_both) == 20 and all(0.9 <= ratio <= 2.5 for ratio in _cl_both.values()), repr(_cl_both))
try:
    _cl_asked = _cl_whatif.scratch_copies(_FrCfg(money_level=15.3), _FrTP(), {"comfort_weight": 2.0})[0]
    _cl_asked = _cl_asked.comfort_weight, _cl_asked.money_level
except TypeError as _cl_err:
    _cl_asked = repr(_cl_err)
R.check("#5184: a what-if with a typed comfort weight is priced on the plan's level", _cl_asked == (2.0, 15.3), repr(_cl_asked))

R.section("#5184: comfort and an unpriced start cost the same in every currency")
# The same house and winter day with every money input times k, a power of two so that only the solver's own
# tolerance is left: with the level k the plan costs what the krona's does. Without it, k = 1/16 pays for warmth.
from heatpump_optimizer.currency import price_level as _cm_level  # noqa: E402
from heatpump_optimizer.optimizer import CLAMPED_DEFAULT_START_PRICE as _CM_START  # noqa: E402


def _cm_plan(k, level=1.0, **cfg):
    opt = _FrOpt(_FrTM(_FrTP(max_electrical_power=3.0)), _FrCfg(
        horizon_hours=24, time_step_minutes=30, cycling_cost=0.5 * k, peak_price_per_kw=2.0 * k, pv_export_price=0.1 * k,
        **({"money_level": level} if level != 1.0 else {}), **cfg))
    return opt.optimize(inputs=solve_inputs(
        initial_state=_FrState(room_temperature=20.5, slab_temperature=23.0, outdoor_temperature=-3.0),
        prices=np.where(np.arange(48) % 24 < 12, 0.6, 2.4) * k, outdoor_temps=np.full(48, -3.0), start_time=_FR_T0))


_cm_sek = _cm_plan(1.0)
_cm_cost = {(k, level): _cm_plan(k, level).predicted_cost / k / _cm_sek.predicted_cost
            for k in (1 / 16, 16.0) for level in (1.0, k)}
try:
    _cm_starts = [_FrCfg(clamp_planned_levels=on, cycling_cost=cost, money_level=_cm_level("EUR")).start_price
                  for on, cost in ((True, 0.0), (True, 0.3), (False, 0.0), (False, 0.3))]
except TypeError as _cm_err:
    _cm_starts = repr(_cm_err)
R.check("#5184: money inputs times 1/16 or 16 with that level give the krona's plan at the krona's cost; "
        "without the level the cheap unit buys warmth (the control)",
        all(abs(_cm_cost[k, k] - 1.0) < 0.02 for k in (1 / 16, 16.0)) and _cm_cost[1 / 16, 1.0] > 1.05, repr(_cm_cost))
R.check("#5184: only the default price of a start takes the level; a typed one is in the home's own money already",
        _cm_starts == [_CM_START * _cm_level("EUR"), 0.3, 0.0, 0.3], repr(_cm_starts))

# ---------------------------------------------------------------------------
# R13-CAPS-AND-FLOORS: another automation's power limit, what the main fuse holds, and the mold floor's slow mean
# ---------------------------------------------------------------------------
R.section("R13-CAPS-AND-FLOORS: power limit, main fuse and the mold floor's mean")
import gc as _cf_gc, weakref as _cf_weakref  # noqa: E402, E401
from zoneinfo import ZoneInfo as _cf_zone  # noqa: E402
from unittest import mock as _cf_mock  # noqa: E402
from heatpump_optimizer import ceilings as _cf_ceil, config_flow as _cf_flow, dhw_schedule as _cf_sched, early_cutoff as _cf_cut, issues as _cf_issues, manual_plan as _cf_manual, power_limit as _cf_pl  # noqa: E402
from heatpump_optimizer import solve_lead as _cf_lead, solve_record as _cf_sr, supply_hold as _cf_hold_mod, switch as _cf_sw_mod, sysid as _cf_sysid, thermal_model as _cf_tm  # noqa: E402
from plants import _r9f13_make as _cf_plant  # noqa: E402

_CF_ONOFF = {"compressor_modulation": "on_off", "heat_pump_min_power": 3.0, "heat_pump_max_power": 3.0, "power_limit_entity": "input_number.limit"}
_CF_MOD = {**_CF_ONOFF, "compressor_modulation": "modulating", "heat_pump_min_power": 1.0, "heat_pump_max_power": 5.0}
_CF_HOT = {"dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_windows": "06:00-09:00,17:00-22:00"}


def _cf_limit(coord, kw, unit="kW", entity="input_number.limit", **stamps):
    coord.hass.states.set(entity, FakeState("unavailable" if kw is None else str(kw), attributes={"unit_of_measurement": unit} if unit else {}, **stamps))


def _cf_house(name, cfg, limit=None, room=None, tank=None, hour=None):
    at = _R9F13_NOW if hour is None else _R9F13_NOW.replace(hour=hour, minute=0)
    _sa_dt.freeze(at)
    hass, entry, coord = _cf_plant(f"cf {name}", cfg)
    entry.async_create_background_task = lambda _h, job, name=None, **_k: job.close()
    if limit is not None:
        _cf_limit(coord, limit)
    if room is not None:
        state = coord._ctx._current_state
        coord._ctx = replace(coord._ctx, _current_state=replace(
            state, room_temperature=room, upper_floor_temperature=room, lower_floor_temperature=room,
            dhw_temperature=state.dhw_temperature if tank is None else tank))
    return at, coord


def _cf_record(coord, at):
    return coord._solve_record(_br_co.plan_step_start(at), coord._forecast_arrays(at))


def _cf_solve(coord, at, **limits):
    rec = _cf_record(coord, at)
    opt = _br_co.HeatPumpOptimizer(_br_co.ThermalModel(rec.params), rec.config)
    return opt.optimize(inputs=replace(rec.inputs, limits=replace(rec.inputs.limits, **limits))), rec, opt


def _cf_caps(rec):
    limits = rec.inputs.limits
    return None if limits.power_caps_extra is None else np.asarray(limits.power_caps_extra)


try:
    # The limit in the plan and in a what-if, and how long it binds.
    _cf_spans, _cf_same = {}, {}
    for _cf_i in (15, 30, 120):
        _cf_at, _cf_c = _cf_house(f"span {_cf_i}", {**_CF_MOD, "optimization_interval": _cf_i}, 2.0)
        _cf_rec = _cf_record(_cf_c, _cf_at)
        _cf_spans[_cf_i] = 15 * int(np.sum(_cf_caps(_cf_rec) == 2.0))
        _cf_early = (_cf_at - _br_co.plan_step_start(_cf_at)).total_seconds() / 60.0
        _cf_same[_cf_i] = _cf_caps(_cf_rec)[-1] == 5.0 and set(np.asarray(_cf_rec.inputs.limits.power_caps_reasons)[:4]) == {"idle_power_limit"} \
            and 0 <= _cf_spans[_cf_i] - _cf_early - max(3 * _cf_i, 90) < 15
    R.check("a limit of 2 kW binds from the asking for as long as the plan may stay in force, at every interval, and says why",
            all(_cf_same.values()), f"minutes held {_cf_spans}")
    _cf_whatif = _br_co._solve_inputs(_br_co._capture_whatif(_cf_c, _cf_rec.horizon, _cf_rec.params, _cf_at), _cf_rec.horizon, _cf_rec.config, _cf_rec.params,
                                      _cf_c._ctx._current_state, _br_co.plan_step_start(_cf_at), {}).limits
    R.check("the plan and the card's what-if hold the same ceilings", np.array_equal(_cf_whatif.power_caps_extra, _cf_caps(_cf_rec))
            and _cf_whatif.outside_kw == 2.0, f"{_cf_whatif.power_caps_extra[:8]}")
    _cf_at, _cf_none = _cf_house("no source", {k: v for k, v in _CF_MOD.items() if k != "power_limit_entity"})
    R.check("without a limit's entity no ceiling stands and nothing is published (null)",
            _cf_caps(_cf_record(_cf_none, _cf_at)) is None and "power_limit" not in _cf_none._build_data_dict())

    # What counts as a limit, and when it ends.
    def _cf_read(kw, entity="input_number.limit", unit="kW", held_min=1.0, reported_min=None):
        _at, coord = _cf_house("reads", {**_CF_MOD, "power_limit_entity": entity})
        stamp = lambda m: _sa_dt.utcnow() - timedelta(minutes=m)  # noqa: E731
        _cf_limit(coord, kw, unit, entity, last_updated=stamp(held_min), last_reported=stamp(held_min if reported_min is None else reported_min))
        told = coord._build_data_dict()["power_limit"]
        return told["limit_kw"], told["problem"]

    _cf_reads = {
        "0 is a limit": (_cf_read(0), (0.0, None)), "watts": (_cf_read(2000, unit="W"), (2.0, None)),
        "unavailable": (_cf_read(None), (None, "unavailable")), "no unit": (_cf_read(2, unit=None), (None, "unknown_unit")),
        "written 5 h ago": (_cf_read(2, held_min=300), (2.0, None)), "written 7 h ago": (_cf_read(2, held_min=420), (None, "stale")),
        "a helper renewed, last 5 h ago": (_cf_read(2, held_min=600, reported_min=300), (2.0, None)),
        "a polled sensor silent 20 min": (_cf_read(2, "sensor.limit_a", held_min=90, reported_min=20), (2.0, None)),
        "a polled sensor silent 40 min": (_cf_read(2, "sensor.limit_b", held_min=90, reported_min=40), (None, "stale")),
    }
    R.check("a limit ends with its source: unavailable, without a power unit, or too old for the way it is written; the sensor says which",
            all(got == want for got, want in _cf_reads.values()), repr({k: g for k, (g, w) in _cf_reads.items() if g != w}))

    # Under the lowest level: stopped, then the lowest level two hours before a floor; never for what may not be heated.
    _cf_rows = {}
    for _cf_hour, _cf_room, _cf_tank, _cf_off, _cf_want in (
            (17, 21.0, 30.0, {"dhw_blocked": True}, 0.0), (17, 21.0, 30.0, {}, 3.0), (23, 21.0, 50.0, {}, 0.0),
            (12, 15.0, 50.0, {"space_blocked": True}, 0.0), (12, 15.0, 50.0, {}, 3.0),
            (17, 15.0, 30.0, {"dhw_blocked": True, "space_blocked": True}, 0.0), (17, 15.0, 50.0, {"dhw_blocked": True}, 3.0),
            (17, 21.0, 30.0, {"space_blocked": True}, 3.0), (16, 21.0, 30.0, {"person": "dhw"}, 0.0), (12, 17.5, 55.0, {"person": "space"}, 0.0)):
        _cf_at, _cf_c = _cf_house(f"relief {_cf_hour} {_cf_room} {_cf_tank} {sorted(_cf_off)}", {**_CF_ONOFF, **_CF_HOT}, 0, _cf_room, _cf_tank, _cf_hour)
        if (_cf_who := _cf_off.get("person")) is not None:
            boost_mod.held_for(_cf_c).blocked[_cf_who] = _cf_at + timedelta(hours=2)
        _cf_plan = _cf_solve(_cf_c, _cf_at, **{k: v for k, v in _cf_off.items() if k != "person"})[0]
        _cf_rows[_cf_hour, _cf_room, _cf_tank, repr(_cf_off)] = (float(np.max(_cf_plan.ceilings_kw[:4])), _cf_want)
    R.check("a limit of 0 gives way at once for a cold room or a cold tank, and not for one the pump's mode or a person keeps from its heat",
            all(got == want for got, want in _cf_rows.values()), repr({k: v for k, v in _cf_rows.items() if v[0] != v[1]}))

    # What ``relieved`` makes of a stopped house's own course: 96 steps, the limit held for the first ``life``.
    def _cf_relieved(room=None, tank=None, zones=None, life=40, rooms_ask=True, tank_asks=True, blocked=(False, False), lowest=1.0, lifted=1.0, two=False):
        flat = np.full(97, 50.0)
        params = SimpleNamespace(
            nzone_active=zones is not None, two_floors=two, dhw_enabled=tank is not None, min_electrical_power=lowest,
            zone_groups=[SimpleNamespace(emitter_share=s) for s in (1.0, 0.0)], dhw_windows_active=False, dhw_schedule_enabled=False, dhw_weekly_windows=None,
            dhw_min_temp=45.0, dhw_idle_min_temp=20.0, dhw_store=SimpleNamespace(store_temp_for_tap=lambda c: c))
        rows = {"zone_air": [np.array(zones)] if zones is not None else None, "room": [flat if room is None else room], "upper": [flat], "lower": [flat if room is None else room]}
        model = SimpleNamespace(params=params, simulate_trajectory_batch=lambda *_a, **_k: rows,
                                simulate_trajectory_with_dhw=lambda *_a, **_k: SimpleNamespace(dhw=tank))
        floors = np.full((2, 96), 19.0) if zones is not None else np.full(96, 19.0)
        why = np.full(96, "idle_power_limit", dtype=object)
        limits = _dsp_om.SolveLimits(
            power_caps_extra=np.where(np.arange(96) < life, 0.0, 5.0), power_caps_reasons=why, space_blocked=blocked[0], dhw_blocked=blocked[1],
            relief=_cf_ceil.Relief(np.where(np.arange(96) < life, lifted, 5.0), np.full(96, "idle_fuse", dtype=object), rooms_ask, tank_asks))
        got = _cf_ceil.relieved(SimpleNamespace(model=model, config=SimpleNamespace(dt_hours=0.25)), limits, None, None, np.arange(96) * 0.25, floors, None, None)
        caps = np.asarray(got.power_caps_extra)
        assert (np.asarray(got.power_caps_reasons) == "idle_fuse").sum() in (0, 96 - int(np.argmax(np.asarray(got.power_caps_reasons) == "idle_fuse")))
        return got.gives_way_step, int((caps == 0.0).sum())

    _cf_cools = lambda at, to=18.9, warm=19.0: np.where(np.arange(97) <= at, warm, to)  # noqa: E731
    _cf_cases = {
        "at the floor is not under it": (_cf_relieved(_cf_cools(97)), (None, 40)), "the rooms, two hours ahead": (_cf_relieved(_cf_cools(20)), (12, 12)),
        "under it already": (_cf_relieved(_cf_cools(-1)), (0, 0)), "the lower floor": (_cf_relieved(_cf_cools(20), two=True), (12, 12)),
        "the tank": (_cf_relieved(tank=_cf_cools(30, 44.9, 45.0)), (22, 22)), "the earlier of the two": (_cf_relieved(_cf_cools(20), _cf_cools(30, 44.9, 45.0)), (12, 12)),
        "no hot water": (_cf_relieved(), (None, 40)), "the rooms may not ask": (_cf_relieved(_cf_cools(20), rooms_ask=False), (None, 40)),
        "the tank may not ask": (_cf_relieved(tank=_cf_cools(30, 44.9), tank_asks=False), (None, 40)),
        "a mode that heats no rooms": (_cf_relieved(_cf_cools(20), blocked=(True, False)), (None, 40)),
        "a mode that makes no hot water": (_cf_relieved(tank=_cf_cools(30, 44.9), blocked=(False, True)), (None, 40)),
        "an unheated zone": (_cf_relieved(zones=[_cf_cools(97), _cf_cools(5)]), (None, 40)), "a heated zone": (_cf_relieved(zones=[_cf_cools(20), _cf_cools(5)]), (12, 12)),
        "the limit is over by then": (_cf_relieved(_cf_cools(60)), (None, 40)), "a fuse that leaves less than the lowest level": (_cf_relieved(_cf_cools(20), lifted=0.1), (None, 12)),
        "and one that leaves just that": (_cf_relieved(_cf_cools(20), lifted=1.0 - 1e-9), (12, 12)),
    }
    R.check("a limit under the lowest level gives way two hours before the first heated room or the tank goes under its floor, and only where the pump may then run",
            all(got == want for got, want in _cf_cases.values()), repr({k: v for k, v in _cf_cases.items() if v[0] != v[1]}))

    _cf_at, _cf_c = _cf_house("full fuse", {**_CF_ONOFF, "fuse_guard_enabled": True, "main_fuse_amperes": 16, "house_power_entity": "sensor.house"}, 0, 15.0)
    _cf_c._measured_house_power = 10.9
    _cf_plan = _cf_solve(_cf_c, _cf_at)[0]
    R.check("the main fuse never gives way, and is the reason named", float(np.max(_cf_plan.power_schedule)) == 0.0
            and "idle_fuse" in set(_cf_plan.space_reasons), f"{max(_cf_plan.power_schedule)} {set(_cf_plan.space_reasons)}")

    _cf_at, _cf_c = _cf_house("own level", _CF_MOD, 2.5)
    _cf_plan, _cf_rec, _ = _cf_solve(_cf_c, _cf_at)
    R.check("a limit over the pump's own lowest level stays that limit, with nothing to give way and no step off",
            _cf_rec.inputs.limits.relief is None and _cf_plan.ceilings_kw[0] == 2.5 and _cf_plan.gives_way_at is None
            and _cf_ceil.lowest_kw(SimpleNamespace(min_electrical_power=0.0)) == _br_const.DEFAULT_HEAT_PUMP_MIN_POWER)

    # The tank's floor per step, read by the planner and by what a limit gives way for.
    def _cf_windows(pattern, active=False, schedule=True):
        return _cf_sched.effective_windows(SimpleNamespace(
            dhw_windows_active=active, dhw_windows=[(6.0, 8.0)], dhw_schedule_enabled=schedule, effective_dhw_draw_pattern=lambda: pattern))

    _cf_win = [_cf_windows(None, active=True), _cf_windows(None, schedule=False), _cf_windows([2.0 if h in (6, 7, 18) else 0.5 for h in range(24)]),
               _cf_windows([3.0 if h < 12 else 2.0 if h < 16 else 0.0 for h in range(24)]), _cf_windows([0.5] * 24)]
    R.check("the windows a tank is kept for: those set, else the busy hours of the learned day, else all of it",
            _cf_win == [([(6.0, 8.0)], False), ([_cf_sched.FULL_DAY], False), ([(6.0, 8.0), (18.0, 19.0)], True), ([(0.0, 12.0)], True), ([_cf_sched.FULL_DAY], True)], repr(_cf_win))
    _cf_week = SimpleNamespace(dhw_weekly_windows=None, dhw_holiday_windows=[(9.0, 10.0)], dhw_day_windows=None, dhw_min_temp=45.0, dhw_idle_min_temp=50.0,
                               dhw_store=SimpleNamespace(store_temp_for_tap=lambda c: c))
    _cf_days = [_cf_sched.windows_at_step(_cf_week, None, i, [(6.0, 8.0)], flags) for i, flags in ((0, np.array([True])), (1, np.array([True])), (0, np.array([False])), (0, None))]
    _cf_level = [_cf_sched.window_floors(replace_idle, [(6.0, 8.0)], np.array([5.75, 6.0, 7.75, 8.0]), None, 0.25, None)
                 for replace_idle in (_cf_week, SimpleNamespace(**{**vars(_cf_week), "dhw_idle_min_temp": 20.0}))]
    R.check("a step takes its own day's windows, and its floor is the tap minimum inside them and the idle one, never higher, outside",
            _cf_days == [[(9.0, 10.0)], [(6.0, 8.0)], [(6.0, 8.0)], [(6.0, 8.0)]] and _cf_level[0][2].tolist() == [45.0] * 4
            and _cf_level[1][2].tolist() == [20.0, 45.0, 45.0, 20.0] and _cf_level[1][0].tolist() == [False, True, True, False]
            and _cf_level[1][1].tolist() == [False, False, True, True], repr((_cf_days, _cf_level)))

    # The fold's own corners: a limit asked in the middle of a step, an ask's cap, no time running backwards.
    def _cf_fold(taken_min, overrides=None, outside=2.0):
        readings = SimpleNamespace(caps=None, cap_reasons=None, config_raw={}, quiet_states={}, optimizer_active=True, silent_ceiling_kw=None,
                                   plan_life_min=90.0, taken_at=_R9F13_NOW + timedelta(minutes=taken_min))
        got = _cf_ceil.fold(readings, SimpleNamespace(dt_hours=0.25), SimpleNamespace(max_electrical_power=5.0), _R9F13_NOW, 20, overrides or {}, outside)
        return None if got.caps is None else (int(np.sum(np.asarray(got.caps) == 2.0)), float(np.max(got.caps)), got.cap_reasons[0])

    _cf_folds = [_cf_fold(0), _cf_fold(10), _cf_fold(-10), _cf_fold(0, {"power_cap_kw": 1.0}), _cf_fold(0, {"power_cap_kw": 1.0}, None), _cf_fold(0, None, None)]
    R.check("the limit holds from the asking, a step begun counts whole, and an ask's own cap folds in beside it",
            _cf_folds == [(6, 5.0, "idle_power_limit"), (7, 5.0, "idle_power_limit"), (6, 5.0, "idle_power_limit"), (0, 1.0, "idle_fuse"), (0, 1.0, "idle_fuse"), None],
            repr(_cf_folds))
    _cf_rooms = [_cf_ceil.FuseRoom(left, 1.0).full for left in (None, 1.0, 1.0 - 5e-10, 1.0 - 1e-9, 0.99, 0.0)]
    R.check("the fuse is full under the lowest level, and not at it", _cf_rooms == [False] * 4 + [True] * 2, repr(_cf_rooms))

    # A plan landing in the middle of a step it lets the pump run keeps it on: the ceilings read are the plan's own.
    _cf_at, _cf_c = _cf_house("landing", _CF_ONOFF, 0, 15.0)
    _cf_plan, _cf_rec, _cf_opt = _cf_solve(_cf_c, _cf_at)
    _cf_held = replace(_cf_rec.inputs.limits, held_kw=np.array([[0.0], [3.0], [0.0]]) if _cf_lead._SPACE == 1 else np.array([[3.0], [0.0], [0.0]]))
    R.check("a plan that lands in the middle of a step it lets the pump run keeps the pump on",
            _cf_lead.landed(copy.deepcopy(_cf_plan), _cf_held, _cf_opt).power_schedule[0] == 3.0
            and float(_cf_rec.inputs.limits.power_caps_extra[0]) == 0.0, f"{_cf_plan.power_schedule[:3]}")

    _cf_capped = replace(copy.deepcopy(_cf_plan), ceilings_kw=np.full(96, 1.0), power_schedule=[3.0, 3.0] + _cf_plan.power_schedule[2:])
    R.check("and one whose ceiling there is lower is held to that ceiling",
            _cf_lead.landed(_cf_capped, _cf_held, _cf_opt).power_schedule[0] < 3.0 and _cf_lead.landed(replace(_cf_capped, ceilings_kw=None), _cf_held, _cf_opt).power_schedule[0] == 3.0)
    _cf_at, _cf_c = _cf_house("just at the level", _CF_MOD, 1.0 - 1e-9)
    R.check("a limit at the lowest level to the last bit is that level, not a stop", _cf_record(_cf_c, _cf_at).inputs.limits.relief is None)

    # What a month's cost leaves out.
    _cf_at, _cf_c = _cf_house("month", _CF_MOD, 1.5)
    _cf_r = _cf_record(_cf_c, _cf_at).readings
    _cf_limit(_cf_c, 5.0)
    _cf_wide = _cf_record(_cf_c, _cf_at).readings
    R.check("a limit that binds is something a month's cost leaves out; one at the pump's maximum is not",
            _cf_r.passing(5.0) and _cf_r.lasting().outside_kw is None and not _cf_wide.passing(5.0))

    # When a change asks for a new plan: cycles the coordinator runs by itself after one write.
    async def _cf_cycles(case, kw):
        _at, coord = _cf_house(f"cycles {case} {kw}", _CF_ONOFF)
        _cf_limit(coord, None)
        coord.hass.states.set("sensor.indoor", FakeState("19.6"))
        jobs, failing, wrote = [], [False], []
        coord.entry.async_create_background_task = lambda _h, job, name=None, **_k: jobs.append((name or "", job))

        async def solve(_hass, optimizer, inputs):
            if failing[0]:
                raise RuntimeError("no")
            if case == "during" and not wrote:
                wrote.append(1)
                _cf_limit(coord, kw)
                for ids, heard in coord.hass.state_listeners:
                    if "input_number.limit" in ids:
                        heard(None)
            return _br_co.optimize_in_process(optimizer, inputs)

        def asked():
            names = [name for name, _job in jobs]
            for _name, job in jobs:
                job.close()
            jobs.clear()
            return any("refresh" in name for name in names)

        with _cf_mock.patch.object(_br_co, "_await_optimize", solve):
            await coord._async_update_data()
            if case == "during":
                return asked(), len(wrote)
            asked()
            failing[0] = case == "fail"
            if case in ("comfort", "boost", "off"):
                coord._mode = case
            _cf_limit(coord, kw)
            _sa_dt.freeze(_at + timedelta(seconds=5))
            for ids, heard in coord.hass.state_listeners:
                if "input_number.limit" in ids:
                    heard(None)
            count = 0
            while asked() and count < 5:
                count += 1
                _sa_dt.freeze(_at + timedelta(seconds=5 + 5 * count))
                await coord._async_update_data()
        return count, coord._optimization_result.outside_kw

    _cf_loops = {(case, kw): _asyncio.run(_cf_cycles(case, kw)) for case, kw in (
        ("auto", 0), ("auto", 5), ("fail", 0), ("comfort", 0), ("boost", 0), ("off", 0))}
    R.check("one write of 0 kW asks for one cycle, one that breaks nothing for none; none in Comfort, Boost or Off, and one after which solves fail",
            _cf_loops == {("auto", 0): (1, 0.0), ("auto", 5): (0, None), ("fail", 0): (1, None),
                          ("comfort", 0): (0, None), ("boost", 0): (0, None), ("off", 0): (0, None)}, repr(_cf_loops))

    R.check("a limit written while a plan is solved is judged when that plan lands: it asks for one more, and one that breaks nothing does not",
            [_asyncio.run(_cf_cycles("during", kw)) for kw in (0, 5)] == [(True, 1), (False, 1)])

    def _cf_asks(source, interval=30, plan_kw=3.0, top=3.0, low=3.0, until=7200, every=10):
        """The seconds at which a source asks; each ask lands a plan at once, held to the limit of then."""
        config, limit, said, asks = SimpleNamespace(power_limit_entity="x", optimization_interval=interval), _cf_pl.PowerLimit(), [None], []
        reader = SimpleNamespace(read_state_power_kw=lambda *_a, **_k: said[0])
        params = SimpleNamespace(min_electrical_power=low, max_electrical_power=top)

        def landed(at):
            held = limit.held_kw(reader, config)
            kw = plan_kw if held is None else 0.0 if held < low else min(plan_kw, held)
            return SimpleNamespace(timestamps=[at + timedelta(minutes=15 * i) for i in range(20)], power_schedule=[kw] * 20, dhw_power_schedule=None, outside_kw=held)

        plan, again = None, until
        for t in range(0, until, every):
            _sa_dt.freeze(at := _R9F13_NOW + timedelta(seconds=t))
            moved, said[0] = said[0] != source(t), source(t)
            if plan is None:
                plan = landed(at)
            if moved or t >= again:
                if limit.asks(config, _cf_pl.Facts(reader, params, plan, False)):
                    asks.append(t)
                    plan = landed(at)
                again = until if limit._waiting_s is None else t + limit._waiting_s
        return asks

    _cf_ask = {"full and 0 in turn": len(_cf_asks(lambda t: 0 if t // 10 % 2 else 5)), "set to 0 and lifted": _cf_asks(lambda t: 0 if 2000 <= t < 5000 else None),
               "stands at 2": _cf_asks(lambda t: 2.0, low=1.0, top=5.0, plan_kw=2.0), "0 under 0.5": _cf_asks(lambda t: 0.5 if t < 900 else 0)}
    R.check("a source that swings every 10 s asks a few times an hour, one set to 0 and lifted once each; every limit under the lowest level is the same",
            _cf_ask["full and 0 in turn"] <= 10 and _cf_ask["set to 0 and lifted"] == [2000, 5000] and _cf_ask["stands at 2"] == [] and _cf_ask["0 under 0.5"] == [],
            repr(_cf_ask))
    _cf_dips = _cf_asks(lambda t: 0 if 600 <= t < 660 or 1200 <= t < 1260 else 5, interval=120, until=10000)
    R.check("at an interval of two hours a second one-minute dip holds the pump half an hour after the last lift, not two hours",
            _cf_dips[:3] == [600, 660, 1200] and len(_cf_dips) == 4 and _cf_dips[3] == 660 + 1800, repr(_cf_dips))

    # The rule itself, one judgement at a time: (minutes, what the source says) after each other against one plan.
    def _cf_judged(writes, kw=(5.0,) * 8, outside=None, from_min=0, low=1.0, interval=30):
        source, said = _cf_pl.PowerLimit(), [None]
        config, reader = SimpleNamespace(power_limit_entity="x", optimization_interval=interval), SimpleNamespace(read_state_power_kw=lambda *_a, **_k: said[0])
        plan = SimpleNamespace(timestamps=[_R9F13_NOW + timedelta(minutes=from_min + 15 * i) for i in range(len(kw))], power_schedule=list(kw),
                               dhw_power_schedule=None, outside_kw=outside)
        params, got = SimpleNamespace(min_electrical_power=low, max_electrical_power=5.0), []
        for minutes, said[0] in writes:
            _sa_dt.freeze(_R9F13_NOW + timedelta(minutes=minutes))
            held = source.held_kw(reader, config)
            got.append((held, source.asks(config, _cf_pl.Facts(reader, params, plan, False))))
        return got, len(source._lows)

    _cf_table = {
        "0.1 kW over waits": (_cf_judged([(0, 2.5)], (2.6,) * 8), ([(2.5, False)], 1)), "0.15 kW over asks": (_cf_judged([(0, 2.45)], (2.6,) * 8), ([(2.45, True)], 1)),
        "the step that starts now is the one in force": (_cf_judged([(0, 2.0)], (5.0, 0.0, 0.0), from_min=-15), ([(2.0, False)], 1)),
        "a step that starts when the next plan is due is that plan's": (_cf_judged([(0, 2.0)], (0.0, 0.0, 5.0)), ([(2.0, False)], 1)),
        "a step before it is not": (_cf_judged([(0, 2.0)], (0.0, 5.0)), ([(2.0, True)], 1)),
        "the lowest level itself is a level": (_cf_judged([(0, 1.0 - 1e-9)], (1.0,) * 8), ([(1.0 - 1e-9, False)], 1)),
        "asked against once, a tenth lower waits too, lower still asks": (_cf_judged([(0, 2.6), (1, 2.5), (2, 2.4)]), ([(2.6, True), (2.5, False), (2.4, True)], 1)),
        "and again after half an hour": (_cf_judged([(0, 2.0), (15, 2.0), (30, 2.0)]), ([(2.0, True), (2.0, False), (2.0, True)], 1)),
        "a low is remembered half an hour": (_cf_judged([(0, 1.0), (29, 5.0), (30, 5.0)], outside=1.0), ([(1.0, False), (1.0, True), (5.0, False)], 1)),
        "and no longer": (_cf_judged([(0, 1.0), (30, 5.0)], (4.0,) * 8), ([(1.0, True), (5.0, False)], 1)),
        "the same again keeps no more": (_cf_judged([(i / 10, 2.0) for i in range(5)], (2.0,) * 8), ([(2.0, False)] * 5, 1)),
        "a limit raised below the maximum waits": (_cf_judged([(0, 4.0)], (2.0,) * 8, outside=2.0), ([(4.0, False)], 1)),
        "a plan held at the maximum has nothing to lift": (_cf_judged([(0, 5.0)], (2.0,) * 8, outside=5.0), ([(5.0, False)], 1)),
        "one raised to the maximum is lifted": (_cf_judged([(0, 5.0)], (2.0,) * 8, outside=2.0), ([(5.0, True)], 0)),
    }
    R.check("a limit asks for a plan where a step before the next one is due breaks it by more than 0.1 kW, or where it is lifted; once per level and half hour",
            all(got == want for got, want in _cf_table.values()), repr({k: v for k, v in _cf_table.items() if v[0] != v[1]}))

    # The listener: one timer for a lift that may not ask yet, dropped with the entry; none without a source.
    def _cf_followed(entity, on_unload=True):
        heard, timers, dropped, unload, asked, said = [], [], [], [], [], [0.0]
        reader = SimpleNamespace(read_state_power_kw=lambda *_a, **_k: said[0])
        plan = SimpleNamespace(timestamps=[_R9F13_NOW + timedelta(minutes=15 * i) for i in range(9)], power_schedule=[0.0] * 9, dhw_power_schedule=None, outside_kw=0.0)
        entry = SimpleNamespace(**({"async_on_unload": unload.append} if on_unload else {}))
        facts = lambda: _cf_pl.Facts(reader, SimpleNamespace(min_electrical_power=1.0, max_electrical_power=5.0), plan, False)  # noqa: E731
        source = _cf_pl.PowerLimit()

        with _cf_mock.patch.object(_cf_pl, "async_track_state_change_event", lambda _h, ids, cb: heard.append((ids, cb)) or (lambda: dropped.append("source"))), \
                _cf_mock.patch.object(_cf_pl, "async_call_later", lambda _h, s, cb: timers.append((s, cb)) or (lambda: dropped.append("timer"))):
            source.follow(None, entry, SimpleNamespace(power_limit_entity=entity, optimization_interval=120), facts, lambda: asked.append(1))
            if not heard:
                source.landed()
                return len(unload), len(asked)
            for minutes, kw in ((0, 5.0), (5, 0.0), (6, 5.0), (7, 5.0)):
                _sa_dt.freeze(_R9F13_NOW + timedelta(minutes=minutes))
                said[0] = kw
                heard[0][1](None)
            waits = [round(s) for s, _cb in timers]
            _sa_dt.freeze(at := _R9F13_NOW + timedelta(minutes=30))
            timers[-1][1](at)
            before = list(dropped), len(asked)
            source.landed()
            plan.outside_kw, plan.power_schedule, said[0] = None, [5.0] * 9, 0.0
            source.landed()
            plan.outside_kw, said[0] = 0.0, 5.0
            heard[0][1](None)
            for drop in unload:
                drop()
        return heard[0][0], waits, *before, len(asked), sorted(set(dropped))

    _cf_heard = [_cf_followed("number.x"), _cf_followed(None), _cf_followed("number.x", on_unload=False)]
    R.check("a second lift within half an hour waits on one timer and then asks; without a source, or an entry to unload with, nothing is heard",
            _cf_heard == [(["number.x"], [1440, 1380], ["timer"], 2, 3, ["source", "timer"]), (0, 0), (0, 0)], repr(_cf_heard))

    def _cf_unloaded():  # a coordinator followed, then only its listener kept, then that dropped as an unload does
        class Coord:
            def ask(self):
                return None
        coord, heard = Coord(), []
        with _cf_mock.patch.object(_cf_pl, "async_track_state_change_event", lambda _h, _ids, cb: heard.append(cb) or heard.clear):
            _cf_pl.source_for(coord).follow(None, SimpleNamespace(async_on_unload=lambda _cb: None), SimpleNamespace(power_limit_entity="number.x", optimization_interval=30),
                                            lambda: _cf_pl.Facts(coord, None, None, False), coord.ask)
        seen = _cf_weakref.ref(coord)
        del coord
        _cf_gc.collect()
        held = seen() is not None
        heard.clear()
        _cf_gc.collect()
        return held, seen() is not None
    R.check("a coordinator whose entry unloaded is let go: its listener alone held it", _cf_unloaded() == (True, False))

    _cf_steps = SimpleNamespace(timestamps=[_R9F13_NOW + timedelta(minutes=m) for m in (-5, 10, 25)], prices=[1.0, 2.0, 4.0], power_schedule=[3.0, 3.1, 0.0],
                                dhw_power_schedule=None, gives_way_at=None)
    _cf_lap = [round(h * 60.0, 6) for h in _cf_pl._overlaps_h(_cf_steps, _R9F13_NOW, _R9F13_NOW + timedelta(minutes=20))]
    _cf_fold = [datetime(2026, 10, 25, 2, m, tzinfo=_cf_zone("Europe/Stockholm"), fold=f) for m, f in ((30, 0), (45, 0), (0, 1), (15, 1))]
    _cf_dst = _cf_pl._overlaps_h(SimpleNamespace(timestamps=_cf_fold[:3]), _cf_fold[0], _cf_fold[3]), _cf_pl._overlaps_h(SimpleNamespace(timestamps=_cf_fold[:3]), _cf_fold[2], _cf_fold[3]), \
        boost_mod.drawn({"power": 1.0, "dhw_power": 1.0, "boost_space": True, "boost_dhw": True}, boost_mod.BoostState(until={"space": _cf_fold[0], "dhw": _cf_fold[3]}))[1]
    R.check("in the hour the clocks repeat, the steps of a limit and the later of two boosts are told apart by the instant",
            _cf_dst[0] == [0.25, 0.25, 0.25] and _cf_dst[1] == [0.0, 0.0, 0.25] and _cf_dst[2] is _cf_fold[3], repr(_cf_dst))
    _cf_overs = [_cf_pl._boost_over(boost, 0.0 if boost[0] < 1 else 2.0, _cf_steps, 1.0, _R9F13_NOW) for boost in ((0.1, None), (1.0, None), (3.0, None))]
    _cf_told = [_cf_pl.published(SimpleNamespace(power_limit_entity="x"), None, SimpleNamespace(held_kw=lambda *_a, kw=kw: kw),
                                 SimpleNamespace(min_electrical_power=3.0), _cf_steps, 90.0, (0.0, None), 1.0)["power_limit"]
                for kw in (_sa_dt.freeze(_R9F13_NOW), 3.0, 3.0 - 1e-9, 2.9) if kw is not None]
    R.check("what is told: the part of a step still ahead, an hour of a boost without an end, no boost under the limit, no pump stopped at its lowest level",
            _cf_lap == [10.0, 10.0, 0.0] and _cf_overs[:2] == [None, None] and _cf_overs[2]["until"] is None and _cf_overs[2]["energy_kwh"] == 1.0
            and abs(_cf_overs[2]["cost"] - (10 * 1.0 + 15 * 2.0 + 15 * 4.0 + 20 * 1.0) / 60.0) < 0.01
            and [t["stops_pump"] for t in _cf_told] == [False, False, True] and [t["over_hours"] for t in _cf_told] == [0.0, 0.25, 0.25], repr((_cf_lap, _cf_overs, _cf_told)))

    # The main fuse over a boost, the Comfort mode and an experiment: the supply switch's own calls.
    _CF_FUSE = {**{k: v for k, v in _CF_ONOFF.items() if k != "power_limit_entity"}, "heat_pump_switch_entity": "switch.hp", "dhw_enabled": True,
                "dhw_tank_volume": 200.0, "fuse_guard_enabled": True, "main_fuse_amperes": 16, "house_power_entity": "sensor.house"}

    async def _cf_switched(case, house_w, outdoor="5.0", cfg=_CF_FUSE, limit=None, indoor="19.0"):
        _at, coord = _cf_house(f"fuse {case} {house_w} {outdoor} {limit}", cfg, limit)
        for row in coord._weather_forecast:
            row["temperature"] = float(outdoor)
        for entity, value in (("sensor.outdoor", outdoor), ("sensor.indoor", indoor), ("switch.hp", "off")):
            coord.hass.states.set(entity, FakeState(value))
        coord.hass.states.set("sensor.house", FakeState(house_w, attributes={"unit_of_measurement": "W"}))

        async def solve(_hass, optimizer, inputs):
            return _br_co.optimize_in_process(optimizer, inputs)

        with _cf_mock.patch.object(_br_co, "_await_optimize", solve):
            await coord._async_update_data()
            coord.hass.services.calls.clear()
            if (channel := {"boost rooms": "space", "boost tank": "dhw"}.get(case)) is not None:
                boost_mod.held_for(coord).until[channel] = _at + timedelta(hours=2)
            elif case in ("boost", "comfort"):
                coord._mode = case
            elif case == "experiment":
                async def here(_hass, func, *args):
                    return func(*args)
                coord._sysid.phase = "step"
                coord._learning_frozen = lambda *_a, **_k: None
                if house_w in ("edge", "past"):
                    boost_mod.held_for(coord).fuse = _cf_ceil.FuseRoom(2.9 if house_w == "edge" else 2.85, 3.0)
                with _cf_mock.patch.object(_br_co, "_await_off_loop", here), _cf_mock.patch.object(type(coord._sysid), "step", lambda *_a, **_k: 3.0), _cf_mock.patch.object(type(coord._sysid), "active", True):
                    await coord._run_system_identification(np.ones(96))
                return coord._current_action.get("mode") == "system_identification", coord._sysid.result.reason
            _sa_dt.freeze(_at + timedelta(minutes=1))
            await coord._async_update_data()
        calls = [call[1] for call in coord.hass.services.calls if call[0] == "switch"]
        action = coord._current_action
        return calls[-1:] or [None], action.get("space_reason") if case != "boost tank" else action.get("dhw_reason")

    _cf_sw = {(case, house): _asyncio.run(_cf_switched(case, house)) for case in ("boost rooms", "boost tank", "boost", "comfort") for house in ("10900", "2000")}
    R.check("with the main fuse full an on/off pump stays off under a boost of the rooms, of the tank, the Boost mode and Comfort, and the action says the fuse",
            all(_cf_sw[case, "10900"] == (["turn_off"], "idle_fuse") for case in ("boost rooms", "boost tank", "boost", "comfort")), repr(_cf_sw))
    R.check("with room under the fuse each of them runs (control)",
            all(_cf_sw[case, "2000"][0] == ["turn_on"] for case in ("boost rooms", "boost tank", "boost", "comfort")), repr(_cf_sw))
    _cf_ex = {house: _asyncio.run(_cf_switched("experiment", house)) for house in ("10900", "2000", "edge", "past")}
    R.check("a measuring experiment stands down where the fuse leaves less than its level, and runs with room",
            _cf_ex["10900"][0] is False and "fuse" in str(_cf_ex["10900"][1]) and _cf_ex["2000"][0] is True and _cf_ex["edge"][0] is True and _cf_ex["past"][0] is False, repr(_cf_ex))
    _cf_signal = SimpleNamespace(space_blocked=False)
    R.check("an experiment stands down under another automation's limit",
            "limits" in str(_cf_sysid.hold_reason(_cf_signal, None, {"indoor_temp_entity": "sensor.a"}, _R9F13_NOW, 2.0))
            and "limits" not in str(_cf_sysid.hold_reason(_cf_signal, None, {"indoor_temp_entity": "sensor.a"}, _R9F13_NOW, None)))
    _cf_frost = [_asyncio.run(_cf_switched("plan", "2000", out, {**_CF_ONOFF, "heat_pump_switch_entity": "switch.hp"}, 0, "22.0")) for out in ("-15.0", "5.0")]
    R.check("the frost hold stands above a limit of 0", _cf_frost[0][0] == ["turn_on"] and _cf_frost[1][0] != ["turn_on"], repr(_cf_frost))

    _cf_now = _R9F13_NOW
    _cf_wait = boost_mod.BoostState(until={"space": _cf_now + timedelta(hours=1), "dhw": _cf_now + timedelta(hours=1)}, fuse=_cf_ceil.FuseRoom(0.2, 1.0))
    _cf_runs = boost_mod.BoostState(until=dict(_cf_wait.until), fuse=_cf_ceil.FuseRoom(None, 1.0))

    def _cf_overlay(held, **action):
        boost_mod.overlay(action, held, max_power=5.0, max_temp=23.0, ecl_max=4.0)
        return action

    R.check("a boost that waits is set and does not run; without a guard it runs",
            (_cf_wait.active("dhw", _cf_now), _cf_wait.running("dhw", _cf_now), _cf_runs.running("dhw", _cf_now), _cf_runs.running("dhw", _cf_now + timedelta(hours=2)))
            == (True, False, True, False))
    _cf_pass = SimpleNamespace(
        cycle_duty=None, mode="auto", plan_stale=False, action={}, plan=SimpleNamespace(
            timestamps=[_cf_now + timedelta(minutes=15 * i) for i in range(4)], power_schedule=[0.0] * 4, dhw_power_schedule=None))
    R.check("the supply switch is on for a boost that runs, and the plan's for one that waits",
            [_sa_pa.step_supply(_cf_pass, held, _cf_now) for held in (_cf_runs, _cf_wait)] == [True, False])
    _cf_step = SimpleNamespace(**{**vars(_cf_pass), "action": {"heat_pump_on": True}, "disinfecting": True, "config": {}, "hass": FakeHass({}), "state": None})
    _cf_step.plan = SimpleNamespace(timestamps=_cf_pass.plan.timestamps, power_schedule=[3.0] * 4, dhw_power_schedule=None, duty_floor_kw=None)
    with _cf_mock.patch.object(_cf_cut, "cooling_mode", lambda _inp: None), _cf_mock.patch.object(_cf_cut, "step_duty", lambda *_a: "space"):
        _cf_exempt = [_cf_cut._exempt(_cf_step, held, _cf_now) for held in (_cf_runs, _cf_wait)]
    R.check("the early cut-off leaves a boost that runs alone, not one that waits", _cf_exempt == ["boost", "disinfecting"], repr(_cf_exempt))
    _cf_coord = type("C", (), {})()
    _cf_silent = SimpleNamespace(mode="auto", config={"quiet_silent_windows": "00:00-24:00", "heat_pump_capacity_limited_entity": "switch.silent"})
    _cf_quiets = []
    for _cf_held in (_cf_runs, _cf_wait):
        with _cf_mock.patch.object(_sa_pa.boost, "held_for", lambda _c, held=_cf_held: held):
            _cf_quiets.append((_sa_pa._silent_target(_cf_coord, _cf_silent, _cf_now), _sa_pa._boost_live(_cf_coord, _cf_silent, _cf_now)))
    R.check("the silent switch is let go and the boost's ceiling written for a boost that runs, not for one that waits",
            _cf_quiets == [(False, True), (True, False)] and _sa_pa._boost_live(None, _cf_silent, _cf_now) is False, repr(_cf_quiets))
    _cf_idle = _cf_overlay(_cf_wait, power=0.0, dhw_power=0.0, space_reason="idle", dhw_reason="idle")
    _cf_busy = _cf_overlay(_cf_wait, power=1.0, dhw_power=1.0, space_reason="cheap_price", dhw_reason="dhw_ready")
    _cf_cycle = _cf_overlay(_cf_wait, power=0.0, dhw_power=0.0, dhw_reason="legionella")
    _cf_one = _cf_overlay(boost_mod.BoostState(until={"dhw": _cf_now}, fuse=_cf_wait.fuse), power=0.0, space_reason="idle")
    _cf_full = _cf_overlay(_cf_runs, power=0.0, dhw_power=0.0)
    R.check("a boost that waits names the fuse on a channel that stands idle and leaves one that runs, a hygiene cycle and a channel not boosted alone",
            (_cf_idle["space_reason"], _cf_idle["dhw_reason"]) == ("idle_fuse", "idle_fuse") and (_cf_busy["space_reason"], _cf_busy["dhw_reason"]) == ("cheap_price", "dhw_ready")
            and _cf_cycle["dhw_reason"] == "legionella" and (_cf_one["space_reason"], _cf_one["dhw_reason"]) == ("idle", "idle_fuse")
            and _cf_full["power"] == 5.0 and _cf_full["power_normalized"] == 1.0 and _cf_full["dhw_power"] == 4.0, repr((_cf_idle, _cf_busy, _cf_cycle, _cf_one, _cf_full)))
    _cf_later = {"space": _cf_now + timedelta(hours=1), "dhw": _cf_now + timedelta(hours=3)}
    _cf_drawn = [boost_mod.drawn(a, boost_mod.BoostState(until=u)) for a, u in (
        (None, {}), ({"mode": "boost", "power": 5.0}, {}), ({"mode": "boost", "power": 5.0, "boost_space": True, "dhw_power": 4.0, "boost_dhw": True}, _cf_later),
        ({"power": 3.0, "dhw_power": 4.0, "boost_dhw": True}, _cf_later), ({"power": 3.0}, _cf_later), ({"power": 3.0, "boost_space": True}, {}))]
    R.check("what a boost draws: the larger of the two channels to the later end, the Boost mode without one, and nothing for a plan's own draw",
            _cf_drawn == [(0.0, None), (5.0, None), (5.0, _cf_later["dhw"]), (4.0, _cf_later["dhw"]), (0.0, None), (0.0, None)], repr(_cf_drawn))

    # A boost held to what a modulating pump has room for, on the action and on the mapped level.
    _cf_held = boost_mod.BoostState(until={"space": _R9F13_NOW + timedelta(hours=1)}, fuse=_cf_ceil.FuseRoom(2.0, 1.0))
    _cf_act = {"power": 0.0, "mode": "idle"}
    boost_mod.overlay(_cf_act, _cf_held, max_power=5.0, max_temp=23.0, ecl_max=4.0)
    _cf_inp = SimpleNamespace(action={}, plan=None, params=SimpleNamespace(min_electrical_power=1.0, max_electrical_power=5.0), fuse_kw=2.0, config={})
    R.check("a boost draws what the fuse leaves, in the action and in the flow set-point's level",
            _cf_act["power"] == 2.0 and _cf_act["power_normalized"] == 0.4 and _sa_pa._level_kw(_cf_inp, _R9F13_NOW, True) == 2.0
            and [boost_mod.within_fuse({"power_normalized": 0.7, "dhw_power": 4.0, "heat_pump_on": on}, _cf_ceil.FuseRoom(left, 1.0), 5.0, 0.0) for on, left in (
                (True, 2.0), (False, 0.0), (True, None))] == [{"power_normalized": p, "dhw_power": d, "heat_pump_on": on} for p, d, on in ((0.4, 2.0, True), (0.7, 4.0, False), (0.7, 4.0, True))],
            repr(_cf_act))

    # A person's boost passes the limit, says so, and what it costs.
    _cf_at, _cf_c = _cf_house("told", {**_CF_ONOFF, **_CF_HOT}, 0.5, 21.0, 50.0)
    _cf_plan = _cf_solve(_cf_c, _cf_at)[0]
    _cf_c._pipeline.hub.commit(_cf_plan, _cf_record(_cf_c, _cf_at).band, _cf_at)
    _cf_until = _cf_at + timedelta(hours=2)
    boost_mod.held_for(_cf_c).until["space"] = _cf_until
    boost_mod.adopt_plan(_cf_c, {"power": 0.0, "mode": "idle"})
    _cf_c._overlay_boost()
    _cf_data = _cf_c._build_data_dict()
    _cf_over = _cf_data["power_limit"]["boost"]
    _cf_cost = sum(2.5 * p * max(0.0, (min(_cf_until, t + timedelta(minutes=15)) - max(_cf_at, t)).total_seconds()) / 3600.0
                   for t, p in zip(_cf_plan.timestamps, _cf_plan.prices))
    _cf_switch = lambda full: (setattr(boost_mod.held_for(_cf_c), "fuse", _cf_ceil.FuseRoom(0.0 if full else None, 3.0)),  # noqa: E731
                               _cf_sw_mod.BoostSpaceSwitch.extra_state_attributes.fget(SimpleNamespace(coordinator=_cf_c, _block=False, _channel="space")))[1]
    _cf_attrs = [_cf_switch(True), _cf_switch(False)]
    boost_mod.held_for(_cf_c).until.pop("space")
    _cf_attrs += [_cf_switch(True)]
    _cf_switch(False)
    boost_mod.held_for(_cf_c).until["space"] = _cf_until
    R.check("the boost switch says it waits for the fuse, and only while it does",
            [None if a is None else a.get("waits_for_fuse", False) for a in _cf_attrs] == [True, False, None] and "finishes_at" in _cf_attrs[1], repr(_cf_attrs))
    _cf_hold = [_cf_hold_mod.supply_source(_cf_pass, held, _cf_now) for held in (_cf_runs, _cf_wait)]
    R.check("the switch's command is the boost's while it runs, and the plan's while it waits", _cf_hold == ["boost", "plan"], repr(_cf_hold))
    R.check("a boost over the limit is published with its energy and its cost at the prices of its steps",
            boost_mod.space_boost_active(_cf_c, _cf_at) is True and _cf_over is not None and _cf_over["power_kw"] == 3.0 and _cf_over["energy_kwh"] == 5.0 and abs(_cf_over["cost"] - _cf_cost) < 0.01, f"{_cf_over} {_cf_cost}")
    with _cf_mock.patch.object(_cf_issues, "create_issue") as _cf_raised, _cf_mock.patch.object(_cf_issues, "clear_issue") as _cf_cleared:
        for _ in range(2):
            _cf_issues.note_power_limit(_cf_c.hass, _cf_c.entry, _cf_data)
        _cf_keys = [(call.args[2], call.kwargs["translation_key"]) for call in _cf_raised.call_args_list]
        _cf_text = [call.kwargs["translation_placeholders"] for call in _cf_raised.call_args_list]
        _cf_issues.note_power_limit(_cf_c.hass, _cf_c.entry, None)
        _cf_gone = {call.args[1] for call in _cf_cleared.call_args_list}
    _cf_eid = _cf_c.entry.entry_id
    R.check("two plans under one limit make one notice, a boost over it one more, and both clear with the entry",
            _cf_keys == [(f"power_limit_under_lowest_{_cf_eid}", "power_limit_under_lowest"), (f"boost_over_power_limit_{_cf_eid}", "boost_over_power_limit")] * 2
            and _cf_gone == {k for k, _ in _cf_keys}, repr((_cf_keys, _cf_gone)))
    _cf_catalog = json.loads((_ds_pkg / "strings.json").read_text())["issues"]
    _cf_shown = {k: _cf_catalog[k]["description"].format(**text) for (_, k), text in zip(_cf_keys, _cf_text)}
    R.check("and each text takes the figures it is given", "0.5 kW" in _cf_shown["power_limit_under_lowest"] and "5.0 kWh" in _cf_shown["boost_over_power_limit"]
            and _sa_dt.as_local(_cf_until).strftime("%H:%M") in _cf_shown["boost_over_power_limit"], repr(_cf_shown))
    _cf_c._mode = "comfort"
    _cf_quiet = _cf_c._build_data_dict()["power_limit"]
    R.check("no plan speaks in Comfort, so nothing says the limit stops the pump", _cf_quiet["stops_pump"] is False and _cf_data["power_limit"]["stops_pump"] is True)

    R.check("Comfort and Boost that wait for the fuse serve no duty, one that runs serves its own",
            [_cf_manual.fixed_duty(m, {"space_reason": r}) for m in ("comfort", "boost") for r in ("idle_fuse", "boost")] == ["idle", None, "idle", "both"])
    _cf_row = next(row for row in _cf_flow._OPTION_FIELDS if row.key == "power_limit_entity")
    R.check("the options page offers what an automation can write a limit to", _cf_row.widget.config["filter"][0]["domain"] == ["sensor", "number", "input_number"],
            repr(_cf_row.widget.config))

    # The options page.
    _cf_hass = FakeHass({"input_number.bare": FakeState("2"), "sensor.w": FakeState("2000", attributes={"unit_of_measurement": "W"})})
    _cf_page = lambda entity: _asyncio.run(_cf_flow.HeatPumpOptimizerOptionsFlow._silent_window_errors(  # noqa: E731
        SimpleNamespace(hass=_cf_hass), {"power_limit_entity": entity, "silent_mode_windows": ""}, {}))
    R.check("the options page refuses a limit without a power unit, and takes one with it or one not loaded yet",
            _cf_page("input_number.bare") == {"power_limit_entity": "power_limit_no_unit"} and _cf_page("sensor.w") == {} == _cf_page("sensor.later") == _cf_page(None),
            repr([_cf_page(e) for e in ("input_number.bare", "sensor.w", "sensor.later", None)]))

    # The mold floor's slow mean.
    def _cf_mean(series, hours=0.25):
        mean, t = moisture.MoistureMean(), 0.0
        for air in series:
            mean.take_in(air, t)
            t += 3600.0 * hours
        return mean

    _cf_out = np.array([0.0])
    _cf_floor = lambda e: float(_cf_sr.mold_floors_for(_cf_out, e, 0.75)[0])  # noqa: E731
    _cf_steady = _cf_mean([(50.0, 21.0)] * 400)
    R.check("a steady humidity gives the floor of its reading to the last bit",
            _cf_steady.e_hpa == vapor_pressure(21.0, 50.0), f"{_cf_steady.e_hpa!r} {vapor_pressure(21.0, 50.0)!r}")
    _cf_dry, _cf_wet = _cf_floor(vapor_pressure(21.0, 50.0)), _cf_floor(vapor_pressure(21.0, 65.0))
    _cf_shower = _cf_floor(_cf_mean([(50.0, 21.0)] * 200 + [(80.0, 21.0)] * 4).e_hpa)
    _cf_damp = _cf_floor(_cf_mean([(50.0, 21.0)] * 200 + [(65.0, 21.0)] * 288).e_hpa)
    R.check("an hour of shower lifts the floor by less than 0.6 K, three damp days by over nine tenths of the step",
            0.0 < _cf_shower - _cf_dry < 0.6 and _cf_damp - _cf_dry > 0.9 * (_cf_wet - _cf_dry), f"{_cf_shower - _cf_dry:.2f} {(_cf_damp - _cf_dry) / (_cf_wet - _cf_dry):.2f}")
    _cf_young = moisture.MoistureMean()
    for _cf_t, _cf_rh in ((0.0, 50.0), (0.0, 80.0), (3600.0, 50.0), (7200.0, 50.0), (10800.0, 80.0)):
        _cf_young.take_in((_cf_rh, 21.0), _cf_t)
    R.check("the first day is a plain mean of what was read, and two readings at one instant are one",
            abs(_cf_young.e_hpa - vapor_pressure(21.0, 60.0)) < 1e-9 and _cf_young.kept()[1:] == [10800.0, 3.0], repr(_cf_young.kept()))
    _cf_kept = []
    for _cf_raw in ([10.0, 5.0, 50.0], [10.0, 5.0, -3.0], [10.0, 5.0], [10.0, 5.0, "x"], "x"):
        (_cf_one := moisture.MoistureMean()).restore(_cf_raw, 9.0)
        _cf_kept.append(_cf_one.kept())
    R.check("a stored mean covers no more than a day and no less than nothing, and one that is not whole is none",
            _cf_kept == [[10.0, 5.0, 24.0], [10.0, 5.0, 0.0], None, None, None], repr(_cf_kept))

    def _cf_air(rh, room, entity="sensor.rh"):
        reader = SimpleNamespace(read=lambda key, entity_id: SimpleNamespace(ok_value=rh))
        return moisture.live_air(reader, SimpleNamespace(indoor_humidity_entity=entity, indoor_humidity_temp_entity=None), room)

    _cf_airs = [_cf_air(*row) for row in ((0.0, 21.0), (100.0, 21.0), (100.1, 21.0), (None, 21.0), (50.0, None), (50.0, float("nan")), (50.0, 21, None))]
    R.check("0 % is no reading and 100 % is one; no temperature, or no sensor, is none either", _cf_airs == [None, (100.0, 21.0)] + [None] * 5, repr(_cf_airs))
    R.check("the vapour pressure stays within dry and saturated air",
            vapor_pressure(20.0, -5.0) == 0.0 and vapor_pressure(20.0, 120.0) == vapor_pressure(20.0, 100.0) > 2 * vapor_pressure(20.0, 49.0))
    _cf_back, _cf_ahead, _cf_old = (moisture.MoistureMean() for _ in range(3))
    _cf_back.restore(json.loads(json.dumps(_cf_steady.kept())), 1e9)
    _cf_ahead.restore([10.0, 5e9, 24.0], 1e9)
    _cf_ahead.take_in((65.0, 21.0), 1e9 + 3600.0)
    _cf_old.restore(None, 1e9)
    R.check("the mean survives its store, one stamped ahead of the clock goes on at once, and a store without it starts anew",
            _cf_back.kept() == _cf_steady.kept() and _cf_ahead.e_hpa > 10.0 and _cf_old.e_hpa is None, repr((_cf_back.kept(), _cf_ahead.e_hpa)))
    _CF_MOLD = {"mold_guard_enabled": True, "indoor_humidity_entity": "sensor.rh"}

    def _cf_mold(temp, **cfg):
        _at, coord = _cf_house(f"mold {temp}", {**_CF_MOLD, **cfg})
        coord.hass.states.set("sensor.rh", FakeState("60"))
        if temp is not None:
            coord.hass.states.set("sensor.beside", FakeState(temp, attributes={"unit_of_measurement": "°C"}))
        return coord._mold_floor_series(_cf_out, np.inf)

    _cf_beside = {"indoor_humidity_temp_entity": "sensor.beside"}
    _cf_floors = [_cf_mold(None), _cf_mold("18.0", **_cf_beside), _cf_mold("unavailable", **_cf_beside)]
    R.check("the humidity is paired with the temperature beside it; a dead thermometer there gives no floor",
            _cf_floors[2] is None and float(_cf_floors[0][0]) == _cf_floor(vapor_pressure(21.0, 60.0)) and float(_cf_floors[1][0]) == _cf_floor(vapor_pressure(18.0, 60.0)),
            repr(_cf_floors))
    _cf_bad = {}
    _cf_figures = [round(_cf_tm.mold_safe_room_floor(vapor_pressure(21.0, 50.0), 0.0, frsi), 1) for frsi in (0.75, 0.65)]
    for _cf_path in (_ds_pkg / "strings.json", *sorted((_ds_pkg / "translations").glob("*.json"))):
        _cf_mark = "." if _cf_path.stem in ("strings", "en") else ","
        _cf_help = json.loads(_cf_path.read_text())["options"]["step"]["comfort"]["sections"]["mold"]["data_description"]["thermal_bridge_frsi"]
        if missing := [f for f in _cf_figures if f"{f:.1f}".replace(".", _cf_mark) not in _cf_help]:
            _cf_bad[_cf_path.name] = missing
    R.check("the temperature factor's help text names the floors its own function gives, in every language", not _cf_bad and _cf_figures == [18.1, 20.9], repr((_cf_figures, _cf_bad)))
finally:
    _sa_dt.freeze(None)

sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
