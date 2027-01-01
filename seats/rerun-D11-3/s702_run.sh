#!/bin/bash
# s7-02: runs both mutation harnesses into fresh files and prints the count from their TSVs
D=$HOME/rerun-D11-3; H=dev/audit/rounds/round13/D11/s7
rm -f "$D/R.tsv" "$D/P.tsv"
python3 $H/mutate.py --out "$D/R.tsv"; echo "mutate rc=$?"
python3 $H/prepr_sections.py --out "$D/P.tsv"; echo "prepr rc=$?"
python3 -I - <<'P'
import collections,os
D=os.environ["HOME"]+"/rerun-D11-3"
def c(f): return collections.Counter(l.split("\t")[2] for l in open(D+"/"+f).read().splitlines())
r=c("R.tsv"); p=c("P.tsv"); print("mutate",dict(r),"prepr",dict(p))
print(f"RESULT total_sites={sum(r.values())+sum(p.values())} sites")
print(f"RESULT free_sites={r['survived']+p['survived']+p['no-row']} sites")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0")
P
