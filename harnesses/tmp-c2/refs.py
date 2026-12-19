import json,re,sys,os,subprocess
WT=sys.argv[1]; units=json.load(open(sys.argv[2]))
files=subprocess.run(["git","-C",WT,"ls-files"],capture_output=True,text=True).stdout.split()
bymod={}
for f in files:
    if f.endswith((".py",".sh",".mjs",".js")):
        bymod.setdefault(os.path.basename(f).rsplit(".",1)[0],[]).append(f)
cache={}
def src(f):
    if f not in cache: cache[f]=open(os.path.join(WT,f),errors="ignore").read()
    return cache[f]
def defined(name,text):
    return re.search(r"(^|\W)(def |class |async def )?%s\b\s*(\(|=|:|\[)"%re.escape(name),text,re.M) or re.search(r"\b%s\s*\(\)\s*\{"%re.escape(name),text) or re.search(r"\b(import|from)\b[^\n]*\b%s\b"%re.escape(name),text) or re.search(r"\.%s\b"%re.escape(name),text) or re.search(r"[\"']%s[\"']"%re.escape(name),text)
for u in units:
    f=u["id"].split("#")[0]; own=src(f)
    t=u["text"]
    refs=set(re.findall(r"``([A-Za-z_][\w.]*)(?:\(\))?``",t))|set(re.findall(r"(?<!`)`([A-Za-z_][\w.]*)(?:\(\))?`(?!`)",t))|set(re.findall(r":(?:func|class|data|meth|attr|mod):`~?([\w.]+)`",t))
    for r in refs:
        parts=r.split(".")
        if len(parts)>=2:
            # find module among parts
            for i in range(len(parts)-1,-1,-1):
                m=parts[i]
                if m in bymod and i<len(parts)-1:
                    attr=parts[i+1]
                    if not any(defined(attr,src(g)) for g in bymod[m]):
                        print(u["id"],u["line"],"attr-missing",r,sep="\t")
                    break
        else:
            name=parts[0]
            if re.search(r":(func|class|data|meth|attr):`~?%s`"%re.escape(name),t):
                if not defined(name,own):
                    print(u["id"],u["line"],"local-missing",r,sep="\t")
