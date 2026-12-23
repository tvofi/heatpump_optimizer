import sys
sys.path.insert(0,'dev/audit/rounds/round12/D6/s6')
import unitmap as U
txt={u:(l,t) for u,l,k,t in U.units()}
for r in (U.HERE/'LEDGER.tsv').read_text(encoding='utf-8').splitlines()[1:]:
    r=r.split('\t')
    if r[5] in ('false','stale') and 'de.json' not in r[0]:
        l,t=txt[r[0]]
        f=r[0].split('/')[-1]
        print(f"{f} L{l} {t!r}\n   finder: {r[6][:250]}")
