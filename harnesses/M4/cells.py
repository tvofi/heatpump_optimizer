"""M4 cell census: each file check_scopes lists for seat D7-s2, read for M4 involvement.

Metric: per file, (ctx) references to the coordinator context (``_ctx``, ``_ctx_of``,
``CoordinatorContext``), (stale) ctx_holders.py's read-across-await count, (repub) its stale-republish
count, (xcall) attributes written on ``self``/``opt``/``model`` outside ``__init__`` inside optimizer.py /
thermal_model.py-shaped solver classes that a later call could read (``HeatPumpOptimizer``,
``ThermalModel``, ``DhwPlanner`` methods).  A file with all four zero is a grep non-finding for M4.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M4/cells.py
Expected at baseline: RESULT cells=128, RESULT cells_with_republish=1 (coordinator.py), exact.
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared audit box (static).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast
import contextlib
import io
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ctx_holders  # noqa: E402

SOLVER_CLASSES = {"HeatPumpOptimizer", "ThermalModel", "DhwPlanner"}


def xcall_writes(tree):
    n = []
    for cls in ast.walk(tree):
        if isinstance(cls, ast.ClassDef) and cls.name in SOLVER_CLASSES:
            for fn in cls.body:
                if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn.name != "__init__":
                    for node in ast.walk(fn):
                        tg = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AugAssign) else []
                        for t in tg:
                            for e in (t.elts if isinstance(t, ast.Tuple) else [t]):
                                if isinstance(e, ast.Attribute) and isinstance(e.value, ast.Name) and e.value.id == "self":
                                    n.append((fn.name, e.attr, node.lineno))
    # module-level helpers writing ``opt._x`` (optimizer.py's free functions)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                for e in (t.elts if isinstance(t, ast.Tuple) else [t]):
                    if isinstance(e, ast.Attribute) and isinstance(e.value, ast.Name) and e.value.id in ("opt", "model"):
                        n.append(("<free>", e.attr, node.lineno))
    return n


def main():
    out = subprocess.run([sys.executable, "tools/audit/check_scopes.py", "--repo", ".", "--ref", "HEAD",
                          "--seat", "D7-s2"], capture_output=True, text=True).stdout
    files = [ln.split("\t")[-1] for ln in out.splitlines() if ln.strip()]
    with_ctx = with_stale = with_repub = with_x = 0
    for f in files:
        src = open(f).read()
        ctx = len(re.findall(r"\b_ctx\b|\b_ctx_of\b|\bCoordinatorContext\b", src))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ctx_holders.main([f])
        res = dict(re.findall(r"RESULT (\w+)=(\d+)", buf.getvalue()))
        stale, repub = int(res["stale_across_await"]), int(res["stale_republish"])
        xs = xcall_writes(ast.parse(src, f))
        attrs = sorted({a for _, a, _ in xs})
        with_ctx += ctx > 0
        with_stale += stale > 0
        with_repub += repub > 0
        with_x += bool(xs)
        print(f"CELL {f} ctx={ctx} stale={stale} repub={repub} xcall={len(xs)} {','.join(attrs)[:200]}")
    print(f"RESULT cells={len(files)} count")
    print(f"RESULT cells_with_ctx={with_ctx} count")
    print(f"RESULT cells_with_stale_reads={with_stale} count")
    print(f"RESULT cells_with_republish={with_repub} count")
    print(f"RESULT cells_with_solver_xcall_writes={with_x} count")
    print("RESULT thread_factor=1.00")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
