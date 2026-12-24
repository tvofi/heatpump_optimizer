"""Own probe; run from a tree root with PYTHONPATH=tests/hastub."""
import sys, os, itertools, random, types
sys.path[:0]=[os.path.join(os.getcwd(),'tests'),os.path.join(os.getcwd(),'custom_components')]
from datetime import datetime, timedelta, timezone
import harness
from harness import FakeHass, FakeState
from heatpump_optimizer import quiet_windows as qw, inputs as I, const as C, early_cutoff as ec, coordinator as co
from heatpump_optimizer.entry_config import EntryConfig as EC
from heatpump_optimizer.external_heat import *
U=timezone.utc; NOW=datetime(2026,6,3,12,0,tzinfo=U)
def st(v,age,upd=None,unit=None): return FakeState(v,unit=unit,last_reported=NOW-timedelta(minutes=age),last_updated=NOW-timedelta(minutes=age if upd is None else upd))
# 1. next window against a minute walk over the week
def truth(now,rows):
    best=None
    for off in range(-1,8):
        d=(now+timedelta(days=off)).replace(hour=0,minute=0)
        for a,b in rows:
            s=d+timedelta(hours=a); e=d+timedelta(hours=b if b>a else b+24)
            if e>now and (best is None or s<best[0]): best=(s,(a,b))
    return best and best[1]
f=lambda h:f"{int(h):02d}:{int(h*60)%60:02d}"
bad=n=0; ex=[]
cand=[(10,11),(20,24),(22,6),(0,5),(13.5,24),(23.5,7),(18,21)]
for rows in [(a,) for a in cand]+[(a,b) for a,b in itertools.combinations(cand,2) if not (max(a[0],b[0])<min(a[1] if a[1]>a[0] else 24,b[1] if b[1]>b[0] else 24) )]:
    if any(r[0]==0 for r in rows) and any(r[1]==24 or r[1]<r[0] for r in rows): continue
    if any(r[1]<r[0] and any(q!=r and q[0]<r[1] for q in rows) for r in rows): continue
    for q in range(0,24*4*2):
        now=NOW.replace(hour=0)+timedelta(minutes=15*q+3)
        got=qw.next_gchv_window(now,", ".join(f"{f(a)}-{f(b)}" for a,b in rows)); n+=1
        if got!=tuple(map(float,truth(now,rows))): bad+=1; ex.append((rows,now.strftime('%H:%M'),got,truth(now,rows)))
print('1 next window',n,'wrong',bad,ex[:3])
for s in ("08:00-08:00","00:00-24:00","00:00-00:00","08:00-08:00, 22:00-23:00"):
    try: print('  equal',s,[qw.next_gchv_window(NOW.replace(hour=h),s) for h in (3,12)],qw.gchv_fits_pump(s))
    except Exception as e: print('  equal',s,type(e).__name__,e)
# 2. a source that is polled but never repeats a value, then falls silent
if hasattr(I,'record_secondary'):
    keys={C.CONF_PV_PRODUCTION_ENTITY:('sensor.pv','kW'),C.CONF_INDOOR_HUMIDITY_ENTITY:('sensor.rh','%'),C.CONF_DHW_INLET_ENTITY:('sensor.inlet','°C'),C.CONF_COMPRESSOR_FREQ_SENSOR:('sensor.hz','Hz'),C.CONF_PV_EXPORT_PRICE_ENTITY:('sensor.exp','SEK/kWh'),C.CONF_BUFFER_ROOM_TEMP_ENTITY:('sensor.room','°C')}
    for label,seen in (('never repeated',False),('repeated once',True)):
        cfg={**{k:e for k,(e,_) in keys.items()},'pv_enabled':True}
        h=FakeHass({e:st('11.3',1,2 if seen else 1,u) for e,u in keys.values()})
        def go():
            r=I.InputReader(h,cfg,now=lambda:NOW); I.record_secondary(r,EC.from_mapping(cfg),live_fee=False,hybrid=False); return r.health
        a=go()
        for e,u in keys.values(): h.states.set(e,st('9.7',3*24*60,None,u))
        b=go()
        print('2',label,'live',a.problem_entity_ids,'| silent 3 days: named',b.problem_entity_ids,'| usable',[k for k,x in b.readings.items() if x.ok],'| quiet',[k for k,x in b.readings.items() if x.quiet])
# 3. detector: a fire confirmed, then the pump unknown and a slow rise for a day; and restart
def det(seq):
    d=ExternalHeatDetector(ExternalHeatConfig(enabled=True)); t=45.0; out=[]
    for i,(r,kw) in enumerate(seq):
        t+=r/3; out.append(d.update(ExternalHeatObservation(now=NOW+timedelta(minutes=20*i),dhw_temp=t,measured_power_kw=kw,dhw_max_rise_c_per_h=8.0)).active)
    return out
print('3 fire then unknown slow rise 24 h active:',sum(det([(3,0.0)]*4+[(1.5,None)]*72)[4:]),'of 72 passes; sawtooth +3/-3:',sum(det([(3,0.0)]*4+[(3,None),(-3,None)]*36)[4:]),'; first pass with one sample',det([(3,None)]))
# 4. defrost flag
real,ec.tank_reason=ec.tank_reason,lambda i:None
from homeassistant.util import dt as dtu
dtu.freeze(NOW)
for e,s in (('binary_sensor.d',st('on',5)),('binary_sensor.d',st('on',45)),('binary_sensor.d',st('on',45,46)),('binary_sensor.d',st('on',-1)),('sensor.d',st('on',1)),('sensor.d',st('1',1)),('switch.d',st('on',1))):
    print('4 defrost',e,s.state,round((NOW-s.last_reported).total_seconds()/60),ec._plant_exempt(types.SimpleNamespace(config={'heat_pump_defrost_entity':e},hass=FakeHass({e:s}))))
print('4 limits',C.INPUT_MAX_AGE_MINUTES[C.CONF_HEAT_PUMP_DEFROST_ENTITY],C.INPUT_ON_CHANGE_MAX_AGE_MINUTES[C.CONF_HEAT_PUMP_DEFROST_ENTITY])
