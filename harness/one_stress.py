"""one_stress.py <tree>: the named sweep combinations of tests/stress.py, three times each; ratio = solve CPU ms / calibration unit, as the sweep takes it"""
import sys,os,json,copy
T=sys.argv[1]; os.chdir(T); sys.path.insert(0,T+'/tests'); sys.argv=['stress.py']
import stress as S
B=json.load(open('tests/stress_budgets.json'))
cal=[v for v in vars(S).values() if isinstance(v,type) and hasattr(v,'unit_ms') and hasattr(v,"spread")][0](7)
C={c['label']:c for c in S.sweep_combinations()}
want=[l for l in ('winter/1z/space/valve-hybrid','winter/1z/space','winter/2z/dhw') if l in C]
print(len(C),'combinations; not in the budget table:',sorted(set(C)-set(B)),'; in the table only:',sorted(set(B)-set(C))[:5])
for _ in range(3): cal.sample()
for l in want:
    r=[]
    for _ in range(3):
        cal.sample(); a={k:v for k,v in copy.deepcopy(C[l]).items() if k!='label'}; run=S.build_case(**a); r.append(run['solve_cpu_ms']/cal.unit_ms)
    print(l,'recorded',B[l]['ratio'],'measured',[round(x,1) for x in r],'evals',run['solver_evals'],'fails over',round(B[l]['ratio']*S.SCENARIO_BUDGET_FACTOR,1))
