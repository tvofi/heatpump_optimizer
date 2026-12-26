# Hold the planned level instead of the open-loop target (round 2)

Decision: **adopt the law with main's own upper bound, plus the `#4654` two-leg combined level.**
Base design: `1a89346835fe892db03cc6486d94f29ac043e005` (`refs/heads/design/r12-seam-actuation-feedback-p2-fresh`).
Verdict: `14bff3d6c623a13536d1ba0479d98adb3cbd7d6c` (`refs/heads/design-verdict/r12-seam-actuation-feedback-p2`).
Code read and `spike.patch` base: `origin/main` `d8f38327b87267b91f14ac81d5583ce166e986e0` (includes `#4935` batch F, `#4937` / `handoff/r12-outside-learn-freeze`, `#4940` batch G, and `#4656`). Owner: tvofi. No production code is committed here; `spike.patch` is proof only.

Judgement (tvofi, 25 Dec): one number per row in the independent plant (`bill + comfort + end heat` priced at refill/COP; worse when rising beyond null noise; missed hot water or a broken hard limit is never bought with money). No special-case gate or branch for one test row.

## The rule (one for every house)
`target = T + offset + 1 K/kW * (level - draw)`, rounded up on the entity's step (`lo=rec.w_c`).
- **T**: the controlled temperature: return on a Return unit, supply on a Flow unit (`_controlled_c`). Unread: no loop (tvofi, 25 Dec).
- **level**: the level the heating leg runs at (`_step_kw` -> `duty_switch.heating_level_kw`): `power_schedule[i]` on a single-leg step, **`space + dhw` on a split two-leg step** (`#4654`, `#4656`), floored at `1.1 * low`. Where `level >= top` (on/off), today's target.
- **Bounds (`_feedback_bounds`)**: main's own bounds unchanged — never more than `0.3 K` under `T`, never past a controller cut, limit sensor, or gate (`I2`), and **never over main's `_heat_ceiling_c` or `_space_limit_c`** (the `[base]` cap from `1a89346835` is deleted).
- **3-minute gap drop (restored)**: `if rec is not None and utc_elapsed_seconds(now, rec.seen) > FEEDBACK_WINDOW.total_seconds(): rec = None` (passes skipped by cooling or frost hold drop the run).
- **Start and `pass_origin`**: a stopped pump asks for the start lift, falling back to `base` after `5 min`. `rec.start` resets only on running↔stopped transitions so `pass_origin` advances from `ORIGIN_FEEDBACK_START` to `ORIGIN_FEEDBACK` after 5 min running.
- **offset**: sensor reading vs pump's own, in memory only; moves only when the draw did not follow `ask_k` or the pump stopped, at most `0.3 K` per `5 min`, within `±1.5 K`.

Removed: `_sampled`, `_kept`, `_nudged`, `_note_stop`, `FEEDBACK_RATE_K_PER_MIN`, `FEEDBACK_STOP_MARGIN_K`, and `1a89346835`'s `hi = base` cap.
Architecture score (`tools/audit/archscore/score.py`, `d8f38327b8` → `spike.patch`): **`admissible: true`, `dS: +0.0006`, `rises: []`, `verdict: IMPROVES`** (`coord_footprint 2498 → 2497`, `duplication_copies 3 → 3`).

| constant / rule | reason | without it |
|---|---|---|
| `1.0 K/kW` (new) | proportional feedback; 1, 2, 4 give same cost | no law; 4 adds starts |
| `±1.5 K` offset (new) | largest single-sensor bias handled | broken sensor drifts target unbounded |
| `1.1 * low` (`FEEDBACK_DEADBAND_SHARE`, reused) | pump stops when target falls under its water at floor | more starts at minimum load |
| `0.3 K`, `5 min`, `3 min` window (as main) | existing hysteresis, start programme, gap drop | stops, wind-up on start, stale run after gap |
| main's upper bound (`_heat_ceiling_c`, `_space_limit_c`) | user ceiling and controller limit (`R11-OWNER-FLOWCAP`) | large Flow pumps capped below level (`9303-0` `+0.547`, `12 kW` `+534`, `16 kW` `+6374`) |
| `lo=rec.w_c` ceiling rounding (as `1a89346835`) | avoids rounding below water; beat nearest (`boundn`) on `absdev_kw` and `starts` across 9303/9304 and 14/15 pump sizes | `9304:12` `absdev_kw` nearly doubles (`0.082 → 0.148`), more starts (`1258 → 1288`, `flow 8 kW mcp1` `+0.029` vs `-0.040`) |
| `space + dhw` on split two-leg step (`#4654`) | matches `duty_legs.delivered_space`, `thermal_model.py:4235`, `heat_price.py:107` | Flow/Return/frequency command `s` instead of `s + w` (`0.4037–0.4605` shortfall) |

## Two-leg steps (`#4654`, coordinator ruling 26 Dec)
Re-verified on `origin/main` `d8f38327b8` via `m2_priced_bothstep.py` (`thread_factor=1.000`, `swapins=0`):
- `flow_auto`, `flow_on_off`, `return_auto`, `return_on_off`: 2 split steps, priced `1.1279 kWh`, commanded `0.6726 kWh`, **shortfall `0.4037`** (worst `0.5000`, least `0.3763`, `shoulder,summer_cool`), null space-only `0.00e+00` (67 steps).
- `flow_modulating`, `return_modulating`: 10 split steps, priced `2.1950 kWh`, commanded `1.1842 kWh`, **shortfall `0.4605`** (worst `0.5358`, least `0.3808`, `shoulder,summer_cool`), null space-only `0.00e+00` (68 steps).
- `indoor_*`: n/a (writes room target, no level). `both_partload_overstate=0.0000` (default derate `0.0`; `#4656` already fixed `thermal_model.py:4235`, `heat_price.py:107`, `optimizer.py:1947,5994`).
- **Frequency control**: `coordinator.py:9394,9436,9476` pass `pump_arbiter.served_kw(self, self._commanded_split())`; `_commanded_split()` (`coordinator.py:4430-4453`) zeroes the inactive channel under `mode_observed`, so split two-leg steps send `(s, 0.0)` or `(0.0, w)`.
- **Cure (one owner `pump_arbiter.py`, helper in `duty_switch.py` with zero new module edges)**: `duty_switch.heating_level_kw(result, i, rec, cfg)` reuses `_plan_legs` (and latched `rec.order`) and returns `s + w` iff `len(order) == 2` and `w > 0.0`, else `s`. `pump_arbiter._step_kw` calls it (Flow, Return, `_feedback_on`, `_feedback`); `pump_arbiter._served_split_kw` (called by `served_kw`, keeping `coord_footprint` down) returns `s + w` on an open split two-leg step under Control when `planned_draw_runs(split[0] + split[1])`. Invariant check passed: open tank (`42 < 45`) gives `3.5` on `(2.0, 0.0)` and `(0.0, 1.5)`, `0.0` on `(0.0, 0.0)`, `2.0` on space-only and collapsed both; closed tank (`52 >= 45`) gives `2.0`.

## Verdict's points answered
1. **Flow with supply read & pump sizes (`m5_level.py`, `bound` vs `final` vs `boundn`)**:
   - Verdict's 24 Flow rows (`9303:12 + 9304:12`, `phases 0,15`): `final` (`hi=base`) had `7/5` worse (moving/one price), `9303-0` `+0.547`, `9304-6` `+0.228`, `9303-10` `+0.042`, `9304-0` `+0.030`, coldest `-1.10 K`, `sum_mean -0.857/-1.027`. **`bound` (main's upper bound)** cuts one-price worse to `3` on `9303` (max `+0.012` `9303-11`, `+0.006` `9303-10`, `+0.005` `9303-5`) and **`0` on `9304`**, `sum_mean -3.490/-1.977`, `absdev_kw 0.463→0.164` (`9303`) and `0.467→0.082` (`9304`), coldest `-0.51 K` (main `-0.68 K`), `starts 2152→1258`. Sentence corrected: `1a89346835`'s `hi=base` was not main's bound; keeping main's bound fixes large Flow pumps.
   - Pump sizes `3, 5, 8, 12, 16 kW` (`low=0.25*top`, `lvl=0.55*top`, `step=0.5`, phase 0): on `flow mcp1`, `final` regresses sharply at `8/12/16 kW` (`+0.593`, `+534.457`, `+6374.276`), while `bound` beats `main` on every size (`-0.040`, `-2482.967`, `-6536.279`). On realistic `flow dt5K` (`MCP = 3.5*top/5.0`), `final == bound` on all five (all better than `main`). On `return dt5K`, `final == bound` on all five (`gap 0.06–0.07 kW` for 3–8 kW vs main `1.59–2.34`).
2. **Flow axis in `m6_solver.py` and `radiators/winter_moderate`**:
   - Added `--unit flow`, `--cycle 30|120`, `--settle`, `unread()`, parallel arm forks, and `combi` `m4.Pump.DHW_KW = m4.P_KW`. Coordinator settings match `OptimizationConfig.from_mapping` + `duty_switch.planner_fields` + `FlowCurveBias`. `unread()` prints `dhw_windows` (inert: `dhw_schedule_enabled` off in `tests/profiles.py:112`), `heating_response_hours` (derived presets override), `wood_furnace_enabled` (driven by `burn`), and `hybrid_source_*` (read by `hybrid_source.forecast`).
   - Flow `cycle=120`, `settle=12`, `hours=24`, phase 0: `floor/winter_typical` `0.000`, `floor/winter_moderate` `-0.073`, `buffer/winter_moderate` `-0.003`, `floor_dhw/winter_moderate` `+0.009` (`0.03%`, `dhw 49.3C/0.00h`), `starts 78→68`, `absdev 0.566→0.543`, `under_h 0.00`. Flow `cycle=30`, `settle=12`, `hours=12`, phase 0: all four `0.000`, `starts 33→33`, `dhw 50.0C/0.00h`, `under_h 0.00`.
   - **Flow `radiators/winter_moderate` explained** (`cycle=30`, `settle=0`, `hours=24`, `phases 3,8,18,23`, cell `(0.2, 1.0, 0.5)`): `bound` `+0.065±0.022` (`bill +0.275`, `comfort -0.046`, `end -0.164`, `starts 215→170`, `absdev 0.281→0.263`, `kwh 13.04→13.37`); `boundn` (nearest) `+0.075±0.012` (`bill +0.091`, `comfort -0.011`, `end -0.006`, `starts 215→175`, `absdev 0.281→0.272`, `kwh 13.04→13.17`). At `i=6..10` (`bk=0.48..1.13`, `aim=1.10`), ceiling rounding on the `0.5 K` step lets `bound` ratchet `31.5→34.1 C` (`1.29–1.57 kW`), while `boundn` locks flat at `32.0 C` (`1.25–1.26 kW`) and cuts `bill` (`+0.275→+0.091`), **yet** does not cure cost because both hold `1.1 * low` instead of short-cycling (45/40 fewer starts, unpriced in `m6_solver.py`) and enter the `25.0 C` start lift at `i=88..91`. `cycle=120`, `settle=6`, `hours=12`: both `0.000`. On `m5_level.py --plant radiators --unit flow` (`9303:6+9304:6`, `phases 0,15`), `bound` scores `-6.612/-5.151` (`starts 1671→915`, `absdev 0.650→0.190`). No new rule added.
3. **Start programme on Flow**: `flow_prog3.0` (`bound`, 11 rows, phase 0) improves from `max 0.66` (`3-56`) under `final` to `4/7` worse, **max `0.31` (`3-0`)**, `starts 2267→1793`, `gap 0.48→0.44`. Listed under Decisions.
4. **Enumerated matrix (zero rows handed to the fixer)**: see table below. `combi` fixed by setting `m4.Pump.DHW_KW = m4.P_KW` (tank held `49.9 C / 0.00h` on `winter_moderate` and `49.8 C / 0.00h` on `winter_typical`; previously `33.0 C / 10.08h` with 2 kW default and `28.6 C / 16.7h` in verdict). `slab_shunt` refused unconditionally by `topology_layout_valid` (`const.py:482-494`), so it runs as `single_tank_valve`.

## Matrix
| setup | behaviour | measured |
|---|---|---|
| Return: `floor`, `radiators`, `light`, `heavy`, `buffer`, `buffer_valve`, `two_zone` | the law (`bound`) | verdict + `1a89346835` (none worse at one price); `m6_solver` `cycle=120` `settle=12` `24h`: `floor` `-0.108`, `radiators` `-5.594` (`starts 7→5`), `floor_dhw` `-0.374` (`49.6C/0.00h`) |
| Flow: `floor`, `buffer`, `floor_dhw` | the law (`bound`) | `m5_level` `9303:12+9304:12`: `-3.490/-1.977`, `starts 2152→1258`; `m6_solver` `cycle=120` `24h`: `-0.073`, `0.000`, `-0.003`, `+0.009` (`starts 78→68`); `cycle=30` `12h`: all `0.000` |
| Flow: `radiators` | the law (`bound`) | `m5_level` `9303:6+9304:6`: `-6.612/-5.151`, `starts 1671→915`; `m6_solver` `cycle=30` `24h`: **`+0.065±0.022`** (`starts 215→170`, Decisions 3); `cycle=120` `12h`: `0.000` |
| Flow: `flow`, `off+1`, `off-1`, `lag`, `noise`, `prog1.5`, `prog3.0`, `mcp0.5`, `mcp1.5` | the law (`bound`) | `m5_level` 11 rows, ph 0: `flat` worse `1/3/1/1/1/3/4/5/0`, max `0.04/0.23/0.02/0.04/0.04/0.04/0.31/0.05/-` (`prog3.0`: Decisions 2) |
| Return: `ret_warm`, `off+1`, `off-1`, `noise`, `prog1.5`, `prog3.0` | the law (`bound`) | `m5_level` 11 rows, ph 0: `flat` worse `0/1/1/0/0/0` (`off+1` `4x1` `0.38`, `off-1` `4x1` `0.15`; `gap` `3.86→0.36`, `2.25→0.16`) |
| Pump sizes `3–16 kW` (`flow mcp1`, `flow dt5K`, `return dt5K`) | the law (`bound`) | `bound` beats `main` on all 15 rows; `final` regresses on `flow mcp1` `8/12/16 kW` (`+0.593/+534/+6374`) |
| `two_tank_4way` (no fire / burning 8 kW 17–21h) | the law (`bound`) | no fire (verdict): `-1.751±0.117`, `starts 42→24`; burning (`m6_solver` `cycle=120`, `12h`): `0.000` (`kwh 0.00`) |
| `valve_upper_direct_slab`, `*_dhw` (`radiators`, `buffer_valve`, `light`, `heavy`, `two_zone`) | the law (`bound`) | verdict (`winter_moderate`, Return): `-1.703`, `-3.285`, `-0.202`, `-0.386`, `-0.107`, `-1.314` |
| `combi` (`DHW_KW = P_KW`) | the law (`bound`) | `m6_solver` `cycle=120`: `winter_moderate` `12h` `0.000` (`49.9C/0.00h`), `winter_typical` `24h` `0.000` (`49.8C/0.00h`) |
| `source` (second source) / `solar` (3 kW PV) | the law (`bound`) | `m6_solver` `cycle=120`, `12h`: `source` **`-3.497`** (`starts 1→4`), `solar` **`-5.076`** (`starts 2→1`) |
| `slab_shunt` | unmodelled | `topology_layout_valid` returns `False` (`const.py:482-494`); runs as `single_tank_valve` |
| Split two-leg step (`#4654`): Flow, Return, frequency | `s + w` on `len(order) == 2` | `m2_priced_bothstep`: shortfall `0.4037`/`0.4605` → `0.0000` (invariant test: `3.5` split, `2.0` space-only/collapsed/closed, `0.0` idle) |
| `on_off` / `indoor` / no meter / option off / Observe / Off / comfort / cooling / defrost / boost / experiment / frost | today's (null control) | `desired` and `_feedback_on` return first; `m5_level`/`m6_solver` null controls exact `0` (`0/2`, `0/1`) |
| `flow_unread` (Flow, supply unread) | no loop (`bound` returns `base`) | `m5_level` 11 rows, ph 0: `flat 6/5` max `0.36`, `mov 5/6` max `0.99`, `starts 546→255` (Decisions 1) |

## Decisions
1. **decision: owner.** Flow with supply not read runs no loop (`bound` returns `base`): `6/11` worse at one price (max `0.36`, verdict `7/12` max `0.62`), `starts 546→255`. Conflicts with "no setup worse"; default keeps tvofi's 25 Dec ruling.
2. **decision: owner.** Flow with a `3 kW` fixed-speed start programme (`flow_prog3.0`): `4/11` worse at one price (max `0.31`, down from `0.66` under `final`), `starts 2267→1793`, `gap 0.48→0.44`. Accept under the no-special-case rule (default: accept).
3. **decision: owner.** Flow `radiators/winter_moderate` (`m6_solver`, `cycle=30`, `24h`, `0.5 K` step): `+0.065±0.022` (`0.4%` of `16.46`, `starts 215→170`, unpriced wear). Accept without a radiator- or rounding-specific branch (default: accept; `boundn` gave `+0.075`).
4. **decision: orchestrator.** Small real-solver hot-water deltas (`floor_dhw/winter_moderate` Flow `cycle=120`: `+0.009` of `30.91`, `0.03%`, `starts 11→7`; verdict's fresh Return runs: `-0.035±0.079` and `0.000`). Recommended: noise, do not block.

## Evidence for the fixer
1. **Failing tests first** (`tests/features_actuation.py`): `#4654` (`_map_inputs` and `served_kw` return `s + w` on open split two-leg step, `s` on space-only/collapsed/closed, `0.0` idle); 3-min gap drop (cooling and frost-hold gap resets run, `offset_k` stays `0.0`); `pass_origin` advances `ORIGIN_FEEDBACK_START → ORIGIN_FEEDBACK` after 5 min running; main's upper bound lets Flow write above `base` up to `_heat_ceiling_c` / `_space_limit_c`; `m4_arms.py --arm ret_min15`; null controls.
2. **Harnesses**: `m5_level.py --arm bound` (including seeds 5 and 6), `m6_solver.py --arm bound` (both `--unit return` and `--unit flow`, `--cycle 30` and `120`), `m2_priced_bothstep.py` (expect `0.0000`).
3. **Mutants**: `FEEDBACK_K_PER_KW` sign/size, upper bound (`_heat_ceiling_c`, `_space_limit_c`), `lo=rec.w_c` rounding, `FEEDBACK_WINDOW` drop, `FEEDBACK_OFFSET_K`, `FEEDBACK_START_HOLD`, `len(order) == 2` in `duty_switch.heating_level_kw`, `served_kw` open/closed guard.
4. **Moving pins**: `tests/features.py:66282` (`_feedback_bounds` signature drops `held` and `base`), `tests/features.py:80192` (`D16-s2-04`), `tests/features.py:95950` (`stop_gap_k`), `tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled*`.
5. **Docs/strings in same PR**: `docs/configuration.md:722,902`, `custom_components/heatpump_optimizer/strings.json:901,915`, and `translations/{da,de,en,fi,nb,sv}.json`.

## Carries and limits
- **Shared record**: `handoff/r12-outside-learn-freeze` already merged in `origin/main` `d8f38327b8`; `spike.patch` preserves `held_at` and `interval_from` untouched.
- **`#4747`** stays open (roll-up: `#4405` open, `#4654` closed by this part). **`#4403`** closes; **`#4402`** closes in part (cold return under entity min still draws above booked). Controller-limited pump dismissed per verdict.
- **Limits**: `m5_level` matrix batches ran phase 0 only (so `se=0` flags single-phase noise, e.g. `ret_warm_off+1` `4x1` `+0.38` vs 3-phase `0/11` in `1a89346835`); `m6_solver` `cycle=120` ran phase 0, `12–24 h`, and `combi` had 0 space starts inside the window; `12/16 kW` pump rows hit the `45 C` ceiling on the fixed `0.15 kW/K` house. Seeds 5 and 6 remain untouched for the fixer/reviewer.
