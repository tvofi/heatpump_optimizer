#!/bin/bash
# matrix.sh <out.jsonl> <cells file: tree<TAB>json>: four cells at a time, one BLAS thread each
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 H=$(cd "$(dirname "$0")" && pwd) TREES=${TREES:?}
one() { t=${1%%$'\t'*}; j=${1#*$'\t'}; cd "$TREES/$t" && r=$(python3 "$H/combi_loop.py" "$j" 2>&1 | tail -1); printf '{"tree":"%s","r":%s}\n' "$t" "$([ "${r:0:1}" = "{" ] && echo "$r" || python3 -c 'import json,sys;print(json.dumps(sys.argv[1]))' "$j $r")"; }
export -f one
tr '\n' '\0' < "$2" | xargs -0 -P4 -I{} bash -c 'one "$1"' _ {} >> "$1"
