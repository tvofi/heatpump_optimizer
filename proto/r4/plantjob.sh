#!/bin/bash
# plantjob.sh OUT EVERY TREE JOBS...
H=$(cd "$(dirname "$0")" && pwd); o=$1; e=$2; t=$3; shift 3
HERE=$H D12_ROWS=$H/combi.json EVERY=$e PYTHONPATH=$H/t/$t/tests/hastub PYTHONDONTWRITEBYTECODE=1 python3 -W ignore $H/layered.py $H/t/$t x all 1 x "$*" 2> >(tee -a $H/$o.err >&2) | sed "s/^{/{\"tree\": \"$t\", /" | tee -a $H/$o.jsonl
