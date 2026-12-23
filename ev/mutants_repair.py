"""Reviewer's mutants of the repair. Usage: mutants_repair.py <repo> <head> <workdir>"""
import subprocess, sys, os, concurrent.futures as F
REPO, HEAD, WORK = sys.argv[1:4]
P="custom_components/heatpump_optimizer/"
BD,FS,EN="block_duty","features_surface","entities"
CF="config_flow_steps"
M=[
("inert brackets","supply_hold.py","    if reads_on is None or reads_on is value:","    if (reads_on is None) or (reads_on is value):",BD),
("_held_for main's rule","supply_hold.py","    reads_on = supply_on(inp)\n",'    _s = getattr(supply_switch(inp), "state", None)\n    reads_on = None if _s in (None, "unknown", "unavailable") else _s != "off"\n',BD),
("_held_for bare parse_bool","supply_hold.py","    reads_on = supply_on(inp)\n",'    from .inputs import parse_bool\n    reads_on = parse_bool(getattr(supply_switch(inp), "state", None))\n',BD),
("reads_on climate as flag","inputs.py",'    return token != "off" if str(entity_id or "").startswith("climate.") else parse_bool(token)','    return parse_bool(token)',BD),
("reads_on unavailable is a mode","inputs.py",'    if token in _INVALID_STATES:\n        return None\n    return token != "off" if','    return token != "off" if',BD),
("frost gate == off","frost_hold.py","    if supply_on(inp) is False:",'    if getattr(supply_switch(inp), "state", None) == "off":',BD),
("block mark == on","supply_hold.py","switch_on=supply_on(inp)",'switch_on=getattr(supply_switch(inp), "state", None) == "on"',BD),
("_pump_off == off","pump_arbiter.py","    off = supply_on(inp) is False",'    off = getattr(supply_switch(inp), "state", None) == "off"',BD),
("cut-off cuts any mode","early_cutoff.py",'parse_bool(getattr(switch, "state", None)) is not True','getattr(switch, "state", None) in (None, "off", "unknown", "unavailable")',BD),
("cut-off back to main's == on","early_cutoff.py",'parse_bool(getattr(switch, "state", None)) is not True','getattr(switch, "state", None) != "on"',BD),
("wood volume parse finite_float","entry_config.py","_key(const.DEFAULT_WOOD_TANK_VOLUME, _nonzero_number)","_key(const.DEFAULT_WOOD_TANK_VOLUME, finite_float)",FS),
("nominal COP parse finite_float","entry_config.py","_key(const.DEFAULT_HEAT_PUMP_COP_NOMINAL, _nonzero_number)","_key(const.DEFAULT_HEAT_PUMP_COP_NOMINAL, finite_float)",FS),
("setup view volume raw","topology.py",'EntryConfig.from_mapping(config).wood_tank_volume','config.get("wood_tank_volume")',FS),
("away temperature raw","away.py","away_temperature=parsed.away_temperature",'away_temperature=config.get("away_temperature")',FS),
("silent spec raw","quiet_windows.py",'parsed.quiet_silent_windows,','config.get("quiet_silent_windows"),',FS),
("comfort ceiling raw","thermal_model.py","parsed.max_temperature",'config.get(const.CONF_MAX_TEMP)',FS),
("numeric table via EntryConfig","thermal_model.py","values = cls._tabled_values(config)","values = cls._tabled_values({**config, **{k: getattr(parsed, k) for k in config if hasattr(parsed, k)}})",FS),
("presets ratio raw","presets.py","EntryConfig.from_mapping(current).upper_floor_area_ratio","current.get('upper_floor_area_ratio')",CF),
("scenario source raw","scenario_offer.py","source, template = parsed.scenario_source, parsed.scenario_template","source, template = str(merged.get(c.CONF_SCENARIO_SOURCE) or 'x'), parsed.scenario_template",CF),
]
def run(a):
    i,(n,f,o,w,s)=a; d=f"{WORK}/{i}"
    subprocess.run(["git","-C",REPO,"worktree","add","-q","--detach",d,HEAD],check=True)
    p=f"{d}/{P}{f}"; t=open(p).read(); c=t.count(o)
    try:
        if c<1: return f"NOSITE {n}"
        open(p,"w").write(t.replace(o,w,1))
        r=subprocess.run([sys.executable,f"tests/{s}.py"],cwd=d,capture_output=True,text=True,env={**os.environ,"PYTHONPATH":"tests/hastub"})
        fails=[l.strip()[:170] for l in (r.stdout+r.stderr).splitlines() if l.lstrip().startswith("FAIL") or "Error" in l]
        return f"{'KILLED' if r.returncode else 'SURVIVED'} {n} by {s} sites={c} {fails[:2]}"
    finally: subprocess.run(["git","-C",REPO,"worktree","remove","--force",d])
if __name__=="__main__":
    with F.ThreadPoolExecutor(2) as x:
        for l in x.map(run,[(i,m) for i,m in enumerate(M) if len(sys.argv)<5 or m[4]==sys.argv[4]]): print(l,flush=True)
