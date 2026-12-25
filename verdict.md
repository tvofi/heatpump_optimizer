Plan review: revise b6cb9ee3c9b4c9256fa7e7b762284ec8e25a0b1d the layered combi store is not placed and R12-NZONE-COMBI-PLAN would build the same question a second time

The order, the optimization and the closing date hold. Four corrections to rows and text are needed; none moves the date in the replay at coordinator cap 3 or 2.
A second reading needs these four points only.

Reviewed against the live roster at caf62ed39a (the plan used 62154548ad), the judge's record b752a0e03207 and main ab7f45c2ad.
`design/r12-owner-combi-layered` was not published when this was written, so what that group deletes is read from its brief and from the code, not from an approved note.

## Must change

1. **Place R12-OWNER-COMBI-LAYERED and take R12-NZONE-COMBI-PLAN out.**
   The plan starts R12-NZONE-COMBI-PLAN now on D2's head and lets its two-plan comparison ship. The owner group answers the same question with another store model, so that work would be built and then deleted.
   Needed:
   - R12-NZONE-COMBI-PLAN is absorbed, as P13 is in P04. It leaves the "start now" list, the `after` lists of the six text groups and of R12-CLASS-CLOSE-PRODUCT, and the replay. R12-OWNER-COMBI-LAYERED takes its place in each.
   - R12-OWNER-COMBI-LAYERED (XL, opus): design now. The build starts at its design approval, D2's merge and the handoff of P08. It merges behind D2 and P08.
   - R12-ONE-ENGINE: the design seat starts when the layered note is approved, not now, because it must read that note. The build starts at the layered handoff too, and merges behind it. This is a rule and not a neighbour: both change the store path in `thermal_model.py`, `valve_store.py` and `zone_physics.py`.
   - The release rule names this group: no stamp with the setup flow in it before R12-OWNER-COMBI-LAYERED has merged. In the replay that bars a stamp from 12-27T03:58Z to 12-28T23:10Z, 9 h longer than with R12-NZONE-COMBI-PLAN.
   Carry: R12-OWNER-COMBI-LAYERED

2. **Give the judge's combi list an owner, and say what P08 and P09 leave alone.**
   Revision 17 sends the list to "the review of the combi store rebuild" and gives it no group. Revision 18 does not name it. It is 15 rows of `decisions.tsv` (group COMBI) and the section "Combi store" of `VERDICT.md`. Under tvofi's order it needs a row, and the layered group is that row.
   What the layered group may delete in the files of P08 and P09, for its row:

   | file | code | today's owner | needed |
   |---|---|---|---|
   | `dhw_charges.py` | `CAP_REPAIR_WORK` and the spent count in `repair_caps` (C4b) | P08 | P08 removes them, as the judge says; the layered group then decides on what is left of `repair_caps` |
   | `optimizer.py` | `_with_buffer_exo`, two rows of M11 | P09 | P09 leaves these two; the layered group deletes or merges them |
   | `optimizer.py` | `_tighten_buffer_caps`, three rows of M11 | P09 | stays with P09: a separate buffer uses it too |
   | `optimizer.py` | `_combi_flux_exchange`, `_COMBI_EXCHANGE_ROUNDS` (C6, six rows), `_combi_dhw_exo`, `_cycle_flux` | nobody | layered group |
   | `optimizer.py`, `dhw_planner.py` | the combi arm of the shortfall reading | P09-SHORTFALL says "goes to the rebuild" | name the layered group there |

   Outside those files: C7b, the repeated outlet test and the combi floor's three call sites, in `thermal_model.py`, `valve_store.py` and `zone_physics.py`. The last two are missing from the group's file list, and so are `dhw_charges.py` and `dhw_planner.py`.
   The row also takes over the four behaviours the judge says must still show (C2, C5, C7, C9).
   Carry: R12-OWNER-COMBI-LAYERED

3. **P08 and P11 have no edge on D2.**
   Their `after` lists are empty, while their briefs now say "the merge waits for the `after` edges". Read from the row, nothing holds the merge. P10, the CPU row and emitter part 2 carry the three D2 groups.
   Needed: the same three edges on P08 and P11, and the plan's own record run again. P02 and P05 have the same gap on D1, but D1 is merged (e404079adf), so they need nothing.
   Carry: R12-SIMPLIFY-P08

4. **P04 leaves out four files of P13.**
   P13's 38 rows also stand in `quiet_windows.py`, `running_signal.py`, `sensor.py` and `whatif.py` (five rows: D1-254, 265, 268, 317 and 319). P04 lists only the coordinator, `inputs.py`, `freq_control.py`, `entry_tasks.py` and `solve_gate.py` beside the arbiter.
   Needed: add the four files, or those rows are lost with the absorbed group.
   Carry: R12-SIMPLIFY-P04

## The orchestrator's ruling on open point 3

- **Write it into R12-SEAM-actuation-feedback-P2:** both arms at the same six solve minutes; a row is worse where the mean is above zero by more than its own error; the same pairing rule as everywhere else.
- The row's text already measures this way. Its sentence "so tvofi is asked" and open point 3 change to the ruling.
- The plan says the reading touches tvofi's words "beyond the null control's noise". CLAUDE.md records such a case as `pending owner confirmation`, so keep one line that says so. It holds no start.
  Carry: R12-SEAM-actuation-feedback-P2

## Dropped edges: is one a rule?

- **P13 behind P06: a neighbour.** Both edit `coordinator.py`, in different functions (P06: `_record_accuracy`, `_predicted_next_room_temp`; P13: none of these).
- **P17 behind D1 and F: nothing lost.** P16 holds the same eleven edges and P17 waits for P16.
- **P12 and P16 behind D1, in the replay only:** the rows keep the edges, F's head contains D1, and D1 is merged.
- **The setup flow behind the combi row, replaced by the stamp rule: a rule, and kept as one.** It must name the layered group (point 1).
- **The engine has no edge on P08, P09, P10 or M6: a neighbour.** None of its 127 rows is in `optimizer.py` or `zone_solver.py`. With the edges put in, the date does not move.
- **P03 before P04, kept on the critical path:** a rule for the merge, since P04's functions get values that P03's functions compute. It is weak for the start: no function is shared. Starting P04 on F's head closes 7.2 h earlier at cap 3 and nothing at cap 2. That is under the plan's own 10 h limit, so it is an option and not a demand.
- **Pump control part 2 behind P04: keep.** Without it the round closes 1.3 h later, because the coordinator slots reorder.
  Carry: dismissed: no edge change needed

## The groups that came back

- **R12-ONE-ENGINE:** 127 rows, and its eleven files are exactly the files of those rows. The judge's conditions (D1, D, the setup flow, the CPU first) are all met through its edges.
- **R12-ONE-ENGINE-CPU, R12-MOVE-M7-STORE-SCHEMA, R12-MOVE-M8-LEARNER-STATE, R12-OWNER-EMITTER-P2 and -P3, R12-SIMPLIFY-P14:** hold as written. M8 is counted and not prototyped, and no score gain is claimed for it.
- **R12-SEAM-actuation-feedback-P2:** #4402, #4403 and #4747 stand in this row and in no other. Holds with the ruling above.
- **P13 in P04:** holds with point 4.
- **R12-NZONE-COMBI-PLAN:** does not hold (point 1).
  Carry: dismissed: covered by the numbered points

## The closing date

`nodefer_replay.py` run here gives every closing date the plan prints. The arms below are in `ev/arms.txt`, run on the newer roster; the plan's own arm reads the same on both.

| arm | cap 3 | cap 2 | half speed, cap 3 |
|---|---|---|---|
| before the optimization | 01-06T21:10Z | 01-06T21:10Z | 01-18T20:20Z |
| revision 18 as handed off | 01-01T19:06Z | 01-03T21:53Z | 01-08T16:14Z |
| **with the layered group as asked in point 1** | **01-01T19:06Z** | **01-03T21:53Z** | **01-08T16:14Z** |
| the same, D2 one day late | 01-01T19:06Z | 01-04T17:42Z | 01-08T16:14Z |
| the same, D2 two days late | 01-02T13:23Z | 01-04T07:24Z | 01-10T04:47Z |

- **On the chains:** the layered group is not on the critical path. It is handed off at 12-28T05:15Z; the engine cannot start before 12-28T20:32Z, when M8 is handed off. A design of 24 h in place of 10 h also leaves the date where it is (that arm starts the build at D2's merge).
- **What it costs is margin at cap 2.** With D2 a day late the round passes the target of 01-04T05:19Z by 12 h; revision 18 as handed off stays inside it. The plan should print that row.
- **Order against P08 and P09:** the group before P08 and P09 closes 3.3 h later at cap 2, and the group behind both 9.5 h later. Behind P08 alone costs nothing.
- The limits the plan states still apply: the date needs seats that start at handoffs, and the engine's rework of goldens is not priced. A layered design that fails its review is not priced either.
- `plan_audit.py objective-check` run here: OBJECTIVE PASS, the stored output apart from its line naming the written record.
  Carry: R12-OWNER-COMBI-LAYERED

## tvofi's order

"Do not defer work to round 13, even if it means delaying round closure. That is always the rule. But try to optimize the plan first".

- **Kept:** no row has a stop date or a way to round 13. The two placements left there are tvofi's own, and the optimization came before the date.
- **Not yet kept:** the judge's combi list (point 2).
  Carry: R12-OWNER-COMBI-LAYERED

## Notes, not blocking

- The plan says no row owns the judge's 133 unproven rows. The verdict's table reads 139, and it orders nothing for them. Work with no owner leaves the round unseen, so R12-CLASS-CLOSE-PRODUCT should carry the list and state its disposition before the round closes.
  Carry: R12-CLASS-CLOSE-PRODUCT
- P17's row still asks for an answer on the pictures by 12-29T11:00Z, beside "No stop date". Keep it as the date after which the closing moves, or remove it.
  Carry: R12-SIMPLIFY-P17

## Limits

- No removal, suite or solver run was made. The judge's measurements are taken as given.
- "May delete" in point 2 is this review's reading of the combi code on the combi repair branch ded178cfbf. The approved design decides.
- The layered group is priced with a 10 h design, as the plan prices its other hard designs, and an XL build.

Evidence: `ev/HEAD.txt`, `ev/arms.py`, `ev/arms.txt`.
