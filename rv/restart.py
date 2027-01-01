"""Reviewer: the sketch's Notifier in a real core over an upgrade and a restart. usage: restart.py <tree> <config dir>"""
import asyncio,sys,os,logging
sys.path.insert(0,sys.argv[1]+"/custom_components")
from homeassistant import bootstrap,core,loader,config_entries
from homeassistant.helpers import issue_registry as ir
async def boot(cfg):
    hass=core.HomeAssistant(cfg); loader.async_setup(hass); hass.config_entries=config_entries.ConfigEntries(hass,{})
    await bootstrap.async_load_base_functionality(hass); got=[]
    hass.bus.async_listen('heatpump_optimizer_message',core.callback(lambda e:got.append(e.data['message'])))
    hass.bus.async_listen('heatpump_optimizer_comfort_at_risk',core.callback(lambda e:got.append('OLD comfort_at_risk')))
    hass.bus.async_listen('heatpump_optimizer_monthly_receipt',core.callback(lambda e:got.append('OLD receipt')))
    return hass,got
async def stop(hass):
    await hass.async_block_till_done()
    reg=ir.async_get(hass); await reg._store.async_save(reg._data_to_save())
REC={'mode':'auto','min_temperature':20.,'insight':{'monthly_report':{'month':'2026-01','total_sek':9.}},'savings_months':[],'currency':'SEK','input_problems':[],'plan_stale':False}
COLD=REC|{'horizon':{'t':['a'],'room':[19.],'space_reason':['idle']}}
async def main(cfg):
    from heatpump_optimizer import notifier,issues
    async def start(hass):
        tasks=[]; n=notifier.Notifier(hass,'e1',lambda c:tasks.append(hass.async_create_task(c))); await n.async_load(); return n
    async def cyc(hass,n,d):
        if d: n.handle(d)
        n.tell(); await hass.async_block_till_done()
    up=lambda h,i,**k: issues.set_issue(h,i,True,entry_id='e1',**k)
    # 1 upgrade: a notice's registry event before the first payload
    for early in (False,True):
        d=os.path.join(cfg,f'u{early}'); os.makedirs(d); h,got=await boot(d); n=await start(h)
        if early: up(h,'price_feed_stale'); await cyc(h,n,None)
        await cyc(h,n,REC); print('first start, registry sync before the first payload =',early,'-> told',got)
    # 2 restart while two notices and a predicted cold stand
    d=os.path.join(cfg,'r'); os.makedirs(d); h,got=await boot(d); n=await start(h); await cyc(h,n,REC)
    up(h,'plan_below_comfort_floor'); up(h,'pump_fault_hold'); up(h,'solve_failures',persistent=True); await cyc(h,n,COLD); await cyc(h,n,COLD)
    print('before the restart told',got); 
    for k in range(2):
        await stop(h); h,got=await boot(d); n=await start(h); st=dict(issues.standing(h,'e1'))
        await cyc(h,n,REC)                       # the first payload: no plan yet, so no horizon and no plan notice
        up(h,'plan_below_comfort_floor'); up(h,'pump_fault_hold'); await cyc(h,n,COLD)
        print('restart',k+1,'| registry says standing at load',sorted(st),'| told',got)
    # 3 the same restart with every notice up again before the first sync: null
    await stop(h); h,got=await boot(d); n=await start(h); up(h,'plan_below_comfort_floor'); up(h,'pump_fault_hold'); await cyc(h,n,COLD); print('NULL restart, all up before the first sync | told',got)
    # 4 a cold house over a restart: watch_cold with the floors kept, as the note stores them
    import datetime as dt; from homeassistant.util import dt as du; from heatpump_optimizer import cold_watch
    clock=[dt.datetime(2026,1,1,tzinfo=du.UTC)]; real=notifier.dt_util; notifier.dt_util=type('T',(),{'utcnow':staticmethod(lambda:clock[0])})
    d=os.path.join(cfg,'c'); os.makedirs(d); h,got=await boot(d); n=await start(h); room=REC|{'reading_ok':{'upper_floor_temperature':True},'indoor_temperature':16.}
    log=[]
    for i in range(160):
        if i==80:
            await stop(h); kept=n._cold.floors; h2,got2=await boot(d); log.append(('told before',list(got))); h,got=h2,got2; n=await start(h); n._cold=cold_watch.Cold(floors=kept)
        n.handle(room); n.watch_cold(room,True); n.tell(); await h.async_block_till_done()
        up_=any(k[1]=='house_cold_e1' and v.active for k,v in ir.async_get(h).issues.items())
        if not log or log[-1][0]!=up_ and isinstance(log[-1][0],bool) or i==80: log.append((up_,f'{i/6:.1f} h'))
        clock[0]+=dt.timedelta(minutes=10)
    print('16 C house, restart at 13.3 h | house_cold up from',log,'| told after',got)
    sys.stdout.flush(); os._exit(0)
logging.disable(50); asyncio.run(main(sys.argv[2]))
