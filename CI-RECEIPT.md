# CI-Proxy Receipt

Status: FAIL
Job: r12-ciproxy-slowdev-503fab53
Target-Ref: origin/handoff/r12-slow-device-over-4962r7
Target-SHA: 503fab534bdaa337eaddc4c062f84d6242e5fbf6
Base-SHA: 6a3307b06d20177c95cf5ee696b3785927d406d4
Timestamp-UTC: 2026-12-29T15:39:58Z
Mode: MODE: SCOPED -- 42 script(s) run, 2 scoped out.

## Command Exit Codes

| Command | Exit Code | Notes |
|---|---|---|
| `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=6a3307b06d20177c95cf5ee696b3785927d406d4 ./tests/run.sh` | 1 | 11 test script(s) failed; 2 scoped out (`tests/ha_contract.py`, `tests/layout.py` ran via run_always) |
| `python3 tests/entities.py` | 1 | 12 of 3492 entity checks failed |
| `python3 tests/structure.py` | 0 | STRUCTURE RATCHET PASSED |
| `python3 tests/closure.py no-copies` | 0 | no test file defines a symbol production also defines |
| `node tools/policy/policy_lint.mjs && node tools/policy/brief_lint.mjs` | 0 | 0 errors across 58 policy files; brief_lint 0 errors |

## Failure Summaries

### `./tests/run.sh` (11 failed)
- `tests/closure.py selftest`: 1 of 137 closure shrink pins failed (`tests/closures.json` entry ordering in `closures` and `inert_reads`).
- `tests/features.py`: exited 1 (`AttributeError: type object 'HeatPumpOptimizerCoordinator' has no attribute '_clear_additive_learners'`).
- `tests/features_plan.py`: exited 1 (`AttributeError: module 'heatpump_optimizer.coordinator' has no attribute '_warm_seeded'`).
- `tests/env_drift.py --all 6a3307b06d20177c95cf5ee696b3785927d406d4`: exited 1 (6 unclaimed drifts vs `6a3307b06d20177c95cf5ee696b3785927d406d4`: `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_pv_forecast_sensor`, `coord_two_zone`).
- `tests/features_model.py`: exited 1 (`TypeError: cannot unpack non-iterable int object`).
- `tests/features_actuation.py`: exited 1 (`AttributeError: module 'heatpump_optimizer.coordinator' does not have the attribute '_store_admitted'`).
- `tests/features_cycle.py`: exited 1 (`FAIL order` and `KeyError: 'prices'`).
- `tests/entities.py`: 12 of 3492 entity checks failed.
- `tests/cycle_lane.py`: 1 of 30 checks failed (`winter/1z/dhw solves=2 record=1 limit=1`).
- `tests/stress.py`: 1 of 140 stress checks failed (traced memory peaks 2.8-2.9 MiB vs recorded 1.8 MiB across 13 scenarios).
- `tests/harness_headers.py`: 4 of 120 harness header checks failed (`round4/D6/claims.py` header mismatch and dirty `claims.json`/`claims.md`; `round4/D7/sysid_estimator_frontier.py` CPU 306.2s vs 240s bound).

### `python3 tests/entities.py` (12 of 3492 failed)
- `hb:positive_control` failures (`sampler rc=0 names it: False` on 600 ms spin).
- Scoped diff gate check (`and is accepted when it does`).
- Pragma cap slack / NaN floor checks (`cap=9 measured=8`, `and main() runs it before comparing anything`).
- `EG-B3` payload checks (2 failures: unresolved merge sources and declared-not-published keys).
- `R11 N-confounded-learner barrier` and controls (3 failures: unlisted/stale seams and guard/sink/reroute/seedless controls).
- `ThermalLearning` ownership check (references in `coordinator.py` and `emitter_evidence.py`).
