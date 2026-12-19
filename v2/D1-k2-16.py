"""V2 for D1-k2-16: production _pv_config().export_price (the PVConfig the solve's surplus pricing and pv summary take)
for a polling export-price entity (last_reported past last_updated) silent S hours, S in {1, 30, 168}, plus
'unavailable' null. Metric: published value equals the held entity value 0.83 (vs static 0.10); also the
InputReader verdict for the same state under the generic staleness rule (no age row for the key -> limit).
"""
import os, sys, asyncio
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
sys.path.insert(0,"tests")
from datetime import datetime, timedelta, timezone
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as C
from heatpump_optimizer import coordinator as cmod
from heatpump_optimizer.inputs import max_age_for
NOW = datetime(2026,7,1,11,0,tzinfo=timezone.utc)
def run(kind, silent_h=0):
    dt_util.freeze(NOW); hass=FakeHass()
    hass.states.set("sensor.indoor",FakeState("22.0",last_updated=NOW)); hass.states.set("sensor.outdoor",FakeState("18.0",last_updated=NOW))
    if kind=="unavailable": st=FakeState("unavailable",last_updated=NOW)
    else: st=FakeState("0.83",last_updated=NOW-timedelta(hours=silent_h+1),last_reported=NOW-timedelta(hours=silent_h),unit="SEK/kWh")
    hass.states.set("sensor.export",st)
    cfg={C.CONF_INDOOR_TEMP_ENTITY:"sensor.indoor",C.CONF_OUTDOOR_TEMP_ENTITY:"sensor.outdoor",C.CONF_PV_ENABLED:True,C.CONF_PV_PEAK_KW:5.0,C.CONF_PV_EXPORT_PRICE:0.10,C.CONF_PV_EXPORT_PRICE_ENTITY:"sensor.export"}
    c=cmod.HeatPumpOptimizerCoordinator(hass,FakeEntry(data=cfg))
    asyncio.run(c._update_current_state())
    pvc=c._pv_config()
    dt_util.freeze(None)
    return pvc.export_price
print(f"V2 max_age_for(PV_EXPORT_PRICE_ENTITY)={max_age_for(C.CONF_PV_EXPORT_PRICE_ENTITY)} in_INPUT_MAX_AGE={C.CONF_PV_EXPORT_PRICE_ENTITY in C.INPUT_MAX_AGE_MINUTES}")
for s in (1,30,168):
    print(f"V2 polling silent_h={s} published_export_price={run('poll',s)}")
print(f"V2 unavailable published_export_price={run('unavailable')}")
