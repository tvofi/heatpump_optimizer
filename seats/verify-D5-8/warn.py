# count WARNING records on the root logger while config_flow_steps.py runs (D5-s8-05 example)
import logging,collections,runpy,sys,atexit
C=collections.Counter()
class H(logging.Handler):
    def emit(s,r): C[(r.levelname,r.name)]+=1
h=H(); logging.getLogger().addHandler(h)
def rep(): print('RESULT warnings=%d'%sum(v for k,v in C.items() if k[0]=='WARNING'), {k[1]:v for k,v in C.items() if k[0]=='WARNING'})
atexit.register(rep)
sys.path.insert(0,'tests'); sys.argv=['tests/config_flow_steps.py']; runpy.run_path('tests/config_flow_steps.py',run_name='__main__')
