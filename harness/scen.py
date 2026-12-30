"""scen.py: the scenarios of tests/stress.py named in the brief, cwd = tree: objective, cost, evaluations, breach, digest."""
import sys, os, json, time
sys.path[:0] = ['custom_components', 'tests/hastub', 'tests']
import numpy as np, stress as S
part = int(os.environ.get("K", 0)); of = int(os.environ.get("N", 1)); ALL = os.environ.get("ALL"); j = 0
WANT = tuple(os.environ['WANT'].split(',')) if os.environ.get('WANT') else ('winter/cycle', 'winter/pv+cycle', 'winter_extreme/2z/dhw', 'winter/tariff', 'winter/tariff+pv', 'shoulder/1z/space')
for c in S.sweep_combinations():
    c = dict(c); l = c.pop('label')
    if not ALL and l not in WANT: continue
    j += 1
    if j % of != part: continue
    t = time.process_time(); r = S.build_case(**c); x = r['result']
    f = lambda v: [round(float(q), 4) for q in (v if v is not None else [])]
    print(json.dumps(dict(l=l, obj=float(x.objective_value), cost=float(x.predicted_cost), breach=float(x.dhw_breach_cost or 0), evals=str(r['solver_evals']), status=x.status, cpu=round(time.process_time()-t, 1),
        p=f(x.power_schedule), d=f(x.dhw_power_schedule), room=f(x.room_temp_trajectory), tank=f(x.dhw_temp_trajectory))), flush=True)
