import json, re, subprocess, os
U=json.load(open("tmp-c6/units.json"))
os.chdir("wt")
files=set(subprocess.check_output(["git","ls-files"],text=True).split())
dirs=set()
for f in files:
    p=f
    while "/" in p:
        p=p.rsplit("/",1)[0]; dirs.add(p)
alltext={}
cache={}
def grep(tok):
    if tok in cache: return cache[tok]
    r=subprocess.run(["git","grep","-qF","-e",tok],capture_output=True)
    # exclude self-only matches? keep simple: count files
    c=subprocess.run(["git","grep","-lF","-e",tok],capture_output=True,text=True).stdout.split()
    cache[tok]=c; return c
PATH=re.compile(r"(?<![\w/.-])((?:\.?[\w.-]+/)+[\w.-]+\.(?:py|mjs|js|json|md|sh|yml|yaml|txt|mdc|tsv))")
TICK=re.compile(r"`{1,2}([^`\n]{2,80})`{1,2}")
for u in U:
    t=u["text"]
    for m in PATH.finditer(t):
        p=m.group(1).lstrip("./")
        if p.startswith(("home/","tmp/")): continue
        if p not in files and not any(f.endswith("/"+p) for f in files):
            print("PATH",u["id"],u["line"],p,sep="\t")
    for m in TICK.finditer(t):
        tok=m.group(1).strip()
        cand=re.findall(r"[A-Za-z_][\w.]*[A-Za-z_0-9]",tok)
        for c in cand:
            last=c.split(".")[-1]
            if len(last)<4: continue
            if not re.search(r"[_]|[a-z][A-Z]|^[A-Z_]+$",last): continue
            hits=[h for h in grep(last)]
            others=[h for h in hits if h!=u["file"]]
            if not hits or (hits==[u["file"]] and subprocess.run(["grep","-c","-F",last,u["file"]],capture_output=True,text=True).stdout.strip()=="1"):
                print("IDENT",u["id"],u["line"],last,"hits=%d"%len(hits),sep="\t")
