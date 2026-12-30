"""blocked_checks.py <head>: the two layered-store statements that raise, and how many checks each holds"""
import ast,sys,os
os.chdir(sys.argv[1]); sys.path[:0]=['tests/hastub','custom_components']
s=open('tests/features_model.py').read(); T=ast.parse(s)
ck=lambda n:[x.args[0].value[:120] if isinstance(x.args[0],ast.Constant) else '(computed label)' for x in ast.walk(n) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and x.func.attr=='check']
for n in T.body:
    if n.lineno in(15715,15995):
        c=ck(n); print(n.lineno,n.end_lineno,'checks inside',len(c)); print('\n'.join('   '+x for x in c))
print('reads',[(i,l.strip()[:120]) for i,l in enumerate(s.splitlines(),1) if '.buffer_capacity' in l])
from heatpump_optimizer import thermal_model,emitters
print('thermal_model.buffer_capacity',hasattr(thermal_model,'buffer_capacity'),'emitters.buffer_capacity',hasattr(emitters,'buffer_capacity'))
