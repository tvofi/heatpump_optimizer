"""The base's and the head's reading rule and carry side by side, on the live arguments of a valve house whose zones have no thermometer (null) and of one that has (control)."""
import sys, types, os, asyncio, argparse
sys.argv=["z"]+sys.argv[1:]
src=open(os.path.expanduser("~/rev/zprobe.py")).read(); i=src.index("o=a.parse_args()"); exec(compile(src[:i],"zprobe","exec"))
import heatpump_optimizer.inputs as I, heatpump_optimizer.zone_learning as Z, heatpump_optimizer.optimizer as O
import ast
B=os.path.expanduser("~/w-base/custom_components/heatpump_optimizer/")
def old(path,name,ns):
    t=ast.parse(open(B+path).read()); f=[n for n in t.body if getattr(n,"name","")==name][0]; d=dict(ns.__dict__); exec(compile("from __future__ import annotations\n"+ast.unparse(f),"base:"+path,"exec"),d); return d[name]
rg,cy=old("inputs.py","read_groups",I),old("zone_learning.py","carry",Z); R=[];C=[]
nr,nc=cm.read_groups,Z.carry
def r2(reader,groups,ind,*rest):
    got=nr(reader,groups,ind,*rest); R.append(([x for x,_ in got]==rg(reader,groups,ind), [l for _,l in got]==[x is not None for x in rg(reader,groups,ind)])); return got
def c2(p,b,s,seen=()):
    got=nc(p,b,s,seen); C.append(repr(got)==repr(cy(p,b,s))); return got
cm.read_groups=r2; Z.carry=c2
o=a.parse_args(); asyncio.run(run(o)); print("INPUTS",o.tag,"reads equal",sum(x for x,_ in R),"learn flags equal",sum(y for _,y in R),"of",len(R),"carries equal",sum(C),"of",len(C))
