# usage: mut.sh <label> <perl -i expression> ; applies to tools/policy/policy_lint.mjs in a fresh copy
M=$(mktemp -d); git -C $HOME/wt3954 archive HEAD tools tests/throwaway_git.py tests/throwaway_git.sh 2>/dev/null | tar -x -C $M
cd $M && cp tools/policy/policy_lint.mjs /tmp/orig.mjs && perl -0pi -e "$2" tools/policy/policy_lint.mjs
if cmp -s /tmp/orig.mjs tools/policy/policy_lint.mjs; then echo "$1: NOT APPLIED"; else echo "$1: $(python3 $3 2>&1 | grep CHECK)"; fi
cd /; rm -rf $M
