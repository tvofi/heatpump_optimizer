"""Feature checks of the dhw seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_dhw.py

This is the `dhw` seam's script. The frozen feature script takes no new span
and no new line (dev/audit/harnesses/features_freeze.py); the legionella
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

import numpy as np
from homeassistant.util import dt as _dh_dt

from harness import FakeEntry, FakeHass, FakeState, Results, UTC, with_config

from heatpump_optimizer import away as _dh_away
from heatpump_optimizer import disinfection as _dh_dis
from heatpump_optimizer import legionella as _dh_leg_mod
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
    REASON_LEGIONELLA as _DH_LEG,
    _legionella_block as _dh_block,
    classify_dhw_steps as _dh_classify,
)
from heatpump_optimizer.pump_signals import PumpSignals
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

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
    and _dh_block([True, False, True], 0) == range(0, 1),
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
_aw_valve = {"mixing_valve_mode": "smart_write"}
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
    kwh = float(np.sum(result.dhw_power_schedule)) * cfg.dt_hours
    return params, kwh, float(max(result.dhw_temp_trajectory))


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
    _, _aw_leg, _aw_top = _aw_plan(_aw_name, _aw_away, hours_since=1000.0)
    R.check(
        f"#4437 ({_aw_name}): away, a due legionella cycle still reaches the disinfection temperature",
        _aw_leg > 0.0 and _aw_top >= _aw_hp.dhw_legionella_temp - 0.1, f"{_aw_leg:.3f} kWh to {_aw_top:.1f} C",
    )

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
    planner = _pl_dp.DhwPlanner(_PlModel(params), SimpleNamespace(pv_export_price=0.0))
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
from datetime import datetime as _bl_dt  # noqa: E402

from profiles import house as _bl_house, prices as _bl_prices, solve_inputs as _bl_inputs  # noqa: E402

from heatpump_optimizer import dhw_charges as _bl_dc  # noqa: E402
from heatpump_optimizer import optimizer as _bl_om  # noqa: E402
from heatpump_optimizer import thermal_model as _bl_tm  # noqa: E402

_BL_N = 96
_BL_START = _bl_dt(2026, 1, 15, tzinfo=UTC)
_BL_STATE = _bl_tm.ThermalState(room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
                                slab_temperature=21.0, buffer_tank_temperature=35.0, dhw_temperature=50.0)


def _bl_params(derate=0.2, **over):
    return _bl_tm.ThermalParameters(dhw_enabled=True, min_electrical_power=1.0, max_electrical_power=5.0,
                                    cop_partload_derate=derate, **over)


def _bl_planner(params, **over):
    return _pl_dp.DhwPlanner(_bl_tm.ThermalModel(params), SimpleNamespace(pv_export_price=0.0, clamp_planned_levels=False), **over)


# The planner's tank walk and the published one, over one schedule of both legs.
_bl_p = _bl_params()
_bl_pl = _bl_planner(_bl_p)
_bl_space, _bl_plan = np.full(_BL_N, 2.0), np.where(np.arange(_BL_N) % 8 < 3, 2.5, 0.0)
_bl_hours = np.arange(_BL_N) / 4.0
_bl_draws = np.asarray(_bl_pl.model.dhw_draw_rates(_bl_hours % 24.0), dtype=float)
_bl_walk = _bl_pl._dhw_plan_temps(_bl_plan, 50.0, np.full(_BL_N, -5.0), _bl_draws, 0.25, beside_kw=_bl_space)
_bl_published = _bl_pl.model.simulate_trajectory_with_dhw(
    _BL_STATE, _bl_space, _bl_plan, _bl_tm.WeatherSeries(outdoor_temps=np.full(_BL_N, -5.0)),
    step_hours=_bl_hours, dhw_draw_rates=_bl_draws)[4]
R.check(
    "the planner's tank walk beside 2 kW of space heat is the published hot-water track",
    float(np.max(np.abs(_bl_walk - _bl_published))) <= 1e-6,
    f"worst {float(np.max(np.abs(_bl_walk - _bl_published))):.6f} K",
)


def _bl_build(planner, space, legionella_hours=None, p_max=5.0, **inputs):
    """One hot-water build on a 24 h horizon beside ``space``, with the context the program was handed."""
    state = _pl_replace(_BL_STATE, dhw_hours_since_legionella=legionella_hours)
    horizon = SimpleNamespace(
        initial_state=state, prices=np.asarray(_bl_prices("winter_typical", _BL_START), dtype=float)[:_BL_N],
        n_steps=_BL_N, dt=0.25, step_hours=_bl_hours, start_time=_BL_START, power_caps_extra=None, outdoor_temps=np.full(_BL_N, -5.0),
        wind_speeds=np.zeros(_BL_N), precipitation=np.zeros(_BL_N), solar_radiation=np.zeros(_BL_N),
        external_heat_kw=None, valve_targets=None, humidity=None, dhw_pins=None, step_weekdays=None,
        holiday_flags=None, **inputs)
    real, seen = planner._plan_dhw_min_cost, []
    planner._plan_dhw_min_cost = lambda ctx, *a, **k: seen.append(ctx) or real(ctx, *a, **k)
    plan = planner._build_dhw_requirements(horizon, p_max=p_max, space_demand=space)[0]
    return plan.schedule, seen[0]


# Null: at derate 0 the context carries no space draw and every conversion is the one without it.
_bl_zero = _bl_params(0.0)
_bl_zero_ctx = _bl_build(_bl_planner(_bl_zero), _bl_space)[1]
_bl_zero_walk = _bl_planner(_bl_zero)
R.check(
    "null: at derate 0 the planner's context carries no space draw, and the walk and the inverse beside one "
    "are bit-equal to those without",
    _bl_zero_ctx.beside_kw is None
    and np.array_equal(
        _bl_zero_walk._dhw_plan_temps(_bl_plan, 50.0, np.full(_BL_N, -5.0), _bl_draws, 0.25, beside_kw=_bl_space),
        _bl_zero_walk._dhw_plan_temps(_bl_plan, 50.0, np.full(_BL_N, -5.0), _bl_draws, 0.25))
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
    _bl_runs._plan_dhw_cheapest_first(_bl_context, 42.0, _bl_need, _bl_draws, np.full(_BL_N, 60.0))
    _bl_runs._repair_dhw_floor(_bl_context, plan=np.zeros(_BL_N), initial_temp=42.0, draw_rates=_bl_draws,
                               requirement=_bl_need, max_temp=np.full(_BL_N, 60.0))
finally:
    for _bl_mod, _bl_name, _bl_fn in _bl_real:
        setattr(_bl_mod, _bl_name, _bl_fn)
_bl_sites = {"_plan_dhw_min_cost", "_dhw_legionella_ceilings", "_repair_dhw_floor", "_plan_dhw_cheapest_first",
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

R.section("D12-s3-04: a pump whose minimum is above 0.8 of nameplate runs hot water at that minimum")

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

R.section("hot water's planner edges: the refill premium, the program's rows, the taper beside and its yields")

from heatpump_optimizer import dhw_planner as _ed_dp  # noqa: E402

_ed_hubs = None
try:
    _ed_hubs = _aw_coord._solve_hubs(96, banded=False)[1]
except NameError as err:
    _ed_hubs = repr(err)
R.check(
    "an unbanded solve copy is built, with no away values to lay over it",
    isinstance(_ed_hubs, ThermalParameters), str(_ed_hubs)[:200],
)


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
_ed_planner = _pl_dp.DhwPlanner(_PlModel(_ed_params), SimpleNamespace(pv_export_price=0.0))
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
_ed_time, _ed_plan_fn = _bl_dc.time, _bl_dc._StoreProgram.plan
_ed_yields, _ed_programs = [], []
_bl_dc.time = SimpleNamespace(sleep=_ed_yields.append)
_bl_dc._StoreProgram.plan = lambda self, *a: _ed_programs.append(1) or _ed_plan_fn(self, *a)
try:
    _ed_alone = _bl_build(_bl_planner(_bl_p, charge_runs=_bl_dc.ChargeRuns(0.5, False, False)), None,
                          legionella_hours=24.0 * 30)[1]
finally:
    _bl_dc.time, _bl_dc._StoreProgram.plan = _ed_time, _ed_plan_fn
    for _bl_mod, _bl_name, _bl_fn in _bl_real:
        setattr(_bl_mod, _bl_name, _bl_fn)
R.check(
    "at a derate with no space plan, the charges are sized with nothing beside them",
    _ed_alone.beside_kw is None and {"_plan_dhw_min_cost", "_rise", "_to_ceiling"} <= set(_bl_seen)
    and all(v == {0.0} for v in _bl_seen.values()),
    str({k: sorted(v) for k, v in _bl_seen.items()}),
)
R.check(
    "the store program lets other threads in every 8th of its 96 steps, without sleeping",
    bool(_ed_programs) and _ed_yields == [0] * (12 * len(_ed_programs)),
    f"{len(_ed_programs)} runs, {len(_ed_yields)} yields {sorted(set(_ed_yields))}",
)

_ed_need = np.where(np.arange(_BL_N) == 40, 55.0, 40.0)
_ed_greedy = _bl_planner(_bl_p)
_ed_ctx2 = _bl_build(_ed_greedy, _bl_space)[1]
_ed_filled = _ed_greedy._plan_dhw_cheapest_first(_ed_ctx2, 42.0, _ed_need, _bl_draws, np.full(_BL_N, 60.0))
_ed_walk = _ed_greedy._ctx_temps(_ed_ctx2, 42.0, _bl_draws, _ed_filled)
R.check(
    "the greedy pass re-simulates the tank after each charge, so it stops buying once the requirement is met",
    55.0 - 0.1 <= float(_ed_walk[41]) <= 55.5,
    f"tank at the required step {float(_ed_walk[41]):.3f} C",
)


def _ed_external(active):
    """The first two hours' charging steps of one build, cheapest at its start, with external heat ``active``."""
    global _bl_prices, _BL_STATE
    prices, state = _bl_prices, _BL_STATE
    _bl_prices = lambda *a: np.r_[np.full(8, 0.05), np.full(_BL_N - 8, 2.0)]  # noqa: E731
    _BL_STATE = _pl_replace(state, dhw_temperature=46.0, external_heat_active=active)
    try:
        return np.nonzero(_bl_build(_bl_planner(_bl_p), _bl_space)[0][:8])[0].size
    finally:
        _bl_prices, _BL_STATE = prices, state


_ed_ext = (_ed_external(False), _ed_external(True))
R.check(
    "external heat beside a tank that coasts over its floor drops the first two hours' charging",
    _ed_ext[0] > 0 and _ed_ext[1] == 0, f"charging steps without and with: {_ed_ext}",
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

_ed_chain = _bl_planner(_bl_p)
_ed_marked, _ed_handed = np.where(np.arange(_BL_N) == 3, 2.0, 0.0), []
_ed_greed = _ed_chain._plan_dhw_cheapest_first
_ed_chain._apply_dhw_min_run = lambda **kwargs: _ed_marked.copy()
_ed_chain._plan_dhw_cheapest_first = lambda *a, **k: _ed_handed.append(k["initial_plan"].copy()) or _ed_greed(*a, **k)
_bl_build(_ed_chain, _bl_space)
R.check(
    "the greedy top-up starts from the minimum-run repair's schedule",
    bool(_ed_handed) and np.array_equal(_ed_handed[-1], _ed_marked),
)

sys.exit(R.close("FEATURE CHECKS (DHW SEAM)"))
