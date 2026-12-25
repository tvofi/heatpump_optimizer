Plan review: revise ec69b6c6ca79cdc7ac5f89a21d68fc65aee706ad the learned-setting faults are not counted, and part 0 of the layered store is neither the part its design builds nor released ahead

The four points of the last review are answered, and every printed date I re-ran is right. Two rows need correcting. With both counted, the replay closes on 2027-01-05T01:17Z at coordinator cap 3: 20 h past the target, not 3 h inside it.

Read against live roster 8a7c69653c (the plan used df365ea651), main 659aa761a9 and the layered design at 64246a40. That design has no verdict yet, and its second revision came 14 minutes after this plan.

## Must change

1. **Give the learned-setting faults (#4926, #4927, #4928) a row of their own.**
   - **Not counted today.** The plan names none of the three. The live roster puts them in R12-CLASS-CLOSE-PRODUCT as two more carries. The replay prices a carry at 0.28 h, so the whole repair costs 0.56 h, and the closing date does not move.
   - **Why that is too little:** the carry asks for one rule for every learned setting, the options page and the action giving the same result, a notice on the page, one test per setting and a root cause beside it.
   - **Why the place is wrong:** in the replay the closing group starts on 12-30T15:33Z. The seat for the comments in the code starts 13 h before that, and the product's texts do not wait for the closing group. New code and new page text would come after both were read.
   - **Needed:** one production row, size M or L. It starts at the handoffs of R12-OWNER-EMITTER-CONDUCTANCE and R12-MOVE-M8-LEARNER-STATE and merges behind both, as the carry says. The six text groups and R12-CLASS-CLOSE-PRODUCT wait for it.
   - **Price:** `_reanchor_heat_loss` is in `coordinator.py`, so the row takes a coordinator slot unless M8 has moved that function out. With a slot the round closes on 01-04T15:59Z; without one the date stays.
   Carry: R12-CLASS-CLOSE-PRODUCT

2. **Write part 0 of the layered store as its design has it.**
   - **Another change:** the row R12-OWNER-COMBI-LAYERED-P0 lists `pump_arbiter.py` only and leaves two candidates open. The design takes the second, two ordinary tanks, and lists the arbiter change under its lost alternatives. The first note (79d9d456, 40 minutes before this plan) already said so.
   - **Other files:** `__init__.py` (a migration of stored settings), `const.py`, `thermal_model.py`, `coordinator.py`, and `config_flow.py` with the setup question in six languages. The design says part 0 touches none of what D2 rewrites in `optimizer.py`, so the plan's rule "then part 0 goes behind D2" does not follow from it.
   - **Price:** part 0 then takes a coordinator slot. That alone closes the round on 01-04T15:59Z, 11 h past the target, at size M and L alike.
   - **No row for the picture:** the design's part 2 draws the store as one tank in the process view, as tvofi asked. Name P17 or a row of its own.
   - **Open for tvofi:** the design asks five things (its section 10). The plan's list has none of them, and at least the first, a little more missed hot water in five cells, comes before the build.
   Carry: R12-OWNER-COMBI-LAYERED

3. **Part 0 is not released ahead, by the plan's own dates.**
   - The plan sends it out "in the first stamp without the setup flow". The setup flow merges on 12-27T03:58Z. Part 0 merges on 12-28T10:31Z, or at about 12-27T08:00Z if its seat starts at once. Both are later.
   - After the setup flow has merged, no stamp may go out until the layered group merges on 12-28T23:12Z. So the repair of cold rooms in v11.2.0 waits for the whole new store model.
   - **Needed, one of two:**
     - Let R12-NZONE-CONFIG-FLOW merge behind part 0. In the replay this leaves the plan's date at cap 3 where it is, and with the design's part 0 it closes on 01-04T15:41Z, no later than without the edge.
     - Or let the stamp rule name part 0 and not the whole group, if the approved design shows that part 0 already ends the fault the rule guards against. By the design the old combi code is dead once part 0 is in.
   Carry: R12-OWNER-COMBI-LAYERED

4. **Print the closing date again with points 1 to 3 in it, and say that the target is passed.** tvofi decides on this date.

   | arm | cap 3 | cap 2 | half speed, cap 3 |
   |---|---|---|---|
   | revision 20 as handed off | 01-04T01:53Z | 01-06T04:40Z | 01-13T05:48Z |
   | learned settings as a row, with a coordinator slot | 01-04T15:59Z | 01-06T09:12Z | 01-14T09:58Z |
   | learned settings as a row, without a slot | 01-04T01:53Z | 01-06T04:40Z | 01-13T05:48Z |
   | the design's part 0 | 01-04T15:59Z | 01-06T01:52Z | 01-14T09:58Z |
   | **both, each with a slot** | **01-05T01:17Z** | **01-07T02:06Z** | **01-15T04:36Z** |
   | both, and the rest of the layered store takes a slot too | 01-05T20:16Z | 01-07T23:01Z | 01-16T18:32Z |

   - The last row counts if part 1 of the design still edits `coordinator.py`; the design lists that file for the group as a whole.
   - The model fills slots first come, first served, and the plan calls differences under about 10 h unreliable. The margin it claims is 3 h, so "inside the target" cannot be held either way.
   Carry: R12-CLASS-CLOSE-PRODUCT

**What happens next.** Revisions 16 and 18 were sent back too, and the contract allows no third round after two. So the plan goes to tvofi with these four points open, and needs no further review round first. None of them holds the other groups the plan starts now. Only the start of part 0 waits, for its design's approval.
Carry: dismissed: process statement only

## The last review's four points

| point | answer |
|---|---|
| 1. Place the layered store, take the small combi row out | **answered**: absorbed in the row, the `after` lists and the replay; the engine's design waits for the layered note; the stamp rule names the group. Part 0 is new and is points 2 and 3 above |
| 2. An owner for the judge's combi list | **answered**: 15 rows, the split with P08 and P09, the two missing files and the four behaviours are in the rows |
| 3. D2's edges on P08 and P11 | **answered**: all three groups on both, record run again |
| 4. P13's four files in P04 | **answered** |

- **The ruling on pump control** is in the row and marked `pending owner confirmation`. It holds no start.
- **Both notes** are answered: the 133 unproven rows are a carry of R12-CLASS-CLOSE-PRODUCT, and P17 has no stop date.
Carry: dismissed: all points answered

## What else moved, and holds

- **The dates.** `nodefer_replay.py` run here gives cap 3, cap 2 and half speed as stated. On the newer roster every line of its output is the same.
- **The critical path** ends as stated: R12-CLASS-CLOSE-GOV, R12-OWNER-STATELESS-DOCS, R12-CLOSEOUT-CLEANUP. The stale documents cost 4.8 h at cap 3, and the playbook has 5 h of room.
- **Every group is named.** All 190 groups of the live roster stand in PLAN.md, and the groups the plan calls counted are in the replay.
- **#4921** has no roster row and is still open at 08c3871890. The plan says so and asks the orchestrator for the row. Add it before the cleanup starts, because the cleanup deletes branches.
- **`plan_audit.py objective-check`**: OBJECTIVE PASS, the stored output apart from its line naming the written record.
Carry: R12-CLOSEOUT-CLEANUP

## Note, not blocking

- The issues #4926 to #4928 say "Repair planned in: group R12-CLASS-CLOSE-PRODUCT". Change that line when the new row exists.
  Carry: #4926

## Limits

- No suite, solver or removal run was made. The design's measurements are taken as given.
- The sizes of the two rows are this review's reading. M and L give the same closing date in every arm where both were run.
- The third revision of a design, or a design review that sends this one back, is not priced.

Evidence: `ev/HEAD.txt`, `ev/arms.py`, `ev/part0.py`, `ev/part0_order.py`, `ev/arms.txt`.
