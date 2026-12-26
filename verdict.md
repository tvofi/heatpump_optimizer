Design review: revise 9b941ffa2790dad144d5986f6de0d0229ec7d284: class-open; 25 of 30 shipped-off feature switches are on in no house, a lost setting passes the read proof, grid fee has no day, and the time budget is measured on houses that mostly do little

Reviewed against main 959b258ff49d51b2a8e3d45f9c74910b8077b85f and the roster entry of R12-OWNER-SETUP-TESTS.
No house was solved again. The counts below come from the committed `spike/rows.json` and `spike/houses.jsonl`, the forms' validators and `ThermalParameters.from_config`.

## What holds

- The shape is right: one matrix, the forms as the only judge of "accepted", no hand-written list, no production file.
- Coverage of the axes as printed is confirmed: 94 axes, 236 levels; the 164 houses hold 30,092 of 30,354 pairs, the other 262 are impossible, every level but `slab_shunt` is held, and the forms refuse none of the 164.
- The known-install table is honest about its zero and its missing levels.
- 30 minutes with 2 hours beside it is as ordered.

## Revise points

1. **class-open. Most features are on in no house** (`design.md` section 4 "Arms", section 6). `const.py` ships 30 `DEFAULT_*_ENABLED = False` switches. In the 164 houses only five are ever on: power tariff 26, own solar 27, away 25, building preset 164, combi tank 21. The other 25 are on in none, among them fuse guard, peak guard, mold guard, room lift, wood coil, elastic legionella, quantile targets, confidence margins, wear autotune and capacity curve. "The next feature this house has on, from the options whose shipped state is off" therefore never reaches them, so "no feature worse than off" is not tested for them, and section 6 does not say so. The five switches shipped on (staleness, price prior, COP learning, hot-water schedule, legionella) are off in no house and are excluded by the rule. Wanted: the switches become axes derived from the product's own declarations (or an equally general rule), or each is printed as not covered with its reason; the feature arm covers shipped-on switches too; the note states how many weeks the rotation needs to reach every feature in every house that has it.
   Carry: R12-OWNER-SETUP-TESTS

2. **harness. The read proof does not prove that settings were read** (section 3, row "settings read"). It checks that a key is declared and that `ThermalParameters` agree. Most of the plan's inputs are not `ThermalParameters` fields. I removed the special day from each of the 134 non-ordinary houses: both checks still pass in 134 of 134. That is the fault the order names (120 special-day rows solved on the default house). Removing `compressor_modulation`, `pump_duty_mode`, `space_setpoint_unit`, `grid_fee_mode` or `peak_tariff_price_per_kw` is not seen in any house either. The "alive" check is a second net for the day only, and it cannot speak for a house that plans nothing. A mapped entity never asked for is only printed, while the order says that a key not read refuses the row. Wanted: compare the coordinator's whole effective configuration with the stored one and record which stored keys are read; an unread key refuses the row, or the level is not counted and another house must hold it; add the control "a special day lost on the way is refused".
   Carry: R12-OWNER-SETUP-TESTS

3. **class-open. Grid fee is missing from the special days** (section 2 "day", section 3 "alive"). The order lists away, quiet hours, pump held off, grid fee, power tariff and own solar. The note leaves grid fee out and does not say so. `grid_fee_mode` exists as an axis, but no check shows that it changes a plan, and the spike's fee sensor reads "off", which is no price. Wanted: grid fee (rules and entity) as a day with the same alive check.
   Carry: R12-OWNER-SETUP-TESTS

4. **harness. The time budget is not measured for the set that will run** (sections 2, 3 and 5).
   - The cost follows from whether a house does anything. Cycles 2 and 3 average 16.8 s in the 87 houses alive for space heat, 1.4 s in the 66 without space heat, 6.2 s in the 11 saturated ones, 9.9 s over all. The alive rule exists to turn the other 77 into live houses. If they then cost as much as the live ones do, every figure rises about 1.7 times: one arm at 30 minutes from 21.6 h to about 37 h. That is an estimate, and the layouts differ between the groups; it is the measurement the note owes. The extra houses of the alive rule come on top and are "not measured".
   - "4 shards of 40 min" cannot hold: a followed day is sequential, and at the note's own cycle times one arm of house 136 takes 105 minutes, 66 takes 75, 38 takes 57; six houses pass 40 minutes for one arm.
   - The note reads "20 min (measured)" without the let-go, the ordinary-day twin that the alive check needs, or the read recording. The twin alone is one more run for each of the 134 special-day houses.
   Wanted: apply pump sizing and the colder climate in the spike, rebuild the set, time three cycles with the twin and the let-go, and size the shards by the longest single house.
   Carry: R12-OWNER-SETUP-TESTS

5. **harness. A settled start is given only to the followed day** (section 4). The order says every test house. The three nightly cycles start from one set of sensor values given to every house, and the note itself suspects these values for eight cold houses that plan no heat. Wanted: the nightly houses start from the plant's settled state too, or from a start derived from the house, and p1/p2 are cut to match, since the plant is in p2 today.
   Carry: R12-OWNER-SETUP-TESTS

6. **class-open. Cooling has no row and no named reason** (section 6 "not examined for this note"). The order names heating and cooling. `README.md` says "There is no cooling mode and no cooling plan", but the product does react to a pump that reads cooling: it holds its space writes. Wanted: that reason in the note, and a house whose pump mode reads cooling, asserting that no space write is made and that control returns afterwards.
   Carry: R12-OWNER-SETUP-TESTS

## Decisions, routed

- decision: orchestrator. A seventh of the followed houses each night or all of them: rule on it after point 4, because the 10 processor hours behind the recommendation will change.

## Notes for the fixer

1. The plant is not free of the model once the `House` repairs are in: `House` calls `ThermalModel(p).dhw_draw_rates`, and `Plant` takes its valve conductances from `valve_store`. Correct the sentence "No line of `ThermalModel` is in it", and draw hot water from the household's own table.
   Carry: R12-OWNER-SETUP-TESTS
2. The spike's plant is driven by the plan's power, not by the switch the product wrote. The real one must follow the written entities, or a dropped write costs nothing in the followed day.
   Carry: R12-OWNER-SETUP-TESTS
3. The spike replaces the price fetch as well as the weather and solar fetches, so `price_source` and the price entity are not exercised. Feed them at the outer boundary.
   Carry: R12-OWNER-SETUP-TESTS
4. State how the one number prices own solar, the power tariff's peak and the grid fee; the plant has no such terms.
   Carry: R12-OWNER-SETUP-TESTS
5. The split of the 262 impossible pairs is 243 with `slab_shunt` and 19 others, not 220 and 42.
   Carry: R12-OWNER-SETUP-TESTS
6. A change to a module-level constant runs no function, so the reach map finds no house for it. Treat such a diff as reaching all houses, then fill by cost.
   Carry: R12-OWNER-SETUP-TESTS
7. No pull-request job reads an artifact of another workflow run today, and `tests.yml` grants only `contents: read` at workflow level. Name the permission and the code-owned workflow files among the hot files; the roster lists neither these nor `tests/house_plant.py` and `tests/closures.json`. `tests/closure.py` today describes the matrix as run on demand and never a suite lane.
   Carry: R12-OWNER-SETUP-TESTS
8. House 23 (the switch on in 24 of 48 cycles where the plan was idle) stays the first thing to examine, as the note says. If it is a product fault it is a known-red row with an owner.
   Carry: R12-OWNER-SETUP-TESTS
9. The circulation-planning note places the same plant in `dev/audit/harnesses/`, this note in `tests/house_plant.py`. One home, settled before either is built.
   Carry: R12-OWNER-CIRCULATION-PLANNING
10. Measure again after D2: every second, every plan, the alive counts and the followed days, as section 7 says; add the shard sizes and the noise of each house.
   Carry: R12-OWNER-SETUP-TESTS

Seat tokens: not reported by the harness for this seat.
