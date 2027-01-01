export HOME=@ROOT@ TMPDIR=@BOX@/tmp
W=@ROOT@/work
# stop the three re-proving workers and what they started (own trees r0..r2 only)
for p in $(pgrep -u runner -f "@ROOT@/bin/reprove.py"); do kill $p; done
sleep 1
for p in $(pgrep -u runner); do
  case "$(readlink /proc/$p/cwd 2>/dev/null)/" in @TREES@/r[0-2]/*) kill -9 $p 2>/dev/null ;; esac
done
for k in 0 1 2; do git -C @TREES@/r$k checkout -q -- custom_components; done
# the starved clean run of entities.py (niced 19) is started again at the present niceness
for p in $(pgrep -u runner -f "@ROOT@/bin/d3_runner.py base "); do kill -- -$p 2>/dev/null; done
sleep 2
python3 -I - <<'PY'
import json, os
W = "@ROOT@/work/"
def split(name, void_name, bad):
    keep, void = [], []
    for l in open(W + name):
        (void if bad(json.loads(l)) else keep).append(l)
    open(W + void_name, "a").writelines(void)
    open(W + name + ".tmp", "w").writelines(keep)
    os.replace(W + name + ".tmp", W + name)
    print(name, "set aside", len(void))
split("reprove.jsonl", "reprove.void.jsonl", lambda r: r["script"] == "tests/harness_headers.py")
nobase = {"tests/optimality.py", "tests/boost_drift_replay.py"}
split("rows.jsonl", "rows.void.jsonl", lambda r: r["script"] in nobase)
PY
bash @ROOT@/bin/start.sh
sed -n '/^for k in 0 1 2; do$/,/^done$/p' @ROOT@/bin/reprove.sh | bash
sleep 20
cat $W/logs/reprove-*.log | tail -5
