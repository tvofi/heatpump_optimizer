Fix review: blocked 0ca241ced89172ebcc63c8bd5a617029537236d7 ci-red: required gate is red at this head on tests / fast (3.14, 2/4), a tests/entities.py U5 run_part check that is red identically on main at 14c2dbc9fb and 1d9255838f; the delta's code and tests are sound

bus-nonce: 82f3ce1e9f251cde0ce3703a2eb70435

## Block

`merge_train.py classify 0ca241ced89172ebcc63c8bd5a617029537236d7 --pr 3947` prints `RED 0ca241ced89172ebcc63c8bd5a617029537236d7 pending: none red: gate` (rc 1). A head still red takes no merge verdict (C8). The red is not this PR's. `gate` is red because `tests / fast (3.14, 2/4)` failed, and that lane's only failure is `tests/entities.py`'s check "RUN_PART=fast skips the arch pair by name and RUN_PART=arch runs only it; dropping the fast skip is refused (U5, null control)", reading `FAIL arch: only the pair runs, and its accounting passes: rc=0 ran []`. The same check fails with the same text on main's own push runs at this head's merge base `14c2dbc9fb` (job 141456163018) and at main's tip `1d9255838f` (job 141483050754). Once main's lane is repaired, the next merge of main re-proves this head. On this delta nothing else needs to change.

## Findings

- Main's `tests / fast (3.14)` lane is red on the U5 run_part check in `tests/entities.py`, the one red on every PR that selects entities.py. Locally at this head the harness `dev/audit/harnesses/r10_ci_layout_u5/run_part.py` prints `RESULT PASS (0 failed)` with `arch: ... ran ['tests/arch_score.py', 'tests/arch_score_head.py']`, so the failure depends on CI's environment rather than the tree. The harness filters only `RUN_PART`, `GATE_SCOPE` and `HPO_CI_METRICS` from the inherited environment (run_part.py:57), so another variable CI's fast job sets may be leaking through. This is a hypothesis and is not measured. Carry: dismissed: main's own red, outside this PR's diff; the orchestrator repairs main's lane (defect-root-cause.md)
- Note: stale-body: the `## Head` section says `--record` writes `lines` 106175 = 105810 + 365 (a freeze raise) and gives features_block.py commands against `tests/features.py`. At this head `tests/features_frozen_budgets.json` `lines` is 105813, one below main's 105814, so no raise remains. The PR's added features checks moved to `tests/features_plan.py` (#3795 block) and `tests/features_surface.py` (fabric_learning block) in the main merge `4efe24afd2`, and the body does not describe that resolution although it promises "any resolution inside the code head is described below". Carry: dismissed: paperwork in this PR's own body, refreshed by its author at the next head

## Evidence

- Round: fourth review of #3947 (614cc5f108 blocked tests-frozen; 43a1c3ac44 merge; dc637424e0 blocked ci-red with nothing found in code; this head). This is a delta review over `dc637424e0..0ca241ced8`. `review_carry.py dc637424e0 0ca241ced8` prints `FRESH-REVIEW` because the range adds the non-merge commit 4660a4701a.
- Roles current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Merge: `git merge-tree --write-tree origin/main 0ca241ced8` exits 0 against origin/main 1d9255838f.
- Production: the three-dot diff's `custom_components/` +/- lines are identical at dc637424e0 (base 04c40aaed4) and at this head (base 14c2dbc9fb). The delta does not widen the review.
- 4660a4701a adds `custom_components/heatpump_optimizer/fabric_learning.py` to `tests/features_surface.py`'s entry in `tests/closures.json` (seconds 1.2 -> 2.8). The fabric block now lives in that script, which imports fabric_learning. `tests / closures` is success at this head. The merge `4efe24afd2`'s combined diff is a union of the two sides' closure entries (fabric_learning.py, fault_log.py).
- Test relocation: the 19 `R.check` names this PR added to `tests/features.py` at dc637424e0 (ev/checks-prev.txt) equal, byte for byte, the 19 it adds across features.py, features_plan.py and features_surface.py at this head (ev/checks-head.txt).
- At this head: `PYTHONPATH=tests/hastub python3 tests/features_surface.py` prints `ALL 38 FEATURE CHECKS (surface) PASSED`, and `tests/features_plan.py` prints `ALL 34 FEATURE CHECKS (PLAN SEAM) PASSED`.
- Mutation proof (re-run on the relocated checks, `tests/features_surface.py`, ev/mutants.txt): six mutants of `fabric_learning.py` were run and all six were killed (rc 1): L135 `if False:` (min sample gate), L145 `if False:` (end gate), L154 `if False:` (bounds gate), L106 `if False:` (two-zone terms), L93 `int(samples) + 1`, and L180 `if False:` (interval-start gate, killed by rc 1 with no FAIL line, so the script errored). The file was restored and the worktree is clean.
- VERSION, manifest version, RELEASE_NOTES.md, `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` are absent from the three-dot diff.
- Live checks at this head: every check is success or skipped except `gate`, `tests / fast (3.14, 2/4)` and `tests / nightly-status`. Of the reds, `gate` and `tests / fast (3.14)` are in `merge_train.py owed-reds`, and both are main's inherited red above (`## Red checks`). `nightly-status` is not owed.
- Heavy runs cited, not re-run: `tests / mutation`, `arch-score`, `budget-raise-gate` and `tests / closures` are success at this head.

## Red checks

- `gate` / `tests / fast (3.14, 2/4)`: inherited from main, not introduced by this branch. The identical check text fails on main's push runs at 14c2dbc9fb and 1d9255838f (ev/excerpt-main-fast2-*.log), so this branch owes no root-cause answer.
