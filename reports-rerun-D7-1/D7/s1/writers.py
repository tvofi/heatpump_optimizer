#!/usr/bin/env python3
"""Metric: coordinator_attrs / _multiassigned_attrs recounted by (a) a name-only role engine and (b) stores observed at run time.

(a) takes for the coordinator: a method's first parameter; a parameter annotated with the class or handed one at a call
of a same-named function; ``.coordinator``, ``.runtime_data``, ``._ctx`` of anything it holds; locals bound to those.
(b) hooks HeatPumpOptimizerCoordinator.__setattr__ and records (attribute, the frame that stored) over the six
tests/golden.py scenarios through construction and one update cycle; observed must be inside the ratchet's sets.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/writers.py
Instrumented: tests/structure.py:coordinator_writers and coordinator.py:HeatPumpOptimizerCoordinator.__setattr__.
Perturbation: --perturb adds ``coord._x13 = 1`` in a coordinator-annotated function of boost.py: (a) rises by 1.
Baseline 9b111749; Linux x86_64. Expected: exact.
"""
import ast
import asyncio
import collections
import datetime
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lib  # noqa: E402
import tables  # noqa: E402
S = lib.S
FN = (ast.FunctionDef, ast.AsyncFunctionDef)
NAME = S.COORDINATOR_CLASS_NAME
blob = tables.load()
want = {k: set(v) for k, v in blob["writers"].items()}
tr = lib.trees()
if "--perturb" in sys.argv:
    for p, t in tr:
        if p.stem == "boost":
            t.body += ast.parse(f"def _p13(coord: '{NAME}'):\n    coord._x13 = 1\n").body
units, hold = [], {}
for p, t in tr:
    mod = p.relative_to(S.PACKAGE_DIR).as_posix()[:-3].replace("/", ".")
    for c in [None, *[x for x in t.body if isinstance(x, ast.ClassDef)]]:
        for f in (t.body if c is None else c.body):
            if isinstance(f, FN):
                units.append((mod, c.name if c else "", f))
                a = [*f.args.posonlyargs, *f.args.args, *f.args.kwonlyargs]
                hold[id(f)] = {x.arg for x in a if x.annotation is not None and NAME in ast.unparse(x.annotation)}
                if c is not None and c.name == NAME and a:
                    hold[id(f)].add(a[0].arg)
sees = collections.defaultdict(set)     # module -> the functions a bare name can mean there
for p, t in tr:
    mod = p.relative_to(S.PACKAGE_DIR).as_posix()[:-3].replace("/", ".")
    for n in ast.walk(t):
        if isinstance(n, ast.ImportFrom) and n.level:
            sees[mod] |= {(a.asname or a.name, (n.module or "").rpartition(".")[2], a.name) for a in n.names}
byname = collections.defaultdict(list)
for u in units:
    byname[u[2].name].append(u)


def is_c(e, names):
    if isinstance(e, ast.Name):
        return e.id in names
    if isinstance(e, ast.Attribute):
        return e.attr in ("coordinator", "runtime_data") or e.attr == "_ctx" and is_c(e.value, names)
    if isinstance(e, (ast.IfExp,)):
        return is_c(e.body, names) or is_c(e.orelse, names)
    if isinstance(e, ast.Call):
        return ast.unparse(e.func).split(".")[-1] in (NAME, "_ctx_of") or ast.unparse(e.func).endswith("cast") and is_c(e.args[-1], names)
    return isinstance(e, (ast.Await, ast.NamedExpr)) and is_c(e.value, names)


grew = True
while grew:
    grew = False
    for _m, _c, f in units:
        h = hold[id(f)]
        for n in ast.walk(f):
            if isinstance(n, (ast.Assign, ast.NamedExpr)) and is_c(n.value, h):
                for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                    if isinstance(t, ast.Name) and t.id not in h:
                        h.add(t.id)
                        grew = True
            if isinstance(n, ast.Call):
                fn, args = n.func, list(n.args)
                if ast.unparse(fn).split(".")[-1] in ("partial", "async_add_executor_job") and args:
                    fn, args = args[0], args[1:]
                callee = fn.id if isinstance(fn, ast.Name) else fn.attr if isinstance(fn, ast.Attribute) else None
                for _m2, c2, g in byname.get(callee, ()):
                    if isinstance(fn, ast.Name) and _m2 != _m and (callee, _m2, g.name) not in sees[_m]:
                        continue
                    if isinstance(fn, ast.Attribute) and not c2 and ast.unparse(fn.value).split(".")[-1].lstrip("_") != _m2:
                        continue
                    params = [x.arg for x in (*g.args.posonlyargs, *g.args.args)][int(bool(c2) and not S._is_static(g)):]
                    if bool(c2) != isinstance(fn, ast.Attribute) and c2:
                        continue
                    for name, arg in [*zip(params, args), *((k.arg, k.value) for k in n.keywords)]:
                        if name and is_c(arg, h) and name not in hold[id(g)]:
                            hold[id(g)].add(name)
                            grew = True
mine = collections.defaultdict(set)
for m, c, f in units:
    h, where = hold[id(f)], f"{m}:{c + '.' if c else ''}{f.name}"
    for n in ast.walk(f):
        if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store) and n.attr != "_ctx" and is_c(n.value, h):
            mine[n.attr].add(where)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "setattr" and is_c(n.args[0], h):
            loop = [x.value for g in ast.walk(f) if isinstance(g, ast.For) and ast.unparse(g.target) == ast.unparse(n.args[1])
                    for x in ast.walk(g.iter) if isinstance(x, ast.Constant)]
            for key in [n.args[1].value] if isinstance(n.args[1], ast.Constant) else loop or ["<computed>"]:
                mine[key].add(where)
for a in sorted(set(mine) | set(want)):
    if mine.get(a, set()) != want.get(a, set()):
        print("  STATIC", a, "only mine", sorted(mine.get(a, set()) - want.get(a, set())), "only ratchet", sorted(want.get(a, set()) - mine.get(a, set())))

reach = {"private": 0, "module": 0}
MUT = S.MUTATOR_METHODS
for m, c, f in units:
    h = hold[id(f)]
    if c == NAME or (m == "coordinator" and not c and h):
        continue
    inplace = {id(x.func.value) for x in ast.walk(f) if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and x.func.attr in MUT}
    inplace |= {id(x.value) for x in ast.walk(f) if isinstance(x, (ast.Subscript, ast.Attribute)) and isinstance(x.ctx, (ast.Store, ast.Del))}
    for n in ast.walk(f):
        if isinstance(n, ast.Attribute) and is_c(n.value, h) and n.attr.startswith("_") and not n.attr.startswith("__"):
            wrote = isinstance(n.ctx, (ast.Store, ast.Del)) or id(n) in inplace
            if n.attr != "_ctx" or wrote:
                reach["module" if m == "coordinator" else "private"] += 3 if wrote else 1
                print("  REACH", m, c, f.name, n.lineno, n.attr, "write" if wrote else "read")
    for n in ast.walk(f):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("getattr", "hasattr") and len(n.args) > 1 \
                and is_c(n.args[0], h) and isinstance(n.args[1], ast.Constant) and n.args[1].value.startswith("_") and n.args[1].value != "_ctx":
            reach["module" if m == "coordinator" else "private"] += 1
            print("  REACH", m, c, f.name, n.lineno, n.args[1].value, "read by getattr")
lib.result("private_reach_static", reach["private"])
lib.result("module_reach_static", reach["module"])

sys.path[:0] = ["custom_components"]
import golden  # noqa: E402
from harness import FakeEntry, FakeHass  # noqa: E402
from heatpump_optimizer import coordinator as CO  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
K = CO.HeatPumpOptimizerCoordinator
seen = collections.defaultdict(set)
plain = K.__setattr__


last = {}


def spy(self, name, value):
    last["co"] = self
    fr = sys._getframe(1)
    path = pathlib.Path(fr.f_code.co_filename)
    if "heatpump_optimizer" in path.parts:
        qual = fr.f_code.co_qualname.split(".<locals>")[0]
        seen[name].add(f"{path.stem}:{qual}")
    else:
        seen[name].add(f"<outside>:{path.name}")
    plain(self, name, value)


K.__setattr__ = spy
errors = []
scen = golden.coordinator_scenarios()
for sc, cfg in scen.items():
    dt_util.DEFAULT_TIME_ZONE = datetime.timezone.utc
    dt_util.freeze(golden.START)
    try:
        golden._capture_coordinator(cfg)
    except Exception as e:  # noqa: BLE001 -- counted below, never hidden
        errors.append((sc, "capture", repr(e)[:160]))
    try:
        co = last["co"]                  # the scenario's own coordinator, prices and forecasts injected

        async def priced():
            return None
        object.__setattr__(co, "_fetch_tibber_prices", priced)
        asyncio.run(asyncio.wait_for(co._async_update_data(), 25))
    except Exception as e:  # noqa: BLE001
        errors.append((sc, "cycle", repr(e)[:160]))
    finally:
        dt_util.freeze(None)
K.__setattr__ = plain
K_attrs = {a: {w for w in v if not w.startswith("<outside>")} for a, v in seen.items()}
K_attrs = {a: v for a, v in K_attrs.items() if v}
for a, v in sorted(K_attrs.items()):
    if v - want.get(a, set()):
        print("  RUNTIME store the ratchet does not list:", a, sorted(v - want.get(a, set())))
print("  in the ratchet, never stored at run time here:", sorted(set(want) - set(K_attrs)))
extra = sorted(set(mine) - set(want))
print("  names (a) alone lists, present on a built coordinator:", [a for a in extra if hasattr(co, a)], "absent:", [a for a in extra if not hasattr(co, a)])
for e in errors:
    print("  RUN-ERROR", e)
lib.result("attrs_static", len(mine))
lib.result("attrs_ratchet", len(want))
lib.result("multiassigned_static", sum(len(v) > 1 for v in mine.values()))
lib.result("multiassigned_ratchet", sum(len(v) > 1 for v in want.values()))
lib.result("attrs_observed", len(K_attrs))
lib.result("attrs_observed_outside_ratchet", len(set(K_attrs) - set(want)))
lib.result("writer_pairs_observed", sum(map(len, K_attrs.values())))
lib.result("writer_pairs_observed_outside_ratchet", sum(len(v - want.get(a, set())) for a, v in K_attrs.items()))
lib.result("run_errors", len(errors))
lib.result("scenarios", len(scen))
lib.tail()
