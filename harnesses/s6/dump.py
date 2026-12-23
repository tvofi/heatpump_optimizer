import sys
sys.path.insert(0,'dev/audit/rounds/round12/D6/s6')
import unitmap as U
km={u:(k,t) for u,k,t in U.keyed_units()}
rows=[r.split('\t') for r in (U.HERE/'LEDGER.tsv').read_text(encoding='utf-8').splitlines()[1:]]
for r in rows:
    if r[5] in ('false','stale'):
        k,t=km.get(r[0],('?','?'))
        f=r[0].split('#')[0].rsplit('/',1)[-1]
        print(f"{f}#{r[0].split('#')[1]} L{r[1]} [{k}] {t!r}")
