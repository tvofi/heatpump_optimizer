import subprocess, sys, os
WT=os.path.expanduser("~/wt")
CF="custom_components/heatpump_optimizer/config_flow.py"
EC="custom_components/heatpump_optimizer/entry_config.py"
GF="custom_components/heatpump_optimizer/grid_fee.py"
NH="tests/nightly_ha.py"
M=[
 ("M1 window parse _whole->finite_float", EC, "_key(const.DEFAULT_PEAK_TARIFF_WINDOW, _whole)", "_key(const.DEFAULT_PEAK_TARIFF_WINDOW, finite_float)"),
 ("M2 grid row renderer -> str(cur.get)", CF, "_Computed(lambda cur, hass: grid_fee.peak_window_shown(cur))", "_Computed(lambda cur, hass: str(cur.get(CONF_PEAK_TARIFF_WINDOW, DEFAULT_PEAK_TARIFF_WINDOW)))"),
 ("M3 renderer drops int() normalisation", GF, "shown = str(int(minutes)) if minutes.is_integer() else \"\"", "shown = str(stored)"),
 ("M4 renderer fallback not default", GF, "return shown if shown in PEAK_WINDOW_OPTIONS else str(DEFAULT_PEAK_TARIFF_WINDOW)", "return shown"),
 ("M5 harness posts stored value", NH, "            value = row.default.of(current, None)\n", "            pass\n"),
]
rows=[("CONF_COMFORT_TEMP_DAY_WEEKEND","CONF_COMFORT_TEMP_DAY"),("CONF_COMFORT_TEMP_NIGHT_WEEKEND","CONF_COMFORT_TEMP_NIGHT"),("CONF_DAY_START_HOUR_WEEKEND","CONF_DAY_START_HOUR"),("CONF_DAY_END_HOUR_WEEKEND","CONF_DAY_END_HOUR"),("CONF_HOLIDAY_COMFORT_DAY","CONF_COMFORT_TEMP_DAY"),("CONF_HOLIDAY_COMFORT_NIGHT","CONF_COMFORT_TEMP_NIGHT"),("CONF_HOLIDAY_DAY_START_HOUR","CONF_DAY_START_HOUR"),("CONF_HOLIDAY_DAY_END_HOUR","CONF_DAY_END_HOUR")]
for own,wk in rows:
    M.append((f"C {own} reads weekday only", CF, f"cur.get({own}, cur.get({wk},", f"(lambda _x: _x)(cur.get({wk},"))
sel=sys.argv[1:] 
for i,(name,path,old,new) in enumerate(M):
    if sel and str(i) not in sel: continue
    p=os.path.join(WT,path); src=open(p).read()
    n=src.count(old)
    if n!=1: print(f"{name}: APPLY-FAIL count={n}"); continue
    open(p,"w").write(src.replace(old,new))
    try:
        r=subprocess.run([sys.executable,"tests/config_flow_steps.py"],cwd=WT,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True,timeout=600)
        out=r.stdout+r.stderr
        fails=[l for l in out.splitlines() if l.lstrip().startswith("FAIL")]
        tail=out.strip().splitlines()[-1] if out.strip() else ""
        print(f"{name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} | {tail}")
        for f in fails[:4]: print("    ",f[:220])
    finally:
        open(p,"w").write(src)
