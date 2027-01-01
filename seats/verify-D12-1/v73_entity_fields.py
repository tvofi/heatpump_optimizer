"""D12-s1-73, verifier's own harness.
Metric: entity-selector fields of the live options/config field tables (read from the imported
config_flow module's source by AST: any _F(...) whose selector argument calls an entity-selector
builder and is not required) that have no present/absent axis in enumerate.population_axes.
Second number: population levels without an observable, split into those product_reads.py's own
comment documents (language, units, Home Assistant versions, operation mode) and the rest.
Run (tree root): PYTHONPATH=tests/hastub python3 v73_entity_fields.py      Expected: 3; exact.
Perturbation: widen the optional_entity pattern in a scratch objective.json -> 0. Null: the
fields whose const ends in _ENTITY -> 0 missing.
"""
import ast, json, os, shutil, sys, tempfile
from pathlib import Path
R = Path.cwd(); sys.path[:0] = ["tools/audit", "tests", "custom_components"]
import enumerate as census, product_reads
t = ast.parse((R/"custom_components/heatpump_optimizer/config_flow.py").read_text())
BUILD = {"_entity_of", "_flag_entity", "_EntityByHass", "EntitySelector"}
fields, loops = set(), 0
for n in ast.walk(t):
    if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "_F":
        calls = {getattr(c.func, "id", getattr(c.func, "attr", "")) for a in n.args[2:] for c in ast.walk(a) if isinstance(c, ast.Call)}
        req = any(k.arg == "required" and getattr(k.value, "value", None) is True for k in n.keywords)
        if calls & BUILD and not req:
            if isinstance(n.args[1], ast.Name) and n.args[1].id.startswith("CONF_"): fields.add(n.args[1].id)
            else: loops += 1
axes, tot = census.population_axes(R)
miss = sorted(f for f in fields if f not in axes and f.lower()[5:] not in axes)
print("DETAIL missing", miss, "loop-built fields not read:", loops)
print(f"RESULT entity_fields={len(fields)}\nRESULT missing={len(miss)}\nRESULT null_missing_ENTITY={sum(f.endswith('_ENTITY') for f in miss)}")
obs = product_reads.observables(R, axes); no = {a: len(axes[a]) for a, v in obs.items() if not isinstance(v, tuple)}
doc = {a: n for a, n in no.items() if a in ("language", "operation_mode") or a.endswith("_unit") or a.startswith("ha_version")}
print("DETAIL documented", doc, "undocumented", {a: n for a, n in no.items() if a not in doc})
print(f"RESULT unwitnessed_levels={sum(no.values())}\nRESULT of_which_documented={sum(doc.values())}")
if miss:
    o = json.loads((R/census.OBJECTIVE).read_text())
    for a in o["population"]:
        if a["axis"] == "optional_entity": a["pattern"] = r"CONF_[A-Z0-9_]+_(?:ENTITY|FREQ_SENSOR|TEXT_ENTITIES|TEMPERATURE_ENTITIES)"
    spec, real = o, json.loads
    import unittest.mock as m
    with m.patch.object(census.json, "loads", lambda s, *a, **k: spec if '"population"' in s else real(s, *a, **k)):
        try: ax2, _ = census.population_axes(R); print(f"RESULT perturbed_missing={sum(f not in ax2 for f in miss)}")
        except BaseException as e: print("RESULT perturbed_missing=refused", repr(e)[:200])
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
