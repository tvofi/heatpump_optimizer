R12-SIMPLIFY-P17: the process view is drawn by one tee rule, one split rule and one shape rule, and the backend publishes the pipes of both pump inlets.

**tvofi looks at the pictures before anything lands.** Each shows one plant, today on the left and this branch on the right, in `dev/audit/rounds/round12/P17/pictures/`: `one-zone.png`, `one-zone-valve.png`, `two-zones.png`, `wood-tank.png`, `combi.png`, `zone-groups.png`, `two-tank.png`, `two-tank-combi.png`, `two-tank-joined.png`, `two-tank-joined-buffer-bottom.png`, `direct-slab.png`. Also: the hot-water circulation pump in `circulation-two-tank.png` and `circulation-every-part.png`; a hybrid source in `hybrid.png`; cooling in `cooling.png`; the two joined-tank plants whose 4-way valve text changes, `two-tank-joined-buffer-bottom.png` and `two-tank-joined-buffer-bottom-wood-coil.png`; dark theme in `every-part-dark.png`; a phone's width (390 px, the drawing scrolls sideways) in `every-part-phone.png`. Every one of the 992 plants is redrawn. What a user sees: the circulation pump's pipe goes straight to the rooms instead of up and over, the dashed frame round the charging pump is gone, and so is the figure "Δ = 0.00 kg/s", which read 0.00 in every state.

Visible changes beyond the pipes' shape:

- **Corrected fault: 4-way valve text in two joined-tank plants** (inlet at the buffer's bottom, with and without the wood coil, no sensor): "Open C + AB (assumed)" becomes "Open B + AB (assumed)". The pipes give the house one heat source when the house pump runs: the buffer, through port B, returning to its bottom. Port C is the return mixed back into the supply. Today's drawing put the whole 0.279 kg/s through C, a house fed only by its own return with the store drawn idle; the cause was a second bottom tee that the flow solver used. Every other two-tank plant, separate tanks and the inlet on the joining pipe, already reads "B + AB". The position is unmeasured either way and stays marked assumed.
- **The charging pump's outlet pipe turns orange** in plants with a wood boiler. Today it is coloured by the house supply sensor (35 °C, purple); it now takes the boiler's reading (70 °C), which is the water that pipe carries.

Repaired since review: the tap tee stands over the hot-water circulation pump's inlet again (a port on a top or bottom face is met upright, so a tee with no place of its own stands over it), and a plant without `other_inlet` (files updated, Home Assistant not restarted) keeps its saved pipes instead of throwing.

This branch holds P16's handoff head and cannot merge before it.

Removed, one line each, with what decided it (judge's row, or the measure on 992 plants):

- Frame round the charging pump, its helper and its style (J0216, J0217): REMOVE.
- Mass-balance figure, its sum and its text in six languages (J0406 to J0408): REMOVE; `tests/card.mjs` works the balance out itself.
- Slab-shunt split, zone-return tee, `vhRiser` route, taps branch, recirculation flag, return-lane test (J0245, J0274, J0280, J0281, J0296, J0297, J0438, J0487, J0488, J0531 to J0533): REMOVE, no plant needs them.
- Fixed list of named tees beside a catch-all (J0261 to J0271): the catch-all makes every tee.
- Five hand-written splits (J0272, J0273, J0275 to J0301): one rule. Two or more pipes to the lower row leave by a tee below; a tee with a pipe up and a pipe down on its right, or with more than four pipes, gives its right-hand pipes a tee beside it. It makes the same splits as the five.
- Eight pipe shapes chosen by name (J0528 to J0550) and the `exit`, `enter`, `riserSide`, `stubLeft` hints: the shape follows from the faces of the two ports.
- The routing table (J0302 to J0367): of 23 tee rows and 77 pipe rows 16 and 19 are left. Taking out any row or hint that is left gives a defect, a caption on a pipe, or breaks the owner's list of plumbing points.
- Two of the three joined-tank branches (J0249, J0250): the first store's bottom tee feeds both bottoms.
- Second and third port table of the buffer (J0238 to J0240): one table whose face looks to the part it feeds, and two ports that a four-way valve moves to its side, which the owner's list of plumbing points asks for.
- Provisional and final end points of a pipe (J0484 to J0486, J0489, J0490, J0519 to J0525): one resolver.
- Zones counted twice for stacking (J0433, J0434, J0458 to J0460): once.
- Tap caption outside the label boxes (J0551): a label box.
- Hot-water pump told apart by role in the node, probe and arrow (J0368 to J0370 and the rows of js4-36 and js4-55): its own table rows.
- Heat meter's sign while cooling, read twice (J0398, J0399); valve probe list held twice; tank temperatures read twice; a second bound for a moving pipe; a fallback pipe width: one owner each.
- The card's own copy of `process_plant.py` for an unsaved pump inlet (js5-27 to js5-32): the plant carries `other_inlet`, the pipes of the answer not given.
- 18 branches of `process_plant.py` for the two-tank pipes (a2 r390 to r406, r409): one pipe table, read by one loop.

`tests/golden/card_claimed_drift.txt` claims 49 card states: their `<style>` loses the two rules of the frame and the figure. With only those two rules put back, all 50 states are identical to the base. `docs/img/card/process-*.png` are drawn anew by `HPO_PAGES_OUT=docs/img/card node tests/card_browser.mjs`.

Rules and constants added: `other_inlet` (above); a tee with no anchored place takes its column from the first port it touches on a top or bottom face, else from the first port (without it the circulation pump is entered sideways); `riserOrder` and channel values in the table's rows; the pump's `dy` 1.4 for 1, so its pipe is level with the room's port. No threshold, flag or per-house rule.

Left in, with the reason:

- Typed heights in the placement table (J0203, J0204, J0242 to J0244): a height taken from a neighbour needs a row naming that neighbour, so no rule goes.
- Supply tee of a plant with no buffer and no valve: merged with the top tee, 72 plants have pipe on pipe.
- Column widths (js4-01), valve-mode margin (js4-07), caption band (js4-08), status words (js4-33), smaller large figures (js4-40, js4-41), cooling link (js4-46), label dodges and caption places (js4-29, js4-32, js4-52, js4-66), alert places (js5-07): each changes visible text or its place, and none was needed for the pipes. Not measured.
- J0372, J0373, J0380, J0660, J0701 to J0703, J0803: P16's body names them as this group's; the judge's table puts them in P16.

Tests changed: `tests/card.mjs` checks over all 992 cells that a pump's pipes meet it on its axis (red on a0da6e41 for `pump_dhw.in`) and that every other pipe leaves its port square to the face, `mixing_valve.a` excepted: it is met sideways in 372 plants, the same count as before this change, so it is old; and that a plant without `other_inlet` keeps its saved pipes (red on a0da6e41: it threw). It also reads the tap caption from the label boxes, drops `residualMax` and the frame's style, takes the owner cell's new golden (both hashes; the look of the drawing is tvofi's to accept), and gains a check that no two pipes run side by side closer than 8 px and none runs down a tank's wall. `tests/features_surface.py` gains a check that `other_inlet` equals the pipes that saving that answer gives, on every two-tank plant.

Combination matrix: `tests/plant_cells.py`, 992 cells over layout, zones, wood, hot water, buffer, valve and each option, all drawn and checked in six languages. The change is a drawing: no plan input, solver, plant model or actuator reads it, so hours, cost, starts and hot water have nothing to compare. In all 992 cells the published parts, pipes and every other field are the same as at the base; the order of the tees differs in 100, and the 126 two-tank cells gain `other_inlet`.

## Head

`b65df290b4f9b0edc578e0fef64e931bbc745061`

One commit on a0da6e4118a97e2afd0b6ac0aa26412d3d3454b7: the card, `tests/card.mjs`, the picture script and the pictures. Run at it: `tests/card.mjs`, `tests/card_drift.mjs` (49 states moved and claimed, 1 identical), `tests/card_browser.mjs`, `tests/features.py` (6488 of 6488), `tests/deployment_shape.py`, `tests/doc_claims.py` (487 of 487), `tests/structure.py`, `tests/class_ratchet.py`, `tests/typing_ruler.py`, `tests/plan_view.py`.

Base 8d5cf276192e1cd5f33f6e20123b0363ed91727f (`handoff/r12-simplify-p16`), measured 2026-12-26.

## Mutation proof

The 3 mutation sites the diff adds in `process_plant.py` are killed by `tests/features_surface.py` and pinned (`python3 tests/mutation_table.py --scope changed --base 8d5cf276192e1cd5f33f6e20123b0363ed91727f --pin-killed --scripts tests/features_surface.py`). One of them, a pipe from a T to itself, survived until this branch's check named it. The 9 pins of the replaced branches are deleted. The card has no mutation lane.

## Null control

The base card given twice to the scorer differs from itself in 0 of 992 cells (`changed` 0).

## Figures

`node dev/audit/harnesses/r12_process_view_score.mjs . cells.json base.js base.js custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, with `cells.json` from `python3 tests/plant_cells.py` and `base.js` the base's card:

| over 992 plants | base | branch |
|---|---|---|
| plants with a drawing defect | 0 | 0 |
| plants with two pipes closer than 8 px side by side | 29 | 0 |
| plants with an upright pipe on the wall of a tank or of the "no buffer" box | 523 | 0 |
| crossings | 2599 | 2594 |
| bends | 22042 | 18672 |
| pipe length, px | 3929008 | 3646020 |

- process view, first constant to the plumbing editor: 2291 lines before, 1924 after; branch points (`if`, `?:`, `&&`, `||`, `??`) 881 before, 669 after, counted by text.
- `process_plant.py`: 399 lines before, 403 after: the table replaces the branches and the second inlet's pipes are new.
- production and tests: `git diff --shortstat 8d5cf276192e1cd5f33f6e20123b0363ed91727f HEAD`
- architecture score: not measured (see Red checks)

## Red checks

Not green or not finished:

- `tests/entities.py`: not finished; killed for memory twice at the previous head (P16's body reports the same). It needs a larger box.
- `tests/arch_score_head.py`: not finished; killed for memory at the previous head.
- architecture score: not measured, before or after; `python3 tools/audit/archscore/score.py --diff 8d5cf276192e1cd5f33f6e20123b0363ed91727f` was killed for memory again here, running with no other test run.
- `tests/harness_headers.py`: 1 of 119, a CPU budget of `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` (240.6 s against 240 s), measured while the score run held 12 GB. Nothing it reads is touched.
- `tests/stress.py`: not rerun (no solver file is touched); at the previous head 1 of 136 failed on a CPU-time budget beside other runs.
- the merged tree: `origin/main` conflicts with P16's head in `tests/entities.py`, `tests/features_cycle.py` and `tests/features_frozen_budgets.json`; this branch touches none of them. Until P16's head merges into main, `body_push.sh` refuses this handoff (AGREEMENT UNMERGED), so the body stays on `handoff-wip/r12-simplify-p17-body`. The red history was not read in this box.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
