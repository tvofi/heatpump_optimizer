# second machine: after SECONDS nothing of this seat runs there; only processes working in its own trees
sleep $1
for r in 1 2 3; do for p in $(pgrep -u hpo); do case "$(readlink /proc/$p/cwd 2>/dev/null)/" in @SECOND@/w[0-9]*/*) kill -9 $p;; esac; done; sleep 1; done
echo "$(date -u) DRAINED" >> @SECOND@/work/logs/drain.log
