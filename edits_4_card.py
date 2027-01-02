F = "docs/dashboard-card.md"
E = [
("D6-s2-07", F, "(the pressed pill reads *Starting…* until the switch turns on)", "(*Starting…* stands after the pills until the switch turns on)", "line 92"),
("D6-s2-07", F, "The score has no value until enough history exists, the savings sensors go blank between optimizer runs.", "The score has no value until enough history exists, and the savings sensors keep the last run's value between optimizer runs.", "read the sentences around it at the merge"),
("D6-s2-07", F, "then says space heating and hot water are off and gives the likely reasons: the price rank, the night run the house is coasting on, the next heating run, when the tank was last heated and the next hot-water run", "then says space heating and hot water are off and gives two likely reasons: this hour is dearer than the hours the plan uses, and the house is above its floor and coasting", "picture text"),
("D5-s2-66", F, "A channel counts as heating only when combined space and hot-water draw exceeds 0.1 kW and that channel's own share exceeds 0.05 kW.", "A channel counts as heating when its own planned draw is over 0.05 kW.", "line 270; a code group that gives plan and card one running rule changes this again"),
("D6-s2-07", F, "with the slot lanes and the schedule editor under it", "with the slot lanes under it", "picture text"),
("D6-s2-07", F, "**Undo** throws the draft away,", "**Undo my changes** throws the draft away,", "button text"),
("D6-s2-07", F, "Press Enter to add a slot", "Press Enter to add or edit a slot", "lane label"),
("D6-s2-07", F, "A hot water, quiet-hours or wood change sent together with a comfort change adds nothing to this figure: it prices the heating energy alone.", "A hot water or quiet-hours change sent together with a comfort change adds nothing to this figure: it prices the heating energy alone. A wood change adds what the wood costs.", "schedule figure"),
("D6-s2-07", F, "is offered under **More advice, once turned on** instead.", "is offered under **More advice** instead.", "heading"),
("D6-s2-07", F, "- **Clicking a row acts.** The row opens the Setup page's assign picker for that exact slot, pre-opened — the one editing lane the card already owns.", "- **Clicking a row acts, for an administrator.** The row opens the Setup page's assign picker for that exact slot, pre-opened — the one editing lane the card already owns. For any other user it opens nothing.", "line 690"),
("D6-s2-07", F, "the card computes no figure of its own.*", "the card works out two figures itself: the lower floor's per cent, from two attributes, and the plan's age limit, three optimizer intervals.*", "line 709"),
("D6-s2-07", F, "- **Debug collection.** Off until a bug report asks for one:", "- **Debug collection** (administrators only). Off until a bug report asks for one:", "line 749"),
("D6-s2-07", F, "**Assign** on the power meter opens the Setup page's picker.", "For an administrator, **Assign** on the power meter opens the Setup page's picker.", "line 754"),
("D6-s2-07", F, "— to pick the entity that feeds it.", "— to pick the entity that feeds it. Only an administrator can; for any other user the rows are there to read.", "line 796"),
("D6-s2-07", F, "the card says so and names the sensor it is waiting for.", "the card says so, and names the sensor when that sensor is missing or has no state.", "line 927"),
("D6-s2-07", F, "lovelace: mode: yaml resources:", "lovelace:\n  resource_mode: yaml  # on an older Home Assistant: mode: yaml\n  resources:", "line 984; recorded against Home Assistant 2026.12.4, the version of the change is not established"),
("D6-s2-07", F, "only the Simulate, Save and Apply buttons reach Home Assistant.", "only the Simulate, Save, Apply and Back to automatic buttons reach Home Assistant.", "line 1088"),
("D6-s2-07", F, "Series whose sensor has no data are rendered as disabled (greyed-out) legend chips.", "Most series whose sensor has no data are rendered as disabled (greyed-out) legend chips; the silent and off windows and the three heat prices then get no chip.", "line 1167"),
]
R = "docs/architecture.md"
E += [
("D6-s8-02", R, "The rest take numbers in and give numbers back.", "The rest take numbers in and give numbers back, but for `setpoint_check`, which raises a notice through `issues` and so loads Home Assistant with it.", "setpoint_check.py:17"),
("D6-s8-02", R, "Each is reached through a Home Assistant entity or service, never imported.", "Tibber and Open-Meteo are asked directly over HTTP through Home Assistant's shared client session; the others are reached through a Home Assistant entity or service. None is imported.", "coordinator.py:4481, config_flow.py:437, open_meteo.py:340; R13-SEAM-FEEDS moves the client"),
("D6-s8-02", R, "`dhw_learning`, `thermal_learning` and `snapshots` reach persistence through `store.py`.", "`dhw_learning` and `thermal_learning` reach persistence through `store.py`, and the coordinator keeps the store of `snapshots`.", "snapshots.py imports no store"),
("D6-s8-02", R, "No module outside that set imports it on load;", "No module outside that set imports it on load, but for `setpoint_check`, through `issues`;", "line 395"),
("D6-s8-02", R, "Every other module is deliberately free of it,", "Every other module but that one is deliberately free of it,", "line 398"),
("D6-s8-02", R, "- `tests/doc_claims.py` scans every count of a tree-measurable set across the reader docs, so a stale number here is a red check wherever it is written.", "- `tests/doc_claims.py` reads the counts written in digits, in the shapes its `_PROSE_COUNT_SHAPES` names, across the reader docs, so a stale one is a red check wherever it is written. It does not read a count in words, nor one of sensors, switches or actions.", "test map"),
]
S = "docs/setup.md"
E += [
("D6-s9-04", S, ", which follows the same order the UI does", "", "line 9"),
("D6-s9-04", S, "is the second page of the first group", "is the third page of the first group", "line 197; _MENU_NODES; R13-SETTINGS-TABLE may move it"),
("D6-s9-04", S, "Submitting the page moves straight to a screen that reads your heat pump's own entities:", "Before these questions, Quick setup opens a screen that reads your heat pump's own entities:", "line 263"),
("D6-s9-04", S, "the wizard continues to the menu.*", "Quick setup goes on to the house questions.*", "line 279"),
("D6-s9-04", S, "is listed under the form, as `role → friendly name (entity id)`", "is listed in the text above the form, as `role -> friendly name (entity id)`", "line 284"),
("D6-s9-04", S, "and the flow continues to the menu.", "and Quick setup goes on to the house questions (on the full path, to the menu).", "line 312"),
]
E += [
("D6-s2-09", "README.md", "hot water is only guaranteed inside them", "hot water is only planned to be ready inside them", "line 948"),
("D6-s2-09", "docs/img/model/make_model_figures.py", "— guaranteed inside a frame", "— aimed for inside a frame", "line 278; draw the picture again in the same commit, after R13-HOT-WATER-STEP"),
("D6-s2-09", "docs/img/readme/make_readme_figures.py", "subject to comfort floor, tank limits,", "comfort floor at a high price, tank limits,", "line 149; draw how-it-works* again in the same commit"),
("D6-s2-10", "docs/img/card/make_card_figures.mjs", "a relative curve behind the price", "a relative curve over the price", "line 295; draw chart-anatomy.svg again in the same commit"),
]
