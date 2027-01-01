#!/usr/bin/env python3
"""D6-s3: user-visible sentences that production, when driven, contradicts.

Metric: per file, the number of distinct sentences in its text whose stated fact differs from the value the
named production symbol delivers when driven on the state the sentence describes.
Key: a sentence counts only while (a) it stands verbatim in the file and (b) the delivered value contradicts it,
so either an honest text fix or a code fix lowers the count.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/ui_claims.py [--perturb]
Expected (exact): see the RESULT lines in REPORT.md. --perturb patches four symbols in memory so that each
delivers what its sentence says; the en.json count falls by 2, the other three files' counts by 1 each.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud box B3, 4 cores, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, importlib, inspect, json, logging, math, sys, time, traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as N
from unittest import mock
sys.path[:0] = [".", "custom_components", "tests"]
import harness  # noqa: E402,F401  (the suite's Home Assistant stub wiring)
import numpy as np  # noqa: E402

PKG = "custom_components/heatpump_optimizer/"
EN = PKG + "translations/en.json"
M = lambda n: importlib.import_module("custom_components.heatpump_optimizer." + n)
NOW = datetime(2026, 1, 15, 12, tzinfo=timezone.utc)
CHECKS = []


def check(path, sentence, symbol):
    def deco(fn):
        CHECKS.append((path, sentence, symbol, fn))
        return fn
    return deco


# Every check returns (contradicted: bool, delivered: str).
@check(EN, "Choose at least one sensor or switch for this room heat source", "room_source:refusal")
def room():
    c, f = M("const"), M("room_source").refusal
    base = {c.CONF_ROOM_SOURCE_A_KIND: "stove"}
    p = f({**base, c.CONF_ROOM_SOURCE_A_POWER_ENTITY: "sensor.p"})
    s = f({**base, c.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.s"})
    return bool(p) and not s, f"stove with a power sensor chosen: {p}; with a surface sensor: {s}"


@check(EN, "After each scheduled optimization, price one what-if tile", "price_tiles:take")
def tiles():
    p = M("price_tiles"); turn = p.Rotation()
    specs = [("low", {"a": 1.0}), ("high", {"a": 2.0}), ("cap", {"power_cap_kw": 3.0})]
    got = sum(p.take(turn, specs, NOW + timedelta(minutes=30 * i)) is not None for i in range(12))
    return got < 12, f"{got} of 12 half-hourly optimizations priced a tile"


@check(EN, "Frozen: saved mode cannot be modelled on this layout while the switch is on and the source is available",
       "hybrid_source:_freeze_reason")
def freeze():
    h = M("hybrid_source")
    same = [a for a in h._UNMODELLED if h._freeze_reason(True, "hybrid_two_tank", a, None) == "refused_unmodelled"]
    return bool(same), f"the same text while availability is {sorted(same)}"


@check(EN, "heavy floors are counted under slab_thermal_mass instead", "presets:derive")
def heavy():
    p = M("presets")
    r = {s: p.derive(p.BuildingPreset(structure=s, heated_area_m2=100, lower_emitter=p.EMITTER_RADIATORS)) for s in ("timber_slab", "masonry")}
    return all(v["house_thermal_mass"] > 10 * v["slab_thermal_mass"] for v in r.values()), "one-zone radiator house, 100 m2: " + str(
        {s: (round(v["house_thermal_mass"], 2), round(v["slab_thermal_mass"], 2)) for s, v in r.items()}) + " kWh/K as (house, slab)"


@check(EN, "Same grammar as the ordinary windows.", "thermal_model:_holiday_dhw_windows")
def holiday():
    spec = "weekdays 06:00-08:30, weekend 08:00-09:30"
    flat = M("thermal_model")._holiday_dhw_windows({M("const").CONF_HOLIDAY_DHW_WINDOWS: spec})
    wk = M("dhw_schedule").parse_weekly_windows(spec)
    return flat != wk[0] and flat != wk[6], f"ordinary field Mon {wk[0]} Sun {wk[6]}; holiday field {flat} on every day"


@check(EN, "Home Assistant sends the text shown here and the description you type to the AI Task entity", "assistant:_sanitize_reason")
def notes():
    n = len(M("assistant")._sanitize_reason("house " * 100))
    return n < 599, f"599 characters typed, {n} sent"


def _combi():
    k, I = M("tank_memory"), M("inputs").InputReading
    r = [k.tank_levels(True, I("dhw", "sensor.d", value=50.0), I("buffer", None), None, NOW, read_lower=x).buffer for x in (True, False)]
    return r == [None, None], f"combi store, hot-water probe 50 C, no buffer probe: heat-pump side {r}"


check(EN, "unless the buffer is a combi tank whose hot water probe reads", "tank_memory:tank_levels")(_combi)
check(EN, "a fire earns no credit unless a combi tank's hot water probe reads", "tank_memory:tank_levels")(_combi)


@check(EN, "a power switch plus a setpoint and no frequency entity counts as on/off, anything else as modulating", "thermal_model:duty_cycle_realizable")
def switch():
    c, f = M("const"), M("thermal_model").duty_cycle_realizable
    alone, none = f({c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"}), f({})
    return alone is False and none is True, f"power switch with no set-point: modulating={alone}; nothing mapped: modulating={none}"


@check(EN, "its hottest water is then {value} each time", "setup_check:outlet_limit")
def outlet():
    s = M("setup_check"); top = [55.0] * 4 + [45.0] * 8
    e = N(dhw=True, c={"hot_water": 1, "pump_supply": 1}, hot_water=1, set_point=1, max_outlet_c=None)
    with mock.patch.object(s, "_stops", lambda *a: ([5.0] * 12, top)):
        (v,) = s.outlet_limit(e)
    return v.state == s.QUESTION and v.value == 55.0, f"raised with {v.value} C though 8 of 12 runs ended at 45 C"


@check(EN, "One sensor is chosen for two different waters", "setup_check:same_sensor")
def air():
    s = M("setup_check")
    v = [x for x in s.same_sensor(N(entity={"indoor": "sensor.x", "outdoor": "sensor.x"}, apart_return=True, apart_supply=True, one_tank=False)) if x.state == s.QUESTION]
    return bool(v), f"raised for roles {[x.roles for x in v]}: room air and outdoor air"


@check(EN, "only while that schedule has a day set", "modbus_prefill:infer")
def day():
    p = M("modbus_prefill"); row = lambda v: ("sensor.x", str(float(v)), 1.0)
    f = lambda bits: p._hot_water({"r711": row(bits), "r712": row(6 * 256), "r713": row(8 * 256)})[M("const").CONF_DHW_WINDOWS]
    return f(1) is not None and f(0) is None, f"day bits {p._DAY_BITS:#04x}; register 1 (no day bit) suggests {f(1)!r}, register 0 {f(0)!r}"


@check(EN, "not from a reading of your unit - so check them.", "modbus_prefill:infer")
def reading():
    p, c = M("modbus_prefill"), M("const")
    r = [p.infer({"r404": ("number.x", v, 1.0)}, {}).get(c.CONF_DHW_SETPOINT) for v in ("48.0", "52.0")]
    return r == [48.0, 52.0], f"entity reads 48.0 / 52.0, suggestion {r}"


@check(EN, "under House and heating system, to modulating", "config_flow:_MENU_NODES")
def page():
    labels = set()
    def walk(v):
        if isinstance(v, dict):
            for x in v.values(): walk(x)
        elif isinstance(v, str): labels.add(v.strip().lower())
    walk(json.loads(Path(EN).read_text()))
    nodes = {n.label for n in M("config_flow")._MENU_NODES}
    return "house and heating system" not in labels | {n.lower() for n in nodes}, f"no page among {len(nodes)} menu nodes, and no label, has that name"


def _dropped():
    r = M("price_model").prices_from_entity_attributes({"raw_today": [{"start": "2026-01-01T00:00:00+01:00", "value": 5000.0}], "unit_of_measurement": "SEK/kWh"})
    f = M("price_model").PriceFailure
    return isinstance(r, f) and "published no" in str(r), f"raw_today published with one implausible row: {r!s}"


check(EN, "the price entity publishes no today/tomorrow series.", "price_model:prices_from_entity_attributes")(_dropped)
check(PKG + "price_model.py", "Price entity published no today/tomorrow series", "price_model:prices_from_entity_attributes")(_dropped)


@check(PKG + "optimizer.py", "Buffer cap tightened %d step(s); re-solving", "optimizer:_tighten_buffer_caps")
def caps():
    o = M("optimizer"); msgs = []
    h = logging.Handler(); h.emit = lambda r: msgs.append(r.args)
    cls = next(c for c in vars(o).values() if isinstance(c, type) and "_tighten_buffer_caps" in vars(c))
    kw = np.array([5.0, 0.1, 0.1, 0.1]); was = kw.copy(); lvl = o._LOGGER.level
    o._LOGGER.addHandler(h); o._LOGGER.setLevel(10)
    with mock.patch.object(o, "_duty_floor", lambda s: 0.0), mock.patch.object(o, "_taken_kw", lambda *a: 1.0), mock.patch.object(o.runs, "off_under_floor", lambda *a: None):
        cls._tighten_buffer_caps(N(model=None), None, None, None, kw, 0.25, _refused=(np.ones(4), np.zeros(4), np.ones(4)))
    o._LOGGER.removeHandler(h); o._LOGGER.setLevel(lvl)
    said, did = msgs[0][0], int((kw < was).sum())
    return said != did, f"log says {said} tightened, {did} lowered"


@check(EN, "the comfort floor rises by exactly that expected error", "coordinator:_confidence_margins")
def margin():
    c = M("coordinator"); a = M("accuracy").AccuracyTracker()
    a.lead_sigma, a.lead_counts = {12.0: 0.6}, {12.0: 50}
    owner = next(v for v in vars(c).values() if isinstance(v, type) and any("CONFIDENCE_MARGIN_CAP_C" in getattr(getattr(g, "__code__", None), "co_names", ()) for g in vars(v).values()))
    fn = next(g for g in vars(owner).values() if "CONFIDENCE_MARGIN_CAP_C" in getattr(getattr(g, "__code__", None), "co_names", ()))
    ctx = N(_config=N(confidence_margins_enabled=True), _opt_config=N(time_step_minutes=60.0))
    m = fn(N(_ctx=ctx, _accuracy=a), 12)
    return not math.isclose(float(m[-1]), a.sigma(12.0), abs_tol=1e-6), f"expected error {a.sigma(12.0)} C, trust {a.trust()}, floor rise {float(m[-1]):.3f} C"


@check(EN, "Configured: the measured maximum agrees with it", "draw_range:solve_band")
def agrees():
    d, T = M("draw_range"), M("thermal_model")
    p = N(**{**vars(T.ThermalParameters()), "min_electrical_power": 1.0, "max_electrical_power": 4.0})
    cap = T.InstallCapability(writes=frozenset(), measured_power=True, frequency=False)
    r = {}
    for kw in (3.0, 4.0, 8.0):
        with mock.patch.object(d.DrawRange, "learned_max_kw", lambda s, n: kw), mock.patch.object(d, "solve_approach", lambda *a: None):
            r[kw] = d.solve_band(d.DrawRange(), p, cap, 0.0).reason
    return r[8.0] == r[4.0] != r[3.0], f"configured 4 kW; reason by measured maximum: {r}"


@check(EN, "The write is retried on every update", "disinfection:DisinfectionSwitch.turn_on")
def retry():
    d, c = M("disinfection"), M("const"); calls = []
    async def service(*a, **k): calls.append(a); raise RuntimeError("refused")
    sw = d.DisinfectionSwitch({c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.d", c.CONF_DHW_DISINFECTION_MODE: "control"}, service, lambda e: "off")
    on = next(n for n, g in vars(d.DisinfectionSwitch).items() if "ON_ATTEMPTS_PER_BOOST" in getattr(getattr(g, "__code__", None), "co_names", ()) and inspect.iscoroutinefunction(g))
    sw.persist = mock.AsyncMock()
    async def go():
        for _ in range(10): await getattr(sw, on)(dhw_blocked=False)
    asyncio.run(go())
    return len(calls) < 10, f"{len(calls)} writes in 10 updates of one cycle"


@check(EN, "The anti-legionella cycle was due {overdue_days} day(s) ago", "legionella:LegionellaGuard.check_mode_block")
def overdue():
    l = M("legionella"); out = {}
    for h in (1.0, 25.0, 49.0):
        seen = {}
        g = mock.Mock(); g._params.return_value = N(dhw_enabled=True, legionella_cycle_active=True, dhw_legionella_interval_days=7.0); g.due_in_hours.return_value = -h; g.mode_block_notice = None
        with mock.patch.object(l, "set_issue", lambda *a, **k: None, create=True), mock.patch.object(l, "clear_issue", lambda *a, **k: None, create=True):
            try: l.LegionellaGuard.check_mode_block(g, True)
            except Exception: pass
        out[h] = g.mode_block_notice
    return out[25.0] == 2, f"hours overdue -> days stated: {out}"


@check(EN, "no cycle is planned until one opens", "dhw_charges:place_legionella_step")
def stretch():
    off = np.ones(96, bool); off[::4] = False
    i = M("dhw_charges").place_legionella_step(np.arange(96.0)[::-1], 0, 96, off)
    return i is not None, f"longest free run one 15-min step: cycle placed at step {i}"


@check(EN, "the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate", "thermal_learning:ThermalLearning.async_learn_buffer")
def buffer():
    L, v = M("thermal_learning"), M("mixing_valve"); rates = {}
    for mode in (v.MODE_NONE, v.MODE_MANUAL if hasattr(v, "MODE_MANUAL") else "manual"):
        calls = []
        me = mock.MagicMock(); me._last_buffer_temp_sample = 50.0; me._last_buffer_sample_time = None; me._buffer_heating_since_sample = False
        me._ports.action.return_value = {"power": 0.0}; me._ports.frozen.return_value = None
        me._ports.params.return_value = N(mixing_valve_mode=mode, buffer_room_temp=20.0); me.buffer_cooling_rate = 0.3
        import homeassistant.util.dt as dt
        me._last_buffer_sample_time = dt.now() - timedelta(hours=1)
        with mock.patch.object(L, "fold_buffer_cooling", side_effect=lambda *a, **k: calls.append(1)):
            try: asyncio.run(L.ThermalLearning.async_learn_buffer(me, 49.0))
            except TypeError: pass
        rates[mode] = len(calls)
    k = list(rates)
    return rates[k[0]] == 1 and rates[k[1]] == 0, f"folds of one quiet hour by valve mode: {rates}"


@check(EN, "Only these two are reset:", "thermal_learning:ThermalLearning.async_reset")
def reset():
    L = M("thermal_learning"); z = M("zone_learning"); got = []
    me = mock.MagicMock(); me.splits = {L.LOWER: 1, "attic": 1}; me.store.async_wait_for_read = mock.AsyncMock(); me.async_save = mock.AsyncMock()
    me._apply_split = lambda zone, s: got.append(zone); me._void = lambda *a: L.ThermalLearning._void(me, *a)
    with mock.patch.object(L, "reset_joint_gains_moments", lambda s: None):
        asyncio.run(L.ThermalLearning.async_reset(me))
    return "attic" in got, f"loss ratios reset: {got}"


@check(EN, "On its own the learned offset is recorded only.", "pump_arbiter / thermal_model:curve_flow_temp")
def offset():
    T, A = M("thermal_model"), M("pump_arbiter"); r = []
    fn = next(g for g in vars(A).values() if "curve_flow_temp" in getattr(getattr(g, "__code__", None), "co_names", ()))
    for bias in (0.0, 4.0):
        m = T.ThermalModel(T.ThermalParameters(flow_curve_bias=bias, flow_curve_indoor_target=21.0, flow_curve_cop=False))
        r.append(m.curve_flow_temp(-5.0))
    return r[0] is not None and r[1] - r[0] > 3.9, f"supply curve at -5 C with offset 0 / 4 K, pricing off: {r}; written through pump_arbiter.{fn.__name__}"


def _index(current):
    s, cf = M("settings_index"), M("config_flow")
    pages = s.pages_of(cf._MENU_NODES)
    found = s.index(pages, cf._page_schema, {}, current, harness.FakeHass(), [current])
    return found, [p.step for p in pages]


def _zones():
    c = M("const"); found, pages = _index({c.CONF_ZONE_GROUPS: [{"id": "attic"}]})
    hit = [x for x in found if x.step == "zone_groups" or x.key == c.CONF_ZONE_GROUPS]
    return "zone_groups" in pages and not hit, f"{len(found)} settings listed over {len({x.step for x in found})} of {len(pages)} pages; of the zones page: {len(hit)}"


check(EN, "Find a setting searches every page.", "settings_index:index")(_zones)
check(EN, "Every setting on the settings pages and its current value", "settings_index:index")(_zones)


@check(EN, "gave no answer within {minutes} minutes and was restarted", "coordinator:_run_in_process")
def worker():
    c = M("coordinator"); w = c.worker_pipe; starts, kills = [], []
    def boom(*a, **k): raise w.ProcessWorkerTimeout("no answer")
    def ensure(*a, **k): starts.append(1); return mock.MagicMock()
    with mock.patch.object(c, "_ensure_worker", ensure), mock.patch.object(w, "send_job", lambda *a, **k: None), mock.patch.object(w, "read_reply", boom), mock.patch.object(w, "reap_killed", lambda *a, **k: kills.append(1)):
        try: c._run_in_process(len, ((),))
        except w.ProcessWorkerTimeout as err: said = type(err).__name__
    return starts == [1] and kills == [1] and c._PROCESS_WORKER is None, f"{said}: starts {len(starts)} (the job's own), kills {len(kills)}, worker running afterwards: {c._PROCESS_WORKER is not None}"


@check(EN, "Off, hot-water runs record no measured COP.", "thermal_model:InstallCapability.cop_measured")
def sees():
    c, f = M("const"), M("thermal_model").probe_install
    i = f({c.CONF_COP_ENTITY: "sensor.c", c.CONF_COP_SEES_DHW: True, c.CONF_HEAT_METER_SEES_DHW: False})
    return i.cop_measured(True), f"COP sensor covering hot water, this switch off: hot-water run measured={i.cop_measured(True)} (24 of 432 installs, capability_grid.py)"


@check(EN, "The heat pump reports a fault; the plan is suspended", "fault_hold:gate")
def fault():
    f = M("fault_hold")
    with mock.patch.object(f, "consult", lambda *a, **k: True):
        on, off = f.gate(None, N(), None, True), f.gate(None, N(), None, False)
    keeps = "the plan keeps being made" in Path(EN).read_text(encoding="utf-8")
    return on is True and keeps, f"while the hold stands the plan's switch-on passes ({on}), only its switch-off is withheld ({off}); en.json's fault_hold text: the plan keeps being made"


PLATFORM = "tools/policy/platform_antigravity.md"


def _targets(change=None):
    sys.path.insert(0, "tools/audit/seat"); a = importlib.import_module("agy_sync_from_claude")
    def read(repo, ref, rel):
        t = Path(rel).read_text(encoding="utf-8")
        return (t + "\nCHANGED\n" if change == rel else t), ref
    with mock.patch.object(a, "read_source", read), mock.patch.object(a, "discover_rules", lambda *x: []), mock.patch.object(a, "_git_rev", lambda *x: "0" * 40), mock.patch.object(a, "_sources_digest", lambda *x: ("0", "0")):
        return a.compute_targets(Path("."), "REF", Path("/S"), Path("/P"))[0]


@check(PLATFORM, "AUTO-GENERATED from {ref}:dev/governance/roles/orchestrator.md.", "agy_sync_from_claude:compute_targets")
def agy_header():
    k = "skills/hpo-orchestrator/SKILL.md"; was = _targets()[k]
    orch, plat = _targets("dev/governance/roles/orchestrator.md")[k] != was, None
    a = importlib.import_module("agy_sync_from_claude"); real = a.platform_section
    with mock.patch.object(a, "platform_section", lambda *x, **v: real(*x, **v) + "CHANGED"): plat = _targets()[k] != was
    return not orch and plat, f"SKILL.md changes with orchestrator.md: {orch}; with the platform file's section: {plat}"


@check(PLATFORM, "Hand-written, and the only place they are.", "agy_sync_from_claude:compute_targets")
def agy_only():
    a = importlib.import_module("agy_sync_from_claude")
    with mock.patch.object(a, "platform_section", lambda *x, **v: ""): t = _targets()
    own = {k: [l.strip()[:90] for l in v.splitlines() if "ntigravity" in l] for k, v in t.items() if k.endswith("SKILL.md")}
    own = {k: v for k, v in own.items() if v}
    return bool(own), f"Antigravity text generated with the platform file's sections emptied: {own}"


def main():
    t0, c0 = time.process_time(), time.thread_time()
    patches = []
    if "--perturb" in sys.argv:
        pm, o, r = M("price_model"), M("optimizer"), M("room_source")
        real = pm.prices_from_entity_attributes
        patches = [mock.patch.object(r, "refusal", lambda cfg: {}),
                   mock.patch.object(pm, "prices_from_entity_attributes", lambda a, *k, **w: [] if a.get("raw_today") else real(a, *k, **w)),
                   mock.patch.object(o.np, "count_nonzero", lambda a: 1)]
        sys.path.insert(0, "tools/audit/seat")
        patches.append(mock.patch.object(importlib.import_module("agy_sync_from_claude"), "render_policy_rules_skill", lambda *a: ""))
        for p in patches: p.start()
    counts, text, errors = {}, {}, 0
    for path, sentence, symbol, fn in CHECKS:
        if path not in text:
            raw = Path(path).read_text(encoding="utf-8")
            text[path] = json.dumps(json.loads(raw), ensure_ascii=False).replace("\\n", " ") if path.endswith(".json") else raw
        stands = sentence in text[path]
        try: bad, got = fn()
        except Exception as e:
            errors += 1; print("ERROR", fn.__name__, type(e).__name__, str(e)[:300], [(x.name, x.lineno) for x in traceback.extract_tb(e.__traceback__)][-2:], flush=True); continue
        counts[path] = counts.get(path, 0) + (stands and bad)
        print(f"{'FALSE' if stands and bad else 'ok   ' if stands else 'GONE '} {path.split('/')[-1]} [{symbol}] \"{sentence[:90]}\" -- {got}", flush=True)
    for p in patches: p.stop()
    for path, n in counts.items():
        print(f"RESULT false_{path.split('/')[-1].replace('.', '_')}={n} sentences")
    print(f"RESULT errors={errors} checks")
    cpu, thr = time.process_time() - t0, time.thread_time() - c0
    print(f"RESULT thread_factor={cpu / max(thr, 1e-9):.3f} ratio\nRESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={next(int(l.split()[1]) for l in open('/proc/vmstat') if l.startswith('pswpin'))} pages")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
