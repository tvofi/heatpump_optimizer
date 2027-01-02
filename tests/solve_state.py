"""Test-only setters for what a solve leaves: production's names are read-only views of ``HubWriteBuffer`` and ``FuseWatch``.

Importing this module puts the setters on the coordinator. ``PRODUCTION`` keeps the views as shipped.
"""
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _Coord
from heatpump_optimizer.fuse_advisor import FuseWatch

FIELDS = {"_optimization_result": "result", "_last_optimization": "solved_at", "_solve_failures": "failures",
          "_next_optimization": "next_at", "_current_action": "action"}
FUSE = {"_fuse_advisor": "verdict", "_fuse_advisor_due": "due"}
PRODUCTION = {name: vars(_Coord)[name] for name in (*FIELDS, "_fuse_advisor")}


def _fuse_of(coord):
    """The coordinator's ``FuseWatch``, made here for one built without ``__init__``."""
    return coord.__dict__.setdefault("_fuse", FuseWatch())


for _name, _field in FIELDS.items():
    setattr(_Coord, _name, PRODUCTION[_name].setter(lambda self, value, f=_field: setattr(self._pipeline.hub, f, value)))
for _name, _field in FUSE.items():
    setattr(_Coord, _name, property(lambda self, f=_field: getattr(_fuse_of(self), f),
                                    lambda self, value, f=_field: setattr(_fuse_of(self), f, value)))
