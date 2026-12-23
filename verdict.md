Design review: revise f2d6455238bdc7416478924f1ac494d6ee6bd2f5 seat-refused

**The design moved under the review. This is a stop, not a round, and not a verdict on the design's merits.**

- Refusing line: `bus: REFUSE: push-design-verdict: the verdict names e7035ba5fe9f431a772dfe457affc106bd57eee7 but design/r12-seam-actuation-feedback is at f2d6455238bdc7416478924f1ac494d6ee6bd2f5; a design that moved under the review is a blocked verdict`
- Command: `bash tools/audit/seat/bus.sh push-design-verdict r12-seam-actuation-feedback verdict.md`, exit 1.
- The first line names the new tip only because the command accepts no other SHA; the brief assigned e7035ba5.
- The refused verdict was `Design review: approve e7035ba5fe9f431a772dfe457affc106bd57eee7`, with one condition (dr-12). Its full text is below.
- What moved: one commit, `e7035ba5..f2d64552`, one line of `design.md`'s evidence plan. It says `tests/features.py` stops on both spikes at `_fl_loop_hi`, so its later checks have run on no spike and the fixer runs them. `spike.patch` and the harnesses are unchanged. That line was read; its claim was not rerun. Nothing in it changes the findings below.

Question: does the review below carry to f2d6455238bdc7416478924f1ac494d6ee6bd2f5, or is a reviewer dispatched at that SHA? decision: orchestrator

---

Round 3. Read at `352b31b694` with the round-3 spike applied; the delta judged is `5444c5c1..e7035ba5`. The harnesses were rerun because the dispatch asked for the run that shows the answer.

## Round 2's revise point: answered for the arbiter

The opening rule reads no planned value. The run is `PYTHONPATH=tests/hastub python3 <dir>/m4_drop.py`, on `352b31b694` with each round's spike patch. Rows with rule `today`, hot-water / space kWh:

| cell | class | round 2 spike | round 3 spike |
|---|---|---|---|
| left_dhw | unsettled | 0.00 / 0.00, hot-water mode written | 0.00 / 2.33, Heating written |
| left_both | unsettled | 0.00 / 0.00, the same | 0.00 / 2.33, Heating written |
| after_charge | unsettled | 0.57 / 0.25 | 0.57 / 2.56 |
| heating_in_both | unsettled and settled | 0.00 / 0.52 | 0.00 / 2.82 |
| underway_dhw, underway_both | unsettled and settled | 0.77 / 0.00 | 0.77 / 0.00, tank 48 |
| restart_dhw | settled | 0.37 / 0.29 | the same |
| restart_dhw; restart_both | unsettled; both | 0.37 / 0.29 | 0.03 / 0.52, the stated cost |
| no_probe | both | 0.00 / 0.00 | 1.10 / 0.00 |
| null_cold | both | 1.10 / 0.00 | 1.10 / 0.00 |

- The note's round-2 and round-3 columns for these cells reproduce, and no other row of the harness differs between the two spikes.
- `m4_arms.py --law today` prints 33 identical rows on the two spikes, so sections 1 and 2 are unchanged as stated.
- `tests/structure.py` on the spike: no metric over budget, 2 improved and not recorded, as section 6 says.

Seam: one owner, no new write path into another module's state. Siblings: no open round-12 design that was read names the functions changed here; `r12-seam-actuation-release` edits `_write`, `switch_supply` and `_command_frequency`'s write. Size L still fits.

## Condition on the fixer (would not be a revise point)

- The solve still has the plan as evidence of itself, in one expression: `solve_fields`, `rec.charge or (held_open and newest)`. With the class unsettled, `newest` is `running_now`'s planned draw, and the draw is the open run's own. Probe on the round-3 spike, evidence reading "no charge", run latched open, tank 45, start below 43: with the class unsettled the flag is True in a hot-water, a combined and a Heating mode, and `drop_unstartable` keeps the run; with the class settled stopped it is False and the run is dropped. In Heating mode main's `with_dhw_under_way` answers False, so that row is new. The kept charge holds the run open, which holds the flag. Section 3's row for `running_now`, "prices one start, opens nothing", is therefore not true of this reader. The drop harness cannot show it: its plan is fixed and never re-solved.
  Wanted: under Control the flag is `rec.charge`, and an open run adds to it only where the run is open because the probe or the start temperature is unread, or on a settled or pending running class with the mode not reading "no hot water". Failing test first, over class unsettled / stopped / running and the three modes, plus the no-probe cell through a re-solve. Correct the row in section 3. Carry: R12-SEAM-actuation-feedback (item dr-12)

## Decisions open

- `decision: owner` -- no loop where the controlled temperature is not read. Default kept; 4747 then stays open for those installs.
- `decision: owner` -- the warm Return arm repeats an extra start in 1 of 12 cells. Default: accept.

No fixer is dispatched before both rulings are quoted.

## Notes for the fixer

- dr-7 still holds on this spike: a run judged open at 08:00 on a tank at 42, with nothing judged until 11:00 on a tank at 45, reads open (probe). `drop_run` clears it only outside Control. Carry: R12-SEAM-actuation-feedback (item dr-7)
- An `assumed_state` select in a hot-water-only mode on a running class gives no answer, and a mode without hot water gives "no", as section 3 says (probe on `_class_charge`). The duty role and the hot-water climate were not exercised here; the evidence plan has them. Carry: R12-SEAM-actuation-feedback (item dr-13)
- dr-2 to dr-6 and dr-8 to dr-11 stand as listed in the note. Carry: R12-SEAM-actuation-feedback (item dr-14)

Token count: not reported by this seat's harness.
