HH=$HOME/wt-head
for end in base head; do
  cd $HOME/wt-$end; export PYTHONPATH=tests/hastub:.
  {
  echo "=== $end $(git rev-parse HEAD)"
  for a in "" "--no-switch"; do echo "--- ported $a timing.py"; python3 $HH/dev/audit/harnesses/r11_actuation_ported.py $a dev/audit/rounds/round11/D16/s2/timing.py 2>&1 | grep -E "PORTED|RESULT"; done
  echo "--- ported timing.py --phases 1"; python3 $HH/dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/D16/s2/timing.py --phases 1 2>&1 | grep -E "PORTED|RESULT"
  echo "--- ported timing.py --interval 15 --phases 0"; python3 $HH/dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/D16/s2/timing.py --interval 15 --phases 0 2>&1 | grep -E "PORTED|RESULT"
  echo "--- UNPORTED finder timing.py"; python3 dev/audit/rounds/round11/D16/s2/timing.py 2>&1 | grep -E "RESULT|Error"
  echo "--- ported disinfect.py"; python3 $HH/dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/D16/s2/disinfect.py 2>&1 | grep -E "PORTED|RESULT"
  echo "--- ported effect.py"; python3 $HH/dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/D16/s2/effect.py 2>&1 | grep -E "PORTED|RESULT"
  echo "--- full_draw_lift"; python3 $HH/dev/audit/harnesses/r11_full_draw_lift.py 2>&1 | tail -3
  echo "--- finder probe_full_draw.py"; python3 dev/audit/rounds/round11/sweep/P3/D14/sweep-P3/probe_full_draw.py 2>&1 | tail -3
  echo "--- lost_writes"; python3 $HH/dev/audit/harnesses/r11_actuation_lost_writes.py 2>&1 | grep RESULT
  echo "--- peak guard"; python3 $HH/dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/sweep/N-stale-step-actuation/harness/probe_peak_guard.py 2>&1 | grep -E "PORTED|RESULT"
  for a in "--at 5" "--recut"; do echo "--- peak guard $a"; python3 $HH/dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/sweep/N-stale-step-actuation/harness/probe_peak_guard.py $a 2>&1 | grep -E "RESULT"; done
  echo "--- m6_restore"; python3 $HH/dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/D16/s3/m6_restore.py 2>&1 | grep -E "PORTED|RESULT"
  } > $HOME/ev/harness2-$end.txt 2>&1
done
echo DONE > $HOME/ev/harness2.done
