# Mutation Pinning Report — PR #4962 (`r12-post1500-w3-pin-4962-r6`)

## References & SHAs

- **Job ID**: `r12-post1500-w3-pin-4962-r6`
- **Source ref**: `refs/heads/handoff/r12-pr4962-r6-on-4951r6` (`894dc159440a3e3e5dc0619c6f956c64f0486b31`)
- **Base ref**: `origin/handoff/r12-pr4951-r6` (`20a4e5807b26aacdbe84e02dd8e2031420b1996e`)
- **Pushed code ref**: `refs/heads/handoff/r12-pr4962-r6-pinned` (`894dc159440a3e3e5dc0619c6f956c64f0486b31`)
- **Common merge-base with `origin/main`**: `2386678fec1195e252a556ede50afa058df8235b`
- **New ledger commits added**: `0` (PR #4962 adds `0` new unpinned sites over `origin/handoff/r12-pr4951-r6`; its diff over `20a4e5807b` already contains 59 added, 8 deleted, and 2 renamed `tests/mutation_ledger/killed_by/**/*.json` files)

## Inventory & Anchor Comparison (`HEAD` vs `origin/handoff/r12-pr4951-r6`)

- **Total candidate sites**: `12528`
- **Unpinned sites at HEAD (`894dc15944`)**: `805` (`743` unique content anchors)
- **Unpinned sites at base (`20a4e5807b`)**: `805` (`743` unique content anchors)
- **Anchor set symmetric difference (`HEAD` vs `20a4e5807b`)**: `0` only in HEAD, `0` only in base
- **`added_unpinned` vs `20a4e5807b`**: `0`
- **`new_unpinned` vs `20a4e5807b`**: `0`
- **Committed `max_unpinned_sites`**: `779` (exceeded by `26` inherited sites from `20a4e5807b`)
- **Production files modified in `20a4e5807b...894dc15944` (`9` files)**:
  - `custom_components/heatpump_optimizer/__init__.py`: `2` unpinned (`2` at base)
  - `custom_components/heatpump_optimizer/away.py`: `27` unpinned (`27` at base)
  - `custom_components/heatpump_optimizer/circulation.py`: `0` unpinned (`0` at base)
  - `custom_components/heatpump_optimizer/coordinator.py`: `4` unpinned (`4` at base)
  - `custom_components/heatpump_optimizer/entry_config.py`: `0` unpinned (`0` at base)
  - `custom_components/heatpump_optimizer/learning_freeze.py`: `0` unpinned (`0` at base)
  - `custom_components/heatpump_optimizer/off_restore.py`: `0` unpinned (`0` at base)
  - `custom_components/heatpump_optimizer/pump_schedule.py`: `12` unpinned (`12` at base)
  - `custom_components/heatpump_optimizer/rooms.py`: `11` unpinned (`11` at base)

## Stage A (Fast Drivers, `--jobs 2`, excluding `tests/env_drift.py`)

Command:
```text
TMPDIR=/var/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub \
python3 tests/mutation_table.py --base origin/handoff/r12-pr4951-r6 --pin-killed --jobs 2 \
  --scripts tests/structure.py,tests/validate.py,tests/guard_pins.py,tests/finite_boundary.py,tests/solar_alignment.py,tests/block_duty.py,tests/boost_duration.py,tests/boost_drift_replay.py,tests/cycle_lane.py,tests/manual_plan.py,tests/plan_view.py,tests/wood_advisor.py,tests/assistant.py,tests/debug_collect.py,tests/deployment_shape.py,tests/config_flow_steps.py,tests/features_inputs.py,tests/features_cycle.py,tests/features_dhw.py,tests/features_actuation.py,tests/features_surface.py
```

Result:
- **Exit code**: `0`
- **Sites driven**: `0`
- **Sites killed / pinned**: `0`
- Output:
```text
  805 unpinned site(s) of 12528 candidate sites, 805 at the ratchet base 20a4e5807b26aacdbe84e02dd8e2031420b1996e; the ledger agrees with the deterministic inventory
MUTATION TABLE -- scope changed: 9 production file(s) whose code this diff adds or modifies
pin drivers: 21 of 21 recorded closures (scope changed: the scoped gate's selection; --scope full drives every closure)
PIN KILLED -- 0 new unpinned site(s) against 20a4e5807b26aacdbe84e02dd8e2031420b1996e to drive

PIN KILLED: nothing to pin
```

## Stage B (Remaining Drivers, `--jobs 2`, excluding `tests/env_drift.py`)

Command:
```text
TMPDIR=/var/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub \
python3 tests/mutation_table.py --base origin/handoff/r12-pr4951-r6 --pin-killed --jobs 2 \
  --scripts tests/features.py,tests/features_model.py,tests/features_plan.py,tests/optimality.py,tests/stress.py,tests/doc_claims.py,tests/entities.py
```

Result:
- **Exit code**: `0`
- **Sites driven**: `0`
- **Sites killed / pinned**: `0`
- Output:
```text
  805 unpinned site(s) of 12528 candidate sites, 805 at the ratchet base 20a4e5807b26aacdbe84e02dd8e2031420b1996e; the ledger agrees with the deterministic inventory
MUTATION TABLE -- scope changed: 9 production file(s) whose code this diff adds or modifies
pin drivers: 7 of 7 recorded closures (scope changed: the scoped gate's selection; --scope full drives every closure)
PIN KILLED -- 0 new unpinned site(s) against 20a4e5807b26aacdbe84e02dd8e2031420b1996e to drive

PIN KILLED: nothing to pin
```

## Verification (`--scope changed --base origin/handoff/r12-pr4951-r6 --max 0`)

Command:
```text
TMPDIR=/var/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub \
python3 tests/mutation_table.py --scope changed --base origin/handoff/r12-pr4951-r6 --max 0
```

Result:
- **Exit code**: `1`
- Output:
```text
MUTATION TABLE REFUSED -- 805 unpinned site(s) against max_unpinned_sites=779: pin or triage the excess
```

### Diagnosis of Remaining Unpinned Sites

All schema, layout, completeness, and diff-ratchet checks passed (`805` vs `805` at ratchet base `20a4e5807b26aacdbe84e02dd8e2031420b1996e`; `0` added unpinned sites by PR #4962). The `--max 0` refusal is strictly `total_cap_refusal` (`805 > max_unpinned_sites=779`) inherited verbatim from `origin/handoff/r12-pr4951-r6` (`20a4e5807b`).

Relative to the common `origin/main` merge-base `2386678fec1195e252a556ede50afa058df8235b` (`247` unpinned sites), the `565` new unpinned sites (`564` content-added) present in `origin/handoff/r12-pr4951-r6` break down by operator as:
- `GUARD_OFF`: 175
- `RETURN_DEL`: 150
- `CLAMP_DROP`: 102
- `CMP_BOUND`: 82
- `BOOLOP`: 46
- `CONST`: 10

And by file (all inherited from `20a4e5807b`):
- `custom_components/heatpump_optimizer/optimizer.py`: 165
- `custom_components/heatpump_optimizer/zone_solver.py`: 88
- `custom_components/heatpump_optimizer/thermal_model.py`: 69
- `custom_components/heatpump_optimizer/dhw_charges.py`: 37
- `custom_components/heatpump_optimizer/lockstep.py`: 29
- `custom_components/heatpump_optimizer/tariff.py`: 28
- `custom_components/heatpump_optimizer/dhw_planner.py`: 27
- `custom_components/heatpump_optimizer/valve_store.py`: 24
- `custom_components/heatpump_optimizer/early_cutoff.py`: 14
- `custom_components/heatpump_optimizer/room_source.py`: 13
- `custom_components/heatpump_optimizer/rooms.py`: 11
- `custom_components/heatpump_optimizer/slot_drivers.py`: 8
- `custom_components/heatpump_optimizer/published_plan.py`: 7
- `custom_components/heatpump_optimizer/pump_schedule.py`: 6
- `custom_components/heatpump_optimizer/cop_law.py`: 5
- `custom_components/heatpump_optimizer/mixing_valve.py`: 5
- `custom_components/heatpump_optimizer/batchmath.py`: 4
- `custom_components/heatpump_optimizer/coordinator.py`: 4
- `custom_components/heatpump_optimizer/away.py`: 3
- `custom_components/heatpump_optimizer/comfort_floor.py`: 3
- `custom_components/heatpump_optimizer/heat_price.py`: 3
- `custom_components/heatpump_optimizer/zone_physics.py`: 3
- `custom_components/heatpump_optimizer/inputs.py`: 2
- `custom_components/heatpump_optimizer/manual_plan.py`: 2
- `custom_components/heatpump_optimizer/plan_rows.py`: 2
- `custom_components/heatpump_optimizer/fd_gradient.py`: 1
- `custom_components/heatpump_optimizer/ledger.py`: 1
- `custom_components/heatpump_optimizer/price_tiles.py`: 1

Once `origin/handoff/r12-pr4951-r6` is pinned below `779` and merged into PR #4962, `--scope changed --max 0` will pass with `0` PR #4962 unpinned additions.
