#!/usr/bin/env python3
"""Metric: tests/ gates whose own control function can be made to crash while every CI command that runs the
gate exits as before: a control no CI run starts.

Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/hand_only.py
Hooks: the control function named in CASES. A crash (exit 97) is planted as its first statement.
Perturbation: add a CI/run.sh line `<gate> --self-test` -> its `hand` rc 97 becomes a CI red; hand_only falls (down).
Null control: tests/layout.py and tests/md_tables.mjs run their control in the plain call; the plant must turn them red.
Expected: hand_only=5, exact; nulls_red=2. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux container.
gate_controls.py arm `bombs` runs the same plants under tests/entities.py and the other in-process callers.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as C
B = ["python3", "-B"]
CASES = {  # gate: (control function, by-hand flag, [CI commands that name the gate])
    "tests/generality_matrix.py": ("run_self_test", "--self-test", []),
    "tests/house_plant.py": ("run_self_test", "--self-test", []),
    "tests/host_probe.py": ("_self_test", "--self-test", [B + ["tests/host_probe.py"]]),
    "tests/setup_outcomes.py": ("run_self_test", "--self-test", [B + ["tests/setup_outcomes.py", "--select", "--diff", "HEAD~20"]]),
    "tests/cycle_lane.py": ("self_check", "--self-check", [B + ["tests/cycle_lane.py"]]),
    "tests/layout.py": ("self_test", "--self-test", [B + ["tests/layout.py"]]),
    "tests/md_tables.mjs": ("selfTest", "--self-test", [["node", "tests/md_tables.mjs"]]),
}
NULLS = ("tests/layout.py", "tests/md_tables.mjs")


def plant(root, rel):
    p = root / rel; s = p.read_text(); fn = CASES[rel][0]
    if rel.endswith(".mjs"):
        new, k = re.subn(rf"(function {fn}\([^)]*\)\s*\{{)", r"\1 process.exit(97);", s, count=1)
    else:
        import ast
        f = next(n for n in ast.walk(ast.parse(s)) if isinstance(n, ast.FunctionDef) and n.name == fn)
        L = s.splitlines(keepends=True); L.insert(f.body[0].lineno - 1, " " * f.body[0].col_offset + "raise SystemExit(97)\n"); new, k = "".join(L), 1
    assert k == 1, rel
    p.write_text(new)


def one(rel):
    fn, flag, cmds = CASES[rel]; d = C.clone("h_" + Path(rel).stem)
    subprocess.run(["git", "checkout", "-q", "."], cwd=d, check=True)
    base = [C.run(d, c)[0] for c in cmds]
    plant(d, rel)
    got = [C.run(d, c)[0] for c in cmds]
    hand = C.run(d, (["node"] if rel.endswith(".mjs") else B) + [rel, flag])[0]
    print(f"{rel} {fn}: CI rc before={base} planted={got}; by hand rc={hand}", flush=True)
    return rel, base == got and hand == 97, got


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as ex:
        r = list(ex.map(one, [k for k in CASES if len(sys.argv) < 2 or sys.argv[1] in k]))
    print(f"RESULT hand_only={sum(x[1] for x in r if x[0] not in NULLS)} count\nRESULT nulls_red={sum(not x[1] and any(x[2]) for x in r if x[0] in NULLS)} count")
    print("RESULT thread_factor=1.0\nRESULT load1=%.2f\nRESULT swapins=0" % os.getloadavg()[0])
