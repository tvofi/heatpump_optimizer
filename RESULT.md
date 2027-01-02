INCOMPLETE
# R13-REPLAY-HOME, read from the side of the home

Head 08c11494b81cf482f8b8258b740f578d51ec0f3c, base 4989674191b5. F1 to F11 of the first review are not repeated. Proven means a probe ran at the head; by reading means the lines were followed and nothing ran. Findings 1, 2 and 4 were sent to the builder at 01:47Z.

## Findings, by weight

1. BLOCKING, proven. The range and the step of an entity never reach the download: the untouched half of D15-s3-03 (#5421), same cause, same cure. On origin/main too.
   Who: a home whose tank or space set-point has limits of its own or moves in steps other than 1.0 (number, water heater or climate), and a home that steers the compressor through a frequency number.
   Cause: Home Assistant records none of these attributes. number/entity.py:81 leaves out min, max and step; climate/entity.py:77 and water_heater/entity.py:56 leave out min_temp, max_temp and target_temp_step. Read in 2026.12.4, the same in 2025.6.
   Where: replay_doc.with_options puts back the options of a select and nothing else; replay_doc.py:76 ATTRIBUTE_KEYS has no step, min_temp, max_temp or target_temp_step; debugger.replay_document near line 703 asks the live entity for options only; tools/replay/export.py takes options only from the registry.
   What happens: inputs.setpoint_step (693-705) answers its default 1.0 and inputs._own_range (680) answers no range. Measured on a hot-water set-point with range 35 to 60 and step 0.5: 47.3 is written as 47.5 at home and as 47.0 in the replay. The compressor frequency number (20 to 120, step 0.5), the space set-point and its limits lose the same two answers. The download does not say so: withheld names one select and none of these entities.
   By reading: freq_control.py:178 takes its range from the same attributes and the learned frequency map is keyed by the tenth of that range, so a learned entry can stand for another frequency in a replay.
   No test can show it: no replay fixture and none of the 12 houses in dev/audit/config/bundles.json holds one of these attributes, and the recorder stub hands back whatever attributes the test gave it. Not measured: the difference over a whole replayed plan.
   Should: take the declared numbers (min, max, step, min_temp, max_temp, target_temp_step) from the live entity beside its options, add the four missing keys to ATTRIBUTE_KEYS and ATTRIBUTE_SHAPES, take the same from the capabilities of the registry in export.py, and name in withheld what is still missing. The test needs a recorder stub that drops what Home Assistant drops.
2. BLOCKING against a promise of the change (ADR-R13-015: a check that did nothing is red), proven. The new check of booked energy passes when it compared nothing.
   Who: a home that leaves its power meter out of the recorder, and each group of this round that takes the replay as its proof.
   Where: tests/replay.py booked_offenders. With no span to compare both sums are 0.0, so there is no offender; tools/replay/debug_replay.py prints booked=0 and passes it.
   Measured: fixture synthetic-dhw-only.json, 3 hours, 6 cycles, the 289 rows of the meter removed: exit 0, booked=0, smoke_verdict=pass, and no line names the meter. Null control with the rows whole: the same output, word for word.
   By reading, the same silence after a reload or a restart (kept_apart gives an empty list) and for the cost of a home with solar (taken out of the comparison). release_speed.judge has the same shape: two counts of work that are zero in every arm count as equal; there the counts are printed.
   Should: count the spans judged and print the count; print not judged and the reason when there is none; fail when the home maps a meter and no span was judged.
3. Proven for the document, by search for the tools. An input without a recorded row is named nowhere.
   Who: a home that excludes a sensor from the recorder; by reasoning also one that keeps fewer days than the window of 7 days.
   What happens: the document holds the mapped power sensor with an empty list, withheld does not name it, and neither tools/replay nor tests/replay.py says so. The replay runs on without that input.
   Should: each mapped input without a row is named, in withheld or in the first lines of the replay.
4. Proven for the function that cuts the series, on origin/main too. Price rows that spell their time startsAt are lost.
   Probe: four rows with startsAt leave replay_doc._series (593-608) as an empty list; the same rows with starts_at or start leave it whole. The product reads the time of all three (price_model.py:888). By reading, unread names no shortened series, so the home is replayed without its prices and nothing says so.
   Should: the spelling joins SERIES_TIME_KEYS (replay_doc.py:93), and a series that lost rows is named.
5. Proven for the table, by reading for the rest. assumed_state is not on ATTRIBUTE_KEYS and is not named as left out.
   Who: a home whose mode entity only repeats what was sent to it. At home it is no evidence that hot water ran (inputs.py:615, duty_ledger.py:72-87, asked at duty_switch.py:953 and pump_arbiter.py:1672); in the replay the mark is gone and the same entity is evidence. Should: the mark joins ATTRIBUTE_KEYS as a yes or no.
6. Note, proven against the base of the branch. v12.0.0 holds the same lines. Going back to the release before in the middle of a collection loses rows.
   store_schema.py gives a stored row the new field cycle, and the older _repair (debugger.py:211-233) refuses a whole row that holds a field it does not know. Probe: the older code takes back a row without cycle and drops the same row with it; the head takes both. Who: a home that updates during its seven days and then returns to the release before; each row written in between is gone. Should: be said in the release notes, or the new figure stands outside the row.

## Suspected, not settled

- bundles.json now lists frost_hold, frost_hold_below_c and vvc_lead_minutes as unread for the house issue-r12-circ-tank-stop, which does map the switch of its pump. That waives the proof that these settings reached the solve. Whether a replayed day can reach them was not checked.

## Findings and carries of the roster at this head

What closes each, from the code read. Whether a test fails without the cure was looked at, by reading, for #5415 and #5341 only.
- Collection: #5320 _owed and _due; #5266 _parsed; #5335 the try around the record; #5413 the cycle of each row; #5420 async_reported and the live states; #5421 with_options, for options only (finding 1); #5428 STRUCTURED and withheld; #5429 replay-present and stores-in-domain.
- Replay: #5470 deliver and booked (finding 2); #5471 and #5472 Loop and spawned; #5345 the zone of the home in run_fixture; #5376 fetched_prices and issued_prices; #5382 id_map and seed_documents; #5344 _shift_times; #5411 frozen_offenders; #5414 reading_c; #5476 inv_unit with the currency.
- Tools: #5415 regret_oracle.py uses the one reader, the meter in its own unit, no reading instead of zero; its arms for watts, for a price that is not recorded and for the wrapped download answer differently on the old code. #5341 install_replay.py proves the entry as its migration left it, names each row it did not run and then fails; its three new arms answer differently on the old code. #5430 release_speed.py counts the steps of the hot-water planner beside the evaluations. #5206 card_drift.mjs throws where a state lacks the part it is named for (the first half of the diff read). #5381 r10_scores_envelope.py uses the same reader; tree_grade itself was not read.
- #3758: its three cases in the tools are closed in the code (an empty replay is refused, observe_bias is called, a replay without a cycle fails); its cases in the product stay open.
- M9-3: open. regret_oracle.read_bundle still gives no real cost for an install whose energy store began before the window; the metered cost beside it is what was repaired.
- E13-BUNDLE: open, it needs one local run on a real download.

## Followed and found right, by reading

- Booked energy has no part that the meter does not show (coordinator._accumulate_energy, 7247-7308), so the new check does not fail a sound home through the heater or the energy counter.
- _reported holds against the row the recorder stamps with the start of the window, and the live state is used for the newest row only. mapped_entities goes into nested zone lists. The entry is migrated before set-up, the replay runs in the time zone of the home, and ids are matched through the two configurations.
- _due and _owed: a self-test cut off by a restart, a fixed mode, and a collection finished under v12.0.0 without self-tests. Rows of the older release each count as one cycle at all four counting places, and rows-match falls back to the cycles for an older bundle.

The eight homes. With a probe: a half-degree set-point and hot water only (finding 1), a recorder without the meter (findings 2 and 3). By reading: a learned frequency number (finding 1). A mode select with digits in its words (Auto 2, DHW 55): the rule for text refuses each such word (probed) and unread names the entity in withheld (by reading). Going back a release: finding 6. Begun, not finished: two zones in Fahrenheit, solar, an update from v12.0.0 in the middle of a week.

Left: see in tests/debug_collect.py which test fails without each cure; finish the last three homes; the second half of card_drift.mjs (#5206) and tree_grade (#5381); compare README.md, docs/configuration.md, docs/architecture.md and docs/dashboard-card.md, which the branch leaves unchanged, with the new download.
