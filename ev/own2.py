"""The coordinator's cycle over a plant of the reviewer's own: plain Euler steps of one minute, nothing taken from the model.

usage: own.py same | own.py groups, PYTHONPATH naming the tree under test.
"""
import asyncio
import math
import sys
from datetime import datetime, timedelta, timezone
from unittest import mock

import numpy as np
from homeassistant.util import dt as dt_util
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import coordinator as cm

COORD = cm.HeatPumpOptimizerCoordinator


async def inline(_hass, job, *args):
    return job(*args)


class Plant:
    """Air and slab per zone, kW, kWh/K, hours. ``ua`` is the true loss."""

    def __init__(self, ua, air, slab, k, share, cond, gains, start=21.0):
        self.ua, self.air, self.slab, self.k = map(np.array, (ua, air, slab, k))
        self.share, self.cond, self.gains = np.array(share, float), np.array(cond, float), gains
        n = len(ua)
        self.t, self.s = np.full(n, start), np.full(n, start + 2.0)

    def step(self, heat, calls, out, hours):
        open_ = self.share * calls
        q = heat * open_ / open_.sum() if open_.sum() > 0 else heat * self.share / self.share.sum()
        area, dt = np.full(len(self.t), 1.0 / len(self.t)), 1.0 / 60.0
        for _ in range(round(hours / dt)):
            flux = np.where(self.slab > 0, self.k * (self.s - self.t), q)
            nodes = self.t[None, :] - self.t[:, None]
            dtemp = (flux - self.ua * (self.t - out) + (self.cond * nodes).sum(axis=1) + self.gains * area) / self.air
            dslab = np.where(self.slab > 0, (q - flux) / np.maximum(self.slab, 1e-9), 0.0)
            self.t, self.s = self.t + dt * dtemp, self.s + dt * dslab


def drive(coord, plant, minutes, days, seed, climates, sensors, duties, late=0, noise=0.05, sets=None, base_ua=0.2, dead=()):
    """``climates``/``sensors``: entity per zone. ``late``: cycles a thermostat's report lags."""
    rng, h, trace, k = np.random.default_rng(seed), minutes / 60.0, [], len(plant.t)
    calls, past, walk = np.ones(k), [], 0.0
    report = {"groups": {g.group_id: {"verdict": "separable"} for g in getattr(coord._thermal_params, "zone_groups", ())}}
    states = coord.hass.states._states
    with mock.patch.object(cm.room_record, "report_of", lambda _c: report), mock.patch.object(cm, "_await_process", inline), asyncio.Runner() as loop:
        for i in range(int(days * 24 / h)):
            dt_util.freeze(datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=minutes * i))
            hour = (i * h) % 24
            walk = 0.99 * walk + rng.normal(0, 0.35 * math.sqrt(2 * h))
            out, seen = -2 + 4 * math.sin(2 * math.pi * (hour - 9) / 24) + walk, plant.t + rng.normal(0, noise, k)
            if sets is not None:
                calls = np.where(plant.t < np.array(sets) - 0.15, 1.0, np.where(plant.t > np.array(sets) + 0.15, 0.0, calls))
            elif i % max(1, round(1.5 / h)) == 0:
                calls = (rng.random(k) < np.resize(duties, k)).astype(float)
            past.append(calls)
            told = past[max(0, len(past) - 1 - late)]
            heat = 1.1 * calls.sum() / k * 5.0 if sets is not None else min(6.0, max(0.0, base_ua * (21 - out) - plant.gains + 1.5 * (21 - plant.t.mean())))
            for name, value, unit in (("sensor.indoor", seen[0], "°C"), ("sensor.outdoor", out, "°C"), *((s, t, "°C") for s, t in zip(sensors, seen) if s)):
                states[name] = FakeState("unavailable" if name in dead else str(value), unit=unit)
            for c, t, on in zip(climates, seen, told):
                if c:
                    states[c] = FakeState("heat", attributes={"current_temperature": float(t), "temperature": 21.0, "hvac_action": "heating" if on else "idle"})
            loop.run(coord._update_current_state())
            power = heat / coord._thermal_model.compute_cop(out)
            states["sensor.power"] = FakeState(str(power), unit="kW")
            coord._current_action = {"power": power}
            plant.step(heat, calls, out, h)
            s = coord._ctx._current_state
            trace.append((coord._house_heat_loss_scale, *(v.ratio for v in coord._splits.values()), s.slab_temperature, s.lower_floor_temperature, s.room_temperature))
    dt_util.freeze(None)
    return trace


BASE = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "heat_loss_coefficient": 0.2, "internal_gains": 0.3, "heat_pump_power_entity": "sensor.power"}


def house(**more):
    return COORD(FakeHass({}), FakeEntry(data={**BASE, **more}))


FLOORS = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
if sys.argv[1] == "same":
    ONE = dict(ua=[0.24], air=[6.0], slab=[8.0], k=[1.0], share=[1.0], cond=[[0.0]])
    TWO = dict(ua=[0.11, 0.13], air=[3.0, 8.0], slab=[0.0, 8.0], k=[1.0, 1.0], share=[0.5, 0.5], cond=[[0, 0.1], [0.1, 0]])
    for name, data, spec, sens in (
        ("one zone", {}, ONE, [None]), ("two floors", FLOORS, TWO, [None, None]),
        ("two floors, lower read", {**FLOORS, "lower_floor_temp_entity": "sensor.low"}, TWO, [None, "sensor.low"]),
        ("gains and sun learned", {**FLOORS, "lower_floor_temp_entity": "sensor.low", "internal_gains_learning_enabled": True, "solar_aperture_learning_enabled": True}, TWO, [None, "sensor.low"])):
        for minutes in (30, 10):
            coord = house(**data)
            trace = drive(coord, Plant(**spec, gains=0.3), minutes, 1.5, 7, [None] * len(sens), sens, (1.0,))
            counts = (coord._house_heat_loss_samples, *(v.samples for v in coord._splits.values()))
            print(name, minutes, counts, [v.hex() for v in trace[-1]], hash(tuple(v.hex() for row in trace for v in row)))
    sys.exit(0)

from heatpump_optimizer import zone_groups as zg  # noqa: E402


def groups(masses, uas, shares, slabs, cond=0.05):
    n = len(masses)
    return tuple(zg.ZoneGroupSpec(
        f"g{i}", f"L{i}", rooms=(f"climate.r{i}",), sensor_entity=f"sensor.g{i}", thermal_mass_kwh_per_k=masses[i], ua_share=uas[i], emitter_share=shares[i],
        emitter_kind="slab" if slabs[i] else "direct", slab_mass_kwh_per_k=slabs[i], slab_transfer_kw_per_k=0.6 if slabs[i] else 0.0,
        adjacency=((f"g{i + 1}", cond),) if i + 1 < n else ()) for i in range(n))


def uneven(name, true, level=1.0, minutes=30, days=6, seed=1, **how):
    """Four groups unlike each other in mass, loss, share and emitter; the configuration is the truth but for ``true`` and ``level``."""
    masses, uas, shares, slabs = (1.2, 3.0, 2.0, 1.6), (1.0, 2.0, 1.5, 0.8), (1.0, 2.2, 1.4, 0.7), (0.0, 3.0, 0.0, 1.5)
    specs = groups(masses, uas, shares, slabs)
    coord = house(zone_groups=zg.serialize_zone_groups(specs), room_temperature_entities=[f"climate.r{i}" for i in range(4)])
    base = np.array(coord._thermal_params.zone_loss_bases)
    cond = np.zeros((4, 4))
    for i in range(3):
        cond[i, i + 1] = cond[i + 1, i] = 0.05
    plant = Plant(level * base * np.array(true), masses, slabs, [0.6] * 4, shares, cond, 0.3)
    drive(coord, plant, minutes, days, seed, [f"climate.r{i}" for i in range(4)], [f"sensor.g{i}" for i in range(4)], (0.5, 0.35, 0.7, 0.45), base_ua=float(base.sum()) * level, **how)
    got = [coord._splits[f"g{i}"].ratio for i in (1, 2, 3)]
    print(f"{name:44} seed {seed}: ratios {np.round(got, 3)} true {np.round(np.array(true[1:]) / true[0], 3)} level {coord._house_heat_loss_scale:.3f} true {level * true[0]:.3f} "
          f"counts {[coord._splits[f'g{i}'].samples for i in (1, 2, 3)]} {coord._house_heat_loss_samples} window {coord._vent_cusum.tripped}", flush=True)


OFF, RIGHT = (1.0, 0.7, 1.4, 1.0), (1.0,) * 4
if len(sys.argv) > 2:
    exec(open(sys.argv[2]).read()); sys.exit(0)
for seed in (1, 2):
    uneven("null: configured right", RIGHT, seed=seed)
    uneven("ratios off", OFF, seed=seed)
    uneven("ratios off, level 1.25", OFF, level=1.25, seed=seed)
uneven("first group's own loss off (level carries it)", (1.3, 1.0, 1.0, 1.0))
uneven("ratios off, 10-minute cycles", OFF, minutes=10, days=4)
uneven("ratios off, report one cycle late", OFF, late=1)
uneven("ratios off, report one 10-minute cycle late", OFF, late=1, minutes=10, days=4)
uneven("own thermostats, first 2.5 K warmer", OFF, sets=(23.5, 21.0, 21.0, 21.0))
uneven("own thermostats, null", RIGHT, sets=(21.0, 21.0, 21.0, 21.0))
