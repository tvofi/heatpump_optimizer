Fix review: blocked 64c2335a965ddf3f7ac73ce2fd30f091b376f147 conflict: merges against main 0bba755927 conflict in circulation.py, off_restore.py, tests/features_actuation.py and a triage JSON, and off_restore.async_let_go closing before EVENT_HOMEASSISTANT_STOP breaks circulation.async_stop
pending-ci: gate

Fourth fix review, a delta review: `b9759189e0...64c2335a96` against the verdict at `refs/heads/probe/pre-owner-circulation-planning-b9759189-local` (`df107867`). Head checked: `64c2335a965ddf3f7ac73ce2fd30f091b376f147` (stacked on batch D `4a44a6f34277cbe03b5208247b718418bf136c6e`). Current `origin/main` is `0bba75592750000e6ef6c349aba9be5db8cb853a`.

The code delta removes Part 2 (the told plan and ranking) cleanly and fixes the harness interval defect. Against the older base in `REFUSAL` (`959b258ff49d`), `body_push`'s refusal hid no conflict of this change. Against current `origin/main` (`0bba755927`), however, `0d2b9e35d7` (`R12-OWNER-POWER-SWITCH-ON-STOP`) has landed and creates four new conflicts beyond batch D, including a semantic break in stop-time hand-back.

## Prior findings (b9759189)

| Finding | State |
|---|---|
| 1. Install 969 worse because telling the plan bought heat into a shut tank | **Code resolved; partial replay verified.** `PlannedStop`, `space_flow`, `pump_stands`, `planned_stop`, `planned_stop_of`, `TankStop.begun`, `free_pins` and `abandon_forced_off` are all deleted. On install 969, plant 16, 65 °C, 4-way, 2 h solve interval, 48 h after 24 h settling (with `real_em=False`, plan emitters — see Not checked), `stop` beats `today` by `-1968.535` on `5205.649` (`bill` `9.742 -> 9.742`, `end` `-3.539 -> -2.935`, `limits` `5180.496 -> 3215.828`, `pull` `18.949 -> 14.479`, `missed` `3.633 -> 3.633`, `under` `0.000 -> 0.000`, `peak` `2.521 -> 2.307`, `still` `0.00 -> 42.38`, `starts` `0 -> 9`, `hp` `14 -> 14`). |
| 2. Harness judged at 6 h (`STEP_H`), an interval the product lacks | **Resolved.** `dev/audit/harnesses/r12_circulation_tank_stop.py` now derives `STEP_H = const.DEFAULT_OPTIMIZATION_INTERVAL / 60` (`0.5`), sets `LONGEST_H = 2.0`, restricts `--step` to `(0.5, 1.0, 2.0)`, defaults `--settle 24`, defaults `--hours 48`, and adds `settings`. Verified `settings` on `d12_no_worse/rows.json` (`91d79c73`): `RESULT keys 134 read 99 never 35`. |

## Does `body_push`'s refusal hide anything?

No at `959b258ff49d`, the base named in `REFUSAL`. `git merge-tree --write-tree 959b258ff49d` produces the exact same 14 conflicts for batch D (`4a44a6f3`) and `64c2335a`. `git merge-tree --write-tree 4a44a6f3 64c2335a` merges cleanly (`7d52cda4`). The `REFUSAL` file lists 647 unpinned sites from batch D (matching the 647 list lines in `BODY.md`).

Yes once checked against current `origin/main` (`0bba755927`), which includes `0d2b9e35d7` (`R12-OWNER-POWER-SWITCH-ON-STOP`, absent from `959b258ff49d`): see Blocking item 1.

## Blocking

1. **Conflicts with current `origin/main` (`0bba755927`) beyond batch D, including a semantic break on Home Assistant stop.** `git merge-tree --write-tree 0bba75592750000e6ef6c349aba9be5db8cb853a 64c2335a965ddf3f7ac73ce2fd30f091b376f147` adds four conflicts that batch D (`4a44a6f3`) does not have:
   - `custom_components/heatpump_optimizer/circulation.py` (content)
   - `custom_components/heatpump_optimizer/off_restore.py` (content)
   - `tests/features_actuation.py` (content)
   - `tests/mutation_ledger/survivor_triage/circulation.py/@module.GUARD_OFF.e1433e05.json` (add/add; `0bba755927` already carries this triage entry with an expanded reason naming `tests/typing_ruler.py`)

   The `off_restore.py` / `circulation.py` conflict is semantic: on `0bba755927`, `off_restore.async_setup` registers `async_let_go` via `hass.async_add_shutdown_job` (which runs before `EVENT_HOMEASSISTANT_STOP`) and `EVENT_HOMEASSISTANT_STOP` (`off_restore.py:726-727`), and `async_let_go` sets `held.closing = True` immediately (`off_restore.py:740`). On `64c2335a`, `circulation.async_setup` listens on `EVENT_HOMEASSISTANT_STOP` (`circulation.py:215`), and `circulation.async_stop` calls `command(hass, entry, config, SPACE, True, "Home Assistant is stopping")` (`circulation.py:228`), which calls `if not await off_restore.async_arm(hass, entry, config, pump): return` (`circulation.py:113`). On `0bba755927`, `off_restore.async_arm` returns `False` whenever `held.closing` is `True` (`off_restore.py:437`). A naive merge leaves the space circulation pump off silently when Home Assistant stops.

   To clear: merge `origin/main` (or coordinate with batch D's merge) and order or route the space pump's stop-time hand-back before `held.closing` is set (keeping `async_stop`'s `_standing(entry).alone` rule, or integrating it with `async_let_go`), and add a check exercising both `async_let_go` and `circulation.async_stop` together on shutdown.
   Carry: R12-OWNER-CIRCULATION-PLANNING

## What else was checked

| Item | Result |
|---|---|
| `git diff b9759189..64c2335a` | Deletes Part 2 (`PlannedStop`, `space_flow`, `pump_stands`, `free_pins`, `abandon_forced_off`), renames `_stand_of` -> `_standing`, `_flow_since` -> `_flow`, inlines `begun`, updates docs/translations/tests/harness/ledger |
| Direct unit checks (production symbols) | Passed: `tank_stop` transitions, 30 min wait, frost/floor/fired-store rails, 24 h / 10 min exercise, clock set back; `tank_between` matrix; `fired_store_c`; `read_zones`; `away.delivered_band`; `rooms.highest_target_c`; `learning_freeze.reason`; `circulation._flow`; absence of all Part 2 symbols |
| Delta mutation check (`tank_between` wood-tank clause) | Unmutated OK; 3 of 3 mutations killed (`drop_wood_clause` flips `wood_unmodelled`, `only_not_wood` flips `wood_modelled`, `only_two_tank_modelled` flips `plain` and `100L`) |
| D12 population split (`d12_no_worse/rows.json` at `91d79c73`) | 247 store-behind-valve rows: 185 reached, 62 excluded; 0 excluded rows lack `wood_tank_configured and not two_tank_modelled`; 0 `two_tank_modelled` fired rows lack `wood_tank_top_entity` |
| Matrix row 7 (`Stopper` check) | `ours=False` both as-is and with `wood_tank_top_entity=sensor.w` (`wt=True`, `two_mod=False`, `lay=single_tank_valve`) |
| Install 489 with `--fire` | Plant 16, 30 min, 24 h, 50 °C, 3-way (`real_em=True`, matching `q=143`): `today` = `stop` = `5.3796` (`bill` `2.5050`, `missed` `0.0`, `under` `0.0`, `peak` `0.0`, `still` `0.0`, `hp` `6`) |
| Install 969 | Plant 16, 2 h, 48 h, 65 °C, 4-way (`real_em=False`, plan emitters): `5205.649 -> 3237.114` (`-1968.535`), `hard=[]` |
| `settings` subcommand | `RESULT keys 134 read 99 never 35`, matching `BODY.md` |
| Protected files vs batch D (`4a44a6f3`) | `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, `tests/features_frozen_budgets.json` untouched |
| `tests/structure_budgets.json` | `class_excess_loc`: `15445` (batch D) -> `15426` (`b9759189`) -> `15435` (`64c2335a`, +9 from reverting `free_pins`/`abandon_forced_off` into `HeatPumpOptimizer.optimize`); still `-10` below batch D and `-1002` below `origin/main` (`16437`) |
| Special cases / generality | No row-, season- or seed-specific branches in the diff; limits are user settings, physics (`TANK_LINE_MARGIN_K=3.0`, `buffer_is_store`), wear (`STOP_WAIT_S=1800`, `STAND_MAX_S=86400`, `EXERCISE_S=600`), or unmodelled setups (`combi_tank_active`, `nzone_active`, unmodelled wood tank) |
| Roles drift | `dev/governance/roles/architect-planner.md` only on `origin/main`; `fix-review.md` unchanged |

## Notes

- Note: body-recut: this is the fourth fix review (`0d93479e` -> `ece754ae` -> `b9759189` -> `64c2335a`), where `fix-review.md` owes a `## Re-cut` body. `BODY.md` does not carry `## Re-cut`.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: body-figure: `BODY.md` says `These 676 places are batch D's`, while the `<details>` block and `REFUSAL` both list `647`. `BODY.md`'s `## Mutation proof` and `## Architecture score` still compare against `ece754ae` rather than `b9759189` (claiming the wood-tank clause was added this round, though it was already in `b9759189`), and do not note `class_excess_loc` moving `15426 -> 15435` against `b9759189` (`-10` vs batch D).
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: body-figure: the 7 summer rows where peak rose `> 0.05 K` (installs `653, 657, 975, 977, 979, 981, 983`) are all `two_tank_4way` summer houses already 3–8 K over the soft band top without heat; `BODY.md` correctly notes the band top is a comfort term whose penalty fell 23–60 %, not a hard limit.
  Carry: dismissed: explains existing soft-term metric
- Note: harness-note: `r12_circulation_tank_stop.py` hardcodes DHW draw (`2.2` kW at `06:00–08:30` and `17:00–19:00`) regardless of `dhw_daily_consumption` and `dhw_windows`, though `settings` counts both as read because `ThermalParameters` parses them. Also line 175 short-circuits `stopper.holds(...)` when `space_pump_should_run` is `False`, whereas `circulation.async_drive_space` calls `tank_stop` every cycle. Neither changes the direction of the comparison on `today` vs `stop`.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: matrix-row-7-reason: `matrix row 7` has `wood_tank_configured=True` from `wood_tank_bottom_entity` alone (`thermal_model.py:1144-1146`) and `two_tank_modelled=False` (`single_tank_valve`), so `tank_between` is `False` both as-is and with `wood_tank_top_entity` added; the `b9759189` verdict misstated that bottom-only leaves the wood-tank flag inactive.
  Carry: dismissed: corrects prior verdict wording

## Not checked

Full `tests/features_actuation.py` and `tests/structure.py` timed out at the shell's 10-minute wall-clock limit under host load (16–25 across 4 CPUs). For the same reason, `install 969` at 30 min, 1 h, and plants 11, 12 and 23, `install 969` with `real_em=True` (the harness assigns `real_em=True` on 4-way for odd `q=225`; the cached replay above ran with `real_em=False`, plan emitters), installs 8, 655 and 661, the null control, and the 185-row sweep could not be completed in-session (each solve on `install 969` took 6–116 s under contention; the full `install 969` `real_em=False` pair alone required seven checkpointed runs). Also not run: `tests/golden.py`, `tests/env_drift.py`, `tests/entities.py`, `tools/audit/archscore/`, `tests/mutation_table.py`, and commit red history. The direct unit/mutation scripts and disk-memoized harness wrapper are reviewer scratch scripts and are not committed.

RESULT conflict: 4 conflicts beyond batch D against origin/main 0bba755927 (circulation.py, off_restore.py, tests/features_actuation.py, triage JSON); off_restore.async_let_go sets held.closing before EVENT_HOMEASSISTANT_STOP
RESULT refusal: 14 of 14 conflicts at 959b258ff49d match batch D; 0 hidden there
RESULT install 969 p16 2h 65C 4-way (real_em=False): 5205.649 -> 3237.114 (-1968.535), hard=[]
RESULT install 489 --fire p16 30m 50C 3-way (real_em=True): 5.3796 -> 5.3796 (0.000), still=0.0
RESULT settings: 134 keys, 99 read, 35 never
RESULT tank_between delta mutants: 3 of 3 killed
