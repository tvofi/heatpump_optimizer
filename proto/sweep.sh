#!/usr/bin/env bash
# sweep.sh <head tree> <main tree> <out dir>: main, head and latch-all over the whole stress sweep, in shards, four at a time.
set -u; H=$1; M=$2; O=$3; P=$(cd "$(dirname "$0")" && pwd)/start_trim.py; mkdir -p "$O"
for i in 0 1 2; do for v in main head latch-all; do t=$H; [ $v = main ] && t=$M; printf '%s\0' "$t" "$v" "$i"; done; done |
  xargs -0 -n 3 -P 4 sh -c 'python3 "$1" "$3" "$4" "sweep:$5" > "$2/$4.$5.part" 2> "$2/$4.$5.err"; :' _ "$P" "$O"
for v in main head latch-all; do cat "$O/$v".?.part > "$O/$v.jsonl"; done
