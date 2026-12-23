#!/usr/bin/env python3
"""The universe of D11.M4 and D11.M5: every mechanism that can refuse a seat, one per line as `<kind> <name>`.

metric: mechanisms at the baseline, by kind
run:    python3 dev/audit/rounds/round12/D11/s3/mechanisms.py [root]
expect: exact at the baseline   baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce   machine: linux x86_64
"""
import json, re, subprocess, sys
from pathlib import Path
R = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
out = []
def files(kind, d, skip=()):
    for p in sorted((R / d).glob("*")):
        if p.suffix in (".py", ".mjs", ".sh") and p.name not in skip: out.append(f"{kind} {d}/{p.name}")
files("policy-tool", "tools/policy"); files("pr-tool", "tools/pr"); files("plan-tool", "tools/plan"); files("ci-tool", "tools/ci")
files("seat-instrument", "tools/audit/seat"); files("hook", ".claude/hooks")
for k in sorted(json.loads((R / "tests/closures.json").read_text())["closures"]): out.append(f"gate-script {k}")
src = (R / "tools/policy/policy_lint.mjs").read_text()
names = subprocess.run(["node", "tools/policy/policy_lint.mjs", "--list"], cwd=R, capture_output=True, text=True, check=True).stdout
for n in re.findall(r"^  ([a-z][\w-]+)\b", names, re.M): out.append(f"lint-class {n}")
for w in sorted((R / ".github/workflows").glob("*.yml")):
    t = w.read_text(); j = t[t.index("\njobs:"):]
    for n in re.findall(r"^  ([\w-]+):\s*(?:#.*)?$", j, re.M): out.append(f"workflow-job {w.name}:{n}")
print("\n".join(out))
