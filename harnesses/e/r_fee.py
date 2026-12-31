"""P1: grid-fee / export-price entity bounded only by finiteness. usage: r_fee.py KEY=grid_fee_entity|pv_export_price_entity VALUE."""
# Run from the repository root with PYTHONPATH=tests/hastub:tests:custom_components (common.py and coordkit.py beside it).
# Exit 1: the fault shows. Control (exit 0): r_fee.py pv_export_price_entity 0.3
import sys, asyncio; sys.path[:0]=[__file__.rpartition("/")[0] or "."]
from common import *
key,val=(sys.argv[1:3] if len(sys.argv)>2 else ("pv_export_price_entity","1e300"))  # control: pv_export_price_entity 0.3
cfg={key:"sensor.x","pv_enabled":True,"pv_peak_kw":8.0,"grid_fee_enabled":True,"grid_fee_mode":"entity"}
c = make({"sensor.x":FakeState(val,unit="SEK/kWh")},cfg)
c._solar_radiation_forecast=[600.0]*48
for row in c._weather_forecast: row["solar_irradiance"]=600.0
r=run(c)
pow=[round(x,1) for x in r.power_schedule[:96]]
print(f"{key}={val}: status={r.status} kwh={kwh(r)} predicted_cost={r.predicted_cost:.4g} baseline_cost={r.baseline_cost:.4g} price0={r.prices[0] if hasattr(r,'prices') and len(r.prices) else None} first16={pow[:16]}")
sys.exit(1 if abs(r.baseline_cost)>1e6 or abs(r.predicted_cost)>1e6 else 0)
