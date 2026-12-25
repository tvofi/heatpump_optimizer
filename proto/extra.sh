# Round 4, after part1.sh, same <dir>: the review's four rows with the range from 0 (all starts and valves), and the tank line that ends a stop at once.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PART1=1 O=$1
play() { for k in 0 1 2 3; do python3 proto/loop.py $O/rows.json $k/4 $O/$1$k $2 $3 $4 $5 & done; wait; }
SIDES=$(for v in 1 2 3 4; do echo -n today@$v,part1@$v,; done | sed 's/,$//')
python3 - $O <<'P'
import sys, json
O = sys.argv[1]; R = [f"{k} {n}" for k, n, w in json.load(open(O + "/rows.json")) if isinstance(w, dict)]
four = [r for r in R if any(r == x or r.startswith(x + " ") for x in ("install 657", "install 535", "install 45", "matrix row 35"))]; print(four)
json.dump([[r, t, f] for r in four for t in (50.0, 65.0) for f in (False, True)], open(O + "/f.json", "w"))
P
DMIN=0 play f $SIDES 50,65 1 $O/f.json
python3 - $O <<'P'
import sys, json, glob
O = sys.argv[1]; hit = [[d["row"], d["tank"], d["four"]] for p in sorted(glob.glob(O + "/a[0-3]")) for d in map(json.loads, open(p)) if d["rule"] == "part1" and d.get("still", 0) > 0 and d["kept"] > 60]
json.dump(hit, open(O + "/n.json", "w")); print("cases with a stop and a tank over 60:", len(hit))
P
TANKNOW=1 ALTERNATE=1 play n today,part1 50,65 1 $O/n.json
