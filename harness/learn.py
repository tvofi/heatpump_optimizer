import sys, os
sys.argv=["z"]+sys.argv[1:]
src=open(os.path.expanduser("~/rev/zprobe.py")).read(); exec(compile(src[:src.index("o=a.parse_args()")],"zprobe","exec"))
import heatpump_optimizer.zone_learning as Z
n=Z.carried
def c(p,s,end,read):
    g=n(p,s,end,read); print("  baseline",o.tag,"replay" if end is not None else "no-replay","read",tuple(read),"state",[round(float(x),2) for x in s.zone_temperatures or ()],"-> learner opening",[round(float(x),2) for x in g.zone_temperatures or ()]); return g
Z.carried=c
o=a.parse_args(); asyncio.run(run(o))
