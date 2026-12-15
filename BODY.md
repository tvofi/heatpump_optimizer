Addresses outside request by joonas141 (#4244, comment 7668523404).

Add optional `pv_forecast_entities` on the `solar_pv` options page so users can supply their own PV production forecast sensor(s) (`forecast`, Solcast `detailedForecast` / `detailedHourly`, or Open-Meteo `watts`), mapped by row timestamps with per-step fallback to the built-in PV model, `1440.0` min staleness gating, step-0 live meter override, replay canonicalisation (`replay_doc.py` stdlib-only), diagnostics redaction (`diagnostics.py` tuple support), lazy runtime imports in `config_flow.py` and `coordinator.py`, save-time validation, `InputHealth`-neutral state reads (`inputs.read_entity_state`), translations (`da`, `de`, `en`, `fi`, `nb`, `sv`), and documentation.

## Head

583ab21378027110688ca996ba9898a0deba67a1

Rebased/merged cleanly onto `origin/main` `f537f5b739fc7480f797ad7e8e5a57e4a70bfe46` (`10.4.10`), resolved golden/feature/budget/closure merges, repaired `tests/entities.py` (`_EC`, `_UXH`, `P2 naive_instant_zone`, `#1217` triage, `#1218` package closures), pinned all diff-added mutation sites, and added missing `tests/closures.json` entries without removals.

## Mutation proof

- `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --cmd "python3 tests/features_inputs.py" --mutant "custom_components/heatpump_optimizer/coordinator.py:9548 LINE_REVERT"`:
  `PROOF custom_components/heatpump_optimizer/coordinator.py:9548 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --scope changed --base origin/main --scripts tests/debug_collect.py,tests/features_inputs.py`: pinned all killable diff-added sites into `tests/mutation_ledger/killed_by/` (`41 pinned` + `6 pinned, 0 left unpinned`), alongside `tests/mutation_ledger/survivor_triage/pv_forecast.py/_covered_step_mean.CMP_BOUND.ba271a3f.json` (`verdict: equivalent`, 11 cases at `step_s=900.0` with 0 differences) and existing `tests/guard_pins.py` pins.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against f537f5b739fc (a data-file read is not seen)` (0 unpinned diff-added sites, 0 stale pins, 0 predicted reds).

## Null control

- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- `GOLDEN_MODE=drift GOLDEN_REF=origin/main PYTHONPATH=tests/hastub python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`; `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes` (`tests/golden/claimed_drift.txt` at `# claims-for: 10.4.10` claims only `config_flow`, while `tests/golden/coord_pv_forecast_sensor.json` exercises `pv_forecast_entities`).
- In `custom_components/heatpump_optimizer/coordinator.py:9548`, `_pv_forecast` short-circuits when `not config.enabled or (config.peak_kw <= 0 and not config.forecast_entities)`; with `pv_forecast_entities` unset, `pv_forecast` is never imported and `entry_reader` is not called.
- Post-merge verification runs: `tests/features_inputs.py` (`118/118`), `tests/config_flow_steps.py` (`922/922`), `tests/debug_collect.py` (`200/200`), `tests/features_plan.py` (`334/334`), `tests/doc_claims.py` (`473/473`), `tests/deployment_shape.py` (`ALL DEPLOYMENT SHAPE CHECKS PASSED`), `tests/arch_score_head.py` (`18/18`), `tests/replay.py --one tests/replay/synthetic-dhw-only.json` (`48` cycles, `0` failures), `replay.pv_forecast_checks()`, `tests/closure.py no-copies`, `tests/comment_ratchet.py --base origin/main`, `tests/typing_ruler.py` (`9/9` typing-ruler checks and `12/12` source checks), and `node tools/policy/policy_lint.mjs --hooks`. Full unmodified `tests/entities.py` passed 3101/3103 locally (the two failures were macOS lacking Linux `/proc/self` on `_CRV_LATE` and `#1218` missing `pv_forecast.py` in `deployment_shape.py`/`arch_score_head.py` closures, which `bfd5841b51` fixed and verified via `prod count: 144 fullcov: ['tests/arch_score_head.py', 'tests/deployment_shape.py', 'tests/entities.py']`).

## Figures

- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0150 IMPROVES` (`coord_footprint 2486 -> 2485 +0.0006`, `coordinator_multiassigned_attrs 100 -> 99 +0.0144`)
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (84 counting rules hold; 21/21 metrics pass `tests/structure_budgets.json`, zero budget raises: `class_excess_loc=16588`, `max_class_loc=7488`, `module_excess_loc=21573`, `coordinator_attrs=132`, `coordinator_multiassigned_attrs=99`, `seam_cut_total=415`)
- `PYTHONPATH=tests/hastub python3 tests/coverage_ratchet.py`: `COVERAGE RATCHET PASSED` (`pragmas 10 <= 10`; `pv_forecast.py` `170` stmts, `97%` covered by `tests/features_inputs.py` alone with missing lines `268, 273, 281, 283, 285` exercised in `tests/config_flow_steps.py`)
- `git diff --numstat origin/main...HEAD -- custom_components/heatpump_optimizer/coordinator.py`: `26` insertions, `37` deletions
- `python3 tools/audit/enumerate.py d12-cells`: covers absent and present levels for `CONF_PV_FORECAST_ENTITIES`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
