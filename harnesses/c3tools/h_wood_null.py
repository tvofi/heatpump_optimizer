"""simulate_plan wood_price_sek_m3 selector unit vs the options-flow field's unit for the same setting (instance currency EUR)."""
import sys,yaml
sys.path.insert(0,"tests")
from harness import FakeHass
from heatpump_optimizer import config_flow as CF
h=FakeHass(); h.config.currency="SEK"
opt=CF._money(10000,10,h,{},"/m³").config["unit_of_measurement"]
y=yaml.safe_load(open("custom_components/heatpump_optimizer/services.yaml"))["simulate_plan"]["fields"]["wood_price_sek_m3"]["selector"]["number"]["unit_of_measurement"]
print("options unit:",opt,"services.yaml unit:",y); print("MISMATCH=%d"%int(opt!=y))
