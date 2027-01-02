Fix review: merge 3db7703bb9a7b8ef4fb8771ef2e816b03b1a43e9

R13-CARD-HOUSE step 2, delta 8ea3c509b669 to this head: two lines of the card, the browser checks beside them. No blocking point. Probes named "own" are the reviewer's.

Point 1 of the last verdict: closed. The suite's own measurement, cut out of it and run on both cards (own): savings, plan and advisor pages, 320, 360, 375, 414 px, en, sv, de, 6 letter spacings, 216 cells a font.
Cells with text out of reach, before then now: Inter (this box's default, red at 0.7 px "%" as before) 5, 0. Liberation Sans 5, 0. Carlito 4, 0. DejaVu Sans 4, 0. All reds were at 360 px. Carlito was red only with a letter spacing.
The fixer's figure of 56 of 160 cells is another set of cells and was not taken again.
The new check beside it: a cut of 2 px reads 2.0 and one of 1 px reads 1.0, a cut of 0.3 px stays under the floor; the same in 4 fonts, 3 widths, 3 languages. The 0.5 px floor of the main check is not loosened.

1. Note: the picker icon (note 4) is cured where theme and mode agree, not where they differ. Measured on the painted icon, 9 date and time fields, page scheme unset, light and dark (own):
   dark theme, dark mode: 17:1 in all 9, whatever the page says (before: 1.2:1 unless the page said dark). Light theme, light mode: 21:1 in all 9 (before: 1:1 where the page said dark).
   dark theme that reports darkMode false: 1.2:1 in all 9, whatever the page says. On main the away and wood fields are white there and show it; the 6 others do not, unless the page says dark. Light theme with darkMode true: 1:1 in all 9; before only where the page said dark.
   Cause: the field's ground is the theme's colour, its scheme comes from darkMode. The new check asks for the darkMode scheme in these two arms too, so it is green on an icon nobody sees. Text and typing are not touched, which is why it does not block.
   Cure: take the scheme from the ground the field really has, or give the field a ground from the same switch; let the check compare scheme and ground.
   Carry: R13-CARD-HOUSE

Mutants: last column back to 0 px, red in the reach check; the fields' scheme taken away, red in all 4 arms of the new check (both are the former card under this head's checks).
Whole runs at this head: card.mjs green; card_browser.mjs green, P9 grid in full, default font; card_drift against 8cc5845e: 50 moved and claimed, 1 identical.
VERSION, golden and claim files and budgets are untouched by the delta; it merges cleanly into main. Notes 2, 3 and 5 of the last verdict were not in this delta and stand as written there. Not run: structure.py, archscore, entities.py.
Docs: a pixel beside the last column, the picker icon's colour | picker, calendar icon, clock icon, dark theme, dark mode in README.md and docs/*.md | none
