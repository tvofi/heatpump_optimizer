INCOMPLETE

## 1. Command and Merge Base
- Merge base `N`: `a5b4956115a9a399e00bf0a157b2f22779569653`
- Target commit: `e2ef6764e8e1b008fd6540c37a1f30e976b0f7f2`
- Shard: `1/6`
- Command:
```bash
PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 1/6
```

## 2. Return Code (`rc`)
- Still running at 20-minute checkpoint (no final `rc` yet).

## 3. Last 30 Lines of Log
```
  tests/deployment_shape.py: baseline and null control deferred until a mutant run of it is red
  tests/doc_claims.py: baseline and null control deferred until a mutant run of it is red
  tests/edge.py: baseline and null control deferred until a mutant run of it is red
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
  tests/typing_ruler.py: baseline and null control deferred until a mutant run of it is red
  tests/validate.py: baseline and null control deferred until a mutant run of it is red
  tests/wood_advisor.py: baseline and null control deferred until a mutant run of it is red
  baseline tests/env_drift.py: rc=0 failed=0 881s
  null control custom_components/heatpump_optimizer/comfort_band.py:82 NULL_COMMENT survived every driver
```

## 4. Counts
- Pending completion (28 new unpinned site(s) queued in shard 1/6; baseline and null control passed, mutant drive in progress).

## 5. Survivors and Sites Not Run
- Pending completion.
