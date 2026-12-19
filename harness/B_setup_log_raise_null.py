"""Null control for B_setup_log_raise: same arm, price entity carrying 48 h of rows -> setup
succeeds, and heatpump_optimizer.issues emits 0 records >= WARNING. Run as B_setup_log_raise."""
import os, sys, asyncio, logging, runpy, tempfile
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, "tests")
from datetime import timedelta
from harness import FakeEntry, FakeState, ha_setup_entry
import heatpump_optimizer as integ
from plants import _r11ar_config, _r11ar_hass
from homeassistant.util import dt as dt_util
recs = []
class Hd(logging.Handler):
    def emit(self, r): recs.append(r)
lg = logging.getLogger("heatpump_optimizer.issues"); lg.addHandler(Hd(logging.WARNING))
async def main():
    hass = _r11ar_hass()
    hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    rows = [{"start": (hour + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": rows}))
    entry = FakeEntry(data={**_r11ar_config(), "price_source": "entity", "price_entity": "sensor.prices"}, entry_id="ok")
    ok = await ha_setup_entry(integ, hass, entry)
    print("RESULT null_setup_ok=%d" % int(bool(ok)))
    print("RESULT null_issues_warn_logs=%d" % len(recs))
asyncio.run(main())
