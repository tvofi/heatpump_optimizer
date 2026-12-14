Fix review: merge 69690264b71515f0c90702b7cf4dae2d243261e5

bus-nonce: e80db4b057f2c6617aaab65b62557dac

Round 6 of review for PR #4271 (`fix/r11-ai-setup-assistant`, `R11-AI-SETUP-ASSISTANT` part 1: the page save table), fast delta verification over Round 5 (`refs/heads/probe/rev-4271-e21fbded` `b207ef5cea3159e9f4cfb684b61e607e87461f4f` on `e21fbded2d545b0807091e02905be58dfde29919`), measured from a detached worktree at `69690264b71515f0c90702b7cf4dae2d243261e5` (`ev/HEAD.txt`). Round 5 already completed full verification of `e21fbded2d545b0807091e02905be58dfde29919` (`config_flow_steps 908/908`, `features_model 194/194`, 2 delta hand mutants killed, `mutation_table --pin-killed` 0 new sites) and returned `merge`; `69690264b7` adds only `ci: merge main` (`3d7b9f6f88b39f038ec22b5887984ea524913536`) with zero branch-authored changes.

## Evidence (delta verified on `69690264b71515f0c90702b7cf4dae2d243261e5` vs `origin/main` `3d7b9f6f88b39f038ec22b5887984ea524913536`)

- **Review carry & branch-only diff (step 12)**:
  - `python3 -I tools/audit/seat/review_carry.py e21fbded2d545b0807091e02905be58dfde29919 69690264b71515f0c90702b7cf4dae2d243261e5` exits 0: `review_carry: CARRY` (`0 of 1 branch-only commit(s) are non-merge, and app_approve.sh --carry carries the range`; `69690264b  ci: merge main`; `ev/review_carry.log`).
  - `git diff --stat $(git merge-base origin/main 69690264b7)...69690264b7` touches the exact same 20 files (`299 insertions(+), 288 deletions(-)`) as Round 5 (`e21fbded2d`), with `diff -u` of the two branch-only diffs (`ev/patch_equality.log`) showing only line-offset and `structure_budgets.json` base-value adjustments from merging `origin/main` `3d7b9f6f88b3` (`ev/delta_diff.log`, `ev/patch_equality.log`).
  - `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/` are untouched in `origin/main...69690264b7` (`ev/delta_diff.log`).
- **Merge-tree & live CI readiness (steps 11, 13 & card C8)**:
  - `git merge-tree --write-tree origin/main 69690264b71515f0c90702b7cf4dae2d243261e5` exits 0 (`21cef145335878118344ec620d1d3ce219f869a4`; `ev/merge_tree.log`).
  - `python3 -I tools/audit/seat/merge_train.py classify 69690264b71515f0c90702b7cf4dae2d243261e5 --repo tvofi/heatpump_optimizer --pr 4271 --stage verdict` exits 0: `GREEN 69690264b71515f0c90702b7cf4dae2d243261e5 pending: none red: none stage: verdict ready cause: none reds: tests / nightly-status=introduced` (`ev/classify_and_ci.log`).
  - Live `check-runs` on `69690264b7` (`ev/ci_checks_69690264.log`): all 22 required contexts returned by `merge_train.py owed-reds` — including `gate` (`151538239271`), `pr-contract / pr-contract` (`151536957335`), `tests / mutation` (`151506627837`), `arch-score / arch-score` (`151506627464`), `tests / closures` (`151507230692`), `tests / closure-scope`, `tests / briefs`, `tests / coverage`, `tests / coverage-ratchet`, `tests / typing`, `tests / browser`, `tests / arch-instrument`, `tests / lane-proofs`, `tests / graders-head-copy`, all 4 `tests / fast (3.14, 1..4/4)` shards, `governance / policy-docs`, `governance / env-matrix`, `governance / wave-script`, `governance / instrument-self-tests`, `budget-raise-gate / budget-raise-gate`, `hassfest / hassfest`, `validate / validate-hacs`, and all `CodeQL` checks — concluded `success`. Only non-gating `tests / nightly-status` (`151506628001`, excluded from `owed-reds`) failed.
- **Quick targeted checks (`69690264b7`)**:
  - `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16606 <= 16606`, `module_excess_loc=21581 <= 21581`, `max_class_loc=7512`, `dead_methods=0`, `dead_top_level_symbols=0`, `seam_cut_total=415`, zero widened budgets against `origin/main` `3d7b9f6f88b3`'s `16746`/`21648`; `ev/structure.log`).
  - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok` (`ev/env_drift.log`).
  - `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 908 checks PASSED` (`RESULT flow_checks_covered=693/693 checks`, `RESULT options_steps_covered=25/25 pages`, `RESULT flow_error_triples=67`, `RESULT unrecovered_flow_error_triples=0`; `ev/config_flow_steps.log`).
  - `python3 -I tools/audit/carry_audit.py check` across PR `#4271` body and comments: `CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)`, `carry_audit_rc=0` (`ev/carry_audit.log`).
- **Carried Round 5 checks (`e21fbded2d545b0807091e02905be58dfde29919`)**:
  - `features_model.py` (`194/194`), 2 delta hand mutants (`M_4273_plumbing_guard_off`, `M_4271_saves_building_drop_check`) killed, `mutation_table.py --pin-killed` (`0 new unpinned site(s)`), and `golden.py --only config_flow` (`ALL 1 GOLDEN SCENARIOS UNCHANGED`) remain carried under `review_carry: CARRY`.

## Notes

- Note: body: PR #4271 still carries prior-round text in `## Mutation proof` and `## Red checks` (as noted in Round 5). Carry: dismissed: paperwork only (C5); non-blocking under a merge verdict
- Note: ci: `tests / nightly-status` failed on `69690264b7` (`151506628001`), carried from main's scheduled nightly failure. Carry: dismissed: non-gating check excluded from merge_train.py owed-reds and external to PR #4271's diff

RESULT round=6
RESULT head=69690264b71515f0c90702b7cf4dae2d243261e5
RESULT carried_from=e21fbded2d545b0807091e02905be58dfde29919
RESULT origin_main=3d7b9f6f88b39f038ec22b5887984ea524913536
RESULT review_carry=CARRY
RESULT merge_tree_rc=0
RESULT classify_verdict_rc=0
RESULT structure_rc=0
RESULT env_drift_rc=0
RESULT config_flow_steps_passed=908/908
RESULT carry_audit_rc=0
RESULT class_excess_loc=16606
RESULT module_excess_loc=21581
