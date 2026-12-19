"""Cost Electricity Price (now) publishes _get_current_price; the blueprint calls it the spot price. Drive it with spot 1.0 and a 0.5 grid fee."""
import types
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
o=types.SimpleNamespace(_current_spot_price=lambda:1.0,_current_grid_fee=lambda now:0.5)
v=C._get_current_price(o); print("published",v,"spot",1.0)
txt=open("blueprints/automation/economy_mode_on_price_peak.yaml").read()
print("MISMATCH=%d"%int("hourly spot\n        price" in txt and v!=1.0 or ("spot price" in txt and v!=1.0)))
