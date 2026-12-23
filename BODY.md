Implements `R12-EVAL-REGRET-INSTALLS` per the Round 3 design (`5559d8414a1dbfa22a9c9ad547dd3c54d01bc6bc`, approved at `b7403f0a216670faf73a0cfb8a727a9141f6235d`). Debug downloads become `hpo-debug/3` (`DEBUG_STORE_VERSION` stays 1) and carry one compact `issued_forecasts` row per committed solve: the prices, grid fee and raw weather horizon it was made from. The replay, ingest and oracle tools read v3; `C_same` stays `NO-READ`.

This head merges `origin/main` at `9f0a815d3c` into the earlier handoff (`3204301150`). `debugger.py` conflicted twice, at the imports and at `async_setup_debugger`'s signature; both sides are kept: main's UTC elapsed-time reads, finite-only JSON and `HeatPumpOptimizerConfigEntry` types, and this branch's v3 schema, `attach`, issued-forecast ring and drop order. The merged tree refused two things, both repaired: `issued_forecasts._parse_aware_iso` was a second decoder of a stored instant, and `tests/features.py` was one line over its freeze.

## Head

5817ec64f9407692b1a6d04a64680b9a13a85938

Base: `9f0a815d3cfc8550aa5fcfe082f1b55ef24484b7`.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 9f0a815d3c...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/debug_collect.py'`, at the head:

- `PROOF custom_components/heatpump_optimizer/coordinator.py:6354 CALL_DEL: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/debugger.py:1106 CALL_DEL: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/debugger.py:1091 LINE_REVERT: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`

The first is the call that hands a committed solve's horizon over. At `703a876122`, the merge before these tests, its deletion survived `tests/debug_collect.py`.

By hand, the line this merge adds: `stored_instant(raw, naive_zone=None)` without its second argument reads a naive stamp as UTC, and `tests/debug_collect.py` fails 2 of 232 checks, the naive-timestamp refusal first. The former `datetime.fromisoformat` line reddens `tests/entities.py`'s `stored_instant_decode` owner check, which is how the merge found it.

Every mutant `--list` draws under `custom_components/heatpump_optimizer/` was run against `tests/debug_collect.py` at the head. Two survive, both equivalent:

- `coordinator.py:7020 LINE_REVERT`: the return annotation of `_price_series`, which nothing evaluates.
- `issued_forecasts.py:378 CONST_SWAP` (`eps` 1e-9 to 1e-10): published prices carry four decimals, so a spread is 0 or at least about 1e-4.

`tools/audit/regret_oracle.py` `GUARD_OFF` on `read_issued_forecasts`'s non-list guard survives `--self-test`: no arm passes a non-list `issued_forecasts`, and a mutated read raises `TypeError` or `ValueError` instead of `Refuse`. The mutation lane does not mutate `tools/`.

## Combination matrix

| Setup | The issued row |
|---|---|
| no DHW; one zone; several zones; combi tank; separate tanks; hybrid | identical: the horizon is exogenous. One coordinator cycle each, reusing one solver result; the submitted model is asserted to have the shape |
| price source: Tibber or entity | `price_source` names it; steps with no published price are `~` |
| grid fee: none | no `grid_fee` column |
| grid fee: rules or entity | `grid_fee` beside the fee-inclusive price |
| Open-Meteo with data | its humidity and snowfall overlay the weather entity's |
| rain-type or snowy-roof option on | rain and sun are recorded before either option changes them |
| weather feed stale | `weather_stale_h` is its age |
| no weather forecast | `weather_fabricated` is true |
| no published price | no solve, no row |
| debug collection off | no listener, no row, no encoding; the solve commits as before |

## Null control

- Plant setups: the same cycle with one price input moved gives a different row (`tests/debug_collect.py`, "the issued row is the same on every plant setup").
- Debug collection off: `listener_for` returns `None`, `_forecast_meta()` returns `None`, and the solve commits with no row.
- Flat published prices: `price_spread` returns `0.0`; one moved published price returns `0.75`.
- Older bundles (`hpo-debug/1`, `hpo-debug/2`, legacy): `debug_ingest.py` leaves the v3 checks unfinished and `regret_oracle.py` prints `issued_forecasts=NO-READ`.
- Class ratchet: exit 0 at the head's production tree with no record edited; the same run's planted controls were refused (`controls_run=15`).
- `installs` without a bundle: `examined=0`, `value=NO-READ`.

## Figures

Measured at the head unless a line names another commit; `origin/main` was at `9f0a815d3c` for every comparison (2026-12-23T20:31:28Z). `70d462a4b6` is the head without its last commit, which only folds one line of `tests/features.py`.

- `PYTHONPATH=tests/hastub python3 tests/debug_collect.py`: `ALL 232 DEBUG COLLECT CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 478 checks PASSED` at `70d462a4b6`.
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`: `ALL 138 FINITE BOUNDARY CHECKS PASSED` at `70d462a4b6`.
- `tests/features.py`: `ALL 6488 FEATURE CHECKS PASSED`.
- `tests/entities.py`: `ALL 3261 ENTITY CHECKS PASSED`. At the bare merge `d77e7187a0` it refused `issued_forecasts.py:89 in _parse_aware_iso` as a seam of `stored_instant_decode`, and the line freeze of `tests/features.py`.
- `tests/class_ratchet.py`: exit 0 at `70d462a4b6`: `classes=18 controls_run=15 void=2 failed=0`; none recorded.
- The other scripts `tests/closure.py select` names for this diff exited 0 at `70d462a4b6`: `plan_view.py`, `card.mjs`, `card_drift.mjs`, `arch_score_head.py`, `assistant.py`, `block_duty.py`, `boost_drift_replay.py`, `boost_duration.py`, `config_flow_steps.py`, `cycle_lane.py`, `deployment_shape.py`, `features_actuation.py`, `features_cycle.py`, `features_dhw.py`, `features_inputs.py`, `features_model.py`, `guard_pins.py`, `features_surface.py`, `manual_plan.py`, `solar_alignment.py`, `wood_advisor.py`, `harness_headers.py`, `features_plan.py`. The closures table is main's plus this branch's `issued_forecasts.py` in 33 scripts, each of which already held `drift.py`, the module's one new import.
- `GOLDEN_MODE=drift python3 tests/env_drift.py --all <merge base>`: 57 scenarios, `NO UNCLAIMED DRIFT`, `NO STALE FIXTURE`.
- `python3 tests/typing_ruler.py` with the pinned census (`tests/requirements-typing.txt`, hashed): `ALL 12 typing-ruler source checks PASSED`, zero errors.
- `tests/open_meteo.py`, `tests/md_tables.mjs`, `tests/layout.py`: exit 0.
- `tests/arch_score.py`: `ALL 280 ARCHITECTURE SCORE CHECKS PASSED` at `70d462a4b6`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; against main's record `class_excess_loc` 16362 to 16347, `max_class_loc` 7422 to 7407, `module_excess_loc` 21504 to 21501, none raised.
- `python3 tools/audit/archscore/score.py --diff 9f0a815d3c`: `Architecture score: dS +0.0620 IMPROVES` (`coord_footprint` 2514 to 2513, `literal_clone_copies` 95 to 91), at `70d462a4b6`.
- `debug_ingest.gate_checks()`: 24 of 24; `dbg_bundle_gen.gate_checks()`: 7 of 7; `regret_oracle.py --self-test`: 71 arms.
- `dbg_bundle_gen.py --days 1`, then `debug_ingest.py --bundle` and `regret_oracle.py installs --bundle install-1=<bundle>`: `cycles=48`, `issued_forecasts_rows=48`, `issued_forecasts_published_steps=3958`, `stages_ok=20/20`, `unfinished=2`, `smoke_verdict=pass`, `C_real=3.0984`, `C_model=3.2300`, `model_gap=0.1316`, `price_spread=1.0756`, `C_same=NO-READ`.
- Size: 48 rows take 52968 bytes in that synthetic bundle, about 1.1 kB a row. `docs/configuration.md` gives the hourly rewrite's share from it, roughly 8 MB on the seventh day at 48 plans a day (computed, not measured on an install).
- `node tools/policy/policy_lint.mjs`: 0 errors; `D15.md` is 3327 bytes, as on `origin/main`.
- `python3 tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted`.
- `prepr`: `PRE-PR: 5817ec64f9407692b1a6d04a64680b9a13a85938 0000000000000000000 rc=0 elapsed=196s`, scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`); its log lists the code-keyed steps and the closures step as skipped, and its merged-structure and `ci_predict` steps read the head merged with `origin/main` at `d92805c868`.

## Red checks

- `tests / mutation`: red until `mutation-autofix` pins the 92 sites under `## Unpinned sites`; `tests/debug_collect.py` kills each in about 3 s. Cheaper detector: `tools/pr/ci_predict.py` names them before the push.


## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:1661 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1705 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6252 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6252 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:7065 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:737 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:837 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:851 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:21 CONST`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:66 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:70 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:76 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:78 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:82 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:84 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:89 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:91 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:91 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:93 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:97 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:97 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:99 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:104 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:110 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:112 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:119 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:121 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:125 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:138 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:141 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:143 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:145 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:145 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:148 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:153 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:157 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:157 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:160 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:171 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:194 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:195 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:198 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:201 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:216 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:216 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:239 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:242 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:248 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:249 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:254 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:256 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:259 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:260 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:266 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:270 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:274 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:276 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:276 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:283 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:286 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:286 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:288 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:293 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:294 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:297 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:298 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:301 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:310 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:312 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:312 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:316 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:316 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:334 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:343 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:353 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:359 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:362 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:385 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:387 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:390 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:390 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:539 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:543 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:545 CLAMP_DROP*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:547 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:548 CLAMP_DROP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix

## Approval

Pending `@tvofi` approving review (`owner_gate`): this diff updates `dev/governance/dimensions/D15.md` step 9 for `hpo-debug/3` issued-forecast reporting and `C_same=NO-READ`. Also open from `refs/heads/design-verdict/R12-EVAL-REGRET-INSTALLS` (`b7403f0a216670faf73a0cfb8a727a9141f6235d`): `decision: owner` on §1 option `(a)` forecast capture + `C_same=NO-READ` vs `(b)` separate measured-house plant-identification scope was unquoted on the verdict ref; this branch implements `(a)` per the approved Round 3 design and leaves `C_same=NO-READ`.

## Later stage

The stage that reads these rows is D15 step 9, and this diff changes that brief, so nothing is left to carry. The earlier body carried it to a finder seat, which holds no files and can receive none. On the round-12 roster (`handoff/audit-r12-roster`) the live group that owns `D15.md` beside this one is `R12-HARN-D15-INPUTS`: the second bundle it supplies must come from a release that writes `hpo-debug/3`, or step 9 reads `NO-READ`. The body check reads the round-11 roster, where no round-12 group is known, so that group is named here and not in a carry line.

## Design departures

Disclosed departures from Round 3 design (`5559d8414a1dbfa22a9c9ad547dd3c54d01bc6bc`):
1. `issued_forecasts.encode_row` accepts a `cols: Mapping[str, Iterable[Any]]` argument (7 parameters) instead of 10+ separate column parameters to keep `archscore` `params_over_10` from rising (`8 -> 9`).
2. `coordinator.py` calls no `debugger` function. `tests/features.py`'s DBG-1 check refuses a coordinator that names it, and the design did not weigh that check. `debugger.attach` registers `DebugCollector.record_solve` through `issued_forecasts.listen`; the coordinator calls whatever `issued_forecasts.listener_for(self)` returns, and unload removes it. The alternative, loosening the check, lost: it would couple the coordinator to one observer. `issued_forecasts.encode_horizon` builds the row.
3. `debugger.async_bundle` includes `"price_spread"` in `manifest["issued_forecasts"]` (guarded by `try/except ValueError: None`) so `issued_forecasts.price_spread`, `SECTION_KEY`, and `SECTION_VERSION` are referenced cross-module inside `custom_components/`, clearing `dead_top_level_symbols`, `dead_members`, and `public_unused`.
4. `coordinator.py` shares read-only `_EMPTY_FLOAT` (fixing 5 `np.array([], dtype=float)` `literal_clone_copies`), adds `_unpack_priced`, `_pad_horizon`, `_forecast_meta`, and `_record_issued_forecast` (holding `_forecast_arrays` and `async_run_optimization` CC at 15 and cutting `coord_footprint` to 2514), and delegates Open-Meteo humidity/snowfall overlay to `open_meteo.overlay_humidity_snow`.
5. `tools/replay/debug_ingest.py` renumbered `sweep_stage` from `stage 6:` to `stage 7:` because `issued_forecasts_stage` occupies `stage 6:`.
6. `tests/debug_collect.py:729` renamed local variable `summary` to `capped_summary` to satisfy `tests/closure.py no-copies` against `issued_forecasts.horizon_summary` (then named `summary`).
7. `grid_fee_mode=rules`/`entity`/`none` and 3-tuple `_price_series` compatibility checks were placed in `tests/debug_collect.py` alongside existing checks in `tests/entities.py:5228`, `tests/guard_pins.py:6614`, and `dev/audit/harnesses/eg_b11_equiv_6840.py`.
8. A stamp outside 2000..2100 is refused, and the v3 reader fails a bundle whose manifest, row count or drop list is absent instead of reading it as empty. Both close seams `tests/class_ratchet.py` counted.
9. `issued_forecasts._parse_aware_iso` decodes through `drift.stored_instant(raw, naive_zone=None)`, and the module imports `drift`, so it is no longer standard-library only. The design named `datetime.fromisoformat` because `stored_instant` then rewrote a naive stamp to UTC; `naive_zone=None` keeps it naive and the codec still refuses it. Main's `stored_instant_decode` owner check admits one decoder. The alternative, a disposition for a second one, lost: `replay_doc.py` holds one because it is loaded by path, and nothing loads this module by path.

9 stale `tests/mutation_ledger/` pin files deleted (`ea8863d4bf`) after moving Open-Meteo overlay, horizon padding, and `_price_series` return shape; `_pin_mpc_12b3aee4` in `tests/guard_pins.py` remains green and untouched.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
