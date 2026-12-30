#!/bin/bash
# one.sh IDS TAG TREE...: solves.py's houses IDS in several trees, side by side; EPS=x scales every price by a random 1 +- x
I=$1 G=$2; shift 2; H=$(cd "$(dirname "$0")" && pwd); P=$H/../out/parts; export OPENBLAS_NUM_THREADS=1
for t in "$@"; do (cd $HOME/w/$t; MODE=hot ONLY=$I timeout 280 python3 $H/solves.py 0 0 > $P/$G"_"$t.0 2>&1) & done; wait 2>/dev/null
python3 - "$P" $G "$@" <<'P'
import json, sys
for t in sys.argv[3:]:
    for x in open(f"{sys.argv[1]}/{sys.argv[2]}_{t}.0"):
        if x[:1] == "{": d = json.loads(x); print(t, d["i"], d.get("err") or " ".join(f"{k} {d[k]:.2f}" for k in ("miss", "breach", "obj", "cost", "cold", "kwh", "cpu")))
P
