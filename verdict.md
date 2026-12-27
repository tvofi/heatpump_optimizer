Fix review: revise 1397b4ebcbcae0af5c52e9d13296959b8dbfc91c

Round 1 adversarial fix review of `R12-SEAM-actuation-feedback-P2` at `1397b4ebcbcae0af5c52e9d13296959b8dbfc91c` (merge-base `df1b732a1bc45d6b2878ac481414872bb517ddec`, `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2`). Approved design reference: `origin/design/r12-seam-actuation-feedback-p2-fresh` (`a4d4a60e502713cf7eb8d4078d393a2b294d1376`), approved by `origin/probe/design-review-actuation-p2-a4d4a60e-local` (`1b535f45a4572319661d31dab6611c1e26a7fc56`). `origin/design/r12-seam-actuation-feedback-p2` (`13fb915239bf63f4913320f6aa1c8c2918580f9f`) is the superseded pre-fresh design (`design-verdict/r12-seam-actuation-feedback-p2` says `revise d3d07bbbeab89109a24387e3f54da35b3f5cff37`).

Head movement note (re-read before publish): while this review ran, `refs/heads/handoff/r12-seam-actuation-feedback-p2` moved from `1397b4ebcbcae0af5c52e9d13296959b8dbfc91c` to `8b8fea3918404b739479657612d934923565b685` (`chore: remove 36 stale mutation_ledger pins for replaced feedback loop`, deleting 36 JSON files under `tests/mutation_ledger/`). All four blockers below remain unchanged at `8b8fea3918404b739479657612d934923565b685`.

## Blockers

1. **Red check in `tests/features_actuation.py:2606-2611` (`1 of 625 FEATURE CHECKS (ACTUATION SEAM) FAILED`, rc=1).**
   The check `"the feedback loop still runs through desired on a water set-point (the state it and the sweep's floor are read from)"` calls `_fb_sim(minutes=30, unit="flow")`. `_FbCoord` (`tests/plants.py:535-550`) configures only `heat_pump_return_temp_entity` and no `heat_pump_supply_temp_entity`. Under Decision 1 (`flow_unread`), `_controlled_c` returns `None` and `_feedback` sets `held.feedback = None`. Fix the test fixture to supply `heat_pump_supply_temp_entity` for flow-unit closed-loop runs (keeping unread-supply coverage separate) and re-run `tests/features_actuation.py` to 625/625 green. The same gap caused `tests/features.py:95910` to drop `("flow unit", {"unit": "flow"}, 0.53)`, leaving no closed-loop simulation test for `unit="flow"`; restore one once `_FbCoord` accepts a supply sensor.

2. **Merge conflict with `origin/main` in `tests/features_actuation.py` (`fix-review.md` step 13).**
   `git merge-tree --write-tree origin/main HEAD` exits 1 with a content conflict in `tests/features_actuation.py` because both branches append a section right before `sys.exit(R.close("FEATURE CHECKS (ACTUATION SEAM)"))` (`origin/main` commit `d5e39d1a1f` appended the look-back span). `tests/structure_budgets.json` auto-resolves via `LEDGER-MERGE` to `module_excess_loc=19698` (`19720 + both deltas`); re-run `tests/structure.py` after integrating `origin/main`.

3. **Surviving mutants on `rec` threading through `_note_pass` and `_pass_record`.**
   Running `tools/audit/seat/mutant_run.py --spec` against the 11 new R12 checks extracted from `tests/features_actuation.py` (with `NULL` verified `SURVIVED`) killed 16 of 21 mutants and left 5 survivors. Two are equivalent (`pump_arbiter.py:887` `boosted=True` does not affect `.floor_c`, and `duty_switch.py:722` `stopped=True` does not change step-0 legs when `before=IDLE`). Two are unkilled real gaps on changed lines:
   - `custom_components/heatpump_optimizer/pump_arbiter.py:1781`: `_note_pass(held, inp, served, boosted, now, rec)` reverted to drop `rec`.
   - `custom_components/heatpump_optimizer/pump_arbiter.py:1261`: `m = _map_inputs(..., rec)` reverted to drop `rec`.
   Add a check in `tests/features_actuation.py` driving `_note_pass` / `_pass_record` on a latched split two-leg step so `last_pass.level_kw` proves `rec` is threaded through.
   (The fifth survivor, `pump_arbiter.py:893` `level += held.offset_k`, survived the 11 new R12 checks because `h2` at line 8480 is clamped at `hi = 44.0` either way, but it is killed by `tests/features.py`'s `_fb_sim` checks: bypassing `offset_k` flips `default` from `mean=0.584, within20=True` to `mean=0.647, within20=False` and `step0.5` from falling `38.3 -> 37.3 Hz` to rising `34.1 -> 34.9 Hz`. Adding an unclamped non-zero `offset_k` check in `tests/features_actuation.py` is recommended.)

4. **Stopped-pass write goes below `space_setpoint_low_limit_entity`, and `tests/features.py:95993` weakened `writes` to `writes[1:]`.**
   On merge-base `df1b732a1bc4`, a stopped pass returned `base` (`31.9` for `plan_kw=1.2`), so `_fb_sim(limits=(28.0, None), plan_kw=[1.2]*8 + [0.53]*16, ceiling=40.0, clamp=(28.0, 50.0))` kept `min(writes) >= 28.0`. At `1397b4ebcb`, `_feedback_stopped` (`pump_arbiter.py:887-888`) returns `min(base, lift) = 26.4` on pass 0 (`writes[:5] == [(0, 26.4, 25.9), (0, 28.0, 25.91), (42, 28.1, 28.2), ...]`), below the configured `space_setpoint_low_limit_entity` (`28.0`), contrary to `strings.json:916` ("With it, Follow the planned power never sends a value below it, instead of finding the limit when the controller cuts a write"). Either clamp `_feedback_stopped`'s feedback-loop write to `_setpoint_limits_c(inp)[0]` (keeping `min(writes) >= 28.0` in `tests/features.py:95993`) or explicitly document and confirm the stopped-pass exception in `strings.json`, translations, `docs/configuration.md`, and the PR body.

## Verification summary

- Full SHA verified: `1397b4ebcbcae0af5c52e9d13296959b8dbfc91c` (no changes to `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, or `dev/governance/roles/`).
- `tests/structure_budgets.json`: ratchet-down only (`module_excess_loc 19720 -> 19699`, `-21`, matching deleted `_sampled`/`_kept`/`_nudged`/`_note_stop`); zero raises.
- Production diff matches approved `spike.patch` (`a4d4a60e502713cf7eb8d4078d393a2b294d1376`) with CC decompositions (`_level_rule`, `_step_order`, `_feedback_stopped`, `_feedback_running`).
- `tests/structure.py`: PASS (`STRUCT_RC=0`, all 25 budget metrics ok, `functions_cc_over_15=24`, `module_excess_loc=19699`).
- `tools/audit/archscore/score.py --diff df1b732a1bc45d6b2878ac481414872bb517ddec`: `Architecture score: dS +0.0000 NULL`.
- `dev/audit/harnesses/features_freeze.py --check`: PASS (`HOLDS (0 refusal(s))`).
- `tools/audit/seat/tmp_paths.py`: PASS (`0 refused, 0 stale allow entries at HEAD`).
- `tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-seam-actuation-feedback-p2 --commits HEAD --over df1b732a1bc45d6b2878ac481414872bb517ddec --strict`: PASS (`rc=0`).
- `tests/features_cycle.py`: PASS (91/91).
- `tests/features_surface.py`: PASS (1362/1362).
- `tests/features_model.py`: PASS (740/740).
- `tests/features_actuation.py`: FAIL (624/625; line 2606-2611; all 11 new R12 checks passed).
- `tests/doc_claims.py`: timed out twice under shared-VM CPU load (exit `-1`, no FAIL lines in the first 607 lines); direct check of all 6 `power_feedback_facts` strings and 6 `MECHANISM_DEFAULTS` regexes against `docs/configuration.md` and `pump_arbiter.py` matched (with `first 5 minutes of a run` wrapped across a line break), and all 7 JSON files (`strings.json`, `translations/{da,de,en,fi,nb,sv}.json`) parse cleanly and carry updated `space_setpoint_power_feedback` text.

## Mutants killed by the 11 new R12 checks (16/21, NULL survived)

- Killed: `ran_kw_strict_gt`, `feedback_k_per_kw_2x`, `outer_hi_inverted`, `lo_rec_wc_dropped`, `clock_clamp_dropped`, `rec_loaded_dropped`, `dhw_floor_check_dropped`, `step_kw_drops_rec_cfg`, `served_split_served_drop`, `offset_bound_3k`, `ask_expiry_gt`, `stop_hold_gt`, `feedback_window_ge`, `feedback_aim_gt_top`, `feedback_on_drops_rec`, `learn_offset_draw_1kw`.
- Survived (real gaps): `note_pass_drops_rec` (`pump_arbiter.py:1781`), `pass_record_drops_rec` (`pump_arbiter.py:1261`), `offset_k_applied_to_level` (`pump_arbiter.py:893`, killed instead by `tests/features.py` `_fb_sim`).
- Survived (equivalent): `stopped_lift_boosted_true` (`pump_arbiter.py:887`), `entry_rule_stopped_true` (`duty_switch.py:722`).

## Non-blocking notes

- `refs/heads/handoff-body/r12-seam-actuation-feedback-p2` was absent on origin at review time, so no PR body was available to cross-check `Carry:` lines or D12 matrix answers.
- `tests/features.py:96228,96325,96346` still carry label text referencing "today's target" / "inlet + lift" after removing those equality assertions; `96231`, `96328`, `96349` still assert the run-start reset timestamp.
- `strings.json:915` and its 6 translations describe the level as "floored at 10 % above minimum power, summed with hot water on a split two-leg step", whereas `_feedback` sums first in `_step_kw` and then takes `max(sum, 1.1 * low)`.
- `dr-p2-r3-4` (neutral `rec.ask_k = 0.0` on a clamped or below-floor pass still winds `offset_k` to `+0.3 K` during a subsequent 5-minute stopped hold) is explicitly pinned as intended in `tests/features_actuation.py:8720-8743`.
