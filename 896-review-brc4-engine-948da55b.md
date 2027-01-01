Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-brc4-engine-948da55b

Model: opus because it is the last adversarial physics and control review of the engine that ships in v12.0.0.
Decision: whether the engine of the big batch may merge.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). The head is 948da55b12ecec673ed78b4488912f4f82f06f70 on refs/heads/handoff-wip/r12-brc-freeze: the big batch (Batch R + Combi) with its PRODUCTION CODE FROZEN. Only files under tests/ still change (stand-ins, two pins, claims), on refs/heads/handoff-wip/r12-brc-tests-last. No pull request. v12.0.0 and the next round wait for this batch: work in parallel parts, push a checkpoint after each part.
Contract: dev/governance/roles/fix-review.md at main; its verdict form binds. You wrote none of it. Your result ref is exactly refs/heads/probe/pre-t-review-brc4-engine-948da55b; RESULT.md first line INCOMPLETE, at the end `Fix review: approve 948da55b12ecec673ed78b4488912f4f82f06f70` or `Fix review: changes needed 948da55b12ecec673ed78b4488912f4f82f06f70`.
Read first: the early reading ec9226ade3 on refs/heads/probe/pre-t-review-brc4-engine-early (d3371c25c8 and 67048316de) and 112289907c on refs/heads/probe/pre-t-review-brc4-speed-early if it is there. What they settled carries where the code is the same: do not repeat it. Your range is what is new since: `git diff d3371c25c8 948da55b12ecec673ed78b4488912f4f82f06f70 -- custom_components`, above all
1. a5c8231e20 (hot water to the hour, the step that takes back a charge which did not help): the six cells and the two at the 55 C limit; is any need missed that the store could serve? The red checks "that house's hot water stays served" (2653 before) and "a day whose every price is 0" (1236, 1607, 1866 before): green now by the code or by the check?
2. The sub-step rate at 948da55b12ecec673ed78b4488912f4f82f06f70 is d6f76350ab's again (finding A). Say what 3877 sub-steps in the stiff room cost in time in real houses: any of the 240 random houses slower by more than a tenth?
3. The deep copies and keys of 7d848033a9: can any memory still answer with old values?
4. 2021c46d9f: the same plan everywhere?
5. Lives of 4 days against v11.3.5 (a5b4956115) and main dfbf802919: the known combi installation, uniform, tank in tank, separate tank, no tank; -10, 2, 7 C; money, degree hours of cold tap and cold rooms, end heat counted. No house worse than v11.3.5 beyond the solver's own spread; name each that is (two were 2 to 5 % worse in hot water; house 40 went from 5.66 to 6.05 K, rows 114 and 120 from 204.16 to 208.37 and 227.38 to 237.89 K h, harness 8733f482).
6. Worse objectives than main: winter/cycle and winter/pv+cycle +0.66 %, winter_extreme/2z/dhw +0.41 %, winter/tariff and +pv +0.56 %; evaluations shoulder/1z/space 910 against 536. Real loss or the old engine's error?
A finding blocks only if a real house loses heat, hot water or money, or if the program can fail; everything else is a note with a carry. Findings worst first, each with the smallest repair.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-brc4-engine-948da55b`