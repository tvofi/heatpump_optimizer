#!/usr/bin/env python3
"""A house of zone groups made on the zone pages, run closed loop: what each zone gets when the plan reads its rooms.

    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/zone_rooms_closed_loop.py \
        [--house direct2,...] [--case cold,leaky,sun,warm] [--days 3] [--first indoor|rooms] [--offset K] [--outdoor C] \
        [--save FILE] [--load FILE] [--trace]

The zones are made by driving the setup flow's own steps. Every 30 min a whole coordinator cycle runs
(``_async_update_data``) on thermometers that read the plant, and the plant takes the plan's power for the two
15-minute steps that follow. The plant is a frozen copy of the house's own ThermalModel, so the plan errs only by what
a case adds to zone two: ``cold`` starts it at 18 C, ``leaky`` starts it at 18 C with 40 % more heat loss than entered,
``sun`` gives it 1.2 kW of sun from 10 to 15 that no forecast holds, ``warm`` starts every zone at 21 C. Houses named
``null_*`` are the null controls: one zone, two floors, zones that name a ``sensor_entity``, zones without a room
thermometer. In ``cool2`` the pump's own mode entity reads Cooling; run it with a warm ``--outdoor``. Run it from the root of the tree to measure; run it at both ends.

Each CELL line: kWh of electricity, its cost, starts of the pump, its shortest run in hours, a digest of every power,
temperature and learned figure, and per zone the K h and hours under the floor of the house's comfort band, the K h
under the target, the K h and hours over the band's top, the first hour at the floor or above, and the lowest and the
highest temperature. ``--first rooms`` lets the first zone's own rooms win over the indoor thermometer, which then reads
``--offset`` K away from them. ``--save`` keeps the stores and the plant at the end, ``--load`` starts from them: a
restart into another release.
"""
from __future__ import annotations

import argparse
import asyncio
import copy
import hashlib
import json
import logging
import os
import sys
from dataclasses import replace
from datetime import UTC, datetime, timedelta

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]

import numpy as np  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.helpers import storage  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from heatpump_optimizer import config_flow, coordinator as cm  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries  # noqa: E402
from heatpump_optimizer.zone_groups import with_zone_temperatures, zone_temperatures  # noqa: E402

T0 = datetime(2027, 1, 12, 12, 0, tzinfo=UTC)
BUFFER = {"buffer_tank_volume": 500.0, "buffer_tank_temp_entity": "sensor.buffer"}
DHW = {"dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.dhw"}
VALVE = {"mixing_valve_mode": "manual", **BUFFER}
NO_DHW = {"dhw_enabled": False, "dhw_tank_volume": 0.0}
#: name -> (each zone's emitter, settings, how zones are read)
HOUSES = {
    "direct2": (("direct",) * 2, NO_DHW, "rooms"), "direct3": (("direct",) * 3, NO_DHW, "rooms"),
    "slab2": (("slab",) * 2, NO_DHW, "rooms"), "slab3": (("slab",) * 3, NO_DHW, "rooms"),
    "valve2": (("direct", "slab"), {**NO_DHW, **VALVE}, "rooms"), "valve3": (("direct", "slab", "direct"), {**NO_DHW, **VALVE}, "rooms"),
    "tanks2": (("direct",) * 2, {**DHW, **VALVE}, "rooms"),
    "wood2": (("direct", "slab"), {**DHW, **VALVE, "wood_furnace_enabled": True, "wood_tank_volume": 500.0}, "rooms"),
    "combi2": (("direct",) * 2, {**DHW, **VALVE, "combi_store": "layered"}, "rooms"),
    "lift2": (("direct",) * 2, {**NO_DHW, "room_lift_enabled": True}, "rooms"),
    "unheated3": (("direct", "direct", "none"), NO_DHW, "rooms"),
    "cool2": (("direct",) * 2, {**NO_DHW, "heat_pump_mode_entity": "select.mode"}, "rooms"),
    "null_one": ((), NO_DHW, ""), "null_floors": ((), {**NO_DHW, "two_zone_mode": "on"}, ""),
    "null_sensor2": (("direct",) * 2, NO_DHW, "sensor"), "null_sensor3": (("slab",) * 3, NO_DHW, "sensor"),
    "null_bare2": (("direct",) * 2, NO_DHW, "bare"), "null_valve_bare2": (("direct", "slab"), {**DHW, **VALVE}, "bare"),
}


class LoopHass(FakeHass):
    """Runs the tasks the integration starts, the loaders of its stores among them; the plain fake drops them."""

    def async_create_task(self, coro, name=None, eager_start=True):
        self._tasks.append(asyncio.get_running_loop().create_task(coro))
        return self._tasks[-1]


async def form(emitters, base, read, first_rooms):
    """The entry the setup flow's zone steps leave for these zones."""
    if not emitters:
        return dict(base)
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass, flow._data = FakeHass(), dict(base)

    async def done(user_input=None):
        return {"type": "done"}

    flow.async_step_dhw = done
    rooms = [*(["sensor.first"] if first_rooms else []), *(f"sensor.zone{i}" for i in range(2, len(emitters) + 1))]
    await flow.async_step_zone_groups(None)
    for i, emitter in enumerate(emitters, 1):
        asked = {"room_temperature_entities": rooms, "zone_pick": "add"}
        assert (await flow.async_step_zone_groups(asked)).get("step_id") == "zone_group"
        own = ["sensor.first"] if i == 1 and first_rooms else [f"sensor.zone{i}"] if i > 1 and read == "rooms" else []
        got = await flow.async_step_zone_group({
            "zone_label": f"z{i}", "zone_rooms": own, "zone_emitter": emitter, "zone_area_m2": 40.0 if i == 1 else 30.0,
            "zone_loss_factor": 1.0, **({"zone_day_c": 16.0} if emitter == "none" else {})})
        assert not got.get("errors"), got
    assert (await flow.async_step_zone_groups({"room_temperature_entities": rooms, "zone_pick": "done"}))["type"] == "done"
    if read == "sensor":
        for i, group in enumerate(flow._data["zone_groups"][1:], 2):
            group["sensor_entity"] = f"sensor.zone{i}"
    return flow._data


def price(at):
    hour = at.hour + at.minute / 60.0
    return round(float(0.9 + 0.5 * np.sin((hour - 4.0) / 12.0 * np.pi) + 0.4 * (7 <= hour < 9) + 0.5 * (17 <= hour < 20) + 0.1 * (at.day % 3)), 4)


def outdoor(at, base):
    return round(base + 3.0 * float(np.sin((at.hour + at.minute / 60.0 - 9.0) / 12.0 * np.pi)), 2)


class Plant:
    def __init__(self, coord, case, kept):
        params = copy.deepcopy(coord._ctx._thermal_params)
        self.model, self.case, self.params = ThermalModel(params), case, params
        self.state = replace(
            coord._ctx._current_state, room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, slab_temperature=24.0)
        air, slab = (x.copy() for x in zone_temperatures(params, self.state))
        if len(air) > 1 and case in ("cold", "leaky"):
            air[1], slab[1] = 18.0, 20.0
        if kept:
            air, slab = np.array(kept["air"]), np.array(kept["slab"])
            self.state = replace(self.state, buffer_tank_temperature=kept["buffer"], dhw_temperature=kept["dhw"])
        self.state = with_zone_temperatures(params, self.state, air, slab)

    def air(self):
        return zone_temperatures(self.params, self.state)[0]

    def step(self, at, kw, dhw_kw, base):
        out, n = outdoor(at, base), np.zeros(1)
        weather = WeatherSeries(outdoor_temps=np.array([out]), wind_speeds=n + 3.0, precipitation=n, solar_radiation=n, humidity=n + 85.0)
        hour = at.hour + at.minute / 60.0
        # One space step; the hot-water tank by its own balance, at a COP of 2.8 and 0.05 kW of standing loss.
        self.state = self.model.simulate_step(self.state, kw, out, 3.0, 0.0, 0.0, humidity=85.0, hour_of_day=hour)
        if self.params.dhw_enabled:
            net = 2.8 * dhw_kw - 0.05 - float(self.model.dhw_draw_rates(np.array([hour]))[0])
            per_k = self.params.dhw_tank_volume * 1.163e-3
            self.state = replace(self.state, dhw_temperature=float(np.clip(self.state.dhw_temperature + 0.25 * net / per_k, 8.0, 65.0)))
        air, slab = (x.copy() for x in zone_temperatures(self.params, self.state))
        if len(air) > 1 and self.case in ("leaky", "sun"):
            extra = 1.2 * (10 <= hour < 15) if self.case in ("sun",) else -0.4 * self.params.zone_heat_losses[1] * (air[1] - out)
            air[1] += extra * 0.25 / self.params.zones[1].thermal_mass_kwh_per_k
            self.state = with_zone_temperatures(self.params, self.state, air, slab)


def row(z, air, plant, bounds):
    """One zone's comfort over the run."""
    own, rows = plant.params.zones[z] if plant.params.nzone_active else None, []
    for at, t in air:
        hour = at.hour + at.minute / 60.0
        low, high = bounds.get_temp_bounds(hour, when=at)
        target = bounds.get_comfort_temp(hour, when=at)
        if own is not None and own.comfort_day_c is not None:
            low, target = low + own.comfort_day_c - target, own.comfort_day_c
        rows.append((t[z], low, target, high))
    v, low, target, high = np.array(rows).T
    ok = np.nonzero(v >= low - 0.05)[0]
    return (f"z{z + 1}[under {0.25 * np.clip(low - v, 0, None).sum():.1f}Kh/{0.25 * (v < low - 0.05).sum():.1f}h "
            f"below-target {0.25 * np.clip(target - v, 0, None).sum():.1f}Kh over {0.25 * np.clip(v - high, 0, None).sum():.1f}Kh/"
            f"{0.25 * (v > high + 0.05).sum():.1f}h floor@{0.25 * ok[0] if ok.size else -1:.1f}h {v.min():.2f}..{v.max():.2f}]")


async def run(name, case, opt):
    emitters, extra, read = HOUSES[name]
    kept = json.load(open(opt.load)) if opt.load else None
    t0 = datetime.fromisoformat(kept["at"]) if kept else T0
    dt_util.freeze(t0)
    storage._reset_store_disk()
    if kept:
        storage._DISK.update(kept["disk"])
        storage._VERSIONS.update(kept["versions"])
    config = await form(emitters, {
        "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        **extra}, read, bool(opt.offset or opt.first in ("rooms",)))
    hass, now = (LoopHass if opt.load else FakeHass)(), t0
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=config))

    async def nothing():
        return None

    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = nothing
    await asyncio.gather(*getattr(hass, "_tasks", []))
    plant, trace, air, kw = Plant(coord, case, kept), [], [], []
    bounds, cost, kwh = coord._ctx._opt_config, 0.0, 0.0
    for _cycle in range(int(opt.days * 48)):
        dt_util.freeze(now)
        temps, s = plant.air(), plant.state
        reads = {"sensor.indoor": temps[0] + opt.offset, "sensor.first": temps[0], "sensor.outdoor": outdoor(now, opt.outdoor),
                 "sensor.buffer": s.buffer_tank_temperature, "sensor.dhw": s.dhw_temperature,
                 **{f"sensor.zone{i}": t for i, t in enumerate(temps[1:], 2)}}
        for eid, value in reads.items():
            hass.states.set(eid, FakeState(f"{value:.1f}", unit="°C", last_updated=now))
        hass.states.set("select.mode", FakeState("Cooling", attributes={"options": ["Heating", "Cooling", "Off"]}, last_updated=now))
        hour = now.replace(minute=0)
        coord._prices = [{"total": price(hour + timedelta(hours=h)), "level": "NORMAL", "starts_at": (hour + timedelta(hours=h)).isoformat()}
                         for h in range(-2, 50)]
        coord._weather_forecast = [
            {"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": outdoor(hour + timedelta(hours=h), opt.outdoor),
             "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(-1, 50)]
        await coord._async_update_data()
        result, learned = coord._optimization_result, coord._learned
        for k in range(2):
            at = now + timedelta(minutes=15 * k)
            i = min(range(len(result.power_schedule)), key=lambda j: abs((result.timestamps[j] - at).total_seconds()))
            space, dhw = float(result.power_schedule[i]), float((getattr(result, "dhw_power_schedule", None) or [0.0] * (i + 1))[i])
            plant.step(at, space, dhw, opt.outdoor)
            kw.append(space + dhw)
            kwh += 0.25 * (space + dhw)
            cost += 0.25 * (space + dhw) * price(at)
            air.append((at, plant.air()))
            trace.append((round(space, 9), round(dhw, 9), [round(float(t), 9) for t in plant.air()]))
        trace.append((learned.house_heat_loss_scale, learned.house_heat_loss_samples,
                      sorted((k, v.ratio, v.samples) for k, v in learned.splits.items()), result.status))
        if opt.trace:
            seen = coord._ctx._current_state.zone_temperatures
            print(f"  {now:%d %H:%M} true={np.round(temps, 2).tolist()} plan={None if seen is None else np.round(seen, 2).tolist()} "
                  f"kW={np.round(kw[-2:], 2).tolist()} scale={learned.house_heat_loss_scale:.3f} {result.status}")
        now += timedelta(minutes=30)
    if opt.save:
        await coord.async_shutdown()
        a, sl = zone_temperatures(plant.params, plant.state)
        json.dump({"at": now.isoformat(), "disk": storage._DISK, "versions": storage._VERSIONS, "air": a.tolist(), "slab": sl.tolist(),
                   "buffer": plant.state.buffer_tank_temperature, "dhw": plant.state.dhw_temperature}, open(opt.save, "w"))
    on = [v > 0.05 for v in kw]
    runs = [len(r) for r in "".join("1" if v else "0" for v in on).split("0") if r]
    digest = hashlib.sha1(json.dumps(trace).encode()).hexdigest()[:12]
    print(f"CELL {name} {case} first={opt.first} offset={opt.offset} out={opt.outdoor} layout={plant.params.topology_layout} kwh={kwh:.2f} cost={cost:.2f} "
          f"starts={sum(b and not a for a, b in zip([False, *on], on))} shortest={0.25 * min(runs, default=0):.2f}h "
          f"scale={learned.house_heat_loss_scale:.4f}/{learned.house_heat_loss_samples} sha={digest} "
          + " ".join(row(z, air, plant, bounds) for z in range(len(air[0][1]))), flush=True)


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--house", default="direct2")
    ask.add_argument("--case", default="cold")
    ask.add_argument("--days", type=float, default=3.0)
    ask.add_argument("--first", default="indoor", choices=("indoor", "rooms"))
    ask.add_argument("--offset", type=float, default=0.0)
    ask.add_argument("--outdoor", type=float, default=-3.0)
    ask.add_argument("--save")
    ask.add_argument("--load")
    ask.add_argument("--trace", action="store_true")
    opt = ask.parse_args()
    logging.disable(logging.CRITICAL)
    if opt.first in ("rooms",):
        read_groups = cm.read_groups
        cm.read_groups = lambda reader, groups, indoor_c, *rest: read_groups(
            reader, groups, None if groups and groups[0].rooms else indoor_c, *rest)
    for name in opt.house.split(","):
        for case in opt.case.split(","):
            asyncio.run(run(name, case, opt))


if __name__ == "__main__":
    main()
