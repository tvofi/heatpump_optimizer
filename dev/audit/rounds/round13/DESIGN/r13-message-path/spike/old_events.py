"""The five old events over one seeded payload series, in a real core. usage: old_events.py <tree> <config dir>"""
import os
for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")
import asyncio,sys,json,random,datetime as dt,os
sys.path.insert(0,sys.argv[1]+"/custom_components")
from homeassistant import bootstrap,core,loader,config_entries
from homeassistant.util import dt as du
async def main(cfg):
    from heatpump_optimizer import notifier,issues
    hass=core.HomeAssistant(cfg); loader.async_setup(hass); hass.config_entries=config_entries.ConfigEntries(hass,{}); await bootstrap.async_load_base_functionality(hass)
    fired=[]
    @core.callback
    def on(e):
        if e.event_type.startswith('heatpump'): fired.append((e.event_type,json.dumps(dict(e.data),sort_keys=True)))
    hass.bus.async_listen('*',on)
    n=notifier.Notifier(hass,'e1',lambda c:c.close()); await n.async_load()
    z=dt.datetime(2026,1,1,tzinfo=du.UTC); clock=[z]; notifier.dt_util=type('T',(),{'utcnow':staticmethod(lambda:clock[0])}); new=hasattr(n,'tell')
    r=random.Random(5); arms=sys.argv[3] if len(sys.argv)>3 else 'mixed'; room=21.
    for i in range(4000):
        clock[0]=z+dt.timedelta(minutes=30*i)
        d={'mode':'auto','min_temperature':20.,'reading_ok':{'upper_floor_temperature':True},'indoor_temperature':round(room,1)}
        if arms=='mixed':
            d|={'insight':{'monthly_report':{'month':f'2026-{1+i//1400:02d}','total_sek':9.}},'savings_months':[],'currency':'SEK','horizon':{'t':['a'],'room':[19.2 if r.random()<.05 else 21],'space_reason':['idle']},
                'input_problems':[{'input':'x','problem':'stale','age_minutes':9,'max_age_minutes':5}] if r.random()<.1 else [],'plan_stale':r.random()<.05,'plan_age_minutes':100}
        else:
            room-=.05
            if arms=='no sensor': d['reading_ok']={'upper_floor_temperature':False}
            if arms=='off': d['mode']='off'
            if arms=='recovers' and i>200: room=21.
        n.handle(d)
        if new: n.heard=True; n.watch_cold(d['indoor_temperature'] if d['reading_ok']['upper_floor_temperature'] else None,None if d['mode']=='off' else 20.,True); n.tell()
        if i%50==0: await asyncio.sleep(0)
        if arms!='mixed' and i>400: break
    await hass.async_block_till_done()
    old=[f for f in fired if f[0]!='heatpump_optimizer_message']; msg=[json.loads(f[1]) for f in fired if f[0]=='heatpump_optimizer_message']
    import hashlib,collections
    print(arms,'| old events',len(old),hashlib.sha256(json.dumps(old).encode()).hexdigest()[:12],dict(collections.Counter(f[0][19:] for f in old)),'| messages',dict(collections.Counter(m['message'].split(':')[0]+'/'+m['urgency'] for m in msg)),'| house_cold up at the end',('heatpump_optimizer','house_cold_e1') in issues.ir.async_get(hass).issues); sys.stdout.flush(); os._exit(0)
asyncio.run(main(sys.argv[2]))
