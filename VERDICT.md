Fix review: merge 7b91060f4d249b780688ae4595e8e769a6ea7eb3

bus-nonce: 6b6963323bedb0e6ce4ca396987bc8c7

## Summary (Round 2)

Adversarial Round-2 `fix-review` on PR `#4290` (`fix/r11-d12-twozone-learner-p2-r2`, `R11-D12-TWOZONE-LEARNER-P2`, `#3760`) at pinned head `7b91060f4d249b780688ae4595e8e769a6ea7eb3` (merge base `240838661218ac7ac4f571b86baad9beb1ffc4a0`).

Round 1 (`a76c824c93b7`) was blocked (`wrong-fix`) because Cycle-0 `_last_house_sample` snapshotted unseeded `slab_temperature=22.0` °C / `lower_floor_temperature=21.0` °C before `slab_keep.async_first_seed`, causing `+55.3%` `house_scale` overshoot on `--warmup-from 0.0 --no-oracle-slab --power-entity` and bypassing `slab_keep` on `--restart-every 24 --no-oracle-slab --power-entity`. Round 2 (`5dc41f958ba8` / `7b91060f4d24`) fixes `_update_current_state` in `custom_components/heatpump_optimizer/coordinator.py` by setting `state.lower_floor_temperature = state.room_temperature` unconditionally under `else:` (`6550-6551`) and publishing `slab_keep.async_first_seed(...)` (`6698-6699`) before `_async_learn_interval(...)` snapshots `_last_house_sample` and opens any `heat_energy` span anchor (`6702`), then propagating `seed` back onto `state.slab_temperature` (`6710-6711`).

## Evidence

### 1. Cycle-0 fix, two-zone carry harnesses, and adversarial probes (`ev/twozone_carry_7b91060f.log`, `ev/harness_d12_4239_7b91060f.log`, `ev/adv_probes_7b91060f.log`)
- `dev/audit/harnesses/twozone_lower_carry.py` at `7b91060f`:
  - `--warmup-from 0.0 --power 1.43 --cycles 96 --no-oracle-slab --power-entity` (Round-1 overshoot case): `no_lower` `house_scale=1.0335`, `min_scale=1.0631`, `baseline_lower=7.322` (`true_lower=7.440`), `slab=9.165` (`true_slab=9.250`), `replays=95`; null `lower` `house_scale=1.0000` (`min_scale=1.0002`), `no_lower_no_indoor` `house_scale=1.0000` (`replays=0`).
  - `--restart-every 24 --cycles 96 --no-oracle-slab --power-entity` (Round-1 restart case): `no_lower` `house_scale=0.8853`, `min_scale=0.8539`, `baseline_lower=24.302` (`true_lower=24.532`), `slab=26.913` (`true_slab=27.347`), `replays=92`; null `lower` `house_scale=1.0000`, `no_lower_no_indoor` `house_scale=1.0000` (`replays=0`).
  - Extended non-oracle matrix (`--no-oracle-slab --power-entity`): `--cycles 96` (`0.9216`, `min_scale=0.8539`), `--cycles 192` (`1.0000`, `slab=27.395`), `--cycles 384` (`1.0000`, `slab=27.346` vs `true_slab=27.347`), `--cycles 384 --restart-every 96` (`0.9847`, `slab=27.339`), `--warmup-from 2.5 --power 0.5 --cycles 96` (`0.9065`), `--restart-every 24 --warmup-from 0.0 --power 1.43 --cycles 96` (`1.2370`), `--truth-scale 1.2 --cycles 96` (`1.1159`, null `lower` `1.1706`), `--truth-scale 0.8 --cycles 96` (`0.7273`, null `lower` `0.8294`).
  - Oracle controls (`oracle_slab=True`): `--cycles 24` (`1.0000`), `--restart-every 24 --cycles 96` (`1.0000`, `min_scale=1.0000`), `--warmup-from 0.0 --power 1.43 --cycles 24` (`1.0000`), `--warmup-from 2.5 --power 0.5 --cycles 24` (`1.0000`), `--truth-scale 1.2 --cycles 96` (`1.1882`, null `1.1706`), `--truth-scale 0.8 --cycles 96` (`0.8117`, null `0.8294`). On merge base `240838661218`: `--cycles 24` (`0.8904`), `--cycles 96` (`0.9815`), `--truth-scale 1.2 --cycles 96` (`1.1932`), `--truth-scale 0.8 --cycles 96` (`0.8601`).
- `dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py`:
  - Merge base (`240838661218`): `indoor_no_lower` `house_scale=0.8904` (24c/`1.43 kW`), `0.9815` (96c/`1.43 kW`), `0.9937` (96c/`1.29 kW`), `1.0099` (96c/`1.15 kW`).
  - Head (`7b91060f`): `indoor_no_lower` `house_scale=1.0000` (`model_lower_U=0.0700`) on all four runs; null rows (`no_indoor`, `no_indoor_rooms`, `no_lower_sensor`) stay `updates=0`, `replays=0`, `house_scale=1.0000`.
- `dev/audit/intake/4239/repro_slab_restart.py`: `VERDICT slab_estimate=kept null_control_scale=kept` on both merge base and `7b91060f` (`path=restart floor_return_sensor=False slab_before=24.245 slab_after=24.228 kwh_before=46.23 kwh_after=46.14 scale_before=1.23 scale_after=1.23 slab_key_on_disk=True stores_on_disk=10`).
- Independent adversarial runtime probes (`ev/adv_probes_7b91060f.log`):
  - Probe 1 (persisted `slab_keep.async_flush()` across HA restart at cycle 24): Cycle 0 seeds `state.slab=31.132`, `_last_house_sample.slab=31.132`, `lower_floor=30.132 == room_temperature`; restart at cycle 24 restores `state.slab=31.904`, `_last_house_sample.slab=31.904`, `lower_floor=30.132` from cycle 23 (`32.052`) rather than resetting to `22.0` / `21.0` or bypassing `slab_keep`. (Twozone harness `--restart-every 24` drops to `0.8853` because it restarts without `async_flush()` under `SAVE_EVERY_H=1.0` and resets `house_heat_loss_scale` every 24 cycles while `async_first_seed` starts at `room+1K` below `true_slab=27.347`, already documented in PR `## Forward-carry` with `Carry: #3760`.)
  - Probe 2 (Cycle-0 `floor_return` refused for `above_room_38C` and `hot_water_run` `29.0 °C`): falls back to `async_first_seed` (`24.580 °C`) with `lower_floor_temperature=23.580 == room_temperature` in both `_current_state` and `_last_house_sample`.
  - Probe 3 (Cycle-0 with `heat_pump_heat_energy_entity` + 20-day stale `slab_keep` `33.5 °C`): rejects stale `33.5` and `22.0`, seeds `19.500 °C` (`room+1K` at `18.5 °C`) in both `_current_state` and `_last_house_sample`, progressing cleanly to `cyc1.slab=19.613`.
  - Probe 4 (`ThermalModel.lower_zone_at_rest` + `slab_prior`): finite non-zero `(r1 - r0) = -0.162500` across normal (`24.2993`), cold (`3.5766`), hot (`44.0876`), and clamped `house_heat_loss_scale=0.2` (`25.4627`); `slab_prior(prior, None)` returns `prior`, `slab_prior(prior, closed)` updates `lower_floor_temperature`.

### 2. Feature suites and targeted mutant proofs (`ev/features_model_7b91060f.log`, `ev/features_surface_7b91060f.log`, `ev/features_blocks_7b91060f.log`, `ev/mutants_7b91060f.log`)
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/features_model.py`: `ALL 204 FEATURE CHECKS (MODEL SEAM) PASSED` (`Haswell`).
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/features_surface.py`: `ALL 690 FEATURE CHECKS (surface) PASSED`.
- Scoped `tests/features.py` blocks via `tools/audit/seat/features_block.py` (`--emit-prelude` + `--prelude`):
  - `R10-DEMAND-OVERBOOK: the unsensed slab`: `ALL 17 FEATURES BLOCK PASSED` (`rc=0`)
  - `The learned heat-loss scale / #2239`: `ALL 29 FEATURES BLOCK PASSED` (`rc=0`)
  - `#3616: a floor-return reading far above`: `ALL 9 FEATURES BLOCK PASSED` (`rc=0`)
  - `R11-SEAM-learners`: `ALL 27 FEATURES BLOCK PASSED` (`rc=0`)
- `tools/audit/seat/mutant_run.py --probe --diff 240838661218ac7ac4f571b86baad9beb1ffc4a0...HEAD --cmd 'env PYTHONPATH=tests/hastub:tests:custom_components python3 tests/features_model.py'`: `15/15` targeted mutants returned `PROOF`:
  - `coordinator.py`: `6698 GUARD_OFF`, `6699 STMT_DEL`, `6710 GUARD_OFF`, `6711 STMT_DEL`, `6550 LINE_REVERT`, `5797 LINE_REVERT`, `1144 STMT_DEL`, `1147 LINE_REVERT`, `1147 STMT_DEL`, `1172 LINE_REVERT`
  - `fabric_learning.py`: `132 GUARD_OFF`, `137 RETURN_DEL`, `142 GUARD_OFF`, `156 GUARD_OFF`
  - `thermal_model.py`: `4159 RETURN_DEL`
- `PYTHONPATH=tests:tests/hastub python3 tests/mutation_table.py --carry-rows 240838661218ac7ac4f571b86baad9beb1ffc4a0 7b91060f4d249b780688ae4595e8e769a6ea7eb3`: exited `0`.

### 3. Raise justification, archscore, ratchets, and train classification (`ev/fast_ratchets_7b91060f.log`, `ev/gov_checks_7b91060f.log`)
- `git merge-tree --write-tree origin/main 7b91060f4d249b780688ae4595e8e769a6ea7eb3`: clean (`b5d1be0f7da9f9026d3e4c158b549c93759fb0ba`); `VERSION`, `manifest.json`, and `RELEASE_NOTES.md` untouched.
- `tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0017 IMPROVES` (`coord_footprint 2493 -> 2490  +0.0017`).
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16613 <= 16613`, `max_class_loc=7508 <= 7508`, `module_excess_loc=21586 <= 21586`, `seam_cut_total=416 <= 416`, `coordinator_private_reach=0 <= 0`, `recorded_at 6c144025f8a1`). Seam metrics (`MB -> 7b91060f`): `cut_learning 124 -> 125` (`xattr 94 -> 95`, `xmeth 30 -> 30`; `_async_learn_interval` adds `_last_house_sample` to `returned_state`, `coordinator._closed_carrying_lower_zone` adds `_thermal_model` and `_weather_forecast`). Payments in `## Raise justification` (`mandate #6893738184`) are real, non-gaming, and strictly needed (`fabric_learning.py` takes no `coord`; `lower_zone_at_rest` uses `ThermalModel._two_zone_rates`; `coordinator.py` shrinks `7512 -> 7508`, limiting net budget raises over `240838661218` to `+7` `class_excess_loc`, `+7` `module_excess_loc`, and `+1` `seam_cut_total`).
- `tools/policy/budget_raise_gate.py --check-body ... --head 7b91060f4d249b780688ae4595e8e769a6ea7eb3` (tested against both merge base `240838661218` and `origin/main`): `the body's arch_score figure is the measured one, dS +0.0017 IMPROVES` (`rc=0`).
- `tools/audit/seat/merge_train.py classify 7b91060f4d249b780688ae4595e8e769a6ea7eb3 --repo tvofi/heatpump_optimizer --pr 4290 --stage review`: `APPROVAL-OWED` (`rc=4`; `pending: none`, `reds: budget-raise-gate / budget-raise-gate=unread tests / nightly-status=introduced`). All CI checks in live run `49320748896` passed except `budget-raise-gate` (awaiting `@tvofi` mandate `#6893738184` approval at merge) and non-required `tests / nightly-status`.
- Governance and drift checks at `7b91060f`:
  - `tests/comment_ratchet.py`: `RESULT base=240838661218 files=229 long_units_base=2262 long_units_head=2262` (`comment_ratchet: OK`)
  - `tests/doc_claims.py`: `ALL 473 checks PASSED`
  - `tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`
  - `tests/guard_pins.py`: `ALL 602 GUARD PIN CHECKS PASSED`
  - `node tools/policy/brief_lint.mjs`: `TOTAL: 0 error(s) across 43 file(s)`
  - `tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 240838661218 (a data-file read is not seen)`
  - `tools/audit/carry_audit.py pr 4290`: `2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)` (`rc=0`)
  - `tools/audit/seat/review_carry.py 5dc41f95 7b91060f`: `CARRY` (`0 of 2 branch-only commit(s) are non-merge`)
- Non-blocking PR body wording notes (no code, test, or gate impact): `## Figures` quotes pre-merge `module_excess_loc=21588` (measured `21586` at `7b91060f`, same `+7` delta over `21579`); `## Red checks` cites `tests / replay` on `16399ca99d` without `08450c2dab` (`cpu_ratio 2.354 > 2.022`, cleared at `7b91060f`); `## Enumeration` header writes `24` matches while listing all `26` `coordinator.py` matches. Carry: dismissed: PR body wording drift only with no code or gate impact on 7b91060f
