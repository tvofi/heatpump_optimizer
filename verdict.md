Design review: approve 1d44d8e64aca9b119e1d0cc3537ef66a3887fa15

Seat design-reviewer-r11-reintake-card-slot-floor, round 2. Scope: the delta `git diff 1958b231241719d144e73b5e842607a75acfae5e 1d44d8e64aca9b119e1d0cc3537ef66a3887fa15 -- design.md`, which is not a full re-review. The note's base e298470 is judged against e273fc9d0d4a44ad27158c4b5570ef751cc06439: `git diff e298470 e273fc9d -- custom_components/heatpump_optimizer/www tests/card.mjs tests/card_browser.mjs` is empty, so every new line citation holds at e273fc9d. Each one was checked there: `TARGET_SLACK_PX` :3006, `slotHitExtents` :3036, `laneSpecs` :12020, wood lane pointer-events none :12642, `indexAt` in openMenu :12765, restoreFocus :12896-12901, onDown :12921, tap-release openMenu :13103, onContext :13111-13119, Delete :13146-13156, Enter's openMenu :13195.

## Revise points of e4e5a6c1, each resolved

1. Delete/Backspace on a group (card.js:13146-13156): Shape 3 states that a target with `data-members` never removes and opens the member chooser with focus, and that a singleton keeps today's outright remove. Evidence test (iii) is red if Delete removes `data-index`. The note says "every member is free by construction". That holds at e273fc9d:12584-12585: the `grows` predicate is `interactive && !(run.end <= lo || run.start >= hi)`, the same test as the renderer's `locked`. A locked run never joins a group (Shape 1), so no editability split exists inside a group.
2. onContext (card.js:13111-13119): it is in Shape 3's routing list through `targetMembers(data)`. Test (ii) drives contextmenu as well as pointerup. Null-control arm (c) counts right-click and Delete.
3. Merge rule: Shape 1(a)-(d) makes exactly one merge per re-layout: the most-deficient item first (ties leftmost), across the nearer ink gap (ties left). Test (i) pins membership: 375 geometry `[[A],[B,C],[D],[E]]`, its mirror `[[A],[B],[C,D],[E]]`, `boxed_in` `[[0,1],[2]]`, and both locked variants. The nearer-gap, most-deficient, tolerance and batch mutants each have a named killer in (i). The "Alternatives" section now rejects the batch variant, {D,E}.

## Held from round 1, unchanged in substance

The ruling (neither ink invariant yields; the one-slot-one-target assumption does) and the four-arm null control both hold. Arm (c) is widened to the new press paths, and arms 1-3 are still red-capable. The D12 matrix rows hold. The wood row now cites :12642, and the locked-neighbour rows now name membership. The seam and cost also hold: one owner (`LaneEditor`), two new functions, three hot files. Of the open `design/*` refs, only R11-SEAM-card names `.slot-hit`, once, as a hit twin in a rejected pipe alternative (design.md:123). It claims no part of LaneEditor, slotHitExtents, the press routes or restoreFocus.

## Fixer notes from round 1, carried

restorefocus-members (Shape 3 and test iv), merge-tolerance (Shape 1(b) and the (i)-mirror mutant) and vacuous-probe-at-handoff are each present with their `Carry: R11-REINTAKE-card-slot-floor (item ...)` marker.

## Notes for the fixer

- The note leaves the tie-break direction (ties left) as a survivor to triage, because no measured geometry ties. A synthetic unit crowd with two equal ink gaps, or two equally deficient items, costs one assertion and kills it. Prefer that pin to a survivor_triage entry. Carry: R11-REINTAKE-card-slot-floor (item tiebreak-pin)
- The residual (a free run between two locked runs) is a conditional owner point, not one open at this approve. Round 1 established that none of the 45 cells has a locked neighbour, so it does not gate the fixer's dispatch. If the fixer's harness run at merge base finds a reachable state that produces it, the fixer stops and routes it as `decision: owner`. Carry: R11-REINTAKE-card-slot-floor (item residual-owner-route)
- vacuous_probe was not run at review, again: the ref holds only design.md, with no code and no history in common with main. It stays owed at handoff (item vacuous-probe-at-handoff). Carry: R11-REINTAKE-card-slot-floor (item vacuous-probe-at-handoff)

Token count: not reported by this harness.
