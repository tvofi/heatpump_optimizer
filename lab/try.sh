#!/bin/bash
# try.sh <old|new> <port> <label> <page|nopage> : a clean Home Assistant, then one first setup in the browser
cd LAB/ha; . ../pw/env.sh; V=$1; P=$2; L=$3; W=$4
[ -f $V.pid ] && kill $(cat $V.pid) 2>/dev/null; for i in 1 2 3 4 5 6 7 8 9 10; do kill -0 $(cat $V.pid) 2>/dev/null || break; sleep 1; done
rm -f tok-$V.json; : > $V.log; ./up.sh $V $P; sleep 1; timeout 90 python3 seed.py $P tok-$V.json; sleep 8; python3 seed.py $P tok-$V.json
timeout 260 node lab.mjs $P tok-$V.json $L $W > lab-$L.out 2>&1; echo "exit $? $(date -u +%T)"
