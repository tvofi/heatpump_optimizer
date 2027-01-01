#!/bin/bash
# s7-02: runs both mutation harnesses into fresh files and prints the count from their TSVs
rm -f $HOME/rerun-D11-3/R.tsv $HOME/rerun-D11-3/P.tsv
python3 dev/audit/rounds/round13/D11/s7/mutate.py --out $HOME/rerun-D11-3/R.tsv; echo "mutate rc=$?"
python3 dev/audit/rounds/round13/D11/s7/prepr_sections.py --out $HOME/rerun-D11-3/P.tsv; echo "prepr rc=$?"
python3 -I - <<'P'
import collections,os
def c(f,i): return collections.Counter(l.split("\t")[i] for l in open(f).read().splitlines())
r=c("$HOME/rerun-D11-3/R.tsv",2); p=c("$HOME/rerun-D11-3/P.tsv",2); print("mutate",dict(r),"prepr",dict(p))
print(f"RESULT total_sites={sum(r.values())+sum(p.values())} sites")
print(f"RESULT free_sites={r['survived']+p['survived']+p['no-row']} sites")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0")
P
