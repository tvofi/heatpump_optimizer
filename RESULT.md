PoC done

# Trial for R13-ONE-FACT-ONE-OWNER
Heads: main 33fe6194ce; settings table 62509fb9bc, work in progress; card helpers 4fca91e5d5, approved, and 013acfd5ac, work in progress; one fit 91cbcb5a3d; honest saving 13a949ad93; measures honest b8605d7d6b.
"Joined" is measures honest, one fit, honest saving (it contains the approved card helpers) and the settings table, merged by hand. Three test files kept one side of a conflict, so no suite was run on it.
Questions, dearest first: does the group's place in the plan stand (section 2); does any fact still differ, and what compares each (1 and 3); which repeated rows are one fact (5).

## 1. The card's running level is held to the wrong constant (card helpers, approved head)
Commit 49ea8306b1 moves the card's `RUNNING_KW` from 0.05 to 0.1, and `_CP_RULE` in tests/features_surface.py holds it to `MIN_RUNNING_DRAW_KW`. That constant is the line for the whole pump's draw. The card applies it to each channel's own draw (`runsFrom` on `space_power` or `dhw_power`). The program's line for a channel is `CHANNEL_ACTIVE_KW`, 0.05, on a step where the pump runs (`channel_heating_steps`, thermal_model.py).
running_level.py runs the card's own function and the program's on the same 64 one-step plans, 8 space draws by 8 hot-water draws from 0 to 1.5 kW:

| tree | heats, card shows nothing | card shows heat, none planned |
|---|---|---|
| main | 0 | 4 |
| card helpers 013acfd5ac, and joined | 20 | 0 |

The 20 are the steps where the pump runs and space heating's share is above 0.05 and at most 0.1 kW. The change cures main's 4 and opens these. In the 50 plans stored under tests/golden (share_count.py: 3864 steps, the pump runs in 1839) the new level hides 7 steps in 4 plans, all of them space heating, and cures 27 steps in 6 plans where main shows heat with the pump off. So the branch is better than main here and still not the program's rule. The finding it answers, D7-s3-03, is measured on ten steps with one power each, so its harness cannot see a step that two channels share. Counted before the published values are rounded. The builder has not been told.
Smallest change: show a channel's step where the published `heat_pump_on` is true and its own draw is above 0.05, and hold that number to `CHANNEL_ACTIVE_KW`. The plan's row step-counts-as-running names one owner, const.py at 0.05 kW; the tree has two lines for two questions, 0.1 in const.py and 0.05 in thermal_model.py. Wrong later once the card or `_CP_RULE` changes.

## 2. The group's score is already earned by the settings table
The plan credits this group +0.9773 from `literal_clone_copies`. With one fit and the settings table that is 97 copies down to 31. Counted with the corrected counter of R13-MEASURES-HONEST, copies/classes: main 90/34, measures honest 90/34, honest saving 90/34, one fit 77/28, settings table alone 25/10, joined 25/10. The 25 left only look alike (section 5), and the group's own rule forbids folding them.
Smallest change: move the credit to R13-SETTINGS-TABLE, set this group's to 0 and its size to S. The round's total does not suffer: log2(91/26) is 1.81 against the planned log2(98/32), 1.61. Wrong later if review takes those joins out of the settings branch.

## 3. No fact of this group differs today
D7-s3-01 (#5396) is cured and can close: its own harness (m8_card.mjs on handoff-wip/finder-r13-D7-s3, run with the variable PY naming an interpreter that has the test requirements) reads 2 of 19 at the finding's base 9b111749ab and 0 of 19 on main, card helpers and joined. one_fact_checks.py, with the same result on the joined tree and on the settings branch alone (main lacks a module it imports):

| fact | state |
|---|---|
| manual-plan-window | compared on main already |
| open-window-relief | compared, except the options page's copy of the setup text; check written |
| retry-five-minutes | two texts compared; three cooling texts were not, rows written |
| nine-solver-defaults | 13 fields, not nine: also step length, peak window, peak count, export price; check written |
| modes-and-channels | the forms, the names shown and the explaining text agree; check written. boost.py types again the two channel names that manual_plan.py owns |
| room-limit-32 | three texts agree; rows written |
| solar-gain-range | one text agrees; rows written |
| boost-hours (R13-TIMED-WISH) | the form's 15 and 480 minutes agree; check written |
| wood-price-min (R13-SETTINGS-TABLE) | differs on main (form 1 to 10000, action up to 10000 times the money scale). The settings branch cures the upper end; its form still starts at 0.01 where the action takes any price above 0 |
| zone-names-and-traces (R13-NZONE-PUBLISH) | still read by the card and written by nobody |

Every check finds a planted move: on both sides for the defaults, the modes and channels, the nine text numbers, the wood price and the compressor text, on one side for the rest. They hold for the heads above; a group that moves one side first turns its check red.
The text rows have the shape of `flow_number_pins()` in tests/doc_claims.py and are judged by that file's own function. The placeholders the plan asks for in strings.json are then not needed, and the group's edits come down to optimizer.py, boost.py and tests.
Translations: of 252 English texts with a number in digits, da, de, fi and nb differ in 1 and sv in 4, none of them a fact of this group (translated_numbers.py). I found no existing check of this; a rule with four named exceptions would hold it.
In no row of the plan: sensor.py 2971 to 2973 types the peak tariff's defaults 45.0, 60 and 3 again as fallbacks; equal today, check written. The docs repeat the 32 (configuration.md 293, 1339) and the solar range (configuration.md 1743, how-it-works.md 1529); they agree, check written. On main the form and the action also take different ranges for `buffer_cooling_rate`; the settings branch cures that.

## 4. First failing tests
No field of `OptimizationConfig` types a number a constant holds: red, 13 fields. boost.py reads the channel names from manual_plan.py: red, 2 names. The comparison of section 1: red on card helpers (20 steps) and on main (4). Every other check is green the day it is written, because nothing differs, so only a planted move proves it.

## 5. Repeated rows (lines in the joined tree)
Joined on the settings branch, one fact each by its diff: the Fahrenheit conversion, the temperature sensor and temperature number roles, the defrost bin counts, the weekdays, the empty totals, the elapsed time, the emitter and pair bounds in store_schema.py, the refusals the two fits share in sysid.py, the confirmation field in setup_page.py, and the comfort temperatures and day hours, one row each in setting_ranges.py. One name is loose there: `_EMITTER_TOTAL` also bounds `excess_max`, which is not a total.
Left, and only alike: thermal_model 396, 700, 752, 841, 844, 847 cache fields; setting_ranges 475, 477, 528 three different shares from 0 to 1; 411 and 502 a temperature and a displacement; 385 and 566 the idle and the away hot-water minimum, the closest call; store_schema 147 and 319 two limits of equal value; `__init__` 163 and store 384 a clock reading; coordinator 5673 and dhw_learning 832 today's date in two ledgers; emitter_learning 791 and 1029 an empty matrix; sysid 174 and 396 an open interval; zone_physics 657 and 658 slices.
A bare 0.05 kW in accuracy.py 391 and 682, freq_control.py 187 and room_source.py 688 is, by reading, not one fact: two guards on a ratio, a stopped compressor and a room's own heat source.

## 6. Traps
- Nothing in production sets `time_step_minutes`, so its typed 15.0 is what every solve uses. plan_step.py keeps its grid apart from this field on purpose, should the two ever differ. So only the field's default may read `PLAN_STEP_MINUTES`; the field stays.
- `PLAN_STEP_MINUTES` is an int and the field a float; joined as it is, a published 15.0 could become 15. Not measured.
- `buffer_cooling_rate` 0.0 against the constant's 6.0 is not a difference: 0.0 asks the model to work the rate out from the tank.
- The settings branch and one fit both rewrite the refusals in sysid.py, two conflicts. With one fit's side kept the count is still 25.
- The second script of D7-s3-01, m8_ranges.py on the finder's branch, reads `config_flow.option_range`. The settings table moves that function to setting_ranges.py and the script stops with an AttributeError there; it runs once pointed at the new home.
- Only the closing text groups and R12-CLASS-CLOSE-PRODUCT wait for this group, so it holds up no product work.
Left: tell the builder of card helpers (section 1); what the prework two-rules decided (its branch holds nothing that main lacks); the settings-table rows the card comparison holds, not re-run; whatif-limits, raised-floor-reason and next-sensor, not read.
