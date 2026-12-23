# reviewer-built probe: D12 cells + dhw_windows save semantics + learner table + defaults, run at each tree
import sys,itertools,json
sys.path[:0]=['custom_components','tests/hastub','tests']
from heatpump_optimizer import const as c, thermal_model as t, topology as tp
TZ={c.CONF_UPPER_FLOOR_HEAT_LOSS:.08,c.CONF_LOWER_FLOOR_HEAT_LOSS:.07}
ctl={'none':{},'sw':{c.CONF_HEAT_PUMP_SWITCH_ENTITY:'switch.a'},'sp':{c.CONF_SPACE_SETPOINT_ENTITY:'number.a'},'sw+sp':{c.CONF_HEAT_PUMP_SWITCH_ENTITY:'switch.a',c.CONF_SPACE_SETPOINT_ENTITY:'number.a'},'sw+fs':{c.CONF_HEAT_PUMP_SWITCH_ENTITY:'switch.a',c.CONF_COMPRESSOR_FREQ_SENSOR:'sensor.f'}}
zone={'1z':{},'loss':TZ,'loss-off':{**TZ,c.CONF_TWO_ZONE_MODE:'off'},'2z':{c.CONF_TWO_ZONE_MODE:'on'}}
dhw={'nodhw':{c.CONF_DHW_ENABLED:False},'dhw':{c.CONF_DHW_ENABLED:True},'legacy':{}}
valve={'direct':{},'shunt':{c.CONF_MIXING_VALVE_MODE:'manual'}}
mod={'auto':{},'mod':{c.CONF_COMPRESSOR_MODULATION:'modulating'},'onoff':{c.CONF_COMPRESSOR_MODULATION:'on_off'}}
for (a,A),(b,B),(d,D),(v,V),(m,M) in itertools.product(ctl.items(),zone.items(),dhw.items(),valve.items(),mod.items()):
    cfg={c.CONF_HOUSE_HEAT_LOSS_COEFFICIENT:.3,**A,**B,**D,**V,**M}
    p=t.ThermalParameters.from_config(cfg); r=tp.rank_sensor_advisor(cfg) or {}
    print('|'.join((a,b,d,v,m)),t.levels_clamped(cfg),bool(t.learner_unmetered(cfg)),p.two_zone_enabled,round(t.ThermalModel(p).flow_target_for_indoor(21,-10),3),[x['key'] for x in r.get('candidates',[]) if 'dhw' in x['key'] or 'lower' in x['key']])
if hasattr(t,'dhw_windows_save_updates'):
    for ex in (0,1):
        for w in (None,'','05:30-07:00',c.DEFAULT_DHW_WINDOWS,'garbage'):
            for cur in ({},{c.CONF_DHW_ENABLED:False},{c.CONF_DHW_ENABLED:True},{c.CONF_DHW_ENABLED:False,c.CONF_DHW_WINDOWS:'05:30-07:00'},{c.CONF_DHW_ENABLED:False,c.CONF_DHW_TEMP_ENTITY:'sensor.t',c.CONF_DHW_WINDOWS:'06:00-07:00'}):
                s={} if w is None else {c.CONF_DHW_WINDOWS:w}
                print('#save',ex,repr(w),cur,t.dhw_windows_save_updates(s,cur,explicit=bool(ex)))
    print('#save-posted-off',t.dhw_windows_save_updates({c.CONF_DHW_WINDOWS:'05:30-07:00',c.CONF_DHW_ENABLED:False},{}))
