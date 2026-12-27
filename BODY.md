Triage and close all 54 open mutation survivors in `tests/mutation_survivors.json` for `dhw_planner.py` (30 sites) and `away.py` (24 sites).

Summary:
- `killed_existing`: 3 (`dhw_planner.py:DhwPlanner._apply_dhw_min_run GUARD_OFF 0d9190a8` in `tests/features_dhw.py`, `away.py:interpret_presence GUARD_OFF f7c55656` and `away.py:resolve GUARD_OFF d01e8e0a` in `tests/features_plan.py`).
- `killed_new_tests`: 32 (12 in `tests/features_dhw.py`, 20 in `tests/features_actuation.py`).
- `equivalent_triaged`: 19 (17 in `dhw_planner.py` including 2 mixed multi-variant anchors `051a1593` and `29c2028d` whose live clamps are killed by the new `tests/features_dhw.py` checks, and 2 in `away.py`: `if TYPE_CHECKING:` and `person`/`device_tracker` fallthrough).
- `tests/mutation_survivors.json`: 212 -> 158 (0 remaining in `dhw_planner.py` or `away.py`).
- Unpinned sites (`tests/mutation_table.py --scope changed`): 262 -> 200 of 11746.
- No production files, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json` modified.

## Head

`fa4a1127646681110adf246a4ab6c80130098139` (base `origin/main` at `df1b732a1bc45d6b2878ac481414872bb517ddec`; `git merge-tree --write-tree origin/main HEAD` = `63c94ec4f1ee8e29a0116816233f3a384dadcbf2`).

## Mutation proof

- `tests/mutation_table.py --anchor "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_min_run GUARD_OFF 0d9190a8" --scripts tests/features_dhw.py`: `killed by tests/features_dhw.py: custom_components/heatpump_optimizer/dhw_planner.py:1955 GUARD_OFF`.
- Isolated section probes (with `MUT_PKG` `__file__` import assertion and a copied `custom_components/` tree) verified every one of the 32 new killed anchors (including all multi-variant twins of `219aebba`, `8496f2c5`, and `ec18fd28`), the 3 live clamps of mixed anchors `051a1593` (`v1`, `v2`) and `29c2028d` (`v1`), and the 2 existing `#4724` `away.py` anchors in `tests/features_plan.py` (`f7c55656`, `d01e8e0a`) exited `rc=1`.
- Equivalent proofs include an exact-tie + 895-sample random probe for `0d9190a8` (`CMP_BOUND`: `diff=0.0`, `fast_path=[1., 1.] == fallback=[1., 1.]`), an IEEE-754 Sterbenz's Lemma proof for `1198d8b3` (`decay == 1e-6` unreachable), and monotonicity / slicing / guard proofs on all remaining rows.
- Full seam scripts passed on HEAD:
  - `tests/features_dhw.py`: `ALL 109 FEATURE CHECKS (DHW SEAM) PASSED`
  - `tests/features_actuation.py`: `ALL 618 FEATURE CHECKS (ACTUATION SEAM) PASSED`
  - `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED`
  - `tests/mutation_table.py --scope changed`: `200 unpinned site(s) of 11746 candidate sites, 262 at the ratchet base HEAD^1; the ledger agrees with the deterministic inventory`, `MUTATION TABLE PASSED (empty scope)`
  - `tools/audit/seat/ref_privacy.py --check`: `0 refused`
  - `tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`

## Null control

- In `mutation_table.py --anchor` on `dhw_planner.py:115 NULL_COMMENT`: baseline `tests/features_dhw.py` exited `rc=0 failed=0` and the comment-only null control survived.
- In every isolated section probe (`dhw_planner.py` new section, `away.py` new section, and `tests/features_plan.py` `#4724` section): unmutated baseline and comment-only null control both exited `rc=0`.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
