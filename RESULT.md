Fix review: request-changes 8ea3c509b6690bc321d37404da2448ac7ba0125a

R13-CARD-HOUSE step 2, first round. One blocking point, small; everything else I looked at holds. Probes named "own" are the reviewer's.

1. BLOCKING, harness: tests/card_browser.mjs is red at this head: `no dialog text is painted outside a box a gesture can reach`, 360 px en/savings, 0.7 px of "%" past wide-box. The only red of the whole suite. The same check cut out of the suite (own): red in 2 of 2 further runs at the head, green with main's card, also red in Liberation Sans, green in DejaVu Sans and Carlito. The CI runner's font is not known here.
   Cause: the check adds the whole numbers scrollWidth - clientWidth (455 - 307) to a box 306.6 px wide round a table of 455.3; step 2 took the last column's 8 px padding, which hid that. A reader loses nothing visible. Either the check allows the 1 px of rounding, or the last column keeps a pixel or more.
   Carry: R13-CARD-HOUSE
2. Note: a plan that arrives takes the focus out of any control of the plan page and puts it on the page's tab (8 of 8 controls tried, own). Suspicion one is true, and the same on main; step 2 cures it for wide tables only.
   Carry: R13-CARD-HOUSE
3. Note: suspicion two is true in part. Nothing configured, page loaded while the home's own renamed sensor is unavailable: the other pump's sensor is taken and kept after the own one returns. Same on main. Closed by step 2: a configured sensor, and one already found.
   Carry: R13-CARD-HOUSE
4. Note: in a dark theme the picker icon of the away and wood fields is dark on dark where the page sets no colour scheme; on main those two fields were white. The other time fields have it on main too.
   Carry: R13-CARD-HOUSE
5. Note: the body names the editor's limit at 320 px only; at 375 px too, 2 of 6 boxes are out of a finger's reach (main: 4 at 320, 2 at 375 and 480; here 2, 2, 0).
   Carry: dismissed: the guide already asks for a wider screen

Finders' harnesses, main then head: #5284 rows 12, 0. #5285 controls 4, 0 (lowest 21, 24 px). #5286 cells that scroll the page 11, 0 (savings part only; the harness stops at the removed assistant on both). #5287 languages 6, 0. #5290 bars 36, 0 of 36. #5293 light 3, 0 and dark 4, 0. #5306 4, 0.
Looked at: every page, the dashboard card and the process card at 320, 375, 768, 1100 px, light and dark, fi and de, 112 pictures, own probe for cut or overlapping text and small controls: 0 faults (main, light only: about 50). Read by eye: all pages at 320 and 375, and plan, savings, advisor and health once or twice at 768 or 1100. Words of the receipt break inside at 320 px.
Keyboard and screen reader: 14 page views against main, no control lost its name or place. Gained: names for both wood fields and their remove buttons, and a Tab stop on a table that scrolls. Gone by design: the diagnostics button for a non-administrator.
Mutants: 7 changes in 5 cards, all seen by the checks. Also green: card.mjs, card_drift (50 moved, all claimed), entities.py in a clean checkout (3529, the ZIP check too). Not run: structure.py, archscore. VERSION and budgets untouched; merges cleanly.
