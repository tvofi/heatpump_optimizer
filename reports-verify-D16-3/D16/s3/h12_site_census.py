"""D16.M5 and D16.M6 evidence, beside the operation read: every site enumerate.py d16-writes prints, driven through the
whole write half (not the arbiter's pass alone) in each of the 14 states. Phases per state: healthy, every service
refusing, every written entity unavailable, the price and weather sources gone, healthy again, then Off.
Metrics: cells_run, printed cells whose site ran in its state; latched_after, holds still active after the healthy
passes that end the drive; not_back, written entities off their first reading after Off.
Key: log_held's own answer per (site, key), and each entity's delivered state.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, previous tag v12.0.0, Linux x86_64 4-vCPU cloud box. From the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h12_site_census.py [--perturb] [--list]
Hooks heatpump_optimizer.log_latch:log_held as each module imports it, and hass.services.async_call.
latched_after counts holds that stay by design of this drive or of the site: see DESIGNED.
Expected: cells_run=1003, sites_run=73, latched_after=0, designed>0, not_back=0, drives_failed=0; exact. --perturb: not_back>0.
Perturbation, in memory: a restore that failed is not tried again (off_restore.async_cycle does nothing): not_back>0."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collections, json, subprocess
import h10_upgrade as h10
from rig import *
from cells import TABLE, MAX_KW, set_plan
from homeassistant.helpers import storage
from dataclasses import replace
from unittest import mock
from homeassistant.exceptions import UnsupportedStorageVersionError
from heatpump_optimizer import assistant_flow, boost, coordinator as cm, log_latch, price_model, pv_forecast, supply_hold

RUN8 = "s" * 8


class SimpleProxy:
    """``own`` with some attributes replaced."""

    def __init__(self, own, **over):
        self.__dict__.update(over)
        self._own = own

    def __getattr__(self, name):
        return getattr(self._own, name)


STATES = (*TABLE, "boost-partial", "disinfection", "baseline", "restart", "upgrade", "unavailable", "observe", "off")
#: held on purpose at the end: the malformed-location warning has no clearing call and gates nothing; an entity declared
#: an indoor set-point that cannot hold a room temperature waits for a person to correct its unit, as its warning asks
DESIGNED = ("solar_location", "space_target_flow_declared:number.water_set")
RAN, LATCH, NOW, QUAL = set(), {}, {"state": None}, collections.defaultdict(set)
ENTITIES = (*WRITTEN.values(), *NIGHT, "mqtt:ecl110/displace/set", "mqtt:ecl110/command")
#: the write sites whose call runs on another line than the reference the enumerator prints
ALIAS = {"coordinator.py:2488": "disinfection.py:DisinfectionSwitch._write"}
WRITES = set()
ROOT = "custom_components/heatpump_optimizer/"
if "--perturb" in sys.argv:
    async def _nothing(*a, **k):
        return 0
    off_restore.async_cycle = _nothing


def site(frame):
    while frame is not None and "/heatpump_optimizer/" not in frame.f_code.co_filename:
        frame = frame.f_back
    if frame is None:
        return None
    name = frame.f_code.co_qualname.split(".<locals>")[0]  # a lambda is its function's
    QUAL[f"{os.path.basename(frame.f_code.co_filename)}:{name}"].add(NOW["state"])
    return f"{ROOT}{os.path.basename(frame.f_code.co_filename)}:{frame.f_lineno}"


_real = log_latch.log_held


def recorded(owner, key, active, *a, **k):
    where = site(sys._getframe(1))
    RAN.add((where, NOW["state"]))
    LATCH[key] = (bool(active), where)
    return _real(owner, key, active, *a, **k)


for _n, _m in list(sys.modules.items()):
    if _n.rpartition(".")[0].endswith("heatpump_optimizer") and getattr(_m, "log_held", None) is _real:
        _m.log_held = recorded


def device(hass):
    hass.refuse, real = False, hass.services.async_call

    async def call(domain, service, data=None, **kw):
        WRITES.add((site(sys._getframe(1)), NOW["state"]))
        if hass.refuse:
            raise RuntimeError("refused")
        return await real(domain, service, data, **kw)
    hass.services.async_call = call


async def half(c, hass, state, minute):
    """The cycle's write half on the state's plan, a boost or a disinfection laid over it."""
    dt_util.freeze(T0 + timedelta(minutes=minute))
    set_plan(c, state if state in TABLE else "partial", late=state == "baseline")
    if state == "baseline":
        c._optimization_result.timestamps = c._optimization_result.timestamps
    c._current_action.update(displace_value=2.0 if minute % 2 else 1.0, valve_target=20.0 if minute % 2 else 21.0)
    P.learners_of(c).freq_map.recommend = lambda *_a, **_k: 45.0 if minute % 2 else 50.0
    c._freq_last_write = None
    if state == "boost-partial":
        boost.held_for(c).set("space", True, dt_util.now(), duration=timedelta(hours=1))
    if state == "disinfection":
        await c._legionella.disinfect.turn_on(dhw_blocked=False)
    await P._r11ar_cycle(c, minute, post=state != "disinfection")
    P._r11ar_settle(hass)


async def expect(coro, *kinds):
    """Await ``coro``, which may refuse with one of ``kinds``; anything else is a defect of this drive and raises."""
    try:
        return await coro
    except kinds:
        return None


async def sources(c, hass, broken):
    """The holds that gate no write of their own: prices, weather, solar, PV, the solve and its worker, the AI Task."""
    from heatpump_optimizer.optimizer import OptimizationResult  # noqa: F401 - the type _solve_landed takes
    entry, cfg, midnight = c.entry, dict(c.entry.data), T0.replace(hour=0, minute=0)
    s = hass.states.get("sensor.prices")
    rows = [{**r, "value": 0.5 if not broken else 9e9} for r in s.attributes["raw_today"]]
    parsed = await price_model.pull_prices(None, cfg, FakeState("0.5", attributes={"raw_today": rows}), "SEK", owner=c)
    tibber = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [
        {"total": 0.5, "startsAt": (midnight + timedelta(minutes=15 * k)).isoformat(), "currency": "SEK"} for k in range(96)], "tomorrow": []}}}]}}}
    with mock.patch.object(price_model, "_tibber_post", mock.AsyncMock(return_value=(200, tibber))):
        await price_model.pull_prices(None, {**cfg, "price_source": "tibber", "tibber_token": "x"}, owner=c)
    c._prices = [] if broken else (parsed[1] if parsed[0] == "ok" and parsed[1] else c._prices)
    c._price_series(8, midnight, 24)
    if broken and parsed[0] == "ok" or c._prices:
        c._price_series(8, midnight + timedelta(days=30), 24)  # no published row covers it
        c._price_series(8, midnight, 24)
    c._weather_forecast = [] if broken else [{"datetime": T0.isoformat(), "temperature": 1.0}]
    c._weather_series(8, midnight, 24)
    ctx = cm._ctx_of(c)
    own = ctx._config
    try:
        c._solar_forecast_source = lambda: cm.SOLAR_SOURCE_OPEN_METEO
        c._ctx = replace(ctx, _config=SimpleProxy(own, solar_location={"latitude": "north" if broken else 59.0, "longitude": 18.0}))
        with mock.patch.object(cm.OpenMeteoSolar, "async_refresh", mock.AsyncMock()):
            await c._fetch_solar_forecast()
    finally:
        c._ctx = ctx
        del c._solar_forecast_source
    hass.states.set("sensor.pv", FakeState("unavailable" if broken else "1", attributes={} if broken else {"detailedForecast": [
        {"period_start": (midnight + timedelta(minutes=30 * k)).isoformat(), "pv_estimate": 1.0} for k in range(96)]}))
    pv_forecast.read_forecast(c, lambda: P._r11ar_Reader(hass, cfg), ("sensor.pv",), midnight, 8, 24)
    if broken:
        cm._note_solve_failure(c, RuntimeError("the solve failed"))
    else:
        with mock.patch.object(type(c), "_file_lead_predictions", lambda *a: None):
            c._solve_landed(c._optimization_result or plan_of(RUN8, c), dt_util.now())
    late = mock.AsyncMock(side_effect=cm.ProcessWorkerTimeout("late")) if broken else mock.AsyncMock(return_value=1)
    with mock.patch.object(cm, "_await_process", late):
        await expect(cm._await_off_loop(hass, plan_of), cm.ProcessWorkerTimeout)
        await expect(cm._await_optimize(hass, None, None), cm.UpdateFailed)
    with mock.patch.object(assistant_flow, "ai_task_available", lambda _h: True), \
            mock.patch.object(assistant_flow.assistant, "suggest_structure", lambda _k: {}):
        await expect(assistant_flow.async_answer_from_ai_task(hass, "ai_task.a", "x", ()),
                     assistant_flow.AssistantTransportError, RuntimeError)

    async def replayed():
        if broken:
            raise RuntimeError("refused")
    await log_latch.async_call_held(c, "census", "%s", replayed)


async def modes(c, hass, broken):
    """The mode's return from cooling on an install with no cooling circuit (pump_mode.write_mode)."""
    s = hass.states.get("select.pump_mode")
    keep, s.state = s.state, "Cooling"
    if c._mode != MODE_OFF:
        c.entry.data["no_cooling_circuit"] = True
        held = pump_arbiter.state_for(c)
        inp = replace(c.arbiter_inputs(), config={**c.entry.data, "no_cooling_circuit": True})
        held.cooling_returned = None
        hass.refuse = broken
        await supply_hold.return_heating(c.entry, held, inp, dt_util.now())
        P._r11ar_settle(hass)
        held.cooling_returned = None
    s.state = keep


async def stores(c, hass):
    """A store that cannot be read, saved or migrated, then one that can."""
    from heatpump_optimizer import store
    key = f"census_{next(IDS)}"

    async def fails(self, *_a):
        raise OSError("the disk does not answer")
    for load, version in ((fails, None), (storage.Store.async_load, 9), (storage.Store.async_load, 1)):
        made = store.QuarantiningStore(hass, 1, key)
        if version:
            storage._DISK[key], storage._VERSIONS[key] = "{}", version
        with mock.patch.object(storage.Store, "async_load", load):
            await expect(made.async_load(), OSError, NotImplementedError, UnsupportedStorageVersionError)
        await store.save_held(hass, "census", lambda: made.async_save({}))
    with mock.patch.object(storage.Store, "async_save", fails):
        await store.save_held(hass, "census", lambda: made.async_save({}))
    await store.save_held(hass, "census", lambda: made.async_save({}))


async def disinfect_record(c, hass):
    """An owned switch that will not read back off, one that reads off by itself, and one gone past the grace."""
    dis, sw = c._legionella.disinfect, hass.states.get("switch.dis")
    kept, keep_now = (list(dis.owned), list(dis.lost), sw.state), dt_util.now()
    reader = lambda: P._r11ar_Reader(hass, {**c.entry.data})
    dis.owned, sw.state = ["switch.dis"], "on"
    dis.observe(reader())
    with mock.patch.object(dis, "_service", mock.AsyncMock()):  # taken, and nothing changes
        await dis.release(dt_util.now())
    refused = mock.AsyncMock(side_effect=RuntimeError("refused"))
    dis.owned = ["switch.dis"]
    with mock.patch.object(dis, "_service", refused):
        await dis.release(dt_util.now())

    async def obeys(*_a, **_k):
        sw.state = "off"
    with mock.patch.object(dis, "_service", obeys):
        await dis.release(dt_util.now())
    dis.owned, sw.state = ["switch.dis"], "off"
    dis.observe(reader())
    await dis.release(dt_util.now())
    dis.owned = ["switch.gone"]
    dis.observe(reader())
    await dis.release(keep_now)
    await dis.release(keep_now + timedelta(hours=2))
    dis.owned, dis.lost, sw.state = kept
    dis.observe(reader())


async def stopping(c, hass, how):
    """Home Assistant's stop with a before-stop hook that raises, or one that never ends; a release that raises."""
    async def raises(*_a):
        raise RuntimeError("refused")

    async def hangs(*_a):
        await asyncio.sleep(30)
    keep = dict(off_restore._BEFORE_STOP)
    held = await off_restore._armed_record(hass, c.entry)
    off_restore._BEFORE_STOP = {"census": raises if how == "raises" else hangs}
    now = asyncio.get_running_loop().time()
    try:
        await off_restore._run_before_stop(hass, c.entry, dict(c.entry.data), held, now + 0.05)
    finally:
        off_restore._BEFORE_STOP = keep
    with mock.patch.dict(off_restore._RELEASES, {"census": raises}):
        held.armed["census"] = None
        await off_restore._restore_key(hass, c.entry, dict(c.entry.data), held, "census", "census")
    held.armed.pop("census", None)
    for key in ("off_restore_census", "off_restore_before_stop_census", "off_restore_before_stop_timeout", "disinfection_write:switch.gone"):
        LATCH.pop(key, None)  # the drive's own keys, and a stop's, which ends the process


async def drive(state, night, persistent, old, indoor=False):
    NOW["state"] = None
    LATCH.clear()
    cfg = {"pump_duty_mode": state if state in ("observe", "off") else "control", "frost_hold": False, "heat_pump_max_power": MAX_KW}
    if persistent:
        cfg.update(heat_curve_target_kind="persistent", heat_curve_persistent_min_dwell_minutes=15)
    if indoor:
        cfg["space_setpoint_unit"] = "indoor"
    hass, entry = plant(night, **cfg)
    base = read(hass, ENTITIES)
    if state == "min-cold-tank":
        hass.states.get("sensor.dhw").state = "20.0"
    if state == "upgrade":
        rec = old[f"{night}|s"]
        storage._DISK.update(rec["disk"])
        storage._VERSIONS.update(rec["versions"])
        base = rec["base"]
        for e, v in rec["held"].items():
            hass.states.get(e).state = v
        entry = FakeEntry(data=dict(entry.data), entry_id=rec["id"])
    if state not in ("restart", "upgrade"):  # those two start on a store a run left; the rest on one unusable value
        storage._DISK[f"heatpump_optimizer_{entry.entry_id}_off_restore"] = '{"armed": {"census": "warm"}}'
    device(hass)
    if state == "restart":
        await ha_setup_entry(integ, hass, entry)
        P._r11ar_settle(hass)
        await half(entry.runtime_data, hass, "partial", 1)
        entry = FakeEntry(data=dict(entry.data), entry_id=entry.entry_id)
    NOW["state"] = state
    await ha_setup_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    c = entry.runtime_data
    await c._legionella.async_load()
    minute = 2
    for phase in ("healthy", "refuse", "gone", "healthy"):
        hass.refuse = phase == "refuse"
        kept = read(hass, ENTITIES)
        if phase == "gone" or (state == "unavailable" and phase == "refuse"):
            for e in ENTITIES:
                hass.states.get(e).state = "unavailable"
        await sources(c, hass, phase == "gone")
        if phase in ("refuse", "healthy"):
            await modes(c, hass, phase == "refuse")
            await stores(c, hass)
            hass.refuse = False
            await disinfect_record(c, hass)
            hass.refuse = phase == "refuse"
            await stopping(c, hass, "raises" if phase == "refuse" else "hangs")
        for _ in range(6 if phase != "healthy" else 20):
            minute += 1
            await half(c, hass, state, minute)
        for e in ENTITIES:
            if hass.states.get(e).state == "unavailable":
                hass.states.get(e).state = kept[e]
    c._legionella.disinfect.end_boost()
    boost.held_for(c).set("space", False, dt_util.now())
    LATCH.pop("off_restore_unusable_census", None)  # said once a load; the value is dropped, so nothing waits on it
    latched = {k: v[1] for k, v in LATCH.items() if v[0]}
    hass.refuse = True  # the restore is refused, then taken
    await c.async_set_mode(MODE_OFF, refresh=False)
    P._r11ar_settle(hass)
    await P._r11ar_cycle(c, minute + 1, post=True)
    hass.refuse = False
    for m in range(2, 8):
        await P._r11ar_cycle(c, minute + m, post=True)
        P._r11ar_settle(hass)
    now = read(hass, ENTITIES)
    return latched, [(e, base[e], now[e]) for e in ENTITIES if norm(now[e]) != norm(base[e])]


if __name__ == "__main__":
    t = clocks()
    old = h10.old_release()
    latched, left, errors = collections.Counter(), [], []
    for state in STATES:
        for night, persistent, indoor in (("switch", False, False), ("modbus", True, False), ("switch", False, True)):
            try:
                held, bad = run(drive(state, night, persistent, old, indoor))
            except Exception as err:  # noqa: BLE001 - a drive that raises is reported, never skipped
                errors.append((state, night, indoor, repr(err)[:300]))
                continue
            latched.update(f"{k} at {v}" for k, v in held.items())
            left += [(state, night, indoor, *b) for b in bad]
    printed = subprocess.run([sys.executable, "-I", "tools/audit/enumerate.py", "d16-writes", "--cells"], capture_output=True, text=True,
                             check=True).stdout.splitlines()

    def ran(cell):
        kind, where, name = cell.split()[:3]
        state = cell.rsplit("| ", 1)[1]
        if kind == "hold":
            return (where, state) in RAN
        base = where.replace(ROOT, "")
        writes_at = {s_ for w, s_ in WRITES if w and w.startswith(where.rsplit(":", 1)[0])}
        return (where, state) in WRITES or (state in QUAL[ALIAS.get(base, f"{base.split(':')[0]}:{name}")]
                                            and (base in ALIAS or state in writes_at))
    done = [c_ for c_ in printed if ran(c_)]
    sites, all_sites = {c_.split()[1] for c_ in done}, {c_.split()[1]: c_.split(" | ")[0] for c_ in printed}
    print("   errors:", errors)
    print("   latched after recovery:", dict(latched))
    print("   not back:", left)
    print("   sites never run:", sorted(v.replace(ROOT, "") for k, v in all_sites.items() if k not in sites))
    if "--list" in sys.argv:
        print("\n".join("CELL " + c_ for c_ in done))
    print(f"RESULT cells_run={len(done)} of {len(printed)}")
    print(f"RESULT sites_run={len(sites)} of {len(all_sites)}")
    print(f"RESULT latched_after={sum(v for k, v in latched.items() if k.split(' at ')[0] not in DESIGNED)} holds")
    print(f"RESULT designed={sum(v for k, v in latched.items() if k.split(' at ')[0] in DESIGNED)} holds")
    print(f"RESULT not_back={len(left)} entities")
    print(f"RESULT drives_failed={len(errors)} drives")
    tail(t)
