cd ~/wt
eval "$(bash /home/user/heatpump_optimizer/.claude/hooks/session-start.sh --env-lines)" >/dev/null 2>&1
run(){ # name file python-replace-old python-replace-new
  name=$1; f=$2
  python3 - "$f" "$3" "$4" <<'PY'
import sys
p,o,n=[a.replace('\\n','\n') for a in sys.argv[1:]]
s=open(p).read()
assert s.count(o)==1,(p,o,s.count(o))
open(p,'w').write(s.replace(o,n))
PY
  [ $? -ne 0 ] && { echo "$name APPLY-FAILED"; git checkout -q -- "$f"; return; }
  out=$(PYTHONPATH=tests/hastub timeout 200 python3 tests/features_actuation.py 2>&1); rc=$?
  fails=$(echo "$out" | grep -iE "fail|Traceback|Error" | grep -v PASS | head -4 | cut -c1-200 | tr "\n" "|")
  if [ $rc -eq 0 ]; then echo "$name SURVIVED rc=0"; else echo "$name KILLED rc=$rc :: $fails"; fi
  git checkout -q -- "$f"
}
DR=custom_components/heatpump_optimizer/draw_range.py
PA=custom_components/heatpump_optimizer/pump_arbiter.py
CO=custom_components/heatpump_optimizer/coordinator.py
run M1_ran_kw_revert $PA "return draw_range.meter_on_kw(inp.draw, inp.thermal.params)" "return draw_range.meter_on_kw(None, inp.thermal.params)"
run M2_coord_signal_revert $CO "lambda: draw_range.meter_on_kw(self._accuracy.draw, self._ctx._thermal_params)" "lambda: draw_range.meter_on_kw(None, self._ctx._thermal_params)"
run M3_ignore_idle $DR "    idle = None if draw is None else draw.idle_kw()\n    if idle is None:\n        return threshold" "    idle = None\n    if idle is None:\n        return threshold"
run M4_uncapped $DR "return max(threshold, min(standby, cfg_min) if cfg_min > 0.0 else standby)" "return max(threshold, standby)"
run M5_cap_only $DR "return max(threshold, min(standby, cfg_min) if cfg_min > 0.0 else standby)" "return max(threshold, min(standby, cfg_min) if cfg_min > 0.0 else threshold)"
run M6_no_max $DR "return max(threshold, min(standby, cfg_min) if cfg_min > 0.0 else standby)" "return min(standby, cfg_min) if cfg_min > 0.0 else standby"
run M7_margin1 $DR "standby, cfg_min = IDLE_MARGIN * idle," "standby, cfg_min = 1.0 * idle,"
run M8_cap_at_threshold $DR "min(standby, cfg_min) if cfg_min" "min(standby, cfg_min * 0.99) if cfg_min"
run M9_draw_wrong_window $CO "draw_range.meter_on_kw(self._accuracy.draw," "draw_range.meter_on_kw(None if True else self._accuracy.draw,"
