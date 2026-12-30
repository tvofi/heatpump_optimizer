"""Targeted mutants of the budget rule against slow_checks.py (beside this file). usage: python3 mutants.py <a scratch worktree>. Builder: the reviewer."""
import os, subprocess, sys
T = os.path.abspath(sys.argv[1]); C = "custom_components/heatpump_optimizer/"
CHECKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "slow_checks.py")
M = [("work.py", "        return LEAST_UNITS\n    if pace.row:", "        return FIRST_UNITS\n    if pace.row:", "two kills: not the minimum"),
     ("work.py", "    if refused:\n        return None\n", "", "refused argument ignored"),
     ("solve_gate.py", "record if due is None or gate.refused else", "record if due is None else", "a refused house is shortened"),
     ("solve_gate.py", "        gate.rerun = True", "        pass", "no retry after the first kill"),
     ("work.py", "row=0, waited=pace.waited + 1", "row=0", "waited is not counted"),
     ("boost.py", "gate.pace_saved = pace", "pass", "saved pace is not recorded"),
     ("work.py", "raised", "raised", "null: nothing changed")]
env = dict(os.environ, PYTHONPATH="tests/hastub")
for f, old, new, why in M:
    p = os.path.join(T, C, f); src = open(p, encoding="utf-8").read()
    assert old in src, (f, old)
    try:
        open(p, "w", encoding="utf-8").write(src.replace(old, new, 1))
        try:
            r = subprocess.run([sys.executable, CHECKS], cwd=T, env=env, capture_output=True, text=True, timeout=400)
        except subprocess.TimeoutExpired:
            print(f"rc=timeout {f}: {why}", flush=True)
            continue
        out = r.stdout.splitlines()
        bad = [l.strip()[5:] for l in out if l.startswith("  FAIL ")]
        done = any(l.startswith("RESULT ") for l in out)
        print(f"rc={r.returncode} failed={len(bad)}{'' if done else ' (NO RESULT LINE: the run did not finish)'} {f}: {why}")
        for name in bad:
            print(f"    FAIL {name[:110]}")
        if not done:
            print("\n".join("    | " + l for l in r.stderr.splitlines()[-15:]))
        sys.stdout.flush()
    finally:
        open(p, "w", encoding="utf-8").write(src)
