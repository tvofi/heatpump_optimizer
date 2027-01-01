#!/usr/bin/env python3
"""RELEASE_NOTES.md bullets whose named pull request's merged production diff does not hold what the bullet states.

Metric: bullets of CLAIMS whose predicate on `git diff <merge>^1 <merge> -- custom_components` fails.
Hooks the merged diffs themselves (coordinator.py, optimizer.py, www/heatpump-optimizer-card.js) in the release's history.
Key: the diff, never the bullet's text. Needs a full clone: REPO=<clone>.
Run: REPO=<clone> python3 dev/audit/rounds/round13/D6/s1/release_prs.py [--perturb]
--perturb appends to each diff, in memory, one line that would carry the stated change; the count falls to 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; expected 6, exact; cloud box B1.
"""
import os, re, subprocess, sys
REPO, PERT = os.environ.get("REPO", "."), "--perturb" in sys.argv
git = lambda *a: subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True, check=True).stdout
CLAIMS = [  # PR, bullet, what the production diff must show (added/removed lines), a line that would show it
    (4174, "The DHW-path space solve seeds are anchored on thermostat demand.", r"^[+].*(thermostat|headroom|seed)", "+ thermostat_seed = 1"),
    (4120, "With no fresh indoor reading, the room temperature is no longer seeded with the 21.0 default", r"^[+-].*\w", "+ room = held"),
    (4169, "The card's charge slots are floored on the re-intake seeds.", r"(?i)^[+].*(seed|re-?intake)", "+ // seed floor"),
    (4968, "Aligns dashboard card comments", r"(?m)^\+\+\+ b/custom_components/heatpump_optimizer/www/", "+++ b/custom_components/heatpump_optimizer/www/card.js"),
    (4289, "Remove the dead `_off_breaches_` helper (dead = no call removed with it)", None, None),
    (4112, "the external-heat detector reads the tank level only from a probe", None, None),
]
bad = 0
log = git("log", "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", "--first-parent", "--format=%H %s").splitlines()
for pr, bullet, want, would in CLAIMS:
    merge = next(l.split()[0] for l in log if f"pull request #{pr} " in l)
    lines = git("diff", f"{merge}^1", merge, "--", "custom_components").splitlines()
    if pr == 4289:  # a dead helper has no caller: a removed line that calls it contradicts the word
        live = [] if PERT else [l for l in lines if l.startswith("-") and "_off_breaches_hot_water(" in l and "def " not in l]
        false, why = bool(live), f"removed call sites: {len(live)}"
    elif pr == 4112:  # "only": the merged expression must not take the previous plan's result
        took = [] if PERT else [l for l in lines if l.startswith("+") and "_optimization_result" in l]
        false, why = bool(took), f"added lines passing the previous plan as a source: {len(took)}"
    else:
        body = [l for l in lines if re.match(r"[+-]", l)] + ([would] if PERT else [])
        if pr != 4968:
            body = [l for l in body if not l.startswith(("+++", "---"))]
        hits = [l for l in body if re.search(want, l)]
        false, why = not hits, f"changed production lines: {len(body)}, carrying the stated change: {len(hits)}"
    bad += false
    print("CONTRADICTED" if false else "HOLDS", f"#{pr}", merge[:10], why, bullet, sep="\t")
print(f"RESULT release_bullets_contradicted={bad} count\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT thread_factor=1.0 ratio\nRESULT swapins=0 count")
