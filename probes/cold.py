import sys,os,importlib.util
tree=sys.argv[1]; H='/'.join([os.environ['HOME'],'sr/dev/audit/harnesses/r13_solve_record.py'])
for p in ("tests/hastub","tests","custom_components"): sys.path.insert(0,os.path.join(tree,p))
import logging; logging.disable(50)
import numpy as np
s=importlib.util.spec_from_file_location('h',H); h=importlib.util.module_from_spec(s); s.loader.exec_module(h)
from heatpump_optimizer import runs
for step in (30,15):
    n=24*60//step
    for name,o,c,g in h.peaks(n):
        if not name.startswith('2 zone') or 'k=3, flat, winter_cold' not in name or 'no start price' not in name: continue
        r=h.solve(n,o,c,g,step); f=r['fields']; up,lo=(np.array(f[k])[1:] for k in('upper_temp_trajectory','lower_temp_trajectory'))
        print(f"{os.path.basename(tree):5s} {step} {name:55s} under {r['under']:.2f} Kh  coldest up {up.min():.2f} low {lo.min():.2f}  h under 19: {(up<19).sum()*step/60:.1f}/{(lo<19).sum()*step/60:.1f}  h under 18.9: {(up<18.9).sum()*step/60:.1f}/{(lo<18.9).sum()*step/60:.1f} starts {r['starts']} score {r['score']:.2f}",flush=True)
