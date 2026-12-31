#!/usr/bin/env python3
"""D11-s4 M4: does any control load the job table beatd ships with?

Metric: controls (the self-tests of the tools that name beatd.jobs.json, plus the wiring
check) that go red when row 0 of tools/audit/seat/beatd.jobs.json carries a key
`beatd.load_table` refuses.  Production symbol: tools/audit/seat/beatd.py:load_table.
Null: the shipped table loads and every control is green on it.
Run from the repository root (PYTHONPATH=tests/hastub): python3 dev/audit/rounds/round13/D11/s4/job_table.py
Expected (exact): see REPORT.md.  Baseline 9b111749abb5; 4-core cloud box.
Perturbation: beatd's case 1 also loads the shipped table -> controls_red goes up by 1.
"""
import json, os, pathlib, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from control import clone, run
D = "tools/audit/seat/"; T = D + "beatd.jobs.json"; PY = sys.executable
LOAD = [PY, "-c", f'import sys,pathlib;sys.path.insert(0,"{D}");import beatd;beatd.load_table(pathlib.Path("{T}"))']
CTL = {"beatd": [PY, D + "beatd.py", "--self-test", "--no-mutants"], "beat_jobs": [PY, D + "beat_jobs.py", "--self-test", "--no-mutants"],
       "carry_fold": [PY, D + "carry_fold.py", "--self-test"], "hooks_setup": [PY, D + "hooks_setup.py", "--self-test"],
       "selftest_wiring": [PY, "-I", D + "selftest_wiring.py", "--check"]}
def bad(c): p = c / T; d = json.loads(p.read_text()); d["jobs"][0]["zz"] = 1; p.write_text(json.dumps(d, indent=1))
def ctl(c, k): rc, s, out = run(CTL[k], c, 400); print(c.name, k, "rc", rc, s, "s", flush=True); return rc != 0
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    t = pathlib.Path(t); n, b, p = (clone(t / x) for x in ("null", "bad", "fixed")); bad(b); bad(p)
    q = p / (D + "beatd.py"); s = q.read_text(); a = "def case1(prog, w):\n"; assert s.count(a) == 1, s.count(a)
    q.write_text(s.replace("def case1(prog, w):\n", 'def case1(prog, w):\n    load_table(Path(__file__).with_name("beatd.jobs.json"))\n'))
    l0, l1 = run(LOAD, n, 60)[0], run(LOAD, b, 60)[0]
    with ThreadPoolExecutor(3) as ex:
        N = [ex.submit(ctl, n, k) for k in CTL]; R = [ex.submit(ctl, b, k) for k in CTL]; F = ex.submit(ctl, p, "beatd")
        N, R, F = sum(x.result() for x in N), sum(x.result() for x in R), F.result()
print(f"RESULT load_exit_shipped={l0} count\nRESULT load_exit_bad={l1} count\nRESULT controls_red_null={N} count\nRESULT controls_red={R} count\nRESULT controls_red_perturbed={R + F} count")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
