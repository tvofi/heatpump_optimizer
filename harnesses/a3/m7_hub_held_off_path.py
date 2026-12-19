"""hub_solve_writes hole: the role engine types an object only when it is the coordinator, a coordinator
attribute path or a local alias of one. A package object constructed inside the solve has no role, so
neither its methods are callees nor its attributes followed; a hub put in a container loses its role.
A write through any of them reads as no site.

Control: ``self._m7_bumper.apply(ctx._opt_config)``, a collaborator the coordinator holds
(``self._m7_bumper = _M7Bumper()`` in ``__init__``), handed the hub per call -> counted.
Respelled, same class, same write: ``_M7Bumper().apply(ctx._opt_config)`` (constructed in place),
``_M7Holder(ctx._opt_config).apply()`` (the constructor stores the hub on ``self.cfg``, the method writes
``self.cfg.comfort_weight``), and the hub put in a list that a loop walks.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

ANCHOR = '        _LOGGER.info("Running heat pump optimization (predictive MPC)")\n'
HELPERS = '''
class _M7Bumper:
    """Planted: a stateless collaborator handed the hub per call."""

    def apply(self, cfg):
        cfg.comfort_weight = 1.0


class _M7Holder:
    """Planted: a collaborator holding the hub it was built with."""

    def __init__(self, cfg):
        self.cfg = cfg

    def apply(self):
        self.cfg.comfort_weight = 1.0
'''


INIT = "        self._thermal_model = ThermalModel(thermal_params)\n"


def plant(call: str, held: bool = False):
    def apply(root):
        L.edit(root, "coordinator.py", ANCHOR, ANCHOR + call)
        L.append(root, "coordinator.py", HELPERS)
        if held:
            L.edit(root, "coordinator.py", INIT, INIT + "        self._m7_bumper = _M7Bumper()\n")
    return apply


arms = {
    "baseline": None,
    "control_coordinator_held": plant("        self._m7_bumper.apply(ctx._opt_config)\n", held=True),
    "constructed_in_place": plant("        _M7Bumper().apply(ctx._opt_config)\n"),
    "held_by_local_collaborator": plant("        _M7Holder(ctx._opt_config).apply()\n"),
    "element_of_a_list": plant("        hubs = [ctx._opt_config]\n        for cfg in hubs:\n"
                               "            cfg.comfort_weight = 1.0\n"),
}
if __name__ == "__main__":
    res = L.run("hub_solve_writes", arms)
    L.verdict(res, "control_coordinator_held", ["constructed_in_place", "held_by_local_collaborator", "element_of_a_list"])
