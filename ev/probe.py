"""Reviewer's probes (builder: the reviewer). Bare local repositories only; no network transport."""
import os, subprocess, sys, tempfile
from pathlib import Path
SEAT = sys.argv[1]; sys.path.insert(0, SEAT)
import content_guard as cg, ref_privacy as rp, origin_scan as os_
os.environ.update(GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
for w in ("AUTHOR","COMMITTER"):
    os.environ[f"GIT_{w}_NAME"]="t"; os.environ[f"GIT_{w}_EMAIL"]="1+t@users.noreply.github.com"
P="/Users/"+"somebody"; Q="/home/"+"alice"
import inspect
WORDS="words" in inspect.signature(cg.judge).parameters
W=((),) if WORDS else ()  # the older head takes a word list
ident=rp.Identity.made({P},{"somebody"},501)
def g(d,*a,inp=None): return subprocess.run(["git","-C",d,*a],check=True,capture_output=True,text=True,input=inp).stdout.strip()
with tempfile.TemporaryDirectory() as t:
    bare,seat,here=t+"/o.git",t+"/seat",t+"/here"
    subprocess.run(["git","init","-q","--bare","-b","main",bare],check=True)
    for w in (seat,here):
        subprocess.run(["git","init","-q","-b","main",w],check=True); g(w,"remote","add","origin",bare)
    def c(name,text,msg="c"):
        Path(seat,name).write_bytes(text if isinstance(text,bytes) else text.encode()); g(seat,"add","-A"); g(seat,"commit","-q","-m",msg); return g(seat,"rev-parse","HEAD")
    def scan(state):
        out=[]; rc=os_.scan(here,"origin",Path(t,state),*W,60,out.append); return rc,out
    base=c("a","ok\n"); g(seat,"push","-q","origin","main")
    # S1/S2: finding dropped while the leaking commit is still published
    leak=c("c","at "+P+"/x\n"); top=c("d","one\n")
    g(seat,"push","-q","origin","HEAD:refs/heads/w")
    print("S0 leak named            ",scan("s"))
    g(seat,"reset","-q","--hard",leak); amended=c("d","amended\n")
    g(seat,"push","-q","-f","origin","HEAD:refs/heads/w")
    print("S1 amended on top of leak",scan("s"), "leak still reachable:",subprocess.run(["git","-C",bare,"merge-base","--is-ancestor",leak,"refs/heads/w"]).returncode==0)
    print("S1 fresh-state control   ",scan("fresh1"))
    g(seat,"push","-q","-f","origin",leak+":refs/heads/w2"); scan("s3"); 
    # S2: ref reset to the leaking commit itself
    st="s2"; g(seat,"push","-q","-f","origin",top+":refs/heads/v"); a=scan(st)
    g(seat,"push","-q","origin",":refs/heads/w2"); g(seat,"push","-q","origin",":refs/heads/w")
    scan(st); g(seat,"push","-q","-f","origin",leak+":refs/heads/v")
    print("S2 moved back to the leak",scan(st)); print("S2 fresh-state control   ",scan("fresh2"))
    # C: chunk judgement vs line judgement, encodings
    g(seat,"fetch","-q","origin"); g(seat,"reset","-q","--hard",base)
    def j(name,data,label,strict=False):
        g(seat,"reset","-q","--hard",base); h=c(name,data)
        try: got=dict(cg.judge(seat,None,h,ident,*W,strict=strict))
        except cg.Unread as e: got=f"Unread {e}"
        print(f"C {label:34}",got)
    j("u16",("see "+P+"/x\n").encode("utf-16"),"utf-16 file")
    j("u8",b"\xff\xfe\x00 "+("see "+P+"/x\n").encode(),"binary with NUL")
    j("cr","a\r\nsee "+P+"/x\r\nb\r\n","CRLF")
    j("url","see "+P.replace("/","%2F")+"%2Fx\n","url-encoded")
    j("two","/home/"+"runner/x\nsee "+Q+"/x\n","public home beside a host path")
    # NUL/CRLF false refusals on lines main already holds
    j("nulclean",b"a\x00b\n","NUL, nothing to find")
    j("sym","x\n","null clean")
    # symlink target, file name
    g(seat,"reset","-q","--hard",base); os.symlink(P+"/x",seat+"/ln"); g(seat,"add","-A"); g(seat,"commit","-qm","l")
    print("C symlink target                    ",dict(cg.judge(seat,None,"HEAD",ident,*W,strict=False)))
    # M: main-held CRLF line edited (false refusal?)
    g(seat,"reset","-q","--hard",base); m=c("crlf","x\r\nsee "+P+"/x\r\n"); g(seat,"update-ref","refs/remotes/origin/main",m)
    h=c("crlf","x\r\nsee "+P+"/x\r\nmore\r\n"); print("M main-held CRLF line, file edited  ",dict(cg.judge(seat,None,h,ident,*W,strict=False)))
    # H: hook with a URL remote and with a path remote
    g(seat,"reset","-q","--hard",base); g(seat,"update-ref","refs/remotes/origin/main",base)

    seatdir=Path(seat,"tools/audit/seat"); seatdir.mkdir(parents=True)
    import shutil
    for f in ("content_guard.py","ref_privacy.py"): shutil.copy(Path(SEAT,f),seatdir/f)
    Path(seat,".git/info/exclude").write_text("tools/\n"); cg.install(seat)
    env={**os.environ,"HOME":P,"USER":"somebody","LOGNAME":"somebody"}
    def push(label,*a,cwd=seat):
        r=subprocess.run(["git","-C",cwd,"push",*a],capture_output=True,text=True,env=env)
        print(f"H {label:44}","sent" if r.returncode==0 else "refused" if "pre-push: refused" in r.stderr else "other: "+r.stderr[-160:].replace(t,"T").strip())
    c("e","clean\n"); push("clean, by remote name","origin","HEAD:refs/heads/h1"); push("clean, by URL",bare,"HEAD:refs/heads/h2")
    h=c("e","see "+P+"/z\n"); push("leak, by remote name","origin","HEAD:refs/heads/h3"); push("leak, by URL",bare,"HEAD:refs/heads/h3")
    os.makedirs(seat+"/sub",exist_ok=True); push("leak, from a subdirectory","origin","HEAD:refs/heads/h3",cwd=seat+"/sub")
    g(seat,"worktree","add","-q",t+"/old",base); push("leak, from a worktree without the guard","origin",h+":refs/heads/h4",cwd=t+"/old")
    # The arm of round 1 left h4 holding the leak on the remote, so its last line did not test its claim. Take h4 away first.
    g(seat,"push","-q","--no-verify","origin",":refs/heads/h4")
    for r in g(seat,"for-each-ref","--format=%(refname)","refs/remotes/origin").split():
        if r!="refs/remotes/origin/main": g(seat,"update-ref","-d",r)
    def published(sha): return any(subprocess.run(["git","-C",bare,"merge-base","--is-ancestor",sha,r]).returncode==0 for r in g(bare,"for-each-ref","--format=%(refname)").split())
    g(seat,"push","-q","--no-verify","origin",base+":refs/heads/zz"); g(seat,"update-ref","refs/remotes/origin/zz",h)
    print("T leak on the remote before the stale arm:",published(h))
    push("T stale tracking ref of a rebuilt branch","origin",h+":refs/heads/h5")
    g(seat,"push","-q","--no-verify","origin",":refs/heads/h5") if published(h) else None
    g(seat,"update-ref","refs/remotes/origin/zz",h); g(seat,"branch","-f","keep",h)
    push("T same, a local branch holds it too","origin",h+":refs/heads/h5")
    g(seat,"push","-q","--no-verify","origin",":refs/heads/h5") if published(h) else None
    g(seat,"push","-q","--no-verify","-f","origin",h+":refs/heads/zz"); g(seat,"update-ref","refs/remotes/origin/zz",h)
    push("T null: the remote branch is at the leak now","origin",h+":refs/heads/h6")
    # an older tip under a live tip that moved forward and was fetched
    f=g(seat,"commit-tree",h+"^{tree}","-p",h,"-m","fwd"); g(seat,"push","-q","--no-verify","origin",f+":refs/heads/zz"); g(seat,"push","-q","--no-verify","origin",":refs/heads/h6")
    push("T null: under a live tip this clone holds","origin",h+":refs/heads/h7")
    # scan: a rebuilt branch now at a commit already judged clean under another name
    here2=t+"/here2"; subprocess.run(["git","init","-q","-b","main",here2],check=True); g(here2,"remote","add","origin",bare); here=here2
    for r in g(bare,"for-each-ref","--format=%(refname)","refs/heads").split():
        if r!="refs/heads/main": g(seat,"push","-q","--no-verify","origin",":"+r)
    clean=g(seat,"commit-tree",base+"^{tree}","-p",base,"-m","clean"); g(seat,"push","-q","--no-verify","origin",clean+":refs/heads/ok",h+":refs/heads/bad")
    print("R0 bad leaks, ok is clean            ",scan("r"))
    g(seat,"push","-q","--no-verify","-f","origin",clean+":refs/heads/bad")
    print("R1 bad rebuilt onto ok's clean commit",scan("r")); print("R1 fresh-state control               ",scan("rf"))
