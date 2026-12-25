import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_common import *
from types import SimpleNamespace
from heatpump_optimizer import sysid

def scenario(label, interval, phase, cycles=12):
    dt_util.freeze(T0)
    states = {"sensor.in": FakeState("21.0", unit="°C")}
    c = coordinator({"optimization_interval": interval, "indoor_temp_entity": "sensor.in"}, states=states)
    c._mode = "auto"
    c._sysid.phase = phase
    c._optimization_result = SimpleNamespace(room_temp_trajectory=[1.0], timestamps=[],
        sensor_trajectory=lambda _two: [20.0 + 0.1 * k for k in range(200)])
    at, ran = T0, []
    for _ in range(cycles):
        dt_util.freeze(at)
        c._ctx._current_state.room_temperature = 21.0
        c._record_accuracy()
        step = co._interval_in_force(c); ran.append(step)
        at += timedelta(minutes=step)
    pairs = [s for s in c._accuracy.samples if s.predicted_temp is not None and s.actual_temp is not None]
    show(f"{label} configured/in force min", (c._ctx._config.optimization_interval, ran[0]))
    show(f"{label} samples filed", len(c._accuracy.samples))
    show(f"{label} temperature pairs filed", len(pairs))
    show(f"{label} (predicted, interval_h) distinct", sorted({(round(s.predicted_temp, 2), round(s.interval_h, 3)) for s in pairs}))
    show(f"{label} temperature_bias", c._accuracy.temperature_bias())

scenario("EXPERIMENT 60min", 60, sysid.PHASE_STEP)
scenario("ORDINARY 60min no experiment", 60, sysid.PHASE_IDLE)
scenario("ORDINARY 30min experiment (no shorter interval)", 30, sysid.PHASE_STEP)
