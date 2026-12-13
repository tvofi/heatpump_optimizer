R11-OUTSIDE-DHW-EVIDENCE-P3: the actual-duty role read beyond `duty_ledger.dhw_evidence` (#4243, the outside report that led to #4258). This PR covers three carries. Carry 886c2ffb: the metered-heat duty dwell and the flow meter's run now read the role before the mode select. Carry fdea0996: on an install with `dhw_enabled` False, a heating pass no longer cuts a hot-water charge the pump runs itself. Carry f25536b5: dismissed, with the measurement pinned in the tree.

**Carry 2 (886c2ffb).** `heat_energy.observed_duty(mode_key, live, served)` now takes the role's reading (`PumpSignals.duty`, read by `pump_signals.read_duty`) first, as `duty_ledger.dhw_evidence` does. `space` and `dhw` name their duties. `idle` and `defrost` map to the new `heat_energy.NO_HEAT`, which the dwell counts as observed but weights into neither share. A window made only of no-heat segments is unobserved: `ModeDwell.shares` returns `None` when both shares are 0, so every consumer keeps its invariant that an observed attribution has a positive total. With no role reading, the rule is the base's. `HeatEnergyMeter.observe_cycle` passes the role's duty and `duty_since` to the dwell. `flow_meter.observe_water` passes the role's duty to `metered_run`, which now returns the unseen run only for `DHW`. For every input the base could produce (SPACE, DHW, None) that is the same result.

**Carry 0 (fdea0996).** The new predicate `pump_signals.own_charge(reader, dhw_enabled)` is true when `dhw_enabled` is False and the role reads `dhw`. It reads the role only when `dhw_enabled` is False. `pump_arbiter._disinfecting` already turns a space-only step into Heating + DHW under a held disinfection; it now does the same while that predicate holds. The pass then writes what a held disinfection writes: Heating + DHW where the select offers it, and the configured hot-water set-point. It never writes Heating or the lowered DHW gate, either of which ends the charge. Both of the base's cutting routes are covered: the Heating write on a select that offers it, and the DHW-gate write on a select that offers only Heating + DHW. Because `desired` and `_mode_for` both go through `_disinfecting`, the switch-on lead write (`_lead_mode`) is covered as well. A params object that does not state `dhw_enabled` is treated as planning hot water, so the base's write stands. Alternatives that lost: (a) a new branch in `desired` writing no mode and no gate raised `desired`'s cyclomatic complexity from 13 to 16, crossing `functions_cc_over_15`, and needed its own frost exemption; (b) serving the step as `idle` would also have written the space gate, stopping space heat the plan asked for.

**Carry 1 (f25536b5): dismissed, measured.** The question was whether a bound without a configured minimum exists for the standby raise of `draw_range.meter_on_kw`. None exists in the draw window:
- `update_floor` never sets `floor_kw` at a minimum of 0, because `floor_evidence` keeps only asks within `AGREE_TOLERANCE` of `floor_in_force_kw`, which is 0.
- The window's other learned low end, `DrawRange.observed()`, reads only `_evidence`, which drops every sample at or below `IDLE_MARGIN` times the learned idle. So in the carried cell, where a pump's own 2.0 kW run is learned as idle, that low end is either absent or above the raise. A cap at it gives a 2.5 kW threshold, which loses the 2.0 kW run.
- Null control for the probe: at a 0.8 kW minimum the floor learner does learn 1.0 kW, so the probe detects a bound wherever the learner can form one.

The new check "carry f25536b5, minimum unset has no learned bound" in `tests/features_actuation.py` pins all three points. The cell's behaviour stays as the existing null control ("null control, minimum unset") measures it.

## Head

The repair head `4bad0506bb37de9f2ee70bb4c4ecad6b4fa2159e` (`handoff/r11-outside-dhw-evidence-p3-4281-d12`) adds two tests-only commits to the PR head `6d93d2af7989a9ae911011d0378ab58e7eca9c68`, which the REST pulls API read as the live head at 18:40 UTC 2026-12-13. They answer the first review's block (`Fix review: blocked 6d93d2af... class-open: axis d12 unenumerated`) with no production change. `git merge-tree --write-tree origin/main HEAD` is clean, so main was not re-merged.

`6d93d2af7989a9ae911011d0378ab58e7eca9c68` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4281.md`. The authored code head is `9ae804603ed569a1978ec4021c7cc0502cb2083a`.

`50827966d9c05fecf5de6d77f0429340068a585b` merges origin/main `2757ee47d5` into the authored code head `9ae804603ed569a1978ec4021c7cc0502cb2083a` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

9ae804603ed569a1978ec4021c7cc0502cb2083a, cut from e5dc864180498dc38d105172055287418fed6427 (origin/main at the run).

## Mutation proof

`mutant_run.py --probe --diff e5dc864180...HEAD --cmd 'python3 tests/features_inputs.py'`, one `--mutant` per line:

    PROOF custom_components/heatpump_optimizer/flow_meter.py:73 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/flow_meter.py:361 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/heat_energy.py:214 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/heat_energy.py:216 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/heat_energy.py:507 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit

Each kill is for the reason the fix states:
- flow_meter.py:73 LINE_REVERT reads `NO_HEAT` as the unseen run, so the idle/defrost rows of the flow-meter check fail.
- flow_meter.py:361 LINE_REVERT drops the role, so the dhw row fails.
- heat_energy.py:214 LINE_REVERT weights `NO_HEAT` as hot water, so the idle-then-space row fails.
- heat_energy.py:216 LINE_REVERT returns (0, 0) for an all-idle hour, so the row expecting it unobserved fails.
- heat_energy.py:507 LINE_REVERT drops the role from `observe_cycle`, so the observe_cycle check fails.

`mutant_run.py --diff e5dc864180...HEAD --cmd 'python3 tests/features_inputs.py' --report-only` drew every operator on the added lines (the `--list` set: GUARD_OFF, RETURN_DEL, CMP_BOUND, CONST_SWAP, CALL_DEL, STMT_DEL on flow_meter.py, heat_energy.py, pump_arbiter.py and pump_signals.py). At 12bfebd592 that run's only unkilled mutants were two in the inlined `_floor_on_c` (pump_arbiter.py:898 RETURN_DEL and pump_arbiter.py:897 STMT_DEL), which `tests/features_inputs.py` did not then reach. The base's `_or_hold` line had the same gap under `tests/features_surface.py`: the hand mutant `floor_on_c_hold_always` stays green there. The head adds the check "the modulation floor's set-point is modulation_floor_flow_c's where it names one". With `--cmd 'python3 tests/features_inputs.py'`, `mutant_run.py --spec` (three hand mutants of that return line: return deleted, the hold always, the floor always) printed its null control green and then `KILLED floor_on_c_return_del`, `KILLED floor_on_c_hold_always` and `KILLED floor_on_c_floor_always`.

The own-charge rule's added lines draw four mutants, none of which the `--report-only` run left alive: pump_arbiter.py:1338 CONST_SWAP (the `dhw_enabled` default True to False, which engages on params that do not say), pump_arbiter.py:1337 STMT_DEL, pump_signals.py:416 RETURN_DEL, and pump_signals.py:416 CONST_SWAP (the role read's `[0]` to `[1]`). The hand mutant `(inp.disinfecting or own_charge(...))` to `inp.disinfecting` is the base's line. With it, the fdea0996 check FAILs (Null control).

## Null control

The new checks are run against the base production tree (`git checkout e5dc864180 -- custom_components` in a scratch worktree, with the head's `tests/features_inputs.py`). There, `carry 886c2ffb (#4243): the flow meter's run reads the actual-duty role` and `carry fdea0996 (#4243): with dhw_enabled False ...` are both FAIL, and the dwell check raises `TypeError: HeatEnergyMeter.observe_mode() takes 5 positional arguments but 7 were given`. At the repair head the script prints `ALL 104 FEATURE CHECKS (inputs) PASSED`.

Each check carries its own null rows, which read the base's result at the head:
- fdea0996: hot water planned; the role reading idle or defrost; the role unmapped; params that do not say; a hot-water pass. Each writes the row the base writes.
- 886c2ffb: a select that reads back, with no role, splits 30/30 min exactly as at the base. A select not read live is unobserved. `observed_duty` with no role reading equals the base rule on all 6 (key x live) cells. In the flow-meter check, a heating reading and no reading both give the base's metered run.
- f25536b5: the 0.8 kW-minimum arm learns a floor.

D12 matrix (designer.md step 5), one row per reachable cell; each is a row of the check named:

| carry | axis cells | behaviour at the head | null / base |
|---|---|---|---|
| fdea0996 | dhw_enabled False x role `dhw` x select {Heating / DHW / Heating + DHW, Heating + DHW only, Heating / DHW (no Heating + DHW)} | the held-disinfection row on each select: Heating + DHW plus the configured set-point, or no mode where Heating + DHW is not offered | base: Heating; Heating + DHW plus the lowered gate |
| fdea0996 | dhw_enabled False x role {heating, idle, defrost, unmapped} | the base row | identical |
| fdea0996 | dhw_enabled True, or params silent, x role `dhw` | the base row; the role is never read when hot water is planned (reads == 0) | identical |
| fdea0996 | frost hold x own charge | the held-disinfection frost row | base: Heating |
| fdea0996 | hot-water pass x own charge | DHW only, unchanged | identical |
| fdea0996 | cooling select (Cooling read, Heating / Cooling / DHW / Heating + DHW offered) x own charge | (None, None, None): `desired` returns before `_disinfecting` | null and base: (None, None, None) |
| fdea0996 | no mode select (only a hot-water set-point entity) x own charge | (None, 48.0, None), the held-disinfection row | null and base: (None, 30.0, None), the lowered gate |
| fdea0996 | flow-unit space set-point (`space_setpoint_unit: flow`) x own charge | (Heating + DHW, 48.0, 55.0), the held-disinfection row | null and base: (Heating, 48.0, 55.0) |
| fdea0996 | the switch-on lead write (`_lead_mode` -> `_mode_for`), Tuya select, heating step, x own charge | writes Heating + DHW | null (role heating; hot water planned) and base: Heating |
| 886c2ffb | role {dhw, space, idle, defrost, none} x select {owned Heating live, read-back DHW then Heating, not live} | role decides; idle/defrost weigh neither share; all-idle is unobserved | no role: the base split |
| 886c2ffb | flow meter: role {dhw, space, idle, defrost, none} x live Heating select, space-side meter | dhw: unseen run; idle/defrost: the unknown-duty run | space or none: the base metered run |
| 886c2ffb | dhw_enabled False x role `dhw` (dwell) | the hour is attributed to hot water: the dwell is a measurement, not gated on `dhw_enabled` | without a role, unchanged |
| f25536b5 | the 9 `pump_duty_mode x space_setpoint_unit` cells x gate state at minimum 0 | unchanged (dismissed) | existing null control check |

The buffer, secondary-heat, mixing-valve, emitter, zone and other optional-sensor axes are residue by category: neither rule reads a key of those axes. The predicate's inputs are `dhw_enabled` and the role reading; the dwell's are the role reading and the mode select. The goldens configure no duty entity, so `GOLDEN_MODE=drift` against the merge base is the byte-identity control (Figures).

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` at the repair head: `ALL 104 FEATURE CHECKS (inputs) PASSED` (102 at 6d93d2af plus the two D12 checks below). With the base's `custom_components/` and the head's test file: the fdea0996 and flow-meter 886c2ffb checks FAIL, then a TypeError at the dwell check.
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` at 84e492563b (its test and production lines are unchanged since): `ALL 205 FEATURE CHECKS (ACTUATION SEAM) PASSED`, including "carry f25536b5, minimum unset has no learned bound".
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py` at 22662795fc: `ALL 688 FEATURE CHECKS (surface) PASSED`.
- The carry f25536b5 probe (scratch, sha1 f0113e4fc0141375d0c77529964f9b42144ebffb, the same arithmetic as the in-tree check), run on draw_range at the head:
  - `min=0.0 idle=2.0 draws=0.8..4.2 candidate(window-low cap)=2.500 cand-2.0kW-run=False floor_kw=None observed_low=2.655 threshold=0.100 2.0kW-run=True`
  - `min=0.0 idle=2.0 draws=0.8..3.0 ... floor_kw=None observed_low=None threshold=0.100`
  - null: `min=0.8 idle=0.4 ... floor_kw=1.0 threshold=0.500 0.4kW-standby-run=False`
- `python3 tests/structure.py` at the repair head: `STRUCTURE RATCHET PASSED` against the budgets recorded at e5dc86418049; the repair adds no production line. At 12bfebd592 it read `functions_cc_over_15 25 <= 25`; `module_excess_loc` 21577 against a budget of 21581, -4, re-recorded in 12bfebd592 with the reason in its commit message. Without the payment, at 22662795fc, it read `FAIL functions_cc_over_15 26 > 25 (+1)` and `FAIL module_excess_loc 21590 > 21581 (+9)` (the first arbiter shape). The fix was re-shaped, not the budget raised.
- `python3 tools/audit/archscore/score.py --diff e5dc864180`: `Architecture score: dS +0.0000 NULL`.
- Scope: `python3 tests/closure.py select --diff e5dc864180` printed `MODE: SCOPED -- 35 script(s) run, 6 scoped out`. Run locally: features_inputs, features_actuation, features_plan (unchanged against the base at the head; `ALL 307 FEATURE CHECKS (PLAN SEAM) PASSED` while it held the checks), features_surface, structure, and `GOLDEN_MODE=drift python3 tests/golden.py` (`NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`: 36 byte-identical and 20 may-drift fixtures that did not move; `NO STALE FIXTURE`). The rest is left to CI (tests/README.md, "The scoped gate").

## D12 repair (review of 6d93d2af)

The block named four reachable rows no check drove. Each is now a row of a check in `tests/features_inputs.py`, with its null row (dhw_enabled True: hot water planned). `_ep_row` gained `mode_entity`, `sel_state` and `flow` and returns the space set-point as well; the existing fdea0996 check's rows are unchanged, since none configures a space set-point.

| row | check | mutant (pump_arbiter.py, hand-applied to the repair head) | result |
|---|---|---|---|
| a. no mode select x own charge | `carry fdea0996 D12 rows` | M17 `desired`'s `duty = _disinfecting(inp, duty)` to `duty = duty`; M19 `_disinfecting`'s `inp.disinfecting or own_charge(...)` to `inp.disinfecting or False and own_charge(...)` | M17 FAILs the D12 rows check and the original fdea0996 check; M19 FAILs both and the lead-write check |
| b. flow-unit space set-point x own charge | `carry fdea0996 D12 rows` | M17, M19 as above | killed, as above |
| c. cooling select x own charge | `carry fdea0996 D12 rows`, driven through `desired` | M18 `desired`'s `if cooling_mode(inp):` to `if False:` | FAILs the D12 rows check |
| d. the switch-on lead write x own charge | `carry fdea0996 D12 row: the switch-on lead write`, driven through `_lead_mode` on the `plants._PaCoord` coordinator | M16 (the reviewer's) `_mode_for`'s `_disinfecting(inp, duty)` to `duty` | FAILs the lead-write check (`1 of 104 FEATURE CHECKS (inputs) FAILED`); it left 102 of 102 green at 6d93d2af |

Each mutant's run was `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`; the unchanged repair head prints `ALL 104 FEATURE CHECKS (inputs) PASSED`.

Null control at the merge base: the repair head's `tests/features_inputs.py` run against `2757ee47d5`'s production tree prints the D12 rows as no mode select own (None, 30.0, None), null (None, 30.0, None); flow unit own (Heating, 48.0, 55.0), null (Heating, 48.0, 55.0); cooling all (None, None, None); lead write own ['Heating'], null ['Heating']. Each null row equals the repair head's, and each own-charge row except cooling differs, so the checks read the fix and not the fixture.

The repair also splits three comment sentences that `tests/doc_claims.py`'s comment ratchet refused: two this PR already carried (`tests/features_actuation.py`'s f25536b5 probe docstring and the fdea0996 comment) and the new rows' comment. After the split it prints `ALL 473 checks PASSED`.

Gates at the repair head: `python3 tests/closure.py select --diff 6d93d2af7989a9ae911011d0378ab58e7eca9c68` printed `MODE: SCOPED -- 3 script(s) run, 38 scoped out` (doc_claims, entities, features_inputs). Each was run (entities: `ALL 3084 ENTITY CHECKS PASSED`; doc_claims: `ALL 473 checks PASSED`), plus features_actuation (`ALL 205 FEATURE CHECKS (ACTUATION SEAM) PASSED`) and features_surface (`ALL 688 FEATURE CHECKS (surface) PASSED`). Against the merge base the selection is `MODE: SCOPED -- 35 script(s) run, 6 scoped out`; the other 30 scripts it names are outside the repair's closure and are left to CI. `python3 tests/env_drift.py --all`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE`. `python3 tests/closure.py no-copies`: no test file defines a production symbol. `closure.py check` needs recorded runs (`--in-dir`, the post-merge gate's step) and was not run; `tests/closures.json` does not move, since the two new imports (`plants`, `entry_config`) are already in features_inputs.py's recorded closure. `merge_train.py classify <repair head> --pr 4281`: `WAIT ... pending: gate red: none` (nothing INTRODUCED). `vacuous_probe.py`: `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0`. `python3 tests/mutation_table.py --pin-killed --base origin/main` found `8 new unpinned site(s)` (the 8 under `## Unpinned sites`, all on lines this PR changed before the repair) and was stopped unfinished after 6 of its 32 driver baselines, so it pinned nothing; those sites stay with mutation-autofix as listed.

## Red checks

- tests / mutation: `ci_predict.py` predicted red at the first prepr run. Five `tests/mutation_ledger/killed_by/` pins named lines this branch edits (flow_meter.py `metered_run` RETURN_DEL 4f66f72f, heat_energy.py `ModeDwell.shares` RETURN_DEL fc1deca8, pump_arbiter.py `_disinfecting` BOOLOP and RETURN_DEL 3e6a7d9f, `_or_hold` RETURN_DEL c0db090d). They were deleted by hand, as `ci_predict.py` prescribes, and mutation-autofix pins the edited lines afresh. The cheaper detector exists and ran: `tools/pr/ci_predict.py` in prepr, about 34 s per run, before any push. No further countermeasure is owed.

## Unpinned sites

Each was killed by `tests/features_inputs.py`: `mutant_run.py --diff --report-only` above, and `--spec` runs printing `KILLED own_charge_boolop`, `KILLED shares_cmp_bound` and `KILLED floor_on_c_return_del`.

- custom_components/heatpump_optimizer/flow_meter.py:73 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/heat_energy.py:214 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/heat_energy.py:216 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/heat_energy.py:216 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/heat_energy.py:235 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pump_arbiter.py:898 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pump_signals.py:416 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pump_signals.py:416 RETURN_DEL: pinned by mutation-autofix

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

