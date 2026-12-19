#!/usr/bin/env python3
"""mut.py FILE OLD NEW [CMD...]: apply one literal replacement (must match exactly once) in tree2,
run the file's self-test, print rc and last line, restore."""
import sys, subprocess, os, pathlib
T = pathlib.Path(__file__).resolve().parent / "tree2"
f, old, new = sys.argv[1], sys.argv[2], sys.argv[3]
p = T / f
src = p.read_text()
n = src.count(old)
if n != 1:
    print(f"MUT-NOT-APPLIED count={n} {f} :: {old!r}"); sys.exit(2)
cmd = sys.argv[4:] or (["python3", f, "--self-test"] if f.endswith(".py") else ["bash", f, "--self-test"])
p.write_text(src.replace(old, new))
try:
    env = dict(os.environ, PYTHONPATH="tests/hastub")
    r = subprocess.run(cmd, cwd=T, capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL, env=env)
    out = (r.stdout + r.stderr).strip().splitlines()
    fails = [l for l in out if "FAIL" in l][:3]
    print(f"rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} {f} :: {old[:70]!r} -> {new[:40]!r} | {out[-1][:150] if out else ''} | {fails}")
finally:
    p.write_text(src)
