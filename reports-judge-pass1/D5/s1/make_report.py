"""Builds REPORT.json and REPORT.md of D5-s1 from the harness logs and claim files. No measurement of its own.
Run: python3 dev/audit/rounds/round13/D5/s1/make_report.py <dir of the logs t1.txt, m1.txt, r1.txt>"""
import json,re,sys,collections
from pathlib import Path
H=Path(__file__).resolve().parent; W=Path(sys.argv[1]); RD='dev/audit/rounds/round13/D5/s1/'
SHA='9b111749abb52c7e075c7b6c1f5afe1ebb2d0894'
RES={}
for f in ('t1.txt','m1.txt','r1.txt'):
    for m in re.finditer(r'^RESULT (\S+)=(\S+)',(W/f).read_text(),re.M): RES[f[0]+':'+m[1]]=float(m[2])
def n(k): return int(RES[k])
G=json.loads((H/'groups.json').read_text())
CL={}
for s in ('m3','m4'):
    for l in (H/f'claims_{s}.jsonl').open(): r=json.loads(l); CL[r['unit']]=r
LINE={}
for s in ('M3','M4'):
    for l in (H/f'LEDGER_{s}.tsv').open().readlines()[1:]: p=l.split('\t'); LINE[p[0]]=p[1]
PRE='PYTHONPATH=tests/hastub REPO=<git checkout> python3 '+RD
def ev(cmd,harness,val,unit,pre): return dict(command=PRE+cmd,harness_path=RD+harness,value=val,unit=unit,baseline_sha=SHA,machine='4-core Linux x86_64 cloud container',cpu_or_wall='count',contention_note='a count, immune to load',tolerance='0',load1=RES[pre+':load1'],thread_factor=RES[pre+':thread_factor'])
F=[]
def add(i,step,title,sev,claim,mech,e,sym,change,seen,metric,prop,seam,stop,cls,files,fix,steps=None):
    F.append(dict(id=f'D5-s1-{i}',scope='D5-s1',step=step,title=title[:120],severity=sev,claim=claim,mechanism=mech,evidence=e,instrumented_symbol=sym,perturbation=dict(change=change,expected_direction='to_zero',observed_value=seen),metric_definition=metric,phenomenon_property=prop,seam_rule=seam,stop_rule_class=stop,class_guess=cls,files=files,proposed_fix_scope=fix,**({'reproduction_steps':steps} if steps else {})))
MET='units rowed false: judged false, still printed by the enumerator, every code anchor holding (C1)'
def fin(i,step,title,sev,claim,prop,stop,cls='I5',extra='',fix=None):
    us=G[i]; fs=sorted({u.split('#')[0] for u in us}); c=n(f't:finding_{i}'); assert c==len(us),(i,c,len(us))
    mech=' '.join(f"{u.split('#')[0].split('/')[-1]}:{LINE.get(u,'?')} {CL[u]['truth']}" for u in us)
    add(i,step,title.format(n=c),sev,claim.format(n=c),(extra+' ' if extra else '')+mech,ev('truth.py','truth.py',c,'units','t'),'tools/audit/text_ledger.py:units_of',
        f'truth.py --perturb-finding {i}: the false units are dropped in memory, as a rewrite would; every other finding keeps its count',0,MET,prop,
        f"awk -F'\\t' '$6==\"false\"' {RD}LEDGER_{step[-2:].upper()}.tsv | grep -E '^({'|'.join(fs)})#'",stop,cls,fs,fix or f"Rewrite the {c} named units to what the code does ({', '.join(fs)}).")
t=n('r:reader_troubles')
add('01','D5.M1',f'{t} places in README, configuration, how-it-works and dashboard-card stop a reader or tell two things','low',
 f'On the three reader paths, {t} sentences point at a heading, row or page that is not there, or contradict the document or code they lean on.',
 'Rows of TROUBLE in reader_paths.py: the quote, its kind and the file that contradicts it. The setup-order and evidence contradictions are findings 02 to 05, not repeated here.',
 ev('reader_paths.py','reader_paths.py',t,'places','r'),'tools/audit/text_ledger.py:outline','reader_paths.py --perturb DOC: the quoted sentences of DOC are dropped in memory; troubles_in_<DOC> goes to 0, the other documents keep theirs',0,
 'quotes still in the document whose contradicting line still stands (S1)','A cross-reference, field name or statement a reader follows resolves in the documents and agrees with them.',PRE+'reader_paths.py','hygiene','I5',['README.md','docs/configuration.md','docs/how-it-works.md','docs/dashboard-card.md'],'Correct each quoted sentence.')
fin('02','D5.M3','README, setup.md and configuration.md put the device pre-fill after Quick setup; the wizard runs it first ({n} units)','low','{n} units state a setup order the config flow does not have: the device page runs before the house questions and leads to them, not to the menu.','The described order of the setup pages is the order config_flow.py returns them in.','hygiene',extra='setup.md:219 states the right order, so the page contradicts itself. Resembles known D5-s2-11 (another menu position).')
fin('03','D5.M3','Docs promise nothing is written in Off, Observe or cooling; {n} units contradict pump_arbiter/supply_hold writes','medium','{n} units say the optimizer leaves the pump alone in a state in which the code still writes a mode, a set-point, a frequency or a circulation pump.','A state the documents call "writes nothing" has no reachable service call in the code.','bug','I5',extra='Read statically: the guards and writes are anchored, no pump was driven.')
fin('04','D5.M3','Docs say a heat pump power meter alone gives a real COP; cop_observability also needs heat or a COP sensor ({n} units)','medium','{n} units misstate which sensors make the COP measured: a power meter alone does not, a COP sensor alone does.','The evidence a document names for a measured figure is what the code requires for it.','bug')
fin('05','D5.M3','Docs accept either wood-tank probe; a bottom probe alone gives no wood temperature and no free heat ({n} units)','medium','{n} units describe wood-tank behaviour for a bottom-only or probe-less house, or a top-over-bottom test, that external_heat.py does not have.','What a document says a wood-tank probe enables is what wood_mean_temperature and the detector return for it.','bug')
fin('06','D5.M3','AI setup review: "leaving the form unchanged writes nothing", but it is pre-filled with proposals that save ({n} units)','medium','Submitting the review form unchanged stores the proposed values, and zone proposals carry comfort temperatures the page says are never proposed ({n} units).','The consent wording of the review page states what submitting it stores.','bug')
fin('07','D5.M3','how-it-works.md describes a one-state sysid regression that production never runs ({n} units)','low','{n} units explain the harness-only identify() fit; a live experiment is fitted by the two-state identify_slab() with another prior, width and weight.','The described identification fit is the one production runs.','hygiene')
fin('08','D5.M3','README lists two repair notices that are retired and only ever cleared ({n} units)','low','{n} notices in the README list can never be raised: their issue ids are only cleared by setup_history.py.','Every notice the README lists is raised by some path.','hygiene')
REM={'README.md':'low'}
for i in ('09','10','11','12','13','14','15'):
    if i not in G: continue
    d=G[i][0].split('#')[0]; fin(i,'D5.M3',f'{d}: '+'{n} further sentences contradict the code','low',f'In {d}, '+'{n} sentences outside findings 02 to 08 state a behaviour, limit, name or count the code does not have.','Every mechanism sentence of the document is true of the code path it describes.','hygiene',extra='D6 owns sentence claims: for D6.')
RESEM={'custom_components/heatpump_optimizer/optimizer.py':'D5-s4-04','tests/assistant.py':'D5-s8-09','tools/audit/classes/p1_nonfinite_input.py':'D5-s5-09','tools/audit/classes/n_stale_step_actuation.py':'D5-s5-14','.claude/hooks/pre-edit.sh':'D5-s10-01','docs/img/card/make_card_figures.mjs':'D5-s2-04'}
for i in sorted(G):
    if int(i)<16: continue
    f=G[i][0].split('#')[0]; x=RESEM.get(f)
    fin(i,'D5.M4',f'{f}: '+'{n} comment units contradict the code (C1)','low',f'In {f}, '+'{n} comment or docstring units state what the code beneath them, or the code they name, does not do.','Every comment unit of the file is true of the code it sits on (D5-criteria C1).','hygiene',extra=(f'Resembles known {x}, whose sites are not listed to this seat; a unit already on record there is a duplicate.' if x else ''))
L=n('m:long_sentence_units'); lf=[l.split('\t') for l in (H/'mech.tsv').read_text().splitlines() if l.startswith('long_sentence')]; files=sorted({p[1] for p in lf})
add('52','D5.M4',f'{L} comment units in {len(files)} files hold a sentence over 40 words (C5)','low',f'{L} of the {n("m:comment_blocks")} comment units of the cells carry a sentence of more than 40 words.','Largest: '+', '.join(f'{f} {c}' for f,c in collections.Counter(p[1] for p in lf).most_common(6))+'. Same class as known D5-s3-03, D5-s5-15, D5-s10-08 and D5-k3-119 to 136; units those already name are duplicates, the sites are in mech.tsv.',
 ev('mech.py','mech.py',L,'units','m'),'tools/audit/text_ledger.py:units_of','mech.py --perturb plants one unit with a 41-word sentence in memory; the count rises by one',f'{L+1} with one planted','units with a sentence over 40 words, sentences split at . ! ? : ; and list items (C5)','No comment sentence exceeds 40 words.',"grep '^long_sentence' "+RD+'mech.tsv','hygiene','N-comment-style',files,'Split the sentences; no behaviour change.')
F[-1]['perturbation']['expected_direction']='up'
F.sort(key=lambda f:f['id'])
blocked=json.loads((H/'blocked_links.json').read_text())
EX1={'D5.M1':'C1 C2 C353 C361 C370 C372 C381 C383','D5.M2':'C384','D5.M3':'C3 C385','D5.M4':'C131 C229 C342'}
car=json.loads((H/'carry.json').read_text()); red={}
for c,s in car: red.setdefault(s,[]).append(dict(item=c,state='examined' if c in EX1.get(s,'').split() else 'not_reached'))
TL='python3 tools/audit/text_ledger.py '; TAIL=f' --seat D5-s1 --repo $REPO --ref {SHA}'
COV=[dict(step='D5.M1',enumerator=TL+'outline'+TAIL+" | awk -F'\\t' '$3==\"document\"'",universe=10,examined=10,not_reached=[],redispatched=red.get('D5.M1',[]),evidence='Each of the 10 documents walked for readers A (new user), B (feature configuration), C (developer): 30 cells in paths.jsonl; reader_paths.py executes the places kept. Known D5-s1-01 to -06 and D5-s2-08, -10, -11 met and not repeated.'),
dict(step='D5.M2',enumerator=TL+'outline'+TAIL+" | awk -F'\\t' '$3!=\"document\"'",universe=485,examined=485-len(blocked),not_reached=blocked,redispatched=red.get('D5.M2',[]),evidence='mech.py: 0 broken internal links or anchors, 0 heading defects, 0 repeated paragraphs, 0 orphan documents. Each external URL was requested once; the ones not reached are on hosts or repositories this container\'s network policy refuses (HTTP 403 from the proxy).'),
dict(step='D5.M3',enumerator=TL+'units --dim D6'+TAIL+" | awk -F'\\t' '$1 ~ /\\.md#/'",universe=n('t:m3_units'),examined=n('t:m3_units'),not_reached=[],redispatched=red.get('D5.M3',[]),evidence=f"LEDGER_M3.tsv rows every sentence: {n('t:m3_true')} true, {n('t:m3_false')} false, {n('t:m3_unverifiable')} unverifiable, {n('t:m3_no_claim')} without a claim. The count is enumerate.py --seat-counts' own for this step."),
dict(step='D5.M4',enumerator=TL+'units --dim D5'+TAIL,universe=n('t:m4_units'),examined=n('t:m4_units'),not_reached=[],redispatched=red.get('D5.M4',[]),evidence=f"LEDGER_M4.tsv: {n('t:m4_true')} true, {n('t:m4_false')} false, {n('t:m4_unverifiable')} unverifiable, {n('t:m4_no_claim')} without a claim; text_ledger.py check --plant exits 0 with unrowed=0 and plant_refused=1. Redispatched items in files of other seats' cells are not_reached here. Known D5-s9-03 met.")]
UNF=[dict(step='D5.M2',what=f'{len(blocked)} external link rows were not answered. Obstacle, tried once per URL with curl: the session proxy refuses the host (CONNECT 403), or github.com answers 403 for a repository outside the session scope. A seat with open network access settles them with one request each.'),
dict(step='D5.M3',what=f"{n('t:m3_unverifiable')} sentences are rowed unverifiable (outside products, measurements, history). A true row says its one to three code anchors hold, not that every clause was driven at run time."),
dict(step='D5.M4',what='C3 (restatement, 67 units flagged) and C4 (history over half, 7 flagged) were judged by one reading only, some chunks without a separate pass for them, and give no finding. Issue numbers were not resolved: the seat reads no GitHub.'),
dict(step='D5.M4',what=f"C1 was executed as one to three code anchors a unit, chosen by reading; {n('t:m4_unverifiable')} units are unverifiable. The suites were not run.")]
NF=[dict(claim='Every internal link and anchor of the 10 documents resolves (S2).',command=PRE+'mech.py',value='broken_internal_links=0; 1 with one planted'),
dict(claim='No paragraph stands twice across README.md and docs/*.md (S3).',command=PRE+'mech.py',value='duplicate_paragraphs=0; 1 with one planted'),
dict(claim='No heading skips a level and each document has one h1.',command=PRE+'mech.py',value='heading_defects=0'),
dict(claim='Every document is linked from another one, docs/CONTRIBUTING.md included: known open D5-s2-02 does not reproduce.',command=PRE+'mech.py',value='orphan_docs=0'),
dict(claim='known open D5-s9-03 still reproduces: tests/structure.py:246 names tools/audit/README.md, absent from the tree.',command=PRE+'mech.py',value='1 dead_path row in mech.tsv'),
dict(claim='The other 9 dead_path rows are no defect: globs cut at the star, slash lists, node_modules, and the exact-match examples of stamp.py record_class_paths.',command="grep '^dead_path' "+RD+'mech.tsv',value='9 of 10 read and cleared'),
dict(claim='A blind second reading of 200 units drawn with seed 13 from those the first reading rowed true found none false.',command='python3 '+RD+'truth.py',value='0 of 200 (95 % upper bound 1.5 % if the second reader is as sensitive as the first)'),
dict(claim='64 first-reading contradictions were loose wording, not contradictions, and are rowed true with the reason in their note.',command="grep -c 'loose wording' "+RD+'claims_m4.jsonl '+RD+'claims_m3.jsonl',value='53 comment units, 11 document sentences'),
dict(claim='The omission control holds: a planted unit is refused as unrowed.',command=TL+'check --dim D5 '+RD+'LEDGER_M4.tsv --plant'+TAIL,value='unrowed=0 orphan=0 malformed=0 plant_refused=1')]
LEADS=[dict(owner_seat='unknown',file='custom_components/heatpump_optimizer/optimizer.py',symbol='store_flux',what='Declared field that no statement assigns or reads: dead on a combi store, where its comment promises a value.'),
dict(owner_seat='unknown',file='.claude/hooks/pre-bash.sh',symbol='HPO_PRE_BASH_GUARD_PY',what='From the guarded checkout, `(cd /elsewhere && ls); git pull` is allowed: the subshell cd is carried past its close.'),
dict(owner_seat='unknown',file='tests/finite_boundary.py',symbol='price-shape seed at line 2255',what='The seed days are Tue, Mon, Fri, Thu, so the weekend shape row never learns and its leaves are not driven.'),
dict(owner_seat='unknown',file='tests/features_surface.py',symbol='_OR_OWN',what='The exemption set names away_setpoint, a field that exists nowhere in the package.')]
rep=dict(dimension='D5',baseline_sha=SHA,report_path=RD+'REPORT.md',exposure='README.md and docs/ were read, as D5 requires. Comments cite earlier finding ids; none was looked up. The list of known open D5 findings in the task was read. The export holds earlier rounds\' files under dev/audit/rounds: only file names were seen, in one listing. No GitHub was read.',coverage=COV,unfinished=UNF,findings=F,non_findings=NF,harnesses=[RD+x for x in ('truth.py','mech.py','reader_paths.py')],leads=LEADS)
(H/'REPORT.json').write_text(json.dumps(rep,indent=1,ensure_ascii=False)+'\n')
o=[f'# D5-s1, audit round 13\n\nBaseline `{SHA}`. {len(F)} findings, {len(NF)} non-findings, {len(LEADS)} leads.\n',
'## Method\n\n1. `mech.py` takes the links, anchors, headings, paragraphs, paths and sentence lengths.\n2. Helper agents read every comment unit and document sentence beside the code and wrote one to three code anchors per unit (`claims_m4.jsonl`, `claims_m3.jsonl`). An anchor is a pattern run over the file with comments and docstrings blanked (`blank.py`), so a comment cannot confirm itself.\n3. Other helpers then tried to refute every contradiction. The seat read the summary of every contradiction that survived, the full text of all comment units among them and of the document sentences behind the main findings, overruled six more as loose wording, and checked the code of the ones users depend on.\n4. `truth.py` executes all anchors and writes `LEDGER_M4.tsv` and `LEDGER_M3.tsv`.\n5. `reader_paths.py` executes the reader-path troubles; `paths.jsonl` holds the walk of 3 readers over 10 documents. Its dead end at `dev/archive/backlog.md` is an artefact of the export: the baseline ref holds the file.\n\nThe helpers were of the kind `frugal:builder`: `frugal:scout` refused the work because it may not write files.\n',
'## Coverage\n\n| step | universe | examined | not reached |\n|---|---|---|---|']
o+=[f"| {c['step']} | {c['universe']} | {c['examined']} | {len(c['not_reached'])} |" for c in COV]
o+=['']+[f"- {c['step']}: {c['evidence']}" for c in COV]+['\n## Findings\n']
for f in F:
    o.append(f"### {f['id']} ({f['severity']}, {f['step']}) {f['title']}\n\n{f['claim']}\n\n- Value: {f['evidence']['value']} {f['evidence']['unit']} from `{f['evidence']['command']}`\n- Perturbation: {f['perturbation']['change']}. Observed: {f['perturbation']['observed_value']}\n- Property: {f['phenomenon_property']}\n")
    us=G.get(f['id'][-2:])
    if us: o+=[f"- `{u}` line {LINE.get(u,'?')}: {CL[u]['truth']}" for u in us]+['']
    else: o.append(f['mechanism']+'\n')
o+=['## Non-findings\n']+[f"- {x['claim']} `{x['command']}` -> {x['value']}" for x in NF]+['\n## Leads\n']+[f"- {x['file']} `{x['symbol']}` ({x['owner_seat']}): {x['what']}" for x in LEADS]+['\n## Unfinished\n']+[f"- {x['step']}: {x['what']}" for x in UNF]+['\n## Harnesses\n']+['- `'+x+'`' for x in rep['harnesses']]+['\n## Exposure\n',rep['exposure'],'']
(H/'REPORT.md').write_text('\n'.join(o)); print(len(F),'findings',len(NF),'non-findings')
