#!/usr/bin/env python3
"""D14.M1 the ledger's recorded detector commands, run exactly as recorded.
Metric: classes of I4, R10-SELFTEST-TABLE-SHRINK and R11-SELFTEST-TABLE-ADDITIONS whose recorded detector
command exits non-zero without a reading (a usage text, or concepts REFUSED for a missing input).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/ledger_commands.py
Hooks: tools/policy/agreement.mjs and tools/ci/selftest_scope.py:main through bugclasses.json's `detector`.
Null control: N-restore-race's recorded command, run the same way, exits 0 with a count.
Perturbation: give I4 the --py-json file governance.yml's lane gives it: it exits 0, count down by 1.
Baseline 9b111749abb5; counts, contention-immune.
"""
import json, re, shlex, subprocess, sys, tempfile
L = json.load(open("dev/audit/config/bugclasses.json"))
def run(cmd):
    cmd = re.sub(r"\bpython3\b", shlex.quote(sys.executable), cmd)
    p = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
def recorded(c):
    m = re.search(r"(?:PYTHONPATH=\S+ )?(?:python3|node) (?:-I )?[\w./-]+(?: check\b)?", L[c]["detector"]); return m[0]
dead = {}
for c in ("I4", "R10-SELFTEST-TABLE-SHRINK", "R11-SELFTEST-TABLE-ADDITIONS", "N-restore-race"):
    cmd = recorded(c); rc, t = run(cmd); dead[c] = rc != 0
    print(f"RAN {c}: `{cmd}` rc={rc} refused={t.count('REFUSED ')} usage={'usage' in t.lower() or 'Scope governance' in t[:80]} | recorded: {L[c]['detector'][:110]!r}")
with tempfile.TemporaryDirectory() as d:
    rc0, t0 = run(f"python3 -I tools/policy/agreement_py.py --out {d}/a.json"); rc, t = run(f"node tools/policy/agreement.mjs --py-json {d}/a.json")
print("PERTURBED I4 rc", rc0, rc, t.strip().splitlines()[-1][:120])
null = dead.pop("N-restore-race")
print(f"RESULT dead_commands={sum(dead.values())} classes of 3\nRESULT null_dead={int(null)} count\nRESULT perturbed_dead={sum(dead.values()) - (dead['I4'] and rc == 0)} classes of 3")
