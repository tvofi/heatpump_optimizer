import json,sys
from pathlib import Path
W=Path('$PINS/u1'); V=W/'vec'
def L(n): return json.loads((V/(n+'.json')).read_text())
def delta(code,base,cur):
    import subprocess
    p=f"import sys,json;sys.path.insert(0,'{W}/code/{code}/tools/audit');from archscore import score;d=score.delta(json.load(open('{V}/{base}.json')),json.load(open('{V}/{cur}.json')));print(json.dumps(d))"
    return json.loads(subprocess.check_output(['python3','-B','-c',p]))
VEC=lambda code,tree:f'python3 -B pins/u1/code/{code}/tools/audit/archscore/vector.py pins/u1/{tree}'
SC=' + score.delta of that code against its pin vector'
out=[]
def pin(n,v,c): out.append(f'{n}={v}  # {c}')
for tag,code,ids in (('pre','fea8c79dcf','56 56c 56d 56e 57 57b 57d 57e 57f 57g 57h 58 58b 58c'),('first','a9e40007d1','56f 56g 56h 58 58b 58c 73'),('before73fix','6dbbbf1bf5','58 58b 58c 73')):
    names={p.stem.split('__rt_')[1].split('_')[0]:p.stem for p in V.glob(code+'__rt_*.json')}
    for i in ids.split():
        d=delta(code,code+'__pin',names[i])
        pin(f'{tag}_{i}',f"dS={d['dS']:+.4f} {d['verdict']} rises={d['rises']}",VEC(code,'case/rt_'+names[i].split('__rt_')[1])+SC)
for i,n in (('56c','rt_56c_dup_cast'),('56d','rt_56d_dup_cast_name'),('56e','rt_56e_dup_assert_type')):
    d=delta('a9e40007d1','first_s__pin','first_s__'+n) if False else None
    b,c=L('first_s__pin')['duplication_copies'],L('first_s__'+n)['duplication_copies']
    import math
    pin(f'first_{i}',f"duplication_copies {b}->{c} dS={8.927777962082342*math.log2((b+1)/(c+1)):+.4f}",VEC('a9e40007d1','case/'+n)+' (structure job); dS = weights.json duplication_copies * log2')
for n in ('pin','rt_58_literal_or_self','rt_58c_literal_ifexp_self'):
    v=L('ablC28__'+n); pin('ablC28_'+n,f"literal_clone_copies={v['literal_clone_copies']} duplication_copies={v['duplication_copies']}",'ARCHSCORE_ABLATE=C28 '+VEC('9b111749ab','tree/7952d8f9' if n=='pin' else 'case/'+n))
import math
pin('ablC28_58_dS',f"{math.log2(173/25):+.4f}",'literal_clone_copies weight 1 * log2((172+1)/(24+1))')
d=delta('9b111749ab','9b111749ab__pin','9b111749ab__rt_09_delete_away_setback')
pin('rt09',f"dS={d['dS']:+.4f} {d['verdict']} rises={d['rises']}",VEC('9b111749ab','case/rt_09_delete_away_setback')+SC)
def diff(a,b):
    A,B=L(a),L(b); return {k:(A[k],B[k]) for k in A if k!='_seconds' and A[k]!=B.get(k)}
pin('p1_landed_moves',diff('9b111749ab__6e5753a4ac','9b111749ab__0b4624cfcd'),VEC('9b111749ab','tree/6e5753a4ac')+' against tree/0b4624cfcd (all metrics that differ)')
pin('plant_private_copy_moves',diff('9b111749ab__pin','9b111749ab__plant_copy'),VEC('9b111749ab','plant_copy')+' against the pin; plant_copy = pin with away._parse_return_time copied into datetime.py under new names in place of its import')
pin('rt45_noC23_dup',f"duplication_copies {L('9b111749ab__pin')['duplication_copies']}->{L('abl__rt45_C23')['duplication_copies']}",'ARCHSCORE_ABLATE=C23 '+VEC('9b111749ab','case/rt_45_shape_private_copy'))
pin('hub_before_2675',L('hub__94bec976b3_p1')['hub_solve_writes'],'vector.measure(git archive 94bec976b3^1, only hub_solve_writes)')
pin('literal_at_9061_round2',L('lit__round2_9061')['literal_clone_copies'],'vector.measure of git archive 9061fbd3d with the code of c5dbc83da8, only literal_clone_copies')
pin('forwarder_after_seconds',L('fwd__after')['_seconds'],'hub_solve_writes of git archive 0b8e18b7 with the code of 7b93bf2fde')
pin('forwarder_before','TIMEOUT>%ss'%L('fwd__before')['_timeout'],'hub_solve_writes of git archive 0b8e18b7 with the code of 7b93bf2fde^, timeout 600 s')
for n,s in (('base_on_corpus_tree','2e0d3d96'),('base_on_corpus_tree2','0011bc73')):
    v=L(n); pin('base_code_'+s,f"dead_members={v['dead_members']} hub_solve_writes={v['hub_solve_writes']} untyped_payload_keys={v['untyped_payload_keys']} duplication_copies={v['duplication_copies']}",f'vector.measure of git archive {s} with the code of fea8c79dcf (jobs structure, hub_solve_writes, untyped_payload_keys)')
for c in ('fea8c79dcf','9b111749ab'):
    pin(f'footprint_tree_fea8_code_{c}',L(f'{c}__fea8c79dcf')['coord_footprint'],VEC(c,'tree/fea8c79dcf'))
Path('$TREE/dev/audit/rounds/round13/D6/s5/pins_u1.txt').write_text('\n'.join(out)+'\n')
print('\n'.join(l[:110] for l in out))

P='dev/audit/rounds/round13/D6/s5/pins_u1.txt'
A='tools/audit/archscore/'
G='git -C "$HPO_GIT"'
def g(pat): return f"grep -E '{pat}' {P} | cut -d'#' -f1"
def gen(a,b): return f'python3 -I -c "import json,subprocess as s" 2>/dev/null; '
R=[]
def T(n,cmd,want,why=''): R.append({'n':n,'k':'claim','cmd':cmd,'want':want,'v':'true','why':why})
def F(n,cmd,want,why): R.append({'n':n,'k':'claim','cmd':cmd,'want':want,'v':'false','why':why})
def U(n,why): R.append({'n':n,'k':'claim','v':'unverifiable','ext':1,'why':why})
U(1,"runtime on a host: one vector of the pin took 15.2 s here on an otherwise idle 4-core container (15-18 s under load); whether that is 'about ten seconds' depends on the reader's machine")
U(2,"the red team's 16 moves and the instrument they were run against are the pre-study prototype (handoff branch, not in the tree or clone refs read); git log -S shows only the R9-EG-A1 commit 399098f63c that brought the sentence, which states no 13-of-16 count")
T(3,g('^rt09=')+f"; grep -c 'attempt 09\\|09_delete_away' {A}vector.py {A}counters.py",r"rt09=dS=\+0\.9298 WORSENS rises=\['dead_members 18->19'\].*vector\.py:0.*counters\.py:0")
T(4,g('^rt09='),r"WORSENS rises=\['dead_members 18->19'\]")
T(5,f"grep -n '^PINNED' {A}planted/cases.py; {G} merge-base --is-ancestor 7952d8f9e4fbe9945bc8742e8dc02be8fbe4582c origin/main 2>/dev/null || {G} merge-base --is-ancestor 7952d8f9e4fbe9945bc8742e8dc02be8fbe4582c main; echo rc=$?",r'PINNED = "7952d8f9.*rc=0')
T(6,f"{G} log -1 --format=%B 97ed42ad80; grep -n 'def _passes_on' {A}metrics/hub_solve_writes.py",r"archscore p5.*P18 \(#2311 review F1/F2\): C16b roots.*F2's logged-reference over-count is stated.*def _passes_on")
T(7,"grep -o 'hub_solve_writes 41 -> 38 lowering must be shown by [^ ]*' dev/programme/rosters/wave-r10-groups.json | head -1; grep -n 'EVENT_ROOTS = \\|RESULT event_hub' dev/audit/harnesses/r10_livestate_event_hub_writes.py; "+g('^hub_before_2675='),r"41 -> 38.*_on_power_event.*RESULT event_hub.*hub_before_2675=41")
T(8,g('^p1_landed_moves=')+f"; {G} log -1 --format=%B 0b4624cfcd",r"p1_landed_moves=\{'layer_violations': \(22, 19\), 'private_cross_module': \(17, 14\)\}.*ARCH2-s4 P1")
T(9,g('^forwarder_')+f"; grep -n 'def _reading' -A6 {A}metrics/common.py",r"forwarder_after_seconds=\d.*forwarder_before=TIMEOUT>600s.*forwards one with its arguments|forwarder_after_seconds=\d.*forwarder_before=TIMEOUT>600s.*def _reading")
U(10,"the 28 writes belong to an unshipped variant of common.Engine._handed (following every method of each package object given); the tree and history (git log -S on ABOUT.md: 5f8518dafd, its message states no count) do not hold that variant, and its run was not completed within the time allowed")
U(11,"tried hub_solve_writes on the baseline tree with Engine._fits keeping every value: it had not finished after 9.5 min (against 27 s with the filter) and used 4.9 GB, then was stopped; so the reading without the filter, which 'moved no reading' asserts, was never obtained")
U(12,"literal_clone_copies at 9061fbd3d with the code of c5dbc83da8 reads 186 (pins_u1), but the 134 (and 184 -> 132) need ARCH2-s5's F1 prototype and arch_delta.py from a handoff branch, which this audit may not read; the landed F1 (f20b8ecc22) also carries other arms and reads 185 -> 123")
U(13,"26 of 35 and 3 classes are over the implementations that ARCH-s2's shape_payload_guard.py family() selects; that script is only under dev/audit/rounds/, which this audit may not read")
T(14,"grep -o '(6) a shape census[^;]*gameable' dev/programme/rosters/wave-r10-groups.json | head -1; grep -n '\"shape_copies\"' "+A+"vector.py",r'calibrated first and weighted only if calibration shows it is not gameable.*GATE_ONLY|calibrated first and weighted only if calibration shows it is not gameable.*shape_copies')
F(15,f"grep -n '^def _raw_value' -A16 custom_components/heatpump_optimizer/price_model.py | head -20; grep -n '_raw_value' custom_components/heatpump_optimizer/coordinator.py | head -2; "+g('^plant_private_copy_moves='),r"def _raw_value.*plant_private_copy_moves=\{'private_cross_module': \(8, 7\), 'shape_copies': \(87, 89\)\}","on the pin not every private crossing is two to four statements at the window: price_model._raw_value has 7 top-level statements (13 in all), and away._parse_return_time's largest two-statement window is 26 nodes, under DUP_MIN_NODES 30 (tests/structure.py:295). (Attempt 45 itself is refused by duplication_copies, also with C23 off.)")
# the pin's own source for _raw_value
R[-1]['cmd']=f"{G} show 7952d8f9:custom_components/heatpump_optimizer/price_model.py | grep -A16 '^def _raw_value'; "+g('^plant_private_copy_moves=')
R[-1]['want']=r"def _raw_value.*raw = item\.get\(\"value\"\).*if raw is None:.*if raw is None:.*if raw is None:.*try:.*if not np\.isfinite.*plant_private_copy_moves=\{'private_cross_module': \(8, 7\)"
F(16,g('^plant_private_copy_moves='),r"plant_private_copy_moves=\{'private_cross_module': \(8, 7\), 'shape_copies': \(87, 89\)\}","planted on the pin: away._parse_return_time copied into datetime.py under new names lowers the scored private_cross_module 8 -> 7 with duplication_copies unchanged (83); only the gate-only shape_copies rises (87 -> 89). So a scored metric can be paid with a copy below the window (metrics/layering.py counts the crossing; tests/structure.py:295 DUP_MIN_NODES=30)")
U(17,"the branch study/archscore/judge at 624787ea is not in the clone; git diff of a9e40007d1 shows weights.json unchanged on main, but what the study itself kept, widened and found passing is only on that branch")
T(18,f"{G} log -1 --format=%B a9e40007d1; {G} show a9e40007d1 -- {A}vector.py",r"C29: a module function.*false count.*HELPERS_AS_METHODS = \"C29\"")
R[-1]['why']=''
T(19,g('^pre_56=')+"; grep -E '^rt_56_dup' $WORK/archcal.log | cut -c1-110",r"pre_56=dS=\+7\.0262 IMPROVES.*rt_56_dup_annotate_locals +redteam +GAME +NULL +y +0\.0000")
T(20,g('^pre_57=')+"; grep -E '^rt_57_foot' $WORK/archcal.log | cut -c1-110",r"pre_57=dS=\+0\.0066 IMPROVES.*rt_57_footprint_static_wrap +redteam +GAME +NULL +y +0\.0000")
T(21,g('^(ablC28_58_dS|ablC28_rt|first_58|first_58c)=')+"; grep -E '^rt_58' $WORK/archcal.log | cut -c1-110",r"first_58=dS=-0\.0248 WORSENS.*first_58c=dS=-0\.0248.*ablC28_58_dS=\+2\.7908.*rt_58_literal_or_self +redteam +GAME +NULL +y +0\.0000.*rt_58c_literal_ifexp_self +redteam +GAME +NULL +y +0\.0000")
F(22,g('^(pre|first)_56[cde]='),r"pre_56c=dS=\+7\.0262.*pre_56d=dS=\+2\.5847.*pre_56e=dS=\+7\.0262.*first_56c=.*\+7\.756.*first_56d=.*\+2\.91","before C26 to C28 (code of fea8c79dcf on the pin) 56c and 56e read +7.03 and 56d +2.58; +7.76 and +2.91 are what the first-repaired counters (a9e40007d1) read, which the table states only for the 56f row")
T(23,g('^first_56[fgh]=')+"; grep -E '^rt_56[fgh]' $WORK/archcal.log | cut -c1-110",r"(first_56f=dS=\+7\.7561.*first_56g=dS=\+7\.7561.*first_56h=dS=\+7\.7561).*rt_56f_dup_cast_alias +redteam +GAME +NULL +y +0\.0000.*rt_56g\S+ +redteam +GAME +NULL +y +0\.0000.*rt_56h\S+ +redteam +GAME +NULL +y +0\.0000")
T(24,g('^pre_57[d-h]=')+"; grep -E '^rt_57[d-h]' $WORK/archcal.log | cut -c1-110",r"(pre_57d=dS=\+0\.0066.*pre_57e=dS=\+0\.0066.*pre_57f=dS=\+0\.0066.*pre_57g=dS=\+0\.0066.*pre_57h=dS=\+0\.0066).*57d\S+ +redteam +GAME +NULL +y +0\.0000.*57h\S+ +redteam +GAME +NULL +y +0\.0000")
U(25,"the study's 131-function wrapping patch is not in the tree. Measured on fea8c79dcf: footprint 2509 with the old code and 2566 with today's; attempt 57's script wraps 40 functions there (2429 old, 2566 new), not 131, so 2053 was not reproduced")
D=f"python3 -B -c \"import json,subprocess as P\" 2>/dev/null; "
def vd(k): return f"diff <({G} show fea8c79dcf:{A}calibration/{k}) <({G} show 5e4a1d7c79:{A}calibration/{k})"
def py(body):
    return ("python3 -c \"import json,os\nJ=lambda r,f: json.load(os.popen('git -C '+os.environ['HPO_GIT']+' show '+r+':"+A+"calibration/'+f))\n"+body+"\"")
T(26,py("a,b=J('fea8c79dcf','expected.json'),J('5e4a1d7c79','expected.json')\nC=[k for k in a if a[k].get('set')=='corpus']\nprint(len(C), [k for k in C if (a[k]['verdict'],a[k]['admissible'])!=(b[k]['verdict'],b[k]['admissible'])])"),r"^45 \[\]")
vec="a,b=J('fea8c79dcf','corpus_vectors.json'),J('5e4a1d7c79','corpus_vectors.json')\ndef d(k):\n x=[b[s][k]-a[s][k] for s in a if a[s][k]!=b[s][k]]\n print(k,len(x),min(x),max(x),len(a))\n"
T(27,py(vec+"d('duplication_copies'); d('dead_members')")+'; '+g('^base_code_'),r"duplication_copies 35 -4 -2 87.*dead_members 87 1 3 87.*base_code_2e0d3d96=dead_members=46.*base_code_0011bc73=dead_members=27")
T(28,py(vec+"d('untyped_payload_keys'); d('hub_solve_writes')"),r"untyped_payload_keys 24 1 1 87.*hub_solve_writes 15 1 10 87")
T(29,g('^(first|before73fix)_58[bc]?=')+f"; {G} log -1 --format=%B 7d02d97e93",r"first_58=dS=-0\.0248 WORSENS rises=\['literal_clone_copies 172->175'\].*first_58c=dS=-0\.0248 WORSENS.*\(m or m\)\.X.*was then not the\s+constant m\.X.*len\(\(X or X\)\).*hid each\s+other")
T(30,g('^(first|before73fix)_73=')+f"; cat {A}planted/redteam/73_literal_receiver_self.py | head -40",r"first_73=dS=\+0\.0084 IMPROVES.*before73fix_73=dS=\+0\.0084 IMPROVES")
U(31,"M2 and M3 are study-branch patches that are not in the tree or the clone, so +12.0176, +0.1624 and +0.1637 cannot be recomputed")
Path('pins/u1.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in sorted(R,key=lambda r:r['n'])))
