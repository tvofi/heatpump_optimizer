# hourly.sh: every hour push the rows and STATE.md with fresh numbers. Returns once after the first 500
# sites of the random order, then after 24 h, at the Monday 08:00 UTC cut, or when something is broken.
cd @SCRATCH@ || exit 1
end=$(date -u -j -f "%Y-%m-%d %H:%M" "2027-01-04 08:10" +%s)
next_daily=$(( $(date +%s) + 86400 ))
pushed=$(date +%s)
while :; do
  left=$(( end - $(date +%s) ))
  step=3600; [ -f reported500 ] || step=900
  [ $left -lt $step ] && step=$left; [ $step -gt 0 ] && sleep $step
  rep=$(ssh @FIRSTHOST@ 'export HOME=@ROOT@; cd @TREES@/w0 && PYTHONPATH=tests/hastub @ROOT@/venv-ci/bin/python3 @ROOT@/bin/plain.py report 2>&1 | grep -v Warn | tail -2
    echo "workers $(ps -u runner -o ppid=,args= | grep -c "^ *1 .*bin/plain.py worker")"
    echo "tracebacks $(grep -l Traceback @ROOT@/work/logs/plain-*.log | wc -l)"
    echo "rows $(wc -l < @ROOT@/work/rows.jsonl)"; df -h /srv | tail -1')
  done_=$(echo "$rep" | sed -n 's/^order [0-9]* done \([0-9]*\) .*/\1/p')
  now=$(date +%s)
  why=
  echo "$rep" | grep -q "^workers 16$" || why="BROKEN: workers"
  echo "$rep" | grep -q "^tracebacks 0$" || why="BROKEN: traceback"
  echo "$rep" | grep -q "^nulls [0-9]* red 0 " || why="BROKEN: null"
  [ ! -f reported500 ] && [ "${done_:-0}" -ge 500 ] && { why="500 SITES"; touch reported500; }
  [ $now -ge $next_daily ] && why=${why:-DAILY}
  [ $now -ge $end ] && why="CUT"
  # push on the hour, and whenever returning
  if [ -n "$why" ] || [ $(( now - pushed )) -ge 3500 ]; then
    rm -rf hstate; mkdir hstate
    { cat state/STATE.md; echo; echo "## Numbers at $(date -u '+%a %H:%M UTC')"; echo '```'; echo "$rep"; echo '```'; } > hstate/STATE.md
    python3 @OWNER@/push_rows.py hstate s1 || why="BROKEN: push"
    pushed=$now
  fi
  [ -n "$why" ] && { echo "$why"; date -u; echo "$rep"; break; }
done
