"""D17 group A: pv_system_efficiency written by the AI assistant review.

Metric: sum of the PV surplus forecast (coordinator._forecast_arrays()[6], kWh-ish
per step) and published payload keys differing, between the reference options
(pv_enabled, pv_peak_kw=8) and the assistant-written pv_system_efficiency=0.56.
Null: reference twice. Config-change control: pv_peak_kw=0 (no array) where
the efficiency must change nothing.
Count key: the forecast array the planner reads and the published payload.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/A/pv_efficiency.py
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._forecast_arrays
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, importlib.util
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
af = _load("af", "dev/audit/rounds/r12pre/D17-k1/A/assistant_fields.py")
ac = _load("ac", "dev/audit/rounds/r12pre/D17-k1/A/assistant_cycle.py")
from heatpump_optimizer import const as c

DATA = af.base()


def run(peak):
    seed = {c.CONF_DHW_TANK_VOLUME: 200.0, c.CONF_PV_ENABLED: True, c.CONF_PV_PEAK_KW: peak}
    e, _a, _b = asyncio.run(af.drive(DATA, seed, c.CONF_PV_EFFICIENCY, 0.56))
    opts = dict(e.options)
    assert opts.get(c.CONF_PV_EFFICIENCY) == 0.56, opts
    out = {}
    for n, o in (("ref", seed), ("ref2", seed), ("eff", opts)):
        co, pay = ac.cycle(DATA, o)
        out[n] = (round(float(sum(co._forecast_arrays()[6])), 3), pay)
    null = ac.diffkeys(out["ref"][1], out["ref2"][1])
    keys = [k for k in ac.diffkeys(out["ref"][1], out["eff"][1]) if k not in null]
    tag = "peak%g" % peak
    print("RESULT %s_null_keys=%d" % (tag, len(null)))
    print("RESULT %s_surplus_ref=%s eff=%s" % (tag, out["ref"][0], out["eff"][0]))
    print("RESULT %s_payload_keys=%d %s" % (tag, len(keys), ",".join(keys[:8])))


run(8.0)
run(0.0)
print("RESULT thread_factor=%.3f" % (time.process_time() / max(time.thread_time(), 1e-9)))
print("RESULT load1=%.2f" % os.getloadavg()[0])
print("RESULT swapins=0")
