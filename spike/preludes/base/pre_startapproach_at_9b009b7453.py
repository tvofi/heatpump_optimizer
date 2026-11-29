from harness import FakeEntry, FakeHass
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from homeassistant.util import dt as dt_util
_T2_DATA = {"tibber_token": "x", "weather_entity": "weather.home"}
def _t2_coord(**config):
    """A live coordinator over the fake bus, with config overrides applied."""
    return HeatPumpOptimizerCoordinator(
        FakeHass(), FakeEntry(data=dict(_T2_DATA, **config))
    )
