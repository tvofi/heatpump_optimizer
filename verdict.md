Design review: revise aea30c0092e9728dc94b6aa49e7e118ffcf2e0aa class-open: S9 moves the chart buttons off the "now" label only at 600 px and below; the same overlap is on every wider touch screen, a phone held sideways included

Round 2, against the round 1 verdict on `275efae7c3`. Read at `origin/main` `0ad00ad3c4`; production code there equals the note's base `b669484abf`. The point of round 1 is cured. One new point, in a row that is new in revision 2; the cure is one condition and its test.

## Round 1 points

| point | state |
|---|---|
| dr-1, heat-loss flag | cured, run by its own case below |
| dr-2, `space` | cured: `served_duty("space")` is None, and the note says that cell stays unknown by design, with the test on `heating`, `heat` and `space heating` |
| dr-3, previews | cured: legend and tooltip (full, no hot water, no lower floor), pill, controls and Setup, light and dark, 375 and 1280 px |
| dr-4 to dr-8 | each answered in the note |

dr-1, run through `probe_install` and `learner_unmetered` at main:

| setup | today | revision 1 | revision 2 |
|---|---|---|---|
| nothing; switch alone; set-point alone | no | **yes** | no |
| switch and set-point; switch declared on/off | no | no | no |
| electric energy counter alone; COP sensor alone; flow with one probe | no | **yes** | no |
| heat energy or thermal power, with or without control; flow with both probes | no | yes | yes |
| thermal power marked as an estimate | no | yes | yes, stated and pinned by a test row |
| power meter, with or without heat | yes | yes | yes |

Every setup with no power or heat meter reads as today.

## Revise point

1. **class-open: S9 *Controls*, row 26.** The note puts the new row in the `max-width: 600px` query and says "Wider views keep the overlay". The cause is the pointer, not the width: `(hover: none)` keeps the buttons visible (C:9063) and the coarse floor makes them 44 px (C:8724). Run on the unmodified card, English, 20 pan positions with "now" swept over the whole plot:

   | viewport | pointer | reset meets "now" | any of the three buttons meets it |
   |---|---|---|---|
   | 375 x 812 | touch | 4 | 10 |
   | 812 x 375 | touch | 2 | 5 |
   | 768 x 1024 | touch | 2 | 5 |
   | 1024 x 768 | touch | 2 | 4 |
   | 1280 x 800 | touch | 2 | 3 |
   | 1280 x 800 | mouse, 24 px buttons | 0 | 0 |

   After S9 as written, rows 2 to 5 stay. (The note counts 6 or 7 at 375 px; this sweep is another one, so only the direction is compared.)
   Wanted: the row also applies on touch at any width, for example `@media (max-width: 600px), (hover: none), (pointer: coarse)`; the mouse layout keeps the overlay. The test adds 812 x 375 and 768 x 1024 with touch, counts all three buttons and not only reset, and keeps 1280 with a mouse as the null. Add the "now" case to section 5, and a preview of the controls at one wide touch size.
   Carry: R12-SEAM-card-visual-F (item dr2-1)

## The rest of the delta holds

- **Rows 26 to 29 and their finding texts** (`f6b271e88e`): each behaviour changed is one the text names.
- **S9 *Controls*, layout**: the dialog's chart has a fixed aspect ratio (C:9224) with the drawing at `height: 100%`. Tried in Chromium with a 48 px row in that shape: the box grows by 48 px, the drawing keeps its height and the next block moves down. No overflow.
- **S9 *Hover***: recomputed in light, 4.56:1 idle, 4.22:1 on the Configure button, 3.87:1 on a slot row, whose hit area is painted over its text. All as the note says.
- **S9 *Editor***: `_onValueChanged` calls no check today, and `parseConfig` refuses hours outside 1 to 168 and a currency that is not three letters. One pair of predicates for both is the right owner.
- **S9 *Type***: the five pixel sizes are the five in the style block.
- **Stack**: `handoff/r12-fix-modes-f` `5f4e25bbdb` is the only ref read that changes the card, as the note says. Read: the open pull requests that touch shared files and the r12 `-f` handoffs. No open `design/*` note seen claims these functions; new ones since round 1 were checked by name only.
- **Size**: still one pull request of size L.

## Notes for the fixer

- `tests/features_surface.py`, where the replay tests now go, is also changed by #4843, #4855, #4879 and #4907; the Stack line does not list it. Carry: R12-SEAM-card-visual-F (item dr2-2)
- The font-size allowlist near `tests/card.mjs:17175` accepts 11, 12 and 13 px. Tighten it with row 29, or a new fixed size passes. Carry: R12-SEAM-card-visual-F (item dr2-3)
- Row 28: a stored configuration that is already invalid (hours 200 written by hand) has no "last valid value". Test an unrelated edit on it: the refused key must not be sent again. Carry: R12-SEAM-card-visual-F (item dr2-4)
- The tooltip's height limit reads the drawing's height (C:23197). With the buttons in their own row, take the drawing's offset into its top as the note says, and check its foot at the same positions. Carry: R12-SEAM-card-visual-F (item dr2-5)
- Rows 1 to 25 and S1, S3, S5 to S8 were reviewed in round 1. Only the tooltip rule in S8 changed, and its figures were not measured again here. Carry: dismissed: no change needed (item dr2-6)
