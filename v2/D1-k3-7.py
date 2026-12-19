"""V2 for D1-k3-7: the REAL process worker (not bypassed) and a deterministic fault from a real
argument combination (no patch of ThermalModel): previous_power=None reaches the model.
Metric: over N=8 cycles of _replay_interval, records at >=WARNING on the root logger (any module),
None returns, and how many calls went through the worker (no 'Process worker unusable' line)."""
import asyncio, logging, os, sys
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
import heatpump_optimizer.coordinator as co
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const
from homeassistant.util import dt as dt_util

class Cap(logging.Handler):
    def __init__(s): super().__init__(logging.NOTSET); s.r = []
    def emit(s, rec): s.r.append(rec)
root = logging.getLogger(); root.setLevel(logging.DEBUG)
cap = Cap(); root.addHandler(cap)
hass = FakeHass({"sensor.indoor": FakeState("21.4"), "sensor.outdoor": FakeState("-3.0")})
coord = co.HeatPumpOptimizerCoordinator(hass, FakeEntry(data={
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}))
asyncio.run(coord._update_current_state())
state = coord._ctx._current_state; now = dt_util.now()
N = 8
def run(power, label):
    cap.r.clear(); none = 0; errs = set()
    for _ in range(N):
        r = asyncio.run(co._replay_interval(coord, state, power, now, 0.25, "House scale", None))
        none += r is None
    loud = [x for x in cap.r if x.levelno >= logging.WARNING]
    fallback = sum("Process worker unusable" in x.getMessage() for x in cap.r)
    msgs = {x.getMessage()[:90] for x in cap.r if "learning simulation failed" in x.getMessage()}
    print(f"RESULT {label}: calls={N} none={none} loud_root={len(loud)} worker_fallbacks={fallback} fail_lines={sorted(msgs)}")
run(2.0, "NULL healthy power=2.0")
run(None, "fault power=None")
co._shutdown_process_worker() if hasattr(co, "_shutdown_process_worker") else None
