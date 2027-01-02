"""Write commit A's tree into the work tree: the final tree without the objective's own walk. usage: split.py FINAL BASE"""
import subprocess,sys,re
F,B=sys.argv[1:]; sh=lambda *a: subprocess.run(a,capture_output=True,text=True,check=True).stdout
show=lambda r,p: sh('git','show',f'{r}:{p}')
C='custom_components/heatpump_optimizer/'
o=show(B,C+'optimizer.py')
def r(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:80]); return s.replace(a,b)
o=r(o,'from .dhw_planner import DhwPlanner, hot_water_breach_cost, hot_water_gaps\n','from .dhw_planner import DhwPlanner\n')
o=r(o,'from .dhw_charges import ChargeRuns, padded','from .dhw_charges import ChargeRuns, hot_water_breach_cost, hot_water_gaps, padded')
o=r(o,'    return model.marginal_cop(outdoor_temp, "buffer", state.buffer_tank_temperature if valved else None, humidity)\n','    return float(model.marginal_cop(outdoor_temp, "buffer", state.buffer_tank_temperature if valved else None, humidity))\n')
open(C+'optimizer.py','w').write(o)
t=show(F,C+'thermal_model.py'); a=t.index('def dhw_charges_kw('); b=t.index('def _top_charge_share('); open(C+'thermal_model.py','w').write(t[:a]+t[b:])
m=show(F,'tests/features_model.py'); base=show(B,'tests/features_model.py')
a=m.index('# #5115: the buffer the objective scores'); b=m.index('\nsys.exit(R.close("FEATURE CHECKS (MODEL SEAM)"))'); m=m[:a].rstrip('\n')+'\n'+m[b:]
m=re.sub(r', ThermalState\(dhw_temperature=(?:45\.0|50\.0|start)\), None, 0\.25','',m)
fa=m.index("    # The objective's share below is the charge on the plan's own tank"); fb=m.index('    # Set-point separation (N2-N4)')
ba=base.index('    # F3: _with_dhw_power uses tank minimum'); bb=base.index('    # Set-point separation (N2-N4)')
m=m[:fa]+base[ba:bb]+m[fb:]; open('tests/features_model.py','w').write(m)
g=show(F,'tests/guard_pins.py').replace(', tm.ThermalState(dhw_temperature=50.0), None, 0.25)',')')
a=g.index('    weather = tm.WeatherSeries(outdoor_temps=np.full(4, -5.0))\n    plan, space'); b=g.index('    near = tm.ThermalState(dhw_temperature=54.9'); g=g[:a]+g[b:]
i=g.index('\n        and abs(float(tm.dhw_charges_kw('); j=g.index('\n',i+1); g=g[:i]+')'+g[j:]
open('tests/guard_pins.py','w').write(g)
