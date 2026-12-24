import shutil, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
P="custom_components/heatpump_optimizer/"
pp,pr=P+"published_plan.py",P+"plan_rows.py"
M=[
(pp,'"dhw_reason": column(result.dhw_reasons)','"dhw_reason": column(result.space_reasons)'),
(pp,'"space_reason": column(result.space_reasons)','"space_reason": column(result.dhw_reasons)'),
(pp,'"room": column(result.room_temp_trajectory, 1)','"room": column(result.room_temp_trajectory)'),
(pp,'"upper": column(zones[0] if','"upper": column(zones[1] if'),
(pp,'"lower": column(zones[1] if zones is not None else None, 1)','"lower": column(zones[1] if zones is not None else None)'),
(pp,'"solar_gain": column(result.solar_gain_trajectory, fill=0.0)','"solar_gain": column(result.solar_gain_trajectory)'),
(pp,'"displace": column(result.displace_schedule, fill=0.0)','"displace": column(result.displace_schedule)'),
(pp,'column(result.price_known, fill=True)','column(result.price_known, fill=False)'),
(pp,'dhw_temp = column(result.dhw_temp_trajectory, 1)','dhw_temp = column(result.dhw_temp_trajectory)'),
(pp,'len(result.solar_gain_trajectory or result.timestamps)','n'),
(pp,'*(zones or ())','*()'),
(pp,'i < len(result.power_schedule) and ',''),
(pp,'    if "heat_source_price" in source_field:','    if False:'),
(pp,'"space_heat_price": space_heat','"space_heat_price": dhw_heat'),
(pp,'"dhw_temp_lo": lo','"dhw_temp_lo": hi'),
(pp,'plain_types(list(values[offset:offset + n]))','list(values[offset:offset + n])'),
(pp,'view(space, dhw, result.space_reasons, active[0])','view(space, space, result.space_reasons, active[0])'),
(pp,'view(dhw, space, result.dhw_reasons, active[1])','view(dhw, space, result.dhw_reasons, active[0])'),
(pp,'    if not n:\n        return {}','    if False:\n        return {}'),
(pr,'0.0 if d is None else d','d'),
(pr,'h["t"][:n]','h["t"]'),
(pr,'round(c, 1)','round(c, 2)'),
(pr,'"dhw_power": round(p, 2)','"dhw_power": p'),
(pr,'(untracked or c is not None)','True'),
(pr,'(untracked or c is not None)','c is not None'),
(pr,'if p is not None and','if'),
(pr,'round(float(v), 2)','round(float(v), 1)'),
(pr,'_two_decimals(h["space_power"])','h["space_power"]'),
(pr,'_two_decimals(h["dhw_temp"])','h["dhw_temp"]'),
(pr,'"space_plan": space_forecast','"space_plan": dhw_forecast'),
(pr,'"upper_temp": ut, "lower_temp": lt','"upper_temp": lt, "lower_temp": ut'),
]
def run(i):
    f,a,b=M[i]; d=f"mm/{i}"; shutil.copytree("mut",d,ignore=shutil.ignore_patterns("dev","docs","__pycache__",".git"))
    s=open(f"{d}/{f}").read(); n=s.count(a)
    if n!=1: return i,f"SITE COUNT {n}"
    open(f"{d}/{f}","w").write(s.replace(a,b))
    r=subprocess.run([sys.executable,"tests/section.py"],cwd=d,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True)
    fl=[l.strip()[5:95] for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
    return i,("SURVIVED" if r.returncode==0 else "killed: "+(fl[0] if fl else (r.stderr.strip().splitlines() or ["?"])[-1][:90]))
shutil.rmtree("mm",ignore_errors=True)
with ThreadPoolExecutor(3) as ex:
    for i,v in ex.map(run,range(len(M))): print(i,M[i][0].split("/")[-1],repr(M[i][1][:50]),"->",repr(M[i][2][:40]),v)
