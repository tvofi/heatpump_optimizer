"""Round 2 null: one arbiter pass's space set-point over a grid. usage: <tree>; prints JSON {case: value}"""
import sys,json,itertools; from pathlib import Path
T=Path(sys.argv[1]); sys.path[:0]=[str(T/d) for d in("custom_components","tests/hastub","tests")]
import plants as P
PA=P._fb_pa; out={}
for unit,fb,power,step,plan,t,duty,last,draw in itertools.product(("flow","return"),(True,False),(True,False),(.1,.5,1.),(0.,.5,1.5,4.),("30.2","36.0","44.6"),("space","both","dhw","idle",None),(None,25.,36.),(0.,2.5)):
    c=P._FbCoord(unit=unit,feedback=fb,power_entity=power,ceiling=50.,plan_kw=plan,step=step)
    c._thermal_params.max_electrical_power=4.; c.hass.states.get(P._FB_RETURN).state=t; c.hass.states.get(P._FB_SET).attributes.update(min=20,max=60)
    c.power=draw if power else None; h=PA.state_for(c)
    if last: h.written["space_setpoint"]=(last,P._FB_T0)
    v=PA.desired(c,c.arbiter_inputs(),duty,P._FB_T0).space_setpoint
    out["|".join(map(str,(unit,"on" if fb else "off","meter" if power else "nometer",step,plan,t,duty,last,draw)))]=v
print(json.dumps(out))
