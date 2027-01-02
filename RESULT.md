Fix review: request-changes c62ee09f560de9b8730be93338996a56d6ad3866

R13-CARD-HOUSE steps 2 and 1, delta from 1cc8529dce. One blocking point, one phrase in two files. The four former points are resolved.

1. BLOCKING, contract: docs-false README.md, docs/index.html: the alt text of the first picture (README.md:26, docs/index.html:442) still lists a "space-heating heat price". The redrawn picture has no such line; the former picture had it, in teal. The series is hidden by default (`hiddenByDefault` on heat_space) and the generator draws the card with its default settings. Cure: drop "space-heating heat price, " in both places. No picture needs drawing again.
   Carry: R13-CARD-HOUSE
2. Note: conflict with main 5d4513b465 in tests/golden/card_claimed_drift.txt; the claim driver refuses it (`MERGE-CLAIM: refused`): both sides rewrote advisor_page, advisor_empty and advisor_feedback. Clean against 307d9a2dff, so it came with #5825. The other files merge by themselves. Resolve by hand at the merge of main, then run card.mjs and card_drift.mjs on the merged tree, which was not run here.
   Carry: R13-CARD-HOUSE

Former points:
1, guide: resolved. "outdoors a blue of its own" holds in both themes.
2, picture: resolved. Seen by eye: price blue, heating and house orange, hot water plum and striped, sun a dashed ochre line, outdoors blue. The height given in docs/index.html, 1578, is the file's. The comment at docs/index.html:190 is right. The empty box of the third zoom button is known and accepted.
3, design: answered by the fixer's own comparison in RESULT.md of refs/heads/probe/pre-t-fix-r13-card-house: all agree but outdoors, accepted in the brief. Not checked here, as no ref holds the design.
4, contrast comment: resolved, 4.41.

Run at the head: card.mjs all passed; card_drift.mjs against 8cc5845e0bf 50 moved and claimed, 1 identical. VERSION, manifest version and release notes untouched. Not run: card_browser.mjs, entities.py, structure.py, mutants (the delta has no production code).
Docs: first picture redrawn, heat price no longer in it, outdoors' blue | heat price, lighter blue, violet, purple, green for the house, card-plan-chart | README.md:26, docs/index.html:442
