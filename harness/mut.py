"""Mutants of the repair, each in its own copy of the head tree, 4 at a time; tests/features.py up to the end of the added checks names the kills."""
import subprocess,sys,shutil,os,re,concurrent.futures as cf
H=os.path.expanduser("~"); A="custom_components/heatpump_optimizer/away.py"; C="custom_components/heatpump_optimizer/coordinator.py"
M={
"null":None,
"m1-unwired":(C,"away_mode.with_tank_recovery(replace(resolved, migrated_helpers=written.migrated_helpers), self._thermal_model, ctx._current_state)","replace(resolved, migrated_helpers=written.migrated_helpers)"),
"m2-bands-ignore-flag":(A,"if not (state.recovery_active or state.dhw_recovery_active):","if not state.recovery_active:"),
"m3-no-margin":(A,"tank_recovery_hours(model, thermal_state) + RECOVERY_MARGIN_HOURS))","tank_recovery_hours(model, thermal_state)))"),
"m4-no-reheat":(A,"tank_recovery_hours(model, thermal_state) + RECOVERY_MARGIN_HOURS))","RECOVERY_MARGIN_HOURS))"),
"m5-no-return-counts":(A,"dhw_recovery_active=left is not None and left <= (","dhw_recovery_active=left is None or left <= ("),
"m6-no-hot-guard":(A,"    if not heat > 0.0:\n        return 0.0\n","    heat = abs(heat)\n"),
"m7-no-dhw-guard":(A,"    if not p.dhw_enabled:\n        return 0.0\n    store","    store"),
"m8-cop-one":(A,"max(float(model.compute_cop_dhw(thermal_state.outdoor_temperature, floor)), 1.0)","1.0"),
"own1-tap-frame":(A,"floor = store.store_temp_for_tap(p.dhw_min_temp)\n    heat","floor = p.dhw_min_temp\n    heat"),
"own2-no-cap":(A,"return min(MAX_RECOVERY_HOURS, power_for_heat_kw(p, cop, heat) / max(float(p.max_electrical_power), 1e-3))","return power_for_heat_kw(p, cop, heat) / max(float(p.max_electrical_power), 1e-3)"),
"own3-setpoint-floor":(A,"store.store_temp_for_tap(p.dhw_min_temp)\n    heat","store.store_temp_for_tap(p.dhw_setpoint)\n    heat"),
}
def go(n):
    t=f"{H}/mut/{n}"; shutil.rmtree(t,ignore_errors=True)
    shutil.copytree(f"{H}/head",t,ignore=shutil.ignore_patterns(".git","node_modules","dev"))
    if M[n]:
        f,a,b=M[n]; s=open(f"{t}/{f}").read(); assert s.count(a)==1,(n,s.count(a)); open(f"{t}/{f}","w").write(s.replace(a,b))
    L=open(f"{t}/tests/features.py").read().split('R.section("Two-hour boost overlays")')[0]; open(f"{t}/tests/cut.py","w").write(L+'\nsys.exit(R.close("CUT"))\n')
    r=subprocess.run([sys.executable,"tests/cut.py"],cwd=t,capture_output=True,text=True,env={**os.environ,"PYTHONPATH":"tests/hastub:custom_components:tests","OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"})
    o=r.stdout+r.stderr; k=[l.strip()[:170] for l in o.splitlines() if re.search(r"FAIL|Traceback|Error:",l)]
    return n,r.returncode,k[:6]
with cf.ThreadPoolExecutor(2) as ex:
    for n,rc,k in ex.map(go,M): print("MUT",n,"rc",rc,"KILLED" if rc else "survives",k,flush=True)
