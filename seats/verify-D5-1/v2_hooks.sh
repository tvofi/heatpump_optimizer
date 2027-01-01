#!/bin/bash
# V2 findings 16, 19 (verify-D5-1): the hooks run. Run: bash <this> <copy of the baseline tree>
T=$(mktemp -d); H=$1/.claude/hooks; git init -q $T/o; mkdir $T/s $T/e; echo $T/o > $T/s/orch-checkout
p(){ python3 -c 'import json,sys;print(json.dumps({"tool_name":"Bash","cwd":sys.argv[2],"tool_input":{"command":sys.argv[1]}}))' "$1" "$T/o" | (cd $T/o; HPO_STATE_DIR=$T/s bash $H/pre-bash.sh >/dev/null 2>&1; echo $?); }
echo "RESULT bare_git_pull_rc=$(p 'git pull') (2 = refused; null control)"; echo "RESULT subshell_cd_then_pull_rc=$(p "(cd $T/e && ls); git pull") (0 = the carried cd refused LESS)"
cp -r $1 $T/red; cp -r $1 $T/green  # whole copies: the self-test sources tests/throwaway_git.sh
python3 - $T/red/.claude/hooks/stop-selfcheck.sh <<'P'
import sys
s=open(sys.argv[1]).read(); k="    printf 'process.exit(0)\\n' >\"$LINT\"\n"; i=s.index("# A MUTATION ARM: a tracked"); j=s.index(k,i); open(sys.argv[1],'w').write(s[:j]+s[j+len(k):])
P
for a in red green; do (cd $T/$a; git init -q . 2>/dev/null; bash .claude/hooks/stop-selfcheck.sh --self-test >$T/$a.log 2>&1) & done; wait
for a in red green; do echo "RESULT arm_cases_with_${a}_stub: $(grep -i 'mutation arm is named and\|nothing is said once the arm' $T/$a.log | tr '\n' ';')"; done
echo "RESULT helper_cases_before_e2e=$(sed '/END TO END/,$d' $T/green.log | grep -c '^ *ok') (the comment says 13)"; rm -rf $T
