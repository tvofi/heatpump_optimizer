"""Round 3 mutants on the #5064 section of tests/features_actuation.py (slice.py cuts it; the whole file is green at the head in the gate). usage: mut3.py <repo> <workdir> <n> <of>"""
import sys,subprocess,shutil,os,re; from pathlib import Path
repo,work,i,of=sys.argv[1],Path(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); D="custom_components/heatpump_optimizer/"
A,C=D+"pump_arbiter.py",D+"arbiter_record.py"
M=[("baseline",A,"",""),
("sensor step 2 K",C,"SENSOR_STEP_K = 1.0","SENSOR_STEP_K = 2.0"),("sensor step 0.5 K",C,"SENSOR_STEP_K = 1.0","SENSOR_STEP_K = 0.5"),
("stopped after 1 min",C,"STOPPED_FOR = timedelta(minutes=2)","STOPPED_FOR = timedelta(minutes=1)"),("stopped after 3 min",C,"STOPPED_FOR = timedelta(minutes=2)","STOPPED_FOR = timedelta(minutes=3)"),
("barred 2 days",C,"LOW_STOP_FOR = timedelta(days=1)","LOW_STOP_FOR = timedelta(days=2)"),("barred 12 h",C,"LOW_STOP_FOR = timedelta(days=1)","LOW_STOP_FOR = timedelta(hours=12)"),
("raise after 4 min",C,"timedelta(minutes=8), 0.3","timedelta(minutes=4), 0.3"),("raise at 0.2 kW",C,"timedelta(minutes=8), 0.3","timedelta(minutes=8), 0.2"),("raise at 0.5 kW",C,"timedelta(minutes=8), 0.3","timedelta(minutes=8), 0.5"),
("held value may be over the water",C,"deepest <= last < level else under","deepest <= last else under"),("always the step under",C,"last if deepest <= last < level else under","under"),
("floor ignored",C,"kept = max(floor, last","kept = max(-99.0, last"),("too deep a step kept",C,"out = kept if deepest <= kept < level else out","out = kept"),
("low never marked",C,"self.low = gap_k > 0.0 and out < level","self.low = False"),("low also over the water",C,"self.low = gap_k > 0.0 and out < level","self.low = gap_k > 0.0"),
("read: no margin",C,"hyst_k - SENSOR_STEP_K / 2 if","hyst_k if"),("read: step not resolved",C,"hyst_k > max(step_k, SENSOR_STEP_K)","hyst_k > SENSOR_STEP_K"),
("bar also when read",C,"        if hyst_k is None:\n            barred = self.low_stop is not None and timedelta(0) <= now - self.low_stop < LOW_STOP_FOR\n            return","        barred = self.low_stop is not None and timedelta(0) <= now - self.low_stop < LOW_STOP_FOR\n        if hyst_k is None or barred:\n            return"),
("stop not saved",C,'"low_stop": held.low_stop and held.low_stop.isoformat(),','"low_stop": None,'),
("loop value kept over a stop",A,"rec.sent_c = rec.loop_c = None","rec.sent_c = None"),("start run 1 min",A,"FEEDBACK_START_RUN = timedelta(minutes=3)","FEEDBACK_START_RUN = timedelta(minutes=1)"),
("fine step takes the coarse path",A,"if step > FEEDBACK_DOWN_K else 0.0","if step > 0.0 else 0.0"),("coarse from 0.5 K only",A,"if step > FEEDBACK_DOWN_K else 0.0","if step > 0.5 else 0.0"),
("offset learns while unavailable",A,"        rec.ask_k = None  # the pump gets","        pass  # the pump gets"),
("0 kW to the ceiling",A,"return space if lowest is None else min","return space if True else min"),("fitted value not kept",A,"        held.fitted_c = space\n","        pass\n"),("fitted under the lowest",A,"max(lowest, held.fitted_c or lowest)","held.fitted_c or lowest")]
for k,(name,f,a,b) in enumerate(M):
    if k%of!=i: continue
    s=(work/f).read_text(); assert not a or s.count(a)==1,(name,s.count(a))
    (work/f).write_text(s.replace(a,b) if a else s)
    try: r=subprocess.run([sys.executable,"tests/_slice.py"],cwd=work,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True); o=r.stdout+r.stderr
    finally: (work/f).write_text(s)
    bad=[l.strip().replace(str(work),"")[:150] for l in o.splitlines() if "FAIL" in l or "Error" in l]
    print(f"{name}: ok {o.count(chr(32)+chr(32)+"ok ")}, rc {r.returncode}, failing checks {len(bad)}",*bad[:3],sep="\n    ",flush=True)
