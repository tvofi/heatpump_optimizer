import sys; R=sys.argv[1]; sys.path[:0]=[R+"/tests/hastub",R]
from custom_components.heatpump_optimizer import const as K, thermal_model as T
print("CONF_ZONE_EMITTERS there:",hasattr(K,"CONF_ZONE_EMITTERS"),"| zone_emitters parameter there:","zone_emitters" in T.ThermalParameters.__dataclass_fields__)
