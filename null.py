import sys,os,json,hashlib
root=sys.argv[1]
for p in ('custom_components','tests/hastub','tests'): sys.path.insert(0,os.path.join(root,p))
os.chdir(root); import numpy as np, stress
for c in stress.sweep_combinations():
    c=dict(c); L=c.pop('label')
    if L not in sys.argv[2:]: continue
    w=stress.build_case(**c); r=w['result']
    print(L,'start_price',w['config'].start_price,w['solver_evals'],repr(float(r.objective_value)),hashlib.sha1(np.array(list(r.power_schedule)+list(r.dhw_power_schedule or [])).tobytes()).hexdigest()[:12])
