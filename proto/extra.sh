# Round 4, after part1.sh, same <dir>: the review's four rows with the curve range from 0, both starts and valves, four solves a side.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PART1=1 O=$1
SIDES=$(for v in 1 2 3 4; do echo -n today@$v,part1@$v,; done | sed 's/,$//')
python3 - $O <<'P'
import sys, json
O = sys.argv[1]; R = [f"{k} {n}" for k, n, w in json.load(open(O + "/rows.json")) if isinstance(w, dict)]
four = [r for r in R if any(r == x or r.startswith(x + " ") for x in ("install 657", "install 535", "install 45", "matrix row 35"))]
json.dump([[r, t, f] for r in four for t in (50.0, 65.0) for f in (False, True)], open(O + "/f.json", "w"))
P
for k in 0 1 2 3; do DMIN=0 python3 proto/loop.py $O/rows.json $k/4 $O/f$k $SIDES 50,65 1 $O/f.json & done; wait
