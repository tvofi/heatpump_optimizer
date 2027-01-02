"""What two outdoor-forecast rules do to a house that plans again from its measured room (R13-SEAM-LIFECYCLE).

    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r13_outdoor_replan.py [hour|ended]

``hour``: the thermometer set over the current hour and faded into the forecast (``plan_step.hold_current_hour``,
#4934), over zones x valve x hot water, the thermometer 3 K under, at and 3 K over a forecast that is wrong by as much throughout.
``ended``: a held forecast that has ended repeats its last whole day (``plan_step.read_instants``, #4742), in a house
with no thermometer and in one with it, over four kinds of weather after the end.
Each cell plans every four hours through the real coordinator cycle and lives the plan on its own model in the true
weather. Metric: K*h under the comfort minimum, and the mean room temperature, with the rule and without it.
Expected: ``hour`` no cell colder with the rule by more than 0.3 K*h; the null, a thermometer at the forecast, equal to the bit.
Null of ``ended``: a forecast that reaches past the plan's end, equal to the bit.
Perturbation: ``--both-off`` runs both arms without the rule; every difference is then 0.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import itertools
import logging
import multiprocessing
import sys
from datetime import timedelta
from unittest import mock

import numpy as np
import plan_breach_matrix as houses
from harness import FakeState

from heatpump_optimizer import coordinator as co
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries

START, EVERY = houses.NOW, 16
#: After the end, by the hour since the start: the temperature the last day showed, and the one that came.
ENDED = {
    "day like night": (lambda h: 0.5 * np.sin(h * np.pi / 12), lambda h: 0.5 * np.sin(h * np.pi / 12)),
    "turned cold at the end and stays": (lambda h: -8.0 if h >= -6 else 2.0, lambda h: -8.0),
    "turned mild at the end and passes": (lambda h: 4.0 if h >= -6 else -6.0, lambda h: -6.0),
    "a storm in the last day": (lambda h: 1.0, lambda h: 1.0),
    "null: reaches the end": (lambda h: -3.0, lambda h: -3.0),
}


def live(names):
    """One cell: ``(names, {arm: (K*h under the minimum, mean room)})``."""
    logging.disable(logging.CRITICAL)
    part, config, sensor, told, came, ends_h, wind, turns = names[1:]
    out = {}
    for arm in ("with", "without"):
        houses.NOW = START
        coord = houses.build({**config, **({} if sensor else {"outdoor_temp_entity": ""})}, out=told(0))
        coord._weather_forecast = [
            {"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": told(h), "precipitation": 0.0, "humidity": 80.0,
             "wind_speed": wind if h < 0 else 2.0} for h in range(-48, ends_h)]
        coord._prices = [{"total": 1.0 + 0.5 * (7 <= (START + timedelta(hours=k)).hour < 20), "level": "NORMAL",
                          "starts_at": (START + timedelta(hours=k)).isoformat()} for k in range(-26, 90)]
        rule = {"hour": ("hold_current_hour", lambda series, *_a, **_k: series), "ended": ("read_instants", lambda _s, steps, _e: steps)}[part]
        off = arm == "without" or "--both-off" in sys.argv
        state, short, room = None, 0.0, []
        for turn in range(turns):
            at = turn * EVERY // 4
            houses.NOW = START + timedelta(hours=at)
            coord.hass.states.set("sensor.o", FakeState(str(came(at)), unit="°C"))
            if state is not None:
                coord.hass.states.set("sensor.i", FakeState(str(round(state.room_temperature, 3)), unit="°C"))
            with mock.patch.object(co, *rule) if off else mock.patch.object(co, rule[0], getattr(co, rule[0])):
                houses.cycle(coord)
            plan = coord._optimization_result
            state = state or coord._ctx._current_state
            n = EVERY
            true = np.array([came(at + i / 4) for i in range(n)], dtype=float)
            tracks = ThermalModel(coord._ctx._thermal_params).simulate_trajectory(
                state, np.asarray(plan.power_schedule[:n], dtype=float),
                WeatherSeries(outdoor_temps=true, wind_speeds=np.full(n, 2.0)))
            inside = np.asarray(tracks.room)[1:n + 1]
            room += list(inside)
            short += float(np.sum(np.clip(coord._ctx._opt_config.min_temp - inside, 0.0, None))) / 4.0
            state = co.replace(coord._ctx._current_state, **{
                field: float(np.asarray(getattr(tracks, track))[n]) for field, track in FIELDS.items() if getattr(tracks, track) is not None})
        out[arm] = (round(short, 3), round(float(np.mean(room)), 3))
    return names[0], out


FIELDS = {"room_temperature": "room", "slab_temperature": "slab", "upper_floor_temperature": "upper",
          "lower_floor_temperature": "lower", "buffer_tank_temperature": "buffer", "upper_slab_temperature": "upper_slab"}


def cells(part):
    if part == "hour":
        kinds = itertools.product(*(houses.AXES[a].items() for a in ("zones", "valve", "dhw")))
        for (kind, bias) in itertools.product(kinds, (-3.0, 0.0, 3.0)):
            config = {k: v for _n, c in kind for k, v in c.items()}
            yield (" ".join(n for n, _c in kind) + f" {bias:+.0f} K", part, config, True,
                   (-5.0, 0.0), (-5.0 + bias, 0.0), 60, 2.0, 3)
    else:
        for weather, sensor, (zone, config) in itertools.product(ENDED, (False, True), houses.AXES["zones"].items()):
            yield (f"{weather} | {'thermometer' if sensor else 'none'} | {zone}", part, {**config, "dhw_enabled": False}, sensor,
                   weather, weather, 60 if weather.startswith("null") else -2, 12.0 if "storm" in weather else 2.0, 6)


def _resolve(names):
    told, came = names[4], names[5]
    if isinstance(told, str):
        told, came = ENDED[told]
    else:
        told, came = (lambda _h, v=told[0]: v), (lambda _h, v=came[0]: v)
    return live((*names[:4], told, came, *names[6:]))


if __name__ == "__main__":
    part = next((a for a in sys.argv[1:] if a in ("hour", "ended")), "hour")
    with multiprocessing.Pool(min(4, os.cpu_count() or 1)) as pool:
        rows = pool.map(_resolve, list(cells(part)), chunksize=1)
    colder = 0
    for name, out in rows:
        (short, mean), (was_short, was_mean) = out["with"], out["without"]
        colder += short > was_short + 0.3
        print(f"CELL {name}: under the minimum {short} K*h (without {was_short}), mean room {mean} C (without {was_mean})")
    nulls = [out for name, out in rows if "+0 K" in name or "null" in name]
    print(f"RESULT cells={len(rows)} count\nRESULT colder_cells={colder} count\nRESULT null_differences={sum(o['with'] != o['without'] for o in nulls)} count")
