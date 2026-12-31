"""mut.py ROOT SEED N: N random one-token faults in production, one worktree each (r<i>)"""
import ast,random,sys,glob,subprocess,os
root,seed,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); random.seed(seed)
P="custom_components/heatpump_optimizer/"; C=[]
SW={ast.Lt:">=",ast.Gt:"<=",ast.LtE:">",ast.GtE:"<",ast.Eq:"!=",ast.NotEq:"==",ast.Is:"is not",ast.IsNot:"is",ast.In:"not in",ast.NotIn:"in"}
for f in ("sensor.py","binary_sensor.py","entity.py","inputs.py","coordinator.py","weather.py","prices.py","plan_payload.py","reading.py","const.py","battery.py","solar.py"):
    p=f"{root}/{P}{f}"
    if not os.path.exists(p): continue
    s=open(p).read(); L=s.split("\n")
    for x in ast.walk(ast.parse(s)):
        if isinstance(x,ast.Compare) and len(x.ops)==1 and x.lineno==x.end_lineno and type(x.ops[0]) in SW and L[x.lineno-1].isascii(): C.append((f,x.lineno,x.left.end_col_offset,x.comparators[0].col_offset,SW[type(x.ops[0])]))
print(len(C),"candidates in",sorted({c[0] for c in C}))
for i,(f,l,a,b,o) in enumerate(random.sample(C,n)):
    d=f"{os.path.dirname(root)}/r{i}"; subprocess.run(["git","-C",root,"worktree","add","-q","--detach",d,"dfbf802919"],check=True)
    p=f"{d}/{P}{f}"; L=open(p).read().split("\n"); old=L[l-1]; L[l-1]=old[:a]+" "+o+" "+old[b:]; open(p,"w").write("\n".join(L)); print(i,f,l,"|",old.strip()[:90],"->",L[l-1].strip()[:90],flush=True)
