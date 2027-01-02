# R13-INPUT-RANKING: one list of which sensor helps most

Measured at `handoff-wip/r13-settings-table-wip` b98e37619a; it merges cleanly with `handoff-wip/r13-card-helpers-wip` 013acfd5ac. Findings #5101, #5183, #5207, #5466, #5488, #5506; ADR-R13-009; the owner's ruling `clear-first-setup`.
Beside this note: `prototype.patch` (the program's half: no card, English only; **older than the live review, whose nine points below change it**), `worth.py` with `worth.txt`, `harnesses.txt`.

**Who owns what.** `setting_ranges.py`: which setting is mandatory. New `input_rank.py` (85 lines): which optional sensors help, in what order, and what is lost without each. `topology.py` only words it, in the home's language, with the sensor names the card already draws.

```
input_rank.INPUTS, in order: key, gain (needed | most | some | little), basis (measured | estimated), loses (a sentence), helps(house)
   missing(config, params, page=all): what this home could use and has not added --> every surface; worked out once, when the home is loaded
   the same with every sensor taken as absent                                 --> R13-FIRST-HOUR's first steps
```

Today four answers disagree for one house: money a month for three sensors (`rank_sensor_gaps`, invented efficiencies 3.2 and 2.6; never the indoor sensor), degrees for six (`rank_sensor_advisor`), a list for pumps without a meter (`feedback_gaps`), and "recommended" typed in three field texts. The overview's list is always empty.

## The order, measured

`worth.py` runs the plan against a house that differs from what the plan believes (heat loss 20 %, efficiency 10 %, hot water 30 %, outdoor 2 K from the forecast), with every sensor and with each taken away. Cost: electricity plus comfort at the plan's own comfort price, less heat left in the house, so money and comfort stand in one order.

Extra a month without the sensor, SEK, lowest and highest over the runs (`worth.txt` has each):

| | runs | extra a month | what the home notices |
|---|---|---|---|
| indoor | 10 | 329 to 3,870,532 | 0.6 to 7 K colder than with every sensor, or up to 3.5 K warmer |
| power meter, a pump that learns nothing without it | 10 | 252 to 26,523 | up to 0.8 K colder or warmer |
| hot water tank | 8 | 66 to 13,732 | tank down to 33 to 35 °C instead of 43, or kept at 50 |
| buffer as a store | 3 | 179 to 5,005 | up to 0.4 K |
| outdoor | 10 | -18 to 2,759 | up to 0.3 K |
| lower floor | 3 | 289 to 3,200 | up to 0.3 K |
| floor return | 5 | -83 to 2,331 | up to 0.2 K |
| power meter, a pump that learns anyway | 2 | 336 to 524 | nothing |

**How firm the order is.** Indoor is first in every run but one: where a tighter house and a less efficient pump cancel out, hot water is. Power meter and hot water tank are equal on average (8,600 and 8,200 over the seven runs with both; the meter ahead in five). The four from buffer to floor return are close and change places between homes. With half the error (three houses) the groups hold and most sums fall: indoor 20,145 to 53,090, tank 4,907 to 5,874, meter 927 to 1,852, buffer 603, lower floor 279 to 439, outdoor 158 to 490, floor return -28 to 117. There the tank is ahead of the meter in all three, so no run settles which of the two goes first. So the sentences, not the places, carry the difference within a group: *most* is the first three, *some* the next four. The sums rank; they are not a bill.

## Shape

- **First setup, sensors page.** It says "Nothing on this page is required" and that without a switch the plan is only shown (the fact is R13-HELP-PAGE's `help_page.paths`), then `missing` over the page's own fields, judged by what the home has answered. A row that hangs on an answer not yet given (hot water, two floors, a store) carries its condition in its words. Both pages take the list through one placeholder. The power meter stays in Options.
- **What is mandatory.** One rule: a setting with no value to start from. That is the weather forecast and the chosen price source's own field. Only those, and the empty name field of a zone, keep Home Assistant's star. Eleven rows (eight comfort, three tuning), the setup pages' fields and four in `zone_flow.py` (133, 221, 227, 228) carry a star today though they already hold a value; they become optional with that value, as every other row that has one. A field that starts empty begins its text with "Optional." on every page: 42 of 72 do not today, three of them in the first setup (`dhw_temp_entity`, `lower_floor_temp_entity`, `heat_pump_online_entity`).
- **Last page, overview, card, entity** print `missing`. Headings carry the gain: Needed, Helps most, Helps, Helps a little; one sentence under the list says it was measured on model homes, not in this one. The card keeps one list and its assign button, shown where the key is a slot.
- **No amount of money a month.** The cost is nearly all comfort and depends on how wrong the plan's belief is, which a home without the sensor cannot know. So `gain` is a word. This is what closes #5207, #5466 and #5488: the sums they are about are gone, not repaired.
- **Entity** `sensor_gap_advisor` keeps its id; its state becomes the number of sensors worth adding.
- **Prefill.** `device_prefill.resolve` records which platform proved each role, `_table_sources` goes (#5101). `modbus_prefill.snapshot` converts a state to its role's unit with `inputs`' own converters (#5183). `prefill_offer.offered` stops at the first device and runs off the event loop (#5506).

**Deleted:** `rank_sensor_gaps` and its five helpers, `rank_sensor_advisor` with every `_advisor_*`, `feedback_gaps`, `_configured`, `_GapTerms`, `_gap_probe_terms`, `_gap_energy_rate`, `_numeric_samples`, `_with_sensor_advisor`, the `sensor_advisor` attribute and its two types, `_sensor_gap_lines`, `_table_sources`; in the card `feedbackGaps`, `feedbackRowHtml`, its dismissal, the degrees page and 17 texts in six languages.
**Price, measured:** package 150 lines in, 715 out. Architecture score +0.2280 (`params_over_10` 6 to 5); the plan's +0.3219 is not reached: one parameter-heavy function goes, and at this base that step is worth 0.2224. `duplication_copies` stays 0. `const_modules_over_50` reads 5 over 4 at the base too: the predecessor owes it. Price and score are the prototype's, before the nine points. Ranking takes 0.7 ms against 3.1 ms, but the prototype runs it on the event loop at every state write (the review measured the entity at 0.05 to 2.3 ms); hence once at load.

## Homes (D12) and null control

- Gates, all run on the prototype: no hot water, two zones, buffer as a store, peak tariff, a list of room sensors (replaces the indoor one), a layered combi tank (#3225), a pump that learns without a meter and one that does not. Adding a sensor removes its own row and moves no other, with two exceptions: meter and frequency sensor answer each other, and in a layered combi tank the buffer's probe is also the hot water's, so adding it removes both.
- **Null control:** no plan input changes. All 57 fixtures of `tests/env_drift.py --all`, prototype against base: every plan is unchanged. Seven move, each only in the leaves this design is about (the new field on the sensors page, `sensor_gaps`, the entity, `sensor_advisor`); the meter stays off the page now, so `config_flow` should not move and the fixer claims six.
- **Updating from v12.0.0:** nothing stored changes, no migration. The entity's unit goes from money to none, so Home Assistant offers once to fix its long-term statistics, and an automation that reads `sek_per_month`, `empty` or `feedback_gaps` stops working: both in the release note. A restart needs nothing: the list is read from the settings alone.

## Alternatives refused

- **A replay for each home.** 3 ms a cycle today for degrees that say nothing about cost, and the first setup has no home to replay yet.
- **Money beside each row, or money where "measured".** See above: it would be a figure about our assumed error, in the user's currency.

## Failing first, by file

1. `tests/config_flow_steps.py` (1 of 1448 checks fails on the prototype: the page's count of fields, which now stays): on the first setup's sensors page the ranked sensors stand in `INPUTS` order; a field is starred exactly when it has no value to start from; for every end state the first setup can reach, a key on both pages has the same sentence on both; the star test walks the zone editor too; `prefill_offer.offered` runs in an executor job.
2. `tests/golden.py` drops `_with_sensor_advisor` from its capture. `tests/entities.py`: for one house the overview, the entity and the card's payload name the same first sensor; price 0, one sample or no series change nothing (#5207, #5466, #5488). The blocks on the two old rankings go (50 lines name them).
3. New `tests/input_rank.py`, or `features_surface.py`: each gate both ways, `needed` and the zone groups among them; every `loses` has all six languages; every ranked key is a slot or a zone's own field; every empty-by-default text starts "Optional." or "Required.".
4. `tests/features.py`: mixed platforms (#5101), W, K and °F (#5183). `tests/card.mjs`: one list, in the payload's order, nothing for an empty one.
5. Mutants: swap two rows; drop each gate; `is not None` in the meter gates; drop the `scale` guard in `_in_role_unit`; take the executor away.
6. Finders' harnesses, both ends, in `harnesses.txt`. Two read a function that is gone; their row says so.

**Commits:** (1) prefill; (2) ranking, surfaces, deletions, card; (3) star and "Optional." texts; (4) docs (`README.md` 620, `docs/dashboard-card.md` 629) and release note. `worth.py` moves to `dev/audit/harnesses/r13_input_worth.py`, `INERT`.
**Hot files:** `strings.json` after HOT-WATER-STEP; card after CARD-HOUSE-ZONES; `config_flow.py` after SETTINGS-TABLE; `sensor.py` after BACKUP-HEATER; `thermal_model.py` after HOT-WATER-STEP; `topology.py` after SEAM-SOLVE-RECORD. **Read again before building:** SETTINGS-TABLE's final `Row.required` and its table of 293 rows (eleven change); CARD-HOUSE-ZONES' card; BACKUP-HEATER and HYBRID-SOURCE, which may add a sensor that needs a row here. R13-FIRST-HOUR reads `missing`, never a list of its own.

## Live review (at 7cec675c63): nine points, all taken

1. *The meter's place was false in the first setup.* `offered` goes; the page asks `missing`. The meter does not join the page.
2. *A pump that gives its frequency needs no meter.* New row `compressor_freq_sensor` with the meter's first gate, beside it; each sentence says either one is enough.
3. *A feature that cannot work without its sensor.* New gain `needed`, first of all: the feature is on, its sensor is missing. House meter (peak tariff or fuse guard), buffer probe (wood furnace). HYBRID-SOURCE and BACKUP-HEATER add theirs here. It is `estimated`: what the switch promises, not a measurement.
4. *Zone groups.* A row's key may be a zone's own field, labelled with the zone's name, opened in the zone editor and not by the card's button. The indoor row is silent when the first group has its own thermometer. The `lower` runs are its measure.
5. *Nothing steers the pump.* One sentence above the list; no gate of ours.
6. *Work on the event loop.* Worked out once at load from the coordinator's own parameters; every surface reads that result.
7. *The last page built twice.* The placeholder is made here, with the switch R13-FIRST-HOUR needs.
8. *Gain and basis reached no person.* Four headings and one sentence, six languages, beside `loses`.
9. *The zone editor's stars.* Included above.

## Open

- **The changes from the live review are decided, not built or measured.** Their runs are the reviewer's.
- **Not run:** the card; `tests/entities.py` and `features_surface.py` on the prototype (they stop at the first deleted name); `worth.py` for zone groups, wood, solar, a fan convector floor, price areas, a slow machine, and the mild and one-zone store homes with the opposite error. The `needed` rows are placed by reasoning and say `estimated`.
- The errors we gave the plan (20 %, 10 %, 30 %, 2 K) are assumed. Half the error was run for three of the six kinds of house; floor return is then worth next to nothing, and stands last of *some* for that reason.
- Wood tank probes, zone groups' own sensors, online, fault and defrost signals are not ranked: nothing measured says where they belong. They keep their own texts.

## For the owner, each with my recommendation

1. **No kronor beside a missing sensor?** Yes, leave them out. A person reads what is lost in a sentence instead of a sum that rests on our guess.
2. **The power meter asked already in the first setup?** No, leave it in Options. In the first setup no home can yet be one of those that learn nothing without it, so the page would ask for something that helps little there.
3. **The star only where a field is empty and must be filled?** Yes. In practice two stars in the whole first setup: the weather forecast and the price source's own field.
4. **The entity counts sensors instead of money?** Yes. One number that follows the list; the price is one statistics repair after the update, and the release note says so.
