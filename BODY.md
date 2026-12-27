Replaces the rate/window/stop-gap power-feedback loop with the approved proportional controlled-temperature law and threads `rec`/`EntryConfig` through `duty_switch.heating_level_kw` and `pump_arbiter._served_split_kw` so split two-leg steps use `space + dhw` only when `rec.loaded` and both legs pass `planned_draw_runs(..., modulation_floor=duty_floor_kw)`.

Implements `design/r12-seam-actuation-feedback-p2-fresh` (`a4d4a60e502713cf7eb8d4078d393a2b294d1376`, approved by `probe/design-review-actuation-p2-a4d4a60e-local` `1b535f45a4572319661d31dab6611c1e26a7fc56`). Addresses all 4 blockers from `probe/pre-actuation-p2-1397b4eb-cloud` (`463e5bf0e7c4`), registers `pump_arbiter._learn_offset` in `tests/entities.py::_R11_CL_REGISTRY`, lowers `tests/features_frozen_budgets.json`, and merges `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`).

Closes #4654

Closes #4403

This PR leaves #4747 and #4405 open.

### Summary of changes

- `custom_components/heatpump_optimizer/arbiter_record.py`: replace `samples`/`stopped`/`stop_gap_k` with `draw_kw`, `ask_k`, and in-memory `offset_k`.
- `custom_components/heatpump_optimizer/duty_switch.py`: add `heating_level_kw` decomposed with `_level_rule` and `_step_order`, honouring `rec.loaded`, `EntryConfig`, timestamp match, and `planned_draw_runs(..., modulation_floor=duty_floor_kw)`.
- `custom_components/heatpump_optimizer/pump_arbiter.py`: replace `_sampled`/`_kept`/`_nudged`/`_note_stop`/`FEEDBACK_RATE_K_PER_MIN`/`FEEDBACK_STOP_MARGIN_K` with `_controlled_c`, `_learn_offset` (with `max(0.0, elapsed)` backward-clock clamp), `_feedback_bounds` (outer `hi = min(highs)`), `_feedback_stopped` (clamping `lift` to `_setpoint_limits_c(inp)[0]` without lifting above `base`, preserving `I3`), `_feedback_running`, `_feedback`, and `_served_split_kw`.
- `tests/entities.py`: register `('pump_arbiter.py', '_learn_offset')` as `non_parameter` in `_R11_CL_REGISTRY`. Verified directly against `_r11_cl_census`: `in seams: True`, `in consumers: False`, `in mutators (m1/m2/m3): False`, `in trip: True` (name tripwire only); `_learn_offset` reads no meter and `arbiter_record.persist_record` persists only `written`, `dropped`, `night_before`, and `log`.
- `tests/features_frozen_budgets.json`: lower `lines` from `105525` to `105357` matching `tests/features.py` (`105357` lines).
- `tests/plants.py`: set `heat_pump_supply_temp_entity = _FB_RETURN` for `unit == "flow"` in `_FbCoord` so closed-loop flow-unit simulations read a live supply temperature (unread-supply coverage remains separate in `tests/features_actuation.py`).
- `tests/features_actuation.py`: add 12 Part 2 checks covering all 11 `m6_feedback_checks.py` cases, `dr-p2-r3-4` neutral `rec.ask_k = 0.0` on stop, `clock_step_back`, `latched_split_dhw_below_floor`, `gap_reset` with `offset_k = 0.06`, boundary killers, `_arbitrate -> _note_pass -> _pass_record -> _map_inputs` `rec` threading, unclamped `offset_k = 0.5`, and stopped low-limit/`I3` cases.
- `tests/features.py`: restore `("flow unit", {"unit": "flow"}, 0.53)` and `min(writes) >= 28.0` (`_fb_floor`), remove obsolete tests of deleted symbols, update `_feedback_bounds` arity and `_fb_sim` assertions.
- `docs/configuration.md`, `custom_components/heatpump_optimizer/strings.json`, `translations/{da,de,en,fi,nb,sv}.json`, `tests/doc_claims.py`: describe the proportional law and align code-claim checks.
- `tests/structure_budgets.json`: merged with `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) via `ledger_merge.py`; `module_excess_loc` lowered `19661 -> 19640` (`-21` vs `origin/main`), zero raises.
- `tests/mutation_ledger/`: delete 36 stale pin files for the replaced feedback loop so `mutation-autofix` can pin the new sites afresh.

## Head

`1a00410b3be3c19fb5c2ca0726d924560cbeaf62`

## Mutation proof

- Semantic diff mutant sweep (earlier head `1397b4ebcb`) across 69 mutants against the first 11 Part 2 checks: 65 killed.
- New mutant kills at `07530ed6f9646a53a80a42efdbf52861c9f20ae0` (check 12): `KILLED line 1782: _note_pass drops rec`, `KILLED line 1262: _pass_record drops rec`, `KILLED line 894: offset_k not applied`, `KILLED line 889: stopped low_lim dropped`.
- Remaining 2 non-equivalent sites unkilled by the standalone Part 2 block: `pump_arbiter.py:1875 CMP_BOUND` (`i < len(power_schedule)` guarded by `_covering_step`) and `duty_switch.py:722 CONST_SWAP` (equivalent on `IDLE`).

## Unpinned sites

- `custom_components/heatpump_optimizer/duty_switch.py:720 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/duty_switch.py:722 RETURN_DEL`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/duty_switch.py:727 CMP_BOUND`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/duty_switch.py:727 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/duty_switch.py:729 RETURN_DEL`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/duty_switch.py:736 CMP_BOUND`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/duty_switch.py:736 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/duty_switch.py:740 CMP_BOUND`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/duty_switch.py:742 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/duty_switch.py:743 BOOLOP`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/duty_switch.py:743 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/duty_switch.py:745 RETURN_DEL`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:289 CONST`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:303 CONST`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:534 RETURN_DEL`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:557 RETURN_DEL`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:572 RETURN_DEL`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:845 RETURN_DEL`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:875 RETURN_DEL`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:879 BOOLOP`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:879 CMP_BOUND`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:879 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:882 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:885 CMP_BOUND`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:885 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:888 CLAMP_DROP*2`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:888 RETURN_DEL`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:894 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:897 CLAMP_DROP*2`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:900 BOOLOP`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:900 CMP_BOUND*2`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:902 RETURN_DEL`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:913 CLAMP_DROP`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:914 CMP_BOUND`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:914 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:921 CMP_BOUND`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:922 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:924 RETURN_DEL`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:932 CLAMP_DROP*2`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:934 BOOLOP`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:934 CMP_BOUND`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:934 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:935 CLAMP_DROP*2`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:936 CLAMP_DROP*2`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:948 RETURN_DEL`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:1865 RETURN_DEL`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:1872 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:1875 BOOLOP`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:1875 CMP_BOUND`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:1876 CMP_BOUND`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:1876 GUARD_OFF`: pinned by mutation-autofix.
- `custom_components/heatpump_optimizer/pump_arbiter.py:1878 RETURN_DEL`: pinned by mutation-autofix.

## Null control

- Failing tests first on unpatched `origin/main` (`df1b732a1bc45d6b2878ac481414872bb517ddec`): `tests/features_actuation.py` reported `9 of 624 FEATURE CHECKS (ACTUATION SEAM) FAILED`.
- At `1a00410b3be3c19fb5c2ca0726d924560cbeaf62`: `tests/features_actuation.py` passed (`ALL 650 FEATURE CHECKS (ACTUATION SEAM) PASSED`), `tests/guard_pins.py` passed (`ALL 658 GUARD PIN CHECKS PASSED`), `tests/structure.py` passed (`STRUCTURE RATCHET PASSED`, `functions_cc_over_15 23 <= 23`, `module_excess_loc 19640 <= 19640`), `tests/closure.py no-copies` passed, `tests/env_drift.py --claims-only origin/main` passed, `dev/audit/harnesses/features_freeze.py --check` passed (`0 refusal(s)`), and `_r11_cl_census`/`_r11_cl_refusals` passed (`seams: 335 pre: [] refusals: []`).

## Figures

`none`

## Red checks

- `tests / mutation`: `mutation_table.py --scope changed --base origin/main --max 0` reported 312 unpinned sites against 254 at ratchet base `9b4f4fb45d4dd7417371791391c03f9001b3b253` (58 added sites across the 52 lines listed under `## Unpinned sites`). No cheaper detector exists for post-merge pinning; handled by `mutation-autofix`.
- `code-scanning alert 89` and `code-scanning alert 90`: pre-existing at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES`, introduced by `e1d4ff6046`, 0 diff vs `origin/main`, untouched by this PR); no cheaper detector exists in this PR's scoped gate.

## Forward-carry

n/a: tracked on #4747 (#4405 open, #4654 closed by this PR), inbox carries from `6006c868a80a87f20d2b14c51f4400ed30811a1c`, and design verdict notes `dr-p2-r4-1` (`served_leg` `rec.loaded` asymmetry, untouched) and `dr-p2-r3-3` (1-minute stop-hold offset, parity unchanged).

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
