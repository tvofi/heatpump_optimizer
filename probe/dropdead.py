"""Take the rows out of a scratch tree's mutation ledger that name no site: dropdead.py <tree>; prints what it removed."""
import importlib.util, json, pathlib, re, sys
root=pathlib.Path(sys.argv[1]); sys.path.insert(0,str(root/"tests"))
import os; os.chdir(root)
import mutation_table as mt
b=mt.load_budgets(); sites=mt.inventory()
dead=[re.match(r"(.*?): disposition names no site",p).group(1) for p in mt.completeness_problems(b,sites) if "names no site" in p]
n=0
for m in mt.LEDGER_MAPS:
    for k in list(b.get(m,{})):
        if k in dead: del b[m][k]; n+=1
mt.write_budgets(b); print("dead",len(dead),"removed",n)
