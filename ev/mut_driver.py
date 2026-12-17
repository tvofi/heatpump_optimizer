import sys, subprocess, pathlib, os
# usage: mut.py <worktree> <name> <line> <old> <new>
wt, name, line, old, new = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
f = pathlib.Path(wt, "custom_components/heatpump_optimizer/process_plant.py")
src = f.read_text(); lines = src.split("\n")
assert old in lines[line-1], (name, lines[line-1])
lines[line-1] = lines[line-1].replace(old, new, 1)
f.write_text("\n".join(lines))
try:
    r = subprocess.run([sys.executable, "tests/features_surface.py"], cwd=wt, capture_output=True, text=True,
                       env={**os.environ, "PYTHONPATH": "tests/hastub"}, timeout=600)
    out = r.stdout + r.stderr
    fails = [l for l in out.splitlines() if "FAIL" in l][:3]
    status = "KILLED" if r.returncode else "SURVIVED"
    print(f"{status} {name} L{line} rc={r.returncode} {fails[:2] or out.strip().splitlines()[-1:]}")
finally:
    f.write_text(src)
