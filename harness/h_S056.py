import logging,sys
logging.basicConfig(level=logging.DEBUG,stream=sys.stdout,format="%(levelname)s %(message)s")
from harness import FakeState
from custom_components.heatpump_optimizer import coordinator as c
logging.getLogger().handlers[0].addFilter(lambda r:"Unknown" in r.getMessage())
print(c._forecast_in_model_units(FakeState("sunny",attributes={"wind_speed_unit":"Beaufort","temperature_unit":"°C"}),[{"temperature":1.0,"wind_speed":4}]))
