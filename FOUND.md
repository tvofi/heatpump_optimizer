INCOMPLETE
Live design review of R13-INPUT-RANKING, at the note as handed in, design/r13-input-ranking 9d9f026184. Prototype applied to b98e37619a and run; "read" marks what was only read. Points 1 to 9 are as first sent; 10 to 14 and "Small" came later. Blocking first. Line numbers are those of design.md. The patch also applies to the settings table at 9f84a6059e.

## 1. Blocking: the first setup tells every home something false about the power meter, and its own last page says the opposite
The sensors page prints `offered(keys)`, which takes a key's FIRST row, so the meter stands second of seven: "How fast the house loses heat is not learned." (most). That row is true only where `learner_unmetered` answers: a switch AND a set-point, or a pump declared on/off. Neither is asked anywhere in the first setup, and no prefill role sets one: no home can be in that row there.
Run: `missing()` for a first setup with nothing, with a switch, with switch and hot water gives the meter LAST, little: "The pump's efficiency is not learned, and no saving can be measured."
One setup, two pages, second against last: the fault this group removes. Question 2 to the owner rests on it ("pumps that learn nothing without it get it asked at once").
Smallest change: drop `offered`; the page asks `missing(self._data)` over its own keys, so the meter's rows are judged by what the home has said so far. A row whose gate needs an answer the page does not have yet (hot water, two floors, a store) is shown with its condition in the words. Also right for Reconfigure, where the home IS known and the page today would list sensors it already has.
Test: for every end state the first setup can reach, a key on both pages has the same sentence on both.

## 2. Blocking: a pump with switch and set-point that publishes its frequency but not its power gets worse advice than today
Run: switch + set-point -> `unmetered_power`; + `compressor_freq_sensor` -> learns; + "modulating" -> learns. Today `feedback_gaps` names the frequency sensor beside the meter for that home (run: power, energy, frequency, flow). The note deletes that and ranks the meter alone: the person is sent to buy a meter for a reading the pump already gives. Your `power~` runs say what the other way is worth: 336 and 524 left of 26,523 and 11,221.
Smallest change: a row for `compressor_freq_sensor` with the meter's first gate, beside it, both sentences saying either one is enough. Then "adding any one sensor removes its own row and moves no other" is false there; say so.

## 3. Blocking: "a feature you switched on cannot work without it" has no place in the order, and four neighbours need one
- Wood furnace without a throttling valve: run, the buffer probe is gone from the list (today it is there). The field's own text on the same page: "without it a fire earns no credit in the plan"; `_update_external_heat_detection` reads it to see a fire.
- Fuse guard with a fuse, no house meter: run, no row. Read: `_baseline_house_load` answers 0 kW, so `fuse_caps` gives the pump the whole fuse. A tripped fuse, not a bill.
- Peak tariff: a row, but seventh, "some".
- design/r13-hybrid-source-wip line 131 counts on it: "with the option on the tank sensor ranks with the sensors a feature cannot work without."
Smallest change: one more word for `gain`, `needed`, in front of `most`: gate = the feature is on and its sensor is missing. Rows: house meter (peak tariff or fuse guard: "The plan does not see what the rest of the house draws."), buffer probe (wood), later hybrid's tank probe and backup heater. It needs no measurement, it is what the switch promises, and it is the one place a later group adds its row.

## 4. Zone groups: a home with zones gets an untrue row and no true one
Run, three zone groups: with a thermometer in every zone and no indoor sensor the list begins "Indoor temperature: The plan cannot see whether the house is warm or cold."; with no thermometer in any zone it does not name one. `read_groups` gives None for every group after the first without its own sensor, which is the state your `lower` column measured (289 to 3,200).
Zone groups get their form in this round, so `Input.key` as one settings key will not hold: a zone's thermometer lives inside `zone_groups`, is no slot, and the card's button cannot open it. Decide the shape now: a row whose key is the zone editor's field with the zone's name in its label, and the indoor row's gate asks the first group's own sensor too.

## 5. The list leaves out that nothing steers the pump
"Nothing on this page is required", and the heat pump switch on the same page is in no list. Without any way to steer, every sensor is worth nothing. Do not add a gate of your own: R13-HELP-PAGE's `help_page.paths` owns that fact and R13-FIRST-HOUR prints it. On the sensors page: one sentence above the list ("Without a switch the plan is only shown").

## 6. Work moves onto the event loop
The note compares 0.7 ms with 3.1 ms, but the old ranking ran off the loop and the new one runs on it, at every state write, several times. Run on one server, CPU ms: entity 0.05 -> 2.3 (`native_value` 0.88 + attributes 1.42), `describe_setup` 0.78 -> 2.22 and both plan sensors call it. Each list builds `ThermalParameters` two times.
The list depends on the settings alone, as the note says: work it out once when the home is loaded, from the parameters the coordinator already holds (`missing(config, params)`), and let every surface read that one result. Simpler too: entity, overview and card cannot differ.

## 7. The last page is built twice
design/r13-first-hour-wip takes `best_first` out of `render_text_summary` again and prints it as a placeholder on both pages, and adds `first_steps` ("the first three `missing` would name if the house had none of them"). Do the placeholder here, so nothing is built to be torn out, and give `missing` the switch `first_steps` needs (gates without the "already there" test), or it will copy the loop.

## 8. Gain and basis reach no person
The brief asks for "whether that is measured or estimated". In the prototype neither is printed on any page; only the payload has them, as English codes, and the note does not say what the card shows or where the six languages of these words live. "Measured" will also be read as measured in my house. The order is printed as strict ("first to last") while the note says the four in "some" change places. Short headings (Needed / Helps most / Helps / Helps a little) say exactly what was measured and carry `gain`; `basis` can then be one sentence under the list.

## 9. The star: a sibling page is missed
`zone_flow.py` 221, 227, 228 (emitter, area, heat loss of a zone) and 133 are `vol.Required` with a default: starred though they hold a value. Its name field (215) is empty and required, so "only the forecast and the price source keep the star" is not the whole list. Name both, and let the test walk every form, the zone editor too.

## 10. New: "no saving can be measured" is untrue where the efficiency is measured already
Run: a home with a switch and the pump's own efficiency (COP) sensor, and one with a heat counter and an electricity counter, still get "The pump's efficiency is not learned, and no saving can be measured." for the missing power meter. `InstallCapability.cop_measured(False)` already answers this for both. Smallest change: where it is true the sentence loses its first half, and the row goes if nothing true is left. Not followed: whether a saving can be measured there without a meter.

## 11. New: "Optional." is a larger job than the note says
Counted over every row of the settings table at b98e37619a: 120 rows start empty, and 88 of them have no text that begins with "Optional" (line 38 says 42 of 72). Test 3 as written ("every empty-by-default text") takes all 120. Say which rows the rule is for, or the builder of commit (3) meets twice the texts, in six languages.

## 12. New: the typed "recommended" has no end
The brief says it goes. Line 14 counts three field texts with it among today's answers that disagree; line 44 deletes none of them, and line 75 keeps the one for online. Say in commit (3) that all three go, or which one stays and why.

## 13. New: another group plans on the lines this one deletes
design/r13-all-well-wip line 88 pays for its new lines in `sensor.py` by moving the sensor-gap helpers to `topology.py`, "beside `rank_sensor_gaps`". Both are deleted here, and "Hot files" (line 68) does not name R13-ALL-WELL. Say which lands first. If this group does, the room in `sensor.py` is already there.

## 14. New: the floor return sensor is in "some", and your own runs say it is worth next to nothing
Lines 33 and 74: with half the error -28 to 117 a month, with the whole error -83 to 2,331. A row that changes sign asks people to buy a sensor and strap it to a pipe for nothing, and the same field is the one where the pump's own return sensor makes the plan stop heating. "Stands last of some" does not tell anyone that. The meter of a pump that learns anyway, which the note calls `little`, does not change sign: run with and without on one server +360 in the mild home and +497 in the one-zone home with the crossed error, beside your +336 and +524. Smallest change: `little`, after the meter, in INPUTS and in line 33's "the next four".

## Small
- "Extra a month" is three simulated days times ten. Say so beside the table.
- The floor return row brings people to a field whose own text warns that the pump's return sensor there makes the plan stop heating. Let the row say "the floor loop's own return, not the pump's".
- Question 2 to the owner, after point 1: for every home the first setup can make, the meter is the last row, "little". Ask it on that ground, or leave the meter in Options, where the list puts it first once a set-point is added.

## Questions the builder will ask on the first day
- Which copy does the card read: the entity's `gaps` or `setup_topology.sensor_gaps`? The entity can be renamed or switched off; the second cannot. Publish the rows once, the entity keeps count and `top_slot`.
