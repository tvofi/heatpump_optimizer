"""D14 round 12, group A -- N-no-expiry barrier: re-introductions it passes.

Metric (one line): escaped_plants = number of one-line re-introductions of an
unbounded "entry covering now" lookup into plan_step.plan_step_index that
(a) make the real function return an index for an instant two days past the
plan's last step (the class: last entry held current with no end), AND
(b) leave the real barrier (tests/entities.py _r10_covering_lookups /
_r10_covering_verdict, extracted from the test file by AST, not copied) with
an empty verdict.  Count key: the barrier's verdict over the planted package
sources plus the planted module's returned index; nothing here is relabelled.

Instrumented symbols: tests/entities.py:_r10_covering_lookups,
_r10_covering_verdict, _R10_COVERING_ALLOWED (the barrier), and
custom_components/heatpump_optimizer/plan_step.py:plan_step_index (executed
from its planted source).

Run (from the repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/A/nnoexp_barrier_escape.py
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/A/nnoexp_barrier_escape.py --literal
Expected at baseline 20d2f3a9: escaped_plants=4 (default), 0 with --literal
(every plant respelled as the barrier's recognised `bisect_right(...) - 1`);
control_flagged=1 both ways; baseline_mismatch=0; baseline_past_end_index=0.
Machine: shared sandbox, Linux.  Counts only: contention-immune.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import ast  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import types  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

_t0p, _t0t = time.process_time(), time.thread_time()
sys.path[:0] = ["tests", "custom_components"]
LITERAL = "--literal" in sys.argv
PKG = Path("custom_components/heatpump_optimizer")


def _barrier():
    """The barrier's own definitions, lifted from tests/entities.py by name."""
    src = Path("tests/entities.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    want = {"_r10_functions", "_r10_covering_lookups", "_r10_covering_verdict",
            "_R10_COVERING_ALLOWED"}
    body = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in want:
            body.append(node)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(getattr(t, "id", None) in want for t in targets):
                body.append(node)
    found = {getattr(n, "name", None) or getattr((n.targets if isinstance(n, ast.Assign) else [n.target])[0], "id", None)
             for n in body}
    assert found == want, f"barrier definitions moved: found {found}"
    ns = {"ast": ast, "Counter": Counter}
    exec(compile(ast.Module(body=body, type_ignores=[]), "tests/entities.py", "exec"), ns)
    return ns


B = _barrier()
SOURCES = {p.name: p.read_text() for p in sorted(PKG.glob("*.py"))}
PS = SOURCES["plan_step.py"]
ANCHOR = "    return covering_index(stamps, now, PLAN_STEP, PLAN_STEP)\n"
assert PS.count(ANCHOR) == 1, "plan_step_index's return line moved"

LIT = "(lambda i: i if i >= 0 else None)(bisect_right(stamps, now) - 1)"
PLANTS = {
    # The barrier's own recognised spelling: the control it must refuse.
    "control_bisect_right": LIT,
    "max_generator": "max((i for i, s in enumerate(stamps) if s <= now), default=None)",
    "count_minus_one": "(lambda i: i if i >= 0 else None)(sum(s <= now for s in stamps) - 1)",
    "bisect_alias": "(lambda i: i if i >= 0 else None)(__import__('bisect').bisect(stamps, now) - 1)",
    "reversed_next": "next((i for i in reversed(range(len(stamps))) if stamps[i] <= now), None)",
}


def planted(expr):
    return PS.replace(ANCHOR, f"    return {expr}\n")


def run_index(src, past):
    import heatpump_optimizer as _p; mod = types.ModuleType("heatpump_optimizer.plan_step_planted"); mod.__package__ = "heatpump_optimizer"
    exec(compile(src, "plan_step_planted.py", "exec"), mod.__dict__)
    t0 = datetime(2026, 12, 1, tzinfo=timezone.utc)
    plan = types.SimpleNamespace(timestamps=[t0 + timedelta(minutes=15 * k) for k in range(96)])
    return mod.plan_step_index(plan, t0 + timedelta(days=1) + past)


def verdict(src):
    found = B["_r10_covering_lookups"]({**SOURCES, "plan_step.py": src})
    return B["_r10_covering_verdict"](found)


baseline_mismatch = len(verdict(PS))
baseline_past = run_index(PS, timedelta(days=2))
print(f"RESULT baseline_mismatch={baseline_mismatch} count")
print(f"RESULT baseline_past_end_index={0 if baseline_past is None else 1} count")
escaped, control_flagged = 0, 0
for name, expr in PLANTS.items():
    expr_used = LIT if LITERAL else expr
    src = planted(expr_used)
    past = run_index(src, timedelta(days=2))
    inside = run_index(src, timedelta(hours=-1))  # still inside the plan: unchanged answer
    v = verdict(src)
    no_expiry = past is not None
    flagged = bool(v)
    print(f"  plant {name:22s} past_end_index={past} inside={inside} barrier_flagged={flagged} {sorted(v)}")
    if name == "control_bisect_right":
        control_flagged += int(flagged and no_expiry)
    elif no_expiry and not flagged:
        escaped += 1
print(f"RESULT control_flagged={control_flagged} count")
print(f"RESULT escaped_plants={escaped} count")
_p, _t = time.process_time() - _t0p, time.thread_time() - _t0t
print(f"RESULT thread_factor={(_p / _t) if _t else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    swapins = next(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin"))
except Exception:
    swapins = -1
print(f"RESULT swapins={swapins}")
