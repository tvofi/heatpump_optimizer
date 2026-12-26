# part 1 on a one-zone house: base through the list against the coefficient itself
import random,warnings; warnings.simplefilter("ignore")
from heatpump_optimizer import thermal_model as TM
from heatpump_optimizer.zone_groups import legacy_zone_groups
r=random.Random(2);b=0;N=2000
for _ in range(N):
    p=TM.ThermalParameters(heat_loss_coefficient=round(r.uniform(.05,.5),3)); g=legacy_zone_groups(p); s=sum(z.ua_share for z in g)
    b+= p.heat_loss_coefficient*g[0].ua_share/s!=p.house_heat_loss_base
print("one zone: house_heat_loss_base moves in",b,"of",N)
