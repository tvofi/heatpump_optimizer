Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-on-m2-final

Model: opus because two large changes meet in the same functions and a clean merge was wrong five times before.
Decision: the tree that is tested whole and merged as the second product merge.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). The head is 948da55b12ecec673ed78b4488912f4f82f06f70 on refs/heads/handoff-wip/r12-brc-freeze: the big batch (Batch R + Combi) with its PRODUCTION CODE FROZEN. Only files under tests/ still change (stand-ins, two pins, claims), on refs/heads/handoff-wip/r12-brc-tests-last. No pull request. v12.0.0 and the next round wait for this batch: work in parallel parts, push a checkpoint after each part.
Your result refs are exactly refs/heads/handoff-wip/r12-brc-on-m2-final (code) and refs/heads/probe/pre-t-brc-on-m2-final (RESULT.md, first line INCOMPLETE until done).
The method is proven: 20ef856525 on refs/heads/probe/pre-t-brc-on-m2-early, RESULT.md, "When a head has moved", way 2. The late repairs are now 334ce79f4bf806cb2a06706be468c03bba2ca99c on refs/heads/handoff-wip/r12-m2-final-alt (it may still get small test commits).
1. On 948da55b12ecec673ed78b4488912f4f82f06f70: git cherry-pick -m 1 8cf2c9488e. My trial gives one conflict, tank_memory.py: both sides made store_probes one owner; keep one, with the callers of both.
2. Then the late repairs' commits after 3321d46ddb. 277b32a5ae's pins call functions the batch deleted: per check decide whether it returns on the new engine; none may vanish without a named reason.
3. repro/audit.py, the search for removed names, claimed_drift.txt; the five clean merges that were wrong last time.
4. The real history: a commit with both heads as parents (git commit-tree), so that nothing is duplicated when the late repairs are on main.
5. The combi limit: refs/heads/probe/pre-t-combi-stop-rule decides it; if it is done, put its commit on; if not, name it as open.
6. The scripts of brc-on-m2-early's table plus features, features_plan, config_flow_steps, typing_ruler, in parallel. Red checks that are red on 948da55b12ecec673ed78b4488912f4f82f06f70 alone belong to the seat brc-tests-last: list them, repair none.
When refs/heads/handoff-wip/r12-brc-tests-last or r12-brc-claims-last lands while you work, merge them on top.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-on-m2-final`