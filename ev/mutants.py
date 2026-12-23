"""Reviewer's mutants: one edit per copy of tools/audit/seat, its self-test run, the red arms named."""
import shutil, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SRC=Path(sys.argv[1]); W=Path(sys.argv[2])
M=[
("cg-null","content_guard.py",None,None),
("tracked: a tracking ref vouches while its branch lives (the old rule)","content_guard.py",'known = set(now.values()) & set(git(repo, "for-each-ref", "--format=%(objectname)").decode().split())','known = {s for s, r in (x.split() for x in git(repo, "for-each-ref", "--format=%(objectname) %(refname)", f"refs/remotes/{remote}/").decode().splitlines()) if "refs/heads/" + r.split("/", 3)[3] in now}'),
("tracked: every local ref vouches","content_guard.py",'known = set(now.values()) & set(','known = set('),
("tracked: no live tip vouches","content_guard.py",'known = set(now.values()) & set(git','known = set() & set(git'),
("tracked: main's older tip does not vouch","content_guard.py",'if main.returncode == 0 and "refs/heads/main" in now else set()','if False else set()'),
("pre-push: the pushed ref's remote sha not used","content_guard.py","[*known, *have]","[*known]"),
("file names not judged","content_guard.py","lines.append((path, path))","pass"),
("a refused path echoed","content_guard.py","'(name withheld)' if rp.leaks(path, ident) else path","path"),
("the hook exits 0","content_guard.py","return 1 if out else 0\n\n\ndef install","return 0\n\n\ndef install"),
("os-null","origin_scan.py",None,None),
("scan: the old tip always vouches (the old rule)","origin_scan.py","*([was] if on_top else [])","*([was] if was else [])"),
("scan: on_top always true","origin_scan.py","""on_top = bool(was) and subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", was, got], capture_output=True).returncode == 0""","on_top = bool(was)"),
("scan: an old finding not carried","origin_scan.py",'lines = sorted({*old["lines"], *lines})','pass'),
("scan: the cursor is not used","origin_scan.py",'key=lambda x: (x[0] <= d["cursor"], x[0])','key=lambda x: x[0]'),
("scan: --refs not honoured","origin_scan.py","todo = todo[:limit]","pass"),
("scan: refs left are not said","origin_scan.py","    if waiting:","    if False:"),
("rp-null","ref_privacy.py",None,None),
("registry: a guarded file that reads nothing passes","ref_privacy.py","reads_content(text_of(path)) == (path in unread)","False"),
("registry: any one --commits is enough","ref_privacy.py",'all("--commits" in ln for ln in calls)','any("--commits" in ln for ln in calls)'),
("cd-null","cloud_dispatch.py",None,None),
("cloud_dispatch: _publish unread","cloud_dispatch.py","    _content_refusal(repo_dir, ref, commit, tip)\n","\n"),
("cloud_dispatch: publish_tree_updates unread","cloud_dispatch.py","            _content_refusal(str(scratch), ref, commit, tip)\n","\n"),
("ci-null","ci_probe.py",None,None),
("ci_probe: content unread","ci_probe.py","        if held:\n            raise Refuse(\"the commits hold","        if False:\n            raise Refuse(\"the commits hold"),
]
T=Path(sys.argv[3]) # the head's checkout: each mutant runs in a detached worktree of it, since the self-tests read siblings
def one(i):
    n,f,a,b=M[i]; w=W/f"m{i}"
    subprocess.run(["git","-C",str(T),"worktree","add","-q","--detach",str(w),"HEAD"],check=True)
    t=w/"tools/audit/seat"/f
    if a is not None:
        s=t.read_text(); assert s.count(a)==1,(n,s.count(a)); t.write_text(s.replace(a,b))
    try:
        r=subprocess.run([sys.executable,"-I",str(t),"--self-test"],capture_output=True,text=True,timeout=560,cwd=w); rc=r.returncode; o=r.stdout+r.stderr
    except subprocess.TimeoutExpired: rc,o="timeout",""
    red=[l.strip()[:150] for l in o.splitlines() if l.strip().startswith("FAIL")]
    subprocess.run(["git","-C",str(T),"worktree","remove","--force",str(w)])
    return f"{'PASSES ' if rc==0 else 'KILLED ' if red else 'rc=%s '%rc} {n}: {red[:2] or o.strip()[-100:]}"
with ThreadPoolExecutor(4) as ex:
    for l in ex.map(one,range(len(M))): print(l,flush=True)
