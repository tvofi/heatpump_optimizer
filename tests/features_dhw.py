"""Feature checks of the dhw seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_dhw.py

This is the `dhw` seam's script. The frozen feature script takes no new span
and no new line (dev/audit/harnesses/features_freeze.py). The legionella
cycle's R11 checks run here instead, in their own process, over fixtures built
below: a switch that reverts or refuses, a coordinator on a fake bus, and the
planner's block of a cycle.
"""
from __future__ import annotations

import math
import asyncio as _asyncio
import logging as _dh_logging
import sys
from dataclasses import replace as _dh_replace
from datetime import datetime, timedelta
from types import SimpleNamespace
from unittest import mock as _lim_mock

import numpy as np
from homeassistant.util import dt as _dh_dt

from harness import FakeEntry, FakeHass, FakeState, Results, UTC, with_config

from heatpump_optimizer import away as _dh_away
import solve_state  # noqa: E402,F401  (setters for the pipeline's read-only names)
from heatpump_optimizer import disinfection as _dh_dis
from heatpump_optimizer import dhw_planner as _lim_pl
from heatpump_optimizer import inputs as _lim_in
from heatpump_optimizer import legionella as _dh_leg_mod
from heatpump_optimizer import mixing_valve as _dn_mv
from heatpump_optimizer import pump_mode as _dh_pm
from heatpump_optimizer.const import (
    CONF_DHW_DISINFECTION_MODE as _DH_MODE,
    CONF_DHW_DISINFECTION_SWITCH_ENTITY as _DH_ENTITY,
    DHW_LEGIONELLA_BOOST_MAX_HOURS,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _DhCoord
from heatpump_optimizer.freq_control import FREQ_MODE_CONTROL as _DH_CONTROL
from heatpump_optimizer.optimizer import (
    ForecastSeries,
    HeatPumpOptimizer,
    OptimizationConfig,
    SolveInputs,
    SolveLimits,
    REASON_LEGIONELLA as _DH_LEG,
    _legionella_block as _dh_block,
    classify_dhw_steps as _dh_classify,
)
from heatpump_optimizer.pump_signals import PumpSignals
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, dhw_step_target_c
from heatpump_optimizer import optimizer as _lim_om, thermal_model as _lim_tm, valve_store as _lim_vs
from heatpump_optimizer.valve_store import tank_charge_rate
from heatpump_optimizer.zone_groups import ZoneGroupSpec

R = Results("Feature modules: the dhw seam")

_DH_SWITCH = "switch.pump_disinfection"
_DH_CFG = {_DH_ENTITY: _DH_SWITCH, _DH_MODE: _DH_CONTROL}
_DH_BASE = {
    "tibber_token": "x",
    "weather_entity": "weather.home",
    "dhw_temp_entity": "sensor.tank",
    "dhw_tank_volume": 300.0,
    "dhw_setpoint": 52.0,
    "dhw_legionella_temperature": 60.0,
}
_DH_ON = ("turn_on", _DH_SWITCH)
_dh_ids = iter(range(1000))


# The pump signals the gate checks read: owned Heating, owned Heating + DHW, an unobserved mode.
_dh_heat = _dh_pm.ModeCapability(key="heating", label="Heating", space_heat=True, dhw=False)
_dh_both = _dh_pm.ModeCapability(key="both", label="Heating + DHW", space_heat=True, dhw=True)
_dh_a = PumpSignals(mode=_dh_heat, mode_observed=True, mode_owned=True)
_dh_b = PumpSignals(mode=_dh_both, mode_observed=True, mode_owned=True)
_dh_c = PumpSignals(mode=_dh_heat, mode_observed=False, mode_owned=False)


class _DhService:
    """A switch service shaped like ``hass.services.async_call``: a landed write
    sets the state; ``revert`` turns it off again unless ``keep``; ``fail`` makes
    every ON raise after it is recorded."""

    def __init__(self, keep=False, fail=False):
        self.calls = []
        self.keep = keep
        self.fail = fail
        self.states = {_DH_SWITCH: "off"}

    def read_state(self, entity_id):
        return self.states.get(entity_id)

    async def __call__(self, domain, service, data, blocking=False):
        self.calls.append((domain, service, dict(data)))
        if self.fail and service == "turn_on":
            raise RuntimeError("device refuses")
        self.states[data["entity_id"]] = "on" if service == "turn_on" else "off"

    def revert(self):
        if not self.keep:
            self.states[_DH_SWITCH] = "off"

    def on_calls(self):
        return [c for c in self.calls if c[1] == "turn_on"]


class _DhReader:
    """The slice of the input reader ``observe`` uses, over the service's states."""

    def __init__(self, service):
        self.service = service

    def read_bool(self, _key, max_age_minutes=None, entity_id=None):
        return SimpleNamespace(flag=self.service.states.get(entity_id) == "on", ok=True, problem=None)


def _dh_drive(service, cfg=_DH_CFG, cycles=10):
    switch = _dh_dis.DisinfectionSwitch(dict(cfg), service, service.read_state)
    for _ in range(cycles):
        switch.observe(_DhReader(service))
        _asyncio.run(switch.turn_on(dhw_blocked=False))
        service.revert()
    switch.observe(_DhReader(service))
    return switch


def _dh_coord(**over):
    """A coordinator on a plain fake bus, its last cycle eight days old."""
    coord = _DhCoord(FakeHass(), FakeEntry(data={**_DH_BASE, **over}))
    coord._legionella.last_cycle = _dh_dt.now() - timedelta(days=8)
    return coord


def _dh_control():
    """A control-mode coordinator whose bus has a working switch, off."""
    coord = _dh_coord(**_DH_CFG)
    hass = coord.hass
    hass.states.set(_DH_SWITCH, FakeState("off"))

    async def flip(call):
        hass.states.set(call.data["entity_id"], FakeState("on" if call.service == "turn_on" else "off"))

    for service in ("turn_on", "turn_off"):
        hass.services.async_register("homeassistant", service, flip)
    return coord


def _dh_writes(coord):
    return [(s, (d or {}).get("entity_id")) for dom, s, d in coord.hass.services.calls if dom == "homeassistant"]


def _dh_without_probe(coord):
    with_config(coord, {"dhw_temp_entity": None})
    coord._legionella._config = coord._config


R.section("R11-DHW-DISINFECTION-RETRY: a refused or reverted disinfection ON, the planned cycle block and the held boost")

# R11: a refused or reverted ON is retried a bounded number of times per boost.
_dh_rv = _DhService()
_dh_rv_sw = _dh_drive(_dh_rv)
R.check(
    "R11: a switch the device reverts is written ON at most ON_ATTEMPTS_PER_BOOST times a boost",
    len(_dh_rv.on_calls()) == _dh_dis.ON_ATTEMPTS_PER_BOOST == 2
    and _dh_rv_sw.reverted
    and _dh_rv_sw.unhonoured,
    f"calls={len(_dh_rv.on_calls())} reverted={_dh_rv_sw.reverted} unhonoured={_dh_rv_sw.unhonoured}",
)
_dh_view = _dh_rv_sw.view()["dhw_disinfection_switch"]
R.check(
    "R11: the published view carries the reverted flag",
    _dh_view["reverted"] is True,
    f"{_dh_view}",
)
_dh_n = len(_dh_rv.on_calls())
R.check(
    "R11: past ON_ATTEMPTS_PER_BOOST turn_on reports False and writes nothing",
    _asyncio.run(_dh_rv_sw.turn_on(dhw_blocked=False)) is False and len(_dh_rv.on_calls()) == _dh_n,
    f"calls={len(_dh_rv.on_calls())}",
)
_dh_eb = _dh_dis.DisinfectionSwitch(dict(_DH_CFG), _DhService(), lambda _e: None)
_dh_eb.memo, _dh_eb.on_attempts, _dh_eb.reverted = True, 2, True
_dh_eb.end_boost()
R.check(
    "R11: end_boost clears the memo, the attempt count and the reverted flag",
    _dh_eb.memo is None and _dh_eb.on_attempts == 0 and _dh_eb.reverted is False,
    f"{_dh_eb.memo=} {_dh_eb.on_attempts=} {_dh_eb.reverted=}",
)
_dh_rv_sw.end_boost()
_dh_rv_sw.observe(_DhReader(_dh_rv))
_asyncio.run(_dh_rv_sw.turn_on(dhw_blocked=False))
R.check(
    "…and the next boost, after end_boost, may write again",
    len(_dh_rv.on_calls()) == 3 and not _dh_rv_sw.reverted and _dh_rv_sw.on_attempts == 1,
    f"calls={len(_dh_rv.on_calls())}",
)
class _DhCapture(_dh_logging.Handler):
    def __init__(self):
        super().__init__(_dh_logging.WARNING)
        self.records = []

    def emit(self, record):
        self.records.append(record)


_dh_cap = _DhCapture()
_dh_dis._LOGGER.addHandler(_dh_cap)
try:
    _dh_drive(_DhService())
finally:
    _dh_dis._LOGGER.removeHandler(_dh_cap)
R.check(
    "R11: the revert warning is logged once over ten revert cycles",
    len(_dh_cap.records) == 1,
    f"warnings={len(_dh_cap.records)}",
)
_dh_ok = _DhService(keep=True)
_dh_ok_sw = _dh_drive(_dh_ok)
R.check(
    "R11 null control: a device that keeps the switch on is written once and is not unhonoured",
    len(_dh_ok.on_calls()) == 1 and not _dh_ok_sw.reverted and not _dh_ok_sw.unhonoured,
    f"calls={len(_dh_ok.on_calls())}",
)
_dh_ob = _DhService()
_dh_drive(_dh_ob, cfg={_DH_ENTITY: _DH_SWITCH})
R.check(
    "R11 null control: observe mode writes nothing",
    _dh_ob.calls == [],
)
_dh_fl = _DhService(fail=True)
_dh_fl_sw = _dh_drive(_dh_fl)
R.check(
    "R11: a device that raises on every ON is written ON_ATTEMPTS_PER_BOOST times, not every cycle",
    len(_dh_fl.on_calls()) == 2 and _dh_fl_sw.unhonoured,
    f"calls={len(_dh_fl.on_calls())}",
)

# R11: an owned "Heating" mode makes no hot water, whoever wrote it.
R.check(
    "R11: an owned Heating mode is not the planner's block but does make no hot water",
    not _dh_a.dhw_blocked and _dh_a.makes_no_dhw,
    f"{_dh_a.dhw_blocked=} {_dh_a.makes_no_dhw=}",
)
R.check(
    "R11 null controls: an owned DHW-capable mode, and an unobserved mode, make no block",
    not (_dh_b.dhw_blocked or _dh_b.makes_no_dhw or _dh_c.dhw_blocked or _dh_c.makes_no_dhw),
)


def _dh_gate_writes(signals):
    coord = _dh_control()
    coord._pump_signals = signals
    coord._current_action = {"dhw_reason": _DH_LEG}
    for _ in range(3):
        _asyncio.run(coord._legionella.async_track_cycle(50.0))
        _asyncio.run(coord._legionella.follower.async_follow())
    return _dh_writes(coord)


R.check(
    "R11: through the coordinator, an owned Heating mode (makes no hot water) blocks the commanded boost's ON",
    _dh_gate_writes(_dh_a) == [],
    f"writes={_dh_gate_writes(_dh_a)}",
)
R.check(
    "R11 null control: through the coordinator, an owned Heating + DHW mode lets the commanded boost turn ON",
    _dh_gate_writes(_dh_b) == [_DH_ON],
    f"writes={_dh_gate_writes(_dh_b)}",
)

# R11: the planned cycle is one contiguous block.
R.check(
    "R11: _legionella_block is the powered run holding the step; empty for an unpowered or absent step",
    _dh_block([False, True, True, True, False, True], 2) == range(1, 4)
    and len(_dh_block([False, True, True, True, False, True], 4)) == 0
    and len(_dh_block([False, True, True, True, False, True], None)) == 0,
)
R.check(
    "R11: _legionella_block of a run that starts at step 0 is exactly that run",
    _dh_block([True, True, True], 0) == range(0, 3) and _dh_block([True, True, True], 1) == range(0, 3)
    and _dh_block([True, False, True], 0) == range(0, 1)
    and len(_dh_block([True, True], 2)) == 0
    and len(_dh_block([True, True], -1)) == 0,
)
_dh_thr = _dh_classify(
    np.array([2.0, 1.0, 2.0, 2.0, 2.0, 2.0]), np.zeros(6, dtype=bool), np.zeros(6), 0, 6, threshold=1.0,
)
R.check(
    "R11: a step drawing exactly the threshold (above the default channel floor) is not powered, so it ends the legionella run",
    _dh_thr[0] == _DH_LEG and _dh_thr[2] != _DH_LEG,
    f"{_dh_thr}",
)
_dh_why = _dh_classify(
    np.array([0.0, 2.0, 2.0, 2.0, 0.0, 2.0]), np.zeros(6, dtype=bool), np.zeros(6), 2, 6,
)
R.check(
    "R11: classify_dhw_steps labels the whole powered run, and only it, as the legionella cycle",
    [r == _DH_LEG for r in _dh_why] == [False, True, True, True, False, False],
    f"{_dh_why}",
)


# R11: the judge does not call a refused switch a hardware shortfall.
def _dh_shown(coord) -> None:
    """A plan in force that shows the tank reaching the temperature: only such a cycle is held."""
    coord._optimization_result = SimpleNamespace(timestamps=[_dh_dt.now()], dhw_temp_trajectory=[60.0] * 8)


def _dh_judge(unhonoured, held=False) -> tuple[_dh_leg_mod.LegionellaGuard, list]:
    coord = _dh_coord(**(_DH_CFG if unhonoured else {}))
    _dh_shown(coord)
    guard = coord._legionella
    for temp in (50.0, 52.0, 54.0):
        coord._current_action = {"dhw_reason": _DH_LEG}
        _asyncio.run(guard.async_track_cycle(temp))
        if unhonoured:
            guard.disinfect.on_attempts = _dh_dis.ON_ATTEMPTS_PER_BOOST
            guard.disinfect.reverted = True
        if held:
            guard.disinfect.memo = True
    # With a probe the idle plan does not end the boost; the bound does.
    real_now = _dh_dt.now
    t0 = real_now()
    _dh_dt.now = lambda: t0 + timedelta(hours=DHW_LEGIONELLA_BOOST_MAX_HOURS + 0.1)
    coord._current_action = {"dhw_reason": "idle"}
    try:
        _asyncio.run(guard.async_track_cycle(54.0))
    finally:
        _dh_dt.now = real_now
    issues = [i[1] for i in getattr(coord.hass, "issues", [])]
    return guard, issues


_dh_g, _dh_iss = _dh_judge(True)
R.check(
    "R11: a refused switch raises the refusal notice and no 'cannot reach temperature' notice, "
    "and the attempt is still recorded",
    "dhw_legionella_unreachable" not in _dh_iss
    and "dhw_disinfection_reverted" in _dh_iss
    and _dh_g.attempt is not None
    and _dh_g.attempt_peak == 54.0,
    f"issues={_dh_iss}",
)
_dh_g, _dh_iss = _dh_judge(False)
R.check(
    "R11 null control: the same shortfall with the switch honoured still raises 'cannot reach temperature'",
    "dhw_legionella_unreachable" in _dh_iss and "dhw_disinfection_reverted" not in _dh_iss,
    f"issues={_dh_iss}",
)
_dh_g, _dh_iss = _dh_judge(True, held=True)
R.check(
    "R11 null control: a refusal that held the switch ON still raises 'cannot reach temperature', not the refusal notice",
    "dhw_legionella_unreachable" in _dh_iss and "dhw_disinfection_reverted" not in _dh_iss,
    f"issues={_dh_iss}",
)


def _dh_plan_from():
    """The coordinator hands its guard the start of the plan in force."""
    coord = _dh_coord()
    none = coord._legionella._action()["plan_start"]
    coord._optimization_result = SimpleNamespace(timestamps=[])
    empty = coord._legionella._action()["plan_start"]
    start = datetime(2026, 3, 2, 12, 0, tzinfo=UTC)
    coord._optimization_result = SimpleNamespace(timestamps=[start, start + timedelta(minutes=15)], dhw_temp_trajectory=[])
    return none, empty, coord._legionella._action()["plan_start"] == start


R.check(
    "R12: the guard reads where the plan in force starts from the coordinator",
    _dh_plan_from() == (None, None, True),
    f"{_dh_plan_from()}",
)


# R11: a started boost is held open, with a probe, until the observer credits
# it or the bound closes it, though the plan has stopped commanding it.
def _dh_run(probe, steps, control=False, memo=True):
    """steps: (hours from t0, plan reason or 'credit', tank temp)."""
    coord = _dh_coord(**(_DH_CFG if control else {}))
    if not probe:
        _dh_without_probe(coord)
    _dh_shown(coord)
    guard = coord._legionella
    real_now = _dh_dt.now
    t0 = real_now()
    seen = []
    try:
        for hours, reason, temp in steps:
            _dh_dt.now = lambda h=hours: t0 + timedelta(hours=h)
            if reason == "credit":
                _asyncio.run(guard.async_track(temp))
                continue
            coord._current_action = {"dhw_reason": reason}
            _asyncio.run(guard.async_track_cycle(temp))
            if control and memo:
                guard.disinfect.memo = True
            seen.append((guard.boost_active, guard.attempt, guard.boost_peak))
    finally:
        _dh_dt.now = real_now
    issues = [i[1] for i in getattr(coord.hass, "issues", [])]
    return guard, seen, issues


_dh_first = [(0.0, _DH_LEG, 47.0)]
_dh_moved = [(0.25 * (i + 1), "idle", 48.0 + i) for i in range(4)]
_dh_g, _dh_seen, _ = _dh_run(True, _dh_first + _dh_moved, control=True)
R.check(
    "R11: with a probe and a held switch, a started boost stays open while the plan has moved on, and tracks the peak",
    _dh_g.boost_active and _dh_g.attempt is None and _dh_g.boost_peak == 51.0
    and all(s[0] and s[1] is None for s in _dh_seen),
    f"seen={_dh_seen}",
)
_dh_g, _dh_seen, _dh_iss = _dh_run(
    True, _dh_first + _dh_moved + [(2.0, "credit", 65.0), (2.25, "idle", 55.0)],
    control=True,
)
R.check(
    "R11: the observer's credit closes the held boost with no attempt and no 'cannot reach temperature' notice",
    not _dh_g.boost_active and _dh_g.attempt is None
    and "dhw_legionella_unreachable" not in _dh_iss,
    f"seen={_dh_seen[-1]} issues={_dh_iss}",
)
_dh_g, _dh_seen, _ = _dh_run(False, _dh_first + _dh_moved)
R.check(
    "R11 null control: with no probe the boost closes at the first follow the plan moved on, and records an attempt",
    _dh_seen[1][0] is False and _dh_seen[1][1] is not None
    and not _dh_g.boost_active and _dh_g.attempt is not None,
    f"seen={_dh_seen}",
)
_dh_g, _dh_seen, _ = _dh_run(True, _dh_first + [
    (1.0, "idle", 50.0), (2.0, "idle", 53.0),
    (DHW_LEGIONELLA_BOOST_MAX_HOURS + 0.1, "idle", 54.0),
], control=True)
R.check(
    "R11: a held boost is closed by DHW_LEGIONELLA_BOOST_MAX_HOURS and records an attempt with the peak",
    _dh_seen[2][0] is True and _dh_seen[2][1] is None
    and not _dh_g.boost_active and _dh_g.attempt is not None and _dh_g.attempt_peak == 54.0,
    f"seen={_dh_seen} peak={_dh_g.attempt_peak!r}",
)
_dh_g, _dh_seen, _dh_iss = _dh_run(
    True, _dh_first + _dh_moved + [(DHW_LEGIONELLA_BOOST_MAX_HOURS + 0.1, "idle", 54.0)],
    control=True, memo=False,
)
R.check(
    "R11 null control: probe and control but the switch did not hold closes at the bound, with an attempt "
    "and no 'cannot reach temperature' notice",
    _dh_seen[1][0] is True and not _dh_g.boost_active and _dh_g.attempt is not None
    and "dhw_legionella_unreachable" not in _dh_iss,
    f"seen={_dh_seen} issues={_dh_iss}",
)
_dh_g, _dh_seen, _ = _dh_run(True, _dh_first + _dh_moved + [(2.0, "manual_plan", 52.0)])
R.check(
    "R11 null control: probe in observe mode holds past the idle plan and closes on a manual plan without "
    "hot water, with an attempt",
    _dh_seen[1][0] is True and not _dh_g.boost_active and _dh_g.attempt is not None,
    f"seen={_dh_seen}",
)


# R11: the held switch is driven by the guard per boost; the refusal repair follows it.
def _dh_boost_guard():
    coord = _dh_control()
    coord._current_action = {"dhw_reason": _DH_LEG}
    return coord, coord._legionella


_dh_co, _dh_gd = _dh_boost_guard()
_dh_gd.disinfect.observe(_DhReader(SimpleNamespace(states={_DH_SWITCH: "off"})))
_asyncio.run(_dh_gd._drive_switch(True))
_asyncio.run(_dh_gd._drive_switch(False))
_asyncio.run(_dh_gd._drive_switch(True))
R.check(
    "R11: a boost closed by the idle plan starts the next one clean, so its ON is written again",
    _dh_writes(_dh_co).count(_DH_ON) == 2,
    f"writes={_dh_writes(_dh_co)}",
)
_dh_co, _dh_gd = _dh_boost_guard()
_dh_gd.disinfect.on_attempts = _dh_dis.ON_ATTEMPTS_PER_BOOST
_dh_gd.disinfect.reverted = True
_asyncio.run(_dh_gd._drive_switch(True))
_dh_set = _dh_gd.reverted_notice
_dh_gd.disinfect.memo = True
_dh_gd.disinfect.reverted = False
_asyncio.run(_dh_gd._drive_switch(True))
R.check(
    "R11: the refusal repair is recorded when raised and cleared once an ON holds",
    _dh_set is True and _dh_gd.reverted_notice is False,
    f"raised={_dh_set} after={_dh_gd.reverted_notice}",
)
_dh_t0 = _dh_dt.now()
_dh_gd.last_cycle = _dh_t0
R.check(
    "R11: a credit at the boost-start instant counts; one before it does not",
    _dh_gd._credited(_dh_t0) is True and _dh_gd._credited(_dh_t0 + timedelta(seconds=1)) is False,
)

# #4724: the hot-water planner's two shortcuts, driven on the production planner.
from heatpump_optimizer import dhw_planner as _sc_dp
from heatpump_optimizer.optimizer import OptimizationConfig as _ScCfg
from heatpump_optimizer.thermal_model import ThermalModel as _ScModel, ThermalParameters as _ScParams
from profiles import solve_inputs  # noqa: E402
from plants import _dhw_ctx as _sc_ctx

_SC_N = 96


def _sc_planner():
    model = _ScModel(_ScParams(dhw_enabled=True))
    return _sc_dp.DhwPlanner(model, _ScCfg(horizon_hours=24, time_step_minutes=15), None, None)


def _sc_context(planner, prices):
    params = planner.model.params
    return _sc_ctx(prices=prices, outdoor=np.full(_SC_N, 5.0), n=_SC_N, dt=0.25,
                   params=params, c_dhw=params.dhw_tank_thermal_mass, p_dhw_max=3.0)


def _sc_lp_rows(prices, demand):
    """Rows of the first A_ub the minimum-cost plan hands to ``linprog``."""
    planner, seen, real = _sc_planner(), [], _sc_dp.linprog

    def spy(*args, **kwargs):
        seen.append(kwargs["A_ub"].shape[0])
        return real(*args, **kwargs)

    _sc_dp.linprog = spy
    try:
        planner._plan_dhw_min_cost(
            _sc_context(planner, prices), 45.0, np.full(_SC_N, 40.0), np.zeros(_SC_N),
            np.full(_SC_N, 60.0), space_demand=demand, p_total_max=5.0)
    finally:
        _sc_dp.linprog = real
    return seen[0] if seen else None


_sc_flat = _sc_lp_rows(np.ones(_SC_N), np.full(_SC_N, 1.0))
R.check(
    "#4724: with spare capacity at every step and a flat price the plan's program "
    "carries no contention block (two rows per step)",
    _sc_flat == 2 * _SC_N, f"rows={_sc_flat}",
)
_sc_full = np.arange(_SC_N) % 8 < 4
_sc_busy = _sc_lp_rows(np.where(_sc_full, 0.5, 2.0), np.where(_sc_full, 5.0, 1.0))
R.check(
    "#4724 null control: cheap steps with the pump already full keep the block (three rows per step)",
    _sc_busy == 3 * _SC_N, f"rows={_sc_busy}",
)


def _sc_min_run(initial_temp, ceiling=55.0):
    """``(steps of each walk, raised slots)`` for twelve weak slots."""
    planner, plan, steps = _sc_planner(), np.zeros(_SC_N), []
    plan[4::8] = 0.05
    extend = planner.model.extend_dhw_temps

    def extend_spy(temps, from_step, power, *args, **kwargs):
        steps.append(len(power) - from_step)
        return extend(temps, from_step, power, *args, **kwargs)

    planner.model.extend_dhw_temps = extend_spy
    out = planner._apply_dhw_min_run(
        plan, initial_temp, np.full(_SC_N, 5.0), np.zeros(_SC_N), 0.25, 3.0, 0.5,
        np.full(_SC_N, ceiling))
    return steps, int(np.sum(out == 0.5))


_sc_cold = _sc_min_run(20.0)
R.check(
    "#4724: when raising every weak slot at once fits, the repair simulates the plan "
    "and the joint raise and checks no slot alone",
    _sc_cold == ([_SC_N, _SC_N], 12), f"(walks, raised)={_sc_cold}",
)
_sc_warm = _sc_min_run(55.0)
R.check(
    "#4724 null control: a tank at its ceiling takes the per-slot loop, at least one check per weak slot",
    len(_sc_warm[0]) >= 2 + 12 and _sc_warm[1] < 12,
    f"(walks, raised)={_sc_warm}",
)


# #5437: the least-run stage decides as one that replays the whole horizon for every slot, and walks less of it. The
# scenarios step the ceiling down after a boost window and hold first breaches on both sides of a check's first chunk.
def _mr_scenario(seed, n=96):
    """A plan with weak slots, its tank, weather, draws and stepped ceiling."""
    rng = np.random.default_rng(seed)
    cap = np.full(n, 50.0 + rng.integers(0, 4))
    w0, wl = int(rng.integers(4, n - 30)), int(rng.integers(4, 24))
    cap[w0:w0 + wl] = 60.0 + rng.integers(0, 3)
    plan = np.zeros(n)
    plan[w0:w0 + wl] = rng.uniform(0.0, 3.0, wl) * (rng.random(wl) < 0.6)
    weak = rng.choice(n, int(rng.integers(8, 30)), replace=False)
    plan[weak] = rng.uniform(0.02, 0.55, weak.size)
    draws = np.zeros(n)
    d0 = int(rng.integers(0, n - 8))
    draws[d0:d0 + int(rng.integers(2, 12))] = rng.uniform(0.5, 3.0)
    return plan, float(rng.uniform(40, 52)), rng.uniform(-10, 10, n), draws, cap


def _mr_replayed(planner, plan, t0, outdoor, draws, cap, breaches, least=0.6, most=3.0):
    """Each weak slot raised where the whole day then stays under its limit, else dropped; every walk from the start."""
    plan, limit = plan.copy(), np.r_[cap[:1], cap] + 0.5

    def walk(trial):
        return planner._dhw_plan_temps(trial, t0, outdoor, draws, 0.25)

    weak, before = np.flatnonzero((plan > 1e-6) & (plan < least)), walk(plan)
    joint = plan.copy()
    joint[weak] = least
    if np.all(walk(joint) <= np.maximum(limit, before) + 1e-9):
        return np.clip(joint, 0.0, most)
    for slot in weak:
        trial, before = plan.copy(), walk(plan)
        trial[slot] = least
        over = np.flatnonzero(walk(trial)[slot + 1:] > np.maximum(limit, before)[slot + 1:] + 1e-9)
        if over.size:
            breaches.append(int(over[0]) + 1)
        plan[slot] = 0.0 if over.size else least
    return np.clip(plan, 0.0, most)


_mr_moved, _mr_breaches = [], []
for _mr_seed in range(120):
    _mr_case, _mr_pl = _mr_scenario(_mr_seed), _sc_planner()
    _mr_plan, _mr_t0, _mr_out, _mr_draw, _mr_cap = _mr_case
    _mr_got = _mr_pl._apply_dhw_min_run(_mr_plan, _mr_t0, _mr_out, _mr_draw, 0.25, 3.0, 0.6, _mr_cap)
    if _mr_got.tobytes() != _mr_replayed(_mr_pl, *_mr_case, _mr_breaches).tobytes():
        _mr_moved.append(_mr_seed)
_mr_chunk = _sc_dp._DHW_MIN_RUN_CHUNK
R.check(
    "every least-run decision is the one a replay of the whole day takes, to the last bit, with breaches on both sides of a chunk",
    not _mr_moved and _mr_chunk in _mr_breaches and _mr_chunk + 1 in _mr_breaches,
    f"seeds that moved {_mr_moved[:6]} of {len(_mr_moved)}; at the boundary {_mr_breaches.count(_mr_chunk)}, {_mr_breaches.count(_mr_chunk + 1)}",
)
_mr_over = _sc_min_run(55.0, ceiling=30.0)  # a tank above its ceiling all day: every slot is refused at its first step
R.check(
    "#5437: a refused weak slot costs its first chunk and the reference up to it, never a walk to the horizon's end",
    _mr_over[1] == 0 and sum(_mr_over[0][2:]) <= 12 * 3 * _mr_chunk,
    f"steps after the two opening walks {sum(_mr_over[0][2:])}, raised {_mr_over[1]}",
)

# #5327, #5330, #5333: the last pass over a finished hot-water plan takes back what a later stage made needless, moves a dear
# step to a cheaper one, and adds heat only for a need some plan meets. Each row is one plan through ``ship_charges``.
from heatpump_optimizer import dhw_charges as _st_dc  # noqa: E402

_ST_N = 32
_ST_DEAR = np.where((np.arange(_ST_N) >= 16) & (np.arange(_ST_N) < 24), 5.0, 1.0)


def _st_ship(plan, need, *, prices=_ST_DEAR, runs=None, start_below=None, top=None, off=None, space=None, tank_c=46.0, running=False, **house):
    """What ships of ``plan`` (kW by step) on a 200 l tank that must hold ``need`` (degC by step, else 40), its walk, and the rig."""
    model = ThermalModel(ThermalParameters(dhw_enabled=True, dhw_tank_volume=200.0, min_electrical_power=1.0, max_electrical_power=4.0, **house))
    planner = _sc_dp.DhwPlanner(model, SimpleNamespace(pv_export_price=0.0), charge_runs=runs)
    ctx = _sc_ctx(prices=np.asarray(prices, dtype=float), outdoor=np.full(_ST_N, 2.0), n=_ST_N, dt=0.25,
                  c_dhw=model.params.dhw_store.capacity_kwh_per_c, p_dhw_max=3.0, params=model.params, min_run_power=0.6, max_lead_steps=_ST_N)
    if top is not None:
        ctx = _dh_replace(ctx, top_kw=np.asarray(top, dtype=float))
    series, asked, draws = np.zeros(_ST_N), np.full(_ST_N, 40.0), np.full(_ST_N, 0.1)
    for step, level in plan.items():
        series[step] = level
    for step, level in need.items():
        asked[step] = level
    out = _st_dc.ship_charges(planner, series.copy(), (ctx, tank_c, draws), (asked, np.full(_ST_N, 60.0)), off, start_below, space, running)
    temps = planner._ctx_temps(ctx, tank_c, draws, out)
    return {int(i): round(float(out[i]), 3) for i in np.flatnonzero(out)}, asked - temps[1:]


_ST_WARM = {20: 47.0}


def _st_holds(got):
    return float(np.max(got[1])) <= _st_dc.SHORTFALL_K


_st_drop = _st_ship({8: 2.0, 9: 1.0, 18: 1.0}, _ST_WARM)
R.check("#5333: charges that the tank holds its need without are taken back, the dear hour's first",
        _st_drop[0] == {8: 2.0} and _st_holds(_st_drop), repr(_st_drop[0]))
_st_move = _st_ship({18: 1.5}, _ST_WARM)
R.check("#5330: what a dear hour held is bought in cheap ones, and the tap still gets its water",
        _st_move[0] != {} and max(_st_move[0]) < 16 and _st_holds(_st_move), repr(_st_move[0]))
_st_flat = _st_ship({18: 1.5}, _ST_WARM, prices=np.ones(_ST_N))
R.check("null: at one price for all hours the charge stays where it was", _st_flat[0].get(18) == 1.5 and min(_st_flat[0]) == 18, repr(_st_flat[0]))

_st_held = _st_ship({18: 1.5}, _ST_WARM, top=np.where(np.arange(_ST_N) == 18, 1.5, np.inf))
_st_shut = _st_ship({18: 1.5}, _ST_WARM, top=np.where(np.arange(_ST_N) < 16, 0.0, np.inf))
_st_ban = _st_ship({18: 1.5}, _ST_WARM, off=np.arange(_ST_N) < 16)
R.check("a held step keeps what is booked in it, and no heat moves into a held step or one forced off",
        _st_held[0][18] == 1.5 and min(_st_shut[0]) >= 16 and min(_st_ban[0]) >= 16, repr((_st_held[0], _st_shut[0], _st_ban[0])))

# A pump that starts only under 44.5 C opens no charge on the warmer tank of the first hours.
_st_start = {below: _st_ship({18: 1.5}, _ST_WARM, start_below=np.full(_ST_N, below)) for below in (44.5, 50.0)}
R.check("no charge moves to a step the pump would not start in; null: one that starts on a warmer tank takes the cheap first hour",
        min(_st_start[44.5][0]) >= 6 and min(_st_start[50.0][0]) < 2 and all(map(_st_holds, _st_start.values())),
        repr([out for out, _gap in _st_start.values()]))

# One run of five steps opens on a cold tank; its dear middle step is not needed. Without it the rest of the run would open on a
# tank the pump calls warm, and never start.
_st_dear_mid = np.where(np.arange(_ST_N) == 11, 5.0, np.where(np.arange(_ST_N) < 9, 1.5, 1.0))
_st_run = {below: _st_ship({k: 1.5 for k in range(9, 14)}, {14: 55.0}, prices=_st_dear_mid,
                           start_below=None if below is None else np.full(_ST_N, below)) for below in (45.5, None)}


def _st_starts(out, below):
    """The charging steps of ``out`` the pump stands idle in, on its own tank."""
    plan = np.array([out.get(k, 0.0) for k in range(_ST_N)])
    planner = _sc_dp.DhwPlanner(ThermalModel(ThermalParameters(
        dhw_enabled=True, dhw_tank_volume=200.0, min_electrical_power=1.0, max_electrical_power=4.0)), SimpleNamespace(pv_export_price=0.0))
    temps = planner._dhw_plan_temps(plan, 46.0, np.full(_ST_N, 2.0), np.full(_ST_N, 0.1), 0.25)
    return np.flatnonzero((plan > 0.0) & ~_st_dc.startable_steps(plan, temps, np.full(_ST_N, below), False)).tolist()


R.check("a dear step inside a run is not dropped where the rest of the run would then never start; null: with no start condition it is",
        _st_starts(_st_run[45.5][0], 45.5) == [] and 11 not in _st_run[None][0] and _st_starts(_st_run[None][0], 45.5) != [],
        repr([out for out, _gap in _st_run.values()]))

_st_add = _st_ship({}, {20: 50.0})
R.check("a need the plan misses and some plan meets is heated for, before it is due",
        _st_add[0] != {} and max(_st_add[0]) <= 20 and _st_holds(_st_add), repr(_st_add[0]))


def _st_bought(limit):
    """kWh the last pass adds for a need of 58 C behind an outlet limit of ``limit``."""
    need = {step: 58.0 for step in range(20, 32)}
    after = _st_ship({12: 2.0, 13: 2.0}, need, pump_max_outlet_c=limit, tank_c=50.0)[0]
    with _lim_mock.patch.object(_st_dc, "settle", lambda _rule, plan, _free: plan, create=True):
        return (sum(after.values()) - sum(_st_ship({12: 2.0, 13: 2.0}, need, pump_max_outlet_c=limit, tank_c=50.0)[0].values())) * 0.25


_st_far = {limit: _st_bought(limit) for limit in (50.0, None)}
R.check("a need over the pump's outlet limit buys no power; null: without the limit the same need does",
        _st_far[50.0] <= 1e-9 and _st_far[None] > 0.1, repr(_st_far))


def _st_started(cost):
    """What the last pass makes of one charge beside a cheap step, where a start costs ``cost``: the commit left out."""
    with _lim_mock.patch.object(_st_dc, "commit_charges", lambda _planner, plan, *_a, **_k: plan):
        return _st_ship({10: 2.0, 11: 2.0}, {14: 50.0}, prices=np.where(np.arange(_ST_N) == 2, 0.8, 1.0), runs=_st_dc.ChargeRuns(cost, False, True))[0]


_st_split = {cost: _st_started(cost) for cost in (0.0, 2.0)}
R.check("a small saving does not split a charge where a start has a price; null: where it has none it does",
        sorted(_st_split[2.0]) == [10, 11] and 2 in _st_split[0.0], repr(_st_split))

# A combi store's tap may take a hotter store than the user's limit. The set-point written is then that need rounded up onto
# the entity's step: a step under it, and the pump ends the charge before the plan's floor is met.
def _rs_written(cycle=False, step=0.5, high=70.0, **over):
    params = ThermalParameters(**{**dict(
        dhw_enabled=True, one_store=True, dhw_effectiveness=0.85, dhw_setpoint=50.0, dhw_min_temp=45.0, buffer_max_temp=65.0,
        mixing_valve_mode="manual", dhw_legionella_enabled=False), **over})
    return params.dhw_max_temp, dhw_step_target_c(params, cycle, _lim_in.SetpointGrid(None, step, 30.0, high))


_rs_up = {step: _rs_written(step=step) for step in (0.5, 1.0, 5.0)}
R.check("the set-point written for a combi store whose tap needs more than the user's limit is that need, rounded up on the step",
        all(need > 50.0 and need <= written < need + step for step, (need, written) in _rs_up.items()), repr(_rs_up))
_rs_cap = (_rs_written(step=5.0, high=57.0)[1], _rs_written(step=5.0, pump_max_outlet_c=57.0)[1], _rs_written(step=5.0, buffer_max_temp=57.0)[1])
R.check("the entity's, the pump's and the store's own maximum still hold it", _rs_cap == (55.0, 55.0, 55.0), repr(_rs_cap))
_rs_cycle = _rs_written(cycle=True, step=1.0, dhw_legionella_enabled=True, dhw_legionella_temp=50.0, dhw_combi_legionella_force=True)
R.check("a disinfection cycle under that need writes no less than an ordinary step", _rs_cycle[1] >= _rs_cycle[0], repr(_rs_cycle))
_rs_null = [_rs_written(step=step, one_store=False, dhw_effectiveness=1.0)[1] for step in (0.5, 1.0, 5.0)] + [
    _rs_written(step=5.0, one_store=False, dhw_effectiveness=1.0, dhw_setpoint=58.0)[1], _rs_written(step=5.0, dhw_setpoint=58.0)[1]]
R.check("null: a tank of its own writes the limit as it is, and a limit the user set is rounded down, combi or not",
        _rs_null == [50.0, 50.0, 50.0, 55.0, 55.0], repr(_rs_null))

# --- #4437: a set-back solve plans no hot-water draws -----------------------
_aw_away = _dh_away.AwayState(active=True, target_temperature=16.0, setback_temperature=16.0, dhw_min_temperature=20.0)
_aw_floors = {"dhw_min_temp", "dhw_idle_min_temp"}
_aw_off = {"dhw_daily_consumption": 0.0, "dhw_window_ready_energy": None, "dhw_ready_margin_c": 0.0}
_aw_p = ThermalParameters(dhw_min_temp=45.0, dhw_window_ready_energy={"x": (3.0, 9)}, dhw_ready_margin_c=2.0)
_aw_bands = {
    name: _dh_away.solve_bands(OptimizationConfig(), _aw_p, state)[1]
    for name, state in (("away", _aw_away), ("home", None), ("recovering", _dh_replace(_aw_away, recovery_active=True)))
}
R.check(
    "#4437: a set-back solve's hot-water fields are the floors and no draws, learned target or margin",
    _aw_bands["away"] == {"dhw_min_temp": 20.0, "dhw_idle_min_temp": 20.0, **_aw_off},
    str(_aw_bands["away"]),
)
R.check(
    "#4437 null control: at home and recovering the fields are the two configured floors alone",
    all(_aw_bands[n] == {k: getattr(_aw_p, k) for k in _aw_floors} for n in ("home", "recovering")),
    str(_aw_bands),
)

_aw_base = dict(
    dhw_enabled=True, dhw_tank_volume=200.0, dhw_min_temp=45.0, dhw_setpoint=55.0,
    dhw_windows=[(6.0, 9.0), (17.0, 22.0)], dhw_daily_consumption=150.0, dhw_legionella_enabled=True,
)
_aw_valve = {"mixing_valve_mode": "smart_write", "cop_flow_carnot": True}  # as ``from_config`` sets it beside a valve
_aw_setups = {
    "separate tank, one zone": {},
    "separate tank, two zones": {"two_zone_enabled": True},
    "combi store": {**_aw_valve, "one_store": True, "dhw_effectiveness": 0.85, "combi_potable_volume_l": 40.0,
                    "buffer_tank_volume": 270.0, "dhw_tank_volume": 270.0},
    "wood tank with coil": {**_aw_valve, "two_zone_enabled": True, "wood_tank_configured": True,
                            "dhw_wood_coil_enabled": True, "buffer_tank_volume": 200.0, "wood_tank_volume": 500.0},
}


def _aw_plan(setup, state, tank=40.0, hours_since=48.0):
    """One production solve under ``state``'s bands; mild weather, so a combi
    store's space side asks for nothing. Returns (params, kWh, hottest tank)."""
    params, cfg, result = _aw_solve(setup, state, tank, hours_since)
    kwh = float(np.sum(result.dhw_power_schedule)) * cfg.dt_hours
    return params, kwh, float(max(result.dhw_temp_trajectory))


def _aw_solve(setup, state, tank=40.0, hours_since=48.0):
    cfg = OptimizationConfig()
    params = ThermalParameters(**{**_aw_base, **_aw_setups[setup]})
    cfg_bands, dhw_bands = _dh_away.solve_bands(cfg, params, state)
    params, cfg = _dh_replace(params, **dhw_bands), _dh_replace(cfg, **cfg_bands)
    wood = {"wood_tank_temperature": 20.0} if params.wood_tank_configured else {}
    result = HeatPumpOptimizer(ThermalModel(params), cfg).optimize(inputs=SolveInputs(
        state=ThermalState(
            room_temperature=21.0, slab_temperature=23.0, dhw_temperature=tank,
            buffer_tank_temperature=tank if params.one_store else 35.0,
            outdoor_temperature=18.0, dhw_hours_since_legionella=hours_since, **wood),
        forecast=ForecastSeries(
            prices=np.full(96, 1.0), outdoor_temps=np.full(96, 18.0), wind_speeds=np.zeros(96),
            precipitation=np.zeros(96), solar_radiation=np.zeros(96)),
        start_time=datetime(2026, 1, 15, 6, 0)))
    return params, cfg, result


for _aw_name in _aw_setups:
    _aw_hp, _aw_home, _ = _aw_plan(_aw_name, None)
    _, _aw_kwh, _ = _aw_plan(_aw_name, _aw_away)
    R.check(
        f"#4437 ({_aw_name}): away, a 40 C tank over a 20 C away minimum plans no hot water",
        _aw_kwh < 1e-6, f"away {_aw_kwh:.3f} kWh",
    )
    R.check(
        f"#4437 null control ({_aw_name}): the same house at home plans hot water",
        _aw_home > 0.5 and _aw_hp.one_store == (_aw_name == "combi store")
        and _aw_hp.dhw_coil_active == (_aw_name == "wood tank with coil"),
        f"home {_aw_home:.3f} kWh",
    )
    _, _aw_cold, _aw_top = _aw_plan(_aw_name, _aw_away, tank=15.0)
    R.check(
        f"#4437 ({_aw_name}): away, a tank under the away minimum is still charged to it",
        _aw_cold > 0.0 and _aw_top >= 20.0, f"{_aw_cold:.3f} kWh to {_aw_top:.1f} C",
    )
    # R12-CLASS-CLOSE-PRODUCT 8: away with no return or a return in 60 h still reaches the disinfection
    # temperature directly without disabling any tank limit, combi store included.
    _, _aw_leg, _aw_top = _aw_plan(_aw_name, _aw_away, hours_since=1000.0)
    _, _aw_home_leg, _aw_home_top = _aw_plan(_aw_name, None, hours_since=1000.0)
    _aw_ret60 = _dh_away.AwayState(active=True, dhw_min_temperature=20.0, return_time=datetime(2026, 1, 17, 18, 0, tzinfo=UTC))
    _, _aw_leg60, _aw_top60 = _aw_plan(_aw_name, _aw_ret60, hours_since=1000.0)
    R.check(
        f"#4437 ({_aw_name}): away (no return and return in 60 h), a due legionella cycle reaches disinfection temperature without switching off limits, on less energy than at home",
        _aw_leg > 0.0 and _aw_top >= _aw_hp.dhw_legionella_temp - 0.1
        and _aw_leg60 > 0.0 and _aw_top60 >= _aw_hp.dhw_legionella_temp - 0.1
        and _aw_top >= _aw_home_top - 0.1 and _aw_leg < _aw_home_leg,
        f"no_ret={_aw_leg:.3f} kWh to {_aw_top:.2f} C, home {_aw_home_leg:.3f} kWh, ret60={_aw_leg60:.3f} kWh to {_aw_top60:.2f} C, home={_aw_home_top:.2f} C",
    )


# The same away values on the coordinator's own solve copy, over what it has learned.
_aw_coord = _dh_coord(dhw_windows="06:00-09:00", dhw_quantile_targets_enabled=True)
_aw_coord._dhw_learner.draw_stats.reservoirs["06:00-09:00"] = [3.0] * 10
_aw_coord._immersion_dhw_margin = lambda now: 3.0


def _aw_hubs(state):
    _aw_coord._away_state = state
    try:
        params = _aw_coord._solve_hubs(96, banded=True)[1]
    except TypeError as err:
        return repr(err)
    return {k: getattr(params, k) for k in _aw_off}


_aw_at_home, _aw_gone = _aw_hubs(_dh_away.AwayState()), _aw_hubs(_aw_away)
R.check(
    "#4437: the coordinator's solve copy takes the away values over its learned target and margin",
    _aw_gone == _aw_off, str(_aw_gone),
)
R.check(
    "#4437 null control: at home the same coordinator plans its learned target and margin",
    isinstance(_aw_at_home, dict) and bool(_aw_at_home["dhw_window_ready_energy"])
    and _aw_at_home["dhw_ready_margin_c"] == 3.0 and _aw_at_home["dhw_daily_consumption"] > 0.0,
    str(_aw_at_home),
)

_ed_hubs = None
try:
    _ed_hubs = _aw_coord._solve_hubs(96, banded=False)[1]
except NameError as err:
    _ed_hubs = repr(err)
R.check(
    "an unbanded solve copy is built, with no away values to lay over it",
    isinstance(_ed_hubs, ThermalParameters), str(_ed_hubs)[:200],
)


def _lim_cold_full(limit, **house):
    """A cold day with a cheap night on a layered combi store at ``limit``: kelvin-hours under min room temp,
    hottest space layer, hottest DHW layer, DHW tank setpoint, and hottest water the emitters ask for."""
    params = ThermalParameters(**{
        "dhw_enabled": True, "dhw_min_temp": 33.0, "dhw_setpoint": limit, "dhw_windows": [(6.0, 9.0), (17.0, 22.0)],
        "dhw_daily_consumption": 150.0, "max_electrical_power": 6.0, "heat_loss_coefficient": 0.2,
        **_aw_setups["combi store"], **house,
    })
    model, cfg = ThermalModel(params), OptimizationConfig()
    state = ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=40.0, buffer_tank_temperature=40.0,
                         outdoor_temperature=-15.0, dhw_hours_since_legionella=48.0)
    r = HeatPumpOptimizer(model, cfg).optimize(inputs=SolveInputs(
        state=state, forecast=ForecastSeries(
            prices=np.where(np.arange(96) < 32, 0.4, 2.2), outdoor_temps=np.full(96, -15.0), wind_speeds=np.zeros(96),
            precipitation=np.zeros(96), solar_radiation=np.zeros(96)),
        start_time=datetime(2026, 1, 15, 6, 0)))
    short = float(np.sum(np.maximum(0.0, cfg.min_temp - np.asarray(r.room_temp_trajectory[1:])))) * cfg.dt_hours
    need = _lim_vs._valve_draw_circuits(model, state, -15.0, 0.0, 0.0)[0][1]
    return round(short, 3), round(max(r.buffer_temp_trajectory), 2), round(max(r.dhw_temp_trajectory), 2), round(params.dhw_tank_setpoint, 2), round(need, 2)


# Restored from main (removed in 7b86f1bdf1 when R12-OWNER-COMBI-LAYERED replaced combi_store_limited).
# On a layered combi store the space layer heats above dhw_setpoint for 47.8 C radiators while DHW stays capped; null control uses one_store=False.
_lim_small_full = {limit: _lim_cold_full(limit, emitter_design_delta_t=45.0) for limit in (40.0, 45.0, 50.0)}
_lim_free_full = {limit: _lim_cold_full(limit, one_store=False, emitter_design_delta_t=45.0) for limit in _lim_small_full}
R.check(
    "small radiators that need 47.8 C water keep the rooms as warm on a layered combi store under a hot-water limit of 40, 45 or 50 C "
    "as on separate tanks, to 0.1 kelvin-hours a day under 0.66, 0.66 and 0.68, with the space layer charging above 45 C and no higher than "
    "they need or the limit while the hot-water layer stays within its setpoint",
    all(short < bound + 0.1 and short < _lim_free_full[limit][0] + 0.1 and 45.0 < buf_top <= max(limit, need) + 0.05
        and dhw_top <= dhw_sp + 0.05 and need > 45.0
        for (limit, (short, buf_top, dhw_top, dhw_sp, need)), bound in zip(_lim_small_full.items(), (0.66, 0.66, 0.68))),
    repr((_lim_small_full, _lim_free_full)),
)

_lim_drawn_tank = ThermalModel(ThermalParameters(**{**_aw_base, "dhw_legionella_temp": 60.0})).simulate_dhw_step(
    dhw_temp=59.5, dhw_power_thermal=12.0, hour_of_day=7.0, dt_hours=0.25, draw_power=4.0)
R.check("a separate tank's charge reaches the cycle's 60 C beside a draw of 4 kW in the same step", abs(_lim_drawn_tank - 60.0) < 1e-9, repr(_lim_drawn_tank))


def _lim_resumed(**house):
    """How far a combi store's walks taken up where each of thirty changes to its plans begins stand from the same walks made whole,
    the walks that took up a trail, and the share of steps they walked."""
    model = ThermalModel(ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "dhw_charge_below": 0.7, "combi_read_lower_probe": False,
                                             "max_electrical_power": 6.0, "heat_loss_coefficient": 0.15, **house}))
    start = ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                         dhw_temperature=40.0, buffer_tank_temperature=40.0, outdoor_temperature=5.0)
    weather = _lim_om.WeatherSeries(outdoor_temps=np.full(96, 5.0))
    rng, trail, off, walked = np.random.default_rng(1), _lim_tm.WalkTrail(), 0.0, []
    plans, taken_up = rng.uniform(0.0, 3.0, (2, 96)), trail.taken_up
    trail.taken_up = lambda *a: (lambda first: (walked.append(96 - first), first)[1])(taken_up(*a))
    for k in range(30):
        got, whole = model.simulate_trajectory_with_dhw(start, *plans, weather, trail=trail), model.simulate_trajectory_with_dhw(start, *plans, weather)
        off = max(off, *(float(np.max(np.abs(np.asarray(a, dtype=float) - np.asarray(b, dtype=float)))) for a, b in zip(got, whole) if b is not None))
        plans = plans.copy()
        plans[k % 2, rng.integers(96)] = rng.uniform(0.0, 3.0)
    return off, len(walked), sum(walked) / (30 * 96)


_lim_groups = tuple(ZoneGroupSpec(group_id=g, label=g) for g in ("a", "b"))
_lim_steps = {k: _lim_resumed(**house) for k, house in {
    "one zone": {}, "two zones": {"two_zone_enabled": True}, "two groups": {"two_zone_enabled": True, "zone_groups": _lim_groups},
    "a cycle due": {"dhw_legionella_temp": 60.0, "dhw_combi_legionella_force": True}, "derated": {"cop_partload_derate": 0.2}}.items()}
R.check(
    "a walk taken up at the first step its plans change equals the whole walk to the bit, in one zone, two, two groups, with a cycle due and with the pump derated, for well under all the steps",
    all(off == 0.0 and walks == 30 and share < 0.8 for off, walks, share in _lim_steps.values()), repr(_lim_steps))


R.section("Ledgered survivors, dhw seam: the window grammar's edges, a stored draw of zero and the wood advice")

from heatpump_optimizer import const as _sd_const  # noqa: E402
from heatpump_optimizer import dhw_draws as _sd_dd  # noqa: E402
from heatpump_optimizer import dhw_schedule as _sd_ds  # noqa: E402
from heatpump_optimizer import wood_fuel as _sd_wf  # noqa: E402


def _sd_try(fn, *args, **kw):
    """What ``fn`` answers; a refused spec's reason, or another error's name."""
    try:
        return fn(*args, **kw)
    except _sd_ds.DHWWindowError as err:
        return err.reason
    except Exception as err:  # noqa: BLE001 - its name is the reading
        return type(err).__name__


_sd_got = [_sd_try(_sd_ds.parse_windows, s) for s in (None, "", "06:00-08:00,,10:00-12:00", "06:00-08:00, 08:00-10:00", "22:00-00:00", "22:00-06:00")]
R.check("no spec and an empty one are no windows; an empty segment is skipped, touching windows join, a window to midnight is one",
        _sd_got == [[], [], [(6.0, 8.0), (10.0, 12.0)], [(6.0, 10.0)], [(22.0, 24.0)], [(0.0, 6.0), (22.0, 24.0)]], str(_sd_got))
_sd_got = [_sd_try(_sd_ds.parse_windows, s) for s in ("0600", "foo", "06:60-07:00", "weekdays", [("06:00", "07:00", "08:00")], [("06:00", "07:00")])]
R.check("each malformed spec is refused for its own reason, a triple in a list too; null: a pair is read",
        _sd_got == ["invalid_range", "invalid_range", "invalid_minute", "selector_without_range", "invalid_range", [(6.0, 7.0)]], str(_sd_got))
_sd_got = [_sd_try(_sd_ds.parse_weekly_windows, s) for s in (None, "", "Sa 06:00-07:00")]
R.check("a spec that is absent or empty names no weekdays; null: one with a day does",
        _sd_got == [None, None, [[]] * 5 + [[(6.0, 7.0)], []]], str(_sd_got))
_sd_got = [_sd_ds._parse_day_selector(t) for t in ("m o", "mo", "sa - mo")]
R.check("a day name broken by a space is no day; null: a whole one is, and a range may hold spaces", _sd_got == [[], [0], [0, 5, 6]], str(_sd_got))
R.check("a window reaching past the day's end stops at 24:00", _sd_ds._normalize([(20.0, 25.0)]) == [(20.0, 24.0)], str(_sd_ds._normalize([(20.0, 25.0)])))

_sd_day, _sd_over = [(6.0, 8.0)], [(9.0, 10.0)]
_sd_got = [_sd_try(_sd_ds.windows_for_day, None, d, _sd_day, day_overrides=[None, _sd_over]) for d in range(4)]
R.check("a weekday past a short override list keeps the schedule; null: one with an override takes it", _sd_got == [_sd_day, _sd_over, _sd_day, _sd_day], str(_sd_got))
_sd_got = _sd_try(_sd_ds.format_resolved_day_spec, None, _sd_day, [None, _sd_over])
R.check("a short override list still renders seven days",
        _sd_try(_sd_ds.parse_weekly_windows, _sd_got) == [_sd_day, _sd_over] + [_sd_day] * 5, str(_sd_got))
_sd_got = [_sd_ds.hour_in_windows(-1e-17, w) for w in ([(6.0, 24.0)], [(24.0, 24.0)], [(0.0, 6.0)])]
R.check("an hour a rounding below midnight reads as 24:00 and is in the window ending there", _sd_got == [True, True, False], str(_sd_got))
_sd_got = [_sd_ds.overlap_fraction(*a) for a in ((23.0, 25.0, [(0.0, 1.0)]), (0.0, 30.0, [(0.0, 24.0)]), (0.0, 1e-9, [(0.0, 24.0)]), (0.0, 1.0, [(0.0, 24.0)]))]
R.check("an interval over midnight counts the window after it, one of 30 h a day at most, and one of a nanohour none",
        _sd_got == [0.5, 0.8, 0.0, 1.0], str(_sd_got))
_sd_got = [_sd_ds.window_minutes(w) for w in ((6.0, 6.0), (6.0, 6.25), (23.0, 1.0))]
R.check("a window whose end is its start is measured round the clock", _sd_got == [1440.0, 15.0, 120.0], str(_sd_got))
_sd_got = [_sd_dd.window_label(12.0, [w]) for w in ((6.0, 6.0), (6.0, 7.0))]
R.check("and a draw at noon is booked to it; null: not to one that ended", _sd_got == ["06:00-06:00", ""], str(_sd_got))
_sd_got = _sd_dd.DrawStats.from_dict({"reservoirs": {"a": [0.0, 1.0, -1.0, float("nan")]}}).reservoirs
R.check("a stored window with no draw keeps its zero; null: a negative and an unreadable one are dropped", _sd_got == {"a": [0.0, 1.0]}, str(_sd_got))

_sd_got = [_sd_wf.wood_tank_soc_from_probes(t, 0.0, m) for t, m in ((1.0, 1e-9), (30.0, 60.0))]
R.check("a wood tank without a span has no charge; null: half of 60 K is 0.5", _sd_got == [None, 0.5], str(_sd_got))
_SD_WOOD = {
    _sd_const.CONF_WOOD_FURNACE_ENABLED: True, _sd_const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood", _sd_const.CONF_EXTERNAL_HEAT_ENABLED: True,
    _sd_const.CONF_WOOD_TYPE: "birch", _sd_const.CONF_WOOD_PACKING: "packed", _sd_const.CONF_WOOD_PRICE_SEK_M3: 950.0,
    _sd_const.CONF_WOOD_FURNACE_EFFICIENCY: 50.0,
}
_SD_NOW = datetime(2026, 1, 7, 12, 0, tzinfo=UTC)


def _sd_view(**changed):
    """(wood's price per kWh, the cheaper hours counted) of a two-step plan at 9 SEK/kWh, or the error raised."""
    view = _sd_try(_sd_wf.build_wood_fuel_view, {**_SD_WOOD, **changed}, prices=[9.0, 9.0], cops=[3.0, 3.0], runs=[True, True],
                   timestamps=[_SD_NOW, _SD_NOW + timedelta(hours=1)], forecast_kw=[])
    return view if isinstance(view, str) else (view["sek_per_kwh"], view["cheaper_hour_count"])


_sd_eff = _sd_const.CONF_WOOD_FURNACE_EFFICIENCY
_sd_got = [_sd_view(**{_sd_eff: e}) for e in (9.9, 10.0, 50.0, 95.0, 95.1)]
R.check("a furnace efficiency of 10 and of 95 % prices wood; null: one past either does not",
        [g[0] is not None for g in _sd_got] == [False, True, True, True, False] and _sd_got[2] == (1.0, 2), str(_sd_got))
_sd_got = _sd_view(**{_sd_const.CONF_WOOD_PRICE_SEK_M3: 0.0}), _sd_view(**{_sd_const.CONF_EXTERNAL_HEAT_ENABLED: False})
R.check("wood at no price has none, and a priced one not ready counts no cheaper hour", _sd_got == ((None, 0), (1.0, 0)), str(_sd_got))


def _sd_whatif(slots, eff=50.0):
    """The refusal of a wood what-if, or None."""
    got = _sd_try(_sd_wf.simulate_wood_slots, {"wood_slots": slots, _sd_eff: eff}, _SD_WOOD, 4, 0.5, _SD_NOW)
    return got if isinstance(got, str) else got[0]


_sd_got = [_sd_whatif(s) for s in (None, 5, "x", [], [{"start": _SD_NOW.isoformat(), "end": (_SD_NOW + timedelta(hours=1)).isoformat(), "liters": 40.0}])]
R.check("wood slots that are no list are refused as such; null: an empty list and one good slot are not",
        _sd_got == [_sd_wf.INVALID_WOOD_SLOTS] * 3 + [None, None], str(_sd_got))
_sd_got = [_sd_whatif([], e) for e in (9.9, 10.0, 95.0, 95.1)]
R.check("a what-if takes a furnace at 10 and at 95 %; null: past either it does not",
        _sd_got == [_sd_wf.WOOD_FUEL_NOT_READY, None, None, _sd_wf.WOOD_FUEL_NOT_READY], str(_sd_got))
_sd_got = [_sd_wf.detected_wood_slots([_SD_NOW + timedelta(hours=i) for i in range(n)], [1.0] * n) for n in (0, 1, 2)]
R.check("a two-step plan ends its last wood step an hour on; null: one step has no length to add",
        [[s["end"] for s in g] for g in _sd_got] == [[], [_SD_NOW.isoformat()], [(_SD_NOW + timedelta(hours=2)).isoformat()]], str(_sd_got))


def _sd_night(prices, soc, start=_SD_NOW, wood=1.0, stamps=None):
    """(action, when) of the night advice over hourly ``prices`` at a COP of 1, or the error raised."""
    got = _sd_try(_sd_wf.night_advice, now=start, prices=prices, timestamps=[start + timedelta(hours=i) for i in range(stamps or len(prices))],
                  cops=[1.0] * len(prices), wood_sek=wood, tank_soc=soc)
    return got if isinstance(got, str) else (got["action"], got["when"])


def _sd_when(hour, day=7):
    return "light", datetime(2026, 1, day, hour, 0, tzinfo=UTC).isoformat()


_SD_NONE = ("none", None)
_sd_eve, _sd_dawn = _SD_NOW + timedelta(hours=6), _SD_NOW + timedelta(hours=17)
_sd_got = [_sd_night(p, 0.1, s) for p, s in (([2.0], _sd_eve), ([2.0], _sd_eve - timedelta(hours=1)), ([2.0], _sd_dawn), ([2.0], _sd_dawn + timedelta(hours=1)),
                                             ([2.0, 3.0, 3.0], _sd_eve), ([1.0], _sd_eve))]
R.check("the night runs from 18:00 to before 06:00; it lights at the first of two equal best hours, and never for no gain",
        _sd_got == [_sd_when(18), _SD_NONE, _sd_when(5, 8), _SD_NONE, _sd_when(19), _SD_NONE], str(_sd_got))
_sd_got = [_sd_night([2.0], soc, _sd_eve) for soc in (0.39, 0.4)]
R.check("a tank at 40 % needs no fire; null: one below does", _sd_got == [_sd_when(18), _SD_NONE], str(_sd_got))
_sd_next = [2.0] * 12
_sd_got = [_sd_night(p, soc)[0] for p, soc in ((_sd_next + [0.5], 0.81), (_sd_next + [0.5], 0.8), ([0.5] * 12 + [2.0], 0.81), (_sd_next + [2.0], 0.81))]
R.check("a full tank skips when tomorrow's pump is cheaper than wood; null: at 80 %, or when only today's is, it does not",
        _sd_got == ["skip", "none", "none", "none"], str(_sd_got))
_sd_got = [_sd_night(_sd_next + [p], 0.9, wood=0.05)[0] for p in (0.0, -0.01)]
R.check("tomorrow's pump 0.05 cheaper skips nothing; null: 0.06 cheaper does", _sd_got == ["none", "skip"], str(_sd_got))
_sd_got = _sd_night([2.0, 2.0, 3.0], 0.1, _sd_eve, stamps=2)
R.check("a price past the last step time is not read", _sd_got == _sd_when(18), str(_sd_got))


R.section("D2-k3-14: a ceiling draw at the floor in force, or a store two samples contradict, is not the learned top")
from heatpump_optimizer import draw_range as _k3_dr  # noqa: E402
from plants import _t2_coord as _k3_coord  # noqa: E402

_K3_CAP = SimpleNamespace(plan_writes_power=lambda: False)
_K3_P = SimpleNamespace(min_electrical_power=1.5, max_electrical_power=6.0)
_K3_NOW = 1.7e9 + 900.0 * 20


def _k3_store(draws, t0_s=1.7e9):
    d = _k3_dr.DrawRange()
    for i, kw in enumerate(draws):
        d.observe_ceiling(kw, t0_s + 900.0 * i)
    return d


_k3_keyed = _k3_dr.DrawRange()
_k3_keyed.observe(3.0, 3.0, 1.0, 6.0)
_k3_floor = {
    "store_only": _k3_dr.at_running_floor(_k3_dr.DrawRange(), 1.5, 1.5),
    "store_only_top": _k3_dr.at_running_floor(_k3_dr.DrawRange(), 5.0, 1.5),
    "reconfigured": _k3_dr.at_running_floor(_k3_keyed, 1.5, 1.5),
    "keyed": _k3_dr.at_running_floor(_k3_keyed, 1.5, 1.0),
    "unset_min": _k3_dr.at_running_floor(_k3_dr.DrawRange(), 0.0, 0.0),
}
R.check(
    "D2-k3-14 seam (a): a store-only record and a window keyed to another range read the live "
    "configured minimum as the running floor; a 5.0 kW draw, a draw above the keyed window's "
    "floor and an unset minimum are not at it (null controls)",
    _k3_floor == {"store_only": True, "store_only_top": False, "reconfigured": True,
                  "keyed": False, "unset_min": False},
    f"{_k3_floor}",
)
_k3_rows = {
    name: (d.learned_max_kw(_K3_NOW), (b := _k3_dr.solve_band(d, _K3_P, _K3_CAP, _K3_NOW)).max_kw, b.reason)
    for name, d in {
        "censored_floor": _k3_store([1.5] * 8 + [5.0] * 4),
        "censored_partial": _k3_store([1.8] * 8 + [5.0] * 4),
        "censored_near": _k3_store([3.0] * 8 + [4.0] * 4),
        "uncensored": _k3_store([5.0] * 12),
        "one_spike": _k3_store([3.0] * 11 + [5.0]),
        "minority_low": _k3_store([1.5] * 4 + [5.0] * 8),
        "tolerance_edge": _k3_store([2.0] * 10 + [(1.0 + _k3_dr.AGREE_TOLERANCE) * 2.0] * 2),
        "lapsed": _k3_store([5.0] * 12, 1.7e9 - (_k3_dr.CEILING_LAPSE_DAYS + 1.0) * 86400.0),
        "awaiting": _k3_store([1.5] * 6 + [5.0] * 5),
    }.items()
}
R.check(
    "D2-k3-14 seams (b), (c): a store its own samples contradict learns no top and books the "
    "configured 6.0 kW, reason contradicted; null controls keep the median, lapsed reads lapsed, "
    "and eleven samples read awaiting_probe",
    _k3_rows == {
        "censored_floor": (None, 6.0, "contradicted"),
        "censored_partial": (None, 6.0, "contradicted"),
        "censored_near": (None, 6.0, "contradicted"),
        "uncensored": (5.0, 5.0, "measured_below_configured"),
        "one_spike": (3.0, 3.0, "measured_below_configured"),
        "minority_low": (5.0, 5.0, "measured_below_configured"),
        "tolerance_edge": (2.0, 2.0, "measured_below_configured"),
        "lapsed": (None, 6.0, "lapsed"),
        "awaiting": (None, 6.0, "awaiting_probe"),
    },
    f"{_k3_rows}",
)


def _k3_tops(low_kw):
    """The learned top of a full store by how many of its samples reached 5.0 kW."""
    n = _k3_dr.CEILING_MIN_SAMPLES
    return [_k3_store([low_kw] * (n - k) + [5.0] * k).learned_max_kw(_K3_NOW) for k in range(n + 1)]


_k3_domain = {low: _k3_tops(low) for low in (1.5, 1.8, 3.0)}
R.check(
    "D2-k3-14 domain: of twelve samples, two to six at the top refuse the store and seven or more learn "
    "the top; none or one learns the low draw, which a pump that small leaves too (the stated residue)",
    all(tops == [low] * 2 + [None] * 5 + [5.0] * 6 for low, tops in _k3_domain.items()),
    f"{_k3_domain}",
)
_k3_res = _k3_store([1.5] * 12)
_k3_released = [_k3_res.learned_max_kw(_K3_NOW)]
for _k3_kw in (1.5, 5.0, 5.0):
    _k3_res.observe(_k3_kw, 3.0, 1.0, 6.0, (55.0, 55.0))
    _k3_released.append(_k3_res.learned_max_kw(_K3_NOW))
R.check(
    "D2-k3-14 residue: the low top is dropped by the second ordinary ceiling-written interval that "
    "overdraws it, not by one at it or by the first",
    _k3_released == [1.5, 1.5, 1.5, None],
    f"{_k3_released}",
)


def _k3_cycle(drawn):
    c = _k3_coord()
    c._current_action = {"power": 6.0, "dhw_power": 0.0}
    c._record_accuracy()
    pend = c._pending_prediction
    pend["mode"] = "system_identification"
    pend["flow_command"] = SimpleNamespace(written_c=55.0, gate_c=20.0, ceiling_c=55.0)
    pend["when"] = pend["when"] - timedelta(minutes=30)
    c._measured_power = drawn
    c._record_accuracy()
    return [kw for kw, *_ in c._accuracy.draw.ceiling]


_k3_min = float(_k3_coord()._ctx._thermal_params.min_electrical_power)
_k3_cycles = {"floor": _k3_cycle(_k3_min), "top": _k3_cycle(5.0)}
R.check(
    "D2-k3-14 through the coordinator's cycle: a store-only record refuses an experiment draw at "
    "the live configured minimum, and stores a 5.0 kW one (null control)",
    _k3_min > 0.0 and _k3_cycles == {"floor": [], "top": [5.0]},
    f"min {_k3_min} {_k3_cycles}",
)

# --- R12: the disinfection cycle is held to its end ---------------------------
R.section("R12: the disinfection cycle is held to its end")
from heatpump_optimizer import boost as _r12_boost  # noqa: E402
from heatpump_optimizer import pump_arbiter as _r12_arb  # noqa: E402
from heatpump_optimizer.plan_step import plan_step_index as _r12_index  # noqa: E402
from heatpump_optimizer.running_cycle import SensorStep as _R12Step  # noqa: E402
from plants import _R9F13_NOW as _R12_NOW, _r9f13_make as _r12_make  # noqa: E402


def _r12_loop(name, *, slow, leaky, cold):
    """A closed loop on a one-state tank, the pump serving the arbiter's duty.

    Returns (hours from the boost's start to the credit or None, share of those
    minutes the pump made hot water, whether the plan booked space heating).
    """
    _dh_dt.freeze(_R12_NOW)
    _hass, _entry, coord = _r12_make("r12_" + name, {
        "dhw_enabled": True, "dhw_temp_entity": "sensor.tank", "dhw_free_disinfection_enabled": True})
    hass = coord.hass
    outdoor = -12.0 if cold else 14.0
    hass.states.set("sensor.outdoor", FakeState(str(outdoor)))
    hass.states.set("sensor.indoor", FakeState("20.0" if cold else "22.0"))
    for row in coord._weather_forecast:
        row["temperature"] = outdoor
    guard = coord._legionella
    seen = {"tank": 45.0, "hot": 0, "first": None, "space": False}

    async def run():
        hass.states.set("sensor.tank", FakeState("45.0"))
        guard.counted_from = _R12_NOW - timedelta(days=8)
        for minute in range(300):
            now = _R12_NOW + timedelta(minutes=minute)
            _dh_dt.freeze(now)
            hass.states.set("sensor.tank", FakeState(f"{seen['tank']:.1f}"))
            if minute % 28 == 0:
                await coord._async_update_data()
                seen["space"] = seen["space"] or max(coord._optimization_result.power_schedule) > 0.1
            else:
                await guard.async_sample()
            if guard.last_cycle is not None:
                return (minute - seen["first"]) / 60.0, seen["hot"] / max(minute - seen["first"], 1)
            duty = _r12_arb._step_duty(coord, coord.arbiter_inputs(), now)
            if guard.boost_active and seen["first"] is None:
                seen["first"] = minute
            on = duty in ("dhw", "both")
            if duty == "both":
                plan = coord._optimization_result
                i = _r12_index(plan, now)
                water, space = float(plan.dhw_power_schedule[i]), float(plan.power_schedule[i])
                on = (now.minute % 15) < 15 * water / max(water + space, 1e-6)
            rate = (15.0 if slow and seen["tank"] >= 50 else 40.0) / 60.0
            if on:
                seen["hot"] += 1
                seen["tank"] = min(63.0, seen["tank"] + rate)
            seen["tank"] -= (1.0 if leaky else 0.2) / 60.0
        return None, 0.0

    try:
        hours, share = _asyncio.run(run())
    finally:
        _dh_dt.freeze(None)
    return hours, share, seen["space"]


for _r12_name, _r12_row in (
    ("slow top, 1 K/h loss and space heating together", dict(slow=True, leaky=True, cold=True)),
    ("a slow top alone", dict(slow=True, leaky=False, cold=False)),
    ("1 K/h loss alone", dict(slow=False, leaky=True, cold=False)),
    ("space heating wanting the pump alone", dict(slow=False, leaky=False, cold=True)),
):
    _r12_hours, _r12_share, _r12_space = _r12_loop(_r12_name[:6].replace(" ", "_"), **_r12_row)
    R.check(
        f"R12: closed loop, {_r12_name}: the cycle is confirmed within 1.5 h and the pump stays on hot water",
        _r12_hours is not None and _r12_hours <= 1.5 and _r12_share >= 0.95
        and (_r12_space or not _r12_row["cold"]),
        f"hours={_r12_hours} hot_share={_r12_share:.2f} space={_r12_space}",
    )

_R12_T0 = datetime(2026, 3, 2, 12, 0, tzinfo=UTC)


class _R12Rig:

    def __init__(self, entry_id, hass=None, config=None):
        self.hass = hass or FakeHass()
        self.action = {"dhw_reason": _DH_LEG}
        self.why = None
        self.tank = 50.0
        #: The start of the grid of the plan in force, ``None`` for unknown.
        self.planned = None
        #: Whether the plan in force shows the cycle reached and held.
        self.shown = True
        self.params = ThermalParameters(dhw_enabled=True, dhw_legionella_enabled=True,
                                        dhw_legionella_temp=60.0, dhw_setpoint=52.0)
        self.service = _DhService()
        self.config = {"dhw_temp_entity": "sensor.tank", **(config or {})}
        self.guard = _dh_leg_mod.LegionellaGuard(
            self.hass, entry_id, lambda: self.params, self.config, action=lambda: {**self.action, "plan_start": self.planned, "cycle_shown": self.shown},
            disinfect=_dh_dis.DisinfectionSwitch(self.config, self.service, self.service.read_state),
            dhw_blocked=lambda: False, interrupted=lambda since: self.why, read_tank=lambda: self.tank)
        #: A sensor that has shown decimals; ``R12: a stall is judged by the sensor's own step`` drives the coarse ones.
        self.guard.sensor_step.observe(50.1)

    def at(self, hours, temp=None, reason=None):
        """One follow at ``hours`` from T0, the plan having moved on unless ``reason``."""
        _dh_dt.freeze(_R12_T0 + timedelta(hours=hours))
        self.action = {"dhw_reason": reason or "idle"}
        _asyncio.run(self.guard.async_track_cycle(temp))

    def start(self, temp=50.0):
        self.at(0.0, temp, _DH_LEG)
        return self

    def notice(self, issue="dhw_legionella_unreachable"):
        found = [i[2] for i in getattr(self.hass, "issues", []) if i[1] == issue]
        return found[0]["translation_key"] if found else None


def _r12_stale_plan():
    """Credit lands in a step the plan leaves idle; the same plan then says disinfection again."""
    rig = _R12Rig("r12_stale_plan")
    rig.guard.last_cycle = _R12_T0 - timedelta(hours=160)
    rig.planned = _R12_T0
    rig.start()
    rig.at(0.25, 56.0, _DH_LEG)
    _dh_dt.freeze(_R12_T0 + timedelta(hours=0.5))
    _asyncio.run(rig.guard.async_track(61.0))
    rig.at(0.5, 61.0)
    out = {"credited": (rig.guard.last_cycle, rig.guard.boost_active)}
    rig.at(0.75, 59.0, _DH_LEG)
    out["same plan"] = rig.guard.boost_active
    rig.at(13.0, 55.0)
    out["said"] = (rig.notice(), rig.notice("dhw_legionella_unverified"), rig.guard.attempt)
    rig.at(13.5, 55.0)
    for name, since in (("made before", _R12_T0 + timedelta(minutes=29)),
                        ("made at", _R12_T0 + timedelta(minutes=30)),
                        ("made after", _R12_T0 + timedelta(hours=14))):
        rig.planned = since
        rig.at(14.0, 50.0, _DH_LEG)
        out[name] = rig.guard.boost_active
        rig.guard.cycle = None
    return out


_r12_stale = _r12_stale_plan()
R.check(
    "R12: a cycle just credited is not opened again by the plan made before the credit",
    _r12_stale["credited"] == (_R12_T0 + timedelta(minutes=30), False)
    and not _r12_stale["same plan"] and _r12_stale["said"] == (None, None, None),
    f"{_r12_stale}",
)
R.check(
    "R12: a plan whose grid starts at the credit or later still opens the cycle",
    not _r12_stale["made before"] and _r12_stale["made at"] and _r12_stale["made after"],
    f"{_r12_stale}",
)


def _r12_causes():
    out = {}
    rig = _R12Rig("r12_bound").start(40.0)
    for h in range(1, 12):
        rig.at(h - 0.0, 40.0 + h * 1.2)
    rig.at(11.99, 53.5)
    out["held to the bound"] = rig.guard.holding
    rig.at(12.01, 56.5)
    out["bound"] = (rig.notice(), rig.guard.attempt is not None)
    rig = _R12Rig("r12_stopped").start()
    rig.at(0.5, 55.0)
    rig.at(1.25, 55.0)
    rig.at(2.0)
    out["stalled duty"] = (rig.guard.holding, rig.guard.cycle_duty)
    for h in range(3, 12):
        rig.at(float(h), 55.0)
    rig.at(11.5, 55.0)
    rig.at(12.01, 55.0)
    out["stopped"] = (rig.notice(), rig.guard.attempt is not None)
    rig = _R12Rig("r12_moved").start()
    rig.why = "cut_off"
    rig.at(0.5, 53.0)
    out["moved"] = (rig.notice(), rig.guard.attempt, rig.guard.boost_active)
    rig = _R12Rig("r12_hand").start()
    rig.why = "hand"
    rig.at(0.5, 53.0)
    out["hand"] = (rig.notice(), rig.guard.attempt is not None, rig.guard.refused)
    rig.why = None
    out["hand gone"] = rig.guard.refused
    rig = _R12Rig("r12_programme", config={_DH_ENTITY: _DH_SWITCH}).start()
    for state in ("on", "off"):
        rig.service.states[_DH_SWITCH] = state
        _asyncio.run(rig.guard.async_observe(53.0, _DhReader(rig.service)))
    rig.at(12.01, 53.0)
    out["programme_off"] = (rig.notice(), rig.service.calls)
    return out


try:
    _r12_c = _r12_causes()
finally:
    _dh_dt.freeze(None)
_R12_KEY = "dhw_legionella_unreachable_"
for _r12_name, _r12_want in (
    ("held to the bound", True),
    ("bound", (_R12_KEY + "bound", True)),
    ("stalled duty", (False, None)),
    ("stopped", (_R12_KEY + "stopped", True)),
    ("moved", (_R12_KEY + "moved", None, False)),
    ("hand", (None, True, True)),
    ("hand gone", False),
    ("programme_off", (_R12_KEY + "programme_off", [])),
):
    R.check(f"R12: closing cause, {_r12_name}", _r12_c[_r12_name] == _r12_want, f"{_r12_c[_r12_name]}")


def _r12_restart(after_h):
    hass = FakeHass()
    first = _R12Rig(f"r12_restart_{after_h}", hass, {"dhw_free_disinfection_enabled": True})
    _dh_dt.freeze(_R12_T0)
    _asyncio.run(first.guard.async_load())
    first.start()
    for minute in range(10, 21):
        _dh_dt.freeze(_R12_T0 + timedelta(minutes=minute))
        first.tank = 59.8
        _asyncio.run(first.guard.async_sample())
    _dh_dt.freeze(_R12_T0 + timedelta(hours=after_h))
    second = _R12Rig(f"r12_restart_{after_h}", hass, first.config)
    _asyncio.run(second.guard.async_load())
    return second.guard.boost_active, second.guard.holding, second.guard.boost_peak, second.guard.hold_minutes


try:
    _r12_in, _r12_out = _r12_restart(0.5), _r12_restart(13.0)
finally:
    _dh_dt.freeze(None)
R.check("R12: a restart mid-hold resumes the boost at once from the stored opening peak, its hold starting over",
        _r12_in == (True, True, 50.0, 0.0), f"{_r12_in}")
R.check("R12: a restart past the bound drops the boost",
        _r12_out[:3] == (False, False, None), f"{_r12_out}")


def _r12_interrupts():
    _dh_dt.freeze(_R12_T0)
    coord = _dh_coord()
    held = _r12_boost.held_for(coord)
    signals = PumpSignals()
    begun = _R12_T0 - timedelta(minutes=5)

    def why(action=None, pump=signals):
        return _dh_leg_mod.cycle_interrupt(
            begun, coord._mode, coord.entry, _r12_boost.held_for(coord), action or {}, pump,
            coord.effective_config.quiet_off_windows)

    out = {"none": why()}
    out["manual plan without hot water"] = why({"dhw_reason": "manual_plan", "dhw_power": 0.0})
    out["manual plan with hot water"] = why({"dhw_reason": "manual_plan", "dhw_power": 1.0})
    out["pump mode makes no hot water"] = why(pump=_dh_a.__class__(mode=_dh_pm.ModeCapability(
        key="heating", label="Heating", space_heat=True, dhw=False), mode_observed=True, mode_owned=False))
    held.blocked["dhw"] = _R12_T0 + timedelta(hours=1)
    held.block_length["dhw"] = timedelta(hours=1)
    out["block set after the start"] = why()
    held.block_length["dhw"] = timedelta(hours=2)
    out["block set before the start"] = why()
    held.blocked.clear()
    real = _dh_leg_mod.fault_hold.held
    _dh_leg_mod.fault_hold.held = lambda entry: True
    try:
        out["fault hold"] = why()
    finally:
        _dh_leg_mod.fault_hold.held = real
    for key, name in (("quiet_off_windows", "off window"), ("quiet_silent_windows", "silent window")):
        with_config(coord, {key: "00:00-23:45"})
        out[name] = why()
        with_config(coord, {key: ""})
    coord._mode = "comfort"
    out["comfort mode"] = why()
    return out


try:
    _r12_i = _r12_interrupts()
finally:
    _dh_dt.freeze(None)
R.check(
    "R12: each interrupt of a cycle, and the ones that are none",
    _r12_i == {
        "none": None, "manual plan without hot water": "hand", "manual plan with hot water": None,
        "pump mode makes no hot water": "cut_off", "block set after the start": "hand",
        "block set before the start": None, "fault hold": "cut_off", "off window": "cut_off",
        "silent window": None, "comfort mode": "hand"},
    f"{_r12_i}",
)


def _r12_steps(readings):
    step = _R12Step()
    for value in readings:
        step.observe(value)
    return step.step_c, step.coarsest_c


_r12_true = [54.2, 55.7, 56.9, 58.4]
_r12_s = (_r12_steps([round(t) for t in _r12_true]), _r12_steps([int(t) for t in _r12_true]),
          _r12_steps([round(2 * t) / 2 for t in _r12_true]), _r12_steps(_r12_true), _r12_steps([54.0, 55.0, 54.0]), _r12_steps([]))
R.check("R12: a sensor of whole or half degrees has that step once three readings differ, and until then may have it; one with "
        "decimals has none", _r12_s == ((1.0, 1.0), (1.0, 1.0), (0.5, 0.5), (0.0, 0.0), (0.0, 1.0), (0.0, 1.0)), f"{_r12_s}")
_r12_head = []
for _r12_free, _r12_shown in ((True, (55.0, 56.0, 57.0)), (False, (55.0, 56.0, 57.0)), (True, (55.0, 55.5, 56.0))):
    _r12_rig = _R12Rig(f"r12_head_{_r12_free}_{_r12_shown[1]}", config={"dhw_free_disinfection_enabled": _r12_free})
    _r12_rig.guard.sensor_step = _R12Step()
    for _r12_v in _r12_shown:
        _r12_rig.tank = _r12_v
        _asyncio.run(_r12_rig.guard.async_sample())
    _r12_head.append(_dh_replace(_r12_rig.params, dhw_cycle_headroom_c=_r12_rig.guard.headroom_c).dhw_cycle_temp)
R.check("R12: free disinfection aims a cycle one step above the target on a whole-degree sensor, and on no finer one",
        _r12_head == [61.0, 60.0, 60.0], f"{_r12_head}")


def _r12_load(record, entry_id):
    rig = _R12Rig(entry_id)
    if record is not None:
        _asyncio.run(rig.guard.store.async_save(record))
    _asyncio.run(rig.guard.async_load())
    return rig.guard


_dh_dt.freeze(_R12_T0)
try:
    _r12_old = (_R12_T0 - timedelta(days=3)).isoformat()
    _r12_new = _r12_load(None, "r12_fresh")
    _r12_legacy = _r12_load({"last_cycle": _r12_old}, "r12_legacy")
    _r12_conf = _r12_load({"last_cycle": _r12_old, "confirmed": True}, "r12_confirmed")
finally:
    _dh_dt.freeze(None)
R.check("R12: a fresh install counts from now and confirms nothing",
        _r12_new.last_cycle is None and _r12_new.counted_from == _R12_T0, f"{_r12_new.last_cycle} {_r12_new.counted_from}")
R.check("R12: a record without confirmation is where the countdown runs from, not a completion; a confirmed one is",
        _r12_legacy.last_cycle is None and _r12_legacy.anchor.isoformat() == _r12_old
        and _r12_conf.last_cycle.isoformat() == _r12_old, f"{_r12_legacy.last_cycle} {_r12_conf.last_cycle}")


def _r12_overdue():
    hass, calls = FakeHass(), []
    ir = _dh_leg_mod.ir
    real = ir.async_create_issue, ir.async_delete_issue
    ir.async_create_issue = lambda h, d, i, **k: calls.append(("raise", k["translation_key"]))
    ir.async_delete_issue = lambda h, d, i: calls.append(("clear", i))

    def check(guard, days):
        calls.clear()
        _dh_dt.freeze(_R12_T0 + timedelta(days=days))
        _asyncio.run(guard.async_observe(None, _DhReader(_DhService())))
        return [c[0] for c in calls if "overdue" in c[1]], [c[1] for c in calls if "overdue" in c[1]]

    try:
        first = _R12Rig("r12_overdue", hass).guard
        _dh_dt.freeze(_R12_T0)
        _asyncio.run(first.async_load())
        one = check(first, 8)
        second = _R12Rig("r12_overdue", hass).guard
        _asyncio.run(second.async_load())
        restart = check(second, 8.5)
        again = check(second, 15)
    finally:
        ir.async_create_issue, ir.async_delete_issue = real
        _dh_dt.freeze(None)
    return one, restart, again


_r12_o = _r12_overdue()
R.check("R12: the overdue notice says never confirmed, is not cleared by a restart, and returns after a further interval",
        _r12_o[0][0] == ["clear", "raise"] and _r12_o[0][1][1] == "dhw_legionella_overdue_never"
        and _r12_o[1][0] == ["raise"] and _r12_o[2][0] == ["clear", "raise"], f"{_r12_o}")


def _r12_arbiter():
    _dh_dt.freeze(_R12_T0)
    coord = _dh_coord()
    now = _R12_T0
    held = _r12_boost.held_for(coord)
    inp = _dh_replace(coord.arbiter_inputs(), cycle_duty="dhw")
    out = [_r12_arb._planned_duty(coord, inp, now), _r12_arb.step_supply(inp, held, now)]
    held.until["space"] = now + timedelta(hours=1)
    out.append(_r12_arb._planned_duty(coord, inp, now))
    due = SimpleNamespace(data={"dhw_legionella_due_in_hours": 1.0})
    snap = SimpleNamespace(disinfecting=False, state=None, params=None)
    out.append(_r12_boost._dhw_floor(due, snap, now))
    out.append(_r12_boost._dhw_floor(due, SimpleNamespace(cycle_refused=True, **vars(snap)), now))
    return out


try:
    _r12_a = _r12_arbiter()
finally:
    _dh_dt.freeze(None)
R.check("R12: a held cycle is the duty on a stale plan, shares with a space boost, and a refused one releases no block",
        _r12_a == ["dhw", True, "both", _r12_boost.RELEASE_LEGIONELLA, None], f"{_r12_a}")


def _r12_watch():
    rig = _R12Rig("r12_watch")
    ticks, followed, refreshed = [], [], []
    real = _dh_leg_mod.async_track_time_interval
    _dh_leg_mod.async_track_time_interval = lambda hass, tick, every: ticks.append(tick) or (lambda: None)

    async def refresh():
        refreshed.append(True)

    async def run():
        lock = _asyncio.Lock()
        _dh_leg_mod.watch_tank(rig.hass, FakeEntry(), rig.guard, lambda: lock, refresh)
        await rig.guard.async_track_cycle(50.0)
        await ticks[0](None)
        rig.why = "cut_off"
        await ticks[0](None)
        followed.append(rig.guard.boost_active)

    try:
        _dh_dt.freeze(_R12_T0)
        _asyncio.run(run())
    finally:
        _dh_leg_mod.async_track_time_interval = real
        _dh_dt.freeze(None)
    return len(ticks), followed, len(refreshed)


_r12_w = _r12_watch()
R.check("R12: the minute reading follows a cycle that stopped being held and asks one refresh",
        _r12_w == (1, [False], 1), f"{_r12_w}")

from heatpump_optimizer import dhw_charges as _r12_dc  # noqa: E402
from heatpump_optimizer import tank_memory as _r12_mem  # noqa: E402


def _r12_say(ask, args):
    _dh_dt.freeze(_R12_T0)
    try:
        got = ask(*args)
        return _asyncio.run(got) if _asyncio.iscoroutine(got) else got
    except Exception as err:  # noqa: BLE001 - a mutant that raises reads otherwise
        return type(err).__name__
    finally:
        _dh_dt.freeze(None)


def _r12_table(name, ask, *rows):
    wrong = [(args, got, want) for args, want in rows
             for got in (_r12_say(ask, args),) if repr(got) != repr(want)]
    R.check(name, not wrong, repr(wrong)[:600])


def _r12_h(hours):
    return _R12_T0 + timedelta(hours=hours)


def _r12_step_of(*readings):
    step = _R12Step()
    for value in readings:
        step.observe(value)
    return step.step_c


_r12_table("R12: one whole reading is not a whole-degree sensor", lambda: _r12_step_of(54.0), ((), 0.0))


def _r12_place(p_dhw_run, hours_since, cheap):
    """The step of a cycle for a tank at 45 °C, the interval 168 h and one step cheap."""
    params = ThermalParameters(dhw_enabled=True, dhw_legionella_enabled=True, dhw_legionella_temp=60.0)
    horizon = SimpleNamespace(initial_state=ThermalState(dhw_temperature=45.0, dhw_hours_since_legionella=hours_since),
                              n_steps=96, dt=0.25, outdoor_temps=np.zeros(96), humidity=None)
    return _sc_planner()._dhw_legionella_due(
        horizon, params=params, hours_mod=np.arange(96) * 0.25, draw_rates=np.zeros(96),
        ready_temps=np.zeros(96), p_dhw_run=p_dhw_run, dhw_prices=np.where(np.arange(96) == cheap, 0.1, 2.0))


_r12_at = _r12_place(3.0, 200.0, 0)[2]
_r12_table(
    "R12: a due cycle is placed from the step the tank can be there by to its deadline; where no step can, at the first step",
    lambda *a: _r12_place(*a)[::2],
    ((3.0, 200.0, 90), (True, _r12_at)), ((3.0, 168.0 - 10.0, 30), (True, 30)), ((3.0, 168.0 - 10.0, 50), (True, _r12_at)),
    ((0.05, 200.0, 90), (True, 0)), ((0.05, 168.0 - 10.0, 30), (True, 0)),
)

_r12_table(
    "R12: a plan shows a cycle where its tank ends a step within the credit's margin; where the tank starts is no cycle",
    lambda *ends: _r12_dc.shows_a_cycle([60.0, *ends], 60.0),
    ((55.0, 59.5, 58.0), True), ((55.0, 59.4, 58.0), False), ((), False),
)


def _r12_guard(**over):
    rig = _R12Rig(f"r12_rows_{next(_dh_ids)}", config={"dhw_free_disinfection_enabled": False, **over})
    return rig, rig.guard


async def _r12_stored(guard):
    return await guard.store.async_load()


def _r12_expired(second, hour, programme=False):
    """The notice of a boost that reads 50 °C, then ``second`` at ``hour``, and runs to its bound."""
    rig, guard = _r12_guard(**({_DH_ENTITY: _DH_SWITCH} if programme else {}))
    guard.counted_from = _R12_T0 - timedelta(days=8)
    if programme:
        rig.service.states[_DH_SWITCH] = "on"
        _asyncio.run(guard.async_observe(None, _DhReader(rig.service)))
    # The tank climbs 1.2 K an hour up to 50 °C an hour before ``hour``, so no stall comes earlier.
    before = [hour - k for k in range(12, 1, -1) if hour - k > 0]
    rig.start(50.0 - 1.2 * (len(before) + 1))
    if programme:
        _asyncio.run(guard.async_observe(None, _DhReader(rig.service)))
    for k, h in enumerate(before):
        rig.at(h, 50.0 - 1.2 * (len(before) - k))
    rig.at(hour - 1.0, 50.0)
    rig.at(hour, second)
    rig.at(DHW_LEGIONELLA_BOOST_MAX_HOURS, second)
    return rig.notice()


_r12_table(
    "R12: at its bound a boost whose tank climbed less than 1.0 K within the hour stopped, else ran out of time",
    _r12_expired,
    ((51.0, 11.5), _R12_KEY + "bound"), ((50.9, 11.5), _R12_KEY + "stopped"), ((53.0, 11.0), _R12_KEY + "stopped"),
    ((53.0, 11.0 + 1 / 60), _R12_KEY + "bound"), ((53.0, 11.5, True), _R12_KEY + "bound"),
)


async def _r12_boost_run(what):
    rig, guard = _r12_guard()
    guard.counted_from = _R12_T0 - timedelta(days=8)
    rig.action = {"dhw_reason": _DH_LEG}
    await guard.async_track_cycle(50.0)
    if what == "opened":
        return "cycle_started" in ((await _r12_stored(guard)) or {})
    if what in ("holding at the bound", "closed at the bound"):
        _dh_dt.freeze(_r12_h(DHW_LEGIONELLA_BOOST_MAX_HOURS))
        if what == "holding at the bound":
            return guard.holding
        said = []
        handler = _dh_logging.Handler()
        handler.emit = lambda record: said.append("has run for" in record.getMessage())
        _dh_leg_mod._LOGGER.addHandler(handler)
        try:
            await guard.async_track_cycle(50.0)
        finally:
            _dh_leg_mod._LOGGER.removeHandler(handler)
        return guard.boost_active, any(said)
    rig.why = "cut_off" if what == "cut off" else "hand"
    await guard.async_track_cycle(50.0)
    if what == "cut off":
        return guard.switch_latched
    rig.why = None
    await guard.async_track_cycle(50.0)
    return guard.boost_active


_r12_table("R12: an opened boost is stored, ends exactly at its bound and says so, a cut-off does not latch and a "
           "passed hand interrupt lets the next command open", _r12_boost_run,
           (("opened",), True), (("holding at the bound",), False), (("closed at the bound",), (False, True)),
           (("cut off",), False), (("hand gone",), True))


async def _r12_tick(what):
    if what == "no probe":
        rig, guard = _r12_guard(dhw_temp_entity="")
        ticks = []
        real = _dh_leg_mod.async_track_time_interval
        _dh_leg_mod.async_track_time_interval = lambda hass, tick, every: ticks.append(tick) or (lambda: None)
        try:
            _dh_leg_mod.watch_tank(rig.hass, FakeEntry(), guard, _asyncio.Lock, None)
        finally:
            _dh_leg_mod.async_track_time_interval = real
        return len(ticks)
    rig, guard = _r12_guard()
    if what == "idle duty":
        return guard.cycle_duty
    if what == "silent probe":
        rig.tank = None
        return await guard.async_sample()
    if what == "steps":
        guard.sensor_step = _R12Step()
        for value in (55.0, 56.0, 57.0):
            await guard.async_observe(value, _DhReader(_DhService()))
        return guard.sensor_step.step_c


_r12_table("R12: the reading between solves: none without a probe, a silent one does nothing, and an idle guard asks no duty",
           _r12_tick,
           (("no probe",), 0), (("idle duty",), None), (("silent probe",), None), (("steps",), 1.0))


def _r12_deadline(days_ago):
    guard = _r12_guard()[1]
    guard.counted_from = None if days_ago is None else _R12_T0 - timedelta(days=days_ago)
    return guard.deadline()


_r12_table("R12: the next cycle is due one interval after the anchor, and none before the countdown starts",
           _r12_deadline, ((None,), None), ((1,), _R12_T0 + timedelta(days=6)))


def _r12_periods(interval):
    rig, guard = _r12_guard()
    rig.params = _dh_replace(rig.params, dhw_legionella_interval_days=interval)
    guard.counted_from = _R12_T0 - timedelta(days=3)

    async def run():
        await guard.async_observe(None, _DhReader(rig.service))
        return (await _r12_stored(guard) or {}).get("overdue_periods")

    return run()


_r12_table("R12: the stored overdue count is whole intervals of at least a day",
           _r12_periods, ((0.5,), 3), ((7.0,), None))


async def _r12_reload(record):
    guard = _r12_guard()[1]
    await guard.store.async_save(record)
    await guard.async_load()
    return (guard.boost_active, guard.attempt is not None, guard.attempt_peak)


def _r12_iso(hours):
    return _r12_h(hours).isoformat()


_r12_table(
    "R12: a stored attempt and its peak come back, and a boost resumes from its start to its bound",
    _r12_reload,
    (({"last_attempt": _r12_iso(-1), "last_attempt_peak": 55.0},), (False, True, 55.0)),
    (({"cycle_started": _r12_iso(0)},), (True, False, None)),
    (({"cycle_started": _r12_iso(-DHW_LEGIONELLA_BOOST_MAX_HOURS)},), (False, False, None)),
)


async def _r12_round_trip(what):
    hass = FakeHass()
    entry = f"r12_trip_{next(_dh_ids)}"
    control = _DH_CFG if what == "owned" else {}
    first = _R12Rig(entry, hass, control)
    first.guard.counted_from = _R12_T0 - timedelta(days=8)
    if what == "credit":
        first.tank = 60.0
        await first.guard.async_sample()
    else:
        first.action = {"dhw_reason": _DH_LEG}
        await first.guard.async_track_cycle(50.0)
    if what == "expired":
        _dh_dt.freeze(_r12_h(DHW_LEGIONELLA_BOOST_MAX_HOURS))
        await first.guard.async_track_cycle(55.0)
    second = _R12Rig(entry, hass, control).guard
    await second.async_load()
    if what == "credit":
        return second.last_cycle == _R12_T0
    if what == "owned":
        return second.disinfect.owned
    return second.attempt == _r12_h(DHW_LEGIONELLA_BOOST_MAX_HOURS), second.attempt_peak, second.switch_latched


_r12_table("R12: a restart keeps the credit, the switch it owns, and an attempt with its peak and latch",
           _r12_round_trip, (("credit",), True), (("owned",), [_DH_SWITCH]), (("expired",), (True, 55.0, True)))


def _r12_twice(first, second, start):
    """(hour, peak) of the attempt after two boosts run to their bound, the second begun at ``start``."""
    rig, guard = _r12_guard()
    guard.counted_from = _R12_T0 - timedelta(days=8)
    for begun, temp in ((0, first), (start, second)):
        rig.at(begun - 0.5, temp)
        rig.at(begun, temp, _DH_LEG)
        rig.at(begun + DHW_LEGIONELLA_BOOST_MAX_HOURS, temp)
    return (guard.attempt - _R12_T0).total_seconds() / 3600.0, guard.attempt_peak


_r12_table("R12: a boost reopened inside a day of an attempt is that attempt and keeps the higher peak",
           _r12_twice, ((50.0, 55.0, 13), (12.0, 55.0)), ((50.0, 45.0, 13), (12.0, 50.0)),
           ((50.0, 55.0, 24), (36.0, 55.0)))


def _r12_close(peak, why="cut_off", probe=True, free=False, step_c=None, max_outlet_c=None, shown=True):
    """(attempted, stalled, the notice, the unverified notice) after one boost ends uncredited."""
    extra = {} if probe else {"dhw_temp_entity": ""}
    if max_outlet_c is not None:
        extra["heat_pump_max_outlet_temp"] = max_outlet_c
    rig, guard = _r12_guard(dhw_free_disinfection_enabled=free, **extra)
    if max_outlet_c is not None:
        rig.params = _dh_replace(rig.params, pump_max_outlet_c=max_outlet_c)
    guard.counted_from = _R12_T0 - timedelta(days=8)
    rig.shown = shown
    if step_c is not None:
        # Fresh sensor step matching the requested resolution (no 50.1 decimal observation).
        guard.sensor_step = _dh_leg_mod.SensorStep()
        for v in (50.0, 52.0, 52.0 + step_c):
            guard.sensor_step.observe(v)
    rig.start(peak)
    if why == "cut_off":
        rig.why = why
        rig.at(0.5, peak)
    elif why == "stopped":
        wait_h = 1.0 * (1.0 + (step_c or 0.0)) + 0.01
        t = 0.5
        while t < 0.5 + wait_h:
            rig.at(t, peak)
            t += 0.5
        rig.at(0.5 + wait_h, peak)
    else:
        rig.at(DHW_LEGIONELLA_BOOST_MAX_HOURS if probe else 0.5, peak)
    return guard.attempt is not None, guard.attempt_stalled, rig.notice(), rig.notice("dhw_legionella_unverified")


# Previously pinned 1.0 K unconditionally; with free disinfection the credit requires
# target - CREDIT_HOLD_MARGIN_K (0.5 K), so a store stopping between 59.0 and 59.5 C
# was neither credited nor marked short, missing its stall notice and retrying daily.
_r12_table(
    "R12: a boost is short when it misses the credit margin in force (1.0 K instant, 0.5 K free), "
    "a silent probe claims nothing and no probe is unverified",
    _r12_close,
    ((58.9,), (False, False, _R12_KEY + "moved", None)),
    ((59.0,), (False, False, None, None)),
    ((59.0, "bound"), (True, False, None, None)),
    ((None, "bound"), (True, False, None, None)),
    ((55.0, "bound", False), (True, False, None, "dhw_legionella_unverified")),
    ((59.0, "cut_off", True, True), (False, False, _R12_KEY + "moved", None)),
    ((59.2, "cut_off", True, True), (False, False, _R12_KEY + "moved", None)),
    ((59.4, "cut_off", True, True), (False, False, _R12_KEY + "moved", None)),
    ((59.5, "cut_off", True, True), (False, False, None, None)),
    ((59.0, "stopped", True, True), (True, True, _R12_KEY + "stopped", None)),
    ((59.2, "stopped", True, True), (True, True, _R12_KEY + "stopped", None)),
    ((59.4, "stopped", True, True), (True, True, _R12_KEY + "stopped", None)),
    ((59.5, "bound", True, True), (True, False, None, None)),
    # Whole-degree sensor reading 59 C (e.g. store at 58.9, 59.2 or 59.4 C) and half-degree sensor reading 59.0 C.
    ((59.0, "stopped", True, True, 1.0), (True, True, _R12_KEY + "stopped", None)),
    ((59.0, "stopped", True, True, 0.5), (True, True, _R12_KEY + "stopped", None)),
    ((59.5, "bound", True, True, 0.5), (True, False, None, None)),
)


def _r12_max_outlet_week(setting_c, free=True, shown=False):
    """(attempts in 7 days, translation_key, reached placeholder, max_outlet placeholder) with setting_c configured."""
    rig, guard = _r12_guard(dhw_free_disinfection_enabled=free, heat_pump_max_outlet_temp=setting_c)
    rig.params = _dh_replace(rig.params, pump_max_outlet_c=setting_c)
    guard.last_cycle = _R12_T0 - timedelta(days=8)
    rig.shown = shown
    attempts, last_a = 0, None
    # Step through 7 days (168 h): whenever the cycle is due (hours_since >= 168), open and close one attempt.
    for h in range(0, 168, 1):
        _dh_dt.freeze(_R12_T0 + timedelta(hours=h))
        since = guard.hours_since()
        if since is not None and since >= 168.0:
            rig.at(float(h), 53.0, _DH_LEG)
            rig.at(float(h) + 0.5, 53.0, "idle")
            if guard.boost_active:
                rig.at(float(h) + DHW_LEGIONELLA_BOOST_MAX_HOURS, 53.0, "idle")
        if guard.attempt is not None and guard.attempt != last_a:
            attempts, last_a = attempts + 1, guard.attempt
    found = [i[2] for i in getattr(rig.hass, "issues", []) if i[1] == "dhw_legionella_unreachable"]
    if not found:
        return attempts, None, None, None
    ph = found[-1]["translation_placeholders"]
    return attempts, found[-1]["translation_key"], ph.get("reached"), ph.get("max_outlet")


_r12_table(
    "R12: heat_pump_max_outlet_temp below the credit threshold allows one attempt per interval and names reached and setting",
    _r12_max_outlet_week,
    ((57.0, True, False), (1, _R12_KEY + "max_outlet", "53.0", "57")),
    ((57.0, False, False), (1, _R12_KEY + "max_outlet", "53.0", "57")),
    ((57.0, True, True), (1, _R12_KEY + "max_outlet", "53.0", "57")),
    ((59.4, True, False), (1, _R12_KEY + "max_outlet", "53.0", "59.4")),
    ((59.5, True, False), (7, "dhw_legionella_unreachable", "53.0", None)),
    ((60.0, True, False), (7, "dhw_legionella_unreachable", "53.0", None)),
)
_r12_table(
    "R12: a cut-off cycle under heat_pump_max_outlet_temp still records no attempt",
    _r12_close,
    ((53.0, "cut_off", True, True, None, 57.0, False), (False, False, _R12_KEY + "moved", None)),
)


def _r12_max_outlet_combo(kind):
    """(attempted, stalled, notice) with heat_pump_max_outlet_temp=57.0 paired with ``kind``."""
    extra = {"heat_pump_max_outlet_temp": 57.0}
    if kind == "programme_off":
        extra[_DH_ENTITY] = _DH_SWITCH
    elif kind in ("programme_control_held", "programme_control_held_stopped", "programme_control_to_observe"):
        extra.update({_DH_ENTITY: _DH_SWITCH, "dhw_disinfection_mode": "control"})
    elif kind == "wood_coil":
        extra.update({"dhw_wood_coil_enabled": True, "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wood"})
    elif kind == "immersion_booster":
        extra.update({"heat_pump_dhw_booster_entity": "binary_sensor.boost", "immersion_feedback_enabled": True})
    elif kind == "combi_store":
        extra.update({"combi_store": "layered", "buffer_tank_volume": 300.0})
    rig, guard = _r12_guard(dhw_free_disinfection_enabled=True, **extra)
    rig.params = _dh_replace(rig.params, pump_max_outlet_c=57.0)
    guard.counted_from = _R12_T0 - timedelta(days=8)
    rig.shown = kind in ("programme_off", "programme_control_held_stopped")
    if kind == "off_step":
        guard.off_step.signature = (60.0, 58.0, 2.0, 58.0, 60.0)
    if kind == "programme_off":
        rig.start(50.0)
        for state in ("on", "off"):
            rig.service.states[_DH_SWITCH] = state
            _asyncio.run(guard.async_observe(53.0, _DhReader(rig.service)))
        rig.at(0.5, 53.0)
        rig.at(1.5, 53.0)
    elif kind in ("programme_control_held", "programme_control_held_stopped", "programme_control_to_observe"):
        rig.service.states[_DH_SWITCH] = "on"
        rig.start(50.0)
        if kind == "programme_control_to_observe":
            rig.config["dhw_disinfection_mode"] = "observe"
            rig.at(0.5, 53.0)
        elif kind == "programme_control_held_stopped":
            rig.at(0.5, 53.0)
            rig.at(1.5, 53.0)
        else:
            rig.at(0.5, 53.0)
    else:
        rig.start(53.0)
        rig.at(0.5, 53.0)
    return guard.attempt is not None, guard.attempt_stalled, rig.notice()


_r12_table(
    "R12: heat_pump_max_outlet_temp paired with programme switch, secondary sources, combi store, and off_step",
    _r12_max_outlet_combo,
    (("programme_off",), (True, False, _R12_KEY + "programme_off")),
    (("programme_control_held",), (True, False, "dhw_legionella_unreachable")),
    (("programme_control_to_observe",), (True, True, _R12_KEY + "max_outlet")),
    (("programme_control_held_stopped",), (True, True, _R12_KEY + "stopped")),
    (("wood_coil",), (True, True, _R12_KEY + "max_outlet")),
    (("immersion_booster",), (True, True, _R12_KEY + "max_outlet")),
    (("combi_store",), (True, True, _R12_KEY + "max_outlet")),
    (("off_step",), (True, True, None)),
)


def _r12_ceiling(dhw, setpoint, again=False):
    rig, guard = _r12_guard()
    rig.params = _dh_replace(rig.params, dhw_enabled=dhw, dhw_setpoint=setpoint)
    for _ in range(2 if again else 1):
        getattr(rig.hass, "issues", []).clear()
        _asyncio.run(guard.async_observe(None, _DhReader(rig.service)))
    return sum(1 for i in getattr(rig.hass, "issues", []) if i[1] == "dhw_legionella_above_setpoint")


_r12_table("R12: the charge-limit notice: only with hot water on and the cycle above the set-point, and once",
           _r12_ceiling, ((True, 52.0), 1), ((False, 52.0), 0), ((True, 60.0), 0), ((True, 52.0, True), 0))


def _r12_supply():
    coord = _dh_coord()
    inp = _dh_replace(coord.arbiter_inputs(), cycle_duty=None)
    return _r12_arb.step_supply(inp, _r12_boost.held_for(coord), _R12_T0)


_r12_table("R12: with no held cycle and no plan the supply is nobody's", _r12_supply, ((), None))


def _r12_kept(seconds):
    hass = FakeHass()
    memory = _r12_mem.TankMemory(hass, f"r12_mem_{next(_dh_ids)}")

    async def run():
        for level, at in ((40.0, 0), (41.0, seconds)):
            await memory.async_note(_R12_T0 + timedelta(seconds=at),
                                    ((SimpleNamespace(ok=True, value=level), "sensor.tank"),))
        store = memory.store()
        return (await store.async_load())["dhw"]["level_c"], store._version

    return run()


_r12_table("R12: the kept reading is saved at most every quarter hour, in the version 1 store",
           _r12_kept, ((0,), (40.0, 1)), ((899,), (40.0, 1)), ((900,), (41.0, 1)))


def _r12_restored(record):
    memory = _r12_mem.TankMemory(FakeHass(), f"r12_restore_{next(_dh_ids)}")

    async def run():
        await memory.store().async_save(record)
        await memory.async_restore()
        return {tank: kept.level_c for tank, kept in memory.records.items()}

    return run()


_R12_LEVEL = {"level_c": 40.0, "at": _R12_T0.isoformat(), "entity_id": "sensor.tank"}
_r12_table("R12: a restore keeps each whole record and skips what is not one", _r12_restored,
           (({"dhw": 5, "buffer": _R12_LEVEL},), {"buffer": 40.0}), (({"dhw": _R12_LEVEL},), {"dhw": 40.0}))


def _r12_levels(combi, dhw, buffer, plan_c=None, offset_m=15, read_lower=True):
    plan = None if plan_c is None else SimpleNamespace(
        timestamps=[_R12_T0 + timedelta(minutes=offset_m)], dhw_temp_trajectory=[plan_c], buffer_temp_trajectory=[plan_c])
    readings = [SimpleNamespace(key=k, entity_id=e, ok=v is not None, value=v)
                for k, e, v in (("dhw", "sensor.dhw", dhw), ("buffer", "sensor.buffer", buffer))]
    return tuple(_r12_mem.tank_levels(combi, *readings, plan, _R12_T0, read_lower=read_lower))


_r12_table("R12: a tank reads its probe, else a plan starting within one step; a combi store respects read_lower",
           _r12_levels,
           ((False, 50.0, 40.0), (50.0, 40.0, "read", "read")),
           ((False, None, None, 44.0), (44.0, 44.0, "plan", "plan")),
           ((False, None, None, 44.0, 0), (44.0, 44.0, "plan", "plan")),
           ((True, 50.0, 40.0), (50.0, 40.0, "read", "read")),
           ((True, 50.0, 40.0, None, 15, False), (50.0, None, "read", None)))


def _r12_stand(tank, params=None, at=0, **fields):
    """What ``tank`` reads with 50 °C kept ``at`` hours ago on ``fields``' tank."""
    memory = _r12_mem.TankMemory(FakeHass(), "r12_stand")
    for name in fields.get("kept", ()):
        memory.records[name] = _r12_mem._Kept(50.0, _r12_h(-at), f"sensor.{name}")
    made = ThermalParameters(dhw_enabled=True, dhw_legionella_enabled=True)
    for name, value in (params or {}).items():
        setattr(made, name, value)
    config = SimpleNamespace(dhw_temp_entity="sensor.dhw", buffer_tank_temp_entity="sensor.buffer")
    level, source = memory.stand_in(made, config, _R12_T0)(tank)
    return source, None if level is None else level == 50.0


def _r12_stood(tank, params, at, kept):
    return _r12_stand(tank, dict(params), at, kept=kept)


_r12_table(
    "R12: a tank with nothing to read stands in: kept and cooled, else assumed, and unknown where not modelled",
    _r12_stood,
    (("dhw", (), 0, ("dhw",)), ("kept", True)),
    (("dhw", (), 1, ("dhw",)), ("kept", False)),
    (("dhw", (), -1, ("dhw",)), ("assumed", False)),
    (("dhw", (), 0, ()), ("assumed", False)),
    (("dhw", (("dhw_enabled", False),), 0, ()), (None, None)),
    (("dhw", (("dhw_tank_volume", 0.0),), 0, ()), (None, None)),
    (("dhw", (), 0, ("buffer",)), ("assumed", False)),
    (("buffer", (("two_zone_enabled", True), ("buffer_tank_volume", 0.0)), 0, ()), (None, None)),
)


def _r12_combi_stand():
    memory = _r12_mem.TankMemory(FakeHass(), "r12_combi")
    memory.records["buffer"] = _r12_mem._Kept(50.0, _R12_T0, "sensor.buffer")
    made = ThermalParameters(dhw_enabled=True, one_store=True, buffer_tank_volume=300.0,
                             mixing_valve_mode="manual")
    config = SimpleNamespace(dhw_temp_entity="sensor.dhw", buffer_tank_temp_entity="sensor.buffer")
    return made.one_store, memory.stand_in(made, config, _R12_T0)("dhw")


_r12_table("R12: a combi store's hot water stands in from the buffer's record", _r12_combi_stand,
           ((), (True, (50.0, "kept"))))


def _r12_no_lower_leak(two_zone, dhw_ok, read_lower):
    """Option 1B read_lower=False: with result=None, buffer=31.0 never leaks into kept or dhw; null control: True still reads it."""
    memory = _r12_mem.TankMemory(FakeHass(), f"r12_noleak_{two_zone}_{dhw_ok}_{read_lower}")
    made = ThermalParameters(
        dhw_enabled=True, one_store=True, combi_read_lower_probe=read_lower,
        buffer_tank_volume=300.0, mixing_valve_mode="manual", two_zone_enabled=two_zone,
    )
    config = SimpleNamespace(dhw_temp_entity="sensor.dhw", buffer_tank_temp_entity="sensor.buffer")
    dhw_r = SimpleNamespace(key="dhw", entity_id="sensor.dhw", ok=dhw_ok, value=50.0 if dhw_ok else None)
    buf_r = SimpleNamespace(key="buffer", entity_id="sensor.buffer", ok=True, value=31.0)
    fb = _asyncio.run(memory.async_fallback(config, made, dhw_r, buf_r))
    got = _r12_mem.tank_levels(made.one_store, dhw_r, buf_r, None, _R12_T0, fb, read_lower=read_lower)
    memory.records["buffer"] = _r12_mem._Kept(31.0, _R12_T0, "sensor.buffer")
    stand_buf = memory.stand_in(made, config, _R12_T0)("buffer")
    got_disk = _r12_mem.tank_levels(
        made.one_store, dhw_r, buf_r, None, _R12_T0, memory.stand_in(made, config, _R12_T0), read_lower=read_lower,
    )
    return (
        "buffer" in memory.read,
        (got.dhw, got.dhw_source), (got.buffer, got.buffer_source),
        (got_disk.dhw, got_disk.dhw_source), (got_disk.buffer, got_disk.buffer_source),
        stand_buf,
    )


_r12_table(
    "R12: tank_in_tank (read_lower=False) with no plan never records or leaks the lower probe; null control: read_lower=True still reads it",
    _r12_no_lower_leak,
    ((False, True, False), (False, (50.0, "read"), (50.0, "kept"), (50.0, "read"), (50.0, "kept"), (50.0, "kept"))),
    ((False, False, False), (False, (45.0, "assumed"), (20.0, "assumed"), (45.0, "assumed"), (20.0, "assumed"), (20.0, "assumed"))),
    ((True, True, False), (False, (50.0, "read"), (50.0, "kept"), (50.0, "read"), (50.0, "kept"), (50.0, "kept"))),
    ((True, False, False), (False, (45.0, "assumed"), (20.0, "assumed"), (45.0, "assumed"), (20.0, "assumed"), (20.0, "assumed"))),
    ((False, True, True), (True, (50.0, "read"), (31.0, "read"), (50.0, "read"), (31.0, "read"), (31.0, "kept"))),
    ((False, False, True), (True, (31.0, "kept"), (31.0, "read"), (31.0, "kept"), (31.0, "read"), (31.0, "kept"))),
)


def _r12_probe_matrix(kind, probes):
    """Cycle A (live readings, no plan) and restart B (2 h later, unavailable, no plan) for one store kind and probe shape."""
    one_store, read_lower, charge_below = {
        "uniform": (True, False, 0.7),
        "tank_in_tank": (True, False, 0.0),
        "layered": (True, True, 0.0),
        "separate": (False, True, 0.0),
    }[kind]
    dhw_id = "sensor.dhw" if probes in ("dhw_only", "both") else None
    buf_id = "sensor.buffer" if probes in ("buffer_only", "both") else None
    made = ThermalParameters(
        dhw_enabled=True, one_store=one_store, combi_read_lower_probe=read_lower,
        dhw_charge_below=charge_below, buffer_tank_volume=300.0, mixing_valve_mode="manual",
    )
    cfg = SimpleNamespace(dhw_temp_entity=dhw_id, buffer_tank_temp_entity=buf_id)
    top, low = 50.0, 50.0 if probes == "buffer_only" else 40.0
    dhw_a = SimpleNamespace(key="dhw", entity_id=dhw_id, ok=dhw_id is not None, value=top if dhw_id else None)
    buf_a = SimpleNamespace(key="buffer", entity_id=buf_id, ok=buf_id is not None, value=low if buf_id else None)
    mem_a = _r12_mem.TankMemory(FakeHass(), f"r12_pm_a_{kind}_{probes}")
    fb_a = _asyncio.run(mem_a.async_fallback(cfg, made, dhw_a, buf_a))
    lv_a = _r12_mem.tank_levels(made.one_store, dhw_a, buf_a, None, _R12_T0, fb_a, read_lower=read_lower)
    mem_b = _r12_mem.TankMemory(FakeHass(), f"r12_pm_b_{kind}_{probes}")
    mem_b.records = dict(mem_a.records)
    later = _r12_h(2)
    dhw_b = SimpleNamespace(key="dhw", entity_id=dhw_id, ok=False, value=None)
    buf_b = SimpleNamespace(key="buffer", entity_id=buf_id, ok=False, value=None)
    fb_b = mem_b.stand_in(made, cfg, later)
    lv_b = _r12_mem.tank_levels(made.one_store, dhw_b, buf_b, None, later, fb_b, read_lower=read_lower)
    def _tag(val, src):
        if src == "assumed":
            return src
        return f"{src}:{round(val)}"
    return (_tag(lv_a.dhw, lv_a.dhw_source), _tag(lv_a.buffer, lv_a.buffer_source),
            _tag(lv_b.dhw, lv_b.dhw_source), _tag(lv_b.buffer, lv_b.buffer_source),
            "buffer" in mem_a.read)


_r12_table(
    "R12: store_probes aligns tank_levels, async_fallback and stand_in across combi kinds and probe shapes; layered and separate null controls",
    _r12_probe_matrix,
    (("uniform", "dhw_only"), ("read:50", "kept:50", "kept:49", "kept:50", False)),
    (("uniform", "buffer_only"), ("read:50", "kept:50", "kept:49", "kept:50", True)),
    (("uniform", "both"), ("read:50", "kept:50", "kept:49", "kept:50", False)),
    (("tank_in_tank", "dhw_only"), ("read:50", "kept:50", "kept:49", "kept:50", False)),
    (("tank_in_tank", "buffer_only"), ("read:50", "kept:50", "kept:49", "kept:50", True)),
    (("tank_in_tank", "both"), ("read:50", "kept:50", "kept:49", "kept:50", False)),
    (("layered", "dhw_only"), ("read:50", "assumed", "kept:49", "assumed", False)),
    (("layered", "buffer_only"), ("read:50", "kept:50", "kept:49", "kept:50", True)),
    (("layered", "both"), ("read:50", "read:40", "kept:49", "kept:40", True)),
    (("separate", "dhw_only"), ("read:50", "assumed", "kept:49", "assumed", False)),
    (("separate", "buffer_only"), ("assumed", "read:50", "assumed", "kept:50", True)),
    (("separate", "both"), ("read:50", "read:40", "kept:49", "kept:40", True)),
)


def _r12_store_probes(one_store, read_lower, dhw_id, buf_id):
    got = _r12_mem.store_probes(one_store, dhw_id, buf_id, read_lower=read_lower)
    return (got.direct_dhw, got.read_lower, got.record, got.dhw, got.buffer)


_r12_table(
    "R12: store_probes returns direct_dhw, read_lower, record and fallback order for all 5 probe shapes",
    _r12_store_probes,
    ((False, True, "sensor.top", "sensor.low"), ("dhw", True, ("dhw", "buffer"), ("dhw",), ("buffer",))),
    ((False, True, None, "sensor.low"), ("dhw", True, ("dhw", "buffer"), ("dhw",), ("buffer",))),
    ((True, True, "sensor.top", "sensor.low"), ("dhw", True, ("dhw", "buffer"), ("dhw", "buffer"), ("buffer",))),
    ((True, True, "sensor.top", None), ("dhw", False, ("dhw",), ("dhw",), ("buffer",))),
    ((True, True, None, "sensor.low"), ("buffer", False, ("buffer",), ("buffer",), ("buffer",))),
    ((True, True, "sensor.mid", "sensor.mid"), ("dhw", False, ("dhw",), ("dhw",), ("buffer",))),
    ((True, True, None, None), ("dhw", False, (), (), ())),
    ((True, False, "sensor.top", "sensor.low"), ("dhw", False, ("dhw",), ("dhw",), ("dhw",))),
    ((True, False, "sensor.top", None), ("dhw", False, ("dhw",), ("dhw",), ("dhw",))),
    ((True, False, None, "sensor.low"), ("buffer", False, ("buffer",), ("buffer",), ("buffer",))),
    ((True, False, "sensor.mid", "sensor.mid"), ("dhw", False, ("dhw",), ("dhw",), ("dhw",))),
    ((True, False, None, None), ("dhw", False, (), (), ())),
)


def _r12_published(source):
    coord = _dh_coord()

    async def run():
        fallback = await coord._ctx.tanks.async_fallback(
            coord._config, coord._thermal_params, SimpleNamespace(ok=False, value=None),
            SimpleNamespace(ok=False, value=None))
        coord._ctx.tanks.adopt(coord._current_state, _r12_mem.TankLevels(45.0, None, source, None))
        return (callable(fallback), coord._dhw_view()["dhw_temperature"],
                coord._dhw_mixed_water().get("tank_temperature"))

    return run()


_r12_table("R12: a kept or assumed level is not published as measured; a read one is", _r12_published,
           (("read",), (True, 45.0, 45.0)), (("assumed",), (True, None, None)))


def _r12_block_at(seconds):
    coord = _dh_coord()
    held = _r12_boost.held_for(coord)
    held.blocked["dhw"] = _R12_T0 + timedelta(hours=1, seconds=seconds)
    held.block_length["dhw"] = timedelta(hours=1)
    return _dh_leg_mod.cycle_interrupt(_R12_T0, coord._mode, coord.entry, held, {}, PumpSignals(), "")


_r12_table("R12: only a block set after the cycle began is a person ending it", _r12_block_at,
           ((0,), None), ((1,), "hand"))


def _r12_switches(stored):
    guard = _r12_guard()[1]
    guard._adopt(_dh_leg_mod.read_record({"last_cycle": _r12_iso(-200), **stored}))
    written = _dh_leg_mod.stored_form(guard._snapshot())
    return (guard.disinfect.owned, guard.disinfect.lost, guard.boost_started, guard.boost_peak,
            {key: written[key] for key in sorted(written) if key.startswith(("disinfection", "cycle"))})


_r12_kept_cycle = {"cycle_peak": 55.0, "cycle_started": _r12_iso(-1)}
_r12_table(
    "R12: a restart keeps the running cycle beside the owned and the lost switches, named ones only", _r12_switches,
    (({"disinfection_owned": ["", "switch.a", 3], "disinfection_lost": ["switch.b", None], **_r12_kept_cycle},),
     (["switch.a"], ["switch.b"], _r12_h(-1), 55.0,
      {**_r12_kept_cycle, "disinfection_lost": ["switch.b"], "disinfection_owned": ["switch.a"]})),
    (({"disinfection_lost": ["switch.b"]},), ([], ["switch.b"], None, None, {"disinfection_lost": ["switch.b"]})),
    ((_r12_kept_cycle,), ([], [], _r12_h(-1), 55.0, _r12_kept_cycle)),
)


def _r12_followed(active):
    guard = _r12_guard()[1]
    guard.boost_active = active
    guard.boost_started = _R12_T0
    if guard.cycle is not None:
        guard.cycle.peak = 55.0
    return guard.boost_started, guard.boost_peak


_r12_table("R12: a start and a peak are written to a followed cycle only", _r12_followed,
           ((True,), (_R12_T0, 55.0)), ((False,), (None, None)))


async def _r12_idle():
    rig, guard = _r12_guard()
    rig.action = {"dhw_reason": "idle"}
    await guard.async_track_cycle(50.0)
    return guard.boost_active


_r12_table("R12: a plan that commands no cycle opens no boost", _r12_idle, ((), False))


async def _r12_unverified():
    """(held minutes, warned) after a boost with no probe closes with held minutes left."""
    rig, guard = _r12_guard(dhw_temp_entity="")
    rig.action = {"dhw_reason": _DH_LEG}
    await guard.async_track_cycle(None)
    guard.hold_minutes = 5.0
    said = []
    handler = _dh_logging.Handler()
    handler.emit = lambda record: said.append("cannot be verified" in record.getMessage())
    _dh_leg_mod._LOGGER.addHandler(handler)
    try:
        await guard.async_track_cycle(None)
        rig.action = {"dhw_reason": "idle"}
        await guard.async_track_cycle(None)
    finally:
        _dh_leg_mod._LOGGER.removeHandler(handler)
    return guard.hold_minutes, any(said)


_r12_table("R12: an unverifiable boost drops its held minutes and says so", _r12_unverified, ((), (0.0, True)))


def _r12_unanchored():
    guard = _r12_guard()[1]
    guard.overdue_periods = 2
    guard.check_overdue()
    return guard.overdue_periods


_r12_table("R12: the overdue count stands until the countdown has a start", _r12_unanchored, ((), 2))


def _r12_cause(why, expired, went_off):
    cycle = _dh_leg_mod.RunningCycle(_R12_T0)
    cycle.programme_went_off, cycle.shown = went_off, True
    return cycle.cause(why, expired, _R12_T0)


_r12_table("R12: an interrupt names the close before the programme does, and an unexpired one is the plan moving on",
           _r12_cause, (("hand", False, True), "hand"), (("cut_off", True, True), "moved"),
           ((None, False, False), "moved"))


def _r12_silent_retry():
    return tuple(_dh_leg_mod.judge(peak=None, target=60.0, why=None, cause="moved", unhonoured=False,
                                   probe=True, pending=True, attempt_peak=55.0,
                                   margin_k=_dh_leg_mod.CREDIT_HOLD_MARGIN_K))


_r12_table("R12: a silent reading inside a retry records nothing", _r12_silent_retry,
           ((), (False, False, None, False, False, False, None, ())))


def _r12_adopted():
    state = ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0)
    _r12_mem.TankMemory(FakeHass(), "r12_adopt").adopt(state, _r12_mem.TankLevels(None, 33.0, None, "read"))
    state.dhw_publishable = False
    return state.buffer_tank_temperature, state.dhw_shown(47.0), state.dhw_shown(None)


_r12_table("R12: a buffer level is adopted, and a reading is shown over an unpublishable level", _r12_adopted,
           ((), (33.0, 47.0, None)))


_R12_PIPED = dict(one_store=True, buffer_tank_volume=300.0, mixing_valve_mode="manual",
                  two_zone_enabled=True, topology_layout_override="valve_upper_direct_slab")
_R12_PLANTS = {
    "combi, other layout": {**_R12_PIPED, "topology_layout_override": "single_tank_valve"},
    "layout, no combi": {**_R12_PIPED, "one_store": False},
}


def _r12_piped(plant, entry_id, hass=None, config=None):
    rig = _R12Rig(entry_id, hass, config)
    rig.params = _dh_replace(rig.params, **_R12_PLANTS[plant])
    return rig


def _r12_stall(plant, minutes):
    """(held, duty, followed, notice, hours it names) ``minutes`` after the last climb."""
    rig = _r12_piped(plant, f"r12_stall_{plant}_{minutes}").start(50.0)
    rig.at(0.5, 52.0)
    rig.at(0.5 + minutes / 60.0, 52.0)
    found = [i[2] for i in getattr(rig.hass, "issues", []) if i[1] == "dhw_legionella_unreachable"]
    said = (found[0]["translation_key"], found[0]["translation_placeholders"]) if found else (None, {})
    return (rig.guard.holding, rig.guard.cycle_duty, rig.guard.boost_active, said[0], said[1].get("hours"),
            rig.guard.last_cycle)


_r12_table(
    "R12: on every store a cycle ends once stalled and credits nothing",
    _r12_stall,
    (("combi, other layout", 59), (True, "dhw", True, None, None, None)),
    (("combi, other layout", 60), (False, None, False, "dhw_legionella_unreachable_stopped", "1.5", None)),
    (("layout, no combi", 59), (True, "dhw", True, None, None, None)),
    (("layout, no combi", 60), (False, None, False, "dhw_legionella_unreachable_stopped", "1.5", None)),
)


def _r12_pause(minutes):
    """(followed, notice) after a climb that pauses ``minutes`` for a defrost or a draw, then goes on."""
    rig = _r12_piped("layout, no combi", f"r12_pause_{minutes}").start(40.0)
    rig.at(0.5, 44.0)
    for minute in range(10, minutes + 1, 5):
        rig.at((30 + minute) / 60.0, 36.0)
    rig.at((40 + minutes) / 60.0, 38.0)
    return rig.guard.boost_active, rig.notice()


_r12_table(
    "R12: a pause shorter than the stall, a 8 K draw in it, does not end a climbing cycle; an hour without one does",
    _r12_pause,
    ((15,), (True, None)),
    ((45,), (True, None)),
    ((55,), (True, None)),
    ((70,), (False, "dhw_legionella_unreachable_stopped")),
)


def _r12_stall_commanded():
    """(followed, latched) one step after a stall the plan still commands."""
    rig = _r12_piped("layout, no combi", "r12_stall_commanded").start(50.0)
    for hour in (1.0, 1.25):
        rig.at(hour, 50.0, _DH_LEG)
    return rig.guard.boost_active, rig.guard.switch_latched


_r12_table("R12: a stalled cycle the plan still commands does not open again",
           _r12_stall_commanded, ((), (False, True)))


def _r12_silent(*readings):
    """(held, followed, notice) after ``(hour, reading)`` follows."""
    rig = _r12_piped("layout, no combi", f"r12_silent_{readings}").start(50.0)
    for hour, temp in readings:
        rig.at(hour, temp)
    return rig.guard.holding, rig.guard.boost_active, rig.notice()


_r12_table(
    "R12: a probe that falls silent ends the hold as a stall does, and no cause is claimed",
    _r12_silent,
    (((0.9, None),), (True, True, None)),
    (((1.5, None),), (False, False, None)),
    (((0.5, 51.0), (2.0, None)), (False, False, None)),
)


def _r12_ended(plant, how):
    """(notice, credited, attempt stamped) of one cycle closed ``how``."""
    config = {_DH_ENTITY: _DH_SWITCH} if how == "programme_off" else {}
    rig = _r12_piped(plant, f"r12_end_{plant}_{how}", config=config).start(50.0)
    if how == "bound":
        # A draw every hour and 2 K won back: still climbing at the bound, short of the target.
        for half in range(1, 24):
            rig.at(half / 2.0, 52.0 if half % 2 else 50.0)
        rig.at(12.01, 52.0)
    elif how == "reached":
        _asyncio.run(rig.guard.async_track(59.0))
        rig.at(0.5, 59.0)
    elif how == "programme_off":
        for state in ("on", "off"):
            rig.service.states[_DH_SWITCH] = state
            _asyncio.run(rig.guard.async_observe(53.0, _DhReader(rig.service)))
        rig.at(0.5, 53.0)
        rig.at(1.5, 53.0)
    else:
        rig.why = how
        rig.at(0.5, 53.0)
    return rig.notice(), rig.guard.last_cycle is not None, rig.guard.attempt is not None


_r12_table(
    "R12: each close of a held cycle: what it says, whether it credits and whether it stamps an attempt",
    _r12_ended,
    (("layout, no combi", "reached"), (None, True, False)),
    (("layout, no combi", "programme_off"), (_R12_KEY + "programme_off", False, True)),
    (("layout, no combi", "hand"), (None, False, True)),
    (("layout, no combi", "cut_off"), (_R12_KEY + "moved", False, False)),
    (("combi, other layout", "bound"), (_R12_KEY + "bound", False, True)),
    (("layout, no combi", "bound"), (_R12_KEY + "bound", False, True)),
)


def _r12_late_bound():
    rig = _r12_piped("layout, no combi", "r12_late_bound").start(40.0)
    for hour in range(1, 12):
        rig.at(hour - 0.1, 40.0 + hour * 1.2)
    rig.at(15.0, 56.5)
    return [i[2]["translation_placeholders"]["hours"] for i in rig.hass.issues
            if i[1] == "dhw_legionella_unreachable"]


_r12_table("R12: a timed-out notice names the bound, not the hours the cycle ran", _r12_late_bound, ((), ["12"]))


def _r12_write_failed(failed, raised):
    """(state returned, notices created) for a switch whose write ``failed``."""
    hass = FakeHass()
    switch = SimpleNamespace(failed=failed, failed_entity=_DH_SWITCH)
    said = _dh_leg_mod.legionella_notices.write_failed(hass, "r12_write", switch, raised)
    return said, len(getattr(hass, "issues", []))


_r12_table("R12: a write failure is said once and returned as it stands", _r12_write_failed,
           ((True, False), (True, 1)), ((True, True), (True, 0)), ((False, True), (False, 0)))


def _r12_spacing(plant, how, after_h, restart=False):
    """Hours left to the next cycle ``after_h`` after a cycle that fell short."""
    hass = FakeHass()
    name = f"r12_space_{plant}_{how}_{after_h}_{restart}"
    rig = _r12_piped(plant, name, hass)
    rig.guard.counted_from = _R12_T0 - timedelta(days=8)
    rig.start(50.0)
    if how == "hand":
        rig.why = "hand"
    rig.at(1.0, 50.0)
    rig.at(2.0, 50.0)
    if how == "stall" and rig.guard.boost_active:
        rig.at(12.0, 50.0)
    if restart:
        second = _r12_piped(plant, name, hass)
        _asyncio.run(second.guard.async_load())
        rig = second
    _dh_dt.freeze(rig.guard.attempt + timedelta(hours=after_h))
    return rig.guard.due_in_hours()


_r12_table(
    "R12: after a stall the next try is a whole interval on, a restart or not; after any other cycle that fell short, a day",
    _r12_spacing,
    (("layout, no combi", "stall", 24.0), 144.0),
    (("layout, no combi", "stall", 24.0, True), 144.0),
    (("combi, other layout", "stall", 167.9), 0.1),
    (("layout, no combi", "stall", 168.0, True), 0.0),
    (("layout, no combi", "hand", 23.9), 0.1),
    (("layout, no combi", "hand", 24.0), 0.0),
    (("layout, no combi", "hand", 24.0, True), 0.0),
)


def _r12_free_rig(entry_id, hass=None):
    rig = _R12Rig(entry_id, hass, {"dhw_free_disinfection_enabled": True})
    rig.guard.counted_from = rig.guard.counted_from or _R12_T0 - timedelta(days=8)
    return rig


def _r12_hot(guard, *seconds):
    for second in seconds:
        _dh_dt.freeze(_R12_T0 + timedelta(seconds=second))
        _asyncio.run(guard.async_track(60.0))
    return guard.last_cycle is not None, round(guard.hold_minutes, 2)


_r12_table("R12: a gap of five minutes between readings is held, one second more starts the hold over",
           lambda gap: _r12_hot(_r12_free_rig(f"r12_gap_{gap}").guard, *range(0, 361, 60), 360 + gap),
           ((300,), (False, 11.0)), ((301,), (False, 0.0)), ((300 * 60,), (False, 0.0)))


def _r12_minutely(last):
    return _r12_hot(_r12_free_rig(f"r12_minutely_{last}").guard, *range(0, last * 60 + 1, 60))[0]


_r12_table("R12: readings every minute credit after twenty", _r12_minutely, ((19,), False), ((20,), True))


def _r12_idle_hold(minutes, ticking=True, solving=False):
    """(credited, cycle followed) after ``minutes`` of a 60 °C tank with no cycle open, through the timer."""
    rig = _r12_free_rig(f"r12_idle_{minutes}_{ticking}_{solving}")
    rig.tank = 60.0
    ticks = []
    real = _dh_leg_mod.async_track_time_interval
    _dh_leg_mod.async_track_time_interval = lambda hass, tick, every: ticks.append(tick) or (lambda: None)

    async def run():
        _dh_leg_mod.watch_tank(rig.hass, FakeEntry(), rig.guard, _asyncio.Lock, None)
        for minute in range(minutes + 1):
            _dh_dt.freeze(_R12_T0 + timedelta(minutes=minute))
            if solving and minute % 28 == 0:
                await rig.guard.async_observe(60.0, _DhReader(rig.service))
            if ticking:
                await ticks[0](None)

    try:
        _asyncio.run(run())
    finally:
        _dh_leg_mod.async_track_time_interval = real
    return rig.guard.last_cycle is not None, rig.guard.boost_active


_r12_table("R12: with no cycle open the minute reading alone credits another heat source after twenty minutes",
           _r12_idle_hold,
           ((19,), (False, False)), ((20,), (True, False)),
           ((19, True, True), (False, False)), ((20, True, True), (True, False)),
           ((60, False, True), (False, False)))


_r12_table("R12: the hold band's edges: half a kelvin under is hot, one and a half under keeps the minutes",
           lambda reading: _dh_leg_mod.held_after(10.0, None, None, reading, 60.0, _R12_T0),
           ((59.5,), (10.0, _R12_T0)), ((58.5,), (10.0, None)), ((58.49,), (0.0, None)))


def _r12_stopped_for(stop_s):
    """(after one reading, after twenty more minutes of them) once six held minutes met a stop of ``stop_s``."""
    hass, name = FakeHass(), f"r12_stop_{stop_s}"
    _r12_hot(_r12_free_rig(name, hass).guard, *range(0, 361, 60))
    second = _r12_free_rig(name, hass)
    _asyncio.run(second.guard.async_load())
    back = 360 + stop_s
    return _r12_hot(second.guard, back), _r12_hot(second.guard, *range(back + 60, back + 1201, 60))[0]


_r12_table("R12: a stop starts the hold over, and twenty more minutes confirm it",
           _r12_stopped_for,
           ((120,), ((False, 0.0), True)),
           *(((hours * 3600,), ((False, 0.0), True)) for hours in (1, 3, 72)))


def _r12_hold_record(what):
    """The hold_* keys of a record written five minutes into a hold, or a reload of one that has them."""
    hass, name = FakeHass(), f"r12_held_{what}"
    first = _r12_free_rig(name, hass)
    if what == "no countdown":
        first.guard.counted_from = None
        _asyncio.run(first.guard.async_save())
        return _asyncio.run(first.guard.store.async_load())
    first.start()
    _r12_hot(first.guard, *range(0, 301, 60))
    _asyncio.run(first.guard.async_save())
    stored = _asyncio.run(first.guard.store.async_load())
    if what == "written":
        return first.guard.hold_minutes, sorted(k for k in stored if k.startswith("hold_"))
    _asyncio.run(first.guard.store.async_save({**stored, "hold_minutes": 5.0, "hold_last": _R12_T0.isoformat()}))
    second = _r12_free_rig(name, hass).guard
    _asyncio.run(second.async_load())
    return second.boost_active, second.boost_started, second.hold_minutes


_r12_table("R12: no held minutes are written mid-hold, an old record's are ignored as its cycle resumes, "
           "and nothing is saved before a countdown", _r12_hold_record,
           (("written",), (5.0, [])), (("old",), (True, _R12_T0, 0.0)), (("no countdown",), None))


def _r12_programme(control, seen_on=True, restart=False, stop=None):
    """(ON writes, held, duty) after the switch went off, then (notices, ON writes) of this cycle and the next.

    ``stop`` reloads while the switch was last seen on: "ha" leaves it to the pump, "unload" turns it off.
    """
    config = _DH_CFG if control else {_DH_ENTITY: _DH_SWITCH}
    hass, name = FakeHass(), f"r12_prog_{control}_{seen_on}_{restart}_{stop}"
    rig = _R12Rig(name, hass, config)
    service = rig.service

    def observe():
        _asyncio.run(rig.guard.async_observe(53.0, _DhReader(service)))

    rig.guard.counted_from = _R12_T0 - timedelta(days=8)
    rig.start(53.0)
    if not control:
        service.states[_DH_SWITCH] = "on"
    if seen_on:
        observe()

    def reload():
        nonlocal rig
        rig = _R12Rig(name, hass, config)
        rig.service = service
        rig.guard.disinfect = _dh_dis.DisinfectionSwitch(config, service, service.read_state)
        rig.guard.disinfect.persist = rig.guard.async_save
        _dh_dt.freeze(_R12_T0 + timedelta(minutes=1))
        _asyncio.run(rig.guard.async_load())

    if stop:
        if stop == "unload":
            _asyncio.run(rig.guard.async_release_switch())
        reload()
    service.states[_DH_SWITCH] = "off"
    observe()
    if restart:
        reload()
        observe()
    for minute in (2, 3):
        rig.at(minute / 60.0, 53.0)
        observe()
    held = (len(service.on_calls()), rig.guard.holding, rig.guard.cycle_duty)
    rig.at(DHW_LEGIONELLA_BOOST_MAX_HOURS, 53.0)
    said = sorted(i[2]["translation_key"] for i in getattr(rig.hass, "issues", [])
                  if i[1].startswith("dhw_disinfection") or i[1] == "dhw_legionella_unreachable")
    rig.at(DHW_LEGIONELLA_BOOST_MAX_HOURS + 1, 53.0)
    ended = len(service.on_calls())
    rig.at(24.0 * 8, 53.0, _DH_LEG)
    return held, said, (ended, len(service.on_calls()) - ended)


_R12_OFF = ["dhw_legionella_unreachable_programme_off"]
_r12_table(
    "R12: a programme seen on and then off by itself is not written on again in that cycle, and once in the next",
    _r12_programme,
    ((True,), ((1, True, "dhw"), _R12_OFF, (1, 1))),
    ((False,), ((0, True, "dhw"), _R12_OFF, (0, 0))),
    ((True, True, True), ((1, True, "dhw"), _R12_OFF, (1, 1))),
)
_r12_table("R12: a write the device never let read on keeps its one retry",
           lambda: _r12_programme(True, seen_on=False)[0], ((), (2, True, "dhw")))
_r12_table("R12: a programme seen on before HA stopped, and off after, ended by itself",
           lambda: _r12_programme(True, stop="ha"), ((), ((1, True, "dhw"), _R12_OFF, (1, 1))))


def _r12_unloaded():
    """(ON writes, whether the programme is said to have ended) with an unload while our switch is on."""
    (writes, _held, _duty), said, _later = _r12_programme(True, stop="unload")
    return writes, _R12_OFF[0] in said


_r12_table("R12: an unload's own OFF is not the programme ending: it is turned on again",
           _r12_unloaded, ((), (2, False)))


def _r12_programme_stored(on, off=False):
    record = _dh_leg_mod.CycleRecord(cycle_started=_R12_T0, programme_on=on, programme_off=off)
    stored = _dh_leg_mod.stored_form(record)
    got = _dh_leg_mod.read_record(stored)
    return "cycle_programme_on" in stored, got.programme_on, "cycle_programme_off" in stored, got.programme_off


_r12_table("R12: the programme seen on or off is stored with the cycle and read back", _r12_programme_stored,
           ((True, False), (True, True, False, False)),
           ((False, False), (False, False, False, False)),
           ((True, True), (True, True, True, True)))

def _r12_closed(plant, name, draw=0.0, stop=False, cap=63.0, saw=None, reason="idle"):
    """(credited, notice, boosts opened, minute given up) of a charge read each minute from 45 °C at 6 K/h.

    ``draw`` K leaves at minute 100; ``stop`` is HA down for 3 h there, the tank 9 K lower on return;
    ``saw`` is the reading ``n`` minutes into a 30-minute period once the store is at its ``cap``.
    """
    hass, entry_id = FakeHass(), f"r12_closed_{name}_{next(_dh_ids)}"
    rig = _r12_piped(plant, entry_id, hass)
    _dh_dt.freeze(_R12_T0)
    _asyncio.run(rig.guard.async_load())
    rig.start(45.0)
    taken, tries, was, given = 0.0, 1, True, None
    for minute in range(1, 721):
        if stop and minute == 100:
            minute_back, taken = 280, 9.0
            rig = _r12_piped(plant, entry_id, hass)
            _dh_dt.freeze(_R12_T0 + timedelta(minutes=minute_back))
            _asyncio.run(rig.guard.async_load())
        at = minute + (180 if stop and minute >= 100 else 0)
        if minute == 100:
            taken += draw
        _dh_dt.freeze(_R12_T0 + timedelta(minutes=at))
        charged = 45.0 + (at - (180 if stop and at >= 280 else 0)) / 10.0
        rig.tank = round(min(cap, charged - taken), 2)
        if saw and charged >= cap:
            rig.tank = saw(int(round((charged - cap) * 10)) % 30)
        rig.action = {"dhw_reason": reason}
        _asyncio.run(rig.guard.async_sample())
        if not rig.guard.holding and rig.guard.boost_active:
            _asyncio.run(rig.guard.follower.async_follow())
        now_active = rig.guard.boost_active
        tries += now_active and not was
        if was and not now_active and given is None:
            given = at
        was = now_active
        # A plan that moved on stops charging with the cycle, so a later credit cannot hide a give-up.
        if rig.guard.last_cycle is not None or (given is not None and reason == "idle"):
            break
    return rig.guard.last_cycle is not None, rig.notice(), tries, given


_r12_table(
    "R12: a draw of 6 to 10 K during the charge is no stall: the cycle is credited and says nothing",
    lambda plant, draw: _r12_closed(plant, f"draw_{draw}", draw)[:2],
    *((("layout, no combi", float(k)), (True, None)) for k in (6, 8, 9, 10)),
    *((("combi, other layout", float(k)), (True, None)) for k in (6, 8, 9, 10)),
)
_r12_table(
    "R12: HA stopped three hours during the charge is no stall: the cycle is credited and says nothing",
    lambda plant: _r12_closed(plant, "stopped", stop=True)[:2],
    (("layout, no combi",), (True, None)), (("combi, other layout",), (True, None)),
)


def _r12_tops_out(name, draw=0.0, saw=None):
    credited, said, tries, given = _r12_closed("layout, no combi", name, draw, cap=52.0, saw=saw, reason=_DH_LEG)
    return credited, said, tries, given is not None and given < 6 * 60


_r12_table(
    "R12: a store that tops out at 52 °C is given up in one try within 6 h, a draw in it or not",
    _r12_tops_out,
    (("cap_draw", 9.0), (False, _R12_KEY + "stopped", 1, True)),
)
_r12_table(
    "R12: a store that rises again and again by more than a degree is held to its bound and says so",
    lambda name, saw: _r12_closed("layout, no combi", name, cap=52.0, saw=saw, reason=_DH_LEG),
    *(((name, saw), (False, _R12_KEY + "bound", 1, 720)) for name, saw in (
        ("cap_triangle", lambda n: round(52.0 - 0.2 * min(n, 30 - n), 2)),
        ("cap_drop", lambda n: round(49.0 + 0.1 * (n or 30), 2)))),
)


def _r12_fed(*readings):
    cycle = _dh_leg_mod.RunningCycle(_R12_T0, _R12_T0)
    for minute, temp in readings:
        cycle.note_peak(temp, _R12_T0 + timedelta(minutes=minute))
    return cycle


def _r12_ever_stalled(*readings, step_c=0.0):
    cycle, said = _r12_fed(), []
    for minute, temp in readings:
        cycle.note_peak(temp, _R12_T0 + timedelta(minutes=minute), step_c)
        said.append(cycle.stalled(_R12_T0 + timedelta(minutes=minute)))
    return any(said)


def _r12_ramp(rate, hours=5):
    return tuple((6.0 * i / rate, round(50.0 + 0.1 * i, 1)) for i in range(round(10 * rate * hours) + 1))


_r12_table(
    "R12: stalled is no reading 1.0 K above the lowest since the last climb for an hour",
    _r12_ever_stalled,
    (((0, 50.0), (30, 50.9), (60, 50.9)), True),
    (((0, 50.0), (30, 51.0), (60, 51.0)), False),
    (((0, 50.0), (10, 45.0), (30, 45.9), (60, 45.9)), True),
    (((0, 50.0), (10, 45.0), (30, 46.0), (60, 46.0)), False),
    (_r12_ramp(1.1), False),
    (_r12_ramp(0.9), True),
    (((0, 50.0), (60, 50.0)), True),
    (((0, 50.0), (60 + 1 / 60, 50.0)), False),
)
_r12_table(
    "R12: a reading wavering between two of its steps is no climb: whole degrees stall after two hours, half ones after one and a half",
    lambda step_c, minutes: _r12_ever_stalled(
        *((m, 50.0 + step_c * (m % 2)) for m in range(minutes + 1)), step_c=step_c),
    ((1.0, 119), False), ((1.0, 120), True), ((0.5, 89), False), ((0.5, 90), True),
)


def _r12_crept(rate, step_c, cut):
    """(credited, still held) of a real guard whose tank climbs ``rate`` K/h from 50 °C and whose sensor is read each minute."""
    rig = _r12_free_rig(f"r12_crept_{rate}_{step_c}_{cut.__name__}")
    rig.guard.sensor_step = _R12Step()
    rig.guard.counted_from = _R12_T0 - timedelta(days=8)
    for minute in range(12 * 60):
        true = min(50.0 + rate * minute / 60.0, 62.0)
        rig.tank = float(cut(true / step_c) * step_c)
        _dh_dt.freeze(_R12_T0 + timedelta(minutes=minute))
        rig.action = {"dhw_reason": "idle" if minute else _DH_LEG}
        _asyncio.run(rig.guard.async_sample())
        _asyncio.run(rig.guard.follower.async_follow())
        if rig.guard.last_cycle is not None or not rig.guard.boost_active:
            break
    _dh_dt.freeze(None)
    return rig.guard.last_cycle is not None, rig.guard.holding


_r12_table(
    "R12: a stall is judged by the sensor's own step: a slow climb read each minute in whole, half or tenth degrees is credited, "
    "a slower one is given up",
    _r12_crept,
    *(((rate, step_c, cut), (True, False)) for rate in (1.1, 1.3, 1.6, 1.9, 2.1) for step_c in (1.0, 0.5, 0.1) for cut in (round, math.floor)),
    *(((0.8, step_c, round), (False, False)) for step_c in (1.0, 0.5, 0.1)),
)
_r12_table(
    "R12: a cycle that was not read for an hour is over",
    _r12_ever_stalled,
    ((), False), (((59, None),), False), (((60, None),), True),
)
def _r12_fed_cause(over, stalled, after=60, shown=True):
    cycle = _r12_fed(*(((0, 50.0), (60, 50.0)) if stalled else ((0, 50.0),)))
    cycle.shown = shown
    return cycle.cause(None, over, _R12_T0 + timedelta(minutes=after))


_r12_table(
    "R12: stopped needs a reading within the hour, else no cause; short of a stall it is the bound; not over is the plan moving on",
    _r12_fed_cause,
    ((False, False), "moved"), ((False, True), "moved"),
    ((True, False, 59), "bound"), ((True, True), "stopped"),
    ((True, False, 61), None), ((True, True, 200), None),
    ((True, True, 60, False), "unshown"), ((False, False, 60, False), "unshown"),
)


def _r12_unshown_rig(name):
    rig = _R12Rig(f"r12_unshown_{name}", config={_DH_ENTITY: _DH_SWITCH})
    rig.guard.counted_from = _R12_T0 - timedelta(days=8)
    rig.shown = False
    return rig.start(50.0)


def _r12_stored_start(rig):
    return "cycle_started" in (_asyncio.run(rig.guard.store.async_load()) or {})


def _r12_unshown(what):
    rig = _r12_unshown_rig(what)
    if what == "open":
        rig.at(0.25, 51.0, _DH_LEG)
        return rig.guard.boost_active, rig.guard.holding, rig.guard.cycle_duty, _r12_stored_start(rig)
    rig.at(0.25, 51.0)
    return rig.guard.boost_active, rig.guard.attempt == _R12_T0 + timedelta(hours=0.25), rig.notice()


_r12_table(
    "R12: a cycle the plan does not show is neither held nor stored, and closes as an attempt when the plan moves on",
    _r12_unshown,
    (("open",), (True, False, None, False)),
    (("moved",), (False, True, "dhw_legionella_unreachable")),
)


def _r12_shown_later():
    rig = _r12_unshown_rig("later")
    before = rig.guard.holding, _r12_stored_start(rig)
    rig.shown = True
    rig.at(0.25, 51.0, _DH_LEG)
    stored = _r12_stored_start(rig)
    rig.at(0.5, 52.0)
    return before, stored, rig.guard.holding, rig.guard.boost_active


_r12_table("R12: an unshown cycle a later plan shows is held from then on, and stored",
           _r12_shown_later, ((), ((False, False), True, True, True)))


def _r12_flat(shown):
    rig = _r12_unshown_rig(f"flat_{shown}")
    rig.shown = shown
    for quarter in range(1, 13):
        rig.at(quarter / 4.0, 50.0, _DH_LEG)
    return rig.guard.boost_active


_r12_table("R12: a stall ends a shown cycle only", _r12_flat, ((False,), True), ((True,), False))


def _r12_planned(trajectory):
    params = ThermalParameters(dhw_enabled=True, dhw_legionella_enabled=True, dhw_legionella_temp=60.0)
    plan = None if trajectory is None else SimpleNamespace(
        timestamps=[_R12_T0] if trajectory else [], dhw_temp_trajectory=trajectory)
    got = _dh_leg_mod.planned_cycle(plan, params)
    return got["plan_start"], got["cycle_shown"]


_r12_table("R12: what a plan says of its cycle: nothing without a grid, shown where the tank reaches the temperature",
           _r12_planned,
           ((None,), (None, False)), (([],), (None, False)),
           (([50.0, 55.0, 59.5],), (_R12_T0, True)), (([50.0, 55.0, 59.4],), (_R12_T0, False)))


def _r12_release(following, owned):
    rig, guard = _r12_guard(**{_DH_ENTITY: _DH_SWITCH})
    if following:
        rig.service.states[_DH_SWITCH] = "on"
        rig.start()
        _asyncio.run(guard.async_observe(None, _DhReader(rig.service)))
    guard.disinfect.owned = [_DH_SWITCH] if owned else []
    _asyncio.run(guard.async_release_switch())
    return None if guard.cycle is None else guard.cycle.programme_was_on


_r12_table("R12: an unload forgets the programme was on only for a followed cycle whose switch is ours",
           _r12_release, ((True, True), False), ((True, False), True), ((False, True), None))


def _r12_day(name, reading):
    """Writes of the record over 1440 minute readings, free disinfection on and no cycle."""
    rig = _r12_free_rig(f"r12_day_{name}")
    written, save = [], rig.guard.store.async_save

    async def counted(payload):
        written.append(payload)
        await save(payload)

    rig.guard.store.async_save = counted
    for minute in range(1440):
        _dh_dt.freeze(_R12_T0 + timedelta(minutes=minute))
        rig.tank = reading(minute)
        _asyncio.run(rig.guard.async_sample())
    _dh_dt.freeze(None)
    return len(written)


for _r12_name, _r12_reading, _r12_most in (
    ("a 65 °C tank", lambda m: 65.0, 24),
    ("a tank toggling 60 and 58 °C every ten minutes", lambda m: 60.0 if m // 10 % 2 == 0 else 58.0, 0),
):
    _r12_writes = _r12_day(f"{_r12_most}", _r12_reading)
    print(f"  writes per day, {_r12_name}: {_r12_writes}")
    R.check(f"R12: {_r12_name} writes the record at most {_r12_most} times a day",
            _r12_writes <= _r12_most, f"{_r12_writes}")





def _r12_step_stall_before_three():
    """Single integer reading after restart (<3 distinct) must NOT double stall window to 120 min / 2.0 K."""
    guard = _R12Rig("r12_st3").guard
    guard.sensor_step = _R12Step()
    t0 = _R12_NOW
    _dh_dt.freeze(t0)
    try:
        guard.sensor_step.observe(50.0)
        guard._open(t0, t0, shown=True)
        guard._note_peak(50.0, t0)
        seen_before = (len(guard.sensor_step._seen), guard.sensor_step.coarsest_c, guard.sensor_step.step_c)
        # 61 minutes with no climb stalls under unconfirmed sensor step (60 min / 1.0 K).
        stalled_at_61 = guard.cycle.stalled(t0 + timedelta(minutes=61))
        # After 3 distinct integer readings, step_c becomes 1.0 and stall window widens to 120 min / 2.0 K.
        guard.sensor_step.observe(51.0)
        guard.sensor_step.observe(52.0)
        guard._note_peak(52.0, t0 + timedelta(minutes=62))
        seen_after = (len(guard.sensor_step._seen), guard.sensor_step.step_c)
        stalled_after_61 = guard.cycle.stalled(t0 + timedelta(minutes=123))
        stalled_after_121 = guard.cycle.stalled(t0 + timedelta(minutes=183))
        return seen_before, stalled_at_61, seen_after, stalled_after_61, stalled_after_121
    finally:
        _dh_dt.freeze(None)


_r12_st3 = _r12_step_stall_before_three()
R.check(
    "R12: _note_peak uses confirmed sensor_step.step_c, not coarsest_c, so <3 readings stall at 60 min (120 min once confirmed)",
    _r12_st3 == ((1, 1.0, 0.0), True, (3, 1.0), False, True),
    f"{_r12_st3}",
)


def _r12_disable_clears_stored_cycle():
    """Disabling legionella_cycle_active persists cleared cycle_started even with no switch change."""
    rig = _R12Rig("r12_dis_clr")
    t0 = _R12_NOW
    saves = []
    orig_save = rig.guard.async_save

    async def counting_save():
        saves.append(True)
        await orig_save()

    rig.guard.async_save = counting_save
    try:
        _dh_dt.freeze(t0)
        rig.guard.counted_from = t0 - timedelta(days=10)
        rig.shown = True
        rig.action = {"dhw_reason": _DH_LEG}
        _asyncio.run(rig.guard.async_track_cycle(50.0))
        stored_before = _asyncio.run(_r12_stored(rig.guard))
        # Disable with no disinfection switch configured (_switch_saved unchanged).
        saves.clear()
        rig.params = _dh_replace(rig.params, dhw_legionella_enabled=False)
        _asyncio.run(rig.guard.async_track_cycle(50.0))
        stored_after = _asyncio.run(_r12_stored(rig.guard))
        saves_on_clear = len(saves)
        # Null control: a second disabled tick with self.cycle already None does not write again.
        _asyncio.run(rig.guard.async_track_cycle(50.0))
        saves_after_idle = len(saves)
        # Re-enabling across a restart within 12 h must NOT resurrect the cleared cycle.
        _dh_dt.freeze(t0 + timedelta(hours=1))
        reloaded = _R12Rig("r12_dis_clr", hass=rig.hass)
        reloaded.guard._adopt(_dh_leg_mod.read_record(stored_after))
        return (
            "cycle_started" in stored_before,
            "cycle_started" in stored_after,
            saves_on_clear,
            saves_after_idle,
            reloaded.guard.boost_active,
        )
    finally:
        _dh_dt.freeze(None)


_r12_dc_clr = _r12_disable_clears_stored_cycle()
R.check(
    "R12: disabling legionella_cycle_active persists cleared cycle_started (no resurrection on restart) and skips repeat saves",
    _r12_dc_clr == (True, False, 1, 1, False),
    f"{_r12_dc_clr}",
)


def _r12_disable_with_owned_switch():
    """Disabling a shown cycle with an owned disinfection switch saves once, not twice."""
    rig = _R12Rig("r12_dis_owned", config={_DH_ENTITY: _DH_SWITCH, "dhw_disinfection_mode": "control"})
    saves = []
    orig_save = rig.guard.async_save

    async def counting_save():
        saves.append(True)
        await orig_save()

    rig.guard.async_save = counting_save
    try:
        rig.service.states[_DH_SWITCH] = "off"
        rig.guard.counted_from = _R12_T0 - timedelta(days=10)
        rig.shown = True
        rig.start(50.0)
        owned_before = list(rig.guard.disinfect.owned)
        saves.clear()
        rig.params = _dh_replace(rig.params, dhw_legionella_enabled=False)
        _asyncio.run(rig.guard.async_track_cycle(50.0))
        return owned_before, list(rig.guard.disinfect.owned), len(saves)
    finally:
        _dh_dt.freeze(None)


_r12_dc_own = _r12_disable_with_owned_switch()
R.check(
    "R12: disabling a shown cycle with an owned disinfection switch saves once via _drive_switch",
    _r12_dc_own == ([_DH_SWITCH], [], 1),
    f"{_r12_dc_own}",
)

R.section("R12-SEAM-actuation-lifecycle: a lost disinfection switch's repair goes once it reads a state again")
import json as _al_json  # noqa: E402

from homeassistant.helpers import storage as _al_disk  # noqa: E402
from plants import _LC_DATA  # noqa: E402

from heatpump_optimizer.const import DHW_DISINFECTION_LOST_MINUTES as _AL_LOST_M  # noqa: E402
from heatpump_optimizer.store_schema import off_domain as _al_off_domain  # noqa: E402

_AL_OLD, _AL_NEW = "switch.al_old", "switch.al_new"
_AL_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)


def _al_guard(states, stored=None, mode="control", entity=_AL_NEW, name="al_dis", issues=()):
    """A coordinator whose guard loaded ``stored``, on switches that take their writes."""
    hass = FakeHass({k: FakeState(v) for k, v in states.items()})
    hass.issues = list(issues)

    async def flip(call):
        hass.states.set(call.data["entity_id"], FakeState("on" if call.service == "turn_on" else "off"))
    for service in ("turn_on", "turn_off"):
        hass.services.async_register("homeassistant", service, flip)
    coord = _DhCoord(hass, FakeEntry(entry_id=name, data={
        **_LC_DATA, "dhw_temp_entity": "sensor.tank", "dhw_tank_volume": 300.0,
        "dhw_disinfection_mode": mode, **({"dhw_disinfection_switch_entity": entity} if entity else {})}))
    if stored is not None:
        _al_disk._DISK[coord._legionella.store._key] = _al_json.dumps(stored)
    _asyncio.run(coord._legionella.async_load())
    return coord


def _al_cycle(coord, minute, reason="idle"):
    _dh_dt.freeze(_AL_T0 + timedelta(minutes=minute))
    coord._current_action = {"dhw_reason": reason}

    async def cycle():
        await coord._update_current_state()
        await coord._legionella.follower.async_follow()
    try:
        _asyncio.run(cycle())
    finally:
        _dh_dt.freeze(None)


def _al_lost(coord):
    return [i[1] for i in coord.hass.issues if i[2].get("translation_key") == "dhw_disinfection_switch_lost"]


def _al_doc(coord):
    doc = _al_json.loads(_al_disk._DISK[coord._legionella.store._key])
    return doc.get("disinfection_owned"), doc.get("disinfection_lost")


def _al_off(coord):
    return [d["entity_id"] for _dom, s, d in coord.hass.services.calls if s == "turn_off"]


_AL_OWNED = {"last_cycle": _AL_T0.isoformat(), "disinfection_owned": [_AL_OLD]}
_AL_ID = [f"dhw_disinfection_switch_lost_{_AL_OLD}"]


def _al_lost_run(**kw):
    """An owned switch that has no state for the grace: dropped, its repair up."""
    coord = _al_guard({_AL_NEW: "off"}, _AL_OWNED, **kw)
    for minute in (0, _AL_LOST_M + 1):
        _al_cycle(coord, minute)
    return coord


for _al_mode, _al_entity in (("control", _AL_NEW), ("observe", _AL_NEW), ("observe", None), ("control", _AL_OLD)):
    for _al_back in ("off", "on"):
        for _al_restart in (False, True):
            _al_c = _al_lost_run(mode=_al_mode, entity=_al_entity)
            _al_up = (_al_lost(_al_c), _al_doc(_al_c), _al_c._legionella.disinfect.owned)
            if _al_restart:  # Home Assistant restores the persistent repairs
                _al_c = _al_guard({_AL_NEW: "off"}, mode=_al_mode, entity=_al_entity, issues=[
                    i for i in _al_c.hass.issues if i[2].get("is_persistent")])
            _al_saves = []
            _al_save = _al_c._legionella.async_save

            async def _al_counted(save=_al_save, saves=_al_saves):
                saves.append(1)
                await save()
            _al_c._legionella.async_save = _al_counted
            for _al_i in range(3):
                _al_cycle(_al_c, 60 + _al_i)
            _al_stands = (_al_lost(_al_c), len(_al_saves), _al_off(_al_c))
            _al_c.hass.states.set(_AL_OLD, FakeState(_al_back))
            for _al_i in range(2):
                _al_cycle(_al_c, 70 + _al_i)
            R.check(
                f"a lost disinfection switch that reads {_al_back} again takes its repair down "
                f"({_al_mode}, {_al_entity} configured, restarted={_al_restart}): on is turned off, off is left "
                "alone; null: while it has no state the repair stands and nothing is saved or written (#4464)",
                _al_up == (_AL_ID, (None, [_AL_OLD]), [])
                and _al_stands == (_AL_ID, 0, [])
                and _al_lost(_al_c) == [] and _al_doc(_al_c) == (None, None)
                and _al_off(_al_c) == ([_AL_OLD] if _al_back == "on" else [])
                and _al_c.hass.states.get(_AL_OLD).state == "off",
                f"up={_al_up} stands={_al_stands} lost={_al_lost(_al_c)} doc={_al_doc(_al_c)} off={_al_off(_al_c)}",
            )

_al_c = _al_guard({_AL_NEW: "off"}, {**_AL_OWNED, "disinfection_owned": [], "disinfection_lost": [3, "", _AL_OLD]})
_al_d = _al_guard({_AL_NEW: "off"}, {**_AL_OWNED, "disinfection_lost": "switch.al_old"}, name="al_dis2")
R.check("a stored lost record keeps its entity ids and drops the rest; a malformed one reads as none",
        _al_c._legionella.disinfect.lost == [_AL_OLD] and _al_d._legionella.disinfect.lost == []
        and _al_d._legionella.disinfect.owned == [_AL_OLD],
        f"{_al_c._legionella.disinfect.lost} {_al_d._legionella.disinfect.lost}")

_al_c = _al_lost_run()
_al_c._legionella.disinfect.owned.append(_AL_OLD)
for _al_i in (100, 100 + _AL_LOST_M + 1):
    _al_cycle(_al_c, _al_i)
R.check("a switch lost twice is one record and one repair",
        _al_c._legionella.disinfect.lost == [_AL_OLD] and _al_lost(_al_c) == _AL_ID,
        f"{_al_c._legionella.disinfect.lost} {_al_lost(_al_c)}")


_al_c = _DhCoord(FakeHass({_AL_NEW: FakeState("off")}), FakeEntry(entry_id="al_unread", data={
    **_LC_DATA, "dhw_temp_entity": "sensor.tank", "dhw_tank_volume": 300.0}))
_al_c._legionella.last_cycle, _al_saves = _AL_T0, []


async def _al_note_save():
    _al_saves.append(1)
_al_c._legionella.async_save = _al_note_save
_al_cycle(_al_c, 0)
R.check("a guard whose record was never read saves nothing while it owns no switch", _al_saves == [], str(_al_saves))
_al_c = _al_lost_run()
R.check("every field of the document that keeps a lost switch is declared",
        _al_off_domain(_al_c._legionella.store._key, _al_json.loads(_al_disk._DISK[_al_c._legionella.store._key])) == [])

_al_sw = _dh_dis.DisinfectionSwitch({}, None, lambda e: None)
_al_sw.owned, _al_sw.lost = ["switch.c"], ["switch.a", "switch.b", "switch.c", "switch.d"]
_al_sw._readings = {"switch.a": (False, None), "switch.b": (True, None), "switch.c": (True, None)}
_al_back = _al_sw.recover(), _al_sw.owned, _al_sw.lost
R.check("recover owns again only a switch that reads on, and that once; one still unread stays lost",
        _al_back == (["switch.a", "switch.b", "switch.c"], ["switch.c", "switch.b"], ["switch.d"]), str(_al_back))


# R12-SIMPLIFY-P08: the greedy planner walks the tank again before each purchase, whole.
from unittest import mock as _gw_mk  # noqa: E402

from heatpump_optimizer import dhw_planner as _gw_dp, optimizer as _gw_om  # noqa: E402
from profiles import house as _gw_house, solve_inputs as _gw_inputs  # noqa: E402

_gw_seen, _gw_real = [], _gw_dp.DhwPlanner._plan_dhw_cheapest_first
_gw_opt = _gw_om.HeatPumpOptimizer(
    _gw_om.ThermalModel(_gw_om.ThermalParameters.from_config(_gw_house())), _gw_om.OptimizationConfig(horizon_hours=6))
with _gw_mk.patch.object(_gw_dp.DhwPlanner, "_plan_dhw_cheapest_first", lambda self, ctx, *a, **k: (
        _gw_seen.append((self, ctx)), _gw_real(self, ctx, *a, **k))[1]):
    _gw_opt.optimize(inputs=_gw_inputs(
        initial_state=_gw_om.ThermalState(dhw_temperature=40.0), prices=np.ones(24), outdoor_temps=np.zeros(24)))
_gw_planner, _gw_ctx = _gw_seen[0]


def _gw_buys(short_k):
    """What the planner buys for a tank that walks to ``short_k`` under a flat requirement until it is charged, from a warm start."""
    def walk(temps, start, plan, *_, **__):
        temps[start + 1:] = 60.0 if plan.any() else -short_k
    n = _gw_ctx.n_steps
    with _gw_mk.patch.object(_gw_planner, "_dhw_extend_temps", walk):
        return float(_gw_real(_gw_planner, _gw_ctx, 60.0, np.zeros(n), np.zeros(n), np.full(n, 70.0)).sum())


R.check("the greedy hot-water planner buys on the walked tank, not on the one it started from, and a tank at the tolerance itself is served",
        _gw_buys(1.0) > 0.0 == _gw_buys(_gw_dp.SHORTFALL_K), repr((_gw_buys(1.0), _gw_buys(_gw_dp.SHORTFALL_K))))

R.section("R12-SURVIVORS-B1: dhw_planner boundary and guard checks")



_s1d_ref = _sc_planner()
_s1d_mcls = type(_s1d_ref.model)
_s1d_pcls = type(_s1d_ref.model.params)
_s1d_ccls = type(_s1d_ref.config)


def _s1d_planner(**pk):
    return _sc_dp.DhwPlanner(_s1d_mcls(_s1d_pcls(dhw_enabled=True, **pk)), _s1d_ccls(horizon_hours=24, time_step_minutes=15), None, None)


def _s1d_h(n, dt=0.25, init_t=45.0, hrs=0.0, ext=False, prices=None):
    return SimpleNamespace(
        initial_state=SimpleNamespace(
            room_temperature=20.0, slab_temperature=20.0, dhw_temperature=init_t,
            dhw_hours_since_legionella=hrs, external_heat_active=ext, peak_guard_active=False, dhw_start_hysteresis_k=None, dhw_setpoint_grid=None, dhw_charge_under_way=True,
        ),
        prices=np.ones(n) if prices is None else prices, n_steps=n, dt=dt, step_hours=np.arange(n) * dt,
        start_time=datetime(2026, 1, 10, 0, 0, tzinfo=UTC),
        outdoor_temps=np.full(n, 5.0), wind_speeds=np.zeros(n), precipitation=np.zeros(n),
        solar_radiation=np.zeros(n), external_heat_kw=None, valve_targets=None, humidity=None,
        dhw_pins=None, step_weekdays=None, holiday_flags=None,
    )


def _s1d_try(fn, *args, **kw):
    try:
        return fn(*args, **kw)
    except Exception as err:  # noqa: BLE001 -- exception type is the reading
        return type(err).__name__


class _S1dUnitCop(_s1d_mcls):
    def marginal_cop(self, *args, **kwargs):
        return 1.0

    def compute_cop_dhw(self, *args, **kwargs):
        return 1.0


# _apply_dhw_min_run: CLAMP_DROP 540189d3, CLAMP_DROP 44e7fc37, CMP_BOUND 219aebba (both bounds)
_s1d_p0 = _s1d_planner(dhw_tank_volume=200.0, min_electrical_power=1.0)
_s1d_clip = _s1d_p0._apply_dhw_min_run(np.array([5.0]), 40.0, np.array([10.0]), np.zeros(1), 0.25, 3.0, 1.0, np.array([60.0]))
_s1d_cap = _s1d_p0._apply_dhw_min_run(np.array([0.5]), 40.0, np.array([10.0]), np.zeros(1), 0.25, 0.8, 3.0, np.array([43.0]))
_s1d_edge = _s1d_p0._apply_dhw_min_run(np.array([1e-6]), 40.0, np.array([10.0]), np.zeros(1), 0.25, 3.0, 1.0, np.array([60.0]))
_s1d_pd = _s1d_planner(dhw_tank_volume=200.0, min_electrical_power=1.0, cop_partload_derate=0.3, pump_max_outlet_c=65.0)
_s1d_eqm = _s1d_pd._apply_dhw_min_run(np.array([1.0, 0.5, 0.5]), 45.0, np.full(3, 10.0), np.zeros(3), 0.25, 0.8, 1.0, np.full(3, 49.1))
R.check(
    "_apply_dhw_min_run clips non-weak plans, caps run_power at p_dhw_max, and keeps both weak-range bounds strict",
    np.array_equal(_s1d_clip, np.array([3.0])) and np.array_equal(_s1d_cap, np.array([0.8]))
    and np.array_equal(_s1d_edge, np.array([1e-6])) and np.array_equal(_s1d_eqm, np.array([0.8, 0.0, 0.0])),
    f"clip={_s1d_clip} cap={_s1d_cap} edge={_s1d_edge} eqm={_s1d_eqm}",
)

# _dhw_legionella_due: CMP_BOUND dfc0f176, CMP_BOUND e14c5dd0, CLAMP_DROP 29c2028d (max(first + 1, ...))
_s1d_pl = _s1d_planner(dhw_legionella_enabled=True, dhw_legionella_interval_days=7.0, dhw_legionella_temp=60.0)
_s1d_due0 = _s1d_pl._dhw_legionella_due(
    _s1d_h(0, hrs=200.0), params=_s1d_pl.model.params, hours_mod=np.zeros(0),
    draw_rates=np.zeros(0), ready_temps=np.zeros(0), p_dhw_run=3.0, dhw_prices=np.zeros(0))
_s1d_pli = _s1d_planner(dhw_legionella_enabled=True, dhw_legionella_interval_days=0.0, dhw_legionella_temp=60.0)
_s1d_duei = _s1d_pli._dhw_legionella_due(
    _s1d_h(4, hrs=0.0), params=_s1d_pli.model.params, hours_mod=np.arange(4) * 0.25,
    draw_rates=np.zeros(4), ready_temps=np.full(4, 40.0), p_dhw_run=3.0, dhw_prices=np.ones(4))
_s1d_pld = _s1d_planner(dhw_legionella_enabled=True, dhw_legionella_interval_days=1.0, dhw_legionella_temp=60.0, dhw_tank_volume=50.0)
_s1d_dued = _s1d_pld._dhw_legionella_due(
    _s1d_h(6, dt=1.0, init_t=62.0, hrs=21.0), params=_s1d_pld.model.params, hours_mod=np.arange(6.0),
    draw_rates=np.zeros(6), ready_temps=np.full(6, 40.0), p_dhw_run=3.0, dhw_prices=np.array([5.0, 5.0, 1.0, 5.0, 5.0, 5.0]))
R.check(
    "_dhw_legionella_due skips zero horizons and non-positive intervals, and shops up to deadline_step",
    _s1d_due0 == (False, None, None) and _s1d_duei == (False, None, None) and _s1d_dued == (True, 2.0, 2),
    f"n0={_s1d_due0} i0={_s1d_duei} shop={_s1d_dued}",
)

# _dhw_legionella_ceilings: CLAMP_DROP cb09571d, CMP_BOUND 8496f2c5 (c_dhw > 0 and n_steps > 0)
_s1d_pleak = _s1d_planner(dhw_tank_volume=10.0, dhw_cooling_rate=100.0, dhw_setpoint=55.0, dhw_legionella_temp=65.0)
_s1d_cleak = _s1d_try(
    _s1d_pleak._dhw_legionella_ceilings, _s1d_h(4, dt=10.0),
    draw_rates=np.zeros(4), floor_temps=np.full(4, 40.0), p_dhw_run=3.0,
    legionella_due=True, legionella_hour=20.0, legionella_step=2)
_s1d_pzc = _s1d_planner(dhw_tank_volume=0.0, dhw_setpoint=55.0, dhw_legionella_temp=65.0)
_s1d_czc = _s1d_try(
    _s1d_pzc._dhw_legionella_ceilings, _s1d_h(3),
    draw_rates=np.zeros(3), floor_temps=np.full(3, 40.0), p_dhw_run=3.0,
    legionella_due=True, legionella_hour=0.25, legionella_step=1)
_s1d_pzn = _s1d_planner(dhw_tank_volume=200.0, dhw_setpoint=55.0, dhw_legionella_temp=65.0)
_s1d_czn = _s1d_try(
    _s1d_pzn._dhw_legionella_ceilings, _s1d_h(0),
    draw_rates=np.zeros(0), floor_temps=np.zeros(0), p_dhw_run=3.0,
    legionella_due=True, legionella_hour=0.0, legionella_step=0)
R.check(
    "_dhw_legionella_ceilings floors zero decay in run-up walk and skips zero-capacity or empty horizons",
    not isinstance(_s1d_cleak, str) and not isinstance(_s1d_czc, str) and np.all(_s1d_czc.max_temp == 55.0)
    and not isinstance(_s1d_czn, str) and _s1d_czn.max_temp.size == 0,
    f"leak={type(_s1d_cleak).__name__} zc={type(_s1d_czc).__name__} zn={type(_s1d_czn).__name__}",
)

# _build_dhw_requirements: CLAMP_DROP 051a1593 (2 h horizon bounds) and GUARD_OFF 71cd0ad3 (legionella kept)
_s1d_pr = np.full(16, 5.0)
_s1d_pr[1] = 0.1
_s1d_pr[8] = 0.1
_s1d_pe = _s1d_planner(
    dhw_tank_volume=500.0, dhw_min_temp=40.0, dhw_idle_min_temp=39.5, dhw_setpoint=55.0,
    dhw_daily_consumption=0.0, dhw_cooling_rate=0.5, dhw_windows=[(0.25, 0.5), (2.0, 2.25)],
    dhw_legionella_enabled=False,
)
_s1d_r0 = _s1d_pe._build_dhw_requirements(_s1d_h(16, init_t=39.9, ext=False, prices=_s1d_pr), p_max=3.0)[0].schedule
_s1d_r1 = _s1d_pe._build_dhw_requirements(_s1d_h(16, init_t=39.9, ext=True, prices=_s1d_pr), p_max=3.0)[0].schedule
_s1d_prl = np.full(16, 5.0)
_s1d_prl[2] = 0.1
_s1d_pel = _s1d_planner(
    dhw_tank_volume=1000.0, dhw_min_temp=40.0, dhw_idle_min_temp=40.0, dhw_setpoint=55.0,
    dhw_daily_consumption=0.0, dhw_cooling_rate=0.0,
    dhw_legionella_enabled=True, dhw_legionella_interval_days=1.0, dhw_legionella_temp=60.0,
)
_s1d_pr8 = np.full(16, 5.0)
_s1d_pr8[1] = 0.2
_s1d_pr8[8] = 0.1
_s1d_p8 = _s1d_planner(
    dhw_tank_volume=1500.0, dhw_min_temp=40.0, dhw_idle_min_temp=39.5, dhw_setpoint=55.0,
    dhw_daily_consumption=0.0, dhw_cooling_rate=0.0, dhw_windows=[(0.25, 0.5), (2.25, 2.5)],
    dhw_legionella_enabled=False, dhw_window_ready_energy={"02:15-02:30": (0.5, 10)},
)
_s1d_r8 = _s1d_p8._build_dhw_requirements(_s1d_h(16, init_t=39.9, ext=True, prices=_s1d_pr8), p_max=3.0)[0].schedule
_s1d_rl = _s1d_pel._build_dhw_requirements(_s1d_h(16, init_t=59.6, hrs=23.0, ext=True, prices=_s1d_prl), p_max=3.0)[0]
R.check(
    "external heat suppresses covered DHW slots inside the 2 h horizon only, and never the legionella step",
    _s1d_r0[1] > 0.0 and _s1d_r1[1] == 0.0 and _s1d_r8[8] > 0.0
    and _s1d_rl.legionella_step == 2 and _s1d_rl.schedule[2] > 0.0,
    f"r0[1]={_s1d_r0[1]:.3f} r1[1]={_s1d_r1[1]:.3f} r8[8]={_s1d_r8[8]:.3f} leg=({_s1d_rl.legionella_step}, {_s1d_rl.schedule[2]:.3f})",
)

# _repair_dhw_floor: CMP_BOUND 0de93a6e, CMP_BOUND aacbbc1b, CLAMP_DROP 388b55d0, CMP_BOUND e477a434
_s1d_pu = _s1d_pcls(
    dhw_enabled=True, dhw_tank_volume=200.0, min_electrical_power=1.0, dhw_cooling_rate=0.0,
    dhw_inlet_temp=0.0, dhw_inlet_seasonal_amplitude=0.0, dhw_inlet_current=0.0, tank_room_temp=0.0,
)
_s1d_cu = _s1d_pu.dhw_store.capacity_kwh_per_c
_s1d_plu = _sc_dp.DhwPlanner(_S1dUnitCop(_s1d_pu), _s1d_ccls(horizon_hours=24, time_step_minutes=15), None, None)
_s1d_pmax_e = ((1.0 - 1.5e-9) * _s1d_cu / _s1d_cu) + 1e-9
_s1d_c2 = _sc_ctx(prices=np.array([1.0, 5.0]), outdoor=np.array([10.0, 10.0]), n=2, dt=_s1d_cu, c_dhw=_s1d_cu, p_dhw_max=3.0, min_run_power=1.0, params=_s1d_pu)
_s1d_c2 = _dh_replace(_s1d_c2, store=_dh_replace(_s1d_c2.store, ua_kw_per_c=0.0, inlet_c=0.0, ambient_c=0.0))
_s1d_got_0de = _s1d_plu._repair_dhw_floor(_dh_replace(_s1d_c2, min_run_power=0.001), plan=np.array([0.0, 0.0]), initial_temp=0.0, draw_rates=np.zeros(2), requirement=np.array([0.0, 1.0]), max_temp=np.array([0.01, 5.0]))
_s1d_got_aac = _s1d_plu._repair_dhw_floor(_s1d_c2, plan=np.array([0.0, 0.0]), initial_temp=0.0, draw_rates=np.zeros(2), requirement=np.array([0.0, 1.0 - 1e-9]), max_temp=np.array([5.0, 1.0 - 1e-9]))
_s1d_got_slv = _s1d_plu._repair_dhw_floor(_dh_replace(_s1d_c2, p_dhw_max=_s1d_pmax_e), plan=np.array([0.0, 0.0]), initial_temp=0.0, draw_rates=np.zeros(2), requirement=np.array([0.0, 1.0 - 1.5e-9]), max_temp=np.array([5.0, 1.0 - 1.5e-9]))
R.check(
    "_repair_dhw_floor enforces exact room_c, min_run_power - 1e-9, and runnable headroom boundaries",
    _s1d_got_0de[0] == 0.0 and _s1d_got_aac[0] == 1.0 - 1e-9 and _s1d_got_slv[0] == _s1d_pmax_e,
    f"0de={_s1d_got_0de[0]!r} aac={_s1d_got_aac[0]!r} slv={_s1d_got_slv[0]!r}",
)

import asyncio as _r12d_aio  # noqa: E402
from heatpump_optimizer import const as _r12d_c  # noqa: E402
_r12d_sw = _dh_dis.DisinfectionSwitch({_r12d_c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.new"}, lambda *a, **k: None, lambda e: None)
_r12d_sw.owned = ["switch.old"]
_r12d_sw._readings = {"switch.old": (None, "unavailable")}
_r12d_t0 = datetime(2026, 6, 1, 12, 0, tzinfo=UTC)
_r12d_aio.run(_r12d_sw.release(_r12d_t0))
_r12d_waiting = (_r12d_sw.owned == ["switch.old"] and _r12d_sw.lost == [])
_r12d_aio.run(_r12d_sw.release(_r12d_t0 + timedelta(minutes=_r12d_c.DHW_DISINFECTION_LOST_MINUTES)))
R.check(
    "a non-configured owned switch that stays unavailable ages out and is recorded as lost",
    _r12d_waiting and _r12d_sw.owned == [] and _r12d_sw.lost == ["switch.old"],
    f"waiting={_r12d_waiting} owned={_r12d_sw.owned} lost={_r12d_sw.lost}",
)


# R12-SEAM-solver-tank-credit 0 & R12-OWNER-COMBI-LAYERED 2: 23 C ceiling cell (0.5/1.5 vs 0.1/6.0)
# and winter hot water with a small direct group on a layered combi store.
_r12c_base = {
    "house_heat_loss_coefficient": 0.15, "house_thermal_mass": 8.0, "slab_thermal_mass": 5.0,
    "heat_pump_max_power": 5.0, "dhw_enabled": True, "dhw_setpoint": 50.0, "dhw_min_temperature": 45.0,
    "dhw_daily_consumption": 150.0, "dhw_windows": "06:00-08:30, 17:00-22:00",
    "mixing_valve_mode": "smart_write", "dhw_legionella_enabled": False,
}
from heatpump_optimizer import thermal_model as _r12c_tm  # noqa: E402
_r12c_p = ThermalParameters.from_config(_r12c_tm.store_as_two_tanks({
    **_r12c_base, "dhw_combi_tank_enabled": True, "dhw_combi_tank_type": "internal_coil",
    "buffer_tank_volume": 500.0, "combi_potable_volume_l": 20.0,
}))
_r12c_sep = ThermalParameters.from_config({**_r12c_base, "dhw_tank_volume": 200.0, "buffer_tank_volume": 300.0})
_r12c_cfg = OptimizationConfig(target_temp=21.0, min_temp=20.0, max_temp=23.0, horizon_hours=24, time_step_minutes=30)
_r12c_noceil = OptimizationConfig(target_temp=21.0, min_temp=20.0, max_temp=30.0, horizon_hours=24, time_step_minutes=30)
_r12c_served = {}
for _r12c_lbl, _r12c_prm, _r12c_oc, _r12c_lo, _r12c_hi in (
    ("combi_0.5/1.5", _r12c_p, _r12c_cfg, 0.5, 1.5),
    ("combi_0.1/6.0", _r12c_p, _r12c_cfg, 0.1, 6.0),
    ("sep_0.5/1.5", _r12c_sep, _r12c_cfg, 0.5, 1.5),
    ("combi_noceil", _r12c_p, _r12c_noceil, 0.5, 1.5),
):
    _r12c_px = np.array([_r12c_lo if (i // 2) < 6 or (i // 2) >= 22 else _r12c_hi for i in range(48)], dtype=float)
    _r12c_res = HeatPumpOptimizer(ThermalModel(_r12c_prm), _r12c_oc).optimize(inputs=SolveInputs(
        state=ThermalState(room_temperature=21.0, slab_temperature=22.0, dhw_temperature=_r12c_prm.dhw_tank_setpoint,
                           buffer_tank_temperature=35.0, outdoor_temperature=-2.0),
        forecast=ForecastSeries(prices=_r12c_px, outdoor_temps=np.full(48, -2.0),
                                wind_speeds=np.zeros(48), precipitation=np.zeros(48), solar_radiation=np.zeros(48)),
        start_time=datetime(2026, 1, 15, 0, 0)))
    _r12c_tk = np.asarray(_r12c_res.dhw_temp_trajectory, dtype=float)
    # The tap through both windows (06:00-08:30, 17:00-22:00), at the end of each of their steps.
    _r12c_tap = min(float(_r12c_prm.dhw_store.tap_temp_for_store(float(_r12c_tk[i + 1]))) for i in (*range(12, 17), *range(34, 44)))
    # A window opens on a full tank, less at most what one step at the pump's least draw adds (at a COP of 1, the least it can be):
    # nearer full than that no run fits under the set-point.
    _r12c_gap = max(_r12c_prm.dhw_tank_setpoint - float(_r12c_tk[i]) for i in (12, 34))
    _r12c_run = _r12c_prm.min_electrical_power * 0.5 / _r12c_prm.dhw_tank_thermal_mass
    _r12c_served[_r12c_lbl] = (round(_r12c_tap, 3), round(_r12c_gap, 3), round(_r12c_run, 3))
R.check(
    "R12-SEAM-solver-tank-credit 0: under a 23 C room ceiling a combi store gives 45 C at the tap through both windows and opens each on a tank full to "
    "within one least run, at 0.5/1.5 and at 0.1/6.0 prices; null: a separate tank, and no ceiling, do the same",
    all(tap >= 45.0 - 1e-6 and gap <= run for tap, gap, run in _r12c_served.values()),
    str(_r12c_served),
)

def _r12d_grp(gid, share, **kw):
    return {"group_id": gid, "label": gid, "thermal_mass_kwh_per_k": 13.0 * share, "ua_share": share,
            "emitter_share": share, "solar_share": share, "area_share": share, **kw}

_r12d_grps = [_r12d_grp("a", 0.45), _r12d_grp("b", 0.45),
              _r12d_grp("direct", 0.10, thermal_mass_kwh_per_k=0.8, emitter_kind="slab", slab_mass_kwh_per_k=0.5, slab_transfer_kw_per_k=0.1)]
_r12d_p = ThermalParameters.from_config(_r12c_tm.store_as_two_tanks({
    **_r12c_base, "dhw_combi_tank_enabled": True, "dhw_combi_tank_type": "internal_coil",
    "buffer_tank_volume": 500.0, "combi_potable_volume_l": 20.0,
    "topology_layout": "valve_upper_direct_slab", "zone_groups": _r12d_grps,
}))
_r12d_ref_p = ThermalParameters.from_config(_r12c_tm.store_as_two_tanks({
    **_r12c_base, "dhw_combi_tank_enabled": True, "dhw_combi_tank_type": "internal_coil",
    "buffer_tank_volume": 500.0, "combi_potable_volume_l": 20.0,
    "zone_groups": [_r12d_grp("a", 0.5), _r12d_grp("b", 0.5)],
}))
_r12d_px = np.array([0.6 if h < 6 else 2.0 if h < 10 else 0.8 if h < 15 else 1.8 if h < 21 else 1.2 for h in np.arange(48) * 0.5])
_r12d_st = ThermalState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                        slab_temperature=22.0, dhw_temperature=48.0, buffer_tank_temperature=35.0, outdoor_temperature=-10.0)
_r12d_fc = ForecastSeries(prices=_r12d_px, outdoor_temps=np.full(48, -10.0),
                          wind_speeds=np.zeros(48), precipitation=np.zeros(48), solar_radiation=np.zeros(48))
_r12d_res = HeatPumpOptimizer(ThermalModel(_r12d_p), _r12c_cfg).optimize(inputs=SolveInputs(state=_r12d_st, forecast=_r12d_fc, start_time=datetime(2026, 1, 15, 0, 0)))
_r12d_ref = HeatPumpOptimizer(ThermalModel(_r12d_ref_p), _r12c_cfg).optimize(inputs=SolveInputs(state=_r12d_st, forecast=_r12d_fc, start_time=datetime(2026, 1, 15, 0, 0)))
_r12d_tap_miss = sum(max(0.0, 45.0 - _r12d_p.dhw_store.tap_temp_for_store(float(t))) * 0.5 for t in _r12d_res.dhw_temp_trajectory[1:])
_r12d_ref_miss = sum(max(0.0, 45.0 - _r12d_ref_p.dhw_store.tap_temp_for_store(float(t))) * 0.5 for t in _r12d_ref.dhw_temp_trajectory[1:])
_r12d_z_max = max(max(v) for v in (_r12d_res.zone_temps or {}).values())
_r12d_z_min = min(min(v) for v in (_r12d_res.zone_temps or {}).values())
R.check(
    "R12-OWNER-COMBI-LAYERED 2: winter combi store with a small direct group serves hot water as well as without it while no room overheats",
    _r12d_z_max <= 23.0 and _r12d_z_min >= 18.5 and _r12d_tap_miss <= _r12d_ref_miss + 2.0 and _r12d_tap_miss < 35.0,
    f"z={_r12d_z_min:.2f}..{_r12d_z_max:.2f} tap_miss={_r12d_tap_miss:.2f} ref_miss={_r12d_ref_miss:.2f}",
)


# R12-OWNER-COMBI-LAYERED B1: due disinfection on a combi store is held to buffer_max_temp & pump_max_outlet_c
# (same shared limit rule as dhw_tank_setpoint), and running_cycle.judge warns when target is not reached.
from heatpump_optimizer import running_cycle as _b1_rc  # noqa: E402
_b1_base = {
    "dhw_enabled": True, "combi_store": "layered", "buffer_tank_volume": 500.0, "dhw_tank_volume": 250.0,
    "mixing_valve_mode": "manual", "dhw_legionella_enabled": True, "dhw_legionella_temp": 60.0,
    "dhw_setpoint": 45.0, "dhw_min_temperature": 40.0, "combi_dhw_effectiveness": 0.85,
}
_b1_p50 = ThermalParameters.from_config({**_b1_base, "buffer_max_temperature": 50.0})
_b1_p55 = ThermalParameters.from_config({**_b1_base, "buffer_max_temperature": 55.0})
_b1_pout = ThermalParameters.from_config({**_b1_base, "buffer_max_temperature": 70.0, "heat_pump_max_outlet_temp": 55.0})
_b1_p70 = ThermalParameters.from_config({**_b1_base, "buffer_max_temperature": 70.0})
_b1_psep = ThermalParameters.from_config({**{k: v for k, v in _b1_base.items() if k != "combi_store"}, "buffer_max_temperature": 55.0})
_b1_res55 = HeatPumpOptimizer(ThermalModel(_b1_p55), OptimizationConfig()).optimize(inputs=SolveInputs(
    state=ThermalState(room_temperature=21.0, slab_temperature=23.0, dhw_temperature=45.0, buffer_tank_temperature=35.0,
                       outdoor_temperature=0.0, dhw_hours_since_legionella=1000.0),
    forecast=ForecastSeries(prices=np.full(96, 1.0), outdoor_temps=np.zeros(96), wind_speeds=np.zeros(96),
                            precipitation=np.zeros(96), solar_radiation=np.zeros(96)),
    start_time=datetime(2026, 1, 15, 0, 0)))
_b1_peak55 = max(_b1_res55.dhw_temp_trajectory)
_b1_v_buf = _b1_rc.judge(peak=_b1_peak55, target=60.0, why="ended", cause=None, unhonoured=False, probe=True, pending=False, attempt_peak=None, margin_k=2.0)
_b1_v_out = _b1_rc.judge(peak=55.0, target=60.0, why="ended", cause=None, unhonoured=False, probe=True, pending=False, attempt_peak=None, margin_k=2.0, limits_c=(55.0, None))
R.check(
    "R12-OWNER-COMBI-LAYERED B1: combi disinfection respects buffer_max_temp & pump_max_outlet_c, null controls reach 60 C, and running_cycle warns when short",
    _b1_p50.dhw_cycle_temp == 50.0 and _b1_p55.dhw_cycle_temp == 55.0 and _b1_pout.dhw_cycle_temp == 55.0
    and _b1_p70.dhw_cycle_temp == 60.0 and _b1_psep.dhw_cycle_temp == 60.0
    and _b1_peak55 <= 55.05 and _b1_v_buf.stamp and _b1_v_buf.log is not None and _b1_v_out.notice == "max_outlet",
    f"c50={_b1_p50.dhw_cycle_temp} c55={_b1_p55.dhw_cycle_temp} cout={_b1_pout.dhw_cycle_temp} c70={_b1_p70.dhw_cycle_temp} csep={_b1_psep.dhw_cycle_temp} peak55={_b1_peak55:.2f}",
)

# A pump mode without hot water runs no disinfection cycle, so the plan names none, on a combi store as on a tank of its own.
_nohw_base = {**_r12c_base, "dhw_legionella_enabled": True, "dhw_legionella_temp": 60.0, "heat_pump_max_power": 6.0}
_nohw = {}
for _nohw_lbl, _nohw_cfg in (
    ("combi", _r12c_tm.store_as_two_tanks({**_nohw_base, "dhw_combi_tank_enabled": True, "buffer_tank_volume": 500.0, "combi_potable_volume_l": 40.0})),
    ("separate", {**_nohw_base, "dhw_tank_volume": 270.0, "buffer_tank_volume": 270.0}),
):
    for _nohw_mode in (True, False):
        _nohw_r = HeatPumpOptimizer(ThermalModel(ThermalParameters.from_config(_nohw_cfg)), OptimizationConfig()).optimize(inputs=SolveInputs(
            state=ThermalState(room_temperature=21.0, slab_temperature=23.0, dhw_temperature=45.0, buffer_tank_temperature=35.0,
                               outdoor_temperature=-8.0, dhw_hours_since_legionella=1000.0),
            forecast=ForecastSeries(prices=np.where(np.arange(96) < 32, 0.8, 1.6), outdoor_temps=np.full(96, -8.0), wind_speeds=np.zeros(96),
                                    precipitation=np.zeros(96), solar_radiation=np.zeros(96)),
            start_time=datetime(2026, 1, 15, 0, 0), limits=SolveLimits(dhw_blocked=_nohw_mode)))
        _nohw[_nohw_lbl, _nohw_mode] = (_nohw_r.predictive_info["dhw_legionella_due"], _nohw_r.predictive_info["dhw_legionella_step_hour"],
                                        round(float(np.sum(_nohw_r.dhw_power_schedule)) / 4, 2), round(float(max(_nohw_r.dhw_temp_trajectory)), 1))
R.check(
    "a pump mode without hot water plans no disinfection cycle and names none, on a combi store and on a tank of its own; null: with hot water the same due cycle is named, and reaches 60 C",
    all(_nohw[t, True][:3] == (False, None, 0.0) and _nohw[t, False][0] is True and _nohw[t, False][1] is not None and _nohw[t, False][3] >= 59.9
        for t in ("combi", "separate")),
    str(_nohw),
)

# R3 F3: combi store maximum below disinfection temp raises store_max notice, not max_outlet.
def _r3f3_notice(buffer_max_c, outlet_c=None):
    extra = {"combi_store": "layered", "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0,
             "buffer_max_temperature": buffer_max_c, "dhw_enabled": True, "dhw_legionella_enabled": True, "dhw_legionella_temp": 60.0}
    if outlet_c is not None:
        extra["heat_pump_max_outlet_temp"] = outlet_c
    rig, guard = _r12_guard(dhw_free_disinfection_enabled=True, **extra)
    rig.params = ThermalParameters.from_config({**rig.config, **extra})
    rig.shown = False
    guard.counted_from = _R12_T0 - timedelta(days=8)
    rig.start(53.0)
    rig.at(0.5, 53.0)
    found = [i[2] for i in getattr(rig.hass, "issues", []) if i[1] == "dhw_legionella_unreachable"]
    ph = found[-1]["translation_placeholders"] if found else {}
    return guard.attempt_stalled, rig.notice(), ph.get("store_max"), ph.get("max_outlet")


_r3f3_store_only = _r3f3_notice(55.0, None)
_r3f3_outlet_lower = _r3f3_notice(55.0, 50.0)
_r3f3_store_lower = _r3f3_notice(50.0, 55.0)
_r3f3_null = _r3f3_notice(65.0, None)
R.check(
    "R3 F3: combi store max below disinfection temp raises store_max (not max_outlet); lower of the two wins; null control 65 C raises neither",
    _r3f3_store_only == (True, _R12_KEY + "store_max", "55", None)
    and _r3f3_outlet_lower == (True, _R12_KEY + "max_outlet", None, "50")
    and _r3f3_store_lower == (True, _R12_KEY + "store_max", "50", None)
    and _r3f3_null[1] not in (_R12_KEY + "store_max", _R12_KEY + "max_outlet")
    and _r3f3_null[2] is None and _r3f3_null[3] is None,
    f"store_only={_r3f3_store_only} outlet_lower={_r3f3_outlet_lower} store_lower={_r3f3_store_lower} null={_r3f3_null}",
)

# The tank's own reheat before a stated return (#4749): the estimate against the
# tank model stepped at the power the plan runs a block at, and the start signal's memory.
from heatpump_optimizer.dhw_charges import run_levels as _tr_levels


def _tr_model(litres=200.0, max_kw=2.0, **kw):
    return ThermalModel(ThermalParameters(
        dhw_enabled=True, dhw_tank_volume=litres, dhw_min_temp=45.0, max_electrical_power=max_kw, **kw))


def _tr_stepped(model, outdoor_c):
    """Hours the tank model itself needs at the plan's run power from 22 C to where the tap has its minimum."""
    p, tank, hours = model.params, 22.0, 0.0
    run_kw = _tr_levels(p.max_electrical_power, p.min_electrical_power, False, None, None)[0]
    while tank < p.dhw_store.store_temp_for_tap(p.dhw_min_temp) and hours < 40.0:
        heat = _lim_tm.dhw_charge_kw(model, tank, run_kw, outdoor_c, dt_hours=0.05)
        tank, hours = _lim_tm.store_step(p.dhw_store, tank, heat, 0.0, 20.0, 0.05)[0], hours + 0.05
    return hours


# (estimate, stepped) per store and outdoor temperature. A combi store of the
# kind ``uniform`` warms its tap through an exchanger and gives 0.7 of a charge
# to its heating part; an outlet limit also slows a charge near it. The upper
# bound is the estimate's one simplification: it takes the COP of the reheat's
# end for all of it, 2 to 31 % over in these rows and most in mild weather.
_TR_COMBI = {"one_store": True, "dhw_effectiveness": 0.85, "dhw_charge_below": 0.7}
_tr_rows = {
    (name, out): (_dh_away.tank_recovery_hours(model, ThermalState(dhw_temperature=22.0, outdoor_temperature=out)),
                  _tr_stepped(model, out))
    for name, model in {
        "separate": _tr_model(), "uniform": _tr_model(**_TR_COMBI),
        "uniform, limited outlet": _tr_model(**_TR_COMBI, pump_max_outlet_c=60.0, charge_offset_dhw_k=8.0),
        "tank in tank": _tr_model(one_store=True, dhw_effectiveness=0.85), "uniform, long": _tr_model(300.0, **_TR_COMBI),
    }.items() for out in (15.0, -10.0)}
R.check(
    "#4749: the reheat estimate covers the tank stepped at the plan's power, a combi store's share and exchanger counted, by at most 35 %",
    all(real <= est <= 1.35 * real for est, real in _tr_rows.values()),
    str({k: (round(e, 2), round(r, 2)) for k, (e, r) in _tr_rows.items()}),
)
# A tap minimum of 45 C asks more of the store behind an exchanger, at every share.
_tr_plain = _dh_away.tank_recovery_hours(
    _tr_model(dhw_charge_below=0.7), ThermalState(dhw_temperature=46.0, outdoor_temperature=15.0))
_tr_coil = _dh_away.tank_recovery_hours(
    _tr_model(**_TR_COMBI), ThermalState(dhw_temperature=46.0, outdoor_temperature=15.0))
R.check(
    "#4749: a store at 46 C still needs a reheat for a 45 C tap behind an exchanger, and null control: none without one",
    _tr_coil > 0.5 and _tr_plain == 0.0, f"{_tr_coil:.2f} h, {_tr_plain:.2f} h",
)
_tr_cold = ThermalState(dhw_temperature=22.0, outdoor_temperature=15.0)
_tr_capped = [_dh_away.tank_recovery_hours(_tr_model(max_kw=kw, **_TR_COMBI), _tr_cold) for kw in (0.05, 0.0)]
R.check(
    "#4749: a pump too weak for the reheat, or of no power, starts at the 24 h limit",
    _tr_capped == [_dh_away.MAX_RECOVERY_HOURS] * 2, str(_tr_capped),
)
# The power is the planner's whole expression: 0.8 of nameplate (1.6 kW), the
# pump's minimum where that is higher, and never under 0.1 kW.
_tr_kwh = [kw * _dh_away.tank_recovery_hours(_tr_model(max_kw=top, min_electrical_power=low), _tr_cold)
           for kw, top, low in ((1.6, 2.0, 1.0), (1.9, 2.0, 1.9), (0.1, 0.1, 0.0))]
R.check(
    "#4749: the estimate runs at the planner's level, also where the pump's minimum or the 0.1 kW floor sets it",
    max(_tr_kwh) - min(_tr_kwh) < 1e-6 and _tr_kwh[0] > 1.0, str(_tr_kwh),
)
_tr_low = _tr_model()
with _lim_mock.patch.object(_tr_low, "compute_cop_dhw", side_effect=(0.5, 1.0)):
    _tr_floor = [_dh_away.tank_recovery_hours(_tr_low, _tr_cold) for _ in range(2)]
R.check("#4749: a COP under 1 is estimated as 1, the resistive heat", _tr_floor[0] == _tr_floor[1] > 1.0, str(_tr_floor))

_TR_NOW = datetime(2026, 5, 14, 12, 0, tzinfo=UTC)


def _tr_signal(hours, tank_c, held, moved_h=0.0, stated=True):
    """The away state ``hours`` before a return, resolved after ``held``."""
    back = _TR_NOW + timedelta(hours=moved_h) if stated else None
    return _dh_away.with_tank_recovery(
        _dh_away.AwayState(active=True, return_time=back, hours_until_return=hours if stated else None),
        _tr_model(), ThermalState(dhw_temperature=tank_c, outdoor_temperature=15.0), held)


_tr_none = _dh_away.AwayState()
_tr_on = _tr_signal(1.8, 22.0, _tr_none)
R.check(
    "#4749: a started reheat stays on until the return though the tank warmed faster than estimated",
    _tr_on.dhw_recovery_active and _tr_signal(1.5, 46.0, _tr_on).dhw_recovery_active,
)
_tr_due = _dh_away.RECOVERY_MARGIN_HOURS + _dh_away.tank_recovery_hours(
    _tr_model(), ThermalState(dhw_temperature=22.0, outdoor_temperature=15.0))
R.check(
    "#4749: the reheat starts at its estimate and the margin before the return, not a minute earlier",
    [_tr_signal(h, 22.0, _tr_none).dhw_recovery_active for h in (_tr_due, _tr_due + 1 / 60)] == [True, False],
)
R.check(
    "null control: a warm tank starts none at either of two updates, and a return moved or withdrawn ends the hold",
    [_tr_signal(1.5, 46.0, _tr_signal(1.8, 46.0, _tr_none)).dhw_recovery_active, _tr_signal(9.5, 46.0, _tr_on, moved_h=8.0).dhw_recovery_active,
     _tr_signal(1.5, 46.0, _tr_on, stated=False).dhw_recovery_active] == [False] * 3,
)


def _tr_live():
    """The signal of two live resolves: a cold tank two hours before the return, then a hot one."""
    hass = FakeHass({"calendar.trip": FakeState("on", attributes={
        "end_time": (_dh_dt.now() + timedelta(hours=2)).isoformat()})})
    coord = _DhCoord(hass, FakeEntry(data={
        "away_presence_entity": "calendar.trip", "dhw_enabled": True, "dhw_tank_volume": 300.0, "heat_pump_max_power": 1.5}))
    seen = []
    for tank_c in (22.0, 50.0):
        coord._current_state = ThermalState(
            room_temperature=24.0, slab_temperature=24.0, outdoor_temperature=22.0, dhw_temperature=tank_c)
        _asyncio.run(coord._resolve_away())
        seen.append(coord._away_state.dhw_recovery_active)
    return seen


R.check("#4749: the live resolve hands on the signal it published", _tr_live() == [True, True], str(_tr_live()))

sys.exit(R.close("FEATURE CHECKS (DHW SEAM)"))
