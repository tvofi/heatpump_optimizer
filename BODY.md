Route scenario-savings unit scaling, scenario currency mismatch, hybrid cost coercion, and hybrid/wood heat-price comparison through their owning helpers, remove duplicate/dead code (`hybrid_source._finite`, `hybrid_source._pump_heat_costs`), add behavioural pins for `scenario_savings`, `scenario_offer`, and `room_source`, and register P2 owner checks for `D7-k3-2` and `D7-k3-7` in `tests/entities.py`.

Closes #4700
Closes #4701
Closes #4702
Closes #4705
Closes #4708

### Alternatives considered
- Keep partial unit table in `scenario_offer._scale_stat_value` and add missing branches: rejected, keeps two unit tables drifting from `const.py` / `inputs.normalize_*`.
- Keep `scenario_offer._pump_heat_costs` / `hybrid_source._pump_heat_costs` as a delegating wrapper: rejected, `archscore --diff origin/main` flagged `dead_members 0 -> 1`; removed wrapper and updated callers/tests to call `heat_price.heat_prices` directly.
- Put `currency_mismatch` in `currency.py`: rejected, `#4701` assigns ownership to `scenario_savings` and `scenario_offer` already imports `scenario_savings`; avoids touching shared `currency.py` across sibling R12 money groups.
- Keep `hybrid_source._finite` refusing text: rejected, contradicts `setup_summary` (`finite_float`) and raises `OverflowError` on large integers (`10**400`).

### D12 combination matrix
- Unit scaling (`#4702`): power (`W`, `kW`, `MW`, `mW`, `None`, `""`, `kVA`), energy (`Wh`, `kWh`, `MWh`, `None`, `""`, `kJ`), temperature (`°C`, `C`, `degC`, `°F`, `F`, `degF`, `K`, `None`, `""`), plus non-model `dst` (`bar`->`bar`, `psi`->`bar`) and `_extract_series` overflow (`1e308 MW`) — all tested in `R12-SCEN-UNIT-1`.
- Currency mismatch (`#4701`): 5 units (`SEK/kWh`, `EUR/kWh`, `öre/kWh`, `NOK/kWh`, `€/kWh`) x 5 factors (`1.0`, `1.0+1e-13`, `1.0+1e-9`, `0.09`, `11.5`) across all 3 seams (`validate_entity_selection`, `_entity_price_check`, `_hourly_entity_status`), plus invalid factors (`0.0`, `-1.0`, `nan`, `inf`) — all tested in `R12-SCEN-CUR-1`.
- Hybrid heat-price comparison (`#4708`): near-tie and far-from-tie steps, non-finite/non-positive COPs (`inf`, `nan`, `0.0`), missing/nan prices in `wood_fuel.cheaper_steps` — tested in `R12-HYB-CMP-1`.
- Hybrid cost coercion (`#4705`): 11 probes (`0.25`, `0`, `3`, `"0.25"`, `" 1.5 "`, `nan`, `inf`, `True`, `None`, `"abc"`, `10**400`) across `setup_summary` and `cost_per_kwh`, plus string config values in `_available_step` — tested in `R12-HYB-COST-1`.

## Head

`c28bc29a979e916f3c3ffaea73e7fb1759e62d7c` (measured 2026-12-23T02:21Z against `origin/main` `c2f41ca8ac4ee9382702b0d19c31ab8dfb575871`, which merges without conflict) builds on the pin bot's head `5a6f26805e` (on top of `d78ba59519cf4eb91722415ad368828f2e3193c4`), kept by merge. The repair: `wood_fuel.cheaper_steps` pairs the schedule with the pump cost by `zip`, and `tests/wood_advisor.py` pins the exact tie and the shortest-list length; one mutant is triaged as equivalent; two pins that named the replaced `cheaper_steps` lines go and their two successors are pinned.

`d78ba59519cf4eb91722415ad368828f2e3193c4` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4842.md`. The authored code head is `810a3751003bf8a11afab539fc248fc9bc0b579a`.

`3e613b742401df4fdf2313ac11a58b717e403dcf` merges origin/main `7aaeca63f4` into the authored code head `810a3751003bf8a11afab539fc248fc9bc0b579a` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

810a3751003bf8a11afab539fc248fc9bc0b579a (measured against `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, 2026-12-21T19:02Z)

## Mutation proof

Failing tests written and run before production edits:
- `tests/features_model.py`: `FAIL R12-HYB-CMP-1 (#4708) [disagree=[1, 2, 6]]` and `FAIL R12-HYB-COST-1 (#4705) [bad=[('0.25', 0.25, None), (' 1.5 ', 1.5, None), (10**400, None, 'RAISE:OverflowError')] has_finite=True]`.
- `tests/features_surface.py`: `FAIL R12-SCEN-UNIT-1 (#4702)` (12/22 unit probes mismatched) and `FAIL R12-SCEN-CUR-1 (#4701) [mm=None]`.

Mutant probes on identical code/test tree `7b57418e1c6fba70a5f03d76ca18c1e434b9477d` (`810a3751003bf8a11afab539fc248fc9bc0b579a` only deleted 25 stale `tests/mutation_ledger/killed_by/` JSONs; `mutant_run.py --probe --diff origin/main...HEAD`):
- `PROOF custom_components/heatpump_optimizer/hybrid_source.py:453 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/scenario_offer.py:344 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/scenario_offer.py:182 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- Hand mutant for `#4705` (replacing `finite_float` with the old `_finite` body inside `hybrid_source.cost_per_kwh`): `FAIL R12-HYB-COST-1 (#4705)` (`1 of 325 FEATURE CHECKS (MODEL SEAM) FAILED`).
- At the repair commit, `mutant_run.py --probe --diff 7aaeca63f4714c93fc586e68efb0b3bde8ec762a...HEAD --cmd 'python3 tests/wood_advisor.py'`:
  - `PROOF custom_components/heatpump_optimizer/wood_fuel.py:204 CMP_BOUND: killed by tests/wood_advisor.py, which the diff changed; green on the head and on an inert edit` (this bound survived before the exact-tie check)
  - `PROOF custom_components/heatpump_optimizer/wood_fuel.py:205 CONST_SWAP: killed by tests/wood_advisor.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/wood_fuel.py:202 CONST_SWAP: killed by tests/wood_advisor.py, which the diff changed; green on the head and on an inert edit`

## Null control

- Baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` harness readings (harnesses from `refs/heads/r12pre/find/D7-k3`):
  - `M5_currency_owners.py`: `rule_copies=3 seams`, `inline_copies=3 seams`, `shared_helper_callers=0 seams`, `disagreements=0 probes`.
  - `M8-B_parse_agreement.py`: `disagreements_unit=12 cells` (10/22 agree), `disagreements_hybrid_cost=2 cells` (8/10 agree), `hybrid_source._finite` raises `OverflowError` on `10**400`.
  - `M8-C_physics_money_agreement.py`: `seams_heat_price=6 sites`, `source_label_disagreements=3 probes` (`source_label_disagreements_null=0 probes`), `disagreements=58 probes`.
- P2 rules in `tests/entities.py` (`scenario_currency_mismatch`, `scenario_stat_unit_scale`): verified 0 stray hits on head and `True` on both planted violations (`ent_cur != feed_currency and abs(factor - 1.0) < 1e-12`, `v * 0.001 if u == 'Wh' else v`).
- Non-configured installs: scenario-savings and hybrid-source paths remain gated by `scenario_savings_enabled` / `offered(config)` with zero changes to `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json`.

## Figures

- Scoped gate, `MODE: SCOPED -- 38 script(s) run, 6 scoped out`: 37 scripts exited 0, `tests/stress.py` was not run (a pull-request run skips it by name, #3885). `tests/entities.py` (`ALL 3256 ENTITY CHECKS PASSED`) and `tests/harness_headers.py` ran at the head; the others ran at `499bc09cb397da3df389915ba0cf80738c8187f5`, which differs from the head only in `tests/mutation_ledger/` rows. The host restarted during the `run.sh` run, so the scripts it had not finished were run one by one with the same environment — `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`, then `python3 tests/<script>.py`
- Typing ruler: `errors` 1 and `by_code[operator]` 1 at `d78ba59519cf4eb91722415ad368828f2e3193c4` (the error is in `wood_fuel.py`), `ALL 9 typing-ruler checks PASSED` at the repair commit, no `type: ignore` added and `tests/typing_budgets.json` untouched — `python tests/typing_ruler.py --mypy` in a venv of `tests/requirements-typing.txt`, as `tests.yml`'s `typing` job runs it
- `Architecture score: dS +0.0000 NULL` — `python3 tools/audit/archscore/score.py --diff origin/main`
- `STRUCTURE RATCHET PASSED` (all 21 rows ok; `module_excess_loc 21584 <= 21584`, `dead_top_level_symbols 0 <= 0`, `seam_cut_total 416 <= 416`) — `python3 tests/structure.py`
- `closure: no test file defines a symbol production also defines` — `python3 tests/closure.py no-copies`
- `M5_currency_owners`: `rule_copies=3 seams`, `inline_copies=0 seams`, `shared_helper_callers=3 seams`, `disagreements=0 probes` (was `inline_copies=3`, `shared_helper_callers=0`) — `PYTHONPATH=tests/hastub python3 $EXPORT/harness/M5_currency_owners.py --repo .` (sha1 `b3bddb9d8724490b8e7402bad836b2702798684b`, `refs/heads/r12pre/find/D7-k3` `1d6300f827f3592581a98579f4d6cdba77e596db`)
- `M8-C`: `seams_heat_price=4 sites`, `source_label_disagreements=0 probes`, `source_label_disagreements_null=0 probes`, `disagreements=55 probes` (was `seams_heat_price=6`, `source_label_disagreements=3`, `disagreements=58`) — `PYTHONPATH=tests/hastub python3 $EXPORT/harness/M8-C_physics_money_agreement.py --repo .` (sha1 `ea09d11362c00127700bc1f808d7c7ef1303de58`, `refs/heads/r12pre/find/D7-k3` `1d6300f827f3592581a98579f4d6cdba77e596db`)
- `M8-B` ported companion (because `hybrid_source._finite` was deleted as specified by `#4705`; baseline harness sha1 `38dd86d4f64ce6d38a68cc2bc4dbcae40261ad60`): `unit_disagreements_after=0 cells` (was 12), `hybrid_cost_disagreements_after=0 cells` (was 2), `hybrid_has_finite_after=False` — `PYTHONPATH=tests/hastub python3 tests/features_surface.py` and `PYTHONPATH=tests/hastub python3 tests/features_model.py`
- Targeted test results: `ALL 334 FEATURE CHECKS (MODEL SEAM) PASSED` (`PYTHONPATH=tests/hastub python3 tests/features_model.py`), `ALL 847 FEATURE CHECKS (surface) PASSED` (`PYTHONPATH=tests/hastub python3 tests/features_surface.py`), `ALL 167 FEATURE CHECKS (inputs) PASSED` (`PYTHONPATH=tests/hastub python3 tests/features_inputs.py`), `ALL 30 wood-advisor checks PASSED` (`PYTHONPATH=tests/hastub python3 tests/wood_advisor.py`).
- Static predictor: `CI PREDICT: no closures, fast, governance or instrument red predicted against 8178ae9f363a` — `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`
- Unpinned sites inventory before patch (`--list-unpinned` at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`): `scenario_savings=78/174`, `scenario_offer=32/122`, `room_source=32/196`, `process_plant=0/46` (`ledger_unpinned_sites=142`) — `PYTHONPATH=tests/hastub python3 $EXPORT/harness/M5_pin.py --repo . --modules scenario_savings,scenario_offer,room_source,process_plant --list-unpinned` (sha1 `1477288e5229db2adb9b3bbb0f19b239ea84f75b`, `refs/heads/r12pre/find/D7-k3` `1d6300f827f3592581a98579f4d6cdba77e596db`).

## Unpinned sites

none left: `MUTATION TABLE PASSED`, 648 unpinned sites against 654 at the ratchet base, none added by the diff — `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --base origin/main --max 0`.

- 15 sites pinned by `mutation-autofix` in `5a6f26805e` (`heat_price.py`, `hybrid_source.py`, `scenario_offer.py`, `scenario_savings.py`).
- `custom_components/heatpump_optimizer/wood_fuel.py:201 CLAMP_DROP` and `custom_components/heatpump_optimizer/wood_fuel.py:204 CMP_BOUND`: pinned, killed by `tests/wood_advisor.py` — `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/wood_advisor.py` (`2 pinned, 0 left unpinned`; its comment-only null control survived).
- `custom_components/heatpump_optimizer/scenario_savings.py:145 CMP_BOUND` (`abs(f - 1.0) < 1e-12` to `<=`): survived the CI lane, triaged `equivalent` under `tests/mutation_ledger/survivor_triage/`. The arms differ only at a distance of exactly 1e-12, and no double lies there: the subtraction is exact near 1.0, its result is a multiple of 2**-53, and 1e-12 is not.

## Red checks

- `tests / typing` at `d78ba59519cf4eb91722415ad368828f2e3193c4`: `errors` 0 to 1, `by_code[operator]` 0 to 1. `wood_fuel.cheaper_steps` compared `raw[i]` after testing `raw[i] is not None`, and mypy does not narrow an index by a variable. Fixed at the head by binding the value with `zip`. The cheaper detector already exists: `tests/typing_ruler.py --mypy` with `HPO_TYPING_PYTHON` naming a pinned venv, about half a minute; it was not run before the first handoff.
- `tests / mutation` at `d78ba59519cf4eb91722415ad368828f2e3193c4`: 19 added sites had no pin. Answered at the head by the dispositions under `## Unpinned sites`. The cheaper detector already exists, `prepr.sh` step 6d, which named them before the first handoff.
- `gate`: red as the umbrella over the two above.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
