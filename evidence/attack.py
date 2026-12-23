import yaml
from types import SimpleNamespace as N
from jinja2.nativetypes import NativeEnvironment
class L(yaml.SafeLoader): pass
L.add_constructor('!input',lambda l,n:l.construct_scalar(n))
bp=yaml.load(open('/root/wt/blueprints/automation/notify_on_manual_plan.yaml'),L); e=NativeEnvironment()
A={'expires_at':'A','released_space':[]};A2=dict(A,released_space=[1]);B={'expires_at':'B','released_space':[]}
M='manual_override'; s=lambda d:N(attributes=d)
for n,f,t in [('entity created with override',None,s({M:A})),('unavailable -> same override',s({}),s({M:A})),('release only',s({M:A}),s({M:A2})),('replaced',s({M:A2}),s({M:B})),('replaced, same expiry, other slots',s({M:A}),s({M:dict(A,space_slots=[2])})),('override -> unavailable',s({M:A}),s({})),('ends',s({M:A}),s({M:None}))]:
    r=[]
    for c in bp['condition']:
        try: v=e.from_string(c).render(trigger={'from_state':f,'to_state':t})
        except Exception as x: v=repr(x)
        r.append(v)
        if v is not True: break
    print(n,'-> notifies' if r==[True,True] else '-> silent',r)
