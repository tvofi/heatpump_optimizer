"""Reviewer's one-edit mutants of this delta, each in its own copy, judged by the driver's self-test."""
import subprocess,sys,shutil,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
W=Path(sys.argv[1]);A="tools/audit/seat/agy_cloud_admin_merge.py"
M=[("unmutated","",""),
("owner approval always",'    return _GATE.approval(reviews, head, lambda cid: _mandate_read(repo, cid, run_fn), at_merge)','    return True, "x"'),
("reported predicate restored",'    owner_ok, why = owner_approval(repo, reviews, head, paths, run_fn)','    owner_ok, why = any(_GATE._is_owner(r.get("user")) and r.get("state") == "APPROVED" and r.get("commit_id") == head for r in reviews), "x"'),
("judged by the gate's raise reading",', at_merge)\n',')\n'),
("policy scope never asked","    policy = any(rx.search(p) for rx in _POLICY for p in paths)","    policy = False"),
("policy scope always asked","    policy = any(rx.search(p) for rx in _POLICY for p in paths)","    policy = True"),
("agent and owner one reviewer",'agent = _GATE._is_owner(u) and bool(_GATE.AGENT_DECLARED.search(r.get("body") or ""))',"agent = False"),
("owner's review does not clear the agent's","            if not agent:\n                latest.pop","            if False:\n                latest.pop"),
("any review clears the agent's","            if not agent:\n                latest.pop","            if True:\n                latest.pop"),
("agent text read on any account","_GATE._is_owner(u) and bool(_GATE.AGENT","bool(_GATE.AGENT"),
("owned path needs no owner","    if owned and not owner_ok:","    if False:"),
("nobody needed off owned paths","    if not (counted or owner_ok):","    if False:"),
("App at any head",'               and (r.get("commit_id") or "").lower() == head and _pw_mod','               and _pw_mod'),
("unreadable mandate read as none",'        if "HTTP 404" in err:',"        if True:"),
("one record issue only","for n in _GATE.RECORD_ISSUES","for n in _GATE.RECORD_ISSUES[:1]"),
("thread since dropped","comments?since={comment.get('created_at')}","comments"),
("query separator","{'&' if '?' in path else '?'}","?"),
("rename source dropped",'(f.get("filename"), f.get("previous_filename"))','(f.get("filename"),)'),
]
src=(W/A).read_text()
def one(m):
    n,a,b=m
    assert src.count(a)>=1,n
    with tempfile.TemporaryDirectory(dir=sys.argv[2]) as d:
        [shutil.copytree(W/x,Path(d)/x,ignore=shutil.ignore_patterns("golden","fixtures","node_modules") if x=="tests" else None) for x in ("tools","tests",".github")];(Path(d)/A).write_text(src.replace(a,b,1) if a else src)
        r=subprocess.run([sys.executable,"-I",A,"--self-test"],cwd=d,capture_output=True,text=True,timeout=100)
    bad=[l.strip()[:120] for l in (r.stdout+r.stderr).splitlines() if "FAIL" in l]
    return f"{'GREEN   ' if n=='unmutated' and not r.returncode else 'KILLED  ' if r.returncode else 'SURVIVED'} {n} fails={len(bad)} {bad[0] if bad else r.stderr.strip()[-120:]}"
with ThreadPoolExecutor(4) as p:
    for l in p.map(one,M):print(l,flush=True)
