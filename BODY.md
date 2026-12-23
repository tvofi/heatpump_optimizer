card: Process view part 3 — vessels to scale, an unwatched circulation pump runs, one visual language

R12-OWNER-PROCESS-FLOW-OVERHAUL, part 3 of 3, after #4821 and #4828. tvofi's review of v11.0.3 and the visual design pass of 2026-12-23, against `design/r12-owner-process-flow-overhaul-r3` at 5c0b8f785f46.

**1. Vessels at one scale.** Each tank part of `setup_topology.plant` publishes `volume_l`, the litres the model runs it at (a combi store its potable volume, an absent buffer none). The card draws every buffer, wood and hot-water tank as the same cylinder, whose width squared times height is proportional to the litres. 200 L to 1000 L is true to scale; outside it the drawing stops at a smallest and a largest readable size. Two 750 L tanks draw equal, and each tank prints its litres; an external hot-water station holds none, so it draws smallest without a figure. A tank's size depends on its own volume only, so no other part of the plant resizes it.

**2. An unwatched house circulation pump runs.** With no pump entity and no house flow meter the pump is taken as always on: running symbol, moving flow, `assumed` label. A pump with an entity, or a metered loop, keeps its reading; an assigned entity or meter that reads nothing now is judged by the supply temperature as before. The heat pump gets no flow or heat output from this assumption: unread, it stays at rest and its tile reads "—".

**3. The BETA badge stays.** The docs keep it and drop the notice that a redesign is scheduled.

**Also fixed on the way.** The Stored tile never counted the wood tank: the card read its volume from `topo.wood_tank`, a key the payload does not have. It now reads the part's own `volume_l`. On main the matrix run is red in this environment ("Upper floor" over its temperature on the two-zone rows); it is green here.

## Merge with wave 1

This head merges wave 1 (#4853 at 27de281a295b) into d256b6c3e7f5. Two files conflicted.

- `topology.py`: wave 1 reads the wood tank's litres through `EntryConfig`; this change had its own reader, `wood_tank_volume_l`. Both the setup topology and the plant description now read `EntryConfig.wood_tank_volume`. The helper is deleted, and its row in the mutation ledger with it. An unset or 0 volume is still the default.
- `tests/golden/claimed_drift.txt`: the claims are this change's own two fixtures. Wave 1's claims are not carried. Wave 1 had suspended the may-drift entry of `direct_flow_carnot` in favour of its own claim, so that entry is restored verbatim.

## Repair after the visual review

`probe/vis-4867` at ef7b1553f57d returned six blocking and eight other findings on 5f34c4dd35ed. Before and after pictures: `evidence/r12-4867-vis`.

| finding | now | check |
|---|---|---|
| 1 cooling drawn as heating | the heat pump's status is "cooling", the Cooling box is marked running, the tile is "Cooling output". The words that mean cooling are `pump_mode.py`'s own, published on the heat pump part as `cooling_modes` where a mode entity is set. A mode that is unread or unknown is never called cooling. A meter that counts cooling as negative shows its size | `tests/card.mjs` "process view cooling" (6 checks) |
| 2 `process.label_set` | the word in six languages | "process view words" |
| 3 "to taps" cut | the drawing's width follows the localized labels | "process view width"; browser "every rendered SVG shape and text lies within viewBox" |
| 4 silent sensor called not configured | "no reading" for an assigned sensor, "not configured" for an empty slot; Stored and COP stay | "process view silent sensors" |
| 5 the heat pump's figure | the tile's heat figure, one function for both; electricity is a second line, "electric 2.1 kW" | "process view heat pump" |
| 6 negative COP | none calculated unless the heat is positive, nor while cooling; the tile says why | "process view COP" |
| 7 alerts on the pump's name | the name starts at the pump, right of every tank and alert; the charging pump's name has 4 more units | browser "zero overlapping SVG text labels" |
| 8 scroll hint | above the drawing, only while it scrolls | browser "the scroll hint stands above the drawing exactly when the drawing scrolls" |
| 9 tile text | the caption takes its own line | browser "every tile holds its words" |
| 10 faint standing pipes | opacity stays 0.45; a thin outline in the equipment colour | "a standing pipe has a thin outline" |
| 11 unread tap pipe blue | grey; only the cold mains is blue without a sensor | "only the cold mains is blue" |
| 12 gauge | the mean of the two sensors | "the gauge shows the mean" |
| 13 scale limits | the legend and the guide name 200 and 1000 L | "the legend says between which volumes" |
| 14 long names, fault values | the room source's name grows away from the house wall; from 100 up a figure has no decimal, and a long one is set smaller | browser "no label crosses the outline" on M27 S14 |

Found by the new edge check and fixed with them: on a plant with no wood tank the valve's mode ran off the left edge, and the "no buffer configured" header was narrower than its Swedish and Finnish text.

The render matrix gains M26 (cooling, the same readings heating, heat pump switched off, silent sensors, defrost with a signed meter, all alerts) and M27 (silent sensors, fault values), and draws the plants with a circulation pump in all six languages at three widths. The template's columns stay within 1120 units; a localized label may take the drawing to 1180.

The visual review's notes (the mixing valve's name, the wording of "tee dot", the series source's picture) are not repaired here.

## Repair after the review at 839de51dda98

`probe/pre-4867-839de51d-local` blocked on two points; both are repaired here.

| finding | now | check |
|---|---|---|
| the COP tile said "no heat right now" or "idle" beside a positive Heat output | "no heat right now" only beside a heat figure at or below zero; "idle" only where no positive heat is shown. Where neither is true, the tile is left out, as before the repair of the visual review | `tests/card.mjs` "process view COP: over 720 states" |
| `!dhw` in `processRunState`'s cooling had no check | hot water made in a cooling mode is drawn as heating, the Cooling box at rest | "process view cooling: hot-water charging in a cooling mode" |
| the signed-meter term in `processRunState` and `Math.abs(meterQ)` in `processFlows` had no check | a signed meter alone runs the pump, and its flow is `calculated` from the meter's size | "process view cooling: a signed meter as the only reading" |

Leaving the tile out was taken over a new caption: a COP sensor at 0 beside heat has no known cause, so any stated reason would be a guess, and the tile was absent there before.

The visual review's six blocking findings (`probe/vis-4867`) were rendered again at this head and read from the pictures. All six are closed:

1. Cooling: "Cooling output 7.4 kW", status "cooling", the Cooling box "running". The same readings heating draw "Heat output" and an unmarked box.
2. Heat pump switched off: the strip reads "set"; no program key in any picture read.
3. "to taps": whole in German, Finnish, Norwegian, Swedish and Danish.
4. Silent sensors: Heat output, COP, Stored and Hot water read "no reading".
5. No heat meter: 7.6 kW on the heat pump and on the tile, with "electric 2.1 kW" named.
6. Defrost at -3.2 kW: no COP figure, "no heat right now", and "Defrost" stays.

## Visual design pass

What weakened the merged view, from its renders: a 430 px height cap shrank 12 px text to about 9 px beside empty sides; dashes on double-width grey casing hid the direction arrows; the straight blend of the two ramp tokens turned 30 and 48 °C into the same brown; a supply pipe with no sensor was painted hot; reading chips were narrower than their text; green marked parts with no state; the phone spent six full-width rows on figures.

Two directions were rendered on the same three setups (`candidates.jpg`: separate tanks with wood, combi tank, no hot water):

- *Filled vessels*: tanks at full ramp colour with a chip behind each reading, the straight blend.
- *Instrument* (built): neutral vessels with a light tint, a full-strength gauge column, readings directly on the tint.

Instrument was chosen because readings need no chip and reach 4.5:1 on every tint, 35 and 58 °C are distinguishable by colour in one tank, the gauge shows temperature at a glance, and colour is left to temperature and state.

Applied everywhere: one 1.5 px equipment line, pipes 4 and 3 px, arrowheads that stay legible with motion off, standing pipes with a thin outline, pipes that leave a tank clear of its wall and title, framed rooms, valve bodies that meet their pipes, a ring at each open service end, neutral grey where no sensor gives a temperature, blue for the cold mains, two figures per row on a phone. The ramp keeps both tokens as its ends and runs between them through violet and rose at even lightness; the legend is painted by the same function. Four render-and-correct rounds, plus two independent read-throughs of the renders, removed the remaining label and pipe contacts; a pipe that ran along the heat pump's top edge and one along a room wall were re-routed.

| fixed requirement | shown by |
|---|---|
| colours, sizes and fonts from the tokens, both themes | `tests/card.mjs` "control (4): the view's CSS paints only --hpo tokens"; `sheet_dark_1280.jpg` |
| 8 px grid, orthogonal 3 to 4 px cased pipes, elbows, tee dots, bridges | "topology invariants", "crossing bounds"; browser check "every rendered SVG shape" |
| warm ramp and its legend | "ramp: its ends are the two tokens", "the legend's stops are the ramp's own colours", "11 ramp samples per theme reach 3:1" |
| `pv-flow` the only animation, still under reduced motion, chevrons static | "control (4)" keyframes and animation arms |
| hydraulics, topology, mass balance unchanged | "mass balance" (residual under 1e-9), "C1 ... draws exactly layout_edges", "(a) hydraulics bullets 1-9" |
| readings, KPI strip, balance strip, provenance present | "KPI" checks, "null control: ... zero measured labels" |
| colour never the only carrier | running pump: filled triangle, dashes and arrowheads asserted in "circulation pump" |
| text contrast AA | "readings reach 4.5:1 on every temperature's tint in both themes" |
| no horizontal scroll at desktop; legible minimum width with a scroll hint below 900 px, as the design sets | browser checks "zero horizontal scroll" and "effective font >= 9 px" |
| BETA badge | "Process tab carries the BETA badge" |

Left out because a fixed requirement would have to change: a phone drawing that fits 375 px without its canvas scrolling (it needs a second layout; the design fixes the 840 and 570 px minimum widths), and a graphical sensor-quality mark on each pipe (provenance stays in the strip).

Evidence, synthetic data only, in `dev/audit/rounds/round12/process-flow-p3/`, written by `HPO_PROCESS_MATRIX_OUT=<dir> node tests/card_browser.mjs` or composed from its renders:

- `sheet_<theme>_<width>.jpg`: every matrix row and state at 1280 and 375 px, both themes, as this repair draws them; `manifest.json` holds each render's measurements
The four below are from the design pass, before this repair:

- `before-after_<theme>_<width>.jpg`: main (top) and this change (bottom) on M14 separate tanks with wood, M23 combi tank, M05 no hot water
- `candidates.jpg`: filled vessels (top), instrument (bottom)
- `volume-and-unwatched-pump.jpg`: M25, two 750 L tanks, the circulation pump metered (left) and unwatched (right)
- `phone-scrolled_dark_375.jpg`: the right half of the phone drawing

## Behaviour per setup

| setup | vessels | circulation pump | cell |
|---|---|---|---|
| no hot water | buffer to scale; no hot-water tank | as above | M05, M17 |
| no buffer | dashed header, no size, no litres | flow turns through the header when the heat pump rests | M01, M06, M16 |
| buffer too small, or no valve to store with | to scale from its smallest size; the note moved from the vessel to the line under the drawing | as above | M02, M03 |
| one zone / several zones | unchanged by zones | one room / flow split by the plant's share | M07 / M08 |
| combi tank, each type | store at its volume, potable part at its own (30 L stops at the smallest size; an external station has 0 L) | as above | M04, M10, M11a-c, M23 |
| separate tanks | buffer, wood and hot water on the one scale | as above | M12 to M19, M25 |
| hybrid | as its base plant | as above | M18, M24 |

## Head

`4e2da14c11c1deb78d308177fcda84e8c9796d5e`, merge base with wave 1 27de281a295b; `origin/main` was d92805c868dc on 2026-12-23. It contains wave 1, so it is to land after #4853. Sections below that name an earlier head describe that head.

`d256b6c3e7f5adc89dab4e02d114703cee8fd8e4`, on top of the pull request's head `839de51dda98db4e11e1cb7cbe9beda43af40586`; merge base 733cc7fc7f6e; it merges cleanly into `origin/main` ed93672c0413 (2026-12-23). The delta is `processCopTile` in the card and the checks in `tests/card.mjs`.

`839de51dda98db4e11e1cb7cbe9beda43af40586` merges the authored code head `284be88bb070632ff9fb7bda60d5223d7df5bde9`.

`086b7c3809b52553d54aee274b33e07ac3f45c23` merges the authored code head `284be88bb070632ff9fb7bda60d5223d7df5bde9`.

`492320ad87f3d92c93094db6df3f9934d0a8cdf1` merges the authored code head `284be88bb070632ff9fb7bda60d5223d7df5bde9`.

`ea1c5325e21dffadca1f80ff5b648130a806c64d` merges the authored code head `057b0fd6a53688c96a60a1800c699d9a79a4ef33`.

`057b0fd6a53688c96a60a1800c699d9a79a4ef33`, on top of the pull request's head 5f34c4dd35ed13869f174331deaf0b61a053b0e5; merge base 733cc7fc7f6e; it merges cleanly into `origin/main` 7669b3f807d3 (2026-12-23).

The earlier heads of this pull request:

`5f34c4dd35ed13869f174331deaf0b61a053b0e5` merges the authored code head `83bf30c57e204a5e1653c0688d947b8b819154ea`.

`83bf30c57e204a5e1653c0688d947b8b819154ea` merges the live head `12e21b07315ec43575657757caa93843953971c9` (commits by the pins or closures bot) into `bf2e4879580030fa27420c5bf447e62b8545a1ef`, then origin/main. The pins are re-checked by the stand-in's mutation step at this head; here only the ledger's structure was checked (rows parse, killer files exist, one row per site). Closure recordings, where they conflicted, keep the bot's. `closure.py no-copies` passes.

bf2e48795800 spells the template-hole matcher in tests/card.mjs lazily (same strings), so it is no longer an UNREGISTERED second copy of a harness grammar: agreement.mjs reads unregistered=0; tests/card.mjs passes, and fails on 'process view CSS: every rule closes once' with a stray '};' planted.

`422c3863e6941a87f9a35f1bb59502daa0dfbf77` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

2badb6cbf1efaf2c203a96a27e3b3e665fc4d340, on origin/main 7aaeca63f4.

## Mutation proof

This merge, `tools/audit/seat/mutant_run.py --probe --diff 27de281a295b...HEAD` with `tests/features_surface.py`:

- PROOF process_plant.py:162 LINE_REVERT, killed (the wood tank's `volume_l`)

The line numbers below are those of the heads they were measured on.

The repair after the review at 839de51dda98. Each mutant was applied alone to the card and the process view block of `tests/card.mjs` run on it; the unmutated control is 74 of 74.

- the card as it was at 839de51dda98: "process view COP: over 720 states" red, the other 73 pass
- `out.kw !== null` dropped, so an unknown heat figure reads "no heat right now": the same check red
- the positive-heat arm (`heat !== null`) dropped: the same check red
- `&& !dhw` dropped: "hot-water charging in a cooling mode" red
- the `(heat || 0) < 0` term dropped: "a signed meter as the only reading" red
- `Math.abs(meterQ)` dropped: "a signed meter as the only reading" red
- PROOF process_plant.py:177 LINE_REVERT, killed by `tests/features_surface.py` (a line of the earlier heads, not named here before)

This repair. The new `tests/card.mjs` checks were run on 5f34c4dd35ed's card before the fix: 16 red. The new browser checks for findings 3, 8, 9 and 14 were red on it too. Each card mutant below was applied alone to the card at bb94bb1ba364, which differs from this head's in nine lines (a shared segment lookup, the hint's lookup, the tile's rounding); the unmutated control passes.

- the mode never read: five "process view cooling" checks red
- a silent slot taken as empty: "process view silent sensors" red
- the tap label's width dropped from the drawing's: "process view width" red
- the cabinet given the electric figure: "process view heat pump" red
- a COP from any heat: "process view COP" red
- the gauge from the top sensor: "the gauge shows the mean" red
- the Danish "set" removed: "process view words" red
- the valve's mode given no room: "process view width" red

`tools/audit/seat/mutant_run.py --probe` with `tests/features_surface.py`:

- PROOF process_plant.py:21 LINE_REVERT, killed
- PROOF process_plant.py:166 STMT_DEL, process_plant.py:167 CALL_DEL, pump_mode.py:227 RETURN_DEL, killed


Before this repair, each mutant applied alone to the head; the unmutated control passes.

- `const w = Math.min(V.max, ...cbrt...)` made independent of the volume: killed by "a 750 L wood tank and a 750 L buffer tank draw at equal size; 500 L and 300 L do not"
- upper bound removed, lower bound removed: killed by "process view C1"
- the unwatched-pump rule removed; the unread heat pump left free: killed by "over 980 cells an unwatched pump runs, assumed"
- an assigned meter that reads nothing taken as unwatched, and 0 L falling back to the reference size: "a watched or metered one keeps its reading" and "an exchanger with no volume of its own" are red at c7967c4c0d and green at the head
- the wood tank left out of Stored: killed by "Stored adds the wood tank's heat to the buffer's"
- the ramp's chroma flattened: killed by "no temperature between its two tokens fades to grey"
- the legend painted for the other theme: killed by "the legend's stops are the ramp's own colours"
- the vessel tint at full strength: killed by "readings reach 4.5:1"
- valve bodies at their old reach: killed by "each port's body reaches the pipe it meets"
- fixed port heights off, wall clearance off: killed by "process view C1"
- heat-source title centred, charging-pump title moved onto its frame: killed by the browser check "no label crosses the outline"
- `volume_l` of a combi store read from the separate tank's key; the wood tank's volume read as the default: killed by "every vessel publishes the volume the model runs it at"

The nine mutants `tools/audit/seat/mutant_run.py --list` draws, each `--probe`d with `tests/features_surface.py`:

- PROOF process_plant.py:175 LINE_REVERT, killed
- PROOF topology.py:31 LINE_REVERT, killed
- PROOF process_plant.py:77 RETURN_DEL, process_plant.py:169 GUARD_OFF, process_plant.py:170 CALL_DEL, process_plant.py:172 CALL_DEL, process_plant.py:175 CALL_DEL, process_plant.py:212 STMT_DEL, topology.py:1131 STMT_DEL, all killed; the last two edit no added line

## Null control

- The COP check over 720 states counts every reason it meets and is red if "no heat right now", "idle", "no reading" or "cooling" is never drawn, or if a sensor it varies has no slot on the plant. Without that slot test the "unknown heat figure" mutant survived a first draft.
- The same summer readings with the mode set to heating draw "Heat output", "running" and an unmarked Cooling box; an install without a mode entity publishes no `cooling_modes`.
- On main the new payload check is red: no part has a `volume_l`.
- With main's `.pv-*` rules put back into this head's card, `node tests/card_drift.mjs origin/main` read "identical in all 50 states" at 2badb6cbf1ef: outside the Process view nothing but the stylesheet moved.
- The straight blend of the ramp's two tokens fails the grey threshold the new ramp passes, asserted in the same check.
- Installs drawing no tank: four of six coordinator captures are byte-identical.


This head, against wave 1's 27de281a295b:

- the scoped gate selects 39 scripts and leaves 5 out: `python3 tests/closure.py select --diff 27de281a295b --workdir <dir>`. Each selected script was run at this head; `tests/golden.py` is skipped by name in drift mode. The gate runner was stopped part way and the rest of its scripts were run one by one, so its closing accounting was not printed
- golden drift, two fixtures moved and claimed: `python3 tests/env_drift.py --all 27de281a295b`
- card drift, 49 states moved and claimed, 1 identical: `node tests/card_drift.mjs 27de281a295b`
- `tests/card.mjs` in full, passes: `python3 tests/plan_view.py && node tests/card.mjs`
- `tests/card_browser.mjs` in full, passes, without a second capture of the matrix pictures
- `tests/features_surface.py` 868 of 868, `tests/doc_claims.py` 478 of 478
- structure ratchet passed, no budget changed: `python3 tests/structure.py`
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff 27de281a295b`
- `tests/harness_headers.py` 112 of 112 and `tests/entities.py` 3277 of 3277
- `tests/stress.py` 132 of 133, run alone; the miss is under Red checks
- prepr, scoped with the code and closure steps skipped by the owner's ruling of 2026-12-23: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`

The earlier heads:

## Figures

- the reviewer's state grid at this head (published with the verdict on `probe/pre-4867-ea1c5325`; its legacy path line restored so that it parses): 1440 cells, no contradiction; at 839de51dda98 it read 40, 18 and 4
- `tests/card.mjs` in full, passes: `python3 tests/plan_view.py && node tests/card.mjs`
- the browser checks in full with the matrix, 504 renders, all pass: `HPO_PROCESS_MATRIX_OUT=<dir> node tests/card_browser.mjs`
- the matrix draws the same before and after this delta: 484 of 504 render hashes equal the committed `manifest.json`; of the 21 M27 S14 renders, 20 differ from it at 839de51dda98 already, and all 21 are equal between that head and this one
- three states the matrix does not hold, drawn with the same function: no heat meter; a COP sensor at 0 beside 7.4 kW (no COP tile); a COP sensor at 0 beside -3.2 kW ("no heat right now")
- card drift against the merge base, 49 states moved and claimed, 1 identical: `node tests/card_drift.mjs 733cc7fc7f6e`
- Architecture score: dS +0.0000 NULL, against the merge base and against 839de51dda98: `python3 tools/audit/archscore/score.py --diff <ref>`. Against the tip of main, ed93672c0413, it reads dS -0.1705 (coord_footprint 2514 against 2515, literal_clone_copies 95 against 107): main moved after the merge base, and this pull request adds none of it
- structure ratchet passed, no budget changed: `python3 tests/structure.py`
- `tests/doc_claims.py` 476 of 476, `tests/arch_score_head.py`, `tests/deployment_shape.py`, `tests/layout.py` and `tests/env_drift.py --claims-only` pass at this head
- `tests/entities.py` 3256 of 3256 pass at this head
- `tests/features.py` 6488 of 6488 pass at this head
- `tests/harness_headers.py`: 111 of 112. The miss is the CPU limit the earlier heads had too: `sysid_estimator_frontier.py`, 246.7 s of 240 s, beside one other suite; this delta changes no Python file. CI's own run decides
- of the scoped gate, only the scripts this delta reaches were run again (`tests/closure.py select` against 839de51dda98 names nine); `tests/stress.py` and the others stand as measured below
- the figures below are from the earlier heads; the delta moves no Python file, so their scripts were not all run again
- cells the geometry, balance and pump checks run over, 980: `python3 tests/plant_cells.py`
- golden drift, two fixtures moved and claimed: `python3 tests/env_drift.py --all origin/main`
- card drift, 49 states moved and claimed, 1 identical: `node tests/card_drift.mjs origin/main`
- the rendered matrix: `node tests/card_browser.mjs`
- Architecture score at the earlier head, against main as it was then: dS +0.0000 NULL
- structure ratchet passed, no budget changed: `python3 tests/structure.py`
- the scoped gate, `MODE: SCOPED -- 39 script(s) run`: every selected script passes at this head but `tests/stress.py`, which reads 131 of 133 on the seat's machine. `tests/features.py`, `tests/validate.py`, `tests/edge.py`, `tests/backtest.py`, `tests/boost_drift_replay.py`, `tests/optimality.py` and `tests/arch_score_head.py` ran at `bb94bb1ba364`, whose Python under `custom_components/` is this head's
- the two stress checks are CPU-time budgets, and this repair changes no solver file. The sweep budget: 70.37x of 68.54x here, 69.59x at 5f34c4dd35ed on the same machine. One scenario's budget (387x), shoulder/tariff+pv+cycle: 411x here, not missed in the one full run at 5f34c4dd35ed; solved alone four times on each head, alternating, both heads pass it twice and miss it twice, with the same 3170 evaluations and the same plan. CI's own run decides
- `tests/harness_headers.py` missed one CPU limit beside other work (`sysid_estimator_frontier.py`, 248.3 s of 240 s); alone that harness takes 223.7 s here and 254.8 s at 5f34c4dd35ed
- the gate's first drift run was red on a fixture edited by hand in this repair; the edit is reverted and the rerun is green, `python3 tests/env_drift.py --all`; the scoped gate itself: `GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh`
- class ratchet, rc 0: `python3 tests/class_ratchet.py`
- the pin of the one site this repair adds, measured, 1 pinned and 0 left: `python3 tests/mutation_table.py --pin-killed --base origin/main`
- prepr, scoped with the code and closure steps skipped by the owner's ruling of 2026-12-23: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`

The committed `coord_dhw.json` and `coord_all_features.json` gain the `volume_l` leaves; the second also drops a `pump_dhw` entry that part 1 stopped publishing. No other leaf changed.

The group's issue list is empty, so there is no closing line.

**Still open in this group:** its incoming round-12 carries D4-s1-01, D4-s1-02 and D4-s3-03. Their text is not readable on origin yet, so nothing here claims to answer them; they wait on the orchestrator's register. e03490e3c4 (#4828) names the same ids and its checks still pass here, which is not a reading of the findings. They are stated here and not under Forward-carry because the carry audit resolves destinations against round 11's roster, which has no round-12 group.

## Red checks

- `tests / typing`, red at d78ba59519cf, a commit of wave 1: one mypy operator error (recorded 0, measured 1). It is green at 27de281a295b, and `tests/typing_ruler.py` passes at this head. Cheaper detector: that script, which the scoped gate selects.
- `tests/stress.py`, the whole-sweep CPU budget: 71.53x of 68.54x at this head. Wave 1's 27de281a295b, on the same machine, misses it too, at 68.79x; the solver CPU was 131.7 s here and 142.0 s there. One run each, so the two ratios are not ranked. The solver-work counts against main are flat on every scenario and this change touches no solver file: no cost is attributed to it. Cheaper detector: none, the budget is a machine-relative measurement and CI's machine decides.

- the review's block at 839de51dda98: answered above. Cheaper detector: the 720-state check this repair adds in `tests/card.mjs`.
- `code-scanning alert 86 (js/incomplete-sanitization)`, `tests/card.mjs`: the `cssRule` helper of the process view checks escaped a selector's dot and left a backslash as it was. Repaired in `284be88bb070632ff9fb7bda60d5223d7df5bde9`, which escapes both. Cheaper detector: none in the tree at lower cost than the CodeQL run that found it.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It is on `main` at `6502411cdb`, `tests/entities.py:14955` (opened 2026-12-23T08:34Z), and this pull request does not touch that file. The flagged environment renders blueprint templates inside a test; its output is compared as text and is not served as a page. No cheaper detector exists here: the alert is CodeQL's own, and its disposition belongs with the change that added the line.
- `governance / wave-script` and `governance / instrument-self-tests`: tests/card.mjs wrote a regular expression that r10_card_user_text.mjs already holds, which the agreement lane refuses as unregistered; bf2e487958 respells it. Cheaper detector: python3 -I tools/policy/agreement_py.py --run, about 35 s.
- `tests / mutation`: red at 2badb6cbf1ef on two sites the diff added; both are pinned in the tree now, and so is the site this repair adds. The cheaper detector is the one that named them, `tools/pr/ci_predict.py` in prepr.
- `governance / policy-docs` at 5f34c4dd35ed: cancelled, not failed; nothing in the diff to repair.

## Unpinned sites

None of this change. Until #4853 is on main the diff against main also holds wave 1's sites, which its body disposes of as follows:

- `custom_components/heatpump_optimizer/config_flow.py:3992 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1248 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1248 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sensor.py:1411 RETURN_DEL`: killed by `tests/typing_ruler.py`.
- `custom_components/heatpump_optimizer/thermal_model.py:1218 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1218 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1221 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1223 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1378 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1378 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1434 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1448 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1478 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1481 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1481 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1493 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1625 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1630 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1679 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1680 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1682 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1692 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1692 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/topology.py:1619 RETURN_DEL`: pinned by mutation-autofix

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
