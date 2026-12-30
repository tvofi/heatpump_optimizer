H=$(cd "$(dirname "$0")" && pwd)
while [ ! -e $HOME/done-queue2 ]; do sleep 5; done
T=$(python3 - "$H/../../speed/out/parts" <<'P'
import glob, json, sys
ids = sorted({d["i"] for f in glob.glob(sys.argv[1] + "/hot_pprev.??") for d in map(json.loads, open(f)) if ", tank," in d.get("house", "")})
for k in range(4): print(",".join(map(str, ids[k::4])))
P
)
{ k=0; for x in $T; do echo "hot v1135 t$k MODE=hot ONLY=$x python3 $H/solves.py 0 0"; k=$((k+1)); done
  for i in $(seq 0 19); do echo "served head $(printf %02d $i) X=1 python3 $H/served.py $((i*10)) $((i*10+10))"; done; } | bash $H/jobs.sh
touch $HOME/done-queue3
