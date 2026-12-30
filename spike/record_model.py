#!/usr/bin/env python3
"""record_model.py [--mutants]: the three repairs to the record's reader (review points 1 to 3) as a small model with its cases. Not production code.
Records are numbered refs record/<pr>/<head>/<n>. `read` answers for one required name: (ok, text)."""
import subprocess, sys
OFF = frozenset(a[5:] for a in sys.argv[1:] if a.startswith("--no-"))
def push(refs, n, rec):
    """create only: a number that exists is refused, as `--force-with-lease=<ref>:` does"""
    if n in refs and "create" not in OFF: return False
    refs[n] = rec; return True
def read(refs, name, pr_base, on_branch, owed_now, reached):
    """pr_base: the pull request's base branch now. on_branch(sha, branch). owed_now: what owed.py at the base computes.
    reached: what today's own scoping (prelude.stand_down, closure.select) says of each name."""
    if not refs: return False, "no record"
    top = max(refs)
    if sorted(refs) != list(range(1, top + 1)) and "gap" not in OFF: return False, "a number is missing"
    red = sum(any(rc for s in r["rows"].values() for rc in s.values()) for n, r in refs.items() if n < top)
    r = refs[top]; note = f"record {top} of {top}, {red} red before"
    if r["branch"] != pr_base and "branch" not in OFF: return False, f"tested for {r['branch']}, base is {pr_base}"
    if not on_branch(r["base"], pr_base) and "onbranch" not in OFF: return False, "base commit is not on that branch"
    if r["rows"].get(name) is None: return False, "name not in the record"
    if sorted(r["rows"][name]) != sorted(owed_now[name]): return False, "scripts differ from what is owed"
    if not r["rows"][name] and reached[name] and "scoping" not in OFF: return False, "no script, but today's scoping reaches this check"
    if any(r["rows"][name].values()): return False, "red; " + note
    return True, note
T = {"m1": {"main", "batch/x"}, "m2": {"main"}}
on = lambda sha, b: b in T.get(sha, ())
OW = {"fast": ["a.py", "b.py"], "browser": []}; RE = {"fast": True, "browser": False}
rec = lambda branch="main", base="m2", a=0, br=None: dict(branch=branch, base=base, rows={"fast": {"a.py": a, "b.py": 0}, "browser": br or {}})
def numbered(*rs):
    refs = {}; ok = [push(refs, n, r) for n, r in rs]; return refs, ok
g, red = rec(), rec(a=1)
CASES = [
 ("a green record", numbered((1, g))[0], "fast", "main", OW, RE, True),
 ("S2a moved to another base, record against main", numbered((1, g))[0], "fast", "batch/x", OW, RE, False),
 ("S2a with a base commit both branches hold", numbered((1, rec(base="m1")))[0], "fast", "batch/x", OW, RE, False),
 ("the branch field says main, its commit is not on main", numbered((1, rec(base="zz")))[0], "fast", "main", OW, RE, False),
 ("a red record", numbered((1, red))[0], "fast", "main", OW, RE, False),
 ("S4b red, then green pushed over it: the push is refused", numbered((1, red), (1, g))[0], "fast", "main", OW, RE, False),
 ("S4b red, then green as number 2: green, and the red is printed", numbered((1, red), (2, g))[0], "fast", "main", OW, RE, True),
 ("green, then red as number 2", numbered((1, g), (2, red))[0], "fast", "main", OW, RE, False),
 ("number 1 gone, number 2 green", numbered((2, g))[0], "fast", "main", OW, RE, False),
 ("S5 no script, today's scoping reaches the check", numbered((1, g))[0], "browser", "main", OW, {**RE, "browser": True}, False),
 ("no script, today's scoping stands the check down", numbered((1, g))[0], "browser", "main", OW, RE, True),
 ("no record", {}, "fast", "main", OW, RE, False)]
if "--mutants" in sys.argv:
    for m in ("create", "gap", "branch", "onbranch", "scoping"):
        print(f"without {m:9}", subprocess.run([sys.executable, __file__, f"--no-{m}"], capture_output=True, text=True).stdout.strip().split("\n")[-1])
    sys.exit()
bad = []
for n, refs, name, b, ow, re_, want in CASES:
    ok, why = read(refs, name, b, on, ow, re_)
    if ok is not want: bad.append(n)
    print(f"{'pass  ' if ok else 'refuse'} {n}: {why}")
print(f"cases {len(CASES)}, wrong {len(bad)}: {bad}")
