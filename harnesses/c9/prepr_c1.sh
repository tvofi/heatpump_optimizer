#!/usr/bin/env bash
# D5 c9: count words in tools/pr/prepr.sh comments contradicted by the executed code.
# Key: (a) step 3c's comment "the <N> copies of the shared prompt block" against the script
#      count tools/policy/fragments_sync.mjs prints ("across <n> script(s)") when run;
#      (b) step 6d''s comment "`mutant_run.py --diff` applies its <N> operators to each added
#      Python line" against the operators mutant_run.py draws on a pure addition:
#      len(OPERATORS) less LINE_REVERT (an added line has no base line to restore).
# usage: bash prepr_c1.sh <tree root>   -> RESULT prepr_c1_contradicted=<n>
set -euo pipefail
R=${1:?tree root}
cd "$R"
W='one two three four five six seven eight nine ten'
num() { local i=1; for w in $W; do [ "$w" = "$1" ] && { echo $i; return; }; i=$((i+1)); done; echo "$1"; }
bad=0
said=$(grep -o -- '--- 3c\. the [a-z0-9]* copies of the shared prompt block' tools/pr/prepr.sh | awk '{print $4}')
out=$(node tools/policy/fragments_sync.mjs 2>&1 | tail -1)
got=$(printf '%s\n' "$out" | sed -n 's/.*across \([0-9]*\) script(s).*/\1/p')
if [ "$(num "$said")" = "$got" ]; then echo "(a) comment '$said' copies; fragments_sync reports $got: ok"; else echo "(a) comment '$said' copies; fragments_sync reports $got: CONTRADICTED"; bad=$((bad+1)); fi
said=$(grep -A1 -- 'mutant_run.py --diff` applies its' tools/pr/prepr.sh | tr -d '#\n' | sed -n 's/.*applies its \([a-z0-9]*\) *operators.*/\1/p')
got=$(python3 -I -c 'import sys; sys.path.insert(0,"tools/audit/seat"); import mutant_run as m; print(len([o for o in m.OPERATORS if o != "LINE_REVERT"]))')
if [ "$(num "$said")" = "$got" ]; then echo "(b) comment '$said' operators; mutant_run draws $got on an added line: ok"; else echo "(b) comment '$said' operators; mutant_run draws $got on an added line: CONTRADICTED"; bad=$((bad+1)); fi
echo "RESULT prepr_c1_contradicted=$bad"
