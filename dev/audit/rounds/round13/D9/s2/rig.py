"""Shared rig of seat D9-s2 (round 13): one config entry on a real asyncio loop, through the
real ``async_setup_entry``, driven for any number of cycles. Not a harness by itself.

* The recording is folded onto its last 24 h, so a day repeats for as long as the run is.
* ``_await_optimize`` and the what-if solves (the submissions to the worker process) are replaced: the first
  ``real_days`` days solve in full, later cycles unpickle the same slot's result with its instants
  shifted. The solver's memory belongs to the worker process in production, so the parent's
  retention does not depend on it (rss.py measures the worker).
* The doubles' own logs (service calls, saved documents) are cleared after every cycle.
"""
from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
for _p in ("custom_components", "tests", "tests/hastub"):
    sys.path.insert(0, os.path.abspath(_p))

import asyncio
import dataclasses
import gc
import json
import logging
import math
import pickle
import time
import types
import weakref
from collections import deque
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np  # noqa: F401  (after the pin)
import replay
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry
from homeassistant.helpers import storage as hastore
from homeassistant.util import dt as dt_util
import heatpump_optimizer as integration
from heatpump_optimizer import const, coordinator as cm, open_meteo

logging.disable(logging.CRITICAL)
REAL_AWAIT_OPTIMIZE = cm._await_optimize
REAL_OFF_LOOP = cm._await_off_loop
BASELINE = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
FIXTURES = {"synthetic": "tests/replay/synthetic-dhw-only.json",
            "owner": "tests/replay/install-away.json",
            "features": "tests/replay/synthetic-dhw-only.json"}
DAY = timedelta(days=1)

# Every optional feature the redispatched modules serve, on top of the synthetic house.
FEATURES = {
    "dhw_tank_volume": 200.0, "dhw_windows": "06:00-08:30, 17:00-22:00",
    "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
    "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07,
    "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0,
    "pv_enabled": True, "pv_peak_kw": 8.0, "pv_export_price": 0.3,
    "pv_production_entity": "sensor.pv", "away_enabled": True,
    "external_heat_detection_enabled": True, "comfort_learning_enabled": True,
    "system_identification_enabled": True, "compressor_cycling_cost": 0.5,
    "grid_fee_mode": "rules", "grid_fee_rules": "Mon-Fri 06:00-22:00 = 0.25", "contract_fixed_price": 1.2,
    "house_power_entity": "sensor.house_power", "fuse_guard_enabled": True, "peak_guard_enabled": True, "main_fuse_amperes": 16.0,
    "main_fuse_phases": 3, "ecl110_displace_set_topic": "ecl/set", "ecl110_command_topic": "ecl/cmd",
    "vvc_pump_entity": "switch.vvc", "space_circulation_pump_entity": "switch.space_pump",
    "solar_forecast_source": "open_meteo", "price_prior_enabled": True,
    "lower_floor_temp_entity": "sensor.lower", "floor_return_temp_entity": "sensor.floor_return",
    "buffer_tank_temp_entity": "sensor.buffer", "buffer_tank_volume": 500.0,
    "room_temperature_entities": ["sensor.room_a", "sensor.room_b", "sensor.room_c"],
    "wood_tank_top_entity": "sensor.wood_top", "wood_tank_bottom_entity": "sensor.wood_bottom",
    "wood_tank_volume": 500.0, "heat_pump_supply_temp_entity": "sensor.supply",
    "heat_pump_return_temp_entity": "sensor.return", "solar_aperture_learning_enabled": True,
}


def synth_states(t: datetime, n: int) -> dict:
    """The extra sensors of FEATURES: a daily wave plus a per-cycle wobble, so no value repeats exactly."""
    h = t.hour + t.minute / 60.0
    w = math.sin(2 * math.pi * h / 24.0)
    j = 0.05 * math.sin(n * 1.7)
    c = {"unit_of_measurement": "°C", "device_class": "temperature", "state_class": "measurement"}
    kw = {"unit_of_measurement": "kW", "device_class": "power", "state_class": "measurement"}
    wood = 45 + 25 * max(0.0, math.sin(2 * math.pi * (h - 17) / 24.0)) * (t.toordinal() % 3 == 0)
    return {
        "sensor.pv": (max(0.0, 5 * math.sin(math.pi * (h - 8) / 8)) if 8 < h < 16 else 0.0, kw),
        "sensor.house_power": (3.0 + 2.5 * (17 < h < 20) + w + j, kw),
        "sensor.lower": (21.0 + 0.4 * w + j, c), "sensor.floor_return": (27.0 + w + j, c),
        "sensor.buffer": (38.0 + 4 * w + j, c), "sensor.supply": (36.0 + 4 * w + j, c),
        "sensor.return": (31.0 + 3 * w + j, c), "sensor.room_a": (21.2 + 0.5 * w + j, c),
        "sensor.room_b": (20.6 + 0.3 * w - j, c), "sensor.room_c": (19.8 + 0.6 * w + j, c),
        "sensor.wood_top": (wood + j, c), "sensor.wood_bottom": (wood - 8 + j, c),
        "switch.vvc": ("on" if 6 <= h < 9 or 17 <= h < 22 else "off", {}),
        "switch.space_pump": ("on", {}),
    }


async def _open_meteo_json(self, session, url, params):
    """A three-day Open-Meteo body, unique per call as the service's is."""
    now = dt_util.utcnow()
    d0 = now.replace(hour=0, minute=0, second=0, microsecond=0)
    def ghi(t): return round(max(0.0, 400 * math.sin(math.pi * (t.hour + t.minute / 60 - 7) / 10)), 1)
    past = url == open_meteo.OPEN_METEO_SATELLITE_URL
    hours = [d0 + timedelta(minutes=10 * i) for i in range(int((now - d0) / timedelta(minutes=10)))] if past \
        else [d0 + timedelta(hours=i) for i in range(72)]
    fine = [d0 + timedelta(minutes=15 * i) for i in range(288)]
    f = lambda t: t.strftime("%Y-%m-%dT%H:%M")
    v = open_meteo._VARIABLE
    return {"hourly": {"time": [f(t) for t in hours], v: [ghi(t) for t in hours],
                       open_meteo._VARIABLE_HUMIDITY: [80.0] * len(hours),
                       open_meteo._VARIABLE_SNOWFALL: [0.0] * len(hours)},
            "minutely_15": {"time": [f(t) for t in fine], v: [ghi(t) for t in fine]}}


def shift(o, d: timedelta):
    """``o`` with every datetime in it moved by ``d`` (fresh unpickled object, changed in place)."""
    if isinstance(o, datetime):
        return o + d
    if isinstance(o, date):
        return o + timedelta(days=d.days)
    if isinstance(o, dict):
        return type(o)((shift(k, d), shift(v, d)) for k, v in o.items()) if type(o) is dict else o
    if isinstance(o, list):
        return [shift(v, d) for v in o]
    if type(o) is tuple:
        return tuple(shift(v, d) for v in o)
    if dataclasses.is_dataclass(o) and not isinstance(o, type):
        for f in dataclasses.fields(o):
            object.__setattr__(o, f.name, shift(getattr(o, f.name), d))
    return o


class LoopHass(FakeHass):
    """``FakeHass`` whose tasks run on the real loop, as Home Assistant's do."""

    def __init__(self):
        super().__init__()
        self.live: set = set()

    def async_create_task(self, coro, name=None, eager_start=True):
        task = asyncio.get_running_loop().create_task(coro)
        self.live.add(task)
        task.add_done_callback(self.live.discard)
        return task

    async def settle(self):
        for _ in range(50):
            if not self.live:
                return
            await asyncio.wait(set(self.live), timeout=0.02)


class Rig:
    def __init__(self, arm: str, step_minutes: int | None = None, real_days: int = 1, overrides: dict | None = None,
                 cache: str | None = None, worker: bool = False,
                 stress: bool = False):
        fx = json.loads(Path(FIXTURES[arm]).read_text())
        self.arm, self.fx = arm, fx
        self.rec = replay.Recording(fx["states"])
        data, options = dict(fx["entry"]["data"]), dict(fx["entry"]["options"])
        if arm == "features":
            data.update(FEATURES)
        options.update(overrides or {})  # an options save, the way an owner changes a setting
        self.config = {**data, **options}
        self.step = timedelta(minutes=step_minutes or int(self.config.get("optimization_interval", 30)))
        self.end = dt_util.as_utc(replay._ts(fx["window"]["end"]))
        self.t = self.end - DAY
        self.start = self.t
        self.real_days = real_days
        self.n = 0
        self.errors: list[str] = []
        self.stress = stress
        self.events = 0
        self.solves = 0
        self.cache_path = cache
        self.solved: dict = {}
        if cache and os.path.exists(cache):
            self.solved = pickle.loads(Path(cache).read_bytes())
        self.hass = LoopHass()
        self.entry = FakeEntry(data=data, options=options)
        self.fired = 0
        rig = self

        def fire(event, payload=None, **kw):
            rig.fired += 1
        self.hass.bus.async_fire = fire
        self.entry.async_create_background_task = lambda hass, coro, name=None, eager_start=True: self.hass.async_create_task(coro)
        self.entry.async_create_task = self.entry.async_create_background_task
        self.hass.config_entries.entries.append(self.entry)
        self.entities: list = []

        async def forward(entry, platforms):
            import importlib
            self.entities = []
            for p in platforms:
                m = importlib.import_module(f"heatpump_optimizer.{str(getattr(p, 'value', p))}")
                await m.async_setup_entry(self.hass, entry, self.entities.extend)
        self.hass.config_entries.async_forward_entry_setups = forward
        wid = self.config.get("weather_entity")
        if wid:
            async def forecasts(call):
                return self._forecast(wid)
            self.hass.services.async_register("weather", "get_forecasts", forecasts)
        cm._await_optimize = REAL_AWAIT_OPTIMIZE if worker else self._await_optimize

        async def off_loop(hass, fn, *args):  # the what-if pair's solves take the slot's result too
            if fn is cm.optimize_in_process:
                return await self._await_optimize(hass, *args)
            return await REAL_OFF_LOOP(hass, fn, *args)
        cm._await_off_loop = REAL_OFF_LOOP if worker else off_loop
        open_meteo.OpenMeteoSolar._get_json = _open_meteo_json
        open_meteo.async_get_clientsession = lambda hass: None
        if not self.config.get("price_entity"):
            cm.HeatPumpOptimizerCoordinator._fetch_tibber_prices = self._recorded_prices()

    # -- the folded recording
    def fold(self, t: datetime) -> tuple[datetime, timedelta]:
        k = math.ceil((t - self.end) / DAY)
        return t - k * DAY, k * DAY

    def row(self, eid, t):
        ft, d = self.fold(t)
        r = self.rec.at(eid, ft)
        if r is None:
            rows = self.rec.rows.get(eid)
            if not rows:
                return None
            r = (ft, *rows[0][1:])
        return (r[0] + d, r[1], r[2], (r[3] + d) if r[3] else None)

    def _shift_attrs(self, o, d):
        if isinstance(o, str) and len(o) >= 19 and o[4:5] == "-" and o[10:11] == "T":
            try:
                return (datetime.fromisoformat(o) + d).isoformat()
            except ValueError:
                return o
        if isinstance(o, dict):
            return {k: self._shift_attrs(v, d) for k, v in o.items()}
        if isinstance(o, list):
            return [self._shift_attrs(v, d) for v in o]
        return o

    def _forecast(self, wid):
        now = dt_util.utcnow()
        out = []
        for h in range(48):
            t = now + timedelta(hours=h)
            r = self.row(wid, t)
            if r is None:
                break
            a = r[2]
            out.append({"datetime": t.isoformat(), "temperature": a.get("temperature"),
                        "wind_speed": a.get("wind_speed", 0.0), "precipitation": a.get("precipitation", 0.0),
                        "condition": r[1]})
        return {wid: {"forecast": out}} if out else {}

    def _recorded_prices(self):
        rig, series = self, self.fx.get("price_series_entity")

        async def recorded(coord):
            now = dt_util.now()
            day0 = now.replace(hour=0, minute=0, second=0, microsecond=0)
            rows, t = [], dt_util.as_utc(day0)
            while t < day0 + timedelta(days=2 if now.hour >= 13 else 1):
                r = rig.row(series, t) if series else None
                v = replay._num(r[1]) if r else None
                if v is not None:
                    rows.append({"total": v, "starts_at": dt_util.as_local(t).isoformat(), "level": "NORMAL"})
                t += timedelta(minutes=15)
            coord._prices = rows
        return recorded

    async def _await_optimize(self, hass, optimizer, inputs):
        if self.stress and self.n % 17 == 16:
            raise RuntimeError(f"solve failed at cycle {self.n}")
        ft, d = self.fold(self.t)
        key = ft.isoformat()
        if key not in self.solved or self.t - self.start >= self.real_days * DAY and key not in self.solved:
            res = pickle.dumps(cm.optimize_in_process(*pickle.loads(pickle.dumps((optimizer, inputs)))))
            self.solved[key] = (d, res)
            self.solves += 1
        d0, res = self.solved[key]
        return shift(pickle.loads(res), d - d0)

    # -- the drive
    def feed(self):
        dt_util.freeze(self.t)
        for eid in self.fx["inputs"]:
            r = self.row(eid, self.t)
            if r is None:
                continue
            updated, state, attrs, reported = r
            _, d = self.fold(self.t)
            if attrs and eid == self.config.get("price_entity"):
                attrs = self._shift_attrs(attrs, d)
            self.hass.states.set(eid, FakeState(state, last_updated=updated,
                                                last_reported=min(self.t, reported) if reported else updated,
                                                attributes=attrs))
        if self.arm == "features":
            for eid, (v, a) in synth_states(self.t, self.n).items():
                self.hass.states.set(eid, FakeState(str(v), last_updated=self.t, attributes=a))

    async def shake(self):
        """--stress: every 5th cycle one input drops out in turn, the mode entity is re-reported, and the
        power meters report ten times; each state change reaches the listeners registered for it."""
        ids = sorted(self.hass.states.keys())
        writes = []
        if self.n % 5 == 4:
            eid = ids[(self.n // 5) % len(ids)]
            writes.append((eid, FakeState(("unavailable", "unknown", "nan")[self.n % 3], last_updated=self.t)))
        for eid in ids:
            old = self.hass.states.get(eid)
            if "power" in eid or eid == "sensor.pv":
                base = replay._num(old.state) or 0.0
                writes += [(eid, FakeState(str(round(base + 0.37 * ((self.n + k) % 11), 3)), last_updated=self.t
                                           + timedelta(seconds=30 * k), attributes=old.attributes)) for k in range(10)]
            elif eid.split(".")[0] in ("select", "switch", "binary_sensor"):
                writes.append((eid, FakeState(old.state, last_updated=self.t, attributes=old.attributes)))
        for eid, new in writes:
            old = self.hass.states.get(eid)
            self.hass.states.set(eid, new)
            dt_util.freeze(max(self.t, new.last_updated))
            for ids_, action in list(getattr(self.hass, "state_listeners", None) or []):
                if eid in ids_:
                    self.events += 1
                    x = action(types.SimpleNamespace(data={"entity_id": eid, "old_state": old, "new_state": new},
                                                     time_fired=self.t, context=None))
                    if asyncio.iscoroutine(x):
                        await x
        await self.hass.settle()

    async def setup(self):
        self.feed()
        assert await ha_setup_entry(integration, self.hass, self.entry)
        await self.hass.settle()
        return self.entry.runtime_data

    async def unload(self):
        ok = await ha_unload_entry(integration, self.hass, self.entry)
        self.entities = []
        await self.hass.settle()
        return ok

    @property
    def coord(self):
        return self.entry.runtime_data

    async def cycle(self):
        self.feed()
        for timer in list(getattr(self.hass, "timers", None) or []):
            timer[0] -= self.step.total_seconds()  # the double arms and never fires; a due one is dropped
            if timer[0] <= 0:                        # after its action ran, as upstream's
                self.hass.timers.remove(timer)
                r = timer[1](self.t)
                if asyncio.iscoroutine(r):
                    await r
        if self.stress:
            await self.shake()
        c = self.coord
        await c.async_refresh()
        if not c.last_update_success:
            self.errors.append(f"{self.t}: {c.last_exception!r}")
        await self.hass.settle()
        self.hass.services.calls.clear()
        self.hass.services.call_flags.clear()
        self.n += 1
        self.t += self.step
        if self.cache_path and self.solves and self.t - self.start == DAY:
            Path(self.cache_path).write_bytes(pickle.dumps(self.solved))


# -- deep size
_ATOM = (type, types.ModuleType, types.FunctionType, types.BuiltinFunctionType, types.MethodType,
         types.CodeType, types.FrameType, types.GeneratorType, types.CoroutineType, property,
         staticmethod, classmethod, logging.Logger, asyncio.AbstractEventLoop, asyncio.Task)


def deep(root, seen: set, skip: set) -> int:
    """Deep ``sys.getsizeof`` of what ``root`` holds, each object once across one ``seen``."""
    total, todo = 0, [root]
    while todo:
        o = todo.pop()
        i = id(o)
        if i in seen or i in skip or o is None or isinstance(o, _ATOM):
            continue
        seen.add(i)
        if isinstance(o, np.ndarray):
            total += sys.getsizeof(o) + (o.nbytes if o.base is not None and id(o.base) not in seen else 0)
            continue
        total += sys.getsizeof(o)
        if isinstance(o, (str, bytes, int, float, complex, datetime, date, timedelta, bool)):
            continue
        if isinstance(o, dict):
            todo += list(o.keys()) + list(o.values())
            continue
        if isinstance(o, (weakref.WeakKeyDictionary, weakref.WeakValueDictionary)):
            todo += list(o.values())
            continue
        if isinstance(o, (list, tuple, set, frozenset, deque, weakref.WeakSet)):
            todo += list(o)
        if hasattr(o, "__dict__"):
            todo.append(vars(o))
        for k in type(o).__mro__:
            s = k.__dict__.get("__slots__", ())
            for n in (s,) if isinstance(s, str) else s:
                n = f"_{k.__name__.lstrip('_')}{n}" if n.startswith("__") and not n.endswith("__") else n
                v = getattr(o, n, None)
                if v is not None and n not in ("__dict__", "__weakref__"):
                    todo.append(v)
    return total


def census(rig: Rig) -> dict[str, int]:
    """Deep bytes per coordinator attribute and per package module global, one shared visited set."""
    gc.collect()
    c = rig.coord
    skip = {id(rig), id(rig.hass), id(rig.entry), id(c), id(rig.solved), id(rig.entities), id(rig.fx),
            id(rig.rec), id(rig.hass.states), id(rig.entry.data), id(rig.entry.options)}
    skip |= {id(e) for e in rig.entities}
    seen: set = set()
    out = {}
    for k, v in sorted(vars(c).items()):
        out[f"coordinator.{k}"] = deep(v, seen, skip)
    for mn, m in sorted(sys.modules.items()):
        if m is not None and mn.split(".")[0] == "heatpump_optimizer":
            for k, v in sorted(vars(m).items()):
                if not k.startswith("__") and isinstance(v, (dict, list, set, deque, weakref.WeakKeyDictionary,
                                                            weakref.WeakSet, weakref.WeakValueDictionary)):
                    out[f"{mn.split('.', 1)[-1]}:{k}"] = deep(v, seen, skip)
    for e in rig.entities:
        ek = f"entity.{type(e).__name__}"
        seen.add(id(e))
        out[ek] = out.get(ek, 0) + deep(vars(e), seen, skip)
    out["hass.data"] = deep(rig.hass.data, seen, skip)
    out["hass.registrations"] = deep([rig.hass.bus.listeners, rig.hass.shutdown_jobs,
                                      getattr(rig.hass, "tracked_events", None), vars(rig.entry)], seen, skip)
    return out


def epilogue(p0, th0):
    dp, dt = time.process_time() - p0, time.thread_time() - th0
    print(f"RESULT thread_factor={dp / dt if dt else 0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    import resource
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")
