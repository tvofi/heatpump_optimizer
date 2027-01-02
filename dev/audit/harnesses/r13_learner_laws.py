#!/usr/bin/env python3
"""The learners' laws measured where the finders' own harnesses cannot read the repaired tree (R13-LEARNER-LAWS).

Arms, each against the production symbol:

  * ``--rules`` -- D7-s3-04: the finder's 200 (minimum, idle, reading) probes, each asked
    whether ``draw_range.meter_on_kw`` counts a run and ``running_kw`` books heat. Heat is booked
    without a run between standby and half the entered minimum, and a run counted without heat
    under ``RUNNING_FLOOR_KW`` with a minimum below twice that, on purpose (``running_kw``).
    ``--perturb`` gives the heat its old floor (``RUNNING_FLOOR_KW`` or the idle margin) back.
  * ``--buffer`` -- D2-s4-02: the finder's 60-day pure decay of a 300 l buffer through
    ``fabric_learning.StandbyDecay``, learned over true rate per sensor step, in a room of 20 C
    and in air of 5 C that swings by 5 over the day; ``--perturb`` reads every interval alone,
    as before (``coarse`` held False).
  * ``--refused`` -- D2-s4-02: 30 days of half-hour cycles through ``DhwProfileLearner.async_learn_dynamics``
    and ``ThermalLearning.async_learn_buffer``, every fourth unheated interval refused (a defrost); learned
    over true rate per sensor step. ``--perturb`` lets the timing run on over a refused interval.
  * ``--drift`` -- D15-s2-05: a closed loop. A plant losing ``k`` times the model's heat,
    re-planned hourly for four days on a forecast whose error grows to 2 K a day on; the
    smallest and largest |daily mean error| of the room promise, one hour and
    ``drift.DRIFT_LEADS_H[0]`` ahead, for a right model (the null control) and one 50 % low,
    each in a house of normal and of half the mass. ``snapshots.BIAS_BAND_C`` separates them.

With no arm named, ``--rules`` and ``--buffer``.

EXPECTED RESULT runs_without_heat=3
EXPECTED RESULT heat_without_run=24
EXPECTED RESULT buffer_step_cells_outside_20_percent=0

Run: PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r13_learner_laws.py
"""
from __future__ import annotations

import os

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import numpy as np

from heatpump_optimizer import draw_range as dr, drift, fabric_learning as fab, snapshots
from heatpump_optimizer.const import buffer_cooling_rate_bounds, default_buffer_cooling_rate

PERTURB = "--perturb" in sys.argv


def rules() -> None:
    probes = differ = reverse = 0
    for low in (0.0, 0.3, 0.5, 1.0, 1.5):
        for idle in (None, 0.05, 0.15, 0.3):
            draw = dr.DrawRange()
            draw.idle.extend([] if idle is None else [idle] * dr.MIN_IDLE)
            for kw in (0.05, 0.12, 0.2, 0.26, 0.3, 0.4, 0.6, 0.8, 1.0, 2.0):
                params = NS(min_electrical_power=low)
                booked = (kw > max(dr.RUNNING_FLOOR_KW, dr.IDLE_MARGIN * (idle or 0.0)) if PERTURB
                          else dr.running_kw(draw, kw, params) > 0.0)
                probes += 1
                counted = kw >= dr.meter_on_kw(draw, params)
                differ += booked != counted
                reverse += counted and not booked
    print(f"probes={probes}")
    print(f"RESULT runs_without_heat={reverse}")
    print(f"RESULT heat_without_run={differ - reverse}")


def buffer_ratio(step: float, cadence_min: int, mean_c: float, swing_c: float) -> float:
    bounds, true = buffer_cooling_rate_bounds(300.0), default_buffer_cooling_rate(300.0)
    decay = fab.StandbyDecay(fab.BUFFER_COOLING_MIN_SAMPLE_HOURS, fab.BUFFER_COOLING_MIN_DELTA)
    rate, temp, previous, tail, hours = true, 50.0, None, [], cadence_min / 60.0

    def air(hour: float) -> float:
        return mean_c + swing_c * float(np.sin(hour * np.pi / 12.0))

    for i in range(int(60 * 24 / hours)):
        read = round(temp / step) * step if step else temp
        if previous is None:
            decay.interrupt()
        elif (got := decay.fold(rate, previous, read, hours, bounds, air(i * hours))) is not None:
            rate = float(np.clip(got[1], *bounds))
        decay.coarse = decay.coarse and not PERTURB
        previous, room = read, air((i + 0.5) * hours)
        temp = room + (temp - room) * float(np.exp(-true / 25.0 * hours))
        if temp < 35.0:
            temp, previous = 50.0, None
        if i * hours > 30 * 24:
            tail.append(rate)
    return float(np.mean(tail)) / true


def buffer() -> None:
    cells = {(step, cad, *room): buffer_ratio(step, cad, *room) for room in ((20.0, 0.0), (5.0, 5.0))
             for step in (0.0, 0.1, 0.5, 1.0) for cad in (10, 15, 30, 60)}
    for (step, cad, mean_c, swing_c), ratio in cells.items():
        print(f"air={mean_c}+-{swing_c} step={step} cadence={cad}min learned/true={ratio:.3f}")
    print("RESULT buffer_step_cells_outside_20_percent="
          f"{sum(1 for (step, *_), ratio in cells.items() if step >= 0.5 and not 0.8 <= ratio <= 1.2)}")


def refused_ratios(step: float, tank_true: float) -> list[tuple[float, int]]:
    """Learned over true rate, the mean of the last 15 days, and the observations made, from a start at
    the true rate: the hot-water tank's and the 300 l buffer's."""
    import asyncio
    from unittest import mock

    from heatpump_optimizer import dhw_learning
    from plants import _t2_coord, learners_of

    c = _t2_coord(dhw_enabled=True, dhw_temp_entity="sensor.tank", buffer_tank_volume=300.0, buffer_tank_temp_entity="sensor.buf")
    tank, house, refused, heated = c._dhw_learner, learners_of(c), False, False

    async def quiet(*_a: object, **_k: object) -> None:
        return None

    for decay in (tank.standby.decay, house._buffer_decay) if PERTURB else ():
        decay.interrupt = lambda stop=decay.interrupt: None if refused else stop()
    tank.async_save_profile = tank.async_save_draws = house.async_save = quiet
    tank._heating_active = lambda: heated
    tank._frozen = c._learning_frozen = lambda *_a, **_k: "defrost" if refused else None
    buffer_true = default_buffer_cooling_rate(300.0)
    temps, rates, unheated, out = [55.0, 50.0], (tank_true, buffer_true), 0, []
    tank.standby.apply(tank_true)
    start = datetime(2026, 1, 5, tzinfo=timezone.utc)
    for i in range(30 * 48):
        read = [round(t / step) * step if step else t for t in temps]
        unheated += not heated
        refused = not heated and unheated % 4 == 0
        heated = False
        for k, (low, top) in enumerate(((45.0, 55.0), (35.0, 50.0))):
            if temps[k] < low:
                temps[k], heated = top, True
        c._current_action = {"power": 2.0 if heated else 0.0}
        with mock.patch.object(dhw_learning.dt_util, "now", lambda at=start + timedelta(minutes=30 * i): at):
            asyncio.run(tank.async_learn_dynamics(read[0]))
            asyncio.run(house.async_learn_buffer(read[1]))
        temps = [20.0 + (t - 20.0) * float(np.exp(-rate / 25.0 * 0.5)) for t, rate in zip(temps, rates)]
        if i >= 15 * 48:
            out.append((tank.standby.rate / tank_true, house.buffer_cooling_rate / buffer_true))
    means = [float(v) for v in np.mean(out, axis=0)]
    return [(means[0], tank.standby.samples), (means[1], house.buffer_cooling_samples)]


def refused() -> None:
    worst = 0.0
    for step in (0.0, 0.1, 0.5, 1.0):
        for tank_true in (0.2, 0.3, 0.5):
            ratios = refused_ratios(step, tank_true)
            worst = max([worst, *(ratio for ratio, _ in ratios)] if step >= 0.5 else [worst])
            print(f"step={step} tank={tank_true}C/h learned/true(observations) "
                  + " ".join(f"{name}={ratio:.3f}({n})" for name, (ratio, n) in zip(("tank", "buffer"), ratios)))
    print(f"RESULT refused_largest_learned_over_true={worst:.2f}")


def closed_loop(cell: tuple[float, float]) -> tuple[tuple[float, float], dict[float, list[float]]]:
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    from profiles import solve_inputs

    (k, mass), days, half = cell, 4, np.arange(48) // 2

    def model(loss: float) -> ThermalModel:
        return ThermalModel(ThermalParameters(
            heat_loss_coefficient=0.15 * loss, room_thermal_mass=10.0 * mass, slab_thermal_mass=5.0 * mass))

    rng, hours = np.random.default_rng(1), 24 * (days + 2)
    synoptic = np.zeros(hours)
    for i in range(1, hours):
        synoptic[i] = synoptic[i - 1] * np.exp(-1 / 48) + rng.normal(0, 4 * np.sqrt(1 - np.exp(-2 / 48)))
    outdoor = synoptic + 3 * np.sin(2 * np.pi * (np.arange(hours) - 9) / 24)
    price = 1.0 + 0.5 * np.sin(2 * np.pi * (np.arange(hours) - 6) / 12) + rng.normal(0, 0.1, hours)
    house, planner = model(k), HeatPumpOptimizer(model(1.0), OptimizationConfig(horizon_hours=24, time_step_minutes=30))
    state = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=outdoor[0])
    due: list[tuple[int, float, float]] = []
    errors: dict[float, dict[int, list[float]]] = {1.0: {}, drift.DRIFT_LEADS_H[0]: {}}
    regime, still = 0.0, np.zeros(48)
    for h in range(24 * days):
        regime = regime * np.exp(-1 / 36) + rng.normal(0, np.sqrt(1 - np.exp(-2 / 36)))
        plan = planner.optimize(inputs=solve_inputs(
            initial_state=state, prices=price[h + half], outdoor_temps=outdoor[h + half] + 2.0 * regime * np.arange(48) / 48,
            wind_speeds=still, precipitation=still, solar_radiation=still, start_time=datetime(2026, 1, 5) + timedelta(hours=h)))
        due += [(h + int(lead), lead, plan.room_temp_trajectory[int(2 * lead)]) for lead in errors]
        for j in range(2):
            state = house.simulate_step(state, plan.power_schedule[j], outdoor[h], dt_hours=0.5)
        for when, lead, promised in due:
            if when == h + 1:
                errors[lead].setdefault((h + 1) // 24, []).append(promised - state.room_temperature)
        due = [row for row in due if row[0] > h + 1]
    return cell, {lead: [float(np.mean(v)) for _, v in sorted(by_day.items()) if len(v) > 1] for lead, by_day in errors.items()}


def drift_lead() -> None:
    extremes: dict[tuple[bool, float], list[float]] = {}
    with ProcessPoolExecutor(4) as pool:
        for (k, mass), by_lead in pool.map(closed_loop, [(k, mass) for k in (1.0, 1.5) for mass in (0.5, 1.0)]):
            for lead, days in by_lead.items():
                print(f"loss={k} mass={mass} lead={lead:g}h daily={[round(v, 2) for v in days]}")
                extremes.setdefault((k == 1.0, lead), []).extend(abs(v) for v in days)
    print(f"band={snapshots.BIAS_BAND_C}")
    for lead in (1.0, drift.DRIFT_LEADS_H[0]):
        print(f"RESULT drift_lead_{lead:g}h_right_model_max={max(extremes[True, lead]):.2f}")
        print(f"RESULT drift_lead_{lead:g}h_wrong_loss_min={min(extremes[False, lead]):.2f}")


if __name__ == "__main__":
    arms = {"--rules": rules, "--buffer": buffer, "--refused": refused, "--drift": drift_lead}
    for arm in [a for a in arms if a in sys.argv] or ["--rules", "--buffer"]:
        arms[arm]()
