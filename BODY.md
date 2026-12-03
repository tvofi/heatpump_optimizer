Roster group R11-OWNER-STATUS-PILL (owner report, tvofi, 2026-12-02): the card's status pill read Idle while the climate entity reported the pump heating. No issue is filed for it.

Cause, reproduced at the merge base `7c9ffb609dca` (and at the brief's `b622014654b3`): the pill reads the plan sensors' `active_now`. `_build_plan_views` computed that from step 0 of the last solve. `climate.hvac_action` reads the live action, which is re-cut at each step boundary (`_cut_action`) and rewritten by boost and the fixed modes. So any republish without a solve, after a step boundary or under boost or a fixed mode, published heating on the climate and Idle on the pill.

Fix: one rule, read by both. `entity.action_heating` is `hvac_action`'s rule (the action's `heat_pump_on`, or `power_normalized` over 0.1), moved out of `climate.py`. `entity.action_heating_channels` gives the per-channel split by passing that switch as `runs` to `thermal_model.channel_heating_steps`, which is the channel line's registered owner. `_build_plan_views(result, action)` publishes `active_now` from the running action, and `_build_data_dict` passes `self._current_action`. `next_slot_start` used to read `active_now` as "slot 0 is running". It now reads the plan itself: does slot 0 start at the plan's first step (`sensor._next_slot_start`)? That answer is the same as the old one at the solve instant, and it does not move with a boost.

The split uses the action's own draws (`power`, `dhw_power`), not `_commanded_split`. `_commanded_split` zeroes a channel the observed pump mode cannot deliver, and `hvac_action` applies no such gate. Reading it would have opened a new disagreement: a DHW-only step on a pump in `heat` mode would show climate heating and pill Idle.

Alternatives considered and not taken:
- Keep the rule in `thermal_model.py`. That priced +28 lines of `module_excess_loc`, a ratchet at zero headroom. `entity.py` already holds `commanded_power_kw`, the shared action reader for the same cannot-disagree reason. It is under `MODULE_LOC_LIMIT`, and it imports the coordinator only under `TYPE_CHECKING`, so the coordinator imports it without a cycle.
- Overwrite `active_now` in `_apply_result_payload`. That leaves the step-0 rule computed and then discarded, which is two rules.
- Drop `active_now` from the plan view and compute it in the sensor. That changes the payload's key set, which golden fixtures and `diagnostics.py` read.
- Compare `CHANNEL_ACTIVE_KW` inside `entity.py`. The P2 registry (`channel_active_kw`) refused it as a second owner of the line. `channel_heating_steps` gained the `runs` argument instead.

Can the step-schedule on-rule and the draw-threshold on-rule still disagree? Not on the pill: `active_now` no longer reads `planned_draws_run`. Its on-rule is the action's `heat_pump_on`, which `plan_step_runs` takes from `heat_pump_on_schedule`, ORed with the power fraction. That is `hvac_action`'s rule by construction. At solve instants, the old rule (step draws through `channel_heating_steps`) and the new one agree on every step of the 24 h fixture solve (Figures). The pill and the climate can still part in one case: the climate heats on the switch while neither channel's own draw is over 0.05 kW. A cut plan step cannot produce that, because a running step asks more than `MIN_RUNNING_DRAW_KW` = 0.1 kW in total, so one share is over 0.05. It is reachable through a boost block on both channels: `boost._zero_blocked` zeroes both draws and leaves `heat_pump_on` as the plan wrote it. There the pill reads Idle and the climate reads heating while no duty is served. The grid below counts that domain.

## Head

`9bed968963be14ebdc21206a903ed98f433b7ea1` is this PR's head. It is `dc7cb92eb193c48b5d5c4cf371c2aacade2618aa` (the record row on 84d4c261dde0bf2206ef92a98ba6c0d32c763fd7, a merge of origin/main `7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c` that `body_push.sh`'s predictor required: `tests/structure_budgets.json` merges only under the local ledger driver) plus a merge of origin/main `1951a954a9f0` (210a85f) and the two autofix commits `c4c95c2` (`ci: pin killed mutants`) and `9bed968` (`ci: re-record closures`). The repair adds no code: it names the closures red below.

## Mutation proof

Deleting the fix, `self._build_plan_views(result, self._current_action)` back to `self._build_plan_views(result)` in `_build_data_dict`, at the head (`git worktree` copy):
- `tests/plan_view.py` exits 1: `status pill past the boundary, step 1 on`, `status pill space boost on an off step`, `status pill hot-water step` and `status pill fixed comfort mode on an off step`, each `('heating', False, False) != ...`
- `tests/card.mjs`: `4 CARD CHECK(S) FAILED`, namely `OWNER-STATUS-PILL parity: past the boundary, step 1 on`, `... space boost on an off step`, `... hot-water step` and `... fixed comfort mode on an off step: the pill reads 'heating' as the climate does`.

Named mutants, `python3 tools/audit/seat/mutant_run.py --spec mutants.json --cmd 'bash -c "PYTHONPATH=tests/hastub python3 tests/plan_view.py && node tests/card.mjs"'` (`SURVIVED NULL` first). All 9 are KILLED: M1 plan views without the action; M2 the split ignores the switch (`runs = [True]`); M3 `channel_heating_steps` ignores `runs`; M4 `_next_slot_start` reads `active_now`; M5 `action_heating` on the switch alone; M6 channels swapped; M7 `> 0.1` to `>= 0.1`; M8 no `action or {}` default; M9 `len(slots) > opens` to `>=`.

Diff arm: `python3 tools/audit/seat/mutant_run.py --diff 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c...HEAD --report-only` with the same command plus `tests/guard_pins.py` drew 23 mutants (`--list`) over the added production lines; none SURVIVED. The first pass's three survivors (`len(slots) >= opens`, a share at exactly `CHANNEL_ACTIVE_KW`, and the `action or {}` default) each gained a killing check in `tests/plan_view.py` (M7 to M9 above).

## Unpinned sites

Each site below is killed by `tests/plan_view.py`, as `prepr.sh`'s diff-mutant step found ("no survivor among the diff's first 40 mutant(s)"). Each is left for `mutation-autofix` to pin under `killed_by` (`ci-autofix.md`).
- custom_components/heatpump_optimizer/climate.py:180 GUARD_OFF: pinned by mutation-autofix. Killed by the rows: the climate never heats.
- custom_components/heatpump_optimizer/entity.py:73 CMP_BOUND: pinned by mutation-autofix. Killed by M7, the rule's value grid.
- custom_components/heatpump_optimizer/entity.py:73 RETURN_DEL: pinned by mutation-autofix. Killed by the grid: no action heats.
- custom_components/heatpump_optimizer/entity.py:89 RETURN_DEL: pinned by mutation-autofix. Killed when `_build_plan_views` reads None.
- custom_components/heatpump_optimizer/sensor.py:1514 BOOLOP: pinned by mutation-autofix. Killed by the next_slot_start check.
- custom_components/heatpump_optimizer/sensor.py:1515 CMP_BOUND: pinned by mutation-autofix. Killed by M9, the one-slot and no-slot plans.
- custom_components/heatpump_optimizer/sensor.py:1515 RETURN_DEL: pinned by mutation-autofix. Killed by the next_slot_start check.

## Null control

The unmodified tree (merge base `7c9ffb609dca`) under the rows harness: the two rows with no step advance and no boost, `solve instant, step 0 off` and `past the next boundary, off again`, agree at both ends. The four rows with a step advance, a boost, a hot-water step or a fixed mode are the ones that part at the base.

At a solve instant the fix changes nothing. For every step of the 24 h fixture solve, cut at that step's start, the old rule and `action_heating_channels` agree on both channels (census in Figures). The census refuses a run where the solve heats on no step, which would make it vacuous. `tests/card.mjs`'s idle rows read idle at both ends.

## Figures

- Rows harness, `$EXPORT/status_pill_rows.py` (out of tree, a seat scratch file) (sha1 `0ce26dc321c2d23f8107fc1af027dd6bff994fff`; the rows block of `tests/plan_view.py` without the post-fix symbols, so it runs at both ends), `PYTHONPATH=tests/hastub python3 status_pill_rows.py`: merge base `7c9ffb609dca` prints `rows 6 mismatched 4` (as did `b622014654b3`); head prints `rows 6 mismatched 0`. A mismatch is a row where `hvac_action == "heating"` differs from (space `active_now` or DHW `active_now`).
- Solve-instant census, `PYTHONPATH=tests/hastub python3 tests/plan_view.py`, line `status pill census`: `steps 96 heating steps 39 parted []`. Rule: `channel_heating_steps` over steps i of the solve, against `action_heating_channels(opt.get_current_action(r, ts_i))`.
- Predicate domain, same command, line `status pill grid`: `actions 240 climate heating 144 residual (heating, no channel over the share) 54 parted 0`. The grid is `heat_pump_on` in {absent, False, True} x `power_normalized` in {absent, 0, 0.1, 0.11, 1.0} x `power` in {0, 0.05, 0.06, 2.0} x `dhw_power` in {absent, 0, 0.05, 0.06}, published through a real coordinator to the real `HeatPumpOptimizerClimate`. `parted` counts a channel heating where the climate does not, or the climate heating with a share over the line and no channel. The 54 residual rows are the switch-on, both-shares-at-or-under-0.05 kW case stated above.
- Seam enumeration for "reads heating now", `git grep -n "active_now" -- custom_components ':!*.md'`, with dispositions:
  - `coordinator.py` `_build_plan_views`: closed here.
  - `sensor.py` `native_value` ("heating now") and `extra_state_attributes` (`active_now`): read the plan view, so now live.
  - `sensor.py` `_next_slot_start`: moved off `active_now` in this diff.
  - `diagnostics.py:278`: echoes the plan view.
  - `payload.py` `SpacePlan`/`DhwPlan`: types only.
  - card `statusPill`: reads the sensor attribute.
  - `git grep -nE "hvac_action|action_heating" -- custom_components`: `climate.py` `hvac_action` now calls `action_heating`. `inputs.py`/`replay_doc.py` read other entities' `hvac_action`, not this one.
- `python3 tests/structure.py`: `ok` on every row. Re-recorded down, with reasons in the commit messages: `class_excess_loc` 17053 -> 17049, `max_class_loc` 7637 -> 7633, `functions_cc_over_25` 7 -> 6 (`_build_plan_views` CC 27 -> 25, `structure.cyclomatic_complexity`), `module_excess_loc` 21808 -> 21806.
- `python3 tools/audit/archscore/score.py --diff 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c HEAD`: `Architecture score: dS +0.0000 NULL`. The first cut read `WORSENS` (`duplication_copies` 11 -> 12, `coord_footprint` 2476 -> 2478). The clone was a gapped-window match between `entity.action_heating_channels` and `coordinator._maybe_run_fuse_advisor`, found with `counters.gapped_clones`. Folding the split's two parallel `float(action.get(...))` parses into one expression removed it, and dropping the coordinator's `space_now, dhw_now` local removed the footprint rise.
- Scoped gate, `GATE_SCOPE=auto GOLDEN_MODE=drift bash tests/run.sh` at the head: `MODE: SCOPED -- 32 script(s) run, 6 scoped out`, `EXIT 0`.
- `tests/features.py` stays at its frozen 106609 lines (`wc -l`). The D8-s1-01 rows (`_ah_active`) now pass the action a solve at `_DB_T0` cuts. Their five verdicts are unchanged.

## Red checks

- `tests / mutation`, predicted by `prepr.sh` step 6d (`ci_predict.py`, mutation arm) on the seven added unpinned sites above. Observed at dc7cb92 (run 47018247999), as predicted; `mutation-autofix` pinned the sites in `c4c95c2` (`ci: pin killed mutants`), and `tests / mutation` is green at the head. The cheaper detector exists and ran before the handoff: that step, at the cost every handoff already pays (about 12 minutes here). The repair is `mutation-autofix`'s pin commit, which `ci-autofix.md` assigns to that job. The four stale `killed_by` pins on removed lines, which the same arm predicted, are deleted in this diff.
- `tests / closures`, observed at dc7cb92 (run 47018247999) and c4c95c2 (run 47028503536): `UNDER-SCOPED: tests/plan_view.py really reads 2 file(s) the committed closure does not list`, `custom_components/heatpump_optimizer/climate.py` and `tests/hastub/homeassistant/components/climate.py`. This diff caused it: the status-pill rows and grid in `tests/plan_view.py` publish through the real `HeatPumpOptimizerClimate`, a new import the committed closure did not list. `closures-autofix` repaired it in `9bed968` (`ci: re-record closures`), and `tests / closures` is green at the head. The cheaper detector exists: `./tests/derive_closures.sh --single tests/plan_view.py`, a Python-lane recording that is sound on Darwin, costing about one run of `tests/plan_view.py`. `prepr.sh` step 6b (`closures_line`) leaves the scoped recordings to CI on a non-Linux seat unless `PREPR_RECORD_CLOSURES=1` is set, so the fixer's prepr did not run it.
- `tests / nightly-status`: grades main's last concluded nightly, not this head. Dispatch run 46965669175 at main `b622014` failed `nightly-ha (stable)` (`FAILED: 2 of 66 checks: ['contract:real_provider', 'run:exit_status']`) and `slow` (`2 of 122 STRESS CHECKS FAILED`); scheduled run 47008881806 at `7c9ffb6` also failed. The diff touches none of the reporter's inputs (`tests/nightly_status.py`, the CI workflows, an existing delivery row), so the red is main's. Clearing it is the orchestrator's, on main.

## Forward-carry

none

## Friction

none

