# wait.sh MINUTES TRACES: wait until that many traces exist or the time is up, then push the rows and print the state
end=$(( $(date +%s) + $1 * 60 ))
while [ $(date +%s) -lt $end ]; do
  n=$(ssh @FIRSTHOST@ 'ls @ROOT@/work/trace/*.json | wc -l')
  [ "${n:-0}" -ge "$2" ] && break
  sleep 240
done
date -u
python3 @OWNER@/push_rows.py
ssh @FIRSTHOST@ 'cd @ROOT@/work; cat status.json; echo; ls trace | tr "\n" " "; echo; grep . trace/*.progress; cat /proc/loadavg'
