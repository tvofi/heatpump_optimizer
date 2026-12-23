# reviewer's probe: a missing price at wood_fuel._scan_wood_night against heat_price.raw_heat_prices / cheaper_steps
import sys; sys.path[:0]=["custom_components","tests/hastub"]
from datetime import datetime,timedelta,timezone
from heatpump_optimizer import wood_fuel as w
now=datetime(2026,12,1,18,tzinfo=timezone.utc); ts=[now+timedelta(hours=i) for i in range(24)]
wood=0.5; cops=[3.0]*24
for name,late in (("known 3.0 (pump dearer)",3.0),("None",None),("nan",float("nan")),("known 0.9 (pump cheaper)",0.9)):
    prices=[3.0]*6+[late]*18
    print(name,"-> _scan_wood_night(best_i, expensive_next) =",w._scan_wood_night(now,prices,ts,cops,wood,24),
          "| cheaper_steps tomorrow any:",any(w.cheaper_steps(wood,prices,cops,[True]*24)[6:]))
if hasattr(w.heat_price,"raw_heat_prices"): print("raw_heat_prices([None],[3.0]) =",w.heat_price.raw_heat_prices([None],[3.0],1,False))
