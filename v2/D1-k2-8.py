"""V2 for D1-k2-8: real coordinator methods, fee mode 'entity', fee sensor 0.40 SEK/kWh, fixed 0.
Metric per fee-sensor arm (live 0.40 / unavailable / unknown / entity absent / non-numeric 'abc'):
 _current_grid_fee(now), _fee_series over 4 plan steps (the planner's fee vector), any repair
 issue created, and WARNING records; plus a spot-side comparison: _current_spot_price() with no
 price data (None = refused, not 0)."""
import os, sys, logging
from datetime import datetime, timezone, timedelta
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
from harness import FakeHass, FakeState, FakeEntry
from homeassistant.util import dt as dt_util
from homeassistant.helpers import issue_registry as ir
from heatpump_optimizer import const, coordinator as cm
NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc); dt_util.freeze(NOW)
recs = []
class H(logging.Handler):
    def emit(self, r): recs.append(r)
logging.getLogger().addHandler(H())
issues = []
_ci = ir.async_create_issue
ir.async_create_issue = lambda hass, dom, iid, **kw: issues.append(iid)
def arm(state):
    recs.clear(); issues.clear()
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0", last_updated=NOW))
    hass.states.set("sensor.outdoor", FakeState("-3.0", last_updated=NOW))
    hass.states.set("sensor.fee", FakeState("0.40", last_updated=NOW, unit="SEK/kWh"))
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           const.CONF_GRID_FEE_MODE: "entity", const.CONF_GRID_FEE_ENTITY: "sensor.fee", const.CONF_GRID_FEE_FIXED: 0.0}
    co = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    first = co._current_grid_fee(NOW)  # a live read first, as a running install
    if state == "absent":
        hass.states._states.pop("sensor.fee", None) if hasattr(hass.states, "_states") else None
        try: hass.states.remove("sensor.fee")
        except Exception: pass
    elif state is not None:
        hass.states.set("sensor.fee", FakeState(state, last_updated=NOW, unit="SEK/kWh"))
    fee = co._current_grid_fee(NOW)
    vec = co._fee_series([NOW + timedelta(minutes=15 * i) for i in range(4)])
    spot = co._current_spot_price()
    w = sum(r.levelno >= logging.WARNING for r in recs)
    print(f"V2 {state or 'live'}: first={first:.2f} current_fee={fee:.2f} fee_series={list(map(float, vec))} "
          f"spot_no_data={spot} issues={issues} warnings={w} present={hass.states.get('sensor.fee') is not None}")
for s in (None, "unavailable", "unknown", "absent", "abc"):
    arm(s)
