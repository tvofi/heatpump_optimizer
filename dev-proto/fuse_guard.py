"""How ``_solve_record`` wires the fuse guard into ``power_caps_extra``.

    PYTHONPATH=tests/hastub python3 fuse_guard.py <root>

The 5 kW fuse comes from config (1 phase, 5000/230 A). The house and heat pump
meter readings are set on the coordinator, as a cycle's input read would.
"""
import sys
from datetime import timedelta
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root / "custom_components"), str(root / "tests"), str(root / "tests" / "hastub")]

import numpy as np

from harness import FakeEntry, FakeHass, Results

from heatpump_optimizer import const, coordinator
from homeassistant.util import dt as dt_util
from heatpump_optimizer.plan_step import plan_step_start

assert Path(coordinator.__file__).is_relative_to(root), coordinator.__file__
FUSE = {const.CONF_MAIN_FUSE_A: 5000 / 230, const.CONF_MAIN_FUSE_PHASES: 1}


def caps(guard, fuse, baseline_kw):
    data = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            const.CONF_FUSE_GUARD_ENABLED: guard, **(FUSE if fuse else {})}
    c = coordinator.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=data))
    now = dt_util.now()
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    c._prices = [{"starts_at": (midnight + timedelta(hours=h)).isoformat(), "total": 1.0} for h in range(48)]
    c._measured_house_power, c._measured_power = baseline_kw, 0.0
    horizon = c._forecast_arrays(now)
    assert len(horizon.prices) > 0, "empty horizon: nothing would be capped"
    record = c._solve_record(plan_step_start(now), horizon)
    got = record.inputs.limits.power_caps_extra
    return None if got is None else np.asarray(got, dtype=float)


def show(a):
    return "None" if a is None else f"n={len(a)} min={a.min():.3f} max={a.max():.3f}"


def same(a, b):
    return (a is None and b is None) or (a is not None and b is not None and np.array_equal(a, b))


R = Results("fuse guard wiring in _solve_record")
over = caps(True, True, 8.0)
R.check("1 guard on, house 8 kW over a 5 kW fuse: smallest cap is 0.0",
        over is not None and over.min() == 0.0, show(over))
under = caps(True, True, 2.0)
R.check("2 guard on, house 2 kW: cap 3.0 at every step",
        under is not None and len(under) > 0 and np.allclose(under, 3.0), show(under))
for base in (2.0, 8.0):
    none = caps(False, False, base)
    off = caps(False, True, base)
    R.check(f"3 guard off, house {base:g} kW: caps as with no fuse", same(off, none),
            f"{show(off)} vs {show(none)}")
    unfused = caps(True, False, base)
    R.check(f"4 guard on, no fuse, house {base:g} kW: caps as with no fuse", same(unfused, none),
            f"{show(unfused)} vs {show(none)}")
sys.exit(R.close("FUSE GUARD CHECKS"))
