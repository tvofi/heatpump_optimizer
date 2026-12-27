#!/usr/bin/env python3
"""The wood detector's cold side on an install with no buffer probe (R11-D12-wood-hp-tank-probe).

Round 11's D12 survey gap G1, carried into the tree with its fix:

    PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/wood_hp_tank_level.py

Instrumented symbols: ``external_heat.ExternalHeatDetector.update`` (the
``detector`` arms) and ``HeatPumpOptimizerCoordinator._update_external_heat_detection``
(the ``cycle`` arms), which builds the observation the detector folds.

``detector`` arms, the survey's own, hand ``hp_tank_temp`` straight in: ``probe``
45.0 (a buffer probe reading), ``absent`` None (the contract's "zero when any
needed sensor is missing"), ``default`` 40.0 (``ThermalState``'s dataclass
default) and ``seed30`` 30.0 (a plan seed). They measure the detector, which
the fix leaves alone, so they read the same at both ends.

``cycle`` arms run one coordinator state read (``_update_current_state``, which
reads the probes and then calls the detection) with a declared fire, wood 75/55 degC
and outlet 50 degC. They print the level the coordinator passed and what the
detector made of it: ``probe`` maps a buffer probe reading 45.0. Arm ``unmapped``
maps none and leaves the state at its default, the case the survey measured.
The perturbation: ``cycle unmapped`` reads hp_tank_temp=40.0 and non-zero free
heat while the coordinator hands the detector a modelled level, None and 0.000
once it passes only a measured one.

Rows: ``RESULT arm=<detector|cycle>:<arm> hp_tank_temp= free_heat_kw=
displacement= wood_energy_kwh=``.
"""
from __future__ import annotations

import asyncio
import os
import sys
from datetime import datetime, timezone

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path[:0] = ["tests", "custom_components"]

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.external_heat import (  # noqa: E402
    ExternalHeatConfig, ExternalHeatDetector, ExternalHeatObservation,
)


def _row(arm, hp, st):
    energy = "None" if st.wood_energy_kwh is None else f"{st.wood_energy_kwh:.2f}"
    print(f"RESULT arm={arm} hp_tank_temp={hp} free_heat_kw={st.free_heat_kw:.3f} "
          f"displacement={st.displacement:.3f} wood_energy_kwh={energy}")


def detector(hp):
    det = ExternalHeatDetector(ExternalHeatConfig(enabled=True))
    return det.update(ExternalHeatObservation(
        now=datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc),
        override=True, outlet_temp=50.0, wood_top=75.0, wood_bottom=55.0,
        hp_tank_temp=hp, space_demand_kw=6.0,
    ))


def cycle(buffer_probe):
    cfg = {
        "tibber_token": "x", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "wood_furnace_enabled": True, "external_heat_detection_enabled": True,
        "external_heat_entity": "input_boolean.stove",
        "wood_tank_top_entity": "sensor.wood_top",
        "wood_tank_bottom_entity": "sensor.wood_bottom",
        "valve_outlet_temp_entity": "sensor.outlet",
    }
    states = {"sensor.indoor": "21.0", "sensor.outdoor": "5.0", "sensor.wood_top": "75.0",
              "sensor.wood_bottom": "55.0", "sensor.outlet": "50.0"}
    if buffer_probe is not None:
        cfg["buffer_tank_temp_entity"] = "sensor.buffer"
        states["sensor.buffer"] = f"{buffer_probe}"
    coord = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
    coord._snapshots_loaded = True
    now = datetime.now(timezone.utc)
    for entity, value in states.items():
        coord.hass.states.set(entity, FakeState(value, last_updated=now, unit="°C"))
    coord.hass.states.set("input_boolean.stove", FakeState("on", last_updated=now))
    seen = []
    real = coord._external_heat.update
    coord._external_heat.update = lambda obs: (seen.append(obs), real(obs))[1]
    asyncio.run(coord._update_current_state())
    return seen[-1].hp_tank_temp, coord._external_heat.state


for arm, hp in (("probe", 45.0), ("absent", None), ("default", 40.0), ("seed30", 30.0)):
    _row(f"detector:{arm}", hp, detector(hp))
for arm, probe in (("probe", 45.0), ("unmapped", None)):
    _row(f"cycle:{arm}", *cycle(probe))
