"""coordinator.py without the imports and constants only the moved code read; the shared keys take public names."""
import ast,re,sys
P=sys.argv[1]+"/custom_components/heatpump_optimizer/"
c=open(P+"coordinator.py").read(); t=open(P+"thermal_learning.py").read()
t=t.replace("from __future__ import annotations\n","from __future__ import annotations\n\nimport logging\nfrom typing import Final\n",1)
t=t.replace("\nimport logging\nfrom typing import Final\n","\nimport logging\n",1).replace("from .const import ","from .const import CONF_COP_SCALE, ",1)
t=re.sub(r"from typing import ","from typing import Final, ",t,count=1)
MOVE=["_COP_STORE_KEY","_COP_BASELINE_KEY","_COP_HEALTH_CUSUM_KEY","_HEAT_LOSS_ANCHOR_KEYS","THERMAL_LEARNING_STORE_VERSION","COP_LEARNING_ALPHA","COP_LEARNING_MAX_STEP","HOUSE_LOSS_MIN_SAMPLE_HOURS"]
tree=ast.parse(c); L=c.split("\n"); kill=set()
for n in tree.body:
    nm=n.targets[0].id if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) else n.target.id if isinstance(n,ast.AnnAssign) else None
    if nm in MOVE: kill|=set(range(n.lineno,n.end_lineno+1))
c="\n".join(x for i,x in enumerate(L,1) if i not in kill)
for n in MOVE:
    pub=n.lstrip("_"); t=re.sub(r"\b"+n+r"\b",pub,t); c=re.sub(r"(?<![\w.])"+n+r"\b","thermal_learning."+pub,c)
code=lambda s:re.sub(r'"""(.|\n)*?"""',"",re.sub(r"(?m)^\s*#.*$","",s))
tree=ast.parse(c); body=code("\n".join(l for l in c.split("\n")))
cnt={}
for w in re.findall(r"\w+",body): cnt[w]=cnt.get(w,0)+1
L=c.split("\n"); new=[]; at=1
for n in tree.body:
    if isinstance(n,ast.ImportFrom) and n.module!="__future__":
        dead=[a for a in n.names if cnt.get(a.asname or a.name,0)<2 and a.asname!=a.name]
        if dead:
            new+=L[at-1:n.lineno-1]; keep=[a for a in n.names if a not in dead]
            if keep:
                s=[a.name+(f" as {a.asname}" if a.asname else "") for a in keep]; h="from "+"."*n.level+(n.module or "")+" import "
                new+=[h+", ".join(s)] if len(h+", ".join(s))<100 else [h+"("]+["    "+x+"," for x in s]+[")"]
            at=n.end_lineno+1
new+=L[at-1:]; c="\n".join(new).replace("import contextlib\n","",1) if "contextlib." not in "\n".join(new) else "\n".join(new)
c=re.sub(r"\n{4,}","\n\n\n",c)
assert c.count("from .flow_meter import observe_water\n")==1; c=c.replace("from .flow_meter import observe_water\n","")  # now a method name there, which the word count reads as use
open(P+"coordinator.py","w").write(c); open(P+"thermal_learning.py","w").write(t)
