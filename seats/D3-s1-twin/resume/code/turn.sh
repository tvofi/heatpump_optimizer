export HOME=@ROOT@ TMPDIR=@BOX@/tmp
# stop the workers of this seat (by working directory, own trees only), then the new order on 16
bash @ROOT@/bin/restart.sh
for p in $(pgrep -u runner -f "@ROOT@/bin/reprove.py"); do kill $p; done
sleep 1
for p in $(pgrep -u runner); do
  case "$(readlink /proc/$p/cwd 2>/dev/null)/" in @TREES@/r[0-2]/*) kill -9 $p 2>/dev/null ;; esac
done
cd @ROOT@/repo
for k in 13 14 15; do
  w=@TREES@/w$k
  if [ ! -d $w ]; then
    git worktree add -q --detach $w 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
    git -C $w commit -q --allow-empty -m "round 13 seat base"
    (cd $w && xargs -0 rm -f < @TREES@/deleted)
  fi
done
cd @TREES@/w0
PYTHONPATH=tests/hastub @ROOT@/venv-ci/bin/python3 @ROOT@/bin/plain.py start 16 2>&1 | grep -v Warn | tail -1
sleep 90
PYTHONPATH=tests/hastub @ROOT@/venv-ci/bin/python3 @ROOT@/bin/plain.py report 2>&1 | grep -v Warn | tail -3
grep -l Traceback @ROOT@/work/logs/plain-*.log | head -3
python3 -I -c '
import json,collections
S=json.load(open("@ROOT@/work/sites.json"))
b=[s for s in S if not s["kb"]]
def v(s):
    t=s["triage"]
    return t.get("verdict") if isinstance(t,dict) else str(t)[:20]
print("no recorded killer by triage:", dict(collections.Counter(map(v,b))))
'
uptime
