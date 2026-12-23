"""Plant one hand mutant per worktree; every replacement must match exactly once."""
import subprocess, sys, pathlib, os
R="/home/user/heatpump_optimizer"; H="9e37c828db7d75b082ff2140466485b48b840c1c"; W=pathlib.Path(os.environ["HOME"])/"wt"
P="custom_components/heatpump_optimizer/"
M={
"null":("drift.py","    if ts is None:\n        return None\n    if ts.tzinfo is None and ref","    if ts is None:  # inert\n        return None\n    if ts.tzinfo is None and ref"),
"isoformat_utc":("coordinator.py","    return stored_instant(raw, naive_zone=None)\n","    return stored_instant(raw)\n"),
"identity_lost":("drift.py","if when.tzinfo is not None or naive_zone is None","if when.tzinfo is not None"),
"range_check_off":("drift.py","if result.tzinfo is not None and not _UTC_MIN <= result <= _UTC_MAX:","if False:"),
"range_max_excl":("drift.py","_UTC_MIN <= result <= _UTC_MAX","_UTC_MIN <= result < _UTC_MAX"),
"range_min_excl":("drift.py","_UTC_MIN <= result <= _UTC_MAX","_UTC_MIN < result <= _UTC_MAX"),
"cover_eager":("plan_step.py","    i = bisect_right(starts, point, key=key) - 1\n","    i = bisect_right([s if key is None else key(s) for s in starts], point) - 1\n"),
"cover_wall":("plan_step.py","key = utc_instant if isinstance(now, datetime) else None","key = None"),
"cover_inner_gap":("plan_step.py","    if i + 1 < len(starts):\n        return i\n","    if False:\n        return i\n"),
"wood_wall":("wood_fuel.py","            if ts_u < end_u and ts_u + step > start_u:","            if ts < end and ts + step > start:"),
"wood_end_incl":("wood_fuel.py","            if ts_u < end_u and ts_u + step > start_u:","            if ts_u <= end_u and ts_u + step > start_u:"),
"humidity_wall":("coordinator.py","abs(utc_elapsed_seconds(ts, now))","abs((ts - now).total_seconds())"),
}
for n,(f,a,b) in M.items():
    d=W/n
    if not d.exists(): subprocess.run(["git","-C",R,"worktree","add","-q","--detach",str(d),H],check=True)
    p=d/P/f; s=p.read_text(); assert s.count(a)==1,(n,s.count(a)); p.write_text(s.replace(a,b)); print("planted",n)
