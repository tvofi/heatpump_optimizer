# R13-INPUT-RANKING: one list of which sensor helps most

Measured at `handoff-wip/r13-settings-table-wip` b98e37619a; it merges cleanly with `handoff-wip/r13-card-helpers-wip` 013acfd5ac. Findings #5101, #5183, #5207, #5466, #5488, #5506; ADR-R13-009; the owner's ruling `clear-first-setup`.
Beside this note: `prototype.patch` (the program's half: no card, English only), `worth.py` with `worth.txt`, `harnesses.txt`.

**Who owns what.** `setting_ranges.py`: which setting is mandatory. New `input_rank.py` (85 lines): which optional sensors help, in what order, and what is lost without each. `topology.py` only words it, in the home's language, with the sensor names the card already draws.

```
input_rank.INPUTS, in order: key, gain (most | some | little), basis (measured | estimated), loses (a sentence), helps(house)
   offered(keys):   a page's own fields, before the home is known --> the sensors page of the first setup
   missing(config): what this home could use and has not added    --> last page of setup, overview, entity, card
```

Today four answers disagree for one house: money a month for three sensors (`rank_sensor_gaps`, invented efficiencies 3.2 and 2.6; never the indoor sensor), degrees for six (`rank_sensor_advisor`), a list for pumps without a meter (`feedback_gaps`), and "recommended" typed on two fields. The overview's list is always empty.

## The order, measured

`worth.py` runs the plan against a house that differs from what the plan believes (heat loss 20 %, efficiency 10 %, hot water 30 %, outdoor 2 K from the forecast), with every sensor and with each taken away. Cost: electricity plus comfort at the plan's own comfort price, less heat left in the house, so money and comfort stand in one order.

@TABLE@

## Shape

- **First setup, sensors page.** "Nothing on this page is required", then the ranked sensors with what is lost without each. The power meter joins the page: it is second in the order and today is asked only in Options.
- **What is mandatory.** One rule: a setting with no value to start from. That is the weather forecast and the chosen price source's own field. Only those keep Home Assistant's star. Eleven rows (eight comfort, three tuning) and the setup pages' fields carry a star today though they already hold a value; they become optional with that value, as the other 282 rows are. A field that starts empty begins its text with "Optional." on every page: 42 of 72 do not today (`dhw_temp_entity`, `heat_pump_online_entity` and 40 in Options).
- **Last page, overview, card, entity** print `missing`. The card keeps one list and its existing assign button; every ranked key is a slot that button can open.
- **No amount of money a month.** The cost is nearly all comfort and depends on how wrong the plan's belief is, which a home without the sensor cannot know. So `gain` is a word. This is what closes #5207, #5466 and #5488: the sums they are about are gone, not repaired.
- **Entity** `sensor_gap_advisor` keeps its id; its state becomes the number of sensors worth adding.
- **Prefill.** `device_prefill.resolve` records which platform proved each role, `_table_sources` goes (#5101). `modbus_prefill.snapshot` converts a state to its role's unit with `inputs`' own converters (#5183). `prefill_offer.offered` stops at the first device and runs off the event loop (#5506).

**Deleted:** `rank_sensor_gaps` and its five helpers, `rank_sensor_advisor` with every `_advisor_*`, `feedback_gaps`, `_configured`, `_GapTerms`, `_gap_probe_terms`, `_gap_energy_rate`, `_numeric_samples`, `_with_sensor_advisor`, the `sensor_advisor` attribute and its two types, `_sensor_gap_lines`, `_table_sources`; in the card `feedbackGaps`, `feedbackRowHtml`, its dismissal, the degrees page and 17 texts in six languages.
**Price, measured:** package Python 151 lines in, 716 out. Architecture score +0.2280 (`params_over_10` 6 to 5); the plan's +0.3219 is not reached: one parameter-heavy function goes, and at this base that step is worth 0.2224. `duplication_copies` stays 0. `const_modules_over_50` reads 5 over 4 at the base too: the predecessor owes it. Ranking takes 0.7 ms against 3.1 ms, and is no longer run each cycle in the coordinator.

## Homes (D12) and null control

- Gates, all run on the prototype: no hot water, two zones, buffer as a store, peak tariff, a list of room sensors (replaces the indoor one), a combi tank whose buffer probe already reads, a pump that learns without a meter and one that does not. Adding any one sensor removes its own row and moves no other.
- **Null control:** no plan input changes. `tests/golden.py` must show no drift but the missing `sensor_advisor` key; the plan of an existing home is the same to the bit.
- **Updating from v12.0.0:** nothing stored changes, no migration. The entity's unit goes from money to none, so Home Assistant offers once to fix its long-term statistics, and an automation that reads `sek_per_month`, `empty` or `feedback_gaps` stops working: both in the release note. A dashboard tab left open shows the count as money until it is reloaded. A restart needs nothing: the list is read from the settings alone.

## Alternatives refused

- **A replay for each home.** 3 ms a cycle today for degrees that say nothing about cost, and the first setup has no home to replay yet.
- **Money beside each row, or money where "measured".** See above: it would be a figure about our assumed error, in the user's currency.
- **Keeping both lists, aligned.** Two owners of one fact; the ruling asks for one.
- **Typing the order in the field texts.** Six languages times each change of order.

## Failing first, by file

1. `tests/config_flow_steps.py`: on the first setup's sensors page the ranked sensors stand in `INPUTS` order; a field is starred exactly when it has no value to start from; the power meter is on the page; `offered` runs in an executor job.
2. `tests/entities.py`: for one house the overview, the entity and the card's payload name the same first sensor; price 0, one sample or no series change nothing (#5207, #5466, #5488). The blocks on the two old rankings go (50 lines name them).
3. New `tests/input_rank.py`, or `features_surface.py`: each gate both ways; every `loses` has all six languages; every ranked key is a slot; every empty-by-default text starts "Optional." or "Required.".
4. `tests/features.py`: mixed platforms (#5101), W, K and °F (#5183). `tests/card.mjs`: one list, in the payload's order, nothing for an empty one.
5. Mutants: swap two rows; drop each gate; `is not None` in the meter gates; drop the `scale` guard in `_in_role_unit`; take the executor away.
6. Finders' harnesses, both ends, in `harnesses.txt`. Three read functions that are gone; their row says what answers instead.

**Commits:** (1) prefill; (2) ranking, surfaces, deletions, card; (3) star and "Optional." texts; (4) docs (`README.md` 620, `docs/dashboard-card.md` 629) and release note. `worth.py` moves to `dev/audit/harnesses/r13_input_worth.py`, `INERT`.
**Hot files:** `strings.json` after HOT-WATER-STEP; card after CARD-HOUSE-ZONES; `config_flow.py` after SETTINGS-TABLE; `sensor.py` after BACKUP-HEATER; `thermal_model.py` after HOT-WATER-STEP; `topology.py` after SEAM-SOLVE-RECORD. **Read again before building:** SETTINGS-TABLE's final `Row.required` and its table of 293 rows (eleven change); CARD-HOUSE-ZONES' card; BACKUP-HEATER and HYBRID-SOURCE, which may add a sensor that needs a row here. R13-FIRST-HOUR reads `missing`, never a list of its own.

## Open

@OPEN@
