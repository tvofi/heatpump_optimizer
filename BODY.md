The space circulation pump rule and the power-guard floor hold compared the house against the configured minimum while a holiday or away setback was delivered, so on a night planned down to the setback the pump stayed on and the power guard released (the #4339 merge verdict's carry, roster group R11-SETBACK-RUNTIME-RAILS). Both rails now read `away.delivered_floor_c` through the coordinator's `_delivered_floor`: the configured minimum, lowered only by an away setback (`away._setback_fields`, the comfort half of `solve_bands`, now shared) or a holiday date's saved target (`OptimizationConfig.holiday_setback`, which `get_temp_bounds` now reads), never below the mold guard's floor at the outdoor reading, and never above the configured minimum. With no setback, or an unknown outdoor reading, the rails read the configured minimum exactly as before. The two rails' duplicated zone list is `pump_schedule.zone_temps`. Efficiency only: the rails switch the pump off and let suppression hold only where the plan itself delivers a lower floor.

Alternatives considered: `get_temp_bounds(hour, now)[0]` directly (refused: its night floor is the minimum less 0.5, which moves both rails on every night with no setback, breaking the null control); `solve_bands` with the economy and open-window widening (refused: widening is not a setback, and it would move the rails with no setback in force); the mold and outdoor handling inside the coordinator (refused: it raised `coord_footprint` by one logic statement, archscore inadmissible; it now sits in the pure `away` helper with the mold series passed in).

D12 matrix (axes the change reaches: zones, the mold guard, holiday calendar, away; the space-pump rail needs `space_circulation_pump_entity`, the power guard a tariff or fuse, both unchanged when absent), each row driven by `tests/guard_pins.py`'s `_srr_rails` at 06:00, configured floor 19.0, setback 15.0, idle plan:

| setback | zones | mold floor | outdoor | floor hold, pump |
|---|---|---|---|---|
| none | 1, 2 | off, 17.0, 18.5 | 5.0, unknown | hold, on (unchanged, baseline-identical) |
| holiday, away | 1, 2 | off | 5.0 | no hold, off |
| holiday, away | 1, 2 | 18.5 | 5.0 | hold, on (mold floor above the 18.0 room) |
| holiday, away | 1, 2 | 17.0 | 5.0 | no hold, off |
| holiday, away | 1, 2 | off | unknown | hold, on (nothing lowered) |
| holiday, away | 1, 2 | 20.0 (room 19.5) | 5.0 | no hold, off (capped at 19.0) |

## Head

Code head `246fafe542c00b20267b5301a518a817db0fd7d7` on base `ac252be60bbf5ae0a342182c40417cc9d6b6d3dd` (origin/main at the time of measuring, `2026-12-18T22:08Z`). Repairs: none (new pull request).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff ac252be60bbf...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:4617 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'`:

    PROOF custom_components/heatpump_optimizer/coordinator.py:4617 LINE_REVERT: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit

The same probe on the pump rail's zone-list line:

    PROOF custom_components/heatpump_optimizer/coordinator.py:4616 LINE_REVERT: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit

Hand mutants (one edit each, applied to a `git archive HEAD` copy, `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`), nine of nine KILLED:
- `_guard_floor_hold`'s `floor = self._delivered_floor(...)` reverted to `float(ctx._opt_config.min_temp)`: srr-holiday, srr-away, srr-mold-holiday, srr-mold-away FAIL.
- `delivered_floor_c`'s unknown-outdoor return disabled: srr-mold-holiday, srr-mold-away FAIL.
- holiday `floor = min(floor, setback)` deleted: srr-holiday, srr-mold-holiday FAIL.
- mold `floor = max(...)` deleted: srr-mold-holiday, srr-mold-away FAIL.
- the cap `min(floor, opt_config.min_temp)` reverted to `floor`: srr-mold-holiday, srr-mold-away FAIL.
- `bands = _setback_fields(opt_config, None)` (away state ignored): srr-away, srr-mold-away FAIL.
- `holiday_dates=holidays` dropped from the replace: srr-holiday, srr-mold-holiday FAIL.
- `holiday_setback`'s non-holiday-date return disabled: srr-holiday, srr-away FAIL (their null-control arm).
- `zone_temps`' two-zone branch disabled: all four srr pins FAIL.

## Null control

At the base, the four new pins fail (`git stash` of `custom_components/`, `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `4 of 606 GUARD PIN CHECKS FAILED`, the four srr pins), and pass at the head (`ALL 606 GUARD PIN CHECKS PASSED`). The no-setback arm: the 10 matrix rows with no setback print identical verdicts at the base and at the head (a 30-row driver over `_srr_rails`, base and head outputs `diff`ed: every differing row has a setback). `GOLDEN_MODE=drift` over the scoped gate: no fixture moves (installs without a holiday calendar or away state read the configured minimum, byte-identical).

## Figures

- `python3 tools/audit/archscore/score.py --diff ac252be60bbf`: `Architecture score: dS +0.0023 IMPROVES`, `coord_footprint 2520 -> 2516`.
- `python3 tests/structure.py`: every row within budget; `class_excess_loc`, `max_class_loc` and `module_excess_loc` re-recorded lower (the commits say why).
- `python3 tests/comment_ratchet.py --base origin/main`: long units 2255 -> 2255, OK.
- Scoped gate `python3 tests/closure.py select --diff ac252be60bbf`: `MODE: SCOPED -- 38 script(s) run, 5 scoped out`; 36 run locally with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift`, all rc 0 (`tests/typing_ruler.py` re-run at the head after the typing fix: rc 0); `tests/arch_score.py` and `tests/arch_score_head.py` left to CI (the first ran past 16 minutes in its calibration here).

## Red checks

- `tests / mutation`: predicted red at the head on the diff's unpinned sites, each listed under `## Unpinned sites` and answered by `mutation-autofix`'s pin. Cheaper detector: none; the local `mutation_table.py --pin-killed` is the same detector at a higher cost (its first mutant ran past 37 minutes here).

## Unpinned sites

- `custom_components/heatpump_optimizer/away.py:431 LINE_REVERT` (`solve_bands`' DHW guard restored to its base walrus form): SURVIVED `mutant_run.py --probe` under `tests/guard_pins.py`. Equivalent: the base text binds `target`, which no statement after the comfort fields' move to `_setback_fields` reads, so the reverted line behaves identically. Disposition: equivalent mutant, no check can kill it.
The diff's other drawn sites, each pinned by `mutation-autofix` (ci-autofix.md); the hand mutants under `## Mutation proof` show `tests/guard_pins.py` kills each line the fix adds:

- `custom_components/heatpump_optimizer/away.py:40 GUARD_OFF`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/away.py:380 GUARD_OFF`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/away.py:384 CLAMP_DROP`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/away.py:385 CLAMP_DROP`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/away.py:401 GUARD_OFF`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/away.py:407 GUARD_OFF`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/away.py:408 CLAMP_DROP`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/away.py:409 GUARD_OFF`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/away.py:410 CLAMP_DROP`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/away.py:411 CLAMP_DROP`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/away.py:411 RETURN_DEL`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/away.py:431 BOOLOP`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/away.py:431 GUARD_OFF`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/coordinator.py:8612 CMP_BOUND`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/coordinator.py:8612 RETURN_DEL`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/optimizer.py:3086 CMP_BOUND*2`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/optimizer.py:3087 CLAMP_DROP`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/optimizer.py:3087 RETURN_DEL`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/optimizer.py:3091 GUARD_OFF`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/optimizer.py:3094 CMP_BOUND*2`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/optimizer.py:3094 RETURN_DEL`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/pump_schedule.py:85 GUARD_OFF`: pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/pump_schedule.py:87 RETURN_DEL`: pinned by `mutation-autofix`.

## Forward-carry

none

## Friction

- dev/governance/roles/fixer.md: cost: the coordinator's pre-handoff `python3 tests/mutation_table.py --pin-killed --base origin/main` drove 35 drivers per mutant here; its first of 25 mutants had not finished after 37 minutes on a 4-core container, so it was stopped by PID and the pinning left to `mutation-autofix`, which fixer.md step 2 names as its owner. The stale `killed_by` rows it refused on (13, sites this refactor removed) were deleted in this diff. Carry: dismissed: the brief's instruction and fixer.md step 2 already route pinning to the autofix lane.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
