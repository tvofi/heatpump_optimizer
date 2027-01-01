"""Every row of one feature re-planned at 2x its solve CPU, the rest unchanged: does judge_kind_time name any kind."""
import sys
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress
combos=stress.sweep_combinations()
kinds={l:stress.solve_kinds(*b) for l,b in stress.built_plants(combos).items()}
table=stress.load_budget_table()
T={l:table[l]["ratio"]*10 for l in kinds}
base={l:{"solve_cpu_ms":T[l]} for l in kinds}
fam={}
for l in kinds:
    for t in l.split("/"): fam.setdefault("label:"+t,set()).add(l)
by={c["label"]:c for c in combos}
for l in kinds:
    for k,v in by[l].items():
        if k!="label" and isinstance(v,(str,int,float,bool)): fam.setdefault(f"{k}={v}",set()).add(l)
for factor in (2.0,2.9):
  for name,rows in sorted(fam.items()):
    if len(rows)<2: continue
    here={l:T[l]*(factor if l in rows else 1) for l in kinds}
    times,_,_=stress.judge_kind_time(here,base,kinds,lambda ls:(None,""))
    hot=[k for k,(r,_) in times.items() if stress.solve_cpu_over_verdict(r)]
    if not hot:
        top=max(times.items(),key=lambda x:x[1][0])
        print(factor,"SILENT",name,len(rows),"rows; highest",top[0],round(top[1][0],3))
