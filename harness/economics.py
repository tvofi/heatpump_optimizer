"""economics.py; cwd = tree (head). tests/stress.py "cheaper than holding the setpoint": the old comparison (raw cost) and the new one (stored heat credited at the last price), both starts of the reference."""
import ast, sys; sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
src = open('tests/stress.py').read(); t = ast.parse(src); m = {'__name__': 'stress_part', '__file__': 'tests/stress.py'}
body = [n for n in t.body if not isinstance(n, ast.If)]; exec(compile(ast.Module(body, []), 'tests/stress.py', 'exec'), m)
import numpy as np
main = [n for n in t.body if isinstance(n, ast.If)][-1]
for n in main.body:
    if isinstance(n, ast.FunctionDef) and n.name == 'case' and 'case' not in m: exec(compile(ast.Module([n], []), 's', 'exec'), m)
W, DT = m['WeatherSeries'], m['DT']
for season in ('winter', 'winter_extreme', 'shoulder'):
    run = m['case'](season=season, two_zone=False, dhw=False); r, o = run['result'], run['optimizer']; w = W(outdoor_temps=run['outdoor'], wind_speeds=run['wind'], precipitation=run['rain'], solar_radiation=run['solar'])
    for name, k in (('settled start (old)', {}), ('same start (new)', {'start': run['initial']})):
        p, e = o._compute_baseline_power(w, run['initial'], DT, **k); b = float(np.sum(run['prices'] * np.asarray(p) * DT)); q = o.model.params
        c = ((r.slab_temp_trajectory[-1] - e.slab_temperature) * q.slab_thermal_mass + (r.room_temp_trajectory[-1] - e.room_temperature) * q.room_thermal_mass) / o.model.compute_cop(float(run['outdoor'][-1])) * float(run['prices'][-1])
        print(season, name, f'plan {r.predicted_cost:.2f} reference {b:.2f} credit {c:+.2f} | raw passes {r.predicted_cost < b} | net passes {r.predicted_cost - c < b}', flush=True)
