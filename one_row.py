"""One re-planned scenario of a kind at 2.9x its solve CPU, every other unchanged: which rows does nothing see."""
import sys
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress
kinds={l:stress.solve_kinds(*b) for l,b in stress.built_plants(stress.sweep_combinations()).items()}
T={l:stress.load_budget_table()[l]["ratio"]*10 for l in kinds}
quiet=[]
for hit in kinds:
    base={l:{"solve_cpu_ms":T[l]} for l in kinds}
    here={l:T[l]*(2.9 if l==hit else 1) for l in kinds}
    times,_,_=stress.judge_kind_time(here,base,kinds,lambda ls:(None,""))
    if not any(stress.solve_cpu_over_verdict(r) for r,_ in times.values()):
        quiet.append((kinds[hit][0],round(times[kinds[hit][0]][0],2),T[hit]/10,hit))
for q in sorted(quiet): print("silent at 2.9x:",*q,sep=" | ")
print(len(quiet),"of",len(kinds))
