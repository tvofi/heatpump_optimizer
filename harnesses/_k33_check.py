import sys, runpy, asyncio
from unittest import mock
sys.argv=["x"]
src=open("../out/G5/D17-k3-3.py").read().split("ARM = ")[0]
g={"__name__":"k33"}; exec(compile(src,"k33","exec"),g)
from heatpump_optimizer import optimizer as opt_mod
rec=[]
ob=opt_mod.HeatPumpOptimizer._build_comfort_bounds
def spy(self,*a,**k):
    o=ob(self,*a,**k); rec.append(float(o[1].min())); return o
_o = opt_mod.OptimizationConfig.get_temp_bounds
def _c(self, hour, when=None):
    lo, hi = _o(self, hour, when); return (max(lo, 15.0), hi)
for arm in (0,1):
    rec.clear()
    with mock.patch.object(opt_mod.HeatPumpOptimizer,"_build_comfort_bounds",spy):
        if arm:
            with mock.patch.object(opt_mod.OptimizationConfig,"get_temp_bounds",_c):
                r=asyncio.run(g["run"]("economy",16.0,-15.0))
        else:
            r=asyncio.run(g["run"]("economy",16.0,-15.0))
    print(f"RESULT check_arm{arm}_economy_min16_out-15 min_floor={min(rec) if rec else None} planned={r}")
