Fix review: blocked f4c07fb250762703b5b09394260e68f88b897045 code-defect: tests/features_plan.py:11386 (_cbs_big, 1000 L combi store) still breaches DHW on SkylakeX (198.0519) and Nehalem (130.1505) and at sign=-1 on all four kernels (163.24-163.32); claimed_drift.txt claims byte-identical dhw_cold_tank while omitting 32-leaf drifted start_below_band on SkylakeX; h9_batch_cost_loop.py double-counts LS._evaluate under H9_HORIZON=12 (1.61448 calls/grad)

bus-nonce: ad04af28
Round: 9f (over 4; re-cut is owed per fix-review.md)
PR: #4952
Base: b1664ef07e3fa44f15db86339a46a1a063e71bfd
Reviewed-Head: f4c07fb250762703b5b09394260e68f88b897045
GitHub-PR-Head: 70ea1cfeb42c6e1dd3fb60d1da5bbc5dac3db7b6

## Blocking findings

1. **code-defect — `tests/features_plan.py:11386` (`_cbs_big`, 1000 L combi store) unresolved on `SkylakeX` and `Nehalem`.**
   - `f4c07fb250` did not touch `tests/features_plan.py`, `optimizer.py`, or `dhw_charges.py`.
   - Prior CI `70ea1cfeb4` `fast (3.14, 2/4)` failed: `FAIL nor is a 1000 L store, for which no round lowers a ceiling: 43.4 at 29.8 SEK  [(41.1458059854637, 27.56994416532875)]`.
   - Independent multi-kernel reproduction at `f4c07fb250762703b5b09394260e68f88b897045` (`ev/cbs_big_kernels.txt`):
     - `Haswell`: `sign=1` `ok=True late=0.000000 obj=41.144972152583 cost=27.578206268592 dhw_breach=0.0`; `sign=-1` `ok=False obj=41.085025683539 cost=27.511932391142 dhw_breach=163.3213912657716`
     - `SkylakeX`: `sign=1` `ok=False late=0.000000 obj=41.145805985464 cost=27.569944165329 dhw_breach=198.0519374347267` (matches CI `70ea1cfeb4` digits); `sign=-1` `ok=False obj=41.085053352737 cost=27.511965822606 dhw_breach=163.24911734129088`
     - `Sandybridge`: `sign=1` `ok=True late=0.000000 obj=41.063310631727 cost=27.494956872634 dhw_breach=0.0`; `sign=-1` `ok=False obj=41.085051403626 cost=27.511959746591 dhw_breach=163.3008795284674`
     - `Nehalem`: `sign=1` `ok=False late=0.000000 obj=41.014621128184 cost=27.444172921516 dhw_breach=130.15047714125316`; `sign=-1` `ok=False obj=41.085073746700 cost=27.511987268136 dhw_breach=163.23592793423103`

2. **claims — `tests/golden/claimed_drift.txt` wrong fixture set on `SkylakeX`.**
   - `f4c07fb250` added `away_setback`, `capacity_tariff`, `cool_rainy_summer`, `dhw_cold_tank`, `horizon_48h`, `mild_windy_rain`.
   - Independent `golden.capture` diff (`b1664ef07e3fa44f15db86339a46a1a063e71bfd` vs `f4c07fb250762703b5b09394260e68f88b897045`, `ev/env_drift_7scenarios_kernels.txt`):
     - `Haswell`: `away_setback` (200), `capacity_tariff` (581 leaves: `compressor_starts: 5 -> 9`, `deferred_energy_cost: 27.016509 -> 34.245745`, not `~1e-6 K` rounding), `cool_rainy_summer` (2), `dhw_cold_tank` (2), `horizon_48h` (347), `mild_windy_rain` (10), `start_below_band` (0, byte-identical).
     - `SkylakeX` (matches CI `70ea1cfeb4` `fast (3.14, 4/4)` leaf counts exactly): `away_setback` (177), `capacity_tariff` (15), `cool_rainy_summer` (149), `dhw_cold_tank` (**0, byte-identical**), `horizon_48h` (526), `mild_windy_rain` (9), `start_below_band` (**32, unclaimed**).
   - On `SkylakeX`, `env_drift.py --all b1664ef07e3fa44f15db86339a46a1a063e71bfd` refuses both unclaimed `start_below_band` and stale claimed `dhw_cold_tank`.

3. **harness — `dev/audit/rounds/round4/D9/h9_batch_cost_loop.py` double-counts under `H9_HORIZON=12`.**
   - At `H9_HORIZON=24` (`len(bounds)=96 >= 64`, `run_sequentially`), `h9_batch_cost_loop.py` passes (`cost_terms_batch_calls_per_gradient=1`, `batch_rows_per_gradient=97`, `null_control_batched_calls_per_gradient_delta=0`, `ev/h9_batch_cost_loop.txt`).
   - Under its own header's `H9_HORIZON=12` perturbation (`len(bounds)=48 < 64`, `run_in_order`), `batch_rows_per_gradient=49` drops as specified, but `cost_terms_batch_calls_per_gradient=1.61448` (`flat_NULL=1.62521`, delta `0.010732`, `ev/h9_horizon12.txt`).
   - Cause: line 213 hooks `LS._evaluate` (`S["shared"] += len(lanes) - 1`), whereas `lockstep._evaluate` chunks at `MAX_BATCH_ROWS=97` (`49 + 49 = 98 > 97` splits 2 lanes into 2 `_evaluate_chunk` calls, double-counting alongside `S["ctb_calls"]`). Hook `LS._evaluate_chunk` instead of `LS._evaluate` and gate `S["shared"]` on `S["in_min"] > 0` for symmetry with `ctb_calls`/`batch_calls`/`batch_rows`.

## Verification results at `f4c07fb250762703b5b09394260e68f88b897045`

- `node tools/policy/brief_lint.mjs`: `EXIT=0` (`ev/brief_lint.txt`). Carry fold of `carry-{4451,4590,4658}.json` into `dev/programme/rosters/wave-r12-groups.json` (`R12-SEAM-solver-objective` `carry`) verified complete for `control`, `remeasure`, `brief`, `stage`, `from`, `effect`.
- `PYTHONPATH=tests/hastub python3 tests/validate.py`: `NO ISSUES`, `EXIT=0` (`ev/validate.txt`). Uses `thermal_model.channel_heating_steps`.
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=27 controls_run=25 void=1 failed=0`, `EXIT=0` (`ev/class_ratchet.txt`). `N-swallowed-failure` `52 <= 53`; `lockstep.ranked_starts` catches `(ValueError, ArithmeticError, RuntimeError)` with DEBUG logging and propagates `TypeError` (`ev/targeted_checks.txt`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, `EXIT=0` (`ev/structure.txt`). All budget deltas are downward or flat (`coverage_budgets.json` `pragmas` `10->9`, `features_frozen_budgets.json` `lines` `105525->105459`, `structure_budgets.json` `class_excess_loc` `15335->15233`, `in_function_copies` `2->0`, `max_class_loc` `6558->6552`, `methods_over_150` `11->10`, `methods_over_200` `6->5`, `module_excess_loc` `19661->19627`).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 668 GUARD PIN CHECKS PASSED`, `EXIT=0` (`ev/guard_pins.txt`).
- `python3 tests/closure.py no-copies`: `CLOSURE_RC=0` (`ev/closure_no_copies.txt`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`, `FREEZE_RC=0` (`ev/features_freeze.txt`).
- `python3 -I tools/audit/archscore/gate.py --base b1664ef07e3fa44f15db86339a46a1a063e71bfd --head f4c07fb250762703b5b09394260e68f88b897045 --body <pr-body>`: `PASS: dS +3.7071 IMPROVES, no gate metric rose` (`duplication_copies 3 -> 2 +3.7054`, `coord_footprint 2485 -> 2482 +0.0017`), `ARCH_RC=0` (`ev/archscore_gate.txt`).
- `valve_store.py:303` `GUARD_OFF` mutant: `[('GUARD_OFF', 'elif False:')]`, `syntax_errors: []` (`ev/targeted_checks.txt`).
- `mutation_table` unpinned count: `inventory: 12212 unpinned: 774 max_unpinned_sites: 779` (`ev/targeted_checks.txt`), clearing `entities.py` total cap (`810 -> 774 <= 779`).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only b1664ef07e3fa44f15db86339a46a1a063e71bfd`: `claims hygiene: b1664ef07e3fa44f15db86339a46a1a063e71bfd ok` (`rc=0`).
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: `13 of 119 HARNESS HEADER CHECKS FAILED` (`ev/harness_headers.txt`), all 13 from `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` hitting its 900s wall limit (`cpu=253.7s` vs `240s` headroom) under host `load1=19.78-23.16`; `sysid_estimator_frontier.py` passed on CI `70ea1cfeb4`. All 5 `h9_batch_cost_loop.py` checks passed (`cpu=18.0s of the 60s bound`).
- `tests/stress.py`: non-sweep `plant_axes` passed (`54 plants, unsampled=[]`); full sweep skipped (CI `fast 4/4` also skipped `tests/stress.py` per `#3885/P807`).
- `env_drift.py --all`: full baseline capture exceeded single-command wall limit under host load; replaced with `--claims-only` plus exact 7-scenario `Haswell`/`SkylakeX` differential (`ev/env_drift_7scenarios_kernels.txt`).
- `VERSION` (`11.3.2`), `manifest.json`, `RELEASE_NOTES.md`: untouched.
- `git merge-tree --write-tree origin/main HEAD`: `7c3bbfcc4f26035078b14d7a1968cccece5cbe98` (`rc=0`, clean).
- `ref_privacy.py --check` (`0 refused`) and `tmp_paths.py --check` (`0 refused, 0 stale allow entries`).

## Notes

Note: mutation-ratchet: `unpinned=774` clears `max_unpinned_sites=779` but remains above ratchet base `247` at `b1664ef07e3fa44f15db86339a46a1a063e71bfd` (`tests / mutation` refused on `70ea1cfeb4`; `mutation-autofix` exited `skip-measure-failed` because `fast` failed). Re-run `mutation-autofix` or pin/triage remaining diff-added sites once `fast` is green.
Note: head-drift: GitHub PR #4952 `headRefOid` is `70ea1cfeb42c6e1dd3fb60d1da5bbc5dac3db7b6` (`r9e`); reviewed handoff tip is `f4c07fb250762703b5b09394260e68f88b897045` (`origin/handoff/r12-pr4952-r9f`). PR body `## Head` still names `70ea1cfeb42c6e1dd3fb60d1da5bbc5dac3db7b6` / `53935ca5675f`.
Note: carry-missing: PR body `## Forward-carry` lists two `dismissed:` entries (`R12-CLASS-CLOSE-PRODUCT`, `R12-ONE-ENGINE-CPU`).
Note: main-red: `origin/main` at `b1664ef07e3fa44f15db86339a46a1a063e71bfd` has 0 failed/cancelled GitHub check-runs.
Note: env-noise: local `harness_headers.py` ran under host `load1=19.78-23.16`, causing wall-limit timeout in untouched `sysid_estimator_frontier.py`.
Note: queue-status: `dispatch/agy-cloud-queue` status JSON left for the dispatcher; only `refs/heads/probe/rev-4952-ad04af28` is pushed.

RESULT pr=4952
RESULT head=f4c07fb250762703b5b09394260e68f88b897045
RESULT base=b1664ef07e3fa44f15db86339a46a1a063e71bfd
RESULT verdict=blocked
RESULT block_class=code-defect
RESULT cbs_big_skylakex_dhw_breach=198.0519374347267
RESULT cbs_big_nehalem_dhw_breach=130.15047714125316
RESULT cbs_big_haswell_sign_neg_dhw_breach=163.3213912657716
RESULT env_drift_skylakex_unclaimed=start_below_band:32
RESULT env_drift_skylakex_stale_claim=dhw_cold_tank:0
RESULT h9_horizon12_calls_per_grad=1.61448
RESULT unpinned_sites=774
RESULT max_unpinned_sites=779
RESULT ratchet_base_unpinned=247
RESULT brief_lint_rc=0
RESULT validate_rc=0
RESULT class_ratchet_rc=0
RESULT structure_rc=0
RESULT guard_pins_rc=0
RESULT closure_no_copies_rc=0
RESULT features_freeze_rc=0
RESULT archscore_gate_rc=0
RESULT h9_horizon24_rc=0
RESULT ref_privacy_rc=0
RESULT tmp_paths_rc=0
