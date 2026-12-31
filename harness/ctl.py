import os, sys
from heatpump_optimizer import store, freq_control
import heatpump_optimizer.coordinator
class _R:
    def section(self, t): pass
R = _R()
R.section("nothing")
x = 1
R.section("only a script name")
x = {"a": [1, 2]}; x["b"] = 3
R.section("changed and put back")
k = freq_control.FREQ_WATCHDOG_TICKS; freq_control.FREQ_WATCHDOG_TICKS = 4
freq_control.FREQ_WATCHDOG_TICKS = k
R.section("reads only")
y = freq_control.FREQ_WATCHDOG_TICKS + len(store._READS)
R.section("PLANT constant")
freq_control.FREQ_WATCHDOG_TICKS = 4
R.section("PLANT environment")
os.environ["HPO_X"] = "1"
R.section("PLANT table entry")
store._READS["zz"] = 1
R.section("nothing again")
x = 2
