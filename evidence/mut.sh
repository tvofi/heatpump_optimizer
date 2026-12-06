#!/bin/bash
# usage: mut.sh <prefix_lines> ; runs in $HOME/wt
cd $HOME/wt
N=$1; TAG=$2
F=custom_components/heatpump_optimizer/binary_sensor.py
cp $F /tmp/bs.orig
head -n $N tests/entities.py > tests/_p.py; echo 'sys.exit(R.close("P"))' >> tests/_p.py
run(){ name=$1; timeout 1500 env PYTHONPATH=tests/hastub python3 tests/_p.py > $HOME/ev/$TAG-$name.log 2>&1; rc=$?; echo "$TAG $name rc=$rc $(grep -E 'FAIL' $HOME/ev/$TAG-$name.log | grep -E 'step boundary|exactly at the configured margin' | head -2 | tr '\n' ' ') $(tail -1 $HOME/ev/$TAG-$name.log)"; }
run NULL
sed -i 's/if dt_util.as_utc(start) <= now < dt_util.as_utc(end):/if dt_util.as_utc(start) < now < dt_util.as_utc(end):/' $F; grep -c 'as_utc(start) < now < dt' $F; run start_exclusive; cp /tmp/bs.orig $F
sed -i 's/if dt_util.as_utc(start) <= now < dt_util.as_utc(end):/if dt_util.as_utc(start) <= now <= dt_util.as_utc(end):/' $F; grep -c 'now <= dt_util' $F; run end_inclusive; cp /tmp/bs.orig $F
sed -i 's/shortfall >= self._margin_c())/shortfall > self._margin_c())/' $F; grep -c 'shortfall > self._margin' $F; run margin_strict; cp /tmp/bs.orig $F
git -C $HOME/wt diff --stat
