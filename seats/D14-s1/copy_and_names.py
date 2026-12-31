"""D14-s1: N-copy-style, N-name-sort, N-table-value (unit and catalogue tables), N-entity-metadata (naming half).
Metric: copy_minority = strings per language that use the rarer of two spellings of one thing (percent spacing,
  degree spacing, numeric range dash, quote style), literal HH-HH input syntax excluded; split = declared families not contiguous in a language's sort;
  table_wrong = table entries off an independently computed constant.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/copy_and_names.py [--null] [--perturb]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: see REPORT.md (exact counts). --null: each delivered string
  rewritten to the majority spelling and re-counted -> copy_minority=0. --perturb: one Swedish percent sign unspaced, one family member renamed, one unit factor off by 1 % -> all three up.
Hooked: translations/*.json as shipped, const:ENTITY_FAMILY_OVERRIDES, const:*_UNIT_TO_*, grid_fee:apply_catalog.
Machine: box B7. Counts only.
"""
import hdr, sys, json, re, collections
from heatpump_optimizer import const, grid_fee
from tools_path import COLLATION
NULL, P = "--null" in sys.argv, "--perturb" in sys.argv
B = "custom_components/heatpump_optimizer/translations/"
def walk(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items(): yield from walk(v, f"{p}/{k}")
    elif isinstance(o, str): yield p, o
PAIRS = {"percent": (r"\d%", r"\d[ \u00a0\u202f]%"), "degree": (r"\d°C", r"\d[ \u00a0\u202f]°C"),
         "range": (r"(?<![\d:-])(?!0\d-)\d+(?:[.,]\d+)?-\d+(?:[.,]\d+)?(?![\d:-])", r"(?<![\d:])(?!0\d–)\d+–\d"), "quote": (r'"[^"]+"', r"[“”„]")}
tot = 0; split = 0
for l in ("en","sv","de","fi","nb","da"):
    raw = json.load(open(B + l + ".json")); d = {k: re.sub(r"\{[^}]*\}|https?://\S+", "", s) for k, s in walk(raw)}
    if NULL: d = {k: re.sub(PAIRS["range"][0], lambda m: m.group(0).replace("-", "–"), re.sub(r"(\d)(%|°C)", "\\1\u00a0\\2", s)) for k, s in d.items()}
    if P and l == "sv": k0 = next(k for k, s in d.items() if re.search(r"\d[ \u00a0\u202f]%", s)); d[k0] = re.sub(r"(\d)[ \u00a0\u202f]%", r"\1%", d[k0])
    for n, (a, b) in PAIRS.items():
        A = [k for k, s in d.items() if re.search(a, s)]; Z = [k for k, s in d.items() if re.search(b, s)]
        m = min(A, Z, key=len); c = len(m); tot += c
        print(f"SEAM copy {l} {n}: {len(A)} vs {len(Z)} minority={c}")
        if c and c <= 12:
            for k in m: print("   ", k, "|", re.search(a if m is A else b, d[k]).group(0))
        if n == "range" and l == "en":
            for k in A[:40]: print("    range", k, re.search(a, d[k]).group(0))
    names = {}
    for plat, ents in raw["entity"].items():
        for k, v in ents.items():
            if "name" in v: names[f"{plat}.{k}"] = v["name"]
    if P and l == "en": k = next(x for x in names if x.split(".")[1].startswith("learning")); names[k] = "Zzz " + names[k]
    fam = collections.defaultdict(set)
    for k in names: t = k.split(".")[1]; fam[const.ENTITY_FAMILY_OVERRIDES.get(t, t.split("_")[0])].add(k)
    order = sorted(names, key=lambda k: COLLATION[l](names[k])); s = []
    for f, ks in fam.items():
        if len(ks) > 1:
            i = [order.index(k) for k in ks]
            if max(i) - min(i) + 1 != len(ks): s.append(f)
    split += len(s); print(f"SEAM names {l} entities={len(names)} families={sum(len(v)>1 for v in fam.values())} split={s}")
rho, cp = 0.998, 0.00116
REF = {"POWER_UNIT_TO_KW": {"W":1e-3,"kW":1,"MW":1e3,"mW":1e-6}, "ENERGY_UNIT_TO_KWH": {"kWh":1,"Wh":1e-3,"MWh":1e3},
 "PRICE_ENERGY_TO_KWH": {"kwh":1,"mwh":1e-3,"wh":1e3},
 "FLOW_UNIT_TO_KG_S": {"L/min":rho/60,"L/s":rho,"L/h":rho/3600,"m³/h":rho/3.6,"m³/s":rho*1e3,"kg/s":1,"kg/min":1/60,"kg/h":1/3600}}
bad = n = 0
for t, ref in REF.items():
    tab = dict(getattr(const, t))
    if P and t == "POWER_UNIT_TO_KW": tab["W"] *= 1.01
    for k in set(tab) | set(ref):
        n += 1; ok = k in tab and k in ref and abs(tab[k]/ref[k]-1) < 1e-9; bad += not ok
        if not ok: print("SEAM table", t, k, tab.get(k), ref.get(k))
for k, (o, f) in const.TEMPERATURE_UNIT_TO_C.items():
    x = {"F": 212.0, "K": 373.15}.get(k.strip("°")[-1] if k != "degC" else "C", 100.0); n += 1; bad += abs((x+o)*f-100) > 1e-9
for pid in grid_fee.SWEDEN_CATALOG:
    r = grid_fee.apply_catalog(pid); n += 1; ok = bool(r); bad += not ok; print("SEAM catalogue", pid, "applied", ok)
print(f"RESULT copy_minority={tot} strings"); print(f"RESULT split={split} families"); print(f"RESULT table_entries={n} entries"); print(f"RESULT table_wrong={bad} entries"); hdr.tail()
