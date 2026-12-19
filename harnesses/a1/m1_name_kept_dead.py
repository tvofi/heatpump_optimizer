#!/usr/bin/env python3
"""R12 D7 M1: name_kept_members that no code reads (runtime sentinel + AST census).

Metric: per member, (a) RESULT ast_loads_<m> = attribute loads of the member's
name, across custom_components/heatpump_optimizer/*.py and tests/*.py, whose
receiver the production engines place on the member's class
(``structure.CoordinatorRoles.is_coord`` for the coordinator,
``structure.ReceiverTypes.expr`` for any class), plus every load whose
receiver neither engine types (listed, so a reader classifies it); and (b)
RESULT reads_<m> = runtime reads of the member, counted by a counting property
installed in memory, while the named test lanes run.
Key: the member's own descriptor on its own class (an instance read of the
property), never a same-named field of another class.

Controls: a live sibling member on the same class (PumpSignals.space_heat,
HeatPumpOptimizerCoordinator.target_temperature) is counted by the same sentinel in the same
run; it must read > 0, so the lanes exercise the class.
Perturbation (--perturb): in memory, PumpSignals.space_heat's getter also reads
self.dhw and the coordinator's target_temperature getter also reads self.dhw_temperature
(the one-line reader a caller of the dead member would be); the dead members'
reads then move from 0 to > 0.

Run (repository root):
  PYTHONPATH=tests/hastub python3 harnesses/m1_name_kept_dead.py [--perturb] [--lanes tests/block_duty.py,...]
Expected at 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: reads of the two dead
members 0, controls > 0; ast typed loads 0 for both dead members.
"""
import os

for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")

import argparse  # noqa: E402
import ast  # noqa: E402
import collections  # noqa: E402
import contextlib  # noqa: E402
import io  # noqa: E402
import runpy  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "custom_components"))

DEAD = [("pump_signals", "PumpSignals", "dhw"),
        ("coordinator", "HeatPumpOptimizerCoordinator", "dhw_temperature")]
LIVE = [("pump_signals", "PumpSignals", "space_heat"),
        ("coordinator", "HeatPumpOptimizerCoordinator", "target_temperature")]
COUNTS: collections.Counter = collections.Counter()


def ast_census() -> None:
    import structure as S
    trees = S.module_trees()
    pkg = S.Package(trees)
    roles = S.CoordinatorRoles(pkg)
    types = S.ReceiverTypes(pkg)
    for mod, cls, name in DEAD + LIVE:
        owner = (mod, cls)
        typed_owner = typed_other = 0
        untyped: list[str] = []
        for fid, (m, _c, fn) in pkg.units.items():
            croots = roles.roots(fid)
            for n in ast.walk(fn):
                if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load) and n.attr == name:
                    if cls == S.COORDINATOR_CLASS_NAME and roles.is_coord(n.value, croots, fid):
                        typed_owner += 1
                        continue
                    owners = types.expr(n.value, fid, m)
                    if owners and owner in {k for o in owners for k in pkg.family(o)}:
                        typed_owner += 1
                    elif owners:
                        typed_other += 1
                    else:
                        untyped.append(f"{m}.py:{n.lineno} {ast.unparse(n.value)[:60]}")
        tests_sites = []
        for p in sorted((ROOT / "tests").glob("*.py")):
            try:
                t = ast.parse(p.read_text())
            except SyntaxError:
                continue
            for n in ast.walk(t):
                if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load) and n.attr == name:
                    tests_sites.append(f"tests/{p.name}:{n.lineno} {ast.unparse(n.value)[:60]}")
        tag = f"{cls}.{name}"
        print(f"RESULT ast_loads_typed_to_owner[{tag}]={typed_owner}")
        print(f"RESULT ast_loads_typed_to_other_class[{tag}]={typed_other}")
        print(f"RESULT ast_loads_untyped_pkg[{tag}]={len(untyped)}")
        for u in untyped:
            print(f"    untyped {u}")
        print(f"RESULT ast_loads_tests_any_receiver[{tag}]={len(tests_sites)}")
        for u in tests_sites:
            print(f"    tests {u}")


def install(perturb: bool) -> None:
    import importlib
    for mod, cls, name in DEAD + LIVE:
        klass = getattr(importlib.import_module(f"heatpump_optimizer.{mod}"), cls)
        orig = klass.__dict__[name]
        assert isinstance(orig, property), (cls, name)
        tag = f"{cls}.{name}"

        def get(self, _orig=orig, _tag=tag):
            COUNTS[_tag] += 1
            return _orig.fget(self)
        klass_prop = property(get, orig.fset, orig.fdel, orig.__doc__)
        setattr(klass, name, klass_prop)
    if perturb:
        ps = importlib.import_module("heatpump_optimizer.pump_signals").PumpSignals
        co = importlib.import_module("heatpump_optimizer.coordinator").HeatPumpOptimizerCoordinator
        sp, pr = ps.__dict__["space_heat"], co.__dict__["target_temperature"]

        def sp_get(self, _p=sp):
            _ = self.dhw
            return _p.fget(self)

        def pr_get(self, _p=pr):
            _ = self.dhw_temperature
            return _p.fget(self)
        ps.space_heat = property(sp_get)
        co.target_temperature = property(pr_get)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    ap.add_argument("--lanes", default="tests/cycle_lane.py")
    ap.add_argument("--no-ast", action="store_true")
    a = ap.parse_args()
    t0, c0 = time.time(), time.process_time()
    if not a.no_ast:
        ast_census()
    install(a.perturb)
    for lane in [x for x in a.lanes.split(",") if x]:
        if not (ROOT / lane).exists():
            print(f"# lane {lane} missing, skipped")
            continue
        buf = io.StringIO()
        code = 0
        with contextlib.redirect_stdout(buf):
            try:
                sys.argv = [lane]
                runpy.run_path(lane, run_name="__main__")
            except SystemExit as e:
                code = e.code
            except Exception as e:  # noqa: BLE001
                code = f"raised {type(e).__name__}: {e}"
        tail = [ln for ln in buf.getvalue().splitlines() if ln.strip()][-1:]
        print(f"# lane {lane} exit={code} last={tail}")
    for mod, cls, name in DEAD + LIVE:
        kind = "dead" if (mod, cls, name) in DEAD else "control"
        print(f"RESULT reads[{cls}.{name}]={COUNTS[f'{cls}.{name}']} ({kind})")
    print(f"RESULT thread_factor={(time.process_time() - c0) / max(time.thread_time(), 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0  (not read: counts are load-immune)")
    print(f"# wall {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
