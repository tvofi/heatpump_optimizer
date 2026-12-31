"""P1: pyranometer slot has no window. usage: r_solar.py [BAD=65535] [UNIT=W/m²]. exit 1 = fault."""
# Run from the repository root with PYTHONPATH=tests/hastub:tests:custom_components (common.py and coordkit.py beside it).
# Exit 1: the fault shows. Control (exit 0): r_solar.py 500
import sys, asyncio; sys.path[:0]=[__file__.rpartition("/")[0] or "."]
from common import *
from datetime import timedelta
from harness import learners_of
import homeassistant.util.dt as dtm
bad = sys.argv[1] if len(sys.argv)>1 else "65535"
unit = sys.argv[2] if len(sys.argv)>2 else "W/m²"
c = make({"sensor.sun":FakeState("0",unit="W/m²")},{"solar_radiation_entity":"sensor.sun"})
import solve_state
c._current_action={"power":2.0}
L = learners_of(c)
start = dtm.now().replace(hour=8,minute=0,second=0,microsecond=0); real=dtm.now
trip=None
async def go():
    global trip
    for i in range(24):
        dtm.now = lambda i=i: start+timedelta(minutes=30*i)
        if i==12: c.hass.states.set("sensor.sun",FakeState(bad,unit=unit))
        await READ(c)
        await L._async_learn_house(L._close_interval())
        if L.vent_cusum.tripped and trip is None: trip=i-11
try: asyncio.run(go())
finally: dtm.now=real
params=c._thermal_params
print(f"bad={bad} {unit}: state.solar_radiation={c._current_state.solar_radiation} solar_gain_kW={c._thermal_model.compute_solar_gain(c._current_state.solar_radiation):.1f} open_window_tripped={L.vent_cusum.tripped} after_bad_samples={trip} aperture={L.solar_aperture['scale']} house_samples={L.house_heat_loss_samples}")
relax = L.vent_cusum.tripped and c._ctx._config.open_window_relax_enabled
print("open_window_relax applies to plan:", relax)
sys.exit(1 if L.vent_cusum.tripped else 0)
