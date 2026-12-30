#!/bin/bash
cd <home>/run; J=<home>/ev/d12_no_worse; export PYTHONDONTWRITEBYTECODE=1
N=3
solve() { for k in 0 1 2; do python3 $J/solve.py run <home>/run/$1 rows.json <home>/run/out/$1.$k.jsonl $k/$N > log.$1.$k 2>&1 & done; wait; echo "$1 solved $(cat out/$1.*.jsonl | wc -l) lines at ${SECONDS}s"; }
pair() {  # NAME MAIN HEAD
  P=pair-$1; rm -rf $P; mkdir -p $P/out
  for k in 0 1 2; do for x in jsonl jsonl.calls; do cp out/$2.$k.$x $P/main.$k.$x; cp out/$3.$k.$x $P/head.$k.$x; done; done
  python3 $J/solve.py play <home>/run/$2 "<home>/run/$P/main.*.jsonl.calls" "<home>/run/$P/[mh]*.jsonl" <home>/run/$P/on-main.jsonl > log.play.$1.main 2>&1 &
  python3 $J/solve.py play <home>/run/$3 "<home>/run/$P/head.*.jsonl.calls" "<home>/run/$P/[mh]*.jsonl" <home>/run/$P/on-head.jsonl > log.play.$1.head 2>&1 &
  wait
  python3 $J/compare.py $P $P/out rows.json 0/1 > $P/out/compare.txt 2>&1; echo "pair $1 compare rc $? at ${SECONDS}s"
}
solve now; solve without
python3 equal.py now without equal-without.json
pair without without now
echo PART3 ; touch <home>/done-part3
solve old
python3 equal.py now old equal-old.json
pair old old now
echo ALL
