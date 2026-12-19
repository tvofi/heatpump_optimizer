import json,sys,os
WT=sys.argv[1]; units=json.load(open(sys.argv[2])); f=sys.argv[3]; ctx=int(sys.argv[4]) if len(sys.argv)>4 else 4
lines=open(os.path.join(WT,f)).read().split("\n")
for u in units:
    if u["id"].split("#")[0]!=f: continue
    n=u["text"].count("\n")+1 if u["kind"]=="comment" else None
    start=u["line"]
    end=start+u["text"].count("\n")+(2 if u["kind"]=="docstring" else 0)
    print(f"----- {u['id'].split('#')[1]} L{start} {u['kind']}")
    if u["kind"]=="docstring": print(lines[start-2][:200]) if start>1 else None
    print(u["text"] if u["kind"]=="comment" else '"""'+u["text"]+'"""')
    for l in lines[end:end+ctx]: print("   | "+l[:180])
