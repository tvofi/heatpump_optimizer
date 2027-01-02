Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-tests-last

Model: opus because a check that is repaired wrongly hides a fault; the cases are named, the judgement is what each must still prove.
Decision: whether every test script of the big batch runs to its last line and is green.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). The head is 948da55b12ecec673ed78b4488912f4f82f06f70 on refs/heads/handoff-wip/r12-brc-freeze: the big batch (Batch R + Combi) with its PRODUCTION CODE FROZEN. Only files under tests/ still change (stand-ins, two pins, claims), on refs/heads/handoff-wip/r12-brc-tests-last. No pull request. v12.0.0 and the next round wait for this batch: work in parallel parts, push a checkpoint after each part.
Your result refs are exactly refs/heads/handoff-wip/r12-brc-tests-last (your commits on 948da55b12ecec673ed78b4488912f4f82f06f70, files under tests/ only) and refs/heads/probe/pre-t-brc-tests-last (RESULT.md, first line INCOMPLETE until done). Push the code after every script that is done: others start from it.
From the early review ec9226ade3 (refs/heads/probe/pre-t-review-brc4-engine-early, findings B, D, E, F; its two *_step_over4.diff):
1. Scripts that stop part-way: features_plan.py (stand-in without one_store, _DsArb near line 422), features.py (near line 65771 and whatever comes after), features_inputs.py (_ep_row without combi_heat_stop_c), guard_pins.py if it still does. Give the stand-ins the real object's fields from one source, not three patches. Then every later check for the first time: name each red.
2. guard_pins "R12-BATCH-E-D el core": cause; then the pin or, if the program is wrong, only a report, no production change.
3. Finding F: a check of the VALUE of the published hot-water target on a combi store, dead mutant included.
4. Finding D: "no hot water missed" strict again in the cells where a plan without a miss exists.
5. guard_pins.py near 16845: anc_ok is worked out and never returned: check it or drop it with the reason.
6. The mutation ledger: no stale row, no unpinned site you can pin in a minute; list the rest.
7. At the very end tests/structure.py --record once, only downward, moved rows named in the commit.
Antigravity's job r12-cloud-brc-ckpt2-topup works on some of 1 and 2; if refs/heads/handoff-wip/r12-cloud-brc-ckpt2-freeze-cand appears, take from it what is right, and do not wait for it.
Then run in parallel, whole, exact rc, last line and the number of checks: features, features_plan, features_dhw, features_model, features_inputs, features_actuation, features_surface, guard_pins, config_flow_steps, optimality, physics_metamorphic, typing_ruler, structure, entities, generality_matrix.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-tests-last`