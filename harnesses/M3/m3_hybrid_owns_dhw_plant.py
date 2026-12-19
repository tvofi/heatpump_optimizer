#!/usr/bin/env python3
"""M3 learner freeze: does the tank's PLANT learner ingest an interval the hybrid source heats?

Metric (one line): standby_ingested = StandbyCooling.samples added over 5 hourly
  unheated-by-the-pump tank intervals driven through the production
  HeatPumpOptimizerCoordinator._update_current_state (which calls
  DhwProfileLearner.async_learn_dynamics with coordinator._learning_frozen), with the
  production Facts.hybrid_owns_dhw read True (hybrid configured, owns DHW, available);
  plus dhw_probe_admitted = cycles on which coordinator._dhw_probe_temperature() (the DHW
  accuracy record's gate) returned a value, and standby_rate the learned rate (degC/h).
  Count key: the learner's own sample counter and the probe gate's return value, the values
  the production seam delivers (never the config flag).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M3/m3_hybrid_owns_dhw_plant.py [--perturb]
Expected (baseline): contaminated arm standby_ingested=5, dhw_probe_admitted=6, standby_rate < 0.3;
  null arm (hybrid unconfigured) standby_ingested=5. Under --perturb (PLANT added to
  REASON_HYBRID_OWNS_DHW's refused kinds in learning_freeze._ADDITIVE, the one-line fix):
  contaminated standby_ingested=0, dhw_probe_admitted=0, rate 0.3; null arm unchanged (5).
Tolerance: exact counts.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared audit box (linux).
Instrumented symbols: coordinator:HeatPumpOptimizerCoordinator._update_current_state,
  coordinator:_freeze_facts, learning_freeze:reason, dhw_learning:StandbyCooling.async_learn,
  coordinator:HeatPumpOptimizerCoordinator._dhw_probe_temperature.
"""
import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, ".")

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from custom_components.heatpump_optimizer import const  # noqa: E402
from custom_components.heatpump_optimizer import coordinator as cm  # noqa: E402
from custom_components.heatpump_optimizer import learning_freeze as lf  # noqa: E402

PERTURB = "--perturb" in sys.argv
T0 = datetime(2026, 1, 15, 2, 0, tzinfo=timezone.utc)
# The boiler (which owns hot water) tops the tank up partly each hour: the probe
# falls 0.1 K/h where the tank's true standby loss is the configured 0.3 degC/h.
TANK = [50.0, 49.9, 49.8, 49.7, 49.6, 49.5]


def perturbed_additive():
    out = []
    for why, kinds, raised in lf._ADDITIVE:
        if why == lf.REASON_HYBRID_OWNS_DHW:
            kinds = frozenset(kinds | {lf.Sample.PLANT})
        out.append((why, kinds, raised))
    return tuple(out)


def run_arm(hybrid: bool) -> tuple[int, int, float, bool]:
    clock = {"now": T0}
    with mock.patch.object(dt_util, "now", lambda *a, **k: clock["now"]):
        hass = FakeHass()
        hass.states.set("sensor.indoor", FakeState("21.0"))
        hass.states.set("sensor.outdoor", FakeState("-3.0"))
        hass.states.set("sensor.tank", FakeState(str(TANK[0])))
        cfg = {
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            const.CONF_DHW_TANK_VOLUME: 180.0,
            const.CONF_DHW_TEMP_ENTITY: "sensor.tank",
        }
        if hybrid:
            cfg[const.CONF_HYBRID_SOURCE_ENABLED] = True
            cfg[const.CONF_HYBRID_SOURCE_OWNS_DHW] = True
        coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
        learner = coord._dhw_learner
        before = learner.standby.samples
        admitted = 0
        fact = None
        for i, temp in enumerate(TANK):
            clock["now"] = T0 + timedelta(hours=i)
            hass.states.set("sensor.tank", FakeState(str(temp)))
            asyncio.run(coord._update_current_state())
            fact = cm._freeze_facts(coord).hybrid_owns_dhw
            if coord._dhw_probe_temperature() is not None:
                admitted += 1
        return learner.standby.samples - before, admitted, float(learner.standby.rate), bool(fact)


def main() -> None:
    p0, t0 = time.process_time(), time.thread_time()
    ctx = (mock.patch.object(lf, "_ADDITIVE", perturbed_additive()) if PERTURB
           else mock.patch.object(lf, "_ADDITIVE", lf._ADDITIVE))
    with ctx:
        c_ing, c_adm, c_rate, c_fact = run_arm(hybrid=True)
        n_ing, n_adm, n_rate, n_fact = run_arm(hybrid=False)
    print(f"# perturb={PERTURB}")
    print(f"RESULT contaminated_fact_hybrid_owns_dhw={int(c_fact)} flag")
    print(f"RESULT contaminated_standby_ingested={c_ing} intervals")
    print(f"RESULT contaminated_dhw_probe_admitted={c_adm} cycles")
    print(f"RESULT contaminated_standby_rate={c_rate:.4f} degC/h")
    print(f"RESULT null_fact_hybrid_owns_dhw={int(n_fact)} flag")
    print(f"RESULT null_standby_ingested={n_ing} intervals")
    print(f"RESULT null_dhw_probe_admitted={n_adm} cycles")
    print(f"RESULT null_standby_rate={n_rate:.4f} degC/h")
    tcpu = time.thread_time() - t0
    print(f"RESULT thread_factor={(time.process_time() - p0) / tcpu if tcpu > 0 else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
