#!/usr/bin/env bash
# run_all.sh <head tree> <main tree> <out dir>: every variant on the six, the controls and the binding plants, four at a time.
set -u; H=$1; M=$2; O=$3; P=$(cd "$(dirname "$0")" && pwd)/start_trim.py; mkdir -p "$O"
S='light_new/shoulder summer/1z/dhw summer/2z/dhw summer/2z/dhw/pin-off summer_negative/1z/dhw summer_negative/2z/dhw winter/1z/dhw winter/1z/space'
python3 "$P" "$M" main $S bind > "$O/main.jsonl" 2> "$O/main.err" &
for v in head trim:0 trim:1 trim:5 drop leak:0.5 leak:1 free-half free latch latch-all; do
  printf '%s\0' "$v"
done | xargs -0 -P 3 -I{} sh -c 'python3 "$1" "$2" "$3" $4 bind > "$5/$3.jsonl" 2> "$5/$3.err"; :' _ "$P" "$H" {} "$S" "$O"
wait
