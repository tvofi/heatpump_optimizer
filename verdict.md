Design review: approve 12d6d22ad66ac3ef7d8f11e3294eb8a5ab2f0aaf

Group R11-OUTSIDE-THERMAL-PRICE (outside request #4167 by rasenschachmatt), round 2. Note read at 12d6d22ad6 from a detached worktree; tree read at base 11409a606b93b5972910688360c0a1b252dcc870 (= origin/main). Reviewed `git diff 73fb21e893..12d6d22ad6` (design.md only) against verdict 7d9afb7c57. card.js below is custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js.

## Round-1 revise points, each closed

1. Hidden by default now has a mechanism and its sites, and they are the sites the tree has: `Legend.load` (card.js:9636-9643, seeds only `v === false`), editor `_data` (card.js:17044-17046), editor save (card.js:17113-17117), config validation (card.js:15856-15864, already accepts a boolean per `SERIES_DEFS` key). Seeding in `Legend.load` reaches every reader of the hidden map, which is assigned in one place (card.js:15984) and read at card.js:6717 and :9697. The docs sites resolve (docs/dashboard-card.md:1085, :1106, :1131). The card-config D12 row, the null control for existing keys and the four mutation targets are in the note.
2. Empty chips: a def-level opt-in joining the band condition at `Legend.html` (card.js:9696), with dimmed chips as the stated loser; the invariant, the DHW, cooling and card-config rows and the null control's legend delta now say "chip absent" only for the two flagged defs. tests/card.mjs:542 is an `every(includes)` check and :6097 reads `solar` and `price` only, so both hold unedited as the note says.
3. R11-SEAM-plant-model is named: merged as 38e231f9c3, an ancestor of the base; `OptimizationResult.zone_trajectories` (optimizer.py:2754) and its one call (coordinator.py:4824) are not touched by this note. The ordering routed to the orchestrator in round 1 is settled by the fork; no decision is open.

## Checked, no point

- Step 5, sibling designs: every `design/*` ref scanned for this seam's symbols. design/r11-outside-hybrid-source-p2 (d1c7944e9b), design/r11-owner-wood-cost-saving (c7ec348cd4) and design/R11-SEAM-combi-split (b9e4af77c6) each add their own field to `OptimizationResult` (fuel cost and source schedule; fuel cost per source; the combi fraction, already at optimizer.py:2690 in the base); none adds a per-step COP, a forecast-row key or a `SERIES_DEFS` entry. design/r11-recut-cop-ask-band adds nothing to the result. design/R11-SEAM-card is type scale and tokens, no legend or series logic.
- Step 4: the failing tests fail at the base (no COP list, no row key, no def); the null control (SVG equality when hidden) moves under un-hiding; claim files named are the right two.
- Step 6: six hot files, no split; fits L.
- Vacuous-probe overlay: not run; there is no code at a design review.
- Seat token count: not reported by the harness.

## Notes for the fixer (carried, not revise points)

- The stored chip map is the whole hidden map (card.js:9672), so after the first click on any chip it carries both new keys as `true`, and `Legend.load` then lets that stored value beat a `series: {<key>: true}` written to the config afterwards (card.js:9652-9656). It mirrors what an existing key does when its config `false` is removed after a click, but here it follows from a click on an unrelated chip. Pin the behaviour chosen with a test (config `true` after an unrelated stored click), and either store only keys whose state differs from the def default or state the precedence in docs/dashboard-card.md. Carry: R11-OUTSIDE-THERMAL-PRICE (item stored-toggle-config-true)
- "Chip absent with all-`None` values" rests on `hasData: lines.length > 0` (card.js:6716): the two defs' line builders must emit no line, not an empty one, for an all-`None` column; the note's chip test pins it only if its fixture carries the key with `None` values rather than omitting the key. Use both fixtures. Carry: R11-OUTSIDE-THERMAL-PRICE (item all-none-fixture)
- docs/dashboard-card.md:1131 lists the valid `series` keys; the two new keys join that list as well as the default column. Carry: R11-OUTSIDE-THERMAL-PRICE (item docs-key-list)
- The roster's hot files for this group omit optimizer.py and payload.py (the note's own carry); three open designs above also edit the `OptimizationResult` dataclass, so the roster entry needs both files before the fixer forks. Carry: R11-OUTSIDE-THERMAL-PRICE (item roster-hot-files)
- D12, outside this group's scope: the hybrid source's cost per kWh of heat as a comparison series on the price panel stays with the note's carry. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2 (item heat-price-comparison-line)
