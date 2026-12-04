R11-OUTSIDE-DHW-SHORT-CHARGE, from the outside report on #3805 by Bankaifan (read as data, credited by name). A hot-water release of 10 min from a stopped compressor (28.11. 21:30:52 to 21:40:52) left the tank's top sensor at 45.3 C. Under the minimum hot-water leg, rule R1 in `duty_legs._with_minimums` treated a leg after an idle step as part of the run that the idle step continued, so a 5-min hot-water share entered from a stop was served at 5 min. Design: `design/R11-OUTSIDE-DHW-SHORT-CHARGE` 4e70edba68, shape (b), approved by verdict b0e62985aa.

- `duty_legs._mode_runs` now also returns each slot's run cut at its entry from a stop. An entry is a step's first leg after an idle step, or step 0 when the plan starts stopped; step 0 works through the join to `before`, which applies only from a running start. R1 reads the cut run. R2 and `left`/`right` read today's run, and the exit side is not cut.
- `LegRule.stopped` (default false) is set by `entry_rule(split, cfg, before, stopped)`. `duty_switch._fields` writes the flag once: `running_signal.running_now(rec.signal) is False`. An unknown or pending class reads as not stopped. `_fields` keeps the flag as `_Record.solve_stopped` and hands it on as `OptimizationConfig.duty_leg_stopped`. Both `entry_rule` callers pass it (`duty_switch.leg_rule`, `optimizer._leg_rule`).
- Alternatives that lost (design section 2): (a) crediting a short charge with less heat at `dhw_planner._dhw_plan_temps`, `dhw_charges.commit_charges` and `_StoreProgram._rise`. That needs "was charging" as kernel state in three places, and no delivered-heat curve after a stop exists to set it. Moving `runs.MIN_RUN` is the other loser: it lengthens every run, not the one entered from a stop. A learned approach has no series to learn from.
- Position: dispatched at d81251b243 while #3907 (R11-OUTSIDE-START-APPROACH) and #4044 (R11-OUTSIDE-DUTY-LEDGER-KEPT) are still open. Neither touches `duty_legs.py` or `duty_switch.py`. #3907 edits `optimizer.py` in other hunks. `git merge-tree --write-tree` against each of their heads is in `## Figures`.

## Head

`b5e14439dc5c94554a4669368ea11f182a53967a` adds one commit, `ci: pin killed mutants` by `mutation-autofix`, to `9112690fe8d34417e08c131b3f78704c439d5e4a`; it writes only four `killed_by` pin files under the mutation ledger. `9112690fe8` added this PR's own row, `dev/programme/delivery/4087.md`. The authored code head is `d78290df8cb0290c63023489415e95cd2ffefdf8`.

`4da6eb9c976ee10897d3d73c1a82feed746989aa` merges origin/main `db1bf0b2f5` into the authored code head `d78290df8cb0290c63023489415e95cd2ffefdf8` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

d78290df8cb0290c63023489415e95cd2ffefdf8, measured against origin/main d81251b24362c0fb2249a48e90a6e35e839915de (merge base), 2026-12-04T07:13Z.

## Mutation proof

`tools/audit/seat/mutant_run.py --probe --diff d81251b243...HEAD --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'`:

- PROOF custom_components/heatpump_optimizer/duty_legs.py:213 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit (R1 reading today's run)
- PROOF custom_components/heatpump_optimizer/duty_switch.py:571 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit (the arbiter's caller dropping the flag)
- PROOF custom_components/heatpump_optimizer/optimizer.py:279 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit (the planner's caller dropping the flag)
- PROOF custom_components/heatpump_optimizer/duty_switch.py:703 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit (the producer not keeping the flag)

The whole diff, `mutant_run.py --diff d81251b243...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'`, prints no `SURVIVED` line. An earlier run left one survivor, `duty_legs.py` STMT_DEL on `after_stop[..., 0] = stopped`. It was an equivalent mutant, because an entry at slot 0 leaves `cut` at 0. The line is deleted, and a comment states that step 0 is decided by the join.

Hand mutants for the design's targets, each applied to a `git archive HEAD` copy with `tests/features_plan.py` run:
- R2 reading the cut run (`space_run = cut_run[..., s_slot]`): 1 FAIL, the "R2 still reads a heating run an idle step continues" check.
- join ignoring the stopped flag (dropping `& (not stopped)`): 2 FAIL, the step-0 check and the parity check.
- exit side cut (the cut run reads only the slot's own minutes): 3 FAIL (T3, T6c, the #3805 failing case).
- no entry cut (`cut = s_idx`): 2 FAIL (T6c, the #3805 failing case).

The failing test was written first: at d81251b243 the named case `plan_legs([0,0,0,1], [0,1.5,0,0.5], 0.5, LegRule("dhw", None, 0, 10))` serves step 3 `dhw:5 space:10`, and the head serves `dhw:10 space:5`.

## Null control

Base d81251b243 against head, from the committed harness `dev/audit/harnesses/dhw_entry_from_stop.py`:
- a charge that continues a running hot-water leg, hot water `[0,1.5,1.5,0.5]`: `dhw:5 space:10` at both;
- rule "space" (the hot-water share follows heating in its own step): 0 steps moved over all 72 rule-"space" arms;
- `dhw_min` 0: 0 steps moved over all 48 arms with `dhw_min` 0;
- `stopped` false at step 0 with `before` DHW: `dhw:5 space:10` at both, joined to the running leg;
- a running, unknown (`None`) or pending running class reads as not stopped: the parity check serves heating at 00:06 after a 5-min leg, as at the base.

## Figures

Commands run from the head worktree. `$BASE` is a detached worktree at d81251b243.

- Harness: `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/dhw_entry_from_stop.py --base $BASE` (sha1 62d2263f09b55550a9cd20ecc2821e10c84cbfa3). It prints `plans per arm: 104976, arms: 144` and `TOTAL space_moved=0 moved_elsewhere=0`. The rule: `entry_short` counts split steps whose first leg is hot water entered from a stop and served under dhw_min less `TOL_MIN`. Summed over the 48 rule-"dhw" arms with dhw_min > 0, `entry_short` is 361276 at the base and 0 at the head. In each of those 48 arms the base count is nonzero and the head count is 0. 361276 steps moved, and 0 moved outside such an entry step (`moved_elsewhere`). The rule-"dhw" arms with dhw_min 0 and all 96 rule-"space" arms read 0 at both ends. The sums come from a parse of the per-arm rows (`rule=... entry_short head=N base=N moved=N moved_elsewhere=N`).
- Named cases (design section 1), the same `plan_legs` calls as `tests/features_plan.py`'s `_sc_cases`/`_sc_step0`, base -> head: failing `dhw:5 space:10` -> `dhw:10 space:5`; control `dhw:10 space:5` at both; null `dhw:5 space:10` at both; verdict point 1 (rule "space", step 1) `space:10 dhw:5` at both; step 0 stopped `dhw:5 space:10` -> `dhw:10 space:5`; step 0 running `dhw:5 space:10` at both.
- `tests/features_plan.py`, at the head: `ALL 100 FEATURE CHECKS (PLAN SEAM) PASSED`. T6c changes by design: idle steps between the pump's hot-water leg and a hot-water leg are now a stop, so that leg is lengthened. Its null control, hot water continuing from step 1, keeps 6.
- Siblings, `git grep -n "entry_rule(\|solve_before\|solve_stopped\|duty_leg_before\|duty_leg_stopped\|_mode_runs(\|_kept_minutes(\|rec\.leg\b\|_leg_rule(\|LegRule(" -- custom_components`, every site and its disposition:
  - `duty_legs.py:45`, `:69`, `:100`: the `LegRule` class, `DEFAULT_RULE` and `leg_rule`'s return. The field defaults false, so these are unchanged.
  - `duty_legs.py:103`, `:148`, `:212`: changed in this diff.
  - `duty_legs.py:232`, `:378`: `LegRule(*rule)` carries the field.
  - `duty_switch.py:481`, `:483`, `:571`, `:695`, `:696`, `:700`, `:703`, `:705`, `:706`: producer and arbiter caller, changed in this diff.
  - `duty_switch.py:519`, `:520`, `:614`, `:616`, `:623`, `:628`: `rec.leg` and the keep. Out of scope by design (change 3); the lengthened leg reaches `_kept_leg` through `plan_legs`.
  - `optimizer.py:275`, `:277`, `:279`, `:2822`, `:2823`: changed in this diff.
  - `optimizer.py:299`, `:366`, `:462`, `:465`: readers of `_leg_rule`, so they read the flag through it. `:462` is `switch_weight(..., _leg_rule(opt))` in `_avoid_priced_switches`, the reader verdict b0e62985aa adds to the note's list. Like `:465` (`switch_ban`), it takes the same `LegRule` the parity check pins.
  - Under `tests/`, the same grep returns positional `LegRule(...)` builders in `features.py` and `features_plan.py`. They remain valid with a defaulted field. No test calls `entry_rule`.
- Running-signal read traced to its tail: `running_signal.running_now` returns `sig.tracker.settled` with no change pending, else `None`. `wear.EdgeTracker.settled` defaults to `None` for a never-fed signal. The flag is `is False`, so `None`, pending and a restart's empty record all read as not stopped. The parity check covers settled False, True, `None` and pending.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `optimizer.py`'s one new field cost `module_excess_loc` +1, and dropping the cycling comment's history sentence pays it (fixer note d4; d7 in the verdict's numbering).
- `python3 tools/audit/archscore/score.py --diff d81251b243`: `Architecture score: dS +0.0000 NULL`. The first cut read `literal_clone_copies 114 -> 116` from a repeated `[..., :-1]` slice. The entry mask now reads one `np.roll`.
- Scoped gate: `python3 tests/closure.py select --diff d81251b243 --workdir $D` prints `MODE: SCOPED -- 32 script(s) run, 6 scoped out.` Every script `scope.run` names was run with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift`: each exits 0, except `tests/doc_claims.py`, red on two docstring sentences over 40 words. Both sentences were split and the script reran green (`ALL 449 checks PASSED`). `tests/stress.py` was red once, on one scenario's CPU ratio (277x against 268x), while mutant runs shared the host. Run alone at the head it reads `ALL 122 STRESS CHECKS PASSED`, worst `shoulder/tariff+pv+cycle` 184.1x, `solver work: 54 of 54 scenarios judged against the baseline captured beside this run, at 1.80x; 0 re-planned by this branch`. `tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`. `tests/env_drift.py` passes, so no fixture is claimed.
- `python3 tools/pr/ci_predict.py`: `no closures, fast, governance or instrument red predicted against d81251b24362`. That comes after deleting the two ledger pins whose lines this diff edits (`duty_legs.py/_mode_runs.RETURN_DEL.362cc6b6`, `duty_switch.py/leg_rule.RETURN_DEL.b1af03d9`).
- Merge with the open predecessors: `git merge-tree --write-tree <head> HEAD` exits 0 (no conflict) against #3907 at 258b50511488628b99a512b6032964ce0107fa4d, #4044 at fcef194a435d05c40a555e79d12ec33f31acd370, and origin/main d81251b243.

## Unpinned sites

`ci_predict.py` listed 4 sites the diff adds that had no ledger pin. Each one is killed by `tests/features_plan.py`. `mutation-autofix` pinned all four at b5e14439dc5c (`killed_by` files `duty_legs.py/_mode_runs.CLAMP_DROP.856ab9f7`, `duty_legs.py/_mode_runs.RETURN_DEL.a9283535`, `duty_switch.py/_fields.BOOLOP.f086c4e6`, `duty_switch.py/leg_rule.RETURN_DEL.99a5538e`):
- custom_components/heatpump_optimizer/duty_legs.py:183 CLAMP_DROP: applied by hand (dropping the `s_idx` bound of `cut`). T3, T5, T7 and T7b FAIL.
- custom_components/heatpump_optimizer/duty_legs.py:188 RETURN_DEL: drawn by the diff run and killed (no `SURVIVED`).
- custom_components/heatpump_optimizer/duty_switch.py:571 RETURN_DEL: drawn by the diff run and killed. The LINE_REVERT proof is on the same line.
- custom_components/heatpump_optimizer/duty_switch.py:701 BOOLOP: applied by hand (`and` to `or`). `tests/features_plan.py` exits 1 with an `AttributeError` on a pump never arbitrated (`rec` None).

## Red checks

- `tests / mutation` at 9112690fe8d3: red from this diff's own 4 killed-unpinned sites under `## Unpinned sites` (`MUTATION TABLE REFUSED -- 1016 unpinned site(s) against 1012 at the ratchet base db1bf0b2f5, 4 of them added by this diff`). `mutation-autofix` pinned them at b5e14439dc5c, and `tests / mutation` is green at that head (`tests / mutation-pins` skipped on it). No survivor: none of the 4 was left alive. Cheaper detector: none that is cheaper than the pin itself. `ci_predict.py` predicts the refusal locally (it listed these 4 before the push), and `prepr.sh` and `ci_predict.py` do not call `mutation_table.py --pin-killed`, so the fixer could not pin before the push. The pin is written by CI's own lane (`ci-autofix.md`), and recording it here is the refusal to build a second one.
- `tests / nightly-status`: red at b5e14439dc5c and not from this diff. Its step "Report the last scheduled run's conclusion" reads the last scheduled nightly on main, so the red is inherited from main's nightly. It is not a required check.

## Architecture score

`dS +0.0000 NULL`, see `## Figures`.

## Forward-carry

- Carry 0 (item 33de40d6): a top-of-tank sensor lagging a charge, and a 1 degC resolution rounding a sub-1 K rise to `no-rise`, remain unmeasured. This group does not build them: without a tank series from the contributor there is nothing to set them from, and `TANK_RISE_C` is unchanged. #4044's duty-ledger row (`tank_open`, `no-rise`) is the instrument that measures them. Lands in that group's brief in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-DUTY-LEDGER-KEPT
- Design note d2: the 1-to-5-min releases of 28.11. 15:00, 29.11. 02:15 and 14:15 and 30.11. 03:31 come from no leg rule. The sweep confirms this: at the head, no leg rule serves a hot-water leg entered from a stop that is shorter than dhw_min. The unverified candidates are the switch writes exempt from `supply_hold.hold_supply` (boost, non-plan mode, experiment) and the disinfection cycle. #4044's write reasons name the writer. Lands in that group's brief in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-DUTY-LEDGER-KEPT
- Design notes d3 and d6: a learned approach, and a hot-water share entered from running heating (rule "space", 28.11. 15:00), both need a supply/tank/power series at 1 min or finer through a charge from a stop and through a continuing charge. Neither is built here. Lands in that group's brief in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-START-APPROACH
- Design note d1: 28.11. 21:30's 10-min leg is not rescued by a minimum leg. One step (15 min, `LEG_MIN_MAX_MINUTES`) is the cap, and no figure justifies multi-step runs. Carry: dismissed: the design rules it out of shape (b), and no stage needs a change

## Friction

none

