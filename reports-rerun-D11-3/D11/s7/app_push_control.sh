#!/bin/bash
# app_push.sh's self-test, judged on every row but the two that count live processes ("leaves none of prepr's tree
# alive"): both go red on the unedited tool on this box, run to run, so a kill resting on them alone is not a kill.
# command: bash dev/audit/rounds/round13/D11/s7/app_push_control.sh   (the control of app_push.sh and app_mint.sh)
o=$(bash tools/pr/app_push.sh --self-test 2>&1); t=$(grep -c 'app_push self-test: [0-9]* checks' <<<"$o")
f=$(grep '^FAIL' <<<"$o" | grep -v "leaves none of prepr's tree alive")
echo "${f:0:300}"; echo "other red rows: $(grep -c . <<<"$f"), tally printed: $t"
[ -z "$f" ] && [ "$t" -eq 1 ]
