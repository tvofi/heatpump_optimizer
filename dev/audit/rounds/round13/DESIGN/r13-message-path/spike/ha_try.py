"""The blueprint and the repairs registry in a real Home Assistant core. usage: ha_try.py <config dir>"""
import asyncio,sys,datetime as dt,logging
from homeassistant import core,loader,config_entries
from homeassistant.helpers import entity_registry as er,device_registry as dr,issue_registry as ir,area_registry as ar,floor_registry as fr,label_registry as lr,category_registry as cr,restore_state,entity,template,translation
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as du
async def main(cfg):
    hass=core.HomeAssistant(cfg); hass.config.time_zone='Europe/Stockholm'; du.set_default_time_zone(du.get_time_zone('Europe/Stockholm'))
    from homeassistant import bootstrap
    loader.async_setup(hass); hass.config_entries=config_entries.ConfigEntries(hass,{})
    await bootstrap.async_load_base_functionality(hass)
    logging.basicConfig(level=logging.WARNING); hass.set_state(core.CoreState.running)
    log=[]; asked=[]; queue=[]
    def rec(name): 
        async def f(call): log.append((name,dict(call.data)))
        return f
    hass.services.async_register('notify','send_message',rec('entity')); hass.services.async_register('notify','mobile_app_x',rec('phone'))
    async def get(call): asked.append(dict(call.data)); return {'messages':[m for m in queue if m['group'] in call.data['groups']]}
    hass.services.async_register('heatpump_optimizer','get_messages',get,supports_response=core.SupportsResponse.ONLY)
    now=du.now(); f=lambda d:(now+dt.timedelta(seconds=d)).strftime('%H:%M:%S')
    base={'notify_entity':'notify.phone'}
    def auto(i,**k): return {'id':i,'alias':i,'use_blueprint':{'path':'hpo/n.yaml','input':base|k}}
    day=dict(quiet_start=f(7200),quiet_end=f(10800)); night=dict(quiet_start=f(-3600),quiet_end=f(8))
    wait={'id':'wait','alias':'wait','mode':'parallel','trigger':[{'platform':'event','event_type':'waittest'}],'action':[{'delay':{'seconds':3}},{'action':'notify.mobile_app_x','data':{'message':'late'}}]}
    async def setup(autos):
        assert await async_setup_component(hass,'automation',{'automation':autos}); await hass.async_block_till_done()
    await setup([auto('day',**day),auto('button',phone_action='notify.mobile_app_x',**day),auto('night',**night),auto('off',notify_trouble=False,**day),wait])
    await asyncio.sleep(.5)
    print('automations',{s.entity_id:s.state for s in hass.states.async_all('automation')})
    M=lambda u,g,t:{'entry_id':'e','id':t,'group':g,'urgency':u,'title':'Home','message':t,'url':'/config/repairs','button':'Open'}
    async def fire(m): 
        log.clear(); hass.bus.async_fire('heatpump_optimizer_message',m); await asyncio.sleep(.4); return [(n,d['message'],(d.get('data') or {}).get('tag')) for n,d in log]
    print('act_now pump  :',await fire(M('act_now','pump','fault')))
    print('look prices   :',await fire(M('look','prices','old prices')))
    print('log plan      :',await fire(M('log','plan','short')))
    print('look settings :',await fire(M('look','settings','offer')))
    queue[:]=[M('look','money','receipt'),M('look','prices','old prices')]; log.clear()
    hass.bus.async_fire('waittest'); await asyncio.sleep(.3); await hass.services.async_call('automation','turn_off',{'entity_id':'automation.wait'},blocking=True)
    await asyncio.sleep(9); print('quiet hours end:',[(n,d['message'],d['title']) for n,d in log],'asked since',str(asked[0]['since'])[:19],'quiet start was',night['quiet_start'],'| a waiting automation that was stopped sent:',any(d['message']=='late' for _,d in log))
    ev=[]; hass.bus.async_listen('repairs_issue_registry_updated',lambda e:ev.append((e.data['action'],e.data['issue_id'])))
    for n in (1,1,2): ir.async_create_issue(hass,'heatpump_optimizer','x_e',is_fixable=False,severity='error',translation_key='x',translation_placeholders={'n':str(n)})
    ir.async_delete_issue(hass,'heatpump_optimizer','x_e'); await hass.async_block_till_done(); print('registry events for same, same, changed, deleted:',ev)
    import os; sys.stdout.flush(); os._exit(0)
import faulthandler; faulthandler.dump_traceback_later(22,exit=True); asyncio.run(main(sys.argv[1]))
