"""Rewrite rows_c_da_01.tsv: behaviour claims get the beh_checks/errctx verdicts; untraced ones unverifiable."""
import json,sys,re,subprocess,os
S=sys.argv[1]; T=S+'/tmp_c_da_01'
d=json.load(open(T+'/checks.json')); beh=set(json.load(open(T+'/beh.json'))); F=json.load(open(T+'/fields.json'))
env=dict(os.environ,PYTHONPATH='tests/hastub:.')
out=subprocess.run(['python3',T+'/beh_checks.py'],capture_output=True,text=True,env=env).stdout
B=[l.split('\t') for l in out.splitlines() if l.count('\t')==2]
assert len(B)>200, 'beh_checks failed'
err={l.split('\t')[0]:l for l in subprocess.run(['python3',T+'/errctx.py',S],capture_output=True,text=True).stdout.splitlines()}
NC=[l.strip() for l in open(T+'/noclaim.txt') if l.strip()]
rows=[l.rstrip('\n').split('\t') for l in open(T+'/rows_v1.tsv')]
CB=f"PYTHONPATH=tests/hastub:. python3 {T}/beh_checks.py"
clean=lambda s:' '.join(str(s).replace('\t',' ').split())
cnt={}
for r in rows:
    u=r[0]
    if u in beh:
        c=d[u]; e=c['en']; p=c['path'].split('/')
        hits=[b for b in B if b[0] in e]
        if hits:
            oks=[b[1] for b in hits]
            v='false' if 'False' in oks else ('unverifiable' if 'None' in oks else 'true')
            r[3]=CB; r[4]=clean('; '.join(b[2] for b in hits))[:600]; r[5]=v
            r[6]='' if v=='true' else clean('; '.join(b[2] for b in hits if b[1]!='True'))
        elif p[0]=='options' and p[1] in ('error','abort') and p[2] in err and '\tNONE' not in err[p[2]]:
            r[3]=f"python3 {T}/errctx.py {S}"; r[4]=clean('raise site '+err[p[2]].split('\t',1)[1])[:600]; r[5]='true'; r[6]=''
        elif re.match(r'(On|Off) by default',e) and len(p)>=2 and p[-1] in F:
            dv=F[p[-1]][0]; want=e.startswith('On')
            ok=(dv['ecdefault'] is want) or (dv['default'] is want) or (not want and dv['default'] in (False,None) and dv['ecdefault'] in (False,None))
            r[3]=f"PYTHONPATH=tests/hastub:. python3 {T}/fields.py {T}/fields.json"; r[4]=f"_OPTION_FIELDS {p[-1]} default={dv['default']} EntryConfig default={dv['ecdefault']}"
            r[5]='true' if ok else 'false'; r[6]='' if ok else f"default is {dv['ecdefault']}"
        elif any(e.startswith(x) for x in NC):
            r[2]='no-claim'; r[3]=''; r[4]=''; r[5]='-'; r[6]=''
        else:
            r[5]='unverifiable'; r[6]='existence-only check; behaviour not traced: time'
    if '#7375b24fe4' in u:
        r[3]=f"python3 {T}/aperture_range.py ."; r[4]='RESULT false_rows=2: da states the learned scale ranges between a third (1/3) and double; code clamps np.clip(scale, SOLAR_APERTURE_MIN=0.3, SOLAR_APERTURE_MAX=2.0) (coordinator.py:9142, const.py:1268)'
        r[5]='false'; r[6]='The learned solar-gain scale is clamped to 0.3-2.0 times the configured value (SOLAR_APERTURE_MIN=0.3), not one third'
    cnt[r[5]]=cnt.get(r[5],0)+1
open(S+'/ledger/rows_c_da_01.tsv','w').write(''.join('\t'.join(x)+'\n' for x in rows))
print(len(rows),cnt)
