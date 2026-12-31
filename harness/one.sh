#!/bin/bash
# one.sh TREE HOUSE DAY PRICE SEED PROBES(1|2) TAG
t=$1 h=$2 d=$3 p=$4 s=$5 pr=$6 tag=$7
k=probe; case $t in head*) k=plan;; esac; [ $pr = 2 ] && k=low
o=$BOX/out/${tag}_${t}_${h}_${d}_${p}_${s}_p${pr}
# the lock name in life.py is tree_house_day_seed: give each job its own lock directory
export LOCKTAG=${tag}_${p}_p${pr}
a=$(date +%s); WARM=12 HOURS=96 EVERY=60 SEED=$k python3 $BOX/h/life.py $BOX/w/$t $h $d $p $s > $o.json 2> $o.err
echo "$tag $t $h $d $p $s p$pr rc=$? $(( $(date +%s)-a ))s $(head -c 400 $o.json)" >> $BOX/run/lives.log
[ -s $o.err ] || rm -f $o.err
