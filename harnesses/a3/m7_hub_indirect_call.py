"""hub_solve_writes hole: a hub handed to a package function through any invocation other than a direct
call of a resolved top-level package function loses its role, so the write inside reads as no site.

Control: ``_m7_bump(ctx._opt_config)`` (direct call) in async_run_optimization -> counted.
Respelled, same write, same function: through ``hass.async_add_executor_job`` (Home Assistant's own way to
run blocking work), ``functools.partial``, and a nested ``def`` of the method.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

ANCHOR = '        _LOGGER.info("Running heat pump optimization (predictive MPC)")\n'
HELPER = '''
def _m7_bump(cfg):
    """Planted: an in-place write into the hub it is handed."""
    cfg.comfort_weight = 1.0
'''


def plant(call: str, helper: bool = True):
    def apply(root):
        L.edit(root, "coordinator.py", ANCHOR, ANCHOR + call)
        if helper:
            L.append(root, "coordinator.py", HELPER)
    return apply


arms = {
    "baseline": None,
    "control_direct_call": plant("        _m7_bump(ctx._opt_config)\n"),
    "executor_job": plant("        await self.hass.async_add_executor_job(_m7_bump, ctx._opt_config)\n"),
    "functools_partial": plant("        functools.partial(_m7_bump, ctx._opt_config)()\n"),
    "nested_def": plant("        def _bump(cfg):\n            cfg.comfort_weight = 1.0\n\n"
                        "        _bump(ctx._opt_config)\n", helper=False),
}
if __name__ == "__main__":
    res = L.run("hub_solve_writes", arms)
    L.verdict(res, "control_direct_call", ["executor_job", "functools_partial", "nested_def"])
