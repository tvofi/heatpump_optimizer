Fix review: merge 91bbeafe6a44b42162eb2737c8b77be0e852fbc6

Group: r13-frost-leg (#5079). Round 1. Base: c30f79a4c502 (PR 5800, not reviewed here). Compared on three trees: v12.0.0, the base, the head.

The behaviour was measured at 2e0763edce2c. The new head adds one line: `leg_frost=False` in a stand-in of `tests/features_surface.py`. No product, docs or golden path differs between the two heads, so the measurements carry. `tests/features_surface.py` was run at the new head: 1482 checks pass.

## Blocking findings

None.

## The fault, at both ends

Own minute house: the real coordinator's write half, supply gate and ticks over a three-mass plant.

- Failed solve, then hot water asked while the frost hold heats: Heating in hot-water steps 30 min (v12.0.0), 15 (base), 0 (head); heat to the rooms 1.3, 0.9, 0.6 kWh; room at the end 20.76, 20.44, 20.24 degC.
- Hold ending 30 min into the plan: 2 min at the base, 0 at the head; 0.467 against 0.4 kWh.
- The same result with the mode as select or input_select, the power switch as climate or input_boolean, a defrost flag, a wood stove, and a combi.

Random houses: 1400 runs of 10 kinds (one zone, two zones, zone groups, combi, two tanks, heat curve only, no combined mode, a missing mode option, no mode entity, no power switch). Commands differ from the base in 71 runs, every one with the hold active. Over those 71: Heating in hot-water steps 441 min at the base, 176 at the head.

Whole houses, 48 h, the tree's own solver (v12.0.0 / base / head):

| house | Heating in hot-water steps, min | of these, stretches over 1 min | compressor starts | tank lowest, degC | room lowest, degC |
|---|---|---|---|---|---|
| mild, hot water | 29 / 33 / 17 | 3 / 6 / 0 | 28 / 27 / 22 | 27.1 / 27.1 / 27.1 | 19.6 / 19.59 / 19.67 |
| -2 degC | 10 / 16 / 10 | 1 / 2 / 0 | 66 / 58 / 58 | 39.31 / 37.06 / 37.25 | 19.51 / 19.5 / 19.5 |
| -20 degC | 16 / 21 / 21 | 2 / 3 / 3 | 66 / 61 / 61 | 29.92 / 23.42 / 23.42 | 17.56 / 17.51 / 17.51 |
| -20 degC, two zones with valve | 8 / 13 / 13 | 1 / 2 / 2 | 18 / 8 / 8 | 34.52 / 29.35 / 29.35 | 18.95 / 18.95 / 18.95 |

The stretches left at -20 degC (5 to 8 min) are outside the frost hold: heating the plan asked for, kept to its ten minutes as the option says.

In the first two houses the fault delays the hot water; the room heating it causes in those minutes is under 0.05 kWh there, because the water is already warm. The heating of the rooms shows in the minute house and the random houses.

## Starts: does this repair add or remove any

It adds none to any total, and removes a few. Whole houses against the base: 27 to 22, and 58, 61 and 8 unchanged. The 71 random runs that differ: 566 to 543 compressor starts, 142 and 142 hot-water starts.

## Frost protection

- 625 random houses with the hold seen: coldest water 16.27 degC and coldest room 16.39 degC on all three trees. The switch is never off inside the hold. The longest time without Heating is 146 min on all three.
- Minutes without Heating, summed: 12830 / 13343 / 13521. Minutes in the hold: 49196 / 47670 / 47729.
- Rooms under 19 degC, summed: 37201 / 37873 / 38160 min, in random plans that do not react to the room. That is the unplanned heat now missing. No solver house has a colder room than the base.
- Same commands as the base: -20 degC, a long hot-water charge, a failed solve inside the hold, restart in the hold and in the hot-water step, shortest legs 0 and 15, an outdoor reading that flickers over the limit.

## Hot water

The lowest tank temperature is never lower than the base in any random house; minutes under 40 degC 17185 / 16600 / 16459. In the whole houses -2 degC has 12 charges on each tree and the mild house 17 / 16 / 15, none under 6 min at the head (2 in v12.0.0).

## Null control

775 random runs without the hold, the 700 warm ones among them, have byte-identical commands at base and head. In the minute house the following are the same on all three trees: no hot water, cooling, Off, the frost option off, observe only, duty control off, no power switch. The two whole houses at -20 degC never enter the hold and are the same at base and head, minute by minute.

## Mutants

Nine, against the two new checks: eight killed (exception removed, never marked, always marked, the plan's claim dropped, claimed inside the hold, claimed in any step, the context line removed, the call removed). The ninth, the field's default set to True, survives and is equivalent: the one place that sets a leg sets the field with it. The refactored `mode_written_at` line, mutated, is killed by ten or more checks of `tests/features.py`.

## Notes

- Note: one minute of Heating is still written at some step boundaries into hot water. The boundary pass runs while `frost_holding` is still set from the step before, and hot water follows a pass later. The same write in v12.0.0 lasted up to 10 min. Two or three heating legs under 10 min follow from it in 48 h. Carry: R13-HOT-WATER-STEP
- Note: three texts do not name the exception that heating the frost hold began may be cut short: `docs/configuration.md` (the `mode_leg_heat_min_minutes` row and Pump duty control), the option's help text with its translations, and the Frost hold section of `docs/how-it-works.md`. One sentence in the release note covers v12.0.1. Carry: R13-HOT-WATER-STEP
- Note: the lowest tank temperature at -20 degC is 5 to 6.5 K lower than in v12.0.0 (table above), identical at base and head, so not from this repair. One 48 h run per house. Carry: R13-HOT-WATER-STEP
- Note: the builder's result was INCOMPLETE when this was written (scoped gate, mutation rows, eight-day houses). Their outcome is not part of this verdict. dismissed: the gate at the merge head decides them.

## Not checked

- Whole houses for combi, zone groups, two zones at 0 degC, wood stove and the warm null did not finish; those kinds are covered by the minute house and the random houses only.
- No MQTT case: the product's own MQTT surface carries the heat-curve offset, never the mode.
- The whole-house rig wraps the builder's house runner; weather, sizes, draws and measures are the reviewer's. The minute house and the random houses are the reviewer's own.
- The structure ratchet passed at 2e0763edce2c and was not run again for the one-line test change.
