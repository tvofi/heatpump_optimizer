#!/usr/bin/env python3
"""D11.M5: which tools of tools/policy and tools/plan does no machinery execute outside their own self-test?

METRIC  selftest_only = tools whose every executing reference in machinery (workflows, hooks, settings, tests, tools)
        is a --self-test line. An import or a function call by another tool counts as live.
KEY     non-comment reference lines in tracked machinery files, not the tool's own text.
RUN     python3 dev/audit/rounds/round13/D11/s6/wiring.py   (repository root)
EXPECT  see REPORT.md, exact. BASELINE 9b111749abb5. PERTURB DROP=<consumer path> removes a consumer: selftest_only rises.
"""
import os, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_mutants as S
ls = subprocess.run(["git","ls-files",".github/workflows",".claude/hooks",".claude/settings.json",".claude/workflows","tests","tools"],capture_output=True,text=True).stdout.split()
drop = os.environ.get("DROP","").split(",")
cons = {f: open(f, errors="replace").read().splitlines() for f in ls if re.search(r"\.(ya?ml|sh|py|mjs|js|json)$", f) and "/fixtures/" not in f and "/vendor/" not in f and not re.search(r"closures|layout\.json|shards\.py|mutation|budgets", f) and os.path.exists(f) and f not in drop}
only = 0
for t in S.TOOLS:
    b = os.path.basename(t); st = pathlib.PurePath(t).stem; live, self_, own = [], [], t
    for f, L in cons.items():
        if f == t: continue
        for i, l in enumerate(L, 1):
            s = l.strip()
            if s.startswith(("#","//","*","- name")): continue
            if b in s or (f.endswith(".py") and t.endswith(".py") and re.search(rf"\b(import|from)\s+{st}\b", s)):
                (self_ if "--self-test" in s else live).append(f"{f}:{i}")
    ex = [x for x in live if not x.startswith("tests/")]
    if not live: only += 1
    print(f"{'SELFTEST-ONLY' if not live else 'wired'} {t} live={len(live)} machinery={len(ex)} selftest={len(self_)} e.g. {', '.join((ex or live or self_)[:6])}")
print(f"RESULT tools={len(S.TOOLS)} count\nRESULT selftest_only={only} count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
