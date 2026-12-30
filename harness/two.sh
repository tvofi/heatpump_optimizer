#!/bin/bash
# two.sh <script> <n per part> <tag> <treeA> <treeB>: both trees, two parts each, at the same time; equal lines are equal bits
H=$(cd "$(dirname "$0")" && pwd); O=$H/../out; n=$2
for t in $4 $5; do for i in 0 1; do ( cd $HOME/w/$t && OPENBLAS_NUM_THREADS=1 python3 $H/$1 $((i*n)) $((i*n+n)) > $O/$3_$t.$i 2>$O/$3_$t.$i.err ) & done; done; wait
for t in $4 $5; do cat $O/$3_$t.0 $O/$3_$t.1 > $O/$3_$t.txt; cat $O/$3_$t.?.err | tail -3; rm $O/$3_$t.?  $O/$3_$t.?.err; done
A=$(mktemp) B=$(mktemp); grep -v "^#" $O/$3_$4.txt > $A; grep -v "^#" $O/$3_$5.txt > $B
{ echo "$3 cases $(wc -l < $A) differing $(diff $A $B | grep -c "^<")"; diff $A $B | cut -c1-400 | head -${6:-12}; } | tee $O/$3_diff.txt; rm $A $B
grep -H "^#" $O/$3_$4.txt $O/$3_$5.txt | sed "s#$O/##"
