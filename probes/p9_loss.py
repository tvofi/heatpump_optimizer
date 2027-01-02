#!/usr/bin/env python3
"""p9_loss.py <minimum_kw> <kind> [interval_min] [mean_outdoor_c] [days]: the heat loss a house learns when its pump runs itself.

The house IS the coordinator's own model (a frozen copy, so the learner owes a scale of 1.0), walked minute by minute, no sun.
Outdoor temperature swings 5 C either way over the day, coldest at 05:00. The pump keeps its own flow temperature:
  inverter   it modulates, and draws what holds the curve's slab temperature, 0.25 kW at the least;
  onoff:<kw> it runs at <kw> under the curve less 0.3 C and stops over the curve plus 0.3 C.
The plan asks for the configured minimum in the hours the house needs 70 % of it or more, and for nothing in the others.
Every cycle is the tree's own _update_current_state, with a room, an outdoor and a power sensor and no slab probe; the meter's
changes inside a cycle go to the tree's own cycle_draw. Printed day by day: the learned scale and the slab estimate's error.
"""
import asyncio
import copy
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import numpy as np

import homeassistant.util.dt as dt_util
from harness import FakeState, learners_of
from heatpump_optimizer import cycle_draw
from heatpump_optimizer.thermal_model import ThermalState
from plants import _t2_coord

arg = sys.argv[1:]
LOW, KIND = float(arg[0]), arg[1]
MINUTES, MEAN_OUT, DAYS = (float(arg[i]) if len(arg) > i else d for i, d in ((2, 30), (3, 4.0), (4, 21)))
ONOFF = float(KIND.split(":")[1]) if KIND.startswith("onoff") else None
START, STANDBY = datetime(2026, 11, 2, tzinfo=timezone.utc), 0.03

c = _t2_coord(indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor", heat_pump_power_entity="sensor.power",
              min_electrical_power=LOW, max_electrical_power=max(5.0, 1.2 * LOW), optimization_interval=MINUTES, dhw_enabled=False)
truth = copy.deepcopy(c._thermal_model)
p = truth.params


def outdoor(minute):
    return MEAN_OUT - 5.0 * float(np.cos((minute / 1440 - 5 / 24) * 2 * np.pi))


def curve(out):
    return 21.0 + max(0.0, p.heat_loss_coefficient * (21.0 - out) - p.internal_gains) / p.slab_heat_transfer


def put(entity, value, unit):
    c.hass.states.set(entity, FakeState(str(round(value, 3)), attributes={"unit_of_measurement": unit}))


house = ThermalState(room_temperature=21.0, slab_temperature=curve(outdoor(0)), outdoor_temperature=outdoor(0))
kw, on, asked, meter = STANDBY, False, 0.0, cycle_draw.draw_of(c)
days, errors, room, passed = [], [], [], 0
try:
    for m in range(int(DAYS * 1440) + 1):
        now = START + timedelta(minutes=m)
        out = outdoor(m)
        dt_util.freeze(now)
        if m % MINUTES == 0:
            put("sensor.indoor", house.room_temperature, "\u00b0C")
            put("sensor.outdoor", out, "\u00b0C")
            put("sensor.power", kw, "kW")
            c._current_action = {"mode": "auto", "power": asked}
            before = learners_of(c).house_heat_loss_samples
            asyncio.run(c._update_current_state())
            passed += learners_of(c).house_heat_loss_samples > before
            errors.append(c._ctx._current_state.slab_temperature - house.slab_temperature)
            heat_kw = max(0.0, p.heat_loss_coefficient * (21.0 - out) - p.internal_gains)
            asked = LOW if heat_kw / float(truth.compute_cop(out)) >= 0.7 * LOW else 0.0
        if m and m % 1440 == 0:
            days.append((learners_of(c).house_heat_loss_scale, float(np.mean(errors)), float(np.mean(room))))
            errors, room = [], []
        want = curve(out)
        if ONOFF is None:
            cop = float(truth.compute_cop(out))
            heat = p.slab_heat_transfer * (house.slab_temperature - house.room_temperature) + 2.0 * (want - house.slab_temperature) * p.slab_thermal_mass
            new = float(np.clip(heat / cop, 0.25, 5.0))
            new = new if abs(new - kw) > 0.02 else kw
        else:
            on = house.slab_temperature < want + 0.3 if on else house.slab_temperature < want - 0.3
            new = ONOFF if on else STANDBY
        if new != kw:
            kw = new
            meter.note(now, round(kw, 3))
        wind, rain = c._current_weather()
        house = replace(truth.simulate_step(house, kw if kw > 0.1 else 0.0, out, wind_speed=wind, precipitation=rain, solar_radiation=0.0,
                                            dt_hours=1 / 60, hour_of_day=(m % 1440) / 60), outdoor_temperature=out)
        room.append(house.room_temperature)
finally:
    dt_util.freeze(None)
print(f"minimum {LOW:g} kW, {KIND}, {MINUTES:g} min interval, {MEAN_OUT:g} C +- 5: {learners_of(c).house_heat_loss_samples} samples taken, "
      f"{passed} cycles; true scale 1.0")
print("   learned scale by day  ", [round(d[0], 3) for d in days])
print("   slab estimate - true  ", [round(d[1], 2) for d in days])
print("   room                  ", [round(d[2], 1) for d in days][:3], "...")
