# design/r13-emitter-known: what counts as known

Base `d162a52a6ae45f8774d5795d4018bd75d8fc53a0` (hotfix-joined); plan `e4dd4e526652eb91e5290cbb87befd3b7184daf6`, ADR-R13-008. Group R13-EMITTER-KNOWN, L. Owning seam: physics, `custom_components/heatpump_optimizer/emitters.py`. Paths below are in that package unless they start with `tests/`. Measured with `spike/` (`prototype.patch` applies to the base; it never merges). Second round: answers the review of `7b3d3124`; `origin/main` at `4989674191` holds the same production code as the base.

## What is wrong, measured

Behind a mixing valve the plan runs on the nameplate conductance until the house has evidence. For radiators that is 2.8 to 12 times what the configured loss needs on the design day, over pumps of 3, 5 and 8 kW and losses of 0.15 to 0.30 kW/K. For a floor it is 0.3 to 2.5 times: **above 1 where the pump is large for the house, below 1 as soon as it fits** (`spike/first_figures.py`, `spike/sizes.py`). The learner also starts there, so a house with no valve-outlet or supply sensor stays there for good.

| at -15 C, curve = coolest useful tank; 5 kW pump, loss 0.15 | nameplate | first figure |
|---|---|---|
| radiators, one zone | 25.4 C | 53.5 C |
| fan convectors, one zone | 25.4 C | 43.7 C |
| floor, one zone | 31.7 C | 34.2 C |
| radiators over floor (curve) | 27.1 C | 39.7 C |

## Owner of each fact

| fact | owner after | today |
|---|---|---|
| a circuit's conductance before evidence | `emitters.emitter_ends`, its first-value end; per zone group `emitters.nzone_first_ua` | the nameplate end |
| which figure stands before evidence | `emitters.start_uas` (new): the weaker of the two per zone | the nameplate |
| how far the house is from the first figure | `emitter_learning.EmitterLearner`, a strength that starts at `start_uas` over first figure, never above 1 | starts at nameplate over first value, up to 12 |
| a radiator's bend | `emitters.LAWS`, always whole | grows with `emitter_evidence` |
| the coolest useful supply | `valve_store.valve_hold_temperature`, from the two rows above | same function, wrong input |
| "no samples gives way" | R13-SEAM-LEARN-EVIDENCE, its row per learner in `fabric_learning.py` | `_gives_way` for three values; house loss, splits and hot water apply without it |
| which slab a loop reading reaches | `emitters.read_fields`, by the answered loop | the lower floor's |

## The shape

1. **One start, the weaker figure.** In `emitters._raw_uas_and_bends` a circuit behind a throttling valve is `first * strength * open_part` where its zone has a strength, else `start_uas * open_part`, with its kind's bend, for every kind, zone count and group. `start_uas`: a zone's first figures, or its nameplate figures where those sum to less. A zone whose every size is told keeps its first figure: a told size is a fact about the emitter, the nameplate is one about the pump. `evidence_stay` now only says whose *strength* is not spent (combi, second source, several kinds, unanswered floors); those houses get the start too, since it needs no evidence.
2. **Rated figures stay in two places.** No throttling valve: the heat is split by share, as today. And `flow_lift.curve_supply_temp`: the stored supply offset is a residual against the nameplate curve, and a new reference would falsify every stored sample. It asks through `ThermalParameters.emitters_rated` (bool), which replaces `emitter_evidence` (float).
3. **Removed:** `ThermalParameters.emitter_evidence`, `EmitterLearner.evidence`, `bend_part`, `House.today`, and the second solve of the nameplate curve in `valve_store.nzone_flow_set`. A written flow is capped by `_written_flow_cap` alone (45 C with a floor behind the valve, else 55 C, and the pump's outlet).
4. **Count rule: R13-SEAM-LEARN-EVIDENCE lands first and owns it.** This group adds no rule of its own. It adds the table test over every learner, and the values that group's rows leave out when its merge is read: the emitter record, the zone splits, the solar fit's `n`, `dhw_learning.py`'s cooling rate from store and snapshot. What the table must show: a value with count 0 loads as the configured one; `capacity_envelope` is exempt, as its count 0 marks a measured floor; `adopt_house` counts at least 1 sample where its weight is above 0, or its result would be lost at a restart. **A missing count reads as 0, and the value gives way.** Every scalar count was first saved in the same commit as its value (`ed053e104f`, `5f6ada5e25`, `75c0299b97`), so no release wrote one without the other; only a damaged store has it. Today the two readers disagree: `_gives_way` keeps such a COP scale, `_stored_learner` applies the value with count 0.
5. **Loop question.** New optional key `floor_return_loop` (`upper` / `lower`), asked beside the return sensor on two zones only. `read_fields`: the slab of the answered zone, or `()` where that floor has none. Unanswered is R13-FIX-LOOP-READING unchanged. `ThermalModel.update_slab_from_return_temp` merges with the slab's own last value, not the lower floor's. `slab_seed.above_room_limit` goes: its infinite branch is only for a lower radiator loop, which stores nothing, and with `upper` answered it would admit a 50 C reading into a floor. The 12 K limit then holds wherever a reading is stored.
6. **The valve's shift.** Received: without a pump entity or flow meter, a probe in standing water reads as a valve set low. The truer curve makes it worse: 22 C water on radiators at -5 C reads -2.1 K today and -15.0 K, the clamp, on the new curve (`spike/standing.py`). So in `valve_store.observe_valve_shift` a negative shift needs a loop that is *seen* to run, by either entity. A cold reading has two causes, a warm one only one, so positive shifts stay. Cost: a house with neither entity whose valve is set low is planned on the curve.

```mermaid
sequenceDiagram
  participant C as config
  participant E as emitters
  participant L as EmitterLearner
  participant V as valve_store
  C->>E: loss, kinds, sizes, pump
  E->>E: weaker of first figure and nameplate, whole bend
  L->>E: strength per zone, none before a sample
  E->>V: circuits
  V->>V: curve and coolest useful tank
```

Invariants: the first sample moves the strength from the figure the plan already uses, so the jump of #5067 cannot return; `emitter_ends` keeps its values, so no stored fingerprint resets; scalar and batch steps read the same `House`.

## Why the weaker figure is the safe one

A belief that is too strong gives water that is too cool, and rooms that are colder than promised. One that is too weak costs money. Neither figure is measured, so before evidence the plan takes the one that cannot leave a room cold. Flow at -15 C and the steady room it gives, one zone, curve alone (`spike/sizes.py`; all 22 houses in `spike/RESULTS.md`):

| house | nameplate / first | flow today | first figure alone | **weaker figure** | room, weaker: nameplate true / first true |
|---|---|---|---|---|---|
| floor, 3 kW, 0.20 | 0.49 | 39.5 | 34.4 (room 17.7) | **39.5** | 21.0 / 24.6 |
| floor, 3 kW, 0.25 | 0.27 | 44.3 | 35.3 (room 15.6) | **44.3** | 21.0 / 27.4 |
| floor, 5 kW, 0.30 | 0.38 | 43.1 | 37.5 (room 17.6) | **43.1** | 21.0 / 24.8 |
| floor, 5 kW, 0.15 | 1.57 | 31.7 (room 19.2) | 34.2 | **34.2** | 22.9 / 21.0 |
| radiators, 3 kW, 0.25 | 2.75 | 33.4 (room 9.3) | 54.1 | **54.1** | 36.2 / 21.0 |
| radiators, 5 kW, 0.15 | 7.63 | 25.4 (room 5.2) | 53.5 | **53.5** | 46.0 / 21.0 |

In brackets: the room if the other figure is the true one. Under either truth the weaker figure is never below 21.0 in these 22 houses. That a floor's first figure jumps near a slab transfer of 0.8 kW/K (`emitters._series_first`, up to `SERIES_CAP`) then no longer matters: there the nameplate is the weaker.

**Direction by kind**, flow written, over the review's grid of 62 houses and weathers per row (pump 1.5 / 3 / 5 kW, loss 0.1 to 0.3, learned scale 0.6 to 1.5): falls with the first figure alone / with the weaker one.

| one floor zone | floor over floor | radiators over floor | radiators |
|---|---|---|---|
| 44 / 6 | 27 / 0 | 5 / 0 | 0 / 0 |

The 6 are flows of 45.1 to 49.8 C that the 45 C cap now holds; at 4 kW, loss 0.30, -15 C that costs 0.2 K. So radiators and mixed houses go up, a floor goes up where the pump is large, and stays where it fits. One exception, by a told size: a 150 m2 floor on 3 kW, loss 0.20 goes from 39.5 to 34.2 C (`spike/sized.py`).

Solved and replayed for a day of -16 to -8 C, the new plan's coldest room is never below its promise under either truth in all nine houses tried. Floors that fit their pump keep today's plan (3 kW, 0.20: 52.0 kWh, 16.61); radiators on 3 kW, 0.15 go from 32.0 to 40.7 kWh, coldest room 16.59, or 17.70 if the nameplate is true.

Where radiators are upstairs or alone (`spike/plans.py`, 5 kW, 0.15) and the first figure is true, today's plan leaves the coldest room 0.9 to 2.2 K below its promise. Learning finds the truth from either start: radiators at half, equal and twice the first figure read 0.51, 1.00, 1.84 after 12 h of metered heat (`spike/learn.py`). Floors take days from either start.

## The design temperature stays 36 K below the room

ADR-R13-008 says "the house's own loss and design temperature". No setting holds a design temperature, so the first figure keeps `emitters.DESIGN_LIFT_K`, 21 C inside and -15 C outside. Radiators built for another day, solved and replayed (`spike/lifts.py cold`): in a house built for -30 C the plan costs 15 % more on a day of -20 to -12 C (60.6 against 52.9) and the room is 0.5 K warmer than promised; at -30 C the pump is at its limit and the plans are equal. Built for -5 C, the room falls 0.2 K short of its promise (16.60 for 16.80). The curve asks such radiators for 57.2 C at -20 and 64.1 C at -30; a written flow stops at 55 C. Samples or a told size end both. Refused sources: latitude (guesses a building's age and standard), the coldest forecast seen (the figure and every stored sample's fingerprint would move with the weather), a new setting (a told size already says more).

## The learned loss is not used

The figure is sized on the configured loss, the curve runs on the learned one. Radiators, 5 kW, loss 0.15, believed at strength 1 or at the learned factor (`spike/lifts.py learned`):

| loss learned | belief | kWh, cost, promised | real room if the radiators fit the configured loss | if they fit the true loss |
|---|---|---|---|---|
| 1.5 | configured (new) | 93.3, 117.1, 16.62 | 16.62 | 17.70 |
| 1.5 | learned | 81.1, 85.3, 16.67 | **15.72** | 16.67 |
| 0.6 | configured (new) | 30.0, 19.4, 16.56 | 16.56 | 16.28 |
| 0.6 | learned | 34.0, 23.2, 16.56 | 16.86 | 16.56 |

A house that leaks more than configured says nothing of its radiators. Taking the learned 1.5 as their strength risks 0.95 K; not taking it costs up to 37 % on this day (12 % at -8 to 0 C in the review's run) until samples come, which end it. At 0.6 the shortfall is 0.28 K, and following it there alone would need a second rule. Besides, the loss scale moves at each fold: the fingerprint would drop the emitter's samples every time, and the loss learner's replays would run on emitters sized by the value under test.

## Alternatives refused

- **A constant floor for the supply temperature** (plan item `plan:supply-floor`, "stores at 21 to 29 C heat no room"). Once the conductance is right the law gives it per house and weather (table above). A constant would be wrong for a floor at +5 C, which is carried by 26.4 C.
- **The first figure alone** (this note's first round). It leaves floors that fit their pump up to 5.4 K cold if the nameplate is true.
- **A lower cap in `_series_first`.** It changes the first figure, so stored fingerprints reset, and it cures one default, not the rule.
- **Keep the nameplate start, widen its uncertainty.** A house without a sensor never leaves it.
- **The geometric mean of both ends.** Still 2.8 times too strong for radiators at 5 kW, and a third figure to explain.
- **First figure without a valve too.** No water temperature is modelled there; only the configured split would change, with no finding behind it.
- **Guess the loop from the reading.** R13-FIX-LOOP-READING found nothing that tells the two placements apart.
- **Move `flow_lift` to the new curve.** Its stored samples would need a re-learn; see carries.

## Null control

| house (D12 cells) | behaviour | shown by |
|---|---|---|
| floor behind a valve, pump fits the house, one or two zones, no samples | bit-identical: 3 kW at 0.20 and 5 kW at 0.30 | `spike/null_floor.py`, whole plan by hash |
| learned loss, no emitter samples | radiators: hotter, dearer; floor that fits its pump: as today, to the 45 C cap | table above |
| design day other than -15 C | no setting, 36 K for all | table above |
| no valve, one or two zones, hot water only | bit-identical | all 41 golden plans without a valve are identical, `spike/goldens.py` |
| valve, first figure the weaker, no samples | moves: hotter tank, more heat, higher predicted cost | 9 golden plans below |
| valve, with samples | samples kept, prior moved to the new start, here 1: true 1.5 reads 1.09, 1.37, 1.47 after 2, 6, 24 samples (1.94, 1.54, 1.51 today) | `spike/after.py` |
| a seed from the older evidence store | kept as it is (2.25 stays 2.25) | `spike/after.py` |
| combi, second source, wood, several kinds | the start, no strength | `wood_*` plans; fixer adds combi and several kinds |
| zone groups with a valve | the weaker per group: at 5 kW 0.467 and 0.700 become 0.076 and 0.076 kW/K (radiators); at 3 kW, loss 0.25 two floors keep 0.28 and 0.42 | `spike/groups.py`; no golden exists, fixer adds a test |
| zone groups without a valve | unchanged | fixer's test |
| fans off, closed circuits | 0, as today | existing checks |
| no return sensor, or the question unanswered | R13-FIX-LOOP-READING's plan | `spike/after.py` |

## Failing tests first, in `tests/features_model.py` unless named

1. For each kind, zone count and a zone group, **at 5 kW / 0.15 and at 3 kW / 0.20**: no samples, design day, zero free heat: the curve carries the configured loss on the nameplate's circuits and on the first figure's, and it is never cooler than the base's. Red at 5 kW: radiators at 25.4 C. The 3 kW floor pins 39.5 C: green on the base, red on the first figure alone.
2. A plan solved by a fresh house holds its promised lowest room within 0.3 K when stepped on first-figure circuits; a new golden, `valve_floor_fits_pump` (one floor zone, 3 kW, loss 0.20), is recorded on the base and does not move.
3. First sample that agrees with the plan moves nothing; one record of each shape in `spike/after.py` loads as tabled.
4. Table over every learner that declares a count: an odd value with count 0, or with no count key, loads as a fresh learner; with count 1 it loads as stored. Red: house loss 1.4 with 0 samples is applied. Hot water in `tests/features_dhw.py`.
5. Loop matrix, four two-zone kinds by three answers, through `read_fields` and the temperatures. Red: `upper` on two floors heats the lower slab. Finder's harness at both ends: `loop_return.py`, which issue #5176 names (D17-s2-01; it is not on this base).
6. `curve_supply_temp` is equal before and after for every house, with and without strengths (null).
7. `tests/config_flow_steps.py`: the question shows on two zones with a sensor, never on one.
8. Standing water (22 C, no pump entity, no flow meter): shift 0; the same with a pump entity that reads on: -4 K for a valve set 4 K low; 4 K high: +4 K in both. Red: -2.1 K on radiators at -5 C.

Checks that pin the nameplate start, `emitter_evidence` and `above_room_limit` in `tests/features_model.py` and `tests/guard_pins.py` change, each with its reason. Mutation targets: the comparison and the told-size test in `start_uas`, the seen-loop test,  the bend, the valve test, the count comparison, the zone index in `read_fields`.

Goldens: `valve_storage`, `valve_storage_flat_prices`, `valve_storage_low_target`, `valve_storage_small_tank`, `valve_storage_smart_write`, `valve_upper_direct_slab`, `wood_coil`, `wood_two_tank`, `wood_two_tank_smart_write` move. Claim: space heat up (50.5 to 75.5 kWh on `valve_storage`), tank warmer, predicted cost up; baseline up in all but `valve_storage_low_target` (128.1 to 127.1). `config_flow` gains one field.

Budgets: prototype dS +0.0000 NULL, `duplication_copies` and `params_over_10` unchanged. `tests/structure.py` reads it at `class_excess_loc` 13937 of 13936 and `module_excess_loc` 16627 of 16625 (the first round's -3 and -2 were wrong); the fixer pays those lines in `thermal_model.py` and `valve_store.py`. No raise is asked. The prototype covers parts 1, 2, 3 and `read_fields` of 5; the count test, part 6, the form and the removal of `above_room_limit` are not in it. It leaves `emitters.valve_ua` at the nameplate for zone groups, which only makes their steps finer; the fixer sums `zone_conductances` there. A `setattr` in the slab merge raised `reflective_writes`: keep the two plain writes.

## What a home sees on updating

No valve: nothing. A floor that fits its pump: nothing, but that a written flow above 45 C is held there. Other valve houses: a warmer tank, more planned heat and a higher predicted cost on the first plan; the old figure was the price of a colder house. Where the integration writes the valve's flow, it asks for more at once (radiators over floor at -15 C: 27 to 40 C), under the 45/55 C cap. Learned samples stay. No house is asked for cooler water but by that cap or by a size its owner entered. A house that knows its radiators' rated kW can enter it, and that size is then its first figure.

## Order of commits

1. The table test of counts, with the values R13-SEAM-LEARN-EVIDENCE left out. 2. The weaker figure as the one start, the seen-loop test, removals, goldens claimed. 3. Loop key, form, six languages, `read_fields`, `above_room_limit` out. 4. `docs/` and help text. Each is green alone; 2 and 3 both touch `emitters.py`.

Files the roster lacks: `dhw_learning.py`, `zone_learning.py`, `config_flow.py`, `const.py`, `coordinator.py`, `strings.json`, `translations/`. The roster needs the edge `after: R13-SEAM-LEARN-EVIDENCE`, which it lacks; re-read that merge, and R13-SEAM-STEP-KERNEL's on `valve_store.py`, before dispatch.

## Carries

- To R13-NZONE-ROOM-LAW: groups run a straight line on a figure stated for the bent law, so a radiator group gives 4 % too little on the design day. Correcting it here would reset stored samples by fingerprint.
- To R13-COP-LEARNER: without a supply sensor the pump's fallback supply is still the nameplate curve (22 to 28 C), so its COP reads too good.
- Received: R13-FIX-LOOP-READING's three reversed checks keep their new answers; from R13-SEAM-LEARN-EVIDENCE the valve's false shift (R13-INTAKE-R12-RESIDUE#170), part 6.
