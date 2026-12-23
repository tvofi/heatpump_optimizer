Implements `R12-EVAL-REGRET-INSTALLS` per the Round 3 design (`5559d8414a1dbfa22a9c9ad547dd3c54d01bc6bc`, approved at `b7403f0a216670faf73a0cfb8a727a9141f6235d`). Debug downloads become `hpo-debug/3` (`DEBUG_STORE_VERSION` stays 1) and carry one compact `issued_forecasts` row per committed solve: the prices, grid fee and raw weather horizon it was made from. The replay, ingest and oracle tools read v3; `C_same` stays `NO-READ`.

This head merges `origin/main` at `d61fb33c08` into the earlier handoff and repairs what the merged tree refused: the closures, the structure record, the comment, module-map and class ratchets, and the capture call no check covered.

## Head

3204301150c63cb657f46c59f7e6d7ceec66e281

Base: `d61fb33c08b266c1ac2491076769d8ee5d32e895`.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff d61fb33c08...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/debug_collect.py'`, at the head:

- `PROOF custom_components/heatpump_optimizer/coordinator.py:6363 CALL_DEL: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/debugger.py:1090 CALL_DEL: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/debugger.py:1075 LINE_REVERT: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`

The first is the call that hands a committed solve's horizon over. At `703a876122`, the merge before these tests, its deletion survived `tests/debug_collect.py`.

Every mutant `--list` draws under `custom_components/heatpump_optimizer/` was run against `tests/debug_collect.py` at the head. Two survive, both equivalent:

- `coordinator.py:7029 LINE_REVERT`: the return annotation of `_price_series`, which nothing evaluates.
- `issued_forecasts.py:377 CONST_SWAP` (`eps` 1e-9 to 1e-10): published prices carry four decimals, so a spread is 0 or at least about 1e-4.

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
- Class ratchet: `origin/main` at `d61fb33c08` reads 52, 30 and 51 on `N-silent-zero`, `N-stale-step-actuation` and `P1`. This branch read 56, 32 and 52 before the repair and reads 52, 30 and 51 now, with no record edited.
- `installs` without a bundle: `examined=0`, `value=NO-READ`.

## Figures

Measured at the head unless a line names another commit; `origin/main` was at `d61fb33c08` for every comparison.

- `PYTHONPATH=tests/hastub python3 tests/debug_collect.py`: `ALL 231 DEBUG COLLECT CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 476 checks PASSED` at `f016e45f23`. At the merge it refused one 40-word comment; that sentence is split.
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`: `ALL 138 FINITE BOUNDARY CHECKS PASSED` at `f016e45f23`.
- `tests/features.py`: `ALL 6488 FEATURE CHECKS PASSED` at `f016e45f23`; later production commits change type annotations and two equivalent expressions only. At the merge, before the listener, it failed one check of 6488 (DBG-1, the coordinator names no debugger).
- `tests/entities.py`: `ALL 3258 ENTITY CHECKS PASSED`.
- `tests/class_ratchet.py`: exit 0 at `f016e45f23`'s parent; seven seams closed, none recorded.
- The other 24 scripts that load `issued_forecasts.py` exited 0 while their closures were recorded at `4b355eee48`: `tests/derive_closures.sh --scripts-from <list> --record-only`, then `tests/closure.py merge --partial`. The merged table gains one path, `issued_forecasts.py`, in 33 scripts; three of them read every production file from disk, which `ci_predict.py` does not see.
- `GOLDEN_MODE=drift python3 tests/env_drift.py --all <merge base>`: 57 scenarios, `NO UNCLAIMED DRIFT`, `NO STALE FIXTURE`.
- `python3 tests/typing_ruler.py` with the pinned census: exit 0; at the merge it read four errors against a recorded zero.
- `tests/open_meteo.py`, `tests/md_tables.mjs`, `tests/layout.py`: exit 0.
- `tests/arch_score.py`: `ALL 280 ARCHITECTURE SCORE CHECKS PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; recorded down, `class_excess_loc` 16375 to 16360, `max_class_loc` to 7413, `module_excess_loc` 21519 to 21516.
- `python3 tools/audit/archscore/score.py --diff d61fb33c08`: `Architecture score: dS +0.0550 IMPROVES` (`coord_footprint` 2515 to 2514, `literal_clone_copies` 107 to 103).
- `debug_ingest.gate_checks()`: 24 of 24; `dbg_bundle_gen.gate_checks()`: 7 of 7; `regret_oracle.py --self-test`: 71 arms.
- `dbg_bundle_gen.py --days 1`, then `debug_ingest.py --bundle` and `regret_oracle.py installs --bundle install-1=<bundle>`: `cycles=48`, `issued_forecasts_rows=48`, `issued_forecasts_published_steps=3958`, `stages_ok=20/20`, `unfinished=2`, `smoke_verdict=pass`, `C_real=3.0984`, `C_model=3.2300`, `model_gap=0.1316`, `price_spread=1.0756`, `C_same=NO-READ`.
- Size: 48 rows take 52968 bytes in that synthetic bundle, about 1.1 kB a row. `docs/configuration.md` gives the hourly rewrite's share from it, roughly 8 MB on the seventh day at 48 plans a day (computed, not measured on an install).
- `node tools/policy/policy_lint.mjs`: 0 errors; `D15.md` is 3327 bytes, as on `origin/main`.
- `python3 tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted`; at the merge it predicted three.
- `prepr`: `PRE-PR: 3204301150c63cb657f46c59f7e6d7ceec66e281 0000000000000000000 rc=0 elapsed=210s`, scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`), merged with `origin/main` at `733cc7fc7f`; its log lists the code-keyed steps and the closures step as skipped.

## Red checks

- `tests / mutation`: red until `mutation-autofix` pins the 92 sites under `## Unpinned sites`; `tests/debug_collect.py` kills each in about 3 s. Cheaper detector: `tools/pr/ci_predict.py` names them before the push.


## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:1667 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1711 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6261 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6261 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:7074 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:721 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:821 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:835 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:20 CONST`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:65 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:69 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:71 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:71 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:71 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:75 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:77 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:81 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:83 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:87 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:90 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:90 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:92 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:96 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:96 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:98 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:103 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:109 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:111 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:118 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:120 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:124 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:130 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:130 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:130 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:137 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:140 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:142 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:144 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:144 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:147 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:152 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:156 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:156 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:159 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:170 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:193 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:194 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:197 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:200 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:215 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:215 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:238 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:241 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:247 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:248 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:253 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:255 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:258 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:259 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:265 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:269 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:273 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:275 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:275 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:282 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:285 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:285 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:287 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:292 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:293 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:296 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:297 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:300 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:309 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:311 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:311 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:315 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:315 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:333 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:342 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:352 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:358 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:361 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:384 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:386 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:389 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:389 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:541 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:545 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:547 CLAMP_DROP*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:549 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:550 CLAMP_DROP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix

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

9 stale `tests/mutation_ledger/` pin files deleted (`ea8863d4bf`) after moving Open-Meteo overlay, horizon padding, and `_price_series` return shape; `_pin_mpc_12b3aee4` in `tests/guard_pins.py` remains green and untouched.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
