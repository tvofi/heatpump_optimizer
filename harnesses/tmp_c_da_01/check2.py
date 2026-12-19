"""Existence checks against code for every claim unit of c_da_01: the text's key (issue, error, abort,
service, field, selector option, entity) is produced/registered by the code, and its placeholders are
supplied by the code. Run from worktree root; augments tmp_c_da_01/checks.json in place."""
import json,re,sys,glob,yaml
S=sys.argv[1]; T=S+'/tmp_c_da_01'
d=json.load(open(T+'/checks.json')); F=json.load(open(T+'/fields.json'))
P='custom_components/heatpump_optimizer/'
code=''.join(open(f).read() for f in glob.glob(P+'*.py'))
svc=yaml.safe_load(open(P+'services.yaml'))
def lit(s): return re.search(r'["\']'+re.escape(s)+r'["\']',code) is not None
def prefix_lit(key):
    parts=key.split('_')
    for n in range(len(parts)-1,0,-1):
        p='_'.join(parts[:n])
        if re.search(r'["\']'+re.escape(p)+r'["\']',code) and re.search(re.escape(p)+r'_\{|\}_\{|'+re.escape(p)+r'_["\']\s*\+',code+'') :
            return p
    return None
PH=re.compile(r'\{(\w+)\}')
for u,r in d.items():
    if r['kind']!='claim': continue
    parts=r['path'].split('/'); res=[]; ok=True
    top=parts[0]
    if top=='issues':
        k=parts[1]
        if lit(k): res.append(f'issue key "{k}" literal in code')
        else:
            p=prefix_lit(k)
            if p: res.append(f'issue key via f-string prefix "{p}_"')
            else: res.append(f'issue key "{k}" NOT in code'); ok=False
        for ph in set(PH.findall(r['da'])):
            if re.search(r'["\']'+ph+r'["\']\s*:|\b'+ph+r'\s*=',code): res.append(f'ph {ph} supplied')
            else: res.append(f'ph {ph} NOT supplied'); ok=False
    elif top=='options' and parts[1] in ('error','abort'):
        k=parts[2]
        if lit(k): res.append(f'{parts[1]} key "{k}" literal in code')
        else:
            p=prefix_lit(k); 
            if p: res.append(f'{parts[1]} key via prefix "{p}"')
            else: res.append(f'{parts[1]} key "{k}" NOT in code'); ok=False
    elif top=='options' and parts[1]=='step':
        st=parts[2]
        if len(parts)>=5 and parts[-2] in ('data','data_description'):
            k=parts[-1]
            if k in F:
                steps=[x['step'] for x in F[k]]
                res.append(f'field {k} on steps {steps}')
            elif lit(k): res.append(f'field {k} literal in code (dynamic step)')
            else: res.append(f'field {k} NOT in code'); ok=False
        else:
            res.append(f'step {st} ' + ('literal in code' if lit(st) or re.search(r'async_step_'+st+r'\b',code) else 'NOT in code'))
            if 'NOT' in res[-1]: ok=False
    elif top=='services':
        s=parts[1]
        if s not in svc: res.append(f'service {s} NOT in services.yaml'); ok=False
        else:
            res.append(f'service {s} in services.yaml')
            if len(parts)>=4 and parts[2]=='fields':
                f=parts[3]; fs=(svc[s] or {}).get('fields') or {}
                if f in fs: res.append(f'field {f} in schema'+(' required' if fs[f].get('required') else ' optional'))
                else: res.append(f'field {f} NOT in services.yaml'); ok=False
    elif top=='selector':
        sel,opt=parts[1],parts[3]
        found=any((x.get('options') or []) and opt in x['options'] for v in F.values() for x in v) or lit(opt)
        res.append(f'selector {sel} option {opt} '+('in code' if found else 'NOT in code')); ok=ok and found
    elif top=='entity':
        k=parts[2]
        res.append(f'entity translation_key {k} '+('in code' if lit(k) else 'NOT in code')); ok=ok and lit(k)
    r['exist']=res; r['exist_ok']=ok
json.dump(d,open(T+'/checks.json','w'),ensure_ascii=False,indent=0)
bad=[(u,r['exist']) for u,r in d.items() if r['kind']=='claim' and not r['exist_ok']]
for u,e in bad: print(u.split('#')[1], d[u]['path'], e)
print('exist failures',len(bad))
