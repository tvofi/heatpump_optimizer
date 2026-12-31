Fix review: blocked ae08b9aed9934a351fa8264578bcf7c3612053a9 class-open: the reheat estimate counts on full power, the plan charges hot water at 0.8 of it, so a long reheat still ends below its need

# review-r13-tank-recovery-3, round 2

Reviewed: the delta 65651c194e..ae08b9aed9, from a detached worktree. Base 9fdad610b6; merged with main at 1f98acbf6c. The closed loop is round 1's rig with events added by this reviewer (`harness/house2.py`); the houses in `harness/cases2.py`, the estimate sweep (`est2.py`) and the signal table (`states.py`) are this reviewer's own.

The first review's blocking case is repaired, and the held signal is sound. One line is still wrong: the estimate divides by a power the plan never uses for hot water. No house is worse off than on main at the return, `combi_real` by 0.1 K apart and 3.4 K above its need. The block is about the size of what is left, 0.6 to 4 K in long reheats, not about harm.

## Blocking

1. **The estimate is short by a fifth against the plan it starts.** `away.tank_recovery_hours` divides by `max_electrical_power`. The planner runs a hot-water block at 0.8 of it (`dhw_charges.py:260`, `run_levels`: `max(0.1, p_max * 0.8, p_min ...)`), always, with no setting for it. The hour of margin hides this up to a reheat of about 4 to 5 hours; beyond that the tank is late. The new check cannot see it, because it steps its tank at full power too.
   - Closed loop. A uniform store needs 51.2 C at the return, a separate tank 45. "One change" is this commit with `0.8 *` put before the power in that line and nothing else.

   | House | Outside | Needs | Main | This commit | One change |
   |---|---|---|---|---|---|
   | uniform 300 l, 2 kW | -10 C | 51.2 | 37.0 | **47.2** | 50.7 |
   | uniform 500 l, 3 kW | -10 C | 51.2 | 44.5 | **47.4** | 52.0 |
   | uniform 500 l, 2 kW | 5 C | 51.2 | 31.2 | **49.5** | 53.0 |
   | uniform 300 l, 1.5 kW | 5 C | 51.2 | 26.7 | **50.0** | 53.5 |
   | uniform 500 l, 3 kW | 0 C | 51.2 | 39.4 | **50.6** | 54.7 |
   | uniform 200 l, 2 kW, silent mode at half power | 15 C | 51.2 | 30.1 | **49.2** | 53.2 |
   | uniform 300 l, 3 kW | -5 C | 51.2 | 41.5 | 52.8 | 55.9 |
   | separate 500 l, 1 kW | -10 C | 45.0 | 26.9 | 48.0 | 51.6 |

   - Estimate alone, 2700 setups (5 store kinds, 5 powers, 3 volumes, 4 outdoor temperatures, 3 emitters, 3 outlet limits), tank stepped at 0.8: 618 come more than the hour of margin late. Most are cold weather with a small pump or a large store. Emitters do not enter the estimate. Stepped at full power instead, 204 are short by more than 0.1 h: 72 of them stand at the 24 h limit, 93 are covered by the margin, and 39 are past it, all with an estimate of 18 h or more. So full power itself is not the problem below that; the 0.8 is.
   - What a repair owes: the power the plan runs at, best taken from the one place that states it and not a second 0.8, and a check whose tank is stepped at that power. The present check's upper bound (at most 40 % over a tank at full power) will refuse the right estimate and has to be measured against the same power. An earlier start costs heat: in these houses the one change costs 0 to 4.7 more per run, and the room of the separate-tank house ends 0.2 K lower.
   Carry: #4749

## The first review's points

1. **Uniform store: that case is closed, by own run.** `uniform_flow` 55.5 C (main 32.3), `uniform_flow_big_pump` 55.9, `uniform_below` 54.2 (main 32.0). The cause named there, the heating part's share, is counted correctly. What is open is the second cause above.
2. **Signal without memory: closed.** `sep_1kw_500`, `fast_real`, `very_fast` and `min_power` now switch once.
3. **Dear hours** and 4. **quiet window**: dismissed there, untouched here, not run again.
5. **24 h limit: closed.** The mutant without it now fails.
6. **Text: closed.** The added sentences describe the behaviour; "the time it needs at full power" has to follow point 1.

## The questions of the brief

1. **Not calling `dhw_added_power_kw` is right.** With an outlet limit it caps a whole reheat at one step's heat: 1.10 h against 3.65 h stepped (60 C outlet, share 0.7), reproduced. `charge_below_kw` is right for all five store kinds: the share is 0.7 for uniform and 0 for the others unless the user sets one. The safe side is point 1. An outlet limit within 1 K of the need is short as the builder says: 4.03 against 5.70 h.
2. **The hold never outlives its need.** On the real coordinator, by the away switch and by calendar:

   | Change during the reheat | Result |
   |---|---|
   | Return moved 10 h later | the signal drops at the next update, charging stops |
   | Return moved 2 h later | drops, then starts again in time |
   | Return moved an hour earlier | keeps charging; 42.8 C at the new return, main 36.3 |
   | Return cleared | drops, charging stops |
   | Return moved to the past, or holiday ended by hand | away ends, normal operation, no hold left |
   | Restart half way | worked out afresh; with a fast tank one pause of an hour and a second start, 53.2 C at the return (main 31.2) |
   | Pump offline for 1.5 h | the signal stays, the plan goes on asking, and charges when the pump is back; 36.0 C at the return, as main |
   | Tank sensor lost | the last estimate carries on, 53.1 C |
   | Calendar still on after its own end | stays on, as the rooms' recovery does on main; the tank is held at its minimum, 5 starts against 4 over 11 hours |

   The offline case is a tank that does not warm while the plan runs, not a pump that reports itself offline.
3. **Starts, main / this commit.** First review's houses, own run on both trees: sep_1kw_500 1 / 3, fast_real 2 / 3, moved_later 2 / 4, very_fast 2 / 3, min_power 1 / 1, combi_real 5 / 6, uniform_flow 3 / 3, uniform_below 3 / 5, ret_past 2 / 4. All agree with the builder's table. Own houses: uniform with radiators 3 / 3, uniform with fan convectors and two zones 3 / 4, tank-in-tank 2 / 3, uniform with a 58 C outlet 3 / 3, uniform 500 l 3 / 3 at 0 C and at -10 C and 5 / 3 at 5 C, separate tank by the away switch 1 / 3, return moved 2 h later 1 / 3. The reason for most of the extra ones: main is still in its one long, late charge when the run ends, while this tank is warm at the return and is then topped up as on any day. The extra start of a moved return or a restart is the pause itself.
4. **Null control holds.** Two houses with nobody away (uniform store; separate tank at -3 C) give the same rows as main in every step.
5. **Merged with main 1f98acbf6c without a conflict.** The gate selects 35 scripts there. 34 pass; the figures are under Commands. `typing_ruler.py` fails, with the same failures on main alone, and passes on this commit alone, so the fault is main's.

## Notes, not blocking

2. **One wrong tank reading can start the reheat early and the hold then keeps it.** Direct on the resolve: a warm tank read once as 0 C at 2.2 or 3 h before the return holds the signal until the return; at 5 h it does not. A single such reading 5 h ahead did not start one in the closed loop. The cost is a tank held at its normal minimum for an hour or two.
   Carry: dismissed: bounded by the estimate itself and small in cost
3. **A shared pump gives the tank its heat before the rooms.** Separate tank, 1 kW, -10 C: the room stands at 19.98 C at the return against 20.59 on main, the tank at 48.0 against 26.9, for the same energy.
   Carry: dismissed: the pump is at its limit and the tank was the reported fault
4. **main fails `tests/typing_ruler.py` in this environment**, at 1f98acbf6c without this change. The cause was not traced.
   Carry: dismissed: not of this change, reported here only

## Mutants, score, claims

- All 23 of the builder's mutants were run again. 21 fail the new block of `features_dhw.py`. `bands-guard-off` fails `features_actuation.py` (1 of 740). `no-dhw-guard` was confirmed on the function alone (0.29 h instead of 0 for a house without hot water), which the check in `features.py` compares with 0.
- Architecture score against the base: dS +0.0000. `VERSION`, manifest, notes, budgets, closures and golden files: untouched. `env_drift.py --all` passes on the merged tree.

## Commands

- `PYTHONPATH=tests/hastub:custom_components:tests python3 <harness>/house2.py <case>` from each tree's root; `est2.py` and `states.py` the same way; `mut2.py` of the builder's ref with `cut.py` from here.
- `python3 tests/closure.py select --diff HEAD^1` for the list, then each script by itself, up to four at a time, with `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=origin/main`; `harness_headers.py` alone, under the gate lease. Also passed, outside the 35: `closure.py selftest` and `layout.py`.

## Not run

- `tests/run.sh` as one run, so there is no single closing line of it; `prepr.sh`; the pull request's body lint.
- The other 45 or so houses of the first review: the builder's figures were taken for them after the nine above, and `uniform_flow_big_pump`, agreed.
- Cooling, a wood stove, a hybrid source, and a pump that reports itself offline.
