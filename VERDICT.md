Fix review: merge bb5da5ee4cf913b8f3c039fc1d11ff7a5bd1c4f6

## Summary

Round 2 independent fix-review of PR #4797 (`audit: record Process Flow v11.0.0 shipped-defect RCA`) at `bb5da5ee4cf913b8f3c039fc1d11ff7a5bd1c4f6` (delta from Round 1 head `ff8def40003501d925856f419514502306c5b891`, base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`).

All 3 blocking findings and all 7 notes from `origin/probe/rev-4797-f5891e89:VERDICT.md` (`741b7fa5876fb78405ae9830e99a40cd9dfc656f`; dispatch summary mentioned 6 notes, while the verdict file contains 7 `Note:` lines) are cleanly resolved in `dev/audit/rca/r11-process-flow-shipped-defect.md`. The PR touches only that inert RCA document (`+77 -0`, no `custom_components/` delta, no production risk).

## Notes (non-blocking)

- Note: citation-accuracy: `dev/audit/rca/r11-process-flow-shipped-defect.md:49` attributes `0.3–0.5 offspring per small patch` to `wave-r11-groups.json` `L8`; in `dev/programme/rosters/wave-r11-groups.json`, `offspring 0.3 to 0.5` is in `L5` (line `4576`), while `2.9 follow-up items` is in `L4` (line `4575`) and `L8` (line `4578`).
- Note: citation-accuracy: `dev/audit/rca/r11-process-flow-shipped-defect.md:13` calls `:18250-18292` "the segment loop"; lines `18250-18257` are the `jpos` junction loop, lines `18269-18290` are the `paths` segment loop, and lines `18291-18292` are `crossings` and the return object.
- Note: countermeasure-links: line `6` cites valid ancestor SHAs on open companion PRs `#4798` (`a39da34c30`, current head `e28b419a26`) and `#4799` (`34bc452711`, current head `95c609277f`), both updated after the RCA commit; line `68`'s `0 of the last 20 non-UI healthy heads affected` omits an enumerator command.
- Note: ci-pending: at review time (`2026-12-21T19:00Z`), CI run `50871320184` (`pull_request`) had 24 jobs `success` and 2 still `in_progress` (`governance / instrument-self-tests`, `tests / closures`), so its `gate` and `pr-contract` had not yet reported; run `50871319560` (`edited`) exited `gate` with `FAIL run(s) [50871320184] at this head are still being judged; their gate decides`, and `tests / nightly-status` failed (exempt non-owed check per `defect-root-cause.md:141-146`). Confirm run `50871320184`'s `gate` and `pr-contract` are green before merging.

## Round 1 blocking findings (3/3 resolved)

1. **`tests/card_browser.mjs:419, 804, 1142` citations and SVG-skip claim — RESOLVED.**
   - RCA §2 line `35` now cites `tests/card_browser.mjs:438` (`hpoContrastKit`), `:847` (`blockerHide`), and `:1185` (`pageStructure`) and correctly explains each checks HTML CSS-`color` contrast, boxless HTML text, and HTML tag/class structure hashes (`docs/img/card/pages.json`).
   - Correctly documents `P9 grid` (`:1247-1275, 1326, 1346-1374, 1805-1879`), inclusion of `process_owner` and `process_no_buffer` (`:308-318`), `<svg><text>` inspection (`:1257` `getBoundingClientRect()`, `:1326` `cs.fill` contrast, `:1361-1374, 1848-1859` pixel-ink `boxPairs`, `:2183` `t.getBBox()`), and the actual blind spot at `:1251` (`if (isSvg && el.tagName.toLowerCase() !== "text") continue;`), plus `.pv-canvas { overflow-x: auto; }` at `heatpump-optimizer-card.js:8900`.
   - RCA §3 line `43` matches the `:1251` blind spot and contrasts the Plan chart guards (`tests/card.mjs:1402-1589`, `docs/img/card/card-plan-chart.png`).

2. **Cause #4 misstates PR #4359 round 1 and commit `f44e331146` — RESOLVED.**
   - Absent SHA `d43d40bf04` removed and replaced with `b22b0a739556f4d0d85a56662601e3708ebcffcc` (verified commit object and PR #4359 comment `7889294683` posted `2026-12-20T15:23:37Z` by `hpo-approver[bot]`).
   - Round 1 `## Group carries` quote and commit `f44e331146` message quote match verbatim (`f44e331146` touches only `tests/card.mjs` and `tests/features_surface.py`).
   - Verified `tests/features_surface.py:6574-6598` (`_pv_charge_legs`) and `tests/card.mjs:16773-16778` (bullets 4 and 5), plus live `plant_cells.cells()` (`total=954`, `diverter=731`, `two_tank_diverter=82`) and live `topology.describe_setup` on `joining_pipe` (`('supply', 'a', 'heat_pump.out', 'buffer_tank.top')`, `('return', 'b', 'dhw_tank.coil_out', 'heat_pump.in')`).
   - Verified `processCouple()` (`heatpump-optimizer-card.js:17906-17915`) re-routes only `buffer_tank.bottom -> heat_pump.in` via `j_inlet`, leaving `dhw_tank.coil_out -> heat_pump.in` direct. The earlier draft misread is explicitly disclosed.

3. **`RELEASE_NOTES.md` count `82` cannot be re-derived — RESOLVED.**
   - Replaced with `25` and the exact command `rg -n -i 'card|svg|layout|overlap|clip|visual' RELEASE_NOTES.md | wc -l`, re-derived identically at `8178ae9f36` / `HEAD`.
   - Sample non-defect-fix lines (`15, 191, 248, 452, 724, 728, 768`) verified.
   - `P(recurrence) = 0.5 / release cycle` is explicitly labeled `(explicit estimate)`.

## Round 1 notes (7/7 resolved)

1. **`citation-accuracy` (`process_plant.py:203` → `:204`) — RESOLVED.** Line `15` cites `:204` (`b.part("pump_dhw", ...)` verified); live `topology.describe_setup` confirms `pump_dhw_touching=[]`.
2. **`citation-accuracy` (`processLabelBoxes()` file/lines) — RESOLVED.** Line `19` cites `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:18354` (`charW`/`capW` at `:18367, 18369`), `tests/card.mjs:16634-16638` (`g.labels` vs `g.paths`), and `:16844-16854` (static source inspection).
3. **`citation-accuracy` (`processGeometry()` start, `take`/`lane`, `cold` dot) — RESOLVED.** Line `13` cites `:18194`, `g.next++ % g.n` (`:18245`), `b.next++ % b.n` (`:18248`), `endOf("cold")` (`:18262`), `geom.junctions` excluding `cold` (`:18250-18257`), `:18598` `<circle class="pv-junction">` only for `Object.values(geom.junctions)`, and `cold in` `<text class="pv-cap">` at `:18629-18630` (minor range wording noted above).
4. **`process-state` (single state `(a)`–`(d)` per failure) — RESOLVED.** §2 splits into Failure 1 (`(c)`) and Failure 2 (`(a)`), one state per failure.
5. **`cost-test` (induced work) — RESOLVED.** §4 prices induced work (`~2–4 h` defect + `0.05 h` crossing-threshold tuning + `0.05 h` screenshot capture/refresh → `0.30 h / cycle` vs `10–15 h / cycle`, ~33–50× payback). `loop_ledger.py --repo <wt>` confirmed `week 2026-W52` prints `loop unread (1 of 1 owing groups unrecorded: R11-RCA-SELFTEST-TABLE-DRIFT)` (minor L5/L8 attribution noted above).
6. **`countermeasure-links` (companion PRs, `bugclasses.json`, issue link, rung justification) — RESOLVED.** Line `6` links PR `#4798` (`design-review.md` step 4, `fix-review.md` step 17 verified in PR `#4798` diff) and PR `#4799`, explicitly notes `R12-OWNER-PROCESS-FLOW-OVERHAUL` / `ADR-R12-037` are not yet created, and states `dev/audit/config/bugclasses.json` and GitHub issues carry no `rca` / `Root cause` entry yet. §5 item 2 provides `root-cause.md` §5 rung justification (Delete, Self-repair, Narrow, New refusal).
7. **`unverifiable-refs` (`f60a68b943`, `62e1ec565f`, `6c32610cd8`, `547adbd131`) — RESOLVED.** All four are confirmed absent from git objects and are explicitly labeled historical refs quoted from PR `#4331`/`#4359` bodies and pruned from `origin`.

## Hygiene, diff, and checks

- Diff scope: `dev/audit/rca/r11-process-flow-shipped-defect.md` (`+77 -0`) only; `dev/audit/` is on `tests/closure.py:370`'s `INERT` list.
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md`: untouched three-dot.
- `dev/governance/roles/` diff vs `origin/main`: empty.
- `git merge-tree --write-tree origin/main HEAD`: tree `2a8ae3a89fd2a78076a999b9e6b581b757baf032` (exit `0`, clean).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `node tools/policy/policy_lint.mjs --pr-body`: `PR-BODY: 0 error(s)`; `## Head` matches `bb5da5ee4cf913b8f3c039fc1d11ff7a5bd1c4f6`.
- Privacy and opinions: clean (zero host filesystem paths, zero tool/attribution trailers, zero personal opinions).

## Round

Round 2 (delta fix-review). Evidence under `evidence/`: `diff_and_merge.txt`, `card_browser_svg_audit.txt`, `pr4359_and_code_audit.txt`, `release_notes_and_refs.txt`, `ci_checks.txt`.

RESULT head=bb5da5ee4cf913b8f3c039fc1d11ff7a5bd1c4f6
RESULT verdict=merge
RESULT round=2
RESULT blocking_findings=0
RESULT privacy_clean=true
