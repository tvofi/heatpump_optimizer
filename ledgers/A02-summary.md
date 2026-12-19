# A02: D5-s4, custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js

units=910 rowed=910 (text_ledger check --plant: unrowed=0 orphan=0 malformed=0 plant_refused=1)
Verdicts: claims=881 (true 860, false 12, stale 8, unverifiable 1); no-claim 29 (the STRINGS group labels, empty section headers, ignore/eslint pragmas).
Findings: 3, all low/hygiene. Details are in findings.jsonl; the harnesses are in harness/A02/.
- A02-1 C1: 13 units contradicted by their code (`c1_false_units=13`, or 12 after a one-line comment fix, or 11 after `DIALOG_FONT_PX_MIN=12`; null arms 0).
- A02-2 C2: 7 units name something that does not exist (DESIGN.md x5, ux/DESIGN-UX.md, host.geom, SetupPage.point). `c2_unresolved_units=7`, or 6 after the perturbation.
- A02-3 C5: 142 units have a sentence over 40 words (max 89). `c5_long_units=142`, or 141 after the perturbation.

## Method
- Each unit was dumped with its full text and the code after it (`A02/dump/c00..c15.txt`, made by `A02/dump.py`). All 16 chunks were read against that code, so every unit was looked at.
- Mechanical check (`A02/mech.py`, plus a PascalCase/CONSTANT pass and a host.X / Class.X member pass): every identifier and path in all 910 units was looked up with `git grep -w` / `git ls-files` at the baseline. The only names that did not resolve are the ones in A02-2.
- Executed checks for quantified or behavioural claims:
  - node vm-load of the card through tests/card_rig.mjs (`harness/A02/load.mjs`).
  - WCAG contrast computation (`harness/A02/contrast.py`).
  - backend constants looked up with git grep.

## Non-findings (checks that held)
- Contrast figures, `python3 harness/A02/contrast.py`:
  - #03a9f4/white 2.63 and #026aa8/white 5.79 (L16).
  - #b3261e/white 6.54 and #f28b82/white 2.39 (L7861).
  - #727272/white 4.81 and #9b9b9b/#1c1c1c 6.13 (L11372, L15516).
  - #212121/white 16.10 and #e1e1e1/#1c1c1c 13.03 (L11296).
  - #026aa8/#1c1c1c 2.95 (L11296).
  - Grid composites 1.47 light and 1.72 dark (L5604; the comment says 1.70).
- Geometry, via node:
  - VIEW 900x380.
  - The MAX_COMPACT_FONT bound sits at 257.1 px.
  - CARD_CHROME_PX 26 = 2x(1+12).
  - 1333 px is where the dialog font floor gives way; 1700 px gives 17.85.
  - The chip inside is 152 units, and "Heating system and heat storage" measures 164.12 at 11.
  - SETUP_BADGE_R 9, with glyph stroke 1.5.
  - The setup svg has min-width 560 px under 600 px, which gives 8.56 px labels.
  - The editing pipe stroke is 3.5.
  - The chevron and cubic-tangent maths at L7402 holds: (dx/2-20, dy/2).
- Series and strings, via node:
  - The legend has 8 chips with no data (L5310).
  - CHART_PANELS has 3 panels and 4 axes.
  - Every one of the six STRINGS dictionaries has the same keys as en.
- Backend agreement:
  - PLAN_STALE_INTERVALS 3 and PLAN_STALE_FLOOR_MINUTES 90 (coordinator.py:800).
  - BOOST_MAX_HOURS 8 = BOOST_MAX_MIN 480.
  - MANUAL_PLAN_WINDOW_HOURS 20.
  - debugger COLLECT_SPAN 7 days.
  - DEFAULT_BUFFER_TANK_VOLUME 35 L.
  - cfg hours 1..168.
- Other:
  - The layout permutation bound 3!*3!*2! = 72 holds (columns hold 3, 3 and 2 boxes).
  - The admin acts map to the four services named at L14168.

## Coverage gaps / honesty
- not_reached: none. All 910 units were rowed and read.
- How the true rows were checked:
  - Most true rows rest on two things: identifier/path resolution (executed) and reading the unit against the code below it.
  - Only the quantified claims listed above have a dedicated executed check.
  - Rows whose command column reads "names resolve; statement matches code" were checked by reading, not by running the code.
- Issue references (#NNN) were not resolved, because the brief forbids GitHub reads.
- U247 (the historical class size) is unverifiable at the baseline.
- C3/C4 were judged while reading, not measured. Units that read as mostly history are leads only, not findings, because "deleting loses no reason" was not shown: L463, L5549, L5576, L11722 (the P9-f61a paragraph), L12444 and L7921.

## Notes
- Instrument note, not a finding: text_ledger.py's unit line numbers drift from the real source lines. The offset is 1 from U158 (tool line 6783), 6 by U501 (13743) and 8 by U853 (19524). The scanner probably mis-reads a literal between L6746 and L6783. The ledger keeps the tool's lines; findings cite the real lines.
- for D6: none. No documentation claims were met in these comment units.
- DX0: nothing to report.
