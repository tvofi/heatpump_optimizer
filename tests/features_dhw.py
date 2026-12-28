"""Feature checks of the dhw seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_dhw.py

This is the `dhw` seam's script. The frozen feature script takes no new span
and no new line (dev/audit/harnesses/features_freeze.py). The legionella
cycle's R11 checks run here instead, in their own process, over fixtures built
below: a switch that reverts or refuses, a coordinator on a fake bus, and the
planner's block of a cycle.
"""
from __future__ import annotations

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
from heatpump_optimizer.dhw_charges import off_for_a_cycle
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
def _dh_judge(unhonoured, held=False) -> tuple[_dh_leg_mod.LegionellaGuard, list]:
    coord = _dh_coord(**(_DH_CFG if unhonoured else {}))
    guard = coord._legionella
    for temp in (50.0, 52.0, 54.0):
        coord._current_action = {"dhw_reason": _DH_LEG}
        _asyncio.run(guard.async_track_cycle(temp))
        if unhonoured:
            guard.disinfect.on_attempts = _dh_dis.ON_ATTEMPTS_PER_BOOST
            guard.disinfect.reverted = True
        if held:
            guard.disinfect.memo = True
    if held:
        real_now = _dh_dt.now
        t0 = real_now()
        _dh_dt.now = lambda: t0 + timedelta(hours=DHW_LEGIONELLA_BOOST_MAX_HOURS + 0.1)
    coord._current_action = {"dhw_reason": "idle"}
    try:
        _asyncio.run(guard.async_track_cycle(54.0))
    finally:
        if held:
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


# R11: a started boost is held open, with a probe, until the observer credits
# it or the bound closes it, though the plan has stopped commanding it.
def _dh_run(probe, steps, control=False, memo=True):
    """steps: (hours from t0, plan reason or 'credit', tank temp)."""
    coord = _dh_coord(**(_DH_CFG if control else {}))
    if not probe:
        _dh_without_probe(coord)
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
_dh_g, _dh_seen, _ = _dh_run(True, _dh_first + _dh_moved, control=True, memo=False)
R.check(
    "R11 null control: probe and control but the switch did not hold closes at the first idle follow, with an attempt",
    _dh_seen[1][0] is False and _dh_seen[1][1] is not None
    and not _dh_g.boost_active and _dh_g.attempt is not None,
    f"seen={_dh_seen}",
)
_dh_g, _dh_seen, _ = _dh_run(True, _dh_first + _dh_moved)
R.check(
    "R11 null control: probe in observe mode closes at the first idle follow, with an attempt",
    _dh_seen[1][0] is False and _dh_seen[1][1] is not None
    and not _dh_g.boost_active and _dh_g.attempt is not None,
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


def _sc_min_run(initial_temp):
    """``(extend calls, per-slot checks, raised slots)`` for twelve weak slots."""
    planner = _sc_planner()
    model = planner.model
    plan = np.zeros(_SC_N)
    plan[4::8] = 0.05
    calls = {"extend": 0, "fits": 0}
    extend, fits = model.extend_dhw_temps, planner._dhw_raise_fits

    def extend_spy(*args, **kwargs):
        calls["extend"] += 1
        return extend(*args, **kwargs)

    def fits_spy(*args, **kwargs):
        calls["fits"] += 1
        return fits(*args, **kwargs)

    model.extend_dhw_temps, planner._dhw_raise_fits = extend_spy, fits_spy
    out = planner._apply_dhw_min_run(
        plan, initial_temp, np.full(_SC_N, 5.0), np.zeros(_SC_N), 0.25, 3.0, 0.5,
        np.full(_SC_N, 55.0))
    return calls["extend"], calls["fits"], int(np.sum(out == 0.5))


_sc_cold = _sc_min_run(20.0)
R.check(
    "#4724: when raising every weak slot at once fits, the repair simulates the plan "
    "and the joint raise and checks no slot alone",
    _sc_cold == (2, 0, 12), f"(extends, slot checks, raised)={_sc_cold}",
)
_sc_warm = _sc_min_run(55.0)
R.check(
    "#4724 null control: a tank at its ceiling takes the per-slot loop, one check per weak slot",
    _sc_warm[1] == 12 and _sc_warm[0] > 2 and _sc_warm[2] < 12,
    f"(extends, slot checks, raised)={_sc_warm}",
)

# --- #4437: a set-back solve plans no hot-water draws -----------------------
_aw_away = _dh_away.AwayState(active=True, target_temperature=16.0, dhw_min_temperature=20.0)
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
    "combi store": {**_aw_valve, "dhw_combi_tank_enabled": True, "combi_potable_volume_l": 40.0,
                    "buffer_tank_volume": 500.0},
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
    params = ThermalParameters(**_aw_base, **_aw_setups[setup])
    cfg_bands, dhw_bands = _dh_away.solve_bands(cfg, params, state)
    params, cfg = _dh_replace(params, **dhw_bands), _dh_replace(cfg, **cfg_bands)
    wood = {"wood_tank_temperature": 20.0} if params.wood_tank_configured else {}
    result = HeatPumpOptimizer(ThermalModel(params), cfg).optimize(inputs=SolveInputs(
        state=ThermalState(
            room_temperature=21.0, slab_temperature=23.0, dhw_temperature=tank,
            buffer_tank_temperature=tank if params.combi_tank_active else 35.0,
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
        _aw_home > 0.5 and _aw_hp.combi_tank_active == (_aw_name == "combi store")
        and _aw_hp.dhw_coil_active == (_aw_name == "wood tank with coil"),
        f"home {_aw_home:.3f} kWh",
    )
    _, _aw_cold, _aw_top = _aw_plan(_aw_name, _aw_away, tank=15.0)
    R.check(
        f"#4437 ({_aw_name}): away, a tank under the away minimum is still charged to it",
        _aw_cold > 0.0 and _aw_top >= 20.0, f"{_aw_cold:.3f} kWh to {_aw_top:.1f} C",
    )
    # Judged by the rule that credits a cycle: a combi store gives the house heat while it charges, so its published
    # peak stands a little under the temperature. The heat bought is both circuits', one of which may fill the store.
    _aw_days = [_aw_solve(_aw_name, state, hours_since=1000.0)[2] for state in (_aw_away, None)]
    _aw_top = float(max(_aw_days[0].dhw_temp_trajectory))
    _aw_sum = [float(np.sum(r.power_schedule) + np.sum(r.dhw_power_schedule)) / 4.0 for r in _aw_days]
    R.check(
        f"#4437 ({_aw_name}): away, a due legionella cycle reaches a temperature that credits it, on less energy than at home",
        _aw_top >= _aw_hp.dhw_legionella_temp - _dh_leg_mod.CREDIT_INSTANT_MARGIN_K and 0.0 < _aw_sum[0] < _aw_sum[1],
        f"{_aw_sum[0]:.3f} kWh to {_aw_top:.2f} C, at home {_aw_sum[1]:.3f} kWh",
    )

# The user's "Highest tank temperature to charge to" on a combi store: the pump's heat stops there from the space side
# too, and only the disinfection cycle's own hot-water charge goes above it.
_, _, _lim_r = _aw_solve("combi store", None, hours_since=1000.0)
_lim_t, _lim_d = np.asarray(_lim_r.dhw_temp_trajectory), np.asarray(_lim_r.dhw_power_schedule)
_lim_up = [(k, round(float(_lim_t[k + 1]), 2)) for k in np.flatnonzero(_lim_d <= 1e-9)
           if _lim_t[k + 1] > max(55.0, _lim_t[k]) + 0.01]
R.check(
    "a combi store after its disinfection cycle: no step without a hot-water charge warms it over the user's 55 C limit",
    float(max(_lim_t)) > 59.0 and _lim_up == [], f"warmed over the limit {_lim_up}, top {max(_lim_t):.2f} C",
)


def _lim_rate(pump_kw, other_kw, tank, flow=30.0, **over):
    """The clamp's (K/h, refused kW) for a tank of 1 kWh/K over one hour, the pump's space heat beside other heat, where
    the emitters need water at ``flow``."""
    p = ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], **over})
    return tuple(round(float(x), 9) for x in tank_charge_rate(p, pump_kw + other_kw, pump_kw, tank, 1.0, 1.0, flow))


R.check(
    "the pump's space heat stops a combi store at the user's limit, or at the pump's outlet or the buffer's maximum where "
    "that is lower; other heat passes the limit up to the buffer's maximum; a store already above it cools as it would",
    _lim_rate(10.0, 0.0, 50.0) == (5.0, 5.0) and _lim_rate(10.0, 0.0, 50.0, pump_max_outlet_c=52.0) == (2.0, 8.0)
    and _lim_rate(10.0, 0.0, 50.0, buffer_max_temp=53.0) == (3.0, 7.0)
    and _lim_rate(0.0, 10.0, 54.0) == (10.0, 0.0) and _lim_rate(4.0, 10.0, 54.0) == (10.0, 4.0)
    and _lim_rate(0.0, 30.0, 54.0) == (16.0, 14.0) and _lim_rate(0.0, -2.0, 58.0) == (-2.0, 0.0),
    "",
)
R.check(
    "null control: a separate hot-water tank leaves the buffer its own maximum",
    _lim_rate(30.0, 0.0, 50.0, dhw_combi_tank_enabled=False) == (20.0, 10.0)
    and ThermalParameters(**_aw_base, mixing_valve_mode="smart_write", buffer_tank_volume=500.0).buffer_store_max_c == 70.0
    and ThermalParameters(**{**_aw_base, **_aw_setups["combi store"]}).buffer_store_max_c == 55.0
    and ThermalParameters(**{**_aw_base, **_aw_setups["combi store"]}, pump_max_outlet_c=50.0).buffer_store_max_c == 50.0,
    "",
)


def _dn_said(setup, **over):
    """Whether the straight-piped floor's repair stands for a house: what ``audit_target`` reports under its id."""
    said = {}
    _dn_mv.audit_target(SimpleNamespace(report=lambda hass, key, wrong, *a: said.update({key: wrong})), None,
                        ThermalParameters(**{**_aw_base, **_aw_setups[setup], **over}))
    return said["combi_store_direct_slab"]


_dn_floor = {"two_zone_enabled": True, "topology_layout_override": "valve_upper_direct_slab"}
_dn_ways = [tuple(ZoneGroupSpec(group_id=g, label=g, bypasses_valve=by and g == "b") for g in ("a", "b")) for by in (True, False)]
R.check(
    "a floor circuit piped straight to a store that also makes the hot water is told so, as the lower floor or as a zone group",
    _dn_said("combi store", **_dn_floor) is True and _dn_said("combi store", zone_groups=_dn_ways[0]) is True,
    "",
)
R.check(
    "null control: with a valve before the floor, a hot-water tank of its own, one zone or no hot water nothing is said",
    [_dn_said("combi store", two_zone_enabled=True), _dn_said("combi store", zone_groups=_dn_ways[1]),
     _dn_said("combi store", **_dn_floor, dhw_combi_tank_enabled=False), _dn_said("combi store", topology_layout_override="valve_upper_direct_slab"),
     _dn_said("combi store", **_dn_floor, dhw_enabled=False)] == [None] * 5,
    "",
)
R.check(
    "where the emitters need water over the user's limit the pump's space heat goes to that and no further, never over "
    "the pump's outlet or the buffer's maximum; a need under the limit moves nothing",
    _lim_rate(20.0, 0.0, 50.0, flow=58.0) == (8.0, 12.0) and _lim_rate(20.0, 0.0, 50.0, flow=58.0, pump_max_outlet_c=56.0) == (6.0, 14.0)
    and _lim_rate(30.0, 0.0, 50.0, flow=80.0) == (20.0, 10.0) and _lim_rate(20.0, 0.0, 50.0, flow=54.0) == (5.0, 15.0),
    "",
)


def _lim_cold(limit, **house):
    """A cold day with a cheap night on a combi store at ``limit``: the kelvin-hours a day under the minimum room
    temperature, the hottest store and the hottest water the emitters ask for."""
    return _lim_cold_full(limit, **house)[:3]


def _lim_cold_full(limit, **house):
    params = ThermalParameters(
        dhw_enabled=True, dhw_tank_volume=200.0, dhw_min_temp=33.0, dhw_setpoint=limit, dhw_windows=[(6.0, 9.0), (17.0, 22.0)],
        dhw_daily_consumption=150.0, max_electrical_power=6.0, heat_loss_coefficient=0.2, **_aw_setups["combi store"], **house)
    model, cfg = ThermalModel(params), OptimizationConfig()
    state = ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=40.0, buffer_tank_temperature=40.0, outdoor_temperature=-15.0,
                         dhw_hours_since_legionella=48.0)
    r = HeatPumpOptimizer(model, cfg).optimize(inputs=SolveInputs(
        state=state, forecast=ForecastSeries(
            prices=np.where(np.arange(96) < 32, 0.4, 2.2), outdoor_temps=np.full(96, -15.0), wind_speeds=np.zeros(96),
            precipitation=np.zeros(96), solar_radiation=np.zeros(96)),
        start_time=datetime(2026, 1, 15, 6, 0)))
    short = float(np.sum(np.maximum(0.0, cfg.min_temp - np.asarray(r.room_temp_trajectory[1:])))) * cfg.dt_hours
    need = _lim_vs._valve_draw_circuits(model, state, -15.0, 0.0, 0.0)[0][1]
    return round(short, 3), round(max(r.buffer_temp_trajectory), 2), round(need, 2), round(r.objective_value, 3), round(r.dhw_breach_cost, 1)


_lim_small_full = {limit: _lim_cold_full(limit, emitter_design_delta_t=45.0) for limit in (40.0, 45.0, 50.0)}
_lim_small = {limit: vals[:3] for limit, vals in _lim_small_full.items()}
with _lim_mock.patch.object(ThermalParameters, "combi_store_limited", False):
    _lim_free_full = {limit: _lim_cold_full(limit, emitter_design_delta_t=45.0) for limit in _lim_small}
_lim_free = {limit: vals[0] for limit, vals in _lim_free_full.items()}
_lim_floor = _lim_cold(45.0)
# On lim=45.0, patching combi_store_limited=False skips store_short homotopy and lands in a worse basin
# (obj 121.587 vs 116.066, breach 9806.3 vs 2541.3, cost +7.52 SEK), so compare warmth to it unless limited beats both.
R.check(
    "small radiators that need 47.8 C water keep the rooms as warm under a hot-water limit of 40, 45 or 50 C as without one, "
    "to 0.1 kelvin-hours a day under 0.64, 0.69 and 0.75 (and under the unlimited solve unless limited beats both objective and hot-water breach), "
    "and the store goes no higher than they need or the limit",
    all(short < bound + 0.1 and (short < _lim_free[limit] + 0.1 or (obj < _lim_free_full[limit][3] and breach < _lim_free_full[limit][4]))
        and top <= max(limit, need) + 0.05 and need > 45.0
        for (limit, (short, top, need, obj, breach)), bound in zip(_lim_small_full.items(), (0.64, 0.69, 0.75))),
    repr((_lim_small_full, _lim_free_full)),
)
R.check(
    "emitters that need cooler water than the limit leave the store at the limit through the cheap night",
    _lim_floor[1] <= 45.05 and _lim_floor[2] < 45.0 and _lim_floor[0] == 0.0, repr(_lim_floor),
)

R.check(
    "at a step whose hot water asks for a disinfection cycle's 60 C the pump's space heat goes to that and no further, never over the pump's "
    "outlet; null: a need of 50 C, or none, leaves the user's limit",
    [tuple(round(float(x), 9) for x in tank_charge_rate(ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "pump_max_outlet_c": top}), 20.0, 20.0, 50.0,
                                                        1.0, 1.0, 30.0, limits=_lim_vs.StepLimits(1.0, 60.0, 0.0, need)))
     for top, need in ((None, 60.0), (57.0, 60.0), (None, 50.0), (None, -np.inf))] == [(10.0, 10.0), (7.0, 13.0), (5.0, 15.0), (5.0, 15.0)], "",
)

_lim_groups = tuple(ZoneGroupSpec(group_id=g, label=g) for g in ("a", "b"))
_lim_cycle = dict(dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_combi_legionella_force=True)


def _lim_need_walks(two_zone, zones):
    """The hottest store on each of three walks of one plan of space heat, a combi store asked for 60 C at steps 12 to 15 alone: scalar, batch and
    with the hot water. Then the steps the store ends over the 55 C limit without the request."""
    model = ThermalModel(ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "two_zone_enabled": two_zone, "max_electrical_power": 6.0, **zones}))
    state = ThermalState(room_temperature=21.0, slab_temperature=26.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, buffer_tank_temperature=54.0,
                         dhw_temperature=54.0, outdoor_temperature=8.0)
    power, need = np.full(24, 6.0), np.where((np.arange(24) >= 12) & (np.arange(24) < 16), 60.0, 0.0)
    got = []
    for asked in (need, None):
        sky = _lim_om.WeatherSeries(outdoor_temps=np.full(24, 8.0), store_need_c=asked)
        got.append([np.asarray(t) for t in (
            model.simulate_trajectory(state, power, sky, dt_hours=0.25)[4], model.simulate_trajectory_batch(state, power[None], sky, dt_hours=0.25)["buffer"][0],
            model.simulate_trajectory_with_dhw(state, power, 0.0 * power, sky, dt_hours=0.25, dhw_draw_rates=0.0 * power)[4])])
    return got


_lim_walks = [_lim_need_walks(*a) for a in ((False, {}), (True, {}), (True, {"zone_groups": _lim_groups}))]
R.check(
    "the scalar, the batched and the joint walk of a plan let the pump's space heat take a combi store over the limit of 55 C at the steps a cycle asks for "
    "it, and at no other step; null: without the request none does",
    all(np.array_equal(need[0], need[1]) and np.allclose(need[0], need[2], atol=1e-9) and need[0][:13].max() < 55.01 and need[0][13:17].max() > 57.0
        and np.all(np.diff(need[0][16:]) < 1e-9) and max(t.max() for t in none) < 55.01 for need, none in _lim_walks), repr(_lim_walks),
)


def _lim_frost(outdoor=-8.0, prices=np.where(np.arange(96) < 32, 0.8, 1.6), off=None, limits=None, start=45.0, **house):
    """A day with a cycle due in a combi store at ``start``: the store's walk, the hot water missed as a price and the pump's two efficiencies at 57 C. Then the plan
    and the steps where the hot water asks for more than the user's limit."""
    model, n = ThermalModel(ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], **_lim_cycle, "max_electrical_power": 6.0, "heat_loss_coefficient": 0.2, **house})), 96
    opt = HeatPumpOptimizer(model, OptimizationConfig())
    r = opt.optimize(inputs=SolveInputs(
        state=ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=start, buffer_tank_temperature=start, outdoor_temperature=outdoor, dhw_hours_since_legionella=160.0),
        forecast=ForecastSeries(prices=prices, outdoor_temps=np.full(n, outdoor), wind_speeds=np.zeros(n), precipitation=np.zeros(n), solar_radiation=np.zeros(n)),
        limits=SolveLimits(off_steps=off, **(limits or {})), start_time=datetime(2026, 1, 15, 0, 0)))
    return (np.asarray(r.buffer_temp_trajectory)[1:], r.dhw_breach_cost, [model.marginal_cop(-8.0, side, 57.0, None) for side in ("dhw", "buffer")], r,
            np.flatnonzero(np.asarray(opt._dhw_requirement)[:n] > 55.0 + 1e-6))


# The completion rests on the hot-water side's efficiency at 57 C, 1.55, the lower one: behind a configured valve both sides have it
# (``cop_flow_carnot``, which ``from_config`` sets). A house built by hand without that switch prices the space side at 2.19; none can be installed.
_lim_f = _lim_frost()
_lim_f_kw = np.asarray(_lim_f[3].dhw_power_schedule)
R.check(
    "at -8 C, where the radiators take nearly all the pump makes, a due disinfection cycle in a combi store with a limit of 55 C reaches 60 C and holds it on "
    "no more than the pump's 6 kW, missing no hot water, with one efficiency for heating and hot water; the published hour is the shipped cycle's",
    max(map(len, "".join("x" if t >= 59.5 else " " for t in _lim_f[0]).split()), default=0) >= 3 and _lim_f[0].max() < 60.05 and _lim_f[1] < 1.0
    and abs(_lim_f[2][0] - _lim_f[2][1]) < 1e-9 and (np.asarray(_lim_f[3].power_schedule) + _lim_f_kw).max() <= 6.001
    and _lim_f[3].predictive_info["dhw_legionella_step_hour"] == round(float(np.argmax(np.asarray(_lim_f[0]) >= 59.95)) / 4, 2),
    f"{np.round(_lim_f[0], 1).tolist()} miss {_lim_f[1]:.1f}, COP {_lim_f[2]}, hour {_lim_f[3].predictive_info['dhw_legionella_step_hour']}")
R.check(
    "every step that asks the store for more than the limit is hot water with the cycle's reason, which writes 60 C to the pump, and no other step has it",
    _lim_f[4].size > 3 and all(_lim_f[3].power_schedule[k] == 0.0 and _lim_f_kw[k] > 1.0 for k in _lim_f[4])
    and [k for k, why in enumerate(_lim_f[3].dhw_reasons) if why == _DH_LEG] == _lim_f[4].tolist(), f"asked {_lim_f[4].tolist()}, {_lim_f[3].dhw_reasons}")
# Two dear and two cheap spells a day: the cycle waits for the second cheap one, long after the first step a charge flat out from now could reach.
for _lim_w_from in (50.0, 45.0):
    _lim_w = _lim_frost(prices=1.0 + 0.8 * np.sin(4 * np.pi * np.arange(96) / 96), start=_lim_w_from)
    R.check(
        f"a cycle that waits for a cheap spell on a day at -8 C starts its run-up in time: from {_lim_w_from:.0f} C the store meets what every step of it asks, reaches 60 C and holds it",
        _lim_w[1] < 1.0 and _lim_w[4].size > 6 and max(map(len, "".join("x" if t >= 59.5 else " " for t in _lim_w[0]).split()), default=0) >= 3,
        f"miss {_lim_w[1]:.0f}, asked at {_lim_w[4].tolist()}, {np.round(_lim_w[0], 1).tolist()}")
# The cheapest steps, 40 and 41, open on an Off hour: a cycle placed on its own step alone starts there and cannot hold.
_lim_day = np.arange(96)
_lim_gap, _lim_shut = (_lim_day >= 42) & (_lim_day < 46), _lim_day % 3 == 2
_lim_gapped = _lim_frost(5.0, np.where((_lim_day == 40) | (_lim_day == 41), 0.1, 1.0), _lim_gap)
_lim_none = _lim_frost(5.0, np.ones(96), _lim_shut)
R.check(
    "a plan whose cheapest steps open on an Off hour runs its due disinfection cycle where the whole hold fits: 60 C for three steps, asked of the store at no "
    "Off step, and the pump rests through the Off hour",
    max(map(len, "".join("x" if t >= 59.5 else " " for t in _lim_gapped[0]).split()), default=0) >= 3 and _lim_gapped[4].size >= 3 and not _lim_gap[_lim_gapped[4]].any()
    and float(np.sum(np.asarray(_lim_gapped[3].power_schedule)[_lim_gap] + np.asarray(_lim_gapped[3].dhw_power_schedule)[_lim_gap])) == 0.0
    and _lim_gapped[3].predictive_info["dhw_legionella_due"] is True, f"{np.round(_lim_gapped[0], 1).tolist()} asked at {_lim_gapped[4].tolist()}")


def _lim_broken(limits, off=None, outdoor=-8.0, **house):
    """What a combi store's day with a cycle due breaks, of what every published plan keeps. No hot water runs at a step where the mode, a pin or an off window allows
    none, no step is over the pump's 6 kW. No store is lifted over the limit at a step the cycle may not run at, and no such step is called the cycle's. Then whether it is due
    in the plan, the hot water, kWh, the hottest store, and the steps of the pin the plan says it released, which are then free."""
    walk, _miss, _cop, r, _asked = _lim_frost(outdoor=outdoor, off=off, limits=dict(limits), **house)
    hot, space, before = np.asarray(r.dhw_power_schedule), np.asarray(r.power_schedule), np.append(45.0, walk[:-1])
    freed = np.isin(np.arange(96), r.manual_released_dhw)
    none = np.full(96, bool(limits.get("dhw_blocked"))) | ((np.nan_to_num(limits.get("dhw_pins", np.ones(96)), nan=1.0) < 0.5) & ~freed) | (np.zeros(96) if off is None else off).astype(bool)
    cycle = np.asarray(r.dhw_reasons) == _DH_LEG
    shut = none | ((np.nan_to_num(limits.get("space_pins", np.zeros(96))) >= 0.5) & ~cycle)
    broken = {"hot water where none may run": none & (hot > 1e-9), "over the pump": space + hot > 6.001, "store lifted over the limit": shut & (walk > np.maximum(55.0, before) + 0.02),
              "called the cycle": none & cycle}
    return {k: np.flatnonzero(v).tolist() for k, v in broken.items() if v.any()}, r.predictive_info["dhw_legionella_due"], round(float(hot.sum()) / 4, 1), round(float(walk.max()), 1), r.manual_released_dhw


def _lim_pinned(value, first, last):
    pins = np.full(96, np.nan)
    pins[first:last] = value
    return pins


# Unpinned, this day's cycle runs from step 16 to 29.
_lim_kept = {
    "a mode that makes no hot water": _lim_broken({"dhw_blocked": True}),
    "that mode, and pinned off as well": _lim_broken({"dhw_blocked": True, "dhw_pins": _lim_pinned(0.0, 0, 96)}),
    "off windows all day but two hours": _lim_broken({}, off=_lim_day >= 8),
    "pinned off, time beside it": _lim_broken({"dhw_pins": _lim_pinned(0.0, 14, 32)}, two_zone_enabled=True),
    "pinned off, no time beside it": _lim_broken({"dhw_pins": _lim_pinned(0.0, 14, 28)}),
    "pinned off all day": _lim_broken({"dhw_pins": _lim_pinned(0.0, 0, 96)}),
    "heating pinned on, time beside it": _lim_broken({"space_pins": _lim_pinned(1.0, 14, 32)}, two_zone_enabled=True),
    "heating pinned on, no time beside it": _lim_broken({"space_pins": _lim_pinned(1.0, 14, 32)}),
    "an off window over it, two zones": _lim_broken({}, off=(_lim_day >= 8) & (_lim_day < 24), two_zone_enabled=True),
    "a pin and an off window, a least draw": _lim_broken({"dhw_pins": _lim_pinned(0.0, 30, 40)}, off=(_lim_day >= 16) & (_lim_day < 22), outdoor=2.0, min_electrical_power=2.0),
}
R.check(
    "with a disinfection cycle due, every plan of a combi store keeps to the mode, the user's pins, the off windows and the pump's 6 kW, and lifts the store over the limit at no step the cycle "
    "may not run at",
    all(got[0] == {} for got in _lim_kept.values()), repr(_lim_kept))
R.check(
    "a mode without hot water plans no cycle and claims none, pinned or not, and releases nothing; nor does an Off window release a step",
    all(_lim_kept[k][1] is False and _lim_kept[k][2] == 0.0 and _lim_kept[k][4] == [] for k in ("a mode that makes no hot water", "that mode, and pinned off as well"))
    and _lim_kept["off windows all day but two hours"][4] == [], repr(_lim_kept))
R.check(
    "a manual plan holds a cycle's time only: beside the held slots where a stretch before its deadline fits, releasing none; else it takes the fewest of them, says so in released_dhw and reaches 60 C",
    all(_lim_kept[k][1] is True and _lim_kept[k][3] > 59.9 for k in ("pinned off, time beside it", "pinned off, no time beside it", "pinned off all day"))
    and _lim_kept["pinned off, time beside it"][4] == [] and _lim_kept["pinned off, no time beside it"][4] == list(range(_lim_kept["pinned off, no time beside it"][4][0], 28))
    and len(_lim_kept["pinned off, no time beside it"][4]) < 10 and 0 < len(_lim_kept["pinned off all day"][4]) < 36, repr(_lim_kept))
R.check(
    "nor does heating pinned on hold a cycle back past its deadline, and beside it the cycle takes other steps", all(
        _lim_kept[k][1] is True and _lim_kept[k][3] > 59.9 for k in ("heating pinned on, time beside it", "heating pinned on, no time beside it")), repr(_lim_kept))


def _lim_sum(prices, off=None, pins=None, **house):
    """The most power a combi store's plan asks of a 6 kW pump in one step at -8 C with no cycle due, kW, and the hot water it moves, kWh."""
    model, n = ThermalModel(ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "dhw_legionella_enabled": False, "max_electrical_power": 6.0,
                                                 "heat_loss_coefficient": 0.2, **house})), 96
    r = HeatPumpOptimizer(model, OptimizationConfig()).optimize(inputs=SolveInputs(
        state=ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=45.0, buffer_tank_temperature=45.0, outdoor_temperature=-8.0, dhw_hours_since_legionella=48.0),
        forecast=ForecastSeries(prices=prices, outdoor_temps=np.full(n, -8.0), wind_speeds=np.zeros(n), precipitation=np.zeros(n), solar_radiation=np.zeros(n)),
        limits=SolveLimits(off_steps=off, space_pins=pins, dhw_pins=pins), start_time=datetime(2026, 1, 15, 0, 0)))
    space, dhw = np.asarray(r.power_schedule), np.asarray(r.dhw_power_schedule)
    return round(float((space + dhw).max()), 3), round(float(dhw.sum()) / 4, 1)


_lim_sums = {"flat price": _lim_sum(np.ones(96)), "both pinned on": _lim_sum(np.where(_lim_day < 32, 0.8, 1.6), pins=np.where((_lim_day >= 50) & (_lim_day < 56), 1.0, np.nan)),
             "a pump that cannot modulate": _lim_sum(np.where(_lim_day < 32, 0.8, 1.6), min_electrical_power=2.5),
             "a due cycle": (round(max(float((np.asarray(f[3].power_schedule) + np.asarray(f[3].dhw_power_schedule)).max()) for f in (_lim_gapped, _lim_none)), 3), 1.0)}
R.check("no step of a combi store's plan asks a 6 kW pump for more than 6 kW, heating and hot water together: at one price, pinned on for both, with a least draw, and through a disinfection cycle",
        all(top <= 6.001 and hot > 0.0 for top, hot in _lim_sums.values()), repr(_lim_sums))


def _lim_most(litres, outdoor, prices, ceiling):
    """The most a plan of #4938's two houses asks of a 5 kW pump in one step, heating and hot water together, kW."""
    params = ThermalParameters.from_config({
        "mixing_valve_mode": "manual", "dhw_enabled": True, "dhw_combi_tank_enabled": True, "buffer_tank_volume": litres, "buffer_max_temperature": 70.0,
        "house_heat_loss_coefficient": 0.2, "heat_pump_max_outlet_temp": 55.0})
    r = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=20.7, max_temp=ceiling)).optimize(
        inputs=SolveInputs(state=ThermalState(room_temperature=21.0, slab_temperature=24.0, buffer_tank_temperature=50.0, dhw_temperature=50.0, outdoor_temperature=0.0),
                           forecast=ForecastSeries(prices=prices, outdoor_temps=np.full(96, outdoor), wind_speeds=np.zeros(96), precipitation=np.zeros(96), solar_radiation=np.zeros(96)),
                           start_time=datetime(2026, 1, 15)))
    return params.max_electrical_power, round(float(np.max(np.asarray(r.power_schedule) + np.asarray(r.dhw_power_schedule))), 3)


_lim_half = _lim_day / 4 % 12
_lim_mosts = [_lim_most(300.0, 0.0, np.where(_lim_day < 16, 0.1, 6.0), 21.5), _lim_most(500.0, 5.0, np.where((_lim_half > 2) & (_lim_half < 5), 0.4, 1.4), 21.2)]
R.check("nor a 5 kW pump for more than 5 kW over 300 l with one cheap night or 500 l with two cheap periods a day, where v11.2.0 asked for 7.27 and 8.41 kW (#4938)",
        all(top == 5.0 and most <= top + 1e-3 for top, most in _lim_mosts), repr(_lim_mosts))
R.check(
    "where every third step is Off no stretch holds a cycle: none is planned, none is claimed, and nothing goes over the user's limit; the timer still runs, so it stays due",
    _lim_none[3].predictive_info["dhw_legionella_due"] is False and _lim_none[4].size == 0 and _lim_none[0].max() < 55.1, f"top {_lim_none[0].max():.2f}, asked at {_lim_none[4].tolist()}")

_lim_off = np.isin(np.arange(8), (3, 7))
R.check(
    "a cycle is placed where the pump may run for its whole hold: with steps 3 and 7 Off a hold of two more steps starts at 0 or 4 alone; a tank already hot may "
    "finish its hold at step 0; no such stretch, no start; null: a tank of its own, or no Off window, is asked as before",
    [None if got is None else np.flatnonzero(~got).tolist() for got in (
        off_for_a_cycle(_lim_off, 2, False), off_for_a_cycle(np.isin(np.arange(8), (1, 3, 5, 7)), 2, False), off_for_a_cycle(np.isin(np.arange(8), (1, 3, 5, 7)), 2, True),
        off_for_a_cycle(_lim_off, 0, False), off_for_a_cycle(None, 2, False))] == [[0, 4], [], [0], [0, 1, 2, 4, 5, 6], None], "",
)


def _lim_twins(kind, spread, outdoor, limit):
    """A combi store under eight steps at full power from a kelvin below ``limit``: its walk by the scalar step and by the batch."""
    model = ThermalModel(ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "dhw_setpoint": limit, "dhw_min_temp": 30.0},
                                           two_zone_enabled=kind == "two zones", emitter_design_delta_t=spread, max_electrical_power=6.0,
                                           zone_groups=_lim_groups if kind == "two groups" else (),
                                           heat_loss_coefficient=0.2))
    state = ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=limit - 1.0,
                         buffer_tank_temperature=limit - 1.0, outdoor_temperature=outdoor)
    plan, weather = np.full(8, 6.0), _lim_om.WeatherSeries(outdoor_temps=np.full(8, outdoor))
    walk = model.simulate_trajectory(state, plan, weather, dt_hours=0.25)[4]
    return walk.tolist(), model.simulate_trajectory_batch(state, np.stack([plan, 0.0 * plan]), weather, dt_hours=0.25)["buffer"][0].tolist()


_lim_tw = {k: _lim_twins(*k) for kind, limit in (("one zone", 42.0), ("two zones", 36.0), ("two groups", 36.0))
           for k in ((kind, 45.0, -15.0, limit), (kind, 15.0, 0.0, limit))}
R.check(
    "the batch walks a combi store to the same limit as the scalar step, one zone, two and zone groups: over the user's only for small radiators in the cold",
    all(np.allclose(a, b, rtol=0.0, atol=1e-9) for a, b in _lim_tw.values())
    and [max(a) > k[3] + 1e-9 for k, (a, _) in _lim_tw.items()] == [True, False] * 3,
    repr({k: (round(max(a), 3), round(max(b), 3)) for k, (a, b) in _lim_tw.items()}),
)


def _lim_cut_case(p_min, p_max, dhw0, trim, space_blocked=False, power_caps=None, space_pins=None):
    from types import SimpleNamespace
    from heatpump_optimizer.dhw_charges import PlanLimits as _PL, cut_combi_dhw as _cut
    from heatpump_optimizer.thermal_model import project_planned_levels as _ppl, project_space_against as _psa
    n = len(dhw0)
    opt = SimpleNamespace(model=SimpleNamespace(params=SimpleNamespace(
        min_electrical_power=p_min, dhw_store=SimpleNamespace(charge_max_temp=55.0))))
    h = SimpleNamespace(space_pins=space_pins, space_blocked=space_blocked, power_caps=power_caps)
    limits = _PL(np.zeros(n, bool), np.zeros(n, bool), np.zeros(n, bool), np.full(n, p_max))
    def walk(_o, _h, _dr, _ht, dw, _tr):
        bt = np.full(n + 1, 54.0)
        bt[1:] = 54.0 + np.where(dw > 3.5, 2.0, 0.0)
        return (None, None, None, None, bt)
    def pfor(_o, _h, _k, _dt, _st, d, _ht):
        return trim
    def wi(_o, sp, dw, pm):
        tank = _ppl(dw, p_min, pm)
        return _psa(sp, tank, p_min, pm), tank, sp
    sp, dw, _ = _cut(opt, h, limits, None, (np.zeros(n), np.array(dhw0, float), np.zeros(n)),
                     p_max, np.ones(n, bool), None, (walk, pfor, wi))
    return sp.tolist(), dw.tolist()


_lim_cuts = {
    "mod_partial_blocked": _lim_cut_case(3.0, 6.0, [4.5, 0.0], -1.5, space_blocked=True),
    "mod_drop_blocked": _lim_cut_case(3.0, 6.0, [4.5, 0.0], -2.0, space_blocked=True),
    "mod_cap_zero": _lim_cut_case(3.0, 6.0, [4.5, 0.0], -1.5, power_caps=np.zeros(2)),
    "mod_cap_partial": _lim_cut_case(3.0, 6.0, [4.5, 0.0], -1.5, power_caps=np.array([1.0, 0.0])),
    "mod_allowed_null": _lim_cut_case(3.0, 6.0, [4.5, 0.0], -1.5, space_blocked=False),
    "mod_short_cap": _lim_cut_case(3.0, 6.0, [0.0, 4.5], -1.5, power_caps=np.array([0.0])),
    "fix_blocked": _lim_cut_case(4.0, 4.0, [4.0, 0.0], -1.5, space_blocked=True),
    "fix_cap_zero": _lim_cut_case(4.0, 4.0, [4.0, 0.0], -1.5, power_caps=np.zeros(2)),
    "fix_allowed_null": _lim_cut_case(4.0, 4.0, [4.0, 0.0], -1.5, space_blocked=False),
}
R.check(
    "cut_combi_dhw keeps power_schedule at 0.0 when space_blocked or power_caps <= 0 and clamps freed power to power_caps for modulating 3..6 kW and fixed-speed 4 kW pumps",
    _lim_cuts["mod_partial_blocked"] == ([0.0, 0.0], [3.0, 0.0])
    and _lim_cuts["mod_drop_blocked"] == ([0.0, 0.0], [0.0, 0.0])
    and _lim_cuts["mod_cap_zero"] == ([0.0, 0.0], [3.0, 0.0])
    and _lim_cuts["mod_cap_partial"] == ([1.0, 0.0], [3.0, 0.0])
    and _lim_cuts["mod_allowed_null"] == ([1.5, 0.0], [3.0, 0.0])
    and _lim_cuts["mod_short_cap"] == ([0.0, 1.5], [0.0, 3.0])
    and _lim_cuts["fix_blocked"] == ([0.0, 0.0], [0.0, 0.0])
    and _lim_cuts["fix_cap_zero"] == ([0.0, 0.0], [0.0, 0.0])
    and _lim_cuts["fix_allowed_null"] == ([4.0, 0.0], [0.0, 0.0]),
    repr(_lim_cuts),
)



def _lim_refused(prices, limit=55.0, tap=40.0, **over):
    """A combi store at ``limit``, no cycle due: the heat the published plan pays for and the store refuses, kWh, read
    off its own walk, the hottest store and the steps walked. Then the kelvin-hours a day the store is short of ``tap`` in a window and the readings in a row at 59.5 C or more."""
    params = ThermalParameters(
        dhw_enabled=True, dhw_tank_volume=200.0, dhw_min_temp=tap, dhw_setpoint=limit, dhw_windows=[(6.0, 9.0), (17.0, 22.0)],
        dhw_daily_consumption=150.0, max_electrical_power=6.0, heat_loss_coefficient=0.2, **_aw_setups["combi store"], **over)
    model, walks, refused = ThermalModel(params), [], []
    walk, clamp = model.simulate_trajectory_with_dhw, _lim_vs.tank_charge_rate
    model.simulate_trajectory_with_dhw = lambda **k: (walks.append(k), walk(**k))[1]
    since = 160.0 if over else 48.0
    r = HeatPumpOptimizer(model, OptimizationConfig()).optimize(inputs=SolveInputs(
        state=ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=45.0, buffer_tank_temperature=45.0, outdoor_temperature=0.0,
                           dhw_hours_since_legionella=since),
        forecast=ForecastSeries(
            prices=prices, outdoor_temps=np.zeros(96), wind_speeds=np.zeros(96),
            precipitation=np.zeros(96), solar_radiation=np.zeros(96)),
        start_time=datetime(2026, 1, 15, 6, 0)))
    shipped = next(k for k in reversed(walks) if np.array_equal(np.round(k["space_power_schedule"], 6), np.round(r.power_schedule, 6))
                   and np.array_equal(np.round(k["dhw_power_schedule"], 6), np.round(r.dhw_power_schedule, 6)))
    _lim_vs.tank_charge_rate = lambda *a, **k: (lambda got: (refused.append(float(got[1]) * a[5]), got)[1])(clamp(*a, **k))
    try:
        walk(**{k: v for k, v in shipped.items() if k != "trail"})
    finally:
        _lim_vs.tank_charge_rate = clamp
    hour = (6.0 + np.arange(1, 97) / 4) % 24
    asked = ((hour > 6.0) & (hour <= 9.0)) | ((hour > 17.0) & (hour <= 22.0))
    asked[:12] = False  # the window the day begins in: the store starts it at 45 C
    short = float(np.sum(np.maximum(0.0, params.dhw_store.store_temp_for_tap(tap) - np.asarray(r.buffer_temp_trajectory[1:]))[asked])) / 4
    held = max(map(len, "".join("x" if t >= 59.5 else " " for t in r.buffer_temp_trajectory[1:]).split()), default=0)
    return sum(refused), max(r.buffer_temp_trajectory), len(r.buffer_temp_trajectory) - 1, short, held


# A tap of 48 C needs the store near its limit, so the day fills it; for 40 C the plan stops at 53.7 C.
_lim_kwh, _lim_top, _lim_n = _lim_refused(np.where(np.arange(96) < 32, 0.4, 2.2), tap=48.0)[:3]
_lim_flat = _lim_refused(np.ones(96), tap=48.0)
R.check(
    "a combi store's plan that fills the store to its limit pays for no heat the full store refuses",
    _lim_n == 96 and _lim_top > 54.0 and _lim_kwh < 0.05, f"{_lim_kwh:.3f} kWh refused in {_lim_n} steps, store to {_lim_top:.2f} C",
)
R.check(
    "with no disinfection cycle due neither side of the pump charges a combi store over the user's limit, hot water that "
    "would coast through an idle step before a window included",
    54.0 < _lim_top <= 55.05 and 54.0 < _lim_flat[1] <= 55.05, f"cheap night {_lim_top:.2f} C, one price {_lim_flat[1]:.2f} C",
)


class _LimStop(Exception):
    """Ends a solve where its first arm, the all-off one, would be published: no descent runs."""


def _lim_asked(limits=None, since=24.0, outdoor=5.0, start=30.0, **house):
    """What a combi store's day puts every plan through: ``(optimizer, horizon, limits, draws, what is asked of the store)``."""
    model = ThermalModel(ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "max_electrical_power": 6.0, "min_electrical_power": 1.0, "heat_loss_coefficient": 0.15, **house}))
    opt, got = HeatPumpOptimizer(model, OptimizationConfig(min_temp=19.5, max_temp=23.0, target_temp=21.0)), []

    def stop(o, h, limits, draws, *_plan):
        got.extend([o, h, limits, draws, o._dhw_requirement])
        raise _LimStop
    with _lim_mock.patch.object(_lim_om, "_within_limits", stop):
        try:
            opt.optimize(inputs=SolveInputs(
                state=ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=start,
                                   buffer_tank_temperature=start, outdoor_temperature=outdoor, dhw_hours_since_legionella=since),
                forecast=ForecastSeries(prices=np.where(np.arange(96) < 24, 0.6, 1.4), outdoor_temps=np.full(96, outdoor), wind_speeds=np.zeros(96), precipitation=np.zeros(96),
                                        solar_radiation=np.zeros(96)),
                limits=SolveLimits(**(limits or {})), start_time=datetime(2026, 1, 15)))
        except _LimStop:
            pass
    return got


def _lim_pins(value, first, last):
    return np.where((np.arange(96) >= first) & (np.arange(96) < last), value, np.nan)


def _lim_resumed(**house):
    """How far a day's walks taken up where each of thirty changes to its plans begins stand from the same walks made whole, and the share of steps walked."""
    opt, h, rec, draws, need = _lim_asked(**house)
    rng, trail, off, walked = np.random.default_rng(1), _lim_tm.WalkTrail(), 0.0, []
    plans, taken_up = rng.uniform(0.0, 3.0, (2, 96)), trail.taken_up
    trail.taken_up = lambda *a: (lambda first: (walked.append(96 - first), first)[1])(taken_up(*a))
    for k in range(30):
        got, whole = _lim_om._joint_walk(opt, h, draws, *plans, trail), _lim_om._joint_walk(opt, h, draws, *plans)
        off = max(off, *(float(np.max(np.abs(np.asarray(a, dtype=float) - np.asarray(b, dtype=float)))) for a, b in zip(got, whole)))
        plans = plans.copy()
        plans[k % 2, rng.integers(96)] = rng.uniform(0.0, 3.0)
    return off, sum(walked) / (30 * 96)


_lim_steps = {k: _lim_resumed(**house) for k, house in {"one zone": {}, "two zones": {"two_zone_enabled": True}, "two groups": {"two_zone_enabled": True, "zone_groups": _lim_groups},
                                                       "a cycle due": {"since": 160.0, **_lim_cycle}, "derated": {"cop_partload_derate": 0.2}}.items()}
R.check(
    "a walk taken up at the first step its plans change equals the whole walk to the bit, in one zone, two, two groups, with a cycle due and with the pump derated, for well under all the steps",
    all(off == 0.0 and share < 0.8 for off, share in _lim_steps.values()), repr(_lim_steps))


def _lim_pass(space, hot, limits=None, **house):
    """Pass a combi plan through the shipping path. Returns the two plans, what it adds, what a second pass changes, and the walk.
    Also returns cycle steps, trimmed heating steps, and whether cap repair lowers a ceiling with and without flux."""
    opt, h, rec, draws, need = _lim_asked(limits, **house)
    space, hot = np.full(96, space) * np.ones(96), np.full(96, hot) * np.ones(96)
    got = _lim_om._within_limits(opt, h, rec, draws, space, hot, 6.0)
    again = _lim_om._within_limits(opt, h, rec, draws, got[0], got[1], 6.0)
    walks = _lim_om._joint_walk(opt, h, draws, got[2], got[1])
    walk = walks[4]
    flux = _lim_om.combi_dhw_net_series(opt.model, walks[5], got[1], draws, h.outdoor_temps, h.humidity, dt_hours=h.dt, level_kw=got[2] + got[1])
    lowers = [opt._tighten_buffer_caps(
        _lim_om.WeatherSeries.from_horizon(h), h.initial_state, SimpleNamespace(power_schedule=got[2], dhw_power_schedule=list(got[1]), store_flux=beside), np.full(96, 6.0), h.dt,
        valve_targets=h.valve_targets, step_hours=h.step_hours) for beside in (flux, None)]
    return (got[0], got[1], float(np.max(got[0] + got[1] - space - hot)), max(float(np.max(np.abs(a - b))) for a, b in zip(again[:2], got[:2])), walk,
            need[:96] > opt.model.params.dhw_store.charge_max_temp + 1e-6, space - got[0] > 1e-6, lowers)


_lim_some = np.random.default_rng(2).uniform(1.0, 5.0, (2, 96))
_lim_passed = {k: _lim_pass(*plans, limits, **house) for k, (plans, limits, house) in {
    "flat out": ((6.0, 6.0), {}, {}), "heating flat out": ((6.0, 0.0), {}, {}), "drawn by lot": (_lim_some, {}, {}), "hot water held off": ((0.0, 4.0), {"dhw_pins": _lim_pins(0.0, 12, 20)}, {}),
    "a mode without hot water": ((2.0, 4.0), {"dhw_blocked": True}, {}), "a cycle due": ((3.0, 3.0), {}, {"since": 160.0, **_lim_cycle}), "two zones": (_lim_some, {}, {"two_zone_enabled": True})}.items()}
R.check(
    "what every plan of a combi store ships through only takes heat away, and a second time changes nothing",
    all(got[2] <= 1e-9 and got[3] < 1e-6 for got in _lim_passed.values()), repr({k: got[2:4] for k, got in _lim_passed.items()}))
R.check(
    "after it no step asks the pump for more than its 6 kW, no hot water runs where a pin or the mode allows none, no charge lifts the store over the limit but for a cycle, and none runs under the least draw",
    all((s + w).max() <= 6.0 + 1e-6 and np.all((w < 1e-9) | (t[1:] < 55.03) | (np.cumsum(c[::-1])[::-1] > 0)) and np.all((w < 1e-9) | (w >= 1.0 - 1e-9))
        for s, w, _a, _b, t, c, _f, _l in _lim_passed.values())
    and _lim_passed["hot water held off"][1][12:20].max() == 0.0 and _lim_passed["hot water held off"][1][20:].max() > 0.0 and _lim_passed["a mode without hot water"][1].max() == 0.0,
    repr({k: (round(float((g[0] + g[1]).max()), 3), round(float(g[4].max()), 2)) for k, g in _lim_passed.items()}))
R.check(
    "the cap repair reads a combi store beside its hot water, so after that pass it finds nothing refused; null: without the draws the same plan reads as overfull",
    not any(g[7][0] for g in _lim_passed.values()) and all(_lim_passed[k][7][1] for k in ("heating flat out", "a mode without hot water")),
    repr({k: g[7] for k, g in _lim_passed.items()}))
_lim_booked = _lim_passed["a cycle due"]
R.check(
    "at the steps a cycle asks a combi store over the limit heating is booked as hot water, since only a hot-water step is written the cycle's temperature; null: beside them heating stays heating",
    _lim_booked[5].sum() >= 3 and _lim_booked[0][_lim_booked[5]].max() == 0.0 and _lim_booked[1][_lim_booked[5]].min() > 3.0 and _lim_booked[0][~_lim_booked[5]].max() > 1.0,
    repr(np.flatnonzero(_lim_booked[5]).tolist()))
_lim_full = _lim_passed["heating flat out"]
R.check("the heat a full combi store refuses comes off the heating plan, at the steps it refuses it",
        _lim_full[6].any() and np.all(_lim_full[0][_lim_full[6]] < 6.0) and _lim_full[0].sum() < 0.8 * 6.0 * 96, repr((np.flatnonzero(_lim_full[6]).tolist(), np.round(_lim_full[0], 2).tolist())))


def _lim_climb(start, shut=(), pinned=(), exo=None):
    """How many of the ``pinned`` steps a cycle at each step takes, in a store at ``start``."""
    opt, h, _rec, draws, _need = _lim_asked(start=start, **_lim_cycle)
    at = [np.isin(np.arange(96), list(s)) for s in (shut, pinned)]
    p = opt.model.params
    return _lim_pl.DhwPlanner(opt.model, opt.config)._pinned_by_a_cycle(h, p, 4.0, draws, exo, *at).astype(int).tolist()


_lim_cold_at, _lim_hot_at, _lim_gap_at = _lim_climb(45.0, (), (6,)), _lim_climb(59.0, (), (2,)), _lim_climb(45.0, (6, 7, 8), (4,))
R.check(
    "a cycle over the user's pins is counted by the pins its climb really takes: those it must charge through, its own step and its hold; a store still hot from the start takes none of a pin "
    "that lies between, and an Off window in the climb reaches back over a pin before it",
    _lim_cold_at[3] == 0 and _lim_cold_at[6] == 1 and _lim_cold_at[8] == 1 and _lim_cold_at[60] == 0 and _lim_hot_at[2] == 1 and _lim_hot_at[4] == 0
    and _lim_gap_at[10] == 1 and _lim_climb(45.0, (), (4,))[10] == 0, repr((_lim_cold_at[:20], _lim_hot_at[:12], _lim_gap_at[:20])))
R.check("a store its heating drains faster than the pump can charge takes only the pins of the cycle's own steps: no climb is asked for that cannot arrive",
        _lim_climb(45.0, (), range(40, 44), np.full(96, -40.0))[60] == 0, "")


def _lim_piped(layout):
    """A combi store behind ``layout``: whether the user's limit binds it, its maximum, and the price of a kelvin at its bottom over one at its top at the day's end."""
    p = ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "two_zone_enabled": True, "topology_layout_override": layout, "dhw_setpoint": 50.0})
    opt = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig())
    end = opt._terminal_cost(np.ones(96), np.zeros(96))[0]
    warm = np.full(2, 30.0)
    at = [end(warm, warm, warm, warm, np.full(2, top)) for top in (20.0, 21.0, 40.0, 41.0)]
    return p.dhw_store.limited, p.buffer_store_max_c, round((at[0] - at[1]) / (at[2] - at[3]), 6)


_lim_direct, _lim_mixed = _lim_piped("valve_upper_direct_slab"), _lim_piped(None)
R.check(
    "a slab piped straight to a combi store drinks its water: the user's limit does not bind that store; null: behind the valve it does. "
    "In both a kelvin at the top costs more than one at the bottom, at one ratio",
    _lim_direct[0] is False and _lim_direct[1] > 60.0 and _lim_mixed[0] is True and _lim_mixed[1] < 55.0 and _lim_mixed[2] == _lim_direct[2] < 0.99,
    repr((_lim_direct, _lim_mixed)))

_lim_tap = _lim_refused(np.where(np.arange(96) < 32, 0.4, 2.2), 50.0, 45.0)
R.check(
    "a combi store whose limit of 50 C lies under the 51.2 C that 45 C at the tap takes is charged to that and no further, and serves every window",
    51.1 < _lim_tap[1] <= 51.23 and _lim_tap[3] < 0.05, f"store to {_lim_tap[1]:.2f} C, {_lim_tap[3]:.2f} K*h a day short",
)


def _lim_everyday(limit, tap, **over):
    """The store's everyday limit and rating, the pump's stop from the space side and in store, and the set-point written on an ordinary step and a cycle's."""
    p = ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "dhw_setpoint": limit, "dhw_min_temp": tap, "dhw_legionella_enabled": False, **over})
    target = [dhw_step_target_c(p, cycle) for cycle in (False, True)]
    return tuple(round(float(x), 2) for x in (p.dhw_store.charge_max_temp, p.dhw_store.rating_max_temp, p.pump_heat_stop_c(30.0) or 0.0, p.buffer_store_max_c, *target))


_lim_days = [_lim_everyday(*a, **k) for a, k in (
    ((50.0, 45.0), {}), ((50.0, 45.0), _lim_cycle), ((55.0, 45.0), {}), ((50.0, 45.0), {"pump_max_outlet_c": 50.5}),
    ((50.0, 60.0), {"combi_dhw_effectiveness": 0.6}), ((50.0, 45.0), {"dhw_combi_tank_enabled": False}))]
R.check(
    "without a cycle a combi store stops, and the pump is asked to stop, at the user's limit or at what the tap minimum takes of the store where that is "
    "higher, never above 70 C or the pump's outlet; a cycle keeps its own temperature; null: a separate tank keeps the user's limit",
    _lim_days == [(51.18, 51.18, 51.18, 51.18, 51.18, 51.18), (51.18, 60.0, 51.18, 51.18, 51.18, 60.0), (55.0,) * 6,
                  (51.18, 51.18, 50.5, 50.5, 51.18, 51.18), (70.0,) * 6, (50.0, 50.0, 0.0, 70.0, 50.0, 50.0)], repr(_lim_days),
)

_lim_ripe = _lim_refused(np.ones(96), 50.0, 45.0, dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_combi_legionella_force=True)
R.check(
    "a disinfection cycle that comes due takes a combi store with a limit of 50 C to 60 C and holds it there for the 20 minutes that credit it, while the heating draws on it",
    59.9 < _lim_ripe[1] < 60.05 and _lim_ripe[4] >= 3 and _lim_tap[4] == 0, f"store to {_lim_ripe[1]:.2f} C, {_lim_ripe[4]} readings in a row at 59.5 C",
)

_lim_ripe55 = _lim_refused(np.ones(96), 55.0, 45.0, dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_combi_legionella_force=True)
R.check(
    "so does one that comes due in a combi store with a limit of 55 C, where the readiness before a window is capped under that limit",
    59.9 < _lim_ripe55[1] < 60.05 and _lim_ripe55[4] >= 3 and _lim_flat[4] == 0, f"store to {_lim_ripe55[1]:.2f} C, {_lim_ripe55[4]} readings in a row at 59.5 C",
)


def _lim_written(limit, tap, disinfection=None, step=1.0, high=None, **over):
    """What an entity of ``step`` degrees is written on an ordinary step and on a cycle's."""
    p = ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "dhw_setpoint": limit, "dhw_min_temp": tap, "dhw_combi_legionella_force": True,
                             "dhw_legionella_enabled": disinfection is not None, "dhw_legionella_temp": disinfection or 60.0, **over})
    grid = _lim_in.SetpointGrid("°C", step, None, high)
    return tuple(dhw_step_target_c(p, cycle, grid) for cycle in (False, True))


_lim_wrote = {
    "the tap takes 51.2": [_lim_written(50.0, 45.0, step=s) for s in (0.5, 1.0, 5.0)],
    "the entity ends at 52": [_lim_written(50.0, 45.0, step=s, high=52.0) for s in (1.0, 5.0)],
    "the limit is higher": [_lim_written(57.0, 45.0, step=s) for s in (0.5, 5.0)],
    "a cycle under the tap's need": [_lim_written(50.0, 50.0, 55.0, step=s) for s in (1.0, 5.0)],
    "a cycle over it": [_lim_written(50.0, 45.0, 60.0), _lim_written(50.0, 45.0, 58.0, step=5.0)],
    "a tank of its own": [_lim_written(52.0, 45.0, step=5.0, dhw_combi_tank_enabled=False)],
}
R.check(
    "where the tap takes more of a combi store than the user's limit the written set-point is that need rounded up onto the entity's step, inside its range, "
    "and a cycle never writes less than an ordinary step; null: the user's own limit is rounded down",
    _lim_wrote == {"the tap takes 51.2": [(51.5, 51.5), (52.0, 52.0), (55.0, 55.0)], "the entity ends at 52": [(52.0, 52.0), (50.0, 50.0)],
                   "the limit is higher": [(57.0, 57.0), (55.0, 55.0)], "a cycle under the tap's need": [(58.0, 58.0), (60.0, 60.0)],
                   "a cycle over it": [(52.0, 60.0), (55.0, 55.0)], "a tank of its own": [(50.0, 50.0)]}, repr(_lim_wrote),
)


def _lim_charged(start, power, steps, **over):
    """A combi store at ``start`` under ``steps`` steps of hot-water charge and no space heat, the emitters drawing on it: its walk, and the space side's flux
    read back beside the hot-water series of the walk."""
    model = ThermalModel(ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "heat_loss_coefficient": 0.2, "max_electrical_power": 6.0, **over}))
    outdoor, draws, plan = np.full(steps, 0.0), np.zeros(steps), np.full(steps, power)
    walk = model.simulate_trajectory_with_dhw(
        ThermalState(room_temperature=21.0, slab_temperature=28.0, dhw_temperature=start, buffer_tank_temperature=start, outdoor_temperature=0.0),
        np.zeros(steps), plan, _lim_om.WeatherSeries(outdoor_temps=outdoor), dt_hours=0.25, dhw_draw_rates=draws)[4]
    store = model.params.dhw_store
    return walk, _lim_tm.combi_space_net_kw(store, walk, _lim_tm.combi_dhw_net_series(model, walk, plan, draws, outdoor, dt_hours=0.25, level_kw=plan), 0.25)


_lim_at60, _lim_drawn = _lim_charged(57.0, 6.0, 6, **_lim_cycle)
_lim_at55, _lim_drawn55 = _lim_charged(54.0, 6.0, 6, dhw_legionella_enabled=False)
R.check(
    "a hot-water charge holds a combi store at the cycle's 60 C beside the heating's own draw, neither under it nor over; "
    "null: with no cycle the everyday limit refuses as before, short of 55 C by the heating's draw",
    np.all(np.abs(_lim_at60[2:] - 60.0) < 0.05) and np.all(_lim_drawn < -4.0)
    and abs(_lim_at55[-1] - 55.0 - _lim_drawn55[-1] * 0.25 / ThermalParameters(**{**_aw_base, **_aw_setups["combi store"]}).dhw_store.capacity_kwh_per_c) < 0.02,
    repr((np.round(_lim_at60, 3).tolist(), np.round(_lim_drawn, 2).tolist(), np.round(_lim_at55, 3).tolist(), np.round(_lim_drawn55, 2).tolist())),
)
_lim_drawn_tank = ThermalModel(ThermalParameters(**{**_aw_base, "dhw_legionella_temp": 60.0})).simulate_dhw_step(
    dhw_temp=59.5, dhw_power_thermal=12.0, hour_of_day=7.0, dt_hours=0.25, draw_power=4.0)
R.check("a separate tank's charge reaches the cycle's 60 C beside a draw of 4 kW in the same step", abs(_lim_drawn_tank - 60.0) < 1e-9, repr(_lim_drawn_tank))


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

_ed_weak = _sc_planner()
_ed_weak_plan, _ed_stale = np.zeros(_SC_N), []
_ed_weak_plan[4::8] = 0.05
_ed_asked, _ed_fits = _ed_weak_plan.copy(), _ed_weak._dhw_raise_fits


def _ed_fits_spy(candidate, base, ceiling, slot, plan, *args, **kwargs):
    held = plan.copy()
    held[slot] = _ed_asked[slot]
    walk = _ed_weak._dhw_plan_temps(held, 55.0, np.full(_SC_N, 5.0), np.zeros(_SC_N), 0.25)
    _ed_stale.append(float(np.max(np.abs(walk - base))))
    return _ed_fits(candidate, base, ceiling, slot, plan, *args, **kwargs)


_ed_weak._dhw_raise_fits = _ed_fits_spy
_ed_weak._apply_dhw_min_run(_ed_weak_plan, 55.0, np.full(_SC_N, 5.0), np.zeros(_SC_N), 0.25, 3.0, 0.5,
                            np.full(_SC_N, 55.0))
R.check(
    "a refused raise is walked back out of the reference track before the next slot is judged",
    len(_ed_stale) == 12 and max(_ed_stale) <= 1e-9,
    f"worst {max(_ed_stale, default=0.0):.6f} K",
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


def _rdy_day(limit=55.0, combi=True, tap_l=200.0, least=1.0):
    """A warm day's hot-water plan alone, no room heat beside it: ``(result, what is asked before the evening window)``."""
    opt = HeatPumpOptimizer(ThermalModel(ThermalParameters(
        dhw_enabled=True, dhw_combi_tank_enabled=combi, combi_potable_volume_l=140.0, buffer_tank_volume=300.0, dhw_tank_volume=300.0, mixing_valve_mode="manual",
        dhw_setpoint=limit, dhw_min_temp=45.0, dhw_windows=[(6.0, 8.5), (17.0, 22.0)], dhw_daily_consumption=tap_l,
        min_electrical_power=least, max_electrical_power=6.0)), OptimizationConfig(horizon_hours=24, time_step_minutes=15))
    zero = np.zeros(96)

    def no_heat(self, dhw, warm, h, p_max, init, reference, objective, *rest, **more):
        self._space_avail = None
        return zero, "optimal", float(objective(zero, dhw))

    with _lim_mock.patch.object(HeatPumpOptimizer, "_solve_space", no_heat):
        res = opt.optimize(inputs=solve_inputs(
            initial_state=ThermalState(room_temperature=22.0, slab_temperature=22.0, dhw_temperature=50.0, buffer_tank_temperature=50.0, outdoor_temperature=20.0,
                                       dhw_hours_since_legionella=20.0),
            prices=np.repeat([0.95, 1.3, 1.75, 1.3, 1.85, 1.3], [24, 8, 8, 24, 16, 16]), outdoor_temps=np.full(96, 20.0), wind_speeds=zero, precipitation=zero,
            solar_radiation=zero, start_time=datetime(2026, 7, 15)))
    return res, float(opt._dhw_requirement[67])


_rdy_full = _rdy_day()
R.check(
    "a combi store filled to its limit in cheap hours and cooled a little before the window is ready: nothing is missed, "
    "with no room heat to hold it hot",
    _rdy_full[0].dhw_breach_cost == 0.0 and 51.2 < _rdy_full[1] < 55.0, repr((_rdy_full[0].dhw_breach_cost, *_rdy_full[1:])),
)


def _rdy_asked(ready, combi=True, least=0.6, limit=55.0):
    """``_ready_when_full`` on one step that asks for ``ready``, its window's floor 51 C: what is asked then."""
    model = ThermalModel(ThermalParameters(dhw_enabled=True, dhw_combi_tank_enabled=combi, buffer_tank_volume=300.0, dhw_tank_volume=300.0,
                                           mixing_valve_mode="manual", dhw_setpoint=limit))
    h = SimpleNamespace(outdoor_temps=np.full(2, 20.0), humidity=None, dt=0.25)
    store = model.params.dhw_store
    got = _lim_om.DhwPlanner(model, OptimizationConfig(), None, None)._ready_when_full(store, np.array([0.0, ready]), np.array([20.0, 51.0]), h, least)
    return float(got[1]), store.charge_max_temp - least * model.marginal_cop(20.0, "dhw", store.charge_max_temp, None) * 0.25 / store.capacity_kwh_per_c


_rdy_top, _rdy_at = _rdy_asked(55.0)
_rdy_prices = np.ones(2)
R.check(
    "a combi store is asked before a window for no more than a full one keeps, its limit less what the pump's smallest charge adds; a readiness "
    "under that stands and 0.27 K short of it is priced, a window's floor stands, and a pump that can charge by any amount is asked for the limit",
    51.5 < _rdy_at < 54.5 and _rdy_top == _rdy_at and _rdy_asked(_rdy_at - 0.4)[0] == _rdy_at - 0.4 and _rdy_asked(55.0, least=6.0)[0] == 51.0
    and _rdy_asked(55.0, least=0.0)[0] == 55.0
    and _lim_om.hot_water_breach_cost(np.array([0.0, _rdy_top]), np.array([50.0, 50.0, _rdy_top - 0.27]), _rdy_prices) > 500.0,
    repr((_rdy_top, _rdy_at, _rdy_asked(55.0, least=6.0))),
)
_rdy_low = _rdy_day(limit=50.0)
R.check("a combi store whose limit lies under what the tap takes of it is asked before a window for that need, never for the limit",
        51.1 < _rdy_low[1] < 51.25, repr(_rdy_low[1]))
R.check("null: a tank of its own is asked for its limit as before", _rdy_asked(55.0, combi=False)[0] == 55.0, repr(_rdy_asked(55.0, combi=False)))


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

sys.exit(R.close("FEATURE CHECKS (DHW SEAM)"))
