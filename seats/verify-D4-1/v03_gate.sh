#!/bin/bash
# D4-s1-03. Metric: does the REAL gate (tests/card_drift.mjs run as CI runs it, in a scratch git copy) report picker_open_filtered when one production line
# of the picker's markup changes (class="setup-picker" gains an attribute)? Arms: picker (driver as shipped), tile (control: a change the gate must see),
# fixed (driver presses the fold first), cards-mut / cards-base (tests/card.mjs, the assertion suite, on the same mutant and without it).
# Run: bash $HOME/verify-D4-1/v03_gate.sh <picker|tile|fixed|cards-mut|cards-base>
. $HOME/work/env.sh; W=/tmp/hpo-verify-D4-1/gate-$1; rm -rf $W; mkdir -p $W; cp -r . $W/; cd $W; rm -rf dev/audit/rounds
C=custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js; G="git -c user.name=v -c user.email=v@localhost"
if [ $1 = fixed ]; then python3 - <<'P'
f='tests/card_drift.mjs'; s=open(f).read(); a='const c = setupPage(s, qaTopologies().base, bigStates());\n'; assert s.count(a)==1
s=s.replace(a,a+'''const uf = c.shadowRoot.querySelectorAll(".setup-fold-hit").find((h) => (h.dataset.fold || "").split(",").includes("wood_tank_top_entity")); if (!uf) throw new Error("no fold"); fire(uf, "click", { currentTarget: uf, ...noop });\n'''); open(f,'w').write(s)
P
fi
git init -q .; git add -A; $G commit -qm base
python3 - "$C" "$1" <<'P'
import sys
f,m=sys.argv[1:]; s=open(f).read()
if m!='cards-base':
    a='class="hl-stat' if m=='tile' else 'class="setup-picker"'; assert a in s,a
    s=s.replace(a, a.replace('class=','data-mut="1" class=',1)); open(f,'w').write(s)
P
case $1 in cards-*) node tests/card.mjs > run.log 2>&1; echo "RESULT $1_rc=$? code"; grep -iE '^ *(FAIL|not ok|✗)' run.log | head -5 | cut -c1-200; tail -3 run.log | cut -c1-200;;
*) node tests/card_drift.mjs HEAD > run.log 2>&1; echo "RESULT $1_rc=$? code"; echo "RESULT $1_states_moved=$(grep -c '^  DRIFT' run.log) count"; echo "RESULT $1_picker_state_seen=$(grep -c '^  DRIFT *picker_open_filtered' run.log) count"; grep '^  DRIFT' run.log | head -3;; esac
echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg) load"; echo "RESULT thread_factor=1 ratio"
