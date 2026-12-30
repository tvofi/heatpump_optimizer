"""head tree: the overcharge with dhw_cycle_temp held to the store's and pump's limits, as dhw_tank_setpoint already is"""
import sys
sys.argv=['limit.py',sys.argv[1],'none']; src=open(__file__.replace('ablate.py','limit.py')).read().split("if what=='cap'")[0]; exec(src)
old=tm.ThermalParameters.dhw_cycle_temp.fget
def new(self):
    t=old(self)
    return t if t is None or not self.one_store else min(t,*(c for c in(self.buffer_max_temp,self.pump_max_outlet_c) if c is not None))
for label in('as shipped','cycle held to the limits'):
    if label!='as shipped': tm.ThermalParameters.dhw_cycle_temp=property(new)
    print(label)
    for m in(50.,55.,70.): go(f'combi, cycle due, max {m:.0f}',{**C,'buffer_max_temperature':m},0.,336.)
    go('separate, cycle due, max 55',dict(dhw_tank_volume=200.,buffer_tank_volume=300.,buffer_max_temperature=55.),0.,336.)
