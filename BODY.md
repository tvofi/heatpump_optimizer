One table says what every setting is: its page, key, default, range, unit, when it shows and its section. The options form, the set-up wizard, the actions, the comfort learner, the store and the setup check read that table. One judge checks the configuration a save would leave, on every way in, and only where the save touches the pair. The same judge runs at start-up and raises a notice, so a fault stored long ago is found too.

Closes #4423, closes #5099, closes #5107, closes #5111, closes #5113, closes #5147, closes #5149, closes #5169, closes #5172, closes #5223, closes #5276, closes #5304, closes #5325, closes #5397, closes #5407, closes #5467.

What a user notices:

- A live grid fee without its sensor, a VAT rate typed as 0.25, and the buffer tank's sensor chosen for the floor loop are refused with a text that says what to do. Stored already, each raises one repair notice, which goes when it is put right.
- Six features that were saved as on while their neighbour kept them idle are refused the same way (fuse guard without a fuse, solar panels without a size, fee rules not in use, and the rest of #5169).
- Quick setup asks for a combi store and, with one, for the mixing valve. It offers the answers it can finish; a valve the optimizer reads or commands is chosen on its own page, beside its entity. A mixed tank whose question is unanswered has one standing notice until it is answered.
- Comfort learning keeps a weight below 1 (#5397). Switching hot water off is never refused for what the hidden fields hold (#5107).
- Reset to factory defaults keeps a sensor and the mode that reads it together, for every such pair in the table, with the figures that mode does nothing without (the panels' size, the second source's cost and limits). Every entity of the form is sorted by a check: read always, or only while a named mode is on.
- The actions offer the ranges they take, and their choices have words in six languages. An action that names several heat pumps checks all of them before it runs one.

## Head

@HEAD@, on origin/main 4989674191b5 with `handoff-wip/r13-assistant-removal-wip` (1b11535e78) merged in. This change cannot open before that one has merged.

`coordinator.py` is edited in the last commit alone; it only drops the English text beside each translation key (#5172).

## Mutation proof

@PROOF@

Further proofs come from the ledger: @PINS@

## Null control

- The solver's output is byte-identical to origin/main in every golden scenario but `config_flow`, which holds the form (`tests/env_drift.py`).
- 1536 houses (one and two zones, buffer, hot water, wood furnace and wood tank each on and off, every valve mode, floor, radiators and fan coils, both price sources, two fee modes): none is judged faulty, and an unrelated save on each is taken.
- The 293 option rows and 3 setup rows, rendered over 12 kinds of house, equal the base's in key, order, default and widget, but for one default: `heat_pump_cop_sees_dhw` now shows its own stored answer, where the base showed the other meter's. The section differs in 13 rows of the sensors page, which is #5304.
- A pair a save does not touch is not judged: a faulty pair stored earlier never blocks an unrelated save (`tests/features_surface.py`, section R13-SETTINGS-TABLE).

## Figures

The finders' own harnesses, before and after. They lie on `evidence/r13` and not in this tree; each is given with the start of its sha1.

- saved as on but idle: 6 of 6 -> 0 of 6, controls 4 of 4 both times (`D4/s2/inert.py` 1c3b4a465700)
- VAT typed as a rate and accepted: 6 of 6 -> 0 of 6 (`D4/s2/vat_kind.py` aeff52d272eb)
- error texts that name a page or control the dialog lacks: 6 of 6 -> 0 of 6 (`D4/s2/places.py` 63db037b76e2)
- a live fee without its sensor: notices 0 -> 2, form errors 0 -> 1 (`D12/s2/fee_entity.py` 409054f5159e)
- wood probes written for a wood tank answered no: 2 -> 0 (`D12/s3-twin/h73_quick_setup_wood_no.py` a6cbf48fc4d8)
- hot water switched off and refused: 2 -> 0 (`D17/s2-twin/f73_dhw_disabled_validation.py` 29ed4a4b5291)
- action choices without words: 8 of 9 -> 0 of 11 (`D4/s2-twin/h_services_select_translations.py` 07ba27cc52e3)
- weights changed by turning comfort learning on: 6 of 11 -> 0 of 11 (`D7/s3/m8_rules.py` 9cd97e6df988, through a shim for two renamed names)
- repeated literal specs: 97 -> 30 (`tools/audit/archscore/score.py --diff`); the finder's patch reached 28

Three harnesses cannot run at the head, because they call names this change removes: `D17/s3-twin/h6_finding_probes.py` 92ee7cef618b (base: f72=1, f73=4, f76=1), `D10/s2-twin/h_exception_translations.py` 179f05d5db39 (base: 36) and `D4/s2-twin/h_entities_section_grouping.py` f19fcb5868af (base: 12). The checks of the section above and `tests/entities.py` cover the same inputs.

## Architecture score

Architecture score: dS +1.6605 IMPROVES, `literal_clone_copies` 97 -> 30, no other count moves (`python3 tools/audit/archscore/score.py --diff 1b11535e78`).

## Raise justification

One structure budget is over and is not raised here: `const_modules_over_50`, 4 -> 5. It counts the modules that name more than 50 constants. The table names every setting, so it is one of them by design. It needs the owner's yes. Payments tried:

- `config_flow.py` no longer describes its fields, and its constants fell to 176. It cannot come under 50 while it holds the pages' own logic.
- `coordinator.py` (75), `thermal_model.py` and `entry_config.py` are the other three. None can come under 50 in this group's files.
- Writing the keys as plain strings, or splitting the table in two, would lower the count and make the code worse.

Five budgets improved and are to be recorded together with that decision: class_excess_loc -50, inherited_excess_loc -243, max_class_loc -2, max_method_loc -14, module_excess_loc -775.

## Red checks

- `tests/structure.py`: the one budget above.
- `tests/doc_claims.py` (the finish menu's four options, "18 services", one history phrase), `tests/entities.py` ("18 services"), `tests/setup_check.py` (`_qag7_last16_pins`) and `tests/card_drift.mjs` (six setup states without the assistant) are red from the merged predecessor, which is not finished. They are red at 1b11535e78 too, and are its to repair.
- `closures.json` still lists `tests/assistant.py`, so the scoped gate reads `MODE: FULL` until the predecessor is done.
- Red history was not read: the body lint cannot reach it from here.

## Forward-carry

- Gap advisor sets the mean against the reading's peak (RESIDUE#66): the plan gives the gap terms to R13-INPUT-RANKING. Carry: R13-INPUT-RANKING
- A dead weather feed gives no notice: R13-SEAM-FEEDS owns the feeds' notices. Carry: R13-SEAM-FEEDS
- A flat price still publishes a saving (second half of RESIDUE#68): it is how a saving is counted, not a setting. Carry: R13-HONEST-SAVING
- A dead tank sensor's last number stays in the payload: a pinned test asks for exactly that, so it was tried and put back. Carry: none: pinned design
- An emptied number that returns after a refused form: measured over 57 emptied fields on four refused pages. 50 stay empty. The seven that return are the thermal model's, whose stored value a save keeps too. A check holds it. Carry: none: no defect left
- Round 12's D10-s1-03: the lines it blames came with #4352, the AI assistant, which the merged predecessor removes. Carry: none: the code is gone
- The class issues' closing with a sweep as proof (RESIDUE#54): R12-CLASS-CLOSE-PRODUCT holds those issues and runs after every member group. Carry: R12-CLASS-CLOSE-PRODUCT
- The plan's order R13-HA-DEPS first is about dispatch only. Carry: none: nothing to build

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
