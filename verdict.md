Design review: approve 760f1c82d32ecaf3637b425fd855bb5440c2c5a7

Base 4989674191b5. Measured with my own scripts on the designer's prototype (arm `rowsw`) against the base. No decision is open: the lead's two rulings match shape 4 and section 8.

## Evidence
| plans, base against the design | plans | miss more | miss less | SEK a day |
|---|---|---|---|---|
| coil in the wood tank, two zones, wood at 30, 45, 65 C | 36 | 0 | 1 | -0.11 |
| disinfection due, four stores | 96 | 0 | 0 | -0.02 |
| plain: separate, layered, uniform; -12, 0, 12 C | 108 | 0 | 1 | -0.08 |
| start price 1 SEK; the same on a pump that cannot duty-cycle; that pump at its default price | 216 | 0 | 0 | -0.08, -0.06, -0.03 with starts |

- In all 456 no single step ends more than 0.5 K further under its need. A one-zone house has no coil in this model.
- #5115: largest buffer gap over 72 uniform cases 4.59 K on the base, 0.0000 on the walked tank. Needless steps in 16 own-tank plans 3 (0.42 SEK), then 0. Lazy stage: same bits in 8 of 8, tank steps 5764 to 4005.
- The plan that scores 5.55 worse (uniform, two zones, limit 55, -12 C, seed 0): 5.49 of it is priced hot-water shortfall, 0.06 rooms. `truth.py` ran shape 2 alone. The whole design scores 457.92 there against 1265.41.
- Of the 18 cold uniform plans the whole design scores worse in 3, by 0.01 to 0.15, all two zones without a limit.
- Colder rooms at a 45 C limit: confirmed, two zones 0.6 to 0.7 K on average, lowest 16.5 C, which is the configured night floor. The same house without a limit sits at the same level on the base (mean 18.80, lowest 16.52), so the base's 45 C plan was the odd one.
- Seams: one owner per fact holds; no other open round-13 design but the help page names these functions. No stored key changes; no real store sets `limited`, so `hold_steps` is dead as the note says.

## Notes for the fixer
- Section 4 gives the cause of the colder rooms the wrong way round. At a 45 C limit the old objective counts 0.00 kWh a day of heat below where the tank gives 16.13 (limit 50: 7.14 of 19.05), because its fixed tank of 46.3 C lies above the limit; so it bought room heat twice. Write test and release text from that. Carry: R13-HOT-WATER-STEP
- One walk at the first row's level breaks `lockstep.py`'s rule that a row does not read the other rows. At a derate of 0.3, one or two batches a solve mix different starts: a row's tank is then up to 2.2 K off and its heat up to 0.46 kWh a day. `eq.py` read gradient rows only. Walk once per distinct start, or score starts one by one, and pin that a row scores the same alone and in company. Carry: R13-HOT-WATER-STEP
- Those plans are touchy: with every row walked exactly, 1 of 16 derate plans lands elsewhere (8.5 SEK dearer, rooms 8.7 K h less cold, 0.5 K h more missed), the others within 0.4 SEK. Judge them by objective, not by bill. Carry: R13-HOT-WATER-STEP
- `settle` scores energy and shortfall, but `commit_charges` also prices starts. The average above is fine; single plans gain up to two charges. Use the commit's own cost, starts included, and pin it with a start price. Carry: R13-HOT-WATER-STEP
- `dhw_charge_kw` needs the step length for the outlet bound, and `uncoupled_dhw_tracks` calls it without one; `zone_physics.py` is missing from the group's files. Carry: R13-HOT-WATER-STEP
- A held `no-rise` row: `DutyStepSensor` shows only the last row of the log and the record saves closed rows only. Two rows closing together must both reach the sensor in order, and a restart during the wait must not lose the row. Carry: R13-HOT-WATER-STEP
- The group's entry asks for its stress rows before the speed group; section 7 does not list them. Run them. Carry: R13-HOT-WATER-STEP
- Put the coil houses above into the group's harness. Carry: R13-HOT-WATER-STEP

## Not checked
- The finders' own harness files are not on main or at 9b111749abb5; #5327, #5330 and #5333 were checked by my own count, not by their commands.
- The `no-rise` figures were read, not run again. Carries 0, 2, 4, 11, 18, 19, 22, 24 stay unmeasured, as section 7 says; no finding of this group rests on them. Carry: R13-HOT-WATER-STEP
