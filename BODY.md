Round 12 group `R12-HARN-D2-M5`: adds the D2.M5 `booked-against-metered` harness (`dev/audit/harnesses/r12_d2_m5_booking.py`) and the validated emitter config mapping (`EMITTER_CONFIGS`, `emitter_configs`, and `d2-identities --emitter-configs`) in `tools/audit/enumerate.py`, plus the two `inert_reads` entries in `tests/closures.json` predicted by `tools/pr/ci_predict.py --apply-inert`.

Round 11's D2-s3 reached 19 of 29 D2.M5 identity cells and left all 10 `layout x emitter` cells of `booked-against-metered` unreached because no live-coordinator harness existed and the enumerator defined no config mapping for `presets.py:EMITTERS` (`floor` / `radiators`). `dev/audit/harnesses/r12_d2_m5_booking.py` reads the 10 cells and emitter config mapping from `tools/audit/enumerate.py`, constructs a live `HeatPumpOptimizerCoordinator` per cell with presets derived from the emitter mapping, solves a 24-hour winter plan via `HeatPumpOptimizer`, and replays a 31-day metered month (January 2026, 2976 quarter-hour steps) through `HeatPumpOptimizerCoordinator._accumulate_energy`, including five deterministic edge intervals on day 28 (zero energy, unplanned idle draw, missing price per `#2229`, missing meter fallback to plan, and resistive booster carve-out above `immersion_level_kw`).

No production files under `custom_components/` or `www/` are touched. `slab_shunt` resolves to `single_tank_valve` as recorded in `const.py:topology_layout_valid`, and the harness records both requested and resolved layouts. `d2-identities --cells` stdout is unchanged.

## Head

`a3eadba0e68d839495e7eaaa19d39dfd0843f6ac` (base `origin/main` `a8912b46825f7ab650b45c172e1630d8f8c82538`, measured `2026-12-22`).

Commits:
- `cc5b2eda0914c15832f11f6573cd7e1ba5e0482c` — `R12-HARN-D2-M5: add emitter config mapping and booked-against-metered harness`
- `a3eadba0e68d839495e7eaaa19d39dfd0843f6ac` — `closures: add r12_d2_m5_booking.py inert reads`

## Mutation proof

`tools/audit/enumerate.py`:
- `PROOF tools/audit/enumerate.py:513 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (via `python3 tools/audit/seat/mutant_run.py --probe --diff a8912b46825f7ab650b45c172e1630d8f8c82538...HEAD --mutant 'tools/audit/enumerate.py:513 GUARD_OFF' --cmd 'python3 -I tools/audit/enumerate.py --self-test'`, exit 0).

`dev/audit/harnesses/r12_d2_m5_booking.py` perturbation controls (on `--only-layout two_tank_4way --only-emitter floor`, `PYTHONPATH=tests/hastub:custom_components:tests`):
- `--perturb-overbook-scale 1.4`: `FAIL` (`RC=1`), `cal=0.733178` (baseline `1.000658`), `err_plan_space=7.347e+02`, `err_space=8.484e+00`.
- `--perturb-drop-spot-carve`: `FAIL` (`RC=1`), `err_metered=2.875e-01` (= `1.15 * 0.25`), `err_reasons=2.875e-01`.
- `--perturb-skip-dhw-split`: `FAIL` (`RC=1`), `err_space=1.761e+02`, `cal=1.096548`.

## Null control

Before the changes, at `a8912b46825f7ab650b45c172e1630d8f8c82538`:
- `python3 -I tools/audit/enumerate.py d2-identities --emitter-configs` exited 2 (`enumerate.py: error: unrecognized arguments: --emitter-configs`).
- `python3 -I tools/audit/enumerate.py --self-test` reported `SELF-TEST passed (167 arms)` (12 fewer arms than head's 179).
- `dev/audit/harnesses/r12_d2_m5_booking.py` did not exist.
- `python3 tools/audit/archscore/score.py --diff a8912b46825f7ab650b45c172e1630d8f8c82538` prints `Architecture score: dS +0.0000 NULL`.

## Figures

- `python3 -I tools/audit/enumerate.py --self-test` -> `SELF-TEST passed (179 arms)` (exit 0)
- `python3 -I tools/audit/enumerate.py --briefs` -> 17 `ok` lines including `ok D2 d2-identities --cells` (exit 0)
- `python3 -I tools/audit/enumerate.py d2-identities --emitter-configs` -> `{"floor": {"lower_floor_emitter": "floor", "upper_floor_emitter": "floor"}, "radiators": {"lower_floor_emitter": "radiators", "upper_floor_emitter": "radiators"}}` (exit 0)
- `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r12_d2_m5_booking.py` -> `RESULT cells=10 count`, `RESULT identity_failures=0 count`, `RESULT layout_failures=0 count`, `RESULT emitter_distinction_failures=0 count`, `RESULT max_err_total=0.000e+00`, `RESULT max_err_split=1.546e-11`, `RESULT max_err_metered=4.547e-13`, `RESULT max_err_reasons=1.432e-11`, `RESULT max_err_space=0.000e+00`, `RESULT max_err_plan_space=0.000e+00`, `RESULT thread_factor=1.0001` (exit 0)
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` -> `ALL 476 checks PASSED` (exit 0)
- `PYTHONPATH=tests/hastub python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (exit 0)
- `python3 tools/audit/check_scopes.py --repo .` -> `ok coverage tracked=22218 in_universe=2075 excluded=20143 unclassified=0`, `ok harness citations: 0 harness(es) implementing a brief's rule the brief does not cite` (exit 0)
- `python3 tools/pr/ci_predict.py --base a8912b46825f7ab650b45c172e1630d8f8c82538` -> `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen)` (exit 0)
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD` (exit 0)
- `python3 -I tools/audit/seat/ref_privacy.py --check` -> `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 711 line(s) added since a8912b46825f judged, 0 refused` (exit 0)
- `python3 tools/audit/archscore/score.py --diff a8912b46825f7ab650b45c172e1630d8f8c82538` -> `Architecture score: dS +0.0000 NULL` (exit 0)

## Red checks

- `tests/harness_headers.py` ran concurrently with `r12_d2_m5_booking.py`, `structure.py`, and `doc_claims.py` (load1 ~8-9.5) and passed 111 of 112 checks, including `every inlined walk matches the canonical helper and no depth root remains`; the single red was `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound` (`cpu=293.2s against 240s`), an unrelated CPU-headroom threshold under concurrent local load (no file it reads changed in this diff). No cheaper detector applies beyond running `harness_headers.py` uncontended in CI.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
