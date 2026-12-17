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

292b600c24c5f9cf953b82ae8885382a0b8a21d4 (merge base 3efca419f5cf325ea99f6190ce0aa23aa48b92f3 = origin/main's tip at measurement, 2026-12-16). The figures below were re-taken at this head after merging origin/main. The first cut's head was f1116617, at base 7c4763c0.

## Mutation proof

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
- Ratchet: `tests/structure.py` exits 0.
  - `module_excess_loc` re-recorded 21604 -> 21599 at the first base, then 21599 -> 21594 after the merge of 3efca419, both lower. Each commit message names the row.
  - `const_modules_over_50`: topology.py reads 50 distinct const names, the cap being `> 50`; 39 at the merge base, by `structure.const_names_read`.
- Scope narrowed under the ratchet. A first cut also published ten further roles: COP, heat energy, compressor-frequency sensor, backup heater, DHW booster, capacity limit, cold-water inlet, buffer-room temperature, indoor humidity and the disinfection switch. That took topology.py to 60 const names and `const_modules_over_50` to 5 > 4. Payments considered:
  - Raise the budget: not owed while a code-improving payment exists, so not asked.
  - Move the slot table to a module of its own: improves ownership, but it moves the seam R11-OPTIONS-FLOW-CONSOLIDATION was told this group keeps (topology._SLOTS), beside #4297's open edit of `describe_setup`.
  - Publish the brief's set and register the ten as unpublished, the extraction named as their payment (taken). Those roles are in `_UNPUBLISHED_ROLES` under that reason; see Forward-carry.

## Red checks

none

## Forward-carry

- Ten further measured roles stay unpublished in `tests/entities.py` `_UNPUBLISHED_ROLES` (reason `_FANOUT`): COP, heat energy, compressor-frequency sensor, backup heater, DHW booster, capacity limit, cold-water inlet, buffer-room temperature, indoor humidity, disinfection switch. Publishing them needs `topology._SLOTS` moved to a module of its own, or an owner raise of `const_modules_over_50`. Carry: R11-OWNER-SETUP-PROCESS-VIEW
- No mixing-valve position feedback key exists. The owner's dashboard maps the snake-case form of mixing valve position entity; adding the key in the mixing-valve family is a new stored option key, the options flow's seam. Carry: R11-OPTIONS-FLOW-CONSOLIDATION
- Pre-existing, not moved by this diff: 17 of the 21 earlier slots accept more domains than their options picker offers. For example, temperature slots accept `number`/`input_number` and the picker only `sensor`; `heat_pump_switch_entity` accepts `input_boolean`/`climate` and the picker only `switch`. The card can assign what the options page never offers. Found by comparing `config_flow._OPTION_FIELDS` filters with `ASSIGNABLE_KEYS`. `tests/entities.py` now pins the picker set ⊆ the slot set, which holds. Carry: R11-OPTIONS-FLOW-CONSOLIDATION

## Friction

- frugal-routing: cost: the session's inline-operation guard refused every shell and read call after the fifth of the session, so each run, commit and probe went through a worker seat; it never reset between notifications. Carry: dismissed: harness configuration outside this repository

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
