Design review: revise d0490521c1b3c2f1b1fbc1f8896a56406d825d89 class-open: a what-if's comfort override never reaches a zone group, because `zone_bands` is computed before `whatif.scratch_copies` applies the override, so both one-degree price tiles stop moving every group

- **Reviewed:** revision 2 of `design.md` and `spike.py` at `d0490521c1`, against the first verdict `cb8da0f715`.
- **Checked against:** the solver at `da424242e6` (#4871), which every line number below cites, `origin/main` `9f4fa043ef`, the schema's `zone_groups.py` at `561637d958`, and the umbrella `b41ce49608`.
- Token count: not reported by the harness.

Both points of the first review are closed. One new point blocks. It comes from the repair of the first point and is local to `design.md` 4, the sibling table and the evidence.

## The first review's points

1. **Per-group comfort: closed.** I wrote the rule again from the text of `design.md` 4, without the spike's functions, and ran it through the real `_setback_fields` and `get_temp_bounds` on the first review's six cases. Every floor equals the one that review asked for (day / night, group minimum 16):

   | Case | House | Group |
   |---|---|---|
   | No mode | 19.0 / 18.5 | 16.0 / 15.5 |
   | Economy | 17.5 / 17.0 | 15.0 / 15.0 |
   | Economy, house 17 | 15.5 / 15.0 | 15.0 / 15.0 |
   | Economy and open window | 16.5 / 16.0 | 15.0 / 15.0 |
   | Away at 16 | 16.0 / 15.5 | 16.0 / 15.5 |
   | Null: no figures, economy and window | 16.5 / 16.0 | 16.5 / 16.0 |

   A group warmer than the house when away is now stated, the D12 rows are corrected, and offset-after-clamp is a named mutant. The spike's `comfort` table reproduces.
   Carry: dismissed: closed by revision 2

2. **Reference thermostat: closed.** Two direct zones, -5 °C, each held call given the zones' own vector: 4.90, 4.70 and 5.00 kW at offsets 0, -2 and +1 K, the first review's three figures. The scalar target still fails (1.85 kW at +1 K). `_thermostat_held_state`, `_held_unreachable`, `_held_zones`, the baseline's step call and `_settlement_schedule` are all named with their targets, and an evidence row has the equal-target null. The slab exchange term is needed, as the note says: 32.34 kW without it against 4.50, in the spike's rerun.
   Carry: dismissed: closed by revision 2

## Revise point

1. **class-open: `design.md` 4 "Data flow" and the sibling table, `whatif.scratch_copies` (`whatif.py:107`).** It writes the overrides (`target_temp`, `min_temp`, `max_temp` and the day, night, weekend and holiday targets, `whatif.py:74-82`) onto a config that has already been through `solve_bands`. The note freezes each group's figures in `zone_bands` at that earlier moment, and `zone_configs` prefers `zone_bands`. The override then moves the house's fields, which no group reads. The note covers only "the what-if of a house that is not away". Two callers do start from a banded config:
   - **The price tiles, on every house, away or not.** `_maybe_refresh_price_tile` (`coordinator.py:10383`) passes `base=record`, and the record's config comes from `_solve_hubs(banded=True)` (`coordinator.py:6203`).
   - **The card's what-if and the simulate service while away** (`_whatif_banded`, `coordinator.py:10887`).

   Measured with the real `solve_bands`, `price_tiles.specs` and `scratch_copies`, and the note's band rule, for a group that stores **no** figures of its own (day floor / night floor / day target):

   | Ask | House fields | Group |
   |---|---|---|
   | Tile, one degree lower | 19.0 / 18.5 / 20.0 | 19.0 / 18.5 / **21.0** |
   | Tile, one degree higher | 19.0 / 18.5 / 22.0 | 19.0 / 18.5 / **21.0** |
   | Away at 16, what-if minimum 18, day 19 | 18.0 / 17.5 / 19.0 | **16.0 / 15.5 / 16.0** |
   | Null: not away, no `zone_bands` | 18.0 / 17.5 / 19.0 | 18.0 / 17.5 / 19.0 |

   With groups stored, both degree tiles would therefore price a plan with unchanged comfort. No finding asks for that. Every evidence row in the note would still pass, because each one stops at `solve_bands`. The note's second sibling command prints the `whatif.py` lines, and they have no disposition.
   - Fix wanted: add `whatif.scratch_copies` and `price_tiles.specs` to the sibling table. Say in 4 how an override reaches a group without a figure of its own, and how it reaches one with its own figure, for a banded and an unbanded config alike. One shape that fits the seams: `zone_bands` holds only what differs from the house's banded figure, so an unset figure falls through to the config, and `scratch_copies` applies the stated rule for the rest. Add an evidence row that sends `price_tiles.specs` of a banded record through `scratch_copies` and asserts that every group's target moves, with "`zone_bands` left as it was" as its mutant and the no-groups house as null.
   - Carry: R12-NZONE-SOLVER

## Decisions

- **Settled:** `adjoint_q_gradients`, `allocate_group_heat_qp` and `StepOperators.step_matrices` are not built in this round (the ruling quoted in this review's brief). The note agrees with it. The next revision should record it as ruled, not open. The umbrella and ADR-R12-033 still ask for them and need the amendment before the PHYSICS fixer starts.
  Carry: R12-NZONE-PHYSICS
- `decision: orchestrator`, open: the tank over-credit as its own group.
  Carry: dismissed: needs the orchestrator's new group
- `decision: orchestrator`, open: the `after` edge to R12-SEAM-money-settlement. The note recommends dropping it, and the reason holds: section 7 leaves the legacy figure alone.
  Carry: R12-NZONE-SOLVER

## Verified in the delta

- **Spike rerun at `da424242e6`,** both modes: every parity count, the comfort table, the held-state tables and the sag figures reproduce.
- **Seam.** `away.py` keeps the mode rules and `zone_solver.py` holds the group's own figures. Its stated imports make no cycle. Size L still fits.
- **First review's items ns-1 to ns-7** each have a place in the note, as its last section says.
- **Newer `main`.** The what-if's `floor_limits` call now takes its lift and margins from a snapshot (`coordinator.py:10977` at `9f4fa043ef`). It still splats the dict, so section 10 holds.

## Notes for the fixer

- Section 6 says the held need "never falls as T rises". That is true without gains (0 of 2,000 random two-zone houses fall) and false with unequal sun or internal gains: in 1,597 of 5,000 random houses the need falls somewhere on the path, by up to 1.68 kW. A sunny zone clamped at zero goes on warming its neighbour. The bisection still ends on a state the step can hold, because its low end needs nothing, but not always on the highest one. Correct the sentence, and let the "highest one the step can hold" test use equal gains or assert only what holds.
  Carry: R12-NZONE-SOLVER (item ns-8)
- A group that stores only one bound can invert its band: minimum 24 in a house with maximum 23 gives floor 24 over ceiling 23, and maximum 18 in a house with minimum 19 gives floor 19 over ceiling 18. The schema compares only the figures the group itself stores. `own_bands` must keep the floor under the ceiling, with a test for both.
  Carry: R12-NZONE-SOLVER (item ns-9)
- The mold floor is capped at the house's target (`_mold_floor_series`). For a group with a cooler target that cap can stand above the group's own target, so the guard would heat a store room past it. Cap each group's mold floor at that group's configured target, not the away one, or say why not.
  Carry: R12-NZONE-SOLVER (item ns-10)
- `_space_only_starts` also takes the house's one `target_temp` (5769). It only shapes a starting guess; section 11 names the function for its flag, not for this.
  Carry: R12-NZONE-SOLVER (item ns-11)
- `reference_day` keys a dict by the day's targets and `whatif.schedule_days` compares the two sides with `==`. With `[K, n]` both need nested tuples or lists, not arrays.
  Carry: R12-NZONE-SOLVER (item ns-12)
