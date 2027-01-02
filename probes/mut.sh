#!/bin/bash
# mut.sh <k> <n>: run every n-th mutant in an own worktree
cd <repository>; k=$1; n=$2; T=<work>/mut$k
[ -d $T ] || git worktree add -q --detach $T e93b801c1f6c
python3 - $T $k $n <<'P'
import sys,subprocess,os,re
T,k,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); C=T+"/custom_components/heatpump_optimizer/"
M=[
("issues.py","        if not stands:\n            clear_issue(hass, issue_id, entry.entry_id)","        if stands:\n            clear_issue(hass, issue_id, entry.entry_id)","settle: latch sense turned"),
("issues.py","    if standing.get(issue_id) is not False:\n        return False","    if issue_id not in standing:\n        return False","keep answers for one this load raised"),
("issues.py","    since = not_ahead(since, now) or now","    since = since or now","silent floor sensor window"),
("issues.py","    _WATCHES.pop(entry, None)\n    clear_unraised","    clear_unraised","put_down keeps the silence watch"),
("__init__.py","    notices.release(hass, entry.entry_id)","    pass  #","no release at set-up"),
("__init__.py","        if final:\n            (await _async_lazy(hass, \"issues\")).put_down(hass, entry)","        if False:\n            pass","no put_down for a disabled entry"),
("pump_arbiter.py","        held.written[slot] = value, at\n","","hold: restamp dropped"),
("pump_arbiter.py","not_ahead(sent, now) or now\n","sent\n","hold: window one-sided"),
("supply_hold.py","not_ahead(held.cooling_returned, now)","held.cooling_returned","return_heating window"),
("whatif.py","and 0.0 <= utc_elapsed_seconds(now, held.last_at)","and utc_elapsed_seconds(now, held.last_at)","what-if window"),
("notifier.py","return {} if data.get(\"mode\") in SOLVING_MODES else None","return None","release forgotten"),
("legionella.py","    guard.clear_attempt_notices()\n    had_shown","    had_shown","cycle off keeps attempt notices"),
("coordinator.py","        self._spawn(self._learned.async_save())\n\n    # -- T5","\n    # -- T5","rescue not saved"),
("coordinator.py","\"dhw_in_demand_window\": params.dhw_enabled and ","\"dhw_in_demand_window\": ","window open without hot water"),
("thermal_learning.py","        learned.cop_health_cusum.load({})\n","","efficiency watch kept with no COP"),
("arbiter_record.py","and not held.retry and","and","ignored judged while in retry"),
]
for i,(f,a,b,name) in enumerate(M):
    if i%n!=k: continue
    s=open(C+f).read()
    if s.count(a)!=1: print("NOMATCH",s.count(a),name,flush=True); continue
    open(C+f,"w").write(s.replace(a,b))
    r={}
    for t in ("features_surface.py",):
        try:
            p=subprocess.run([sys.executable,"tests/"+t],cwd=T,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True,timeout=900)
            r=(p.returncode,[l.strip()[:150] for l in p.stdout.splitlines() if "FAIL" in l][:2])
        except subprocess.TimeoutExpired: r="timeout"
    open(C+f,"w").write(s)
    print("KILLED" if r[0] else "SURVIVES",name,r,flush=True)
P
touch $HOME/done-mut$k
