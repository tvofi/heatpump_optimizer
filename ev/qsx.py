"""Quick setup on Configure over every mix of stored plant keys and every single changed answer: qsx.py from a tree root."""
import sys,itertools,asyncio
sys.path[:0]=["tests/hastub","custom_components","tests"]
from heatpump_optimizer import quick_setup as Q, const as K, config_flow as CF
from heatpump_optimizer.thermal_model import dhw_enabled_from_config as D, two_zone_from_config as Z
from harness import FakeEntry,FakeHass
opts=[(K.CONF_DHW_ENABLED,(None,True,False)),(K.CONF_DHW_TANK_VOLUME,(None,200.)),(K.CONF_DHW_TEMP_ENTITY,(None,"sensor.d")),
 (K.CONF_TWO_ZONE_MODE,(None,"auto","on","off")),("Z",(0,1)),(K.CONF_BUFFER_TANK_VOLUME,(None,35.,750.)),(K.CONF_WOOD_TANK_VOLUME,(None,800.)),
 (K.CONF_WOOD_TANK_TOP_ENTITY,(None,"sensor.t")),(K.CONF_WOOD_FURNACE_ENABLED,(None,True))]
n=0; bad={}
def note(k,ex): bad.setdefault(k,[0,ex])[0]+=1
for combo in itertools.product(*(v for _,v in opts)):
    cur={k:v for (k,_),v in zip(opts,combo) if v is not None and k!="Z"}
    if combo[4]: cur|={K.CONF_UPPER_FLOOR_THERMAL_MASS:3.,K.CONF_LOWER_FLOOR_THERMAL_MASS:8.}
    shown=Q._configure_baseline(cur,CF._QUESTIONNAIRE_DEFAULTS)
    n+=1
    if Q.reanswer(dict(shown),cur,CF._QUESTIONNAIRE_DEFAULTS,CF._same_setting) is not None: note("untouched writes",cur)
    if Q.reanswer({},cur,CF._QUESTIONNAIRE_DEFAULTS,CF._same_setting) is not None: note("bare writes",cur)
    for f in Q.FIELD_QUESTIONS:
        ans={**shown,f:not shown[f]}; w=Q.reanswer(ans,cur,CF._QUESTIONNAIRE_DEFAULTS,CF._same_setting); n+=1
        if w is None: note("answer ignored "+f,cur); continue
        derived,changed=w; new={**cur,**CF._omit_unstored_defaults(CF._omit_unstored_computed(dict(derived),cur,FakeHass()),cur),**changed}
        after=Q.suggested_answers(new)
        for q in Q.FIELD_QUESTIONS:
            if after[q]!=bool(ans[q]): note(f"after {f} changed, {q} reads other than answered",(cur,{k:v for k,v in new.items() if cur.get(k)!=v}))
        if D(new)!=bool(ans[Q.FIELD_DHW_TANK]): note("model hot water differs",(f,cur))
        if Z(new)!=bool(ans[Q.FIELD_TWO_ZONE]): note("model zones differ",(f,cur))
        own={Q.FIELD_DHW_TANK:{K.CONF_DHW_ENABLED},Q.FIELD_BUFFER_TANK:{K.CONF_BUFFER_TANK_VOLUME},Q.FIELD_WOOD_BUFFER_TANK:{K.CONF_WOOD_TANK_VOLUME,K.CONF_WOOD_TANK_TOP_ENTITY,K.CONF_WOOD_TANK_BOTTOM_ENTITY}}
        for q,keys in own.items():
            if q!=f and any(new.get(k)!=cur.get(k) for k in keys): note(f"{f} changed also moved keys of {q}",(cur,{k:new.get(k) for k in keys}))
print("cases",n); [print(v[0],k,str(v[1])[:420]) for k,v in bad.items()]
