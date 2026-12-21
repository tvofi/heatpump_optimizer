Fix review: blocked ff8def40003501d925856f419514502306c5b891 other: RCA misstates card_browser.mjs SVG coverage and lines, PR 4359 cause 4, and RELEASE_NOTES count (25 vs 82)

## Block

The sole deliverable of PR #4797 is `dev/audit/rca/r11-process-flow-shipped-defect.md`, which will guide `R12-OWNER-PROCESS-FLOW-OVERHAUL` and a companion policy pull request. Three central factual claims contradict the repository tree and PR #4359 history (`root-cause.md` §1, §4; `fix-review.md` step 8):

1. **`tests/card_browser.mjs:419, 804, 1142` citations and SVG-skip claim are wrong (RCA §2 line 32, §3 line 36).**
   - At `8178ae9f36` (and `HEAD`, `7cb371d3e1`), line `419` is inside `hpoContrastKit()`'s JSDoc comment, line `804` is `card.hass = ... RUNNING`, and line `1142` is `}`. The actual matching statements are at lines `438`, `847`, and `1185` (and were `433`, `842`, `1180` even at `b1c07dc8f3`).
   - None of those three functions are DOM/overlap/overflow walkers: `438` (`hpoContrastKit`) is a contrast check excluding SVG because SVG paints with `fill`, `847` (`blockerHide`) checks zero-size boxless HTML text under injected blocker-hide CSS, and `1185` (`pageStructure`) hashes visible tag/class names for `docs/img/card/pages.json`.
   - The real-browser contrast/overflow/text-overlap lane (`P9 grid`, `tests/card_browser.mjs:1247-1275, 1346-1374, 1805-1879`) **includes** `process_owner` and `process_no_buffer` (lines `308-318`) and **does** inspect `<svg><text>` (`isSvg && el.tagName.toLowerCase() !== "text"` at line `1251`) using `getBoundingClientRect()` (line `1257`), `cs.fill` contrast (line `1326`), and pixel-ink `boxPairs` overlap (lines `1361-1374, 1848-1859`). Line `2183` also uses `t.getBBox()` on plan-chart text.
   - The actual blind spot in `P9 grid` is that line `1251` skips **non-`<text>`** SVG geometry (`<path>`, `<circle>`, `<rect>`), leaving text-vs-vessel-rim, text-vs-pipe, pipe-vs-pipe crossings, `<path>` outside `viewBox`, and degree-0 parts unchecked (and `.pv-canvas { overflow-x: auto }` at `heatpump-optimizer-card.js:8900` allows horizontal scrolling instead of clipping).

2. **Cause #4 misstates PR #4359 round 1 and commit `f44e331146` (RCA §1 line 17).**
   - The cited SHA `d43d40bf04` is absent locally and absent from PR #4359's commits/reviews; round 1's `carry-missing: own-group` block comment was posted at `b22b0a739556f4d0d85a56662601e3708ebcffcc`.
   - The quoted sentence in round 1 stated: *"P1's vocabulary lands the diverter's A leg at the buffer's top port, not a T on the mid-port pipe, and the exchanger return at the heat-pump inlet, not the bottom pipe's T, **as the owner's reference plant has them**; the view draws the vocabulary."*
   - Commit `f44e331146` (`tests/features_surface.py:6569-6592`, `tests/card.mjs:16773-16778`) then actively **pinned** `("supply", "a", "heat_pump.out", "buffer_tank.top")` and `("return", "b", "dhw_tank.coil_out", "heat_pump.in")` under the statement *"The plant vocabulary already lands both as the owner's reference plant has them; no check pinned it."*
   - The RCA claim that PR #4359 noted Part 1 placed them *"differently from the reference plant"* contradicts both round 1 and `f44e331146`. Cause #4 must be re-verified against the reference plant and state clearly whether PR #4359's own assumption was inverted or whether the sentence was misread.

3. **`RELEASE_NOTES.md` count `82` cannot be re-derived (RCA §3 line 37, §4 line 42).**
   - `rg -n -i 'card|svg|layout|overlap|clip|visual' RELEASE_NOTES.md | wc -l` returns **25** lines at `8178ae9f36` / `HEAD`, not **82**, and several of those 25 lines are feature additions, docs updates, or screenshot refreshes (e.g., lines `15, 191, 248, 452, 724, 728, 768`), not fixes.
   - Re-derive and cite the exact command/criteria for the class-frequency count (or explicitly label `P(recurrence) = 0.5 / release cycle` as an estimate without the `82` figure).

## Findings (repair in the same update)

- Note: citation-accuracy: `custom_components/heatpump_optimizer/process_plant.py:203` is off by 1; `b.part("pump_dhw", ...)` is on line **204** (`203` is `wood_coil=p.dhw_coil_active,`). The underlying defect (degree-0 `pump_dhw`) **is** reproduced live: `topology.describe_setup` on `two tank + tanks joined, inlet buffer_bottom, wood coil` returns zero pipes touching `pump_dhw`.
- Note: citation-accuracy: `processLabelBoxes()` is defined in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:18354`, not `tests/card.mjs`. `tests/card.mjs:16634-16638` checks `g.labels` against pipe polylines (not vessel paths) and `:16844` inspects source text statically.
- Note: citation-accuracy: `processGeometry()` starts at `heatpump-optimizer-card.js:18194`; `g.next++ % g.n` and `b.next++ % b.n` are at lines `18245` and `18248` (outside the cited `18253-18292`). Also, `cold` (`line 18262`) is **not** rendered as an open junction dot: `geom.junctions` excludes `cold`, line `18598` only draws circles for `Object.values(geom.junctions)`, and `cold` renders only the `cold in` `<text>` caption at `lines 18629-18630`.
- Note: process-state: `defect-root-cause.md:47` and `root-cause.md:27` require **exactly one** state `(a)`–`(d)` per process failure; §2 names both `Primary state: (c)` and `Secondary state: (a)`. Split into two distinct failure rows (one `(c)`, one `(a)`) or pick one state per failure.
- Note: cost-test: §4 omits **induced work** required by `defect-root-cause.md:77-81` (e.g., stale screenshot/manifest drift on open branches, review-loop bounces, false positives from crossing thresholds; or reference to the loop study's rates while `loop_ledger.py` reads `unread`).
- Note: countermeasure-links: §5 names `R12-OWNER-PROCESS-FLOW-OVERHAUL`, `ADR-R12-037`, and a separate policy PR, none of which exist yet in the repository, GitHub issues, or PRs; no `dev/audit/config/bugclasses.json` `rca` entry or defect issue `Root cause` section is linked (`defect-root-cause.md:122-126`). Also note `root-cause.md` §5's rung justification is absent for the proposed new review-gate refusal in `design-review.md` / `fix-review.md`.
- Note: unverifiable-refs: `f60a68b943`, `62e1ec565f`, `6c32610cd8`, and `547adbd131` are not present locally or on matching `origin` branch refs (`f60a68b943` and `62e1ec56` are cross-referenced in PR #4359's body text). Mark deleted/pruned refs as historical quotes if no longer reachable on `origin`.

## Verified accurate

- Head & base: `ff8def40003501d925856f419514502306c5b891` based on `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`VERSION` = `11.0.0`).
- Diff scope & hygiene: only `dev/audit/rca/r11-process-flow-shipped-defect.md` (+62 -0); `dev/audit/` is on `tests/closure.py:370`'s `INERT` list; `VERSION`, `manifest.json`, and `RELEASE_NOTES.md` untouched three-dot; `git merge-tree --write-tree origin/main HEAD` exits 0; `dev/governance/roles/` diff vs `origin/main` is empty.
- PR body: `node tools/policy/policy_lint.mjs --pr-body` passes with `0 error(s)`; `## Head` matches `ff8def40003501d925856f419514502306c5b891`.
- Technical causes 1, 2 (routing), 3 (`pump_dhw`), 5 (synthetic label boxes + 6-tile KPI strip): verified at `heatpump-optimizer-card.js:8904-8908, 17751, 17803, 17863-17873, 18245-18292, 18354, 18507-18510, 18591, 18678-18715` and reproduced in Python via `topology.describe_setup` (zero pipes touching `pump_dhw`).
- PR #4359 round-3 metrics (`842` surface checks, `954` plant cells, `ALL CARD CHECKS PASSED`, `49` claimed card drifts, `production_delta_files=0`), `docs/img/card/card-plan-chart.png`, and `tests/card.mjs:1402-1589` match the tree and review record.
- CI (`check-runs` API at `ff8def40003501d925856f419514502306c5b891`): every required check in `merge_train.py owed-reds` is `success` (`gate`, `pr-contract`, `budget-raise-gate`, `arch-score`, `codeql`, `governance/*`, `hassfest`, `validate-hacs`, `tests / briefs`, `browser`, `closure-scope`, `closures`, `coverage`, `coverage-ratchet`, `fast (3.14, 1/2 & 2/2)`, `mutation`, `typing`, `arch-instrument`, `graders-head-copy`, `lane-proofs`). Only non-owed `tests / nightly-status` failed (exempt per `defect-root-cause.md:141-146`).
- Privacy & opinions (`CLAUDE.md`): clean (zero host filesystem paths, zero personal opinions, zero install-specific entity IDs or constants).

## Round

Round 1 (full review). Evidence under `evidence/`: `diff_and_merge.txt`, `ci_checks.txt`, `card_browser_svg_audit.txt`, `pr4359_and_code_audit.txt`, `release_notes_and_refs.txt`.

RESULT head=ff8def40003501d925856f419514502306c5b891
RESULT verdict=blocked
RESULT round=1
RESULT blocking_findings=3
RESULT privacy_clean=true
