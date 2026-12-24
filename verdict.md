Design review: revise 44b18e9e536c7d83ff3c929dcb01031d34a1442d architecture-unsound: a group's comfort offset is added after the economy clamp and the away setback, so a cooler group's floor falls below 15 °C in economy and below the away target

- **Reviewed:** `design.md` and `spike.py` at `44b18e9e53`. The ref on origin is `design/nzone-solver`; the brief names `design/r12-nzone-solver`, which does not exist. The SHA matches.
- **Checked against:** `origin/main` `7e94959af0` (production changes since the note's `7fb57fa32c`: `process_plant.py`, `pump_mode.py` and the card only), #4871 `da424242e6`, #4859 `1959104b71`, the umbrella `b41ce49608` with its verdict `a1f56321c9`, and the schema handoff `561637d958` with its block verdict `f6542bb27c`.
- Line numbers in `optimizer.py` are at `da424242e6`. Token count: not reported by the harness.

Two points block. Both are local to `design.md` 4, 6 and 7. The rest of the shape holds.

## Revise points

1. **architecture-unsound: `design.md` 4, per-group comfort.** The note adds a group's offset to `min_temp` and `unwidened_min_temp` of the config the solve is given. `away.solve_bands` (`away.py:397-423`) has by then applied two absolute rules to those figures: widening stops at `ECONOMY_ABSOLUTE_FLOOR` (15 °C, `const.py:1806`), and away replaces every figure with the setback target. The offset moves the result past both. Measured with the real `solve_bands` and `get_temp_bounds`, default config, applying the note's rule by `replace`; floors are day / night:

   | Case | House | Group, note's rule | Group, band rule on its own figures |
   |---|---|---|---|
   | No mode, house 19, group 16 | 19.0 / 18.5 | 16.0 / 15.5 | 16.0 / 15.5 |
   | Economy, house 19, group 16 | 17.5 / 17.0 | **14.5** / 15.0 | 15.0 / 15.0 |
   | Economy, house 17, group 16 | 15.5 / 15.0 | **14.5** / 15.0 | 15.0 / 15.0 |
   | Economy and open window, house 19, group 16 | 16.5 / 16.0 | **13.5** / 15.0 | 15.0 / 15.0 |
   | Away at 16, house 19, group 16 | 16.0 / 15.5 | **13.0 / 12.5** | 16.0 / 15.5 |
   | Null: economy and window, group equal to house | 16.5 / 16.0 | 16.5 / 16.0 | 16.5 / 16.0 |

   In economy the day floor also ends up below the night floor. A holiday target is absolute too (`_comfort_pair`, `holiday_setback`), and the offset moves it the same way (read, not measured). The D12 row "Every group moves by the house's own change" states the fault as the wanted behaviour, and the evidence row "Economy lowers a group with its own minimum" would pass with it.
   - Fix wanted: say how `zone_configs` gives each group the result of the house's rules on the group's own figures: widening stops at the absolute floor and never raises a floor already under it, and away and holiday are the caps they are for the house. State what a group warmer than the house does when away. Correct the D12 row. Make the evidence row assert these floors, with the offset-after-clamp form as its mutant. Absolute group bounds, which the note rightly rejects, are not needed for this.
   - Carry: R12-NZONE-SOLVER

2. **class-open: `design.md` 6 and the sibling table, reference thermostat.** Two sites have no disposition: `_thermostat_held_state` (1091; branch at 1116, `need` at 1120), which the note's own command prints, and `_held_unreachable` (1206; call at 1228), which it calls. Both pass `h.room_temperature` as the one target for every zone, and rely on it equalling every zone's temperature so that the pull-back term is zero. The note's `_held_zones` puts zone k at that temperature plus its offset, which breaks the premise. Measured with the note's K-form demand, two direct zones on the test house, -5 °C outdoors:

   | Offset of zone 1 | Steady need, target per zone | Steady need, scalar target as called today |
   |---|---|---|
   | 0 (null) | 4.90 kW | 4.90 kW |
   | -2 K | 4.70 kW | **40.90 kW** |
   | +1 K | 5.00 kW | **1.85 kW** |

   A 40.90 kW need reads as unreachable, so the reference sags and the published saving moves with it. `_settlement_schedule` has the same shape: one `targets` list (961) serves the one zone it judges, and `design.md` 7 sums over all zones without naming each zone's own target.
   - Fix wanted: name both functions in 6; say that every demand call takes a `[K]` target, the held calls included; name the per-zone targets in 7 and in the baseline's per-step call; add an evidence row for a two-group house with different targets whose held state draws its steady need, with the equal-target house as null.
   - Carry: R12-NZONE-SOLVER

## Decisions, open

- `decision: orchestrator`: move `adjoint_q_gradients` and `allocate_group_heat_qp` to Round 13, as the note asks. The reason is confirmed: an uncalled function and an uncalled method planted in `zone_solver.py` at `7fb57fa32c` turn `tests/structure.py` red on `dead_top_level_symbols` and `dead_methods`, both 0 at the unplanted base. The same ruling must cover `StepOperators.step_matrices`, which the note only carries: ADR-R12-033 on `plan/r12` says the boundary exposes `(A_step, B_step)`, and the approved umbrella specifies the method and its test. The ADR text and the umbrella need the matching amendment before the PHYSICS fixer relies on the carry.
  Carry: R12-NZONE-PHYSICS
- `decision: orchestrator`: the tank over-credit as its own group. The finding reproduces (below), and this group's null control does forbid the correction.
  Carry: dismissed: needs the orchestrator's new group
- `decision: orchestrator`: the `after` edge to R12-SEAM-money-settlement. No pull request by that name is among the 300 most recently updated, and ADR-R12-033 makes it a prerequisite. The note mentions it under "Stack and order" but not under "Decisions".
  Carry: R12-NZONE-SOLVER

## Verified

- **Spike, rerun.** On #4871: comfort K = 2 equal on 400 of 400 rows, K = 1 penalty differs on 166, stored heat 0 of 3,000 differ twice, demand 0 of 4,000 differ, adjoint error 4.8e-6 at K = 32. On #4859 stored heat and demand are also bit-equal. Comfort differs there, as expected: #4859 lacks #4871's ceiling price.
- **Null control moves.** In the spike, legacy weights 0.5 / 0.5 changed to 0.6 / 0.4: 0 of 400 rows stay equal.
- **Carried finding, both tables, four kernels.** `main`: Haswell and SkylakeX reach 48.23 and 48.24 °C and save 1.6533; Prescott and Nehalem stay at 26.60 °C and save 0. #4871: all four stay at 26.60 °C. Fixed charge +1.1661 and +1.0789, and -0.0677 and -0.1328 at the end COP.
- **Merge claims.** #4859 and #4871 conflict in `optimizer.py` only. `setback_mask`, `tail_floor` and `plan_price_fn` are in none of `da424242e6`, `1959104b71`, `7fb57fa32c` and `origin/main`.
- **Name collision.** `zone_trajectories` is a method (2898), called at `coordinator.py` 3220 and 4906, so `zone_temps` is right. Both `rooms.floor_limits` calls splat into `SolveLimits` (6228, 10992).
- **Schema repair.** No `handoff/r12-fix-nzone-schema-r2` existed at this review. The block is one cause: `entry_config._zone_groups` warns on every parse. The repair's last working snapshot makes the parse silent and logs the refusal through a latch at setup. It leaves `zone_groups.py`, the `comfort_*` fields, the legacy figures and the value of `EntryConfig.zone_groups` as they are, so nothing in this note moves with it.
- **Matrix.** Read against the umbrella's matrix, not run: there is no code. The rows cover the setups that reach the solver; language, card and `actuation_slot` belong to other groups. The no-groups column rests on the parity above. In the groups column the mode row is wrong (point 1).
- **Seam.** `zone_solver.py` keeps one owner, matches the umbrella's module table and names no import cycle. No open pull request touches `rooms.py`. Size L fits.

## Notes for the fixer

- Restack on the repaired schema head, not `561637d958`, which is blocked.
  Carry: R12-NZONE-SOLVER (item ns-1)
- Groups can be stored on a house whose `two_zone_enabled` is still true. `_zone_setpoints` (4208), `_build_result` (4260), `_settlement_schedule` (956) and `zone_trajectories` (2903) then take the two-floor arm unless groups are tested first. Give that house a test of its own.
  Carry: R12-NZONE-SOLVER (item ns-2)
- `hold_demand_kw` and `_buffer_charge_ceiling` multiply the summed UA by one house target. With groups the demand is the sum of each zone's UA times its own target gap; the UA function alone does not cover it.
  Carry: R12-NZONE-SOLVER (item ns-3)
- The unset weekend and holiday figures are None: leave them None instead of adding an offset. `raised_floor` takes the mold floor per group, after the group's own band.
  Carry: R12-NZONE-SOLVER (item ns-4)
- The linear breach grows with K (275.6 at K = 1, 8819.1 at K = 32), so the split-house test must include a day on which the floor binds. On a day without a breach the term is zero and the test cannot decide what the note asks of it.
  Carry: R12-NZONE-SOLVER (item ns-5)
- `away.delivered_floor_c` gives the pump and power-guard rails one house floor. With groups it needs the groups' own.
  Carry: R12-NZONE-CYCLE-SURFACE (item ns-6)
- #4854 conflicts with #4859 in `optimizer.py`, and #4809 changes the `OptimizationConfig` class that 4 extends. Merge order covers both, but the note's "other functions" understates the overlap.
  Carry: R12-NZONE-SOLVER (item ns-7)
