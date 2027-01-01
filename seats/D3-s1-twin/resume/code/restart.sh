export HOME=@ROOT@ TMPDIR=@BOX@/tmp
# Stops the scheduler and its disk and fork jobs; base and trace jobs run on. Only processes
# whose working directory is inside this seat's own worker trees are ever signalled.
for p in $(pgrep -u runner -f "@ROOT@/bin/d3_runner.py sched"); do kill $p; done
keep=" "
for p in $(pgrep -u runner -f "@ROOT@/bin/d3_runner.py (base|trace) "); do keep="$keep$(readlink /proc/$p/cwd) "; done
mine() {
  for p in $(pgrep -u runner); do
    c=$(readlink /proc/$p/cwd 2>/dev/null) || continue
    case "$c/" in
      /tmp/d3/w[0-9]*/*) r=${c#/tmp/d3/}; t=/tmp/d3/${r%%/*} ;;
      @TREES@/w[0-9]*/*) r=${c#@TREES@/}; t=@TREES@/${r%%/*} ;;
      *) continue ;;
    esac
    case "$keep" in *" $t "*) ;; *) echo $p ;; esac
  done
}
for p in $(mine); do kill $p 2>/dev/null; done
sleep 2
for p in $(mine); do kill -9 $p 2>/dev/null; done
sleep 1
echo "left alone:$keep"
