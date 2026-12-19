# A01 — D5 step 1 (reader paths, criterion S1), seat D5-s1

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Harnesses run from $WT root with PYTHONPATH=tests/hastub;
perturbations run in a private detached worktree ($OUT/A01/pt), each reverted after its reading.

## Coverage
- enumerator: `python3 tools/audit/text_ledger.py outline --seat D5-s1 --repo /home/user/heatpump_optimizer --ref 20d2f3a9...` -> 10 `document` rows
  (README.md, docs/{CONTRIBUTING,architecture,automations,configuration,dashboard-card,ecl110,heat-curve,how-it-works,setup}.md).
- universe = 3 readers x 10 documents = 30 cells; examined = 30; not_reached = 0. Rows in $OUT/A01/cells.tsv (no ledger.tsv: this seat's work is reader cells).
- The 7 docs/img/* scripts in the seat's cells (make_card_figures.mjs, make_card_weekly_figure.mjs, make_model_figures.py,
  make_readme_figures.py, render.mjs, render_mermaid.mjs, render_first_screen.mjs) print no outline rows: 0 M1 items.
- Verdicts: reached 13, dead-end 4, n/a 13.
  - new user (HACS -> first plan): reached in README, setup, configuration, dashboard-card; 0 dead ends; 3 gaps (A01-1, A01-2, A01-6).
  - feature config (two-tank, ECL110, capacity tariff): 3 dead ends — configuration.md (two-tank), heat-curve.md (ECL110), how-it-works.md (capacity tariff).
  - developer (running the tests): 1 dead end — CONTRIBUTING.md; README.md and architecture.md route to tests/README.md.

## Findings: 6 (all S1, low, hygiene), one per owning file
| id | file | baseline -> perturbed |
|---|---|---|
| A01-1 | docs/setup.md | finish menu said to have 3 answers vs 4 rendered: doc_count_contradictions 3 -> 2 |
| A01-2 | docs/configuration.md | fields placed on screens that do not render them (weekend/holiday on setup Temperature, COP loss on setup Thermal, two-zone switch sent to Thermal model (expert), wood probes hidden behind an unmentioned Wood furnace gate): misplaced_fields_total 8 -> 7 (two separate one-line edits) |
| A01-3 | docs/heat-curve.md | 5 of 14 Heat curve control fields named only by key, no link to configuration.md: ui_label_absent 5 -> 4 |
| A01-4 | docs/how-it-works.md | capacity tariff: "baseline load entity" (no such field) and 90/120-min windows (not offered): capacity_reader_dead_ends 3 -> 2 |
| A01-5 | docs/CONTRIBUTING.md | no test command and no link to one: contributing_dead_end 1 -> 0 |
| A01-6 | README.md | HACS custom-repository step lacks URL and category: custom_repo_facts_missing 2 -> 0 |

## Non-findings (checks that held)
- Every bold `A -> B -> C` menu path in the 10 docs resolves to strings.json config/options labels, except HA-core paths (Settings, Dashboards, Developer Tools) (inline script over all 10 docs: 9 non-matches, all HA core or prose).
- configuration.md's 391 page-table rows were matched against strings.json page labels: once parentheses and backticked keys are stripped, only 6 fail to match (2 weekend/holiday, 1 COP loss, 3 descriptive meta rows). Grid peak tariff and Heat curve control rows: 0 mismatches.
- Five navigation sentences checked against the registry page (setup_screens.py): 4 land on the right page.
- Card picker name 'Heat Pump Optimizer Card' = window.customCards name (www/heatpump-optimizer-card.js:20341).
- ecl110.md's 3 anchors resolve to heat-curve.md headings 57, 166, 246.
- Same-doc anchor references: forward/back/unresolved — README 8/2/0, configuration 40/7/0 (the `#scenario-savings-1` link at line 64 resolves through GitHub's -1 de-duplication to line 1608), setup 13/0/0, heat-curve 5/0/0, dashboard-card 2/3/0; others 0. These are recorded as numbers, not findings.
- Developer command run: `export PYTHONPATH=tests/hastub; python tests/features.py` (tests/README.md:343-346) from a baseline worktree. It ended rc=0 and printed "ALL 6488 FEATURE CHECKS PASSED" after 36m55s wall time (24m14s user). The tracebacks in the log are injected-failure checks. load1 was 5-34 on 4 cores, so the timing is provisional. A first attempt was cut by my own 600 s timeout.

## Leads (outside the 10 documents; no finding)
- tests/README.md:4-5 (developer path's target) lists the deps numpy, scipy, voluptuous, aiohttp and pyyaml, but tests/features.py:7269 imports threadpoolctl unguarded and :7322 calls it at module level. Executed with threadpoolctl blocked: `ModuleNotFoundError`, so features.py aborts in an environment holding only the listed deps (production optimizer.py imports fine without it, `_blas_threads=None`). Owner: tests/README.md.

## for D6 (factual sentence checks met on the paths)
- README.md:584 "All 84 entities appear" against the section counts (62 sensors, 6 binary, 7 buttons, switches/climate/datetime, "seven more" conditional).
- docs/heat-curve.md:107 "All eleven settings ... the eight below, and the three of the offset entity": the page registry has 14 fields, 3 of them gated on kind persistent.
- docs/heat-curve.md:134-137 "on an install whose topics were configured at setup they are enabled" vs :108-110 "They are not asked during initial setup".
- README.md:362-366 "The Marketplace replaces HACS in Home Assistant itself from 2026.11" (external fact).
- docs/configuration.md:9 and :343, and docs/setup.md:322: "29 options pages".
- docs/setup.md:170: the menu picture's alt text lists three entries.
- README.md:186-187: "its own requires-python is >=3.13.2".

## Exposure
Read in full or in part: README.md and the 9 docs/*.md files above; tests/README.md (lines 1-25 and 336-356); the D5 brief, D5-criteria and COMMON.md; parts of config_flow.py, const.py, grid_fee.py, sensor.py, assistant_flow.py, settings_index.py and tests/assistant.py (for FakeHass usage). Code comments citing ids (#1685, R10-HOTFIX-STRESS-MEM-PEAK, #1260) were seen as context. A grep for an ECL110 topic value hit dev/audit/rounds/round11/D12* outputs (test topic values only), which were not used.
