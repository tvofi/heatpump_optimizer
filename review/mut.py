"""Mutants of the cap against the designer's cap_check.py. Run from a copy of the prototype's tree."""
import subprocess, sys
F="custom_components/heatpump_optimizer/ledger.py"; keep=open(F).read(); L="min(comfort_sek, max(fewer_kwh + stored_sek, 0.0))"
assert keep.count(L)==1
for m in (L,"max(fewer_kwh + stored_sek, 0.0)","min(comfort_sek, fewer_kwh + stored_sek)","min(comfort_sek, max(fewer_kwh, 0.0))","min(comfort_sek, max(fewer_kwh - stored_sek, 0.0))","comfort_sek"):
    open(F,"w").write(keep.replace(L,m))
    r=subprocess.run([sys.executable,"-B","../cap_check.py"],capture_output=True,text=True)
    print(f"{m:55s} exit {r.returncode} FAIL {r.stdout.count('FAIL')}")
open(F,"w").write(keep)
