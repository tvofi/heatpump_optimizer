repair-later

Review of #4997 (merge e28cacf1a6) and #5003 (merge d364197732), judged on main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1.
Neither put anything on main that must be repaired before v12.0.0. One product gap is left (finding 2).
Finding 1 is not theirs (#5026), but it switches off the checks that guard them. I recommend curing it before the tag: it is test code only.

## Findings, worst first

1. **Since #5026, `tests/features_model.py` stops at line 14588 on main, so none of batch K's learned-settings checks run.**
   - `NameError: name '_oy_ev' is not defined`; the name is used at 14588 and 14591 and bound nowhere. The run ends with 6 FAIL lines and a traceback. The FAIL lines are the seams already known; the stop is easily read as part of them.
   - Eight sections stand after it, among them "#4926", "#4929, #4930" and "R12-OWNER-LEARNED-EDITS".
   - With the block 14587-14610 cut out, the script stops again at line 14959: `_thermal_learning_payload` is no longer on the coordinator. It is now `coord._learned.payload()`.
   - Both uses are absent from the file at d364197732, v11.3.5 and 2ac50c3b08 (#5023), and present from 78d4d388f6 (#5026).
   - Houses: none directly; a later fault in the learned settings would go unseen.
   - See it: `python3 tests/features_model.py`, or `harness/hidden_sections.py`, which runs three of the hidden sections alone. On main it gives 32 ok, 1 FAIL (finding 3), and every batch K check passes.
   - Repair: S, tests only. No module has the `record_of(...).windows` the first block reads, so that block must be rewritten or moved, not only given an import.
   - Carry: #5026

2. **An edited buffer tank size keeps the standing loss stored for the old size** (`thermal_learning.py:756`, `_load_scalars`; #4926's fault, one tank further).
   - #4997 repaired this for the hot-water tank (`dhw_tank_volume`) only. The buffer's rate in °C/h is saved even when nothing was learned, and is loaded whatever the new volume is.
   - Loss in use against a fresh install of the new size, nothing learned yet: 100 to 500 L 6.47 against 3.79 W/K (1.71 times); 300 to 750 L 1.36 times; 500 to 100 L 0.58 times. The same with 300 samples. Null, size unchanged: 1.00.
   - At a tank 25 K over its room, 100 to 500 L is about 67 W too much, 1.6 kWh of heat a day (calculated, not simulated).
   - Houses: those that change `buffer_tank_volume` after the first save. With a buffer sensor the learner corrects it in time; without one it stays wrong.
   - Not new: the tree before #4997 gives the same figures. But #4926 asked for "every other setting that a learner owns", and the census named "every numeric options-page setting matches its repair rule" does not see it: it never teaches the buffer learner and does not read the buffer's loss.
   - See it: `harness/buffer_edit.py`.
   - Repair: S. Store the volume beside the rate as `StandbyCooling` does, and add the buffer to the census.
   - Carry: #4926

3. **Note, not from these pull requests: the #4929/#4930 coordinator check has failed since #5016 (812c03f1a3), also in v11.3.4 and v11.3.5.** Finding 1 now hides it.
   - A one-zone radiator house's return sensor no longer reaches the model: at 38 °C the emitter node stays at 22.0 °C, where 55c2b7f008 set 33.9 °C. The modelled room after 2 h off at 0 °C outdoors is 20.66 °C against 20.95 °C. Floor heating is unchanged.
   - The new `emitters.read_fields` reads only houses with a slab, so this may be meant. Then the check is stale; otherwise #4929's repair was lost. The author of #5016 has to say which.
   - See it: `harness/radiator_return.py` at both commits.
   - Carry: #4929

4. **Note: #4934 was closed without the finder's harness, and most of the cure was there before #4997.**
   - Matrix row 21, real day 2 K colder, full solve every half hour, two price draws each; "the one number" is the finder's, lower is better:

   | outdoor series given to the solve | the one number | under the minimum, K·h | hours under |
   |---|---|---|---|
   | the forecast as given (the finder's setup) | 120.1 / 123.4 | 1.27 / 1.22 | 10.5 / 9.75 |
   | the current hour held at the thermometer (the coordinator before #4997) | 57.0 / 55.7 | 0 / 0 | 0 / 0 |
   | held, then decaying over 6 h (#4997, main) | 54.5 / 54.7 | 0 / 0 | 0 / 0 |
   | pump on its own thermostats | 61.3 | 0 | 0 |

   - The decay helps by 1.0 to 2.6. A sensor the sun warms by up to 5 K, on a day that comes as forecast, costs nothing beyond the draws: 42.5 / 42.4 with the decay, 41.9 / 43.0 without.
   - The issue asked first for a count of the houses that lose such a day. #4997's text gives none; I played one house.
   - Carry: dismissed: symptom gone on main

5. **Note: claims in the text of #4997 that carry no evidence.**
   - "MUTATION TABLE PASSED (empty pool)" (both pull requests) evaluated no mutant.
   - My five planted faults are all caught: the forecast decay (`features_plan`), the run dropped at Off (`features_actuation`), the stop guard (`features_surface`), and the resets after an edit of nominal COP and of hot-water tank size. The last two are caught only when finding 1 is worked round.
   - "Live coordinator._weather_series end-to-end check" in `tests/features_plan.py` never calls the coordinator. The older D17-s2-02 check beside it does, and it caught the planted fault.
   - Carry: dismissed: covered by other checks

6. **Note: a garbled comment.** `optimizer.py:580` reads "Every candidates are scored as they stand"; before #4997 it was a sentence.
   - Carry: dismissed: comment wording only

## What was checked and held

- **Conflict resolutions.** Every merge commit inside both pull requests was compared with git's own automatic merge (`--remerge-diff`). No product line was lost, reverted or doubled. 8c16d0eacb combined both sides of the import conflict in `coordinator.py` correctly; da5583b5ae correctly dropped learner functions that main had moved out. 8c16d0eacb cut the learned-settings census from `tests/features_model.py`; 00bcade9a1 put it back.
- **Upgrade.** Stores written by v11.2.0's own code and by the tree before #4997, eight kinds of house, 0 and 300 samples, loaded on main. With 300 samples every learned value and count is kept, and a second start writes nothing. At 0 samples the untaught solar and COP factors fall back to the setting, as intended.
- **Edits.** For the same houses and eight settings, the options page, the action `set_thermal_parameters` (where it has the setting) and a restart after either give the same values: 0 differences (`harness/learned_upgrade.py`; output in `harness/learned_upgrade.v11.2.0.txt`). The two "preset" rows equal their plain rows, because the questionnaire's answers act only when its page is saved.
- **#5003.** The settings and learned values are published together before any save is awaited; the repair keeps #4997's behaviour. Its test changes follow the new rule (samples kept, not reset) and loosen nothing I could find.
- **Learned values on the options pages.** All four pages in all six languages have the placeholder, and the one place that draws them fills it.
- **Main's own runs.** `features_actuation`, `features_surface` and `guard_pins` pass. `features_plan` ran to its end: 2 of 707 failed, both the known two-floor reference.

## Not covered

- After finding 1's line, these sections were not run to their end: circulation planning, one engine part 1, emitter conductance part 2 and batch E r3 (stopped by the second fault), and the learner-boundary checks.
- The hot-water run latch of #4997 (`forget_closed`) was not judged: later work replaced it on main. Only its drop at Off was tested.
- `tests/features.py`, `tests/entities.py` and the full suite were not run. The comment changes were read and only four of their figures recomputed (all hold but `_Horizon`'s field count, since reworded).
- The finder's plant was played for row 21 alone, one seed. Nothing was run in a real Home Assistant.
- The reviewer named in #4997's text was not traced.

Harness commands: `PYTHONPATH=tests/hastub:tests:custom_components` from the tree under test. `h1120-anchor.patch` applies to `h1120.py` of 93d988e21b; `ANCHOR` is the decay in hours (0 = hold only, unset = forecast as given), `COLD` the colder day, `SUN` the sensor's error. All rows are in `harness/row21.tsv`.
