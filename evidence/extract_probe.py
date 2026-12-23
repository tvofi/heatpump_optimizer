import sys; sys.path[:0]=["custom_components","tests/hastub"]
from heatpump_optimizer import scenario_offer as so
print("row 32.0 (°F, as returned), metadata °C ->", so._extract_series({"s":[{"start":0,"mean":32.0}]},{"s":(1,{"unit_of_measurement":"°C"})},"s","mean","°C"))
print("row 1.5 (kWh, as returned), metadata Wh ->", so._extract_series({"s":[{"start":0,"change":1.5}]},{"s":(1,{"unit_of_measurement":"Wh"})},"s","change","kWh"))
