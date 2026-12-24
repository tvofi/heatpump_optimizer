Fix review: blocked 554e1989a404fdf810826d8fe07c01b9a665dadb product-tradeoff-regression: the what-if panel stops working, or changes the day window unasked, for an installation that stores a value the services no longer take

pending-ci: gate

Read as one commit on batch C 18316ac1. The three parts of the group do what they claim (below). One thing blocks: the services now refuse numbers they used to accept and store, and the card still sends the stored number back, also when the user has not touched it.

## What blocks: the card and values already stored

Measured by running the card's own `run()` and `onSaveSchedule()` in the `tests/card.mjs` harness, then putting each captured call through the service schemas of this head and of 18316ac1. An ordinary entry passes at both (`ev/card_calls.txt`). What the integration does with each stored value was read by running it at this head, at 18316ac1 and on main; all three agree (`ev/stored_values.txt`).

| stored value (accepted by the older services) | what the integration uses | what-if at this head | save at this head | at 18316ac1 |
|---|---|---|---|---|
| silent power fraction 0.4 | **0.6**: the ceiling on a 5 kW pump is 3.0 kW at 0.4 and at 0.6 alike | refused | refused with no silent row on the page; with one, the test page sends 0.4 too, a real browser's slider should send 0.6 | works |
| day comfort temperature 14 °C | **14**, as stored, in every day hour | refused | refused | works |
| day end hour 0 | **0**, as stored: no hour of the day gets the day temperature, and the band check reports `day_window_empty` | refused | **stores 24**, unasked | the what-if works, and the save sends 0 back |

The last row is the worst. With a day that starts at 7, saving any other change in the panel moves the plan from 0 to 17 hours at the day temperature, and the page shows 00:00 for 0 and for 24 alike, so nothing tells the user.

**Which value counts.** What the running integration uses. So the three are not alike, and clamping all of them in the card would be wrong:

- **The fraction:** 0.6 is what already runs, and the service's old help text said that a lower value is raised to 0.6. Showing and sending 0.6 changes nothing for the user. Best published that way by the integration, so that the card needs no rule of its own.
- **Comfort 14 and day end 0:** the integration uses these as stored. The card must not raise them. It should leave out of the call a field the user has not changed. Both services already keep the stored value of a field that is absent, and the comment above the what-if schema says that the card sends only what the user moves. `target_temp` and `target_temperature`, which follow the comfort slider, are left out with it.
- **00:00 to hour 24:** right when the user picks 00:00 in the field, wrong for a stored 0 nobody touched. Do the change on that field's own edit, and show a stored 0 as what it is, an empty day period, not as the end of the day.

Wanted beside it, in `tests/card.mjs`: for each stored value, the what-if and the save of another change pass the schema of the service, and the stored value is the same afterwards; the control is an ordinary entry. `ev/insert.mjs` and `ev/judge.py` are a start.

The narrower ranges themselves are not the objection: finding D7-s3-03 and ADR-R12-042 ask that a service and the options page refuse the same values.

## Checked and in order

- **D7-s3-02.** The offset the parameters load with against the one a refresh puts in its place, five plants: 3 of 5 differ at 18316ac1 and on main (5 against 10 K), 0 of 5 here. An active combi store keeps 5 K.
- **P4.** The exact, the smooth and the batch peak charge over 400 random tariffs, disabled ones included, are bit for bit the same as at 18316ac1.
- **D7-s3-03.** Every shared number field of the four schemas reads the options table, and the new check compares schema, form and options page for at least 40 fields, with a drifted copy as its control. `buffer_cooling_rate` and the wood price have no options range to read, and the test names them.
- The what-if's hour 24 for a picked 00:00 is right: hour 0 as an end was refused by the band check.
- The structure budget `duplication_copies` goes down; nothing is raised.

## Still owed

- **The stress row** is answered in the body: `light_new/winter` reads 56.4x against 55.0x at this head, and in six alternating pairs the base alone reads 44 to 62x, with a median solve of 1.54 s on the base and 1.59 s here. That scenario has no peak tariff, so P4 bills nothing in it. It is the base's to answer, and no blocker here. I read these figures and did not rerun them.
- **Three more scripts** are red at this head and at 18316ac1 by the same checks, says the body: `tests/features.py`, `tests/entities.py` (8 checks) and `tests/harness_headers.py`. They belong to batch C. I did not rerun them.
- **Not finished by me, for the cloud test:** `tests/features_surface.py`, `tests/features_model.py`, `tests/class_ratchet.py`. I stopped them before they had a result.
- **Not run by me:** `tests/entities.py`, `tests/features.py`, `tests/stress.py`, `tests/structure.py`, the rest of `tests/card.mjs` after its what-if part, the closures, the mutants.

## Notes

- The comment in the `apply_schedule` handler of `services.py` still says "the schema's 5-30 range". Carry: R12-MOVE-M3-DUPLICATION
- The body names the narrower ranges for automations. Its sentence "Values already stored are not touched" is not true of a stored day end of 0, which the card's next save turns into 24. Correct it with the repair. Carry: R12-MOVE-M3-DUPLICATION
- The body leaves two parts of D7-s1-07 unbuilt and asks for a ruling. decision: orchestrator. Carry: R12-MOVE-M3-DUPLICATION
