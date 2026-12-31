INCOMPLETE

## 1. Exact Command and Merge Base
- Target commit: `e2ef6764e8e1b008fd6540c37a1f30e976b0f7f2`
- Merge base `N`: `a5b4956115a9a399e00bf0a157b2f22779569653`
- Exact command:
  `PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /home/antigravity/.local/state/hpo/venv-ci/bin/python tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 5/6 > /tmp/pins6-5.log 2>&1`

## 2. Status (checkpoint at 2026-12-31T00:01Z)
- Process PID 638686 is still draining one remaining worker (`tests/entities.py` on w3, started 23:00Z, 27m51s CPU so far) after `MUTATION TABLE INCONCLUSIVE` (`baseline tests/structure.py: rc=1 failed=1 254s`).
- `rc`: pending exit of PID 638686 (expected 0 per `baseline_refusal` for `--scope changed`).

## 3. Last 30 Lines of `/tmp/pins6-5.log`
```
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
