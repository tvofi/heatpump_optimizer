#!/usr/bin/env python3
"""A mixing valve's outlet probe that reads some kelvin off, and what the learnt curve shift makes of it.

Without ``--loop``: twelve hours of ``ValveCurveShift.observe``, a cycle each quarter, for a valve on the planned curve of 40 C,
8 K under it and 5 K over it. The tank starts at 46 C and cools 1 K a quarter to the curve the plan believes. Each row is one valve
and one probe: the lowest, highest and last shift, K, and the last tank temperature, C. Takes a second.

With ``--loop``: a whole entry, set up as Home Assistant does, over a simulated house. The plant is the package's own one-step
physics with the parameters of the first cycle, never learnt, and a valve set ``--true`` K off the planned curve; the probe reads
``--off`` K off. It prints cost, kWh, the coldest room against the target of 21 C, the Kelvin hours under 20 C and the shift. 30 hours
take one to four minutes. ``--lag`` is the share of the last reading a pipe probe still holds, ``--noise`` its scatter, K.

    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r13_outlet_offset.py
    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r13_outlet_offset.py --loop --off -2 --house cold

Null controls: ``--off 0`` with ``--true 0`` and with ``--true -6`` read the same on main and with the repair.
From the root of the tree to measure; run this file by its path for another tree.
"""
from __future__ import annotations

import argparse
import asyncio
import math
import os
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone

for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")
sys.path[:0] = ["tests/hastub", "custom_components", "tests"]

from heatpump_optimizer import valve_store  # noqa: E402

TARGET, EVERY = 21.0, 30
#: Outdoor mean (C), house loss (kW/K) and the pump's electrical power (kW): a curve near 34, 30 and 40 C.
HOUSES = {"cold": (-5.0, 0.16, 2.0), "mild": (1.0, 0.16, 2.0), "hot-curve": (-5.0, 0.24, 5.0)}


def day(error_k: float, set_k: float, curve: float = 40.0, tank: float = 46.0) -> tuple[float, float, float, float]:
    """Lowest, highest and last shift and the last tank temperature."""
    shift, seen = valve_store.ValveCurveShift(), []
    for k in range(48):
        shift.observe(min(tank, curve + set_k) + error_k, tank, (20.0,), TARGET, curve, mode="manual", max_flow_c=60.0, now_h=k / 4)
        seen.append(shift.current(k / 4))
        tank = max(tank - 1.0, curve + seen[-1])
    return min(seen), max(seen), seen[-1], tank


async def loop(a: argparse.Namespace) -> str:
    """One simulated house under a whole entry."""
    import numpy as np
    from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry
    from homeassistant.helpers import storage
    from homeassistant.util import dt as dt_util

    import heatpump_optimizer as integration
    from heatpump_optimizer import coordinator, zone_physics
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalState

    mean, loss, power = HOUSES[a.house]
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    now = datetime(2026, 1, 14, 12, 7, tzinfo=timezone.utc)
    rng, tasks = np.random.default_rng(7), []

    def price(t: datetime) -> float:
        return 2.9 if 17 <= t.hour < 20 or t.hour in (7, 8) else 0.5 if t.hour < 5 else 1.2

    def outdoor(t: datetime) -> float:
        return mean - 3.0 * math.cos(2 * math.pi * (t.hour + t.minute / 60 - 3) / 24)

    def feed(c: object) -> None:
        async def prices() -> None:
            h = dt_util.now().replace(minute=0, second=0, microsecond=0)
            c._prices = [{"total": price(h + timedelta(hours=k)), "level": "NORMAL", "starts_at": (h + timedelta(hours=k)).isoformat()}
                         for k in range(-2, 34)]

        async def weather() -> None:
            h = dt_util.now().replace(minute=0, second=0, microsecond=0)
            c._weather_forecast = [{"datetime": (h + timedelta(hours=k)).isoformat(), "temperature": outdoor(h + timedelta(hours=k)),
                                    "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0} for k in range(48)]

        async def none() -> None:
            return None
        c._fetch_tibber_prices, c._fetch_weather_forecast, c._fetch_solar_forecast = prices, weather, none

    class Hass(FakeHass):
        def async_create_task(self, coro: object, name: object = None, eager_start: bool = True) -> object:
            tasks.append(asyncio.ensure_future(coro))
            return tasks[-1]

        async_create_background_task = async_create_task

    async def drain() -> None:
        while tasks:
            await tasks.pop()

    storage._reset_store_disk()
    coordinator._run_in_process = lambda fn, args, _cancelled=None: fn(*args)
    hass = Hass()
    hass.bus.async_fire = lambda *_a, **_k: None
    entry = FakeEntry(entry_id="e1", options={}, data={
        "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "heat_pump_power_entity": "sensor.power", "heat_pump_switch_entity": "switch.hp", "heat_pump_mode_entity": "select.mode",
        "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow", "pump_duty_mode": "control", "frost_hold": False,
        "price_prior_enabled": False, "dhw_enabled": False, "dhw_tank_volume": 0.0, "mixing_valve_mode": "manual",
        "mixing_valve_target": TARGET, "buffer_tank_volume": 500.0, "buffer_max_temperature": 60.0,
        "buffer_tank_temp_entity": "sensor.buffer", "valve_outlet_temp_entity": "sensor.outlet",
        "house_heat_loss_coefficient": loss, "heat_pump_max_power": power,
        **({"two_zone_enabled": True, "lower_floor_temp_entity": "sensor.lower"} if a.zones == 2 else {})})
    state = ThermalState(room_temperature=20.5, slab_temperature=23.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
                         outdoor_temperature=outdoor(now), buffer_tank_temperature=30.0)

    def rooms() -> list[float]:
        return [state.upper_floor_temperature, state.lower_floor_temperature] if a.zones == 2 else [state.room_temperature]

    def touch(outlet: float) -> None:
        dt_util.freeze(now)
        seen = {"sensor.indoor": rooms()[0], "sensor.lower": rooms()[-1], "sensor.buffer": state.buffer_tank_temperature,
                "sensor.outdoor": outdoor(now), "sensor.outlet": outlet}
        for name, value in seen.items():
            hass.states.set(name, FakeState(f"{value:.2f}", unit="\u00b0C", last_updated=now))
        hass.states.set("sensor.power", FakeState("1.2", unit="kW", last_updated=now))
        hass.states.set("switch.hp", FakeState("on", last_updated=now))
        hass.states.set("select.mode", FakeState("Heating", attributes={"options": ["Heating"]}, last_updated=now))
        hass.states.set("number.flow", FakeState("35", attributes={"min": 20, "max": 55, "step": 1}, last_updated=now))

    touch(state.buffer_tank_temperature + a.off)
    built = coordinator.HeatPumpOptimizerCoordinator.__init__

    def init(c: object, *args: object, **kw: object) -> None:
        built(c, *args, **kw)
        feed(c)
    coordinator.HeatPumpOptimizerCoordinator.__init__ = init
    try:
        await ha_setup_entry(integration, hass, entry)
    finally:
        coordinator.HeatPumpOptimizerCoordinator.__init__ = built
    await drain()
    c = entry.runtime_data
    plant = ThermalModel(replace(c._thermal_model.params, valve_curve_shift_k=a.true))
    shifted, cost, kwh, cold, lowest, held, shifts = valve_store.shifted_flow_set, 0.0, 0.0, 0.0, 99.0, None, []
    for _ in range(int(a.hours * 60 / EVERY)):
        plan = c._optimization_result
        for kw in ([float(x) for x in plan.power_schedule[:EVERY // 15]] if plan is not None else [0.0] * (EVERY // 15)):
            for _step in range(3):
                # the valve's own curve holds whatever the rooms read: the shift of the model stops at the target
                zone_physics.shifted_flow_set = lambda flow, p, _rooms, target=None: np.minimum(p.buffer_max_temp, flow + a.true)
                try:
                    state = plant.simulate_step(state, kw, outdoor(now), 2.0, 0.0, 0.0, 5 / 60, humidity=80.0,
                                                hour_of_day=now.hour + now.minute / 60)
                finally:
                    zone_physics.shifted_flow_set = shifted
                lowest = min(lowest, *rooms())
                cold += sum(max(0.0, TARGET - 1.0 - x) for x in rooms()) / a.zones * 5 / 60
                cost, kwh, now = cost + price(now) * kw * 5 / 60, kwh + kw * 5 / 60, now + timedelta(minutes=5)
        outlet = min(state.buffer_tank_temperature, plant.flow_target_for_indoor(TARGET, outdoor(now)) + a.true)
        held = outlet if held is None else outlet + a.lag * (held - outlet)
        touch(held + a.off + a.noise * rng.standard_normal())
        await c.async_refresh()
        await drain()
        shifts.append(float(c._thermal_model.params.valve_curve_shift_k))
    return (f"cost {cost:.1f} kWh {kwh:.1f} coldest {lowest - TARGET:+.2f} K under20 {cold:.2f} Kh "
            f"shift {min(shifts):+.1f} to {max(shifts):+.1f}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--house", choices=HOUSES, default="cold")
    ap.add_argument("--zones", type=int, choices=(1, 2), default=1)
    for name, default in (("off", 0.0), ("true", 0.0), ("lag", 0.0), ("noise", 0.0), ("hours", 30.0)):
        ap.add_argument(f"--{name}", type=float, default=default)
    a = ap.parse_args()
    if a.loop:
        print(f"{a.house}, {a.zones} zone(s), valve {a.true:+.0f} K, probe {a.off:+.0f} K: {asyncio.run(loop(a))}")
        return
    for set_k in (0.0, -8.0, 5.0):
        for error_k in (0.0, -1.0, -2.0, -3.0, -5.0, 2.0):
            low, high, last, tank = day(error_k, set_k)
            print(f"valve {set_k:+.0f} K, probe {error_k:+.0f} K: shift {low:+.1f} to {high:+.1f}, last {last:+.1f}, tank {tank:.1f}")


if __name__ == "__main__":
    main()
