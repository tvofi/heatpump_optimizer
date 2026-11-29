Fix review: blocked 1abad6450b240ca1c73f789d9243b5ad8652834d test-red: tests/harness_headers.py fails at the head because the diff adds arbiter_record.py and leaves dev/audit/rounds/round4/D6/claims.json and claims.md stale

bus-nonce: 58d3cd0896695315ff65f11de5f30715

## Block

`tests / fast (3.14, 4/4)` (job 141390228550) is red at 1abad6450b, and `merge_train.py classify 1abad6450b240ca1c73f789d9243b5ad8652834d --pr 3897` exits 1: `RED 1abad6450b240ca1c73f789d9243b5ad8652834d pending: none red: gate`. `tests / fast (3.14)` is in the `merge_train.py owed-reds` set (`ev/owed_reds.txt`).

The failing check is `tests/harness_headers.py`: `FAIL the executed harnesses leave their committed output byte-identical [uncommitted: M dev/audit/rounds/round4/D6/claims.json; M dev/audit/rounds/round4/D6/claims.md]`, `1 of 112 HARNESS HEADER CHECKS FAILED`.

This diff causes it. Re-run here at the head with `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`: exit 0. The only change is claim C35, the module-level `homeassistant` importers, in both files. `arbiter_record.py` is now in `named=` and `measured=`, and the verdict stays `true` (`ev/d6_claims_drift_at_head.diff`). The PR adds `custom_components/heatpump_optimizer/arbiter_record.py`, which imports `homeassistant.util.dt` at module level (line 20). It also updates the `docs/architecture.md` boundary sentence. It does not commit the harness's regenerated output.

Repair: commit the two regenerated files. Run `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` at the repaired head and commit `claims.json` and `claims.md` as it writes them. No production or test code changes.

The PR body's `## Red checks` does not name this red, so the root-cause trigger (`defect-root-cause.md`) is owed at the repair head. A cheaper detector exists: run the D6 harness, or `tests/harness_headers.py`, before handoff. It finds this in about 4 minutes, against 15 minutes for the CI lane. The fixer names its standing cost.

## Findings

- Note: root-cause-unanswered: `tests / fast (3.14)` (harness_headers, the stale D6 claims output) has no answer in `## Red checks`. It is owed in the body at the repair head. Carry: dismissed: owed by the fixer in this PR's own body at the repair head; the next review checks it

## Evidence

- Head reviewed: 1abad6450b240ca1c73f789d9243b5ad8652834d (`ev/HEAD.txt`), merge base b34a7a2386, first round (review scope full). The role contracts are current: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- Merge with main: `git merge-tree --write-tree origin/main <head>` exits 0 at origin/main 456613c0cf. It is clean, with no conflict (`ev/merge_tree.txt`).
- CI at this head: classify reads RED, `red: gate` (`ev/classify.txt`). Failing check runs:
  - `gate`
  - `tests / fast (3.14, 4/4)`, the block above
  - `budget-raise-gate`, red by construction for the `class_excess_loc` / `max_class_loc` / features-frozen `lines` raises under mandate 6893738184; the body names it
  - `tests / nightly-status`, not in the owed-reds set and not answered
- RESULT mutation (targeted, step 1): `coordinator.py:10801` `return target != self._freq_watchdog.commanded` -> `return False`. Blocks `# ---- R11-SEAM-actuation-writes B` through G run with `tools/audit/seat/features_block.py`:
  - Unmutated: `ALL 26 FEATURES BLOCK PASSED` (`ev/blocks_B_to_G_head.out`).
  - Mutant: `1 of 26 FEATURES BLOCK FAILED`. The failing check is `D16-s2-01 (note 9): a frequency write refused by its rate limit at the boundary is sent by a later minute's tick in the same step` (`ev/blocks_B_to_G_mutant_rate_limit.out`). This matches the body's claim.
- RESULT structure at the head: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`. It reads `class_excess_loc=17201`, `max_class_loc=7767` and `module_excess_loc=21585`. These equal the budget file at the head and the body's code-head figures: 17187 -> 17201, 7754 -> 7767, 21598 -> 21585.
- `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt` and `card_claimed_drift.txt` are untouched (empty three-dot diff).
- Not done in this round, because the block above settles the verdict and the head must move to clear it:
  - the full diff-mutant table, which is cited from CI `tests / mutation` (success)
  - the finder harnesses at both ends
  - the class enumeration
  - judging the budget raise's payments
  The next round reviews the repair head's delta. The structure and mutation figures above carry only while the code diff is unchanged.
