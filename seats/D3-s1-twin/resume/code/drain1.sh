# drain1.sh SECONDS: rented machine. A plain.py worker ends once its current site's row is written; everything of this
# seat still running after SECONDS is stopped by PID, only processes working in this seat's trees.
T=@TREES@; L=@ROOT@/work/logs/drain.log
ours() { for p in $(pgrep -u runner); do case "$(readlink /proc/$p/cwd 2>/dev/null)/" in $1/*) echo $p;; esac; done; }
for w in $(pgrep -u runner -f "^@ROOT@/venv-ci/bin/python3 @ROOT@/bin/plain.py worker"); do
  t=$(readlink /proc/$w/cwd); c=$(pgrep -P $w | head -1)
  ( while [ -n "$c" ] && [ -d /proc/$c ] && kill -0 $w 2>/dev/null; do sleep 0.5; done
    sleep 1; kill $w 2>/dev/null && echo "$(date -u) ended $w $t" >> $L
    for p in $(ours $t); do kill -9 $p; done ) > /dev/null 2>&1 < /dev/null &
done
sleep $1
for r in 1 2 3; do
  for d in $T/w[0-9]* $T/c[0-9]* $T/r[0-9]* $T/t0; do for p in $(ours $d); do kill -9 $p && echo "$(date -u) stopped $p in $d" >> $L; done; done
  sleep 1
done
for d in $T/w[0-9]* $T/c[0-9]*; do git -C $d checkout -q -- custom_components; done
echo "$(date -u) DRAINED" >> $L
