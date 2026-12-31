#!/usr/bin/env python3
"""Metric: exit status of the positive controls that are programs of their own, not a `--self-test` flag.

Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/other_controls.py [SUBSTR]
Hooks tools/policy/policy_lint.mjs:CHECKS (through policy_lint_mutants.mjs) and each instrument named below.
Perturbation: empty one policy_lint check -> its row reads ACCEPTED and the control exits 1 (red goes up).
Expected: red=0, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux container.
"""
import os, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as C
CMDS = [["node", "tools/policy/policy_lint_mutants.mjs"], ["node", "tools/policy/policy_lint.mjs", "--hooks"], ["node", "tools/policy/policy_lint.mjs"],
        ["node", "tools/policy/brief_lint.mjs"], ["node", "tools/policy/check-wave-script.mjs"], ["node", "tools/policy/fragments_sync.mjs"], ["node", "tools/policy/rules_sync.mjs", "--check"],
        ["python3", "-I", "tools/audit/fold_ledger.py", "check"], ["python3", "-I", "tools/audit/seat/selftest_wiring.py", "--check"],
        ["python3", "-I", "tools/audit/seat/selftest_mutants.py"], ["python3", "-I", "tools/audit/seat/remerge_main_selftest.py"],
        ["python3", "-I", "tools/audit/seat/r10_bash_kill_hook_drive.py"], ["python3", "-I", "tests/throwaway_git.py", "--check"], ["python3", "-I", "tools/audit/seat/shell_hazard.py", "--check", "--all"],
        ["python3", "-I", "tools/audit/seat/bare_array.py", "--check"], ["python3", "-I", "tools/audit/seat/tmp_paths.py", "--check"],
        ["python3", "-I", "dev/audit/rounds/round6/D11/fix/codeowners_gap.py", "--check"]]
if __name__ == "__main__":
    d = C.clone("p0"); red = n = 0
    for c in CMDS:
        if len(sys.argv) > 1 and sys.argv[1] not in " ".join(c): continue
        rc, s, o = C.run(d, c); n += 1; red += rc != 0
        last = [l for l in o.strip().splitlines() if l.strip()][-1:] if o.strip() else [""]
        print(f"rc={rc} {s:.0f}s {' '.join(c)} | {last[0][:160]}", flush=True)
        if "mutants.mjs" in c[1]:
            for w in ("PIN", "SKIP", "DRIVEN", "ACCEPTED", "CRASH"): print(f"RESULT policy_{w}={len(re.findall(rf'^\s*{w}\b', o, re.M))} count", flush=True)
    print(f"RESULT other_controls={n} count\nRESULT red={red} count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
