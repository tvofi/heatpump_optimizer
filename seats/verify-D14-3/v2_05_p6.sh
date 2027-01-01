#!/bin/bash
# V2 for D14-s2-05. Metric: does the whole unmodified tests/entities.py fail on a one-line read of a payload key nobody produces, by file.
# run: bash $HOME/verify-D14-3/v2_05_p6.sh <base|notifier|sensor>
. $HOME/verify-D14-3/lib.sh; C=$HOME/work/cp05_$1; mk $C; cd $C
python3 - "$1" <<'PY'
import re, sys
w = sys.argv[1]
if w != "base":
    f = f"custom_components/heatpump_optimizer/{'notifier' if w=='notifier' else 'sensor'}.py"; s = open(f).read()
    if w == "notifier": n = re.subn(r'(\n( +)[^\n]*\bdata\.get\("[a-z_]+")', lambda m: f'\n{m[2]}_ = data.get("zz_never_produced")' + m[1], s, count=1)
    else: n = re.subn(r'(\n( +)[^\n]*self\.coordinator\.data\.get\("[a-z_]+")', lambda m: f'\n{m[2]}_ = self.coordinator.data.get("zz_never_produced")' + m[1], s, count=1)
    assert n[1] == 1, f; compile(n[0], f, "exec"); open(f, "w").write(n[0])
PY
git diff | grep '^[+-]'; git add -A; git -c user.name=v -c user.email=v@example.invalid commit -qm plant
s=$(date +%s); python3 tests/entities.py > out.txt 2>&1; echo "RESULT $1 rc=$? secs=$(( $(date +%s)-s )) mentions_key=$(grep -c zz_never out.txt) fails=$(grep -cE '^ *(FAIL|✗|x )' out.txt)"; grep -E "FAIL|zz_never" out.txt | head -8 | cut -c1-250
