# R12-LEDGERED-SURVIVORS-P3 Receipt

bus-nonce: b10754ce

- **Job ID:** `r12-post1500-w3-fix-survivors-p3-and-test-gates`
- **Topic:** `R12-LEDGERED-SURVIVORS-P3`
- **Base ref / SHA:** `refs/heads/handoff/r12-pr4958-on-d2` (`6b73fcb2e20dc88a1a3705f803138b2d07da1545`)
- **Code return ref:** `refs/heads/handoff/r12-pr4958-p3-complete`
- **Code head SHA:** `ea8d5d2ec52ea4684415ecd2e630b8f419c97099`
- **Commits over base:**
  1. `4f09838263` — cherry-pick of `80036b54b16ad72223fd1d3c9f33137bfe7a77ff` (`unsettled_caps()` 4 swaps in `tests/structure.py` and unshipped batch B pins)
  2. `81fb073146` — `test(r12): add P3 survivor behavioral pins, #3800 FakeServices skip, and refresh r11 mutant spec`
  3. `ea8d5d2ec5` — `test(mutation): pin 8 P3 survivors, triage 2 equivalent, clear mutation_survivors.json`

## 1. Open Mutation Survivors (`tests/mutation_survivors.json`: 10 -> 0)

All 10 open entries in `tests/mutation_survivors.json` were resolved (8 behavioral kills pinned under `tests/mutation_ledger/killed_by/` via `tests/guard_pins.py`, 2 mathematically equivalent defensive guards recorded under `tests/mutation_ledger/survivor_triage/`), reducing `tests/mutation_survivors.json` to `{}` (`0` open survivors) and reducing `unpinned_sites` from `544` at `6b73fcb2e2` to `531` of `12212`.

| # | Anchor | Disposition | Proof (`tools/audit/seat/mutant_run.py --copy-tree` on `tests/guard_pins.py`) |
|---|---|---|---|
| 1 | `dhw_planner.py:DhwPlanner._repair_dhw_floor CMP_BOUND ac2aab74` | `killed_by` (`tests/guard_pins.py`) | `SURVIVED NULL`, `KILLED dhw_planner_ac2aab74_CMP_BOUND` (`p_dhw_max=1e-6, plan=[0,0]` refuses exact `headroom == 1e-6`) |
| 2 | `fabric_learning.py:fold_joint_heat_loss_and_gains CLAMP_DROP 45ad55d7` | `killed_by` (`tests/guard_pins.py`) | `SURVIVED NULL`, `KILLED fabric_learning_45ad55d7_CLAMP_DROP` (`ua_hat = 4 * base_u` clips `target_scale` at `HOUSE_HEAT_LOSS_SCALE_MAX = 3.0`) |
| 3 | `freq_control.py:FrequencyMap.observe CMP_BOUND 9ffc3787` (2 variants) | `killed_by` (`tests/guard_pins.py`) | `SURVIVED NULL`, `KILLED freq_control_9ffc3787_CMP_BOUND_lo`, `KILLED freq_control_9ffc3787_CMP_BOUND_hi` (exact `hz_min = 20.0` and `hz_max * 1.05 = 63.0` accepted) |
| 4 | `repairs.py:ScenarioExternalOfferRepairFlow._apply_connect CMP_BOUND ece1b506` (2 variants) | `killed_by` (`tests/guard_pins.py`) | `SURVIVED NULL`, `KILLED repairs_ece1b506_CMP_BOUND_lo`, `KILLED repairs_ece1b506_CMP_BOUND_hi` (exact factors `0.001` and `1000.0` accepted) |
| 5 | `sysid.py:_declared_night_halfwidth CLAMP_DROP 1152705b` | `killed_by` (`tests/guard_pins.py`) | `SURVIVED NULL`, `KILLED sysid_1152705b_CLAMP_DROP` (throttling buffer house with `q_hold = -2.14 < 0`: clamped `0.6033` vs unclamped `0.6176`) |
| 6 | `sysid.py:_slab_drift_bias_halfwidth CLAMP_DROP c3677ae5` | `killed_by` (`tests/guard_pins.py`) | `SURVIVED NULL`, `KILLED sysid_c3677ae5_CLAMP_DROP` (alternating residuals `rho_raw ~ -0.95` with sub-threshold naive F stay `0.0` instead of inflating `(1-rho)/(1+rho)`) |
| 7 | `sysid.py:_slab_drift_bias_halfwidth CMP_BOUND c3677ae5` (2 variants) | `killed_by` (`tests/guard_pins.py`) | `SURVIVED NULL`, `KILLED sysid_c3677ae5_CMP_BOUND_den` (zero-variance constant residual `den == 0.0` raises `ZeroDivisionError` under `den >= 0.0`). Variant `e4c.size >= 1` is equivalent: for 1-element finite `err4`, `e4c = [0.0]` so `den == 0.0` and `den > 0.0` stays False. |
| 8 | `sysid.py:_slab_drift_bias_halfwidth GUARD_OFF de90014a` | `killed_by` (`tests/guard_pins.py`) | `SURVIVED NULL`, `KILLED sysid_de90014a_GUARD_OFF` (non-finite base `cost3 = inf` with finite neighboring `path_error` returns `0.0`, while `GUARD_OFF` moves via `_ridged` fallback to finite `cost4` and returns `0.2`) |
| 9 | `sysid.py:_slab_drift_bias_halfwidth CMP_BOUND de90014a` | `survivor_triage` (`equivalent`) | `cost3 = float(base_err @ base_err)` is a real dot product (`>= 0` or non-finite). Non-finite is handled by `not np.isfinite(cost3)` on both sides; at `cost3 == 0.0`, entering `_lm_solve` returns `0.0` on non-finite `x4`/`cost4` (lines 1204/1208) or computes `f_eff = -cost4 / max(...) * (1-rho)/(1+rho) <= 0.0 <= _PROFILE_CHI2_95`, returning `0.0`. |
| 10 | `sysid.py:_slab_drift_bias_halfwidth GUARD_OFF a6c27bbb` | `survivor_triage` (`equivalent`) | `_lm_solve` projects `x4[0..2]` into finite bounds and accepts only finite strictly lower ridged costs; any non-finite `x4` yields non-finite `cost4` (caught by line 1208 `if not np.isfinite(cost4): return 0.0`) or unchanged `x4 == x0` with `f_eff == 0.0 <= _PROFILE_CHI2_95` (line 1214 returns `0.0`). |

## 2. Stale Mutant Entries (`dev/audit/harnesses/r11_honest_starts_runs_mutants.json`)

Refreshed all 13 stale (`count=0`) entries to match their post-refactor locations and lines:
- `fd_gradient.py` (4): `N6_ROW_PER_VARIABLE`, `N6_EMPTY_BATCH_SIMULATED`, `N6_FIXED_ENTRY_WRITTEN`, `N6_EMPTY_GUARD_OR`
- `duty_switch.py` (2): `COORD_ARGUMENT`, `WHATIF_ARGUMENT`
- `optimizer.py` (7): `CANDIDATE_1_LEFT_OUT`, `LOWEST_SCORE_CHOICE`, `LOWEST_RELAXED_PLAN`, `UNPRICED_DESCENT`, `UNPRICED_DESCENT_COST_ARM`, `COMMIT_RUNNING`, `REV_NO_POLISH`

Verification: `tools/audit/seat/mutant_run.py:load_spec()` confirmed all `53/53` entries occur exactly once (`count == 1`) and every mutated file compiles cleanly.

## 3. `#3800` (Class P11: `FakeServices.async_call` & `p11_write_record.py`)

- Updated `tests/harness.py`: `FakeHass.__init__` passes `states=self.states` into `FakeServices(states=self.states)`. `FakeServices.async_call` skips dispatching and recording unavailable entity targets (single string, all-unavailable list, or filtering unavailable IDs from mixed lists, storing skipped calls in `skipped_calls`), matching Home Assistant's `helpers/service.py:entity_service_call`.
- Added unit verification in `tests/guard_pins.py` (`R12-P3 FakeServices.async_call skips unavailable entity targets (#3800)`).
- Verified `tests/class_ratchet.py P11`: `ok P11: flagged=19 at its recorded 19`, `controls_run=1` (1 null + 17 perturbations, `failed=0`). Inspected all 19 flagged seams: all four P11 production write instances (`pump_arbiter._write`, `circulation.command`, `coordinator._command_frequency`, `coordinator._command_valve_target`) and `off_restore._land` already guard with `delivers_to(...)`; the remaining 19 flagged entries are read-back guarded (`disinfection.py`, `legionella.py`, `heat_curve._write_persistent_target`), caller-guarded helpers (`FrequencyWatchdog.command`, `ValveTarget.command`, `off_restore.*`), or transitive/bookkeeping callers (`coordinator.*`, `pump_arbiter._listen`, `services.handle_run_optimization`).

## 4. `D9-s3-05` & `D9-s3-07` Checks

- **`D9-s3-05` (`RETAIN_FLOOR_B` in `tests/cycle_lane.py`):** Already tightened from `16384 B` to `512 B` in `#4591` (`766c6c0758`, capped at `3.0x` B4). Clean run on this tree measured `retained_b_per_cycle` = `30, 8, 24, 24, 19 B/cycle` across the 5 labels (`ALL 30 checks PASSED`), with `tracemalloc.compare_to` showing `±1.6 KB` allocator/interning jitter across 60 measured cycles (and `41.5-89.2 B/cycle` recorded at `8178ae9f36`). Left at `512 B` per `wave-r12-groups.json:7257` (lowering further requires a lower-noise reading).
- **`D9-s3-07` (`handoff-wip/r12-fix-test-gates-f-cycle-house` `4fc882b875`):** Re-measured `4fc882b875` (`stress.case_model` + `check_scenario_house`) on `6b73fcb2e2` (post-`#4952`). Readings:
  - `winter/1z/space`: `solves=1, yields=410, payload_b=31464, loop_calls=9726` (pass)
  - `winter/1z/dhw`: `solves=2, yields=619, payload_b=39351, loop_calls=10481` (pass)
  - `winter/2z/dhw`: `solves=2` (budget `1` — **new raise**), `yields=1058, payload_b=43409, loop_calls=10841`
  - `heavy_old/shoulder`: `solves=2` (budget `1`), `yields=180` (budget `442`), `payload_b=39065, loop_calls=10495`
  - `winter/cycle`: `solves=1, yields=924, payload_b=39765, loop_calls=10798` (pass)
  Because landing `4fc882b875` requires raising `tests/cycle_budgets.json` on BOTH `heavy_old/shoulder` and `winter/2z/dhw` (beyond the Dec-24 ruling scope of `heavy_old/shoulder` only) and would trigger `budget-raise-gate` on `#4958`, `D9-s3-07` was NOT applied to `handoff/r12-pr4958-p3-complete`; it requires its own mandate-backed PR with `## Raise justification`.

## 5. Verification Outputs

- `tests/guard_pins.py`: `ALL 677 GUARD PIN CHECKS PASSED`
- `tests/block_duty.py`: `ALL 287 BLOCK DUTY CHECKS PASSED`
- `tests/config_flow_steps.py`: `ALL 1295 checks PASSED`
- `tests/features_actuation.py`: `ALL 661 FEATURE CHECKS (ACTUATION SEAM) PASSED`
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `tests/cycle_lane.py`: `ALL 30 checks PASSED`
- `tests/ha_contract.py`: `ALL 4 convention checks PASSED`
- `tests/class_ratchet.py P11`: `ok P11: flagged=19 at its recorded 19`, `RESULT classes=1 controls_run=1 void=1 failed=0`
- `tests/mutation_table.py --scope changed --base 6b73fcb2e20dc88a1a3705f803138b2d07da1545 --max 0`: `531 unpinned site(s) of 12212 candidate sites, 544 at the ratchet base`, `MUTATION TABLE PASSED (empty scope)`
- `tests/mutation_survivors.json`: `0` open survivors; `ledger_form_problems=[]`, `layout_problems=[]`
- `tools/audit/seat/survivor_list.py --self-test`: `21 checks, 0 failed`
- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `tests/comment_ratchet.py`: `RESULT base=b1664ef07e3f files=264 long_units_base=1911 long_units_head=1895`, `comment_ratchet: OK`
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 325 pins`
- `tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`
- `tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-pr4958-p3-complete --commits HEAD --over 6b73fcb2e20dc88a1a3705f803138b2d07da1545 --strict`: `rc=0` (clean)
- `git merge-tree --write-tree origin/main HEAD`: only inherited base conflict on `tests/features_frozen_budgets.json` (identical to `origin/main` vs base `6b73fcb2e2`); `0` conflicts introduced by this branch; `0` `*_budgets.json` files modified over base.
