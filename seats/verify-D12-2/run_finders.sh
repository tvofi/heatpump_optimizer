#!/bin/bash
# re-runs every finder harness once (V1), 3 at a time; from anywhere: bash run_finders.sh
cd $HOME/audit-r13-baseline
python3 - <<'P' | xargs -P 3 -d '\n' -I{} bash -c 'c="{}"; n=$(basename "${c##* }" .py); s=$(date +%s); bash -c "$c" > $HOME/verify-D12-2/runs/$n.log 2>&1; echo "rc=$? sec=$(( $(date +%s)-s ))" >> $HOME/verify-D12-2/runs/$n.log'
import json,os
d=json.load(open(os.environ['HOME']+'/FINDINGS.json'));d=d if isinstance(d,list) else d['findings']
print('\n'.join(dict.fromkeys(f['evidence']['command'] for f in d)))
P
echo ALLDONE
