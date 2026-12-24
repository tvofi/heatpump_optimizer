Fix review: blocked f756df06684dc4f863a6d11abd25bf814259e587 stale-layout: with zones stored, a changed plumbing layout or an added wood tank never reaches the plan, and for the layout saving the zones again does not help

pending-ci: gate

Round 1. Base of the review: 57ec0ec716c147909e3b89b72167431607a68a48. Read against ADR-R12-032, the roster brief and its three carries, and the two owner orders of 25 December in this seat's inbox. The harnesses are the reviewer's own, not a finder's; a feature has no finder's harness. This return may hold one evidence file, so each is described where it is used.

## The block

- **ncf-1 (block). The valve bypass of a zone feeds itself.** `zone_answers._emitter` takes `bypasses_valve` from `house.slab_fed_direct`. `build_groups` is handed a house that already holds the stored groups, and there `ThermalParameters.topology_layout` answers `valve_upper_direct_slab` exactly when a stored group bypasses the valve, whatever layout is stored. So the old answer is read back and saved again.

  Harness: an options flow on an entry with a manual valve, two zones on and a 500 l buffer; two zones added through the editor (floor heating, radiators); then `services._layout_in_force`, the check `apply_topology` makes, passes the new layout; then the option it writes is written; then the editor again. The last column is `simulate_step`, 8 steps of 15 min at -5 C, pump off, buffer from 50 C, floor slab from 24 C.

  | step | layout in force | bypass | buffer / floor slab after 2 h |
  |---|---|---|---|
  | direct slab, zones saved | valve_upper_direct_slab | yes | 22.48 / 24.43 |
  | layout set to single_tank_valve | valve_upper_direct_slab | yes | 22.48 / 24.43 |
  | zones saved again | valve_upper_direct_slab | yes | 22.48 / 24.43 |
  | zone edited and saved | valve_upper_direct_slab | yes | 22.55 / 24.45 |
  | all zones removed | single_tank_valve | none | 29.11 / 23.85 |

  The other direction is the same: from single_tank_valve to the direct slab, the layout in force stays single_tank_valve (28.71 / 23.68) through a save and an edit, and becomes direct only when all zones are removed. Null control, the same entry without zones: the layout follows at once both ways (22.98 / 24.59 against 29.11 / 23.85).

  The user is told the layout was applied, the plan then runs on the other plumbing, nothing is logged or shown, and the only way out is to delete the zones. The page's advice, to save the zones again, does not work here.

  Cause shown: with `house = replace(house, zone_groups=())` as the first statement of `build_groups`, the save gives the new layout in both directions, and `tests/features_surface.py` still passes its 1174 checks. That is half the repair; ncf-2 is the other half. It also shows that no existing check can see the fault.
  Carry: R12-NZONE-CONFIG-FLOW

- **ncf-2 (block, same seam). A wood tank added after the zones is left out of the plan.** Same harness, the wood furnace and its tank sensor added on the Building page of the options flow. Without zones: `two_tank_modelled` is true. With a stored zone that bypasses the valve: `wood_tank_configured` is true, `two_tank_modelled` is false and the layout stays direct, so the wood tank is not simulated as a store. No error on the page and no log line. Here a second save of the zones does repair it, and the branch tests just that ("the next save drops the bypass"), so the state before that save is known and is neither handled nor told: `docs/configuration.md` names heat storage, slab and heat exchange as what goes stale, not the plumbing, and the body names masses, slab and conductances.
  Repair for both: the bypass must follow the plant, not the last save. Either derive it when the entry is read, or rebuild the stored zones on every write that changes the layout, the valve or the wood tank (the options pages and `apply_topology`). A failing test first, for each direction.
  Carry: R12-NZONE-CONFIG-FLOW

- **ncf-3 (block, the matrix). The rows that would show it are missing.** The 30 cells store zones in a fixed plant. "The bypass follows the plant" is measured only for a plant that never changes. Owed: each plant pair as before and after with zones stored, checked after the plant change and after the next save. The matrix also names no reason for leaving out the hybrid source and the room heat sources, which the same forms offer.
  Carry: R12-NZONE-CONFIG-FLOW

## What holds

- **Null control, own harness.** 240 installs (five house shapes, six plants with a wood tank beside a direct layout among them, four of hot water and solar cells, with and without room thermometers). For each, `ThermalParameters`, the fields, defaults and widgets of every options page, and the texts of the overview and of all settings are compared between the base and the head. One thing moves, in all 240: the thermal-model menu has one more entry, Zone groups. The diff holds no model, solver or coordinator module. So an install without zones behaves as before.
- **Zones saved, own harness.** Those 240 installs times all 27 ways to give three zones radiators, floor heating or no emitter: 6480 runs through the editor. Every valid set is stored and read back with the kinds asked for; air mass adds up to the house's; removing the zones gives back the same parameters; three zones without any emitter are refused. The slab mass adds up except in 336 runs whose house slab was set to 0, where the model's floor of 0.1 applies to each zone; that is the model's rule, not this branch's.
- **The solver's own reader takes them.** One stored list for each of 780 combinations of shape, plant and kinds, read by the code of 8c4cc058: all valid, all three zones used.
- **A room without an emitter is asked for a target.** Without one, the options editor, the wizard, a stored radiator zone changed to no emitter and the assistant's list are each refused (`zone_target_needed`; "target needed"); with 17 C each path tried again accepts it. Taking the guard out turns 2 checks of `tests/features_surface.py` red.
- **Mutants at this head.** The body's `config_flow.py:2010` without its new condition: 2 checks red. The wood-tank half of the bypass rule removed: the script stops with the validator's refusal.
- **D6-s8-01 at both ends.** A setup reply whose only item is refused: `assistant_bad_format` at the base, `assistant_all_refused` here. A reply in another format: `assistant_bad_format` at both.
- **Suites here.** `features_surface` 1174, `config_flow_steps` 1291, `assistant` 214, `features_inputs` 254, `doc_claims` 488, all passing; `structure.py` passes, no budget goes up; `closure.py no-copies` clean.
- **Claims.** `env_drift.py --all` beside the base exits 0; `config_flow` moves in 4 leaves and is claimed. `VERSION`, the manifest version and the release notes are untouched.

## Notes

- **ncf-4 (note). Release rule.** The branch does nothing itself to keep a user from storing zones before the solver is in: no switch, no refusal, and the body does not name the rule. At this head the editor, the wizard and the assistant all store zones, and 8c4cc058 is in neither this head nor main. What protects the user is only the landing order: the roster lists R12-NZONE-SOLVER under this group's `after`. If this branch landed first, the next release would let users store zones. Hold it until the solver is in main, and say so in the body.
  Carry: dismissed: the roster's after edge on the solver already carries it
- **ncf-5 (note). Radiators or floor heating per zone.** The branch does not lock a zone to one kind. Each zone chooses radiators, floor heating or no emitter for itself, in any house, and may change it later; all 27 mixes of three zones are stored in all 240 installs. A zone has one kind at a time: radiators and floor heating in the same zone cannot be described. If the order means both at once, that is a change to the stored shape of ADR-R12-032, not to this form.
  Carry: dismissed: the order as given is met at this head
- **ncf-6 (note). Not measured: the plan with zones, row by row.** The second order asks for a before and after per D12 row in an independent plant (hours too cold, overshoot, cost, starts, hot water). For installs without zones the answer is above: nothing changes. For installs that store zones it cannot be taken here, because this base does not hold the solver. It is owed when this branch is built again on the solver.
  Carry: R12-NZONE-CONFIG-FLOW
- **ncf-7 (note). Conflicts.** Beside main dc1c2124 one file conflicts, `tests/structure.py`, and the base alone conflicts there too. Beside 8c4cc058 these conflict: `away.py`, `optimizer.py`, `docs/architecture.md`, `tests/features.py`, `tests/features_frozen_budgets.json`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`, `tests/golden/claimed_drift.txt` and `tests/physics_metamorphic.py`.
  Carry: dismissed: resolved by whoever makes the merged head

Not run here: `tests/entities.py`, `tests/features.py`, the mutation table, the architecture score, `tests/stress.py`, the closures and the full gate. The body's reds for them are quoted, not confirmed. The red history was not read in this box.
