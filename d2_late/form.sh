#!/bin/bash
# bash d2_late/form.sh PART [PYTHON], PART one of rows-0 rows-1 unit twice valve. head: the head; twice: the head with its last price step solved twice; main: v11.2.0.
set -uo pipefail
J=$(cd "$(dirname "$0")" && pwd); PY=${2:-python3}; W=$(mktemp -d); O="$J/out"; mkdir -p "$O"; RC=0; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
tree() { git worktree add -q --detach "$W/$1" "$2" || exit 1; }
tree head a8e8a5affec7e1242a9c6b999de79f34e189c3b4; tree twice 60ce2fd628d10927fe5515faf32fc76554892be2; tree main ab7f45c2ad693af71ac60614e56cfc76a5e91581
run() { "$PY" -W ignore "$J/part.py" "$W/$1" "$2" "$3" "$4" || echo "FAILED $*" | tee -a "$O/failed.txt"; }
table() { "$PY" "$J/abltab.py" "$O" "$1" "$2" 2>&1 | tee -a "$O/table.txt"; }
case "$1" in
rows-0|rows-1)  # half of the 215 rows, alone on the box: their seconds count
  for t in head main; do NTH="${1#rows-}/2" run $t "$1-$t" TIXS 2; done; table "$1-main" "$1-head" ;;
unit)  # the T rows and one house without a combi store, four draws, in three units of money; then days at 0.05, 0.01, 0 and -0.3 with a start at 1.0 and the rooms 0.1 K over their minimum
  unit() { for t in head main; do DIV=$1 KEYS="c13,c14,c15,c17,c18,c19,h8,h24,h28,row 43" run $t unit-$1-$t TX 4
      for p in 0.05 0.01 0 -0.3; do COLD=1 DEAR=$p DIV=$1 KEYS="c14,c17,h24,row 43,row 0,row 5" run $t cheap-$1-$t TX 1; done; done; }
  unit 1 & unit 10 & unit 100 & wait
  for d in 1 10 100; do table unit-$d-main unit-$d-head; done ;;
twice)  # every row with a combi store, which is all the repeated step can reach, and each 13th other as null; then stores of 1000 and 750 L
  for t in head twice; do run $t twice-$t TIS 2; NTH=1/13 run $t twice-$t X 2; done; table twice-head twice-twice
  for t in head twice; do (cd "$W/$t" && PYTHONPATH=.:tests/hastub:tests:custom_components:tools/devices AFTER="$J/big.py" "$PY" "$J/slice.py" features_plan.py "nor is a 1000 L store") > "$O/big-$t.txt" 2>&1 || echo "FAILED big $t" | tee -a "$O/failed.txt"; tail -13 "$O/big-$t.txt"; done ;;
slow)  # one solve at a time, nothing beside it: seconds, evaluations and where they go
  for t in main head; do
    r() { "$PY" -W ignore "$J/trace.py" "$W/$t" slow-$t "$@" || echo "FAILED slow $t $*" | tee -a "$O/failed.txt"; }
    KEYS="h30" r T 4; KEYS="h24,h6,h18" r T 2
    for d in 1 10; do for p in 0.05 0.01 0 -0.3; do COLD=1 DEAR=$p DIV=$d KEYS="h24,row 0" r TX 1; done; done
    COLD=1 DEAR=-0.3 DIV=100 KEYS="row 5" r X 4
  done ;;
slow2)  # one solve at a time: the other rows over 30 s and their neighbours; then two more draws of h0 and h20, and matrix row 11 beside the batch without this change
  tree batch 24cfe160e6850aa6213e76ff8e1c03743f873e92
  for t in head main; do
    r() { "$PY" -W ignore "$J/trace.py" "$W/$t" slow2-$t "$@" || echo "FAILED slow2 $t $*" | tee -a "$O/failed.txt"; }
    KEYS="287,125,173" r I 2; KEYS="h30,h15,h17,h6,h9" r T 2; COLD=1 DEAR=0.05 DIV=10 KEYS="h24" r T 1
  done
  for t in head main; do KEYS="h0,h20" run $t more-$t T 4; done
  for t in head main batch; do KEYS="row 11" run $t more-$t X 4; done ;;
valve)  # the ten houses that can command their valve, four draws: is a second valve plan made, does it win? Beside it four of the suite's scripts on the head; their return codes are findings
  (for t in head main; do KEYS="row 9,row 15,row 18,row 29,row 33,row 35,row 55,row 59,row 63,row 67" run $t valve-$t X 4; done; table valve-main valve-head) &
  for s in features_plan features_dhw "features_inputs features"; do (for x in $s; do (cd "$W/head" && "$PY" tests/$x.py) > "$O/$x.txt" 2>&1; echo "$x rc $?" | tee -a "$O/suite.txt"; done) & done; wait ;;
*) echo "no such part: $1"; exit 2 ;;
esac
[ -s "$O/failed.txt" ] && RC=1
echo "form.sh $1 ends rc $RC"; exit $RC
