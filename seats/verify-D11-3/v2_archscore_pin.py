"""V2 (own), D11-s7-03, the arch-score job. Run from $HOME/audit-r13-D11-s7:  python3 v2_archscore_pin.py
Metric: checks of tests/arch_score.py's base_runs_the_gate() (it executes arch-score.yml's own score step) that go red when that step is `true`,
or the job is emptied; and whether the scoped gate selects tests/arch_score.py for a diff of that workflow. Null: the shipped file, 0 red.
"""
import os, pathlib, subprocess, sys, tempfile
SRC = pathlib.Path.cwd(); B = pathlib.Path(tempfile.mkdtemp(prefix="v2as-")); WF = ".github/workflows/arch-score.yml"; N = "      - name: Score the change, and refuse an unexplained rise"
env = dict(os.environ, PYTHONPATH="tests/hastub", GITHUB_TOKEN="", GH_TOKEN="")
DRV = "import sys; sys.path[:0]=['tests','tests/hastub']; import arch_score as a\ntry: a.base_runs_the_gate()\nexcept BaseException as e: print('FAIL raised', type(e).__name__, e)"
for mode in ("shipped", "score step true", "job emptied"):
    t = B/mode.replace(" ", "_"); subprocess.run(["git", "clone", "-q", "--shared", str(SRC), str(t)], check=True, stderr=subprocess.DEVNULL); s = (t/WF).read_text(); i = s.index(N)
    if mode == "score step true": s = s[:i] + N + "\n        run: 'true'\n"
    if mode == "job emptied": s = s[:s.index("    steps:\n")] + "    steps:\n      - run: 'true'\n"
    (t/WF).write_text(s); p = subprocess.run([sys.executable, "-c", DRV], cwd=t, env=env, capture_output=True, text=True); o = p.stdout + p.stderr
    print(f"{mode}: red={o.count('FAIL')} " + " | ".join(l.strip()[:120] for l in o.splitlines() if "FAIL" in l))
c = subprocess.run([sys.executable, "-c", "import sys; sys.path[:0]=['tests']; import closure as c\nfor w in ('arch-score.yml','hassfest.yml','tests.yml','validate.yml'): print(w, repr(c.select(['.github/workflows/'+w]))[:600])"], cwd=SRC, env=env, capture_output=True, text=True); print(c.stdout, c.stderr[-300:])
print(subprocess.run("grep -n 'arch_score' tests/run.sh tests/closures.json .github/workflows/tests.yml | cut -c1-160 | head", shell=True, cwd=SRC, capture_output=True, text=True).stdout)
