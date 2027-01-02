"""Run in a tree: PYTHONPATH=tests/hastub:custom_components python3 f1_step.py
The step a one-zone house is given in its own weather, by its own wind sensitivity. At a fixed size the sensitivity is not read."""
from heatpump_optimizer import sysid as S
from heatpump_optimizer.const import EMITTER_RADIATORS
from heatpump_optimizer.thermal_model import ThermalParameters as P
for w, sky in ((0.0, (8.0, 0.0)), (0.03, (8.0, 0.0)), (0.1, (8.0, 0.0)), (0.1, (10.0, 2.0))):
    p = P(lower_floor_emitter=EMITTER_RADIATORS, wind_sensitivity=w)
    got = S.SystemIdentification()._size_step_power(5.0, 3.0, 21.0, 0.0, S.HousePlant.of_params(p, sky))
    print(f"wind_sensitivity {w} in {sky}: sized {got if got is None else round(got, 3)} kW")
