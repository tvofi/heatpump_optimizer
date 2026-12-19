#!/usr/bin/env bash
# usage: bash rca_shape_plant.sh <private-worktree-at-baseline>
# Drops the process state / countermeasure from two indexed rca records and their _rca fields,
# then runs every mechanism that reads dev/audit/rca or bugclasses.json _rca; prints before/after.
set -u; T=$1; H=$(cd "$(dirname "$0")" && pwd); cd "$T"; export PYTHONPATH=tests/hastub
echo "--- BEFORE"; python3 -I "$H/rca_shape.py" . | tail -1; python3 -I tools/audit/fold_ledger.py check | tail -1
python3 - <<'PY'
import json,re
p='dev/audit/rca/R10-N-log-flood.md'; t=open(p).read()
open(p,'w').write(re.sub(r"### Process state:.*?(?=\n## )", "", t, flags=re.S))
open('dev/audit/rca/R11-N-wrong-law.md','w').write('# rca\n')
b='dev/audit/config/bugclasses.json'; d=json.load(open(b))
d['_rca']['R10-N-log-flood'].update(process_state='', countermeasure=None)
d['_rca']['R11-N-wrong-law'].update(process_state='zzz', parts_missing=['cause','state','countermeasure'])
json.dump(d,open(b,'w'),indent=2,ensure_ascii=False); open(b,'a').write('\n')
PY
echo "--- AFTER"; python3 -I "$H/rca_shape.py" . | grep -E "log-flood|wrong-law|RESULT"
python3 -I tools/audit/fold_ledger.py check | tail -1; python3 -I tools/audit/fold_ledger.py --self-test | tail -1
python3 tests/closure.py select --files dev/audit/rca/R10-N-log-flood.md dev/audit/rca/R11-N-wrong-law.md dev/audit/config/bugclasses.json | sed -n 2p
git checkout -- dev/audit
