export HOME=@ROOT@ TMPDIR=@TREES@/t0tmp HPO_PLANDATA=@TREES@/t0tmp/plandata PYTHONPATH=tests/hastub
cd @TREES@/t0
git checkout -q -- custom_components
for s in features_surface guard_pins; do
  python3 -I - $s <<'PY'
import json, sys, collections
s = "tests/%s.py" % sys.argv[1]
rows = [json.loads(l) for l in open("@ROOT@/work/rows.jsonl")]
e = [r for r in rows if r["script"] == s and r["status"] == "error"]
top = collections.Counter(r["check"] for r in e).most_common(1)[0][0]
ids = [r["site"] for r in e if r["check"] == top]
json.dump(ids, open("@ROOT@/work/jobs/nullp-%s.json" % sys.argv[1], "w"))
print(s, len(ids), top[:100])
PY
  timeout 600 @ROOT@/venv-ci/bin/python3 @ROOT@/bin/nullp.py tests/$s.py @ROOT@/work/jobs/nullp-$s.json 2>&1 | grep RESULT | cut -c1-900
done
