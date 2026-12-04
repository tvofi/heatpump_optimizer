#!/usr/bin/env python3
"""Survey harness G1: the wood detector's cold side on an install with no buffer probe.

Run from the repo root:
    PYTHONPATH=tests/hastub:. python3 dev/audit/rounds/round11/D12-survey/wood_hp_tank_level.py

Instrumented symbol: custom_components.heatpump_optimizer.external_heat:ExternalHeatDetector.update
Count key: ExternalHeatState.free_heat_kw / displacement / wood_energy_kwh as the detector returns them.
Metric: free heat (kW) the detector publishes for one active-fire observation, by the value
handed in as hp_tank_temp.
Arms:
  probe      hp_tank_temp = 45.0 (a real buffer probe reading)
  absent     hp_tank_temp = None (what the detector's docstring contract asks for when a needed
             sensor is missing: "zero when any needed sensor is missing")
  default    hp_tank_temp = 40.0 (ThermalState.buffer_tank_temperature's dataclass default, which
             coordinator.py passes as ctx._current_state.buffer_tank_temperature when no buffer probe
             is mapped and no plan has seeded it yet)
  seed30     hp_tank_temp = 30.0 (an open-loop plan seed)
Perturbation: absent must give 0.0; default/seed30 must differ from probe. If the coordinator were
changed to pass None without a probe, the 'default' arm's figure would be what the install no longer gets.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
from datetime import datetime, timezone
from custom_components.heatpump_optimizer.external_heat import (
    ExternalHeatConfig, ExternalHeatDetector, ExternalHeatObservation,
)

def run(hp):
    det = ExternalHeatDetector(ExternalHeatConfig(enabled=True))
    obs = ExternalHeatObservation(
        now=datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc),
        override=True,              # fire declared active
        outlet_temp=50.0, wood_top=75.0, wood_bottom=55.0,
        hp_tank_temp=hp, space_demand_kw=6.0,
    )
    st = det.update(obs)
    return st.free_heat_kw, st.displacement, st.wood_energy_kwh

for arm, hp in (("probe", 45.0), ("absent", None), ("default", 40.0), ("seed30", 30.0)):
    fh, d, e = run(hp)
    print(f"RESULT arm={arm} hp_tank_temp={hp} free_heat_kw={fh:.3f} displacement={d:.3f} "
          f"wood_energy_kwh={'None' if e is None else f'{e:.2f}'}")
