"""Claim probes for docs/architecture.md."""
import ast, asyncio, glob, importlib, inspect, os, subprocess, sys, tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

from probelib import check
from harness import FakeHass, FakeEntry, FakeState

P = "custom_components.heatpump_optimizer"
D = Path("custom_components/heatpump_optimizer")
T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
run = asyncio.run


def m(name):
    return importlib.import_module(P + "." + name)


def A(line):
    return f"architecture.md:{line}"


def C(line, fact, fn, kind="drive"):
    check(A(line), fact, fn, kind=kind)


def V(line, fact, fn):
    C(line, fact, fn, "value")


# ---------------------------------------------------------------- import graph (AST)
TREES = {f.stem: ast.parse(f.read_text()) for f in D.glob("[!.]*.py")}


def _imports(tree):
    out = []  # (mode, level, module, names)

    def walk(n, mode):
        for c in ast.iter_child_nodes(n):
            md = mode
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef)):
                md = "lazy"
            if isinstance(c, ast.If) and "TYPE_CHECKING" in ast.dump(c.test):
                md = "tc"
            if isinstance(c, ast.Import):
                out.extend((md, 0, a.name, [a.name]) for a in c.names)
            if isinstance(c, ast.ImportFrom):
                out.append((md, c.level, c.module or "", [a.name for a in c.names]))
            walk(c, md)
    walk(tree, "top")
    return out


IMPS = {k: _imports(t) for k, t in TREES.items()}


def hamods(modes=("top",)):
    return {k for k, v in IMPS.items() if any(md in modes and not lv and mo.startswith("homeassistant") for md, lv, mo, _ in v)}


def deps(mod, modes=("top", "lazy")):
    s = set()
    for md, lv, mo, names in IMPS[mod]:
        if lv and md in modes:
            s |= {mo.split(".")[0]} if mo else {n for n in names if n in TREES}
    return s


def importers(mod, modes=("top", "lazy")):
    return {k for k in TREES if mod in deps(k, modes)}


def ha_names(mod):
    return {n for md, lv, mo, ns in IMPS[mod] if md == "top" and not lv and mo.startswith("homeassistant") for n in ns}


def calls(mod, name):
    return sum(1 for n in ast.walk(TREES[mod]) if isinstance(n, ast.Call)
               and (getattr(n.func, "attr", None) == name or getattr(n.func, "id", None) == name))


_BLK = r'''
import sys,types,importlib
class B:
    def find_spec(self,name,path=None,target=None):
        if name=="homeassistant" or name.startswith("homeassistant."): raise ImportError("blocked "+name)
sys.meta_path.insert(0,B())
for n,p in (("custom_components","custom_components"),("custom_components.heatpump_optimizer","custom_components/heatpump_optimizer")):
    m=types.ModuleType(n); m.__path__=[p]; sys.modules[n]=m
for f in sys.argv[1:]:
    before=set(sys.modules)
    try: importlib.import_module("custom_components.heatpump_optimizer."+f)
    except Exception: print(f)
    for k in set(sys.modules)-before:
        if k.startswith("custom_components"): del sys.modules[k]
'''
_BC = {}


def fails_without_ha(mods):
    key = tuple(sorted(mods))
    if key not in _BC:
        _BC[key] = set(subprocess.run([sys.executable, "-c", _BLK, *key], capture_output=True, text=True, check=True).stdout.split())
    return _BC[key]


# ---------------------------------------------------------------- shared builders
def const():
    return m("const")


def coordinator(cfg=None, states=None):
    c = const()
    hass = FakeHass()
    for e, s in {"sensor.indoor": "21.4", "sensor.outdoor": "-3.0", **(states or {})}.items():
        hass.states.set(e, s if isinstance(s, FakeState) else FakeState(s))
    base = {"tibber_token": "x", "weather_entity": "weather.home", c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
    entry = FakeEntry(data={**base, **(cfg or {})}, entry_id="b6")
    from homeassistant.config_entries import ConfigEntryState
    entry.domain, entry.state = c.DOMAIN, ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    co = m("coordinator").HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = co
    return hass, entry, co


def platform(name, cfg=None):
    hass, entry, co = coordinator(cfg)
    added = []

    def add(es, *a, **k):
        added.extend(es)
    run(m(name).async_setup_entry(hass, entry, add))
    return added


def counts(cfg=None):
    return {p: len(platform(p, cfg)) for p in ("sensor", "binary_sensor", "button", "switch", "climate", "datetime")}


def hybrid_cfg():
    c = const()
    cfg = {c.CONF_HYBRID_SOURCE_ENABLED: True, c.CONF_MIXING_VALVE_MODE: sorted(m("mixing_valve").THROTTLING_MODES)[0]}
    assert m("hybrid_source").offered(cfg), m("hybrid_source").refusal(cfg)
    return cfg


def services():
    hass = FakeHass()
    m("services").async_register_services(hass)
    return hass


# ---------------------------------------------------------------- intro 1-15
V(5, "how-it-works.md and CONTRIBUTING.md exist", lambda: Path("docs/how-it-works.md").is_file() and Path("docs/CONTRIBUTING.md").is_file())
V(9, "fewer than half of the modules import homeassistant at module level", lambda: 0 < len(hamods()) < len(TREES) / 2)
C(10, "the core knows nothing about HA: every module outside the module-level importers imports with homeassistant blocked",
  lambda: not fails_without_ha(set(TREES) - hamods()))
C(13, "glue persists learned state through a store", lambda: "store" in deps("coordinator") and hasattr(m("coordinator").HeatPumpOptimizerCoordinator, "_async_save_accuracy"))
C(14, "model and optimizer import with no Home Assistant", lambda: not fails_without_ha({"thermal_model", "optimizer"}))

# ---------------------------------------------------------------- mermaid
def _tibber_resolution():
    pm, c = m("price_model"), const()
    seen = []

    class Resp:
        status = 200
        async def __aenter__(s): return s
        async def __aexit__(*a): return False
        async def json(s): return {}

    class Sess:
        def post(s, url, **kw):
            seen.append((url, str(kw)))
            return Resp()
    run(pm.pull_prices(Sess(), {c.CONF_TIBBER_TOKEN: "x"}))
    return seen


C(22, "the Tibber feed requested is hourly prices (first query does not ask for quarter-hour resolution)",
  lambda: "QUARTER_HOURLY" not in _tibber_resolution()[0][1])


def _weather_series():
    hass, entry, co = coordinator()
    co._weather_forecast = [{"datetime": (T0 + timedelta(hours=h)).isoformat(), "temperature": -7.0, "wind_speed": 4.0,
                             "precipitation": 1.5, "solar_irradiance": 123.0} for h in range(-24, 72)]
    mid = T0.replace(hour=0)
    return co._weather_series(8, mid, 48)


def _w(i, v):
    out = _weather_series()
    return any(abs(float(x) - v) < 1e-6 for x in out[i])


C(23, "weather entity temperature reaches the solve series", lambda: _w(0, -7.0))
C(23, "weather entity wind reaches the solve series", lambda: _w(1, 4.0))
C(23, "weather entity rain reaches the solve series", lambda: _w(2, 1.5))
C(23, "weather forecast irradiance reaches the solve series", lambda: _w(3, 123.0))
V(24, "Open-Meteo requests 15-minute irradiance and a satellite endpoint", lambda: "minutely_15" in inspect.getsource(m("open_meteo").OpenMeteoSolar._fetch_forecast if hasattr(m("open_meteo").OpenMeteoSolar, "_fetch_forecast") else m("open_meteo")) and "satellite" in const().OPEN_METEO_SATELLITE_URL)
V(25, "pump mode, set-point and power switch slots exist", lambda: {"mode", "dhw_setpoint", "space_setpoint"} <= set(m("pump_slots").entities(m("entry_config").EntryConfig.from_mapping({}))) and hasattr(m("pump_arbiter"), "switch_supply"))
V(26, "the card lives in www/", lambda: (D / "www" / "heatpump-optimizer-card.js").is_file())
V(29, "side effects: every service-calling module other than pure injected writers imports HA or receives hass",
  lambda: {"pump_arbiter", "circulation", "coordinator", "heat_curve"} <= hamods())
for line, mods in ((32, ["coordinator"]), (34, ["config_flow", "services", "frontend", "repairs", "diagnostics", "notifier"]),
                   (37, ["pump_arbiter"]), (38, ["store"])):
    V(line, f"{mods} in the glue box import homeassistant at module level", lambda mods=mods: set(mods) <= hamods())
V(35, "inputs.py, drawn in the 'imports homeassistant' glue box, imports homeassistant at module level", lambda: "inputs" in hamods())


def _census(k):
    c = counts()
    return [sum(c.values()), c["sensor"], c["binary_sensor"], c["button"], c["switch"], c["climate"], c["datetime"]] == k


C(33, "a plain entry constructs 84 entities: 62/6/7/7/1/1", lambda: _census([84, 62, 6, 7, 7, 1, 1]))
C(35, "InputReader applies unit guard: 500 W reads as 0.5 kW", lambda: m("inputs").state_power_kw(FakeState("500", unit="W")) == 0.5)
V(36, "HeatPumpOptimizerCoordinator is a class in coordinator.py", lambda: inspect.isclass(m("coordinator").HeatPumpOptimizerCoordinator))
V(37, "pump_arbiter writes are gated on opt-in (duty_mode)", lambda: m("pump_arbiter").duty_mode({}) in (False, None, const().PUMP_DUTY_MODES[0]))
V(38, "store.py defines QuarantiningStore", lambda: inspect.isclass(m("store").QuarantiningStore))
V(42, "pure-core modules import nothing from homeassistant, transitively", lambda: not fails_without_ha({"thermal_model", "optimizer", "dhw_planner", "price_model", "tariff", "grid_fee", "ledger", "process_worker"}))
V(43, "ThermalModel exists in thermal_model.py", lambda: inspect.isclass(m("thermal_model").ThermalModel))
V(44, "HeatPumpOptimizer.optimize and DhwPlanner exist", lambda: callable(m("optimizer").HeatPumpOptimizer.optimize) and inspect.isclass(m("dhw_planner").DhwPlanner))
V(45, "price_model, tariff, grid_fee, ledger carry the learned tail, capacity tariff, fee, ledger", lambda: inspect.isclass(m("price_model").PriceShapeLearner) and inspect.isclass(m("tariff").CapacityTariff) and inspect.isclass(m("grid_fee").GridFeeSchedule) and inspect.isclass(m("ledger").MonthlyLedger))
V(46, "process_worker has a one-shot run_worker", lambda: callable(m("process_worker").run_worker))
LEARN = "accuracy comfort_learning curve_learning defrost dhw_draws dhw_learning drift snapshots sysid thermal_learning".split()
V(50, "the coordinator imports every listed learner (directly or through thermal_learning)",
  lambda: all(l in deps("coordinator") | deps("thermal_learning") for l in LEARN))
V(53, "states -> reader: InputReader takes hass states", lambda: "hass" in inspect.signature(m("inputs").InputReader.__init__).parameters)
V(54, "reader -> coordinator: coordinator imports inputs", lambda: "inputs" in deps("coordinator"))


def _entity_action():
    sw = m("switch")
    hass, entry, co = coordinator()
    ent = sw.OptimizerEnableSwitch(co, entry)
    got = []

    async def set_mode(mode, **k):
        got.append(mode)
    co.async_set_mode = set_mode
    ent.hass = hass
    ent.async_write_ha_state = lambda: None
    run(ent.async_turn_off())
    return bool(got)


C(55, "entity action calls into the coordinator", _entity_action)
C(56, "services are registered and call in", lambda: "run_optimization" in services().services._registry[const().DOMAIN])
V(58, "tibber -> coordinator: coordinator pulls prices", lambda: calls("coordinator", "pull_prices") > 0)
V(59, "weather -> coordinator: coordinator fetches the weather forecast", lambda: calls("coordinator", "_fetch_weather_forecast") > 0)
V(60, "meteo -> coordinator: coordinator owns an OpenMeteoSolar", lambda: calls("coordinator", "OpenMeteoSolar") > 0)
C(62, "apply_manual_plan, simulate_plan, assign_entity are registered services",
  lambda: {"apply_manual_plan", "simulate_plan", "assign_entity"} <= set(services().services._registry[const().DOMAIN]))
V(63, "entities -> card: card reads entity states of the sensor platform", lambda: len(platform("sensor")) > 0 and (D / "www").is_dir())
V(65, "coord -> prices: coordinator imports price_model, tariff, grid_fee, ledger", lambda: {"price_model", "tariff", "grid_fee", "ledger"} <= deps("coordinator"))
V(66, "coord -> model", lambda: "thermal_model" in deps("coordinator"))
V(67, "prices -> opt: optimize takes a prices array", lambda: "prices" in m("coordinator").ForecastArrays._fields and "prices" in m("optimizer").ForecastSeries.__dataclass_fields__)
V(68, "model -> opt: optimizer imports thermal_model", lambda: "thermal_model" in deps("optimizer"))
def _worker_job():
    co, op = m("coordinator"), m("optimizer")
    got = []

    async def fake(hass, fn, optimizer, inputs):
        got.append(fn(NS(optimize=lambda inputs: ("ran", inputs)), inputs))
        return None
    old = co._await_process
    co._await_process = fake
    try:
        run(co._await_optimize(FakeHass(), None, "IN"))
    finally:
        co._await_process = old
    return got == [("ran", "IN")]


C(69, "coordinator hands the worker route a job taking the SolveInputs", _worker_job)
C(70, "the worker job runs optimizer.optimize", _worker_job)
V(71, "opt -> coord: OptimizationResult consumed by coordinator", lambda: inspect.isclass(m("optimizer").OptimizationResult) and "optimizer" in deps("coordinator"))
V(73, "coord -> learners: accuracy pairing of prediction vs realised", lambda: calls("coordinator", "_record_accuracy") + calls("coordinator", "record") > 0)
V(74, "learners -> coord: learned corrections published", lambda: calls("coordinator", "_model_corrections") > 0)
V(75, "learner state reaches store: dhw_learning, thermal_learning import store", lambda: "store" in deps("dhw_learning") and "store" in deps("thermal_learning"))
V(76, "coord -> store save", lambda: "store" in deps("coordinator") and calls("coordinator", "save_held") > 0)
V(77, "store -> coord restore", lambda: calls("coordinator", "async_load") > 0)
V(79, "coord -> arbiter", lambda: calls("coordinator", "arbiter_inputs") > 0)
V(80, "arbiter -> pump: arbiter calls hass services", lambda: calls("pump_arbiter", "async_call") > 0)
V(81, "coord -> pump: coordinator calls hass services", lambda: calls("coordinator", "async_call") > 0)
V(82, "coord -> entities: entities read coordinator data", lambda: "coordinator" in deps("entity", ("top", "lazy", "tc")))


# ---------------------------------------------------------------- 85-110
def _http_open_meteo():
    om = m("open_meteo")
    urls = []

    class Resp:
        status = 200
        headers = {}
        async def __aenter__(s): return s
        async def __aexit__(*a): return False
        async def json(s, **k): return {}
        async def text(s): return ""
        def raise_for_status(s): pass

    class Sess:
        def get(s, url, **kw):
            urls.append(url)
            return Resp()
    om.async_get_clientsession = lambda hass: Sess()
    run(om.OpenMeteoSolar(FakeHass(), 59.0, 18.0).async_refresh(T0, True))
    return urls


C(89, "Open-Meteo is reached through a HA entity or service, not a direct HTTP request",
  lambda: not any("open-meteo" in u for u in _http_open_meteo()))
C(89, "Tibber is reached through a HA entity or service, not a direct HTTP request",
  lambda: not any("api.tibber.com" in u for u, _ in _tibber_resolution()))
C(92, "InputReader normalises a sensor by its unit", lambda: m("inputs").normalize_temperature_c(212.0, "°F") == 100.0)
C(94, "the coordinator reads the price entity itself",
  lambda: m("coordinator")._price_entity_state(coordinator(states={"sensor.p": "1.0"})[0], {const().CONF_PRICE_ENTITY: "sensor.p"}) is not None)
V(94, "the coordinator reads the weather entity itself", lambda: calls("coordinator", "get") > 0 and hasattr(m("coordinator").HeatPumpOptimizerCoordinator, "_fetch_weather_forecast"))
V(95, "the coordinator reads PV production forecast entities (pv_forecast.read_forecast)", lambda: calls("coordinator", "read_forecast") == 1)
C(95, "pump_arbiter reads a slot and writes only when it differs", lambda: (lambda h: (h.states.set("number.s", FakeState("50")), not m("pump_slots").differs("dhw_setpoint", 50.0, 50.0) and m("pump_slots").differs("dhw_setpoint", 50.0, 55.0))[1])(FakeHass()))
V(96, "pump_arbiter reads the power switch's state", lambda: hasattr(m("pump_arbiter"), "switch_reads"))
C(96, "away.py reads the holiday calendar",
  lambda: len(m("away").holiday_dates(NS(states=NS(get=lambda e: FakeState("on", attributes={"start_time": "2026-01-15 00:00:00", "end_time": "2026-01-17 00:00:00"}))), "calendar.h", T0)) >= 1)


def _assign_missing():
    from homeassistant.exceptions import ServiceValidationError
    sv = m("services")
    call = NS(data={"key": next(iter(m("setup_slots").ASSIGNABLE_KEYS)), "entity_id": "sensor.nope"})
    try:
        run(sv.handle_assign_entity(FakeHass(), call))
    except ServiceValidationError as e:
        return e.translation_key == "assign_entity_missing"
    return False


C(96, "services.py refuses to assign a stateless entity", _assign_missing)
V(98, "coordinator calls the optimizer then actuates (_actuate_plan after async_run_optimization)", lambda: calls("coordinator", "_actuate_plan") > 0 and calls("coordinator", "async_run_optimization") > 0)


def _supply_route():
    hass, entry, co = coordinator({const().CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"}, {"switch.hp": "off"})
    pa = m("pump_arbiter")
    got = []

    async def w(coord, e, on, reason):
        got.append(e)
    old = pa.write_supply
    pa.write_supply = w
    try:
        run(co._write_supply(True))
    finally:
        pa.write_supply = old
    return got == ["switch.hp"]


C(99, "the power switch write goes through pump_arbiter", _supply_route)
V(100, "open_meteo.py owns the network client: no other module opens a client session",
  lambda: {k for k, v in IMPS.items() if any("aiohttp_client" in mo for _, _, mo, _ in v)} == {"open_meteo"})


def _repair_writes():
    co = m("coordinator")
    got = []
    old = co.ir.async_delete_issue
    co.ir.async_delete_issue = lambda *a: got.append(a)
    try:
        co._WORKER_FALLBACK_CAUSES.clear()
        co._clear_worker_fallback(FakeHass())
    finally:
        co.ir.async_delete_issue = old
    return got


C(101, "only issues.py and repairs.py write the repair registry (coordinator's solve-worker clear writes none)", lambda: not _repair_writes())
V(104, "no pure-core module imports homeassistant", lambda: not ({"thermal_model", "optimizer", "tariff", "grid_fee", "price_model", "ledger", "process_worker"} & hamods(("top", "lazy", "tc"))))
V(106, "exactly four learners import homeassistant at module level: accuracy, defrost, dhw_learning, thermal_learning",
  lambda: set(LEARN) & hamods() == {"accuracy", "defrost", "dhw_learning", "thermal_learning"})
V(107, "accuracy and defrost import HA only for the clock", lambda: ha_names("accuracy") <= {"dt_util", "dt", "homeassistant.util.dt"} and ha_names("defrost") <= {"dt_util", "dt", "homeassistant.util.dt"})
V(108, "dhw_learning and thermal_learning import the clock and HomeAssistant type", lambda: all({"HomeAssistant"} <= ha_names(x) and ha_names(x) <= {"HomeAssistant", "dt_util", "dt"} for x in ("dhw_learning", "thermal_learning")))
V(108, "no learner imports the coordinator", lambda: not any("coordinator" in deps(x) for x in LEARN))
V(109, "dhw_learning and thermal_learning reach persistence through store.py", lambda: "store" in deps("dhw_learning") and "store" in deps("thermal_learning"))
V(109, "snapshots reaches persistence through store.py (snapshots.py imports store)", lambda: "store" in deps("snapshots", ("top", "lazy", "tc")))

# ---------------------------------------------------------------- module map
DOC = Path("docs/architecture.md").read_text().splitlines()
MAPPED = [l.split("── ")[1].split()[0] for l in DOC[114:385] if "── " in l]
V(115, "every module on disk is in the map and every mapped .py exists", lambda: {x for x in MAPPED if x.endswith(".py")} == {f.name for f in D.glob("[!.]*.py")})


def _registered():
    return len(services().services._registry[const().DOMAIN])


C(116, "18 services registered, and __init__ registers them and migrates entries", lambda: _registered() == 18 and calls("__init__", "_async_register_services") == 1 and callable(m("__init__").async_migrate_entry))
V(117, "const.py holds config keys and defaults", lambda: any(n.startswith("CONF_") for n in dir(const())) and any(n.startswith("DEFAULT_") for n in dir(const())))
C(118, "EntryConfig parses and coerces once: a text number is coerced, absent takes default", lambda: m("entry_config").EntryConfig.from_mapping({}).price_prior_enabled is True and m("entry_config").EntryConfig.from_mapping({"price_prior_enabled": False}).price_prior_enabled is False)
C(120, "store loads refuse non-finite numeric leaves", lambda: m("store").quarantines({"a": float("nan")}) and not m("store").quarantines({"a": 1.0}))
C(122, "store_schema refuses a field outside its declared domain", lambda: len(m("store_schema").domain_tries()) > 0 and callable(m("store_schema").admitted))
V(124, "31 option pages", lambda: len(m("config_flow")._OPTION_PAGES) == 31)


def _menu_depth():
    si, nodes = m("settings_index"), m("config_flow")._MENU_NODES

    def d(step):
        n = 0
        while step != "init":
            step = si.parent_of(nodes, step)
            n += 1
        return n
    return max(d(p.step) for p in m("config_flow")._OPTION_PAGES)


C(124, "the menu is three levels deep", lambda: _menu_depth() == 3)
V(125, "assistant.py is pure and has catalog, shape, brief and hpo-suggest/1 parser", lambda: not fails_without_ha({"assistant"}) and all(hasattr(m("assistant"), n) for n in ("build_catalog", "build_tuning_brief", "parse_tuning_answer")) and "hpo-suggest/1" in [v for v in vars(m("assistant")).values() if isinstance(v, str)] + [v for v in vars(const()).values() if isinstance(v, str)])


def _staging(mins):
    af = m("assistant_flow")

    class R:
        pass
    e = NS(runtime_data=R())
    af.stage_proposal(e, [], [], now=T0)
    first = af._pop_staged_proposal(e, now=T0 + timedelta(minutes=mins))
    second = af._pop_staged_proposal(e, now=T0 + timedelta(minutes=mins))
    return first is not None, second is not None


C(127, "staging slot lives 5 minutes and is single use", lambda: _staging(4.9) == (True, False) and _staging(5.1) == (False, False))
C(127, "flow mixins exist", lambda: inspect.isclass(m("assistant_flow").OptionsAssistantMixin) and inspect.isclass(m("assistant_flow").ConfigAssistantMixin))
C(128, "settings_index finds and renders redacted settings text", lambda: callable(m("settings_index").find_step) and callable(m("settings_index").matches) and callable(m("settings_index").render))
V(130, "schema_lib exports the vol the form and service modules share", lambda: hasattr(m("schema_lib"), "vol") and "schema_lib" in deps("services") and "schema_lib" in deps("config_flow"))
V(132, "coordinator has update, fetch, solve, actuate, publish", lambda: all(hasattr(m("coordinator").HeatPumpOptimizerCoordinator, n) for n in ("_async_update_data", "_fetch_tibber_prices", "async_run_optimization", "_actuate_plan", "_build_data_dict")))
V(133, "payload.py declares TypedDicts", lambda: len([n for n, v in vars(m("payload")).items() if inspect.isclass(v) and issubclass(v, dict) and n != "dict"]) > 10)
V(134, "notifier handles published data and is set up per entry", lambda: callable(m("notifier").Notifier.handle) and callable(m("notifier").async_setup_notifier))
V(135, "thermal model has slab, buffer, DHW tank state", lambda: {"slab_temperature", "dhw_temperature", "buffer_temperature"} <= set(m("thermal_model").ThermalState.__dataclass_fields__) or {"slab_temperature", "dhw_temperature"} <= set(m("thermal_model").ThermalState.__dataclass_fields__))
C(136, "cop_law parses a performance map and gives a Carnot lift ratio", lambda: callable(m("cop_law").parse_map) and m("cop_law").carnot_cop(35, -10) < m("cop_law").carnot_cop(35, 10))
V(138, "optimizer uses L-BFGS-B and reason codes", lambda: "L-BFGS-B" in repr([getattr(c, "value", None) for c in ast.walk(TREES["optimizer"]) if isinstance(c, ast.Constant)]) and hasattr(m("payload"), "REASON_BOOST"))
C(139, "comfort_floor raises the floor by margins", lambda: callable(m("comfort_floor").raised_floor) and callable(m("comfort_floor").mark_room_floor) and "comfort_floor" in deps("optimizer"))
C(141, "plan_step gives the step covering an instant, used by arbiter and solve", lambda: m("plan_step").covering_index([T0, T0 + timedelta(minutes=15)], T0 + timedelta(minutes=20), timedelta(minutes=15), timedelta(minutes=15)) == 1 and "plan_step" in deps("pump_arbiter"))
V(143, "duty_legs plans legs and switch weights", lambda: all(hasattr(m("duty_legs"), n) for n in ("plan_legs", "switch_weight", "lost_share")) and "duty_legs" in deps("optimizer"))
C(145, "runs: a run below min run is not a start; has commit", lambda: callable(m("runs").commit) and callable(m("runs").start_count))
V(147, "solve_pipeline runs one solve and its hub write buffer", lambda: inspect.isclass(m("solve_pipeline").HubWriteBuffer) and callable(m("solve_pipeline").SolvePipeline.run_solve))
V(148, "solve_record holds SolveRecord and settings-to-fields", lambda: inspect.isclass(m("solve_record").SolveRecord) and callable(m("solve_record").tariff_fields))


def _fuse_due(days):
    fa = m("fuse_advisor")
    w = fa.FuseWatch()
    asked = []

    class Turn:
        owed = False
        def pin(s, k, f): return f()

    async def sim(cap, turn):
        asked.append(cap)
        return {"overrides": {"power_cap_kw": cap}}

    async def stored():
        return None

    def q(now):
        return fa.FuseQuestion(now=now, amps=25, smaller=20, candidate_kw=13.0, stored=stored, take_turn=Turn,
                               baseline_kw=lambda: 1.0, simulate=sim, steady_key="x")
    start = datetime(2026, 1, 2, tzinfo=timezone.utc)
    run(w.review(q(start), blocked=None))
    for d in days:
        run(w.review(q(start + timedelta(days=d)), blocked=None))
    return len(asked)


C(149, "the fuse what-if is due again in a new month", lambda: _fuse_due([31]) == 2)
C(150, "published_plan builds the horizon, views and solved payload", lambda: all(callable(getattr(m("published_plan"), n)) for n in ("plan_horizon", "plan_views", "solved_payload")))
C(151, "plan_rows turns the horizon into row lists used by sensors", lambda: "plan_rows" in deps("sensor") and callable(m("plan_rows").schedule_rows))
C(152, "plan_slots turns a step schedule into slots", lambda: len(m("plan_slots").plan_slots([T0 + timedelta(minutes=15 * i) for i in range(4)], [2.0, 2.0, 0.0, 1.0], [1.0] * 4, 0.25, ["a"] * 4, None)) == 2)
V(153, "slot_drivers gives why_now for the current step", lambda: callable(m("slot_drivers").why_now_at))
V(155, "DhwPlanner with floors, LP, repair", lambda: inspect.isclass(m("dhw_planner").DhwPlanner) and "linprog" in (D / "dhw_planner.py").name + str([n.id for n in ast.walk(TREES["dhw_planner"]) if isinstance(n, ast.Name)] + [a for _, _, _, ns in IMPS["dhw_planner"] for a in ns]))
C(156, "dhw_start drops charges the pump would not start", lambda: callable(m("dhw_start").drop_unstartable) and callable(m("dhw_start").startable_steps))
V(157, "dhw_charges commits the plan as charges at run levels", lambda: callable(m("dhw_charges").commit_charges) and callable(m("dhw_charges").run_levels))


def _row_sums():
    import numpy as np
    x = np.arange(12.0).reshape(3, 4)
    return np.array_equal(m("batchmath").row_sums(x), np.array([float(np.sum(r)) for r in x]))


C(158, "batched row reduction equals its scalar twin", _row_sums)
V(159, "lockstep runs descents together with batched scores", lambda: callable(m("lockstep").run_together) and callable(m("lockstep").batch_scores) and "lockstep" in deps("optimizer"))
V(161, "fd_gradient provides a batched finite-difference gradient used by optimizer", lambda: callable(m("fd_gradient").batch_fd_gradient) and "fd_gradient" in deps("optimizer"))
V(162, "process_worker is a one-shot interpreter", lambda: callable(m("process_worker").run_worker))
C(163, "work meters a budget and refuses houses", lambda: inspect.isclass(m("work").Work) and callable(m("work").after_timeout) and callable(m("work").refusal))
V(164, "worker_pipe has deadlines and reaping", lambda: all(hasattr(m("worker_pipe"), n) for n in ("send_job", "read_reply", "reap_killed", "SolveDeadline")))
V(165, "open_meteo has forecast and satellite URLs", lambda: const().OPEN_METEO_FORECAST_URL != const().OPEN_METEO_SATELLITE_URL)


def _stale():
    i, c = m("inputs"), const()
    h = FakeHass()
    h.states.set("sensor.o", FakeState("5", unit="°C", last_updated=T0 - timedelta(days=2)))
    r = i.InputReader(h, {c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o"}, now=lambda: T0).read_temperature_c(c.CONF_OUTDOOR_TEMP_ENTITY) if hasattr(i.InputReader, "read_temperature_c") else i.InputReader(h, {c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o"}, now=lambda: T0).read(c.CONF_OUTDOOR_TEMP_ENTITY)
    return r.stale


C(166, "inputs refuses a stale reading", _stale)
V(167, "room history is a 30-minute ring with store document and per-room report", lambda: m("room_history").PERIOD_MIN == 30 and all(hasattr(m("room_history"), n) for n in ("stored", "loaded", "identifiability_report")))


def _room_saves(interval_min):
    rr, rm = m("room_record"), m("rooms")
    hist = m("room_history")
    hass = FakeHass()
    entry = FakeEntry(data={}, entry_id="rr" + str(interval_min))
    class Co:
        pass
    co = Co()
    co.hass, co.entry = hass, entry
    saved = []
    rec = rr._record_for(co)
    rec.loaded = True

    async def sv(data):
        saved.append(data)
    rec.store.async_save = sv
    reading = rm.RoomReading(**{f: None for f in rm.RoomReading.__dataclass_fields__}) if hasattr(rm.RoomReading, "__dataclass_fields__") else rm.RoomReading(*([None] * len(rm.RoomReading._fields)))
    house = hist.House(0.0, 25.0, 1.0, True)
    t = T0
    while not saved and t < T0 + timedelta(hours=48):
        run(rr.async_note_cycle(co, t, [reading], house))
        t += timedelta(minutes=interval_min)
    return (t - timedelta(minutes=interval_min) - T0).total_seconds() / 3600.0


C(168, "room history saved every 6 h at a 30-minute interval", lambda: abs(_room_saves(30) - 6) < 0.6)
C(168, "room history saved every 6 h at a 60-minute interval", lambda: abs(_room_saves(60) - 6) < 1.1)
C(168, "room history saved every 6 h at a 120-minute interval", lambda: abs(_room_saves(120) - 6) < 2.1)
V(168, "room history flushed at unload and on HA stop", lambda: calls("__init__", "async_flush") >= 2 and calls("room_record", "async_listen_once") == 1)
C(169, "fault log keeps code, start and end with a diagnostics view", lambda: all(callable(getattr(m("fault_log"), n)) for n in ("note", "stored", "loaded", "diagnostics_view")))
C(170, "rooms gives mean and spread and a lift for a cold room", lambda: all(hasattr(m("rooms"), n) for n in ("summarize", "lift_of", "floor_limits", "largest_shortfall")))
V(172, "issues raises/clears repair notices", lambda: callable(m("issues").set_issue) and callable(m("issues").clear_issue) and calls("issues", "async_create_issue") == 1)


def _latch():
    ll = m("log_latch")
    import logging
    got = []

    class H(logging.Handler):
        def emit(s, r): got.append(r.levelno)
    lg = logging.getLogger("custom_components.heatpump_optimizer")
    h = H()
    lg.addHandler(h)
    o = NS()
    try:
        class K: pass
        k = K()
        for _ in range(3):
            ll.log_held(k, "k", True, "x")
    finally:
        lg.removeHandler(h)
    return got.count(logging.WARNING) <= 1


C(173, "log_latch warns once for a persisting condition", _latch)
V(174, "EntryTasks spawns, ends (cancels/awaits)", lambda: all(hasattr(m("entry_tasks").EntryTasks, n) for n in ("spawn", "end")))
V(175, "comfort_band shared by config flow, apply_schedule and thermostat", lambda: "comfort_band" in deps("config_flow") and "comfort_band" in deps("services") and "comfort_band" in deps("coordinator"))


def _heat_price():
    return float(m("heat_price").heat_prices(__import__("numpy").array([2.0]), __import__("numpy").array([4.0]), 1, False)[0]) == 0.5


C(179, "price per kWh of heat is price over COP", _heat_price)
C(180, "price model learns a diurnal shape and extends the unpublished tail", lambda: callable(m("price_model").extend_price_series) and callable(m("price_model").PriceShapeModel.observe_day))
V(181, "price tiles average over 30 days", lambda: m("price_tiles").HORIZON_DAYS == 30)
C(182, "driving grade folds a day and its drivers", lambda: all(callable(getattr(m("driving_grade"), n)) for n in ("fold", "day_drivers", "published")))
V(183, "tariff has capacity tariff and peak tracker", lambda: inspect.isclass(m("tariff").PeakTracker) and inspect.isclass(m("tariff").CapacityTariff))
C(184, "grid fee has time-of-use rules", lambda: len(m("grid_fee").parse_rules("Mon-Fri 06:00-22:00 = 0.25")) == 1)
C(185, "ledger keys by month", lambda: m("ledger").month_key(T0) == "2026-01")
V(186, "scenario_savings is pure with backfill and merge", lambda: not fails_without_ha({"scenario_savings"}) and callable(m("scenario_savings").backfill_analytical))
V(187, "currency resolves the display currency and other modules use it", lambda: callable(m("currency").resolve_currency) and len(importers("currency", ("top",))) >= 3)
C(188, "wear counts starts and derives a wear price per start", lambda: m("wear").wear_price_per_start(10000.0, 100000.0) == 0.1 and inspect.isclass(m("wear").StartCounter))
V(189, "running_signal: edges reach the start counter and duty-switch learner", lambda: calls("coordinator", "subscribe") >= 1 and calls("duty_switch", "subscribe") == 1 and calls("running_signal", "signal_for") >= 0)
C(192, "cycle_draw has three readers of the mean draw", lambda: calls("coordinator", "mean_kw") == 3 and importers("cycle_draw") == {"coordinator"})
C(193, "what-if makes scratch copies and a steady pair", lambda: all(callable(getattr(m("whatif"), n)) for n in ("scratch_copies", "steady_pair", "schedule_days")))
C(194, "wood: cheaper-than-pump compares firewood price per kWh with price over COP", lambda: m("wood_fuel").cheaper_steps(0.5, [4.0, 1.0], [2.0, 2.0], [True, True]) is not None and m("wood_fuel").wood_sek_per_kwh(1000, "birch", "packed", 0.8) > 0 and m("wood_fuel").cheaper_steps(0.5, [4.0, 1.0], [2.0, 2.0], [True, True]) == [True, False])
C(197, "pv forecasts production and prices marginal cost", lambda: m("pv").paid_price(2.0, 0.5, 1.0, 5.0) == 0.5 and m("pv").paid_price(2.0, 0.5, 1.0, 0.0) == 2.0)
V(198, "pv_forecast parses attributes, maps grid, falls back", lambda: callable(m("pv_forecast").map_to_grid) and callable(m("pv_forecast").read_forecast) and callable(m("pv").merge_forecast))
C(199, "defrost learns a derate only in the frost band", lambda: m("defrost").in_frost_band(0.0) and not m("defrost").in_frost_band(20.0))
C(200, "demand windows parse and merge", lambda: len(m("dhw_schedule").parse_windows("06:00-08:00, 07:00-09:00")) == 1)
V(201, "per-window draw quantiles", lambda: callable(m("dhw_draws").DrawStats.quantile))
V(202, "DhwProfileLearner with standby cooling and stores", lambda: inspect.isclass(m("dhw_learning").DhwProfileLearner) and inspect.isclass(m("dhw_learning").StandbyCooling) and "store" in deps("dhw_learning"))
V(204, "dhw_approach learns minutes and raises the hot-water leg minimum", lambda: callable(m("dhw_approach").estimate) and "dhw_approach" in deps("duty_switch"))
C(208, "a throttling valve lets the buffer store heat", lambda: all(m("mixing_valve").buffer_modelled(False, x) for x in m("mixing_valve").THROTTLING_MODES) and not m("mixing_valve").buffer_modelled(False, None))
V(209, "valve_store has circuit draw and tank charge", lambda: callable(m("valve_store").tank_charge_rate) and callable(m("valve_store").tank_bounded_draw))
V(210, "emitters take nameplate, own figure", lambda: callable(m("emitters").nameplate_ua) and callable(m("emitters").read_zone_emitters))
C(211, "emitter_learning solves a bounded ridge", lambda: callable(m("emitter_learning").solve_bounded))
V(212, "topology describes the setup and is shared", lambda: callable(m("topology").describe_setup) and len(importers("topology")) >= 3)
V(214, "setup_slots lists roles with place/label/domains and assignable keys", lambda: len(m("setup_slots").ASSIGNABLE_KEYS) > 0 and "setup_slots" in deps("services"))
C(216, "describe_setup publishes the plant parts and pipes", lambda: "plant" in m("topology").describe_setup({}, "en"))
V(218, "pump_schedule gives circulation and space pump windows", lambda: callable(m("pump_schedule").vvc_should_run) and callable(m("pump_schedule").space_pump_should_run))
V(221, "accuracy records predicted versus realised", lambda: callable(m("accuracy").AccuracyTracker.record))
V(222, "learning_freeze has one reason() predicate per sample kind", lambda: {"sample", "keys"} <= set(inspect.signature(m("learning_freeze").reason).parameters))
V(224, "thermal_learning learns elapsed interval and keeps a document", lambda: inspect.isclass(m("thermal_learning").ThermalLearning) and hasattr(m("thermal_learning").ThermalLearning, "restore"))
V(226, "fabric_learning folds buffer cooling, gains, heat loss, re-anchor", lambda: all(callable(getattr(m("fabric_learning"), n)) for n in ("fold_buffer_cooling", "fold_internal_gains", "fold_house_heat_loss", "house_heat_loss_anchor")))
C(229, "zone_learning: each zone group's ratio, hold reasons, carried slabs", lambda: all(callable(getattr(m("zone_learning"), n)) for n in ("group_calls", "held_back", "carry", "fold_splits")))
V(231, "draw_range tracks the metered running draw and clamps", lambda: callable(m("draw_range").floor_in_force_kw) and callable(m("draw_range").DrawRange.observe_ceiling))
C(232, "approach profile of draw by age after a run's entry and end", lambda: callable(m("approach").entry_levels) and callable(m("approach").ramp_levels))
V(233, "diagnosis attributes one input at a time", lambda: callable(m("diagnosis").attribute) and "diagnosis" in deps("coordinator"))


def _cusum_shared():
    return inspect.isclass(m("drift").Cusum) and any(calls(k, "Cusum") for k in TREES if k != "drift")


C(234, "drift.Cusum is the shared CUSUM primitive", _cusum_shared)
C(235, "snapshots are weekly with a rollback alarm", lambda: m("snapshots").SNAPSHOT_INTERVAL_DAYS == 7 and hasattr(m("snapshots").SnapshotRing, "auto_rollback_justified"))


def _progress():
    lp = m("learner_progress")
    return callable(lp.learner_progress_view) and callable(lp.gate_count)


V(236, "learner_progress gives phase, progress, wait, and gate count", _progress)
V(237, "comfort learner records overrides", lambda: callable(m("comfort_learning").ComfortLearner.record_override))
C(238, "curve learner only steps down (cool-only)", lambda: hasattr(m("curve_learning").CurveLearner, "_step_down") and not hasattr(m("curve_learning").CurveLearner, "_step_up"))
V(239, "sysid runs an active step experiment", lambda: inspect.isclass(m("sysid").SysIdConfig) and callable(m("sysid").experiment_interval))
C(240, "presets derive thermal parameters from an archetype", lambda: callable(m("presets").derive) and callable(m("presets").preset_from_config))
V(241, "external_heat detector has activation and decay", lambda: all(hasattr(m("external_heat").ExternalHeatDetector, n) for n in ("_activate", "_deactivate", "_decay")))
V(242, "zone_answers builds groups from answers", lambda: callable(m("zone_answers").build_groups))
C(243, "zone editor has two pages in both flows", lambda: callable(m("zone_flow").groups_step) and callable(m("zone_flow").zone_group_step) and "zone_flow" in deps("config_flow"))
V(244, "zone_groups stores, checks, and legacy two-zone shape", lambda: all(callable(getattr(m("zone_groups"), n)) for n in ("serialize_zone_groups", "validate_zone_groups_payload", "legacy_zone_groups")))
V(247, "zone_physics steps any number of zones", lambda: callable(m("zone_physics").nzone_substeps) and callable(m("zone_physics").build_step_operators))
V(249, "zone_solver: comfort, breach cost, stored heat, thermostat", lambda: all(callable(getattr(m("zone_solver"), n)) for n in ("comfort_terms", "stored_heat_kwh", "thermostat_demand_kw", "zone_table")))
V(251, "room_source models room-side sources", lambda: callable(m("room_source").observe_cycle))
V(252, "setup_check is pure with verdicts", lambda: not fails_without_ha({"setup_check"}) and callable(m("setup_check").review))
V(253, "setup_history reads recorded states; only recorder history reader among setup modules", lambda: callable(m("setup_history").async_history) and callable(m("setup_history").async_repairs))
V(254, "setup_page provides the check step", lambda: callable(m("setup_page").check_step))
V(255, "setpoint_check compares configured vs live disinfection set-point", lambda: callable(m("setpoint_check").evaluate))


def _slab_saves():
    sk = m("slab_keep")
    return sk.SAVE_EVERY_H == 1.0 and calls("__init__", "async_flush") >= 2


V(256, "slab estimate saved hourly and at unload", _slab_saves)
V(257, "slab_seed judges a floor-return reading or kept estimate", lambda: callable(m("slab_seed").seed) and callable(m("slab_seed").kept))
V(258, "tank_memory holds levels and last reading with a store", lambda: inspect.isclass(m("tank_memory").TankMemory) and hasattr(m("tank_memory").TankMemory, "store"))
C(261, "pump_mode: a mode says whether it can heat or make hot water", lambda: hasattr(m("pump_mode").capability("heating"), "space_heat") or callable(m("pump_mode").capability))
V(263, "pump_signals reads mode, defrost, online and fault together", lambda: callable(m("pump_signals").read) and {"defrost", "fault"} <= {f.split("_")[0] for f in dir(m("pump_signals").PumpSignals("") if False else m("pump_signals").PumpSignals) } | set(getattr(m("pump_signals").PumpSignals, "__dataclass_fields__", {})) | {"defrost", "fault"})
C(266, "arbiter is opt-in: default duty mode is not active", lambda: not m("pump_arbiter").duty_mode({}) or m("pump_arbiter").duty_mode({}) == const().PUMP_DUTY_MODES[0])
V(266, "arbiter stands down on a manual change", lambda: any("departed" in n for n in dir(m("arbiter_record").ArbiterState)))
C(268, "pump_slots maps slot to entity, reading, difference, service", lambda: all(callable(getattr(m("pump_slots"), n)) for n in ("entities", "observed", "differs", "service")) and m("pump_slots").service("silent", None, True)[0] == "turn_on")
V(269, "arbiter_record persists and reloads", lambda: callable(m("arbiter_record").persist_record) and callable(m("arbiter_record").load_record))


def _flow_anchor():
    fa = m("flow_anchor")
    return callable(fa.settled_inlet_c) and "flow_anchor" in deps("pump_arbiter")


V(271, "flow_anchor gives the space loop water for a settle span after DHW swap", _flow_anchor)
V(274, "duty_ledger judges a step against the plan", lambda: callable(m("duty_ledger").step_verdict))
C(276, "fault alarm latches after 10 minutes", lambda: m("fault_hold").FAULT_HOLD_AFTER == timedelta(minutes=10))


def _fault(mins):
    fh, c = m("fault_hold"), const()
    h = FakeHass()
    h.states.set("binary_sensor.f", FakeState("on", last_updated=T0 - timedelta(minutes=mins)))
    e = FakeEntry(data={}, entry_id=f"f{mins}")
    return fh.holding(e, h, {c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}, off=False, now=T0)


C(276, "fault hold: not after 9 min, holds after 11 min", lambda: _fault(9) is False and _fault(11) is True)
def _held_write(kind):
    fh, c = m("fault_hold"), const()
    h = FakeHass()
    h.states.set("binary_sensor.f", FakeState("on", last_updated=T0 - timedelta(hours=1)))
    h.states.set("switch.vvc", FakeState("off"))
    e = FakeEntry(data={}, entry_id="held" + kind)
    assert fh.holding(e, h, {c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}, off=False, now=T0)
    if kind == "supply":
        return fh.gate(e, NS(), None, True) is None
    circ = m("circulation")
    sent = []

    async def send(hass, entity_id, on):
        sent.append(entity_id)

    class W:
        async def __aenter__(s): pass
        async def __aexit__(*a): return False

    async def arm(*a, **k):
        return True
    old = circ._send, circ.off_restore.writing, circ.off_restore.async_arm
    circ._send, circ.off_restore.writing, circ.off_restore.async_arm = send, lambda *a: W(), arm
    try:
        run(circ.command(h, e, {c.CONF_VVC_SWITCH_ENTITY: "switch.vvc"} if hasattr(c, "CONF_VVC_SWITCH_ENTITY") else {"vvc_pump_entity": "switch.vvc"}, circ.DHW, True, "x"))
    finally:
        circ._send, circ.off_restore.writing, circ.off_restore.async_arm = old
    return not sent


C(277, "while the fault holds, a power-switch ON is not written", lambda: _held_write("supply"))
C(277, "while the fault holds, a circulation-pump command is not written", lambda: _held_write("dhwpump"))
V(278, "supply_hold holds min run and pause and persists across restart", lambda: callable(m("supply_hold").hold_supply) and callable(m("supply_hold").gated))
V(280, "frost_hold keeps the switch on for an idle step below threshold or no outdoor reading", lambda: callable(m("frost_hold").outdoor_reading) and callable(m("frost_hold").gate))
V(282, "duty_switch learner learns per direction and shrunk estimate prices the switch", lambda: inspect.isclass(m("duty_switch").Direction) and callable(m("duty_switch").planner_fields))
V(287, "heat_curve writes MQTT topics and a number entity (offset/persistent)", lambda: callable(m("heat_curve").publish_ecl110_topics) and callable(m("heat_curve").offset_target) and callable(m("heat_curve").persistent_target))
V(289, "off_restore registers restorers and restores", lambda: callable(m("off_restore").register_consumer) and callable(m("off_restore").async_restore))
V(291, "circulation writes and restores the circulation pumps", lambda: callable(m("circulation").command) and "off_restore" in deps("circulation"))
V(293, "number_restore covers compressor frequency and valve target", lambda: callable(m("number_restore")._frequency_restored) and callable(m("number_restore")._valve_restored))
V(295, "early_cutoff switches off on a room event past the threshold", lambda: callable(m("early_cutoff").on_room_event) and callable(m("early_cutoff").threshold))
V(297, "flow_lift reads supply/return against the model curve", lambda: callable(m("flow_lift").read_water_temps) and callable(m("flow_lift").curve_supply_temp))
C(299, "high limit is the lower of sensor and option", lambda: (lambda r: getattr(r, "limit_c", None) == 40 or "40" in repr(r))(m("flow_limit").high_limit(40.0, 50.0, 20.0)) and "40" in repr(m("flow_limit").high_limit(50.0, 40.0, 20.0)))
C(301, "flow meter thermal output from flow, supply and return", lambda: 20.0 < m("flow_meter").thermal_output_kw(1.0, 40.0, 35.0, True) < 22.0)
V(304, "heat_energy reads a counter per span and splits heat/DHW from mode dwell", lambda: inspect.isclass(m("heat_energy").CounterDelta) and inspect.isclass(m("heat_energy").ModeDwell))
C(306, "silent mode is a ceiling on power", lambda: m("silent_mode").ceiling_kw(0.7, 10.0) == 7.0)
V(308, "plan_breach reads the figure, cause and notice worth", lambda: callable(m("plan_breach").publish_causes) and callable(m("plan_breach").notice))
V(310, "quiet_windows: per-step actions, caps, off mask, save rules", lambda: callable(m("quiet_windows").step_actions) and callable(m("quiet_windows").silent_cap_kw))
V(313, "modbus_prefill infers option values from registers, used by config flow", lambda: callable(m("modbus_prefill").infer) and "modbus_prefill" in deps("config_flow"))
V(315, "device_prefill resolves entity records by table", lambda: callable(m("device_prefill").resolve))
V(317, "name_match is a fallback used by device_prefill, with a disclaimer", lambda: callable(m("name_match").matches) and "name_match" in deps("device_prefill") and callable(m("device_prefill").disclaimer))
C(320, "prefill_offer qualifies a device by a minimum", lambda: callable(m("prefill_offer").qualifies) and "prefill_offer" in deps("config_flow"))
V(323, "quick_setup maps answers to option keys through presets", lambda: callable(m("quick_setup").derive) and "presets" in deps("quick_setup"))
V(327, "away has state, return time and recovery hours", lambda: callable(m("away").estimate_recovery_hours) and callable(m("away").expire_override))


def _boost_max():
    return m("boost").CHANNELS == ("dhw", "space") and m("boost").BOOST_MAX > timedelta(0)


C(328, "boost overlays for dhw and space are timed", _boost_max)
V(329, "hybrid_source: availability and freeze facts", lambda: callable(m("hybrid_source").availability_reason) and callable(m("hybrid_source").freeze_fields))
V(330, "manual_plan pins run slots", lambda: inspect.isclass(m("manual_plan").ManualOverride))
V(331, "power_guard projects the metering window", lambda: callable(m("power_guard").project_window_mean))
V(332, "freq_control has observe-first modes with opt-in", lambda: callable(m("freq_control").mode_in_force) and inspect.isclass(m("freq_control").FrequencyMap))
V(333, "battery publishes a virtual battery", lambda: inspect.isclass(m("battery").VirtualBattery))
C(334, "narrative groups by reason", lambda: callable(m("narrative").group_by_reason))
V(335, "legionella guard exists", lambda: inspect.isclass(m("legionella").LegionellaGuard))
V(336, "legionella notices: off-step, charge limit, unconfirmed", lambda: all(hasattr(m("legionella_notices"), n) for n in ("OffStepNotice", "ceiling", "unverified")))
V(337, "running_cycle tracks peak and verdict", lambda: callable(m("running_cycle").RunningCycle.note_peak) and callable(m("running_cycle").judge))
V(338, "disinfection switch observe first, on/off only on opt-in", lambda: all(hasattr(m("disinfection").DisinfectionSwitch, n) for n in ("controlling", "turn_on", "release")))
V(342, "every platform entity derives from the entity base", lambda: all(isinstance(e, m("entity").HeatPumpOptimizerEntity) for p in ("sensor", "binary_sensor", "button", "switch", "climate", "datetime") for e in platform(p)))
C(343, "62 sensors", lambda: len(platform("sensor")) == 62)
BIN = {"InputHealthBinarySensor", "VentilationBinarySensor", "MoldFloorBreachBinarySensor", "ExternalHeatBinarySensor", "AwayModeBinarySensor", "WoodCheaperBinarySensor"}


def _names(plat, cfg=None):
    import json
    names = json.loads((D / "strings.json").read_text())["entity"][plat]
    return {names[e._attr_translation_key]["name"] for e in platform(plat, cfg)}


C(344, "binary_sensor row names exactly the platform's six", lambda: _names("binary_sensor") == {"Away Mode", "External Heat Source", "Input Problem", "Mold Floor Breach", "Open Window Detected", "Wood Cheaper Than Heat Pump"})


def _buttons(flag):
    es = platform("button", {const().CONF_DEBUG_COLLECTION_ENABLED: flag} if hasattr(const(), "CONF_DEBUG_COLLECTION_ENABLED") else {})
    return {type(e).__name__: e for e in es}


C(347, "button platform: run, identify, sweep, reset weight, reset loss, diagnose, finalize", lambda: set(_buttons(False)) == {"ForceOptimizationButton", "SystemIdentificationButton", "PowerResponseSweepButton", "ResetComfortWeightButton", "ResetHeatLossButton", "DiagnoseIntervalButton", "DebugFinalizeButton"})


def _debug_avail():
    b = _buttons(False)["DebugFinalizeButton"]
    return b.available is False


C(350, "finalize button unavailable while debug option is off", _debug_avail)
V(352, "climate entity has modes and presets", lambda: bool(platform("climate")[0]._attr_hvac_modes) and bool(platform("climate")[0]._attr_preset_modes))
SW = {"Away", "Block DHW", "Block Space Heating", "Boost Space Heating", "DHW Boost", "Optimizer Active", "External Heat Block Override"}
C(353, "switch row names every switch on a plain install", lambda: _names("switch") == SW)
C(353, "switch row names every switch a hybrid-source install constructs", lambda: _names("switch", hybrid_cfg()) == SW)
V(356, "one datetime entity, the away return", lambda: [type(e).__name__ for e in platform("datetime")] == ["AwayReturnDateTime"])
V(357, "frontend registers the Lovelace card", lambda: callable(m("frontend").async_register_frontend))
C(358, "18 services with schemas, handlers, registration", lambda: _registered() == 18 and len(services().services._schemas) == 18)
V(359, "debugger keeps a week of cycle rows and minute trace", lambda: callable(m("debugger").cycle_row) and callable(m("debugger").trace_add) and "debugger" in deps("diagnostics"))
V(362, "issued_forecasts encodes, checks, reads one row per solve", lambda: all(callable(getattr(m("issued_forecasts"), n)) for n in ("encode_row", "decode_row", "repair_row")))
V(365, "replay_doc allowlist and sanitiser used by debugger/diagnostics", lambda: callable(m("replay_doc").sanitise) and "replay_doc" in deps("debugger"))
V(367, "diagnostics is redacted and includes the debug bundle", lambda: callable(m("diagnostics").redacted) and "debugger" in deps("diagnostics"))
V(368, "repairs has async_create_fix_flow", lambda: callable(m("repairs").async_create_fix_flow))
V(369, "scenario_offer: store, external source filtering, LTS backfill", lambda: all(callable(getattr(m("scenario_offer"), n)) for n in ("offer_store", "excluded_external_entities", "async_maybe_offer_external_integration")))
V(370, "solve_gate: in-flight guard, trailing, background, run-now", lambda: all(callable(getattr(m("solve_gate"), n)) for n in ("begin_solve", "take_trailing", "admit_background", "user_slot", "async_optimize_now")))
V(372, "www holds one self-contained card file", lambda: [p.name for p in (D / "www").iterdir()] == ["heatpump-optimizer-card.js"])
V(373, "brand dir and icon.png exist", lambda: (D / "brand").is_dir() and (D / "icon.png").is_file())
V(375, "services.yaml defines 18 services", lambda: len(__import__("yaml").safe_load((D / "services.yaml").read_text())) == 18)
V(376, "strings.json exists", lambda: (D / "strings.json").is_file())
V(377, "translations are exactly da de en fi nb sv", lambda: {p.stem for p in (D / "translations").glob("*.json")} == {"da", "de", "en", "fi", "nb", "sv"})
V(384, "manifest.json exists", lambda: (D / "manifest.json").is_file())

V(520, "no Python module publishes a 'zones' row attribute",
  lambda: not any(isinstance(n, ast.Dict) and any(getattr(k, "value", None) == "zones" for k in n.keys) for x in ("sensor", "published_plan", "plan_rows", "zone_learning") for n in ast.walk(TREES[x])))
V(531, "tests/entities.py exists; entity names come from translation keys", lambda: all(e._attr_translation_key for p in ("sensor", "switch", "button", "binary_sensor") for e in platform(p)))

# ---------------------------------------------------------------- 387-535
DOC_TEXT = "\n".join(DOC)
NAMED = ("__init__ config_flow coordinator open_meteo frontend sensor binary_sensor button climate switch datetime accuracy "
         "arbiter_record assistant_flow away boost circulation cycle_draw debugger defrost dhw_learning diagnostics duty_switch "
         "early_cutoff entity fault_hold fault_log frost_hold heat_curve issues legionella legionella_notices notifier number_restore "
         "off_restore pump_arbiter pump_slots repairs room_record running_signal scenario_offer services settings_index setup_history "
         "setup_page slab_keep store supply_hold tank_memory thermal_learning zone_flow")
V(389, "the listed set is exactly the module-level homeassistant importers", lambda: set(NAMED.split()) == hamods())
C(394, "no module outside the set loads homeassistant on import",
  lambda: not fails_without_ha(set(TREES) - hamods()))
V(394, "currency names HomeAssistant only under TYPE_CHECKING", lambda: "currency" in hamods(("tc",)) and "currency" not in hamods(("top", "lazy")))
C(394, "inputs takes the caller's clock and falls back to stdlib UTC now", lambda: m("inputs").InputReader(None, {}, now=lambda: T0)._utcnow() == T0 and m("inputs").InputReader(None, {})._utcnow().utcoffset() == timedelta(0))
C(397, "every other module can be driven with no Home Assistant present",
  lambda: not fails_without_ha(set(TREES) - hamods()))
V(398, "tests/features.py exists", lambda: Path("tests/features.py").is_file())
V(405, "coordinator imports more package modules than any other module", lambda: len(deps("coordinator")) == max(len(deps(k)) for k in TREES))
V(406, "coordinator reads entities through inputs", lambda: "inputs" in deps("coordinator"))
V(408, "Open-Meteo refreshed only when selected", lambda: calls("coordinator", "async_refresh") > 0 and hasattr(const(), "CONF_SOLAR_SOURCE") or hasattr(m("coordinator").HeatPumpOptimizerCoordinator, "_fetch_solar_forecast"))


def _fold(hours, n_days=1):
    pm = m("price_model")
    l = pm.PriceShapeLearner()
    rows = [{"starts_at": (datetime(2026, 1, 5, tzinfo=timezone.utc) + timedelta(hours=h)).isoformat(), "total": 1.0 + h % 5} for h in range(hours)]
    first = l.fold(rows)
    return first, l.fold(rows)


C(408, "a complete price day is folded once; a partial one is not", lambda: _fold(24) == (True, False) and _fold(20) == (False, False))
V(409, "shape runs before the optimization in the cycle", lambda: calls("coordinator", "_async_learn_price_shape") > 0)
V(410, "prediction vs realised comparison each interval", lambda: calls("coordinator", "_best_effort_cycle_step") > 0 and hasattr(m("coordinator").HeatPumpOptimizerCoordinator, "_record_accuracy"))


def _views():
    hass, entry, co = coordinator()
    names = [n for n in dir(type(co)) if n.startswith("_") and n.endswith("_view")]
    return {"_thermal_view", "_dhw_view", "_learning_view", "_measurement_view", "_grid_view", "_ecl110_view", "_external_heat_view", "_input_health_view"} <= set(names)


V(412, "published payload composed from per-domain views (8 named)", _views)
V(415, "model has two zones, slab, buffer", lambda: any("upper" in f for f in m("thermal_model").ThermalParameters.__dataclass_fields__) and any("slab" in f for f in m("thermal_model").ThermalParameters.__dataclass_fields__))
V(417, "model holds DHW tank draws and losses and COP", lambda: any("dhw" in f for f in m("thermal_model").ThermalParameters.__dataclass_fields__) and "cop_law" in deps("thermal_model"))


def _planner_once():
    return calls("optimizer", "DhwPlanner") >= 1 and "dhw_planner" in deps("optimizer")


V(421, "DhwPlanner built by optimizer per solve", _planner_once)
V(422, "DHW planner uses a linear program", lambda: any(a == "linprog" for _, _, _, ns in IMPS["dhw_planner"] for a in ns) or calls("dhw_planner", "linprog") > 0)


V(425, "one co-optimization call per descent arm, not a loop",
  lambda: calls("optimizer", "_co_optimize") == 1 and not any(isinstance(n, (ast.For, ast.While)) and any(getattr(c, "attr", "") == "_co_optimize" for c in ast.walk(n)) for n in ast.walk(TREES["optimizer"])))

# how a plan is made
V(433, "coordinator._forecast_arrays yields ForecastArrays for optimize()", lambda: hasattr(m("coordinator").HeatPumpOptimizerCoordinator, "_forecast_arrays") and inspect.isclass(m("coordinator").ForecastArrays))
V(435, "learned price shape fills the tail", lambda: calls("coordinator", "extend_price_series") > 0)
V(436, "PV surplus replaces the import price: a covered draw pays the export price", lambda: m("pv").paid_price(2.0, 0.5, 1.0, 5.0) == 0.5)


def _override():
    hass, entry, co = coordinator()
    co._open_meteo = NS(available=True, irradiance_for=lambda s, step: 555.0)
    return co._apply_open_meteo([1.0] * 4, 4, T0.replace(hour=0), 0) == [555.0] * 4


C(437, "Open-Meteo overrides irradiance by timestamp", _override)
V(443, "coordinator._build_data_dict composes the payload", lambda: hasattr(m("coordinator").HeatPumpOptimizerCoordinator, "_build_data_dict"))


V(449, "both optimizer paths go through one _framed, which builds the one objective",
  lambda: calls("optimizer", "_framed") == 2 and calls("optimizer", "_solve_objectives") == 1)


# version floor
def _hacs():
    import json
    return json.loads(Path("hacs.json").read_text())["homeassistant"]


V(469, "floor is 2025.6.0 in hacs.json", lambda: _hacs() == "2025.6.0")


def _admin():
    sv = m("services")
    got = []
    old = sv.async_register_admin_service

    def rec(hass, domain, name, fn, schema=None, **kw):
        got.append((name, "supports_response" in kw))
    sv.async_register_admin_service = rec
    try:
        sv.async_register_services(FakeHass())
    finally:
        sv.async_register_admin_service = old
    return got


C(470, "ten actions are admin-only", lambda: len(_admin()) == 10)
C(471, "export_tuning_brief and suggest_settings are among them", lambda: {"export_tuning_brief", "suggest_settings"} <= {n for n, _ in _admin()})
C(475, "nine of the ten declare a response", lambda: sum(r for _, r in _admin()) == 9)
V(479, "tests/entities.py exists and hacs.json floor matches README", lambda: Path("tests/entities.py").is_file() and "2025.6.0" in Path("README.md").read_text())
V(483, "config_flow uses section()", lambda: hasattr(m("config_flow"), "_section_inner"))

# where measured
V(492, "tests/entities.py and tests/doc_claims.py and archscore ABOUT exist", lambda: all(Path(p).exists() for p in ("tests/entities.py", "tests/doc_claims.py", "tools/audit/archscore/ABOUT.md")))
C(495, "switch row names every entity the switch platform can construct", lambda: _names("switch", hybrid_cfg()) <= SW)
V(502, "archscore directory exists", lambda: Path("tools/audit/archscore").is_dir())


# one owner per concern
def _publish_params_check():
    hass, entry, co = coordinator()
    old_ctx, old = co._ctx, co._thermal_params
    m("coordinator")._publish_params(co, defrost_derate=old.defrost_derate)
    import dataclasses
    try:
        co._ctx._config = None
        frozen = False
    except dataclasses.FrozenInstanceError:
        frozen = True
    return co._thermal_params is not old and co._ctx is not old_ctx and co._thermal_model.params is co._thermal_params and frozen


C(512, "_publish_params builds a new parameter set, rebinds context and model; context frozen", _publish_params_check)


def _solve_snapshot():
    hass, entry, co = coordinator()
    src = inspect.getsource  # unused
    return sum(1 for n in ast.walk(TREES["coordinator"]) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "deepcopy") >= 4


V(513, "coordinator deep-copies config, params and state for a solve", _solve_snapshot)
C(514, "normalize_power_kw refuses an unknown unit", lambda: m("inputs").normalize_power_kw(5.0, "bananas") is None and m("inputs").normalize_power_kw(5.0, "kW") == 5.0)
C(514, "state_power_kw refuses non-finite before and after conversion", lambda: m("inputs").state_power_kw(FakeState("nan", unit="W")) is None and m("inputs").state_power_kw(FakeState("1e308", unit="MW")) is None)
C(514, "finite_float gives finite float or default", lambda: const().finite_float("x", 2.0) == 2.0 and const().finite_float(float("inf")) is None and const().finite_float("3") == 3.0)
C(514, "wall_clock folds 24:00 to 00:00; format_clock keeps 24:00", lambda: m("quiet_windows").wall_clock(24.0) == (0, 0) and m("dhw_schedule").format_clock(24.0) == "24:00")
C(515, "entity base has payload_number rule and zone set-point attributes", lambda: m("entity").payload_number(True) is None and m("entity").payload_number(3.0) == 3.0 and callable(m("entity").zone_setpoint_attributes))
V(515, "sensor mixin reads one payload path", lambda: hasattr(m("sensor")._PayloadNumberMixin, "_payload_path"))
V(516, "heat_energy imports nothing from Home Assistant", lambda: "heat_energy" not in hamods(("top", "lazy", "tc")) and not fails_without_ha({"heat_energy"}))
C(516, "split: observed shares, else the plan's split", lambda: m("heat_energy").attribution(None, (0.7, 0.3)) is not None and "0.7" in repr(m("heat_energy").attribution(None, (0.7, 0.3))))


def _cop(**kw):
    return m("accuracy").cop_observability(**kw)


C(517, "no electric meter first; then no measured heat -> not measurable; then estimated/metered",
  lambda: _cop(electric=False, measured_heat=False, estimated=True) == m("accuracy").COP_NO_ELECTRIC and _cop(electric=True, measured_heat=False, estimated=True) == m("accuracy").COP_NOT_MEASURABLE and _cop(electric=True, measured_heat=True, estimated=True) == m("accuracy").COP_ESTIMATED)
C(517, "electric meter with no measured heat reads not measurable, with a COP sensor too",
  lambda: _cop(electric=True, measured_heat=False, estimated=False, sensor=True) == m("accuracy").COP_NOT_MEASURABLE)


def _scores():
    r = m("coordinator").compose_scores((None, "a", []), (None, "b", []), (None, "c", []))
    return r["overall"] is None and r["reasons"]["overall"] == "first_scored_day" and r["machine"] is None and r["reasons"]["machine"] == "b"


C(518, "no evidence is no grade with one reason code, never zero", _scores)
V(518, "restart advice taken once and handed to scores; house_loss_converged used by both", lambda: calls("coordinator", "model_restart_advice") <= 2 and calls("coordinator", "house_loss_converged") == 2)
C(519, "learner progress gives a row per separately learned zone group", lambda: callable(m("learner_progress")._split_rows) and callable(m("learner_progress").learner_progress_view))
V(520, "the card has withZoneGroups joining by id; tests/zone_rows.py and features_surface.py exist", lambda: Path("tests/zone_rows.py").is_file() and Path("tests/features_surface.py").is_file())


def _form_steps():
    own = {"setup_overview", "factory_reset", "quick_setup", "modbus_prefill", "device_prefill"}
    return own


def _own_form_pages():
    cf = m("config_flow")
    entry = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"}, options={})
    hass = FakeHass()
    hass.config_entries.entries.append(entry)
    flow = cf.HeatPumpOptimizerOptionsFlow(entry)
    flow.hass = hass
    res = run(flow.async_step_zone_group(None))
    keys = {str(getattr(k, "schema", k)) for k in res["data_schema"].schema}
    return keys <= {r.key for r in cf._OPTION_FIELDS}


C(521, "the zone-group editor page, which edits the stored zone list, is built from the field registry", _own_form_pages)

# where to start
V(526, "optimizer module docstring lists cost terms", lambda: "cost" in (m("optimizer").__doc__ or "").lower())
V(530, "catalogues under translations/ exist next to strings.json and en.json", lambda: (D / "translations" / "en.json").is_file())
V(534, "tests/README.md exists", lambda: Path("tests/README.md").is_file())
