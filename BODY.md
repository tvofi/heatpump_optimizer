R11-OWNER-SETUP-PROCESS-VIEW part P2: the setup tab's Process mode, a P&ID-style mimic of the configured plant drawn from `setup_topology.plant` (P1, #4331) and `hass.states`, built to the approved design (design/r11-owner-setup-process-view at f60a68b94371bb407f62846e672b3bd2409cccd6, verdict 62e1ec56). Four pure stages in the card, each called by the tests without a DOM: `processNetwork` (plant pipes, via hops, the boiler loop through its host's back ports, the potable chain, and on joined tanks the top pipe and the bottom pipe's Ts), `processFlows` (kg/s per segment by the design's §2a precedence, solved by elimination so every T and part conserves mass by construction; a known the rows already determine is dropped, never forced), `processGeometry` (the band-and-column template: every coordinate from `PROCESS_GRID` and `PROCESS_PLACE`, a column no part uses collapses, pipes rise only in gutters and run only on lane slots, so no pipe crosses a part) and `processSvgHtml`, plus `processTilesHtml`, the KPI strip. The Setup | Process switch shows only where the coordinator publishes a plant; Setup is the default and unchanged.

Decisions the design leaves open, taken here: a collapsed column moves every part to its right in every band, not only in its own band, so the heat pump stays under its buffer; (b1) asserts exactly that shift. A circulation nothing measures (the joined tanks' loop) closes with zero on the top pipe. A meter on the A leg decides the run state only when it reads flow, since it reads zero while hot water charges. A valve is named by its symbol and tooltip, as on a P&ID, since a title would cross its pipes in longer languages.

Stacked start (owner order 2026-12-17T06:15Z): origin/main, then handoff/r11-owner-two-tank-coupling-cop-p2 at ba2494d8d898797c910a9229a35c97800921bf7a, then #4341 at 8ad5945ebf3ed4e55f3b8dd03d553f7fd2eba687. One conflict, resolved toward main: `custom_components/heatpump_optimizer/hybrid_source.py`, where main (#4330) moved the pump COP to `heat_price.space_heat_cops`, which already reads `marginal_cop("buffer")`, the change the coupling head made to the deleted `_cops_at_tank`; its orphaned check in `tests/features_surface.py` (section 5 sibling seam, `_cops_at_tank`) is removed. Predecessor-owned files this diff touches: that check only.

## Head

Code head `8d7ac4a00177582fa3065087233c5c931e259a16`, measured at origin/main `88962284d8fda02333bde8b3f56a22a9222710ce` (`date -u`: 2026-12-18T07:51Z). Every figure below is at that head.

## Mutation proof

Hand mutants of the added card lines (`mutant_run.py`'s draw covers `.py` lines only; the card is JavaScript), each applied alone to a copy of the head and judged by `node tests/card.mjs` (driver: `/root/scratch/muts.py`, out of tree):

- junction sum (`processSolve`, a node row's `+= sign` zeroed): KILLED by `process view mass balance` and the golden.
- coupling template read (`processCouple`, `tanks !== "joined"` inverted): KILLED by `process view (a)` and its perturbations.
- bottom-pipe T against buffer-bottom inlet (`inlet !== "joining_pipe"` inverted): KILLED by `process view (a)` and its perturbations.
- `meter_leg` gate (`meter_leg === "a"` inverted): KILLED by `process view meter leg`.
- measured-over-estimate precedence (a known's own label ignored): KILLED by `process view meter leg` and the golden.
- valve kind to symbol (`ways === 4 ? 4 : 3` to `3`): KILLED by `process view symbols`.
- column-collapse shift (`if (!used.has(col)) continue` disabled): first SURVIVED; killed after (b1) gained its collapse assertion: KILLED by `process view (b1) locality`.
- COP tile's assumed-Q omission (`qLabel !== "assumed"` dropped): KILLED by `process view KPI: COP now is omitted...`.
- Stored tile's return-probe gate (`tr === null` disabled): KILLED by `process view KPI: Stored is omitted...`.
- motion gate (`Math.abs(m) >= 0.01` to `>= 0`): KILLED by the golden.
- label boxes sized by text (title `w` to 0): first SURVIVED; killed after the label-width check landed: KILLED by `process view C1's labels`.
- the joined loop's zero on the top pipe (line deleted): KILLED by the golden.

The round's vacuous probe (`proto/vacuous-probe`'s `vacuous_probe.py --base 00d99d72ce`, the stacked base) prints `PASS -- 0 changed production file(s)`: it reads Python only. Against the merge base with origin/main it prints 63 rule-C lines. All are in the predecessors' `thermal_model.py`, `valve_store.py` and siblings, and they are those pull requests' to answer.

## Null control

- A cell with no optional sensor carries zero `measured` labels: `process view null control` in `tests/card.mjs`, over every cell.
- Setup mode is the page an install without a plant gets, plus the switch: `process view switch: Setup is the default...` compares `_setupPageHtml` with the switch removed against the same topology with `plant` deleted, byte for byte; `setupSvgHtml` and `tilesHtml` are not in the diff (`git diff 4c2abc55d1e09a0770f5aec31f32d920e14d2a80...HEAD -- custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js | grep -c "^[-+].*function \(setupSvgHtml\|tilesHtml\)"` prints 0).
- The checks' own controls: a label moved onto a pipe is found by C1, and one segment's flow dropped is found by the balance (`process view controls`).
- No production Python changed, so every golden is byte-identical: `git diff 4c2abc55d1e09a0770f5aec31f32d920e14d2a80...HEAD --stat -- custom_components/ ':!*.js'` prints nothing.

## Figures

- Population: `python3 tests/plant_cells.py | python3 -c "import json,sys;print(len(json.load(sys.stdin)))"` (the cells C1, the balance, symbols and control (4) run over; C1 in all six languages).
- `node tests/card.mjs`: ALL CARD CHECKS PASSED, every `process view` check among them.
- `python3 tests/features_surface.py`: ALL 830 FEATURE CHECKS (surface) PASSED.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `python3 tests/comment_ratchet.py --base 4c2abc55d1e09a0770f5aec31f32d920e14d2a80`: OK, long units 2258 -> 2258.
- `node tests/card_browser.mjs` (real Chromium, scenarios `process_owner` and `process_no_buffer` in the P9 grid at every viewport, phone 375 px included, both themes): rc 0. Its first run found the KPI caption sharing ink with the value and five state colours never drawn; both repaired.
- `python3 tools/audit/archscore/score.py --diff 00d99d72ce` (the stacked base, so the predecessors' own deltas are not this diff's): `dS +0.0000 NULL`. The first draft read `card_dead_definitions 0->2`, `card_clone_copies 100->108`, `card_rule_copies 67->75`; paid by `topoSlot` (now also read by `openSlot` and `healthInputsHtml`), `processPart`, `processOrder`, `processLift`, `processPositive`, the stroke CSS reading `PROCESS_STROKES`, and the balance reader moved to the test.
- D12 matrix (design §6, rows by axis level; every row is a cell of the population): buffer absent / small / pass-through / store, two_tank_4way x joined/separate x inlet x wood coil, secondary none / wood + tank / hybrid / room heat / PV, valve throttling / absent, DHW none / separate + diverter / combi x 4 types / wood coil, emitters and zones one / two, cooling none / circuit, meter leg a / common, each optional sensor present / absent (the run states `none`, `power`, `stopped`, `metered`): C1, mass balance and symbols over all, `process view meter leg` for the meter rows, the KPI checks for the tile rows. Not reached, as the design states: masonry heater (no key), potable draw (no signal), valve position feedback (no key), compressor frequency (unpublished slot).

## Red checks

- `tests / closures` (predicted by `python3 tools/pr/ci_predict.py`): UNDER-SCOPED closures for `tests/doc_claims.py`, `tests/entities.py` and `tests/features_dhw.py` (CI's recordings take 4155 s); the closures-autofix job re-records them (ci-autofix.md). `tests/features_surface.py`'s closure is re-recorded in this diff (`tests/derive_closures.sh --single tests/features_surface.py`) and now reads `tests/plant_cells.py`.
- `budget-raise-gate`: the stacked predecessors' raise of `tests/structure_budgets.json` (R11-OWNER-TWO-TANK-COUPLING-COP P2), red until the owner approves at that head; this part moves no budget (`python3 tests/structure.py` passes with no row moved by its commits). The cheaper detector: none, the gate is the owner's approval itself.
- The cheaper detector for the closures red: none; the predictor that named it runs locally and is the cheaper one.
- `merged tree` (prepr): the stacked head does not merge cleanly with origin/main 88962284d8fda02333bde8b3f56a22a9222710ce: `tests/golden/config_flow.json` (two `find_setting` options strings) and `tests/golden/claimed_drift.txt` (the `config_flow` scenario's claims), both the predecessors' files. See `## Friction`.

## Unpinned sites

The 131 sites `ci_predict.py` lists are all in the stacked predecessors' Python (`valve_store.py` and siblings, R11-OWNER-TWO-TANK-COUPLING-COP P2); this part adds no production Python. Their disposition is that pull request's. The card lines this part adds are pinned by the twelve hand mutants above.

## Forward-carry

- Carry 0 (owner topology-population order): every cell `tests/plant_cells.py` generates draws complete and distinct (C1), on P1's vocabulary. `plant.rooms` is not drawn: the Indoor tile and the floors read the indoor slots. Carry: dismissed: rooms are probe entity ids, no D12 axis of the design's matrix draws them.
- Carry 1 (pipework settings in the setup tab): the design gives plumbing editing to the coupling group's P3, in Setup mode; this view reads the stored answers (`templates.coupling`). Carry: R11-OWNER-TWO-TANK-COUPLING-COP
- Carry 2 / Carry 5 (ten `_FANOUT` roles, e8d8bad2 / 93ed3cfb): not published here; publishing needs `topology._SLOTS` moved or an owner raise of `const_modules_over_50`, asked before a push. The view reads only published slots and draws an unpublished one as an estimate. Carry: R11-OWNER-ROLE-SLOT-PICKERS
- Carry 3 (a51a4999, the coupling template's readings): built, acceptance (a) bullets 1 and 5 with their perturbations (tanks separate, inlet at the buffer bottom). Carry: dismissed: built in this diff
- Carry 4 (13728cd3, P2): built: (b1)-(b3), C1, symbol presence, control (4), the null controls, the per-cell plant export (`tests/plant_cells.py`), and `tests/card_browser.mjs` scenarios `process_owner` and `process_no_buffer`. Carry: dismissed: built in this diff
- The hot-water exchanger answer (jacket against coil): no key carries it, so the owner cell draws the typical coil and says so; acceptance (a) bullet 4 asserts B ends at the coil inlet. The view draws a jacket shell when `plant` says `jacket`. Carry: R11-OWNER-TWO-TANK-COUPLING-COP
- P1's vocabulary lands the diverter's A leg at the buffer's top port, not a T on the mid-port pipe, and the exchanger return at the heat-pump inlet, not the bottom pipe's T, as the owner's reference plant has them; the view draws the vocabulary. Carry: R11-OWNER-TWO-TANK-COUPLING-COP

## Friction

- fixer.md step 6: contradiction: #4341 moved to 6bde7428e9d11b084e009c266ccc202686d7aed8 (it merged main) while this seat ran; merging it into the stack conflicts on `tests/golden/config_flow.json` (two hunks, each a reordered `find_setting` options string) and `tests/golden/claimed_drift.txt`, between the two predecessors' own resolutions of main. Neither is a union, and neither file is this part's; the merge was aborted and this head stacks #4341 at 8ad5945ebf3ed4e55f3b8dd03d553f7fd2eba687. Carry: dismissed: the orchestrator merges main into this head once both predecessors land (fixer.md step 6), which resolves both by their merged state.
- prepr closures step: cost: run with `PREPR_SKIP_CLOSURES=1` per the owner's ruling; closures-autofix covers the pull request. Carry: dismissed: the ruling (triage s6-batch194 P616) already routes it.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
