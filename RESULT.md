# Mutation Run Result — `r12-brc-pins6-5`

## 1. Exact Command Run and Merge Base `N`
- Target ref: `refs/heads/handoff-wip/r12-brc-pins6`
- Target commit: `e2ef6764e8e1b008fd6540c37a1f30e976b0f7f2`
- Merge base `N`: `a5b4956115a9a399e00bf0a157b2f22779569653`
- Shard: `5/6`
- Exact command:
  `PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /home/antigravity/.local/state/hpo/venv-ci/bin/python tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 5/6 > /tmp/pins6-5.log 2>&1`

## 2. Exact Unpiped `rc`
- `rc = 0` (`baseline_refusal` for `--scope changed` returns `0` via `verdicts.stop` at `tests/mutation_table.py:4333,5010-5011` on `MUTATION TABLE INCONCLUSIVE`; note the initial `run_command` wrapper exited `-1` at the 10-minute ceiling while PID `638686` continued running cleanly to completion and cleaned up `/tmp/mutation-table-7onkg_39`).

## 3. Last 30 Lines of `/tmp/pins6-5.log` (Unshortened)
```
  tests/entities.py: baseline and null control deferred until a mutant run of it is red
  tests/features.py: baseline and null control deferred until a mutant run of it is red
  tests/features_actuation.py: baseline and null control deferred until a mutant run of it is red
  tests/features_cycle.py: baseline and null control deferred until a mutant run of it is red
  tests/features_dhw.py: baseline and null control deferred until a mutant run of it is red
  tests/features_inputs.py: baseline and null control deferred until a mutant run of it is red
  tests/features_model.py: baseline and null control deferred until a mutant run of it is red
  tests/features_plan.py: baseline and null control deferred until a mutant run of it is red
  tests/features_surface.py: baseline and null control deferred until a mutant run of it is red
  tests/finite_boundary.py: baseline and null control deferred until a mutant run of it is red
  tests/guard_pins.py: baseline and null control deferred until a mutant run of it is red
  tests/manual_plan.py: baseline and null control deferred until a mutant run of it is red
  tests/optimality.py: baseline and null control deferred until a mutant run of it is red
  tests/plan_view.py: baseline and null control deferred until a mutant run of it is red
  tests/setup_check.py: baseline and null control deferred until a mutant run of it is red
  tests/solar_alignment.py: baseline and null control deferred until a mutant run of it is red
  tests/structure.py: baseline and null control deferred until a mutant run of it is red
  tests/validate.py: baseline and null control deferred until a mutant run of it is red
  tests/wood_advisor.py: baseline and null control deferred until a mutant run of it is red
  baseline tests/env_drift.py: rc=0 failed=0 836s
  null control custom_components/heatpump_optimizer/comfort_band.py:82 NULL_COMMENT survived every driver
  baseline tests/config_flow_steps.py: rc=0 failed=0 339s
  null control custom_components/heatpump_optimizer/comfort_band.py:82 NULL_COMMENT survived tests/config_flow_steps.py
  baseline tests/guard_pins.py: rc=0 failed=0 159s
  null control custom_components/heatpump_optimizer/comfort_band.py:82 NULL_COMMENT survived tests/guard_pins.py
  baseline tests/structure.py: rc=1 failed=1 254s

MUTATION TABLE INCONCLUSIVE
  - the baseline is already red in tests/structure.py, so no mutant's verdict means anything. Fix the suite first. A script the scoped gate also selected carries this red on `fast`; one it scoped out does not, and is covered by the forced `full` run on `main` rather than by any check on this pull request.
      tests/structure.py: module_excess_loc 16696 > 16693 (+3)
```

## 4. Counts
- Shard pool size: `29` of `170` new unpinned site(s) (`PIN SHARD 5/6 -- 29 of 170 site(s), split by anchor`)
- Sites driven to completion: `0` (run stopped with `MUTATION TABLE INCONCLUSIVE` when `tests/structure.py` baseline failed `module_excess_loc 16696 > 16693 (+3)`, before `pin_results` or `write_budgets` ran; no files written under `tests/mutation_ledger/`)
- Killed: `0` (pool empty / aborted inconclusive before results)
- Surviving: `0` (pool empty / aborted inconclusive before results)
- Not run (final `pin_results` list): empty (`0` reported because `main()` returned early on `verdicts.stop`)

## 5. Survivors and Sites Not Run
- **Survivors**: None (run halted with `MUTATION TABLE INCONCLUSIVE` on `tests/structure.py` baseline failure `module_excess_loc 16696 > 16693 (+3)`).
- **Sites not run**: None reported in `pin_results` (run halted early on `MUTATION TABLE INCONCLUSIVE`; all 29 shard 5/6 sites remain unpinned).

## 6. Scripts Not Run
- Excluded by `DRIVER_EXCLUSIONS` (3): `tests/card.mjs`, `tests/card_drift.mjs`, `tests/golden.py`
- Skipped by `drivable()` (1): `tests/typing_ruler.py` (`HPO_TYPING_PYTHON is unset, so it checks no mutant`)
- Recorded closures not reaching shard 5/6 sites (6): `tests/arch_score.py`, `tests/frontend.py`, `tests/ha_contract.py`, `tests/layout.py`, `tests/md_tables.mjs`, `tests/open_meteo.py`
- Deferred/lazy drivers in play whose baseline was never run before `MUTATION TABLE INCONCLUSIVE` (31 of 35 drivers in play; baselines ran only for `tests/env_drift.py`, `tests/config_flow_steps.py`, `tests/guard_pins.py`, and `tests/structure.py`): `tests/arch_score_head.py`, `tests/assistant.py`, `tests/backtest.py`, `tests/block_duty.py`, `tests/boost_drift_replay.py`, `tests/boost_duration.py`, `tests/class_ratchet.py`, `tests/cycle_lane.py`, `tests/debug_collect.py`, `tests/deployment_shape.py`, `tests/doc_claims.py`, `tests/edge.py`, `tests/entities.py`, `tests/features.py`, `tests/features_actuation.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`, `tests/finite_boundary.py`, `tests/harness_headers.py`, `tests/manual_plan.py`, `tests/optimality.py`, `tests/plan_view.py`, `tests/setup_check.py`, `tests/solar_alignment.py`, `tests/stress.py`, `tests/validate.py`, `tests/wood_advisor.py`
