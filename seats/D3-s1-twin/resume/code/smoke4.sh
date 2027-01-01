set -e
export HOME=@ROOT@ TMPDIR=@TREES@/t0tmp
mkdir -p $TMPDIR
w=@TREES@/t0
if [ ! -d $w ]; then
  cd @ROOT@/repo
  git worktree add -q --detach $w 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
  git -C $w commit -q --allow-empty -m "round 13 seat base"
  (cd $w && xargs -0 rm -f < @TREES@/deleted)
fi
cd $w
s=${1:-features_actuation}
python3 -I - $s <<'PY'
import json, sys
s = "tests/%s.py" % sys.argv[1]
rows = [json.loads(l) for l in open("@ROOT@/work/rows.jsonl")]
ids = []
for st in ("error", "skip_error", "killed"):
    ids += [r["site"] for r in rows if r["script"] == s and r["status"] == st][:12]
json.dump(ids, open("@ROOT@/work/jobs/smoke4.json", "w"))
PY
rm -f @ROOT@/work/smoke4.jsonl
start=$(date +%s)
PYTHONPATH=tests/hastub HPO_PLANDATA=$TMPDIR/plandata timeout 1500 @ROOT@/venv-ci/bin/python3 @ROOT@/bin/new/d3_runner.py fork --work @ROOT@/work --script tests/$s.py --ids @ROOT@/work/jobs/smoke4.json --out smoke4.jsonl > @ROOT@/work/logs/smoke4.log 2>&1 || echo rc=$?
echo secs $(( $(date +%s) - start ))
python3 -I - <<'PY'
import json, collections
r = [json.loads(l) for l in open("@ROOT@/work/smoke4.jsonl")]
print(len(r), dict(collections.Counter(x["status"] for x in r)), dict(collections.Counter(x.get("null") for x in r)))
for x in [x for x in r if x["status"] != "killed"][:10]:
    print(x["status"], x["check"][:150])
PY
