Fix review: merge 30d0087e96687ff166195f9469247dd4269b5ce1
pending-ci: gate

Round: 2 (re-review after per-round null fixture perturbation in `30d0087e96`).
Diff vs merge base `959b258ff49d51b2a8e3d45f9c74910b8077b85f`: 5 files, +485 lines (`.github/workflows/governance.yml`, `tests/closures.json`, `tests/entities.py`, `tools/ci/selftest_closures.json`, `tools/replay/release_speed.py`). `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, budget files, and `tests/golden/` are untouched. `git merge-tree --write-tree refs/remotes/origin/main 30d0087e96687ff166195f9469247dd4269b5ce1` exited 0 (`LEDGER-MERGE: resolved tests/closures.json`, 751 entries).

## Checks run at `30d0087e96687ff166195f9469247dd4269b5ce1`

- `python3 -I tools/replay/release_speed.py --self-test` -> `release_speed self-test: 13 passed, 0 failed` (rc 0)
- `python3 -I tools/replay/release_speed.py HEAD HEAD --fixture tests/replay/synthetic-dhw-only.json --plant 1.5` -> `old` `4927.1 [4829.1..5055.4]` (ref `72.22`), `new` `7270.6 [7217.4..7701.6]` (ref `73.35`), `null` `4966.9 [4886.9..5045.1]` (ref `73.94`), `evals 48 in 48 solves`, null perturbations `[dhw_tank_volume+1e-10]`, `[dhw_tank_volume-1e-10]`, `[dhw_tank_volume+2e-10]`; `new/old time over reference 1.481 (null up to 1.019); evals 1.0000 (null up to 1.0000) -> RED` (rc 1)
- `python3 -I tools/replay/release_speed.py HEAD HEAD --fixture tests/replay/synthetic-dhw-only.json --plant 1.0` -> `old` `4934.1 [4824.5..5098.2]` (ref `71.57`), `new` `4829.8 [4699.1..5000.8]` (ref `74.34`), `null` `4867.4 [4812.1..4922.7]` (ref `71.33`), `evals 48 in 48 solves`; `new/old time over reference 0.915 (null up to 1.043); evals 1.0000 (null up to 1.0000) -> green` (rc 0)
- `perturb_doc` / `perturb_fixture`: verified per-round `1 +/- step * 1e-10` scaling, `options` overriding `data`, and preserved filename on `tests/replay/install-away.json` (`buffer_tank_volume +1e-10/-1e-10`, `comfort_temp_day +1e-10/-1e-10` in `options`, `data` unchanged) and `tests/replay/synthetic-dhw-only.json` (`dhw_tank_volume +1e-10/-1e-10/+2e-10/-2e-10` in `data`).
- `judge` math & stats: verified `ref_ms` normalization using `stress.reference_solve()[1]` (process CPU ms), widest bidirectional bounds `max(max(r, 1.0 / r))` and `max(max(z/o, o/z))`, median aggregation for `time_new` and `evals_new`, and rc 2 on missing/unreadable fixture, checkout failure, missing marker, or zero solves/evals. Confirmed `custom_components/heatpump_optimizer/optimizer.py` routes `scipy.optimize.minimize` exclusively through `_scoped_minimize` (`dhw_planner.py` uses `linprog`). 200000-draw simulations at `R=3`: `evals` worst-case `24.93%` (matching `1/(R+1) = 25%`), centered i.i.d. `12.39%` (`~12.5%`); time arm `5.52%` additive normal / `6.20%` ratio of Gaussians.
- Mutation proofs against `--self-test` in a temp copy: `17/17 killed` (all 14 `judge` mutants claimed in `BODY.md`, plus 2 `perturb_doc` mutants and 1 missing-fixture rc 2 mutant).
- `python3 tools/ci/selftest_scope.py static` -> `145 gated step(s), 0 problem(s)` (rc 0)
- `python3 tools/ci/selftest_scope.py precheck --base 959b258ff49d` -> `1 step(s) traced ['release-speed'], 0 refusal(s)` (rc 0)
- `python3 tests/structure.py` -> 110 counting rules ok, 24/24 structural metrics within budget (see note on runner ref ambiguity).
- Wiring check: `tests/closures.json` classifies `tools/replay/release_speed.py` under `tests/entities.py`; `.github/workflows/governance.yml` parses cleanly with step `release-speed` gated on `steps.scope.outputs.release-speed == 'true'`; `tests/entities.py` parses cleanly, imports `release_speed`, and runs `R.check("release_speed: its self-test passes", _release_speed.self_test() == 0)` (direct call under `PYTHONPATH=tests/hastub:custom_components:tests` returned rc 0, `13 passed, 0 failed`).
- `python3 -I tools/audit/seat/ref_privacy.py body-lines` on the branch diff -> rc 0; `guard --ref refs/heads/handoff/r12-owner-release-speed --commits 30d0087e96687ff166195f9469247dd4269b5ce1 --over 959b258ff49d51b2a8e3d45f9c74910b8077b85f` -> rc 0.

RESULT self_test=13/13 pass
RESULT plant_1_5=1.481/1.019 RED (rc=1)
RESULT plant_1_0=0.915/1.043 green (rc=0)
RESULT mutants=17/17 killed
RESULT selftest_scope_static=0 problems
RESULT selftest_scope_precheck=0 refusals
RESULT ref_privacy=0

## Notes

Note: stale-dispatch-body-ref: dispatch brief cited handoff-body commit `5c1f6c203d` (head `5fe39e2396`, 3 self-test cases); live `refs/heads/handoff-body/r12-owner-release-speed` is `dff5c708f42b6b20b77f5c53cb3bc25275514b07` matching `30d0087e96687ff166195f9469247dd4269b5ce1` (13 passed, 0 failed, 14/14 judge mutants).
Carry: dismissed: body already updated on live handoff-body ref

Note: replay-cycle0-profile: `tests/replay.py` enables `sys.setprofile` on cycle 0 (`mode == "trace"`, lines 3604-3607); `tools/replay/release_speed.py` disables `tracemalloc` on odd cycles but leaves cycle 0 profiling active. It applies symmetrically to `old`, `new`, and `null`.
Carry: dismissed: symmetric across arms and non-blocking

Note: report-solves-count: `report()` prints `rows[arm][0]['solves']` even if a perturbed `null` round performs a different number of solves.
Carry: dismissed: display only without affecting verdict

Note: time-arm-false-red-rate: docstring estimates about 5 of 100 false REDs at 3 rounds under normal noise; 200000-draw simulations give `5.52%` (additive normal) and `6.20%` (ratio of Gaussians).
Carry: dismissed: docstring approximation matches simulated magnitude

Note: install-away-unrerun: `v11.1.0` and `v11.2.0` refs are absent locally and a single `install-away.json` replay exceeds the command timeout on this runner; verification covered `synthetic-dhw-only.json` planted/null runs, `perturb_doc` on `install-away.json`, and the body's disclosed counts.
Carry: dismissed: runner constraint disclosed in handoff body

Note: entities-full-run-timeout: `tests/entities.py` required `PYTHONPATH=tests/hastub` and was stopped after 300 s while still in `Stress and economics` (before line 48780); wiring was checked via AST, YAML parse, `tests/closures.json`, `selftest_scope.py`, and running `release_speed.self_test()` directly. CI gate runs the full script.
Carry: dismissed: full gate runs entities.py in CI

Note: structure-ambiguous-ref: `tests/structure.py` passed 110 counting rules and all 24 structural metrics, failing only `recorded_at 638ef80fdb1f` ancestry against a local ambiguous `refs/heads/origin/main`; `638ef80fdb1f` is an ancestor of `refs/remotes/origin/main`.
Carry: dismissed: local runner ref ambiguity not branch defect

Note: code-owner-review: `.github/workflows/governance.yml` is code-owned and requires the repository owner's approving review before merge.
Carry: dismissed: handled by branch protection review requirement

Note: seat-comms-skipped: `seat_comms.sh` was not run because the dispatch constraints forbid pushing any ref other than `refs/heads/probe/pre-owner-release-speed-30d0087e-local`.
Carry: dismissed: liveness script never overrides push constraint
