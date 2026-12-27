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

import numpy as np
from homeassistant.util import dt as _dh_dt

from harness import FakeEntry, FakeHass, FakeState, Results, UTC, with_config

from heatpump_optimizer import away as _dh_away
import solve_state  # noqa: E402,F401  (setters for the pipeline's read-only names)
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
from heatpump_optimizer import thermal_model as _aw_tm  # noqa: E402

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
    # A combi store's step refuses the charge over the store's rating (``rating_max_temp``, 60 C here) and then
    # gives the house its heat, so its published peak reads 59.52 C, at home too. The plan is judged without that
    # refusal: it reaches the temperature, and the published plan buys the same energy.
    _, _aw_leg, _aw_top = _aw_plan(_aw_name, _aw_away, hours_since=1000.0)
    _aw_full, _aw_home_top = (_aw_leg, _aw_top), _aw_plan(_aw_name, None, hours_since=1000.0)[2]
    if _aw_hp.combi_tank_active:
        _aw_step = _aw_tm.store_step
        _aw_tm.store_step = lambda *a: (lambda s: (s[0], 0.0, *s[2:]))(_aw_step(*a))
        try:
            _aw_full = _aw_plan(_aw_name, _aw_away, hours_since=1000.0)[1:]
        finally:
            _aw_tm.store_step = _aw_step
    R.check(
        f"#4437 ({_aw_name}): away, a due legionella cycle still reaches the disinfection temperature",
        _aw_leg > 0.0 and _aw_full[1] >= _aw_hp.dhw_legionella_temp - 0.1 and abs(_aw_leg - _aw_full[0]) <= 0.05
        and _aw_top >= _aw_home_top - 0.1,
        f"{_aw_leg:.3f} kWh to {_aw_top:.2f} C, unrefused {_aw_full[0]:.3f} kWh to {_aw_full[1]:.2f} C, "
        f"at home {_aw_home_top:.2f} C",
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
    _s1d_pleak._dhw_legionella_ceilings, _s1d_h(4, dt=10.0), params=_s1d_pleak.model.params,
    draw_rates=np.zeros(4), floor_temps=np.full(4, 40.0), p_dhw_run=3.0,
    legionella_due=True, legionella_hour=20.0, legionella_step=2)
_s1d_pzc = _s1d_planner(dhw_tank_volume=0.0, dhw_setpoint=55.0, dhw_legionella_temp=65.0)
_s1d_czc = _s1d_try(
    _s1d_pzc._dhw_legionella_ceilings, _s1d_h(3), params=_s1d_pzc.model.params,
    draw_rates=np.zeros(3), floor_temps=np.full(3, 40.0), p_dhw_run=3.0,
    legionella_due=True, legionella_hour=0.25, legionella_step=1)
_s1d_pzn = _s1d_planner(dhw_tank_volume=200.0, dhw_setpoint=55.0, dhw_legionella_temp=65.0)
_s1d_czn = _s1d_try(
    _s1d_pzn._dhw_legionella_ceilings, _s1d_h(0), params=_s1d_pzn.model.params,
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
