import sys,os,collections; os.chdir(sys.argv[1]); sys.path[:0]=['.','tests','custom_components','tests/hastub']
import tests.golden as g
from profiles import solve_inputs
m=g.make(**g.SCENARIOS[sys.argv[2]]); C=collections.Counter()
def prof(f,e,a):
    if e=='call' and 'heatpump_optimizer/' in f.f_code.co_filename: C[os.path.basename(f.f_code.co_filename)[:-3]+'.'+f.f_code.co_name]+=1
kw={k:m[v] for k,v in dict(initial_state='state',prices='prices',outdoor_temps='outdoor',wind_speeds='wind',precipitation='rain',solar_radiation='solar').items()}
i=solve_inputs(start_time=g.START,**kw); sys.setprofile(prof); m['optimizer'].optimize(inputs=i); sys.setprofile(None)
import json; json.dump(C,open(sys.argv[3],'w')); print(sum(C.values()))
