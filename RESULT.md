INCOMPLETE
# Live review of R13-SETTINGS-TABLE: stopped at the deadline without a verdict, because no head is frozen
Heads read: 2ef1978f, 6f6cb3bd, ce2fe5ee, 62509fb9 and 4fe52c8cbc5a0b7d486a264ffa3ea381abe0d8da (01:24Z), against 1b11535e, the merge base with the assistant's removal. Only the group's own commits are judged. The newest head 9f84a605 (01:37Z) adds the pin of the last site and one renamed name in tests/features.py; read, not run.
No blocking finding is open at 4fe52c8c. Eight findings went early (2 blocking, 6 notes) and all eight are settled; FOUND.tsv names the head and the check for each.

## Every setting, base against head
- 296 rows, 294 keys in both trees; none only in one. Order, key, default, unit, limits, step, widget and required are equal. 13 rows of the sensor page stand under other headings (#5304).
- Rendered pages over 61 kinds of house: 2,547 equal. The rest differ in section names alone: the sensor page and the two pages that list every setting.
- When shown: every condition agrees but that of heat_pump_cop_sees_dhw; read, no fault.
- Six languages: 35 keys gone, 77 new, 21 changed up to ce2fe5ee, 3 new at 4fe52c8c, all read. Over 81,241 forms and menus and 7,083 errors shown (ce2fe5ee) no text is missing and no placeholder is unfilled. No control with a removed text was run.

## An old entry that updates (v12.0.0, its stores loaded; base against ce2fe5ee)
- 36 houses and 9 with zones from the form: nothing raised. Plans differ in two cases only.
- A learned comfort weight above 20 is read as 20: for 33 the plan goes from 18.76 to 17.57 in cost and from 25.2 to 24.03 kWh; the evidence is kept.
- A typed comfort weight of 0.5 with learning on is planned as 0.5, not as 1.0.
- A fault stored long ago raises a notice: live fee without a sensor, VAT under 0.5 on a price entity, one sensor for tank and loop; from 4fe52c8c also a commanded valve without its entity.

## An options page opened, changed and saved (62509fb9 unless named)
- Untouched: 1,525 saves, 1,522 equal. The other 3 hold a stored contradiction that the base refused and the head lets through, by design.
- One change per field: 45,795 saves, none raised, 44,316 equal. The other 1,479: 612 refusals name the accepted range (#4423), about 376 a section's name, 118 wood probes are not stored after "no" (#5099), 242 refuse a setting that changes nothing alone, about 125 pages with a stored contradiction can be saved, 6 an error's key.
- Random walks (2ef1978f): 21,350 saves, 20,228 equal, no new kind. Reconfigure: 3,477 of 3,477 equal. Set-up: 400 walks, every difference explained. Combi store in Quick setup: every answer tried, no dead end.
- Nine houses with zones, an unheated zone, two floors, mixed tank, no indoor sensor (ce2fe5ee): untouched 225 of 225 equal; the rest of the known kinds.

## Other doors and checks
- Actions (6f6cb3bd): 97 fields, 85 equal, 12 explained (#5325, #5147, wood price).
- Finders' harnesses, base to 6f6cb3bd: settings without effect 6 to 0, dead places 6 to 0, VAT rates taken 6 to 0, untranslated selects 8 of 9 to 0 of 11, rules in two places 6 to 0, English texts in exceptions 36 to 0; at ce2fe5ee repeated literal copies 97 to 30.
- New valve rule at 4fe52c8c, 61 houses, seven ways: refused for the mode alone and for an emptied entity, the field is on the page; a house stored that way can still save the page; the notice stands for it alone.
- Ledger at 4fe52c8c: no row without a site, no killer out of reach, 1 site without a pin (setting_rules.py:74, BOOLOP; base 0), which 9f84a605 pins.

## Open notes, not sent
- NOTE, 62509fb9, test gap: 13 changes made as one set leave tests/features_surface.py and guard_pins.py green and setup_check.py and features_inputs.py no worse, each run whole. A rule is no longer asked when a save changes only the fuse's amperes, the panels' peak power, free weekends, the frequency number, the fee's sensor or the tank's sensor; the peak rule is asked with the tariff off; a refusal lands on a field the page does not show; the pre-fill is judged over all that is stored; the reset reads options only, or drops the scenario template; the day temperature names a lower limit it does not have; the notice is raised under a text key no catalogue has (issues.py:223; the static check at entities.py:11905 takes any key that begins with setting_). tests/features.py was not run with them. Of a second set of 15 changes three checks of tests/features_surface.py fail, among them the new one of the start notice; which of the other 14 are seen is not separated.
- NOTE, 4fe52c8c: the three new Danish and three new Norwegian texts of valve_control_needs_entity say enhed and enhet (device); the field they point to is called Ventilens styringsentitet in both.
- For the lead: the state file leaves three carries to other groups. The feed's notice is in the brief of R13-SEAM-FEEDS. Mean against peak is not in that of R13-INPUT-RANKING, nor a saving at flat prices in that of R13-HONEST-SAVING; CARRY-ROUTES.tsv lines 370, 372 and 712 still name R13-SETTINGS-TABLE.
- For the lead: const_modules_over_50 goes from 4 to 5 and needs the owner's yes.

Docs: the pull request's body should name what an existing house meets: the comfort weight's new range, the four notices, and the settings now refused when they change nothing alone.
Procedure: between 23:27Z and 00:35Z short probes and readers ran above the load limit then in force.
What is left: the fixer's freeze; then the delta after 9f84a605, the scoped gate, the mutation table, the closures, tests/entities.py with my changes, and the merge with the assistant branch's newer head 073a5412 (two ledger rows conflict).
