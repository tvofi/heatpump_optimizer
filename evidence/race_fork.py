"""Reviewer-built: two threads fold two git roots at once with jobs>1 (the forked
pool path); each result is compared with that root's serial fold. argv: module path, jobs, rounds."""
import sys, importlib.util, threading, subprocess, tempfile, os
from pathlib import Path
spec = importlib.util.spec_from_file_location("ss", sys.argv[1]); ss = importlib.util.module_from_spec(spec); sys.modules["ss"] = ss; spec.loader.exec_module(ss)
jobs, rounds = int(sys.argv[2]), int(sys.argv[3])
tmp = Path(tempfile.mkdtemp())
def mkroot(name, rel):
    r = tmp / name; r.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=r, check=True)
    (r / rel).parent.mkdir(parents=True); (r / rel).write_text("x\n")
    subprocess.run(["git", "add", "-A"], cwd=r, check=True)
    d = tmp / (name + "-tr"); d.mkdir()
    for i in range(6):
        lines = "\n".join(f'5 openat(AT_FDCWD<{r}>, "{rel}", O_RDONLY) = 3<{r}/{rel}>' for _ in range(20000))
        (d / f"step-s{i}.trace").write_text(lines + "\n5 +++ exited with 0 +++\n")
    return r, d
steps = [ss.Step(f"S{i}", f"s{i}", f"steps.scope.outputs.s{i} == 'true'", "x\n") for i in range(6)]
A = mkroot("a", "tools/x/a.py"); B = mkroot("b", "tools/y/b.py")
want = {k: ss.fold(d, steps, r, jobs=1) for k, (r, d) in (("a", A), ("b", B))}
assert want["a"][0]["s0"]["files"] == ["tools/x/a.py"] and want["b"][0]["s0"]["files"] == ["tools/y/b.py"], want
bad = 0
for n in range(rounds):
    got = {}
    def run(k, r, d):
        try: got[k] = ss.fold(d, steps, r, jobs=jobs)
        except Exception as e: got[k] = repr(e)
    ts = [threading.Thread(target=run, args=(k, r, d)) for k, (r, d) in (("a", A), ("b", B))]
    [t.start() for t in ts]; [t.join() for t in ts]
    if got != want:
        bad += 1
        if bad == 1: print("first diff:", {k: (str(got[k])[:200]) for k in got if got[k] != want[k]})
print(f"{sys.argv[1]} jobs={jobs}: {bad}/{rounds} concurrent fold pairs differ from serial")
