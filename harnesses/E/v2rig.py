"""V2 (independent) rig for D16-k2-10 / D16-k2-11: the real coordinator over FakeHass, devices
implemented as REGISTERED service handlers (the stub's own dispatch, not a wrapper around
async_call), a 1 s sampled timeline, and a pump model with a 5 K hot-water start hysteresis.

Oracle: the plan arrays this file builds, indexed by k = floor((t - T0) / 15 min). Nothing from
pump_arbiter's step selection is read; pump_arbiter is imported only to capture its interval
timers (the arbitration tick and the supply/step tick) and fire them every 60 s as HA does.
"""
from __future__ import annotations

import os
import sys
import asyncio
import tempfile
from datetime import UTC, datetime, timedelta

sys.path[:0] = ["tests", "custom_components"]
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="v2E_"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import pump_arbiter as pa  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402

T0 = datetime(2026, 2, 3, 6, 0, tzinfo=UTC)
STEP = timedelta(minutes=15)
F, P = 0.6, 3.0
TANK = 40.0
DHW_CONF = 50.0
HYST = 5.0
ROW = {"idle": (0.0, 0.0), "partial": ((F + P) / 2, 0.0), "dhw": (0.0, 2.5 * F)}
MODBUS = ["Off", "Cool + DHW", "Heat + DHW"]
TUYA = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]


def make_plan(states, sp0=19.0):
    n = len(states)
    sp = [sp0 + 0.5 * i for i in range(n)]
    return OptimizationResult(
        power_schedule=[ROW[s][0] for s in states], dhw_power_schedule=[ROW[s][1] for s in states],
        room_temp_trajectory=list(sp), slab_temp_trajectory=list(sp),
        timestamps=[T0 + STEP * i for i in range(n)], prices=[1.0] * n,
        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
        optimal_setpoints=list(sp), status="ok", duty_floor_kw=F)


def oracle_k(t):
    return int((t - T0) // STEP)


class Rig:
    def __init__(self, options, mode, switch="off", room=20.0, dhw_set=DHW_CONF):
        self.hass = hass = FakeHass({
            "sensor.indoor": FakeState("20.0", unit="°C"), "sensor.outdoor": FakeState("2.0", unit="°C"),
            "sensor.dhw": FakeState(str(TANK), unit="°C"), "sensor.prices": FakeState("1.0"),
            "switch.hp": FakeState(switch, last_updated=T0 - timedelta(hours=3)),
            "select.pump_mode": FakeState(mode, attributes={"options": list(options)}),
            "number.dhw_set": FakeState(str(dhw_set), attributes={"min": 20, "max": 65, "step": 1, "unit_of_measurement": "°C"}),
            "number.room_set": FakeState(str(room), attributes={"min": 5, "max": 30, "step": 0.5, "unit_of_measurement": "°C"}),
        })
        self.hist = {e: [(T0 - timedelta(days=1), hass.states.get(e).state)]
                     for e in ("switch.hp", "select.pump_mode", "number.dhw_set", "number.room_set")}
        self.queue = []
        hass.async_create_task = lambda coro, name=None, eager_start=True: self.queue.append(coro)
        self._register()
        data = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
                "frost_hold": False, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
                "heat_pump_switch_entity": "switch.hp", "heat_pump_mode_entity": "select.pump_mode",
                "dhw_setpoint_entity": "number.dhw_set", "space_setpoint_entity": "number.room_set",
                "pump_duty_mode": "control", "heat_pump_max_power": P,
                "dhw_enabled": True, "dhw_temp_entity": "sensor.dhw", "dhw_tank_volume": 180.0, "dhw_setpoint": DHW_CONF}
        self.c = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=data, entry_id=f"v2E_{id(self)}"))
        self.c.entry.runtime_data = self.c
        self.c._mode = "auto"
        self.c._plan_is_stale = lambda *a, **k: False
        self.timers = []
        self._orig_tti = pa.async_track_time_interval
        pa.async_track_time_interval = lambda _h, fn, iv: (self.timers.append((dt_util.now(), fn)), (lambda: None))[1]

    def close(self):
        pa.async_track_time_interval = self._orig_tti

    def _set(self, eid, value):
        old = self.hass.states.get(eid)
        if old.state == value:
            return
        self.hass.states.set(eid, FakeState(value, last_updated=dt_util.now(), attributes=old.attributes))
        self.hist[eid].append((dt_util.now(), value))
        for ids, action in list(getattr(self.hass, "state_listeners", [])):
            if eid in ids:
                ev = type("Ev", (), {})()
                ev.data = {"entity_id": eid, "old_state": old, "new_state": self.hass.states.get(eid)}
                r = action(ev)
                if asyncio.iscoroutine(r):
                    self.queue.append(r)

    def _register(self):
        h = self.hass

        async def on(call):
            self._set(call.data["entity_id"], "on")

        async def off(call):
            self._set(call.data["entity_id"], "off")

        async def opt(call):
            self._set(call.data["entity_id"], call.data["option"])

        async def num(call):
            self._set(call.data["entity_id"], str(float(call.data["value"])))
        h.services.async_register("switch", "turn_on", on)
        h.services.async_register("switch", "turn_off", off)
        h.services.async_register("select", "select_option", opt)
        h.services.async_register("number", "set_value", num)

    async def _drain(self):
        while self.queue:
            await self.queue.pop(0)

    async def cycle(self, at, plan=None):
        dt_util.freeze(at)
        if plan is not None:
            self.c._optimization_result = plan
            self.c._last_optimization = at
        self.c._cut_action()
        await self.c._apply_action()
        await self._drain()

    async def ticks(self, start, end):
        evs = []
        for reg, fn in self.timers:
            n = 1
            while reg + timedelta(seconds=60 * n) <= end:
                t = reg + timedelta(seconds=60 * n)
                if t > start:
                    evs.append((t, len(evs), fn))
                n += 1
        for t, _i, fn in sorted(evs, key=lambda e: (e[0], e[1])):
            dt_util.freeze(t)
            await fn(t)
            await self._drain()

    def at(self, eid, t):
        v = None
        for when, val in self.hist[eid]:
            if when <= t:
                v = val
        return v

    def sample(self, start, end, plan, pred):
        """Seconds (1 s samples) in [start, end) where pred(k, readings, plan) holds."""
        n, t = 0, start
        while t < end:
            r = {e: self.at(e, t) for e in self.hist}
            if pred(oracle_k(t), r, plan):
                n += 1
            t += timedelta(seconds=1)
        return n


def tank_demand(k, r, plan):
    """The pump is on, its select serves hot water, the tank set-point less the 5 K start
    hysteresis is above the 40 C tank, in a step the plan books 0 kW of hot water."""
    return (r["switch.hp"] == "on" and "DHW" in (r["select.pump_mode"] or "")
            and float(r["number.dhw_set"]) - HYST > TANK and plan.dhw_power_schedule[k] == 0.0)


def stale_indoor(k, r, plan):
    return r["switch.hp"] == "on" and abs(float(r["number.room_set"]) - plan.optimal_setpoints[k]) > 0.25


def run(coro):
    try:
        return asyncio.run(coro)
    finally:
        dt_util.freeze(None)
