Fix review: merge 9ef50ff9e7e36206d02df7e21ecf256c8b716e8f

bus-nonce: 73a124261282faf7eab41ea27c934786

Round 2: delta review over the reviewed head c64b5535e4a861718c728cb8a3037eb36026848f (previous verdict: merge, pending-ci: gate).

## Scope

The delta `git diff c64b5535e4 9ef50ff9e7` is two files: `duty_legs.py`'s R1 docstring reworded into two sentences (b555581978, the fix for the 40-word comment ratchet that turned `tests / fast (3.14, 2/4)` red at c64b5535), and one mutation-ledger pin (542b28cf67, merged in 9ef50ff9e7). The new docstring says what the old one said: R1 lengthens a short hot-water run, the run is cut at its entry from a stop and its exit into one, and a heating leg left under `SPLIT_MIN_MINUTES` serves the step whole hot water. No code line changes, so the production delta puts no reviewed behaviour at risk and the review does not widen. The previous verdict raised no findings and its design-departure ruling stands, since no code moved.

## Evidence

- RESULT: delta is 2 files, 9+/3-, three commits, no main merge (ev/delta-stat.txt, ev/delta-log.txt). Live PR head is 9ef50ff9e7e36206d02df7e21ecf256c8b716e8f (ev/live-head.txt).
- RESULT: merges cleanly with origin/main 3f2f299232 (`git merge-tree --write-tree`, exit 0) (ev/merge-tree.txt). The roles directory has no changes between the merge base and main.
- RESULT: the pin `_mode_runs.CLAMP_DROP.7b1c7c69` is real. With `duty_legs.py:188` mutated to `cut_end = (e_idx)` in a worktree at the head, `tests/features_plan.py` goes from rc=0 (ALL 165 PASSED) to rc=1, `1 of 165 FEATURE CHECKS (PLAN SEAM) FAILED`. The failing check is `carry 0af54cf3`, the fix's own check, and it fails for the reason the fix states: the idle-after arms keep `dhw:5` instead of `dhw:10` (ev/clamp_drop.diff, ev/clamp_drop.result.txt, ev/features_plan-clamp_drop.log, ev/features_plan-head.log). This matches the ledger's `rc=0 failed=0 to rc=1 failed=1`.
- RESULT: round-note vacuous probe at the head: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT: claim files, VERSION, the manifest version, the notes heading, budgets and goldens are untouched by the delta. A docstring-only production change cannot move a golden, and no actuator refusal was added (step 16 n/a).
- RESULT: D12: the delta changes no code, so no new D12 axis is reached. The matrix judged in round 1 still holds.
- RESULT: the previous round's reds are repaired at this head: `tests / mutation` success, `tests / fast (3.14, 2/4)` success (ev/checks.txt). The body's `## Red checks` answers `tests / mutation`, `tests / mutation-autofix` and `tests / fast (3.14, 2/4)`, each naming its repair commit and its cheaper detector or why none is owed.
- RESULT: at render, the only concluded reds were `tests / nightly-status`, which is outside the owed set (ev/owed-reds.txt) and is main's known red (#4183), and `gate`, which aggregates it. The packet's `red-unanswered: gate` comes from that aggregate.
- RESULT: CI at the head. `merge_train.py classify 9ef50ff9e7 --pr 4205` read WAIT (`pending: gate`) from 21:17 to 21:45 UTC, then `GREEN 9ef50ff9e7e36206d02df7e21ecf256c8b716e8f pending: none red: none` at 21:46 UTC. `gate` re-ran green after closures and coverage finished. The only remaining red is `tests / nightly-status`, which is not an owed red (ev/classify.txt, ev/checks.txt).
- RESULT: the head was re-read before return: the PR head is still 9ef50ff9e7e36206d02df7e21ecf256c8b716e8f. The verdict passes `carry_audit.py check` against the body (rc 0, 4 routed, 0 unrouted).
- RESULT: harness: no finder's harness exists for this PR (see round 1). The delta moves no figure the body quotes from `dhw_short_charge.py`, so it was not re-run.
