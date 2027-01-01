#!/usr/bin/env python3
"""Runs one harness, echoes its output, adds `RESULT v=<value> unit` for one printed value."""
import re, subprocess, sys
fid, mode, harness = sys.argv[1], sys.argv[2], sys.argv[3]
P = {  # id: (main, perturbed name, null name, perturb flag)
 "01": ("left_live", "left_live", "null_same_entity", "--perturb"),
 "02": ("sibling_left", "sibling_left", "null_sibling_left", "--perturb-order"),
 "03": ("retry_left", "retry_left", "null_retry_left", "--perturb-retry"),
 "04": ("stranded_cycles", "stranded_cycles", "null_stranded_cycles", "--perturb"),
 "05": ("recorded", "recorded", "null_recorded_arbiter", "--perturb"),
 "06": ("stranded_off_cycles", "stranded_off_cycles", "null_running_step", "--perturb"),
 "71": ("unrestored_row_slots", "perturbed_unrestored_row_slots", None, None),
 "72": ("unload_unrestored", "perturbed_unload_unrestored", None, None),
 "73": ("gchv_tail_unrestored", "perturbed_gchv_tail_unrestored", None, None),
 "74": ("wrong_entity_writes", "perturbed_wrong_entity_writes", None, None),
 "75": ("writes_after_recovery", "perturbed_writes_after_recovery", None, None),
 "76": ("mode_off_restored_after_recovery", "perturbed_mode_off_restored", None, None),
 "77": ("unavail_sent_or_recorded", "perturbed_unavail_sent_or_recorded", None, None),
 "78": ("busy_mqtt_publishes", "perturbed_busy_mqtt_publishes", None, None),
}
main, pname, nname, flag = P[fid]
cmd = [sys.executable, harness] + ([flag] if mode == "perturb" and flag else [])
p = subprocess.run(cmd, capture_output=True, text=True)
sys.stdout.write(p.stdout)
sys.stderr.write(p.stderr)
r = {}
for m in re.finditer(r"RESULT ([A-Za-z0-9_.]+)=(\S+)", p.stdout):
    r[m.group(1)] = m.group(2)
v = r.get({"main": main, "perturb": pname, "null": nname}[mode])
if v is not None:
    print(f"RESULT v={v} value")
sys.exit(p.returncode)
