#!/bin/bash
# w10.sh <tree> <output>: every order of an outage and a change by hand, on one output
T=/srv/ci/fix/lr-wd-tools; export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; cd $1 || exit 1
while read -r want c; do
  [ -z "$want" ] && continue
  l=$(timeout 200 nice -n 12 /srv/ci/venv-ci/bin/python3 $T/hand.py $2 s:$c 4 2>&1 </dev/null | tail -1)
  echo "$(git rev-parse --short HEAD) $want $l" | sed 's/first .*after the event/after/; s/  */ /g'
done <<'X'
stays 50=away,51=ours,55=hand
stays 50=away,51=old,55=hand
stays 50=away,51=default,55=hand
stays 50=hand,52=away,53=hand
stays 65=hand,67=away,68=hand
stays 50=hand,52=away,70=hand
stays 50=person,52=away,53=hand
stays 50=away,70=ours,71=hand
stays 50=away,51=ours,52=away,53=ours,55=hand
stays 50=unknown,51=ours,55=hand
stays 50=hand,52=unknown,53=hand
stays 50=away,51=unknown,52=ours,55=hand
stays 50=hand,70=away,71=hand,100=away,101=hand
stays 1=away,2=ours,50=hand
sent 50=away,53=old
sent 50=away,53=default
sent 50=away,65=old
sent 50=away,65=default
sent 50=unknown,53=old
sent 50=away,53=ours,54=away,56=old
sent 50=hand,52=ours,54=away,56=old
sent 50=away,53=old,80=away,83=old
open 50=away,53=hand
open 50=hand,52=away,53=old
open 50=hand,52=away,53=default
restart 50=crash
restart 50=reload
restart 40=hand,50=crash
restart 40=hand,50=reload
restart 50=crash,65=hand
restart 50=reload,65=hand
restart 50=crash,65=away,66=old
restart 48=away,49=ours,50=crash,65=hand
restart 48=away,50=crash,51=ours,65=hand
restart 48=away,50=crash,51=old,65=hand
restart 40=hand,48=away,50=crash,51=hand
restart 48=away,50=crash,70=old
X
echo W10DONE $2
