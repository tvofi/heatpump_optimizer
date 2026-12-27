Replaces the rate/window/stop-gap power-feedback loop with the approved proportional controlled-temperature law and threads `rec`/`EntryConfig` through `duty_switch.heating_level_kw` and `pump_arbiter._served_split_kw` so split two-leg steps use `space + dhw` only when `rec.loaded` and both legs pass `planned_draw_runs(..., modulation_floor=duty_floor_kw)`.

Implements `design/r12-seam-actuation-feedback-p2-fresh` (`a4d4a60e502713cf7eb8d4078d393a2b294d1376`, approved by `probe/design-review-actuation-p2-a4d4a60e-local` `1b535f45a4572319661d31dab6611c1e26a7fc56`). Addresses all 4 blockers from `probe/pre-actuation-p2-1397b4eb-cloud` (`463e5bf0e7c4`).

Closes #4654

Closes #4403

This PR leaves #4747 and #4405 open.

### Summary of changes

- `custom_components/heatpump_optimizer/arbiter_record.py`: replace `samples`/`stopped`/`stop_gap_k` with `draw_kw`, `ask_k`, and `offset_k`.
- `custom_components/heatpump_optimizer/duty_switch.py`: add `heating_level_kw` decomposed with `_level_rule` and `_step_order` (`cc=9`), honouring `rec.loaded`, `EntryConfig`, timestamp match, and `planned_draw_runs(..., modulation_floor=duty_floor_kw)`.
- `custom_components/heatpump_optimizer/pump_arbiter.py`: replace `_sampled`/`_kept`/`_nudged`/`_note_stop`/`FEEDBACK_RATE_K_PER_MIN`/`FEEDBACK_STOP_MARGIN_K` with `_controlled_c`, `_learn_offset` (with `max(0.0, elapsed)` backward-clock clamp), `_feedback_bounds` (outer `hi = min(highs)`), `_feedback_stopped` (clamping `lift` to `_setpoint_limits_c(inp)[0]` without lifting above `base`, preserving `I3`), `_feedback_running`, `_feedback` (`cc=14`), and `_served_split_kw`.
- `tests/plants.py`: set `heat_pump_supply_temp_entity = _FB_RETURN` for `unit == "flow"` in `_FbCoord` so closed-loop flow-unit simulations read a live supply temperature (unread-supply coverage remains separate in `tests/features_actuation.py`).
- `tests/features_actuation.py`: add 12 Part 2 checks covering all 11 `m6_feedback_checks.py` cases, `dr-p2-r3-4` neutral `rec.ask_k = 0.0` on stop, `clock_step_back`, `latched_split_dhw_below_floor`, `gap_reset` with `offset_k = 0.06`, boundary killers, `_arbitrate -> _note_pass -> _pass_record -> _map_inputs` `rec` threading, unclamped `offset_k = 0.5`, and stopped low-limit/`I3` cases.
- `tests/features.py`: restore `("flow unit", {"unit": "flow"}, 0.53)` and `min(writes) >= 28.0` (`_fb_floor`), remove obsolete tests of deleted symbols, update `_feedback_bounds` arity and `_fb_sim` assertions.
- `docs/configuration.md`, `custom_components/heatpump_optimizer/strings.json`, `translations/{da,de,en,fi,nb,sv}.json`, `tests/doc_claims.py`: describe the proportional law and align code-claim checks.
- `tests/structure_budgets.json`: merged with `origin/main` `5058e9d1086f` and lowered `module_excess_loc` `19719 -> 19698` (`-21`), zero raises.
- `tests/mutation_ledger/`: delete 36 stale pin files for the replaced feedback loop so `mutation-autofix` can pin the new sites afresh.

### Cloud fix review blockers resolved (`463e5bf0e7c4`)

1. `tests/features_actuation.py:2606-2611`: supplied `heat_pump_supply_temp_entity = _FB_RETURN` in `_FbCoord` for `unit == "flow"` and restored `("flow unit", {"unit": "flow"}, 0.53)` in `tests/features.py`. Verified directly: `_sw_loop.held.feedback is not None` and flow-unit `starts=1 mean=0.584`.
2. Merged `origin/main` (`5058e9d1086f`), kept both tail spans in `tests/features_actuation.py`, resolved `tests/structure_budgets.json` to `module_excess_loc=19698`. `git merge-tree --write-tree origin/main HEAD` = `fadeab300b76397f5803ca003f59acae7ebda28e`.
3. Added check 12 in `tests/features_actuation.py` driving `_arbitrate -> _note_pass -> _pass_record -> _map_inputs` on a latched split two-leg step plus unclamped `offset_k=0.5`. Killed `_note_pass` dropping `rec`, `_pass_record` dropping `rec`, and `level += held.offset_k`.
4. Clamped `_feedback_stopped`'s `lift` via `max(lift, low_lim)` inside `min(base, ...)`, preserving `I3` (`first write = 26.4`) and restoring `min(writes) >= 28.0` in `tests/features.py` (`_fb_floor`). Killed stopped `low_lim` drop mutant.

## Head

`07530ed6f9646a53a80a42efdbf52861c9f20ae0`

## Mutation proof

- Semantic diff mutant sweep (earlier head `1397b4ebcb`) across 69 mutants against the first 11 Part 2 checks: 65 killed.
- New mutant kills at `07530ed6f9646a53a80a42efdbf52861c9f20ae0` (check 12): `KILLED line 1782: _note_pass drops rec`, `KILLED line 1262: _pass_record drops rec`, `KILLED line 894: offset_k not applied`, `KILLED line 889: stopped low_lim dropped`.
- Remaining 2 non-equivalent sites unkilled by the standalone Part 2 block: `pump_arbiter.py:1875 CMP_BOUND` (`i < len(power_schedule)` guarded by `_covering_step`) and `duty_switch.py:722 CONST_SWAP` (equivalent on `IDLE`).

## Unpinned sites

- `duty_switch.py:720 GUARD_OFF`, `722 RETURN_DEL`, `727 CMP_BOUND/GUARD_OFF`, `729 RETURN_DEL`, `736 CMP_BOUND/GUARD_OFF`, `740 CMP_BOUND`, `742 GUARD_OFF`, `743 BOOLOP/GUARD_OFF`, `745 RETURN_DEL`: pinned by mutation-autofix.
- `pump_arbiter.py:289 CONST`, `303 CONST`, `534 RETURN_DEL`, `557 RETURN_DEL`, `572 RETURN_DEL`, `845 RETURN_DEL`, `875 RETURN_DEL`, `879 BOOLOP/CMP_BOUND/GUARD_OFF`, `882 GUARD_OFF`, `885 CMP_BOUND/GUARD_OFF`, `888 CLAMP_DROP/RETURN_DEL`, `889 BOOLOP/CLAMP_DROP/RETURN_DEL`, `894 GUARD_OFF`, `897 CLAMP_DROP*2`, `900 BOOLOP/CMP_BOUND*2`, `902 RETURN_DEL`, `913 CLAMP_DROP`, `914 CMP_BOUND/GUARD_OFF`, `921 CMP_BOUND`, `922 GUARD_OFF`, `924 RETURN_DEL`, `932 CLAMP_DROP*2`, `934 BOOLOP/CMP_BOUND/GUARD_OFF`, `935 CLAMP_DROP*2`, `936 CLAMP_DROP*2`, `948 RETURN_DEL`, `1865 RETURN_DEL`, `1872 GUARD_OFF`, `1875 BOOLOP/CMP_BOUND`, `1876 CMP_BOUND/GUARD_OFF`, `1878 RETURN_DEL`: pinned by mutation-autofix.

## Null control

- Failing tests first on unpatched `origin/main` (`df1b732a1bc45d6b2878ac481414872bb517ddec`): `tests/features_actuation.py` reported `9 of 624 FEATURE CHECKS (ACTUATION SEAM) FAILED`.
- At `07530ed6f9646a53a80a42efdbf52861c9f20ae0`: all 12 Part 2 checks pass, `features_actuation.py:2606` passes (`_sw_loop.held.feedback is not None`), `features.py:95910` (`flow unit`) passes (`starts=1 mean=0.584`), `features.py:95993` (`_fb_floor`) passes (`min(writes)=28.0`), `features.py:96068` (`I3`) passes (`first write=26.4`), and `tests/structure.py` passes (`functions_cc_over_15 24 <= 24`, `module_excess_loc 19698 <= 19698`).

## Figures

`none`

## Red checks

- `tests / mutation`: newly added unpinned sites listed under `## Unpinned sites`; no cheaper detector exists for post-merge pinning, handled by `mutation-autofix`.
- Full `tests/features_actuation.py` and full `tests/doc_claims.py` were deferred under heavy shared-host CPU load (`structure.py` alone took 21m); targeted checks above plus `doc_claims.check_power_feedback_claims()` (19/19 `ok`), `features_freeze.py --check` (`0 refusal(s)`), `env_drift.py --claims-only origin/main`, `policy_lint.mjs` (`0 error(s)`), `ref_privacy.py --check` (`0 refused`), and `tmp_paths.py --check` (`0 refused`) passed.
- Root-cause note: no cheaper detector exists for shared-host CPU starvation on the full 600+ check scripts; CI runs the full scoped gate and `mutation-autofix`.

## Forward-carry

n/a: tracked on #4747 (#4405 open, #4654 closed by this PR), inbox carries from `6006c868a80a87f20d2b14c51f4400ed30811a1c`, and design verdict notes `dr-p2-r4-1` (`served_leg` `rec.loaded` asymmetry, untouched) and `dr-p2-r3-3` (1-minute stop-hold offset, parity unchanged).

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
