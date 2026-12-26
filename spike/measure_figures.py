#!/usr/bin/env python3
"""Measure error against known ground truth for every candidate setting that
the program's existing learners or sensor history can estimate.

Reuses production modules directly (no second estimator):
  - draw_range.DrawRange (learned_max_kw, floor_kw, observed)
  - dhw_learning.StandbyCooling (async_learn) & DhwProfileLearner / DrawStats
  - fabric_learning.fold_house_heat_loss_step & house_loss_converged
  - accuracy.heat_loss_refit
  - zone_learning.fold_splits
  - sysid.SystemIdentification.identify_slab
  - flow_meter.cop_evidence & cop_scale_step
  - coordinator solar_aperture EWMA covariance/variance formula
  - dhw_approach.Approach
  - setup_check-style power p99 and outlet_limit max(top) (from part 1a)

Run from repository root:
    PYTHONPATH=tests/hastub:custom_components:tests python3 spike/measure_figures.py
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import numpy as np

import harness  # noqa: F401
from heatpump_optimizer import (
    const,
    dhw_approach,
    dhw_draws,
    dhw_learning,
    draw_range,
    fabric_learning,
    flow_meter,
    presets,
    sysid,
    zone_learning,
)
from heatpump_optimizer.accuracy import AccuracySample, heat_loss_refit
from heatpump_optimizer.const import (
    DHW_COOLING_REFERENCE_DELTA,
    HOUSE_HEAT_LOSS_SCALE_MAX,
    HOUSE_HEAT_LOSS_SCALE_MIN,
    SOLAR_APERTURE_ALPHA,
    SOLAR_APERTURE_MAX,
    SOLAR_APERTURE_MIN,
    SOLAR_APERTURE_MIN_IRRADIANCE,
    SOLAR_APERTURE_MIN_SAMPLES,
)
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

RNG_SEED = 20261226
T0 = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)


def _header(title: str) -> None:
    print(f"\n=== {title} ===")


def measure_max_power() -> None:
    _header("1. heat_pump_max_power (kW): draw_range.learned_max_kw & raw meter p99")
    rng = np.random.default_rng(RNG_SEED + 1)
    true_max = 6.0
    true_min = 1.2
    now_s = T0.timestamp() + 10 * 86400

    # A. Ceiling probe store (draw_range.learned_max_kw): 12 samples at ceiling
    for label, noise_kw, season_cap in [
        ("modulating, probe ran, cold (true 6.0 kW)", 0.15, 1.0),
        ("modulating, probe ran, mild (-10% cap)", 0.15, 0.90),
        ("modulating, probe ran, very mild (-25% cap)", 0.15, 0.75),
        ("on/off pump (fixed 4.0 kW)", 0.10, 1.0),
    ]:
        t_max = 4.0 if "on/off" in label else true_max
        dr = draw_range.DrawRange()
        for i in range(12):
            d = float(np.clip(t_max * season_cap + rng.normal(0, noise_kw), 0.5, t_max + 0.5))
            dr.ceiling.append((d, now_s - (12 - i) * 600, draw_range.SOURCE_PROBE))
        got = dr.learned_max_kw(now_s)
        err = (got - t_max) / t_max * 100.0 if got is not None else float("nan")
        print(f"  ceiling_store | {label:46s} | meas={got:.2f} true={t_max:.2f} err={err:+.1f}%")

    # B. Raw meter p99 over newest 20 running hours (80 x 15-min steps), incl. entered too low (immersion latch!)
    for label, entered, load_profile, heater_unseen, heater_metered, noise_kw in [
        ("cold winter, right entry (6.0), no unseen heater", 6.0, "cold", False, None, 0.10),
        ("cold winter, entered half (3.0, latched)", 3.0, "cold", False, None, 0.10),
        ("cold winter, entered double (12.0)", 12.0, "cold", False, None, 0.10),
        ("mild shoulder (peaks 3.6 kW = 60% load)", 6.0, "mild", False, None, 0.10),
        ("summer DHW only (peaks 4.2 kW = 70% load)", 6.0, "summer", False, None, 0.10),
        ("on/off fixed 4.0 kW, entered 6.0", 6.0, "onoff", False, None, 0.10),
        ("cold winter, unseen heater, unanswered", 6.0, "cold", True, None, 0.10),
        ("cold winter, unseen heater, metered=True", 6.0, "cold", True, True, 0.10),
        ("cold winter, unseen heater, user says no", 6.0, "cold", True, False, 0.10),
        ("cold winter, unflagged 3 kW heater on meter!", 6.0, "cold_heater", True, False, 0.10),
    ]:
        t_max = 4.0 if load_profile == "onoff" else true_max
        if heater_unseen and heater_metered is not False:
            print(f"  raw_p99       | {label:46s} | REFUSED (unchecked: heater_unseen)")
            continue
        t = np.linspace(0, 10, 960)
        if load_profile == "cold":
            kw = true_min + (t_max - true_min) * np.clip(0.6 + 0.5 * np.sin(2 * np.pi * t), 0, 1)
        elif load_profile == "cold_heater":
            kw = true_min + (t_max - true_min) * np.clip(0.6 + 0.5 * np.sin(2 * np.pi * t), 0, 1)
            kw[kw > 5.0] += 3.0  # resistive backup kicks in unflagged
        elif load_profile == "mild":
            kw = true_min + (3.6 - true_min) * np.clip(0.5 + 0.5 * np.sin(2 * np.pi * t), 0, 1)
        elif load_profile == "summer":
            kw = np.where((np.arange(960) % 96) < 8, 4.2, 0.05)
        else:
            kw = np.where((np.arange(960) % 8) < 4, 4.0, 0.05)
        kw = np.maximum(0.0, kw + rng.normal(0, noise_kw, len(kw)))
        on_kw = max(0.2, 0.5 * true_min)
        drawn = kw[kw > on_kw][-80:]
        p99 = float(np.percentile(drawn, 99))
        err = (p99 - t_max) / t_max * 100.0
        print(f"  raw_p99       | {label:46s} | meas={p99:.2f} true={t_max:.2f} err={err:+.1f}% (entered={entered:.1f})")


def measure_min_power() -> None:
    _header("2. heat_pump_min_power (kW): draw_range.floor_kw vs raw p10")
    rng = np.random.default_rng(RNG_SEED + 2)
    true_min = 1.2
    true_max = 6.0
    for label, cfg_min, profile in [
        ("mild, true 1.2, entered right (1.2)", 1.2, "mild"),
        ("mild, true 1.2, entered too low (0.5)", 0.5, "mild"),
        ("mild, true 1.2, entered too high (2.5)", 2.5, "mild"),
        ("cold, true 1.2, entered too low (0.5)", 0.5, "cold"),
        ("cold, true 1.2, entered right (1.2)", 1.2, "cold"),
        ("on/off 4.0 kW, entered 1.0 (wide asks)", 1.0, "onoff"),
        ("on/off 4.0 kW, entered 1.0 (low asks)", 1.0, "onoff_low"),
    ]:
        dr = draw_range.DrawRange()
        for i in range(200):
            if profile == "mild":
                ask = float(np.clip(cfg_min + rng.uniform(0.0, 0.3), cfg_min, true_max))
                drawn = max(true_min, ask) + rng.normal(0, 0.04)
            elif profile == "cold":
                ask = float(rng.uniform(3.2, 5.5))
                drawn = ask + rng.normal(0, 0.05)
            elif profile == "onoff_low":
                ask = float(rng.uniform(0.95, 1.15))
                drawn = 4.0 + rng.normal(0, 0.05)
            else:
                ask = float(rng.uniform(1.0, 4.0))
                drawn = 4.0 + rng.normal(0, 0.05)
            dr.observe(max(0.3, drawn), ask, cfg_min, true_max)
        obs = dr.observed()
        p10 = obs[0] if obs else None
        fl = dr.floor_kw
        t_min = 4.0 if profile.startswith("onoff") else true_min
        p10_s = f"{p10:.2f} ({(p10 - t_min)/t_min*100:+.1f}%)" if p10 is not None else "None"
        fl_s = f"{fl:.2f} ({(fl - t_min)/t_min*100:+.1f}%)" if fl is not None else "None"
        print(f"  {label:42s} | floor_kw={fl_s:18s} | p10={p10_s}")


def measure_dhw_cooling() -> None:
    _header("3. dhw_cooling_rate (°C/h at dT=25K): dhw_learning.StandbyCooling")
    rng = np.random.default_rng(RNG_SEED + 3)

    async def noop_save() -> None:
        return None

    for label, true_rate, seed_rate, true_amb, cfg_amb, noise_c, draw_prob in [
        ("NULL: right seed (0.30), noise 0.0 C", 0.30, 0.30, 20.0, 20.0, 0.0, 0.0),
        ("NULL: seed 2x high (0.60), noise 0.0 C", 0.30, 0.60, 20.0, 20.0, 0.0, 0.0),
        ("right seed (0.30), noise 0.1 C, clean", 0.30, 0.30, 20.0, 20.0, 0.10, 0.0),
        ("seed 2x high (0.60 -> 0.30), clean", 0.30, 0.60, 20.0, 20.0, 0.10, 0.0),
        ("seed 2x low (0.15 -> 0.30), clean", 0.30, 0.15, 20.0, 20.0, 0.10, 0.0),
        ("high loss (0.80), default seed 0.30", 0.80, 0.30, 20.0, 20.0, 0.10, 0.0),
        ("low loss (0.15), default seed 0.30", 0.15, 0.30, 20.0, 20.0, 0.10, 0.0),
        ("true 0.30, 15% unheated small draws", 0.30, 0.30, 20.0, 20.0, 0.10, 0.15),
        ("true 0.30, 15% draws, seed 0.60", 0.30, 0.60, 20.0, 20.0, 0.10, 0.15),
        ("true 0.30, room 10 C (entered 20 C!)", 0.30, 0.30, 10.0, 20.0, 0.10, 0.0),
        ("true 0.30, room 26 C (entered 20 C!)", 0.30, 0.30, 26.0, 20.0, 0.10, 0.0),
        ("true 0.30, noisy sensor 0.3 C", 0.30, 0.30, 20.0, 20.0, 0.30, 0.0),
        ("true 0.30, default 0.30, 0.5 C quant", 0.30, 0.30, 20.0, 20.0, 0.0, 0.0),
        ("true 0.30, default 0.30, 0.1 C quant", 0.30, 0.30, 20.0, 20.0, 0.0, 0.0),
    ]:
        quant = 0.5 if "0.5 C quant" in label else (0.1 if "0.1 C quant" in label else 0.0)
        final_vals = []
        at_30 = []
        for _draw in range(10):
            params = ThermalParameters(dhw_cooling_rate=seed_rate, tank_room_temp=cfg_amb)
            sc = dhw_learning.StandbyCooling(lambda p=params: p, lambda **kw: None, noop_save)
            dt_h = 0.5
            k_true = true_rate / DHW_COOLING_REFERENCE_DELTA
            temp = 55.0
            r30 = None
            for step in range(400):
                if temp < 43.0:
                    temp = 55.0
                nxt = true_amb + (temp - true_amb) * np.exp(-k_true * dt_h)
                if rng.random() < draw_prob:
                    nxt -= rng.uniform(0.5, 2.0)  # small handwash/tap draw
                p_obs = temp + (rng.normal(0, noise_c) if noise_c > 0 else 0.0)
                n_obs = nxt + (rng.normal(0, noise_c) if noise_c > 0 else 0.0)
                if quant > 0:
                    p_obs = round(p_obs / quant) * quant
                    n_obs = round(n_obs / quant) * quant
                asyncio.run(sc.async_learn(float(p_obs), float(n_obs), dt_h))
                temp = nxt
                if sc.samples == 30 and r30 is None:
                    r30 = sc.rate
            final_vals.append((sc.rate, sc.samples))
            if r30 is not None:
                at_30.append((r30 - true_rate) / true_rate * 100.0)
        mean_rate = float(np.mean([r for r, _ in final_vals]))
        mean_n = float(np.mean([n for _, n in final_vals]))
        err = (mean_rate - true_rate) / true_rate * 100.0
        p10, p90 = np.percentile([(r - true_rate) / true_rate * 100.0 for r, _ in final_vals], [10, 90])
        s30 = f"{np.mean(at_30):+.1f}%" if at_30 else "n/a"
        print(f"  {label:40s} | n~{mean_n:4.0f} meas={mean_rate:.3f} true={true_rate:.2f} err={err:+5.1f}% [p10/p90 {p10:+.1f}/{p90:+.1f}%] @n30={s30}")


def measure_dhw_daily_consumption() -> None:
    _header("4. dhw_daily_consumption (L/day): DrawStats window energy converted to L/day")
    rng = np.random.default_rng(RNG_SEED + 4)
    vol = 300.0
    cap = vol * const.WATER_SPECIFIC_HEAT
    setpoint = 55.0
    true_inlet = 10.0
    true_rate = 0.30
    k_true = true_rate / DHW_COOLING_REFERENCE_DELTA

    for label, true_lpd, cfg_windows, cfg_inlet, recovery, out_of_win_frac, overlap_heat, noise_c in [
        ("NULL: 100 L/d, full day, no heat/noise", 100.0, "00:00-24:00", 10.0, 0.0, 0.0, 0.0, 0.0),
        ("200 L/d, full day, right inlet, no overlap", 200.0, "00:00-24:00", 10.0, 0.0, 0.0, 0.0, 0.1),
        ("200 L/d, 06-08:30,17-22, 20% outside win", 200.0, "06:00-08:30, 17:00-22:00", 10.0, 0.0, 0.20, 0.0, 0.1),
        ("200 L/d, 06-08:30,17-22, 25% heated overlap", 200.0, "06:00-08:30, 17:00-22:00", 10.0, 0.0, 0.0, 0.25, 0.1),
        ("200 L/d, full day, inlet 10 vs true 4 C", 200.0, "00:00-24:00", 10.0, 0.0, 0.0, 0.0, 0.1),
        ("200 L/d, full day, greywater 0.35 vs 0", 200.0, "00:00-24:00", 10.0, 0.35, 0.0, 0.0, 0.1),
        ("350 L/d, 06-08:30,17-22, 20% out + 20% heat", 350.0, "06:00-08:30, 17:00-22:00", 10.0, 0.0, 0.20, 0.20, 0.1),
    ]:
        t_in = 4.0 if "true 4 C" in label else true_inlet
        t_rec = recovery
        cfg_rec = 0.0 if "vs 0" in label else recovery
        wins = [(0.0, 24.0)] if cfg_windows == "00:00-24:00" else [(6.0, 8.5), (17.0, 22.0)]
        stats = dhw_draws.DrawStats()
        temp = 55.0
        dt_h = 0.25
        skipped_l = 0.0
        total_l = 0.0
        for day in range(30):
            when_base = T0 + timedelta(days=day)
            # Refill to setpoint between periods in the clean NULL test so temp < 44 doesn't skip draws
            if "NULL" in label:
                temp = 55.0
            morn_l = true_lpd * 0.45 * (1.0 if "NULL" in label else rng.uniform(0.7, 1.3))
            eve_l = true_lpd * (0.55 - out_of_win_frac) * (1.0 if "NULL" in label else rng.uniform(0.7, 1.3))
            out_l = true_lpd * out_of_win_frac * (1.0 if "NULL" in label else rng.uniform(0.7, 1.3))
            for step in range(96):
                now = when_base + timedelta(hours=step * dt_h)
                hr = step * dt_h
                draw_l = 0.0
                if 6.5 <= hr < 7.0:
                    draw_l = morn_l / 2.0
                elif 18.0 <= hr < 19.0:
                    draw_l = eve_l / 4.0
                elif 12.0 <= hr < 12.5:
                    draw_l = out_l / 2.0
                total_l += draw_l
                heated = (draw_l > 0 and rng.random() < overlap_heat) or (temp < 44.0)
                if heated:
                    skipped_l += draw_l
                    temp = min(55.0, temp + 4.0)
                    continue
                draw_kwh = draw_l * const.WATER_SPECIFIC_HEAT * (temp - t_in) * (1.0 - t_rec)
                prev = temp
                cool_k = prev - 20.0
                nxt = 20.0 + cool_k * np.exp(-k_true * dt_h) - draw_kwh / cap
                p_obs = prev + (rng.normal(0, noise_c) if noise_c > 0 else 0.0)
                n_obs = nxt + (rng.normal(0, noise_c) if noise_c > 0 else 0.0)
                drop = p_obs - n_obs
                standby_at = true_rate * max(0.0, p_obs - 20.0) / DHW_COOLING_REFERENCE_DELTA
                intensity = max(0.0, drop / dt_h - standby_at)
                e_kwh = intensity * dt_h * cap
                lbl = dhw_draws.window_label(hr, wins)
                stats.fold(now, lbl, e_kwh)
                temp = nxt
        total_kwh_per_day = sum(float(np.mean(v)) for v in stats.reservoirs.values())
        denom = const.WATER_SPECIFIC_HEAT * (setpoint - cfg_inlet) * (1.0 - cfg_rec)
        est_lpd = total_kwh_per_day / denom
        err = (est_lpd - true_lpd) / true_lpd * 100.0
        skip_pct = skipped_l / max(total_l, 1e-6) * 100.0
        print(f"  {label:46s} | meas={est_lpd:5.0f} true={true_lpd:3.0f} err={err:+5.1f}% (reheat_skip={skip_pct:.0f}%)")


def _sim_house_loss(
    *,
    true_ua_mult: float = 1.0,
    true_cr_mult: float = 1.0,
    true_gains_kw: float = 0.3,
    stove_kw: float = 0.0,
    cop_bias: float = 1.0,
    joint: bool = False,
    days: int = 90,
    noise_c: float = 0.05,
    seed: int = 0,
) -> tuple[float, int, float, float, float, float]:
    """Run production fabric_learning.fold_house_heat_loss_step over winter days.

    Carries the model's own slab temperature forward (matching the coordinator's
    replayed baseline), so heat errors (cop_bias) and slab-to-room lag reach
    the room residual exactly as in production.
    """
    rng = np.random.default_rng(seed)
    cfg_params = ThermalParameters(
        heat_loss_coefficient=0.20,
        room_thermal_mass=4.0,
        slab_thermal_mass=6.0,
        slab_heat_transfer=1.0,
        internal_gains=0.3,
        house_heat_loss_scale=1.0,
    )
    true_params = ThermalParameters(
        heat_loss_coefficient=0.20 * true_ua_mult,
        room_thermal_mass=4.0 * true_cr_mult,
        slab_thermal_mass=6.0,
        slab_heat_transfer=1.0,
        internal_gains=true_gains_kw,
        house_heat_loss_scale=1.0,
    )
    true_model = ThermalModel(true_params)
    pred_model = ThermalModel(cfg_params)
    dt_h = 0.25
    state = ThermalState(room_temperature=21.0, slab_temperature=25.0, outdoor_temperature=-2.0)
    pred_slab = state.slab_temperature
    scale = 1.0
    profile = None
    moments = fabric_learning.JointGainsMoments()
    samples = 0
    err_at_50: float | None = None
    err_at_150: float | None = None
    err_at_200: float | None = None
    for step in range(days * 96):
        t = T0 + timedelta(hours=step * dt_h)
        hr = t.hour + t.minute / 60.0
        outdoor = -2.0 + 6.0 * np.sin(2 * np.pi * step / (96 * 9.0)) + 2.5 * np.sin(2 * np.pi * (hr - 14) / 24.0)
        dark = hr >= 17.0 or hr < 8.0
        target = 21.0 if 6 <= hr < 22 else 20.0
        q_need = max(0.0, true_params.heat_loss_coefficient * (target - outdoor) - true_gains_kw)
        q_true = float(np.clip(q_need + 2.0 * (target - state.room_temperature), 0.0, 12.0))
        stove_now = stove_kw if 18.0 <= hr < 22.0 else 0.0
        obs_open_room = state.room_temperature + (rng.normal(0, noise_c) if noise_c > 0 else 0.0)
        next_true = true_model.simulate_step(
            state, 0.0, outdoor, dt_hours=dt_h, room_heat_kw=(stove_now, 0.0), measured_heat_kw=q_true,
        )
        obs_close_room = next_true.room_temperature + (rng.normal(0, noise_c) if noise_c > 0 else 0.0)
        q_booked = q_true / cop_bias
        pred_model.params = ThermalParameters(
            heat_loss_coefficient=cfg_params.heat_loss_coefficient,
            room_thermal_mass=cfg_params.room_thermal_mass,
            slab_thermal_mass=cfg_params.slab_thermal_mass,
            slab_heat_transfer=cfg_params.slab_heat_transfer,
            internal_gains=profile[t.hour] if profile is not None else cfg_params.internal_gains,
            house_heat_loss_scale=scale,
        )
        # Replayed baseline carries the predictor's own slab temperature forward.
        obs_open = ThermalState(room_temperature=obs_open_room, slab_temperature=pred_slab, outdoor_temperature=outdoor)
        pred = pred_model.simulate_step(obs_open, 0.0, outdoor, dt_hours=dt_h, measured_heat_kw=q_booked)
        pred_slab = pred.slab_temperature
        if dark and (obs_open_room - outdoor) >= fabric_learning.HOUSE_LOSS_MIN_DELTA:
            residual = obs_close_room - pred.room_temperature
            if abs(residual) <= fabric_learning.HOUSE_LOSS_MAX_RESIDUAL:
                def _noop() -> None:
                    return None
                def _fb_g() -> list[float] | None:
                    if not joint:
                        return profile
                    return fabric_learning.fold_internal_gains(profile, pred_model.params, t, residual, dt_h)
                res = fabric_learning.fold_house_heat_loss_step(
                    moments, scale, profile, pred_model.params, t, residual,
                    obs_open_room - outdoor, dt_h,
                    joint_enabled=joint, fallback=(_noop, _fb_g),
                )
                if res is not None:
                    _, new_scale, profile = res
                    scale = float(np.clip(new_scale, HOUSE_HEAT_LOSS_SCALE_MIN, HOUSE_HEAT_LOSS_SCALE_MAX))
                    samples += 1
                    eff_now = cfg_params.heat_loss_coefficient * scale
                    e_now = (eff_now - true_params.heat_loss_coefficient) / true_params.heat_loss_coefficient * 100.0
                    if samples == 50:
                        err_at_50 = e_now
                    elif samples == 150:
                        err_at_150 = e_now
                    elif samples == 200:
                        err_at_200 = e_now
        state = next_true
    eff_ua = cfg_params.heat_loss_coefficient * scale
    err_pct = (eff_ua - true_params.heat_loss_coefficient) / true_params.heat_loss_coefficient * 100.0
    return (
        eff_ua, samples, err_pct,
        err_at_50 if err_at_50 is not None else float("nan"),
        err_at_150 if err_at_150 is not None else float("nan"),
        err_at_200 if err_at_200 is not None else float("nan"),
    )


def measure_house_heat_loss() -> None:
    _header("5. house_heat_loss_coefficient (kW/°C): fabric_learning.fold_house_heat_loss_step")
    cases = [
        ("NULL: right (1.0x), gains 0.3, noise 0.0", dict(true_ua_mult=1.0, true_gains_kw=0.3, noise_c=0.0)),
        ("NULL: true 2.0x, gains 0.3, noise 0.0", dict(true_ua_mult=2.0, true_gains_kw=0.3, noise_c=0.0)),
        ("right entry (1.0x), gains 0.3 kW", dict(true_ua_mult=1.0, true_gains_kw=0.3)),
        ("true UA 0.5x entered, gains 0.3 kW", dict(true_ua_mult=0.5, true_gains_kw=0.3)),
        ("true UA 2.0x entered, gains 0.3 kW", dict(true_ua_mult=2.0, true_gains_kw=0.3)),
        ("true UA 2.5x entered, gains 0.3 kW", dict(true_ua_mult=2.5, true_gains_kw=0.3)),
        ("right entry, people 0.7 kW (legacy)", dict(true_ua_mult=1.0, true_gains_kw=0.7)),
        ("right entry, people 0.7 kW (joint OLS)", dict(true_ua_mult=1.0, true_gains_kw=0.7, joint=True)),
        ("right entry, 2 kW evening stove (legacy)", dict(true_ua_mult=1.0, true_gains_kw=0.3, stove_kw=2.0)),
        ("right entry, 2 kW stove (joint OLS)", dict(true_ua_mult=1.0, true_gains_kw=0.3, stove_kw=2.0, joint=True)),
        ("renovated pre-1960 (0.35x), gains 0.3", dict(true_ua_mult=0.35, true_gains_kw=0.3)),
        ("renovated (0.35x), 0.7 kW (legacy)", dict(true_ua_mult=0.35, true_gains_kw=0.7)),
        ("renovated (0.35x), 0.7 kW (joint OLS)", dict(true_ua_mult=0.35, true_gains_kw=0.7, joint=True)),
        ("right entry, wrong C_r 0.5x", dict(true_ua_mult=1.0, true_cr_mult=0.5)),
        ("right entry, wrong C_r 2.0x", dict(true_ua_mult=1.0, true_cr_mult=2.0)),
        ("right entry, unmeasured COP +20% bias", dict(true_ua_mult=1.0, cop_bias=1.20)),
        ("right entry, unmeasured COP -20% bias", dict(true_ua_mult=1.0, cop_bias=0.80)),
        ("true UA 1.5x, unmeasured COP +20% bias", dict(true_ua_mult=1.5, cop_bias=1.20)),
    ]
    for label, kw in cases:
        errs, vals, e50s, e150s, e200s = [], [], [], [], []
        for s in range(3):
            eff, n, err, e50, e150, e200 = _sim_house_loss(**kw, seed=RNG_SEED + 50 + s)
            errs.append(err)
            vals.append((eff, n))
            e50s.append(e50)
            e150s.append(e150)
            e200s.append(e200)
        mean_eff = float(np.mean([v[0] for v in vals]))
        true_ua = 0.20 * kw.get("true_ua_mult", 1.0)
        print(
            f"  {label:42s} | n={vals[0][1]:4d} meas={mean_eff:.4f} true={true_ua:.4f}"
            f" err={np.mean(errs):+5.1f}% @n50={np.mean(e50s):+5.1f}% @n150={np.mean(e150s):+5.1f}% @n200={np.mean(e200s):+5.1f}%"
        )


def measure_lower_floor_loss() -> None:
    _header("6. lower_floor_heat_loss (kW/°C): zone_learning.fold_splits")
    rng = np.random.default_rng(RNG_SEED + 6)
    base_u_up, base_u_lo = 0.10, 0.09
    for label, true_lo_mult, true_up_mult, h_iz_mult, gains_lo, noise_c in [
        ("NULL: right (1.0x), noise 0.0", 1.0, 1.0, 1.0, 0.0, 0.0),
        ("right entry (1.0x), right upper & iz", 1.0, 1.0, 1.0, 0.0, 0.05),
        ("true lower 0.6x, right upper", 0.6, 1.0, 1.0, 0.0, 0.05),
        ("true lower 1.8x, right upper", 1.8, 1.0, 1.0, 0.0, 0.05),
        ("true lower 1.0x, wrong upper 1.5x", 1.0, 1.5, 1.0, 0.0, 0.05),
        ("true lower 1.0x, wrong iz 0.5x", 1.0, 1.0, 0.5, 0.0, 0.05),
        ("true lower 1.0x, wrong iz 2.0x", 1.0, 1.0, 2.0, 0.0, 0.05),
        ("true lower 1.0x, 0.5 kW lower gains", 1.0, 1.0, 1.0, 0.5, 0.05),
    ]:
        cfg_p = ThermalParameters(
            two_zone_enabled=True,
            upper_floor_heat_loss=base_u_up,
            lower_floor_heat_loss=base_u_lo,
            upper_floor_thermal_mass=3.0,
            lower_floor_thermal_mass=4.5,
            slab_thermal_mass=6.0,
            slab_heat_transfer=1.0,
            inter_zone_transfer=0.6,
            radiator_power_fraction=0.4,
            internal_gains=0.3,
        )
        true_p = ThermalParameters(
            two_zone_enabled=True,
            upper_floor_heat_loss=base_u_up * true_up_mult,
            lower_floor_heat_loss=base_u_lo * true_lo_mult,
            upper_floor_thermal_mass=3.0,
            lower_floor_thermal_mass=4.5,
            slab_thermal_mass=6.0,
            slab_heat_transfer=1.0,
            inter_zone_transfer=0.6 * h_iz_mult,
            radiator_power_fraction=0.4,
            internal_gains=0.3,
        )
        true_m, pred_m = ThermalModel(true_p), ThermalModel(cfg_p)
        dt_h = 0.25
        state = ThermalState(upper_floor_temperature=21.0, lower_floor_temperature=20.5, slab_temperature=24.0, outdoor_temperature=-2.0)
        pred_slab = state.slab_temperature
        held = {zone_learning.LOWER: zone_learning.Split(1.0, 0)}
        scale = 1.0
        for step in range(45 * 96):
            hr = (step * dt_h) % 24.0
            outdoor = -2.0 + 5.0 * np.sin(2 * np.pi * step / (96 * 7.0))
            dark = hr >= 17.0 or hr < 8.0
            q_tot = max(0.0, true_p.upper_floor_heat_loss * (21.0 - outdoor) + true_p.lower_floor_heat_loss * (20.5 - outdoor) - 0.3
                        + 2.0 * (21.0 - state.upper_floor_temperature) + 2.0 * (20.5 - state.lower_floor_temperature))
            nxt = true_m.simulate_step(state, 0.0, outdoor, dt_hours=dt_h, measured_heat_kw=q_tot, room_heat_kw=(0.0, gains_lo))
            o_up = state.upper_floor_temperature + (rng.normal(0, noise_c) if noise_c > 0 else 0.0)
            o_lo = state.lower_floor_temperature + (rng.normal(0, noise_c) if noise_c > 0 else 0.0)
            n_up = nxt.upper_floor_temperature + (rng.normal(0, noise_c) if noise_c > 0 else 0.0)
            n_lo = nxt.lower_floor_temperature + (rng.normal(0, noise_c) if noise_c > 0 else 0.0)
            pred_m.params = ThermalParameters(
                two_zone_enabled=True,
                upper_floor_heat_loss=base_u_up,
                lower_floor_heat_loss=base_u_lo,
                upper_floor_thermal_mass=3.0,
                lower_floor_thermal_mass=4.5,
                slab_thermal_mass=6.0,
                slab_heat_transfer=1.0,
                inter_zone_transfer=0.6,
                radiator_power_fraction=0.4,
                internal_gains=0.3,
                house_heat_loss_scale=scale,
                lower_floor_loss_ratio=held[zone_learning.LOWER].ratio,
            )
            op_s = ThermalState(upper_floor_temperature=o_up, lower_floor_temperature=o_lo, slab_temperature=pred_slab, outdoor_temperature=outdoor)
            pr_s = pred_m.simulate_step(op_s, 0.0, outdoor, dt_hours=dt_h, measured_heat_kw=q_tot)
            pred_slab = pr_s.slab_temperature
            if dark and (o_lo - outdoor) >= fabric_learning.HOUSE_LOSS_MIN_DELTA:
                res_up = n_up - pr_s.upper_floor_temperature
                if abs(res_up) <= fabric_learning.HOUSE_LOSS_MAX_RESIDUAL:
                    step_u = fabric_learning.fold_house_heat_loss(scale, pred_m.params, res_up, o_up - outdoor, dt_h)
                    if step_u is not None:
                        scale = float(np.clip(step_u[1], HOUSE_HEAT_LOSS_SCALE_MIN, HOUSE_HEAT_LOSS_SCALE_MAX))
                zones = (zone_learning.SplitZone(zone_learning.LOWER, cfg_p.lower_floor_heat_loss, cfg_p.lower_floor_thermal_mass),)
                ob_s = ThermalState(upper_floor_temperature=n_up, lower_floor_temperature=n_lo, outdoor_temperature=outdoor)
                for zid, sp, _, _ in zone_learning.fold_splits(zones, held, scale, op_s, ob_s, pr_s, dt_h):
                    held[zid] = sp
            state = nxt
        eff_lo = cfg_p.lower_floor_heat_loss * scale * held[zone_learning.LOWER].ratio
        true_lo = base_u_lo * true_lo_mult
        err = (eff_lo - true_lo) / true_lo * 100.0
        print(f"  {label:40s} | n={held[zone_learning.LOWER].samples:4d} meas={eff_lo:.4f} true={true_lo:.4f} err={err:+5.1f}% (scale={scale:.2f}, ratio={held[zone_learning.LOWER].ratio:.2f})")


def measure_sysid_mass_and_ua() -> None:
    _header("7. house_thermal_mass (kWh/°C) & UA: sysid.SystemIdentification.identify_slab")
    rng = np.random.default_rng(RNG_SEED + 7)
    declared = ThermalParameters()
    ua0 = declared.heat_loss_coefficient * declared.house_heat_loss_scale
    cr0 = declared.room_thermal_mass
    cs0, ks0 = declared.slab_thermal_mass, declared.slab_heat_transfer
    out = 0.0
    cad = 10.0 / 60.0
    for label, ua_m, cr_m, cs_m, ks_m, gains_true, noise_c, cop_r in [
        ("NULL: matched slab & gains, clean", 1.0, 1.0, 1.0, 1.0, 0.3, 0.0, 1.0),
        ("matched slab, true C_r 0.6x, noise 0.03", 1.0, 0.6, 1.0, 1.0, 0.3, 0.03, 1.0),
        ("matched slab, true C_r 1.6x, noise 0.03", 1.0, 1.6, 1.0, 1.0, 0.3, 0.03, 1.0),
        ("wrong C_s 0.5x & k_s 0.5x, true C_r 1.0", 1.0, 1.0, 0.5, 0.5, 0.3, 0.03, 1.0),
        ("wrong C_s 2.0x & k_s 2.0x, true C_r 1.0", 1.0, 1.0, 2.0, 2.0, 0.3, 0.03, 1.0),
        ("unmodelled gains 0.6 kW (prior 0.3)", 1.0, 1.0, 1.0, 1.0, 0.6, 0.03, 1.0),
        ("unmeasured heat COP 1.15x", 1.0, 1.0, 1.0, 1.0, 0.3, 0.03, 1.15),
    ]:
        ua_t, cr_t = ua0 * ua_m, cr0 * cr_m
        true_model = sysid._candidate_model(ua_t, cr_t, gains_true, cs0 * cs_m, ks0 * ks_m, None)
        state = sysid._held_state(true_model, 21.0, out)
        hold = max(ua_t * (21.0 - out) - gains_true, 0.0)
        plan = [(sysid.PHASE_SETTLING, hold, 6), (sysid.PHASE_STEP, hold + 3.0, 12), (sysid.PHASE_RELAX, 0.0, 12)]
        si = sysid.SystemIdentification(sysid.SysIdConfig(gains_prior_kw=0.3))
        si._slab_pair = (cs0, ks0)
        si._slab_prior = (ua0, cr0)
        t = 0.0
        for phase, q, n in plan:
            for _ in range(n):
                si.samples.append(sysid.SysIdSample(
                    when=T0 + timedelta(hours=t),
                    room_temp=float(state.room_temperature + (rng.normal(0, noise_c) if noise_c > 0 else 0.0)),
                    outdoor_temp=out,
                    power_kw=q / cop_r,
                    phase=phase,
                ))
                sub = int(np.ceil(cad / sysid.SYSID_ROLLOUT_STEP_HOURS - 1e-9))
                for _ in range(sub):
                    state = sysid._valve_drive(true_model, state, q, out, cad / sub)
                t += cad
        si.samples.append(sysid.SysIdSample(
            T0 + timedelta(hours=t),
            float(state.room_temperature + (rng.normal(0, noise_c) if noise_c > 0 else 0.0)),
            out, 0.0, sysid.PHASE_RELAX,
        ))
        res = si.identify_slab()
        dec = sysid.adoption_decision(res, declared)
        c_tot_true = cr_t + cs0 * cs_m
        cr_err = f"{(res.thermal_mass_kwh_per_c - cr_t)/cr_t*100:+.1f}% (vs C_r) / {(res.thermal_mass_kwh_per_c - c_tot_true)/c_tot_true*100:+.1f}% (vs C_tot)" if res.thermal_mass_kwh_per_c else "None"
        ua_err = f"{(res.heat_loss_kw_per_c - ua_t)/ua_t*100:+.1f}%" if res.heat_loss_kw_per_c else "None"
        print(f"  {label:40s} | admit={str(dec.admit):5s} | UA={ua_err:7s} | mass={cr_err}")


def measure_cop_scale() -> None:
    _header("8. heat_pump_cop_nominal: flow_meter.cop_evidence + cop_scale_step")
    rng = np.random.default_rng(RNG_SEED + 8)
    for label, measured_heat, true_cop_mult, wrong_supply_k, defrost_drop in [
        ("heat metered, true COP 1.0x", True, 1.0, 0.0, 0.0),
        ("heat metered, true COP 0.75x (bad spec)", True, 0.75, 0.0, 0.0),
        ("heat metered, true COP 1.25x (bad spec)", True, 1.25, 0.0, 0.0),
        ("heat metered, supply 10 K hotter unmod.", True, 1.0, 10.0, 0.0),
        ("heat metered, 15% unflagged defrost", True, 1.0, 0.0, 0.15),
        ("NO heat meter, true COP 0.75x", False, 0.75, 0.0, 0.0),
        ("NO heat meter, true COP 1.25x", False, 1.25, 0.0, 0.0),
    ]:
        cop_nom = 3.5
        scale = 1.0
        model_cop = cop_nom * 1.0  # at T_ref
        for _ in range(150):
            lift_factor = 1.0 / (1.0 + 0.02 * wrong_supply_k)
            true_cop = cop_nom * true_cop_mult * lift_factor * (1.0 - defrost_drop) + rng.normal(0, 0.08)
            cmd_kw = 2.5
            elec_kw = cmd_kw + rng.normal(0, 0.03)
            heat_kw = elec_kw * true_cop if measured_heat else None
            # Production path: modelled_cop = model_cop * scale
            _, target = flow_meter.cop_evidence(model_cop * scale, cmd_kw, elec_kw, heat_kw, scale)
            scale = flow_meter.cop_scale_step(scale, target, 0.03, 0.05)
        est_nom = cop_nom * scale
        true_nom = cop_nom * true_cop_mult
        err = (est_nom - true_nom) / true_nom * 100.0
        print(f"  {label:40s} | meas_nom={est_nom:.2f} true_nom={true_nom:.2f} err={err:+5.1f}% (scale={scale:.3f})")


def measure_solar_aperture() -> None:
    _header("9. window_area & solar_heat_gain_coeff: solar_aperture EWMA regression")
    rng = np.random.default_rng(RNG_SEED + 9)
    for label, true_mult, noise_c in [
        ("right A*SHGC (1.0x), noise 0.05 C", 1.0, 0.05),
        ("true A*SHGC 0.5x, noise 0.05 C", 0.5, 0.05),
        ("true A*SHGC 2.0x, noise 0.05 C", 2.0, 0.05),
        ("true A*SHGC 2.0x (10m2*0.6 vs 20m2*0.3)", 2.0, 0.05),
    ]:
        # Mirrors coordinator._fold_solar_aperture (lines 8106-8130)
        cap = 4.0
        dt_h = 0.25
        m = {"n": 0.0, "mx": 0.0, "my": 0.0, "cov": 0.0, "var": 0.0, "scale": 1.0}
        a = SOLAR_APERTURE_ALPHA
        for _ in range(800):
            irr = float(rng.uniform(SOLAR_APERTURE_MIN_IRRADIANCE, 800.0))
            x = 0.01 * irr * 0.5  # modelled Q_solar at scale=1
            # True surplus above currently applied scale
            y_true = (true_mult - m["scale"]) * x
            res = y_true * dt_h / cap + rng.normal(0, noise_c)
            y = res * cap / dt_h
            m["n"] += 1.0
            dx = x - m["mx"]
            m["mx"] += a * dx
            dy = y - m["my"]
            m["my"] += a * dy
            m["cov"] += a * (dx * (y - m["my"]) - m["cov"])
            m["var"] += a * (dx * (x - m["mx"]) - m["var"])
            if m["n"] >= SOLAR_APERTURE_MIN_SAMPLES and m["var"] > 1e-6:
                m["scale"] = float(np.clip(m["scale"] + m["cov"] / m["var"], SOLAR_APERTURE_MIN, SOLAR_APERTURE_MAX))
                m["cov"] = 0.0
        err = (m["scale"] - true_mult) / true_mult * 100.0
        print(f"  {label:42s} | scale={m['scale']:.3f} true={true_mult:.2f} err={err:+5.1f}% (A vs SHGC unidentifiable)")


def measure_outlet_limit() -> None:
    _header("10. heat_pump_max_outlet_temp (°C): DHW stop under standing set-point")
    rng = np.random.default_rng(RNG_SEED + 10)
    for label, true_max_c, dhw_set_c, ramp_gap_c in [
        ("ceiling-limited (true 55, set 60, clean)", 55.0, 60.0, 0.0),
        ("ceiling-limited (true 55, set 60, 1.5C ramp)", 55.0, 60.0, 1.5),
        ("NOT limited (true 65, set 55)", 65.0, 55.0, 0.0),
    ]:
        tops = []
        shorts = []
        for _ in range(6):
            if dhw_set_c > true_max_c:
                # 15-min grid samples before stop; might miss last peak by up to ramp_gap_c
                peak = true_max_c - float(rng.uniform(0.0, ramp_gap_c)) + float(rng.normal(0, 0.2))
                tank_end = true_max_c - 2.0
            else:
                peak = dhw_set_c + 2.0 + float(rng.normal(0, 0.2))
                tank_end = dhw_set_c
            tops.append(peak)
            shorts.append(dhw_set_c - tank_end)
        reached = max(tops)
        stops = float(np.median(shorts)) > 1.0 and sum(t >= reached - 1.0 for t in tops) >= 4
        if stops:
            print(f"  {label:44s} | offered={reached:.1f} C true={true_max_c:.1f} C err={reached - true_max_c:+.1f} C")
        else:
            print(f"  {label:44s} | SILENT (not ceiling-limited; reached setpoint)")


def measure_sensor_only() -> None:
    _header("11. Sensor-only settings (no learner): inlet temp, tank room, freq min/max")
    # dhw_inlet_temp: 10-day snapshot vs annual mean (amplitude 4 C)
    mean_c, amp_c = 10.0, 4.0
    jan = mean_c - amp_c * np.cos(2 * np.pi * (15 - 60) / 365.0)
    jul = mean_c - amp_c * np.cos(2 * np.pi * (195 - 60) / 365.0)
    print(f"  dhw_inlet_temp     | Jan 10-d={jan:.1f} C (err {jan-mean_c:+.1f} C), Jul 10-d={jul:.1f} C (err {jul-mean_c:+.1f} C) vs annual {mean_c:.1f} C; live sensor wins")
    # tank_room_temp: buffer outdoor vs DHW indoor
    print(f"  tank_room_temp     | buffer sensor=0 C outdoors vs DHW indoor=20 C -> err -20.0 C (sensor overrides buffer only)")
    # dhw_approach: Kaplan-Meier median
    app = dhw_approach.Approach()
    for m in (6.0, 7.0, 6.5, 8.0, 7.5):
        app.book_leg(m, True, True, 5.0)
    print(f"  mode_leg_dhw_min   | dhw_approach KM median={app.minutes:.1f} min vs true 7.0 min (err {app.minutes-7.0:+.1f} min; auto-applied)")


def main() -> None:
    measure_max_power()
    measure_min_power()
    measure_dhw_cooling()
    measure_dhw_daily_consumption()
    measure_house_heat_loss()
    measure_lower_floor_loss()
    measure_sysid_mass_and_ua()
    measure_cop_scale()
    measure_solar_aperture()
    measure_outlet_limit()
    measure_sensor_only()


if __name__ == "__main__":
    main()
