R11-SEAM-cycle-reporting, part 2: part F's minute trace and bundle readers on the cycle seam. It ports the part F build (`archive/handoff/r10-draw-map-evidence-f` `880b015c8b`, its own diff `7167747213..880b015c8b`) and builds roster carries 0 to 6 per the approved note `design/r11-seam-cycle-reporting-p2` `7f7d3254b5` (`Design review: approve`, `design-verdict/r11-seam-cycle-reporting-p2` `0274f2ca36`). No finder harness: owner report (#3106 item 4).

What changes, per carry:

- **Carries 0 and 1 (S2, S4).** The debug week is `hpo-debug/2`: a minute trace of every mapped input (`trace`), lifecycle rows (`lifecycle`), the learner freeze and input verdict on each cycle row, and a version per section in the manifest (`debugger.SECTION_VERSIONS`), the shape marker an instrument reads. Text columns ship (S2) through `debugger.trace_cell` and the download's own redaction. `dev/governance/dimensions/D15.md` step 5 names the trace (S4); the field table is under `## Figures`.
- **Carry 2.** `diagnostics.async_get_config_entry_diagnostics` redacts the entry's other sections first, measures them with `debugger.rest_bytes`, and hands `INLINE_CAP_BYTES - rest_bytes(sections)` to `DebugCollector.async_bundle`, `fit_download` and `capped`: one limit for the drop order and for the last judge. `DOWNLOAD_HEADROOM_BYTES` keeps its value and now stands only for Home Assistant's own sections and the bundle's growth under redaction. The drop order stays part F's.
- **Carry 3.** The minute sampler reads `pump_arbiter.state_for(coordinator).last_pass`. The manifest's absent arm reads `absent: no arbitration pass under Control on a flow set-point install`.
- **Carry 4.** Kept as disclosed (approved note, C10): one store document. `docs/configuration.md` carries the re-measured volume.
- **Carry 5.** `debug_ingest.sweep_levels` reads `diagnostics_view`'s `last_sweep`: a level under `draw_range.SEGMENT_STEADY_MIN` steady minutes, or with no drawn mean, is collapsed and never a point, and `sweep_fit` weighs a kept level by its minutes. `debug_ingest` stage 6 and `draw_map_linearity.py`'s `sweep` section read it. No release on this branch's base writes `last_sweep` (see `## Forward-carry`); with no record the stage is unfinished, never passed.
- **Carry 6.** `draw_range.diagnostics_view` publishes `map_rows` (the store record's column strings) and `window_rows` (one comma-joined string per column of `draw_range.WINDOW_COLUMNS`), absent when empty.

Departures from the note, each for a measured reason:

- **The view reads `DrawRange.as_dict()` and extracts no row builder.** The note's extracted `DrawRange` method measured `class_excess_loc` 17188 against the budget 17183 (`DrawRange` 300 -> 305 lines, at `GOD_CLASS_LOC_LIMIT`). Reading the store record itself gives the note's invariant (the record and the download cannot disagree) with no second builder and no class growth.
- **No `debugger.pass_record` function.** It wrapped one expression read once; the sampler reads the arbiter's state where it samples (`coord_footprint`, see `## Architecture score`).
- **The carry 6 check is in `tests/debug_collect.py`, not `tests/features.py`.** `tests/entities.py` refuses growth of the frozen `tests/features.py`; part F's edits to it are net zero lines here.
- **The bundle's `diagnostics` is the raw coordinator snapshot**, as before; the whole file's redaction pass covers it. The draw rows are therefore in a download three times: the accuracy store's record, the bundle's snapshot and the `coordinator` section (the design review's note said twice).

Alternatives not taken: those of the note (`diagnostics.py` publishing `as_dict()`, refusing carry 6, a larger headroom constant, measuring in `capped` alone, a rebuild of F); and a `survivor_triage` verdict for the one site no check killed (`trace_summary`'s doubled unread-start condition), which lost to deleting the redundant condition (`_block_span`).

Roster carries of this group, each by its index (`jq '.carry'` of the group at `576124696c`):

- Carry 0: built (the `hpo-debug/2` week and download, the field table under `## Figures`).
- Carry 1: built for S2 and S4, the two rulings routed here.
- Carry 2: built (`debugger.rest_bytes`, one limit), P7 re-measured under `## Figures`.
- Carry 3: built (the sampler reads `ArbiterState.last_pass`).
- Carry 4: built as the note decides: disclosed in `docs/configuration.md`, no per-day trace store.
- Carry 5: built (`debug_ingest.sweep_levels`, `sweep_fit`); it reads a real record once `last_sweep` lands (`## Forward-carry`).
- Carry 6: built (`map_rows` and `window_rows` in `draw_range.diagnostics_view`).
- Carry 7: built, pins for the module constants in `tests/guard_pins.py` (D3-wave fafb0d2c, 676e8bfb).
- Carry 8: built, pins for `_accumulate_energy` in `tests/guard_pins.py` (D3-wave ab918806).
- Carry 9: built, pins for `_build_data_dict` in `tests/guard_pins.py` (D3-wave ac6bedc7).
- Carry 10: built, pins for `_build_plan_views` in `tests/guard_pins.py` (D3-wave 4498461f, 3304e65b; a28fd1af is a non-finding, its line gone since `38e231f9c3`).
- Carry 11: built, pins for `_capacity_caps` in `tests/guard_pins.py` (D3-wave 79db73ec, 9c82d861).
- Carry 12: built, pins for `_close_score_day` in `tests/guard_pins.py` (D3-wave 134126ee, b7623a64).
- Carry 13: built, pins for `_contract_comparison` in `tests/guard_pins.py` (D3-wave 6aeb83e5, d06a2d8e).
- Carry 14: built, pins for `_dhw_setpoint_sweep` in `tests/guard_pins.py` (D3-wave faf82299, feed2751, 29bad645).
- Carry 15: built, pins for `_maybe_run_fuse_advisor` in `tests/guard_pins.py` (D3-wave ceee2440, 341d807c).
- Carry 16: built, pins for `_mixing_valve_view` in `tests/guard_pins.py` (D3-wave d5ce59f9).
- Carry 17: built, pins for `_narrative_view` in `tests/guard_pins.py` (D3-wave 7398de95).
- Carry 18: built, pins for `_power_headroom` in `tests/guard_pins.py` (D3-wave d8101520).
- Carry 19: built, pins for `_thermal_view` in `tests/guard_pins.py` (D3-wave 205660ee).
- Carry 20: built, pins for `_warm_seeded` in `tests/guard_pins.py` (D3-wave b028ad9d).
- Carry 21: built, pins for `async_diagnose_interval` in `tests/guard_pins.py` (D3-wave 65175bb2).
- Carry 22: no pin, a non-finding: `async_run_optimization`'s boundary (D3-wave 61e748f0) is gone since `1c935b8d8a`; the remaining `==` in `_note_solve_failure` is pinned by fafb0d2c.
- Carry 23: no pin, a non-finding: `async_simulate`'s guard (D3-wave 9dcd374a) is already killed by `tests/features.py`, ledger row `HeatPumpOptimizerCoordinator.async_simulate.BOOLOP.6c3e48ee.json`.

## Head

`028ca6e8fc446d34e2f347de4e32f52a0f219a44` merges origin/main `39c91a61a1` into `025d484e3d`. One conflict, `tests/guard_pins.py` (the pin-function block and the `main()` loops): union, keeping this branch's `_cycle_reporting_pins` and main's `_solver_pins_A..E`. Every line each side added is present in the result. `guard_pins.py` passes (274 checks) and `structure.py` passes; no full gate, no full prepr.

`025d484e3db81beb493a979900673ee306e22e55` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/3984.md`. The authored code head is `3ed81713000a1d3342110698613a87f7886afd9f`.

`a1b4fd6ba84e1ed140201a9c0396e23458d83caa` merges origin/main `fc03312229` into the authored code head `3ed81713000a1d3342110698613a87f7886afd9f` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`3ed81713000a1d3342110698613a87f7886afd9f` is the code head: `43d38efbc7`, where the figures below were first taken, plus one commit that renames three test-local names in `tests/debug_collect.py` (`python3 tests/closure.py no-copies` read `_T`, `_tr` and `_fit` as copies of `defrost._T`, `topology._tr` and `room_history._fit`; it prints no `COPY-CLAIMED` line at the head). `tests/debug_collect.py`, `tests/guard_pins.py`, `tests/structure.py` and `r11_cycle_p2_mutants.py` were re-run at the head and read as written below. It is cut from #3845's head `2eaf6b1d29` (which merges origin/main `7a9d34db47`), because R11-SEAM-cycle-reporting had not merged when this part was built; `git merge-tree --write-tree origin/main HEAD` reports no conflict at origin/main `4c44f71788` (2026-11-30T08:30Z). Handed off stacked on #3845 by the orchestrator's inbox ruling (`inbox/r11-seam-cycle-reporting-p2` `280c6585a7`, line 1): every figure below is three-dot against `2eaf6b1d29`, and the pull request opens only after #3845 merges and main is merged in.

## Mutation proof

`python3 dev/audit/harnesses/r11_cycle_p2_mutants.py` applies each edit alone to a `git archive HEAD` copy and runs `tests/debug_collect.py` and the three replay tools' gate checks there. Null (unedited copy): no failing check. Every mutant fails at least one check, by name:

- hook reads `None`: "the arbiter's pass record, a mapping or a dataclass instance, …" and "the trace's hook reads the arbiter's own state: …"
- view drops `map_rows`; view drops `window_rows`: "the draw-range view carries the map rows as the store record's column strings …"
- `_fits` reads the constant cap; `async_bundle` drops the limit: "a replay half that would take the download past the inline cap …" and "with the entry's other sections heavier than the headroom, a download one byte over its cap drops the oldest trace day …"
- `rest_bytes` measures nothing: those two cap checks' siblings "a bundle carried inline at exactly its cap …", "the bundle's bytes and the other sections' sum to the entry's part of the file exactly …", "with the entry's other sections heavier than the headroom …" and "its null: with the drop order fitting to the constant cap …"
- `rest_bytes` measured at top level (the note's measure-depth carry): "a bundle carried inline at exactly its cap …" and "the bundle's bytes and the other sections' sum …"
- `diagnostics` judges with the constant cap: "its null: with the drop order fitting to the constant cap …"
- `diagnostics` measures nothing: three of the cap checks above
- sweep level kept whatever its minutes: "debug ingest: a sweep level with no steady minutes, or fewer than a steady run's, is collapsed …" and "debug ingest: the sweep's fit weighs a level by its steady minutes …"
- sweep fit weighs by presence: "debug ingest: the sweep's fit weighs a level by its steady minutes …"

The diff's added lines, all of them rather than the first 40: `python3 -I tools/audit/seat/mutant_run.py --diff 2eaf6b1d29...HEAD --path custom_components --cmd DRIVER --max-mutants 600` (DRIVER: `tests/debug_collect.py` and the three replay tools' gate checks, in a `git archive` copy) exits 0 with no `SURVIVED` line over every mutant `--list` prints for that path. The same run over `--path tools/replay` is under `## Unpinned sites`.

The ledger's own mutants over the sites the diff adds: `tests/mutation_table.py --pin-killed --base 2eaf6b1d29 --scripts tests/debug_collect.py` in a scratch worktree printed "PIN KILLED: 54 pinned, 0 left unpinned" (`## Unpinned sites`). Its first drive, one commit earlier, left one site alive (`trace_summary` `BOOLOP`); the redundant condition was deleted rather than triaged.

## Null control

- Carry 2, in the suite: "its null: with the drop order fitting to the constant cap and only the last judge measured, the same download drops no trace day and comes back as the summary" patches `debugger._fits` to ignore its limit and reads `inline: False` with `dropped == []`; with the limit reaching `fit_download` the same download reads `trace: the oldest 1 of 4 blocks` and stays inline.
- Carry 3: a setup whose arbiter state holds no pass record traces no arbiter cell (`_none == {}` in the hook's check), and a dataclass type in place of an instance traces none.
- Carry 5: the planted sweep's draw follows its level at gain 1.0; the minutes-weighted fit reads 0.944 and the same levels weighed by presence 0.52 (`draw_map_linearity.py`, `RESULT sweep_draw_on_level_gain`). A download with no sweep on record leaves `sweep-levels` unfinished.
- Carry 6: an empty store's view has neither key, and a window stored before its commands has two columns, in the same check.
- The trace's replay null (`d15_trace_budget.py --replay-null` on a `dbg_bundle_gen.py --days 7` bundle): offenders from the replay half and from the trace are equal, and the perturbed hot-water column moves them. On a one-day bundle both read none, so the null reads nothing there; the harness's docstring now says which bundle it needs.

## Figures

Base for every "base" reading: `2eaf6b1d29`, R11-SEAM-cycle-reporting's pull-request head (#3845), which this branch is cut from (see `## Friction`). Head readings at the SHA under `## Head`.

- `PYTHONPATH=tests/hastub python3 tests/debug_collect.py`: every check passes at the head. The checks this part adds or changes are named under `## Mutation proof`; `RESULT near_cap_redaction_growth` prints the bundle's growth under redaction, Home Assistant's share of the file and the headroom on the near-cap download.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: every check passes at the head, the 23 pins of `_cycle_reporting_pins` among them.
- `python3 dev/audit/harnesses/r11_cycle_p2_mutants.py`: `RESULT null failing=0`, `RESULT generator_null failing=0`, `RESULT mutants=14 survived=0`.
- Carry 2, P7 re-measured: `PYTHONPATH=tests/hastub:tests:custom_components:tools/replay python3 -I dev/audit/harnesses/d15_trace_budget.py --bundle B`, B from `PYTHONPATH=tests/hastub:tests python3 tools/replay/dbg_bundle_gen.py --days 7 --out DIR`. `RESULT all 7 snapshots` and `RESULT snapshots thinned to 2` both print `fits=True`; `RESULT draw_rows` prints the rows at `MAP_ROWS` and `WINDOW` in each of the three places a download writes them; `RESULT rest_sections` prints the measured rest and the limit. The owner's download that read a 226-byte margin at `35402f7817` is not in the tree and was not available to this seat, so that margin is not re-taken on it: the figure here is the generated week's, and the cap no longer depends on the margin because the limit is measured per download (the heavy-sections check).
- `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/draw_map_rows.py --synthetic`: `RESULT store` prints `added_bytes` for the rows as stored, compact; it reproduces the carry's figure at this head.
- Carry 4: `PYTHONPATH=tests/hastub:tests:custom_components:tools/replay python3 dev/audit/harnesses/d15_trace_budget.py --writes` (27 columns, each changing in 0.3 of its minutes), `--writes --change 0.1`, and `--writes --columns 0` (the ring without a trace): `RESULT option_on store_bytes_written_per_day` is the per-day list `docs/configuration.md`'s range is read from, day 7 last; `option_off` is the null and reads zero on every day.
- `d15_trace_budget.py --replay-null B` on the seven-day bundle: `RESULT offenders_replay_half` / `offenders_trace` with `equal=True`, `RESULT offenders_perturbed` with `moved=True`.
- Carry 5: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/draw_map_linearity.py`: `RESULT sweep_levels_kept`, `RESULT sweep_draw_on_level_gain` beside `null_weighed_by_presence`.
- Redaction growth (the note's carry): bounded by the count of replaced values times the 12 characters of `**REDACTED**` less the shortest value replaced; the headroom covers 21,845 such values (`262144 // 12`) if every one were empty. On the near-cap download nothing in the bundle is redacted and the growth reads zero.
- `python3 tests/structure.py`: no row breached; `class_excess_loc` at its budget.
- `node tools/policy/policy_lint.mjs --budgets`: `dev/governance/dimensions/D15.md` at its cap.
- `node tools/policy/field_coverage.mjs`: `FIELD COVERAGE ok`, `refused=0`: the port adds no input a pinned grader registers, so no p1/p2 split.
- The scoped gate, selected by `python3 tests/closure.py select --diff 2eaf6b1d29` and run script by script with `PYTHONPATH=tests/hastub`, `GOLDEN_MODE=drift`, `GOLDEN_REF=2eaf6b1d29`: every script exits 0 at the head or at an ancestor whose later commits touch none of its closure (all 30 at `235618031a`; the one later commit adds a harness arm, and `tests/harness_headers.py` and `tests/structure.py` were re-run at the head). `tests/stress.py` is left to CI. `tests/nightly_ha.py`'s A16 row count now subtracts `rest_bytes`; its lane needs a Home Assistant image and was not run here, and its judge (`check_a16`) is exercised by `tests/debug_collect.py`.

The debug week's fields, each with the D15 step that reads it, its bytes over 168 h at indent 2 on the generated week (`RESULT section_bytes_168h` of the `--bundle` run above) and its retention. All are in one store document and one download; all pass the download's redaction (`_without_private_ids`, `async_redact_data`, `_without_values`).

| field | D15 step | 168 h size | retention |
|---|---|---|---|
| `manifest` (`sections`, `trace`, `dropped`, `replay`, self-tests) | 1 intake, 3 ingest | `manifest` | built per download |
| `lifecycle` | 1 version seam | `lifecycle` | newest `LIFECYCLE_ROWS` |
| `replay` | 2 privacy gate, 5 timeline replay | `replay` | built per download from the recorder; cut second |
| `stores` | 4 store replay, 6 monitor re-run | `stores` | as stored; never cut |
| `trace` | 5 timeline replay (`--trace`), 8 anomaly to seam | `trace` (with the arbiter's columns as an upper bound) | seven UTC-day blocks; oldest cut third |
| `cycle_rows` | 6, 7 row scan | `cycle_rows` | the week; never cut |
| `payload_snapshots` | 7 row scan | `payload_snapshots` | one a day; thinned first |
| `diagnostics` (the coordinator snapshot, with `draw_range`'s `map_rows`, `window_rows` and, once written, `last_sweep`) | 3 ingest stage 6, 8 | `diagnostics` plus `RESULT draw_rows` | built per download; never cut |

## Raise justification

`dev/governance/config/policy_budgets.json` raises `dev/governance/dimensions/D15.md` 824 -> 832 tokens for the one line naming the trace in step 5, which owner ruling S4 (2026-11-14, roster carry 1) asks this pull request to prepare. It is a policy change and merges only on the owner's approving review.

Payments tried: a shorter line, cutting another step of the brief, and leaving the trace out of it; each refused, with its measurement or reason below.
- A shorter line. Three wordings measured with `node tools/policy/policy_lint.mjs --budgets`: "or a `--trace` window", "or `--trace`'s window" and "(`--trace`: the trace)" each read 830 against the cap 824. The file sits exactly at its cap at the base, so no wording that names the trace fits. Refused; part F's reviewed wording is kept.
- Cutting another step of `D15.md` to make room. The brief is in the owner's words and each step names an instrument a D15 seat runs; no sentence there is spent. Refused.
- Leaving the trace out of `D15.md`. A D15 seat reads its brief, not this pull request; ruling S4 decides it. Refused.
- Moving, sharing or refactoring code instead. The architecture score reads no policy file, so the `D15.md` hunk moves neither reading and no code change pays for it. The line below is `budget_raise_gate.py --check-body --base origin/main --head <head>`'s own measurement at the pull-request head, the code head merged with origin/main `da4b59e381` (#3845 merged). At the code head alone, three-dot over its merge base `2eaf6b1d29`, it reads dS -0.0011 WORSENS, the figure under `## Architecture score`; the merge with main moves it by -0.0001. Either way the cost is the `coord_footprint` 2529 -> 2531 explained there.
Architecture score: dS -0.0012 WORSENS

## Architecture score

`python3 tools/audit/archscore/score.py --diff 2eaf6b1d29 HEAD` prints "Architecture score: dS -0.0011 WORSENS (inadmissible: coord_footprint 2529->2531)".

- `coord_footprint` 2529 -> 2531: `debugger.async_setup_debugger`, a function handed the coordinator, gains the minute sampler's two statements, the callback's body and its timer registration. The trace is new capability and its sampler has to be registered where the collector is, with the coordinator whose arbiter state it reads. Part F's port read 2532; deleting the one-line `pass_record` wrapper took one statement back, and moving the callback into a `DebugCollector` method would move the same two statements to a class the metric does not charge, which is no improvement and was not done.

## Unpinned sites

`python3 tools/pr/ci_predict.py --base 2eaf6b1d29 --only mutation` names the sites the diff adds. `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base 2eaf6b1d29 --scripts tests/debug_collect.py`, run in a scratch worktree and not committed (the pins are `mutation-autofix`'s), printed "PIN KILLED: 54 pinned, 0 left unpinned": each site below is KILLED by `tests/debug_collect.py` under the ledger's own mutant.

- custom_components/heatpump_optimizer/debugger.py:122 CONST: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:260 BOOLOP: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:260 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:262 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:265 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:270 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:275 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:278 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:285 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:290 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:296 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:298 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:304 BOOLOP: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:304 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:306 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:308 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:313 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:315 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:320 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:331 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:334 BOOLOP: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:334 CMP_BOUND: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:334 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:339 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:346 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:361 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:364 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:373 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:390 CMP_BOUND: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:391 CMP_BOUND: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:564 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:665 CMP_BOUND: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:672 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:683 CMP_BOUND: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:683 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:701 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:705 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:727 CLAMP_DROP: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:730 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:790 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:794 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:808 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:810 CMP_BOUND: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:810 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:817 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:818 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:956 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:974 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/debugger.py:995 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/diagnostics.py:420 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/diagnostics.py:437 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/diagnostics.py:446 RETURN_DEL: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/draw_range.py:961 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)
- custom_components/heatpump_optimizer/draw_range.py:963 GUARD_OFF: pinned by mutation-autofix (KILLED by `tests/debug_collect.py`)

The stale pin the diff edited (`diagnostics.py` `async_get_config_entry_diagnostics` `RETURN_DEL 761dddb6`) was deleted by hand. One added site no check killed, `trace_summary`'s `BOOLOP` on its doubled unread-start condition, was removed with the condition (`_block_span`).

Sites under `tools/replay/`, which the ledger does not cover: `python3 -I tools/audit/seat/mutant_run.py --diff 2eaf6b1d29...HEAD --path tools/replay --cmd DRIVER --max-mutants 600 --report-only` drew every mutant of the added lines there (`--list` counts them), DRIVER being `tests/debug_collect.py` and the gate checks of the three replay tools. Its `SURVIVED` lines are of four kinds, by the function the line is in:

- inside `gate_checks`, `_sweep_gate_checks` and `planted_sweep` (`debug_ingest.py`, `debug_replay.py`, `dbg_bundle_gen.py`): value check. Each is an edit to a check's own planted value, probe index or vacuity bound, not to code a check reads; the checks they sit in pass on the unedited tree and fail under every mutant of the functions they call that `## Mutation proof` and this run drew.
- `debug_replay._attrs_in_force`, the walk's start index 0 -> 1: value check, equivalent. `found` starts as the first row's attributes, so skipping row 0 reads the same list ("the attributes in force at a minute are the newest row's at or before it, and the first row's before any" passes both ways by construction).
- `debug_replay.main`'s `--trace` argument and its `trace_document` call: value check. CLI glue no gate check runs; `PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_replay.py --bundle B --trace` on the generated one-day bundle exits 0 with `RESULT smoke_verdict=pass`, and deleting either statement makes `--trace` an unknown argument or replays the replay half, which `d15_trace_budget.py --replay-null`'s perturbed arm separates.
- three statements of `dbg_bundle_gen`'s generator, which no gate check runs: value check. `r11_cycle_p2_mutants.py`'s `GENERATOR` arm generates a one-day bundle and ingests it in the copy: its null fails nothing, and the cycle row never built, no trace built and an empty trace each end in a non-zero exit (`AttributeError` in ingest, `NameError` in the generator, `smoke_verdict=fail`). The third statement is the builder's `return`, whose deletion hands `main` a `None` to serialise.

The 26 D3 survivors (class I1, #3755), per ADR-011 parts 2 to 7, all in `coordinator.py`: 23 are pinned in `tests/guard_pins.py` (`_cycle_reporting_pins`), each with its row under `tests/mutation_ledger/killed_by/coordinator.py/`. Each pin was run under its own patch, taken from `mutation_table.candidates()`: the script as it was before the pins exits 0 under the patch, the pinned script fails the pin's own check, and passes without the patch. Three are non-findings and get no pin:

- `D3-wave-61e748f094f2daa8` (`async_run_optimization` `CMP_BOUND`): the mutated text is gone since `1c935b8d8a` (R11-SEAM-cycle-solve).
- `D3-wave-a28fd1af46c39331` (`_build_plan_views` `BOOLOP`): the mutated text is gone since `38e231f9c3` (R11-SEAM-plant-model).
- `D3-wave-9dcd374ac007dfc9` (`async_simulate` `BOOLOP 6c3e48ee`): `tests/features.py` already kills it ("T2: a what-if that capped no power carries no power_cap_breach_c …") and its ledger row exists.

Two pins, `D3-wave-ceee24404849933e` and `D3-wave-341d807c3a3d361d` (`_maybe_run_fuse_advisor`), are kept although the judge's probe no longer runs at this head: its fixture is a `types.SimpleNamespace`, which `solve_gate.gate_for` cannot key weakly. With a weak-referenceable owner and the probe's inputs the mutated lines survive the script as it was and the pins kill them. A reviewer who reads ADR-011 part 4 as making these non-findings deletes the two `_crp_pin_*` functions and their two ledger rows.

## Red checks

- `budget-raise-gate / budget-raise-gate` (`budget-raise-gate`): red by design until the owner's approving review at the head; the diff raises `files_tokens` for `dev/governance/dimensions/D15.md` (see `## Raise justification`). No cheaper detector exists: the gate is the first reader of a raise, and `policy_lint.mjs --pr-body` already predicts it before the push at no standing cost.
- `tests / mutation` (`mutation`): red until `mutation-autofix` commits the pins for the 54 sites the diff adds, each already measured killed (`## Unpinned sites`). The cheaper detector is `ci_predict.py --only mutation`, which names them before the push in under a minute; the pins themselves are the bot's by `ci-autofix.md`, so nothing cheaper than its one run exists for the commit.

## Approval

No owner review is on record yet. The orchestrator's inbox ruling (`inbox/r11-seam-cycle-reporting-p2` `280c6585a7`, line 1) states an approval of the raise under mandate 6893738184; this seat has not verified the mandate, and `budget-raise-gate` judges it at the head. The diff changes policy in two places: one line of `dev/governance/dimensions/D15.md` (step 5 names `--trace`) and that file's cap in `dev/governance/config/policy_budgets.json`. Owner ruling S4 of 2026-11-14 (roster carry 1) asks for the line to be prepared in this pull request; it merges only on the owner's approving review at the head.

## Forward-carry

- `last_sweep` is written by `draw_range.sweep_yield` on `fix/r11-seam-learners-p2` (`d78a39d574`), which is not on main and has no roster group at `576124696c`. Carry 5's reader is built against that record's shape (`levels[].level_kw`, `drawn_mean_kw`, `steady_minutes`) and reads nothing until it lands; a change to those three keys there breaks the reader, and `debug_ingest`'s gate check "a download with a sweep on record passes sweep-levels …" is the control. The note routed the edge to the orchestrator. Lands in `dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster`, the brief of the group that lands `last_sweep`: R11-SEAM-learners, which the orchestrator's inbox ruling names as this carry's destination and the relay folds. Carry: dismissed: the destination is R11-SEAM-learners, written as a dismissal only because `carry_audit.py` cannot read that token (see `## Friction`)
- The three D3 non-findings above are returned to the judge with the evidence in `## Unpinned sites`. Carry: #3755

## Friction

- finding-propagation.md: unenforced: `tools/audit/carry_audit.py`'s `GROUP_TOK` matches upper-case tokens only, so a marker naming a roster group with a lower-case part (R11-SEAM-learners) reads `UNROUTED`, never routed or bad: `python3 -I tools/audit/carry_audit.py check --body F` over a one-line `## Forward-carry` item ending in that marker prints `0 routed, 1 unrouted`, and the same item ending `dismissed: <two words>` prints `1 routed` (the control). `body_push.sh` therefore refuses the named carry as BODY-LINT and never reaches its CARRY-LANDED arm. Carry: dismissed: an instrument defect outside this group's seam, reported here for the orchestrator who dispatches the governance lane

- fixer.md: contradiction: the brief has this branch start from R11-SEAM-cycle-reporting's merge, and the seat was dispatched at origin/main `7a9d34db47` with #3845 open; the branch is cut from #3845's head `2eaf6b1d29`, so every three-dot reading against origin/main carries part 1's diff (`closure.py select` reads MODE: FULL from part 1's `tests/case_closures.json`; `ci_predict.py` reads 36 `merge-subject-pr` refusals from part 1's merge commits). Carry: dismissed: it ends when #3845 merges and this branch merges main; no later stage is constrained
- ratchet-budgets.md: cost: the approved note's extracted `DrawRange` row builder breached `class_excess_loc` by 5 with the class at `GOD_CLASS_LOC_LIMIT`; the view reads `as_dict()` instead. Carry: dismissed: resolved in this diff, no later stage is constrained
- defect-root-cause.md: unenforced: part F's `tools/replay/debug_replay.py` trace functions reached the port with nine mutants no gate check killed; `mutant_run.py`'s first 40 mutants in file order never reach `tools/replay/` behind `debugger.py`'s. Carry: dismissed: the checks are added in this diff

