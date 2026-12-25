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
from heatpump_optimizer import tank_top as _dh_tank_top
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


R.section("R12: a missing tank reading is not a hot tank")
from heatpump_optimizer import coordinator as _tm_co  # noqa: E402
from heatpump_optimizer import tank_memory as _tm  # noqa: E402
from heatpump_optimizer.inputs import InputReading as _TmReading  # noqa: E402

_tm_now = _dh_dt.now()


def _tm_read(value=None):
    return _TmReading("k", "sensor.x", value=value, problem=None if value is not None else "unavailable")


_tm_plan = SimpleNamespace(timestamps=[_tm_now], dhw_temp_trajectory=[47.0], buffer_temp_trajectory=[33.0])


def _tm_stand(tank):
    return {"dhw": (41.0, "kept"), "buffer": (21.0, "assumed")}[tank]


def _tm_levels(combi=False, dhw=None, buffer=None, plan=None, stand=_tm_stand):
    return tuple(_tm_co.tank_levels(combi, _tm_read(dhw), _tm_read(buffer), plan, _tm_now, stand))


R.check(
    "R12: tank_levels takes the reading over the plan and the stand-in",
    _tm_levels(dhw=50.0, buffer=30.0, plan=_tm_plan) == (50.0, 30.0, "read", "read"),
)
R.check("R12: with no reading it takes the plan's own trajectory", _tm_levels(plan=_tm_plan) == (47.0, 33.0, "plan", "plan"))
R.check("R12: with neither it takes the stand-in, tank by tank", _tm_levels() == (41.0, 21.0, "kept", "assumed"))
R.check("R12: with no stand-in an unknown tank stays None", _tm_levels(stand=None) == (None, None, None, None))
R.check(
    "R12: a combi store is one level: buffer probe, else hot water probe, else plan, else the hot water rule",
    [_tm_levels(True, 44.0, 45.0), _tm_levels(True, 44.0), _tm_levels(True, plan=_tm_plan), _tm_levels(True)]
    == [(45.0, 45.0, "read", "read"), (44.0, 44.0, "read", "read"), (33.0, 33.0, "plan", "plan"),
        (41.0, 41.0, "kept", "kept")],
)

_tm_cfg = SimpleNamespace(dhw_temp_entity="sensor.tank", buffer_tank_temp_entity="sensor.buffer")
_tm_params = ThermalParameters(dhw_enabled=True, dhw_min_temp=45.0, dhw_tank_volume=200.0, buffer_tank_volume=500.0,
                               mixing_valve_mode="manual", tank_room_temp=20.0)
_tm_combi = ThermalParameters(dhw_enabled=True, dhw_min_temp=45.0, buffer_tank_volume=500.0, mixing_valve_mode="smart_write",
                              dhw_combi_tank_enabled=True, combi_potable_volume_l=40.0, tank_room_temp=20.0)


def _tm_memory(**records):
    memory = _tm.TankMemory(FakeHass(), f"tm{next(_dh_ids)}")
    memory.records = {tank: _tm._Kept(*row) for tank, row in records.items()}
    return memory


def _tm_stood(memory, tank, params=_tm_params, cfg=_tm_cfg):
    return memory.stand_in(params, cfg, _tm_now)(tank)


_tm_ago = _tm_now - timedelta(hours=10)
_tm_dhw_cooled = 20.0 + 20.0 * np.exp(-_tm_params.dhw_tank_heat_loss_coefficient / _tm_params.dhw_tank_thermal_mass * 10)
_tm_buf_cooled = 20.0 + 20.0 * np.exp(-_tm_params.buffer_tank_heat_loss_coefficient / _tm_params.buffer_tank_thermal_mass * 10)
_tm_got = _tm_stood(_tm_memory(dhw=(40.0, _tm_ago, "sensor.tank")), "dhw")
R.check(
    "R12: a kept hot water reading is cooled to the tank room at the standby rate",
    _tm_got[1] == "kept" and abs(_tm_got[0] - _tm_dhw_cooled) < 1e-9 and 20.0 < _tm_got[0] < 40.0, f"{_tm_got}",
)
_tm_got = _tm_stood(_tm_memory(buffer=(40.0, _tm_ago, "sensor.buffer")), "buffer")
R.check(
    "R12: a kept buffer reading is cooled at the buffer's own rate",
    _tm_got[1] == "kept" and abs(_tm_got[0] - _tm_buf_cooled) < 1e-9 and abs(_tm_buf_cooled - _tm_dhw_cooled) > 0.1,
    f"{_tm_got}",
)
R.check("R12: a reading of age zero is taken as it is",
        _tm_stood(_tm_memory(dhw=(40.0, _tm_now, "sensor.tank")), "dhw") == (40.0, "kept"))
R.check(
    "R12: nothing kept assumes the hot water minimum and the buffer's room temperature",
    (_tm_stood(_tm_memory(), "dhw"), _tm_stood(_tm_memory(), "buffer")) == ((45.0, "assumed"), (20.0, "assumed")),
)
_tm_no_probe = SimpleNamespace(dhw_temp_entity=None, buffer_tank_temp_entity=None)
R.check(
    "R12: a record of another sensor, of no configured sensor, or ahead of the clock is ignored",
    [_tm_stood(_tm_memory(dhw=(60.0, _tm_ago, "sensor.other")), "dhw"),
     _tm_stood(_tm_memory(dhw=(60.0, _tm_ago, "sensor.tank")), "dhw", cfg=_tm_no_probe),
     _tm_stood(_tm_memory(dhw=(60.0, _tm_now + timedelta(seconds=1), "sensor.tank")), "dhw")]
    == [(45.0, "assumed")] * 3,
)
R.check(
    "R12: an install with no hot water, or no modelled buffer, gets no stand-in",
    (_tm_stood(_tm_memory(), "dhw", ThermalParameters(dhw_enabled=False)),
     _tm_stood(_tm_memory(), "buffer", ThermalParameters()),
     _tm_stood(_tm_memory(), "dhw", ThermalParameters(dhw_enabled=True, dhw_tank_volume=0.0)),
     _tm_stood(_tm_memory(), "buffer", ThermalParameters(two_zone_enabled=True, buffer_tank_volume=0.0)))
    == ((None, None),) * 4,
)
R.check(
    "R12: a two-zone model's buffer is stood in for without a valve",
    _tm_stood(_tm_memory(), "buffer", ThermalParameters(two_zone_enabled=True, tank_room_temp=18.0)) == (18.0, "assumed"),
)
_tm_tap = _tm_combi.dhw_store.store_temp_for_tap(45.0)
_tm_got = _tm_stood(_tm_memory(), "dhw", _tm_combi)
R.check("R12: a combi store assumes the store temperature that delivers the minimum at the tap",
        _tm_combi.combi_tank_active and _tm_got == (_tm_tap, "assumed") and _tm_tap > 45.0, f"{_tm_got}")
_tm_got = [_tm_stood(_tm_memory(dhw=(30.0, _tm_ago, "sensor.tank"), buffer=(50.0, _tm_now, "sensor.buffer")), "dhw", _tm_combi),
           _tm_stood(_tm_memory(dhw=(31.0, _tm_now, "sensor.tank"), buffer=(50.0, _tm_ago, "sensor.buffer")), "dhw", _tm_combi),
           _tm_stood(_tm_memory(buffer=(32.0, _tm_now, "sensor.buffer")), "dhw", _tm_combi)]
R.check("R12: a combi store takes the newest record of either probe",
        _tm_got == [(50.0, "kept"), (31.0, "kept"), (32.0, "kept")], f"{_tm_got}")


def _tm_note(memory, now, dhw=None, buffer=None, ids=("sensor.tank", "sensor.buffer")):
    _asyncio.run(memory.async_note(now, ((_tm_read(dhw), ids[0]), (_tm_read(buffer), ids[1]))))


def _tm_disk(memory):
    return _asyncio.run(memory.store().async_load())


_tm_real_now, _tm_now = _tm_now, _tm_now - timedelta(hours=1)
_tm_m = _tm_memory()
_tm_note(_tm_m, _tm_now)
_tm_note(_tm_m, _tm_now, dhw=50.0, ids=(None, None))
R.check("R12: no reading, or a reading of no configured sensor, is neither kept nor saved",
        _tm_m.records == {} and _tm_disk(_tm_m) is None)
_tm_note(_tm_m, _tm_now, dhw=50.0)
_tm_first = _tm_disk(_tm_m)
_tm_note(_tm_m, _tm_now + timedelta(minutes=14), dhw=51.0)
_tm_held = _tm_disk(_tm_m)["dhw"]["level_c"]
_tm_note(_tm_m, _tm_now + timedelta(minutes=15), buffer=30.0)
_tm_due = _tm_disk(_tm_m)
_tm_note(_tm_m, _tm_now - timedelta(minutes=1), dhw=52.0)
R.check(
    "R12: a real reading is saved at once, then at most every 15 minutes, and again after a clock step back",
    _tm_first == {"dhw": {"level_c": 50.0, "at": _tm_now.isoformat(), "entity_id": "sensor.tank"}}
    and _tm_held == 50.0 and (_tm_due["dhw"]["level_c"], _tm_due["buffer"]["level_c"]) == (51.0, 30.0)
    and _tm_disk(_tm_m)["dhw"]["level_c"] == 52.0,
    f"{_tm_first} {_tm_held} {_tm_due}",
)


_tm_now = _tm_real_now


def _tm_restored(payload):
    memory = _tm_memory()
    _asyncio.run(memory.store().async_save(payload))
    _asyncio.run(memory.async_restore())
    return memory


def _tm_row(level=40.0, at=None, entity="sensor.tank"):
    return {"level_c": level, "at": (at or _tm_ago).isoformat(), "entity_id": entity}


R.check("R12: a stored record is restored", _tm_restored({"dhw": _tm_row()}).records == {"dhw": (40.0, _tm_ago, "sensor.tank")})
_tm_bad = [
    {"dhw": _tm_row(at=_tm_now + timedelta(days=2))}, {"dhw": _tm_row(level=None)},
    {"dhw": {**_tm_row(), "at": "soon"}}, {"dhw": _tm_row(entity=None)}, {"dhw": 7},
]
R.check("R12: a record ahead of the clock, or missing its level, time or sensor, restores nothing",
        all(_tm_restored(p).records == {} for p in _tm_bad))
_tm_m = _tm_memory(dhw=(52.0, _tm_now, "sensor.tank"))
_asyncio.run(_tm_m.store().async_save({"dhw": _tm_row()}))
_asyncio.run(_tm_m.async_restore())
R.check("R12: a late read does not replace a reading taken since", _tm_m.records["dhw"].level_c == 52.0)


class _TmBroken:
    async def async_load(self):
        raise OSError("disk")


_tm_m = _tm_memory()
_tm_m.store = _TmBroken
_asyncio.run(_tm_m.async_restore())
R.check("R12: an unreadable record restores nothing", _tm_m.records == {})


class _TmHass(FakeHass):
    """Runs what the constructor spawns, so the setup reads are real."""

    def async_create_task(self, coro, *_a, **_k):
        task = _asyncio.ensure_future(coro)
        self._tasks.append(task)
        return task


def _tm_restart(stored=None, reading=None, **over):
    """A new coordinator's setup reads and first cycle: (coordinator, its state)."""
    hass, entry = _TmHass(), FakeEntry(data={**_DH_BASE, "dhw_min_temperature": 45.0, **over})
    entry.entry_id = f"tm{next(_dh_ids)}"
    if stored is not None:
        _asyncio.run(_tm.TankMemory(hass, entry.entry_id).store().async_save(stored))
    if reading is not None:
        hass.states.set("sensor.tank", FakeState(str(reading), last_updated=_dh_dt.now(), unit="°C"))
    async def go():
        coord = _DhCoord(hass, entry)
        await _asyncio.gather(*hass._tasks)
        await coord._update_current_state()
        return coord

    coord = _asyncio.run(go())
    return coord, _tm_co._ctx_of(coord)._current_state


def _tm_first_kwh(coord, state):
    """Hot water planned in the first hour of a flat-price solve on ``state``."""
    params = _tm_co._ctx_of(coord)._thermal_params
    result = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig()).optimize(inputs=SolveInputs(
        state=_dh_replace(state), forecast=ForecastSeries(
            prices=np.full(96, 1.0), outdoor_temps=np.full(96, 5.0), wind_speeds=np.zeros(96),
            precipitation=np.zeros(96), solar_radiation=np.zeros(96)),
        start_time=datetime(2026, 1, 15, 6, 0)))
    return float(np.sum(result.dhw_power_schedule[:4])) * 0.25


def _tm_published(coord):
    return coord._dhw_view()["dhw_temperature"], coord._thermal_view()["buffer_tank_temperature"]


_tm_kc, _tm_ks = _tm_restart({"dhw": _tm_row(at=_dh_dt.now() - timedelta(hours=1))})
_tm_kwh = _tm_first_kwh(_tm_kc, _tm_ks)
R.check(
    "R12: a restart with the sensor gone and 40 C kept an hour ago plans hot water at once",
    38.0 < _tm_ks.dhw_temperature < 40.0 and _tm_kwh > 0.0, f"{_tm_ks.dhw_temperature} {_tm_kwh}",
)
_tm_ac, _tm_as = _tm_restart()
_tm_kwh = _tm_first_kwh(_tm_ac, _tm_as)
R.check(
    "R12: the same restart with nothing kept assumes the minimum and plans hot water at once",
    _tm_as.dhw_temperature == 45.0 and _tm_kwh > 0.0, f"{_tm_as.dhw_temperature} {_tm_kwh}",
)
R.check(
    "R12: a kept or assumed level is never published as a reading",
    _tm_published(_tm_kc)[0] is None and _tm_published(_tm_ac)[0] is None,
    f"{_tm_published(_tm_kc)} {_tm_published(_tm_ac)}",
)
_tm_rc, _tm_rs = _tm_restart({"dhw": _tm_row(at=_dh_dt.now())}, reading=52.0)
R.check(
    "R12: with the reading back the level and the published value are the reading",
    _tm_rs.dhw_temperature == 52.0 and _tm_published(_tm_rc)[0] == 52.0,
    f"{_tm_rs.dhw_temperature} {_tm_published(_tm_rc)}",
)
_tm_rc._optimization_result = SimpleNamespace(
    timestamps=[_dh_dt.now()], dhw_temp_trajectory=[47.0], buffer_temp_trajectory=[],
    predictive_info={})
_tm_rc.hass.states.set("sensor.tank", FakeState("unavailable", last_updated=_dh_dt.now()))
_asyncio.run(_tm_rc._update_current_state())
R.check(
    "R12: a plan-seeded level publishes as before",
    _tm_co._ctx_of(_tm_rc)._current_state.dhw_temperature == 47.0 and _tm_published(_tm_rc)[0] == 52.0,
    f"{_tm_published(_tm_rc)}",
)
_tm_hot, _tm_hs = _tm_restart({"dhw": _tm_row(level=75.0, at=_dh_dt.now())}, dhw_legionella_temperature=60.0)
_tm_due_since = _dh_dt.now() - timedelta(days=8)
_tm_hot._legionella.last_cycle = _tm_due_since
_asyncio.run(_tm_hot._update_current_state())
_tm_hs = _tm_co._ctx_of(_tm_hot)._current_state
R.check(
    "R12: a kept level above the disinfection temperature credits no cycle",
    _tm_hs.dhw_temperature > 70.0 and _tm_hot._legionella.last_cycle == _tm_due_since,
    f"{_tm_hs.dhw_temperature} {_tm_hot._legionella.last_cycle}",
)
_, _tm_off = _tm_restart(dhw_enabled=False)
R.check(
    "R12: an install with no hot water and no modelled buffer keeps the state's start values",
    (_tm_off.dhw_temperature, _tm_off.buffer_tank_temperature)
    == (ThermalState().dhw_temperature, ThermalState().buffer_tank_temperature),
    f"{_tm_off.dhw_temperature} {_tm_off.buffer_tank_temperature}",
)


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
from heatpump_optimizer import boost as _r12_boost  # noqa: E402
from heatpump_optimizer import fault_hold as _r12_fault  # noqa: E402
from heatpump_optimizer import pump_arbiter as _r12_arb  # noqa: E402
from heatpump_optimizer.plan_step import plan_step_index as _r12_index  # noqa: E402
from heatpump_optimizer.tank_top import SensorStep as _R12Step  # noqa: E402
from plants import _R9F13_NOW as _R12_NOW, _r9f13_make as _r12_make  # noqa: E402

R.section("R12: the disinfection cycle is held to its end")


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
    """A guard on a fake bus, a frozen clock and a settable plan, interrupt and tank."""

    def __init__(self, entry_id, hass=None, config=None):
        self.hass = hass or FakeHass()
        self.action = {"dhw_reason": _DH_LEG}
        self.why = None
        self.tank = 50.0
        self.params = ThermalParameters(dhw_enabled=True, dhw_legionella_enabled=True,
                                        dhw_legionella_temp=60.0, dhw_setpoint=52.0)
        self.service = _DhService()
        self.config = {"dhw_temp_entity": "sensor.tank", **(config or {})}
        self.guard = _dh_leg_mod.LegionellaGuard(
            self.hass, entry_id, lambda: self.params, self.config, action=lambda: self.action,
            disinfect=_dh_dis.DisinfectionSwitch(self.config, self.service, self.service.read_state),
            dhw_blocked=lambda: False, interrupted=lambda since: self.why, read_tank=lambda: self.tank)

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


def _r12_causes():
    out = {}
    rig = _R12Rig("r12_bound").start()
    for h in range(1, 12):
        rig.at(h - 0.0, 50.0 + h * 0.5)
    rig.at(11.99, 56.0)
    out["held to the bound"] = rig.guard.holding
    rig.at(12.01, 56.5)
    out["bound"] = (rig.notice(), rig.guard.attempt is not None)
    rig = _R12Rig("r12_stopped").start()
    rig.at(0.5, 55.0)
    rig.at(2.0, 55.0)
    out["stalled duty"] = (rig.guard.stalled, rig.guard.cycle_duty)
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
    ("stalled duty", (True, "both")),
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
    for minute in (10, 20):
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
R.check("R12: a restart mid-hold resumes the boost, its peak and the held minutes",
        _r12_in == (True, True, 59.8, 10.0), f"{_r12_in}")
R.check("R12: a restart past the bound drops the boost",
        _r12_out[:3] == (False, False, None), f"{_r12_out}")


def _r12_interrupts():
    _dh_dt.freeze(_R12_T0)
    coord = _dh_coord()
    held = _r12_boost.held_for(coord)
    signals = PumpSignals()
    begun = _R12_T0 - timedelta(minutes=5)

    def why(action=None, pump=signals):
        return _dh_leg_mod.cycle_interrupt(coord, begun, action or {}, pump)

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
    real = _r12_fault.held
    _r12_fault.held = lambda entry: True
    try:
        out["fault hold"] = why()
    finally:
        _r12_fault.held = real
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
    return step.step_c


_r12_true = [54.2, 55.7, 56.9, 58.4]
_r12_s = (_r12_steps([round(t) for t in _r12_true]), _r12_steps([int(t) for t in _r12_true]), _r12_steps(_r12_true))
R.check("R12: a sensor that rounds or cuts to whole degrees has a 1 K step, one with decimals none",
        _r12_s == (1.0, 1.0, 0.0), f"{_r12_s}")
_r12_head = []
for _r12_free in (True, False):
    _r12_rig = _R12Rig(f"r12_head_{_r12_free}", config={"dhw_free_disinfection_enabled": _r12_free})
    for _r12_v in (55.0, 56.0, 57.0):
        _r12_rig.tank = _r12_v
        _asyncio.run(_r12_rig.guard.async_sample())
    _r12_head.append(_dh_replace(_r12_rig.params, dhw_cycle_headroom_c=_r12_rig.guard.headroom_c).dhw_cycle_temp)
R.check("R12: free disinfection aims a cycle one step above the target on a whole-degree sensor",
        _r12_head == [61.0, 60.0], f"{_r12_head}")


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


def _r12_due(learned, running=False, hours_since=200.0):
    planner = _sc_planner()
    params = ThermalParameters(dhw_enabled=True, dhw_legionella_enabled=True, dhw_legionella_temp=60.0,
                               dhw_top_climb_c_per_h=learned)
    horizon = SimpleNamespace(
        initial_state=ThermalState(dhw_temperature=45.0, dhw_hours_since_legionella=hours_since,
                                   dhw_cycle_running=running),
        n_steps=96, dt=0.25, outdoor_temps=np.zeros(96), humidity=None)
    return planner._dhw_legionella_due(
        horizon, params=params, hours_mod=np.arange(96) * 0.25, draw_rates=np.zeros(96),
        ready_temps=np.zeros(96), p_dhw_run=3.0, dhw_prices=np.where(np.arange(96) == 90, 0.1, 2.0))[2]


def _r12_reach(learned):
    ramp = np.arange(45.0, 45.0 + 97 * 2.0, 2.0)
    return _dh_tank_top.reach_step_at_top(ramp, 60.0, 0.25, learned, 7, None)


_r12_reaches = (_r12_reach(8.0), _r12_reach(100.0), _r12_reach(2.0), _r12_reach(None))
R.check("R12: a learned climb at or above the full rate keeps the reach step, a slower one moves it later",
        _r12_reaches[0] == _r12_reaches[1] == 7 and _r12_reaches[2] > _r12_reaches[3] > 7, f"{_r12_reaches}")
_r12_d = (_r12_due(None, hours_since=100.0), _r12_due(None, running=True, hours_since=100.0))
R.check("R12: a running cycle is placed at the earliest reachable step, its deadline outside the horizon or not",
        _r12_d[0] is None and _r12_d[1] is not None and _r12_d[1] < 90, f"{_r12_d}")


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
        _dh_leg_mod.watch_tank(rig.hass, FakeEntry(), rig.guard, lambda: lock, SimpleNamespace(async_request_refresh=refresh))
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

sys.exit(R.close("FEATURE CHECKS (DHW SEAM)"))
