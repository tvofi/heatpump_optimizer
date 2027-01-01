#!/usr/bin/env python3
"""D11-s7: the `record` job tells its reader a refusal fails the job, and the job is green on a refusal.

metric: false_red_claims = 1 when, for a window with an undispositioned merge, the run summary the job writes says
        "REFUSED fails this job" and no step of the job can carry that refusal to the job's conclusion; else 0.
hooks:  .github/workflows/governance.yml jobs.record steps `refusal` and "Report the refusal on the run summary"
command: python3 dev/audit/rounds/round13/D11/s7/record_summary.py [--no-coe]
The refusal step's own text runs with a `node` that exits 1 (policy_lint --record on an undispositioned merge); its
outcome and `continue-on-error` give the job's conclusion as GitHub computes it; the report step then runs unedited.
perturbation: --no-coe drops the step's `continue-on-error`: false_red_claims to zero (the job is then red, as stated).
expected: 1, exact; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux
"""
import os, re, subprocess, sys, tempfile
import yaml
S = yaml.safe_load(open(".github/workflows/governance.yml"))["jobs"]["record"]["steps"]
ref = next(s for s in S if s.get("id") == "refusal"); rep = next(s for s in S if s.get("name", "").startswith("Report the refusal"))
T = tempfile.mkdtemp(prefix="d11s7rs-"); os.mkdir(T + "/bin")
open(T + "/bin/node", "w").write('#!/bin/bash\necho "record: 1 merged pull request(s) with no disposition"\nexit 1\n'); os.chmod(T + "/bin/node", 0o755)
env = dict(os.environ, RUNNER_TEMP=T, GITHUB_STEP_SUMMARY=T + "/sum", GITHUB_OUTPUT=T + "/out", PATH=T + "/bin:" + os.environ["PATH"])
run = lambda s, **e: subprocess.run(["bash", "-e", "-c", re.sub(r"\$\{\{.*?\}\}", "v1", s["run"])], env={**env, **e}, capture_output=True, text=True)
r = run(ref); outcome = "failure" if r.returncode else "success"
coe = bool(ref.get("continue-on-error")) and "--no-coe" not in sys.argv
q = run(rep, REFUSAL_OUTCOME=outcome, WINDOW_OUTCOME="success", REPORT="false")
job = "failure" if (outcome == "failure" and not coe) or q.returncode else "success"
said = "REFUSED fails this job" in open(T + "/sum").read()
print(f"refusal step outcome={outcome} continue-on-error={coe}; report step exit {q.returncode}; job conclusion={job}; summary says it fails: {said}")
print(open(T + "/sum").read().splitlines()[0])
print(f"RESULT false_red_claims={int(said and job == 'success')} count")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
