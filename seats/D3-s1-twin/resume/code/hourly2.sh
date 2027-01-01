# hourly2.sh: every 20 min exchange rows between the two machines; every hour push the rows and STATE.md with
# fresh numbers. Runs until the Monday cut. What is broken goes to alarms.txt and the loop goes on.
cd @SCRATCH@ || exit 1
H=@OWNER@
end=$(date -u -j -f "%Y-%m-%d %H:%M" "2027-01-04 09:00" +%s)
pushed=0
while [ "$(date +%s)" -lt "$end" ]; do
  python3 "$H/sync.py" > sync.log 2>&1 || echo "$(date -u) sync: $(tail -1 sync.log)" >> alarms.txt
  now=$(date +%s)
  if [ $((now - pushed)) -ge 3500 ]; then
    rep=$(ssh @FIRSTHOST@ 'export HOME=@ROOT@; cd @TREES@/w0 && PYTHONPATH=tests/hastub @ROOT@/venv-ci/bin/python3 @ROOT@/bin/pass2.py report 2>&1 | grep -v Warn | tail -8
      echo "workers $(pgrep -u runner -fc "bin/pass2.py worker")"
      echo "tracebacks $(grep -l Traceback @ROOT@/work/logs/pass2-*.log 2>/dev/null | wc -l)"
      echo "rows $(wc -l < @ROOT@/work/rows.jsonl)"; df -h /srv | tail -1')
    rep2=$(ssh @SECONDHOST@ 'echo "second machine: workers $(pgrep -u hpo -fc "bin/pass2.py worker") tracebacks $(grep -l Traceback @SECOND@/work/logs/pass2-*.log 2>/dev/null | wc -l) rows $(grep -c machine @SECOND@/work/rows.jsonl)"')
    rm -rf hstate; mkdir hstate
    { cat state/STATE.md; echo; echo "## Numbers at $(date -u '+%a %H:%M UTC')"; echo '```'; echo "$rep"; echo "$rep2"; echo '```'; } > hstate/STATE.md
    if python3 "$H/push_rows.py" hstate s1 > push.log 2>&1; then pushed=$now; else echo "$(date -u) push: $(tail -1 push.log)" >> alarms.txt; fi
    { date -u; echo "$rep"; echo "$rep2"; } > last.txt
    echo "$rep" | grep -q "^tracebacks 0$" || echo "$(date -u) traceback in a worker log" >> alarms.txt
  fi
  sleep 1200
done
