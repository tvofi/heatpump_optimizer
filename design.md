# Design: R11-REINTAKE-card-slot-floor — the ink invariants hold, a boxed-in slot shares a grouped target

Seat designer-r11-reintake-card-slot-floor, revise of 1958b231241719d144e73b5e842607a75acfae5e against `Design review: revise 1958b231 class-open` (design-verdict/r11-reintake-card-slot-floor e4e5a6c1e8c4db3ac922a623d0b2b9f4aca15a8d). Code read at base e298470e3c795e54c557551b2c926fc13ab102ef. There is no predecessor handoff head. `git diff 5e31b97 e298470 -- custom_components/heatpump_optimizer/www` touches only the setup diagram's strings and `setupSvgHtml`, and no line of `LaneEditor` or `slotHitExtents`. Line numbers below are at e298470. The fixer's stop is handoff-wip/r11-reintake-card-slot-floor ff2ba28dcf3baf00a36f8a44caf35670507fa9db (BLOCKED.md, measured at 0718b3c). Finder's harness: `dev/audit/rounds/round11/D4/s1/m1_slots.mjs`. Criterion: `dev/governance/dimensions/criteria/D4-criteria.md` F1.

## Ruling: which rule gives way (unchanged, the verdict holds it)

**Neither ink invariant yields, and F1 does not yield. What yields is the one-slot-one-target assumption.** A run whose exclusive span (between its neighbours' inks) is under the floor no longer owns a target alone. It shares one target with its nearer free neighbour. The ink invariants are reworded to their purpose, not loosened: *a target never covers the ink of a slot it does not route to*.

The inks win over F1-by-overlap (options 1 and 2 of BLOCKED.md) because they are a correctness rule and F1 is a size rule. A target over a foreign ink makes a press on visible ink act on another slot, which is the wrong-slot edit P9 fixed (`tests/card.mjs:12446` "opens the wrong slot"). Option 2 puts 3.6 px of B's 8.8 px ink under C's target. Option 1 moves the metric and not the press (fixer.md step 17). Option 3 leaves F1 failing, and the orchestrator ruled out an exception.

Grouping is the behaviour fix and not only a metric move, because no press path today routes through the target. `openMenu` re-resolves by time (`heatpump-optimizer-card.js:12765` `SlotModel.indexAt(runs, at)`). Tap-release (`:13103`) and right-click (`onContext`, `:13111-13119`) reach it that way, so a press in a grown target's margin off-ink opens **Add**, not **Remove**. Delete (`onKeydown`, `:13146-13156`) removes `data-index` outright. The design routes every press through the pressed target's members.

## Shape (owning seam: `LaneEditor` in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`; one owner; no `tests/seam_map.json` entry covers the card)

1. **Grouping pass, `slotHitExtents` unchanged** (`:3036`, signature and body; its crowds at `tests/card.mjs:12451-12453` stay byte-identical). A new pure function starts with one item per shown run: ink `x1..x2`, `free = grows(d)`, `members=[index]`. Then it loops:
   (a) Lay out all items with `slotHitExtents`.
   (b) Collect the free items whose width is under `minTarget - 1e-6` (the tolerance `slotHitExtents` already uses) and that have at least one adjacent free item.
   (c) If there are none, stop.
   (d) Otherwise merge **exactly one** item: the most deficient (smallest width; ties to the leftmost). It merges with its adjacent free item across the smaller ink gap (ties left). The merged ink is `first.x1..last.x2`. Go back to (a).
   **One merge per re-layout** is the rule, because a merge frees space for the other items. At base, D is 124.28 units: under `minTarget` (floor plus `TARGET_SLACK_PX`, `:3006`) but over F1. A batch pass merges D with E (gap 49.53 units, against 66.03 to C), which puts a chooser on a slot that clears F1. One merge at a time cures D by the re-layout. A locked run never joins a group. The loop ends within n−1 merges. Output: `{left, right, members:[index...]}`.
2. **Renderer** (`:12584-12625`): ink rects and edge handles stay per run. It emits one `.slot-hit` per target, with `data-index` = the first member. `data-members="i j"` is added **only for two or more members**, so a singleton's markup is byte-identical. A group's `aria-label` is a new string listing each member's start–end and saying that Enter or Delete opens a choice. It has one tab stop.
3. **Routing: one helper, every press path.** `targetMembers(dataset)` returns `data-members` split, else `[data-index]`, else `null` (a lane press). `openMenu` gains a trailing `members` argument. With `members` it lists one remove row per member, labelled by time when there are two or more; a singleton keeps today's single button and string. With `null` it keeps today's `indexAt` path (lane add/remove).
   - **Tap-release** (`onDown` `:12921`, release `:13103`): `drag.members` is set from the pressed target and passed to `openMenu`.
   - **Right-click** (`onContext` `:13111`): passes `targetMembers(data)`. It is the same fix as tap.
   - **Enter/Space/ContextMenu** (`onKeydown`, `:13158-13195`): passes `targetMembers(data)` and focuses the first row.
   - **Delete/Backspace** (`onKeydown`, `:13146-13156`): a singleton keeps today's outright remove. A target with `data-members` **never removes**. It opens the same chooser as Enter, with focus. Every member of a group is free (editable by construction), so "delete when exactly one member is editable" never fires and is not used.
   - **Drag start** on a group picks the member whose ink is nearest the press time, which is today's partition inside the group.
   - `restoreFocus` (`:12896-12901`) matches `data-members` as well as `data-index`.
4. **New strings** in all three `STRINGS` tables (en, sv, de): one time-labelled remove row per channel ({start}, {end}), and the group aria-label ({lane}, {times}). An F3-style key check covers all three.

Data flow before: press → `data-index` (drag, Delete) or time → `indexAt` (tap, right-click, Enter). After: press → `targetMembers` → nearest member (drag), member rows (tap, right-click, Enter, group Delete), or own index (singleton Delete). Invariants kept: every target covers each member's ink; no two targets overlap; no target covers non-member ink; every editable shown run is a member of exactly one target.

**Spike** (scratch, not committed; the pass above over e298470's `slotHitExtents`). On BLOCKED.md's 375/coarse geometry (321 px / 900 units, floor 124.77 units, inks A–E as BLOCKED.md lists them), base widths are 44.50, 44.50, 41.04, 44.33 and 44.50 px. The design gives {A} 44.50, {B,C} 44.50, {D} 44.50, {E} 44.50, with zero foreign-ink covers. The batch variant gives {A}, {B,C}, {D,E} 55.93. The mirror of that geometry (x → 900−x, labelled A–E in its own left-to-right order) gives {A}, {B}, {C,D}, {E}, which is the same pair. Unit crowds at minTarget 24.5: `boxed_in` {0,1}+{2}; `pair_close` {0}+{1}; `shared_steps_like` {0,1,2,3}+{4}; `boxed_in` with run 0 locked {0}+{1,2}; `boxed_in` with runs 0 and 2 locked {0}+{1} 23.00+{2}, the residual row.

## Alternatives that lost

- **Overlap foreign ink (BLOCKED options 1/2)**: makes wrong-slot edits, see above.
- **Change the lane scale or auto-zoom under a coarse pointer**: the lane shares its x-scale with every chart panel (`scaleX`, `:8427`). A run gap can be one 15-minute step, so the zoom needed grows without bound with the window. That is a view-module change and a second owner.
- **Group the whole crowd always, or merge every under-`minTarget` item per pass**: puts a chooser on slots that clear F1 ({D,E} above), a behaviour change with no finding.
- **Delete on a group removes the nearest-to-focus member**: focus has no position inside a target, so the choice would be arbitrary. That is the wrong-slot edit again.

## Cells and D12 matrix (unchanged rows; the verdict holds them)

Harness cells, rerun by the fixer at merge base: all `VPS`, `POINTER` fine and coarse, `LANGS` en/sv/de, all `STATES` of `m1_browser.mjs`. The 45 cells are all at 375: 42 coarse, plus 3 in the `coarse_pointer` state under the fine pass. The pass uses `minTarget`, so it also applies at the fine floor. A unit crowd at 24 pins that.

| row | behaviour | test |
|---|---|---|
| DHW configured, dense dhw lane | {B,C} grouped, ≥ floor, tap/right-click/Enter/Delete open the member chooser | browser probe, the 45 cells |
| DHW absent (dhw lane empty) | no dhw targets; markup byte-identical | unit: empty lane → no targets |
| space lane dense | same pass on the space channel | unit crowd on `space` + string key |
| secondary heat (wood lane) present/absent | ink-only lane (`:12642` pointer-events none), no `.slot-hit`; unchanged | existing wood-lane checks stay green |
| `what_if` off | `interactive` false → no targets; byte-identical | unit: interactive false |
| next to a locked run | merges only to the free side; never covers locked ink | unit: `boxed_in` run 0 locked → {0},{1,2} |
| between two locked runs | **residual under floor**, no merge possible | unit asserts {1} at 23.00 is reported, not silently grown |
| language en/sv/de | row and group aria strings translated | key present in all three tables |
| buffer, mixing valve, emitters, zones, cooling, optional sensors | unreachable: the editor reads only the two channels' runs (`laneSpecs`, `:12020`) | none (stated) |

Null control for unconfigured keys: a lane with no target under `minTarget` renders byte-identical (singleton markup and singleton menu unchanged). Card goldens move only for fixtures with a boxed-in slot, and are claimed in `tests/golden/card_claimed_drift.txt` if they do.

## Evidence plan (fixer.md steps 2–4)

- **Failing tests first** (`tests/card.mjs`):
  (i) **Pinned membership**, not only bounds: BLOCKED.md's 375 geometry → `[[A],[B,C],[D],[E]]`; its mirror → `[[A],[B],[C,D],[E]]`; `boxed_in` → `[[0,1],[2]]`; the two locked variants as in the spike. Each also asserts every free target ≥ `minTarget − 1e-6`, zero foreign covers, and exactly-once membership. Red at base: the function is absent and C's target is 41.04 px.
  (ii) **Tap and right-click route**: a press on a singleton's margin off-ink opens Remove for that index, through pointerup and through `contextmenu`. Red at base (`indexAt` → Add).
  (iii) **Delete on a group**: a group target receives Delete. The draft is unchanged, a menu is open with one remove row per member, and focus is on its first row. This is red if Delete removes `data-index`. Delete on a singleton still removes it (the existing check).
  (iv) `restoreFocus` with a non-first member's index focuses the group target.
- **Mutants and their killers** (the spike ran each one):
  - nearer-gap flipped to farther gives {C,D} on 375: killed by (i).
  - most-deficient replaced by first-under gives {A,B},{C,D} on the mirror: killed by (i)-mirror.
  - tolerance `minTarget − 1e-6` replaced by `minTarget` gives a spurious {A,B,C,D} on the mirror (float residue after a merge): killed by (i)-mirror.
  - a batch merge gives {D,E}: killed by (i).
  - `data-members` emitted on singletons: killed by the byte-identical null control.
  - `openMenu` members dropped: killed by (ii).
  - the group-Delete branch dropped: killed by (iii).
  - Survivor to triage, not pin: the tie-break direction (no measured geometry has an exact tie).
  Run vacuous_probe per the round note.
- **Null control (the brief's), one probe, four arms**, over `m1_browser.mjs` with `VPS=375` and `m1_slots.mjs`'s filters. For each `.slot-hit` it counts (a) a border box under 43.95 px coarse / 23.95 px fine, (b) a covered ink not in `data-members`/`data-index`, and (c) a tap, right-click or Delete at the target centre whose remove rows ≠ its members, or that removes without a menu on a group. Arm 1, base: (a) = 45, red. Arm 2, `PERTURB=1` (overlap kept): (b) > 0, red. Arm 3, option 2: (b) > 0, red. Arm 4, the design: (a)=(b)=(c)=0, green. A metric-only widening fails (b) and (c). `tests/card_browser.mjs:2814` "no slot target covers another slot's ink" becomes member-aware.
- **Finder's harness at both ends**: `m1_slots.mjs` slot_under_floor 45 → 0, slot_wcag_fail stays 0. Its `PERTURB` line is unchanged.

## Hot files, serial position, carries

Hot: `heatpump-optimizer-card.js` (`LaneEditor`, `STRINGS` ×3), `tests/card.mjs`, `tests/card_browser.mjs`. No `after` edge. A concurrent group touching `LaneEditor` or `STRINGS` serialises with this one. No budget raise expected (two new functions, no module); the fixer re-measures with `tests/structure.py`.

- Carry: R11-REINTAKE-card-slot-floor — the `indexAt` re-resolution on tap, right-click and Enter, and the outright Delete, are this group's scope (the target's own routes). Fixed here, not filed.
- Carry: R11-REINTAKE-card-slot-floor — residual: a free run boxed in between two locked runs cannot reach the floor without covering locked ink. The locked-both unit row reports it. If reachable states produce it, it needs an owner ruling on F1 (pending owner confirmation, not decided by this seat).
- Carry: R11-REINTAKE-card-slot-floor — sibling outside the harness: `.slot-handle` rects (`LANE_EDGE_GRAB_COARSE` 16 units ≈ 5.7 px at 375) are interactive and under F1, uncounted by the harness. The fixer enumerates them and either covers them or records why they are sub-regions of the slot target (no tabindex or role).
- Carry: R11-REINTAKE-card-slot-floor (item restorefocus-members) — `restoreFocus` (`:12896-12901`) matches `data-index` only. A non-first member's index matches no target, so focus falls to the lane. Match on `data-members` too (Shape 3, test iv).
- Carry: R11-REINTAKE-card-slot-floor (item merge-tolerance) — compare against `minTarget` with the 1e-6 tolerance `slotHitExtents` uses. Without it, the mirror geometry merges spuriously (spike: {A,B,C,D}). Shape 1(b), killed by (i)-mirror.
- Carry: R11-REINTAKE-card-slot-floor (item vacuous-probe-at-handoff) — vacuous_probe was not run at design: this ref holds design.md only, with no common history with main. The fixer runs it at handoff per the round note and answers each rule A/B/C line in the body.
