# Round 11 plan deviations, 2026-12-17

## Deviation (ae): four groups start before their after-edges merge (2026-12-17)

Owner order 2026-12-17T06:15Z: "Pull closure earlier, add workarounds where safe".
Before it, the plan page projected closure at 2026-12-22T02:30Z with these four
groups waiting on open pull requests.

| group | edge kept | start |
|---|---|---|
| `R11-OUTSIDE-WOOD-MASONRY-HEATER-P2` | after `R11-OUTSIDE-WOOD-MASONRY-HEATER` (#4301) | stacked: built on #4301's head 01d0862e |
| `R11-OWNER-TWO-TANK-COUPLING-COP` | after `R11-OUTSIDE-WOOD-MASONRY-HEATER` (#4301) | stacked: built on #4301's head 01d0862e; design 62a8dc67 approved |
| `R11-OWNER-SETUP-PROCESS-VIEW` | after `R11-OWNER-TOPOLOGY-ROLE-SLOTS` (#4321) | stacked: built on #4321's head 6bf291d6; design f60a68b9 approved |
| `R11-DOCS-TRUTH-AUDIT` | after its seven groups | early: audits current main; its body lists the docs sections each still-open pull request touches, for a final delta pass after they merge; design 233b39c5 approved |

What does not change: every edge stays in the roster. A stacked group's pull
request opens only after its predecessor merges, with `origin/main` merged in
then, so its diff and its review cover its own work only. Review, required
checks, gates and budgets are untouched. The cost is rework when a
predecessor's head moves before it merges: the stacked fixer merges the new
head in, as its brief says.

Dispatched 2026-12-17T06:24Z, cloud fixers on opus.

### Correction to (ae), 2026-12-17T07:00Z

The table above names one edge for `R11-OWNER-SETUP-PROCESS-VIEW`. Its approved
design f60a68b9 section 7 has two: `R11-OWNER-TOPOLOGY-ROLE-SLOTS` and
`R11-OWNER-TWO-TANK-COUPLING-COP` P2. The fixer stopped on it before writing
code. The group now runs the design's own section-1 split: P1 (M) stacked on
#4321 now; P2 (L) after the two-tank group's coupling keys land. The two-tank
group's first seat rotated at its context budget with P1 in progress and was
resumed from its checkpoint.

## Deviation (af): later parts start at their predecessor's handoff; closeout tooling built now (2026-12-17T07:12Z)

Owner order repeated 2026-12-17T07:10Z: "Pull closure earlier, add workarounds where safe".

1. `R11-OWNER-TWO-TANK-COUPLING-COP` P2 starts stacked on P1's handoff head, P3 on P2's, and
   `R11-OWNER-SETUP-PROCESS-VIEW` P2 on TWO-TANK P2's, each before its predecessor merges. The
   design's order (P1 -> P2 -> P3, one store-model seam, P2 reads P1's offset) is kept; only the
   start moves from merge to handoff. Each part's PR opens after its predecessor merges.
2. `R11-CLOSEOUT-CLEANUP` and `R11-CLOSEOUT-BRANCH-CLEANUP` build their tooling now as normal
   reviewed pull requests (closeout.py derives the round's own closeout group; the branch-pruning
   check with --dry-run and --self-test) and record a dry run in the body. Nothing is applied,
   pruned or deleted before round end; the apply step keeps every after-edge.
