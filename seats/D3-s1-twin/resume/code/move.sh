set -e
export HOME=@ROOT@ TMPDIR=@BOX@/tmp
bash @ROOT@/bin/restart.sh
cd @ROOT@/work
# rows a full /tmp produced are set aside, not deleted, and driven again
python3 -I - <<'PY'
import json, os
keep, void = [], []
for l in open("rows.jsonl"):
    r = json.loads(l)
    c = r.get("check", "")
    bad = "Errno 28" in c or (r["script"] == "tests/typing_ruler.py" and c.startswith("mypy exited") and r["secs"] < 120)
    (void if bad else keep).append(l)
open("rows.void.jsonl", "a").writelines(void)
open("rows.tmp", "w").writelines(keep)
os.replace("rows.tmp", "rows.jsonl")
print("set aside", len(void))
PY
N=@TREES@
mkdir -p $N
cp /tmp/d3/deleted $N/deleted
cd @ROOT@/repo
for k in $(seq 0 15); do
  w=$N/w$k
  [ -d $w ] && continue
  git worktree add -q --detach $w 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
  git -C $w commit -q --allow-empty -m "round 13 seat base"
  (cd $w && xargs -0 rm -f < $N/deleted)
done
busy=" "
for p in $(pgrep -u runner -f "@ROOT@/bin/d3_runner.py (base|trace) "); do busy="$busy$(readlink /proc/$p/cwd) "; done
for k in $(seq 0 15); do
  case "$busy" in *" /tmp/d3/w$k "*) continue ;; esac
  [ -d /tmp/d3/w$k ] && git worktree remove --force /tmp/d3/w$k
  rm -rf /tmp/d3/tmp$k
done
cd $N/w0
PYTHONPATH=tests/hastub setsid nohup nice -n 19 @ROOT@/venv-ci/bin/python3 @ROOT@/bin/d3_runner.py sched --work @ROOT@/work > @ROOT@/sched.log 2>&1 < /dev/null &
sleep 50
cat @ROOT@/work/status.json; echo
grep -v Runtime @ROOT@/sched.log | tail -5 || true
df -h /tmp | tail -1
du -sh /tmp/d3 $N
uptime
