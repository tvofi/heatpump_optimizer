# R12-OWNER-ASSISTANT-GUIDE — Part 2: Suggested figures from sensor data

Size **S** design note (no production code, no pull request). Base: `origin/main` at `d8f38327b87267b91f14ac81d5583ce166e986e0`; approved Part 1 design `refs/heads/design/r12-owner-assistant-guide` at `697059b1e85de4443816475bd2e49aaa11990607`; Part 1a handoff `refs/heads/handoff/r12-owner-assistant-guide-1a` at `70802c113d32726e3641e9a1dd43fa542d0e7a16`. Owner rulings: tvofi, 2026-12-25 (`dev/programme/RULINGS.md` — suggest figures "if possible and truly helpful"; AI only where no simple mechanical check works; no setup worse; simple and general, no special-case constants).

**Decision.** Build click-to-take-over suggestions for **4 settings**, all reusing existing learners or Part 1a's `setup_check` verdicts (no second estimator, no model, no new store). **Refuse** every other setting, with the measured error or identifiability limit below. Nothing is written until the user clicks; no AI/model job remains.

## 1. Owning seam and shape

- **Owner (pure):** `custom_components/heatpump_optimizer/setup_check.py` (added by Part 1a) gains one pure helper `suggested_figures(evidence, verdicts, live_rows, current) -> tuple[Suggestion, ...]`. `Suggestion(key, measured, entered, unit, step, source, direction, why_refused="")` is frozen. No coordinator import, no new estimator, no new recorder query, no new store field.
- **Caller (UI & write):** `custom_components/heatpump_optimizer/setup_page.py` renders each actionable row on the **Page of outcomes** (Part 1 section 1) as `"measured x, you entered y"` with a single take-over button; refused/unready rows show status only (no button). Clicking writes **only** that key to `entry.options` (rounded to its `config_flow.py` widget step), triggering normal entry reload: `draw_range.observe` clears its window/latch when `config` changes, `coordinator._reanchor_heat_loss` (`zone_learning.reanchored`) re-anchors `house_heat_loss_scale` while preserving effective UA, and `setup_check`'s verdict id rotates. Do **not** call `coordinator.async_update_thermal_params` (it resets `scale = 1.0`, `samples = 0` without preserving rounded effective UA).
- **Data flow:**
  `setup_check.review` verdicts + `ModelStatusSensor` published rows (`pump_max_power`, `pump_min_power`, `house_heat_loss_effective`, `house_heat_loss_scale`, `house_heat_loss_samples`, `cop_observability`) + `entry.options` -> `setup_check.suggested_figures` -> Outcomes page -> user click -> `entry.options[key] = rounded`.

**Every rule and constant added (reason; without it):**
1. **Reuse `draw_range.AGREE_TOLERANCE` (`0.15`), applied *after* rounding to the `config_flow.py` widget step (`0.5 kW`, `1 °C`, `0.01 kW/°C`):** suppresses noise and no-op offers (without it: a right 6.0 kW pump at 6.13 kW (+2.1%) offers a change, and 1.15 kW rounded to 1.0 kW could re-offer the stored value).
2. **`samples >= round(4 / fabric_learning.HOUSE_LOSS_ALPHA)` (`200`, 98.2 % of EWMA walk traversed):** `house_loss_converged` (`50` samples, 63.2 %) still carries `+43.5 %` error at `0.5x` and `+89.1 %` at `0.35x`; `200` brings `0.5x` to `+6.6 %`, `2.0x` to `-1.8 %`, `2.5x` to `-2.2 %`.
3. **`measured_heat or cop_sensor` guard on `house_heat_loss_coefficient`:** without it, a `+-20 %` COP error biases UA by `-15.3 % / +21.6 %` and a click permanently writes that biased UA into the setting (later adding a heat meter voids `scale` back to `1.0`, keeping the biased base).
4. **`HOUSE_HEAT_LOSS_SCALE_MIN < scale < HOUSE_HEAT_LOSS_SCALE_MAX` on `house_heat_loss_coefficient`:** a pinned scale is routed to Part 1's `building` answers question instead of overwriting UA blindly.
5. **Upward-only raw p99 on `heat_pump_max_power`, guarded by Part 1's `not heater_unseen or heater_metered is False`:** raw p99 reads `-37.8 %` in mild weather and `-27.1 %` in summer; an unflagged 3 kW heater reads `+51.6 %`. Downward offers come only from `draw_range.DrawRange.learned_max_kw` (ceiling probe/sweep).
6. **Raise-only `draw_range.floor_kw` on `heat_pump_min_power`, never raw p10:** raw p10 reads `+185.4 %` in cold weather and `+111.1 %` when entered too high.

## 2. Measured error against known truth (build vs refuse)

Reproducible via `PYTHONPATH=tests/hastub:custom_components:tests python3 spike/measure_figures.py` (exact output in `spike/measure_figures.txt`). Zero-noise null controls: `dhw_cooling_rate` `0.0 %`, `house_heat_loss_coefficient` `+0.0 %`, `lower_floor_heat_loss` `+0.0 %`, `dhw_daily_consumption` unit math `100.0 / 100.0 L/d` (`0.0 %`; cycling test skips 14 % in reheat), `sysid` UA `-0.0 %` / total mass `-0.0 %`. Synthetic test houses only; recorded installs remain to be checked locally by Part 1's replay seat before release.

### BUILD (4 settings)

| setting (`config_flow.py` step, range) | reused source | error on right & wrong entries | take-over guard & direction |
|---|---|---|---|
| `heat_pump_max_power` (`0.5 kW`, `1-20`) | `setup_check.power` p99 (upward); `draw_range.learned_max_kw` (downward) | Raw p99 cold: right `+2.1 %`, entered half `3.0` (latched out of `draw_range`) `+2.1 %`, entered double `12.0` `+2.0 %`, on/off `4.0` `+5.6 %`; mild `-37.8 %`, summer `-27.1 %`, unflagged heater `+51.6 %`. Ceiling store: cold `+1.4 %`, on/off `+0.5 %`, mild `-10 %` cap `-9.9 %`, `-25 %` cap `-24.7 %` | Up: only `not heater_unseen or heater_metered is False` and `p99 > 1.15 * entered`. Down: only `learned_max_kw` (`>=12` samples, `<45 d`, uncontradicted, `not plan_writes_power`), labelled outdoor-capped in mild weather |
| `heat_pump_min_power` (`0.5 kW`, `0-10`) | `draw_range.floor_kw` (`pump_min_power.learned_min_kw`) | Mild, entered `0.5` vs true `1.2`: `1.15 kW` (`-3.8 %`); right `1.2`: `None`; high `2.5`: `None`; cold (true `1.2`): `None`; on/off `4.0`, entered `1.0` (low asks): `3.94 kW` (`-1.5 %`). Raw p10 cold: `+185.4 %`; high: `+111.1 %` | Raise-only (`update_floor`); silent when `plan_writes_power` or `floor_kw is None`; step `0.5 kW` rounds `1.15 -> 1.0`, suppressed if rounded == entered |
| `heat_pump_max_outlet_temp` (`1 °C`, `40-85`) | Part 1a `setup_check.outlet_limit` (`max(top)`, `>=4` runs) | Ceiling-limited (true `55`, set `60`): `55.1 °C` (`+0.1 °C`) clean, `55.2 °C` (`+0.2 °C`) with `1.5 °C` ramp gap; not limited (true `65`, set `55`): silent | Requires DHW, `dhw_temp_entity`, `pump_supply`, duty/single-duty mode, `dhw_setpoint_entity`; click clears old `outlet_limit` issue |
| `house_heat_loss_coefficient` (`0.01 kW/°C`, `RANGE_HOUSE_HEAT_LOSS`) | `house_heat_loss_effective` (`fabric_learning`) | 90 d (`n=5400`, `0.05 °C` noise): right `-0.6 %`, `0.5x` `-0.1 %`, `2.0x` `-0.3 %`, `2.5x` `-0.2 %`, `0.35x` `+0.6 %`, `C_r` `0.5x/2.0x` `+2.7/-2.8 %`, `0.7 kW` people `-8.8 %` legacy / `+1.6 %` joint OLS, `2 kW` stove `-13.8 %` / `+1.7 %`. At `n=50/150/200`: `0.5x` `+43.5/+15.2/+6.6 %`; `0.35x` `+89.1/+33.1/+18.2 %`. Unmeasured COP `+-20 %`: `-15.3/+21.6 %` | Single-zone only (`when=_single_zone`); `n >= 200`; `measured_heat or cop_sensor`; scale unpinned; `|rounded - entered| > 0.15 * entered`; reload re-anchors `scale` via `_reanchor_heat_loss` |

### REFUSE (every other setting)

| setting(s) | reason / measured error against truth |
|---|---|
| `dhw_cooling_rate` | `StandbyCooling` lower-envelope EWMA (`DHW_COOLING_ALPHA_DOWN=0.25`, `DHW_COOLING_ALPHA_UP=0.02`): NULL (0 noise) `0.0 %`, but at `0.1 °C` noise right seed `0.30` reads `0.186` (**`-38.1 %`**, p10/p90 `-50.3/-23.6 %`); wrong room `26 °C` vs `20 °C` **`-42.5 %`**; `0.1 °C` quant **`-30.4 %`**; `0.5 °C` quant **`+161.6 %`** (flat ticks dropped by `DHW_COOLING_RATE_MIN`). Status only; carry bias fix separately |
| `dhw_daily_consumption` | `hourly_profile` is normalized (no volume); `draw_stats` drops heated ticks and out-of-window draws: full-day right inlet **`-26.0 %`** (`100 L/d`, 14 % skipped) / **`-39.5 %`** (`200 L/d`, 45 % skipped); two windows + 20 % outside **`-57.3 %`**; + 25 % overlap **`-57.1 %`** (`350 L/d`: **`-66.6 %`**); inlet `10` vs `4 °C` **`-36.9 %`**; unentered greywater `0.35` **`-50.8 %`** |
| `lower_floor_heat_loss`, `upper_floor_heat_loss` | `zone_learning.fold_splits` (`n=2700`): right `-7.7 %`, wrong `inter_zone_transfer` `0.5x` **`-23.1 %`** / `2.0x` **`+11.1 %`**, `0.5 kW` lower gains **`-21.0 %`**, wrong upper `1.5x` gives `scale=1.42, ratio=0.62` (ratio alone `-38 %`, product `-12.3 %`); no convergence gate (`samples > 0`); upper shares `house_heat_loss_scale` |
| `house_thermal_mass` | `sysid.identify_slab`: NULL returns `C_r + C_s` (**`+50.0 %`** vs `C_r`, `0.0 %` vs `C_tot`). With `0.03 °C` noise every perturbed row is refused (`admit=False`): `C_r 0.6x` **`+136.9 %`**, wrong `C_s/k_s 0.5x` **`+87.5 %`** (UA `-36.9 %`), `2.0x` **`+35.2 %`** (UA `+24.2 %`), COP `1.15x` **`+12.2 %`** |
| `slab_thermal_mass`, `slab_heat_transfer` | Unidentifiable (`sysid.py:573`: "no window separates `C_s` from `k_s` (#942), so the pair is never adopted (#996)") |
| `heat_pump_cop_nominal` (`cop_map`, part-load derate) | Heat-metered clean `-0.2/+0.4 %`, but 10 K unmodelled supply lift **`-16.7 %`**, 15 % unflagged defrost **`-14.6 %`**; without heat meter/COP sensor blind (**`+32.4 % / -19.6 %`**). `_cop_scale` has no anchor to `cop_nominal` (would apply `cop_scale²` on take-over), and `cop_map` bypasses `cop_nominal` |
| `window_area`, `solar_heat_gain_coefficient` | `solar_aperture` learns only `A * SHGC`: `(10, 0.6)` and `(20, 0.3)` give identical residuals; `0.5x` with `0.05 °C` noise reads **`+23.7 %`**; learner defaults off |
| `dhw_inlet_temp`, `dhw_inlet_seasonal_amplitude` | No learner; 10-day snapshot misses annual mean by **`-2.9 °C` (Jan) / `+2.7 °C` (Jul)** at `4 °C` swing; live sensor already overrides |
| `tank_room_temperature` | `buffer_room_temp_entity` overrides the buffer tank only; outdoor buffer `0 °C` vs indoor DHW `20 °C` reads **`-20.0 °C`** |
| `dhw_windows`, `mode_leg_dhw_min_minutes` | Already automatic without a button: empty `dhw_windows` uses `dhw_planner._effective_dhw_windows`; `dhw_approach.Approach` (`7.0` vs `7.0 min`, `0.0 min` error) auto-raises via `duty_legs.entry_rule` |
| `compressor_freq_min_hz`, `compressor_freq_max_hz` | Sensor-only (`CONF_COMPRESSOR_FREQ_SENSOR`), same seasonal censoring as raw power p10/p99, no probe store |
| All other options (`comfort_weight`, weights, volumes, `inter_zone_transfer`, `radiator_power_fraction`, `wind`/`rain`, `pv_efficiency`, `shower_flow_lpm`, `greywater_recovery`, `combi_*`, `wood_*`, `external_heat_*`, `flow_min_lift_k`, `flow_heat_c`, `buffer_cooling_rate`, `cop_scale`) | No physical truth (`ComfortLearner` is preference), no estimator, or no matching option field in `config_flow.py` (`buffer_cooling_rate`, `cop_scale`, `heat_curve` bias). No job left for an AI model |

## 3. D12 combination matrix, null control, and no-setup-worse

Axes from `check_scopes.py --population`, `config_flow.py`, and `tests/plant_cells.py`:

| setup axis / row | `max_power` | `min_power` | `max_outlet_temp` | `house_heat_loss` | reason when silent / as today |
|---|---|---|---|---|---|
| 1-zone, direct / buffer / valve / `slab_shunt` / `two_tank_4way` / `valve_upper_direct_slab` | active | active | active | active | same electrical, outlet and heat-balance laws |
| 2-zone / n-zone (`zone_groups`) | active | active | active | **off** | `_OPTION_FIELDS` has `when=_single_zone`; `lower`/`upper` refused |
| Floor / radiators / fan convectors | active | active | active | active | rules read power, outlet stop, whole-house UA only |
| Modulating / `auto` (`levels_clamped=False`) | active | active* | active | active | *`floor_kw` still observes if `draw_range.config` keyed; never lowers |
| `on_off` (`levels_clamped=True`) | active | active | active | active | `floor_kw` measures fixed draw (`3.94` vs `4.0 kW`) |
| `plan_writes_power` (echo) | up only | **off** | active | active | `solve_band` refuses ceiling store and floor when plan writes power |
| Cooling season / mild shoulder / summer | down: probe only | active if low asks | active (DHW runs) | **off** (`dT < 6 K`) | raw p99 never lowers; `fabric_learning` stops in mild weather |
| DHW off / no `dhw_temp_entity` / no `dhw_setpoint_entity` / no duty or single-duty mode | active | active | **off** | active | `outlet_limit` returns `unchecked` |
| Combi tank (all 3 kinds) / wood furnace / hybrid source | active | active | active (if DHW stops) | active (wood freezes learner) | `external_heat` already freezes `fabric_learning` |
| No power meter (`heat_pump_power_entity` absent) | **off** | **off** | active | active iff heat metered | `power` and `draw_range` need meter |
| Unseen electric heater (`heater_unseen=True`, `heater_metered != False`) | probe only (up **off**) | active | active | active | Part 1 `setup_check.power` guard |
| No heat meter and no `cop_sensor` (`inferred`) | active | active | active | **off** | avoids baking `+-20 %` COP bias into UA |
| `heat_loss_scale` pinned (`0.3` or `3.0`) or `n < 200` | active | active | active | **off** | routes to Part 1 `building` check or waits for walk |
| Actuators (switch / flow / curve / freq), solar, PV, battery, tariff, flow meter | unchanged | unchanged | unchanged | unchanged | no rule reads actuator write kind, tariff, PV or battery |

- **Null control:** with no power meter, no `dhw_setpoint_entity`/duty/DHW sensor, and `<200` heat-loss samples (or no heat meter), `suggested_figures` returns zero actionable rows; plans, goldens, stores, and the D12 bill+comfort+end-store-heat score are **byte-identical**.
- **No-setup-worse (2026-12-25):** before click, every D12 row is unchanged (`dScore = 0.0000`, noise `0.0000`). On click, `house_heat_loss_coefficient` preserves effective UA via `_reanchor_heat_loss`, and `max_power` / `min_power` / `max_outlet_temp` move only under their proven guards (never downward from mild raw p99, never upward from raw p10, never with an unanswered unseen heater). Fixer still verifies before/after across `tests/generality_matrix.py` in an independent plant.

## 4. Alternatives lost, evidence plan, order, carries

- **Alternatives lost:** (1) *Auto-apply measured values* — violates tvofi's click-only rule and risks mild-weather/unflagged-heater changes; (2) *Second estimator (OLS on recorder history for tank cooling or daily litres)* — forbidden by brief and duplicates `StandbyCooling`/`DrawStats`; (3) *Offer `dhw_cooling_rate` from `StandbyCooling`* — `-38.1 %` noise bias and `+161.6 %` at `0.5 °C` quant; (4) *Offer `cop_nominal * cop_scale`* — no re-anchor (`cop_scale²`) and blind without heat meter; (5) *LLM suggestions* — no ground truth beyond sensors (tvofi 2026-12-25).
- **Evidence plan (by file):** `tests/setup_check.py` (new tests: failing first for click-to-take-over, step rounding before `AGREE_TOLERANCE`, all 4 build guards, all refused settings absent, `entry.options` reload re-anchor preserving effective UA, D12 matrix rows above, mutations on each guard/threshold and `n=200`, null control byte-identical); `tests/config_flow_steps.py` (Outcomes buttons, untouched submit writes nothing, 6-language strings, light/dark desktop/mobile render); `tests/golden.py` (unchanged); `tools/audit/archscore/score.py --diff` (expected `>= 0.0000`, no new module).
- **Order, hot files, carries:** after Part 1 (`1a`, `1b`, `1c`) and `R12-OWNER-LEARNED-EDITS` (`#4926`-`#4928`). Hot files: `setup_check.py`, `setup_page.py`, `strings.json`, `translations/*.json`. Note: **not proven here** — recorded-install replay and HA UI rendering of the button.
- Carry: `R12-OWNER-LEARNED-EDITS` — `dhw_learning.StandbyCooling` lower-envelope EWMA (`DHW_COOLING_ALPHA_DOWN=0.25`, `DHW_COOLING_ALPHA_UP=0.02`) biases a right `0.30 °C/h` seed to `0.186` (`-38.1 %`) at `0.1 °C` noise and `0.785` (`+161.6 %`) at `0.5 °C` quantization (NULL 0 noise: `0.0 %`); re-measure Part 2's `dhw_cooling_rate` refusal only after that bias is repaired.
- Carry: `R12-OWNER-ASSISTANT-GUIDE` — Part 2 design note supersedes Part 1 section 7 ("Suggested figures stay undesigned"); fixer adds the 4 click-to-take-over rows on Part 1b's Outcomes page after `1a`-`1c` and `#4926`-`#4928`.
