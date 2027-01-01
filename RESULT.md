Fix review: merge 29ea5a44fd0ffb1d2d9e30649e387238424d36a6

# review-r13-tank-recovery-4, round 3 of this change

Reviewed: the delta ae08b9aed9..29ea5a44fd in full, from detached worktrees. Main in the tables is 0d0f03a973. Rig and `house2.py` are the earlier reviews' own; the houses in `harness/cases4.py` and the two levers (`nodraw.py`, `emptyplant.py`) are this reviewer's.

**The blocking point is closed.** The estimate now divides by the planner's own `run_levels`, and the long reheats arrive. Two houses can still end short in the closed loop. Neither shortfall comes from the divisor, and both houses are far warmer than on main.

## Blocking points

None.

## The blocking point, own run

Tank at the return, C. "Base" is ae08b9aed9.

| House | Needs | Main | Base | This commit |
|---|---|---|---|---|
| uniform 400 l, 2.5 kW, -5 C | 51.2 | 45.3 | 49.3 | 53.2 |
| uniform 250 l, 1.5 kW, 0 C | 51.2 | 28.6 | 49.9 | 53.3 |
| separate 500 l, 1.5 kW, -15 C | 45.0 | 26.6 | 44.4 | 47.8 |
| separate 500 l, 1.5 kW, half power all day (silent mode), 5 C | 45.0 | 26.8 | 41.4 | 45.3 |
| separate 300 l, 2 kW, pump minimum 1.9 kW, 0 C | 45.0 | 37.5 | 55.0 | 55.0 |
| uniform 300 l, 2 kW, 5 C, return at 09:00 | 51.2 | 27.0 | 45.6 | **50.3** |
| uniform 300 l, 2 kW, 5 C, return at 23:00 | 51.2 | 27.6 | 45.0 | **47.2** |
| uniform 300 l, 2 kW, half power all day, 5 C | 51.2 | 33.4 | 46.6 | **49.6** |

Seven houses of the last review were run again on this commit: long_sep 48.0, long_uni 50.7, long_uni_mild 53.5, uni500_2kw_5 53.0, uni500_3kw_0 54.7, uni500_3kw_m10 52.0, uni_silent 53.2. All equal the builder's table.

## The questions

1. **The builder's cause for `long_uni` is right, and it is wider than reported.** One lever: no hot-water draws in the plan while away, reheat included. Second lever: the plan keeps its draws but the tank does not lose them, which is a really empty house.

   | House | Needs | Main | This commit | No draws planned | Planned, but none happen |
   |---|---|---|---|---|---|
   | long_uni | 51.2 | 37.0 | 50.7 | 53.2 | 54.2 |
   | long_uni, 18 h of lead | 51.2 | 45.0 | 51.0 | 53.2 | not run |
   | uniform 300 l, 5 C, return 09:00 | 51.2 | 27.0 | 50.3 | 55.9 | 56.7 |
   | uniform 300 l, 5 C, return 23:00 | 51.2 | 27.6 | 47.2 | 55.0 | 55.9 |
   | the same house, half power all day, return 17:00 | 51.2 | 33.4 | 49.6 | 50.9 | 50.9 |

   So the shortfall reaches 4 C in the closed loop, where the plant follows the plan. In a house that is really empty, each of the three run at full power reaches its need; the one at half power ends 0.3 C short for another reason (note 2). The cost there is some heat bought for draws nobody makes (long_uni: 28.2 against 26.2 kWh). It is not worse than main in any house. Main gives the draws back the same way when the rooms' recovery starts; this change makes the tank's own reheat do so too, usually earlier. It is a finding of its own, note 1.
2. **Yes, one is near its need, and stays above it.** `fast_real` with the return at 23:00: 45.1 against a need of 45.0, base 45.2, main 21.8. The builder's "none of those is near its need" does not hold there. Other neighbours colder than the base or main: a 5 kW `combi_real` 55.5 (base and main 55.9); `combi_real` with 5 h of lead 54.7 and with a return at 08:00 53.2 (each main + -0.1); `fast_real` with a pump 1.6 times as fast 54.7 (base 56.4); `min_power` at 23:00 53.3 (53.5) and at 1.6 times 55.6 (55.8). All 2 C or more above their need. No house is under its need because of this commit.
   `combi_real` with a return at 23:00 stands at 45.3 against 51.2, the same as the base (main 24.4). It warms to 45.6 and rests there, also without draws, and keeps resting there after the return. That is how the planner treats that late hour, not the estimate.
3. **No wrong divisor tried passes.** Full power, 0.70, 0.74, 0.76, 0.78, 0.82, 0.85 and 0.90 of nameplate, a bare 0.8, 0.8 without the pump's minimum, the lowest level, and the minimum alone all fail. The bound alone lets a factor from 0.778 to 0.818 through (from 0.750 at the old 40 %); the new equality check over three pumps catches those. The rows lie 2.3 to 31.3 % over, as the builder says.
4. **Null control holds.** Six houses with nobody away, every numeric array of every solve hashed unrounded: identical on main and this commit. Two are the last review's; four are new (uniform 300 l at 5 C, separate 500 l at -10 C, tank in tank with two zones, pump minimum 1.9 kW).
5. **Merged with main 0d0f03a973 without a conflict; every selected script passes.** See Tests. Main moved to 5009cc8a38 meanwhile (#5057, #5059): that merges cleanly too, and `features_actuation.py` and `features_dhw.py` were run again there: both pass.

## Notes, not blocking

1. **`solve_bands` gives the hot-water draws back when the reheat starts, not when people return.** One band holds for the whole plan, so draws before the return are counted in an empty house. This is the class of #4749, a rule evaluated for the whole solve where it belongs to each step. A repair needs draws by step, zero before the return and the learned ones after it. Cases to test: the two 300 l houses above, with `nodraw.py` as the target.
   Carry: #4749
2. **The estimate does not see a cap under the run power.** Silent mode, a quiet window or the fuse guard can hold hot water under 0.8 of nameplate; the planner passes those caps to `run_levels`, the estimate passes none. With half power all day the 300 l uniform house ends 0.3 C short even with no draws. Main is 17.5 C colder there.
   Carry: #4749
3. **The reheat of a large store costs what it costs.** Uniform 300 l at 5 C: 17.0 kWh against 5.2 on main and 13.8 on the base, for a tank 23 C warmer than main.
   Carry: dismissed: the heat the tank lacked, and the reported fault

## Mutants

19 hand mutants against the #4749 block of `features_dhw.py`, control green: all 19 fail (`harness/mut4.out.txt`). "Return deleted" fails by a TypeError, not by a named check.

## Tests

The gate selects 35 scripts on the merged tree. `golden.py` is replaced by `env_drift.py --all` in drift mode, as in `run.sh`; the other 34 pass, `harness_headers.py` alone under the lease. `features.py` 6440 checks, `features_dhw.py` 226, `features_actuation.py` 740, `entities.py` 3533.
Two faults of this reviewer's runner, not of the change: a first pass lacked the suite's PYTHONPATH and was discarded; `entities.py` then failed 1 check because the runner forbade bytecode files, which that check needs. Run again without that setting: 3533 of 3533 pass.
`VERSION`, manifest, release notes, budgets, closures and golden files: untouched.

## Commands

- `PYTHONPATH=tests/hastub:custom_components:tests python3 <harness>/house2.py <case>` from each tree's root, with the module `cases2` replaced by `cases4` or `cases18`; `nodraw.py`, `emptyplant.py` and the builder's `nullhash.py` the same way. `cases18.py` also needs the builder's `cases.py`, `cases2.py` and `cases_18h.py`.
- `mut4.py <cut.py>` from a throwaway checkout of the head; `ratio.py` from the tree's root.
- `python3 tests/closure.py select --diff HEAD^1`, then each script by itself, four at a time, with `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=origin/main`.

## Not run

- `tests/run.sh` as one run; `prepr.sh`; the body lint, so the red history was not read here.
- The architecture score's dS and the 2700-setup sweep: the builder's figures, not re-derived.
- The mypy census; the full gate on 5009cc8a38; the other houses of the builder's two tables; cooling, a wood stove, a hybrid source, and the fuse guard of note 2.
