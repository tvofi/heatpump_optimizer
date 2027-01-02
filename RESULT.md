INCOMPLETE
# b-nzone-forms: R13-NZONE-FORM and R13-NZONE-BARE-FORM made ready (PREP.md is the build sheet)

Both groups have no finding and no carry in the roster. Proven by: reading, unless said. Patch and tests are written out in PREP.md; none of them was run.

## Findings by weight
1. BARE-FORM cannot start. Its design was sent back (revise, 8 points, class open), round 2 is not on origin, and the roster entry of the group says design none. Five of the eight points reach the form (PREP.md, section 7).
2. Any house with a zone list: the approved note puts the refusals of part 2 "in the validator". deserialize_zone_groups (zone_groups.py) is whole or not at all, so one refused slot would drop every zone at the next start and the house would plan as one zone. Refuse on save only.
3. The two-hour valve test cannot live in the form: every saved option reloads the entry (__init__.py, async_update_options), which ends the test and opens the valves. The runner belongs to R13-NZONE-BARE-VALVES.
4. Any person who opens a one-room zone and saves it untouched: the suggested thermostat would be stored, the options change and the entry reloads. And a rename would lose a stored slot, because group() builds its answer afresh (zone_flow.py). Both have a rule and a test in PREP.md.
5. A person who later names a room thermostat as the entity of the pump on another page: no rule in setting_rules.py asks zone_groups, and the zone editor saves past the judge. Two writers on one thermostat. One rule, asked from both sides.
6. A thermostat in two zones has two spellings, as thermostat and as room, and two orders of editing. The note names one.
7. 12.0.0 refuses a zone list with a key it does not know (_lost_keys): no new key in a group or slot, or a downgrade loses every zone.
8. Setup flow: tests/entities.py would not see missing labels of the three new fields, because it draws a zone without rooms.
9. The note says the golden fixture of the config flow moves, and that the attributes sit on the temperature sensor of the group. The fixture has no one-zone page, and there is no such sensor.
10. Card: a control row with an id that begins like a zone gets the tooltip about learned heat loss, and healthModelRow always draws a bar.
11. The card would show a person at the thermostat for most of the day while rounding is read as a person (room-control trial, not finished). Owner: R13-NZONE-ACTUATION.
12. rbv-test-moment is open: no outdoor limit and no rule for an empty house in the design.

## Followed and found right
- ZoneActuationSlot is stored and restored on main, and an edit keeps it there.
- row.control reaches the card without new plumbing (setupTopology), and the reasons of E3 and E4 have words in six languages already.
- The list page writes several keys in one save, so acceptance, curve and choice can go together.

## Unread
- Page order of the wizard (are tank and valve known before the zones page), which entity selectors allow a climate, words for the optimizer in the five translations, tests/card.mjs, the size of 32 rows with control.

Left: run the patch and the tests, write the five translations, read the points above.
