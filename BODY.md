R11-D17-lower-setpoint-max: on every two-zone plant `HeatPumpOptimizer._zone_setpoints` published the lower zone's set-point as `min_temp + p_norm * (span + 1.0)` against the upper's `min_temp + p_norm * span`, so a full-power step published `current_action["lower_setpoint"]` (the `lower_floor_setpoint` attribute of the climate entity, Current Setpoint and Heat Pump Action, through `entity.zone_setpoint_attributes`) 1.0 K above the user's `max_temperature`. Display only: nothing writes the value to the pump. Source: D12 survey pass 3, lead 4 (`handoff-body/r11-d12-survey-p3` at 66fcb7282b64, Carry for D2/D17).

The fix: both zones map the one power schedule onto [min_temp, max_temp]; `lower.append(upper[-1])` replaces the second scaled formula. The plan (power schedule) and the published upper set-point do not change.

Was the 1.0 K documented? It entered in 3e5aba6a1d (2026-04-05) under the inline comment `# Lower floor (slab): pre-heat more aggressively`. That comment was gone one day later (ded97c8f7c), and the offset has applied to radiator lower floors as well as slabs ever since. `docs/`, `README.md`, `strings.json`/`translations/en.json` and the current code carry no statement of it (`grep -rniE "floor_setpoint|pre-heat more" docs README.md custom_components` returns only `entity.py`'s renaming docstring), and the optimizer's own comfort model never reads the published series. I found no documented contract, so the brief's stop condition did not fire. The reviewer should judge that call against the 3e5aba6a1d comment.

Alternatives considered:
- `min(max_temp, min_temp + p_norm * (span + 1.0))`: not taken. It satisfies the metric but keeps an unjustified literal and a ramp the plan does not carry, so the lower zone would saturate at `p_norm = span/(span+1)`.
- Dropping the lower series: not taken. It changes the published attribute surface (`lower_floor_setpoint` disappears from three entities), which is outside this group's scope.

D12 combination matrix: zones {one, two} x lower emitter {floor, radiators} x max_temperature {default 23, raised 25} x room list {absent, mapped}, every row tested.
- Two zones, all 8 rows: the committed harness `dev/audit/rounds/round11/D12-survey-p3/lower_setpoint_emitter.py` with flags `''`, `--max 25`, `--rooms` and `--max 25 --rooms`, each run printing both emitters, at base and head (`## Figures`). The suite cell grid in `tests/features.py` (marker `# R11-D17-lower-setpoint-max`) drives emitter (`radiator_power_fraction` 0, 1) x max_temperature with power swept below, across and past the band.
- One zone, all 8 rows: the suite cell grid covers emitter x max_temperature. A scratch variant of the same harness (`two_zone=False`, `CONF_TWO_ZONE_MODE: "off"`) covers all 8 rows with rooms, at both ends. `_zone_setpoints` returns `([], [])`, and `current_action` carries `setpoint` and neither zone key, byte-identical between base and head.
- Other D12 axes (buffer, secondary heat, mixing valve, DHW, control surface, cooling): the changed line reads only `two_zone_enabled`, `min_temp`/`max_temp` and the power-fraction band. These axes reach it only through the power schedule, which is unchanged. The golden null control below covers them: the 14 two-zone fixtures include valve_storage*, wood_*, *_dhw and everything_on.

## Head

`15fb9be4cb8967220f79eee0d6f036f4ac324de8`, merge base `4ef23b9b357b33eca3eb6579e20842faab287f6d` (= origin/main at 2026-12-06T13:35Z).

## Mutation proof

Failing test first: the `tests/features.py` block under the marker `# R11-D17-lower-setpoint-max` imports the production `HeatPumpOptimizer._zone_setpoints`. At the merge base it reads `FAIL ... [(True, 0.0, 23.0, [...], [... 24.0, 24.0, 24.0]), (True, 0.0, 25.0, ..., [... 26.0]), (True, 1.0, 23.0, ...), (True, 1.0, 25.0, ...)]`, which is all four two-zone cells with the lower series at max + 1.0. At the head it reads `ok`.

`mutant_run.py --list --diff 4ef23b9b357b...HEAD` draws no `LINE_REVERT` on the changed line, because a 3-line statement became 1 line. It draws `CALL_DEL` and `CONST_SWAP` on `optimizer.py:3985`. All three, plus the fix's own revert by hand, ran as a spec:

`python3 tools/audit/seat/mutant_run.py --probe --diff 4ef23b9b357b...HEAD --spec <spec> --cmd "env PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude \"exec(open('<prelude>').read())\" '# R11-D17-lower-setpoint-max' '# D2-s2-81 (P3)'"`

`<prelude>` is written by `features_block.py --emit-prelude <prelude> '# R11-D17-lower-setpoint-max' '# D2-s2-81 (P3)'`. The spec has three mutants: `HAND_REVERT` restores `lower.append(round(float(self.config.min_temp + p_norm * (span + 1.0)), 1))`, `CONST_SWAP` writes `lower.append(upper[-2])` and `CALL_DEL` writes `pass`.

```
PROOF HAND_REVERT: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
PROOF CONST_SWAP: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
PROOF CALL_DEL: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
```

`HAND_REVERT` fails for the reason the fix states: lower max = max_temp + 1.0 in each two-zone cell, as at the base. The killing check is green under every kernel: `cloud-setup.sh --kernels python3 tools/audit/seat/features_block.py ...` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none`. The round note's `vacuous_probe.py --head HEAD --base 4ef23b9b357b` printed `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0`.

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
- Scope: `python3 tests/closure.py select --diff 4ef23b9b357b` printed `MODE: SCOPED -- 34 script(s) run, 6 scoped out`. Ran locally: `tests/structure.py` (pass after `--record`), `tests/guard_pins.py` (`ALL 444 GUARD PIN CHECKS PASSED`), `tests/finite_boundary.py` (`ALL 127 FINITE BOUNDARY CHECKS PASSED`) and `tests/env_drift.py --all` (above). The other scoped scripts are left to CI (round note: prepr scoped, CI is the authority).
- `tools/pr/ci_predict.py`: `no closures, fast, governance or instrument red predicted against 4ef23b9b357b`. The harness sits at depth one under `dev/audit/rounds/round11/` (`D12-survey-p3`), so `harness_headers.py`'s `round*/D*/*.py` glob reads it. It is added to that script's measured closure in `tests/closures.json`. A first try in `inert_reads` left it UNCLASSIFIED, because `_is_header_corpus` takes the file out of `dev/audit/`'s INERT prefix.
- Structure: `tests/structure.py` shows `class_excess_loc` and `module_excess_loc` each -1, re-recorded with `--record`; the reason is in commit 52c64602e8.
- Architecture score: `python3 tools/audit/archscore/score.py --diff 4ef23b9b357b` printed `Architecture score: dS +0.0000 NULL`.
- Test location: the roster names `tests/features_plan.py`. The cell grid sits in `tests/features.py` beside the existing `_zone_setpoints` pin (R9-F2.1 P3, which imports the same `_f21_*` symbols), so the closure was not widened.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
