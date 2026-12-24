"""Test-only setters for what a solve leaves: production's names are read-only views of ``HubWriteBuffer``."""
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _Coord

FIELDS = {"_optimization_result": "result", "_last_optimization": "solved_at", "_solve_failures": "failures",
          "_next_optimization": "next_at", "_current_action": "action"}
FUSE = {"_fuse_advisor": "verdict", "_fuse_advisor_at": "at"}
PRODUCTION = {name: vars(_Coord)[name] for name in (*FIELDS, *FUSE)}

for _name, _field in FIELDS.items():
    setattr(_Coord, _name, PRODUCTION[_name].setter(lambda self, value, f=_field: setattr(self._pipeline.hub, f, value)))
for _name, _field in FUSE.items():
    setattr(_Coord, _name, PRODUCTION[_name].setter(lambda self, value, f=_field: setattr(self._fuse, f, value)))
