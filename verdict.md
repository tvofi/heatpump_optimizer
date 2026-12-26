Fix review: merge b65df290b4f9b0edc578e0fef64e931bbc745061
pending-ci: gate

Round 2. The delta a0da6e4118a97e2afd0b6ac0aa26412d3d3454b7..b65df290b4f9b0edc578e0fef64e931bbc745061 was reviewed, and every finding of round 1. No reason was found to read the whole again: the delta changes the drawing of 3 of 992 plants, and those are the three with a hot-water circulation pump.
It cannot merge before P16 (8d5cf276192e1cd5f33f6e20123b0363ed91727f), whose own review says merge. The merge into main also needs one claim file resolved by hand (note 1), and tests/entities.py green at the gate.

## Round 1, finding by finding

1. Pipe to the circulation pump: resolved. Over 992 plants, pipe ends not square to their port: base five kinds in 722 plants (buffer_tank.return 152, wood_tank.bottom 371, mixing_valve.a 372, mixing_valve.b 4, and none at the pump); a0da6e41 two kinds in 375 (mixing_valve.a 372, pump_dhw.in 3); this head one kind in 372 (mixing_valve.a). The repair is a general rule: a port on a top or bottom face can only be met upright, so a tee without a place of its own stands over it. It names no part and no house. The old mixing_valve.a is named in the body and in the check. Pictures with circulation are there.
2. A plant without other_inlet: resolved. 3402 combinations of unsaved answers on 126 plants with that field taken away: base 0 throws, a0da6e41 1134, this head 0. Each result keeps the saved pipes and is drawn without a throw.
3. The 4-way valve text: named in the body with its reason. Confirmed without sensors on both plants: "Open C + AB (assumed)" becomes "Open B + AB (assumed)". See note 2 on the pictures.
4. The charging pump's outlet colour: named in the body.
5. The combi store drawn as one tank: still open, see note 4.
6. Pictures of hybrid, cooling, circulation, dark theme and phone width: added.
7. Pipe of length zero: dismissed in round 1, unchanged.

## What was run at this head

RESULT delta: a0da6e41 against this head over 992 plants: 3 drawn differently, all with a circulation pump; no part's box moved; crossings unchanged.
RESULT scorer (the fixer's), base twice, a0da6e41, head: the base against itself 0 changed (null control). Head: defects 0, closer than 8 px 0, on a wall 0, crossings 2594, bends 18669, length 3646020.
RESULT mutants: the tee rule put back to "the first port": 1 check of tests/card.mjs fails, "a pump's pipes meet it on its own axis". The fallback for other_inlet taken out: 1 check fails, "a plant without other_inlet keeps its saved pipes". Both new checks are earned.
RESULT suites: tests/card.mjs, tests/card_browser.mjs, tests/features_surface.py (1321), tests/structure.py, tests/typing_ruler.py (12), tests/class_ratchet.py (0 failed) and tests/doc_claims.py passed.
RESULT card_drift.mjs against the base: 49 states moved and claimed, 1 identical. VERSION, manifest and release notes untouched. No path of a box in the added lines.
RESULT merged tree: main bb113e71 merged with this head, scratch only: tests/card.mjs and tests/features_surface.py (1336) pass.
RESULT pictures: opened at this head, both circulation plants, hybrid, cooling, both joined-tank plants with the inlet at the buffer's bottom, dark theme and phone width. No part, caption or reading is lost except the frame and the figure. The circulation pump's pipe is straight. The ten other pictures were opened in round 1; the delta does not change the drawing of their plants, and they were not opened again.

The differential of findings 1 and 2 is this reviewer's own script; it loads the three cards through tests/card_rig.mjs.

## What the unrun tests leave open

- tests/entities.py was not run by the seat, in round 1 or here. Open: whether every new tracked file is classified, whether the closures cover what the scripts read, and the inventories it holds. Nothing else run here answers these. The gate must show it green before the merge.
- tests/arch_score_head.py and the architecture score were not run by the seat, in round 1 or here. Open: whether the recorded score still matches the head, and the score before and after that tvofi's order of 25 December asks for. So no statement that the architecture score improved is confirmed. The body claims none. The smaller code is seen in the structure ratchet, which passes, and in the body's own line and branch counts, which were not counted again here.
- tests/stress.py and tests/harness_headers.py were not run here. No solver file is touched.

## Combination matrix

992 plants of tests/plant_cells.py, as in round 1; the delta reaches the three with circulation, and the unsaved answers of the 126 two-tank plants. No plan input, solver, plant model or actuator reads the change, so hours, cost, starts and hot water have no before and after.

## Notes

1. Note: merge state: against main bb113e71, tests/golden/card_claimed_drift.txt is refused by its merge driver (MERGE-CLAIM: refused), in the rows layout_editing_dragged and layout_editing_tidy: main dropped its claims at the 11.3.0 stamp, this branch adds its own reason to the same rows. It must be resolved by hand, keeping this branch's reason only, with claims-for equal to main's VERSION. P16's head alone merges into main without a conflict where the repository's merge drivers are installed, so the three conflicts named in the body are out of date.
   Carry: dismissed: the orchestrator resolves the claim file at the merge
2. Note: body: it says the pictures of the two joined-tank plants show the valve text that changes. They do not. Both are drawn with every sensor reading, and there the text is "Open A + C + AB (assumed)" on both sides. The new text appears only without sensors. tvofi should be told this with the pictures.
   Carry: dismissed: a line for this group's own body
3. Note: body: the table gives 18672 bends for the branch; at this head it is 18669, three fewer from the repair. 18672 is the figure of a0da6e41.
   Carry: dismissed: a stale figure in this group's own body
4. Note: scope: revision 21 of the plan row asks this group to draw the combi store as one tank from the stored kind that R12-OWNER-COMBI-LAYERED-P0 brings. The branch does not hold it and the body still does not say so.
   Carry: R12-OWNER-COMBI-LAYERED-P0
5. Note: acceptance: the body keeps the look of the drawing for tvofi to accept before anything lands. This verdict does not replace that.
   Carry: dismissed: the acceptance is asked for in the body
