import sys, json
sys.path.insert(0, "tools/audit")
import text_ledger as t
p="custom_components/heatpump_optimizer/coordinator.py"
us=t.units_of(p, open(p).read(), "D5")
ids=[l.split("\t")[0] for l in open(sys.argv[1])]
print(len(us), len(ids), set(u[0] for u in us)==set(ids))
json.dump(us, open(sys.argv[2],"w"))
