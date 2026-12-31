"""mut.py: one-line mutants of tools/ci/blocks.py; its selftest must be red on each. cwd: the repository"""
import subprocess,sys,tempfile,os
from concurrent.futures import ThreadPoolExecutor
src=open("tools/ci/blocks.py").read()
M=[("no scratch-name rule","self.reads = [names_read_first(c) for c in self.code]","self.reads = [names_loaded(c) for c in self.code]"),
("recorded writers ignored",'seen = set(self.rec["wrote"].get(str(self.old[i]), ()))',"seen = set()"),
("writers by text ignored","wrote = s.writes_by_text(i)","wrote = set()"),
("forward pair ignored","                self.dep[i] |= ahead\n",""),
("pair tied one way","                self.dep[j].add(i)\n        self.same_block","                pass\n        self.same_block"),
("no patch window","        self.windows()\n",""),
("no block mates","        self.same_block(moved","        (lambda x: 0)(moved"),
("never put back not everywhere","| s.tail | self.everywhere(moved)","| s.tail"),
("no standing change","            keep |= self.closure(self.standing(set(names)))\n","            pass\n"),
("edited statement not linked on","                wrote |= reach[i] - inert\n","                pass\n"),
("only direct needs","                todo.append(d)\n        return keep","                pass\n        return keep"),
("inputs not compared","before if inputs else None","None"),
("a varying input still compared","not in (h, None))","!= h)"),
("settle drops everything","h if h == seen_at(twin, x, i) else None","None"),
("settle drops nothing","h if h == seen_at(twin, x, i) else None","h"),
("process table compared in full","return (name, told(o))","pass"),
("process table never compared","return (name, told(o))","return name"),
("join: lanes not counted","!= list(range(1, max(of, default=0) + 1))","is None"),
("join: other text","* (q[\"sha\"] != s.sha)","* 0"),
("join: rc","* (q[\"rc\"] != 0)","* 0"),
("join: inputs",'for n, _, x in q["inputs"]]','for n, _, x in []]'),
("join: end",'if not b["end"]:\n                out','if 0:\n                out'),
("join: lost line","for x in less.elements()]","for x in []]"),
("join: owners","for b in s.blocks if owner[b] != 1]","for b in []]"),
("rc of a raise lost","            traceback.print_exc()\n            self.rc = 1","            traceback.print_exc()"),
("rc of exit lost","self.rc = e.code if isinstance(e.code, int) else int(e.code is not None)","self.rc = 0"),
("a listed name still refused","bad = [x for x in bad if x not in known]","pass"),
("a listed name not reported","history.update(x for x in bad if x in known)","pass"),
("titles not numbered",'now = f"{title}#{seen[title]}"','now = f"{title}#1"')]
def go(m):
    n,a,b=m
    if src.count(a)!=1: return n,"NOT APPLIED %d"%src.count(a)
    d=tempfile.mkdtemp(); f=d+"/blocks.py"; open(f,"w").write(src.replace(a,b))
    r=subprocess.run([sys.executable,"-I",f,"selftest"],capture_output=True,text=True,timeout=120)
    return n,("red: "+"; ".join(l.strip()[5:75] for l in (r.stdout).split("\n") if l.startswith("  FAIL"))[:160]+(" (raised)" if r.stderr.startswith("Traceback") else "")) if r.returncode else "GREEN"
with ThreadPoolExecutor(2) as ex: R=list(ex.map(go,M))
for n,x in R: print(f"{n}: {x}")
print(len(R),"mutants,",sum(x.startswith("red") for _,x in R),"red"); sys.exit(any(not x.startswith("red") for _,x in R))
