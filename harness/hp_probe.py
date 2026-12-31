"""Own houses and steps against version 4 of the page."""
import sys,os,copy,asyncio,json,datetime
S=os.path.abspath('.'); sys.path.insert(0,S); sys.argv=['x',os.environ['HOME']+'/v12']
import houses,gather,page,plan_start
from houses import HOUSES,C
from page import run,Ev
from test_v3 import RECORDS,START
def add(name,base,cfg={},states={},drop=()):
    h=copy.deepcopy(HOUSES[base]); h['config'].update(cfg); h['states'].update(states)
    for d in drop: h['states'].pop(d,None)
    HOUSES[name]=h
def look(c,rec=RECORDS):
    with houses.frozen(): t=json.loads(json.dumps(gather.gather(c,rec,card='13.0.0').tree,default=str))
    r=run(Ev(t,'D')); out={k:(str(r[k][0]),[p['code'] for p in r[k][1]]) for k in('hot_water','plan_dhw','plan_cold')}
    return t['C']['plan_start'],t['D'].get('dhw_temperature'),t['D'].get('predictive_info',{}).get('dhw_floor_breach_c'),out
def show(n,c,rec=RECORDS):
    s,d,b,o=look(c,rec); print(f'{n:58}',s and ''.join('YN'[not v] for v in s.values()),d,b,'|',' | '.join(f'{k}: {v[0]} {",".join(v[1])}' for k,v in o.items()),flush=True)
ST=['layered','uniform','tank_in_tank']; ones=[n for n in HOUSES if 'one_sensor' in n]
print('house / start (house, lower floor, tank) / hot water C / dhw breach')
print('-- 1: one sensor, read at 38 C for real')
for n in ones:
    e=copy.deepcopy(HOUSES[n]); v=e['states']['sensor.buffer']; e['states']['sensor.buffer']=(38.0,v[1]); HOUSES['cold_'+n]=e; show('cold_'+n,houses.build('cold_'+n))
print('-- 1: both sensors set on a combi store, one dead')
base=[n for n in HOUSES if n in('combi_layered','combi_two_zones_layered')]
for n in base:
    add('two_'+n,n,{C.CONF_BUFFER_TANK_TEMP_ENTITY:'sensor.buffer'},{'sensor.buffer':(40.0,'°C')})
    show('two_'+n+' both live',houses.build('two_'+n))
    for d in('sensor.tank','sensor.buffer'): show('two_'+n+' dead '+d,houses.build('two_'+n,silent=(d,)))
print('-- 2: after a restart, before the first plan')
for n in ones[:1]+ones[3:4]+['mode_dhw_only','mode_heat_only_full','two_zones']:
    c=houses.build(n,solved=False); show(n+' no reading',c,START)
    with houses.frozen(): asyncio.run(houses.published(c))
    show(n+' read, not planned',c,START)
print('-- 3: a plan that takes effect without a new start? mode change during the solve; a reload')
c=houses.build('mode_dhw_only',silent=('sensor.indoor',)); p=c._pipeline; s0=p.hub.start; r0=p.hub.result
houses.answer(c,'mode_dhw_only','sensor.indoor',True)
import dataclasses
async def ended(*a): 
    r=await whole.run_solver(*a); p.reads=dataclasses.replace(p.reads,released=lambda:True); return r
whole=p.effects; reads=p.reads
with houses.frozen(): asyncio.run(c._update_current_state())
p.effects=dataclasses.replace(whole,run_solver=ended)
with houses.frozen(): asyncio.run(c.async_run_optimization())
print('unloaded during the solve: plan replaced',p.hub.result is not r0,'start replaced',p.hub.start is not s0,p.hub.start)
