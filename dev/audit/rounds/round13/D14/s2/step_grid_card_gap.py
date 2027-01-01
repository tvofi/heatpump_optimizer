#!/usr/bin/env python3
"""D14.M3/M5 N-step-grid: off-grid card inputs the gate's barrier does not see.
Metric: planted off-grid card inputs (one-line edits of heatpump-optimizer-card.js) that the full enumerator
flags while both gate arms (`n_step_grid.py --no-card`, the class_ratchet form, and tests/card.mjs) pass.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/step_grid_card_gap.py
Hooks: tools/audit/classes/n_step_grid.py:probe_card and tests/card.mjs over the production card file.
Null control: the unedited copy reads 0 flagged and both arms green. Perturbation: judge with the
card arm (drop --no-card from class_ratchet.json's args): missed falls to 0.
Baseline 9b111749abb5; 4-core Linux cloud box; needs Chromium. Counts, contention-immune.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
P = {"null": None,
     "temp-min-16.05": ('class="wi-temp" min="16"', 'class="wi-temp" min="16.05"'),
     "frac-min-0.605": ('class="wi-quiet-frac" min="0.6"', 'class="wi-quiet-frac" min="0.605"'),
     "temp-step-0.5": ('max="24" step="0.1"', 'max="24" step="0.5"'),
     "frac-step-0.05": ('max="1" step="0.01"', 'max="1" step="0.05"')}
def arm(k):
    with tempfile.TemporaryDirectory(prefix="d14s2-sg-") as t:
        subprocess.run(f"git archive HEAD | tar x -C {t}", shell=True, check=True)
        f = Path(t)/CARD; s = f.read_text()
        if P[k]:
            assert s.count(P[k][0]) == 1, (k, s.count(P[k][0])); f.write_text(s.replace(*P[k]))
        env = {**os.environ, "PYTHONPATH": f"{t}/tests:{t}/tests/hastub", "HPO_PLANDATA": f"{t}/plandata.json"}
        r = lambda c: subprocess.run(c, cwd=t, env=env, capture_output=True, text=True)
        full = r([sys.executable, "tools/audit/classes/n_step_grid.py"]); gate = r([sys.executable, "tools/audit/classes/n_step_grid.py", "--no-card"])
        pv = r([sys.executable, "tests/plan_view.py"]); assert pv.returncode == 0, pv.stdout[-400:] + pv.stderr[-400:]
        cm = r(["node", "tests/card.mjs"])
        g = lambda x: int(re.findall(r"seams_total=(\d+)", x.stdout)[-1]) if x.returncode == 0 else None
        fails = [l for l in cm.stdout.splitlines() if re.search(r"^\s*(FAIL|✗|not ok)", l)][:3]
        return k, g(full), g(gate), cm.returncode, fails, (cm.stdout+cm.stderr).strip().splitlines()[-1:]
missed = flagged = tight = 0
with ThreadPoolExecutor(2) as ex:
    for k, full, gate, rc, fails, tail in ex.map(arm, P):
        print(f"ARM {k} full={full} ratchet_form={gate} card_mjs_rc={rc} {fails} {tail}", flush=True)
        if P[k] and full: flagged += 1; missed += gate == 0 and rc == 0; tight += full == 0 and rc == 0
print(f"RESULT flagged_by_full={flagged} count\nRESULT missed_by_gate={missed} count\nRESULT perturbed_missed={tight} count (the ratchet judging with its card arm)\nRESULT load1={os.getloadavg()[0]:.2f}")
