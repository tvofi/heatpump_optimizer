INCOMPLETE
# b-nzone-forms: R13-NZONE-FORM and R13-NZONE-BARE-FORM made ready (PREP.md is the build sheet)

Both groups have no finding and no carry in the roster. RUN on r13-settings-table-wip: the patch for zone_answers.py and zone_flow.py with nine checks (PREP.md, appendix A and B). Without it seven fail, and the two null controls pass; with it all nine pass, and so do the 13 zone-editor checks of tests/features_surface.py I ran beside them. The rest is reading.

## Findings by weight
1. BARE-FORM cannot start. Its design was sent back (revise, 8 points, class open) and round 2 was not on origin at 01:27Z; the roster entry says design none. Five of the eight points reach the form (PREP.md, section 7).
2. Every house with a zone list: the approved note puts the refusals of part 2 "in the validator". deserialize_zone_groups (zone_groups.py) is whole or not at all. Measured: two good zones are read as two; with one unknown key in the slot of one of them, none is read, and the house plans as one zone. So refuse on save only, and put no new key in a group or slot: a downgrade to 12.0.0 would lose every zone.
3. Every house with a buffer tank and no throttling valve: the note asks for the share of the flow only where buffer_is_store is false, the roster says "without a buffer tank". buffer_is_store (thermal_model.py) needs a throttling valve and 100 litres, and E8 pauses every house with a throttling valve. So the exemption never applies: measured with 500 litres and no valve, the share is asked. The words must not say "without a buffer tank". If a tank is meant to free a house from it, R13-NZONE-ACTUATION needs another predicate.
4. The two-hour valve test cannot live in the form: every saved option reloads the entry (__init__.py, async_update_options), which ends the test and opens the valves. The runner belongs to R13-NZONE-BARE-VALVES.
5. Any person who opens a one-room zone and saves it untouched: the suggested thermostat would be stored and the entry reloaded. And group() builds its answer afresh, so a slot not handed on is lost at a rename. Both are solved in the patch (checks 3 and 7).
6. A person who later names a room thermostat as the entity of the pump on another page: no rule in setting_rules.py asks zone_groups (measured: none), and the zone editor saves past the judge. Two writers on one thermostat. One rule, asked from both sides; not in the patch.
7. A thermostat in two zones has two spellings, as thermostat and as room, and two orders of editing. The note names one (check 6 covers both).
8. Setup flow: tests/entities.py would not see missing labels of the three new fields, because it draws a zone without rooms.
9. The note says the golden fixture of the config flow moves, and that the attributes sit on the temperature sensor of the group. The fixture has no one-zone page, and there is no such sensor.
10. Card: a control row whose id begins like a zone gets the tooltip about learned heat loss, and healthModelRow always draws a bar.
11. The card would show a person at the thermostat for most of the day while rounding is read as a person (room-control trial, not finished). Owner: R13-NZONE-ACTUATION.
12. rbv-test-moment is open: no outdoor limit and no rule for an empty house in the design.

## Followed and found right
- ZoneActuationSlot is stored and restored on main, and an edit keeps it there.
- row.control reaches the card without new plumbing (setupTopology), and the reasons of E3 and E4 have words in the card already.
- The list page writes several keys in one save, so acceptance, curve and choice can go together.
- Wizard: the tank volume is asked before the zones page.

## Unread
- The quick setup page, which entity selectors allow a climate, tests/card.mjs, the size of 32 rows with control.

Left: the rule in setting_rules.py, the strings and the card row are written out but not run; the translations need a reader; section 8 of PREP.md is open.
