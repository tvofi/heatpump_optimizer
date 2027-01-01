"""Mutants of the changed lines on the sections this change adds to tests/features_actuation.py. usage: mut3.py <work tree at the head> <i> <of>"""
import sys,subprocess,os; from pathlib import Path
work,i,of=Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); D="custom_components/heatpump_optimizer/"
A,C,S=D+"pump_arbiter.py",D+"arbiter_record.py",D+"store_schema.py"
M=[("baseline",C,"",""),
("never often",C,"return at - self.often_from >= METER_EVERY and","return False and"),
("no run of reports asked",C,"at - self.often_from >= METER_EVERY and ",""),
("run strict",C,"at - self.often_from >= METER_EVERY","at - self.often_from > METER_EVERY"),
("last age not checked",C," and abs(age) <= METER_EVERY",""),
("last age strict",C,"abs(age) <= METER_EVERY","abs(age) < METER_EVERY"),
("a stamp ahead is fresh",C,"abs(age) <= METER_EVERY","age <= METER_EVERY"),
("gap strict",C,"abs(at - self.reported) > METER_EVERY","abs(at - self.reported) >= METER_EVERY"),
("gap not checked",C," or abs(at - self.reported) > METER_EVERY",""),
("gap signed",C,"abs(at - self.reported) > METER_EVERY","at - self.reported > METER_EVERY"),
("reported not kept",C,"        self.reported = at\n",""),
("no stamp is rare",C,"        if age is None:\n            return True\n","        if age is None:\n            return False\n"),
("3 min",C,"METER_EVERY = timedelta(minutes=2)","METER_EVERY = timedelta(minutes=3)"),
("heard ignored",A,"FEEDBACK_DOWN_K and heard else","FEEDBACK_DOWN_K else"),
("low not cleared on a pass",A,"lo=rec.w_c, hi=hi), False\n","lo=rec.w_c, hi=hi), rec.low\n"),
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
