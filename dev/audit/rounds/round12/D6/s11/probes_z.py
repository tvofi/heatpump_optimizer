"""D6-s11 second-read probes: rows whose first verdict read a stated necessary condition or loose bound as an exact one.

Metric: whether the sentence holds as written. Command (export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_z.py [probe ...]
Expected: all HOLDS, tolerance 0. Baseline 3b7bae2f. 4-CPU Linux container.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from probe_lib import probe, main
from heatpump_optimizer import const as c
from heatpump_optimizer.thermal_model import ThermalParameters


@probe
def two_tank_only_with_probe_and_valve():
    """'only when a sensor is assigned and a throttling valve is set up': no cell without both runs the two-tank model."""
    on = []
    for z in ("on", "off"):
        for v in ("manual", "none"):
            for s in (None, "sensor.w"):
                p = ThermalParameters.from_config({"two_zone_mode": z, "mixing_valve_mode": v, "wood_furnace_enabled": True, "buffer_tank_volume": 300.0, "wood_tank_top_entity": s})
                on.append((p.two_tank_modelled, v != "none" and bool(s)))
    return all(need for run, need in on if run) and any(run for run, _ in on), f"cells=8 two-tank runs={sum(r for r, _ in on)} without probe+valve={sum(r and not n for r, n in on)}"


@probe
def hourly_gain_is_bounded_by_the_configured_value():
    """'loosely tied to the configured value': the learned hour is clipped to a multiple of it."""
    from datetime import datetime, timezone
    from heatpump_optimizer import fabric_learning as f
    p, t = ThermalParameters.from_config({}), datetime(2026, 1, 1, 2, tzinfo=timezone.utc)
    ends = []
    for r in (5.0, -5.0):
        prof = None
        for _ in range(3000):
            prof = f.fold_internal_gains(prof, p, t, r, 0.5)
        ends.append(prof[2])
    return 0.0 <= ends[1] < p.internal_gains < ends[0] <= 3 * p.internal_gains + 1e-9, f"configured {p.internal_gains}: hour stays in [{ends[1]:.2f}, {ends[0]:.2f}] kW under +-5 K residuals"


if __name__ == "__main__":
    sys.exit(main())
