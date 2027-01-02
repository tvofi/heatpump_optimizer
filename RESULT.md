Fix review: merge 9dea0c7ff83aea2c8970ac08ab0591637dba6d15
R13-CARD-DRAWINGS, second round, the delta from 8946bc1f8b439870631d4e598b52e3d29f9cfa51. Base 4989674191b5ee3234660bd0163b33c0d2ca9c96. Nothing blocking.

## Earlier findings
Reviewer's mutants, each alone, on the card at the head; tests/card.mjs cut to its helpers and this group's block. Control: 23 checks, all green.
1. Closed. Zone returns by target, `direct` without the buffer return, valve bridge lane: each alone, and all three together, red on "no two pipes with no end in common are drawn on each other".
2. Closed. Value line taken out, column from the language's need, `narrow` not passed for live rows or for unset rows: each red on "on a phone every box fits the canvas and every row stays whole inside its box".
3. Closed at phone widths. Authored columns taken out, `editing` not passed: each red on "keeps the authored 720". A finger's drag in Chromium moves six of eight boxes at 320 and 390 px at the head and at the base.
4. Closed. Without the observer of the document: red on "drawn again when only the window changes width".
5. Closed. 13 lines taken out one at a time (editor frame in two places, Tidy, arrow key, drag, page width, setup refit, replay width, replay refit, replay panel, lanes, targets, zone tees) and the zone risers: each red. The replay legend's fixed size is not in the block's checks; its check is tests/card.mjs:2002.
6. Open, note, as the builder says (Finnish title of the four-way valve, 5 px at 320 px).
7. Closed by 9dea0c7ff8: the docs sentence says what a finger does in the editor.
Null control: the process view of 13 houses without zone groups, English and German, 390 and 1,280 px: 52 of 52 pictures byte-identical to the base.

## Looked at
Nine houses (no hot water; one zone; two zones with a mixing valve; zone groups on two tanks, on a direct layout, five groups; combi tank; two tanks with a coil; second heat source), setup and process view, 320, 390 and 1,280 px, light and dark. No pipe on another, no box outside the canvas, no cut row in the setup drawing; smallest text 12 px (base 9.33 px on a phone, and one to nine boxes past the edge). In the process view the loose tee over the supply and the return through the house box are gone. On a phone the process view scrolls sideways, as at the base.

## The runs left open
Builder's scoped gate at the head, 14 scripts: nine passed (card.mjs, card_drift, env_drift both ways, closure selftest, plan_view, arch_score_head, features_surface, entities), two red, the rest not reached when read. Run here at the head: class_ratchet, deployment_shape, harness_headers, md_tables pass; doc_claims passed at this head in the earlier reviewer's run.
- features.py: 1 of 6,453, "a worker that dies mid-reply is a transport fault, not a timeout": the right error after 0.63 s where the check allows 0.5 s. Run alone twice at the head and twice at the base: 27 of 27 each time. A time limit on a loaded machine.
- golden.py: the machine. `--only precip_snow` is red at the base and at the head with the same differences.
- card_browser.mjs with CI's fonts: one red, "every rendered SVG shape and text lies within viewBox" (Varmtvannssirkulasjon), the same at the base. The page pictures pass. cb.log did not exist yet.

## Closures
Nothing owed before the pull request. `ci_predict.py` at the head predicts no closures red, and the recorded closure of tests/card.mjs already holds topology.py, const.py, the zone modules and tests/zone_rows.py, which the new houses read. Should CI still print UNDER-SCOPED, `closures-autofix` records it and the seat waits for that commit.

## Notes
- Note: editor-width: in the layout editor, windows of about 440 to 590 px are worse than the base: the drawing is 720 px wide where the base scaled it to 560, so at 480 px a finger moves six of eight boxes (base eight) and the third column is off screen; same at 540 px, equal again at 600. At 320 px the middle column keeps a strip of 15 px (base 73). No phone held upright is in the first range. Carry: R13-CARD-HOUSE: at 320, 480 and 540 px a finger reaches no fewer boxes in the editor than at 4989674191b (let an empty part of the drawing pan, or scale the editor to 560 px as the base does).
- Note: arranged-layout: scrolls sideways by finger on the drawing and above it, as at the base. Wider in German: 1,056 px against 560, with text at 12 px against 9.33 and whole rows. dismissed: the width is what the whole rows cost, and every box is reached by scrolling.
- Note: editor-finger: a finger drags and does not scroll in the editor: the same at the base, now said in the docs. dismissed: unchanged behaviour.
- Note: editor-names: long names shortened in the editor on a narrow canvas: six in German at 390 px, six at the base. At 1,280 px none, base six. dismissed: no worse than the base.
- Note: title-width: finding 6. Carry: R13-CARD-HOUSE: a box title wraps or is fitted like a row; the longest title in six languages stays inside its box at 320 px.
- Note: return-dot: zone groups on two tanks keep a junction dot on the return with no pipe at it, since the returns now join at the riser. Carry: R13-CARD-HOUSE: no junction dot where fewer than three pipes meet.
- Note: wide-font: with DejaVu Sans as the only font, lines of the wood tank's note run 3 to 36 px past the canvas ("no text is clipped where its ancestor cannot scroll to it"), at the base not. dismissed: Roboto and CI's Liberation Sans pass.
- Note: body: `## Forward-carry` says none; the three carries above belong there. The null control there was taken before the last two tee orders went; the one above is of the head. The published "after" pictures are of 8946bc1f8b.

Harnesses: mutants and the finger drag are this reviewer's; the houses and the page rig are the earlier reviewer's.
