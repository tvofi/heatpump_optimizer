eval "$(cd <repo>; bash .claude/hooks/session-start.sh --env-lines 2>/dev/null)"; export OPENBLAS_NUM_THREADS=1; cd ~/w/abc
( env -u PYTHONPATH timeout 900 python3 ~/pub/harness/probes4.py > ~/pub/out/probes4_abc.txt 2>&1; echo "probes abc rc=$?" >> ~/run/abc.log ) &
( for s in features_actuation; do PYTHONPATH=tests/hastub python3 tests/$s.py > ~/pub/logs/abc_$s.log 2>&1; echo "abc $s rc=$?" >> ~/run/abc.log; done ) &
( for s in features_surface features_dhw; do PYTHONPATH=tests/hastub python3 tests/$s.py > ~/pub/logs/abc_$s.log 2>&1; echo "abc $s rc=$?" >> ~/run/abc.log; done ) &
wait; touch ~/done-abc
