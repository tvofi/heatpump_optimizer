One table says what every setting is: its page, key, default, range, unit, when it shows and its section. The options form, the set-up wizard, the actions, the comfort learner, the store and the setup check read that table. One judge checks the configuration a save would leave, on every way in, and only where the save touches the pair. The same judge runs at start-up and raises a notice, so a fault stored long ago is found too.

Refs #4423, settled here: the six texts name the figures they take. Closes #5099, closes #5107, closes #5111, closes #5113, closes #5147, closes #5149, closes #5169, closes #5172, closes #5223, closes #5276, closes #5304, closes #5325, closes #5397, closes #5407, closes #5467.

What a user notices:

- A live grid fee without its sensor, a VAT rate typed as 0.25, and the buffer tank's sensor chosen for the floor loop are refused with a text that says what to do. Stored already, each raises one repair notice per home, which goes when it is put right and stays ignored once ignored.
- The mixing valve set to *Commanded by the optimizer* without its entity is refused too, and a stored one raises a notice.
- Six features that were saved as on while their neighbour kept them idle are refused the same way (fuse guard without a fuse, solar panels without a size, fee rules not in use, and the rest of #5169).
- Quick setup asks for a combi store and, with one, for the mixing valve. It offers the answers it can finish; a valve the optimizer reads or commands is chosen on its own page, beside its entity. A mixed tank whose question is unanswered has one standing notice until it is answered.
- Comfort learning works in the range the form offers, 0.1 to 20 (#5397). A typed weight below 1 is no longer raised to 1, and one that an earlier version had raised goes back to what was typed. A weight learned above 20 comes down to 20. Switching hot water off is never refused for what the hidden fields hold (#5107).
- Reset to factory defaults keeps a sensor and the mode that reads it together, for every such pair in the table, with the figures that mode does nothing without (the panels' size, the second source's cost and limits). It also keeps the highest water temperatures entered for the heating, and what each meter measures. Every entity of the form is sorted by a check: read always, or only while a named mode is on.
- The actions offer the ranges they take, and their choices have words in six languages. The what-if action checks every heat pump it names before it runs one.

## Head

8864de170fb6992f4d573a2d837d290ef308207c, on origin/main 4989674191b5 with `handoff-wip/r13-assistant-removal` (0b422d248b, its final head) merged in. This change cannot open before that one has merged.

`coordinator.py` is edited in the last commit alone; it only drops the English text beside each translation key (#5172).

## Mutation proof

The form reads a price series with the VAT and the surcharge the plan would read it with. Putting the base line back:

```
python3 tools/audit/seat/mutant_run.py --probe --diff 0b422d248b...HEAD --mutant 'custom_components/heatpump_optimizer/config_flow.py:189 LINE_REVERT' --cmd 'python3 tests/features_surface.py'
PROOF custom_components/heatpump_optimizer/config_flow.py:189 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
```

Every guard this diff adds has a killing script in `tests/mutation_ledger/killed_by/`, and one is recorded as equivalent: `tests/mutation_table.py --scope changed --base 0b422d248b --max 0` prints `MUTATION TABLE PASSED`. The rows of guards that went or moved are removed.

## Null control

- The solver's output is byte-identical to origin/main in every golden scenario but `config_flow`, which holds the form (`tests/env_drift.py`).
- 1536 houses (one and two zones, buffer, hot water, wood furnace and wood tank each on and off, every valve mode with the entity it writes, floor, radiators and fan coils, both price sources, two fee modes): none is judged faulty, and an unrelated save on each is taken.
- The 293 option rows and 3 setup rows, rendered over 12 kinds of house, equal the base's in key, order, default and widget, but for one default: `heat_pump_cop_sees_dhw` now shows its own stored answer, where the base showed the other meter's. The section differs in 13 rows of the sensors page, which is #5304.
- The twelve houses described in issues and bundles pass the form's checks on every day of the replay. One of them names a commanded valve without its entity; the entity is added there as assumed.
- A pair a save does not touch is not judged: a faulty pair stored earlier never blocks an unrelated save (`tests/features_surface.py`, section R13-SETTINGS-TABLE).

## Figures

The finders' own harnesses, at the base and at the head above. They lie in the round's baseline export and not in this tree; each is given with the start of its sha1.

- saved as on but idle: 6 of 6 -> 0 of 6, controls 4 of 4 both times (`$EXPORT/dev/audit/rounds/round13/D4/s2/inert.py` 1c3b4a465700)
- VAT typed as a rate and accepted: 6 of 6 -> 0 of 6 (`$EXPORT/dev/audit/rounds/round13/D4/s2/vat_kind.py` aeff52d272eb)
- error texts that name a page or control the dialog lacks: 6 of 6 -> 0 of 6 (`$EXPORT/dev/audit/rounds/round13/D4/s2/places.py` 63db037b76e2)
- a live fee without its sensor: notices 0 -> 2, form errors 0 -> 1 (`$EXPORT/dev/audit/rounds/round13/D12/s2/fee_entity.py` 409054f5159e)
- wood probes written for a wood tank answered no: 2 -> 0 (`$EXPORT/dev/audit/rounds/round13/D12/s3-twin/h73_quick_setup_wood_no.py` a6cbf48fc4d8)
- hot water switched off and refused: 2 -> 0 (`$EXPORT/dev/audit/rounds/round13/D17/s2-twin/f73_dhw_disabled_validation.py` 29ed4a4b5291)
- action choices without words: 8 of 9 -> 0 of 11 (`$EXPORT/dev/audit/rounds/round13/D4/s2-twin/h_services_select_translations.py` 07ba27cc52e3)
- weights changed by turning comfort learning on: 6 of 11 -> 0 of 11 (`$EXPORT/dev/audit/rounds/round13/D7/s3/m8_rules.py` 9cd97e6df988, through a shim for two renamed names)
- repeated literal specs: 97 -> 30 (`tools/audit/archscore/score.py --diff`); the finder's patch reached 28

Three harnesses cannot run at the head, because they call names this change removes: `$EXPORT/dev/audit/rounds/round13/D17/s3-twin/h6_finding_probes.py` 92ee7cef618b (base: f72=1, f73=4, f76=1), `$EXPORT/dev/audit/rounds/round13/D10/s2-twin/h_exception_translations.py` 179f05d5db39 (base: 36) and `$EXPORT/dev/audit/rounds/round13/D4/s2-twin/h_entities_section_grouping.py` f19fcb5868af (base: 12). The checks of the section above and `tests/entities.py` cover the same inputs.

## Architecture score

Architecture score: dS +1.6605 IMPROVES, `literal_clone_copies` 97 -> 30, no other count moves (`python3 tools/audit/archscore/score.py --diff 0b422d248b`).

## Raise justification

One structure budget is over and is not raised here: `const_modules_over_50`, 4 -> 5. It counts the modules that name more than 50 constants. The table names every setting, so it is one of them by design. It needs the owner's yes.

Payments tried: config_flow.py freed of its field list, the other three modules measured, plain-string keys and a split table weighed

- `config_flow.py` no longer describes its fields, and its constants fell to 176. It cannot come under 50 while it holds the pages' own logic.
- `coordinator.py` (75), `thermal_model.py` and `entry_config.py` are the other three. None can come under 50 in this group's files.
- Writing the keys as plain strings, or splitting the table in two, would lower the count and make the code worse.

Architecture score: dS +1.6605 IMPROVES

Four budgets improved and are to be recorded together with that decision: class_excess_loc -42, max_class_loc -2, max_method_loc -14, module_excess_loc -720 (`python3 tests/structure.py`).

## Red checks

- `tests/structure.py`: the one budget above.
- `tests/entities.py`, the script-run budget of `tests/ci_budgets.json`: 78 against a count of 76. The merged predecessor deleted a test script and left the budget; this change touches neither file, so the number is its to lower.
- The scoped gate reads `MODE: FULL`, because the predecessor changes `tests/run.sh`.
- Red history was not read: the body lint cannot reach it from here.

## Carries answered

- Fixed here: the fixed English beside a key (0 calls left), the six texts without a figure and `night_below_limit`, the price check without VAT, surcharge and currency, the recovery line that named Tibber, the wood probe stored after a no, the reset pairs, and the night's four: a weight raised by v12.0.0, the water limits a reset dropped, one sensor for tank and loop in Quick setup, a silent schedule that caps nothing.
- #4740: its six members are closed by #4851, and its sweep with the planted control in `tests/entities.py` is green. Refs #4740, which can be closed with that sweep as proof.
- The valve target a two-zone house loses when the device page comes first: on main already, as the offer after the questions, and `tests/setup_check.py` walks the whole quick path for one zone and two.
- A dead tank sensor's last number stays in the payload: a pinned test asks for exactly that, so it was tried and put back.
- An emptied number that returns after a refused form: of 57 emptied fields on four refused pages, 50 stay empty. The seven that return are the thermal model's, whose stored value a save keeps too. A check holds it.
- Round 12's D10-s1-03: the lines it blames came with #4352, the AI assistant, which the merged predecessor removes.
- R13-HA-DEPS runs first by the owner's order. The edge is the plan's to add.

## Forward-carry

- Gap advisor sets a mean beside a reading's peak (`peak_miss_sek`): the brief of R13-INPUT-RANKING in `dev/programme/rosters/wave-r13-groups.json` makes the gap terms one record "here, not earlier". Carry: R13-INPUT-RANKING
- A dead weather feed gives no notice: the note of R13-SEAM-FEEDS says it raises one and has a stand-in. Carry: R13-SEAM-FEEDS
- A saving at flat prices: in the golden `flat_prices` every step costs 1.2 and the rooms cool from 21.0 to 17.7 C, 19.0 on average, against a reference that holds the thermostat. With one price there is no cheaper hour, so cooler rooms are what is left to save on. This is read from the golden and not measured apart. R13-HONEST-SAVING publishes the saving in those parts; its brief does not name this row yet. Carry: R13-HONEST-SAVING
- The combination matrix for combi stores (fresh-water station, wood or sun, radiators, several circuits, a modulating pump, a pump without a diverter) is not measured here. This change adds the question to Quick setup and touches no solver code: no golden plan moves. Carry: R13-CHECKS-SAY-RED, which holds the matrix order
- The `setting_` notices need a row in `messages.MESSAGES` of R13-MESSAGE-PATH, so that the notifications blueprint sends them. Whichever lands second adds it. Carry: R13-MESSAGE-PATH

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
