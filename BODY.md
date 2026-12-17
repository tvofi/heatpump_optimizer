Owner order 2026-12-15 (R11-OWNER-TOPOLOGY-ROLE-SLOTS): `topology.describe_setup()` publishes a `setup_topology` slot for each optional entity role the brief names, so the card and any dashboard adopt a reading the moment an install assigns it. `topology._SLOTS` gains eleven rows: the brief's ten, plus `house_supply_temp_entity`, the sibling of the house return, read by the same `flow_meter` house-circuit balance. `ASSIGNABLE_KEYS` (the `assign_entity` schema) and `POSITION_PLACES` derive from `_SLOTS`, so the service and the picker follow.

- **Places.** Every row is homed on a place the card's setup page already draws, so `POSITION_PLACES` is unchanged: same nine places, and no saved box position can be refused (#546). The card has no "elsewhere" group; a slot homed on an undrawn place would never render.
  - `heat_pump`: loop flow, supply, return, heat output, duty.
  - `upper_zone`, the house box every layout draws: house-circuit flow, supply and return, space-heating circulation pump.
  - `mixing_valve`: the set-point write target.
  - `dhw_tank`: the hot-water circulation pump.
- **Smart-write gate.** The valve's write target shows only in `smart_write`, the one mode `coordinator._command_valve_target` writes it in. Any other throttling mode would offer a control nothing drives.
- **Domains and labels.** Each slot accepts exactly the domains its options-flow picker offers: those pickers now read `topology.ASSIGNABLE_KEYS[key]`, keeping their device-class narrowing. Labels are translated in all five `_TRANSLATIONS` tables.
- **Docs.** The documented `assign_entity` key list is regenerated from `ASSIGNABLE_KEYS`.
- **Control register.** `tests/entities.py` holds `_UNPUBLISHED_ROLES`, a register of every entity role that is deliberately unpublished, with its reason. The role set is the union of two rules: every `EntitySelector` row of `config_flow._OPTION_FIELDS`, and every `const.CONF_*_ENTITY`/`_ENTITIES` name. That set must equal `ASSIGNABLE_KEYS ∪ _UNPUBLISHED_ROLES`, disjointly. Dropping a `_SLOTS` row turns it red (see Mutation proof).

No mixing-valve position feedback key exists (`grep -rniE "valve_position|position_entity|mixing_valve.*position" custom_components tests tools` returns nothing). Adding one would add a stored option key, which this group's decoupling contract with R11-OPTIONS-FLOW-CONSOLIDATION forbids; see Forward-carry.

**D12 combination matrix** (pinned in `tests/entities.py`, "the added slots follow their places over all 256 D12 cells"). The cells are `itertools.product` of:
- zones: off, on;
- hot water: off, on;
- mixing valve: `none`, `manual`, `smart_read`, `smart_write`;
- wood furnace: off, on;
- buffer: 0 L, 500 L;
- lower emitter: floor, radiators;
- wood coil: off, on.

In every cell, each added slot appears iff a pre-existing slot shares its place, so the place is drawn; the write target additionally requires `smart_write`. An added slot publishes `entity: None` when unassigned and its own `ASSIGNABLE_KEYS` domains. Assigning every added key changes nothing but those slots' `entity` fields. A precondition check asserts that the matrix both draws and hides the hot-water tank.

Axes the change does not reach:
- Control surface (on/off, set-point, frequency, power) and cooling: `describe_setup`'s place map does not read them.
- Secondary heat by PV or generic external heat: no added slot homes at `outdoor` or `wood_tank`.
- Combi store: the `dhw_tank` place is gated on `dhw_enabled` alone, so a combi install draws the circulation-pump slot exactly as a separate tank does.

## Head

Repair at this head, `47f2c8fd9a7e69ba423113c79ef20a96a966ff66` (one commit on the merge-main head `9b868630e7b1390d364bdfc12557d462dad74dcf`; origin/main `2d8a4d093dd1c80de57d256f61254b739e57fd56`, 2026-12-17T10:26Z), answering the `mutation-vacuous` block on 64bd3ba2 (probe/rev-4321-cb406729). Delta 9b868630..47f2c8fd: `tests/entities.py` only; no production line changes.
- The D12 arm "the added slots follow their places over all 256 D12 cells" takes each added slot's place from `topology._SLOTS`, so a row re-homed or re-classed there moves its own expectation. A new arm, "each added slot sits at its literal place with its literal device class over all 256 D12 cells", compares `describe_setup`'s published `place` and `device_class` for each of the eleven `_ADDED_SLOT_KEYS` against a literal map (`heat_pump`: loop flow `volume_flow_rate`, supply/return `temperature`, heat output `power`, duty `None`; `upper_zone`: house flow `volume_flow_rate`, supply/return `temperature`, space pump `None`; `mixing_valve`: write target `None`; `dhw_tank`: VVC pump `None`), and presence against a literal per-place rule (`heat_pump`, `upper_zone` in every cell; `mixing_valve` only in smart-write; `dhw_tank` only with hot water). It also asserts the literal map's keys equal `_ADDED_SLOT_KEYS`.

### Previous repair

`6bf291d6c5f624565fcc6b8411a0ad0c5cfdfba6` merges the authored code head `ed27743c8e309740dc9821f48f4727f088d3b862`.

`d39ac3bce7119c1e9fc42fe567f0f8875255a88c` merges the authored code head `ed27743c8e309740dc9821f48f4727f088d3b862`.

Repair at this head, `ed27743c8e309740dc9821f48f4727f088d3b862` (merged origin/main 870a610b01925eacfc0f9cba97b60791ba08c83c, measured 2026-12-17 UTC), three commits on 7147ae74 (the third deletes the ledger row the move made stale; see Unpinned sites):

- `tests/harness_headers.py` failed 12 of 112 checks at 7147ae74 merged with main, and passed all 112 on origin/main alone. All 12 were one cause: `dev/audit/rounds/round4/D6/claims.py` C25's pattern `one of\s+the (\d+) assignable` allowed whitespace only before `the`; this PR's reflow of `docs/configuration.md` put a line break between `32` and `assignable`, so `re.search` returned None and the script exited 1 (AttributeError), and each of its eleven RESULT header rows read `printed=None`. The pattern now reads the count across any wrap, C24/C25's labels quote the document's count instead of a frozen 21 (C26's precedent in the same file), and the register `claims.md`/`claims.json` is regenerated. The dispatcher's list of a3..a16 checks was not reproduced: at this head every one of them reads ok.
- `tests/structure.py` failed three rows at the merge, each +1 (`methods_over_150` 15 > 14, `functions_cc_over_15` 26 > 25, `const_modules_over_50` 5 > 4), passing at 7147ae74 alone and at origin/main alone. All three are topology.py: `describe_setup` 151 LOC / cc 16 and the module's 59 const names, from this PR's write-slot filter (149 / 15 / 50 alone) plus main's second-heat-source summary (#4001; 144 / 14 / 48 alone). Paid by code, no budget moved: the filter becomes the predicate `topology._slot_driven`, and `_hybrid_setup_summary`, which reads only hybrid-source keys, moves to `hybrid_source.setup_summary` beside `refusal` and `configured`; `describe_setup` gates on `hybrid_source.configured`. Output is unchanged; nine hybrid const names leave topology.py.

### Earlier head

`7147ae744e5e37c992c9db0d6b70fe5ecf8934c4` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

292b600c24c5f9cf953b82ae8885382a0b8a21d4 (merge base 3efca419f5cf325ea99f6190ce0aa23aa48b92f3 = origin/main's tip at measurement, 2026-12-16). The figures below were re-taken at this head after merging origin/main. The first cut's head was f1116617, at base 7c4763c0.

## Mutation proof

- This repair, 22 hand mutants: every added `_SLOTS` row's place (heat_pump->upper_zone, upper_zone->mixing_valve, mixing_valve->upper_zone, dhw_tank->upper_zone) and device class (a class->None; None->"temperature"), one at a time in the worktree, each run through a driver that execs `tests/entities.py`'s block from `_ADDED_SLOT_KEYS` through the new arm. All 22 print `FAIL each added slot sits at its literal place with its literal device class ...`; the prior placement arm reads ok under all 22, which is the block reproduced. Among them the reviewer's m7 (`CONF_HOUSE_SUPPLY_TEMP_ENTITY` upper_zone->mixing_valve) and m5 (`CONF_FLOW_METER_ENTITY` `_FLOW`->None). Null control: the unmutated tree prints ok for all three arms (driver exit 0), and the file is restored byte-identical (`git diff --quiet` exit 0).
- Full `PYTHONPATH=tests/hastub python3 tests/entities.py` at this head and at 9b868630: 54 standing self-test FAIL lines each, the same set; the two that differ in text are the timing self-tests `a8:register_once` and `hb:positive_control` (measured values only).
- `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin` (0 new unpinned sites): the `_SLOTS` rows are not inventory sites, so the 22 kills are recorded here, not in the ledger.
- `vacuous_probe.py --head HEAD --base $(git merge-base origin/main HEAD)` printed `VACUOUS-PROBE: PASS ... rule A 0, B 0, C 0`.

### Earlier proofs

- H6 (this repair): `_slot_driven`'s body → `return True`, in a detached worktree at the repair head. `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `FAIL the added slots follow their places over all 256 D12 cells [off/False/manual/False/0/floor/False: mixing_valve_write_entity shown=True want=False; ...]`; unmutated, that line reads ok.
- Move (this repair): `topology.py:1260 LINE_REVERT` (back to `if config.get(CONF_HYBRID_SOURCE_ENABLED):`) and `topology.py:1261 LINE_REVERT` (back to `_hybrid_setup_summary(...)`), each by `mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --cmd 'python3 tests/features_surface.py'` with `PYTHONPATH=tests/hastub`: both print `VACUOUS ... rule A: killed by tests/features_surface.py, none of which the diff added or changed`. That is the move's intended proof, not a gap: the move keeps behaviour, so it adds no test, and main's #4001 checks on the published `hybrid_source` summary are what fail when the call site loses its target.
- C25 harness (this repair), null control: `docs/configuration.md` `one of the 32` → `one of the 31`, then `claims.py` prints `claims_false=1` and `FALSE C25 ... the count in that sentence is 31`; unperturbed, `claims_false=0`, `claims_true=123`. The patched `claims.py` on origin/main's doc (the unwrapped 21) also prints `claims_true=123`, `claims_false=0`.

`mutant_run.py --list --diff 7c4763c0...HEAD` draws no `LINE_REVERT` in topology.py: every added `_SLOTS` row and the smart-write gate are pure additions. So they are mutated by hand, re-run after the merge, each in a detached worktree at 2e1a1298, whose topology.py and config_flow.py are the head's, killed by `PYTHONPATH=tests/hastub python3 tests/entities.py`. The null run of the same command exits 0 with the suite's 54 standing self-test FAIL lines. The reds below are the lines beyond that set.

- H2: in `describe_setup`, `or p.mixing_valve_mode == mixing_valve.MODE_SMART_WRITE` → `or True` (topology.py:1100). Exit 1, "1 of 3118 ENTITY CHECKS FAILED". The `a8:register_once` and `hb:positive_control` lines this run and H4 also printed are timing self-tests outside that tally. A concurrent kernel sweep was loading the machine during both runs. `FAIL the added slots follow their places over all 256 D12 cells [off/False/manual/False/0/floor/False: mixing_valve_write_entity shown=True want=False; ...]`
- H4: delete the `(CONF_HOUSE_POWER_ENTITY, "heat_pump", "Whole-house power", _TEMP, _POWER)` row, the brief's "drop one row" perturbation, on a row whose picker does not read `ASSIGNABLE_KEYS`. Exit 1, with these reds:
  - `FAIL every optional entity role is a setup slot or deliberately unpublished [unplaced: ['house_power_entity']; stale: []]`
  - `FAIL house_power_entity asks for a power probe [published None]`
  - `FAIL describe_setup's sensor gap labels are Swedish on a Swedish hass (D4-s2-81)`
  - `FAIL the gap advisor sensor ranks with Swedish labels on a Swedish hass (D4-s2-81)`
- H5: delete the added `(CONF_VVC_PUMP_ENTITY, "dhw_tank", ...)` row. Exit 1 at import: `config_flow.py:1789 ... topology.ASSIGNABLE_KEYS[CONF_VVC_PUMP_ENTITY]` raises `KeyError: 'vvc_pump_entity'`. Every added row's picker reads its slot, so dropping any added row fails every importer of `config_flow`.
- H3 (drawn): `config_flow.py:1789 LINE_REVERT`, the picker back to its literal `['switch', 'input_boolean']`. Exit 0, survived. It is an equivalent mutant: the literal equals `ASSIGNABLE_KEYS[CONF_VVC_PUMP_ENTITY]`, so the built selector is identical. The other eight drawn sites are the same class, all nine listed here at the post-merge head's line numbers. Each reverted literal equals its slot's domains with the same device class, so the built selector is identical, and the `picker ⊆ slot` check in `tests/entities.py` pins the observable property: a picker never offers a domain the slot refuses. Disposition per site:
  - `custom_components/heatpump_optimizer/config_flow.py:1678 LINE_REVERT`: equivalent mutant (`'sensor', 'power'` = `("sensor",)` + `power`).
  - `custom_components/heatpump_optimizer/config_flow.py:1689 LINE_REVERT`: equivalent mutant (`'sensor'` = `("sensor",)`).
  - `custom_components/heatpump_optimizer/config_flow.py:1691 LINE_REVERT`: equivalent mutant (`'sensor'` = `("sensor",)`).
  - `custom_components/heatpump_optimizer/config_flow.py:1692 LINE_REVERT`: equivalent mutant (`'sensor', 'temperature'` = `("sensor",)` + `temperature`).
  - `custom_components/heatpump_optimizer/config_flow.py:1693 LINE_REVERT`: equivalent mutant (`'sensor', 'temperature'` = `("sensor",)` + `temperature`).
  - `custom_components/heatpump_optimizer/config_flow.py:1721 LINE_REVERT`: equivalent mutant (`["sensor", "select", "input_select"]` = the slot's tuple).
  - `custom_components/heatpump_optimizer/config_flow.py:1789 LINE_REVERT`: equivalent mutant (H3 above: `['switch', 'input_boolean']` = `_RELAY`).
  - `custom_components/heatpump_optimizer/config_flow.py:1795 LINE_REVERT`: equivalent mutant (`['number', 'input_number', 'climate']` = the slot's tuple).
  - `custom_components/heatpump_optimizer/config_flow.py:1830 LINE_REVERT`: equivalent mutant (`['switch', 'input_boolean']` = `_RELAY`). `mutant_run.py --probe` read the entities.py command as VACUOUS rule B: in its git-archive copy, without `.git`, the unedited tree exits 1, so the hand runs above use a git worktree.

## Null control

An install configuring none of the added keys publishes the same `setup_topology` as before, apart from the new empty slots. `tests/golden.py` (`GOLDEN_MODE=drift`, `GOLDEN_REF` = the merge base) moves exactly two leaves in each of six fixtures: `sensors.{dhw,space}_heating_plan.extra_state_attributes.setup_topology.slots`, in coord_all_features, coord_dhw, coord_grid_fee, coord_minimal, coord_pv_forecast_sensor and coord_two_zone. Those six are claimed in `tests/golden/claimed_drift.txt`, with the reported "NO UNCLAIMED DRIFT: 57 scenario(s)" and "NO STALE FIXTURE: 57". Every other leaf of every fixture is byte-identical. The D12 test's "assigning the added keys moved more than their slots" arm is the same comparison key by key, at every cell.

## Figures

- Merge: `git merge-tree --write-tree origin/main f1116617` reported a content conflict in `config_flow.py` after #4314 (merged 3c9e5521). `origin/main` 3efca419 was merged in, never rebased. The one conflicting hunk is the two `hot_water_pumps` rows. The resolution keeps the `CONF_VVC_PUMP_ENTITY` picker reading `topology.ASSIGNABLE_KEYS` and `CONF_VVC_LEAD_MINUTES`'s `suggest=True`. `grep -c "suggest=True"` on `config_flow.py` prints 50 at the head and 50 at origin/main, so no suggestible mark was lost.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 33 script(s) run, 9 scoped out` (the added one is P2's `tests/assistant.py`).
- Run locally at the head, exit 0 each: `tests/entities.py` (ALL 3118 ENTITY CHECKS PASSED), `tests/features_surface.py`, `tests/config_flow_steps.py`, `tests/doc_claims.py`, `tests/plan_view.py`, `tests/assistant.py`, `node tests/card.mjs` (ALL CARD CHECKS PASSED), `tests/env_drift.py --claims-only`, `tests/golden.py` (drift mode), `tests/structure.py`. The other scoped scripts are left to CI.
- Slots: `python3 -c "import custom_components.heatpump_optimizer.topology as t; print(len(t._SLOTS))"` prints 32 (21 at the merge base). `sorted(t.POSITION_PLACES)` prints the same nine places at both ends.
- Kernels: `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/entities.py` at 292b600c printed `SkylakeX exit 0`, `Haswell exit 0` and `Sandybridge exit 0`, each with "ALL 3118 ENTITY CHECKS PASSED". A container restart killed the sweep before Nehalem. `OPENBLAS_CORETYPE=Nehalem PYTHONPATH=tests/hastub python3 tests/entities.py` then exited 0, "ALL 3118 ENTITY CHECKS PASSED".
- Vacuous probe (proto/vacuous-probe `vacuous_probe.py --head HEAD`): `PASS -- rule A 0, B 0, C 0 (9 line revert(s), 0 hand-owed)`.
- Gate at this repair head (`GATE_SCOPE=auto PYTHONPATH=tests/hastub bash tests/run.sh`): `MODE: SCOPED -- 33 script(s) run, 9 scoped out`, exit 1 with two reds, each re-run to exit 0 at the final head:
  - `tests/entities.py`: `1 of 3120 ENTITY CHECKS FAILED`, the mutation-anchor check refusing the stale `describe_setup.GUARD_OFF.29651540` row (see Unpinned sites). After that row was deleted: `ALL 3120 ENTITY CHECKS PASSED`, rc=0.
  - `tests/golden.py`: red in the gate at 130 s, during that run's first capture of the origin/main drift baseline (`DRIFT BASELINE CACHE MISS`). Re-run alone: `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 57`, rc=0.
  - `tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED` (12 of 112 failed before the repair; 112 of 112 passed on origin/main 870a610b alone).
- Kernels at this repair head: `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_surface.py` (the check killing the moved lines) prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, each with `ALL 768 FEATURE CHECKS (surface) PASSED`. Scoped prepr (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) rc=0; vacuous probe `PASS -- rule A 0, B 0, C 0 (11 line revert(s), 0 hand-owed)`.
- Ratchet: `tests/structure.py` exits 0.
  - `module_excess_loc` re-recorded 21604 -> 21599 at the first base, then 21599 -> 21594 after the merge of 3efca419, both lower. Each commit message names the row.
  - `const_modules_over_50`: topology.py reads 50 distinct const names at this repair head, the cap being `> 50`; 48 at origin/main 870a610b, 59 at the merge before the repair, by `structure.const_names_read`. `describe_setup`: 145 LOC, cc 15 (limits `> 150`, `> 15`).
- Scope narrowed under the ratchet. A first cut also published ten further roles: COP, heat energy, compressor-frequency sensor, backup heater, DHW booster, capacity limit, cold-water inlet, buffer-room temperature, indoor humidity and the disinfection switch. That took topology.py to 60 const names and `const_modules_over_50` to 5 > 4. Payments considered:
  - Raise the budget: not owed while a code-improving payment exists, so not asked.
  - Move the slot table to a module of its own: improves ownership, but it moves the seam R11-OPTIONS-FLOW-CONSOLIDATION was told this group keeps (topology._SLOTS), beside #4297's open edit of `describe_setup`.
  - Publish the brief's set and register the ten as unpublished, the extraction named as their payment (taken). Those roles are in `_UNPUBLISHED_ROLES` under that reason; see Forward-carry.

## Unpinned sites

- `custom_components/heatpump_optimizer/topology.py:describe_setup` GUARD_OFF on `if hybrid_source.configured(config):`, the line that replaced the pinned `if config.get(CONF_HYBRID_SOURCE_ENABLED):`. The old ledger row (`killed_by/topology.py/describe_setup.GUARD_OFF.29651540.json`) is deleted because `tests/entities.py`'s mutation-anchor check refused it once the line moved. Measured at the head: `mutant_run.py --probe --mutant 'custom_components/heatpump_optimizer/topology.py:1260 GUARD_OFF' --cmd 'python3 tests/features_surface.py'` prints `killed by tests/features_surface.py`. Disposition: pinned by mutation-autofix (a `custom_components/` site, its lane). `mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED -- 1 new unpinned site(s)`, then was stopped before writing the row: its `tests/entities.py` driver baseline takes 948 s here, and the run had passed 50 minutes.

## Red checks

- `code-scanning alert 78 (py/redos)`, `code-scanning alert 80 (py/redos)`, `code-scanning alert 81 (py/redos)` and `code-scanning alert 82 (py/redos)` are open on `refs/heads/main`, raised 2026-12-15 (78) and 2026-12-16 (80-82), at `tools/audit/seat/seat_gen.py:36`, `tests/entities.py:33313`, `tests/entities.py:40633` and `dev/audit/rounds/round4/D11/standards_scorecard.py:114`. This pull request's diff touches at least one of those files but not the alerted lines; the alerts predate it on main, owned by the code-scanning triage. Cheaper detector: none owed by this pull request.
- `tests / coverage-ratchet`: red at d27609c2 (run 49950234276, job 154009300522) after 10 s on `Unable to download artifact(s): Artifact not found for name: coverage-json`: the job reads the coverage artifact the `tests / fast` shards upload, and shards 2/4 and 4/4 did not finish at that head, so it never ran a measurement. Its cause is upstream of this diff; no cheaper detector exists, since the ratchet has nothing to measure until those shards upload. Re-measured at this head by CI (or its ciproxy stand-in).
- `tests / mutation`: predicted red by prepr for one site the diff adds with no ledger pin: `topology.py:describe_setup` GUARD_OFF on `if hybrid_source.configured(config):`, the line the hybrid summary's move rewrote (see Unpinned sites). The mutant is killed (`mutant_run.py --probe` prints `killed by tests/features_surface.py`), and mutation-autofix writes the pin for a `custom_components/` site. Cheaper detector: `tools/pr/prepr.sh` already detects it before the handoff, at about 60 s scoped; the pin itself needs the `--pin-killed` run, whose `tests/entities.py` driver baseline costs 948 s here. That is CI's lane by `ci-autofix.md`, so no further detector is owed.

## Forward-carry

- Ten further measured roles stay unpublished in `tests/entities.py` `_UNPUBLISHED_ROLES` (reason `_FANOUT`): COP, heat energy, compressor-frequency sensor, backup heater, DHW booster, capacity limit, cold-water inlet, buffer-room temperature, indoor humidity, disinfection switch. Publishing them needs `topology._SLOTS` moved to a module of its own, or an owner raise of `const_modules_over_50`. Carry: R11-OWNER-SETUP-PROCESS-VIEW
- No mixing-valve position feedback key exists. The owner's dashboard maps the snake-case form of mixing valve position entity; adding the key in the mixing-valve family is a new stored option key, the options flow's seam. Carry: R11-OPTIONS-FLOW-CONSOLIDATION
- Pre-existing, not moved by this diff: 17 of the 21 earlier slots accept more domains than their options picker offers. For example, temperature slots accept `number`/`input_number` and the picker only `sensor`; `heat_pump_switch_entity` accepts `input_boolean`/`climate` and the picker only `switch`. The card can assign what the options page never offers. Found by comparing `config_flow._OPTION_FIELDS` filters with `ASSIGNABLE_KEYS`. `tests/entities.py` now pins the picker set ⊆ the slot set, which holds. Carry: R11-OPTIONS-FLOW-CONSOLIDATION

## Friction

- frugal-routing: cost: the session's inline-operation guard refused every shell and read call after the fifth of the session, so each run, commit and probe went through a worker seat; it never reset between notifications. Carry: dismissed: harness configuration outside this repository

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



