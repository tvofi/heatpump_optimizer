Fix review: blocked c101e2d4d4b564a2e4f3a6e4df0ebeb7fee2e562 red-check: tests / mutation is red at the head because three of this PR's own survivor_triage gap rows have no owner and no due date

bus-nonce: 19be3ca1a8c709a91145ef8f05f59a1d

## Block

`tests / mutation`, which is in the set `merge_train.py owed-reds` prints, concluded failure at this head (check run 149474145114). The lane refused before drawing any mutant:

`MUTATION TABLE REFUSED -- survivor_triage or tests/mutation_survivors.json is malformed or unrouted`

The three rows it names are this PR's own files. Each is absent from origin/main and present in the three-dot diff:

- `tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge._joins.CMP_BOUND.98274c5c.json`
- `tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.69f247d5.json`
- `tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.79f82f21.json`

Each is a `gap` verdict carrying only `anchor`, `old`, `reason` and `verdict`. Since #4130 (survivor routing) merged into main, and this head merges it through a5dbe3d3a0, an accepted gap must name an `owner` and a `due` date in YYYY-MM-DD form. The red came from the main merge meeting the branch's rows, and no file conflicted. I reproduced it locally in seconds at the head: `python3 tests/mutation_table.py --routing` exits 1 with `69 gap, 3 gap unowned` and the same six refusal lines (ev/mutation_routing.head.log).

The live head abebc0dd5c (one `ci: merge main`) carries these three files byte-for-byte, so the red is still there. `review_carry.py c101e2d4d4 abebc0dd5` prints CARRY (ev/review_carry.head-move.log), so this verdict applies to that head too.

Repair: add an `owner` (the D3 seat `mutation_table.py --routing` routes `dhw_learning.py` to) and a `due` to each of the three rows. Then answer the red under `## Red checks`. The cheaper detector is `mutation_table.py --routing`, which takes seconds and runs before the handoff.

## Review

This is round 4: the PR has been reviewed at 22cf2576f5 and 78ad8f4d40, and this is the second later round. From the fourth round a re-cut is owed (fix-review.md), so the orchestrator should weigh a re-cut against a fifth round.

The scope is `delta` over 78ad8f4d40. The previous verdict was `merge` with no findings, so no earlier finding is left to resolve. `review_carry.py 78ad8f4d40 c101e2d4d4` prints FRESH-REVIEW, because of the claim file and two authored commits (ev/review_carry.prev.log):

- c306a4f16b moves the COP-sample choice from `coordinator._fold_cop_evidence` to the new `flow_meter.cop_sample_for`. It is production code.
- 3b4adefa17 re-pins the moved sites in the mutation ledger.

The rest is main merges. The production delta is a behaviour-preserving refactor. The one effect it drops is that `probe_install` no longer runs before the blended/modelled early returns, and that function's only use there was its return value. I mutated four sites in it, and each was killed by tests/features_model.py, so the delta puts no reviewed code at a non-obvious risk and the scope is not widened. Apart from the red above, the delta would pass.

## Findings

(none beyond the block)

## Evidence

- RESULT head: the dispatched head is c101e2d4d4b564a2e4f3a6e4df0ebeb7fee2e562 (ev/HEAD.txt). REST `pulls/4206 .head.sha` now reads abebc0dd5c180059bc2c8400feec026e7e49e9e1, which is a main merge only, and review_carry says CARRY.
- RESULT test: `PYTHONPATH=tests/hastub python3 tests/features_model.py` at the head printed `ALL 182 FEATURE CHECKS (MODEL SEAM) PASSED`, and the new `cop_sample_for judges ...` check is ok (ev/features_model.head.log).
- RESULT mutants: I made each change by hand in a worktree at the head and ran tests/features_model.py, then restored the tree:
  - M1: `cop_sample_for`'s precedence swapped (heat for a sensor, COP otherwise). 9 checks fail.
  - M2: `CopSample.sensor` forced False. 8 checks fail, including the new check.
  - M3: the coordinator's NO_COP/NO_HEAT refusal codes swapped. 5 checks fail.
  - M4: the health watch's sensor flag forced False. 2 checks fail.
  - 4 of 4 killed (ev/mutant_M1..M4.log).
- RESULT probe: `vacuous_probe.py --head c101e2d4d4 --base a5dbe3d3a0` against the live body prints `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (37 line revert(s), 0 hand-owed)` (ev/vacuous_probe.log).
- RESULT ratchet: `python3 tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED` (ev/structure.head.log). c306a4f16b lowers class_excess_loc, max_class_loc and module_excess_loc by 1 each. The cause is that `_fold_cop_evidence` loses its `install = probe_install(...)` line. That logic moved to a module function beside `cop_evidence`, which folds by the same precedence, so the decrease comes from a real move.
- RESULT merge: `git merge-tree --write-tree origin/main c101e2d4d4` exits 0, so there is no conflict. The ledger driver resolved tests/structure_budgets.json and tests/closures.json (ev/merge_tree.log).
- RESULT version: the three-dot diff leaves VERSION and manifest.json untouched, and leaves the RELEASE_NOTES.md heading unchanged.
- RESULT CI: `merge_train.py classify c101e2d4d4 --pr 4206` printed `WAIT ... pending: gate red: none` (rc 3) on three runs (ev/classify.trail). The check runs at the head (ev/check_runs.head.tsv) show `tests / mutation`, `gate`, `budget-raise-gate` and `nightly-status` failed, with other runs in progress. The mutation failure is reproduced above and does not depend on how the classify wait ends. Its log tail is in ev/ci_mutation_149474145114.tail.log.
- RESULT packet: `review_packet.py` returned rc 1 with `head-ready` unreadable (classify over GraphQL, which this session refuses), `moved-head` (the head is abebc0dd5c) and `required-red: gate`.
- Not re-run, because they are outside the delta scope (fix-review.md step 12): steps 2-4, 6 and 14 over the code the earlier rounds reviewed.
