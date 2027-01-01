"""A kind of house whose dear scenario was re-planned 2.9x dearer while its summer one kept its plan."""
import sys
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress
kinds={l:stress.solve_kinds(*b) for l,b in stress.built_plants(stress.sweep_combinations()).items()}
table=stress.load_budget_table()
for kind in sorted({k[0] for k in kinds.values()}):
    mine=sorted((l for l,k in kinds.items() if k[0]==kind),key=lambda l:table[l]["ratio"])
    if len(mine)<2: continue
    hit=mine[1:]
    row=dict(evals=100,simulate=1000,objective=10.0,kernel_ms=100.0)
    cost=lambda l:table[l]["ratio"]*10
    base={l:dict(row,solve_cpu_ms=cost(l)) for l in kinds}
    here={l:dict(row,objective=10.0*(1.0001 if l in hit else 1),solve_cpu_ms=cost(l)*(2.9 if l in hit else 1)) for l in kinds}
    g=lambda k:{l:r[k] for l,r in here.items()}
    d=stress.work_drift_compare(g("evals"),g("simulate"),g("objective"),g("kernel_ms"),base)
    r=stress.solve_cpu_ratios(g("solve_cpu_ms"),g("evals"),g("simulate"),base,d.covered)
    s,_=stress.judge_solve_cpu(r,lambda ls:(None,""))
    times,un,_=stress.judge_kind_time(g("solve_cpu_ms"),base,kinds,lambda ls:(None,""))
    KI=[k for k,(q,_) in times.items() if stress.solve_cpu_over_verdict(q)]
    print(f"{kind}: kept {mine[0]}, {len(hit)} re-planned at 2.9x; whole kind {sum(here[l]['solve_cpu_ms'] for l in mine)/sum(cost(l) for l in mine):.2f}x CPU; fired: {KI+[x.split(':')[0] for x in s]}; not judged: {un}")
