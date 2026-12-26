Design review: revise d3d07bbbeab89109a24387e3f54da35b3f5cff37: ceiling inversion, #4654 default-config mismatch, vacuous m6_solver rows, and multi-phase Flow regressions omitted from Decisions

The round-2 rule keeps `origin/main`'s upper-bound shape, reproduces `results.txt` on the 24 Flow rows and the radiators Flow sweep, passes `archscore` (`dS +0.0006 IMPROVES`, `coord_footprint 2498 -> 2497`), and matches every cited `origin/main` line. It is sent back for four concrete defects verified on Linux.

## Points

1. **`_feedback_bounds` lets `lo` override `_heat_ceiling_c` and `_space_limit_c`.** `spike.patch:280` (`return lo, max(min(highs), lo)`) and `dev/audit/harnesses/m5_level.py:202` raise `hi` to `lo = level - FEEDBACK_DOWN_K` whenever water sits above the ceiling or high limit (e.g., after hot water or when a limit sensor drops). With `spike.patch` applied to `d8f38327b8`, `water=47.0`, `flow_heat_c=45.0`, `space_setpoint_high_limit_c=44.0` yields `bounds=(46.7, 46.7)` and `_feedback out=46.5`, above both hard limits; `origin/main` yields `bounds=(46.7, 44.0)` and `_feedback out=44.0`. This contradicts `design.md:14` ("never over main's `_heat_ceiling_c` or `_space_limit_c`"), `R11-OWNER-FLOWCAP`, and the 25 December ruling ("a broken hard limit is never bought with money"). Wanted: keep `hi = min(highs)` and clamp `rec.w_c` and `_bounded` with `hi` outer (matching `origin/main:907-908,967`) in both `spike.patch` and `m5_level.py`, with a test where `level - 0.3 > min(highs)`.
Carry: R12-SEAM-actuation-feedback
2. **`_step_kw` drops `rec` and `cfg`, breaking `#4654` agreement even on default config.** `spike.patch:124-129` calls `duty_switch.heating_level_kw(result, i)` without `rec` or `cfg`, so Flow/Return/`_feedback_on`/`_feedback` evaluate `duty_legs.DEFAULT_RULE` (`heat_min=0.0, dhw_min=0.0`) and ignore `rec.order`, `rec.learner.split()`, `rec.approach_min`, `rec.solve_before`, and `rec.solve_stopped`, while `_served_split_kw` (`spike.patch:320`) passes `rec` and `EntryConfig.from_mapping(inp.config)`. Default `EntryConfig` sets `mode_leg_dhw_min_minutes=10.0` and `mode_leg_heat_min_minutes=10.0`. Verified with `spike.patch` applied: on `power_schedule=[2.0, 2.0]`, `dhw_power_schedule=[1.5, 1.5]`, `duty_floor_kw=1.0` step 0, `entry_rule` collapses step 0 to `('dhw', 15.0)` so `heating_level_kw(p, 0, rec, ec)` returns `2.0`, whereas `_step_kw(p, now)` returns `3.5`; with latched `rec.order` it diverges both ways (`collapsed_latch`: `2.0` vs `3.0`; `split_latch`: `2.4` vs `2.0`). Wanted: pass `rec` and `EntryConfig.from_mapping(inp.config)` through `_step_kw` (or its callers `_level_kw`, `_feedback_on`, `_feedback`, which have `coord`/`inp`), and add a test covering default `10.0` min leg minimums and latched `rec.order`.
Carry: #4654
3. **`m6_solver.py` evidence is vacuous on Flow `cycle=30`, `combi`, and burning `wood_4way`.**
   - `results.txt:70` / `design.md:46,55` (Flow, `cycle=30`, `settle=12`, `hours=12`, phase 0, all four `0.000`, `starts 33/33`): inspecting the full JSON shows `bound` and `main` had identical `setpoints` and `drawn` on all four because zero qualifying partial-load passes occurred — `buffer/winter_moderate`, `floor/winter_moderate`, and `floor_dhw/winter_moderate` had `nonzero_booked_steps=0` (`sp` stayed at the `25.0 °C` gate; the `5` and `13` starts are synthetic-plant gate starts since `ROOM_C=21.0`, `h=3.0`, `25 - 3 = 22 > 21`), and `floor/winter_typical` booked only `4` steps at `6.0 kW` (`top`, where `_feedback_on` is `False`).
   - `results.txt:72` (`combi/winter_moderate`, `return`, `cycle=120`, `settle=6`, `hours=12`, phase 0): verified `starts main=0 arm=0` (`kwh=29.02`, DHW only, `49.9C/0.00h`).
   - `results.txt:75` (`wood_4way/winter_moderate` burning 8 kW 17–21h, `return`, `cycle=120`, `settle=6`, `hours=12`, phase 0): verified `starts main=0 arm=0`, `kwh=0.00`.
   - Flow `cycle=30` was not run with active partial-load steps on `radiators_dhw`, `buffer_valve`, `buffer_valve_dhw`, `light`, `heavy`, `light_dhw`, `heavy_dhw`, `two_zone`, `two_zone_dhw`, `wood_4way`, `upper_direct`, `combi`, `source`, or `solar` (nor settled on `radiators/winter_moderate`, which ran `settle=0` and returned `+0.065 ± 0.022`).
   Wanted: rows where space heating actually runs below `top` (with `qualifying_passes` reported per row so vacuous `0.000` rows cannot count as coverage) on Flow `cycle=30`, `combi`, and burning `wood_4way`, and fix `m6_solver.py`'s `gate` vs `ROOM_C=21.0` interaction or explain the gate starts.
Carry: R12-SEAM-actuation-feedback
4. **Multi-phase Flow regressions are understated or omitted from Decisions.** Re-running `m5_level.py` (`seen[::23]`, 11 rows, `phases=[0,10,20]`, `arm=bound`):
   - `flow_prog3.0`: `flat=4/7` worse, max `+0.538 ± 0.124` (`3-0`), `first +0.199 ± 0.017`, `4x1 +0.043 ± 0.005`; `mov=4/4` worse, max `+0.548` (`design.md:48,71` reported phase 0 only, max `0.31`).
   - `flow_off+1`: `flat=3/8` worse, `4x1 +0.123 ± 0.054`, `3x3 +0.089 ± 0.031`, `first +0.041 ± 0.015`; `mov=3/7` worse, max `+0.563`. This is not single-phase noise as `design.md:85` states, and is absent from Decisions.
   - `flow_mcp0.5`: `flat=2/5` worse (`3-0 +0.030 ± 0.004`, `first +0.010 ± 0.008`), absent from Decisions.
   - `flow` (nominal): `flat=2/9` worse (`4x1 +0.017 ± 0.014`, `first +0.009 ± 0.005`).
   - `flow_unread`: `flat=6/5` worse, max `+0.319 ± 0.021` (`3-0`), `mov=5/6` max `+0.954` (matches Decision 1).
   - `ret_warm_off+1`: `flat=0/10` (confirms `design.md:85`); `ret_warm_off-1`: `flat=1/10` (`4x1 +0.091 ± 0.033`).
   - Flow `radiators` (`9303:6+9304:6`, `phases 0,15`): `worse=2/2`, `sum_mean=-6.612/-5.151`, with the two one-price worse rows `9304-1` (`+0.082 ± 0.017`, `bill=+0.220 comfort=-0.018 end=-0.119 starts 152->50`) and `9303-2` (`+0.034 ± 0.005`) omitted by name from `results.txt:21`.
   Wanted: run multi-phase on the Flow matrix rows and list `flow_prog3.0` (`+0.538 ± 0.124`), `flow_off+1`, `flow_mcp0.5`, and nominal `flow` one-price worse rows under Decisions with their multi-phase means and standard errors.
Carry: R12-SEAM-actuation-feedback

## Decisions (checked)

- **Decision 1 (`flow_unread`, owner):** evidence holds (`flat=6/5` max `+0.319 ± 0.021`, `mov=5/6` max `+0.954` at 3 phases).
Carry: R12-SEAM-actuation-feedback
- **Decision 2 (`flow_prog3.0`, owner):** update the figure before owner ruling (`max +0.538 ± 0.124` at 3 phases, not `0.31`).
Carry: R12-SEAM-actuation-feedback
- **Decision 3 (Flow `radiators/winter_moderate`, owner):** `design.md:47,72` matches `results.txt:63-64`; include `m5_level` Flow radiators worse rows `9304-1` (`+0.082 ± 0.017`) and `9303-2` (`+0.034 ± 0.005`) alongside `m6_solver`.
Carry: R12-SEAM-actuation-feedback
- **Decision 4 (small real-solver hot-water deltas, orchestrator):** holds for the cited `cycle=120` rows; Flow `cycle=30` `floor_dhw/winter_moderate` was vacuous (Point 3).
Carry: R12-SEAM-actuation-feedback

## Notes for the fixer

- **`_learn_offset` winds up while stopped past `FEEDBACK_START_HOLD`.** In `spike.patch:188-198,252-257`, `_learn_offset` runs before `if not draw:` and `rec.ask_k` is never cleared when stopped. Once the pump has run once, every stopped minute moves `held.offset_k` by `+0.06 K/min` up to `+1.5 K`, even after minute 5 when `_feedback` returns `base`. Verified: `[(1, 37.0, 0.06), (5, 37.0, 0.3), (6, 40.0, 0.36), (15, 40.0, 0.9), (29, 40.0, 1.5)]`. Clear `rec.ask_k` once `waited` expires (or skip learning after the hold).
Carry: R12-SEAM-actuation-feedback
- **`m6_solver.py:363` calls `os.fork()` inside a multi-threaded `fork` pool worker** (`DeprecationWarning: This process ... is multi-threaded, use of fork() may lead to deadlocks in the child`), and `combi`/`wood_4way` average `22.14 s/solve` (444.7 s wall at `--jobs 1` for 2 rows).
Carry: R12-SEAM-actuation-feedback
- **`m2_priced_bothstep.py` is not present on `origin/main` `d8f38327b8` or `d3d07bbbea`**, so its `0.4037`/`0.4605` rows were not re-run directly; `#4654` splitting was tested directly via `duty_legs` and `duty_switch`.
Carry: #4654
- **`const.py` citation:** `topology_layout_valid` spans `const.py:482-492` (`design.md:49,64` cites `482-494`).
Carry: dismissed: line offset is two trailing lines of blank/comment
- **`#4747` remains open** (roll-up for `#4405` and `#4654`).
Carry: #4747

## Checked and confirmed

- **24 Flow rows (`m5_level.py`, `9303:12+9304:12`, `phases 0,15`):** matches `results.txt:11-18` to three decimals (`bound`: `worse=5/3`, `better=15/17`, `sum_mean=-3.490/-1.977`, `starts 2152 -> 1258`, `absdev_kw 0.465 -> 0.124`, `maxroom +0.40/-0.68 -> +0.12/-0.51 K`; `final`: `7/5`, `-0.856/-1.027`, `maxroom -1.10 K`; `null`: `0 of 96 d` nonzero).
- **Pump sizes `3–16 kW` (synthetic `((4,8),(16,8))`, cell `(0.08,1.0,0.5)`, phase 0):** `final` regresses on `flow mcp=1.0` at `8/12/16 kW` (`+0.056`, `+46.856`, `+37.126` flat; `below` worsens vs `main`), while `bound` improves on all three (`-0.027`, `-1.628`, `-1547.269`; `below` improves); `final == bound` on `flow dt5K` and `return dt5K`.
- **Parity (`spike.patch` vs `m5_level.py` `bound`):** `diff=+0.000000` on `9303-0` (`30.2360`, starts `16/16`), `9304-6` (`30.6530`, starts `62/62`), `9303-11` (`10.6010`, starts `20/20`).
- **`_served_split_kw` invariants (mocked `_effective` on `[2.0, 0.0] / [1.5, 0.0]`):** open `(2.0, 0.0) -> 3.5`, `(0.0, 1.5) -> 3.5`, `(2.0, 1.5) -> 3.5`, `(0.0, 0.0) -> 0.0`; closed tank `2.0`.
- **`pass_origin` and 3-min gap drop:** `m=0,2,4` return `feedback_start`, `m=6` returns `feedback`; a 4-min gap resets `rec` to `feedback_start` with `offset_k=0.0`.
- **`m6_solver.py` settings audit and null control:** `SETTINGS ... unread=...` matches `design.md:45` on all 19 setups; Flow `cycle=30` null control: `0 of 4 d` nonzero.
- **`archscore` (`d8f38327b8` -> `spike.patch`):** `spike.patch` applies cleanly; `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2498 -> 2497 +0.0006`).
- **Cited `origin/main` lines and sibling designs:** `thermal_model.py:4235`, `heat_price.py:107`, `optimizer.py:1947,5994`, `coordinator.py:4430-4453,9394,9436,9476`, `tests/profiles.py:112`, `tests/features.py:66282,80192,95950`, `docs/configuration.md:722,902`, `strings.json:901,915`, `translations/{da,de,en,fi,nb,sv}.json`, and `arbiter_record.py` (`held_at`, `interval_from` untouched) all match `d8f38327b8`. `design/r12-seam-actuation-release-r2` has no overlap with `_feedback`, `arbiter_record`, `heating_level`, or `served_kw`.
