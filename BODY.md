Add the three Round 12 Wave 1 `D6.M2` claim-verification harnesses under `dev/audit/harnesses/` and register them in `tests/closures.json` `inert_reads` via `tools/pr/ci_predict.py --apply-inert` (per `fixer.md` step 18).

Why: round 11 examined 9,742 of 20,782 `D6.M2` claim units (`dev/audit/rounds/round11/D6/s*/REPORT.json`); the remaining behavioural prose claims lacked reusable live config-flow, coordinator, and golden-scenario harnesses. Claims whose only evidence is GitHub history stay outside D6 (no network calls, no GitHub reads).

- `dev/audit/harnesses/r12_d6_flow_claims.py`: drives `HeatPumpOptimizerConfigFlow` and `HeatPumpOptimizerOptionsFlow` live (`--list`, `--menu-tree`, `--inspect`, `--submit`, `--probe`, `--perturb`, `--json`, `--self-test`). Built-in probes: `menu_pages`, `option_rows`, `gate_visibility`, `validation_errors`, `clear_required_price_entity`, `prefill_placeholders`, `strings_step_parity`, `comfort_weight_default`. `validate_tibber_token` is stubbed so no HTTP request leaves the process.
- `dev/audit/harnesses/r12_d6_coordinator_claims.py`: drives `HeatPumpOptimizerCoordinator` (frozen UTC clock), registered services (`ConfigEntryState.LOADED`), all six entity platforms, `pump_arbiter`, `manual_plan`, `snapshots`, `power_guard`, `wood_fuel`, `const`, and `ThermalParameters` (`--list`, `--snapshot`, `--services`, `--probe`, `--perturb`, `--json`, `--self-test`). Built-in probes: `manual_plan_window`, `snapshot_ring`, `peak_guard_hysteresis`, `echo_grace`, `observe_writes`, `return_gate`, `flow_unit_lmin`, `legionella_default`, `wood_packing_ratio`, `combi_presets`, `services_schema_parity`, `entities_by_config`, `exception_translation_keys`.
- `dev/audit/harnesses/r12_d6_golden_claims.py`: drives `tests/golden.py`'s `SCENARIOS` (50) and `coordinator_scenarios()` (6) live (`--list`, `--scenario`, `--all`, `--coord`, `--all-coord`, `--compare`, `--base` with overrides, `--compare-fixture`, `--probe`, `--perturb`, `--json`, `--self-test`). Built-in probes: `legionella_boost`, `flat_vs_extreme_prices`, `negative_prices_run`, `horizon_lengths`, `dhw_toggle`, `two_zone_outputs`, `away_setback_drop`, `capacity_peak_limit`, `cycling_cost_starts`, `external_heat_offset`, `partial_price_risk`, `coord_matrix`.
- `tests/closures.json`: 6 `inert_reads` entries (`tests/class_ratchet.py` and `tests/harness_headers.py` x 3 harnesses) written by `tools/pr/ci_predict.py --base origin/main --apply-inert`.

## Head

5d6a13a1c923c2ac4bdf1af16644b4f5c208eeb4

## Mutation proof

Hand-applied in-memory mutations run against `--self-test` (all 6 killed, exit 1):
- `dev/audit/harnesses/r12_d6_flow_claims.py` (drop `sections.<group>.data` lookup in `_doc_field_keys`): `rc=1`, `FAIL _doc_field_keys includes top-level and section data keys (['top']) | r12_d6_flow_claims self-test: 20 checks, 1 failed` (initially survived at 19 checks; killed after pinning `_doc_field_keys`).
- `dev/audit/harnesses/r12_d6_flow_claims.py` (neutralize `menu_pages` perturbation): `rc=1`, `FAIL menu_pages: perturbation moves metric (29 -> 29) | r12_d6_flow_claims self-test: 19 checks, 1 failed`.
- `dev/audit/harnesses/r12_d6_coordinator_claims.py` (drop `ConfigEntryState.LOADED` in `_seed_coordinator`): `rc=1`, `FAIL services invokes set_mode live against loaded entry (no_loaded_config_entry) | r12_d6_coordinator_claims self-test: 31 checks, 1 failed`.
- `dev/audit/harnesses/r12_d6_coordinator_claims.py` (neutralize `observe_writes` perturbation): `rc=1`, `FAIL observe_writes: perturbation moves metric (0 -> 0) | r12_d6_coordinator_claims self-test: 31 checks, 1 failed`.
- `dev/audit/harnesses/r12_d6_golden_claims.py` (zero out `upper_lower_max_diff_k`): `rc=1`, `FAIL two_zone_outputs: perturbation moves metric (0.0 -> 0.0) | r12_d6_golden_claims self-test: 28 checks, 1 failed`.
- `dev/audit/harnesses/r12_d6_golden_claims.py` (neutralize `external_heat_offset` perturbation): `rc=1`, `FAIL external_heat_offset: perturbation moves metric (-0.1471 -> -0.1471) | r12_d6_golden_claims self-test: 28 checks, 1 failed`.

## Null control

Before adding the files, running `python3 dev/audit/harnesses/r12_d6_{flow,coordinator,golden}_claims.py --self-test` failed with `[Errno 2] No such file or directory` on all three. At HEAD, each harness self-test includes explicit null controls:
- `r12_d6_flow_claims.py`: valid comfort submit produces no errors; unknown step raises `KeyError`; every probe's `--perturb` moves its measured value.
- `r12_d6_coordinator_claims.py`: unknown preset and unknown service raise `KeyError`; every probe's `--perturb` moves its measured value.
- `r12_d6_golden_claims.py`: unknown scenario and unknown coordinator scenario raise `KeyError`; every probe's `--perturb` moves its measured value.

## Figures

- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_flow_claims.py --self-test` -> `r12_d6_flow_claims self-test: 20 checks, 0 failed` (`menu_pages` 29 -> 28, `option_rows` 290 -> 289, `gate_visibility` 65 -> 64, `validation_errors` 9 -> 8, `clear_required_price_entity` 1 -> 0, `prefill_placeholders` 2 -> 4, `strings_step_parity` 0 -> 1, `comfort_weight_default` 5.0 -> 9.0).
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_coordinator_claims.py --self-test` -> `r12_d6_coordinator_claims self-test: 31 checks, 0 failed` (`manual_plan_window` 20.0 -> 12.0, `snapshot_ring` 8 -> 4, `peak_guard_hysteresis` 2 -> 0, `echo_grace` 3 -> 6, `observe_writes` 0 -> 1, `return_gate` 20.0 -> 15.0, `flow_unit_lmin` 1.0 -> 2.0, `legionella_default` 7.0 -> 14.0, `wood_packing_ratio` 0 -> 1, `combi_presets` 0.0 -> 150.0, `services_schema_parity` 0 -> 1, `entities_by_config` 4 -> 0, `exception_translation_keys` 0 -> 1).
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_golden_claims.py --self-test` -> `r12_d6_golden_claims self-test: 28 checks, 0 failed` (`legionella_boost` 5.0 -> 0.0, `flat_vs_extreme_prices` 43.7324 -> 0.0, `negative_prices_run` 16 -> 0, `horizon_lengths` 168 -> 144, `dhw_toggle` 7.0829 -> 0.0, `two_zone_outputs` 2.3525 -> 0.0, `away_setback_drop` -1.162 -> 3.1047, `capacity_peak_limit` 3.6 -> 7.2, `cycling_cost_starts` -4 -> 0, `external_heat_offset` -0.1471 -> -1.676, `partial_price_risk` 0.5417 -> 1.0, `coord_matrix` 134.172 -> 0.0).
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 HEAD` -> `Architecture score: dS +0.0000 NULL`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 -c 'import sys; sys.path.insert(0, "tests"); import harness_headers; raise SystemExit(harness_headers.inline_scan())'` -> `exit 0` (`INLINE_SCAN OK`)
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 8178ae9f363a`
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-harn-d6-m2 --commits HEAD --over origin/main` -> `exit 0`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` -> `CI PREDICT: no closures, fast, governance or instrument red predicted against 8178ae9f363a (a data-file read is not seen)`
- `python3 tests/closure.py select --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` -> `MODE: SCOPED -- 2 script(s) run, 42 scoped out.` (`tests/doc_claims.py`, `tests/entities.py`).
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py` -> `ALL 476 checks PASSED`
- `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components python3 tests/entities.py` -> timed out at the 600s command cap (`rc=-1` after 592s, progressing past `gate_lock`, `closures-autofix`, `stamp`, `Tibber`); left to CI. Direct `tests/closures.json` check confirmed valid JSON and all 6 `r12_d6_*` `inert_reads` entries under `tests/class_ratchet.py` and `tests/harness_headers.py`.
- Note on live baseline finding exposed by `r12_d6_flow_claims.py --probe prefill_placeholders --json`: on `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, `device_prefill` refusal form omits placeholders `backup_heater_type` and `found` (missing count 2 on refusal, 0 on initial render).

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
