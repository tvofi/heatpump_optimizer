"""D6-s10 s0: sentence-level claims of /root/work/s0.txt."""
import asyncio, importlib.util, json, logging
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import probelib
from probelib import check
from harness import FakeEntry, FakeHass, FakeState
from custom_components.heatpump_optimizer import (
    accuracy, assistant, assistant_flow, comfort_band as cb, config_flow as cf, const as c, coordinator as co,
    debugger, dhw_planner as pl, dhw_schedule as ds, disinfection, duty_switch, external_heat as eh, inputs,
    off_restore, open_meteo, optimizer as opt, presets, price_model, pump_arbiter as pa, pump_signals,
    quiet_windows, scenario_offer, services, snapshots, tank_memory, thermal_model as tm, topology,
    zone_answers as za, zone_flow as zf, zone_solver as zs,
)

run = asyncio.run
NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
ROOT = Path(c.__file__).parent
S = json.loads((ROOT / "strings.json").read_text())


def _earlier(name):
    n = len(probelib.CHECKS)
    spec = importlib.util.spec_from_file_location("s0_" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    found = {(u, f): fn for u, f, _k, fn in probelib.CHECKS[n:]}
    del probelib.CHECKS[n:]
    return mod, found


B1, F1 = _earlier("b1")
B2, F2 = _earlier("b2")


def R(uid, found, path, *facts):
    for fact in facts:
        check(uid, fact, found[(path, fact)])


def T(key):
    return "translations/fi.json#" + key


def logs(module, fn):
    seen = []

    class H(logging.Handler):
        def emit(self, rec):
            seen.append(rec.getMessage())

    log = logging.getLogger(module.__name__)
    h, level = H(), log.level
    log.addHandler(h)
    log.setLevel(logging.DEBUG)
    off = logging.root.manager.disable
    logging.disable(logging.NOTSET)
    try:
        value = fn()
    finally:
        logging.disable(off)
        log.removeHandler(h)
        log.setLevel(level)
    return value, seen


def keys(schema):
    out = {}
    for m, w in schema.schema.items():
        inner = cf._section_inner(w)
        out.update(keys(inner) if inner is not None else {str(m.schema): (m, w)})
    return out


# ---------------- coordinator logs -------------------------------------------
def refit(scale):
    async def nothing():
        pass

    coord = NS(_learned=NS(house_heat_loss_scale=1.0, payload=lambda: {}, async_save=nothing),
               _async_save_accuracy=nothing, async_request_refresh=nothing)
    coord._apply_learner_payloads = lambda p: setattr(coord._learned, "house_heat_loss_scale", p["thermal_learning"]["house_heat_loss_scale"])
    saved = co._restored_stores, co.model_restart_advice
    co._restored_stores = lambda x: ()
    co.model_restart_advice = lambda x: {"refit": None if scale is None else {"scale": scale}}
    try:
        done, seen = logs(co, lambda: run(co.async_adopt_heat_loss_refit(coord)))
    finally:
        co._restored_stores, co.model_restart_advice = saved
    return done, seen, coord._learned.house_heat_loss_scale


U = "coordinator.py#563656344f"
check(U, "accepted refit restarts the scale and logs old -> new",
      lambda: (lambda d, s, v: d and v == 1.2 and any("1.000 -> 1.200" in m for m in s))(*refit(1.2)))
check(U, "advertised refit band lies in 7-10 %", lambda: 7 <= accuracy.REFIT_BAND_PERCENT <= 10, kind="value")

U = "coordinator.py#7bd2ff3407"


def advice(alarmed, days):
    ring = snapshots.SnapshotRing()
    ring.alarmed = alarmed
    rows = [accuracy.AccuracySample(when=NOW + timedelta(minutes=15 * i), predicted_temp=21.0, actual_temp=20.9,
                                    outdoor_temp=0.0, interval_h=0.25) for i in range(int(days * 96))]
    r = co.restart_advice(ring, 1.0, tm.ThermalParameters.from_config({}), NS(samples=rows, evidence_since=None), 0.25)["refit"]
    return r is not None and r["scale"] is not None


check(U, "refit needs an active drift alarm and 3 settled days",
      lambda: advice(True, 4.0) and not advice(False, 4.0) and not advice(True, 2.0) and accuracy.REFIT_SETTLED_DAYS == 3.0)
check(U, "with none on offer: warning naming the days, nothing changed",
      lambda: (lambda d, s, v: not d and v == 1.0 and any("No heat-loss refit" in m and "3 settled days" in m for m in s))(*refit(None)))

U = "coordinator.py#c399bf3d9b"


def fallback():
    async def gone(*a):
        raise co.ProcessWorkerUnavailable("boom")

    async def executor(fn, *a):
        return fn(*a)

    hass = FakeHass()
    hass.async_add_executor_job = executor
    saved = co._await_process, co.optimize_in_process
    co._await_process, co.optimize_in_process = gone, lambda o, i: ("in-process", o, i)
    fn = next(v for v in vars(co).values() if callable(v) and getattr(v, "__doc__", None) and v.__doc__.startswith("Submit ``optimizer.optimize``"))
    try:
        got, seen = logs(co, lambda: run(fn(hass, "opt", "in")))
    finally:
        co._await_process, co.optimize_in_process = saved
    return got == ("in-process", "opt", "in") and any("worker unusable" in m and "boom" in m for m in seen)


check(U, "unusable worker: same solve runs in this process (executor thread), cause logged", fallback)

U = "coordinator.py#d4bcd29916"


def reauth():
    o = co.HeatPumpOptimizerCoordinator.__new__(co.HeatPumpOptimizerCoordinator)
    seen = []
    o._tibber_reauth_started, o.hass = False, None
    o.config_entry = NS(async_start_reauth=lambda h: seen.append(1))
    o._tibber_start_reauth()
    o._tibber_start_reauth()
    return len(seen) == 1


check(U, "refused token starts Home Assistant reauthentication, once", reauth)

U = "coordinator.py#a5173b7458"


def restore(healthy, bias):
    ring = snapshots.SnapshotRing()
    ring.take(NOW, learners={}, accuracy={"temperature_bias": bias}, healthy=healthy)
    coord = NS(_snapshot_ring=ring, _snapshot_store=NS())

    async def nothing():
        pass

    coord._snapshot_store.async_wait_for_read = nothing
    coord._apply_learner_payloads = lambda p: None
    coord.async_request_refresh = coord._async_save_accuracy = nothing
    coord._learned = NS(async_save=nothing)
    saved = co._restored_stores
    co._restored_stores = lambda x: ()
    try:
        return ring.undo_target() is not None, logs(co, lambda: run(co.HeatPumpOptimizerCoordinator.async_restore_learned_snapshot(coord)) if ring.undo_target() is None else True)
    finally:
        co._restored_stores = saved


check(U, "unhealthy or out-of-band snapshot does not qualify: False and warning",
      lambda: all((lambda q, r: not q and r[0] is False and any("No snapshot qualifies" in m for m in r[1]))(*restore(*a)) for a in ((False, 0.0), (True, 50.0))) and restore(True, 0.0)[0])

U = "debugger.py#305beb07ab"


def trace(cols):
    block = {"t0": NOW.isoformat(), "n": 1, "gap": "", "cols": cols}
    saved = debugger._block_span
    debugger._block_span = lambda b: (NOW, NOW, 1)
    try:
        return debugger.trace_summary([block])["arbiter"]
    finally:
        debugger._block_span = saved


check(U, "a trace with no arbiter cells says absent; with them present",
      lambda: trace({"x": []}) == "absent: no arbitration pass under Control on a flow set-point install" and trace({debugger.ARBITER_PREFIX + "a": []}) == "present")
check(U, "no pass record (indoor-unit install or never controlled) gives no arbiter cells",
      lambda: debugger.arbiter_cells(None) == {} and pa._pass_record(pa.ArbiterState(), B2.AI({}), "space", False, NOW) is None)

U = "disinfection.py#0dbcf4d47f"


def reverted(memo, on):
    cls = next(v for v in vars(disinfection).values() if isinstance(v, type) and "observe" in vars(v))
    o = cls.__new__(cls)
    o._config = {c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.d"}
    o.owned, o.lost, o.memo, o.reverted = ["switch.d"], [], memo, False
    reader = NS(read_bool=lambda *a, **k: NS(ok=True, flag=on, problem=None))
    _v, seen = logs(disinfection, lambda: o.observe(reader))
    return any("switched back off by the device" in m for m in seen), o.memo


check(U, "ON written then read off: warned and the ON memo dropped for retry",
      lambda: reverted(True, False) == (True, None) and reverted(True, True)[0] is False and reverted(None, False)[0] is False)

# ---------------- price / comfort --------------------------------------------


def token_kept():
    res, _e = B1.reconf(c.PRICE_SOURCE_TIBBER, tibber_token="secret")
    marker = keys(res["data_schema"])["tibber_token"][0]
    suggested = (marker.description or {}).get("suggested_value")
    kept = suggested == "secret" or (callable(getattr(marker, "default", None)) and marker.default() == "secret")
    return kept


check(T("6cde165c5b"), "reconfigure offers the stored token back unchanged", token_kept)
_rows = lambda *ks: price_model.prices_from_entity_attributes({k: [{"start": NOW.isoformat(), "value": 1.0}] for k in ks})
check(T("ff1082ee2c"), "the price entity's today and tomorrow series are both read",
      lambda: len(_rows("raw_today")) == 1 and len(_rows("raw_today", "raw_tomorrow")) == 2)

N = "C/temperature/dd/night_min_offset"
R(T("bd47d37e44"), F1, N, "night floor is min minus offset", "zero offset keeps minimum at night")
R(T("bd93f01db8"), F1, N, "night floor is min minus offset")
R(T("bd93f01db8"), F1, "C/temperature/dd/comfort_temp_night", "night target used outside the day window")
check(T("ae38e8f672"), "max temperature is the plan's upper bound day and night",
      lambda: all(B1.oc(max_temperature=24.0).get_temp_bounds(h)[1] == 24.0 for h in (2.0, 12.0)))


def breach(air, comfort_band=2.0):
    p = tm.ThermalParameters.from_config({})
    a = np.full((1, 1, 4), air)
    com = tuple(np.full((1, 4), v) for v in (21.0, 19.0, 23.0, comfort_band))
    return zs.comfort_terms(a, com, zs.zone_table(p), 5.0, (opt._COMFORT_FLOOR_L1, opt._COMFORT_PULL))


check(T("f68699f1af"), "1 K over max costs less than 1 K under min, and is finite (a soft bound)",
      lambda: 0 < float(breach(24.0)[0][0]) < float(breach(18.0)[0][0]) < float("inf"))


def free_heat(sun=900.0):
    m = tm.ThermalModel(tm.ThermalParameters.from_config({}))
    s = tm.ThermalState()
    s.room_temperature = s.upper_floor_temperature = 22.9
    s.slab_temperature = 23.0
    for _ in range(32):
        s = m.simulate_step(s, 0.0, 20.0, solar_radiation=sun)
    return s.room_temperature > B1.oc(max_temperature=23.0).max_temp


check(T("45179cba26"), "with zero electric power, sun (and only sun) lifts the room above max", lambda: free_heat() and not free_heat(0.0))
check(T("7531a92321"), "day target applies inside the waking hours",
      lambda: B1.oc(day_start_hour=7, day_end_hour=22, comfort_temp_day=21.5, comfort_temp_night=18.0).get_comfort_temp(12.0) == 21.5)
R(T("187e948fe9"), F1, "C/temperature/dd/comfort_temp_night", "night target used outside the day window")

# ---------------- building ----------------------------------------------------


def D(**k):
    return presets.derive(presets.BuildingPreset(**k))


def foundation():
    base, crawl, cellar = (D(foundation=f, structure=presets.STRUCTURE_TIMBER_SLAB) for f in ("none", "crawlspace", "heated_basement"))
    k = "house_heat_loss_coefficient"
    mass = lambda d: d["house_thermal_mass"] + d["slab_thermal_mass"]
    return crawl[k] > base[k] and cellar[k] > base[k] and mass(cellar) > mass(base)


check(T("65edde0710"), "crawl space adds loss; heated basement adds loss and mass", foundation)
R(T("59674f3329"), F1, "C/building_describe/dd/upper_floor_emitter", "one zone: upper emitter has no effect")
check(T("59674f3329"), "one zone: the lower floor answer changes the model", lambda: D(lower_emitter="floor") != D(lower_emitter="radiators"))


def cop_units():
    p = tm.ThermalParameters.from_config({c.CONF_HEAT_PUMP_COP_NOMINAL: 3.5})
    m = tm.ThermalModel(p)
    normal = m.compute_cop(p.cop_outdoor_reference if hasattr(p, "cop_outdoor_reference") else 7.0)
    return abs(normal - 3.5) < 1e-9 and abs(float(tm.power_for_heat_kw(p, normal, 7.0)) - 2.0) < 1e-6


check(T("47cc6a3988"), "heat = electric power x COP, and COP at normal outdoor is the nominal", cop_units)


def max_input():
    m = tm.ThermalModel(tm.ThermalParameters.from_config({c.CONF_HEAT_PUMP_MAX_POWER: 3.0, c.CONF_HEAT_PUMP_COP_NOMINAL: 3.0}))
    p = m.params
    return p.max_electrical_power == 3.0 and float(tm.power_for_heat_kw(p, 3.0, 9.0)) == 3.0


check(T("6defa4543c"), "max power is electrical: 3 kW gives 9 kW heat at COP 3", max_input)


def mass_per_m2():
    return (abs(D(structure=presets.STRUCTURE_TIMBER_SLAB, heated_area_m2=100.0)["house_thermal_mass"] / 100 - 0.02) < 0.003
            and D(structure=presets.STRUCTURE_MASONRY, heated_area_m2=100.0)["house_thermal_mass"] / 100 >= 0.05)


check(T("116bcde5a4"), "light store 0.02 kWh/C per m2 timber, >=0.05 masonry", mass_per_m2)


def slab_separate():
    a, b = (tm.ThermalParameters.from_config({c.CONF_HOUSE_THERMAL_MASS: 2.0, c.CONF_SLAB_THERMAL_MASS: s}) for s in (3.0, 12.0))
    return a.room_thermal_mass == b.room_thermal_mass == 2.0 and a.slab_thermal_mass != b.slab_thermal_mass and D()["slab_thermal_mass"] > D()["house_thermal_mass"]


check(T("4c44934c0e"), "heavy floor is its own store beside the house mass", slab_separate)


def loss(u, indoor_minus_out):
    m = tm.ThermalModel(tm.ThermalParameters.from_config({c.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: u, c.CONF_HOUSE_THERMAL_MASS: 1000.0, c.CONF_SLAB_HEAT_TRANSFER: 0.0}))
    s = tm.ThermalState()
    s.room_temperature = s.upper_floor_temperature = 20.0
    s.slab_temperature = 20.0
    n = m.simulate_step(s, 0.0, 20.0 - indoor_minus_out, dt_hours=0.25)
    return (s.room_temperature - n.room_temperature) * 1000.0 / 0.25


check(T("78747cc67e"), "loss is proportional to the indoor-outdoor difference", lambda: abs((loss(0.25, 20.0) - loss(0.25, 10.0)) - 2.5) < 0.05 and abs((loss(0.25, 30.0) - loss(0.25, 20.0)) - 2.5) < 0.05)
check(T("a1113f65fe"), "0.25 kW/C at 20 K is about 5 kW", lambda: abs(loss(0.25, 20.0) - 5.0) < 0.5)
R(T("5ee9f4c534"), F1, "C/thermal/dd/slab_thermal_mass", "radiator 100 m2 near 0.2 kWh/C", "heated slab 100 m2 near 10 kWh/C")


def from_store(ua):
    m = tm.ThermalModel(tm.ThermalParameters.from_config({c.CONF_SLAB_HEAT_TRANSFER: ua}))
    s = tm.ThermalState()
    s.slab_temperature, s.room_temperature, s.upper_floor_temperature = 30.0, 20.0, 20.0
    return m.simulate_step(s, 0.0, 10.0).room_temperature


check(T("3ab1ce7023"), "a higher transfer moves store heat to the room faster", lambda: from_store(1.5) > from_store(0.2))

# ---------------- zones -------------------------------------------------------


def split(two, frac):
    m = tm.ThermalModel(tm.ThermalParameters.from_config({c.CONF_TWO_ZONE_MODE: two, c.CONF_RADIATOR_POWER_FRACTION: frac, c.CONF_INTER_ZONE_TRANSFER: 0.0}))
    s = tm.ThermalState()
    return m.simulate_step(s, 3.0, 0.0), m.simulate_step(s, 0.0, 0.0)


check(T("06c4ddad7b.4"), "the fraction moves nothing on one zone, and does on two",
      lambda: split("off", 0.0)[0] == split("off", 1.0)[0] and split("on", 0.0)[0] != split("on", 1.0)[0])
check(T("776fd9633b"), "0: upper (radiator) floor gets nothing; 1: slab gets nothing",
      lambda: (lambda a, b: abs(a[0].upper_floor_temperature - a[1].upper_floor_temperature) < 1e-3 and a[0].slab_temperature > a[1].slab_temperature
               and abs(b[0].slab_temperature - b[1].slab_temperature) < 1e-3 and b[0].upper_floor_temperature > b[1].upper_floor_temperature)(split("on", 0.0), split("on", 1.0)))
R(T("021ed12da1"), F1, "C/zones/dd/two_zone", "on runs two-zone, off one zone despite zone fields")


class Flow:
    def __init__(self, data=None):
        self._data = dict(data or {})
        self._zone_rooms_widget = cf.selector.BooleanSelector()
        self.went = []

    def async_show_form(self, **k):
        return k

    async def async_step_zone_groups(self):
        self.went.append("editor")

    async def async_step_dhw(self):
        self.went.append("dhw")


def editor_opens(flag):
    f = Flow()
    run(zf.zones_submitted(f, {zf.FIELD_EDITOR: flag}))
    return f.went


check(T("2ac89d6604"), "ticking it opens the zone editor after the page", lambda: editor_opens(True) == ["editor"] and editor_opens(False) == ["dhw"])


def zone_cfg(names):
    house = tm.ThermalParameters.from_config({c.CONF_TWO_ZONE_MODE: "on"})
    return za.build_groups([za.ZoneAnswer(label=n) for n in names], {}, house)


def clear_all():
    f = Flow({c.CONF_TWO_ZONE_MODE: "on", c.CONF_ZONE_GROUPS: zone_cfg("abc")})
    e = zf._SetupEditor(f)
    run(e.groups(None))
    run(e.groups({zf.FIELD_PICK: zf.PICK_CLEAR}))
    p = tm.ThermalParameters.from_config(f._data)
    return c.CONF_ZONE_GROUPS not in f._data and p.two_zone_enabled and not p.nzone_active


check(T("31a0400ba4"), "removing all zones returns to the one/two-zone answer", clear_all)


def remove_one():
    f = Flow({c.CONF_ZONE_GROUPS: zone_cfg("abc")})
    e = zf._SetupEditor(f)
    run(e.groups(None))
    run(e.groups({zf.FIELD_PICK: "zone_2"}))
    e.group({zf.FIELD_REMOVE: True})
    run(e.groups({zf.FIELD_PICK: zf.PICK_DONE}))
    return [z.label for z in za.answers_of(f._data)] == ["a", "c"]


check(T("3404d083f2"), "a removed zone is absent from the saved zones", remove_one)

# ---------------- hot water ---------------------------------------------------


def floors(**cfg):
    p = tm.ThermalParameters.from_config({c.CONF_DHW_ENABLED: True, c.CONF_DHW_MIN_TEMP: 45.0, c.CONF_DHW_IDLE_MIN_TEMP: 30.0,
                                          c.CONF_DHW_SCHEDULE_ENABLED: True, c.CONF_DHW_WINDOWS: "06:00-08:00", **cfg})
    o = pl.DhwPlanner.__new__(pl.DhwPlanner)
    o.model = tm.ThermalModel(p)
    o.config = NS()
    hours = np.arange(96) * 0.25
    r = o._dhw_window_floors(p, [(6.0, 8.0)], hours, None, 0.25, 96, None)
    return r[5], hours


def at(h, **cfg):
    f, hours = floors(**cfg)
    return float(f[int(h * 4)])


check(T("c77866347e"), "outside the periods the required tank temperature drops", lambda: at(12.0) < at(7.0) and at(12.0) == 30.0)
check(T("ebea7cded3"), "inside a period the required temperature is the set one", lambda: at(7.0) == 45.0 and at(7.0, **{c.CONF_DHW_MIN_TEMP: 48.0}) == 48.0)
check(T("59d62a9bde"), "outside the periods the floor is this setting", lambda: at(12.0, **{c.CONF_DHW_IDLE_MIN_TEMP: 25.0}) == 25.0 and at(12.0) == 30.0)


def due(days):
    lg = __import__("custom_components.heatpump_optimizer.legionella", fromlist=["x"])
    cls = next(v for v in vars(lg).values() if isinstance(v, type) and "deadline" in vars(v))
    o = cls.__new__(cls)
    o.last_cycle, o.counted_from = NOW, None
    o._params = lambda: NS(dhw_legionella_interval_days=days)
    return o.deadline() - NOW


check(T("064a81d633"), "next disinfection is the set number of days after the last", lambda: due(7) == timedelta(days=7) and due(14) == timedelta(days=14))
R(T("002df150fd"), F1, "C/weather_sensitivity/dd/rain_heat_loss_multiplier", "1.0 makes rain irrelevant; >1 adds loss")

# ---------------- user sensors -------------------------------------------------


def restored(reason):
    calls = []
    hass = FakeHass({"switch.p": FakeState("on")})

    async def call(domain, service, data=None, **k):
        calls.append(service)
        hass.states.set("switch.p", FakeState("on" if service == "turn_on" else "off"))

    hass.services.async_call = call
    entry = FakeEntry(data={}, options={})
    cfg = {c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p"}

    async def go():
        assert await off_restore.async_arm(hass, entry, cfg, pa.SUPPLY)
        hass.states.set("switch.p", FakeState("off"))
        await off_restore.async_restore(hass, entry, cfg, reason)

    run(go())
    return "turn_on" in calls


check(T("952c78084f"), "switch turned off by us is turned on at stop, unload and removal",
      lambda: all(restored(r) for r in ("stop", "unload", "remove")))


def weather_sun(source_wm2):
    o = co.HeatPumpOptimizerCoordinator.__new__(co.HeatPumpOptimizerCoordinator)
    start = datetime(2026, 1, 15, tzinfo=timezone.utc)
    o._weather_forecast = [{"datetime": (start + timedelta(hours=i)).isoformat(), "temperature": 1.0} for i in range(24)]
    o._solar_radiation_forecast = [source_wm2] * 24
    o._ctx = NS(_current_state=NS(solar_radiation=800.0, outdoor_temperature=1.0))
    return max(o._weather_series(8, start, 40)[3]) == source_wm2


check(T("60533d86b3"), "forecast sun follows the source's rows, not the sensor's current reading", lambda: weather_sun(0.0) and weather_sun(300.0))


def meteo():
    seen = []
    o = open_meteo.OpenMeteoSolar.__new__(open_meteo.OpenMeteoSolar)
    o.latitude, o.longitude = 60.123456, 24.654321
    o._humidity = o._snowfall = None

    async def get(session, url, params):
        seen.append((url, params))
        return None

    o._get_json = get
    run(o._fetch_forecast(None))
    url, p = seen[0]
    return "open-meteo" in url and p["latitude"].startswith("60.1") and p["longitude"].startswith("24.6") and not any("key" in k.lower() or "token" in k.lower() for k in p)


check(T("904ac70254"), "fetches a forecast for the coordinate, no key or account sent", meteo)
R(T("dd9a7061e6"), F1, "C/user_sensors/dd/solar_location", "coordinate used only with Open-Meteo source", "defaults to HA home location")

FR = "C/user_sensors/dd/floor_return_temp_entity"


check(T("36bfe7687f"), "the field is optional on the sensors page",
      lambda: type(keys(B1.run(B1.flow().async_step_user_sensors())["data_schema"])[c.CONF_FLOOR_RETURN_TEMP_ENTITY][0]).__name__ == "Optional")
check(T("2900f58c9e"), "hot water sensor is optional on the sensors page",
      lambda: type(keys(B1.run(B1.flow().async_step_user_sensors())["data_schema"])[c.CONF_DHW_TEMP_ENTITY][0]).__name__ == "Optional")
R(T("75005fdd50"), F1, "C/user_sensors/dd/dhw_temp_entity", "a tank reading at the disinfection temperature resets the timer, whatever heated it")


def wood_credit(extra, probes):
    """One coordinator detection pass with a fire declared; the credit the detector books, kW."""
    cfg = {c.CONF_WOOD_FURNACE_ENABLED: True, c.CONF_EXTERNAL_HEAT_ENABLED: True, c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wt",
           c.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wb", c.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.o", c.CONF_MIXING_VALVE_MODE: "manual",
           c.CONF_EXTERNAL_HEAT_ENTITY: "binary_sensor.fire", **extra, **{k: v[0] for k, v in probes.items()}}
    now = datetime.now(timezone.utc)
    values = {"sensor.wt": "70", "sensor.wb": "60", "sensor.o": "45", "binary_sensor.fire": "on", **{e: v for e, v in probes.values()}}
    _h, _e, k = B2.coordinator(cfg, {e: FakeState(v, last_updated=now) for e, v in values.items()})
    k._space_demand_kw = lambda: 4.0
    k._update_external_heat_detection()
    return k._external_heat.state.free_heat_kw, k._ctx._thermal_params


COMBI = {c.CONF_COMBI_STORE: c.COMBI_STORE_LAYERED, c.CONF_DHW_ENABLED: True, c.CONF_BUFFER_TANK_VOLUME: 200.0, c.CONF_DHW_TANK_VOLUME: 200.0}
U = T("65d37db53d")
check(U, "with the buffer probe a fire earns credit (no two-tank model, one zone)",
      lambda: (lambda kw, p: kw > 0 and not p.two_tank_modelled)(*wood_credit({}, {c.CONF_BUFFER_TANK_TEMP_ENTITY: ("sensor.b", "35")})))
check(U, "without it (separate tanks) a fire earns none",
      lambda: wood_credit({c.CONF_DHW_ENABLED: True}, {c.CONF_DHW_TEMP_ENTITY: ("sensor.d", "35")})[0] == 0)
check(U, "combi tank with only its hot water probe reading still earns credit",
      lambda: (lambda kw, p: p.one_store and not p.two_tank_modelled and kw > 0)(*wood_credit(COMBI, {c.CONF_DHW_TEMP_ENTITY: ("sensor.d", "35")})))


def counted(**miss):
    det = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True))
    det.state.active = True
    obs = dict(now=NOW, outlet_temp=45.0, wood_top=70.0, wood_bottom=60.0, hp_tank_temp=35.0, space_demand_kw=4.0)
    obs.update(miss)
    det._update_displacement(eh.ExternalHeatObservation(**obs))
    return det.state.free_heat_kw > 0 and max(det.forecast_free_heat(8, 0.25, True)) > 0


check(T("285b68cfc8"), "top, pump-side and after-valve sensors give forecast fire heat; any one missing gives none",
      lambda: counted() and not counted(wood_top=None) and not counted(hp_tank_temp=None) and not counted(outlet_temp=None))

R(T("54c16d7e2e"), F1, "C/user_sensors/dd/heat_pump_mode_entity", "cooling / DHW-only cannot heat house; heating-only cannot make hot water")


def signals(**states):
    hass = FakeHass()
    cfg = {}
    for key, value in states.items():
        cfg[key] = "binary_sensor." + key
        hass.states.set("binary_sensor." + key, FakeState(value, last_updated=datetime.now(timezone.utc)))
    return pump_signals.read(inputs.InputReader(hass, cfg))


check(T("9882c84d0e"), "online off alone freezes learning while no other signal objects",
      lambda: signals(**{c.CONF_HEAT_PUMP_ONLINE_ENTITY: "off"}).freeze_reason == pump_signals.FREEZE_OFFLINE
      and signals(**{c.CONF_HEAT_PUMP_ONLINE_ENTITY: "on"}).freeze_reason is None)


def no_indoor():
    traj = NS(room_temp_trajectory=[19.5] * 8, upper_temp_trajectory=[19.5] * 8, zone_temps=None)
    saved = co._open_loop_plan_value
    co._open_loop_plan_value = lambda result, attr, now: getattr(result, attr)[0]
    try:
        missing = inputs.InputReading(c.CONF_INDOOR_TEMP_ENTITY, None)
        return co.house_level(missing, [], traj, False, NOW, 22.0) == 19.5
    finally:
        co._open_loop_plan_value = saved


check(T("e8ddbcc98d.1"), "without an indoor reading the model's own planned temperature is used", no_indoor)


def current(two_zone, lower=None, solar=None):
    states = {"sensor.i": "21.3"}
    cfg = {c.CONF_INDOOR_TEMP_ENTITY: "sensor.i", c.CONF_TWO_ZONE_MODE: "on" if two_zone else "off"}
    if lower is not None:
        cfg[c.CONF_LOWER_FLOOR_TEMP_ENTITY] = "sensor.l"
        states["sensor.l"] = lower
    if solar is not None:
        cfg[c.CONF_SOLAR_RADIATION_ENTITY] = "sensor.s"
        states["sensor.s"] = solar
    _h, _e, k = B2.coordinator(cfg, {e: FakeState(v, last_updated=datetime.now(timezone.utc)) for e, v in states.items()})
    run(k._update_current_state())
    return k._ctx._current_state


check(T("9d8bdd825e.1"), "without a lower thermometer the lower floor takes the main room reading",
      lambda: current(True).lower_floor_temperature == 21.3 and current(True, lower="18.0").lower_floor_temperature == 18.0)
check(T("43d957b5fd.1"), "the lower sensor's reading becomes the lower zone temperature", lambda: current(True, lower="18.0").lower_floor_temperature == 18.0)


def lower_unused_single():
    p = tm.ThermalModel(tm.ThermalParameters.from_config({c.CONF_TWO_ZONE_MODE: "off"}))
    a, b = (p.simulate_step(replace(tm.ThermalState(), lower_floor_temperature=t), 2.0, 0.0) for t in (15.0, 25.0))
    return a.room_temperature == b.room_temperature


check(T("ea29e6d1d6.1"), "optional, and inert on one zone",
      lambda: lower_unused_single() and type(keys(B1.run(B1.flow().async_step_user_sensors())["data_schema"])[c.CONF_LOWER_FLOOR_TEMP_ENTITY][0]).__name__ == "Optional")

check(T("1ecb0fc0a9"), "online entity is optional", lambda: signals().online is None and signals().freeze_reason is None)

# ---------------- quick setup ---------------------------------------------------
check(T("066e92f160.1"), "heavier structure inside the envelope gives more stored mass",
      lambda: sum(D(structure=presets.STRUCTURE_MASONRY)[k] for k in ("house_thermal_mass", "slab_thermal_mass"))
      > sum(D(structure=presets.STRUCTURE_TIMBER_CRAWLSPACE)[k] for k in ("house_thermal_mass", "slab_thermal_mass")))
check(T("2c7073336f.1"), "era changes the derived heat loss",
      lambda: len({D(era=e)["house_heat_loss_coefficient"] for e in presets._ERA_LOSS_W_PER_M2K}) == len(presets._ERA_LOSS_W_PER_M2K) > 1)
check(T("967ca50f79.1"), "every derived size (mass, loss, transfer) doubles with the area", lambda: all(
    abs(D(heated_area_m2=200.0, two_zone=tz)[k] - 2 * D(heated_area_m2=100.0, two_zone=tz)[k]) < 0.02
    for tz in (False, True) for k in D(two_zone=tz) if k not in ("upper_floor_area_ratio", "radiator_power_fraction", "heating_response_hours")))

# ---------------- device pre-fill / fault ----------------------------------------
U = T("019d028251")
check(U, "a fault reading freezes learning", lambda: signals(**{c.CONF_HEAT_PUMP_FAULT_ENTITY: "on"}).freeze_reason == pump_signals.FREEZE_FAULT)


def void(fault):
    return duty_switch.SwitchContext.void_cause(NS(supply_on=True, plan_control=True, defrosting=False, disinfecting=False,
                                                  boost_held=False, electric_heat=False, fault=fault, loop_moved=False))


check(U, "a duty-switch measurement with a fault in it is discarded", lambda: void(True) == "fault" and void(False) is None)

# ---------------- assistant ------------------------------------------------------


def answered():
    items = [{"key": "heated_area_m2", "value": 150, "reason": "x"}]
    f = B1.flow()
    return run(f.async_step_assistant_setup({assistant.ANSWER_FIELD: json.dumps({"format": "hpo-suggest/1", "items": items})}))


def reviewed():
    res = answered()
    shown = keys(cf._quick_setup_schema({}))
    return res["type"] != "create_entry" and set(assistant.SETUP_KEYS) <= set(shown)


for key in ("c995942027", "b6388422ed"):
    check(T(key), "an accepted answer creates nothing and the next page holds every suggestible value", reviewed)
check(T("c798017959"), "an empty answer returns to the finish-setup menu",
      lambda: run(B1.flow().async_step_assistant_setup({assistant.ANSWER_FIELD: ""}))["step_id"] == "finish_setup")

# ---------------- config errors ---------------------------------------------------
check(T("8ace939746"), "the example 24-hour list parses", lambda: ds.spec_problem("06:00-08:30, 17:00-22:00") is None and ds.parse_windows("06:00-08:30, 17:00-22:00") == [(6.0, 8.5), (17.0, 22.0)])
check(T("7b1b5c03ad"), "a frame under the minimum is refused with that key, one at it is not",
      lambda: ds.spec_problem("06:00-06:10") == "dhw_window_too_short" and ds.spec_problem(f"06:00-06:{ds.MIN_WINDOW_MINUTES:02d}") is None)
check(T("784d516ebe"), "a frame binds from the quarter hour at or before its start",
      lambda: ds.binding_windows([(13 + 40 / 60, 15.0)]) == [(13.5, 15.0)] and ds.binding_windows([(13.5, 15.0)]) == [(13.5, 15.0)])
check(T("7222e27e51"), "a 10-minute frame between two 15-minute steps binds no step",
      lambda: not any(ds.hour_in_windows(i * 0.25, ds.parse_windows("22:01-22:11")) for i in range(96)) and ds.MIN_WINDOW_MINUTES == 15)


def sil(frac, win="22:00-06:00"):
    return cf._silent_schedule_errors({c.CONF_SILENT_MODE_WINDOWS: win, c.CONF_SILENT_MODE_FRACTION: frac}, {})


check(T("2989a10797"), "lowering the share or clearing the schedule clears the error", lambda: sil(1.0) != {} and sil(0.8) == {} and sil(1.0, "") == {})


def under(frac=0.7, mn=3.0, win="22:00-06:00"):
    return bool(B1.silent_mode.no_level_left({c.CONF_SILENT_MODE_WINDOWS: win, c.CONF_SILENT_MODE_FRACTION: frac,
                                             c.CONF_HEAT_PUMP_MAX_POWER: 4.0, c.CONF_HEAT_PUMP_MIN_POWER: mn, c.CONF_COMPRESSOR_MODULATION: "on_off"}))


check(T("14d6104462"), "raising the share, lowering the minimum or clearing each clears the error",
      lambda: under() and not under(frac=0.8) and not under(mn=1.0) and not under(win=""))
check(T("1935d96a9c"), "night above day is refused, equal is not",
      lambda: "night_above_day" in cb.errors({c.CONF_COMFORT_TEMP_NIGHT: 22.0, c.CONF_COMFORT_TEMP_DAY: 21.0}, {}).values()
      and "night_above_day" not in cb.errors({c.CONF_COMFORT_TEMP_NIGHT: 21.0, c.CONF_COMFORT_TEMP_DAY: 21.0}, {}).values())
R(T("00226830ae"), F1, "config/error/stored_value_out_of_range", "refusal fires exactly on the stated condition")
R(T("01a0b7cf8f"), F1, "config/error/flow_target_needs_two_zone", "refusal fires exactly on the stated condition")
check(T("01a0b7cf8f"), "left at the default (indoor) there is no error", lambda: cf._prefill_errors({c.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "indoor"}, {c.CONF_TWO_ZONE_MODE: "off"}) == {})
R(T("6ae0ba8d03"), F1, "config/error/heat_curve_entity_in_use", "refusal fires exactly on the stated condition")


def number(raw):
    errors = {}
    scenario_offer._finite_field(errors, {"k": raw}, "k")
    return errors


check(T("2cf31be136"), "a non-number is refused, a number accepted", lambda: number("abc") == {"k": "scenario_invalid_number"} and number("1.5") == {})


def many(n):
    items = [{"key": "heated_area_m2", "value": 150, "reason": "x"}] * n
    return assistant.parse_setup_answer(json.dumps({"format": "hpo-suggest/1", "items": items})).error


for key in ("42aa32171e", "42aa32171e.1"):
    check(T(key), "13 settings are refused as too many, 12 are not", lambda: many(13) == "too-many-items" and many(12) != "too-many-items")


def zone_error(label, others=()):
    e = zf._SetupEditor(Flow())
    e.draft = tuple(za.ZoneAnswer(label=o) for o in others)
    e.at = None
    res = e.group({zf.FIELD_LABEL: label, zf.FIELD_DAY: 20.0})
    return res.get("errors", {}) if res["step_id"] == "zone_group" else {}


check(T("21ae20864c"), "an empty name is refused", lambda: "zone_label_needed" in zone_error("").values() and not zone_error("x"))
check(T("5e0f6690d0"), "a name another zone has is refused", lambda: "zone_label_taken" in zone_error("a", ["a"]).values() and not zone_error("b", ["a"]))
check(T("dea11c5800"), "40 characters accepted, 41 refused", lambda: not zone_error("x" * 40) and "zone_label_too_long" in zone_error("x" * 41).values())


def twice():
    try:
        hass = FakeHass()
        held = FakeEntry(data={"weather_entity": "weather.h"}, options={})
        new = FakeEntry(data={"weather_entity": "weather.other"}, options={})
        held.unique_id = cf.entry_identity({"weather_entity": "weather.h"})
        new.unique_id = cf.entry_identity(new.data)
        held.entry_id, new.entry_id = "a", "b"
        hass.config_entries.entries.extend([held, new])
        fn = next(v for v in vars(cf).values() if callable(v) and getattr(v, "__doc__", None) and v.__doc__.startswith("The ``unique_id=`` keyword"))
        fn(hass, new, data={"weather_entity": "weather.h"})
    except Exception as e:  # noqa: BLE001
        return "already_configured" in str(getattr(e, "reason", e))
    return False


check(T("62f02abc97"), "taking an identity another entry holds aborts as already configured", twice)

# ---------------- exceptions ---------------------------------------------------
TWO = [("e", NS(effective_config={c.CONF_TWO_ZONE_MODE: "on"}))]
ONE = [("e", NS(effective_config={c.CONF_TWO_ZONE_MODE: "off"}))]


def service_fields():
    import yaml
    doc = yaml.safe_load((ROOT / "services.yaml").read_text())
    return set(doc["set_thermal_parameters"]["fields"])


def two_zone_page():
    rows = {r.key for r in cf._OPTION_FIELDS if r.step == "thermal_model_zones"}
    return {c.CONF_TWO_ZONE_MODE, c.CONF_UPPER_FLOOR_HEAT_LOSS, c.CONF_LOWER_FLOOR_HEAT_LOSS} <= rows and S["options"]["step"]["thermal_model_zones"]["title"] == "Two-zone model"


U = T("7f852e35be")
check(U, "the action takes both zone masses on two zones", lambda: {"upper_floor_thermal_mass", "lower_floor_thermal_mass"} <= service_fields()
      and B1.raised(lambda: services._refuse_zone_fields_on_one_zone(TWO, {"upper_floor_thermal_mass": 3, "lower_floor_thermal_mass": 3})) is None)
check(U, "zone heat losses are on the Two-zone model page", two_zone_page)
U = T("67b1a21e12")
check(U, "the action takes house mass and heat loss on one zone", lambda: {"house_thermal_mass", "house_heat_loss_coefficient"} <= service_fields()
      and B1.raised(lambda: services._refuse_house_fields_on_two_zones(ONE, {"house_thermal_mass": 3, "house_heat_loss_coefficient": 0.1})) is None)
check(U, "the Two-zone model page exists and turns zones on", two_zone_page)


def missing():
    hass = FakeHass()
    e = B1.raised(lambda: services.handle_assign_entity(hass, NS(data={"key": c.CONF_INDOOR_TEMP_ENTITY, "entity_id": "sensor.nope"})))
    return B1.msg_ok(e, "assign_entity_missing", entity_id="sensor.nope")


check(T("11a3bd07d7"), "raised for an entity that does not exist", missing)
R(T("7b9306b4e4"), F1, "exceptions/assign_entity_duplicate/message", "raised under the stated condition with its placeholders filled")


def total(variant, cand):
    v = cb.violations(cand, {})
    first = [x for x in v if x.variant == variant]
    ordered = first + [x for x in v if x.variant != variant]
    if not first or len(v) < 2:
        return False
    n = cb.numbers(ordered)
    return n["count"] == str(len(v)) and f"Contradictions in total: {len(v)}" in S["exceptions"]["comfort_band_" + variant]["message"].format(**n)


for key, variant, cand in (
    ("34970bfb14", "min_above_target", {c.CONF_MIN_TEMP: 22.0}),
    ("34970bfb14.1", "max_below_target", {c.CONF_MAX_TEMP: 18.0}),
    ("34970bfb14.2", "night_above_day", {c.CONF_COMFORT_TEMP_NIGHT: 24.0, c.CONF_COMFORT_TEMP_DAY: 21.0, c.CONF_MAX_TEMP: 23.0}),
    ("34970bfb14.3", "night_below_limit", {c.CONF_COMFORT_TEMP_NIGHT: 17.0, c.CONF_MIN_TEMP: 22.0}),
    ("34970bfb14.4", "day_window_empty", {c.CONF_DAY_START_HOUR: 9, c.CONF_DAY_END_HOUR: 8, c.CONF_MIN_TEMP: 22.0}),
    ("34970bfb14.5", "day_outside_band", {c.CONF_COMFORT_TEMP_DAY: 25.0, c.CONF_MIN_TEMP: 22.0, c.CONF_COMFORT_TEMP_NIGHT: 18.0}),
    ("34970bfb14.6", "night_outside_band", {c.CONF_COMFORT_TEMP_NIGHT: 24.0, c.CONF_MAX_TEMP: 23.0, c.CONF_COMFORT_TEMP_DAY: 21.0}),
):
    check(T(key), "the message's total equals the number of contradictions", lambda v=variant, k=cand: total(v, k))

R(T("d2c8700755.1"), F2, "exceptions/assistant_bad_format/message", "a non-JSON reply is a parse error")


def no_ai():
    hass = FakeHass()
    e = B1.raised(lambda: assistant_flow.async_answer_from_ai_task(hass, "ai_task.x", "p", ["two_zone"]))
    return not assistant_flow.ai_task_available(hass) and "unavailable" in str(getattr(e, "reason", e))


check(T("2a65fd80b9.1"), "no AI Task entity gives the unavailable error", no_ai)

# ---------------- options pages -------------------------------------------------


def overview(cfg):
    return topology.render_text_summary(topology.describe_setup(cfg, "en"))


check(T("4648982ac1.1"), "the overview follows the current configuration",
      lambda: "House: one zone" in overview({c.CONF_TWO_ZONE_MODE: "off"}) and "House: two zones" in overview({c.CONF_TWO_ZONE_MODE: "on"}))
check(T("1863aea0e2.1"), "an unassigned slot is listed as not configured, an assigned one by entity",
      lambda: "Online status: not configured" in overview({}) and "sensor.z" in overview({c.CONF_INDOOR_TEMP_ENTITY: "sensor.z"}))


def cleared():
    entry = FakeEntry(data={"weather_entity": "weather.h", "tibber_token": "t"}, options={c.CONF_INDOOR_TEMP_ENTITY: "sensor.t"})
    o = cf.HeatPumpOptimizerOptionsFlow(entry)
    o.hass = FakeHass({"sensor.t": FakeState("20")})
    run(o.async_step_entities({}))
    return not {**entry.data, **entry.options}.get(c.CONF_INDOOR_TEMP_ENTITY)


check(T("20769a593f"), "submitting the page with the field cleared drops the entity", cleared)
check(T("5da403c656"), "entity price source with no entity is refused",
      lambda: cf.price_entity_error(FakeHass(), {c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_ENTITY}, {}) == "price_entity_required")
check(T("d57484d7a1"), "value x VAT + surcharge",
      lambda: abs(price_model.prices_from_entity_attributes({"raw_today": [{"start": NOW.isoformat(), "value": 2.0}]}, 1.25, 0.1)[0]["total"] - 2.6) < 1e-9)
S1 = "O/entities/§/indoor/dd/space_setpoint_unit"


check(T("fd8f40bfe4"), "a water-range entity left undeclared stays an indoor set-point",
      lambda: not pa._flow_unit(B2.AI({c.CONF_SPACE_SETPOINT_ENTITY: B2.SP}, {B2.SP: B2.num(30, lo=25)}).config))


def prefill_unit():
    from custom_components.heatpump_optimizer import modbus_prefill as mp
    return (mp._plant({"r4109": ("sensor.r", "0", 1.0)}, {})[c.CONF_SPACE_SETPOINT_UNIT],
            mp._plant({}, {})[c.CONF_SPACE_SETPOINT_UNIT], [k for k in assistant.SETUP_KEYS if "setpoint" in k])


check(T("fd8f40bfe4"), "only the heat-pump pre-fill suggests a unit (assistant setup offers none)", lambda: prefill_unit() == ("flow", None, []))


def writes_plan(unit):
    inp = B2.AI({c.CONF_SPACE_SETPOINT_ENTITY: B2.SP, c.CONF_SPACE_SETPOINT_UNIT: unit}, {B2.SP: B2.num(21, lo=10, hi=65)})
    saved = pa._planned_room, pa._flow_target
    pa._planned_room, pa._flow_target = lambda r, n: 20.5, lambda *a, **k: 38.0
    try:
        return pa._space_target(inp, None, NOW, "space", boosted=False)
    finally:
        pa._planned_room, pa._flow_target = saved


check(T("751e28fd69"), "indoor unit writes the planned room temperature; flow and return the water target",
      lambda: writes_plan("indoor") == 20.5 and writes_plan("flow") == 38.0 and writes_plan("return") == 38.0)
R(T("751e28fd69"), F2, "O/entities/§/indoor/dd/space_setpoint_entity", "arbiter controls only with duty Control and optimizer not off")
R(T("471891eb2f"), F2, "O/entities/§/indoor/dd/frost_hold", "opted out: pump switched off")

# ---------------- buffer learner, wood questions -----------------------------
from custom_components.heatpump_optimizer import thermal_learning as tl


def buffer_learned(valve):
    o = tl.ThermalLearning.__new__(tl.ThermalLearning)
    p = tm.ThermalParameters.from_config({c.CONF_MIXING_VALVE_MODE: valve, c.CONF_BUFFER_TANK_VOLUME: 500.0})
    o._ports = NS(params=lambda: p, action=lambda: {}, frozen=lambda *a, **k: None, freezes=lambda: None)
    o.buffer_cooling_rate, o.buffer_cooling_samples = 1.0, 0
    o._last_buffer_temp_sample, o._last_buffer_sample_time, o._buffer_heating_since_sample = None, None, False
    o._buffer_bounds, o._longest_h = lambda: (0.01, 20.0), lambda: 2.0
    o._apply_buffer_rate = lambda r: setattr(o, "buffer_cooling_rate", r)

    async def save():
        pass

    o.async_save = save
    clock = [NOW]
    saved = tl.dt_util.now
    tl.dt_util.now = lambda: clock[0]
    try:
        run(o.async_learn_buffer(40.0))
        clock[0] = NOW + timedelta(hours=1)
        run(o.async_learn_buffer(39.0))
    finally:
        tl.dt_util.now = saved
    return o.buffer_cooling_samples == 1 and o.buffer_cooling_rate != 1.0


U = T("3f240623cc")
check(U, "without a mixing valve a quiet interval moves the learned buffer cooling rate", lambda: buffer_learned("none"))
check(U, "with a throttling mixing valve (buffer used as a store) it is learned too", lambda: buffer_learned("manual"))
check(T("ee60b9adcf"), "the fire's heat is counted with no throttling valve configured",
      lambda: (lambda kw, p: kw > 0 and p.mixing_valve_mode == "none")(*wood_credit({c.CONF_MIXING_VALVE_MODE: "none"}, {c.CONF_BUFFER_TANK_TEMP_ENTITY: ("sensor.b", "35")})))


def order():
    k = list(keys(cf._quick_setup_schema({})))
    return k.index("wood_buffer_tank") < k.index(c.CONF_WOOD_TANK_TOP_ENTITY) < k.index(c.CONF_WOOD_TANK_BOTTOM_ENTITY)


check(T("4c99f79b0d"), "the two wood tank probe pickers follow the question on the page", order)
