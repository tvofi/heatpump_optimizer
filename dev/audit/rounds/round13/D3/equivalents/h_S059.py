import logging,sys
logging.basicConfig(level=logging.INFO,stream=sys.stdout,format="%(levelname)s %(message)s")
from harness import FakeHass,FakeEntry
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
from custom_components.heatpump_optimizer.optimizer import SolveLimits
logging.getLogger().handlers[0].addFilter(lambda r:"reports mode" in r.getMessage())
k=C(FakeHass(),FakeEntry(data={"tibber_token":"x"}))
k._note_blocked_channels(SolveLimits(space_blocked=True)); print("done")
