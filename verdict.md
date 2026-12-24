Design review: approve 3dad8dc1cabb7106d9bedabee52aa564c873fac2

- **Reviewed:** revision 3 of `design.md` and `spike.py` at `3dad8dc1ca`, against the verdicts `cb8da0f715` (round 1) and `6d84dbc382` (round 2).
- **Checked against:** the solver at `da424242e6` (#4871), `origin/main` `9f4fa043ef`, the schema handoff `ca6960e5ec`, the umbrella `78359e6f99` and the amended ADRs at `d3822d5065`. `optimizer.py` lines are at `da424242e6`, all others at `9f4fa043ef`.
- Token count: not reported by the harness.

All three earlier points are closed. The table of readers and writers in section 4 misses one reader of the floor array. It is a note and not a revise point: the site only builds a candidate that the solve adopts if it is cheaper, so no choice there can give a wrong plan, and the shape of the design does not change. It must still be handled, because left alone it fails when groups are stored (item ns-13).

## The three points

Points 1 and 3 were checked with a second implementation, written from the text of section 4 and not from the spike, run through the real `solve_bands`, `price_tiles.specs`, `scratch_copies` and `get_temp_bounds`.

1. **Round 1, per-group comfort: closed.** Round 1's cases give the floors that review asked for (day / night):

   | Case | House | Group, minimum 16 | Null: group without figures |
   |---|---|---|---|
   | No mode | 19.0 / 18.5 | 16.0 / 15.5 | 19.0 / 18.5 |
   | Economy | 17.5 / 17.0 | 15.0 / 15.0 | 17.5 / 17.0 |
   | Economy, house 17 | 15.5 / 15.0 | 15.0 / 15.0 | 15.5 / 15.0 |
   | Economy and open window | 16.5 / 16.0 | 15.0 / 15.0 | 16.5 / 16.0 |
   | Away at 16 | 16.0 / 15.5 | 16.0 / 15.5 | 16.0 / 15.5 |

   Carry: dismissed: closed by revision 2, still closed
2. **Round 1, reference thermostat: closed.** Section 6 changed only in the sentence about the held need, and that is now right. The spike reproduces 4.68, 4.50 and 4.77 kW with each zone's own target and 40.68 and 1.74 kW with the scalar one. The own-target figures also follow by hand: the exchange cancels in the sum, which leaves the UA times the two gaps to outdoors.
   Carry: dismissed: closed by revision 2, still closed
3. **Round 2, an override reaches every group: closed.** For a group that stores no figures: the lower tile gives 20.0, the higher one 22.0, and away at 16 with an ask of minimum 18 and day 19 gives 18.0 / 17.5 / 19.0. These equal the house, where revision 2 gave 21.0, 21.0 and 16.0. Over 4,500 random houses with seven groups each, with and without away, economy and an open window:

   | Check | Cases that fail |
   |---|---|
   | A tile moves every target of the group by its degree, floor and ceiling still | 0 of 63,000 |
   | The same without `zone_shift_c` (mutant, one third of the houses) | 14,118 of 21,000 |
   | A group without figures equals the house after an ask | 0 |
   | Not away, an ask equals saving the setting and solving | 0 |
   | Floor under the ceiling | 0 |

   Carry: dismissed: closed by revision 3

## The table of readers and writers

- **Writers: complete.** After construction, the configuration a solve reads is written only by `publish_config` (4354, 10617), `_solve_hubs` (6146 to 6163) and `scratch_copies`. `scratch_copies` has one caller, and `async_simulate` the four the note names.
- **Config readers: complete.** All ten `target_temp` lines of R7 and the lines of R8 match the code. `get_temp_bounds` and `get_comfort_temp` are called only where R2, R5, R6 and the sibling table say.
- **Array readers: one missing,** `_derive_hold_schedule`, item ns-13. The others are in sections 3, 6, 7 and 9.
- **The key `zone_shift_c`.** The quiet-window and wood readers ignore a key they do not know, the store admits any numeric one, and the service schema refuses it, as the note says.

## The delta

- **Spike rerun,** every mode at `da424242e6` and `override` at `9f4fa043ef` too: the figures in the note reproduce, and the two `override` outputs are identical. The other three BLAS kernels were not rerun.
- **Seam.** `away.py` still owns the mode rules, `zone_solver.py` the group's figures, and the two new one-line edits go into the module that owns each rule. No import cycle.
- **Sibling designs.** Of the other `design/*` refs, all searched except the N-zone physics ones, only `r12-seam-solver-objective` names the functions of section 4. It leaves `_build_comfort_bounds` and its four-part return alone, so nothing clashes.
- **Decisions.** None is open. The three functions not built agree with this review's brief and the amended umbrella.

## Notes for the fixer

- `_derive_hold_schedule` (5312, called at 4999) reads the floor array and is in no table. It runs `targets[hold] = floors[hold]` with a mask of n steps. With floors `[K, n]` that raises an IndexError on a house with groups and a valve the plan may write. The valve has one target, so pass it one series per step, for example the highest of the zones' floors, and add a test that solves a house with groups and `smart_write` on a day with a price peak.
  Carry: R12-NZONE-SOLVER (item ns-13)
- Section 9 takes the away drop as "its own minimum less its floor after step 2 of 4", but section 4 no longer has numbered steps for writing. The figure is the group's stored minimum less its entry's `unwidened_min_temp`, or `min_temp` where no rule widens. A group that stores only a maximum needs the house's minimum before away, which is the banded unwidened minimum plus `away_floor_drop_c`, cut to 0.5 K under its maximum.
  Carry: R12-NZONE-SOLVER (item ns-14)
- `mold_cap_c` is a house figure kept in the entry for a group that stores only a minimum, a maximum or a night figure. While away, a card ask that raises the target lifts the house's mold cap but not that group's. Take the cap from the scratch target where the group stores no day figure, or state the difference.
  Carry: R12-NZONE-SOLVER (item ns-15)
- The stack section does not name R12-SEAM-modes, which the amended umbrella and ADR-R12-033 put before this group. Check that it has merged before dispatch.
  Carry: R12-NZONE-SOLVER (item ns-16)
- The umbrella lists `optimizer.py`, `rooms.py` and `ledger.py` as this group's files. The note now edits `away.py`, `whatif.py` and `price_tiles.py` and leaves `ledger.py` alone. The roster row should say so, so that groups in flight on those files are ordered.
  Carry: R12-NZONE-SOLVER (item ns-17)
- `zone_solver.py` also needs `ECONOMY_ABSOLUTE_FLOOR` from `const.py`; the import list in the note omits it. Import it, never write 15 again.
  Carry: R12-NZONE-SOLVER (item ns-18)
