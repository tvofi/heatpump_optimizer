Roster group R11-OWNER-ROLE-SLOT-PICKERS: each role slot's options picker offers the entity domains `topology.ASSIGNABLE_KEYS` gives that slot, which are also the domains the card's diagram and the `assign_entity` service accept. Direction (orchestrator ruling 2026-12-17, mandate 7761231887): pickers widen, slots never narrow. Built on #4324, which has merged as 2f8bf998 (tree identical to its handoff head e7d54695).

**Part 1, the picker domains.** `_entity_of` now applies a device class only to the domains in `_DEVICE_CLASS_DOMAINS` (`sensor`, `binary_sensor`, `number`, `switch`). Any other domain (`input_number`, `input_boolean`, `climate`) goes in a second filter with no device class. Before, a device-class filter covering an `input_number` hid every one, because a helper never carries a device class. The 16 mismatched rows of `_OPTION_FIELDS` now use the form the matching rows already used, `_entity_of(list(topology.ASSIGNABLE_KEYS[KEY]), cls)`, each keeping its device class. The 16 rows whose picker already matched are byte-identical to before. `_room_thermometers` hand-built the same two-filter shape; the rooms `_F` row now calls `_entity_of` directly and the wrapper is gone (a wrapper returning another factory's call is an entity selector outside any `_F` row to `tools/audit/enumerate.py` `flow_slots`, which refuses it). The wizard renders these same row widgets (`_prefill_row`), so it widens too.

**Part 2, mixing-valve position feedback: nothing built.** The brief says to add the key only if a role slot or the card reads such a position today. Nothing reads one: no `_SLOTS` row in `topology.py` is a valve position, and grepping `position|valve_position` across `custom_components/heatpump_optimizer/*.py` and `www/heatpump-optimizer-card.js` finds only layout drag positions, positional lists and `defrost.py`'s `_interp_position`. `mixing_valve.py`'s `smart_write` commands the valve through the write entity and reads back no feedback entity.

Alternatives considered:
- A separate `_slot_picker(key, cls)` helper. It was the first cut: correct, but it cost +23 `module_excess_loc` over budget. It also left `_entity_of`'s latent hiding of `input_*` under a device class in place for its other callers. Folding the rule into `_entity_of` fixes it once, with config_flow.py net zero against main.
- Dropping the device class from widened pickers (`_entity_of(domains)` only). That un-narrows `sensor` on every widened slot, so a large install's picker would list every sensor. Rejected: the pickers that already matched keep their narrowing, and so do these.
- Narrowing the slots. Refused by the ruling: it removes a card assignment a user may already hold.

## Head

`e45f735d36fc095ebfae5601c12d128e686007ac` merges the authored code head `592fa9602c8a384731abfe57841e7be9e397ee59` and then merges origin/main `88f91c73b8` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`592fa9602c8a384731abfe57841e7be9e397ee59` merges main `88f91c73b84722dd7296e08ee3b7695c35e15279` (#4301) into `1b46448e` (merge `08c5abaa`, then one commit resolving the claim file), measured 2026-12-18T15:32Z on origin/main 88f91c73. The code merged without conflict; the only conflict was `tests/golden/claimed_drift.txt` (`CONFLICTING CLAIMS` on `config_flow`, the claimnotes driver installed). Resolved by measurement: `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all origin/main` at the merged head prints `CLAIMED config_flow: 45 leaves moved` (this PR's role-slot pickers), `NO UNCLAIMED DRIFT: 57 scenario(s)`, `NO STALE FIXTURE: 57`, rc=0, and no STALE claim line. So the claim list keeps this PR's `config_flow` line and the two `legionella_*` lines it already carried; main's `config_flow` reason line (#4244/options-flow consolidation) and the six `coord_*` `setup_topology.plant` lines, which this branch had already removed, are not claimed: neither moves against 88f91c73. `claims-for: 10.4.16` equals `VERSION`. Null control: the same run with this PR's `config_flow` line deleted printed `1 UNCLAIMED DRIFT(S) vs origin/main`, rc=1.

Steps 2-8 re-run at 592fa960 (scope `tests/closure.py select --diff 88f91c73`: `MODE: SCOPED -- 24 script(s) run, 19 scoped out`), with `PYTHONPATH=tests/hastub`: `config_flow_steps.py` `ALL 1027 checks PASSED`; `structure.py` `STRUCTURE RATCHET PASSED`; `doc_claims.py` `ALL 475 checks PASSED`; `node tests/md_tables.mjs` rc=0; `env_drift.py --all origin/main` rc=0 (above). `entities.py` hit this seat's 900 s timeout before its summary line and is left to CI with the other 18 scoped scripts. The 17 LINE_REVERT sites and 11 drawn mutants of `_entity_of`, `_DEVICE_CLASS_DOMAINS` and the rooms row were re-run at their moved lines: all KILLED/PROOF (`## Mutation proof`). `vacuous_probe.py` at 592fa960: `PASS -- rule A 0, B 0, C 0 (17 line revert(s), 0 hand-owed)`; with the pre-merge line numbers in the body it printed `FAIL -- C 17`, the null control. `tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.

`1b46448eaa2bf18ec8031edeef73cf5d048d94de` merges main `3f85f41` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`fa4f412e871ac66809b09af959c73419370fffec` merges the authored code head `a3fb542b8c1445552377a3ad7a3e72485b4f79c6`.

`a3fb542b8c1445552377a3ad7a3e72485b4f79c6`, measured 2026-12-18T11:25Z on origin/main 7bf6b58b01cadd64932a6dca8465409a5f97a8c6 (merge base 88962284d8fda02333bde8b3f56a22a9222710ce; `git merge-tree --write-tree origin/main HEAD` reports no conflict, so no merge).

Repairs at this head, on the CI-proxy FAIL of 1121245706 merged with main 88962284 (result ref `ciproxy/4347-11212457`):
- `self-tests-outside-seat`, `enumerate.py --self-test` live `d1-inputs` arm: `config_flow.py:1076: an entity selector outside an \`_F\` row is in no census`. Caused by this PR: at the base `_room_thermometers` returned `selector.EntitySelector(...)` and so counted as a selector factory; this PR made it `return _entity_of(...)`, which `flow_slots` does not read as a factory. The code was fixed, not the census: the census is right that a wrapper hides a row's widget, and the wrapper was one line. The rooms `_F` row now calls `_entity_of(["sensor", "climate"], "temperature", multiple=True)` itself; `_room_thermometers` and its pin `killed_by/config_flow.py/_room_thermometers.RETURN_DEL.73684918.json` are deleted. The selector built is unchanged (golden `config_flow` passes in drift mode, no re-record).
- `structure`: `module_excess_loc` 21593 -> 21588 recorded (the deleted wrapper), reason in the commit message.
- `prepr` self-test (`6d stays quiet on a body with no finding to carry (null control)`, 607 passed 1 failed in the proxy): not reproduced. `bash tools/pr/prepr.sh --self-test` (the command `governance.yml` runs; the brief's `tools/audit/seat/prepr.sh` does not exist) printed `608 passed, 0 failed`, rc=0, on a clean worktree at main 88962284 and `608 passed, 0 failed`, rc=0, at this head. No change made for it.

Earlier head e8d40d6a28634048805681c8a63b468a99692710 (unchanged code at 1121245706), measured 2026-12-18T08:54Z on origin/main 2f8bf998816f4b9902052054afa004facd88423a (#4324 merged as 2f8bf998816f4b9902052054afa004facd88423a).

- Re-measured the mismatch at this merge base (the carry's "17 of 21" was taken at an earlier base): 32 `_OPTION_FIELDS` entity-picker rows are role slots, 16 offered fewer domains than the slot accepts, and none is a slot with no picker row. Rule: `scratch probe` over `config_flow._OPTION_FIELDS` vs `topology.ASSIGNABLE_KEYS`. The probe is not in the tree; its in-tree form is the census `options_slot_pickers_offer_slot_domains` in `tests/config_flow_steps.py`.
- Files #4324 owns that this diff touches: `custom_components/heatpump_optimizer/config_flow.py` (the 16 picker rows, `_entity_of`, the rooms row; no options page, menu or `_OPTION_PAGES` row changed), `tests/config_flow_steps.py` (one new census function and its call in `main`), `tests/golden/config_flow.json` (43 + 2 `filter` leaves), `docs/configuration.md` (domain words in 16 table rows).

## Mutation proof

Killing check for every mutant: `env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`.

The fix's own revert, each changed row restored to its base text (`tools/audit/seat/mutant_run.py --spec <vacuous_probe.py --spec-out>`, the 17 LINE_REVERT sites rule C draws at 592fa960, re-run after the merge with main 88f91c73, which moved the rows 17 to 20 lines down; at a3fb542b the same 17 sites, 1574-1867, were each KILLED):

```
SURVIVED NULL
KILLED config_flow.py:1591:LINE_REVERT
KILLED config_flow.py:1592:LINE_REVERT
KILLED config_flow.py:1593:LINE_REVERT
KILLED config_flow.py:1594:LINE_REVERT
KILLED config_flow.py:1595:LINE_REVERT
KILLED config_flow.py:1596:LINE_REVERT
KILLED config_flow.py:1597:LINE_REVERT
KILLED config_flow.py:1620:LINE_REVERT
KILLED config_flow.py:1624:LINE_REVERT
KILLED config_flow.py:1629:LINE_REVERT
KILLED config_flow.py:1635:LINE_REVERT
KILLED config_flow.py:1679:LINE_REVERT
KILLED config_flow.py:1743:LINE_REVERT
KILLED config_flow.py:1757:LINE_REVERT
KILLED config_flow.py:1758:LINE_REVERT
KILLED config_flow.py:1759:LINE_REVERT
KILLED config_flow.py:1885:LINE_REVERT
```

- custom_components/heatpump_optimizer/config_flow.py:1591 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1592 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1593 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1594 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1595 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1596 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1597 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1620 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1624 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1629 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1635 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1679 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1743 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1757 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1758 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1759 LINE_REVERT: killed by tests/config_flow_steps.py
- custom_components/heatpump_optimizer/config_flow.py:1885 LINE_REVERT: killed by tests/config_flow_steps.py

Every drawn mutant of `_entity_of`, `_DEVICE_CLASS_DOMAINS` and the rooms row at 592fa960 (`mutant_run.py --probe --diff 88f91c73...HEAD --mutant '<site>' --cmd '<killing check>'`; the merge moved `_entity_of` 27 lines up and the rooms row 17 down):

```
PROOF custom_components/heatpump_optimizer/config_flow.py:1041 GUARD_OFF: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1042 CONST_SWAP: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1020 STMT_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1037 STMT_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1038 STMT_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1039 STMT_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1040 STMT_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1042 STMT_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1043 STMT_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1679 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1679 CONST_SWAP: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
```

At an earlier cut, `GUARD_OFF` on the device-class guard survived the domain census (it drops every class, and the census compared domains only). The census now also checks `_entity_of`'s split against literal expected filters (`a device class narrows exactly the domains that can carry one`), and that mutant is the first PROOF above.

The ledger pin `killed_by/config_flow.py/_entity_of.GUARD_OFF.f46cba29.json` named `_entity_of`'s old `if device_class is not None:` line, which this diff rewrote, and `mutation_table.py --pin-killed` refused it as "disposition names no site the inventory generates". It is deleted; the new guard's GUARD_OFF is the PROOF above.

## Null control

- At the base (`2f8bf998`, production code unchanged, this diff's test copied in), the census fails `over 36 installs, every slot picker offers exactly the slot's domains`, listing the 16 slots, e.g. `indoor_temp_entity: (['sensor'], ['input_number', 'number', 'sensor'])` and `heat_pump_switch_entity: (['switch'], ['climate', 'input_boolean', 'switch'])`. At the head it passes, 1001/1001 checks.
- Pickers that already matched are unchanged: the option-picker fingerprints (`config` of every `_OPTION_FIELDS` entity row) at base and head differ in exactly the 16 widened keys. The other 45 picker rows, including the 16 slot rows that already matched, compare equal. Rule: `json.dumps(row.widget.config, sort_keys=True)` per first row of each key, base vs head.
- Golden `config_flow`: 45 leaves move (`GOLDEN_MODE=drift python3 tests/golden.py`: `DRIFT config_flow: 45 leaves moved vs origin/main`, claimed in `tests/golden/claimed_drift.txt`; `tests/env_drift.py --all origin/main`: `NO UNCLAIMED DRIFT: 57 scenario(s)`, `NO STALE FIXTURE`). 43 are `filter` leaves of the 16 widened keys (a walk over both JSONs found no moved leaf outside that set). 2 are `room_temperature_entities`, whose two filters swap order (sensor-with-class first) while offering the same entities. Nothing else moves.
- Stored options read back unchanged: the census stores every slot key, each set to an entity of the slot's last accepted domain, saves each slot page untouched, and asserts every stored value reads back equal (check `every stored slot reads back unchanged after each slot page saves untouched`). No migration and no new option key.

D12 matrix: the change reaches the options/wizard pickers only, never the model or a write. Each row is driven by the census over `d12_installs()` (golden coordinator scenarios plus `tools/audit/enumerate.py d12-installs`), the explicit setups below and a bare entry: 36 installs.

| setup | pages rendered | result |
|---|---|---|
| single source, no tanks, valve off | every slot page | each picker = slot domains |
| hybrid source | every slot page | each picker = slot domains |
| wood heater (wood rows shown) | `building` wood section | `valve_outlet_temp`/`wood_tank_*` = `sensor, number, input_number` |
| two tanks (buffer + hot water) | `entities` plant | buffer/DHW temp = slot domains |
| mixing valve on (`number` write entity) | `building` valve | target = slot domains, write unchanged |
| mixing valve off | `building` valve | same |
| bare entry (no setup data) | every slot page | same |
| two-zone, lower-floor sensor absent / mapped | `entities` plant | lower floor = slot domains |

Precondition asserted: across the installs, every key of `topology.ASSIGNABLE_KEYS` was rendered on some page.

## Figures

- `python3 tools/audit/enumerate.py d1-inputs`: rc=2 `REFUSE: config_flow.py:1076: an entity selector outside an \`_F\` row is in no census` at 1121245706 (null control), rc=0 at a3fb542b; its 63 output lines equal main 88962284's (`diff <(sort main) <(sort head) && echo D1-INPUTS-IDENTICAL-TO-MAIN` printed it).
- `python3 -I tools/audit/enumerate.py --self-test` at a3fb542b: `SELF-TEST passed (167 arms)`, rc=0.
- `bash tools/pr/prepr.sh --self-test`: `608 passed, 0 failed` rc=0 at main 88962284 and at a3fb542b.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` at a3fb542b: `ALL 1002 checks PASSED`; `GOLDEN_MODE=drift python3 tests/golden.py`: rc=0; `python3 tests/structure.py`: rc=0 after the record; `tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.
- Scoped gate at a3fb542b (`tests/closure.py select --diff 88962284`): `MODE: SCOPED -- 22 script(s) run, 21 scoped out`; run green locally with `PYTHONPATH=tests/hastub`: arch_score_head, assistant, block_duty, boost_duration, config_flow_steps, deployment_shape, doc_claims, entities (each rc=0); left to CI: env_drift, features, features_actuation, features_inputs, features_model, features_plan, features_surface, finite_boundary, golden (its drift run is the rc=0 above), harness_headers, manual_plan, md_tables, structure (rc=0 above), typing_ruler. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`: `PRE-PR: a3fb542b8c1445552377a3ad7a3e72485b4f79c6 0000000000000000 rc=0`.

- slot picker rows mismatched at the base: 16 of 32 (scratch probe; census check `over 36 installs, every slot picker offers exactly the slot's domains` red at base, green at head).
- installs the census drives: 36 plus the bare entry (`d12_installs()` plus `_SLOT_PICKER_SETUPS`).
- config_flow_steps checks: 1001 passed at head (`PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`).
- `module_excess_loc`: within budget at head (`python3 tests/structure.py`, all rows ok); config_flow.py added and deleted the same number of lines against 2f8bf998 (`git diff --shortstat 2f8bf998 -- custom_components/`). The first cut with a separate `_slot_picker` measured `FAIL module_excess_loc 21616 > 21593 (+23)`.
- Scoped gate, measured against #4324's merge (`tests/closure.py select --diff 2f8bf998`): `MODE: SCOPED -- 21 script(s) run, 22 scoped out`. Run green at this head with `PYTHONPATH=tests/hastub`: config_flow_steps (1002 checks), env_drift `--all origin/main`, structure, typing_ruler, arch_score_head, assistant, block_duty, boost_duration, deployment_shape, doc_claims, entities, features, features_actuation, features_inputs, features_model. Left to CI: features_plan, features_surface, finite_boundary, harness_headers, manual_plan, golden (its drift arm is the env_drift run above). `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`: rc=0.
- Architecture score: `dS +0.0000 NULL` (`python3 tools/audit/archscore/score.py --diff 2f8bf998816f4b9902052054afa004facd88423a`).

## Red checks

- `tests / coverage-ratchet` (red at 1b46448e, job 155218816628): `FAIL every module >= 95.0 % (1 below) open_meteo.py: 88.29 %`. Not caused by this PR: its production diff against main is `config_flow.py` alone (`git diff --stat 3f85f410...1b46448e -- custom_components/`: 1 file), and no test that drives `open_meteo.py` changed. The ratchet graded artifact `coverage-json` 17236948566, uploaded by `tests / coverage` job 155163928872 of the same run, whose step `Measure the tree` concluded `cancelled` while `upload-artifact` concluded `success`: a partial coverage file. Control: the same check on main at the merge base 3f85f410 and at 88f91c73 concluded `success` (check runs 155149094283, 155203738917). Cheaper detector: the ratchet refusing an artifact whose measuring step did not succeed, a lookup of seconds per run; it belongs to the coverage lane's owner, not this diff. `tests / coverage` (cancelled at 1b46448e) is that same run, re-run by CI at the new head.

## Unpinned sites

none: at e8d40d6a `tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: 5 pinned, 0 left unpinned`; a3fb542b deletes the `_room_thermometers.RETURN_DEL` pin with its site, and at a3fb542b the same command printed `PIN KILLED: nothing to pin` (0 new unpinned sites against 88962284). Every rule C line revert is KILLED above.

## Forward-carry

- Carry 0 (item 7e3d8ff8, mixing-valve position feedback key; also R11-OWNER-TOPOLOGY-ROLE-SLOTS 97efb1e4): measured, nothing built. No role slot or card reads a valve position (Part 2 above), so the brief's condition for a new key is not met. Carry: dismissed: the measured condition for building it is absent
- Carry 1 (item c709805f, picker domains; also R11-OWNER-TOPOLOGY-ROLE-SLOTS df55a259): built (Part 1). 16 of 32 slot pickers widened, re-measured at this merge base. Carry: dismissed: built in this pull request
- Carry 2 (item c46a65ad, `scenario_entity` registered unpublished, not a `setup_topology` slot): a record of an earlier group's decision. `scenario_entity` is not in `topology.ASSIGNABLE_KEYS`, so the census leaves it out by its rule, and this diff does not touch it. Carry: dismissed: a record of an earlier decision which nothing here changes
- Carry 3 (item fbc87816, refresh setup and card screenshots that show the old first menu or Advanced settings): this group changes no menu, page or label, only which entities a picker lists, so no screenshot it would refresh shows its change. Of the setup screenshots, `docs/img/setup/03-menu.png` and `07-wizard-temperatures.png` are the candidates. Only `01-first-screen.png` has a generator in the tree (`docs/img/setup/render_first_screen.mjs`), so the menu captures need a live-flow capture this seat cannot drive. Carry: dismissed: duplicate of R11-DOCS-TRUTH-AUDIT carry 0 (item e428384f), the same setup and card screenshot refresh, built at 7117eabb91 on handoff/r11-docs-truth-audit-p2 (orchestrator ruling 2026-12-18)

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none




