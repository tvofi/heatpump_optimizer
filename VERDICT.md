Fix review: merge df31c7d8e383fe53bca4a95fc0b758c65394b4ca

bus-nonce: 6e8d8c84fa060775946faa68f40a59e3
pending-ci: gate

## Scope

Delta review (owner ruling 11-09) against the merge verdict at `a7cab08725760747916a61aaefcc4506c9d02097`. The delta is two merges of origin/main: `19a51a7e92` (main `642f237f0e`) and `df31c7d8e3` (main `69c36b4448`). The review also covers the prior findings' resolution and the body's new Red checks bullet for alert 70. No full re-review: no named reason arose.

## Evidence

- RESULT resolution: `git show --remerge-diff` is empty for both merges. Re-merging each merge's parents with `git merge-tree --write-tree` gives exactly the committed tree. Neither merge carries a hand edit, and the `closures.json` resolution came from the ledger merge driver (`ev/merge_resolution.txt`).
- RESULT guard_pins.py against both parents: every `def` in `a7cab08725`, `642f237f0e` and `69c36b4448` is present at the head, with no duplicates. `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 416 GUARD PIN CHECKS PASSED` (407 at the prior head, plus main's pins).
- RESULT PR-diff interdiff: the PR's diff against merge base `7c9ffb609d` at the prior head was compared with its diff against base `69c36b4448` at this head. Only the two `_external_heat_override` ledger rows differ.
  - `CMP_BOUND 03186ecd`: main landed a byte-identical row in `6233e14da5`, so the PR no longer adds it.
  - `RETURN_DEL 440ee7e3`: main's row (failed=1) is kept, and the reason is updated to failed=3.
- RESULT ledger re-drive: `mutation_table.py --anchor ... --scripts tests/guard_pins.py` at the head gives `PIN RE-VERIFICATION: 1 reproduced` and `killed by tests/guard_pins.py` for both anchors. The `NULL_COMMENT` null survived in each run (`ev/anchor_rerun.txt`).
- RESULT failed=3: the RETURN_DEL mutant was applied by hand (coordinator.py:5116 `return None` changed to `pass`). guard_pins fails 3 of 416: `bcf29016`, `375376c4` (this PR) and `440ee7e3` (main). This matches the updated reason (`ev/return_del_manual.txt`).
- RESULT merge: `git merge-tree --write-tree origin/main df31c7d8e3` is clean, with origin/main at `69c36b4448`, the head's own second parent.
- RESULT alert 70 bullet: `tests/case_select.py:1368` at `69c36b4448` reads `os.chmod(q, 0o755)`. The three-dot diff names no `case_select` path, so the bullet's facts hold.
  - The code-scanning API returned 403 to this seat, so the alert's state and creation date were not re-read.
  - A code-scanning alert is not in the `merge_train.py owed-reds` set. It owes no answer and cannot block.
- RESULT prior findings: the plan-step `+ 1` survivor in `_async_drive_pumps` (coordinator.py:4496) still survives at this head (`ALL 416 GUARD PIN CHECKS PASSED`, `ev/plus_one_mutant.txt`). It is still carried to #3755, as before. The docstring note on `_act_pin_375376c4` stays dismissed: the delta does not touch it.
- CI: `merge_train.py classify df31c7d8e3 --pr 4041` was polled every ~62 s from 14:47 to 15:17 UTC and printed `WAIT df31c7d8e383fe53bca4a95fc0b758c65394b4ca pending: gate red: none` on every run (`ev/classify.log`). No owed red at this head. The verdict returns with `pending-ci: gate`.

## Findings

- Residual: `idx = int(max(0.0, since0 / 3600.0 / dt_hours)) + 1` in `_async_drive_pumps` still survives `tests/guard_pins.py` at this head. The finding is unchanged from the prior verdict, and a probe at 1.9 h separates it. Carry: #3755
