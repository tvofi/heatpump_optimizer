Fix review: blocked a0da6e4118a97e2afd0b6ac0aa26412d3d3454b7 card-regression: the hot-water circulation pump's pipe meets the pump sideways in every plant that has one, and the plumbing editor throws on a plant without other_inlet; the base does neither
pending-ci: gate

Round 1. Judged from 8d5cf276192e1cd5f33f6e20123b0363ed91727f (P16's handoff head). Both blocks are small repairs. The rest of the simplification held under every attack below.
tests/entities.py, the architecture score, tests/arch_score_head.py and tests/stress.py are UNREAD: refs/heads/ciproxy/p17-whole-a0da6e41 did not exist when this was written. They are owed before a merge.

## Blocking findings

1. The pipe to the hot-water circulation pump. j_taps lost its column (the base set it to pump_dhw.in; the head's row keeps only yRef), so the tee stands beside the tank and the pipe goes down and then sideways along the top of the pump, where the port faces up. At the base it is one straight pipe down into the pump. Relative to the pump's box, 32 px square: base (16,-25) to (16,0); head (-1,-25), (-1,0), (16,0) in two plants and (-52,-25), (-52,0), (16,0) in the third. That is 3 of 3 plants with circulation, so any house with it. A picture taken at 3x shows a bent stub that ends beside the pump.
   No check sees it. The scorer and tests/card.mjs do not ask whether a pipe meets a port square to its face. None of the eleven pictures holds a circulation pump, so tvofi would accept the look without seeing this, and the body does not name it.
   Class opened: every pipe end in all 992 plants against the face of its port. Base: five kinds of end not square, in 722 plants. Head: two kinds, in 375 plants. One is old (mixing_valve.a, 372 plants, the same count as at the base); pump_dhw.in is the only new one. So the head is better by this measure except here.
   Owed: the tee above the pump's inlet again, a check that a pipe meets its port square to the face (with mixing_valve.a repaired or named), and a before and after picture of a plant with circulation.
   Carry: dismissed: own group repairs it on this branch
2. plumbingDrawn reads plant.other_inlet without asking whether it is there. With the payload of the base's process_plant.py, over all 126 two-tank plants and every combination of unsaved answers (3276): the base card throws 0 times, the head card 1134 times, each answer that changes the pump inlet ("Cannot read properties of undefined (reading 'pipes')"). The call in _setupPageHtml has no handler of its own. This is the state of an install whose files are updated while Home Assistant still runs the old code. The card tolerates an older backend elsewhere and tests it: tests/card.mjs, "a coordinator that publishes no edges still gets the old drawing" and "an older backend without the attribute shows no recommendation".
   Owed: without the field the saved pipes stay drawn, and a check with a plant that lacks it. Class opened: other_inlet is the only payload field this diff adds, and that line is its only reader.
   Carry: dismissed: own group repairs it on this branch

## Notes

3. Note: body: the change is not only a drawing. In two plants (two tanks joined, inlet at the buffer's bottom, with and without the wood coil) with no sensor, the 4-way valve's assumed state goes from "Open C + AB" to "Open B + AB", and 0.279 kg/s that was drawn as return water now comes from the buffer. The cause is the joined-tank tee. Both states are guesses, and drawing the house from its store reads sounder. The body and tvofi's text should say so. In the other 3964 of 3968 views the only visible text that moves is "Δ = 0.00 kg/s".
   Carry: dismissed: a line for this group's own body
4. Note: body: the charging pump's outlet pipe changes colour. The base coloured it by the house supply sensor (35 °C, purple); the head takes the boiler's reading (70 °C, orange). It is a correction, seen in all six pictures with a wood boiler, and it is not named.
   Carry: dismissed: a line for this group's own body
5. Note: scope: revision 21 of the plan row asks this group to draw the combi store as one tank, from the stored kind of the store that R12-OWNER-COMBI-LAYERED-P0 brings, with new browser rows. The branch does not hold it and the body does not say so. The row also merges behind P0.
   Carry: R12-OWNER-COMBI-LAYERED-P0
6. Note: pictures: direct-slab.png and two-tank.png show the same drawing, because wood turns that layout into the two-tank one; the direct slab itself is in zone-groups.png. No picture shows a hybrid source, cooling, circulation, dark theme or a phone's width. Dark at 900 px and light at 390 px were captured here for the plant with every part: only finding 1 was wrong.
   Carry: dismissed: pictures of this group, added with finding 1
7. Note: a pipe of length zero: with joined tanks and the inlet on the joining pipe, j_return_mixing_valve and j_ret_hp stand on the same point in 5 plants, so the pipe between them is not drawn. The picture reads as one tee and is sound.
   Carry: dismissed: no visible effect in the drawing
8. Note: merge state: against origin/main the head conflicts in tests/entities.py, tests/features_cycle.py and tests/features_frozen_budgets.json. They are P16's, as the body says; this diff touches none of them.
   Carry: R12-SIMPLIFY-P16

## Combination matrix

992 plants of tests/plant_cells.py: no valve 494, one tank with a valve 344, two tanks 126, direct slab 28. slab_shunt is never published (const.py: known but unmodelled), so its missing row is named. No plan input, solver, plant model or actuator reads the change, so hours, cost, starts and hot water have no before and after.
RESULT payload: base against head over 992 plants: parts and pipes equal, junctions equal but for their order in 100, other_inlet new in 126. As the body says.
RESULT draft answers: 3276 unsaved answers against the plant that saving them gives: 0 drawn differently, at the base and at the head.
RESULT null control: the base card given twice, 0 changed.

## What was run again

RESULT scorer (the fixer's, with tests/card.mjs's own functions), base and head: defects 0 and 0; closer than 8 px 29 and 0; on a wall 523 and 0; crossings 2599 and 2594; bends 22042 and 18672; length 3929008 and 3646020. All as in the body.
RESULT special cases: each one-line row left in the two routing tables was taken out alone, 35 of 35: each gives at least one plant with a defect, a too close pair or a pipe on a wall. The claim that no row can go holds for them.
RESULT mutants: the skip of a pipe from a T to itself deleted: 1 of 1321 fails. The other inlet chosen as the same inlet: 1 of 1321 fails. The base card under the head's tests: the new spacing check fails, among others.
RESULT suites at the head: features_surface.py 1321 of 1321, card.mjs all passed, structure.py passed, class_ratchet.py 0 failed, typing_ruler.py 12 of 12, doc_claims.py 487 of 487.
RESULT card_drift.mjs against the base: 49 states moved and claimed, 1 identical. VERSION, the manifest and the release notes are untouched.
RESULT not run here: tests/card_browser.mjs; the body reports it passed on the same card.
RESULT pictures: all eleven opened, before against after. No part, caption or reading is lost but the frame and the figure, and the after is as clear or clearer in each.

The harnesses of findings 1 and 2 are this reviewer's own scripts: they load both cards through tests/card_rig.mjs and read processNetwork, processGeometry, processPlace and plumbingDrawn.
