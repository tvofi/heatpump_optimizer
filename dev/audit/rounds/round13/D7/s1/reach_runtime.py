#!/usr/bin/env python3
"""Metric: distinct (reading function, private coordinator member) pairs observed at run time from outside the coordinator,
beside the ones the ratchet's reach rows list.

HeatPumpOptimizerCoordinator.__getattribute__ records each read of a ``_x`` whose frame is package code that is neither a
method of the class, nor a coordinator.py function the ratchet charges as a helper. ``beside`` = other classes of
coordinator.py (coordinator_module_reach's ground), ``outside`` = other modules (coordinator_private_reach's).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/reach_runtime.py
Instrumented: coordinator.py:HeatPumpOptimizerCoordinator.__getattribute__; tests/structure.py:module_reach_sites.
Perturbation: --perturb spells the three constant getattr reads of CoordinatorDiagnostics.of as ``cls._read(coord, name)``
in memory: the ratchet's row falls 9 -> 6 while the observed pairs stay.
Baseline 9b111749; Linux x86_64. Expected: exact for the ratchet; observed is a lower bound (six scenarios).
"""
import ast
import asyncio
import collections
import datetime
import inspect
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lib  # noqa: E402
S = lib.S


def ratchet(perturb=False):
    tr = lib.trees()
    if perturb:
        class Spell(ast.NodeTransformer):
            def visit_Call(self, n):
                self.generic_visit(n)
                if isinstance(n.func, ast.Name) and n.func.id == "getattr" and len(n.args) == 3 and ast.unparse(n.args[0]) == "coord" \
                        and isinstance(n.args[1], ast.Constant) and n.args[1].value.startswith("_"):
                    return ast.copy_location(ast.parse(f"cls._read(coord, {n.args[1].value!r})", mode="eval").body, n)
                return n
        for p, t in tr:
            if p.stem == "coordinator":
                for c in t.body:
                    if isinstance(c, ast.ClassDef) and c.name == "CoordinatorDiagnostics":
                        Spell().visit(c)
                        ast.fix_missing_locations(c)
    pkg = S.Package(tr)
    roles = S.CoordinatorRoles(pkg, S.ReceiverTypes(pkg))
    return S.module_reach_sites(roles), S.private_reach_sites(roles), set(roles.coordinator_helpers())


mod_sites, priv_sites, helpers = ratchet()
listed = {(s[4], s[2]) for s in (*mod_sites, *priv_sites)}
if "--perturb" in sys.argv:
    m2, _p, _h = ratchet(True)
    lib.result("module_reach_ratchet_perturbed", S.reach_weight(m2))
sys.path[:0] = ["custom_components"]
import golden  # noqa: E402
from heatpump_optimizer import coordinator as CO  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
K, last, seen = CO.HeatPumpOptimizerCoordinator, {}, collections.Counter()
plain, init = K.__getattribute__, K.__init__


def get(self, name):
    if name[0] == "_" and name[1] != "_" and name != "_ctx":
        fr = sys._getframe(1)
        f = pathlib.Path(fr.f_code.co_filename)
        if "heatpump_optimizer" in f.parts and "custom_components" in f.parts:
            seen[(f.stem, fr.f_code.co_qualname.split(".<locals>")[0], name)] += 1
    return plain(self, name)


def keep(self, *a, **k):
    last["co"] = self
    init(self, *a, **k)


K.__init__, K.__getattribute__ = keep, get
errors = []
for sc, cfg in golden.coordinator_scenarios().items():
    dt_util.DEFAULT_TIME_ZONE = datetime.timezone.utc
    dt_util.freeze(golden.START)
    try:
        golden._capture_coordinator(cfg)
        co = last["co"]

        async def priced():
            return None
        co._fetch_tibber_prices = priced
        asyncio.run(co._async_update_data())
        dg = CO.CoordinatorDiagnostics
        dg.of(co, **{k: None for k, v in inspect.signature(dg.of).parameters.items() if k not in ("coord",) and v.default is v.empty})
    except Exception as e:  # noqa: BLE001 -- printed and counted
        errors.append((sc, repr(e)[:200]))
    finally:
        dt_util.freeze(None)
beside, outside = set(), set()
for (m, q, name) in seen:
    if q.startswith(K.__name__ + ".") or m == "coordinator" and ("." not in q and f"coordinator.{q}" in helpers):
        continue
    (beside if m == "coordinator" else outside).add((m, q, name))
for title, got in (("beside", beside), ("outside", outside)):
    rows = collections.defaultdict(list)
    for m, q, name in sorted(got):
        rows[f"{m}:{q}"].append(name)
    for k, v in rows.items():
        print(f"  {title} {k}: {v}")
for e in errors:
    print("  RUN-ERROR", e)
lib.result("module_reach_ratchet", S.reach_weight(mod_sites))
lib.result("private_reach_ratchet", S.reach_weight(priv_sites))
lib.result("observed_beside_pairs", len(beside))
lib.result("observed_beside_pairs_unlisted", len({(q.split(".")[-1], n) for _m, q, n in beside} - listed))
lib.result("observed_outside_pairs", len(outside))
lib.result("observed_outside_pairs_unlisted", len({(q.split(".")[-1], n) for _m, q, n in outside} - listed))
lib.result("run_errors", len(errors))
# the static side: private member paths handed as constants next to the coordinator, or listed in a table such a reader walks
paths = collections.Counter()
for p, t in lib.trees():
    for c in ast.walk(t):
        if isinstance(c, ast.ClassDef) and c.name == "CoordinatorDiagnostics":
            for n in ast.walk(c):
                if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.startswith("_") and n.value.replace(".", "").isidentifier():
                    paths[n.value] += 1
print("  constant private paths in CoordinatorDiagnostics:", dict(paths))
lib.result("private_paths_in_diagnostics", len(paths))
lib.tail()
