R11-OUTSIDE-START-APPROACH. The finding and its series are Bankaifan's (comment 6944433306 on #3670), with thanks: on an on/off install a space run entered from off draws well above its 0.53 kW floor for most of an hour (series D), and the compressor winds down for minutes after the gate write (series H), while the plan booked the floor and an off step. Approved design: design/R11-OUTSIDE-START-APPROACH at 869c3441a3 (Design review: approve, design-verdict 35468574ca). This pull request leaves #3670 open.

What it does. `approach.py` (new, pure) learns the draw by 5-minute age bin after a space-run entry (a step with a space level after one with none) while the ask sits at the floor in force, and after a run's end while nothing is asked; `draw_range.fold` hands it each settled interval (`Span`), a hot-water dwell moving only its clock. `runs.received` reads a plan's space draw through it; the true objective simulates and costs that draw (`optimizer._shipped_and_received`, the stop's share applied after it), the start and switch terms still read the shipped plan, `runs.commit` books the entry's energy on a move out of a pause (`runs.Start`), and both solves publish the received trajectory. On the meter side the coordinator files `draw_range.expect` as the interval's predicted power, the fabric tracking gate reads it, the promise is costed on `draw_range.received_schedule`, and while the interval sits inside the profile the COP judge refuses it (`MeasuredCop.judge_floor`, `COP_REFUSED_OFF_ASK`) and the draw window takes no pair. The plan's band stamp carries the entry energy (`SolveBand.approach_kwh`), shown on the status sensor's `pump_min_power` row.

Base: worktree cut from `origin/main` 0e1eba2b4aafb5dbabbac7e0b0dc31b6ca1ad83e, with the predecessors' pull-request heads merged in as two separate merge commits (pipelined start, orchestrator workaround): #3805 (R11-OUTSIDE-HONEST-DHW-RUNS) at d74d12dd22842adaa5576e06d78f0956ed61f7f4, then #3835 (R11-SEAM-learners) at 7748bdc269efb9758d85b4ee81130a4f60534948, merge commit d972dae309 (two record-text conflicts resolved: `tests/deployment_shape.py` and `dev/audit/rounds/round4/D6/claims.py`, both counting the package's files). Every figure below diffs against d972dae309, so the diff the reviewer reads is this group's alone: `git diff d972dae309...HEAD`. Production files: 8 (`approach.py`, `runs.py`, `draw_range.py`, `store.py`, `optimizer.py`, `coordinator.py`, `accuracy.py`, `sensor.py`), not above eight, so one pull request (orchestrator ruling under mandate 6893738184).

## Head

`101d8b7266e9d02fab2ddb997dd24e0a0e895502`, written 2026-11-29 (UTC), `origin/main` at `b34a7a2386`. It adds two commits to `2e095242e2`, answering verdict/3907 at `4eb26dc4af` (the `tests/features.py` freeze; `spans` is FROZEN, so the manifest raise `d66973b406` took cannot stand) and the bus's REPAIR-OWED on `instrument-self-tests` at `9b009b7453`. Delta for review: `git diff 2e095242e2 101d8b7266`.

- `8c774127a2` moves both new spans to `tests/features_plan.py`, as #3869 did. `tests/features.py` loses the R11-OUTSIDE-HONEST-DHW-RUNS span (its two blocks), the R11-OUTSIDE-START-APPROACH span, and the duty-switch block's commit-stage checks (the R10-DUTY-SWITCH-PLANNER-PRICE block keeps its marker and its -1 degC cold-day check); it is 105800 lines against the manifest's 105810. `tests/features_plan.py` gains both spans, each with the fixtures it read from `tests/features.py`'s header and earlier blocks, and the commit-stage checks at the end of the HDR span. `features_freeze.py --seam tests/features_plan.py` reads both spans as `plan` off the moved text. `tests/features_frozen_budgets.json` is `origin/main`'s bytes again: no raise. `tests/closures.json` and `tests/case_closures.json` re-record `tests/features_plan.py` (`tests/derive_closures.sh --single` and `--cases --single`). 36 ledger pins whose mutant a `tests/features_plan.py` span run KILLED now name that script (`## Mutation proof`). `r11_honest_dhw_runs.py`'s docstring names the span's new home. No production file changes.
- `101d8b7266` re-cuts D5 seat `s7` in `dev/audit/config/scopes.json` to `tests/features.py` alone, as `7df39f349a` did: with `tests/features_plan.py`'s three spans the `tests/fe*` glob held 4523 of `ledger.max_units` 4500 units (`## Red checks`, `instrument-self-tests`).
- No `prepr.sh` ran at this head: the seat was made a light seat mid-repair (at most two heavy local seats), so CI grades it; the figures below are the single scripts run before that.

`2e095242e21b132bd4722bd75990844283da6840` merges main `b34a7a2` into the previous head: an automatic merge by the orchestrator, no resolution (GitHub reported DIRTY after the v10.1.9 stamp moved the claim file, which it cannot merge without the claimnotes driver). The reviewed code is unchanged.

`06491443d5e941db37a442b7b5b61773f80675b1` merges main `46626b0` into the previous head: an automatic merge by the orchestrator, no resolution (GitHub reported DIRTY on the claim-file and ledger merges it cannot resolve without the claimnotes and ledger drivers). The reviewed code is unchanged.

`93ec047a1b597484821a7770deba3ebbfebc168d` merges origin/main `258b090997` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`4721cd36754ee34204e4307916c8dc1bc0e5317d` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`d66973b406e02abab5fb3f88d4ff014d862366b1`, written 2026-11-29T05:02Z (UTC), `origin/main` at `6d57b453b2496799f874235108acc80738722f11`. It adds two commits to `4eb26dc4af`, answering verdict/3907 `introduced-red` (the `tests/features.py` freeze refusing this pull request's two new spans, `tests / fast (3.14, 1/4)`, `tests/entities.py`): `f08391502d` merges `origin/main` `6d57b453b2` (no conflict; the repository's ledger and claim drivers resolved `tests/structure_budgets.json`, `tests/closures.json` and `tests/golden/claimed_drift.txt`), then `d66973b406` re-records `tests/features_frozen_budgets.json` with `python3 dev/audit/harnesses/features_freeze.py --record` on that merge, the raise and its reason in the commit message. No production file and no test text changes. Delta for review: `git diff f08391502d d66973b406`.

Earlier heads, as recorded:

`b4b4f18cf90d24ddc20382ac8dcb63e6a32a06bf`, written 2026-11-26 (UTC), adds four commits to `c1d1056a0c`: the `sysid.py` change, then the ledger pin on its old line dropped (delta for review: `git diff c1d1056a0c 4041ef88b2` for the two authored commits, then the merge below). `arm_refusal` reads the configuration's switch (`config.system_identification_enabled`, as `arm_from_config` does) in place of `ident.config.enabled`. Main's R11-SEAM-entity-service (#3841) added that reader; this branch's predecessor R11-SEAM-learners removed `SysIdConfig.enabled` (the switch is `arm`'s argument, ADR-003), and the merge `2c6174a723` of `origin/main` `76dd8811d4` joined the two without a conflict mark. Main's answer is unchanged, because main copies `config.system_identification_enabled` into `ident.config.enabled` before reading it. Then `8ff93225a8` merges `origin/main` `bdcfee6dcc`, because `git merge-tree --write-tree origin/main c1d1056a0c` exits 1 (`update_pr` stopped on it; #3838 R11-OUTSIDE-ROOMS-3B adds `comfort_floor.py`). Union, counts re-derived on the merged tree: `claims.py` 107 modules on disk and listed (106 until `comfort_floor.py`), `claims.py` re-run, with its two non-true rows main's own; `tests/deployment_shape.py` 126 package files, its #1218 note unchanged at 192 of 561 (pairnote overlay `PAIRNOTE OK HEAD: 192 of 561 pairs, 126 files`); `docs/architecture.md` 107 modules, the other 70 free of `homeassistant`; `tests/features.py`, where both sides appended a block before `sys.exit`, keeps both, and main's `#3616 R11-OUTSIDE-ROOMS-3B` block through `sys.exit` on the merged tree reads `ALL 31 FEATURES BLOCK PASSED`, rc 0. At `8ff93225a8`: `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` `ALL 443 checks PASSED`; `python3 tests/structure.py` `STRUCTURE RATCHET PASSED`; `tests/closure.py select` `MODE: FULL`.
- `b4b4f18cf9` merges `origin/main` `8f22a3b284` (#3906: `tools/`, `.github/workflows/governance.yml`, `tests/closures.json`, `tools/ci/selftest_closures.json`; no production or docs file) into `8ff93225a8`: CI's plain merge without this repository's drivers conflicted on `tests/closures.json` (`git -c merge.ledgermerge.driver=false merge-tree --write-tree origin/main 8ff93225a8` exit 1), and the ledger driver merges each closure as a set; the same plain merge at the head exits 0. The pair-note overlay at the head is unchanged by it.
- Failing first, through the production symbol (`fix-3907/ev/probe_arm_refusal.py`, seat evidence: `sysid.arm_refusal` with the switch off): at `c1d1056a0c` `raised AttributeError: 'SysIdConfig' object has no attribute 'enabled'`, rc 1; at the head `= 'disabled'; expected 'disabled'; match=True`, rc 0. Null control, the same probe at `origin/main` `3ee06864da`: `'disabled'`, rc 0.
- The pin that already covers it: `tests/features.py`'s check `arm_refusal answers a press on an armed experiment with 'already armed or running' ... (null control: the switch off answers ARM_REFUSED_DISABLED)`, in the block `R10-CEILING-PROBE: the experiment's step reaches the pump; the ceiling store` (`tools/audit/seat/features_block.py`, prelude by `--emit-prelude`, END the next section `R10-PROD-RESIDUE-PINS`). At `c1d1056a0c` the block dies on the same `AttributeError`, rc 1; at `4041ef88b2` `ALL 86 FEATURES BLOCK PASSED`, rc 0.
- Typing, the ruler's own flags (`--strict --warn-unused-ignores --show-error-codes --no-incremental`, `MYPYPATH`/`PYTHONPATH` stripped) under this seat's unpinned mypy 2.3.1 (`tests/typing_ruler.py --mypy` refuses it, `mypy is pinned at 2.4.1`, so this is a control, not the census): at `c1d1056a0c` 1 error, `sysid.py:2508: error: "SysIdConfig" has no attribute "enabled"  [attr-defined]`, the line CI's `tests / typing` counts; at the head 0. CI's pinned census re-measures.

c1d1056a0c, on 2c6174a723, adds `approach.py` to the five closures that hold `draw_range.py` (Red checks, `tests / closures`).

2c6174a723 merges `origin/main` 76dd8811d4 into b0313f213a: one record-text conflict, `tests/deployment_shape.py`'s pair note, resolved to the 192 of 561 pairs `pairnote_check.py` derives at 2c6174a723 (main's R11-SEAM-entity-service took two pairs under 0.80); the two coordinator `## Unpinned sites` keys are the lines at this head (`ci_predict.py --only mutation`). The open ran `prepr.sh` under `PREPR_SKIP_CODE`: the full run at b0313f213a merged with main d9100de781 passed every code step but `tools/pr/prepr.sh --self-test`, whose 4 failing rows (the ancestry-reds arm) fail identically on a pristine `origin/main` d9100de781 checkout on this Darwin host; CI's self-test job is the measure.

b0313f213a merges `origin/main` 7aa6020f2a into the authored code head 18849164a8da98e53ea605e9ca642331094aa302. Four record-text conflicts, resolved by hand, all counting the package's files after main's R11-OWNER-FLOWCAP `flow_limit.py`: `docs/architecture.md` (106 modules, 36 importing `homeassistant`, the other 69 free of it), `dev/audit/rounds/round4/D6/claims.py` and `claims.md` (106 on disk and listed, `flow_limit.py` added to each chain), and `tests/deployment_shape.py` (125 package files; 195 of the 561 script pairs at 0.80 or more, read by `pairnote_check.py` at b0313f213a). At 2c6174a723 `tests/doc_claims.py` and `tests/deployment_shape.py` pass, and the scoped gate is below (Red checks). The figures below are 18849164a8's, measured on its tree (stamped: `origin/main` at 0e1eba2b4aafb5dbabbac7e0b0dc31b6ca1ad83e, 2026-11-25T19:07Z).

## Mutation proof

At `101d8b7266` the spans run in `tests/features_plan.py`. Driver: `python3 tools/audit/seat/mutant_run.py --spec SPEC --cmd CMD --timeout 2700` (a git-archive copy of the head per mutant, the NULL control first), CMD running the script's header plus one span, the run stopping at the first failing check (seat evidence `tools3907/run_span.py`, `SPAN_FAIL_FAST=1`). NULL control: SURVIVED (the span passes unmutated) in every run.

- The 27 hand mutants below, against the R11-OUTSIDE-START-APPROACH span: 26 KILLED, including `case8a-solve-record` (`_solve_record`'s `approach=`, the mutant verdict 6ade1643 found vacuous) and `case8b-whatif-solve`. `hot-water-dwell-clock` SURVIVED, as stated in the table and under `## Unpinned sites`.
- Ledger pins naming `tests/features.py` on lines this pull request's checks kill: 36 KILLED by a `tests/features_plan.py` span and re-pointed there, each pin's `reason` saying so. 5 survived the span runs and still name `tests/features.py`: `dhw_planner.py` `DhwPlanner._dhw_shortfall.CMP_BOUND.f38f29c7`, `draw_range.py` `_fold_window.BOOLOP.dc29709b` and `_fold_window.GUARD_OFF.d042d302`, `optimizer.py` `_best_runs.GUARD_OFF.7bfa6521`, `runs.py` `commit.CMP_BOUND.b415c985`. 35 HDR-span pins were not yet driven when this head was cut (load average about 40) and still name `tests/features.py`. A pin whose script no longer kills it is reported, not failed (`PIN NOT REPRODUCED`).

Rule: each target's production line replaced as listed (a scratch driver whose list is this table), the block run, the failing check names printed, the line restored. Block: `PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude 'exec(open("PRELUDE").read())' "R11-OUTSIDE-START-APPROACH: a run's"`, PRELUDE written by the same command with `--emit-prelude PRELUDE` (the `_t2_coord` the coordinator checks read).

| target (design's mutation list) | file: line replaced | checks red |
|---|---|---|
| the floor-ask gate | `approach.py` `ApproachProfile.observe`: `split[0] <= (1.0 + tolerance) * floor_kw` -> `True` | approach learner folds nothing from a frozen, a distorted or a defrost interval, nor an entry asked above the floor |
| the count gate | `approach.py` `_levels`: `len(b) < MIN_COUNT` -> `len(b) < 1` | approach learner: zero evidence and two runs (bins under MIN_COUNT) read no approach; ... |
| the median | `approach.py` `_levels`: `np.median(list(b))` -> `max(b)` | approach learner: ... (the outlier run's first bin) |
| the age reset | `approach.py` `ApproachProfile._clock`: `self.entered_s = start_s` -> `pass` | approach learner: ... |
| the live age at step 0 | `runs.py` `_received_row`: the step-0 age -> `None` | runs.received of a batch is the one-row answer per row, bit for bit, the live age continued at step 0 |
| the max with the shipped level | `runs.py` `_mean_excess`: `max(float(levels[j]) - shipped, 0.0)` -> `float(levels[j])` | runs.received: a 15-minute run from off ...; a charge before a space run ...; runs.received of a batch ... |
| the `p_max` bound | `runs.py` `_received_row`: `min(add, max(p_max - hot - shipped, 0))` -> `add` | runs.received: a 15-minute run from off ... |
| the ramp-down's previous-interval gate | `approach.py` `observe`: `quiet and was and drawn_kw` -> `quiet and drawn_kw` | the first pause interval after a space run folds a ramp sample and no idle reading; ... |
| the true-objective-only guard | `optimizer.py` `_shipped_and_received`: `space if descent else runs.received(` -> `runs.received(` | the true objective's received draw is runs.received of the shipped plan; ... |
| the objective call removed | same line -> `space if True else ...` | the true objective's received draw ...; the published trajectory ... (space-only and hot-water solves) |
| the received order under a priced stop (note s6) | `optimizer.py` `_shipped_and_received`: `delivered_space(received, ...)` -> `delivered_space(space, ...)` | under a priced stop the received draw is the stop's share of the approach's draw; ... |
| the commit action's pause test | `runs.py` `_entry_action`: `(0.0 if ran else entry_kwh)` -> `entry_kwh` | runs.commit: no entry energy leaves the masks equal; with the learned entry ... within half a floor step |
| entry read off the combined draw (case 2) | `runs.py` `_received_row`: `on = shipped[k] > MIN` -> `shipped[k] + hot[k] > MIN` | a charge before a space run leaves the run an entry while the combined draw starts once; the published trajectory ... (hot-water solve) |
| the published trajectory's call, hot-water solve | `optimizer.py` `_optimize_with_dhw`: `_shipped_and_received(...)[2]` -> the shipped-plan `delivered_space` it replaced | the published trajectory ... (hot-water solve) |
| the published trajectory's call, space-only solve | `optimizer.py` `_optimize_space_only`: `_space_traj(_shipped_and_received(...)[2])` -> `_space_traj(optimal_power)` | the published trajectory ... (space-only solve) |
| the window gate inside the profile | `draw_range.py` `fold`: `None if kind else drawn_kw` -> `drawn_kw` | the first pause interval ... no idle reading; the COP fold refuses ...; the expected draw of an entry step ... adds no window pair |
| the ramp gate ahead of the idle store (note s3) | same line, the ramp arm only | the first pause interval after a space run folds a ramp sample and no idle reading; ... |
| the gap reads unknown (note s5) | `approach.py` `_clock`: `gap = seen is None or start - seen > end - start` -> `gap = seen is None` | after a gap the live run's age is unknown and no entry sample is folded across it |
| case 7: the pending power back to `_commanded_power()` | `coordinator.py` `_record_accuracy`: `"power": draw_range.expect(...)` -> `"power": self._commanded_power()` | the coordinator files the expected draw ...; the COP fold refuses ...; the fabric interval ... |
| case 7: the inside-profile flag forced false | `approach.py` `ApproachProfile.expect`: `self.expected_kw = total_kw if inside else None` -> `None` | the COP fold refuses ...; the fabric interval ...; the expected draw of an entry step ... |
| case 7: the promise filed from the shipped schedule | `coordinator.py` `_file_lead_predictions`: `space = draw_range.received_schedule(...)` -> `space = result.power_schedule` | the coordinator files the expected draw ... and the promise costed on the received schedule ... |
| the fabric tracking gate's reference | `coordinator.py` `_interval_space_power`: `inside_approach(...) or commanded` -> `commanded` | the fabric interval of an entry inside the learned approach keeps its metered space figure ... |
| the COP judge's approach arm | `accuracy.py` `MeasuredCop.judge_floor`: `if experiment or approach:` -> `if experiment:` | the COP fold refuses ...; the expected draw of an entry step ... the COP judge refuses it ... |
| the COP judge's wiring | `coordinator.py` `_fold_measured_cop`: `inside_approach(draw) is not None` -> `False` | the COP fold refuses the interval filed inside the approach as off its ask ... |
| the hot-water dwell's clock-only arm | `coordinator.py` `_record_accuracy`: `Span(..., heat_energy.ran_hot_water(...), ...)` -> `Span(..., False, ...)` | **SURVIVED** this block and the R11-SEAM-learners unplanned-charge block (`features_block.py --prelude ... "R11-SEAM-learners: the unplanned-charge evidence" 'R.section("R11-OWNER-CARD-EXTERNAL-HEAT'`, 19 checks pass at both ends). Disposition under `## Unpinned sites` |

## Null control

The unmodified tree (d972dae309) has no `approach` module and no `runs.received`, so every check in the block fails to import there; the block's own nulls are each check's second arm: no learned profile (or a bin under its count) gives `None` and the shipped array itself (`is`), the shipped total as the expected draw, the shipped schedule as the promise, the fabric interval skipped as tracking, the COP judge reading the floor as before, the base masks equal with no entry energy, and the published trajectory equal to the shipped plan. The brief's null: a run already at the floor has no excess (harness arm `approach`, `null, a run at the floor`). `GOLDEN_MODE=drift` against d972dae309: no golden fixture moves (no fixture carries approach evidence), so no claim line is owed and both claim files are byte-identical to d972dae309.

## Figures

- At `101d8b7266`: `python3 dev/audit/harnesses/features_freeze.py --check` `FEATURES FREEZE: HOLDS (0 refusal(s))`, `tests/features.py` 105800 lines against 105810; `PYTHONPATH=tests/hastub python3 tests/features_plan.py` passes, rc 0; `PYTHONPATH=tests/hastub python3 tests/structure.py` `STRUCTURE RATCHET PASSED`; `python3 tools/audit/archscore/score.py --diff b34a7a2386` `Architecture score: dS +0.0000 NULL`; `python3 -I tools/audit/check_scopes.py --repo .` `ok D5 ... s7:1f/0loc/4402u ... s9:70f/0loc/4077u` (at `8c774127a2`: `FAIL D5 ... s7 holds 4523 units`); `python3 -I dev/audit/harnesses/owner_only_channel.py`: `ok   SCOPES null: ... passes check_scopes` (the arm red at `9b009b7453`), `RESULT arms=47 failed=1`, the one failure the overlap/orphan SCOPES arm's local `TimeoutExpired` (its 300 s timeout against `check_scopes.py`'s 6.5 min here at load average about 40; both arms `ok` in CI's job 141349300413).

- At `d66973b406`: `python3 dev/audit/harnesses/features_freeze.py --check` `FEATURES FREEZE: HOLDS (0 refusal(s))`, at `4eb26dc4af` `REFUSED (3 refusal(s))`; `PYTHONPATH=tests/hastub python3 tests/structure.py` `STRUCTURE RATCHET PASSED`; `python3 tests/closure.py select --diff 6d57b453b2` `MODE: FULL` (`tools/ci/selftest_closures.json` changes the gate), left to CI. `PYTHONPATH=tests/hastub python3 tests/entities.py` (the script the verdict names) `ALL 2802 ENTITY CHECKS PASSED`, rc 0, its freeze check `ok`.
Every figure is at the head named above, against base d972dae309 (the predecessor merge), unless a line says otherwise.

- Block, 18 checks: `PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude 'exec(open("P").read())' "R11-OUTSIDE-START-APPROACH: a run's"`, P written first by `PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --emit-prelude P "R11-OUTSIDE-START-APPROACH: a run's"`: `ALL 18 FEATURES BLOCK PASSED`. At d972dae309 the block cannot import `approach`, which that tree does not have.
- Whole script: `PYTHONPATH=tests/hastub python3 tests/features.py`: `ALL 6256 FEATURE CHECKS PASSED`, rc 0 (at 6e6b19d039; the block, rerun at the head, passes 19).
- Harness arm (synthetic; series D's shape as the design states it, not the raw series): `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_honest_starts_runs.py approach`. Rule for the excess: sum of (kW - 0.53) x 5/60 over 5-minute means of 1.25 kW falling 12.6 W/min to the floor. Printed: excess 0.373 kWh over 65 min (the design's spike s1 read 0.377 on the raw series); runs from off of 15, 30, 45 and 60 min meter 2.24, 2.06, 1.88 and 1.70 times a plan at the floor; null, a run at the floor: excess 0.000 kWh. Five such runs folded through `draw_range.fold`: entry 0.371 kWh over the floor, ramp level 0.785 kW. A clamped 0.53 to 3.0 kW house at 5 C, solved with no approach and with the learned one: 1.0 off-to-on edges per day each, shipped 9.75 kWh each, received 9.82 and 9.81 kWh, received energy cost 1.210 each, lowest room 19.94 and 19.95 C, 13 steps over a 1.0 kW cap shipped and received each. Null: exit 0 asserts the plan with no approach receives its shipped array itself.
- Structure: `PYTHONPATH=tests/hastub python3 tests/structure.py`: every budget held; re-recorded down (commit 'R11-OUTSIDE-START-APPROACH: re-record two structure rows this change lowered'): `class_excess_loc` and `in_function_copies`, each lowered by the payments below.
- Architecture score: `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff d972dae309`: `Architecture score: dS +0.0000 NULL`. Before the payments it read WORSENS on `shared_inplace_writes`, `duplication_copies`, `params_over_10`, `coord_footprint`, `literal_clone_copies` and `dead_members`. Payments, each its own commit and none a step-17 shape: the expected draw is kept by `ApproachProfile.expect` (an own write, not one into the profile from `draw_range`); `approach.stored_config` is the one parse of a stored record's configured range, `DrawRange.from_dict` reading it too (the clone it formed); `draw_range.Span` carries the experiment flag and `runs.Start` the entry energy, so `fold` and `runs.commit` keep ten parameters; the promise schedule is bound before `note_promise`, which stays a delegation; `_analyze_forecast_trajectory` computes its two identical 12 h decay weights once (paid `optimizer.py`'s lines, design note s4).
- Golden drift: `GOLDEN_MODE=drift GOLDEN_REF=d972dae309 PYTHONPATH=tests/hastub python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against d972dae309` and `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`. No fixture carries approach evidence, so none may move; `tests/golden/claimed_drift.txt` and `card_claimed_drift.txt` are byte-identical to d972dae309 (`git diff --quiet d972dae309 HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt && echo IDENTICAL` prints IDENTICAL).
- Closures: `./tests/derive_closures.sh --scripts-from F --record-only --out-dir D`, F the 28 scripts whose committed closure held `draw_range.py` (approach.py's one importer), then `python3 tests/closure.py merge --in-dir D --partial --allow-failures`: 28 closures updated. `PYTHONPATH=tests/hastub python3 tests/entities.py` then reads every tracked file measured; the deployment-shape note reads 124 package files and 191 of 561 pairs at >= 0.80 (the numbers that script derives).
- Comment ratchet: `PYTHONPATH=tests/hastub:tests python3 -c "import comment_ratchet; [print(p, n) for n, p, d in comment_ratchet.gate('origin/main')]"`: long units 2299 at base and head.
- The axis (design note s8), the four roads at d972dae309 and at the head, each `| wc -l` over `custom_components` (R3 and R4 over the files the design names): R1 `git grep -n "_commanded_power()\|_commanded_split()"` 25 and 25, one line's text changed (the pending power, now `draw_range.expect`: E); R2 `git grep -n 'predicted_power_kw\|pending\["split"\]\|pending.get("power")'` 14 and 13, the one gone being `_record_accuracy`'s fold condition, whose attribution moved into the fold call's `Span` on a line R2 already returns; R3 `git grep -n "plan_promise(\|power_schedule"` 19 and 19 (the promise now files `draw_range.received_schedule`: E); R4 `git grep -n 'action.get("power"\|get("dhw_power"'` 10 and 10. Every line keeps the design's disposition (its axis section and the verdict's v2-1); as built, E is the pending power, the fabric tracking gate (`_interval_space_power`, reading `draw_range.inside_approach`) and the promise, and G is the COP judge and the draw window.
- Mutation proof: the table above, 25 targets, 24 red, 1 survivor dispositioned under Unpinned sites.
- Production files: 8, `git diff --name-only d972dae309 HEAD -- custom_components | wc -l`.

## Unpinned sites

- `coordinator.py` `_record_accuracy`, the `Span`'s third field (`heat_energy.ran_hot_water(...)`, whether the settled dwell saw hot water): the hand mutant forcing it `False` survives this block and the R11-SEAM-learners unplanned-charge block. Under the mutant such a dwell reaches `fold`'s other arms; it cannot be a window or idle sample there only where its split asks hot water, and the observable left is the steady-run map's commit timing and an approach sample on a dwell whose split asked space. The arm keeps the base's rule that such a dwell reaches no fold arm but the run clock. A check needs the heat meter's dwell attribution driven to `ran_hot_water`, which no fixture in `tests/features.py` builds today. Disposition: unpinned, stated; `prepr.sh`'s sampled survivors are listed below. Carry: R11-OUTSIDE-START-APPROACH (pending orchestrator ruling: pin by a meter fixture, or accept)

Rule: every site `prepr.sh` step 7d lists for this diff (93), each `file:line KIND` as it prints it. Disposition for each: a production site under `custom_components/`, so `mutation-autofix` pins the ones the suite kills; the hand mutants above already drive the lines that carry the behaviour.

- `custom_components/heatpump_optimizer/accuracy.py:1305 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:35 CONST`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:38 CONST`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:41 CONST`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:43 CONST`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:45 CONST`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:47 CONST`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:96 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:99 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:101 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:101 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:104 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:104 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:105 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:106 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:106 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:108 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:109 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:115 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:118 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:118 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:120 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:120 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:122 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:124 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:130 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:136 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:138 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:138 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:140 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:156 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:163 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:172 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:172 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:174 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:184 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:189 CMP_BOUND*2`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:189 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:196 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:196 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:197 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:205 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:205 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:207 CLAMP_DROP`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:208 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:208 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:211 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:217 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:217 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:219 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:226 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:226 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/approach.py:228 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5351 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9939 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:578 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:905 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:905 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:908 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:966 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:972 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:996 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:1001 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:1001 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:1003 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:1020 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:1020 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:1027 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:1029 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/optimizer.py:354 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:79 CLAMP_DROP`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:79 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:140 CLAMP_DROP*2`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:141 CLAMP_DROP*2`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:142 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:142 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:143 CLAMP_DROP`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:144 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:163 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:163 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:167 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:169 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:177 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:178 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:180 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:181 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:186 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:189 CLAMP_DROP*2`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:191 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:324 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:324 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/runs.py:326 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:2508 GUARD_OFF`: mutation-autofix (`arm_refusal`'s switch, read from the configuration at the head; the ledger pin on its old text, `arm_refusal GUARD_OFF 2569c66f`, is dropped because the line it named is gone)

`prepr.sh`'s sampled mutants (`mutant_run.py`, the first 40 of the diff's added lines, `MUTANT_CMD` the block above) left 13 survivors at 89316354b5; six now fail the learner-boundaries check (re-driven by the hand-mutant driver: the ask at the tolerance edge, the covered age, the standby draw, the one-interval gap, the gap inside a live run, `MIN_COUNT`). The other seven:
- `approach.py:38`, `:41`, `:43`, `:47` CONST_SWAP (`BINS`, `RAMP_BINS`, `DEPTH`, `_SLACK`): constants from one install's series, named so in the module (design note s2); no value is pinned, by design.
- `approach.py:107` CONST_SWAP (the ramp age's minutes divisor): only the first interval after a run's end is a ramp sample, at age 0, so the bin is 0 under either divisor; equivalent.
- `approach.py:109` RETURN_DEL (`return None` -> `pass`): the implicit return is `None`; equivalent.
- `accuracy.py:1285` CONST_SWAP (`experiment` defaulting `True`): every production caller passes `experiment`; the default is read by none.

## Departures from the architect note

Each raised here for the reviewer and the orchestrator; none changes the approved shape's owners or its axis dispositions.

1. No coordinator accessor beside `_commanded_power`. The expected draw is `draw_range.expect`, called where `_record_accuracy` files the pending prediction (its `"power"`), and the profile keeps it (`ApproachProfile.expected_kw`, by its own method) for the interval's readers when it settles (`draw_range.inside_approach`). Measured: the accessor put the coordinator class over `max_class_loc` and `seam_cut_total` 413 -> 416 (`tests/structure.py`); a pending-dict read in the two readers cost the same two cuts.
2. `accuracy.py` is touched: `MeasuredCop.judge_floor` takes `approach` beside `experiment`, the same `COP_REFUSED_OFF_ASK` for the same reason (drawn over asked is no efficiency reading). `_fold_measured_cop` sat at CC 15, and a gate of its own there crossed `functions_cc_over_15`.
3. The status attribute is a key of the existing `pump_min_power` row (`approach_kwh`, stamped by `draw_range.solve_band` on the plan's `SolveBand`), not a separate attribute: no coordinator payload line.
4. A bin under its count ends the profile (the note: reads as none); the profile is contiguous from age 0.
5. The ramp level is read against the floor, as the entry is.
6. Residue named, not changed: `optimizer.py`'s `predicted_cost` (`paid_cost_of(optimal_power)`) and `_replay_end_state` read the shipped plan (category P: published, no meter in the expression).
7. Spike s1's figures are re-derived from series D's shape as the note states it (1.25 kW falling 12.6 W/min), not the raw series, which is in no tree: 0.373 against the note's 0.377 kWh.

## The note's carried items, as built

- s1: harness arm `approach` prints the figures (Figures). s2: `approach.py`'s constants are named one install's. s3: measured: the series-H interval held at the gate reaches the idle store at the base rule (the ramp check's null arm reads it as an idle reading), so the ramp arm goes ahead of it (`fold` hands `_fold_window` no draw for a ramp interval). s4: paid in the same files (Figures, structure and architecture score). s5: the run's clock is stored (`entered_s`, `ended_s`, `seen_s`, `running`), an interval after a gap longer than itself reads the age unknown, and the expected draw is not stored. s6: pinned (the priced-stop check). s7: credited in every commit and here. s8: Figures, the axis rule. r1: case 7 as the coordinator checks (pending power, promise, fabric gate, COP fold); the defrost derate and `power_ratio` read the pending power through `AccuracySample.predicted_power_kw`, pinned at that power, not at the derate. v2-1: the four R4 lines stay on the shipped split, unchanged. v2-2: `ledger.py`'s `meter_calibration` reads the pending power, pinned at that power.

## Architecture score

- `coord_footprint` 2526 -> 2529 (`python3 tools/audit/archscore/score.py --diff 76dd8811d4` at `c1d1056a0c`, and CI's `arch-score` at `4ded335674`: `Architecture score: dS +3.1822 WORSENS (inadmissible: coord_footprint 2526->2529)`, with `shared_inplace_writes` 2 -> 1) is the predecessor R11-SEAM-learners' (#3835) rise, which this branch merges (`d972dae309`), not this group's. #3835's own body explains it as the evidence plumbing its design places in the coordinator, and its `arch-score` passes on that explanation. Rule: `archscore.metrics.footprint.measure`'s per-function `charged` list at `76dd8811d4` and at `c1d1056a0c` differs only in `_async_learn_heat_span` 4 -> 11, `_observe_heat_energy` 0 -> 1, and the new `_freeze_facts`, `_space_evidence` and `_ceiling_frozen` at 1 each. `git log -G` attributes every one of those to R11-SEAM-learners commits `8143a4dff3` and `77eec1d8b4`. Null control for this group's own delta: `score.py --diff d972dae309` (`## Figures`) reads `dS +0.0000 NULL`. The sysid commit at the head charges no coordinator function.

## Raise justification

One raise, inherited from the stacked predecessor #3805 (R11-OUTSIDE-HONEST-DHW-RUNS), none of this group's own. Under mandate 6893738184 (scope `all`, CLAUDE.md rule 2, decision 0013). The `tests/features_frozen_budgets.json` raise this section justified at `d66973b406` is gone: the manifest is byte-identical to `origin/main` `b34a7a2386` (`## Head`).

**`tests/structure_budgets.json`: `module_excess_loc` 21598 -> 21647 (+49).**
- `python3 -I tools/policy/budget_raise_gate.py --base b34a7a2386 --head 101d8b7266 --pr 3907` lists exactly one raise: `RAISE tests/structure_budgets.json: module_excess_loc: 21598 -> 21647`. `PYTHONPATH=tests/hastub python3 tests/structure.py` at the head: `STRUCTURE RATCHET PASSED`.
- Per module (each module's span past `MODULE_LOC_LIMIT` 2000, `tests/structure.py`'s `module_excess` rule, measured at `origin/main` `b34a7a2386` and at the head): `optimizer.py` 4758 -> 4798 (+40) and `dhw_planner.py` 192 -> 201 (+9); no other module moves. The same measure between #3805's head `df186b0b15` and this head reads 21647 -> 21647: this group's own delta adds nothing, and the +49 is #3805's (`optimizer.py`'s `_charge_runs`, `_COMBI_COMMIT_SLACK_K` and the committed build in `_combi_flux_exchange`; `dhw_planner.py`'s `dhw_charges` import, `_DhwPlanContext.coast`, the `charge_runs` attribute, the commit and `whole_charges` calls), re-recorded in #3805's `156a4a5980` with the reason in its message.
Payments tried: none taken (#3805's, in its own `## Raise justification`, re-read at this head); each, and why not:
  - Moving `_charge_runs` into `dhw_charges.py`, which is under the limit: it reads `optimizer._engaged`, so the move either makes an import cycle (`import_cycle_modules` is 0, at zero headroom) or duplicates the engagement rule.
  - Moving the legionella helpers (`_forced_off_with` to `_drop_off_steps`, about 70 lines) out of `dhw_planner.py`: that redesigns a seam this outside pull request does not own.
  - Trimming comments and docstrings in `dhw_planner.py` and `optimizer.py`: none of that prose is made redundant by the change, and cutting live prose to fit is not a payment (`fixer.md`).

Architecture score: dS +0.0000 NULL

Before: `python3 tools/audit/archscore/score.py --diff d972dae309` at the previous code head reads `Architecture score: dS +0.0000 NULL` (`## Figures`). After: `python3 tools/audit/archscore/score.py --diff b34a7a2386` at this head (`origin/main` `b34a7a2386`, the merge base, so the diff is the pull request's whole delta) prints `Architecture score: dS +0.0000 NULL`. The archscore metrics do not read the budget files, so the re-record does not move the score.

## Red checks

- `tests / fast (3.14)` (the `1/4` shard, `tests/entities.py`, at `4eb26dc4af`): the `tests/features.py` freeze refused this pull request's two new spans and its line growth (`features_freeze.py --check` at `4eb26dc4af`: `FEATURES FREEZE: REFUSED (3 refusal(s))`). `d66973b406` answered it with a manifest raise, which the verdict at `4eb26dc4af` refuses (`spans` is FROZEN). Repaired at `101d8b7266` by the move (`## Head`): the two spans and the commit-stage checks run in `tests/features_plan.py`, the manifest is `origin/main`'s, and `features_freeze.py --check` reads `FEATURES FREEZE: HOLDS (0 refusal(s))` with `tests/features.py` at 105800 lines against 105810. Cause: both spans were written before the freeze landed on `main` (`62d50e9990`, 2026-11-27; the spans' first commits `e6899fb176` 2026-11-17 and `b69c9b82d1` 2026-11-25), so the freeze's precondition changed under the branch, state (d); the first repair then read a seam home off the whole span (`surface`, carried by the main-side checks that followed each new header inside it) instead of off the moved text (`plan`), and took the raise for a seam script it did not need. Cheaper detector: `python3 dev/audit/harnesses/features_freeze.py --check` and `--seam` on the seam script, seconds each, which `tests/entities.py` already runs. No countermeasure built here: the detector exists and runs in the scoped gate whenever `tests/features.py` changes. Carry: dismissed: repaired in this pull request; the detector exists.
- `tests / fast (3.14)` (job 139696141460, head `4ded335674`): `FAILED python3 tests/features.py`, `AttributeError: 'SysIdConfig' object has no attribute 'enabled'`, `1 TEST SCRIPT(S) FAILED`. It is the `arm_refusal` defect repaired at the head (`## Head`); the R10-CEILING-PROBE block passes there. Cheaper detector and cost: as for `tests / typing` below. Carry: dismissed: repaired in this pull request.
- `tests / coverage-ratchet` (job 139708276939, head `4ded335674`): `FAIL package coverage 93.30 % >= 96.0 %`, `config_flow.py 99.91 %`, `35 below` per module. The coverage run it reads (`tests / coverage`, job 139696141466) logged `ran tests/features.py exit=1 wall=883s`: features.py died on the same `AttributeError` at the R10-CEILING-PROBE block, so the blocks after it ran no statements. Repaired at the head with that defect; CI's coverage run re-measures. No cheaper detector of its own: the ratchet reads the coverage run, and the crash's detector is the one named above. Carry: dismissed: a consequence of the repaired crash.
- `tests / typing` (job 139696141501, head `4ded335674`): `FAIL errors did not grow [recorded 0, measured 1 (+1)]`, `by_code[attr-defined]`, `sysid.py` 1. Repaired at the head (`## Head`). Cause: two branches each correct alone met at the merge of main with no conflict mark, the same class as #3835's `tests / fast` red. Cheaper detector: the pinned `typing_ruler.py --mypy` run on the merged tree, which `prepr.sh` does not run. Its standing cost is the HA-stub install plus a whole-package strict mypy pass, so no countermeasure is built here. The class is #3835's `## Red checks` finding. Carry: dismissed: the class is recorded where #3835 records it, and this instance is repaired here.
- `arch-score / arch-score` (job 139695941416, head `4ded335674`): `unexplained: coord_footprint 2526->2529`. Answered under `## Architecture score`; the rise is #3835's, inherited by the stacked base. The gate's cheaper detector is `score.py --diff` against `origin/main` rather than the predecessor merge, which this body's figure used. Carry: dismissed: the gate now reads the explanation; the code is unchanged.
- `codeql / Analyze (python)`: red only on commits of the predecessor branches this base merges (#3805 at d74d12dd22, #3835 at 7748bdc269), none on this group's own commits, which have had no CI run yet (a handoff ref runs no job). Its answer is that pull request's; the cause is outside this group, owner the predecessor's pull request.
- `governance / env-matrix`: red only on commits of the predecessor branches this base merges (#3805 at d74d12dd22, #3835 at 7748bdc269), none on this group's own commits, which have had no CI run yet (a handoff ref runs no job). Its answer is that pull request's; the cause is outside this group, owner the predecessor's pull request.
- `governance / policy-docs`: red only on commits of the predecessor branches this base merges (#3805 at d74d12dd22, #3835 at 7748bdc269), none on this group's own commits, which have had no CI run yet (a handoff ref runs no job). Its answer is that pull request's; the cause is outside this group, owner the predecessor's pull request.
- `governance / wave-script`: red only on commits of the predecessor branches this base merges (#3805 at d74d12dd22, #3835 at 7748bdc269), none on this group's own commits, which have had no CI run yet (a handoff ref runs no job). Its answer is that pull request's; the cause is outside this group, owner the predecessor's pull request.
- `tests / briefs`: red only on commits of the predecessor branches this base merges (#3805 at d74d12dd22, #3835 at 7748bdc269), none on this group's own commits, which have had no CI run yet (a handoff ref runs no job). Its answer is that pull request's; the cause is outside this group, owner the predecessor's pull request.
- `tests / fast (3.14)` before `4ded335674`: red only on commits of the predecessor branches this base merges (#3805 at d74d12dd22, #3835 at 7748bdc269), none on this group's own commits, which have had no CI run yet (a handoff ref runs no job). Its answer is that pull request's; the cause is outside this group, owner the predecessor's pull request.
- `tests / mutation`: red on commits of the predecessor branches this base merges (#3805, #3835; the 151 commits between origin/main and this head read as one history), and predicted here by `prepr.sh`'s `ci_predict.py` for this diff: its added sites carry no ledger pin until `mutation-autofix` pins those the suite kills, and six pins on lines this diff rewrote were dropped. Cheaper detector: `ci_predict.py` in `prepr.sh` step 6d, which predicted it here, seconds per run; nothing cheaper records a pin, which only a mutation run measures.
- `tests / closures` UNDER-SCOPED: predicted at 18849164a8 for `approach.py` in `tests/backtest.py`, `tests/edge.py`, `tests/optimality.py`, `tests/stress.py` and `tests/validate.py`, whose committed closures list `draw_range.py`, its one importer; c1d1056a0c adds `approach.py` to those five closures, and `ci_predict.py` at c1d1056a0c predicts no closures red. `closures-autofix` replaces them with CI's Linux recording. Cheaper detector: `ci_predict.py` in `prepr.sh` step 6d, which predicted it.
- `budget-raise-gate / budget-raise-gate`: the gate reads one raise at `101d8b7266`, `tests/structure_budgets.json` `module_excess_loc` 21598 -> 21647, #3805's, answered under `## Raise justification`; it is red until an approving review at this head (the approval it read was at `4eb26dc4af`; `budget_raise_gate.py` locally: `REFUSED: tvofi's approval is on 4eb26dc4af60, not this head`). The `tests/features_frozen_budgets.json` raise `d66973b406` carried is gone. No cheaper detector: the gate is the review itself, and the local run of `budget_raise_gate.py` predicted it. Carry: dismissed: the raise is #3805's and awaits the review at this head.
- `instrument-self-tests` (job 141349300413, head `9b009b7453`): `owner_only_channel.py`'s SCOPES null arm (`Show a planted owner-only canary reaching n...`) and `check_scopes.py --self-test`'s live-scopes arm (`live False`) failed because `check_scopes.py` refused the live scopes: D5 seat `s7`'s glob `tests/fe*` held 4515 of `ledger.max_units` 4500 units there (`text_ledger.py units --dim D5` per file at `9b009b7453`: `tests/features.py` 4473, `tests/features_plan.py` 41, the manifest 1), the excess this pull request's two spans' comments in `tests/features.py`; after the move the same glob holds 4523 (4402, 121, 1). Repaired at `101d8b7266` by the re-cut (`## Head`): `s7` 4402 units, `s9` 4077 (`check_scopes.py` at the head). Cause: comment text added to a file a capped seat's glob holds, and the seat ledger is not among the checks a test-only diff runs locally, state (b). Cheaper detector: `python3 -I tools/audit/check_scopes.py --repo .`, about 6 minutes on this host, which `prepr.sh` does not run for a `tests/` diff. No countermeasure built here: `7df39f349a` met the same class on the same seat and the repository answers it by re-cutting in `scopes.json`. Carry: dismissed: repaired in this pull request.
- `codeql / Analyze (actions)`: read red by `prepr.sh`'s ancestry-reds step on a commit in this branch's ancestry, not at the pull request's last head: at `4eb26dc4af` it concluded `success` (job 141149702122). The pull request's diff against `origin/main` `6d57b453b2` touches no `.github/` file (`git diff --name-only 6d57b453b2 HEAD -- .github | wc -l` prints 0), and CodeQL's actions analysis reads only workflow files, so no commit of this pull request's own delta can turn it red at a later head. No cheaper detector: the analysis is CodeQL's own run. Carry: dismissed: not this diff's red; the head's run is green.
- `codeql / Analyze (javascript-typescript)`: read red by `prepr.sh`'s body check on a commit in this branch's history, not at the pull request's last head: at `4eb26dc4af` it concluded `success` (job 141149702094). The pull request's diff against `origin/main` `6d57b453b2` touches no JavaScript or TypeScript file (`git diff --name-only 6d57b453b2 HEAD | grep -cE '\.(m?js|ts)$'` prints 0), so this pull request's own delta cannot turn it red at a later head. No cheaper detector: the analysis is CodeQL's own run. Carry: dismissed: not this diff's red; the head's run is green.

## Forward-carry

none

## Friction

none




