Fix review: blocked 0cfc99a3b7d347cdd146408c4c5e1731941bef52 regression: thermal_model.py:4541 raises for a fixed-speed pump (minimum power = maximum) with a part-load derate, so every such solve fails
pending-ci: gate

Third review round of #4859, a delta review of the rebuild `handoff/r12-fix-4859-rebuild` on `da7d20be5e`. Both block items of the last blocked verdict (`probe/pre-4859-a585cd63`) are resolved, and their class is closed by command. One new block: a whole-solve failure that the base does not have. It was already in the head reviewed last (`a585cd63b7`), and the two earlier reviews missed it.

## Block

1. **A pump whose minimum and maximum power are equal, with a derate above 0, gets no plan.** `partload_factor` returns the plain number 1.0 when the band is empty. `simulate_trajectory_batch` now takes the factor once per batch (`thermal_model.py:4470`) and indexes it per step (`:4541`, `pl_matrix[:, i]`), which raises `TypeError: 'float' object is not subscriptable`. The base has no such read. The solve then ends with status `failed` and ships its fallback plan.

   Whole `optimize` solves, 3 kW minimum and maximum, 24 h at 0 C outdoors, the suite's `winter_typical` prices, derate 0.2:

   | setup | tree | status | objective | space heating, kWh | highest room, C |
   |---|---|---|---|---|---|
   | unvalved | base | optimal | 26.98 | 15.94 | 21.12 |
   | unvalved | head | failed | 9416.58 | 72.00 | 27.43 |
   | unvalved with hot water | base | optimal | 33.97 | 15.71 | 21.12 |
   | unvalved with hot water | head | failed | 75.00 | 36.51 | 22.38 |
   | valved, 300 L | base | optimal | 34.87 | 14.23 | 21.00 |
   | valved, 300 L | head | failed | 104.88 | 63.26 | 22.08 |

   Null controls: at derate 0 both trees solve to the same objective in all three setups, and with a 2 to 3 kW band the head solves at derate 0.2.

   The configuration is valid: `_power_errors` and `_partload_errors` both return no error for it, and `partload_derate_limit` sets no limit on an empty band, so the derate is kept. By reading, not measured: `draw_range.solve_band` holds the learned minimum at or under the learned top, so a pump configured with a band can reach the same state in its solve copy.

   On a copy, building the matrix only where the maximum is above the minimum gives the base's objective, energy and temperatures in all three setups. The scalar walk, the inverses, the hot-water laws and the published prices do not raise on an empty band, so this is the one site found.

   Owed: the repair, and a check that solves or batches a pump with equal minimum and maximum power at a derate above 0, for one and two zones. No check of `features_model.py` covers it: 408 pass at this head.
   Carry: dismissed: owed inside this pull request before it merges

## The earlier block items

- **`combi_dhw_net_series` without the compressor's level (6086 and 1992): resolved.** The scored series takes `heat + dhw`, and the flux exchange passes the space plan it fixes. My own solves, combi 300 L, valve manual, -8 C, derate 0.3, scored series against the per-step law at both legs: 4.4544 to 0.0000 kWh in one zone and 3.2472 to 0.0000 in two, with 26 and 20 two-leg steps at this head. The descent's series, whose space draw is its unknown, is now named in the body as residue with that reason.
  Carry: dismissed: resolved at this head
- **`dhw_cap_per_cop_kw` without the COP floor: resolved.** `dhw_heat_kw` over `delivered_heat_kw` at derate 0.3, 3 kW, tank at 50 C: 0.84 to 1 at COP 1.2, 0.98 to 1 at 1.4, 1 at both ends at 2.0. At half the taper it is 0.5 everywhere, and at derate 0 nothing moves.
  Carry: dismissed: resolved at this head
- **The class, by command.** A search of the package for `combi_dhw_net_series(`, `combi_dhw_net_kw(` and `_combi_dhw_exo(` returns the published walk, the scored series and the exchange, all with the level, and the descent, the named residue. A search for `dhw_cap_per_cop_kw(` returns three calls, all with the COP.
  Carry: dismissed: closed at this head
- **Conflict with main: none.** `git merge-tree` exits 0 against main `957fc661c1`. Against `e66aa3c189`, without the merge drivers, it gives the same tree as with them, and the production and docs diff of that merge is this branch's own diff line for line.
  Carry: dismissed: resolved at this head
- **The stress cost of the supply ceiling: gone from the rows I re-derived.** `stress.py`'s own meter, base then head: `summer/1z/dhw` 210616 and 210616, `summer/2z/dhw` 80440 and 80440, `light_new/shoulder` 1337190 and 1337190, objectives equal. `light_new/winter` 3650834 and 5653394, 1.55x against the 1.80x limit.
  Carry: dismissed: resolved at this head

## Notes

- Note: owner-cost: a two-zone house without hot water, no valve, summer day at a 28 C flow, takes 75552 steps on the base and 634464 here, 8.4x, for the same objective. The body states it to the owner and no ruling was in this review's packet. No stress scenario covers it.
  Carry: dismissed: already put to the owner in the body
- Note: carry-route: the body dismisses its three forward carries because the groups are on no roster. They are on the live round-12 roster now (`handoff/audit-r12-roster`), so the body should name them. The first is the hot-water planner's derate at its own draw. The planner is also called again beside a fixed space plan in the exchange, so "before a space plan exists" is not the whole reason.
  Carry: R12-SEAM-solver-dhw-legs
- Note: carry-route: likewise items dr3-5 and dr1-5 of the design reviews.
  Carry: R12-SEAM-solver-objective
- Note: carry-route: likewise `direct_excess_kw` per circuit.
  Carry: R12-NZONE-PHYSICS
- Note: body-claim: "with no derate and below every bound, the floats are main's" holds, but the setup table has no row for an empty power band, where the derate does nothing by definition and the plan must be the base's.
  Carry: dismissed: a body wording settled with the block item

## The rest of the delta

- The rebuild's first commit `9eb038d0b8` carries the patch reviewed at `a585cd63b7`: its production, docs, `features_model.py` and `wood_advisor.py` lines differ from it only in blank lines and the order of two neighbouring functions in the diff. The later commits are the delta read here.
- `fd_gradient.py` is the old kernel moved: its four functions equal the old text apart from the name of the first.
- `_Descents`: 24 random unvalved plants (one and two zones, 28 to 40 C flow, -5 to 23 C outdoors, derate 0 and 0.2, with and without hot water, five price curves). The shipped plan and objective equal those of the solve under the law throughout in all 24. A lifted batch refused exactly 0 and stayed finite, and the held batch equalled the scalar walk to the bit, in 400 cells of extreme masses, splits and starts.
- Mutants on copies of this head, `features_model.py`: the level dropped from the scored series, from the exchange's call and from its series; the COP dropped from the cap, the forward law, the per-COP reading and the top-up; never returning to the law; the memo kept across the switch. All 9 red, each on the check the body names. An inert comment: green.
- Every structure budget that moves goes down. `VERSION`, the manifest, the release notes, `tests/golden` and every policy file are the base's.
- At this head: `features_model.py` 408 ok, `guard_pins.py` 636 ok, `wood_advisor.py` 38 ok, `structure.py` and `class_ratchet.py` pass.
- `env_drift.py --all` against main: no scenario drifts. It exits 1 on eight stale claims, all lines of a `claimed_drift.txt` that is byte-identical to main's, so inherited and not this branch's.
- The instruments behind these figures are this reviewer's, except the stress meter and the suites.
- Not run here: `entities.py`, `features.py`, the full `stress.py`, the mutation table, `arch_score.py` and the finders' harnesses. No check run exists for this head.

RESULT blocked: 2 of 2 earlier law seams closed, 1 production regression open
