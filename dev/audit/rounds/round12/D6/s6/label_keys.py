"""Metric: German label units (field, page, menu, option, entity, state, service names) whose key no production code or services.yaml
defines, or whose stated unit/number differs from the English label (the schema's own unit strings are in English labels).
Run: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12/D6/s6/label_keys.py"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkenv as E, unitmap as U
en = E._flat("en")
lits = set()
import ast
for f in E.CC.glob("*.py"):
    for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
        if isinstance(n, ast.Constant) and isinstance(n.value, (str, int)): lits.add(str(n.value))
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)): lits.add(re.sub(r"^_?async_step_", "", n.name))
yaml = (E.CC / "services.yaml").read_text(encoding="utf-8")
SKIP = {"config", "options", "selector", "entity", "services", "issues", "step", "data", "data_description", "sections", "menu_options", "title",
        "name", "description", "state", "state_attributes", "fields", "fix_flow", "flow_title", "options"}
UNIT = re.compile(r"\((kWh/°C|kW/°C|°C|kW|K|min|COP)\b")
def missing(key):
    """The key segments nothing defines."""
    out = []
    for p in key.split("/"):
        if p in SKIP or p in lits or re.search(rf"^\s*{re.escape(p)}:", yaml, re.M): continue
        if any(p.startswith(l) and len(l) > 8 for l in lits) or any(l and len(l) > 3 and p.endswith(l) for l in lits): continue
        out.append(p)
    return out
def verdict(key, text):
    """(ok, detail) for one label unit."""
    m = missing(key)
    if m: return False, f"no code defines {m}"
    if UNIT.findall(text) and UNIT.findall(text) != UNIT.findall(en[key]): return False, "unit differs"
    num = lambda s: re.findall(r"\d+", s)
    if num(E.de(key).replace("Vierwege", "4-Wege")) != num(en[key]): return False, f"numbers differ {num(E.de(key))} {num(en[key])}"
    return True, "key defined; unit and numbers as in the English label"
if __name__ == "__main__":
    lab = set(json.loads((U.HERE / "labels.json").read_text())); bad = n = 0
    for uid, k, t in U.keyed_units():
        if uid not in lab: continue
        n += 1; ok, why = verdict(k, t)
        if not ok: bad += 1; print("BAD", k, "|", t, "|", why)
    print(f"RESULT labels={n} count"); print(f"RESULT bad_labels={bad} count")
