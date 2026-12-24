# Fixer: R12-NZONE-CYCLE-SURFACE, part 1 of 3

You are the fixer (`dev/governance/roles/fixer.md`). Your group is size L on the critical chain. Part 1 makes the cycle's comfort rails, the early cut-off, the room lift and the demand read the stored zone groups. Nothing in it is visible to a user yet: no form stores groups before R12-NZONE-CONFIG-FLOW.

**Design:** `design/r12-nzone-cycle-surface` at `75477dff66721b2a4c3c1d412eeb45c464e00539`, approved. Read it whole; its section "Parts" says what is yours. **ADR-R12-035** is in force as amended at `1fa082b7b4e13ee4ce62c5824bdca1d49245093f` (`handoff-wip/r12-adr-035-amend`): no `target_id` parameter; a test holds that Stage A writes to the heat pump alone.

## Start

- **Topic:** `r12-fix-nzone-cycle-surface-p1`. Checkpoints to `handoff-wip/`, head to `handoff/`, body to `handoff-body/`.
- **Base:** batch D's named head, once it holds the solver join, learner part 2 and M2 P4. If P4 is handed off and not yet in D, merge P4's head into D's. On 24 December the three merged without a conflict but for the two ledger counts in `tests/structure_budgets.json`: solver line `bec346220cbe`, learner part 2 `1309758f18d6`, P4's work `812c2be75483`. Take the named heads, not these.
- **M2 P3 is not a condition.** The design asks for it because it moves the solve's assembly. P3 had no branch on 24 December. The one call it moves is `rooms.resolve(...)` in `_solve_record`'s assembly; whoever lands second moves it as text. Say in the body which came first.
- **Prototype:** `part1.patch` beside this brief, already fitted to that merge, with the design review's three corrections in it. It types clean and nothing else has been run on it. Read it as a proposal: you own every line. Write the failing tests before you apply it.

## What part 1 holds

| File | Change |
|---|---|
| `thermal_model.py` | `ThermalParameters.two_floors`: `two_zone_enabled and not nzone_active` |
| `away.py` | `delivered_floors_c`: one floor for each group, from its own figures; without groups the one figure of today |
| `pump_schedule.py` | `floor_rails` replaces `zone_temps`: a temperature and its floor travel together; a group no emitter heats is left out. `space_pump_should_run(rails=)` |
| `manual_plan.py` | `judge_now(..., rails, ...)`: the same pairs; an empty list still counts as cold |
| `early_cutoff.py` | the first group's thermometer, target and plan; any other heated group under its own target holds the cut |
| `coordinator.py` | wiring only: `_floor_rails` replaces `_delivered_floor`; `resolve(zone_temps=)`; `_space_demand_kw` reads `house_heat_loss_base`; `_sim_coldest` reads the heated groups |

Not yours: `room_source.py`, `entry_config.py` and the two weather functions of `optimizer.py` (part 2, running); `payload.py`, `zone_view.py`, `sensor.py`, `battery.py`, `services.py`, `diagnostics.py` (part 3).

## Three traps, each needs a test that fails without the right line

1. **`async_factory_reset` keeps the raw `two_zone_enabled`.** With `two_floors` there, a reset of a house with groups and floors stores "off" and changes every group's loss. Test: `zone_loss_bases` are the same after the reset.
2. **The cut's hold skips the first group by its place**, before groups without emitter are left out. Otherwise an unheated first group hides the first heated one. Test: first group without emitter, second one cold.
3. **`_sim_coldest` reads heated groups only.** Test: a store at 3 °C does not lower the figure; a cold heated group does.

## Tests first

- `tests/features_actuation.py`: three groups, one under its own floor and the house warm, keeps the space pump on; the store at 3 °C does not; a cold second group holds the cut, a cold store does not. A house whose groups store climates and valves (`ZoneActuationSlot`) sends no call to any of them through a cycle, a cut, an unload and the end of the unload's grace (`_due` in `off_restore.py`).
- `tests/features_cycle.py`: a cycle with a short room in the second group lifts that group's row only, end to end. Its null: the same cycle with two old floors, gate `two_zone`.
- **Keep `tests/features_cycle.py` short.** Every mutant in the learner's and your files runs it. It takes 20 s of CPU today; replays run in place (`_zn_inline`), and only one check uses the worker.
- Existing callers of the changed signatures: `tests/features.py` (`zone_temps` 5 lines, `space_pump_should_run` 2), `tests/manual_plan.py` (`judge_now` 2, `_delivered_floor` 1), `tests/guard_pins.py` (`_delivered_floor` 1), `tests/seam_map.json` (`_delivered_floor` becomes `_floor_rails`). `zone_temps` in `tests/features_plan.py` and `tests/features_surface.py` is the plan's own field; leave it.

**Null controls.** Goldens and both claim files untouched. A house with one zone and one with two floors: plan, payload and service calls equal to the bit before and after. One group equal to no group for rails, cut and lift. D12: the setup table of the design, one line for each row that is yours.

**Mutate by hand:** `emitter_share > 0` in `floor_rails`; the first group's skip; `<` at the floor and at the target; the pair (weekday, own floor) in `delivered_floors_c`, where a floor that differs on the weekend must reach the group whose floor it is.

## Measures

- `python3 tests/structure.py` on the base before your first line, then on the head. No budget is raised. The coordinator must not grow: the prototype removes more lines there than it adds.
- `python3 tools/audit/archscore/score.py --diff <base> HEAD`. The whole prototype read dS +0.0018 with `coord_footprint` 2471 to 2468; part 1 alone is not measured.
- `mypy --strict` over the package: 0 errors.
- `tests/class_ratchet.py`: compare no two datetimes with `<` in new code (class P7 stood at its recorded 31).
- `tests/dst_checks.py` needs `HASTUB_TZ=Europe/Stockholm`; without it 8 checks are red on any tree.
- `tests/entities.py` reads new helper names, module lists and hub reads: read through `_ctx`, never the raw hub.
- Pins go through the mutant runner's seat, after the head's production lines are final.

## Text

The rules of ADR-R12-049: sentences you make false you rewrite. Known ones: the module text of `pump_schedule.py`, the hold's description in `early_cutoff.py`, and the room-lift row of `docs/configuration.md`, which says the lift is for one zone. Check the roster's list of findings for those lines and name each you rewrite.

## Carry

- Part 3 needs `_floor_rails` and `two_floors`; part 2 needs neither.
- The mold cap of a what-if while away is not yours (R12-CLASS-CLOSE-PRODUCT, harness `probe/r12-whatif-mold-away`).
