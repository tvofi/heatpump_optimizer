#!/bin/bash
# Every row of the note, from the prototype's tree: run_all.sh <this folder> <output folder>
H=$1 O=$2; export KINDS=$H PYTHONPATH=tests/hastub:tests:custom_components:$H PYTHONDONTWRITEBYTECODE=1; mkdir -p $O/cycle
step() { echo "$(date -u +%T) $1"; }
step cycles; c() { o=$1; shift; echo "python3 $H/cycle_loop.py $* > $O/cycle/round3-$o.txt 2>&1"; }
{ V="buffer_tank_volume=500 mixing_valve_mode=manual"
  c gas1z mild exact room 2 0 $V gas=0.3; c gas2z mild exact room 2 0 two_zone=true $V gas=0.3; c gas1z-unread mild exact room 2 0 $V gas=0.3 unread=8
  c exact mild exact room 2 0; c exact-valve mild exact room 2 0 $V; c leaky mild leaky room 2 0; c leaky2z mild leaky room 2 0 two_zone=true buffer_tank_volume=750 mixing_valve_mode=manual
  c apr shoulder exact room 2 0; c jul-windows summer windows room 2 0; c house1z-week mild house room 7 0; c house2z-week mild house room 7 0 two_zone=true; } > $O/cycles.sh
xargs -P2 -d '\n' -n1 bash -c < $O/cycles.sh & cyc=$!
export JOBS=2
step houses; python3 $H/houses.py null window airing stove floors tank coarse opens gust seed5 new hab nights leak ajar jnight > $O/houses.txt 2>&1
step month; { python3 $H/month.py --jobs $JOBS --seasons winter,spring --real 0.87; python3 $H/month.py --jobs $JOBS --seasons summer --real windows; } > $O/month.txt 2>&1
step reviewer; python3 $H/reviewer.py hunt fit why split two gas valve > $O/reviewer.txt 2>&1
step solver; python3 $H/houses.py solver held solver2 snight > $O/solver.txt 2>&1; python3 $H/reviewer.py solved setnew >> $O/reviewer.txt 2>&1
step rest; python3 $H/combi.py > $O/combi.txt 2>&1
for e in away boost pause; do echo "## $e"; python3 $H/month.py --jobs 2 --event $e --houses "1z no tank" --seasons winter --sched 1 --real 1,0.87; done > $O/events.txt 2>&1
python3 $H/month.py --jobs 2 --houses "1z no tank" --seasons winter,spring --real 1 --pump meter,more,poor > $O/pump.txt 2>&1
for r in "--restart 24" "--restart 168" "--cycle 0.25" "--cycle 1"; do echo "## $r"; python3 $H/month.py --jobs 2 --days 15 $r --houses "1z no tank" --seasons winter --sched 1 --real 1,1.15; done > $O/restart.txt 2>&1
python3 $H/independent.py --days 5 --seeds 4 --skies winter_mild --jobs 2 > $O/independent.txt 2>&1; python3 $H/independent.py --days 5 --seeds 4 --skies winter_mild --jobs 2 --known-cop > $O/independent_cop.txt 2>&1
python3 $H/cost.py > $O/cost.txt; python3 $H/test_second_source.py > $O/second_source.txt; python3 $H/test_airing.py > $O/airing.txt
wait $cyc; step done
