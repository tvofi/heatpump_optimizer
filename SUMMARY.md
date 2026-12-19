STATUS: FINAL

# D4 slice 1 of 3: seat s1, step M1 (the card in a real browser)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, in a detached worktree. Chromium is the pre-installed Playwright build.

## Slice
`dev/audit/config/scopes.json` D4 has `seats` {s1: M1, s2: M2, s3: M3}. Slice 1 owns index 0, which is s1: step M1 over files `**`.
That is D4.md Method 1: every card state x language x viewport x theme x input mode, measured with getBoundingClientRect and getComputedStyle.

## Items covered (universe = examined)
- States: `node tests/card_drift.mjs --list` prints 50 lines.
- Languages: `python3 tools/audit/check_scopes.py --repo . --population`, `language` row, gives 6: da de en fi nb sv.
- Viewports: 375x812, 768x1024, 1280x800.
- Themes: HA default light and dark tokens, with `hass.themes.darkMode` matching.
- Modes: default, reduced-motion (`reducedMotion: reduce`), coarse pointer (`hasTouch`, so `(pointer: coarse)` matches).
- **universe=5400 examined=5400** (of these, the 108 editor_schema cells were checked for P4 only; see Coverage gaps), from `harness/m1_card.mjs --repo $EXPORT --out full --jobs 6`. That run printed `RESULT universe_cells=5400 examined=5400 drive_errors=0 harness_errors=0` (`evidence/full_grid_RESULT.txt`).
- Per-cell rows are in `evidence/cells_full_grid.jsonl.gz`; the aggregate is in `evidence/full_grid_aggregate.txt`.

Method:
- Each state runs card_drift.mjs's own driver inside the page. The harness serves the STATES block plus card_rig's helpers as one module, and wraps addEventListener so `fire()` works.
- The language is forced through `hass.language`.
- The card fills the viewport less 16 px gutters, up to 900 px.

Per cell:
- **P1**: Range text line boxes, clipped to non-scrolling overflow ancestors (a scroller excuses its own axis). Occlusion is decided by elementFromPoint. Overlap counts above 0.5 px; a second check counts text past its own box or its clip.
- **P2**: WCAG ratios from computed colours, composited over the first opaque ancestor or the opaque SVG shape under the text.
- **F1**: hit size of every interactive selector, against 24 px, or 44 px on a coarse pointer.
- **F2**: real Tab presses. The harness records reachability, document-order position and a focus indicator, meaning the focused computed style differs from the blurred one.
- **P4**: console errors and page errors.
- **Hover shift**: each interactive element is hovered after a no-pointer null-control wait.

## Findings: 3 (findings.jsonl)
- D4-k1-1 (low, P1): value-axis tick labels overlap. Counts: 1284 cells (1224 at 375 px). The perturbation takes 232 pairs to 0.
- D4-k1-2 (low, P1): the two text lines of each setup "Configure" button overlap by 0.7 px. Counts: all 216 setup cells at 375 px; the perturbation takes 12 to 0.
- D4-k1-3 (low, F2): the layout editor's Tab order follows emission order (pipes first, then boxes in model order), not drawn order. Counts: 216 cells; the perturbation takes 21 to 0.

Security/privacy (DX0) findings: 0.

## Non-findings (examined, held), each over all 5400 cells
- P1 text past its own box or clip: 0 cells (`RESULT p1o=0`). Detector self-test: `perturb.sh null-overlap` / planted nowrap+max-width read p1o=3 on plan_inline.
- P2 contrast: 5 cells, all one driver artefact (below). Detector self-test: `perturb.sh null-contrast` reads p2=6, against 0 at baseline.
- F2 unreached focusables: 0 (`RESULT unreached=0`). Missing focus indicator: 0 (`RESULT noRing=0`).
- P4 console errors and page errors: 0 (`RESULT p4=0`).
- F1 hit targets under the coarse pointer: 0 HTML or SVG controls below 44 px, apart from the pipe case below.
- Hover layout shift: 0 cells outside draft_mid_drag.

## Artefacts and disproved leads (with the harness gap named)
- **P2, `text.now-label` at 1.06:1** (whatif_edited, dark, coarse, 5 languages). The card_drift driver replaces `c._hass` with `{states, callService}` and drops `themes`, so the card falls back to light ink. A copy of the driver that keeps `...c._hass` reads p2=0 on the same cells. Real Home Assistant always passes `themes`.
- **F1, `path.setup-pipe` at 4.7-14 px** (200 layout-editing cells). This is the visible pipe's bbox, which leaves out the stroke. The pointer target is the `layout-pipe-hit` twin at `_targetMinPx()` (card.js:7470-7475). Not a defect.
- **Hover shift, draft_mid_drag** (108 cells, 2850 rows). The state holds a pointer drag open, so any real pointer move continues the drag and moves `span.delta`. Not a hover effect.

## Coverage gaps (with reason)
- **The released build in a real Home Assistant frontend** (D4.md step 1, second half): `unfinished`. There is no HA frontend locally, and no recorded render from the owner's install.
- **editor_schema** (108 cells): the drift state returns schema text. The harness mounts the card editor, but `ha-form` is absent locally, so the editor renders no fields, and the harness returns before the geometry and keyboard checks. These cells were checked for P4 only (0 errors). The editor's layout is `not_reached` and needs an HA frontend.
- **Card width**: a stand-in for a Lovelace column (viewport less 32 px, up to 900 px). Masonry column widths in real HA differ.
- Timing numbers are not used; every number above is a count.
