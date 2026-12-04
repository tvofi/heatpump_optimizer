Fix review: merge fb98d5ad1d808c306424399a9296a9a2ec639453

bus-nonce: 0cf2375c5c7a10355cecd5b264808b70

## Scope

Round: a delta review over the merge verdict at `df31c7d8e383fe53bca4a95fc0b758c65394b4ca` (fix-review.md step 12). `review_carry` answered FRESH-REVIEW because `74fdade036` is a hand-resolved merge of origin/main. The delta has four merge commits and no other commits: `74fdade036`, `55245e5815`, `0ba20e72e1` and `fb98d5ad1d`. The review was not widened. The production (`custom_components/`) delta in `df31c7d8e3..fb98d5ad1d` is main's own content, and the PR's own changed lines are identical across the range (see the interdiff below), so no reviewed code is at a non-obvious risk.

## Evidence

- RESULT 74fdade036 resolution: `git show --remerge-diff` shows one conflict, in `tests/guard_pins.py`. The PR side's `_act_actuation_pins` block (df31c7d8e3) and main's `R11-D3-PINS-inputs` section (9b6fd49b53) are both kept in full. The only hand edit removes the conflict markers and closes the actuation dict with `}` and two blank lines before main's section. No line from either side was dropped or altered. `tests/closures.json` was resolved by the ledger merge driver (`LEDGER-MERGE: resolved`). See `ev/merge_resolution.txt`.
- RESULT 55245e5815, 0ba20e72e1, fb98d5ad1d: `git show --remerge-diff` is empty for each. `git merge-tree --write-tree <p1> <p2>` gives exactly the committed tree for each: `5917c2b576`, `5917c2b576` and `52933ca3a6`. None of them carries a hand edit or new content.
- RESULT guard_pins.py defs: every top-level `def` in `df31c7d8e3`, `9b6fd49b53`, `180261f94a` and `e648b60aae` is present at the head, with no duplicate names. Both `_inp_pins()` and `_act_actuation_pins()` are called from the runner.
- RESULT PR-diff interdiff: two diffs were compared file by file, counting only `+`/`-` lines: the PR's diff against its merge base at the prior head (`69c36b4448..df31c7d8e3`) and its diff against its merge base at this head (`e648b60aae..fb98d5ad1d`). They are identical in every file, and the set of changed files is the same. Only context lines differ, where main's neighbouring content moved.
- RESULT pins: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at the head prints `ALL 444 GUARD PIN CHECKS PASSED` with rc=0 and 20 `R11-D3-PINS-actuation` lines (`ev/guard_pins_head.txt`). The prior head printed 416; the difference is main's pins.
- RESULT mutant: the ledger row GUARD_OFF `8817ad76` was applied by hand (coordinator.py:4506 `if params.two_zone_enabled:` changed to `if False:`). guard_pins fails `1 of 444` (`ad8a02e5 two-zone cold floor runs the space pump`), which matches the ledger's failed=1 (`ev/mutant_8817ad76.txt`).
- RESULT prior residual: the `+ 1` mutant at coordinator.py:4496 still survives (`ALL 444 GUARD PIN CHECKS PASSED`, `ev/plus_one_mutant.txt`). It is re-carried below, unchanged.
- RESULT merge with main: `git merge-tree --write-tree origin/main fb98d5ad1d` exits 0, with origin/main at `6c57eb2ee6`.
- CI: `merge_train.py classify fb98d5ad1d --pr 4041` printed `GREEN fb98d5ad1d808c306424399a9296a9a2ec639453 pending: none red: none` (`ev/classify.txt`).
  - `tests / nightly-status` is red in the check digest. It is not in the `merge_train.py owed-reds` set, so it is owed no answer and does not block.
- VERSION, the manifest version and the notes heading: the PR diff names none of them, and it is the same diff as before.

## Findings

- Residual: `idx = int(max(0.0, since0 / 3600.0 / dt_hours)) + 1` in `_async_drive_pumps` (coordinator.py:4496) still survives `tests/guard_pins.py` at this head. The finding is unchanged from the prior verdict. Carry: #3755
