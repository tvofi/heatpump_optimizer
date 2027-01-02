INCOMPLETE
# par-b-text-docs-2: R13-TEXT-DOCS, second half by id (D5-s2-65 to D7-s3-71)

Read at main 33fe6194ce6a, plan c789cdac7bd3, roster 9a6fa3a5d829, and the branches in flight as of 01:07Z. PREP.md is the building brief; SENTENCES.md holds the false and the true words side by side.

## What stands
- Every false sentence of the D6 ledgers in my half is still word for word in main, except one block of the module map in docs/architecture.md, which the set-point hotfix changed.
- 108 true sentences are written as edits that find their place by words, not by line: README.md 12, SECURITY.md 1, RELEASE_NOTES.md 9, configuration.md 19, how-it-works.md 10, heat-curve.md 4, automations.md 5, index.html 7, DISCLAIMER.md 1, dashboard-card.md 18, architecture.md 8, setup.md 11, make_model_figures.py 1, make_readme_figures.py 1, make_card_figures.mjs 1. All match on main; at 31 heads in flight all but two still match (INFLIGHT.md).
- A real patch for three files no branch touches: SECURITY.md, RELEASE_NOTES.md and docs/img/model/hydronic-single-buffer.svg. Checked: applies to main.

## By weight
1. docs/automations.md line 58: a reader is told to write the headroom sensor straight into the charger's current entity. The sensor is in kW, the entity in amperes: 3 kW free becomes 3 A, which a charger does not start on. The conversion is now in the sentence. Read in the code.
2. docs/automations.md line 15: a house with a capacity tariff alone is told the sensor always reports; it is unavailable in months the tariff does not bill until a peak is recorded (`_power_headroom`, coordinator.py 6257-6294). Read in the code.
3. docs/how-it-works.md lines 1476-1508 describe a regression the code no longer has; `identify_slab` fits two stores, with a prior of 0.1 kW, not 0.5. Rewritten in four edits. Read in sysid.py.
4. docs/heat-curve.md line 290: removal is said to write nothing; it unloads first and writes the baseline back.
5. docs/dashboard-card.md: the resource example uses a key the finder recorded as replaced in Home Assistant 2026.12.4. The version of the change is not established.
6. docs/img/model/hydronic-single-buffer.svg draws black: its style block is empty. Fixed in the patch; svg_classes.py fails before and passes after.

## Followed and found right
The release note corrections against the merges #4968, #4289, #4120, #4174, #4169 and #4112; the carries on the pump duty verdict, the 30 degree ceiling, "every 5 minutes" and the size of forecast rows are closed at main.

Not run: any test of the repository with the edits in place. The edits are matched by words only.
Not checked by me: the Marketplace and GitHub tab wordings (the judge's hand reading), that #4136 is in v10.2.5, and the entry version 7.2 to 7.3.

Left: six carries and the act-wrong-first facts unread (named in PREP.md), #4379 not started, pictures to be taken again after the last card group, the generated table in docs/setup.md.
