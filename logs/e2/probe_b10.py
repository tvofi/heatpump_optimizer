import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_common import *
from types import SimpleNamespace
from heatpump_optimizer.entry_config import EntryConfig

def day(interval, overrun_min):
    """24 h of cycles ``interval + overrun_min`` apart: fabric intervals and accuracy samples folded."""
    dt_util.freeze(T0)
    states = {"sensor.in": FakeState("21.0", unit="°C")}
    c = coordinator({"optimization_interval": interval, "indoor_temp_entity": "sensor.in"}, states=states)
    c._mode = "auto"
    c._interval_space_power = lambda: 2.0   # the power source is not what is under test
    c._optimization_result = SimpleNamespace(room_temp_trajectory=[1.0], timestamps=[],
        sensor_trajectory=lambda _two: [21.0] * 200)
    step = interval + overrun_min
    cycles = int(24 * 60 // step)
    fabric = 0
    for k in range(cycles + 1):
        dt_util.freeze(T0 + timedelta(minutes=k * step))
        c._ctx._current_state.room_temperature = 21.0
        fabric += c._close_fabric_interval() is not None
        c._record_accuracy()
    return f"cycles {cycles}, fabric intervals {fabric}, accuracy samples {len(c._accuracy.samples)}, longest_h {co._longest_h(c)}/{co._longest_h(c, co.PAIR_MAX_H)}"

def outage(interval, gap_min):
    dt_util.freeze(T0)
    c = coordinator({"optimization_interval": interval, "outage_recovery_enabled": True})
    c._outage_recovery_until = None
    c._detect_outage((T0 - timedelta(minutes=gap_min)).isoformat())
    return c._outage_recovery_until is not None

for interval in (30, 60, 90, 120, 180):
    show(f"{interval} read back by EntryConfig", EntryConfig.from_mapping({"optimization_interval": interval}).optimization_interval)
    for over in (0, 1):
        show(f"{interval}min overrun {over}", day(interval, over))
    show(f"{interval}min restart after interval+2 min read as outage", outage(interval, interval + 2))
