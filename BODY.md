Adds `tests/generality_matrix.py`, a deterministic pure-Python all-pairs covering-array runner for decision 0018 `generality` coverage, and classifies it in `tests/closure.py` (`NOT_A_TEST`), `tests/run.sh`, and `tests/closures.json` without raising `tests/ci_budgets.json`.

- Dynamic axis/level discovery reads `tools/audit/enumerate.py`'s `population_axes` (zero hardcoded counts).
- Greedy deterministic IPOG generator covers all discovered levels and pairs in 73 rows (max domain 8).
- Each row shares one `harness.FakeEntry` across unit conversion, translation/HA metadata, `services.SERVICE_SCHEMA_SET_MODE`, `EntryConfig.from_mapping`, `ThermalParameters.from_config`, `grid_fee.GridFeeSchedule.from_config`, `presets.preset_from_config`/`derive`, `topology.describe_setup` (including catalog layout validity), real `HeatPumpOptimizerOptionsFlow` validators, `tests/profiles.py` curves, and `HeatPumpOptimizer.optimize` smoke bounds.
- Emits deterministic 3-column TSV witness ledgers via `--emit-ledger` (levels + pairs for `tools/audit/enumerate.py d12-cells --pairs --ledger`) and `--emit-levels-ledger` (levels for `tools/audit/product_reads.py generality --ledger`).
- Default horizon is 1h/60m (`<30s`); `--all` runs 6h/30m.
- `tests/closure.py` classifies `generality_matrix.py` in `NOT_A_TEST`; both `tests/run.sh` accounting lists skip it; `tests/closures.json` records it under the three `tests/*.py` readers (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`).

## Head

4e4a389707f0196f1eeb701447167bcadab217ef

## Mutation proof

Executed in-memory/temp-dir single-edit mutants against `tests/generality_matrix.py` (leaving the tree unmodified):

- `M1_generator_always_first_level` (`for vi, v in enumerate(vals):` -> `vals[:1]`): KILLED rc=1 (`FAIL live covering array stays compact (<= 2 * max_domain^2): rows=1088 limit=128`)
- `M2_verify_coverage_hides_missing_pairs` (return `set()` for missing pairs): KILLED rc=1 (`FAIL null control: live pair removal caught:`)
- `M3_opt_validator_skips_nan_power` (disable `np.all(np.isfinite(pw))` check): KILLED rc=1 (`FAIL null control: NaN power caught:`)
- `M4_expected_refusals_drops_price_entity` (disable `price_entity_required` expectation): KILLED rc=1 (`RESULT generality_matrix rows=73 passed=41 failed=32 accepted=13 expected_refused=28`)
- `M5_validators_skip_plumbing_errors` (disable `flow._plumbing_errors`): KILLED rc=1 (`FAIL null control: flow target with two_zone_mode=off refused even with zone keys`)
- `M6_opt_validator_skips_savings_oob` (disable `[-100.0, 100.0]` savings check): KILLED rc=1 (`FAIL null control: savings out of range caught:`)
- `M7_vertical_growth_dropped` (`pending = sorted(uncovered)` -> `pending = []`): KILLED rc=1 (`FAIL enumerate.py d12-cells --pairs accepts emitted ledger: rc=0 matched=27701`)

Summary: `MUTATION_SUMMARY killed=7/7`.

## Null control

- At merge base `d7de0b05fb22349f9b7c58a4119450266cc92116`, `dev/audit/yardstick/round12/EVALUATION.json` records `RESULT read=generality universe=27719 examined=3 levels=3 pairs=0 reached-only=3`.
- In `tests/generality_matrix.py --self-test` (25 arms, rc 0): dropping a row holding a unique pair is caught by `verify_coverage`; invalid combinations (`price_source=entity` without `CONF_PRICE_ENTITY`, `valve_write_target=flow` with `two_zone_mode=off` and zone keys present, non-selectable `slab_shunt` layout, inverted comfort band, bogus power/flow/temp/energy units, `invalid_mode`) are refused; NaN, negative, over-max power, and out-of-range savings are caught.
- In `tools/audit/product_reads.py generality` on a 4-level sample (`layout=no_valve`, `mixing_valve_mode=manual`, `price_source=entity`, `two_zone_mode=auto`), `two_zone_mode=auto` cycled to `off` with no zone keys stays `reached-only` (does not flip `two_zone_enabled`), confirming the check does not fabricate motion.

## Figures

- `python3 tools/audit/check_scopes.py --repo . --population`: `LEVELS: 236`, `PAIRS: 27477`, `NO-READ AXES: 0` (94 expanded axes, max domain 8).
- `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py --self-test`: `SELF-TEST passed (25 arms)` (rc 0).
- `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py --emit-ledger <tmp>/witness.tsv --emit-levels-ledger <tmp>/levels.tsv`: `RESULT generality_matrix rows=73 passed=73 failed=0 accepted=13 expected_refused=60 levels=236/236 pairs=27477/27477 missing_levels=0 missing_pairs=0 horizon_h=1 step_min=60 elapsed_s=10.52` (rc 0).
- Refusal breakdown across the 60 `expected_refused` rows (rows may carry multiple refusals): `51 topology_layout=layout_invalid_for_plant`, `32 price_entity=price_entity_required`, `25 mixing_valve_write_target_kind=flow_target_needs_two_zone`, `13 <ACCEPTED>`.
- `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py --all`: `RESULT generality_matrix rows=73 passed=73 failed=0 accepted=13 expected_refused=60 levels=236/236 pairs=27477/27477 missing_levels=0 missing_pairs=0 horizon_h=6 step_min=30 elapsed_s=59.57` (rc 0).
- `python3 -I tools/audit/enumerate.py d12-cells --pairs --ledger <tmp>/witness.tsv`: `matched=27713 not_run=6 total=27719` (rc 0; the 6 `not run` rows are the 5 blueprint surfaces and 1 card surface).
- `python3 -I tools/audit/product_reads.py generality --ledger <tmp>/sample_levels_real.tsv --repo . --jobs 2`: `RESULT read=generality universe=27719 examined=6 levels=3 pairs=3 reached-only=1`, `configurations=219`, `checks with no recorded configuration=0` (rc 0). Note: the full 195-observable `levels.tsv` sweep was not executed in-turn; `product_reads.py` currently has observables for 195/236 levels (16,345/27,477 entry-observable pairs, excluding profile axes and stub-unobservable unit/language/version/operation_mode/flow_range axes).
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: rc 0.
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0` (rc 0).
- `python3 tests/closure.py selftest`: `ALL 137 closure shrink pins PASSED` (rc 0).
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py`: `RESULT base=b2b4acd4708e files=244 long_units_base=2251 long_units_head=2251`, `ALL 476 checks PASSED` (rc 0).
- `python3 tests/closure.py select --diff d7de0b05fb22349f9b7c58a4119450266cc92116 --workdir <tmp>`: `MODE: FULL` (`reason: tests/closure.py changes the gate itself, so every closure is suspect`). Full `tests/run.sh` is left to CI per `dev/governance/roles/fixer.md` step 5; `tests/run.sh` accounting checks verified directly (`ALL_WIRED_OK`, `ENTITIES_ACCOUNTING_OK wired= 27 nt= 28`, `orphans: []`, `inert_violations: []`).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against d7de0b05fb22` (rc 0).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD` (rc 0).

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
