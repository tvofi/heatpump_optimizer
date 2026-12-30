"""selftest_mutants.py <tree>: run entities.py's #5030 check alone, cut out by its own source, unmutated and under five mutants of env_drift."""
import ast, sys, tempfile
from pathlib import Path
root = sys.argv[1]; sys.path[:0] = [root + "/tests"]
import env_drift as e
tree = ast.parse(Path(root, "tests/entities.py").read_text())
want = []
for n in tree.body:
    names = {t.id for t in getattr(n, "targets", []) if isinstance(t, ast.Name)} | {getattr(n, "name", "")}
    hit = isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and n.value.args and getattr(n.value.args[0], "value", "") == "may-drift carries the #5030 code-declared mover, with no claim-file line"
    if any(x.startswith("_rc4183_") for x in names) or hit: want.append(n)
code = compile(ast.Module(want, []), "entities-cut", "exec")
def run():
    out = []
    class R:
        @staticmethod
        def check(name, ok, *_): out.append(bool(ok))
    exec(code, {"R": R, "_env_drift": e, "Path": Path, "tempfile": tempfile})
    return "green" if out == [True] else f"RED {out}"
print("unmutated", run())
V = "valve_storage_low_target"
def swap(label, attr, val):
    old = getattr(e, attr); setattr(e, attr, val); print(label, run()); setattr(e, attr, old)
swap("second fixture in the constant", "RUNNER_CONDITIONAL_5030", {**e.RUNNER_CONDITIONAL_5030, "away_setback": "x"})
swap("constant emptied", "RUNNER_CONDITIONAL_5030", {})
for k in sorted(e.MAY_DRIFT_JUDGED_KEYS):
    swap(f"judged key {k} dropped", "MAY_DRIFT_JUDGED_KEYS", e.MAY_DRIFT_JUDGED_KEYS - {k})
swap("may_drift_error silenced", "may_drift_error", lambda *a: None)
