"""Shared rig of seat D17-s3 (round 13): one real entry, set up as Home Assistant does.

Not a harness by itself: it prints no RESULT. The real ``async_setup`` /
``async_setup_entry`` / ``async_unload_entry`` run on tests/harness.py's
FakeHass; services are called through the registered schema; entities come from
each platform's own ``async_setup_entry``. Fetchers read the rig's prices and
forecast, the solve worker runs inline, the clock is dt_util.freeze. Service
writes to number/select/switch/climate are echoed into the state machine.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, logging, sys, time  # noqa: E401,E402
from datetime import datetime, timedelta, timezone  # noqa: E402

_argv, sys.argv = sys.argv, [sys.argv[0]]
sys.path[:0] = ["tests", "custom_components"]
from harness import (FakeEntry, FakeHass, FakeState, ha_setup_entry,  # noqa: E402
                     ha_unload_entry)
import heatpump_optimizer as integration  # noqa: E402
from heatpump_optimizer import button, climate, const, coordinator as cm  # noqa: E402
from heatpump_optimizer import datetime as dtp, sensor, binary_sensor, switch  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from homeassistant.helpers import storage  # noqa: E402
sys.argv = _argv
dt_util.DEFAULT_TIME_ZONE = timezone.utc

BASELINE = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
D = const.DOMAIN
T0 = datetime(2026, 1, 14, 12, 7, tzinfo=timezone.utc)  # a Wednesday
HOUSE = {
    "tibber_token": "x", "weather_entity": "weather.home",
    "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
    "dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.tank",
    "heat_pump_power_entity": "sensor.power", "heat_pump_switch_entity": "switch.hp",
    "heat_pump_mode_entity": "select.mode", "dhw_setpoint_entity": "number.dhw",
    "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow",
    "heat_pump_return_temp_entity": "sensor.ret", "heat_pump_supply_temp_entity": "sensor.sup",
    "pump_duty_mode": "control",
    "frost_hold": False, "price_prior_enabled": False,
}
OPTS = ["Heating", "DHW (Hot Water)", "Heating + DHW"]


def _inline(fn, a, _cancelled=None):
    return fn(*a)


cm._run_in_process = _inline


class LiveHass(FakeHass):
    """FakeHass whose tasks run, so an entity's off-the-action refresh happens."""

    def __init__(self):
        super().__init__()
        self.live = []
        self.fired = []
        self.bus.async_fire = lambda ev, data=None, **_k: self.fired.append((ev, data))

    def async_create_task(self, coro, name=None, eager_start=True):
        t = asyncio.ensure_future(coro)
        self.live.append(t)
        return t

    async_create_background_task = async_create_task


class Rig:
    def __init__(self, cfg=None, *, t0=T0, drop=(), states=None, entry_id="e1",
                 price=None, t_out=-3.0, options=None):
        base = {k: v for k, v in HOUSE.items() if k not in drop}
        self.entry = FakeEntry(data={**base, **(cfg or {})}, options=options or {}, entry_id=entry_id)
        self.now, self.t_out = t0, t_out
        self.price = price or (lambda t: 0.6 + 0.5 * (t.hour % 12) / 12)
        self.vals = {"sensor.indoor": ("21.0", "°C"), "sensor.outdoor": (str(t_out), "°C"),
                     "sensor.tank": ("50", "°C"), "sensor.power": ("1.2", "kW"),
                     "sensor.ret": ("30", "°C"), "sensor.sup": ("35", "°C")}
        self.extra = dict(states or {})
        self.act = {"switch.hp": ("on", {}), "select.mode": ("Heating + DHW", {"options": OPTS}),
                    "number.dhw": ("50", {"min": 40, "max": 63, "step": 1}),
                    "number.flow": ("35", {"min": 20, "max": 55, "step": 1})}
        self.hass, self.ents, self.since = None, {}, {}
        self.errors = []
        self.sunny = False
        dt_util.freeze(t0)

    # -- environment
    def touch(self):
        dt_util.freeze(self.now)
        s = self.hass.states
        for e, (v, u) in self.vals.items():
            s.set(e, FakeState(v, unit=u, last_updated=self.now))
        for e, (v, a) in self.act.items():
            st = FakeState(v, attributes=a, last_updated=self.now)
            # The state machine's own rule: last_changed moves only with the state.
            if self.since.get(e, (None,))[0] != v:
                self.since[e] = (v, self.now if e in self.since else self.now - timedelta(hours=6))
            st.last_changed = self.since[e][1]
            s.set(e, st)
        for e, st in self.extra.items():
            v, a = st if isinstance(st, tuple) else (st, {})
            s.set(e, FakeState(v, attributes=a, last_updated=self.now))

    def _echo(self):
        async def num(call):
            e = call.data["entity_id"]; e = e[0] if isinstance(e, list) else e
            if e in self.act:
                self.act[e] = (str(call.data["value"]), self.act[e][1]); self.touch()
        async def sel(call):
            e = call.data["entity_id"]
            self.act[e] = (call.data["option"], self.act[e][1]); self.touch()
        def sw(v):
            async def f(call):
                e = call.data["entity_id"]; e = e[0] if isinstance(e, list) else e
                self.act[e] = (v, self.act.get(e, ("", {}))[1]); self.touch()
            return f
        r = self.hass.services.async_register
        r("number", "set_value", num); r("select", "select_option", sel)
        r("switch", "turn_on", sw("on")); r("switch", "turn_off", sw("off"))

    def _feed(self, c):
        async def prices():
            h = dt_util.now().replace(minute=0, second=0, microsecond=0)
            c._prices = [] if self.price is None else [
                {"total": round(self.price(h + timedelta(hours=k)), 4), "level": "NORMAL",
                 "starts_at": (h + timedelta(hours=k)).isoformat()} for k in range(-2, 34)]
        async def weather():
            h = dt_util.now().replace(minute=0, second=0, microsecond=0)
            c._weather_forecast = [
                {"datetime": (h + timedelta(hours=k)).isoformat(), "temperature": self.t_out,
                 "wind_speed": 8.0 if self.sunny else 2.0, "precipitation": 3.0 if self.sunny else 0.0,
                 "humidity": 80.0} for k in range(48)]
            if self.sunny:
                c._solar_radiation_forecast = [
                    max(0.0, 400.0 * (1 - abs(12 - ((h.hour + k) % 24)) / 6.0)) for k in range(48)]
        async def none():
            return None
        c._fetch_tibber_prices, c._fetch_weather_forecast, c._fetch_solar_forecast = prices, weather, none

    async def start(self, solve=True):
        """Boot: a new hass over the same entry and the same store disk."""
        self.hass = LiveHass()
        self.hass.services.calls.clear()
        self._echo(); self.touch()
        await self._setup(solve)
        return self

    async def _setup(self, solve):
        rig, orig = self, cm.HeatPumpOptimizerCoordinator.__init__

        def init(c, *a, **k):
            orig(c, *a, **k); rig._feed(c)
        cm.HeatPumpOptimizerCoordinator.__init__ = init
        try:
            await ha_setup_entry(integration, self.hass, self.entry)
        finally:
            cm.HeatPumpOptimizerCoordinator.__init__ = orig
        self.ents = {}
        for m, dom in ((button, "button"), (climate, "climate"), (dtp, "datetime"), (switch, "switch"),
                       (sensor, "sensor"), (binary_sensor, "binary_sensor")):
            def add(es, *_a, dom=dom, **_k):
                for e in es:
                    e.hass = self.hass
                    self.ents[f"{dom}.{e._attr_unique_id.split('_', 1)[1]}"] = e
            await m.async_setup_entry(self.hass, self.entry, add)
        await self.drain()
        if solve and not self.c.last_update_success:
            self.errors.append(repr(self.c.last_exception))

    @property
    def c(self):
        return self.entry.runtime_data

    async def drain(self, limit=60):
        t_end = time.time() + limit
        while self.hass.live and time.time() < t_end:
            ts, self.hass.live = self.hass.live, []
            done, pend = await asyncio.wait(ts, timeout=max(0.1, t_end - time.time()))
            for t in pend:
                t.cancel()
            for t in done:
                if not t.cancelled() and t.exception():
                    self.errors.append(repr(t.exception()))

    async def cycle(self, minutes=30, n=1):
        for _ in range(n):
            self.now += timedelta(minutes=minutes)
            self.touch()
            await self.c.async_refresh()
            await self.drain()

    async def settle(self):
        """The refresh an action asked for, without waiting out the debouncer."""
        await self.drain()
        await self.c.async_refresh()
        await self.drain()

    async def reload(self):
        """What HA's options listener does after async_update_entry."""
        await ha_unload_entry(integration, self.hass, self.entry)
        await self.drain()
        self.touch()
        await self._setup(True)

    async def restart(self, minutes=5):
        """Process death: stop tasks, no unload hand-back; a new hass, same entry, same disk."""
        await self.drain()
        for cb in list(self.entry._on_unload):
            try:
                r = cb()
                if asyncio.iscoroutine(r):
                    r.close()
            except Exception:  # noqa: BLE001
                pass
        self.entry._on_unload.clear()
        delattr(self.entry, "runtime_data")
        from homeassistant.config_entries import ConfigEntryState
        self.entry.state = ConfigEntryState.NOT_LOADED
        self.now += timedelta(minutes=minutes)
        await self.start()

    async def call(self, service, data=None, **k):
        return await self.hass.services.async_call(D, service, data or {}, **k)

    async def refused(self, service, data=None):
        try:
            await self.call(service, data)
        except Exception as e:  # noqa: BLE001
            return f"{type(e).__name__}: {e}"
        return None

    def writes(self, clear=True):
        w = [(d, s, dict(x)) for d, s, x in self.hass.services.calls
             if d in ("number", "select", "switch", "climate", "mqtt")]
        if clear:
            self.hass.services.calls.clear()
        return w

    def cfg(self):
        return {**self.entry.data, **self.entry.options}


def fresh():
    storage._reset_store_disk()


def footer(t0=time.process_time(), th0=time.thread_time()):
    p, t = time.process_time() - t0, time.thread_time() - th0
    print(f"RESULT thread_factor={p / max(t, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    import resource
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")


if os.environ.get("RIG_LOG"):
    logging.basicConfig(level=os.environ["RIG_LOG"])


# -- check runner: scenarios are independent and run three at a time (separate processes)
ROWS = []


def check(item, oracle, ok, detail=""):
    ROWS.append((item, oracle, bool(ok), str(detail)[:420]))


def _one(args):
    mod, name = args
    import importlib
    import traceback
    ROWS.clear()
    fresh()
    t = time.time()
    try:
        asyncio.run(getattr(importlib.import_module(mod), name)())
    except Exception:  # noqa: BLE001
        ROWS.append((name, "scenario ran", False, traceback.format_exc()[-900:]))
    return name, time.time() - t, list(ROWS)


def run_all(mod, names, only=None):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    names = [n for n in names if not only or n in only]
    tot = bad = 0
    with ProcessPoolExecutor(int(os.environ.get("RIG_PROCS", "3")), mp_context=mp.get_context("spawn"), max_tasks_per_child=1) as ex:
        for name, dt, rows in ex.map(_one, [(mod, n) for n in names]):
            print(f"## {name} ({dt:.0f}s)")
            for item, oracle, ok, detail in rows:
                tot += 1
                bad += not ok
                print(f"{'PASS' if ok else 'FAIL'} | {item} | {oracle} | {detail}")
    print(f"RESULT checks={tot} count")
    print(f"RESULT failed={bad} count")
    footer()
