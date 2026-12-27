Triage all 62 open mutation survivors in `tests/mutation_survivors.json` for `external_heat.py` (21), `thermal_model.py` (21), and `freq_control.py` (20).

Counts:
- `killed_existing`: 3 (`freq_control.py`: `CONST 5157d913`, `observe CMP_BOUND 5122248d`, `observe GUARD_OFF 5122248d`, already killed by `tests/features_plan.py` lines 10355-10375; `_evidenced CMP_BOUND b109dcc7` is killed by both existing and new checks)
- `killed_new_tests`: 45 (behavioral boundary checks added to `tests/features_inputs.py`, `tests/features_model.py`, and `tests/features_plan.py`)
- `equivalent_triaged`: 14 (4 in `external_heat.py`, 10 in `thermal_model.py`, 0 in `freq_control.py`, recorded under `tests/mutation_ledger/survivor_triage/` with concrete proofs)
- `remaining_in_modules`: 0 in `tests/mutation_survivors.json` (rebuilt from `origin/main` `5611498b4ebc`: 218 -> 156 entries)

Note: `tests/mutation_table.py` inventory also showed 2 unpinned `freq_control.py:FrequencyMap.observe CMP_BOUND 9ffc3787` sites that were not present in `tests/mutation_survivors.json`; left untouched as out of scope for this survivor batch.

## Head

`04d74dd1c19d9446f518035935db04bb28dc2f48`

## Mutation proof

Each of the 48 non-equivalent sites was mutated in memory against its exact inventory line (`old` -> `new`) and executed against its owning seam section: 45 failed the new checks in `tests/features_inputs.py`, `tests/features_model.py`, or `tests/features_plan.py`, and 3 failed the existing `freq_control` checks in `tests/features_plan.py`. Each kill is pinned under `tests/mutation_ledger/killed_by/`.

Full seam scripts and structural checks run against `df1b732a1bc4` (identical Python files; `origin/main` `5611498b4ebc` changed only 8 unrelated nightly ledger rows and `tests/mutation_survivors.json`):
- `tests/features_inputs.py`: `ALL 387 FEATURE CHECKS (inputs) PASSED` (rc=0, 450s)
- `tests/features_model.py`: `ALL 746 FEATURE CHECKS (MODEL SEAM) PASSED` (rc=0, 1098s)
- `tests/features_plan.py`: `ALL 503 FEATURE CHECKS (PLAN SEAM) PASSED` (rc=0, 5378s)
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (rc=0, 683s)
- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `tests/mutation_table.py --routing`: 212 -> 150 open (before `5611498b4ebc`); `ledger_form_problems: []`, `triage_problems: []`, `layout_problems: []`
- `tools/audit/seat/ref_privacy.py --check`: 0 refused
- `tools/audit/seat/tmp_paths.py --check`: 0 refused, 0 stale allow entries
- `git merge-tree --write-tree origin/main HEAD`: clean (`5b290dacb0f1b35cdd4b09db9798558a28f1cbfa`)

## Null control

All 3 added seam sections and the existing `freq_control` check block passed with zero failures on unmutated `external_heat.py`, `thermal_model.py`, and `freq_control.py`. Full `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_plan.py`, and `tests/structure.py` passed with rc=0.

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
