"""D8.M3 (R12 pre-intake, slice 2): ordering and naming over the CONSTRUCTED entity set.

Metric: per cell (golden.coordinator_scenarios() plus `coord_max`, which adds a room list,
pump duty and the hybrid source), the entities every platform's real async_setup_entry adds.
Count keys are what the constructed entity delivers: its `entity_id` and `_attr_translation_key`.
  family_split_<lang>   a declared family (const.ENTITY_FAMILY_OVERRIDES else key lead token,
                        >=2 constructed members) not one contiguous run in the name sort
  id_family_split       same family, same platform, not one run in the entity_id sort
  dup_name_<lang>       two constructed entities of one platform with one display name
  dup_name_global_<lang> two constructed entities (any platform) with one display name (casefolded)
  option_untranslated / state_orphan  a sensor `options` member with no strings.json state, and the reverse
  untranslated          a constructed key with no name in strings.json or a translation file
  cells_*               the d8-cells universe (tools/audit/enumerate.py d8-cells): a cell is
                        missing, a name identical to English, or placeholder set differs
Command: PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round12/D8/k2/m3.py [--enabled] [--perturb PLATFORM.KEY=English name]
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, asyncio, importlib, re, subprocess, string, time
from collections import Counter
from datetime import timedelta
from pathlib import Path

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "tests/hastub"), str(ROOT / "tests"), str(ROOT / "custom_components")]
import golden
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _with_sensor_advisor

PKG = ROOT / "custom_components/heatpump_optimizer"
SJ = json.loads((PKG / "strings.json").read_text())
LANGS = sorted(p.stem for p in (PKG / "translations").glob("*.json"))
TR = {l: json.loads((PKG / "translations" / f"{l}.json").read_text()) for l in LANGS}
SVT = str.maketrans({"å": "z\u0001", "ä": "z\u0002", "ö": "z\u0003"})
NOT = str.maketrans({"æ": "z\u0001", "ø": "z\u0002", "å": "z\u0003"})
COLL = {"en": str.casefold, "sv": lambda n: n.casefold().translate(SVT), "fi": lambda n: n.casefold().translate(SVT),
        "nb": lambda n: n.casefold().translate(NOT), "da": lambda n: n.casefold().translate(NOT),
        "de": lambda n: n.casefold().translate(str.maketrans("äöü", "aou"))}
ENABLED = "--enabled" in sys.argv
PERT = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None


def scenarios():
    s = dict(golden.coordinator_scenarios())
    s["coord_max"] = {**s["coord_all_features"], "dhw_setpoint": 55.0, "dhw_min_temperature": 45.0,
                      "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
                      "grid_fee_mode": "rules", "grid_fee_rules": "Mon-Fri 06:00-22:00 = 0.25",
                      const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.r1", "sensor.r2"],
                      const.CONF_PUMP_DUTY_MODE: const.PUMP_DUTY_MODES[2],
                      const.CONF_HYBRID_SOURCE_ENABLED: True}
    return s


OBJ = {}


def build(config):
    hass = FakeHass()
    entry = FakeEntry(data=config)
    c = HeatPumpOptimizerCoordinator(hass, entry)
    S = golden.START
    c._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "starts_at": (S + timedelta(hours=h)).isoformat(),
                  "level": "NORMAL"} for h in range(48)]
    c._weather_forecast = [{"datetime": (S + timedelta(hours=h)).isoformat(), "temperature": -5 + 3 * (h % 24) / 24,
                            "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    c._solar_radiation_forecast = [max(0.0, 200 * (1 - abs(12 - (h % 24)) / 12)) for h in range(48)]
    c._forecast_arrays()
    c.data = asyncio.run(_with_sensor_advisor(c, dict(c._build_data_dict())))
    entry.runtime_data = c
    out = []
    for plat in const.PLATFORMS:
        mod = importlib.import_module(f"heatpump_optimizer.{plat}")
        added = []

        def add(es, *a, **k):
            for e in es:
                e.hass = hass
            added.extend(es)
        asyncio.run(mod.async_setup_entry(hass, entry, add))
        for e in added:
            p = getattr(type(e), "entity_registry_enabled_default", None)
            en_ = e.entity_registry_enabled_default if isinstance(p, property) else getattr(e, "_attr_entity_registry_enabled_default", True)
            out.append((str(plat), getattr(e, "_attr_translation_key", None), e.entity_id, bool(en_)))
            OBJ[e.entity_id] = e
    return out


def name(lang, plat, key):
    src = SJ if lang == "en" and PERT is None else (TR[lang] if lang != "en" else SJ)
    n = src.get("entity", {}).get(plat, {}).get(key, {}).get("name")
    if PERT and lang == "en" and n is not None and f"{plat}.{key}" == PERT.split("=")[0]:
        n = PERT.split("=", 1)[1]
    return n


def runs(order, members):
    pos = [i for i, r in enumerate(order) if r in members]
    return 0 if len(pos) < 2 else 1 + sum(1 for a, b in zip(pos, pos[1:]) if b != a + 1)


ov = dict(const.ENTITY_FAMILY_OVERRIDES)
fam_of = lambda k: ov.get(k, k.split("_")[0])
tot = Counter()
dt_util.freeze(golden.START)
try:
    for scen, cfg in scenarios().items():
        ents = build(cfg)
        if ENABLED:
            ents = [e for e in ents if e[3]]
        for plat, key, eid, _ in ents:
            for l in LANGS:
                if name(l, plat, key) is None:
                    tot["untranslated"] += 1
                    print(f"UNTRANSLATED {scen} {l} {plat}:{key} {eid}")
        rows = [(p, k, eid) for p, k, eid, _ in ents if all(name(l, p, k) for l in LANGS)]
        fam = {}
        for p, k, _ in rows:
            fam.setdefault(fam_of(k), set()).add((p, k))
        fam = {t: m for t, m in fam.items() if len(m) >= 2}
        for l in LANGS:
            order = [(p, k) for p, k, _ in sorted(rows, key=lambda r: COLL[l](name(l, r[0], r[1])))]
            for t, m in sorted(fam.items()):
                n = runs(order, m)
                if n > 1:
                    tot[f"family_split_{l}"] += 1
                    print(f"SPLIT {scen} {l} {t} runs={n} " + str(sorted((name(l, *x) for x in m), key=COLL[l])))
            for p in sorted({r[0] for r in rows}):
                c = Counter(name(l, pp, k) for pp, k, _ in rows if pp == p)
                for nm, v in c.items():
                    if v > 1:
                        tot[f"dup_name_{l}"] += 1
                        print(f"DUPNAME {scen} {l} {p} {nm!r} x{v}")
        for p in sorted({r[0] for r in rows}):
            ids = [(pp, k) for pp, k, _ in sorted([r for r in rows if r[0] == p], key=lambda r: r[2])]
            for t, m in sorted(fam.items()):
                mm = {x for x in m if x[0] == p}
                if len(mm) >= 2 and (n := runs(ids, mm)) > 1:
                    tot["id_family_split"] += 1
                    print(f"IDSPLIT {scen} {p} {t} runs={n} " + str(sorted(e for pp, k, e in rows if (pp, k) in mm)))
        for l in LANGS:
            g = Counter(name(l, p, k).casefold() for p, k, _ in rows)
            for nm, v in g.items():
                if v > 1:
                    tot[f"dup_name_global_{l}"] += 1
                    print(f"DUPGLOBAL {scen} {l} {nm!r} x{v} " + str(sorted(e for p, k, e in rows if name(l, p, k).casefold() == nm)))
        for p, k, e in rows:
            opts = getattr(OBJ[e], "options", None) if p == "sensor" else None
            if not opts:
                continue
            decl = SJ["entity"][p][k].get("state", {})
            for o in opts:
                if o not in decl:
                    tot["option_untranslated"] += 1
                    print(f"OPTUNTR {scen} {e} {o!r}")
            for o in decl:
                if o not in opts:
                    tot["state_orphan"] += 1
                    print(f"STATEORPHAN {scen} {e} {o!r}")
        c = Counter(e for _, _, e in rows)
        for e, v in c.items():
            if v > 1:
                tot["dup_entity_id"] += 1
                print(f"DUPID {scen} {e} x{v}")
        print(f"CELL {scen} entities={len(ents)} families={len(fam)}")
finally:
    dt_util.freeze(None)

# The d8-cells universe: every strings.json entity facet per translation file.
cells = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d8-cells"], capture_output=True, text=True, check=True).stdout.split("\n")
cells = [c for c in cells if c.strip()]
fmt = lambda s: sorted(f for _, f, _, _ in string.Formatter().parse(s) if f) if isinstance(s, str) else None


def facet(tree, plat, key, spec):
    b = tree.get("entity", {}).get(plat, {}).get(key, {})
    if spec == "name":
        return b.get("name")
    if spec.startswith("state="):
        return b.get("state", {}).get(spec[6:])
    a, _, st = spec[5:].partition(":state=")
    ab = b.get("state_attributes", {}).get(a, {})
    return ab.get("state", {}).get(st) if st else ab.get("name")


for c in cells:
    lang, ref, spec = c.split(" ", 2)
    plat, key = ref.split(".", 1)
    en, v = facet(SJ, plat, key, spec), facet(TR[lang], plat, key, spec)
    tot["cells_examined"] += 1
    if v is None and en is None:
        tot["cells_no_en_text"] += 1  # a state-only attribute: strings.json declares no name either
    elif v is None:
        tot["cells_missing"] += 1
        print(f"CELLMISSING {c}")
    elif fmt(v) != fmt(en):
        tot["cells_placeholder_mismatch"] += 1
        print(f"CELLPH {c} {v!r} vs {en!r}")
    elif lang not in ("en",) and v == en and len(en) > 3 and spec == "name":
        tot["cells_name_same_as_en"] += 1
        print(f"CELLSAME {c} {v!r}")
# Two states (or two attribute states, or two attribute names) of one entity rendered alike.
for lang, tree in [("en", SJ)] + list(TR.items()):
    for pl, es in tree.get("entity", {}).items():
        for k, b in es.items():
            groups = [b.get("state", {})] + [a.get("state", {}) for a in b.get("state_attributes", {}).values() if isinstance(a, dict)]
            groups.append({a: x.get("name") for a, x in b.get("state_attributes", {}).items() if isinstance(x, dict) and x.get("name")})
            for g in groups:
                cc = Counter(v.casefold() for v in g.values())
                for nm, v in cc.items():
                    if v > 1:
                        tot["dup_state_text"] += 1
                        print(f"DUPSTATE {lang} {pl}.{k} {nm!r} x{v}")
for k in sorted(set(tot) | {"dup_state_text"} | {"untranslated", "id_family_split", "dup_entity_id", "option_untranslated", "state_orphan"} | {f"dup_name_global_{l}" for l in LANGS} | {f"family_split_{l}" for l in LANGS}):
    print(f"RESULT {k}={tot[k]} count")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
