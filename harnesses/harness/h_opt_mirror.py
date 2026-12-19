# Counts seeds the optimality.py:1078 comment calls "two-zone only (mirroring _space_only_starts)"
# that _space_only_starts nevertheless carries single-zone. Key: presence of the thermostat 0.35x bang-bang.
import sys, os, numpy as np
sys.path.insert(0, 'tests'); sys.path.insert(0, os.environ.get('CC','custom_components'))
from profiles import house, DT
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
import heatpump_optimizer.optimizer as o
n=96; pr=np.linspace(0.5,2.0,n); ref=np.full(n,1.0); pmax=3.0
m=ThermalModel(ThermalParameters.from_config(house(two_zone=False)))
st=ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0)
sp=o._space_only_starts(m, st, 21.0, np.full(n,1.5), ref, pr, [(0.0,pmax)]*n, pmax, DT)
t035=o._price_ranked_start(pr, float(ref.sum()*DT)*o._LOW_ENERGY_START_FRACTION, pmax, DT)
in_space=any(np.array_equal(s,t035) for s in sp)
dh=o._dhw_space_starts(np.full(n,1.5), np.full(n,1.5), ref, np.full(n,pmax), pr, pmax, DT, False)
in_dhw=any(np.array_equal(s,np.minimum(t035,pmax)) for s in dh)
print(int(in_space != in_dhw))
if os.environ.get('NULL'):
    t020=o._price_ranked_start(pr, float(ref.sum()*DT)*o._DEEP_LOW_ENERGY_START_FRACTION, pmax, DT)
    g020=o._price_ranked_start(pr, float(np.full(n,1.5).sum()*DT)*o._DEEP_LOW_ENERGY_START_FRACTION, pmax, DT)
    a=any(np.array_equal(s,t020) for s in sp); b=any(np.array_equal(s,g020) for s in dh)
    print('null(guess-0.20x mirror mismatch):', int(a!=b))
