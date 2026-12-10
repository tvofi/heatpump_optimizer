#!/bin/bash
# mk.sh <name> <mutate:0|1>
name=$1; d=$HOME/probe/$name; rm -rf $d; mkdir -p $d
git -C $HOME/wt archive d60e7c0b3b4717f50776f13d70d3ff2f9fdb5080 | tar -x -C $d
if [ "$2" = 1 ]; then
python3 - $d/custom_components/heatpump_optimizer/duty_switch.py <<'PY'
import sys;p=sys.argv[1];s=open(p).read();o="utc_elapsed_seconds(now, since) < 0.0:";assert s.count(o)==1;open(p,'w').write(s.replace(o,"utc_elapsed_seconds(now, since) < -1e9:"))
PY
fi
python3 - $d/tests/features_plan.py <<'PY2'
import sys;p=sys.argv[1];s=open(p).read();a="    str(_rc_m3),\n)\n";assert s.count(a)==1
probe=a+"""_probe = {
    "future heating vs short hot water": _rc_served(_rc_rec(), "11:52:00", ("space", _rc_t("11:58:00")), duty="dhw", plan=_rc_short),
    "past heating vs short hot water": _rc_served(_rc_rec(), "11:52:00", ("space", _rc_t("11:40:00")), duty="dhw", plan=_rc_short),
    "no observation vs short hot water": _rc_served(_rc_rec(), "11:52:00", None, duty="dhw", plan=_rc_short),
}
print("REVIEWER-PROBE", _probe, flush=True)
"""
open(p,'w').write(s.replace(a,probe))
PY2
cd $d && env PYTHONPATH=tests/hastub timeout 600 python3 tests/features_plan.py > $HOME/probe/$name.log 2>&1; echo "rc=$?" >> $HOME/probe/$name.log
