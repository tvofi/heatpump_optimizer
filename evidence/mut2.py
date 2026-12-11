import subprocess, sys, os, shutil
WT=os.path.expanduser("~/wt"); F=os.path.join(WT,"custom_components/heatpump_optimizer/comfort_band.py")
orig=open(F).read(); L=orig.split("\n")
M={ "NULL":(None,None,None),
 "139_CMP":(139,"pair_night > pair_day","pair_night >= pair_day"),
 "148_CMP":(148,"pair_start >= pair_end","pair_start > pair_end"),
 "157_CMP_lo":(157,"pair_day < minimum","pair_day <= minimum"),
 "157_CMP_hi":(157,"pair_day > maximum","pair_day >= maximum"),
 "167_CMP_lo":(167,"pair_night < minimum","pair_night <= minimum"),
 "167_CMP_top":(167,"minimum <= COMFORT","minimum < COMFORT"),
 "169_CMP":(169,"pair_night > maximum","pair_night >= maximum"),
 "169_GUARD":(169,"if pair_night_low or pair_night > maximum:","if False:"),
 "215_GUARD":(215,"if night > day:","if False:"),
 "246_CMP_lo":(246,"day < minimum","day <= minimum"),
 "246_CMP_hi":(246,"day > maximum","day >= maximum"),
 "255_CMP_lo":(255,"night < minimum","night <= minimum"),
 "255_CMP_top":(255,"minimum <= COMFORT","minimum < COMFORT"),
}
try:
  for k,(ln,a,b) in M.items():
    if k not in sys.argv[1:]: continue
    src=list(L)
    if ln:
      assert a in src[ln-1],(k,src[ln-1]); src[ln-1]=src[ln-1].replace(a,b,1)
    open(F,"w").write("\n".join(src))
    r=subprocess.run([sys.executable,"tests/config_flow_steps.py"],cwd=WT,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True,timeout=300)
    fails=[l for l in (r.stdout+r.stderr).splitlines() if "FAIL" in l][:2]
    print(k, "KILLED" if r.returncode else "SURVIVED", "rc=%d"%r.returncode, "|", " ; ".join(fails)[:240], flush=True)
finally:
  open(F,"w").write(orig)
