"""Does the hot-water standby rate give way at 0 samples, with and without its anchors? Run from the tree."""
import sys
from pathlib import Path
t=Path.cwd(); sys.path[:0]=[str(t/p) for p in ("tests/hastub","tests","custom_components")]
from heatpump_optimizer.dhw_learning import StandbyCooling as S
from heatpump_optimizer.thermal_model import ThermalParameters
import inspect
p=ThermalParameters.from_config({}); s=S.__new__(S); s.configured=float(p.dhw_cooling_rate); s.tank_volume=float(p.dhw_tank_volume)
for a in (False,True):
    for n in (0,5):
        d={"cooling_rate":4*s.configured,"cooling_samples":n}
        if a: d.update(cooling_configured=s.configured,cooling_tank_volume=s.tank_volume)
        print(f"anchors={a!s:5} samples={n}: {'gives way' if s.superseded(d) else 'kept'}")
