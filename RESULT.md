# ciproxy-batchd1-c2353cc2-drift: job 1 of 2 (env_drift and closures)

head=c2353cc21053db34a456fa4aae9bddfebd1f3376
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee (checked out as refs/remotes/origin/main)

## Planned commands
- (1) `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 88b4b39842505cf7c2b084d1c38ee3a5de9623ee`: rc=0 (ran)
- (2) `./tests/derive_closures.sh --scripts-from F --record-only --out-dir D` (F = 24 changed top-level tests/*.py, see logs/scripts-from.txt): rc=0 (ran)
- (2) `python3 tests/closure.py check --in-dir D --partial`: rc=1 (ran)

## Findings first
- env_drift --all: NO UNCLAIMED DRIFT (57 scenarios) and NO STALE FIXTURE (57 fixtures). The six coord_* captures (coord_all_features, coord_dhw, coord_grid_fee, coord_minimal, coord_pv_forecast_sensor, coord_two_zone) move exactly by `schedule`, `dhw_schedule` and `horizon` (3 leaves each), as expected. config_flow moves by 23 leaves on the setup and options pages, as expected. No solver fixture moved.
- env_drift reports 56 fixtures with 35887 leaves differing from the committed files in value alone. This is report-only by the script's own design (machine-sensitive floats on this box's BLAS), not a failure.
- Closure check: VERDICT FAIL on UNDER-SCOPED, see below. The recordings are published in logs/closures/ and were not merged into tests/closures.json (--record-only). No claim file was written.

## Commands and rc
    env_drift_all rc=0 seconds=425
    derive_closures rc=0 seconds=3313
    closure_check rc=1 seconds=3314

## FAIL lines (closure_check)
    | UNDER-SCOPED: tests/features_surface.py really reads 2 file(s) the committed closure does not list:
    |     custom_components/heatpump_optimizer/services.yaml
    |     tests/hastub/homeassistant/components/climate.py
    | UNDER-SCOPED: tests/harness.py has no committed closure
    | UNDER-SCOPED: tests/nightly_ha.py has no committed closure
    | UNDER-SCOPED: tests/plants.py has no committed closure
    | UNDER-SCOPED: tests/replay.py has no committed closure
    | 5 closure(s) are stale. Re-derive the named script:

## Notes on the recording
- derive_closures: tests/nightly_ha.py recorded exit 1 and tests/replay.py recorded exit 1 (logs/derive.log). Both are recorded as they ran, not as passes.
- The closure check's own note: a full derive_closures.sh off Linux replaces node-lane recordings; --single cannot shrink them.

## Full logs
logs/env_drift_all.log, logs/derive.log, logs/closure_check.log, logs/scripts-from.txt, logs/closures/ (24 scripts, .out and .json each), logs/step1.rc, logs/step2.rc. Host paths replaced with <box>/<repo>.

VERDICT: FAIL (closure_check rc=1: UNDER-SCOPED closures for tests/features_surface.py, harness.py, nightly_ha.py, plants.py, replay.py; the reason named above)
