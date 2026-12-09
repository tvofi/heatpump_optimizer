#!/bin/bash
# Reviewer's targeted mutants at the head worktree; each applied, run, restored.
cd /tmp/rv
C=custom_components/heatpump_optimizer/coordinator.py
P=custom_components/heatpump_optimizer/power_guard.py
run() { name=$1; file=$2; old=$3; new=$4
  cp $file /tmp/mut.bak
  python3 - "$file" "$old" "$new" <<'PY'
import sys; f,o,n=sys.argv[1:]; s=open(f).read(); assert s.count(o)==1,(o,s.count(o)); open(f,'w').write(s.replace(o,n))
PY
  out=$(PYTHONPATH=tests/hastub timeout 200 python3 tests/features_actuation.py 2>&1); rc=$?
  cp /tmp/mut.bak $file
  fails=$(echo "$out" | grep -E '^\s*(FAIL|✗|x )' | head -4)
  if [ $rc -ne 0 ]; then echo "KILLED $name rc=$rc"; else echo "SURVIVED $name rc=0"; fi
  echo "$out" | grep -iE 'FAIL' | head -4 | sed 's/^/    /'
}
# 1: the blocked head's registration gate restored (lever-less does not register)
run regate_on_lever $C '        if not entity:
            return
        self._unsub_peak_guard' '        if not entity or not self._peak_guard.lever:
            return
        self._unsub_peak_guard'
# 2: update's lever check deleted
run update_lever_check_deleted $P '        if not self.lever:
            return False' '        pass'
# 3: dormant warning not called
run warn_call_deleted $C '        self._peak_guard.warn_if_dormant(entity)
' ''
# 4: has_lever always True (no lever detection)
run has_lever_true $P '    return dhw_enabled_from_config(config) or any(config.get(key) for key in CURVE_SURFACE_KEYS)' '    return True'
# 5: GuardState constructed without lever
run coord_lever_dropped $C 'GuardState(lever=has_lever(self._ctx._config))' 'GuardState()'
# 6: warn_if_dormant silent on lever-less (dormant_reason ignores lever)
run dormant_ignores_lever $P '        return None if self.lever else "nothing to hold back (no hot water, no heat-curve surface)"' '        return None'
