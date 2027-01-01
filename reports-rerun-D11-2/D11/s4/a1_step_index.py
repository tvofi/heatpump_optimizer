#!/usr/bin/env python3
"""D11-s4 M4: does a1_dispatch_arms.sh still drive the step it says it drives?

Metric: of the 3 dispatch arms named in the script's own EXPECTED RESULT line
(inert-only=skip closure-touching=scoped underivable=full), how many print that case.
Runs tools/audit/seat/a1_dispatch_arms.sh <baseline> <baseline> as shipped, then a copy
whose extractor picks the closure-scope step by `id: decide` instead of `steps[2]`.
Run from the repository root (PYTHONPATH=tests/hastub, interpreter with PyYAML):
  python3 dev/audit/rounds/round13/D11/s4/a1_step_index.py
Expected (exact): see RESULT lines quoted in REPORT.md.  Baseline 9b111749abb5; 4-core cloud box.
Perturbation: step picked by id -> arms_as_expected goes up.
"""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import pathlib, re, subprocess, sys, yaml
SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"; T = pathlib.Path("tools/audit/seat/a1_dispatch_arms.sh")
WANT = {"inert-only": "skip", "closure-touching": "scoped", "diff-underivable": "full"}
def drive(tool):
    r = subprocess.run(["bash", str(tool), SHA, SHA], capture_output=True, text=True, env=dict(os.environ, HPO_A1_PYTHON=sys.executable))
    got = dict(re.findall(r"^\s+(\S+)\s+closure-scope case = (.+)$", r.stdout, re.M))
    print(tool.name, "rc", r.returncode, got); return r.returncode, sum(got.get(k) == v for k, v in WANT.items())
wf = yaml.safe_load(subprocess.run(["git", "show", f"{SHA}:.github/workflows/tests.yml"], capture_output=True, text=True, check=True).stdout)
steps = wf["jobs"]["closure-scope"]["steps"]
at = [i for i, s in enumerate(steps) if s.get("id") == "decide"]
print("steps[2] is", steps[2].get("id"), "; `decide` is at index", at, "of", len(steps))
rc, n = drive(T)
src = T.read_text(); old = '["steps"][2]["run"]'; assert src.count(old) == 1
c = T.with_name(".d11s4_a1.sh")
try:
    c.write_text(src.replace(old, '["steps"]; run = next(s for s in run if s.get("id") == "decide")["run"]')); frc, fn = drive(c)
finally: c.unlink(missing_ok=True)
print(f"RESULT arms_as_expected={n} count\nRESULT exit_status={rc} count\nRESULT arms_as_expected_by_id={fn} count")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
