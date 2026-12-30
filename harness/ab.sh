# ab.sh <rounds> <reps> <label> <tree>...: alternating runs, one at a time
S=<TMP>; . $S/go.sh
n=$1; r=$2; l=$3; shift 3; for t in "$@"; do : > $S/ab.$t.jsonl; done
for k in $(seq $n); do for t in "$@"; do (cd $S/$t; python3 $S/pub/harness/scen.py $S/ab.tmp $r $l >/dev/null 2>&1; cat $S/ab.tmp >> $S/ab.$t.jsonl); done; done
python3 $S/pub/harness/show.py $(for t in "$@"; do echo $t=$S/ab.$t.jsonl; done)
