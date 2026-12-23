Add the three Round 12 Wave 1 `D6.M2` claim-verification harnesses under `dev/audit/harnesses/` and register them in `tests/closures.json` `inert_reads` via `tools/pr/ci_predict.py --apply-inert` (per `fixer.md` step 18).

Why: round 11 examined 9,742 of 20,782 `D6.M2` claim units (`dev/audit/rounds/round11/D6/s*/REPORT.json`); the remaining behavioural prose claims lacked reusable live config-flow, coordinator, and golden-scenario harnesses. Claims whose only evidence is GitHub history stay outside D6 (no network calls, no GitHub reads).

- `dev/audit/harnesses/r12_d6_flow_claims.py`: drives `HeatPumpOptimizerConfigFlow` and `HeatPumpOptimizerOptionsFlow` live (`--list`, `--menu-tree`, `--inspect`, `--submit`, `--probe`, `--perturb`, `--json`, `--self-test`). Built-in probes: `menu_pages`, `option_rows`, `gate_visibility`, `validation_errors`, `clear_required_price_entity`, `prefill_placeholders`, `strings_step_parity`, `comfort_weight_default`. `validate_tibber_token` is stubbed so no HTTP request leaves the process. `menu_pages` takes the page list from `_OPTION_PAGES`. `prefill_placeholders` seeds one registry entity and makes both submits, so production stores the notes the refusal renders.
- `dev/audit/harnesses/r12_d6_coordinator_claims.py`: drives `HeatPumpOptimizerCoordinator` (frozen UTC clock), registered services (`ConfigEntryState.LOADED`), all six entity platforms, `pump_arbiter`, `manual_plan`, `snapshots`, `power_guard`, `wood_fuel`, `const`, and `ThermalParameters` (`--list`, `--snapshot`, `--services`, `--probe`, `--perturb`, `--json`, `--self-test`). Built-in probes: `manual_plan_window`, `snapshot_ring`, `peak_guard_hysteresis`, `echo_grace`, `observe_writes`, `return_gate`, `flow_unit_lmin`, `legionella_default`, `wood_packing_ratio`, `combi_presets`, `services_schema_parity`, `entities_by_config`, `exception_translation_keys`.
- `dev/audit/harnesses/r12_d6_golden_claims.py`: drives `tests/golden.py`'s `SCENARIOS` (50) and `coordinator_scenarios()` (6) live (`--list`, `--scenario`, `--all`, `--coord`, `--all-coord`, `--compare`, `--base` with overrides, `--compare-fixture`, `--probe`, `--perturb`, `--json`, `--self-test`). Built-in probes: `legionella_boost`, `flat_vs_extreme_prices`, `negative_prices_run`, `horizon_lengths`, `dhw_toggle`, `two_zone_outputs`, `away_setback_drop`, `capacity_peak_limit`, `cycling_cost_starts`, `external_heat_offset`, `partial_price_risk`, `coord_matrix`.
- `tests/closures.json`: 6 `inert_reads` entries (`tests/class_ratchet.py` and `tests/harness_headers.py` x 3 harnesses) written by `tools/pr/ci_predict.py --base origin/main --apply-inert`.

## Head

`a7bb28327ed81a9bc1f9fbb3829ea247e4e5992b`. Merge base with main `c2f41ca8ac4ee9382702b0d19c31ab8dfb575871`; main is not merged again, since `git merge-tree --write-tree origin/main HEAD` exits 0 at main `6502411cdb` (2026-12-23 11:48 UTC).

## Mutation proof

Each mutant is one edit to a copy of the harness, run with `--self-test`. All 12 exit 1; the unmodified control of each harness exits 0. The check named is the one that goes red.

The review's three blocks:
- flow, `labels` read from `_MENU_LABELS` again: `AttributeError: type object 'HeatPumpOptimizerOptionsFlow' has no attribute '_MENU_LABELS'`.
- flow, hand-written notes put back over what the first submit stored: `FAIL prefill_placeholders: the refusal follows a real preview and misses no placeholder` (reads 2).
- flow, `_refuse_token` returns None: `FAIL the stubbed token check refuses the submitted token` (reads `cannot_connect`).
- flow, `submit_step` never packs sections: `FAIL submit_step packs a sectioned field under its section, and --raw-submit does not`.
- flow, `unreachable_labels` always empty: `FAIL unreachable_labels is empty on the shipped menu and names a page dropped from it`.
- coordinator, `climate` dropped from `PLATFORMS`: `FAIL snapshot collects entities from every platform the integration sets up`.

The six from the first round, re-run at this head:
- flow, `_doc_field_keys` ignores sections: `FAIL _doc_field_keys includes top-level and section data keys`.
- flow, `menu_pages` perturbation neutralized: `FAIL menu_pages: perturbation moves metric (29 -> 29)`, and the unreachable-page check.
- coordinator, `ConfigEntryState.LOADED` dropped: `FAIL services invokes set_mode live against loaded entry`.
- coordinator, `observe_writes` perturbation neutralized: `FAIL observe_writes: perturbation moves metric (0 -> 0)`.
- golden, `upper_lower_max_diff_k` zeroed: `FAIL two_zone_outputs: perturbation moves metric (0.0 -> 0.0)`.
- golden, `external_heat_offset` perturbation neutralized: `FAIL external_heat_offset: perturbation moves metric (-0.1471 -> -0.1471)`.

## Null control

At main none of the three files exists, so `--self-test` fails with `[Errno 2] No such file or directory`. At the reviewed head `e5c4b69838` the flow self-test crashed on `_MENU_LABELS`, and the four broken-harness mutants above passed.

The controls inside the self-tests:
- flow: a valid comfort submit produces no errors; an unknown step raises `KeyError`; `--raw-submit` leaves a sectioned field unpacked; the shipped menu has no unreachable page; the prefill refusal misses 0 placeholders as shipped and 4 with the page's placeholders stripped.
- coordinator: an unknown preset and an unknown service raise `KeyError`.
- golden: an unknown scenario and an unknown coordinator scenario raise `KeyError`.
- every probe's value moves under its own perturbation.

## Figures

- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_flow_claims.py --self-test` -> `r12_d6_flow_claims self-test: 24 checks, 0 failed` (`menu_pages` 29 -> 28, `option_rows` 290 -> 289, `gate_visibility` 65 -> 64, `validation_errors` 9 -> 8, `clear_required_price_entity` 1 -> 0, `prefill_placeholders` 0 -> 4, `strings_step_parity` 0 -> 1, `comfort_weight_default` 5.0 -> 9.0).
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_coordinator_claims.py --self-test` -> `r12_d6_coordinator_claims self-test: 32 checks, 0 failed` (`manual_plan_window` 20.0 -> 12.0, `snapshot_ring` 8 -> 4, `peak_guard_hysteresis` 2 -> 0, `echo_grace` 3 -> 6, `observe_writes` 0 -> 1, `return_gate` 20.0 -> 15.0, `flow_unit_lmin` 1.0 -> 2.0, `legionella_default` 7.0 -> 14.0, `wood_packing_ratio` 0 -> 1, `combi_presets` 0.0 -> 150.0, `services_schema_parity` 0 -> 1, `entities_by_config` 4 -> 0, `exception_translation_keys` 0 -> 1).
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_golden_claims.py --self-test` -> `r12_d6_golden_claims self-test: 28 checks, 0 failed` (`legionella_boost` 5.0 -> 0.0, `flat_vs_extreme_prices` 43.7324 -> 0.0, `negative_prices_run` 16 -> 0, `horizon_lengths` 168 -> 144, `dhw_toggle` 7.0829 -> 0.0, `two_zone_outputs` 2.3525 -> 0.0, `away_setback_drop` -1.162 -> 3.1047, `capacity_peak_limit` 3.6 -> 7.2, `cycling_cost_starts` -4 -> 0, `external_heat_offset` -0.1471 -> -1.676, `partial_price_risk` 0.5417 -> 1.0, `coord_matrix` 134.172 -> 0.0).
- `python3 tools/audit/archscore/score.py --diff c2f41ca8ac4ee9382702b0d19c31ab8dfb575871 HEAD` -> `Architecture score: dS +0.0000 NULL`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 -c 'import sys; sys.path.insert(0, "tests"); import harness_headers; raise SystemExit(harness_headers.inline_scan())'` -> `exit 0`
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since c2f41ca8ac4e`
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-d6-harness --commits HEAD --over origin/main` -> `exit 0`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` -> `CI PREDICT: no closures, fast, governance or instrument red predicted against c2f41ca8ac4e (a data-file read is not seen)`
- `python3 tests/closure.py select --diff c2f41ca8ac4ee9382702b0d19c31ab8dfb575871` -> `MODE: SCOPED -- 2 script(s) run, 42 scoped out.` (`tests/doc_claims.py`, `tests/entities.py`).
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py` -> `ALL 476 checks PASSED`
- The three self-tests, run on the tree `git merge-tree --write-tree origin/main HEAD` writes at main `6502411cdb`: 24, 32 and 28 checks, 0 failed.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all c2f41ca8ac4ee9382702b0d19c31ab8dfb575871` -> `NO UNCLAIMED DRIFT: 57 scenario(s) checked`, `rc=0`
- `tests/entities.py` has no result at this head: under `GATE_SCOPE=auto ./tests/run.sh` it started at 11:49 UTC and was still running at 12:05 UTC, with no failure printed by then. It is left to CI. The review reads CI's `tests / fast` shards green at the previous head, and this repair changes two harness files only.

## Red checks

- `gate`: jobs 158290184259 and 158282100455, both at the previous head `e5c4b69838`, failed for one cause: each ran while run 51232439157 at that head was still being judged. That is no defect of this diff, and no detector is owed. The push of this head starts a new run.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


