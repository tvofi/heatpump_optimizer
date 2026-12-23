card: Process view part 3 — vessels to scale, an unwatched circulation pump runs, one visual language

R12-OWNER-PROCESS-FLOW-OVERHAUL, part 3 of 3, after #4821 and #4828. tvofi's review of v11.0.3 and the visual design pass of 2026-12-23, against `design/r12-owner-process-flow-overhaul-r3` at 5c0b8f785f46.

**1. Vessels at one scale.** Each tank part of `setup_topology.plant` publishes `volume_l`, the litres the model runs it at (a combi store its potable volume, an absent buffer none). The card draws every buffer, wood and hot-water tank as the same cylinder, whose width squared times height is proportional to the litres. 200 L to 1000 L is true to scale; outside it the drawing stops at a smallest and a largest readable size. Two 750 L tanks draw equal, and each tank prints its litres; an external hot-water station holds none, so it draws smallest without a figure. A tank's size depends on its own volume only, so no other part of the plant resizes it.

**2. An unwatched house circulation pump runs.** With no pump entity and no house flow meter the pump is taken as always on: running symbol, moving flow, `assumed` label. A pump with an entity, or a metered loop, keeps its reading; an assigned entity or meter that reads nothing now is judged by the supply temperature as before. The heat pump gets no flow or heat output from this assumption: unread, it stays at rest and its tile reads "—".

**3. The BETA badge stays.** The docs keep it and drop the notice that a redesign is scheduled.

**Also fixed on the way.** The Stored tile never counted the wood tank: the card read its volume from `topo.wood_tank`, a key the payload does not have. It now reads the part's own `volume_l`. On main the matrix run is red in this environment ("Upper floor" over its temperature on the two-zone rows); it is green here.

## Visual design pass

What weakened the merged view, from its renders: a 430 px height cap shrank 12 px text to about 9 px beside empty sides; dashes on double-width grey casing hid the direction arrows; the straight blend of the two ramp tokens turned 30 and 48 °C into the same brown; a supply pipe with no sensor was painted hot; reading chips were narrower than their text; green marked parts with no state; the phone spent six full-width rows on figures.

Two directions were rendered on the same three setups (`candidates.jpg`: separate tanks with wood, combi tank, no hot water):

- *Filled vessels*: tanks at full ramp colour with a chip behind each reading, the straight blend.
- *Instrument* (built): neutral vessels with a light tint, a full-strength gauge column, readings directly on the tint.

Instrument was chosen because readings need no chip and reach 4.5:1 on every tint, 35 and 58 °C are distinguishable by colour in one tank, the gauge shows level at a glance, and colour is left to temperature and state.

Applied everywhere: one 1.5 px equipment line, pipes 4 and 3 px, arrowheads that stay legible with motion off, pipes that leave a tank clear of its wall and title, framed rooms, valve bodies that meet their pipes, a ring at each open service end, neutral grey where no sensor gives a temperature, two figures per row on a phone. The ramp keeps both tokens as its ends and runs between them through violet and rose at even lightness; the legend is painted by the same function. Four render-and-correct rounds, plus two independent read-throughs of the renders, removed the remaining label and pipe contacts; a pipe that ran along the heat pump's top edge and one along a room wall were re-routed.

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

- `sheet_<theme>_<width>.jpg`: every matrix row and state at 1280 and 375 px, both themes; `manifest.json` holds each render's measurements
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

2badb6cbf1efaf2c203a96a27e3b3e665fc4d340, on origin/main 7aaeca63f4.

## Mutation proof

Each mutant applied alone to the head; the unmutated control passes.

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

- On main the new payload check is red: no part has a `volume_l`.
- With main's `.pv-*` rules put back into this head's card, `node tests/card_drift.mjs origin/main` reads "identical in all 50 states": outside the Process view nothing but the stylesheet moved.
- The straight blend of the ramp's two tokens fails the grey threshold the new ramp passes, asserted in the same check.
- Installs drawing no tank: four of six coordinator captures are byte-identical.

## Figures

- cells the geometry, balance and pump checks run over, 980: `python3 tests/plant_cells.py`
- golden drift, two fixtures moved and claimed: `python3 tests/env_drift.py --all origin/main`
- card drift, 49 states moved and claimed, 1 identical: `node tests/card_drift.mjs origin/main`
- the rendered matrix: `node tests/card_browser.mjs`
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff origin/main`
- structure ratchet passed, no budget changed: `python3 tests/structure.py`
- the scoped gate: all 35 scripts `tests/closure.py` selects pass, run as `GATE_SCOPE=auto` lanes and singly; `python3 tests/stress.py` 133 checks, the full `node tests/card_browser.mjs` green
- prepr, scoped with the code and closure steps skipped, which writes no receipt file: `PRE-PR: 2badb6cbf1efaf2c203a96a27e3b3e665fc4d340 000000000000000000 rc=0`

The committed `coord_dhw.json` and `coord_all_features.json` gain the `volume_l` leaves; the second also drops a `pump_dhw` entry that part 1 stopped publishing. No other leaf changed.

The group's issue list is empty, so there is no closing line.

**Still open in this group:** its incoming round-12 carries D4-s1-01, D4-s1-02 and D4-s3-03. Their text is not readable on origin yet, so nothing here claims to answer them; they wait on the orchestrator's register. e03490e3c4 (#4828) names the same ids and its checks still pass here, which is not a reading of the findings. They are stated here and not under Forward-carry because the carry audit resolves destinations against round 11's roster, which has no round-12 group.

## Red checks

- `mutation`: predicted, for the two sites below that the diff adds and the ledger does not pin yet. Both are killed by `tests/features_surface.py`; the `mutation-autofix` lane pins them. The cheaper detector is the one that named it, `tools/pr/ci_predict.py` in prepr.
- `tests / mutation` at 2badb6cbf1ef: red by construction on the 2 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

- custom_components/heatpump_optimizer/process_plant.py:77 RETURN_DEL: killed by `tests/features_surface.py`; pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/process_plant.py:169 GUARD_OFF: killed by `tests/features_surface.py`; pinned by `mutation-autofix`

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
