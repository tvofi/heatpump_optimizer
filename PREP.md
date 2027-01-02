# PREP: R13-TEXT-DOCS, second half by id (D5-s2-65 to D7-s3-71)

Read at main 33fe6194ce6a, plan c789cdac7bd3, roster 9a6fa3a5d829, and the branches in flight as they stood at 01:07Z on 2 January.

## How to build from this

1. `apply_edits.py TREE --check` lists which of the false sentences still stand in TREE; `apply_edits.py TREE [part of a file name]` writes the true ones. It reads `edits_*.py` beside it. Each edit is (finding, file, false words, true words, note). It matches the words whatever the line breaks are, so moved lines and new wrapping do no harm.
2. MISSING means another group has changed the sentence. Read what stands there now. Write a new edit only if it is still false.
3. `text-docs-2.patch` holds the files no branch in flight touches (SECURITY.md, RELEASE_NOTES.md). It can go in whenever the group opens.
4. Everything else waits for the groups named under "What waits for which group". ADR-R13-018: text follows behaviour, and this group is last.
5. After the edits: `python3 tests/doc_claims.py`, `python3 tests/entities.py`, the landing-page test, and the scoped gate.

## Traps

- `docs/index.html` quotes README.md and DISCLAIMER.md word for word, and a test refuses a quotation the source no longer makes. Change both in one commit: the edits for `index.html` and for its source carry the same new words.
- The table and the footnotes in `docs/setup.md` between the two `supported-installs` comments are generated: `python3 tools/audit/enumerate.py d12-installs --markdown`. Change the generator, never the table.
- A count written in digits in the reader documents is read by `tests/doc_claims.py`; a count in words is not. Do not turn one into the other to get past it.
- RELEASE_NOTES.md: only released sections are corrected. The heading of the unreleased section belongs to the stamp.
- R13-BLUEPRINTS adds "(a tariff alone reports only in the months it bills)" five lines below the headroom paragraph of `docs/automations.md`; with the edit here it is said twice, so drop the bracket.
- `docs/img/card/*.png` and `chart-*.svg` are taken again by three card groups. Take them once more only after the last of them.

## What waits for which group

| file | groups with a branch that changes it |
|---|---|
| README.md | beta channel, help page, notices, settings table, seam-feeds, honest saving, seam-entities, message path, hold ledger, day record, blueprints, calendar-and-small, assistant removal |
| docs/configuration.md | the same, and comfort money, repairs, hot-water step, learn evidence, seam-readings, COP learner, seam-pins, owner setup tests, emitter known, seam-lifecycle, solve record |
| docs/how-it-works.md | nearly the same, and write door, learner laws, honest saving |
| docs/architecture.md | n-zone publish, help page, solve inputs, seam-readings, write door, settings table, seam-feeds, COP learner, message path, emitter known, seam-lifecycle, hold ledger, day record, calendar-and-small, number door, assistant removal |
| docs/dashboard-card.md | n-zone publish, card helpers, card drawings, help page, solve inputs, card house, settings table, honest saving, seam-entities, assistant removal |
| docs/setup.md, docs/index.html | help page, settings table, assistant removal |
| docs/heat-curve.md | seam-entities |
| docs/automations.md, blueprints/ | blueprints, message path (writes notifications.yaml anew) |
| docs/img/model/make_model_figures.py, dhw-demand-windows.svg | hot-water step |
| SECURITY.md, RELEASE_NOTES.md, docs/img/model/hydronic-single-buffer.svg, docs/img/readme/make_readme_figures.py, docs/img/card/make_card_figures.mjs | none |

Left out here because a branch in flight already changes it (confirm at its merge): README set-up diagram and "menu of 31 pages" (assistant removal, help page, settings table); README notices "The pump return and the floor loop return are the same sensor" and "The floor return sensor reads far warmer than any floor loop" (both notices are retired by message path and notices: delete the two bullets); configuration "Four of the pages save nothing" (help page); card page "More advice, once turned on" (seam-entities); architecture diagram (calendar-and-small), "open_meteo.py owns the network client" (seam-feeds), "One options page template" (settings table); every text of `notifications.yaml` under D6-s2-05 (message path); the manual-plan example of `docs/automations.md` (blueprints now compares created_at and expires_at).

## Written as edits

See SENTENCES.md for the old and the new words side by side, by finding.

## Drafted, the exact old words still to be taken from main

docs/architecture.md (D6-s8-02)
- "The rest take numbers in and give numbers back." Add: ", but for `setpoint_check`, which raises a notice through `issues` and so loads Home Assistant with it." (`setpoint_check.py:17` imports `issues`.)
- "Each is reached through a Home Assistant entity or service, never imported." True: "Tibber and Open-Meteo are asked directly over HTTP through Home Assistant's shared client session; the others are reached through a Home Assistant entity or service. None is imported." (`async_get_clientsession` in coordinator.py:4481, config_flow.py:437, open_meteo.py:340.)
- "`dhw_learning`, `thermal_learning` and `snapshots` reach persistence through `store.py`." True: "`dhw_learning` and `thermal_learning` reach persistence through `store.py`, and the coordinator keeps the store of `snapshots`."
- Line 395 "No module outside that set imports it on load;" and line 398 "Every other module is deliberately free of it,": add "except `setpoint_check`, through `issues`".
- "`tests/doc_claims.py` scans every count of a tree-measurable set across the reader docs": it reads counts in digits in the shapes `_PROSE_COUNT_SHAPES` names; a count in words, or of sensors, switches or actions, is not read.
- "and names only nodes it declares": an undeclared node used twice passes.
- "a decomposition elsewhere — the optimizer, for example — reads NULL": it moves only the two package-wide counters (`layer_violations`, `private_cross_module`), so splitting the optimizer can read NULL or worse.
- COP state: a COP sensor's own reading is taken before measured heat is asked.
- The switch row omits HybridSourceSwitch and HybridManualSwitch: add both, and make the row check of `tests/entities.py` build a house with two heat sources. Waits for R13-HYBRID-SOURCE.
- D7-s3-71: one sentence that the module map's line is the contract, and a paragraph is for a module that owns a shared rule. Last of all, when the set of modules stands.

docs/setup.md (D6-s9-04 and its siblings)
- l3 "Every screen ... with a picture of each": "The screens ..., in the order you meet them, with pictures of the main ones."
- l9 drop ", which follows the same order the UI does".
- l39 "the one input it will not proceed without": asked for at setup, as the price source is.
- l125 "The whole flow": "The flow". l197 "the second page of the first group": "third".
- l263 "Submitting the page moves straight to a screen that reads your heat pump's own entities:": "Before these questions, Quick setup opens a screen that reads your heat pump's own entities:"
- l279 "the wizard continues to the menu": "Quick setup goes on to the house questions".
- l284 "is listed under the form, as `role → friendly name (entity id)`": "is listed in the text above the form, as `role -> friendly name (entity id)`".
- l312 "and the flow continues to the menu.": "and Quick setup goes on to the house questions (on the full path, to the menu)."
- l321 picture text: eight sliders, not seven; the eighth is the allowed drop below the minimum at night.
- l326 "either the Quick setup questionnaire, or raw thermal values": "either with *Describe my building*, a page of questions, or with raw thermal values".
- l356 "everything the wizard asked and more": all but its first screen (name, price source, weather, token), which Reconfigure holds.
- Generated table: heat-curve correction needs an indoor sensor; frequency control also needs the pump's power meter; measured room temperature and the heat-loss learner take an indoor sensor or a room list; room lift not with two zones; footnote [1] is measured on 22 chosen installs, not on all 1280.

docs/dashboard-card.md (D6-s2-07 and siblings, D5-s2-66)
- Pill table: **Planning...** above **Comfort**/**Boost** and **Fallback**. "*Starting...* stands after the pills until the switch turns on", it does not replace the pressed pill.
- "the savings sensors go blank between optimizer runs": they keep the last run's value.
- "A channel counts as heating only when combined space and hot-water draw exceeds 0.1 kW and that channel's own share exceeds 0.05 kW": "A channel counts as heating when its own planned draw is over 0.05 kW."
- "**Undo** throws the draft away": "**Undo my changes**". "Press Enter to add a slot": "to add or edit a slot".
- "A hot water, quiet-hours or wood change sent together with a comfort change adds nothing to this figure": hot water and quiet hours add nothing; a wood change adds what the wood costs.
- Rows, picker, Assign button and the Debug collection are for administrators only (l690, 749, 754, 796).
- "the card computes no figure of its own": it works out the lower floor's per cent and the plan's age limit (three solve intervals).
- l927: the sensor is named only when it is missing or has no state. l1088: add **Back to automatic** to the buttons that reach Home Assistant. l1167: silent and off windows and the three heat prices get no chip without data.
- Resource example `mode: yaml`: `resource_mode: yaml`, recorded against Home Assistant 2026.12.4. Trap: the floor is 2025.6.0 and the version where the key changed is not established; name both until it is.
- Picture texts l264 (two reasons only: a dearer hour; above the floor and coasting) and l337 (drop "and the schedule editor").

Figures and one blueprint
- D6-s2-02: `docs/img/model/hydronic-single-buffer.svg` uses classes it has no rules for, so it draws black. Give it the style block of `hydronic-two-tank.svg`: black share 58.1 % to 0.6 %. Failing test: for every tracked `docs/**/*.svg`, each class used has a rule in the file's own style block.
- D6-s2-09: `make_model_figures.py:278` "guaranteed inside a frame": "aimed for inside a frame" (after hot-water step). `make_readme_figures.py:149` "subject to comfort floor, tank limits,": "comfort floor at a high price, tank limits,"; draw `how-it-works*` again. Sibling: README line 948 "hot water is only guaranteed inside them".
- D6-s2-10: `make_card_figures.mjs:295` "a relative curve behind the price": "over the price"; `:396` "so it widens with" lead time: it follows the error on record for that lead time. Draw `chart-anatomy.svg` and `chart-dashed-lines.svg` again.
- D5-s2-65: the comment in `make_card_figures.mjs` "so the generator needs no closure entry" is false.
- D6-s2-03: set-up pictures 02, 04, 06, 07, 08, `options-hot-water-by-day.png` and the four README pictures show Tibber as the only price source. Take again last, and give each a row in the picture manifest.
- D6-s2-07: `notify_wood_cheaper_window.yaml`: each qualifying replan sends one, compared only with the plan just before, and a window that was gone for a while and is back is sent again. Say so in its three texts, after R13-BLUEPRINTS.

## Carries

Closed at main already: the pump duty verdict *unknown* (now *unmeasured*), D6-s1-89 (30 degree ceiling, lines 879-884), README "every 5 minutes", forecast rows in configuration.md (lines 2232-2235 now give 1.1 to 1.8 kB a plan and 8 to 13 MB). D6-s1-85 is in `edits_1_readme.py`.
Not read yet: "Two zone sentences", D6-s7-25, D6-s1-91, D6-s1-87, D6-s1-96, D5-s1-* of round 12, act-wrong-first facts 1, 2, 4, 6, 7, 8, and issue #4379 (sentences over 40 words).
