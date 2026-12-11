R11-D12-METER-STANDBY-RESIDUAL (carry 0 of R11-D12-idle-floor, body item 2606d5c3). Before this change the meter's running threshold, `thermal_model.on_threshold_kw` = max(0.1, half the configured minimum), was the only separator the start counter's signal (`running_signal.source` into `wear.compressor_running`) and the pump-duty arbiter's ledger (`pump_arbiter.ran_kw`) read. A pump whose standby (circulation, crankcase heater, controller) draws 0.40 kW, on a 0.5 or 0.8 kW minimum, was counted as running: every standby/run transition booked a start, and every idle ledger row booked a run.

The fix: `draw_range.meter_on_kw(draw, params)`. It is `on_threshold_kw` raised to `IDLE_MARGIN` times the learned idle draw (`DrawRange.idle_kw`, which R11-D12-idle-floor learns on every surface), and capped at a configured minimum, because a pump at its modulation floor is running. With no idle learned, or one at or under `on_threshold_kw / IDLE_MARGIN`, it returns `on_threshold_kw` bit for bit. `pump_arbiter.ran_kw` returns it on `ArbiterInputs.draw`. `running_signal.source` now takes a threshold callable in place of a params callable, and the coordinator hands it `meter_on_kw` over `self._accuracy.draw`. `running_signal` no longer imports `thermal_model`. The owner is `draw_range`, which owns the learned idle and its margin (`running_kw` already reads `IDLE_MARGIN` times it, uncapped, with no minimum to cap at).

Alternatives considered:
- (a) Changing `on_threshold_kw` itself. Rejected: it is params-only and has no idle to read. It is also the P2 owner `tests/entities.py` registers for the half-minimum formula, and `power_floor_kw` reads it as a COP-sample floor.
- (b) Uncapped `IDLE_MARGIN` x idle, as `running_kw` does. Rejected: a gate-held flow-set-point install whose pump runs on its own learns an idle at its running draw. Uncapped, that idle would raise the threshold over the minimum and stop counting every real start. The matrix rows (0.5, 0.6) and (0.8, 0.8) pin the cap.
- (c) Applying it only on surfaces no flow set-point drives (`Span.plan_idle`). Rejected: a flow-set-point install with a 0.40 kW standby learns it at the gate and has the same defect. D12 asks the fix to hold on every setup.

Departure from the brief's null control, raised here: flow-set-point installs are exact wherever no idle is learned, or the learned idle is at or under `on_threshold_kw / IDLE_MARGIN` (0.2 kW on a 0.5 kW minimum). A flow-set-point install that has learned a standby above that changes the same way every other surface does: that standby is the defect.

Residual: on a surface no flow set-point drives, a 0.40 kW standby against a 0.5 kW minimum is never learned. `is_plan_idle_reading` refuses it (1.25 x 0.40 = 0.50 is not under 0.5), so the threshold stays 0.25 kW there. This fix reads the learner and does not widen it. The learner's cap is R11-D12-idle-floor's merged rule: a reading within `IDLE_MARGIN` of the minimum may be the compressor at its floor. Measured in `_MS_MATRIX` (learned, the threshold is 0.5 kW) and in R11-D12-idle-floor's check "the plan's idle rule by name" (0.4 kW against 0.5 kW refused). Carry: dismissed: the meter alone cannot separate that reading from the compressor at its floor, and widening the learner would refuse a pump's own floor draw.

D12 combination matrix (axes this diff reaches). Each row is tested in `tests/features_actuation.py`, block `R11-D12-METER-STANDBY-RESIDUAL`:
- Running source {power meter, frequency sensor, none}: `_ms_signal` drives the coordinator's own `running_signal.source` wiring.
  - Meter: a 0.40 kW reading with 0.40 kW learned reads `False`, and 0.8 kW reads `True`. Null: with no idle learned it reads `True`, as on main.
  - Frequency sensor (0 Hz): reads `False` with idle learned and `False` without. The frequency reader takes no threshold.
  - Neither source: no reader (`None`).
  - A binary running entity is no source option: `source` reads `compressor_freq_sensor` or `heat_pump_power_entity` only.
- Configured minimum {0.5, 0.8, 1.5 kW, unset (0)} x learned idle {absent, 0.1 kW (under the threshold's margin), 0.4 kW, at or over the minimum}: `_MS_MATRIX`, 14 rows, each with its threshold and the running class of 0.15, 0.40, 0.45 kW and a draw at the minimum.
- Arbiter ledger: `_ms_ran` gives 0.5 kW over a 0.40 kW idle on a 0.8 kW minimum. Null: 0.4 kW with no idle, and 0.75 kW on a 1.5 kW minimum either way.
- Heat-pump type (air-water, ground-source) and hot water (enabled, disabled): residue. `meter_on_kw` reads only `DrawRange.idle_kw` and `params.min_electrical_power`. Hot water reaches the threshold only through what the idle learner takes, and `is_idle_reading` / `is_plan_idle_reading` already refuse an interval asking hot water (R11-D12-idle-floor's checks).

## Head

`e6e4f99547227d39f8aae1f1efdbc204815068f9` merges origin/main `faedc1c7cf` into `fbe6faa91198f826a06f1d24f8bce17b491677db`. No production line moved, so the matrix, the null control and the figures below are unchanged.

Hand-resolved hunk (the only conflict; every other file merged automatically, the claim files untouched): `tests/features_frozen_budgets.json` `"lines"`, where this branch recorded 106370 and main recorded 106244. Both parents lowered the cap; the merge takes the lower, 106244, and `grep -c '' tests/features.py` on the merged tree reads 106244, so the cap equals the file. `spans` and `seam_pins` merged automatically.

Re-run at this head with `PYTHONPATH=tests/hastub`: `tests/entities.py` printed `ALL 3073 ENTITY CHECKS PASSED`, its freeze and laundering null controls included. `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`. `GATE_SCOPE=auto ./tests/run.sh` (`MODE: SCOPED -- 35 script(s) run, 6 scoped out`) exited rc 1 on one script, `tests/golden.py`, run by `run.sh`'s default `GOLDEN_MODE=strict` (an exact float comparison that does not reproduce across BLAS builds, `CLAUDE.md` rule 3); of the 38 steps it started (the 35 scoped scripts and its always-run steps), the other 37 printed `ok`. Re-run as `fixer.md` step 5 requires, `GOLDEN_MODE=drift GOLDEN_REF=faedc1c7cf python3 tests/golden.py` printed `NO UNCLAIMED DRIFT: 56 scenario(s) checked` and `NO STALE FIXTURE: 56 committed fixture(s)`, rc 0. `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`; the vacuous probe printed `VACUOUS-PROBE: PASS`. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto tools/pr/prepr.sh` exited rc 0 at `e6e4f99547`.

Earlier heads:

`fbe6faa91198f826a06f1d24f8bce17b491677db` merges origin/main `187d6b2cd1` into `97f376f630fbbdece856458efc26ae26abf9f794`, which merges origin/main `b35557330c` (v10.3.0) into the previous head `ce0b887c7a` and adds one commit recording the `tests/features_frozen_budgets.json` `lines` cap down to the branch's line count. No production line moved in either, so the matrix, the null control and the figures below are unchanged.

Cause of `ciproxy/4226-ce0b887c`'s one failure (`tests/entities.py`, 1 of 2942 checks, "null control (laundering)", read at main `cb2072352a`): the control plants a span into `tests/features.py` and expects the re-recorded manifest's `lines` to read as a raise. With the merged `tests/features.py` at 106381 lines against a recorded cap of 106383, the planted lines fit under the cap and no `lines` raise was read. The PR's diff caused it, not the environment: it nets `tests/features.py` down without recording the cap down. The repair records the cap at the merged file's line count, which `budget-raise-gate` reads as routine (down); `spans` and `seam_pins` equal main's.

The `fbe6faa911` merge conflicted only in that cap (main recorded 106372 for its 106371 lines; the merged file is 106370); it is resolved to 106370, by the same rule.

Run alone with `PYTHONPATH=tests/hastub`, `tests/entities.py` printed `ALL 3073 ENTITY CHECKS PASSED` at `fbe6faa911` and `ALL 3073 ENTITY CHECKS PASSED` at origin/main `187d6b2cd1` (the null control). Failing case: the same tree with the cap at main's 106372 printed `1 of 3073 ENTITY CHECKS FAILED`, the one failure `null control (laundering)`, the check `ciproxy/4226-ce0b887c` read red. `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_actuation.py` read `red on none` over SkylakeX, Haswell, Sandybridge and Nehalem.
`python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto tools/pr/prepr.sh` exited rc 0 at `fbe6faa911`; the vacuous probe printed `VACUOUS-PROBE: PASS`.

Earlier heads:

`ce0b887c7aad6c6666f5de067674580edf753994` merges the authored code head `9da2ce19982a53c993ff589292f2f8404aaab573`.

`9da2ce19982a53c993ff589292f2f8404aaab573` adds one commit to `ea38194d4fd18fb3a171143bbc639c141f1f2339`, touching `tests/features.py` only. It nets the stand-ins out of the `tests/features.py` freeze: the R9-F2.4 meter namespace is one line, and the two `_ds_*` readers reach `meter_on_kw` through the module-level `draw_range` alias `_r10do_draw` instead of a new import. `wc -l tests/features.py` reads 106382 at this head and 106386 at `ea38194d4f`, against the 106383 `lines` that `tests/features_frozen_budgets.json` records. No production line moved, so the matrix, the null control and the figures below are unchanged. The coordinator's line revert sits at `coordinator.py:3577` since the merge of main. It was re-run at this head: the `PROOF` line is below.
Re-run at this head with `GOLDEN_MODE=drift PYTHONPATH=tests/hastub`. `tests/entities.py` printed `ALL 2940 ENTITY CHECKS PASSED`, its freeze check included; at `ea38194d4f`, CI's `tests / fast (3.14, 2/4)` printed `4 of 2940 ENTITY CHECKS FAILED` (the control). `tests/features.py` printed `ALL 6462 FEATURE CHECKS PASSED`, and `tests/structure.py` printed `STRUCTURE RATCHET PASSED`. `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` exited rc 0.

`ea38194d4fd18fb3a171143bbc639c141f1f2339` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4226.md`. The authored code head is `765318e5db04b55ce493e0a61ad9d294a9ce3ab7`.

`0fb81999f07c87923b8ea9c4396245c3122e8b06` merges origin/main `6ece58f66e` into the authored code head `765318e5db04b55ce493e0a61ad9d294a9ce3ab7` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

765318e5db04b55ce493e0a61ad9d294a9ce3ab7, merge base 12c3eaaad88b7e2aff3611950c2d1221aa88ada9; origin/main at `date -u` 2026-12-10T08:40Z is 6ece58f66ebfe19fca2fc3d76ff3616821c59c79, which `git merge-tree --write-tree` merges without conflict.

## Mutation proof

The fix's own reverts, each `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 12c3eaaad8...HEAD --mutant '<site> LINE_REVERT' --cmd 'python3 tests/features_actuation.py'`:

```
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1483 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/running_signal.py:96 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:3577 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/running_signal.py:80 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

At `e6e4f99547` (the merge of `faedc1c7cf`, which moves no line above it) the coordinator's revert still sits at line 3582; re-run there with `--diff faedc1c7cf...HEAD`:

```
PROOF custom_components/heatpump_optimizer/coordinator.py:3582 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

At `fbe6faa911` the coordinator's revert sits at line 3582; re-run there with `--diff 187d6b2cd1...HEAD`:

```
PROOF custom_components/heatpump_optimizer/coordinator.py:3582 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

Those reverts name symbols the head removed, so they also fail by `NameError`/`TypeError`. `running_signal.py:80` is the parameter's rename (`params` back from `threshold_kw`), whose behaviour is the coordinator's argument, which `signal_old_threshold` below reverts. To show the kill has the reason the fix states, `mutant_run.py --spec` ran three semantic reverts that keep every name valid. It printed `SURVIVED NULL`, then `KILLED` for each:
- `ran_kw_old_threshold`: `meter_on_kw(None, ...)` in `ran_kw`. It fails the check "the pump-duty arbiter's ledger threshold is the same one".
- `signal_old_threshold`: `meter_on_kw(None, ...)` in the coordinator's lambda. It fails the check "the coordinator's start-counter signal on a meter install".
- `meter_on_ignores_idle`: `idle = None` in `meter_on_kw`.

Every drawn diff mutant, `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --diff 12c3eaaad8...HEAD --cmd 'python3 tests/features_actuation.py'`: 16 drawn by `--list`, no `SURVIVED` line, rc 0.

Three test stand-ins followed the seam: `tests/features.py`'s R9-F2.4 meter namespace and `_rp_refreeze`'s arbiter namespace now carry `draw=None`, the `ArbiterInputs.draw` default. The two `running_signal.source` readers at `_ds_reader`/`_ds_meter_reader` now pass `meter_on_kw(None, params)`, where they used to pass the params callable. All other stand-ins were found by one run of `tests/features.py` against a copy whose `ran_kw` logged every input without `draw`: it logged only `_rp_refreeze`, before that fixture was fixed. The two ledger pins naming the replaced lines (`ran_kw.RETURN_DEL.2d9677eb`, `source.reader.RETURN_DEL.c0b851ba`) are deleted. `python3 tests/mutation_table.py --pin-killed --base origin/main` re-pinned the diff's sites: `PIN KILLED: 7 pinned, 0 left unpinned`.

Failing test first: the head's `tests/features_actuation.py` run against the merge base's `custom_components` stops at `AttributeError: module 'heatpump_optimizer.draw_range' has no attribute 'meter_on_kw'`. At the head it prints `ALL 127 FEATURE CHECKS (ACTUATION SEAM) PASSED`.

## Null control

- `meter_on_kw` equals `on_threshold_kw` bit for bit in each matrix row with no idle, a 0.1 kW idle on a 0.5 or 0.8 kW minimum, or a 1.5 kW minimum, and with no window (`draw=None`). The check asserts `==` on the float.
- The start-counter signal with no idle learned reads 0.40 kW as running, as on main. The frequency source and the no-source install are identical with and without idle.
- `ran_kw` with no idle is `on_threshold_kw`.
- The finder's own command (`on_threshold_kw` and `compressor_running` over 0.15/0.40/0.45 kW) reads flat at both ends, because the fix rightly leaves `on_threshold_kw` alone: `0.5 [False, True, True]`, `0.8 [False, True, True]`, `1.5 [False, False, False]` at base and head. The companion below applies the threshold the readers now read to the same inputs.

## Figures

- Finder's command, base and head: `PYTHONPATH=tests/hastub:custom_components python3 finder.py` (sha1 94a9f75016ef6adf981d26ff3180a003970fbb58), run at the base on `git archive 12c3eaaad8 custom_components tests/hastub`. Base = head: `0.5 [False, True, True]`, `0.8 [False, True, True]`, `1.5 [False, False, False]`.
- Companion, the readers' threshold over minimum {0.5, 0.8, 1.5, 0} x idle {absent, 0.10, 0.40} on 0.15/0.40/0.45 kW and 0.5 kW or the minimum: `PYTHONPATH=tests/hastub:custom_components python3 probe.py` (sha1 d8776daf4b52255dddbbd7aa8b1d68c9dde41174). At the base, which has no `meter_on_kw`, it falls back to `on_threshold_kw`.
  - Base: every row with a 0.5 or 0.8 kW minimum reads `[False, True, True, True]`.
  - Head: the 0.40 kW-idle rows read `thr=0.500 [False, False, False, True]`. Every other row with a minimum is base = head.
  - Unset minimum at the head: `idle=0.1` gives `thr=0.125` (base 0.100) and `idle=0.4` gives `thr=0.500` (base 0.100). That is `IDLE_MARGIN` x idle with no minimum to cap it, the rule `running_kw` already applies.
  - The in-tree form of this table is `_MS_MATRIX`.
- Architecture score: `python3 tools/audit/archscore/score.py --diff 12c3eaaad8` prints `Architecture score: dS +0.0000 NULL`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- Kernels: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- Scope: `python3 tests/closure.py select --diff 12c3eaaad8` printed `MODE: SCOPED -- 34 script(s) run, 6 scoped out`. Each script in `scope.run` was run with `GOLDEN_MODE=drift PYTHONPATH=tests/hastub`, rc 0, except `tests/stress.py`, which is left to CI. The final code head adds only ledger pins and test fixtures over the run of each script. Re-runs after the last production or fixture edit:
  - `tests/features.py`: `rc=0 failed=0`, as `--pin-killed`'s baseline.
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED`. `module_excess_loc` is at zero headroom, and `on_threshold_kw`'s docstring keeps its line count.
  - `tests/entities.py`: `ALL 2940 ENTITY CHECKS PASSED`.
  - `tests/features_actuation.py`: `ALL 127 FEATURE CHECKS (ACTUATION SEAM) PASSED`.
  - `tests/doc_claims.py`: rc 0.
  - Goldens: `tests/golden.py` printed `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, and `tests/env_drift.py` printed `NO STALE FIXTURE: 5 committed fixture(s)`. Both claim files are untouched.
- Class seams, by the brief's rule `grep -n -E "on_threshold_kw|compressor_running|power_floor_kw" custom_components/heatpump_optimizer/*.py`, code lines only, each against its disposition:
  - `running_signal.py` `source.reader` (the start counter's class) and `running_signal.py` `note`'s `wear.compressor_running` call: closed, they read `meter_on_kw`.
  - `pump_arbiter.py` `ran_kw` (its callers `pump_arbiter.py` `_feedback`, `_note_served` and `_observe`, and `frost_hold.py` `_note_run`): closed, all read `meter_on_kw`.
  - `wear.py` `compressor_running`: takes the threshold as an argument. Closed by its one caller.
  - `duty_switch.py` `solve_fields`/`solved_fields` `compressor_running` keys and `optimizer.py` `SolveInputs.compressor_running`/`_Horizon.compressor_running` and their readers (`_run_plans`, `_solve`): the class `running_signal.running_now` settles. Closed through the signal.
  - `draw_range.py` `power_floor_kw` (read by `accuracy.py` COP fold and diagnostics, and `coordinator.py` `_fold_flow_lift`): a distinct concern, the COP/flow-lift sample floor. Its `max(on_threshold_kw, ...)` bound is left as is. Its window input (`_run_asked`, through `_evidence`) already drops every draw at or under `IDLE_MARGIN` x the learned idle, so a standby cannot set its low end.
  - `thermal_model.py` `flow_lift_power_floor_kw`/`nameplate_power_floor_kw`: configured figures read by `power_floor_kw`, no measured-draw class.
  - `optimizer.py` `_power_to_heat_pump_schedule` docstring: still true, `on_threshold_kw` owns the half-minimum figure.
  - `draw_range.py` `meter_on_kw`: the new owner.
- Input domain of the changed predicate `meter_on_kw`: idle {None, under margin, between margin and minimum, at the minimum, over the minimum} x minimum {0, 0.5, 0.8, 1.5}, as covered by `_MS_MATRIX`'s 14 rows plus `draw=None`.

## Red checks

- `tests / fast (3.14, 2/4)` (owed as `tests / fast (3.14)`), red at `ea38194d4f`: `tests/entities.py`'s check "tests/features.py keeps the freeze" refused `tests/features.py has 106386 lines, above the 106383 tests/features_frozen_budgets.json records`, and the three freeze null controls that carry that refusal failed with it. Repaired by this head's commit. Cheaper detector: one exists already. `tests/entities.py` (or `dev/audit/harnesses/features_freeze.py`'s `refusals`) run locally after the last `tests/features.py` edit reads the same line count in seconds, against about 11 minutes for the CI shard. The freeze was in force at the authored merge base `12c3eaaad8`, and the authored head `765318e5db` already read 106386, so the process existed and was not re-run after the last fixture edit: state (b). No new countermeasure: `fixer.md` step 5 already names the scope's scripts to re-run, and `tests/entities.py` is among them. Carry: dismissed: state (b), the existing step names the run
- `gate`, red at `ea38194d4f`: `FAIL run(s) [48521275542] at this head are still being judged`. It follows the tests run, and that run's only red is the one above. Carry: dismissed: no cause of its own
- `tests / fast (3.14)`, red in `ciproxy/4226-ce0b887c` (`RESULT.md` commit `4e3be93fac`, `VERDICT: FAIL` at main `cb2072352a`): `tests/entities.py` "null control (laundering)" failed, the `lines` cap 2 over the merged `tests/features.py`. Repaired by `97f376f630` and kept at the `fbe6faa911` merge; see `## Head`. Cheaper detector: `tests/entities.py` run alone after the merge of main reads it in about 10 minutes. State (b): the previous head's run preceded the merge that netted the file down. Carry: dismissed: state (b), the existing step names the run
- `tests / closures`, red at `ce0b887c7a` (job 149191134636): `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/verify_eight.py`. Main's own red, cured on main by `41b8feb2`, which this head's merge of `faedc1c7cf` carries (`git merge-base --is-ancestor 41b8feb2 HEAD` exits 0); this diff touches neither `tests/entities.py`'s reads nor `tools/audit/seat/verify_eight.py`. Carry: dismissed: cured on main by 41b8feb2, merged into this head

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


