#!/usr/bin/env python3
"""G4_1b -- every `raise Refuse(` statement in stamp.py's main() and the helpers it calls, one at a time
replaced by `pass`: does `stamp.py --self-test` go red?  Run from the tree root:
    PYTHONPATH=tests/hastub python3 <path>/G4_1b.py
Count key: the self-test's exit status under each single-statement mutant (an expression-statement
`raise Refuse(...)` whose whole statement sits on lines it owns). The file is restored after each.
RESULT refuse_sites=<n> survivors=<k>   (a survivor is a refusal no self-test arm drives)
"""
import ast, os, subprocess, sys, shutil, tempfile
f = "tools/release/stamp.py"
src = open(f).read()
orig = src
tree = ast.parse(src)
sites = []
for node in ast.walk(tree):
    if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) and getattr(node.exc.func, "id", None) == "Refuse":
        sites.append((node.lineno, node.end_lineno, node.col_offset))
sites.sort()
lines = src.splitlines(keepends=True)
env = dict(os.environ, PYTHONPATH="tests/hastub")
def selftest():
    return subprocess.run([sys.executable, "-I", f, "--self-test"], capture_output=True, env=env, timeout=300).returncode
assert selftest() == 0, "baseline self-test is not green"
surv = []
try:
    for lo, hi, col in sites:
        new = lines[:lo-1] + [" " * col + "pass  # MUTANT\n"] + ["\n"] * (hi - lo) + lines[hi:]
        open(f, "w").write("".join(new))
        rc = selftest()
        if rc == 0:
            surv.append(lo)
            print(f"SURVIVES line {lo}: {lines[lo-1].strip()[:110]}")
finally:
    open(f, "w").write(orig)
print(f"RESULT refuse_sites={len(sites)} survivors={len(surv)}")
