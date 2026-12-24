Design review: approve b54a79181a3454d1111c2a9a358ae8601fdfef71

Group R12-MOVE-M6-SOLVE-FRAME, ADR-R12-053. Every figure below was measured by this seat at the note's base 02aa84cfa6e4, with `proto/A.patch`, `proto/B.patch` and `proto/B_pins.patch` applied for the prototype. The three patches apply cleanly. The base is batch D's work head; it is not on `main`.

**Open decision.** `decision: orchestrator`: part C (the space path settles the house it billed), in this group or as a finding for the next round. No ruling is quoted here, so part C may not be dispatched. Parts A and B do not depend on it.

## The contract's steps

1. **Seam: holds.** `optimizer.py` alone owns the frame. The four steps moved ahead of the hot-water plan (`_solve_objectives`, `_compute_baseline_power`, `_start_anchor`, `_anticipatory_weights`) and the functions they call neither read nor write `_space_avail`, `_dhw_requirement` or `_combi_dhw_fraction`; the new order changes nothing. The reference's end is no longer written in place, and nothing else read that write. The frame has no branch on the path and no new write into another module's state.
2. **Shape: holds.** A and B change no behaviour. The one change of behaviour is part C, kept apart and routed. The enumerator change (A) lands before the code that rests on it.
3. **Sibling sites: covered.** `_replay_end_state` has one call site, so part C has no second one. No other check that reads the source for a moved text was found beside the one the note names in `tests/features.py`.
4. **Evidence plan: holds, with note 1 below.**
5. **Sibling designs: no clash.** NZONE-SOLVER is in the base. NZONE-CYCLE-SURFACE edits two weather functions B does not move. The solver-tank-credit conflicts are as the note says.
6. **Cost: fits L.** One production file, 389 changed lines, and the pins.

## The note's figures, measured again

| figure | the note | here |
|---|---|---|
| shared steps with more than one call site | 9 to 0 | 9 to 0 |
| `duplication_copies` / `class_excess_loc` / `module_excess_loc` / `methods_over_200` | 2/15500/20087/6 to 1/15399/20084/5 | the same |
| architecture score | +3.7054 | +3.7054, no rise |
| 50 golden scenarios | 2750 fields, 52 lines, 0 differ | the same |
| 30 other installs | 1650 fields, 35 lines, 0 differ | the same |
| solve CPU, golden / other | 240.9 / 92.2 to 240.5 / 92.5 | 172.1 / 71.8 to 172.9 / 72.3, on another machine |
| part C, settlement and saving with an approach | 8.28 and 1.08 to 2.97 and 6.38 | the same; no digit moves without an approach |
| conflicts of `optimizer.py` with d41af7ab64ec | ten, and two more with the frame | 10, and 12 |
| part A's four plants | one seam each | one seam each; 0 on the base and on B |

Suites here: `tests/guard_pins.py` passes on the base. `tests/features.py` and `tests/entities.py` were stopped before their end. Up to there `tests/features.py` on the prototype fails one check, the source-text pin the note names. `tests/entities.py` fails the same checks on both trees outside its own planted controls, and counts 1321 unpinned sites against 1309: the twelve kill records the note names. `tests/features_plan.py` and `tests/guard_pins.py` were not run here on the prototype; the note reports both at exit 0, before its last change.

Not measured here: the +5.2224 with M3's diff under both trees, the stress lane (the designer's comms ref reports 134 of 136, the two failures alike on the base), the mutation kill rate, and the lead on a combi install that plans 6.0 kW and 4.8 kW in one step.

## Notes for the fixer

1. **Add an install with a learned approach to B's comparison.** The space path holds two draws, `optimal_power` (shipped) and `heat_space` (received), and they are equal in all 80 installs of `proto/ab.py` and `proto/extra.py`. Planted on the prototype: `_solve_space_only` bills `optimal_power` in place of `heat_space`. All 80 installs stay equal. On the `shoulder` house with the approach of `proto/end_state_probe.py` the same plant moves `predicted_cost`, `predicted_savings` and `savings_percentage`. Control: base and prototype are equal on that house in every field, with and without hot water. `tests/guard_pins.py` passes with the plant in place (647 checks); whether `tests/features_plan.py` sees it was not established.
   Carry: R12-MOVE-M6-SOLVE-FRAME (item approach-cell)
2. **Part A: read a bill handed over inline.** `_Solved(predicted_cost=float(ref.objective(...)))` and the same for `baseline_cost` read 0 seams on the prototype, because the enumerator judges the two names only where they are assigned. The base has the same gap at `_build_result(predicted_cost=...)`, so B does not widen it, but B makes the bill an argument of a record in both paths. Judge the two keywords of `_Solved` as `paid_cost_of` is judged, and add the plant as a `--perturb` row.
   Carry: R12-MOVE-M6-SOLVE-FRAME (item inline-bill)
3. **M3 has handed off since the note.** At 6f7ec1d16af4 it changes 8 lines of `optimizer.py`, where the snapshot the note read changed none: `_mean_humidity` and `_step_humidity` lose their underscore. None is a line B moves; the frame adds no conflict (1 with the base, the same 1 with the prototype). Read the M3 figure of the note again on the merged tree.
   Carry: R12-MOVE-M6-SOLVE-FRAME (item m3-handoff)
4. **If part C is ruled in,** it goes red on note 1's install by design. Keep C's expected figures in its own commit, so that B is still judged on equal bits.
   Carry: R12-MOVE-M6-SOLVE-FRAME (item part-c-order)
