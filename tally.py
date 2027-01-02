import re,sys,collections
t=collections.defaultdict(lambda:[0,0]); cut=[]
for l in open(sys.argv[1]):
    m=re.match(r"(WRONG|     ) (.{42}) (.{11}) asked (\w+) +(.{34}) calls (\d+) broke (\d+) (.{22}) dropped (.*) sure (\w+) kWh ([\d.]+) \(unbroken ([\d.]+)",l)
    if not m: continue
    w,k,a,f,tag,c,b,st,dr,su,x,y=m.groups(); hurt=int(b)>0 or dr!="{}"
    g=re.sub(r"\d+ of \d+|[\d.]+ of what","N",tag).strip()
    if hurt: t[g][0]+=1; t[g][1]+=w=="WRONG"
    if tag.startswith("budget") and dr=="{}" and x!=y: cut.append(l[:170])
    if w=="WRONG" and not tag.startswith("desc"): print(l.strip()[:200])
print(dict(t)); print("budget moved the plan, nothing dropped:",cut)
