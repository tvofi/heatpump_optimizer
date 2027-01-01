"""What the per-kind check says of a kind whose every scenario was re-planned while its solve got 2.9x dearer."""
import sys
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress
kinds={l:stress.solve_kinds(*b) for l,b in stress.built_plants(stress.sweep_combinations()).items()}
hit=[l for l,k in kinds.items() if k[0]==sys.argv[1]]
row=dict(evals=100,simulate=1000,objective=10.0,kernel_ms=100.0,solve_cpu_ms=1000.0)
base={l:dict(row) for l in kinds}
here={l:dict(row,objective=10.0*(1.0001 if l in hit else 1),solve_cpu_ms=1000.0*(2.9 if l in hit else 1)) for l in kinds}
g=lambda k:{l:r[k] for l,r in here.items()}
d=stress.work_drift_compare(g("evals"),g("simulate"),g("objective"),g("kernel_ms"),base)
r=stress.solve_cpu_ratios(g("solve_cpu_ms"),g("evals"),g("simulate"),base,d.covered)
k,s,rat,_=stress.judge_solve_cpu(r,kinds,lambda ls:(None,""))
k2,un,_=stress.judge_replanned_kinds(g("solve_cpu_ms"),base,kinds,rat,lambda ls:(None,""))
print("whole-CPU judge fires",[x.split(":")[0] for x in k2],"not judged",un)
print("struck",len(hit),"covered",len(d.covered),"of",len(kinds),"floors",stress.coverage_floors(stress.load_budget_table(),21,len(kinds)))
print("slow kinds",k,"slow scenarios",s,"| kind printed:",sys.argv[1] in stress.kind_medians(rat,kinds))
