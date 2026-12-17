R11-OWNER-SETUP-PROCESS-VIEW, part P1 only (orchestrator ruling on handoff-wip/r11-owner-setup-process-view eed8522f: option (c), the approved design's own split, design f60a68b943 section 1, verdict 62e1ec56). `describe_setup` gains an additive `plant` key: parts, ports, pipes, junctions, rooms, `meter_leg`, `estimate` and `templates`, pure over config and the model's own `ThermalParameters`. Every pipe names the `layout_edges` edge it implements; a part no edge names is a `via` on such a pipe or `host`ed by a part that is. No P2 surface (card, geometry, KPI strip) is built.

Was stacked on #4321 (R11-OWNER-TOPOLOGY-ROLE-SLOTS), now on main (d42a3b3010), merged into this branch with origin/main. Files #4321 also touched that this diff changes: `custom_components/heatpump_optimizer/topology.py` (one import, one key in `describe_setup`'s return), `tests/golden/claimed_drift.txt` (the six `coord_*` claim lines #4321 added, extended with `; setup_topology.plant added`, plus one paragraph), `tests/entities.py` (one `wood_furnace_on` disposition for `process_plant.py::_add_hosted`, one `_EC_RESIDUAL` entry for `process_plant.py`). The design requires the first two; the registries require the third.

Placement: the design names `topology.py` as owner of "a pure function over config called from `describe_setup`". The function lives in a new module, `process_plant.py`, called from `describe_setup`: `topology.py` is past the module size threshold (`module_excess_loc` sits at its cap in `tests/structure_budgets.json`), so the same function inside it raises that metric, and the plant vocabulary is a concept of its own (fixer.md step 17, one owner per concern). Raised here, not a change to the contract the design states.

Buffer absence, departure from section 2's predicate, forced and raised: the design reads absent as "`CONF_BUFFER_TANK_VOLUME` is not in the options and the probe is unset". The options flow cannot keep that distinction: `config_flow._ABSENT_FALLBACKS` lists the volume, so an untouched page drops a posted default and an absent volume and the stored default are one state, which `tests/config_flow_steps.py`'s `absent_fallbacks_are_proven` asserts (it went red, 2 of 923, on the first cut, which read the raw key). So absent here is "no probe and the model's default volume". Consequence: a real tank of exactly the default volume with no probe reads absent; giving it a probe or any other volume reads it as a vessel. The alternative, moving the volume to `_ABSENT_IS_NOT_DEFAULT`, lost: an untouched options save would then store the default and turn every no-buffer install into a small buffer.

Keys that exist at this head only: no tank-coupling, heat-pump-inlet or hot-water-exchanger key exists (the coupling group R11-OWNER-TWO-TANK-COUPLING-COP has not handed off). So `templates.coupling` on `two_tank_4way` is the design's missing-key reading, `{"tanks": "separate", "typical": true}`, and a separate DHW tank's `exchanger` is the design's missing-answer reading, `coil` with `typical: true`. Moved to P2 or to the coupling group (see Forward-carry): acceptance (a) and its perturbations, acceptance (b1)-(b3), C1, C2, C2-s, symbol presence, control (4), the card null controls, the `card_browser.mjs` screenshots, the per-cell `plant` fixture export (its one consumer is P2's `tests/card.mjs`), and the P1 additions that need a stored exchanger answer (offered only with a separate tank, refused by `apply_topology` otherwise).

## Head

Measured at d9dd6098259f89bf8b5c1e530ae8a450b1306260, merge base origin/main d42a3b30101a6147b61f17f05038748840878869, 2026-12-17T13:25Z. Repairs since the previous head 76a8bde6c6:
- merged origin/main d42a3b3010 (#4325, the v10.4.15 stamp, #4321), a merge, not a rebase; `git merge-tree --write-tree` rc 0, the claim-file and closures drivers resolving `tests/golden/claimed_drift.txt` and `tests/closures.json`. Of the files both sides touched, only `tests/closures.json`, `tests/entities.py`, `tests/features_surface.py` and `tests/golden/claimed_drift.txt` differ from main after the merge, each by this diff's own hunks (read in the merged artifact). This clears body_push's PREDICTOR refusal (`AGREEMENT UNMERGED`): `ci_predict.py` now prints `no closures, fast, governance or instrument red predicted against d42a3b30101a`.
- `process_plant.py`'s buffer-absence docstring split into shorter sentences: against the new base the 40-word comment ratchet read `long units 2259 -> 2260` (`python3 tests/comment_ratchet.py`, the one new `LONG` row being that sentence in a `--show` diff base vs head); now `2259 -> 2259`, `comment_ratchet: OK`. Line count unchanged, so every mutation site below keeps its line.

## Mutation proof

Killing check: `PYTHONPATH=tests/hastub python3 tests/features_surface.py`, the `surface` seam script that `dev/audit/harnesses/features_freeze.py`'s module table homes `process_plant.py` in (no row names it, so the default seam). Its section "R11-OWNER-SETUP-PROCESS-VIEW P1: describe_setup's plant, the process view's vocabulary" holds the 8 checks; `tests/features.py` is byte-identical to #4321's head (the freeze refused the block there first).

Failing first: the checks run with `process_plant.py` removed and `topology.py` at 64bd3ba2a5 stop at `ImportError: cannot import name 'process_plant'`.

`python3 tools/audit/seat/mutant_run.py --diff 173db73555...HEAD --path custom_components/heatpump_optimizer/process_plant.py --cmd '<the block, then in tests/features.py>'` at b4b969c7ac drew 140 mutants of the module and printed no `SURVIVED` line (the driver prints only survivors; its first run on an earlier head printed 26, each answered by the pipe-graph, rooms, hosted-part and duplicate-pipe checks now in the section).

Probes at this head (re-run after the merge), each `--probe --diff d42a3b3010...HEAD --mutant '<site>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'`:
- PROOF custom_components/heatpump_optimizer/process_plant.py:63 CMP_BOUND: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/process_plant.py:253 CMP_BOUND: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/process_plant.py:291 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit

The design's named perturbations, by hand at this head, each run of the killing check and reverted:
- drop the cooling part: `FAIL ... P1-a: every cell's plant is distinct and complete` (1 of 776 failed)
- buffer pass-through mapped to absent: `FAIL ... P1-a: the buffer's presence follows its four predicates` (1 of 776)
- `meter_leg` hard-coded `"a"`: `FAIL ... P1: meter_leg follows heat_meter_sees_dhw` (1 of 776)
- exchanger default `jacket`: `FAIL ... P1: a separate tank with no exchanger answer reads coil, typical` (1 of 776)
- the added `describe_setup` line (HAND-OWED, not drawn) replaced by `"plant": {}`: `KeyError: 'parts'`.

Vacuous probe (round note, `proto/vacuous-probe`): `python3 vacuous_probe.py --repo . --head HEAD --base d42a3b3010 --body BODY.md` prints `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0`.

## Null control

- Inert edit: each probe above reports the killing check green on an inert edit (`green on the head and on an inert edit`).
- Every key of `describe_setup` other than `plant` is unchanged: the six `coord_*` captures were recorded at the head and only `setup_topology.plant` spliced into the committed files; a leaf-by-leaf comparison against `git show 173db73555:tests/golden/<name>.json` reads `moved 0` for all six, `added outside plant 0` for all six. Had any other leaf moved, `moved` would be non-zero (a full `--record` here did move battery and `slots` leaves, which is why it was not committed).
- An install that sets none of the plant's optional keys gets the same `plant` as before any of them existed: no stored key is added, so options are untouched.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_surface.py` at the head: `ALL 785 FEATURE CHECKS (surface) PASSED` (776 before the merge; main's merged sections add the rest), 8 of them this section's; P1-a reports its cell count in its own label (the 22 `enumerate.py d12-installs` installs, plus the product of 4 selectable layouts x 2 zone levels x 2 wood levels x 7 hot-water levels x 4 buffer levels x 2 valve levels, plus the minimal and two-tank bases each alone and with each of 6 toggles, plus the 5 catalog layouts through `describe_plant`). Null control: any cell failing prints its label and problems in the detail.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. A first cut failed `functions_cc_over_15 27 > 25` and then `duplication_copies 4 > 3`; both were paid by splitting `_add_parts`/`_add_pipes` and passing one ports tuple, not by a raise.
- `python3 tests/structure.py` on the merged head: `STRUCTURE RATCHET PASSED`, `module_excess_loc 21641 <= 21641` (the merge driver's predicted `21626 + both deltas = 21641`), no budget re-recorded.
- `python3 tools/audit/archscore/score.py --diff d42a3b30101a6147b61f17f05038748840878869`: `Architecture score: dS +0.0000 NULL` (this diff alone, on the merged head). A first cut read `dS -2.1517 WORSENS (duplication_copies 10->12)`: two clone classes in `process_plant.py` (`_tank_draw_port`/`_tank_return_port`, `_add_parallel_zone`/`_add_return`), paid by one `_tank_port(side)` and one `_Builder.tee`.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all d42a3b3010` at the merged head: `NO UNCLAIMED DRIFT: 57 scenario(s)`, `NO STALE FIXTURE: 57 committed fixture(s)`, rc 0; the six `coord_*` claims read `4 leaves moved (... ; setup_topology.plant added)`. Null control: before the splice the same command printed `6 COMMITTED FIXTURE(S) ARE STALE`, on `setup_topology.plant` paths only, rc 1.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` at the merged head: `ALL 930 checks PASSED` (923 before the merge). Null control: the first cut, which read the raw volume key, printed `2 of 923 checks FAILED` (`absent_fallbacks_are_proven`).
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at the merged head: `ALL 3128 ENTITY CHECKS PASSED`, rc 0. Before the merge it read `1 of 3122 ENTITY CHECKS FAILED` (the deployment-shape closure check reading its own recorded closure, repaired by re-deriving it). Before the first cut's repairs it printed 10 failures: the module map, the `wood_furnace_on` P2 owners seam at `process_plant.py::_add_hosted`, the entry-read classification of `process_plant.py`, and the `tests/features.py` freeze arms.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` at the head: `ALL 474 checks PASSED`. Null control: on the merge commit before the docstring split it printed `1 of 474 checks FAILED`, the comment ratchet `long units 2259 -> 2260`; at origin/main d42a3b3010 it prints `ALL 473 checks PASSED`.

## D12 matrix

Axes the change reaches, each row driven by the block (the P1-a product, or the named check):

| axis | levels | check |
|---|---|---|
| buffer | absent (no probe, default volume, stored or not) / probe only -> small / default volume + probe -> small / under `BUFFER_STORE_MIN_VOLUME` -> small / at the minimum, no valve -> pass_through / large + valve -> store | presence check (9 rows, each edge) and P1-a (4 levels) |
| mixing valve | absent / 3-way / 4-way on `two_tank_4way` / slab shunt (catalog only) | P1-a, pipe-graph check |
| layout | the 4 selectable layouts x valve x zones; slab shunt through `describe_plant` | P1-a, pipe-graph check |
| secondary heat | none / wood (tank + boiler + charging pump) / external room heat with wood off / hybrid (series on the HP supply) / PV (hosted) | P1-a expected-part rule, toggles |
| DHW | none / separate + diverter / separate + wood coil / combi x 4 types | P1-a, exchanger check, legs check |
| zones / emitters | one / two (parallel behind one T); emitter from `zone_emitters` | P1-a, pipe-graph check |
| cooling | none / `heat_pump_mode_entity` set and `no_cooling_circuit` false | P1-a toggle |
| heat meter | `heat_meter_sees_dhw` off -> `a` / on -> `common` | legs check |
| room probes | none / one string / list with blanks | rooms check |
| control surface, optional sensors | not read by `plant` (P2's flow model reads them) | n/a: unreached by P1 |

Null control for the matrix: the golden row above (0 moved leaves outside `plant`).

## Unpinned sites

`python3 tools/pr/ci_predict.py` at the merged head names the same 46 sites (its list sorted and diffed against the list below: no difference). `python3 tests/mutation_table.py --pin-killed --base origin/main`, before `tests/features.py`'s closure was re-derived: `PIN KILLED: nothing to pin`, every `process_plant.py` site `no recorded closure reaches` it. After the re-derivation it names `46 new unpinned site(s)` over 4 files, driver `tests/features.py`, null control `process_plant.py:42 NULL_COMMENT survived every driver`; each mutant runs the whole of `tests/features.py`, so the local run was stopped at its 110 s bound. Disposition for all 46: pinned by mutation-autofix, whose lane mutates `custom_components/` (every site is under it). The diff's own mutants are already killed by the block (Mutation proof: 140 drawn, 0 survived).

- custom_components/heatpump_optimizer/process_plant.py:61 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:61 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:63 CMP_BOUND: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:63 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:65 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:71 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:76 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:78 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:101 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:109 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:109 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:111 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:113 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:113 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:115 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:120 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:122 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:131 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:133 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:135 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:140 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:142 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:144 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:147 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:153 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:157 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:167 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:168 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:175 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:191 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:191 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:193 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:195 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:195 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:203 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:206 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:226 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:228 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:242 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:247 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:248 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:253 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:253 CMP_BOUND: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:253 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:288 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)
- custom_components/heatpump_optimizer/process_plant.py:292 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); killed locally by tests/features_surface.py (see Mutation proof)

## Architecture score

Architecture score: dS +0.0000 (this diff against d42a3b3010; command in `## Figures`).

## Red checks

Predicted by `tools/pr/ci_predict.py` at the head (no pull request exists yet):
- `tests / closures`: none predicted at the head. The first cut read UNDER-SCOPED `process_plant.py` (a new module imported by `topology.py`) on 31 scripts; each closure is re-derived in this diff with `derive_closures.sh --single`, and `tests/entities.py`'s by `--record-only` then `closure.py merge --partial --allow-failures`, because its one failing check is the deployment-shape check that reads its own closure. Cheaper detector: `ci_predict.py` already predicts it locally in `prepr.sh` (under a minute); none cheaper exists.
- `tests / mutation`: the 46 added sites under `## Unpinned sites`, each pinned by mutation-autofix. Cheaper detector: `ci_predict.py` predicts them locally; none cheaper exists.

- `governance / wave-script`: the previous head's predicted `AGREEMENT UNMERGED` (head did not merge into 9700a28d8b56); cleared by merging origin/main, none predicted now. Cheaper detector: `body_push.sh`'s predictor caught it before any CI run; none cheaper exists.

#4321's own reds (formerly listed here while it was stacked) are on main's history now, not this diff's.

## Forward-carry

- Carry 0 (owner order 2026-12-15, the topology cannot express the supported population): built in P1. `plant` expresses each named gap that has a configuration key: (1) no buffer (`presence: absent`, the header pair) and a small one; (2) generic external heat without a wood tank (`room_heat_source`); (3) PV; (4) the cooling circuit; (5) the hybrid series source (a `via` on the heat-pump supply); (7) the combi store types; (8) room lists. Its control is the P1-a check, over every `enumerate.py d12-installs` cell and every D12 axis level, with the cooling-drop perturbation red; its null control is the golden row (every `edges` byte-identical). Not built: (6) the masonry heater has no key (the design maps it to `room_heat_source` when R11-OUTSIDE-WOOD-MASONRY-HEATER lands it), and (9) port-level plumbing is Carry 1's. Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER
- Carry 1 (owner ruling 2026-12-15, plumbing answers on the setup tab): not built here; the approved design gives it to the coupling group (section 7, "Carry 1 goes to R11-OWNER-TWO-TANK-COUPLING-COP"), and P1 reads its missing-answer defaults (`templates.coupling`, `exchanger: coil, typical`). Carry: R11-OWNER-TWO-TANK-COUPLING-COP
- Carry 2 (from #4321, item e8d8bad2, ten roles unpublished for `_FANOUT`): not built in P1, which publishes no slot; the roles are slot-table rows the P2 process view consumes (design section 7a). Carry: R11-OWNER-SETUP-PROCESS-VIEW
- The stored hot-water exchanger answer (jacket | coil, separate tank only, missing = coil), its `apply_topology` refusal on other tanks, and `plant`'s reading of it: the design's own carry item dhw-exchanger-answer. `plant` reads the missing default until it lands. Carry: R11-OWNER-TWO-TANK-COUPLING-COP
- The coupling template's joined/separate and heat-pump-inlet readings from the coupling keys, acceptance (a) and its perturbations (tanks separate -> 1, inlet at buffer bottom -> 5), and the coupling-key template read as a mutation target: they need the coupling keys. Carry: R11-OWNER-SETUP-PROCESS-VIEW
- P2 per the design's split: the card's process view, acceptance (b1)-(b3), C1, C2, C2-s, symbol presence, control (4), the card null controls, `card_browser.mjs` screenshots, and the per-cell `plant` fixture export. Carry: R11-OWNER-SETUP-PROCESS-VIEW

## Friction

pin-killed: cost: each of the 46 sites drives the whole `tests/features_surface.py` and its seam siblings, so the coordinator's before-handoff `mutation_table.py --pin-killed` cannot finish in a seat; the same pins are mutation-autofix's in CI. Carry: dismissed: the CI lane covers it
closure-derive: cost: a new production module reached only through `topology.py` read `MODE: FULL`, then UNDER-SCOPED on 31 closures; re-deriving them one script at a time under strace took about three hours of this seat (`tests/entities.py` about 40 min, twice). Carry: dismissed: the cost is the documented closure-derivation path

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
