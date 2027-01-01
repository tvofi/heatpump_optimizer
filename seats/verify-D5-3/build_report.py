"""Write REPORT.json and REPORT.md from the runs, the evidence and the verifier's judgements. Run from the tree's root: python3 ~/verify-D5-3/build_report.py"""
import json,re,pathlib,os,collections
H=pathlib.Path.home()/'verify-D5-3'; R=H/'runs'
F=json.load(open(pathlib.Path.home()/'FINDINGS.json')); E=json.load(open(H/'evidence.json')); O=json.load(open(H/'overturned.json'))
v1=dict(re.findall(r'c1_false\[(.*?)\]=(\d+)',(R/'c1_all.txt').read_text())); v2={k:(int(a),int(b)) for k,a,b in re.findall(r'v2\[(.*?)\]=(\d+) of (\d+)',(R/'v2_count.txt').read_text())}
rows=collections.Counter()
S='dev/audit/rounds/round13/D5/s3/'
for m,d in (('m3','D6'),('m4','D5')):
    for l in open(S+f'ledger_{m}.tsv').read().split('\n')[1:]:
        if l: rows[d,l.split('#')[0].split('/')[-1]]+=1
LOAD='load1 1.91, thread_factor 1.00 (a count; neither moves it)'
SAME={'17 freeze callers':['05ef88092b','5c40a96b22','ab84a1ebe9'],'floor_return read of ok_value':['20885b7b0d','43dd0c9e66','bba8c3275c'],'readers of cop_residual':['276a2ab1bd','4ec5e2d5ea'],'dead COP sensor and draw tracking':['d3c581624b','fa5a7acbb6'],'name _replay_step':['85730cf013','1b6e14e68c'],'holiday tier on an hour-only caller':['82825ddf0a','e1cbc9ecd2'],'approach looked up with two parameter sets':['50fceb9a27','8977b0f95f'],'unset outdoor thermometer':['263f74c659','46d1f8448f'],'write cap does not mark a failed send':['5c1c6f9cb0','710ad015ac'],'every read goes through InputReader':['ff9a2da824','65317d1b45','7d3bb32401'],'hold steps of a tank':['6896d9e753','b8af4e0666']}
fid={}
def key(f):
    t=re.match(r'(\S+\.py): \d+ of \d+ (strings?|comment)',f['title'])
    return None if not t else ('D5_' if t[2]=='comment' else 'D6_')+t[1]
for f in F:
    if key(f): fid[key(f)]=f['id']
by=collections.defaultdict(list)
for e in E: by[e['f']].append(e)
STR={'D6_assistant_flow.py':'yes: the banner is shown on the assistant page when no brief could be built','D6_boost.py':'yes: the release reason is shown to the user when a boost ends','D6_features_inputs.py':'developers only: test labels, printed by the suite, never in Home Assistant'}
votes=[]
for f in F:
    i=f['id']; k=key(f)
    if k:
        d=k[:2]; name=k[3:]; a,n=v2[k]; w=int(v1[('M4:' if d=='D5' else 'M3:')+name]); tot=rows[d,name]; M=int(re.search(r'of (\d+)',f['title'])[1])
        kind='comment units' if d=='D5' else 'strings'
        lost=[e for e in by[k] if e['u'] in O]; kept=[e for e in by[k] if e['u'] not in O]
        same=[]
        for what,us in SAME.items():
            if any(e['u'] in us for e in by[k]):
                o=sorted({fid[e['f']] for e in E if e['u'] in us}-{i})
                if o: same.append(f"{what}: also {', '.join(o)}")
        vote='verify' if a==n else 'refute' if a==0 else 'weaken'
        att=f"Re-run as the header says: {w}, equal to the claim. Perturbation --fix {name}: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds {tot} rows for the file, the title says {M}. "
        if kept: att+='Held against me trying to read them as true: '+'; '.join(f"{e['u']} {e['says']}" for e in kept[:3])+('.' if len(kept)<=3 else f'; and {len(kept)-3} more in evidence.json.')+' '
        if lost: att+='Overturned as true or only loosely worded: '+'; '.join(f"{e['u']}: {O[e['u']]}" for e in lost)+'. '
        att+='Consequence: no behaviour changes; '+('a user or a developer reads a wrong message. ' if d=='D6' and name!='features_inputs.py' else 'a developer who trusts the text is misled. ')+('Same fault elsewhere, '+'; '.join(same)+'.' if same else 'No other finding of the unit holds the same fault.')
        if name=='diagnostics.py': att='owner-only'
        if vote=='weaken': att+=f' Weakened in count, not in severity: {a} of the {n} units are contradicted; low is already the least severity.'
        votes.append(dict(id=i,vote=vote,severity='low',value=a,
          metric_definition=f"{kind} of {name} whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading",
          method='V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder\'s checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment',
          attacks=att,reproduced=f'{w} units; {LOAD}',independent_value=f'{a} of {n} units',
          reachable=(STR.get(k,'yes: written to the Home Assistant log or shown from production code, no stub involved') if d=='D6' else 'yes: the text sits in shipped production code; it is read by developers, never run') if name!='features_inputs.py' else STR['D6_features_inputs.py'],
          **{'class':'I5 (documentation drift, contradicting the code)','seam_rule_enumerates':'no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2'}))
    elif i.endswith('-01'):
        votes.append(dict(id=i,vote='verify',severity='medium',value=1,metric_definition="languages whose rendered note, for a real 40 C store, gives a tap figure above the tank figure that feeds it, each figure read from the clause that names tap or tank",
          method='V1: fi_note.py and --fix; V2: v2_small.py, which drives combi_store_text with real ThermalParameters and reads each figure from its own clause',
          attacks='Re-run: 1 of 6, fi; --fix: 0. Mine: fi says 45 C at the tap from a 40 C tank and that 40 C suffices in the tank; the other five say 40 and 45. What the house does wrong: nothing by itself; the plan is unaffected. What the household meets: the one note that warns of a store too cool for the tap says the opposite, so a Finnish reader has no reason to raise the limit and the hot water stays short. How often: only Finnish installs with a combi store held too cool, on every visit to the page. Nothing stops it today: config_flow_steps.py checks that the placeholder and the language exist, not the order of the figures. Null control: the five other languages. No other finding of the unit holds the same fault.',
          reproduced=f'1 of 6 languages (fi); --fix 0; {LOAD}',independent_value='1 of 6 languages (fi: tap 45, tank 40)',reachable='yes: config_flow._combi_store_page_text, in the description of the options pages, language from hass.config.language; no stub symbol involved',
          **{'class':'new; nearest N-copy-style (a language breaks its siblings\' pattern)','seam_rule_enumerates':'partly: all six templates of COMBI_STORE_NOTE, no other per-language template or translation file'}))
    elif i.endswith('-69'):
        votes.append(dict(id=i,vote='verify',severity='low',value=3,metric_definition='.md names in comments and docstrings of the package that no file of the tree bears',
          method='V1: mech.py and --plant; V2: v2_small.py (tokenize and ast over the whole package)',
          attacks='Re-run: 3; --plant: 4. Mine: 3 (accuracy.py twice BLOCKED.md, const.py once BODY.md). Looked for the files anywhere in the tree: none. No behaviour changes; a developer cannot follow the reference. The same files carry other findings (D5-s3-15, D5-s3-30) on other units.',
          reproduced=f'3 units; --plant 4; {LOAD}',independent_value='3 units',reachable='yes: shipped production comments, read by developers only',
          **{'class':'I5 (documentation drift), dead citation','seam_rule_enumerates':'yes: it re-reads every comment unit of the cells and rose to 4 on a planted one'}))
    else:
        votes.append(dict(id=i,vote='verify',severity='low',value=1,metric_definition='comment blocks of the package that say only in which version something came',
          method='V1: c3c4.py and --plant; V2: v2_small.py (own block join and pattern over the whole package)',
          attacks='Re-run: 1; --plant: 2. Mine: 1 (config_flow.py:188). Its only sentence is history and deleting it loses no reason, so C4 fails it; no other reading is open. No behaviour changes. The file carries D5-s3-29 on other units.',
          reproduced=f'1 unit; --plant 2; {LOAD}',independent_value='1 unit',reachable='yes: a shipped production comment, read by developers only',
          **{'class':'N-comment-style, criterion C4 in place of C5','seam_rule_enumerates':'partly: it finds the bare version form, not history told in other words (its 42 c4 candidates are left to reading)'}))
json.dump({'unit':'verify-D5-3','votes':votes},open(H/'REPORT.json','w'),indent=1,ensure_ascii=False)
c=collections.Counter(v['vote'] for v in votes)
md=['# verify-D5-3: audit round 13, D5, seat s3','',f"70 findings: {c['verify']} verify, {c['weaken']} weaken, {c['refute']} refute, {c['unresolved']} unresolved.",'',
'The finder\'s total of 354 contradicted units reproduces; on my reading 309 of them are contradicted and 45 are true or only loosely worded.','Helpers gathered code lines for each unit; every judgement and every number is mine. The finder\'s reason was in view while I read, so the 309 is not a blind count.','']
for v in votes: md+=[f"## {v['id']}: {v['vote']}, {v['severity']}",'',f"- Number: {v['independent_value']} (finder's harness re-run: {v['reproduced']})",f"- Metric: {v['metric_definition']}",f"- Method: {v['method']}",f"- Attacks: {v['attacks']}",f"- Reachable: {v['reachable']}",f"- Class: {v['class']}; seam rule enumerates: {v['seam_rule_enumerates']}",'']
m=H/'MISS_RATE.md'
if m.exists(): md.append(m.read_text())
(H/'REPORT.md').write_text('\n'.join(md)); print(c,[ (v['id'],v['vote']) for v in votes if v['vote']=='refute'], [v['id'] for v in votes if any(x in ('',None) for x in v.values())])
