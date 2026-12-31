#!/usr/bin/env python3
"""List candidate places where one product fact is decided twice, across file kinds.

usage: twice.py REPO [--sample N SEED]
C1 card fallback     a literal typed beside an attribute read in the card: attr("k", 21)
C2 card orphan       an attribute name the card reads and no entity module names
C3 python fallback   .get(CONF_X, <number>) while const.py holds DEFAULT_X
C4 service bound     services.yaml number selector min/max of a field const.py or config_flow.py also bounds
C5 text number       a number with a unit in strings.json (default/between/recommended ...)
C6 const twin        a DEFAULT_/MIN_/MAX_ name of const.py bound to a literal in another module or a dataclass field
C7 name twin         (only with --names) two module-level functions sharing two or more name words, in Python, different code
"""
import ast, itertools, json, random, re, sys
from pathlib import Path
import yaml
R = Path(sys.argv[1]); P = R / "custom_components/heatpump_optimizer"
py = {p.name: p.read_text() for p in sorted(P.glob("*.py"))}
trees = {n: ast.parse(t) for n, t in py.items()}
strings = {n.value for t in trees.values() for n in ast.walk(t) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
ENT = ('sensor','binary_sensor','switch','button','number','climate','select','entity','time','water_heater')
published = {n.value for f in ENT if f + '.py' in trees for n in ast.walk(trees[f + '.py']) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
const = {}
for n in trees["const.py"].body:
    t = n.targets[0] if isinstance(n, ast.Assign) else n.target if isinstance(n, ast.AnnAssign) else None
    if isinstance(t, ast.Name) and n.value is not None:
        try: const[t.id] = ast.literal_eval(n.value)
        except Exception: pass
num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
out = []
add = lambda fam, where, text: out.append((fam, where, text))
card = P / "www/heatpump-optimizer-card.js"
seen = set()
for i, l in enumerate(card.read_text().splitlines(), 1):
    for m in re.finditer(r'\b(?:attr|attrRaw)\(\s*["\'](\w+)["\']\s*(?:,\s*([^,()]+))?\)', l):
        k, d = m.group(1), (m.group(2) or "").strip()
        if re.fullmatch(r"-?\d[\d.]*|[A-Z][A-Z_]{3,}", d): add("C1", f"{card.name}:{i}", f"{k} falls back to {d}")
        if k not in published and k not in seen: seen.add(k); add("C2", f"{card.name}:{i}", f"{k} read, no entity module names it")
for f, t in trees.items():
    for n in ast.walk(t):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and len(n.args) == 2:
            k, d = n.args
            name = k.id if isinstance(k, ast.Name) else k.attr if isinstance(k, ast.Attribute) else None
            if name and name.startswith("CONF_") and isinstance(d, ast.Constant) and (num(d.value) or isinstance(d.value, bool)) and "DEFAULT_" + name[5:] in const:
                add("C3", f"{f}:{n.lineno}", f"{name} falls back to {d.value!r}; DEFAULT_{name[5:]}={const['DEFAULT_'+name[5:]]!r}")
        if f != "const.py" and isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and isinstance(n.value, ast.Constant) and num(n.value.value):
            D = "DEFAULT_" + n.target.id.upper()
            if D in const: add("C6", f"{f}:{n.lineno}", f"{n.target.id}={n.value.value!r}; {D}={const[D]!r}")
        if f != "const.py" and isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            a = n.args; pos = a.posonlyargs + a.args
            for g, d in list(zip(pos[len(pos)-len(a.defaults):], a.defaults)) + list(zip(a.kwonlyargs, a.kw_defaults)):
                D = "DEFAULT_" + g.arg.upper()
                if isinstance(d, ast.Constant) and num(d.value) and D in const: add("C6", f"{f}:{n.lineno}", f"{n.name}({g.arg}={d.value!r}); {D}={const[D]!r}")
svc = yaml.safe_load((P / "services.yaml").read_text())
flow = py["config_flow.py"]
def fields(d):
    for k, v in (d or {}).items():
        if isinstance(v, dict) and "fields" in v and "selector" not in v: yield from fields(v["fields"])
        else: yield k, v
for s, d in svc.items():
    for k, v in fields((d or {}).get("fields")):
        sel = ((v or {}).get("selector") or {}).get("number")
        if sel: add("C4", f"services.yaml:{s}.{k}", f"min={sel.get('min')} max={sel.get('max')} default={(v or {}).get('default')}")
def walk(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items(): yield from walk(v, f"{p}.{k}")
    elif isinstance(o, str): yield p[1:], o
for p, s in walk(json.loads((P / "strings.json").read_text())):
    m = re.search(r"[^.]*\b(default|between|at least|at most|up to|typical\w*|recommend\w*|normally|usually|every|after|within|below|above)\b[^.]*\d[^.]*", s, re.I)
    if m: add("C5", f"strings.json:{p}", m.group(0).strip()[:170])
stop = {"async", "get", "from", "to", "the", "of", "in", "is", "for", "and", "step", "read", "value", "test", "self", "setup", "entry"}
fn = [(f, n.name, n.lineno, {w for w in n.name.strip("_").split("_") if w not in stop and len(w) > 2}) for f, t in trees.items() for n in t.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
for a, b in itertools.combinations(fn, 2) if '--names' in sys.argv else ():
    if a[1] != b[1] and len(a[3] & b[3]) >= 2: add("C7", f"{a[0]}:{a[2]}", f"{a[1]} ~ {b[0]}:{b[2]} {b[1]}")
if "--sample" in sys.argv:
    i = sys.argv.index("--sample"); random.seed(int(sys.argv[i+2])); out = random.sample(out, int(sys.argv[i+1]))
for r in out: print("\t".join(r))
for f in sorted({r[0] for r in out}): print(f"RESULT {f}={sum(r[0]==f for r in out)}")
print(f"RESULT total={len(out)}")
