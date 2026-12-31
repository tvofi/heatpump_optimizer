import os, sys, subprocess
from pathlib import Path
src = Path(sys.argv[1]); sys.path.insert(0, str(src / "tests")); import mutation_table as m
t = Path(os.environ["HOME"]) / "proof/wt-ent"
subprocess.run(["git", "worktree", "add", "-q", "--detach", str(t), "HEAD"], cwd=src, check=True)
r = m.run_script("tests/entities.py", t, 5400, stop=True)
fails = [l for l in r.stdout.splitlines() if l.startswith("  FAIL ")]
print("rc", r.rc, "stopped", r.stopped, "killed", m.killed("tests/entities.py", r, m.ScriptRun(0, 0, 0.0)), f"{r.seconds:.0f}s")
print(r.stdout.splitlines()[-1])
