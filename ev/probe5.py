# is m8 (coordinator earns on cap.measured_heat) observable? drive the real function on a pump-estimate plant
import sys,asyncio,types,json,re,glob; sys.path[:0]=['custom_components','tests/hastub','tests']
from heatpump_optimizer import const as c, coordinator as cm, heat_energy as he, thermal_model as t
for name,src in (('pump_estimate','estimate'),('meter','meter')):
    cfg={c.CONF_POWER_ENTITY:'sensor.p',c.CONF_THERMAL_POWER_ENTITY:'sensor.h',c.CONF_THERMAL_POWER_SOURCE:src}
    log=[]
    class F: pass
    f=F(); f._config=cfg; f._thermal_params=t.ThermalParameters.from_config(cfg); f._ctx=f; f._lower_floor_loss_ratio=1.0
    f._heat_loss_anchors=lambda: cm.heat_loss_anchors(f._thermal_params,cfg,he.meter_of(f).earned,1.0)
    def re_(prior): log.append(('reanchor',prior['house_heat_loss_basis'],'->',f._heat_loss_anchors()['house_heat_loss_basis'])); return False
    f._reanchor_house_heat_loss_scale=re_
    async def sv(): log.append('save')
    f._async_save_thermal_learning=sv
    asyncio.run(cm._async_earn_heat_basis(f,2.0)); asyncio.run(cm._async_earn_heat_basis(f,2.0))
    print(name,'earned',he.meter_of(f).earned,log)
for g in glob.glob('custom_components/heatpump_optimizer/*.py'):
    for i,l in enumerate(open(g).read().splitlines(),1):
        if re.search(r'\.earned\b',l): print('reader',g.rsplit('/',1)[1],i,l.strip()[:140])
