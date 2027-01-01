#!/usr/bin/env python3
"""D11.M2, OpenSSF badge `regression_tests_added50` (silver): bug-fix merges that also touch tests/.

Metric: first-parent merges of the last six months whose title starts with `fix` and that
  change custom_components/; share of them that also change a file under tests/.
Run:  python3 dev/audit/rounds/round13/D11/s2/fix_tests.py --repo <full clone> [--perturb]
Hooks: git history of main at the baseline (record, no production symbol). Expected 104 of 108.
Perturbation: --perturb drops tests/ paths in memory: 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux container; counts only.
"""
import argparse, re, subprocess
a = argparse.ArgumentParser(); a.add_argument("--repo", default="."); a.add_argument("--perturb", action="store_true"); a = a.parse_args()
t = subprocess.run(["git", "-C", a.repo, "log", "--first-parent", "--since=2026-07-01", "--until=2026-12-31T19:15:35Z",
                    "--format=@%H %b", "-m", "--name-only", "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"], capture_output=True, text=True, check=True).stdout
n = k = 0
for c in re.split(r"(?m)^@(?=[0-9a-f]{40})", t)[1:]:
    head, *files = c.split("\n")
    if re.match(r"fix\b", head[41:].strip(), re.I) and any(f.startswith("custom_components/") for f in files):
        hit = any(f.startswith("tests/") for f in files) and not a.perturb
        n += 1; k += hit
        if not hit: print("no test:", head[:100])
print(f"RESULT fix_merges={n} count\nRESULT fix_merges_with_tests={k} count")
