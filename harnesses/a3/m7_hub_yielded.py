"""hub_solve_writes hole: C15 reads what a call returns from ``return`` statements only, so a hub a
generator yields -- a ``@contextlib.contextmanager`` handing the config out for an edit -- is no hub at
the ``with`` target, and the write through it reads as no site.

Control: the same helper written with ``return`` and bound by assignment -> counted.
Respelled: ``with self._m7_editing() as cfg: cfg.comfort_weight = 1.0`` where ``_m7_editing`` is a
``@contextlib.contextmanager`` method that yields ``_ctx_of(self)._opt_config``.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

ANCHOR = '        _LOGGER.info("Running heat pump optimization (predictive MPC)")\n'
CLS_ANCHOR = '    """Coordinator for Heat Pump Cost Optimizer."""\n'
RET = '''
    def _m7_editing(self):
        """Planted: hand out the live config."""
        return getattr(self, "_ctx", self)._opt_config

'''
GEN = '''
    @contextlib.contextmanager
    def _m7_editing(self):
        """Planted: hand out the live config for an edit."""
        yield getattr(self, "_ctx", self)._opt_config

'''


def plant(method: str, call: str):
    def apply(root):
        L.edit(root, "coordinator.py", ANCHOR, ANCHOR + call)
        L.edit(root, "coordinator.py", CLS_ANCHOR, CLS_ANCHOR + method)
        L.edit(root, "coordinator.py", "import functools\n", "import contextlib\nimport functools\n")
    return apply


arms = {
    "baseline": None,
    "control_returned": plant(RET, "        cfg = self._m7_editing()\n        cfg.comfort_weight = 1.0\n"),
    "contextmanager_yield": plant(GEN, "        with self._m7_editing() as cfg:\n"
                                       "            cfg.comfort_weight = 1.0\n"),
}
if __name__ == "__main__":
    res = L.run("hub_solve_writes", arms)
    L.verdict(res, "control_returned", ["contextmanager_yield"])
