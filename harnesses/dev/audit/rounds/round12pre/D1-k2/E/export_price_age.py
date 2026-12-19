"""D1-k2 E: the live PV export price entity is read with no freshness gate.

Metric: for the CONF_PV_EXPORT_PRICE_ENTITY entity in state stale_polling (a
source seen re-reporting -- last_reported past last_updated -- then silent for
30 h, i.e. the price integration stopped), whether coordinator._pv_export_price()
(what the solve's pv_export_price and data["pv"]["export_price"] take) returns
the entity's held value instead of the static option (0.10): accepted_stale in
{0,1}. Reported, not counted: future (stamp 2 h ahead), which an on-change source
with an unbounded limit accepts by the reader's design.
Key: the value the production seam returns.
Null control: fresh (1 min old) must return the entity value in both arms
(fresh_live=1), and unavailable must return the static option (unavailable_live=0).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/export_price_age.py [--fix]
Expected at baseline: accepted_stale=1 (exact), fresh_live=1, unavailable_live=0.
Perturbation (`--fix`, in memory): read the slot through inputs.InputReader with
a polling age limit (26 h, the hybrid daily-price limit) and an unbounded
on-change limit: accepted_stale -> 0, fresh_live stays 1.
Baseline sha 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared sandbox, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import math
import resource
import sys
import time
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import coordinator as cmod  # noqa: E402
from heatpump_optimizer.inputs import InputReader, normalize_price_per_kwh, state_unit  # noqa: E402

dt_util.freeze(None)
NOW = datetime.now(timezone.utc).replace(microsecond=0)
KEY = const.CONF_PV_EXPORT_PRICE_ENTITY

if "--fix" in sys.argv:
    const.INPUT_MAX_AGE_MINUTES[KEY] = 26 * 60.0
    const.INPUT_ON_CHANGE_MAX_AGE_MINUTES[KEY] = math.inf

    def _gated(self):
        ctx = getattr(self, "_ctx", self)
        eid = ctx._config.pv_export_price_entity
        if eid:
            r = InputReader(self.hass, {KEY: eid}, now=dt_util.utcnow).read(KEY)
            if r.ok:
                conv = normalize_price_per_kwh(r.value, state_unit(self.hass.states.get(eid)))
                return r.value if conv is None else conv
        return self.effective_config.pv_export_price
    cmod.HeatPumpOptimizerCoordinator._pv_export_price = _gated


def value(kind):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0", last_updated=NOW))
    hass.states.set("sensor.outdoor", FakeState("-2.0", last_updated=NOW))
    if kind == "fresh":
        st = FakeState("0.83", last_updated=NOW - timedelta(minutes=1), unit="SEK/kWh")
    elif kind == "future":
        st = FakeState("0.83", last_updated=NOW + timedelta(hours=2), unit="SEK/kWh")
    elif kind == "stale_polling":
        st = FakeState("0.83", last_updated=NOW - timedelta(hours=31),
                       last_reported=NOW - timedelta(hours=30), unit="SEK/kWh")
    else:
        st = FakeState("unavailable", last_updated=NOW)
    hass.states.set("sensor.export", st)
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           const.CONF_PV_ENABLED: True, const.CONF_PV_PEAK_KW: 5.0, const.CONF_PV_EXPORT_PRICE: 0.10,
           KEY: "sensor.export"}
    coord = cmod.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    return coord._pv_export_price()


c0, t0 = time.process_time(), time.thread_time()
accepted = int(value("stale_polling") == 0.83)
print(f"RESULT future_live={int(value('future') == 0.83)}")
print(f"RESULT accepted_stale={accepted} states")
print(f"RESULT fresh_live={int(value('fresh') == 0.83)}")
print(f"RESULT unavailable_live={int(value('unavailable') == 0.83)}")
pc, tc = time.process_time() - c0, time.thread_time() - t0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")
