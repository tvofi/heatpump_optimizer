"""V2 for D1-k2-14: production InputReader + pump_signals.read_electric_heat + room_source.observe_cycle.
Metric 1: for a backup-heater binary_sensor 'on' that last changed N min ago and was never re-reported
(on-change), production read_electric_heat(...).compressor_draw_distorted; count of N in {20,35,60,90,240} where False.
Same with last_reported 1 min ago (polling) as null.
Metric 2: room-source A power probe at '0' W on change, held N min, slot state 'unknown' from production observe_cycle;
count of N in {20,35,61,120,480} unknown; polling null.
"""
import os, sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
sys.path.insert(0,"tests")
from datetime import datetime, timedelta, timezone
from harness import FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const, pump_signals, room_source
from heatpump_optimizer.inputs import InputReader
NOW = datetime(2026,12,10,2,0,tzinfo=timezone.utc)
def flag(age, polling):
    st=FakeState("on", last_updated=NOW-timedelta(minutes=age), last_reported=(NOW-timedelta(minutes=1)) if polling else None)
    hass=FakeHass({"binary_sensor.backup":st})
    cfg={const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY:"binary_sensor.backup"}
    eh=pump_signals.read_electric_heat(InputReader(hass,cfg,now=lambda:NOW))
    return eh.compressor_draw_distorted, eh.backup_heater
def room(age, polling):
    st=FakeState("0", unit="W", last_updated=NOW-timedelta(minutes=age), last_reported=(NOW-timedelta(minutes=1)) if polling else None)
    hass=FakeHass({"sensor.ac_power":st})
    cfg={const.CONF_ROOM_SOURCE_A_POWER_ENTITY:"sensor.ac_power", const.CONF_ROOM_SOURCE_A_KIND:"air-to-air"}
    r=room_source.observe_cycle({}, InputReader(hass,cfg,now=lambda:NOW), NOW, 21.0, cfg, dt_h=0.5)
    s=r.get("a") or next(iter(r.values()), None)
    return getattr(s,"unknown",None), getattr(s,"unknown_reason",None)
for polling in (False, True):
    ages=(20,35,60,90,240)
    res=[flag(a,polling) for a in ages]
    print(f"V2 flag polling={polling} " + " ".join(f"age{a}:distorted={d},backup={b}" for a,(d,b) in zip(ages,res)) + f" undistorted_count={sum(1 for d,_ in res if not d)}/5")
    ages=(20,35,61,120,480)
    res=[room(a,polling) for a in ages]
    print(f"V2 room polling={polling} " + " ".join(f"age{a}:{u}/{why}" for a,(u,why) in zip(ages,res)) + f" unknown_count={sum(1 for u,_ in res if u)}/5")
