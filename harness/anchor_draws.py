"""Does removing _start_anchor alone lose anything? head vs head+anchor ("anch") over price draws (each price times 1 + N(0, 0.002)).
usage: anchor_draws.py <tree> <topo> <out.jsonl>   PYTHONPATH as ab.py"""
import sys,os,json,numpy as np
from datetime import datetime
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"ab.py")).read().split('if __name__=="__main__"')[0])
base=prices
with open(sys.argv[3],"w") as f:
    for day in ([DAYS[2],DAYS[1],DAYS[0]] if sys.argv[2]=="combi2" else [DAYS[2],DAYS[1]]):
        for seed in range(6):
            prices=lambda a,b,s=seed: np.asarray(base(a,b),float)*(1+np.random.default_rng(s).normal(0,.002,96))
            x=run(sys.argv[2],True,day,20.0); x["seed"]=seed; f.write(json.dumps(x)+"\n"); f.flush()
