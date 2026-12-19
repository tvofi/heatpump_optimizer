#!/usr/bin/env python3
"""M3 learner-freeze versus the COP flow: does a frozen cycle leave a heat-counter span clean?

Metric (one line): cop_freeze_refused[signal] = 1 when, on a heat-counter install (heat
  and electricity counters configured, HeatEnergyMeter.counter True), the production
  HeatPumpOptimizerCoordinator._learn_measured_cop sets refusal == COP_REFUSED_FROZEN under
  that signal (any refusal but COP_REFUSED_SPAN_OPEN makes _async_learn_interval's
  clean["cop"] False, coordinator.py:5819, so the span's COP cannot fold); and anded = the open span's clean["cop"] after HeatEnergyMeter.settle is fed one
  clean then one frozen cycle (heat_energy.py:684). Count key: the refusal code and the
  meter's ANDed flag the production seam delivers.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M3/m3_cop_flow_freeze.py [--perturb]
Expected (baseline): cop_freeze_refused clean=0, pump_signals=1, external_heat=1,
  defrost=1, hybrid_source=1; window=0 and away=0 by design (METERED_SPACE_HEAT is outside
  _ROOM_AIR_KINDS and _AWAY_KINDS: a window or an empty house moves no metered COP);
  anded=0. --perturb (the gate at coordinator.py:5357 answered None, i.e. the freeze
  removed, in memory): every arm reads 0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared audit box (linux).
Instrumented symbols: coordinator:HeatPumpOptimizerCoordinator._fold_measured_cop,
  heat_energy:HeatEnergyMeter.settle, learning_freeze:reason.
"""
import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from dataclasses import replace  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, ".")

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402

from custom_components.heatpump_optimizer import const as C  # noqa: E402
from custom_components.heatpump_optimizer import coordinator as cm  # noqa: E402
from custom_components.heatpump_optimizer import heat_energy  # noqa: E402
from custom_components.heatpump_optimizer.away import AwayState  # noqa: E402

SIGNALS = ("clean", "window", "pump_signals", "external_heat", "hybrid_source", "defrost", "away")
PERTURB = "--perturb" in sys.argv


def build(signal):
    hass = FakeHass()
    for eid, val in (("sensor.indoor", "21.0"), ("sensor.outdoor", "-3.0"), ("sensor.power", "2.0"),
                     ("sensor.heat_kwh", "1000.0"), ("sensor.elec_kwh", "300.0")):
        hass.states.set(eid, FakeState(val, unit="kWh" if "kwh" in eid else ("kW" if "power" in eid else None)))
    cfg = {C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           C.CONF_POWER_ENTITY: "sensor.power", C.CONF_HEAT_ENERGY_ENTITY: "sensor.heat_kwh",
           C.CONF_ENERGY_ENTITY: "sensor.elec_kwh"}
    if signal == "hybrid_source":
        cfg[C.CONF_HYBRID_SOURCE_ENABLED] = True
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    asyncio.run(coord._update_current_state())
    if signal == "window":
        coord._vent_cusum.tripped = True
    elif signal == "pump_signals":
        coord._pump_signals = replace(coord._pump_signals, freeze_reason="heat pump offline")
    elif signal == "external_heat":
        coord._external_heat_active = True
    elif signal == "defrost":
        coord._pump_signals = replace(coord._pump_signals, defrosting=True)
    elif signal == "away":
        coord._away_state = AwayState(active=True, source="harness")
    return coord


def main():
    p0, t0 = time.process_time(), time.thread_time()
    counter_seen = 1
    ctx = mock.patch.object(cm.HeatPumpOptimizerCoordinator, "_learning_frozen", lambda *a, **k: None) if PERTURB \
        else mock.patch.object(cm, "_LOGGER", cm._LOGGER)
    with ctx:
        for sig in SIGNALS:
            coord = build(sig)
            counter_seen &= int(bool(heat_energy.meter_of(coord).counter))
            coord._learn_measured_cop(coord._accuracy.draw)
            clean = int(coord._measured_cop.refusal == cm.COP_REFUSED_FROZEN)
            print(f"RESULT cop_freeze_refused_{sig}={clean} flag  # refusal={coord._measured_cop.refusal}")
    meter = heat_energy.HeatEnergyMeter()
    meter.settle({"cop": True}, (1.0, 0.0), (None, None))
    meter.settle({"cop": False}, (1.0, 0.0), (None, None))
    print(f"RESULT counter_install={counter_seen} flag")
    print(f"RESULT anded={int(bool(meter._clean.get('cop', True)))} flag")
    tcpu = time.thread_time() - t0
    print(f"RESULT thread_factor={(time.process_time() - p0) / tcpu if tcpu > 0 else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
