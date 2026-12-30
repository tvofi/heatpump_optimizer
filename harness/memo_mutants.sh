#!/bin/bash
# memo_mutants.sh: one input dropped from a key of the speed commit's memories; does a suite of the tree see it? Each arm in its own copy of ba0c4087f6's preview.
H=$(cd "$(dirname "$0")" && pwd); S=$HOME/w/prev; D=$(mktemp -d)
arm() { local n=$1 f=$2 a=$3 b=$4; mkdir $D/$n; git -C $S archive HEAD custom_components tests tools docs dev README.md | tar x -C $D/$n; cd $D/$n
  python3 - "$f" "$a" "$b" <<'P'
import sys
f,a,b=sys.argv[1:]; f="custom_components/heatpump_optimizer/"+f; s=open(f).read(); assert a=="" or s.count(a)==1,(a,s.count(a)); open(f,"w").write(s.replace(a,b) if a else s)
P
  for t in physics_metamorphic features_surface; do PYTHONPATH=tests/hastub timeout 200 python3 tests/$t.py > $t.log 2>&1; echo "$n $t rc $? $(grep -c '^ *FAIL\|FAIL' $t.log) red | $(grep FAIL $t.log | head -1 | cut -c1-150) | $(tail -1 $t.log | cut -c1-120)"; done; }
export -f arm; export S D
Z=zone_physics.py; T=thermal_model.py
( arm null $Z "" "" & arm no_wind $Z "sig(weather.wind_speeds)," "" & arm no_room_heat $Z "sig(weather.room_heat_kw), " "" & arm no_outdoor $Z "n, dt, sig(weather.outdoor_temps)," "n, dt," & wait )
( arm no_hours $Z ", sig(weather.step_hours)," "," & arm no_free $Z "sig(weather.external_heat_kw), " "" & arm cop_no_humidity $T "(tuple(outdoor), tuple(humidity)) if can_cache" "(tuple(outdoor),) if can_cache" & arm cop_no_params $T "cached[:2] == (p, cop_key)" "cached[1] == cop_key" & wait )
rm -rf "${D:?}"
