"""D17-k1-C1: Economy mode raises the away setback to 15 C instead of lowering it.

Metric (one line): with away active (person `not_home`) and `away_temperature`
saved through the options flow's Away page, the planned room temperature over
the published 24 h schedule (`_sched(data)[*]["room_temp"]`, the value the
coordinator publishes after a real in-process solve), minimum and mean, plus
the planned electrical energy 0.25 h x sum of `schedule[*]["power"]` kW
(RESULT *_space_kwh); mode `auto`
versus mode `economy` (`HeatPumpOptimizerCoordinator.async_set_mode`).
Key of the count: the plan's own room-temperature trajectory and energy, never
a config attribute.

Oracle (docs, before reading code): strings.json options.step.away
data_description.away_temperature "The hold temperature while away";
options.step.comfort sections.band data_description.min_temperature "The
Economy optimization mode lowers it by a further 1.5 K ... never below
15 C". Economy promises savings for comfort, so economy while away must plan
no warmer than auto while away.

Instrumented symbols: heatpump_optimizer.away:solve_bands (through
HeatPumpOptimizerCoordinator._solve_hubs / async_run_optimization).

Perturbation: `--perturb` sets heatpump_optimizer.away.ECONOMY_ABSOLUTE_FLOOR
to 0.0 in memory (the clamp that turns the widening into a raise); the
economy-minus-auto mean-room gap at away 10 C must fall from about +3.7 K to <= 0.
Second seam, same clamp: an open window detected with "Ease heating while a
window is open" on (RESULT window_minus_auto_mean_room_*).
Null control: away_temperature 18 C, above the 15 C clamp, where economy
must plan colder than auto (gap < 0) in both readings.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/C/away_economy_floor.py [--perturb]
Expected (baseline): RESULT econ_minus_auto_mean_room_away10 ~ +3.67 K (+-0.3);
                     RESULT econ_minus_auto_mean_room_away18 ~ -0.23 K (< 0);
                     --perturb: away10 gap ~ -0.21 K, away18 unchanged.
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64 shared box.
"""
from __future__ import annotations

import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import itertools  # noqa: E402

from datetime import timedelta  # noqa: E402
from rig import (  # noqa: E402
    FakeState, asyncio, const, coordinator, datetime, freeze, new_entry, new_hass,
    save, solve, tail, timezone,
)
from heatpump_optimizer import away as away_mode  # noqa: E402

NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
_ids = itertools.count()


def _sched(d):
    import gc
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as K
    import weakref
    r = _LAST[0]._optimization_result
    dt = 0.25
    t0 = r.timestamps[0] if hasattr(r, "timestamps") else None
    return [{"room_temp": float(x), "power": float(p), "time": (_NOW() + timedelta(minutes=15 * i)).isoformat()} for i, (x, p) in enumerate(zip(r.room_temp_trajectory, list(r.power_schedule) + [0.0]))]


_LAST = [None]


def _NOW():
    from homeassistant.util import dt as du
    return du.now()


def plan(away_temp: float, mode: str, window: bool = False) -> tuple[float, float, float, bool]:
    freeze(NOW)
    hass = new_hass({"person.me": FakeState("not_home")})
    # The house has been away a while: it already sits near the setback.
    hass.states.set("sensor.indoor", FakeState(f"{away_temp + 1.0:.1f}"))
    entry = new_entry(hass, data={const.CONF_OPEN_WINDOW_RELAX_ENABLED: True} if window else None,
                      entry_id=f"aef{next(_ids)}")
    res = save(hass, entry, "away", {const.CONF_AWAY_PRESENCE_ENTITY: "person.me",
                                    const.CONF_AWAY_TEMPERATURE: away_temp},
               after_save=const.AFTER_SAVE_CLOSE)
    assert res.get("type") == "create_entry", res
    coord = coordinator(hass, entry, NOW)
    if window:
        # The open-window detector's output (drift.py CUSUM) in the tripped
        # state: the second seam of the same clamp (OPEN_WINDOW_RELAX_C widening).
        coord._learned.vent_cusum.tripped = True
    if mode != const.MODE_AUTO:
        asyncio.run(coord.async_set_mode(mode, refresh=False))
    _reason, data = (_LAST.__setitem__(0, coord), solve(coord))[1]
    rooms = [s["room_temp"] for s in _sched(data)]
    return min(rooms), sum(rooms) / len(rooms), 0.25 * sum(float(s.get("power") or 0.0) for s in _sched(data)), bool(data["away_active"])


def main() -> None:
    if "--perturb" in sys.argv:
        away_mode.ECONOMY_ABSOLUTE_FLOOR = 0.0
        print("PERTURBATION heatpump_optimizer.away.ECONOMY_ABSOLUTE_FLOOR = 0.0")
    for away_temp in (10.0, 18.0):
        a = plan(away_temp, const.MODE_AUTO)
        e = plan(away_temp, const.MODE_ECONOMY)
        tag = f"away{int(away_temp)}"
        print(f"RESULT auto_min_room_{tag}={a[0]:.3f} C")
        print(f"RESULT econ_min_room_{tag}={e[0]:.3f} C")
        print(f"RESULT auto_mean_room_{tag}={a[1]:.3f} C")
        print(f"RESULT econ_mean_room_{tag}={e[1]:.3f} C")
        print(f"RESULT auto_space_kwh_{tag}={a[2]:.3f} kWh")
        print(f"RESULT econ_space_kwh_{tag}={e[2]:.3f} kWh")
        print(f"RESULT away_active_{tag}={int(a[3] and e[3])} bool")
        print(f"RESULT econ_minus_auto_min_room_{tag}={e[0] - a[0]:+.3f} K")
        print(f"RESULT econ_minus_auto_mean_room_{tag}={e[1] - a[1]:+.3f} K")
        w = plan(away_temp, const.MODE_AUTO, window=True)
        print(f"RESULT window_mean_room_{tag}={w[1]:.3f} C")
        print(f"RESULT window_minus_auto_mean_room_{tag}={w[1] - a[1]:+.3f} K")
    tail()


if __name__ == "__main__":
    main()
