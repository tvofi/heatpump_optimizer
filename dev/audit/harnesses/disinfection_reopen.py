"""Credit falls in a step the old plan leaves idle; the same plan's next step says disinfection. What does the guard do?

    python3 dev/audit/harnesses/disinfection_reopen.py [--tree <path>]

Metric: per reading, whether the boost is active, whether it is held, and the hours since the last cycle. One plan made at 0 min
is in force throughout, showing the tank at the disinfection temperature, so its grid start is the action's ``plan_start``. The line at 45 min is the answer: a boost there is the
credited cycle opened again. --tree runs another checkout's production code.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import asyncio
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from disinfection_cycle import enter, guard_for, repo_root


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", type=Path, default=repo_root(__file__))
    enter(ap.parse_args().tree.resolve())
    from homeassistant.util import dt as du
    from heatpump_optimizer import thermal_model as TM

    c = {"mixing_valve_mode": "manual", "dhw_enabled": True, "dhw_legionella_enabled": True,
         "combi_store": "unasked", "buffer_tank_volume": 165.0, "dhw_tank_volume": 165.0, "buffer_cooling_rate": 0.1873907182787921, "dhw_cooling_rate": 0.1873907182787921}
    p = TM.ThermalParameters.from_config(c)
    a = {"dhw_reason": "idle"}
    t = datetime(2026, 1, 15, tzinfo=timezone.utc)
    g = guard_for(p, c, a, lambda: t, lambda: [p.dhw_legionella_temp] * 8)
    g.last_cycle = t - timedelta(hours=160)

    def at(m, reason, tank):
        du.freeze(t + timedelta(minutes=m))
        a["dhw_reason"] = reason
        asyncio.run(g.async_observe(tank, None))
        asyncio.run(g.follower.async_follow())
        print(f"{m:4d} min {reason:14s} tank {tank}  boost {g.boost_active}  holding {getattr(g, 'holding', 'no such word')}  hours since {g.hours_since()}")

    at(0, "legionella", 50.0)
    at(15, "legionella", 56.0)
    at(30, "idle_coasting", 61.0)
    at(45, "legionella", 59.0)
    for h in (1, 2, 6, 12):
        at(45 + 60 * h, "idle_coasting", 55.0)
    at(45 + 60 * 12 + 15, "idle_coasting", 55.0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
