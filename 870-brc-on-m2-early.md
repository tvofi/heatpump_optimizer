Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-on-m2-early

Model: opus because it resolves conflicts in solver and control code where both sides carry repairs.
Decision: how the big batch is joined with the late repairs, so that this step does not wait for the frozen heads.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Fetch the refs named below. No pull request, no push to any branch but your own result ref. Publish a checkpoint after each part; the first line of RESULT.md is INCOMPLETE until you are done. The tree is a PREVIEW of the big batch (Batch R + Combi): d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc on refs/heads/probe/pre-t-brc-preview-1925, the four finished parts d49e6ad3a5, 42fc1106bf, ba0c4087f6 and 2508095016 joined on f24cf262ab. The frozen head comes later tonight and adds repairs of tests that stop part-way and the hot-water patch 905afe72cb; your result carries to it wherever the code is the same, so give file, function and commit with everything you state.

The late repairs are 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d; small repairs of the same files are coming on top. Merge them with the preview. `git merge-tree` names conflicts in emitter_learning.py, pump_arbiter.py, valve_store.py, tests/features_model.py, tests/features_surface.py, tests/guard_pins.py, tests/optimality.py, tests/golden/claimed_drift.txt and the mutation ledger.

1. Install the claims merge driver (`python3 tests/env_drift.py --install-merge-driver`), merge, resolve. Neither side's repair may be lost: list for every conflict what each side wanted and what you kept. Read the merged file, not the diff; look also for clean merges that are wrong (a helper one side removed and the other calls, a rule kept twice).
2. The combi stop: the reviewer of the late repairs warns that combi_store_limited and pump_heat_stop_c, which carry it there, are gone in the big batch. Show with repro/r33.py (on probe/pre-t-review-m2-safety-f7d6eeec) that a combi store limited to 45 C is written 45 five times in the merged tree, and that the older tree without the rule fails it.
3. Run whole: features_model, features_dhw, features_inputs, features_actuation, features_surface, guard_pins, physics_metamorphic, entities, structure. For each red: from one side, or from the join.
4. Publish the merge commit itself on refs/heads/probe/pre-t-brc-on-m2-early, RESULT.md on top of it, and say how to replay the resolution when either head has moved (rerere cache or a patch per file).


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-on-m2-early`