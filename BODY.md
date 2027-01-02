The setup and replay drawings of the dashboard card, for four findings of round 13 (#5283, #5289, #5292, #5296) and two carries of the process view: rows of the setup drawing were cut, its legend gap and replay text shrank with the width, and houses with zone groups drew supply on return and a tee with no pipe.

Also: in one column the drawing now fits a phone's canvas; returns of zone groups keep their own runs; the layout editor keeps its narrowest cards on a narrow canvas; an open dialog is drawn again when only the window changes width.

The picture check: merged together with the removal of the assistant (073a541268) it goes red, on setup-light.png, setup-dark.png and their entries in docs/img/card/pages.json. Whichever of the two lands second draws them again.

## Head

9dea0c7ff83aea2c8970ac08ab0591637dba6d15 (card and tests measured at ff16b16703b70d0355d73057e24870c47b7fc7c0; the head adds one documentation sentence). Base 4989674191b5ee3234660bd0163b33c0d2ca9c96.

## Mutation proof

Each of these lines, changed alone, turns a named check of tests/card.mjs red: the stored position of a drag, of an arrow key and of Tidy in a wider column, the editor's frame after a redraw (both places), and the observer of the window's width (red without the line). The new checks were seen red on the earlier card for the shared returns, the phone widths and the window width.

## Null control

992 houses with floors: process-view paths, width and height identical to the base (measured before the last two tee orders were removed). 1536 zone-group houses: supply on return 3936 to 0, supply on supply 216 to 0, loose tees 1536 to 0, pipes through boxes 2496 to 0. Crossings rise from 3894 in some cells.

## Figures

- `node tests/card_drift.mjs` (49 states moved and claimed, 1 identical)
- `python3 tools/audit/archscore/score.py --diff 4989674191b` (dS +0.0000 NULL)
- `python3 tests/mutation_table.py --scope changed --max 0` (passed, empty scope: no production Python line)

## Red checks

`tests/golden.py` is red on the measuring machine at the base and at the head alike (56 of 57 scenarios at the base): that processor does not reproduce the recorded solver floats, and this change has no Python production line.

## Forward-carry

n/a: none

## Friction

`none`

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none.
