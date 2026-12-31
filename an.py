import json, os, statistics as st, sys
H=os.path.expanduser('~'); fx=sys.argv[1]
R=[json.loads(l) for l in open(f'{H}/r/{fx}.jsonl')]
bad=[r for r in R if 'cpu_ratio' not in r]
print('runs',len(R),'failed',len(bad))
by={}
for r in R:
    if 'cpu_ratio' in r: by.setdefault(r['tree'],{})[r['round']]=r
M=('cpu_ratio','loop_cpu_ratio','peak_kib','ref_ms','loop_ref_ms')
print('| tree | n | '+' | '.join(M)+' |'); print('|---'*7+'|')
for t in ['M','H','S','HS','M2']:
    if t not in by: continue
    v=[by[t][k] for k in sorted(by[t])]
    print(f'| {t} | {len(v)} | '+' | '.join(f"{st.median([x[m] for x in v]):.4g} ({min(x[m] for x in v):.4g}..{max(x[m] for x in v):.4g})" for m in M)+' |')
T={2:12.706,3:4.303,4:3.182,11:2.228}
def t975(n): return {1:12.706,2:4.303,3:3.182,4:2.776,5:2.571,6:2.447,7:2.365,8:2.306,9:2.262,10:2.228}[n-1]
# paired by round: mean difference with a t interval
print('\n| difference | metric | n | mean | 95% interval | median |'); print('|---'*6+'|')
derived=lambda r,m: r[m] if m!='cpu_ms' else r['cpu_ratio']*r['ref_ms']
for a,b in [('H','M'),('S','M'),('HS','M'),('M2','M'),('HS','H')]:
    ks=sorted(set(by.get(a,{}))&set(by.get(b,{})))
    for m in ('cpu_ratio','cpu_ms','loop_cpu_ratio','peak_kib'):
        d=[derived(by[a][k],m)-derived(by[b][k],m) for k in ks]
        if len(d)<2: continue
        mu=st.mean(d); h=t975(len(d))*st.stdev(d)/len(d)**.5
        print(f'| {a}-{b} | {m} | {len(d)} | {mu:+.4g} | {mu-h:+.4g} .. {mu+h:+.4g} | {st.median(d):+.4g} |')
