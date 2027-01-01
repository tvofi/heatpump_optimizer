#!/bin/bash
# verify-D14-2 / D14-s3-02, 03, 76, 77, 78 (own harness): one-line PRODUCTION mutants, judged by tests/replay.py (synthetic day) and by the suites
# that own the behaviour. Metric: does each judge's verdict differ from the unmutated copy's. Run: v_mutants.sh <audit tree> <outdir>
# tests/entities.py stops early in these git-less copies, baseline included, so its verdict says nothing; compare every suite with base's own failures.
# m02 was also run by hand, the same way, on features_plan, features_surface, features_dhw, guard_pins and dst_checks.
set -u; T=$1; O=$2; mkdir -p "$O"
mk() { d=$O/$1; rm -rf "$d"; mkdir -p "$d"; tar -C "$T" --exclude=.git --exclude=dev/audit/rounds -cf - . | tar -C "$d" -xf -
  python3 - "$d/custom_components/heatpump_optimizer" "$1" <<'P'
import sys, pathlib
M = {"m76": ("entity.py", 'return (action or {}).get("mode")', 'return {"hot_water": "idle"}.get((action or {}).get("mode"), (action or {}).get("mode"))'),
 "m76b": ("optimizer.py", "        if not result.timestamps:\n            return self._idle_action(current_time)", "        if result.timestamps:\n            return self._idle_action(current_time)"),
 "m76c": ("optimizer.py", "heat_pump_on = plan_step_runs(result, i)", "heat_pump_on = planned_draw_runs(result.power_schedule[i])"),
 "m77": ("currency.py", "return feed_currency(hass, feed) or adopted or resolve_currency(hass)", 'return "XYZ"'),
 "m03": ("cycle_draw.py", "self._mean_kw += (self._kw - self._mean_kw) * (held_s / self._metered_s)", "self._mean_kw += (self._kw - self._mean_kw) * 0.5"),
 "m78": ("coordinator.py", "self._month_reports = stored_reports(", "self._month_reports = {} and stored_reports("),
 "m02": ("fault_hold.py", "InputReader(hass, config)", "InputReader(hass, config, enabled=False)")}
if sys.argv[2] in M:
    f, a, b = M[sys.argv[2]]; p = pathlib.Path(sys.argv[1]) / f; s = p.read_text(); assert s.count(a) == 1, (f, s.count(a)); p.write_text(s.replace(a, b))
P
}
job() { m=$1; s=$2; cd "$O/$m"; t=$(date +%s); export PYTHONPATH=tests/hastub HPO_PLANDATA=$O/$m/.pd
  if [ "$s" = replay ]; then HASTUB_TZ=Europe/Stockholm python3 tests/replay.py --one tests/replay/synthetic-dhw-only.json; else python3 tests/$s.py; fi > "$O/$m.$s.log" 2>&1
  [ "$s" != replay ] || python3 -c 'import sys,json; t=open(sys.argv[1]).read(); l=next(x for x in t.splitlines() if "\"counts\"" in x); k=json.loads(l[l.index("{"):]); print("OFFENDERS", sys.argv[2], {a: v for a, v in k["counts"].items() if v}, k["results"]["agreement"][:3])' "$O/$m.replay.log" "$m"
  echo "RC $m $s rc=$? s=$(( $(date +%s) - t ))"; }
export -f job; export O
[ $# -lt 3 ] || { mk $3 && job $3 replay; exit; }   # a third argument runs the replay on that one mutant
for m in base m76 m77 m03 m78 m02; do mk $m || exit 1; done
{ for m in base m76 m77 m03 m78 m02; do echo "$m replay"; done
  for s in entities features_cycle features_inputs features_actuation block_duty; do echo "base $s"; done
  echo m76 entities; echo m77 entities; echo m77 features_cycle; echo m03 features_cycle; echo m03 features_inputs; echo m78 entities; echo m02 features_actuation; echo m02 block_duty
  echo base features; echo m78 features; echo m02 features; } | xargs -P 3 -L1 bash -c 'job $0 $1' | tee "$O/summary"
