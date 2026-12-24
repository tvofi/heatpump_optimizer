"""The finder's findings2.py with the coordinator's interval as the design has it while an experiment runs."""
import runpy, sys
from datetime import timedelta
sys.path[:0] = ["tests/hastub", "custom_components", "tests"]
from heatpump_optimizer import coordinator as co, sysid
init = co.HeatPumpOptimizerCoordinator.__init__
def during(self, *a, **k):
    init(self, *a, **k)
    self.update_interval = timedelta(minutes=sysid.experiment_interval(self._config.optimization_interval, sysid.PHASE_STEP))
co.HeatPumpOptimizerCoordinator.__init__ = during
sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")
