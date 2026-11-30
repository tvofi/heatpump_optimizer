Fix review: merge cb91f625fd36f8967e467a8fde7e3b07d89a0957

bus-nonce: 42cb14e0e7cd9dfbe7dd1660c5639440
pending-ci: gate

## Evidence

- Round: tenth verdict on this PR. It reviews the delta since the blocked head `39e7f7d13e` (`harness: mutants-stale`), as step 12 requires. `review_carry.py 39e7f7d13e cb91f625fd` prints `FRESH-REVIEW` because of the branch commit `a51ce11ba1`. `git diff 39e7f7d13e cb91f625fd` changes one file, `dev/audit/harnesses/r11_owner_fault_hold_mutants.py`, with 3 lines changed each way (`ev/delta.diff`). No production code, test or ledger moved. `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- The prior block is resolved. I checked each of the three re-texted mutants against the head tree. Each original text now occurs exactly once, and each mutant still breaks the same behaviour:
  - `ledger faulted mark`: `faulted=faulted,` is at `pump_arbiter.py:1838`, followed by `frost=held.frost_holding)`.
  - `switch gate wired`: the mutant still bypasses `fault_hold.gate` and returns the inner `frost_hold.gate(...)` value.
  - `cut-off entry wired`: the mutant drops `entry=self.entry` and keeps `frost_off=` (`coordinator.py:7566`).
- Mutation proof, re-run by this reviewer from a detached worktree at `cb91f625fd` with `python3 dev/audit/harnesses/r11_owner_fault_hold_mutants.py HEAD` (`ev/mutants-harness.txt`): `BASELINE 0 failing`, 41 `KILLED` lines, `RESULT mutants=41`, `RESULT survived=0`, rc=0. The three re-texted mutants fail 2, 2 and 1 checks, which equals the body's figures. No `STALE` line was printed.
- Body figures re-derived at this head (`ev/cheap-checks.txt`):
  - `wc -l tests/features.py` = 106415.
  - `git diff --numstat <merge-base> HEAD -- tests/features.py` = `609 7`.
  - `features_freeze.py --check` = `FEATURES FREEZE: HOLDS (0 refusal(s))`.
  - `tests/structure.py` = `STRUCTURE RATCHET PASSED`.
  - `carry_audit ... check --body` = `CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)`.
  - The prior verdict's two notes (the stale raise figure and the undescribed `18bad066a6` resolution) are answered in this body's `## Raise justification` and `## Head`.
- `git merge-tree --write-tree origin/main cb91f625fd` gives rc=0 against origin/main `908956ba3c` (`ev/merge-tree.txt`).
- `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched in the three-dot diff.
- Not re-run, because the delta touches neither production code nor tests: `env_drift.py --all`, archscore, the full gate. All three were read at `39e7f7d13e` by the prior round, or are CI's heavy lanes.
- CI: `merge_train.py classify cb91f625fd... --pr 3872` printed `WAIT cb91f625fd36f8967e467a8fde7e3b07d89a0957 pending: gate red: none` (rc=3) on every poll from 09:19:55 to 09:50:38 UTC (`ev/classify.log`). Live check-runs at the head: `prelude` has one run successful and two queued, and `arch-score` and `budget-raise-gate` are queued (`ev/check-runs.txt`). No red exists at this head, so none is owed an answer. `owed-reds` lists coverage-ratchet, fast (3.14), mutation, typing and validate-hacs (`ev/owed-reds.txt`).
- `budget-raise-gate`: the `tests/features_frozen_budgets.json` raise (`lines` 105813 -> 106415, plus one span id) needs the owner's approving review, or a mandate, at this head. This verdict does not approve it.
