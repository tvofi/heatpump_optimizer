"""features_inputs to its end: the stand-in at _ep_row gets the batch's three names, in memory only."""
import sys; sys.path[:0]=['tests/hastub','tests','custom_components']
p='tests/features_inputs.py'; s=open(p).read()
a='dhw_setpoint=48.0, dhw_tank_setpoint=48.0, dhw_max_temp=60.0, dhw_cycle_temp=None, min_electrical_power=1.0,'
assert s.count(a)==1
import os; f=os.path.abspath(p); sys.argv=[f]
exec(compile(s.replace(a,a+' combi_heat_stop_c=None, one_store=False, combi_read_lower_probe=True,'),f,'exec'),{'__name__':'__main__','__file__':f})
