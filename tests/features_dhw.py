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
from datetime import datetime, timedelta
from types import SimpleNamespace

import numpy as np
from homeassistant.util import dt as _dh_dt

from harness import FakeEntry, FakeHass, FakeState, Results, UTC, with_config

from heatpump_optimizer import disinfection as _dh_dis
from heatpump_optimizer import legionella as _dh_leg_mod
from heatpump_optimizer import pump_mode as _dh_pm
from heatpump_optimizer import wood_fuel as _dh_wf
from heatpump_optimizer.const import (
    CONF_DHW_DISINFECTION_MODE as _DH_MODE,
    CONF_DHW_DISINFECTION_SWITCH_ENTITY as _DH_ENTITY,
    CONF_EXTERNAL_HEAT_ENABLED as _DH_W_EXT,
    CONF_WOOD_FURNACE_EFFICIENCY as _DH_W_EFF,
    CONF_WOOD_FURNACE_ENABLED as _DH_W_ON,
    CONF_WOOD_PACKING as _DH_W_PACK,
    CONF_WOOD_PRICE_SEK_M3 as _DH_W_PRICE,
    CONF_WOOD_TANK_TOP_ENTITY as _DH_W_TOP,
    CONF_WOOD_TYPE as _DH_W_TYPE,
    DHW_LEGIONELLA_BOOST_MAX_HOURS,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _DhCoord
from heatpump_optimizer.freq_control import FREQ_MODE_CONTROL as _DH_CONTROL
from heatpump_optimizer.optimizer import (
    REASON_LEGIONELLA as _DH_LEG,
    _legionella_block as _dh_block,
    classify_dhw_steps as _dh_classify,
)
from heatpump_optimizer.pump_signals import PumpSignals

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

R.section("#4503: wood override parsers refuse non-finite numbers, bools, huge ints, floor timestamps and overflowed products")
_DH_W0 = datetime(2026, 1, 15, 18, 0, tzinfo=UTC)
_DH_WSTAMPS = [_DH_W0 + timedelta(hours=i) for i in range(6)]
_DH_W_OK = {
    _DH_W_ON: True, _DH_W_TOP: "sensor.tank_top", _DH_W_EXT: True,
    _DH_W_TYPE: "birch", _DH_W_PACK: "packed", _DH_W_PRICE: 1200.0,
    _DH_W_EFF: 75.0,
}
_dh_w_s0, _dh_w_s1 = _DH_WSTAMPS[1].isoformat(), _DH_WSTAMPS[3].isoformat()
_dh_w_s1s = (_DH_WSTAMPS[1] + timedelta(seconds=1)).isoformat()
_dh_w_nf_err = {
    f"liters={v!r}": _dh_wf._wood_slots_error(
        [{"liters": v, "start": _dh_w_s0, "end": _dh_w_s1}], _DH_WSTAMPS
    )
    for v in (0.0, "nan", "inf", "-inf", float("nan"), float("inf"), True, 10 ** 400)
}
_dh_w_nf_err["zero_hours"] = _dh_wf._wood_slots_error(
    [{"liters": 50.0, "start": _dh_w_s0, "end": _dh_w_s0}],
    _DH_WSTAMPS,
)
_dh_w_nf_err["start_floor"] = _dh_wf._wood_slots_error(
    [{"liters": 50.0, "start": "0001-01-01T00:00:00+05:00", "end": _dh_w_s1}],
    _DH_WSTAMPS,
)
_dh_w_nf_ok = {
    "half_liter": _dh_wf._wood_slots_error(
        [{"liters": 0.5, "start": _dh_w_s0, "end": _dh_w_s1}], _DH_WSTAMPS
    ),
    "one_hour": _dh_wf._wood_slots_error(
        [{"liters": 50.0, "start": _DH_WSTAMPS[1].isoformat(), "end": _DH_WSTAMPS[2].isoformat()}],
        _DH_WSTAMPS,
    ),
}
_dh_w_nf_kw = _dh_wf.wood_slots_to_kw(
    [{"liters": v, "start": _dh_w_s0, "end": _dh_w_s1}
     for v in ("nan", "inf", "-inf", True)]
    + ["not_a_dict", {"liters": 50.0, "start": "0001-01-01T00:00:00+05:00", "end": _dh_w_s1}],
    _DH_WSTAMPS, 1.0, "birch", "packed", 75.0,
)
_dh_w_nf_fuel = {
    f"price={v!r}": _dh_wf._wood_override_fuel({_DH_W_PRICE: v}, dict(_DH_W_OK))
    for v in ("nan", "inf", "-inf", 10 ** 400, True, None)
}
_dh_w_nf_fuel.update({
    f"eff={v!r}": _dh_wf._wood_override_fuel({_DH_W_EFF: v}, dict(_DH_W_OK))
    for v in ("nan", "inf", "-inf", 10 ** 400, True, None)
})
_dh_w_nf_fuel["cfg_no_price"] = _dh_wf._wood_override_fuel(
    {}, {k: v for k, v in _DH_W_OK.items() if k != _DH_W_PRICE}
)
_dh_w_nf_fuel["cfg_no_eff"] = _dh_wf._wood_override_fuel(
    {}, {k: v for k, v in _DH_W_OK.items() if k != _DH_W_EFF}
)
_dh_w_nf_sim = {
    "price_nan": _dh_wf.simulate_wood_slots(
        {_DH_W_PRICE: "nan", "wood_slots": [{"liters": 50, "start": _dh_w_s0, "end": _dh_w_s1}]},
        dict(_DH_W_OK), len(_DH_WSTAMPS), 1.0, _DH_WSTAMPS[0]),
    "price_inf": _dh_wf.simulate_wood_slots(
        {_DH_W_PRICE: "inf", "wood_slots": [{"liters": 50, "start": _dh_w_s0, "end": _dh_w_s1}]},
        dict(_DH_W_OK), len(_DH_WSTAMPS), 1.0, _DH_WSTAMPS[0]),
    "eff_nan": _dh_wf.simulate_wood_slots(
        {_DH_W_EFF: "nan", "wood_slots": [{"liters": 50, "start": _dh_w_s0, "end": _dh_w_s1}]},
        dict(_DH_W_OK), len(_DH_WSTAMPS), 1.0, _DH_WSTAMPS[0]),
    "liters_nan": _dh_wf.simulate_wood_slots(
        {"wood_slots": [{"liters": "nan", "start": _dh_w_s0, "end": _dh_w_s1}]},
        dict(_DH_W_OK), len(_DH_WSTAMPS), 1.0, _DH_WSTAMPS[0]),
    "start_floor": _dh_wf.simulate_wood_slots(
        {"wood_slots": [{"liters": 50, "start": "0001-01-01T00:00:00+05:00", "end": _dh_w_s1}]},
        dict(_DH_W_OK), len(_DH_WSTAMPS), 1.0, _DH_WSTAMPS[0]),
    "sek_overflow": _dh_wf.simulate_wood_slots(
        {_DH_W_PRICE: 1e308, "wood_slots": [{"liters": 50000, "start": _dh_w_s0, "end": _dh_w_s1}]},
        dict(_DH_W_OK), len(_DH_WSTAMPS), 1.0, _DH_WSTAMPS[0]),
    # Finite wood_sek (1e304) with overflowing per-step rate so only the kw finiteness clause catches it.
    "kw_overflow": _dh_wf.simulate_wood_slots(
        {_DH_W_PRICE: 1.0, "wood_slots": [{"liters": 1e307, "start": _dh_w_s0, "end": _dh_w_s1s}]},
        dict(_DH_W_OK), len(_DH_WSTAMPS), 1.0, _DH_WSTAMPS[0]),
    "null": _dh_wf.simulate_wood_slots(
        {_DH_W_PRICE: 800.0, "wood_slots": [{"liters": 50, "start": _dh_w_s0, "end": _dh_w_s1}]},
        dict(_DH_W_OK), len(_DH_WSTAMPS), 1.0, _DH_WSTAMPS[0]),
}
_dh_w_nf_want_kwh = _dh_wf.liters_to_kwh(50, "birch", "packed", 75.0)
R.check(
    "#4503: wood override parsers refuse non-finite numbers, bools, huge ints, floor timestamps and overflowed products",
    all(v == "invalid_wood_slots" for v in _dh_w_nf_err.values())
    and all(v is None for v in _dh_w_nf_ok.values())
    and _dh_w_nf_kw == [0.0] * len(_DH_WSTAMPS)
    and all(v is None for v in _dh_w_nf_fuel.values())
    and all(_dh_w_nf_sim[k] == ("wood_fuel_not_ready", None, 0.0) for k in ("price_nan", "price_inf", "eff_nan"))
    and all(_dh_w_nf_sim[k] == ("invalid_wood_slots", None, 0.0)
            for k in ("liters_nan", "start_floor", "sek_overflow", "kw_overflow"))
    and _dh_w_nf_sim["null"][0] is None and _dh_w_nf_sim["null"][2] == 40.0
    and _dh_w_nf_sim["null"][1] is not None and abs(sum(_dh_w_nf_sim["null"][1]) - _dh_w_nf_want_kwh) < 1e-9,
    f"err={_dh_w_nf_err!r} ok={_dh_w_nf_ok!r} kw={_dh_w_nf_kw!r} fuel={_dh_w_nf_fuel!r} sim={_dh_w_nf_sim!r}",
)

sys.exit(R.close("FEATURE CHECKS (DHW SEAM)"))
