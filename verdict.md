Fix review: merge 6015337d7d9317589bf0663adea2ddaff277f531

bus-nonce: e77c7a9d470fdf667d8d1c813fc377bc
pending-ci: gate

## Evidence

Round: fourth review of #4014, the delta round over the reviewed head cf9009f24751b651cca9507dd07b76c46111c8b6. Scope: delta.

- RESULT head: 6015337d7d9317589bf0663adea2ddaff277f531 is the PR's live head, re-read before this verdict (`ev/HEAD.txt`).
- RESULT delta: the delta is one commit, 6015337d7d (`Merge remote-tracking branch 'origin/main'`), with parents cf9009f247 and main 4fc133a3e5. The head's tree 83ffb62971 equals the mechanical `git merge-tree --write-tree 4fc133a3e5 cf9009f247`, with only `LEDGER-MERGE: resolved tests/closures.json` on stderr (`ev/mergetree_remerge.txt`). So the merge has no hand resolution.
- RESULT own diff: the PR's three-dot diff at cf9009f247 and at 6015337d7d differ only in the base blob index of tests/entities.py (`ev/own_diff_delta.txt`, 4 lines). main changed that file; the PR's hunk is byte-identical. The delta carries no custom_components/ change (its 32 paths are instruments, tests/entities.py, tests/mutation_table.py, governance.yml and delivery rows), so the scope is not widened.
- RESULT previous finding (mutation red): resolved. At this head `tests / mutation` (job 144815154880) reads `MUTATION TABLE PASSED`, `0 survivor(s) of 5 evaluated = 0.0%, cap 20.0%`, and `PIN RE-VERIFICATION: 5 reproduced, 0 not reproduced, 0 not re-verified`, with no site NOT RUN. heat_energy.py:302 GUARD_OFF, :306 CMP_BOUND, :306 RETURN_DEL and optimizer.py:6771 GUARD_OFF are killed by tests/features_inputs.py, and optimizer.py:6776 GUARD_OFF by tests/guard_pins.py. The null control heat_energy.py:48 NULL_COMMENT survived every driver (`ev/ci_mutation_summary.txt`). That matches the earlier hand kills and the body's manual 900-minute lane run. The fix came from main's mutation-budget change (#4069), merged in here.
- RESULT merge: `git merge-tree --write-tree origin/main 6015337d7d` exits 0 (`ev/merge_main.txt`).
- RESULT role contract and version: `dev/governance/roles/`, VERSION, the manifest and RELEASE_NOTES.md are untouched in the PR's three-dot diff.
- RESULT CI: `merge_train.py classify 6015337d7d --pr 4014` printed `WAIT 6015337d7d9317589bf0663adea2ddaff277f531 pending: gate red: none` on all 30 polls, 05:04 to 05:34 UTC (`ev/classify_poll.txt`). The review was complete before CI was, so this verdict carries `pending-ci: gate`. Live check-runs at 05:34 UTC are in `ev/check_runs.txt`. `tests / closures` was in progress, and `tests / coverage-ratchet`, `tests / graders-head-copy` and `tests / lane-proofs` were queued.
- RESULT carry_audit at the head (packet): `CARRY-AUDIT: 0 finding item(s)`.
- Note: stale-body: the body's `## Red checks` still describes `tests / mutation` as refused (jobs 144322181839 and 144188252003). At this head it is green. Carry: dismissed: paperwork, refreshed by the orchestrator's body script at the next handoff

## Red checks

Owed set: `merge_train.py owed-reds` (`ev/owed_reds.txt`).

- `budget-raise-gate / budget-raise-gate` and `gate` (owed): the body's `## Raise justification` answers the raise. Its approval is the step this gate holds.
- `tests / replay` and `tests / nightly-status`: red at 05:34 UTC. Neither is in the owed set, so neither is answered or a block here; classify still reads `red: none`.

## Friction

- The session's stop hook asked me to commit and push an untracked path named `.git\n/` in the checkout. I did not create it, and the brief allows a push only to the probe ref, so I left it alone. The previous round reported the same path. Carry: dismissed: environment artefact, not a finding about this PR
