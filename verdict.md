Fix review: merge 0922c56a7cee3df4e6c514850dfeecb08600fe40
bus-nonce: ade5a3aef540962af0060f9acfab7d3c
pending-ci: gate

Independent adversarial review of PR #4962 (`R12-OWNER-CIRCULATION-PLANNING` Part 1 clean rebuild on `origin/main` `4d5b96bb01332597d49d4138b425ee278c4b6766`) from a detached worktree at `0922c56a7cee3df4e6c514850dfeecb08600fe40`.

First review of PR #4962 (following prior pre-reviews of the earlier #4953 lineage: `0d93479e`, `ece754ae`, `b9759189`, `64c2335a`, `2ccf35eb`).

## What holds

- **Scope and mergeability:** `git merge-tree --write-tree origin/main HEAD` exits `0` (`8e27362546b7c4a9d184192650d073cec689a067`). No batch D / PR #4952 files or ancestry. `dev/governance/roles/` has no diff on `origin/main`. Head stayed at `0922c56a7cee3df4e6c514850dfeecb08600fe40` when re-read before posting.
- **Delta since body head (`e97c9da964`):** `577b0352e2` (merge of `origin/main` `4d5b96bb01`, `tools/ci/selftest_closures.json` only) and `0922c56a7c` (`dev/programme/delivery/4962.md` only); zero `custom_components/` or `tests/` delta.
- **Design and architecture (`design.md` `07e77e49`, `design-verdict.md` `c44fe6bc`):**
  - `pump_schedule.py` stays pure and leaves `space_pump_should_run` unedited; `tank_stop` only adds a stop (`today and not tank_stop`).
  - `tank_between` requires `buffer_is_store`, `CONF_BUFFER_TANK_VOLUME in config`, `not combi_tank_active`, `not nzone_active`, and `two_tank_modelled or not wood_tank_configured`.
  - Tank line reads `buffer_max_temp - TANK_LINE_MARGIN_K` (67.0 C default, never `WOOD_TANK_MAX_TEMP` 95.0 C) on the store warmed by `wood_furnace_on`, `external_heat_entity`, or detected `external_heat`.
  - `away.delivered_band` shares `_planned_fields` with `solve_bands`, covering 96 quarter-hour steps in local tz via `utc_step_starts` and switching back to the configured band at `away_until` (design-verdict Note 1).
  - `learning_freeze.py` refuses `ROOM_AIR`, `SPACE_HEAT`, `METERED_SPACE_HEAT`, `DELIVERED_RATIO`, `COMFORT`, and `OCCUPANCY` on `still`/`mixed`, and `STORE` on `mixed` only; `_unpumped` runs ahead of `REASON_VENTILATION` (design-verdict Note 4). `circulation.observe_flow` reads the pump entity state and `last_changed`, never the command, and stays `None` when `tank_between` is false or no pump entity is configured.
  - `off_restore.py` / `circulation.py` run `before_stop` inside `async_let_go("stop")` after setting `held.closing = True` on `first_stop = reason == "stop" and not held.closing`, bounded by `min(held.let_go_by, now + STOP_WAIT_S / 2)`, with single-use `take_stop` exemption and `_standing(entry).alone` checked before `async_landed` (design-verdict Note 2, resolving the prior `2ccf35eb` shutdown starvation/race blocker).
  - `forget_stop` clears `_Standing` on Off, stale plan, cooling, or restore (design-verdict Note 3), and `_STANDING`/`_FLOWS` are non-persisted `WeakKeyDictionary` records.
  - Actuator refusal release (`fix-review.md` step 16): `tank_stop` ends when any zone drops to `target_c`, within 0.3 K of its floor, outdoor drops below 0 C, fired store exceeds `buffer_max_temp - 3 K` or is unread, after 24 h (10 min exercise run), or on override/Off/stale/cooling/HA stop.
- **Checks run in this seat:**
  - `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (3 budgets strictly lowered: `class_excess_loc 15400 -> 15391`, `max_class_loc 6626 -> 6603`, `module_excess_loc 19719 -> 19710`; 0 raises; no metric gaming).
  - `python3 tests/closure.py no-copies`: PASS (`_flow -> _ent_flow` in `tests/entities.py`, `_standing -> _standing_ids` in `tests/guard_pins.py`).
  - `PYTHONPATH=tests/hastub python3 -u tests/guard_pins.py`: `ALL 658 GUARD PIN CHECKS PASSED`.
  - `PYTHONPATH=tests/hastub python3 -u tests/features_actuation.py`: `ALL 671 FEATURE CHECKS (ACTUATION SEAM) PASSED`.
  - `R12-OWNER-CIRCULATION-PLANNING` slice of `tests/features_model.py`: 2/2 passed (via standalone section runner).
  - Targeted mutation proof (`ev/mutants.txt`): 34 runs, `NULL_CONTROL` `SURVIVED` (`rc=0`), 33/33 mutants `KILLED` across `pump_schedule.py`, `away.py`, `learning_freeze.py`, `off_restore.py`, `circulation.py`, `coordinator.py`, and `rooms.py` (including `tb_drop_wood_clause`, `tb_only_not_wood`, `tb_only_two_tank`, `ms_ceiling_95`, `rw_early_02`, `rw_warmest_not_coldest`, `away_drop_planned_end`, `away_1_step_not_96`, `lf_after_ventilation`, `lf_drop_store_mixed`, `lf_drop_ratio_still`, `lf_drop_comfort`, `lf_drop_occupancy`, `or_closing_after_before`, `or_take_stop_no_discard`, `or_full_wait_before_stop`, `circ_drop_alone_guard`, `circ_drop_for_stop`, `circ_live_outdoor_to_state`, `coord_drop_forget_stop`, `rooms_drop_top_cap`).
  - Deleted mutation ledger pins: all 8 match lines moved/changed by this diff (`away.py:solve_bands`, `circulation.py:command`, 6 `coordinator.py:_async_drive_pumps` lines moved into `pump_schedule.py:space_pump_follows`).
  - Protected files: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt` untouched vs merge base.
  - Harness classification: `dev/audit/harnesses/r12_circulation_tank_stop.py` is registered in `tests/closures.json` under both `inert_reads` lists.
  - Privacy: `ref_privacy.py --check` (`0 refused`) and `ref_privacy.py guard --ref refs/heads/handoff/r12-owner-circulation-planning-p1-r4 --commits HEAD --over origin/main --strict` (exit `0`).
  - Translations/docs: `strings.json` and all six `translations/*.json` (`da`, `de`, `en`, `fi`, `nb`, `sv`), `docs/configuration.md`, and `docs/how-it-works.md` updated.

## Notes

- Note: head-stale: `body-r4.md` names `e97c9da964bba253e80c3154ccd20f0f5abadb97` (35 files, 1437 insertions) while PR #4962 head is `0922c56a7cee3df4e6c514850dfeecb08600fe40` (36 files, 1438 insertions); delta is main merge `577b0352e2` (`tools/ci/selftest_closures.json` only) and `0922c56a7c` (`dev/programme/delivery/4962.md` only).
- Note: carry-missing: `body-r4.md` sets `Forward-carry: none` without restating `design.md` section 7 carries (`ocp-p2`, `ocp-p3`, `ocp-p4`, `ocp-1`..`ocp-5`).
- Note: body-figure: `body-r4.md` omits the full 247-row/185-row `r12_circulation_tank_stop.py` sweep summary (`design-verdict.md` Note 5) and mutant-by-mutant list (citing `features_actuation.py` and the 59 unpinned sites instead). `d12_no_worse/rows.json` (`80b110546be2e613db59dfa0233fe80ed6cfb04c`) is absent from this checkout, so the closed-loop sweep was not re-run in this seat.
- Note: pending-ci: live GitHub check-runs were not queried in this seat (no `gh` access); confirm live CI (including `mutation-autofix` pinning the 59 added unpinned sites, `archscore/gate.py`, `tests/doc_claims.py`, `tests/entities.py`, and full `tests/features_model.py`) before merging.
- Note: not-run: `archscore/gate.py` hit a 10 min wall timeout under shared-VM CPU load inside the combined run after `structure.py` and `closure.py no-copies` passed; left to CI. `tests/features_model.py` full script, `tests/doc_claims.py`, `tests/entities.py`, `tools/pr/ci_predict.py`, and `tests/mutation_table.py` were not re-run here.
