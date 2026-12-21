# Fix Review: PR #4812 (`R12-SEAM-learners-sysid`)

- PR: `#4812` (`fix/r12-seam-learners-sysid`)
- Head SHA: `d92e4f110e6e0d98fd101496329ed59a9f035ed9`
- Merge-base / `origin/main`: `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`
- Prior Round 2 head: `ec1b3c414a08d8210c8459d05c950a89c9a7c1f1` (prior base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`)
- Round: merge-conflict resolution review (post-Round 2 `#4666` repair)

## 1. Merge Resolution (`origin/main` -> `d92e4f110e`)

- `git show --remerge-diff HEAD -- tests/guard_pins.py` confirms the sole merge conflict was in `tests/guard_pins.py:main()`.
- Inspected the merged file directly (`tests/guard_pins.py:8015-8222`): both `origin/main`'s `_nightly_survivor_pins()` (`R11-HOTFIX-nightly-2survivors`, `#4795`, `0ce0b9e4` and `ea16c6a8`) and the branch's `_cop_observed_refusal_pins()` (`R12-SEAM-learners-sysid #4717`, 6 checks) are present, wired in `main()`, and pass (`ALL 614 GUARD PIN CHECKS PASSED`).
- `git merge-tree --write-tree origin/main HEAD` exits 0 cleanly (`69463e60a9b3374e4ff0052be040268c28200086`).
- `git diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2 -- tests/structure_budgets.json custom_components/heatpump_optimizer/*.py` is empty: `origin/main` made no Python or structure-budget changes since the prior base.

## 2. Core Verification Scripts (`evidence/core_checks.txt`, `evidence/archscore.txt`)

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16394` down from `16437`, `max_class_loc=7436` down from `7443`, `module_excess_loc=21543` down from `21584`, `seam_cut_total=416`, `duplication_copies=3`, `import_cycle_modules=0`, `unloaded_package_imports=0`; 3 budgets lowered, 0 raised).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 614 GUARD PIN CHECKS PASSED`.
- `python3 tests/env_drift.py --claims-only $(git merge-base origin/main HEAD)`: `claims hygiene: 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2 ok`.
- `python3 tools/audit/seat/ref_privacy.py --check --ref HEAD`: `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 603 line(s) added since 80bd02f88e8a judged, 0 refused`.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `python3 -m py_compile` on all 8 changed Python files: rc=0.
- `python3 tools/audit/archscore/score.py --diff 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`: `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2520 -> 2519  +0.0006`).

## 3. Code Audit, Targeted Proofs & Mutation Checks (`evidence/targeted_checks.txt`, `evidence/coordinator_seams.txt`, `evidence/ledger_deleted_anchors.diff`)

- `#4360`: `room_history._correlations({})` returns shape `(0, 0)`. `async_run_optimization()` places `self.async_update_listeners()` inside `try:`; an opening listener raise returns `'solve_failed'` and frees `solve_gate.solving` (`False`).
- `#4500`: `log_latch.async_call_held` emits `WARN=1 DEBUG=2 INFO=1` across 3 repeated failures and recovery. `_replay_interval` and `_hybrid_replayed` emit `warns=2 debugs=4 infos=2 recovered=True`.
- `#4554`: `async_adopt_heat_loss_refit` awaits `async_wait_for_read()` on every store from `_restored_stores` (`['s0', 's1', 's2']`). `reset_joint_gains_moments` removes only the targeted owner from `_JOINT_MOMENTS`. Both `_void_heat_loss_learners` and `_apply_learner_payloads` call `reset_joint_gains_moments(self)` (`coordinator.py:6468` resets `_house_heat_loss_samples` immediately before config-entry reload).
- `#4558`: `room_record.report_of` returns `None` when uncached (never recomputes on the event loop).
- `#4564`: `_told_path_error` scales power by `cop_scale` on `measured=False` samples only and shifts `outdoors` by `outdoor_offset`. Verified `hw_unm=0.026585 > hw_met=0.019227 > 0.0`, metered COP invariance, active `outdoor_offset`, and `SystemIdentification.step` non-control keyword coverage (`['cop', 'outdoor_temp']`).
- `#4666`: `_lm_solve` safely handles the 4-element `[log UA, log C_r, G, d]` vector (clips indices 0, 1, 2; leaves drift index 3 free). Verified `+0.015 C/h` drift refused (`admit=False`, `noise_hw=0.1495`, clean `0.0000`) and Round 2 cell `s_true=0.8 cap=1.4 drift=-0.005 C/h + 0.002 C` white noise seed 1 refused (`admit=False`, `hw=0.1515`, `noise_hw=0.0671`, `bias=+0.1053`, `F_naive=21.83`, `rho=0.004`, `f_eff=21.65`).
  - `KILLED 4666_old_f49_threshold`: replacing threshold with `49.0` inside `_slab_drift_bias_halfwidth` flips `dec.admit=True` (`noise_hw=0.0053`).
  - `KILLED 4666_drift_ignored`: returning `0.0` from `_slab_drift_bias_halfwidth` flips `dec.admit=True` (`noise_hw=0.0053`).
  - `tests/guard_pins.py` `_sysid_noise_pins` `white_seed=17` isolation confirmed: unpatched with `READING_NOISE_WEIGHT=0.0` refuses on drift alone (`dec_w0.admit=False`, `noise_hw=0.1468`, `bias=+0.1594`); patched with `READING_NOISE_WEIGHT=0.0` admits (`dec_wp0.admit=True`).
- `#4667`, `#4668`: `fold_joint_heat_loss_and_gains` frame-invariant `(dT, z)` OLS recovers `scale=1.2499 gains=0.8000` (true `1.25 / 0.80`); under `0.05 C` white noise yields `scale=1.2651 gains=0.3605`.
  - `KILLED 4667_sign_flip`: flipping residual sign diverges to `scale=0.3772 gains=0.0000`.
- `#4699`: `_held_equilibrium` returns exact steady-state `q_hold=3.300000` (`0.20 * 18.0 - 0.30`) for 1-zone slab and finite `q_hold=4.879630` for 2-zone.
- `#4717` & `#4795`: all 6 `_cop_observed_refusal_pins()` checks and both `_nightly_survivor_pins()` checks pass.
- Mutation ledger deletions (`9` files total: `950dc213` in `#4699` commit + `8` in `1bd45d322c`): every deleted anchor matches a removed or relocated production line.

## 4. Protected Files & Live CI (`evidence/merge_and_protected.txt`, `evidence/ci_checks.txt`)

- Protected files (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`): untouched across `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2...d92e4f110e6e0d98fd101496329ed59a9f035ed9`.
- Live PR head re-checked at review end: `d92e4f110e6e0d98fd101496329ed59a9f035ed9` (`MERGEABLE`, `BLOCKED`), `origin/main` unchanged at `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2` (0 failing check-runs on `origin/main`).
- Live check-runs on `d92e4f110e6e0d98fd101496329ed59a9f035ed9` at review end: `cancel-superseded` (1 `completed/success`, 1 `queued`), `prelude` (2 `queued`).

## Notes (non-blocking)

- Note: ci-pending: CI check-runs on `d92e4f110e6e0d98fd101496329ed59a9f035ed9` were still queued at review time (`prelude` queued); `tests / mutation` is expected to flag the 46 unpinned lines (49 individual sites) listed in the PR body for `mutation-autofix`, and `tests / nightly-status` is inherited from `origin/main` with unchanged inputs.
- Note: r9p5-heavy-suite-ci: full `tests/features.py` (including the 8 older derived presets AR(1) `rho=0` mutant check) was left to CI rather than re-run locally.
- Note: minor-code: `fabric_learning.fold_house_heat_loss_step` returns `(joint[0], joint[0], joint[1])`, so the debug log reports `new_scale` as `target_scale` when joint OLS fires; no functional effect.
- Note: pr-title: PR `#4812` title currently reads `tests(ledger): drop 8 stale mutation anchors moved by R12-SEAM-learners-sysid` (cosmetic paperwork only).

Fix review: merge d92e4f110e6e0d98fd101496329ed59a9f035ed9
