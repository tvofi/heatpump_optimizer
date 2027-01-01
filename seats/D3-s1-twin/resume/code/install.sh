export HOME=@ROOT@ TMPDIR=@BOX@/tmp
W=@ROOT@/work
# end the retest (own tree t0 only)
for p in $(pgrep -u runner -f "smoke4.sh"); do kill $p 2>/dev/null; done
for p in $(pgrep -u runner); do
  case "$(readlink /proc/$p/cwd 2>/dev/null)/" in @TREES@/t0/*) kill -9 $p 2>/dev/null ;; esac
done
bash @ROOT@/bin/restart.sh
cp @ROOT@/bin/d3_runner.py @ROOT@/bin/d3_runner.skipping.py
cp @ROOT@/bin/new/d3_runner.noskip.py @ROOT@/bin/d3_runner.py
python3 -I - <<'PY'
import collections, json, os
W = "@ROOT@/work/"
slow = set()
for f in os.listdir(W + "trace"):
    if f.endswith(".json"):
        t = json.load(open(W + "trace/" + f))["times"]
        slow.add("tests/%s.py" % f[:-5])
        if max(t) <= 5:
            slow.discard("tests/%s.py" % f[:-5])
traced = {"tests/%s.py" % f[:-5] for f in os.listdir(W + "trace") if f.endswith(".json")}
keep, void = [], []
for l in open(W + "rows.jsonl"):
    r = json.loads(l)
    bad = (r["method"] == "fork" and r["script"] in traced
           and (r.get("skipped", 0) > 0 or r["script"] in slow)
           and r["status"] in ("killed", "survived", "error", "skip_error", "timeout"))
    (void if bad else keep).append(l)
open(W + "rows.void.jsonl", "a").writelines(void)
open(W + "rows.tmp", "w").writelines(keep)
os.replace(W + "rows.tmp", W + "rows.jsonl")
print("set aside", len(void), dict(collections.Counter(json.loads(l)["script"][6:-3] for l in void)), "kept", len(keep))
PY
rm -f $W/noheavy
TMPDIR=@BOX@/tmp bash @ROOT@/bin/start.sh | head -4
