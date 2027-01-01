# second machine: all of this seat's processes to nice 19; every worker but the first two ends after its current site
D=@SECOND@
ours() { for p in $(pgrep -u hpo); do case "$(readlink /proc/$p/cwd 2>/dev/null)/" in $1/*) echo $p;; esac; done; }
for k in 0 1 2 3 4 5 6 7; do for p in $(ours $D/w$k); do renice -n 19 -p $p; done; done > /dev/null 2>&1
n=0
for w in $(pgrep -u hpo -f "^@SECONDVENV@/venv-ci/bin/python3 $D/bin/pass2.py (compare|worker)"); do
  n=$((n+1)); [ $n -le 2 ] && { echo "kept $w"; continue; }
  t=$(readlink /proc/$w/cwd)
  c=$(pgrep -P $w | head -1)
  echo "drains $w"
  ( while [ -n "$c" ] && [ -d /proc/$c ] && kill -0 $w 2>/dev/null; do sleep 1; done
    sleep 2                       # the row is appended before the next run starts
    kill $w 2>/dev/null
    for p in $(ours $t); do kill -9 $p; done
    sleep 1; git -C $t checkout -q -- custom_components
    echo "$(date -u) ended $w" >> $D/work/logs/drain.log ) > /dev/null 2>&1 < /dev/null &
done
