T=tools/ci/ha_typing_bump.py; W=.github/workflows/ha-typing-bump.yml
m() { while [ "$(jobs -rp | wc -l)" -ge 3 ]; do wait -n; done; bash $S/mut.sh "$@" > $S/r-$1.txt 2>&1 & }
m head $T '' ''
m triple6 $T 'TRIPLE_ORIGIN_HOURS = 24.0' 'TRIPLE_ORIGIN_HOURS = 6.0'
m fallback6 $T 'FALLBACK_HA_HOURS = 24.0' 'FALLBACK_HA_HOURS = 6.0'
m untimed $T 'ok = age is not None and age >= req_h' 'ok = age is None or age >= req_h'
m anytime $T 'if times and None not in times else None' 'if times and any(times) else None'
m switchcase $T 'if automerge_var != "on":' 'if automerge_var.strip().lower() not in ("on", "true"):'
m clause8 $T 'if report.get("cooldown_ok") is not True:' 'if False:'
m wfdefault $W "vars.HA_TYPING_AUTOMERGE || 'off'" "vars.HA_TYPING_AUTOMERGE || 'on'"
m bothlimits6 $T "TRIPLE_ORIGIN_HOURS = 24.0\nFALLBACK_HA_HOURS = 24.0" "TRIPLE_ORIGIN_HOURS = 6.0\nFALLBACK_HA_HOURS = 6.0"
wait; touch $HOME/done-mut
