R11-OWNER-FLOW-METER-HEAT-P2 builds part 2 of the approved flow-meter design: item (d), the optional house-circuit meter read at the replay's emitter node; item (f), its three options-flow slots; and item (g), carry G4, sysid booking the pump's measured heat per sample. The build follows the amended architect note `design/r11-owner-flow-meter-heat-p2` fd74be7df3 (approved by design-verdict 8cfbbda947), including amendment 1 (note dr-nsub): a bounded fixed-point iteration of the emitter factor k. Ruling `design-verdict/r11-owner-flow-meter-heat-p2` 38f909719a is applied: today's `ScaleProbe.reset` rule is kept, `accuracy.py` is unchanged, and a test pins the latch reading. The build resumes the stop at `handoff-wip` 9ef39e8f35; its BLOCKED.md and probe are removed in the first commit.

### What is built

- **(d) The emitter node.** `single_valve_rates`, `_valve_two_zone_delivery` and `lift_delivery` → `two_zone_lift` each take a keyword-only `emitter_factor` (default 1.0). It multiplies each circuit's kW at the curve, before the store/source split and before `_tank_bounded_draw`. `simulate_step(house_heat_kw=...)` hands a valved step to `valve_store.metered_step`, which:
  - runs pass 0 unforced;
  - sets k = metered ÷ modelled mean;
  - corrects k by metered ÷ delivered, at most `METERED_CORRECTIONS` = 3 times, and stops within `METERED_TOLERANCE` = 1e-4.
  It publishes the last pass's state and a `MeteredStep` record (shortfall, unforced, unconverged, passes). An unvalved or direct-slab layout runs the step itself and does not read the keyword. `flow_meter.read_house_heat_kw` reads flow × c_p × (house supply − house return) through `read_flow_kg_s`. Each cycle `observe_water` stores that reading on the flow-bias holder. `coordinator._replay_interval` and `_propagated_slab` pass it to `_replay_step` and compute nothing.
- **(f) Slots.** Three `_STORED` rows on the metering page: `house_flow_meter_entity`, `house_supply_temp_entity` and `house_return_temp_entity`. The probes pre-fill per `flow_meter.house_probe_suggestions`, by the design's (f) table. `house_meter_page` drops a kept pre-fill when no house flow sensor is in force; a cleared slot still clears. `house_meter_refusal` refuses a house flow sensor without both probes (`house_flow_meter_needs_probes`) and a house flow sensor on `valve_upper_direct_slab` (`house_flow_meter_direct_slab`). A pump-loop probe placed in a house slot while a valve or a probed buffer separates the two loops is logged. Strings are added to `strings.json`, en, de and sv; the card gets input labels; `docs/configuration.md` gets three rows.
- **(g) sysid.** `SysIdSample.measured` defaults to false. `SystemIdentification.book_measured(kw)` overwrites the estimate on the last sample with the pump's measured heat of the interval closing now, and sets the flag. It runs inside `step_detached` before `step()` appends the next sample, and books only settle and step samples. The flag travels the rollout: `_slab_series` → `_path_error` → `_simulate_slab_path` → `_valve_drive`. In `_valve_drive`, a flagged sample charges a throttled tank with its metered heat (`measured_heat_kw`); an unflagged sample keeps today's COP division. The coordinator passes `_interval_measured_heat_kw` as a `step_detached` keyword.

### Departures from the note (raised, not silently made)

- **(g) pairing.** The note writes the measured kW onto "the sample whose time equals the interval's start". The coordinator's interval start and sysid's own `now` come from two separate `dt_util.now()` calls in a cycle, so they are never equal. The built rule books onto the last sample at the moment the next `step` runs. That is the sample the closing interval began at by construction, and the one the fit pairs with the rate to the sample that `step` appends (`sysid.py` `identify`'s `previous.power_kw`). The pairing is pinned by `the overwritten sample is the one the fit pairs with that interval's rate`. A restart's empty series, a relax sample and a `None` reading keep the estimate. Pending orchestrator confirmation. Carry: R11-OWNER-FLOW-METER-HEAT-P2
- **(g) heat-counter row.** The matrix row "pump counter → measured" is not met. `_interval_measured_heat_kw` returns `None` per interval on a counter install, because the counter answers per span (`read_heat_output_kw`). So sysid books the estimate there, as it does today. Booking a span over several 10-minute samples is a new rule the note does not give. Pending orchestrator ruling. Carry: R11-OWNER-FLOW-METER-HEAT-P2

### D12 combination matrix (the note's, each row's test in `tests/features_model.py`'s `R11-OWNER-FLOW-METER-HEAT-P2` sections unless named; `tests/features.py` is frozen, so they live in the model seam script its freeze names)

| install | behaviour | pinned by |
|---|---|---|
| no keys (null) | today; reader `None`; nothing stored | `the house reader is None with any of its three keys unset`; goldens byte-identical (below) |
| unvalved (direct or buffer, no valve) | keyword accepted, not read; outcome record clean | `no valve: the house meter is not read` |
| single zone behind a valve, n_sub 1 | mean == metered | `dr-nsub ... 300 L` rows, `dr-nsub null control` |
| single zone, floor / radiator emitter store | mean == metered | `single zone, floor emitter store`, `single zone, radiators emitter store` |
| two zones, radiator_power_fraction 0 / 0.4 / 1 | sum == metered | `two zones at radiator_power_fraction 0.0 / 0.4 / 1.0` |
| R3 two tanks, 4-way valve, wood tank | mean == metered, tank above its zone | `R3, two tanks behind a 4-way valve` |
| hybrid source on, one and two zones | store + source = metered mean, source booked and moved | `hybrid source on, one zone` / `two zones` |
| source off, factor k | k × factor-1 law, not k² | `the single-zone law with factor k delivers k x its factor-1 kW`, `lift_delivery's no-source branch returns the store law's (already scaled) delivery` |
| buffer small (10 / 35 L, k > 1) | tank-bound, unconverged, shortfall == metered − published mean, tank ≥ slab | `dr-nsub` 10 L and 35 L k 1.2 / 1.5 rows |
| subdivided steps (10/35/100 L, k < 1) | converged within 1e-4 (10 L k 0.8: cap at +0.0019) | `dr-nsub` rows; `without the corrections (cap 0) a 10 L step over-delivers +0.7563` |
| modelled zero with heat metered | unforced, flagged, nothing fabricated | `a step the model gives the emitters nothing ...` |
| circuit pump off | 0 kW delivered | `a house meter reading 0 kW ...`, `a circuit flow under the run floor is 0 kW` |
| external heat E > 0 into the step | k unchanged while unbound | `external heat into the step leaves the metered emitter delivery unchanged` |
| `CONF_EXTERNAL_HEAT_ENTITY`, PV | unreached: `_replay_step` takes no external heat or PV term | `the interval replay hands the house meter's kW to the step as given` (its argument list) |
| DHW wood coil | unreached by the replay | `the DHW wood coil is unreached by the replay` |
| DHW none / diverter / combi | the house meter is after the valve on the space circuit; no attribution read | by construction: `read_house_heat_kw` reads no DHW key |
| cooling circuit / cooling mode | reader `None` | `a drop of zero or less ...`, `a cooling mode is None` |
| flow units, all eight and one unlisted | same kW per kg/s; unlisted `None` | `every listed flow unit gives the same kW ...` |
| stale reading | `None` | `a stale house probe or flow is no reading` |
| house meter never the pump's heat | not in `read_heat_output_kw` or `measured_heat` | `the house meter never reaches the pump's heat` |
| valve: pre-fill outlet + floor return (one zone), outlet only (two) | rendered, unstored | `the pre-fill rows`; `tests/config_flow_steps.py` `the house probes pre-fill from the valve outlet and floor return; an untouched save stores neither` |
| probed buffer, no valve / direct | buffer probe / pump probes | `the pre-fill rows` |
| shared, partly shared, separate probes | kept with a house flow sensor | `a kept pre-fill is never stored without a house flow sensor; with one, shared, partly shared and separate probes are kept` |
| house flow without both probes; on direct slab | refused | `the save refusals`; `config_flow_steps.py` `clearing house_supply_temp_entity while the house flow sensor stays set is refused and keeps it` |
| sysid: no source / source / mixed `None` | estimate / measured / per sample | `sysid books the interval's measured heat ...`, `a relax sample keeps its estimate`, G4 harness `mixed` arm |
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

`5915273c087d3644ef88becf127fed9e3ca026b2`, written 2026-12-09T12:21Z. Merge base `d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4` (origin/main at that time). The branch merged `origin/main` d6da72aa8c at 1bb996f773. With this clone's merge drivers it merged cleanly. Without them, `tests/structure_budgets.json` and `tests/closures.json` conflict, which GitHub's driverless merge cannot resolve (`ci_predict.py`: `AGREEMENT UNMERGED`). The ledger driver resolved both files. Main's side changes `arbiter_record.py`, `optimizer.py`, `store.py` and the card (`git diff --name-only 1bb996f773^1 1bb996f773 -- custom_components`), none of which this diff's production lines touch. So the harness figures below, taken against the first base `11409a606b93b5972910688360c0a1b252dcc870`, read the same production code for every module they drive. Re-run on the merged tree:
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `tests/entities.py`: `ALL 2926 ENTITY CHECKS PASSED`.
- `tests/features_model.py`: `ALL 147 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `node tests/card.mjs`: rc 0.
- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- The proofs below.

## Mutation proof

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

Rule C (`vacuous_probe.py`'s line reverts, 25 drawn). `mutant_run.py --spec` (the probe's `--spec-out`) was run against `tests/features_model.py`, `dev/audit/harnesses/r11_sysid_measured_heat.py`, `tests/config_flow_steps.py` and `tests/guard_pins.py`. 22 were killed:
- `custom_components/heatpump_optimizer/config_flow.py:3528 LINE_REVERT`
- `coordinator.py:1094 LINE_REVERT`, `coordinator.py:1123 LINE_REVERT`, `coordinator.py:10838 LINE_REVERT`
- `custom_components/heatpump_optimizer/sysid.py:311 LINE_REVERT`, `sysid.py:795 LINE_REVERT`, `sysid.py:802 LINE_REVERT`, `sysid.py:921 LINE_REVERT`, `sysid.py:1003 LINE_REVERT`, `sysid.py:1004 LINE_REVERT`, `sysid.py:1270 LINE_REVERT`, `sysid.py:2690 LINE_REVERT`
- `custom_components/heatpump_optimizer/thermal_model.py:2312 LINE_REVERT`, `thermal_model.py:2324 LINE_REVERT`, `thermal_model.py:3724 LINE_REVERT`, `thermal_model.py:3846 LINE_REVERT`, `thermal_model.py:3847 LINE_REVERT`
- `custom_components/heatpump_optimizer/valve_store.py:105 LINE_REVERT`, `valve_store.py:129 LINE_REVERT`, `valve_store.py:135 LINE_REVERT`, `valve_store.py:439 LINE_REVERT`, `valve_store.py:440 LINE_REVERT`

Three survived:
- `custom_components/heatpump_optimizer/sysid.py:902 LINE_REVERT` and `sysid.py:1012 LINE_REVERT` restore a return or parameter annotation (the series tuple's arity). Python does not read either at run time; mypy does (`tests/typing_ruler.py`, 0 errors at the head). Equivalent at run time.
- `coordinator.py:6639 LINE_REVERT` drops the cooling argument `observe_water` passes. The reader's cooling rule is pinned at the reader (`READER_COOLING` above). The coordinator's argument is unpinned. A killing check needs a full cycle with a cooling mode entity, and none is built here. Carry: R11-OWNER-FLOW-METER-HEAT-P2

Failing first: at the merge base the new sections have no keyword to call (`simulate_step() got an unexpected keyword argument 'house_heat_kw'`).

## Null control

- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4` (and the same at the first base 11409a606b) prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked` and `NO STALE FIXTURE: 56 committed fixture(s) still match`. Only `config_flow` moves, and it is claimed in `tests/golden/claimed_drift.txt` (three fields added, float-free). Every value-bearing fixture is byte-identical: no fixture sets a house key, and an unset key runs today's code.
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
- `python3 tools/audit/archscore/score.py --diff d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4`: `Architecture score: dS +0.0000 NULL` (and the same against the first base 11409a606b).
- Scoped gate, `tests/closure.py select`: `MODE: SCOPED -- 37 script(s) run, 3 scoped out`. Every script it names was run locally except `tests/stress.py` (CI's mutation lane), and each is green at the head.

## Unpinned sites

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
- `custom_components/heatpump_optimizer/sysid.py:2174 GUARD_OFF`: killed, `PROOF ... killed by tests/features_model.py, which the diff changed` (`mutant_run.py --probe`).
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

`tests/structure.py`, recorded in commit a06b1a24cd (reason in the message):
- `class_excess_loc` +32: `ThermalModel`'s metered dispatch and ledger, `SystemIdentification.book_measured`.
- `module_excess_loc` +55: the same lines, plus `config_flow`'s slots, sysid's per-sample flag through the rollout, and the coordinator's replay wiring.
- `seam_cut_total` +1: `_run_system_identification` reads `_interval_measured_heat_kw`.

Payments taken first:
- The metered step's four outcome attributes are one `valve_store.MeteredStep` record (3 class lines).
- `valve_store.two_zone_flow_set` computes the two-zone valve's curve once per step for the store law and the source's lift, which each recomputed it. `_valve_two_zone_delivery` now reads `two_zone_uas` instead of re-deriving the conductances (−9 module lines, and 4 functions under the 10-parameter guard).
- `_simulate_slab_path` takes the slab pair its callers hold.
- The `const` tables are folded with `dict.fromkeys`.
- The booking moved from a new `step()` keyword into `step_detached`, which kept `step` at cc 15 and under the parameter guard.

Payments considered and not taken:
- Moving `book_measured` to a module function was measured worse: archscore `shared_inplace_writes` 1 → 3.
- A direct `self._sysid.book_measured(...)` call in the coordinator was measured worse: `coord_footprint` +1.

Payments tried: the metered outcome as one valve_store record; one two-zone flow set for the store law and the lift; the slab pair passed whole; const tables folded; the booking moved into step_detached; book_measured as a module function (archscore worse, not taken); a coordinator book_measured call (archscore worse, not taken).
Architecture score: dS +0.0000 NULL

## Red checks

- `budget-raise-gate / budget-raise-gate`: red because the diff raises a budget, by construction until an approving review at the head. The raise in a06b1a24cd (`class_excess_loc`, `module_excess_loc`, `seam_cut_total`; payments and archscore under `## Raise justification`) is decision 0013's: the owner's review, or an agent's under mandate 6893738184 (scope all). No cheaper detector exists: the gate is the instrument that asks for the approval.
- `tests / mutation` (`mutation` in prepr's naming): predicted red on the sites the diff adds with no pin, until mutation-autofix pins them on the pull request. Each site is measured killed or triaged under `## Unpinned sites`. No cheaper detector is owed: prepr's step 7d and `ci_predict.py` already name them before the handoff, at no added standing cost.

## Forward-carry

- Release note: P2 stores nothing by pre-fill, so it owes no re-anchor line of its own; P1's line stands. Carry: dismissed: nothing stored, no release-note line owed
- The approved note's D8 re-decision stands for the hybrid source's later parts; it lands in that group's brief in `dev/programme/rosters/wave-r11-groups.json` (the round roster, `handoff/audit-r11-roster`). Carry: R11-OUTSIDE-HYBRID-SOURCE-P2

## Friction

- `fixer.md#5`: cost: a full local `tests/entities.py` beside `tests/features.py` on one box ran its heartbeat timing checks under contention (19 min); the scoped prepr is the record. Carry: dismissed: the owner's scoped-prepr ruling already covers it

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
