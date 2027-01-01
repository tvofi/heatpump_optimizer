#!/usr/bin/env python3
"""verify-D6-3, V2 for D6-s7-04 sentence L71: sign of (effective UA - heat_loss_kw_per_c) against lower_floor_loss_ratio.
Metric: ratios (of 0.5, 1.0, 1.5) where heat_loss_kw_per_c < effective UA. The sentence needs every ratio != 1.
Command: cd <tree> && PYTHONPATH=tests/hastub python3 v2_ua.py
Perturbation: the ratio itself; null control: ratio 1 gives no difference.
"""
import sys; sys.path[:0]=["custom_components","tests","tests/hastub"]
import dataclasses, inspect, re
from pathlib import Path
from heatpump_optimizer.thermal_model import ThermalParameters as T
src=Path("custom_components/heatpump_optimizer/thermal_model.py").read_text()
print(inspect.getsource(T.zone_heat_losses.fget if isinstance(T.zone_heat_losses,property) else T.zone_heat_losses.func if hasattr(T.zone_heat_losses,'func') else T.zone_heat_losses))
for l in [x for p in Path("custom_components/heatpump_optimizer").glob("*.py") for x in re.findall(r".*heat_loss_kw_per_c.*",p.read_text())][:14]: print("  |",l.strip()[:170])
base=T()
for r in (0.5,1.0,1.5):
    p=dataclasses.replace(base,two_zone_enabled=True,lower_floor_loss_ratio=r)
    u=p.heat_loss_coefficient; 
    print(f"ratio {r}: heat_loss_coefficient={u} lower_floor_heat_loss={p.lower_floor_heat_loss} zones={p.zone_heat_losses} effective={p.house_heat_loss_base:.4f}")
