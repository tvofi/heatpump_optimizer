"""D1 step 3, inputs CONF_COMPRESSOR_FREQ_SENSOR / CONF_COMPRESSOR_FREQ_ENTITY: a dead or future-stamped frequency reading.

Metric: per arm, (a) samples folded into the persisted kW-per-Hz map by one
HeatPumpOptimizerCoordinator._observe_frequency with a fresh 3.0 kW power
reading, (b) whether the published freq_control.reported_hz is non-null, and
(c) in control mode, whether the persistent frequency watchdog latch
(``_freq_fallback``) trips after 4 ticks against a commanded 60 Hz.
Arms: live (null control: polled 1 min ago), dead (a source seen polling --
last_reported past last_updated -- then silent 6 h), future (last_reported
2 h ahead of the host clock). Key: the frequency the production read
(coordinator:HeatPumpOptimizerCoordinator._freq_entity_reading ->
freq_control:resolve_reading) delivers into FrequencyMap.observe, counted on
the map's own sample count.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/C/freq_stale.py [--perturb]
Expected at baseline: folds live=1 dead=1 future=1; reported live=1 dead=1 future=1;
  latch_tripped live=0 (reading agrees) dead=1 future=1 (frozen at 30 Hz).
  --perturb (resolve_reading's get_state refuses a state whose inputs.age_of is
  None or over 30 min, in memory): dead=0 future=0 on all three, live unchanged.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared linux sandbox.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, tempfile
from datetime import datetime, timezone, timedelta
from unittest import mock

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
os.environ.setdefault("TMPDIR", tempfile.mkdtemp(prefix="d1k2c_"))
_t0p, _t0t = time.process_time(), time.thread_time()

from harness import FakeHass, FakeState, FakeEntry  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, coordinator as cm  # noqa: E402
from heatpump_optimizer.inputs import age_of  # noqa: E402

PERTURB = "--perturb" in sys.argv
NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
dt_util.freeze(NOW)
H = timedelta(hours=1)
ARMS = {
    "live": dict(last_updated=NOW - timedelta(minutes=1)),
    "dead": dict(last_updated=NOW - 7 * H, last_reported=NOW - 6 * H),
    "future": dict(last_updated=NOW - 1 * H, last_reported=NOW + 2 * H),
}


def coord_for(arm, control, hz):
    hass = FakeHass()
    hass.states.set("sensor.hz", FakeState(hz, unit="Hz", **ARMS[arm]))
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz",
           const.CONF_COMPRESSOR_FREQ_MIN_HZ: 20.0, const.CONF_COMPRESSOR_FREQ_MAX_HZ: 90.0}
    if control:
        hass.states.set("number.hz", FakeState("60", last_updated=NOW, attributes={"min": 20, "max": 90}))
        cfg[const.CONF_COMPRESSOR_FREQ_ENTITY] = "number.hz"
        cfg[const.CONF_FREQ_CONTROL_MODE] = "control"
    c = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    c._measured_power = 3.0
    c._spawn = lambda coro: coro.close()
    return c


def run():
    for arm in ARMS:
        c = coord_for(arm, False, "30")
        c._observe_frequency()
        folds = sum(int(v[1]) for v in c._freq_map.buckets.values())
        rep = c._freq_view()["reported_hz"]
        # control: the reading agrees with the command in the live arm (60), is frozen at 30 otherwise
        k = coord_for(arm, True, "60" if arm == "live" else "30")
        k._current_action = {"power": 3.0, "dhw_power": 0.0}
        k._freq_watchdog.note_command(60.0)
        for _ in range(4):
            k._observe_frequency()
        print(f"RESULT folds_{arm}={folds} samples")
        print(f"RESULT reported_{arm}={int(rep is not None)} bool")
        print(f"RESULT latch_tripped_{arm}={int(bool(k._freq_fallback))} bool")


if PERTURB:
    _orig = cm.resolve_reading

    def _gated(number_id, sensor_id, get_state, lo, hi):
        def g(eid):
            s = get_state(eid)
            a = age_of(s, dt_util.utcnow()) if s is not None else None
            return s if (s is not None and a is not None and a <= timedelta(minutes=30)) else None
        return _orig(number_id, sensor_id, g, lo, hi)
    with mock.patch.object(cm, "resolve_reading", _gated):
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
