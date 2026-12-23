import sys; sys.path[:0]=["tests/hastub","tests","."]
from types import SimpleNamespace as N
from custom_components.heatpump_optimizer import climate, switch
def mk(cls,mode,pm):
    o=object.__new__(cls); o.coordinator=N(mode=mode,data={"mode":pm,"optimization_status":"ok"}); return o
for m in ("off","auto","economy","comfort","manual"):
    p="auto" if m=="off" else "off"; a=mk(climate.HeatPumpOptimizerClimate,m,p); b=mk(switch.OptimizerEnableSwitch,m,p)
    print(m,a.hvac_mode,a.preset_mode,b.is_on,b.extra_state_attributes)
