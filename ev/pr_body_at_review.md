R11-OWNER-FLOW-METER-HEAT-P2 builds part 2 of the approved flow-meter design: item (d), the optional house-circuit meter read at the replay's emitter node; item (f), its three options-flow slots; and item (g), carry G4, sysid booking the pump's measured heat per sample. The build follows the amended architect note `design/r11-owner-flow-meter-heat-p2` fd74be7df3 (approved by design-verdict 8cfbbda947), including amendment 1 (note dr-nsub): a bounded fixed-point iteration of the emitter factor k. Ruling `design-verdict/r11-owner-flow-meter-heat-p2` 38f909719a is applied: today's `ScaleProbe.reset` rule is kept, `accuracy.py` is unchanged, and a test pins the latch reading. The build resumes the stop at `handoff-wip` 9ef39e8f35; its BLOCKED.md and probe are removed in the first commit.

### What is built

- **(d) The emitter node.** `single_valve_rates`, `_valve_two_zone_delivery` and `lift_delivery` → `two_zone_lift` each take a keyword-only `emitter_factor` (default 1.0). It multiplies each circuit's kW at the curve, before the store/source split and before `_tank_bounded_draw`. `simulate_step(house_heat_kw=...)` hands a valved step to `valve_store.metered_step`, which:
  - runs pass 0 unforced;
  - sets k = metered ÷ modelled mean;
  - corrects k by metered ÷ delivered, at most `METERED_CORRECTIONS` = 3 times, and stops within `METERED_TOLERANCE` = 1e-4.
  It publishes the last pass's state and a `MeteredStep` record (shortfall, unforced, unconverged, passes). An unvalved or direct-slab layout runs the step itself and does not read the keyword. `flow_meter.read_house_heat_kw` reads flow × c_p × (house supply − house return) through `read_flow_kg_s`. Each cycle `observe_water` stores that reading on the flow-bias holder. `coordinator._replay_interval` and `_propagated_slab` pass it to `_replay_step` and compute nothing.
- **(f) Slots.** Three `_STORED` rows on the metering page: `house_flow_meter_entity`, `house_supply_temp_entity` and `house_return_temp_entity`. The probes pre-fill per `flow_meter.house_probe_suggestions`, by the design's (f) table. `house_meter_page` drops a kept pre-fill when no house flow sensor is in force; a cleared slot still clears. `house_meter_refusal` refuses a house flow sensor without both probes (`house_flow_meter_needs_probes`) and a house flow sensor on `valve_upper_direct_slab` (`house_flow_meter_direct_slab`). A pump-loop probe placed in a house slot while a valve or a probed buffer separates the two loops is logged. Strings are added to `strings.json`, en, de and sv; the card gets input labels; `docs/configuration.md` gets three rows.
- **(g) sysid.** `SysIdSample.measured` defaults to false. `SystemIdentification.book_measured(kw)` overwrites the estimate on the last sample with the pump's measured heat of the interval closing now, and sets the flag. It runs inside `step_detached` before `step()` appends the next sample, and books only settle and step samples. The flag travels the rollout: `_slab_series` → `_path_error` → `_simulate_slab_path` → `_valve_drive`. In `_valve_drive`, a flagged sample charges a throttled tank with its metered heat (`measured_heat_kw`); an unflagged sample keeps today's COP division. The coordinator passes `_interval_measured_heat_kw` as a `step_detached` keyword.

### Departures from the note, as the orchestrator ruled them (mandate 6893738184, 2026-12-09 19:45Z)

- **(g) pairing: accepted, with the design's guard restored.** Ruling: "Pairing: ACCEPT the built rule (book onto the sample the fit pairs with that interval's rate). It must restore the design's guard (design.md line 88-89): the coordinator passes the interval start; book_measured (sysid.py:2167) books onto samples[-1] only when that sample's time is within half a cycle of the interval start, else writes nothing. Add a test and a killed mutant for the skipped-step case." Built:
  - `SystemIdentification.book_measured(heat_kw, start, end)` writes onto the last sample only when `abs(last.when - start) * 2 <= end - start`, half the interval in force; `step_detached` passes the step's `now` as `end`. A skipped step's sample, one past the edge, no `start`, no `end` and an `end` not past `start` keep the estimate.
  - `step_detached` pops `interval_start` beside `measured_heat_kw`. `_run_system_identification` passes `heat_energy.meter_of(self).cycle[0]`: the start of the cycle that `_interval_measured_heat_kw`'s heat is attributed over (`attribution` reads `dwell.shares(*cycle)`). That is the interval the measured kW covers, and it adds no coordinator attribute.
  - Pinned by `sysid books the measured heat only onto a last sample within half a cycle of the interval's start; ...` (same time, both edges, a skipped step, one second past the edge, no start) and the coordinator row `the interval's measured heat reaches sysid's booking`. The mutants are under `## Mutation proof`.
- **(g) heat-counter row: accepted as a narrowing.** Ruling: "Heat-counter row: ACCEPT as a narrowing. Mark the row unmet in the body. Counter span-booking is not built in this group; it goes to a design amendment." The matrix row "pump counter → measured" is **unmet**. On a counter install `_interval_measured_heat_kw` returns `None` per interval, because the counter answers per span. So sysid books the estimate there, as it does today. Carry: R11-OWNER-FLOW-METER-HEAT-AMEND

### D12 combination matrix (the note's, each row's test in `tests/features_model.py`'s `R11-OWNER-FLOW-METER-HEAT-P2` sections unless named; `tests/features.py` is frozen, so they live in the model seam script its freeze names)

| install | behaviour | pinned by |
|---|---|---|
| no keys (null) | today; reader `None`; nothing stored | `the house reader is None with any of its three keys unset`; goldens byte-identical (below) |
| unvalved (direct or buffer, no valve) | keyword accepted, not read; outcome record clean | `no valve: the house meter is not read` |
| single zone behind a valve, n_sub 1 | mean == metered | `dr-nsub ... 300 L` rows, `dr-nsub null control` |
| single zone, floor / radiator emitter store | mean == metered | `single zone, floor emitter store`, `single zone, radiators emitter store` |
| two zones, radiator_power_fraction 0 / 0.4 / 1 | sum == metered | `two zones at radiator_power_fraction 0.0 / 0.4 / 1.0` |
| R3 two tanks, 4-way valve, wood tank | mean == metered, tank above its zone | `R3, two tanks behind a 4-way valve` |
| hybrid source on, one and two zones | store + source = metered mean, source booked and moved | `hybrid source on, one zone` / `two zones`; for two zones, independently of the `_step_emitter_kwh` ledger: `hybrid source on, two zones: the forced pass's store delivery (lift_delivery) plus _step_source_kw equals house_heat_kw, read apart from the emitter ledger` |
| source off, factor k | k × factor-1 law, not k² | `the single-zone law with factor k delivers k x its factor-1 kW`, `lift_delivery's no-source branch returns the store law's (already scaled) delivery` |
| buffer small (10 / 35 L, k > 1) | tank-bound, unconverged, shortfall == metered − published mean, tank ≥ slab | `dr-nsub` 10 L and 35 L k 1.2 / 1.5 rows |
| subdivided steps (10/35/100 L, k < 1) | converged within 1e-4 (10 L k 0.8: cap at +0.0019) | `dr-nsub` rows; `without the corrections (cap 0) a 10 L step over-delivers +0.7563` |
| modelled zero with heat metered | unforced, flagged, nothing fabricated | `a step the model gives the emitters nothing ...` |
| circuit pump off | 0 kW delivered | `a house meter reading 0 kW ...`, `a circuit flow under the run floor is 0 kW` |
| external heat E > 0 into the step | k unchanged while unbound | `external heat into the step leaves the metered emitter delivery unchanged` |
| `CONF_EXTERNAL_HEAT_ENTITY`, PV | unreached: `_replay_step` takes no external heat or PV term | `the interval replay hands the house meter's kW to the step as given` (its argument list) |
| DHW wood coil | unreached by the replay | `the DHW wood coil is unreached by the replay` |
| DHW none / diverter / combi | the house meter is after the valve on the space circuit; no attribution read | by construction: `read_house_heat_kw` reads no DHW key |
| cooling circuit / cooling mode | reader `None`; the cycle passes the arbiter's cooling mode | `a drop of zero or less ...`, `a cooling mode is None`, `the cycle refuses the house meter's heat while the pump reads a cooling mode` (a real `_update_current_state`, null control at heat) |
| flow units, all eight and one unlisted | same kW per kg/s; unlisted `None` | `every listed flow unit gives the same kW ...` |
| stale reading | `None` | `a stale house probe or flow is no reading` |
| house meter never the pump's heat | not in `read_heat_output_kw` or `measured_heat` | `the house meter never reaches the pump's heat` |
| valve: pre-fill outlet + floor return (one zone), outlet only (two) | rendered, unstored | `the pre-fill rows`; `tests/config_flow_steps.py` `the house probes pre-fill from the valve outlet and floor return; an untouched save stores neither` |
| probed buffer, no valve / direct | buffer probe / pump probes | `the pre-fill rows` |
| shared, partly shared, separate probes | kept with a house flow sensor | `a kept pre-fill is never stored without a house flow sensor; with one, shared, partly shared and separate probes are kept` |
| house flow without both probes; on direct slab | refused | `the save refusals`; `config_flow_steps.py` `clearing house_supply_temp_entity while the house flow sensor stays set is refused and keeps it` |
| sysid: no source / source / mixed `None` | estimate / measured / per sample | `sysid books the interval's measured heat ...`, `a relax sample keeps its estimate`, G4 harness `mixed` arm |
| sysid: last sample off the interval's start (skipped step), at every `optimization_interval` 5 to 120 min | estimate kept; booked within half the interval in force (`end - start`) | `sysid's pairing window is half the cycle in force: ...` (48 rows) and `sysid books the measured heat only onto a last sample within half a cycle ...` |
| sysid: pump heat counter (span reads) | **unmet, a narrowing by ruling**: estimate per interval | carried to R11-OWNER-FLOW-METER-HEAT-AMEND (above) |
| sysid: throttled rollout | flagged sample charges metered heat | `a flagged sample charges the throttled tank ...`, `the fit's throttled rollout charges a flagged sample's metered heat` |
| control surface (on/off, curve, frequency, power) | unreached: the factor acts after the plant's delivery; power and frequency move only the estimate's input | by construction |
| zones: one, two | as rows above | as rows above |

Perturbation: dropping a house key moves the reader to `None` and the step to today's. Dropping the valve moves the step to unforced. Moving `radiator_power_fraction` moves the split, not the sum. A unit switch without rescaling moves the kW by the unit's factor. All are pinned by the rows above.

### The brief's carries

Carry 0 (items 1cd00b95) is built as items (d) and (f). Carry 1 (G4) is built as item (g); it was measured first and reproduces (see Figures). Carry 2 is that same part, built. Carry 3 is built, with its controls below.

### Carry 3 (sibling sites of `measured_heat`)

`git grep -n "measured_heat\b" -- custom_components` at the head lists the readers in `accuracy.py`, `coordinator.py`, `flow_meter.py`, `heat_energy.py` and `thermal_model.py`. Each is unchanged, because P2 does not widen `measured_heat` (`the house meter never reaches the pump's heat`). Controls measured at both ends:
- `MeasuredCop._admits` over `{house flow, both house probes, power}`, `{flow, both pump probes, power}` and the one-probe twin reads `[True, False, True]` at the base 11409a606b and at the head.
- The stored `does_not_follow` latch on a `{flow, both probes, power}` config owes `None` after `reset(True)` at both ends; the one-probe twin restores 1.0 at both ends.

## Head

`4c14696d9de6cc95c48ad99faabc8708f60c1a51` merges the authored code head `fb2f0939c13b8749d3ff3855eb1a220e08dc2894` and then merges origin/main `025e1231ea` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`fb2f0939c13b8749d3ff3855eb1a220e08dc2894`, written 2026-12-10T03:05Z, merges origin/main `8203feae057b` into 8dee5f59b9, which merges the bot's `ci: merge main` head `dac49f3c3a` (b046055a + main a08cade309) into the authored code head `6c6bd333a437a6e3de36f9ab3d19f1f2f8edb452`. GitHub read the PR `DIRTY` at dac49f3c3a and `ci_predict.py` predicted `governance / wave-script AGREEMENT UNMERGED` (driverless conflict in `tests/golden/claimed_drift.txt`); this clone's drivers merged both without a hand resolution (claimnotes kept the PR's own `config_flow` claim; LEDGER-MERGE summed `tests/structure_budgets.json` to `class_excess_loc` 16957, `module_excess_loc` 21530). No rebase. At the merged head: `tests/structure.py` `STRUCTURE RATCHET PASSED`; `tests/features_model.py` `ALL 157 FEATURE CHECKS (MODEL SEAM) PASSED`; `tests/features.py` 106382 lines against the freeze's 106383; `case_select.py run tests/entities.py --sample` `ALL 2933 ENTITY CHECKS PASSED`; scoped `prepr.sh` (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) `rc=0`; `ci_predict.py`: `no closures, fast, governance or instrument red predicted against 8203feae057b`.

`6c6bd333a437a6e3de36f9ab3d19f1f2f8edb452`, written 2026-12-10T02:30Z. Merge base `84b68dc994c068ca1a6516f5b3c12b2bb4f152ab`. This pass repairs verdict/4200 1b5d9b29df (`blocked b046055a class-open: sysid.book_measured's half-cycle window is CYCLE_HOURS, not the configured cycle`) from head b046055a58:
- 99cc36f165, 0c33a873ab, 3d9fb85ea9, 6c6bd333a4 (the ledger's pin on the replaced line dropped): `SystemIdentification.book_measured(heat_kw, start, end)` (`sysid.py:2167`, predicate `sysid.py:2173-2174`) books the last sample only within half of `end - start`, the interval in force, of `start`; `step_detached` (`sysid.py:1748`) passes the step's own `now` as `end`. The coordinator already passes the meter's `cycle[0]` as `interval_start` and the step's `now`, so no coordinator line moves. A missing `end` or one not past `start` keeps the estimate.
- b879093779: `tests/features.py` back under its freeze (`tests / fast (3.14, 2/4)`, under `## Red checks`).

Alternatives priced: passing `heat_energy.meter_of(self).cycle[1]` or the configured `optimization_interval` from the coordinator adds a kwarg at the coordinator's call (a `coordinator.py` line) for the same window; the step's `now` is the read instant of the cycle closing (`cycle[1]` up to the step's own latency) and is already in `step_detached`'s kwargs. The configured interval would also mis-window a cycle HA ran late or a manual refresh ran early; `end - start` is the interval the measured heat was attributed over.

Re-run on this head, scoped (`tests/closure.py select --diff 84b68dc994`: `MODE: SCOPED -- 37 script(s) run, 3 scoped out`); scripts this delta reaches (`sysid.py`, `tests/features_model.py`, `tests/features.py`, the sysid harness):
- `tests/features_model.py`: `ALL 157 FEATURE CHECKS (MODEL SEAM) PASSED`; at b046055a with this head's test file: `1 of 157 FEATURE CHECKS (MODEL SEAM) FAILED`, the one red being `sysid's pairing window is half the cycle in force ...  [{(5, True): (4.0, True), (10, True): (4.0, True), (15, True): (4.0, True)}]`.
- `tests/entities.py` (`case_select.py run tests/entities.py --sample`): `ALL 2926 ENTITY CHECKS PASSED`.
- `GOLDEN_MODE=drift tests/golden.py`, `tests/doc_claims.py` (the 40-word sentence check), `tests/features_actuation.py`: exit 0.
- `tests/guard_pins.py`: `KeyError: 'Buffer tank: 35 L'`, the same at origin/main 8203feae05 (main's, hotfix #4210).
- `dev/audit/harnesses/r11_sysid_measured_heat.py` (now passing each sample's interval end): output identical to b046055a's, `diff` empty.
- The reviewer's `ev/short_interval.py` with the end passed (`T + 2I`): `booked=False` at 10, 15, 20, 30 and 60 min (b046055a: True at 10 and 15).
- `tests/mutation_table.py --pin-killed --base origin/main`: `MUTATION TABLE INCONCLUSIVE`, baseline red in `tests/guard_pins.py` (main's KeyError above); before 6c6bd333a4 it refused the stale `book_measured CMP_BOUND 9bdb2399` pin.
- `tests/typing_ruler.py`, `tests/harness_headers.py`: exit 0.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (the first fix read `class_excess_loc 16960 > 16958` and `module_excess_loc 21534 > 21531`; 0c33a873ab rewrote the predicate and docstrings to their old line counts).
- `python3 tools/audit/archscore/score.py --diff b046055a5895eedfc11354a81ddc49a66aa24ecf`: `Architecture score: dS +0.0000 NULL`.
- `vacuous_probe.py --head HEAD --base 84b68dc994`: `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (25 line revert(s), 0 hand-owed)`.

`b046055a5895eedfc11354a81ddc49a66aa24ecf` merges origin/main `84b68dc994` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`46d80191cc10fdc9122d24f76908d520f7c3c728` merges origin/main `1d75d73a31` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`226311d74698c5b0f2f73feb0a751443ec810066` merges the authored code head `5c1019af04bff66dc87c689627d854255b8c6200`.

`5c1019af04bff66dc87c689627d854255b8c6200`, written 2026-12-09T20:23Z. Merge base `53a7d0b2c4377239a35341e4a17fb4f36a944d29` (origin/main at that time). This pass repairs verdict/4200 da9c2cc1 (`blocked 7563aa46 mutation-vacuous`) from head d65b47b4be:
- e44b0aab80: the two-zone hybrid ledger's killing check, independent of `_step_emitter_kwh`.
- bea85b0de1: the cycle's cooling argument to `observe_water`, killed through a real `_update_current_state`. It is built here rather than carried: own seam, no self-carry.
- e0c10dd16e merges `origin/main` 53a7d0b2c4. GitHub read the PR `DIRTY` on `tests/structure_budgets.json`. This clone's drivers merged cleanly (claimnotes resolved `tests/golden/claimed_drift.txt`). No rebase and no force-push.
- 3730b118f8 (`_replay_interval` reads the house meter) and d26221bfab (its test follow-up): a budget payment. Re-recorded lower.
- 5c1019af04: the (g) pairing guard the orchestrator's ruling restores.

Re-run on this head, scoped (`tests/closure.py select --diff 53a7d0b2c4`: `MODE: SCOPED -- 37 script(s) run, 3 scoped out`). All 36 scripts it names other than `tests/stress.py` (CI's mutation lane) exit 0, among them:
- `tests/features_model.py`: `ALL 156 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `tests/features.py`: `ALL 6462 FEATURE CHECKS PASSED`.
- `tests/entities.py`: `ALL 2926 ENTITY CHECKS PASSED`.
- `tests/config_flow_steps.py`: `ALL 779 checks PASSED`.
- `tests/guard_pins.py`: `ALL 568 GUARD PIN CHECKS PASSED`.
- `tests/doc_claims.py`: `ALL 461 checks PASSED`. The first run refused a 41-word test comment; it is split.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `node tests/card.mjs`: `ALL CARD CHECKS PASSED`.
- `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.

## Mutation proof

This pass (verdict/4200 1b5d9b29df), killing check `env PYTHONPATH=tests/hastub python3 tests/features_model.py`:
- `python3 tools/audit/seat/mutant_run.py --probe --diff b046055a5895eedfc11354a81ddc49a66aa24ecf...HEAD --mutant '<m>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, each `--list` draw on the delta's production lines, every one `PROOF ...: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`: `sysid.py:1748 LINE_REVERT` (step_detached passes no end), `sysid.py:2174 LINE_REVERT`, `sysid.py:2173 CMP_BOUND` (`end > start` to `>=`), `sysid.py:2174 CMP_BOUND` (`<=` to `<`), `sysid.py:2174 CONST_SWAP` (`samples[-1]` to `[-2]`), `sysid.py:1748 CALL_DEL`.
- The reviewer's `ev/mut.py` re-anchored to this head's text (15 mutants, one at a time on a worktree at 0c33a873ab; the three non-guard rows unchanged from the reviewer's): all 15 `KILLED`. `CYCLE_FIXED` (the predicate restored to `abs((last.when - start).total_seconds()) <= CYCLE_HOURS * 1800.0`) fails `sysid's pairing window is half the cycle in force` on `(5, True)`, `(10, True)`, `(15, True)`, the reason the block states. `GUARD_NO_START_CHECK`, `GUARD_NO_ORDER` and `GUARD_LT` fail the guard rows (`end at start` booked, or both edges kept); `GUARD_NO_ABS`, `GUARD_WIDE`, `GUARD_OFF` fail the skipped row; `END_NONE` and `STEP_DETACHED_NOSTART` fail `sysid books the interval's measured heat on the sample it began at`; `START_CYCLE1`, `START_NONE`, `REPLAY_HOUSE_NONE`, `COOLING_ARG`, `TWOZONE_SRC_LEDGER` as the reviewer measured. `GUARD_NO_END_CHECK` (`end is not None and end > start` dropped) is killed by a `TypeError` on `None - datetime`; dropping `start is not None` alone is killed by the `no start, an end` row (`TypeError: '>' not supported between ... 'datetime.datetime' and 'NoneType'`), the meter's first cycle, whose `cycle[0]` is unread.

Killing check: `env PYTHONPATH=tests/hastub python3 tests/features_model.py`. Command: `python3 tools/audit/seat/mutant_run.py --probe --diff d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4...HEAD --spec <spec> --cmd '<that check>'`. Every mutant below printed `PROOF <name>: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`:
- `CAP_ZERO` (`METERED_CORRECTIONS = 0`): the dr-nsub rows at 10/35 L go red.
- `NO_CORRECTION_PRODUCT` (`factor *=` → `factor =`)
- `TOLERANCE_NEVER` (the tolerance stop removed)
- `UNCONVERGED_FLAG_OFF`
- `MODELLED_ZERO_FORCED`
- `UNVALVED_READ` (the unvalved early return removed)
- `SINGLE_FACTOR_OFF` (the single-zone factor dropped)
- `READER_RUN_FLOOR`
- `READER_COOLING`
- `PAGE_KEEPS_PREFILL`
- `REFUSAL_DIRECT_SLAB`
- `BOOK_RELAX` (a relax sample booked)

This pass (verdict/4200 da9c2cc1 and the (g) pairing ruling). Command: `python3 tools/audit/seat/mutant_run.py --probe --diff 53a7d0b2c4377239a35341e4a17fb4f36a944d29...HEAD --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`. Each of the nine printed `PROOF <name>: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (rc 0). Hand-drawn edits, because each is a partial edit of a line, which a `LINE_REVERT` cannot draw:
- `TWOZONE_SRC_LEDGER`: in `_simulate_step_two_zone`, `(q_rad_from_buf + q_floor_from_buf + src_rad + src_floor) * dt_hours` becomes `(q_rad_from_buf + q_floor_from_buf) * dt_hours` (the block). Killed by the new check `hybrid source on, two zones: the forced pass's store delivery (lift_delivery) plus _step_source_kw equals house_heat_kw, read apart from the emitter ledger`. It records the store's share per sub-step where `lift_delivery` returns it, not from `_step_emitter_kwh`. Under the mutant it reads `store1=1.4631 src1=1.5854 house=1.4631`: the store alone converges onto the metered kW, and the source over-delivers.
- `COOLING_ARG`: the coordinator's `observe_water(...)` call drops its last argument (the arbiter's cooling mode). Killed by `the cycle refuses the house meter's heat while the pump reads a cooling mode`, which runs a real `_update_current_state` with the mode select at `cool`. Under the mutant it reads `{'heat': 5.22, 'cool': 5.22}`; at the head `cool` is `None`, and `heat` is 5.22 kW (15 L/min over 5 K) as the null control.
- `REPLAY_HOUSE_DROP`: `_replay_interval` passes `None` for the house meter (this pass's refactor, below).
- `PAIR_GUARD_OFF` (the half-cycle test replaced by `True`), `PAIR_EDGE` (`<=` to `<`), `PAIR_WIDE` (half a cycle to a whole one) and `DETACHED_START_NONE` (`step_detached` passes no start) are in `sysid.py`.
- `COORD_START_END` (`cycle[0]` to `cycle[1]`) and `COORD_START_NONE` are in the coordinator.

Rule C (`vacuous_probe.py`'s line reverts, 25 drawn at this head; line numbers are this head's). `python3 tools/audit/seat/mutant_run.py --probe --diff 53a7d0b2c4377239a35341e4a17fb4f36a944d29...HEAD --mutant '<file:line> LINE_REVERT' ... --cmd 'env PYTHONPATH=tests/hastub python3 <script>'`. 23 printed `PROOF ... green on the head and on an inert edit`:
- killed by `tests/features_model.py`: `custom_components/heatpump_optimizer/coordinator.py:1093 LINE_REVERT`, `custom_components/heatpump_optimizer/coordinator.py:6637 LINE_REVERT`, `custom_components/heatpump_optimizer/coordinator.py:10833 LINE_REVERT`, `custom_components/heatpump_optimizer/coordinator.py:10835 LINE_REVERT`, `custom_components/heatpump_optimizer/sysid.py:311 LINE_REVERT`, `custom_components/heatpump_optimizer/sysid.py:795 LINE_REVERT`, `custom_components/heatpump_optimizer/sysid.py:802 LINE_REVERT`, `custom_components/heatpump_optimizer/sysid.py:921 LINE_REVERT`, `custom_components/heatpump_optimizer/sysid.py:1003 LINE_REVERT`, `custom_components/heatpump_optimizer/sysid.py:1004 LINE_REVERT`, `custom_components/heatpump_optimizer/thermal_model.py:2310 LINE_REVERT`, `custom_components/heatpump_optimizer/thermal_model.py:2322 LINE_REVERT`, `custom_components/heatpump_optimizer/thermal_model.py:3722 LINE_REVERT`, `custom_components/heatpump_optimizer/thermal_model.py:3844 LINE_REVERT`, `custom_components/heatpump_optimizer/thermal_model.py:3845 LINE_REVERT`, `custom_components/heatpump_optimizer/valve_store.py:105 LINE_REVERT`, `custom_components/heatpump_optimizer/valve_store.py:129 LINE_REVERT`, `custom_components/heatpump_optimizer/valve_store.py:135 LINE_REVERT`, `custom_components/heatpump_optimizer/valve_store.py:439 LINE_REVERT`, `custom_components/heatpump_optimizer/valve_store.py:440 LINE_REVERT`. (`coordinator.py:6637` is the cooling argument.)
- killed by `tests/config_flow_steps.py`: `custom_components/heatpump_optimizer/config_flow.py:3528 LINE_REVERT`.
- killed by `tests/guard_pins.py`: `custom_components/heatpump_optimizer/sysid.py:1270 LINE_REVERT`, `custom_components/heatpump_optimizer/sysid.py:2690 LINE_REVERT`.

Two survived every script: `custom_components/heatpump_optimizer/sysid.py:902 LINE_REVERT` and `custom_components/heatpump_optimizer/sysid.py:1012 LINE_REVERT`. Each restores a return or parameter annotation (the series tuple's arity). Python does not read either at run time; mypy does (`tests/typing_ruler.py` green at the head). Equivalent at run time.

Failing first: at the merge base the new sections have no keyword to call (`simulate_step() got an unexpected keyword argument 'house_heat_kw'`).

## Null control

- Interval axis null control: at 30 min (the default) the skipped row keeps and the taken row books at both b046055a and this head; the base's only reds are the skipped rows at 5, 10 and 15 min. The taken rows book at every interval at both ends.
- `PYTHONPATH=tests/hastub GOLDEN_MODE=drift python3 tests/env_drift.py --all 53a7d0b2c4377239a35341e4a17fb4f36a944d29` at this head (earlier rounds: d6da72aa8c and the first base 11409a606b) prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked` and `NO STALE FIXTURE: 56 committed fixture(s) still match`. Only `config_flow` moves, and it is claimed in `tests/golden/claimed_drift.txt` (three fields added, float-free). Every value-bearing fixture is byte-identical: no fixture sets a house key, and an unset key runs today's code.
- `dev/audit/harnesses/r11_owner_flow_meter_house.py`'s `hp` arm (no house meter) reads identically at the base and at the head in every row.
- The 300 L dr-nsub row (n_sub 1): two passes, mean == metered exactly.
- `r11_sysid_measured_heat.py` at r = 1.00 reads 0.00 on every arm at both ends.

## Figures

All at the head unless "base" (the merge-base worktree, the harness copied in):
- `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r11_flow_meter_house_nsub.py` (base: `NO-KEYWORD`). Head columns are vol, n_sub, f, single-pass error, iterated error, passes, unconverged, shortfall kW:
  - 10 L: k 0.5 `+0.7563 +0.0000 4 0`; k 0.8 `+0.2403 +0.0019 5 1`; k 1.2 `-0.1624 -0.1581 5 1 +0.7104`; k 1.5 `-0.3264 -0.3325 5 1 +1.8671`.
  - 35 L: `+0.1215 +0.0000 4 0`; `+0.1130 +0.0000 4 0`; `-0.1567 -0.1455 5 1 +1.0238`; `-0.3173 -0.3279 5 1 +2.8837`.
  - 100 L: `+0.0097 +0.0001 3 0`; `+0.0039 +0.0001 3 0`; `-0.0039 -0.0001 3 0`; `-0.0096 -0.0000 4 0`.
  - 300 L: all `+0.0000 +0.0000 2 0`.
  - This equals the amended note's table to the printed digit.
- Cost, `PASS_US` from the same harness (median of 2000 unforced 10 L steps; base timed with the same loop inline): base 321 µs, head 315 µs (the least of 7 medians; the unforced step is unchanged). A metered step costs at most 5 passes, and only in the two interval replays.
- `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_flow_meter_house.py` (10 passes; base prints the `hp` arm only), bias % hp → house:
  - R2: U02 -0.65 → -0.00; U10 -1.34 → -0.00; SLAB -6.17 → -2.69; EDT +12.03 → +0.08.
  - R3: U02 -1.76 → +0.28; U10 -9.08 → +0.28; SLAB +0.71 → +3.12; EDT +20.00 → +0.27; house_only P0 +0.27.
  - P0 and PC on the house arm: exact.
  - Re-stated against the design's snapshot: production keeps the tank bound and the model's sub-step shape where the prototype replaced q. So R2 SLAB reads -2.69 (snapshot 0.00) and R2 EDT +0.08 (snapshot 0.00). R3 U10 reads +0.28 (snapshot +0.57).
- `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_sysid_measured_heat.py`, UA bias % lo/hi over the grid:
  - booked, base = head: r 0.85 `+16.32/+17.17`, r 1.15 `-12.70/-12.09`.
  - measured, head: `0.00` at every r.
  - mixed (every third sample `None`), head: r 0.85 `+5.34/+5.78`, r 1.15 `-4.34/-4.05`.
  - The base prints `NO-METHOD` for measured and mixed. The run exits 0.
- `python3 tools/audit/archscore/score.py --diff 53a7d0b2c4377239a35341e4a17fb4f36a944d29` at this head: `Architecture score: dS +0.0000 NULL`. The rejected interval-start attribute read `coordinator_multiassigned_attrs -0.0142` before it was replaced.
- Scoped gate, `tests/closure.py select --diff 53a7d0b2c4`: `MODE: SCOPED -- 37 script(s) run, 3 scoped out`. Every script it names was run locally except `tests/stress.py` (CI's mutation lane), and each exits 0 at the head (see `## Head`).
- `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_sysid_measured_heat.py` at this head (booking each sample against its own start): unchanged from the figures above, to the printed digit (booked `+16.32/+17.17`, `-12.70/-12.09`; measured `0.00`; mixed `+5.34/+5.78`, `-4.34/-4.05`).

## Unpinned sites

- `custom_components/heatpump_optimizer/sysid.py:2173 CMP_BOUND` and `:2174 CMP_BOUND` (the new predicate): killed by `tests/features_model.py` (PROOF lines under `## Mutation proof`); pinned by mutation-autofix, since `--pin-killed` reads INCONCLUSIVE on main's guard_pins red. The old line's pin `9bdb2399` is dropped as no longer a site.
The 37 sites `tools/pr/ci_predict.py --base origin/main` lists as added and unpinned at this head, each measured here. Kill command: `env PYTHONPATH=tests/hastub python3 tests/features_model.py` (the model seam script holding this PR's checks), unless named. BOOLOP, CLAMP_DROP and CONST are written as `--spec` edits of `mutation_table`'s form, because `mutant_run.py` does not draw them. Every killed site is pinned by mutation-autofix on landing. The tolerance stop's `CMP_BOUND` is triaged equivalent in `tests/mutation_ledger/survivor_triage/valve_store.py/metered_step.CMP_BOUND.67af1ccd.json`, so the list no longer names it.

- `custom_components/heatpump_optimizer/config_flow.py:2002 GUARD_OFF`: killed, `PROOF ... killed by tests/config_flow_steps.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:163 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:168 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:170 CMP_BOUND`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:170 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:172 RETURN_DEL`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:191 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:194 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:196 RETURN_DEL`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:207 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:209 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:212 RETURN_DEL`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:223 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:226 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:229 RETURN_DEL`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/sysid.py:2174 CMP_BOUND`: killed, `PROOF custom_components/heatpump_optimizer/sysid.py:2174 CMP_BOUND: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (`mutant_run.py --probe`). This is the pairing guard's half-cycle bound (`PAIR_EDGE` above). The line's earlier `GUARD_OFF` site was the guard this pass replaced; the diff no longer draws it, and its stale ledger pin is dropped.
- `custom_components/heatpump_optimizer/sysid.py:921 RETURN_DEL`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/thermal_model.py:3991 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/valve_store.py:129 CLAMP_DROP`: killed by `tests/features_model.py` (`mutant_run.py --spec`, `np.maximum(0.0, ...)` to `(0.0)`: `KILLED`). That script pinned the same clamp at the base; this diff appended `* emitter_factor` to the line, and its pin was dropped as stale.
- `custom_components/heatpump_optimizer/valve_store.py:135 CLAMP_DROP*2`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/valve_store.py:439 CLAMP_DROP`: killed by `tests/features_model.py` (`mutant_run.py --spec`, `np.maximum(0.0, ...)` to `(0.0)`: `KILLED`). That script pinned the same clamp at the base; this diff appended `* emitter_factor` to the line, and its pin was dropped as stale.
- `custom_components/heatpump_optimizer/valve_store.py:440 CLAMP_DROP`: killed by `tests/features_model.py` (`mutant_run.py --spec`, `np.maximum(0.0, ...)` to `(0.0)`: `KILLED`). That script pinned the same clamp at the base; this diff appended `* emitter_factor` to the line, and its pin was dropped as stale.
- `custom_components/heatpump_optimizer/valve_store.py:466 RETURN_DEL`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/valve_store.py:495 CONST`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/valve_store.py:496 CONST`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/valve_store.py:529 BOOLOP`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/valve_store.py:529 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/valve_store.py:533 CMP_BOUND`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/valve_store.py:533 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/valve_store.py:534 CMP_BOUND`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/valve_store.py:535 RETURN_DEL`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/valve_store.py:543 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/valve_store.py:548 CMP_BOUND`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/valve_store.py:549 RETURN_DEL`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
- `custom_components/heatpump_optimizer/flow_meter.py:207 BOOLOP`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`--spec` edit `or not saved.get(flow)` to `and not saved.get(flow)`, named `flow_meter.py:206 BOOLOP` in the run, the line's number before the reader's keys were spelled out).
- `custom_components/heatpump_optimizer/flow_meter.py:212 BOOLOP`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`--spec` edit `two_zone_enabled and slab_fed_direct` to `... or ...`, named `flow_meter.py:211 BOOLOP` in the run, the line's number before the reader's keys were spelled out).
- `custom_components/heatpump_optimizer/flow_meter.py:226 BOOLOP`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`--spec` edit `_separated(saved) and pump & ...` to `... or ...`, named `flow_meter.py:225 BOOLOP` in the run, the line's number before the reader's keys were spelled out).

## Raise justification

Against main's `tests/structure_budgets.json` at 53a7d0b2c4 (`python3 tests/structure.py` on the merged head, compared key by key):
- `class_excess_loc` 16929 → 16958 (+29): `ThermalModel`'s metered dispatch and ledger, and `SystemIdentification.book_measured`.
- `module_excess_loc` 21479 → 21531 (+52): the same lines, plus `config_flow`'s slots, sysid's per-sample flag through the rollout, and the coordinator's replay wiring.
- `seam_cut_total` 414 → 415 (+1): `_run_system_identification` reads `_interval_measured_heat_kw`.

The raise was recorded in a06b1a24cd (its reason is in that commit's message). This pass re-recorded it lower, at 53a7d0b2c4, in the `_replay_interval` commit. Route, by the orchestrator's note under mandate 6893738184: "the raise stays in #4200 ... First try to pay the raise down".

Payments taken first (earlier rounds):
- The metered step's four outcome attributes are one `valve_store.MeteredStep` record (3 class lines).
- `valve_store.two_zone_flow_set` computes the two-zone curve once per step for the store law and the source's lift. `_valve_two_zone_delivery` reads `two_zone_uas` (−9 module lines; 4 functions under the parameter guard).
- `_simulate_slab_path` takes the slab pair its callers hold.
- The `const` tables are folded with `dict.fromkeys`.
- The booking moved into `step_detached`, which kept `step` at cc 15.

Payments taken in this pass:
- `_replay_interval` reads `coord._flow_bias.house_heat_kw` itself, on the loop beside its other inputs, so its two callers no longer pass it. The `house_kw` parameter goes: `class_excess_loc` 16961 → 16958 and `module_excess_loc` 21534 → 21531, with archscore unchanged.
- The pairing guard the ruling restores needs the interval's start at sysid's step. A new coordinator attribute holding `_close_fabric_interval`'s start was measured at `coordinator_attrs` +1, `coordinator_multiassigned_attrs` +1, `max_class_loc` +3 and archscore `coordinator_multiassigned_attrs` −0.0142. Not taken. The heat-energy meter's `cycle[0]` is the start of the interval the measured heat is attributed over, and it is already held, so the guard adds no attribute. With `book_measured`'s condition folded into one walrus test, the guard lands at 0 net budget lines; its window from `end - start` (verdict/4200 1b5d9b29df) was first +2/+3 and is rewritten to the same line counts (0c33a873ab).

Payments considered and not taken:
- Moving `book_measured` to a module function was measured worse: archscore `shared_inplace_writes` 1 → 3.
- A direct `self._sysid.book_measured(...)` call in the coordinator was measured worse: `coord_footprint` +1.

Payments tried: the metered outcome as one valve_store record; one two-zone flow set; the slab pair passed whole; const tables folded; the booking moved into step_detached; _replay_interval reading the house meter itself (taken, -3); a coordinator attribute for the interval start (measured worse, replaced by the meter's cycle); book_measured as a module function (archscore worse, not taken); a coordinator book_measured call (archscore worse, not taken).
Architecture score: dS +0.0000 NULL

## Red checks

- `tests / fast (3.14, 2/4)` (job 148724293341, at b046055a): `tests/entities.py` refused `tests/features.py has 106384 lines, above the 106383 tests/features_frozen_budgets.json records`. This PR's own `_SysIdHost._flow_bias` line (8d9b2a611d) was the +1 once main's freeze landed at 106383. Repaired in b879093779 (106382 lines); `case_select.py run tests/entities.py --sample` at this head: `ALL 2926 ENTITY CHECKS PASSED`. Cheaper detector: the same check runs locally in the scoped gate and `prepr.sh`; it was green at the earlier head and turned red only when main's freeze merged in, so the gate that caught it is the cheapest one that could. No countermeasure built.
- `tests / fast (3.14, 4/4)` (job 148724293321): `tests/guard_pins.py` ends `KeyError: 'Buffer tank: 35 L'`, identically at origin/main 8203feae05 run locally. Main's red, repaired by hotfix #4210; not repaired here.
- `governance / instrument-self-tests`: the two steps verdict/4200 lists fail identically at the merge base 84b68dc994 (`check_scopes.py --self-test`, `owner_only_channel.py`). Main's D5 scope cap, cured by hotfix #4209; not repaired here.
- `gate`: aggregates the reds above; no red of its own.
- `budget-raise-gate / budget-raise-gate`: red because the diff raises a budget, by construction until an approving review at the head. The raise in a06b1a24cd (`class_excess_loc`, `module_excess_loc`, `seam_cut_total`; payments and archscore under `## Raise justification`) is decision 0013's: the owner's review, or an agent's under mandate 6893738184 (scope all). No cheaper detector exists: the gate is the instrument that asks for the approval.
- `tests / mutation` (`mutation` in prepr's naming): predicted red on the sites the diff adds with no pin, until mutation-autofix pins them on the pull request. Each site is measured killed or triaged under `## Unpinned sites`. No cheaper detector is owed: prepr's step 7d and `ci_predict.py` already name them before the handoff, at no added standing cost.
- `tests / replay` (job 148378120833; again job 148724293247 at b046055a, not owed by this diff): two offenders, both main-side. `owner-2026-10-30-away.json: cycle_cost` reads `cpu_ratio 612 over its budget 589.7`: main's scheduled Nightly `slow` lane red on the same check (runs 47725304194 at 605.5 and 47590023953 at 612.3), caused by #3736 (D0-s3-02) and repaired by #4183, whose body carries the measurement. `synthetic-dhw-only.json: cycle_cost` reads `cpu_ratio 2.203 over its budget 2.084`: the runner-class overrun #4183's `## Red checks` measures on main `d6da72aa8c` as well (2.4516 and 2.6169 against that box's class budget), with no solver change of this diff in its path. Cheaper detector: none for this diff; the slow-lane red is #4183's, and the class-budget overrun is runner noise CI reads on main too.
- `tests / nightly-status`: grades main's Nightly, not this diff; main's slow-lane red owned by #4183. It is outside the owed set `merge_train.py owed-reds` prints. Cheaper detector: none, it reads main's scheduled run.

## Forward-carry

- Release note: P2 stores nothing by pre-fill, so it owes no re-anchor line of its own; P1's line stands. Carry: dismissed: nothing stored, no release-note line owed
- The approved note's D8 re-decision stands for the hybrid source's later parts; it lands in that group's brief in `dev/programme/rosters/wave-r11-groups.json` (the round roster, `handoff/audit-r11-roster`). Carry: R11-OUTSIDE-HYBRID-SOURCE-P2

## Friction

- `fixer.md#2`: cost: `mutation_table.py --pin-killed --base origin/main` reads INCONCLUSIVE while main's `tests/guard_pins.py` is red, so this pass's new sites wait on mutation-autofix. Carry: dismissed: main's red, hotfix #4210 owns it
- `fixer.md#5`: cost: a full local `tests/entities.py` beside `tests/features.py` on one box ran its heartbeat timing checks under contention (19 min); the scoped prepr is the record. Carry: dismissed: the owner's scoped-prepr ruling already covers it

- `fixer.md#5`: cost: the seat's stored setup pins `user.name hpo-fixer`, while its PROMPT.md's standing terms say `tvofi`; both carry the same e-mail. This pass's commits use the setup's `hpo-fixer`. Carry: dismissed: setup text governs the seat identity; the e-mail is identical
- `fixer.md#2`: cost: the inline-read guard refused routine reads of the gate's own logs mid-run, so log summaries went through extractor subagents. Carry: dismissed: the routing guard is working as configured

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none




