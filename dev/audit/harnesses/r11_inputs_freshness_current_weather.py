"""PR #3930's port of dev/audit/rounds/round11/D14/s2/current_weather.py (D14-s2-02, D1-s2-03).

The round harness calls ``coordinator._covering_index``; this port calls the
public ``covering_index`` the coordinator module now carries, and is otherwise
the round harness line for line. The metric is the round harness's: over a
weather-fetch outage of H = 1..72 h after the last good fetch, the hours at
which ``HeatPumpOptimizerCoordinator._current_weather()`` returns a wind other
than the wind of the row covering now. Also read: the diagnosis record's booked
``planned.wind_speed`` at H = 30, and the sibling ``WeatherFeed.outdoor_now`` over
the same rows as the null control (its mismatch count is 0 in both trees).

Perturbation: ``--perturb covering`` swaps ``_current_weather`` in memory for
the same body indexed by ``covering_index``.

Run from a checkout root:
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_inputs_freshness_current_weather.py [--perturb covering]
Recorded on review/3930 (evidence/ports_base_head.txt, commit 013ac5ca4d):
  at the merge base b34a7a2386: wind_mismatch_hours=72 (of 72),
    booked_planned_wind_h30=10.0, outdoor_sibling_mismatch_hours=0, h0_match=1;
  at the PR head: wind_mismatch_hours=0 (of 72), booked_planned_wind_h30=40.0,
    outdoor_sibling_mismatch_hours=0, h0_match=1.
"""
import os

for _threads in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_threads, "1")

import argparse
import sys
import time
from datetime import timedelta

sys.path.insert(0, "tests")
import harness  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.drift import comparable_ts  # noqa: E402
from heatpump_optimizer.plan_step import covering_index  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

ROWS = 48


def _rows(fetched_at):
    return [
        {
            "datetime": (fetched_at + timedelta(hours=i)).isoformat(),
            "temperature": -5.0 + i * 0.1,
            "wind_speed": 10.0 + i,
            "precipitation": 0.0,
        }
        for i in range(ROWS)
    ]


def _covering_wind(rows, now):
    starts = [comparable_ts(r["datetime"], now) for r in rows]
    i = covering_index(starts, now, timedelta(hours=1))
    return None if i is None else rows[i]["wind_speed"]


def _covering_current_weather(self):
    # The perturbation: the same body, indexed by the class's helper.
    if self._weather.rows:
        now = dt_util.now()
        w = _covering_wind(self._weather.rows, now)
        return (0.0 if w is None else max(0.0, float(w)), 0.0)
    return 0.0, 0.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("none", "covering"), default="none")
    a = ap.parse_args()
    if a.perturb == "covering":
        HeatPumpOptimizerCoordinator._current_weather = _covering_current_weather
    t0, c0 = time.thread_time(), time.process_time()
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    coord = HeatPumpOptimizerCoordinator(
        hass,
        FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}),
    )
    mismatch = sibling_mismatch = 0
    h0 = None
    booked_h30 = None
    for h in range(0, 73):
        now = dt_util.now()
        # Half an hour into the hour, so no instant sits on a row boundary.
        rows = _rows(now - timedelta(hours=h, minutes=30))
        coord._weather.rows = rows
        got = coord._current_weather()[0]
        want = _covering_wind(rows, now)
        ok = (got == want) if want is not None else (got == 0.0)
        out = coord._weather.outdoor_now(now)
        starts = [comparable_ts(r["datetime"], now) for r in rows]
        idx = covering_index(starts, now, timedelta(hours=1))
        out_want = None if idx is None else rows[idx]["temperature"]
        if h == 0:
            h0 = int(ok)
        else:
            mismatch += int(not ok)
            sibling_mismatch += int(out_want is not None and out != out_want)  # past the end the feed repeats its last day
        if h == 30:
            try:
                d = coord._capture_diagnosis_inputs()
                booked_h30 = None if d is None else d["planned"]["wind_speed"]
            except Exception as err:  # noqa: BLE001
                booked_h30 = f"error:{err!r}"
            print(f"# h=30 covering-row wind {want}, _current_weather {got}")
    print(f"RESULT h0_match={h0}")
    print(f"RESULT wind_mismatch_hours={mismatch} hours (of 72)")
    print(f"RESULT outdoor_sibling_mismatch_hours={sibling_mismatch} hours (of 72)")
    print(f"RESULT booked_planned_wind_h30={booked_h30} m/s")
    tf = (time.process_time() - c0) / max(time.thread_time() - t0, 1e-9)
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        with open("/proc/vmstat") as f:
            print("RESULT swapins=" + next(l.split()[1] for l in f if l.startswith("pswpin")))
    except OSError:
        print("RESULT swapins=unknown")
    return 0


if __name__ == "__main__":
    sys.exit(main())
