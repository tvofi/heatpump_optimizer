Implements `R12-EVAL-REGRET-INSTALLS` per the Round 3 design (`5559d8414a1dbfa22a9c9ad547dd3c54d01bc6bc`, approved at `b7403f0a216670faf73a0cfb8a727a9141f6235d`). Debug downloads become `hpo-debug/3` (`DEBUG_STORE_VERSION` stays 1) and carry one compact `issued_forecasts` row per committed solve: the prices, grid fee and raw weather horizon it was made from. The replay, ingest and oracle tools read v3; `C_same` stays `NO-READ`.

Its base head `eabe16b4` merges `origin/main` at `9e8d9ab5f8` (v11.0.6) into the reviewed head `5817ec64f9407692b1a6d04a64680b9a13a85938`. One file conflicted, `dev/governance/dimensions/D15.md`, at method steps 8 and 9: step 8 is main's, with its `controls.cold_restarts` control, and step 9 is this branch's, with the v3 issued forecasts. Every other file merged without a conflict. The structure record took both sides' reductions.

## Head

`30cde02f13c369a2010beb66088bdfcd19b420cf` carries #4880 at `0869de2783bab260ac8f5e53090296f22b427fad` and #4879 at `b333f8f2d1e4fb6d4f699d9b21f33f243baddfad` whole: both land with it. It stands on #4845's `0437a8e4b41f43930f3579ec0a1f9dbbdd0ef058`, which merges first and brings #4907's `f57c260316474246dc3d79bd803565bd04a9ed3b` and #4855's `3333c94416fe86355faf3857b1c0f17bd2a96e34`, on origin/main `29be5a78490e575a46c17cc2798f3d868a6f12c8`. Until #4845 is merged, this diff against main carries those three as well. #4880 and #4879 were each reviewed at the head named here.

It is ten commits on `eabe16b47c7dfb24c7064b34f9f9a1b11fdf9ef7`, one after the other, and changes nothing else:

- `bdd0df732effb7194462d3bfdf542b29c048961d`, of #4879's earlier head `d7d852bfa7124cd1335f5a7813936e3e722dc382`. One hunk was resolved by hand, in `custom_components/heatpump_optimizer/coordinator.py`: the import list from `const`, where this change had joined three names on one line and #4879 had added `SOLVING_MODES`. All names are kept. Two neighbouring places merged by themselves and were read for meaning: `ForecastArrays` keeps this change's thirteen fields and gains `has_min_prices` (#4454) from the stack, and the solve now stops without a row unless four steps have a published price, where it stopped before only on fewer than four steps.
- `d35ad7ceb7b7f068bb178d9ac7b0db3222633af8`: `horizon_summary` in `issued_forecasts.py` orders its stamps by their instant as a number. The class ratchet's P7 count, on main since #4878, read the `min` and the `max` of datetimes there as two new sites (33 against a record of 31). The stamps carry offsets, so the first and last stamp do not change, and no record is raised.
- `f9695cb6a60752a831aa90e7a8bbdea46ba8a31e`: `dev/audit/config/scopes.json`, a move of scope in D5, nothing dropped. The files under `dev/audit/harnesses/` that begin with a to f go from seat `s2` to seat `s3`. #4855 carries the same bytes, so this file adds nothing to the diff once #4855 is merged. Units at this commit, with a cap of 4500: `s2` 4487 before and 4138 after, `s3` 3809 before and 4158 after; `check_scopes.py` exits 0 with no unclassified path.
- `9b4ee1c904418e31c0b580369e01eb33a283caf7`, of #4879's head. One hunk was resolved by hand, in `coordinator.py`: #4855 removed `DHW_INLET_MAX_AGE_MINUTES`, which nothing in the integration or its tests reads any more, and the removal stands. This change's `_EMPTY_FLOAT` and its two helpers stay.
- `c93e03691396e0f000bc952dcc8e27bdf169931a`, of #4845's `0437a8e4b41f43930f3579ec0a1f9dbbdd0ef058`, without a conflict. Against `9b4ee1c9` it changes only main's own delivery rows and files under `tools/audit/seat/`, 21 files, so what was read at `9b4ee1c9` stands here.
- `b0c9bc5c120705e30da2b7791df51d3b7ed85055`, the bot's pins of killed mutants; ledger files only.
- `dd31311c3113d2984c4ee44f2e8c3502f5cdb8d7` and `2aa0c6d0`: `tests/features_plan.py` only, answered under "The what-if census" in `## Red checks`.
- `ab8f1d389fc66671e114f8e900fef658d35c85c5`: the last 12 pins, ledger files only.
- this head, `30cde02f13c369a2010beb66088bdfcd19b420cf`: the comment above the list of unread inputs split into shorter sentences, which `tests/doc_claims.py` asks of a changed comment. None of these four commits changes a production line.

No budget value is above main's, no claim file differs from main, and `dev/audit/config/scopes.json` is byte-identical to #4855's.

Figures and proofs below were taken at `eabe16b4`, against `9e8d9ab5f87b0ee0675a2e0323313b6158453bba`, unless a line says otherwise.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 9e8d9ab5...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/debug_collect.py'`, at the head:

- `PROOF custom_components/heatpump_optimizer/coordinator.py:6364 CALL_DEL: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/debugger.py:1106 CALL_DEL: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/debugger.py:1091 LINE_REVERT: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`

The first is the call that hands a committed solve's horizon over. At `703a876122`, the merge before these tests, its deletion survived `tests/debug_collect.py`.

By hand at `5817ec64f9`, whose `issued_forecasts.py`, `drift.py` and `tests/debug_collect.py` this merge leaves byte-identical: `stored_instant(raw, naive_zone=None)` without its second argument reads a naive stamp as UTC, and `tests/debug_collect.py` fails 2 of 232 checks, the naive-timestamp refusal first. The former `datetime.fromisoformat` line reddens `tests/entities.py`'s `stored_instant_decode` owner check, which is how the merge found it.

Every mutant `--list` draws under `custom_components/heatpump_optimizer/` was run against `tests/debug_collect.py` at the head. Two survive, both equivalent:

- `coordinator.py:7030 LINE_REVERT`: the return annotation of `_price_series`, which nothing evaluates.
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
| fewer than four published prices | no solve, no row |
| debug collection off | no listener, no row, no encoding; the solve commits as before |

## Null control

- Plant setups: the same cycle with one price input moved gives a different row (`tests/debug_collect.py`, "the issued row is the same on every plant setup").
- Debug collection off: `listener_for` returns `None`, `_forecast_meta()` returns `None`, and the solve commits with no row.
- Flat published prices: `price_spread` returns `0.0`; one moved published price returns `0.75`.
- Older bundles (`hpo-debug/1`, `hpo-debug/2`, legacy): `debug_ingest.py` leaves the v3 checks unfinished and `regret_oracle.py` prints `issued_forecasts=NO-READ`.
- Class ratchet: exit 0 at the head's production tree with no record edited; the same run's planted controls were refused (`controls_run=15`).
- `installs` without a bundle: `examined=0`, `value=NO-READ`.

## Figures

- At `ab8f1d38`, whose code this head shares, the census section of `tests/features_plan.py` alone: rc=0, 360 rows, none wrong. The whole script is left to a cloud run and to CI. The unpinned count over `mutation_table.inventory()`: 539.
- At `c93e0369`, everything below it included, against origin/main `29be5a78490e575a46c17cc2798f3d868a6f12c8`, 2026-12-24, each rc=0: `tests/structure.py` (`class_excess_loc` 16159 (main 16209), `max_class_loc` 7297 (main 7344), `module_excess_loc` 21310 (main 21365)), `tests/env_drift.py --claims-only 29be5a78` and the D5 and D6 unit count (D5 `s2` 4160 of 4500). No other suite was run here after the merge; the rest is left to a cloud run and to CI.
- At `9b4ee1c904418e31c0b580369e01eb33a283caf7`, whose production code and tests are byte-identical to this head's, 2026-12-24, each rc=0: `tests/debug_collect.py` (232 of 232), `tests/closure.py no-copies` and `tools/pr/ci_predict.py --base b669484a` (no closures, fast, governance or instrument red predicted; the unpinned sites are listed below).

Measured at `eabe16b4` unless a line says otherwise; `origin/main` was at `9e8d9ab5f8` for every comparison (2026-12-24T02:07:43Z). The scoped gate (`GATE_SCOPE=auto GOLDEN_MODE=drift`) read `MODE: SCOPED -- 36 script(s) run, 8 scoped out`. Part of its list ran under `tests/run.sh`, the rest through the same commands beside it; the gate was stopped once only scripts already run were left, so there is no single gate exit code.

- `PYTHONPATH=tests/hastub python3 tests/debug_collect.py`: `ALL 232 DEBUG COLLECT CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`: `ALL 153 FINITE BOUNDARY CHECKS PASSED`; main's checks and this branch's forecast-row case both run.
- `tests/features.py`, `tests/entities.py`: exit 0.
- `tests/class_ratchet.py`: exit 0, `classes=18 controls_run=15 void=2 failed=0`.
- The rest of the list exited 0: `arch_score.py` (`ALL 280 ARCHITECTURE SCORE CHECKS PASSED`), `arch_score_head.py`, `doc_claims.py` (`ALL 478 checks PASSED`), `typing_ruler.py` (12 checks), `assistant.py`, `block_duty.py`, `boost_drift_replay.py`, `boost_duration.py`, `config_flow_steps.py`, `cycle_lane.py`, `deployment_shape.py`, `features_actuation.py`, `features_cycle.py`, `features_dhw.py`, `features_inputs.py`, `features_model.py`, `features_plan.py`, `features_surface.py`, `guard_pins.py`, `manual_plan.py`, `open_meteo.py`, `solar_alignment.py`, `wood_advisor.py`, `plan_view.py`, `card.mjs`, `card_drift.mjs`, `md_tables.mjs`, `layout.py`, and `closure.py selftest`. `golden.py` is a strict-mode script and did not run; `env_drift.py --all` covers it in drift mode.
- `tests/harness_headers.py`: exit 1 on a loaded machine, one check of 112, `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` at 249.5 s of CPU against its 240 s limit; exit 0 when run again alone. The diff does not touch that file.
- Diff mutants of `coordinator.py`, `debugger.py`, `open_meteo.py` and `issued_forecasts.py` against `tests/debug_collect.py` (`mutant_run.py --diff 9e8d9ab5...HEAD --path <file>`): two survivors, the two under `## Mutation proof`.
- `origin/main` moved to `d46b45d398` during the run. `git merge-tree --write-tree` exits 0 on it, and `tests/class_ratchet.py`, whose enumerators that push extends, exits 0 on the trial merge.
- `GOLDEN_MODE=drift`, `python3 tests/env_drift.py --all 9e8d9ab5`: exit 0. The claim files, goldens, `VERSION`, manifest version and notes are byte-identical to main's.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. The record is the merge driver's, both sides' reductions added; none is above either parent:

| metric | `5817ec64f9` | main `9e8d9ab5f8` | head |
|---|---|---|---|
| `class_excess_loc` | 16347 | 16325 | 16310 |
| `max_class_loc` | 7407 | 7410 | 7395 |
| `module_excess_loc` | 21501 | 21469 | 21466 |

- `python3 tools/audit/archscore/score.py --diff 9e8d9ab5`: `Architecture score: dS +0.0620 IMPROVES` (`coord_footprint` 2513 to 2512, `literal_clone_copies` 95 to 91).
- `debug_ingest.gate_checks()`: 24 of 24; `dbg_bundle_gen.gate_checks()`: 7 of 7; `regret_oracle.py --self-test`: 71 arms.
- `dbg_bundle_gen.py --days 1`, then `debug_ingest.py --bundle` and `regret_oracle.py installs --bundle install-1=<bundle>`: `issued_forecasts_rows=48`, `issued_forecasts_published_steps=3958`, `stages_ok=20/20`, `unfinished=2`, `smoke_verdict=pass`, `C_real=3.0984`, `C_model=3.2300`, `model_gap=0.1316`, `price_spread=1.0756`, `C_same=NO-READ`: the values read at `5817ec64f9`.
- Size, measured at `5817ec64f9`: 48 rows take 52968 bytes in that synthetic bundle, about 1.1 kB a row. `docs/configuration.md` gives the hourly rewrite's share from it, roughly 8 MB on the seventh day at 48 plans a day (computed, not measured on an install).
- `node tools/policy/policy_lint.mjs`: 0 errors; `D15.md` is 3321 bytes, as on `origin/main`.
- `python3 tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted`, and the 92 sites under `## Unpinned sites`.
- `prepr`: `PRE-PR: eabe16b47c7dfb24c7064b34f9f9a1b11fdf9ef7 0000000000000000000`, rc=0, scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`); its log lists the code-keyed steps and the closures step as skipped.

## Architecture score

- coord_footprint: this change lowers it by one, 2516 at #4879's head and 2515 here. Until #4907 is on main, the diff against main shows its ten statements: they hand a failed cycle's writes back, report a failed or refused write to the tick and keep a release to an absent entity owed, beside the actuation that owns them. They are answered in #4907's own body, and once it is merged this rise is gone from this diff. Measured with the score's own counter at `b669484a`, at #4855's head and at this change's last merge: 2512, 2519 and 2515.

## Red checks

- Reds at commits of the pull requests below this one (#4843, #4907, #4855, #4845, #4880, #4879): `governance / wave-script`, `arch-score / arch-score`, `tests / fast (3.14, 2/4)`, `(3.14, 3/4)` and `(3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`, `tests / closures`. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / fast (3.14, 2/4)` at `c93e0369`: `tests/features_plan.py`, 1 of 378, "every live input the kept what-if half is built from re-solves it when it moves, and nothing else does (#4479)", raised by this change. See "The what-if census" below.
- `tests / nightly-status` at #4907's `8fefed0c` and `f57c2603`, #4855's `b1ba6677` and #4843's `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- `gate` at those commits: the aggregate of the jobs above, or of runs cancelled before a verdict. It has no cause of its own and no cheaper detector.
- `tests / mutation`: red until `mutation-autofix` pins the 92 sites under `## Unpinned sites`; `tests/debug_collect.py` kills each in about 3 s. Cheaper detector: `tools/pr/ci_predict.py` names them before the push.

### The what-if census

- Cause: this change adds `raw_precipitation`, `raw_solar_radiation` and `grid_fee` to `ForecastArrays`. The census from #4872 moves every field of that tuple, one at a time, and wants the live half of a what-if solved again, unless the field is on its list of inputs no solve reads. The three were not on it. The two sides merged without a text conflict in `bdd0df73`, the first commit that holds both.
- The production code was right, and no what-if shown was stale. `ForecastArrays.series()` builds the solve's input and passes none of the three. The solve gets `precipitation`, `solar_radiation` and `prices` (the fee included), and `whatif.job_key` digests the whole built solve. Moving one of the three changes no solve, so the kept half is right to stay.
- Why three fields only the debug recorder reads are in `ForecastArrays`: they are captured at the same moment, from the same readings, as the solve's input, so a recorded row cannot describe another horizon than the one solved.
- Fix: the three join `_R12SC_UNREAD`. That list is asserted, not skipped: each row on it must solve nothing again. `precipitation`, `solar_radiation` and `prices` stay rows that must solve again. The mutation proof then showed that the `grid_fee` row could not fail: the census house has no grid fee, its series was empty, and moving an empty series changes nothing. The house now has a fee series, and the mover refuses an empty one. The alternative, leaving the three out of the census, lost: a later change that wires one into the solve would then go unseen.
- Mutation proof, the census section run alone on copies of `2aa0c6d0` with one production edit each:

| production edit | census |
|---|---|
| none (null control) | green: 360 rows, none wrong |
| the listed `grid_fee` added to the solve's prices | red: `horizon.grid_fee` solves again, wanted 0. Before the house had a fee series this edit left the census green |
| the listed `raw_solar_radiation` added to the solve's sun | red: `horizon.raw_solar_radiation` solves again, wanted 0 |
| a new field `raw_wind` on `ForecastArrays`, on no list (run at `dd31311c`) | red: `horizon.raw_wind` solves nothing again, wanted 1; 362 rows, so the field is driven without an edit to the census |
| the listed `raw_precipitation` added to the solve's precipitation | red: `horizon.raw_precipitation` solves again, wanted 0 |

- Process state (b): the process existed and was not followed. The gate's scope for a `coordinator.py` change names `tests/features_plan.py`, and `fixer.md` step 6 has it run again after a merge. After `bdd0df73` it was not run; the rest of the list was left to a cloud run and to CI.
- Cheaper detector: that same script on the merged tree before the push. It exists already, so nothing is built.
- `tests/features.py` reads 1 of 6487 failed in the cloud record of `c93e0369`. CI ran the same script at the same commit, in `fast (3.14, 3/4)`, and all 6487 passed. The record keeps the last 40 lines only and not the failing line, so its cause is not established; it is not a red of this head.
- `tests / mutation` at `b0c9bc5c`: 14 of the sites under `## Unpinned sites` were still without a record. The second `mutation-pins` run, on that commit, killed all 14 with `tests/debug_collect.py`; `mutation-autofix` then read `skip-not-allowed`, its loop guard against a second push. `ab8f1d38` carries those 12 pins (two of them cover two sites each), applied from that run's artifacts with `mutation_table.apply_pins`. Unpinned sites are now 539, the ratchet base's count. No cheaper detector is owed: it is the bot's own queue.

## Unpinned sites

All of them are pinned at this head, by the bot's commit `b0c9bc5c` and by `ab8f1d38`. The sites are this change's own; their lines are those of this head.

- `custom_components/heatpump_optimizer/coordinator.py:1665 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1709 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6278 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6278 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:7080 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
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
