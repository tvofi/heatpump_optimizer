"""D14-s1: N-dead-input, N-entry-data-placement, N-entity-metadata, N-partial-payload-parse, N-duplicated-rule, N-comment-style.
Metrics: dead = option keys no production module outside the form, the constants and the key declaration refers to;
  misplaced = keys the options pages or the assign service write that belong to entry.data; meta_wrong = live sensors whose
  (device_class, unit, state_class) triple Home Assistant's rules refuse; dropped = rows of the four published price blocks the parser loses;
  dup = upper-case constants with one name and one non-trivial literal (not bool, 0, 1) assigned at module level in two or more modules.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/static_seams.py [--perturb]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: see REPORT.md (exact); --perturb: every metric up but dup, which falls by 1.
Hooked: config_flow:_OPTION_FIELDS, entry_config:DATA_ONLY, sensor:async_setup_entry, price_model:entity_rows. Perturbation (in memory): a
  planted unread key; one slot key made data-only; one sensor's unit swapped; the raw_tomorrow block hidden; one copy of a constant renamed.
Machine: box B7. Counts only.
"""
import hdr, sys, ast, glob, os, re, asyncio, collections
import golden
from heatpump_optimizer import config_flow as cf, const, entry_config as ec, setup_slots, price_model as pm, sensor as sm
P = "--perturb" in sys.argv; B = "custom_components/heatpump_optimizer/"
names = {v: k for k, v in vars(const).items() if k.startswith("CONF_") and isinstance(v, str)}
F = cf._OPTION_FIELDS; keys = set()
def dig(o):
    if isinstance(o, str):
        if o in names: keys.add(o)
    elif isinstance(o, dict):
        for k, v in o.items(): dig(k); dig(v)
    elif isinstance(o, (list, tuple, set, frozenset)):
        for x in o: dig(x)
    elif hasattr(o, "key"): dig(o.key)
dig(F)
if P: keys.add("planted_unread_key")
skip = ("config_flow", "const.py", "entry_config.py", "assistant", "settings_index", "store_schema")
src = {os.path.basename(f): open(f, encoding="utf-8").read() for f in glob.glob(B + "*.py")}
used = collections.defaultdict(set)
for f, s in src.items():
    if f.startswith(skip): continue
    for n in ast.walk(ast.parse(s)):
        t = n.attr if isinstance(n, ast.Attribute) else n.id if isinstance(n, ast.Name) else n.value if isinstance(n, ast.Constant) and isinstance(n.value, str) else n.arg if isinstance(n, ast.keyword) else None
        if t: used[t].add(f)
dead = sorted(k for k in keys if not (used.get(k) or used.get(names.get(k, "-"))))
for k in dead: print("SEAM dead?", k, "| entry_config mentions", src["entry_config.py"].count(k))
do = set(ec.DATA_ONLY)
if P: do.add(next(iter(setup_slots.ASSIGNABLE_KEYS)))
mis = sorted((set(setup_slots.ASSIGNABLE_KEYS) | (keys - {"planted_unread_key"})) & do); print("SEAM misplaced", mis)
U = {"temperature": {"°C","°F","K"}, "temperature_delta": {"°C","°F","K"}, "power": {"W","kW","MW","mW"}, "energy": {"Wh","kWh","MWh"}, "energy_storage": {"Wh","kWh","MWh"}, "battery": {"%"}, "irradiance": {"W/m²"}, "frequency": {"Hz","kHz"}, "volume_storage": {"L","m³"}, "timestamp": {None}, "enum": {None}}
SC = {"energy": {"total","total_increasing",None}, "energy_storage": {"measurement",None}, "monetary": {"total",None}, "timestamp": {None}, "enum": {None}, "volume_storage": {"measurement",None}}
mw = n = 0; keep = []; ini = __import__("heatpump_optimizer.coordinator", fromlist=["x"]).HeatPumpOptimizerCoordinator; o = ini.__init__
def grab(self, *a, **k): o(self, *a, **k); keep.append(self)
ini.__init__ = grab; seen = set()
from harness import FakeEntry
for name, cfg in golden.coordinator_scenarios().items():
    golden._capture_coordinator(cfg); c = keep[-1]; ents = []; e = c.entry; e.runtime_data = c
    asyncio.run(sm.async_setup_entry(c.hass, e, lambda x, *a, **k: ents.extend(x)))
    for s in ents:
        dc, sc, u = (getattr(s, a, None) for a in ("device_class", "state_class", "native_unit_of_measurement"))
        dc, sc = (None if x is None else str(getattr(x, "value", x)) for x in (dc, sc)); k = type(s).__name__
        if P and k == "CurrentPowerSensor": u = "kWh"
        if k in seen: continue
        seen.add(k); n += 1; bad = (dc in U and u not in U[dc]) or (dc in SC and sc not in SC[dc]) or (dc == "monetary" and not re.fullmatch(r"[A-Z]{3}", str(u))) or (sc == "measurement" and dc in ("enum","timestamp"))
        mw += bad
        if bad: print("SEAM metadata", k, dc, sc, u)
row = lambda d, h: {"start": f"2026-03-{d:02d}T{h:02d}:00:00+01:00", "value": 1.0 + h}
att = {"unit_of_measurement": "SEK/kWh", "raw_today": [row(1, h) for h in range(24)], "raw_tomorrow": [row(2, h) for h in range(24)], "today": [row(3, h) for h in range(24)], "tomorrow": [row(4, h) for h in range(24)]}
want = 96; got = len(pm.entity_rows({k: v for k, v in att.items() if not (P and k == "raw_tomorrow")})); print("SEAM payload rows", got, "of", want)
ent = {"prices_today": [{"time": "2026-03-01T00:00:00+01:00", "price": 1.0}], "unit_of_measurement": "EUR/kWh"}; print("NOTE a prices_today/time shape parses to", len(pm.entity_rows(ent)), "rows (whether any integration publishes it was not verifiable here)")
cons = collections.defaultdict(list)
for f, s in src.items():
    for x in ast.parse(s).body:
        t = x.targets[0] if isinstance(x, ast.Assign) and len(x.targets) == 1 else x.target if isinstance(x, ast.AnnAssign) else None
        if isinstance(t, ast.Name) and t.id.strip("_").isupper() and x.value is not None:
            try: v = ast.literal_eval(x.value)
            except Exception:
                try: v = eval(compile(ast.Expression(x.value), "c", "eval"), {"__builtins__": {}})
                except Exception: continue
            if isinstance(v, (int, float, str)) and not isinstance(v, bool) and v not in (0, 1, ""): cons[(t.id, v)].append(f"{f}:{x.lineno}")
dup = {k: v for k, v in cons.items() if len(v) > 1 and not k[0].endswith("STORE_VERSION")}
urls = collections.defaultdict(list)
for f, s in src.items():
    for x in ast.walk(ast.parse(s)):
        if isinstance(x, ast.Constant) and isinstance(x.value, str) and re.fullmatch(r"https://\S+", x.value): urls[x.value].append(f"{f}:{x.lineno}")
for u, v in urls.items():
    if len({y.split(":")[0] for y in v}) > 1 and u not in {k[1] for k in dup}: dup[("url", u)] = v
if P and dup: dup.pop(next(iter(dup)))
for k, v in sorted(dup.items(), key=str): print("SEAM dup", k, v)
print(f"RESULT option_keys={len(keys)} keys"); print(f"RESULT dead={len(dead)} keys"); print(f"RESULT misplaced={len(mis)} keys"); print(f"RESULT sensors={n} classes"); print(f"RESULT meta_wrong={mw} classes")
print(f"RESULT dropped={want-got} rows"); print(f"RESULT dup={len(dup)} constants"); hdr.tail()
