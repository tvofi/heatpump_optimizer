# R12-OWNER-ASSISTANT-GUIDE: architect note (size L)

Base read and spiked: main fa4cebecc866c65898c444af7b823637e8886d04 (v11.2.0 and later). Siblings read: `handoff/r12-class-close-product-p2` 9ad9937c, `-p3` 1e6d9668, M4's note 843b3cb9, NZONE-CONFIG-FLOW's body ff4abbb2.
Evidence: tvofi's report of 25 December (no finder harness: owner report) and the input's own figures. Beside this note, never to merge: `spike/` (the rules, `rows.py`, `extra.py` and their output) and `SPIKE.patch`.

**Answer to the job's question: part 1 can go to its fixer**, with the removal of the tuning button in the same release. It waits for none of the open tests of parts 2 and 3. One sequencing point needs a ruling (section 6).

## 1. Part 1: owner and shape

Owner: a new pure module, `setup_check.py`, for the one question "does what is entered fit what was measured?". It tells and never acts: **no reading, plan input, learner or setting changes**, so every plan is byte-identical in every setup.

- `Evidence`: history on a 15-minute grid by role, and the entered facts. `review(evidence)` returns one `Verdict` per rule and role: `fits`, `question`, or `unchecked` with a reason. Page, repairs and debug report read those verdicts and judge nothing.
- `setup_history.py`, functions of `(hass, entry)`: the one reader of recorded states, taken out of `debugger.py` (`_async_history`), which then calls it. Recorder executor; at most 10 days; a shorter recorder or an excluded entity gives fewer hours, so `unchecked`.
- When: after a start and every 7 days, by a Home Assistant timer that `__init__.py` registers and unload removes; and when the page opens. No throttle in the coordinator, no store field. It solves nothing: one recorder query and medians, both in an executor. No quiet hour is chosen, because nothing here competes with a plan.
- Speech: one Repairs issue per finding, id = rule + roles, persistent. `question` sets it, `fits` clears it, `unchecked` leaves it. Home Assistant keeps an ignored issue ignored until it is cleared, so a dismissed finding rests until it changes, without a list of our own. The fixer proves this against Home Assistant itself, not the stub.
- Page: options step `setup_check`, in the menu place of the removed button, built as `async_step_setup_overview` is. Each question links to the page of its field. Not in the card: M5 and the card groups hold that file.

```
recorder -> setup_history -> Evidence -> setup_check.review -> verdicts -> page | repairs | debug report
entry config, process_plant, topology ----^
```

### The rules: five, each over a small table of roles

| rule | roles | asks when | reason for the limit | without it (wrong entries found, 20 rows x 4 houses) |
|---|---|---|---|---|
| `same_sensor` | pump/loop return, pump/loop supply, buffer/hot water, indoor/outdoor | one entity in two slots that hold different water here | none needed | 60 of 76 lost |
| `order` | pump pair, loop pair, indoor/outdoor | the side heat comes from is the cooler, by the median while the pump heats | zero is physics | 68 of 76 swapped pump pairs lost |
| `hot_water_answer` | every water role | at a hot-water start: loop or buffer jumps over 5 K; pump side stays under 1 K with the tank 10 K warmer; tank does not warm | input's measured spread; 1 K is sensor noise | 38, 44 and 26 lost (return in the wrong slot, both ways; tanks exchanged) |
| `level` | loop return over room; hot water under the user's minimum | over 12 K, floor heating only; more than 15 K under | today's `SLAB_SEED_MAX_ABOVE_ROOM_K`; the user's setting | 71 of 76 misplaced tank sensors lost |
| `power` | compressor meter | 99th percentile over 1.15 x entered; or over 30 % of running time at part power on an "on/off" pump | `draw_range.AGREE_TOLERANCE`; input's test | 68 of 76 lost |

Evidence needed: 5 hours, or 4 hot-water starts; only the newest 20 hours or 12 starts are read. That replaces "propose a day, the user confirms": a sensor given a new job is judged on the new job by itself (questions gone 5 days after the repair, 10 of 10 houses). `order` leaves cooling out and is `unchecked` where the pump can cool and its mode is unknown: there supply is rightly cooler.

**Dropped from the input: rule 6** (a tank that moves faster than the pump can heat it). Without it no wrong entry of the 596 tried was lost, and it needed tank size, a highest COP and a wood/heater exception.

**Hot water counts only while it is kept:** hours with this integration's away entity on, or its mode off, are left out of `level`; if they cannot be read, that role is `unchecked`. The spike's reader does not do this yet.

**One new setting,** `heater_on_power_meter` (yes / no / not answered), beside the backup heater field. Without a heater signal or a "no" both power checks are `unchecked`; the page asks.
**`draw_range` cannot answer the highest-power question alone.** With the figure entered too low, the immersion latch (`coordinator.py`, `immersion_over`) takes the real draw for a heater and those samples never reach `draw_range`. So the check reads the raw meter. Where `draw_range.learned_max_kw` has a value, that value is used instead.
**Loop water apart from pump water** = a mixing valve, or a buffer by `process_plant.py`'s reading. A stored entry cannot tell "no buffer" from the default 35 litres; there the rule is `unchecked` ("may be one water") and the page asks whether a tank or valve sits between. Every such question names both causes: sensor or piping.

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

## 2. The button goes, in the same release

- **Goes:** in `assistant.py` the catalogue, gates, brief table and builder, tuning prompt, staging, shape guard, step-grid and stored-value checks; in `assistant_flow.py` `OptionsAssistantMixin` and all it alone calls; in `config_flow.py` the menu row, the staged pop, `_F.suggest` with its 50 markers, `assert_registry_marks`; services `export_tuning_brief` and `suggest_settings` with schemas and icons; `diagnostics.redacted_published_sections`; the card's assistant section; texts in `strings.json` and six languages; `README.md`, `docs/configuration.md`, `docs/dashboard-card.md`, `docs/architecture.md`; the options half of `tests/assistant.py`, its rows in `tests/card.mjs`, `tests/features.py`, `tests/features_surface.py`, `tests/doc_claims.py`, `tests/config_flow_steps.py`, closures and the `config_flow` golden.
- **Stays, for the set-up description:** `ConfigAssistantMixin`, the set-up catalogue, brief, prompt and parser, the AI Task transport and `_sanitize_reason`, which p0 repairs (200-character cut). So p0 is still needed.
- Spiked: 16 files, +131 / -2952, no test touched.
- Release line: "The AI button that proposed tuning values is gone, with the services export_tuning_brief and suggest_settings. The new Set-up check page finds wrong entries from your own sensors' history, without AI and without internet. Automations that call the two services must drop them." It also says on how many recorded installs the checks were silent or right.

## 3. D12 matrix

Own small plant, ten houses a row, ten winter days unless named, sensor noise. **No false question in any of the 20 rows (200 runs)**; no limit was tuned on it. It is synthetic, with mixed tanks, and proves less than one recording. "Found" lists wrong entries found of 10.

| setup | pump pair swapped | in/out swapped | pump return in loop slot | loop return in pump slot | tanks exchanged | tank sensor outdoors | power at half | one sensor twice | silent because |
|---|---|---|---|---|---|---|---|---|---|
| direct floor | 10 | 10 | 0 | 0 | - | 10 | 10 | 0 | may be one water |
| direct radiators | 10 | 10 | 0 | 0 | - | 10 | 10 | 0 | may be one water, no floor loop, too few hot-water starts |
| buffer, no valve, floor | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - |
| buffer, no valve, radiators | 10 | 10 | 9 | 7 | 9 | 10 | 10 | 10 | no floor loop, too few hot-water starts |
| buffer and valve, floor | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - |
| buffer and valve, radiators | 10 | 10 | 8 | 8 | 9 | 10 | 10 | 10 | no floor loop, too few hot-water starts |
| no hot water | 10 | 10 | 1 | 0 | - | - | 1 | 10 | - |
| on/off pump | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | part power not seen is no proof, too few hot-water starts |
| wood furnace | 10 | 10 | 10 | 10 | 9 | 10 | 10 | 10 | - |
| heater on the meter, signal | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - |
| heater on the meter, no signal | 10 | 10 | 10 | 10 | 10 | 10 | 0 | 10 | heater not answered |
| no power sensor | 0 | 10 | 10 | 10 | 10 | 10 | - | 10 | no power sensor |
| no water sensors | - | 10 | - | - | 10 | 10 | 10 | - | - |
| no pump mode | 10 | 10 | 0 | 0 | 3 | 10 | 10 | 10 | pump mode not known |
| cooling, mode known | 10 | 10 | 0 | 0 | - | 10 | 10 | 0 | may be one water |
| cooling, no mode | 0 | 0 | 0 | 0 | - | 10 | 10 | 0 | cooling not told apart, pump mode not known |
| summer | 10 | 6 | 10 | 10 | 10 | 10 | 10 | 10 | too few hours |
| mild | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - |
| first day | 10 | 10 | 4 | 0 | 1 | 10 | 10 | 10 | too few hot-water starts |
| sensor offsets 1.5 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - |

`extra.py` adds: one tank entered as such, silent; tank off while away, silent only because those hours are left out (10 of 10 wrong without: a mutation); one sensor for both returns with direct piping, silent; loop on one floor and the main thermometer 3 K colder or warmer on the other, silent (40 runs); wood tank feeding a floor or radiators past the valve, silent; cooling with buffer and valve in summer, silent; nothing optional entered, silent. Not run, by reason: **three and more zone groups**: a loop sensor is one loop's, as with two floors; room thermometers are not judged. **Smart, manual or read-only valve, 4-way valve:** the rules read only that a valve is there, same as the valve row; the wood tank's own two sensors are not judged. **Solar, battery, flow meters, tariffs:** no rule reads them. **No recorder:** all `unchecked`. **Null control:** nothing optional entered gives no finding, and every plan and golden except the options form is byte-identical.

## 4. Alternatives

- **Raise findings where each value is read.** Lost: that is today's four places, and none has history.
- **Let `draw_range` own the entered maximum.** Lost: the latch above hides the evidence.
- **Rules as constants tables per plant kind.** Lost: a new kind needs a new row; `apart`, `floor_heating` and `may_cool` are the only facts the rules read.
- **Page in the card.** Lost: 24,000-line file held by M5, and it cannot open a field.

## 5. Evidence plan

1. New `tests/setup_check.py` (classify it in a closure). Fails today: a right radiator loop at 38 °C with the room at 21 °C, and a pump return during a known hot-water run with direct floor heating, must raise nothing; a pump return in the loop slot behind a valve must be asked about.
2. The matrix above as rows, right and wrong entries. Mutations: each limit; the newest-hours cut; the cooling, away and duty masks; `apart`; the `unchecked` branch of the repair call.
3. Reader: no recorder, excluded entity, two days kept, unit in °F and W. Loop never blocked.
4. Null control: `tests/golden.py` moves only the `config_flow` fixture (claim it); one ordinary box. No matrix or replay: no solver, plan input or plant file is touched.
5. Recorded installs: run locally by the other seat before release, silent or right on every one.
6. `tests/debug_collect.py` patches `debugger.recorder_history` and `tests/features.py` pins `slab_seed.judge`: both follow the moved names. No remaining reader of a removed name; the set-up assistant still passes its half of `tests/assistant.py`. Rendered options page in light and dark, desktop and mobile.

**Architecture score** (`score.py --diff`, main to spike): removal alone dS 0.0000, NULL, admissible. Removal with the check wired in (`setup_history.py`, options step, weekly job, debug row, notice moved): dS -0.0006, not admissible, by one metric: `coord_footprint` 2542 to 2543, one statement in `debugger._async_finish` for the debug row. Part 1a must pay that one, by moving the gap advisor's arithmetic (not in the spike) or by building the row outside that function; no raise is asked. Two shapes were tried and dropped for it: a weekly throttle in the coordinator (-0.0295) and handing the coordinator to the reader (-0.0113). So the reader takes `(hass, entry)` only. The gain is lines and one owner, not score. The fixer re-runs it on the real change.

## 6. No overlap, order, parts

| shared question | owner |
|---|---|
| does an entry fit its history | this group |
| is a submitted form valid; zones and their thermometers | R12-NZONE-CONFIG-FLOW |
| what a field declares, unit, emptying, section | R12-MOVE-M4; the new setting is one row in its table |
| assistant faults: an extra reply field loses the answer; an unchanged proposal counted as a change | gone with the button in the tuning path; for the set-up reply the first is part 2. R12-CLASS-CLOSE-PRODUCT p1 to p3 touch no assistant file |
| 200-character cut | p0 |
| turns for extra solves on a slow machine | CLASS-CLOSE-PRODUCT p2; this group solves nothing and asks for none |

**decision: orchestrator.** NZONE-CONFIG-FLOW teaches the options assistant and `suggest_settings` to propose zones: a job the button's removal deletes. Recommended: that group drops this half (its zone editor does the job by form); otherwise this group's fixer deletes it after the merge.

After: NZONE-CONFIG-FLOW, M4, p0. Hot files: `config_flow.py`, `strings.json`, `translations/`, `coordinator.py` (the `judge` call loses an argument). Pull requests, one release: **1a** reader, rules, page, notices; **1b** outcomes; **1c** removal, last. Never 1c without 1a.

## 7. Parts 2 and 3, only as far as their tests allow

- **Part 2.** After 1c the model is left with the set-up description. Its two remaining jobs (point at the choice that fits free text; notice a description that contradicts the entries) are things no form can read. Any answer is a question or a field name, never a value; the exact text is shown and agreed to each time; no series, place or sensor name goes out unless the user sees it in that text. Pre-filling the 11 answers goes when part 2 is built. Mis-placed sensors are part 1's: the simple check does it. Two mechanical steps come before any model and are untested: the sensor's device, and the one before-or-after question. Suggested figures: not designed, the ceiling test is open.
- **Part 3.** Not designed: both gates are open. If they hold, it extends `whatif.py` and `async_simulate`; no second simulator.

**Not proven here:** the spike's options page, timer, repairs and real recorder fetch were compiled and imported, not run; the test suite was not run on it; the spike's reader leaves out the away mask. Seat tokens: not reported by the harness for this seat.
