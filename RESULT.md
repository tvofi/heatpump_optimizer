INCOMPLETE
# par-b-text-docs-2: R13-TEXT-DOCS, second half by id (D5-s2-65 to D7-s3-71)

Read at main 33fe6194ce6a, plan c789cdac7bd3, roster 9a6fa3a5d829, and the branches in flight as of 01:07Z. PREP.md is the building brief; SENTENCES.md holds the false and the true words side by side.

## What stands
- Every false sentence of the D6 ledgers in my half is still word for word in main, except one block of the module map in docs/architecture.md, which the set-point hotfix changed.
- 67 true sentences are written as edits that find their place by words, not by line: README 11, SECURITY 1, RELEASE_NOTES 9, configuration 19, how-it-works 10, heat-curve 4, automations 5, index 7, DISCLAIMER 1. Checked on main: 67 of 67 match.
- A real patch for the two documents no branch touches: SECURITY.md and RELEASE_NOTES.md.

## By weight
1. docs/automations.md line 58: a reader is told to write the headroom sensor straight into the charger's current entity. The sensor is in kW, the entity in amperes: 3 kW free becomes 3 A, which a charger does not start on. The conversion is now in the sentence. Read in the code.
2. docs/automations.md line 15: a house with a capacity tariff alone is told the sensor always reports; it is unavailable in months the tariff does not bill until a peak is recorded (`_power_headroom`, coordinator.py 6257-6294). Read in the code.
3. docs/how-it-works.md lines 1476-1508 describe a regression the code no longer has; `identify_slab` fits two stores, with a prior of 0.1 kW, not 0.5. Rewritten in four edits. Read in sysid.py.
4. docs/heat-curve.md line 290: removal is said to write nothing; it unloads first and writes the baseline back.
5. docs/dashboard-card.md: the resource example uses a key the finder recorded as replaced in Home Assistant 2026.12.4. The version of the change is not established.
6. docs/img/model/hydronic-single-buffer.svg draws black: it has no style block of its own.

## Followed and found right
The release note corrections against the merges #4968, #4289, #4120, #4174, #4169 and #4112; the carries on the pump duty verdict, the 30 degree ceiling, "every 5 minutes" and the size of forecast rows are closed at main.

Left: architecture, setup and card page as edits (drafts in PREP.md), figures, the table against the branches in flight, six carries, #4379.
