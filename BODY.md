R11-OUTSIDE-HYBRID-SOURCE-P3B, part 3b of #4001: the hybrid second heat source made reachable. Credit to Markus8510 for the request and the description of the boiler plant in #4001.

Group R11-OUTSIDE-HYBRID-SOURCE-P3B, the split adopted on 2026-12-11 under mandate 6893738184 (handoff-wip/r11-outside-hybrid-source-p3 aa5ed1231a BLOCKED.md), after R11-OUTSIDE-HYBRID-SOURCE-P3 (#4249) merged. Approved designs 558aa60aa6 sections 3 to 5 and 4f7c96badd D6, D7. P3C (payload block, sensor, `describe_setup`) follows.

- `const.py`: the mode's eight keys, moved from `hybrid_source.py`, because `config_flow.py` now reads them too; the cost entity's age limits: 26 h for a sensor that re-reports (`INPUT_MAX_AGE_MINUTES`), unbounded for one that reports only on change (`INPUT_ON_CHANGE_MAX_AGE_MINUTES`, as the energy counters).
- `hybrid_source.py` (pure, no Home Assistant import): `refusal` (D7: one error key each for no valve, the direct-fed slab, the two-tank layout, a drawn slab shunt and the wood group; the layout is `ThermalParameters.topology_layout`'s), `offered`, `cost_per_kwh` (D6: the cost entity while fresh, else the number, a negative value no price), `source_step`, `forecast` (reads both entities through the caller's `InputReader` and returns `ForecastSeries`' `second_source`/`source_cost`, held across the horizon, or none), `replay` (the interval's source kWh and store charge kWh off the kernel's step ledgers) and the `Observed` side table. `freeze_fields` now fills `hybrid_store_charge` and raises `hybrid_source` while the replayed interval delivered heat, and fails closed while the source is available and no replay exists.
- `config_flow.py`: the eight rows in a `hybrid` section of the plumbing page (the seven settings render once the mode is on, as the wood block does); `_plumbing_errors` adds the D7 refusal on the mode's field. `EntryConfig` parses the four numbers.
- `coordinator.py`: `_solve_record` passes `hybrid_source.forecast`'s fields into `ForecastSeries` and records the availability reading; `_async_learn_interval` replays the closed interval with the source (`_observe_hybrid_interval`, a named worker call `_hybrid_replay`; `_replay_step` takes the source). seam_map: `coordinator._observe_hybrid_interval` `learning`.
- Strings: the section, eight fields and five error keys in `strings.json` and en, sv, de, fi, nb, da; the card's input-health labels for the two entity slots in the same six (`www/heatpump-optimizer-card.js`, which `tests/card.mjs` holds equal to the options flow's labels).
- `docs/configuration.md`: the eight rows and the paragraph under *Heating system and heat storage*. `docs/setup.md`: the supported-installs block regenerated with its new row, from the registry row `hybrid` (gate `hybrid_source.offered`, `also_needs` the mode's key) in `dev/audit/config/supported_installs.json`.

Design choices the reviewer may weigh:
- The season switch is read `UNBOUNDED`, as the fault flag is: an `input_boolean` that holds its state for weeks would otherwise read stale and switch the source off. It is unavailable only when Home Assistant reports it unavailable or unknown, so P3a's `stale` reason is not reached through this read.
- Capacity and hold temperature are numbers whose 0 means "not set" (uncapped; tops the flow up to the curve), the valve target's existing pattern; `tests/config_flow_steps.py`'s clearable-roster census admits one undefaulted number only.
- The cost entity takes `sensor` or `input_number`, not `number` (a device's setting is not a fuel price).

Design 558aa60aa6 section 6's two decisions, built by #4249 and still **pending owner confirmation**, are unchanged here: D8's freeze kinds as written, and "turn off the boiler automation" read as suspending the mode.

Alternatives not taken: the reads and the source resolution in `coordinator.py` (first cut; `coordinator.py` would compute, and `class_excess_loc` read +43); hybrid helpers handed the coordinator (the architecture score read `coord_footprint` +16 for them); `_replay_interval` given a worker-function parameter (`tests/deployment_shape.py` refuses a worker call site it cannot resolve to a named object); the keys left in `hybrid_source.py` (two modules read them, so `const.py` per fixer.md step 17).

The brief's carries, each built here:
- Carry 0 (#4147's D12 survey, the generic external-heat rows): item (1) was built by #4202 part E (`external_heat.reading_of`), item (2) by #4147; item (3), the wood-only sites, is pinned by the check "the hybrid source is no wood" (wood_furnace_on false, detector off, no wood tank; null on a wood install).
- Carry 1 (items 13a438b3): row 15, override units, built by #4202 part E; row 12, the generic keys read as wood, pinned by the same check.
- Carry 2 (items 21c7c415): the supported-installs block regenerated with `enumerate.py d12-installs --markdown`, its new row from the registry row `hybrid`.
- Carry 3 (items 9c9c21e3): forecast row "no valve (carry 9c9c21e3)": a stored mode on no valve passes no `second_source` to `ForecastSeries`.
- Carry 4 (items 2b6ab7c0): the map-on fixture in `tests/features_plan.py`.
- Carry 5 (items 17e604f4): the "part 3b D12 rows" check in `tests/features_plan.py` (compressor on/off, capacity tariff, combi store, tanks 10 and 35 L, smart-read valve, no valve; the grid fee rides the prices).

## Head

`b0f762b8ad4c6440d804cc7f3e521ed19371c237`, origin/main `cf026a6036ad478fb278d07a6069dfb5e679d285` (v10.4.4 and #4256) merged (`git merge --no-edit origin/main`, commit `bcacf50029`) into `1cb0f971b0476b0d9c70bcce5105cead71447c38`, which was cut from `9352f485a7d5c7ee8696ae7fe5b5a55fdaf3ffa1`; the new merge base is `cf026a6036`. Merged and measured 2026-12-13T05:50Z to 2026-12-13T07:22Z (`date -u`); figures below not marked as re-taken describe `1cb0f971`.

Conflicts resolved: `strings.json` and the six translations keep both sides' config error keys (the five `hybrid_*` refusals, then #4256's `no_setting_found`), valid JSON; `tests/golden/claimed_drift.txt` is main's file with main's own #4244 `config_flow` claim replaced by this branch's, under `claims-for: 10.4.4`; `tests/golden/config_flow.json` re-recorded (`golden.py --record --only config_flow`), because #4244's find index now also lists the `hybrid_source_*` fields (plain 216 -> 217 options, seeded 241 -> 249, none removed); `tests/structure_budgets.json` is the ledger driver's sum and equals the measured rows.

Repairs past the merge, each a red at the head the scoped gate or its prelude read: `hybrid_source.replay` renamed `replay_kwh` (`6c947713e9`; `python3 tests/closure.py no-copies` read `COPY-CLAIMED` against `tests/boost_drift_replay.py` and `tests/debug_collect.py` already at `1cb0f971`, and passes at the head); the two hybrid read-only census slots in `tests/features.py` on one `dict.fromkeys` line (`228dabad3f`; `tests/entities.py`'s freeze read 106246 lines over the frozen 106244 already at `1cb0f971`; `ALL 3076 ENTITY CHECKS PASSED` at the head, with the #1526 census block `ALL 2 FEATURES BLOCK PASSED`); the hybrid pair added to `tests/config_flow_steps.py`'s `_PREDICATE_PAIRS` (`0b284aa208`; #4244's census read `unflipped 1 of 9` after the merge, `ALL 881 checks PASSED` with it, the failing run being its null control).

## Mutation proof

Killing check `tests/features_model.py`, section "R11-OUTSIDE-HYBRID-SOURCE-P3B".

The fix's own reverts, the two one-for-one edits `vacuous_probe.py` (proto/vacuous-probe) draws as rule C, each the line restored to its base text: `coordinator.py:1658 LINE_REVERT` (`ForecastArrays.series` drops the source fields) and `coordinator.py:6201 LINE_REVERT` (`_solve_record` passes no source). `python3 tools/audit/seat/mutant_run.py --probe --diff 9352f485a7...HEAD --spec <the probe's --spec-out> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`:

- PROOF coordinator.py:1658:LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF coordinator.py:6201:LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit

Each fails the check "the scheduled solve's forecast carries the source…" for the reason the fix states: with the line reverted no forecast row carries a source.

The diff's drawn mutants over `hybrid_source.py`, `coordinator.py` and `entry_config.py`, `python3 tools/audit/seat/mutant_run.py --diff 9352f485a7...HEAD --path <each> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`: 72 drawn (`--list`), `EXIT 0`: none survived. Before it, a second run read three survivors, each answered: `_observe_hybrid_interval`'s unconfigured guard (equivalent: the step is `None` unconfigured) deleted, and the replay's hour of day pinned by the interval check (03:30 reaches the worker as 3.5). The first run's 15 survivors were each answered in the tree before this run: the two coordinator hooks and the `EntryConfig` defaults by the check "the coordinator's two hooks", the zero-cost and sub-kW boundaries by two forecast rows, the replay's small-interval comparisons by a 0.3/0.2 kWh row, `forecast`'s unconfigured guard by the null row with a season switch still stored; `cost_per_kwh`'s trailing `return None` (an equivalent mutant) was removed by rewriting the loop as one `next(...)`.

The failing test first: the head's `tests/features_model.py` against the merge base's production code stops at `TypeError: freeze_fields() got an unexpected keyword argument 'interval'`.

## Null control

Mode unconfigured (the D12 null): every solve fixture is byte-identical to the merge base (`GOLDEN_MODE=drift GOLDEN_REF=9352f485a7 python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked`; re-taken after the merge at `228dabad3f`, `PYTHONPATH=tests/hastub python3 tests/golden.py` against origin/main `cf026a6036`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`); only `config_flow`, the options catalogue, moves (claimed). The solve's forecast carries no source field and no hybrid reading is recorded, with a season switch still stored (check "mode unconfigured, a season switch still stored"); the D7 refusal adds no error (rows "unconfigured, valve none", "unconfigured, wood"); the wood sites read alike with the hybrid keys stored beside a wood install (check "the hybrid source is no wood"). `enumerate.py d12-installs --markdown` at the merge base printed the block docs/setup.md held, with no hybrid row.

`GATE_SCOPE=auto ./tests/run.sh` at `6c947713e9` (`MODE: SCOPED -- 39 script(s) run, 2 scoped out`) read two reds: `tests/config_flow_steps.py` (repaired above) and `tests/golden.py`, which run.sh runs as `GOLDEN_MODE=strict` against the committed fixtures: 55 `DIFF` scenarios at the head and 55 at origin/main `cf026a6036` (`GOLDEN_MODE=strict GOLDEN_REF=origin/main python3 tests/golden.py` there, the control), so the strict red is this box's BLAS build and the comparison is drift mode (CLAUDE.md rule 3), quoted above.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 186 FEATURE CHECKS (MODEL SEAM) PASSED`
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 261 FEATURE CHECKS (PLAN SEAM) PASSED`
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 846 checks PASSED`
- `GOLDEN_MODE=drift GOLDEN_REF=9352f485a7d5c7ee8696ae7fe5b5a55fdaf3ffa1 PYTHONPATH=tests/hastub python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against 9352f485a7d5c7ee8696ae7fe5b5a55fdaf3ffa1`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`
- The scoped gate, `python3 tests/closure.py select --diff 9352f485a7 --workdir <d>`: `MODE: SCOPED -- 39 script(s) run, 2 scoped out`. Each run at the head with `PYTHONPATH=tests/hastub`: `tests/features.py` `ALL 6489 FEATURE CHECKS PASSED`; `tests/card.mjs` `ALL CARD CHECKS PASSED`; `tests/card_drift.mjs` `card_drift: identical in all 50 states`; `tests/typing_ruler.py` `ALL 12 typing-ruler source checks PASSED`; `tests/doc_claims.py` `ALL 473 checks PASSED`; every other selected script exit 0, bar `tests/entities.py`, whose 54 failing checks are the same 54 the merge base fails in this container (`diff` of the two FAIL lists' names, only the heartbeat timings differ; base run in a worktree at `9352f485a7`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` after the recorded raise (below).
- `python3 tools/audit/archscore/score.py --diff 9352f485a7d5c7ee8696ae7fe5b5a55fdaf3ffa1 HEAD`: `Architecture score: dS -0.0052 WORSENS (inadmissible: coord_footprint 2485->2494)`, its only moved metric
- `python3 -I tools/audit/enumerate.py d12-installs --markdown`: the block in docs/setup.md, byte for byte (`diff` against the file's block, rc 0); one row added, "Second heat source (boiler) planned against its fuel price": needs mixing valve, not with wood or secondary heat, needs the second heat source turned on, yes elsewhere.
- `git diff --shortstat 9352f485a7 HEAD -- custom_components docs`: `15 files changed, 493 insertions(+), 57 deletions(-)`

D12 matrix (owner order 2026-12-04/05), each row and the check that pins it:

| axis, level | behaviour | check |
|---|---|---|
| mode unconfigured | no source, no reading, no refusal, wood unchanged, goldens byte-identical | Null control above |
| layout single_tank_valve, one zone / two zones on / auto; valve manual / smart_read | accepted, priced | `tests/features_model.py` "D7 on the options flow's plumbing page"; `tests/features_plan.py` part 2 and 3b matrices |
| layout no_valve (valve none or absent), valve_upper_direct_slab, two_tank_4way, slab_shunt drawn | refused, own error key; a stored mode the change refuses passes no `second_source` (carry 9c9c21e3) | "D7 on the options flow's plumbing page"; forecast row "no valve (carry 9c9c21e3)"; replay row "no valve, available" |
| wood group (one tank; probe with wood off) | refused / accepted; detector off, no wood tank on a hybrid install | "D7…", "the hybrid source is no wood" |
| availability entity absent / on (two days unchanged) / off / unknown / missing | always / priced / none / none / none | forecast rows "season …" |
| cost number / entity fresh / stale / negative / entity only / none / zero | number / entity / number / number / entity / none / free fuel | forecast rows "cost entity …", "no cost", "free fuel" |
| switches enabled off, manual on; cooling | no source | forecast rows "disabled", "manual", "cooling" |
| capacity 0 / 0.5 / 12 kW; hold 0 / 55 °C; spread 5 / 10 K | uncapped / 0.5 / 12; curve / 55; as entered | forecast rows "priced, unmapped", "capacity 0.5 kW", "capacity, hold, spread" |
| replayed interval: tank under the return / between return and curve / above the curve / under a 60 °C hold; no interval; disabled; manual | space and store-charge rows / space row / neither / space row; fail closed; nothing; space row | "the executed interval is replayed…" |
| compressor_modulation on/off, capacity tariff, combi store, tank 10 and 35 L, valve none (carry 17e604f4) | zero capacity = no source bit for bit; free <= off (not claimed with no valve) | `tests/features_plan.py` "part 3b D12 rows (carry 17e604f4)" |
| COP map low / high (carry 2b6ab7c0) | one source price caps the low map's terminal refill, not the high map's | `tests/features_plan.py` "part 3b map-on fixture" |
| language en, sv, de, fi, nb, da | every field and error key translated | "D7…" (`_hb_untranslated`) |

A grid fee reaches the solve inside the prices, which the price rows carry; `OptimizationConfig` holds no fee field of its own.

## Raise justification

`tests/structure.py`, after payments (1) to (4) below, read `FAIL class_excess_loc 16840 > 16828 (+12)` and `FAIL module_excess_loc 21620 > 21561 (+59)`; recorded with `--allow-regression`, the reason in commit `c77cc2d9b6`'s message, with `max_class_loc` recorded down 7542 -> 7533. Two later deletions were recorded down as improvements (a redundant guard in the replay hook; a set member the config-flow census proved unneeded): the budgets at 1cb0f971 were `class_excess_loc` 16838 (+10 over its base's 16828), `module_excess_loc` 21617 (+56 over 21561), `max_class_loc` 7533 (-9). After the merge of origin/main `cf026a6036` the ledger driver summed both sides and `python3 tests/structure.py` at the head measures each row at its record: `class_excess_loc` 16835 (+10 over main's 16825), `module_excess_loc` 21589 (+56 over 21533), `max_class_loc` 7533 (main 7542); the raise is unchanged by the merge. Under mandate 6893738184 (scope all, until 2026-12-15T12:00Z).

Payments tried: (1) the source's resolution and both entity reads moved from `coordinator.py` into `hybrid_source.py`, taken (class_excess_loc +43 -> +18, module_excess_loc +102 -> +68); (2) no hybrid function handed the coordinator, taken (`coord_footprint` +16 -> +7 at that step); (3) two version-history comments in the coordinator's constructor condensed, each keeping its rationale, taken (max_class_loc +4 -> -9); (4) the `const.py` block's prose moved into `hybrid_source.py`'s docstring, taken (module +59 -> +53 at that step; the deployment-shape repair later added six); (5) the keys left in `hybrid_source.py` to spare `const.py`, not taken (two modules read them); (6) `_replay_interval` reused with a worker-function parameter, taken and then reverted (`tests/deployment_shape.py`: "every worker call site resolved to an object"); (7) condensing other modules' measurement prose (`const.py`'s cycling-cost note and its peers), not taken: it carries measurements, not history. The remaining lines are the eight option rows and their imports in `config_flow.py`, the eight keys in `const.py`, and the coordinator's two hooks.
Architecture score: dS -0.0052 WORSENS

## Architecture score

`coord_footprint` 2485 -> 2494: the statements of `_observe_hybrid_interval` (handed the coordinator: it reads the thermal model, the weather, the flags and the meter, and records the replay in the side table) and `_solve_record`'s two lines. The computation sits in `hybrid_source.py`, which no function handed the coordinator enters; the hook is glue that must read coordinator state on the loop and ship the replay to the worker. No other metric moved.

## Unpinned sites

None at the head: `python3 tests/mutation_table.py --pin-killed --base origin/main` at `0b284aa208` read `PIN KILLED -- 28 new unpinned site(s) against cf026a6036ad478fb278d07a6069dfb5e679d285 to drive` and ended `PIN KILLED: 28 pinned, 0 left unpinned`, 26 killed by `tests/features_model.py` and two (`coordinator.py:1067 BOOLOP`, `coordinator.py:1081 RETURN_DEL`) by `tests/typing_ruler.py`, its null control `config_flow.py:292 NULL_COMMENT` surviving every driver; the pins are commit `b0f762b8ad`. The two `freeze_fields` pins whose lines moved into `_reason` were deleted at `12b69a67c6`.

## Red checks

- `budget-raise-gate` (predicted by `prepr.sh`: `class_excess_loc: 16825 -> 16835 (a cap went up)`, and `module_excess_loc` 21533 -> 21589): red until an approving review at the head, the owner's or an agent's under mandate 6893738184 citing `## Raise justification` below. It is the gate working as decision 0013 designs it, not a defect; the cheaper detector is `tests/structure.py` before the push, which read the rise and led to the payments listed, so no countermeasure exists or is owed.

## Forward-carry

- A stored mode that a later change refuses is inert here (no source); D7's "reason published" is a payload and sensor surface; lands in `dev/programme/rosters/wave-r11-groups.json` (R11-OUTSIDE-HYBRID-SOURCE-P3C's brief). Carry: R11-OUTSIDE-HYBRID-SOURCE-P3C
- The what-if solve (`coordinator._whatif_solve`, `horizon.series(...)` with the wood forecast only) passes no source, so a what-if on a hybrid install is differenced against a live plan that carries one; lands in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-HYBRID-SOURCE-P3C
- The hybrid freeze rows now raise on a delivering interval; design 558aa60aa6's dr3-loop (the outlet, return and flow fits printed with and without source delivery) and n6 (away recovery hours with the source) are surface prints of P3C; lands in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-HYBRID-SOURCE-P3C

## Friction

- brief: contradiction: PROMPT.md's standing terms name git identity `tvofi`; the fire text binding every fixer seat pins `hpo-fixer`, which this seat's merge and repair commits carry, as 1cb0f971's do. Carry: dismissed: the seat-wide fire text followed, the two stated here

- brief: contradiction: the brief says `tests/golden/config_flow.json` is "claimed and never re-recorded"; `golden.py` in drift mode refuses a stale committed float-free fixture whatever the claim file says (`1 COMMITTED FIXTURE(S) ARE STALE`, "A float-free fixture (config_flow) can be recorded on any machine"), and CLAUDE.md rule 3 restricts the no-re-record rule to value-bearing fixtures. Re-recorded with `golden.py --record --only config_flow` and claimed, as #4159 did. Carry: dismissed: the gate's rule followed, the departure stated here
- brief: cost: the brief's line budget is "about 400"; `git diff --shortstat` over `custom_components` and `docs` reads `15 files changed, 493 insertions(+), 57 deletions(-)`, of which the six translation files and `strings.json` are 210 (203+/7-) lines and the card's labels 12, all per-language copies. No split separates an option from its strings (`tests/entities.py` refuses an untranslated field). Carry: dismissed: no sound split exists

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
