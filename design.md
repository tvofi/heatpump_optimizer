# R12-OWNER-ASSISTANT-GUIDE: architect note (size L)

Longer than two pages, because the orders ask for the matrix and the list of limits here.

Revision 2, after the verdict ed9f7305 on dc81cf69. What changed: the rules' evidence conditions, the life of a finding, the part-power half gone, a table of every temperature slot, the matrix, the list of limits, and the exact text in the first set-up. The table in section 8 answers the verdict point by point.

Base read and spiked: main fa4cebecc866c65898c444af7b823637e8886d04 (v11.2.0 and later); the exact text on part 0's head c8553d64. Siblings read: `handoff/r12-class-close-product-p2` 9ad9937c, `-p3` 1e6d9668, M4's note 843b3cb9, NZONE-CONFIG-FLOW's body ff4abbb2.
Evidence: tvofi's report of 25 December (no finder harness: owner report) and the input's own figures. Beside this note, never to merge: `SPIKE.patch` (the product side) and `spike/`: the rules, `rows.py`, `extra.py`, `slots.py`, `reader.py`, `exact-text.patch` and their output.

**Answer to the job's question: part 1 can go to its fixer**, with the removal of the tuning button in the same release. It waits for none of the open tests of parts 2 and 3. One sequencing point needs a ruling (section 6).

## 1. Part 1: owner and shape

Owner: a new pure module, `setup_check.py`, for the one question "does what is entered fit what was measured?". It tells and never acts: **no reading, plan input, learner or setting changes**, so every plan is byte-identical in every setup.

- `Evidence`: history on a 15-minute grid by role, and the entered facts. `review(evidence)` returns one `Verdict` per rule and role: `fits`, `question`, or `unchecked` with a reason. Page, repairs and debug report read those verdicts and judge nothing.
- `setup_history.py`, functions of `(hass, entry)`: the one reader of recorded states, taken out of `debugger.py` (`_async_history`), which then calls it. Recorder executor; at most 10 days; a shorter recorder or an excluded entity gives fewer hours, so `unchecked`.
- It reads one day at a time and keeps each sensor's state on the 15-minute grid only. A meter that reports every second for ten days: 81 MB at the peak against 402 at once (`spike/reader.py`, with bare stand-in states; real ones are larger). The fixer records the peak with real states.
- When: after a start and every 7 days, by a Home Assistant timer that `__init__.py` registers and unload removes; and when the page opens. No throttle in the coordinator, no store field. It solves nothing: one recorder query and medians, both in an executor. No quiet hour is chosen, because nothing here competes with a plan.
- Speech: one Repairs issue per finding, persistent. **A finding is tied to the entries it was judged on.** Its id is the rule, the sensors, and a short hash of every entry the rule read. So there is one rule for all checks (`speak`): a raised issue stays while it is asked, or while it cannot be judged on the *same* entries; else it is cleared. An entry that is changed or emptied gives another id, so the old issue goes and the new state is judged afresh. Nothing is stored for this. `RULES` names what each rule reads, and a test drives each rule with a recording stand-in to prove the list complete.
- One repair per sensor: where two rules question the same sensor, the first is raised and the page lists every reason.
- Home Assistant keeps an ignored issue ignored under its id, so a dismissed finding rests until its entries change. The fixer proves this against Home Assistant itself, not the stub.
- Page: options step `setup_check`, in the menu place of the removed button, built as `async_step_setup_overview` is. Each question links to the page of its field. Not in the card: M5 and the card groups hold that file.

```
recorder -> setup_history -> Evidence -> setup_check.review -> verdicts -> page | repairs | debug report
entry config, process_plant, topology ----^
```

### The rules: five, each over a small table of roles

| rule | roles | asks when | without it, only this rule found (37 rows x 4 houses) |
|---|---|---|---|
| `same_sensor` | loop return, house return and house supply against the pump's; buffer/hot water; indoor/outdoor | one entity in two slots that hold different water here. Needs no history | 37 of 140 "one sensor twice" |
| `order` | pump pair; house supply over house return; house supply over loop return; indoor/outdoor | the side heat comes from is the cooler, by the median while the pump heats | 136 of 140 swapped pump pairs, 107 of 136 house pairs |
| `hot_water_answer` | every water role | at a hot-water start: a loop, house or buffer sensor jumps; a pump sensor does not move though the tank is warmer; the tank does not warm | 75 to 88 of 120 to 140 for each of six wrong slots, 47 of 108 exchanged tanks |
| `level` | loop return over room; hot water under the user's minimum | a floor loop too warm for floor heating; a tank far under its minimum | 104 of 124 misplaced tank sensors |
| `power` | compressor meter | the highest draw is over the entered highest | 107 of 144 |

**What each rule must know, and from where.** Every fact comes from the entries or from what is read. Where one is missing the verdict is `unchecked`, with the reason.

- **The pump heats** (`order`): what the mode or the duty sensor says for that hour. In hours where neither says, the pump's or house's water must be warmer than the air indoors and outdoors. Cooling makes that water colder, so this needs no limit, and swapping the pair does not change it. Without a mode, a duty and a water pair: `unchecked`. The entry `no_cooling_circuit` still settles it.
- **Not a hot-water run** (`order` except the pump pair, and `level` in direct piping): needed whenever hot water is **enabled**, whether or not a tank sensor is mapped. Without a duty: `unchecked`.
- **Only the compressor on the meter** (`power`): every heater slot has a signal, or the user has answered. The slots are the space heater and, with hot water, the tank heater. One new setting, `heater_on_power_meter` (yes / no / not answered), asks: "Is an electric heater without a signal of its own on this meter?" "Yes" or no answer: `unchecked`.
- **The loop is floor heating** (`level`): the lower floor's answer, by the product's default. It is the only answer a one-zone house uses. With zone groups, every group must have a slab. The question names both causes, sensor or emitter answer.
- **Loop water apart from pump water**: a mixing valve, or a buffer by `process_plant.py`'s reading. A stored entry cannot tell "no buffer" from the default 35 litres; there the rule is `unchecked` ("may be one water") and the page asks whether a tank or valve sits between. Every such question names both causes: sensor or piping.
- **Hot water was asked for** (`level`): this integration's own away sensor and optimizer switch, from the same history. Not recorded: `unchecked`.

**Every limit, its reason, and what happens without it**

| limit | reason | without it |
|---|---|---|
| running: `thermal_model.on_threshold_kw` | today's one answer to "did the pump run", from the entered lowest power | standby counts as heating |
| 5 hours, 4 hot-water starts | the input's: supply and return needed 5 days for 29 of 30 | one odd hour raises a question |
| newest 20 hours or 12 starts, **`power` too** | four times and three times the evidence needed, so a sensor given a new job is judged on it. Replaces "propose a day, the user confirms" | a moved sensor or repaired meter is judged on old readings for ten days |
| 99th percentile of the draw | the highest that is not one spike | one spike raises a question |
| 1 °C between two sensors | two right sensors of ±0.5 °C in one water. Used for `order` and for "did not move" | at 0, 7 false in 60 houses with sensors off by up to 1.5 °C; at 1, none; at 2, a third of the swapped house pairs it finds are lost (46 to 30 of 60) |
| 5 °C jump; tank 10 °C warmer | the input's measured spread | mixing in the pipe reads as an answer |
| 12 °C over the room | `SLAB_SEED_MAX_ABOVE_ROOM_K`, today's | today's notice is lost |
| 15 °C under the minimum | the user's setting, and the input's test | a normal dip after a bath raises a question |
| 1.15 times the entered highest | `draw_range.AGREE_TOLERANCE` | meter error raises a question |

**Dropped: the part-power half of `power`.** A fixed-speed compressor draws less at a lower supply temperature, so part power proves nothing.
**Dropped: the input's rule 6** (a tank that moves faster than the pump can heat it). Run beside the five rules it adds 14 finds of 384 on the tank slots and power and raises no false question. It needs the entered tank sizes, an assumed highest COP and exceptions for heaters and fires, so it is not worth its rules.
**`draw_range` cannot answer the highest-power question alone.** With the figure entered too low, the immersion latch (`coordinator.py`, `immersion_over`) takes the real draw for a heater and those samples never reach `draw_range`. So the check reads the raw meter. Where `draw_range.learned_max_kw` has a value, that value is used instead.

**Every temperature slot** stands in one of two tables in `setup_check.py`: `ROLES` (nine slots, each known to the rules) or `NOT_JUDGED` (the reason, which the page shows for a mapped slot). `spike/slots.py` takes the slots from the setup forms and from `const.INPUT_PLAUSIBLE_RANGE_C`, and fails on one in neither table; it becomes a test.

| not judged | reason |
|---|---|
| lower-floor thermometer, room list, zones' own thermometers | any room may be the cooler one |
| valve outlet | a blend: any value between two waters is right |
| wood tank top and bottom | a fire heats it; no pump run tests it |
| cold-water inlet; air around the buffer | ground water; a plant room may be warm or outdoors |
| valve target, two set-point limits | set-points, not measured |
| stove or flue, two stove surfaces | the fire is not recorded |

### Checks taken in: places that judge a sensor set-up fall from 4 to 1

| today | after |
|---|---|
| `slab_seed.judge` raises `floor_return_implausible` | notice goes, `level` and `hot_water_answer` own it; `refusal` keeps guarding the slab seed exactly as today. Cures both faults: no notice for a radiator loop or in a hot-water run |
| `debugger.sensor_sanity` | its row in the debug report carries the verdicts |
| gap advisor's arithmetic in `sensor.py` | moves beside the check; the sensor entity and the page read one result; `topology.rank_sensor_gaps` stays the ranking |
| highest power: a wrong entry shows only as a false heater latch | `power` |

Not judges of the set-up, so they stay: `InputReader`'s limits (can this value be real at all; the page shows its "implausible") and `accuracy_drift` (are the learners still right; the page shows it).
**Left as today, named:** a radiator loop's return is still refused as a slab seed. Using it would change plans; no finding asks for that. Carry: dismissed: changes plans, needs its own finding.

### Page of outcomes

It works nothing out again: learned or typed and why it waits from `learner_progress_view` and the model-status rows; accuracy from `accuracy.summary()`; highest power per month from the peak ledger. Missing today and counted from the same history, no new store: pump starts per day, electric heater hours, hours with limited capacity ("not known" without the signal). It shows which value is in use, so R12-OWNER-LEARNED-EDITS (#4926, #4927, #4928) lands first; if not, the page ships without that column.

### The first set-up shows the exact text

Today the step shows the prompt without the user's own description. New rule: **a text is sent only if it is the text last shown.** `async_step_assistant_setup_ai_task` renders the prompt with the description. If that differs from the text on the page, it shows the new text and sends nothing; the next submit of the same description sends it. An empty description is sent at once, as today. Spiked on part 0 (`exact-text.patch`): `tests/assistant.py` with a two-submit helper shows for three descriptions that nothing is sent first and that the text sent equals the text shown. One of 199 checks fails: the case that empties an earlier description expects an answer at once and now sees the new text first. That check changes. One new message in six languages. The key names of the answer format go beside the text, as today, and the page says so.

## 2. The button goes, in the same release

- **Goes:** in `assistant.py` the catalogue, gates, brief table and builder, tuning prompt, staging, shape guard, step-grid and stored-value checks; in `assistant_flow.py` `OptionsAssistantMixin` and all it alone calls; in `config_flow.py` the menu row, the staged pop, `_F.suggest` with its 50 markers, `assert_registry_marks`; services `export_tuning_brief` and `suggest_settings` with schemas and icons; `diagnostics.redacted_published_sections`; the card's assistant section; texts in `strings.json` and six languages; the two service names in `const.py`; `README.md`, `docs/configuration.md`, `docs/dashboard-card.md`, `docs/architecture.md`; the options half of `tests/assistant.py`, its rows in `tests/card.mjs`, `tests/features.py`, `tests/features_surface.py`, `tests/doc_claims.py`, `tests/config_flow_steps.py`, `tests/entities.py`, a comment in `tests/ha_contract.py`, closures and the `config_flow` golden.
- **Stays, for the set-up description:** `ConfigAssistantMixin`, the set-up catalogue, brief, prompt and parser, the AI Task transport and `_sanitize_reason`, which p0 repairs (200-character cut). So p0 is still needed.
- **Not decided here:** a model still pre-fills the 11 set-up answers. It stays exactly as it is until tvofi has answered. If tvofi removes it, 1c takes out `ConfigAssistantMixin` and all it alone calls, and the exact-text rule and part 0's repair go with it until part 2; if it stays, both stay.
- Spiked on 16 files, no test touched.
- Release line: "The AI button that proposed tuning values is gone, with the services export_tuning_brief and suggest_settings. The new Set-up check page finds wrong entries from your own sensors' history, without AI and without internet. Automations that call the two services must drop them." It also says on how many recorded installs the checks were silent or right.

## 3. D12 matrix

Own small plant, ten houses a row, ten winter days unless named, sensor noise. Each row is a **configuration and recorded states read by the spike's own reader**; no fact is set by hand. **No false question in any of the 37 rows (370 runs)**, nor with every sensor off by up to 1 °C. With up to 1.5 °C each it is 3 of 370: one house with a small house-circuit difference, in three rows. It is synthetic, with mixed tanks, and proves less than one recording. Figures: wrong entries found of 10; "-": the slot is not in that house.

A pump pair swapped; B indoor and outdoor swapped; C pump return in the loop slot; D loop return in the pump's return slot; E tanks exchanged; F tank sensor outdoors; G highest power at half; H one sensor in both return slots; I pump supply in the house supply slot; J house pair swapped; K the pump's pair and the house's pair exchanged; L pump supply, M pump return in the buffer slot.

| set-up | A | B | C | D | E | F | G | H | I | J | K | L | M | silent because |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| direct, floor; cooling, mode known | 10 | 10 | 0 | 0 | - | 10 | 10 | 0 | 0 | 10 | 0 | - | - | may be one water |
| direct, radiators | 10 | 10 | 0 | 0 | - | 10 | 10 | 0 | 0 | 10 | 0 | - | - | may be one water, no floor loop, few hot-water starts |
| buffer, floor; valve, floor; two floors, radiators over floor; two floors, floor on both; no heater, no signal, answered no | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - |
| buffer, radiators | 10 | 10 | 9 | 9 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 9 | no floor loop, few hot-water starts |
| valve, radiators; two floors, floor over radiators; one zone, radiators, upper answer left at floor | 10 | 10 | 8 | 8 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 8 | no floor loop, few hot-water starts |
| no hot water | 10 | 10 | 0 | 0 | - | - | 0 | 10 | 0 | 10 | 0 | 0 | 0 | - |
| hot water, no tank sensor | 10 | 10 | 10 | 0 | - | - | 10 | 10 | 10 | 10 | 10 | 10 | 10 | no tank sensor |
| hot water, no tank sensor, no duty or mode, summer; the same, 6 K warmer | 10 | 0 | 0 | 0 | - | - | 10 | 10 | 0 | 0 | 0 | 0 | 0 | duty not known |
| on/off pump; on/off pump, draw 2 %/K lower below 55 °C | 10 | 10 | 10 | 10 | 9 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | few hot-water starts |
| wood furnace | 10 | 10 | 10 | 10 | 9 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - |
| both heaters metered, both signalled | 10 | 10 | 10 | 10 | 10 | 10 | 8 | 10 | 10 | 10 | 10 | 10 | 10 | - |
| both heaters metered, tank heater signalled; both heaters metered, space heater signalled; heaters metered, no signal | 10 | 10 | 10 | 10 | 10 | 10 | 0 | 10 | 10 | 10 | 10 | 10 | 10 | heater not answered |
| heaters metered, no signal, answered yes | 10 | 10 | 10 | 10 | 10 | 10 | 0 | 10 | 10 | 10 | 10 | 10 | 10 | heater on the meter |
| no power sensor | 0 | 10 | 10 | 10 | 10 | 10 | - | 10 | 10 | 0 | 10 | 10 | 10 | no power sensor |
| no water sensors | - | 10 | - | - | 10 | 10 | 10 | - | - | - | - | - | - | - |
| no house sensors | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - | - | - | 10 | 10 | - |
| no pump mode or duty | 10 | 10 | 0 | 0 | 3 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | duty not known |
| cooling, no mode or duty | 10 | 0 | 0 | 0 | - | 10 | 10 | 0 | 0 | 0 | 0 | - | - | duty not known |
| cooling, no mode or duty, no hot water | 10 | 10 | 0 | 0 | - | - | 1 | 0 | 0 | 10 | 0 | - | - | - |
| cooling, no mode, no water sensors | - | 0 | - | - | - | - | 1 | - | - | - | - | - | - | cooling not told apart |
| cooling, valve, no mode or duty | 10 | 0 | 0 | 0 | 9 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | duty not known |
| summer | 10 | 6 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 2 | 10 | 10 | 10 | few hours |
| mild | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 7 | 10 | 10 | 10 | - |
| tank off while away | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 10 | 0 | 0 | 0 | few hours, few hot-water starts |
| away not recorded | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 10 | 0 | 0 | 0 | away not recorded, few hot-water starts |
| first day | 10 | 10 | 4 | 0 | 1 | 10 | 10 | 10 | 0 | 10 | 0 | 0 | 0 | few hot-water starts |

**What is not found.** tvofi's example (C) needs hot water, a duty or single-duty mode reading, and a tank or valve between. Without the first two the page asks the one before-or-after question. With rule 6 beside them, L goes from 88 to 95 and M from 81 to 85 of 120 (`extra.txt`), and every other column but G (107 to 110) stays.

**The life of a finding** (`extra.py`), raised, then: the user answers "no tank, no valve" between: cleared. The slot is emptied: cleared. The power figure is corrected, or a heater on the meter is reported: cleared. The meter is not recorded for a while, same entries: kept. An entry no rule reads changes: same id. One misplaced loop sensor that fails three rules: two repairs, one naming that sensor and one the house pair it is compared with (`order`); without the rule it would be three.

**Same as a row above, by reason.** One tank for rooms and hot water: the buffer is not judged apart. **Three and more zone groups:** a loop sensor is one loop's, as with two floors. **Smart, manual or read-only valve, 4-way valve:** the rules read only that a valve is there. **Fan convectors:** not floor heating, as radiators. **Actuators:** no rule reads which one the program writes. **Solar, battery, flow meters, tariffs:** no rule reads them. **No recorder:** all `unchecked` but `same_sensor`. **Null control:** with none of these sensors there is no finding, and every plan and golden except the options form is byte-identical. No solver, plan input or plant file changes, so there is no cost per row to compare.

## 4. Alternatives

- **Raise findings where each value is read.** Lost: that is today's four places, and none has history.
- **Let `draw_range` own the entered maximum.** Lost: the latch above hides the evidence.
- **Rules as constants tables per plant kind.** Lost: a new kind needs a new row; the rules read facts, not kinds of plant.
- **Page in the card.** Lost: 24,000-line file held by M5, and it cannot open a field.

- **A stored list of open findings with their entries.** Lost: the id already carries them, and Home Assistant already stores the issue.
- **Dismiss a finding for good.** Lost: a new wrong entry in the same slot would then stay silent.

## 5. Evidence plan

1. New `tests/setup_check.py` (classify it in a closure). Fails today: a right radiator loop at 38 °C with the room at 21 °C, and a pump return during a known hot-water run with direct floor heating, must raise nothing; a pump return in the loop slot behind a valve must be asked about, with and without a tank sensor.
2. The matrix above as rows through the reader, right and wrong entries; the seven cases of a finding's life; the slot table against the forms and `const`; the list of entries each rule reads. Mutations: each limit; the newest-hours cut; the water-warmer-than-air test; the away and duty masks; each heater slot; `apart`; the hash in the id; `unchecked` in `speak`.
3. Reader: no recorder, excluded entity, two days kept, unit in °F and W, a duty word it does not know, a day at a time. Loop never blocked.
4. Null control: `tests/golden.py` moves only the `config_flow` fixture (claim it); one ordinary box. No matrix or replay: no solver, plan input or plant file is touched.
5. Recorded installs: run locally by the other seat before release, silent or right on every one.
6. `tests/debug_collect.py` patches `debugger.recorder_history` and `tests/features.py` pins `slab_seed.judge`: both follow the moved names. No remaining reader of a removed name; the set-up assistant still passes its half of `tests/assistant.py`. Rendered options page, **and the card, which loses its assistant section**, in light and dark, desktop and mobile.
7. The first set-up: the text sent equals the text shown, for an empty, a new, a changed and an emptied description.

**Architecture score** (`score.py --diff`, main to spike): removal alone dS 0.0000, NULL, admissible. Removal with the check wired in (`setup_history.py`, options step, weekly job, debug row, notice moved): dS -0.0006, not admissible, by one metric: `coord_footprint` 2542 to 2543, one statement in `debugger._async_finish` for the debug row. Part 1a must pay that one, by moving the gap advisor's arithmetic (not in the spike) or by building the row outside that function; no raise is asked. A module function in place of the nested one in that function did not pay it (tried on this revision: still 2543). Two shapes were tried and dropped for it: a weekly throttle in the coordinator (-0.0295) and handing the coordinator to the reader (-0.0113). So the reader takes `(hass, entry)` only. The gain is lines and one owner, not score. The fixer re-runs it on the real change.

## 6. No overlap, order, parts

| shared question | owner |
|---|---|
| does an entry fit its history | this group |
| is a submitted form valid; zones and their thermometers | R12-NZONE-CONFIG-FLOW |
| what a field declares, unit, emptying, section | R12-MOVE-M4; the new setting is one row in its table |
| assistant faults: an extra reply field loses the answer; an unchanged proposal counted as a change | gone with the button in the tuning path; for the set-up reply the first is part 2. R12-CLASS-CLOSE-PRODUCT p1 to p3 touch no assistant file |
| 200-character cut | p0; the exact text shown builds on it, in 1c |
| turns for extra solves on a slow machine | CLASS-CLOSE-PRODUCT p2; this group solves nothing and asks for none |

**decision: orchestrator.** NZONE-CONFIG-FLOW teaches the options assistant and `suggest_settings` to propose zones: a job the button's removal deletes. Recommended: that group drops this half (its zone editor does the job by form); otherwise this group's fixer deletes it after the merge.

After: NZONE-CONFIG-FLOW, M4, p0. Hot files: `config_flow.py`, `strings.json`, `translations/`, `coordinator.py` (the `judge` call loses an argument). Pull requests, one release: **1a** reader, rules, page, notices; **1b** outcomes; **1c** removal and the exact text in the first set-up, last. Never 1c without 1a.

## 7. Parts 2 and 3, only as far as their tests allow

- **Part 2.** After 1c the model is left with the set-up description. Its two remaining jobs (point at the choice that fits free text; notice a description that contradicts the entries) are things no form can read. Any answer is a question or a field name, never a value; the exact text is shown and agreed to each time; no series, place or sensor name goes out unless the user sees it in that text. Whether pre-filling the 11 answers goes is tvofi's question (section 2). Mis-placed sensors are part 1's: the simple check does it. Two mechanical steps come before any model and are untested: the sensor's device, and the one before-or-after question. Suggested figures: not designed, the ceiling test is open.
- **Part 3.** Not designed: both gates are open. If they hold, it extends `whatif.py` and `async_simulate`; no second simulator.

**Not proven here:** the spike's options page, timer and repairs were compiled and imported, not run in Home Assistant; `speak` and the reader were run with stand-ins; of the test suite only `tests/assistant.py` was run, on the exact-text change.

To run the spike again: apply `SPIKE.patch` to a tree of fa4cebecc8, then from its root `PYTHONPATH=tests/hastub:custom_components:<spike folder> python3 <spike folder>/rows.py` (or `rows.py off`, `extra.py`, `slots.py`, `reader.py`); `exact-text.patch` applies to c8553d64. Seat tokens: not reported by the harness for this seat.

## 8. The verdict on dc81cf69, point by point

| point | answer | shown by |
|---|---|---|
| 1 hot water without a tank sensor | keyed on hot water being enabled | two summer rows without a tank sensor or duty: 0 of 10 false (3 and 9 before) |
| 2 cooling without a mode | water warmer than the air on both sides, else `unchecked`; no `may_cool` left | four cooling rows without a mode, through the reader: 0 of 10 (8 before) |
| 3 one heater signal of two | every slot signalled, or the user's answer | rows with either one signalled: 0 of 10 (8 before) |
| 4 which emitter | the lower floor's answer, by the product's default | both mixed two-floor houses, and one zone with radiators: 0 of 10 (6 of 20 before) |
| 5 a question that cannot be cleared | the entries are in the finding's id; one rule, `speak` | the seven cases in section 3 |
| 6 part power | dropped | a row with 2 %/K lower draw: 0 of 10 (7 to 8 before) |
| 7 every temperature slot | `ROLES` and `NOT_JUDGED`; the house return is in three rules | `slots.py`: none left out |
| 8 missing wrong entries | columns I to M, and rule 6 beside them | section 3, `extra.txt` |
| 9 limits and window | the table of limits; `power` reads the newest 20 hours | section 1 |
| notes | offsets: the 1 °C limit. A day at a time: section 1. One repair per sensor: `speak`. Removal list: section 2. Previews: section 5. Score: section 5 | |
