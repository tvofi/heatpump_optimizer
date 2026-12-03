import sys, re, shlex, subprocess
sys.path.insert(0, "tools/pr")
import ci_predict as c
def old(text):
    out=[]
    for job in c.restore_jobs(text):
        body="\n".join(l for l in c.job_text(text,job).splitlines() if not l.lstrip().startswith("#")).replace("\\\n"," ")
        for prog,rest in re.findall(r"(?:node|python3(?: -I)?|bash)\s+([\w./-]+\.(?:mjs|py|sh))([^;&|\n]*)", body):
            rest=rest.split(">")[0]; r=(job,prog,tuple(shlex.split(rest)))
            if r not in out: out.append(r)
    return out
ref=sys.argv[1]
files=subprocess.run(["git","ls-tree","--name-only",ref,".github/workflows/"],capture_output=True,text=True).stdout.split()
n=0;diff=0
for f in files:
    t=subprocess.run(["git","show",f"{ref}:{f}"],capture_output=True,text=True).stdout
    try: o=old(t)
    except Exception as e: o=f"ERR {e}"
    nw=c.pinned_runs(t); n+=len(nw)
    if o!=nw: diff+=1; print("DIFF",f, o if isinstance(o,str) else set(o)^set(nw))
print(ref,"workflows",len(files),"runs",n,"differing files",diff)
