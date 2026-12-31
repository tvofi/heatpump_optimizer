exec(open(__file__.replace('probe3','probe')).read().split('if __name__')[0])
import house_plant as hp
from heatpump_optimizer import thermal_model as TM
orig = hp.Plant.__init__
def patched(self, *a, **k):
    orig(self, *a, **k)
    if self.combi:
        p = TM.ThermalParameters.from_config(a[0])
        self.c[0] = max(p.buffer_tank_volume + p.dhw_tank_volume, 1.0) * hp.WATER_KWH_PER_L_K / 2.0
        print("plant L", p.buffer_tank_volume, "+", p.dhw_tank_volume, flush=True)
hp.Plant.__init__ = patched
for name in ("layered", "uniform", "migrated", "no_hybrid"):
    print("RES", *run(variant(name)), flush=True)
