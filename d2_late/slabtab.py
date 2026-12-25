"""python slabtab.py ROWS.jsonl PART: the direct-slab houses, one line each."""
import json
import sys
print(f"### {sys.argv[2]}: row | hot water missed K*h, coldest at the tap degC | warmest room degC, over the maximum K*h | bill | the price's own parts: hot water, all the rest")
for line in open(sys.argv[1]):
    r = json.loads(line)
    print("  ", r["row"], "|", r["missed"], r.get("tap"), "|", r.get("hot"), r["over"], "|", r["bill"], "|", r["miss"], round(r["price"] - r["miss"], 1))
