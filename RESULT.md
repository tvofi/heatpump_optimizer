Fix done: step 1 13d8ce678a0c473cda6634f1eb724df168099d14

R13-CARD-HOUSE, steps 2 (one grid, approved at 3db7703bb9) and 1 (colours), on refs/heads/handoff-wip/r13-card-house. BODY.md and TITLE.txt are for both as one pull request; BODY-step2.md and TITLE-step2.txt are for step 2 alone at 3db7703bb9. The day record, the write door and the hold list (2f84075bd9) are merged in.

## What is new since 3db7703bb9

- e5a4fa86be, colours: heat orange, hot water plum and striped, the price blue, the sun an ochre line without a fill, the heat price for rooms dark copper. The card's guide says what each stands for; its pictures and the two figures are drawn again.
- 1cc8529dce, the note on the calendar icon: the field's ground and text now come from the same switch as its colour scheme. The check measures text and icon on the ground the field really has. It was red in the two pairings where theme and dark mode differ, and is green in all four.

- c62ee09f56, the review's points: the guide says "outdoors a blue of its own"; the README's first picture is drawn again and the front page gives its new height; the comment on the front page's drawing is right; the comment beside the contrast check says 4.41:1. Text and one picture only.

- 9f7acaa252, the delta review's point: the text of the README's and the front page's first picture no longer names a heat price.
- 13d8ce678a, the merge of 2f84075bd9. One conflict, in tests/golden/card_claimed_drift.txt: advisor_page, advisor_empty and advisor_feedback were rewritten on both sides. Each keeps both reasons, and the headings of both sides stay. The 51 names were the same on both sides.

## The colours against the approved design

Agree: the price, both heating series, both temperatures of house and tank, the sun, the heat price for rooms and the card's heat colour have the design's value in both themes, and hot-water heating has its stripes.
Differ: outdoors keeps today's #3b7dd8 and #4b95e8, as the design's text asks; its drawn page shows #2a78d6 and #3987e5. The design gives no value for the hot-water heat price, which keeps today's.

## For whoever opens it

- The licence box in the body is not ticked: it certifies three points in the name of the person who opens the pull request. It is the only thing the scoped pre-PR check refuses.
- No budget is raised.
- Two golden hashes of the process view in tests/card.mjs are recorded again, the dark theme only: the pipes' warm end is the dark card's own orange.

## What ran

At the joined head 13d8ce678a, with the plan data made from that tree: tests/card.mjs; tests/card_browser.mjs with the pictures drawn again, none differs from the committed one; card_drift against 2f84075bd9 and against origin/main (50 moved and claimed, 1 identical, both times); structure; doc_claims (493); features_surface (1463): all pass.
- tests/entities.py: 3526 of 3529. The three that fail name the server, not the tree: the release ZIP check needs a zip program, and the two on the window reader (#1471) need a clone whose remote is GitHub ("no github remote on origin"). They run again with that remote set.
- tests/closure.py no-copies: red, and red on 2f84075bd9 alone: tests/config_flow_steps.py and write_door.py both define `shows`. Not this branch's files; for the write door's group.

At c62ee09f56: tests/card.mjs, card_drift against 8cc5845e0b (50 moved and claimed, 1 identical), structure, doc_claims: all pass. tests/card_browser.mjs ran whole while the picture was drawn and passes.

At 1cc8529dce7461eb6549a16c97721d2a968b4162: tests/card.mjs; tests/card_browser.mjs with the pictures redrawn (no change); card_drift against 8cc5845e0b (50 moved and claimed, 1 identical); structure; doc_claims (493); features_surface (1406); closure no-copies; archscore (dS +0.0000 against 8cc5845e0b); merged structure and ci_predict: all pass.

tests/entities.py was still running when this was written. This server has no zip program, and the release ZIP check in it has been red here for that reason before.

The finders' harnesses ran again at e5a4fa86be and every one that still has its subject finished; the figures in the body are step 2's. The one for the savings table stops at the setup assistant, which main has removed.

Mutants: seven of the colours, each red, listed in the body.

## Limits

- The font of the drawing computer lacks the arrow of the third zoom button, so the pictures show an empty box there. Step 3 draws that arrow instead of typing it, and the pictures again.
- The dark mark in the card has the lighter orange of the dark theme; the brand pictures under docs/img/brand keep the one orange.
- Older than this branch and not cured, neither lies on the way of the colours: a plan that arrives moves the keyboard's focus from a control of the plan page to its tab (proposed for step 4, which redraws those parts); with nothing configured and the home's own renamed sensor unavailable at page load, the card takes another heat pump's sensor.
- Nothing typed in the card that Python owns was met in the code touched here.
- Not built: a reason of its own for a disinfection release; the iPhone download, untried on a phone; the combi store drawn as one tank (step 7).
