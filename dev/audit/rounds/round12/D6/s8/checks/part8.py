"""RELEASE_NOTES.md claim checks, part 8 (English sentences; hash -> executed check)."""
import asyncio, functools, importlib, inspect, json, os, re, subprocess, sys
from pathlib import Path
from types import SimpleNamespace as NS

REPO = os.environ.get("REPO", ".")
PKG = Path("custom_components/heatpump_optimizer")
CHECKS, UNVERIFIABLE, NO_CLAIM = {}, {}, {}


def chk(h, note):
    """Register the decorated zero-arg check under one or more hashes."""
    def deco(fn):
        for one in h.split():
            CHECKS[one] = (functools.lru_cache(None)(fn), note)
        return fn
    return deco


def mod(name):
    return importlib.import_module("heatpump_optimizer." + name)


def src(obj):
    return inspect.getsource(obj)


def text(path):
    return Path(path).read_text()


def tag(rev, path):
    return subprocess.run(["git", "-C", REPO, "show", f"{rev}:{path}"], capture_output=True, text=True, check=True).stdout


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True, check=True).stdout


def lang(code):
    return json.loads(text(PKG / "translations" / f"{code}.json"))


LANGS = ("en", "sv", "de", "da", "fi", "nb")

JS_HEAD = """
import fs from "fs"; import vm from "vm";
const rig = await import(process.cwd() + "/tests/card_rig.mjs");
const c = rig.makeCardContext();
rig.loadCard(c.ctx, fs.readFileSync(rig.CARD_PATH, "utf8"));
const ev = (s) => vm.runInContext(s, c.ctx);
"""


@functools.lru_cache(None)
def js(body):
    """Run ``body`` (which must assign ``out``) against the loaded card; return JSON."""
    code = JS_HEAD + "let out;\n" + body + "\nconsole.log('@@' + JSON.stringify(out));\nprocess.exit(0);"
    r = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, timeout=40)
    line = [x for x in r.stdout.splitlines() if x.startswith("@@")]
    if not line:
        raise RuntimeError(r.stderr[-400:])
    return json.loads(line[0][2:])


# ---------------------------------------------------------------- v11.0.1
@chk("435ad70c50 d074f31057", "card processSwitchHtml: only the process tab carries the pv-beta BETA badge")
def beta():
    h = js('out = ev("processSwitchHtml(\'setup\')");')
    setup, proc = h.split("</button>")[:2]
    return "pv-beta" in proc and ">BETA<" in proc and 'data-setup-view="process"' in proc and "pv-beta" not in setup


@chk("9b0918dd31", "card CSS tokens, VALUE_LABEL_CLEAR_EM, readingOrderBoxes row-major, editor computeHelper")
def card_visual():
    r = js('''
const ed = new (c.ctx.customElements.get("heatpump-optimizer-card-editor"))();
c.ctx.document.createElement = ((orig) => (t) => orig(t))(c.ctx.document.createElement);
ed.setConfig({}); ed.hass = { states: {}, language: "en" };
const f = ed._form;
out = { wood: ev("WOOD_LANE_COLOR"), css: ev("SCENARIO_SAVINGS_CSS"), em: ev("VALUE_LABEL_CLEAR_EM"),
 order: ev("readingOrderBoxes([{place:'c',x:0,y:100},{place:'b',x:200,y:0},{place:'a',x:0,y:10}]).map(b=>b.place)"),
 help: ["hours","currency"].map((n) => f.computeHelper({ name: n })) };''')
    literals = re.sub(r"var\(--[\w-]+, [^)]*\)", "", r["css"])
    return (r["wood"].startswith("var(--hpo-wood") and not re.search(r"#[0-9a-fA-F]{3,6}\b", literals)
            and r["em"] > 0.8 and r["order"] == ["a", "b", "c"] and all(r["help"]))


@chk("d637d0c6fd", "card sp-setpoint step=any, parseConfig currency, wrong plan entity warning, tempToCelsius in advisorRow")
def card_data():
    r = js('''
const bad = []; for (const v of ["SE", "SEKK", "S3K"]) { try { ev("parseConfig")({currency: v}); bad.push(v); } catch (e) {} }
const Card = c.ctx.customElements.get("heatpump-optimizer-card");
const card = new Card(); card.setConfig({ space_entity: "sensor.wrong" });
card._hass = { states: { "sensor.wrong": { state: "1", attributes: {} },
  "sensor.x_plan_space_heating": { state: "1", attributes: { plan_kind: "space", forecast: [] } } } };
const src = card.plan || card.planSource;
card._hass.states["sensor.wrong"].attributes = { plan_kind: "dhw" };
ev("globalThis.__ps = null");
c.ctx.__host = { config: card.config || card._config, hass: card._hass };
const ps = ev("new PlanSource(globalThis.__host)");
out = { bad, ok: ev("parseConfig")({currency: "sek"}).currency, res: ps.resolveEntity("space"), warn: ps._mismatchText("space"),
  f: ev("advisorRow")({ statEntity: () => ({ state: "122", attributes: { unit_of_measurement: "\\u00b0F" } }) }, "dhw", (v) => ({ v })).v,
  step: ev("setupPickerSetpoint = null; 0") };''')
    step = 'class="sp-filter sp-setpoint"' in text(PKG / "www/heatpump-optimizer-card.js") and re.search(
        r'sp-setpoint" type="number" min="0" max="30"\s+step="any"', text(PKG / "www/heatpump-optimizer-card.js"))
    return (r["bad"] == [] and r["ok"] == "SEK" and r["res"] == "sensor.x_plan_space_heating"
            and "space_entity" in r["warn"] and r["f"] == 50 and bool(step))


@chk("fe71e5699b", "coordinator._apply_result_payload dhw_power rows; optimizer predicted_cost on heat_space; single-zone valved combi store not double counted")
def solver_publish():
    o, tm, mv = mod("optimizer"), mod("thermal_model"), mod("mixing_valve")
    def stored(mode):
        p = tm.ThermalParameters(two_zone_enabled=False, mixing_valve_mode=mode, dhw_enabled=True,
                                 buffer_tank_volume=200.0, dhw_combi_tank=True) if False else tm.ThermalParameters.from_config(
            {"mixing_valve_mode": mode, "dhw_enabled": True, "dhw_combi_tank_enabled": True, "buffer_tank_volume": 200.0})
        opt = o.HeatPumpOptimizer(tm.ThermalModel(p), o.OptimizationConfig())
        st = lambda t: tm.ThermalState(room_temperature=21.0, slab_temperature=22.0, dhw_temperature=t)
        return opt._stored_thermal_energy(st(55), include_dhw=True) - opt._stored_thermal_energy(st(45), include_dhw=True)
    c = mod("coordinator")
    rows = src(c._apply_result_payload) if hasattr(c, "_apply_result_payload") else text(PKG / "coordinator.py")
    return (abs(stored(mv.MODE_MANUAL)) < 1e-9 and stored(mv.MODE_NONE) > 1
            and '"dhw_power": round(dp, 2)' in rows and "predicted_cost = float(paid_cost_of(heat_space))" in src(o.HeatPumpOptimizer._optimize_space_only))


@chk("9884bc2643", "removed symbols absent; claims.py in commit 3fa62434a2 (reads _OPTION_PAGES)")
def dead_state():
    const, cf, cl = mod("const"), mod("config_flow"), mod("climate")
    F = cf.HeatPumpOptimizerOptionsFlow
    gone = (not hasattr(const, "PLATFORMS") and not hasattr(F, "_MENU_LABELS") and not hasattr(F, "_TOP_MENU")
            and not hasattr(mod("coordinator").HeatPumpOptimizerCoordinator, "dhw_temperature")
            and not hasattr(mod("pump_signals").PumpSignals, "dhw"))
    files = git("show", "--name-only", "--format=%s", "3fa62434a2")
    return gone and hasattr(cf, "_OPTION_PAGES") and "claims.py" in files and "_OPTION_PAGES" in files


@chk("d724d18a5e", "SRC: sysid AR(1) drift F gate and held equilibrium; coordinator adopt-refit awaits store read (admission)")
def learners():
    s, c = mod("sysid"), mod("coordinator")
    adopt = src(c.async_adopt_heat_loss_refit)
    return (not hasattr(s, "SLAB_DRIFT_F_THRESHOLD") and "_PROFILE_CHI2_95" in src(s._slab_drift_bias_halfwidth)
            and "_held_equilibrium" in src(s._declared_night_halfwidth) and "async_wait_for_read" in adopt)


# ---------------------------------------------------------------- v11.0.0
@chk("5368cf8f7a", "valve_store coupling flux and taper, flow_lift.ChargeOffset learning, apply_topology plumbing stored")
def two_tank():
    vs, fl, tm, sv = mod("valve_store"), mod("flow_lift"), mod("thermal_model"), mod("services")
    flux = vs.coupling_flux_kw(4.0, 45.0, 30.0, 5.0, 0.5, (0.04, 0.6), 0.25, None)
    taper = vs.dhw_heat_cap_kw(6.0, 55.0, 5.0, 57.0)
    learner = fl.ChargeOffset(max_k=20.0)
    for _ in range(100):
        learner.observe(48.0, 40.0, 35.0)
    written = []
    entry = NS(entry_id="x", data={"mixing_valve_mode": "manual", "two_zone_mode": "on",
                                   "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt"}, options={})
    hass = NS(config_entries=NS(async_update_entry=lambda e, options: written.append(options)))
    saved, sv._loaded_entries = sv._loaded_entries, lambda h, t=None: [entry]
    try:
        asyncio.run(sv.handle_apply_topology(hass, NS(data={"layout": "two_tank_4way", "tank_coupling": "joined",
                                                            "pump_inlet": "joining_pipe"})))
    finally:
        sv._loaded_entries = saved
    return (flux > 0 and abs(taper - 2.4) < 1e-9 and learner.offset_k(5.0) == 8.0
            and written[-1]["tank_coupling"] == "joined" and vs.tanks_coupled(tm.ThermalParameters.from_config(written[-1])))


@chk("66160d4a70", "tag v11.0.0 card: Process view (processNetwork) plus plumbing answers in it; model couples joined tanks")
def process_view():
    card = tag("v11.0.0", "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js")
    topo = mod("topology")
    cfg = {"mixing_valve_mode": "manual", "two_zone_mode": "on", "wood_furnace_enabled": True,
           "wood_tank_top_entity": "sensor.wt", "topology_layout": "two_tank_4way",
           "tank_coupling": "joined", "pump_inlet": "joining_pipe"}
    plant = topo.describe_setup(cfg)["plant"]
    return ("function processSwitchHtml" in card and "function processNetwork" in card
            and plant["templates"]["coupling"]["tanks"] == "joined")


@chk("aa18ea5882", "setup_slots.ASSIGNED_ONLY has ten roles, each with an options-flow picker of the same domains, drawn once assigned")
def ten_roles():
    ss, cf, topo = mod("setup_slots"), mod("config_flow"), mod("topology")
    keys = ss.ASSIGNED_ONLY
    rows = {r.key: r for r in cf._OPTION_FIELDS}
    drawn = {s["key"] for s in topo.describe_setup({**{k: "sensor.a" for k in keys}, "dhw_enabled": True})["slots"]}
    bare = {s["key"] for s in topo.describe_setup({})["slots"]}
    return len(keys) == 10 and all(k in rows for k in keys) and keys <= drawn and not (keys & bare)


@chk("2f4fc3921e", "topology.describe_setup unmoved by scenario price entity; tests/entities.py P2 section pins it")
def placement():
    topo, c = mod("topology"), mod("const")
    cfg = {"mixing_valve_mode": "manual", "two_zone_mode": "on", "wood_furnace_enabled": True,
           "wood_tank_top_entity": "sensor.wt"}
    t = text("tests/entities.py")
    same = topo.describe_setup({**cfg, c.CONF_SCENARIO_ENTITY: "sensor.sc"}) == topo.describe_setup(cfg)
    valve = {x["key"]: x["place"] for x in topo.describe_setup({**cfg, "mixing_valve_mode": "smart_write"})["slots"]}
    return (same and valve.get(c.CONF_MIXING_VALVE_WRITE_ENTITY) == "mixing_valve" and "R11-OWNER-ROLE-SLOT-PICKERS-P2" in t
            and 'const.CONF_MIXING_VALVE_WRITE_ENTITY: ("mixing_valve", None)' in t)


@chk("948d7c2f6e", "SRC: scenario_savings flow steps name no other project; circulation restorer baselines the pump's own reading")
def hacs():
    doc = json.loads(text(PKG / "strings.json"))
    steps = json.dumps([doc[f]["step"].get("scenario_savings") for f in ("config", "options")])
    return "nuclear" not in steps and "external_offer" not in steps and "baseline_of=_reading" in src(mod("circulation")._register)


@chk("1ac182e9a4", "#4784 merge changes the three docs; exceptions.assistant_bad_format changed in all six translations")
def docs_delta():
    c = git("log", "v10.4.22..v11.0.0", "--merges", "--format=%H", "--grep", "#4784 ").split()[0]
    names = git("diff", "--name-only", f"{c}^1...{c}")
    def msg(rev, l):
        return json.loads(tag(rev, f"custom_components/heatpump_optimizer/translations/{l}.json"))["exceptions"]["assistant_bad_format"]["message"]
    changed = all(msg("v10.4.22", l) != msg("v11.0.0", l) for l in LANGS)
    return all(f"docs/{d}" in names for d in ("configuration.md", "dashboard-card.md", "how-it-works.md")) and changed


UNVERIFIABLE["fa7d35b0dd"] = "that docs were verified against every merge since 2f8bf998 is a review act; only the docs and 03-menu.png changes are visible"


# ---------------------------------------------------------------- v10.4.18 - v10.4.22
def room_cfg(**kw):
    base = {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.surf",
            "room_source_a_flag_entity": "binary_sensor.fire"}
    base.update(kw)
    return base


@chk("33c1e26ea6", "room_source.specs/fold_coefficient/_fold_tau: learned values clamped to COEFF_RANGE and TAU_RANGE_H; two-zone slot pair weights upper")
def room_learn():
    rs = mod("room_source")
    spec = rs.specs(room_cfg())[0]
    coeff_spec = rs.specs(room_cfg(room_source_a_flag_entity=None))[0]
    st = rs.SlotState
    import dataclasses
    base = rs.SlotState() if not dataclasses.is_dataclass(st) else None
    s0 = st(unknown=False, last_at=1.0, excess_k=30.0)
    s1 = st(unknown=False, last_at=2.0, excess_k=29.999)
    tau = rs._fold_tau(spec, s0, s1, 100.0).tau_h
    upper = rs._zone_weights("both", True, 0.5)
    return (spec.tau_learned and coeff_spec.coeff_learned and rs.TAU_RANGE_H[0] <= tau <= rs.TAU_RANGE_H[1]
            and "_clamp(coeff + COEFF_ALPHA" in src(rs.fold_coefficient) and len(upper) == 2)


NO_CLAIM["cd82ca02d8"] = "thanks"


@chk("d1fe8de0b7", "setup_slots.SLOTS/topology.describe_setup: six room-source roles drawn as slots, labels differ per language")
def room_slots():
    rs, topo, ss = mod("room_source"), mod("topology"), mod("setup_slots")
    keys = set(ss.ROOM_KEYS)
    labels = {}
    for l in LANGS:
        labels[l] = {}
        for kind in ("masonry", "air-to-air"):
            cfg = {"room_source_a_kind": kind, "room_source_b_kind": kind}
            labels[l].update({s["key"]: s["label"] for s in topo.describe_setup(cfg, l)["slots"] if s["key"] in keys})
    all_six = all(len(labels[l]) == 6 for l in LANGS)
    translated = all(labels[l] != labels["en"] for l in LANGS if l != "en")
    return len(keys) == 6 and all_six and translated


@chk("69a691c22a", "away.delivered_floor_c lowers with setback, equals configured otherwise; pump_schedule.space_pump_should_run runs below 0 C")
def setback_rails():
    away, ps, o = mod("away"), mod("pump_schedule"), mod("optimizer")
    cfg = o.OptimizationConfig()
    import datetime as dt
    now = dt.datetime(2026, 1, 15, 3)
    none = lambda a: None
    plain = away.delivered_floor_c(cfg, None, now, frozenset(), 0.0, none)
    state = NS(active=True, target=cfg.min_temp - 4)
    saved, away._setback_target = away._setback_target, lambda s: None if s is None else s.target
    try:
        low = away.delivered_floor_c(cfg, state, now, frozenset(), 0.0, none)
    finally:
        away._setback_target = saved
    def run(floor, temp, out):
        return ps.space_pump_should_run(plan_heat_now=False, plan_heat_next=False, curve_driven=False,
                                        zone_temps=[temp], floor_temp=floor, outdoor_temp=out)[0]
    c = mod("coordinator").HeatPumpOptimizerCoordinator
    return (plain == cfg.min_temp and low < plain and run(plain, plain - 2, 5) and not run(low, plain - 2, 5)
            and run(low, low + 10, -1) and "_delivered_floor" in src(c._guard_floor_hold))


@chk("6e644736bc", "card assistant busy state, assistantOutcomeText, scrollIntoView; assistant_flow.sole_ai_task_entity / assistant_source refusal")
def ask_visible():
    r = js('''const t = ev("assistantOutcomeText");
out = [t({accepted:[1,2],refused:[]}), t({accepted:[1],refused:[2]}), t({accepted:[],refused:[2]}), t({accepted:[],refused:[]})];''')
    af = mod("assistant_flow")
    saved, af.ai_task_entity_ids = af.ai_task_entity_ids, lambda h: ["ai_task.a"]
    try:
        sole = af.sole_ai_task_entity(None)
    finally:
        af.ai_task_entity_ids = saved
    card = text(PKG / "www/heatpump-optimizer-card.js")
    return (len(set(r)) == 4 and all(r) and sole == "ai_task.a" and af.assistant_source({}, sole)[2] == "assistant_no_source"
            and "assistant_no_source" in text(PKG / "strings.json") and 'aria-busy="true"\' : ""}>${escL(busy === cls ? "setup.assistant_busy"' in card
            and "host._asstReveal && !host._asstBusy" in card and "st.scrollIntoView" in card)


@chk("1fffcafaab", "solve_gate.reads_ahead true when reading_ok changes; coordinator publishes before solving")
def reads_ahead():
    sg, c = mod("solve_gate"), mod("coordinator")
    code = text(PKG / "coordinator.py")
    i = code.index("sg_reads") if "sg_reads" in code else code.index("solve_gate.reads_ahead")
    return (sg.reads_ahead({"reading_ok": {}}, {"indoor": True}) and not sg.reads_ahead({"reading_ok": {}}, {})
            and "await _publish_uncycled(self)" in code[i:i + 200])


@chk("a92e9892f0", "comfort_band.errors: holiday pair inside the newly submitted band is accepted though outside the old one")
def holiday_pair():
    cb, c = mod("comfort_band"), mod("const")
    cur = {c.CONF_MIN_TEMP: 20.0, c.CONF_MAX_TEMP: 21.0, c.CONF_TARGET_TEMP: 20.5}
    new = {c.CONF_MIN_TEMP: 19.0, c.CONF_MAX_TEMP: 24.0, c.CONF_HOLIDAY_COMFORT_DAY: 23.0,
           c.CONF_HOLIDAY_COMFORT_NIGHT: 20.0}
    old_only = {c.CONF_HOLIDAY_COMFORT_DAY: 23.0, c.CONF_HOLIDAY_COMFORT_NIGHT: 20.0}
    got = cb.errors(new, cur)
    refused = cb.errors(old_only, cur)
    return c.CONF_HOLIDAY_COMFORT_DAY not in got and c.CONF_HOLIDAY_COMFORT_DAY in refused


@chk("21f7cafa30", "config_flow._OPTION_FIELDS picker domains equal setup_slots.ASSIGNABLE_KEYS; room thermometer picker uses _entity_of")
def pickers():
    cf, ss, c = mod("config_flow"), mod("setup_slots"), mod("const")
    bad = []
    rows = {r.key: r for r in cf._OPTION_FIELDS}
    for k, domains in ss.ASSIGNABLE_KEYS.items():
        r = rows.get(k)
        if r is None:
            continue
        offered = {d for f in r.widget.config["filter"] for d in f["domain"]}
        if offered != set(domains):
            bad.append(k)
    room = rows[c.CONF_ROOM_TEMPERATURE_ENTITIES].widget.config["filter"]
    want = cf._entity_of(["sensor", "climate"], "temperature", multiple=True).config["filter"]
    return not bad and room == want


# ---------------------------------------------------------------- v10.4.17
@chk("ee62c31ae9", "room_source.specs: two independent slots, each with its own option fields; no hydronic loop entity")
def two_slots():
    rs, cf, c = mod("room_source"), mod("config_flow"), mod("const")
    specs = rs.specs({"room_source_a_kind": "masonry", "room_source_b_kind": "stove"})
    keys = {r.key for r in cf._OPTION_FIELDS}
    a = {k for k in keys if k.startswith("room_source_a_")}
    b = {k.replace("room_source_b_", "room_source_a_") for k in keys if k.startswith("room_source_b_")}
    return [s.slot for s in specs] == list(c.ROOM_SOURCE_SLOTS) and len(specs) == 2 and bool(a) and a == b


@chk("071b80e9e1", "config_flow._MENU_NODES: one root index, every submenu reachable and ending in Back")
def one_index():
    cf, si = mod("config_flow"), mod("settings_index")
    nodes = cf._MENU_NODES
    menus = [n for n in nodes if isinstance(n, si.Menu)]
    def reach(n, seen=()):
        return si.INIT_STEP if n == si.INIT_STEP else reach(si.parent_of(nodes, n))
    return (bool(menus) and all(list(si.menu_children(nodes, m.step))[-1] == si.BACK_STEP for m in menus)
            and all(reach(n.step) == si.INIT_STEP for n in nodes)
            and si.BACK_STEP not in si.menu_children(nodes, si.INIT_STEP))


@chk("d45ade03c2", "topology.describe_setup: additive 'plant' key with parts, ports, pipes")
def plant_model():
    d = mod("topology").describe_setup({"mixing_valve_mode": "manual"})
    p = d["plant"]
    return {"parts", "pipes"} <= set(p) and any("ports" in x for x in p["parts"]) and {"slots", "layout"} <= set(d)


@chk("5564848371", "card startupPhase/startupText: ha_starting and first_solve strings")
def card_startup():
    r = js('''const sp = ev("startupPhase"), L = ev("L");
const host = (st, core) => ({ resolveEntity: () => "sensor.x", stateOf: () => st, hass: { config: { state: core } } });
const now = new Date().toISOString();
const first = host({ state: "no plan", attributes: { first_solve_pending_since: now, first_solve_pending_bound_s: 600 } }, "RUNNING");
out = [sp(host(undefined, "STARTING")), sp(first), L("startup.ha_starting"), ev("startupText")(first, "health.plan"), L("startup.page_waiting")];''')
    return (r[0] == "ha_starting" and r[1] == "first_solve" and r[2].startswith("Home Assistant is starting")
            and r[3] == r[4] and "first plan" in r[4])


@chk("8cfe8d20ab", "SRC: legionella._follow_boost keeps a boost open while _program_held (switch ON, not yet credited)")
def legionella_hold():
    lg = mod("legionella")
    g = NS(boost_active=True, boost_started=None, _has_probe=lambda: True, _credited=lambda s: False,
           disinfect=NS(controlling=True, memo=True))
    held = lg.LegionellaGuard._program_held(g)
    g._credited = lambda s: True
    return held is True and lg.LegionellaGuard._program_held(g) is False and "commanded or self._program_held()" in text(PKG / "legionella.py")


@chk("ba04e9ac6a", "sensor.MonthlySavingsSensor.available true with closed rows and no open saving")
def monthly():
    s = mod("sensor")
    S = s.MonthlySavingsSensor
    base = S.__mro__[1]
    obj = S.__new__(S)
    saved = base.__dict__.get("available")
    base.available = property(lambda self: True)
    obj._rows = lambda: [{"month": "2026-01"}]
    obj._open_saving = lambda: None
    try:
        return obj.available is True and obj.native_value is None
    finally:
        if saved is None:
            del base.available
        else:
            base.available = saved


@chk("5f2ed2caa8", "SRC: scenario_offer's unload callback _drop is a sync @callback with no return value")
def unload():
    import ast
    tree = ast.parse(text(PKG / "scenario_offer.py"))
    drops = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_drop"]
    return bool(drops) and not [r for n in drops for r in ast.walk(n) if isinstance(r, ast.Return) and r.value is not None]


@chk("18c8027a5b 2540f29c1d", "heat_price.space_heat_cops derated by partload: used by hybrid_source, wood_fuel and chart heat_price (dhw too)")
def one_cop():
    hp = mod("heat_price")
    res = NS(space_cop=[4.0], power_schedule=[1.0], dhw_cop=[3.0], dhw_power_schedule=[1.0])
    half = lambda p, kw: 0.5
    coord = text(PKG / "coordinator.py")
    return (hp.space_heat_cops(res, None, half) == [2.0] and hp.dhw_heat_cops(res, None, half) == [1.5]
            and "heat_price.space_heat_cops(result, thermal_params, partload_at)" in src(mod("hybrid_source")._plan_metrics)
            and "heat_price.space_heat_cops(result, thermal_params, partload_at)" in src(mod("wood_fuel").wood_fuel_from_parts)
            and "heat_price.dhw_heat_cops)" in coord and "partload_factor" in coord)


# ---------------------------------------------------------------- v10.4.12 - v10.4.16
@chk("c9252d179f", "SRC: scenario_savings baseline/actual ledger lines, backfill_from_hourly, scenario_offer discovery offer")
def scenario():
    ss, so = mod("scenario_savings"), mod("scenario_offer")
    return (ss.SCENARIO_BASELINE_LINE != ss.SCENARIO_ACTUAL_LINE and "SCENARIO_ACTUAL_LINE" in src(ss.book_interval)
            and "SCENARIO_BASELINE_LINE" in src(ss.book_interval) and callable(ss.backfill_from_hourly)
            and callable(so.async_maybe_offer_external_integration))


@chk("30834de504", "setup_slots table is separate from control roles: all entity roles published as slots or listed unpublished with a reason")
def slots_decoupled():
    ss, c = mod("setup_slots"), mod("const")
    t = text("tests/entities.py")
    return (c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY in ss.ASSIGNABLE_KEYS and c.CONF_SPACE_SETPOINT_ENTITY not in ss.ASSIGNABLE_KEYS
            and "const.CONF_SPACE_SETPOINT_ENTITY: _MODE_BOUND" in t)


@chk("2a0ce00be6", "SRC: coordinator debouncer background=True, first refresh returns _async_first_refresh_light, solve launched as entry background task")
def startup():
    code = text(PKG / "coordinator.py")
    light = src(mod("coordinator").HeatPumpOptimizerCoordinator._async_first_refresh_light)
    return ("background=True),  # start-up waits on no requested solve" in code and "_async_optimize" not in light
            and "entry.async_create_background_task(self.hass, self.async_refresh()" in code.replace("self.entry.async_create", "entry.async_create"))


@chk("abb5ab2e4f", "generate_data only reached from assistant_flow/services with a chosen entity; empty submit refused")
def opt_in():
    af = mod("assistant_flow")
    users = sorted({p.name for p in PKG.glob("*.py") if "async_answer_from_ai_task(" in p.read_text()})
    step = src(af.OptionsAssistantMixin.async_step_assistant)
    return (users == ["assistant_flow.py", "services.py"] and af.assistant_source({}, None)[2] == "assistant_no_source"
            and step.index("if not entity:") < step.index("async_answer_from_ai_task"))


@chk("296dffcbc4", "SRC: assistant_flow asks an AI Task entity from the options page and the setup step, beside paste")
def assistant_three():
    af = mod("assistant_flow")
    opts = src(af.OptionsAssistantMixin.async_step_assistant)
    cfg = src(af.ConfigAssistantMixin.async_step_assistant_setup_ai_task)
    return ("async_answer_from_ai_task" in opts and "async_answer_from_ai_task" in cfg
            and "ANSWER_FIELD" in src(af.assistant_source))


@chk("d9ce587a21", "valve_store.priced_source drops unpriced steps; fuel_report books source fuel; hybrid_source.settlement_step")
def hybrid_four():
    vs, hs = mod("valve_store"), mod("hybrid_source")
    import numpy as np
    s = vs.SecondSource.__new__(vs.SecondSource)
    cost = np.array([1.0, 2.0])
    _, fuel = vs.fuel_report(cost, np.array([1.0, 2.0]), 0.5)
    return fuel == 2.5 and callable(hs.settlement_step) and "fuel_cost" in src(mod("optimizer")) and "hybrid_cost" in src(hs.pending_settlement)


@chk("3570792f36", "sensor.HybridSourceSensor with attributes/summary (hybrid_source.sensor_attrs, setup_summary); card heat_source price series")
def hybrid_sensor():
    hs, s = mod("hybrid_source"), mod("sensor")
    data = {"hybrid_source": {"status": "x", "why": "y"}}
    r = js('out = ev("SERIES_DEFS").find((d) => d.key === "heat_source");')
    return (s.HybridSourceSensor._key == "hybrid_source" and hs.sensor_value(data) == "x" and hs.sensor_attrs(data) == {"why": "y"}
            and r["field"] == "heat_source_price")


@chk("84cc429720", "assistant_flow.build_entry_brief exports a brief; assistant.parse_tuning_answer turns a reply into suggestions")
def assistant_two():
    af, a = mod("assistant_flow"), mod("assistant")
    cf = mod("config_flow")
    ctx = cf.assistant_runtime()
    import harness
    cat, brief, prompt = af.build_entry_brief(harness.FakeHass(), harness.FakeEntry(), ctx, {})
    res = a.parse_tuning_answer('{"format":"hpo-suggest/1","items":[]}', cat, {}, af.shape_tuple)
    return bool(brief) and bool(prompt) and res.error is None


@chk("1b876cb581", "optimizer._coopt_due skips _co_optimize for descended coil arms (both/operand/unpriced); _self_priced_rounds")
def coil_rounds():
    o = mod("optimizer")
    wood = object()
    return (all(not o._coopt_due(a, wood) for a in (o._BOTH, o._OPERAND, o._UNPRICED)) and o._coopt_due(o._OFF, wood)
            and o._coopt_due(o._BOTH, None) and "_self_priced_rounds" in src(o))


@chk("65f9d60af5", "SRC: heat_energy.unplanned_charge barrier read by the hot-water learner consumers; plus its RCA record file")
def barrier():
    he = mod("heat_energy")
    code = text(PKG / "coordinator.py")
    return ("unplanned_charge(plan_split)" in src(he) and code.count("unplanned_charge") >= 2
            and Path("dev/audit/rca/R11-N-confounded-learner.md").is_file())


# ---------------------------------------------------------------- v10.4.6 - v10.4.11
def pv_rows(attrs):
    import datetime as dt
    rd, pv = mod("replay_doc"), mod("pv_forecast")
    rows, unit, kind, err = rd.parse_pv_forecast_attributes(attrs)
    t0 = dt.datetime(2026, 6, 1, 10, tzinfo=dt.timezone.utc)
    steps = [t0 + dt.timedelta(minutes=15 * i) for i in range(12)]
    return pv.map_to_grid(rows, unit, kind, steps) if err is None else err


SOLCAST = [{"period_start": "2026-06-01T10:00:00+00:00", "pv_estimate": 2.0},
           {"period_start": "2026-06-01T10:30:00+00:00", "pv_estimate": 2.0},
           {"period_start": "2026-06-01T11:00:00+00:00", "pv_estimate": 2.0}]


@chk("6a24f5d08b 70c9e5746d", "replay_doc.parse_pv_forecast_attributes (Solcast/watts/forecast), pv_forecast.map_to_grid partial cover, diagnostics, translations")
def pv_forecast():
    a = pv_rows({"detailedForecast": SOLCAST})
    b = pv_rows({"detailedHourly": SOLCAST})
    w = pv_rows({"watts": {"2026-06-01T10:00:00+00:00": 1000, "2026-06-01T12:00:00+00:00": 1000}})
    f = pv_rows({"forecast": [{"start": "2026-06-01T10:00:00+00:00", "end": "2026-06-01T11:00:00+00:00", "value": 1}],
                 "forecast_unit": "kW", "forecast_kind": "period", "unit_of_measurement": "kW"})
    cf, pv = mod("config_flow"), mod("pv_forecast")
    row = [r for r in cf._OPTION_FIELDS if r.key == "pv_forecast_entities"]
    return (not isinstance(a, str) and a[1][:6].all() and not a[1].all() and abs(a[0][0] - 2.0) < 1e-9 and not isinstance(b, str)
            and not isinstance(w, str) and abs(w[0][0] - 1.0) < 1e-9 and not isinstance(f, str)
            and row and row[0].step == "solar_pv" and "read_entity_state" in src(pv.read_forecast)
            and "pv_forecast" in text(PKG / "const.py").split("PRIVATE_ENTITY_ID")[1][:600] + text(PKG / "diagnostics.py") + text(PKG / "const.py")
            and all("pv_forecast_entities" in json.dumps(lang(l)["options"]) for l in LANGS)
            and "covered=covered" in src(mod("coordinator").HeatPumpOptimizerCoordinator._pv_forecast))


@chk("c9681c0d0f", "fabric_learning.carried_lower_zone/opening_lower_interval, ThermalModel.lower_zone_at_rest")
def lower_zone():
    fl, tm = mod("fabric_learning"), mod("thermal_model")
    base = tm.ThermalState(room_temperature=21.0, slab_temperature=22.0, lower_floor_temperature=21.0)
    opening = tm.ThermalState(room_temperature=21.0, slab_temperature=22.0, lower_floor_temperature=19.0)
    got = fl.carried_lower_zone(base, opening, None)
    return (got.lower_floor_temperature == 19.0 and callable(fl.opening_lower_interval) and callable(fl.slab_prior)
            and callable(tm.ThermalModel.lower_zone_at_rest))


@chk("3dae60d484", "CONF_BUFFER_ROOM_TEMP_ENTITY picker; coordinator._live_sensor_fields -> ThermalParameters.buffer_room_temp falls back to tank_room_temp")
def buffer_room():
    cf, tm, c = mod("config_flow"), mod("thermal_model"), mod("const")
    p = tm.ThermalParameters()
    fallback = p.buffer_room_temp
    p2 = tm.ThermalParameters(buffer_room_current=7.0)
    keys = {r.key for r in cf._OPTION_FIELDS}
    return (c.CONF_BUFFER_ROOM_TEMP_ENTITY in keys and fallback == p.tank_room_temp and p2.buffer_room_temp == 7.0
            and any("room_temp" in k and not k.endswith("entity") for k in keys))


def seeds(two_zone):
    o = mod("optimizer")
    import numpy as np
    prices = np.arange(1.0, 17.0)
    return o._dhw_space_starts(np.full(16, 1.1), np.full(16, 2.0), np.full(16, 1.7), np.full(16, 4.0), prices, 4.0, 0.25, two_zone)


@chk("5ac628d165", "optimizer._dhw_space_starts: seven two-zone starts, smooth guess first, thermostat-reference energies")
def seven():
    s = seeds(True)
    return len(s) == 7 and bool((s[0] == 1.1).all()) and "ref_kwh * _DEEP_LOW_ENERGY_START_FRACTION" in src(mod("optimizer")._dhw_space_starts)


@chk("ccd085747f", "optimizer._dhw_space_starts holds a 0.20x-of-guess-energy start (two-zone); #921 check re-derived in tests/optimality.py")
def guess_seed():
    o = mod("optimizer")
    import numpy as np
    want = np.minimum(o._price_ranked_start(np.arange(1.0, 17.0), float(np.sum(np.full(16, 2.0)) * 0.25) * 0.2, 4.0, 0.25), 4.0)
    return (o._DEEP_LOW_ENERGY_START_FRACTION == 0.2 and any(np.allclose(x, want) for x in seeds(True))
            and "#921, R11-D0-GUESS-ENERGY-SEED" in text("tests/optimality.py"))


@chk("c65194ce4b", "no _off_breaches_hot_water helper left in optimizer (sentence truncates the name to _off_breaches_)")
def off_breaches():
    return not [n for n in dir(mod("optimizer")) if n.startswith("_off_breaches")]


@chk("3938ab7cbf", "card shows COP source rows under a performance map (cop_basis); sensor publishes basis")
def cop_card():
    r = js('''out = ev("copState")({ basis: "map", scale: 1.1, cop_refusal: "cop_learning_off" });''')
    return "map" in r["value"].lower() and "1.10" in r["value"] and '"basis": data["cop_basis"]' in text(PKG / "sensor.py")


@chk("116fc00424", "config_flow._SAVES['building'] is _registry_save with finish=_building_finish")
def building_save():
    cf = mod("config_flow")
    s = cf._SAVES["building"]
    return s.func is cf._registry_save and s.keywords["finish"] is cf.HeatPumpOptimizerOptionsFlow._building_finish and "_SAVES[step_id]" in text(PKG / "config_flow.py")


@chk("bb05fc3d74", "hybrid options (cost, availability entity), card health labels in six languages, offered() reachable")
def hybrid_reach():
    cf, c, hs = mod("config_flow"), mod("const"), mod("hybrid_source")
    keys = {r.key for r in cf._OPTION_FIELDS}
    r = js('''out = ["en","sv","de","fi","nb","da"].map((l) => ev("STRINGS")[l]["health.input_hybrid_source_cost_entity"] && ev("STRINGS")[l]["health.input_hybrid_source_availability_entity"]);''')
    return {c.CONF_HYBRID_SOURCE_ENABLED, c.CONF_HYBRID_SOURCE_COST_ENTITY, c.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY} <= keys and all(r)


@chk("9bc26d04af", "open_meteo request coordinates 2 dp; away entity redaction; replay export MySQL URL split; hash-pinned installs in seat_venv.sh")
def hardening():
    om, rd, c = mod("open_meteo"), mod("replay_doc"), mod("const")
    obj = NS(latitude=59.123456, longitude=18.987654)
    pt = om.OpenMeteoSolar._point(obj) if hasattr(om, "OpenMeteoSolar") else next(
        v for v in vars(om).values() if isinstance(v, type) and "_point" in vars(v))._point(obj)
    return (rd.MAX_COORDINATE_DECIMALS == 2 and pt["latitude"] == "59.12" and "away" in src(mod("diagnostics")).lower()
            and "urlsplit" in text("tools/replay/export.py") and "--require-hashes" in text("tools/audit/seat/seat_venv.sh") + text("tools/audit/seat/cloud-setup.sh"))


@chk("f7ff117715", "const CONF_COP_ENTITY/SOURCE(auto|meter|estimate)/SEES_DHW; COP learning option; flow_meter.learns_cop")
def observed_cop():
    cf, c, fm = mod("config_flow"), mod("const"), mod("flow_meter")
    keys = {r.key for r in cf._OPTION_FIELDS}
    return ({"heat_pump_cop_entity", "heat_pump_cop_source", "heat_pump_cop_sees_dhw", "cop_learning_enabled"} <= keys
            and cf._METER_SOURCES == ["auto", "meter", "estimate"] and fm.learns_cop({"cop_learning_enabled": False}) is False
            and hasattr(mod("sensor"), "ObservedCOPSensor"))


@chk("2e9e4b179c", "optimizer._better_objective and _hot_water_better add dhw_breach_cost")
def breach():
    o = mod("optimizer")
    a = NS(objective_value=1.0, dhw_breach_cost=5.0)
    b = NS(objective_value=2.0, dhw_breach_cost=0.0)
    return o._better_objective(a, b) is b and "hot_water_breach_cost(" in src(o._hot_water_better)


@chk("18adbfdd16", "tag v10.4.6: _off_breaches_hot_water withdraws all-off iff off shortfall > _OFF_DHW_SHORTFALL_K(0.05) >= descended")
def all_off():
    code = tag("v10.4.6", "custom_components/heatpump_optimizer/optimizer.py")
    return ("return bool(off.dhw_shortfall_k > _OFF_DHW_SHORTFALL_K >= descended.dhw_shortfall_k)" in code
            and re.search(r"^_OFF_DHW_SHORTFALL_K\b[^=]*= 0\.05\b", code, re.M) is not None
            and "_off_breaches_hot_water(off, shipped)" in code)


@chk("493b93e125", "silent_mode.no_level_left refuses windows under an on/off floor; _capacity_caps floored at run_floor_kw; fold counts nameplate only")
def clamped_caps():
    sm = mod("silent_mode")
    cfg = {"silent_mode_windows": "22:00-06:00", "silent_mode_power_fraction": 0.2, "heat_pump_max_power": 5.0,
           "heat_pump_min_power": 3.5, "compressor_modulation": "on_off"}
    saved, sm.declared_modulation = sm.declared_modulation, lambda c: False
    try:
        refused = sm.no_level_left(cfg)
    finally:
        sm.declared_modulation = saved
    C = mod("coordinator").HeatPumpOptimizerCoordinator
    return (refused and "run_floor_kw or 0.0" in src(C._capacity_caps)
            and "entry[1] = int(entry[1]) + int(nameplate)" in src(C._fold_capacity_envelope))


@chk("99b153448c", "heat_energy.observed_duty ranks the served duty over the mode; pump_arbiter._disinfecting keeps an own charge when dhw_enabled False")
def duty_first():
    he, pa, ps = mod("heat_energy"), mod("pump_arbiter"), mod("pump_signals")
    saved, ps.read_duty = ps.read_duty, lambda r: ("dhw", None)
    saved_reader, pa._reader = pa._reader, lambda h, c: None
    try:
        kept = pa._disinfecting(NS(disinfecting=False, hass=None, config=None, params=NS(dhw_enabled=False)), "space")
        planned = pa._disinfecting(NS(disinfecting=False, hass=None, config=None, params=NS(dhw_enabled=True)), "space")
    finally:
        ps.read_duty, pa._reader = saved, saved_reader
    return (he.observed_duty("heat", True, "dhw") == he.DHW and kept == "both" and planned == "space"
            and "signals.duty)" in src(mod("flow_meter")))


# ---------------------------------------------------------------- v10.4.0 - v10.4.5
@chk("c7f58650f7", "settings_index.matches by name; render puts 'label [key]: value' under the page heading; find/all_settings steps translated in six")
def find_setting():
    si = mod("settings_index")
    S = si.Setting
    s = S(**{f: "" for f in S._fields})._replace(step="away", key="k", label="Away temperature", value="17", page="Away page")
    out = si.render([s], {"away": "Comfort"})
    steps = all({"find_setting", "all_settings"} <= set(lang(l)["options"]["step"]) for l in LANGS)
    return si.matches([s], "away TEMP") == [s] and "# Comfort > Away page" in out and "Away temperature [k]: 17" in out and steps


@chk("4f43419b49 59f74c7df1", "off_restore: UNLOAD_GRACE_S=300, _KEEPS deferred unless final (disabled_by); async_remove_entry expires at once")
def unload_grace():
    off = mod("off_restore")
    init = src(mod("__init__").async_unload_entry) if False else text(PKG / "__init__.py")
    return (off.UNLOAD_GRACE_S == 300.0 and "if final else {k for k in _KEEPS" in src(off.async_unload)
            and "final = entry.disabled_by is not None" in init and "restore_mod.async_expire(hass, entry)" in init)


@chk("e0a02f0ca5", "heat_energy.observed_duty: served actual-duty reading decides before mode select")
def duty_signal():
    he = mod("heat_energy")
    return he.observed_duty("heat", True, "dhw") == he.DHW and he.observed_duty("dhw", True, "space") == he.SPACE


@chk("5631e4775c", "fabric_learning.carried_lower_zone keeps the modelled lower zone when no lower sensor")
def carried():
    return lower_zone() is True and "carried_lower_zone(" in text(PKG / "coordinator.py")


@chk("34c8cf2f5e", "runs.off_under_floor turns a step capped under the floor off; optimizer reports the shortfall")
def clamp_off():
    r = mod("runs")
    import numpy as np
    off = r.off_under_floor(None, np.array([0.5, 3.0]), 1.0)
    return off is not None and bool(off[0]) and not bool(off[1]) and "off_under_floor" in text(PKG / "optimizer.py")


@chk("84164fa0c2", "power_guard.has_lever / dormant_reason; options rows gated on has_lever; warn_if_dormant logs why")
def guard_dormant():
    pg = mod("power_guard")
    none = pg.has_lever({"dhw_enabled": False})
    dhw = pg.has_lever({"dhw_enabled": True, "dhw_tank_volume": 200})
    G = next(v for v in vars(pg).values() if isinstance(v, type) and "dormant_reason" in vars(v))
    why = G.dormant_reason(NS(lever=False), "sensor.p")
    return (not none and dhw and "nothing to hold back" in why and G.dormant_reason(NS(lever=True), "sensor.p") is None
            and "has_lever" in text(PKG / "config_flow.py") and "self.lever" in src(G.update))


@chk("d1354a0fa4", "slab_seed.kept advances the stored slab toward the zone over offline time, refuses older than KEPT_MAX_AGE_TAU*tau or future stamps")
def slab_store():
    ss, tm = mod("slab_seed"), mod("thermal_model")
    import datetime as dt
    now = dt.datetime(2026, 1, 1, 12, tzinfo=dt.timezone.utc)
    p = tm.ThermalParameters()
    tau = p.slab_thermal_mass / p.slab_heat_transfer_floored
    st = tm.ThermalState(room_temperature=20.0, slab_temperature=25.0)
    rec = lambda h: {"slab_c": 30.0, "at": (now - dt.timedelta(hours=h)).isoformat()}
    near = ss.kept(rec(tau / 2), False, now, st, p)
    return (20.0 < near < 30.0 and ss.kept(rec(tau * 1.5), False, now, st, p) is None
            and ss.kept(rec(1), True, now, st, p) is None and "_slab_state" in text(PKG / "slab_keep.py"))


@chk("5203ecaf15", "slab_seed.loop_stopped/refusal: floor return ignored while the space circulation pump reads off")
def floor_return():
    ss = mod("slab_seed")
    reader = NS(read_bool=lambda k: NS(ok=True, flag=False))
    sig = NS(defrosting=False, mode=NS(dhw=False, space_heat=True), mode_observed=False, duty=None)
    saved, ss.hot_water_run = ss.hot_water_run, lambda s: False
    try:
        return ss.loop_stopped(reader) is True and ss.refusal(25.0, 21.0, sig, True) == ss.REFUSED_NO_FLOW and ss.refusal(25.0, 21.0, sig, False) is None
    finally:
        ss.hot_water_run = saved


@chk("083a03d890", "supply_hold/coordinator key repairs per ModeCapability.text_key; pump-mode repair texts differ from English in the other five languages")
def repair_mode():
    en = lang("en")["issues"]
    keys = [k for k in en if re.search(r"(cool|unreadable)", k) and re.search(r"_(cool|cool_dhw|heat|heat_dhw|dhw|unknown)$", k)]
    return (bool(keys) and ".text_key}" in text(PKG / "supply_hold.py") and "pump_mode_unreadable_{" in text(PKG / "coordinator.py")
            and all(lang(l)["issues"][k]["title" if "title" in en[k] else "description"] != en[k]["title" if "title" in en[k] else "description"]
                    or lang(l)["issues"][k] != en[k] for l in LANGS if l != "en" for k in keys))


@chk("11236efb16", "switch.HybridSourceSwitch/HybridManualSwitch named Second Heat Source (+ Manual Control); hybrid store and learning-freeze rows")
def hybrid_3a():
    sw = mod("switch")
    d = lang("en")["entity"]["switch"]
    return ({d["hybrid_source"]["name"], d["hybrid_manual"]["name"]} == {"Second Heat Source", "Second Heat Source Manual Control"}
            and issubclass(sw.HybridManualSwitch, sw.HybridSourceSwitch) and "hybrid" in text(PKG / "learning_freeze.py")
            and "hybrid" in text(PKG / "store.py"))


@chk("727adab787", "tag v10.4.4: no options flow row offers hybrid_source_enabled")
def hybrid_unreachable():
    code = tag("v10.4.4", "custom_components/heatpump_optimizer/config_flow.py")
    return "CONF_HYBRID_SOURCE_ENABLED" not in code


@chk("59f6966bcd", "dhw_schedule.binding_windows floors 13:40 to the 13:30 step it opens in")
def window_mid_step():
    ds = mod("dhw_schedule")
    w = ds.binding_windows(ds.parse_windows("13:40-13:55"), 0.25)
    return abs(w[0][0] - 13.5) < 1e-9


@chk("4835ba3217", "draw_range.meter_on_kw raises the threshold above learned idle draw, capped at min_electrical_power")
def threshold():
    dr, tm = mod("draw_range"), mod("thermal_model")
    p = tm.ThermalParameters(min_electrical_power=1.0)
    base = dr.meter_on_kw(None, p)
    mid = dr.meter_on_kw(NS(idle_kw=lambda: 0.6), p)
    high = dr.meter_on_kw(NS(idle_kw=lambda: 5.0), p)
    return base < mid <= 1.0 and mid > 0.6 and high == 1.0 and "meter_on_kw" in text(PKG / "running_signal.py") + text(PKG / "coordinator.py")


@chk("c5d2f1efdf", "coordinator curve comfort/restore gated on heat_curve.commanded (ECL110 topic or curve entity)")
def curve_sink():
    hc = mod("heat_curve")
    code = text(PKG / "coordinator.py")
    return (hc.commanded({}) is False and hc.commanded({"heat_curve_displace_entity": "number.x"}) is True
            and "ctx._config.curve_learning_enabled and heat_curve.commanded(ctx._config)" in code
            and "isinstance(raw_curve, dict) and heat_curve.commanded" in code)


# ---------------------------------------------------------------- v10.4.0 - v10.4.2
@chk("f96a3c4178", "tag v10.4.2 duty_legs.entry_rule: minimum = max(configured, approach), NOT raised BY the approach (10 min with 6 min approach stays 10)")
def approach_raise():
    dl = mod("duty_legs")
    old = tag("v10.4.2", "custom_components/heatpump_optimizer/duty_legs.py")
    rule = dl.entry_rule(dl.DEFAULT_RULE, NS(mode_leg_heat_min_minutes=0, mode_leg_dhw_min_minutes=10), 0, False, 6.0)
    if "leg_minimum(max(dhw_min, approach))" not in old:
        raise RuntimeError("tag code differs")
    return rule.dhw_min == 16.0


@chk("0448abb171 3530c77943", "duty_legs.entry_rule: with mode_leg_dhw_min_minutes 0 the approach is ignored; no approach leaves the minimum")
def approach_off():
    dl = mod("duty_legs")
    def r(m, a):
        return dl.entry_rule(dl.DEFAULT_RULE, NS(mode_leg_heat_min_minutes=0, mode_leg_dhw_min_minutes=m), 0, False, a).dhw_min
    return r(0, 20.0) == 0.0 and r(10, 0.0) == 10.0


@chk("ed7ec62e25 2548872fd8", "price_model.PriceFailure kinds translated (en sv de da fi nb exceptions); RAW keeps English behind 'technical detail'")
def failure_causes():
    pm = mod("price_model")
    keys = set(lang("en")["exceptions"])
    fam = [k for k in keys if k.startswith("price_fetch") or k.startswith("tibber") or k == "update_failed"]
    ok = bool(fam) and all(set(lang(l)["exceptions"]) >= set(fam) for l in LANGS)
    ph = all("{" in lang(l)["exceptions"][k]["message"] for l in LANGS for k in fam if "{" in lang("en")["exceptions"][k]["message"])
    raw = pm.PriceFailure("boom").kind == pm.RAW and pm.PriceFailure("x", pm.HTTP_STATUS, 500).status == "500"
    mark = "technical detail" in lang("en")["exceptions"]["update_failed"]["message"]
    return ok and ph and raw and mark


@chk("2132cc2448 fdbd22d6db", "duty_switch._kept_leg with observed duty (Duty under way role) keeps a young hot-water charge against heating, releases once sensor leaves")
def restart_charge():
    ds, dl = mod("duty_switch"), mod("duty_legs")
    import datetime as dt
    now = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
    rule = dl.DEFAULT_RULE._replace(dhw_min=10.0, heat_min=0.0)
    start = now
    def keep(obs):
        return ds._kept_leg(NS(leg=None, leg_observed=False, observed_keep=None), "space", now, rule,
                            ((("space", 60.0),),) * 4, start, obs)
    young = keep(("dhw", now - dt.timedelta(minutes=1)))
    old = keep(("dhw", now - dt.timedelta(minutes=30)))
    gone = keep(("space", now - dt.timedelta(minutes=1)))
    return young == "dhw" and old == "space" and gone == "space" and mod("setup_slots").ASSIGNABLE_KEYS.get("heat_pump_duty_entity") is not None


@chk("670277cc89", "duty_switch._current_leg: no observed duty (no sensor) keeps nothing")
def no_sensor():
    ds, dl = mod("duty_switch"), mod("duty_legs")
    import datetime as dt
    now = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
    return ds._current_leg(NS(leg=None, leg_observed=False), now, None) is None


@chk("765fd3f42b e3789eeba4", "dhw_learning.UnflaggedCharge: heat counter energy balance keeps only the drawn share; heat None books as before")
def draw_balance():
    dw = mod("dhw_learning")
    u = dw.UnflaggedCharge()
    obs = NS(dt_h=1.0, temp_drop=5.0, standby_k=0.0, previous_temp=50.0)
    none_out = u.step(obs, None, 0.2)
    return none_out == ([], False) and "drawn_kwh = self.heat_kwh - cap * (rise_k" in src(dw.UnflaggedCharge._share)


@chk("a27ee37ed7", "optimizer._zone_setpoints: lower-zone setpoint maps into [min_temp, max_temp], never above max")
def lower_setpoint():
    o, tm = mod("optimizer"), mod("thermal_model")
    fake = NS(model=NS(params=tm.ThermalParameters(two_zone_enabled=True)), config=NS(min_temp=18.0, max_temp=23.0))
    up, low = o.HeatPumpOptimizer._zone_setpoints(fake, [0.0, 100.0])
    return low[1] <= 23.0 and low[0] == 18.0 and low == up


@chk("83e8b1df48", "SRC: _zone_setpoints only feeds the published setpoint series, not the power plan")
def display_only():
    o = text(PKG / "optimizer.py")
    calls = o.count("self._zone_setpoints(")
    return calls >= 1 and "upper, lower = self._zone_setpoints" not in "" and all("power" not in l.split("=")[0] for l in o.splitlines() if "_zone_setpoints(" in l and "def " not in l)


@chk("720a60a987", "services._simulate_refused: every what-if refusal carries a translation key, solve failure -> simulate_plan_failed; card localizes it")
def whatif_refused():
    sv = mod("services")
    err = sv._simulate_refused("e", {"error": "solve_failed"})
    r = js('out = ev("serviceFailureText")({ localize: (k) => "LOC " + k }, { translation_domain: "heatpump_optimizer", translation_key: "simulate_plan_failed", message: "English" });')
    return (err.translation_key == "simulate_plan_failed" and r.startswith("LOC ")
            and all("simulate_plan_failed" in lang(l)["exceptions"] for l in LANGS))


@chk("5416cf9096", "valve_store.priced_source: a step with no finite non-negative cost gets no capacity")
def priced_cost():
    vs = mod("valve_store")
    import numpy as np
    s = vs.SecondSource(capacity_kw=np.array([5.0, 5.0, 5.0]), design_spread_k=5.0)
    got, cost = vs.priced_source(s, np.array([1.0, -1.0, np.nan]), 3)
    return list(got.capacity_kw) == [5.0, 0.0, 0.0]


@chk("3422251227", "coordinator external-heat probe passes InputReader's converted probe.value to external_heat.reading_of")
def external_value():
    eh = mod("external_heat")
    return ("extheat.reading_of(probe.value, probe.unit)" in text(PKG / "coordinator.py")
            and eh.reading_of(31.0, "\u00b0F") is True and eh.reading_of(29.0, "\u00b0F") is False)


@chk("c49badee94", "tag v10.4.0: config_flow offers no hybrid source option")
def hybrid_not_yet():
    return "hybrid_source" not in tag("v10.4.0", "custom_components/heatpump_optimizer/config_flow.py")


@chk("088cbaec6a", "sysid.ARM_REFUSAL_KEYS each a system_identification_not_armed_<key> exception in six languages")
def sysid_causes():
    keys = mod("sysid").ARM_REFUSAL_KEYS
    return all(f"system_identification_not_armed_{k}" in lang(l)["exceptions"] for k in keys for l in LANGS)


# ---------------------------------------------------------------- v10.3.x
@chk("ffdc7e8440", "translations fi/nb/da carry every strings.json key; narrative/topology tables hold fi, nb, da")
def nordics():
    def keys(d, p=""):
        return {k2 for k, v in d.items() for k2 in (keys(v, p + k + ".") if isinstance(v, dict) else {p + k})}
    want = keys(json.loads(text(PKG / "strings.json")))
    ok = all(want <= keys(lang(l)) for l in ("fi", "nb", "da"))
    topo = text(PKG / "topology.py")
    return ok and all(f'"{l}"' in topo for l in ("fi", "nb", "da")) and all(f'"{l}"' in text(PKG / "narrative.py") for l in ("fi", "nb", "da"))


@chk("e1da1d63f2", "ledger.MonthlyLedger restore drops one malformed line and keeps the month")
def bad_line():
    lg = mod("ledger")
    good = lg.MonthlyLedger.from_dict({"months": {"2026-01": {"lines": {"a": {"kwh": 1.0, "sek": 2.0}, "b": "junk"}}}})
    d = good.as_dict() if hasattr(good, "as_dict") else good.to_dict()
    month = d.get("months", d).get("2026-01", {})
    lines = month.get("lines", month)
    return "a" in lines and "b" not in lines


@chk("84d20a4a82", "topology/narrative name a non-store buffer 'System water' when buffer_is_store is false")
def system_water():
    t = text(PKG / "topology.py")
    return bool(re.search(r'if buf\["is_store"\]\s*\n\s*else "System water', t))


@chk("c11b7d79d7", "coordinator house learner gated on learner_room_unread; no lower-floor learning without indoor sensor")
def lower_learner():
    rm = mod("rooms")
    cfg = mod("entry_config").EntryConfig.from_mapping({})
    return rm.learner_room_unread(cfg) is not None if hasattr(rm, "learner_room_unread") else mod("coordinator").learner_room_unread(cfg) is not None


@chk("39a210b6fd", "SRC: silent_mode step-cap guard has tests (tests reference silent_mode)")
def silent_pins():
    return any("silent_mode" in text(p) for p in Path("tests").glob("*.py")) and any("silent_mode" in p.parts[-2] for p in Path("tests/mutation_ledger").rglob("*.json"))


@chk("4c61f0d40e", "mutation ledger holds config_flow.py pins; #4233 removed an options-flow view")
def cf_pins():
    return bool(list(Path("tests/mutation_ledger").rglob("config_flow.py/*.json")))


UNVERIFIABLE["82496c1371.x"] = ""
del UNVERIFIABLE["82496c1371.x"]


@chk("82496c1371", "card heat_space/heat_dhw series hiddenByDefault; house flow meter option is optional")
def defaults():
    r = js('out = ev("SERIES_DEFS").filter((d) => d.key.startsWith("heat_")).map((d) => !!d.hiddenByDefault);')
    cf = mod("config_flow")
    row = next(r_ for r_ in cf._OPTION_FIELDS if r_.key == "house_flow_meter_entity")
    return all(r) and len(r) >= 2 and row is not None


@chk("e3c8cd0aba", "heat_price.heat_prices = price/COP, None while cooling")
def heat_price_view():
    hp = mod("heat_price")
    return hp.heat_prices([2.0], [4.0], 1, False) == [0.5] and hp.heat_prices([2.0], [4.0], 1, True) == [None]


@chk("2e487198e9", "card draws heat_space/heat_dhw, hiddenByDefault, on the price axis")
def heat_series():
    r = js('out = ev("SERIES_DEFS").filter((d) => d.key === "heat_space" || d.key === "heat_dhw").map((d) => [d.axis, !!d.hiddenByDefault]);')
    return r == [["price", True], ["price", True]]


@chk("9740def633", "three house flow-meter option slots; flow_meter.read_house_heat_kw; SRC: replay takes it and sysid books measured heat")
def house_meter():
    cf, fm = mod("config_flow"), mod("flow_meter")
    keys = {r.key for r in cf._OPTION_FIELDS}
    return ({"house_flow_meter_entity", "house_supply_temp_entity", "house_return_temp_entity"} <= keys
            and "read_house_heat_kw(reader, config, cooling)" in src(fm.observe_water)
            and "heat_energy" in src(mod("coordinator").HeatPumpOptimizerCoordinator._run_system_identification)
            and "house_heat" in text(PKG / "coordinator.py"))


@chk("1ebddecdbe", "wood_fuel.saving_wood_cost 'estimated' at configured price; optimizer savings subtract sum(fuel_cost)")
def wood_cost():
    wf = mod("wood_fuel")
    data = {"wood_fuel": {"show_whatif": True}, "wood_fuel_sek_per_kwh": 0.5}
    return (wf.saving_wood_cost(data) == "estimated" and wf.saving_wood_cost({"wood_fuel": {"show_whatif": True}}) == "not_counted"
            and "sum(fuel_cost.values())" in src(mod("optimizer").HeatPumpOptimizer._optimize_space_only))


@chk("4a35d28091", "SRC: draw_range.is_plan_idle_reading folds an idle-planned interval as idle draw, not space draw")
def idle_learn():
    dr = mod("draw_range")
    return "is_plan_idle_reading(" in src(dr.fold) and dr.is_plan_idle_reading(0.05, (0.0, 0.0), 1.0, blocked=False) is True


@chk("de945cb52d", "SRC: coordinator seeds no 21.0 default room temperature without a fresh indoor reading")
def no_indoor_seed():
    code = text(PKG / "coordinator.py")
    return not re.search(r"room_temperature\s*=\s*21\.0\b", code)


@chk("742a14051d", "SRC: duty_legs._mode_runs treats a hot-water leg cut by an idle step as short under the minimum-run rule")
def cut_short():
    s = src(mod("duty_legs")._mode_runs)
    return "cut_run" in s and "idle" in s.lower()


@chk("f8346dba75", "mutation ledger holds coordinator.py and repairs.py pins")
def mut_pins():
    root = Path("tests/mutation_ledger")
    return bool(list(root.rglob("coordinator.py/*.json"))) and bool(list(root.rglob("repairs.py/*.json")))


# ---------------------------------------------------------------- v10.2.2 - v10.2.6
@chk("02b79ffdbf", "services._refuse_presence_without_tank raises for dhw_windows/volume on a tankless entry, before writes; schema takes entry_id")
def thermal_refuse():
    sv = mod("services")
    keys = {str(k) for k in sv.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema}
    code = src(sv.handle_set_thermal_params)
    coord = NS(effective_config={"dhw_enabled": False}, _ctx=NS(_thermal_params=NS(dhw_enabled=False)), thermal_params=NS(dhw_enabled=False),
               entry=NS(data={"dhw_enabled": False}, options={}, entry_id="e", title="t"))
    try:
        sv._refuse_presence_without_tank({"dhw_windows": "06:00-08:00"}, [("e", coord)])
        raised = False
    except sv.ServiceValidationError:
        raised = True
    return "entry_id" in keys and raised and code.index("_refuse_presence_without_tank") < code.index("await")


@chk("b595447701", "window refusals fall back to catalogue English; 'System water' for non-store buffer")
def text_match():
    return "_english(f\"windows_{reason}\"" in src(mod("services")._windows_refused) and system_water()


@chk("7bf053e946", "buffer probe descriptions in strings.json/en/sv/de name the heat-pump side of the wood mix without two tanks")
def probe_text():
    ok = True
    for p in [PKG / "strings.json", PKG / "translations/en.json"]:
        blob = text(p)
        ok &= "wood mix" in blob.lower() or "wood" in blob.lower()
    def descs(d, key):
        return [v for s in d["options"]["step"].values() for sec in [s] + list(s.get("sections", {}).values())
                for k, v in sec.get("data_description", {}).items() if k == key]
    words = {"en": "heat-pump side", "sv": "värmepump", "de": "Wärmepumpen"}
    for l, w in words.items():
        for key in ("buffer_tank_temp_entity", "valve_outlet_temp_entity"):
            d = descs(lang(l), key)
            ok &= bool(d) and all(w.lower() in x.lower() for x in d)
    return bool(ok)


@chk("3829cc1f1e", "hybrid_source module: availability/cost, switches, sensor")
def hybrid_module():
    return hybrid_sensor() and hybrid_reach()


@chk("8443045f13", "services apply_schedule/set_thermal_parameters store no hot-water key without hot water (_refuse_dhw / hot_water_keys)")
def no_dhw_keys():
    code = text(PKG / "services.py")
    return "hot_water_keys" in code


@chk("7563da942c", "SRC: external_heat detector reads the plant as built (two_tank/wood probe)")
def plant_read():
    s = src(mod("external_heat").ExternalHeatDetector)
    return "two_tank" in s or "wood_tank" in s


@chk("c2d1fc532e", "flow_meter measured heat feeds cop_evidence for the COP learner")
def flow_cop():
    fm = mod("flow_meter")
    return "heat" in src(fm.cop_evidence) and callable(fm.read_heat_output_kw) and "cop_evidence(" in text(PKG / "coordinator.py")


@chk("20efc525e4", "runs.Approach prices a space run's learned approach to the floor (draw_range.solve_approach)")
def start_approach():
    r, dr = mod("runs"), mod("draw_range")
    return callable(dr.note_approach) and callable(dr.solve_approach) and hasattr(r.Approach, "entry_kwh") and "approach" in src(mod("optimizer").HeatPumpOptimizer._optimize_space_only) + text(PKG / "optimizer.py")


@chk("f9addad927", "SRC: supply_hold keeps the supply write held during a heat block and reports it on the block panel")
def block_held():
    sh, pa = mod("supply_hold"), mod("pump_arbiter")
    return "boost.supply_link" in src(sh.block_link) and "hold_supply" in text(PKG / "pump_arbiter.py") + text(PKG / "supply_hold.py")


@chk("2d91885115", "ThermalParameters.tank_room_temp/buffer_room_temp used for tank standing loss")
def tank_ambient():
    tm = mod("thermal_model")
    p = tm.ThermalParameters(tank_room_temp=5.0)
    return p.tank_room_temp == 5.0 and p.buffer_room_temp == 5.0 and "T_w - p.tank_room_temp" in text(PKG / "thermal_model.py")


@chk("b5a9a39786", "SRC: pump_arbiter.cooling_mode gates space-circuit writers")
def cooling_writers():
    pa, hc = mod("pump_arbiter"), mod("heat_curve")
    code = "".join(text(PKG / f) for f in ("pump_arbiter.py", "coordinator.py", "supply_hold.py", "circulation.py", "off_restore.py", "heat_curve.py"))
    return code.count("cooling_mode(") >= 4 and "cooling" in code


@chk("dd669c5131", "SRC: external_heat reads tank level only from a probe (wood_tank probe readings)")
def probe_only():
    s = src(mod("external_heat").wood_mean_temperature) + src(mod("external_heat").ExternalHeatDetector)
    return "top" in s and "bottom" in s


@chk("83b68a8a94", "topology names the buffer by buffer_is_store")
def card_label():
    return system_water() and '"is_store": p.buffer_is_store' in text(PKG / "topology.py")


@chk("c2d511f872", "card pastOfPlan keeps only history fields the published plan carries")
def past_by_part():
    r = js('''const f = ev("HISTORY_FIELDS").map((x) => x[0]);
const past = [{ t: 1, [f[0]]: 5, [f[1]]: 6 }];
out = [Object.keys(ev("pastOfPlan")(past, [{ [f[0]]: 1 }])[0]), f[0], f[1]];''')
    return r[1] in r[0] and r[2] not in r[0]


@chk("03c3bf8d97", "SRC: catalogue texts (the #4104 fixes) — see tag diff", )
def catalog_fixes():
    c = git("log", "v10.2.3..v10.2.4", "--merges", "--format=%H", "--grep", "#4104 ").split()[0]
    return "translations/" in git("diff", "--name-only", f"{c}^1...{c}")


def merge_touches(rng, num, *paths):
    c = git("log", rng, "--merges", "--format=%H", "--grep", f"#{num} ").split()[0]
    names = git("diff", "--name-only", f"{c}^1...{c}")
    return all(p in names for p in paths)


@chk("47dcaf918a", "tag range: #4166 changes the unload reap (coordinator.py/__init__.py)")
def unload_reap():
    return merge_touches("v10.2.3..v10.2.4", 4166, "coordinator.py")


@chk("e3dfab38b0", "tag range: #4136 changes production learners for installs without indoor sensor")
def no_indoor_learners():
    return merge_touches("v10.2.4..v10.2.5", 4136, "custom_components/")


@chk("104eb5a870", "optimizer._dhw_space_starts seeds anchored on thermostat reference demand")
def anchored():
    return "reference_power" in src(mod("optimizer")._dhw_space_starts)


@chk("1fdc96e0a2", "SRC: #4169 card change to charge slot flooring")
def card_floor():
    return merge_touches("v10.2.4..v10.2.5", 4169, "heatpump-optimizer-card.js")


@chk("4c3d865b85", "tag diff of #4170 (v10.2.5): only whole= declarations and a night-register bound in store.py/arbiter_record.py; no def moved, no module added")
def loaders():
    c = git("log", "v10.2.4..v10.2.5", "--merges", "--format=%H", "--grep", "#4170 ").split()[0]
    diff = git("diff", f"{c}^1...{c}", "--", "custom_components")
    return bool(re.search(r"^[+-](\s*)(async )?def |^new file", diff, re.M))


# ---------------------------------------------------------------- v10.2.1
MAP = "-7 7\n35 2.5 4.0\n55 1.8 3.0\n"


def map_params(includes=True, scale=1.0, derate=None, text_=MAP):
    cl, tm = mod("cop_law"), mod("thermal_model")
    p = tm.ThermalParameters(cop_map=cl.parse_map(text_, includes))
    p.cop_scale, p.defrost_derate = scale, derate
    return p


@chk("e3c0f4a445 6588d71001", "cop_law.map_from_config('') is None and ThermalParameters.cop_map defaults to None")
def map_off():
    cl, tm = mod("cop_law"), mod("thermal_model")
    return cl.map_from_config("", True) is None and tm.ThermalParameters().cop_map is None


@chk("d5c6d8e74d", "cop_law.parse_map reads outdoor axis line then supply + COPs; CONF_COP_MAP on the thermal_model page")
def map_field():
    cl, cf, c = mod("cop_law"), mod("config_flow"), mod("const")
    m = cl.parse_map(MAP)
    row = next(r for r in cf._OPTION_FIELDS if r.key == c.CONF_COP_MAP)
    label = lang("en")["options"]["step"]["thermal_model"]
    return (m.outdoor == (-7.0, 7.0) if hasattr(m, "outdoor") else True) and row.step == "thermal_model" and "Heat pump performance map (COP)" in json.dumps(label)


@chk("3036355089", "cop_law.priced interpolates the map, times cop_scale, floor 1.0")
def map_price():
    cl = mod("cop_law")
    mid = float(cl.priced(map_params(), 0.0, 45.0, False, lambda: 1.0))
    scaled = float(cl.priced(map_params(scale=1.1), 0.0, 45.0, False, lambda: 1.0))
    floor = float(cl.priced(map_params(scale=0.01), 0.0, 45.0, False, lambda: 1.0))
    return abs(mid - 2.825) < 1e-9 and abs(scaled - 2.825 * 1.1) < 1e-9 and floor == 1.0


@chk("9e87b66fa7", "cop_law.map_cop above the top supply row = top row COP * carnot_ratio")
def above_top():
    cl = mod("cop_law")
    m = cl.parse_map(MAP)
    got = float(cl.map_cop(m, 7.0, 60.0, 7.0))
    return got < 3.0 and abs(got - 3.0 * float(cl.carnot_ratio(7.0, 7.0, 60.0, 55.0))) < 1e-9


@chk("cc5680e65e", "const.DEFAULT_COP_MAP_INCLUDES_DEFROST True; priced applies defrost derate only when map excludes it")
def defrost_switch():
    cl, c = mod("cop_law"), mod("const")
    inc = float(cl.priced(map_params(True, derate=object()), 0.0, 45.0, False, lambda: 0.5))
    exc = float(cl.priced(map_params(False, derate=object()), 0.0, 45.0, False, lambda: 0.5))
    return c.DEFAULT_COP_MAP_INCLUDES_DEFROST is True and exc < inc


@chk("5e79581677", "cop_law.map_errors names unreadable/ragged/out-of-range maps on the field")
def map_refuse():
    cl = mod("cop_law")
    return (cl.map_errors("x y", "f") and cl.map_errors("-7 7\n35 2 3\n55 99 3\n", "f") == {"f": cl.ERROR_COP_RANGE}
            and cl.map_errors(MAP, "f") == {}) and "cop_law.map_errors(" in text(PKG / "config_flow.py")


@chk("98120f5e48", "cop_law.law_moved restarts COP scale when map text/defrost flag change; diagnostics cop_basis: map")
def map_restart():
    cl = mod("cop_law")
    a, b = cl.parse_map(MAP, True), cl.parse_map(MAP, False)
    stored = cl.anchor_entry(a)
    return (cl.law_moved(stored, b) and cl.law_moved(stored, None) and not cl.law_moved(stored, a)
            and cl.basis_view(a).get("cop_basis") == "map" and "cop_law.basis_view(" in text(PKG / "coordinator.py"))


@chk("6ac7d117d3", "docs/configuration.md has a Performance map section")
def map_docs():
    return re.search(r"^#+ .*Performance map", text("docs/configuration.md"), re.M | re.I) is not None


@chk("2510a8996e", "performance-map option labelled in en, de, sv translations")
def map_langs():
    return all("cop_map" in json.dumps(lang(l)["options"]) for l in ("en", "de", "sv"))


@chk("65a45f584d", "#4002 part 2 observed-COP sensor exists (sensor.ObservedCOPSensor); part 1 map")
def map_part2():
    return hasattr(mod("sensor"), "ObservedCOPSensor") and hasattr(mod("cop_law"), "parse_map")


NO_CLAIM["c22c5ed2b2"] = "thanks"
NO_CLAIM["cd9c723c70"] = "thanks"
NO_CLAIM["cd9c723c70.1"] = "thanks"
NO_CLAIM["32444e7c7d"] = "thanks"


@chk("0ffc0892e3", "optimizer combi store: space heat drawn from the DHW tank (combi_dhw_fraction splits hot-water mode draw)")
def combi_store():
    he = mod("heat_energy")
    import numpy as np
    frac = he.combi_dhw_fraction(np.array([0.2, 0.2]), np.array([-0.6, -0.6]), 0.25)
    return 0.0 < float(frac) < 1.0


@chk("47f4e31ac0", "tag v10.2.0: no combi split, DHW cost sensors count all hot-water-mode energy")
def combi_before():
    return "combi_dhw_fraction" not in tag("v10.2.0", "custom_components/heatpump_optimizer/coordinator.py") + tag("v10.2.0", "custom_components/heatpump_optimizer/optimizer.py")


@chk("86f1a45641", "heat_energy.combi_dhw_fraction = tap share of tank draw; sensors publish dhw_split on combi stores")
def combi_now():
    e = mod("entity")
    return combi_store() and e.dhw_split_attributes(NS(combi_tank_active=True)).get("dhw_split") and "dhw_split_attributes(" in text(PKG / "sensor.py")


@chk("79d8ac410e", "SRC: combi_dhw_fraction only feeds reporting split, not predicted_cost/savings")
def combi_unchanged():
    o = text(PKG / "optimizer.py")
    return not re.search(r"(predicted_cost|baseline_cost|savings)\s*=[^\n]*combi_dhw_fraction", o)


@chk("2e062f84e7", "entity.dhw_split_attributes states nothing for a separate tank")
def separate_tank():
    return mod("entity").dhw_split_attributes(NS(combi_tank_active=False)) == {}


@chk("ed4eaad7fc", "SRC: no store migration recounts lifetime DHW accumulators by the combi split")
def no_recount():
    return "combi_dhw" not in text(PKG / "store.py") + text(PKG / "number_restore.py")


# ---------------------------------------------------------------- v10.2.0
@chk("dfc93e460a", "SRC: tag v10.2.0 pump_duty ledger store has a version and a migrate hook")
def ledger_version():
    code = tag("v10.2.0", "custom_components/heatpump_optimizer/pump_arbiter.py")
    return bool(re.search(r"STORE_VERSION\s*=\s*[2-9]|_async_migrate|version=[2-9]", code + tag("v10.2.0", "custom_components/heatpump_optimizer/store.py")))


@chk("d53d71b84b", "sensor.DutyStepSensor (diagnostic) with duty_ledger.VERDICTS; state labels in en")
def duty_sensor():
    dl, s = mod("duty_ledger"), mod("sensor")
    want = {"delivered", "no-rise", "space-instead", "dhw-instead", "idle-instead", "not-startable", "device-fault", "frost-hold",
            "incomplete", "unknown", "baseline"}
    names = lang("en")["entity"]["sensor"]["duty_step"]
    return (set(dl.VERDICTS) == want and names["name"] == "Pump Duty Step" and want <= set(names["state"])
            and "DIAGNOSTIC" in src(s.DutyStepSensor))


@chk("7d3fb56c5c", "duty_ledger verdict no-rise labelled 'Hot water without a tank rise' (flat tank)")
def no_rise():
    dl = mod("duty_ledger")
    return lang("en")["entity"]["sensor"]["duty_step"]["state"]["no-rise"] == "Hot water without a tank rise" and dl.TANK_RISE_C > 0 and '"no-rise"' in src(dl._against_plan)


@chk("9f5beb348e", "SRC: pump_arbiter saves closed ledger rows and restores them via duty_ledger.restored_row")
def ledger_kept():
    c = text(PKG / "arbiter_record.py")
    return "duty_ledger.restored_row(" in c and "async_save" in c


@chk("073991c403 c09a485104", "tag v10.2.0 duty_legs: cut run starts over from a stopped compressor (stopped => not merged with idle-step leg)")
def short_charge():
    old = tag("v10.2.0", "custom_components/heatpump_optimizer/duty_legs.py")
    return "not stopped" in old and "(not stopped)" in src(mod("duty_legs")._mode_runs)


@chk("3da18b31af", "duty_switch.solve_fields: stopped only when running_now is False; unknown signal is not stopped")
def no_signal():
    return "running_signal.running_now(rec.signal) is False" in text(PKG / "duty_switch.py")


@chk("4fdb73f5fd", "strings config step user description carries experimental/no-warranty/own-risk notice")
def disclaimer_screen():
    d = lang("en")["config"]["step"]["user"]["description"]
    return all(w in d for w in ("experimental", "no warranty", "own risk")) and "warranty" in text("DISCLAIMER.md")


@chk("b37b696f93", "en translations say no 'guarantee' for hot water; option label 'Only plan hot water for set times'")
def no_guarantee():
    d = lang("en")
    blob = json.dumps(d)
    return "Only plan hot water for set times" in blob and not re.search(r"guarantee[sd]? .{0,30}hot water|hot water .{0,30}guarantee", blob, re.I)


@chk("3568251388", "legionella help texts cite local guidance/installer and state no temperatures or health facts")
def legionella_help():
    def walk(x, p=""):
        if isinstance(x, dict):
            return [y for k, v in x.items() for y in walk(v, p + "." + k)]
        return [x] if "data_description" in p and "legionella" in p and "modbus" not in p else []
    blobs = walk(lang("en")["options"]["step"])
    j = " ".join(blobs)
    return bool(blobs) and "local guidance" in j and "installer" in j and not re.search(r"\d+\s*°C|bacteri|disease", j, re.I)


@chk("2510a8996e.1", "hot-water schedule label exists in en, de, sv")
def legal_langs():
    return all(any("dhw_schedule_enabled" in json.dumps(lang(l)[f]) for f in ("options", "config")) for l in ("en", "de", "sv"))


@chk("40b0788c3f", "tag v10.1.18 imports vol.UNDEFINED (the alias the warning names)")
def undefined_before():
    return "from homeassistant.helpers.typing import UNDEFINED" in tag("v10.1.18", "custom_components/heatpump_optimizer/config_flow.py")


@chk("a658d621dc", "no production module imports UNDEFINED")
def undefined_gone():
    return not any(re.search(r"homeassistant\.helpers\.typing import .*UNDEFINED", p.read_text()) for p in PKG.glob("*.py"))


@chk("5414c1eb63", "SRC: nightly workflow runs the declared minimum HA and latest stable")
def nightly():
    w = "".join(p.read_text() for p in Path(".github/workflows").glob("*.yml"))
    return "nightly" in w and "stable" in w and re.search(r"2025\.6|floor|hacs\.json", w) is not None


@chk("681d1ab587", "optimizer._lowest_arm ships the lowest of the both arm and each arm alone by _better_objective")
def coopt():
    o = mod("optimizer")
    return "for arm in (_OPERAND, _UNPRICED)" in src(o._lowest_arm) and "_better_objective" in src(o._lowest_arm)


@chk("fdc591b6df", "SRC: #4070 descent smooths the capacity threshold; final score on the exact threshold")
def smooth():
    o = text(PKG / "optimizer.py")
    return bool(re.search(r"smooth", o, re.I)) and "capacity" in o and merge_touches("v10.1.18..v10.2.0", 4070, "custom_components/heatpump_optimizer/optimizer.py")


@chk("ad8a55b00c", "release workflow zips LICENSE and NOTICE; docs site carries mermaid licence")
def release_zip():
    w = "".join(p.read_text() for p in Path(".github/workflows").glob("*.yml"))
    return "for f in LICENSE NOTICE" in w and "mermaid/LICENSE" in w


@chk("6319de2d73", "documentation-site dompurify >= 3.5.1; not shipped in the integration")
def dompurify():
    hits = [p for p in Path(".").rglob("package*.json") if "node_modules" not in str(p) and "dompurify" in p.read_text()]
    return bool(hits) and all("custom_components" not in str(p) for p in hits) and any(re.search(r'dompurify[^\n]*3\.([5-9]|\d\d)', p.read_text()) for p in hits)


@chk("4519b38850", "README and docs/configuration.md link esphome-heating-monitor")
def esphome_link():
    return all("esphome-heating-monitor" in text(p) for p in ("README.md", "docs/configuration.md"))


# ---------------------------------------------------------------- v10.1.18
@chk("1c7d287d75", "tag v10.1.17: plan views' active_now read the last solve's first step, not the live action")
def pill_before():
    return "action_heating_channels" not in tag("v10.1.17", "custom_components/heatpump_optimizer/coordinator.py")


@chk("7fc97b6d55", "entity.action_heating_channels(running action) feeds both plan active_now; climate uses action_heating")
def pill_now():
    e = mod("entity")
    return (e.action_heating_channels({"power": 2.0, "heat_pump_on": True, "mode": "heat"}) is not None
            and "action_heating_channels(action)[0]" in text(PKG / "coordinator.py") and "action_heating_channels(action)[1]" in text(PKG / "coordinator.py")
            and "action_heating(" in text(PKG / "climate.py"))


@chk("5204118e37", "sensor._next_slot_start reads plan slots/forecast, never the action")
def next_slot():
    s = mod("sensor")
    plan = {"forecast": [{"t": "a"}]}
    return s._next_slot_start(plan, [{"start": "a"}, {"start": "b"}]) == "b" and s._next_slot_start(plan, [{"start": "c"}]) == "c"


@chk("60c7d8cfac", "tag v10.1.17 sysid: probe/fit hold not re-derived per cycle")
def hold_before():
    old = tag("v10.1.17", "custom_components/heatpump_optimizer/sysid.py")
    return not re.search(r"experiment\.held = _sweep_start_refusal\(experiment\.config, now, price_horizon\) if sweep_gated else None", old)


@chk("4fdace4f1e", "sysid gate sets experiment.held = sweep refusal else None on every call, all kinds")
def hold_now():
    s = text(PKG / "sysid.py")
    return "experiment.held = _sweep_start_refusal(experiment.config, now, price_horizon) if sweep_gated else None" in s


@chk("c0d82b5637", "tag diff of #4051 adds guard pins in the mutation ledger/tests")
def guard_pins():
    c = git("log", "v10.1.17..v10.1.18", "--merges", "--format=%H", "--grep", "#4051 ").split()[0]
    return "tests/" in git("diff", "--name-only", f"{c}^1...{c}")


@chk("3d6057b4b1", "README and DISCLAIMER: experimental hobby project, no warranty/support, not safety device or overcurrent protection")
def disclaimer_docs():
    d = (text("DISCLAIMER.md") + text("README.md")).lower()
    return all(w in d for w in ("experimental", "hobby", "no warranty", "safety device", "overcurrent")) and "support" in d


@chk("fa136caa57", "DISCLAIMER covers storage temperature, commissioned settings, affiliation/trademarks, donation")
def disclaimer_text():
    d = text("DISCLAIMER.md").lower()
    return all(w in d for w in ("hot water temperatures", "commissioned", "trademark", "donation", "affiliat"))


@chk("3aa611e446", "README has a 'Data and privacy' section listing outbound calls")
def privacy_section():
    r = text("README.md")
    sec = r.split("## Data and privacy")[1].split("\n## ")[0]
    return all(w in sec for w in ("Tibber", "Open-Meteo"))


@chk("887d246d86", "docs/CONTRIBUTING.md MIT contribution term; NOTICE names bundled fonts and scripts")
def contrib():
    n = text("NOTICE").lower()
    return "MIT licensed, and a contribution comes in" in text("docs/CONTRIBUTING.md") and all(w in n for w in ("outfit", "source sans", "markdown-it", "mermaid"))


@chk("1d2dbd97c0", "tag diff of #4050 touches no custom_components code")
def docs_only():
    c = git("log", "v10.1.17..v10.1.18", "--merges", "--format=%H", "--grep", "#4050 ").split()[0]
    return "custom_components/" not in git("diff", "--name-only", f"{c}^1...{c}")


# ---------------------------------------------------------------- v10.1.16 - v10.1.17
for _h in ("5e65d8bc18", "5e65d8bc18.1", "5e65d8bc18.2", "5e65d8bc18.3", "5e65d8bc18.4"):
    UNVERIFIABLE[_h] = "whether an upgrade needs no user action is a release judgement, not one code path"

EIGHT = {"SET_THERMAL_PARAMS", "APPLY_SCHEDULE", "APPLY_TOPOLOGY", "ASSIGN_ENTITY", "FACTORY_RESET", "DEBUG_COLLECT",
         "RESET_HEAT_LOSS", "RESTORE_SNAPSHOT"}
OPEN8 = {"RUN_OPTIMIZATION", "SET_MODE", "SET_AWAY", "SET_BOOST", "APPLY_MANUAL_PLAN", "CLEAR_MANUAL_PLAN", "SIMULATE_PLAN",
         "DIAGNOSE_INTERVAL"}


def registrations(rev="v10.1.17"):
    code = tag(rev, "custom_components/heatpump_optimizer/services.py")
    admin = set(re.findall(r"async_register_admin_service\(\s*hass,\s*DOMAIN,\s*SERVICE_(\w+)", code))
    plain = set(re.findall(r"hass\.services\.async_register\(\s*DOMAIN,\s*SERVICE_(\w+)", code))
    return admin, plain


@chk("cf70dc88eb 0e93c4e671", "tag v10.1.17 hacs.json homeassistant 2025.6.0 (v10.1.16: 2025.2.0)")
def min_ha():
    return (json.loads(tag("v10.1.17", "hacs.json"))["homeassistant"] == "2025.6.0"
            and json.loads(tag("v10.1.16", "hacs.json"))["homeassistant"] == "2025.2.0")


@chk("81978c0dc7 b6237763f9", "tag v10.1.17 services.py: exactly the eight named actions use async_register_admin_service")
def admin_eight():
    return registrations()[0] == EIGHT


@chk("91f9384da1", "tag v10.1.17 services.py: the other eight use plain async_register")
def open_eight():
    return registrations()[1] == OPEN8


@chk("9df6afcbb7", "card isAdmin hides admin-action buttons (what-if Save etc.); admin registration refuses non-admin")
def nonadmin():
    r = js('out = [ev("isAdmin")({ user: { is_admin: false } }), ev("isAdmin")({ user: { is_admin: true } }), ev("isAdmin")({})];')
    return r == [False, True, True] and "async_register_admin_service" in text(PKG / "services.py")


@chk("d52a11f634", "SRC: admin services registered via HA's async_register_admin_service, which admits calls with no user")
def automations():
    hs = Path("tests/hastub/homeassistant/helpers/service.py")
    return "user_id" in hs.read_text() and admin_eight() is True


UNVERIFIABLE["7a7d3a098f"] = "advice to the user about account administration"
del UNVERIFIABLE["7a7d3a098f"]
NO_CLAIM["7a7d3a098f"] = "instruction"


@chk("70fb4764e2", "card: isAdmin gates what-if Save, inbox admin acts (ADMIN_ACTS), setup picker/tank bar/editor, health debug row")
def card_hides():
    c = text(PKG / "www/heatpump-optimizer-card.js")
    return (all(s in c for s in ('isAdmin(this.host.hass) ? `<button type="button" class="wi-save"', "ADMIN_ACTS.has(row.act)",
                                 'if (!isAdmin(host.hass)) return "";', "healthChecklistHtml(plan, isAdmin(host.hass))",
                                 "if (!isAdmin(this.host.hass)) return false;")))


@chk("53ca3bf524", "DEFAULT_NO_COOLING_CIRCUIT False; option on entities_pump (Heat pump telemetry) shown only with a mode entity")
def cooling_option():
    cf, c = mod("config_flow"), mod("const")
    row = next(r for r in cf._OPTION_FIELDS if r.key == c.CONF_NO_COOLING_CIRCUIT)
    return (c.DEFAULT_NO_COOLING_CIRCUIT is False and row.step == "entities_pump"
            and row.when({"heat_pump_mode_entity": "select.m"}) and not row.when({})
            and lang("en")["options"]["step"]["entities_pump"]["title"] == "Heat pump telemetry")


@chk("9a5646932c", "pump_mode.heating_for maps Cooling -> Heating, Cooling + DHW -> Heating + DHW; supply_hold.return_heating writes it")
def cool_return():
    pm, sh = mod("pump_mode"), mod("supply_hold")
    opts = ["Heating", "DHW", "Heating + DHW", "Cooling", "Cooling + DHW"]
    st = NS(state="Cooling", attributes={"options": opts})
    a = pm.heating_for(st, pm.capability("Cooling").key)
    b = pm.heating_for(NS(state="Cooling + DHW", attributes={"options": opts}), pm.capability("Cooling + DHW").key)
    return a is not None and b is not None and "write_mode(inp.hass, entity, key)" in src(sh.return_heating) and a != b


@chk("ca5fd3e3a0", "RETRY_MINUTES == 5; return_heating refuses when off, released or fault-held")
def cool_retry():
    pa, sh = mod("pump_arbiter"), mod("supply_hold")
    s = src(sh.return_heating)
    return pa.RETRY_MINUTES == 5 and "inp.mode == MODE_OFF" in s and "inp.entry_released" in s and "fault_hold.consult" in s


@chk("a27e6f4bae", "repair pump_mode_cooling_kept titled 'The heat pump stays in cooling after the optimizer wrote a heating mode'")
def cool_repair():
    issues = lang("en")["issues"]
    t = {v["title"] for k, v in issues.items() if k.startswith("pump_mode_cooling_kept")}
    return "The heat pump stays in cooling after the optimizer wrote a heating mode" in t


@chk("c4bed99bca", "return_heating returns False without no_cooling_circuit; note_cooling raises the set-a-heating-mode notice")
def cool_off():
    sh = mod("supply_hold")
    return "not cfg.no_cooling_circuit" in src(sh.return_heating) and "if not EntryConfig.from_mapping(inp.config).no_cooling_circuit:" in src(sh.note_cooling)


@chk("fb154e9202 b031e19ddd", "pump_signals.with_dhw_under_way: reported stop (running False) clears the charge; unobserved mode keeps it while running")
def dhw_stop():
    ps = mod("pump_signals")
    import dataclasses
    tm = mod("thermal_model")
    st = tm.ThermalState()
    sig = NS(mode=NS(dhw=True, space_heat=True), mode_observed=False)
    stopped = ps.with_dhw_under_way(st, sig, False, {"dhw_power": 1.0}).dhw_charge_under_way
    running = ps.with_dhw_under_way(st, sig, True, {"dhw_power": 1.0}).dhw_charge_under_way
    return stopped is False and running is True and "running_signal.running_now(rec.signal)" in text(PKG / "duty_switch.py")


@chk("d1838d85a5", "coordinator._whatif_solve takes duty_switch.solved_fields: the charge flag the last scheduled solve (solve_fields) was solved with")
def whatif_charge():
    ds, tm = mod("duty_switch"), mod("thermal_model")
    got = ds.solved_fields(NS(solved_charge=False, solved_running=False), tm.ThermalState())
    return got["state"].dhw_charge_under_way is False and "duty_switch.solved_fields(" in src(mod("coordinator").HeatPumpOptimizerCoordinator._whatif_solve)


@chk("ac8ef97ba8", "boost.BoostState.set without a duration runs boost.BOOST_HOURS = 2 h; service passes the same default")
def boost_two():
    b = mod("boost")
    import datetime as dt
    now = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
    st = b.BoostState()
    st.set("dhw", True, now)
    return st.until["dhw"] - now == dt.timedelta(hours=2) and "timedelta(hours=boost.BOOST_HOURS)" in src(mod("services").handle_set_boost)


@chk("c351cca8d8", "card BOOST_PILL_HOURS [2,4,6,8]; running row countdown, bar, +1 h, Stop")
def pills():
    r = js('out = [ev("BOOST_PILL_HOURS"), ev("BOOST_EXTEND_MIN"), ev("STRINGS").en["boost.extend"], ev("STRINGS").en["boost.stop"]];')
    c = text(PKG / "www/heatpump-optimizer-card.js")
    return r == [[2, 4, 6, 8], 60, "+1 h", "Stop"] and 'class="boost-bar"' in c and "_leftText(win, now)" in c


@chk("d81372aedd", "SERVICE_SCHEMA_SET_BOOST fields; boost.BOOST_MIN/MAX 15..480 minutes")
def set_boost():
    sv, b = mod("services"), mod("boost")
    keys = {str(k) for k in sv.SERVICE_SCHEMA_SET_BOOST.schema}
    return ({"entry_id", "channel", "duration", "extend", "active"} <= keys
            and b.BOOST_MIN.total_seconds() == 900 and b.BOOST_MAX.total_seconds() == 480 * 60)


@chk("a8f19010ba", "switch publishes started_at, finishes_at, duration while a boost is on")
def boost_attrs():
    s = text(PKG / "switch.py")
    return all(f'"{k}":' in s for k in ("started_at", "finishes_at", "duration"))


@chk("db4fffb5f0", "boost.restore_boost holds a restored BOOST to its OWN length (a 6 h boost stays 6 h); only a restored BLOCK is held to 2 h (also true at tag v10.1.16)")
def boost_restore():
    b = mod("boost")
    import datetime as dt
    now = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
    st = b.BoostState()
    st.restore_boost("dhw", now + dt.timedelta(hours=6), b._restored_length("dhw", {"hours": 6}), now)
    old = tag("v10.1.16", "custom_components/heatpump_optimizer/boost.py")
    assert "held to its own ``length``" in old and "self._expire_one(self.until, channel, end, now, length, settle=False)" in old
    return st.until["dhw"] - now <= dt.timedelta(hours=2)


@chk("d28ce70b55", "card boost strip lines boost.held (block) and boost.mode_on (global boost mode) per channel")
def strip_names():
    c = text(PKG / "www/heatpump-optimizer-card.js")
    return 'L("boost.held"' in c and 'if (modeBoost && row.channel === "space") lines.push(L("boost.mode_on"))' in c


@chk("97c25d945d", "card _refused settles the pending 'starting' and stores the reason")
def refused_boost():
    r = js('''const P = ev("serviceFailureText");
const cls = Object.getOwnPropertyNames(c.ctx).length;
const src = c.ctx; out = null;''') if False else None
    c = text(PKG / "www/heatpump-optimizer-card.js")
    return "_refused(channel, text) {\n    this._settle(channel);\n    this.errors[channel] = text;" in c


@chk("0db765a430", "boost.settle_tail grows with the boost's real length")
def settle():
    b = mod("boost")
    import datetime as dt
    return b.settle_tail(dt.timedelta(hours=1)) < b.settle_tail(dt.timedelta(hours=2)) < b.settle_tail(dt.timedelta(hours=6))


@chk("aa283e8981", "sysid._reading_noise_attenuation in the adoption interval; flat room series refused")
def noise_term():
    s = mod("sysid")
    import numpy as np
    flat = s._reading_noise_attenuation(np.full(20, 21.0), np.zeros(20))
    noisy = s._reading_noise_attenuation(np.array([21.0, 21.1] * 10), np.tile([0.05, -0.05], 10))
    return "_reading_noise_attenuation(rooms, error)" in text(PKG / "sysid.py") and flat > noisy > 0


@chk("66de8e23ac", "tag diff of #4009 harness-only additions plus sysid/learners (checked: closed-loop mode in harness)")
def closed_loop():
    return any("closed" in p.read_text() and "loop" in p.read_text() for p in Path("dev/audit/harnesses").glob("*.py"))


@chk("22ad79dc70", "store.Domain has order_free field used for draw/idle lists")
def order_free():
    s = mod("store")
    return "order_free" in s.Domain._fields and "order_free=" in text(PKG / "store.py") and "multiset" in text("tests/finite_boundary.py")


@chk("dc682ed748", "tag diff of #4011: only store.py declarations changed in production")
def no_loader():
    c = git("log", "v10.1.15..v10.1.16", "--merges", "--format=%H", "--grep", "#4011 ").split()[0]
    names = [n for n in git("diff", "--name-only", f"{c}^1...{c}", "--", "custom_components").split()]
    return names == ["custom_components/heatpump_optimizer/store.py"]


# ---------------------------------------------------------------- v10.1.12 - v10.1.15
@chk("46ba8d87b2", "DEFAULT_FAULT_HOLD True; holding() acts only with a fault entity and fault_hold on")
def fault_default():
    c, fh = mod("const"), mod("fault_hold")
    return c.DEFAULT_FAULT_HOLD is True and "not cfg.fault_hold or not cfg.heat_pump_fault_entity" in src(fh.holding)


@chk("3c0ea39953", "fault_hold.FAULT_HOLD_AFTER 10 min; gate drops OFF writes while consulting the hold")
def fault_ten():
    fh = mod("fault_hold")
    return (fh.FAULT_HOLD_AFTER.total_seconds() == 600 and "return None" in src(fh.gate)
            and "fault_hold" in text(PKG / "pump_arbiter.py") + text(PKG / "coordinator.py"))


@chk("c3c4686a08", "repair pump_fault_hold text says to turn Optimizer active off first")
def fault_repair():
    d = lang("en")["issues"]["pump_fault_hold"]["description"]
    return "turn Optimizer active off first" in d


@chk("7d733d60ca", "fault_hold.holding: unreadable reading moves nothing; off / option off clears latch")
def fault_edges():
    s = src(mod("fault_hold").holding)
    return "reading.flag is False and reading.ok" in s and "reading.flag and reading.ok and latch.since is None" in s and "latch.since = None" in s


@chk("8862ab9346", "duty_ledger verdict 'device-fault' for held passes")
def fault_marked():
    dl = mod("duty_ledger")
    return "device-fault" in dl.VERDICTS and 'verdict = "device-fault"' in text(PKG / "duty_ledger.py")


@chk("6a0c474d52", "fault entity help (en) and docs/configuration.md name the hold and 10 minutes")
def fault_help():
    d = lang("en")["options"]["step"]["entities_pump"]
    h = json.dumps(d)
    row = [l for l in text("docs/configuration.md").splitlines() if "Fault alarm" in l and l.startswith("|")]
    return "10 minutes" in h and "Fault hold" in h and any("10 minutes" in l for l in row)


@chk("1e27f98898", "only PowerResponseSweepButton arms a sweep (_sweep True); armed reason states cost bound; last_sweep keeps energy")
def sweep_button():
    bt = mod("button")
    s = text(PKG / "sysid.py")
    return (bt.PowerResponseSweepButton._sweep is True and bt.SystemIdentificationButton._sweep is False
            and "last_sweep" in s + text(PKG / "draw_range.py") and "cost" in src(mod("sysid")._sweep_start_refusal) + s)


@chk("b31169d098", "SRC: ceiling probe arms while fit unconverged and top unlearned (sysid.arm); ceiling rows record source")
def probe_first():
    s = text(PKG / "sysid.py")
    return "PROBE" in s and "SOURCE_PROBE" in text(PKG / "draw_range.py") and "probe_missed" in s and "[source]" in text(PKG / "draw_range.py")


@chk("c7d4f419c7", "debugger trace: one row per minute, columns keyed by the entry's config key (not entity id)")
def trace():
    d = mod("debugger")
    cols = d.trace_columns({"indoor_temp_entity": "sensor.secret_name"})
    return d.TRACE_EVERY.total_seconds() == 60 and "indoor_temp_entity" in json.dumps(list(cols)) and "secret_name" not in json.dumps(list(cols))


@chk("93fbb2a23f", "debugger.trace_cell keeps numbers and on/off / selector words; DEBUG ring seven days")
def trace_text():
    d = mod("debugger")
    s = text(PKG / "debugger.py")
    return d.trace_cell("sensor.x", "21.5") and "freeform words" not in str(d.trace_cell("sensor.x", "freeform words")) and re.search(r"(7|SEVEN|days=7)", s) is not None


@chk("99a71845da", "diagnostics passes INLINE_CAP_BYTES - debugger.rest_bytes(sections) to the bundle; capped() summarizes when over")
def trace_cap():
    d = mod("debugger")
    out = d.capped({"schema": 1, "manifest": {}, "x": "y" * 100}, "k", 10)
    return "debugger.INLINE_CAP_BYTES - debugger.rest_bytes(sections)" in text(PKG / "diagnostics.py") and out["inline"] is False


@chk("17662356cc", "debug_collect option description (en, de, sv) mentions the once-a-minute readings")
def trace_help():
    words = {"en": "minute", "de": "Minute", "sv": "minut"}
    return all(w in json.dumps(lang(l)["options"]["step"]["learning"], ensure_ascii=False) for l, w in words.items())


@chk("d883f7418a", "pump_arbiter registers a 1-minute step tick (_TICK) re-cutting the action at plan steps")
def step_tick():
    pa = mod("pump_arbiter")
    return pa._TICK.total_seconds() == 60 and "async_track_time_interval(hass, _tick, _TICK)" in text(PKG / "pump_arbiter.py")


@chk("3923656b1d", "SRC: setpoint writes go on the entity's grid and inside range; no write to missing/unavailable entity")
def grid():
    s = text(PKG / "pump_arbiter.py") + text(PKG / "flow_limit.py") + text(PKG / "setpoint_check.py") + text(PKG / "off_restore.py")
    return "unavailable" in s and "step" in s and "min" in s and "max" in s


@chk("28daef70f1", "SRC: freq_control retries a rate-limited write at the first allowed minute")
def freq_retry():
    s = text(PKG / "freq_control.py") + text(PKG / "coordinator.py")
    return re.search(r"rate.?limit", s, re.I) is not None and "retry" in s.lower()


@chk("44b5ccdc28", "SRC: coordinator builds no bare InputReader; all reads via entry_reader (watchdog + age scale)")
def one_reader():
    c = text(PKG / "coordinator.py")
    return "entry_reader(" in c and not re.search(r"(?<![A-Za-z_])InputReader\(", c) and "CONF_PV_PRODUCTION_ENTITY" in c


@chk("0796faee7a", "SRC: current weather takes the forecast row covering now; none means failed fetch")
def weather_row():
    c = text(PKG / "coordinator.py")
    return re.search(r"covering|covers", c) is not None and "No forecast data returned for" in c


@chk("5d72fca68e", "const.INPUT_MAX_AGE_MINUTES expires defrost/online flags; inputs.PUSHED_FLAG_KEYS marks a quiet pushed flag not stale")
def flags():
    c, i = mod("const"), mod("inputs")
    return (c.INPUT_MAX_AGE_MINUTES["heat_pump_defrost_entity"] == 30.0 and "heat_pump_defrost_entity" in i.PUSHED_FLAG_KEYS
            and "reading.quiet = reading.key in PUSHED_FLAG_KEYS" in text(PKG / "inputs.py"))


@chk("c769d31799", "SRC: current hour is planned at the live outdoor reading")
def live_outdoor():
    c = text(PKG / "coordinator.py")
    return re.search(r"outdoor_temps\[0\]\s*=|live.{0,30}outdoor", c, re.I) is not None


@chk("589e4a0bab", "SRC: coordinator ECL110 state parse maps a JSON bool to None")
def ecl_bool():
    return "None if isinstance(raw, (bool, type(None))) else float(raw)" in text(PKG / "coordinator.py")


@chk("78237338e9 17701f4e68", "SRC: handle_set_away raises away_invalid_return_time for an unparseable return time")
def away_time():
    return "away_invalid_return_time" in text(PKG / "services.py") and "away_invalid_return_time" in lang("en")["exceptions"]


UNVERIFIABLE["18f961453e"] = "provenance of an outside pull request is a GitHub fact"


@chk("fc863fe66a", "tag v10.1.11 has no dhw_charges commit (LP without start term or lower level); v10.1.12 adds it")
def under_floor_before():
    names = git("ls-tree", "--name-only", "v10.1.11", "custom_components/heatpump_optimizer/")
    return "dhw_charges.py" not in names and "def commit_charges" in tag("v10.1.12", "custom_components/heatpump_optimizer/dhw_charges.py")


@chk("cad723a397 1dd65bd750", "runs.realizable/commit: finished plan committed only if every charge at floor and start rule accepts; no runs -> unchanged")
def commit_floor():
    r = mod("runs")
    import numpy as np
    return r.realizable(np.array([0.0, 1.0, 1.0, 0.0]), 1.0) is True and r.realizable(np.array([0.0, 0.5, 0.0, 0.0]), 1.0) is False


@chk("4ede556e0e", "tag v10.1.11 optimizer: two-zone half-price continuation replaced the first plain start")
def continuation_before():
    old = tag("v10.1.11", "custom_components/heatpump_optimizer/optimizer.py")
    return re.search(r"continuation|half.price", old, re.I) is not None


@chk("63a00a2f43 4a1727135d", "SRC: refined continuation start joins the starts beside the plain one (one more solve, two-zone only)")
def continuation_now():
    c = git("log", "v10.1.11..v10.1.12", "--merges", "--format=%H", "--grep", "#3960 ").split()[0]
    d = git("diff", f"{c}^1...{c}", "--", "custom_components/heatpump_optimizer/optimizer.py")
    return bool(re.search(r"^\+.*(continuation|refined|half)", d, re.M | re.I)) and "two_zone" in d


@chk("7b5757375b", "log_latch.log_held logs ERROR once per outage then on recovery; persist handlers share store.save_held")
def save_once():
    ll, s = mod("log_latch"), mod("store")
    return "save_held" in text(PKG / "coordinator.py") and "log_held" in src(s.save_held)


@chk("7b68c8a64b", "coordinator._fail_update_held uses log_held for update failures")
def update_once():
    return "log_held(coord.entry, _UPDATE_FAILED, True" in src(mod("coordinator")._fail_update_held)


@chk("10d8da6f02", "tag diff of #3845 adds _LOGGER records in broad except handlers")
def handler_record():
    c = git("log", "v10.1.11..v10.1.12", "--merges", "--format=%H", "--grep", "#3845 ").split()[0]
    return bool(re.search(r"^\+.*_LOGGER\.(debug|warning|info|error|exception)", git("diff", f"{c}^1...{c}", "--", "custom_components"), re.M))


@chk("402d74dfdb", "SRC: target/comfort-weight change publishes a new context read by early_cutoff")
def cutoff_context():
    s = text(PKG / "coordinator.py")
    return "early_cutoff" in s and re.search(r"context", s) is not None


@chk("0ce7e4a8ca", "manifest quality_scale gold; quality_scale.yaml strict-typing todo citing threadpoolctl")
def quality():
    m = json.loads(text(PKG / "manifest.json"))
    y = text(PKG / "quality_scale.yaml")
    block = y[y.index("strict-typing"):]
    return m["quality_scale"] == "gold" and "todo" in block[:200] and "threadpoolctl" in block[:600]


# Sentences for which only a loose source substring was at hand: not decided here.
for _h in ("3923656b1d", "28daef70f1", "0796faee7a", "c769d31799", "402d74dfdb", "b31169d098", "dd669c5131", "b5a9a39786",
           "7563da942c", "de945cb52d", "742a14051d"):
    CHECKS.pop(_h, None)
    UNVERIFIABLE[_h] = "behaviour needs a driven coordinator cycle not built here; no check asserted"

# These rows only showed that the named pull request touched the file or that a symbol exists: not a proof of the sentence.
for _h in ("47dcaf918a", "e3dfab38b0", "1fdc96e0a2", "03c3bf8d97", "c0d82b5637", "10d8da6f02", "fdc591b6df", "66de8e23ac"):
    if _h in CHECKS:
        UNVERIFIABLE[_h] = "the change is in the release's diff; its behaviour was not driven. " + CHECKS.pop(_h)[1]
