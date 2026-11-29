Fix review: blocked 4eb26dc4af608fb60e504989ea344677ac0e862f introduced-red: the tests/features.py freeze still refuses this PR's two new spans (tests / fast (3.14, 1/4), tests/entities.py); the prior round's block is unrepaired

bus-nonce: 803a5a4bb2b66ba338b5b5bd8766f46c

## Block

The block from the previous round, at 8c3f64114f, still stands. This head does not change it.

- The head's own delta over 8c3f64114f is one automatic merge of origin/main 83cb59373f. `git merge-tree --write-tree 83cb59373f 8c3f64114f` gives tree f06b52d8a7, and `git diff --stat f06b52d8a7 4eb26dc4af` is empty (`ev/delta.txt`). No authored commit, and no move of either section to a seam script.
- CI at this head: `tests / fast (3.14, 1/4)` (job 141149951718, run 46199861904) concluded failure with `5 of 2801 ENTITY CHECKS FAILED` in `tests/entities.py`, `1 TEST SCRIPT(S) FAILED`. The failing check is `tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json ...`, and its three null-control arms fail on the same refusal (`ev/fast_1of4_job141149951718.txt`). The required `gate` is failure in both runs at this head (jobs 141150238893 and 141213519236). `tests / fast (3.14)` is in the owed-reds set (`ev/owed_reds.txt`).
- Local reproduction: `python3 dev/audit/harnesses/features_freeze.py --check` returns `FEATURES FREEZE: REFUSED (3 refusal(s))` (`ev/freeze_head.txt`):
  - `span` for `"R11-OUTSIDE-START-APPROACH: a run's first steps draw what the pump draws (Bankaifan, comment 6944433306 on #3670)"`. This is this group's block.
  - `span` for `"R11-OUTSIDE-HONEST-DHW-RUNS: hot-water charges committed on the planner's own store"`. This is the stacked predecessor #3805's block, which is in this PR's three-dot diff.
  - `lines`: 106822 lines against 104695.
- Introduced by this PR: current origin/main e041ac248e reads `FEATURES FREEZE: HOLDS (0 refusal(s))` (`ev/freeze_main.txt`). The head merged onto that main (`git merge-tree --write-tree origin/main 4eb26dc4af` exits 0, tree e2ece09316, `ev/merge_tree.txt`) still reads all three refusals. The two span refusals are this diff's. The lines refusal now reads 106822 against main's re-recorded 105273 (`ev/freeze_merged_with_main.txt`). Main's own line refusal, the subject of the previous round's `freeze-on-main` note, is cleared on main. Every remaining refusal is therefore this PR's.
- Repair, unchanged from the previous verdict and for the fixer to carry out:
  - Move both sections and their helpers to the seam scripts that `features_freeze.py --seam tests/features.py` names (`plan` for this group's block, `surface` for #3805's). Alternatively, take #3805's own move of its section.
  - Bring `tests/features.py` to the manifest's `lines` cap.
  - Never re-record `spans` to admit them. It is FROZEN under budget-raise-gate.
  - Re-drive the mutation table's hand mutants, the case-8 pair included, against the moved block.

## Findings

- Note: round: this is the fourth review of #3907 (46cdd1f919 introduced-red, 6ade1643e2 mutation-vacuous, 8c3f64114f introduced-red, now 4eb26dc4af). Under fix-review.md, a re-cut is owed from the fourth round. This head re-presents the third round's block unrepaired, after only a main merge. Carry: dismissed: the re-cut is the orchestrator's dispatch decision; it is stated here so that the next dispatch is a re-cut and not a fifth review of the same tree

## Evidence

- Head measured: 4eb26dc4af608fb60e504989ea344677ac0e862f (`ev/HEAD.txt`). The PR's `## Head` names it. Roles drift: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Round 4 is a later round over 8c3f64114f6eb60679562cbd6e0f6a1fdab4b588, and its scope is the delta (fix-review.md step 12). The delta is empty past a clean main merge with no production change, so the scope is not widened. The packet (`ev/review-packet.md`) printed `## Review scope: full (first round: no --reviewed-head)` because the dispatch passed no reviewed head. Its `## Refusals` reads none, and its one advisory is `required-wait`: `gate` reads failure while classify reads WAIT. carry_audit on the body and this verdict exits 0. Earlier rounds' mutation and figure checks carry; the prior case-8 mutants were killed at 8c3f64114f and that code is unchanged.
- Merge with main: `git merge-tree --write-tree origin/main 4eb26dc4af` exits 0 at origin/main e041ac248e. The ledger driver printed `LEDGER-MERGE: resolved` for `tests/structure_budgets.json` and `tests/closures.json`.
- `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched in the three-dot diff (`ev/version.txt`).
- CI: `merge_train.py classify 4eb26dc4af --pr 3907` was polled about every 65 s and read `WAIT ... pending: gate red: none`, because the `tests / mutation-pins` shards (5 to 12) were still queued or running (`ev/classify_poll.txt`). This block rests on the concluded `tests / fast (3.14, 1/4)` failure and the local reproduction above, not on classify.
- Other reds in the live check runs:
  - `tests / mutation` is the ADDED UNPINNED red that `mutation-autofix` repairs (ci-autofix.md).
  - `budget-raise-gate` was failure in run 46199861904 and success in the later run 46220152170. It is the inherited #3805 raise, answered under the body's `## Raise justification`.
  - `tests / nightly-status` grades main and is outside the owed set.
- Not re-derived by this seat: the harness-arm figures, the axis grep counts, the closures counts and the architecture-score dS. A delta round with no production change does not reopen them.
