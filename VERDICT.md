Fix review: blocked cf9009f24751b651cca9507dd07b76c46111c8b6 ci-red: gate red at this head on tests / mutation, MUTATION TABLE REFUSED with 5 mutants not started for --budget-minutes

bus-nonce: f5f4b03b11ef7ec0634f04fb104aabcf

## Block

The required check `tests / mutation` (job 144724634305) has completed as failure at this head (`ev/check_runs.txt`), with the same refusal that blocked 27569ddf53 and 887e574133. Its log (`ev/ci_mutation_tail.txt`) prints the baseline `tests/env_drift.py: rc=0 failed=0 439s` and the null control `heat_energy.py:48 NULL_COMMENT` surviving every driver. Then it prints `NOT RUN ... not started: it would have overrun --budget-minutes` for heat_energy.py:306 CMP_BOUND, heat_energy.py:302 GUARD_OFF, optimizer.py:6771 GUARD_OFF, optimizer.py:6776 GUARD_OFF and heat_energy.py:306 RETURN_DEL. C8 refuses `merge` while a required check is red.

`merge_train.py classify cf9009f247 --pr 4014` printed `WAIT cf9009f24751b651cca9507dd07b76c46111c8b6 pending: gate red: none` on every poll from 01:12 to 01:42 UTC (`ev/classify_poll.txt`). Every other required check has concluded green, so the gate cannot go green on this run.

The PR's code is not the cause. The body's `## Red checks` names the lane's admission limit: `drive_pool` charges 11087 s per site against 7200 s, instrument owner R11-INSTR-mutation-proof. This round's delta does not touch that limit. The block clears when the lane goes green at a head carrying this PR's diff. That happens after the instrument's admission fix lands on main and main is merged in, or after a re-run that the train or orchestrator decides.

## Evidence

Round: third review of #4014 (the delta round over the reviewed head 27569ddf537a3a505e0ae95715ba1424b7803d94). Scope: delta.

- RESULT head: cf9009f24751b651cca9507dd07b76c46111c8b6 is the PR's live head, re-read before this verdict (`ev/HEAD.txt`).
- RESULT delta: `git diff 27569ddf53 cf9009f247` comes from two commits. The first is closures-autofix's `ci: re-record closures` (468ede336d, tests/closures.json only). The second is `ci: merge main` (cf9009f247, parents 468ede336d and e648b60aae). The head's tree equals the mechanical `git merge-tree --write-tree e648b60aae 468ede336d` (= 9726067be1). The diff between them is empty, with `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt` and `LEDGER-MERGE: resolved tests/closures.json` (`ev/mergetree_stderr.txt`).
- RESULT own diff: comparing the PR's three-dot diff at 27569ddf53 with the one at cf9009f247 shows a change only in tests/closures.json (`ev/own_diff_delta.txt`). The changes are `tests/golden.py` added to three closures, among them tests/features_inputs.py, and a `tests/features_inputs.py` timing row plus re-timed seconds. This is the repair of the previous round's `UNDER-SCOPED` red, and `tests / closures` is now green. No custom_components/ change of the branch's own, so the scope is not widened.
- RESULT merge: `git merge-tree --write-tree origin/main cf9009f247` (origin/main 2747609a02) exits 0 (`ev/merge_main.txt`).
- RESULT role contract: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty (`ev/roles_diff.txt`).
- RESULT version: VERSION, the manifest and RELEASE_NOTES.md are untouched in the PR's three-dot diff.
- RESULT previous finding (mutation red): unresolved, still the same refusal. The previous round hand-killed all five sites at 27569ddf53. This head's production code is byte-identical to that one in the PR's own diff, so those kills stand. I did not re-run them.
- RESULT figures: I did not re-take the body's manual `--budget-minutes 900` lane run (heavy; cited, step 11).
- RESULT carry_audit at the head (packet): `CARRY-AUDIT: 0 finding item(s)`.
- Note: stale-body: the body's `## Head` names 36ee0cea99 rather than this head cf9009f247; the delta since is a bot closure re-record and a clean main merge. Carry: dismissed: paperwork, refreshed by the orchestrator's body script at the next handoff

## Red checks

Owed set: `merge_train.py owed-reds` (`ev/owed_reds.txt`). Live check-runs at this head: `ev/check_runs.txt`.

- `tests / mutation` (owed): red, and the block above. The body answers it in its `## Red checks` (instrument admission limit), describing earlier jobs. This head's job 144724634305 is the same refusal for the same cause.
- `budget-raise-gate / budget-raise-gate` and `gate` (owed): the body answers the raise as the approval step itself.
- `tests / nightly-status` (not owed): cancelled; blocks nothing.

## Friction

- The session's stop hook repeatedly asked me to commit and push an untracked path named `.git\n/` in the checkout. I did not create it, and the brief allows a push only to the probe ref, so I left it alone. Carry: dismissed: environment artefact, not a finding about this PR
