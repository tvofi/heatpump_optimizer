Route scenario-savings unit scaling, scenario currency mismatch, hybrid cost coercion, and hybrid/wood heat-price comparison through their owning helpers, remove duplicate/dead code (`hybrid_source._finite`, `hybrid_source._pump_heat_costs`), add behavioural pins for `scenario_savings`, `scenario_offer`, and `room_source`, and register P2 owner checks for `D7-k3-2` and `D7-k3-7` in `tests/entities.py`.

Closes #4701
Closes #4702
Closes #4705
Closes #4708

The unpinned-site residue stays open. Refs #4700.

### Review round 1, point by point

The verdict is `verdict.md` on `refs/heads/probe/rev-4842-0705be6a`, measured at `24f868b24820a04685caf64474847012704322b1`.

- **1, `_month_coverage` `and` to `or`, and `or` to `and`**: `R12-SCEN-PIN-2` now drives 2 scenario hours against 5 eligible and 10 settled, so no arm reaches the clamp at 1.0. Both mutants die. See `## Mutation proof`.
- **1, the `_external_installed` caller guard in `async_maybe_offer_external_integration`**: `R12-SCEN-PIN-3` offers on the same install with and without `nuclear_whatif`. The mutant dies.
- **1, `_resolve_entity_price` `if entity_state is None`**: triaged `equivalent` under `tests/mutation_ledger/survivor_triage/`; the mutant survives, as the triage says it must.
- **2, `wood_fuel._scan_wood_night`**: fixed. It prices pump heat through `heat_price.raw_heat_prices` and skips a step that owner returns `None` for.
- **2, `dhw_planner._plan_dhw_min_cost` and `optimizer.row_cost`**: left as they are, with the reason under `### Heat-price sites`.
- **3, the ledger rule**: 135 sites were unpinned in the four modules at the reviewed head, 73 are now: `scenario_savings` 31, `scenario_offer` 13, `room_source` 29, `process_plant` 0. All 134 sites left after the triage row were driven; the 73 are the survivors, not undriven sites. This pull request says `Refs #4700`, not `Closes`.
- **Finding, `_extract_series` display units**: not introduced here and not changed here; the review carries it to #4732.

### Heat-price sites

The rule is the finder's `M8-C --list`, `seams_heat_price`. It returned 4 sites at the reviewed head and returns 3 now.

- `heat_price.raw_heat_prices`: the owner.
- `dhw_planner._plan_dhw_min_cost`: an objective term of a linear program over the whole horizon. It has no guard, and a step cannot be skipped there without changing the horizon.
- `optimizer.row_cost`: a scalar refill price (a percentile of the horizon's prices) over the terminal COP. It has no guard, and it has no step to skip.
- The last two get finite prices from the coordinator. `_known_prices_for` reads each published row through `price_model._raw_value`, which drops a non-finite one; `_price_series` returns nothing, and no solve starts, when no row covers now; the tail comes from bounded learned shapes; the grid fee and the export price are read through `finite_float`. A new check in `tests/finite_boundary.py` drives eight bad values through the row, the fee entity and the export entity, and requires a finite price series. It fails when `_known_prices_for` stops filtering.
- Residue: the guarantee is about non-finite inputs. Finite prices large enough to overflow a sum are not covered.

### Alternatives considered
- Guard the two solver terms as well: rejected, it would be a second copy of a rule the ingress already enforces, on a path no input reaches.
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

`074c591f82744e0bb32f7ad489fc309450c3824d` (measured 2026-12-23T06:43Z against `origin/main` `d61fb33c08b266c1ac2491076769d8ee5d32e895`, which merges without conflict) is review round 2 on top of `24f868b24820a04685caf64474847012704322b1`. It changes `wood_fuel._scan_wood_night`, `tests/wood_advisor.py`, `tests/features_surface.py`, `tests/finite_boundary.py` and mutation-ledger rows. The paragraphs below describe the earlier heads.

`24f868b24820a04685caf64474847012704322b1` merges the authored code head `c28bc29a979e916f3c3ffaea73e7fb1759e62d7c`.

`c28bc29a979e916f3c3ffaea73e7fb1759e62d7c` (measured 2026-12-23T02:21Z against `origin/main` `c2f41ca8ac4ee9382702b0d19c31ab8dfb575871`, which merges without conflict) builds on the pin bot's head `5a6f26805e` (on top of `d78ba59519cf4eb91722415ad368828f2e3193c4`), kept by merge. The repair: `wood_fuel.cheaper_steps` pairs the schedule with the pump cost by `zip`, and `tests/wood_advisor.py` pins the exact tie and the shortest-list length; one mutant is triaged as equivalent; two pins that named the replaced `cheaper_steps` lines go and their two successors are pinned.

`d78ba59519cf4eb91722415ad368828f2e3193c4` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4842.md`. The authored code head is `810a3751003bf8a11afab539fc248fc9bc0b579a`.

`3e613b742401df4fdf2313ac11a58b717e403dcf` merges origin/main `7aaeca63f4` into the authored code head `810a3751003bf8a11afab539fc248fc9bc0b579a` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

810a3751003bf8a11afab539fc248fc9bc0b579a (measured against `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, 2026-12-21T19:02Z)

## Mutation proof

Round 2. The failing check first: `R12-WOOD-NIGHT-1` on the unfixed `_scan_wood_night` printed `FAIL ... [{'None': ((0, True), 'skip'), 'nan': ((0, True), 'skip'), ...}]`, the reviewer's `ev/wood_night_probe.txt` case.

- `PROOF custom_components/heatpump_optimizer/wood_fuel.py:287 GUARD_OFF: killed by tests/wood_advisor.py, which the diff changed; green on the head and on an inert edit` — `mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --cmd 'python3 tests/wood_advisor.py'`
- Hand mutants, each one exact-text edit in its own `git archive` copy:
  - the fix's own revert (`finite_float(price, 0.0) / cop` in `_scan_wood_night`): `FAIL R12-WOOD-NIGHT-1`
  - `_month_coverage`, `eligible_h > 0 and key == open_m` to `or`: `FAIL R12-SCEN-PIN-2`
  - `_month_coverage`, `other_basis or denom <= 0` to `and`: `tests/features_surface.py` stops on the division by zero, rc 1
  - `async_maybe_offer_external_integration`, `if not await _external_installed(hass)` to `if False`: `FAIL R12-SCEN-PIN-3`
  - `coordinator._known_prices_for` keeping non-finite rows: both new `tests/finite_boundary.py` checks fail
  - `_resolve_entity_price`, `if entity_state is None` to `if False`: survives, triaged `equivalent`

Round 1:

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

- Round 2: `_scan_wood_night` answers the same as at `24f868b24820a04685caf64474847012704322b1` on 20000 seeded random plans whose prices are all finite (1 to 60 steps, negative prices, zero and negative COPs, short COP lists). The digest of the 20000 results is `20ebea2551880e6f2d5bb9b96c662250e11ade9f` at both ends, and all four combinations of its two answers occur. `R12-WOOD-NIGHT-1` also holds a known cheap, free, negative and dear price to their old advice.
- Baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` harness readings (harnesses from `refs/heads/r12pre/find/D7-k3`):
  - `M5_currency_owners.py`: `rule_copies=3 seams`, `inline_copies=3 seams`, `shared_helper_callers=0 seams`, `disagreements=0 probes`.
  - `M8-B_parse_agreement.py`: `disagreements_unit=12 cells` (10/22 agree), `disagreements_hybrid_cost=2 cells` (8/10 agree), `hybrid_source._finite` raises `OverflowError` on `10**400`.
  - `M8-C_physics_money_agreement.py`: `seams_heat_price=6 sites`, `source_label_disagreements=3 probes` (`source_label_disagreements_null=0 probes`), `disagreements=58 probes`.
- P2 rules in `tests/entities.py` (`scenario_currency_mismatch`, `scenario_stat_unit_scale`): verified 0 stray hits on head and `True` on both planted violations (`ent_cur != feed_currency and abs(factor - 1.0) < 1e-12`, `v * 0.001 if u == 'Wh' else v`).
- Non-configured installs: scenario-savings and hybrid-source paths remain gated by `scenario_savings_enabled` / `offered(config)` with zero changes to `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json`.

## Figures

Round 2, at the head unless a line says otherwise:

- `M8-C`: `seams_heat_price` 4 sites at `24f868b24820a04685caf64474847012704322b1`, 3 at the head; `source_label_disagreements` 0 and 0, its null 0 and 0, `disagreements` 55 and 55 — the `M8-C` command below with `--list`
- `M5_pin.py --list-unpinned`: 135 sites at `24f868b24820a04685caf64474847012704322b1` (`scenario_savings` 76, `scenario_offer` 28, `room_source` 31, `process_plant` 0), 73 at the head (31, 13, 29, 0) — the unpinned-sites command below
- `ALL 33 wood-advisor checks PASSED`, `ALL 852 FEATURE CHECKS (surface) PASSED`, `STRUCTURE RATCHET PASSED` — `PYTHONPATH=tests/hastub python3 tests/<script>.py`
- `ALL 140 FINITE BOUNDARY CHECKS PASSED`, `ALL 1041 checks PASSED` (`tests/config_flow_steps.py`), `ALL 3256 ENTITY CHECKS PASSED`, `ALL 614 GUARD PIN CHECKS PASSED` — the same command, at `524bcebff5536fe428ccbcf58ea26bec7f73a3a1` or its parent; the head differs from it only under `tests/mutation_ledger/`
- `Architecture score: dS +0.0000 NULL` — `python3 tools/audit/archscore/score.py --diff 24f868b`
- `ALL 9 typing-ruler checks PASSED` — `python tests/typing_ruler.py --mypy` in a venv of `tests/requirements-typing.txt`
- Scoped gate: `MODE: SCOPED -- 38 script(s) run, 6 scoped out`, exit code 0, `stress.py` and `harness_headers.py` included, at `524bcebff5536fe428ccbcf58ea26bec7f73a3a1` (the head adds only `tests/mutation_ledger/` rows) — `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`
- `CI PREDICT: no closures, fast, governance or instrument red predicted against 7aaeca63f471` — `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`

Round 1, at the heads each line names:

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

Round 2: the diff leaves none of its own (`wood_fuel.py:287 GUARD_OFF` is pinned, three pins naming the replaced `_scan_wood_night` lines go). Of the older stock in #4700's four modules, 61 mutants a driver kills are now pinned and one is triaged. Each was driven in a copy with `mutation_table.py --pin-killed`, whose comment-only null control survived. That command only drives sites the diff adds, so the drive ran against a local, unpushed base commit that lacks the measured module; a pin records the kill, not the base. Drivers: `tests/features_surface.py` for `scenario_savings`, and `tests/features_surface.py` plus `tests/config_flow_steps.py` for `scenario_offer` and `room_source`. Other scripts may kill some of the rest.

Residue, for #4700: 73 sites those drivers leave alive.

- `scenario_savings`: 31
- `scenario_offer`: 13
- `room_source`: 29

`MUTATION TABLE PASSED`, 586 unpinned sites against 654 at the ratchet base — `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --base origin/main --max 0`.

Round 1: none left: `MUTATION TABLE PASSED`, 648 unpinned sites against 654 at the ratchet base, none added by the diff — `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --base origin/main --max 0`.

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

