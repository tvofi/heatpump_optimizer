Fix review: merge e21fbded2d545b0807091e02905be58dfde29919

bus-nonce: e21fbded2d545b0807091e02905be58d

Round 5 of review for PR #4271 (`fix/r11-ai-setup-assistant`, `R11-AI-SETUP-ASSISTANT` part 1: the page save table), delta over Round 4 (`refs/heads/review/4271` commit `43b3ab1bfcc611d7ae723636c85615dc42b8120c` on `ca326151799d1ecdaf9e3f38131cd08567f4fc95`), measured at `e21fbded2d545b0807091e02905be58dfde29919` (`ev/HEAD.txt`). Round 4 blocked solely on a mechanical `conflict` (`config_flow.py` against `#4273` `902112c32f1ebd9b84a54a05c9a55e7e696036a1`); under `fix-review.md` and `fixer.md`, a mechanical conflict block incurs no judgment re-cut, and Round 3 (`61ede6e50a8a1f009b4e57c82490a957ba6d2c3e`) returned `merge`.

Live `refs/pull/4271/head` has since moved to `69690264b71515f0c90702b7cf4dae2d243261e5` (`ci: merge main`, merging `origin/main` `3d7b9f6f88b39f038ec22b5887984ea524913536`). `python3 -I tools/audit/seat/review_carry.py e21fbded2d545b0807091e02905be58dfde29919 69690264b71515f0c90702b7cf4dae2d243261e5` prints `review_carry: CARRY` (`0 of 1 branch-only commit(s) are non-merge`, rc 0; `ev/merge_tree_and_carry.log`).

## Evidence (delta verified on `e21fbded2d545b0807091e02905be58dfde29919` vs `origin/main` `3d7b9f6f88b39f038ec22b5887984ea524913536`)

- **Merge resolution & delta scope (steps 12 & 15)**:
  - `2725b515eff9ed25ad5680163d7bd97ab27f1626` resolves the `#4273` (`902112c32f`) conflict in `custom_components/heatpump_optimizer/config_flow.py`, and `e21fbded2d545b0807091e02905be58dfde29919` merges `2725b515ef` with an empty tree difference (`git diff --stat 2725b515ef e21fbded2d` is empty; `ev/diff_ca3_vs_e21.log`).
  - Comparing `94b29e2557...ca326151799d` (Round 4) against `902112c32f...e21fbded2d` (Round 5) yields the exact same 20-file stat (`299 insertions(+), 288 deletions(-)`) and identical `tests/config_flow_steps.py` diff (`cfs_diff_rc=0`), alongside identical `dev/programme/delivery/4271.md`, `tests/entities.py`, and 15 mutation pin files (`ev/delta_resolution.log`).
  - `git diff ca326151799d e21fbded2d -- custom_components/heatpump_optimizer/config_flow.py` (`ev/diff_ca3_vs_e21.log`) confirms only `#4273`'s changes were merged: `hy` (`hybrid_source`) + 8 `CONF_HYBRID_SOURCE_*` constants, 8 `_OPTION_FIELDS` `hybrid` rows (`CONF_HYBRID_SOURCE_COST_ENTITY` and `CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY` declared `_STORED` with `when=hy.configured`), 3 keys in `_ABSENT_IS_NOT_DEFAULT`, the combined `_plumbing_errors` docstring, and `if refused := hy.refusal(merged): errors[CONF_HYBRID_SOURCE_ENABLED] = refused` (#4001 D7). PR `#4271`'s `@staticmethod def _building_finish(cleaned, merged, stored)` and `_SAVES["building"] = partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._plumbing_errors, finish=HeatPumpOptimizerOptionsFlow._building_finish)` are preserved cleanly, matching approved `design.md` (part 1 page save table).
- **Merge-tree & PR readiness (step 13 & card C8)**:
  - `git merge-tree --write-tree origin/main e21fbded2d` exits 0 (`21cef145335878118344ec620d1d3ce219f869a4`), and `git merge-tree --write-tree origin/main 69690264b7` exits 0 (`21cef145335878118344ec620d1d3ce219f869a4`; `ev/merge_tree_and_carry.log`).
  - `python3 -I tools/audit/seat/merge_train.py classify 69690264b71515f0c90702b7cf4dae2d243261e5 --pr 4271 --stage verdict` exits 0: `GREEN 69690264b71515f0c90702b7cf4dae2d243261e5 pending: gate red: none stage: verdict ready cause: none reds: tests / nightly-status=introduced`. (`classify e21fbded2d --pr 4271 --stage review` exits 1 with `cause: moved` because `refs/pull/4271/head` already advanced to `69690264b7`.) Live PR API reads `mergeable=true`, `state=open` (`ev/classify_and_ci.log`).
- **Live CI check-runs & scope gates (steps 11 & 14)**:
  - On `e21fbded2d` (suite `133090489504`), `gate` (`151512043818`), `pr-contract / pr-contract` (`151506656063`: `FIGURES: 16 resolved, 0 not verified, 0 refused`, `CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)`), `tests / mutation` (`151499810080`: `PIN RE-VERIFICATION: 3 reproduced, 0 not reproduced, 0 not re-verified`, `MUTATION TABLE PASSED`), `arch-score / arch-score` (`151499809997`: `Architecture score: dS +0.0000 NULL`), `tests / closures` (`151499812469`), `tests / closure-scope`, `tests / briefs`, `tests / coverage`, `tests / coverage-ratchet`, `tests / typing`, `tests / browser`, `tests / arch-instrument`, `tests / lane-proofs`, `tests / graders-head-copy`, all 4 `tests / fast (3.14, 1..4/4)` shards, `governance / policy-docs`, `governance / env-matrix`, `governance / wave-script`, `governance / instrument-self-tests`, `budget-raise-gate / budget-raise-gate`, `hassfest / hassfest`, `validate / validate-hacs`, and all `CodeQL` checks concluded `success` (`ev/classify_and_ci.log`, `ev/ci_outputs_e21.log`). Only non-gating `tests / nightly-status` (`151499807251`) failed (excluded from the 22 required contexts returned by `merge_train.py owed-reds`).
  - On carried live head `69690264b7` (suite `133126210804`), `arch-score`, `budget-raise-gate`, `codeql/*`, `CodeQL`, `governance/env-matrix`, `governance/policy-docs`, `governance/wave-script`, `governance/instrument-self-tests`, `hassfest`, `validate-hacs`, `tests/arch-instrument`, `tests/briefs`, `tests/browser`, `tests/closure-scope`, `tests/fast (3.14, 1..4/4)`, and `tests/typing` concluded `success`; `tests/closures`, `tests/coverage`, and `tests/mutation` are `in_progress`; non-gating `tests / nightly-status` failed (`ev/classify_and_ci.log`).
- **Local targeted checks (`e21fbded2d`)**:
  - `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16625 <= 16625`, `module_excess_loc=21581 <= 21581`, `max_class_loc=7512`, `dead_methods=0`, `dead_top_level_symbols=0`, zero widened budgets against `902112c32f` `16765`/`21648` and `origin/main` `3d7b9f6f88` `16746`/`21648`; `ev/structure.log`, `ev/budgets-diff.patch`).
  - `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 908 checks PASSED`, `RESULT flow_checks_covered=693/693 checks`, `RESULT options_steps_covered=25/25 pages`, `RESULT flow_error_triples=67`, `RESULT unrecovered_flow_error_triples=0` (`ev/config_flow_steps.log`).
  - `OPENBLAS_CORETYPE=Sandybridge PYTHONPATH=tests/hastub python3 -u tests/features_model.py`: `ALL 194 FEATURE CHECKS (MODEL SEAM) PASSED` (`ev/delta_hand_mutants.log`).
  - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok` (`ev/env_drift_and_golden.log`). `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/` are untouched against `902112c32f` and against `origin/main` `3d7b9f6f88` via `69690264b7` (`ev/diff_ca3_vs_e21.log`).
  - `GOLDEN_MODE=strict PYTHONPATH=tests/hastub python3 -u tests/golden.py --only config_flow`: `ALL 1 GOLDEN SCENARIOS UNCHANGED` (`ev/env_drift_and_golden.log`).
  - `PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --pin-killed --base origin/main`: `475 unpinned site(s) of 9469 candidate sites, 475 at the ratchet base 902112c32f1ebd9b84a54a05c9a55e7e696036a1`, `0 new unpinned site(s)`, `PIN KILLED: nothing to pin` (`ev/mutation_pin_check.log`).
  - `python3 -I tools/audit/carry_audit.py check` across PR `#4271` body and comments: `CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)`, `carry_audit_rc=0` (`ev/carry_audit.log`).
- **Targeted delta hand-mutants (`ev/delta_hand_mutants.log`, each restored and verified with `git diff --quiet`)**:
  1. `M_4273_plumbing_guard_off` (`custom_components/heatpump_optimizer/config_flow.py`: replace `if refused := hy.refusal(merged):` with `if False:` in `_plumbing_errors`, running `OPENBLAS_CORETYPE=Sandybridge PYTHONPATH=tests/hastub python3 tests/features_model.py`): KILLED (`rc=1`, `1 of 194 FEATURE CHECKS (MODEL SEAM) FAILED`: `FAIL D7 on the options flow's plumbing page...`).
  2. `M_4271_saves_building_drop_check` (`custom_components/heatpump_optimizer/config_flow.py`: drop `check=HeatPumpOptimizerOptionsFlow._plumbing_errors` from `_SAVES["building"]`, running `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`): KILLED (`rc=1`, `5 of 906 checks FAILED`: `'flow' without the two-zone model is refused`, `'flow' with two_zone_mode=off is refused`, `the flow-curve lift with a throttling valve is refused`, `a combi tank without the buffer store (no throttling valve) is refused`, and `a rejected building submit re-renders each cleared stored entity empty`).
- **D12, Step 10, Step 16**:
  - D12 (`#4273` + `#4271` delta): `tests/features_model.py` D7 covers 14 hybrid plumbing layouts (`unconfigured` null control included) in 6 translations; `tests/config_flow_steps.py` exercises `25/25` options pages including `building` clearing `#4273`'s two `_STORED` hybrid entity fields on rejection (`ev/delta_hand_mutants.log`, `ev/config_flow_steps.log`).
  - Step 10 forward-carry: `## Forward-carry` reads `none`; the `#4273` merge owes no forward-carry.
  - Step 16: not an actuator write.

## Notes

- Note: body: PR #4271 refreshed `## Head`, `## Merge resolution`, and `## Figures` for `2725b515ef` / `902112c32f`; `## Mutation proof` still cites Round 3 `c1daf7ef55` line numbers, and `## Red checks` retains Round 1's outdated statement about `tests / closures` and omits non-required `tests / nightly-status`. Carry: dismissed: paperwork only (C5); body updates are non-blocking under a merge verdict
- Note: ci: `tests / nightly-status` failed on `e21fbded2d` (`151499807251`) and `69690264b7` (`151506628001`) because scheduled `mutation-nightly` run `49188968197` on `main` (`94b29e2`) failed (`ev/ci_outputs_e21.log`). Carry: dismissed: non-gating check excluded from merge_train.py owed-reds and external to PR #4271's diff
- Note: host sensitivity: `tests/features_model.py` uses `OPENBLAS_CORETYPE=Sandybridge` on this VM host (`R11-NIGHTLY-COLD-RANK P1`, documented in Round 4); CI `tests / fast (3.14, 1..4/4)` all passed on `e21fbded2d`. Carry: dismissed: pre-existing S0 BLAS/CPU sensitivity in features_model.py outside PR #4271's config_flow.py diff

RESULT round=5
RESULT head=e21fbded2d545b0807091e02905be58dfde29919
RESULT live_pr_head=69690264b71515f0c90702b7cf4dae2d243261e5
RESULT origin_main=3d7b9f6f88b39f038ec22b5887984ea524913536
RESULT review_carry=CARRY
RESULT merge_tree_rc=0
RESULT classify_verdict_rc=0
RESULT config_flow_steps_passed=908/908
RESULT features_model_passed=194/194
RESULT hand_mutants_killed=2/2
RESULT new_unpinned_sites=0
RESULT class_excess_loc=16625
RESULT module_excess_loc=21581
