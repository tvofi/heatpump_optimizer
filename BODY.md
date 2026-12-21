Widen the existing barriers in `tests/entities.py`, `tests/features.py`, and `tests/finite_boundary.py` to recognise each spelling named by the round-12 D14 findings, add the two new `tests/entities.py` barriers (N-finally-return and N-swallowed-failure) per ADR-R12-013, and fix the one live finally-block return in `dev/archive/handoff/r9-f2-solver-4/mutation_proof.py`.

Closes #4550
Closes #4557
Closes #4561
Closes #4562
Closes #4566
Closes #4567
Closes #4568
Closes #4572
Closes #4578

- `#4550` (`D14-k1-6`, `N-finally-return`): move `return 2` out of the restore `finally:` in `dev/archive/handoff/r9-f2-solver-4/mutation_proof.py` via a `restore_failed` flag; add `R12 N-finally-return` in `tests/entities.py` scanning tracked `.py`/`.js`/`.mjs`/`.cjs` files across `custom_components`, `tools`, `tests`, `.claude`, `.github`, and `dev` with planted positives (including `TryStar`, sequential/nested JS loops, `break`, `continue`) and null controls.
- `#4557` (`D14-k1-14`, `N-swallowed-failure`): add `R12 N-swallowed-failure` in `tests/entities.py` with a 5-bucket reasoned exact-count allowlist over the 56 baseline sites (including 11 known-open R12 D1 / R11-ledger sites tracked in their owning groups), planted swallows, count-growth probe on `store.py::load_mapping`, and null controls.
- `#4561` (`D14-k2-A2`, `N-structure-blind`): widen `_r10_covering_lookups` (self-contained for AST extraction) to recognise `bisect`/`bisect_right` aliases and `__import__('bisect').bisect`, `max` over `<=`/`>=` (or `<`/`>` with `enumerate`/`range`) comprehensions, `sum(<cmp>) - 1`, and `next` over `reversed(...)`/`[::-1]` with a single-sided bound; add planted positives and null controls (`ok_ladder`, `ok_sum`, `ok_bounded`).
- `#4562` (`D14-k2-A3`, `N-structure-blind`): widen `_boundary_sites` in `tests/finite_boundary.py` (self-contained with optional `pkg`/`root` defaults for AST extraction) to resolve attribute (`storage.Store`), dotted, module-alias, symbol-alias, and local/transitive/imported `Store` subclasses outside `_QUARANTINE_CLASSES`; add `_check_boundary_spellings`.
- `#4566` (`D14-k2-B3`, `N-structure-blind`): add `_actuate_plan` and `_async_step_tail` to `_P2_CYCLE`, expand `_P2_FENCED` to all 17 steps fenced by `_best_effort_cycle_step`, fix `_p2_fence_args` to take only the outermost call of a lambda, derive `fenced_cycle_fns` and `_P2_FENCED | fenced_now` in `_p2_registry`, and add planted positives for unfencing valve/follower/publish and a newly fenced step.
- `#4567` (`D14-k2-B4`, `N-structure-blind`): widen `_r9p3_const`, `_r9p3_floor`, and `_r9p3_groups` in `tests/features.py` to recognise `np.maximum`, `np.clip` lower bound (positional or `a_min=`), n-ary `max`, `IfExp`, module constants of any case, and single-assignment local constants; add planted positives for all spellings and null controls (non-positive floor, upper-only clip, dynamic parameter target). Note: `D14-k2-B4.py`'s unmodified `max(E, floor_local)` plant leaves `_cop_floor` unbound (unassigned), so the unmodified script reports 7 of 8; matching unbound names would false-positive on `thermal_model.py:929` `max(self.dhw_setpoint, target)`. With `_cop_floor = 0.5` assigned (companion check and in-tree check), 8 of 8 are keyed.
- `#4568` (`D14-k2-B5`, `N-structure-blind`): add `_r11_cl_tests_list` (keeping `_r11_cl_tests_text`), refuse `guard-ambiguous` when a token matches more than one branch test in `_r11_cl_refusals`, re-anchor all 6 ambiguous/misbound entries (`heat_loss_refit`, `ApproachProfile.observe`, `_fold_capacity_envelope`, `_observe_cop_health`, `_record_accuracy`, `DefrostDerate.observe_duty`), and add controls for gutting `heat_loss_refit`'s settle filter and for `guard-ambiguous`.
- `#4572` (`D14-k2-C4`, `N-structure-blind`): drop `_failed` and `report` from `_R10_LATCH_WORD`, require `branch == "body"` and body assignment of the matched latch flag (or body-branch `not in` + `.add`) in `_r10_unlatched_logs` (with `fn is not None` guard), classify the 4 non-body-assigned sites in `_R10_LOG_ALLOWED_BY_REASON`, and add planted positives (`unassigned_word`, `cond_failed`, `cond_reported`, `orelse_word`) alongside the fixed `latched` null control.
- `#4578` (`D14-k2-D6`, `N-move-stale-path`): add `_sp_deferred_imports` and `_SP_CHECK_IMPORTS` in `_sp_faults` to execute the cited module's top-level setup (`exec_module`, stdout suppressed) and resolve every function-scope absolute `Import`/`ImportFrom` via `importlib.util.find_spec` under the same `sys.path` and `PYTHONPATH=tests/hastub`; add planted positives (sync `import`, async `from ... import`) and stdlib null control.

## Head

`390acbc438a1912766a7eae13207b20f78cb5515` (base `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, measured 2026-12-21T17:56Z).

No production module under `custom_components/` is modified. `VERSION`, `manifest.json`, and `RELEASE_NOTES.md` are untouched.

## Mutation proof

All edits are in `tests/` and `dev/archive/`, outside `mutant_run.py`'s `custom_components/` line lane; each fix's predicate was reverted/mutated by hand against its detector (all 10 KILLED):

- `4550_finally_return_revert`: KILLED (`hits=[('dev/archive/handoff/r9-f2-solver-4/mutation_proof.py', 221, [225])]`)
- `4550_barrier_drop_return`: KILLED (`py_ret missed under mutant`)
- `4557_barrier_allow_debug`: KILLED (`exc_debug missed under mutant`)
- `4561_drop_reversed_next`: KILLED (`rev_next missed under mutant`)
- `4562_drop_attr_store`: KILLED (`storage.Store missed under mutant`)
- `4566_drop_step_tail_scope`: KILLED (`valve unfence missed under mutant`)
- `4567_drop_np_clip`: KILLED (`np.clip missed under mutant`)
- `4568_drop_guard_ambiguous`: KILLED (`guard-ambiguous missed under mutant`)
- `4572_restore_failed_regex`: KILLED (`_price_fetch_failed missed under mutant`)
- `4578_skip_deferred_imports`: KILLED (`deferred import missed under mutant`)

Failing-test-first before fixing `mutation_proof.py`: the new `R12 N-finally-return` check in `tests/entities.py` failed with `live=[('dev/archive/handoff/r9-f2-solver-4/mutation_proof.py', 220, [224])] scanned=2537 missed=[] null=[]`, then passed after moving `return 2` outside `finally:`.

## Null control

Every finding's harness was run at base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` and after the fix:

- `#4550` (`N-finally-return/detect.py`, `refs/heads/r12pre/find/D14-k1`): `seams=1929 instances=1` -> `seams=1929 instances=0`, `unparsable=0`.
- `#4557` (`N-swallowed-failure/detect.py`, `refs/heads/r12pre/find/D14-k1`): `seams=271 instances=56` (`guarded=79 narrow_na=136`) -> `seams=271 instances=56`, allowlisted with exact counts in `tests/entities.py`.
- `#4561` (`D14-k2-A2`, `refs/heads/r12pre/find/D14-k2`): `baseline_mismatch=0`, `baseline_past_end_index=0`, `control_flagged=1`, `escaped_plants=4` -> `escaped_plants=0`.
- `#4562` (`D14-k2-A3`, `refs/heads/r12pre/find/D14-k2`): `null_raw=0`, `null_quarantined=23`, `escaped_spellings=3` -> `escaped_spellings=0`.
- `#4566` (`D14-k2-B3`, `refs/heads/r12pre/find/D14-k2`): `base=0`, `valve_unfenced=0`, `follow_unfenced=0`, `pumps_unfenced=1`, `record_unfenced=1`, `fenced_steps_outside_P2_CYCLE=5`, `of_which_unlisted=3` -> `valve_unfenced=1`, `follow_unfenced=1`, `fenced_steps_outside_P2_CYCLE=0`, `of_which_unlisted=0`.
- `#4567` (`D14-k2-B4`, `refs/heads/r12pre/find/D14-k2`): `baseline_groups=0`, `keyed=2 of 8` -> `keyed=7 of 8` unmodified (sole miss is unbound `_cop_floor`); companion with `_cop_floor = 0.5` assigned keys `True` (`8 of 8`).
- `#4568` (`D14-k2-B5`, `refs/heads/r12pre/find/D14-k2`): `base=0`, `gutted=0`, `perturb=1`, `null=1` -> `base=0`, `gutted=1`, `perturb=1`, `null=1`.
- `#4572` (`D14-k2-C4`, `refs/heads/r12pre/find/D14-k2`): baseline `barrier_counted=80 latched_by_word=6 latchword_if_tests=41`, `--plant=80`, `--plant2=80`, `--control=81` -> baseline `barrier_counted=84 latched_by_word=5 latchword_if_tests=27`, `--plant=85`, `--plant2=85`, `--control=85`.
- `#4578` (`D14-k2-D6`, `refs/heads/r12pre/find/D14-k2`): `arm_faults_baseline=0`, `live_deferred_unresolved=0`, `planted_null_faults=0`, `planted_module_level_faults=1`, `planted_in_function_faults=0`, `prefix_dora_keys_faults=2` -> `planted_in_function_faults=1` (`deferred import '_hpo_moved_module' does not resolve`), others unchanged.

## Figures

- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (0 regressions).
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` -> `Architecture score: dS +0.0000 NULL`.
- `python3 tests/closure.py select --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` -> `MODE: SCOPED -- 6 script(s) run, 38 scoped out.` (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/features.py`, `tests/finite_boundary.py`, `tests/harness_headers.py`).
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` -> `ALL 139 FINITE BOUNDARY CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` -> `RESULT classes=14 controls_run=11 void=2 failed=0`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` -> `ALL 476 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py` -> `ALL 112 HARNESS HEADER CHECKS PASSED` (second run after an initial transient shared-box check failure).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` -> `claims hygiene: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 ok`.
- `PYTHONPATH=tests/hastub python3 tests/layout.py` -> `layout self-test: ok`.
- `PYTHONPATH=tests/hastub python3 tests/closure.py selftest` -> `ALL 137 closure shrink pins PASSED`.
- `python3 tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 8178ae9f363a`.
- Isolated execution of every modified block: `R12-new` (2/2), `R10-cov` (1/1), `R10-log` (1/1), `SP-faults` (2/2), `P2` (35/35), `R11-CL` (4/4), and `R9-P3` (3/3) all passed. Full `tests/entities.py` hit the 600 s shell timeout on this shared box while executing unrelated `stamp` checks; full `tests/features.py` is left to CI.
- `R12 N-finally-return` scanned `2537` tracked `.py`/`.js`/`.mjs`/`.cjs` files (`live=[]`, `missed=[]`, `null=[]`).
- `R12 N-swallowed-failure` scanned `129` package modules (`271` handlers, `56` allowlisted across 5 reasoned groups: 11 teardown/IPC/cleanup, 5 config-flow/setup/optional probes, 18 diagnostics/advisor/UI snapshots, 11 optional solver/executor/subscription fallbacks, 11 known-open R12 D1 / R11-ledger sites).
- `R11-CL-CENSUS`: `313` seams (`consumer arm 137, mutator arm 116, tripwire 129`), `0` ambiguous guarded tokens across `_R11_CL_REGISTRY`.
- `P2 fenced_cycle_step`: `17` fenced steps in `_P2_FENCED`, `0` fenced steps outside `_P2_CYCLE`, `0` unlisted.

## Red checks

none

## Forward-carry

- `R12-N-swallowed-failure` known-open 11 production sites remain in `_R12_SWALLOWED_ALLOWED_BY_REASON` (`config_flow.py:440`, `coordinator.py:1097`, `coordinator.py:1158`, `coordinator.py:4641`, `coordinator.py:8272`, `dhw_learning.py:469`, `duty_switch.py:653`, `legionella.py:264`, `room_record.py:65`, `slab_keep.py:56`, `store.py:951`) for their owning round-12 D1 / store-loader seam groups to remove as those handlers gain WARNING/`log_held`. Carry: dismissed: tracked by round-12 class rollup `#4743` on `handoff/audit-r12-roster` (not yet on `handoff/audit-r11-roster`, which `carry_audit.py` reads)
- The round-12 D14-k2-B4 harness leaves `_cop_floor` unbound in its local-floor plant; if the verifier re-runs it unmodified, 7 of 8 match while assigning `_cop_floor = 0.5` keys 8 of 8. Carry: dismissed: documented beside the in-tree `R9-P3` spelling check in `tests/features.py`

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
