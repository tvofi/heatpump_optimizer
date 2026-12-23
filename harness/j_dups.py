"""Judge: D6-s6-06 under the perturbation of #4445 (TWO_ZONE_FIELDS gains the two floor heat losses).
Run from a tree root with PYTHONPATH=tests/hastub:tests:custom_components"""
import runpy
from heatpump_optimizer import thermal_model as T
F = T.TWO_ZONE_FIELDS
T.TWO_ZONE_FIELDS = type(F)([*F, "upper_floor_heat_loss", "lower_floor_heat_loss"])
runpy.run_path("dev/audit/rounds/round12/D6/s6/conditions.py", run_name="__main__")
