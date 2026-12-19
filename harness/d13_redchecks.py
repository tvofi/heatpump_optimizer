#!/usr/bin/env python3
"""D13 r12pre slice 3 -- cost side of D13-k3-5: of the window's 116 merged PRs, how many
bodies answer `nightly-status` under `## Red checks` (the section pr-contract requires
for every red check run). Bodies from REST pulls/<n>, cached by this script.
COMMAND: D13_CACHE=<cache> python3 d13_redchecks.py [--perturb=respell]
(respell: the first matching body's `nightly-status` re-spelled `nightly status` ->
count falls by exactly 1)."""
import json, os, re, subprocess, sys, pathlib
C = pathlib.Path(os.environ.get("D13_CACHE", "cache"))
rows = json.load(open(C / "window.json")); (C / "pulls").mkdir(exist_ok=True)
hit, done, fails = 0, False, 0
for r in rows:
    f = C / "pulls" / f"{r['pr']}.json"
    if not f.exists():
        p = subprocess.run(["gh", "api", f"repos/tvofi/heatpump_optimizer/pulls/{r['pr']}"], capture_output=True, text=True)
        if p.returncode: fails += 1; continue
        f.write_text(p.stdout)
    b = json.loads(f.read_text()).get("body") or ""
    m = re.search(r"^## Red checks\s*\n(.*?)(?=^## |\Z)", b, re.M | re.S)
    sec = m.group(1) if m else ""
    if "--perturb=respell" in sys.argv and not done and "nightly-status" in sec:
        sec = sec.replace("nightly-status", "nightly status"); done = True
    hit += "nightly-status" in sec
print(f"RESULT merged_prs={len(rows)} bodies_answering_nightly_status={hit} api_failures={fails}")
