Repairs PR #4797 (`fix/r12-rca-process-flow-shipped-defect`) in `dev/audit/rca/r11-process-flow-shipped-defect.md` to resolve all three blocking findings and all seven notes in `origin/probe/rev-4797-f5891e89:VERDICT.md`:

- Corrects `tests/card_browser.mjs` line citations (`:438`, `:847`, `:1185`) and describes the actual `P9 grid` blind spot at `:1251` (skips non-`<text>` SVG geometry `<path>`, `<circle>`, `<rect>`, leaving text-vs-vessel-rim, text-vs-pipe, pipe-vs-pipe crossings, `<path>` outside `viewBox`, and degree-0 parts unchecked, while `.pv-canvas { overflow-x: auto }` at `heatpump-optimizer-card.js:8900` permits horizontal scrolling).
- Corrects Cause #4 to cite PR `#4359` round 1 (`b22b0a739556`, replacing absent `d43d40bf04`) and `f44e331146` accurately as verified in the tree (`tests/features_surface.py:6574-6598`, `tests/card.mjs:16773-16778`) and live `topology.describe_setup` / `processCouple()` (`heatpump-optimizer-card.js:17906-17915`).
- Re-derives the `RELEASE_NOTES.md` match count (`25` lines from `rg -n -i 'card|svg|layout|overlap|clip|visual' RELEASE_NOTES.md | wc -l`, replacing `82`) and labels `P(recurrence)` explicitly as an estimate.
- Resolves all notes: `process_plant.py:204`, `processLabelBoxes()` at `heatpump-optimizer-card.js:18354` (and `tests/card.mjs:16634-16638`, `:16844-16854`), `processGeometry()` at `:18194` (`:18245`, `:18248`) with `cold` rendered as `cold in` `<text>` at `:18629-18630` (not an open junction dot), two separate failure rows (`(c)` and `(a)`), induced work in the cost test (`loop_ledger.py` `unread` + loop study `r10-round-end.md` P742 / `wave-r11-groups.json` L8), PR `#4798` / `#4799` links and `root-cause.md` §5 rung justification, and historical/pruned marking for `f60a68b943`, `62e1ec565f`, `6c32610cd8`, and `547adbd131`.

## Head

`bb5da5ee4cf913b8f3c039fc1d11ff7a5bd1c4f6`

## Mutation proof

n/a: documentation-only RCA record under `dev/audit/rca/`; detector fail/pass demonstration is required inside planned `R12-OWNER-PROCESS-FLOW-OVERHAUL` (`defect-root-cause.md:107-109`).

## Null control

n/a: `dev/audit/` is on `tests/closure.py`'s `INERT` list; `tests/structure.py` and `tests/entities.py` pass unchanged.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
