Fix review: merge 8c39f610904522a595ce79ae6d81b3cee2c0407b
bus-nonce: 2905cd49

Adversarial fix-review of PR #4958 (`r12-post1500-w3-fold-and-rev-pr4958-r4`, `handoff/r12-pr4958-r4`) combining `handoff/r12-pr4958-p3-complete` (`ea8d5d2ec52ea4684415ecd2e630b8f419c97099`), `handoff/r12-carry-learned-survivors` (`80036b54b16ad72223fd1d3c9f33137bfe7a77ff`), and `origin/main` (`5420958c86d800d4ef5b41aba8d931f875e7c0d2`). Round 4 fold/review; PR #4958 remains stacked on unmerged PR #4952 (`handoff/r12-pr4952-r9f`, `f4c07fb250762703b5b09394260e68f88b897045`).

RESULT merge_ancestry=PASS (main=5420958c86d800d4ef5b41aba8d931f875e7c0d2, carry=80036b54b16ad72223fd1d3c9f33137bfe7a77ff, p3=ea8d5d2ec52ea4684415ecd2e630b8f419c97099, r9f=f4c07fb250762703b5b09394260e68f88b897045 all ancestors of 8c39f610904522a595ce79ae6d81b3cee2c0407b)
RESULT custom_components_pr4958_delta=0 (f4c07fb250..ea8d5d2ec5 touches 0 files; origin/main..HEAD carries 39 files identical to b1664ef07e..f4c07fb250)
RESULT protected_paths=UNTOUCHED (VERSION, RELEASE_NOTES.md, manifest.json, tests/features_frozen_budgets.json byte-identical to origin/main)
RESULT mutation_survivors=0 (tests/mutation_survivors.json is empty {})
RESULT ledger_collisions=0 (killed_by=10841, survivor_triage=449, surv&kb=0, surv&st=0, kb&st=0)
RESULT mutation_table_vs_r9f=PASS (empty pool; 531 unpinned of 12231 candidate sites vs 774 at f4c07fb250762703b5b09394260e68f88b897045; ledger agrees with deterministic inventory)
RESULT mutation_table_vs_main=REFUSED (531 vs 247 at 5420958c86d800d4ef5b41aba8d931f875e7c0d2, 529 added by unmerged #4952, 0 outside #4952)
RESULT mutant_proofs_p3=10/10_KILLED (8/8 new killed_by anchors covered via mutant_run.py --copy-tree against tests/guard_pins.py; NULL and NULL_CONTROL SURVIVED)
RESULT r11_mutant_spec=PASS (53/53 unique old anchors; 54/54 apply cleanly in mutant_run.py --copy-tree --spec)
RESULT guard_pins=PASS (ALL 677 GUARD PIN CHECKS PASSED)
RESULT class_ratchet=PASS (ok P11: flagged=19 at its recorded 19; RESULT classes=27 controls_run=25 void=1 failed=0)
RESULT closure_no_copies=PASS (closure.py check requires --in-dir; ran no-copies)
RESULT closure_selftest=PASS (ALL 137 closure shrink pins PASSED)
RESULT structure=PASS (STRUCTURE RATCHET PASSED; 25/25 budgets ok, module_excess_loc=19606, class_excess_loc=15233)
RESULT block_duty=PASS (ALL 287 BLOCK DUTY CHECKS PASSED)
RESULT config_flow_steps=PASS (ALL 1295 checks PASSED)
RESULT features_inputs=PASS (402/402 at 0d75f319a4; zero diff on features_inputs.py or custom_components/ in 0d75f319a4..8c39f610904522a595ce79ae6d81b3cee2c0407b)

## Merge Resolutions
- Initial merge of `origin/main` (`8eb4a0f4f7`) into `ea8d5d2ec52ea4684415ecd2e630b8f419c97099` (`3528c2baf3`): resolved `tests/features_frozen_budgets.json` to `origin/main` cap `105357` (actual `tests/features.py` is `105292`) and `tests/features_inputs.py` by keeping both the `external_heat` section and the `N-missing-unit-scale` section. `LEDGER-MERGE` resolved `tests/structure_budgets.json` (`module_excess_loc=19606`) and `tests/closures.json` cleanly.
- Merge of `80036b54b16ad72223fd1d3c9f33137bfe7a77ff` (`0d75f319a4`): clean `ort` merge with empty diff against `HEAD~1` (same patch as `4f09838263`).
- Forward merge of `origin/main` (`5420958c86`, PR #4955) into `0d75f319a4` (`8c39f610904522a595ce79ae6d81b3cee2c0407b`): clean `ort` merge touching 11 non-`custom_components/` files.

## P3 Review Checks
- Verified both new `survivor_triage` (`equivalent`) entries against `custom_components/heatpump_optimizer/sysid.py` (`_slab_drift_bias_halfwidth` lines 1192-1214 and `_lm_solve` lines 860-905):
  - `CMP_BOUND de90014a` (`cost3 <= 0.0` -> `< 0.0`): `cost3 = float(base_err @ base_err) >= 0.0` for finite arrays; at `0.0`, `cost3 - cost4 == -cost4 <= 0.0`, so `f_eff <= 0.0 <= _PROFILE_CHI2_95`, returning `0.0`.
  - `GUARD_OFF a6c27bbb` (`if not bool(np.all(np.isfinite(x4))):`): non-finite `x4` yields non-finite `cost4` caught at line 1208 (returning `0.0`).
- Verified `#3800` `FakeServices.async_call` unavailable-target skip in `tests/harness.py` via `tests/guard_pins.py`.
- Verified `4f09838263`/`80036b54b16ad72223fd1d3c9f33137bfe7a77ff` `BoostState._expire_one` `held_to_length` check via `tests/block_duty.py` (`287/287`), `batch_b_survivor_checks()` via `tests/config_flow_steps.py` (`1295/1295`), and `unsettled_row_self_check()` via `tests/structure.py` (`25/25`).

Note: stacked-base: PR #4958 r4 sits on unmerged PR #4952 (`f4c07fb250762703b5b09394260e68f88b897045`), so `origin/main..HEAD` carries 39 `custom_components/` files identical to `b1664ef07e..f4c07fb250762703b5b09394260e68f88b897045` (0 added by PR #4958) and `mutation_table.py --scope changed --base 5420958c86d800d4ef5b41aba8d931f875e7c0d2 --max 0` exits 1 (531 vs 247, 529 added by `#4952`, 0 outside `#4952`). Against stack base `f4c07fb250762703b5b09394260e68f88b897045`, `mutation_table.py` exits 0 (`MUTATION TABLE PASSED (empty pool)`). Land `#4952` first or rebase after `#4952` merges.
Note: closure-check-subcommand: `tests/closure.py check` requires `--in-dir <recorded-dir>` and cannot run without a recorded closure directory; verified `closure.py no-copies` (rc=0) and `closure.py selftest` (137/137 pass).
Note: ci-scope-remaining: full runs of `features_dhw.py`, `features_model.py`, `features_plan.py`, `features_actuation.py`, `features_cycle.py`, `features_surface.py`, and `open_meteo.py` remain for dedicated CI; `features_inputs.py` passed `402/402` at `0d75f319a4`.
