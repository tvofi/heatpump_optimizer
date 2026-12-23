import sys,itertools; sys.path[:0]=['custom_components','tests/hastub','tests']
from heatpump_optimizer import const as c, thermal_model as t
ax=[(c.CONF_HEAT_PUMP_SWITCH_ENTITY,[None,'switch.a']),(c.CONF_SPACE_SETPOINT_ENTITY,[None,'number.a']),(c.CONF_POWER_ENTITY,[None,'sensor.p']),(c.CONF_COMPRESSOR_FREQ_SENSOR,[None,'sensor.f']),
(getattr(c,'CONF_FREQ_CONTROL_ENTITY',None) or getattr(c,'CONF_COMPRESSOR_FREQ_ENTITY',None) or 'compressor_freq_entity',[None,'number.f']),(c.CONF_FREQ_CONTROL_MODE,[None,'control','monitor']),(c.CONF_COMPRESSOR_MODULATION,[None,'auto','modulating','on_off'])]
print('#',[a for a,_ in ax])
for v in itertools.product(*[l for _,l in ax]):
    cfg={k:x for (k,_),x in zip(ax,v) if x is not None}; print(v,t.learner_unmetered(cfg),t.levels_clamped(cfg))
from heatpump_optimizer.fabric_learning import HeatLossLearned as H, reanchor_learned as r
e={c.CONF_POWER_ENTITY:'sensor.p',c.CONF_THERMAL_POWER_ENTITY:'sensor.h',c.CONF_THERMAL_POWER_SOURCE:'estimate'}
b=t.heat_loss_basis(e,True)
print('#upgrade: stored measured_heat, basis now',b,'voids',t.heat_loss_basis_voids('measured_heat',b),'reanchored',r(H(1.4,300,1.0,0),(0.2,0.0),'measured_heat',{"house_heat_loss_anchor":0.2,"lower_floor_loss_anchor":None,"house_heat_loss_basis":b,"heat_loss_zone_entities":{}}))
