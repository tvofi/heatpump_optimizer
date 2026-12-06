# Design: R11-REINTAKE-card-slot-floor — the ink invariants hold, a boxed-in slot shares a grouped target

Seat designer-r11-reintake-card-slot-floor. Code read at base 5e31b97e31ca579b143d5a07dfbd23b64f9c02e2 (no predecessor handoff head; the fixer's stop is handoff-wip/r11-reintake-card-slot-floor ff2ba28dcf3baf00a36f8a44caf35670507fa9db, measured at 0718b3c629e8df7da8167fb20d604ccd7ca593e5; `git diff 0718b3c 5e31b97` touches no line of the lane editor, `slotHitExtents` or its tests). Finder's harness: `dev/audit/rounds/round11/D4/s1/m1_slots.mjs`. Criterion: `dev/governance/dimensions/criteria/D4-criteria.md` F1.

## Ruling: which rule gives way

**Neither ink invariant yields, and F1 does not yield. What yields is the one-slot-one-target assumption**: a run whose exclusive span (between its neighbours' inks) is under the floor no longer owns a target alone; it shares one target with its nearer free neighbour. The ink invariants are reworded to their purpose, not loosened: *a target never covers the ink of a slot it does not route to*.

Why the inks win over F1-by-overlap (options 1 and 2 of BLOCKED.md): the ink invariants are a correctness rule, F1 a size rule. A target over a foreign ink makes a press on visible ink act on another slot — the wrong-slot edit P9 fixed (`tests/card.mjs:12294` "a tap on the overlap opens the wrong slot"). On the measured geometry option 2 puts 3.6 px of B's 8.8 px ink under C's target. Option 1 moves the metric and not the press (fixer.md step 17). Option 3 leaves F1 failing, and the orchestrator ruled out an exception. A lane-scale or auto-zoom variant of option 4 is rejected below.

Why grouping is the behaviour fix and not only a metric move: today the tap path ignores the target. `LaneEditor.openMenu` re-resolves the slot by time (`heatpump-optimizer-card.js:12748` `SlotModel.indexAt(runs, at)`), so a tap anywhere in a narrow slot's grown target but off its ink opens **Add**, not **Remove**. Under a coarse pointer at 375 px, tap-to-remove a 15-minute slot needs a hit on 2.9 px of ink. The design routes the tap through the pressed target's members, so every target is the size of what it operates. That covers all narrow slots, not only the 45.

## Shape (owning seam: `LaneEditor` in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`; one owner, no `tests/seam_map.json` entry covers the card)

1. **`slotHitExtents` stays unchanged** (signature, body, its three crowds in `tests/card.mjs:12300-12313` byte-identical). A new pure grouping pass wraps it: start with one item per shown run (ink `x1..x2`, `free = grows(d)`). Lay out the items with `slotHitExtents`. If a free item's target is under `minTarget`, merge it with the adjacent **free** item across the smaller ink gap (ties left). The merged item's ink is the union `first.x1..last.x2`. Lay out again and repeat until none is under or no free neighbour is left. It returns targets `{left, right, members:[index...]}`. A locked run never joins a group, so a group never covers locked ink. It terminates in at most n−1 merges.
2. **Renderer** (`heatpump-optimizer-card.js:12567-12606`): ink rects and edge handles stay per run. It emits one `.slot-hit` per target: `data-index` = the first member, plus `data-members="i j"` **only when there are two or more members**. A singleton's markup stays byte-identical. A group's `aria-label` lists each member's start–end. It stays one tab stop per target.
3. **Gesture routing** (`onDown` at `:12913`, tap-release at `:13086`, keyboard at `:13178`): `openMenu` takes the pressed target's member list. A singleton's menu now acts on its own index, not on `indexAt` (the tap fix). A group's menu shows one remove row per editable member, labelled by time. They are `.slot-menu button`s, which are already floored at `targetFloorPx` (`:5252`). A drag that starts on a group picks the member whose ink is nearest the press time. Inside a group that is exactly today's partition, so drag precision neither improves nor regresses; the floored path to every member is the tap.
4. **New strings**: one per channel for a time-labelled remove row ({start}, {end}), in all three `STRINGS` tables (en, sv, de). An F3-style key check covers all three.

Data flow before: press → target `data-index` (drag) or time → `indexAt` (tap). After: press → target members → nearest member (drag) or member rows (tap). Kept invariants: every target covers each member's ink; no two targets overlap; no target covers non-member ink; every editable shown run is a member of exactly one target.

Spike (scratch, not committed; the grouping pass above run over the base `slotHitExtents`): BLOCKED.md's 375/coarse geometry (321 px / 900 units) gives base 44.50, 44.50, 41.04, 44.33, 44.50 px. The design gives A 44.50, {B,C} 44.50, D 44.50, E 44.50, with zero foreign-ink covers. D's 44.33 (the 0.48-unit clamp the fixer named) is cured by the re-layout, not by grouping D. The unit crowds group as `boxed_in` {0,1}+{2}, `pair_close` unchanged, and `shared_steps_like` {0..3}+{4}.

## Alternatives that lost

- **Overlap foreign ink (BLOCKED options 1/2)**: it makes wrong-slot edits, see above.
- **Change the lane scale / auto-zoom under a coarse pointer**: the lane shares its x-scale with every chart panel (`scaleX`, `:12481`). A run gap can be a single 15-minute step, so the zoom needed is the floor divided by the px of a three-step span, which grows without bound as the window lengthens. That would hide most of the horizon on open, and it is a view-module change, a second owner.
- **Group the whole crowd always (cluster ignoring the floor)**: it puts a chooser on slots that already clear the floor, which is a behaviour change with no finding.

## Cells and D12 matrix

Harness cells, rerun by the fixer at merge base: `VPS=375,…` all viewports, `POINTER` fine and coarse, `LANGS` en/sv/de, all `STATES` of `m1_browser.mjs` (the 45 are all 375; 42 coarse, 3 the `coarse_pointer` state under the fine pass). The grouping uses `minTarget`, so it applies to the fine floor too. No fine-floor boxed-in cell is in the grid, so a unit crowd at 24 pins it.

The editor reads only per-channel runs (`ManualPlan.laneSpecs`, `:12003`, fixed `dhw` + `space`), `interactive` (`what_if`) and the pointer. Rows, each needing a test:

| row | behaviour | test |
|---|---|---|
| DHW configured, dense dhw lane | group formed, ≥ floor, tap menu lists members | browser probe below, the 45 cells |
| DHW absent (dhw lane empty) | no dhw targets; markup byte-identical | unit: empty lane → no targets |
| space lane dense | same pass, space channel | unit crowd on `space` + menu string key |
| secondary heat (wood lane) present/absent | wood lane is ink-only, no `.slot-hit`; unchanged | existing `tests/card.mjs:10473` wood-lane check stays green |
| `what_if` off | `interactive` false → no targets; byte-identical | unit: interactive false |
| boxed-in next to locked run (past / beyond ceiling) | merges only with free side; never covers locked ink | unit crowd with `grows` false on one neighbour |
| boxed-in between two locked runs | **residual under floor**, no merge possible | unit crowd asserts it is reported, not silently grown |
| language en/sv/de | time-labelled rows translated | key present in all three tables |
| buffer, mixing valve, emitters, zones, cooling, optional sensors | unreachable: no input to the lane editor beyond the two channels' runs | none (stated) |

Null control for unconfigured keys: a lane with no target under the floor renders byte-identical (singleton markup unchanged). Card goldens in `tests/golden/card_claimed_drift.txt` move only for fixtures with a boxed-in slot, and are claimed there if they do.

## Evidence plan (fixer.md steps 2–4)

- **Failing test first** (`tests/card.mjs`): the grouping pass over `boxed_in` and BLOCKED.md's 375 geometry asserts every target ≥ `minTarget`, foreign-ink covers = 0 and membership = exactly-once. It is red at base (41.04 px target). Plus a tap-route unit check: a press on a singleton's margin off-ink opens Remove for that index. It is red at base (`indexAt` → Add).
- **Null control (the brief's), one probe, four arms**: run it over `m1_browser.mjs` with `VPS=375` and the same filters as `m1_slots.mjs`. For each `.slot-hit` it counts (a) border box under 43.95 px coarse / 23.95 fine, (b) covers an ink whose index is not in `data-members`/`data-index`, (c) a tap at the target centre opening a menu whose remove rows ≠ editable members. Arm 1, base: (a) = the harness's 45, so red. Arm 2, the judge's `PERTURB=1` (the rule applied the wrong way: overlap kept): (a) ≈ 0 but (b) > 0, so red. Arm 3, option 2 (C's target over B's ink edge): (b) > 0, so red. Arm 4, the design: (a)=(b)=(c)=0, so green. A metric-only widening (data-index, no members) also fails (b) and (c). `tests/card_browser.mjs:2814` "no slot target covers another slot's ink" becomes member-aware (`mine` = any member ink). That is the same rule stated for shared targets, and arms 2–3 keep it red-capable.
- **Finder's harness at both ends**: `m1_slots.mjs` slot_under_floor 45 → 0 and slot_wcag_fail stays 0. Its `PERTURB` line still applies (the line is unchanged).
- **Mutation targets**: the grouping pass's under-floor comparison and its nearer-gap choice, the singleton-only `data-members` emission, and `openMenu`'s member routing (each killed by the tests above; run vacuous_probe per the round note).

## Hot files, serial position, carries

Hot: `heatpump-optimizer-card.js` (lane editor, `STRINGS` ×3), `tests/card.mjs`, `tests/card_browser.mjs`. No `after` edge is named in the brief. A concurrent group touching `LaneEditor` or `STRINGS` serialises with this one. No structure-budget raise is expected: one new function and no new module. The fixer re-measures with `tests/structure.py`.

- Carry: R11-REINTAKE-card-slot-floor — the tap path's `indexAt` re-resolution is in this group's scope (it is the target's own route). It is fixed here and not filed.
- Carry: R11-REINTAKE-card-slot-floor — residual: a free run boxed in between two locked runs cannot reach the floor without covering locked ink. It is reported by the unit row above. If reachable states produce it, it needs an owner ruling on F1 (pending owner confirmation, not decided by this seat).
- Carry: R11-REINTAKE-card-slot-floor — sibling outside the harness: `.slot-handle` rects (`LANE_EDGE_GRAB_COARSE` 16 units ≈ 5.7 px at 375) are interactive and under F1. The harness does not count them. The fixer enumerates and either covers them or records why they are sub-regions of the slot target (they carry no tabindex/role).
