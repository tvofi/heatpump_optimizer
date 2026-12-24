Design review: approve c6d03ba6a1cd5a4e38bd5dae6d99cb4e41232217

Round 3, against the round 2 verdict on `aea30c0092`. Read at `origin/main` `29be5a7849`. The card there is byte-identical to the one at the note's base `b669484abf`. The one point of round 2 is cured; no decision is open.

## Round 2 point

**dr2-1, buttons over the "now" label beyond 600 px: cured.** The note drops the width query. A predicate compares the foot of the buttons with the top of the label at the drawn size, so pointer and width both feed it. Checked in the card: the label's baseline is `top + font + 4`, so its top is `top + 4` as the note says; the button floor and `_targetMinPx()` read the same pointer query, and the 0.5 px between them is on the safe side; the drawn width is written before `_chartBlock` would ask the predicate.

Its own cases, on the note's spike patch in Chromium: 20 pans that take "now" from 0.08 to 0.96 of the drawing's width, worst of six languages, tile and dialog.

| viewport | touch: reset / any button | mouse: reset / any button |
|---|---|---|
| 375 x 812 | 0 / 0 | 0 / 0 |
| 812 x 375 | 0 / 0 | 0 / 0 |
| 768 x 1024 | 0 / 0 | 0 / 0 |
| 1024 x 768 | 0 / 0 | 0 / 0 |
| 1280 x 800 | 0 / 0 | 0 / 0 |

Every width from 320 to 1920 px: vertical gap between the label and the nearest button, which holds for any pan. I ran each second width at height 800, each eighth at 375 and 1200, and every width at 985 to 1010 and 1270 to 1296, around the two mouse switch points. The unpatched card, the control, was run at each twentieth width, heights 375 and 800.

| card | pointer | where | sizes | overlap | least gap |
|---|---|---|---|---|---|
| patched | touch | tile | 1256 | 0 | 17.9 px |
| patched | touch | dialog | 1256 | 0 | 17.9 px |
| patched | mouse | tile | 1256 | 0 | 1.8 px |
| patched | mouse | dialog | 1256 | 0 | 2.2 px |
| unpatched | touch | tile | 162 | 162 | -27.5 px |
| unpatched | touch | dialog | 162 | 162 | -27.9 px |
| unpatched | mouse | tile | 162 | 90 | -14.1 px |
| unpatched | mouse | dialog | 162 | 116 | -14.2 px |

With a mouse the row ends at a 1282 px tile and a 996 px dialog chart, as the note says. The drawing's height is the same before and after at all 488 charts compared.

## The rest of the delta holds

- **Finding**: D4-s1-03 (`f6b271e88e`) asks for the controls above the plot; the mouse and wide cases are the same fault from the same cause, and the note states their cost: 28 px, and buttons that show without hovering.
- **Evidence plan**: the tests cover all three buttons, tile and dialog, three touch sizes and one mouse size, with 1280 x 800 mouse dialog as the null and a check that the label moved. The predicate's comparison and target size are in the mutation proof.
- **Preview**: `previews/controls-wide.png` shows before and after at two wide touch sizes and two mouse sizes, light and dark.
- **Siblings**: one function draws the buttons for tile and dialog. No other `design/*` note among the 25 newest names the card or these functions. The changes in flight that touch the card do not touch them.
- **Size**: still one pull request of size L.

## Notes for the fixer

- #4843 has merged since the note was written, and it touches `docs/dashboard-card.md` and `coordinator.py`. Read both again at your merge base. Carry: R12-SEAM-card-visual-F (item dr3-1)
- The round 2 notes stay open, since revision 3 changes only the controls: `tests/features_surface.py` is shared with other pull requests (dr2-2), the font-size allowlist in `tests/card.mjs` (dr2-3), a stored editor value that is already invalid (dr2-4), the tooltip's foot once the buttons have their own row (dr2-5). Carry: R12-SEAM-card-visual-F (items dr2-2 to dr2-5)
- The spike passes the label's top through a global. The note's shape, `renderChart` returning `top`, is the one to build. Carry: R12-SEAM-card-visual-F (item dr3-2)
- The predicate takes the button height from the target floor. A theme that sets `--hpo-text-sm` above about 22 px would make mouse buttons taller than that floor. Carry: dismissed: needs an extreme theme override (item dr3-3)
