# design/r13-emitter-known: what counts as known

Base `d162a52a6ae45f8774d5795d4018bd75d8fc53a0` (hotfix-joined); plan `e4dd4e526652eb91e5290cbb87befd3b7184daf6`, ADR-R13-008. Group R13-EMITTER-KNOWN, L. Owning seam: physics, `custom_components/heatpump_optimizer/emitters.py`. Paths below are in that package unless they start with `tests/`. Measured with `spike/` (`prototype.patch` applies to the base; it never merges).

## What is wrong, measured

Behind a mixing valve the plan runs on the nameplate conductance until the house has evidence. That is 1.6 (floor) to 7.6 (radiators) times what the configured loss needs on the design day (`spike/first_figures.py`). The learner also starts there, so a house with no valve-outlet or supply sensor stays there for good.

| at -15 C, curve = coolest useful tank | nameplate | first figure |
|---|---|---|
| radiators, one zone | 25.4 C | 53.5 C |
| fan convectors, one zone | 25.4 C | 43.7 C |
| floor, one zone | 31.7 C | 34.2 C |
| radiators over floor (curve) | 27.1 C | 39.7 C |

## Owner of each fact

| fact | owner after | today |
|---|---|---|
| a circuit's conductance before evidence | `emitters.emitter_ends`, its first-value end; per zone group `emitters.nzone_first_ua` | the nameplate end |
| how far the house is from it | `emitter_learning.EmitterLearner`, a strength that starts at 1 | starts at nameplate over first value |
| a radiator's bend | `emitters.LAWS`, always whole | grows with `emitter_evidence` |
| the coolest useful supply | `valve_store.valve_hold_temperature`, from the two rows above | same function, wrong input |
| "no samples gives way" | the one restore rule in `thermal_learning.py` | `_gives_way` for three values; house loss, splits and hot water apply without it |
| which slab a loop reading reaches | `emitters.read_fields`, by the answered loop | the lower floor's |

## The shape

1. **One start.** In `emitters._raw_uas_and_bends` a circuit behind a throttling valve is `first * strength.get(zone, 1) * open_part` with its kind's bend, for every kind, listed size, zone count and group. `evidence_stay` now only says whose *strength* is not spent (combi, second source, several kinds, unanswered floors); those houses get the first figure too, since it needs no evidence.
2. **Rated figures stay in two places.** No throttling valve: the heat is split by share, as today. And `flow_lift.curve_supply_temp`: the stored supply offset is a residual against the nameplate curve, and a new reference would falsify every stored sample. It asks through `ThermalParameters.emitters_rated` (bool), which replaces `emitter_evidence` (float).
3. **Removed:** `ThermalParameters.emitter_evidence`, `EmitterLearner.evidence`, `ZoneSpec.start`, `_start_scale`, `bend_part`, `House.today`, and the second solve of the nameplate curve in `valve_store.nzone_flow_set`. A written flow is capped by `_written_flow_cap` alone (45 C with a floor behind the valve, else 55 C, and the pump's outlet).
4. **Count rule.** `_stored_learner` applies a value only with a count above 0; else the learner takes its reset (the configured value, or 1). `_gives_way` keeps the edited-setting half. The same rule serves the COP scale with a map too, `zone_learning.stored_splits`, the solar fit's `n`, `dhw_learning.py`'s cooling rate from store and snapshot, and the emitter record. `adopt_house` counts at least 1 sample where its weight is above 0, or its result would be lost at a restart. Exempt: `capacity_envelope`, whose count 0 marks a measured floor.
5. **Loop question.** New optional key `floor_return_loop` (`upper` / `lower`), asked beside the return sensor on two zones only. `read_fields`: the slab of the answered zone, or `()` where that floor has none. Unanswered is R13-FIX-LOOP-READING unchanged. `ThermalModel.update_slab_from_return_temp` merges with the slab's own last value, not the lower floor's. `slab_seed.above_room_limit` goes: its infinite branch is only for a lower radiator loop, which stores nothing, and with `upper` answered it would admit a 50 C reading into a floor. The 12 K limit then holds wherever a reading is stored.

```mermaid
sequenceDiagram
  participant C as config
  participant E as emitters
  participant L as EmitterLearner
  participant V as valve_store
  C->>E: loss, kinds, sizes
  E->>E: first figure, whole bend
  L->>E: strength per zone, none before a sample
  E->>V: circuits
  V->>V: curve and coolest useful tank
```

Invariants: the first sample moves the strength from 1, the figure the plan already uses, so the jump of #5067 cannot return; `emitter_ends` keeps its values, so no stored fingerprint resets; scalar and batch steps read the same `House`.

## Why this way round is the safe one

`spike/plans.py`, one winter day, valve houses; lowest room over the day:

| house | today's plan promises | the same plan if the first figure is true | new plan promises | new plan if the nameplate is true |
|---|---|---|---|---|
| radiators | 16.6 | 15.7 | 16.5 | 17.5 |
| radiators, both floors | 16.8 | 14.6 | 17.0 | 19.0 |
| radiators over floor | 17.0 | 14.8 | 18.0 | 19.0 |
| floor | 17.5 | 17.4 | 17.3 | 17.4 |

Too strong a belief leaves rooms about 2 K colder than promised; too weak a one costs money and leaves them up to 2 K warmer. Learning finds the truth from either start: radiators at half, equal and twice the first figure read 0.51, 1.00, 1.84 after 12 h of metered heat (`spike/learn.py`). Floors take days from either start (0.79 against 0.80 at 12 h, truth 1).

## Alternatives refused

- **A constant floor for the supply temperature** (plan item `plan:supply-floor`, "stores at 21 to 29 C heat no room"). Once the conductance is right the law gives it per house and weather (table above). A constant would be wrong for a floor at +5 C, which is carried by 26.4 C.
- **Keep the nameplate start, widen its uncertainty.** A house without a sensor never leaves it.
- **The geometric mean of both ends.** Still 2.8 times too strong for radiators, and a third figure to explain.
- **First figure without a valve too.** No water temperature is modelled there; only the configured split would change, with no finding behind it.
- **Guess the loop from the reading.** R13-FIX-LOOP-READING found nothing that tells the two placements apart.
- **Move `flow_lift` to the new curve.** Its stored samples would need a re-learn; see carries.

## Null control

| house (D12 cells) | behaviour | shown by |
|---|---|---|
| no valve, one or two zones, hot water only | bit-identical | all 41 golden plans without a valve are identical, `spike/goldens.py` |
| valve, any kind, no samples | moves: hotter tank, more heat, higher predicted cost | 9 golden plans below |
| valve, with samples | samples kept, prior moved to 1: true 1.5 reads 1.09, 1.37, 1.47 after 2, 6, 24 samples (1.94, 1.54, 1.51 today) | `spike/after.py` |
| a seed from the older evidence store | kept as it is (2.25 stays 2.25) | `spike/after.py` |
| combi, second source, wood, several kinds | first figure, no strength | `wood_*` plans; fixer adds combi and several kinds |
| zone groups with a valve | first figure; 0.467 and 0.700 become 0.082 and 0.071 kW/K | `spike/records.py`; no golden exists, fixer adds a test |
| zone groups without a valve | unchanged | fixer's test |
| fans off, closed circuits | 0, as today | existing checks |
| no return sensor, or the question unanswered | R13-FIX-LOOP-READING's plan | `spike/after.py` |

## Failing tests first, in `tests/features_model.py` unless named

1. For each kind, zone count and a zone group: no samples, design day, zero free heat: the curve carries the configured loss, and a tank 10 K cooler does not. Red: radiators carried by 25.4 C.
2. A plan solved by a fresh house holds its promised lowest room within 0.3 K when stepped on first-figure circuits.
3. First sample that agrees with the plan moves nothing; one record of each shape in `spike/after.py` loads as tabled.
4. Table over every learner that declares a count: an odd value with count 0 loads as a fresh learner; with count 1 it loads as stored. Red: house loss 1.4 with 0 samples is applied. Hot water in `tests/features_dhw.py`.
5. Loop matrix, four two-zone kinds by three answers, through `read_fields` and the temperatures. Red: `upper` on two floors heats the lower slab. Finder's harness at both ends: `loop_return.py`, which issue #5176 names (D17-s2-01; it is not on this base).
6. `curve_supply_temp` is equal before and after for every house, with and without strengths (null).
7. `tests/config_flow_steps.py`: the question shows on two zones with a sensor, never on one.

Checks that pin the nameplate start, `emitter_evidence` and `above_room_limit` in `tests/features_model.py` and `tests/guard_pins.py` change, each with its reason. Mutation targets: the strength default 1, the bend, the valve test, the count comparison, the zone index in `read_fields`.

Goldens: `valve_storage`, `valve_storage_flat_prices`, `valve_storage_low_target`, `valve_storage_small_tank`, `valve_storage_smart_write`, `valve_upper_direct_slab`, `wood_coil`, `wood_two_tank`, `wood_two_tank_smart_write` move. Claim: space heat up (50.5 to 75.5 kWh on `valve_storage`), tank warmer, predicted cost up; baseline up in all but `valve_storage_low_target` (128.1 to 127.1). `config_flow` gains one field.

Budgets: prototype dS +0.0000 NULL, `class_excess_loc` -3, `module_excess_loc` -2, `duplication_copies` and `params_over_10` unchanged. No raise is asked. The prototype covers parts 1, 2, 3 and `read_fields` of 5; the count rule, the form and the removal of `above_room_limit` are not in it. It leaves `emitters.valve_ua` at the nameplate for zone groups, which only makes their steps finer; the fixer sums `zone_conductances` there. A `setattr` in the slab merge raised `reflective_writes`: keep the two plain writes.

## What a home sees on updating

No valve: nothing. Valve: a warmer tank, more planned heat and a higher predicted cost on the first plan; the old figure was the price of a colder house. Where the integration writes the valve's flow, it asks for more at once (radiators over floor at -15 C: 27 to 40 C), under the 45/55 C cap. Learned samples stay. A house that knows its radiators' rated kW can enter it, and that size is then its first figure.

## Order of commits

1. Count rule and its table test. 2. First figure as the one start, removals, goldens claimed. 3. Loop key, form, six languages, `read_fields`, `above_room_limit` out. 4. `docs/` and help text. Each is green alone; 2 and 3 both touch `emitters.py`.

Files the roster lacks: `dhw_learning.py`, `zone_learning.py`, `config_flow.py`, `const.py`, `coordinator.py`, `strings.json`, `translations/`. After R13-SEAM-LEARN-EVIDENCE the count rule reads its declaration of each learner's count; re-read that merge, and R13-SEAM-STEP-KERNEL's on `valve_store.py`, before dispatch.

## Carries

- To R13-NZONE-ROOM-LAW: groups run a straight line on a figure stated for the bent law, so a radiator group gives 4 % too little on the design day. Correcting it here would reset stored samples by fingerprint.
- To R13-COP-LEARNER: without a supply sensor the pump's fallback supply is still the nameplate curve (22 to 28 C), so its COP reads too good.
- Received: R13-FIX-LOOP-READING's three reversed checks keep their new answers.
