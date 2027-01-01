import logging
from types import SimpleNamespace as NS
from harness import FakeHass, FakeState, FakeEntry
from heatpump_optimizer import pump_signals as ps
from heatpump_optimizer.inputs import InputReader
import inspect
H=[]
class L(logging.Handler):
    def emit(self, r): H.append(r.getMessage())
lg=logging.getLogger(ps.__name__); lg.addHandler(L()); lg.setLevel(logging.DEBUG)
cfg={"heat_pump_dhw_booster_entity":"binary_sensor.b","heat_pump_online_entity":"binary_sensor.o"}
def reader(b,o):
    h=FakeHass(); h.states.set("binary_sensor.b",FakeState(b)); h.states.set("binary_sensor.o",FakeState(o))
    return InputReader(h,cfg)
a=ps.read(reader("off","on"))
b=ps.read(reader("on","off"),previous=a)
print("booster started",b.electric_heat.dhw_booster_started,"freeze",b.freeze_reason)
print("debug log:",H)
