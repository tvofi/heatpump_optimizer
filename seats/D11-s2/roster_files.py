#!/usr/bin/env python3
"""D11.M3: files a roster group declares that the tree does not hold, and what the linter says.

Metric: silent_dead_files = `files` entries of the live roster naming no tracked file or directory
  that brief_lint.mjs prints no line for; lost_overlaps = groups declaring strings.json with no
  after-edge either way to a group that declared it as the absent strings.js.
Run:  python3 dev/audit/rounds/round13/D11/s2/roster_files.py [--perturb]
Hooks: tools/policy/brief_lint.mjs (run on the roster), dev/programme/rosters/wave-r13-groups.json
Expected: silent_dead_files=3 lost_overlaps=see RESULT; --perturb (strings.js written as strings.json in a temp copy): 2 and 0
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux container; counts only.
"""
import json, subprocess, sys, tempfile, os
from pathlib import Path
P = "dev/programme/rosters/wave-r13-groups.json"
s = Path(P).read_text(); fix = "--perturb" in sys.argv
if fix: s = s.replace('strings.js"', 'strings.json"')
tmp = Path(tempfile.mkdtemp()) / "wave-r13-groups.json"; tmp.write_text(s)
lint = subprocess.run(["node", "tools/policy/brief_lint.mjs", str(tmp)], capture_output=True, text=True)
out = lint.stdout + lint.stderr
T = set(subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split("\n"))
dirs = {str(q) for t in T for q in Path(t).parents}
G = {g["group"]: g for g in json.loads(s)["groups"]}
silent = 0
for n, g in G.items():
    for f in g.get("files") or []:
        if f in T or f.rstrip("/") in dirs: continue
        said = any(f"[{n}]" in l and f in l for l in out.splitlines()); silent += not said
        print(n, f, "linter names it" if said else "SILENT")
def reach(a, b, seen=()):
    return any(x == b or (x in G and x not in seen and reach(x, b, (*seen, x))) for x in G.get(a, {}).get("after") or [])
SJ = "custom_components/heatpump_optimizer/strings.js"
bad = [n for n, g in G.items() if SJ in (g.get("files") or [])]
good = [n for n, g in G.items() if SJ + "on" in (g.get("files") or [])]
lost = [(b, o) for b in bad for o in good if not reach(b, o) and not reach(o, b)]
for l in lost: print("unordered on strings.json:", *l)
print("linter tail:", out.strip().splitlines()[-1], "rc", lint.returncode)
print(f"RESULT silent_dead_files={silent} count\nRESULT lost_overlaps={len(lost)} count\nRESULT load1={os.getloadavg()[0]:.2f} load")
