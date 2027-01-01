"""D14-s1: D14.M3's pre-fix re-finds. Each class metric at the parent of the commit that fixed a listed instance, and at the baseline.
Metric: refound = arms whose metric is nonzero at the pre-fix parent and zero at the baseline.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/prefix_refind.py
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: refound=6 of 6 (exact). The perturbation is the tree itself: the fix removed.
Hooked: tariff:PeakTracker, ledger:coverage_factor/pro_rata_factor, price_model:PriceShapeLearner.fold, coordinator:_shutdown_process_pool,
  env_drift:merge_claim_file, the P8 surfaces of r11_money_currency_precedence.py. Exports go to a temp root. Machine: box B7. Counts only.
"""
import hdr, sys, os, subprocess, tempfile, re, concurrent.futures as cf
ROOT = os.getcwd(); HERE = os.path.dirname(os.path.abspath(__file__))
PRE = "import sys,os\nsys.path[:0]=['tests/hastub','tests','custom_components',%r]\nfrom datetime import datetime,timedelta,timezone\n" % HERE
ARMS = {
"N-period-rollover": ("adcb782bd1", """
from heatpump_optimizer import tariff as T
import dataclasses
f={x.name for x in dataclasses.fields(T.CapacityTariff)}
tf=T.CapacityTariff(**{k:v for k,v in dict(price_per_kw=50.,enabled=True,window_minutes=60,peaks_averaged=1).items() if k in f})
tr=T.PeakTracker()
for h in range(3): tr.observe(datetime(2026,1,31,21)+timedelta(hours=h), 9. if h==2 else 2., tf)
tr.observe(datetime(2026,2,1,0), 2., tf)
print('METRIC', int(9. not in list(getattr(tr,'closed_peaks',[]))))"""),
"N-partial-window-extrapolation": ("da9c3582a3", """
from heatpump_optimizer import ledger as L
import inspect
now=datetime(2026,2,1,0,15,tzinfo=timezone.utc); meta={getattr(L,'SETTLED_HOURS_META','settled_hours'):{'sum':.25,'count':1}}
g=getattr(L,'coverage_factor',None); v=g(meta,now) if g else L.pro_rata_factor(now)
print('METRIC', int(v is not None)); print('factor',v)"""),
"N-unbounded-retention": ("05e00fb4ce", """
from heatpump_optimizer import price_model as pm
def n(d):
    L=pm.PriceShapeLearner()
    for i in range(d):
        t=datetime(2022,1,1,tzinfo=timezone.utc)+timedelta(days=i); L.fold([{'total':1+.5*h/24,'starts_at':(t+timedelta(hours=h)).isoformat()} for h in range(24)])
    return len(L.days_seen)
a,b=n(200),n(400); print('METRIC', int(b>a)); print(a,b)"""),
"N-reap-lock": ("1c4d70fdd", """
import io,threading,ast
from heatpump_optimizer import coordinator as cm
src=open(%r).read(); ns=dict(_g511_io=io,_f15_threading=threading,_f15_cmod=cm)
for x in ast.parse(src).body:
    if getattr(x,'name','') in ('_F15WorkerHandle','_f15_reap_under_solve'): exec(ast.get_source_segment(src,x),ns)
print('METRIC', int(not ns['_f15_reap_under_solve']()[0]))""" % os.path.join(ROOT, "tests/features.py")),
"N-stamp-claim-conflict": ("cad31dde12", """
import env_drift as E
T=lambda v,*c:'# Scenarios this branch deliberately moves, one name per line.\\n#\\n# claims-for: %s\\n'%v+''.join(x+'\\n' for x in c)
print('METRIC', int(E.merge_claim_file(T('6.3.16','a_b # held'),T('6.3.16','a_b # held','away_mode # new'),T('6.3.17')) is None))"""),
"P8": ("da9c3582a3", None)}
def one(job):
    name, ref = job; fix, code = ARMS[name]
    with tempfile.TemporaryDirectory() as t:
        if ref == "pre":
            ar = subprocess.Popen(["git","archive",fix+"^","custom_components","tests","tools","VERSION"], stdout=subprocess.PIPE); subprocess.run(["tar","x","-C",t], stdin=ar.stdout, check=True); ar.wait(); cwd = t
        else: cwd = ROOT
        if code is None: cmd = [sys.executable, os.path.join(ROOT, "dev/audit/harnesses/r11_money_currency_precedence.py")]; run = cwd
        else: cmd = [sys.executable, "-c", PRE + code]; run = cwd
        p = subprocess.run(cmd, cwd=run, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": os.path.join(cwd,"tests/hastub")})
        m = re.search(r"METRIC (\d+)|RESULT money_seams=(\d+)", p.stdout)
        return name, ref, int(m.group(1) or m.group(2)) if m else None, (p.stderr[-300:] if not m else p.stdout.strip()[-60:])
r = {}
with cf.ThreadPoolExecutor(3) as ex:
    for n, ref, v, note in ex.map(one, [(n, x) for n in ARMS for x in ("pre","base")]): r[n, ref] = v; print("SEAM", n, ref, v, note.replace("\n", " ")[:300], flush=True)
print(f"RESULT refound={sum(bool(r[n,'pre']) and r[n,'base']==0 for n in ARMS)} arms of {len(ARMS)}"); hdr.tail()
