"""Mutants of the changed lines on the sections this change adds to tests/features_actuation.py. usage: mut3.py <work tree at the head> <i> <of>"""
import sys,subprocess,os; from pathlib import Path
work,i,of=Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); D="custom_components/heatpump_optimizer/"
A,C,S=D+"pump_arbiter.py",D+"arbiter_record.py",D+"store_schema.py"
M=[("baseline",C,"",""),
("gap bound not checked",C,"max(floor, level - gap_k) <= last < out","floor <= last < out"),
("floor does not outrank",C,"max(floor, level - gap_k) <= last < out","level - gap_k <= last < out"),
("gap bound strict",C,"max(floor, level - gap_k) <= last < out","max(floor, level - gap_k) < last < out"),
("kept though equal",C,"<= last < out and","<= last <= out and"),
("raise after 5 min",C,"timedelta(minutes=8), 0.3","timedelta(minutes=5), 0.3"),
("raise at 0.2 kW",C,"timedelta(minutes=8), 0.3","timedelta(minutes=8), 0.2"),
("over plan does not reset the clock",C,"since = now if short_kw < 0.0 else self.raise_at or now","since = self.raise_at or now"),
("clock kept over plan",C,"since if self.low and short_kw >= 0.0 else None","since if self.low else None"),
("clock kept when raised",C,"since if self.low and short_kw >= 0.0 else None","since if short_kw >= 0.0 else None"),
("gap full hysteresis",C,"hyst_k - SENSOR_STEP_K / 2 if","hyst_k if"),
("gap where the step is the hysteresis",C,"if hyst_k > max(step_k, SENSOR_STEP_K)","if hyst_k >= max(step_k, SENSOR_STEP_K)"),
("sensor step not read",C,"if hyst_k > max(step_k, SENSOR_STEP_K)","if hyst_k > step_k"),
("unread keeps 1 K",C,"        if hyst_k is None or self.low_stop is not None and","        if hyst_k is None: return SENSOR_STEP_K\n        if self.low_stop is not None and"),
("age not checked",A," and abs(age or _TICK) <= 2 * _TICK",""),
("age limit 3 min",A,"abs(age or _TICK) <= 2 * _TICK","abs(age or _TICK) <= 3 * _TICK"),
("age limit 1 min",A,"abs(age or _TICK) <= 2 * _TICK","abs(age or _TICK) <= 1 * _TICK"),
("age strict",A,"abs(age or _TICK) <= 2 * _TICK","abs(age or _TICK) < 2 * _TICK"),
("a stamp ahead is fresh",A,"abs(age or _TICK) <= 2 * _TICK","(age or _TICK) <= 2 * _TICK"),
("no stamp is stale",A,"abs(age or _TICK) <= 2 * _TICK","age is not None and abs(age) <= 2 * _TICK"),
("age of another entity",A,"EntryConfig.from_mapping(inp.config).heat_pump_power_entity)), now)","EntryConfig.from_mapping(inp.config).house_power_entity)), now)"),
("bar 12 h",C,"LOW_STOP_FOR = timedelta(days=1)","LOW_STOP_FOR = timedelta(hours=12)"),
("bar for a clock behind",C,"timedelta(0) <= now - self.low_stop < LOW_STOP_FOR","now - self.low_stop < LOW_STOP_FOR"),
("no bar at all",C," or self.low_stop is not None and timedelta(0) <= now - self.low_stop < LOW_STOP_FOR:",":"),
("bar not stored",C,'"low_stop": held.low_stop and held.low_stop.isoformat(),','"low_stop": None,'),
("bar not loaded",C,'held.low_stop = stored_instant(raw.get("low_stop"), dt_util.DEFAULT_TIME_ZONE)',"pass"),
("every stop bars",A,"    if rec.low:\n","    if True:\n"),
("no stop bars",A,"    if rec.low:\n","    if False:\n"),
("a later pass moves the stop",A,"held.low_stop, rec.low = now, False","held.low_stop = now"),
("start programme 1 min",A,"FEEDBACK_START_RUN = timedelta(minutes=3)","FEEDBACK_START_RUN = timedelta(minutes=1)"),
("no start programme",A," or now - rec.start < FEEDBACK_START_RUN",""),
("a stop keeps the value",A,"rec.sent_c = rec.loop_c = None","rec.sent_c = None"),
("low not cleared on a pass",A,"lo=rec.w_c, hi=hi), False\n","lo=rec.w_c, hi=hi), rec.low\n"),
("outage teaches",A,"rec.ask_k = None  # the pump gets no target","pass  # the pump gets no target"),
("unplanned: the lowest is lost",A,"max(lowest, held.fitted_c or lowest)","(held.fitted_c or lowest)"),
("unplanned over the map",A,"else min(space, max(lowest","else max(space, max(lowest"),
("unplanned also in comfort",A," and inp.mode in SOLVING_MODES and not boosted"," and not boosted"),
("unplanned also on a boost",A," and inp.mode in SOLVING_MODES and not boosted"," and inp.mode in SOLVING_MODES"),
("unplanned keeps nothing",A,"        held.fitted_c = space\n","        pass\n"),
("fine step gets a gap",A,"if step > FEEDBACK_DOWN_K and","if step > 0.0 and"),
]
sec="R13-HOTFIX-LIVE-1"
src=(work/"tests/features_actuation.py").read_text()
for k,(name,f,a,b) in enumerate(M):
    if k%of!=i: continue
    s=(work/f).read_text()
    if a and s.count(a)!=1: print("NOT FOUND",name,s.count(a),flush=True); continue
    (work/f).write_text(s.replace(a,b) if a else s)
    try: r=subprocess.run([sys.executable,sys.argv[4]],cwd=work,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True); o=r.stdout+r.stderr
    finally: (work/f).write_text(s)
    bad=[l.strip().replace(str(work),"")[:110] for l in o.splitlines() if "FAIL" in l or "Error" in l]
    print(f"{name}: ok {o.count(chr(32)+chr(32)+'ok ')}, rc {r.returncode}, failing {len(bad)}",*bad[:2],sep="\n    ",flush=True)
