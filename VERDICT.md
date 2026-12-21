Fix review: blocked 872e317d56205b34a7a5863fa8ef2a3a550db58f regression: custom_components/heatpump_optimizer/optimizer.py:6406,6642 (single-zone valved combi store double-counted as buffer and dhw)

Round: 2 (delta review of PR #4807 from R1 head b77631ceebb10bcb2868d236038d2ad798e071ff to R2 head 872e317d56205b34a7a5863fa8ef2a3a550db58f, plus adversarial re-check of optimizer.py:6402 and related seams).
Base: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 (origin/main at base; VERSION 11.0.0).
Head: 872e317d56205b34a7a5863fa8ef2a3a550db58f (confirmed via git ls-remote origin refs/pull/4807/head).
Origin main: 89df4c1b29d87e25e92ff3b0a435cff51c461535.
Role diff (8178ae9f363ace2c6a66a59ee2322d0c08012cb7...origin/main -- dev/governance/roles/): empty.
Merge tree (git merge-tree --write-tree origin/main 872e317d56205b34a7a5863fa8ef2a3a550db58f): b315342be0fec64cad04905021d0ed23a6b6f984 (clean, rc=0).

## Blocking findings

1. `regression`: `custom_components/heatpump_optimizer/optimizer.py:6406` (`_deferred_energy_cost`) and `custom_components/heatpump_optimizer/optimizer.py:6642` (`_stored_thermal_energy`).
   - Across `b77631ceeb` and `fbcc23f575`, PR #4807 widened both buffer-tank guards (`optimizer.py:6402` and `optimizer.py:6640`) from `if p.two_zone_enabled:` to `if mixing_valve.buffer_modelled(p.two_zone_enabled, p.mixing_valve_mode):`, without updating the paired combi-store exclusion on `optimizer.py:6406` and `optimizer.py:6642`:
     `if include_dhw and not (p.dhw_store.combi and p.two_zone_enabled):`
   - `ThermalParameters.combi_tank_active` (`thermal_model.py:316-321`) requires `dhw_combi_tank_enabled and dhw_enabled and buffer_is_store and not dhw_coil_active`; `buffer_is_store` (`thermal_model.py:300-303`) requires `mixing_valve.is_throttling(mixing_valve_mode) and buffer_tank_volume >= BUFFER_STORE_MIN_VOLUME`. Neither requires `two_zone_enabled`.
   - On any single-zone throttling combi install (`two_zone_enabled=False`, `mixing_valve_mode` in `manual`/`smart_read`/`smart_write`, `buffer_tank_volume >= BUFFER_STORE_MIN_VOLUME`, `dhw_enabled=True`, `dhw_combi_tank_enabled=True`), `mixing_valve.buffer_modelled(False, mode)` is `True` while `p.dhw_store.combi and p.two_zone_enabled` is `False`. Both `_deferred_energy_cost` and `_stored_thermal_energy` therefore violate the invariant stated at `optimizer.py:6399-6400` ("a combi store already counted as the buffer is not counted again as DHW") and double-count the single combi store as both `"buffer"` and `"dhw"`.
   - Measured (`evidence/combi-double-count-probe.txt`):
     - Baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`1z_valved_combi`, `buf=dhw 55->45`, `caps={"buffer":60,"dhw":60}`, `12h`): `stored_gap=2.6680 kWh_th`, `deferred_cost=1.465107 SEK` (single-counted).
     - Head `872e317d56205b34a7a5863fa8ef2a3a550db58f` (`1z_valved_combi`, same state pair): `stored_gap=5.3360 kWh_th` (`2.0x` `0.2668 * 10 = 2.6680`), `deferred_cost=2.930214 SEK` (`2.0x` `2z_valved_combi` `1.465107 SEK`). Identical `2.0x` double-count across `manual`, `smart_read`, and `smart_write`.
     - Line `6406`/`6642` isolation (`b.buf=o.buf=45`, `b.dhw=55`, `o.dhw=45`, `include_dhw=True`, `caps={"buffer":60,"dhw":60}`): `1z_valved_combi=1.465107 SEK` vs `2z_valved_combi=0.000000 SEK`.
     - Full `optimize()` call (`1z_valved_combi`, `12h`, `out=-2.0 C`, `prices=[0.5]*12+[3.0]*12+[0.4]*12+[2.0]*12`, `s0 buf=dhw=45.0 C`): `b.buf=30.271`, `o.buf=46.414`, `b.dhw=55.000`, `o.dhw=46.414`, `dhw_cap=51.176`: `dc(include_dhw=True)=-1.572690 SEK` vs `dc(include_dhw=False)=-1.876524 SEK` (`diff=+0.303833 SEK`). Same call on `2z_valved_combi`: `diff=+0.000000 SEK`.
     - Null controls: `35L` valved (`combi_tank_active=False`, `dhw_store.combi=False`), `200L` unvalved (`combi_tank_active=False`, `dhw_store.combi=False`), `1z_valved_sep_dhw` (`combi=False`, counts both separate tanks `0.2320 + 0.2320 = 0.4640 kWh/C`).
     - No `tests/golden.py` scenario sets `two_zone=False` with a throttling `mixing_valve_mode`.
   - Required change: replace `and p.two_zone_enabled` at `optimizer.py:6406` and `optimizer.py:6642` with `and mixing_valve.buffer_modelled(p.two_zone_enabled, p.mixing_valve_mode)` (or simplify to `not p.dhw_store.combi`, since `combi_tank_active` already requires `is_throttling(mixing_valve_mode)`), and add a single-zone valved combi assertion in `tests/features_plan.py` checking parity with `two_zone_enabled=True`.

## Prior R1 blocking findings status

1. R1 `class-open` (`optimizer.py:6402`, `_deferred_energy_cost` gated on `p.two_zone_enabled`): RESOLVED.
   - `optimizer.py:6402` now reads `if mixing_valve.buffer_modelled(p.two_zone_enabled, p.mixing_valve_mode):`.
   - Stale pin `tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._deferred_energy_cost.GUARD_OFF.4fc8a9b6.json` (`"old": "        if p.two_zone_enabled:"`) was removed in `872e317d56`; sibling pin `HeatPumpOptimizer._stored_thermal_energy.GUARD_OFF.4fc8a9b6.json` remains valid because line `6621` still holds `if p.two_zone_enabled:`.
   - Isolated mutation probes on `optimizer.py:6402` (`evidence/mutation-and-freeze-probes.txt`): comment-only null control `rc=0` (`ALL 7 FEATURE CHECKS (PLAN SEAM) PASSED`); `GUARD_OFF` `rc=1` (`dc_1zv=0.803463 dc_2zv=0.803463 dc_plain=0.803463 dc_1zu=0.000000`); `LINE_REVERT` `rc=1` (`dc_1zv=0.803463 dc_2zv=1.185633 dc_plain=0.803463 dc_1zu=0.000000`).
   - Note: `1z_valved_35L` advances `buffer_tank_temperature` in `simulate_step` (`45.0 -> 27.297 C`), whereas `1z_unvalved_200L` does not (`45.0 -> 45.0 C`), matching `mixing_valve.buffer_modelled`.
2. R1 `tests-red` (`tests/features.py` frozen line budget `106229 > 106226`): RESOLVED.
   - Three wrapped lines were folded inside `#1736` without dropping `_r9egb1_cv_off` or assertions. `wc -l tests/features.py` is `106226` (matching `tests/features_frozen_budgets.json`), `features_freeze.tree_refusals(root) == []`, and the `#1736` block passed (`ALL 1 FEATURES BLOCK PASSED`).

## Notes (non-blocking)

Note: carry-missing: `card_drift.mjs` `execFileSync` 1 MiB buffer failure on `heatpump-optimizer-card.js` (1,114,050 bytes) remains dismissed in `## Forward-carry` rather than carried to a test-harness stage.
Note: pre-existing: `optimizer.py:5869` (`_replay_end_state`) still passes shipped `optimal_power` instead of received `heat_space` (outside `#4657`'s `predicted_cost` claim).
Note: ci-pending: at review snapshot (`evidence/ci-check-runs.txt`), `tests / fast (3.14, 1..4)`, `tests / mutation`, `tests / replay`, `tests / typing`, `tests / browser`, `tests / briefs`, `tests / arch-instrument`, `tests / closures`, `tests / coverage`, `governance / env-matrix`, `governance / instrument-self-tests`, `governance / policy-docs`, and one duplicate `arch-score / arch-score` run were queued or in progress. `prelude`, `cancel-superseded`, `hassfest`, `validate-hacs`, `budget-raise-gate`, `governance / wave-script`, `tests / closure-scope`, and `CodeQL` (`actions`, `javascript-typescript`, `python`) passed. `tests / nightly-status` (unrequired) completed failure and is now answered in PR body `## Red checks` (resolves R1 `Note: root-cause-unanswered`).
Note: mutation-autofix: `## Unpinned sites` lists 20 unique sites (21 mutants; `optimizer.py:2526 CMP_BOUND*2`), matching `tests/mutation_table.py` changed-line candidates minus `recorded_entries()` (`evidence/unpinned-sites-check.txt`).

## Verified checks (R1 -> R2 delta and PR scope)

- Issues `#4361`, `#4362`, `#4441`, `#4657`, `#4661`, `#4771`: delta `b77631ceeb..872e317d56` did not alter these paths (`evidence/r1-delta-and-seams.txt`). Seam sweeps confirmed:
  - `#4771` (`REASON_IDLE_FUSE`, `REASON_PREHEAT_WEATHER`, `heat_loss_factors`, `power_caps_extra`): all writers accounted for; `classify_space_steps` is the sole `preheat_weather` branch.
  - `#4657` (`paid_cost_of(`): 3 calls (`5866`, `5867`, `6117`); `5867` uses `heat_space`.
  - `#4660` (`two_zone_enabled` near `buffer`/`combi` in `optimizer.py`): line `1342` sits after `is_throttling` early return at `1338`; lines `6406` and `6642` are the blocking sites above.
- `VERSION` (`11.0.0`), `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md`: untouched.
- `tests/golden/claimed_drift.txt`: `claims-for: 11.0.0` matches `VERSION`; the 6 cited `may-drift` scenarios all exist at base (`winter_two_zone_no_dhw`, `shoulder_two_zone`, `everything_on`, `winter_two_zone_dhw`, `precip_snow`, `tariff_plus_two_zone`); `mild_windy_rain` and `cool_rainy_summer` are claimed.
- `python3 tests/structure.py`: `RC=0` (`STRUCTURE RATCHET PASSED`).
- `python3 tests/closure.py no-copies`: `RC=0` (`closure: no test file defines a symbol production also defines`).
- `python3 tools/policy/agreement_py.py --run`: `RC=0` (`RESULT divergent=0 unregistered=0 dead=0 refused=0`).
- `python3 tests/plan_view.py`: `RC=0` (`plan reason codes, price provenance and slot energy OK`).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `0 refused`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries`.
- `tests/validate.py` timed out locally at 60s; `hassfest` and `validate-hacs` passed in CI. `node tools/policy/agreement.mjs` requires `--py-json` when run standalone (`agreement_py.py --run` drives both halves).
- No new actuator hold, latch, or refusal added.
