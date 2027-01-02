Fix review: request-changes 22d6a213f683e595dd8dc0ce8a57decf6fd26566

Reviewer: second independent adversarial review (Antigravity, detached worktree at `22d6a213f683e595dd8dc0ce8a57decf6fd26566`, merge base `463533c559bff0b71d7bbfaf04ce4f56f1624565` with `origin/main` at `5d4513b465e22e06619aaa85cc5be2b5debe917a`).
Seat: no session id (Antigravity independent reviewer).
Docs: `README.md:742` updated for withheld advisor view, half-hour kept frequency, and step power limit | `frequency.*recommend`, `recommended.*freq`, `watchdog.*diverg`, `shows no frequency`, `last one planned` across `README.md`, `docs/`, `strings.json`, `translations/` | `README.md:742` omits or conflicts with F1, F3, F6a, and F6c below; `docs/configuration.md:798` stays consistent (less detailed).

## Blocking findings

### F1 — Frequency watchdog is blinded while `barred` (regression vs base)
- **Where:** `custom_components/heatpump_optimizer/coordinator.py:7677-7680`, `custom_components/heatpump_optimizer/pump_arbiter.py:1811-1814`.
- **Defect:** `_command_frequency()` still actively writes `min(kept, limit)` to `number.freq` while `barred` is `True` (updating `commanded` and setting `grace = True`), yet `_observe_frequency()` sets `watch_active` from `planned_draw_runs(pump_arbiter.served_kw(...))`. Because `served_kw()` returns `0.0` whenever `barred()` is `True`, the watchdog never accumulates strikes against a stuck/ignoring register while the pump is in the other duty, leaves `grace = True`, and resets any prior strikes to `0` on a single barred tick.
- **Repro (`logs/repro_all.py`, `F1_watchdog_blind_while_barred`, `logs/repro_all.log`):**
  - Setup: `dssss`, `room=(4.0, 1.6, 1.6, 1.6, 1.6)`, mode select stuck in `DHW`, last cycle's `_pump_signals` held `HEAT` (`mode_owned=True`), hardware ignores writes and reports `80.0 Hz`.
  - Base (`463533c559`): wrote `30.0 Hz` at `m=15`; `m=21` `strikes=1`, `m=27` `strikes=2`, `m=33` `strikes=3`, `tripped=true`, `mode="observe"`, `fallback=true`.
  - Head (`22d6a213f6`): wrote `32.0 Hz` at `m=15`; `m=15,21,27,33,39` all stayed `strikes=0`, `grace=true`, `tripped=false`, `mode="control"`, `fallback=false`. Starting from `strikes=2`, one barred tick dropped `strikes` to `0`.
- **Required:** Feed `watch_active` from whether frequency control is actively commanding a running pump (not `served_kw()` zeroed solely by `barred()`), or distinguish "no write / idle" from "actively wrote a clamped/kept Hz to a running pump".

### F2 — `FrequencyWatchdog.reset()` does not clear `last_due` (unlike `stand_easy()`)
- **Where:** `custom_components/heatpump_optimizer/freq_control.py:421-424` vs `460-464`, `custom_components/heatpump_optimizer/coordinator.py:7670`.
- **Defect:** `stand_easy()` clears `self.last_due`, while `reset()` (called when acknowledging a watchdog stand-down via `observe` or removing `compressor_freq_entity`) clears only `commanded`, `strikes`, `tripped`, and `grace`. Re-arming `control` within `FREQ_KEPT_STEPS` (2 plan steps) writes the stale pre-trip / pre-entity-change `last_due[duty]` even though `commanded` is `None`.
- **Repro (`logs/repro_all.py`, `F2_reset_keeps_last_due`, `logs/repro_all.log`):**
  - Head (`22d6a213f6`): after writing `40.0 Hz` in `DHW`, tripping `_freq_fallback`, switching to `observe` (`_observe_frequency()` runs `reset()`), `commanded_after_reset=null` yet `last_due_after_reset={"DHW": 40.0}`; re-arming `control` at `m=15` in a `space` step (`1.5 kW`) with the pump in `DHW` immediately writes `40.0 Hz`. By contrast, `stand_easy()` yields `after_stand_easy_due=null`.
- **Required:** Clear `self.last_due` in `reset()` (and consider clearing on explicit `control -> observe` transitions without a trip).

### F4 — `pump_arbiter._duties()` discards `cool` and `COOLDHW`, writing heating/DHW frequencies while the pump is live in Cooling (regression vs base on `dhw_in_Cooling`)
- **Where:** `custom_components/heatpump_optimizer/pump_arbiter.py:1833-1835`, `custom_components/heatpump_optimizer/coordinator.py:7678, 7718, 7759`.
- **Defect:** `_duties()` reads live `pump_mode.shown(_slot_state(inp, "mode"), signals, strict=True).key`, then filters to `single.values()` (`"heat"`, `"DHW"`), turning `"cool"` and `"COOLDHW"` into `""`. Because `cooling_mode(inp)` makes `_mode_for(inp, served)` return `None`, `_duties()` returns `("DHW", "", "")` or `("heat", "", "")`, so `barred()` returns `False`.
- **Repro (`logs/repro_all.py`, `F4_cooling_not_barred`, `logs/repro_all.log`):**
  - Mid-cycle transition to `Cooling` while last cycle's `_pump_signals` held `HEAT` (`mode_owned=True`):
    - `dhw_in_Cooling`: base (`463533c559`) `split=[0.0, 0.0]`, `served_kw=0.0`, `view_hz=null`, `writes=[]`; head (`22d6a213f6`) `split=[0.0, 2.0]`, `barred=false`, `served_kw=2.0`, `view_hz=40.0`, `writes=[40.0]`.
    - `space_in_Cooling` / `space_in_CoolDHW`: head reads live `Cooling` / `Cooling + DHW` yet returns `barred=false`, `view_hz=30.0`, `writes=[30.0]` (same write as base, which did not check the live mode).
- **Required:** Treat a live `cool` mode as barring both `heat` and `DHW` draws, and `COOLDHW` as barring `heat` draws (not `DHW`).

### F5 — `pump_arbiter._duties()` mutates the live `duty_switch` record via `_effective(rec, ...)`
- **Where:** `custom_components/heatpump_optimizer/pump_arbiter.py:1828` (compare line 1830 which passes `copy.copy(rec)` to `_served`).
- **Defect:** `_duties()` documents *"read on copies of what the pass latches"*, and `tests/features_actuation.py` asserts *"and reading it latches nothing"* (checking only `order`, `charge_kw`, `kept_at`, `observed_keep`, `dhw_since`). Line 1828 passes the live `rec` to `_effective()`, whose `duty_switch.note_charge(rec, ...)` mutates `charge`, `charge_peak_c`, `run_open`, and `run_step` — even when `fault_hold` has suspended arbitration passes and `note_supply`'s `kept()` calls `barred()` every minute.
- **Repro (`logs/repro_all.py`, `F5_barred_mutates_rec`, `logs/repro_all.log`):**
  - Head (`22d6a213f6`), with `faulted=true`: before `barred()`, `charge=null`, `charge_peak_c=null`, `run_open=null`, `run_step=null`; after `barred()`, `charge=false`, `run_open=true`, `run_step="2026-01-10T06:15:00+00:00"` (`mutated=true`).
- **Required:** Copy `rec` once in `_duties()` before passing it to `_effective()` and `_served()`, and include `charge`, `charge_peak_c`, `run_open`, and `run_step` in the test snapshot.

### F7 — `lead_kw()` and `_step_writes()` re-run `apply()` and the 5-writer tail every minute when `pump == serves != step` (regression vs base)
- **Where:** `custom_components/heatpump_optimizer/pump_arbiter.py:1852-1854, 2058, 2087-2088`.
- **Defect:** `if step and {pump, serves} - {"", step} and not holds(coord.entry, "arbiter_write:mode"):` runs `_lead_mode()` and `apply()` even when `pump == serves` (the pump is already in the exact mode the arbiter chose, e.g., a cold-tank `power_sweep`, a minimum leg, or a held disinfection), and returning `barred=True` keeps `held.step_pending=True`, causing `_step_writes()` to re-run all 5 writers of `_async_step_tail` every minute.
- **Repro (`logs/repro_all.py`, `F7_power_sweep_cold_tank_repeat`, `logs/repro_all.log`):**
  - 6 minutes of a cold-tank `power_sweep` (`tank=40.0`, `dhw_start_hysteresis_k=5.0`, `_sweep_tank_cold=[true]*6`):
    - Base (`463533c559`): `apply=1`, `tail=1`, `pending=[false]*6`.
    - Head (`22d6a213f6`): `apply=8`, `tail=7`, `barred=[false, true*5]`, `pending=[true]*6`.
- **Required:** Only trigger `apply()` in `lead_kw()` when `pump != serves` (a correction is actually owed), and avoid holding `step_pending=True` solely for an intentional `pump == serves != step` hold (or document/bound the tick rate for the remaining writers).

## Non-blocking notes (carry before or after repair)

- Note: contract: **F3 (`dhw_room_kw == 0.0` overridden by `max(kw, room)`)** — `pump_arbiter.py:1858-1859` computes `max(kw, inp.params.max_electrical_power if room is None else room)`. `dhw_charges.py:288` defines `dhw_room_kw` as *"The most hot water may draw in each step under the bounds of a solve, kW; 0 where one of them forbids it."* In `logs/repro_all.log` (`F3_dhw_room_zero_raises_freq`), on a `space` step (`1.5 kW`) with `dhw_room_kw=0.0` and `commanded=20.0 Hz`, base wrote nothing while head raised the pump in `DHW` from `20.0 Hz` to `30.0 Hz`. `tests/features_actuation.py` `_fk_limits` explicitly expects `30.0` for `room=(4.0, 0.0)`, so this appears deliberate to avoid `recommend(0.0) -> None`, but it is in tension with `README.md:742` (*"never above the power limit of the step now running"*). Carry: R13-FREQ-SPLIT.
- Note: edge-case: **F6a (`both` step combined draw leaks into `last_due[DHW]`)** — During a `both` step (`3.5 kW` -> `70.0 Hz`) served in `DHW`, `due()` writes `70.0 Hz` to `last_due["DHW"]`, so a following `space` step (`1.5 kW`, `room=4.0`) while still in `DHW` receives `70.0 Hz` instead of DHW's own `40.0 Hz` (`logs/repro_all.log`, `F6_last_due_edges`). Carry: R13-FREQ-SPLIT.
- Note: edge-case: **F6b/d (`last_due[step]` mutated unconditionally)** — `due()` stores `last_due[step]` before checking `step_bounds`, `hz_min > hz_max`, rate limit, `arm()`, or `send()`. On a stale `step_cut` crossing a boundary it writes key `""` (`b_last_due_on_stale_step_cut={"": 30.0}`); on inverted `step_bounds` (`min=20, max=21, step=5.0`) `commanded` stays `null` yet `last_due={"DHW": 21.0}` (`logs/repro_all.log`, `F6_last_due_edges`). Carry: R13-FREQ-SPLIT.
- Note: edge-case: **F6c (expired `last_due[duty]` falls back to `self.commanded`)** — After `FREQ_KEPT_STEPS=2` steps, `due()` falls back to `self.commanded`, which may be the other duty's frequency (`c_heat_hz=60.0` -> `c_after_dhw_expire_in_dhw=44.0` clamped to `room=2.2 kW`), in tension with `README.md:742` (*"only within half an hour of the step that planned it"*). Carry: R13-FREQ-SPLIT.
- Note: test-gap: **F8 (read-only sensor fixture carries `options`)** — `pump_mode.shown(..., strict=True)` returns `None` for a real `sensor.pump_mode` reading `"DHW"` without an `options` attribute (`barred_when_sensor_reads_DHW=false`), matching `pump_signals.py:546`, whereas `_fk_day` in `tests/features_actuation.py` sets `attributes={"options": list(options)}` on `"sensor.pump_mode"`, so the test covers a select-like entity rather than a plain HA sensor. Carry: R13-FREQ-SPLIT.
- Note: conflict: `git merge-tree --write-tree origin/main 22d6a213f683e595dd8dc0ce8a57decf6fd26566` exits `1` with conflicts in `tests/closures.json` and `tests/structure_budgets.json` (both moved on `origin/main` since `463533c559`). See `logs/merge_tree_origin_main.log`. Carry: R13-FREQ-SPLIT.
- Note: metadata: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched; `git diff 463533c559...origin/main -- dev/governance/roles/` is empty; `tests/structure_budgets.json` moves only downward (`class_excess_loc` 13916->13905, `max_class_loc` 5408->5397, `module_excess_loc` 16581->16573, `seam_cut_total` 302->299). See `logs/metadata_checks.log`. Dismissed: no raise or version touch.

## What was run
- `python3 logs/repro_all.py --base <base-tree> --head <head-tree>` -> exit `0`; output in `logs/repro_all.log`.
- `dev/audit/harnesses/r13_freq_split.py` 9-arm comparison (`taken(base)`, `taken(head)`, `taken(head, ("--all",))`, `taken(head, ("--hz",))`) -> exit `0`, elapsed `124.4s`; `wrong_follows=0`, `wrong_late=60`, `wrong_never=270`, `wrong_person=0`, `wrong_turned_cool=255`, `moved_learned=0`, `map_off_hz=0.00`, `moved_null=0`, `seen=6`; output in `logs/r13_freq_split_arms.log`.
- `git merge-tree --write-tree origin/main 22d6a213f683e595dd8dc0ce8a57decf6fd26566` -> exit `1` (conflicts in `tests/closures.json`, `tests/structure_budgets.json`); output in `logs/merge_tree_origin_main.log`.
- Metadata & role-diff checks -> exit `0`; output in `logs/metadata_checks.log`.

## What was not run
- `tests/features_actuation.py` (timed out at 60s on Mac; see `logs/features_actuation_timeout.log`).
- `dev/audit/harnesses/r13_freq_split.py --houses` (32-house matrix skipped to stay within local Mac budget).
- Full CI gate, mutation table / targeted mutant re-runs, `env_drift.py --all`, `carry_audit.py check`, `loop_ledger.py --propose-cause`.
