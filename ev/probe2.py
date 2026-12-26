import sys, json, pathlib, tempfile, contextlib, io
sys.path.insert(0, sys.argv[1]+'/tests')
import closure as c
for f in (["dev/governance/rules/gate-scoping.md","SECURITY.md","NOTICE"],["dev/governance/decisions/0011-app-authored-identity.md","handoff/r9-x/note.md"]): print(c.affected(f)["case"], end=' ')
t=json.loads(c.CLOSURES.read_text())
K="dev/governance/config/policy_known_bad.json"
def run(script, reads):
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d)/'r.json').write_text(json.dumps({"script":script,"rc":0,"seconds":0.1,"how":"strace","files":t["closures"][script],"inert_reads":reads}))
        o=io.StringIO()
        with contextlib.redirect_stdout(o), contextlib.redirect_stderr(o): rc=c.check(pathlib.Path(d), partial=True)
        return rc, K in o.getvalue()
print("another script reads it, not listed:", run("tests/layout.py",[K]), "| entities.py, listed:", run("tests/entities.py",[K])[0], end=' ')
print("| violations", c.inert_closure_violations(t["closures"]))
