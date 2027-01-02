INCOMPLETE
Live design review of R13-INPUT-RANKING at design/r13-input-ranking-wip 7cec675c63 (same files as d095a19c76). Prototype applied to b98e37619a and run; "read" marks what was only read. Blocking first.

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

## Questions the builder will ask on the first day
- Which copy does the card read: the entity's `gaps` or `setup_topology.sensor_gaps`? The entity can be renamed or switched off; the second cannot. Publish the rows once, the entity keeps count and `top_slot`.
- Does "recommended" leave `heat_pump_online_entity`'s text? The brief says the typed word goes; "Open" says that field keeps its text.
