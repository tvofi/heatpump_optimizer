import sys
t=open(sys.argv[1]).read().split('\n')
start=next(i for i,l in enumerate(t) if 'R13-COP-LEARNER: the efficiency' in l)
stop=next((i for i,l in enumerate(t) if i>start and l.startswith('R.section(')),len(t))
a=next(i for i,l in enumerate(t) if l.startswith('_CM_TEXT')); b=next(i for i,l in enumerate(t) if l.startswith('_cm = _cm_model('))
head=t[:next(i for i,l in enumerate(t) if l.startswith('R = Results('))+1]
ex=['from plants import _t2_coord','from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters','from heatpump_optimizer import coordinator as _pl_coord','import json','import tempfile','import os']
body=t[start:stop]
src='\n'.join(head+ex+t[a:b]+body)
if 'R.close' not in src and 'R.finish' not in src: src+='\n'+'\n'.join(t[-3:])
open(sys.argv[2],'w').write(src)
