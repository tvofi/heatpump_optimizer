#!/bin/bash
# reviewer's semantic mutants: name, file, python-literal old, new
run() { n=$1 f=$2; cp $f /tmp/m.bak; python3 -c "import sys;p=sys.argv[1];s=open(p).read();o,nw=sys.argv[2],sys.argv[3];assert s.count(o)==1,(o,s.count(o));open(p,'w').write(s.replace(o,nw))" $f "$3" "$4" || { echo "$n APPLY-FAILED"; cp /tmp/m.bak $f; return; }
  r=$(PYTHONPATH=tests/hastub timeout 600 python3 tests/features_actuation.py 2>&1 | tail -1); cp /tmp/m.bak $f; echo "$n :: $r"; }
D=custom_components/heatpump_optimizer
run coord_no_idle $D/coordinator.py "draw_range.meter_on_kw(self._accuracy.draw," "draw_range.meter_on_kw(None,"
run ran_kw_no_idle $D/pump_arbiter.py "draw_range.meter_on_kw(inp.draw, inp.thermal.params)" "draw_range.meter_on_kw(None, inp.thermal.params)"
run no_cap $D/draw_range.py "max(threshold, min(standby, cfg_min) if cfg_min > 0.0 else standby)" "max(threshold, standby)"
run margin_one $D/draw_range.py "standby, cfg_min = IDLE_MARGIN * idle," "standby, cfg_min = 1.0 * idle,"
run cap_always $D/draw_range.py "min(standby, cfg_min) if cfg_min > 0.0 else standby" "min(standby, cfg_min)"
