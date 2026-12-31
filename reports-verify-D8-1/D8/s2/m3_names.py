"""D8.M3 (round 13, seat D8-s2): names, ids, states and families of every catalogue cell.

Metric: per cell printed by `enumerate.py d8-cells`, the violations of each class below, keyed on the
delivered value: the entity built by the real async_setup_entry (its entity_id, _attr_translation_key,
options) and the text Home Assistant shows for it from translations/<lang>.json.
Sorts are ICU's (node Intl.Collator, what the frontend uses), not a hand-written table.
Command (export root): PYTHONPATH=tests/hastub:tests:custom_components <venv python> dev/audit/rounds/round13/D8/s2/m3_names.py [--table] [--perturb NAME]
Expected: see REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64, 4 cpu.
Perturbations (in memory): split (rename one member), id (empty ENTITY_FAMILY_OVERRIDES), drop (delete one state label), dup (copy a name),
words (the limit cells say limit instead of the floor/ceiling noun).
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import ast, asyncio, collections, importlib, json, re, subprocess, sys, time
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
T0, P0 = time.thread_time(), time.process_time()
from harness import FakeCoordinator, FakeEntry, FakeHass, FakeState  # noqa: E402
import heatpump_optimizer as integration  # noqa: E402
from heatpump_optimizer import const, draw_range, entity as entity_mod, hybrid_source, sensor  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

PERT = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else ""
ROOT = "custom_components/heatpump_optimizer"
cells = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d8-cells"], capture_output=True, text=True, check=True).stdout.split("\n")
cells = [c for c in cells if c]
strings = json.load(open(f"{ROOT}/strings.json"))
LANGS = sorted(f[:-5] for f in os.listdir(f"{ROOT}/translations") if f.endswith(".json"))
cat = {l: json.load(open(f"{ROOT}/translations/{l}.json")) for l in LANGS}
if PERT == "split":
    cat["en"]["entity"]["sensor"]["learning_observed_cop"]["name"] = "Observed COP"
if PERT == "drop":
    del cat["sv"]["entity"]["sensor"]["duty_step"]["state"]["no-rise"]
if PERT == "dup":
    cat["de"]["entity"]["sensor"]["cost_predicted"]["name"] = cat["de"]["entity"]["sensor"]["cost_baseline"]["name"]
if PERT == "id":
    entity_mod.ENTITY_FAMILY_OVERRIDES = {}


def coordinator(extra):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4")); hass.states.set("sensor.outdoor", FakeState("-3.0"))
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", const.CONF_DHW_TANK_VOLUME: 180.0, **extra}
    c = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    asyncio.run(c._update_current_state())
    c.data = c._build_data_dict()
    return hass, c


def roster(hass, coord):
    out = []
    entry = FakeEntry(); entry.runtime_data = coord
    for p in integration.PLATFORM_LIST:
        p = str(getattr(p, "value", p))
        asyncio.run(importlib.import_module(f"heatpump_optimizer.{p}").async_setup_entry(hass, entry, lambda es, *a, **k: out.extend((p, e) for e in es)))
    return out


opt = {}
for name in dir(const):  # every *_ENTITY slot configured, so optional entities are created
    if name.startswith("CONF_") and name.endswith("_ENTITY") and isinstance(getattr(const, name), str):
        opt.setdefault(getattr(const, name), f"sensor.{getattr(const, name)}")
opt[const.CONF_INDOOR_TEMP_ENTITY], opt[const.CONF_OUTDOOR_TEMP_ENTITY] = "sensor.indoor", "sensor.outdoor"
built, errors = {}, []
GATES = {const.CONF_ROOM_TEMPERATURE_ENTITIES: ["climate.a", "sensor.b"], const.CONF_PUMP_DUTY_MODE: "observe", "hybrid_source_enabled": True,
         const.CONF_TWO_ZONE_MODE: "on", const.CONF_UPPER_EMITTER: "floor", const.CONF_LOWER_EMITTER: "floor"}
for label, extra in (("plain", {}), ("all_slots", opt), ("gates", GATES)):
    try:
        for p, e in roster(*coordinator(extra)):
            built.setdefault((p, e._attr_translation_key), e)
    except Exception as x:  # printed, never swallowed
        errors.append(f"{label}: {type(x).__name__}: {x}")
declared = {(p, k) for p, es in strings["entity"].items() for k in es}
print("BUILD errors", errors)
print("NOT BUILT", sorted(declared - set(built)))
print("BUILT, NOT DECLARED", sorted(set(built) - declared, key=str))


def shown(l, p, k):
    e = built.get((p, k))
    # only the integration's own classes count: the stub's base also carries _attr_name = None
    if e is not None and any("_attr_name" in vars(c) and vars(c)["_attr_name"] is None for c in type(e).__mro__ if c.__module__.startswith("heatpump_optimizer")):
        info = e.device_info
        return cat[l]["device"][info["translation_key"]]["name"] if info.get("translation_key") else info["name"]
    return cat[l]["entity"].get(p, {}).get(k, {}).get("name", "")


def icu(lang, names):
    js = "const[l,n]=JSON.parse(require('fs').readFileSync(0));const c=new Intl.Collator(l,{numeric:true});if(c.resolvedOptions().locale.split('-')[0]!==l)throw Error('no ICU for '+l+' got '+c.resolvedOptions().locale);console.log(JSON.stringify(n.map((x,i)=>i).sort((a,b)=>c.compare(n[a],n[b])||a-b)))"
    return json.loads(subprocess.run(["node", "-e", js], input=json.dumps([lang, names]), capture_output=True, text=True, check=True).stdout)


fam = lambda k: const.ENTITY_FAMILY_OVERRIDES.get(k, k.split("_")[0])
rows = sorted(declared)


def splits(order):
    pos = collections.defaultdict(list)
    for i, (_, k) in enumerate(order):
        pos[fam(k)].append(i)
    return {f: 1 + sum(b != a + 1 for a, b in zip(v, v[1:])) for f, v in pos.items() if any(b != a + 1 for a, b in zip(v, v[1:]))}


viol = collections.defaultdict(list)


def leaf(tree, facet):
    ent, _, rest = facet.partition(" ")
    p, k = ent.split(".", 1)
    n = tree["entity"].get(p, {}).get(k, {})
    if rest == "name":
        return n.get("name")
    if rest.startswith("state="):
        return n.get("state", {}).get(rest[6:])
    a, _, s = rest[5:].partition(":state=")
    a = n.get("state_attributes", {}).get(a, {})
    return a.get("state", {}).get(s) if s else a.get("name")


table = collections.defaultdict(dict)
for c in cells:
    l, facet = c.split(" ", 1)
    v = leaf(cat[l], facet); en = leaf(strings, facet)
    table[facet][l] = v
    if not (isinstance(v, str) and v.strip()) and en:
        viol["missing_label"].append(c)
    elif isinstance(v, str) and v != v.strip():
        viol["padded_label"].append(c)
    if l != "en" and v and v == en:
        viol["same_as_english"].append(f"{c}: {v}")
    if l == "en" and v != en:
        viol["en_differs_from_strings"].append(c)
for l in LANGS:
    ents = [(p, k) for p, k in rows]
    names = [shown(l, p, k) for p, k in ents]
    for f, n in splits([ents[i] for i in icu(l, names)]).items():
        viol["name_family_split"].append(f"{l} {f}: {n} runs")
    for n, c in collections.Counter(x.casefold() for x in names).items():
        if c > 1:
            viol["duplicate_name"].append(f"{l} {n}")
    for p, es in cat[l]["entity"].items():
        for k, b in es.items():
            for where, st in [("state", b.get("state", {}))] + [(a, ab.get("state", {})) for a, ab in b.get("state_attributes", {}).items()]:
                for n, c in collections.Counter(x.casefold() for x in st.values()).items():
                    if c > 1:
                        viol["duplicate_state_label"].append(f"{l} {p}.{k} {where}: {n} <- {[s for s in st if st[s].casefold() == n]}")
    # one code, one word: the same state code labelled the same in English must be so in every language
    by = collections.defaultdict(set)
    for facet, t in table.items():
        if "state=" in facet and t.get("en"):
            by[(facet.rpartition("state=")[2], t["en"])].add((t.get(l), facet))
    for (s, en), vs in by.items():
        if len({x for x, _ in vs}) > 1:
            viol["one_state_two_words"].append(f"{l} {s} ({en}): {sorted(vs, key=str)}")
by_p = collections.defaultdict(list)
for (p, k), e in built.items():
    by_p[p].append((e.entity_id, k))
for p, es in by_p.items():
    for f, n in splits([(p, k) for _, k in sorted(es)]).items():
        viol["id_family_split"].append(f"{p} {f}: {n} runs")
for (p, k), e in built.items():
    o = getattr(e, "options", None) or getattr(e, "_attr_options", None)
    have = set(strings["entity"].get(p, {}).get(k, {}).get("state", {}))
    if o and set(o) != have:
        viol["options_vs_labels"].append(f"{p}.{k}: unlabelled {sorted(set(o) - have)}, dead {sorted(have - set(o))}")
# attribute codes: the labelled set against the codes the producing module holds
PRODUCED = {"refusal": hybrid_source, "freeze_reason": hybrid_source, "pump_max_power_source": draw_range, "pump_max_power_reason": draw_range,
            "pump_min_power_source": draw_range, "pump_min_power_reason": draw_range}
for p, es in strings["entity"].items():
    for k, b in es.items():
        for a, ab in b.get("state_attributes", {}).items():
            if a in PRODUCED:
                held = {n.value for n in ast.walk(ast.parse(open(PRODUCED[a].__file__).read())) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
                for s in set(ab.get("state", {})) - held:
                    viol["attr_label_without_code"].append(f"{p}.{k} {a}: {s}")
# A LIMIT WORDED AS A PART OF THE BUILDING. The cells whose English label says floor/ceiling for a
# temperature or power limit, and the noun each language has for the storey surface you stand on or look up at.
LIMIT = ["sensor.plan_narrative state=idle_coasting", "sensor.plan_narrative state=room_floor", "binary_sensor.mold_floor_breach name",
         "sensor.learning_model_status attr=pump_max_power_source:state=ceiling_probe", *(f"sensor.learning_model_status attr=pump_max_power_reason:state={s}" for s in ("awaiting_probe", "contradicted", "lapsed"))]
NOUN = {"sv": r"golv|\btak", "nb": r"gulv|\btak", "da": r"gulv|\bloft", "de": r"boden|decke", "fi": r"latti|katto"}
narr = sensor.PlanNarrativeSensor.__dict__.get("_attr_options") or built[("sensor", "plan_narrative")].options
assert {f.rpartition("=")[2] for f in LIMIT if "plan_narrative" in f} <= set(narr), "the plan narrative no longer publishes these codes"
FIX = {"Golvet": "gränsen", "golvet": "gränsen", "gulvet": "grensen", "Mögelgolv": "Mögelgräns", "Gulvgrense": "Grense", "Schimmel-Bodengrenze": "Schimmelgrenze",
       "lattiaa": "alarajaa", "takprovet": "maxprovet", "taksonden": "maksprøven", "loftsonden": "maksprøven", "kattokoettime": "enimmäistehomittaukse"}
limit_cells = 0
for facet in LIMIT:
    for l, rx in NOUN.items():
        t = table[facet][l]; limit_cells += 1
        if PERT == "words":
            for a, b in FIX.items():
                t = t.replace(a, b)
        if re.search(rx, t, re.I):
            viol["limit_as_building_part"].append(f"{l} {facet}: {t}")
# Null control: a name that means the physical floor must carry the noun or a storey word; the limit cells the same catalogue words as a limit must not.
null = [(l, f) for f in ("sensor.plan_narrative state=comfort_floor", "sensor.plan_narrative state=later_floor") for l, rx in NOUN.items() if re.search(rx, table[f][l], re.I)]
phys = [l for l, rx in NOUN.items() if re.search(rx, table["sensor.floor_heating_return_temperature name"][l], re.I)]
print(f"RESULT limit_cells={limit_cells} cells")
print(f"RESULT null_limit_worded_as_limit={len(null)} count")
print(f"RESULT control_physical_floor_names_hit={len(phys)} of_{len(NOUN)}")
if "--table" in sys.argv:
    for facet, t in table.items():
        print("T", facet, "|", " | ".join(f"{l}:{t[l]}" for l in ["en", "sv", "nb", "da", "de", "fi"]))
    for l in LANGS:
        names = [shown(l, p, k) for p, k in rows]
        print("SORT", l, "; ".join(names[i] for i in icu(l, names)))
KLASSES = ["missing_label", "padded_label", "en_differs_from_strings", "same_as_english", "name_family_split", "id_family_split",
           "duplicate_name", "duplicate_state_label", "one_state_two_words", "options_vs_labels", "attr_label_without_code", "limit_as_building_part"]
for c in KLASSES:
    for v in viol[c]:
        print("V", c, v)
print(f"RESULT cells_examined={sum(len(t) for t in table.values())} cells")
print(f"RESULT entities_built={len(set(built) & declared)} of_{len(declared)}")
for c in KLASSES:
    print(f"RESULT {c}={len(viol[c])} count")
print(f"RESULT thread_factor={(time.process_time() - P0) / max(time.thread_time() - T0, 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]}")
print(f"RESULT swapins={[int(x.split()[1]) for x in open('/proc/vmstat') if x.startswith('pswpin')][0]}")
