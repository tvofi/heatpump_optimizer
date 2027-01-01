#!/usr/bin/env python3
"""D11-s7: a crashed `nightly_gate.py decide` ends the job green, runs no lane, and the next night calls the sha proven.

metric: unproven_lanes = lanes whose inputs changed since their last green run, that did not run on the night
        the decide crashed, and that the next night at the same sha skips as `unchanged`.
hooks:  tools/ci/nightly_gate.py:decide / new_record, driven through the run text of
        .github/workflows/nightly.yml nightly-gate step `decide` and nightly-gate-record step `record` (bash -e, as GitHub)
command: python3 dev/audit/rounds/round13/D11/s7/nightly_fail_open.py [--pipefail] [--nofault]
fault:  `git ls-files` exits 128 once (a PATH shim), so decide raises CalledProcessError; --nofault is the null control.
perturbation: --pipefail puts `set -o pipefail` in front of the decide step: unproven_lanes to zero.
expected: 6 unproven_lanes, exact; 0 with --pipefail; 0 with --nofault. baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; linux
"""
import json, os, re, subprocess, sys, tempfile
import yaml
A = sys.argv[1:]
ROOT = os.getcwd()
J = yaml.safe_load(open(".github/workflows/nightly.yml"))["jobs"]
LANES = ["mutation-nightly", "mutation-ledger", "slow", "setup-outcomes", "nightly-ha (stable)", "nightly-ha (floor)"]
T = tempfile.mkdtemp(prefix="d11s7nf-"); W = T + "/w"
g = lambda *a: subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", *a], cwd=W, check=True, capture_output=True, text=True).stdout.strip()
os.mkdir(W); subprocess.run(f"git ls-files -z --cached | xargs -0 ls -d 2>/dev/null | tar -cf - -T - | tar -xf - -C {W}", shell=True, check=True)
g("init", "-q"); g("add", "-Af"); g("commit", "-qm", "A"); shaA = g("rev-parse", "HEAD")
with open(W + "/tools/ci/nightly_gate.py", "a") as f:     # a `common` path: an input of every lane
    f.write("\n# touched\n")
g("commit", "-qam", "B"); shaB = g("rev-parse", "HEAD")
os.mkdir(T + "/bin"); git = subprocess.run(["which", "git"], capture_output=True, text=True).stdout.strip()
open(T + "/bin/git", "w").write(f'#!/bin/bash\n[ "$1" = ls-files ] && exit 128\nexec {git} "$@"\n'); os.chmod(T + "/bin/git", 0o755)


def step(job, sid, env, fault=False, pre=""):
    s = next(x for x in J[job]["steps"] if x.get("id") == sid)
    out = tempfile.mkstemp(dir=T)[1]
    e = dict(os.environ, RUNNER_TEMP=T + "/rt", GITHUB_OUTPUT=out, GITHUB_STEP_SUMMARY=T + "/sum", GITHUB_SHA=shaB, GITHUB_RUN_ID="2", **env)
    if fault: e["PATH"] = T + "/bin:" + e["PATH"]
    open(T + "/s.sh", "w").write(pre + s["run"])
    p = subprocess.run(["bash", "-e", T + "/s.sh"], cwd=W, env=e, capture_output=True, text=True)
    return p.returncode, dict(l.split("=", 1) for l in open(out).read().splitlines() if "=" in l), p


def rec(d): json.dump(d, open(T + "/rt/nightly-gate/record.json", "w"))


os.makedirs(T + "/rt/nightly-gate")
rec({"sha": shaA, "ha": "1", "lanes": {l: {"sha": shaA, "run": "1"} for l in LANES}})
pre = "set -o pipefail\n" if "--pipefail" in A else ""
rc, out, p = step("nightly-gate", "decide", {"HA_VERSION": "1", "FORCED": "false"}, fault="--nofault" not in A, pre=pre)
print("night 1 decide: step exit", rc, "| outputs", {k: v for k, v in out.items() if k not in ("satisfied",)}, "|", (p.stderr.strip().splitlines() or ["-"])[-1][:120])
gate = "success" if rc == 0 else "failure"
on = lambda k: out.get(k) == "true" and gate == "success"
key = {"mutation-nightly": "mutation_nightly", "slow": "slow", "setup-outcomes": "setup_outcomes", "nightly-ha": "ha",
       "mutation-ledger": "mutation_ledger", "mutation-ledger-plan": "mutation_ledger", "mutation-ledger-push": "mutation_ledger"}
for j, k in key.items():                         # the lane's own `if:` is what is applied here
    assert j == "mutation-ledger-push" or f"needs.nightly-gate.outputs.{k} == 'true'" in " ".join(J[j]["if"].split()), j
needs = {"nightly-gate": {"result": gate}, **{j: {"result": "success" if on(k) else "skipped"} for j, k in key.items()}}
ran = {l for l in LANES if needs[l.split(" (")[0]]["result"] == "success"}
rc2, out2, p2 = step("nightly-gate-record", "record", {"NEEDS": json.dumps(needs), "HA_VERSION": "1", "HA_IMAGES": out.get("ha_images", "")})
print("night 1 record: step exit", rc2, "| save =", out2.get("save"), "| lanes run", len(ran))
if out2.get("save") == "true":
    rec(json.load(open(T + "/rt/nightly-gate-new/record.json")))
rc3, out3, p3 = step("nightly-gate", "decide", {"HA_VERSION": "1", "FORCED": "false"})
print("night 2 at the same sha:", p3.stdout.strip().splitlines()[-1][:200])
skipped2 = {l for l in LANES if f"  {l}: skip -- unchanged" in p3.stdout}
print(f"RESULT gate_job_green_after_crash={int(rc == 0 and '--nofault' not in A)} count")
print(f"RESULT unproven_lanes={len(skipped2 - ran)} lanes")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
subprocess.run(["rm", "-rf", T])
