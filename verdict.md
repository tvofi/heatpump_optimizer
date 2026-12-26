Design review: revise dc81cf69e30fe211aca53db90ac7f6e67d730827 class-open: five supported set-ups draw a false question or miss from the matrix, and a raised question cannot be cleared by the repair it asks for

The shape is right: one pure judge, one history reader, removal last and in the same release, nothing written, plans untouched. The points below are in the rules' evidence conditions, the life of a finding and the matrix. None needs a new module or a larger group.

**How measured.** The note's own `spike/setup_check.py` and `spike/rows.py`, unchanged, ten houses per line, right entries, only the evidence altered as stated. So these are synthetic figures, with the note's own limits. The other statements were read in the code at the head, whose parent is main fa4cebec. No test suite was run.

| probe (right entries) | wrongly questioned | control |
|---|---|---|
| hot water, no tank sensor, no duty signal, summer | 3 of 10 (`order`, loop pair) | winter 0 of 10 |
| the same, outdoors 6 K warmer | 9 of 10 (`order`, indoor/outdoor) | winter 0 of 10 |
| pump cools, no mode entity, `may_cool` as the spike's reader sets it | 8 of 10 (`order`, pump pair) | `may_cool` set by hand 0 of 10 |
| both heaters on the meter, only the hot-water one has a signal | 8 of 10 (`power`) | both signalled 0 of 10 |
| buffer or valve, radiators on the loop, `floor_heating` true | 6 of 20 (`level`) | note's radiator rows 0 of 20 |
| on/off pump, valve, floor; draw 1.5 %/K lower below 55 °C supply | 7 of 10 (`part_power`) | constant draw 0 of 10, 1 %/K 0 of 10 |
| the same at 2 %/K, floor / radiators | 8 of 10 / 4 of 10 | as above |

## Revise points

1. **`class-open`: hot water without a tank sensor.** design.md section 1, `order`; `spike/setup_check.py:90`. "Duty not known" is asked only when a hot-water *sensor* is mapped. That sensor is optional (`strings.json`, `dhw_temp_entity`: "Optional but recommended"), and hot water has its own setting. A pump making hot water on a hot day is then read as heating rooms. Fix: key the condition on hot water being enabled, as the plant parameters say, not on the sensor. Add the matrix row, summer included.
   Carry: R12-OWNER-ASSISTANT-GUIDE

2. **`class-open`: cooling without a mode entity.** design.md section 1 says `order` is `unchecked` "where the pump can cool and its mode is unknown". Nothing entered tells that. `no_cooling_circuit` is offered only when a mode entity is mapped (`config_flow.py:1664`), and the spike's reader sets `may_cool` false without one. The matrix row "cooling, no mode" passes only because `rows.py` sets `may_cool` by hand. Fix: name the fact the reader uses. Simplest: with no mode or duty reading, `order` on water pairs is judged only where evidence shows heating (for example outdoor well under indoor), otherwise `unchecked`. Drive the row through the reader's rule.
   Carry: R12-OWNER-ASSISTANT-GUIDE

3. **`class-open`: one heater signal of two.** design.md section 1, "Without a heater signal or a 'no'". There are two slots, the space backup heater and the tank booster. The spike's reader accepts either as the whole answer, so the other heater counts as compressor draw. Fix: say what counts as knowing. The user's one answer must cover any heater without a signal. Add the row "one of two signalled".
   Carry: R12-OWNER-ASSISTANT-GUIDE

4. **`class-open`: which emitter the loop has.** design.md section 1, `level`, "floor heating only". The spike takes *any* zone's emitter and defaults both to floor. The product defaults the upper floor to radiators, ignores the upper answer in a one-zone house, and describes the slot as the lower floor's loop, "on a lower floor heated by radiators, in the radiator loop" (`strings.json`). A one-zone radiator house, or radiators below and floor heating above, is therefore judged by the floor limit: today's fault, kept. Fix: read the emitter of the loop the sensor sits in, by the product's own defaults. Add rows for one zone and for both mixed two-zone houses; the matrix has no mixed house.
   Carry: R12-OWNER-ASSISTANT-GUIDE

5. **`architecture-unsound`: a question cannot be cleared by the repair it asks for.** design.md section 1, Speech: "`question` sets it, `fits` clears it, `unchecked` leaves it", persistent. Run on the spike:
   - `same_sensor` raised; the user answers "no valve between", which is one of the two causes the question must name. The verdict becomes `unchecked`, so the repair stays.
   - The user empties the wrong slot. There is no verdict for that pair any more, so the repair stays.
   - `part_power` has no `fits` at all, only `question` or `unchecked`. After the user enters "modulating" it has no verdict either. It can never clear.

   Fix: one general rule, not one per check. A finding is tied to the entries it was judged on; when those entries change or go, it is cleared and judged afresh. `unchecked` keeps it only while the entries are the same. Add a test for each of the three.
   Carry: R12-OWNER-ASSISTANT-GUIDE

6. **`architecture-unsound`: the part-power limits have no physical reason.** design.md section 1, `power`, gives "input's test" as the reason. A fixed-speed compressor draws less at a lower supply temperature, so a right "on/off" pump on floor heating sits under 0.75 of its highest draw. The input's and the note's plants both draw a constant power, so neither could show this. Fix: drop this half, as rule 6 was dropped, or judge steps at like supply temperature and add a plant row whose draw follows temperature. Recommended: drop it. It is also the half that can never clear.
   Carry: R12-OWNER-ASSISTANT-GUIDE

7. **`class-open`: temperature slots without a word.** The input asks one question "for every temperature slot". The note judges eight. `house_return_temp_entity` is the true partner of the loop supply sensor, yet it is judged by no rule and named nowhere; `order` pairs the loop supply with the floor-loop return only. The lower-floor thermometer, the valve outlet, the cold-water inlet and the tank-room sensor are not named either; "room thermometers" and "the wood tank's own two sensors" do not cover them all. Fix: a list of every temperature slot in `const.py`, each with its rule or its reason for silence. The house return belongs in `order` and `hot_water_answer` as one more table row each.
   Carry: R12-OWNER-ASSISTANT-GUIDE

8. **`harness`: wrong entries the input measured are missing from the matrix without a word.** They are: pump supply as loop supply, loop supply and return exchanged, the pump's pair exchanged with the loop's pair, pump supply or return as buffer tank. The input found them only in part (18 of 60 up to 60 of 60). With its rule 6 dropped, the last two matter most, since that rule judged tank sensors. "No wrong entry of the 596 was lost" speaks only of the eight kinds tried. Fix: add these columns, with and without rule 6.
   Carry: R12-OWNER-ASSISTANT-GUIDE

9. **`harness`: the list of rules and constants is incomplete, and one statement is wrong.** The owner's order asks for each with its reason and what happens without it. Missing from the note: running means more than half the entered lowest power, at least 0.2 kW; the 99th percentile; and the 1.2 and 0.75 bounds, if point 6 keeps them. "Only the newest 20 hours or 12 starts are read" does not hold for `power`, which reads the newest 240 running hours (`spike/setup_check.py:163`). A repaired meter is therefore judged on old draws for up to the ten days read, not five.
   Carry: R12-OWNER-ASSISTANT-GUIDE

## tvofi's rule on the assistant, and privacy

- **Mechanical first: holds for part 1 and for what part 2 would build.** Wrong roles, explanations, ranking and figures are all mechanical. What is left for the model is reading the user's free text and seeing that it contradicts the entries, which no form can do.
- **Sensor in the wrong role:** the note has no section of that name; its rules are those of the input's section. The owner's own example, the pump's return entered as the floor loop's return, is found in 10 of 10 houses with a buffer or valve and floor heating, 8 to 9 of 10 with radiators, and in none without the pump's mode. Direct piping is rightly silent.
- **Privacy: holds.** Part 1 stays in the house, and its verdicts in the debug report carry roles, not sensor names. Part 2 sends a sensor name only inside the exact text the user has seen and agreed to, each time; no series, no place. The set-up path that stays today shows the prompt without the user's notes filled in (`assistant_flow.py`, `async_step_assistant_setup_ai_task`), so it does not meet that yet. Part 2 must change it before adding anything.

## Decisions, not revise points

- **decision: owner.** The first set-up's pre-filling asks a model for the same 11 answers the form asks for. By the rule of 25 December it goes, and the note removes it only "when part 2 is built", which may never happen. The confirmed removal names only the tuning button. Recommended: remove it in 1c too, and let part 2 start from nothing. Part 0, the 200-character fault, would then have no path left to repair until part 2.
  Carry: R12-OWNER-ASSISTANT-GUIDE
- **decision: orchestrator.** The zone proposals that R12-NZONE-CONFIG-FLOW adds to the tuning path. I agree with the note: that group drops this half.
  Carry: R12-OWNER-ASSISTANT-GUIDE

## Notes for the fixer

- **Order with sensor offsets.** With offsets up to 1.5 °C, mild weather draws a false loop-pair question in 1 of 10 houses, with a buffer and with a valve; so does summer with a valve. The note ran offsets in winter only. "Zero is physics" holds for the water, not for two sensors. Ask only when the median is below zero by more than the sensors can differ, and add the rows.
  Carry: R12-OWNER-ASSISTANT-GUIDE
- **Reading ten days at once.** Every state of up to thirteen sensors is loaded after each start and each time the page opens. A meter reporting every second gives about 860,000 states. Read a day at a time and reduce it to the 15-minute grid before the next. Record peak memory for such a meter.
  Carry: R12-OWNER-ASSISTANT-GUIDE
- **Several repairs for one mistake.** One misplaced sensor can fail `level` and `hot_water_answer` together. Show one repair per sensor, with the reasons listed.
  Carry: R12-OWNER-ASSISTANT-GUIDE
- **Removal list.** It leaves out `const.py` (the two service names), `tests/entities.py` and a comment in `tests/ha_contract.py`, which all name the removed services.
  Carry: R12-OWNER-ASSISTANT-GUIDE
- **Previews.** The card loses a section, so render the card as well as the options page, light and dark, desktop and mobile.
  Carry: R12-OWNER-ASSISTANT-GUIDE
- **Architecture score.** The wired-in spike reads dS -0.0006, not admissible. Part 1a has to pay that before its handoff, as the note says.
  Carry: R12-OWNER-ASSISTANT-GUIDE

## Checked and in order

- **Owner:** the note's claims about `slab_seed`, `process_plant.buffer_presence`, the shared-draw exclusion and `issues.set_issue` match the code. No other design ref from 24 December on claims a set-up check, the new setting or the gap advisor.
- **Null control:** no solver, plan input or plant file changes, so the before-and-after cost per row does not apply; byte-identical plans are the right control.
- **Size:** three pull requests, L.

Seat tokens: not reported by the harness for this seat.
