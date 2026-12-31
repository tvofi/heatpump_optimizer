# D4-s2, audit round 13: the config flow and the blueprints (D4.M2)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Machine: cloud box B6, 4 cores. All numbers are counts or ratios; none is a timing.

## Method

Every options page, wizard step, repair flow and zone form was rendered through `tests/hastub` under five configurations so conditional rows appear, in six languages. Saves went through the real page handlers and what was stored was passed to the production function that uses it. Blueprint YAML files were loaded as shipped and run with jinja2 against events and states the production code builds. Reading and listing was partly done by helper agents; every judgement and number is the seat's.

## Findings

| id | severity | finding | measured | perturbed |
|---|---|---|---|---|
| D4-s2-01 | high | Notifications blueprint: with shipped defaults the monthly receipt is never delivered (0 of 12) | 0/12 receipts delivered | 12/12 |
| D4-s2-02 | medium | Options pages save six features as on while the neighbouring default keeps them inert, without a word | 6/6 pairs saved inert | 5/6 |
| D4-s2-03 | medium | EV headroom blueprint: at the default 5/2 kW thresholds the charger switches itself on and off all day | 11/36 cells cycling | 0/25 |
| D4-s2-04 | medium | Price-peak blueprint: default thresholds 0.4/0.25 leave 5 of 7 Swedish price days never switching properly | 2/7 days switching both ways | 4/7 |
| D4-s2-05 | medium | VAT multiplier takes a VAT rate: 0.25 typed for 25 % is saved and cuts every price to a quarter | 6/6 rates accepted | 0/6 |
| D4-s2-06 | medium | Manual-plan blueprint: says heating is pinned when only hot water is, and repeats after every reload | 4 messages for one plan | 0/1 false claims |
| D4-s2-07 | medium | AI assistant options page shows English sentences and raw keys in all five other languages | 20 English cells | 18 |
| D4-s2-08 | low | Four options errors send the user to a page or a control the options dialog does not have | 6/6 languages with a dead page name | 5/6 |
| D4-s2-09 | low | German dialog mixes Sie and du: 62 texts formal, 203 informal, 8 pages use both | 8 pages using both | 61 formal |

### D4-s2-01 Notifications blueprint: with shipped defaults the monthly receipt is never delivered (0 of 12)

With the defaults of notifications.yaml (receipt on, quiet hours 22:00-07:00) none of 12 month-end receipt events leads to a message, because the event fires at the first settlement after local midnight and the blueprint drops it in quiet hours.

ledger.roll_receipts freezes the closed month at the first settlement of the new month; Notifier.handle fires the event once per month key and never again; the blueprint branch carries "not quiet" with no wait or retry. The same drop loses a stale-input or stale-plan alarm that begins in quiet hours and lasts all day: 9 of 24 start hours. The help text says only that "only the comfort alert is sent" in quiet hours, not that the others are lost.

- Run: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/quiet_drop.py` (`--perturb`: default quiet_end set to 00:00)
- Metric: Of 12 month closes run through the real rollover, notifier and blueprint YAML at a 30 min cycle, how many send a message
- Control: 12/12 (quiet hours off (start equals end): every receipt is sent)
- Property: An event that fires once is delivered or deferred, never silently discarded by a default the user did not choose for it
- Seams: `grep -n 'not quiet' blueprints/automation/notifications.yaml`
- Fix scope: Hold a message that quiet hours stop until quiet_end (for example wait_for_trigger at quiet_end, re-reading the toggle), for the four branches that check quiet; the comfort branch is untouched.

### D4-s2-02 Options pages save six features as on while the neighbouring default keeps them inert, without a word

Six settings (silent windows at power 1.0, fuse guard at 0 A, solar panels at 0 kWp, fee rules under fee mode None, peak hours and weekends off-peak at factor 1.0) save without error and have zero effect while the companion field keeps its shipped default.

Each page judges its fields singly. Production returns None or zero for the pair (silent_mode.compose at fraction >= 1, solve_record.fuse_caps with no fuse, pv.forecast_production_kw at 0 kWp, GridFeeSchedule at mode none, tariff.window_factors at factor 1.0). The product already refuses the same shape elsewhere (4 of 4 controls), including the identical silent-window pair on the pre-fill page (silent_mode_fraction_uncapped). Some companions disclose it in their own help ("1.0 caps nothing"); the solar page does not mention 0 at all.

- Run: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/inert.py` (`--perturb`: grid_connection page judged with config_flow._silent_schedule_errors, the pre-fill page's own rule)
- Metric: Pairs (setting, companion at its shipped default) saved with no error whose production effect equals the setting being absent
- Control: 6/6 (live_when_filled: with the companion filled in every pair has an effect)
- Property: A setting a page accepts has an effect, or the page says at the save that it has none and which field to change
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/inert.py`
- Fix scope: Judge the pair in the page check (or show a note on the page) for the six pairs, one shared table; resembles the silent-window rule already on the pre-fill page.

### D4-s2-03 EV headroom blueprint: at the default 5/2 kW thresholds the charger switches itself on and off all day

In 11 of 36 fuse, house-load and charger combinations the default thresholds switch the charger at every sensor update (48 times in 24 h) though nothing else in the house changes.

Cost Power Headroom is the limit minus the current house draw, so a started charger lowers the figure by its own power. When that exceeds the 3 kW between the thresholds the stop trigger fires, headroom returns, and the start trigger fires. The help says only to keep stop below start "so the two do not fight"; it does not say the gap must exceed the charger's power.

- Run: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/ev_cycle.py` (`--perturb`: start threshold set to charger power + 2.1 kW)
- Metric: Of grid cells where the charger starts, those switched 4+ times in 48 sensor updates with a constant house load
- Control: 0 (a 0 kW charger never cycles)
- Property: A control blueprint accounts for the draw it switches itself
- Seams: `grep -ln 'headroom_sensor' blueprints/automation/*.yaml`
- Fix scope: Ask for the charger power (or require the gap) and compare headroom plus the running charger's draw against the stop threshold.

### D4-s2-04 Price-peak blueprint: default thresholds 0.4/0.25 leave 5 of 7 Swedish price days never switching properly

At the defaults 0.4 and 0.25 per kWh only 2 of the project's 7 non-flat SEK price days switch both ways; on 5 the price never falls below 0.25, so four winter days are "expensive" all day and the shoulder day enters Economy and never returns.

The defaults are plain numbers "in your currency". The five SEK days bottom out at 0.40 or above, and at a euro level (SEK / 11) only 1 of 7 days switches. A numeric_state trigger fires on crossing only, so a price that starts above 0.4 never sets the mode, and one that rises past it leaves the house in Economy, which lowers the comfort floor by 1.5 K.

- Run: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/peak_defaults.py` (`--perturb`: thresholds raised to 1.6 / 1.2)
- Metric: Of seven non-flat price profiles, days on which the default thresholds give at least one up and one down crossing
- Control: 7/7 (thresholds at the day's own 75th and 40th percentile switch every day)
- Property: A shipped default works at the price level of a supported currency, or the input has no default and says what to enter
- Seams: `grep -nE 'price_high|price_back_down' blueprints/automation/economy_mode_on_price_peak.yaml`
- Fix scope: Trigger on the day's own price level (the integration publishes the day's prices) or drop the two defaults and state how to choose them.

### D4-s2-05 VAT multiplier takes a VAT rate: 0.25 typed for 25 % is saved and cuts every price to a quarter

The entities page accepts each of six real VAT rates (0.19 to 0.255) as the VAT multiplier without a notice, and the parsed prices become 0.19 to 0.255 of the sensor's instead of 1.19 to 1.255.

The selector runs 0.0 to 2.0 and nothing judges the value; prices_from_entity_attributes multiplies by it. 0.0 is accepted too and leaves only the surcharge. The help says "value x VAT + surcharge", which a user who reads the label VAT as a rate can miss. The percent form (25) is refused by the range.

- Run: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/vat_kind.py` (`--perturb`: price_vat selector minimum set to 1.0 in memory)
- Metric: EU VAT rates saved as the multiplier with no error; and mean parsed price over mean sensor price after the save
- Control: 1.19 to 1.255 (the factor form of the same rates raises the price as it should)
- Property: A number of the wrong kind that a field can recognise is refused or questioned before it prices the plan
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/wrong_kind.py`
- Fix scope: Refuse or warn below a plausible multiplier (a tax-free share such as 0.8 is conceivable; 0.3 and below is not) and name 1.25 as the form for 25 % in the help.

### D4-s2-06 Manual-plan blueprint: says heating is pinned when only hot water is, and repeats after every reload

For a plan that pins hot water only, notify_on_manual_plan.yaml sends "Heating slots are pinned until <raw ISO timestamp>", and one unchanged plan gives 4 messages over 3 reloads instead of 1.

The space plan sensor's manual_override is ManualOverride.state_at for both channels, and the message never reads space_slots or dhw_slots. The condition compares expires_at with the previous state only, and an unavailable state carries no attribute, so each reload or failed update reads as a new override. notify_wood_cheaper_window.yaml guards that very case. expires_at is printed as stored, offset and all.

- Run: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/manual_note.py` (`--perturb`: plan pins heating too (false_heating_claim))
- Metric: Messages sent for one unchanged manual plan over three unavailable-and-back cycles; and messages naming heating for a hot-water-only plan
- Control: 1 (no reload: one message)
- Property: A notification names what the plan pins, in local time, once per plan
- Seams: `grep -n 'manual_override' blueprints/automation/*.yaml`
- Fix scope: Name the pinned channels from space_slots and dhw_slots, format expires_at as local time, and skip a from_state of unavailable or unknown.

### D4-s2-07 AI assistant options page shows English sentences and raw keys in all five other languages

On the options assistant page 20 of 55 worded page, placeholder and language cells show English text to a Swedish, Danish, Norwegian, Finnish or German user: the instruction banner, the review banner and the review list; every other spliced text is translated.

assistant_flow writes "Copy the prompt below...", "Assistant proposal review...", "Proposed changes:", "Refused:", "unset" and reason codes such as out-of-range as literals into description_placeholders. A brief that cannot be built names the raw key combi_store (separate, layered, ...) rather than its label, on a store whose combi answer is still unasked, the state a migration leaves.

- Run: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/splice.py` (`--perturb`: German stage_banner supplied in memory)
- Metric: Cells (page, placeholder, language) whose spliced value holds a 4+ word sentence identical to English; the AI prompt itself is left out
- Control: 35 of 55 (the remaining worded cells are translated)
- Property: Text the code splices into a translated page comes from the translation files
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/splice.py`
- Fix scope: Move the banners, list headings, "unset" and the reason classes to the translation files, and name fields by their label as refused_fields does elsewhere.

### D4-s2-08 Four options errors send the user to a page or a control the options dialog does not have

freq_control_needs_modulating names "House and heating system", which is no page in any of six languages (the setting is on Thermal model (expert)), and three hybrid-source errors say "Choose the single-tank valve layout", which no options field offers.

The page was renamed and split; the error kept the old name. The tank layout is chosen on the card's Setup page (apply_topology), which the errors do not say.

- Run: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/places.py` (`--perturb`: the real page title written into the English error in memory)
- Metric: Languages in which the named page matches no title, menu, field or option label; and layout errors with no layout control in the flow
- Control: 0/102 (every Configure path the card prints resolves to a real menu label in six languages)
- Property: A refusal names a place that exists under that name in the user's language
- Seams: `grep -nE 'House and heating system|single-tank valve layout' custom_components/heatpump_optimizer/strings.json`
- Fix scope: Point the first error at Thermal model (expert) and the three layout errors at the card's Setup page, in every language.

### D4-s2-09 German dialog mixes Sie and du: 62 texts formal, 203 informal, 8 pages use both

62 German leaves address the user as Sie and 203 as du; eight config and options pages use both forms on one screen, the first setup page among them.

Texts added at different times took different forms; the menus and the assistant say Sie, most field help says du.

- Run: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/register.py` (`--perturb`: options menu description rewritten to du in memory (formal leaves))
- Metric: German leaves with an unambiguous formal form, with an informal one, and pages holding both
- Property: One form of address per language across the dialogs
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/register.py`
- Fix scope: Rewrite the 62 formal leaves to du, the majority form; add the check to the copy lint.

## Non-findings

- Every rendered field, option, section and page title has text in six languages, and every placeholder is filled: 55 pages, 458 fields, 0 missing, 0 unfilled (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/texts.py`)
- Every validation error key has a string in every language (F3), and every key a cell uses exists: 0 missing; 0 used keys without a string (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/cells.py`)
- Every numeric option refuses a value outside its range, a text and an empty value: 500 of 500 refused over 125 fields (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/wrong_kind.py`)
- A wrong unit in a numeric field (W, percent, hundredths, Fahrenheit, minutes) is refused by the range; the 8 accepted are harmless or degenerate defaults (VAT is finding 05): 84 of 92 refused (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/wrong_kind.py`)
- I2: every required field on the way to the first plan has a default or a picker, except the Tibber token, a credential that can have neither; screens 5 (finish now), 8 (quick), 11 (describe), 11 (expert): 1 required free value per path (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/setup_path.py`)
- Every Configure path the card names exists under that name in the options menus, six languages (C1): 102 steps, 0 dead (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/places.py`)
- The three repair flows, the zone editor and 18 services have complete texts and icons, and the zone editor saves: 0 missing; 2 zones saved (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/cells.py`)
- Lead disproved: the learned heat-curve help says at most 0.6 degrees a week against MAX_DOWN_PER_WEEK 0.5; steps of 0.2 on days 0, 3 and 6 do reach 0.6: no contradiction found (`reading curve_learning:_step_down; numeric help claims compared by hand with the module constants`)
- Lead disproved: combi_note is not English-only; an earlier splice run also showed English because the stub loads no translations (harness gap, since closed): COMBI_STORE_NOTE holds 6 languages (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/splice.py`)
- Known open D4-s2-02 no longer reproduces: the German text reads {entry_ids}: False (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/cells.py`)
- Known open D4-s2-03 no longer reproduces: no escaped letters in the hot-water minimum error: False (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/cells.py`)
- Known open D4-s2-04: an untouched zones page now stores one zone; its "Leave defaults" sentence is unchanged and now true: False (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/cells.py`)
- Known open D4-s2-06 no longer reproduces: the zones page shows the overwrite warning: False (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/cells.py`)

## Fields per page

`texts.py` prints the count per page. The largest is Heating system and heat storage (options.building): 62 fields over all its conditional rows. Setup, untouched answers: 19 fields on the shortest path, 33 quick, 50 describe, 64 expert.

What a new user must know: a Tibber token or a price sensor, and a weather entity; everything else has a default or can be left empty.

## Harnesses

- `dev/audit/rounds/round13/D4/s2/rig.py`
- `dev/audit/rounds/round13/D4/s2/bp.py`
- `dev/audit/rounds/round13/D4/s2/texts.py`
- `dev/audit/rounds/round13/D4/s2/wrong_kind.py`
- `dev/audit/rounds/round13/D4/s2/vat_kind.py`
- `dev/audit/rounds/round13/D4/s2/inert.py`
- `dev/audit/rounds/round13/D4/s2/splice.py`
- `dev/audit/rounds/round13/D4/s2/places.py`
- `dev/audit/rounds/round13/D4/s2/quiet_drop.py`
- `dev/audit/rounds/round13/D4/s2/manual_note.py`
- `dev/audit/rounds/round13/D4/s2/peak_defaults.py`
- `dev/audit/rounds/round13/D4/s2/ev_cycle.py`
- `dev/audit/rounds/round13/D4/s2/setup_path.py`
- `dev/audit/rounds/round13/D4/s2/cells.py`
- `dev/audit/rounds/round13/D4/s2/register.py`

`rig.py` and `bp.py` are shared helpers and print nothing. `bp.py` installs jinja2 3.1.6 into a private temporary directory when the interpreter has none.

## Unfinished and limits

There is no Home Assistant frontend on the box and no recorded render was handed over: section layout, focus and how the frontend shows a refused form are inferred from schema and strings through tests/hastub, and selector refusals rest on the stub (which mirrors vol.Coerce plus range). Home Assistant's template helpers and numeric_state/state triggers are stood in for in bp.py and the blueprint harnesses.

## Exposure

No earlier finding was read beyond the known-open list in the task. Code comments cite old finding ids (context only). docs/ and GitHub not read.

## Leads

- custom_components/heatpump_optimizer/notifier.py `Notifier.handle`: A standing alarm (input or plan stale) fires once on its rising edge and never again while it lasts, so any consumer that drops it once never learns of it; the blueprint side is finding D4-s2-01.
