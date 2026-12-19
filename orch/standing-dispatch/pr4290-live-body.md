Fixer-led fix for `R11-D12-TWOZONE-LEARNER-P2` (resolving `R11-D12-no-indoor-lower-floor` carry item `9d280c72`, route `r11-d12-twozone-learner-p2-r2`, and repairing the Cycle-0 unseeded `slab=22.0` °C / `lower=21.0` °C escape flagged on `a76c824c`).

### Architect note (product choice and mechanism)

On a two-zone install with an indoor sensor and no lower-floor temperature sensor, `R11-D12-TWOZONE-NO-LOWER-LEARNER` (#4252) added `carried_lower_zone` so the fabric replay carries the modelled lower floor between cycles. Three defects left `house_heat_loss_scale` drifting at startup, after restarts, and with an unsensed slab:

1. **Setup's first carried interval (`LOWER_ZONE_CARRIED`, `opening_lower_interval`, `ThermalModel.lower_zone_at_rest`)**: Nothing persists the carried lower zone across a restart or setup, so `_close_fabric_interval()` opened the first carried interval on `room_temperature` (the upper-floor stand-in, ~0.8–1.0 K colder than the true lower floor). The carry replay then took the lower zone's time constant to recover, and `house_heat_loss_scale` booked the gap as loss (`0.8904` after 24 cycles / 12 h at `1.43` kW; `0.7606` with `--restart-every 24` over 96 cycles).
2. **Unsensed slab propagation (`slab_prior`, `_propagated_slab(..., interval)`)**: `_propagated_slab` replayed `prior` from `ctx._current_state`, whose `lower_floor_temperature` was still the room stand-in rather than the learners' opening lower zone, cooling the estimated slab by ~1 K (`26.397` vs true `27.347` °C) and dragging `house_heat_loss_scale` to `0.9005` over 192 cycles.
3. **Cycle-0 pre-seed `_last_house_sample` snapshot (`coordinator.py` `_update_current_state`)**: Previously, `_async_learn_interval(prior, slab_unsensed=not slab_sensed)` — and therefore `_close_fabric_interval()`'s snapshot `self._last_house_sample = replace(ctx._current_state)` and `heat_energy`'s `_anchor` — ran **before** `self.slab_keep.async_first_seed(...)` set `state.slab_temperature`, and `state.lower_floor_temperature = state.room_temperature` was gated on `elif floor_return.ok:`. On Cycle 0 with no floor-return sensor (`--no-oracle-slab`), `_last_house_sample` captured `ThermalState`'s hardcoded defaults (`slab_temperature=22.0` °C, `lower_floor_temperature=21.0` °C). On Cycle 1 (at initial startup and after every restart), `opening_lower_interval` fed `22.0` °C into `lower_zone_at_rest` and `slab_prior` overwrote `prior.lower_floor_temperature` with that `22.0` °C-derived value, causing a `+55.3%` `house_heat_loss_scale` overshoot on cold `--warmup-from 0.0` (`min_scale=1.5529`) and discarding `slab_keep` on `--restart-every 24` (`min_scale=0.6420`). Moving `if not slab_sensed and self.slab_keep.noted is None: _ctx_of(self).publish(self, slab_temperature=await self.slab_keep.async_first_seed(...))` before `_async_learn_interval(...)` and changing `elif floor_return.ok:` to `else:` ensures `_last_house_sample` and `_anchor` carry the seeded/restored slab (`room + 1.0` on cold start or `slab_keep` across restarts) and `room_temperature` lower stand-in on Cycle 0 (`--warmup-from 0.0` `min_scale=1.0631`, `--restart-every 24` `min_scale=0.8539`, `house_scale=0.8853`).

**Alternatives considered**: freezing the house learner on every two-zone install without a lower-floor sensor was rejected because it permanently disables house heat-loss adaptation (`--truth-scale 1.2` / `0.8` perturbations stay stuck at `1.0000`), whereas opening the first carried interval at `ThermalModel.lower_zone_at_rest`, propagating the unsensed slab from `interval.state.lower_floor_temperature`, and seeding Cycle-0 unsensed `slab_temperature` / `lower_floor_temperature` before `_async_learn_interval()` preserves learning on every mapped sensor combination (`house_scale=1.1882` at `truth_scale=1.2`, `0.8117` at `0.8`) while leaving every other D12 combination unchanged.

To avoid growing `coord_footprint` (`tools/audit/archscore/vector.py`), `LOWER_ZONE_CARRIED` (keyed by `WeakSet` on `ThermalModel`), `opening_lower_interval`, `slab_prior`, and the updated `carried_lower_zone` live in `fabric_learning.py` (no `coord` parameter, under `MODULE_LOC_LIMIT`), and Cycle-0 simplification in `coordinator.py` lowers `coord_footprint` from `2493` to `2490`, improving architecture score (`dS +0.0017 IMPROVES` against base `6c144025f8a1`).

## Head

`7b91060f4d249b780688ae4595e8e769a6ea7eb3` merges main `2408386` into the previous head: an automatic merge by the orchestrator, no resolution (GitHub reported a structure_budgets.json conflict it cannot resolve without LEDGER-MERGE). The reviewed code is unchanged.

`08450c2dabe3626c4dad83440bb2cf11034b11c7` merges the authored code head `5dc41f958ba8da0f4170e2cdee3f0640a8149752`.

`5dc41f958ba8da0f4170e2cdee3f0640a8149752` (authored repair atop `16399ca99dff77dbe24c87010f2b062745eaad64` (`ci: merge main` onto `6c144025f8a133b7da92805306946a22d2fdd83a`), cleanly mergeable with `origin/main` `68501a2054e48a4d479fad2c41ff25f5ce6fa13e`):
- `5dc41f958ba8da0f4170e2cdee3f0640a8149752`: `tests: pin Cycle-0 slab seed killed mutants` (`PIN KILLED: 4 pinned, 0 left unpinned` in `tests/mutation_ledger/killed_by/coordinator.py/`).
- `cc05920f314aad7f3d68a11353f68ad421f1635a`: `fix(coordinator): seed Cycle-0 unsensed slab and lower stand-in before _last_house_sample; re-record structure (-5 class_excess_loc, -4 max_class_loc, -5 module_excess_loc)` (fixes Cycle-0 `slab=22.0` / `lower=21.0` in `custom_components/heatpump_optimizer/coordinator.py`, adds Cycle-0 cold-start and restart regression checks in `tests/features_model.py`, drops 5 stale `_update_current_state` `GUARD_OFF` anchors invalidated by the `coordinator.py` refactor, and re-records `tests/structure_budgets.json` at `6c144025f8a1`).
- Prior branch history merged at `16399ca99dff77dbe24c87010f2b062745eaad64`: `6e886b9326c5`, `a76c824c93b7`, `8a1ed7c419a6`, `69dc83db0f6e`, `41e44d60e654`, `a3a668d643e4`, `9aed55476067`, `6148417b7f10`, `f92e5c6df202`, `91c2fdd6431b`.

## Enumeration

Roster (`R11-D12-TWOZONE-LEARNER-P2`) enumeration rule `grep -n "_replay_step\|room_temperature" custom_components/heatpump_optimizer/coordinator.py` (`24` matches at `cc05920f314a` / `5dc41f958ba8`):
- `1027` (`def _replay_step`), `1084` / `1085` (`_replay_kwh`), `1119` / `1124` (`_replay_interval`): core replay entry points (`1144` passes `coord._current_weather()` directly into `opening_lower_interval`).
- `4580` (`zones = [state.room_temperature]`): unrelated zone-list diagnostic.
- `5205`: `_loss` helper (`u * params.house_heat_loss_scale * (state.room_temperature - state.outdoor_temperature)`), room-side only.
- `5675`, `5708`: `_async_learn_house_heat_loss` (`observed = ctx._current_state.room_temperature`), opens interval at carried/rest lower zone; receives seeded/restored Cycle-0 `_last_house_sample`.
- `6216`: planner solve start temperature (`state.room_temperature`), outside fabric interval learning.
- `6520`, `6522`, `6524`: `house_level` setting `state.room_temperature = state.upper_floor_temperature`, upstream of `6551`.
- `6551`: `state.lower_floor_temperature = state.room_temperature` under unconditional `else:` (`6550`) when `not lower_floor.ok`, running before `_ctx_of(self).publish(self, state)`, `slab_keep.async_first_seed`, and `_close_fabric_interval()`.
- `6696`: `slab_seed.judge(...)` directly preceding `6698` (`if not slab_sensed and self.slab_keep.noted is None:` pre-seed publish), `_async_learn_interval(...)`, and `6710` (`if not slab_sensed and seed is not None: state.slab_temperature = seed`).
- `7672`, `8612`, `8767`, `8768`, `8947`, `8996`, `9770`, `10708`, `10810`, `11003`, `11008`: telemetry payload, forecast/diagnostic summaries, and baseline simulator outputs outside the fabric-learning Cycle-0 carry path.

## Mutation proof

`tools/audit/seat/mutant_run.py --probe --diff "$(git merge-base origin/main HEAD)...HEAD" --cmd 'python3 tests/features_model.py'` returned `PROOF` on all 4 probe sites introduced in the Cycle-0 repair (`coordinator.py:6550 LINE_REVERT`, `coordinator.py:6698 GUARD_OFF`, `coordinator.py:6710 GUARD_OFF`, `coordinator.py:1144 STMT_DEL`), and `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_model.py` (`null control coordinator.py:408 NULL_COMMENT survived`; `475` unpinned site(s) matching `475` at ratchet base `6c144025f8a1`) pinned all 4 unpinned sites (`PIN KILLED: 4 pinned, 0 left unpinned`), bringing added unpinned sites against `origin/main` to `0` (`tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 6c144025f8a1 (a data-file read is not seen)`):
- `tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.BOOLOP.5398598b.json`: `BOOLOP` (`if not slab_sensed or seed is not None:`) `tests/features_model.py` `rc=0 failed=0` -> `rc=1 failed=4`
- `tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.5398598b.json`: `GUARD_OFF` (`if False:` at `6710`) `tests/features_model.py` `rc=0 failed=0` -> `rc=1 failed=3`
- `tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.BOOLOP.e4804c63.json`: `BOOLOP` (`if not slab_sensed or self.slab_keep.noted is None:`) `tests/features_model.py` `rc=0 failed=0` -> `rc=1 failed=2`
- `tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.e4804c63.json`: `GUARD_OFF` (`if False:` at `6698`) `tests/features_model.py` `rc=0 failed=0` -> `rc=1 failed=3`

Combined with the 8 earlier pins in this PR against `origin/main` (`_async_learn_interval.RETURN_DEL.2de3aa3a.json`, `carried_lower_zone.BOOLOP.af8dfb79.json`, `carried_lower_zone.GUARD_OFF.af8dfb79.json`, `opening_lower_interval.GUARD_OFF.56326bdb.json`, `opening_lower_interval.RETURN_DEL.a58a4498.json`, `slab_prior.GUARD_OFF.b027261f.json`, `slab_prior.RETURN_DEL.edb87293.json`, `ThermalModel.lower_zone_at_rest.RETURN_DEL.ee7262ce.json`; 5 obsolete `_update_current_state.GUARD_OFF.{10fc64dd,5bbf06c9,63d01c14,8398778f,a4c6d92a}.json` pins removed when `elif floor_return.ok:` and Cycle-0 ordering were refactored), every added mutation site in `custom_components/` is killed and pinned under `tests/mutation_ledger/killed_by/`.

## Null control

On `5dc41f958ba8da0f4170e2cdee3f0640a8149752` (and base/pre-repair baselines noted):
- `dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py` (`sha1 d655732a024e199dd1ecebfa1b1fa5c13dbb1349`):
  - `--power 1.43 --cycles 24`: `indoor` `house_scale=1.0000`, `indoor_no_lower` `house_scale=1.0000` (`0.8904` on base); `no_indoor`, `no_indoor_rooms`, `no_lower_sensor` `updates=0 replays=0`.
  - `--power 1.43 --cycles 96`: `indoor` `house_scale=1.0000`, `indoor_no_lower` `house_scale=1.0000` (`0.9815` on base); other null rows `updates=0 replays=0`.
  - `--power 1.29 --cycles 96`: `indoor` `house_scale=1.0000`, `indoor_no_lower` `house_scale=1.0000` (`0.9937` on base); other null rows `updates=0 replays=0`.
  - `--power 1.15 --cycles 96`: `indoor` `house_scale=0.9998`, `indoor_no_lower` `house_scale=1.0000` (`1.0099` on base); other null rows `updates=0 replays=0`.
- `dev/audit/harnesses/twozone_lower_carry.py` (`sha1 42eb8b5c03166d03c78ba91ff947757badbeb2bf`):
  - `--warmup-from 0.0 --power 1.43 --cycles 96 --no-oracle-slab --power-entity`: null `lower` `house_scale=1.0000 min_scale=1.0002`, `no_lower_no_indoor` `house_scale=1.0000 replays=0`; `no_lower` `house_scale=1.0335 min_scale=1.0631` (vs `min_scale=1.5529` before Cycle-0 `22.0` °C seed fix).
  - `--restart-every 24 --cycles 96 --no-oracle-slab --power-entity`: null `lower` `house_scale=1.0000 min_scale=1.0000`; `no_lower` `house_scale=0.8853 min_scale=0.8539` (vs `house_scale=0.6573 min_scale=0.6420` before Cycle-0 seed fix).
  - `oracle_slab=True` controls: `--cycles 24` (`house_scale=1.0000 baseline_lower=24.532 true_lower=24.532`); `--warmup-from 0.0 --power 1.43 --cycles 24` (`house_scale=1.0000 baseline_lower=0.881`, `lower` `0.881`); `--warmup-from 2.5 --power 0.5 --cycles 24` (`house_scale=1.0000 baseline_lower=41.011`, `lower` `41.011`); `--restart-every 24 --cycles 96` (`house_scale=1.0000 min_scale=1.0000 baseline_lower=24.532`).
  - Perturbed truth: `--truth-scale 1.2 --cycles 96` (`no_lower` `house_scale=1.1882`, `lower` `1.1706`) and `--truth-scale 0.8 --cycles 96` (`no_lower` `house_scale=0.8117`, `lower` `0.8294`).
- `#4239` `dev/audit/intake/4239/repro_slab_restart.py` (`sha1 67c71a521576bed32107bdaef0810eabe97de909`): `RESULT path=restart floor_return_sensor=False slab_before=24.245 slab_after=24.228 kwh_before=46.23 kwh_after=46.14 scale_before=1.23 scale_after=1.23 slab_key_on_disk=True stores_on_disk=10`, `VERDICT slab_estimate=kept null_control_scale=kept`.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py origin/main`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes`.

## Raise justification

Payments tried: moved `LOWER_ZONE_CARRIED`, `opening_lower_interval`, and `slab_prior` out of `coordinator.py` into `fabric_learning.py` (taking no `coord`, cutting the initial raise from `+22/+23/+1` to `+12/+12/+1`); kept `lower_zone_at_rest` (8 LOC) on `ThermalModel` because `ThermalModel` owns `_two_zone_rates` and `_zone_loss` (moving it into `fabric_learning.py` would either cross `private_cross_module` or duplicate `_two_zone_rates`); kept minimal wiring in `_closed_carrying_lower_zone` (+3 LOC) and `_propagated_slab` (+0 LOC), where `+1 seam_cut_total` (`415 -> 416`) comes from `StateFlow` tracing `interval` through `_propagated_slab`'s `float(...)` return across `_async_learn_interval -> _update_current_state`; and in `cc05920f314a` further paid down `coordinator.py` by inlining `coord._current_weather()` at `1144`, collapsing the duplicate `_ctx_of(self).publish` / `slab_keep` branches in `_update_current_state`, and replacing `elif floor_return.ok:` with `else:`, cutting the net raise over merge base `6c144025f8a1` from `+12/+12/+1` down to `+7 class_excess_loc` (`16606 -> 16613`), `+7 module_excess_loc` (`21581 -> 21588`), `-4 max_class_loc` (`7512 -> 7508`), and `+1 seam_cut_total` (`415 -> 416`), while paying `coord_footprint 2493 -> 2490 (+0.0017)`. Refused deleting docstrings or working functionality merely to fit. Raise recorded under mandate `#6893738184`.
Architecture score: dS +0.0017 IMPROVES

## Figures

On `5dc41f958ba8da0f4170e2cdee3f0640a8149752` (merge base `6c144025f8a1`):
- `python3 tools/audit/archscore/score.py --diff 6c144025f8a1 HEAD` and `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0017 IMPROVES` (`coord_footprint 2493 -> 2490  +0.0017`)
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16613 <= 16613`, `max_class_loc=7508 <= 7508`, `module_excess_loc=21588 <= 21588`, `seam_cut_total=416 <= 416`, `coordinator_private_reach=0 <= 0`, `recorded_at=6c144025f8a133b7da92805306946a22d2fdd83a`)
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 6c144025f8a1 (a data-file read is not seen)`
- `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`
- `PYTHONPATH=tests/hastub python3 tests/cycle_lane.py`: `ALL 25 checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 204 FEATURE CHECKS (MODEL SEAM) PASSED`
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 688 FEATURE CHECKS (surface) PASSED`
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 602 GUARD PIN CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED` (`0 errors across 0 codes`)
- `python3 tests/doc_claims.py`: `RESULT base=6c144025f8a1 files=229 long_units_base=2262 long_units_head=2262`, `ALL 473 checks PASSED`
- `node tools/policy/brief_lint.mjs`: `TOTAL: 0 error(s) across 43 file(s)`
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py origin/main`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes` (plus targeted coordinator golden check: `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_two_zone` `diffs=0` vs `origin/main`)
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_model.py`: `PIN KILLED: 4 pinned, 0 left unpinned` (`475 unpinned site(s) ... 475 at the ratchet base 6c144025f8a1`)
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --warmup-from 0.0 --power 1.43 --cycles 96 --no-oracle-slab --power-entity`: `no_lower` `house_scale=1.0335 min_scale=1.0631 baseline_lower=7.322 true_lower=7.440 slab=9.165 true_slab=9.250` (null `lower` `house_scale=1.0000 min_scale=1.0002`, `no_lower_no_indoor` `house_scale=1.0000 replays=0`)
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --restart-every 24 --cycles 96 --no-oracle-slab --power-entity`: `no_lower` `house_scale=0.8853 min_scale=0.8539 baseline_lower=24.302 true_lower=24.532 slab=26.913 true_slab=27.347` (null `lower` `house_scale=1.0000 min_scale=1.0000`)
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --cycles 96 --no-oracle-slab --power-entity`: `no_lower` `house_scale=0.9216 min_scale=0.8539 baseline_lower=24.537 slab=27.260`
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --cycles 192 --no-oracle-slab --power-entity`: `no_lower` `house_scale=1.0000 min_scale=0.8539 baseline_lower=24.569 slab=27.395`
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --cycles 384 --no-oracle-slab --power-entity`: `no_lower` `house_scale=1.0000 min_scale=0.8539 baseline_lower=24.531 slab=27.346 true_slab=27.347`
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --cycles 24`: `no_lower` `house_scale=1.0000 baseline_lower=24.532 true_lower=24.532`
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.43 --cycles 24`: `indoor_no_lower` `house_scale=1.0000` (`indoor` `1.0000`; `no_indoor`, `no_indoor_rooms`, `no_lower_sensor` `updates=0 replays=0`)
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.43 --cycles 96`: `indoor_no_lower` `house_scale=1.0000` (`indoor` `1.0000`; null rows `updates=0 replays=0`)
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.29 --cycles 96`: `indoor_no_lower` `house_scale=1.0000` (`indoor` `1.0000`; null rows `updates=0 replays=0`)
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.15 --cycles 96`: `indoor_no_lower` `house_scale=1.0000` (`indoor` `0.9998`; null rows `updates=0 replays=0`)
- `PYTHONPATH=tests/hastub python3 dev/audit/intake/4239/repro_slab_restart.py`: `RESULT path=restart floor_return_sensor=False slab_before=24.245 slab_after=24.228 kwh_before=46.23 kwh_after=46.14 scale_before=1.23 scale_after=1.23 slab_key_on_disk=True stores_on_disk=10`, `VERDICT slab_estimate=kept null_control_scale=kept`

## Red checks

- `budget-raise-gate / budget-raise-gate` (`9aed554760`, `a3a668d643`, `41e44d60e6`, `8a1ed7c419`, `a76c824c93`, `6e886b9326`, `16399ca99d`): `tests/structure_budgets.json` still raises `class_excess_loc: 16606 -> 16613`, `module_excess_loc: 21581 -> 21588`, and `seam_cut_total: 415 -> 416` (while improving `max_class_loc: 7512 -> 7508`), so the gate refuses until `@tvofi` posts an approving review at the PR head under mandate `#6893738184`. No cheaper local detector replaces review approval; `tests/structure.py` and `tools/audit/archscore/score.py` verify the reduced budgets locally.
- `tests / replay` (`16399ca99d`): `FAIL synthetic-dhw-only.json: cycle_cost [2 offender(s): cpu_ratio 2.422 over its budget 2.38 | loop_cpu_ratio 0.1597 over its budget 0.1527]` — unrelated single-zone DHW replay CPU timing budget on shared CI hardware; Cycle-0 two-zone slab seeding adds no work in single-zone DHW `cycle_cost`, and no cheaper local detector reproduces CI runner wall-CPU timing.
- `tests / nightly-status` (`8a1ed7c419`, `a76c824c93`, `6e886b9326`, `16399ca99d`): unrequired status reporting `mutation-nightly` on `main`, unrelated to PR diff.
- `gate` (`9aed554760`, `a3a668d643`, `41e44d60e6`, `8a1ed7c419`, `a76c824c93`, `6e886b9326`, `16399ca99d`): required umbrella status blocked by the above failures/cancellations (`budget-raise-gate / budget-raise-gate`, `tests / replay` on `16399ca99d`, and historical `tests / mutation` & `tests / fast` runs fixed on later commits).
- `tests / mutation` (`9aed554760`, `a3a668d643`, `41e44d60e6`, `8a1ed7c419`): historical unpinned added sites before `69dc83db0f` and updated at `5dc41f958b`. Cheaper detector: `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` + `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_model.py`, missed earlier when only half the sites were pinned; fixed at `5dc41f958b` (`0` added unpinned sites).
- `tests / fast (3.14, 2/4)`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)`, and `pr-contract / pr-contract` (`a3a668d643`, `41e44d60e6`), plus `cancelled` checks on superseded runs (`9aed554760`, `8a1ed7c419`): historical `comment_ratchet` long comment in `tests/features_model.py` (fixed in `69dc83db0f`, verified on `5dc41f958b` by `python3 tests/doc_claims.py` passing `473/473` with `long_units_head=2262`), body contract updates on superseded heads, and an unrelated `1.1728 K` / `0.009930 kW` wood-coil convergence timing flake on CI hardware (`tests/features_model.py` passes `204/204` locally).

## Forward-carry

- `#4239` seam re-verification and residual cold/restart slab transient: fixing the Cycle-0 unseeded `22.0` °C snapshot in `coordinator.py` eliminates the `+55.3%` overshoot on cold `--warmup-from 0.0 --no-oracle-slab --power-entity` (`min_scale=1.5529 -> 1.0631`, `house_scale=1.0335`) and raises `--restart-every 24 --cycles 96 --no-oracle-slab --power-entity` (`min_scale=0.6420 -> 0.8539`, `house_scale=0.6573 -> 0.8853`) and `--cycles 384` (`min_scale=0.7910 -> 0.8539`, `house_scale=1.0000`), while `dev/audit/intake/4239/repro_slab_restart.py` passes (`VERDICT slab_estimate=kept null_control_scale=kept`); the remaining `min_scale=0.8539` transient is the real `#4239` / `#4251` initial `room + 1.0` seed (`24.582` vs `true_slab=27.347`, plus `twozone_lower_carry.py` restarting without calling `slab_keep.async_flush()` under `SAVE_EVERY_H=1.0`), outside this group's seam: Carry: #3760
- `R11-D12-TWOZONE-NO-LOWER-LEARNER` carry 1 (`#3760`, class `N-confounded-learner`: the round-11 class enumerator and unobserved-DHW probe named in `dev/audit/rounds/round11/sweep-N-confounded-learner.md` are not present on `origin/main` at `6c144025f8a1`; residual instances outside this group's seam and class RCA/barrier): Carry: #3760

## Friction

none

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none

