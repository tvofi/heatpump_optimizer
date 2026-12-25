Two repairs for v11.1.1, on main at v11.1.0.

- **A ready plan is shown and used at once.** The card could show "Fallback: pump's own curve" for half an hour or more after a restart, although a plan was ready: the plan was held back until extra price calculations had finished, 33 minutes on one installation. The plan is now published, then written to the pump. The extra calculations run afterwards and stop when the next plan is due or a refresh is asked for. A refresh asked for during a solve is one refresh afterwards, not a second solve before the first plan is out. Where no plan is out two intervals after a start, the log says so. The hold-back is older than v11.1.0.
- **A failed solve says failed.** When every descent of the solver fails, the solve is reported as failed again, so the last plan is kept and the failure is counted. In v11.1.0 such a solve could ship a plan with no space heating, marked optimal. The all-off plan never descends, so it always reads optimal; `_lowest_arm` now ranks it only against an arm whose descent solved.

## Head

95d258172f6954be06457e459bf3642b65434a26

## Mutation proof

**Publish first.** The program of v11.1.0 is the break, driven in a real Home Assistant 2026.12.3:

| Case | v11.1.0 | here |
|---|---|---|
| One refresh asked for in the first solve | 2 solves, the first plan out after the second | out after the first; the second follows |
| A refresh asked for in every solve, stopped at 12 | the first plan out after 12 | out after the first |
| Target changed in solves 1 to 3 | the first plan out after 4 | out after the first; the last plan has the last target |

Ten checks in `tests/features_plan.py`, section "R12 hotfix: a finished plan is published before anything else solves", pin it.

**A failed solve.** The condition sits inside an assignment, which the mutation table does not judge. By hand, the first of the two new checks in `tests/features_model.py` is green as written and red with the old line, with `and` for `or`, and with the new condition removed.

## Null control

- No refresh asked for: one solve, its plan published after it, on v11.1.0 and here. A fixed mode set, or the entry unloaded, in the second solve ends the same way on both.
- No descent raising: heating, hot water and set-points equal v11.1.0 to the last bit in four houses at about -3 degrees.

## Figures

none

## Raise justification

`tests/cycle_budgets.json`, `loop_calls`: the function calls a cycle makes on Home Assistant's own loop. Raised for the five houses to the counts read at f2af59f1; every other channel stays.

| House | Before | Now | The tree without this repair |
|---|---|---|---|
| winter/1z/space | 8621 | 21007 | 12382 |
| winter/1z/dhw | 8716 | 21343 | 12494 |
| winter/2z/dhw | 9071 | 22397 | 13213 |
| heavy_old/shoulder | 8709 | 21313 | 12484 |
| winter/cycle | 9071 | 22397 | 13213 |

A cycle that runs an extra calculation now builds its payload three times: before the pump's write, before the extra calculation, and at its end. The first is the repair itself: a finished plan has to be out before a write or another solve can hold it. In winter/1z/space each of the first two takes about 4800 calls.

Processor time of one cycle outside the solves, `cycle_lane.py`'s own setup, 12 cycles each on a loaded Apple computer, fastest and median: winter/1z/space 6.6 and 7.9 ms on v11.1.0, 11.6 and 14.4 ms here; winter/2z/dhw 7.3 and 8.0 ms, 14.0 and 20.1 ms here. A slower device was not measured.

Payments tried: none is built here. Leaving out the second build alone would not avoid the raise: about 16200 calls in winter/1z/space, over the old limit of 12932. The payment that does is to build the payload once per cycle and reuse it. That changes what the end of a cycle publishes, after the review and while users get no plan, so it is put off to `fix-r12-class-close-product-p2`.

Confirmed by tvofi before the push, 2026-12-25 about 12:01Z: "Yes it is ok provided the slow machine update fixes it". The condition binds `fix-r12-class-close-product-p2`: the old `loop_calls` numbers restored, with `cycle_lane.py` green. Mandate 7995383668.

`dev/audit/config/class_ratchet.json`, class P11: 19 to 20. `solve_gate.py::async_what_if` awaits a publication to Home Assistant's own state and writes to no device; the detector cannot follow the awaited call.

Architecture score: dS -0.0065 WORSENS

## Architecture score

- coord_footprint, 2444 to 2455: the publication before the pump's write and the steps of the extra calculation are handed from the coordinator to `solve_gate.py`, where the order of a cycle is decided.

## Unpinned sites

none: the ledger commit at this head has a row for each of the 14 new sites (`coordinator.py` 3, `solve_gate.py` 11) and drops the seven rows of replaced lines.

## Red checks

- `budget-raise-gate / budget-raise-gate`: red until the raise above is approved at this head: `loop_calls` for five houses in `tests/cycle_budgets.json`, see the raise justification.
- `tests/stress.py` in a cloud box, `no scenario exceeds its own recorded cost by the budget factor`: `winter/tariff+cycle`, `winter/tariff+pv+cycle` and `light_new/winter`. The same three are over in a box of batch D1 at 2a8916ad, which has neither repair. The detector is that check; no cheaper one exists.
- Two checks in `tests/features.py` held the old behaviour and were red at f2af59f1: "a re-run requested mid-solve is dropped ..." and "D1-s2-04: every cycle-path fence ...". Both are repaired here and green when run alone.
- `tests/cycle_lane.py`, `loop_calls`, five houses, at f2af59f1: see the raise above. Its memory pass had also failed 205 cycles there, by handing an extra calculation's answer to the main solve; each job now gets its own answers.
- `tests/features_model.py`, three checks on an experiment's interval, at f2af59f1: they asked for exactly 30 minutes and read a few milliseconds less, the time an extra calculation takes off the wait. They now compare to a tenth of a minute.
- `tests/class_ratchet.py`, P11, at f2af59f1: recorded here, see the raise justification.
- `tests/entities.py`, five checks, at 1bc36e35, repaired here. Three did not know the new warning's timer, its log line and the place of the new test section. One drove the weekly fuse calculation where it no longer runs. One was a third read of the coordinator's private state from outside, where `tests/ci_budgets.json` allows two: the warning is now handed the mode.
- `tests/features.py`, at 631e2c4d, repaired here. One check expected the price tile inside the solve; it now runs the steps after the publication, its assertions unchanged. Two others read a field of the solve gate that is gone by design.
- `tests / nightly-status`: reads main's last scheduled nightly; job `mutation-ledger-push` failed there (run 51696732058), not this diff.
- `tests / replay`, `cycle_cost`, at 631e2c4d: **this branch's own red, not repaired here.** Processor time on the event loop per cycle is over its limit in both recorded houses: `install-away` 0.3077 against 0.2503, `synthetic-dhw-only` 0.2213 against 0.1838; there the whole cycle is over too, 2.793 against 2.708. The likely cause, not measured, is that a cycle now builds the published data up to two more times, so that the plan is out before the pump's write. No limit is raised. R12-CLASS-CLOSE-PRODUCT must bring both houses back under the unchanged limits before it merges.
- `gate`, at 631e2c4d: it reports the run's other jobs and has no cause of its own.

## Forward-carry

- `_avoid_priced_switches` in `optimizer.py` can let a cheaper failed candidate replace a solved plan. The result says failed, so a solve is lost and no wrong plan ships. Carry: dismissed: routed on the round 12 roster to R12-CLASS-CLOSE-PRODUCT (handoff/audit-r12-roster at 610f9a12b677), a roster that is not on main yet
- Where the weekly fuse calculation needs longer than one interval, it is cut off before it notes that it ran and starts again every cycle; plans are not held by it. Carry: dismissed: routed on the round 12 roster to R12-CLASS-CLOSE-PRODUCT (handoff/audit-r12-roster at 610f9a12b677), a roster that is not on main yet
- Binding, the condition of the raise: `fix-r12-class-close-product-p2` builds the payload once per cycle and reuses it, and restores the old `loop_calls` in `tests/cycle_budgets.json` with `cycle_lane.py` green, and brings `cycle_cost` in `tests/replay.py` back under its unchanged limits in both houses. Carry: dismissed: routed on the round 12 roster to R12-CLASS-CLOSE-PRODUCT, a roster that is not on main yet
- Class P11's detector counts an awaited local publisher as a device write. Carry: dismissed: routed on the round 12 roster to R12-CLASS-CLOSE-GOV, a roster that is not on main yet
- `cycle_lane.py`'s memory pass reads 237 to 248 bytes kept per cycle, against 37 to 83 on a tree without the publish-first repair; the limit is 512. Where they stay is not known. Carry: dismissed: routed to fix-r12-class-close-product-p2, R12-CLASS-CLOSE-PRODUCT on the round 12 roster, a roster that is not on main yet
- After an extra calculation, the shown time of the next optimization is late by that calculation's length. Carry: dismissed: routed on the round 12 roster to R12-CLASS-CLOSE-PRODUCT (handoff/audit-r12-roster at 610f9a12b677), a roster that is not on main yet
- The pump's mode select and power switch are written with no time limit. A call that never answers no longer hides a plan, but still stops the cycles after it. Carry: dismissed: routed on the round 12 roster to R12-SEAM-actuation-feedback (handoff/audit-r12-roster at 610f9a12b677), a roster that is not on main yet

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
