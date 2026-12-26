# R12-OWNER-ASSISTANT-GUIDE: architect note (size L)

Longer than two pages, because the orders ask for the matrix, the list of limits and the table of the 11 answers here.

Revision 3, after the verdict 1b3b06b9 on 87cb6013 and tvofi's decision of 26 December. What changed: which waters are apart is answered per pair; mode words are read as the product reads them; the tank is judged only in the hours the schedule asks; the matrix is crossed axes; every use of a language model goes, and the 11 answers of the first set-up get mechanical checks, built first. Section 8 answers the verdict.

Base read and spiked: main fa4cebecc866c65898c444af7b823637e8886d04 (v11.2.0 and later). Siblings as read for revision 2: `handoff/r12-class-close-product-p2` 9ad9937c, `-p3` 1e6d9668, M4's note 843b3cb9, NZONE-CONFIG-FLOW's body ff4abbb2.
Evidence: tvofi's report of 25 December (no finder harness: owner report) and the input's own figures. Beside this note, never to merge: `SPIKE.patch` (the product side) and `spike/`: `rows.py`, `axes.py`, `extra.py`, `first_setup.py`, `prefill.py`, `slots.py`, `reader.py`, the rules, and their output.

**Answer to the job's question: part 1 can go to its fixer**, with the removal of both uses of the language model in the same release, last. It waits for none of the open tests of part 3. No question to tvofi is open.

## 1. Part 1: owner and shape

Owner: a new pure module, `setup_check.py`, for the one question "does what is entered fit what was measured?". It tells and never acts: **no reading, plan input, learner or setting changes**, so every plan is byte-identical in every setup.

- `Evidence`: history on a 15-minute grid by role, and the entered facts. `review(evidence)` returns one `Verdict` per rule and role: `fits`, `question`, or `unchecked` with a reason. Page, repairs and debug report read those verdicts and judge nothing.
- `setup_history.py`, functions of `(hass, entry)`: the one reader of recorded states, taken out of `debugger.py` (`_async_history`), which then calls it. It also reads the coordinator's published payload for two figures: the learned hot-water windows and the learned heat loss. Recorder executor; at most 10 days; a shorter recorder or an excluded entity gives fewer hours, so `unchecked`.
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

### The rules: seven, each over a small table of roles

| rule | roles | asks when | without it, only this rule found (55 rows x 4 houses) |
|---|---|---|---|
| `same_sensor` | loop return, house return and house supply against the pump's; buffer/hot water; indoor/outdoor | one entity in two slots that hold different water here. Needs no history | 49 of 212 "one sensor twice" |
| `order` | pump pair; house supply over house return; house supply over loop return; indoor/outdoor | the side heat comes from is the cooler, by the median while the pump heats | 208 of 212 swapped pump pairs, 151 of 208 house pairs |
| `hot_water_answer` | every water role | at a hot-water start: a loop, house or buffer sensor jumps; a pump sensor does not move though the tank is warmer; the tank does not warm | 111 to 134 of 168 to 212 for each of six wrong slots, 70 of 156 exchanged tanks |
| `loop_level` | loop return over room | a floor loop too warm for floor heating | 7 of 20 radiator loops answered as floor heating |
| `tank_level` | hot water under the user's minimum | a tank far under its minimum in the hours hot water is asked for | 160 of 196 misplaced tank sensors |
| `building` | learned heat loss | the settled correction stands at the end of the learner's own range | section 3a |
| `power` | compressor meter | the highest draw is over the entered highest | 175 of 216 |

`loop_level` and `tank_level` were one rule. They read different entries, and a finding's id names what its rule read, so a changed hot-water schedule must not re-raise a question about a floor loop.

**What each rule must know, and from where.** Every fact comes from the entries or from what is read. Where one is missing the verdict is `unchecked`, with the reason.

- **Two waters or one: `process_plant.waters_apart(config, params)`**, one function that answers for the supply and for the return. The pre-fill in `flow_meter` and the check both read it; `flow_meter._separated` goes. "True" means that the entries prove two waters. Otherwise the answer is one water or not known, the verdict is `unchecked`, and the page asks whether the sensor sits before or after a tank or valve.

| entered | supply apart | return apart | why |
|---|---|---|---|
| nothing between | no | no | one water, or a tank not mentioned: a stored entry cannot tell "no buffer" from the default 35 litres |
| tank with a probe | yes | yes | the product takes the house's water from that tank |
| tank by volume only | no | no | a volume says that a tank exists, not which pipe it sits in |
| valve in front of every circuit, no probed tank | yes | no | the valve blends the supply; what goes back to the pump is the loops' own return |
| `valve_upper_direct_slab`, no probed tank | no | no | the lower circuit takes its water beside the valve |
| any valve with a probed tank, `two_tank_4way` included | yes | yes | the tank stands between |

  The pre-fill's output is the same as main's over 4,800 combinations of its inputs (`prefill.py`, one hash in both trees). Driven through the check over every piping it is never questioned (`axes.py`, "as the product suggests"). The logged warning on the house-meter page becomes per pair too: it no longer names a right shared return behind a valve.
- **One circuit** (`order` with a house pair): not under `valve_upper_direct_slab`. There the house supply is the valve's blend and the returns carry the slab's hotter tank water. Without this, 7 of 10 houses with a well charged tank are questioned.
- **The pump heats** (`order`): what the mode or the duty sensor says for that hour. In hours where neither says, the pump's or house's water must be warmer than the air indoors and outdoors. Cooling makes that water colder, so this needs no limit, and swapping the pair does not change it. Without a mode, a duty and a water pair: `unchecked`. The entry `no_cooling_circuit` still settles it.
- **A mode word** goes through `pump_mode.validator_for`, as in `pump_signals`. "Heating" from a plain status sensor is then not known. **Home Assistant does not record a select's `options`** (`SelectEntity` and `InputSelect` list it as unrecorded; read in 2026.12.3), so a recorded state never declares its own list. The reader therefore takes the list from the live entity and judges each recorded word against it; without that every select would read as a status sensor.
- **Not a hot-water run** (`order` except the pump pair, and `loop_level` where the return is not known to be apart): needed whenever hot water is **enabled**, whether or not a tank sensor is mapped. Without a duty: `unchecked`.
- **Only the compressor on the meter** (`power`): every heater slot has a signal, or the user has answered. The slots are the space heater and, with hot water, the tank heater. One new setting, `heater_on_power_meter` (yes / no / not answered), asks: "Is an electric heater without a signal of its own on this meter?" "Yes" or no answer: `unchecked`. It is a choice of two with nothing chosen, never a switch: saving the page untouched stores nothing, and a test proves that.
- **The loop is floor heating** (`loop_level`): the lower floor's answer, by the product's default. It is the only answer a one-zone house uses. With zone groups, every group must have a slab. The question names both causes, sensor or emitter answer.
- **The loop's water is made for it** (`loop_level`): a valve in front of it, or no tank at all. A loop that drinks unblended tank water may be warm because the tank is. New in this revision, found by the crossed axes: 68 of 8,064 houses without it, all with the slab beside the valve.
- **Hot water was asked for** (`tank_level`): `dhw_schedule.windows_in_force` for each past quarter of an hour, with the plan's opening rule (`binding`), so day fields, then holiday, then ordinary windows. Three things about the past are not recorded, and each is settled without a guess:
  - *Was that day a holiday?* An hour counts only if both readings ask.
  - *Learned windows* (an empty field) are the plan's published ones. Before the first plan: `unchecked`.
  - *Was the schedule another one then?* Only hours since the entry last changed count (`ConfigEntry.modified_at`). Without it, a weekend window changed to a daily one questions a right tank sensor at once (`extra.py`).

  Away and "optimizer off" come from this integration's own two entities, as before. The entered schedule is in the finding's id. Learned windows stand there as "learned", so their weekly drift does not repeat a notification.

**Every limit, its reason, and what happens without it**

| limit | reason | without it |
|---|---|---|
| running: `thermal_model.on_threshold_kw` | today's one answer to "did the pump run", from the entered lowest power | standby counts as heating |
| 5 hours, 4 hot-water starts | the input's: supply and return needed 5 days for 29 of 30 | one odd hour raises a question |
| newest 20 hours or 12 starts, `power` too | four times and three times the evidence needed, so a sensor given a new job is judged on it. Replaces "propose a day, the user confirms" | a moved sensor or repaired meter is judged on old readings for ten days |
| 99th percentile of the draw | the highest that is not one spike | one spike raises a question |
| 1 °C between two sensors | two right sensors of ±0.5 °C in one water. Used for `order` and for "did not move" | at 0, 7 false in 60 houses with sensors off by up to 1.5 °C; at 1, none; at 2, a third of the swapped house pairs it finds are lost (46 to 30 of 60) |
| 5 °C jump; tank 10 °C warmer | the input's measured spread | mixing in the pipe reads as an answer |
| 12 °C over the room | `SLAB_SEED_MAX_ABOVE_ROOM_K`, today's | today's notice is lost |
| 0.3 and 3 times the answered heat loss | `HOUSE_HEAT_LOSS_SCALE_MIN` and `_MAX`: the range the learner itself allows a house | section 3a: at "twice off", right answers are questioned |
| 15 °C under the minimum | the user's setting, and the input's test | a normal dip after a bath raises a question |
| 1.15 times the entered highest | `draw_range.AGREE_TOLERANCE` | meter error raises a question |

**Dropped: the part-power half of `power`.** A fixed-speed compressor draws less at a lower supply temperature, so part power proves nothing.
**Dropped: the input's rule 6** (a tank that moves faster than the pump can heat it). Run beside the others it adds 16 finds of 708 on the tank slots and power and raises no false question. It needs the entered tank sizes, an assumed highest COP and exceptions for heaters and fires, so it is not worth its rules.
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
| `slab_seed.judge` raises `floor_return_implausible` | notice goes, `loop_level` and `hot_water_answer` own it. The field's help text says "raises a repair notice": it changes in six languages; `refusal` keeps guarding the slab seed exactly as today. Cures both faults: no notice for a radiator loop or in a hot-water run |
| `debugger.sensor_sanity` | counts gaps and flat runs as today; a `setup` row beside it carries the verdicts |
| gap advisor's arithmetic in `sensor.py` | moves beside the check; the sensor entity and the page read one result; `topology.rank_sensor_gaps` stays the ranking |
| highest power: a wrong entry shows only as a false heater latch | `power` |

Not judges of the set-up, so they stay: `InputReader`'s limits (can this value be real at all; the page shows its "implausible") and `accuracy_drift` (are the learners still right; the page shows it).
**Left as today, named:** a radiator loop's return is still refused as a slab seed. Using it would change plans; no finding asks for that. Carry: dismissed: changes plans, needs its own finding.

### Page of outcomes

It works nothing out again: learned or typed and why it waits from `learner_progress_view` and the model-status rows; accuracy from `accuracy.summary()`; highest power per month from the peak ledger. Missing today and counted from the same history, no new store: pump starts per day, electric heater hours, hours with limited capacity ("not known" without the signal). It shows which value is in use, so R12-OWNER-LEARNED-EDITS (#4926, #4927, #4928) lands first; if not, the page ships without that column.

## 2. Both uses of the language model go, in the same release

tvofi, 26 December, on the pre-filling of the 11 answers in the first set-up: "Yes, remove it." And: "But it also means that the simple checks have to be built". Section 3a is those checks; they are in 1a. After 1c the integration makes no AI call and offers no prompt.

- **Goes, from the options:** the catalogue, gates, brief table and builder, tuning prompt, staging, shape guard, step-grid and stored-value checks; `OptionsAssistantMixin`; in `config_flow.py` the menu row, the staged pop, `_F.suggest` with its 50 markers, `assert_registry_marks`; services `export_tuning_brief` and `suggest_settings` with schemas, icons and names in `const.py`; `diagnostics.redacted_published_sections`; the card's assistant section.
- **Goes, from the first set-up:** the menu entries and steps `assistant_setup` and `assistant_setup_ai_task`, their four error texts, `ConfigAssistantMixin`, the set-up catalogue, brief, prompt and parser, the AI Task transport. So `assistant.py` and `assistant_flow.py` go whole, and `ai_task` leaves `after_dependencies` in the manifest.
- **Goes with them:** their texts in `strings.json` and six languages; `tests/assistant.py`, the stand-in `ai_task.py` and the upstream names pinned in `tests/ha_contract.py`; rows in `tests/card.mjs`, `features.py`, `features_surface.py`, `doc_claims.py`, `config_flow_steps.py`, `entities.py`; closures, the mutation ledger's 216 files of the two modules, and the `config_flow` golden.
- **Documents:** `README.md` (set-up flow with its picture, menu, two services, two privacy paragraphs, options menu), `docs/setup.md` (menu picture, both assistant sections), `docs/configuration.md`, `docs/dashboard-card.md`, `docs/architecture.md`.
- **Nothing stored is lost.** The set-up assistant kept its suggestions in memory only; what the user submitted is stored under the ordinary keys, which stay. No migration.
- **Part 0 is not needed any more.** `handoff/r12-owner-assistant-guide-p0` (c8553d64) repairs the reply parser and the 200-character cut in files that 1c deletes. It should not merge.
- Spiked whole: 24 files, 189 lines in and 3,693 out, plus the two new modules. No test was touched.
- **Release line:** "The two AI set-up assistants are gone: the button that proposed tuning values, with the services export_tuning_brief and suggest_settings, and the pre-filling of Quick setup. Your saved answers stay. Quick setup now reads your heat pump's sensors first and proposes the answers they show, and the new Set-up check page finds wrong entries from your own sensors' history, without AI and without internet. Automations that call the two services must drop them." It also says on how many recorded installs the checks were silent or right.

## 3. D12 matrix

### Axes: right entries are never questioned

Own small plant with sensor noise; ten days that end five days after a weekend. Each cell is a **configuration and recorded states read by the spike's own reader**; no fact is set by hand. Everything is crossed with everything (`axes.py`), so a combination cannot be left out by not thinking of it:

| axis | values |
|---|---|
| piping: every selectable `topology_layout` with every way a tank is entered | `no_valve`: no tank, probe, volume only; `single_tank_valve` on one and on two floors: the same three; `valve_upper_direct_slab`: the same three; `two_tank_4way`: probe, volume only. Three of them also with the tank charged 15 K over the need, as a plan does on cheap hours |
| emitter of the loop | floor, radiators |
| season | winter, summer |
| hot water | none; schedule off; two windows a day; one; weekend only; a field for each day; holiday; learned |
| the pump's mode | select and duty sensor; plain status sensor; none |
| house slots | own sensors; as the product pre-fills them; one sensor on a return that is one water |

**5,472 cells, 8,064 houses, 0 questioned.** (Cells with one shared return and a tank between are not right entries and hold no house.) Each condition put back to its wrong reading turns this red:

| reading put back | crossed axes | the review's probes, of 10 |
|---|---|---|
| one yes or no for all pairs (revision 2) | 528 of 4,032 | 10, 10, and 10 for the slab beside the valve without a tank |
| mode word not validated (revision 2) | 62 of 4,032 | 8 |
| every hour judged against the minimum (revision 2) | 468 of 4,032 | 5 and 4 |
| the slab beside the valve taken as one circuit | 160 of 4,032 | 7 |
| the same slab's water taken as made for it | 68 of 8,064 | - |

As designed, all of the review's probes and their nulls give 0 of 10. My plant does not reach every figure of the review (5 where it had 9, for the weekend window): the tanks differ.

### Rows: what is found of wrong entries

55 rows of ten houses. **No false question in 550**, nor with every sensor off by up to 1 °C. With up to 1.5 °C each it is 4 of 550, all a swapped-looking house pair. It is synthetic, with mixed tanks, and proves less than one recording. Figures: wrong entries found of 10; "-": the slot is not in that house.

A pump pair swapped; B indoor and outdoor swapped; C pump return in the loop slot; D loop return in the pump's return slot; E tanks exchanged; F tank sensor outdoors; G highest power at half; H one sensor in both return slots; I pump supply in the house supply slot; J house pair swapped; K the pump's pair and the house's pair exchanged; L pump supply, M pump return in the buffer slot; N radiators answered as floor heating.

| set-up | A | B | C | D | E | F | G | H | I | J | K | L | M | N | silent because |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| direct, floor; cooling, mode known | 10 | 10 | 0 | 0 | - | 10 | 10 | 0 | 0 | 10 | 0 | - | - | - | may be one water |
| direct, radiators | 10 | 10 | 0 | 0 | - | 10 | 10 | 0 | 0 | 10 | 0 | - | - | 3 | may be one water, no floor loop, few hot-water starts |
| buffer, floor | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - | unblended tank water |
| buffer, radiators | 10 | 10 | 9 | 9 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 9 | 0 | no floor loop, few hot-water starts |
| valve, floor; two floors, radiators over floor; two floors, floor on both; no heater, no signal, answered no; hot water by schedule: off; hot water by schedule: two daily; hot water by schedule: holiday | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - | - |
| valve, radiators; two floors, floor over radiators; one zone, radiators, upper answer left at floor | 10 | 10 | 8 | 8 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 8 | 3 | no floor loop, few hot-water starts |
| no hot water | 10 | 10 | 0 | 0 | - | - | 0 | 10 | 0 | 10 | 0 | 0 | 0 | - | - |
| hot water, no tank sensor | 10 | 10 | 10 | 0 | - | - | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - | no tank sensor |
| hot water, no tank sensor, no duty or mode, summer; the same row, 6 K warmer | 10 | 0 | 0 | 0 | - | - | 10 | 10 | 0 | 0 | 0 | 0 | 0 | - | duty not known |
| on/off pump; on/off pump, draw 2 %/K lower below 55 °C | 10 | 10 | 10 | 10 | 9 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - | few hot-water starts |
| wood furnace; two tanks, 4-way valve | 10 | 10 | 10 | 10 | 8 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - | - |
| both heaters metered, both signalled | 10 | 10 | 10 | 10 | 10 | 10 | 8 | 10 | 10 | 10 | 10 | 10 | 10 | - | - |
| both heaters metered, tank heater signalled; both heaters metered, space heater signalled; heaters metered, no signal | 10 | 10 | 10 | 10 | 10 | 10 | 0 | 10 | 10 | 10 | 10 | 10 | 10 | - | heater not answered |
| heaters metered, no signal, answered yes | 10 | 10 | 10 | 10 | 10 | 10 | 0 | 10 | 10 | 10 | 10 | 10 | 10 | - | heater on meter |
| no power sensor | 0 | 10 | 10 | 10 | 10 | 10 | - | 10 | 10 | 0 | 10 | 10 | 10 | - | no power sensor |
| no water sensors | - | 10 | - | - | 10 | 10 | 10 | - | - | - | - | - | - | - | - |
| no house sensors | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - | - | - | 10 | 10 | - | - |
| no pump mode or duty; status sensor in the mode slot, no duty | 10 | 10 | 0 | 0 | 4 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | - | duty not known |
| cooling, no mode or duty; status sensor in the mode slot, no duty, direct, summer | 10 | 0 | 0 | 0 | - | 10 | 10 | 0 | 0 | 0 | 0 | - | - | - | duty not known |
| cooling, no mode or duty, no hot water | 10 | 10 | 0 | 0 | - | - | 1 | 0 | 0 | 10 | 0 | - | - | - | - |
| cooling, no mode, no water sensors | - | 0 | - | - | - | - | 1 | - | - | - | - | - | - | - | cooling not known |
| cooling, valve, no mode or duty | 10 | 0 | 0 | 0 | 9 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | - | duty not known |
| summer | 10 | 6 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 2 | 10 | 10 | 10 | - | few hours |
| mild | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 7 | 10 | 10 | 10 | - | - |
| tank off while away; weekend window, tank cools between | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 10 | 0 | 0 | 0 | - | few hours, few hot-water starts |
| away not recorded | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 10 | 0 | 0 | 0 | - | not known when asked, few hot-water starts |
| first day | 10 | 10 | 4 | 0 | 1 | 10 | 10 | 10 | 0 | 10 | 0 | 0 | 0 | - | few hot-water starts |
| tank by volume, no valve | 10 | 10 | 0 | 10 | - | 10 | 10 | 0 | 0 | 10 | 10 | - | - | - | may be one water, unblended tank water |
| tank by volume, valve | 10 | 10 | 0 | 10 | - | 10 | 10 | 0 | 10 | 10 | 10 | - | - | - | may be one water |
| valve, no tank; valve, no tank, one sensor on the shared return | 10 | 10 | 0 | 0 | - | 10 | 10 | 0 | 10 | 10 | 10 | - | - | - | may be one water |
| valve on the upper floor, slab beside it | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 0 | 10 | 10 | 10 | - | two circuits, unblended tank water |
| valve on the upper floor, slab beside it, tank charged 15 K over the need | 10 | 10 | 10 | 8 | 10 | 10 | 10 | 10 | 10 | 0 | 10 | 10 | 10 | - | few hot-water starts, two circuits, unblended tank water |
| valve on the upper floor, slab beside it, no tank | 10 | 10 | 0 | 0 | - | 10 | 10 | 0 | 0 | 0 | 0 | - | - | - | may be one water, two circuits, unblended tank water |
| hot water by schedule: one daily | 10 | 10 | 10 | 0 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - | few hot-water starts |
| hot water by schedule: weekend | 10 | 10 | 0 | 0 | 10 | 0 | 10 | 10 | 1 | 10 | 1 | 1 | 0 | - | few hours, few hot-water starts |
| hot water by schedule: one day | 10 | 10 | 10 | 8 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - | few hot-water starts |
| hot water by schedule: learned | 10 | 10 | 10 | 1 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | - | few hot-water starts |

`building` is silent in all of them: the heat loss is typed there. Its own rows are in section 3a.

**What is not found.** tvofi's example (C) needs hot water, a duty or single-duty mode reading, and a tank with a probe. Without them the page asks the one before-or-after question. This is less than revision 2 claimed: with a tank entered by volume only, C and H are now silent, because the entries do not say which pipe the tank sits in. A tank probe brings them back. A tank in series in one pipe cannot be entered in this product, which draws a probed tank between both; the question names the piping as the other cause.

**The life of a finding** (`extra.py`), raised, then: the user answers "no tank, no valve" between: cleared. The slot is emptied: cleared. The power figure is corrected, or a heater on the meter is reported: cleared. The meter is not recorded for a while, same entries: kept. The hot-water schedule is changed: the old finding is cleared and the tank judged afresh. An entry the rule does not read changes: same id. One misplaced loop sensor that fails three rules: two repairs, one naming that sensor and one the house pair it is compared with (`order`); without the rule it would be three.

**Same as a row above, by reason.** One tank for rooms and hot water: the buffer is not judged apart. **Three and more zone groups:** a loop sensor is one loop's, as with two floors. **Smart, manual or read-only valve, 4-way valve:** the rules read whether a valve is there and whether a circuit runs beside it. **Fan convectors:** not floor heating, as radiators. **Actuators:** no rule reads which one the program writes. **Solar, battery, flow meters, tariffs:** no rule reads them. **No recorder:** all `unchecked` but `same_sensor` and `building`. **Null control:** with none of these sensors there is no finding, and every plan and golden except the options form is byte-identical. No solver, plan input or plant file changes, so there is no cost per row to compare.

## 3a. The 11 answers of the first set-up

Order of the quick path: **the device page comes first, then the questions** (today the other way round). So every sensor chosen on the sensor page or found by the existing device pre-fill (`device_prefill`, `modbus_prefill`; no second reader) is known when the questions are drawn. `quick_setup.proposed_answers(chosen)` is one table: which sensor answers which question by being there. The page shows such an answer switched on and says which sensor it comes from. Only the submit writes.

A probe can also be picked on the questions page itself. If it speaks for an answer given as "no", the page returns once with that answer switched on; the next submit is taken as it is. A user who switches a proposal off is not asked again.

| answer | what the program can know | check, and when | what the user sees |
|---|---|---|---|
| two zones | a sensor for the lower floor | form | proposed "on": "you chose a lower-floor sensor". History cannot tell: one room follows the other |
| buffer tank | a sensor in the buffer tank | form; then `hot_water_answer` on that sensor after days | proposed "on", and: "switch off if the tank is small: under 100 litres it stores nothing" |
| hot-water tank | a sensor in the hot-water tank | form (shipped "on" already); then `tank_level` and `hot_water_answer` | proposed "on" |
| wood furnace | a wood-tank probe | form, on the same page | page returns once: "you chose a wood-tank sensor". Without a probe it **cannot be known**; help: "a boiler you light yourself, on the same water" |
| wood buffer tank | a wood-tank probe | form, on the same page | as above. Without a probe it **cannot be known** |
| structure | **cannot be known alone** | `building`, after the heat loss is learned | asked together with era, foundation and area. Help: "knock on an outer wall: hollow is timber; on the drawing it is the wall section" |
| era | **cannot be known alone** | `building` | as above. Help: "the year on the energy declaration or deed; after a full re-insulation choose the period whose standard it now meets" |
| foundation | **cannot be known alone** | `building` | as above. Help: "vents low in the outer walls mean a crawl space" |
| heated area | **cannot be known alone** | `building` | as above. Help: "the heated area on the energy declaration (Atemp), basement included if it is heated" |
| lower emitter | the loop's return sensor against the room | `loop_level`, after days; not in the form, one reading proves nothing | asks "is this loop floor heating?", naming sensor and answer. Only one way: a radiator loop answered as floor. The other way **cannot be known**: a cool radiator loop is normal in mild weather |
| upper emitter | **cannot be known**: no slot holds the upper loop's return | none | Help: "warm floor and no radiators upstairs is floor heating". Used only with two zones |

**The expectations in the order, tested** (`first_setup.py`):

- *Chosen probes answer their yes/no question:* **holds.** All eight combinations of the three sensors propose the right answers, nothing is written before the submit, and with no sensor the page shows the shipped answers as today.
- *A loop hotter than floor heating questions the emitter:* **holds, weakly.** Column N: 3 of 10 where the loop is behind a valve or straight on the pump, 0 of 10 on a tank without a valve. A radiator loop is that hot only in cold weather.
- *Learned heat loss far from what the answers imply questions them together:* **holds only for "far" as the learner's own range, 0.3 to 3 times.** At "more than twice off" it questions right answers: a house from before 1960 or from the 1960s, answered by its year and renovated to today's standard. At the learner's end no right answer in the table is questioned, a pre-1960 house at 1.5 times the typical loss included. It finds an area entered 3 times too small or 4 times too large, and 3 of the 20 wrong eras. The page always shows the ratio, as a figure and not as a question.
- *"Area, era and structure":* **four answers, not three.** The entered loss follows area, era and foundation (10 to 20 %); structure does not enter it. Structure matters through the learner: a wrong thermal mass moves the learned loss by 3 to 6 % over all hours, but by the whole factor (0.4 or 2.5) over hours without heat. So the question names all four and none alone.

The rule needs a settled correction (`house_heat_loss_learned`), and a heat loss that is the one the answers give; a typed one is `unchecked`. `accuracy.heat_loss_refit` stays the only place that works out a heat loss.

**Null control.** Whatever the axes of section 3, the answers are read by `loop_level` and `building` alone; `loop_level` is in the 8,064 houses, and `building` reads no axis.

**Hot water answered "no" while the duty sensor shows hot-water runs** is not questioned: the same key is the options switch by which a user leaves hot water to the pump, so "no" may be right. Carry: dismissed: a right entry can look so.

## 4. Alternatives

- **Raise findings where each value is read.** Lost: that is today's four places, and none has history.
- **Let `draw_range` own the entered maximum.** Lost: the latch above hides the evidence.
- **Rules as constants tables per plant kind.** Lost: a new kind needs a new row; the rules read facts, not kinds of plant.
- **Page in the card.** Lost: 24,000-line file held by M5, and it cannot open a field.

- **A stored list of open findings with their entries.** Lost: the id already carries them, and Home Assistant already stores the issue.
- **A tank entered by volume counts as between.** Lost: the product pre-fills the pump's own sensors there, and the check would question its own suggestion.
- **Questions first, device page after, as today.** Lost: a sensor the device page finds could then only contradict an answer already given.
- **Question the building answers at twice or half.** Lost: section 3a, renovated houses.
- **Dismiss a finding for good.** Lost: a new wrong entry in the same slot would then stay silent.

## 5. Evidence plan

1. New `tests/setup_check.py` (classify it in a closure). Fails today: a right radiator loop at 38 °C with the room at 21 °C, and a pump return during a known hot-water run with direct floor heating, must raise nothing; a pump return in the loop slot behind a valve must be asked about, with and without a tank sensor. On the first set-up: a chosen buffer probe must show "buffer tank" switched on.
2. The axes of section 3 crossed, right entries, through the reader, and the pre-fill's own output driven through the check; the rows with wrong entries; the eight cases of a finding's life; the slot table against the forms and `const`; the list of entries each rule reads. Mutations: each limit; the newest-hours cut; the water-warmer-than-air test; the away, schedule, holiday, `modified_at` and duty masks; the live option list; each heater slot; the five readings of section 3, each in every worker process (the spike's first run left the workers unmutated and read green); the hash in the id; `unchecked` in `speak`.
3. Reader: no recorder, excluded entity, two days kept, unit in °F and W, a duty word it does not know, a day at a time. Loop never blocked.
4. Null control: `tests/golden.py` moves only the `config_flow` fixture (claim it); one ordinary box. No matrix or replay: no solver, plan input or plant file is touched.
5. Recorded installs: run locally by the other seat before release, silent or right on every one.
6. `tests/debug_collect.py` patches `debugger.recorder_history` and `tests/features.py` pins `slab_seed.judge`: both follow the moved names. No remaining reader of a removed name; `assistant` and `ai_task` are named nowhere in the package, tests or documents. Rendered options page, **and the card, which loses its assistant section**, in light and dark, desktop and mobile.
7. The first set-up: the eight sensor combinations, the page that returns once, a proposal switched off, an untouched submit, a device page left empty; the handoff of 1c names each of the 11 answers with its check or its "cannot be known".
8. An existing entry set up with the assistant loads, and every stored key is unchanged.

**Architecture score** (`score.py --diff`, main to spike, removal and checks together): **dS 0.0000, NULL, admissible**; no metric rises. Revision 2 stood at -0.0006 by one statement in `debugger._async_finish`. It is paid: the debug report's `setup` row asks the reader by entry id and is handed no coordinator. Two shapes were tried and dropped in revision 2: a weekly throttle in the coordinator (-0.0295) and handing the coordinator to the reader (-0.0113). The gain is lines and one owner, not score. The fixer re-runs it on each pull request: 1a alone does not have the removal beside it.

## 6. No overlap, order, parts

| shared question | owner |
|---|---|
| does an entry fit its history | this group |
| is a submitted form valid; zones and their thermometers | R12-NZONE-CONFIG-FLOW |
| what a field declares, unit, emptying, section | R12-MOVE-M4; the new setting is one row in its table |
| assistant faults: an extra reply field loses the answer; an unchanged proposal counted as a change | gone with the button in the tuning path; gone with the set-up assistant too. R12-CLASS-CLOSE-PRODUCT p1 to p3 touch no assistant file |
| 200-character cut | nobody: the file goes, and p0 with it |
| turns for extra solves on a slow machine | CLASS-CLOSE-PRODUCT p2; this group solves nothing and asks for none |

**Settled:** NZONE-CONFIG-FLOW drops its zone proposals in the tuning path; its zone editor does that job by form.

After: NZONE-CONFIG-FLOW, M4. Hot files: `config_flow.py`, `strings.json`, `translations/`, `coordinator.py` (the `judge` call loses an argument). Pull requests, one release: **1a** reader, rules, page, notices, and the checks of the 11 answers with the new order of the quick path; **1b** outcomes; **1c** removal, last. Never 1c without 1a, never released apart.

## 7. Parts 2 and 3

- **Part 2: nothing is left to build.** The input kept three small jobs for a model: point at the choice that fits a free description, notice a description that contradicts the entries, and a hint on an undecided sensor. After tvofi's decision there is no path to a model, and each has its mechanical counterpart: help text and proposals (3a), the rules of section 1, the before-or-after question. Suggested figures stay undesigned.
- **Part 3.** Not designed: both gates are open. If they hold, it extends `whatif.py` and `async_simulate`; no second simulator.

**Not proven here:** the spike's options page, timer and repairs were compiled and imported, not run in Home Assistant; `speak`, the reader and the first set-up's steps were run with stand-ins. The new texts are not written in the spike, in any language. No script of the test suite was run: `tests/config_flow_steps.py` imports the removed module and stops there, as expected. 

To run the spike again: apply `SPIKE.patch` to a tree of fa4cebecc8, then from its root `PYTHONPATH=tests/hastub:custom_components:<spike folder> python3 <spike folder>/rows.py` (or `rows.py off`, `axes.py`, `axes.py apart|mode|schedule|circuit|tempered`, `extra.py`, `first_setup.py`, `prefill.py`, `slots.py`, `reader.py`). `axes.py` takes about 80 seconds on four cores. Seat tokens: not reported by the harness for this seat.

## 8. The verdict on 87cb6013, and the decision, point by point

| point | answer | shown by |
|---|---|---|
| 1 which waters are apart | one function per pair, read by the pre-fill and the check; not known gives `unchecked` and the page asks; it answers for `valve_upper_direct_slab` | the table in section 1; the review's two set-ups 0 of 10 (10 with the old reading); the pre-fill unchanged and never questioned |
| 2 the mode word | `pump_mode.validator_for`, with the live entity's option list | 0 of 10 (8 with the old reading); summer included |
| 3 the hot-water minimum | only hours `dhw_schedule` asks; the schedule is in the id | 0 of 10 (5 and 4 with the old reading); every schedule form is an axis |
| matrix, "class-open" | crossed axes instead of rows. They found two more readings of the same kind, both on `valve_upper_direct_slab` with a charged tank; both are answered | section 3 |
| the first set-up's pre-filling | removed in 1c, no second outcome left in the note | section 2 |
| the simple checks | 1a, a line for each of the 11 | section 3a |
| zone proposals | dropped by the other group | section 6 |
| notes: the heater setting, the help text, the score | a choice with nothing chosen; the text is listed; dS 0.0000 | sections 1 and 5 |
| note: which slab the return belongs to | unchanged: the lower floor's answer, until `design/r12-owner-emitter-conductance` lands | section 1 |

The nine points of the first verdict stay as revision 2 answered them, but for the figures, which are now over 55 rows.
