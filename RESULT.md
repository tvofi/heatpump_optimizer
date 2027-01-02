Fix review: request-changes 93e0b45e0f0df41e0b78bce9fc550e5d98f69b25

R13-SEAM-ENTITIES, final review. One false sentence in the README blocks (contract step 19); no fault found in code. Repaired there alone, the next reading is its delta.

## Blocking
1. contract: docs-false README.md:507. "An entity that is off because its input is missing is turned on when you add the input in Options" does not hold for nine of the twenty the next lines name as off for that reason.
   - House: set up bare, then a power meter, house meter, frequency sensor, capacity tariff, fuse, solar panels and a fixed price added in Options; real core 2026.12.0. Still off after the settled set-up: Measured Power, Compressor Starts, Compressor Frequency Advisor, Cost Monthly Peak Power, Cost Power Headroom, Solar Surplus Forecast, Cost Contract Comparison. With a wood furnace added: Wood-Burn Night Advisor and Wood Cheaper Than Heat Pump too.
   - Lines: these gates carry no `configured` mark (sensor.py `_MEASURED_POWER`, `_evidence`, `payload_gate`; entity.py `WOOD_FURNACE`), and `enable_opened` asks only marked ones. Main leaves the same nine off: only the sentence is new, the behaviour is no loss.
   - Repair: say it of the entities whose table row reads "disabled by default unless" or "until" its input is set, and of the hot-water ones; the rest are enabled by hand. The body's "An input added later turns its sensors on" needs the same limit.
   Carry: R13-SEAM-ENTITIES

## Notes (none blocks)
2. test gap: with PLAN_IN_FORCE taken from Wood Cheaper Than Heat Pump (binary_sensor.py `_gates`) the group's 19 checks, entities.py and wood_advisor.py stay green; the entity would then read "off" on an old plan, not unavailable. Add it beside the two named in the #5141 check. Carry: R13-SEAM-ENTITIES
3. test gap: the setpoint advisor's own gate (no recommendation yet) can be dropped and the group's section and entities.py stay green. Older than this branch. Carry: R13-SEAM-ENTITIES
4. Heat curve with a state topic alone: sensor and, new here, thermostat read 0.0 before the first report. Disclosed by the builder; main's sensor does it too. Carry: R13-SEAM-READINGS
5. The further set-up after an input is added writes the heat curve once more (0, then the plan's -3; main only -3). Carry: dismissed: every reload of the entry does so
6. tests/wood_advisor.py:8 and tests/card.mjs:13256 name classes that are gone. Carry: R13-SEAM-ENTITIES
7. With an old plan the card's plan page still explains how to drag slots on a chart that is not drawn. "Apply this plan" sends nothing then and says so (read in the code). Carry: R13-CARD-HELPERS

## Measured, main 33fe6194ce against the head, real core
- 13 kinds of house, most of them not run before: cooling, heating by mode entity, three zone groups, groups with a valve and no hot water, combi store with a wood tank, combi and groups and two floors without a tank thermometer, two slabs without hot water, one-zone valve, two floors, state topic alone. 12 situations each. Entity id, unique id, name, unit, device class, state class, category, default, options: no difference. Commands: the same. Stores: byte-identical but the device and entity registries, which differ between two runs of main as well.
- Plan in force: only the two new attributes of Last Optimization, "no schedule" for "0 heating periods", note 4, and a hidden attribute of an unavailable sensor. Main against itself: solve times only.
- v12.0.0, then the head twice, then v12.0.0 again, six houses: nothing lost, renamed or reset; states back in v12.0.0 as after main. With inputs added before the update 56 entities on become 73, the same set as a new install; main 56.
- Statistics: unit, state class and unique id unchanged, so the series go on, with gaps while unavailable. Largest recorded attributes 2,950 bytes of 16,384.
- The six places that stated a step no longer run (Auto, solves failing 3 h): main 19.0, 0.0 kW, off, idle, active_now false; here unavailable, and null on thermostat, plan sensors and Measured Power. All six confirmed.
- Finders' harnesses: stale_plan 576 to 0 of 960, control 0; cop_outdoor 24 to 0, controls 0; r13_entity_gate 9 and 7 to 0 and 0, with --null 0 and 0 here. m4_defaults and m5_matrix stay 9 and 9: they keep their own registry, as the builder says. special and reach ran past my time limit: not read.
- Own mutants, 16: 13 fail the group's section, one (#5129) fails features_actuation.py, two survive (notes 2, 3). golden.py is red at the unchanged head in this box, so it judged none of them.
- Card: all checks pass; 2 states moved, both claimed. Drawn from the real states of three houses, and seen in Chromium: old-plan face and valve row narrow and light, plan page wide and dark. Six languages hold both new lines.
- Earlier readings: every finding repaired, or named above. Budgets only fall; VERSION untouched; merges with main without conflict. The red history was not read here.

Does it change what a home has or does: yes. New: sensors that turn on with their input, reasons on Input Problem, a card row for the valve. Gone: old-plan values, and "active" on the second heat source. The release note says so.
Docs: when sensors turn on, go unavailable, what reads "no plan" | turned on, disabled by default, unavailable, stale, no plan | README.md:507
Decided in the owner's place: the two Plan sensors may stay available in Off, against ADR-R13-011, since the card's setup page and schedule editor live on them. The thermostat without a thermometer stays unavailable, as today.
