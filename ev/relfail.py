import sys, tempfile, importlib.util
from pathlib import Path
wt=Path(sys.argv[1]); sys.path.insert(0,str(wt/"tools/audit/seat")); sys.path.insert(0,str(wt/"tests"))
spec=importlib.util.spec_from_file_location("cm",wt/"tools/audit/seat/corpus_mirror.py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def mirror(root, stub, said):
    mm=m.Mirror(root, run=stub.run, run_bytes=stub.run_bytes, git=stub.git, http=stub.http, new_bare=stub.new_bare, sleep=stub.sleep, now=lambda: stub.clock, repo="o/r", say=said.append)
    return mm, mm.scan(["S4"], "https://example.invalid/o/r", {})
with tempfile.TemporaryDirectory() as td:
    s=m.Stub(n_issues=0); said=[]
    mm,rc=mirror(Path(td),s,said)
    a=Path(td)/"corpus"/"assets"
    print("pass1 rc",rc,"assets",sorted(p.name for p in a.iterdir()),"kept",sorted(mm.cur["items"].get("release assets",{})))
    s2=m.Stub(n_issues=0); s2.down={"/releases"}
    mm,rc=mirror(Path(td),s2,said)
    print("pass2 (releases list 502) rc",rc,"assets",sorted(p.name for p in a.iterdir()) if a.exists() else None,"kept",sorted(mm.cur["items"].get("release assets",{})))
    print("S4 not_reached:",[x for x in mm.man["sources"]["S4"].get("not_reached",[]) if "releases" in x])
    print("S4 release assets unit:",mm.man["sources"]["S4"]["units"].get("release assets"))
