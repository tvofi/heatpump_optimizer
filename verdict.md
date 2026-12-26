Design review: approve 819eae91ebd7e64665214dadadceda30e9bc6f6d

Reviewed: `design.md` revision 2, base `fa4cebecc8`. Paths without a folder are in `custom_components/heatpump_optimizer/`. Points 1 and 2 of the first review (1ff6a2ee02) are answered and hold when run again. Notes 6 to 12 are in the note. The coordinator's rulings are written into section 4 as given. Part 1 can go to a fixer when R12-SIMPLIFY-P08 hands off; it had no handoff ref when this was written.

One ordering decision is open (point 1). It concerns part 2 and R12-ONE-ENGINE-CPU, not the content of part 1.

## Decision, not a revise point

1. decision: orchestrator. **R12-ONE-ENGINE-CPU and part 2 rewrite the same step and have no order between them.** The CPU row's files are `zone_physics.py` and `zone_solver.py`, it starts at P08's handoff, and its row still says "no plan bit changes" and "within one percent of today's solve". Part 2 removes the step that row would speed up (`s_inv`, `alpha`, `beta`, `k_slab_eff`), and the note's limits are "measured on the exact step". Recommended: the CPU row starts on part 2's head, and its row takes the two limits of section 4 (30 s for every house a user can set up; median at most 1.1 times main's). The roster's one R12-ONE-ENGINE row also needs its four parts, since its `after` list holds for part 4 only.
   Carry: R12-ONE-ENGINE-CPU (item order-with-part-2)

## Notes for the fixer

2. **Part 2 costs most where there are many zone groups, and the note does not measure it.** The new matrices are 2K by 2K, where the released step's is K by K. The spike's step on this box, 192 quarter-hours, best of 5, exact against released:

   | Groups | No valve, 1 row | No valve, 97 rows | Valve, 1 row | Valve, 97 rows |
   |---|---|---|---|---|
   | 2 | 0.90 | 1.10 | 0.96 | 1.33 |
   | 4 | 1.65 | 1.57 | 1.48 | 1.13 |
   | 8 | 1.06 | 1.48 | 1.41 | 1.17 |
   | 16 | 3.06 | 1.86 | 1.24 | 1.80 |
   | 32 | 14.6 | 5.2 | 2.2 | 1.8 |

   The smaller ratios carry noise. These are simulations, not whole solves. Part 2's handoff gives the whole solve of houses with 4, 16 and 32 groups, before and after, and says whether each stays under 30 s. A group with a direct emitter needs no slab row, so the matrix need only be as large as the house's nodes; that is a general shape, not a case. If 32 groups pass 30 s, part 2 waits for the CPU row as part 4 does.
   Carry: R12-ONE-ENGINE (item part2-many-groups)
3. **"Parts 1 to 3 touch no coordinator" does not fit part 1's own list.** `stored_splits` and `read_groups` are handed `zone_groups` by `coordinator.py` itself (3652, 4407, 5896 to 5897). The judge's rows for them and for `reanchored` (D1-133, 415, 425, 426) say they go "together with the engine"; only the display rows may go first. So take these four rows in part 4, where the coordinator is open anyway, and keep part 1 to the parameters, the display rows and `split_zones`.
   Carry: R12-ONE-ENGINE (item part1-coordinator-rows)
4. **The lower floor has two names.** `legacy_zone_groups` calls it `lower`; the learner's key is `LOWER = "lower floor"`, and its store keys are `lower_floor_loss_ratio` and `lower_floor_loss_samples`. Run over the list, `stored_splits` given a store with ratio 1.4 and 9 samples returns `{'lower': ratio 1.0, 0 samples}`: what the house learned is dropped without an error. The goldens hold no such store, so they stay equal. Whichever part moves these functions adds a check: a two-floor store loads, publishes its ratio and saves back with the same bytes.
   Carry: R12-ONE-ENGINE (item lower-floor-id)
5. **A sixth place depends on the total times `emitter_share`.** `zone_learning.replay_params` closes a circuit whose thermostats do not call by lowering its `emitter_share` and raising `emitter_design_delta_t`. While stored groups stay at the nameplate the conductance list still reads both, so nothing is wrong today or after emitter part 2. Once a group's own conductance is learned (emitter part 3), a list that returns the learned figures ignores both, and a closed circuit draws in the replay. The replay must close the circuit in the owner's list, by the approved emitter design's `water_moves`. Check: a group with learned emitters whose thermostats are all closed draws 0 in the replay.
   Carry: R12-OWNER-EMITTER-P3 (item replay-closed-circuit)
6. The roster row of R12-OWNER-EMITTER-P2 does not mention the conductance list this note gives it, and its seat has already been claimed. The note's fallback (part 4's first commit) covers a miss, but the seat should be told.
   Carry: R12-OWNER-EMITTER-P2 (item conductance-list)
7. Two of the judge's rows have no part in section 4: D1-335 (`SplitZone.air_c`) and D1-383 (`house_slab_c`). Both read zone state, so they belong with part 4.
   Carry: R12-ONE-ENGINE (item unassigned-rows)
8. The null of parts 1 and 2 counts 50 golden scenarios. There are also six coordinator scenarios (`coord_*`), one with two zones. They belong in the null of both parts.
   Carry: R12-ONE-ENGINE (item null-coordinator-goldens)
9. Two more single callers of `simulate_step`: `diagnosis.py` 56 and `flow_lift.py` 239. The loops the note names are the right ones: `topology.py` 1613, `away.py` 286, `optimizer.py` 6466 and 6601.
   Carry: R12-ONE-ENGINE-CPU (item scalar-callers)

## The first review's points

| Point | Now |
|---|---|
| 1. Learned emitters | In section 1, with an owner, five readers, a matrix row and a fallback. `circuits.py` run again on 1e047a5b3d gives the committed output line for line: two floors at evidence 0.5 and 1 are off by 0.55 and 1.01 K with the old shape, 0.001 K with the list. My own search at that commit finds the same five readers behind a valve, plus point 5 above |
| 2. Part 1 to the bit | A legacy zone's loss is its own weight, no tolerance. `own_weight.py` run again: 0 of 20,000 one-zone houses, 0 of 20,000 two-zone, 0 of 40,000 with stored groups move; the old shape moved 1,447 and 3,355 |
| 3, 5. Acceptance, four parts | In section 4 as ruled; a null has no tolerance |
| 4. Solve time | In section 4 as ruled: part 4 only with or after the CPU row, at both limits |
| 6. Five variants | In section 2, and for the houses still owed |
| 7. Part 3 in one plant | In section 3; 12 houses owed |
| 8. Docstring | In section 3 |
| 9, 10. Checks and other names | In section 7, with the split of the class check |
| 11. Scalar loops | In section 6; see point 9 |
| 12. Actuators, combi | Rows in section 5; the combi rows are a condition of part 4's merge |

## The contract's other steps

- **Seam**: one owner per concern: `zone_groups.py` the list, `zone_physics.py` the step, `emitters.py` the conductance. No new write path.
- **Matrix**: every supported combination has a row, and each row not yet compared names its test or the merge it holds back. That is enough for a design. It is not evidence that part 4 makes no setup worse: 995 houses, the combi rows and the closed-loop lives are still owed there, and closed plans of stored groups in part 2.
- **No special case**: one rule added, for every circuit behind a valve, and no constant. The direct slab's own branch goes, and none is put in its place.
- **Cost**: four handoffs of M, S, S and L fit the XL row.

Run here: `cut.py` on a clean base (75 lines in, 1,236 out, 1,161 net, as the note says); `own_weight.py`; `circuits_edit.py` and `circuits.py`; `step_laws.py` (smallest coefficient -4.8e-11, drift 7.3e-11, group errors 0.0318 to 0.0000 K without a valve and 0.0133 to 0.0152 with one); `read_duel.py` on the committed rows (7 / 62 / 1 and 2 / 67 / 1). The timing of point 2 and the store check of point 4 are this reviewer's own.

Not run: any product test, the 70-house comparison itself, the golden solve times, the architecture score of the spike, combi stores.
