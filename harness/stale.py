"""Reviewer's harness, item 3. Break the census so that each self-test check fails; run governance.yml's own step."""
import ast,os,subprocess,sys,tempfile,shutil,yaml
from pathlib import Path
root=Path(sys.argv[1]); P="dev/audit/harnesses/dependabot_stale_hash.py"; s=(root/P).read_text()
step=next(x for j in yaml.safe_load((root/".github/workflows/governance.yml").read_text())["jobs"].values() for x in j["steps"] if x.get("id")=="dependabot-stale-hash")["run"]
def run(t):
    with tempfile.TemporaryDirectory() as d:
        d=Path(d); (d/P).parent.mkdir(parents=True); (d/P).write_text(t)
        p=subprocess.run(["bash","--noprofile","--norc","-eo","pipefail","-c",step],cwd=d,env={**os.environ,"RUNNER_TEMP":str(d)},capture_output=True,text=True)
        g=subprocess.run(["bash","-c",step.splitlines()[-1]],cwd=d,env={**os.environ,"RUNNER_TEMP":str(d)}).returncode
        return p.returncode,g,p.stdout.strip()[-120:],p.stderr.strip()[-120:]
print("null",run(s))
main=s.index("def self_test"); 
wrap={ # production answers changed for one input shape only
 "1 fresh called stale":("stale_pins","(r[0], r[1] or [('x','0','1')]) if not r[1] else r"),
 "2 stale missed":("stale_pins","(r[0], [])"),
 "3 exposed misses all":("exposed","[]"),
 "4 exposed ignores the header block":("exposed","r or [('foo','1.0')]"),
}
for k,(f,e) in wrap.items():
    t=s[:main]+f"_o_{f} = {f}\ndef {f}(*a, **k):\n    r = _o_{f}(*a, **k)\n    return {e}\n\n\n"+s[main:]
    print(k,run(t))
print("no check at all", run(s.replace("failed = checks.count(False)","checks = []\n    failed = 0")))
