Design review: revise 1a89346835fe892db03cc6486d94f29ac043e005 product-tradeoff-regression

The shape is right and far better than the four notes before it. On Return units, my own rows confirm it. It is sent back for one bound that makes large pumps on Flow units colder and dearer, for the Flow rows the real solver never saw, and for matrix rows still handed to the fixer. The first has a one-line cure, measured below.

## Points

1. **Flow with the supply read is worse for large pumps, and the note says it is not.** `design.md`, matrix row "Flow, supply read: one worse by 0.01"; `spike.patch`, `_feedback_bounds`, `highs = [base]`. On 24 rows of my own (`m5_level.py --draw 9303:12 --draw 9304:12 --unit flow`, six minutes, paired) **7 are worse at one price** and 9 at a moving one. Five are clear, and they are exactly the five pumps with a top of 7.4 kW or more:

   | row | pump, kW | one price: mean, error | room under the plan |
   |---|---|---|---|
   | 9303-0 | 1.6 to 7.9 | +0.701, 0.091 | up to 1.30 K over the 24 rows, main 0.79 |
   | 9304-6 | 2.1 to 7.4 | +0.369, 0.059 | |
   | 9303-10 | 1.9 to 7.6 | +0.204, 0.047 | |
   | 9304-0 | 2.1 to 7.6 | +0.128, 0.038 | |
   | 9304-7 | 2.0 to 7.4 | +0.039, 0.020 | |

   **Cause.** The rule never writes over the open-loop target. The note calls that "today's bounds". It is not: today's `_feedback_bounds` ends at `_heat_ceiling_c`, and only the start writes the open-loop target. On a Flow unit the supply rises with the draw, so a large pump needs a target over the open-loop one to hold its level. It is held under it and delivers too little.
   **Shown.** The same law with main's own upper bound (the heating ceiling and the controller's limit), three minutes, same 24 rows: worse at one price falls from 7 to 1 (+0.008), the sum goes from -0.14 to -1.85, the mean miss of the level from 0.37 to 0.12 kW, the coldest room from 1.22 to 0.75 K under the plan. 12 rows on Return with floor and 12 with radiators do not change by a digit.
   Wanted: main's bound kept, which also removes a rule; every Flow row of the matrix run again; the sentence corrected.
Carry: R12-SEAM-actuation-feedback
2. **The real solver, which the note makes the judge, never ran a Flow unit.** `m6_solver.py` fixes the unit to `return`; the note says so under Limits, but the Outcome reads as if for all. I ran five Flow rows with four lines changed (unit, controlled temperature, the supply sensor and its reading), at minutes 3, 8, 18 and 23:

   | row | the note's law | with main's upper bound |
   |---|---|---|
   | floor/winter_moderate | -0.040, 0.049 | not run |
   | floor/winter_typical | 0.000 | not run |
   | buffer/winter_moderate | -0.119, 0.127 | not run |
   | radiators/winter_moderate | **+0.061, 0.019** of 16.4 | **+0.058, 0.012** |
   | floor_dhw/winter_moderate | +0.157, 0.162 of 19.7 | +0.035, 0.123 |

   So Flow gains nothing certain in money there, and radiators are 0.4 % worse. Starts fall: 541 to 447 over the five. Wanted: the Flow unit as an axis of `m6_solver.py`, the setups run on it, and radiators explained or cured.
Carry: R12-SEAM-actuation-feedback
3. **A supported pump gets worse and stands in no decision.** Matrix row "start programme over the booked level", Flow: the note's own 4 of 11 worse, at most 0.66, are left out of the Outcome's "3 worse" and of Decisions. Mine: 3 of 12 at one price, 7 of 12 at a moving one. The cure of point 1 leaves 2 and 5, at most 0.044 at one price. Not learning the offset in a run's first five minutes changed nothing. Wanted: run again after point 1; what is left goes under Decisions by name.
Carry: R12-SEAM-actuation-feedback
4. **The matrix still hands supported rows to the fixer.** "Not measured: the fixer's first run" was point 5 of the last verdict. By the owner's order the design compares them. I closed what I could, through `m6_solver.py` with added setups, Return, `winter_moderate`:

   | setup | law less main, error | starts |
   |---|---|---|
   | `two_tank_4way`, wood probe set, no fire | -1.751, 0.117 of 34.3 | 42, 24 |
   | `valve_upper_direct_slab`, 12 h, two minutes | -1.703, 0.199 of 19.7 | 6, 3 |
   | hot water with radiators | -3.285, 0.505 | 21, 20 |
   | hot water with a buffer and valve | -0.202, 0.124 | 21, 21 |
   | hot water, light house / heavy house | -0.386, 0.141 / -0.107, 0.098 | 16, 13 / 17, 10 |
   | hot water with two zones, 12 h, two minutes | -1.314, 0.588 | 25, 16 |
   | radiators / heavy / light, `shoulder` | -0.011, 0.022 / +0.012, 0.012 / 0.000 | 3, 6 / 1, 1 / 0, 0 |

   Hot water never went under its minimum in these, and no room did.
   Still open: **combi stores**, **a burning wood furnace or second source**, **solar**. `slab_shunt` needs no run but its reason: `topology_layout_valid` never accepts it, so it runs as `single_tank_valve`. For combi stores the harness itself does not work yet: with the option on, main's own tank is under the hot-water minimum for 16.7 of 24 hours (28.6 °C at the lowest), so its -0.301 says nothing. Wanted: a harness that keeps a combi store's hot water on main, then the three rows, or the reason each stays as today.
Carry: R12-SEAM-actuation-feedback

## The two decisions: does the evidence hold?

- **decision: owner. No loop where the supply is not read.** The evidence holds. On 12 rows of mine, six minutes: 7 worse at one price (at most +0.62) and 8 at a moving one (at most +1.01), starts 2999 to 2139. So that decision and "no setup worse" do conflict, as the note says. It is a comparison with today's loop, which starts such a pump very often; no third way was measured by the note or by me.
Carry: R12-SEAM-actuation-feedback
- **decision: orchestrator. The three small real-solver rows.** The evidence holds for the two with hot water: they look like chance. `floor_dhw/winter_moderate` at six fresh minutes reads -0.035 +- 0.079, against the note's +0.072 +- 0.049 over twelve; together about +0.036 over eighteen, less than its error. `floor_dhw/winter_typical` at four fresh minutes reads 0.000. Every other hot-water row above is better. "One in six" is right for a mean over its own error with one side read. I did not run `buffer/winter_typical` (+0.001) again. But the question is too narrow: it leaves out the Flow rows of points 1 to 3, which are not chance.
Carry: R12-SEAM-actuation-feedback

## Notes for the fixer

- **A run that outlives a skipped loop.** `desired` returns before `_feedback` in a cooling mode and passes it by under a frost hold. Main drops a run not seen for three minutes; the spike removed that line and the matrix says these states are "today's". Called directly on the spike with such a gap between runs, each start after the first is asked for 45 °C instead of 35 °C, and the offset climbs 0.3 K a gap to its 1.5 K limit. With the run dropped, neither happens. In the usual order an idle pass comes first and resets it, so I do not claim it is common. Keep main's drop, and test a run, a gap of each kind, and a start.
Carry: R12-SEAM-actuation-feedback
- **#4747 does not close with this part.** It is a roll-up, and its members #4405 and #4654 are open and not touched here.
Carry: #4747
- **A shared record.** `handoff/r12-outside-learn-freeze` edits `ArbiterState` in `arbiter_record.py` too. The later of the two takes the other's fields.
Carry: R12-SEAM-actuation-feedback
- **A pump limited by its own controller** (30 % of its band over its floor for the first three hours) was tried on 10 Return rows: no worse than without the limit, and none worse at one price. The offset does not run away there.
Carry: dismissed: checked and nothing to change

## Checked and confirmed

- The spike is the law that was measured: with `spike.patch` applied, production and `final` give the same cost and starts on 12 rows at six minutes, all differences 0.
- Return, my rows at one price: floor 12 + 12 + 10 rows, radiators 12, none worse; the level's mean miss falls from about 2.3 to 0.2 kW. At a moving price 2 of 12, 4 of 12, 4 of 10 and 1 of 12 are worse, at most 1.17. The harness planner does not see that price, so the note is right to leave those to the real solver.
- One owner, no new setting, entity or stored key; the rule has no branch for a house, an emitter or a store. That is what the last verdict asked for.
- The option is on by default, and it acts on Flow and Return units with a power meter in Control. So point 1 reaches such installs without their choosing it.

## Limits

The harness plant for Flow has one water flow, 1 kW/K; a larger pump with a larger flow would be hurt less by point 1. The real-solver rows are 24 hours or 12, four minutes or two, one price shape. Seeds 5 and 6 were neither run nor read. The held-back rows are the other reader's. The feature suites were not run. The seat's token count is not reported by this harness.
