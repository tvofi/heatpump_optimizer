R11-D17-lower-setpoint-max: on every two-zone plant `HeatPumpOptimizer._zone_setpoints` published the lower zone's set-point as `min_temp + p_norm * (span + 1.0)` against the upper's `min_temp + p_norm * span`, so a full-power step published `current_action["lower_setpoint"]` (the `lower_floor_setpoint` attribute of the climate entity, Current Setpoint and Heat Pump Action, through `entity.zone_setpoint_attributes`) 1.0 K above the user's `max_temperature`. Display only: nothing writes the value to the pump. Source: D12 survey pass 3, lead 4 (`handoff-body/r11-d12-survey-p3` at 66fcb7282b64, Carry for D2/D17).

The fix: both zones map the one power schedule onto [min_temp, max_temp]; `lower.append(upper[-1])` replaces the second scaled formula. The plan (power schedule) and the published upper set-point do not change.

Was the 1.0 K documented? It entered in 3e5aba6a1d (2026-04-05) under the inline comment `# Lower floor (slab): pre-heat more aggressively`. That comment was gone one day later (ded97c8f7c), and the offset has applied to radiator lower floors as well as slabs ever since. `docs/`, `README.md`, `strings.json`/`translations/en.json` and the current code carry no statement of it (`grep -rniE "floor_setpoint|pre-heat more" docs README.md custom_components` returns only `entity.py`'s renaming docstring), and the optimizer's own comfort model never reads the published series. I found no documented contract, so the brief's stop condition did not fire. The reviewer should judge that call against the 3e5aba6a1d comment.

Alternatives considered:
- `min(max_temp, min_temp + p_norm * (span + 1.0))`: not taken. It satisfies the metric but keeps an unjustified literal and a ramp the plan does not carry, so the lower zone would saturate at `p_norm = span/(span+1)`.
- Dropping the lower series: not taken. It changes the published attribute surface (`lower_floor_setpoint` disappears from three entities), which is outside this group's scope.

D12 combination matrix: zones {one, two} x lower emitter {floor, radiators} x max_temperature {default 23, raised 25} x room list {absent, mapped}, every row tested.
- Two zones, all 8 rows: the committed harness `dev/audit/rounds/round11/D12-survey-p3/lower_setpoint_emitter.py` with flags `''`, `--max 25`, `--rooms` and `--max 25 --rooms`, each run printing both emitters, at base and head (`## Figures`). The suite cell grid in `tests/features_plan.py` (span `R11-D17-lower-setpoint-max`) drives emitter (`radiator_power_fraction` 0, 1) x max_temperature with power swept below, across and past the band.
- One zone, all 8 rows: the suite cell grid covers emitter x max_temperature. A scratch variant of the same harness (`two_zone=False`, `CONF_TWO_ZONE_MODE: "off"`) covers all 8 rows with rooms, at both ends. `_zone_setpoints` returns `([], [])`, and `current_action` carries `setpoint` and neither zone key, byte-identical between base and head.
- Other D12 axes (buffer, secondary heat, mixing valve, DHW, control surface, cooling): the changed line reads only `two_zone_enabled`, `min_temp`/`max_temp` and the power-fraction band. These axes reach it only through the power schedule, which is unchanged. The golden null control below covers them: the 14 two-zone fixtures include valve_storage*, wood_*, *_dhw and everything_on.

## Head

`55b82e766a5c00b6845d902dfac2d2e40db1e383` merges origin/main `2ebc53eb34cc` into the previous head `99ede5657677`: no conflict (`git merge-tree --write-tree origin/main HEAD` clean; `tests/closures.json` through the ledger driver). The reviewed code is unchanged. This pass answers the `governance / instrument-self-tests` red only (see `## Red checks`).

`dbcb745c42ed0ddf1dd77201c6d86279f0d89ea7` merges the authored code head `4feca79382eafa6dcd2ade010e3b7befc277231f`.

`4feca79382eafa6dcd2ade010e3b7befc277231f` records `class_excess_loc` 16928 -> 16927 and `module_excess_loc` 21478 -> 21477 on top of `509fd50255fd`, reason in its commit message. At `509fd50255fd`, `python3 tests/structure.py` printed `2 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED`: main `12c3eaa` carries budgets 16928 and 21478, so the merged tree's -1 (this branch's `_zone_setpoints` line) was unrecorded again. After `--record`, `python3 tests/structure.py` exits 0. No code changed; `git merge-tree --write-tree origin/main HEAD` reports no conflict. Re-run at this head: `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`; the round's vacuous probe printed `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0`.

`509fd50255fde079c06b19091510b61ce4cda9af` merges main `12c3eaa` into the previous head: an automatic merge by the orchestrator, no resolution (its only reds are inherited from a merge base before #4209/#4210, which cure them on main). The reviewed code is unchanged.

`e5de5d12c3283141fcb76b7f41ee3cbf0a1ba87d` merges the authored code head `fad035b061e0e5f3c8a8c0047b407bb3c97db00e` and then merges origin/main `2c2d7a2dc3` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`fad035b061e0e5f3c8a8c0047b407bb3c97db00e` records `class_excess_loc` 16929 -> 16928 on top of `cea34b58ba2551d4ce3484bdf582d55725b079f4`, which merges origin/main `84b68dc994c068ca1a6516f5b3c12b2bb4f152ab` (2026-12-09, after the v10.2.5 stamp) into the previous head `00ecd22b3a84e5b1afea0a775aaaceef2f7eb4ec`; merge base now `84b68dc994c0`. Delta review from `e9128ab0`.
- Conflict repair only: `git merge-tree --write-tree origin/main 00ecd22b3a84` reported a conflict in `tests/golden/claimed_drift.txt`, which the claim-file driver refused (`claims-for:` 10.2.4 here against 10.2.5 on main). Resolved by taking main's file whole (claims-for 10.2.5, the R11-SEAM-product-text `coord_*` claims) and restating this branch's three `valve_storage_*` claims under it, text unchanged; `git diff origin/main HEAD -- tests/golden/claimed_drift.txt` is those three added lines and no removed line. `tests/closures.json` merged through the ledger driver.
- Structure red (owed, `tests / fast (3.14, 4/4)`): `python3 tests/structure.py` at a detached origin/main `84b68dc994c0` reads `class_excess_loc` 16929 and `module_excess_loc` 21479 (both `ok` at their budgets); at this branch it reads 16928 and 21478. Main's own tree is at its budget, so the -1 is this branch's (`optimizer.py`'s `_zone_setpoints` change, one line shorter inside a class past 300 lines). Recorded with `python3 tests/structure.py --record`, reason in commit `fad035b061`; `python3 tests/structure.py` then exits 0.

Re-run at `fad035b061e0` (2026-12-09, `PYTHONPATH=tests/hastub`):
- `python3 tests/closure.py select --diff 84b68dc994c0`: `MODE: SCOPED -- 34 script(s) run, 6 scoped out`.
- `GOLDEN_MODE=drift python3 tests/env_drift.py`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main`, `NO STALE FIXTURE`, exit 0.
- `python3 tests/doc_claims.py` (the 40-word sentence ratchet over `tests/features_plan.py`): exit 0.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`, exit 0.
- Round note's `vacuous_probe.py --head WORKTREE --base 84b68dc994c0`: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0`.

Earlier heads:

`e9128ab0f54144eb885c043f127c4cbab397cef6` merges the authored code head `de91b5c61c95bbeaafa53b31af7cf176c1985fbc` and then merges origin/main `0f62c9d2cc` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`de91b5c61c95bbeaafa53b31af7cf176c1985fbc` merges `origin/main` at `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe` (2026-12-09T00:42Z) into the previous head `932c0e0a20b99df0056e880ba2acba19274f5924`; merge base now `2d1d24a48c9c`. Conflict repair only: `git merge-tree --write-tree --name-only origin/main 932c0e0a20b9` reported a content conflict in `tests/features_plan.py`, both sides appending a section at the same point after the `_sco_box` check. This branch intended its `R11-D17-lower-setpoint-max` span; main intended its `D14-s3-02` span (the unload-mid-solve and forecast-series checks). Resolved as a union: this branch's span first, then main's, nothing dropped from either. `git diff origin/main HEAD -- tests/features_plan.py` is this branch's 33 added lines and no removed line; `git diff 932c0e0a20b9 HEAD -- tests/features_plan.py` removes no line. `tests/closures.json` and `tests/structure_budgets.json` merged through the ledger driver, `tests/golden/claimed_drift.txt` through the claim-file driver, with no conflict. Production code is unchanged from `932c0e0a20b9`: the added and removed lines of `git diff origin/main HEAD -- custom_components` equal those of the previous head against its merge base (`diff <(...) <(...) && echo SAME-PROD-DELTA` printed `SAME-PROD-DELTA`).

Re-run at this head with `PYTHONPATH=tests/hastub` (the scripts whose closure reads `tests/features_plan.py`):
- `python3 tests/features_plan.py`: `ALL 162 FEATURE CHECKS (PLAN SEAM) PASSED`, exit 0, both spans present (`ok   R11-D17-lower-setpoint-max: ...` and the D14-s3-02 `ok   the scheduled build and the what-if hand their solves the horizon's forecast series`).
- Null control, main's version of the same script: `git show origin/main:tests/features_plan.py` run at this merged tree: `ALL 161 FEATURE CHECKS (PLAN SEAM) PASSED`, exit 0 (one check fewer: this branch's span).
- `python3 tests/doc_claims.py`: `ALL 461 checks PASSED`, exit 0.
- `python3 tests/case_select.py run tests/entities.py --sample` (`CASES: FULL tests/entities.py -- 67 of 67 spans`): `ALL 2926 ENTITY CHECKS PASSED`, exit 0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, no re-record.
- `python3 tests/closure.py select --diff 2d1d24a48c9c`: `MODE: SCOPED -- 34 script(s) run, 6 scoped out`; the scripts above ran locally, the rest are left to CI.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`: exit 0 (`CI PREDICT: no closures, fast, governance or instrument red predicted against 2d1d24a48c9c`).
- Round note's `vacuous_probe.py --head HEAD --base 2d1d24a48c9c`: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`.

The figures below were taken at the earlier heads they name and are not re-taken; the merge changes no line they measure.

Earlier head note, kept for the figures below:

`c57adb44ca8b7ef1c705a5166a165ee08e1f01cf` merges the authored code head `b540ec470e0811cf938d587c1a157b6614bc24d8` and then merges origin/main `356e7dca8c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`b540ec470e0811cf938d587c1a157b6614bc24d8` merges `origin/main` at `3deb75ef5484b98c6538d51ecb619c0946935181` (2026-12-07T05:54Z) into the previous head `aa833df986640ef38412f59c5f7b5503dc0b3eea`; merge base now `3deb75ef5484`. Conflict repair only: `git merge-tree --write-tree origin/main aa833df98664` reported a content conflict in `tests/features_plan.py`, both sides appending a section before the closing `sys.exit(R.close(...))`. Resolved as a union: this branch's `R11-D17-lower-setpoint-max` span first, then main's `R11-MUTPIN-battery` span, nothing dropped from either; `git diff origin/main -- tests/features_plan.py` is this branch's 33 added lines and no removed line. `tests/golden/claimed_drift.txt` and `tests/closures.json` merged through the claim-file and ledger drivers with no conflict. Production code is unchanged from `aa833df98664`: the added and removed lines of `git diff origin/main HEAD -- custom_components` equal those of `git diff 176712a6558f aa833df98664 -- custom_components` (`diff <(...) <(...) && echo SAME-PROD-DELTA` printed `SAME-PROD-DELTA`).

Scripts whose measured closure in `tests/closures.json` reads `tests/features_plan.py` (`tests/features_plan.py`, `tests/doc_claims.py`, `tests/entities.py`), re-run at this head with `PYTHONPATH=tests/hastub`:
- `python3 tests/features_plan.py`: `ALL 160 FEATURE CHECKS (PLAN SEAM) PASSED`, both spans present (`ok   R11-D17-lower-setpoint-max: ...` and the `R11-MUTPIN-battery` checks).
- `python3 tests/doc_claims.py`: `ALL 449 checks PASSED`.
- `python3 tests/entities.py`: run as `python3 tests/case_select.py run tests/entities.py --sample` (`CASES: PLAN tests/entities.py -- FULL`): `ALL 2899 ENTITY CHECKS PASSED`, exit 0, the `tests/features.py` freeze check among them.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, exit 0, no re-record.
- Round note's `vacuous_probe.py --head HEAD --base 3deb75ef5484`: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`.

The mutation proof, null control and figures below were taken at the earlier heads they name and are not re-taken; the merge changes no line they measure.

Earlier head note, kept for the figures below:

`6bbb4ffea9f955b32d5fe5b348727fc2ccd89c73` merges the authored code head `6a91f9298ef41f0d04ab281f24da1f459ac509ad`.

`6a91f9298ef41f0d04ab281f24da1f459ac509ad`, merge base `3f0c3c83937e7931f12113a125136bd413d55c0a` (= origin/main at 2026-12-06T15:50Z).

Repair of `cd87be785ac9` (red `gate` / `tests / fast (3.14, 2/4)`: `tests/features.py has 106484 lines, above the 106452 tests/features_frozen_budgets.json records`). Two commits on it: `d0b423f083`, origin/main merged with the claim-file and ledger drivers (`pr_args.sh merge_main_with_drivers`, no conflict; `git merge-tree --write-tree origin/main cd87be785ac9` reported none), `31be6ae67f`, the cell grid moved out of `tests/features.py` into `tests/features_plan.py`; a merge of `origin/fix/r11-d17-lower-setpoint-max` (the bot's `f6cdce800e` `ci: merge main`, no conflict); and the `module_excess_loc` re-record below. Production code is unchanged from `cd87be785ac9`. The golden, harness and enumeration figures below were taken at `15fb9be4cb` against merge base `4ef23b9b357b` and are not re-taken here; the mutation proof, freeze, scope, structure and vacuous-probe figures are re-taken at this head.

## Mutation proof

Failing test first: the `tests/features_plan.py` span `R11-D17-lower-setpoint-max` imports the production `HeatPumpOptimizer._zone_setpoints` through the `optimizer` module. At merge base `4ef23b9b357b` the same grid (then in `tests/features.py`) read `FAIL ... [(True, 0.0, 23.0, [...], [... 24.0, 24.0, 24.0]), (True, 0.0, 25.0, ..., [... 26.0]), (True, 1.0, 23.0, ...), (True, 1.0, 25.0, ...)]`, all four two-zone cells with the lower series at max + 1.0. At this head it reads `ok` (`PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 115 FEATURE CHECKS (PLAN SEAM) PASSED`).

`mutant_run.py --list --diff 3f0c3c83937e...HEAD` draws no `LINE_REVERT` on the changed line (a 3-line statement became 1 line); it draws `CALL_DEL` and `CONST_SWAP` on `optimizer.py:3985`. Each ran as `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 3f0c3c83937e...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:3985 <OP>' --cmd 'python3 tests/features_plan.py'`:

```
PROOF custom_components/heatpump_optimizer/optimizer.py:3985 CALL_DEL: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:3985 CONST_SWAP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
```

The fix's own revert is hand-owed: on a `git archive HEAD` copy, `lower.append(upper[-1])` replaced by `lower.append(round(float(self.config.min_temp + p_norm * (span + 1.0)), 1))`, then `python3 tests/features_plan.py`:

```
FAIL R11-D17-lower-setpoint-max: the published lower-zone set-point never exceeds max_temperature and reaches it at full power; one zone publishes none  [[(True, 0.0, 23.0, [19.0, 19.0, 19.0, 19.4, 19.8, 20.2, 20.6, 21.0, 21.4, 21.8, 22.2, 22.6, 23.0, 23.0, 23 ...]]
1 of 115 FEATURE CHECKS (PLAN SEAM) FAILED
hand-revert exit=1
```

It fails for the reason the fix states: the lower max is max_temp + 1.0 in each two-zone cell. The round note's `vacuous_probe.py --head HEAD --base 3f0c3c83937e` printed `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`.

## Null control

- Plan and upper set-point unchanged: `env_drift.py --capture` of the head, compared with the cached merge-base capture of the same host (`env_drift.py --all 4ef23b9b357b`, cache key 5e7ca9bf71d5). 597 leaves moved across 56 scenarios, every one on the path `lower_setpoints[*]` in 14 fixtures, and 0 moved up. A fix that moved the plan or the upper series would show another path. At the head, `lower_setpoints == upper_setpoints` in all 14 fixtures that carry them; at the base the largest `lower - upper` is 1.0.
- Single zone: the 42 fixtures without zone set-points are byte-identical (`env_drift.py --all`: `ok ... byte-identical` or `may-drift ... did not move here`). The one-zone harness variant is byte-identical across its 8 cells at base and head (`cmp` of the two outputs printed `ONE-ZONE IDENTICAL base vs head (8 cells)`).
- Harness perturbation: `--max 25` leaves the base's radiator `over_max` at +1.00 K while it moves `gain_min`, so the constant is the cause and the span is not. At the head, `--max 25` reads 0.00 K.

## Figures

- Finder's harness, `dev/audit/rounds/round11/D12-survey-p3/lower_setpoint_emitter.py` (sha1 903efd4e639c09b98f73e66697f19984c874ec12): byte-identical to `handoff-body/r11-d12-survey-p3` 66fcb7282b64 `BODY.md` Appendix A. Check: `git show 66fcb7282b64:BODY.md | awk 'NR>1037 && /^```$/ {exit} NR>1037' | sha1sum` gives the same sha1. Run from the repo root with `PYTHONPATH=tests/hastub python3 <harness> [flags]`, the base and head runs paired per flag (13:31–13:33Z, 2026-12-06). The plan depends on wall-clock time, and two runs made minutes apart at the same tree differed on one-zone `setpoint`/`power`; that is why the runs were paired. RESULT `over_max`, base -> head:
  - `''`: floor +1.00 -> 0.00 K, radiators +1.00 -> 0.00 K
  - `--max 25`: floor +0.90 -> -0.10 K, radiators +1.00 -> 0.00 K
  - `--rooms`: floor +1.00 -> 0.00 K, radiators +1.00 -> 0.00 K
  - `--max 25 --rooms`: floor +0.90 -> -0.10 K, radiators +1.00 -> 0.00 K
  - `gain_min` at the head is 1.000 in every cell (base 1.000–1.200). `full_power_steps` and `pub_upper` are equal at base and head in every cell (floor 1/0/1/0, radiators 6/5/6/5 of 96).
- Enumeration, `grep -n "_zone_setpoints\|lower_setpoint" custom_components/heatpump_optimizer/*.py` at the head, 9 lines:
  - `optimizer.py:3967` `_zone_setpoints`: closed in this diff (owner).
  - `optimizer.py:4027` (the call in `_build_result`), `:4075` (`lower_setpoints=` into `OptimizationResult`), `:2670` (the field) and `:6752-6753` (`get_current_action` copies step i): carriers. They pass the bounded value through unchanged and are already guarded by `guard_pins.py` `cd766b55 lower_setpoints bound`.
  - `payload.py:176` (`CurrentAction.lower_setpoint`, a type): no value.
  - `entity.py:132,143` (`zone_setpoint_attributes`, the renaming read by `climate.py:263`, `sensor.py:661`, `sensor.py:958`): it publishes what the action carries, so it is bounded upstream by this diff.
  - No `www/` reader: `grep -rn "lower_floor_setpoint\|lower_setpoint" --include=*.js --include=*.mjs custom_components` returns nothing.
- Golden drift: `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 4ef23b9b357b` printed `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE`, rc 0. There are 3 claims (`valve_storage_flat_prices` 65, `valve_storage_low_target` 39, `valve_storage_small_tank` 50 leaves, all `lower_setpoints`). The other 11 moved fixtures are may-drift: everything_on, shoulder_two_zone, tariff_plus_two_zone, valve_storage, valve_storage_smart_write, valve_upper_direct_slab, winter_two_zone_dhw, winter_two_zone_no_dhw, wood_coil, wood_two_tank and wood_two_tank_smart_write. Each prints `MAY-DRIFT ... plan only`, and each moved only `lower_setpoints` (the null-control capture above).
- Scope at this head: `python3 tests/closure.py select --diff 3f0c3c83937e` printed `MODE: SCOPED -- 34 script(s) run, 6 scoped out`. Ran locally at this head: `tests/features_plan.py` (above), `python3 tests/case_select.py run tests/entities.py --sample` (`CASES: FULL tests/entities.py -- 67 of 67 spans`, `ALL 2896 ENTITY CHECKS PASSED`, which includes the freeze check the red named), `tests/structure.py` (`module_excess_loc` 21669 -> 21668 on the merged tree, re-recorded with `--record` at `3f0c3c83937e`; the reason is in the commit message of the head). Ran at `15fb9be4cb`: `tests/guard_pins.py` (`ALL 444 GUARD PIN CHECKS PASSED`), `tests/finite_boundary.py` (`ALL 127 FINITE BOUNDARY CHECKS PASSED`) and `tests/env_drift.py --all` (above). The other scoped scripts are left to CI (round note: prepr scoped, CI is the authority).
- `tools/pr/ci_predict.py`: `no closures, fast, governance or instrument red predicted against 4ef23b9b357b`. The harness sits at depth one under `dev/audit/rounds/round11/` (`D12-survey-p3`), so `harness_headers.py`'s `round*/D*/*.py` glob reads it. It is added to that script's measured closure in `tests/closures.json`. A first try in `inert_reads` left it UNCLASSIFIED, because `_is_header_corpus` takes the file out of `dev/audit/`'s INERT prefix.
- Structure: `tests/structure.py` shows `class_excess_loc` and `module_excess_loc` each -1, re-recorded with `--record`; the reason is in commit 52c64602e8.
- Architecture score: `python3 tools/audit/archscore/score.py --diff 4ef23b9b357b` printed `Architecture score: dS +0.0000 NULL`.
- Test location and freeze: the cell grid is a new span at the end of `tests/features_plan.py`, the roster's file. `features_freeze.py`'s `homes()` measures that span's home as `plan` (it reads only the `optimizer` module alias, so `thermal_model` does not tie it to `model`), and `tree_refusals(.)` returns `[]`. `wc -l tests/features.py` is 106451, at or below the manifest's 106452; `git diff origin/main -- tests/features.py` is empty. `tests/features_frozen_budgets.json` is not raised.

## Red checks

Read at `99ede5657677` (ciproxy/4148-99ede565, 2026-12-10): `governance / instrument-self-tests`, step prepr: `FAIL 6d predicts UNDER-SCOPED for a file an INERT edit takes out while the table lists it under inert_reads alone (r10-rca-inert-closure-recording) (got 1, wanted 0)`, 606 passed, 1 failed; it ran detached at nice 10 beside `run.sh`. Not in `merge_train.py owed-reds`. Re-run alone, `bash tools/pr/prepr.sh --self-test` (`tools/audit/prepr.sh` in the task text does not exist), nothing else running in the container:
- head `55b82e766a5c` run 1 (17:54:25Z to 18:09:11Z): `ok   6d predicts UNDER-SCOPED ... (r10-rca-inert-closure-recording)`, `607 passed, 0 failed`, rc=0.
- head `55b82e766a5c` run 2 (ended 18:24:22Z): the same line `ok`, `607 passed, 0 failed`, rc=0.
- null control, origin/main `2ebc53eb34cc` run 1 (18:24:28Z to 18:40:10Z) and run 2 (18:40:10Z to 18:55:14Z): the same line `ok`, `607 passed, 0 failed`, rc=0 each. Both ends pass alone, so the head's one red does not reproduce without the concurrent `run.sh` load.
The fixture's precondition holds at the head: `inert_reads['tests/harness_headers.py']` lists `dev/audit/harnesses/` entries absent from its closure and INERT (the `pleft` plant's `next(...)` finds one), and this diff's only `tests/closures.json` line adds `dev/audit/rounds/round11/D12-survey-p3/lower_setpoint_emitter.py` to a closure, not to `inert_reads`. Read as a load flake; no code change. Carry: dismissed: not owed, and it passes alone at the head

Read at `509fd50255fd` (2026-12-10): its CI runs were still queued, no conclusion. `tests / fast (3.14)` (owed) would redden on the unrecorded structure rows above; recorded in `4feca79382ea`. Carry: dismissed: the existing detector, `python3 tests/structure.py`, names the row; no countermeasure owed beyond running it

Read at `00ecd22b3a84` (CI run 48363194168), 2026-12-09T23:2xZ:
- `tests / fast (3.14, 4/4)` (job 148704592371, owed): `tests/structure.py` exit 2, `1 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED`, `class_excess_loc` budget 16929 against measured 16928. This branch earned the row (origin/main `84b68dc994c0` reads 16929 at its budget); recorded in `fad035b061`, see `## Head`. Cheaper detector: `python3 tests/structure.py`, under a few seconds, is already fixer.md step 5's "before every push"; the -1 appeared at the earlier head because only `module_excess_loc` of the pair was recorded there. No new detector is built: the existing one names the row, and prepr's pr-body step now passes at this head. Carry: dismissed: the existing detector catches it; no countermeasure owed beyond running it
- `governance / instrument-self-tests`: red, not owed (outside `merge_train.py owed-reds`; owner ruling 2026-12-09 ~22:45Z: never blocks a merge or a review). Carry: dismissed: not owed
- `tests / nightly-status`: main's known red (#4183), not owed. Carry: #4183
- `tests / closures` (check 148704592302): still `in_progress` at this read, started 22:25:16Z; it reads the old head. Should it or this head's run conclude `UNDER-SCOPED`, the ci-autofix job repairs it (ci-autofix.md); not duplicated here. `tests / coverage`: success. `tests / coverage-ratchet`: queued. `tests / typing`: success.

Earlier reds:

- `gate` (rolling up `tests / fast (3.14, 2/4)`, job 146106858179, `4 of 2896 ENTITY CHECKS FAILED`): the `tests/features.py` freeze refused 33 added lines. Repaired in `31be6ae67f`. Cheaper detector: `dev/audit/harnesses/features_freeze.py`'s `tree_refusals`, which already exists and runs in under a second, is in no pre-handoff path (`grep -n features_freeze tools/pr/prepr.sh tools/pr/ci_predict.py .claude/hooks/*.sh` prints nothing); its standing cost in `ci_predict.py` would be about one second per run. Owed to a separate root-cause seat (`defect-root-cause.md` step 2), not built in this fix.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none







