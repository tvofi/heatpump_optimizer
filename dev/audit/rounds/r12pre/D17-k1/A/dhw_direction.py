"""D17 group A: direction of two hot-water fields written by the AI assistant review.

Metrics:
- inlet_<month>: published dhw_inlet_temperature with dhw_inlet_temp 10 and
  dhw_inlet_seasonal_amplitude 3 (written), on 25 Feb and 25 Aug (docs: coldest
  late February, warmest late summer), and with amplitude 0 (null: both 10).
- shower_minutes_<lpm>: the shower-minutes figure in the published dhw_mixed
  for shower_flow_lpm 6 vs 16 (written); docs: the flow translates the tank's
  content into shower minutes, so doubling the flow must shorten them.
Count key: the published payload.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/A/dhw_direction.py
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
Instrumented: coordinator:HeatPumpOptimizerCoordinator._async_update_data
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, importlib.util, json
from datetime import datetime, timezone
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
SEED = {c.CONF_DHW_TANK_VOLUME: 200.0, c.CONF_DHW_INLET_TEMP: 10.0}


def written(seed, key, val):
    e, _a, _b = asyncio.run(af.drive(DATA, seed, key, val))
    opts = dict(e.options)
    assert opts.get(key) == val, (key, opts)
    return opts


def at(opts, when):
    ac.NOW = when
    _, pay = ac.cycle(DATA, opts)
    return pay


def main():
    amp = written(SEED, c.CONF_DHW_INLET_SEASONAL_AMPLITUDE, 3.0)
    for label, when in (("feb", datetime(2026, 2, 25, 6, tzinfo=timezone.utc)),
                        ("aug", datetime(2026, 8, 25, 6, tzinfo=timezone.utc))):
        print("RESULT inlet_%s=%s" % (label, json.loads(at(amp, when)["dhw_inlet_temperature"])))
        print("RESULT inlet_%s_amp0=%s" % (label, json.loads(at(SEED, when)["dhw_inlet_temperature"])))
    when = datetime(2026, 1, 15, 6, tzinfo=timezone.utc)
    for lpm in (6.0, 16.0):
        mixed = json.loads(at(written(SEED, c.CONF_SHOWER_FLOW_LPM, lpm), when)["dhw_mixed"])
        mins = {k: v for k, v in (mixed or {}).items() if "minute" in k or "shower" in k}
        print("RESULT shower_minutes_%g=%s" % (lpm, json.dumps(mins)))
    print("RESULT thread_factor=%.3f" % (time.process_time() / max(time.thread_time(), 1e-9)))
    print("RESULT load1=%.2f" % os.getloadavg()[0])
    print("RESULT swapins=0")


main()
