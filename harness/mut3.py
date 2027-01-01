"""Round 3 mutants on the sections this change adds to tests/features_actuation.py. usage: mut3.py <work tree at the head> <i> <of>"""
import sys,subprocess,os; from pathlib import Path
work,i,of=Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); D="custom_components/heatpump_optimizer/"
A,C,S=D+"pump_arbiter.py",D+"arbiter_record.py",D+"store_schema.py"
M=[("baseline",C,"",""),
("side: last kept whatever its depth",C,"last if deepest <= last < level else under","last if last < level else under"),
("depth not checked on the kept value",C,"out = kept if deepest <= kept < level else out","out = kept if kept < level else out"),
("floor does not outrank",C,"kept = max(floor, last","kept = max(0.0, last"),
("low read also at the water",C,"self.low = gap_k > 0.0 and out < level","self.low = gap_k > 0.0 and out <= level"),
("low without a gap",C,"self.low = gap_k > 0.0 and out < level","self.low = out < level"),
("raise after 5 min",C,"timedelta(minutes=8), 0.3","timedelta(minutes=5), 0.3"),
("raise at 0.2 kW",C,"timedelta(minutes=8), 0.3","timedelta(minutes=8), 0.2"),
("raise clock not reset",C,"since, self.raise_at = self.raise_at or now, None","since = self.raise_at = self.raise_at or now"),
("gap full hysteresis",C,"hyst_k - SENSOR_STEP_K / 2 if","hyst_k if"),
("gap where the step is the hysteresis",C,"if hyst_k > max(step_k, SENSOR_STEP_K)","if hyst_k >= max(step_k, SENSOR_STEP_K)"),
("unread gap 1.5 K",C,"return 0.0 if barred else SENSOR_STEP_K","return 0.0 if barred else 1.5 * SENSOR_STEP_K"),
("bar 12 h",C,"LOW_STOP_FOR = timedelta(days=1)","LOW_STOP_FOR = timedelta(hours=12)"),
("bar for a clock behind",C,"timedelta(0) <= now - self.low_stop < LOW_STOP_FOR","now - self.low_stop < LOW_STOP_FOR"),
("stop at once",C,"STOPPED_FOR = timedelta(minutes=2)","STOPPED_FOR = timedelta(0)"),
("bar not stored",C,'"low_stop": held.low_stop and held.low_stop.isoformat(),','"low_stop": None,'),
("start programme 1 min",A,"FEEDBACK_START_RUN = timedelta(minutes=3)","FEEDBACK_START_RUN = timedelta(minutes=1)"),
("a stop keeps the value",A,"rec.sent_c = rec.loop_c = None","rec.sent_c = None"),
("outage teaches",A,"rec.ask_k = None  # the pump gets no target","pass  # the pump gets no target"),
("unplanned: never below is lost",A,"max(lowest, held.fitted_c or lowest)","(held.fitted_c or lowest)"),
("unplanned also in comfort",A," and inp.mode in SOLVING_MODES and not boosted"," and not boosted"),
("unplanned also on a boost",A," and inp.mode in SOLVING_MODES and not boosted"," and inp.mode in SOLVING_MODES"),
("unplanned keeps nothing",A,"        held.fitted_c = space\n","        pass\n"),
("fine step gets a gap",A,"if step > FEEDBACK_DOWN_K else 0.0","if step > 0.0 else 0.0"),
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
