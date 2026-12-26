# RCA: R12-no-plan-held-back, a finished plan was not published

- **Defect**: the no-plan fault repaired by v11.1.1 (#4922, `fix/r12-hotfix-1111`)
- **Date**: 2026-12-25
- **Trigger**: reached releases: v4.0.0 to v11.1.0 by one path, v6.7.12 to v11.1.0 by the other
- **Status**: `done`; the countermeasure is group A17 of `tests/nightly_ha.py`

## Cause

**The plan was published only by the refresh returning.** Whatever the refresh
awaited after its solve therefore held a finished plan, both from the entities
and from the pump. Two paths awaited another solve there:

| path | commit | first release |
|---|---|---|
| the extra price solve: fuse advisor, then price tile, awaited inside `async_run_optimization` | `f2d7a502c0`, `2e0d3d960d` (2026-08) | v4.0.0 |
| a refresh requested during a solve: solved again inside the same refresh | `4be53607bc` (#1754, 2026-09-30), moved to `solve_gate` by `1c935b8d8a` | v6.7.12 |

The second path had no bound. Its comment said a request "re-runs it ONCE", which
held for each solve, and the re-run was a solve that could be asked again. The
hotfix's record reads 33 minutes for the first path on one installation; that
figure is quoted, not measured here.

## Reproduction

Real Home Assistant 2026.12.3, at v11.1.0 (`638ef80f`) and at the hotfix
(`d9972053`). The hotfix reviewer's harness (`ev/real_ha.py` on
`probe/pre-hotfix-1111-f2af59f1-local`), re-run by this seat:

| case | v11.1.0: solves before the first plan was out | hotfix |
|---|---|---|
| no request (null control) | 1 | 1 |
| one request, in the first solve | 2 | 1 |
| a request in every solve, stopped at 12 | 12 | 1 |

That harness replaces the solver and has the price tiles off, so it does not reach
the first path. A17 does, with the real solver in the real worker.

## Process state: (c), followed and did not produce the intended result

Every process that could have seen it existed, ran and was green:

- **The real Home Assistant lane.** `plan:*` in `tests/nightly_ha.py` asserts that
  a plan came out, never when. It ran with the price tiles off (their default), a
  fast solver, and no request during a solve. Both arms were green in the four
  scheduled runs of 22 to 25 December that were read, with the defect present.
- **The fix of #1754.** Its three checks in `tests/features.py` assert that a
  request made during a solve is solved. None asks when the first plan is out.
  They passed on the tree that held it back.
- **Two class barriers.** `N-dropped-refresh` counts requests that are lost;
  `N-unbudgeted-background` counts extra solves per cycle. One extra solve per
  cycle, and a request that is honoured, are both correct by those units.

The common gap is the unit: each measured whether work was done, none measured the
time from a finished solve to its publication. It is not (a), since the lane and
the checks existed for this very plan, and not (b), since none was skipped.

## Class search

Everything awaited between the end of a main solve and its publication, listed from
the syntax tree of `coordinator.py` at `d9972053`:

- `_run_system_identification`: only while an experiment is armed. Its step goes to
  the same process worker as every solve, so it can wait behind a card what-if.
  This is read, not measured.
- `_record_quiet_comfort_period`: a store write.

A third member of the shape was repaired before this one: #4350 (v10.4.18), where
returned sensor readings waited for the solve that followed them.

## Cost test

- **Standing cost**: both arms took 51 s in one lane run. The lane runs two Home
  Assistant versions each night: 102 s a night, 51 min in 30 nights, of runner time.
  Runs on a push or a pull request that selects the lane come on top and are not
  counted here. No seat waits for it: the lane is not a required check. The gate's
  part is arithmetic on short lists.
- **Cost of the defect**: at least 67 min of repair work (first to last commit of the
  hotfix, both its halves, review not included), and on an affected installation a
  pump on its own curve for as long as the extra solve takes, in each cycle that ran
  one.
- **P(recurrence)**: three members (two here, #4350) over the 212 releases from
  v4.0.0 to v11.1.0, 0.014 per release. 58 releases were tagged in the last 30
  days, so 0.82 expected per 30 days.
- **Per 30 days**: 51 min of runner time against 0.82 x 67 = 55 min of repair work.
  On repair alone that is close to even. It pays by the cost in the field, which
  the 55 min leave out: one held cycle was 33 min on one installation, and the
  first path was in releases for four months.

Induced work is not priced: `loop_ledger.py` reads no countermeasure, and no
offspring rate is recorded.

## Countermeasure

Group A17 in the existing real Home Assistant lane, no new lane, job or refusal. It
adds 6 s to every solve, asks for a refresh during two solves in a row from the
first solve after a restart, turns the price tiles on through the entry's options,
and times each finished main solve to the state event that shows its plan.

| check | fails when |
|---|---|
| `pub:quiet` | one solve, no request, no extra solve: its plan is late (null control) |
| `pub:exercised` | no request landed in a solve, or no extra solve ran: a run that skipped its subject is red |
| `pub:before_next_solve` | another main solve started before a finished plan was out |
| `pub:before_extra_solve` | an extra solve started before a finished plan was out |
| `pub:in_time` | a finished plan was out later than 3 s, or never |

An earlier rung is not possible: there is nothing to delete, and a late plan cannot
repair itself. It is a product check. The gate has the hotfix's ten checks in
`tests/features_plan.py` on the stub; this one covers what a stub cannot, Home
Assistant's own scheduling and state machine.

### Shown to detect

Same driver, real Home Assistant, `tools/audit/seat/nightly_ha_local.sh`:

| tree | quiet | before next | before extra | in time | finished solve to plan, s |
|---|---|---|---|---|---|
| v11.1.0 | ok | FAIL | FAIL | FAIL | never, never, 0.026 |
| hotfix, only the re-run inside the refresh put back | ok | FAIL | ok | FAIL | never, never, 0.011 |
| hotfix, only the extra solves put back before publication | ok | ok | FAIL | FAIL | 13.53, 7.779, 0.010 |
| hotfix, as it is | ok | ok | ok | ok | 0.013, 0.011, 0.015 |
| hotfix at its later `631e2c4d` | ok | ok | ok | ok | 0.018, 0.020, 0.015 |

`pub:exercised` is also red on the second row: with the re-run put back, no extra
solve ran in that arm. `tests/entities.py` drives the judgement in the gate on seven
orders of events, a run that exercised nothing included.

### Limits

- The runs above used the seat's local runner, not the image. There
  `log:no_integration_traceback` is red on the heartbeat arm's stack sampler, on the
  unchanged driver at `d9972053` too, and `hb:positive_control` is red on 2025.6.0,
  as that runner's header says. The A17 checks are green on 2025.6.0, the lane's
  floor, as on 2026.12.3.
- A17 adds its wait on the event loop's side, so it times the order of a cycle and
  not the solver. A solver that is slow by itself is the subject of `tests/stress.py`.
- The lane runs at night and on a change to its own files, so a new hold can reach
  `main` before it is seen; the gate's stub checks are the earlier net.

## Where it is recorded

The defect has no issue of its own (searched 2026-12-25); its pull request is
#4922, and this file is the analysis.
