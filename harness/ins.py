"""Work for callgrind: argv tree kind n. n fresh parameter sets, each stepped 24 times (the shape of a slab fit's trial: 5 to 6 h at 0.25 h). Kinds are mine, not the builder's."""
import sys; from rc import *; load(sys.argv[1]); kind,n=sys.argv[2],int(sys.argv[3])
from heatpump_optimizer.thermal_model import ThermalModel as M, ThermalParameters as P, ThermalState as S
from heatpump_optimizer.zone_groups import ZoneGroupSpec as Z
from heatpump_optimizer import defrost
s=S(room_temperature=20.3,slab_temperature=24.,outdoor_temperature=-3.,upper_floor_temperature=21.,lower_floor_temperature=19.,buffer_tank_temperature=41.)
if kind=="radiators2z": p=P(two_zone_enabled=True,upper_floor_emitter="radiators",lower_floor_emitter="radiators",mixing_valve_mode="manual",buffer_tank_volume=500.,dhw_enabled=True)
else: p=P(zone_groups=tuple(Z(f"z{i}",f"R{i}",emitter_kind="slab" if i%2 else "direct",slab_mass_kwh_per_k=3. if i%2 else 0.,slab_transfer_kw_per_k=.6 if i%2 else 0.) for i in range(4)),internal_gains_profile=[.2]*24,defrost_derate=defrost.DefrostDerate()); s=dataclasses.replace(s,zone_temperatures=(20.,)*4,zone_slab_temperatures=(23.,)*4)
for i in range(n):
    m=M(dataclasses.replace(p,heat_loss_coefficient=.1+.001*i)); t=s
    for _ in range(24): t=m.simulate_step(t,1.5,-2.,dt_hours=.25)
