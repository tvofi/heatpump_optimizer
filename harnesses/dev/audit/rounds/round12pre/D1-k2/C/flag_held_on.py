"""D1 step 3, inputs CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY / _DHW_BOOSTER_ENTITY / _CAPACITY_LIMITED_ENTITY:
a flag that is ON and pushed on change, held past 30 min.

Metric: count of (key, held-age) cells, ages {10, 29, 31, 45, 120, 480} min x
3 keys = 18, where a flag whose live state is "on" resolves through the
production read (pump_signals:read_electric_heat over inputs:InputReader) to a
PumpElectricHeat whose ``compressor_draw_distorted`` is False -- the predicate
coordinator:_cop_fold_blocked / _freq_fold_blocked read to keep a resistive or
night-capped interval out of the COP, capacity and kW-per-Hz learners -- and,
for the two heater keys, whose resistive_carve_out books 0 kWh on the heater
line for a 1 h interval at 9 kW against a 6 kW threshold with the latch held.
Arm on_change: last_reported == last_updated (an on-change source holding "on").
Null control arm polling: same ages, last_reported 1 min ago (a source re-reporting).
Key: compressor_draw_distorted / the carve-out kWh the production seam delivers.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/C/flag_held_on.py [--perturb]
Expected at baseline: undistorted_on_change=12 of 18 (ages 31..480 on all 3 keys),
  undistorted_polling=0, carve_missed_on_change=8 of 12, carve_missed_polling=0.
  --perturb (INPUT_ON_CHANGE_MAX_AGE_MINUTES = inf for the three keys, in memory):
  undistorted_on_change=0, carve_missed_on_change=0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared linux sandbox.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, math, tempfile
from datetime import datetime, timezone, timedelta
from unittest import mock

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
os.environ.setdefault("TMPDIR", tempfile.mkdtemp(prefix="d1k2c_"))
_t0p, _t0t = time.process_time(), time.thread_time()

from harness import FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import const, pump_signals  # noqa: E402
from heatpump_optimizer.inputs import InputReader  # noqa: E402

PERTURB = "--perturb" in sys.argv
NOW = datetime(2026, 1, 15, 3, 0, tzinfo=timezone.utc)
AGES = (10, 29, 31, 45, 120, 480)
KEYS = (const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, const.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY,
        const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY)


def resolve(key, age, polling):
    hass = FakeHass()
    held = NOW - timedelta(minutes=age)
    hass.states.set("binary_sensor.flag", FakeState(
        "on", last_updated=held, last_reported=(NOW - timedelta(minutes=1)) if polling else None))
    reader = InputReader(hass, {key: "binary_sensor.flag"}, now=lambda: NOW)
    return pump_signals.read_electric_heat(reader, None)


def run():
    out = {}
    for polling in (False, True):
        und = miss = 0
        for key in KEYS:
            for age in AGES:
                heat = resolve(key, age, polling)
                und += int(not heat.compressor_draw_distorted)
                if key != const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY:
                    carve = pump_signals.resistive_carve_out(
                        heat, latched=True, immersion_element=False, actual_kw=9.0, threshold_kw=6.0, hours=1.0)
                    miss += int(carve is None)
        tag = "polling" if polling else "on_change"
        print(f"RESULT undistorted_{tag}={und} of {len(KEYS) * len(AGES)} cells")
        print(f"RESULT carve_missed_{tag}={miss} of {2 * len(AGES)} cells")


if PERTURB:
    patched = dict(const.INPUT_ON_CHANGE_MAX_AGE_MINUTES)
    patched.update(dict.fromkeys(KEYS, math.inf))
    with mock.patch.dict(const.INPUT_ON_CHANGE_MAX_AGE_MINUTES, patched):
        run()
else:
    run()
pc, tc = time.process_time() - _t0p, time.thread_time() - _t0t
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    sw = [l for l in open('/proc/vmstat') if l.startswith('pswpin')][0].split()[1]
except Exception:
    sw = "na"
print(f"RESULT swapins={sw}")
