import os,re,shutil,subprocess,sys
H=os.path.expanduser("~"); R=os.getcwd(); A="away.py"; C="coordinator.py"
M={"null":None,
"no-share":(A,"    heat += charge_below_kw(p, heat)","    heat += 0.0"),
"no-exchanger":(A,"floor = store.store_temp_for_tap(p.dhw_min_temp)\n    heat","floor = p.dhw_min_temp\n    heat"),
"literal-inverse":(A,"power_for_heat_kw(p, cop, heat) /","float(_dap(p, floor, 0.0, store.capacity_kwh_per_c * (floor - float(thermal_state.dhw_temperature)) / cop, cop)) /"),
"no-hold":(A,"(held.dhw_recovery_active and held.return_time == state.return_time)\n        or left","left"),
"hold-any-return":(A,"held.dhw_recovery_active and held.return_time == state.return_time","held.dhw_recovery_active"),
"hold-unstarted":(A,"held.dhw_recovery_active and held.return_time == state.return_time","held.return_time == state.return_time"),
"hold-without-return":(A,"left is not None and (\n","(left is not None or held.dhw_recovery_active) and (\n"),
"and-for-or":(A,"        or left <= tank","        and left <= tank"),
"wrong-held":(C,"ctx._current_state, written)","ctx._current_state, resolved)"),
"cmp-bound":(A,"or left <= tank","or left < tank"),
"del-share":(A,"    heat += charge_below_kw(p, heat)","    pass"),
"del-left":(A,"    left = state.hours_until_return\n    return replace(state, dhw_rec","    pass\n    return replace(state, dhw_rec"),
"del-live":(C,"            self._away_state = away_mode.with_tank_recovery(","            _ = away_mode.with_tank_recovery("),
"no-24h":(A,"return min(MAX_RECOVERY_HOURS, power_for_heat_kw(p, cop, heat) / max(float(p.max_electrical_power), 1e-3))","return power_for_heat_kw(p, cop, heat) / max(float(p.max_electrical_power), 1e-3)"),
"no-power-floor":(A,"/ max(float(p.max_electrical_power), 1e-3)","/ float(p.max_electrical_power)"),
"no-cop-floor":(A,"cop = max(float(model.compute_cop_dhw(thermal_state.outdoor_temperature, floor)), 1.0)","cop = float(model.compute_cop_dhw(thermal_state.outdoor_temperature, floor))"),
"no-dhw-guard":(A,"    if not p.dhw_enabled:\n        return 0.0\n    store","    store"),
"heat-guard-off":(A,"    if not heat > 0.0:","    if False:"),
"bands-guard-off":(A,"    if not (state.recovery_active or state.dhw_recovery_active):","    if False:"),
"boolop":(A,"held.dhw_recovery_active and held.return_time ==","held.dhw_recovery_active or held.return_time =="),
"always-24h":(A,"return min(MAX_RECOVERY_HOURS, power_for_heat_kw(p, cop, heat) / max(float(p.max_electrical_power), 1e-3))","return MAX_RECOVERY_HOURS"),
"return-del":(A,"return min(MAX_RECOVERY_HOURS, power_for_heat_kw(p, cop, heat) / max(float(p.max_electrical_power), 1e-3))","pass"),
"no-margin":(A,"thermal_state) + RECOVERY_MARGIN_HOURS)","thermal_state))"),
}
T=H+"/mt"; shutil.rmtree(T,ignore_errors=True); os.makedirs(T)
for d in ("custom_components","tests"): shutil.copytree(f"{R}/{d}",f"{T}/{d}",ignore=shutil.ignore_patterns("__pycache__","node_modules"))
for n,m in M.items():
    if len(sys.argv)>1 and n not in sys.argv[1:]: continue
    if m:
        f=f"{T}/custom_components/heatpump_optimizer/{m[0]}"; o=open(f).read(); assert o.count(m[1])==1,(n,o.count(m[1]))
        x=o.replace(m[1],m[2])
        if "_dap" in x: x=x.replace("import charge_below_kw,","import dhw_added_power_kw as _dap, charge_below_kw,")
        open(f,"w").write(x)
    r=subprocess.run([sys.executable,"-B",H+"/cut.py"],cwd=T,capture_output=True,text=True,env={**os.environ,"PYTHONPATH":"tests/hastub:tests:custom_components"})
    print(n,"rc",r.returncode,[l.strip()[5:90] for l in (r.stdout+r.stderr).splitlines() if re.search("FAIL #|FAIL null|Error",l)],flush=True)
    if m: open(f,"w").write(o)
