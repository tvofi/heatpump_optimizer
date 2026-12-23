"""Raise every self-clearing repair, then recover with and without a real unload/setup.

Run from the export root:
  PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/exec_reload_notice.py [--clear] GROUP|name ...
One GROUP (price1 price2 currency pump1 pump2 dhw1 dhw2 solver config1 config2 valve duty) runs in under a minute on 4 cores; all of them does not.

Arms: live = the cause goes away, same coordinator (null control); reload = the cause goes away,
then async_unload_entry + async_setup_entry on the same hass; optfix = the user's option change,
then the same reload. A cell is "yes" when no notice of that issue id is left in the registry.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"
import asyncio, json, logging, multiprocessing, sys, time, traceback
sys.dont_write_bytecode = True
logging.disable(logging.CRITICAL)
from datetime import datetime, timedelta, timezone

from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
from homeassistant.util import dt
from homeassistant.helpers import storage
import heatpump_optimizer as I
from heatpump_optimizer import coordinator as C, issues as ISS, legionella as L, price_model as PM
from heatpump_optimizer import supply_hold as SH, pump_arbiter as PA
from heatpump_optimizer.legionella import REASON_LEGIONELLA

T0 = datetime(2026, 1, 14, 12, 0, tzinfo=timezone.utc)
BASE = {"price_source": "entity", "price_entity": "sensor.prices",
        "indoor_temp_entity": "sensor.in", "outdoor_temp_entity": "sensor.out"}
DHW = {"dhw_enabled": True, "dhw_temp_entity": "sensor.dhw"}
DUTY = {**DHW, "pump_duty_mode": "control", "heat_pump_mode_entity": "select.mode",
        "dhw_setpoint_entity": "number.dhw", "dhw_setpoint": 50.0}
MODES = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]


class World:
    """One hass, one entry, one clock."""

    def __init__(self, name, data):
        self.now = T0
        dt.freeze(self.now)
        self.h = FakeHass()
        self.h.bus.async_fire = lambda *a, **k: None
        self.prices()
        self.set("sensor.in", "21", "°C")
        self.set("sensor.out", "0", "°C")
        self.e = FakeEntry(data={**BASE, **data}, entry_id=name)
        # FakeHass drops spawned coroutines; Home Assistant runs them (the store loads are among them).
        self.tasks = []

        def spawn(coro, name=None, eager_start=True):
            self.tasks.append(asyncio.get_running_loop().create_task(coro))
            return self.tasks[-1]
        self.h.async_create_task = spawn

    async def settle(self):
        while self.tasks:
            pending, self.tasks = self.tasks, []
            await asyncio.wait(pending, timeout=20)

    def set(self, eid, value, unit=None, **attrs):
        self.h.states.set(eid, FakeState(value, unit=unit, attributes=attrs))

    def prices(self, eid="sensor.prices", unit=None):
        hour = dt.now().replace(minute=0, second=0, microsecond=0)
        rows = [{"start": (hour + timedelta(hours=i)).isoformat(), "value": 0.5 + 0.1 * (i % 5)} for i in range(-2, 60)]
        self.set(eid, "0.5", unit, raw_today=rows)

    def mode(self, value):
        self.set("select.mode", value, options=MODES)

    def later(self, **kw):
        self.now += timedelta(**kw)
        dt.freeze(self.now)

    @property
    def c(self):
        return self.e.runtime_data

    async def setup(self):
        assert await ha_setup_entry(I, self.h, self.e)
        await self.settle()

    async def cycle(self, n=1):
        for _ in range(n):
            self.later(seconds=30)
            await self.c.async_refresh()
            await self.settle()

    async def reload(self, **options):
        self.e.options = {**self.e.options, **options}
        assert await ha_unload_entry(I, self.h, self.e)
        self.later(minutes=1)
        await self.setup()

    def registry(self, iid):
        return [i for i in getattr(self.h, "issues", []) if i[1] == iid]

    def publish(self, **options):
        """Live arm for a cause that is only an option: swap the running config in place."""
        self.e.options = {**self.e.options, **options}
        ctx = self.c._ctx
        cfg = C.EntryConfig.from_mapping({**self.e.data, **self.e.options})
        from dataclasses import replace
        self.c._ctx = replace(ctx, _config=cfg)


def seed_legionella(name, days):
    storage._DISK[f"heatpump_optimizer_{name}_dhw_legionella"] = json.dumps(
        {"last_cycle": (T0 - timedelta(days=days)).isoformat()})


# Each scenario: (issue id, data, raise(world, name), recover_world | None, optfix options | None).
S = {}


def scenario(name, iid, data, raiser, recover=None, optfix=None, live_cfg=False, pre=None):
    S[name] = dict(iid=iid, data=data, raiser=raiser, recover=recover, optfix=optfix, live_cfg=live_cfg, pre=pre)


async def nothing(w):
    pass


# -- price feed -------------------------------------------------------------
def entity_price(name, break_it, key):
    async def raiser(w):
        await w.cycle()
        break_it(w)
        await w.cycle()

    async def recover(w):
        w.prices()
        w.prices("sensor.other")
    scenario(name, "price_feed_stale", {}, raiser, recover, {"price_entity": "sensor.other"})
    S[name]["key"] = key


entity_price("price_entity_empty", lambda w: w.set("sensor.prices", "unavailable"), "price_feed_stale_entity_empty")
entity_price("price_entity_no_series", lambda w: w.set("sensor.prices", "0.5"), "price_feed_stale_entity_no_series")

_REPLY = {"status": 200, "payload": None, "raise": None}


def tibber_payload(kind="good"):
    if kind == "no_homes":
        return {"data": {"viewer": {"homes": []}}}
    if kind == "errors":
        return {"errors": [{"message": "x"}]}
    hour = dt.now().replace(minute=0, second=0, microsecond=0)
    rows = [] if kind == "no_prices" else [{"total": 0.5, "startsAt": (hour + timedelta(hours=i)).isoformat()} for i in range(-2, 40)]
    return {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": rows, "tomorrow": []}}}]}}}


async def fake_post(session, token, body):
    if _REPLY["raise"]:
        raise _REPLY["raise"]
    return _REPLY["status"], _REPLY["payload"]


def tibber_price(name, key, **bad):
    async def raiser(w):
        _REPLY.update(status=200, payload=tibber_payload(), **{"raise": None})
        await w.cycle()
        _REPLY.update(bad)
        await w.cycle()

    async def recover(w):
        _REPLY.update(status=200, payload=tibber_payload(), **{"raise": None})
    scenario(name, "price_feed_stale", {"price_source": "tibber", "tibber_token": "t"}, raiser, recover,
             {"tibber_token": "new"})
    S[name]["key"] = key


tibber_price("price_raw", "price_feed_stale", payload={"errors": [{"message": "x"}]})
tibber_price("price_http_status", "price_feed_stale_http_status", status=503)
tibber_price("price_no_prices", "price_feed_stale_no_prices", payload={"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [], "tomorrow": [{"total": "x"}]}}}]}}})
tibber_price("price_no_homes", "price_feed_stale_no_homes", payload={"data": {"viewer": {"homes": []}}})
tibber_price("price_network", "price_feed_stale_network", **{"raise": TimeoutError()})


# -- pump mode unreadable ---------------------------------------------------
def pump_mode(name, value, key):
    async def raiser(w):
        w.mode(value)
        await w.cycle()
        w.set("select.mode", "unavailable")
        w.later(hours=4)
        w.prices()
        await w.cycle()

    async def recover(w):
        w.mode(value)
        w.mode_value = value
        w.set("select.other", value, options=MODES)
    scenario(name, "pump_mode_unreadable", {"heat_pump_mode_entity": "select.mode", **DHW}, raiser, recover,
             {"heat_pump_mode_entity": ""})
    S[name]["key"] = key


for _n, _v, _k in (("cool", "Cooling", "cool"), ("heat", "Heating", "heat"), ("dhw", "DHW (Hot Water)", "dhw"),
                   ("cooldhw", "Cooling + DHW", "cooldhw"), ("heatdhw", "Heating + DHW", "heatdhw")):
    pump_mode(f"pump_mode_{_n}", _v, f"pump_mode_unreadable_{_k}")


# -- disinfection -----------------------------------------------------------
async def off_step_raise(w):
    w.mode("Heating + DHW")
    w.set("number.dhw", "50", min=40, max=70, step=7)
    await w.cycle()


async def off_step_world(w):
    w.set("number.dhw", "50", min=40, max=70, step=1)


scenario("off_step", "dhw_legionella_off_step", {**DUTY, "dhw_legionella_temperature": 60.0}, off_step_raise,
         off_step_world, {"dhw_legionella_temperature": "ABOVE"})


async def cold(w):
    w.set("sensor.dhw", "45", "°C")
    w.mode("Heating + DHW")
    await w.cycle()


async def hot(w):
    w.set("sensor.dhw", "61", "°C")


scenario("overdue_hot_at_first_read", "dhw_legionella_overdue", {**DHW}, cold, hot,
         {"dhw_legionella_enabled": False}, pre=lambda n: seed_legionella(n, 30))


scenario("overdue_cold_after_reload", "dhw_legionella_overdue", {**DHW}, cold, nothing, None,
         pre=lambda n: seed_legionella(n, 30))
S["overdue_cold_after_reload"]["after"] = hot


async def blocked(w):
    w.set("sensor.dhw", "45", "°C")
    w.mode("Cooling")
    await w.cycle()


async def unblock(w):
    w.mode("Heating + DHW")


scenario("mode_blocked", "dhw_legionella_mode_blocked", {**DHW, "heat_pump_mode_entity": "select.mode"}, blocked,
         unblock, {"dhw_legionella_enabled": False}, pre=lambda n: seed_legionella(n, 30))


async def drive_boost(w):
    w.c._current_action = {"dhw_reason": REASON_LEGIONELLA}
    await w.c._legionella.async_track_cycle(45.0)
    w.later(minutes=30)
    w.c._current_action = {}
    await w.c._legionella.async_track_cycle(45.0)


async def unreachable(w):
    w.set("sensor.dhw", "45", "°C")
    await w.cycle()
    await drive_boost(w)


scenario("unreachable", "dhw_legionella_unreachable", {**DHW}, unreachable, hot, None,
         pre=lambda n: seed_legionella(n, 2))


async def unverified(w):
    await w.cycle()
    w.c._current_action = {"dhw_reason": REASON_LEGIONELLA}
    await w.c._legionella.async_track_cycle(None)
    w.later(minutes=30)
    w.c._current_action = {}
    await w.c._legionella.async_track_cycle(None)


scenario("unverified", "dhw_legionella_unverified", {"dhw_enabled": True}, unverified, hot,
         {"dhw_temp_entity": "sensor.dhw"}, live_cfg=True, pre=lambda n: seed_legionella(n, 2))

_DIS = {"fail": True}


def dis_device(w):
    real = w.h.services.async_call

    async def call(domain, service, data=None, **kw):
        if (data or {}).get("entity_id") == "switch.dis":
            if _DIS["fail"]:
                raise RuntimeError("refused")
            w.h.states.get("switch.dis").state = "on" if service == "turn_on" else "off"
        return await real(domain, service, data, **kw)
    w.h.services.async_call = call


async def boost_on(w):
    w.c._current_action = {"dhw_reason": REASON_LEGIONELLA}
    await w.c._legionella.async_track_cycle(45.0)


async def write_failed(w):
    _DIS["fail"] = True
    w.set("sensor.dhw", "45", "°C")
    await w.cycle()
    await boost_on(w)


async def dis_ok(w):
    _DIS["fail"] = False


scenario("write_failed", "dhw_disinfection_write_failed",
         {**DHW, "dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": "control"},
         write_failed, dis_ok, {"dhw_disinfection_mode": "observe"}, pre=lambda n: seed_legionella(n, 2))
S["write_failed"]["after"] = boost_on


def dis_plant(w):
    w.set("switch.dis", "off")
    dis_device(w)


S["write_failed"]["device"] = dis_plant


# -- COP, solver ------------------------------------------------------------
async def feed_cop(w, value, n):
    for _ in range(n):
        w.later(days=1)
        w.c._observe_cop_health(value)


async def cop_raise(w):
    await w.cycle()
    await feed_cop(w, 3.5, 25)
    await feed_cop(w, 1.8, 60)
    await w.c._async_save_thermal_learning()


scenario("cop_degradation", "cop_degradation", {}, cop_raise, nothing, None)


async def cop_recovers(w):
    await feed_cop(w, 3.6, 120)


S["cop_degradation"]["after"] = cop_recovers


async def solve_fail(w):
    await w.cycle()
    real = C._await_optimize

    async def boom(*a, **k):
        raise RuntimeError("boom")
    C._await_optimize = boom
    await w.cycle(3)
    C._await_optimize = real


scenario("solve_failures", "solve_failures", {}, solve_fail, nothing, None)


async def worker_fail(w):
    real = C._run_in_process

    def boom(*a, **k):
        raise C.ProcessWorkerUnavailable("boom")
    C._run_in_process = boom
    await w.cycle()
    C._run_in_process = real


scenario("solve_worker_fallback", "solve_worker_fallback", {}, worker_fail, nothing, None)


# -- sensors ----------------------------------------------------------------
async def silent(w):
    w.set("sensor.fr", "unavailable")
    await w.cycle()
    w.later(minutes=61)
    w.prices()
    await w.cycle()


async def fr_back(w):
    w.set("sensor.fr", "23", "°C")


scenario("floor_return_silent", "floor_return_silent", {"floor_return_temp_entity": "sensor.fr"}, silent, fr_back,
         {"floor_return_temp_entity": ""})


async def implausible(w):
    w.set("sensor.fr", "45", "°C")
    await w.cycle()


scenario("floor_return_implausible", "floor_return_implausible", {"floor_return_temp_entity": "sensor.fr"},
         implausible, fr_back, {"floor_return_temp_entity": ""})


async def one(w):
    await w.cycle()


scenario("lower_floor_modelled", "lower_floor_modelled", {"two_zone_mode": "on"}, one, None,
         {"lower_floor_temp_entity": "sensor.low"}, live_cfg=True)


async def fee(w, v):
    w.set("sensor.fee", v, "SEK/kWh")


def fee_scn(name, iid, bad):
    async def raiser(w):
        await fee(w, bad)
        await w.cycle()

    async def recover(w):
        await fee(w, "0.25")
        w.set("sensor.fee2", "0.25", "SEK/kWh")
    scenario(name, iid, {"grid_fee_mode": "entity", "grid_fee_entity": "sensor.fee"}, raiser, recover,
             {"grid_fee_entity": "sensor.fee2"})


fee_scn("grid_fee_magnitude", "grid_fee_magnitude", "25")
fee_scn("grid_fee_sign", "grid_fee_sign", "-1")

scenario("comfort_band", "comfort_band_contradiction",
         {"min_temperature": 19.0, "max_temperature": 22.0, "comfort_temp_day": 24.0, "comfort_temp_night": 20.0},
         one, None, {"comfort_temp_day": 21.0}, live_cfg=True)
scenario("valve_target", "valve_target_above_comfort",
         {"mixing_valve_mode": "smart_read", "mixing_valve_target": 35.0, "max_temperature": 22.0},
         one, None, {"mixing_valve_target": 0.0})


def one_solve(w):
    """A valve plant's solve takes ~20 s; each process solves once and replays it. The gate reads no plan."""
    real, seen = C._await_optimize, []

    async def cached(*a, **k):
        if not seen:
            seen.append(await real(*a, **k))
        return seen[0]
    C._await_optimize = cached


S["valve_target"]["device"] = one_solve


async def nsp(w):
    w.set("number.space", "40", "°C")


scenario("space_setpoint_unreadable", "space_setpoint_unreadable", {"space_setpoint_entity": "number.space"}, one,
         nsp, {"space_setpoint_entity": ""})


async def currency_bad(w):
    w.prices(unit="EUR/kWh")
    await w.cycle()


async def currency_ok(w):
    w.prices(unit="SEK/kWh")
    w.prices("sensor.other", "SEK/kWh")


scenario("price_currency", "price_currency", {}, currency_bad, currency_ok, {"price_entity": "sensor.other"})


async def unit_bad(w):
    w.prices(unit="SEK/therm")
    await w.cycle()


scenario("price_unit", "price_unit_price", {}, unit_bad, currency_ok, {"price_entity": "sensor.other"})


# -- pump duty --------------------------------------------------------------
async def fault(w):
    w.mode("Heating + DHW")
    w.set("number.dhw", "50", min=40, max=70, step=1)
    w.set("binary_sensor.fault", "on")
    await w.cycle()
    w.later(minutes=11)
    w.prices()
    await w.cycle()


async def fault_gone(w):
    w.set("binary_sensor.fault", "off")


scenario("pump_fault_hold", "pump_fault_hold",
         {**DUTY, "heat_pump_fault_entity": "binary_sensor.fault", "fault_hold": True}, fault, fault_gone,
         {"fault_hold": False})


async def cooling_asked(w):
    w.mode("Cooling")
    w.set("number.dhw", "50", min=40, max=70, step=1)
    await w.cycle()
    SH.note_cooling(PA.state_for(w.c), w.c.arbiter_inputs(), w.c._pump_signals, asks_heat=True)


async def heating(w):
    w.mode("Heating + DHW")


scenario("pump_mode_cooling", "pump_mode_cooling", {**DUTY}, cooling_asked, heating,
         {"pump_duty_mode": "off"})


async def cooling_kept(w):
    w.mode("Cooling")
    w.set("number.dhw", "50", min=40, max=70, step=1)
    await w.cycle()
    w.later(minutes=2)
    w.prices()
    await w.cycle()


scenario("pump_mode_cooling_kept", "pump_mode_cooling_kept", {**DUTY, "no_cooling_circuit": True}, cooling_kept,
         heating, {"no_cooling_circuit": False})


async def ignored(w):
    w.mode("Heating + DHW")
    w.set("number.dhw", "42", min=40, max=70, step=1)
    for _ in range(4):
        await w.cycle()
        w.later(minutes=1)
        if w.registry("pump_write_ignored"):
            break


async def holds(w):
    """The device now holds every value written to it, as a pump does."""
    real = w.h.services.async_call

    async def device(domain, service, data=None, **kw):
        st = w.h.states.get((data or {}).get("entity_id"))
        if st is not None and service in ("select_option", "set_value"):
            st.state = str(data.get("option", data.get("value")))
        return await real(domain, service, data, **kw)
    w.h.services.async_call = device


async def held_later(w):
    for _ in range(3):
        w.later(minutes=6)
        w.prices()
        await w.cycle()


scenario("pump_write_ignored", "pump_write_ignored", {**DUTY}, ignored, holds, {"pump_duty_mode": "off"})
S["pump_write_ignored"]["after"] = held_later


# The three arbiter notices have no option fix that removes their cause (the mode or the entity's value stays).
for _n in ("pump_mode_cooling", "pump_mode_cooling_kept", "pump_write_ignored"):
    S[_n]["optfix"] = None

GROUPS = {
    "price1": [n for n in S if n.startswith("price_entity") or n in ("price_raw", "price_http_status")],
    "price2": ["price_no_prices", "price_no_homes", "price_network"],
    "currency": ["price_currency", "price_unit"],
    "pump1": ["pump_mode_cool", "pump_mode_heat", "pump_mode_dhw"],
    "pump2": ["pump_mode_cooldhw", "pump_mode_heatdhw"],
    "dhw1": ["off_step", "overdue_hot_at_first_read", "overdue_cold_after_reload", "mode_blocked"],
    "dhw2": ["unreachable", "unverified", "write_failed"],
    "solver": ["cop_degradation", "solve_failures", "solve_worker_fallback", "floor_return_silent", "floor_return_implausible"],
    "config1": ["lower_floor_modelled", "grid_fee_magnitude", "grid_fee_sign", "comfort_band"],
    "config2": ["space_setpoint_unreadable"],
    "valve": ["valve_target"],
    "duty": ["pump_fault_hold", "pump_mode_cooling", "pump_mode_cooling_kept", "pump_write_ignored"],
}
assert sorted(n for g in GROUPS.values() for n in g) == sorted(S), "a scenario is in no group"


# -- perturbation: every healthy path clears unconditionally ----------------
def patch_gates():
    K = C.HeatPumpOptimizerCoordinator

    def wrap(owner, attr, before):
        real = getattr(owner, attr)
        if asyncio.iscoroutinefunction(real):
            async def f(self, *a, **k):
                before(self)
                return await real(self, *a, **k)
        else:
            def f(self, *a, **k):
                before(self)
                return real(self, *a, **k)
        setattr(owner, attr, f)

    wrap(K, "_tibber_fetch_recovered", lambda s: ISS.clear_issue(s.hass, "price_feed_stale"))
    wrap(K, "_check_pump_mode_expired", lambda s: setattr(
        s, "_pump_mode_expired_notice", s._pump_signals.mode_source != "expired"))
    real_check = L.OffStepNotice.check

    def check(self, *a):
        if self.signature is None:
            self.signature = ("force",)
        return real_check(self, *a)
    L.OffStepNotice.check = check
    G = L.LegionellaGuard
    wrap(G, "check_overdue", lambda s: setattr(s, "overdue_notice", -1))
    real_block = G.check_mode_block

    def block(self, b):
        self.mode_block_notice = -1
        return real_block(self, b)
    G.check_mode_block = block
    real_drive = G._drive_switch

    async def drive(self, on):
        self.write_failed_notice = None
        return await real_drive(self, on)
    G._drive_switch = drive
    real_note = SH.note_cooling

    def note(held, inp, signals, asks_heat=False):
        if SH.cooling_mode(inp, signals) is None:
            held.cooling_asked, held.return_unheld = True, True
        return real_note(held, inp, signals, asks_heat)
    SH.note_cooling = note
    real_hold = PA.hold

    def hold(coord, now):
        real_hold(coord, now)
        if not PA.state_for(coord).retry and not PA.state_for(coord).misses:
            ISS.clear_issue(coord.hass, PA.ISSUE_IGNORED)
    PA.hold = hold
    real_arbitrate = PA._arbitrate

    async def arbitrate(coord, *a, **k):
        if not PA._controls(a[1]):
            ISS.clear_issue(coord.hass, PA.ISSUE_IGNORED)
        return await real_arbitrate(coord, *a, **k)
    PA._arbitrate = arbitrate


async def arm(name, which):
    spec = S[name]
    storage._DISK.clear()
    _REPLY.update(status=200, payload=tibber_payload(), **{"raise": None})
    C._WORKER_FALLBACK_CAUSES.clear()
    eid = f"{name}_{which}"
    if spec["pre"]:
        spec["pre"](eid)
    w = World(eid, spec["data"])
    if spec.get("device"):
        spec["device"](w)
    await w.setup()
    await w.cycle()
    await spec["raiser"](w)
    raised = w.registry(spec["iid"])
    if not raised:
        return None
    kwargs = raised[0][2]
    if spec.get("key") and kwargs.get("translation_key") != spec["key"]:
        return ("wrongkey", kwargs.get("translation_key"))
    persistent = bool(kwargs.get("is_persistent", False))
    fix = dict(spec["optfix"] or {})
    if fix.get("dhw_legionella_temperature") == "ABOVE":
        fix["dhw_legionella_temperature"] = float(kwargs["translation_placeholders"]["above"])
    if which == "optfix":
        if spec["recover"] in (dis_ok, currency_ok, nothing) or name.startswith(("price_", "grid_")):
            await spec["recover"](w)
        if name == "unverified":
            await hot(w)
        await w.reload(**fix)
    else:
        if which == "live" and spec["live_cfg"]:
            w.publish(**fix)
        if spec["recover"]:
            await spec["recover"](w)
        if which == "reload":
            await w.reload(optimization_interval=16)
    w.later(minutes=1)
    if name.startswith("price_") and name != "price_unit":
        pass
    else:
        w.prices(unit="SEK/kWh" if name.startswith("price_") else None)
    await w.cycle(2)
    if spec.get("after") and not (which == "optfix"):
        await spec["after"](w)
        await w.cycle()
    return (not w.registry(spec["iid"]), persistent)


def run(name):
    spec, out = S[name], {}
    for which in ("live", "reload", "optfix"):
        if which == "live" and spec["recover"] is None and not spec["live_cfg"]:
            continue
        if which == "reload" and (spec["recover"] is None or name == "unverified"):
            continue
        if which == "optfix" and spec["optfix"] is None:
            continue
        try:
            out[which] = asyncio.run(arm(name, which))
        except Exception as err:  # reported, never swallowed
            out[which] = ("error", f"{type(err).__name__}: {err} @ {traceback.extract_tb(err.__traceback__)[-1][:3]}")
    return name, out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--clear"]
    PM._tibber_post = fake_post
    C.async_get_clientsession = lambda hass: object()  # the stub has no HTTP session; the reply is fake_post's
    if "--clear" in sys.argv:
        patch_gates()
    names = [n for a in args for n in GROUPS.get(a, [a])] or list(S)
    t0 = time.time()
    with multiprocessing.get_context("fork").Pool(4, maxtasksperchild=1) as pool:
        results = []
        for name, out in pool.imap_unordered(run, names, chunksize=1):
            print(f"done {name} {time.time() - t0:.0f}s", file=sys.stderr, flush=True)
            results.append((name, out))
        results.sort(key=lambda r: names.index(r[0]))
    left = 0
    for name, out in results:
        cells, persistent = [], "?"
        for which in ("live", "reload", "optfix"):
            v = out.get(which, "n/a")
            if v == "n/a":
                cells.append(f"{which}=n/a")
            elif v is None:
                cells.append(f"{which}=NOT_RAISED")
            elif v[0] in ("error", "wrongkey"):
                cells.append(f"{which}={v[0]}({v[1]})")
            else:
                persistent = v[1]
                cells.append(f"{which}_cleared={'yes' if v[0] else 'no'}")
                left += not v[0]
        print(f"RESULT {name}[{S[name]['iid']}] persistent={persistent} " + " ".join(cells) + " state")
    print(f"RESULT notices_left={left} count")
