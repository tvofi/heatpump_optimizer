"""One scenario at a time does 1.7x the work on an unchanged plan: the count channels pass it; which kinds does time refuse, and can an allowance help."""
import sys
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress
combos=stress.sweep_combinations(); table=stress.load_budget_table()
kinds={l:stress.solve_kinds(*b) for l,b in stress.built_plants(combos).items()}
T={l:table[l]["ratio"]*10 for l in kinds}; base={l:{"solve_cpu_ms":T[l]} for l in kinds}
size={}
for l,ks in kinds.items():
    for k in ks: size.setdefault(k,[]).append(l)
print("work factor",stress.SCENARIO_WORK_FACTOR,"kernel",stress.SCENARIO_KERNEL_FACTOR,"time",round(stress.SWEEP_SOLVE_CPU_FACTOR,3))
print({k:len(v) for k,v in size.items()}); red=0
for hit in kinds:
    here={l:T[l]*(1.7 if l==hit else 1) for l in kinds}
    times,_,_=stress.judge_kind_time(here,base,kinds,lambda ls:(None,""))
    hot=[f"{k} {r:.2f}" for k,(r,_) in times.items() if stress.solve_cpu_over_verdict(r)]
    if hot: red+=1; print("refused:",hit,hot)
print(red,"of",len(kinds),"scenarios; rows with an allowance:",[l for l,r in table.items() if isinstance(r,dict) and "simulate_allowance" in r])
