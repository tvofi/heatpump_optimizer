Group R12-SIMPLIFY-P14, from R12-OWNER-SPECIAL-CASE-AUDIT: the setup and service rules that were held twice are held once, and the arms no install reaches are gone. Stacked on R12-MOVE-M4-OPTIONS-SCHEMA at d802c2075ef75e6b29db94c840bf29dded2b6eac, which is not merged; every before-figure below is that tree. No budget is raised.

What a user sees: the *Learning Finalize Debug Collection* button is enabled on a new install, unavailable until a collection runs, so a collection started later can be ended with it. An entry whose registry already holds the button disabled keeps it disabled until it is enabled there once.

### Removed, one line each, with what decided it

Decisions are the rows of audit/r12-special-cases-judge `decisions.tsv`, group P14.

- py1-10, M52: "only a newly read price source is read" was written three times (price entity, live prices, scenario); now `inputs.newly_read`. Decided by: one question, one owner.
- py1-19, py1-02: two compares of a stored and a posted value; now `const.same_setting`, and `finite_float` for the assistant's number. Decided by: two answers to one question.
- py1-28, py2-02: number repair and choice repair were two passes and two warnings; now `entry_config.stored_repairs` and one warning. Decided by: the same repair over every typed field.
- py2-23, py2-24: "a cause is named only when it is every entry's" was written twice; now `services._shared_reason`.
- py2-06: the stored draw floor and the drift reference read through `typed_number` and `finite_float`. Decided by: the reader kept its own finite test.
- py2-08: `OPTIMIZATION_MODE_STATES`, an alias of `OPERATION_MODES`.
- py3-06: the debug button's disabled default. Decided by: Home Assistant reads it once, at first registration, so it hid the button for good.
- py3-09: the climate entity's own gate on the effective displacement, and the slot list in `entity.py`; the list lives in `heat_curve.py`, beside the rule.
- py3-19: the default device name typed out three times; now `const.DEFAULT_DEVICE_NAME`.
- py4-42: the heat price rounded a second time in `hybrid_source.py`; now `heat_price.heat_prices`.
- py1-12, in part: the label path in `refused_fields`; now `field_label`.
- py2-12: the arms for a `hass` that cannot key a table. Only a test double reached them.
- py4-52: the NaN humidity arm. `open_meteo` admits finite values only.
- M50: `_scale_stat_value`'s arm for a unit none of its callers passes.

### Rows left in, with the reason

- py1-31, `DATA_ONLY` derived from `_SETUP_FIELDS`: `config_flow` imports `entry_config`, and setup and the coordinator read `placed`, so the derivation needs the import the other way round. `tests/config_flow_steps.py` already derives the set and fails when it moves.
- py1-12, the list of error codes that name a field: naming every refused field that has a range puts a field into another field's message. A page with a stored thermal mass out of range and the minimum power above the maximum reads "house_thermal_mass (0.5 – 80 kWh/°C)" today, and would read "house_thermal_mass (0.5 – 80 kWh/°C), heat_pump_min_power (0 – 10 kW)" in the out-of-range text, although 0 to 10 kW was not broken.
- py3-09, `commanded` over the slot list: read from the raw settings it answers differently for a stored None topic (210 of 1331 odd stored triples), and by computed attribute it raises the gate metric `computed_attr_access`. The function keeps its three fields.
- py2-08, `HEAT_PUMP_ACTION_STATES`: it is not an alias; its members come from the plan's producers.
- a5 `patches/P2` edits `pump_arbiter.py`, which is not this group's file and has no P14 row. Not applied.

### Rules and constants added

- `inputs.newly_read`, `const.same_setting`, `entry_config.stored_repairs` with `_mistyped`, `services._shared_reason`, `config_flow._reads_price_entity`: each stands for the copies above; without it they return.
- `const.DEFAULT_DEVICE_NAME` and `heat_curve.COMMAND_SLOTS` moved, not new. No threshold, gate, flag or per-house rule is added. `same_setting`'s 1e-9 is the assistant's own tolerance, now the options flow's too.

### Combination matrix

The diff reaches the forms, the entry's repair, the services and what entities show. It touches no solver, no plan input's value and no plant model. The rules decide by stored settings alone, so their inputs are enumerated.

| axis | rows | behaviour | test |
|---|---|---|---|
| price source and entity, before and after a save | 144 | same on every row | harness `price` |
| scenario source, template, entity, on or off | 512 | same on every row | harness `scenario` |
| grid-fee entity read or not, before and after | 64 | same on every row | harness `live`; the export price takes the same function |
| every parsed option with each wrong kind of value | 2124 | same on every row | harness `repairs` |
| heat-curve outputs: two topics, curve entity, state topic | 16 | same on every row | harness `commanded` |
| failing entries of one to three, any causes | 399 and 399 | same on every row | harness `whatif`, `notrun` |
| zones, emitters, valves, stores, heat sources, cooling, optional sensors | 73 vectors, 27477 pairs | ledger byte-identical, two vectors fail in both trees | `tests/generality_matrix.py` |
| the golden houses' plans | 57 | equal in both trees | `tests/env_drift.py --capture` |

With every plan equal, the bill plus comfort is equal on every row and none is worse; no replay in an independent plant was run.

## Head

`9ecadb1852c25da6b06ab7c5cf6a746e781c3259`

## Mutation proof

`PROOF custom_components/heatpump_optimizer/draw_range.py:854 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

All 32 mutation sites the diff adds are pinned under `tests/mutation_ledger/killed_by/`, with no survivor. The 34 pins whose line left the tree are deleted.

## Null control

The harness with `--base HEAD` reads 0 on every `_differ` line. The base tree is the null of each figure: against it the folded rules differ on three kinds of input only. A number and its text, or a copy 1e-10 away, are now one setting (12 pairs in the flow, the like in the assistant). A number past a double is refused where the assistant's compare, the drift reference and the draw floor raised `OverflowError`.

## Figures

- rows that differ, per folded rule: repairs 0 of 2124, commanded 0 of 16, price 0 of 144, scenario 0 of 512, live 0 of 64, same_flow 12 of 441, same_assistant 37 of 441, drift 13 of 100, floor 1 of 10, number 0 of 30, whatif 0 of 399, notrun 0 of 399: `python3 dev/audit/harnesses/r12_simplify_p14_ab.py --base d802c2075e`
- production lines 21163 to 21129 and branches 2457 to 2420 over the 19 files, counted from their syntax trees; the diff itself: `git diff --shortstat d802c2075e -- custom_components`
- structure: class_excess_loc 15449 to 15447, module_excess_loc 19922 to 19914, recorded: `python3 tests/structure.py`
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff d802c2075e`

## Raise justification

Payments tried: none by this group, which raises no budget. The cap that reads as raised against main, `spans` in `tests/features_frozen_budgets.json`, rises in the stack this branch sits on; `git diff d802c2075e HEAD -- tests/features_frozen_budgets.json` is empty. The justification belongs to the pull request that carries the raise.
The line below is the whole stack against main, as the gate measures it; this group's own diff against its base is NULL, under `## Figures`.
Architecture score: dS +2.3443 WORSENS

## Red checks

The scripts the diff reaches were run at this branch and those red were run at the base. Each red below is red at the base with the same failing checks; the cheaper detector is the base's own run, and none belongs to this group.

- `tests/stress.py`: the same six, four of them coverage of scenarios the base re-plans against main.
- `tests/features_dhw.py`: #4437, 3.414 kWh in both trees.
- `tests/features_plan.py`: the two combi exchange checks.
- `tests/card.mjs`: Tidy up with 32 zones. `tests/card_drift.mjs`: 49 states against main; the card is not touched here.
- `tests/entities.py`: the unpinned total, 1569 sites at the base and 1565 here, against a cap of 779.
- `tests/typing_ruler.py`: one `no-any-return` in `optimizer.py`.
- `tests/harness_headers.py`: the same five headers and one CPU bound.

- `budget-raise-gate`: the raise is the base's, `spans` in `tests/features_frozen_budgets.json`; this diff raises no row and lowers two in `tests/structure_budgets.json`. The gate itself is the detector, and it waits for tvofi's review at the head.

- `prepr.sh`'s inline walks: `dev/audit/harnesses/duty_switch_seeded_descent.py` pins no thread count, a file of the base this diff does not touch; the script itself is the detector.

The branch does not merge cleanly into main, and the base alone does not either: 12 files conflict at the base and 16 here. The four more are `entity.py`, `tests/structure_budgets.json` and two ledger rows of `config_flow.py`.

Changed pins, by name: the missing-unit rows of `_scale_stat_value`, the unkeyable `hass`, the NaN humidity, the disabled debug button (three checks in `tests/entities.py`), the assistant's 1.0 against "1.0", the migration's warning count, the README's count of disabled entities, and the module that owns the curve gate in `dev/audit/config/supported_installs.json`.

The body lint did not read the red history here; it is read before the merge.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
