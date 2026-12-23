"""Reviewer's probes (builder: the reviewer). Bare local repositories only; no network transport."""
import os, subprocess, sys, tempfile
from pathlib import Path
SEAT = sys.argv[1]; sys.path.insert(0, SEAT)
import content_guard as cg, ref_privacy as rp, origin_scan as os_
os.environ.update(GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
for w in ("AUTHOR","COMMITTER"):
    os.environ[f"GIT_{w}_NAME"]="t"; os.environ[f"GIT_{w}_EMAIL"]="1+t@users.noreply.github.com"
P="/Users/"+"somebody"; Q="/home/"+"alice"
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
        out=[]; rc=os_.scan(here,"origin",Path(t,state),(),60,out.append); return rc,out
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
        try: got=dict(cg.judge(seat,None,h,ident,(),strict=strict))
        except cg.Unread as e: got=f"Unread {e}"
        print(f"C {label:34}",got)
    j("u16",("see "+P+"/x\n").encode("utf-16"),"utf-16 file")
    j("u8",b"\xff\xfe\x00 "+("see "+P+"/x\n").encode(),"binary with NUL")
    j("cr","a\r\nsee "+P+"/x\r\nb\r\n","CRLF")
    j("url","see "+P.replace("/","%2F")+"%2Fx\n","url-encoded")
    j("two","/home/"+"runner/x\nsee "+Q+"/x\n","public home beside a host path")
    j("sym","x\n","null clean")
    # symlink target, file name
    g(seat,"reset","-q","--hard",base); os.symlink(P+"/x",seat+"/ln"); g(seat,"add","-A"); g(seat,"commit","-qm","l")
    print("C symlink target                    ",dict(cg.judge(seat,None,"HEAD",ident,(),strict=False)))
    # M: main-held CRLF line edited (false refusal?)
    g(seat,"reset","-q","--hard",base); m=c("crlf","x\r\nsee "+P+"/x\r\n"); g(seat,"update-ref","refs/remotes/origin/main",m)
    h=c("crlf","x\r\nsee "+P+"/x\r\nmore\r\n"); print("M main-held CRLF line, file edited  ",dict(cg.judge(seat,None,h,ident,(),strict=False)))
    # W: listed word exemption: file held word A, gains word B
    Path(t,"wl").write_text("ZZ-41\nQQ-99\n")
    g(seat,"reset","-q","--hard",base); a=c("n","ZZ-41\n"); b=c("n","ZZ-41\nQQ-99\n")
    print("W second listed word, push over first",dict(cg.judge_push(seat,[b],[a],ident,[t+"/wl"])), " fresh file:",dict(cg.judge_push(seat,[b],[base],ident,[t+"/wl"])))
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
    g(seat,"update-ref","refs/remotes/origin/zz",h); g(seat,"push","-q","--no-verify","origin",base+":refs/heads/zz")
    push("leak a stale tracking ref of a rebuilt branch holds","origin",h+":refs/heads/h5")
