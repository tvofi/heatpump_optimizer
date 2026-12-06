import sys, subprocess, pathlib, os
# usage: mut.py name file old new test1 [test2..]
name, f, old, new, *tests = sys.argv[1:]
p = pathlib.Path(f); src = p.read_text()
n = src.count(old)
if n != 1: print(f"MUTANT {name}: anchor count {n}, NOT APPLIED"); sys.exit(2)
p.write_text(src.replace(old, new))
try:
    res = []
    for t in tests:
        r = subprocess.run(["python3", t], env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True, timeout=600)
        tail = (r.stdout + r.stderr).strip().splitlines()[-1:] or [""]
        res.append(f"{t} rc={r.returncode} [{tail[0][:140]}]")
    killed = any(" rc=0 " not in x for x in res)
    print(f"MUTANT {name}: {'KILLED' if killed else 'SURVIVED'} :: " + " | ".join(res))
finally:
    p.write_text(src)
