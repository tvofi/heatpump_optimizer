STATUS: BLOCKED the sound fix needs a design decision outside the owning seam; the fix the finder's harness rewards is the unsound one

# R12 pre-work, issue #4404 (D16-k2-3)

- Base: origin/main 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34 (measured 2026-12-19, `date -u` at run time).
- Head: this commit, which adds only this file. No production, test or budget file is changed.

## Harness at the base (reproduces)

Harness: `refs/heads/r12pre/find/D16-k2` at 6145088dca516b02d0723536ff2c3fa3234d647d,
`$EXPORT/dev/audit/rounds/round12pre/D16/k2/m4_effect.py` sha1 4dc44c81c9802330c0f556b91a4afde17d05cd9e,
copied into a detached worktree at the base. Command:
`PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D16/k2/m4_effect.py --cell b [arg]`

| arg | b_dhw_mean_kw_step1 | b_dhw_starts | planner keeps step-0 charge, running True / False |
|---|---|---|---|
| (none) | 0.0 kW | 0 runs (plan 1) | 1 / 0 |
| `--tank 40` (null) | 1.867 kW | 1 | 1 / 1 |
| `--dhw-hyst 0` (null) | 1.067 kW | 1 | 1 / 1 |
| `--perturb dhw_raise` | 1.867 kW | 1 | 1 / 0 |

These match the issue's numbers, apart from the `--dhw-hyst 0` kW, which the issue does not state.
There is no "after" run, because no fix was made.

## Why this is blocked

The harness drives `pump_arbiter._arbitrate` against a fixed plan and never re-solves. So its
metric (runs delivered on the booked step) moves only when the arbiter makes the pump start a
charge on a tank at or above `_dhw_start_below_c`. Its perturbation does exactly that: it writes
`_dhw_target + dhw_start_hysteresis_k`. Building that fix would:

1. change the contract of `thermal_model.dhw_step_target_c`. Its docstring makes it "the one
   statement" of the step's target, read by the write, the plan, the duty ledger and the start
   notice. A raised write would heat the tank past the target the plan simulated, up to `dhw_max_temp`.
2. reverse the design #3440 landed. A charge booked on a tank too warm to start is dropped by
   the planner (`dhw_start.drop_unstartable`), not forced. The ledger records such an idle step as
   not-startable (`duty_ledger._not_startable`), not as disobedience.

The two fixes the issue suggests that do not force a start both fall outside the owning seam
(`pump_arbiter._dhw_write/_dhw_target; dhw_start.drop_unstartable`):

- **Re-solve on an execution-time unstartable step.** The planner already drops this charge once a
  solve sees `charge_running` False: the harness's `b_planner_keeps_step0_charge_running_False=0`
  row above, with its `--tank 40` null control reading 1. The gap is timing.
  `DEFAULT_OPTIMIZATION_INTERVAL` is 30 min (`const.py`) and a plan step is 15 min, so a step can
  run on a solve up to two steps old. Closing that gap needs one of two things: a refresh request
  from the arbiter, which would be a new trigger path beside the coordinator's own scheduling, or
  a change to how the coordinator schedules refreshes. Either is a coordinator design choice.
- **Stop keeping a step-0 charge the pump is not running.** `drop_unstartable` gets only
  `charge_running`, and it cannot tell a charge under way from one refused: a charge started at
  40 °C also reads at or above start-below on its way to 48 °C. The flag comes from
  `duty_switch.running_now` and `pump_signals.with_dhw_under_way`. With no settled running class
  (`running_signal.running_now` is `None` before the first confirmed edge, while the source is
  unavailable, or while a change is pending), the flag falls back to the step's planned draw.
  So a booked step 0 keeps itself. `duty_switch.solve_fields`'s docstring records this as a
  choice: "a hot-water leg then keeps its first step's charge, which no reading can tell from one
  refused". Changing it is a change to duty_switch/pump_signals and to that recorded choice.

The pre-work brief (overrides 3.6 and 3.8) says to keep to the owning seam and to stop and
describe anything that leaves it. The architect note or the orchestrator must pick one of:

- (A) force the start (raise the write). This needs `dhw_step_target_c`'s contract and #3440's
  design revisited.
- (B) re-solve on an unstartable executing dhw step. Decide where the trigger lives: the arbiter
  or the coordinator's scheduling.
- (C) use measured power (`ArbiterInputs.measured_power_kw` / the meter) to decide `charge_running`
  where no settled running class exists. This lives in duty_switch/pump_signals.
- (D) accept the finding as the documented limit, since the ledger already scores the step
  not-startable, and close #4404 with that disposition.

Only (A) moves the finder's harness. Under (B), (C) or (D) the harness reads flat at both ends
(`fixer.md` step 3). The fixer then owes a companion harness that runs a re-solve, or drives
`drop_unstartable` and `with_dhw_under_way` with the same tank and no running reading, reading
the defect at the base and not at the head.

## PROOF

None. No fix was made, so there is no mutation proof.

## Tests run

None beyond the harness above, because the tree is unchanged.

## What round 12's fixer must still do

1. Get the design choice above, (A) to (D), from the architect plan or the orchestrator. Under the
   pre-work rules this seat may not make it.
2. Then follow `fixer.md` from step 2: the failing test first, which imports the production symbol
   the chosen option changes, then the fix, the mutation proof, this harness at both ends plus the
   companion named above, the D12 matrix over the dhw-hysteresis-entity axis, and the scoped gate.
3. Delete this PREWORK.md before opening the PR. As an unclassified new tracked file it would
   fail `tests/entities.py`.
