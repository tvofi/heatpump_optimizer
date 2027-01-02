"""The reviewer's own house: a monotonic clock apart from the wall clock, timers that fire by it, a pump that answers,
a room and a tank that cool and heat by what the pump is told, and only what a person can press. Runs on any release."""
import os, sys, asyncio, json, logging, types, traceback
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from datetime import datetime, timedelta, timezone
import homeassistant.helpers.event as ev
SIM = types.SimpleNamespace(mono=0.0, jobs=[])
def _add(due, every, act):
    job = [due, every, act]; SIM.jobs.append(job)
    return lambda: SIM.jobs.remove(job) if job in SIM.jobs else None
def later(hass, delay, act):
    s = delay.total_seconds() if hasattr(delay, "total_seconds") else float(delay); return _add(SIM.mono + s, None, act)
def interval(hass, act, every, **k): return _add(SIM.mono + every.total_seconds(), every.total_seconds(), act)
ev.async_call_later, ev.async_track_time_interval = later, interval
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import ConfigEntryNotReady, ConfigEntryAuthFailed
from homeassistant.helpers import storage
from homeassistant.helpers.update_coordinator import UpdateFailed
from homeassistant.util import dt as dtu
import heatpump_optimizer as integ
from dataclasses import replace
from heatpump_optimizer import boost, coordinator as cm, off_restore, optimizer as opt, work, switch as swm, datetime as dtm
off_restore.time = types.SimpleNamespace(monotonic=lambda: SIM.mono)
F = types.SimpleNamespace(solver=True)
async def solve(_h, optimizer, inputs, *_a, **_k):
    if not F.solver: raise RuntimeError("no plan")
    try: inputs = replace(inputs, limits=replace(inputs.limits, work_budget=work.LEAST_UNITS / 4))
    except Exception: pass
    return opt.optimize_in_process(optimizer, inputs)
cm._await_optimize = solve
UTC, M, H = timezone.utc, timedelta(minutes=1), timedelta(hours=1)
BASE = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.tank", "heat_pump_switch_entity": "switch.hp",
        "heat_pump_mode_entity": "select.mode", "dhw_setpoint_entity": "number.dhw", "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow",
        "heat_pump_return_temp_entity": "sensor.ret", "heat_pump_supply_temp_entity": "sensor.sup", "pump_duty_mode": "control",
        "frost_hold": False, "price_prior_enabled": False, "optimization_interval": 30}
class House:
    def __init__(s, cfg=None, drop=(), t0=datetime(2026, 1, 14, 12, 7, tzinfo=UTC), out=-15.0, disk=None, room=21.0, tank=50.0, pump=None):
        storage._DISK.clear(); storage._DISK.update(disk or {}); getattr(storage, "_VERSIONS", {}).clear() if not disk else None
        SIM.mono, SIM.jobs, F.solver = 0.0, [], True
        s.entry = FakeEntry(data={**{k: v for k, v in BASE.items() if k not in drop}, **(cfg or {})}, entry_id="h")
        s.now, s.out, s.room, s.tank, s.prices, s.auth, s.up, s.errors, s.next_try, s.n, s.mqtt = t0, out, room, tank, True, True, False, [], 0, 0, {}
        s.flags, s.since, s.log = {}, {}, []
        s.pump = pump or {"switch.hp": ("on", {}), "select.mode": ("Heating + DHW", {"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}),
            "number.dhw": ("50", {"min": 40, "max": 63, "step": 1}), "number.flow": ("35", {"min": 20, "max": 55, "step": 1}),
            "number.hz": ("60", {"min": 20, "max": 90, "step": 1, "unit_of_measurement": "Hz"}), "switch.circ": ("on", {}),
            "number.valve": ("22", {"min": 5, "max": 60, "step": 0.5}), "number.curve": ("0", {"min": -10, "max": 10, "step": 1})}
        s.home = dict((k, v[0]) for k, v in s.pump.items())
    @property
    def c(s): return s.entry.runtime_data
    def heats(s):
        """Whether the rooms get heat: every device this house is steered by lets it through."""
        d = {**s.entry.data}; p = {k: v[0] for k, v in s.pump.items()}
        used = lambda key, e: d.get(key) == e
        if used("heat_pump_switch_entity", "switch.hp") and p["switch.hp"] != "on": return False
        if used("heat_pump_mode_entity", "select.mode") and "Heating" not in p["select.mode"]: return False
        if used("space_setpoint_entity", "number.flow") and float(p["number.flow"]) < s.room + 5: return False
        if used("space_circulation_pump_entity", "switch.circ") and p["switch.circ"] != "on": return False
        if used("mixing_valve_write_entity", "number.valve") and float(p["number.valve"]) < 15: return False
        return True
    def touch(s):
        dtu.freeze(s.now)
        flat = {"sensor.indoor": s.room, "sensor.outdoor": s.out, "sensor.tank": s.tank, "sensor.ret": 30.0, "sensor.sup": 35.0, "sensor.up": s.room, "sensor.lo": s.room,
                "sensor.wtop": 40.0, "sensor.wbot": 35.0, "sensor.buf": 35.0}
        for e, v in {**flat, **s.flags}.items():
            s.hass.states.set(e, FakeState(str(round(v, 2)) if isinstance(v, float) else v, unit="°C" if e.startswith("sensor") else None, last_updated=s.now))
        for e, (v, a) in s.pump.items():
            st = FakeState(v, attributes=a, last_updated=s.now)
            if s.since.get(e, ("",))[0] != v: s.since[e] = v, s.now if e in s.since else s.now - 6 * H
            st.last_changed = s.since[e][1]; s.hass.states.set(e, st)
    def feed(s, c):
        def hours(n):
            at = s.now.replace(minute=0, second=0, microsecond=0); return [at + k * H for k in range(-2, n)]
        async def prices():
            if not s.auth: raise ConfigEntryAuthFailed("refused")
            c._prices = [{"total": 3.0 if h.hour < 22 else 0.2, "level": "NORMAL", "starts_at": h.isoformat()} for h in hours(34)] if s.prices else []
            if not s.prices: raise UpdateFailed("no price covers now")
        async def weather(): c._weather_forecast = [{"datetime": h.isoformat(), "temperature": s.out, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0} for h in hours(48)]
        async def nothing(): return None
        c._fetch_tibber_prices, c._fetch_weather_forecast, c._fetch_solar_forecast = prices, weather, nothing
        if getattr(c, "_debounced_refresh", None) is not None: c._debounced_refresh.cooldown = 0
    async def boot(s):
        s.hass, s.live = FakeHass(), []; s.hass.bus.async_fire = lambda *_a, **_k: None
        def task(coro, name=None, eager_start=True): s.live.append(asyncio.ensure_future(coro)); return s.live[-1]
        s.hass.async_create_task = s.hass.async_create_background_task = task
        def echo(value):
            async def put(call):
                e = call.data["entity_id"]; e = e[0] if isinstance(e, list) else e
                s.n += 1; s.pump[e] = (value(call), s.pump.get(e, ("", {}))[1]); s.log.append((s.now, e, s.pump[e][0])); s.touch()
            return put
        for d, n, v in (("number", "set_value", lambda c: str(c.data["value"])), ("select", "select_option", lambda c: c.data["option"]),
                        ("switch", "turn_on", lambda c: "on"), ("switch", "turn_off", lambda c: "off")): s.hass.services.async_register(d, n, echo(v))
        async def pub(call): s.mqtt[call.data["topic"]] = call.data.get("payload"); s.log.append((s.now, call.data["topic"], call.data.get("payload")))
        s.hass.services.async_register("mqtt", "publish", pub)
        async def rel(entry_id): await s.reload(); return True
        s.hass.config_entries.async_reload = rel
        s.touch(); await s.load(); return s
    async def load(s):
        real = cm.HeatPumpOptimizerCoordinator.__init__
        def init(c, *a, **k): real(c, *a, **k); s.feed(c)
        cm.HeatPumpOptimizerCoordinator.__init__ = init
        try: await ha_setup_entry(integ, s.hass, s.entry); s.up = True
        except ConfigEntryAuthFailed: s.up, s.next_try = False, None
        except ConfigEntryNotReady: s.up, s.next_try = False, SIM.mono + 300
        finally: cm.HeatPumpOptimizerCoordinator.__init__ = real
        await s.drain()
        if s.up:
            s.sw = {}; add = lambda es, *_a, **_k: s.sw.update({e._attr_unique_id.split("_", 1)[1]: e for e in es})
            await swm.async_setup_entry(s.hass, s.entry, add); await dtm.async_setup_entry(s.hass, s.entry, add)
    async def drain(s):
        while s.live:
            t, s.live = s.live, []
            for r in await asyncio.gather(*t, return_exceptions=True):
                if isinstance(r, Exception): s.errors.append("".join(traceback.format_exception(r))[-600:])
    async def go(s, minutes, every=30, each=None):
        for m in range(1, int(minutes) + 1):
            s.now += M; SIM.mono += 60
            q = 1.0 if s.heats() else 0.0
            s.room += ((s.out - s.room) / 70.0 + q * 0.9) / 60.0; s.tank -= 0.3 / 60
            s.touch()
            for job in sorted([j for j in SIM.jobs if j[0] <= SIM.mono], key=lambda j: j[0]):
                if job not in SIM.jobs: continue
                if job[1]: job[0] += job[1]
                else: SIM.jobs.remove(job)
                r = job[2](s.now)
                if asyncio.iscoroutine(r): await r
                await s.drain()
            if s.up and not m % every: await s.c.async_refresh(); await s.drain()
            if not s.up and s.next_try is not None and SIM.mono >= s.next_try: await s.load()
            if each: each()
    async def reload(s):
        if s.up: await ha_unload_entry(integ, s.hass, s.entry); await s.drain()
        s.up = False; s.touch(); await s.load()
    async def crash(s, minutes, **k):
        """Power cut; ``minutes`` later the same disk boots. Nothing is handed back."""
        for cb in list(s.entry._on_unload):
            if asyncio.iscoroutine(g := cb()): g.close()
        s.entry._on_unload.clear(); SIM.jobs.clear()
        if hasattr(s.entry, "runtime_data"): del s.entry.runtime_data
        s.entry = FakeEntry(data=s.entry.data, entry_id="h")
        for _ in range(int(minutes)): s.room += ((s.out - s.room) / 70.0 + (0.9 if s.heats() else 0)) / 60.0
        s.now += minutes * M; s.up = False; s.since = {}; await s.boot()
    async def call(s, service, **d):
        await s.hass.services.async_call("heatpump_optimizer", service, d); await s.drain()
    def told(s): return {k.split(".")[1]: v[0] for k, v in s.pump.items()}
    def away(s): return bool(s.up and s.c.data and s.c.data.get("away_active"))
    def on(s, name): return bool(s.up and s.sw[name].is_on)
def doc(name):
    d = json.loads(storage._DISK.get(f"heatpump_optimizer_h_{name}", "{}")); return d.get("data", d)
def run(coro, t=200):
    logging.disable(logging.CRITICAL)
    try: return asyncio.run(asyncio.wait_for(coro, t))
    except Exception as e: return "RAISED " + "".join(traceback.format_exception(e))[-900:]
