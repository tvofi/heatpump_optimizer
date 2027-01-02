"""One simulated house through the whole coordinator of the tree it is run in, its stores carried in and out.

    house_run.py --house NAME --start ISO --hours H [--load STATE] --save STATE --log LOG [--events FILE]
"""
from __future__ import annotations

import argparse
import asyncio
import dataclasses
import json
import logging
import math
import sys
import time
import traceback
from datetime import datetime, timedelta, timezone

import homeassistant.helpers.event as ev

TICKS: list = []


def _track(hass, action, interval, *a, **k):
    row = [action, interval]
    TICKS.append(row)

    def _unsub():
        if row in TICKS:
            TICKS.remove(row)
    return _unsub


ev.async_track_time_interval = _track
TIMERS: list = []


def _later(hass, delay, action):
    """A one-shot timer, due by the simulated clock."""
    from homeassistant.util import dt as _dt
    secs = delay.total_seconds() if hasattr(delay, "total_seconds") else float(delay)
    row = [_dt.now() + timedelta(seconds=secs), action]
    TIMERS.append(row)

    def _cancel():
        if row in TIMERS:
            TIMERS.remove(row)
    return _cancel


ev.async_call_later = _later
import homeassistant.helpers.update_coordinator as _uc  # noqa: E402


def _no_cooldown(self):
    """The trailing refresh comes at the same simulated minute."""
    if not self._shutdown_requested:
        self._timer_task = asyncio.get_running_loop().call_later(0.0, self._on_debounce)


_uc.Debouncer._schedule_timer = _no_cooldown

import numpy as np  # noqa: E402
import harness as H  # noqa: E402
import house_plant as hp  # noqa: E402
from homeassistant.helpers import storage  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

import heatpump_optimizer as integration  # noqa: E402
from heatpump_optimizer import const as C  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402
from heatpump_optimizer import pump_mode as pm  # noqa: E402
from heatpump_optimizer import thermal_model as TM  # noqa: E402

UTC = timezone.utc
_LOAD = storage.Store.async_load


async def _slow_load(self):
    """A read suspends, as the real one does on its executor."""
    for _ in range(4):
        await asyncio.sleep(0)
    return await _LOAD(self)


storage.Store.async_load = _slow_load


class Hass(H.FakeHass):
    """A hass whose tasks run: eager, tracked, as Home Assistant's own do."""

    def __init__(self):
        super().__init__()
        self.loop = asyncio.get_running_loop()
        self.running, self.errors, self.fired, self.started = set(), [], [], 0
        self.bus.async_fire = lambda event_type, data=None, **_k: self.fired.append(str(event_type))

    def async_create_task(self, coro, name=None, eager_start=True):
        self.started += 1
        what = name or getattr(coro, "__qualname__", "?")
        task = asyncio.Task(coro, loop=self.loop, name=str(what), eager_start=True)
        if not task.done():
            self.running.add(task)
        task.add_done_callback(self._ended)
        return task

    def _ended(self, task):
        self.running.discard(task)
        if not task.cancelled() and task.exception() is not None:
            err = task.exception()
            self.errors.append(f"[{dt_util.now():%d %H:%M}] task {task.get_name()}: " + "".join(traceback.format_exception(err)[-3:])[-600:])

    def async_create_background_task(self, coro, name=None, eager_start=True):
        return self.async_create_task(coro, name, eager_start)

    def async_run_hass_job(self, job, *args, background=False):
        res = job.target(*args)
        return self.async_create_task(res) if asyncio.iscoroutine(res) else None

    async def drain(self, limit=20.0):
        """Until nothing runs any more; what still waits after ``limit`` real seconds is named."""
        end = time.time() + limit
        for _ in range(6):
            await asyncio.sleep(0)
        while self.running:
            if time.time() > end:
                self.errors.append(f"[{dt_util.now():%d %H:%M}] still waiting: " + ", ".join(sorted(t.get_name() for t in self.running)))
                return
            await asyncio.wait(list(self.running), timeout=0.2)
            await asyncio.sleep(0)

    def changed(self, entity, old, new):
        import types
        event = types.SimpleNamespace(data={"entity_id": entity, "old_state": old, "new_state": new}, time_fired=dt_util.now(), context=types.SimpleNamespace(id="x", parent_id=None, user_id=None), event_type="state_changed")
        for ids, action in list(getattr(self, "state_listeners", None) or []):
            if entity in ids:
                res = action(event)
                if asyncio.iscoroutine(res):
                    self.async_create_task(res)
DOMAIN = "heatpump_optimizer"

BASE = {
    "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
    "heat_pump_power_entity": "sensor.hp_power", "heat_pump_energy_entity": "sensor.hp_energy",
    "heat_pump_switch_entity": "switch.hp", "optimization_interval": 30,
    "dhw_enabled": True, "dhw_temp_entity": "sensor.dhw", "dhw_tank_volume": 200.0,
    "target_temperature": 21.0, "min_temperature": 19.0, "max_temperature": 23.5,
    "comfort_temp_day": 21.0, "comfort_temp_night": 20.0, "window_area": 18.0,
}
TANK = {"buffer_tank_volume": 500.0, "buffer_tank_temp_entity": "sensor.buffer"}
VALVE = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "valve_outlet_temp_entity": "sensor.valve_out"}
TWO = {"two_zone_mode": "on", "lower_floor_temp_entity": "sensor.lower"}
HEAT = {"heat_pump_heat_energy_entity": "sensor.hp_heat"}
RETURN = {"floor_return_temp_entity": "sensor.floor_return"}
CONTROL = {
    "pump_duty_mode": "control", "heat_pump_mode_entity": "select.mode", "dhw_setpoint_entity": "number.dhw_set",
    "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow",
    "compressor_freq_entity": "number.freq", "freq_control_mode": "control", "compressor_freq_min_hz": 20.0, "compressor_freq_max_hz": 90.0,
    "heat_pump_supply_temp_entity": "sensor.supply",
}


def _groups(k):
    import zone_rows
    rows = zone_rows.groups(k)
    for i, row in enumerate(rows):
        row["rooms"] = [f"sensor.room{i}"]
    return rows


HOUSES = {
    "plain": {**BASE, "upper_floor_emitter": "radiators", "lower_floor_emitter": "radiators"},
    "slabdown": {**BASE, **TANK, **VALVE, **TWO, **HEAT, **RETURN, "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"},
    "slabup": {**BASE, **TANK, **VALVE, **TWO, **HEAT, **RETURN, "upper_floor_emitter": "floor", "lower_floor_emitter": "radiators"},
    "radiators": {**BASE, **TANK, **VALVE, **TWO, "upper_floor_emitter": "radiators", "lower_floor_emitter": "radiators"},
    "onezone": {**BASE, **TANK, **VALVE, **RETURN, **HEAT, "lower_floor_emitter": "floor", "upper_floor_emitter": "floor"},
    "nodhw": {**BASE, **TANK, **VALVE, **TWO, "dhw_enabled": False, "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"},
    "combi": {**BASE, **TANK, **VALVE, **TWO, **HEAT, "combi_store": "layered", "dhw_combi_tank_enabled": True,
              "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"},
    "groups": {**BASE, **TANK, **HEAT, "room_temperature_entities": ["sensor.room0", "sensor.room1", "sensor.room2"], "zone_groups": None,
               "mixing_valve_mode": "manual", "topology_layout": "single_tank_valve", "two_zone_mode": "on", "valve_outlet_temp_entity": "sensor.valve_out"},
    "wood": {**BASE, **TANK, **VALVE, **TWO, **RETURN, "topology_layout": "two_tank_4way", "wood_furnace_enabled": True,
             "wood_tank_volume": 750.0, "wood_tank_top_entity": "sensor.wood_top", "wood_tank_bottom_entity": "sensor.wood_low",
             "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"},
    "control": {**BASE, **TANK, **VALVE, **TWO, **RETURN, **CONTROL, "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"},
    "controlplain": {**BASE, **CONTROL, "upper_floor_emitter": "radiators", "lower_floor_emitter": "radiators"},
}


class Log(logging.Handler):
    def __init__(self):
        super().__init__(logging.WARNING)
        self.rows, self.counts = [], {}

    def emit(self, record):
        text = f"{record.levelname} {record.name.rsplit('.', 1)[-1]}: {record.getMessage()}"
        if record.exc_info and record.exc_info[0] is not None:
            text += " | " + " <- ".join(traceback.format_exception(*record.exc_info)[-3:]).replace("\n", " ; ")[-700:]
        key = (record.name, record.msg if isinstance(record.msg, str) else str(record.msg))
        self.counts[key] = self.counts.get(key, 0) + 1
        if self.counts[key] <= 3:
            self.rows.append(f"[{dt_util.now():%d %H:%M}] {text}")


def outdoor(t: datetime) -> float:
    h = (t - datetime(2026, 12, 1, tzinfo=UTC)).total_seconds() / 3600.0
    return round(-3.0 + 4.0 * math.sin(2 * math.pi * (h - 9.0) / 24.0) + 5.0 * math.sin(2 * math.pi * h / 131.0), 2)


def sun(t: datetime) -> float:
    hour = t.hour + t.minute / 60.0
    return max(0.0, 180.0 * math.sin(math.pi * (hour - 8.5) / 7.0)) if 8.5 < hour < 15.5 else 0.0


def price(t: datetime) -> float:
    base = [0.5, 0.45, 0.42, 0.40, 0.42, 0.55, 0.9, 1.5, 1.7, 1.3, 1.0, 0.95, 0.9, 0.85, 0.9, 1.1, 1.5, 1.9, 2.0, 1.6, 1.2, 0.9, 0.7, 0.6]
    return round(base[t.hour] * (1.0 + 0.25 * math.sin(t.toordinal() * 1.7)), 4)


async def fake_prices(self):
    now = dt_util.now()
    day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    hours = 48 if now.hour >= 13 else 24
    self._prices = [{"total": price(day + timedelta(hours=h)), "starts_at": (day + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(hours)]
    return None


async def fake_weather(self):
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    self._weather_forecast = [
        {"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": outdoor(now + timedelta(hours=h)), "wind_speed": 3.0,
         "precipitation": 0.0, "humidity": 85.0, "cloud_coverage": 60.0} for h in range(60)]


async def fake_none(self):
    return None


PLANT_KEYS = ("S", "T", "slab", "dhw", "ua_out", "c_air", "ua", "k_slab", "c_slab", "k_z", "mcp", "c", "c_hot_part", "area", "top_max", "coil", "share", "missed")


class Rig:
    def __init__(self, name, state):
        self.name = name
        cfg = dict(HOUSES[name])
        if cfg.get("zone_groups", 0) is None:
            cfg["zone_groups"] = _groups(3)
        self.cfg = cfg
        self.params = TM.ThermalParameters.from_config(cfg)
        self.plant = hp.House(cfg, self.params, 3, 42.0)
        self.energy, self.heat, self.kw, self.valve_c = 0.0, 0.0, 0.0, 30.0
        self.hass = Hass()
        self.room2 = 12.0
        self.last_dhw_kw = 1.5
        if state:
            for key, value in state["plant"].items():
                setattr(self.plant, key, value)
            self.energy, self.heat, self.room2 = state["energy"], state["heat"], state["room2"]
            storage._DISK.update(state["disk"])
            storage._VERSIONS.update(state["versions"])
        entities = (state or {}).get("entities") or {
            "switch.hp": ["on", {}], "number.valve": ["21", {"min": 15, "max": 30, "step": 0.5}],
            "select.mode": ["Heating + DHW", {"options": ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]}],
            "number.dhw_set": ["50", {"min": 40, "max": 63, "step": 1}], "number.water_set": ["40", {"min": 25, "max": 60, "step": 1}],
            "number.freq": ["50", {"min": 20, "max": 90, "step": 1}],
        }
        self.entities = entities

    def states(self, now):
        s, out = self.plant, outdoor(now)
        flow = self.valve_c
        two = s.n == 2
        slab_up = self.cfg.get("upper_floor_emitter") == "floor" and two
        ret = s.T[-1] + 0.6 * (flow - s.T[-1]) if slab_up else s.slab + 0.5
        buf = float(s.S[0][1] if s.combi else np.mean(s.S[0]))
        vals = {
            "sensor.indoor": (s.T[0], "°C"), "sensor.lower": (s.T[-1], "°C"), "sensor.outdoor": (out, "°C"),
            "sensor.hp_power": (self.kw, "kW"), "sensor.hp_energy": (self.energy, "kWh"), "sensor.hp_heat": (self.heat, "kWh"),
            "sensor.dhw": (s.S[0][0] if s.combi else s.dhw, "°C"), "sensor.buffer": (buf, "°C"),
            "sensor.valve_out": (flow, "°C"), "sensor.floor_return": (ret, "°C"), "sensor.supply": (max(buf + 3.0, flow), "°C"),
            "sensor.room0": (s.T[-1], "°C"), "sensor.room1": (s.T[0], "°C"), "sensor.room2": (self.room2, "°C"),
            "sensor.wood_top": (s.S[-1][0], "°C"), "sensor.wood_low": (s.S[-1][1], "°C"),
        }
        for key, (value, unit) in vals.items():
            attrs = {"unit_of_measurement": unit}
            if unit == "kWh":
                attrs.update(device_class="energy", state_class="total_increasing")
            self.put(key, H.FakeState(f"{value:.3f}" if unit != "°C" else f"{value:.2f}", last_updated=now, attributes=attrs))
        self.put("weather.home", H.FakeState("cloudy", last_updated=now, attributes={"temperature": out, "humidity": 85.0}))
        for key, (value, attrs) in self.entities.items():
            self.put(key, H.FakeState(value, last_updated=now, attributes=attrs))

    def put(self, key, state):
        old = self.hass.states.get(key)
        moved = old is None or old.state != state.state
        if not moved:
            state.last_changed = old.last_changed
        self.hass.states.set(key, state)
        if moved:
            self.hass.changed(key, old, state)

    def settle(self, sink=None):
        for domain, service, data in list(self.hass.services.calls):
            data = data or {}
            ids = data.get("entity_id")
            for ent in ids if isinstance(ids, (list, tuple)) else [ids]:
                if ent not in self.entities:
                    continue
                if service == "select_option":
                    new = str(data["option"])
                elif service in ("set_value", "set_temperature"):
                    v = data.get("value", data.get("temperature"))
                    new = str(int(v) if float(v).is_integer() else v)
                elif service in ("turn_on", "turn_off"):
                    new = "on" if service == "turn_on" else "off"
                else:
                    continue
                if sink is not None and new != self.entities[ent][0]:
                    sink.append([f"{dt_util.now():%d %H:%M}", ent, self.entities[ent][0], new])
                self.entities[ent][0] = new
                self.put(ent, H.FakeState(new, last_updated=dt_util.now(), attributes=self.entities[ent][1]))
        self.hass.services.calls.clear()
        self.hass.services.call_flags.clear()

    def minute(self, coord, now):
        s = self.plant
        action = getattr(coord, "_current_action", None) or {}
        space, dhw = float(action.get("power") or 0.0), float(action.get("dhw_power") or 0.0)
        if self.cfg.get("pump_duty_mode") == "control":
            mode = pm.capability(self.entities["select.mode"][0]).key
            hz = float(self.entities["number.freq"][0])
            level = max(0.5, 3.0 * (hz - 20.0) / 70.0 + 0.6)
            target = float(self.entities["number.dhw_set"][0])
            water = float(self.entities["number.water_set"][0])
            buf = float(np.mean(s.S[0])) if s.store else float(np.mean(s.T)) + 14.0
            want_dhw = s.has_dhw and (s.dhw < target - 3.0 or (self.last_dhw_kw > 0.0 and s.dhw < target))
            want_space = buf + 3.0 < water
            if mode == pm.MODE_DHW:
                space, dhw = 0.0, level if want_dhw else 0.0
            elif mode == pm.MODE_HEAT:
                space, dhw = level if want_space else 0.0, 0.0
            else:
                space, dhw = (0.0, level) if want_dhw else ((level, 0.0) if want_space else (0.0, 0.0))
            self.last_dhw_kw = dhw
        if self.entities["switch.hp"][0] == "off":
            space = dhw = 0.0
        if s.store and max(x[0] for x in s.S) >= s.top_max - 1.0:
            space = 0.0
        hot = s.S[0][0] if s.combi else s.dhw
        if s.has_dhw and hot >= 62.0:
            dhw = 0.0
        out, so = outdoor(now), sun(now)
        hour = now.hour + now.minute / 60.0
        set_t = float(self.entities["number.valve"][0]) if self.cfg.get("mixing_valve_mode") == "smart_write" else 21.0
        before = s.S[0][1]
        heat = space * s.cop(out, s.S[0][1] if s.store else 35.0) + dhw * s.cop(out, hot)
        s.minute(space, dhw, 0.0, out, so, hour, set_t)
        warm = max(s.T)
        top = s.S[0][1] if s.combi else max(x[0] for x in s.S)
        self.valve_c = min(top, warm + 12.0 * (set_t - warm) + 2.0) if s.store else warm + 8.0
        self.room2 += (0.05 * (float(np.mean(s.T)) - self.room2) - 0.03 * (self.room2 - out)) / 60.0
        self.kw = space + dhw
        self.energy += (space + dhw) / 60.0
        self.heat += heat / 60.0
        del before


class Solver:
    """Every ``every``-th solve is the tree's own; between them a thermostat's plan in the last result's shape."""

    def __init__(self, rig, every):
        self.rig, self.every, self.n, self.last, self.real, self.cpu = rig, every, 0, None, 0, 0.0

    def __call__(self, fn, a, cancelled=None):
        if getattr(fn, "__name__", "") != "optimize_in_process" or self.every <= 1:
            return self.run(fn, a)
        self.n += 1
        if self.last is None or self.n % self.every == 1:
            self.last = self.run(fn, a)
            return self.last
        return self.clone()

    def run(self, fn, a):
        t = time.process_time()
        try:
            self.real += 1
            return fn(*a)
        finally:
            self.cpu += time.process_time() - t

    def clone(self):
        r, s, now = self.last, self.rig.plant, dt_util.now()
        n = len(r.power_schedule)
        first = now.replace(minute=now.minute - now.minute % 15, second=0, microsecond=0)
        cold = min(s.T) < 20.8
        space = [(2.4 if cold else 0.0) if i < 3 else (1.8 if (i // 4) % 3 else 0.0) for i in range(n)]
        hot = s.S[0][0] if s.combi else s.dhw
        dhw = [2.0 if s.has_dhw and hot < 46.0 and i < 2 else 0.0 for i in range(n)]
        space = [0.0 if d else p for p, d in zip(space, dhw)]
        fields = {"timestamps": [first + timedelta(minutes=15 * i) for i in range(len(r.timestamps))], "power_schedule": space,
                  "heat_pump_on_schedule": [bool(p or d) for p, d in zip(space, dhw)]}
        if getattr(r, "dhw_power_schedule", None):
            fields["dhw_power_schedule"] = dhw
        return dataclasses.replace(r, **fields)


def learned_diff(rig, coord):
    p, base = coord._thermal_params, rig.params
    out = {}
    for f in dataclasses.fields(p):
        try:
            a, b = getattr(p, f.name), getattr(base, f.name, None)
            if repr(a) != repr(b):
                out[f.name] = repr(a)[:240]
        except Exception as err:  # noqa: BLE001
            out[f.name] = f"!{err!r}"
    return out


def plan_sum(coord):
    r = getattr(coord, "_optimization_result", None)
    if r is None:
        return None
    p, d = list(r.power_schedule or []), list(getattr(r, "dhw_power_schedule", None) or [])
    rooms = list(r.room_temp_trajectory or [])
    return {"start": r.timestamps[0].isoformat()[:16], "n": len(p), "kwh24": round(sum(p[:96]) / 4.0, 2), "dhw24": round(sum(d[:96]) / 4.0, 2),
            "room24": round(float(rooms[min(95, len(rooms) - 1)]), 2) if rooms else None, "cost": round(float(r.predicted_cost), 2), "status": r.status}


async def main_async(args):
    state = json.load(open(args.load)) if args.load else None
    handler = Log()
    logging.getLogger().addHandler(handler)
    logging.getLogger().setLevel(logging.WARNING)
    for name in ("_fetch_tibber_prices", "_fetch_weather_forecast", "_fetch_solar_forecast"):
        setattr(cm.HeatPumpOptimizerCoordinator, name, {"_fetch_tibber_prices": fake_prices, "_fetch_weather_forecast": fake_weather, "_fetch_solar_forecast": fake_none}[name])
    start = datetime.fromisoformat(args.start).replace(tzinfo=UTC)
    dt_util.freeze(start)
    rig = Rig(args.house, state)
    solver = cm._run_in_process = Solver(rig, args.cheap)
    entry = H.FakeEntry(data=dict(rig.cfg), entry_id="house_" + args.house)
    rig.states(start)
    rows, writes = [], []
    events = json.load(open(args.events)) if args.events else []
    t0 = time.time()
    await H.ha_setup_entry(integration, rig.hass, entry)
    await rig.hass.drain()
    coord = entry.runtime_data
    rig.settle(writes)
    loaded = dict(samples=len(coord._accuracy.samples), leads=dict(coord._accuracy.lead_counts), energy={k: round(v, 3) for k, v in coord._energy_totals.items() if v}, mode=coord._mode,
                  duty_log=len(json.loads(storage._DISK.get(f"{DOMAIN}_house_{args.house}_pump_duty", "{}")).get("log", [])), tasks=rig.hass.started)
    first = learned_diff(rig, coord)
    print(f"-- {args.house} set up at {start:%Y-%m-%d %H:%M}, ok={coord.last_update_success} err={coord.last_exception!r}")
    print("   loaded", json.dumps(loaded, default=str)[:600])
    now = start
    for cycle in range(int(args.hours * 2)):
        now = start + timedelta(minutes=30 * cycle + 1)
        dt_util.freeze(now)
        rig.states(now)
        for at, service, data in events:
            if at == cycle:
                try:
                    await rig.hass.services.async_call(DOMAIN, service, data, blocking=True)
                    print(f"   event {service} {data} at {now:%d %H:%M}")
                except Exception as err:  # noqa: BLE001
                    print(f"   event {service} {data} failed: {err!r}")
        await coord._async_refresh()
        await rig.hass.drain()
        rig.settle(writes)
        if not coord.last_update_success:
            print(f"   cycle {now:%d %H:%M} FAILED {coord.last_exception!r}")
            tb = getattr(coord.last_exception, "__traceback__", None)
            if tb:
                print("".join(traceback.format_tb(tb)[-4:]))
        for m in range(30):
            at = now + timedelta(minutes=m)
            dt_util.freeze(at)
            if m:
                rig.states(at)
                for row in [r for r in list(TIMERS) if r[0] <= at]:
                    if row in TIMERS:
                        TIMERS.remove(row)
                        res = row[1](at)
                        if asyncio.iscoroutine(res):
                            await res
                for action, interval in list(TICKS):
                    if interval <= timedelta(minutes=1) or (at.minute % max(1, int(interval.total_seconds() // 60)) == 0):
                        res = action(at)
                        if asyncio.iscoroutine(res):
                            await res
                await rig.hass.drain()
                rig.settle(writes)
                await rig.hass.drain()
            rig.minute(coord, at)
        s = rig.plant
        rows.append({
            "t": now.isoformat()[:16], "T": [round(x, 2) for x in s.T], "slab": round(s.slab, 2), "dhw": round(s.S[0][0] if s.combi else s.dhw, 2),
            "S": [[round(v, 1) for v in x] for x in s.S], "out": outdoor(now), "plan": plan_sum(coord), "kwh": round(rig.energy, 2),
            "slab_c": round(float(getattr(getattr(coord, "_current_state", None), "slab_temperature", float("nan")) or float("nan")), 2),
        })
    dt_util.freeze(now + timedelta(minutes=30))
    last = learned_diff(rig, coord)
    if args.stop == "unload":
        await H.ha_unload_entry(integration, rig.hass, entry)
    else:
        await H.ha_stop_event(rig.hass)
    await rig.hass.drain()
    rig.settle(writes)
    out = {
        "plant": {k: getattr(rig.plant, k) for k in PLANT_KEYS if hasattr(rig.plant, k)}, "energy": rig.energy, "heat": rig.heat, "room2": rig.room2,
        "disk": dict(storage._DISK), "versions": dict(storage._VERSIONS), "entities": rig.entities, "end": (now + timedelta(minutes=30)).isoformat()[:16],
    }
    json.dump(out, open(args.save, "w"), default=float)
    json.dump({"first": first, "last": last, "rows": rows, "writes": writes, "log": handler.rows + rig.hass.errors, "loaded": loaded, "fired": len(rig.hass.fired), "counts": [[*k, v] for k, v in handler.counts.items()],
               "issues": [[i[1], str(i[2].get("translation_placeholders"))[:200]] for i in getattr(rig.hass, "issues", [])]}, open(args.log, "w"), default=str)
    print(f"   done {len(rows)} cycles in {time.time() - t0:.0f} s, cpu {time.process_time():.0f} s of which {solver.real} solves {solver.cpu:.0f} s, kWh {rig.energy:.1f}, T {rows[-1]['T'] if rows else ''}, warnings {len(handler.counts)}, task errors {len(rig.hass.errors)}, tasks {rig.hass.started}, issues {[i[1] for i in getattr(rig.hass, 'issues', [])]}")


def main():
    ap = argparse.ArgumentParser()
    for name in ("house", "start", "save", "log"):
        ap.add_argument("--" + name, required=True)
    ap.add_argument("--hours", type=float, default=24.0)
    ap.add_argument("--cheap", type=int, default=1)
    ap.add_argument("--load")
    ap.add_argument("--events")
    ap.add_argument("--stop", default="stop")
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    sys.exit(main())
