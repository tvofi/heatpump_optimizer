Design review: revise 5444c5c1f64eaf68ee0cc85818142fa306706d89 class-open

Round 2. Read at `352b31b694` with the spike patch applied; line numbers are the patched tree's, under `custom_components/heatpump_optimizer/`. The note's tables were not rerun and are taken as reported. Three small probes were run on the spike with the note's own drop harness, because the point below could not be settled by reading; their numbers are marked (probe).

Round 1's points 2, 3, 4 and 5 are answered. Point 1 is answered for a pump whose running class is settled, and opens a new hole where it is not. That is the one revise point.

## Revise point

1. `class-open` -- section 3, the opening rule's "charge under way", and section 5's row "no power meter ... level and drop apply" (`duty_switch.py:792` `_newest_running`, `:800` `run_open`). With no settled running class, `_newest_running` falls back to the planned draw. The run being judged is itself a planned draw, so the plan's own charge counts as evidence that a charge is running, and the run opens unless the mode select reads heating only. The class is unsettled for good on an install with neither a frequency sensor nor a power meter, and on any install until the first confirmed edge. The mode select reads hot water after every hot-water run, since an idle step writes no mode.
   Measured, tank 45, start below 43, both step x4, 1.5 kWh of space booked, class unsettled (probe):

   | mode as the run opens | main | spike |
   |---|---|---|
   | Heating (the note's row) | space 0.00 kWh | 2.33 |
   | DHW (Hot Water) | 0.00 | **0.00**, hot-water mode written |
   | Heating + DHW | 0.00 | **0.00**, hot-water mode written |
   | DHW, class settled as stopped (control) | - | 2.33 |
   | DHW, planned draw not taken as evidence (control) | - | 2.33 |

   So 4404's defect stands unchanged there. The switch-off clause is a patch for the same cause, seen only in the switch row. The solve's new clause needs an unsettled class and a closed latch together, so it too acts only where the mode reads heating only.
   The arms do not show this because the harness never attaches the running signal: every row of section 3's table, the charge-under-way row included, was measured on the fallback, and none on a settled class. Taking the fallback away is not free: with the class unsettled and no observed duty, the note's charge-under-way row then falls from 0.77 kWh to 0.53 and is cut at 45.4 (probe). With the class settled as running it keeps 0.77.
   Fix wanted: the opening rule uses observed duty, then a *settled or pending* class with the mode, and never the planned draw. State what an unsettled class means at a run's opening: either closed, naming the cut charge as the cost, or open, with section 5 saying the drop does not apply there and 4404 staying open for those installs as 4747 does. Add rows for a leftover hot-water mode with the class unsettled, settled stopped and settled running, and re-measure the charge-under-way row on a settled class.

## Round 1's points

- 1, charge under way: see above. With the class settled as running, the row holds (probe).
- 2, one effective plan: answered. `_arbitrate`, `_lead_mode` and the frequency target read `_effective`; leaving `step_supply` on the booked plan is stated, with its cost.
- 3, Return's temperature: answered. The other rungs are out, and the trim answers the constant offset on both units.
- 4, missing arms: answered. The known limit costs one extra start at most and does not repeat.
- 5, `_commanded_split`: answered, and the drop is only in the two frequency readers. The base has 13 calling functions on 14 lines, not 14 callers; `_record_accuracy` has two of the lines and `_commanded_power` is one of the 13.
- Question 3, budgets: answered by measured net lines per file. Not rerun here.

Siblings: no open design claims this seam. `r12-seam-plant-laws` takes a two-leg level as an input and does not book one. `r12-seam-actuation-release` changes `_command_frequency`'s write path, not its target. Size L still fits.

## Decisions open

- `decision: owner` -- no loop where the controlled temperature is not read. Default kept; 4747 then stays open for those installs.
- `decision: owner` -- the warm Return arm repeats an extra start in 1 of 12 cells. Default: accept.

Neither is a revise point. No fixer is dispatched before both rulings are quoted here.

## Notes for the fixer

- The spike's `duty_legs.leg_level` tests only that both draws run. The note asks for a step with two legs, and `leg_ends` disagrees wherever a short share or a minimum leg makes the step whole: 2.0 kW space with 0.6 kW hot water is one heating leg, booked 2.0, and the spike returns 2.6; 1.5 with 2.0 under 30-minute minimum legs returns 3.5 for a whole step (probe). Build it on `leg_ends` with `duty_switch.leg_rule`, as round 1 said, and count those lines against `pump_arbiter.py`'s -11. Carry: R12-SEAM-actuation-feedback (item dr-6)
- `run_open` reads "open the step before" from whatever step was judged last. `_effective` returns before it during a boost or a disinfection, so an old open latch opens a later run: judged open at 08:00, not read again until a new run at 11:00 with the tank at 45 and idle observed, it reads open (probe). Test that the latched step is the one just before. Carry: R12-SEAM-actuation-feedback (item dr-7)
- The loop's upper bound falls from the heat ceiling to the open-loop target, so it can no longer raise a target that delivers less than booked. No finding asks for it; say so in the pull request body and add an arm where the open-loop target is too low. Carry: R12-SEAM-actuation-feedback (item dr-8)
- `early_cutoff._exempt`, `supply_hold._ends_soon` and the heating circulator read the booked plan. A both step served as heating therefore stays exempt from the early cut-off, as today. Name them in the reader sweep. Carry: R12-SEAM-actuation-feedback (item dr-9)
- Items dr-2 to dr-5 of round 1 stand; dr-1 is settled in section 3. Carry: R12-SEAM-actuation-feedback (item dr-10)

Token count: not reported by this seat's harness.
