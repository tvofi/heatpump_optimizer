export HOME=@ROOT@
pkill -f "prof.py" || true
rm -f @ROOT@/warm.rc
cd @ROOT@/audit-r13-warm
nohup nice -n 19 ../venv-typing/bin/python3 -m pip install -q --require-hashes --build-constraint tests/requirements-build.txt -r tests/requirements-typing.txt > ../typing.log 2>&1 &
cd /tmp/d3/w0
W=@ROOT@/work
P="@ROOT@/venv-ci/bin/python3 @ROOT@/bin/d3_runner.py"
export PYTHONPATH=tests/hastub
S=tests/debug_collect.py
time timeout 600 $P trace --work $W --script $S
@ROOT@/venv-ci/bin/python3 - <<EOF
import json
S=json.load(open("$W/sites.json")); t=json.load(open("$W/trace/debug_collect.json"))
print("rc",t["rc"],"failed",t["failed"],"units",len(t["times"]),"reached",len(t["reach"]),"bad",len(t["bad"]),t["fails"][:5])
ids=[x["id"] for x in S if x["kb"]=="$S"]
print(len(ids))
json.dump(ids,open("/tmp/d3/smoke.json","w"))
EOF
time timeout 900 $P fork --work $W --script $S --ids /tmp/d3/smoke.json --out smoke.jsonl
@ROOT@/venv-ci/bin/python3 - <<EOF
import json,collections
r=[json.loads(l) for l in open("$W/smoke.jsonl")]
print(len(r),collections.Counter(x["status"] for x in r))
for x in [x for x in r if x["status"]!="killed"][:12]: print(x["site"][-90:],x["status"],x["check"])
EOF
