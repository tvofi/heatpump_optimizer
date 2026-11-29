import re,sys,subprocess,json,bisect
S,WT=sys.argv[1],sys.argv[2]
sys.path.insert(0,WT+'/tests')
import case_select as cs, closure
tracked=set(subprocess.run(['git','ls-files'],cwd=WT,capture_output=True,text=True).stdout.split('\n'))
marks=[]
for l in open(S+'/ent_out.txt'):
    m=re.match(r'(\d\d:\d\d:\d\d\.\d+) -- (.*)$',l.rstrip('\n'))
    if m: marks.append((m.group(1),m.group(2)))
times=[t for t,_ in marks]
d=cs.load(cs.TABLE); e=cs.entry(d,'tests/entities.py')
titles={}
for sid in e['spans']: titles.setdefault(sid.split('#')[0],sid)
main=None; reads={}
rx=re.compile(r'^(\d+)\s+(\d\d:\d\d:\d\d\.\d+) openat\([^,]+, "([^"]+)".*= (\d+)')
for l in open(S+'/trace.txt'):
    m=rx.match(l)
    if not m: continue
    pid,t,p=m.group(1),m.group(2),m.group(3)
    if main is None: main=pid
    if pid==main: continue
    if not p.startswith(WT+'/'): continue
    r=p[len(WT)+1:]
    if r not in tracked: continue
    i=bisect.bisect_right(times,t)-1
    if i<0: continue
    reads.setdefault(marks[i][1],set()).add(closure.unit_of(r))
rec_all=set(e['header'])|{f for v in e['spans'].values() for f in v['files']}
out=[]
for title,fs in reads.items():
    sid=title if title in e['spans'] else None
    if sid is None: continue
    miss=sorted(f for f in fs-set(e['spans'][sid]['files']) if f in rec_all and not closure.is_gate_file(f) and not f.startswith(('tests/harness.py','tests/hastub/')))
    if miss: out.append((sid,len(miss),miss[:8]))
for o in sorted(out,key=lambda x:-x[1]): print(o)
print('spans with child reads',len(reads),'spans with unrecorded child reads hidden from the stray arm',len(out))
