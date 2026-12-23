#!/usr/bin/env python3
"""Verifier D11-late, s2-02: pulls with no non-author merge verdict of any kind, and no verdict at the head, by class of diff (own files list
from git, not titles). record = every path under dev/programme/ or RELEASE_NOTES; absorb = only selftest_closures.json; dependabot by author;
production = any custom_components/ path; other. Offline. Run: python3 verdict_classes.py --repo R --rows rows.json"""
import argparse, collections, json, subprocess
p = argparse.ArgumentParser(); p.add_argument("--repo", required=True); p.add_argument("--rows", required=True); a = p.parse_args()
R = json.load(open(a.rows)); T = collections.defaultdict(lambda: [0, 0, 0, 0, []])
for q in R:
    f = subprocess.run(["git", "-C", a.repo, "diff", "--name-only", q["m"] + "^1", q["m"]], capture_output=True, text=True).stdout.split()
    k = "dependabot" if "dependabot" in q["au"] else "production" if any(x.startswith("custom_components/") for x in f) else "absorb" if f and all(x.endswith("selftest_closures.json") for x in f) else "record" if f and all(x.startswith(("dev/programme/", "RELEASE_NOTES")) for x in f) else "other"
    t = T[k]; t[0] += 1; t[1] += not q["v_head"]; t[2] += not q["v_head"] and not (q["v_any"] and q["ap_head"]); t[3] += not q["v_any"]
    if k in ("production", "other") and not q["v_any"]: t[4].append((q["n"], q["ap"]))
print("class total no_verdict_at_head neither(+earlier verdict&head approval) no_verdict_ever")
for k, t in T.items(): print("RESULT", k, *t[:4], "never:", t[4])
print("RESULT excluding record/absorb/dependabot: no_verdict_at_head", sum(T[k][1] for k in ("production", "other")), "neither", sum(T[k][2] for k in ("production", "other")), "never", sum(T[k][3] for k in ("production", "other")))
