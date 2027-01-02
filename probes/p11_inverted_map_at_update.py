"""P11: a stored COP map typed upside down (every outdoor column rises with the supply), at the update.
What prices the plan, whether the learned scale survives, and what the log says. Real coordinator, real parameters, real scale key."""
import io
import logging
import homeassistant.util.dt  # noqa: F401
import profiles
from harness import FakeEntry, FakeHass
import heatpump_optimizer as pkg
from heatpump_optimizer import cop_law
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

log = io.StringIO()
logger = logging.getLogger("heatpump_optimizer")
logger.addHandler(logging.StreamHandler(log))
logger.setLevel(logging.DEBUG)
name = pkg.__file__.split("/")[-4]
MAP = "-7 2 7\n35 1.9 2.3 2.7\n45 2.3 2.9 3.5\n55 2.9 3.7 4.4"  # the rows of 55 and 35 exchanged
coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data=profiles.house(heat_pump_cop_map=MAP, cop_learning_enabled=True)))
p = coord._thermal_params
print(name, "map in force:", None if p.cop_map is None else p.cop_map.fingerprint)
print(name, "COP at -7, 2, 7 C, flow 35 and 55:", [[round(float(coord._thermal_model.compute_cop(o, flow_temp=f)), 2) for o in (-7.0, 2.0, 7.0)] for f in (35.0, 55.0)])
stored = {"cop_law_anchor": "f" * 12, "cop_scale": 1.25, "cop_samples": 400}
canon = cop_law.CopMap((-7.0, 2.0, 7.0), (35.0, 45.0, 55.0), ((1.9, 2.3, 2.7), (2.3, 2.9, 3.5), (2.9, 3.7, 4.4))).fingerprint
stored["cop_law_anchor"] = canon
print(name, "the older release stored its scale under", canon, "-> read from key", cop_law.scale_key(stored, p.cop_map, "cop_scale"))
print(name, "log:", [line for line in log.getvalue().splitlines() if "map" in line.lower() or "cop" in line.lower()])
