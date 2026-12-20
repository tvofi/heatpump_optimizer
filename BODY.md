Stacked pull request carrying two round-11 groups, opened after #4333 (R11-OWNER-TWO-TANK-COUPLING-COP P2), against which it is measured: **R11-OWNER-SETUP-PROCESS-VIEW P2** (the setup tab's Process mode) and **R11-OWNER-TWO-TANK-COUPLING-COP P3** (the plumbing-answer editor on that view, and the stored hot-water exchanger answer). This PR merges only after #4333; its own delta is `git diff b6ef3c1abfd429c1a32d2b95c03d62b27bfcb668...HEAD`.

**Process-view P2** (design/r11-owner-setup-process-view at f60a68b94371bb407f62846e672b3bd2409cccd6, verdict 62e1ec56): a P&ID-style mimic of the configured plant drawn from `setup_topology.plant` (P1, #4331) and `hass.states`. The card gets four pure stages, each called by the tests without a DOM:
- `processNetwork`: plant pipes, via hops, the boiler loop through its host's back ports, the potable chain and, on joined tanks, the top pipe and the bottom pipe's Ts.
- `processFlows`: kg/s per segment by the design's §2a precedence, solved by elimination so every T and every part conserves mass by construction. A known that the rows already determine is dropped, never forced.
- `processGeometry`: the band-and-column template. Every coordinate comes from `PROCESS_GRID` and `PROCESS_PLACE`, and a column no part uses collapses. Pipes rise only in gutters and run only on lane slots, so no pipe crosses a part.
- `processSvgHtml`, plus `processTilesHtml`, the KPI strip.

The Setup | Process switch shows only where the coordinator publishes a plant. Setup is the default and unchanged.

Decisions the design leaves open, taken here:
- A collapsed column moves every part to its right in every band, so the heat pump stays under its buffer.
- A circulation nothing measures (the joined tanks' loop) closes with zero on the top pipe.
- A meter on the A leg decides the run state only when it reads flow.
- A valve is named by its symbol and tooltip.

**Two-tank P3** (design 62a8dc6759, sections 3, 6 and 7; verdict ba5e80c4):
- On the Process view an admin sees one button group per plumbing answer the plant publishes (`plumbingAnswers`): the coupling's two answers on `two_tank_4way`, and the exchanger on a separate `dhw_tank`.
- A click is an unsaved edit that redraws at once (`plumbingDrawn`). **Save plumbing** sends only the changed answers, with the stored layout, through `apply_topology` (`SetupPage.applyTopology`, the tab's one write).
- `process_plant.py` gains `CONF_DHW_EXCHANGER` / `DHW_EXCHANGERS` / `DHW_ANSWERS` and `dhw_answers_refused`. `_add_dhw` draws the stored exchanger.
- `services.py` accepts and stores `dhw_exchanger` and refuses it off a separate tank (`_refuse_plumbing`, key `apply_topology_exchanger_tank`). `services.yaml`, `strings.json`, six translations and `docs/configuration.md` carry it.

Merges, read in each merged artifact (merge only, no re-cut; orchestrator.md section 7):
- 9be8a2df15 merges #4333's head b6ef3c1abfd429c1a32d2b95c03d62b27bfcb668 into handoff/r11-owner-two-tank-coupling-cop-p3 cc2ccc3f4f. It had two conflicts:
  - `tests/features_surface.py`, resolved as a union. P3's heat-price section (absent on #4333's side) is kept. In the process-view cells block, P2 had moved the axis tables to `tests/plant_cells.py` while #4333 added two toggles ("masonry heater", "masonry heater, lower zone") to the inline copy. The import is kept and both toggles are moved into `plant_cells.TOGGLES`, so #4333's masonry checks read them from the shared table. Read back: `grep -n 'masonry heater' tests/plant_cells.py tests/features_surface.py` shows both toggles in the table and #4333's four `_PV_TOGGLES["masonry heater…"]` reads intact.
  - `tests/golden/claimed_drift.txt`.
- 66d651aab2 merges origin/main 82fd691f54 (v10.4.22) with no conflict; the claimnotes driver was installed first.
- dd10cf5932 claims the card drift; 56e7a0b9f5 restates `claimed_drift.txt` (below); d3ecaca5dc folds P3's `_ET_KEYS` line so frozen `tests/features.py` stays at its manifest; c36cee9c3d re-derives `tests/entities.py`'s closure; af0444be08 commits the pins.

## Head

`abcddcff622387ebb7329bc13851b124c9509601`, measured at origin/main 93a8170c3dcef67257f9d7cf7b89527f67badcf8, stamped 2026-12-20T19:59Z. It merges #4333's final head `0965c05c02965335802b5e583626ca040d144cc1` into the previous head `87b5ab3778df64dedc774634aa974986a3cbfd1a` (merge c6aa391253), then origin/main (037a117adf, no conflict), then drops two stale pins (abcddcff62); `## Stack` names each resolution. Every figure below this paragraph was taken at earlier heads; at this head `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`.

`87b5ab3778df64dedc774634aa974986a3cbfd1a` merges the authored code head `9f9ac5e1f3ee40fb6b4d1f4cd287b30ddbc059ef`.

`9f9ac5e1f3ee40fb6b4d1f4cd287b30ddbc059ef`, measured at origin/main 533daacf8a3c4668b9528e307af9f89eebcd032b (merge base d178aa90ce4ad9a666273a0e4bc2c5c486c63201), stamped 2026-12-20T15:44Z. It adds two commits to the PR head b22b0a739556f4d0d85a56662601e3708ebcffcc, the repair of the `Fix review: blocked b22b0a73 carry-missing: own-group` verdict (no merge of main: `git merge-tree --write-tree origin/main HEAD` exits 0 with no conflict section).

Repair of b22b0a7395 (commits f44e331146 and 9f9ac5e1f3, tests only; 9f9ac5e1f3 only splits the census docstring into sentences under 40 words, after `tests/doc_claims.py`'s comment ratchet refused one sentence at f44e331146 with `REFUSE tests/features_surface.py: long units 0 -> 1`; the mutant runs below were taken at f44e331146, whose check logic 9f9ac5e1f3 leaves unchanged):
- The own-group carry (the diverter's A leg at the buffer's top port, the exchanger return at the heat-pump inlet) is built here, not carried. The plant already drew both: at b22b0a73 `describe_setup` on the owner cell (`two tank + tanks joined, inlet joining_pipe, wood coil`) emits `supply heat_pump.out -> buffer_tank.top` (leg a) and `return dhw_tank.coil_out -> heat_pump.in` (leg b), and the card's `processNetwork` keeps them as `diverter.a -> buffer_tank.top` and `dhw_tank.coil_out -> heat_pump.in` (a temporary print in `tests/card.mjs`, reverted). No check pinned either one: card bullet 4 accepted `buffer_tank.(top|mid)`, and bullet 5 accepted any lane-L source into `heat_pump.in`. The commit adds two checks:
  - `tests/features_surface.py`, `R11-OWNER-TWO-TANK-COUPLING-COP P3: the A leg lands on the buffer's top port and the exchanger return on the heat pump inlet, in every cell with a diverter`. The census is `_pv_charge_legs` over every `tests/plant_cells.py` cell the P1-a census already builds: 731 cells with a diverter, 82 of them two-tank. It asserts its own precondition, at least one two-tank cell. The buffer's port is `top`, or `supply` when the buffer is absent.
  - `tests/card.mjs` bullet 4 now requires `diverter.a -> buffer_tank.top` and no other target. Bullet 5 now requires `dhw_tank.coil_out` to reach `heat_pump.in` alone.
- Gate for this delta: `python3 tests/closure.py select --diff b22b0a739556f4d0d85a56662601e3708ebcffcc` prints `MODE: SCOPED -- 6 script(s) run` (doc_claims, entities, features_surface, plan_view, card.mjs, card_drift). Results are under `## Figures`. Against the merge base the scope is still `MODE: FULL` (`tests/closure.py changes the gate itself`), which is CI's under fixer.md step 5.

Earlier heads:

`e52cc2a91b82f51286910dd9ff7b35a6e13d8f82`, measured at origin/main b29766d502e072e96fafb72f09778f3cc04d7bbe, stamped 2026-12-20T09:18Z. It merges origin/main into the previous head d0f5c68532264b78ccf548da4dce2f4ed547c5bb (CI stand-in `ciproxy/4359-d0f5c685`: VERDICT PASS against main c5caddb8); every figure below the merge note was taken at earlier heads, whose code this head carries unchanged.

Merge-main repair (378a67e7b4, then e52cc2a91b):
- `git merge --no-edit origin/main` (claimnotes and ledger drivers installed, `python3 tests/env_drift.py --install-merge-driver`: `MERGE-CLAIM: already-installed`) conflicted only in `tests/closures.json`: `LEDGER-MERGE: refused tests/closures.json: recorded: both sides changed it differently`. Main had moved the `recorded` block into per-script files under `tests/closures_recorded/`. The resolution takes main's `closures.json`, which has no `recorded` block. The branch had changed three `recorded` entries against the merge base 346ae68de9 (`tests/golden.py`, `tests/features_dhw.py`, `tests/card_drift.mjs`; a jq-style diff of `recorded` at HEAD vs merge base). Each was re-derived on the merged tree with `tests/derive_closures.sh --single <script>`, never a full derive. `golden.py` and `features_dhw.py` exited 0 and changed only their `seconds` (0.7 -> 4.9, 0.9 -> 2.5). `card_drift.mjs` exited 0 after `tests/plan_view.py` wrote its payload; the payload is a precondition, and without it the run exits 1 with `plan payload ... not found`. Its re-derivation on the committed tree leaves `closures.json` and its recording byte-identical to main's (`git status --short` empty). An earlier run on the uncommitted tree had added a `tests/closures_recorded/` directory line; that run is discarded. Main's entries are kept for every other script.
- Null control: `git merge-tree --write-tree origin/main e52cc2a91b` exits 0 and prints a tree id with no conflict section. Before the merge, at d0f5c68532, the same command conflicted in `tests/closures.json`.
- Re-run at this head (`PYTHONPATH=tests/hastub`): `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `python3 tests/features_surface.py` (the stack's killing check): `ALL 841 FEATURE CHECKS (surface) PASSED`. `python3 tests/closure.py select --diff d0f5c68532 --workdir $D` prints `MODE: FULL` (reason: `.github/workflows/tests.yml changes the gate itself`, main's own delta), so the rest of the scope is CI's under fixer.md step 5.

Earlier heads:

`4eb677790fc8344f762dafcf5beda890d59ad825` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

27cefbc4b5ad4229f9c31a52795b1690e753f9dc, measured at origin/main 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34, stamped 2026-12-19T20:02Z. The two commits since 37cb3cce316379dcf9ad06a43545fd2c86bdbae5 are the repair below; every other figure in this body was taken at af0444be086ec32b511f7206e2ccda397fc9193c, whose code this head carries unchanged outside the repair.

`fda138fb5181030556130b88e1d25335a9a98a94` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4359.md`. The authored code head is `af0444be086ec32b511f7206e2ccda397fc9193c`.

`b0f70b601eb0c677ab50f9c396c8db66cd74641a` merges origin/main `20d2f3a9e5` into the authored code head `af0444be086ec32b511f7206e2ccda397fc9193c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

Repair of 37cb3cce316379dcf9ad06a43545fd2c86bdbae5:
- 1d6bd6688b renames `tests/config_flow_steps.py`'s dhw form-answer table `DHW_ANSWERS` to `DHW_FORM_ANSWERS` (11 references, `grep -c DHW_FORM_ANSWERS tests/config_flow_steps.py`). It is the config-flow step's form answers (tank volume, setpoint, windows, legionella), not a copy of production's `process_plant.DHW_ANSWERS` (the exchanger-answer enum this stack adds), so the test keeps its own table under a name production does not define; no allow-list entry. `python3 tests/closure.py no-copies`: rc 1 with the old file restored (null control), rc 0 at this head (`closure: no test file defines a symbol production also defines`). `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 1039 checks PASSED`.
- 27cefbc4b5 merges origin/main 346ae68de9 (merge drivers installed: `python3 tests/env_drift.py --install-merge-driver` printed `MERGE-CLAIM: already-installed`). One textual conflict, the import block of `custom_components/heatpump_optimizer/services.py`: this stack's `from . import topology, valve_store` against main's `from . import setup_slots` / `from . import topology`. Resolved as the union, `from . import setup_slots` and `from . import topology, valve_store`: main's `setup_slots.ASSIGNABLE_KEYS` reads and this stack's `valve_store.PLUMBING_ANSWERS` / `process_plant.DHW_ANSWERS` reads both resolve (`import custom_components.heatpump_optimizer.services` under `tests/hastub`, `_PLUMBING_ANSWERS` has 3 keys). Semantic check of main's move of slot tables out of `topology.py`: each name main deleted from `topology.py` (16, from `git diff 37cb3cce...origin/main -- custom_components/heatpump_optimizer/topology.py`) grepped as `topology.<name>` across `custom_components tests tools dev/audit/harnesses` at the merge: only comments match, no code reference. Ledger files (`tests/closures.json`, `tests/structure_budgets.json`, round-4 D6 register) merged by their drivers.
- Gate at the merge: the scope is `MODE: FULL` (this stack changes `tests/closure.py`), so `GATE_SCOPE=full bash tests/run.sh` ran. Every script passed except `tests/golden.py` under `GOLDEN_MODE=strict` (56 of 57 scenarios changed against the recorded fixtures); the drift check that replaces it, `python3 tests/env_drift.py origin/main`, passed, as did `env_drift.py --claims-only origin/main` and `node tests/card_drift.mjs origin/main`. See `## Friction` for the strict-golden control.

## Stack

Built on #4333's final head 0965c05c02965335802b5e583626ca040d144cc1 (`git merge --no-edit 0965c05c…` after `python3 tests/env_drift.py --install-merge-driver`: `MERGE-CLAIM: already-installed`). Resolutions:
- Seven add/add conflicts under `tests/mutation_ledger/killed_by/flow_lift.py/` (`ChargeOffset.as_dict.RETURN_DEL.924ece17`, `ChargeOffset.observe.GUARD_OFF.363132d8`, `CouplingShare.advance_wood.GUARD_OFF.4e0d9754`, `CouplingShare.restore.GUARD_OFF.fd15dc89`, `FlowCurveBias.fold_charge.CMP_BOUND.54f45d0e`, `coupling_phi_sample.RETURN_DEL.9fcab69f`, `coupling_sample.GUARD_OFF.3b4d6a66`): both sides pinned the same mutant id; each keeps #4333's entry (killer `tests/features_model.py`), so these files leave this diff once #4333 merges. Re-measured at the merged tree, per anchor: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --anchor '<anchor>' --scripts tests/features_model.py` prints `PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified` for all 7; each run's null control (`flow_lift.py:52 NULL_COMMENT`) survived `tests/features_model.py`. Control: `git diff 0965c05c02965335802b5e583626ca040d144cc1 HEAD -- tests/mutation_ledger/killed_by/flow_lift.py/` prints nothing.
- `tests/mutation_ledger/killed_by/services.py/handle_apply_topology.{BOOLOP,GUARD_OFF}.422679de.json` (added by #4333, no textual conflict) removed in abcddcff62: they pin `if plumbing and key != valve_store.PLUMBING_LAYOUT:`, which this stack moved into `_refuse_plumbing` (its sites pinned at `_refuse_plumbing.BOOLOP.640b7b03`, `_refuse_plumbing.GUARD_OFF.640b7b03`, `.9205411f`). With them present every `mutation_table.py --anchor` run refused: `MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory: … disposition names no site the inventory generates`; with them removed the 7 runs above complete (0 `REFUSED`).
- `tests/structure_budgets.json`, `tests/golden/claimed_drift.txt` and the round-4 D6 register merged by their drivers.
Null controls: `git merge-tree --write-tree 0965c05c02965335802b5e583626ca040d144cc1 abcddcff62` and `git merge-tree --write-tree origin/main abcddcff62` each exit 0 with no conflict section; before the merge, merging 0965c05c into 87b5ab3778 conflicted in the 7 files above.

## Mutation proof

Python, the stack's own lines: each `mutant_run.py --probe --diff b6ef3c1abfd429c1a32d2b95c03d62b27bfcb668...HEAD --mutant '<site>' --cmd 'python3 tests/features_surface.py'` (PYTHONPATH=tests/hastub) at this head. `--list` on that diff draws 20 mutants, and every one prints `PROOF`:
- `PROOF custom_components/heatpump_optimizer/services.py:33 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:184 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:185 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:185 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:187 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:200 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:176 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:177 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:178 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:186 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:193 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:196 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:1144 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:1153 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:1179 CALL_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:253 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:254 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:1146 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:1154 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:1176 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

The probes ran at 56e7a0b9f5. `git diff --stat 56e7a0b9f5 HEAD -- custom_components tests/features_surface.py` prints nothing: neither the production files nor the killing check have changed since.

Card (JavaScript, which `mutant_run.py` does not draw): each hand mutant is applied alone to a `git archive HEAD` copy, with the plan payload staged for that copy, and judged by `node tests/card.mjs`. The driver is out of tree: `card_muts.py`, sha1 9fe889d83598fdf89b1a261715bcb4865f4c6d78. Control: the unmutated copy prints `ALL CARD CHECKS PASSED`, rc 0. That control was added after a first pass in which every mutant "failed" only on the missing plan payload; that pass is discarded.
- junction sum (processSolve, a node row's += sign zeroed): KILLED (rc 1), first red `FAIL  process view mass balance: every junction, tank and part sums to zero in every cell and run state`
- coupling template read (processCouple, tanks !== "joined" inverted): KILLED (rc 1), first red `FAIL  process view (a): the owner's reference plant draws every hydraulics bullet (1-9)`
- bottom-pipe T against buffer-bottom inlet (inlet !== "joining_pipe" inverted): KILLED (rc 1), first red `FAIL  process view (a): the owner's reference plant draws every hydraulics bullet (1-9)`
- meter_leg gate (meter_leg === "a" inverted): KILLED (rc 1), first red `FAIL  process view (a) golden: the owner cell's view in both themes`
- measured-over-estimate precedence (a known's own label ignored): KILLED (rc 1), first red `FAIL  process view (a) golden: the owner cell's view in both themes`
- valve kind to symbol (ways === 4 ? 4 : 3 to 3): KILLED (rc 1), first red `FAIL  process view symbols: every valve draws its 3- or 4-way, every pump its circle and triangle, every tank strata, the boiler its flue and window, the heat pump its grille, each emitter its own`
- column-collapse shift (if (!used.has(col)) continue disabled): KILLED (rc 1), first red `FAIL  process view (b1) locality: over 1024 cell pairs one part apart, every other box is identical or shifted by exactly the collapsed columns' width`
- COP tile's assumed-Q omission (qLabel !== "assumed" dropped): KILLED (rc 1), first red `FAIL  process view KPI: COP now is omitted when Q is assumed, shown when Q is measured`
- Stored tile's return-probe gate (tr === null disabled): KILLED (rc 1), first red `FAIL  process view KPI: Stored is omitted without the return probe, and sums the stores above it`
- motion gate (Math.abs(m) >= 0.01 to >= 0): KILLED (rc 1), first red `FAIL  process view (a) golden: the owner cell's view in both themes`
- label boxes sized by text (title w to 0): KILLED (rc 1), first red `FAIL  process view C1's labels: every drawn title sits in a label box as wide as its text`
- the joined loop's zero on the top pipe (line deleted): KILLED (rc 1), first red `FAIL  process view (a) golden: the owner cell's view in both themes`
- P3 Save write (SetupPage.applyTopology's apply_topology call deleted): KILLED (rc 1), first red `FAIL  toggling the DHW tank calls apply_topology`

Repair f44e331146 (the A leg and exchanger return pins). Production is unchanged, so no `LINE_REVERT` exists. Each hand mutant was applied alone to a `git archive f44e331146` copy and judged twice: by this head's checks, and by b22b0a73's `tests/card.mjs` / `tests/features_surface.py` copied into the same tree. The driver is out of tree (scratch `muts.sh`; it refuses an unapplied mutant). Controls: the unmutated copy prints `ALL 842 FEATURE CHECKS (surface) PASSED` (rc 0) and `ALL CARD CHECKS PASSED` (rc 0).
- P1, `process_plant._sink_ports` lands the buffer's sink on `mid` on `two_tank_4way` (the A leg on the mid-port pipe). At the head: KILLED by the new census (`[['d12-installs F', 'd12-installs F - cooling', 'd12-installs F - indoor']]`). At b22b0a73's checks: also red, through `P1: each layout's pipe graph names its valve kind, ports and Ts as drawn`.
- P2, `process_plant._add_return` returns the exchanger to `buffer_tank.bottom` (the bottom pipe). At the head: KILLED by the new census and by P1-a. At b22b0a73's checks: red only through P1-a (`unknown endpoint buffer_tank.bottom`).
- J1, the card's `processCouple` routes `dhw_tank.coil_out` into the bottom pipe's `j_inlet` T. At the head: KILLED, `process view (a): the owner's reference plant draws every hydraulics bullet (1-9)` plus the golden. At b22b0a73's checks: bullets 1-9 pass and only the golden is red. This is the failing-first gap the tightened bullet 5 closes.
- J2, `processCouple` moves `diverter.a` onto `buffer_tank.mid`. At the head: KILLED by bullets 1-9 plus the golden. At b22b0a73's checks: bullets 1-9 pass (the old `(top|mid)`) and only the golden is red. The tightened bullet 4 closes it.

## Null control

- **One tank, no coupling, default view: plans and goldens are identical to #4333's.** `GOLDEN_MODE=drift GOLDEN_REF=595d09f6aca0f1993bc7bfa9c44509eb2aa9daf6 PYTHONPATH=tests/hastub python3 tests/golden.py`. The ref is #4333's head merged with this head's origin/main, a local commit made because `golden.py` refuses a ref at another VERSION. Every one of 57 fixtures is unmoved: 37 print `is byte-identical to 595d09f6…`, the other 20 `may-drift … did not move here`, `config_flow` (the options-flow golden) included. Every claim this branch carried then reads STALE, which is what a stack that moves no fixture prints.
- **Gate against the merge base**: `GOLDEN_MODE=drift GOLDEN_REF=82fd691f54742ebb498b9e79363e1ec14a6a2eda` prints `NO UNCLAIMED DRIFT: 57 scenario(s)` and `NO STALE FIXTURE: 57 committed fixture(s)`. Only `config_flow` moves (4 leaves, #4333's `heat_pump_max_outlet_temp`), and it is claimed by #4333's own line. Before 56e7a0b9f5 the same run printed `8 STALE CLAIM(S)` (the six `coord_*` and two `legionella_*` claims main already carries), which is the control for that restatement.
- **Setup mode, and installs that never open the editor:**
  - Setup mode is byte-identical to the page an install without a plant gets (`process view switch: Setup is the default...`).
  - An install that never opens the editor writes nothing. `apply_topology` runs only on Save: test (e) counts exactly one call.
  - `plumbingDrawn(plant, {}) === plant` holds over every cell of `tests/plant_cells.py`.
  - A save naming no exchanger writes no `dhw_exchanger` key, and the plant reads `coil, typical` as before ("(g) null control" in `features_surface.py`).
- The checks' own controls (`process view controls`): a label moved onto a pipe is found by C1, and one dropped segment flow is found by the balance.

## D12 matrix

Population: every row below is a cell of `tests/plant_cells.py`. The rule that enumerates it is the D12 enumerator's installs, then layout × zones × wood × hot-water kind × buffer × valve, then the `minimal` and `two tank` bases × each toggle. 954 cells: `python3 tests/plant_cells.py | python3 -c "import json,sys;print(len(json.load(sys.stdin)))"`.

| axis rows | behaviour | check |
|---|---|---|
| one tank (every selectable non-two-tank layout) vs two tanks (`two_tank_4way`) | drawn complete and distinct; the coupling answers offered only on `two_tank_4way`, refused elsewhere | C1 and mass balance over every cell; `(e) plumbing editor census`; `(g) the plumbing answers are refused outside two_tank_4way` |
| coupling joined vs separate × inlet buffer_bottom vs joining_pipe (× wood coil) | the joined top pipe and the bottom Ts drawn; editing redraws exactly what the stored answer draws; Save sends only the changed key | `process view (a)` and its perturbations; `(e) … joining the tanks`, `(e) … moving the inlet`, `(e) … Save calls apply_topology` |
| buffer absent / probe only / small / large | drawn and balanced; the Stored tile is omitted without a return probe | C1, balance; `process view KPI: Stored is omitted...`; browser scenario `process_no_buffer` |
| hot water none / separate / separate + wood coil / combi × 4 kinds | the exchanger is offered and stored only on a separate tank, refused on combi or none; a combi draws none | census; `(g) the exchanger answer is refused on every tank but a separate one`; `(g) apply_topology stores the separate tank's exchanger answer` |
| secondary heat: wood tank, hybrid, room heat, masonry heater (and its lower zone), PV | drawn complete; masonry from #4333 now rides the shared table | C1 over the toggles; #4333's masonry checks in `features_surface.py` |
| valve throttling / absent; meter leg a / common; cooling; rooms | drawn; the run state from the meter only on flow | C1; `process view meter leg`; symbols |
| setup-process-view steps: Setup (default) / Process switch present (plant published) / absent (none published); editor present (admin, answer to give) / skipped (non-admin, or no answer on the layout) | Setup unchanged; the switch only with a plant; the editor only for an admin; the drawing identical either way | `process view switch: Setup is the default...`; `(e) plumbing editor: absent on a layout with no answer to give, and for a non-admin` |
| unanswered install | separate, buffer bottom, coil, each typical | `(e) plumbing editor: an unanswered install shows …` |

Not reached, as the designs state: potable draw (no signal), valve position feedback (no key), compressor frequency (an unpublished slot), price, units, era (neither the view nor the editor reads them).

## Figures

At the repaired head 9f9ac5e1f3 (origin/main 533daacf8a, 2026-12-20), the delta's scope from `closure.py select --diff b22b0a739556f4d0d85a56662601e3708ebcffcc`, run with `PYTHONPATH=tests/hastub`:
- `python3 tests/features_surface.py`: `ALL 842 FEATURE CHECKS (surface) PASSED` (841 at b22b0a73, plus the new census).
- `node tests/card.mjs`: `ALL CARD CHECKS PASSED` (at f44e331146; 9f9ac5e1f3 changes only a docstring in `tests/features_surface.py`).
- `python3 tests/doc_claims.py`: `ALL 476 checks PASSED`. At f44e331146 it printed `1 of 476 checks FAILED`, the comment ratchet that 9f9ac5e1f3 repairs.
- `python3 tests/plan_view.py`: `plan reason codes, price provenance and slot energy OK`.
- `node tests/card_drift.mjs`: `card_drift: 49 state(s) moved and claimed, 1 identical`.
- `python3 tests/entities.py`: `ALL 3238 ENTITY CHECKS PASSED`.
- `PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` at 9f9ac5e1f3 ran every code step `ok` or `skip`. It printed `CI PREDICT: no closures, fast, governance or instrument red predicted against d178aa90ce4a` and `merged structure: STRUCTURE RATCHET PASSED (... HEAD merged with origin/main)`, with one WARN, the 99 unpinned sites (`## Unpinned sites`). The harness stopped that run at its 30-minute background limit before the body steps. The body steps were then re-run with `PREPR_SKIP_CODE=1` on this text-only delta (`## Friction`).

Earlier heads:

- Gate scope: `python3 tests/closure.py select --diff 82fd691f54742ebb498b9e79363e1ec14a6a2eda --workdir $D` prints `MODE: FULL` (reason: `tests/closure.py changes the gate itself`, P2's `NOT_A_TEST` entry for `plant_cells.py`). Under fixer.md step 5 that scope is CI's, not reproduced locally. Scripts run at this head with `PYTHONPATH=tests/hastub`:
  - `python3 tests/features_surface.py`: `ALL 841 FEATURE CHECKS (surface) PASSED`.
  - `node tests/card.mjs`: `ALL CARD CHECKS PASSED`.
  - `node tests/card_drift.mjs`: `card_drift: 49 state(s) moved and claimed, 1 identical`. Before dd10cf5932 it printed `card_drift: 49 problem(s)`, all `DRIFT … (unclaimed)`, each diff confined to the `<style>` lines.
  - `python3 tests/golden.py` (drift, merge base): see `## Null control`.
  - `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
  - `node tools/policy/brief_lint.mjs`: rc 0.
  - `tests/entities.py`, run by `./tests/derive_closures.sh --single tests/entities.py` at d3ecaca5dc: `done tests/entities.py (exit 0)`, with the closure updated to read `tests/plant_cells.py` (c36cee9c3d). Two earlier runs at this stack's merged head refused:
    - at dd10cf5932, exit 1;
    - at 56e7a0b9f5, `4 of 3228 ENTITY CHECKS FAILED` (`--record-only`, output kept). All four failures are the features.py freeze: `tests/features.py has 106227 lines, above the 106226 tests/features_frozen_budgets.json records`, P3's `_ET_KEYS` line. d3ecaca5dc folds it: `features_freeze.tree_refusals` returns 0 refusals at the head and 1 before the fold. The features.py block reading `_ET_KEYS` (`features_block.py 'R.section("exception translations (D10-17, #217)")'` to the next section) prints `ALL 33 FEATURES BLOCK PASSED`.
  - The three `R11 N-confounded-learner barrier` checks that BLOCKED.md named (P3's seat at cc2ccc3f4f) pass at this head. A harness exec'ing the `R11-CL-CENSUS` block and that section prints 3 ok here, 3 FAIL at cc2ccc3f4f (`probe-missing: flow_lift.py::CouplingShare.advance_wood lacks 'advance_wood' in features_model.py`), and 3 ok at #4333's head. The merge with #4333 brought the probe.
  - `python3 tests/closure.py selftest`: `ALL 118 closure shrink pins PASSED`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` at the head: `PRE-PR: af0444be086ec32b511f7206e2ccda397fc9193c 00000000000000000 rc=0`; every step `ok` or `skip`, with one WARN: the 131 sites the diff adds three-dot, each answered under `## Unpinned sites`. CI predict printed `CI PREDICT: no closures, fast, governance or instrument red predicted against 82fd691f5474`. The previous run at the same head refused only on the body (the raise-justification score line and the per-site list), both repaired in this text.
- Architecture: `python3 tools/audit/archscore/score.py --diff b6ef3c1abfd429c1a32d2b95c03d62b27bfcb668` (this stack alone) prints `Architecture score: dS +0.0000 NULL`. Three-dot against 82fd691f54 it prints `dS -0.0017 WORSENS (inadmissible: coord_footprint 2518->2521)`. The same command in a tree of #4333's head merged with origin/main (595d09f6) prints the identical line, so the rise is #4333's.
- Vacuous probe (`proto/vacuous-probe`'s `vacuous_probe.py --repo . --head HEAD --base b6ef3c1abfd429c1a32d2b95c03d62b27bfcb668 --body <this body>`): `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0`.
  - Against 82fd691f54 the same probe prints `FAIL … rule C 26`. Each of those 26 lines (coordinator 3, dhw_charges 1, dhw_planner 11, external_heat 1, flow_meter 1, heat_price 1, services 1, thermal_model 7) is present verbatim at #4333's head (`git show b6ef3c1a:<file> | grep -xF <line>`: 26 of 26), so they are #4333's to answer.
- Structure budgets at f44e331146, three-dot against the merge base: `git diff d178aa90ce4ad9a666273a0e4bc2c5c486c63201...HEAD -- tests/structure_budgets.json` prints `class_excess_loc` 16409 -> 16440, `max_class_loc` 7439 -> 7443 and `module_excess_loc` 21492 -> 21587, which is #4333's raise. `git diff b6ef3c1abfd429c1a32d2b95c03d62b27bfcb668...HEAD -- tests/structure_budgets.json` (#4333's head is an ancestor) prints `module_excess_loc` 21589 -> 21587 and `recorded_at` 734967f4b4 -> 82fd691f54. That is main's re-recording, brought by this branch's merges of main, and a decrease; no commit of this stack writes the file. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Raise justification

This stack raises no budget: against #4333's head b6ef3c1abfd429c1a32d2b95c03d62b27bfcb668, `tests/structure_budgets.json` moves only by main's re-recording (`module_excess_loc` 21589 -> 21587, a decrease; `## Figures`). Three-dot against the merge base d178aa90ce the diff carries #4333's raise (`class_excess_loc` 16409 -> 16440, `max_class_loc` 7439 -> 7443, `module_excess_loc` 21492 -> 21587), justified in #4333's body and approved at #4333's head under mandate 7761231887 (scope all). It leaves this diff when #4333 merges.
Budgets raised: none by this stack; the three-dot raise is #4333's.
Payments tried: by this stack's own parts, each measured and taken, so neither part moves a row:
- P3 moved the exchanger vocabulary and its tank rule out of `const.py` and `services.py` into `process_plant.py` (`module_excess_loc` 21608 -> 21603, `const_modules_over_50` 5 -> 4).
- P3 moved the two refusals into `services._refuse_plumbing` (`functions_cc_over_15` 26 -> 25).
- P3 folded the card's save path into `SetupPage.applyTopology` (`card_clone_copies` 102 -> 100).
- P2 paid `card_dead_definitions` 0->2, `card_clone_copies` 100->108 and `card_rule_copies` 67->75 through `topoSlot`, `processPart`, `processOrder`, `processLift`, `processPositive`, the stroke CSS reading `PROCESS_STROKES`, and the balance reader moved to the test.
This stack alone (`score.py --diff b6ef3c1abfd429c1a32d2b95c03d62b27bfcb668`) reads dS +0.0000 NULL. The three-dot figure below is #4333's `coord_footprint 2518->2521`, reproduced identically in #4333's head merged with origin/main (595d09f6).
Architecture score: dS -0.0017 WORSENS

## Architecture score

`score.py --diff b6ef3c1abfd429c1a32d2b95c03d62b27bfcb668` at the head: `dS +0.0000 NULL`. The three-dot `coord_footprint 2518->2521` is #4333's (`## Figures`, reproduced at #4333 merged with main).

## Unpinned sites

- Python, this stack's own sites: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base b6ef3c1abfd429c1a32d2b95c03d62b27bfcb668 --scripts tests/features_surface.py` at d3ecaca5dc printed `PIN KILLED -- 7 new unpinned site(s)` and then `PIN KILLED: 7 pinned, 0 left unpinned`, with its null control (`process_plant.py:44 NULL_COMMENT survived tests/features_surface.py`). The seven `killed_by` rows (`process_plant.py` `_add_dhw` BOOLOP x2, `dhw_answers_refused` GUARD_OFF and RETURN_DEL; `services.py` `_refuse_plumbing` BOOLOP, GUARD_OFF x2) are committed in af0444be08. Every site this stack adds is pinned.
- #4333's sites (three-dot against origin/main): at 9f9ac5e1f3 prepr's step 6d lists 99 (`ci_predict.py --base origin/main`, the `ADDED UNPINNED` lines). Each site's line text is present verbatim at #4333's head: `git show b6ef3c1a:<file> | grep -xF <line>` matches 99 of 99. Null control: the same grep for this stack's own `CONF_DHW_EXCHANGER = "dhw_exchanger"` prints 0. None of the 99 is this stack's. Each is dispositioned "pinned by mutation-autofix" (ci-autofix.md; its lane mutates `custom_components/`, which holds every site), as #4333's body dispositions them, and each leaves this diff when #4333 merges.

- custom_components/heatpump_optimizer/coordinator.py:4551 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_planner.py:1453 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_planner.py:1745 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_planner.py:1758 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:43 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:176 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:176 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:178 CLAMP_DROP*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:183 CLAMP_DROP*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:183 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:293 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:293 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:138 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:139 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:144 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:175 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:177 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:177 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:183 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:185 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:198 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:209 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:212 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:212 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:225 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:233 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:237 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:257 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:260 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:267 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:268 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:272 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:272 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:274 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:274 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:278 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:286 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:425 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:427 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:427 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:428 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:428 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:430 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:443 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:443 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:459 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:461 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:463 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:465 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_meter.py:351 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_meter.py:351 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_meter.py:353 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/optimizer.py:1244 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/process_plant.py:313 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2271 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2535 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2616 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2618 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2694 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2705 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2705 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2712 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2719 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2720 CLAMP_DROP*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2721 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3400 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3400 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3658 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3658 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3658 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3659 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3660 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3716 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:4384 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:4484 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:38 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:46 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:46 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:49 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:49 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:55 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:70 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:75 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:75 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:76 CLAMP_DROP*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:77 CLAMP_DROP*3: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:77 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:83 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:96 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:96 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:105 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:118 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:118 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:120 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:124 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:136 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:136 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:138 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:138 RETURN_DEL: pinned by mutation-autofix
- The card's added lines are not drawn by `mutant_run.py` (Python only). Each is pinned by the named `tests/card.mjs` check its hand mutant turns red (`## Mutation proof`, 13 of 13 killed), and the listeners by the card's own census ("the census drove a listener from every addEventListener site").

## Group carries

R11-OWNER-SETUP-PROCESS-VIEW (P2's carries, by 0-based index):
- Carry 0 (owner topology-population order): every cell `tests/plant_cells.py` generates draws complete and distinct (C1), on P1's vocabulary. `plant.rooms` is not drawn. Carry: dismissed: rooms are probe entity ids, no D12 axis of the design's matrix draws them
- Carry 1 (pipework settings in the setup tab): built by two-tank P3 in this PR (the plumbing editor). Carry: dismissed: built in this diff
- Carry 2 / Carry 5 (ten `_FANOUT` roles, e8d8bad2 / 93ed3cfb): built on main by R11-OWNER-ROLE-SLOT-PICKERS-P3, #4374, merge 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34. The roster at handoff/audit-r11-roster 063a032bcd66dea46183c82204cc1809ab8f2ee5 tags both items `[implemented: 346ae68de9…]`. Measured: `git grep -c _FANOUT 346ae68de9~1 -- tests/entities.py` prints 11; at this head the same grep matches nothing; `git merge-base --is-ancestor 346ae68de9 HEAD` exits 0. Carry: dismissed: built by #4374 (346ae68de9), an ancestor of this head
- Carry 3 (a51a4999, the coupling template's readings): built, acceptance (a) bullets 1 and 5 with their perturbations. Carry: dismissed: built in this diff
- Carry 4 (13728cd3, P2): built: (b1)-(b3), C1, symbol presence, control (4), the null controls, `tests/plant_cells.py`, and the browser scenarios `process_owner` and `process_no_buffer`. Carry: dismissed: built in this diff
- The hot-water exchanger answer (jacket against coil): P2 drew the typical coil for want of a key; P3 in this PR stores and draws the answer (two-tank Carry 3 below). Carry: dismissed: built in this diff
- P1's vocabulary lands the diverter's A leg at the buffer's top port, not a T on the mid-port pipe, and the exchanger return at the heat-pump inlet, not the bottom pipe's T, as the owner's reference plant has them; the view draws the vocabulary. Built in f44e331146: the census over all 731 diverter cells, plus card bullets 4 and 5, with mutants P1, P2, J1 and J2 killed (`## Mutation proof`). Carry: dismissed: built in this diff

R11-OWNER-TWO-TANK-COUPLING-COP (P3's carries, by 0-based index, `dev/programme/rosters/wave-r11-groups.json`):
- Carry 1 (owner ruling 2026-12-15, the plumbing answers on the setup tab, saved through `apply_topology`): built: the editor, test (e) and its census, the null control. Carry: dismissed: built in this diff
- Carry 3 (from r11-owner-setup-process-view-p1, item c1896141, the stored hot-water exchanger answer): built: `dhw_exchanger` validated, stored, refused off a separate tank, drawn by `process_plant._add_dhw` and edited on the setup tab. Carry: dismissed: built in this diff
- Carry 5 (from r11-owner-two-tank-coupling-cop-r4-1217, item 7667dca2, P3 after P2): this part, stacked on #4333. Carry: dismissed: built in this diff

## Red checks

Owed set: `python3 tools/audit/seat/merge_train.py owed-reds` at this head. Reds read from CI at the previous head 37cb3cce316379dcf9ad06a43545fd2c86bdbae5 (check-runs API), answered for this head:
- **Stacked predecessor: #4333** (open, unmerged). Every red below that reads #4333's lines is that PR's own red until it merges.
- `tests / closures`: red at 37cb3cce on `closure.py no-copies` (`COPY-CLAIMED tests/config_flow_steps.py defines 'DHW_ANSWERS'`), repaired in 1d6bd6688b (`## Head`). Cheaper detector: `python3 tests/closure.py no-copies` runs in under a second and prepr.sh runs it; it was not run at the merge that introduced the production name. Already built (defect-root-cause.md's own example); no further one owed.
- `tests / mutation`: red at 37cb3cce on #4333's unpinned sites until `mutation-autofix` pins them (ci-autofix.md); this stack's 20 drawn mutants each print `PROOF`. No cheaper detector: prepr's step 6d predicts it locally.
- `tests / coverage-ratchet`: red at 37cb3cce, as at #4333's head (`FAIL every module >= 95.0 %  (1 below)`); not re-measured locally (CI-only lane). No cheaper detector: the coverage lane is the gate that measures it.
- `arch-score / arch-score`: predicted red three-dot, `coord_footprint 2518->2521`, #4333's (`## Figures`); this repair adds no production line beyond the import union. No cheaper detector: the gate's own instrument ran locally before the push.
- `budget-raise-gate / budget-raise-gate`: red until the owner approves at the head, for #4333's raise of `tests/structure_budgets.json` (three-dot against origin/main); this repair moves no row (`STRUCTURE RATCHET PASSED` at 27cefbc4b5 merged with origin/main). No cheaper detector: the gate is the approval itself.
- Not owed (outside the set): `tests / replay`, `tests / nightly-ha (stable)`, `tests / nightly-ha (floor)`, `tests / nightly-status`.

## Forward-carry

none

## Friction

- dev/governance/roles/fixer.md: cost: the scoped prepr at 9f9ac5e1f3 needed more than 30 minutes (`ci predict` alone took 882 s). The harness's default background limit stopped it after the last code step (`diff mutants`, skipped with `MUTANT_CMD` unset), so the body steps ran again under `PREPR_SKIP_CODE=1`. That is a text-only delta since a code lane that finished. Carry: dismissed: a seat-environment limit, met by re-running with a longer limit; no tree change
- dev/governance/rules/gate-scoping.md: cost: prepr.sh ran with `PREPR_SKIP_CLOSURES=1` (the brief's ruling, triage s6-batch194 P616), so no `derive_closures.sh --single` re-derivation ran at the merge; `tests/closures.json` holds both parents' closures merged as sets by the ledger driver, and closures-autofix covers the pull request. Carry: dismissed: the ruling names closures-autofix as the repair path.
- CLAUDE.md: cost: under `GATE_SCOPE=full` in this container `tests/golden.py` runs `GOLDEN_MODE=strict` and prints `56 of 57 GOLDEN SCENARIOS CHANGED` against the recorded fixtures; the same command at bare origin/main 346ae68de9 prints the same `56 of 57 GOLDEN SCENARIOS CHANGED` (rc 1), so it is this environment against the recorded fixtures, not this diff (CLAUDE.md rule 3: drift mode, which passed, is the check). Carry: dismissed: environment-recorded fixtures are only reproducible on the canonical environment; no seat action.
- dev/governance/rules/gate-scoping.md: cost: `derive_closures.sh --single` deletes the recorded script's output on a failed run and prints only `exit 1`, so a refusal costs one ~45-minute re-run with `--record-only --out-dir` just to read which checks failed. Here the cause was the features.py freeze, which `features_freeze.tree_refusals` reports in under a second. Carry: dismissed: one instance this round; the freeze check is already in entities.py, and a pre-derive run of `features_freeze.py` is the seat's own step.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.



