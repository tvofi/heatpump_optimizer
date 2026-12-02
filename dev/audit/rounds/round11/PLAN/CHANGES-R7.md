# Revision 7 against revision 6: the plan review's findings answered

Revision 6 is `69d45c3205`; its plan review read `revise 69d45c3205`.
Revision 7 amends `build_residue_plan.py`, `RESIDUE-PLAN.json`,
`CHANGES-R6.md` and `DEVIATIONS-20261202.md` in place and changes nothing
else. `CHANGES-R6.md` stays the revision's account; this file maps each
finding and note to the change. It is re-pinned to the live roster
`handoff/audit-r11-roster` `ae31cab3a2` and `origin/main` `4a08b5f060`;
`CHANGES-R6.md` `## Figures` holds every command.

| item | what changed | where |
|---|---|---|
| finding 1 | carry 30 item 6 is implemented at `b616193b6a` (`refresh_round_rosters`): the moved text says so, part 3 of `R11-CARRY-PREDICT` is items 5 and 7 with 166, and the "no open carry is already built" sentence is corrected | `CARRY_NOTE`, `RULES`, `PARTS`; CHANGES-R6 "The 187 carries", "Existing destinations", Figures |
| finding 2 | the docs edge's dated risk (approve by 2026-12-07T02:16Z keeps the 10.4 h float) and its fallback (no approve at 2026-12-07T12:41Z: the edge is dropped for a hot-file order) | CHANGES-R6 "Edges and hot files", "Risks"; DEVIATIONS (k); combi-split brief |
| finding 3 | `R11-SEAM-store-cells` in seven parts by loader, none crossing a seam; every loader module in `files` and `hot_files`; pull requests 3998 and 4006 named in its hot-file order | `GROUPS`; CHANGES-R6 "New groups", "Edges and hot files", "Risks", Figures |
| finding 4 | carries 124, 153 and 157 move in section A; part 1 is pull request 4004 (merge `fe561d0597`): the queue re-opens the group `not-started`, marks part 1's five carries implemented and writes `next_step` for part 2 only; part 2 pays for its `fixer.md` and `designer.md` text | `BOTH`, `FIXER_P1`, `PARTS`, the destination loop; CHANGES-R6 "Existing destinations", "Pending owner confirmation"; DEVIATIONS (m), (o) |
| finding 5 | section B's `#note` lines read "pending owner confirmation; run only on the owner's answer"; section B's `note` values say the un-deferral is on the owner confirming | the queue's notes |
| note 6 | `R11-OUTSIDE-HYBRID-SOURCE`'s after-edge on `R11-DHW-CANDIDATE-STAGE` is released when the DHW carry moves; its seat was fired 2026-12-02T08:53Z (orchestrator's report); it shares `thermal_model.py`, `coordinator.py` and `config_flow.py` with `R11-OUTSIDE-COP-SOURCE` and the objective path in `optimizer.py` with `R11-SEAM-solver-coopt` | CHANGES-R6 "Edges and hot files"; solver-coopt brief |
| note 7 | carry 175's moved text: a record unless the group builds the run-kind split | `CARRY_NOTE` |
| note 8 | the bidding area is chosen for its spread, never from the owner's install | `R11-ADVISOR-BRACKET-DAY` brief |
| note 9 | killed_by records exist for `_co_optimize` (10) and `_better_objective` (3) | CHANGES-R6 "Edges and hot files" |
| note 10 | the five new "lists no issue" warnings named | DEVIATIONS "Lint state" |

Also, from the dispatch of revision 7: `R11-CI-CASE-SELECT-P4` is `done` on
the live roster (part B not built, mandate ruling 2026-12-02T08:44Z), which
is the only change between the two roster pins; carry 1 of
`R11-DHW-CANDIDATE-STAGE` (items `1ecbd3b9`) moves to `R11-SEAM-solver-coopt`
as revision 6 had it.

## One statement of the dispatch not adopted

The dispatch said `R11-OUTSIDE-HYBRID-SOURCE` overlaps
`R11-OUTSIDE-COP-SOURCE` on `optimizer.py`. On the roster at `ae31cab3a2`
`R11-OUTSIDE-COP-SOURCE`'s `files` do not hold `optimizer.py`; the shared
files are the three named above, and the plan states those.

## Effect on closure

Unchanged: 2026-12-10T13:19Z in all three rosters, critical path 156.51 h,
chain `R11-SEAM-inputs-freshness`, `R11-SEAM-product-text`, `R11-SEAM-docs`
(CHANGES-R6 "Effect on closure").
