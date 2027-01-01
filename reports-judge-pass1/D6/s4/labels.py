"""Metric: card labels (health.input_*, setup.page_*, advisor.step_* paths), placeholders and numbers that differ from the
integration's own translations, or from the English text, in six languages. Expected: 1 placeholder difference (sv), 0 labels.
Run: node dev/audit/rounds/round13/D6/s4/dump_strings.mjs $TMPDIR/strings.json; python3 dev/audit/rounds/round13/D6/s4/labels.py $TMPDIR/strings.json
Hooks: heatpump-optimizer-card.js:STRINGS (from the running module), translations/*.json."""
import json,os,re,sys
s=json.load(open(sys.argv[1]));en=s['en']
T='custom_components/heatpump_optimizer/translations/'
tr={l:json.load(open(T+l+'.json')) for l in s}
ph=lambda t:sorted(set(re.findall(r'\{(\w+)\}',t)))
num=lambda t:sorted(re.findall(r'\d+',re.sub(r'\{\w+\}|&nbsp;','',t)))
for l in s:
    for k,v in en.items():
        t=s[l][k]
        if not isinstance(v,str): continue
        if ph(v)!=ph(t): print('PH',l,k,ph(v),ph(t))
        if num(v)!=num(t): print('NUM',l,k,num(v),num(t))
def steps(l):
    o=tr[l]['options']['step'];c=tr[l]['config']['step'];lab={};
    for st,d in {**c,**o}.items():
        for g in [d]+list(d.get('sections',{}).values()):
            for k,v in g.get('data',{}).items(): lab.setdefault(k,set()).add(v)
    ti={st:d.get('title') for st,d in o.items()}
    menus={v for d in o.values() for v in d.get('menu_options',{}).values()}
    return lab,ti,menus
for l in s:
    lab,ti,menus=steps(l)
    for k in en:
        t=s[l][k]
        if k.startswith('health.input_') and k.endswith('_entity'):
            e=k[13:]
            if t not in {re.sub(r' \((optional|valfri\w*|valgfri\w*|valinnai\w*)\)$','',x) for x in lab.get(e,set())}: print('LAB',l,e,'| card:',t,'| tr:',lab.get(e))
        if k.startswith('setup.page_') and k!='setup.page_find_setting':
            st=k[11:]; 
            if t!=ti.get(st) or t not in menus: print('PAGE',l,st,'| card:',t,'| title:',ti.get(st),'| in menus',t in menus)
        if k.startswith('advisor.step_'):
            rest=t
            for m in sorted(menus,key=len,reverse=True): rest=rest.replace(m,'#')
            if not re.fullmatch(r'\w+( → #)+(, \w+ #( → #)+)?',rest): print('STEP',l,k,rest)
n=sum(1 for l in s for k in en if k.startswith(('health.input_','setup.page_','advisor.step_')))
print(f'RESULT labels_checked={n} count')
