"""D1 step 3, input CONF_GRID_FEE_ENTITY: the fee sensor unavailable at an interval's capture.

Metric: SEK booked on the ledger's ``grid_fee`` line (and the payload's
``current_grid_fee``) for one settled 2.0 kWh interval in grid-fee mode
``entity``, fee sensor 0.40 SEK/kWh, fixed component 0, when the sensor reads
``unavailable`` (arm B) or ``unknown`` (arm C) at the moment the interval's
pending prediction is captured, against the same interval with the sensor live
(arm A, the null control). Key: the SEK the production settlement
(coordinator:HeatPumpOptimizerCoordinator._accumulate_energy) books from the
``grid_fee`` the production capture site
(coordinator:HeatPumpOptimizerCoordinator._current_grid_fee) delivered.
Instrumented symbols: coordinator:_grid_fee_entity_value,
coordinator:HeatPumpOptimizerCoordinator._current_grid_fee / _accumulate_energy.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/C/fee_unavailable.py [--perturb]
Expected at baseline: booked_fee_live=0.8000 booked_fee_unavailable=0.0000 booked_fee_unknown=0.0000
  (+-1e-6); --perturb (hold the last finite fee reading per entity, in memory)
  books 0.8000 in all three arms.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared linux sandbox.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, asyncio, tempfile
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
os.environ.setdefault("TMPDIR", tempfile.mkdtemp(prefix="d1k2c_"))
_t0p, _t0t = time.process_time(), time.thread_time()

from harness import FakeHass, FakeState, FakeEntry  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, coordinator as cm  # noqa: E402
from heatpump_optimizer.accuracy import AccuracySample  # noqa: E402

PERTURB = "--perturb" in sys.argv
NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
dt_util.freeze(NOW)


def build():
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0", last_updated=NOW))
    hass.states.set("sensor.outdoor", FakeState("-3.0", last_updated=NOW))
    hass.states.set("sensor.fee", FakeState("0.40", last_updated=NOW, unit="SEK/kWh"))
    cfg = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_GRID_FEE_MODE: "entity",
        const.CONF_GRID_FEE_ENTITY: "sensor.fee",
        const.CONF_GRID_FEE_FIXED: 0.0,
    }
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    return hass, coord


def arm(state_at_capture):
    hass, coord = build()
    # one earlier live capture, as a running install has made
    coord._current_grid_fee(NOW)
    if state_at_capture is not None:
        hass.states.set("sensor.fee", FakeState(state_at_capture, last_updated=NOW, unit="SEK/kWh"))
    fee = coord._current_grid_fee(NOW)
    published = (lambda v: float("nan") if v is None else round(v, 4))(coord._current_grid_fee(NOW))  # payload "current_grid_fee"
    pending = {"when": NOW, "price": None if fee is None else 1.0 + fee, "spot_price": 1.0, "grid_fee": fee,
               "split": (2.0, 0.0), "power": 2.0}
    # the sensor reports again inside the interval: the settlement still books the captured fee
    hass.states.set("sensor.fee", FakeState("0.40", last_updated=NOW, unit="SEK/kWh"))
    coord._accumulate_energy(AccuracySample(when=NOW, actual_power_kw=2.0), 1.0, pending)
    month = NOW.strftime("%Y-%m")
    line = coord._ledger.line(month, "grid_fee")
    sek = float(line.get("sek", 0.0)) if isinstance(line, dict) else float(getattr(line, "sek", 0.0) or 0.0)
    return sek, published


def run():
    a, pa = arm(None)
    b, pb = arm("unavailable")
    c, pc = arm("unknown")
    print(f"RESULT booked_fee_live={a:.4f} SEK")
    print(f"RESULT booked_fee_unavailable={b:.4f} SEK")
    print(f"RESULT booked_fee_unknown={c:.4f} SEK")
    print(f"RESULT published_current_grid_fee_live={pa:.4f} SEK/kWh")
    print(f"RESULT published_current_grid_fee_unavailable={pb:.4f} SEK/kWh")


if PERTURB:
    _orig = cm._grid_fee_entity_value
    _last = {}

    def _held(hass, config):
        v = _orig(hass, config)
        k = config.get(const.CONF_GRID_FEE_ENTITY)
        if v is not None:
            _last[k] = v
        return _last.get(k)
    with mock.patch.object(cm, "_grid_fee_entity_value", _held):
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
